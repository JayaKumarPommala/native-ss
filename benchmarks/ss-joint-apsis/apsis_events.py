"""Locate each modeled maximum of geocentric lunar distance with the changing radius."""
from datetime import date
from fractions import Fraction as Q
import math

from diagnostics import event,main,require,stage
import joint_apsis as j
from ss_accuracy import lunar_phases as ph


def events(year,kind):
    origin = ph.AXIS-ph.ep.KALI_DAYS
    start = date(year,1,1).toordinal()+Q('1721424.5')-origin
    stop = date(year+20,1,1).toordinal()+Q('1721424.5')-origin
    speed = ph.L-ph.A
    h = j.prev.angular_response('REPOSITORY')
    rows = []
    for k in range(math.floor(start*speed/360),math.ceil(stop*speed/360)+1):
        center = 360*k/speed
        x0 = math.radians(((ph.S-ph.A)*center)%360)
        def place(dt):
            x = x0+math.radians(ph.S-ph.A)*dt
            v = math.radians(speed)*dt
            z,_,delta,_ = j.trial(math.pi+v,x,j.mk.TABLE,h,kind)
            return z.real,v+z.imag,x,delta
        def radius(t):
            return place(t)[0]
        # Search an entire anomalistic cycle before refining the dominant maximum.
        step = float(360/speed)/48
        grid = [radius(i*step) for i in range(-24,25)]
        idx = grid.index(max(grid))-24
        require(abs(idx)<24,'EDGE_PEAK',cycle=k,trial=kind)
        a,b = (idx-1)*step,(idx+1)*step
        for _ in range(46):
            p,q = (2*a+b)/3,(a+2*b)/3
            if radius(p)<radius(q):
                a = p
            else:
                b = q
        dt = (a+b)/2
        if start<=center+Q(str(dt))<stop:
            r,offset,x,delta = place(dt)
            require(r+1e-10>=max(grid) and r>max(radius(dt-.01),radius(dt+.01)),
                    'APOGEE_BRACKET',cycle=k,trial=kind)
            rows.append(dict(axis_deg=math.degrees(2*x)%360,offset_deg=math.degrees(offset),
                             log_radius=r,peak_minus_input_deg=math.degrees(offset-delta)))
    return rows


def fit(rows):
    angle = j.prev.harmonic(rows)
    radius = j.prev.harmonic([dict(axis_deg=r['axis_deg'],offset_deg=r['log_radius']) for r in rows])
    return dict(samples=len(rows),offset_deg=angle['amplitude_deg'],offset_sin_deg=angle['sin_deg'],
                log_radius=radius['amplitude_deg'],log_radius_cos=radius['cos_deg'])


def simulate():
    result = {}
    for year in j.rs.YEARS:
        result[str(year)] = records = {}
        for name in j.TRIALS:
            with stage('maxima',year=year,trial=name):
                rows = events(year,name)
                data = fit(rows)
                data['largest_peak_direction_difference_deg'] = max(abs(x['peak_minus_input_deg']) for x in rows)
                event('PEAKS',year=year,trial=name,**data)
                records[name] = data
    return dict(windows=result)


if __name__=='__main__':
    main(simulate)
