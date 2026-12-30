#!/bin/bash
# bash herramientas/revision_uip.sh Asier antes|despues [uniforme|paso|agarre]
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=$PWD/../Taller/py
export TMPDIR=/tmp/npc-uip4 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
persona=${1:?Indica Alvaro o Asier}
case "$persona" in Alvaro|Asier) ;; *) exit 2;; esac
case "${2:?Indica antes o despues}" in
 antes) destino="Personajes/$persona/datos/antes-uip";;
 despues) destino="Personajes/$persona/laminas";;
 *) exit 2;;
esac
test -s "Personajes/$persona/modelo/UIP_${persona}_LOD0.glb"
mkdir -p "$TMPDIR" "$destino"
grupos=(uniforme paso)
if [[ $persona == Asier ]]; then grupos+=(agarre); fi
if [[ ${3:-todo} != todo ]]; then grupos=("$3"); fi
codigo=$(cat <<'JS'
const pulsa=(selector,n)=>{
 const b=[...document.querySelectorAll(selector+' button')].find(x=>x.textContent.startsWith(n))
 if(!b)throw Error('Falta el botón '+n)
 b.click()
}
if(visor.actores()[0]?.f.nombre!==nombre) pulsa('#gente',nombre)
for(let i=0;i<300&&visor.actores()[0]?.f.nombre!==nombre;i++)await new Promise(r=>setTimeout(r,80))
const a=visor.actores()[0]
if(a?.f.nombre!==nombre||a.v!=='LOD0'||a.f.oficio!=='UIP')throw Error('Modelo incorrecto '+JSON.stringify(visor.estado()))
const r=a.raiz,w=caja_(4),tabla=r.getObjectByName('escudo'),capitan=nombre==='Alvaro'
if(!capitan&&!tabla)throw Error('Falta el escudo')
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
datos.apertura=a.equipo.estado.apertura
if(grupo==='uniforme'){
 for(const [i,t] of ['Frente','Perfil izquierdo','Espalda','Perfil derecho'].entries())toma(t,i*Math.PI/2,capitan?2.13:2.39,a.pelvis,capitan?-.055:.014,0,true)
 toma('Visera inicial',0,.49,cabeza,.075)
 toma('Casco y cubrenuca',-1.6,.50,cabeza,.075)
 if(tabla)pulsa('#s-equipo','Escudo')
 visor.avanza(.01)
 toma('Chaleco',0,.81,pecho,-.074)
 toma('Cinturón, muslera y rodilla',-.56,.92,a.pelvis,-.214)
}
if(grupo==='paso'){
 if(tabla)pulsa('#s-equipo','Escudo')
 visor.avanza(.01)
 for(const [t,g,i] of [['Bota · frente',0,.31],['Puntera',-.6,.94],['Perfil',-1.49,.12],['Suela',-.65,-1.7]])toma(t,g,.495,pie,.03,i)
 const paso=await gesto('andar')
 for(const [t,g] of [[.12,0],[.36,1.51],[.53,-1.41],[.7,2.8]]){
  paso(t)
  if(t===.36||t===.7)toma('Andar · apoyo '+t+' s',g,.65,pie,.05,.11)
  else toma('Andar · '+t+' s',g,2.17)
 }
 const agacha=await gesto('agacharse')
 for(const [t,g] of [[.84,.17],[1.6,1.48],[3.3,-.74],[4.4,2.56]]){
  agacha(t);toma('Agacharse · '+t+' s',g,2.16,a.pelvis,.056)
 }
}
if(grupo==='agarre'){
 if(!tabla)throw Error('Esta vista requiere escudo')
 datos.contactos=[]
 function miraAsa(etiqueta){
  r.updateMatrixWorld(true)
  datos.contactos.push([etiqueta, Math.round(1000*sitúa(tabla).distanceTo(sitúa(mano))),sitúa(tabla).toArray()])
  toma(etiqueta+' · entero',.44,2.48,a.pelvis,.025)
  toma(etiqueta+' · detrás',2.52,.62,tabla,0,.29)
  toma(etiqueta+' · perfil',1.57,.54,tabla,0,.1)
  toma(etiqueta+' · interior',-1.65,.53,tabla,0,.66)
 }
 miraAsa('Reposo')
 const paso=await gesto('en_formacion')
 paso(.7);miraAsa('En formación')
 const agacha=await gesto('agacharse')
 agacha(3.3);miraAsa('Agacharse')
 datos.tramos=[]
 datos.secciones=[]
 // Extremos reales de la manga y la protección dentro de los 34 mm de cincha.
 function seccion(n,i){
  const limites=[1e6,-1e6,1e6,-1e6],p=r.position.clone()
  let cuenta=0
  r.traverse(o=>{
   if(!o.isSkinnedMesh)return
   const j=o.skeleton.bones.indexOf(a.uip.huesos[35])
   if(j===-1)return
   const at=o.geometry.attributes
   for(let k=0;k<at.position.count;k++){
    if(at.skinIndex.getX(k)!==j)continue
    p.fromBufferAttribute(at.position,k)
    o.applyBoneTransform(k,p)
    tabla.worldToLocal(o.localToWorld(p)).multiplyScalar(1000)
    if(p.z < -132 || p.z > -98)continue
    cuenta++
    limites[0]=Math.min(limites[0],p.x);limites[1]=Math.max(limites[1],p.x)
    limites[2]=Math.min(limites[2],p.y);limites[3]=Math.max(limites[3],p.y)
   }
  })
  datos.secciones.push([n,i,cuenta,limites.map(x=>Math.round(x*10)/10)])
 }
 for(const n of ['andar','agacharse','en_formacion']){
  const mueve=await gesto(n), N=Math.ceil(a.biblio.clip.duration*60)
  const rangos=Array.from({length:3},()=>[1e6,-1e6])
  for(let i=0;i<N;i++){
   mueve(i/60);r.updateMatrixWorld(true)
   if(i===1||i===Math.floor(N/2)||i===198)seccion(n,i)
   const local=j=>tabla.worldToLocal(sitúa(a.uip.huesos[j])), c=local(35),m=local(36)
   const t=(-.115-m.z)/(c.z-m.z)
   if(!(t>=0&&t<=1)) throw Error('Antebrazo fuera del plano de la abrazadera en '+n+' '+i)
   const centro=m.clone().lerp(c,t)
   const presa=mano.localToWorld(mano.position.clone().fromArray(a.uip.d.asa.c))
   const error=tabla.worldToLocal(presa).length()
   ;[centro.x,centro.y,error].forEach((valor,k)=>{
    rangos[k][0]=Math.min(rangos[k][0],valor*1000)
    rangos[k][1]=Math.max(rangos[k][1],valor*1000)
   })
  }
  datos.tramos.push([n,N,rangos])
 }
}
document.body.append(w)
return datos
JS
)
for grupo in "${grupos[@]}"; do
 case "$grupo" in
  uniforme) alto=1750;;
  paso|agarre) alto=1870;;
  *) exit 2;;
 esac
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$destino/uip-$grupo.jpg" "const nombre='$persona',grupo='$grupo';$codigo" 2400 "$alto"
done
