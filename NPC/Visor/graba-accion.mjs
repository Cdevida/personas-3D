// Graba los movimientos de acción, primero él y después ella, con su pareja si la tienen, en fotogramas JPEG.
// node graba-accion.mjs <carpeta> <parte> <partes> [solo,estos]
import {readdirSync,readFileSync,mkdirSync,writeFileSync} from 'node:fs'
const [carpeta,parte,partes,solo]=process.argv.slice(2),casa=process.env.HOME,FPS=30
const {chromium}=await import('playwright-core')
const cache=casa+'/.cache/ms-playwright/',version=readdirSync(cache).filter(x=>x.startsWith('chromium_headless_shell')).sort().at(-1)
const navegador=await chromium.launch({executablePath:cache+version+'/chrome-headless-shell-linux64/chrome-headless-shell',args:['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist']})
const p=await navegador.newPage({viewport:{width:1280,height:720}})
p.on('pageerror',e=>console.log('ERROR',e.message))
await p.goto(new URL('Visor.html?manual&calidad=3',import.meta.url).href)
await p.waitForFunction(()=>window.visor?.listo,null,{timeout:60000})
await p.addStyleTag({content:`header,aside,#reproductor,footer{display:none!important}
#rotulo{position:fixed;left:44px;bottom:36px;color:#fff;font-family:inherit;text-shadow:0 2px 12px #000b;z-index:99}
#rotulo small{display:block;font-size:19px;opacity:.85}#rotulo b{font-size:40px;line-height:1.15}`})
await p.evaluate(()=>{visor.ir('Movimientos');document.body.insertAdjacentHTML('beforeend','<div id="rotulo"><small></small><b></b></div>')})
const lista=await p.evaluate(()=>visor.movimientosAccion);lista.forEach((m,i)=>m.numero=i+1)
const mios=lista.filter((m,i)=>solo?solo.split(',').includes(m.nombre):i%partes==parte)
for(const m of mios){
  const d=`${carpeta}/${String(m.numero).padStart(2,'0')}-${m.nombre}`;mkdirSync(d,{recursive:true});let n=0
  // Con pareja, dos tomas: actúa él y luego ella. Sin pareja, los dos a la vez.
  for(const [q,con] of m.tienePareja?[[0,'Ciudadana_Carmen'],[1,'Policia_Ramon']]:[[0]]){
    await p.evaluate(([m,q,con,total])=>{
      visor.camara.clearViewOffset();visor.camara.updateProjectionMatrix()
      const s=document.querySelector('#quien');s.value=q;s.dispatchEvent(new Event('change',{bubbles:true}))
      visor.comparar(!con);visor.accion(m.nombre,{pareja:!!con,con})
      document.querySelector('#rotulo small').textContent=m.grupo+' · '+m.numero+' de '+total
      document.querySelector('#rotulo b').textContent=m.titulo
    },[m,q,con,lista.length])
    const T=m.duracion?.hombre??m.duracion,toma=Math.round((con?T+.5:Math.max(3,2*T+.4))*FPS)
    for(let i=0;i<toma;i++){
      await p.evaluate(()=>{visor.avanzar(1/60);visor.avanzar(1/60);visor.pintar(1/30)})
      await p.screenshot({path:`${d}/${String(n++).padStart(4,'0')}.jpg`,type:'jpeg',quality:90})
    }
  }
  console.log(m.numero,m.nombre,n)
}
await navegador.close()
