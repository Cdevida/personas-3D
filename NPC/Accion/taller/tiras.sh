#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH"
export PYTHONPATH=$PWD/../Taller/py
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
nice -n 10 g++ -O3 -shared -fPIC taller/pintar.cpp -o /tmp/pintaraccion.so
mkdir -p Detalle
for parte in 'caer_|tirarse|levantar_las|encararse|empujon|tambalearse' 'bate|batazo' 'pistola|apuntar|disparar|recargar|asomarse'; do
  nice -n 10 node taller/fotos.mjs "$parte" >/tmp/accion-fotos
  nice -n 10 python3 taller/tiras.py </tmp/accion-fotos
  nice -n 10 env DETALLE=1 CUATRO=1 node taller/fotos.mjs "$parte" >/tmp/accion-fotos
  nice -n 10 env SALIDA=Detalle/ python3 taller/tiras.py </tmp/accion-fotos
done
