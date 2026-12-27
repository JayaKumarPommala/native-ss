"""Conditional inverses of SS IV.1–5 and VI. No ephemeris or orbit corrections."""
import json
import math
import sys
from fractions import Fraction as Q
from pathlib import Path

from ss_recovered import ss_source_eclipse_rules as iv
from ss_recovered import ss_source_projection_rules as vi

# Burgess on IV.1, using the stated circumferences, not a revolution table.
MONTH = Q("27.32167416")
MEAN_SPEED = 360 / MONTH
SUN_SPEED = 360 / Q("365.25875648")
M0 = iv.lunar_angular_diameter(Q(iv.MOON_D))
S0 = iv.solar_on_lunar_orbit(Q(iv.SUN_D), sun_orbit_yojana=Q(4331500),
                             moon_orbit_yojana=Q(324000))["diameter_arcmin"]
E = Q(iv.EARTH_D, iv.MOON_D)
C = Q(iv.EARTH_D, iv.SUN_D)


def number(x):
    if isinstance(x, bool) or not isinstance(x, (int, float, Q)) or not math.isfinite(x):
        raise ValueError("finite numbers required")
    return Q(str(x))


def positive(x):
    x = number(x)
    if x <= 0:
        raise ValueError("positive value required")
    return x


def forward(moon_ratio, sun_ratio):
    """IV.1–5. Ratios of true to mean motions. Return M, S, U in arcminutes."""
    m, s = positive(moon_ratio), positive(sun_ratio)
    moon = iv.corrected_diameter(iv.MOON_D, m, 1)
    sun = iv.corrected_diameter(iv.SUN_D, s, 1)
    shadow = iv.shadow_diameter(sun, m, 1)
    if shadow["diameter_arcmin"] is None:
        raise ValueError("no positive umbra")
    return iv.lunar_angular_diameter(moon), S0*s, shadow["diameter_arcmin"]


def inverse(moon_arcmin, sun_arcmin, umbra_arcmin):
    """Keep inconsistent observed channels separate, including the closure error."""
    M, S, U = map(positive, (moon_arcmin, sun_arcmin, umbra_arcmin))
    s = S / S0
    inferred = (U + M0*(s-C)) / E
    return dict(moon_ratio=M/M0, sun_ratio=s, moon_ratio_from_shadow=inferred/M0,
                closure_arcmin=U - E*M + M0*(s-C))


def diameters(outer_arcmin, inner_arcmin):
    """VI.3, 17–22 for total lunar eclipses. Same drawing scale and fixed disks."""
    outer, inner = positive(outer_arcmin), positive(inner_arcmin)
    if outer <= inner:
        raise ValueError("outer contact separation must exceed inner")
    return outer-inner, outer+inner


def longitude_amplitude(period_days, disk_semiaxis_arcmin):
    """Conditional sinusoid only. Input is an isolated spectral semiamplitude."""
    d = number(disk_semiaxis_arcmin)
    if d < 0:
        raise ValueError("amplitude cannot be negative")
    return float(MEAN_SPEED * positive(period_days) * d / M0) / math.tau


def tilt(longitude_step_deg, ingress_y_arcmin, egress_y_arcmin):
    """Local plane from VI.8 reversed lunar ordinates and an absolute Moon step."""
    a = math.radians(float(number(longitude_step_deg) % 360))
    y1, y2 = number(ingress_y_arcmin), number(egress_y_arcmin)
    if max(abs(y1), abs(y2)) >= 90*60:
        raise ValueError("polar or invalid latitude")
    if abs(math.sin(a)) < 1e-12:
        raise ValueError("parallel longitudes do not determine the plane")
    u, v = (math.tan(math.radians(-float(y)/60)) for y in (y1, y2))
    return math.degrees(math.atan(math.hypot(u, (v-u*math.cos(a))/math.sin(a))))


def chord_plane(moon_arcmin, sun_arcmin, umbra_arcmin, ingress_y_arcmin, egress_y_arcmin):
    """VI.6–8 projected chord plus IV disk ratios. Constant rates over the eclipse."""
    m, s, u = map(positive, (moon_arcmin, sun_arcmin, umbra_arcmin))
    points = []
    for stage, y in (("ingress", ingress_y_arcmin), ("egress", egress_y_arcmin)):
        # In the local ecliptic frame, undo any drawing rotation before calling.
        point = vi.contact_projection("lunar", stage, 0., -float(number(y)), float(m), float(u))
        if point["status"] != "COMPUTED":
            raise ValueError(point["reason"])
        points.append(point["signed_longitudinal_distance"])
    return signed_plane(m, s, ingress_y_arcmin, egress_y_arcmin, *points)


def signed_plane(moon_arcmin, sun_arcmin, ingress_y_arcmin, egress_y_arcmin,
                 ingress_x_arcmin, egress_x_arcmin, elapsed_days=None):
    """Use both signed coordinates if available, including same-side contacts."""
    m, s = positive(moon_arcmin), positive(sun_arcmin)
    moon, sun = MEAN_SPEED*m/M0, SUN_SPEED*s/S0
    if moon <= sun:
        raise ValueError("expected Moon to overtake shadow")
    relative = float(number(ingress_x_arcmin)-number(egress_x_arcmin))/60
    if relative <= 0:
        raise ValueError("expected positive relative displacement")
    if elapsed_days is None:
        step = relative * float(moon/(moon-sun))
    else:
        # The observed time interval makes the lunar speed proxy redundant.
        step = relative + float(sun * positive(elapsed_days))
    if not 0 < step < 180:
        raise ValueError("invalid lunar displacement for a short eclipse")
    return dict(relative_step_deg=relative, moon_step_deg=step,
                local_tilt_deg=tilt(step, ingress_y_arcmin, egress_y_arcmin))


def run(req):
    allowed = {"mode", "observations", "isolated_disk_signal"}
    if req.keys() - allowed or req.get("mode") != "ss_lunar_amplitudes":
        raise ValueError("expected ss_lunar_amplitudes input without overrides")
    results, inclinations = [], []
    for obs in req.get("observations", []):
        if ("inner_arcmin" in obs) == ("moon_arcmin" in obs):
            raise ValueError("supply either inner contact or a measured lunar disk")
        if "inner_arcmin" in obs:
            M, U = diameters(obs["outer_arcmin"], obs["inner_arcmin"])
        else:
            M = positive(obs["moon_arcmin"])
            U = 2*positive(obs["outer_arcmin"])-M
        row = dict(moon_arcmin=float(M), umbra_arcmin=float(U))
        row.update({k: float(v) for k, v in inverse(M, obs["sun_arcmin"], U).items()})
        if "plane" in obs:
            plane = obs["plane"]
            if "ingress_x_arcmin" in plane or "egress_x_arcmin" in plane:
                if not {"ingress_x_arcmin", "egress_x_arcmin"} <= plane.keys():
                    raise ValueError("both horizontal offsets required")
                row.update(signed_plane(M, obs["sun_arcmin"], **plane))
            else:
                row.update(chord_plane(M, obs["sun_arcmin"], U, **plane))
            inclinations.append(row["local_tilt_deg"])
        results.append(row)
    signal = req.get("isolated_disk_signal")
    return dict(source="SS IV.1–5, VI and commentary", observations=results,
                independent_evection_deg=None, independent_inclination_amplitude_deg=None,
                status="UNDERDETERMINED_BY_SOURCE",
                conditional_longitude_deg=longitude_amplitude(**signal) if signal is not None else None,
                sampled_tilt_half_range_deg=(max(inclinations)-min(inclinations))/2
                if len(inclinations) >= 2 else None)


if __name__ == "__main__":
    print(json.dumps(run(json.loads(Path(sys.argv[1]).read_text())), indent=2, allow_nan=False))
