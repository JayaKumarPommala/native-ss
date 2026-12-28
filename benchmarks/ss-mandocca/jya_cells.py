"""Interval selection for the two floating-point lunar diagnostics."""
import math

STEP = math.tau/96


def cell(angle):
    """Undo roundoff from degree conversion, angle subtraction and division by STEP.

    The small guard is in floating-point table indices, including across the wrap.
    Away from knots leave the interpolated fraction exactly as computed.
    """
    raw = angle/STEP
    t = raw % 96
    nearest = round(t)
    # Modulo discards the turns, but not their conversion error.
    guard = 4*math.ulp(max(96.,abs(raw)))
    return float(nearest % 96) if abs(t-nearest) <= guard else t
