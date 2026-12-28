import {qentre,vuelta} from '../../Cuerpo/mates.mjs'
import agarres from "./agarres.json" with {type:"json"}
import {carga} from '../../Cuerpo/datos.mjs'
import {vertice,deformado,relativo,puntoEn} from '../../Cuerpo/malla.mjs'
import {lee,entre,rx,ry,rz,X,Y,Z,I} from './cmu.mjs'
import {qpor as mul,qinv as inv,qrota as rot, qbase,qmezcla as slerp,mas,menos,por,largo,norma,cruz,punto,suave,lim,GRADO} from '../../Cuerpo/mates.mjs'
export {entre,rx,ry,rz,X,Y,Z,I,mul,inv,rot,qbase,slerp,mas,menos,por,largo,norma,cruz,punto,suave,lim,GRADO,relativo,puntoEn}
export const ejes=(x,y)=>qbase(cruz(x,y),cruz(cruz(x,y),x))
export const giro=(y=0,x=0,z=0)=>mul(ry(y),mul(rx(x),rz(z)))
export const curva=(t,a,b)=>suave((t-a)/(b-a))
export const tramo=(t,a,b,c,d)=>curva(t,a,b)*curva(t,d,c)
export function arco(t,...claves){
 let j=0
 while(j<claves.length-2&&t>claves[j+1][0])j++
 const [a,...p]=claves[j],[b,...q]=claves[j+1],u=lim((t-a)/(b-a),0,1)
 return entre(p,q,suave(u))
}
export function modelo(id){
 const d=carga(id),h=d.huesos
 d.s=(largo(h[7].t)+largo(h[8].t))/.812
 d.m=d.sexo=='m'
 d.agarres=agarres[id]
 d.frente=rot(inv(fk(d,h.map(x=>x.q),h[0].t)[5].q),Z)
 d.vertices={}
 for(const a of d.malla.partes)for(const i of a.indices){
  let j=a.j[i*4]
  if(j==8||j==9||j==31||j==32||j>=13&&j<=28||j>=36&&j<=51){
   ;(d.vertices[j]??=[]).push(vertice(d.malla,a,i))
  }
 }
 return d
}
export function fk(d,q,pel){
 const w=[]
 d.huesos.forEach(({padre,t},i)=>w.push(padre<0?{p:pel,q:q[i]}:{p:puntoEn(w[padre],t),q:mul(w[padre].q,q[i])}))
 return w
}
export function muestra(d,c,i){
 return fk(d,c.q.map((a,j)=>a?a.slice(i*4,i*4+4):d.huesos[j].q),c.pelvis.slice(i*3,i*3+3))
}
const pie=ejes([0,-1,0],Z),tronco=[.5,.5,.5,.5]
export function preparar(d,[id,a,b,n,yaw]){
 const {pose}=lee(id),inicio=pose(a),fin=pose(b),base=pose(0)
 const escala=.812*d.s/largo(menos(base.LeftUpLeg.p,base.LeftFoot.p))
 const dir=menos(fin.Hips.p,inicio.Hips.p),frente=Math.hypot(dir[0],dir[2])*escala>.9?dir:rot(pose((a+b)/2).Hips.q,Z)
 const ajuste=ry(yaw==null?-Math.atan2(frente[0],frente[2]):yaw*GRADO)
 return i=>{
  const t=i/n,f=a+(b-a)*t,v=pose(f)
  for(const k in v){
   v[k].q=mul(ajuste,v[k].q)
   v[k].p=por(rot(ajuste,menos(v[k].p,[inicio.Hips.p[0],0,inicio.Hips.p[2]])),escala)
  }
  const {s,m}=d,r=v.Hips.p
  const p={d,i,t,n,v,s,m,r,raiz:v.Hips.q,torso:v.Spine1.q,cabeza:v.Head.q,objetos:[]}
  for(const [l,u,k] of [['R','Right',-1],['L','Left',1]]){
   const vec=(a,b)=>menos(v[u+a].p,v[u+b].p)
   const z=vec('ToeBase','Foot')
   const ang=Math.atan2(z[0],z[2]),inclinacion=Math.atan2(-z[1],Math.hypot(z[0],z[2]))-.31
   const codo=vec('ForeArm','Arm'),brazo=vec('Hand','Arm')
   const rodilla=vec('Leg','UpLeg'),pierna=vec('Foot','UpLeg')
   const polo=(a,b,c)=>norma(mas(menos(a,por(b,punto(a,b)/punto(b,b))),c,.07*s))
   p[l]={k,l,pie:v[u+'Foot'].p.slice(),qp:giro(ang,lim(inclinacion,-.65,1.3)),rod:polo(rodilla,pierna,rot(v.Hips.q,[k*.2,0,1])),
    mano:mas(r,vec('Hand','Arm')),codo:polo(codo,brazo,rot(p.torso,[k*.55,-1,-.35])),brazo,
    clav:rot(inv(p.torso),norma(vec('Arm','Shoulder'))),cierre:.24}
   p[l].mano=mas(v[u+'Arm'].p,brazo)
  }
  return p
 }
}
export function dedos(q,h,j,k,cierre,tipo,ajuste,id){
 for(let f=0;f<5;f++){
  const b=j+1+3*f
  const ang=tipo=='indice'&&f==1?[2,4,3]:tipo=='gatillo'&&f==1?[14,43,33]:
   tipo=='agarre'||tipo=='gatillo'?[50+f,76,45]:[78+f,96,60]
  for(let a=0;a<3;a++){
   const indice=tipo=='gatillo'&&f==1?{Policia_Mateo:[30,46,66,30],Policia_Lucia:[15,36,66,40],Policia_Ramon:[25,26,74,30],Ciudadana_Carmen:[10,36,66,30]}[id]:null
   const objetivo=indice?mul(ry(a?0:indice[0]*GRADO),rz(indice[1+a]*GRADO)):ajuste?f?rz(ajuste[8+3*(f-1)+a]*GRADO):[mul(rz(ajuste[4]),mul(ry(k*ajuste[5]),rx(-k*ajuste[6]))),rz(ajuste[7]),rz(ajuste[20]??.77)][a]:f?rz(ang[a]*GRADO):[mul(rz(.662),mul(ry(k*.236),rx(k*1.61))),rz(1.09),rz(.58)][a]
   const abierto=f?rz(.045):tipo=="palma"&&!a?mul(rz(-.24),h[b+a].q):h[b+a].q
   q[b+a]=slerp(abierto,objetivo,cierre)
  }
 }
}
export function resolver(p){
 const {d,r,s,raiz,torso,cabeza}=p,h=d.huesos,q=h.map(x=>x.q),w=[]
 function coloca(i,Q){
  let a=w[h[i].padre]
  if(Q)q[i]=a?mul(inv(a.q),Q):Q
  w[i]={p:a?puntoEn(a,h[i].t):r,q:Q??mul(a.q,q[i])}
 }
 coloca(0,mul(raiz,tronco))
 for(let i=1;i<=3;i++)coloca(i,mul(p.columna?.[i]??slerp(raiz,torso,[0,.08,.56,1][i]),mul(tronco,rz(-.04))))
 coloca(4,mul(p.cuello??torso,mul(tronco,rz(.24))))
 coloca(5,mul(cabeza,mul(tronco,rz(.2))))
 function cadena(j,meta,polo,tope){
  coloca(j)
  const a=largo(h[j+1].t),b=largo(h[j+2].t),v=menos(meta,w[j].p),x=norma(v)
  const ang=Math.acos(lim((punto(v,v)-a*a-b*b)/(2*a*b),Math.cos(tope*GRADO),.998))
  const alfa=Math.atan2(b*Math.sin(ang),a+b*Math.cos(ang))
  coloca(j,mul(ejes(x,polo),rz(alfa)))
  q[j+1]=rz(-ang);coloca(j+1)
 }
 for(const {k,pie:dest,rod,qp,clav,mano,codo,qm,cierre,tipo,brazo,captura} of [p.R,p.L]){
  const j=k<0?6:29
  cadena(j,dest,rod,144.8)
  coloca(j+2,mul(qp,pie));q[j+3]=rz(Math.PI/2);coloca(j+3)
  const eje=rot(torso,clav)
  coloca(j+4,ejes(eje,rot(torso,[0,0,-1])))
  const hombro=puntoEn(w[j+4],h[j+5].t)
  cadena(j+5,captura?mas(hombro,brazo):mano,codo,151.8)
  coloca(j+7,qm??mul(w[j+6].q,rx(p[k<0?"R":"L"].torsion??-k*1.38)))
  dedos(q,h,j+7,k,cierre,tipo,(tipo=="agarre"||tipo=="gatillo")?d.agarres[j+7]:null,d.id)
  for(let a=j+8;a<j+23;a++)coloca(a)
 }
 return {q,pel:r.slice(),w,objetos:p.objetos}
}
export function minimo(d,w,j){
 let y=Infinity
 for(const a of [j,j+1])for(const v of d.vertices[a]||[]){
  let h=0
  for(const peso of v.pesos){
   const {q,p}=w[peso.j],t=peso.v
   h+=peso.w*(p[1]+2*(q[0]*q[1]+q[2]*q[3])*t[0]+(1-2*(q[0]*q[0]+q[2]*q[2]))*t[1]+2*(q[1]*q[2]-q[0]*q[3])*t[2])
  }
  y=Math.min(y,h)
 }
 return y
}
function atlas(p){
 if(/caer|tirarse|rodar|levantarse|arrastrarse/.test(p.nombre))return
 const linea=(v)=>Math.atan2(-v[2],v[0])
 for(let i=0;i<3;i++){
  const {w}=resolver(p)
  const pecho=linea(menos(w[34].p,w[11].p))
  const torsion=vuelta(pecho-linea(menos(w[29].p,w[6].p)))
  const f=rot(w[5].q,p.d.frente)
  const yaw=pecho+lim(vuelta(Math.atan2(f[0],f[2])-pecho),-1.25,1.25)
  const h=lim(Math.asin(lim(f[1],-1,1)),-.727,.778)
  p.cabeza=mul(qentre(f,[Math.sin(yaw)*Math.cos(h),Math.sin(h),Math.cos(yaw)*Math.cos(h)]),p.cabeza)
  if(Math.abs(torsion)<.55)break
  const ajuste=ry((torsion-lim(torsion,-.544,.544))*1.085)
  p.raiz=mul(ajuste,p.raiz)
  if(p.columna)p.columna[1]=mul(ajuste,p.columna[1])
 }
}
function alcance(p){
 // Intersección de las dos esferas de alcance de la muñeca, conservando el eje del bate.
 if(!p.objetos.some(o=>o.nombre=='bate')||p.L.cierre<.99999)return
 const {w}=resolver(p)
 for(let i=0;i<7;i++)for(const [b,j] of [[p.R,11],[p.L,34]]){
  const v=menos(b.mano,w[j].p),h=p.d.huesos
  const d=largo(v),l=lim(d,.18*p.s,largo(h[j+1].t)+largo(h[j+2].t)-.006)
  if(d!=l)for(const a of [p.L,p.R])a.mano=mas(a.mano,v,l/d-1)
 }
}
export function suelo(p){
 atlas(p)
 if(/muro|descolgar/.test(p.nombre)){
  const u=p.nombre=='descolgarse'?1-p.t:p.t
  const fuerza=tramo(u,.254,.293,.7,.74)
  if(fuerza>0)for(let paso=0;paso<2;paso++){
   const {w}=resolver(p)
   for(const [b,j] of [[p.R,13],[p.L,36]]){
    const y=Math.min(...p.d.vertices[j].map(v=>deformado(v,w)[1]))
    b.mano[1]+=lim(2-y,-.012,.012)*fuerza*.53
   }
  }
 }
 let f=resolver(p)
 for(const [j,l] of [[8,'R'],[31,'L']]){
  const y=minimo(p.d,f.w,j),b=p[l]
  if(b.apoyo||y<(b.despeje||0))b.pie[1]=f.w[j].p[1]-y+(b.despeje||0)
 }
 let baja=0
 for(const [j,l] of [[6,'R'],[29,'L']]){
  const b=p[l]
  if(!b.apoyo)continue
  const [x,y,z]=menos(f.w[j].p,b.pie)
  baja=Math.max(baja,y-Math.sqrt(Math.max(.01,(.81*p.s)**2-x*x-z*z)))
 }
 p.r[1]-=baja
 alcance(p)
 return resolver(p)
}
// Proyección sobre la cota de velocidad angular, sin filtrar las pistas que ya cumplen.
export function limita(d,f,funde=false){
 for(let j=0;j<52;j++){
  for(let paso=0;paso<400;paso++){
   let bien=true
   for(let i=1;i<f.length;i++){
    const a=f[i-1].q[j],b=f[i].q[j]
    const ang=2*Math.acos(Math.min(1,Math.abs(mul(a,inv(b))[3])))
    const tope=funde?Math.min(24.75,5+5*Math.min(i-1,f.length-1-i)):24.85
    if(ang<=tope*GRADO)continue
    bien=false
    const u=(ang-(tope-.18)*GRADO)/ang
    f[i-1].q[j]=slerp(a,b,funde?u/2:i==1?0:i==f.length-1?u:u/2)
    f[i].q[j]=slerp(b,a,funde?u/2:i==f.length-1?0:i==1?u:u/2)
   }
   if(bien)break
  }
 }
 for(const a of f){
  a.w=fk(d,a.q,a.pel)
  const hundido=Math.min(0,...[8,31].map(j=>a.w[j].p[1]>.33?0:minimo(d,a.w,j)))
  if(hundido<-.00001){a.pel[1]-=hundido;a.w=fk(d,a.q,a.pel)}
 }
 return f
}
