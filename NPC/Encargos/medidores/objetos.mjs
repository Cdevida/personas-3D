// Primeros planos de cada acción con objeto, por persona y desde dos ángulos: node objetos.mjs <carpeta> <persona 0-3>
import {readdirSync,mkdirSync} from 'node:fs'
const [carpeta,q]=process.argv.slice(2),casa=process.env.HOME;mkdirSync(carpeta,{recursive:true})
const {chromium}=await import('playwright-core')
const c=casa+'/.cache/ms-playwright/',v=readdirSync(c).filter(x=>x.startsWith('chromium_headless_shell')).sort().at(-1)
const n=await chromium.launch({executablePath:c+v+'/chrome-headless-shell-linux64/chrome-headless-shell',args:['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist']})
const p=await n.newPage({viewport:{width:640,height:640}});p.on('pageerror',e=>console.log('ERROR',e.message))
await p.goto(new URL('../../Visor/Visor.html?manual&calidad=3',import.meta.url).href);await p.waitForFunction(()=>window.visor?.listo,null,{timeout:60000})
await p.addStyleTag({content:'header,aside,#reproductor,footer,.placa{display:none!important}'});await p.evaluate(()=>visor.ir('Movimientos'))
for(const [m,ts] of [['beber',[2,5,7.5,20]],['escribir_en_el_movil',[2,4,12]],['hacer_una_foto',[2,4,6]],['llamar_por_telefono',[3,12,16]],['tomar_nota',[2,5,8]],['radio',[1,2]],['andar',[1,1.5]]]){
  await p.evaluate(([m,q])=>{const s=document.querySelector('#quien');s.value=q;visor.comparar(false);visor.reproducir(m)},[m,q])
  let t=0,i=0
  for(const a of ts){
    await p.evaluate(k=>{for(let i=0;i<k;i++)visor.avanzar(1/60)},Math.round((a-t)*60));t=a
    for(const g of [.12,-1.15]){
      const url=await p.evaluate(g=>{
        visor.pintar();const e=visor.actores[0].ensayo,h=e.w[e.b.Head].p,k=visor.camara,x=e.x+h[0],y=h[1]-.17,z=(e.zVisible??e.z)+h[2]+.1
        k.clearViewOffset();k.fov=30;k.aspect=1;k.position.set(x+Math.sin(g)*1.55,y+.08,z+Math.cos(g)*1.55);k.lookAt(x,y,z);k.updateProjectionMatrix();k.updateMatrixWorld()
        visor.motor.render(visor.escena,k);return visor.motor.domElement.toDataURL('image/jpeg',.9)
      },g)
      const {writeFileSync}=await import('node:fs');writeFileSync(`${carpeta}/${m}-${q}-${i}-${g>0?'frente':'lado'}.jpg`,Buffer.from(url.split(',')[1],'base64'))
    }
    i++
  }
}
await n.close()
