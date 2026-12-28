import {Cuerpo,DE_MANO} from '../Cuerpo/cuerpo.mjs'
import datos from 'datos'
const grupos={
  'Paso y carrera':'andar andar_2 andar_3 pasear andar_con_aplomo andar_deprisa andar_despacio andar_dolorido andar_ebrio trotar correr correr_deprisa correr_herido',
  'Cambios de ritmo':'arrancar_a_andar arrancar_a_correr de_andar_a_correr de_correr_a_andar pararse frenar',
  'En reposo':'reposo respirar cambiar_el_peso esperar inquieto sentado sentado_mirando',
  'Conversación':'saludar hablar hablar_alterado hablar_relajado escuchar asentir negar encogerse_de_hombros reir pedir_calma indicar_el_camino aplaudir',
  'Con objetos':'escribir_en_el_movil llamar_por_telefono hacer_una_foto beber tomar_nota llamar_a_la_puerta',
  'Gestos cotidianos':'agacharse bostezar estirar_los_brazos mirar_alrededor pensar rascarse_la_cabeza sacudirse_la_ropa tocarse_el_pelo toser'
}
const etiquetas={andar_2:'Andar · segundo paso',andar_3:'Andar · tercer paso',reir:'Reír',escribir_en_el_movil:'Escribir en el móvil',llamar_por_telefono:'Llamar por teléfono',manos_al_cinturon:'Manos al cinturón'}
function titulo(n){return etiquetas[n]||n[0].toUpperCase()+n.slice(1).replaceAll('_',' ')}
export function llenar(clips,selector){
  const lista=Object.keys(clips)
  const fichas={}
  function recoger(valor,clave){
    if(!valor||typeof valor!=='object')return
    const n=[valor.id,valor.clip,valor.nombre,clave].find(n=>lista.includes(n)||Object.hasOwn(DE_MANO,n))
    if(n)fichas[n]=valor
    else for(const [k,v] of Object.entries(valor))recoger(v,k)
  }
  recoger(datos.catalogo)
  const secciones=new Map()
  for(const n of [...lista,...Object.keys(DE_MANO)]){
    const ficha=fichas[n]
    const grupo=ficha?.grupo||Object.keys(grupos).find(g=>grupos[g].split(' ').includes(n))||'Policía'
    if(!secciones.has(grupo)){
      const opt=document.createElement('optgroup')
      opt.label=grupo;selector.add(opt);secciones.set(grupo,opt)
    }
    const nombre=ficha?.titulo||ficha?.etiqueta||(ficha?.nombre!==n&&ficha?.nombre)||titulo(n)
    secciones.get(grupo).append(new Option(nombre,n))
  }
  selector.value='andar'
  return lista
}
const dialogos={
  hablar:['Bueno, ¿qué te parece si damos una vuelta por la plaza?',{alegria:.2}],
  hablar_relajado:['¡Qué alegría verte por aquí! ¿Cómo te va todo?',{alegria:.91}],
  hablar_alterado:['¡Un momento! ¿No has visto lo que acaba de pasar?',{enfado:.82,miedo:.25}],
  pedir_calma:['Tranquilo, que ya estamos aquí. Cuéntame qué ha pasado.',{miedo:.56}]
}
export function preparar(personas,indice,doble,n){
  const actores=[personas[indice]]
  if(doble)actores.push(personas[indice%2?0:1])
  for(const p of personas)p.ensayo=null
  const referencia=actores[0].datos.clips[n]
  for(const [i,p] of actores.entries()){
    const x=(referencia?.velocidad ? 4.65 : 1.26)+(doble?(i?1:-1)*.62:0)
    const b=p.datos.clips[n],sentado=n.startsWith('sentado')
    const c=p.ensayo=new Cuerpo(p.datos,{semilla:personas.indexOf(p)+13,ritmo:1,x,z:b?.velocidad?-6.25:3.9})
    c.nombre=n
    c.enMarcha=!!b?.velocidad
    c.orden={modo:sentado?'sentado':'quieto',yaw:0,ruta:[],gesto:{nombre:n,id:1,entero:true,bucle:b?.bucle||n==='radio'}}
    const conversacion=dialogos[n]
    if(conversacion){
      const [texto,animo]=conversacion
      c.orden.gesto.segundos=b.segundos
      c.orden.animo=animo
      c.orden.habla={texto,id:1,segundos:Math.min(b.segundos,4)}
      c.orden.mirar={x:x+.15,y:1.62,z:c.z+1.35}
    }
    if(sentado){
      c.orden.asiento={x,z:3.9,yaw:0,altura:.46}
      c.z+=Math.max(.35,Math.min(.42,c.sentZ-c.piesZ))-c.pelvisSent[2]
    }
    // Al caminar juntos se igualan metros por segundo, en el resto se iguala la duración.
    c.escala=n==='beber'?1:b?.velocidad&&b.bucle?referencia.velocidad/b.velocidad:b?b.segundos/referencia.segundos:1
    c.paso(1/60,c.orden)
  }
  return actores
}
export function ensayar(actores,dt){
  for(const {ensayo:c} of actores){
    const tramo=dt*c.escala,pasos=Math.ceil(tramo*60)
    for(let i=0;i<pasos;i++){
      if(c.gestoTerminado===c.orden.gesto.id)c.orden.gesto.id++
      const voz=c.orden.habla
      if(voz&&(!c.voz||c.voz.t>=voz.segundos))voz.id++
      c.paso(tramo/pasos,c.orden)
    }
  }
  // En las transiciones con distinta longitud, centrar el segundo
  // intérprete al terminar la toma, sin alterar los anclajes del motor.
  const a=actores[0].ensayo
  for(const {ensayo:c} of actores){
    const clip=c.d.clips[c.nombre]
    c.zVisible=c.enMarcha&&!clip.bucle?a.z:c.z
  }
}
