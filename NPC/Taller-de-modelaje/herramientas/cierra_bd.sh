#!/bin/bash
set -eu
n=$1
d=Personajes/$n/datos
mkdir -p "$d/originales"
if [[ $2 == originales ]];then cp Personajes/$n/modelo/GEO_*.glb "$d/originales/";fi
bash herramientas/refina_bd.sh "$n"
bash herramientas/sisa_bd.sh "$n" copia
bash herramientas/revisa_bd.sh "$n" color pelo cara uniforme gestos apoyo blender laminas
