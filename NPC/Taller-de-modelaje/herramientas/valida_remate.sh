#!/bin/bash
set -euo pipefail
d=Registro/remate-fila
for n in Almudena Fabian Asier Maialen Genaro Alvaro;do
 nice -n 10 python3 herramientas/comprueba.py Personajes/"$n"/modelo/UIP_*.glb > "$d/$n-validacion.txt"
 nice -n 10 python3 herramientas/valida.py --persona "$n" >> "$d/$n-validacion.txt"
done
nice -n 10 python3 herramientas/revisa_remate.py
