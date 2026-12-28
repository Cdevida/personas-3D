import {modelo,menos,largo,puntoEn} from './motor.mjs'
import {coreografia,empune} from './captura.mjs'
import {posicion} from './medidas.mjs'
for(const id of ['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']){
 const d=modelo(id)
 for(const nombre of (process.argv.slice(2).length?process.argv.slice(2):['batazo_lateral'])){
 const f=coreografia(d,nombre)
 const e=f.map(({w,objetos},i)=>Math.round(1000*largo(menos(puntoEn(w[36],empune(d,36).p),puntoEn(posicion(w,objetos[0]),[0,-.104,0])))))
 console.log(id,nombre,Math.max(...e),e.map((x,i)=>x>1?i+'='+x:'').filter(Boolean).join(' ').slice(0,200))
 }}
