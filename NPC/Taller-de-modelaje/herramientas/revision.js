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
const h=nombre==='Vera'?1.70:1.85
function toma(g,y,t,x=0,z=0){
 r.rotation.y=g;r.updateMatrixWorld(true)
 const p=pos(/Pelvis$/).set(x,y,z)
 visor.mira(p,t);visor.pinta();marco(w,'')
}
for(let j=0;j<20;j++)visor.avanza(1/60)
const c=h-.104,cin=pos(/Pelvis$/).y
toma(0,c+.014,.366);toma(-1.57,c,.426,-.052);toma(1.57,c,.426,.052);toma(2.92,c,.34)
toma(0,h-.27,.76);toma(-.72,h-.27,.78);toma(0,cin+.03,.665);toma(.44,cin+.058,.48,-.102)
toma(.48,.135,.44,-.163);toma(-1.40,.142,.46,-.089);toma(-.46,cin+.055,.52,.112)
const botonRisa=[...document.querySelectorAll('#s-gesto button')].find(o=>o.textContent==='Reír')
botonRisa.click()
for(let j=0;j<86;j++)visor.avanza(1/60)
toma(0,c+.016,.372);document.body.append(w)
return [visor.estado(),cin]
