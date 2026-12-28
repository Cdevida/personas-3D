import {readFileSync} from 'node:fs'
import {carga,clips} from '../accion.mjs'
import {modelo,muestra,relativo,largo,menos} from './motor.mjs'
import {deformado} from '../../Cuerpo/malla.mjs'
import {reparto} from '../../Cuerpo/datos.mjs'
carga(readFileSync('Movimientos-accion.bin'))
for(const id of reparto){
 const d=modelo(id)
 for(const j of [13,36]){
 const w=muestra(d,clips(id).guardia,0)
 const grupo=k=>d.vertices[j+k].map(v=>relativo(w[j],deformado(v,w)).map(x=>x*1000))
 const lim=g=>[0,1,2].map(k=>[Math.min,Math.max].map(f=>Math.round(f(...g.map(x=>x[k])))).join('/')).join(' ')
 const u=grupo(3),v=[4,5,6,7,8,9,10,11,12].flatMap(grupo)
 let r=100
 for(const a of u)for(const b of v)r=Math.min(r,largo(menos(a,b)))
 console.log(id,j,lim(u),r.toFixed(2),[6,9,12,15].map(k=>Math.round(Math.max(...grupo(k).map(x=>x[0])))).join(','))
 }
}
