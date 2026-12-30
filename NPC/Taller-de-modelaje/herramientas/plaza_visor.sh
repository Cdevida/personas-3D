#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH" TMPDIR=/tmp/npc-remate-mm OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
n=$1
shift
codigo=$(cat <<'FIN'
const boton=[...document.querySelectorAll('#gente button')].find(x=>x.textContent.startsWith(nombre))
if(visor.actores()[0]?.f.nombre!==nombre)boton.click()
for(let i=0;i<180&&visor.actores()[0]?.f.nombre!==nombre;i++)await new Promise(r=>setTimeout(r,80))
const a=visor.actores()[0],r=a.raiz,w=caja_(grupo==="retrato"?3:4)
if(a.f.nombre!==nombre||a.v!=='LOD0'||visor.estado().luz!=='Estudio')throw Error('Revisar selección')
const hueso=re=>{let b;r.traverse(o=>{if(o.isBone&&re.test(o.name))b=o});return b}
const cabeza=hueso(/Head$/),pecho=hueso(/Spine2$/),mano=hueso(/L[ _]Hand$/),pie=hueso(/R[ _]Foot$/)
const sitúa=o=>o.getWorldPosition(r.position.clone())
function toma(t,angulo,alto,ancla=a.pelvis,dy=-.055,inclinacion=.025,vertical=false){
 r.updateMatrixWorld(true)
 const p=sitúa(ancla)
 p.y+=dy
 const cam=visor.camara(),dist=alto/2/Math.tan(cam.fov*Math.PI/360)
 cam.position.set(Math.sin(angulo),inclinacion,Math.cos(angulo)).normalize().multiplyScalar(dist).add(p)
 cam.lookAt(p);cam.updateMatrixWorld(true);visor.pinta()
 if(!vertical){marco(w,t);return}
 const src=document.querySelector('#lienzo canvas'),c=document.createElement('canvas'),b=document.createElement('div')
 c.width=600;c.height=1100
 const ancho=src.height*c.width/c.height
 c.getContext('2d').drawImage(src,(src.width-ancho)/2,0,ancho,src.height,0,0,c.width,c.height)
 b.append(c,t);w.append(b)
}
const poses={}
if(grupo==='luces'){
 for(const luz of ['Estudio','Calle','Noche']){
  ;[...document.querySelectorAll('#luces button')].find(o=>o.textContent===luz).click()
  if(visor.estado().luz!==luz)throw Error(luz)
  toma(luz,0,.397,cabeza,.046)
  toma(luz,.89,.394,cabeza,.046)
  toma(luz,1.28,.306,mano,-.054)
  toma(luz,-0.42,.32,mano,-.06)
 }
}
function mide(clave){
 let o
 r.traverse(b=>{if(b.isSkinnedMesh&&b.material.name==='punto')o=b})
 o.skeleton.update()
 poses[clave]=[Array.from(o.skeleton.boneMatrices,x=>+x.toFixed(7)),Array.from(o.morphTargetInfluences||[])]
}
for(let j=0;j<20;j++)visor.avanza(1/60)
if(grupo==='sisa'){
 const brazo=hueso(/R[ _]UpperArm$/),codo=hueso(/R[ _]Forearm$/)
 for(const g of [0,1.15,3.14159])toma('Caída',g,.83,pecho,.003)
 toma('Collar',0,.405,cabeza,-.174)
 await visor.gesticula(visor.biblio().find(o=>o.n==='saludar'))
 const b=a.biblio.accion
 for(const x of [...a.mez._actions])if(x!==b)x.stop()
 b.stopFading().setEffectiveWeight(1)
 b.time=1.2;b.paused=true;a.espera=0;visor.avanza(1/60)
 r.updateMatrixWorld(true);mide('saludar1.2')
 for(const g of [.4,.7,1.1,-.8])toma('Saludar · 1,2 s · '+g,g,.474,brazo,-.019)
 const original=brazo.quaternion.clone()
 for(const grados of [90,150]){
   brazo.quaternion.copy(original);r.updateMatrixWorld(true)
   const d=sitúa(codo).sub(sitúa(brazo)).normalize()
   const ang=grados*Math.PI/180
   const dest=d.clone().setY(0).normalize().multiplyScalar(Math.sin(ang));dest.y=-Math.cos(ang)
   const padre=brazo.parent.getWorldQuaternion(original.clone()).invert()
   brazo.quaternion.premultiply(original.clone().setFromUnitVectors(d.applyQuaternion(padre),dest.applyQuaternion(padre)))
   r.updateMatrixWorld(true);mide('elevación'+grados)
   for(const g of [.7,-.85])toma('Elevación · '+grados+'°',g,.536,brazo,-.034)
 }
}
if(grupo==="retrato"){
 const m=nombre==="Miriam"
 for(const g of [0,.83,Math.PI]){
   toma("Cabeza",g,m?.386:.357,cabeza,m?.082:.022)
   const c=w.lastChild.firstChild,src=document.querySelector('#lienzo canvas')
   c.width=c.height=1100
   c.getContext('2d').drawImage(src,(src.width-src.height)/2,0,src.height,src.height,0,0,1100,1100)
 }
}
if(grupo==="remate"){
 for(const g of [0,.83,Math.PI])toma("Escala de calle",g,nombre==="Manuel"?1.23:1.26,cabeza,-.12)
 toma("Perfil",1.57,.382,cabeza,.07)
}
if(grupo==="lejos"){for(const giro of [0,.83,1.57,3.14159])toma("Escala de calle",giro,nombre==="Manuel"?1.23:1.26,cabeza,-.12)}
if(grupo==='cuerpo'){
 mide('reposo')
 for(const g of [0,1.57,3.1416,-1.57])toma(nombre,g,2.16,a.pelvis,-.068,0,true)
 const abrigo=r.getObjectByName("riñonera")
 if(abrigo)abrigo.visible=false
 for(const g of (abrigo?[0,.83,3.1416,-.83]:[.83,2.38,-2.38,-.83]))toma(abrigo?'Sin bolsa':'Tres cuartos',g,2.16,a.pelvis,-.068,0,true)
}
if(grupo==="detalle"){
 for(const g of [0,.83,1.57,3.1416])toma('Cabeza',g,.421,cabeza,.047)
 for(const g of [0,2.95])toma('Torso',g,.79,pecho,-.087)
 for(const g of [1.21,-.37])toma('Mano',g,.362,mano,-.043)
 for(const g of [-.78,1.49])toma('Calzado',g,.53,pie,0,.26)
 toma('Coronilla',.4,.39,cabeza,.084,2.4)
 ;[...document.querySelectorAll('#s-gesto button')].find(o=>o.textContent==='Reír').click()
 for(let j=0;j<85;j++)visor.avanza(1/60)
 toma('Risa',.1,.352,cabeza,.041)
}
if(grupo==='remate'||grupo==='gestos'||grupo==='pasos'||grupo==='melena'){
 const lista=grupo==='remate'?[['andar',.43],['correr',.15],['agacharse',4.97],['agacharse',2.2]]:grupo==='melena'?[['andar',.43],['correr',.15],['agacharse',4.97],['brazos_cruzados',3],['saludar',1.8],['encogerse_de_hombros',.46]]:grupo==='gestos'?[['saludar',1.8],['brazos_cruzados',3],['llamar_por_telefono',2.5],['beber',1.7],['encogerse_de_hombros',.46],['saludo_militar',1.23]]:[['andar',.43],['correr',.15],['agacharse',4.97],['sentarse',1.45],['correr',.52],['andar',.83]]
 for(const [n,t] of lista){
  const g=visor.biblio().find(o=>o.n===n)
  if(!g)throw Error(n)
  await visor.gesticula(g)
  const b=a.biblio.accion
  if(a.biblio.clip.name!==n)throw Error(n)
  for(const x of [...a.mez._actions])if(x!==b)x.stop()
  b.stopFading().setEffectiveWeight(1)
  b.time=t;b.paused=true;a.espera=0;visor.avanza(1/60)
  r.updateMatrixWorld(true);mide(n+t)
  if(grupo==="pasos"||n==="brazos_cruzados"){for(let j=0;j<=10;j++){b.time=b.getClip().duration*j/10;visor.avanza(1/60);r.updateMatrixWorld(true);mide(n+"-"+j)}b.time=t;visor.avanza(1/60);r.updateMatrixWorld(true)}
  if(grupo==='remate'){
   for(const g of (t===2.2?[2.4,Math.PI]:[.12,2.4]))toma(n+' · '+g,g,t===2.2?.91:1.99,a.pelvis,t===2.2?-.18:-.065)
   continue
  }
  if(grupo==='melena'){for(const g of [3.14159,1.27])toma(n+' · '+t+' s',g,.782,cabeza,-.12);continue}
  const cerca=n==='llamar_por_telefono'||n==='beber'
  for(const giro of [.17,grupo==='pasos'?1.5:-1.17])toma(n+' · '+t+' s',giro,cerca?.69:grupo==='pasos'?2.28:n==='saludar'?1.57:1.26,cerca?cabeza:grupo==='pasos'?a.pelvis:pecho,cerca?-.049:grupo==='pasos'?0:.07)
 }
}
if(grupo==="remate"){
 ;[...document.querySelectorAll('#s-gesto button')].find(o=>o.textContent==='Reír').click()
 for(let j=1;j<=110;j++){visor.avanza(1/60);if([50,72,85,110].includes(j)){mide("risa"+j);toma("Risa · "+j,.1,.36,cabeza,.043)}}
}
if(grupo==='apoyo'){
 await visor.gesticula(visor.biblio().find(o=>o.n==='agacharse'))
 const b=a.biblio.accion,datos=[]
 const suelas=[]
 r.traverse(o=>{if(o.isSkinnedMesh&&o.material.name.startsWith('suela'))suelas.push(o)})
 if(!suelas.length)throw Error('Falta suela')
 const v=r.position.clone()
 for(let i=1;i<=298;i++){
  visor.avanza(1/60)
  if(![15,45,75,105,135,165,195,225,255,275,287,298].includes(i))continue
  r.updateMatrixWorld(true)
  let y=Infinity
  for(const o of suelas){
   const p=o.geometry.attributes.position
   for(let j=0;j<p.count;j++){
    v.fromBufferAttribute(p,j);o.applyBoneTransform(j,v)
    y=Math.min(y,o.localToWorld(v).y)
   }
  }
  datos.push([b.time.toFixed(2),Math.round(1000*y)])
  toma('Agacharse · '+b.time.toFixed(2)+' s · '+Math.round(1000*y)+' mm',1.33,1.98,a.pelvis,-.15,0)
 }
 document.body.append(w)
 return [nombre,'tiempo y altura mínima de suela en mm',datos]
}
document.body.append(w)
return [a.f.nombre,visor.estado().luz,a.v,poses]
FIN
)
for grupo in "$@"; do
 ancho=2400; alto=1850
 if [[ $grupo == remate ]];then alto=2470;fi
 if [[ $grupo == retrato ]];then alto=1120;ancho=3300;fi
 if [[ $grupo == lejos ]]; then alto=620; fi
 if [[ $grupo == cuerpo ]]; then alto=2240; fi
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "Personajes/$n/laminas/calle-$grupo.jpg" "const nombre='$n',grupo='$grupo';$codigo" "$ancho" "$alto" > "Personajes/$n/datos/visor-$grupo.log"
 head -c 159 "Personajes/$n/datos/visor-$grupo.log"; echo
done
