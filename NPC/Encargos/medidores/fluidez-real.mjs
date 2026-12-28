// Fluidez como la verá quien lo abra: con sincronía a 60, calidad Auto y 1920×1080.
import {readdirSync} from 'node:fs';
const casa=process.env.HOME,{chromium}=await import('playwright-core');
const c=casa+'/.cache/ms-playwright/',v=readdirSync(c).filter(x=>x.startsWith('chromium_headless_shell')).sort().at(-1);
const n=await chromium.launch({executablePath:c+v+'/chrome-headless-shell-linux64/chrome-headless-shell',args:['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist']});
const p=await n.newPage({viewport:{width:1920,height:1080}}),err=[];p.on('pageerror',e=>err.push(e.message));
await p.goto(new URL('../../Visor/Visor.html',import.meta.url).href);await p.waitForFunction(()=>window.visor?.listo,null,{timeout:30000});await p.waitForTimeout(4000);
const mide=()=>p.evaluate(()=>new Promise(r=>{const a=[];let u=performance.now(),f=u+7000;const k=()=>{const n=performance.now();a.push(n-u);u=n;n<f?requestAnimationFrame(k):(a.sort((x,y)=>x-y),r({ips:(1000*a.length/a.reduce((x,y)=>x+y,0)).toFixed(1),p99:a[Math.floor(a.length*.99)].toFixed(1),peor:a.at(-1).toFixed(0),tirones:a.filter(x=>x>40).length}))};requestAnimationFrame(k)}));
console.log(process.argv[2],'calle',await mide());await p.click('text=Cine');console.log(process.argv[2],'cine',await mide());await p.click('text=Lluvia');console.log(process.argv[2],'lluvia',await mide(),'errores',err.length);await n.close();
