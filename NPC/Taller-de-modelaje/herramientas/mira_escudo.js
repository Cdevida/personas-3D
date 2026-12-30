const pulsa=(s,t)=>[...document.querySelectorAll(s+' button')].find(o=>o.textContent.startsWith(t)).click()
if(visor.actores()[0]?.f.nombre!==nombre)pulsa('#gente',nombre)
for(let i=0;i<320&&visor.actores()[0]?.f.nombre!==nombre;i++)await new Promise(r=>setTimeout(r,80))
const a=visor.actores()[0],r=a.raiz,b=a.uip.huesos,e=r.getObjectByName('escudo')
if(a.f.nombre!==nombre||a.v!=='LOD0')throw Error('Modelo incorrecto')
pulsa('#luces','Estudio')
const datos={},w=caja_(4),sit=o=>o.getWorldPosition(o.position.clone())
const centro=()=>e.localToWorld(e.position.clone().set(.15,-.134,-.076))
function toma(texto,ang,alto,p,al=680){
 r.updateMatrixWorld(true)
 const cam=visor.camara();cam.fov=alto>1?23:29;cam.updateProjectionMatrix()
 cam.position.set(Math.sin(ang),0,Math.cos(ang)).multiplyScalar(alto/2/Math.tan(cam.fov*Math.PI/360)).add(p)
 cam.lookAt(p);cam.updateMatrixWorld(true);visor.pinta()
 const src=document.querySelector('#lienzo canvas'),c=document.createElement('canvas'),d=document.createElement('div')
 c.width=658;c.height=al
 const ancho=src.height*c.width/c.height
 c.getContext('2d').drawImage(src,(src.width-ancho)/2,0,ancho,src.height,0,0,c.width,c.height)
 d.append(c,texto);w.append(d)
}
function mide(t){
 r.updateMatrixWorld(true)
 const c=sit(b[35]),u=sit(b[34]).sub(c),v=sit(b[36]).sub(c)
 const centroMano=b[36].localToWorld(e.position.clone().fromArray(a.uip.d.palmas[1].c))
 const p=e.worldToLocal(centroMano)
 const puntos=[]
 e.traverse(o=>{if(o.isMesh){let x=o.geometry.attributes.position
 for(let i=0;i<x.count;i++)puntos.push(o.localToWorld(p.clone().fromBufferAttribute(x,i)).y)}})
 datos[t]={codo:Math.round(180-u.angleTo(v)*180/Math.PI),palma:p.toArray(),suelo:Math.min(...puntos),tope:Math.max(...puntos),rodilla:sit(b[30]).y,barbilla:a.barbilla,menton:sit(b[5]).y+a.barbilla-a.uip.d.r[5].p[1],hombro:sit(b[34]).toArray(),muneca:sit(b[36]).toArray(),asa:sit(e).toArray(),eje:centro().x}
}
const cuerpo=()=>sit(a.pelvis).setY(a.alto*.515)
for(let i=0;i<76;i++)visor.avanza(1/60)
mide('apoyo')
toma('Apoyo · '+nombre,0,2.1,cuerpo())
toma('Perfil',1.57,2.1,cuerpo())
toma('Borde superior',.4,.42,sit(b[36]))
toma('Palma',1.4,.40,sit(b[36]))
for(const [g,t] of [['en_formacion',.6],['andar',.32],['correr',.24],['agacharse',1.63]]){
 await visor.gesticula(visor.biblio().find(o=>o.n===g))
 const ac=a.biblio.accion
 for(const x of [...a.mez._actions])if(x!==ac)x.stop()
 ac.stopFading().setEffectiveWeight(1);ac.paused=true;a.espera=0
 for(let i=0;i<76;i++){ac.time=t;visor.avanza(1/60)}
 mide(g)
 toma(g.replaceAll('_',' '),0,2.13,cuerpo())
 if(g==='en_formacion'){
 toma('Asa y abrazadera',-2.22,.55,sit(e))
 toma('Banda y fijaciones',.08,1.22,centro())
 }
 if(g==='correr'||g==='agacharse')toma('Perfil',1.45,2.25,cuerpo())
}
document.body.append(w);return datos
