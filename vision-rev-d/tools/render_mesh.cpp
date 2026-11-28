#include <cmath>
#include <algorithm>
extern "C" void draw(int w,int h,int n,float*p,unsigned char*c,float*d,unsigned char*img){
for(int i=0;i<n;i++){float*a=p+9*i,*b=a+3,*e=b+3,den=(b[1]-e[1])*(a[0]-e[0])+(e[0]-b[0])*(a[1]-e[1]);if(std::abs(den)<1e-7)continue;
int x0=std::max(0,(int)std::floor(std::min({a[0],b[0],e[0]}))),x1=std::min(w-1,(int)std::ceil(std::max({a[0],b[0],e[0]}))),y0=std::max(0,(int)std::floor(std::min({a[1],b[1],e[1]}))),y1=std::min(h-1,(int)std::ceil(std::max({a[1],b[1],e[1]})));
for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float dx=x+.5f-e[0],dy=y+.5f-e[1],u=((b[1]-e[1])*dx+(e[0]-b[0])*dy)/den,v=((e[1]-a[1])*dx+(a[0]-e[0])*dy)/den,t=1-u-v;if(std::min({u,v,t})<-.00001)continue;int k=y*w+x;float z=u*a[2]+v*b[2]+t*e[2];if(z>d[k]){d[k]=z;for(int j=0;j<3;j++)img[3*k+j]=c[3*i+j];}}}}
