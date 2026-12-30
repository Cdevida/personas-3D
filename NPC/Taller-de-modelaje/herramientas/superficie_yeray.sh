#!/bin/bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" TMPDIR=/tmp/npc-yeray-remate PYTHONPATH="$PWD/herramientas:$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR"
r=Registro/remate-yeray
for modo in "$@"; do
 case "$modo" in
 LOD0|LOD1|LOD2|cine|cuerpo) nice -n 10 python3 herramientas/remate_yeray.py "$modo";;
 instala) nice -n 10 python3 herramientas/control_superficie_yeray.py instala;;
 control) { nice -n 10 python3 herramientas/control_superficie_yeray.py
 nice -n 10 python3 herramientas/comprueba.py Personajes/Yeray/modelo/*.glb
 nice -n 10 python3 herramientas/valida.py --persona Yeray
 } | tee "$r/control.txt"
 cp "$r/control.txt" Personajes/Yeray/datos/comprobacion.txt;;
 visor) bash herramientas/mira_superficie_yeray.sh despues
 bash herramientas/estudio_superficie_yeray.sh Yeray detalle cuerpo
 nice -n 10 python3 herramientas/tono_superficie_yeray.py;;
 blender) bash herramientas/gpu.sh nice -n 10 blender -b -noaudio -t 3 --factory-startup --python-exit-code 1 -P herramientas/blender_superficie_yeray.py;;
 pares) nice -n 10 python3 herramientas/pares_superficie_yeray.py;;
 esac
done
