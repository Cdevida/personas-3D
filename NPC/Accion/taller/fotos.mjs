import {genera,lista} from './acciones.mjs'
import {coreografia} from './captura.mjs'
import {fuentes,fuente} from './fuentes.mjs'
const detalle=process.env.DETALLE,ensayo=process.env.ENSAYO
import {readFileSync} from 'node:fs'
import {carga,clips,objetosEn,caraEn} from '../accion.mjs'
carga(readFileSync(process.env.BINARIO||'Movimientos-accion.bin'))
import {modelo,muestra,mul,puntoEn,ry,rot,mas,lim} from './motor.mjs'
import * as objetos from '../objetos.mjs'
const T=await import('three')
const matriz=({p,q})=>new T.Matrix4().compose(new T.Vector3(...p),new T.Quaternion(...q),new T.Vector3(1,1,1)).elements
function geometria(nombre,g){
 const partes=[]
 g.updateMatrixWorld()
 g.traverse(o=>{
 if(!o.isMesh)return
 const a=o.geometry.clone().applyMatrix4(o.matrixWorld)
 partes.push([Array.from(a.attributes.position.array),Array.from(a.index?.array||Array.from({length:a.attributes.position.count},(_,i)=>i)),o.material.color.getHex()])
 })
 console.log(JSON.stringify({nombre,partes}))
}
for(const nombre in objetos)geometria(nombre,objetos[nombre](T))
const arcos=new Set()
function pieza(o){
 if(!o.cierre)return o.nombre
 const nombre='aros'+[...o.cierre,...o.aros.flat()].map(v=>v.toFixed(5)).join('_')
 if(!arcos.has(nombre)){
  const g=objetos.esposas(T)
  g.userData.cierra(o.cierre,o.aros)
  geometria(nombre,g)
  arcos.add(nombre)
 }
 return nombre
}
const modelos={}
for(const id of process.env.CUATRO?['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']:['Policia_Mateo','Policia_Lucia']){
 if(process.env.PILOTO&&!id.includes(process.env.PILOTO))continue
 const d=modelos[id]??=modelo(id)
 for(const [nombre,c] of Object.entries(clips(id))){
 if(process.argv[2]&&!new RegExp(process.argv[2]).test(nombre))continue
 if(process.env.LADOS){
  const fotos=[]
  const instantes=({sacar_la_pistola:[.57,.82,1],guardar_la_pistola:[0,.212,.43],recargar:[.065,.88,1],disparar:[.22,.41,.61],asomarse_y_cubrirse:[.31,.48,.62]})[nombre]||[.25,.62,1]
  for(const t of instantes){
   const i=Math.round((c.n-1)*t),w=muestra(d,c,i)
   const {posicion,giro}=objetosEn(c,i/60).find(o=>o.nombre=='pistola')
   const arma={p:puntoEn(w[13],posicion),q:mul(w[13].q,giro)}
   for(const lado of [-1,0,1])fotos.push({h:w.map(matriz),pel:Array.from(w[0].p),cara:{},cerca:puntoEn(arma,[0,.008,.024]),lado,objetos:[['pistola',matriz(arma)]]})
  }
  console.log(JSON.stringify({nombre:'agarre_'+nombre,id,fotos}))
  continue
 }
 if((ensayo||detalle)&&!/empujon|tambalearse/.test(nombre)){
 const serie=ensayo?genera(d,lista.find(a=>a[0]==nombre)):Array.from({length:c.n},(_,i)=>({w:muestra(d,c,i),objetos:objetosEn(c,i/60),cara:caraEn(c,i/60)}))
 for(const cerca of [false,true]){
 const pico=Math.abs(fuentes[nombre]?fuente(d,nombre)[5]||0:0)
 const k=detalle?Math.round((c.impacto?.instante??.58*c.segundos)*60):pico?serie.reduce((k,a,i)=>Math.abs(a.marco-pico)<Math.abs(serie[k].marco-pico)?i:k,0):Math.round(serie.length*.58)
 const fin=serie.length-1
 const momentos=/caer|tirarse/.test(nombre)?[.24,.39,.47,.54].map(t=>Math.round(t*fin)):
 /bate|batazo|apuntar|recargar|asomarse|pistola|disparar/.test(nombre)?
 [0,Math.round(fin*.215),Math.round(fin*.39),k-3,k,k+3,Math.round(fin*.918),fin].sort((a,b)=>a-b):[0,k-3,k,k+3]
 const fotos=Array.from({length:cerca?momentos.length:16},(_,i)=>{
 const {w,objetos,cara}=serie[cerca?lim(momentos[i],0,fin):Math.round(i*(serie.length-1)/15)]
 const j=/caer|tirarse/.test(nombre)?(i<2?8:0):/pistola|apuntar|recargar|asomarse|disparar|bate|batazo/.test(nombre)?13:i?(c.impacto?.lado=='L'?36:13):36
 return {h:w.map(matriz),pel:Array.from(w[0].p),cerca:cerca?Array.from(puntoEn(w[j],[.052,.016,0])):null,cara: cara||{},objetos:objetos.map(({nombre,hueso,posicion,giro})=>[nombre,matriz(hueso==null?{p:posicion,q:giro}:{p:puntoEn(w[hueso],posicion),q:mul(w[hueso].q,giro)})])}
 })
 console.log(JSON.stringify({nombre:(cerca?'mano_':'')+nombre,id,fotos}))
 }
 continue
 }
 if(process.env.AROS&&nombre=='ser_esposado'){
  const fotos=[.51,.624,.739,.85].map(t=>{
   const i=Math.round(t*(c.n-1)),w=muestra(d,c,i),o=objetosEn(c,i/60)[0],h=w[o.hueso]
   const p=puntoEn(h,o.posicion)
   return {h:w.map(matriz),pel:Array.from(w[0].p),cerca:Array.from(p),cara:caraEn(c,i/60),objetos:[[pieza(o),matriz({p,q:mul(h.q,o.giro)})]]}
  })
  console.log(JSON.stringify({id,nombre:'aros',fotos}))
  continue
 }
 const candidato=/empujon|tambalearse/.test(nombre)?(d.m?'Ciudadana_Carmen':'Policia_Ramon'):d.m?'Policia_Mateo':'Ciudadana_Carmen'
 const orden=c.pareja.filter(p=>nombre!='directo_derecho'||p.nombre=='golpe_en_la_cara')
 const par=orden.find(p=>p.con==candidato)??orden.find(p=>p.con!=id)??orden[0]
 const otro=par&&clips(par.con)[par.nombre],modeloB=par&&(modelos[par.con]??=modelo(par.con))
 const pico=(par?.instante??c.impacto?.instante)*60
 let tiempos=[0,.147,.297,.43,.558,.69,.848,1].map(t=>t*(c.n-1))
 if(Number.isFinite(pico)&&!/espos|agarra|tirar/.test(nombre))tiempos=[0,pico*.49,pico-5,pico,pico+3,pico+8,pico+(c.n-1-pico)*.59,c.n-1]
 if(/espos/.test(nombre))tiempos=[0,.24,.43,.528,.61,.725,.813,.996].map(t=>t*(c.n-1))
 if(nombre=='combinacion')tiempos=[0,...c.impactos.flatMap(g=>[60*g.instante-4,60*g.instante]),c.n-1]
 if(detalle)tiempos=Array.from({length:16},(_,i)=>i*(c.n-1)/15)
 const fotos=tiempos.map(t=>{
 const i=lim(Math.round(t),0,c.n-1),w=muestra(d,c,i)
 const foto={h:w.map(matriz),pel:Array.from(w[0].p),cara:caraEn(c,i/60),objetos:[]}
 function coloca(tabla,w,i){
 for(const o of objetosEn(tabla,i/60)){
 const {hueso,posicion,giro}=o
 foto.objetos.push([pieza(o),matriz(hueso==null?{p:posicion,q:giro}:{p:puntoEn(w[hueso],posicion),q:mul(w[hueso].q,giro)})])
 }
 }
 coloca(c,w,i)
 if(par){
  const j=lim(Math.round(i-par.desfase*60),0,otro.n-1),b=muestra(modeloB,otro,j)
  const q=ry(par.giro),p=[par.x,0,par.z]
  const W=b.map(h=>({p:mas(p,rot(q,h.p)),q:mul(q,h.q)}))
  foto.otro=W.map(matriz);foto.idOtro=par.con;foto.caraB=caraEn(otro,j/60)
  coloca(otro,W,j)
 }
 return foto
 })
 console.log(JSON.stringify({nombre,id,fotos}))
 if(detalle&&par){
  const fotos=[-4,-1,0,3].map(k=>{
   const i=Math.round(pico+k),w=muestra(d,c,i),b=muestra(modeloB,otro,Math.round(i-par.desfase*60))
   const W=b.map(h=>({p:mas([par.x,0,par.z],rot(ry(par.giro),h.p)),q:mul(ry(par.giro),h.q)}))
   return {h:w.map(matriz),otro:W.map(matriz),idOtro:par.con,caraB:{},pel:Array.from(w[0].p),cerca:Array.from((nombre=='empujon'?W:w)[3].p),cara:{},objetos:[]}
  })
  console.log(JSON.stringify({nombre:'mano_'+nombre,id,fotos}))
 }
 }}
