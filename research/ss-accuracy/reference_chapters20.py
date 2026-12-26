"""Independent SS chapter arithmetic. No imports from native-ss.

Inputs and assumptions explicit; these are independent computational reference
calculations, not observed astronomy or a critical edition.
"""
from fractions import Fraction as F
import mpmath as mp
import independent_ss_reference as ref

R=mp.mpf(3438)
def m(x):return ref.m(x)
def jy(x,w):return ref.jy(x,w)
def arc(x,w):return ref.inv(x,w)
def angles(t,w,a,b=None):
    x=ref.state(t,a,w)[0]
    return (x-(ref.state(t,b,w)[0] if b else 0))%360

def ayana(t,first):
    u=(F(t)*600/ref.CIVIL)%1
    # Fold a cycle into four quarter-arcs, reversing direction at extremum.
    k=int(u*4);f=u*4-k
    sign=(1 if first=='ADD' else -1)
    return m(27*sign*(f if k==0 else 1-f if k==1 else -f if k==2 else f-1))

def declination(t,w,first):
    return arc(1397*jy(ref.state(t,'SUN',w)[0]+ayana(t,first),w)/R,w)

def daylight(lat,dec,w):
    lat=m(lat)
    j,c=jy(lat,w),jy(90-lat,w)
    s,d=jy(dec,w),jy(90-dec,w)
    if c==0:
        if dec==0:return None
        return mp.mpf(21600 if lat*dec>0 else 0)
    # Literal XII polar boundary precedes the tabular ordinary-horizon branch.
    if abs(dec)>=90-abs(lat) and lat*dec!=0:return mp.mpf(21600 if lat*dec>0 else 0)
    y=R*j*s/(c*d)
    if abs(y)>R:return mp.mpf(21600 if y>0 else 0)
    return 10800+120*arc(y,w)

def shadow(lat,dec,w):
    z=m(lat)-dec
    if abs(z)>=90:return None
    h=12*R/jy(90-z,w)
    return mp.sqrt(h*h-144)

def diameters(vs,vm):
    s=6500*m(vs)/m(ref.rate('SUN')*60)
    moon=480*m(vm)/m(ref.rate('MOON')*60)
    earth=1600*m(vm)/m(ref.rate('MOON')*60)
    return s*4320000/57753336/15,moon/15,(earth-(s-1600)*480/6500)/15

def parallax(sun,reference,k,mean,w,rule):
    k=m(k);s=m(sun);a=m(reference)
    lambana=(4/R)*jy(s-a,w)*mp.sqrt(1-(k/R)**2)
    avanati={'MEAN_MOTION':m(mean)*k/(15*R),'DIVIDE_70':k/70,'MULTIPLY_49':49*k/R}[rule]
    return lambana,avanati

def contact_residual(h,params,w,radius,kind):
    S,M,N,vs,vm,vn=map(m,params[:6]);h=m(h)
    x=(vm-vs)*h;y=270*jy(M-N+(vm-vn)*h/60,w)/R
    if kind=='SOLAR':
        reference,vr,k,mean,rule=params[6:]
        L,V=parallax(F(mp.nstr(S+vs*h/60,69)),F(mp.nstr(m(reference)+m(vr)*h,69)),k,mean,w,rule)
        x+=(vm-vs)*L/60;y+=V
    return x*x+y*y-radius*radius

def circle(points):
    # Solve linear bisectors independently in matrix form.
    a,b,c=[mp.matrix([m(x) for x in pt]) for pt in points]
    d=mp.matrix([[2*(b[i]-a[i]) for i in range(2)],
                 [2*(c[i]-a[i]) for i in range(2)]])
    rhs=mp.matrix([(b.T*b)[0]-(a.T*a)[0],(c.T*c)[0]-(a.T*a)[0]])
    center=mp.lu_solve(d,rhs)
    delta=center-a
    return center,mp.sqrt((delta.T*delta)[0])

def rising_time(angle,table):
    # Local ascensional equivalent from a sum of lengths of intersected signs.
    x=F(angle)%360
    full=sum(F(v) for v in table[:int(x//30)])
    return full+(x%30)*F(table[int(x//30)])/30

def heliacal_time(sun,body,table,horizon):
    shift=180 if horizon=='WEST' else 0
    d=(rising_time(F(body)+shift,table)-rising_time(F(sun)+shift,table)+10800)%21600-10800
    return d/60 if horizon=='WEST' else -d/60

def lunar_portion(elongation,diameter):
    x=F(elongation)%360;d=F(diameter)
    return ('BRIGHT',x*d/180) if x<=180 else ('DARK',(x-180)*d/180)

def moon_horn(sun_dec,moon_dec,lat,hyp,w):
    l=m(lat);ds=m(moon_dec)-m(sun_dec)
    x=(12*jy(l,w)-m(hyp)*jy(ds,w))/jy(90-l,w)
    return x,mp.sqrt(x*x+144)

def pata_half(a,b,v,u):return (F(a)+F(b))/(2*(F(u)-F(v)))

def ring(radius,declination,w):
    r=m(radius);y=r*jy(m(declination),w)/R
    return y,mp.sqrt(r*r-y*y)

def solar_boundary(n):return F(180+86*n)%360
