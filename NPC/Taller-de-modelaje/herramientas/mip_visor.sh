#!/bin/bash
set -euo pipefail
codigo=$(cat <<'FIN'
const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
const gl=document.createElement('canvas').getContext('webgl2')
const f=gl.createFramebuffer()
gl.bindFramebuffer(gl.FRAMEBUFFER,f)
const informe=[]
for(const n of ['Yeray','Aminata'])for(const nivel of ['LOD0','LOD1']){
 const modelo=(await new GLTFLoader().loadAsync('../Personajes/'+n+'/datos/ajuste-'+nivel+'.glb')).scene
 let mapa
 modelo.traverse(o=>{if(o.isMesh&&o.material.name==='mechon')mapa=o.material.map.image})
 const t=gl.createTexture()
 gl.bindTexture(gl.TEXTURE_2D,t)
 gl.texImage2D(gl.TEXTURE_2D,0,gl.SRGB8_ALPHA8,gl.RGBA,gl.UNSIGNED_BYTE,mapa)
 gl.generateMipmap(gl.TEXTURE_2D)
 const niveles=[]
 for(let i=0,l=mapa.width;l>=1;i++,l/=2){
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,i)
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Nivel incompleto')
  const rgba=new Uint8Array(l*l*4)
  gl.readPixels(0,0,l,l,gl.RGBA,gl.UNSIGNED_BYTE,rgba)
  let opacos=0
  for(let j=3;j<rgba.length;j+=4)opacos+=rgba[j]>=128
  niveles.push([l,opacos/(l*l)])
 }
 gl.deleteTexture(t)
 informe.push({n,nivel,niveles})
}
return informe
FIN
)
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs "$TMPDIR/mip.jpg" "$codigo" 1200 800 |tee Registro/ajuste-pelo/RTX-cobertura.txt
