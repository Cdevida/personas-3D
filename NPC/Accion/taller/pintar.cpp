#include <algorithm>
#include <cmath>
using namespace std;
extern "C" void pintar(int ancho,int alto,unsigned char* imagen,float* fondo,int n,int* caras,float* p,float* uv,int w,int h,unsigned char* tex){
 for(int i=0;i<n;++i){
 int a=caras[3*i],b=caras[3*i+1],c=caras[3*i+2];
 float *A=p+3*a,*B=p+3*b,*C=p+3*c;
 float x=B[0]-A[0],y=B[1]-A[1],z=B[2]-A[2],u=C[0]-A[0],v=C[1]-A[1],r=C[2]-A[2];
 float det=x*v-u*y,nx=y*r-z*v,ny=z*u-x*r;
 if(abs(det)<.001)continue;
 float luz=.66+.58*max(0.f,(-.35f*nx-.78f*ny+.51f*det)*(det<0?-1:1)/sqrt(nx*nx+ny*ny+det*det));
 int x0=max(0,(int)min({A[0],B[0],C[0]})),x1=min(ancho-1,(int)max({A[0],B[0],C[0]}));
 int y0=max(0,(int)min({A[1],B[1],C[1]})),y1=min(alto-1,(int)max({A[1],B[1],C[1]}));
 for(int j=y0;j<=y1;++j)for(int k=x0;k<=x1;++k){
 float s=((k-A[0])*v-(j-A[1])*u)/det,t=((j-A[1])*x-(k-A[0])*y)/det;
 if(s<0||t<0||s+t>1)continue;
 int l=j*ancho+k;
 float profundidad=A[2]+s*z+t*r;
 if(profundidad<=fondo[l])continue;
 auto coord=[&](int i,int escala){float f=uv[a*2+i]*(1-s-t)+s*uv[b*2+i]+t*uv[c*2+i];return (int)((f-floor(f))*escala)%escala;};
 auto color=tex+4*(coord(0,w)+w*coord(1,h));
 if(color[3]<100)continue;
 fondo[l]=profundidad;
 for(int m=0;m<3;m++)imagen[l*3+m]=min(255.f,color[m]*luz+5);
 }
 }}
