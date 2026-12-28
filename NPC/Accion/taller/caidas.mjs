import {arco,tramo,curva,resolver,entre,rx,ry,rz,X,Y,Z,I,mul,rot,slerp,mas,por,norma,ejes,giro,lim,minimo} from './motor.mjs'
// Secuencia con apoyo continuo. Las claves de altura son las del centro de la pelvis.
export function caida(p){
 const {d,nombre,t,s,m}=p
 const lado=m?-1:1,atras=nombre=='caer_de_espaldas',salto=nombre=='tirarse_al_suelo'
 const u=t+(d.id.endsWith('Ramon')?-.037:d.id.endsWith('Carmen')?.042:0)*Math.sin(t*Math.PI)
 const impacto=tramo(u,0,.115,.14,.29),g=curva(u,.28,.61)
 const local=a=>por(a,s)
 if(atras){
  const [y,z]=arco(u,[0,.884,0],[.117,.917,-.078],[.289,.794,-.296],[.476,.161,-.786],[.53,.152,-.844],[.693,.133,-.942],[1,.137,-.962])
  p.r=local([lado*(.084*g-.064*impacto),y+(m?.012:.031)*curva(u,.403,.5),z])
  p.raiz=giro(lado*(.19-.26*g),-.12-.88*g-.53*curva(u,.475,.733))
  const cae=curva(u,.4,.727)
  p.torso=giro(lado*(.27-.47*impacto-.18*g),.136-.39*impacto-(m?1.99:1.923)*cae,.14*lado*impacto)
  // El cuello sostiene la cabeza durante el contacto de la espalda.
  const ramon=d.id.endsWith("Ramon"),lucia=d.id.endsWith("Lucia")
  p.cuello=mul(rx(.298*tramo(u,.422,.637,.738,.888)+(lucia?.126:ramon?-.211:m?-.092:-.061)*curva(u,.746,.898)),p.torso)
  if(lucia)p.torso=mul(rx(-.052*cae),p.torso)
  p.cabeza=giro(lado*(.28-.74*impacto+.55*cae),.21-.48*impacto-1.712*curva(u,.577,.884))
  for(const b of [p.R,p.L]){
   const k=b.k,paso=k==lado
   const pie=paso?curva(u,.085,.282):0,estira=curva(u,.493,.86)
   b.pie=local([k*(.156+.113*estira),.112,(paso?.123-.639*pie:-.106)+(paso?.31:.016)*estira])
   b.apoyo=!paso||!pie||pie===1
   b.pie[1]+=.092*Math.sin(Math.PI*pie)
   b.qp=giro(.26*k,-.89*curva(u,paso?.58:.297,.884))
   b.rod=[k*(.218+.391*g),g,1-g]
   const amortigua=curva(u,paso?.245:.339,paso?.546:.628)
   const arranque=m?[k*.177,.52,.267]:[k*.338,.183,.182]
   b.mano=entre(mas(p.r,local(mas(arranque,[k*.163,.256,.118],impacto))),local([k*.578,m?.058:.056,-1.053-.119*cae]),amortigua)
   b.codo=[k,-.85+1.49*g,-.46]
   b.qm=slerp(resolver(p).w[k<0?13:36].q,ejes([k,0,.16],[0,-1,0]),amortigua)
   b.cierre=(m?.92:.28)*(1-amortigua)+.035*amortigua
  }
 }else delante(p,u,salto)
}
function delante(p,u,salto){
 const {m,s}=p,lado=m?-1:1
 const carga=tramo(u,0,.209,.269,.391),baja=curva(u,.163,.442),tumba=curva(u,.406,.682),llega=curva(u,.241,.501)
 const [y,z]=salto?arco(u,[0,.86,0],[.191,.752,.33],[.283,.763,.632],[.46,.375,1.138],[.63,.163,1.374],[1,.188,1.488]):
 arco(u,[0,.902,0],[.19,.859,.094],[.397,.419,.391],[.48,.395,.464],[.688,.15,.833],[1,.177,.833])
 const giroLateral=lado*(salto?.84:.12)
 p.r=por([giroLateral*tumba*.34,y,z],s)
 p.raiz=giro(lado*(salto?.37:-.13)*(1-tumba),.11+.455*baja+.986*tumba,giroLateral*tumba)
 p.torso=giro(-lado*.264*(1-tumba),.066+(salto?.65:.28)*carga+1.211*baja+(m?.435:.491)*tumba,giroLateral*tumba)
 // Extender el cuello al amortiguar para que la barbilla no levante el tórax.
 const rama=p.d.id.split('_')[1]
 const ajuste={Ramon:.002,Mateo:.064,Lucia:.107,Carmen:.09}[rama]
 p.torso=mul(rx(ajuste*tumba),p.torso)
 p.cuello=slerp(p.torso,giro(0,rama=='Carmen'?1.01:rama=='Ramon'?1.74:1.295,giroLateral),curva(u,.395,.63))
 const acople=salto?(m?[.097,-.186]:[0,rama=='Ramon'?.321:.212]):({Ramon:[0,.181],Lucia:[.028,-.074],Carmen:[.082,-.182],Mateo:[0,.022]})[rama]
 p.torso=mul(rx(acople[0]*tumba),p.torso)
 p.cuello=mul(rx(acople[1]*tumba),p.cuello)
 p.cabeza=giro(lado*(salto?-.36:.21),.12+.85*baja-(m?.532:.368)*tumba,lado*(.83*tumba))
 for(const h of [p.R,p.L]){
  const k=h.k,guia=k==lado
  const paso=salto?(guia?curva(u,0,.19):curva(u,.244,.458)):0
  h.pie=por([k*(.139+.095*tumba),.112,salto?(guia?.113+.394*paso:-.18+.59*paso)+.335*tumba:(guia?.068:-.092)+.112*tumba],s)
  h.apoyo=!(paso>0&&paso<1)
  h.pie[1]+=.124*Math.sin(paso*Math.PI)
  h.qp=giro(.163*k,1.298*curva(u,.238,.456)+1.62*curva(u,.438,.677))
  const plano=curva(u,.456,.673)
  const cadera=resolver(p).w[k<0?6:29].p
  h.pie=entre(h.pie,mas(cadera,[k*.128,.121-cadera[1],-.788*s]),plano)
  h.rod=entre([k*.237,-baja,1-baja],[k,.14,0],plano)
  h.codo=[k,.376*baja+(salto?.78:0)*tumba,-.51]
  const busca=salto?curva(u,guia?.089:.237,guia?.401:.567):curva(u,.232,.516)
  const arranque=salto?[k*.235,guia?.267:.37,guia?-.254:.434]:m?[.086*k,.41,.284]:[.216*k,-.09,.115]
  const meta=salto?[k*.33+giroLateral*.33,.058,guia?2.087:1.823]:[k*.367,.06,1.128+.508*tumba]
  h.mano=entre(mas(p.r,por(arranque,s)),por(meta,s),busca)
  h.mano[1]-=(rama=="Ramon"?.039:rama=="Carmen"?.013:0)*tumba
  h.mano[1]+=.212*tramo(u,.09,.289,.302,.459)
  h.qm=slerp(resolver(p).w[k<0?13:36].q,ejes([k*.46,0,1],[0,-1,0]),busca)
  h.cierre=(m?.91:.17)*(1-busca)+.024*busca
 }
}
