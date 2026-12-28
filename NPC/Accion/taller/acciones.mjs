import {fuentes} from './fuentes.mjs'
import {coreografia} from './captura.mjs'
import {balistica,superficie} from './fisica.mjs'
import {tomas} from './tomas.mjs'
import {desplaza,fija,zancada,apoyoBajo} from './desplazamientos.mjs'
import {limita,preparar,modelo,arco,tramo,curva,resolver,suelo,entre,rx,ry,rz,X,Y,Z,I,mul,inv,rot,qbase,slerp,mas,menos,por,largo,norma,ejes,cruz,punto,suave,lim,giro,GRADO,puntoEn} from './motor.mjs'

export const lista=[
 ['directo_derecho','Golpear',...fuentes.directo_derecho],
 ['saltar_la_valla','Saltar',['127_25',3,193,96],['127_27',3,193,93]],
 ['sacar_el_bate','Bate',...fuentes.sacar_el_bate],...tomas
]

function objeto(p,nombre,hueso,posicion,giro){
 p.objetos.push({nombre,hueso,posicion,giro})
}
function valla(p){
 const {s,m,t,v}=p,u=(t-.49)*1.58
 const a=tramo(u,-.41,-.04,.045,.41),g=tramo(u,-.35,-.12,.1,.35)
 const z=u*(m?2.12:2.31)
 p.r=[.11*a,Math.max(.78*s,1.385-4.9*u*u),z]
 const mezcla=curva(Math.abs(u),.298,.397)
 p.r[1]+=(s*(.831+.045*Math.sin(16*Math.abs(u)))-p.r[1])*mezcla
 p.raiz=slerp(p.raiz,giro(-.3,.24,.92),a)
 p.torso=slerp(p.torso,giro(.27,.7,1.04),a)
 p.cabeza=slerp(p.cabeza,giro(.11,.38,.55),a)
 for(const b of [p.R,p.L]){
  const k=b.k
  b.captura=true
  b.pie=mas(p.r,menos(b.pie,v.Hips.p))
  b.pie[1]=Math.max(.12*s,b.pie[1])
  const alza=tramo(u,-.36,-.105,.075,.34)
  b.pie=entre(b.pie,mas(p.r,[.53+.12*k,-.109+.09*k,u*1.7-.144-.12*k],s),alza)
  b.rod=entre(b.rod,[.1,.1,1],a)
  b.qp=slerp(b.qp,giro(.35,.38,.85),a)
  const adelante=m?k:-k
  const apoyo=adelante<0?-.415:.449
  const cierra=tramo(u,apoyo-.21,apoyo-.093,apoyo+.097,apoyo+.223)
  const otro=adelante<0?.705:-.712
  const cambio=curva(Math.abs(u-otro),.217,.066)
  for(const [w,tiempo] of [[cierra,apoyo],[cambio,otro]]){
   b.pie=entre(b.pie,[k*.112,.117*s,tiempo*(m?2.12:2.31)],w)
   b.qp=slerp(b.qp,ry(k*.09),w)
   b.rod=entre(b.rod,[k*.1,0,1],w)
   if(w>.999)b.apoyo=true
  }
  if(k<0){
   b.captura=false
   const c=tramo(u,-.445,-.122,.052,.41)
   b.mano=entre(mas(p.r,menos(v.RightHand.p,v.Hips.p)),[-.34,1+({Policia_Mateo:.037,Policia_Lucia:.031,Policia_Ramon:.041,Ciudadana_Carmen:.037}[p.d.id]),-.024],c)
   b.mano[1]+=.092*tramo(u,-.39,-.289,-.232,-.146)
   b.codo=entre(b.codo,[-.6,.1,-1],c)
   b.qm=slerp(resolver(p).w[13].q,ejes(Z,[0,-1,0]),c)
   b.cierre=.16*(1-c)
   b.clav=entre(b.clav,[-1,-.18,.18],c)
  }
 }
 objeto(p,'valla',null,[0,0,0],I)
}
export function genera(d,[nombre,grupo,h,m]){
 if(fuentes[nombre])return coreografia(d,nombre)
 const toma=d.m?m:h,pre=preparar(d,toma),n=toma[3],fotogramas=[]
 for(let i=0;i<=n;i++){
  const p=pre(i);p.nombre=nombre
  if(nombre=='saltar_la_valla')valla(p)
  else desplaza(p)
  fotogramas.push(p)
 }
 if(/rodar|pasar|agachado|corriendo|levantarse/.test(nombre))fija(fotogramas)
 if(grupo=='Saltar'&&nombre!='tirarse_al_suelo'||/levantarse/.test(nombre))zancada(fotogramas)
 if(/arrastrarse|levantarse_de_espaldas/.test(nombre))apoyoBajo(fotogramas)
 let f=limita(d,fotogramas.map(suelo))
 if(/caer_|tirarse/.test(nombre))for(let paso=0;paso<3;paso++){
  superficie(d,nombre,f)
  for(const [i,p] of fotogramas.entries())p.r[1]=f[i].pel[1]
  f=limita(d,fotogramas.map(suelo))
 }
 superficie(d,nombre,f)
 balistica(d,nombre,f)
 return f
}
