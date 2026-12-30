#!/bin/bash
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" TMPDIR=${TMPDIR:-/tmp/npc-uipab241}
d=Registro/fila-diez
mkdir -p "$d" "$TMPDIR"
sed -e 's/Almudena,Genaro,Asier,Alvaro/Almudena,Sebastian,Araceli,Genaro,Begona,Covadonga,Alvaro/' -e 's/slice(0,6)/slice(0,9)/' herramientas/comprueba_linea.js > "$TMPDIR/fila.js"
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$d/fila.jpg" "$(cat "$TMPDIR/fila.js")" 2342 3250 |tee "$d/paso.txt"
sed 's@Registro/escudo/@Registro/fila-diez/@g' herramientas/ritmo_escudo.sh | bash
