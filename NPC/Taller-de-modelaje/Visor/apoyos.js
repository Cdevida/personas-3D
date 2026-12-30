// El suelo se comprueba después del fundido del mezclador. Dos poses con
// apoyo correcto pueden hundirse al interpolar los giros de la rodilla.
import * as T from 'three'
const vector=()=>new T.Vector3(),rot=()=>new T.Quaternion()
function calzado(a){
  const pies=[]
  for(const lado of ['R','L']){
    const pie=a.raiz.getObjectByName('Bip01_'+lado+'_Foot')
    if(!pie)continue
    const puntos=[]
    a.raiz.traverse(o=>{
      if(!o.isSkinnedMesh)return
      const p=o.geometry.attributes.position
      for(let j=0;j<p.count;j++)if(p.getY(j)<.06&&(p.getX(j)>0)===(lado==='L'))puntos.push([o,j])
    })
    if(puntos.length)pies.push({pie,puntos})
  }
  return pies
}
function ajusta({pie,puntos}){
  let y=Infinity
  const p=vector()
  for(const [o,j] of puntos){
    p.fromBufferAttribute(o.geometry.attributes.position,j)
    o.applyBoneTransform(j,p).applyMatrix4(o.matrixWorld)
    y=Math.min(y,p.y)
  }
  const rodilla=pie.parent,muslo=rodilla.parent
  const c=muslo.getWorldPosition(vector()),r=rodilla.getWorldPosition(vector()),t=pie.getWorldPosition(vector())
  const fin=t.clone();fin.y+=.0006-y
  const l=r.distanceTo(c)+r.distanceTo(t)-.0002
  const limite=Math.sqrt(Math.max(0,l*l-(fin.x-c.x)**2-(fin.z-c.z)**2))
  return {pie,rodilla,muslo,c,r,t,fin,sube:Math.min(.0006-y,fin.y+limite-c.y)}
}
function resuelve({pie,rodilla,muslo,c,r,t,fin},sube){
  const a=r.distanceTo(c),b=t.distanceTo(r),e=fin.clone().sub(c)
  e.y-=sube
  const l=e.length(),x=(a*a-b*b+l*l)/(2*l)
  e.normalize()
  const u=r.clone().sub(c),v=t.clone().sub(r)
  const polo=u.clone().addScaledVector(e,-u.dot(e))
  if(polo.lengthSq()<1e-8)polo.set(0,0,1)
  const nuevo=polo.normalize().multiplyScalar(Math.sqrt(Math.max(0,a*a-x*x))).addScaledVector(e,x)
  const tibia=e.multiplyScalar(l).sub(nuevo)
  const gira=(o,antes,despues)=>rot().setFromUnitVectors(antes.normalize(),despues.normalize()).multiply(o.getWorldQuaternion(rot()))
  const m=gira(muslo,u,nuevo),k=gira(rodilla,v,tibia),f=pie.getWorldQuaternion(rot())
  muslo.quaternion.copy(muslo.parent.getWorldQuaternion(rot()).invert().multiply(m))
  rodilla.quaternion.copy(m.invert().multiply(k))
  pie.quaternion.copy(k.invert().multiply(f))
}
export function apoya(a){
  if(a.subida&&a.subida.accion.getEffectiveWeight()<=0){
    a.subida.accion.stop()
    a.mez.uncacheClip(a.subida.clip)
    a.subida=null
  }
  const salida=a.subida||a.biblio?.desdeCuclillas&&a.biblio.accion.getEffectiveWeight()<1
  if(!salida&&a.biblio?.clip.name!=='agacharse')return
  const pies=a.pies??=calzado(a)
  if(pies.length!==2)return
  a.raiz.updateMatrixWorld(true)
  const contactos=pies.map(ajusta)
  // Corregir la altura común con la pelvis y el resto con cada rodilla.
  const sube=Math.min(...contactos.map(x=>x.sube))
  for(const x of contactos)resuelve(x,sube)
  a.pelvis.position.y+=sube
}
