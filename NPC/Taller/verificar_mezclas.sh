#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
bash ejecutar.sh blender -noaudio -b -t 5 --factory-startup --python-exit-code 1 -P retratos.py -- Mezclas 270 ../Personajes/*/*_LOD0.glb
bash ejecutar.sh python3 mezclas.py
