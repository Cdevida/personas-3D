// Manos de cerca desde cuatro lados: node manos.mjs <carpeta> <persona 0-3> <movimiento> <segundo>
import {readdirSync,mkdirSync,writeFileSync} from 'node:fs'
const [carpeta,q,m,t]=process.argv.slice(2),casa=process.env.HOME;mkdirSync(carpeta,{recursive:true})
const {chromium}=await import('playwright-core')
const c=casa+'/.cache/ms-playwright/',v=readdirSync(c).filter(x=>x.startsWith('chromium_headless_shell')).sort().at(-1)
const n=await chromium.launch({executablePath:c+v+'/chrome-headless-shell-linux64/chrome-headless-shell',args:['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist']})
const p=await n.newPage({viewport:{width:720,height:720}});p.on('pageerror',e=>console.log('ERROR',e.message))
await p.goto(new URL('../../Visor/Visor.html?manual&calidad=3',import.meta.url).href);await p.waitForFunction(()=>window.visor?.listo,null,{timeout:60000})
await p.evaluate(([m,q,t])=>{visor.ir('Movimientos');const s=document.querySelector('#quien');s.value=q;visor.comparar(false);visor.reproducir(m);for(let i=0;i<t*60;i++)visor.avanzar(1/60)},[m,q,+t])
for(const [k,g,a] of [['calle',0,.05],['ojos',Math.PI,.35],['lado',-1.35,.1],['arriba',.5,1.1],['abajo',.4,-.75]]){
  const url=await p.evaluate(([g,a])=>{
    visor.pintar();const e=visor.actores[0].ensayo,w=k=>e.w[e.b[k]].p,z0=['L Finger2','R Finger2'].map(w),x=e.x+(z0[0][0]+z0[1][0])/2,y=(z0[0][1]+z0[1][1])/2,z=(e.zVisible??e.z)+(z0[0][2]+z0[1][2])/2,k=visor.camara,d=g>3?.3:.62
    k.clearViewOffset();k.fov=g>3?62:34;k.aspect=1;k.near=.01;k.position.set(x+Math.sin(g)*Math.cos(a)*d,y+Math.sin(a)*d,z+Math.cos(g)*Math.cos(a)*d);k.lookAt(x,y,z);k.updateProjectionMatrix();k.updateMatrixWorld()
    visor.motor.render(visor.escena,k);return visor.motor.domElement.toDataURL('image/jpeg',.92)},[g,a])
  writeFileSync(`${carpeta}/${m}-${q}-${k}.jpg`,Buffer.from(url.split(',')[1],'base64'))
}
await n.close()
