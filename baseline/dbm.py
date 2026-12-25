"""Strict/open bound DBM, q[i,j] upper bound on coordinate j minus i.
C++ Floyd-Warshall, 1e-10-day comparison tolerance; report near-zero strict cycles.
"""
import ctypes as C
from pathlib import Path
import numpy as np
lib=C.CDLL(str(Path(__file__).with_name('libdbm.so')));cl=lib.dbm_close
cl.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_double];cl.restype=C.c_int
TOL=1e-10
class DBM:
 def __init__(self,n=8,q=None,o=None):
  self.q=np.full((n,n),np.inf) if q is None else np.array(q,dtype=np.float64,order='C',copy=True);self.o=np.zeros((n,n),np.uint8) if o is None else np.array(o,dtype=np.uint8,order='C',copy=True);np.fill_diagonal(self.q,0)
 def copy(self):return DBM(len(self.q),self.q,self.o)
 def add(self,i,j,v,strict=False):
  if v<self.q[i,j]-TOL:self.q[i,j]=v;self.o[i,j]=strict
  elif abs(v-self.q[i,j])<=TOL:self.q[i,j]=min(v,self.q[i,j]);self.o[i,j]|=strict
 def interval(self,i,j,l,h,lop=False,hop=True):self.add(i,j,h,hop);self.add(j,i,-l,lop)
 def close(self):
  return cl(self.q.ctypes.data,self.o.ctypes.data,len(self.q),TOL)
 def bounds(self,i,j):return (-self.q[j,i],self.q[i,j],bool(self.o[j,i]),bool(self.o[i,j]))
 def witness(self):
  # Midpoint of earliest and latest feasible coordinate vectors. For non-degenerate
  # strict bounds this can touch a strict edge: construct an interior via tiny tightening.
  q=self.q.copy();q[self.o!=0]-=1e-9
  z=DBM(len(q),q,np.zeros_like(self.o));status=z.close()
  if status==1:x=(-z.q[:,0]+z.q[0,:])/2
  else:x=(-self.q[:,0]+self.q[0,:])/2
  gap=x[None,:]-x[:,None]-self.q
  if np.any(gap>1e-8) or np.any(gap[self.o!=0]>=-1e-12):
   return None
  return x
