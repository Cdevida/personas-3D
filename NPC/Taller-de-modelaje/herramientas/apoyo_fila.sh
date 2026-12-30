#!/bin/bash
# Comprobar la postura real al terminar la transición a reposo y las suelas durante la pista completa.
set -euo pipefail
export TMPDIR=${TMPDIR:-/tmp/npc-uipaf}
n=$1
sed -e 's@TMPDIR=/tmp/npc-yusou@TMPDIR="$TMPDIR"@' \
    -e "s/b.material.name==='punto'/b.material.name==='suela'/" \
    -e 's@calle-@control-@g' -e 's/visor-\$grupo.log/control-\$grupo.log/g' \
    -e "/^const poses={}/a if(grupo==='descanso'){for(let i=0;i<100;i++)visor.avanza(1/60);for(const g of [0,1.3,2.1,-.83])toma('Escudo apoyado',g,2.25);for(const g of [.84,2.3,-1.47,0])toma('Borde superior',g,.52,mano,0);for(const g of [.2,1.3,-1.2,0])toma('Suelo',g,.6,pie,.06)}" \
    -e "/^if(grupo==='sisa'){/a r.updateMatrixWorld(true);mide('reposo')" \
    herramientas/azahar_visor.sh | bash -s "$n" descanso sisa apoyo
nice -n 10 blender -b --factory-startup -t 3 --python-exit-code 1 -P herramientas/lote.py -- herramientas/cruces_fila.py --persona "$n" | tee "Personajes/$n/datos/cruces-fila.txt"
