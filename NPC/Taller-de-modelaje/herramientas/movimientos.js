// Cada captura pasa por la misma adaptación y las mismas correcciones de manga que el visor.
const espera=()=>new Promise(r=>setTimeout(r,150))
const boton=[...document.querySelectorAll('#gente button')].find(x=>x.querySelector('span')?.firstChild?.textContent===nombre)
if(!boton)throw Error('Falta el personaje '+nombre)
if(visor.actores()[0]?.f.nombre!==nombre)boton.click()
for(let i=0;i<100&&visor.actores()[0]?.f.nombre!==nombre;i++)await espera()
const a=visor.actores()[0]
if(a.f.nombre!==nombre)throw Error('Se ha abierto otra persona')
const w=caja_(4),r=a.raiz
if(grupo==='axilas'){
 // Abducción frontal desde el reposo. Aplicar el mismo giro a la ayuda de torsión.
 for(let i=0;i<35;i++)visor.avanza(1/60)
 const puntos=[]
 for(const grados of [90,150]){
   for(const {b,m,eje} of a.torsion){
     const lado=b.name.includes('R_')||b.name.includes('R ')?-1:1
     const angulo=grados*Math.PI/180
     const q=b.quaternion.clone()
     const padre=b.parent.getWorldQuaternion(q.clone())
     const destino=eje.clone().set(lado*Math.sin(angulo),-Math.cos(angulo),0).applyQuaternion(padre.invert())
     const giro=q.clone().setFromUnitVectors(eje.clone().applyQuaternion(q),destino)
     b.quaternion.premultiply(giro);m.quaternion.premultiply(giro)
   }
   for(const {b} of a.torsion)for(const giro of [0,Math.PI]){
     r.rotation.y=giro;r.updateMatrixWorld(true)
     const p=b.getWorldPosition(b.position.clone())
     p.y-=.03;visor.mira(p,.53);visor.pinta()
     marco(w,b.name+' · '+grados+'°')
   }
   r.rotation.y=0;r.updateMatrixWorld(true)
   puntos.push(grados)
 }
 document.body.append(w);return [nombre,puntos]
}
if(grupo==='detalle'){
 const tiempos=[]
 for(const n of ['directo_derecho','sacar_la_pistola']){
   await visor.gesticula(visor.biblio().find(g=>g.n===n))
   const golpe=n==='directo_derecho'
   let hombro,mano
   r.traverse(o=>{if(o.isBone&&/R[ _]UpperArm$/.test(o.name))hombro=o;if(o.isBone&&/R[ _]Hand$/.test(o.name))mano=o})
   const punto=o=>o.getWorldPosition(o.position.clone())
   for(const cuadro of (golpe?[40,47,51,55,59,65]:[36,51,62,73,81,92])){
     for(let j=0;j<cuadro&&a.biblio.accion.time<cuadro/60-.001&&!a.biblio.accion.paused;j++)visor.avanza(1/60)
     const t=a.biblio.accion.time
     tiempos.push([n,t])
     r.rotation.y=golpe?-1.31:1.55
     r.updateMatrixWorld(true)
     const p=punto(mano)
     if(golpe)p.lerp(punto(hombro),.48)
     visor.mira(p,golpe?1.06:.60)
     visor.pinta();marco(w,(golpe?'Directo':'Desenfundar')+' · '+t.toFixed(2).replace('.',',')+' s')
   }
   r.rotation.y=0
 }
 document.body.append(w);return [nombre,tiempos]
}
const tomas=grupo==='gestos'?[['saludar',2.77],['saludo_militar',1.23],['aplaudir',7.97],['encogerse_de_hombros',.46],['brazos_cruzados',3.01],['hablar',3.24]]:[['andar',.43],['correr',.15],['agacharse',4.97],['sentarse',1.45],['directo_derecho',.50],['sacar_la_pistola',1.22]]
const control=[]
for(const [n,t] of tomas){
 const gesto=visor.biblio().find(g=>g.n===n)
 if(!gesto)throw Error('No figura '+n)
 await visor.gesticula(gesto)
 if(a.biblio?.clip.name!==n)throw Error('No se pudo adaptar '+n+' '+document.querySelector('#aviso span').textContent)
 for(let i=0;i<24;i++)visor.avanza(1/60)
 const accion=a.biblio.accion
 accion.paused=false
 let instante=t
 if(n==='saludar'||n==='directo_derecho'||n==='aplaudir'){
   const busca=re=>{let b;r.traverse(x=>{if(x.isBone&&re.test(x.name))b=x});return b}
   const mano=busca(/R[ _]Hand$/),izquierda=busca(/L[ _]Hand$/),hombro=busca(/R[ _]UpperArm$/)
   const pos=b=>b.getWorldPosition(b.position.clone())
   let mejor=-Infinity
   for(let i=0;i<Math.min(accion.getClip().duration-.02,n==='aplaudir'?4:6);i+=1/60){
     accion.time=i;accion.paused=false;a.mez.update(0);r.updateMatrixWorld(true)
     const valor=n==='saludar'?Math.max(pos(mano).y,pos(izquierda).y):n==='aplaudir'?-pos(mano).distanceTo(pos(izquierda)):pos(mano).z-pos(hombro).z
     if(valor>mejor){mejor=valor;instante=i}
   }
 }
 accion.time=instante
 visor.avanza(.0001)
 const superior=grupo==='gestos'||n==='directo_derecho'
 const hueso=superior?/Spine2$/:/Pelvis$/
 let o;r.traverse(x=>{if(x.isBone&&hueso.test(x.name))o=x})
 for(const g of (n==="directo_derecho"?[-1.28,2.4]:superior?[-.43,2.52]:n==='sacar_la_pistola'?[-1.24,2.93]:[-.83,2.22])){
   r.rotation.y=g;r.updateMatrixWorld(true)
   const p=o.getWorldPosition(o.position.clone())
   if(n==='directo_derecho'){
     let mano;r.traverse(x=>{if(x.isBone&&/R[ _]Hand$/.test(x.name))mano=x})
     p.x+=.43*(mano.getWorldPosition(p.clone()).x-p.x)
   }
   p.y+=n==='saludar'?.24:superior?.125:-.02
   visor.mira(p,n==='encogerse_de_hombros'?1.44:n==='saludar'?1.32:n==='directo_derecho'?1.40:superior?1.12:(n==='andar'||n==='correr'?2.04:1.74))
   visor.pinta();marco(w,gesto.t+' · '+instante.toFixed(2).replace('.',',')+' s')
 }
 control.push([n,accion.time]);r.rotation.y=0
}
document.body.append(w)
return [nombre,control]
