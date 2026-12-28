import {readdirSync} from 'node:fs';
const casa=process.env.HOME,{chromium}=await import('playwright-core');
const c=casa+'/.cache/ms-playwright/',v=readdirSync(c).filter(x=>x.startsWith('chromium_headless_shell')).sort().at(-1),D=process.argv[2];
const n=await chromium.launch({executablePath:c+v+'/chrome-headless-shell-linux64/chrome-headless-shell',args:['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist']});
const p=await n.newPage({viewport:{width:1280,height:720}});await p.goto(new URL('../../Visor/Visor.html?manual',import.meta.url).href);await p.waitForFunction(()=>window.visor?.listo,null,{timeout:30000});
await p.addStyleTag({content:'header,aside,#reproductor,footer,.placa{display:none!important}'});
await p.evaluate(()=>{visor.ir('Movimientos');});
for(const [m,q] of [['andar',0],['andar',2],['correr',1],['hablar',3],['saludar',2],['sentado',1]]){
  await p.evaluate(([m,q])=>{const s=document.querySelector('#quien');s.value=q;s.dispatchEvent(new Event('change'));visor.reproducir(m);[...document.querySelectorAll('#planos button')].find(b=>b.textContent===(['andar','correr'].includes(m)?'Lado':'Frente')).click();},[m,q]);
  for(let i=0;i<6;i++){await p.evaluate(t=>{for(let k=0;k<t;k++)visor.avanzar(1/60);visor.pintar()},i?10:70);await p.screenshot({path:`${D}/${m}-${q}-${i}.png`,type:'png'});}
}
await n.close();
