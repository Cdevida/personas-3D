import {genera,lista} from './acciones.mjs'
import {modelo,minimo} from './motor.mjs'
import {vertice,deformado} from '../../Cuerpo/malla.mjs'
export function zonas(d){
 const grupos=Array.from({length:5},()=>[])
 for(const a of d.malla.partes)for(const i of a.indices){
  const j=a.j[i*4],k=[0,1,6,29].includes(j)?0:[7,30].includes(j)?1:j>=13&&j<=28||j>=36&&j<=51?2:[2,3].includes(j)?3:j==5?4:-1
  if(k>=0)grupos[k].push(vertice(d.malla,a,i))
 }
 return grupos
}
export function cotas(d,w,z){
 return [Math.min(minimo(d,w,8),minimo(d,w,31)),...z.map(g=>g.reduce((y,v)=>Math.min(y,deformado(v,w)[1]),10))]
}
if(import.meta.main)for(const id of ['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']){
 if(!id.includes(process.argv[3]??'Mateo'))continue
 const d=modelo(id),z=zonas(d)
 for(const a of lista.filter(([n])=>new RegExp(process.argv[2]).test(n))){
 const f=genera(d,a)
 console.log(id,a[0],'pie cadera rodilla mano pecho cabeza')
 for(let i=0;i<f.length;i+=+process.argv[4]||5)console.log(i,...cotas(d,f[i].w,z).map(x=>Math.round(x*1000)))
 }}
