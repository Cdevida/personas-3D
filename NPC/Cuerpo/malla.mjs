// Posición de reposo y pesos reales de los GLB. Los índices son los del esqueleto.
import {mas,menos,qinv,qpor,qrota} from './mates.mjs'
export function malla(buffer,g,base){
  function leer(i){
    const a=g.accessors[i],v=g.bufferViews[a.bufferView],T={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType]
    if(!v){
      // Las expresiones solo guardan los vértices que se desplazan.
      const r=new Float32Array(a.count*3),s=a.sparse
      if(!s)return r
      const t=s.indices,Tipo={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array}[t.componentType]
      const inicio=d=>base+(g.bufferViews[d.bufferView].byteOffset??0)+(d.byteOffset??0)
      const indices=new Tipo(buffer,inicio(t),s.count)
      const valores=new Float32Array(buffer,inicio(s.values),s.count*3)
      for(let k=0;k<s.count;k++)r.set(valores.subarray(k*3,k*3+3),3*indices[k])
      return r
    }
    return new T(buffer,base+(v.byteOffset||0)+(a.byteOffset||0),a.count*({SCALAR:1,VEC3:3,VEC4:4,MAT4:16}[a.type]))
  }
  const inversas=leer(g.skins[0].inverseBindMatrices)
  const partes=[]
  for(const grupo of g.meshes)for(const p of grupo.primitives){
    const a=p.attributes
    if(a.JOINTS_0==null)continue
    const triangulos=leer(p.indices)
    partes.push({
      triangulos,indices:Uint32Array.from(new Set(triangulos)),nombre:g.materials[p.material].name,
      p:leer(a.POSITION),j:leer(a.JOINTS_0),w:leer(a.WEIGHTS_0),
      formas:(grupo.extras?.targetNames||[]).map((n,i)=>[n,leer(p.targets[i].POSITION)])
    })
  }
  return {partes,inversas}
}
export function local(m,i,p){
  const k=i*16,[x,y,z]=p
  return [0,1,2].map(j=>m[k+j]*x+m[k+j+4]*y+m[k+j+8]*z+m[k+j+12])
}
export function vertice(datos,a,i){
  const p=Array.from(a.p.subarray(3*i,3*i+3)),pesos=[]
  for(let k=i*4;k<i*4+4;k++)if(a.w[k]>0){
    const j=a.j[k]
    pesos.push({j,w:a.w[k],v:local(datos.inversas,j,p)})
  }
  return {p,pesos,i,a}
}
export function deformado(v,w){
  let p=[0,0,0]
  for(const h of v.pesos)p=mas(p,mas(w[h.j].p,qrota(w[h.j].q,h.v)),h.w)
  return p
}
export const puntoEn=(r,p)=>mas(r.p,qrota(r.q,p))
export const relativo=(r,p)=>qrota(qinv(r.q),menos(p,r.p))
export const componer=(a,b)=>({p:puntoEn(a,b.p),q:qpor(a.q,b.q)})

// El parche incluye triángulos enteros aunque el centro del micrófono
// caiga entre los vértices de una versión simplificada.
export function parche(malla,altura){
 const vertices=[],caras=[]
 for(const a of malla.partes){
  if(!/_(body|mid|far)$/.test(a.nombre))continue
  const indices=new Map()
  const t=a.triangulos
  for(let k=0;k<t.length;k+=3){
   const i=t[k],j=t[k+1],h=t[k+2]
   const x=a.p[3*i],y=a.p[3*i+1]-altura
   if(x<-.06||x>.17||y<-.056||y>.194||a.p[3*i+2]<.01)continue
   if(a.j[i*4]>5||a.j[j*4]>5||a.j[h*4]>5)continue
   for(const v of [i,j,h]){
    if(!indices.has(v))indices.set(v,vertices.push(vertice(malla,a,v))-1)
    caras.push(indices.get(v))
   }
  }
 }
 return {vertices,caras}
}
// Recorte contra los cuatro cantos. El punto más alto del polígono
// resultante fija el plano de contacto, sin deformar la carcasa.
export function apoyo(parche,w,plano){
 const {vertices,caras}=parche
 const muestra=vertices.map(v=>relativo(plano,deformado(v,w)))
 let z=-Infinity
 for(let k=0;k<caras.length;k+=3){
  let lista=[muestra[caras[k]],muestra[caras[k+1]],muestra[caras[k+2]]]
  for(let j=0;j<4&&lista.length;j++){
   const eje=j>>1,s=j%2?1:-1,d=eje?.041:.028
   let a=lista.at(-1),u=a[eje]*s-d
   const salida=[]
   for(const b of lista){
    const v=b[eje]*s-d
    if((u>0)!==(v>0))salida.push(mas(a,menos(b,a),u/(u-v)))
    if(v<=0)salida.push(b)
    a=b;u=v
   }
   lista=salida
  }
  for(const p of lista)z=Math.max(z,p[2])
 }
 return z
}

// Recoger el mechón bajo el auricular. Solo se mueve pelo, en el espacio de enlace.
export function recogerPelo(p,medidas,peso){
 const x=p[0]-medidas.origen[0],y=p[1]-medidas.origen[1],z=p[2]-medidas.origen[2]
 if(!peso||x>-.055)return p
 const [u,v,w]=medidas.pabellon
 const banda=Math.abs((y-v+z-w)*.7071)
 const f=Math.min(1,Math.max(0,(.085-banda)/.026),Math.max(0,(y+.15)/.06),Math.max(0,(.172-y)/.047))
 return [p[0]+Math.max(0,u+.006-x)*f*peso,p[1],p[2]]
}
