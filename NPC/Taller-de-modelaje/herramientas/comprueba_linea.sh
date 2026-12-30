#!/bin/bash
set -euo pipefail
d=Registro/remate-fila
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$d/fila.jpg" "$(cat herramientas/comprueba_linea.js)" 2342 3250 |tee "$d/paso.txt"
sed 's@Registro/escudo/@Registro/remate-fila/@g' herramientas/ritmo_escudo.sh | bash
