set -eu
n=$1
bash herramientas/estudio_bd.sh "$n" color
bash herramientas/monta_bd.sh "$n" "tela mapas monta prepara LOD0 LOD1 LOD2 cine cuerpo"
