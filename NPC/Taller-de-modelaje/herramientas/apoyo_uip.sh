#!/bin/bash
set -eu
export TMPDIR=/tmp/npc-uip4 PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py
mkdir -p "$TMPDIR"
n=$1
d=Personajes/$n/datos
codigo=$(cat <<'JS'
if(visor.actores()[0]?.f.nombre!==nombre)[...document.querySelectorAll('#gente button')].find(x=>x.textContent.startsWith(nombre)).click()
for(let i=0;i<300&&visor.actores()[0]?.f.nombre!==nombre;i++)await new Promise(r=>setTimeout(r,80))
const a=visor.actores()[0],w=caja_(1),o=a.raiz.getObjectByName('escudo')
visor.avanza(.01);visor.pinta();marco(w,'Apoyo');document.body.append(w)
o.updateWorldMatrix(true,false)
const rel=i=>o.worldToLocal(a.uip.huesos[i].getWorldPosition(o.position.clone())).toArray()
return {q:a.uip.huesos.slice(34,52).map(b=>b.quaternion.toArray()),p:o.position.toArray(),r:o.quaternion.toArray(),codo:rel(35),muneca:rel(36),mano:[37,40,43,46,49].map(rel)}
JS
)
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$d/apoyo.jpg" "const nombre='$n';$codigo" 600 620 >"$TMPDIR/apoyo"
grep '^{"q"' "$TMPDIR/apoyo" >"$d/apoyo.json"
