#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
bash ejecutar.sh blender -noaudio -b -t 5 --factory-startup --python-exit-code 1 -P retratos.py -- Distancia 210 ../Personajes/*/*_LOD[12].glb
bash ejecutar.sh python3 distancia.py
