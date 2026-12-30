#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PATH=$HOME/.local/bin:$PATH PYTHONPATH=$PWD/../Taller/py OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=${TMPDIR:-/tmp/npc-pareja}
nice -n 10 python3 herramientas/retrato.py --persona "$1"
bash herramientas/taller.sh "$1" pelo final
nice -n 10 python3 herramientas/compara.py --persona "$1" final
