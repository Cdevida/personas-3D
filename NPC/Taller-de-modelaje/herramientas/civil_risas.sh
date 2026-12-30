#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH TMPDIR=/tmp/npc-soalan PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=3
mkdir -p "$TMPDIR"
etapa=$1;shift
codigo=$(cat <<'FIN'
const {Vector3}=await import('three')
const pulsa=(s,t)=>[...document.querySelectorAll(s+' button')].find(o=>o.textContent.startsWith(t))?.click()
if(visor.actores()[0]?.f.nombre!==nombre)pulsa('#gente',nombre)
for(let i=0;i<200&&visor.actores()[0]?.f.nombre!==nombre;i++)await new Promise(r=>setTimeout(r,80))
const a=visor.actores()[0],w=caja_(3),datos=[]
if(a.f.nombre!==nombre||a.v!=='LOD0')throw Error('Falta '+nombre)
if(visor.estado().vida)pulsa('#caras','Con vida')
for(const n of ['Escudo','Casco','Gafas'])if(a.equipo?.piezas.get(n.toLowerCase())?.o.visible)pulsa('#s-equipo',n)
const cabeza=a.vivo.h.cabeza.o
a.raiz.updateMatrixWorld(true)
const base=cabeza.getWorldQuaternion(cabeza.quaternion.clone()).invert()
let esmalte
a.raiz.traverse(o=>{if(o.material?.name?.startsWith('esmalte'))esmalte=o})
if(!esmalte)throw Error('Sin esmalte')
for(const n of ['Reposo','Reír','reir']){
 let b
 if(n!=='reir'){pulsa('#s-gesto',n);b=a.mez.clipAction(a.clips.find(c=>c.name===(n==='Reír'?'reir':'reposo')))}
 else{pulsa('#s-gesto','Reposo');visor.avanza(.01);await visor.gesticula(visor.biblio().find(g=>g.n===n));b=a.biblio.accion}
 for(const x of [...a.mez._actions])if(x!==b)x.stop()
 b.stopFading().setEffectiveWeight(1);b.paused=true;let fotograma=0
 for(const t of (n==='Reposo'?[]:[.5,1,1.5])){
  for(;fotograma<Math.round(60*t);fotograma++){b.time=(fotograma+1)/60;a.espera=0;visor.avanza(1/60)}a.raiz.updateMatrixWorld(true)
  const p=new Vector3(),v=new Vector3(),at=esmalte.geometry.attributes.position
  let k=0
  for(let i=0;i<at.count;i+=5){v.fromBufferAttribute(at,i);esmalte.applyBoneTransform(i,v);p.add(esmalte.localToWorld(v));k++}
  p.divideScalar(k);p.y+=.039;p.z+=.014
  datos.push([n,t,esmalte.morphTargetInfluences.slice(7,13).map(x=>+x.toFixed(3))])
  for(const g of [0]){
   const cam=visor.camara()
   const giro=cabeza.getWorldQuaternion(cabeza.quaternion.clone()).multiply(base)
   cam.up.set(0,1,0).applyQuaternion(giro)
   cam.position.set(Math.sin(g),0,Math.cos(g)).applyQuaternion(giro).multiplyScalar(.216/2/Math.tan(cam.fov*Math.PI/360)).add(p)
   cam.lookAt(p);cam.updateMatrixWorld(true);visor.pinta()
   marco(w,(n==='Reír'?'Reír GLB':n)+' · '+t.toFixed(2)+' s')
  }
 }
}
document.body.append(w);return [nombre,visor.estado().luz,datos]
FIN
)
for n in "$@"; do
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "Personajes/$n/laminas/calle-risa-$etapa.jpg" "const nombre='$n';$codigo" 1808 1240
done
