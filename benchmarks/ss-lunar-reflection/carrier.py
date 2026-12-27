"""Independent control at the ordinary anomalistic period, before solar coupling."""
import cmath
from fractions import Fraction as Q
import json
import math

from ss_accuracy import manda_karna as mk, ss_only as ss


def describe(lon,radius):
    if abs(radius)<1e-12:
        raise ValueError('unresolved range component')
    return dict(longitude_deg=math.degrees(abs(lon)),log_range=abs(radius),
                gain=abs(lon/radius),phase_deg=math.degrees(cmath.phase(lon/radius)))


def control(witness,n=960):
    if type(n) is not int or n<=0 or n%96:
        raise ValueError('expected whole jyā intervals')
    samples = [mk.geometry(180-Q(360*j,n),witness) for j in range(n)]
    def harmonic(values):
        return 2*sum(v*cmath.exp(-1j*math.tau*j/n) for j,v in enumerate(values))/n
    def lon(key):
        return harmonic(math.radians(g[key]) for g in samples)
    def distance(key):
        return harmonic(math.log(g[key]/mk.R) for g in samples)
    return dict(printed_arc=describe(lon('manda_deg'),distance('karna')),
                projected_arc=describe(lon('projected_manda_deg'),distance('karna')),
                fixed_sine=describe(lon('manda_deg'),distance('fixed_sine_karna')))


if __name__=='__main__':
    print(json.dumps({w:control(w) for w in ss.WITNESSES},indent=2,allow_nan=False))
