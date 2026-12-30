#!/bin/bash
# Ejecuta una orden con la tarjeta gráfica: bash herramientas/gpu.sh blender -b -P herramientas/muestra.py
unset VK_ICD_FILENAMES; exec "$@"
