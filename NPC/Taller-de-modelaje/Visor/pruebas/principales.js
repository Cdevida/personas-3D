// Fotos del visor sin fundido. La columna central permite leer los dedos que oculta el dorso.
window.principales=async function(lista,tam,nombre){
  if(visor.actores()[0].f.nombre!==nombre){
    document.querySelectorAll('#gente button').forEach(b=>{if(b.textContent.startsWith(nombre))b.click()})
    for(let i=0;i<100&&visor.actores()[0]?.f.nombre!==nombre;i++)await new Promise(r=>setTimeout(r,80))
  }
  const a=visor.actores()[0],r=a.raiz,src=document.querySelector('#lienzo canvas')
  if(a.f.nombre!==nombre)throw Error(a.f.nombre)
  const {n,t,detalle}=lista[0]
  if(a.biblio?.clip.name!==n)await visor.gesticula(visor.biblio().find(g=>g.n===n))
  if(a.biblio?.clip.name!==n)throw Error(n)
  const b=a.biblio.accion
  for(const x of [...a.mez._actions])if(x!==b)x.stop()
  b.stopFading().setEffectiveWeight(1);b.paused=true
  const lienzo=document.createElement('canvas'),c=lienzo.getContext('2d')
  const an=Math.round(tam*(detalle?1:.73)),alto=tam+25
  lienzo.width=an*3;lienzo.height=alto*2
  c.fillStyle='#242424';c.fillRect(0,0,lienzo.width,lienzo.height)
  c.fillStyle='#fff';c.font='16px sans-serif'
  const huesos=[]
  r.traverse(o=>{if(o.isBone)huesos.push(o)})
  const mano=s=>huesos.find(o=>o.name.endsWith(s+'_Hand')||o.name.endsWith(s+' Hand'))
  const objeto=/^(beber|llamar_por_telefono|sacar_la_radio|usar_la_linterna)$/.test(n)
  const angulos=({beber:[1.25,-.68],llamar_por_telefono:[1.45,.24],sacar_la_radio:[2.38,.25],brazos_cruzados:[.87,-.92],aplaudir:[.4,-1.32]})[n]||(/^(hablar|pedir|indicar)/.test(n)?[2.32,-1.13]:[.68,-.68])
  for(let j=0;j<6;j++){
    const u=t[detalle?j%3:j],g=detalle?angulos[+(j>=3)]:[.16,1.18,.25,-.76,.7,.04][j]
    a.espera=0;b.paused=true
    b.time=Math.min(Math.round(u*60)/60,a.biblio.clip.duration-.001)
    r.rotation.y=g;const instante=b.time;visor.avanza(.12);r.updateMatrixWorld(true)
    if(b.time!==instante)throw Error(`El visor adelantó ${n} a ${b.time}`)
    const puntos=(detalle===2?[huesos.find(o=>/Head$/.test(o.name))]:detalle?(objeto?[a.biblio.cosas[0]]:[mano('R'),mano('L')]):huesos).map(o=>o.getWorldPosition(o.position.clone()))
    const centro=r.position.clone(),medida=[]
    for(const eje of ['x','y','z']){
      const valores=puntos.map(p=>p[eje]),min=Math.min(...valores),max=Math.max(...valores)
      centro[eje]=(min+max)/2;medida.push(max-min)
    }
    const altoCamara=detalle?Math.max(.365,medida[1]+.44,medida[0]+.44):Math.max(medida[1]+.42,(medida[0]+.32)/.73)
    visor.mira(centro,altoCamara);visor.pinta()
    const h=src.height,w=h*an/tam,x=j%3*an,y=Math.floor(j/3)*alto
    c.fillText(nombre+' · '+n+' · '+u+' s',x+6,y+18)
    c.drawImage(src,(src.width-w)/2,0,w,h,x,y+25,an-2,tam)
  }
  r.rotation.y=0
  const copia=document.createElement('canvas')
  copia.width=detalle?696:540;copia.height=Math.round(lienzo.height*copia.width/lienzo.width)
  copia.getContext('2d').drawImage(lienzo,0,0,copia.width,copia.height)
  return [...[lienzo,copia].map(o=>o.toDataURL('image/jpeg',.92).split(',')[1]),{}]
}
