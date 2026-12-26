"""Opt-in bounded tracing and always-on numerical failure detection.

Tracing never changes a tolerance, an astronomical constant, or a pruning
decision. Log records identify observation vs derived relationship. A genuine
numerical fault raises instead of becoming a misleading no-match result.
"""
import logging
import numpy as np

LOG = logging.getLogger("ss.birth_workflow.diagnostics")


def finite(value, *, stage, constraint=None, native_day=None):
    """Reject NaN/inf before it can silently affect a boolean mask."""
    arr = np.asarray(value)
    bad = ~np.isfinite(arr)
    if np.any(bad):
        index = int(np.flatnonzero(bad)[0])
        day = None if native_day is None else float(np.asarray(native_day).reshape(-1)[min(index, np.size(native_day)-1)])
        LOG.error("NUMERIC_NONFINITE stage=%s constraint=%s native_day=%s bad_count=%d first_value=%s",
                  stage, constraint, day, int(np.sum(bad)), arr.reshape(-1)[index])
        raise ArithmeticError(f"nonfinite SS value in {stage}: {constraint}")


class IntervalTrace:
    """Aggregate first exclusions; store at most one representative per gate."""
    def __init__(self, order):
        self.rows = {}
        for c, derived in order:
            key = (derived, c.id)
            self.rows[key] = {
                "id": c.id, "kind": c.kind, "arguments": list(c.args),
                "derived_relationship": derived, "target_center": c.center,
                "half_width": c.radius, "unit": c.unit, "intervals_entering": 0,
                "intervals_excluded": 0, "intervals_passing_necessary_check": 0,
                "closest_certified_rejection": None,
            }

    def record(self, c, derived, alive, rejected, seg, mid, values, dmin, excursion):
        row = self.rows[(derived, c.id)]
        entered = int(np.sum(alive))
        count = int(np.sum(rejected))
        row["intervals_entering"] += entered
        row["intervals_excluded"] += count
        row["intervals_passing_necessary_check"] += entered-count
        if not count:
            return
        indices = np.flatnonzero(rejected)
        lower = dmin[indices]-excursion[indices]
        j = int(np.argmin(lower))
        i = int(indices[j])
        example = {"start_native_day": float(seg[i, 0]), "end_native_day": float(seg[i, 1]),
                   "mid_native_day": float(mid[i]),
                   "predicted_midpoint": float(values[i]),
                   "absolute_residual_lower_bound": float(lower[j]),
                   "excess_over_allowed": float(lower[j]-c.radius),
                   "motion_excursion_bound": float(excursion[i])}
        old = row["closest_certified_rejection"]
        if old is None or example["excess_over_allowed"] < old["excess_over_allowed"]:
            row["closest_certified_rejection"] = example
        LOG.debug("INTERVAL_REJECTION id=%s kind=%s derived=%s entering=%d rejected=%d min_excess=%g unit=%s",
                  c.id, c.kind, derived, entered, count, example["excess_over_allowed"], c.unit)

    def finish(self, total_rejected):
        rows = list(self.rows.values())
        attributed = sum(r["intervals_excluded"] for r in rows)
        if attributed != total_rejected:
            LOG.error("REJECTION_ACCOUNTING_MISMATCH actual=%d attributed=%d", total_rejected, attributed)
            raise ArithmeticError("interval rejection accounting mismatch")
        for row in rows:
            example = row["closest_certified_rejection"]
            LOG.info("TRUE_GATE id=%s kind=%s derived=%s args=%s entering=%d excluded=%d passed=%d min_excess=%s unit=%s",
                     row["id"], row["kind"], row["derived_relationship"], row["arguments"],
                     row["intervals_entering"], row["intervals_excluded"],
                     row["intervals_passing_necessary_check"],
                     None if example is None else example["excess_over_allowed"], row["unit"])
        return {"qualification": "First excluding gate per evaluated interval, not a causal diagnosis of the astronomy.",
                "first_exclusion_count": attributed, "gates": rows}
