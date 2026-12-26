"""Independent high-precision SS I–II oracle. No native-ss imports.

Constants from SS I.29–44, I.45–58, II.17–22, II.34–38,
I.68–70 and II.56–57. Two declared table variants, same source epoch.
The analytical sine option is a mathematical sensitivity analysis only.
"""
from fractions import Fraction
from bisect import bisect_right
import mpmath as mp

mp.mp.dps=70
F=Fraction
BODIES=('SUN','MOON','MERCURY','VENUS','MARS','JUPITER','SATURN')
CIVIL=1582237828-4320000
CREATION_YEARS=6*71*4320000+8*1728000+27*4320000-47400*360+1296000+864000
KALI_CREATION_DAYS=F(CREATION_YEARS*CIVIL,4320000)
REV={'SUN':4320000,'MOON':57753336,'MARS':2296832,'MERCURY':4320000,'VENUS':4320000,
     'MERCURY_FAST':17937060,'VENUS_FAST':7022376,'JUPITER':364220,'SATURN':146568,
     'MOON_APSIS':488203,'MOON_NODE':-232238}
SLOW={'SUN_APSIS':387,'MARS_APSIS':204,'MERCURY_APSIS':368,'JUPITER_APSIS':900,
      'VENUS_APSIS':535,'SATURN_APSIS':39,'MARS_NODE':-214,'MERCURY_NODE':-488,
      'JUPITER_NODE':-174,'VENUS_NODE':-903,'SATURN_NODE':-662}
JYA={
'V4_DECLARED':(0,225,449,671,890,1105,1315,1520,1719,1910,2093,2267,2431,2585,2728,2859,2978,3084,3179,3256,3321,3372,3401,3431,3438),
'UNVE_R94_DECLARED':(0,225,449,671,890,1105,1315,1520,1719,1910,2093,2267,2431,2585,2728,2859,2978,3084,3177,3256,3321,3372,3409,3431,3438)}
# Circumferences, at 0°/90° anomaly.
MANDA={'SUN':(14,F(41,3)),'MOON':(32,F(95,3)),'MERCURY':(30,28),'VENUS':(12,11),
       'MARS':(75,72),'JUPITER':(33,32),'SATURN':(49,48)}
SIGHRA={'MERCURY':(133,132),'VENUS':(262,260),'MARS':(235,232),'JUPITER':(70,72),'SATURN':(39,40)}
LAT={'SUN':0,'MOON':270,'MERCURY':120,'VENUS':120,'MARS':90,'JUPITER':60,'SATURN':120}
INNER={'MERCURY','VENUS'}
R=mp.mpf(3438); STEP=mp.mpf('3.75')
# Build full circular table once, hence no folding in evaluation.
FULL={k:tuple(t[i] for i in range(24))+tuple(t[i] for i in range(24,0,-1))+
        tuple(-t[i] for i in range(24))+tuple(-t[i] for i in range(24, -1,-1)) for k,t in JYA.items()}
def m(x):
    f=F(x);return mp.mpf(f.numerator)/f.denominator

def rate(name):
    return F(360*REV[name],CIVIL) if name in REV else F(360*SLOW[name],1000*CIVIL)

def phase(name,d):
    return m((F(d)+KALI_CREATION_DAYS)*rate(name)%360)

def jy(angle,w):
    if w=='CONTINUOUS':return R*mp.sin(mp.radians(angle))
    t=angle%360/STEP
    i=int(t);f=t-i
    tab=FULL[w]
    return tab[i]*(1-f)+tab[i+1]*f

def inv(y,w):
    if w=='CONTINUOUS':return mp.degrees(mp.asin(y/R))
    sign=-1 if y<0 else 1; y=abs(y)
    table=JYA[w];i=min(23,bisect_right(table,y)-1)
    return sign*STEP*(i+(y-table[i])/(table[i+1]-table[i]))

def equation(body,longitude,reference,w,kind):
    anomaly=reference-longitude
    j=jy(anomaly,w)/R
    a,b=(MANDA if kind=='M' else SIGHRA)[body]
    radius=(m(a)+(m(b)-m(a))*abs(j))/360
    ordinate=j*radius
    if kind=='M':return inv(R*ordinate,w),R
    abscissa=1+radius*jy(anomaly+90,w)/R
    hyp=mp.sqrt(abscissa**2+ordinate**2)
    return inv(R*ordinate/hyp,w),R*hyp

def state(day,body,w):
    mean=phase(body,day)
    aps=phase(body+'_APSIS',day)
    if body in SIGHRA:
        fast=phase(body+'_FAST' if body in INNER else 'SUN',day)
        d1,_=equation(body,mean,fast,w,'S')
        d2,_=equation(body,mean+d1/2,aps,w,'M')
        d3,_=equation(body,mean+(d1+d2)/2,aps,w,'M')
        d4,h=equation(body,mean+d3,fast,w,'S')
        longitude=(mean+d3+d4)%360
        nd=phase(body+'_NODE',day)
        corrected=(nd-d3 if body in INNER else nd+d4)%360
        latitude=jy((fast if body in INNER else longitude)-corrected,w)*LAT[body]/h
    else:
        d3,_=equation(body,mean,aps,w,'M')
        longitude=(mean+d3)%360
        corrected=phase('MOON_NODE',day) if body=='MOON' else None
        latitude=jy(longitude-corrected,w)*LAT[body]/R if body=='MOON' else mp.mpf(0)
    return longitude,latitude,mean,corrected

def diff(a,b):return (a-b+180)%360-180

def velocity(day,body,w,h=F(1,10000)):
    return diff(state(day+h,body,w)[0],state(day-h,body,w)[0])*60/m(2*h)
