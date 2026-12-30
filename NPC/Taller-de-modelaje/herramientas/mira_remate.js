const pulsa=(s,t)=>[...document.querySelectorAll(s+' button')].find(o=>o.textContent.startsWith(t)).click()
if(visor.actores()[0]?.f.nombre!==nombre)pulsa('#gente',nombre)
for(let i=0;i<320&&visor.actores()[0]?.f.nombre!==nombre;i++)await new Promise(r=>setTimeout(r,80))
const a=visor.actores()[0],r=a.raiz,b=a.uip.huesos,w=caja_(4)
if(a.f.nombre!==nombre||a.v!==nivel){
 if(a.f.nombre!==nombre)throw Error('Persona incorrecta')
 pulsa('#s-version',nivel==='LOD1'?'Media':'Lejos')
 for(let i=0;i<320&&visor.actores()[0]?.v!==nivel;i++)await new Promise(r=>setTimeout(r,80))
}
const actor=visor.actores()[0],cabeza=actor.uip.huesos[5],casco=actor.equipo.piezas.get('casco')
pulsa('#luces','Estudio')
pulsa('#s-equipo','Escudo')
function toma(texto,ang,alto=.51){
 actor.raiz.updateMatrixWorld(true)
 const p=cabeza.getWorldPosition(actor.raiz.position.clone()),cam=visor.camara()
 p.y+=.035
 cam.position.set(Math.sin(ang),.057,Math.cos(ang)).normalize().multiplyScalar(alto/2/Math.tan(cam.fov*Math.PI/360)).add(p)
 cam.lookAt(p);cam.updateMatrixWorld(true);visor.pinta()
 marco(w,texto)
}
function serie(t){for(const g of [Math.PI,2.31,1.57,.48])toma(t,g)}
for(let i=0;i<20;i++)visor.avanza(1/60)
serie('Reposo')
await visor.gesticula(visor.biblio().find(o=>o.n==='saludo_militar'))
const ac=actor.biblio.accion
for(const x of [...actor.mez._actions])if(x!==ac)x.stop()
ac.stopFading().setEffectiveWeight(1);ac.paused=true;actor.espera=0
ac.time=1.1;visor.avanza(1/60)
serie('Saludo')
pulsa('#s-gesto','Reposo')
for(let i=0;i<45;i++)visor.avanza(1/60)
const q=cabeza.quaternion.clone()
for(const lado of [-1,1]){
 cabeza.quaternion.copy(q);cabeza.updateWorldMatrix(true,false);cabeza.rotateOnAxis(cabeza.position.clone().set(0,1,0).applyQuaternion(cabeza.getWorldQuaternion(q.clone()).invert()),lado*.83)
 toma('Giro de cabeza',Math.PI);toma('Giro de cabeza',lado*.8)
}
cabeza.quaternion.copy(q)
pulsa('#s-equipo','Casco')
for(let i=0;i<18;i++)visor.avanza(1/60)
serie('Sin casco')
document.body.append(w);return [actor.f.nombre,actor.v,casco.formas.map(([m,i])=>m.morphTargetInfluences[i])]
