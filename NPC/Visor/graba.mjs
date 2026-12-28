// Graba todos los movimientos del catálogo, hombre y mujer a la vez, en fotogramas JPEG.
// node graba.mjs <carpeta> <parte> <partes> [solo,estos]
import {readdirSync,readFileSync,mkdirSync,writeFileSync} from 'node:fs'
const [carpeta,parte,partes,solo]=process.argv.slice(2),casa=process.env.HOME,FPS=30
const {chromium}=await import('playwright-core')
const cache=casa+'/.cache/ms-playwright/',version=readdirSync(cache).filter(x=>x.startsWith('chromium_headless_shell')).sort().at(-1)
const orden=['Andar','Correr','En reposo','Sentarse','Hablar','Cotidianos','Policía'],pareja={'Andar':0,'Correr':2,'En reposo':3,'Sentarse':0,'Hablar':3,'Cotidianos':2,'Policía':0}
const lista=JSON.parse(readFileSync(new URL('../Cuerpo/Movimientos.json',import.meta.url))).sort((a,b)=>orden.indexOf(a.grupo)-orden.indexOf(b.grupo))
lista.forEach((m,i)=>m.numero=i+1)
const mios=lista.filter((m,i)=>solo?solo.split(',').includes(m.nombre):i%partes==parte)
const navegador=await chromium.launch({executablePath:cache+version+'/chrome-headless-shell-linux64/chrome-headless-shell',args:['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist']})
const p=await navegador.newPage({viewport:{width:1280,height:720}})
p.on('pageerror',e=>console.log('ERROR',e.message))
await p.goto(new URL('Visor.html?manual&calidad=3',import.meta.url).href)
await p.waitForFunction(()=>window.visor?.listo,null,{timeout:60000})
await p.addStyleTag({content:`header,aside,#reproductor,footer{display:none!important}
#rotulo{position:fixed;left:44px;bottom:36px;color:#fff;font-family:inherit;text-shadow:0 2px 12px #000b;z-index:99}
#rotulo small{display:block;font-size:19px;opacity:.85}#rotulo b{font-size:40px;line-height:1.15}`})
await p.evaluate(()=>{visor.ir('Movimientos');document.body.insertAdjacentHTML('beforeend','<div id="rotulo"><small></small><b></b></div>')})
for(const m of mios){
  const marcha=m.velocidad.hombre>0,dura=m.segundos.hombre
  const toma=marcha?4:m.nombre==='beber'?7.5:Math.min(5.5,Math.max(3.5,dura))
  const inicio=await p.evaluate(([m,q,marcha,toma,total])=>{
    const s=document.querySelector('#quien');s.value=q
    visor.comparar(true);visor.camara.clearViewOffset();visor.camara.updateProjectionMatrix()
    document.querySelectorAll('#planos button')[marcha?1:0].click()
    document.querySelector('#rotulo small').textContent=m.grupo+' · '+m.numero+' de '+total
    document.querySelector('#rotulo b').textContent=m.titulo
    visor.reproducir(m.nombre)
    if(m.nombre==='beber'){
      // Los sorbos salen al azar: se busca el tramo en el que beben los dos.
      const cerca=visor.actores.map(()=>[0])
      for(let i=0;i<900;i++){visor.avanzar(1/30);visor.actores.forEach(({ensayo:c},j)=>cerca[j].push(cerca[j].at(-1)+(Math.hypot(...c.w[c.b['R Hand']].p.map((x,l)=>x-c.w[c.b.Head].p[l]))<.27?1/30:0)))}
      const w=Math.round(toma*30);let mejor=-1,cual=0
      for(let i=0;i+w<900;i+=3){const d=cerca.reduce((s,v)=>s+Math.min(1.2,v[i+w]-v[i]),0);if(d>mejor+.01){mejor=d;cual=i}}
      visor.reproducir(m.nombre);return cual/30
    }
    if(marcha||m.segundos.hombre<=5.5)return 0
    // En las capturas largas se elige el tramo donde más se mueven las manos y la cabeza.
    const c=visor.actores[0].ensayo,huesos=Object.keys(c.b).filter(k=>/(Hand|Head)$/.test(k)),n=Math.floor(m.segundos.hombre*30),v=[0]
    let antes=null
    for(let i=0;i<n;i++){
      visor.avanzar(1/30)
      const ya=huesos.map(k=>[...c.w[c.b[k]].p])
      v.push(v.at(-1)+(antes?ya.reduce((s,a,j)=>s+Math.hypot(...a.map((x,l)=>x-antes[j][l])),0):0));antes=ya
    }
    const w=Math.round(toma*30);let mejor=0,cual=0
    for(let i=0;i+w<v.length;i+=5){const d=v[i+w]-v[i];if(d>mejor){mejor=d;cual=i}}
    visor.reproducir(m.nombre);return cual/30
  },[m,pareja[m.grupo],marcha,toma,lista.length])
  // Con un objeto en la mano, cada uno mira hacia la cámara: en paralelo, el móvil parecería descentrado.
  if(['beber','escribir_en_el_movil','hacer_una_foto','llamar_por_telefono','tomar_nota','radio'].includes(m.nombre))await p.evaluate(()=>{
    visor.pintar()
    for(const {ensayo:c} of visor.actores){const k=visor.camara.position;c.yaw=c.orden.yaw=Math.atan2(k.x-c.x,k.z-c.z)}
  })
  // Un segundo de asiento para que la marcha o el gesto empiecen ya formados.
  await p.evaluate(t=>{for(let i=0;i<Math.round(t*60);i++)visor.avanzar(1/60)},inicio||(marcha&&m.bucle?1:0))
  const d=`${carpeta}/${String(m.numero).padStart(2,'0')}-${m.nombre}`;mkdirSync(d,{recursive:true})
  const n=Math.round(toma*FPS)
  for(let i=0;i<n;i++){
    await p.evaluate(()=>{visor.avanzar(1/60);visor.avanzar(1/60);visor.pintar(1/30)})
    await p.screenshot({path:`${d}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:90})
  }
  console.log(m.numero,m.nombre,n,'desde',inicio.toFixed?.(1))
}
await navegador.close()
