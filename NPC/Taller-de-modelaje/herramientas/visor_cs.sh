#!/bin/bash
# Mantener el visor común intacto. Aceptar los dos nombres en sus controles de sesión.
set -eu
n=$1
shift
for grupo in "$@"; do
case "$grupo" in
 color)
 bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "Personajes/$n/laminas/visor-color.jpg" "
 const espera=async f=>{for(let i=0;i<320&&!f();i++)await new Promise(r=>setTimeout(r,80));if(!f())throw Error('No ha cargado')}
 const pulsa=(s,t)=>[...document.querySelectorAll(s+' button')].find(x=>x.textContent.startsWith(t)).click()
 const actual=()=>visor.actores()[0]
 if(actual()?.f.nombre!=='$n')pulsa('#gente','$n')
 await espera(()=>actual()?.f.nombre==='$n')
 pulsa('#s-version','Cuerpo')
 await espera(()=>actual()?.v==='cuerpo')
 pulsa('#luces','Estudio')
 const a=actual(),cam=visor.camara(),w=caja_(2)
 visor.avanza(.01);a.raiz.updateMatrixWorld(true)
 const sitio=re=>{let b;a.raiz.traverse(o=>{if(o.isBone&&re.test(o.name))b=o});return b.getWorldPosition(a.raiz.position.clone())}
 const cabeza=sitio(/Head$/),brazo=sitio(/R[ _]Forearm$/).lerp(sitio(/R[ _]Hand$/),.6)
 cabeza.y+=.030
 for(const [p,g,h] of [[cabeza,0,.42],[brazo,-1.16,.41]]){
 cam.position.set(Math.sin(g),0,Math.cos(g)).multiplyScalar(h/2/Math.tan(cam.fov*Math.PI/360)).add(p)
 cam.lookAt(p);cam.updateMatrixWorld(true);visor.pinta();marco(w,'Estudio')
 }
 document.body.append(w);return visor.estado().luz" 1600 830;;
 apoyo|piel|linea|cuerpo|casco|carrera|paso|agarre|fila|uniforme)
 sed 's/Maialen|Genaro|Almudena|Fabian)/Covadonga|Sebastian)/g' herramientas/visor_fila.sh | bash -s "$n" "$grupo";;
esac
done
