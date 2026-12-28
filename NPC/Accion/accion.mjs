// Los índices siguen skins[0].joints. Solo se expanden las pistas solicitadas.
let datos,indice,base
const memoria=new Map()
export function carga(buffer){
 const bytes=ArrayBuffer.isView(buffer)?new Uint8Array(buffer.buffer,buffer.byteOffset,buffer.byteLength):new Uint8Array(buffer)
 const vista=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength)
 if(vista.getUint32(0)!==0x41434331)throw Error('Formato de acción desconocido')
 const fin=8+vista.getUint32(4,true)
 const tabla=JSON.parse(new TextDecoder().decode(bytes.subarray(8,fin)))
 if(fin+tabla.longitud!==bytes.length)throw Error('Datos de acción incompletos')
 indice=tabla.personas;datos=vista;base=fin
 memoria.clear()
 return {clips}
}
export function clips(sexo,id){
 if(!datos)throw Error('Primero hay que cargar Movimientos-accion.bin')
 const clave=id??({h:'Policia_Mateo',hombre:'Policia_Mateo',m:'Policia_Lucia',mujer:'Policia_Lucia'}[sexo]??sexo)
 if(!Object.hasOwn(indice,clave))throw Error('Persona desconocida')
 if(memoria.has(clave))return memoria.get(clave)
 const resultado={}
 for(const [nombre,{inicio,constantes,...c}] of Object.entries(indice[clave])){
  let o=base+inicio
  const n=c.n
  c.tiempos=Float32Array.from({length:n},(_,i)=>i/60)
  c.pelvis=Float32Array.from({length:3*n},()=>{o+=4;return datos.getFloat32(o-4,true)})
  c.q=Array.from({length:54},(_,j)=>{
   if(j>=52)return null
   const q=new Float32Array(4*n),fijo=constantes.includes(j)
   for(let i=0;i<n;i++){
    const a=4*i
    if(i&&fijo){q.copyWithin(a,0,4);continue}
    for(let k=0;k<4;k++,o+=2)q[a+k]=datos.getInt16(o,true)/32767
    const l=Math.hypot(q[a],q[a+1],q[a+2],q[a+3])
    for(let k=0;k<4;k++)q[a+k]/=l
   }
   return q
  })
  resultado[nombre]=c
 }
 // Escenas de acompañamiento sin un único instante de impacto.
 const mujer=clave==='Policia_Lucia'||clave==='Ciudadana_Carmen'
 const acompaña=(accion,nombre,con,x,z,giro)=>{
  resultado[accion].pareja.push({nombre,con,x,z,giro,distancia:Math.hypot(x,z),desfase:0,escena:true})
 }
 acompaña('forcejear','forcejear',mujer?'Policia_Mateo':'Policia_Lucia',-.103,1.174,Math.PI)
 acompaña('proteger_a_otro','cubrirse_la_cabeza',mujer?'Policia_Mateo':'Ciudadana_Carmen',-.24,-.59,0)
 memoria.set(clave,resultado)
 return resultado
}
// Instante en segundos. La transformación se compone con la del hueso indicado.
export function objetosEn(c,t){
 const i=Math.round((c.bucle?((t%c.segundos)+c.segundos)%c.segundos:t)*60)
 return c.objetos.filter(o=>i>=o.primero&&i<=o.ultimo).map(o=>{
  const a=o.claves?.[i-o.primero]
  const dato=a?{...o,posicion:a.slice(0,3),giro:a.slice(3)}:o
  if(o.nombre=='esposas'){
   const curva=x=>{const u=Math.max(0,Math.min(1,x));return u*u*(3-2*u)}
   return {...dato,aros:o.aros?.[i-o.primero],cierre:[curva((t/c.segundos-.51)/.104),curva((t/c.segundos-.718)/.113)]}
  }
  return dato
 })
}

// Se pueden superponer los canales ausentes, por ejemplo el seguimiento ocular.
export function caraEn(c,t){
 const a=c.caras
 t=c.bucle?((t%c.segundos)+c.segundos)%c.segundos:Math.max(0,Math.min(t,c.segundos))
 let i=1
 while(i<a.length-1&&a[i].instante<t)i++
 const inicio=a[i-1],fin=a[i],f=(t-inicio.instante)/(fin.instante-inicio.instante)
 const cara={}
 for(const k in inicio)if(k!='instante')cara[k]=inicio[k]+f*(fin[k]-inicio[k])
 return cara
}
