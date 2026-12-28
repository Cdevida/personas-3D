import {vertice,deformado} from '../../Cuerpo/malla.mjs'
import {mas,menos,rot,ry,largo} from './motor.mjs'
// Puntos que se enfrentan en la proyección perpendicular al avance.
// Cada referencia conserva la primitiva y el índice del vértice, no su posición horneada.
function seleccion(d,clave,acepta){
 d.zonas??={}
 return d.zonas[clave]??=d.malla.partes.flatMap((a,k)=>Array.from(a.indices).filter(i=>acepta(a.j[4*i])).map(i=>({v:vertice(d.malla,a,i),ref:[k,i]})))
}
export function superficiePar(d,nombre,a,b,x,giro,otro=d,izquierda=false){
 const pie=nombre=='golpe_en_el_cuerpo'
 const dedos=nombre=='ser_esposado'||nombre=='soltarse_de_un_agarre'
 const acepta=j=>nombre=="tambalearse"?j==2||j==3||j==10||j==33:nombre=='golpe_en_la_cara'?j==5:nombre=='bloquear_arriba'?j==35||j==36:dedos?j==(giro?36:13):j<5
 const frente=seleccion(d,izquierda?'izquierda':pie?'bota':'puño',j=>izquierda?j>=36&&j<=51:pie?j==8||j==9:j>=13&&j<=28)
 const receptor=seleccion(otro,nombre,acepta)
 const red=new Map(),clave=(i,j)=>i*1000+j
 const paso=.016
 for(const {v,ref} of frente){
  const p=deformado(v,a.w),k=clave(Math.floor(p[0]/paso),Math.floor(p[1]/paso))
  if(!red.has(k))red.set(k,[])
  red.get(k).push({p,ref})
 }
 let z=-Infinity,refs
 const q=ry(giro)
 for(const {v,ref} of receptor){
  const p=rot(q,deformado(v,b.w));p[0]+=x
  const i=Math.floor(p[0]/paso),j=Math.floor(p[1]/paso)
  for(let u=i-1;u<=i+1;u++)for(let r=j-1;r<=j+1;r++){
   const puntos=red.get(clave(u,r))
   if(!puntos)continue
   for(const s of puntos){
    const h=s.p[2]-p[2]
    if(h<=z)continue
    if((p[0]-s.p[0])**2+(p[1]-s.p[1])**2>paso*paso)continue
    z=h;refs=[s.ref,ref]
   }
  }
 }
 return {z,refs}
}
export function verticeEn(d,w,[k,i]){
 return deformado(vertice(d.malla,d.malla.partes[k],i),w)
}
