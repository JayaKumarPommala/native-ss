#include <cmath>
#include <cstdint>
#include <algorithm>
extern "C" int dbm_close(double* q,uint8_t* op,int n,double tol){
 for(int k=0;k<n;k++)for(int i=0;i<n;i++)for(int j=0;j<n;j++){
  double a=q[i*n+k]+q[k*n+j],b=q[i*n+j];uint8_t s=op[i*n+k]||op[k*n+j];
  if(a<b-tol){q[i*n+j]=a;op[i*n+j]=s;}else if(std::isfinite(a)&&std::isfinite(b)&&std::abs(a-b)<=tol){/* Do not tighten a numerically equivalent edge: repeated closure otherwise amplifies tiny negative rounding cycles. */ op[i*n+j]|=s;}
 }
 for(int i=0;i<n;i++){if(q[i*n+i]<-tol)return 0;if(op[i*n+i]&&q[i*n+i]<=tol)return -1;}
 for(int i=0;i<n;i++){q[i*n+i]=0;op[i*n+i]=0;}
 return 1;
}
