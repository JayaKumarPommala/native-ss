"""Cross-variant parity for batched five-birth state and daylight-cell evaluation."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("variant", choices=("baseline", "optimized"))
ap.add_argument("--output", required=True)
args = ap.parse_args()
sys.path.insert(0, str(ROOT / args.variant))
from chronology import a_cells, daylight
from variable_phase import FreePhase
from native_model import D, EPS

rng = np.random.default_rng(2026122502)
hashes = {}
state_values = 0
cell_cases = 0
daylight_days = 0

def digest_array(value):
    return hashlib.sha256(np.asarray(value).tobytes()).hexdigest()

def canonical(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

# Both numerics, both ayana signs, near both ends of the integer phase domain,
# and the historical regression seed. No dates or constants are adjusted.
for numerics in ("table", "smooth"):
    for sign in (-1, 1):
        for i, (day, slow) in enumerate(((0,0),(D-1,999),(42692305,391),(123456789,500))):
            m = FreePhase(numerics, sign, day, slow, float(np.degrees(EPS)))
            key = f"{numerics}/{sign}/{i}"
            times = np.sort(rng.uniform(-1500,1500,(131,5)),axis=1)
            # Perfectly identical rows and one adjacent representable time.
            times[1] = times[0]
            times[2] = times[0]
            times[2,2] = np.nextafter(times[2,2], np.inf)
            times[3] = [-740., -1., 0., 1e-10, 1000.]
            state = m.state(times)
            rows = [m.state(row) for row in times]
            for name, value in state.items():
                reference = np.stack([row[name] for row in rows])
                assert value.tobytes() == reference.tobytes(), (key,name)
                hashes[key+"/state/"+name] = digest_array(value)
                state_values += value.size
            venus = m.graha(times,"Venus")
            reference = np.stack([m.graha(row,"Venus") for row in times])
            assert venus.tobytes() == reference.tobytes(), (key,"Venus")
            hashes[key+"/Venus"] = digest_array(venus)
            state_values += venus.size

            # Same independent scalar-day brackets vs a deduplicated day array.
            days = np.array([-742.,-741.,-20.,-19.,-1.,0.,1.,20.,21.,740.])
            dawn,dusk = daylight(m,days)
            separated = [daylight(m,np.array([d])) for d in days]
            for side, value in enumerate((dawn,dusk)):
                reference = np.concatenate([row[side] for row in separated])
                assert value.tobytes() == reference.tobytes(), (key,"daylight",side)
                hashes[key+f"/daylight/{side}"] = digest_array(value)
            daylight_days += len(days)

            # Two intervals per model: one spanning many lunar cells, one narrow.
            # The original root counters and the complete interval list must match.
            for j,(lo,hi) in enumerate(((-140.5,125.25),(5.0,5.25))):
                stats=Counter()
                cells=a_cells(m,lo,hi,{0,1,2},stats)
                hashes[key+f"/cells/{j}"]=canonical([cells,dict(stats)])
                cell_cases+=1

result=dict(variant=args.variant, state_values=int(state_values),daylight_days=daylight_days,
            cell_cases=cell_cases,hashes=hashes)
Path(args.output).write_text(json.dumps(result,indent=2)+"\n")
print(args.variant, state_values, "chart values",daylight_days,"daylight days",cell_cases,"cell cases")
