"""Off-node SS control. Run with PYTHONPATH=optimized, no Swiss dependency."""
import json
from collections import Counter

import numpy as np

from native_model import wrap
from ss_accuracy import exact
from ss_accuracy.birth_workflow import WitnessNative
from ss_accuracy.pata_inverse import BODIES, EPOCH, recover_pata

CENTER = 1115108.5 - EPOCH
DAYS = 2511 * exact.CIVIL / exact.LUNAR_MONTHS
MODEL = WitnessNative("RANGANATHA_RECURRENCE", 1)


def sample(body, offset):
    # Change of sign brackets each crossing. Test slightly off the crossing
    # so a constant zero-latitude inverse cannot pass this control.
    grid = np.arange(CENTER-DAYS/2, CENTER+DAYS/2+1)
    north = MODEL.beta(grid, body) >= 0
    indices = np.flatnonzero(north[:-1] != north[1:])
    lo = grid[indices]
    hi = lo+1
    for _ in range(34):
        mid = (lo+hi)/2
        same = (MODEL.beta(mid, body) >= 0) == north[indices]
        lo, hi = np.where(same, mid, lo), np.where(same, hi, mid)
    keep = lo < CENTER+DAYS/2
    times = lo[keep]+offset
    ayana = MODEL.ayana(times)
    solar = (MODEL.graha(times, "Sun")+ayana) % 360
    lon = (MODEL.graha(times, body)+ayana) % 360
    dec = MODEL.inv(MODEL.sine(lon)*1397/exact.RADIUS) + MODEL.beta(times, body)
    nodes = MODEL.mean_node(times, body)
    counts = Counter()
    for t, up, s, l, delta, node in zip(times, ~north[indices[keep]], solar, lon, dec, nodes):
        result = recover_pata(
            body=body, witness=MODEL.witness, ayana_sign=1,
            time={"jd_ut": t+EPOCH}, site={"latitude_deg": 23+10/60, "longitude_deg": 75+47/60},
            direction="ASCENDING" if up else "DESCENDING", longitude_deg=l,
            sun_longitude_deg=s, reading={"declination_deg": delta})
        differences = [abs(wrap(c["node_sidereal_deg"]-node)) for c in result["candidates"]]
        if not differences or min(differences) > 1e-6:
            raise AssertionError((body, t, differences))
        counts[result["status"]] += 1
    return dict(counts)


if __name__ == "__main__":
    # Approximate periods only set the sampling offsets, never model inputs.
    periods = (27.22, 88, 225, 687, 4333, 10760)
    print(json.dumps({k: sample(k, p/64) for k, p in zip(BODIES, periods)}, indent=2))
