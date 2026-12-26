"""Calendar labels for the inherited V4 native mean-civil epoch.

No historical timezone, delta-T, or modern ephemeris inference. Astronomical
years use year 0 = 1 BCE. Gregorian labels are proleptic.
"""
import math
from native_model import EPOCH

REFERENCE_LONGITUDE_DEG = 75.78
SECONDS_PER_DAY = 86400
EPOCH_JD = EPOCH - .5 - REFERENCE_LONGITUDE_DEG / 360

def jdn(year, month, day):
    a=(14-month)//12
    y=year+4800-a
    m=month+12*a-3
    return day+(153*m+2)//5+365*y+y//4-y//100+y//400-32045

def gregorian(j):
    # Invert the Gregorian integer day-number calculation (including BCE).
    a=j+32044;b=(4*a+3)//146097;c=a-146097*b//4
    d=(4*c+3)//1461;e=c-1461*d//4;m=(5*e+2)//153
    return 100*b+d-4800+m//10,m+3-12*(m//10),e-(153*m+2)//5+1

def year_range(start_year,end_year,offset_days=0):
    if type(start_year) is not int or type(end_year) is not int:
        raise ValueError('start_year/end_year must be integer astronomical years (0 = 1 BCE)')
    if not -10000<=start_year<=end_year<=10000 or end_year-start_year>10000:
        raise ValueError('supported calendar years -10000..10000, at most 10001 years per search')
    return (jdn(start_year,1,1)-.5-offset_days-EPOCH_JD,
            jdn(end_year+1,1,1)-.5-offset_days-EPOCH_JD)

def label(native_day,offset_days=0):
    # Report second-resolution labels only, not measured birth-time precision.
    jd=float(native_day)+EPOCH_JD+offset_days
    j=math.floor(jd+.5)
    seconds=round((jd+.5-j)*SECONDS_PER_DAY)
    if seconds==SECONDS_PER_DAY:j+=1;seconds=0
    y,m,d=gregorian(j)
    hh,rem=divmod(seconds,3600);mm,ss=divmod(rem,60)
    year_label=f'{y:04d}' if y>=0 else f'-{abs(y):04d}'
    return {'astronomical_year':y,'year':y if y>0 else 1-y,'era':'CE' if y>0 else 'BCE',
            'month':m,'day':d,'time':f'{hh:02d}:{mm:02d}:{ss:02d}',
            'iso_astronomical':f'{year_label}-{m:02d}-{d:02d}T{hh:02d}:{mm:02d}:{ss:02d}'}
