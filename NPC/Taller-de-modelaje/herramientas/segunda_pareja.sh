#!/bin/bash
# Las recetas comunes reservan un temporal propio al ejecutar esta pareja.
set -eu
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=/tmp/npc-aminata-yeray
mkdir -p "$TMPDIR"
case "$1" in Aminata|Yeray) n=$1;; *) exit 2;; esac
shift
for guion in barrio azahar azahar_visor;do
 sed 's@/tmp/npc-yusou@/tmp/npc-aminata-yeray@g' herramientas/"$guion".sh > "$TMPDIR/$guion.sh"
done
for etapa in "$@"; do
 case "$etapa" in
 gris|mapas|prueba|final) bash "$TMPDIR/barrio.sh" "$n" "$etapa";;
 visor) bash "$TMPDIR/azahar_visor.sh" "$n" cuerpo detalle pasos gestos sisa luces;;
 pares) nice -n 10 python3 herramientas/pares_segunda.py --persona "$n";;
 verificar) bash "$TMPDIR/azahar.sh" "$n" control valida > "Personajes/$n/datos/comprobacion.txt";;
 *) bash "$TMPDIR/azahar.sh" "$n" "$etapa";;
 esac
done
