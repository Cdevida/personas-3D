import {deformado} from '../../Cuerpo/malla.mjs'
import {modelo,dedos,fk,relativo} from './motor.mjs'
export function nube(d,w,j){
 return Array.from({length:6},(_,i)=>Array.from({length:i?3:1},(_,a)=>d.vertices[i?j+1+3*(i-1)+a:j]||[]).flat().map(v=>relativo(w[j],deformado(v,w))))
}
import {norma,menos,punto,por,largo,lim} from './motor.mjs'
import {azarDe} from '../../Cuerpo/mates.mjs'
export function distancia(grupos,[x,y,u,v],k,r=14){
 const eje=norma([u,v,-k])
 return grupos.map(g=>{
 let m=Infinity
 for(const [a,b,c] of g){
 const p=[a*1000-x,b*1000-y,c*1000]
 m=Math.min(m,punto(p,p)-punto(p,eje)**2)
 }
 return Math.sqrt(m)-r
 })
}
if(import.meta.main){
 const datos={},azar=azarDe(430)
 for(const id of ['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']){
 const d=modelo(id)
 datos[id]={}
 for(const j of [13,36]){
 const q=d.huesos.map(h=>h.q),k=j==13?-1:1
 let anterior,grupos
 function mide(a){
 if(!anterior||a.slice(4).some((x,i)=>x!=anterior[i+4])){
 dedos(q,d.huesos,j,k,1,'agarre',a)
 grupos=nube(d,fk(d,q,[0,0,0]),j)
 anterior=a
 }
 return distancia(grupos,a,k)
 }
 const inicial=[72*d.s,34*d.s,.33,-.43,1,.2,1.3,.65,52,80,48,54,84,54,50,82,52,46,76,45]
 const pasos=[6,6,.16,.15,.22,.26,.3,.28,...Array(12).fill(10)]
 const coste=a=>mide(a).reduce((s,v,i)=>s+(v<-.6?9:i==1?3:.6)*(v-.35)**2,0)+a.reduce((s,v,i)=>s+.48*((v-inicial[i])/pasos[i])**2,0)
 let mejor=inicial,e=coste(mejor)
 for(let vuelta=0;vuelta<12;vuelta++)for(let i=0;i<20;i++){
 for(const paso of [-1,1,-.4,.4]){
 const a=mejor.slice();a[i]+=pasos[i]*paso*(1-vuelta/13)
 const c=coste(a)
 if(c<e){mejor=a;e=c}
 }}
 console.error(id,j,mide(mejor).map(x=>+x.toFixed(2)))
 datos[id][j]=mejor.map(x=>+x.toFixed(5))
 }}
 console.log(JSON.stringify(datos,null,1))
}
