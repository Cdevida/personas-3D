import {modelo,rot,mas,menos,largo,GRADO,puntoEn} from './motor.mjs'
import {fuentes,fuente} from './fuentes.mjs'
import {coreografia} from './captura.mjs'
import {compara,recorrido,diferencia} from './fidelidad.mjs'
import {extremo} from './medidas.mjs'
const prev={}
for(const id of ['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']){
 const d=modelo(id)
 for(const n of Object.keys(fuentes).filter(n=>new RegExp(process.argv[2]||'.*').test(n))){
 const f=coreografia(d,n)
 const {r,canales}=compara(d,n,f)
 const e=fuente(d,n).slice(5).map(pico=>{
  const pos=i=>extremo(n,f[i],pico>0?'R':'L')
  const k=f.reduce((k,a,i)=>Math.abs(a.marco-Math.abs(pico))<Math.abs(f[k].marco-Math.abs(pico))?i:k,0)
  return [k,...[k-3,k-2,k-1,k,k+1,k+2,k+3].map(i=>+((largo(menos(pos(i),pos(i-1)))*60).toFixed(1))),':',...pos(k).map(x=>Math.round(x*100))].join('/')
 })
 console.log(id.split('_')[1],n,r.toFixed(3),canales.map(c=>Math.round(100*c)).join(','),recorrido(f).map(c=>Math.round(100*c)).join(','),prev[n]?diferencia(prev[n],f).toFixed(1):'',...e)
 if(id.includes('Mateo'))prev[n]=f
 }}
