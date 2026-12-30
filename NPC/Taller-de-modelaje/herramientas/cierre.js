// Cada captura pasa por la misma adaptación y las mismas correcciones de manga que el visor.
const espera=()=>new Promise(r=>setTimeout(r,150))
const boton=[...document.querySelectorAll('#gente button')].find(x=>x.querySelector('span')?.firstChild?.textContent===nombre)
if(!boton)throw Error('Falta el personaje '+nombre)
if(visor.actores()[0]?.f.nombre!==nombre)boton.click()
for(let i=0;i<100&&visor.actores()[0]?.f.nombre!==nombre;i++)await espera()
const a=visor.actores()[0]
if(a.f.nombre!==nombre)throw Error('Se ha abierto otra persona')
const r=a.raiz,w=caja_(4)
if(visor.estado().vida)[...document.querySelectorAll('#caras button')].find(x=>x.textContent==='Con vida').click()
const busca=n=>{let b;r.traverse(o=>{if(n.test(o.name))b=o});return b}
const pos=b=>b.getWorldPosition(b.position.clone())
const p=busca(/Pelvis$/),c=busca(/Head$/),m=busca(/R[ _]Hand$/)
const datos=[]
for(const n of (arma?['sacar_la_pistola']:['sonreir','reir'])){
 const titulo=({sonreir:'Sonreír',reir:'Reír'})[n]||n.replaceAll('_',' ')
 const b=[...document.querySelectorAll('#s-gesto button')].find(x=>x.textContent===titulo)
 if(!b)throw Error('Falta '+titulo)
 b.click()
 const accion=a.mez.clipAction(a.clips.find(x=>x.name===n))
 for(const t of (arma?[.42,.78,1.04,1.29,1.55,1.92]:[.5,1.5,2.5])){
   accion.time=t;visor.avanza(0)
   for(const g of (arma?[.69,2.15]:[0,-.71])){
     r.rotation.y=g;r.updateMatrixWorld(true)
     const foco=arma?pos(p).lerp(pos(m),.65):pos(c)
     if(!arma){foco.x+=Math.sin(g)*.078;foco.y+=.016}
     else foco.y+=.07
     visor.mira(foco,arma?.785:.214)
     visor.pinta();marco(w,titulo+' · '+t.toFixed(2).replace('.',',')+' s')
   }
   datos.push([n,accion.time]);r.rotation.y=0
 }
}
document.body.append(w);return datos
