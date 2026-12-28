#!/bin/bash
# Baja lo que no es nuestro: el generador de caras, los cuerpos base y las capturas de movimiento.
# Desde la carpeta NPC: bash descarga.sh
set -eo pipefail
cd "$(dirname "$0")"
bajar() { [ -s "$2" ] || curl -sSfL --retry 3 -o "$2" "$1"; }
export -f bajar
mkdir -p Taller/fabrica/base Taller/capturas Taller/capturas-accion Taller/fabrica/movimientos

echo "Generador de caras (GPL-2.0)"
if [ ! -d Taller/generador ]; then
  git clone https://github.com/NicoRuedaA/npc-generator Taller/generador
  git -C Taller/generador checkout -q 9d8b5383629d66a76beebbb07fc26655284601dc
  git -C Taller/generador apply ../../generador.patch
fi

echo "Cuerpos base (Microsoft Rocketbox, MIT, versión de Open City)"
C=https://media.githubusercontent.com/media/NicoRuedaA/open-city/78486387fd691945c2a4ef7f78a0ecca60cdef82/assets/rocketbox
bajar $C/Female_Adult_03/lod2.glb Taller/fabrica/base/mujer.glb
bajar $C/Male_Adult_04/lod2.glb Taller/fabrica/base/hombre.glb

echo "Movimientos cotidianos (Microsoft Rocketbox, MIT)"
R=https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/0943055db6ec570bcef9f2c8b41c9e5467c808f9/Assets/Animations/all_animations_max_motextr_
while read -r nombre tipo original; do
  for s in f m; do
    d=static; [ "$tipo" = xy ] && d=xy
    echo "$R$d/${s}_$original.max.fbx Taller/capturas/${s}__$nombre.fbx"
  done
done < Taller/capturas/lista.txt | xargs -P 6 -L 1 bash -c 'bajar "$0" "$1"'

echo "Movimientos de acción (Carnegie Mellon, uso libre)"
while read -r ruta; do
  echo "https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/$ruta Taller/capturas-accion/$(basename "$ruta")"
done < Taller/capturas-accion/direcciones.txt | xargs -P 6 -L 1 bash -c 'bajar "$0" "$1"'
echo Listo
