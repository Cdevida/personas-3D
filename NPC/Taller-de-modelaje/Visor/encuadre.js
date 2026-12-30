import * as T from 'three'

// Filtrar la pista completa evita el retraso de un seguidor que sólo conoce
// el pasado. Dos medias centradas atenúan la cadencia de los pasos.
export function recorrido(x,origen){
  let pista=x.pelvis
  for(const radio of [13,17]){
    const copia=new Float32Array(pista.length)
    for(let k=0;k<3;k++){
      const r=k===1?radio+4:radio
      const valor=i=>{
        const j=Math.max(0,Math.min(x.n-1,i)),v=pista[3*j+k]
        if(i===j||k===1||x.n<2)return v
        const tramo=Math.min(14,x.n-1),otro=j===0?tramo:j-tramo
        return v+(v-pista[3*otro+k])*Math.abs(i-j)/tramo
      }
      let suma=0
      for(let j=-r;j<=r;j++)suma+=valor(j)
      for(let i=0;i<x.n;i++){
        copia[3*i+k]=suma/(2*r+1)
        suma+=valor(i+r+1)-valor(i-r)
      }
    }
    pista=copia
  }
  for(let k=0;k<3;k++){
    let maximo=0
    for(let i=k;i<pista.length;i+=3){
      pista[i]-=origen.getComponent(k)
      maximo=Math.max(maximo,Math.abs(pista[i]))
    }
    const peso=T.MathUtils.smoothstep(maximo,.065,.185)
    for(let i=k;i<pista.length;i+=3)pista[i]*=peso*(k===1&&pista[i]<0?.78:1)
  }
  return pista
}

export function seguimiento(cam,con){
  const aplicado=new T.Vector3(),desplaza=new T.Vector3(),otro=new T.Vector3()
  function mueve(destino){
    desplaza.subVectors(destino,aplicado)
    cam.position.add(desplaza)
    con.target.add(desplaza)
    aplicado.copy(destino)
  }
  return {
    origen:()=>aplicado.clone(),
    vuelve:()=>mueve(otro.set(0,0,0)),
    actualiza(a,grupo){
      const b=a?.biblio
      if(grupo||!b)return mueve(otro.set(0,0,0))
      const pista=b.recorrido,t=Math.min(pista.length/3-1,b.accion.time*60)
      const i=Math.floor(t),u=t-i
      const punto=otro.fromArray(pista,3*i)
      if(u)punto.lerp(desplaza.fromArray(pista,3*i+3),u)
      punto.applyQuaternion(a.raiz.quaternion)
      punto.lerp(b.partida,1-b.accion.getEffectiveWeight())
      mueve(punto)
    }
  }
}

// Sólo las piezas grandes del decorado. Cada copia conserva el material
// compartido del modelo y usa su propia versión translúcida al interponerse.
export function preparaDecorado(cosas,objetos,restaurar){
  const lista=[]
  cosas.forEach((c,i)=>{
    if([13,36].includes(objetos[i].hueso))return
    c.traverse(o=>{
      if(!o.isMesh)return
      const g=o.geometry
      if(!g.boundingSphere)g.computeBoundingSphere()
      // Las placas del buzón y de la cerradura también ocultan las manos.
      if(g.boundingSphere.radius<.43&&!['cerradura','buzon','rueda','butaca','sillin','ventanilla','manillar'].includes(objetos[i].nombre))return
      const copias=new Map()
      lista.push({o,c,copias})
      restaurar.push(()=>{
        for(const [original,copia] of copias){
          if(o.material===copia)o.material=original
          copia.dispose()
        }
      })
    })
  })
  return lista
}
const rayo=new T.Raycaster(),direccion=new T.Vector3(),desde=new T.Vector3(),hasta=new T.Vector3()
export function despejaVista(a,cam){
  const b=a.biblio
  if(!b?.decorado.length)return
  a.raiz.updateMatrixWorld(true)
  b.pelvis.getWorldPosition(desde)
  a.vivo.h.cabeza.o.getWorldPosition(hasta)
  for(const {o,c,copias} of b.decorado){
    if(!c.visible)continue
    let tapa=false
    for(const t of [-1.18,-.96,-.74,-.52,-.30,-.10,.14,.4,.7,1]){
      direccion.lerpVectors(desde,hasta,t).sub(cam.position)
      rayo.far=direccion.length()-.012
      rayo.set(cam.position,direccion.normalize())
      if(rayo.intersectObject(o,false).length){tapa=true;break}
    }
    let original=o.material
    for(const [m,copia] of copias)if(original===copia)original=m
    if(!tapa){o.material=original;continue}
    if(!copias.has(original)){
      const copia=original.clone()
      copia.transparent=true;copia.opacity=.12;copia.depthWrite=false
      copias.set(original,copia)
    }
    o.material=copias.get(original)
  }
}
