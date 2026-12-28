import {mirada} from './corta.mjs'
import {arco,tramo,curva,resolver,entre,rx,ry,rz,X,Y,Z,I,mul,inv,rot,slerp,mas,menos,por,largo,norma,ejes,lim,giro,GRADO,puntoEn} from './motor.mjs'
export function gesto(p){
 const {nombre,t,m,d,s,r,R,L,civil}=p
 if(nombre=="tambalearse"){
  p.r[1]+=(d.id.endsWith("Mateo")?0:.048)*tramo(t,0,.15,.303,.429)
  const u=tramo(t,.244,.347,.403,.708),alza=tramo(t,.225,.408,.553,.887)
  p.r[2]-=.178*tramo(t,.254,.413,.63,1.3)
  p.torso=p.columna[3]=giro(.137*Math.sin(10*t),.023-.242*u,.162*u*(m?1:-1))
  p.columna[2]=slerp(I,p.torso,.546);p.cuello=p.torso;mirada(p,giro(.169*Math.sin(t*7),-.346*u))
  for(const h of [R,L]){h.clav=[h.k,-.13,.098];h.mano=mas(r,por([h.k*(.321+.249*alza),.093+.379*alza,.176-.268*u],s));h.codo=[h.k,-1,-.38];h.cierre=.235}
  return
 }
 const alto=nombre=='levantar_las_manos',u=curva(t,m?.038:.065,m?.274:.319)
 const respira=Math.sin(11*t),golpe=tramo(t,.495,.607,.642,.827)
 const yaw=(m?.159:-.134)*(1-u)+.043*respira
 const ang=alto?.027+.018*respira:-.106+.243*golpe
 p.torso=giro(yaw,ang)
 p.columna[2]=giro(yaw*.83,ang*.76)
 p.columna[3]=p.torso
 p.cuello=giro(yaw,ang)
 p.cabeza=I
 const reojo=(m?-1:1)*.52*tramo(t,.392,.55,.69,.943)
 mirada(p,alto?giro(reojo,.034+.061*respira):giro(-yaw,-.266+.406*golpe))
 for(const h of [R,L]){
  const k=h.k,g=curva(t,k<0?.038:.08,k<0?.28:.305)
  h.clav=[k,alto?-.17+.16*g+.044*respira:-.196,alto?.06:-.235]
 }
 const w=resolver(p).w
 for(const h of [R,L]){
  const k=h.k,j=k<0?11:34
  const g=curva(t,(k<0?.025:.063)+(m?0:.03),(k<0?.27:.298)+(m?0:.03))
  const inicio=mas(r,por([k*.288,.1,.231],s))
  const suelto=ejes([k*.28,-1,.49],[0,.12,1])
  if(alto){
   const meta=mas(w[j].p,por([k*(.26+.016*respira),.234+.009*respira,.165],s))
   h.mano=entre(inicio,meta,g)
   h.mano[2]+=.159*Math.sin(g*Math.PI)
   h.codo=entre([k*.541,-1,-.48],[k*.926,-.73,-.193],g)
   h.qm=slerp(suelto,ejes([k*.16,1,.065],Z),g)
   h.cierre=.264*(1-g);h.tipo='palma'
  }else{
   const abre=tramo(t,0,.378,.791,1.128)
   h.mano=mas(r,por([k*(.273+.339*abre),.043+.112*abre+.059*golpe,.103+.077*abre+.098*k*Math.sin(10*t)],s))
   h.codo=[k*.67,-.56,-.88]
   h.qm=slerp(suelto,ejes([k*.931,-.376,.17],Z),abre)
   h.cierre=m?.782-.49*abre:.91-.83*abre
  }
 }
}
export function separar(a,p){
 const g=curva(p.t,.114,.312)
 for(const j of [13,36])for(let f=0;f<4;f++){
  const i=j+4+f*3
  a.q[i]=mul(ry((j==13?1:-1)*g*[-.124,0,.132,.308][f]),a.q[i])
 }
}
