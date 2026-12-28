import {Cuerpo} from './cuerpo.mjs';
import {carga, reparto} from './datos.mjs';
import {qrota, mas} from './mates.mjs';

const escenas = [
  ['Andar',1.45,1.22], ['Correr',1.6,.8], ['Esquina',2.45,1.8],
  ['Sentarse',.15,2.4], ['Hablar',.25,4], ['Saludar',.35,3.8], ['Alto',.25,3.8],
];
for (const id of reparto) {
  const d = carga(id);
  for (const [titulo,inicio,dura] of escenas) {
    if(!/Mateo|Lucia/.test(id) && !['Andar','Correr'].includes(titulo)) continue;
    const banco = titulo==='Sentarse', c = new Cuerpo(d,{semilla:5});
    const nombre = {Hablar:'hablar',Saludar:'saludar',Alto:'alto'}[titulo];
    const o = {modo:nombre?'quieto':banco?'sentado':titulo==='Correr'?'correr':'andar',
      ruta:titulo==='Esquina'?[{x:0,z:4},{x:6,z:4}]:[{x:0,z:15}],
      asiento:{x:0,z:-Math.min(.42,Math.max(.35,c.sentZ-c.piesZ)),yaw:0,altura:.46}};
    const fotos=[];
    for (let i=0; fotos.length<10; i++) {
      if(titulo==='Alto') o.mirar={persona:1};
      if (nombre && i===18) o.gesto={nombre,id:1,segundos:4.2};
      if (titulo==='Hablar' && i===18) o.habla={texto:'Escucha, por allí se llega antes. ¿Vamos?',id:1,segundos:4.2};
      c.paso(1/60,o,{ojos:id=>id===1&&({x:.9+.35*Math.sin(i/41),y:1.6,z:2.1})});
      if (i<Math.round(60*(inicio+dura*fotos.length/9))) continue;
      const p=Object.fromEntries(Object.entries(c.b).map(([k,j])=>[k,c.w[j].p]));
      p.nariz=mas(p.Head,qrota(c.w[c.b.Head].q,c.cabF),.15);
      fotos.push({p,apoyos:c.pies.filter((f,j)=>c.puntas[j].apoyo).map(f=>f.l),yaw:c.yaw,z:o.asiento.z-c.z});
    }
    console.log(JSON.stringify({id,titulo,fotos}));
  }
}

// Dos segundos a velocidad sostenida. Las dos tomas arrancan en la misma fase
// de pisada y mantienen su cadencia original a partir de ese instante.
for(const id of reparto){
  const d=carga(id);
  for(const modo of ['andar','correr']){
    const c=new Cuerpo(d,{semilla:5}), original=new Cuerpo(d);
    const clip=d.clips[modo], motor=[], captura=[];
    const o={modo,ruta:[{x:0,z:30}]};
    let fase;
    for(let i=0;i<=240;i++){
      c.paso(1/60,o);
      if(i<120) continue;
      fase??=c.fase%1;
      const t=clip.pisa_izq[0]+fase*clip.segundos+(i-120)/60;
      original.muestra(clip,t,original.q,original.pel);
      captura.push(original.pel[1]*100);
      motor.push(c.pel[1]*100);
    }
    console.log(JSON.stringify({id,modo,captura,motor}));
  }
}
