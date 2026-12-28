import {fuentes} from './fuentes.mjs'
import {lista} from './acciones.mjs'
import {preparar} from './motor.mjs'
import {resolver,mul,inv,menos,largo,GRADO,punto} from './motor.mjs'
import {originales} from './captura.mjs'
export function compara(d,nombre,f){
 let ref
 if(fuentes[nombre])ref=originales(d,nombre).map(p=>resolver(p))
 else{
  const pre=preparar(d,lista.find(a=>a[0]==nombre)[d.m?3:2])
  ref=f.map((_,i)=>{const p=pre(i);p.R.captura=p.L.captura=true;return resolver(p)})
 }
 let a=0,b=0,c=0,u0=0,v0=0,w0=0
 if(f.length!=ref.length)throw Error('Muestreo distinto en '+nombre)
 const canales=[]
 for(const j of [0,8,31,13,36,5]){
  let x=0,y=0,z=0
  for(let k=0;k<3;k++){
   const media=r=>r.reduce((s,v)=>s+v.w[j].p[k],0)/r.length
   const u=media(ref),v=media(f)
   for(let i=0;i<f.length;i++){
    const r=ref[i].w[j].p[k]-u,s=f[i].w[j].p[k]-v
    x+=r*s;y+=r*r;z+=s*s
   }
  }
  canales.push(x/Math.sqrt(y*z))
  a+=x;b+=y;c+=z
  if(j!=13&&j!=36){u0+=x;v0+=y;w0+=z}
 }
 return {sinManos:u0/Math.sqrt(v0*w0),r:a/Math.sqrt(b*c),canales}
}
export function diferencia(f,g){
 let suma=0
 for(let i=0;i<20;i++){
  const a=f[Math.floor(i*(f.length-1)/20)],b=g[Math.floor(i*(g.length-1)/20)]
  for(let j=0;j<54;j++)suma+=2*Math.acos(Math.min(1,Math.abs(mul(a.q[j],inv(b.q[j]))[3])))/GRADO
 }
 return suma/1080
}
export function recorrido(f){
 return [31,8,0].map(j=>Math.max(...[0,1,2].map(k=>{
  const x=f.map(a=>a.w[j].p[k])
  return Math.max(...x)-Math.min(...x)
 })))
}
