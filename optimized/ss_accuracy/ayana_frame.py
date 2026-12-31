"""Opt-in III.9–10 frame convention; the default R94 core stays unchanged."""
from fractions import Fraction
from . import r94_workflows, ss_only


class CommentarySubtractCore(r94_workflows.Core):
    """Use the existing, explicitly declared SUBTRACT ayana convention.

    Its historical epoch and universal applicability remain unverified. It
    changes only orientation-dependent calculations, not mean/true phases.
    """
    def ayana(self, t):
        return float(ss_only.ayanamsa(Fraction(t)-r94_workflows.EPOCH,
                                     first_correction='SUBTRACT')['ayanamsa_deg'])
