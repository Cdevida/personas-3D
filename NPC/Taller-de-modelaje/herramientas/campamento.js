// Cada captura pasa por la misma adaptación y las mismas correcciones de manga que el visor.
const espera=()=>new Promise(r=>setTimeout(r,150))
const boton=[...document.querySelectorAll('#gente button')].find(x=>x.querySelector('span')?.firstChild?.textContent===nombre)
if(!boton)throw Error('Falta el personaje '+nombre)
if(visor.actores()[0]?.f.nombre!==nombre)boton.click()
for(let i=0;i<100&&visor.actores()[0]?.f.nombre!==nombre;i++)await espera()
const a=visor.actores()[0]
if(a.f.nombre!==nombre)throw Error('Se ha abierto otra persona')
const w=caja_(4),r=a.raiz
if(visor.estado().luz!=='Estudio'||visor.estado().version!=='LOD0')throw Error('Luz o nivel inesperado')
const pos=re=>{let b;r.traverse(o=>{if(o.isBone&&re.test(o.name))b=o});return b.getWorldPosition(b.position.clone())}
const h=a.alto
for(let i=0;i<30;i++)visor.avanza(1/60)
function vista(g,y,t,x=0){
 r.rotation.y=g;r.updateMatrixWorld(true)
 visor.mira(pos(/Pelvis$/).set(x,y,0),t)
 visor.pinta();marco(w,'')
}
function casco(valor){
 if(a.equipo){a.equipo.estado.casco=!!valor;a.equipo.aplica(a.biblio);return}
 const o=r.getObjectByName('casco')
 if(!o)throw Error('Falta el casco')
 o.scale.setScalar(valor)
 r.getObjectByName('cabello').traverse(m=>{if(m.morphTargetInfluences)m.morphTargetInfluences[0]=valor})
}
if(grupo==='campaña'){
 casco(1)
 for(const g of [0,-1.57,Math.PI,1.57])vista(g,h*.513,h*1.14)
 for(const g of [0,-.8,Math.PI,1.57])vista(g,h-.423,.754,.06*Math.sin(g))
 for(const g of [0,-1.57,.82,Math.PI])vista(g,h-.096,.395,.055*Math.sin(g))
}else if(grupo.startsWith('torso')){
 const y=h*.733
 for(const g of [0,-.68,-Math.PI/2,Math.PI/2])vista(g,y,h*.41)
 if(grupo!=='torso-antes'){
  for(const [n,t] of [['brazos_cruzados',3],['correr',.15],['beber',1.7]]){
   await visor.gesticula(visor.biblio().find(g=>g.n===n))
   if(a.biblio?.clip.name!==n)throw Error(n)
   for(let j=0;j<26;j++)visor.avanza(1/60)
   const b=a.biblio.accion
   b.paused=true;b.time=t
   for(const g of (n==='beber'?[.2,1.35]:[0,-.86,1.57])){
    r.rotation.y=g;visor.avanza(.001);r.updateMatrixWorld(true)
    const p=pos(/Spine2$/)
    p.y+=n==='beber'?.18:0
    visor.mira(p,n==='correr'?1.56:1.04);visor.pinta();marco(w,n.replaceAll('_',' '))
   }
   r.rotation.y=0
  }
 }
}else if(grupo==='retoques'){
 for(const g of [0,.82,1.57,2.1])vista(g,h-.11,.32,.052*Math.sin(g))
 for(const g of [0,.88,-.88,3.14])vista(g,h-.448,.50)
 for(const g of [1.32,1.97,-1.7])vista(g,h-.18,.225,.025*Math.sin(g))
 r.rotation.y=0
 ;[...document.querySelectorAll('#s-gesto button')].find(o=>o.textContent==='Reír').click()
 for(let j=0;j<86;j++)visor.avanza(1/60)
 vista(0,h-.158,.215)
}else if(grupo==='niveles'){
 for(const [nivel,rotulo] of [['LOD1','Media'],['LOD2','Lejos'],['cine','Cine'],['cuerpo','Cuerpo']]){
  ;[...document.querySelectorAll('#s-version button')].find(o=>o.textContent===rotulo).click()
  for(let i=0;i<120&&visor.actores()[0]?.v!==nivel;i++)await espera()
  const actor=visor.actores()[0]
  if(actor?.v!==nivel)throw Error('Nivel no disponible '+nivel)
  for(let i=0;i<28;i++)visor.avanza(1/60)
  for(const [g,y,t] of [[0,.5*h,h*1.1],[Math.PI,h*.5,h*1.1],[-.42,h-.115,.38]]){
   actor.raiz.rotation.y=g
   actor.raiz.updateMatrixWorld(true)
   visor.mira(actor.raiz.position.clone().set(0,y,0),t)
   visor.pinta();marco(w,rotulo)
  }
 }
}else if(grupo==='visor'){
 casco(0)
 for(const g of [0,-.7,-1.57,2.77])vista(g,h-.11,.375,.047*Math.sin(g))
 for(const g of [0,-1.57,Math.PI,1.57])vista(g,h*.51,h*1.12)
 vista(0,h-.409,.714);vista(3.14,h-.409,.714);vista(2.42,h*.55,.56)
 r.rotation.y=0
 ;[...document.querySelectorAll('#s-gesto button')].find(o=>o.textContent==='Reír').click()
 for(let j=0;j<86;j++)visor.avanza(1/60)
 vista(0,h-.104,.34)
}else{
 const lista=grupo==='maniobras'?[['saludo_militar',1.23],['brazos_cruzados',3],['agacharse',4.97],['correr',.15]]:[['beber',1.7],['llamar_por_telefono',2.5],['sacar_la_radio',2.2]]
 for(const [n,t] of lista){
  await visor.gesticula(visor.biblio().find(g=>g.n===n))
  if(a.biblio?.clip.name!==n)throw Error(n)
  for(let i=0;i<25;i++)visor.avanza(1/60)
  const b=a.biblio.accion
  b.paused=true
  const objeto=grupo==='equipo'
  for(const [i,g] of (objeto?[.35,1.42,-.57,2.35]:[.16,1.27,2.89]).entries()){
   b.time=Math.min((objeto&&i===3?.67:t),a.biblio.clip.duration-.02)
   r.rotation.y=(n==='sacar_la_radio'&&i===3)?-.43:g;visor.avanza(.001);r.updateMatrixWorld(true)
   const cerca=objeto&&i!==0, entero=n==='correr'||n==='agacharse'
   if(n==='sacar_la_radio'){
    const fija=r.getObjectByName('radio').visible, mano=a.biblio.cosas[0].visible
    if(fija===mano || (i!==3&&!mano))throw Error('Intercambio de emisora incorrecto en '+b.time)
   }
   const p=cerca?a.biblio.cosas[0].getWorldPosition(r.position.clone()):pos(entero?/Pelvis$/:/Spine2$/)
   if(!cerca)p.y+=entero?.01:n==='saludo_militar'?.24:.12
   visor.mira(p,cerca?.48:entero?2.06:n==='saludo_militar'?1.43:1.04)
   visor.pinta();marco(w,n.replaceAll('_',' ')+' · '+b.time.toFixed(2).replace('.',',')+' s')
  }
  r.rotation.y=0
 }
}
document.body.append(w)
return [nombre,grupo,h]

