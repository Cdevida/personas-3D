set -eu
n=$1
d=Registro/geo-bd/remate/$n/$2
mkdir -p "$d"
codigo=$(sed -n '/^const pulsa=/,/^if(grupo===.apoyo./p' herramientas/visor_geo.sh|sed '$d;s/caja_(4)/caja_(3)/;s/c.width=c.height=600/c.width=c.height=900/')
codigo+="
pulsa('#luces','Estudio')
function foto(g,h=.32,dy=.044){
 r.updateMatrixWorld(true)
 const p=sitúa(cabeza),cam=visor.camara()
 p.y+=dy
 cam.position.set(Math.sin(g),0,Math.cos(g)).multiplyScalar(h/2/Math.tan(cam.fov*Math.PI/360)).add(p)
 cam.lookAt(p);cam.updateMatrixWorld(true);visor.pinta()
 const src=document.querySelector('#lienzo canvas'),c=document.createElement('canvas'),s=src.height
 c.width=c.height=900;c.getContext('2d').drawImage(src,(src.width-s)/2,0,s,s,0,0,900,900)
 w.append(c)
}
function viste(v){for(const k of ['casco','gafas','pasamontañas'])equipo(k,v)}
viste(false);foto(0);foto(1.25);foto(2.83,.47,-.035)
viste(true);foto(0,.39);foto(3.14,.55,-.075)
equipo('gafas',false);foto(0,.195)
pulsa('#s-gesto','Reír')
for(let j=0;j<93;j++)visor.avanza(1/60)
foto(0,.27);viste(false);foto(0);foto(.43,.208,.006)
document.body.append(w);return datos"
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$d/visor.jpg" "const nombre='$n';$codigo" 2704 2704
