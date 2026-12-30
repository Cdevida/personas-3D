#!/bin/bash
set -eu
for n in "$@"; do
 for k in LOD0 LOD1 LOD2 cine; do
  nice -n 10 blender -b -noaudio -t 3 --factory-startup --python-exit-code 1 -P herramientas/lote.py -- herramientas/patron_cuello.py "$k" --persona "$n"
 done
done
