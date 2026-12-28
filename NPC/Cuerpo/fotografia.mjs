// Posición respecto al teléfono vertical. +X apunta a la izquierda del fotógrafo.
// La pantalla está en -Z. Las trayectorias de las yemas se dan en milímetros.
import {mas,menos,por,largo,punto,lim,qpor,qinv,qrota,qbase,qentre,qeje,GRADO} from './mates.mjs'
import {deformado} from './malla.mjs'
import {distancia} from './agarres.mjs'
const X=[1,0,0]
export const encuadre={objeto:'movil',referencia:'ojos',pos:[0,-88,359],giro:0,
 R:{centro:[-18,-23,41],giro:[43,24,-3],
 // Cada pareja da el rumbo y la inclinación de una falange.
 dedos:[
 [67,4,73,-15,89,-18],[20,-9,12,-14,6,-47],[10,-5,6,-16,0,-68],
 [0,-7,-4,-27,-12,-88],[-25,-15,-24,-37,-20,-83]
 ],
 yemas:[[-33,31,-13],[42,12,0],[44,-11,-4],[43,-34,-6],[20,-82,-3]]},
 L:{centro:[-71,-93,-16],giro:[62,22,-96],
 dedos:[[60,34,41,20,19,10],[23,24,17,14,9,0],[22,40,34,11,45,-21],
 [21,38,39,9,64,-26],[12,34,35,3,68,-31]],
 yemas:[[-41,-62,-6],[-8,-51,-15],[-22,-60,16],[-40,-72,14],[-42,-89,22]]}}
const rad=a=>a*GRADO
function rumbo(a,b){
 return [Math.cos(rad(a))*Math.cos(rad(b)),Math.sin(rad(a))*Math.cos(rad(b)),Math.sin(rad(b))]
}
// Mínimos cuadrados amortiguados. Recalcular la aproximación lineal después
// de cada paso aceptado para que las yemas puedan rodar por el redondeo.
function ajustar(x,funcion,iteraciones){
 let lambda=.3
 const suma=v=>puntoLargo(v,v)
 function puntoLargo(a,b){let v=0;for(let i=0;i<a.length;i++)v+=a[i]*b[i];return v}
 for(let k=0;k<iteraciones;k++){
   const r=funcion(x),n=x.length
   const j=x.map((v,i)=>{
     x[i]+=.04
     const f=funcion(x)
     x[i]=v
     return f.map((a,h)=>(a-r[h])/.04)
   })
   const normal=j.map(a=>[...j.map(b=>puntoLargo(a,b)),-puntoLargo(r,a)])
   for(let intento=0;intento<6;intento++){
     const a=normal.map(v=>v.slice())
     for(let i=0;i<n;i++)a[i][i]+=lambda
     for(let i=0;i<n;i++)for(let h=0;h<n;h++)if(h!==i){
       const f=a[h][i]/a[i][i]
       for(let p=i;p<=n;p++)a[h][p]-=f*a[i][p]
     }
     const nuevo=x.map((v,i)=>v+lim(a[i][n]/a[i][i],-12,12))
     if(suma(funcion(nuevo))<suma(r)){
       x.splice(0,n,...nuevo);lambda=Math.max(.0005,lambda*.42);break
     }
     lambda*=5
   }
   if(lambda>1e6)break
 }
 funcion(x)
}
export function calibrarFoto(c,l,dedos){
 const m=c.b[l+' Hand'],h=c.d.huesos,base=c.manoRef[l].base
 const a=encuadre[l],inicial=[...a.centro,...a.giro,...a.dedos.flat()]
 // Con menos alcance de brazo el teléfono exige algo más de pronación.
 const corto=lim((.269-largo(h[m].t))/.026,0,1)
 if(l==='R'){
   inicial[4]+=7*corto
   inicial[2]+=4*corto
 }else inicial[4]+=9*corto
 const x=inicial.slice(),w=[],q=[],reposo=[]
 reposo[m]=[0,0,0,1]
 for(let i=m+1;i<=m+15;i++)reposo[i]=qpor(reposo[h[i].padre],h[i].q)
 const s=l==='R'?1:-1
 const espejo=v=>[s*v[0],v[1],v[2]]
 const medidas=[]
 let objetivo=null,resto=0,peso=.6
 function error(x,fuerza){
   resto=0
   const e=x.map((v,i)=>(v-inicial[i])*(i<3?.15:i<6?1.05:.084))
   e.push(corto*1.35*(x[4]-inicial[4]))
   const frente=rumbo(x[3],x[4])
   const palma=qrota(qeje(frente,rad(x[5])),[0,0,-1])
   const mano=qpor(qbase(espejo(frente),espejo(palma)),qinv(base))
   w[m]={p:menos(por(espejo(x.slice(0,3)),.001),qrota(mano,h[m+7].t)),q:mano}
   const antebrazo=qpor(mano,qinv(h[m].q))
   w[m-1]={q:antebrazo,p:menos(w[m].p,qrota(antebrazo,h[m].t))}
   let anterior=0
   for(let j=0;j<5;j++){
     let eje=frente,flex=0
     for(let k=0;k<3;k++){
       const i=m+1+j*3+k,padre=w[h[i].padre],p=mas(padre.p,qrota(padre.q,h[i].t))
       const b=6+6*j+2*k,v=rumbo(x[b],x[b+1])
       const r=qpor(mano,reposo[i]),g=qpor(qentre(qrota(r,X),espejo(v)),r)
       w[i]={p,q:g};q[i]=qpor(qinv(padre.q),g)
       const angulo=Math.acos(lim(punto(eje,v),-1,1))/GRADO
       flex+=angulo
       e.push(Math.max(0,angulo-(k===0?78:70))*.45,Math.max(0,7-angulo)*.45)
       eje=v
     }
     const f=w[m+3*j+3],fin=espejo(por(mas(f.p,qrota(f.q,X),.019),1000))
     e.push(...menos(fin,objetivo&&j===1?objetivo:a.yemas[j]).map((v,i)=>v*(objetivo&&j===1?1.5:i===1&&j!==4?.46:1)))
     if(j>=2)e.push(Math.max(0,anterior+5-flex)*.38)
     anterior=flex
   }
   for(let j=0;j<6;j++){
     let cruce=-100, roce=-100
     const bordes=[100,100,100]
     const min=[100,100,100],punta=[100,100,100]
     for(const v of dedos[j]){
       const p=deformado(v,w),d=1000*distancia('movil',p)
       const [u,y,z]=por(espejo(p),1000)
       if(l==='L'){
         // Dejar sitio bajo el teléfono al meñique de la otra mano.
         if(j===2)roce=Math.max(roce,Math.max(Math.min(39+u,-63-y,28-z),Math.min(49+u,49+y,29-z)))
         if(j===1)roce=Math.max(roce,Math.min(56+u,46+y,11+z))
         if(j===0||j===1)cruce=Math.max(cruce,Math.min(36+u,74+y,6+z))
         else cruce=Math.max(cruce,Math.min(36+u,74+y,6-z))
       }else if(j===0||j===5)cruce=Math.max(cruce,Math.min(36+u,74+y,j===0?6+z:6-z))
       else if(j===1||j===2||j===3)cruce=Math.max(cruce,Math.min(36-u,6-z))
       else if(j===4)cruce=Math.max(cruce,Math.min(74+y,6-z))
       if(j>=1&&j<=3&&l==='R'&&(v.a.j[v.i*4]-m)%3===0)bordes[v.nivel]=Math.min(bordes[v.nivel],Math.max(38-u,z-3.5))
       min[v.nivel]=Math.min(min[v.nivel],d)
       if((v.a.j[v.i*4]-m)%3===0)punta[v.nivel]=Math.min(punta[v.nivel],d)
     }
     if(j>=1&&j<=3&&l==='R'){
       resto=Math.max(resto,...bordes)
       e.push(fuerza*peso*Math.max(0,...bordes))
     }
     e.push(fuerza*Math.max(0,roce))
     e.push(fuerza*Math.max(0,cruce-.95))
     medidas[j]=min.map(d=>+d.toFixed(1))
     e.push((fuerza>=6?fuerza:0)*Math.min(0,Math.min(...min)+.72))
     if(objetivo&&j===1&&objetivo[2]<-22)e.push(Math.max(0,7-Math.min(...min)))
     else if(j<(l==="L"?4:5))e.push(fuerza*.48*Math.max(0,Math.max(...min)-1.9),Math.max(0,Math.min(...punta)-.3)*2)
     else if(l==="R")e.push(Math.max(0,Math.min(...min)-1)*1.6)
   }
   return e
 }
 for(const f of [.65,2,4,6,15])ajustar(x,v=>error(v,f),16)
 const coste=()=>error(x,14).reduce((a,v)=>a+v*v,0)
 let mejor=coste()
 for(const paso of [2,1,.6,.35,.2,.1,.05])for(let i=0;i<x.length;i++){
   const anterior=x[i]
   let optimo=anterior
   for(const signo of [-1,1]){
     x[i]=anterior+signo*paso
     const e=coste()
     if(e<mejor){mejor=e;optimo=x[i]}
   }
   x[i]=optimo
 }
 error(x,14)
 // Si la simplificación acorta la yema, dar prioridad a cubrir el canto
 // en los tres niveles sin hundir el dedo en la trasera.
 if(resto>1.3){
   peso=1.5
   for(const f of [2,6,14])ajustar(x,v=>error(v,f),18)
 }
 const pose={...w[m],dedos:q.slice(m+1),par:x.slice(),distancias:medidas.slice()}
 if(l==='L'){
   // Mover solamente el índice. La palma sigue apoyada mientras se pulsa.
   for(const [nombre,meta,inicio] of [
     ['apoyo',[-27,-60,-15],[52,-35,-6,39,-18,53]],
     ['subida',[-14,-47,-30],[46,-19,8,7,-24,26]]
   ]){
     objetivo=meta
     for(const f of [1,6,14])ajustar(inicio,v=>{
       x.splice(12,6,...v)
       return error(x,f)
     },12)
     pose[nombre]=q.slice(m+4,m+7)
   }
 }
 return pose
}
