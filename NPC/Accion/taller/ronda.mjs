import {readFileSync} from 'node:fs'
import {isDeepStrictEqual} from 'node:util'
export const revisados=new Set('caer_de_espaldas caer_de_frente tirarse_al_suelo sacar_el_bate guardia_con_bate batazo_lateral batazo_de_arriba parar_con_el_bate sacar_la_pistola apuntar disparar recargar guardar_la_pistola asomarse_y_cubrirse levantar_las_manos encararse'.split(' '))
export function abrir(ruta){
 const b=readFileSync(ruta),fin=8+b.readUInt32LE(4),{personas}=JSON.parse(b.subarray(8,fin))
 const bloque=c=>b.subarray(fin+c.inicio,fin+c.inicio+c.n*12+8*((52-c.constantes.length)*c.n+c.constantes.length))
 return {personas,bloque}
}
export function verifica(){
 const a=abrir('Referencia/ronda-2.bin'),b=abrir('Movimientos-accion.bin')
 // En el bate se permiten correcciones desde las clavículas hasta las manos.
 function cuerpo(tabla,c){
  const bloque=tabla.bloque(c)
  let inicio=12*c.n
  const partes=[bloque.subarray(0,inicio)]
  for(let j=0;j<52;j++){
   const fin=inicio+8*(c.constantes.includes(j)?1:c.n)
   if(j<10||j>=29&&j<=32)partes.push(bloque.subarray(inicio,fin))
   inicio=fin
  }
  return Buffer.concat(partes)
 }
 let total=0
 for(const [id,clips] of Object.entries(a.personas))for(const [n,c] of Object.entries(clips)){
  if(/bate|batazo/.test(n)){
   const original=cuerpo(a,c),nuevo=cuerpo(b,b.personas[id][n])
   if(!original.equals(nuevo))throw Error('Cambió el cuerpo de '+id+' en '+n)
   console.log(id,n,'pelvis, piernas, columna y cabeza idénticas')
  }
  if(revisados.has(n)||n=='tambalearse')continue
  const k=b.personas[id][n],igual=a.bloque(c).equals(b.bloque(k))
  const sinOffset=({inicio,...otros})=>{if(n=='empujon')delete otros.pareja;return otros}
  if(!igual||!isDeepStrictEqual(sinOffset(c),sinOffset(k)))throw Error('Cambio fuera de alcance en '+id+' '+n)
  total++
  console.log(id,n,a.bloque(c).length,'bytes idénticos',n=='empujon'?'con nueva pareja':'')
 }
 console.log(total,'pistas idénticas a ronda 2, incluidas las cuatro de empujón')
}
if(import.meta.main)verifica()
