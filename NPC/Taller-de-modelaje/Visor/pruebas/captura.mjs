// Lámina de gestos con la RTX, sin abrir ventana. Desde Taller-de-modelaje:
//   bash herramientas/gpu.sh node Visor/pruebas/captura.mjs <salida.jpg> "<código>" [ancho] [alto]
// El código se ejecuta en el visor con las ayudas de laminas.js (caja_, foto, cerca, sigue) y debe dejar la caja en document.body.
import {spawn} from 'node:child_process';import {readFileSync,readdirSync,writeFileSync,mkdtempSync} from 'node:fs';import {fileURLToPath} from 'node:url';import {homedir,tmpdir} from 'node:os'
const [sale,codigo,an=1600,al=1000]=process.argv.slice(2),V=fileURLToPath(new URL('../',import.meta.url)),P=8931,ms=homedir()+'/.cache/ms-playwright/',D=ms+readdirSync(ms).filter(x=>x.startsWith('chromium_headless_shell')).sort().pop()+'/',S=D+readdirSync(D).find(x=>x.startsWith('chrome'))+'/',exe=S+readdirSync(S).find(x=>/^(chrome-)?headless[_-]shell$/.test(x))
const srv=spawn('python3',['-B',V+(process.env.BRUNO?'pruebas/bruno.py':'servidor.py'),P],{stdio:'ignore'}),nav=spawn(exe,['--no-sandbox','--remote-debugging-port=9333','--use-gl=angle','--use-angle=vulkan','--enable-features=Vulkan','--ignore-gpu-blocklist','--disable-vulkan-surface','--user-data-dir='+mkdtempSync(tmpdir()+'/nav-'),`--window-size=${an},${al}`,'about:blank'],{stdio:'ignore',env:{...process.env,VK_ICD_FILENAMES:'/usr/share/vulkan/icd.d/nvidia_icd.json'}})
const pausa=t=>new Promise(r=>setTimeout(r,t));let fin=1
try{let L;for(let i=0;i<60&&!L;i++){await pausa(250);L=await fetch('http://127.0.0.1:9333/json').then(r=>r.json()).catch(()=>null)}
  const ws=new WebSocket(L.find(x=>x.type==='page').webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let n=0;const esp=new Map();ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id)esp.get(m.id)?.(m);else if(m.method==='Runtime.exceptionThrown')console.log('ERROR',m.params.exceptionDetails.exception?.description)}
  const pide=(method,params={})=>new Promise(r=>{esp.set(++n,r);ws.send(JSON.stringify({id:n,method,params}))}),ev=async x=>{const r=(await pide('Runtime.evaluate',{expression:`(async()=>{${x}})()`,awaitPromise:true,returnByValue:true})).result;if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description);return r.result.value}
  await pide('Runtime.enable');await pide('Page.enable');await pide('Page.navigate',{url:`http://127.0.0.1:${P}/`});await pausa(800)
  await ev("for(let i=0;i<150&&!(window.visor?.actores().length&&visor.biblio().length);i++)await new Promise(r=>setTimeout(r,200));await import('./pruebas/laminas.js')")
  console.log(await ev("const g=document.createElement('canvas').getContext('webgl2'),e=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(e.UNMASKED_RENDERER_WEBGL)"))
  if(['serie','principales','resto'].includes(codigo)){
    await ev("window.Worker=class extends Worker{constructor(u,o){super('./obrero.js',o)}};await import('./pruebas/serie.js')")
    if(codigo==='resto')await ev("await import('./pruebas/resto.js');window.serie=resto")
    if(codigo==='principales')await ev("await import('./pruebas/principales.js');window.serie=(l,t)=>principales(l,t,l[0].modelo)")
    if(process.env.COMPLETOS){
      const datos=Object.fromEntries(readdirSync(process.env.COMPLETOS).map(a=>[a.slice(0,-5),JSON.parse(readFileSync(process.env.COMPLETOS+'/'+a))]))
      await ev('window.completos='+JSON.stringify(datos))
      await ev("window.Worker=class extends Worker{postMessage(m){if(window.completos[m.nombre])this.onmessage({data:{id:m.id,...window.completos[m.nombre]}});else super.postMessage(m)}}")
    }
    if(process.env.FOTOGRAMAS)await ev("window.Worker=class{postMessage({id,nombre}){this.onmessage({data:{id,...window.poses[nombre]}})}}")
    for(const {archivo,lista,tam} of JSON.parse(readFileSync(sale))){
      if(process.env.FOTOGRAMAS){
        const poses=Object.fromEntries(lista.map(({n})=>[n,JSON.parse(readFileSync(process.env.FOTOGRAMAS+'/'+n+'.json'))]))
        await ev('window.poses='+JSON.stringify(poses))
      }
      const [foto,resumen,giros]=await ev('return await serie('+JSON.stringify(lista)+','+tam+','+JSON.stringify(process.env.BRUNO?'Bruno':'Claudia')+')')
      writeFileSync(tmpdir()+'/'+archivo.split('/').pop()+'.json',JSON.stringify(giros));writeFileSync(archivo,Buffer.from(foto,'base64'));writeFileSync(tmpdir()+'/'+archivo.split('/').pop(),Buffer.from(resumen,'base64'));console.log(archivo)
    }
    fin=0
  }else{
  const t=Date.now(),r=await ev(codigo);if(r!==undefined)console.log(JSON.stringify(r));console.log(Date.now()-t,'ms')
  writeFileSync(sale,Buffer.from((await pide('Page.captureScreenshot',{format:'jpeg',quality:88})).result.data,'base64'));fin=0}
}catch(e){console.log(e.message)}finally{srv.kill();nav.kill();setTimeout(()=>process.exit(fin),300)}
