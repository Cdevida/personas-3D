#!/bin/bash
# Usa las mismas cámaras y las mediciones de revisión del primer uniforme.
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
n=$1
export TMPDIR=${TMPDIR:-/tmp/npc-fila-$n}
mkdir -p "$TMPDIR"
d=Personajes/$n/datos
l=Personajes/$n/laminas
for grupo in "${@:2}";do
 case "$grupo" in
 apoyo)
 sed -e 's/visor.pinta()/a.uip.aplica(null,2,false);a.raiz.updateMatrixWorld(true);visor.pinta()/' -e 's@TMPDIR=/tmp/npc-uip4@TMPDIR="$TMPDIR"@' herramientas/apoyo_uip.sh | bash -s "$n";;
 uniforme|agarre|paso)
 sed -e '/^const a=visor.actores()/a a.uip.aplica(null,2,false)' -e 's@TMPDIR=/tmp/npc-uip4@TMPDIR="$TMPDIR"@' -e 's/Alvaro|Asier)/Maialen|Genaro|Almudena|Fabian)/' -e '/^cd /d' -e "/^const a=visor.actores/i pulsa('#luces','Estudio')" herramientas/revision_uip.sh | bash -s "$n" despues "$grupo";;
 casco|cuerpo|carrera|fila)
 sed -e 's/casco|fila|movimiento|libre) alto=1870/movimiento) alto=1250;; casco|fila|libre) alto=1870/' -e '/^const a=visor.actores()/a a.uip.aplica(null,2,false)' -e 's@TMPDIR=/tmp/npc-uip3@TMPDIR="$TMPDIR"@' -e 's/Alvaro|Asier)/Maialen|Genaro|Almudena|Fabian)/' -e "/^const a=visor.actores/i pulsa('#luces','Estudio')" -e '/ const radio=await gesto/,/^ const agacha=await gesto/{/ const agacha=await gesto/!d;}' herramientas/visor_uip.sh | bash -s "$n" "${grupo/carrera/movimiento}";;
 piel)
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$l/visor-piel.jpg" "
 const espera=async f=>{for(let i=0;i<300&&!f();i++)await new Promise(r=>setTimeout(r,80));if(!f())throw Error('No ha cargado')}
 const pulsa=(s,t)=>[...document.querySelectorAll(s+' button')].find(x=>x.textContent.startsWith(t)).click()
 const actual=()=>visor.actores()[0]
 if(actual()?.f.nombre!=='$n')pulsa('#gente','$n')
 await espera(()=>actual()?.f.nombre==='$n')
 pulsa('#s-version','Cuerpo')
 await espera(()=>actual()?.v==='cuerpo')
 pulsa('#luces','Estudio')
 const a=actual(),cam=visor.camara(),w=caja_(2)
 visor.avanza(.01);a.raiz.updateMatrixWorld(true)
 let cabeza
 a.raiz.traverse(o=>{if(o.isBone&&/Head$/.test(o.name))cabeza=o})
 const p=cabeza.getWorldPosition(a.raiz.position.clone())
 for(const g of [0,1.05]){
 cam.position.set(Math.sin(g),0,Math.cos(g)).multiplyScalar(.218/Math.tan(cam.fov*Math.PI/360)).add(p)
 cam.lookAt(p);cam.updateMatrixWorld(true);visor.pinta();marco(w,'Estudio')
 }
 document.body.append(w);return visor.estado().luz" 1800 935;;
 linea)
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$l/linea-LOD1.jpg" "
 await visor.entraLinea()
 const linea=visor.linea(),lista=linea.actores.map(a=>[a.f.nombre,a.v])
 if(!lista.some(([nombre,v])=>nombre==='$n' && v==='LOD1'))throw Error(JSON.stringify(lista))
 linea.vista('Frente');for(let i=0;i<279;i++)linea.avanza(1/60);linea.cuadro(0,true)
 return lista" 2200 1250;;
 esac
done
