"""Exact extracted R94 ss_geometry.disks and constants; no other geometry imported."""
import math
SUN_D=6500;MOON_D=480;EARTH_D=1600;YOJANA_PER_ARCMIN=15

def disks(vs,vm):
    if not all(math.isfinite(v) and v>0 for v in (vs,vm)):raise ValueError('positive true/mean daily motion ratios required')
    ds=SUN_D*vs;dm=MOON_D*vm;shadow=EARTH_D*vm-(ds-EARTH_D)*MOON_D/SUN_D
    # IV.4–5 sign follows Burgess worked example: subtract projected excess of solar diameter.
    return {'sun_deg':ds*4320000/57753336/900,'moon_deg':dm/900,'umbra_deg':shadow/900,'earth_corrected_yojana':EARTH_D*vm}
