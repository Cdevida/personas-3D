import {modelo,dedos,fk,relativo,largo,menos} from './motor.mjs'
import {deformado} from '../../Cuerpo/malla.mjs'
import {nube,distancia} from './manos.mjs'
const datos={}
for(const id of ['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']){
 if(!id.includes(process.argv[2]||''))continue
 const d=modelo(id)
 datos[id]={}
 for(const j of [13,36]){
 const q=d.huesos.map(h=>h.q),k=j==13?-1:1
 let anterior,grupos,extremo
 function mide(a){
 if(!anterior||a.slice(4).some((x,i)=>x!=anterior[i+4])){
 dedos(q,d.huesos,j,k,1,'agarre',a)
 const w=fk(d,q,[0,0,0])
 grupos=nube(d,w,j)
 for(const i of [3,6,9,12,15])grupos.push(d.vertices[j+i].map(v=>relativo(w[j],deformado(v,w))))
 extremo=grupos[6].reduce((r,x)=>Math.min(r,-k*x[2]*1000),1000)
 anterior=a
 }
 return distancia(grupos,a,k)
 }
 const inicial=[79*d.s,41*d.s,.45,-.43,.722,.24,-1.54,.87,53,76,37,55,78,40,52,84,38,51,82,35,.55]
 const pasos=[6,5,.13,.15,.19,.16,.28,.22,...Array(12).fill(9),.24]
 const coste=a=>{
 const v=mide(a)
 let forma=0
 for(let i=7;i<=10;i++){
  const borde=Math.min(...grupos[i].map(([x,y,z])=>1000*(x+k*z*a[2])-a[0]))
  forma+=.56*Math.max(0,borde+5)**2
 }
 const x=Math.max(...grupos[6].map(p=>p[0]*1000))
 forma+=.23*Math.max(0,98*d.s-x)**2
 return forma+v.reduce((s,v,i)=>s+(v<-.65?68*(v+.65)**2:i>=6?5*(v-1.1)**2:.12*v*v),0)+a.reduce((s,v,i)=>s+.53*((v-inicial[i])/pasos[i])**2,0)+Math.max(0,extremo+8)**2
 }
 let mejor=inicial,e=coste(mejor)
 for(let vuelta=0;vuelta<24;vuelta++)for(let i=0;i<21;i++){
 for(const paso of [-1,1,-.38,.38]){
 const a=mejor.slice();a[i]+=pasos[i]*paso*(1-vuelta/25)
 const c=coste(a)
 if(c<e){mejor=a;e=c}
 }}
 console.error(id,j,mide(mejor).map(x=>+x.toFixed(1)).join(','),extremo.toFixed(1))
 datos[id][j]=mejor.map(x=>+x.toFixed(6))
 }}
console.log(JSON.stringify(datos,null,1))
