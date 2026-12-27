"""Upper bound for any reassignment of SS lunar epicycle size at fixed anomaly."""
from fractions import Fraction as Q
import json
import math

from ss_accuracy import planet_rules as p, ss_only as ss


def bound(witness):
    hi,lo = (Q(x)/360 for x in p.MP['MOON'])
    if not 0<lo<hi<1:
        raise ValueError('invalid lunar epicycle range')
    table = p.e.TABLES[ss.wkey(witness)]
    # Only table intervals reached by the lunar bhujaphala enter the inverse slope.
    active = [(a,b) for a,b in zip(table,table[1:]) if a<=hi*ss.R]
    slope = math.radians(15/4)*float(ss.R)/min(b-a for a,b in active)
    # k,j are signed jyā values divided by R. Both are bounded by one.
    width = float((hi-lo)/2)
    radius = width*math.sqrt(2)/float(1-hi)
    arc = width*slope
    return dict(rho_min=str(lo),rho_max=str(hi),half_span=str((hi-lo)/2),
                inverse_slope_rad=slope,max_log_radius_change=radius,max_angle_change_deg=math.degrees(arc),
                each_turn_upper=math.hypot(arc,radius),angle_semiamplitude_upper_deg=math.degrees(2*arc),
                raw_continuous_positive=-2*float(hi-lo)/(3*math.pi),
                raw_continuous_negative=-float(hi)+2*float(hi-lo)/math.pi)


if __name__=='__main__':
    print(json.dumps({w:bound(w) for w in ss.WITNESSES},indent=2,allow_nan=False))
