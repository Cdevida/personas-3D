import {mas,menos,largo,lim,puntoEn,relativo,rot,ry,mul} from './motor.mjs'
import {posicion} from './medidas.mjs'
// Distancia entre dos sólidos de revolución. Se muestrea el eje cada 2 mm.
export function separacion(a,b,par){
 const A=posicion(a.w,a.objetos[0]),B=posicion(b.w,b.objetos[0])
 B.p=mas([par.x,0,par.z],rot(ry(par.giro),B.p));B.q=mul(ry(par.giro),B.q)
 const radio=y=>y<.1?.014:y<.19?.014+(y-.1)*.022:y<.46?.016+(y-.19)*.052:y<.51?.03+(y-.46)*.06:.033
 let m=Infinity
 for(let i=0;i<=409;i++){
  const h=-.16+i*.002
  const [x,y,z]=relativo(B,puntoEn(A,[0,h,0]))
  const d=Math.hypot(x,z)-radio(y)-radio(h)
  m=Math.min(m,Math.max(d,y-.66,-.169-y))
 }
 return m
}
