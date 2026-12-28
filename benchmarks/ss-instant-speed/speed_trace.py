"""Trace a ±15 degree sector around the quarter of the anomalistic cycle."""
import csv
import math
import sys

import instant_speed as ss
from diagnostics import verify


def trace():
    for i in range(240):
        deg = 75+(i+.5)/8
        m = math.radians(deg)
        yield [deg,*(60*math.degrees(value) for value in
                     (ss.local(m)[1],ss.forward(m-ss.W/2),ss.commentary(m-ss.W/2)))]


if __name__=='__main__':
    verify()
    writer = csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(['M_deg','local_arcmin_day','centered_arcmin_day','scaled_centered_arcmin_day'])
    writer.writerows(trace())
