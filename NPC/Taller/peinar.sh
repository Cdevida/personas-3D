#!/bin/bash
set -e
bash ejecutar.sh blender -noaudio -b -t 5 --factory-startup --python-exit-code 1 -P pelo/construye.py -- "$@"
