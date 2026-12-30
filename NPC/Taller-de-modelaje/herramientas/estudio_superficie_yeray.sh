#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH" TMPDIR=/tmp/npc-yeray-remate OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
n=$1
shift
codigo=$(cat <<'FIN'
const boton=[...document.querySelectorAll('#gente button')].find(x=>x.textContent.startsWith(nombre))
if(visor.actores()[0]?.f.nombre!==nombre)boton.click()
for(let i=0;i<180&&visor.actores()[0]?.f.nombre!==nombre;i++)await new Promise(r=>setTimeout(r,80))
const a=visor.actores()[0],r=a.raiz,w=caja_(4)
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
if(grupo==='habla'){
 const g=visor.biblio().find(o=>o.n==='hablar_relajado')
 await visor.gesticula(g)
 const b=a.biblio.accion
 for(const x of [...a.mez._actions])if(x!==b)x.stop()
 b.stopFading().setEffectiveWeight(1)
 for(const t of [.22,.61,1.04,1.31,1.72,2.1]){
  b.time=t;b.paused=true;a.espera=0;visor.avanza(1/60)
  for(const giro of [0,.82])toma(g.n+' · '+t+' s',giro,.449,cabeza,.028)
 }
}
if(grupo==='cuerpo'){
 mide('reposo')
 for(const g of [0,1.57,3.1416,-1.57])toma(nombre,g,2.16,a.pelvis,-.068,0,true)
 const abrigo=r.getObjectByName("riñonera")
 if(abrigo)abrigo.visible=false
 for(const g of (abrigo?[0,.83,3.1416,-.83]:[.83,2.38,-2.38,-.83]))toma(abrigo?'Sin bolsa':'Tres cuartos',g,2.16,a.pelvis,-.068,0,true)
}
if(grupo==='detalle'){
 for(const g of [0,.83,1.57,3.1416])toma('Cabeza',g,.421,cabeza,.047)
 for(const g of [0,2.95])toma('Torso',g,.79,pecho,-.087)
 for(const g of [1.21,-.37])toma('Mano',g,.362,mano,-.043)
 for(const g of [-.78,1.49])toma('Calzado',g,.53,pie,0,.26)
 toma('Coronilla',.4,.39,cabeza,.084,2.4)
 ;[...document.querySelectorAll('#s-gesto button')].find(o=>o.textContent==='Reír').click()
 for(let j=0;j<85;j++)visor.avanza(1/60)
 toma('Risa',.1,.352,cabeza,.041)
}
document.body.append(w)
return [a.f.nombre,visor.estado().luz,a.v,poses]
FIN
)
for grupo in "$@"; do
 alto=1850
 if [[ $grupo == cuerpo ]]; then alto=2240; fi
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "Registro/remate-yeray/calle-$grupo.jpg" "const nombre='$n',grupo='$grupo';$codigo" 2400 "$alto" > "Registro/remate-yeray/visor-$grupo.log"
 head -c 159 "Registro/remate-yeray/visor-$grupo.log"; echo
done
