#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export TMPDIR=${TMPDIR:-/tmp/npc-estudio}
mkdir -p "$TMPDIR"
datos="Personajes/$1/datos"
alto=$(nice -n 10 python3 -c "import numpy as np;print(float(np.load('$datos/anatomia.npz')['oz']))")
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$PWD/$datos/visor-risa.jpg" "
const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
const {Vector3}=await import('three')
const modelo=(await new GLTFLoader().loadAsync('../$datos/control-risa.glb')).scene
const escena=visor.actores()[0].raiz.parent
for(const a of visor.actores())a.raiz.visible=false
escena.add(modelo)
modelo.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;if(o.material.name==='mechon'){o.material.alphaTest=.08;o.material.color.setRGB(.57,.60,.66);o.material.emissiveIntensity=.025;o.material.transparent=false;o.material.depthWrite=true}}})
const w=caja_(2)
for(const [alto,centro] of [[.364,.02],[.14,.073]]){
 visor.mira(new Vector3(0,$alto-centro,.13),alto)
 visor.pinta();marco(w,'')
}
document.body.append(w)
" 1202 600
