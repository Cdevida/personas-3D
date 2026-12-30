// Ejecutar con captura.mjs y las ayudas de laminas.js. Las cajas sólo existen aquí.
export async function pruebaEquipo(modo,nombre='Iago'){
const espera=()=>new Promise(r=>setTimeout(r,80))
const pulsa=(s,t)=>[...document.querySelectorAll(s+' button')].find(o=>o.textContent.startsWith(t)).click()
const elige=async n=>{pulsa('#gente',n);for(let i=0;i<200&&visor.actores()[0].f.nombre!==n;i++)await espera();return visor.actores()[0]}
const a=await elige(nombre),r=a.raiz,w=caja_(3)
const hueso=re=>{let b;r.traverse(o=>{if(o.isBone&&re.test(o.name))b=o});return b}
const pos=re=>{const b=hueso(re);return b.getWorldPosition(b.position.clone())}
function toma(t,angulo,alto,re,dy=0){
 r.rotation.y=angulo;r.updateMatrixWorld(true)
 const p=pos(re);p.y+=dy
 visor.mira(p,alto);visor.pinta();marco(w,t)
}
async function gesto(n){
 await visor.gesticula(visor.biblio().find(o=>o.n===n))
 if(a.biblio?.clip.name!==n)throw Error(n)
 const b=a.biblio.accion
 for(const x of [...a.mez._actions])if(x!==b)x.stop()
 b.stopFading().setEffectiveWeight(1)
 return t=>{b.time=t;b.paused=true;a.espera=0;visor.avanza(.016)}
}
if(modo==='botones'){
const verifica=(a,esperado)=>{
 const casco=a.raiz.getObjectByName('casco')
 if(casco.visible!==esperado||!casco.scale.x)throw Error('Casco')
 let total=0
 a.raiz.getObjectByName('cabello').traverse(o=>{
  const i=o.morphTargetDictionary?.corr_casco
  if(i==null)return
  total++
  if(o.morphTargetInfluences[i]!==Number(esperado))throw Error('Pelo')
 })
 if(!total)throw Error('Falta la forma de pelo')
}
const control=(nombre)=>pulsa('#s-equipo',nombre)
visor.avanza(.01);verifica(a,true);toma('Iago · equipo completo',.35,.67,/Head$/,-.08)
for(const n of ['Casco','Gafas','Guantes'])control(n)
const paso=await gesto('saludo_militar')
paso(1);verifica(a,false)
toma('Iago · sin equipo',.5,.7,/Head$/,-.08)
for(const n of ['Casco','Gafas','Guantes'])control(n)
paso(1.02);verifica(a,true)
toma('Iago · mismo saludo con casco',.5,.7,/Head$/,-.08)
const p=await elige('Pilar')
if([...document.querySelectorAll('#s-equipo button')].some(b=>b.textContent==='Gafas'))throw Error('Gafas')
for(const [i,t] of ['Pilar · con casco','Pilar · pelo libre','Pilar · pelo recogido'].entries()){
 if(i)control('Casco')
 visor.avanza(.02);verifica(p,i!==1)
 const b=p.vivo.h.cabeza.o
 p.raiz.rotation.y=i?2.45:.38
 visor.mira(b.getWorldPosition(b.position.clone()),.58);visor.pinta();marco(w,t)
}
control('Casco')
pulsa('#gente','Todos juntos')
for(let i=0;i<500&&visor.actores().length<2;i++)await espera()
const l=visor.actores().filter(a=>['Pilar','Iago'].includes(a.f.nombre))
if(l.length!==2)throw Error('Falta alguien')
for(const i of [0,1,2]){
 if(i)control('Casco')
 visor.avanza(.02)
 for(const x of l)verifica(x,i===0?x.f.nombre==='Iago':i===1)
 const b=l[0].vivo.h.cabeza.o
 visor.mira(b.getWorldPosition(b.position.clone()),.72)
 visor.pinta();marco(w,'Todos juntos · '+l[0].f.nombre+' · '+['estado conservado','cascos puestos','cascos quitados'][i])
}
document.body.append(w)
}
if(modo==='espalda'){
for(const n of ['Manos a la espalda','Firme, manos atrás']){
 pulsa('#s-gesto',n)
 const b=a.mez._actions.find(x=>x.isRunning())
 b.paused=true
 for(const [t,g] of [[.85,2.13],[1.45,3.14],[1.79,-2.14]]){
  b.time=t;visor.avanza(.01);toma(n+' '+t,g,.84,/Pelvis$/,.1)
 }
}
const paso=await gesto('sacar_la_radio')
for(const [t,g] of [[8.9,.45],[9.33,.68],[10.45,-.35]]){paso(t);toma('Devolver la radio · '+t,g,.82,/Spine2$/,.06)}
document.body.append(w)
}
if(modo==='radio'){
const paso=await gesto('sacar_la_radio')
for(let i=0;i<631;i++){
 paso(i/60)
 const radio=r.getObjectByName('radio'),movil=a.biblio.cosas[0]
 if(radio.visible===movil.visible)throw Error('Visibilidad '+i)
 if([0,65,70,95,172,522,548,558,580].includes(i)){
  r.rotation.y=i===172?1.32:i>500?-.52:.16
  r.updateMatrixWorld(true)
  const p=(radio.visible?radio:movil).getWorldPosition(r.position.clone())
  if(radio.visible)p.y-=.057
  visor.mira(p,.51);visor.pinta()
  marco(w,a.f.nombre+' · '+(i/60).toFixed(2)+' s')
 }
}
document.body.append(w)
}
if(modo==='cajas'){
const T=await import('three'),{montaEquipo}=await import('../equipo.js')
function prueba(nombre,padre,p,q,medidas,centro){
 const o=new T.Group();o.name=nombre;padre.add(o);o.position.fromArray(p);o.quaternion.fromArray(q)
 const caja=new T.Mesh(new T.BoxGeometry(...medidas),new T.MeshStandardMaterial({color:0x84b9d1,transparent:true,opacity:.48}))
 caja.position.fromArray(centro);o.add(caja)
 return o
}
const cristal=prueba('visera',hueso(/Head$/),[.109,.0026,0],[-.53647,-.46065,-.53647,.46065],[.244,.15,.01],[0,-.073,.155])
for(const lado of [-1,1]){const patilla=new T.Mesh(new T.BoxGeometry(.012,.018,.155),new T.MeshStandardMaterial({color:0x303a41}));patilla.position.set(lado*.122,0,.077);cristal.add(patilla)}
const tabla=prueba('escudo',hueso(/L[ _]Forearm$/),[.138,-.04,.045],[-.383,.263,-.643,-.609],[.03,.96,.486],[.11,-.02,0])
a.equipo=montaEquipo(r,'Caja')
pulsa('#aspecto','Color')
for(const n of ['bajar_la_visera','subir_la_visera']){
 const paso=await gesto(n)
 for(const t of [.18,.83,1.52]){paso(t);toma(n+' '+t,.82,.77,/Head$/)}
}
for(const n of ['avanzar_con_escudo','empujar_con_el_escudo','golpear_el_escudo_con_la_porra']){
 const paso=await gesto(n);paso(n.startsWith('empujar')?1.2:.6);toma(n,.65,2.1,/Pelvis$/)
}
for(const t of ['Visera','Escudo']){
 pulsa('#s-equipo',t)
 if((t==='Visera'?cristal:tabla).visible)throw Error(t)
}
document.body.append(w)
}
}
