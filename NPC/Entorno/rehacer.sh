#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PATH=$HOME/.local/bin:$PATH TMPDIR=$PWD/Temporal PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p Temporal
export XDG_CACHE_HOME=$TMPDIR BLENDER_USER_CONFIG=$TMPDIR/config
nice -n 10 env PYTHONPATH=../Taller/py python3 texturas.py
LOTE_CALLE=1 nice -n 10 blender -b -t 4 -noaudio --factory-startup --python-exit-code 1 -P plaza.py
python3 comprobar.py
