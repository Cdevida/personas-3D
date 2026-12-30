#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH=$PWD/../Taller/py OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/npc-soalan
mkdir -p "$TMPDIR"
n=$1
d=Personajes/$n/datos
shift
function ejecutar_civil(){
 nice -n 10 blender -b -noaudio -t 3 --factory-startup --python-exit-code 1 -P herramientas/lote.py -- "herramientas/$1.py" "$2" --persona "$n"
}
for modo in "$@"; do
 case "$modo" in
 patron) nice -n 10 g++ -O3 -std=c++17 herramientas/tela.cpp -o "$d/tela"
 ejecutar_civil civil_patron patron;;
 mapas) bash herramientas/prepara.sh "$n";;
 telas) nice -n 10 python3 herramientas/telas.py "$d/" --persona "$n"
 nice -n 10 python3 herramientas/texturas.py --persona "$n"
 nice -n 10 python3 herramientas/civil_fibra.py --persona "$n";;
 fotos) bash herramientas/gpu.sh nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/civil_foto.py -- --persona "$n"
 nice -n 10 python3 herramientas/civil_pares.py --persona "$n";;
 valida) nice -n 10 python3 herramientas/valida.py --persona "$n";;
 control) nice -n 10 python3 herramientas/comprueba.py Personajes/"$n"/modelo/*.glb;;
 *) ejecutar_civil civil_juego "$modo";;
 esac
done
