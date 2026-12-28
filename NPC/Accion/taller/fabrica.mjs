import {abrir,revisados} from './ronda.mjs'
import {muestra} from './motor.mjs'
import {carga,clips} from '../accion.mjs'
import {variantes} from './fuentes.mjs'
import {manual,detalle} from './origen.mjs'
import {writeFileSync,readFileSync,existsSync,mkdirSync} from 'node:fs'
import {deserialize,serialize} from 'node:v8'
import {lista,genera} from './acciones.mjs'
import {modelo,largo,menos,minimo,lim,puntoEn,relativo,mul,inv} from './motor.mjs'
import {impactos} from './medidas.mjs'
import {parejas} from './pares.mjs'
import {vuelo} from './fisica.mjs'
import {reparto} from '../../Cuerpo/datos.mjs'
const bloques=[],personas={},catalogo=[],ruta='/tmp/accion-ronda3/'
mkdirSync(ruta,{recursive:true})
const referencia=abrir('Referencia/ronda-2.bin')
carga(readFileSync('Referencia/ronda-2.bin'))
let longitud=0
const modelos={}
function guarda(a){bloques.push(Buffer.from(a.buffer));longitud+=a.byteLength}
function objetos(f){
 const pistas=[]
 for(const [i,p] of f.entries())for(const objeto of p.objetos){
  let {nombre,hueso,posicion,giro}=objeto
  if(hueso==null&&['funda','pistola','bate','esposas'].includes(nombre)){
   hueso=nombre=='esposas'?13:0
   posicion=relativo(p.w[hueso],posicion)
   giro=mul(inv(p.w[hueso].q),giro)
  }
  const anterior=pistas.find(a=>a.nombre==nombre&&a.hueso==hueso&&a.ultimo==i-1)
  if(anterior){
   anterior.ultimo=i;anterior.hasta=i/60;anterior.claves.push([...posicion,...giro])
  }else pistas.push({nombre,hueso,mano:hueso==13?'der':hueso==36?'izq':null,primero:i,ultimo:i,desde:i/60,hasta:i/60,posicion,giro,claves:[[...posicion,...giro]]})
  if(objeto.aros)((anterior??pistas.at(-1)).aros??=[]).push(objeto.aros)
 }
 for(const o of pistas)if(o.claves.every(a=>a.every((v,k)=>v==o.claves[0][k])))delete o.claves
 return pistas
}
function contactos(d,f,nombre){
 const r=[]
 function anota(hueso,objeto,a,b){
  if(b>a)r.push({hueso,objeto,desde:a/60,hasta:b/60})
 }
 for(const j of [8,31,13,36]){
  let a=-1
  for(let i=0;i<=f.length;i++){
   const w=f[i]?.w
   const carga=w&&(i==0||largo(menos(w[j].p,f[i-1].w[j].p))<.0025)
   const toca=carga&&w[j].p[1]<.256&&(j==8||j==31?Math.abs(minimo(d,w,j))<.009:Math.abs(puntoEn(w[j],[.066,.027,0])[1])<.034)
   if(toca&&a<0)a=i
   if(!toca&&a>=0){anota(j,'suelo',a,i-1);a=-1}
  }
 }
 const n=f.length-1
 if(nombre=='saltar_la_valla')anota(13,'valla',Math.ceil(.427*n),Math.floor(.513*n))
 for(const j of [13,36])if(/muro|descolgar/.test(nombre))anota(j,'muro',Math.ceil(.301*n),Math.floor(.695*n))
 if(nombre=='saltar_desde_alto')for(const j of [8,31])anota(j,'plataforma',0,Math.floor(.207*n))
 return r
}
function cara(nombre,grupo,impacto,segundos){
 const dolor=grupo=='Recibir',miedo=/cubrirse|ser_esposado|levantar_las|proteger/.test(nombre)
 const pico=impacto?.instante??segundos*(dolor?.39:.49)
 return [0,pico*.82,pico,pico+.09,segundos].map((instante,i)=>{
  const c=[.28,.6,1,.74,.28][i]
  return {instante,cejas_bajas:miedo?0:.85*c,cejas_altas:miedo?c:0,entornar:dolor?.93*c:.48*c,disgusto:c*.54,abrir:c*(dolor?.58:miedo?.36:.19),ojos_abiertos:miedo?c:0,parpadeo:dolor&&i==2?.98:0,labio_bajo:c*.25,mira_arriba:.18*c}
 })
}
for(const id of reparto){
 const d=modelos[id]=modelo(id),tabla=personas[id]={}
 for(const a of lista){
  const [nombre,grupo]=a,archivo=ruta+id+'-'+nombre
  if(!revisados.has(nombre)&&nombre!='tambalearse'){
   const c=tabla[nombre]={...referencia.personas[id][nombre],inicio:longitud}
   const bloque=referencia.bloque(referencia.personas[id][nombre])
   bloques.push(bloque);longitud+=bloque.length
   if(nombre=='empujon'){
    c.pareja=[]
    const clip=clips(id)[nombre]
    c.f=Array.from({length:c.n},(_,i)=>({w:muestra(d,clip,i)}))
   }
   continue
  }
  let f
  if(existsSync(archivo)&&!new RegExp(process.argv[2]||'.*').test(nombre))f=deserialize(readFileSync(archivo))
  else{
   f=genera(d,a)
   writeFileSync(archivo,serialize(f))
  }
  const n=f.length,segundos=(n-1)/60,inicio=longitud,constantes=[]
  guarda(Float32Array.from(f.flatMap(x=>x.pel)))
  for(let j=0;j<52;j++){
   const fija=f.every(x=>x.q[j].every((v,k)=>Math.abs(v-f[0].q[j][k])<1e-7))
   if(fija)constantes.push(j)
   guarda(Int16Array.from(fija?f[0].q[j]:f.flatMap(x=>x.q[j]),x=>{
    if(!Number.isFinite(x))throw Error(nombre+' '+j)
    return Math.round(lim(x,-1,1)*32767)
   }))
  }
  const apoyos=contactos(d,f,nombre),pisadas=j=>apoyos.filter(a=>a.objeto=='suelo'&&a.hueso==j).map(a=>a.desde)
  const golpes=impactos(nombre,f,d),impacto=golpes[0]??null
  tabla[nombre]={n,segundos,bucle:false,velocidad:0,pisa_izq:pisadas(31),pisa_der:pisadas(8),inicio,constantes,caras:cara(nombre,grupo,impacto,segundos),objetos:objetos(f),contactos:apoyos,impacto,impactos:golpes,pareja:[],vuelo:vuelo(nombre,n-1,d.m),f}
 }
 for(const [n,c] of Object.entries(tabla))if(!/^(empujon|tambalearse|batazo_lateral|parar_con_el_bate)$/.test(n))delete c.f
 console.error(id,longitud)
}
for(const id of reparto)for(const otro of reparto)for(const n of ['tambalearse','parar_con_el_bate'])parejas(personas[id],modelos[id],personas[otro],modelos[otro],n)
for(const tabla of Object.values(personas))for(const c of Object.values(tabla))delete c.f
const grupos=['Saltar','Golpear','Defenderse','Recibir','Arma','Bate','Tensión']
const tildes={combinacion:'Combinación',empujon:'Empujón',caer_de_espaldas:'Caer de espaldas'}
for(const [nombre,grupo,h,m] of lista.sort((a,b)=>grupos.indexOf(a[1])-grupos.indexOf(b[1]))){
 const titulo=tildes[nombre]??nombre[0].toUpperCase()+nombre.slice(1).replaceAll('_',' ')
 const c=personas.Policia_Mateo[nombre]
 catalogo.push({nombre,titulo,grupo,bucle:c.bucle,segundos:{mujer:(personas.Policia_Lucia[nombre].n-1)/60,hombre:(c.n-1)/60},velocidad:{mujer:0,hombre:0},origen:/caer|tirarse/.test(nombre)?'Claves por apoyos. Referencias de proporciones y clavículas de CMU / CGSpeed, él '+detalle(nombre,h,false)+', ella '+detalle(nombre,m,true)+'.':'CMU / CGSpeed, él '+detalle(nombre,h,false)+', ella '+detalle(nombre,m,true)+'. A mano, dedos, cara, '+manual(nombre)+'.'+Object.entries(variantes).filter(([id,v])=>v[nombre]).map(([id,v])=>' '+id.split('_')[1]+' '+detalle(nombre,v[nombre],id.includes('Carmen'))+'.').join(''),mujer:true,hombre:true})
}
const cab=Buffer.from(JSON.stringify({longitud,personas},(k,v)=>typeof v=='number'?+v.toFixed(7):v))
const prefijo=Buffer.from('ACC1    ');prefijo.writeUInt32LE(cab.length,4)
writeFileSync('Movimientos-accion.bin',Buffer.concat([prefijo,cab,...bloques]))
writeFileSync('Movimientos-accion.json',JSON.stringify(catalogo,null,2)+'\n')
console.error(catalogo.length,longitud+cab.length+8)
