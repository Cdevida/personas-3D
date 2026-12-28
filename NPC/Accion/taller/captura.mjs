import {gesto,separar} from './posturas.mjs'
import {armada,indice} from './corta.mjs'
import {articular} from './articulado.mjs'
import {gestos} from './gestos.mjs'
import {fuente,pasos,fuentes} from './fuentes.mjs'
import {relativo,preparar,limita,arco,tramo,curva,resolver,suelo,entre,rx,ry,rz,X,Y,Z,I,mul,inv,rot,qbase,slerp,mas,menos,por,largo,norma,ejes,cruz,punto,suave,lim,giro,GRADO,puntoEn} from './motor.mjs'
import {vuelta} from '../../Cuerpo/mates.mjs'

const rumbo=q=>{const [x,,z]=rot(q,Z);return Math.atan2(x,z)}
// Fundido de velocidad en los bordes. No se trae ninguna pose de otro movimiento.
function fase(t,n,id){
 const borde=Math.min(.09,6/n)
 const u=t<.5?t:1-t
 const r=(u<borde?u*u/(2*borde):u-borde*.5)/(1-borde)
 const f=t<.5?r:1-r
 return f+(id.endsWith('Ramon')?-.037:id.endsWith('Carmen')?.042:0)*Math.sin(f*Math.PI)
}
export function originales(d,nombre){
 const toma=fuente(d,nombre),[id,a,b,n]=toma,pre=preparar(d,toma)
 const extra=pasos[nombre]?.[+d.m],otra=extra&&preparar(d,[...extra.slice(0,3),n,extra[3]])
 const pesado=d.id.endsWith('Ramon'),civil=d.id.endsWith('Carmen')
 const amplitud=pesado?.925:civil?1.052:1
 const poses=[]
 const rival=nombre=='forcejear'&&preparar(d,fuentes.forcejear[+!d.m])
 for(let i=0;i<=n;i++){
  const t=i/n,f=fase(t,n,d.id),p=pre(f*n),v=p.v
  Object.assign(p,{nombre,i,t,f,marco:a+(b-a)*f,pesado,civil})
  if(nombre=="levantar_las_manos"){const o=pre(n*Math.min(1,2.1*f));p.r=o.r;p.raiz=o.raiz;for(const l of ["R","L"])for(const k of ["rod","qp","pie"])p[l][k]=o[l][k]}
  if(nombre=="asomarse_y_cubrirse"&&t>.5){const o=pre(n*(1-f));p.r=o.r;p.raiz=o.raiz;for(const l of ["R","L"])for(const k of ["rod","qp","pie"])p[l][k]=o[l][k]}
  if(otra){
   const o=otra(n*f)
   p.r=o.r.slice();p.raiz=o.raiz
   if(/agacharse|golpe_en_el_cuerpo|cubrirse/.test(nombre))p.r[1]=v.Hips.p[1]
   for(const l of ['R','L'])for(const k of ['rod','qp','pie'])p[l][k]=o[l][k]
  }else p.r=p.r.slice()
  p.r=[p.r[0]*amplitud,p.r[1]-(pesado?.035:.014)*d.s,p.r[2]*amplitud]
  // Espina lumbar y dorsal de la toma, con corrección de la unión si hay dos fuentes.
  const base=otra?slerp(p.raiz,v.LowerBack.q,.35):v.LowerBack.q
  p.columna=[null,slerp(p.raiz,base,.31),v.Spine.q,v.Spine1.q]
  p.cuello=slerp(p.torso,v.Neck.q,.22)
  p.cabeza=mul(v.Head.q,rx(-.22))
  for(const [l,u,j] of [['R','Right',11],['L','Left',34]]){
   const h=p[l],k=h.k
   const vector=(x,y)=>norma(menos(v[u+x].p,v[u+y].p))
   const A=por(vector('ForeArm','Arm'),largo(d.huesos[j+1].t))
   const B=por(vector('Hand','ForeArm'),largo(d.huesos[j+2].t))
   h.brazo=mas(A,B)
   h.captura=true
   h.codo=norma(mas(menos(A,por(h.brazo,punto(A,h.brazo)/punto(h.brazo,h.brazo))),h.codo,.015))
   h.clav=norma(mas(h.clav,[0,-.309,.047]))
   h.pie=[h.pie[0]*amplitud,h.pie[1],h.pie[2]*amplitud]
   h.torsion=-k*1.07
  }
  if(/agacharse|golpe_en_el_cuerpo/.test(nombre)){
   p.cabeza=giro(rumbo(p.raiz)*.42,lim(-Math.asin(rot(p.cabeza,Z)[1]),-.23,.48),rot(p.cabeza,X)[1]*.28)
   p.cuello=slerp(p.torso,p.cabeza,.56)
  }
  if(rival){
   const q=rival(f*n).r,escala=d.m?1.046:.957
   p.oponente=[-.103-q[0]*escala,q[1]*escala,1.174-q[2]*escala]
  }
  poses.push(p)
 }
 return poses
}
export function copia(p){
 return {...p,r:p.r.slice(),R:{...p.R,pie:p.R.pie.slice()},L:{...p.L,pie:p.L.pie.slice()},objetos:[]}
}
// Ancla de carga. El talón puede describir un arco alrededor del metatarso.
function pisar(a,l){
 const s=a[0].s,serie=a.map(p=>p[l])
 const ventana=(i,j)=>serie[lim(i+j,0,serie.length-1)]
 const base=serie.map(h=>h.pie[1]).sort((a,b)=>a-b)[Math.floor(.047*serie.length)]
 const alturas=serie.map(h=>h.pie[1]-base)
 const v=serie.map((h,i)=>{
  const [x,,z]=menos(ventana(i,2).pie,ventana(i,-2).pie)
  return Math.hypot(x,z)*15
 })
 for(let i=0;i<serie.length;i++){
  const h=serie[i],altura=alturas[i]
  h.apoyo=v[i]<.38*s&&altura<.058*s
  h.pie[1]=.116*s+Math.max(0,altura-.019*s)
  h.despeje=h.apoyo?0:Math.min(.075,Math.max(0,altura*.49,v[i]*.026-.008))
  if(altura<.08*s)h.qp=slerp(ry(rumbo(h.qp)),h.qp,curva(altura,0,.08*s))
 }
 for(let i=0,j;i<serie.length;i=j){
  j=i+1
  if(!serie[i].apoyo)continue
  while(j<serie.length&&serie[j].apoyo&&largo(menos(serie[i].pie,serie[j].pie))<.14*s&&Math.abs(vuelta(rumbo(serie[i].qp)-rumbo(serie[j].qp)))<.46)j++
  const medio=serie[(i+j-1)>>1],p=medio.pie.slice(),q=medio.qp
  if(j-i<3)continue
  for(let k=i;k<j;k++){serie[k].pie=p.slice();serie[k].qp=q}
 }
}
export function empune(d,j){
 const [x,y,u,v]=d.agarres[j],eje=norma([u,v,j==13?1:-1])
 return {p:[x/1000,y/1000,0],q:ejes(cruz(eje,X),eje)}
}
export function manos(p){
 const w=resolver(p).w
 for(const [h,j] of [[p.R,13],[p.L,36]]){
  h.mano=w[j].p.slice()
  h.captura=false
 }
}
function puños(p){
 const {R,L,nombre,civil,pesado,t}=p
 for(const h of [R,L]){
  h.cierre=1
  h.torsion=-h.k*(1.12+.17*Math.sin(6*t+h.k))
  if(civil)h.codo=norma(mas(h.codo,[h.k*.23,.09,0]))
 }
 const eventos=fuente(p.d,nombre).slice(5)
 if(nombre=="esquivar_de_lado"&&p.m)for(const h of [R,L]){h.mano[1]+=.22*p.s;h.mano[2]+=.11*p.s;h.codo=entre(h.codo,[h.k*.6,-1,-.38],.58)}
 if(nombre=="gancho"&&p.m)R.cierre=.54+.25*tramo(t,.12,.26,.45,.65)
 for(const pico of eventos){
  const u=(p.marco-Math.abs(pico))/12,peso=tramo(u,-1,-.19,.25,1)
  if(!peso)continue
  const h=pico<0?L:R
  if(!nombre.startsWith('patada')){
   h.torsion+=(-h.k*.2-h.torsion)*peso
   if(nombre.startsWith('directo')){
    h.mano[1]+=peso*lim(1.54-h.mano[1],-.113,.134)
    h.mano[2]+=peso*(pesado?.014:.054)
    if(nombre=="directo_derecho"){
     const v=p.marco-Math.abs(pico)
     h.codo=norma(entre(h.codo,[h.k*.84,-.63,-.25],.89*tramo(v,-18,-7,7,18)))
     if(pesado)h.mano[1]-=.073*peso
     const frente=pesado?.704:p.civil?.681:p.m?.716:.782,desvio=p.m?(civil?1.18:2):.96
     h.mano[2]=entre(h.mano,[h.mano[0],h.mano[1],frente-(p.m?.062:.077)*Math.max(0,-v-desvio)-.015*Math.max(0,v+desvio)],tramo(v,-10,-4,4,12))[2]
     h.mano[0]+=((p.m?.023:-.113)-h.mano[0])*peso
    }
    h.clav=norma(mas(h.clav,[0,.094,.19],peso))
   }
  }
 }
}
export function bate(p){
 const {d,R,L,s,t,nombre}=p
 let centro=entre(R.mano,L.mano,.42)
 const f=(p.marco-fuente(d,nombre)[5])/2
 const paso=curva(f,-9,9)
 let Q=mul(ry((paso-.5)*4.46),rx(.21+1.316*tramo(f,-18,-2,3,21)))
 centro[1]+=(d.m?.086:.15)*s
 centro[2]+=(d.m?.012:.087)*s
 const local=v=>mas(p.r,v,s)
 if(nombre=='batazo_de_arriba'){
  const golpe=curva(f,-5,7)
  Q=rx(-.46+3.06*golpe)
  centro=entre(centro,local([-.102,.873-.641*golpe,.357+.171*Math.sin(golpe*Math.PI)]),.72)
 }else if(nombre=='parar_con_el_bate'){
  const u=tramo(t,.03,.296,.592,.869)
  centro=entre(centro,local([-.198,.329,.528]),u)
  Q=rz(-.49+.71*(1-u))
 }else if(nombre=='guardia_con_bate'){
  Q=giro(d.m?-.61:.24,d.m?.751:-.33,d.m?.43:.27)
  centro=entre(centro,local([-.26,.524,.271]),d.m?.79:.56)
 }else if(nombre=='sacar_el_bate'){
  centro=local(arco(t,[0,-.175,.668,-.126],[.4,-.175,.668,-.126],[.56,-.51,.795,.015],[.74,-.49,.72,.373],[1,-.24,.5,.386]))
  Q=mul(rz(arco(t,[0,3.57],[.4,3.57],[.57,1.9],[.76,.72],[1,.36])[0]),rx(-.17*curva(t,.49,.879)))
  R.mano=local(arco(t,[0,-.31,.055,.18],[.16,-.45,.42,.29],[.3,-.38,.705,.04],[.4,-.27,.68,-.12]))
  R.codo=[-1,.88,-.45]
 }
 p.presa={centro,Q}
 sujetar(p)
}
function sujetar(p){
 const {d,R,L,presa:{centro,Q}}=p
 const eje=rot(Q,Y)
 for(const [h,j,k] of [[R,13,0],[L,36,-.104]]){
  const e=empune(d,j)
  const sacar=p.nombre=='sacar_el_bate'
  const u=sacar?(h==R?curva(p.t,.17,.39):curva(p.t,.64,.965)):1
  const q=mul(mul(Q,ry(h==R?-.124:-.703)),inv(e.q))
  h.qm=u==1?q:slerp(resolver(p).w[j].q,q,u)
  h.mano=entre(h.mano,menos(mas(centro,eje,k),rot(q,e.p)),u)
  h.cierre=u;h.tipo='agarre'
  if(!p.repite)h.codo=norma(entre(h.codo,[h.k,-.36,-.42],.42))
  if(h==R&&!p.repite)p.objetos.push(u<1?{nombre:'bate',hueso:null,posicion:centro,giro:Q}:{nombre:'bate',hueso:13,posicion:e.p,giro:e.q})
 }
}
export function coreografia(d,nombre){
 const poses=originales(d,nombre)
 for(const l of ['R','L'])for(let paso=0;paso<3;paso++){
  const serie=poses.map(p=>p[l])
  for(let i=1;i<serie.length-1;i++){
   const h=serie[i],a=serie[i-1],b=serie[i+1]
   if(nombre.startsWith("patada"))h.qp=slerp(h.qp,slerp(a.qp,b.qp,.5),.74)
   for(const k of ['codo','rod'])h[k]=norma(entre(h[k],entre(a[k],b[k],.5),.52))
  }
 }
 for(const l of ['R','L'])pisar(poses,l)
 for(const p of poses){
  if(nombre=="sacar_el_bate"&&d.m)p.t=curva(p.t,0,.775)
  manos(p)
  if(/pistola|apuntar|disparar|recargar|asomarse/.test(nombre))armada(p)
  else if(/bate|batazo/.test(nombre))bate(p)
  else if(/levantar_las_manos|encararse|tambalearse/.test(nombre))gesto(p)
  else {
   if(/guardia|gancho|combinacion|directo|patada|codazo|rodillazo|esquivar_de_lado/.test(nombre))puños(p)
   gestos(p)
  }
 }
 const crudos=poses.map(suelo)
 if(nombre=="levantar_las_manos")crudos.forEach((a,i)=>separar(a,poses[i]))
 if(/pistola|apuntar|disparar|recargar|asomarse/.test(nombre))for(const [i,p] of poses.entries()){p.objetos=[];armada(p);crudos[i]=suelo(p);indice(p,crudos[i])}
 if(poses[0].presa&&nombre!="sacar_el_bate")ajusta(poses,crudos)
 // Reparto de la extensión final del codo en la toma 13_17 para evitar el latigazo lateral.
 if(nombre=="directo_derecho"&&!d.m){
  const i=d.id.endsWith("Ramon")?53:45
  crudos[i].q[11]=slerp(crudos[i].q[11],slerp(crudos[i-1].q[11],crudos[i+1].q[11],.57),.48)
  for(const j of [11,12])crudos[i-1].q[j]=slerp(crudos[i-1].q[j],crudos[i-2].q[j],.29)
 }
 const f=limita(d,crudos,true)
 for(const [i,a] of f.entries()){
  a.marco=poses[i].marco
  if(nombre!='ser_esposado'||!a.objetos.length)continue
  const w=a.w,o=a.objetos[0],u=curva(poses[i].t,.535,.731)
  const muñeca=j=>mas(w[j].p,norma(menos(w[j-1].p,w[j].p)),.022)
  const derecha=muñeca(13),izquierda=muñeca(36)
  const eje=norma(menos(izquierda,derecha))
  const normal=norma(menos(entre(w[12].p,w[35].p,.5),entre(derecha,izquierda,.5)))
  o.giro=slerp(o.giro,ejes(eje,cruz(normal,eje)),u)
  o.posicion=entre(mas(derecha,rot(o.giro,X),.078),entre(derecha,izquierda,.5),u)
  o.aros=[13,36].map(j=>{
   const peso=j==13?1:u
   const centro=relativo({p:o.posicion,q:o.giro},muñeca(j))
   const eje=rot(inv(o.giro),norma(menos(w[j-1].p,w[j].p)))
   return [...entre([j==13?-.078:.078,0,0],centro,peso),...norma(entre(Z,eje,peso))]
  })
 }
 if(poses[0].presa)return articular(d,nombre,f)
 return f
}

// Al limitar cada articulación por separado se soltaría la segunda mano.
// Distribuimos el giro del mango entre muestras vecinas y volvemos a resolver las dos cadenas.
function ajusta(poses,f){
 for(let paso=0;paso<38;paso++){
  const zona=new Set()
  for(let i=1;i<f.length;i++)for(const j of [11,12,13,34,35,36])
   if(Math.abs(mul(f[i].q[j],inv(f[i-1].q[j]))[3])<Math.cos(12.4*GRADO))
    for(let k=i-2;k<=i+1;k++)if(k>0&&k<f.length-1)zona.add(k)
  if(!zona.size)break
  for(const i of zona){
   const p=poses[i],a=poses[i-1],b=poses[i+1]
   p.repite=true
   for(const [l,j] of [["R",11],["L",34]]){
    const polo=k=>{const w=f[k].w,x=norma(menos(w[j+2].p,w[j].p)),y=rot(w[j].q,Y);return norma(mas(y,x,-punto(x,y)))}
    p[l].codo=norma(entre(polo(i),entre(polo(i-1),polo(i+1),.5),.8))
   }
   for(const l of ['R','L'])for(const k of ["clav"])p[l][k]=norma(entre(p[l][k],entre(a[l][k],b[l][k],.5),.64))
   p.presa.centro=entre(p.presa.centro,entre(a.presa.centro,b.presa.centro,.5),.54)
   p.presa.Q=slerp(p.presa.Q,slerp(a.presa.Q,b.presa.Q,.5),.47)
   sujetar(p)
   f[i]=suelo(p)
  }
 }
}
