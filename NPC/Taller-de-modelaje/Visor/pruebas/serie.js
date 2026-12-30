// Congela la acción sin fundido para fotografiar incluso el fotograma cero.
window.serie=async function(lista,tam,nombre){
  nombre=lista[0].modelo??nombre
  const giros={},lienzo=document.createElement('canvas'),c=lienzo.getContext('2d'),src=document.querySelector('#lienzo canvas')
  const columnas=lista[0].contacto?6:lista.length>4?3:1,an=Math.round(tam*.72),alto=tam+22
  lienzo.width=columnas*an*3;lienzo.height=alto*Math.ceil(lista.length/columnas)
  c.fillStyle='#242424';c.fillRect(0,0,lienzo.width,lienzo.height)
  c.fillStyle='#fff';c.font='15px sans-serif'
  if(visor.actores()[0]?.f.nombre!==nombre){
    const boton=[...document.querySelectorAll('#gente button')].find(o=>o.textContent.startsWith(nombre))
    boton.click()
    for(let i=0;i<200&&visor.actores()[0]?.f.nombre!==nombre;i++)await new Promise(r=>setTimeout(r,60))
  }
  const a=visor.actores()[0],r=a.raiz
  if(a.f.nombre!==nombre)throw Error(a.f.nombre)
  for(const [k,{n,t,vistas}] of lista.entries()){
    await visor.gesticula(visor.biblio().find(g=>g.n===n))
    if(a.biblio?.clip.name!==n)throw Error(n)
    const b=a.biblio.accion
    if(!window.poses){
      giros[n]=[]
      for(const pista of a.biblio.clip.tracks){
        if(!pista.name.endsWith('quaternion'))continue
        const q=pista.values
        for(let i=4;i<q.length;i+=4){
          const ang=360/Math.PI*Math.acos(Math.min(1,Math.abs(q[i]*q[i-4]+q[i+1]*q[i-3]+q[i+2]*q[i-2]+q[i+3]*q[i-1])))
          if(ang>35)giros[n].push([i/4,pista.name.split('.')[0],Math.round(ang)])
        }
      }
    }
    for(const x of [...a.mez._actions])if(x!==b)x.stop()
    b.stopFading().setEffectiveWeight(1);b.paused=true
    const x=k%columnas*an*3,y=Math.floor(k/columnas)*alto
    c.fillText(n+'   '+t.join(' / '),x+4,y+17,3*an-10)
    for(const [j,tiempo] of t.entries()){
      b.time=Math.fround(window.poses?j/60:Math.min(Math.round(tiempo*60)/60,a.biblio.clip.duration-.001))
      r.rotation.y=vistas?.[j]??[.35,-.84,.12][j]
      visor.avanza(0);r.updateMatrixWorld(true)
      const puntos=[]
      r.traverse(o=>{if(o.isBone)puntos.push(o.getWorldPosition(o.position.clone()))})
      const centro=r.position.clone(),medida=[]
      for(const eje of ['x','y','z']){
        const valores=puntos.map(p=>p[eje]),min=Math.min(...valores),max=Math.max(...valores)
        centro[eje]=(min+max)/2;medida.push(max-min)
      }
      visor.mira(centro,Math.max(medida[1]+.45,(medida[0]+.32)/.72))
      visor.pinta()
      const h=src.height,w=h*.72
      c.drawImage(src,(src.width-w)/2,0,w,h,x+j*an,y+22,an-2,tam)
    }
    r.rotation.y=0
  }
  const copia=document.createElement('canvas')
  copia.width=Math.min(lienzo.width,lista[0].contacto?1764:990);copia.height=Math.round(lienzo.height*copia.width/lienzo.width)
  copia.getContext('2d').drawImage(lienzo,0,0,copia.width,copia.height)
  return [...[lienzo,copia].map(o=>o.toDataURL('image/jpeg',.92).split(',')[1]),giros]
}
