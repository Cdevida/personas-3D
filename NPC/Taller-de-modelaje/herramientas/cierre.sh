#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/npc-paso3
mkdir -p "$TMPDIR"
for grupo in ${2:-expresiones desenfunde};do
 arma=false
 if [ "$grupo" = desenfunde ];then arma=true;fi
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$PWD/Personajes/$1/laminas/$grupo.jpg" "const arma=$arma,nombre='$1'; $(cat herramientas/cierre.js)" 2406 1860
done
