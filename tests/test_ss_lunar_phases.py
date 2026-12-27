"""Offline checks for the sparse lunar experiment."""
import csv
import importlib.util
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from fractions import Fraction as Q
import json
import math
from pathlib import Path
import unittest

from ss_accuracy import lunar_phases as ph

HERE = Path(__file__).resolve().parents[1]/"benchmarks/ss-lunar-phases"
REPORT = json.loads((HERE/"summary.json").read_text())
SPEC = importlib.util.spec_from_file_location("phase_benchmark",HERE/"compare.py")
bench = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bench)


class PhaseTests(unittest.TestCase):
    def test_half_width_is_not_a_date(self):
        self.assertEqual(ph.half_disk(),{90:("BRIGHT",6),270:("DARK",6)})
        with (HERE/"evidence.csv").open() as f:
            records = list(csv.DictReader(f))
        self.assertEqual(len(records),REPORT["evidence_checks"])
        self.assertEqual(len({r["id"] for r in records}),len(records))
        self.assertTrue(all(r["eligible"]=="no" and r["why"] and r["url"] for r in records))
        self.assertIn("UNRESOLVED",{r["classification"] for r in records})
        self.assertIsNone(REPORT["historical_amplitudes_deg"])
        self.assertEqual(ph.estimate([]),dict(samples=0,evection=None,inclination=None))

    def test_separability_and_injection(self):
        rows = []
        for jd,d in ph.schedule(2400000,2401800):
            l,D,m,t = ph.angles(jd)
            self.assertEqual(D,d)
            c,s = ph.pair(2*d-m)
            lon = (l+5*ph.pair(m)[1]+0.3*c-0.4*s+0.07*ph.pair(2*d+m)[1])%360
            tilt = 5+0.12*ph.pair(t)[0]+0.06*ph.pair(2*d+t)[1]+0.02*ph.pair(2*d-t)[0]
            rows.append((jd,lon,tilt))
        for subset in (rows[::4],rows[2::4]):
            r = ph.estimate(subset)
            self.assertIsNone(r["evection"])
            self.assertIsNone(r["inclination"])
        diagnostics = {}
        with self.assertLogs(ph.LOG,level="DEBUG") as log:
            four = ph.estimate(iter(rows[::2]),diagnostics=diagnostics)
        self.assertIsNone(four["evection"])
        self.assertAlmostEqual(four["inclination"]["amplitude_deg"],0.12,places=11)
        self.assertEqual(diagnostics["inclination"]["target_rank"],2)
        self.assertEqual(diagnostics["evection"]["target_rank"],0)
        for event in ("SS_LUNAR_DEPENDENT","TARGET_ALIASED","REDUNDANT_BACKGROUND"):
            self.assertIn(event," ".join(log.output))
        r = ph.estimate(rows)
        self.assertAlmostEqual(r["evection"]["amplitude_deg"],0.5,places=11)
        self.assertAlmostEqual(r["inclination"]["amplitude_deg"],0.12,places=11)
        partial = ph.estimate([(jd,l,None) for jd,l,_ in rows])
        self.assertEqual(partial["evection"],r["evection"])
        self.assertIsNone(partial["inclination"])

    def test_pole_wrap(self):
        def pos(d):
            return (d%360,math.degrees(math.atan(math.tan(math.radians(6))*math.sin(math.radians(d)))))
        self.assertAlmostEqual(ph.pole(pos(-1),pos(0),pos(1)),6,places=10)
        with self.assertRaises(ValueError):
            ph.pole(pos(0),pos(0),pos(0))
        for bad in [[(3,0,3),(3,1,2)],[(1,360,0)],[(2,8,91)],[(1,2,float("nan"))]]:
            with self.assertRaises(ValueError):
                ph.estimate(bad)

    def test_invalid_inputs_and_logs(self):
        with self.assertLogs(ph.LOG,level="ERROR") as output:
            for points in (((2,3),(2,3),(3,3)),((2,3),(1,3),(3,3)),((2,3),(4,3),(3,3))):
                with self.assertRaises(ValueError):
                    ph.pole(*points)
            for bad in ([(123456,0)],[(123456,0,None),(123456,1,None)],[None],None):
                with self.assertRaises(ValueError):
                    ph.estimate(bad)
            for matrix,y in (([[0,1],[1]],[1,2]),([[0,1]],[]),([[0,1]],[float("nan")])):
                with self.assertRaises(ValueError):
                    ph.solve(matrix,y)
            with self.assertRaises(ValueError):
                list(ph.schedule(2,1))
        self.assertEqual(len(output.output),11)
        self.assertTrue(all("SS_LUNAR_INVALID" in x and "123456" not in x for x in output.output))

    def test_empty_short_and_weak_fits(self):
        logs = {}
        self.assertEqual(ph.estimate(iter(()),diagnostics=logs),ph.estimate([]))
        self.assertEqual(logs["evection"]["status"],"NO_SAMPLES")
        self.assertIsNone(ph.solve([[1,0],[0,1]],[2,3],diagnostics=logs))
        self.assertEqual(logs["target"]["status"],"INSUFFICIENT_SAMPLES")
        self.assertIsNone(ph.solve([[1,1],[1,1],[1,1+1e-10]],[1,2,3],diagnostics=logs))
        self.assertEqual(logs["target"]["status"],"ILL_CONDITIONED")
        ph.estimate([(1,0,None)],diagnostics=logs)
        self.assertEqual(logs["inclination"]["status"],"NO_SAMPLES")

    def test_failed_swiss_run_preserves_archive(self):
        backend = SimpleNamespace(MOON=1,FLG_MOSEPH=4,FLG_TRUEPOS=16,FLG_NONUT=64,version="test",
            julday=lambda year,*args:2400000+(year-1500)*10,
            calc_ut=lambda jd,*args:((0,0),-1))
        with TemporaryDirectory() as folder:
            folder = Path(folder)
            (folder/"evidence.csv").write_bytes((HERE/"evidence.csv").read_bytes())
            for name in bench.OUTPUTS:
                (folder/name).write_text("previous")
            with self.assertLogs(bench.LOG,level="ERROR") as log:
                with self.assertRaisesRegex(ArithmeticError,"flag mismatch"):
                    bench.benchmark(folder,backend)
            self.assertIn("SS_LUNAR_SAMPLE_FAILED year=1500 source=swiss index=0",log.output[0])
            for name in bench.OUTPUTS:
                self.assertEqual((folder/name).read_text(),"previous")

    def test_replay(self):
        with (HERE/"centers.csv").open() as f:
            data = list(csv.DictReader(f))
        self.assertEqual(len(data),5937)
        decisions = []
        for year,w in REPORT["windows"].items():
            group = [r for r in data if r["year_start"]==year]
            for key in ("ss","swiss"):
                samples = [(Q(r["nominal_jd_fraction"]),int(r["D_deg"]),
                            float(r[key+"_lon"]),float(r[key+"_pole"])) for r in group]
                for jd,d,_,_ in samples:
                    self.assertEqual(ph.angles(jd)[1],d)
                replay = bench.analyze(samples,year,key,decisions)
                for family,summary in w[key].items():
                    self.assertEqual(replay[family]["solar_node_bins"],summary["solar_node_bins"])
                    for model in ("basic","expanded"):
                        for channel in ("evection","inclination"):
                            result = replay[family][model][channel]
                            expected = summary[model][channel]
                            if expected is None:
                                self.assertIsNone(result)
                            else:
                                for k in ("amplitude_deg","residual_rms_deg"):
                                    self.assertAlmostEqual(result[k],expected[k],places=10)
                four = replay["four"]
                self.assertIsNone(four["expanded"]["evection"])
                self.assertAlmostEqual(four["basic"]["inclination"]["amplitude_deg"],
                                       four["expanded"]["inclination"]["amplitude_deg"],places=11)
                self.assertGreater(min(replay["quarters"]["solar_node_bins"]),0)
        with (HERE/"diagnostics.csv").open() as f:
            archived = list(csv.DictReader(f))
        self.assertEqual(len(archived),96)
        self.assertEqual([{k:str(v) for k,v in row.items()} for row in decisions],archived)
