import {mkdirSync,readdirSync} from 'node:fs'
import {fileURLToPath,pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
delete process.env.DISPLAY
process.env.GSETTINGS_BACKEND='memory'
const casa=process.env.HOME
const {chromium}=await import('playwright-core')
const cache=casa+'/.cache/ms-playwright/'
const version=readdirSync(cache).filter(x=>x.startsWith('chromium_headless_shell-')).sort().at(-1)
const navegador=await chromium.launch({executablePath:cache+version+'/chrome-headless-shell-linux64/chrome-headless-shell',
  args:['--single-process','--no-zygote','--in-process-gpu','--disable-gpu-compositing','--disable-gpu-vsync','--disable-frame-rate-limit','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--renderer-process-limit=1','--no-sandbox']})
const parte=process.argv[2]||'principal'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
mkdirSync('Capturas',{recursive:true})
const errores=[]
try{
  console.log('Navegador abierto')
  const pagina=await navegador.newPage({viewport:parte==='movil'?{width:390,height:790}:parte==='calle'||parte==='catalogo'?{width:650,height:380}:parte==='directo'?{width:480,height:270}:{width:512,height:440}})
  pagina.on('console',m=>{if(m.type()==='error')errores.push(m.text());console.log(m.text().slice(0,1600))})
  pagina.on('pageerror',e=>{errores.push(e.message);console.log(e)})
  const evaluar=async f=>pagina.evaluate(f)
  console.log('Abriendo la plaza')
  await pagina.goto(pathToFileURL(process.cwd()+'/Visor.html').href+(parte==='directo'&&!process.argv[3]?'?manual':'?manual&calidad='+(process.argv[3]||1)))
  console.log('Inicio',await evaluar(()=>document.querySelector('#estado').textContent))
  for(let i=0;i<60;i++){if(await evaluar(()=>window.visor?.listo))break; if(i%3===0)console.log(await evaluar(()=>document.querySelector('#estado').textContent));await pagina.waitForTimeout(1000)}
  console.log('Cargado')
  assert(await evaluar(()=>visor.listo))
  assert.equal(await evaluar(()=>visor.personas.filter(p=>p.niveles[0]).length),4)
  mkdirSync('Capturas/Objetos',{recursive:true})
  await evaluar(()=>{
    visor.ir('Movimientos')
    visor.plano('manos')
    for(const o of document.body.children)if(o.tagName!=='CANVAS'&&!o.querySelector('canvas'))o.style.display='none'
    const camara=visor.camara,mirar=camara.lookAt.bind(camara)
    camara.lookAt=function(centro){
      if(!centro.isVector3)return mirar(...arguments)
      const [a,y]=window.angulo
      this.clearViewOffset()
      this.position.set(Math.sin(a),y,Math.cos(a)).normalize().multiplyScalar(.59).add(centro)
      mirar(centro)
    }
  })
  for(const id of (process.argv[2]||'0123'))for(const [n,t] of Object.entries({beber:2.86,escribir_en_el_movil:2.4,hacer_una_foto:2.5,llamar_por_telefono:2.7,tomar_nota:2.13,radio:1.75})){
    if(process.argv[4]&&!process.argv[4].split(',').includes(n))continue
    const nombre=await pagina.evaluate(([id,n,t])=>{
      document.querySelector('#quien').value=id
      visor.reproducir(n)
      visor.avanzar(t)
      return visor.actores[0].id.split('_').at(-1)
    },[id,n,t])
    for(const [i,a] of [0,-Math.PI/2,-.77].entries()){
      await pagina.evaluate(([a,n])=>{window.angulo=[a,n==='tomar_nota'?.63:n==='escribir_en_el_movil'?.36:.095];visor.motor.shadowMap.autoUpdate=a===0;visor.pintar()},[a,n])
      await pagina.screenshot({path:'/tmp/agarre-'+nombre+'-'+n+'-'+i+'.png',timeout:45000})
    }
    console.log(nombre,n)
  }
  assert.deepEqual(errores,[])
}finally{await navegador.close()}
