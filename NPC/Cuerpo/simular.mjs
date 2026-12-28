// Cada semilla se ejecuta en un proceso independiente, en serie para compartir la máquina.
import {spawnSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {crearMundo} from '../Cerebro/cerebro.mjs';
import {Cuerpo, asientoDe} from './cuerpo.mjs';
import {carga} from './datos.mjs';
export {asientoDe};

const perfiles = [
  ['Policia_Mateo',.78,.9,.9,.54,.53], ['Policia_Lucia',.86,.54,.34,.92,.6],
  ['Policia_Ramon',.81,.65,.82,.65,.99], ['Ciudadana_Carmen',.21,.87,.18,.98,.3],
];
const distancia = (a,b) => Math.hypot(a.x-b.x,a.z-b.z);
const calle = JSON.parse(readFileSync(new URL('../Entorno/Calle.json',import.meta.url)));
const formas = calle.obstaculos.map(o=>({...o,s:Math.sin(o.yaw||0),c:Math.cos(o.yaw||0)}));
function dentro(x,z,o,r) {
  const dx=x-o.x,dz=z-o.z;
  if (o.tipo==='circulo') return dx*dx+dz*dz < (o.radio+r)**2;
  const a=Math.max(0,Math.abs(dx*o.c-dz*o.s)-o.ancho/2);
  const b=Math.max(0,Math.abs(dx*o.s+dz*o.c)-o.fondo/2);
  if(r===.32) return a<=r && b<=r;
  return a*a+b*b<r*r;
}
function libre(x,z,r=.2,banco=null) {
  const l=calle.limites;
  return x>=l.minX+r && x<=l.maxX-r && z>=l.minZ+r && z<=l.maxZ-r &&
    !formas.some(o=>dentro(x,z,o,r) && !(banco && o.alto<1 && dentro(banco.x,banco.z,o,0.001)));
}
function simula(semilla) {
  const puntos=calle.puntos.filter(p=>libre(p.x,p.z));
  const personas=perfiles.map(([id,valentia,sociabilidad,paciencia,curiosidad,autoridad],i)=>{
    const {x,z}=puntos[i], d=carga(id), yaw=0;
    return {id,x,z,yaw,nombre:id.split('_')[1],sexo:d.sexo,edad:d.edad,oficio:i===3?'vecina':'policia',
      rango:i===2?'oficial':undefined,rasgos:{valentia,sociabilidad,paciencia,curiosidad,autoridad},
      motor:new Cuerpo(d,{x,z,yaw,semilla:semilla*10+i}), pies:[], gestos:[]};
  });
  const mundo=crearMundo({calle,personas,semilla}), gente=mundo.personas;
  const ojos=id=>{const c=gente.find(p=>p.id===id)?.motor; return c&&{x:c.x,y:c.w[c.b.Head].p[1]+.08,z:c.z};};
  const dt=1/60, pasos=300*60;
  let atascos=0,llegadas=0,choques=0,cruces=0,repite=0,bancos=0,error=0,patina=0,corre=0,apoyos=0;
  let minCharla=Infinity,maxCharla=0,minQuietos=Infinity,topes=0,zancadas=0;
  let maxParado=0,minDist=Infinity,salto=0,hunde=0,cual='',profundidad=0;
  const inicio=performance.now();
  for(let i=0;i<pasos;i++){
    mundo.paso(dt);
    for(const p of gente){
      const o=p.orden,c=p.motor,g=o.gesto;
      if(g && p.ultimo!==g.id){
        p.ultimo=g.id; p.gestos.push(g.nombre);
        if(p.gestos.length>=3 && p.gestos.slice(-3).every(n=>n===g.nombre)) repite++;
      }
      const s=asientoDe(o,calle);
      if(s && o.modo==='sentado') p.banco=s;
      const destino=o.ruta.at(-1);
      if(destino && p.finRuta!==destino) p.meta=destino;
      p.finRuta=destino;
      const previa=c.q, fase=c.fase;
      const antes=c.informe();
      const x=c.x,z=c.z;
      c.paso(dt,o,{ojos,libre:(x,z)=>libre(x,z,.32,p.banco)&&gente.every(q=>q===p||distancia({x,z},q.motor)>=.41)});
      p.cuerpo=c.informe();
      p.quieto=x===c.x && z===c.z;
      if(c.pies.some(f=>f.tope)) topes++;
      if(c.fase-fase<.1) zancadas+=Math.max(0,c.fase-fase);
      if(i) for(let j=0;j<c.n;j++){
        const a=previa[j],b=c.q[j],d=Math.abs(a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3]);
        if(d<Math.cos(salto*Math.PI/360)){salto=360/Math.PI*Math.acos(d);cual=[i,p.nombre,c.d.huesos[j].nombre,c.gesto?.nombre,o.modo].join(' ');}
      }
      profundidad=Math.max(profundidad,c.baja.x);
      if(c.asiento.estado==='pie' && o.modo!=='sentado') p.banco=null;
      if(p.meta && distancia(c,p.meta)<.18){llegadas++;p.meta=null;}
      if(p.cuerpo.sentado){
        if(!antes.sentado) bancos++;
        const [x,y,z]=c.pel, a=Math.sin(c.yaw),b=Math.cos(c.yaw);
        error=Math.max(error,distancia({x:c.x+x*b+z*a,z:c.z+z*b-x*a},p.banco),Math.abs(y-.095-p.banco.altura));
      }
      if(!libre(c.x,c.z,.2,p.banco)) choques++;
      if(!p.ancla || distancia(p.ancla,c)>.1 || ((!o.ruta.length || o.modo==='quieto') && !(o.modo==='sentado' && c.asiento.estado==='pie'))){
        p.ancla={x:c.x,z:c.z};p.parado=0;
      } else p.parado++;
      maxParado=Math.max(maxParado,p.parado*dt);
      if(p.parado===241) atascos++;
      c.puntas.forEach((pie,j)=>{
        hunde=Math.max(hunde,c.alturaPunta-pie.y);
        if(!pie.apoyo){p.pies[j]=null;return;}
        if(!p.pies[j]){p.pies[j]=pie;apoyos++;}
        const d=distancia(pie,p.pies[j]);
        if(c.v>2) corre=Math.max(corre,d); else patina=Math.max(patina,d);
      });
    }
    for(let j=1;j<gente.length;j++)for(let k=0;k<j;k++){
      const d=distancia(gente[j].motor,gente[k].motor);
      minDist=Math.min(minDist,d);
      const a=gente[j],b=gente[k];
      if(d<.65) cruces++;
      if(a.quieto && b.quieto){
        minQuietos=Math.min(minQuietos,d);
        if(a.grupo && a.grupo===b.grupo && a.grupo.turno){
          minCharla=Math.min(minCharla,d);maxCharla=Math.max(maxCharla,d);
        }
      }
    }
  }
  const ms=(performance.now()-inicio)/(pasos*gente.length);
  const cm=d=>(d*100).toFixed(2);
  console.log(`Semilla ${semilla} · ${llegadas} llegadas · ${atascos} atascos (máx ${maxParado.toFixed(2)} s) · ${choques} contactos con obstáculos · ${cruces} cruces (mín ${cm(minDist)} cm) · ${bancos} asientos (error ${cm(error)} cm) · ${repite} triples · ${apoyos} apoyos (máx andar/correr ${cm(patina)}/${cm(corre)} cm) · ${ms.toFixed(3)} ms/persona y paso`);
  console.log(`Salto ${salto.toFixed(2)}° ${cual} · hundimiento ${cm(hunde)} cm · topes ${topes} en ${zancadas.toFixed(1)} zancadas · ajuste vertical ${cm(profundidad)} cm`);
  console.log(`En reposo mínimo ${cm(minQuietos)} cm · charlando ${cm(minCharla)} a ${cm(maxCharla)} cm`);
  if(minQuietos<.8||!Number.isFinite(minCharla)||minCharla<.8||maxCharla>1.3) process.exitCode=1;
  if(salto>=20||hunde>=.015||!bancos||atascos||choques||cruces||repite||!llegadas||!(error<.03&&patina<.02&&corre<.04&&ms<.4)) process.exitCode=1;
}
if(process.argv[1]===fileURLToPath(import.meta.url)){
  if(process.argv[2]) simula(Number(process.argv[2]));
  else {
    const inicio=performance.now();
    for(const semilla of [1,2,3]){
      const r=spawnSync(process.execPath,['--v8-pool-size=1',process.argv[1],String(semilla)],{stdio:'inherit'});
      if(r.status!==0) process.exitCode=1;
    }
    const t=(performance.now()-inicio)/1000;
    console.log(`Tiempo total ${t.toFixed(2)} s`);
    if(t>=60) process.exitCode=1;
  }
}
