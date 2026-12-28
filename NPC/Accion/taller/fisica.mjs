import {centro} from './medidas.mjs'
import {fk,minimo,mas,menos,largo,curva} from './motor.mjs'
// Intervalos sin reacción del suelo. Se conserva el gesto relativo al centro de masas.
export function vuelo(nombre,n,m){
 if(nombre=='saltar_corriendo')return [m?34:35,m?61:59]
 if(nombre=='saltar_desde_alto')return [Math.round(n*.26)+1,Math.round(n*.26)+24]
}
export function balistica(d,nombre,f){
 const v=vuelo(nombre,f.length-1,d.m)
 if(!v)return
 const [a,b]=v,A=centro(f[a].w),B=centro(f[b].w)
 for(let i=a+1;i<b;i++){
  const p=f[i],h=centro(p.w),t=(i-a)/(b-a)
  p.pel[1]+=A[1]+(B[1]-A[1])*t+4.9*(i-a)*(b-i)/3600-h[1]
  p.w=fk(d,p.q,p.pel)
 }
}
import {vertice} from '../../Cuerpo/malla.mjs'
// Reutiliza la ordenada del producto de la matriz de piel con cada vértice.
function cota(vertices,w){
 const filas=w.map(({p,q})=>[2*(q[0]*q[1]+q[2]*q[3]),1-2*(q[0]**2+q[2]**2),2*(q[1]*q[2]-q[0]*q[3]),p[1]])
 let y=Infinity
 for(const v of vertices){
  let h=0
  for(const a of v.pesos){
   const f=filas[a.j],t=a.v
   h+=a.w*(f[0]*t[0]+f[1]*t[1]+f[2]*t[2]+f[3])
  }
  if(h<y)y=h
 }
 return y
}
export function superficie(d,nombre,f){
 if(!/rodar|caer|tirarse|levantarse|arrastrarse/.test(nombre))return
 d.piel??=d.malla.partes.flatMap(a=>Array.from(a.indices,i=>vertice(d.malla,a,i)))
 const v=vuelo(nombre,f.length-1,d.m)
 const alturas=f.map((a,i)=>v&&i>v[0]&&i<v[1]?0:Math.max(0,-cota(d.piel,a.w)))
 for(let i=0;i<f.length;i++){
  if(v&&i>=v[0]&&i<=v[1])continue
  let y=alturas[i]
  for(let j=Math.max(0,i-5);j<=Math.min(f.length-1,i+5);j++)y=Math.max(y,alturas[j]-.011*(i-j)**2)
  if(y>.0002){f[i].pel[1]+=y;f[i].w=fk(d,f[i].q,f[i].pel)}
 }
}
