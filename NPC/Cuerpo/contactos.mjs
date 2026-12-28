import {azarDe,mas,menos,largo,norma,por,punto,lim,suave,qpor,qinv,qrota,qbase,qentre,qmezcla,qexp,qlog,GRADO} from './mates.mjs'
import {puntoEn,relativo,componer,parche,apoyo} from './malla.mjs'
import {AGARRES,X,Y,Z,giro} from './agarres.mjs'
import posturas from './posturas.mjs'
const mm=v=>por(v,.001)
const mezcla=(a,b,t)=>mas(a,menos(b,a),t)
const interpolar=(a,b,t)=>({p:mezcla(a.p,b.p,t),q:qmezcla(a.q,b.q,t)})
const inversa=a=>({q:qinv(a.q),p:qrota(qinv(a.q),por(a.p,-1))})
const centro=v=>por(v.reduce((a,b)=>mas(a,b),[0,0,0]),1/v.length)
function medir(c){
 const {d,b,w}=c
 const cab=w[b.Head],pecho=w[b.Spine2]
 const ojos=[],labios=[],oreja=[],camisa=parche(d.malla,pecho.p[1])
 for(const a of d.malla.partes){
  const cara=a.nombre.includes('_head'),forma=n=>a.formas.find(x=>x[0]===n)?.[1]
  const labio=forma('labio_bajo'),ojo=forma('mira_izq')
  for(const i of a.indices){
   const k=i*3,x=a.p[k],y=a.p[k+1],z=a.p[k+2]
   if(cara){
    const p=menos([x,y,z],cab.p)
    if(labio?.[k+1]<-.006&&Math.abs(p[0])<.009)labios.push(p)
    if(ojo&&Math.abs(ojo[k])>.0001)ojos.push(p)
    if(p[0]<-.071&&p[1]>.032&&p[1]<.095&&p[2]<.042)oreja.push(p)
   }
  }
 }
 const extremo=(v,k,signo)=>v.reduce((a,b)=>signo*(b[k]-a[k])>0?b:a)
 const labio=extremo(labios,2,1).slice(),pabellon=extremo(oreja,0,-1).slice()
 labio[0]=0
 const vista=centro(ojos)
 vista[0]=0
 return {labio,pabellon,vista,camisa,altura:pecho.p[1],origen:cab.p,cab:qinv(cab.q),pecho:qinv(pecho.q)}
}
export function prepararContactos(c){
 if(c.d.malla&&posturas[c.d.id])c.medidas=c.d.medidas??=medir(c)
}
function emisora(c){
 const m=c.medidas,r=c.w[c.b.Spine2]
 const base={p:r.p,q:qpor(r.q,m.pecho)}
 const [x,y]=mm(AGARRES.radio.pos)
 const plano=componer(base,{p:[x,y,.15],q:giro(X,c.d.sexo==="h"?-19:-26)})
 const z=apoyo(c.parche??m.camisa,c.w,plano)
 if(!Number.isFinite(z))throw Error('Falta el apoyo de la radio en '+c.d.id)
 return componer(plano,{p:[0,0,z+.0165],q:[0,0,0,1]})
}
// Un reloj propio evita alterar la secuencia de decisiones de los demás gestos.
function sorbo(c,estado,t){
 const azar=c.azarVaso??=azarDe(c.semilla*3571+193)
 if(!estado.cima||t>estado.cima+1.6){
   estado.cima=estado.cima?estado.cima+6.32+7.36*azar():2.52+.40*azar()
   estado.pausa=.31+.23*azar()
   estado.subida=.75+.31*azar()
   estado.reposo=.044*(azar()-.5)
   estado.inclinacion=AGARRES.beber.giro-5+6*azar()
   const r=azar()
   estado.vistazo=r<.36?-1:r<.66?1:0
 }
 // Enlazar las alturas de reposo sin desplazar el vaso de golpe entre sorbos.
 estado.altura??=estado.reposo
 estado.altura+=(estado.reposo-estado.altura)*(1-Math.exp(-4*c.dt))
 const avance=t-estado.cima
 estado.mirar=estado.vistazo*suave((avance+2.35)/.48)*suave((-avance-.62)/.79)
 return suave(1-(Math.abs(avance)-estado.pausa)/estado.subida)
}
function orientar(c,peso,n,trago){
 const i=c.b.Head,h=c.w[i],m=c.medidas
 const frente=qrota(h.q,c.cabF)
 let pitch=0,yaw=0
 if(n==='beber'){
   const v=c.sujeta.mirar
   pitch=trago*13-4+19*Math.min(0,v)
   yaw=v<0?10*v:19*v
 }
 if(n==='tomar_nota'||n==='escribir_en_el_movil'){pitch=-35;yaw=n==='tomar_nota'?6:-6}
 if(n==='hacer_una_foto'){
   // Nivelar con la vertical de la calle, independientemente del giro de hombros.
   const objetivo=giro(X,8+4*revision(c.sujeta.tiempo))
   c.pon(i,qmezcla(h.q,qpor(objetivo,qinv(m.cab)),peso))
   c.fk(i,i+1)
   c.giroCabeza=0
   return
 }
 if(n==='radio'){pitch=-27;yaw=24}
 if(n==='llamar_por_telefono'){
   const local=qrota(qinv(qpor(c.w[c.b.Spine2].q,m.pecho)),frente)
   yaw=lim(Math.atan2(local[0],local[2])/GRADO,-14,22)
   pitch=lim(Math.asin(lim(frente[1],-1,1))/GRADO,-14,15)
 }
 const linea=menos(c.w[c.b['L UpperArm']].p,c.w[c.b['R UpperArm']].p)
 const eje=giro(Y,-Math.atan2(linea[2],linea[0])/GRADO+yaw)
 const objetivo=qrota(qpor(eje,giro(X,-pitch)),Z)
 c.tuerce(i,qentre(frente,mezcla(frente,objetivo,peso)))
 c.fk(i,i+1)
 c.giroCabeza=Math.atan2(objetivo[0],objetivo[2])
}
// El disparo se produce a los 2,5 s. Se conserva el encuadre medio segundo.
function revision(t){
 const fase=t%5
 return suave((fase-3)/.57)*suave((4.88-fase)/.65)
}
function ubicar(c,n,t,trago){
 const a=AGARRES[n],m=c.medidas,h=c.w[c.b.Head]
 const cabeza={p:h.p,q:qpor(h.q,m.cab)},ojos=puntoEn(cabeza,m.vista)
 const base=c.w[c.b.Spine2],torso=qpor(base.q,m.pecho)
 const pos=mm(a.pos)
 const objetos={}
 if(n==='radio')objetos.radio=emisora(c)
 else if(n==='beber'){
  // La boca del vaso se acerca primero. El giro se hace alrededor del borde.
  const labio=puntoEn(cabeza,m.labio)
  const q=qpor(cabeza.q,giro(X,-c.sujeta.inclinacion*trago))
  const borde=mas(labio,qrota(cabeza.q,[0,-.001,.0025]))
  const destino={p:menos(borde,qrota(q,[0,.056,-.036])),q}
  objetos.vaso=interpolar({p:mas(h.p,qrota(torso,[-.10,-.29+c.sujeta.altura+.008*Math.sin(3*t),.30])),q:giro(Y,0)},destino,trago)
  objetos.labio=labio
 }else if(n==='llamar_por_telefono'){
  const q=qpor(giro(Y,-90),giro(Z,-a.giro))
  const altavoz=[0,-pos[1],-.006]
  const p=menos(mas(m.pabellon,[-.004,0,0]),qrota(q,altavoz))
  objetos.movil=componer(cabeza,{q,p})
  objetos.oreja=puntoEn(cabeza,m.pabellon)
 }else{
  const v=mas(pos,[.006*Math.sin(t*2),.004*Math.sin(3*t),0])
  if(n==='hacer_una_foto'){
    const fase=t%5,ajuste=suave((fase-.9)/.52)-suave((fase-1.66)/.46)
    v[0]=.009*ajuste-.004*Math.sin(2*Math.PI*fase/5)
    v[1]=-.094+.005*ajuste-.005*revision(t)
    v[2]-=.014*revision(t)
  }
  const p=mas(ojos,n==='hacer_una_foto'?v:qrota(torso,v)),q=qbase(menos(p,ojos),Y)
  objetos[a.objeto]={p,q}
  objetos.ojos=ojos
  if(n==='tomar_nota'){
   const fase=t%4.8, fila=Math.floor(fase/1.6),f=fase%1.6
   const x=.033-.064*suave(f/1.28)+.064*suave((f-1.28)/.32)
   const linea=fila+((fila+1)%3-fila)*suave((f-1.28)/.32)
   const punta=[x,.021-.016*linea+.002*Math.sin(t*27),-.0092-.008*suave((f-1.28)/.12)*suave((1.6-f)/.12)]
   const eje=qpor(giro(Y,6),giro(X,-111+3*Math.sin(t*7)))
   objetos.boli=componer({p,q},{p:mas(punta,qrota(eje,Y),.077),q:eje})
   objetos.escribe=f<=1.28
  }
 }
 return objetos
}
function limite(a,b,paso){
 const r=qlog(qpor(b,qinv(a))),d=largo(r)
 return d>paso?qpor(qexp(por(r,paso/d)),a):b
}
function asir(c,n,l,objeto,peso,t,anterior){
 const pose=posturas[c.d.id][n][l],meta=componer(objeto,pose)
 const s=l==='R'?-1:1,base=qpor(meta.q,c.manoRef[l].base)
 const i=c.b[l+' Hand']
 // Si la muñeca se acerca demasiado al hombro, abrir el ángulo con
 // la clavícula sobre su esfera de giro, sin estirar el antebrazo.
 if(n==='llamar_por_telefono'){
   const a=c.w[i-3].p,h=c.w[i-2].p,b=menos(h,a),v=menos(meta.p,a)
   const d=largo(b),u=largo(v),e=norma(v)
   const f=largo(c.d.huesos[i].t),g=largo(c.d.huesos[i-1].t)
   const limite=Math.sqrt(f*f+g*g+2*f*g*Math.cos(149*GRADO))
   if(largo(menos(meta.p,h))<limite){
     const x=lim((u*u+d*d-limite*limite)/(2*u),-d,d)
     const ajuste=mas(por(e,x),norma(mas(b,e,-punto(b,e))),Math.sqrt(Math.max(0,d*d-x*x)))
     c.tuerce(i-3,qentre(b,mezcla(b,ajuste,peso)))
     c.fk(i-3,i+1)
   }
 }
 const corto=lim((.269-largo(c.d.huesos[i].t))/.026,0,1)
 if(n==='hacer_una_foto'){
   const v=menos(c.w[i-2].p,c.w[i-3].p)
   const avance=.45+corto*.29
   c.tuerce(i-3,qmezcla([0,0,0,1],qentre(v,[s*Math.sqrt(1-avance*avance),.04,avance]),peso))
   c.fk(i-3,i+1)
 }
 c.brazo(l,meta.p,n==='hacer_una_foto'?[s*(l==='L'?.34+.18*corto:1.08+.35*corto),-1,.03]:n==='llamar_por_telefono'?[-.38,-1,-.12]:n==='radio'?[-1.2,-1,-.38]:[s*.52,-1,-.16],qrota(base,Z),qrota(base,Y),peso)
 // Repartir la pronación en el antebrazo conservando la posición exacta
 // de la muñeca. El eje de giro es la recta codo-muñeca.
 const mano=c.w[i].q
 const neutro=qpor(mano,qinv(c.d.huesos[i].q))
 const eje=c.d.huesos[i].t
 const alinear=qentre(qrota(neutro,eje),menos(c.w[i].p,c.w[i-1].p))
 c.pon(i-1,qmezcla(c.w[i-1].q,qpor(alinear,neutro),peso))
 c.fk(i-1,i)
 c.pon(i,mano)
 let toque=0
 if(l==='R'){
  if(n==='escribir_en_el_movil')toque=.5+.5*Math.sin(13*t+1.6*Math.sin(3.1*t))

  if(n==='radio')toque=suave((t-.6)/.25)
 }
 for(let k=0;k<15;k++){
  let q=pose.dedos[k]
  if(pose.apoyo&&k>=3&&k<6){
    const d=Math.abs(t%5-2.5)
    const levantado=qmezcla(pose.apoyo[k-3],pose.subida[k-3],suave((.49-d)/.31))
    q=qmezcla(levantado,q,suave((.18-d)/.13))
  }
  if(k===1&&toque){
    // Retirar la yema de la pantalla en la fase de subida.
    const eje=qrota(qinv(qpor(pose.q,pose.dedos[0])),n==='radio'?Z:Y)
    q=qpor(giro(eje,(n==='radio'?-2.5:2.1)*toque),q)
  }
  c.q[i+1+k]=qmezcla(c.q[i+1+k],q,peso)
 }
 if(anterior)for(let k=i-3;k<=i+15;k++)c.q[k]=limite(anterior[k],c.q[k],c.dt*780*GRADO)
 c.fk(i-3,i+16)
 const res=componer(c.w[i],inversa(pose))

 return res
}
export function contactos(c,anterior){
 if(!c.medidas)return
 const g=c.gesto,actual=g&&(g.visto||g.mano)&&AGARRES[g.nombre]?g.nombre:null
 let estado=c.sujeta
 if(actual&&!estado)estado=c.sujeta={nombre:actual,tiempo:0,fase:0}
 c.objetos={}
 if(estado){
  const n=estado.nombre,a=AGARRES[n],t=estado.tiempo+=c.dt
  const salir=actual!==n||(!g.bucle&&g.dura-g.ido<.92)
  estado.fase=lim(estado.fase+(salir?-1:1)*c.dt,0,.92)
  const paso=suave((estado.fase-.32)/.6),peso=suave(estado.fase/.34)
  const trago=n==='beber'?sorbo(c,estado,t):0
  orientar(c,paso,n,trago)
  const o=ubicar(c,n,t,trago)
  if(n==='beber'&&estado.mirar){
    const v=estado.mirar
    c.mira.q[0]+=paso*(.18*v-c.mira.q[0]*Math.abs(v))
    c.mira.q[1]+=paso*(.33*Math.min(v,0)-c.mira.q[1]*Math.abs(v))
  }
  if(o.ojos){
    const objetivo=o.boli?puntoEn(o.boli,[0,-.077,0]):o.movil.p
    const local=qrota(qinv(qpor(c.w[c.b.Head].q,c.medidas.cab)),menos(objetivo,o.ojos))
    const mira=[Math.atan2(local[0],local[2]),Math.atan2(local[1],Math.hypot(local[0],local[2]))]
    for(let i=0;i<2;i++)c.mira.q[i]+=paso*(lim(mira[i],-.4,.4)-c.mira.q[i])
  }
  o.nombre=n;o.estable=paso>=.99999;o.trago=trago>.999&&o.estable
  for(const l of 'LR')if(a[l]){
   const k=n==='tomar_nota'&&l==='R'?'boli':a.objeto
   const bolsillo={p:mas(c.pel,[l==='R'?-.201:.201,.006,.165]),q:giro(Y,0)}
   const objetivo=n==='radio'?o[k]:interpolar(bolsillo,o[k],paso)
   const real=asir(c,n,l,objetivo,peso,t,anterior)
   if(n!=='radio'&&(l==='R'||k==='libreta'))o[k]=real
  }
  o.pelo=n==='llamar_por_telefono'?paso:0
  if(estado.fase>.27||n==='radio')c.objetos=o
  if(estado.fase===0)c.sujeta=null
 }
 if(!c.objetos.radio&&c.d.id.startsWith('Policia'))c.objetos.radio=emisora(c)
}
