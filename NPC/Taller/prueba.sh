#!/bin/bash
set -e
salida=$1
shift
archivos=()
for persona in "$@"; do
    archivos+=("Pruebas/$persona/${persona}_LOD0.glb")
done
bash ejecutar.sh python3 fabrica/empaqueta.py Salida Pruebas --prueba "$@"
bash ejecutar.sh blender -noaudio -b -t 5 --factory-startup --python-exit-code 1 -P retratos.py -- "$salida" 320 "${archivos[@]}"
