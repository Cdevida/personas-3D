#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" TMPDIR=/tmp/npc-geo3 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
persona=$1
destino=Personajes/$persona/laminas
codigo=$(cat <<'JS'
const pulsa=(selector,n)=>{
 const b=[...document.querySelectorAll(selector+' button')].find(x=>x.textContent.startsWith(n))
 if(!b)throw Error('Falta el botón '+n)
 b.click()
}
if(visor.actores()[0]?.f.nombre!==nombre) pulsa('#gente',nombre)
for(let i=0;i<300&&visor.actores()[0]?.f.nombre!==nombre;i++)await new Promise(r=>setTimeout(r,80))
const a=visor.actores()[0]
if(a?.f.nombre!==nombre||a.v!=='LOD0'||a.f.oficio!=='GEO')throw Error('Modelo incorrecto '+JSON.stringify(visor.estado()))
const r=a.raiz,w=caja_(4) 
const hueso=re=>{let b;r.traverse(o=>{if(o.isBone&&re.test(o.name))b=o});if(!b)throw Error(String(re));return b}
const cabeza=hueso(/Head$/),pecho=hueso(/Spine2$/),mano=hueso(/L[ _]Hand$/),pie=hueso(/R[ _]Foot$/)
const sitúa=o=>o.getWorldPosition(r.position.clone())
const datos={modelo:a.f.versiones.LOD0.url,luz:visor.estado().luz,piezas:[...a.equipo.piezas.keys()],gestos:[]}
async function gesto(n){
 const g=visor.biblio().find(o=>o.n===n)
 if(!g)throw Error('Falta en Biblioteca '+n)
 await visor.gesticula(g)
 if(a.biblio?.clip.name!==n)throw Error(n+' '+document.querySelector('#aviso').textContent)
 const b=a.biblio.accion
 for(const x of [...a.mez._actions])if(x!==b)x.stop()
 b.stopFading().setEffectiveWeight(1)
 datos.gestos.push(n)
 return t=>{b.time=t;b.paused=true;a.espera=0;visor.avanza(1/60)}
}
// Cámara al otro lado de la pieza sin girar el esqueleto ni la pista del tablero.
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

visor.avanza(.01)
const equipo=(n,v)=>{a.equipo.estado[n]=v;a.equipo.aplica();visor.avanza(.01)}
if(grupo==='apoyo'){
 const suelas=[]
 r.traverse(o=>{if(o.isSkinnedMesh&&o.material.name==='suela')suelas.push(o)})
 if(!suelas.length)throw Error('Falta la suela')
 const altura=()=>{
  r.updateMatrixWorld(true)
  let y=Infinity
  const alturas=[]
  const p=r.position.clone()
  for(const o of suelas){
   o.skeleton.update()
   for(let i=0;i<o.geometry.attributes.position.count;i++){
    o.getVertexPosition(i,p)
    y=Math.min(y,p.applyMatrix4(o.matrixWorld).y)
    alturas.push(p.y)
   }
  }
  alturas.sort((a,b)=>a-b)
  return [y,alturas[Math.floor(alturas.length*.05)]].map(v=>Math.round(1000*v))
 }
 datos.reposo=altura()
 await visor.gesticula(visor.biblio().find(o=>o.n==='agacharse'))
 const b=a.biblio.accion
 b.time=0
 for(let i=1;i<=240;i++){
  visor.avanza(1/60)
  if(i%20!==0)continue
  const mm=altura()
  datos.gestos.push([i,mm])
  toma('Agacharse · fotograma '+i+' · mínimo y percentil 5 en mm '+mm,i%40===0?1.39:-.62,2.1,a.pelvis,.04)
 }
}
if(grupo==='uniforme'){
 for(const [i,t] of ['Frente','Perfil izquierdo','Espalda','Perfil derecho'].entries())toma(t,i*Math.PI/2,nombre==='Mireya'?1.93:2.08,a.pelvis,-.067,0,true)
 toma('Portaplacas',0,.76,pecho,-.074)
 toma('Espalda',Math.PI,.76,pecho,-.074)
 toma('Puntera',-.56,.44,pie,.06,.36)
 toma('Perfil de la bota',-1.48,.46,pie,.066)
}
if(grupo==='sarga'){
 const codo=hueso(/L[ _]Forearm$/),rodilla=hueso(/L[ _]Calf$/)
 for(const [t,g] of [['Tapeta',1.45],['Axila',.58],['Codo',2.24],['Puño',1.1]])toma(t,g,.57,codo,t==='Puño'?-.16:.069)
 for(const [t,g] of [['Ingle',.37],['Bolsillo',1.42],['Cazoleta',0],['Corva',2.87]])toma(t,g,.66,rodilla,t==='Ingle'?.26:.09)
 for(const g of [.62,1.56,2.4,-.54])toma('Bajo',g,.58,pie,.153)
}
if(grupo==='cara'){
 for(const [t,g] of [['Equipo',0],['Micro',1.45],['Nuca',3.08],['Abertura',-.61]])toma(t,g,.406,cabeza,.047)
 equipo('casco',false)
 toma('Sin casco',.27,.41,cabeza,.047)
 equipo('gafas',false)
 toma('Pasamontañas',0,.337,cabeza,.048)
 equipo('pasamontañas',false)
 toma('Cara',0,.36,cabeza,.048)
 toma('Perfil',1.34,.38,cabeza,.048)
 toma('Cejas',0,.19,cabeza,.07)
 toma('Pelo',2.45,.38,cabeza,.058)
 pulsa('#s-gesto','Reír')
 for(let j=0;j<86;j++)visor.avanza(1/60)
 toma('Risa',0,.355,cabeza,.045)
 toma('Dientes',.28,.19,cabeza,-.012)
}
if(grupo==='gestos'){
 for(const [n,t,g] of [['andar',.32,.68],['correr',.29,-1.23],['agacharse',1.62,1.34],['apuntar',.82,-.89],['alto_con_la_mano',1.2,.37],['brazos_cruzados',2,.16]]){
  const paso=await gesto(n);paso(Math.min(t,a.biblio.clip.duration*.72))
  toma(n,g,n==='brazos_cruzados'?1.03:2.21,n==='brazos_cruzados'?pecho:a.pelvis,.005)
 }
 const radio=await gesto('sacar_la_radio')
 for(const t of [1.1,2.67]){radio(t);toma('Radio '+t,.54,.91,pecho,.074)}
 const habla=await gesto('hablar')
 for(const t of [.22,.56,1.18,1.5]){
  habla(t)
  let peso
  r.getObjectByName('pasamontañas').traverse(o=>{if(o.morphTargetDictionary)peso=o.morphTargetInfluences[o.morphTargetDictionary.abrir]})
  datos.gestos.push([t,peso])
  toma('Hablar '+t,1.01,.337,cabeza,.044)
 }
}
document.body.append(w)
return datos
JS
)
for grupo in ${2:-uniforme cara gestos sarga}; do
 alto=1860
 if [[ $grupo == uniforme ]];then alto=1750;elif [[ $grupo == gestos ]];then alto=1860;fi
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$destino/visor-geo-$grupo.jpg" "const nombre='$persona',grupo='$grupo';$codigo" 2400 "$alto"
done
