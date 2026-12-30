#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
datos="Personajes/$1/datos"
corte=.23
if [[ "$1" == Romulo || "$1" == Maribel ]]; then corte=.36; fi
if [[ "$1" == Maribel ]]; then corte=.16; fi
alto=$(nice -n 10 python3 -c "import numpy as np;print(float(np.load('$datos/anatomia.npz')['oz']))")
matiz=$(nice -n 10 python3 -c "import runpy;print(','.join(map(str,runpy.run_path('Personajes/$1/ficha.py')['matiz_pelo'])))")
vistas="[['cara',[[.345,.021,0],[.345,.021,-.78],[.345,.021,-Math.PI/2]]],['risa',[[.254,.05,0]]]]"
if [[ "$1" == Rosalia ]]; then vistas=${vistas//.345,.021/.395,.009}; fi
if [[ "$1" == Sofia ]]; then vistas="[['cara',[[.423,-.009,0],[.423,-.009,-.78],[.423,-.009,-Math.PI/2]]],['risa',[[.254,.05,0]]]]"; fi
columnas=4
destino=laminas/visor-cara.jpg
ancho=2406
alto_imagen=600
if [[ ${2:-} == cuerpo ]]; then
 vistas="[['cara',[[1.94,$alto-.89,0]]]]"
 columnas=1
 destino=datos/visor-cuerpo.jpg
 ancho=800
 alto_imagen=800
fi
if [[ ${2:-} == torso ]]; then
 vistas="[['cara',[[.82,.38,Math.PI],[.82,.38,2.4],[.82,.38,-Math.PI/2]]]]"
 columnas=3
 destino=datos/visor-torso.jpg
 ancho=1804
 alto_imagen=600
fi
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$PWD/Personajes/$1/$destino" "
const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
const {Vector3}=await import('three')
if(visor.estado().luz!=='Estudio')throw Error('Falta luz de Estudio')
const escena=visor.actores()[0].raiz.parent
for(const a of visor.actores())a.raiz.visible=false
const w=caja_($columnas)
for(const [nombre,vistas] of $vistas){
 const modelo=(await new GLTFLoader().loadAsync('../$datos/control-'+nombre+'.glb')).scene
 escena.add(modelo)
 modelo.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;if(o.material.name==='mechon'){o.material.alphaTest=$corte;o.material.color.setRGB($matiz);o.material.emissiveIntensity=.025;o.material.transparent=false;o.material.depthWrite=true}}})
 for(const [alto,centro,g] of vistas){
  modelo.rotation.y=g;modelo.updateMatrixWorld(true)
  visor.mira(new Vector3(.075*Math.sin(g),$alto-centro,.075*Math.cos(g)),alto)
  visor.pinta();marco(w,'')
 }
 escena.remove(modelo)
}
document.body.append(w)
" "$ancho" "$alto_imagen"
