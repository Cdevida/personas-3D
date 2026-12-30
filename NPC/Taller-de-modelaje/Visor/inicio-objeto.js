// El nodo, el grupo y la pista se crean antes de iniciar el fundido.
export function iniciaObjeto(T,c,o,seguimiento,peso){
  // El mezclador interpola desde el estado del nodo al enlazar la
  // acción. En un Group nuevo ese estado era el suelo del visor.
  c.position.fromArray(o.p)
  c.quaternion.fromArray(o.q)
  if(o.escala)c.scale.fromArray(o.escala)
  c.visible=!!o.ve[0]
  if(o.nombre!=='emisora'&&(o.hueso===13||o.hueso===36||o.enMano)){
    // El brazo sigue mezclándose con la pose saliente. Separar esta
    // ocultación de la pista discreta de recogida y entrega.
    const contenido=new T.Group()
    if(c.children.length)contenido.add(...c.children.slice())
    c.add(contenido)
    contenido.visible=false
    seguimiento.push(()=>{contenido.visible=peso()>=.9999})
  }
}
