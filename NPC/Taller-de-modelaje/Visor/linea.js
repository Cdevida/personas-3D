// La fila comparte reloj y apoyos, cada agente conserva su pose y su respiración.
import * as T from 'three'
import {por} from './reposo.js'
import {hombrosDe,mundo,inv,mas,menos,mezcla,suave,uni,entre} from './retoques.js'
const largo=v=>Math.hypot(...v)
const tramo=(t,a,b)=>suave((t-a)/(b-a))
const pulso=(t,a,b,c,d)=>tramo(t,a,b)*(1-tramo(t,c,d))
const paso=.64

// Resolver la rodilla desde el tobillo plantado. Mientras apoya, la traslación
// de la raíz se resta del destino para que la suela no viaje con la cadera.
export function pierna(d,h,w,j,fin,pie){
  const c=w[j].p,delta=menos(fin,c),e=uni(delta),l=largo(delta)
  const A=largo(d.huesos[j+1].t),B=largo(d.huesos[j+2].t)
  const x=(A*A-B*B+l*l)/(2*l),z=[j===6?-.15:.15,0,1]
  const fuera=uni(mas(z,e,-e[2]-e[0]*z[0]))
  const rodilla=mas(mas(c,e,x),fuera,Math.sqrt(Math.max(0,A*A-x*x)))
  function apunta(i,dir){
    return por(entre(uni(menos(w[i+1].p,w[i].p)),uni(dir)),w[i].q)
  }
  const muslo=apunta(j,menos(rodilla,c)),tibia=apunta(j+1,menos(fin,rodilla))
  h[j].quaternion.fromArray(por(inv(w[d.huesos[j].padre].q),muslo))
  h[j+1].quaternion.fromArray(por(inv(muslo),tibia))
  h[j+2].quaternion.fromArray(por(inv(tibia),pie))
}

function prepara(a,m,i,destuerce){
  const {huesos:h,d}=a.uip,base=mundo(d,m.q,m.pelvis,0,32)
  const capitan=a.f.nombre==='Alvaro',desfase=capitan?0:[.04,-.05,.08,-.03,.01,-.08,.06,-.02,.03][i]
  const q=h.map(()=>new Float32Array(4)),p=new Float32Array(3)
  const ritmo=.71+.03*i
  if(capitan)a.raiz.rotation.y=-.54
  return (reloj,fase,t,avance,recogida)=>{
    a.uip.restaura()
    const u=(reloj*60*ritmo+i*39)%(m.n-1),k=Math.floor(u),f=u-k
    for(let j=0;j<h.length;j++){
      const v=m.q[j]
      q[j].set(mezcla(v.subarray(4*k,4*k+4),v.subarray(4*k+4,4*k+8),f))
      h[j].quaternion.fromArray(q[j])
    }
    const s=capitan?0:avance+desfase*Math.sin(Math.PI*avance)**2
    const mov=Math.sin(Math.PI*s)**2
    const z=.27*s
    a.raiz.position.z=capitan?-1.35:z
    for(let j=0;j<3;j++)p[j]=m.pelvis[3*k+j]*(1-f)+m.pelvis[3*k+3+j]*f
    p[0]=p[0]*.49+.035*Math.sin(Math.PI*s)
    p[1]-=capitan?-.002:.028+.019*mov
    a.pelvis.position.fromArray(p)
    const w=mundo(d,q,p,0,32)
    for(const j of [6,29]){
      const izq=j===29,n=izq?1:0
      const vuelo=tramo(s,n+.06,n+.94)+tramo(s,n+2.06,n+2.94)
      const pie=base[j+2],x=pie.p[0],y=pie.p[1]+.077*Math.abs(Math.sin(Math.PI*vuelo))
      pierna(d,h,w,j,[x,y,(izq?.135:-.135)+.54*vuelo-z-.04],pie.q)
    }
    const b=t+desfase,visera=fase==='Viseras'||fase==='Rearme'
    const toca=visera&&!capitan?pulso(b,.12,.76,1.43,2.1):0
    const bajar=tramo(b,.77,1.42)
    a.equipo.estado.apertura=capitan||fase==='Formación'||fase==='Orden'||fase==='Alto'&&!avance?1:
      fase==='Viseras'?1-bajar:fase==='Rearme'?bajar:0
    a.equipo.aplica()
    const manda=fase==='Orden'?pulso(t,0,.62,1.06,1.58):0
    const alto=fase==='Alto'?pulso(t,0,.55,1.04,1.6):0
    const golpe=fase==='Golpes'?pulso(b,.11,.73,.75,1.16)+pulso(b,1.16,1.67,1.7,2.31):0
    h[5].rotateY(capitan?.045*Math.sin(reloj*1.1):.05*Math.sin(u*.027))
    h[5].rotateX(.09*toca+.045*golpe)
    for(const {o} of a.vivo.m){
      const k=o.morphTargetDictionary.parpadeo
      if(k!=null)o.morphTargetInfluences[k]=pulso(u,46,49,50,54)
    }
    a.uip.aplica({recogida,capitan,manda,alto,toca,golpe,empuje:.023*mov})
    destuerce(a)
  }
}

export async function creaLinea(gente,trae,suelta,pide,destuerce,r,ambiente,panel,boton,salir){
  const escena=new T.Scene(),cam=new T.PerspectiveCamera(29,1,.05,60)
  escena.environment=ambiente
  escena.environmentIntensity=.77
  escena.background=new T.Color(0x9caab5)
  const sol=new T.DirectionalLight(0xfff1de,2.1)
  sol.position.set(-4,6,3)
  escena.add(sol,new T.HemisphereLight(0xd7e9ff,0xd3c6b7,.95))
  const suelo=new T.Mesh(new T.PlaneGeometry(120,120),new T.MeshStandardMaterial({color:0x888d91,roughness:1}))
  suelo.rotation.x=-Math.PI/2
  escena.add(suelo)
  const lienzo=document.createElement('canvas')
  lienzo.width=lienzo.height=128
  const ctx=lienzo.getContext('2d'),g=ctx.createRadialGradient(64,64,0,64,64,64)
  g.addColorStop(0,'#000b');g.addColorStop(1,'#0000')
  ctx.fillStyle=g;ctx.fillRect(0,0,128,128)
  const sombra=new T.Mesh(new T.PlaneGeometry(1.09,1.36),new T.MeshBasicMaterial({map:new T.CanvasTexture(lienzo),transparent:true,depthWrite:false}))
  sombra.rotation.x=-Math.PI/2;sombra.position.y=.003
  const actores=[],poses=[],clips=new Map()
  function libera(){
    actores.forEach(suelta)
    sombra.material.map.dispose()
    for(const o of [suelo,sombra]){o.geometry.dispose();o.material.dispose()}
    panel.replaceChildren()
  }
  const lista=gente.filter(f=>f.oficio==='UIP'&&f.versiones.LOD1)
  const busca=nombre=>lista.find(f=>f.nombre===nombre)
  const fila=['Asier','Maialen','Fabian','Almudena','Sebastian','Araceli','Genaro','Begona'].map(busca).filter(Boolean)
  const puestos=fila.map((f,i)=>({f,x:.38+(i-(fila.length-1)/2)*.75,z:0}))
  if(busca('Covadonga'))puestos.push({f:busca('Covadonga'),x:.38,z:-1.55})
  puestos.push({f:busca('Alvaro'),x:3.47,z:0})
  try{
    for(const [i,{f,x,z}] of puestos.entries()){
      const a=await trae(f,'LOD1',x,'fila-'+i)
      actores.push(a)
      const v=f.versiones.LOD1,url=v.url+'?'+v.fecha
      if(!clips.has(url))clips.set(url,await pide({url,nombre:'en_formacion',sexo:a.raiz.userData.sexo==='M'?'m':'h',hombros:hombrosDe(a.raiz.userData.sexo,a.raiz.userData.percha)}))
      const pose=prepara(a,clips.get(url),i,destuerce)
      // Situar el relevo a la misma distancia de la fila durante el avance y el regreso.
      poses.push(z?(...tiempo)=>{pose(...tiempo);a.raiz.position.z+=z}:pose)
      a.raiz.add(sombra.clone())
      escena.add(a.raiz)
    }
  }catch(e){libera();throw e}

  const fases=['Formación','Orden','Viseras','Avance','Resistencia','Golpes','Alto','Regreso','Rearme']
  const duracion=[4.8,1.7,2.25,4*paso,1.5,2.45,1.7,4*paso,2.25]
  let recogida=0,redibuja=true,reloj=0,id=0,t=0,pasos=4,pausa=false,angulo='Frente',orden=''
  const estado=document.createElement('h2'),vistas=document.createElement('div')
  const detener=boton('Pausa',false,()=>{pausa=!pausa;detener.textContent=pausa?'Continuar':'Pausa';detener.setAttribute('aria-pressed',pausa)})
  function manda(n){
    if(pausa)detener.click()
    if(n==='alto'&&id>=6||n==='avance'&&id>0&&id<4)return
    orden=n
  }
  const camaras=['Frente','Lado','Desde el capitán','Detrás']
  function vista(n){
    angulo=n;redibuja=true
    for(const b of vistas.children)b.setAttribute('aria-pressed',b.textContent===n)
  }
  vistas.append(...camaras.map(n=>boton(n,n===angulo,()=>vista(n))))
  panel.replaceChildren(estado,detener,boton('Ordenar avance',false,()=>manda('avance')),boton('Ordenar alto',false,()=>manda('alto')),vistas,boton('Volver al visor',false,salir))
  function cambia(j){
    id=j;t=0
    if(id===0)pasos=4
    if(id===1&&orden==='avance'||id===6&&orden==='alto')orden=''
  }
  function avanza(dt){
    if(pausa)return
    reloj+=dt;t+=dt
    if(id===0){
      const levantar=t>3.32||orden==='avance'||orden==='alto'
      recogida=T.MathUtils.clamp(recogida+(levantar?dt:-dt)/1.2,0,1)
      if(orden==='avance'&&recogida===1)cambia(1)
    }else recogida=1
    if(orden==='alto'){
      if(id===4)cambia(6)
      if(id===0&&recogida===1){pasos=0;cambia(6)}
      if(id===3&&pasos===4)pasos=Math.min(4,Math.ceil(t/paso))
    }
    duracion[3]=duracion[7]=pasos*paso
    while(t>=duracion[id]){
      const resto=t-duracion[id]
      cambia(orden==='alto'&&id===3?6:id===6&&!pasos?0:(id+1)%fases.length)
      t=resto
    }
    const s=id<3?0:id===3?t/paso:id<7?pasos:id===7?pasos-t/paso:0
    if(estado.textContent!==fases[id])estado.textContent=fases[id]
    for(const pose of poses)pose(reloj,fases[id],t,s,recogida)
  }
  function dibuja(){
    const a=cam.aspect=r.domElement.clientWidth/r.domElement.clientHeight
    const z=actores[0].raiz.position.z
    const lejos=Math.max(4.5,12.7/a)
    cam.fov=29
    if(angulo==='Desde el capitán'){
      cam.position.set(3.05,2.03,-1.34)
      cam.fov=Math.max(62,Math.atan(.98/a)*360/Math.PI)
      cam.lookAt(1.03,1,z+.24)
    }else if(angulo==='Lado'){
      cam.position.set(-Math.max(6.1,6.1/a),2.02,3.8/a+.5)
      cam.lookAt(-.6,.96,.29)
    }else{
      const atras=angulo==='Detrás'
      cam.position.set(.53,2.18,atras?-1.57-lejos:1.15+lejos)
      cam.lookAt(.53,.96,atras?-1.35:.65)
    }
    cam.updateProjectionMatrix()
    r.render(escena,cam)
  }
  avanza(0)
  function cuadro(dt,forzar){
    if(pausa&&!forzar&&!redibuja)return
    avanza(dt);dibuja();redibuja=false
  }
  return {actores,avanza,dibuja,vista,libera,cam,escena,cuadro}
}
