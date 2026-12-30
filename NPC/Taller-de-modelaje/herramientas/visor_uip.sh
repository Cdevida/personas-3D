#!/bin/bash
# Desde Taller-de-modelaje. Sin tocar el visor ni sustituir piezas por maquetas.
# bash herramientas/visor_uip.sh Asier [cuerpo|casco|fila|movimiento|todo]
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=$PWD/../Taller/py
export TMPDIR=/tmp/npc-uip3 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
persona=${1:?Indica Alvaro o Asier}
case "$persona" in Alvaro|Asier) ;; *) exit 2;; esac
destino="Personajes/$persona/laminas"
test -s "Personajes/$persona/modelo/UIP_${persona}_LOD0.glb"
mkdir -p "$TMPDIR" "$destino"
grupos=(cuerpo casco fila movimiento)
if [[ $persona == Asier ]]; then grupos+=(libre); fi
if [[ ${2:-todo} != todo ]]; then grupos=("$2"); fi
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
async function abre(){
 const paso=await gesto('subir_la_visera')
 paso(1.56)
 pulsa('#s-gesto','Reposo');visor.avanza(.03)
}
if(grupo==='cuerpo'){
 if(capitan)await abre()
 if(tabla)pulsa('#s-equipo','Escudo')
 visor.avanza(.02)
 for(const [i,t] of ['Frente','Perfil izquierdo','Espalda','Perfil derecho'].entries())toma(t,i*Math.PI/2,2.1,a.pelvis,-.055,0,true)
 toma('Chaleco',0,.86,pecho,-.074)
 toma('Espalda',Math.PI,.86,pecho,-.074)
 toma('Cinturón',-.54,.72,a.pelvis,.018)
 toma('Botas',.62,.54,pie,.06,.36)
}
if(grupo==='casco'){
 const paso=await gesto('bajar_la_visera')
 for(const [t,g] of [[.06,0],[.12,1.57],[.52,-.72],[.80,-1.23],[1.04,-.7],[1.32,0],[1.5,1.57],[1.5,Math.PI]]){
  paso(t);toma('Bajar la visera · '+t+' s',g,.52,cabeza,.075)
 }
 pulsa('#s-gesto','Reposo');pulsa('#s-equipo','Casco')
 visor.avanza(.04);for(let i=0;i<17;i++)visor.avanza(1/60)
 for(const g of [0,1.3,Math.PI])toma('Pelo libre',g,.385,cabeza,.087)
 if(a.clips.some(c=>c.name==='reir')){
  pulsa('#s-gesto','Reír')
  for(let i=0;i<55;i++)visor.avanza(1/60)
 }else (await gesto('reir'))(1)
 toma('Risa',.14,.322,cabeza,.078)
}
if(grupo==='fila'){
 if(capitan)await abre()
 const paso=await gesto('en_formacion')
 paso(.7)
 for(const g of [0,Math.PI])toma('Formación',g,2.42,a.pelvis,.044)
 if(tabla){
  datos.munecaAlPivoteMM=Math.round(1000*sitúa(tabla).distanceTo(sitúa(mano)))
  datos.pivote=sitúa(tabla).toArray()
  for(const g of [1.93,-1.82])toma('Asa y antebrazo',g,.44,tabla,0,.47)
 }else{
  toma('Mano derecha',-.95,.53,hueso(/R[ _]Hand$/),0)
  toma('Mando',.45,1.04,pecho,.026)
 }
 for(const [n,rotulo,vistas] of [
  ['avanzar_con_escudo','Avance',[[.15,.85],[.53,-1.38]]],
  ['aguantar_un_empujon','Empujón',[[.96,1.45],[1.34,-.81]]],
  ['golpear_el_escudo_con_la_porra','Golpe',[[.32,-.7],[.52,-1.41],[.53,-.42],[.79,.65]]]
 ]){
  const paso=await gesto(n)
  for(const [t,g] of vistas){
   paso(t)
   if(t===.52||t===.53&&rotulo==='Golpe')toma(rotulo+' · '+t+' s',g,1.12,pecho,.03)
   else toma(rotulo+' · '+t+' s',g,2.29)
  }
 }
}
if(grupo==='movimiento'||grupo==='libre'){
 if(grupo==='libre'&&tabla)pulsa('#s-equipo','Escudo')
 if(capitan)await abre()
 const orden=await gesto('senalar_y_ordenar')
 for(const [t,g] of [[.8,0],[1.15,-1.22]]){orden(t);toma('Orden · '+t+' s',g,2.38)}
 const radio=await gesto('sacar_la_radio')
 for(const [t,g] of [[1.1,.08],[1.33,-.83],[2.67,.33],[9.3,-.48]]){
  radio(t)
  const fija=r.getObjectByName('radio'),movil=a.biblio.cosas[0]
  toma('Emisora · '+t+' s',g,.64,fija?.visible?fija:movil,-.035)
 }
 const agacha=await gesto('agacharse')
 for(const [t,g] of [[1.6,1.47],[3.3,-.74],[4.4,2.56]]){agacha(t);toma('Agacharse · '+t+' s',g,2.14,a.pelvis,.056)}
 const corre=await gesto('correr')
 for(const [t,g] of [[.08,-1.5],[.29,.49],[.57,1.47]]){corre(t);toma('Carrera · '+t+' s',g,2.3)}
}
document.body.append(w)
return datos
JS
)
for grupo in "${grupos[@]}"; do
 case "$grupo" in
  cuerpo) alto=1750;;
  casco|fila|movimiento|libre) alto=1870;;
  *) echo "Grupo desconocido $grupo" >&2; exit 2;;
 esac
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$destino/visor-uip-$grupo.jpg" "const nombre='$persona',grupo='$grupo';$codigo" 2400 "$alto"
done
