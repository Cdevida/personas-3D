import {readFileSync} from 'node:fs'
import {carga,clips} from '../accion.mjs'
import {modelo,muestra} from './motor.mjs'
import {vertice,deformado} from '../../Cuerpo/malla.mjs'
carga(readFileSync('Movimientos-accion.bin'))
for(const id of ['Policia_Mateo','Policia_Lucia']){
const d=modelo(id)
const V=d.malla.partes.flatMap(a=>Array.from(a.indices).filter((x,i)=>i%3==0).map(i=>vertice(d.malla,a,i)))
for(const n of ['trepar_un_muro','saltar_desde_alto','saltar_la_valla']){
const c=clips(id)[n],datos=[]
for(let i=0;i<c.n;i++){
const w=muestra(d,c,i)
let max=0,j
for(const v of V){
 const [x,y,z]=deformado(v,w)
 const h=n=='trepar_un_muro'?Math.min(z-(y<1.92?.02:0),2-y):n=='saltar_la_valla'?Math.min(1-y,.049-Math.abs(z)):Math.min(-z-.085,.89-y)
 if(h>max){max=h;j=v.pesos[0].j}
}
if(max>.008)datos.push(i+'/'+Math.round(max*1000)+'/'+j)
}
console.log(id,n,datos.join(' '))
}}
