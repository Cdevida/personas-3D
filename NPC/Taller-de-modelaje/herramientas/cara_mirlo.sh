#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:$PATH" PYTHONPATH="$PWD/../Taller/py" TMPDIR=/tmp/npc-mirlo-cara OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR"
n=$1
[[ $n = Rosalia || $n = Anselmo ]]
d=Personajes/$n/datos/retoque
alto=$(python3 -c "import numpy as np;print(float(np.load('$d/../anatomia.npz')['oz']))")
codigo=$(cat <<'FIN'
const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
const {Vector3}=await import('three')
if(visor.estado().luz!=='Estudio')throw Error('Falta luz de Estudio')
const escena=visor.actores()[0].raiz.parent
for(const a of visor.actores())a.raiz.visible=false
const modelo=(await new GLTFLoader().loadAsync(ruta)).scene
escena.add(modelo)
modelo.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;const m=o.material
if(m.name==='mechon'){m.alphaTest=.23;m.emissiveIntensity=.025;m.transparent=false;m.depthWrite=true}}})
modelo.updateMatrixWorld(true)
const {TextureLoader,SRGBColorSpace}=await import('three')
const sin=await new TextureLoader().loadAsync(raiz)
sin.colorSpace=SRGBColorSpace;sin.flipY=false
const cam=visor.camara(),src=document.querySelector('#lienzo canvas')
const w=document.createElement('canvas'),ctx=w.getContext('2d')
w.width=3000;w.height=3780;w.style.cssText='position:fixed;inset:0;z-index:9999'
ctx.fillStyle='#192027';ctx.fillRect(0,0,w.width,w.height)
function toma(x,y,lado,h,ang,c){
 cam.fov=360/Math.PI*Math.atan(h*src.height/(2*lado*2.1));cam.updateProjectionMatrix()
 cam.position.copy(c).add(new Vector3(Math.sin(ang)*2.1,0,Math.cos(ang)*2.1))
 cam.lookAt(c);cam.updateMatrixWorld(true);visor.pinta()
 ctx.drawImage(src,Math.floor((src.width-lado)/2),Math.floor((src.height-lado)/2),lado,lado,x,y,lado,lado)
}
toma(2220,3000,780,1.94,0,new Vector3(0,.89,.075))
for(let j=0;j<3;j++){
 modelo.traverse(o=>{if(!o.isMesh)return
 const m=o.material
 if(m.name==='mechon')o.visible=j===0
 if(j===1&&m.name==='cabeza'){m.map=sin;m.needsUpdate=true}
 if(j===2&&['cabeza','cuerpo','tirantes'].includes(m.name)){m.map=null;m.color.setRGB(.42,.42,.42);m.needsUpdate=true}
 })
 const alto=oz<1.6?.232:.247
 for(const [i,ang] of [0,.785,1.570796].entries()){
 const c=new Vector3(0,oz-.014,.055)
 toma(i*1000,j*1000,1000,alto/.9,ang,c)
 if(j<2){
 toma(i*740,3000+j*390,390,alto*1.3,ang,c)
 toma(i*740+450,3080+j*390,220,alto*220/120,ang,c)
 }
 }
}
document.body.append(w)
return [ruta,src.width,src.height]
FIN
)
for fase in "${@:2}";do
case "$fase" in
modelo) nice -n 10 python3 herramientas/cara_mirlo.py "$n"
nice -n 10 python3 herramientas/calva_mirlo.py "$n";;
antes|despues)
pref=control
if [[ $fase = despues ]];then pref=nuevo;fi
for gesto in cara risa;do
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$PWD/$d/$fase-$gesto.jpg" "const ruta='../$d/$pref-$gesto.glb',oz=$alto,raiz='../$d/$fase-sin.png';$codigo" 3000 3780
done;;
esac
done
