#!/bin/bash
set -eu
d=Registro/remate-fila
n=$1
if [[ ( $n == Almudena || $n == Fabian ) && ${3:-todo} == todo ]]; then
bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/lote.py -- herramientas/retrato_remate.py --persona "$n" "$2"
fi
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$d/$n-$2.jpg" "const nombre='$n',nivel='LOD0';$(sed -n '1,/^pulsa.*Estudio/p' herramientas/mira_remate.js)
if(visor.estado().vida)pulsa('#caras','Con vida')
a.mez.setTime(0);visor.avanza(.01)
function toma(g,alto){
 r.updateMatrixWorld(true)
 const p=cabeza.getWorldPosition(r.position.clone()),cam=visor.camara()
 cam.position.set(Math.sin(g),0,Math.cos(g)).multiplyScalar(alto/2/Math.tan(cam.fov*Math.PI/360)).add(p)
 cam.lookAt(p);cam.updateMatrixWorld(true);visor.pinta();marco(w,nombre+' · '+visor.estado().luz)
}
for(const g of [0,1.3,Math.PI,-2.36])toma(g,.47)
pulsa('#s-equipo','Casco')
for(const g of [0,.82,1.5,-1.25])toma(g,.38)
document.body.append(w);return [a.f.nombre,a.v,visor.estado().luz]" 2406 1240
