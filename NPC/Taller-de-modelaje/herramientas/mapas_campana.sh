#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
nice -n 10 python3 herramientas/boscoso.py --persona "$1"
nice -n 10 python3 herramientas/texturas.py --persona "$1"
