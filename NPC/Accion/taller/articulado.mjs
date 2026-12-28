import mango from './mango.json' with {type:'json'}
import {posicion} from './medidas.mjs'
import {fk,rot,inv,mul,mas,menos,por,largo,norma,ejes,punto,cruz,puntoEn,dedos,GRADO,X,Y,Z,I,ry,slerp,curva,lim} from './motor.mjs'
import {qentre} from '../../Cuerpo/mates.mjs'
export function tomaMango(d,j){
 const a=mango[d.id][j],[x,y,u,v]=a,eje=norma([u,v,j==13?1:-1])
 return {a,eje,p:[x/1000,y/1000,0],q:ejes(cruz(eje,X),eje)}
}
const exp=v=>{const h=largo(v),s=h?Math.sin(h/2)/h:.5;return [v[0]*s,v[1]*s,v[2]*s,Math.cos(h/2)]}
const log=(a,b)=>{const q=mul(a,inv(b)),l=Math.hypot(...q.slice(0,3));return por(q,(q[3]<0?-2:2)*(l?Math.atan2(l,Math.abs(q[3]))/l:1))}
const suma=(a,b,t=1)=>{for(let i=0;i<a.length;i++)a[i]+=b[i]*t}
const producto=(a,b)=>{let r=0;for(let i=0;i<a.length;i++)r+=a[i]*b[i];return r}
// Optimización conjunta en el espacio tangente de las rotaciones locales.
// Cada fuerza de contacto se propaga como momento hasta la clavícula.
export function articular(d,nombre,f){
 const sacar=nombre=='sacar_el_bate',ids=[10,11,12,13,33,34,35,36],n=f.length
 const E=[tomaMango(d,13),tomaMango(d,36)]
 const inicio=sacar?f.findIndex(x=>x.objetos[0].hueso==13):0
 const segunda=sacar?Math.round((d.m?.711:.902)*(n-1)):0
 const originales=f.map(a=>ids.map(j=>a.q[j]))
 const blancos=f.map(a=>{const b=posicion(a.w,a.objetos[0]);return {...b,y:rot(b.q,Y)}})
 const girar=(x,dir,t)=>x.map((a,i)=>a.map((q,j)=>{
  const k=24*i+3*j
  return mul(exp([t*dir[k],t*dir[k+1],t*dir[k+2]]),q)
 }))
 const angulos=f.map(({w})=>{const [x,,z]=menos(w[34].p,w[11].p);return Math.atan2(-z,x)})
 function evalua(x,peso){
  let coste=0
  const g=new Float64Array(24*n)
  for(const [i,a] of f.entries()){
   const w=a.w,q=x[i],o=blancos[i],r=24*i
   const anclas=[]
   for(let h=0;h<8;h++){
    const j=ids[h],padre=w[d.huesos[j].padre]
    w[j]={p:puntoEn(padre,d.huesos[j].t),q:mul(padre.q,q[h])}
    const k=r+h*3,art=h%4
    function giro(v,anterior,c,l=0){
     const m=largo(v),error=m-l
     if(error<=0)return
     coste+=.5*c*error*error
     const grad=por(v,c*error/m)
     for(let u=0;u<3;u++){g[k+u]+=grad[u];if(anterior)g[k-24+u]-=grad[u]}
    }
    giro(log(q[h],originales[i][h]),false,[.163,.031,.009,.001][art])
    if(i){
     const v=log(q[h],x[i-1][h])
     giro(v,true,.048)
     giro(v,true,peso*.29,.423)
    }
    if(art==2){
     const v=log(q[h],I)
     if(v[2]>-.035||v[2]<-2.636)giro([0,0,v[2]-lim(v[2],-2.636,-.035)],false,peso)
    }
    if(art!=3)continue
    const l=h>>2,e=E[l],eje=rot(w[j].q,e.eje),p=puntoEn(w[j],e.p)
    const met=norma(d.huesos[j+7].t),ejeMano=rot(q[h],met)
    const ang=Math.acos(lim(ejeMano[0],-1,1))
    if(ang>.536)giro(por(norma(cruz(X,ejeMano)),ang),false,peso*.22,.536)
    anclas.push({p,eje,j})
   }
   // Conservar el rumbo original de la línea de los hombros.
   const [dx,,dz]=menos(w[34].p,w[11].p)
   let delta=Math.atan2(-dz,dx)-angulos[i]
   delta-=2*Math.PI*Math.round(delta/(2*Math.PI))
   const error=delta-lim(delta,-.002,.002),c=peso*.065
   coste+=.5*c*error*error
   for(const j of [10,33]){
    const fuerzaLateral=por([dz,0,-dx],(j==33?1:-1)*c*error/(dx*dx+dz*dz))
    const momento=rot(inv(w[d.huesos[j].padre].q),cruz(menos(w[j+1].p,w[j].p),fuerzaLateral))
    for(let k=0;k<3;k++)g[r+(j==33?12:0)+k]+=momento[k]
   }
   function fuerza(h,F,T){
    const {p,j}=anclas[h]
    for(let b=0;b<4;b++){
     const a=j-b,k=r+3*(h*4+3-b)
     const momento=rot(inv(w[d.huesos[a].padre].q),mas(T,cruz(menos(p,w[a].p),F)))
     for(let u=0;u<3;u++)g[k+u]+=momento[u]
    }
   }
   const [A,B]=anclas
   const ajusta=(v,c)=>{coste+=.5*c*punto(v,v);return por(v,c)}
   if(i>=inicio){
    const F=ajusta(menos(A.p,o.p),8),T=cruz(A.eje,ajusta(menos(A.eje,o.y),2.6))
    fuerza(0,F,T)
   }
   if(i>=segunda){
    const distancia=.098
    const F=ajusta(menos(mas(A.p,A.eje,-distancia),B.p),peso*4)
    const V=ajusta(menos(A.eje,B.eje),peso*.093)
    fuerza(0,F,cruz(A.eje,mas(V,F,-distancia)))
    fuerza(1,por(F,-1),cruz(B.eje,por(V,-1)))
   }
  }
  for(let i=6;i<g.length;i+=12)g[i]=g[i+1]=0
  return {coste,g}
 }
 let x=originales
 for(const [peso,pasos] of [[6,90],[85,100],[1500,140],[45000,220]]){
  let a=evalua(x,peso),hist=[]
  for(let paso=0;paso<pasos;paso++){
   const dir=a.g.slice()
   for(let k=hist.length-1;k>=0;k--){const b=hist[k];b.alfa=producto(dir,b.s)/b.sy;suma(dir,b.y,-b.alfa)}
   const u=hist.at(-1),tam=u?u.sy/producto(u.y,u.y):.17/peso
   for(let k=0;k<dir.length;k++)dir[k]*=-tam
   for(const b of hist)suma(dir,b.s,-b.alfa-producto(dir,b.y)/b.sy)
   let t=1,b,y
   for(let k=0;k<12;k++){
    y=girar(x,dir,t);b=evalua(y,peso)
    if(b.coste<a.coste)break
    t*=.5
   }
   if(!(b.coste<a.coste))break
   const s=dir.map(z=>z*t),v=b.g.slice()
   suma(v,a.g,-1)
   const sy=producto(s,v)
   if(sy>1e-14){hist.push({s,y:v,sy});if(hist.length>10)hist.shift()}
   x=y;a=b
  }
  if(process.env.COSTE)console.error(peso,a.coste)
 }
 for(const [i,a] of f.entries()){
  ids.forEach((j,k)=>a.q[j]=x[i][k])
  for(const [l,j,k] of [[0,13,-1],[1,36,1]]){
   const h=l?segunda:inicio
   const t=sacar?curva(i,h,h+8):1
   dedos(a.q,d.huesos,j,k,t,'agarre',E[l].a,d.id)
  }
  a.w=fk(d,a.q,a.pel)
  if(i>=inicio)a.objetos=[{nombre:'bate',hueso:13,posicion:E[0].p,giro:E[0].q}]
  else if(i>=inicio-9){
   const b=a.objetos[0],u=curva(i,inicio-9,inicio)
   b.posicion=mas(b.posicion,menos(puntoEn(a.w[13],E[0].p),b.posicion),u)
   b.giro=slerp(b.giro,mul(a.w[13].q,E[0].q),u)
  }
 }
 return f
}
