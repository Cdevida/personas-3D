// Lámina de tres poses y tres detalles. Las vistas del centro comparten el instante de mayor riesgo.
window.resto=async function([f],tam){
  const {n,modelo,t,zona,vistas}=f
  if(visor.actores()[0]?.f.nombre!==modelo){
    const boton=[...document.querySelectorAll('#gente button')].find(o=>o.textContent.startsWith(modelo))
    if(!boton)throw Error(modelo)
    boton.click()
    for(let i=0;i<200&&visor.actores()[0]?.f.nombre!==modelo;i++)await new Promise(r=>setTimeout(r,60))
  }
  const a=visor.actores()[0],r=a.raiz
  if(a.f.nombre!==modelo)throw Error(modelo)
  if(!!r.userData.percha!==(modelo!=='Claudia'))throw Error('Percha inesperada en '+modelo)
  if(f.encuadre){
    document.querySelectorAll('#g-mandos button')[1].click()
    document.querySelector('#vistas button').click()
  }
  const g=visor.biblio().find(o=>o.n===n)
  await visor.gesticula(g)
  if(a.biblio?.clip.name!==n)throw Error(n)
  if(n==='sacar_la_radio'&&r.getObjectByName('radio')?.userData.hueso!==3){
    const original=r.getObjectByName('radio')
    if(modelo!=='Claudia'&&!original)throw Error('Falta la radio de '+modelo)
    if(original?.visible)throw Error('Radio duplicada en '+modelo)
    a.radio(false)
    if(original&&!original.visible)throw Error('No se restauró la radio de '+modelo)
    a.radio(true)
  }
  const b=a.biblio.accion
  for(const x of [...a.mez._actions])if(x!==b)x.stop()
  b.stopFading().setEffectiveWeight(1)
  if(f.encuadre)return pruebaCamara(f,a,b,tam)
  const huesos=[],src=document.querySelector('#lienzo canvas')
  r.traverse(o=>{if(o.isBone)huesos.push(o)})
  const busca=fin=>huesos.find(o=>o.name.replaceAll(' ','_').endsWith(fin))
  const lienzo=document.createElement('canvas'),c=lienzo.getContext('2d')
  const an=Math.round(.88*tam),alto=tam+28
  lienzo.width=an*3;lienzo.height=2*alto
  c.fillStyle='#25262a';c.fillRect(0,0,lienzo.width,lienzo.height)
  c.fillStyle='white';c.font='17px sans-serif'
  const tomas=[]
  for(let j=0;j<6;j++){
    const u=t[j%3],detalle=j>=3
    a.espera=0;b.paused=true;b.time=Math.min(Math.round(u*60)/60,a.biblio.clip.duration-.001)
    const instante=b.time
    r.rotation.y=vistas[j];visor.avanza(.08);r.updateMatrixWorld(true)
    if(n==="sacar_la_radio"&&r.getObjectByName("radio")?.visible===a.biblio.cosas[0].visible)throw Error("Falta o sobra una radio")
    for(const [i,cosa] of a.biblio.cosas.entries()){
      if(!cosa.getObjectByName('equipo_en_mano_'+i))continue
      const original=r.getObjectByName(n==='usar_la_porra'?'porra':'pistola_en_funda')
      if(original.visible===cosa.visible)throw Error('Equipo duplicado o ausente en '+n)
    }
    if(instante!==b.time)throw Error('La pista ha avanzado')
    const puntos=(detalle?zona.map(busca):huesos).map(o=>o.getWorldPosition(o.position.clone()))
    if(n==='manejar_robot'&&j===1)puntos.push(a.biblio.cosas[1].getWorldPosition(r.position.clone()))
    const centro=r.position.clone(),medida=[]
    for(const eje of ['x','y','z']){
      const valores=puntos.map(p=>p[eje]),min=Math.min(...valores),max=Math.max(...valores)
      centro[eje]=(min+max)/2;medida.push(max-min)
    }
    const margen=detalle?.435:.45
    const campo=Math.max(medida[1]+margen,(medida[0]+margen)/.88)
    visor.mira(centro,campo);visor.pinta()
    const h=src.height,w=h*an/tam,x=j%3*an,y=Math.floor(j/3)*alto
    c.fillText(modelo+' · '+g.t+' · '+instante.toFixed(2)+' s',x+6,y+20)
    c.drawImage(src,(src.width-w)/2,0,w,h,x,y+28,an-2,tam)
    tomas.push(f.contacto&&j<3?await holgura(a):[instante,vistas[j],campo])
  }
  r.rotation.y=0
  const copia=document.createElement('canvas')
  copia.width=420;copia.height=Math.round(lienzo.height*copia.width/lienzo.width)
  copia.getContext('2d').drawImage(lienzo,0,0,copia.width,copia.height)
  return [...[lienzo,copia].map(o=>o.toDataURL('image/jpeg',.92).split(',')[1]),tomas]
}

// Captura el lienzo real sin recentrar ni cambiar el tamaño de la cámara.
async function pruebaCamara(f,a,b,tam){
  const src=document.querySelector('#lienzo canvas'),l=document.createElement('canvas'),c=l.getContext('2d')
  const h=tam,w=Math.round(h*src.width/src.height),resultados=[]
  l.width=3*w;l.height=2*(h+30)
  c.fillStyle='#25262a';c.fillRect(0,0,l.width,l.height);c.fillStyle='white';c.font='18px sans-serif'
  b.stopFading().setEffectiveWeight(1);b.paused=true
  const cam=visor.camara?.(),inicial=cam?.position.clone().sub(visor.centro())
  for(let j=0;j<6;j++){
    a.espera=0
    b.time=f.t[j]*Math.max(0,b.getClip().duration-1/60)
    visor.avanza(0);visor.pinta()
    const x=(j%3)*w,y=Math.floor(j/3)*(h+30)
    c.fillText(f.modelo+' · '+f.n+' · '+b.time.toFixed(2)+' s',x+8,y+21)
    c.drawImage(src,x,y+30,w-1,h)
    if(cam){
      const proyecta=o=>o.getWorldPosition(cam.position.clone()).project(cam).toArray()
      const punto=a.vivo.h.cabeza.o.getWorldPosition(cam.position.clone())
      punto.y+=.15
      const mate=[]
      a.biblio.cosas.forEach(o=>o.traverse(m=>{if(m.isMesh)mate.push(m.material.opacity)}))
      resultados.push({t:b.time,pelvis:proyecta(a.pelvis),cabeza:punto.project(cam).y,centro:visor.centro().toArray(),error:cam.position.clone().sub(visor.centro()).distanceTo(inicial),mate})
    }
  }
  const copia=document.createElement('canvas')
  copia.width=660;copia.height=Math.round(l.height*660/l.width)
  copia.getContext('2d').drawImage(l,0,0,copia.width,copia.height)
  return [...[l,copia].map(o=>o.toDataURL('image/jpeg',.92).split(',')[1]),resultados]
}

// Muestra de piel deformada contra triángulos reales del equipo en el visor.
async function holgura(a){
  const T=await import('three')
  const raiz=a.raiz,mano=[],palma=[],pulgar=[],brazo=[]
  const material={radio:[],funda:[],cinturon:[],pantalon:[]}
  const centro=a.pelvis.getWorldPosition(new T.Vector3())
  const equipo=['radio','pistola_en_funda','funda'].map(n=>raiz.getObjectByName(n))
  raiz.traverseVisible(o=>{
    if(!o.isMesh)return
    let grupo
    for(let n=o;n;n=n.parent)if(equipo.includes(n))grupo=n.name==='radio'?'radio':'funda'
    const tejido=o.material.name
    if(!grupo&&tejido==='plastico2'&&a.f.nombre!=='Claudia')return
    if(!grupo)grupo=({nailon:'cinturon',sarga:'pantalon',cuero2:'cinturon',plastico2:'radio'})[tejido]
    if(!grupo&&!['cuerpo','uña'].includes(tejido))return
    const g=o.geometry,idx=g.index?.array,vertices=[]
    const {position,skinWeight,skinIndex}=g.attributes
    for(let i=0;i<position.count;i++){
      if(!grupo){
        if(!skinWeight)continue
        let j=0
        for(let k=1;k<4;k++)if(skinWeight.getComponent(i,k)>skinWeight.getComponent(i,j))j=k
        const n=o.skeleton.bones[skinIndex.getComponent(i,j)].name
        if(!/R[ _](Hand|Finger|Forearm)/.test(n))continue
        const v=o.getVertexPosition(i,new T.Vector3()).applyMatrix4(o.matrixWorld)
        if(n.endsWith('Forearm'))brazo.push(v)
        else{
          mano.push(v)
          if(n.endsWith('Hand'))palma.push(v)
          if(/Finger0/.test(n))pulgar.push(v)
        }
      }else{
        const v=o.getVertexPosition(i,new T.Vector3()).applyMatrix4(o.matrixWorld)
        vertices.push(v)
      }
    }
    if(!grupo)return
    for(let i=0;i<(idx?.length??position.count);i+=3){
      const [x,y,z]=[0,1,2].map(j=>vertices[idx?idx[i+j]:i+j])
      if(x.y<centro.y-.21||x.y>centro.y+.29)continue
      if(a.f.nombre==='Claudia'&&grupo==='radio'&&Math.abs(position.getX(idx?idx[i]:i)+.1418)>.033)continue
      const t=new T.Triangle(x,y,z),caja=new T.Box3().setFromPoints([x,y,z])
      material[grupo].push({t,caja})
    }
  })
  const punto=new T.Vector3()
  function distancia(vs,ts){
    if(!ts.length||!vs.length)return null
    let m=1
    for(const v of vs)for(const {t,caja} of ts){
      if(caja.distanceToPoint(v)>m)continue
      m=Math.min(m,t.closestPointToPoint(v,punto).distanceTo(v))
    }
    return Math.round(m*10000)/10
  }
  const {radio,funda,cinturon,pantalon}=material
  return {palma:distancia(palma,cinturon),pulgar:distancia(pulgar,cinturon),tela:distancia(mano,pantalon),radio:distancia(mano,radio),funda:distancia(mano,funda),antebrazo:distancia(brazo,[...radio,...funda])}
}
