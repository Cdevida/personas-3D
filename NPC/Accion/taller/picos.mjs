import {lista,genera} from './acciones.mjs'
import {modelo} from './motor.mjs'
import {impactos} from './medidas.mjs'
for(const id of ['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']){
 const d=modelo(id)
 for(const a of lista.filter(([n])=>new RegExp(process.argv[2]||'directo|gancho|patada|batazo|combinacion|rodillazo|codazo|empujon').test(n))){
 const f=genera(d,a)
 console.log(id,a[0],...impactos(a[0],f,d).map(x=>[x.instante*60,x.velocidad.toFixed(2),...x.punto.map(v=>+v.toFixed(2))].join('/')))
 }}
