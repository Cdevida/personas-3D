// Tela por posiciones (XPBD): estirado, cizalla, flexión, choque contra un campo de distancia y roce consigo misma.
// tela entrada.bin salida.bin · todo en metros, z arriba.
#include <cstdio>
#include <vector>
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <unordered_map>
using namespace std;typedef float R;
struct V{R x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}static inline V operator*(V a,R k){return{a.x*k,a.y*k,a.z*k};}
static inline R dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline R len(V a){return sqrtf(dot(a,a));}
struct Campo{int n[3];R o[3],h;vector<R>d;R v(V p,V*g)const{R f[3]={(p.x-o[0])/h,(p.y-o[1])/h,(p.z-o[2])/h};int i[3];for(int k=0;k<3;k++){if(f[k]<0||f[k]>=n[k]-1.001f){if(g)*g={0,0,0};return 1;}i[k]=(int)f[k];f[k]-=i[k];}
 auto D=[&](int a,int b,int c){return d[((size_t)(i[0]+a)*n[1]+i[1]+b)*n[2]+i[2]+c];};R c[2][2][2];for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int e=0;e<2;e++)c[a][b][e]=D(a,b,e);
 R x=f[0],y=f[1],z=f[2];auto L=[](R a,R b,R t){return a+(b-a)*t;};
 R c00=L(c[0][0][0],c[1][0][0],x),c10=L(c[0][1][0],c[1][1][0],x),c01=L(c[0][0][1],c[1][0][1],x),c11=L(c[0][1][1],c[1][1][1],x);R r=L(L(c00,c10,y),L(c01,c11,y),z);
 if(g){R gx=L(L(c[1][0][0]-c[0][0][0],c[1][1][0]-c[0][1][0],y),L(c[1][0][1]-c[0][0][1],c[1][1][1]-c[0][1][1],y),z);R gy=L(c10-c00,c11-c01,z);R gz=L(c01,c11,y)-L(c00,c10,y);V q={gx,gy,gz};R l=len(q);*g=l>1e-9f?q*(1/l):V{0,0,1};}return r;}};
struct C{int a,b;R l,k;}; // k: flexibilidad (compliance)
int main(int c,char**v){FILE*f=fopen(v[1],"rb");int32_t h[8];R p[16];fread(h,4,8,f);fread(p,4,16,f);int n=h[0],m=h[1],cuadros=h[2],sub=h[3],propia=h[4];
 vector<V>x(n),x0,ve(n,V{0,0,0});vector<R>w(n),gr(n);vector<C>K(m);fread(x.data(),12,n,f);fread(w.data(),4,n,f);fread(gr.data(),4,n,f);fread(K.data(),16,m,f);
 Campo S;fread(S.n,4,3,f);fread(S.o,4,3,f);fread(&S.h,4,1,f);S.d.resize((size_t)S.n[0]*S.n[1]*S.n[2]);fread(S.d.data(),4,S.d.size(),f);
 vector<int>grupo(n);fread(grupo.data(),4,n,f);fclose(f);
 R dt=p[0]/sub,g=p[1],mu=p[2],amort=p[3],gp=p[4];x0=x;vector<V>an=x,ini=x;
 vector<vector<int>>ve1(n);for(auto&q:K){ve1[q.a].push_back(q.b);ve1[q.b].push_back(q.a);}for(auto&q:ve1)sort(q.begin(),q.end());
 vector<pair<int,int>>par;
 for(int t=0;t<cuadros;t++){
  if(propia){par.clear();R ce=gp*2.f;unordered_map<int64_t,vector<int>>T;T.reserve(n);auto key=[&](int a,int b,int c){return((int64_t)(a+4096)<<26)|((int64_t)(b+4096)<<13)|(c+4096);};
   for(int i=0;i<n;i++)T[key((int)floorf(x[i].x/ce),(int)floorf(x[i].y/ce),(int)floorf(x[i].z/ce))].push_back(i);
   for(int i=0;i<n;i++){int a=(int)floorf(x[i].x/ce),b=(int)floorf(x[i].y/ce),e=(int)floorf(x[i].z/ce);for(int u=-1;u<2;u++)for(int s=-1;s<2;s++)for(int r=-1;r<2;r++){auto it=T.find(key(a+u,b+s,e+r));if(it==T.end())continue;for(int j:it->second)if(j>i&&len(x[i]-x[j])<ce&&len(ini[i]-ini[j])>gp*1.6f&&!binary_search(ve1[i].begin(),ve1[i].end(),j))par.push_back({i,j});}}}
  R ga=g*min(1.f,(t+1)/ (R)max(1,(int)p[5]));
  for(int s=0;s<sub;s++){
   for(int i=0;i<n;i++){an[i]=x[i];if(w[i]>0){ve[i].z-=ga*dt;x[i]=x[i]+ve[i]*dt;}}
   for(auto&q:K){R wa=w[q.a],wb=w[q.b],W=wa+wb;if(W==0)continue;V d=x[q.a]-x[q.b];R l=len(d);if(l<1e-9f)continue;R C_=l-q.l;R al=q.k/(dt*dt);if(q.k<0){/*flexión*/al=-q.k/(dt*dt);}R la=-C_/(W+al);d=d*(la/l);x[q.a]=x[q.a]+d*wa;x[q.b]=x[q.b]-d*wb;}
   if(propia)for(auto&q:par){V d=x[q.first]-x[q.second];R l=len(d);if(l<gp&&l>1e-9f){R W=w[q.first]+w[q.second];if(W==0)continue;d=d*((gp-l)/(l*W)*.6f);x[q.first]=x[q.first]+d*w[q.first];x[q.second]=x[q.second]-d*w[q.second];}}
   for(int i=0;i<n;i++)if(w[i]>0){V N;R d=S.v(x[i],&N);if(d<gr[i]){R pe=gr[i]-d;pe=min(pe,.004f);x[i]=x[i]+N*pe;V mo=x[i]-an[i];V ta=mo-N*dot(mo,N);R l=len(ta);R fr=mu*pe;if(l>1e-9f)x[i]=x[i]-ta*min(1.f,fr/l);}}
   R am=exp(-amort*dt);for(int i=0;i<n;i++)if(w[i]>0){ve[i]=(x[i]-an[i])*(am/dt);R l=len(ve[i]);if(l>3)ve[i]=ve[i]*(3/l);}
  }
  if(t%40==39||t==cuadros-1){R mx=0,pe=0;int de=0;double E=0;for(int i=0;i<n;i++){mx=max(mx,len(ve[i]));R d=S.v(x[i],0);if(d<.0005f&&w[i]>0){de++;pe=max(pe,-d);}}for(auto&q:K)if(q.k>=0)E+=fabs(len(x[q.a]-x[q.b])/q.l-1);printf("%d vel %.3f dentro %d (%.1f mm) estirado medio %.3f pares %zu\n",t+1,mx,de,pe*1000,E/m,par.size());fflush(stdout);}
 }
 f=fopen(v[2],"wb");fwrite(x.data(),12,n,f);fclose(f);}
