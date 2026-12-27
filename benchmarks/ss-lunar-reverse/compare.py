"""External tests. Swiss Ephemeris never supplies a constant to the native model."""
import csv
import json
import math
from pathlib import Path
import swisseph as swe

from ss_accuracy import lunar_amplitudes as iv, lunar_reverse as reverse

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/"ss-lunar-amplitudes"
BASE = swe.FLG_MOSEPH | swe.FLG_TRUEPOS | swe.FLG_NONUT | swe.FLG_SPEED
N = float(iv.MEAN_SPEED)


def positions(t):
    polar, flags = swe.calc_ut(t,swe.MOON,BASE)
    cart, flags2 = swe.calc_ut(t,swe.MOON,BASE | swe.FLG_XYZ)
    if flags & BASE != BASE or flags2 & (BASE | swe.FLG_XYZ) != BASE | swe.FLG_XYZ:
        raise ArithmeticError("unexpected Swiss flags")
    x,y,z,u,v,w = cart
    hz = x*v-y*u
    radius = math.hypot(x,y,z)
    pole = math.degrees(math.atan2(math.hypot(y*w-z*v,z*u-x*w),abs(hz)))
    d = swe.pheno_ut(t,swe.MOON,swe.FLG_MOSEPH)[3]*60
    return (t,polar[0],polar[1],polar[3],radius,hz,pole,d)


def analyze(rows, period, tilt_period):
    """Resolve the measured shortfall into signed contributions at one frequency."""
    t,lon,lat,speed,r,hz,pole,disk = zip(*rows)
    def wave(series):
        return reverse.project(series,period)
    q = [d/float(iv.M0) for d in disk]
    rate = [x/N for x in speed]
    coslat = [math.cos(math.radians(b)) for b in lat]
    # Dimensionless log-vectors. The projection annihilates constant offsets.
    log_speed = wave([math.log(v) for v in rate])
    log_disk = wave([math.log(v) for v in q])
    radial = wave([-math.log(x) for x in r])
    projected = wave([-2*math.log(x) for x in coslat])
    areal = wave([math.log(x) for x in hz])
    ref = wave(rate)
    proxy = wave(q)
    def signed(z):
        return 100*(z/ref).real
    def degrees(z):
        return abs(z)*N*period/math.tau
    terms = {
        "linear_disk":signed(proxy),
        "disk_to_log":signed(log_disk-proxy),
        "angular_disk_to_inverse_range":signed(radial-log_disk),
        "second_inverse_range_factor":signed(radial),
        "latitude_projection":signed(projected),
        "projected_areal_rate":signed(areal),
        "log_to_speed":signed(ref-log_speed),
    }
    square = wave([x*x for x in q])
    variants = [reverse.commentary_disk(d) for d in disk]
    k = [float(row["manda_karna_over_radius"]) for row in variants]
    shortcut = [float(row["shortcut_speed_deg_day"])/N for row in variants]
    range_error = wave([math.log(v) for v in k])+radial
    # A scalar semiamplitude can conceal a phase offset. Also test daily errors.
    def mae(values):
        return math.fsum(abs(x*N-y) for x,y in zip(values,speed))/len(speed)
    return dict(days=len(rows), period_days=period, inclination_days=tilt_period,
        shortcut_evection_deg=degrees(wave(shortcut)),
        inverse_disk_log_range_mismatch_pct=100*abs(range_error/radial),
        linear_disk_deg=degrees(proxy), square_disk_deg=degrees(square),
        speed_equivalent_deg=degrees(ref), pole_amplitude_deg=abs(reverse.project(pole,tilt_period)),
        linear_speed_mae_deg_day=mae(q), square_speed_mae_deg_day=mae([x*x for x in q]),
        phase_offset_deg=math.degrees(math.atan2((proxy/ref).imag,(proxy/ref).real)),
        contributions_pct=terms, sum_pct=math.fsum(terms.values()),
        max_kinematic_error_deg_day=max(abs(math.degrees(h/(rho*c)**2)-v)
                                        for h,rho,c,v in zip(hz,r,coslat,speed)),
        log_identity_residual=abs(log_speed-2*radial-projected-areal))


def main():
    previous = json.loads((OLD/"summary.json").read_text())["spectra"]["full"]
    summary = {"backend":"Swiss Ephemeris "+swe.version+" / Moshier", "flags":BASE,
               "literal":reverse.run({"mode":"ss_lunar_reverse"}), "windows":{}}
    for start in [1500,1800,2011]:
        first, last = (int(swe.julday(y,1,1,0)+0.5) for y in (start,start+20))
        rows = [positions(i-0.5) for i in range(first,last)]
        block = analyze(rows,reverse.P,reverse.T)
        block["directions_only"] = reverse.from_directions([row[:3] for row in rows])
        summary["windows"][str(start)] = block
        if start == 2011:
            replay = analyze(rows,previous["evection_days"],previous["inclination_days"])
            replay["longitude_deg"] = previous["swiss_longitude_deg"]
            replay["shortfall_pct"] = 100*(1-replay["linear_disk_deg"]/replay["longitude_deg"])
            if abs(replay["linear_disk_deg"]-previous["iv_proxy_deg"]) > 1e-10:
                raise ArithmeticError("failed to replicate prior inversion")
            summary["prior_frequency_replay"] = replay
            with (HERE/"geometry.csv").open("w",newline="") as out:
                writer = csv.writer(out,lineterminator="\n")
                writer.writerow(["jd_ut","latitude_deg","range_au","hz_au2_per_day"])
                for row in rows:
                    writer.writerow([row[i] for i in (0,2,4,5)])
    (HERE/"summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
