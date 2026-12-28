import {mas,menos,por,lim,punto,cruz,rot,mul,inv,relativo,puntoEn,rx,ry,rz,X,Y,Z,muestra,curva} from './motor.mjs'
import {qentre} from '../../Cuerpo/mates.mjs'
import {deformado} from '../../Cuerpo/malla.mjs'
import {objetosEn} from '../accion.mjs'
import {posicion} from './medidas.mjs'
import {superficie} from './volumen.mjs'
export const nombres=['apuntar','disparar','sacar_la_pistola','guardar_la_pistola','recargar','asomarse_y_cubrirse']
export function union(n,t){
 if(n=='recargar')return 1-curva(t,.094,.222)+curva(t,.687,.872)
 if(n.includes('pistola'))return curva(n.startsWith('sacar')?t:1-t,.374,.564)
 return 1
}
export function referencia(d,c,i){
 const w=muestra(d,c,i),o=posicion(w,objetosEn(c,i/60).find(o=>o.nombre=='pistola'))
 return {w,o}
}
const escalar=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
const suma=(a,b,k)=>a.map((v,i)=>v+b[i]*k)
export function minimiza(x,evalua,n){
 let a=evalua(x),hist=[]
 for(let i=0;i<n;i++){
  let v=a.g.map(t=>-t)
  for(const h of hist.slice().reverse()){h.alfa=escalar(h.s,v)/h.sy;v=suma(v,h.y,-h.alfa)}
  const h=hist.at(-1),u=h?h.sy/escalar(h.y,h.y):.15
  v=v.map(t=>t*u)
  for(const h of hist)v=suma(v,h.s,h.alfa-escalar(h.y,v)/h.sy)
  let t=Math.min(1,16/Math.hypot(...v)),b,z
  for(;t>1e-6;t*=.48){
   z=suma(x,v,t);b=evalua(z)
   if(b.coste<a.coste)break
  }
  if(t<=1e-6)break
  const s=suma(z,x,-1),y=suma(b.g,a.g,-1),sy=escalar(s,y)
  if(sy>1e-9){hist.push({s,y,sy});if(hist.length>9)hist.shift()}
  x=z;a=b
 }
 return x
}
const base=[0,0,0,0,0,0,0,0,.13,.16,...Array.from({length:4},()=>[0,.83,1.27,.73]).flat()]
const escala=[265,265,90,90,90,86,86,30,50,25,...Array(4).fill([56,56,35,18]).flat()]
const inicio=base.map((_,k)=>({2:-19,3:-9,4:7,10:-5,11:-11,12:-13,13:-4,15:-8,16:-12,19:-7,20:-9,23:-5,24:-5}[k]||0))
export function prepara(d,clips,disparo=false){
 const {w,o}=referencia(d,clips.apuntar,clips.apuntar.n-1)
 const mano=superficie(d,w,o)
 const tiro=referencia(d,clips.disparar,Math.round(.408*(clips.disparar.n-1)))
 const doblado=disparo&&superficie(d,tiro.w,tiro.o)
 const mide=!disparo?mano:(x,y,z,solo=false)=>solo?mano(x,y,z,true):Math.min(mano(x,y,z),doblado(x,y,z))
 const palma=mul(inv(o.q),w[36].q)
 const pulgar=mul(qentre(X,rot(inv(palma),[-.36,.63,.69])),rx(1.43))
 const vertices=[]
 for(let j=36;j<=51;j++){
  const grupo=d.vertices[j],fin=(j-36)%3==0
  for(const v of grupo){
   const pesos=v.pesos.map(a=>({...a,v:por(a.v,1000)}))
   const yema=fin&&(j==36||pesos[0].v[0]>(j==39?19:j==51?11:15))?(j-36)/3:-1
   vertices.push({j,pesos,yema})
  }
 }
 const enlaces=d.huesos.map(h=>por(h.t,1000))
 function resolver(c,i){
  const {w,o}=referencia(d,c,i),f=[]
  for(const j of [34,35])f[j]={p:por(relativo(o,w[j].p),1000),q:mul(inv(o.q),w[j].q)}
  const antebrazo=f[35].q
  const puntos=[],ejes=[],q=[]
  function pose(x){
   const a=x.map((v,k)=>base[k]+v/escala[k])
   const cadena=(j,p,r,k,...giros)=>{
    for(const [e,g] of giros){
     puntos[k]=p;ejes[k++]=rot(r,e);r=mul(r,g)
    }
    f[j]={p,q:r};q[j]=mul(inv(f[d.huesos[j].padre].q),r)
   }
   cadena(35,f[35].p,antebrazo,0,[Y,ry(a[0])],[Z,rz(a[1])])
   cadena(36,puntoEn(f[35],enlaces[36]),palma,2,[X,rx(a[2])],[Y,ry(a[3])],[Z,rz(a[4])])
   for(let h=0;h<5;h++){
    const j=37+h*3,k=h?6+h*4:5
    let r=f[36].q
    if(!h)r=mul(r,pulgar)
    cadena(j,puntoEn(f[36],enlaces[j]),r,k,[Y,ry(a[k])],[Z,rz(a[k+1])],...(h?[]:[[X,rx(a[k+2])]]))
    const b=h?k+2:k+3
    for(let v=1;v<=2;v++)cadena(j+v,puntoEn(f[j+v-1],enlaces[j+v]),f[j+v-1].q,b+v-1,[Z,rz(a[b+v-1])])
   }
   return q
  }
  function coste(x,peso,paso,guia){
   pose(x)
   let valor=0
   const g=x.map(()=>0),fuerzas=[],pares=[]
   for(let j=35;j<=51;j++){fuerzas[j]=[0,0,0];pares[j]=[0,0,0]}
   function fuerza(j,p,v){
    fuerzas[j]=mas(fuerzas[j],v)
    pares[j]=mas(pares[j],cruz(p,v))
   }
   function meta(j,p,t,k){
    const u=menos(p,t);valor+=.5*k*punto(u,u);fuerza(j,p,por(u,k))
   }
   // Los cuatro dedos se superponen a los de la derecha por debajo del guardamonte.
   const metas=[disparo?[30,25,39]:[20,26,38],[-29,2,43],[-25,-15,42],[-21,-32,37],[-14,-43,25]]
   for(let h=0;h<5;h++){
    const j=39+h*3
    meta(j,puntoEn(f[j],[h?18:24,0,0]),metas[h],h?.24:.32)
    if(h){meta(j-2,f[j-2].p,[37,21-19*h,39],.155);meta(j-1,f[j-1].p,[10,21-19*h,66-3*h],h==1?.68:.18)}
    else meta(38,f[38].p,disparo?[40,0,1]:[36,4,0],.57)
   }
   // Mantener juntas las falanges sin cruzar los nudillos.
   for(let j=40;j<=48;j++){
    const u=f[j].p,v=f[j+3].p
    const dy=u[1]-v[1],error=dy-lim(dy,j<=42?16:15,22)
    valor+=1.3*error*error
    fuerza(j,u,[0,2.6*error,0]);fuerza(j+3,v,[0,-2.6*error,0])
   }
   for(const j of [41,42]){
    const p=f[j].p,e=Math.max(0,p[1]-6)
    valor+=2*e*e;fuerza(j,p,[0,4*e,0])
   }
   const minimos=Array(6).fill(100),contactos=[]
   function contacto(v,p,d,k,solo=false){
    const [x,y,z]=p,b=.21
    const grad=[mide(x+b,y,z,solo)-mide(x-b,y,z,solo),mide(x,y+b,z,solo)-mide(x,y-b,z,solo),mide(x,y,z+b,solo)-mide(x,y,z-b,solo)]
    valor+=.5*k*d*d
    fuerza(v.j,p,por(grad,k*d/(2*b)))
   }
   for(let m=0;m<vertices.length;m+=paso){
    const v=vertices[m],p=deformado(v,f),dist=mide(...p),l=v.yema
    if(l>=0){const t=mide(...p,true);if(t<minimos[l]){minimos[l]=t;contactos[l]=[v,p]}}
    if(dist<-.28)contacto(v,p,dist+.28,peso*.58)
   }
   minimos.forEach((v,k)=>{if(v>1)contacto(...contactos[k],v-1,peso*(k?1:.59),true)})
   for(let j=51;j>=35;j--){
    const b=j==35?0:j==36?2:j<40?[5,8,9][j-37]:10+4*Math.floor((j-40)/3)+[0,2,3][(j-40)%3]
    const n=j==36||j==37?3:j==35||j>=40&&(j-40)%3==0?2:1
    const par=menos(pares[j],cruz(puntos[b],fuerzas[j]))
    for(let k=b;k<b+n;k++)g[k]=punto(ejes[k],par)/escala[k]
    const padre=d.huesos[j].padre
    if(j>35){fuerzas[padre]=mas(fuerzas[padre],fuerzas[j]);pares[padre]=mas(pares[padre],j==36?cruz(f[36].p,fuerzas[36]):pares[j])}
   }
   for(let k=0;k<x.length;k++){
    const c=k<2?.36:k<5?.032:k<10?.026:.048
    const a=base[k]+x[k]/escala[k]
    const extremos=k<2?[-.19,.19]:k<5?[-.78,.78]:k<8?[-.65,.65]:k<10?[-.24,.305]:[[-.34,.34],[.32,1.55],[.88,1.88],[.52,1.47]][(k-10)%4]
    const fuera=a-lim(a,...extremos),vecino=guia?x[k]-guia[k]:0
    valor+=.5*c*x[k]**2+3000*fuera**2+.23*vecino**2
    g[k]+=c*x[k]+6000*fuera/escala[k]+.46*vecino
   }
   return {coste:valor,g}
  }
  function ajusta(guia){
   let x=guia||(disparo&&d.id.endsWith("Ramon")?[-3,7,-41,-9,28,-8,4,-16,1,2,-20,-22,-15,-4,-12,-16,-14,5,-1,-25,4,13,-9,-12,6,7]:d.id.endsWith("Mateo")?[-7,-1,-35,-17,30,-11,4,0,-6,4,-20,-23,-15,-4,-3,-19,-13,12,15,-26,-9,13,-5,-21,9,11]:inicio.map((v,k)=>({2:-32,3:-9,4:15,10:-12,11:-18,12:-14,13:-4}[k]??v)))
   for(const [peso,paso,n] of guia?[[6,3,18],[42,1,20]]:[[.4,4,50],[4,2,38],[42,1,67]])
    x=minimiza(x,z=>coste(z,peso,paso,guia),n)
   return x
  }
  function control(x){
   pose(x)
   const min=Array(6).fill(100)
   let peor=100
   for(const v of vertices){
    const t=mide(...deformado(v,f));peor=Math.min(peor,t)
    if(v.yema>=0)min[v.yema]=Math.min(min[v.yema],mide(...deformado(v,f),true))
   }
   return [peor,...min]
  }
  function aproxima(x,blanco){
   const [u,v,w]=rot(inv(antebrazo),menos(blanco,f[35].p))
   return [-265*Math.atan2(w,u),265*Math.atan2(v,Math.hypot(u,w)),...x.slice(2)]
  }
  return {pose,ajusta,control,f,aproxima}
 }
 return {resolver,vertices,mide}
}
