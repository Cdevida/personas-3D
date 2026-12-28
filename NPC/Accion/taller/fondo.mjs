import {readFileSync} from 'node:fs'
import {carga,clips} from '../accion.mjs'
import {modelo,muestra} from './motor.mjs'
import {vertice,deformado} from '../../Cuerpo/malla.mjs'
carga(readFileSync('Movimientos-accion.bin'))
const id=process.argv[2]||'Policia_Mateo',d=modelo(id)
const V=d.malla.partes.flatMap(a=>Array.from(a.indices).filter((x,i)=>i%6==0).map(i=>vertice(d.malla,a,i)))
for(const [n,c] of Object.entries(clips(id))){
 if(!/tirarse|caer|rodar|levantarse|arrastrarse|alto|muro|descolgar/.test(n))continue
 let a=[]
 for(let i=0;i<c.n;i+=5){
 const w=muestra(d,c,i)
 let min=10,j
 for(const v of V){
 const p=deformado(v,w)
 const y=p[1]-(/muro|descolgar/.test(n)&&p[2]>.02?2:n.endsWith('alto')&&p[2]<-.085?.89:0)
 if(y<min){min=y;j=v.pesos[0].j}
 }
 if(min<-.01)a.push(i+':'+Math.round(min*100)+'/'+j)
 }
 console.log(n,a.join(' '))
}
