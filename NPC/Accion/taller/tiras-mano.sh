#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH"
export PYTHONPATH=$PWD/../Taller/py
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
seleccion='^(sacar_la_pistola|apuntar|disparar|recargar|guardar_la_pistola|asomarse_y_cubrirse)$'
nice -n 10 g++ -O3 -shared -fPIC taller/pintar.cpp -o /tmp/pintaraccion.so
datos=$(mktemp /tmp/mano-accion.XXXXXX)
trap 'rm -f "$datos"' EXIT
for modo in lados detalle tira; do
  unset LADOS CUATRO DETALLE
  export SALIDA=Detalle/
  case "$modo" in
    lados) export LADOS=1 CUATRO=1 ;;
    detalle) export DETALLE=1 CUATRO=1 ;;
    tira) export SALIDA=Tiras/ ;;
  esac
  nice -n 10 node taller/fotos.mjs "$seleccion" >"$datos"
  nice -n 10 python3 taller/tiras.py <"$datos"
done
