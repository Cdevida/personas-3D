#!/bin/bash
set -eu
export TMPDIR=/tmp/npc-yeray PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR"
for modo in "$@"; do
 orden=(nice -n 10 blender -b -noaudio -t 3 --factory-startup --python-exit-code 1 -P herramientas/lote.py --)
 case "$modo" in
 antes|despues) bash herramientas/gpu.sh "${orden[@]}" herramientas/rostro_yeray.py "$modo" --persona Yeray;;
 mapa) "${orden[@]}" herramientas/mapa_yeray.py --persona Yeray;;
 LOD0|LOD1|LOD2|cine|cuerpo) "${orden[@]}" herramientas/nivel_yeray.py "$modo" --persona Yeray
 nice -n 10 python3 herramientas/color_yeray.py "$modo";;
 prepara) "${orden[@]}" herramientas/rostro_yeray.py prepara --persona Yeray;;
 esac
done
