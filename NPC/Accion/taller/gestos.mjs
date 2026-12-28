import {arco,tramo,curva,resolver,entre,rx,ry,rz,X,Y,Z,I,mul,inv,rot,slerp,mas,menos,por,largo,norma,ejes,lim,giro,GRADO,puntoEn} from './motor.mjs'
import {empune} from './captura.mjs'
const local=(p,v)=>mas(p.r,v,p.s)
export function gestos(p){
 const {d,s,nombre:n,r,t,R,L,m,civil,pesado}=p
 const c=tramo(t,.03,.31,.63,.94),a=curva(t,.06,.36)
 function busca(h,v,peso,cierre){
  h.mano=entre(h.mano,local(p,v),peso)
  h.codo=norma(entre(h.codo,[h.k*.64,-1,-.28],peso*.83))
  h.cierre=cierre
 }
 if(/guardia|gancho|combinacion|directo|patada|codazo|rodillazo/.test(n)){

  if(n=="guardia")p.cabeza=slerp(p.cabeza,giro(0,.121),.51)
  if(n=="codazo"){
   if(m)L.cierre=.561
   const u=tramo(t,.09,.36,.49,.79)
   busca(R,[.149,.49,.267],u*.89,1)
   R.codo=entre(R.codo,[-.65,.53,1],u)
  }
  if(n=='rodillazo'){
   const u=tramo(t,.17,.436,.565,.81)
   R.pie=entre(R.pie,local(p,[-.121,-.24,.249]),u)
   R.rod=entre(R.rod,[-.1,.61,1],u)
   R.qp=slerp(R.qp,rx(1.09),u)
  }
  if(civil)for(const h of [R,L])h.mano[1]-=.081*(1-c)
  return
 }
 if(n=='empujon'){
  const f=(p.marco-(m?1062:234))/2,u=tramo(f,-15,2,4,22)
  for(const h of [R,L]){
   busca(h,[h.k*.148,.412,.721],u,m?.103:.336)
   h.qm=slerp(resolver(p).w[h.k<0?13:36].q,ejes(Y,Z),u)
  }
 }else if(n=='bloquear_arriba'){
  busca(L,[.086,m?.801:.73,.331],tramo(t,.05,.355,.603,.89),m?.49:1)
  L.codo=entre(L.codo,[.62,-1,.49],c)
  R.cierre=m?.75:1
 }else if(n=='bloquear_abajo'){
  const h=m?R:L
  busca(h,[h.k*.27,-.015,.44],c*.72,m?.86:.22)
  ;(m?L:R).cierre=.88
 }else if(/cubrirse|esquivar|golpe_en|tambalearse/.test(n)){
  if(n=='esquivar_atras'){
   p.torso=p.columna[3]=mul(rx(-.49*c),p.torso)
   p.cabeza=mul(rx(-.22*c),p.cabeza)
   for(const h of [R,L])h.mano[1]+=.22*c
  }
  const alto=n=='cubrirse_la_cabeza',cuerpo=n=='golpe_en_el_cuerpo',golpe=n.startsWith('golpe')
  const u=tramo(t,.29,.41,.445,.74)
  if(golpe){
   p.cabeza=mul(giro(cuerpo?.08*u:.51*u,cuerpo?.39*u:-.43*u),p.cabeza)
   p.columna[3]=p.torso=mul(rx((cuerpo?.39:-.17)*u),p.torso)
   p.r[2]-=.112*u
  }
  if(n!='tambalearse'&&n!='esquivar_de_lado')for(const h of [R,L]){
   const k=h.k
   const cara=resolver(p).w[5].p
   const v=alto?mas(cara,[k*.133,civil?-.071:.039,.124],s):local(p,[k*.16,.554,.277])
   h.mano=entre(h.mano,v,alto?.27+.73*a:cuerpo?.12:.49)
   if(cuerpo)h.mano=entre(h.mano,local(p,[k*.094,.22,.314]),u)
   h.codo=entre(h.codo,[k*.52,-1,.19],.74)
   h.cierre=alto||m?.46:1
  }
 }else if(n=='forcejear'||n=='agarrar_y_tirar'||n=='soltarse_de_un_agarre'){
  if(m)R.cierre=.61
  const libre=n=='soltarse_de_un_agarre',dos=n=='forcejear'
  const u=tramo(t,0,.177,.66,.902),g=tramo(t,.29,.46,.53,.73)
  for(const h of dos?[L,R]:[libre?L:R]){
   if(m&&!dos)(libre?R:L).cierre=.64
   const v=[h.k*.129,.215+.053*Math.sin(t*11),dos?.373:libre?.487+.063*g:.542-.131*g]
   busca(h,v,dos?.9:u,.31+.34*u)
   if(dos){
    const centro=entre(r,p.oponente,.5)
    h.mano=mas(centro,[h.k*.129,.241+.047*Math.sin(11*t),-.059])
    h.cierre=.589
   }
  }
 }else if(n=="proteger_a_otro"){
  if(m)for(const h of [L,R]){h.cierre=.06;h.mano[1]+=.145*a}
 }else if(n=="levantar_las_manos"){
  for(const h of [R,L]){
   busca(h,[h.k*(m?.332:.427),.984,.119],a,.04)
   h.qm=slerp(resolver(p).w[h.k<0?13:36].q,ejes(Y,Z),a)
  }
 }else if(n=='amenazar_con_el_dedo'){
  busca(R,[-.093,.51,.678],c*.86,.946)
  R.tipo='indice'
 }else if(/espos/.test(n)){
  const preso=n=='ser_esposado',g=curva(t,.11,.73)
  const u=tramo(t,.073,.27,.39,.69)
  const alza=.09+.049*Math.sin(16*t)*u
  for(const h of [R,L]){
   const k=h.k,b=curva(t,h==R?.04:.28,h==R?.409:.73)
   const pos=[k*(.078+.138*(1-b)),alza,preso?-.232:.432]
   h.mano=entre(h.mano,local(p,pos),.45+.55*b)
   h.mano[1]+=(.969-h.mano[1])*g
   h.codo=entre(h.codo,[k*.83,-.44,-.92],.98)
   h.cierre=preso?.52:.68
   h.qm=slerp(resolver(p).w[k<0?13:36].q,ejes(preso?[0,-.52,-1]:[0,-.53,1],[k,0,0]),b)
  }
  if(preso&&t>=.48)p.objetos.push({nombre:'esposas',hueso:null,posicion:mas(R.mano,[.078,.014,.021]),giro:ry((1-g)*1.48)})
 }
}
