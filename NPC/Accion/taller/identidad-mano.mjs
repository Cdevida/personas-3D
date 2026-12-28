import {abrir} from './ronda.mjs'
import {nombres,union} from './izquierda.mjs'
import {isDeepStrictEqual} from 'node:util'
import {carga,clips} from '../accion.mjs'
import {readFileSync} from 'node:fs'
import {qlog,qpor,qinv} from '../../Cuerpo/mates.mjs'
const original='Referencia/ronda-3.bin',nuevo=process.env.BINARIO||'Movimientos-accion.bin'
const a=abrir(original),b=abrir(nuevo)
function datos(ruta){
 carga(readFileSync(ruta))
 return Object.fromEntries(Object.keys(a.personas).map(id=>[id,clips(id)]))
}
const antes=datos(original),ahora=datos(nuevo)
const claves=tabla=>Object.keys(tabla).join(',')
if(claves(a.personas)!=claves(b.personas))throw Error('Cambió el reparto')
let enteros=0,parciales=0,iguales=0,fuera=0,maximo=0
for(const [id,tabla] of Object.entries(a.personas)){
 if(claves(tabla)!=claves(b.personas[id]))throw Error('Cambió el catálogo')
 for(const [nombre,v] of Object.entries(tabla)){
  const u=b.personas[id][nombre],A=a.bloque(v),B=b.bloque(u),edita=nombres.includes(nombre)
  const metadatos=({inicio,constantes,...otros})=>({...otros,constantes:constantes.filter(j=>!edita||j<35)})
  const error=campo=>{throw Error([id,nombre,campo].join(' '))}
  if(!isDeepStrictEqual(metadatos(v),metadatos(u)))error('metadatos')
  if(!edita){
   if(!A.equals(B))error('bloque')
   enteros++;iguales+=53
   console.log(id,nombre,'idéntico, bloque completo de',A.length,'bytes')
   continue
  }
  parciales++
  let a0=v.n*12,b0=a0,ang=0
  if(!A.subarray(0,a0).equals(B.subarray(0,b0)))error('pelvis')
  iguales++
  const cambios=[]
  for(let j=0;j<52;j++){
   const fijaA=v.constantes.includes(j),fijaB=u.constantes.includes(j)
   let cuenta=0
   for(let i=0;i<v.n;i++){
    const p=a0+(fijaA?0:8*i),q=b0+(fijaB?0:8*i)
    const cambia=!A.subarray(p,p+8).equals(B.subarray(q,q+8))
    if(j>=35&&!union(nombre,i/(v.n-1)))fuera++
    if(!cambia)continue
    if(j<35||!union(nombre,i/(v.n-1)))error('hueso '+j+' en '+i)
    if(j==35){
     const giro=r=>r[id][nombre].q[j].subarray(i*4,i*4+4)
     ang=Math.max(ang,Math.hypot(...qlog(qpor(giro(ahora),qinv(giro(antes)))))*180/Math.PI)
    }
    cuenta++
   }
   if(cuenta)cambios.push(j+'×'+cuenta)
   else iguales++
   a0+=8*(fijaA?1:v.n);b0+=8*(fijaB?1:v.n)
  }
  if(a0!=A.length||b0!=B.length)error('longitud')
  maximo=Math.max(maximo,ang)
  console.log(id,nombre,'pelvis y huesos 0–34 idénticos, ajuste máximo de antebrazo',ang.toFixed(2)+'°, cambios por hueso',cambios.join(' '))
 }
}
console.log(enteros,'clips completos idénticos,',parciales,'con retoque izquierdo,',iguales,'pistas completas idénticas,',fuera,'muestras protegidas de la cadena izquierda idénticas, máximo de antebrazo',maximo.toFixed(2)+'°')
