import {probarAccion} from './prueba-accion.mjs'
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
  const pagina=await navegador.newPage({viewport:parte==='accion'?{width:640,height:350}:parte==='movil'?{width:390,height:790}:parte==='calle'||parte==='catalogo'?{width:650,height:380}:parte==='directo'?{width:480,height:270}:{width:960,height:540}})
  const cargas=[]
  if(parte==='accion')pagina.on('request',r=>{if(r.url().includes('/Datos/'))cargas.push(r.url())})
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
  const foto=async nombre=>{
    console.log('En pantalla',nombre)
    await pagina.screenshot({path:'Capturas/'+nombre+'.png',timeout:40000})
    console.log(nombre)
  }
  async function vistas(parte){
    await foto(parte)
    await evaluar(()=>{visor.seleccionar(visor.personas[0]);visor.hablar('hola');visor.pintar()})
    assert(await pagina.locator('.voz:visible').count())
    await foto(parte+'-habla')
    await evaluar(()=>{visor.ir('Movimientos');visor.comparar(true);visor.avanzar(.58);visor.pintar()})
    await foto(parte+'-pareja')
    await evaluar(()=>{visor.comparar(false);document.querySelector('#planos').children[2].click();visor.reproducir('reposo');visor.avanzar(.8);visor.pintar()})
    await foto(parte+'-cara')
  }
  if(['vistas','movil','principal'].includes(parte))await vistas(parte)
  if(parte==='calle'||parte==='principal'){
    await evaluar(()=>visor.ir('Calle'))
    console.log(await evaluar(()=>{
      const {limites:l}=visor.calle
      let atasco=0
      for(let i=0;i<3600;i++){
        visor.avanzar(1/60)
        for(const p of visor.personas){
          const c=p.motor
          if(![c.x,c.z,c.y,c.yaw,c.v,...c.pel,...Object.values(c.cara)].every(Number.isFinite)||c.q.some(q=>!q.every(Number.isFinite)))throw Error('Valor no finito '+p.nombre+' '+i)
          if(c.x<l.minX||c.z<l.minZ||c.x>l.maxX||c.z>l.maxZ)throw Error('Fuera de la calle '+p.nombre)
          atasco=Math.max(atasco,c.atascado)
        }
      }
      visor.pintar()
      return {segundos:visor.tiempo,atasco}
    }))
    await foto('minuto')
  }
  if(parte==='catalogo'||parte==='principal'){
    assert.equal(await evaluar(()=>{
      visor.ir('Movimientos');visor.comparar(true)
      const lista=visor.movimientos
      if(visor.actores[0].sexo===visor.actores[1].sexo)throw Error('Pareja incorrecta')
      for(const n of lista){
        visor.reproducir(n)
        const duracion=visor.actores[0].datos.clips[n].segundos
        const inicial=visor.actores.map(p=>p.ensayo.q.map(q=>q.slice()))
        for(let i=1;i<=30;i++){
          visor.avanzar(duracion/31)
          for(const [j,p] of visor.actores.entries()){
            const c=p.ensayo
            if(!c.d.clips[n]||c.nombre!==n||c.q.some(q=>!q.every(Number.isFinite))||!Number.isFinite(c.z))throw Error(n+' '+p.nombre)
            if(i===15&&!c.q.some((q,k)=>q.some((x,l)=>Math.abs(x-inicial[j][k][l])>.0001)))throw Error('Inmóvil '+n+' '+p.nombre)
            if(c.d.clips[n].velocidad&&i===15&&c.z===-6.25)throw Error('Sin avance '+n)
          }
        }
      }
      visor.pintar()
      return lista.length
    }),53)
    console.log('53 movimientos en ambos sexos')
  }
  if(parte==='principal'&&process.argv.includes('--movil')){
    await pagina.setViewportSize({width:390,height:790})
    await evaluar(()=>{
      document.querySelector('#calidad').value='1'
      document.querySelector('#calidad').onchange()
      visor.ir('Calle')
      visor.seleccionar(visor.personas[3])
      document.querySelector('#seguir').click()
      visor.pintar()
    })
    await foto('movil')
    await evaluar(()=>{visor.hablar('hola');visor.pintar()})
    await foto('movil-habla')
    await evaluar(()=>{visor.ir('Movimientos');document.querySelector('#planos').firstChild.click();visor.reproducir('andar');visor.comparar(true);visor.avanzar(.58);visor.pintar()})
    await foto('movil-pareja')
    await evaluar(()=>{visor.comparar(false);document.querySelector('#planos').children[2].click();visor.reproducir('reposo');visor.avanzar(.8);visor.pintar()})
    await foto('movil-cara')
  }
  if(parte==='detalle'){
    await evaluar(()=>{document.querySelector('#sucesos').children[3].click();visor.pintar(2)})
    await foto('lluvia')
    await evaluar(()=>{document.querySelector('#sucesos').children[4].click();visor.ir('Movimientos');document.querySelector('#quien').value='1';document.querySelector('#planos').children[2].click();visor.reproducir('reposo');visor.avanzar(.8);visor.pintar(10)})
    await foto('lucia')
    await evaluar(()=>{document.querySelector('#quien').value='3';visor.reproducir('llamar_por_telefono');visor.avanzar(2);visor.pintar()})
    await foto('telefono')
    await evaluar(()=>{document.querySelector('#quien').value='2';visor.reproducir('beber');visor.avanzar(8.5);visor.pintar()})
    await foto('vaso')
  }
  if(parte==='directo'){
    if(!process.argv[3])assert.equal(await pagina.locator('#calidad').inputValue(),'0')
    const ritmo=await evaluar(()=>new Promise(fin=>{
      // Limitar la cola de fotogramas de SwiftShader y parar en el
      // mismo ciclo de dibujo en el que Auto toma su primera decisión.
      visor.reanudar()
      function comprobar(){
        const gl=visor.motor.getContext()
        gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(4))
        console.log('Reloj',document.visibilityState,performance.now(),visor.tiempo,visor.ips)
        if(!visor.ips)return requestAnimationFrame(comprobar)
        visor.detener()
        fin({nivel:visor.nivel,ips:visor.ips,registro:visor.registro()})
      }
      requestAnimationFrame(comprobar)
    }))
    console.log(JSON.stringify(ritmo).slice(0,800))
    assert(ritmo.registro.fotogramas>0)
    if(!process.argv[3]&&ritmo.ips<48)assert.equal(ritmo.nivel,1)
    await foto('directo')
  }
  if(parte==='controles'||parte==='revision'){
    const [x,y]=await evaluar(()=>{
      const p=visor.personas[3].raiz.position.clone()
      p.y=1
      p.project(visor.camara)
      return [(p.x+1)*innerWidth/2,(1-p.y)*innerHeight/2]
    })
    console.log('Selección',x,y)
    await foto('inicio')
    await pagina.evaluate(([clientX,clientY])=>{
      for(const tipo of ['pointerdown','pointerup'])document.querySelector('canvas').dispatchEvent(new PointerEvent(tipo,{clientX,clientY,pointerId:1,pointerType:'mouse',button:0}))
    },[x,y])
    console.log('En ficha',await pagina.locator('#nombre').textContent())
    assert.equal(await pagina.locator('#nombre').textContent(),'Carmen')
    await evaluar(()=>{
      const boton=(s,i)=>document.querySelector(s).children[i].click()
      for(let i=0;i<4;i++){boton('#temas',i);if(!visor.personas[3].orden.habla?.texto)throw Error('Tema '+i)}
      document.querySelector('#cerrar').click()
      boton('#camaras',2)
      boton('#actitudes',2)
    })
    console.log('Paseo')
    await evaluar(()=>dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW'})))
    assert(await evaluar(()=>{
      for(let i=0;i<15;i++)visor.avanzar(1/60)
      const v=visor.mundo.visitante
      visor.pintar()
      return v.z<6.25&&v.actitud==='amenaza'
    }))
    await evaluar(()=>dispatchEvent(new KeyboardEvent('keyup',{code:'KeyW'})))
    await foto('paseo')
    await evaluar(()=>{
      document.querySelector('#camaras').children[1].click()
      visor.pintar(.1)
    })
    await foto('cine')
    await evaluar(()=>{
      visor.ir('Movimientos')
      document.querySelector('#huesos').click()
      document.querySelector('#paso').click()
      document.querySelector('#planos').children[1].click()
      visor.pintar()
    })
    await foto('esqueleto')
    await evaluar(()=>{
      visor.ir('Calle')
      visor.camara.position.set(1,14,21)
      visor.pintar()
    })
    await pagina.waitForFunction(()=>visor.personas.every(p=>p.niveles[2]),null,{polling:250,timeout:30000})
    assert(await evaluar(()=>{visor.pintar();return visor.personas.every(p=>p.lod===2)}))
    await foto('general')
  }
  if(parte==='objetos'||parte==='revision'){
    await evaluar(()=>{visor.ir('Movimientos');if(document.querySelector('#huesos').classList.contains('activo')) document.querySelector('#huesos').click(); document.querySelector('#planos').firstChild.click()})
    for(const [n,t] of [['tomar_nota',3],['hacer_una_foto',2],['sentado_mirando',3],['radio',1.8]]){
      await pagina.evaluate(([n,t])=>{
        visor.reproducir(n)
        visor.avanzar(t)
        visor.pintar()
      },[n,t])
      await foto(n)
    }
  }
  if(parte==='manos'){
    await evaluar(()=>{visor.ir('Movimientos');visor.plano('Frente')})
    for(const [n,tiempo] of [['escribir_en_el_movil',2.4],['tomar_nota',2.6],['beber',2.86],['llamar_por_telefono',2.5],['hacer_una_foto',2.5],['radio',1.8]]){
      const datos=await pagina.evaluate(([n,t])=>{
        visor.plano('frente')
        visor.reproducir(n)
        for(let i=0;i<60*t;i++)visor.avanzar(1/60)
        visor.pintar()
        const c=visor.actores[0].ensayo
        const posicion=visor.camara.position.clone()
        const brazo=posicion.clone().set(c.x,c.pel[1],c.z)
        const cabeza=brazo.clone()
        cabeza.y=c.w[c.b.Head].p[1]+.17
        return [c.objetos.estable,cabeza.project(visor.camara).y-brazo.project(visor.camara).y]
      },[n,tiempo])
      assert(datos[0]&&datos[1]>1.25&&datos[1]<2)
      if(n==='beber')await foto('medio')
      await evaluar(()=>{visor.plano('Manos');visor.pintar()})
      assert(await evaluar(()=>document.querySelector('#planos button.activo').textContent==='Manos'))
      await foto('manos-'+n)
    }
  }
  if(parte==='medida'){
    const sesion=await pagina.context().newCDPSession(pagina)
    const recogidas=[]
    sesion.on('Tracing.dataCollected',({value})=>{
      for(const e of value)if(e.ph==='X'&&['MinorGC','MajorGC'].includes(e.name))recogidas.push(e.dur/1000)
    })
    await sesion.send('Tracing.start',{categories:'v8,devtools.timeline',transferMode:'ReportEvents'})
    await pagina.setViewportSize({width:384,height:216})
    const resumen=await evaluar(async()=>{
      const v=visor,programas=()=>v.motor.info.programs.length
      document.querySelector("#camaras").firstElementChild.click()
      const inicial=programas(),muestras=[],simulacion=[]
      const solicitudes=()=>performance.getEntriesByType('resource').filter(r=>r.name.includes('/Datos/')).length
      const alCargar=solicitudes()
      for(let i=0;i<1200;i++){
        const a=performance.now()
        v.avanzar(1/60)
        simulacion.push(performance.now()-a)
      }
      simulacion.sort((a,b)=>a-b)
      for(const z of [6,12,25,6]){
        const previo=programas(),a=performance.now()
        v.camara.position.set(0,2,z)
        v.pintar()
        const pintar=performance.now()-a
        const niveles=v.personas.map(p=>p.lod)
        v.pintar()
        muestras.push({z,pintar,niveles,cargas:solicitudes()-alCargar,nuevos:programas()-previo})
      }
      return {inicial,muestras,simulacion:{p50:simulacion[600],p99:simulacion[1188],maximo:simulacion.at(-1)}}
    })
    const fin=new Promise(ok=>sesion.once('Tracing.tracingComplete',ok))
    await sesion.send('Tracing.end')
    await fin
    resumen.recogidas={total:recogidas.length,maximoMs:Math.max(0,...recogidas)}
    console.log(JSON.stringify(resumen))
    assert(resumen.muestras.every(m=>!m.cargas&&!m.nuevos))
    assert.equal(new Set(resumen.muestras.flatMap(m=>m.niveles)).size,3)
  }
  if(parte==='planos'){
    await foto('entrada')
    for(let i=0;i<3;i++){
      const nombre=await pagina.evaluate(i=>{
        if(!i)document.querySelector('#camaras').children[1].click()
        for(let j=0;j<20;j++)visor.avanzar(1/60)
        visor.pintar(i?6:.05)
        return visor.encuadre
      },i)
      await foto('cine-'+nombre)
    }
    await evaluar(()=>{
      visor.ir('Movimientos')
      document.querySelector('#planos').children[1].click()
      visor.reproducir('correr')
    })
    for(let i=0;i<4;i++){
      const estado=await pagina.evaluate(i=>{
        visor.avanzar(i?[0,2.4,4.35,1.1][i]:1.21)
        visor.pintar()
        const c=visor.actores[0].ensayo
        return [c.z,c.zVisible,visor.camara.position.z]
      },i)
      console.log(estado)
      assert(Math.abs(estado[0]-estado[1])<.001&&Math.abs(estado[1]-estado[2])<.001)
      await foto('lateral-'+i)
    }
    await evaluar(()=>{document.querySelector('#planos').firstChild.click();visor.pintar()})
    await foto('recorrido')
  }
  if(parte==='rostros'){
    await evaluar(()=>{
      visor.ir('Movimientos')
      document.querySelector('#planos').children[2].click()
    })
    for(const [id,n,tiempo] of [[0,'reposo',.72],[1,'hablar_relajado',1.22],[2,'hablar_alterado',.71],[3,'pedir_calma',1.12]]){
      const pesos=await pagina.evaluate(([id,n,t])=>{
        document.querySelector('#quien').value=id
        visor.reproducir(n)
        visor.avanzar(t)
        visor.pintar()
        const p=visor.actores[0],salida={}
        for(const [pesos,claves] of p.niveles[0].caras)for(const [clave,k] of claves){
          if(!Number.isFinite(pesos[k]))throw Error('Expresión inválida '+clave)
          salida[clave]=pesos[k]
        }
        return salida
      },[id,n,tiempo])
      assert.equal(Object.keys(pesos).length,16)
      const clave=['parpadeo','sonrisa','cejas_bajas','ojos_abiertos'][id]
      console.log(n,clave,pesos[clave],pesos.abrir)
      if(id)assert(pesos[clave]>.34&&pesos.abrir>0)
      await foto('rostro-'+id)
    }
  }
  if(parte==='accion'){
    const antes=cargas.length
    assert.equal(antes,14)
    await probarAccion(pagina,process.argv[4]||'0')
    assert.equal(cargas.length,antes)
    console.log(antes,'archivos cargados al abrir, ninguna carga al cambiar de acción')
  }
  assert.deepEqual(errores,[])
  console.log('Sin errores en la consola de la página')
}finally{await navegador.close()}
