#!/bin/bash
set -eu
n=$1
d=Personajes/$n/datos
for fase in "${@:2}"; do
 case "$fase" in
 barba)
  nice -n 10 python3 herramientas/barba_bd.py > "$d/barba.txt";;
 mide)
  bash herramientas/monta_bd.sh "$n" mide > "$d/valida.txt" 2>&1
  nice -n 10 python3 -c "import sys; sys.path.insert(0,'herramientas'); from control_geo import comprueba,Path;comprueba(Path('Personajes/$n'),'$n')" > "$d/equipo.txt";;
 cruce)
  nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/lote.py -- herramientas/contacto_bd.py --persona "$n" > "$d/contacto.txt";;
 axilas)
  bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "Personajes/$n/laminas/axilas.jpg" "const nombre='$n', grupo='axilas'; $(cat herramientas/movimientos.js)" 1920 1002;;
 blender)
  bash herramientas/muestra.sh "$n" frente espalda lado tres posterior casco torso dorso mano rodillas > "$d/blender.txt" 2>&1;;
 laminas)
  nice -n 10 python3 herramientas/laminas_bd.py "$n"
  nice -n 10 python3 herramientas/color_bd.py "$n";;
 *) bash herramientas/visor_bd.sh "$n" "$fase" >> "$d/visor-geo.txt" 2>&1;;
 esac
done
