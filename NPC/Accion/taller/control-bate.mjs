import {modelo,rot,norma,menos,largo,mul,inv,GRADO,puntoEn,punto} from './motor.mjs'
import {coreografia} from './captura.mjs'
import {tomaMango} from './articulado.mjs'
import {impactos,posicion} from './medidas.mjs'
import {fuentes} from './fuentes.mjs'
for(const id of ['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']){
 if(!id.includes(process.argv[3]??'Mateo'))continue
 const d=modelo(id)
 for(const n of Object.keys(fuentes).filter(n=>/bate|batazo/.test(n)&&new RegExp(process.argv[2]||'.*').test(n))){
 const f=coreografia(d,n),E=tomaMango(d,36)
 const datos=f.map(({w,q,objetos},i)=>{
 const B=posicion(w,objetos[0])
 return [Math.max(...[13,36].map(j=>Math.acos(Math.min(1,punto(norma(menos(w[j].p,w[j-1].p)),norma(menos(w[j+7].p,w[j].p)))))/GRADO)),i?Math.max(...q.map((v,j)=>2*Math.acos(Math.min(1,Math.abs(mul(v,inv(f[i-1].q[j]))[3])))/GRADO)):0,n=='sacar_el_bate'&&i<f.length*.91?0:1000*largo(menos(puntoEn(B,[0,-.098,0]),puntoEn(w[36],E.p)))]
 })
 console.log(id,n, ...[0,1,2].map(j=>Math.max(...datos.map(v=>v[j])).toFixed(3)),impactos(n,f,d)[0]?.velocidad)
 }}
