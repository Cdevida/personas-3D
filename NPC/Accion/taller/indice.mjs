import {modelo,muestra,puntoEn,relativo,largo,menos,mas,rot,ry,mul,inv,minimo,lim,GRADO,rz,fk} from './motor.mjs'
import {empune} from './captura.mjs'
import {deformado} from '../../Cuerpo/malla.mjs'
for(const id of ['Policia_Mateo','Policia_Lucia','Policia_Ramon','Ciudadana_Carmen']){
 const d=modelo(id),e=empune(d,13),q=d.huesos.map(x=>x.q)
 let coste=Infinity,mejor
 for(let y=-25;y<=35;y+=5)for(let a=-4;a<=55;a+=5)for(let b=18;b<=94;b+=8)for(let c=10;c<=72;c+=10){
  ;[q[17],q[18],q[19]]=[a,b,c].map(x=>rz(x*GRADO))
  q[17]=mul(ry(y*GRADO),q[17]);const w=fk(d,q,[0,0,0]),o={p:puntoEn(w[13],e.p),q:mul(w[13].q,e.q)}
  let dentro=0,gatillo=100
  for(const j of [17,18,19])for(const v of d.vertices[j]){
   const [x,y,z]=relativo(o,deformado(v,w)).map(r=>r*1000)
   const caja=(ancho,alto,fondo,h,f)=>Math.max(Math.abs(x)-ancho,Math.abs(y-h)-alto,Math.abs(z-f)-fondo)
   dentro=Math.min(dentro,Math.max(Math.hypot(x,z)-14,Math.abs(y+8)-58.5),caja(15.5,14.5,90.5,79,47),caja(14,9,68.5,57,32),caja(5.5,2,23,17,34),caja(5.5,15.5,2,33,55))
   gatillo=Math.min(gatillo,Math.hypot(x,y-34,z-32)-2.7)
  }
  const valor=dentro**2*5+gatillo**2+.002*((a-12)**2+(b-44)**2+(c-28)**2)
  if(valor<coste){coste=valor;mejor=[y,a,b,c,dentro,gatillo]}
 }
 console.log(id,mejor)
}
