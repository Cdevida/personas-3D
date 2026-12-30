import * as T from 'three'

// Medidas de las piezas del cinturón en la malla de reposo de Claudia.
// Se conservan los índices originales para regresar incluso si se interrumpe el gesto.
export function separaRadio(raiz){
  // Los modelos nuevos traen un nodo propio, a veces con varias primitivas.
  // Restaurar su estado al salir del gesto incluso si se interrumpe.
  const suelta=raiz.getObjectByName('radio')
  if(suelta){
    const visible=suelta.visible
    return oculta=>{suelta.visible=visible&&!oculta}
  }
  const piezas=[]
  raiz.traverse(o=>{
    if(!o.isSkinnedMesh||!['plastico','plastico2','goma'].includes(o.material.name))return
    const g=o.geometry,p=g.attributes.position,indice=g.index
    if(!indice)return
    const quedan=[]
    function dentro(i){
      const x=p.getX(i)+.141825,y=p.getY(i)-1.01448,z=p.getZ(i)-.11886
      return y>-.058&&y<(o.material.name==='goma'?.159:.058)&&Math.abs(.8214*x+.5703*z)<.031&&Math.abs(.5703*x-.8214*z)<.021
    }
    for(let i=0;i<indice.count;i+=3){
      const a=indice.getX(i),b=indice.getX(i+1),c=indice.getX(i+2)
      if(!dentro(a)||!dentro(b)||!dentro(c))quedan.push(a,b,c)
    }
    if(quedan.length<indice.count)piezas.push({g,indice,sin:new T.BufferAttribute(new indice.array.constructor(quedan),1)})
  })
  return oculta=>{for(const {g,indice,sin} of piezas)g.setIndex(oculta?sin:indice)}
}

export function creaRadio(){
  const grupo=new T.Group()
  const material=(color,roughness=.64,metalness=.1)=>new T.MeshStandardMaterial({color,roughness,metalness})
  const caucho=material(0x12161a),funda=material(0x282e33),perfil=material(0x3c444b),ranura=material(0x080a0b),visor=material(0x69938c,.24)
  function pon(g,m,x,y,z){
    const o=new T.Mesh(g,m)
    o.position.set(x*.001,y*.001,z*.001)
    grupo.add(o)
    return o
  }
  function caja(a,b,c,r,m,x=0,y=0,z=0){
    const g=new T.BoxGeometry(a,b,c,8,12,6),p=g.attributes.position
    const max=new T.Vector3(a/2-r,b/2-r,c/2-r),min=max.clone().negate()
    for(let i=0;i<p.count;i++){
      const v=new T.Vector3().fromBufferAttribute(p,i),u=v.clone().clamp(min,max)
      v.sub(u).setLength(r).add(u).multiplyScalar(.001)
      p.setXYZ(i,v.x,v.y,v.z)
    }
    g.computeVertexNormals()
    return pon(g,m,x,y,z)
  }
  const cilindro=(a,b,h,m,x,y,z=0)=>pon(new T.CylinderGeometry(a*.001,b*.001,h*.001,24),m,x,y,z)
  caja(58,112,33,6,funda)
  caja(56,12,33.6,5,caucho,0,-49)
  caja(45,29,4,1.9,caucho,0,26,-16)
  caja(38,18,1,.45,visor,0,27,-18)
  for(let i=0;i<4;i++)caja(1.7,2+i*2,.4,.18,ranura,14-i*3,22+i,-18.6)
  caja(9,4,.4,.18,perfil,-11,31,-18.6)
  for(let i=0;i<8;i++)caja(36-Math.abs(3.5-i)*2,2,1.4,.65,ranura,0,5-4*i,-16.5)
  for(let i=0;i<5;i++)caja(25,1.6,1,.45,caucho,0,43+i*2.2,16)
  cilindro(4.8,6.2,19,caucho,-20,62)
  cilindro(3.6,4.8,87,caucho,-20,113.5)
  cilindro(3.5,3.6,1,perfil,-20,157)
  for(const [x,r,h] of [[18,6.5,18],[-4,5.5,12]]){
    cilindro(r,r,h,caucho,x,54+h/2)
    cilindro(r+.15,r+.15,2,perfil,x,52+h)
    for(let i=0;i<12;i++)cilindro(.55,.55,h-5,funda,x+r*Math.cos(i*Math.PI/6),54+h/2,r*Math.sin(i*Math.PI/6))
  }
  caja(4,32,17,1.8,caucho,28,18,1)
  caja(4,26,13,1.7,material(0x9b4726),30,18,1).name='pulsador'
  cilindro(2,2,2,material(0x57ae80),8,56,-7)
  return grupo
}
