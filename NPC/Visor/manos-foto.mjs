import {mkdirSync,readdirSync,writeFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
delete process.env.DISPLAY
process.env.GSETTINGS_BACKEND='memory'
const casa=process.env.HOME
const {chromium}=await import('playwright-core')
const cache=casa+'/.cache/ms-playwright/'
const version=readdirSync(cache).filter(x=>x.startsWith('chromium_headless_shell-')).sort().at(-1)
const navegador=await chromium.launch({executablePath:cache+version+'/chrome-headless-shell-linux64/chrome-headless-shell',
  args:['--single-process','--no-zygote','--in-process-gpu','--disable-gpu-compositing','--disable-gpu-vsync','--disable-frame-rate-limit','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--renderer-process-limit=1','--no-sandbox']})

// Desde Visor, «node manos-foto.mjs 0123 1.6,2.5 600» genera el apoyo y el disparo.
// Mismos ángulos que el medidor de manos, con el móvil como centro de encuadre.
const carpeta='/tmp/vertical'
mkdirSync(carpeta,{recursive:true})
const nombre='hacer_una_foto'
const errores=[]
const planos=[['calle',0,.05],['ojos',Math.PI,.35],['lado',-1.35,.1],['arriba',.5,1.1],['abajo',.4,-.75]]
try{
  const tam=+(process.argv[4]||360)
  const p=await navegador.newPage({viewport:{width:tam,height:tam}})
  p.on('pageerror',e=>errores.push(e.message))
  p.on('console',e=>{if(e.type()==='error')errores.push(e.text())})
  await p.goto(pathToFileURL(process.cwd()+'/Visor.html').href+'?manual&calidad=1')
  await p.waitForFunction(()=>window.visor?.listo,null,{timeout:90000})
  const personas=process.argv[2]||'0123'
  for(const q of personas)for(const t of (process.argv[3]||'2.5').split(',')){
    await p.evaluate(([nombre,q,t])=>{
      visor.ir('Movimientos')
      document.querySelector('#quien').value=q
      visor.comparar(false)
      visor.reproducir(nombre)
      for(let i=0;i<t*60;i++)visor.avanzar(1/60)
      visor.motor.shadowMap.autoUpdate=true
      visor.pintar()
      visor.motor.shadowMap.autoUpdate=false
    },[nombre,q,+t])
    for(const [k,g,a] of planos){
      const url=await p.evaluate(([g,a])=>{
        const e=visor.actores[0].ensayo,[u,y,v]=e.objetos.movil.p
        const x=e.x+u,z=(e.zVisible??e.z)+v,k=visor.camara,d=g>3?.275:.53
        k.clearViewOffset()
        k.fov=g>3?58:32
        k.aspect=1
        k.near=.01
        k.position.set(x+Math.sin(g)*Math.cos(a)*d,y+Math.sin(a)*d,z+Math.cos(g)*Math.cos(a)*d)
        k.lookAt(x,y,z)
        k.updateProjectionMatrix()
        k.updateMatrixWorld()
        visor.motor.render(visor.escena,k)
        return visor.motor.domElement.toDataURL('image/jpeg',.97)
      },[g,a])
      writeFileSync(`${carpeta}/${q}-${t}-${k}.jpg`,Buffer.from(url.split(',')[1],'base64'))
    }
    console.log(q,t)
  }
  // Comprobar también las órdenes breves de Calle en los motores del visor.
  for(const modo of ['Movimientos','Calle'])for(const q of personas){
    const resultado=await p.evaluate(([nombre,q,modo])=>{
      visor.ir(modo)
      if(modo==='Movimientos'){
        document.querySelector('#quien').value=q
        visor.reproducir(nombre)
      }
      const persona=visor.personas[q],c=modo==='Calle'?persona.motor:persona.ensayo
      const orden=modo==='Calle'?{modo:'quieto',gesto:{nombre,id:98001}}:c.orden
      const niveles=[]
      for(let i=0;i<180;i++){
        c.paso(1/60,orden)
        if(i===90||i===120||i===150){
          persona.mostrar(c,i===90?2:i===120?10:20,nombre)
          if(!c.objetos.estable||c.objetos.nombre!==nombre)throw Error('Falta el móvil de '+persona.id)
          niveles.push(persona.lod)
        }
      }
      return niveles
    },[nombre,q,modo])
    assert.deepEqual(resultado,[0,1,2])
    console.log(modo,q,resultado)
  }
  assert.deepEqual(errores,[])
}finally{await navegador.close()}
