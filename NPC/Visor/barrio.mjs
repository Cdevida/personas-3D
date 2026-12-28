import * as T from 'three'

// Segundas manzanas tras los límites transitables. Una llamada de dibujo por calle.
export function barrio(escena){
  let semilla=11
  function azar(){semilla=semilla*16807%2147483647;return semilla/2147483647}
  const geometria=new T.BoxGeometry(),material=new T.MeshStandardMaterial({roughness:.88})
  function frente(x,z,giro,num,ancho){
    const piezas=[]
    function caja(x,y,z,a,b,c,color){
      piezas.push([new T.Matrix4().makeScale(a,b,c).setPosition(x,y,z),new T.Color(color)])
    }
    for(let i=0;i<num;i++){
      const u=(i-(num-1)/2)*ancho,plantas=3+Math.floor(azar()*4)
      const cal=[0xc0ad98,0xba7354,0xc3b28c,0xcc9468,0xbbbfbe,0xccb8a2][Math.floor(azar()*6)]
      const fondo=azar()*1.7,h=plantas*2.85+1
      caja(u,h/2,fondo-4,ancho,h,8,cal)
      caja(u,h-.4,fondo,ancho,.2,.6,0xe3c7a6)
      caja(u,h+.6,fondo-3,3,1.3,2,0xa98365)
      caja(u-2,h+.85,fondo-1,.46,1.8,.46,0x966f54)
      caja(u,1.53,fondo,ancho-.2,3.06,.12,0x776a5d)
      for(let j=-1;j<=1;j++){
        const a=u+j*ancho*.31
        caja(a,1.4,fondo+.08,ancho*.265,2.7,.1,azar()<.3?0x65594c:0x26323a)
        caja(a,2.66,fondo+.37,ancho*.3,.19,.88,azar()<.4?0x984536:0x355958)
        for(let k=1;k<plantas;k++){
          const y=k*2.85+1.6
          caja(a,y,fondo+.05,1.52,2.18,.13,0xd7c3a4)
          caja(a,y,fondo+.15,1.34,2.01,.12,azar()<.16?0xffba70:0x243443)
          caja(a,y+.7,fondo+.24,1.36,.63,.1,azar()<.6?0x8e816b:0x43575c)
          caja(a,y-.98,fondo+.43,1.9,.13,1,0xb6aca2)
          caja(a,y-.61,fondo+.88,1.83,.63,.09,0x373a38)
          if(azar()<.32)caja(a+.38,y-.21,fondo+.82,.77,.27,.25,0x465636)
        }
      }
    }
    const bloque=new T.InstancedMesh(geometria,material,piezas.length)
    piezas.forEach(([m,c],i)=>{bloque.setMatrixAt(i,m);bloque.setColorAt(i,c)})
    bloque.position.set(x,0,z);bloque.rotation.y=giro
    escena.add(bloque)
  }
  frente(0,35,Math.PI,16,8)
  for(const s of [-1,1]){
    frente(38*s,-3,-s*Math.PI/2,4,8)
    frente(61*s,7,-s*Math.PI/2,6,9)
  }
  frente(0,-37,0,10,9)
  const base=new T.Mesh(new T.PlaneGeometry(150,120),new T.MeshStandardMaterial({color:0x8f8475}))
  base.rotation.x=-Math.PI/2;base.position.y=-.17
  base.layers.set(1);escena.add(base)
}

// Para las marchas se prolonga la acera en dirección +Z. Se reutilizan las
// mallas de la plaza, quitando la fachada lateral y el mobiliario en primer plano.
export function paseo(modelo){
  const tramo=new T.Group(),opuesta=new T.Group()
  opuesta.rotation.y=-Math.PI/2
  opuesta.position.x=6.5
  tramo.rotation.y=Math.PI/2
  modelo.traverse(o=>{
    if(!o.isMesh)return
    const base=o.geometry,indice=base.index,p=base.attributes.position
    const indices=[],casas=[]
    for(let i=0;i<(indice?.count??p.count);i+=3){
      const a=indice?indice.getX(i):i,b=indice?indice.getX(i+1):i+1,c=indice?indice.getX(i+2):i+2
      const x=(p.getX(a)+p.getX(b)+p.getX(c))/3
      const z=(p.getZ(a)+p.getZ(b)+p.getZ(c))/3
      const suelo=Math.max(p.getY(a),p.getY(b),p.getY(c))<=.015
      const casa=z< -9.06&&Math.max(p.getZ(a),p.getZ(b),p.getZ(c))< -8.66
      if(casa)casas.push(a,b,c)
      if(suelo||casa||(x>-14.45&&z<2.8)){
        // La copa del árbol del extremo izquierdo invade el carril.
        if(!suelo&&((x< -5.3&&x> -10.9&&z>.86&&/Corteza|Hoja|Follaje|Naranja|Piedra|Tierra/.test(o.material.name))||(x>15.7&&z>1.3)))continue
        indices.push(a,b,c)
      }
    }
    if(!indices.length)return
    const g=new T.BufferGeometry()
    for(const k in base.attributes)g.setAttribute(k,base.attributes[k])
    g.setIndex(indices)
    const pieza=new T.Mesh(g,o.material)
    pieza.castShadow=pieza.receiveShadow=true
    tramo.add(pieza)
    if(casas.length){
      const f=new T.BufferGeometry()
      for(const k in base.attributes)f.setAttribute(k,base.attributes[k])
      f.setIndex(casas)
      opuesta.add(new T.Mesh(f,o.material))
    }
  })
  const acera=new T.Mesh(new T.BoxGeometry(40,.2,4),new T.MeshStandardMaterial({color:0xbdb4a6}))
  acera.position.set(0,-.106,-9.25)
  opuesta.add(acera)
  const avenida=new T.Group()
  for(let i=-2;i<=2;i++){
    const copia=new T.Group()
    copia.add(tramo.clone(),opuesta.clone())
    copia.position.z=40*i
    avenida.add(copia)
  }
  avenida.visible=false
  return avenida
}
