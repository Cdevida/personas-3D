// Cada grupo se reparte como una baraja. La memoria y las barajas son individuales.
const frases = {
  hola: ['Buenas, ¿qué tal?', 'Hola, ¿cómo va la tarde?', 'Buenas tardes, ¿todo bien?', '¿Qué hay?'],
  abierto: ['¡Hombre, qué alegría!', '¡Anda, si aún queda gente que saluda!', '¡Muy buenas! ¿Cómo lo llevas?', '¡Hola! Menuda tarde se ha quedado.'],
  seco: ['Buenas.', 'Hola, dime.', 'Sí, ¿qué pasa?', 'Te escucho.'],
  conocido: ['¡Anda, tú otra vez!', 'Al final nos hacemos del barrio.', '¡Cuánto tiempo! ¿Dos minutos?', 'Nos vamos a gastar la calle.', 'Ya decía yo que me sonabas.', '¿Otra vuelta, como yo?'],
  temor: ['Dime, pero bajito.', 'Perdona, aún estoy temblando.', 'Quédate aquí un momento, anda.', '¡Qué susto! No te había visto.'],
  enfado: ['Hoy no tengo el día.', 'A ver, que llevo una tarde…', 'Como sea otra queja, me jubilo.', 'Venga, al grano.'],
  nada: ['Ni una mosca.', 'Por aquí, todo tranquilo.', 'He visto pasar la tarde, que ya es bastante.', 'Nada que contar, de momento.', 'Lo normal a estas horas.', 'Aquí no se ha movido ni el aire.'],
  duda: ['No pondría la mano en el fuego.', 'Me suena algo, pero hace ya un rato.', 'Se me mezclan las cosas.', 'Ahora mismo no sabría decirte.'],
  visto: ['Lo he visto desde aquí', 'Lo tenía delante', 'Lo he visto yo', 'Justo estaba mirando'],
  oído: ['He oído algo', 'Por el ruido diría que ha sido esto', 'Me ha llegado el sonido', 'A mí me ha sonado así'],
  contado: ['Me lo han contado', 'Eso dicen por ahí', 'Me han pasado el aviso', 'Por lo que me han dicho'],
  adios: ['¡Hasta luego!', 'Venga, cuídate.', 'Nos vemos por aquí.', 'Que vaya bien.', 'Hasta la próxima.', '¡Con Dios y con sombra!'],
  corto: ['¡Voy fatal de hora!', 'Te dejo, que llego tarde.', 'Luego te cuento, ¿vale?', '¡Que pierdo el bus!'],
  despedida: ['Me voy a casa, que ya toca.', 'Venga, que se nos hace de noche.', 'Dale recuerdos a tu gente.', 'Luego seguimos, ¿eh?'],
  risa: ['¡Eso sí que es tener arte!', 'Me parto contigo.', '¡Si es que somos un cuadro!', 'Anda, qué bueno.'],
  sigue: ['¿Y cómo va la cosa?', 'A ver, sigue, que me interesa.', '¿Y en qué ha quedado eso?', '¿Qué más me cuentas?'],
  respuesta: ['Pues ya me contarás cómo acaba.', 'Vaya tela, ¿eh?', 'Cada día una historia.', 'A mí me pasa cada cosa también…', 'Es que no paramos.', 'Luego dicen que aquí no pasa nada.'],
  llamada: ['¿Me oyes? Voy por la plaza.', 'Soy yo. Sí, ahora puedo hablar.', '¡Por fin te pillo!', 'Dime, que tengo un rato.'],
  final: ['Vale, luego te llamo.', 'Te dejo, que me quedo sin batería.', 'Sí, sí, un beso.', 'Venga, hasta ahora.'],
  susto: ['¡Menudo susto me he llevado!', 'Todavía tengo el corazón a mil.', 'Creía que no lo contaba.', '¡Qué mal rato, por favor!'],
  aviso: ['¿Policía? Hace falta ayuda.', 'Por favor, manden a alguien.', '¿Pueden venir? Hay problemas.', 'Les llamo por un incidente.'],
  observar: ['Voy a echar un vistazo.', 'Un momento, voy a mirar.', 'Vamos a ver qué pasa.', 'Me acerco un poco.'],
  pregunta: ['Buenas, ¿qué ha pasado?', 'Hola, ¿necesitas ayuda?', 'Buenas, ¿algún problema?', '¿Está todo bien por aquí?'],
  calma: ['Vamos a hablar con calma.', 'Respira, que nos entendamos.', 'Tranquilidad, por favor.', 'Vamos por partes, ¿vale?'],
  alto: ['¡Alto! ¡Quédese ahí!', '¡Pare ahora mismo!', '¡Quieto ahí, por favor!', '¡Alto! ¡No se mueva!'],
  radio: ['Cubro la salida.', 'Voy por el otro lado.', 'Recibido, me quedo cerca.', 'Pendiente del cruce.'],
  cierre: ['Fin del aviso. Seguimos de ronda.', 'Sin novedad. Volvemos a la plaza.', 'Cerramos aquí. Cambio.', 'Anotado. Retomamos la ronda.'],
  busca: ['Voy a revisar esta zona.', 'Le he perdido de vista.', 'Miro por aquí al lado.', 'Voy al último punto.'],
  paso: ['¡Cuidado, que vas lanzado!', '¡Ojo, que estoy aquí!', '¡Eh, despacio!', '¡Por poco!'],
  tarea: ['Aquí me tienes', 'Pues ya ves', 'Ahora mismo', 'Para que te hagas una idea']
}

const historias = [
  ['Me he apuntado a cerámica.', 'Mi primer vaso parece un cenicero.', 'Le he puesto asa y ya es taza.', 'Mi madre la usa para los bolis.'],
  ['Tengo un tomate en el balcón.', 'Ya le ha salido una flor.', 'Ha dado un tomate del tamaño de una uva.', 'Nos lo hemos repartido entre cuatro.'],
  ['Estoy aprendiendo a bailar.', 'Ya distingo la izquierda de la derecha.', 'Ayer salí sin pisar a nadie.', 'Ahora me piden que abra el baile.'],
  ['Me han dejado un gato unos días.', 'El gato ya duerme en mi cama.', 'Su dueña viene mañana a por él.', 'Se ha ido y le echo de menos.'],
  ['Voy a pintar el pasillo.', 'He probado seis tonos de blanco.', 'Al final lo he pintado de azul.', 'Ahora parece que vivo en una piscina.'],
  ['Voy a hacer pan en casa.', 'La masa ha ocupado media cocina.', 'El pan pesa dos kilos y medio.', 'De momento sujeta la puerta.'],
  ['Me he comprado una bici de segunda mano.', 'La bici chirría en las cuestas.', 'Le he puesto aceite y va de lujo.', 'Ahora chirrían mis rodillas.'],
  ['Mi hermana se casa en junio.', 'Me ha tocado elegir las flores.', 'La novia es alérgica al polen.', 'Hemos hecho cien rosas de papel.'],
  ['Quiero sacar las fotos del pueblo.', 'He encontrado un carrete del noventa.', 'Sale mi padre con melena.', 'Le he enmarcado la foto para su cumple.'],
  ['Estoy montando una estantería.', 'Me sobran ocho tornillos.', 'He vuelto a leer las instrucciones.', 'Era una cómoda.'],
  ['Me he apuntado a la carrera del barrio.', 'Ya aguanto diez minutos sin parar.', 'Hoy he llegado hasta el puente.', 'He terminado justo detrás de mi abuela.'],
  ['Hemos montado un coro en el bloque.', 'Ensayamos los jueves en el bajo.', 'El del ático se sabe todas las letras.', 'Debutamos en la fiesta del patio.']
]

const distancia = (a,b) => Math.hypot(a.x-b.x,a.z-b.z)
const giro = (a,b) => Math.atan2(b.x-a.x,b.z-a.z)
const punto = ({x,z}) => ({x,z})
const mover = (p,yaw,d) => ({x:p.x+d*Math.sin(yaw),z:p.z+d*Math.cos(yaw)})
const acotar = n => Math.max(0,Math.min(1,n))
function generador(semilla) {
  let n=2166136261
  for(const c of String(semilla)) n=Math.imul(n^c.charCodeAt(0),16777619)
  return () => {
    n=(Math.imul(n,1664525)+1013904223)>>>0
    return n/4294967296
  }
}

// Intersección del segmento en coordenadas locales de cada obstáculo.
function cartografia(calle) {
  const {minX,maxX,minZ,maxZ}=calle.limites
  const dentro=(p,m)=>p.x>=minX+m && p.x<=maxX-m && p.z>=minZ+m && p.z<=maxZ-m
  const formas=calle.obstaculos.map(o=>({...o,c:Math.cos(o.yaw||0),s:Math.sin(o.yaw||0)}))
  function libre(a,b,m=.32) {
    if(m && !dentro(b,m)) return false
    const dx=b.x-a.x,dz=b.z-a.z
    for(const o of formas) {
      if(!m && o.alto<1.55) continue
      const x=a.x-o.x,z=a.z-o.z
      if(o.tipo==='circulo') {
        const t=acotar(-(x*dx+z*dz)/(dx*dx+dz*dz||1))
        if((x+t*dx)**2+(z+t*dz)**2<=(o.radio+m)**2) return false
      } else {
        const u=x*o.c-z*o.s,v=x*o.s+z*o.c
        const du=dx*o.c-dz*o.s,dv=dx*o.s+dz*o.c
        const h=o.ancho/2+m,k=o.fondo/2+m
        let inicio=0,fin=1
        if(!du) { if(Math.abs(u)>h) continue }
        else {
          inicio=Math.max(0,((du>0?-h:h)-u)/du)
          fin=Math.min(1,((du>0?h:-h)-u)/du)
          if(inicio>fin) continue
        }
        if(!dv) { if(Math.abs(v)>k) continue }
        else if(Math.max(inicio,((dv>0?-k:k)-v)/dv)>Math.min(fin,((dv>0?k:-k)-v)/dv)) continue
        return false
      }
    }
    return true
  }
  const puntos=calle.puntos.filter(p=>libre(p,p))
  const indice=new Map(puntos.map(p=>[p.id,p]))
  const enlaces=new Map()
  function vecinos(p) {
    if(!enlaces.has(p)) enlaces.set(p,p.vecinos.map(id=>indice.get(id)).filter(q=>q&&libre(p,q)))
    return enlaces.get(p)
  }
  function cerca(p) {
    if(libre(p,p)) return punto(p)
    for(let d=.15;d<=3;d+=.15) for(let i=0;i<16;i++){
      const q=mover(p,i*Math.PI/8,d)
      if(libre(q,q)) return q
    }
    return puntos.reduce((a,b)=>!a||distancia(b,p)<distancia(a,p)?b:a,null)
  }
  function ruta(a,b) {
    if(!b) return []
    if(libre(a,b)) return [punto(b)]
    // A* con dos extremos virtuales. Se conectan a los puntos visibles.
    const abiertos=new Set(),coste=new Map(),antes=new Map(),estimacion=new Map()
    function añadir(p,q,g) {
      if(g>=(coste.get(q)??Infinity)) return
      coste.set(q,g)
      antes.set(q,p)
      estimacion.set(q,g+distancia(q,b))
      abiertos.add(q)
    }
    for(const p of puntos) if(libre(a,p)) añadir(a,p,distancia(a,p))
    while(abiertos.size) {
      let p
      for(const q of abiertos) if(!p||estimacion.get(q)<estimacion.get(p)) p=q
      if(libre(p,b)) {
        const camino=[b]
        while(p!==a) { camino.push(p); p=antes.get(p) }
        const salida=[]
        while(camino.length) {
          const i=camino.findIndex(q=>libre(p,q))
          if(i<0) return []
          p=camino[i]
          salida.push(punto(p))
          camino.length=i
        }
        return salida
      }
      abiertos.delete(p)
      for(const q of vecinos(p)) añadir(p,q,coste.get(p)+distancia(p,q))
    }
    return []
  }
  return {libre,puntos,indice,cerca,ruta}
}

const tareas={
  paseo:'paseo para despejarme', prisa:'voy deprisa, que llego tarde', banco:'descanso un poco, que llevo todo el día de pie',
  movil:'miro si me han escrito', llamada:'llamo para contar las novedades', fuente:'voy a beber, que tengo sed',
  escaparate:'miro si han cambiado los precios', quiosco:'echo un ojo a las portadas', parada:'espero el autobús para ir a casa',
  portal:'llamo para ver si hay alguien', foto:'quiero guardar un recuerdo de la plaza', estirar:'me estiro para soltar la espalda',
  charla:'me pongo al día con la gente', patrulla:'doy una vuelta para vigilar la zona', observar:'me acerco para ver qué pasa',
  preguntar:'pregunto para aclarar lo ocurrido', alto:'doy el alto porque no hacen caso', perseguir:'sigo a quien huye del incidente',
  buscar:'busco por donde se perdió la pista', nota:'apunto los datos del aviso', radio:'doy parte para cerrar el aviso',
  refugio:'busco dónde guarecerme de la lluvia', huir:'me alejo porque tengo miedo', avisar:'pido ayuda por lo que acaba de pasar',
  maquina:'miro si queda agua en la máquina', apoyo:'paro un rato para descansar', saludo:'devuelvo el saludo por educación'
}
const acciones={
  banco:['sentado','sentado_mirando'],movil:['escribir_en_el_movil','pensar'],llamada:['llamar_por_telefono','hablar_relajado','llamar_por_telefono'],
  fuente:['beber','sacudirse_la_ropa'],escaparate:['pensar','negar'],quiosco:['mirar_alrededor','asentir'],
  parada:['esperar','cambiar_el_peso','inquieto'],portal:['llamar_a_la_puerta','esperar'],foto:['hacer_una_foto','asentir'],
  estirar:['estirar_los_brazos','respirar'],maquina:['agacharse','encogerse_de_hombros'],apoyo:['reposo','bostezar'],
  refugio:['sacudirse_la_ropa','esperar'],avisar:['llamar_por_telefono'],saludo:['saludar']
}
const reposos=['respirar','reposo','cambiar_el_peso','mirar_alrededor','esperar','inquieto','bostezar','toser','tocarse_el_pelo','rascarse_la_cabeza']
const sucesos={ruido:'un ruido raro',golpe:'un golpe',robo:'un robo',lluvia:'lluvia',escampa:'un claro entre las nubes',saludo:'un saludo',aviso:'un aviso',amenaza:'una amenaza',corre:'alguien corriendo',normal:'un transeúnte',manosArriba:'alguien con las manos en alto'}
const esCaso=t=>['golpe','robo','amenaza','aviso','ruido'].includes(t)
const grave=t=>['golpe','robo','amenaza'].includes(t)
const agente=p=>p.oficio==='policia'

export function crearMundo({calle,personas,semilla=1}) {
  const mapa=cartografia(calle)
  const elegir=(p,lista)=>lista[Math.floor(p.azar()*lista.length)]
  const gente=personas.map((datos,i)=>{
    const {x,z,yaw,id}=datos
    const azar=generador(semilla+'|'+id)
    const animo={calma:1,alegria:0,enfado:0,miedo:0}
    const rasgos={valentia:.5,sociabilidad:.5,paciencia:.5,curiosidad:.5,autoridad:.5,...datos.rasgos}
    const hilos=Array.from({length:3},(_,j)=>({historia:historias[(3*i+j)%historias.length],paso:0}))
    return {...datos,rasgos,azar,hilos,hilo:0,bolsas:new Map(),conocidos:new Map(),recientes:[],sabe:[],pendientes:[],
      necesidades:{energia:.5+azar()*.5,sed:azar(),prisa:azar(),curiosidad:azar(),trato:azar()},
      horario:{inicio:azar()*180,periodo:180+azar()*120},ultima:{},actividad:'',explica:'Me sitúo en la calle.',
      cuerpo:{x,z,yaw,velocidad:0,sentado:false,gestoTerminado:null,atascado:0},
      orden:{modo:'quieto',estilo:'normal',ruta:[],yaw:null,mirar:null,gesto:null,habla:null,animo,sitio:null},
      siguiente:(i+.5)*.1/personas.length,fin:0,finGesto:0,finHabla:0,desde:0,mirada:0,conversando:0,
      ultimoVisto:-Infinity,saludarDesde:0,ceder:0,desvio:0,patrulla:0,ronda:0,ultimaAlerta:-Infinity}
  })
  const porId=new Map(gente.map(p=>[p.id,p]))
  const policias=gente.filter(agente).sort((a,b)=>Number(/oficial|mando/i.test(b.rango))-Number(/oficial|mando/i.test(a.rango))||b.rasgos.autoridad-a.rasgos.autoridad)
  const mando=policias[0]
  const circuito=calle.patrulla.map(id=>mapa.indice.get(id)).filter(Boolean)
  const sitios=calle.objetos.flatMap(o=>o.sitios.map((s,indice)=>{
    // La animación resuelve el último tramo entre los pies y el asiento.
    const pies=o.tipo==='banco'?mover(s,s.yaw,.8):s
    return {tipo:o.tipo,objeto:o.id,indice,s,destino:mapa.cerca(pies),ocupante:null}
  }))
  const mundo={personas:gente,visitante:null,paso,suceso,hablar}
  let tiempo=0,serie=0,caso=null

  function frase(p,grupo) {
    let bolsa=p.bolsas.get(grupo)
    if(!bolsa?.length) {
      bolsa=[...frases[grupo]]
      p.bolsas.set(grupo,bolsa)
    }
    return bolsa.splice(Math.floor(p.azar()*bolsa.length),1)[0]
  }
  function historia(p) {
    const h=p.hilos[p.hilo]
    const texto=h.historia[h.paso++]
    if(h.paso===h.historia.length) { h.paso=0; p.hilo=(p.hilo+1)%3 }
    return texto
  }
  function decir(p,texto) {
    const segundos=Math.max(2,Math.min(5,texto.length/14))
    p.orden.habla={texto,id:++serie,segundos}
    p.finHabla=tiempo+segundos
    return texto
  }
  function gesto(p,nombre,duracion=2.2+p.azar()*2.5) {
    p.gestoPendiente=null
    if(!nombre||p.recientes.slice(-2).every(g=>g===nombre)&&p.recientes.length>=2)
      nombre=elegir(p,reposos.filter(g=>!p.recientes.includes(g)))
    // Dos personas próximas nunca arrancan el mismo gesto a la vez.
    if(gente.some(q=>q!==p&&q.orden.gesto?.nombre===nombre&&
        tiempo-q.inicioGesto<.19&&distancia(q.cuerpo,p.cuerpo)<2)) {
      p.gestoPendiente={nombre,duracion,cuando:tiempo+.2+p.azar()*.15}
      return
    }
    p.inicioGesto=tiempo
    p.recientes.push(nombre)
    if(p.recientes.length>3) p.recientes.shift()
    p.orden.gesto={nombre,id:++serie,bucle:false}
    p.finGesto=tiempo+Math.min(11.8,Math.max(2,duracion))
  }
  function mirar(p,q,duracion=2) {
    p.orden.mirar=q.cuerpo?{persona:q.id}:{x:q.x,y:1.55,z:q.z}
    p.mirada=tiempo+duracion
  }
  function emocion(p,nombre,n) {
    const a=p.orden.animo
    a[nombre]=acotar(a[nombre]+n)
    a.calma=1-Math.max(a.enfado,a.miedo)
  }
  function conoce(p,id) {
    const veces=p.conocidos.get(id)||0
    p.conocidos.set(id,veces+1)
    return veces>0
  }
  function bienvenida(p,conocido) {
    const a=p.orden.animo
    return frase(p,a.miedo>.4?'temor':a.enfado>.5?'enfado':conocido?'conocido':p.rasgos.sociabilidad>.65?'abierto':p.rasgos.sociabilidad<.3?'seco':'hola')
  }
  function hablar(id,tema) {
    const p=porId.get(id)
    if(!p) return null
    const a=p.orden.animo
    let texto,nombre=a.miedo>.35||a.enfado>.5?'hablar_alterado':a.alegria>.35?'hablar_relajado':'hablar'
    if(tema==='hola') {
      texto=bienvenida(p,conoce(p,'visitante'))
      emocion(p,'alegria',.15+p.rasgos.sociabilidad*.4)
      nombre='saludar'
    } else if(tema==='que_haces') {
      texto=a.miedo>.45?frase(p,'temor'):p.actividad==='prisa'?frase(p,'corto'):
        frase(p,'tarea')+', '+(tareas[p.actividad]||'acabo de llegar')+'.'
    } else if(tema==='has_visto_algo') {
      const dato=p.sabe.find(f=>esCaso(f.tipo))||p.sabe.find(f=>!['normal','saludo'].includes(f.tipo))
      texto=!dato?frase(p,'nada'):dato.certeza<.28?frase(p,'duda'):frase(p,dato.origen)+', '+sucesos[dato.tipo]+'.'
      nombre=dato?'indicar_el_camino':'encogerse_de_hombros'
    } else if(tema==='adios') texto=frase(p,'adios'),nombre='saludar'
    else return null
    if(mundo.visitante&&ve(p,mundo.visitante)) mirar(p,mundo.visitante,3)
    p.conversando=tiempo+(tema==='adios'?2:3)
    gesto(p,nombre)
    return decir(p,texto)
  }

  function ve(p,q,mueve=false) {
    const c=p.cuerpo,d=distancia(c,q)
    return d<=28 && (d<.001||Math.cos(giro(c,q)-c.yaw)>= (mueve&&d<=5?-1e-12:Math.cos(55*Math.PI/180))) && mapa.libre(c,q,0)
  }
  function recordar(p,e,origen,certeza) {
    const f={...punto(e),tipo:e.tipo,autor:origen==='oído'?null:e.autor,hora:e.hora??tiempo,origen,certeza:certeza??(origen==='visto'?1:origen==='oído'?.7:.55)}
    // Las observaciones de seguimiento no deben expulsar el motivo del aviso.
    if(origen==='visto'&&f.autor==='visitante'&&p.sabe[0]?.tipo===f.tipo&&
       p.sabe[0].autor===f.autor&&p.sabe[0].origen===origen&&tiempo-p.sabe[0].hora<1)
      p.sabe.shift()
    p.sabe.unshift(f)
    if(p.sabe.length>40) p.sabe.pop()
    return f
  }
  function encolar(p,f) {
    p.pendientes.push({f,cuando:tiempo+.2+p.azar()*.4})
    mirar(p,f,.8)
  }
  function suceso(e) {
    for(const p of gente) {
      if(e.autor===p.id) continue
      const visto=ve(p,e)
      if(!visto && distancia(p.cuerpo,e)>Math.max(0,e.fuerza??1)*14) continue
      encolar(p,recordar(p,e,visto?'visto':'oído'))
    }
  }

  function soltar(p) {
    if(p.reserva) p.reserva.ocupante=null
    p.reserva=null
    p.orden.sitio=null
    if(p.pareja) {
      const q=porId.get(p.pareja)
      if(q?.pareja===p.id) { q.pareja=null; q.fin=tiempo }
    }
    if(p.grupo) {
      const grupo=p.grupo
      for(const id of grupo.ids) {
        const q=porId.get(id)
        q.grupo=null
        q.fin=tiempo
        q.orden.ruta=[]
      }
    }
  }
  function iniciar(p,t,duracion) {
    soltar(p)
    p.actividad=t
    p.explica=tareas[t][0].toUpperCase()+tareas[t].slice(1)+'.'
    p.desde=tiempo
    p.ultima[t]=tiempo
    p.fin=tiempo+duracion
    p.fase=0
    p.destino=null
    p.desvio=0
    p.espera=0
    p.gestoPendiente=null
    p.pareja=null
    Object.assign(p.orden,{ruta:[],modo:'quieto',yaw:null,gesto:null,estilo:'normal'})
  }
  function ir(p,d,modo='andar',estilo='normal') {
    const o=p.orden
    p.destino=d
    o.ruta=mapa.ruta(p.cuerpo,d)
    o.modo=o.ruta.length?modo:'quieto'
    o.estilo=estilo
    p.marcha=modo
    return !!o.ruta.length
  }
  function parar(p) {
    p.orden.ruta=[]
    p.orden.modo='quieto'
    p.destino=null
  }
  function llegada(p,m=.19) {
    return !p.destino||distancia(p.cuerpo,p.destino)<m
  }
  function escapar(p,f) {
    iniciar(p,'huir',12)
    const opuesto=giro(f,p.cuerpo)
    const salida=mapa.cerca(mover(p.cuerpo,opuesto,7))
    const opciones=mapa.puntos.filter(q=>distancia(q,f)>distancia(p.cuerpo,f)+3)
    const destino=salida&&distancia(salida,p.cuerpo)>2?salida:elegir(p,opciones)
    ir(p,destino,'correr','prisa')
    decir(p,frase(p,'susto'))
    gesto(p,'hablar_alterado')
  }

  // El parte contiene una instantánea. Solo un nuevo testigo puede actualizarla.
  function informar(p,f,telefono=false) {
    if(!mando||tiempo-f.hora>=40) return
    if(caso&&caso.hora>=f.hora&&!(caso.hora===f.hora&&!caso.identificado&&
        f.origen==='visto'&&f.autor==='visitante'&&grave(f.tipo))) return
    const dato={...f}
    if(telefono&&p.azar()>.5+p.rasgos.curiosidad*.35) {
      Object.assign(dato,mover(f,p.azar()*2*Math.PI,1.8))
      dato.autor=null
    }
    for(const q of policias) if(q!==p) recordar(q,dato,'contado')
    const identificado=dato.autor==='visitante'&&f.origen!=='oído'&&grave(f.tipo)
    if(caso&&caso.identificado&&!identificado) return
    caso={lugar:punto(dato),hora:f.hora,identificado,motivo:grave(f.tipo),fase:'',llegadas:new Set()}
    cambiarFase('observar')
  }
  function cambiarFase(fase) {
    caso.fase=fase
    caso.desde=tiempo
    for(const p of policias) {
      const segundo=p!==mando
      iniciar(p,fase,Infinity)
      p.objetivo=null
      if(fase==='observar') {
        mirar(p,caso.lugar)
        gesto(p,'mirar_alrededor')
        if(!segundo) decir(p,frase(p,'observar'))
      } else if(fase==='preguntar') {
        gesto(p,segundo?'manos_al_cinturon':'saludar')
        if(!segundo) decir(p,frase(p,'pregunta'))
      } else if(fase==='alto') {
        gesto(p,segundo?'manos_al_cinturon':'alto',3)
        if(!segundo) decir(p,frase(p,'alto'))
      } else if(fase==='perseguir'&&segundo) {
        gesto(p,'radio')
        decir(p,frase(p,'radio'))
      } else if(fase==='buscar') {
        if(!segundo) decir(p,frase(p,'busca'))
      } else if(fase==='nota') gesto(p,segundo?'mirar_alrededor':'tomar_nota',4)
      else if(fase==='radio') {
        const emite=p===(policias[1]||mando)
        gesto(p,emite?'radio':'asentir',3)
        if(emite) decir(p,frase(p,'cierre'))
      }
    }
  }
  function seguir(p,d,modo='andar',estilo='aplomo') {
    if(!d) return
    if(!p.objetivo||distancia(p.objetivo,d)>.45||!p.orden.ruta.length&&distancia(p.cuerpo,d)>.35) {
      p.objetivo=punto(d)
      ir(p,mapa.cerca(d),modo,estilo)
    }
  }
  function servicio(p) {
    const jefe=p===mando,v=mundo.visitante
    const fase=caso.fase,t=tiempo-caso.desde
    const visible=caso.identificado&&v&&ve(p,v,Math.hypot(v.vx,v.vz)>.2)
    if(visible && !['nota','radio'].includes(fase)) {
      caso.lugar=punto(v)
      caso.hora=tiempo
      caso.actitud=v.actitud
      caso.rumbo=Math.atan2(v.vx,v.vz)
      caso.huye=v.actitud==='corre'&&Math.hypot(v.vx,v.vz)>.4&&
        (v.x-mando.cuerpo.x)*v.vx+(v.z-mando.cuerpo.z)*v.vz>0
      mirar(p,v)
    }
    const sitio=caso.lugar,perdido=tiempo-caso.hora
    if(visible&&tiempo-(p.ultimoParte??-1)>.75) {
      recordar(p,{...v,autor:'visitante',tipo:v.actitud},'visto')
      p.ultimoParte=tiempo
    }
    const cerca=distancia(p.cuerpo,sitio)<3
    if(jefe&&perdido>=40&&!['nota','radio'].includes(fase)) return cambiarFase('nota')
    if(fase==='observar'||fase==='preguntar'||fase==='alto') {
      const angulo=giro(sitio,mando.cuerpo)+(jefe?0:1.15*policias.indexOf(p))
      const pos=mover(sitio,angulo,jefe?1.45:2.1)
      if(distancia(p.cuerpo,pos)>.32) seguir(p,pos)
      else parar(p)
      p.orden.yaw=giro(p.cuerpo,sitio)
      if(!jefe) return
      if(fase==='observar'&&t>=2.2&&(cerca||t>6)) {
        cambiarFase(perdido>1&&caso.identificado?'buscar':'preguntar')
      } else if(fase==='preguntar') {
        if(!p.fase&&t>=2.6) {
          p.fase++
          decir(p,frase(p,'calma'))
          gesto(p,'pedir_calma')
        }
        if(t>=5.2) cambiarFase(!caso.identificado||perdido>1?'buscar':
          caso.motivo&&(caso.actitud==='amenaza'||caso.huye)?'alto':'nota')
      } else if(fase==='alto'&&t>=2.5) {
        if(perdido>1) cambiarFase('buscar')
        else if(caso.huye&&caso.motivo) cambiarFase('perseguir')
        else if(caso.actitud!=='amenaza'||t>=9) cambiarFase('nota')
      }
    } else if(fase==='perseguir') {
      if(jefe&&perdido>.55) return cambiarFase('buscar')
      if(jefe&&visible&&!caso.huye) return cambiarFase('preguntar')
      seguir(p,jefe?sitio:mover(sitio,caso.rumbo,3),'correr','prisa')
    } else if(fase==='buscar') {
      if(jefe&&perdido<.2&&caso.identificado) return cambiarFase('observar')
      if(!caso.llegadas.has(p.id)) {
        seguir(p,sitio,'trotar','prisa')
        if(llegada(p,.38)) { caso.llegadas.add(p.id); parar(p); gesto(p,'mirar_alrededor') }
      } else if(!p.orden.gesto&&llegada(p)) {
        const sector=policias.indexOf(p)*2*Math.PI/policias.length
        ir(p,mapa.cerca(mover(sitio,sector+p.azar()*1.3,3+p.azar()*4)))
        gesto(p,'mirar_alrededor')
      }
    } else if(jefe&&fase==='nota'&&t>=4) cambiarFase('radio')
    else if(jefe&&fase==='radio'&&t>=3) {
      caso=null
      for(const q of policias) q.fin=tiempo
    }
  }

  function reaccion(p,f) {
    const r=p.rasgos
    if(f.tipo==='lluvia'||f.tipo==='escampa') {
      p.llueve=f.tipo==='lluvia'
      if(!p.llueve&&p.actividad==='refugio'||p.llueve&&!p.grupo) p.fin=tiempo
    } else if(f.tipo==='saludo') {
      emocion(p,'alegria',.4)
      if(!(caso&&agente(p))) {
        gesto(p,'saludar')
        decir(p,bienvenida(p,conoce(p,f.autor)))
      }
    } else if(esCaso(f.tipo)) {
      emocion(p,'miedo',(grave(f.tipo)?1:.35)*(1-.78*r.valentia))
      emocion(p,'enfado',grave(f.tipo) ? .6*r.autoridad : .08)
      if(agente(p)) informar(p,f)
      else if(grave(f.tipo)) {
        p.comentar=true
        if(!['huir','avisar','charla'].includes(p.actividad)) p.retomar=p.actividad
        p.incidente=f
        if(r.valentia+r.sociabilidad+p.azar()>.95) {
          iniciar(p,'avisar',7)
          decir(p,frase(p,'aviso'))
        } else escapar(p,f)
      } else gesto(p,'mirar_alrededor')
    } else if(f.tipo==='normal'||f.tipo==='corre'||f.tipo==='manosArriba') {
      if(caso&&agente(p)) return
      if(f.tipo==='normal'&&(p.encuentros===2||r.sociabilidad>p.azar())&&distancia(p.cuerpo,f)<6&&tiempo>p.saludarDesde) {
        gesto(p,'saludar')
        decir(p,bienvenida(p,conoce(p,'visitante')||p.encuentros>1))
        p.saludarDesde=tiempo+10
      } else if(f.tipo==='corre') gesto(p,'inquieto')
      else if(f.tipo==='manosArriba') gesto(p,'encogerse_de_hombros')
    }
  }
  function percibir(p) {
    const v=mundo.visitante
    p.veVisitante=!!v&&ve(p,v,Math.hypot(v.vx,v.vz)>.15)
    if(p.veVisitante) {
      if(tiempo-p.ultimoVisto>2||p.actitud!==v.actitud) {
        const f=recordar(p,{...v,tipo:v.actitud,autor:'visitante'},'visto')
        if(tiempo-p.ultimoVisto>2) p.encuentros=(p.encuentros||0)+1
        if(v.actitud!=='amenaza'||tiempo-p.ultimaAlerta>15) {
          encolar(p,f)
          if(v.actitud==='amenaza') p.ultimaAlerta=tiempo
        }
      }
      p.ultimoVisto=tiempo
      p.actitud=v.actitud
      if(distancia(p.cuerpo,v)<6+12*p.rasgos.curiosidad) mirar(p,v,.65)
    }
    for(let i=0;i<p.pendientes.length;) {
      const {f,cuando}=p.pendientes[i]
      if(tiempo<cuando) i++
      else { p.pendientes.splice(i,1); reaccion(p,f) }
    }
  }

  function disponible(q) {
    return !(caso&&agente(q))&&!q.grupo&&!q.reserva&&q.conversando<=tiempo&&
      !['avisar','huir','patrulla'].includes(q.actividad)&&!q.orden.habla
  }
  function reunir(p) {
    const otros=gente.filter(q=>q!==p&&disponible(q)&&distancia(p.cuerpo,q.cuerpo)<10)
      .sort((a,b)=>Number(agente(a))-Number(agente(b))||distancia(a.cuerpo,p.cuerpo)-distancia(b.cuerpo,p.cuerpo))
    if(!otros.length) return false
    const miembros=[p,...otros.slice(0,p.azar()<.48?2:1)]
    const n=miembros.length
    for(let i=0;i<8;i++) {
      const angulo=giro(p.cuerpo,otros[0].cuerpo)+i*Math.PI/4
      const posiciones=[punto(p.cuerpo),mover(p.cuerpo,angulo,1.3)]
      if(n===3) posiciones.push(mover(p.cuerpo,angulo+Math.PI/3,1.3))
      if(posiciones.some((d,j)=>!mapa.libre(p.cuerpo,d)||!mapa.ruta(miembros[j].cuerpo,d).length)) continue
      const grupo={ids:miembros.map(q=>q.id),turno:0,cuando:0}
      miembros.forEach((q,j)=>{
        iniciar(q,'charla',40)
        q.grupo=grupo
        ir(q,posiciones[j])
        q.orden.yaw=giro(posiciones[j],posiciones[(j+1)%n])+(n===3?Math.PI/6:.24)
      })
      return true
    }
    return false
  }
  function conversar(p) {
    const g=p.grupo,miembros=g.ids.map(id=>porId.get(id))
    if(llegada(p,.095)) parar(p)
    if(p!==miembros[0]||g.cuando>tiempo||miembros.some(q=>q.destino||q.orden.habla)) return
    const n=miembros.length,i=g.turno++,hablante=miembros[i%n]
    if(i===n+3) {
      for(const q of miembros) {
        q.necesidades.trato=0
        q.grupo=null
        q.fin=tiempo
      }
      return
    }
    const oyente=miembros[(i+1)%n]
    let texto
    if(i===0) {
      texto=bienvenida(p,conoce(p,oyente.id))
      for(const q of miembros) for(const otro of miembros) if(q!==otro&&(q!==p||otro!==oyente)) conoce(q,otro.id)
    } else if(i===1) texto=frase(hablante,'sigue')
    else if(i===2) {
      if(hablante.comentar) {
        texto=frase(hablante,'susto')
        hablante.comentar=false
        if(hablante.incidente) for(const q of miembros) if(q!==hablante) {
          const dato=recordar(q,hablante.incidente,'contado')
          if(agente(q)&&tiempo-dato.hora<40) encolar(q,dato)
        }
      } else texto=historia(hablante)
    } else texto=frase(hablante,i===n+2?'despedida':i===4?'risa':'respuesta')
    decir(hablante,texto)
    g.cuando=hablante.finHabla+.25
    for(const q of miembros) {
      mirar(q,q===hablante?oyente:hablante,5)
      emocion(q,'alegria',.12)
      gesto(q,i===n+2?'saludar':q===hablante?(i?'hablar_relajado':'saludar'):i%2?'asentir':'escuchar',g.cuando-tiempo)
    }
  }

  function patrullar(p) {
    const compañero=policias.find(q=>q!==p&&disponible(q)&&q.fin-tiempo<6)
    if(policias.length>1&&!compañero) return false
    const red=circuito.length?circuito:mapa.puntos
    if(!red.length) return false
    let d=red[p.patrulla++%red.length]
    if(distancia(p.cuerpo,d)<2) d=red[p.patrulla++%red.length]
    const angulo=giro(p.cuerpo,d)
    const lateral=angulo+Math.PI/2
    const pareja=compañero&&mapa.cerca(mover(d,lateral,1.3))
    if(!mapa.ruta(p.cuerpo,d).length) return false
    if(compañero&&(!pareja||!mapa.ruta(compañero.cuerpo,pareja).length)) return false
    iniciar(p,'patrulla',72)
    p.tramos=Math.min(red.length,7)
    ir(p,d,'andar','aplomo')
    if(pareja) {
      iniciar(compañero,'patrulla',72)
      compañero.patrulla=p.patrulla
      p.pareja=compañero.id
      compañero.pareja=p.id
      p.guia=true
      compañero.guia=false
      ir(compañero,pareja,'andar','aplomo')
    } else p.pareja=null
    return true
  }
  function ronda(p) {
    const q=porId.get(p.pareja)
    if(q&&q.actividad!=='patrulla') { p.fin=tiempo; return }
    if(q?.actividad==='patrulla'&&q.pareja===p.id&&p.guia&&p.orden.ruta.length) {
      const angulo=giro(p.cuerpo,p.orden.ruta[0])
      const costado=mover(p.cuerpo,angulo+Math.PI/2,1.3)
      if(distancia(q.cuerpo,costado)>2) {
        p.orden.modo='quieto'
        if(tiempo>p.ronda) {
          ir(q,mapa.cerca(costado),'trotar','prisa')
          p.ronda=tiempo+1
        }
      } else {
        p.orden.modo='andar'
        if(tiempo>p.ronda) {
          ir(q,mapa.cerca(mover(costado,angulo,Math.min(3,distancia(p.cuerpo,p.orden.ruta[0])))),'andar','aplomo')
          p.ronda=tiempo+.7
        }
      }
    }
    if(llegada(p)&&(!q||q.actividad!=='patrulla'||p.guia)) {
      if(q&&q.pareja===p.id&&q.actividad==='patrulla') {
        if(--p.tramos>0&&tiempo+3<p.fin) {
          const red=circuito.length?circuito:mapa.puntos
          const d=red[p.patrulla++%red.length]
          q.patrulla=p.patrulla
          p.ronda=0
          if(ir(p,d,'andar','aplomo')) return
        }
        q.fin=tiempo
      }
      p.fin=tiempo
    }
  }
  function elegirPlan(p) {
    const n=p.necesidades,r=p.rasgos
    const cita=(tiempo+p.horario.inicio)%p.horario.periodo<26
    const valor={
      paseo:.42,prisa:.95*n.prisa+(cita ? .8 : 0),banco:1.55*(1-n.energia),fuente:1.5*n.sed,
      movil:.28+.42*(1-r.paciencia),llamada:.21+.7*n.trato,escaparate:.15+.67*n.curiosidad,
      quiosco:.2+.66*n.curiosidad,parada:.24+.25*r.paciencia,portal:.32,foto:.12+.5*r.curiosidad,
      estirar:.18+.51*(1-n.energia),charla:.16+.78*n.trato+.24*r.sociabilidad,
      maquina:.1+.72*n.sed,apoyo:.16+.55*(1-n.energia),refugio:p.llueve?2.1:-10
    }
    if(agente(p)) valor.patrulla=1.18
    // Tras un susto se intenta recuperar la tarea, solicitando otra vez el sitio.
    if(p.retomar&&p.orden.animo.miedo<.25) {
      if(p.retomar in valor) valor[p.retomar]+=3
      p.retomar=null
    }
    const opciones=Object.keys(valor).map(t=>({t,u:valor[t]+p.azar()*.53-
      1.15*acotar(1-(tiempo-(p.ultima[t]??-200))/95)-(t===p.actividad ? .8 : 0)})).sort((a,b)=>b.u-a.u)
    for(const {t} of opciones) {
      if(t==='charla') { if(reunir(p)) return; continue }
      if(t==='patrulla') { if(patrullar(p)) return; continue }
      if(t==='paseo'||t==='prisa') {
        const d=elegir(p,t==='prisa'&&calle.entradas.length&&p.azar()<.5?calle.entradas:mapa.puntos)
        if(!d||distancia(d,p.cuerpo)<2) continue
        iniciar(p,t,50)
        if(ir(p,mapa.cerca(d),t==='prisa'?'trotar':'andar',t)) return
        continue
      }
      if(['movil','llamada','estirar','foto'].includes(t)) { iniciar(p,t,18); return }
      const libres=sitios.filter(s=>!s.ocupante&&s.destino&&(t===s.tipo||t==='refugio'&&['portal','parada'].includes(s.tipo)))
      if(!libres.length) continue
      const sitio=elegir(p,libres)
      iniciar(p,t,55)
      if(!ir(p,sitio.destino)) continue
      sitio.ocupante=p.id
      p.reserva=sitio
      p.orden.sitio={objeto:sitio.objeto,indice:sitio.indice}
      p.orden.yaw=sitio.s.yaw
      return
    }
    iniciar(p,'estirar',10)
  }
  function rutina(p) {
    if(tiempo>=p.fin||p.actividad==='charla'&&!p.grupo) elegirPlan(p)
    const t=p.actividad,o=p.orden,n=p.necesidades
    if(t==='charla') return conversar(p)
    if(t==='patrulla') return ronda(p)
    if(t==='banco'&&p.cuerpo.sentado) parar(p)
    if(!llegada(p,p.reserva?.tipo==='banco' ? .11 : .16)) return
    parar(p)
    if(t==='banco') o.modo='sentado'
    if(o.gesto||p.gestoPendiente) return
    const accion=acciones[t]?.[p.fase]
    if(!accion) {
      if(t==='avisar') {
        informar(p,p.incidente,true)
        if(o.animo.miedo>.4) return escapar(p,p.incidente)
      }
      if(t==='prisa') n.prisa=0
      if(['banco','apoyo','estirar'].includes(t)) n.energia=1
      if(['fuente','maquina'].includes(t)) n.sed=0
      if(['foto','escaparate','quiosco','movil'].includes(t)) n.curiosidad=0
      if(t==='llamada') n.trato=0
      p.fin=tiempo
      return
    }
    if(t==='llamada') {
      if(o.habla) return
      decir(p,p.fase===1?historia(p):frase(p,p.fase?'final':'llamada'))
    }
    if(p.reserva) mirar(p,mover(p.reserva.destino,p.reserva.s.yaw,1),3)
    gesto(p,accion,t==='banco'||t==='parada'?5+4*p.azar():2.5+2*p.azar())
    p.fase++
  }

  // Predicción lineal del instante de máxima proximidad durante el próximo segundo.
  function evitar(p) {
    const o=p.orden,c=p.cuerpo
    if(tiempo<p.desvio||o.modo==='sentado'||p.grupo&&!p.destino) return
    const rumbo=o.ruta.length?giro(c,o.ruta[0]):c.yaw
    const rapidez={andar:1.25,trotar:2.4,correr:3.6,quieto:0}[o.modo]
    const vx=rapidez*Math.sin(rumbo),vz=rapidez*Math.cos(rumbo)
    for(const q of [...gente,null]) {
      if(q===p||!q&&!p.veVisitante||q&&!rapidez) continue
      const b=q?q.cuerpo:mundo.visitante
      const x=b.x-c.x,z=b.z-c.z
      if(x*x+z*z>49) continue
      const dx=(q?b.velocidad*Math.sin(b.yaw):b.vx)-vx
      const dz=(q?b.velocidad*Math.cos(b.yaw):b.vz)-vz
      const t=acotar(-(x*dx+z*dz)/(dx*dx+dz*dz||1))
      if(t<=0||(x+dx*t)**2+(z+dz*t)**2>.72**2) continue
      if(q&&q.id>p.id&&b.velocidad>.2&&Math.cos(rumbo-b.yaw)>-.6&&tiempo>p.ceder) {
        p.ceder=tiempo+1.6
        p.espera=tiempo+.45
        o.modo='quieto'
        return
      }
      const base=rapidez?rumbo:Math.atan2(-dx,-dz)
      for(const lado of [1,-1]) {
        const d=mover(c,base+lado*1.35,q ? .65 : 1.1)
        if(!mapa.libre(c,d)||o.ruta.length&&!mapa.libre(d,o.ruta[0])) continue
        o.ruta.unshift(d)
        o.modo=rapidez?o.modo:'andar'
        p.desvio=tiempo+.65
        if(!q&&!o.habla) decir(p,frase(p,'paso'))
        return
      }
    }
  }
  function decidir(p) {
    const o=p.orden,c=p.cuerpo,n=p.necesidades,r=p.rasgos,a=o.animo
    if(tiempo>=p.finHabla) o.habla=null
    if(tiempo>=p.finGesto||o.gesto&&p.terminado===o.gesto.id) o.gesto=null
    if(p.gestoPendiente&&tiempo>=p.gestoPendiente.cuando) {
      const {nombre,duracion}=p.gestoPendiente
      gesto(p,nombre,duracion)
    }
    if(tiempo>=p.mirada) o.mirar=null
    for(const f of p.sabe) f.certeza*=.9992
    while(p.sabe.at(-1)?.certeza<.04) p.sabe.pop()
    a.alegria*=.995
    a.enfado*=.996
    emocion(p,'miedo',-a.miedo*.008)
    n.energia=acotar(n.energia-(c.velocidad>.2 ? .0012 : .0003))
    n.prisa=acotar(n.prisa+.00065*(1.6-r.paciencia))
    n.sed=acotar(n.sed+.0008)
    n.curiosidad=acotar(n.curiosidad+.0014*r.curiosidad)
    n.trato=acotar(n.trato+.0015*r.sociabilidad)
    while(o.ruta.length&&distancia(c,o.ruta[0])<.09) o.ruta.shift()
    if(!o.ruta.length&&o.modo!=='sentado') o.modo='quieto'
    if(p.espera&&tiempo>=p.espera) {
      p.espera=0
      if(o.ruta.length) o.modo=p.marcha
    }
    percibir(p)
    if(c.atascado>=3.85&&!p.bloqueado) {
      p.bloqueado=true
      if(caso&&agente(p)) {
        p.objetivo=null
        ir(p,elegir(p,mapa.puntos))
        p.reanudar=tiempo+2
      } else {
        iniciar(p,'estirar',5)
        gesto(p,'rascarse_la_cabeza')
      }
      p.explica='Cambio de plan porque no puedo pasar.'
      return
    }
    if(c.atascado<1) p.bloqueado=false
    if(tiempo<p.desvio&&o.ruta.length&&!p.destino) return
    if(caso&&agente(p)) {
      if(!(tiempo<p.reanudar)) servicio(p)
    } else if(tiempo<p.conversando&&p.actividad!=='huir'&&p.actividad!=='avisar') {
      if(o.modo!=='sentado') o.modo='quieto'
      if(p.veVisitante) mirar(p,mundo.visitante)
    } else {
      if(o.modo==='quieto'&&o.ruta.length&&!p.espera) o.modo=p.marcha
      rutina(p)
    }
    if(p.comentar&&a.miedo<.18&&!o.habla&&!p.grupo&&p.actividad!=='avisar') {
      decir(p,frase(p,'susto'))
      p.comentar=false
    }
    if(!o.mirar&&p.azar()<.045) mirar(p,mover(c,c.yaw+p.azar()*1.8-.9,4),.6+p.azar())
    if(!o.gesto&&!p.gestoPendiente&&o.modo==='quieto'&&!p.grupo&&p.azar()<.12) gesto(p,null)
    if(a.enfado>.5&&o.modo==='andar') o.estilo='aplomo'
    if(!p.espera) evitar(p)
  }
  function paso(dt) {
    if(!Number.isFinite(dt)||dt<0) throw new RangeError('Duración de paso inválida')
    // El aviso del cuerpo puede durar un solo fotograma entre dos decisiones.
    for(const p of gente) if(p.cuerpo.gestoTerminado!=null) p.terminado=p.cuerpo.gestoTerminado
    const fin=tiempo+dt
    for(;;) {
      let proxima
      for(const p of gente) if(p.siguiente<=fin&&(!proxima||p.siguiente<proxima.siguiente)) proxima=p
      if(!proxima) break
      tiempo=proxima.siguiente
      proxima.siguiente+=.1
      decidir(proxima)
    }
    tiempo=fin
  }
  return mundo
}
