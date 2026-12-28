#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
function retratar_lote() {
    bash ejecutar.sh blender -noaudio -b -t 5 --factory-startup --python-exit-code 1 -P retratos.py -- "$@"
}
retratar_lote Final 512 ../Personajes/*/*_LOD0.glb
retratar_lote Calle 512 ../Personajes/*/*_LOD0.glb
retratar_lote Original 512 Anteriores/*/*_LOD0.glb
bash ejecutar.sh python3 laminas.py Final Original ../Personajes/Retratos
