import {empune} from './captura.mjs'
import {qentre} from '../../Cuerpo/mates.mjs'
import {arco,tramo,curva,resolver,entre,rx,ry,rz,X,Y,Z,I,mul,inv,rot,slerp,mas,menos,por,largo,norma,ejes,lim,giro,GRADO,puntoEn} from './motor.mjs'
export function mirada(p,q){
 const actual=rot(resolver(p).w[5].q,p.d.frente)
 p.cabeza=mul(qentre(actual,rot(q,Z)),p.cabeza)
}
export function armada(p){
 const {nombre:n,d,s,r,m,R,L,t}=p
 const saca=n=='sacar_la_pistola',guarda=n=='guardar_la_pistola',asoma=n=='asomarse_y_cubrirse',rec=n=='recargar',dis=n=='disparar'
 const u=guarda?1-t:t,extrae=saca||guarda
 const b=rec?tramo(t,.088,.342,.68,.886):0,o=asoma?1-tramo(t,.07,.337,.631,.917):0
 const f=dis?tramo(t,.398,.452,.459,.62):0
 const rumbo=(m?.094:-.078)+(asoma?(m?-.185:.182):0)
 const qvista=giro(rumbo,.018+p.civil*.034)
 const torsion=(m?.097:-.156)+.054*Math.sin(t*5)-.16*b
 const inclina=(m?.178:.148)-.093*f
 p.torso=giro(torsion,inclina,(m?.051:-.048)*o)
 p.columna[2]=giro(torsion*.73,inclina*.9)
 p.columna[3]=p.torso
 p.cuello=giro(rumbo,.13)
 p.cabeza=qvista
 mirada(p,mul(ry(rec?(m?-.674:.538)*Math.sin(10*t)*b:0),qvista))
 for(const h of [R,L]){
  h.clav=norma([h.k,-.096,(m?.59:.547)+.032*(1-o)-.17*f])
  h.codo=[h.k*(m?.71:.42),-1,-.38]
 }
 const w=resolver(p).w
 const ojos=mas(w[5].p,rot(qvista,[0,.081*s,.088*s]))
 const blanco=mas(ojos,rot(qvista,[-.032,-.097+.024*f,(p.pesado?.471:m?.45:.489)-.065*f]))
 const funda=mas(r,por([-.254,.018,.052],s))
 const local=v=>mas(r,por(v,s))
 let q=mul(qvista,rx(-.057*f)),centro=blanco
 const qf=rx(1.476)
 let junta=1
 if(extrae){
  const pecho=local([-.073,.397,.38])
  const vertical=mas(funda,[.012,.294,.018],s)
  centro=entre(funda,vertical,curva(u,.234,.411))
  centro=entre(centro,pecho,curva(u,.395,.57))
  centro=entre(centro,blanco,curva(u,.57,.829))
  q=slerp(qf,q,curva(u,.397,.565))
  junta=curva(u,.256,.564)
  p.objetos.push({nombre:'funda',hueso:null,posicion:funda,giro:qf})
 }else{
  const baja=n=='apuntar'?1-curva(t,.06,m?.421:.533):o
  centro=entre(blanco,local([-.074,.276,.392]),baja)
  centro=entre(centro,local([-.091,.332,.382]),b)
  q=mul(q,giro((m?.48:.26)*b,.727*baja+.339*b,.47*b))
 }
 const E=empune(d,13),F=empune(d,36)
 const emp=mul(q,inv(E.q))
 const busca=extrae?curva(u,0,.194):1
 R.mano=entre(local([-.317,.063,.227]),menos(centro,rot(emp,E.p)),busca)
 R.qm=slerp(resolver(p).w[13].q,emp,busca)
 R.tipo='gatillo';R.cierre=extrae?curva(u,.128,.236):1
 const libre=extrae&&u<.234
 p.objetos.push({nombre:'pistola',hueso:libre?null:13,posicion:libre?funda:E.p,giro:libre?qf:E.q})
 const union=mul(mul(q,ry(-.084)),inv(F.q))
 const envuelve=mas(centro,rot(q,[.021,-.029,.023]))
 L.mano=entre(local([.221,.362,.312]),menos(envuelve,rot(union,F.p)),junta)
 L.qm=slerp(resolver(p).w[36].q,union,junta)
 L.tipo='agarre';L.cierre=.296+.648*junta
 if(rec){
  const pos=entre(local([.275,.059,.128]),mas(centro,rot(q,[0,-.076,0])),curva(t,.376,.662))
  const sujeta=tramo(t,.094,.297,.687,.872),izquierda=mul(mul(q,ry(-1.04)),inv(F.q))
  L.mano=entre(L.mano,menos(pos,rot(izquierda,F.p)),sujeta)
  L.cierre+=.056*sujeta
  L.qm=slerp(L.qm,izquierda,sujeta)
  if(t>=.326&&t<.687)p.objetos.push({nombre:'cargador',hueso:36,posicion:F.p,giro:mul(F.q,ry(1.04))})
 }
 if(asoma)p.objetos.push({nombre:'muro',hueso:null,posicion:[m?-1.125:1.045,0,m?1.19:.926],giro:I})
}
// Relaja el índice fuera de la breve pulsación. La articulación de base lo separa del guardamonte.
export function indice(p,a){
 const u=p.nombre=='disparar'?tramo(p.t,.28,.389,.429,.57):0
 for(let k=0;k<3;k++){
  const q=k?rz(-.04):qentre(X,rot(empune(p.d,13).q,norma([.28,.103,1])))
  a.q[17+k]=slerp(q,a.q[17+k],u)
 }
 const e=empune(p.d,13)
 a.q[17]=mul(mul(e.q,mul(ry(-.20*Math.sin(Math.PI*u)),inv(e.q))),a.q[17])
}
