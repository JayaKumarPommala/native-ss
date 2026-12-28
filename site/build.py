"""Build the SS-only static source reader; no external runtime dependencies."""
from pathlib import Path
import argparse,shutil,sys
from accuracy import build_accuracy
from atlas import build_atlas
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',default='_site');args=p.parse_args()
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True);(out/'data').mkdir(exist_ok=True)
    shutil.copyfile(Path(__file__).with_name('style.css'),out/'style.css')
    content=build_accuracy(out)
    # Preserve all chapter pages and publish the independent browser clock.
    for name in ('sector-clock.html','sector-clock.css','sector-data.js','sector-engine.js','sector-clock.js','atlas.css','atlas.js'):
        shutil.copyfile(Path(__file__).with_name(name),out/name)
    (out/'source-ledger.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Native Sūrya Siddhānta</title><link rel="stylesheet" href="style.css"></head><body><header><div class="wrap"><nav><a href="sector-clock.html">Interactive sector clock ↗</a><a href="https://github.com/JayaKumarPommala/native-ss/tree/feature/native-ss-engine-optimization">GitHub repository</a></nav><div class="hero"><h1>Native Sūrya Siddhānta</h1><p>SS-ACCURACY-20 · Source ledger and Sanskrit chapter reader</p><p><a style="color:#a7e8d9;font-weight:650" href="sector-clock.html">Open the interactive sector clock →</a></p></div></div></header><main class="wrap">{content}</main><footer class="wrap">500 verse records · 14 chapters</footer></body></html>',encoding='utf-8')
    # Generate the exhaustive SS epoch register from exact source arithmetic.
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'optimized'))
    from ss_accuracy.obliquity_history import write_epoch_csv
    write_epoch_csv(out/'data'/'OBLIQUITY_EPOCHS_V1.csv')
    for name in ('OBLIQUITY_EVIDENCE_V1.csv','OBLIQUITY_HISTORY_V1.md','OBLIQUITY_INVERSE_V1.md','OBLIQUITY_INVERSE_FIXTURE.json'):
        shutil.copyfile(Path(__file__).resolve().parents[1]/'research'/'ss-accuracy'/name,out/'data'/name)
    # Publish external physical research separately; build needs no Swiss dependency.
    physical = Path(__file__).resolve().parents[1]/'research'/'physical-obliquity'
    for name in ('PHYSICAL_OBLIQUITY_V1.md','COMPARISON_SUMMARY.json','HISTORICAL_KEY_EPOCHS.csv',
                 'ANNUAL_1500_2030.csv','POLYNOMIAL_CENTURY_GRID.csv','LONG_PERIOD_MILLENNIUM_GRID.csv',
                 'SS_NATIVE_SUPPORTED_EPOCHS.csv'):
        shutil.copyfile(physical/name,out/'data'/name)
    historical = Path(__file__).resolve().parents[1]/'research'/'siddhantic-obliquity'
    for name in ('REPORT.md','EVIDENCE.json','SUMMARY.json','ANNUAL_COMPARISON.csv'):
        shutil.copyfile(historical/name,out/'data'/('SIDDHANTIC_'+name))
    from ss_accuracy.attraction import run as attraction_run
    import json
    root = historical.parents[1]
    request = json.loads((root/'examples/ss_attraction.json').read_text(encoding='utf-8'))
    result = attraction_run(request)
    (out/'data/attraction.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    shutil.copyfile(historical/'ATTRACTION.md', out/'data/ATTRACTION.md')
    for name in ('summary.json', 'disagreements.csv'):
        shutil.copyfile(root/'benchmarks/ss-attraction'/name, out/'data'/('attraction-'+name))
    for name in ("DYNAMICS.md", "DYNAMICS.json", "GATI.md", "GATI.json",
                 "SS_INFERENCE.md", "SS_INFERENCE.json",
                 "INSTRUMENTS.md", "INSTRUMENTS.json", "KAPALA.md", "KAPALA.json"):
        shutil.copyfile(historical/name, out/"data"/name)
    shutil.copyfile(historical/"SOLAR_CLOCK.md", out/"data/SOLAR_CLOCK.md")
    for name in ("summary.json", "solstices.csv"):
        shutil.copyfile(root/"benchmarks/ss-solar-clock"/name, out/"data"/("solar-clock-"+name))
    shutil.copyfile(historical/"LUNAR_ORBIT.md", out/"data/LUNAR_ORBIT.md")
    for name in ("summary.json", "ranga.csv", "gretil.csv"):
        shutil.copyfile(root/"benchmarks/ss-lunar-orbit"/name, out/"data"/("lunar-"+name))
    shutil.copyfile(historical/"LUNAR_AXES.md", out/"data/LUNAR_AXES.md")
    for name in ("summary.json", "daily.csv", "solstices.csv"):
        shutil.copyfile(root/"benchmarks/ss-lunar-axes"/name, out/"data"/("axes-"+name))
    shutil.copyfile(historical/"LUNAR_AMPLITUDES.md", out/"data/LUNAR_AMPLITUDES.md")
    for name in ("summary.json", "daily.csv", "eclipses.csv"):
        shutil.copyfile(root/"benchmarks/ss-lunar-amplitudes"/name, out/"data"/("amplitude-"+name))
    shutil.copyfile(historical/"LUNAR_REVERSE.md", out/"data/LUNAR_REVERSE.md")
    for name in ("summary.json", "geometry.csv", "evidence.csv"):
        shutil.copyfile(root/"benchmarks/ss-lunar-reverse"/name, out/"data"/("reverse-"+name))
    shutil.copyfile(historical/"MANDA_KARNA.md", out/"data/MANDA_KARNA.md")
    for name in ("summary.json", "daily.csv", "readings.csv"):
        shutil.copyfile(root/"benchmarks/ss-manda-karna"/name, out/"data"/("karna-"+name))
    shutil.copyfile(historical/"LUNAR_PHASES.md", out/"data/LUNAR_PHASES.md")
    for name in ("summary.json", "centers.csv", "evidence.csv", "diagnostics.csv"):
        shutil.copyfile(root/"benchmarks/ss-lunar-phases"/name, out/"data"/("phases-"+name))
    shutil.copyfile(historical/"LUNAR_RESAMPLING.md", out/"data/LUNAR_RESAMPLING.md")
    for name in ("resampling.json", "refits.csv", "resampled-1500.csv", "resampled-1800.csv", "resampled-2011.csv"):
        shutil.copyfile(root/"benchmarks/ss-lunar-phases"/name, out/"data"/("phases-"+name))
    shutil.copyfile(historical/"LUNAR_COUPLING.md", out/"data/LUNAR_COUPLING.md")
    for name in ("summary.json", "geometry-1500.csv", "geometry-1800.csv", "geometry-2011.csv"):
        shutil.copyfile(root/"benchmarks/ss-lunar-coupling"/name, out/"data"/("coupling-"+name))
    shutil.copyfile(historical/"LUNAR_INVERSE.md", out/"data/LUNAR_INVERSE.md")
    for name in ("summary.json", "calibration.csv", "decades.csv", "native.csv", "matched.csv"):
        shutil.copyfile(root/"benchmarks/ss-lunar-inverse"/name, out/"data"/("inverse-"+name))
    shutil.copyfile(historical/"LUNAR_REFLECTION.md", out/"data/LUNAR_REFLECTION.md")
    for name in ("ss.json", "carrier.json", "comparison.json", "turns.csv"):
        shutil.copyfile(root/"benchmarks/ss-lunar-reflection"/name, out/"data"/("reflection-"+name))
    shutil.copyfile(historical/"LUNAR_TURNS.md", out/"data/LUNAR_TURNS.md")
    for name in ("ss.json", "limits.json", "comparison.json", "replay.json"):
        shutil.copyfile(root/"benchmarks/ss-lunar-turns"/name, out/"data"/("turns-"+name))
    shutil.copyfile(historical/"MANDOCCA.md", out/"data/MANDOCCA.md")
    for name in ("freeze.json","native.json","comparison.json","native.jsonl","comparison.jsonl","apogees.csv"):
        shutil.copyfile(root/"benchmarks/ss-mandocca"/name, out/"data"/("mandocca-"+name))
    shutil.copyfile(historical/"JOINT_APSIS.md", out/"data/JOINT_APSIS.md")
    for name in ("native.json","peaks.json","comparison.json","native.jsonl","peaks.jsonl","comparison.jsonl"):
        shutil.copyfile(root/"benchmarks/ss-joint-apsis"/name, out/"data"/("joint-"+name))
    shutil.copyfile(historical/"KARNA_MOTION.md", out/"data/KARNA_MOTION.md")
    for name in ("native.json","comparison.json","native.jsonl","comparison.jsonl"):
        shutil.copyfile(root/"benchmarks/ss-karna-motion"/name, out/"data"/("karna-motion-"+name))
    shutil.copyfile(historical/"LUNAR_VELOCITY.md", out/"data/LUNAR_VELOCITY.md")
    for name in ("native.json","comparison.json","native.jsonl","comparison.jsonl"):
        shutil.copyfile(root/"benchmarks/ss-lunar-velocity"/name, out/"data"/("velocity-"+name))
    shutil.copyfile(historical/"INSTANT_SPEED.md", out/"data/INSTANT_SPEED.md")
    shutil.copyfile(root/"benchmarks/ss-instant-speed/speed-trace.csv", out/"data/speed-trace.csv")
    for name in ("native.json","comparison.json","native.jsonl","comparison.jsonl"):
        shutil.copyfile(root/"benchmarks/ss-instant-speed"/name, out/"data"/("speed-"+name))
    shutil.copyfile(historical/"LUNAR_LOOP.md", out/"data/LUNAR_LOOP.md")
    for name in ("native.json","comparison.json","native.jsonl","comparison.jsonl"):
        shutil.copyfile(root/"benchmarks/ss-lunar-loop"/name, out/"data"/("loop-"+name))
    build_atlas(out, content)
    assert len(list(out.glob('ss-chapter-*.html')))==14
    assert all((out/name).stat().st_size>0 for name in ('sector-clock.html','sector-clock.css','sector-data.js','sector-engine.js','sector-clock.js','atlas.css','atlas.js'))
if __name__=='__main__':main()

