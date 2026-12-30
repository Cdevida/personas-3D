#!/bin/bash
set -euo pipefail
export TMPDIR=/tmp/npc-pielab
mkdir -p "$TMPDIR"
n=$1
dest=Registro/piel-ab/$n/$2
mkdir -p "$dest"
codigo=$(sed -n '/^const pulsa=/,/^const datos=/p' herramientas/visor_uip.sh)
codigo+=$(cat <<'JS'

pulsa('#luces','Estudio')
a.uip.aplica(null,2,false)
const cam=visor.camara(),src=document.querySelector('#lienzo canvas')
const hoja=document.createElement('canvas'),ctx=hoja.getContext('2d')
hoja.width=2700;hoja.height=1800;hoja.style.cssText='position:fixed;inset:0;z-index:9999'
for(let vuelta=0;vuelta<2;vuelta++)for(let j=0;j<2;j++){
 if(j||vuelta) pulsa('#s-equipo','Casco')
 pulsa('#s-gesto','Reposo')
 for(let i=0;i<24;i++)visor.avanza(1/60)
 for(let k=vuelta*2;k<2+vuelta;k++){
  if(k===2){pulsa('#s-gesto','Reír');for(let i=0;i<55;i++)visor.avanza(1/60)}
  r.updateMatrixWorld(true)
  const p=sitúa(cabeza),g=k===1?.68:0
  p.y+=.05;p.z+=.04
  cam.position.set(Math.sin(g),0,Math.cos(g)).multiplyScalar(.323/2/Math.tan(cam.fov*Math.PI/360)).add(p)
  cam.lookAt(p);cam.updateMatrixWorld(true);visor.pinta()
  ctx.drawImage(src,(src.width-src.height)/2,0,src.height,src.height,k*900,j*900,900,900)
 }
}
document.body.append(hoja)
return [a.f.nombre,visor.estado().luz,src.width,src.height]
JS
)
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$dest/rostros.jpg" "const nombre='$n';$codigo" 2700 1800
