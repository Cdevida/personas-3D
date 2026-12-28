import {readdirSync} from 'node:fs';
const casa=process.env.HOME,{chromium}=await import('playwright-core');
const c=casa+'/.cache/ms-playwright/',v=readdirSync(c).filter(x=>x.startsWith('chromium_headless_shell')).sort().at(-1);
const n=await chromium.launch({executablePath:c+v+'/chrome-headless-shell-linux64/chrome-headless-shell',args:['--use-gl=angle','--use-angle=gl-egl','--ignore-gpu-blocklist','--disable-gpu-vsync','--disable-frame-rate-limit','--enable-gpu-rasterization']});
const p=await n.newPage({viewport:{width:1920,height:1080}}),err=[];p.on('console',m=>m.type()==='error'&&err.push(m.text()));p.on('pageerror',e=>err.push(e.message));
const t0=Date.now();await p.goto(new URL('../../Visor/Visor.html',import.meta.url).href);await p.waitForFunction(()=>window.visor?.listo,null,{timeout:60000});await p.evaluate(()=>visor.listo);await p.waitForSelector('#carga',{state:'hidden',timeout:40000}).catch(()=>{});
console.log('carga',Date.now()-t0,'ms');
console.log(await p.evaluate(()=>{const g=document.createElement('canvas').getContext('webgl2'),e=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(e.UNMASKED_RENDERER_WEBGL)}));
const mide=()=>p.evaluate(()=>new Promise(r=>{const a=[];let u=performance.now(),f=u+3000;const k=t=>{const n=performance.now();a.push(n-u);u=n;n<f?requestAnimationFrame(k):(a.sort((x,y)=>x-y),r({ips:(1000*a.length/a.reduce((x,y)=>x+y,0)).toFixed(0),medio:a[a.length>>1].toFixed(1),p99:a[Math.floor(a.length*.99)].toFixed(1)}))};requestAnimationFrame(k)}));
for(const q of ['3','2']){await p.selectOption('#calidad',q);await p.waitForTimeout(1500);console.log('calidad',q,await mide());await p.screenshot({path:`${process.argv[2]}/calle-${q}.png`});}
await p.selectOption('#calidad','3');
await p.click('text=Lluvia');await p.waitForTimeout(3000);console.log('lluvia',await mide());await p.screenshot({path:process.argv[2]+'/lluvia.png'});await p.click('text=Escampa');
await p.click('#modos >> text=Movimientos');await p.waitForTimeout(800);await p.click('text=Cara');
const ids=await p.$$eval('#quien option',o=>o.map(x=>[x.value,x.textContent]));console.log(ids);
await p.selectOption('#clip','reposo').catch(()=>{});
for(const [i,t] of ids){await p.selectOption('#quien',i);await p.waitForTimeout(1500);await p.screenshot({path:`${process.argv[2]}/cara-${t}.png`});}
console.log('errores',err.length,err.slice(0,3));await n.close();
