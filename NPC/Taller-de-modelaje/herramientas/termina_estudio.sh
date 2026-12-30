#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export TMPDIR=${TMPDIR:-/tmp/npc-estudio} PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3
mkdir -p "$TMPDIR"
datos="Personajes/$1/datos"
bash herramientas/taller.sh "$1" pelo final
nice -n 10 python3 herramientas/compara.py --persona "$1" final
nice -n 10 python3 herramientas/ajusta_estudio.py --persona "$1"
nice -n 10 python3 herramientas/proporcion.py --persona "$1"
bash herramientas/risa_estudio.sh "$1"
if grep -q "^militar=True" "Personajes/$1/ficha.py"; then bash herramientas/visor_estudio.sh "$1"; fi
mv "$datos/prueba.blend" "$datos/estudio.blend"
bash herramientas/revisa.sh "$1"
