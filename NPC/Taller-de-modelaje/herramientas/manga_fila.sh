#!/bin/bash
set -euo pipefail
export TMPDIR=${TMPDIR:-/tmp/npc-uipaf}
sed -e 's@TMPDIR=/tmp/npc-yusou@TMPDIR="$TMPDIR"@' \
    -e 's@calle-@control-@g' -e 's/visor-\$grupo.log/control-\$grupo.log/g' \
    -e "/^const poses={}/a if(grupo==='manga'){for(let i=0;i<20;i++)visor.avanza(1/60);const p=mano.clone(false);for(const h of [0,.45,-.45])for(const g of [0,-1.57,3.14,1.57]){p.position.set(...(nombre==='Fabian'?[-.33,1.02,.054]:h===0?[-.29,.98,.045]:[-.09,1.46,0]));toma('Manga en reposo',g,.34,p,0,h)};document.body.append(w);return [nombre,'reposo']}" \
    -e "/datos.push(\[b.time/c\  let bajo=Infinity;r.getObjectByName('escudo').traverse(o=>{if(!o.isMesh)return;const p=o.geometry.attributes.position;for(let j=0;j<p.count;j++){v.fromBufferAttribute(p,j);bajo=Math.min(bajo,o.localToWorld(v).y)}});datos.push([b.time.toFixed(2),Math.round(1000*y),Math.round(1000*bajo)])" \
    -e 's/altura mínima de suela en mm/altura mínima de suela y escudo en mm/' herramientas/azahar_visor.sh | bash -s "$1" manga apoyo
