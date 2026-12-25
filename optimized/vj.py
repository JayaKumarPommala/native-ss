import numpy as np
S0=293+1/3; S=360*5/1830; M=360*67/1830; E=M-S; Y=366
def lon(t,v):return (S0+v*t)%360
def intersect(a,b,c,d):return max(a,c),min(b,d)
def starwins(lo,hi,l,h):
 for k in range(int(np.floor((S0+M*lo-h)/360))-1,int(np.ceil((S0+M*hi-l)/360))+1):
  a,b=intersect(lo,hi,(k*360+l-S0)/M,(k*360+h-S0)/M)
  if a<b:yield a,b
def phases(lo,hi,l,h):
 for k in range(int(np.floor(E*lo/360))-1,int(np.ceil(E*hi/360))+1):
  a,b=intersect(lo,hi,(k*360+l)/E,(k*360+h)/E)
  if a<b:yield a,b,k
def month(k,typ,dark,idx):
 if typ==2:return None
 fm=lon((360*(k+(typ==1 and dark))+180)/E,M)
 return (306+2/3<=fm<346+2/3) if idx==0 else (133+1/3<=fm<173+1/3)
def solwin(lo,hi,l,h):
 for n in range(int(np.floor((S0+S*lo-h)/360))-1,int(np.ceil((S0+S*hi-l)/360))+1):
  a,b=intersect(lo,hi,(n*360+l-S0)/S,(n*360+h-S0)/S)
  if a<b:yield a,b
def bhwins(lo,hi,p):
 for a,b,k in phases(lo,hi,*((144,156) if p==0 else (324,336))):
  yield from starwins(a,b,120,133+1/3)
def arwins(lo,hi,typ):
 for a,b in starwins(lo,hi,133+1/3,160):
  if typ==2:yield from solwin(a,b,300,330)
  else:
   for c,d,k in phases(a,b,0,180):
    if month(k,typ,False,1):yield c,d
   for c,d,k in phases(a,b,180,360):
    if month(k,typ,True,1):yield c,d
# Variables: zero,Y,B,K,H,A,T,R; D[i,j] upper bound t_j-t_i
def solve(windows,cap=None,minyr=True,year=None):
 d=np.full((8,8),np.inf);np.fill_diagonal(d,0)
 def c(i,j,v):d[i,j]=min(d[i,j],v)
 for i,(l,h) in enumerate(windows,1):c(0,i,h);c(i,0,-l)
 for i in range(1,6):c(i+1,i,-1e-7)
 if minyr:c(5,4,-Y)
 for i,age in [(1,16),(4,15),(5,14),(6,13)]:
  c(i,7,(age+1)*Y-1e-7);c(7,i,-age*Y)
 if cap is not None:c(1,6,cap)
 if year is not None:
  for i,off in [(1,0),(4,1),(5,2),(6,3)]:
   c(0,i,(year+off+1)*Y-1e-7);c(i,0,-(year+off)*Y)
 for k in range(8):d=np.minimum(d,d[:,k,None]+d[None,k,:])
 if np.diag(d).min() < -1e-7:return None
 # earliest feasible vector
 a=-d[:,0]
 return d,a
def main():
 for typ in range(3):
  for p in range(2):
   count=0;capcount=0;nom=0;nommn=np.full(6,np.inf);nommx=np.full(6,-np.inf);nomex=None;mn=np.full(6,np.inf);mx=np.full(6,-np.inf);best=None;pairs=set()
   for a,b,k in phases(0,1830,60,72):
    for B in starwins(a,b,186+2/3,200):
     if typ!=2 and not month(k,typ,False,0):continue
     for B in ([B] if typ!=2 else list(solwin(*B,120,150))):
      for c,d,kk in phases((k*360+264)/E,((k+1)*360)/E,264,276):
       if k!=kk or typ!=2 and not month(kk,typ,True,0):continue
       for K in starwins(c,d,40,53+1/3):
        for K in ([K] if typ!=2 else list(solwin(*K,120,150))):
         # Harshana yoga: both longitudes in known signs, no wrap of sum after mod.
         # S0+S*t + S0+M*t modulo 360
         q0=2*S0+(S+M)*K[0];q1=2*S0+(S+M)*K[1]
         for n in range(int(q0//360)-1,int(q1//360)+2):
          K2=intersect(*K,(360*n+173+1/3-2*S0)/(S+M),(360*n+186+2/3-2*S0)/(S+M))
          if K2[0]>=K2[1]:continue
          for H in bhwins(K2[0],B[1]+2*Y,p):
           for A in arwins(H[0]+Y,H[1]+2*Y,typ):
            for yy in starwins(H[0]-2*Y,B[1],226+2/3,240):
             z=solve([yy,B,K2,H,A])
             if z is None:continue
             D,t=z;count+=1;pairs.add(k+1)
             pr=[(1,2),(2,3),(3,4),(4,5),(5,6),(1,6)]
             mn=np.minimum(mn,[-D[j,i] for i,j in pr]);mx=np.maximum(mx,[D[i,j] for i,j in pr])
             zc=solve([yy,B,K2,H,A],3*Y)
             if zc is not None:capcount+=1
             if best is None and zc is not None:best=zc[1]
             for yr in range(int(yy[0]//Y),int(yy[1]//Y)+1):
              zn=solve([yy,B,K2,H,A],year=yr)
              if zn is None:continue
              nom+=1;D,t=zn
              nommn=np.minimum(nommn,[-D[j,i] for i,j in pr]);nommx=np.maximum(nommx,[D[i,j] for i,j in pr])
              if nomex is None:nomex=t

   print('VJ convention',typ,'paksha',p,'chains',count,'cap3',capcount,'lunations',pairs,'min',mn,'max',mx,'nominal',nom,'nom_min',nommn,'nom_max',nommx,'nom_example',nomex,flush=True)
if __name__=='__main__':main()
