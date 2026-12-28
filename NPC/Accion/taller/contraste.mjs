import {readFileSync} from 'node:fs'
import {carga,clips} from '../accion.mjs'
import {reparto} from '../../Cuerpo/datos.mjs'
import {modelo,muestra} from './motor.mjs'
import {zonas,cotas} from './apoyos.mjs'

// Control negativo de la prueba de despegue, con el mismo modelo para las dos rondas.
const modelos=reparto.map(modelo)
let fallos=0
for(const fichero of ['Referencia/ronda-2.bin','Movimientos-accion.bin']){
 carga(readFileSync(fichero))
 console.log(fichero)
 console.log('Persona, caída, hueco máximo bajo ambos pies antes del apoyo (mm), primer fotograma de cadera, rodilla, mano, tronco y cabeza')
 for(const d of modelos){
  const piel=zonas(d)
  for(const nombre of ['caer_de_espaldas','caer_de_frente','tirarse_al_suelo']){
   const c=clips(d.id)[nombre]
   const alturas=Array.from({length:c.n},(_,i)=>cotas(d,muestra(d,c,i),piel))
   const primero=[.012,.012,.012,.027,.012].map((umbral,k)=>alturas.findIndex(v=>v[k+1]<umbral))
   const fin=nombre==='caer_de_espaldas'?primero[0]:Math.min(...primero.slice(0,3).filter(i=>i>=0))
   const hueco=Math.max(0,...alturas.slice(0,fin).map(a=>a[0]*1000))
   console.log(d.id,nombre,hueco.toFixed(2),...primero.map(i=>i<0?'–':i))
   if(fichero.startsWith('Referencia'))continue
   const orden=nombre==='caer_de_espaldas'?[0,2,3,4]:nombre==='caer_de_frente'?[1,2,3]:[]
   if(hueco>9||!Number.isFinite(fin)||fin<0||orden.some((j,i)=>primero[j]<0||i>0&&primero[j]<=primero[orden[i-1]]))fallos++
  }
 }
}
if(fallos)throw Error('Revisar el orden de los apoyos en '+fallos+' caídas')
