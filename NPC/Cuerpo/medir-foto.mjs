// Cruce entre triángulos de las dos manos ya deformadas. La selección se
// guarda por malla. No se incluyen los vértices sin triángulos del GLB.
import {menos,punto,cruz,qrota,qinv,qpor,norma,lim,largo,GRADO} from './mates.mjs'
import {vertice,deformado,relativo} from './malla.mjs'
import {X,Z} from './agarres.mjs'
const cache=new WeakMap()
function zona(c,malla){
 if(cache.has(malla))return cache.get(malla)
 const manos={}
 for(const l of 'RL'){
   const m=c.b[l+' Hand'],caras=[],vertices=[]
   for(const a of malla.partes){
     const tabla=new Map()
     for(let k=0;k<a.triangulos.length;k+=3){
       const i=a.triangulos[k],j=a.triangulos[k+1],h=a.triangulos[k+2]
       if(![i,j,h].some(t=>a.j[4*t]>=m&&a.j[4*t]<=m+15))continue
       const cara=[i,j,h].map(t=>{
         if(!tabla.has(t)){
           const dato=vertice(malla,a,t)
           tabla.set(t,vertices.length)
           vertices.push({...dato,dedo:Math.ceil((a.j[4*t]-m)/3)})
         }
         return tabla.get(t)
       })
       caras.push(cara)
     }
   }
   manos[l]={caras,vertices}
 }
 cache.set(malla,manos)
 return manos
}
function corta(a,b,c,d,e){
 const u=menos(d,c),v=menos(e,c),r=menos(b,a),p=cruz(r,v),det=punto(u,p)
 if(Math.abs(det)<1e-14)return false
 const t=menos(a,c),x=punto(t,p)/det
 if(x<0||x>1)return false
 const q=cruz(t,u),y=punto(r,q)/det
 if(y<0||x+y>1)return false
 const z=punto(v,q)/det
 return z>=0&&z<=1
}
function triangulos(mano,c){
 const puntos=mano.vertices.map(v=>deformado(v,c.w))
 return mano.caras.map(cara=>{
   const [a,b,d]=cara.map(i=>puntos[i])
   return {a,b,d,dedo:mano.vertices[cara[0]].dedo,
     min:a.map((x,i)=>Math.min(x,b[i],d[i])),max:a.map((x,i)=>Math.max(x,b[i],d[i]))}
 }).sort((a,b)=>a.min[0]-b.min[0])
}
export function cruces(c,malla){
 const manos=zona(c,malla),izq=triangulos(manos.L,c),der=triangulos(manos.R,c)
 const pares=new Set()
 for(const a of der)for(const b of izq){
   if(b.min[0]>a.max[0])break
   if(a.min[0]>b.max[0]||a.min[1]>b.max[1]||a.min[2]>b.max[2]||a.max[1]<b.min[1]||a.max[2]<b.min[2])continue
   const toca=(r,t)=>corta(r.a,r.b,t.a,t.b,t.d)||corta(r.b,r.d,t.a,t.b,t.d)||corta(r.d,r.a,t.a,t.b,t.d)
   if(toca(a,b)||toca(b,a))pares.add('D'+a.dedo+'I'+b.dedo)
 }
 return [...pares]
}
export function posturaFoto(c,info){
 const o=c.objetos,delta=menos(o.movil.p,o.ojos)
 const lateral=qrota(qpor(c.w[c.b.Head].q,c.medidas.cab),X)
 const max=(k,v)=>info[k]=Math.max(info[k]??-Infinity,v)
 const min=(k,v)=>info[k]=Math.min(info[k]??Infinity,v)
 max('centro',1000*Math.max(Math.abs(delta[0]),Math.abs(punto(lateral,delta))))
 max('lejos',1000*largo(delta));min('cerca',1000*largo(delta))
 max('baja',-1000*delta[1]);min('alta',-1000*delta[1])
 for(const l of 'RL'){
   const i=c.b[l+' Hand'],mano=c.w[i],antebrazo=norma(menos(mano.p,c.w[i-1].p))
   const base=qpor(mano.q,c.manoRef[l].base)
   const local=qrota(qinv(base),antebrazo)
   max('lateral',Math.abs(Math.asin(lim(local[0],-1,1)))/GRADO)
   max('flexion',Math.abs(Math.atan2(local[1],local[2]))/GRADO)
   for(let j=1;j<=4;j++){
     let eje=qrota(base,Z),suma=0
     for(let k=0;k<3;k++){
       const actual=qrota(c.w[i+1+j*3+k].q,X)
       suma+=Math.acos(lim(punto(eje,actual),-1,1))/GRADO
       eje=actual
     }
     if(l==='R')min('dedo'+j,suma)
   }
 }
}
export function superficieFoto(c,malla,info,t){
 const lista=cruces(c,malla)
 if(lista.length)info.detalles.cruces=t+' '+lista.join(',')
 info.cruces=Math.max(info.cruces??0,lista.length)
 const manos=zona(c,malla)
 const borde=[-1,-1,-1]
 let boton=1,debajo=1
 for(const l of 'RL')for(const v of manos[l].vertices){
   const h=v.a.j[4*v.i]-c.b[l+' Hand']
   if(![6,9,12,15].includes(h))continue
   const [x,y,z]=relativo(c.objetos.movil,deformado(v,c.w))
   if(l==='R'&&h!==15&&z<=.005)borde[h/3-2]=Math.max(borde[h/3-2],1000*x-36)
   if(l==='R'&&h===15&&y<=-.074)debajo=Math.min(debajo,Math.hypot(Math.max(0,Math.abs(x)-.036),y+.074,Math.max(0,Math.abs(z)-.006)))
   if(l==='L'&&h===6)boton=Math.min(boton,Math.hypot(Math.max(0,Math.hypot(x-.008,y+.051)-.01),z+.0065))
 }
 info.canto=Math.min(info.canto??100,...borde)
 info.apoyo=Math.max(info.apoyo??0,1000*debajo)
 if(Math.abs(c.sujeta.tiempo%5-2.5)<.055)info.disparo=Math.max(info.disparo??0,1000*boton)
}
