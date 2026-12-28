"""Interval selection for the two floating-point lunar diagnostics."""
import math

STEP = math.tau/96


def cell(angle):
    """Undo roundoff from degree conversion, angle subtraction and division by STEP.

    The small guard is in floating-point table indices, including across the wrap.
    Away from knots leave the interpolated fraction exactly as computed.
    """
    t = (angle/STEP) % 96
    nearest = round(t)
    return float(nearest % 96) if abs(t-nearest) <= 4*math.ulp(96.) else t
