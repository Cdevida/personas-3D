import {caida} from "./caidas.mjs"
import {arco,tramo,curva,resolver,entre,rx,ry,rz,X,Y,Z,I,mul,inv,rot,qbase,slerp,mas,menos,por,largo,norma,ejes,cruz,punto,suave,lim,giro,GRADO,puntoEn} from './motor.mjs'
const palma=ejes(Z,[0,-1,0])
function pared(p){
 const {t,s,m,nombre}=p,sube=nombre=='trepar_un_muro'
 const u=sube?t:1-t
 const alto=2-1.024*s
 const [y,z]=arco(u,[0,.86*s,-.6],[.103,.69*s,-.478],[.285,alto+.073,-.348],[.446,1.34,-.305],[.626,1.84,-.27],[.76,2.184,-.11],[.87,2.55,.18],[1,2+.862*s,.35])
 p.r=[.046*Math.sin(10*u),y+.06*tramo(u,.64,.711,.746,.813),z-.146*tramo(u,.36,.48,.59,.664)-.075*tramo(u,.621,.685,.721,.792)]
 const peso=tramo(u,.422,.68,.85,.987)
 p.torso=slerp(giro(.08,.15+.92*peso),p.torso,.055)
 p.raiz=giro(-.13*peso,.31*peso)
 p.cabeza=giro(.12,-.55+.99*peso)
 p.objetos.push({nombre:'muro',hueso:null,posicion:[0,0,.39],giro:I})
 for(const b of [p.L,p.R]){
  const k=b.k,c=tramo(u,.04,.259,.713,.922)
  b.mano=entre(mas(p.r,por([k*.253,.22,.014],s)),[k*.228,2+(m?.03:.038),-.023],c)
  b.mano[2]-=.223*tramo(u,.048,.161,.191,.265)
  b.mano[1]+=.083*tramo(u,.083,.194,.211,.259)
  b.clav=[k,.61-.82*peso,.17]
  b.codo=[k,-.16,-.28]
  b.qm=slerp(resolver(p).w[k<0?13:36].q,palma,c)
  b.cierre=.19*(1-c);b.tipo="palma"
  const v=lim(u+(k>0?.051:-.036)*peso,0,1)
  const [h,f]=arco(v,[0,.115*s,-.56+k*.097],[.125,.115*s,-.43+k*.072],[.31,.26+.085*k,-.316],[.56,.84+.24*k,-.213],[.686,1.52,-.411],[.764,2.216,-.313],[.85,2.118,.22+k*.09],[1,2.118,.36+.128*k])
  b.pie=[k*(.133+.24*peso),h+.093*tramo(v,.76,.799,.825,.866),f]
  b.apoyo=v<.125;b.rod=[k*(.32+.51*peso),1.53*peso,1-.72*peso]
  b.qp=giro(.24*k,.68*tramo(u,.18,.35,.65,.82))
 }
}
function saltoAlto(p){
 const {t,i,n,s}=p
 p.objetos.push({nombre:'plataforma',hueso:null,posicion:[0,0,-.585],giro:I})
 const u=(i-Math.round(.26*n))/60,h=.85*s
 const a=tramo(u,-.19,0,.49,.93),b=tramo(u,.27,.54,.56,.96)
 p.r=[0,h+.89+Math.min(0,u)*.26-4.9*Math.max(0,u)**2,lim(u,-.125,.461)*1.57]
 if(u<0)p.r[1]=h+.89-.16*tramo(u,-.35,-.17,-.135,0)
 if(u>.425)p.r[1]=h-.22*b
 p.raiz=giro(.06,.17+b*.43)
 p.torso=slerp(giro(0,.27+b*.72),p.torso,.09)
 p.cabeza=giro(0,.3+b*.22)
 for(const x of [p.R,p.L]){
  const k=x.k
  x.pie=entre([k*.168,.89+.116*s,-.158+k*.056],[k*.18,.116*s,.79+k*.09],curva(u,-.06,.412))
  x.pie[1]+=.185*tramo(u,-.082,.071,.169,.38)+.009*curva(u,.17,0)
  x.apoyo=u>.409;x.qp=ry(k*.16);x.rod=[k*.45,0,1]
  x.mano=mas(p.r,por([k*(.3+.38*a*(1-b)),.091+.433*a-.44*b,.14+b*.28],s))
  x.codo=[k*.66,-1,-.55]
 }
}
function sueloCapturado(p){
 const {nombre,t,s,v,r}=p
 const agacha=nombre=='avanzar_agachado',gatea=nombre=='arrastrarse'
 if(nombre=="levantarse_de_espaldas"&&!p.m){p.L.pie[0]+=.058*curva(t,.49,.43);p.L.pie[2]-=.034*curva(t,.49,.43)}
 if(agacha){r[1]-=.199*s;p.torso=mul(rx(.41),p.torso)}
 if(gatea){
  // Cada avance de un codo recoge la rodilla del lado opuesto.
  const fase=2*Math.PI*(r[2]/s/.562+(p.m?.55:0))
  p.ciclo=fase
  r[1]=.209*s+.017*Math.cos(2*fase)
  p.torso=giro(.237*Math.sin(fase),1.547,.084*Math.cos(fase))
  p.raiz=giro(-.247*Math.sin(fase),1.422)
  p.cabeza=giro(.18*Math.sin(fase),.786-.08*Math.cos(2*fase))
 }
 if(nombre=='saltar_corriendo'){
  const u=(p.i-(p.m?47:46))/60
  const a=tramo(u,-.368,-.244,.253,.367)
  r[1]+=(1.34*s-4.9*u*u-r[1])*a
 }
 for(const b of [p.R,p.L]){
  b.captura=true
  b.pie[1]=Math.max(.115*s,b.pie[1])
  b.apoyo=b.pie[1]<.138*s
  if(b.apoyo)b.qp=slerp(b.qp,I,.65)
  if(gatea){
   b.captura=false
   const onda=p.ciclo+(b.k==1?0:Math.PI),avance=.5+.5*Math.sin(onda)
   const vuelo=Math.max(0,Math.cos(onda)),flexion=1-avance
   b.mano=mas(r,por([b.k*(.202+.099*flexion),-r[1]/s+.047+.096*vuelo,.716+.224*avance],s))
   b.qm=palma;b.codo=[b.k*.56,-1,-.28];b.cierre=.094
   b.pie=mas(r,por([b.k*(.135+.173*flexion),-.101+.045*Math.max(0,-Math.cos(onda)),-.788+.459*flexion],s))
   b.rod=[b.k*.866,-.574,.71];b.qp=giro(-b.k*.823*flexion,1.411);b.apoyo=false
  }
  if(agacha){b.captura=false;b.mano=mas(r,por([b.k*.286,.23,.445+.108*Math.sin(11*t+b.k*1.57)],s));b.codo=[b.k*.55,-1,-.35]}
 }
}
export function desplaza(p){
 if(['trepar_un_muro','descolgarse'].includes(p.nombre))pared(p)
 else if(p.nombre=='saltar_desde_alto')saltoAlto(p)
 else if(/caer_|tirarse/.test(p.nombre))caida(p)
 else sueloCapturado(p)
}
// Fija en el espacio el tramo de carga de cada pisada antes de resolver la cadena.
export function fija(pasos){
 for(const l of ['R','L']){
  let i=0
  while(i<pasos.length){
   if(!pasos[i][l].apoyo){i++;continue}
   let j=i
   while(j+1<pasos.length&&pasos[j+1][l].apoyo&&largo(menos(pasos[j+1][l].pie,pasos[i][l].pie))<.153)j++
   if(j-i>=3){
    const b=pasos[(i+j)>>1][l]
    for(let k=i;k<=j;k++){
     const a=pasos[k][l]
     a.pie=b.pie.slice();a.qp=b.qp
    }
   }
   i=j+1
  }
 }
}
export function zancada(pasos){
 for(const l of ['R','L']){
  const serie=pasos.map(p=>p[l])
  for(const [i,b] of serie.entries()){
   const previo=serie[Math.max(0,i-1)],otro=serie[Math.min(i+1,serie.length-1)]
   const [x,,z]=menos(otro.pie,previo.pie)
   const rapidez=Math.hypot(x,z)*30
   if(rapidez>.27)b.apoyo=false
   if(!b.apoyo)b.despeje=.084*curva(rapidez,.06,2)
  }
 }
}
// En el suelo la punta puede cargar con el tobillo alto. Fija también esa fase.
export function apoyoBajo(pasos){
 for(const l of ['L','R']){
  let ancla=null
  for(const p of pasos){
   const b=p[l],pie=b.pie
   if(!ancla||largo(menos(ancla,pie))>.042)ancla=pie
   else b.pie=entre(ancla,pie,curva(largo(menos(ancla,pie)),.024,.042))
  }
 }
}
