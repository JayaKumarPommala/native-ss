'''Received SS longitude reconstruction; NumPy only, no ephemeris runtime. Civil epoch convention retained.''' 
import numpy as np
D=1577917828; E=588465.5-(75+46/60)/360; CREATION=1955880000; SUN=4320000
J=np.array([0,225,449,671,890,1105,1315,1520,1719,1910,2093,2267,2431,2585,2728,2859,2978,3084,3177,3256,3321,3372,3409,3431,3438],dtype=float)
P={'Mercury':(17937060,368,30,28,133,132,True),'Venus':(7022376,535,12,11,262,260,True),'Mars':(2296832,204,75,72,235,232,False),'Jupiter':(364220,900,33,32,70,72,False),'Saturn':(146568,39,49,48,39,40,False)}
def wrap(x):return (x+180)%360-180
def sine(a,table):
 a=wrap(a);q=np.minimum(abs(a),180-abs(a));return np.sign(a)*np.interp(q,np.arange(25)*3.75,J)/3438 if table else np.sin(np.deg2rad(a))
def arc(x,table):
 x=np.clip(x,-1,1);return np.sign(x)*np.interp(abs(x)*3438,J,np.arange(25)*3.75) if table else np.rad2deg(np.arcsin(x))
def correction(k,e,o,table,sighra=False):
 s=sine(k,table);p=e+(o-e)*abs(s);y=p*s/360
 if not sighra:return arc(y,table),p
 x=1+p*sine(k+90,table)/360;h=np.hypot(x,y);return arc(y/h,table),h
def stages(L,C,A,p,table=True):
 _,_,me,mo,se,so,_=p
 f1,_=correction(C-L,se,so,table,True);l1=L+f1/2
 f2,_=correction(A-l1,me,mo,table);l2=l1+f2/2
 f3,mp=correction(A-l2,me,mo,table);l3=L+f3
 f4,h=correction(C-l3,se,so,table,True)
 return l3+f4,(f1,f2,f3,f4,l1,l2,l3,mp,h)
def mean(t,name):
 n,a,*_,inner=P[name];d=np.asarray(t)-E;S=(d*SUN/D%1)*360;T=(d*n/D%1)*360
 A=((CREATION/4320000000+d/(1000*D))*a%1)*360
 return (S,T,A) if inner else (T,S,A)
def position(t,name,table=True):return stages(*mean(t,name),P[name],table)[0]
def speed(t,name,table=True,h=.002):
 x=position(t,name,table);return (wrap(position(t-2*h,name,table)-x)-8*wrap(position(t-h,name,table)-x)+8*wrap(position(t+h,name,table)-x)-wrap(position(t+2*h,name,table)-x))/(12*h)
def traditional_speed(t,name,table=True):
 p=P[name];n,a,*_,inner=p;L,C,A=mean(t,name);_,z=stages(L,C,A,p,table);q=abs(wrap(A-z[5]));j=np.minimum(23,(np.minimum(q,180-q)/3.75).astype(int));c=(J[j+1]-J[j])/225*np.where(q<=90,1,-1)
 v=360*(SUN if inner else n)/D;w=360*(n if inner else SUN)/D
 m=v-v*c*z[7]/360
 return m+(w-m)*(z[8]-1)/z[8]
