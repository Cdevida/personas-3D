#!/bin/bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=${TMPDIR:-/tmp/npc-escudo31}
mkdir -p "$TMPDIR"
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs Registro/escudo/avance.jpg "
await visor.entraLinea()
const l=visor.linea(),c=document.querySelector('#lienzo canvas')
const ms=[]
for(let i=0;i<1320;i++){
 const t=await new Promise(ok=>requestAnimationFrame(ok))
 ms.push(t)
}
const intervalos=ms.slice(1).map((t,i)=>t-ms[i])
return {ancho:c.width,alto:c.height,media:1319000/(ms.at(-1)-ms[0]),trasArranque:1199000/(ms.at(-1)-ms[120]),saltos:intervalos.filter(x=>x>25).length,mayorMs:Math.max(...intervalos)}
" 1740 769 |tee Registro/escudo/ritmo.txt
