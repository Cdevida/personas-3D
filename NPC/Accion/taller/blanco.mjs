import {readFileSync} from 'node:fs'
import {deserialize} from 'node:v8'
import {modelo,menos,largo} from './motor.mjs'
import {impactos,extremo} from './medidas.mjs'
for(const id of ['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']){
 const d=modelo(id)
 for(const n of ['directo_derecho','patada_frontal','empujon','batazo_lateral']){
 const f=deserialize(readFileSync('/tmp/accion-tomas/'+id+'-'+n))
 const p=i=>extremo(n,f[i]),k=impactos(n,f,d)[0].instante*60
 console.log(id.split('_')[1],n,k,Array.from({length:8},(_,j)=>{const i=Math.round(k)+j-2;return [...p(i).map(x=>Math.round(x*100)),Math.round(60*largo(menos(p(i),p(i-1))))].join('/')}).join(' '))
 }
}
