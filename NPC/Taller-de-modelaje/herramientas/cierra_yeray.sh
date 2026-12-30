#!/bin/bash
set -euo pipefail
export TMPDIR=/tmp/npc-yeray PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
d=Personajes/Yeray/datos
r=Registro/cara-yeray
for etapa in "$@"; do
 case "$etapa" in
 instalar) nice -n 10 python3 herramientas/conserva_yeray.py instalar;;
 control)
 { nice -n 10 python3 herramientas/conserva_yeray.py
 nice -n 10 python3 herramientas/comprueba.py Personajes/Yeray/modelo/*.glb
 nice -n 10 python3 herramientas/valida.py --persona Yeray
 } | tee "$d/comprobacion.txt";;
 visor) bash herramientas/visor_yeray.sh despues
 nice -n 10 python3 herramientas/pares_yeray.py gris color
 nice -n 10 python3 herramientas/informe_yeray.py
 nice -n 10 python3 herramientas/mide_yeray.py despues > "$r/tono-cerca.txt";;
 blender) bash herramientas/gpu.sh nice -n 10 blender -b -noaudio -t 3 --factory-startup --python-exit-code 1 -P herramientas/blender_yeray.py;;
 esac
done
