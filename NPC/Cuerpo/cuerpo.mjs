import {prepararContactos,contactos} from './contactos.mjs'
export {AGARRES} from './agarres.mjs'
import {malla} from './malla.mjs'
// El cuerpo: convierte las órdenes de la cabeza en movimiento creíble.
// No sabe nada de gráficos: lee un esqueleto con sus capturas y deja giros de huesos.
//
// Capas, en orden: desplazamiento → gesto → persona → vida → inercia → mirada → manos → pies → cara.
import {
  TAU, GRADO, lim, mezcla, suave, vuelta, frac, mas, menos, por, punto, cruz, largo, norma, qpor, qinv, qnorma, qrota,
  qeje, qmezcla, qlog, qexp, qentre, qbase, azarDe, ruido, muelle,
} from './mates.mjs';

const Y = [0, 1, 0];
const QUIETO = 'reposo';
// Qué captura anda en cada estilo.
const ESTILOS = {
  normal: ['andar', 'andar_2', 'andar_3'], paseo: ['pasear', 'andar_despacio'], prisa: ['andar_deprisa'],
  aplomo: ['andar_con_aplomo', 'andar_2'], herido: ['andar_dolorido'], ebrio: ['andar_ebrio'],
};
// Ritmo relativo, amplitud lateral de la pelvis, inclinación de la cabeza y balanceo de los brazos.
const ANDARES = {
  Policia_Mateo:    {ritmo:1,    lateral:1.04, cabeza:-1.6, brazo: 4, paso:1.015},
  Policia_Lucia:    {ritmo:1.06, lateral:.85,  cabeza: 1.2, brazo: 2, paso:.975},
  Policia_Ramon:    {ritmo:.94,  lateral:1.13, cabeza: 2,   brazo:-3, paso:1.025},
  Ciudadana_Carmen: {ritmo:.98,  lateral:1.08, cabeza:-.5,  brazo: 1, paso:1},
};
const NEUTRO = {ritmo:1,lateral:1,cabeza:0,brazo:0,paso:1};
// Gestos con las dos manos ocupadas o de cuerpo entero: andando se dejan para luego.
const PARADO = new Set(['agacharse', 'estirar_los_brazos', 'sacudirse_la_ropa', 'llamar_a_la_puerta', 'tomar_nota', 'hacer_una_foto', 'aplaudir', 'reir', 'indicar_el_camino', 'sentado', 'sentado_mirando']);
const FONDO = new Set(['respirar', 'reposo', 'cambiar_el_peso', 'esperar', 'inquieto']);
export const DE_MANO = {
  radio: 'La mano al micro del hombro', alto: 'Palma al frente', manos_al_cinturon: 'Manos al cinturón',
};
export const OBJETOS = {
  escribir_en_el_movil: 'movil', llamar_por_telefono: 'movil', hacer_una_foto: 'movil', beber: 'vaso', tomar_nota: 'libreta',
};
// Límites articulares (grados) en flexión activa de un adulto sano; los mismos de las fichas del Atlas.
export const LIMITES = {rodilla: [0, 145], codo: [0, 152], cabezaGiro: 72, cabezaArriba: 45, cabezaAbajo: 42, troncoGiro: 32, ojos: 30};

// Sin semilla explícita distinguir también a las personas creadas solo con el GLB.
function semillaDe(id) {
  let n=1;
  for (const letra of id??'') n=(Math.imul(n,31)+letra.charCodeAt(0))>>>0;
  return n%65521;
}

export class Cuerpo {
  constructor(datos, {semilla = semillaDe(datos.id), ritmo, x = 0, z = 0, yaw = 0, ajustes = {}} = {}) {
    const az = this.azar = azarDe(semilla * 7919 + 13);
    this.d = datos; this.semilla = semilla;
    this.n = datos.huesos.length;
    this.b = Object.fromEntries(datos.huesos.map((h, i) => [h.nombre.replace('Bip01 ', ''), i]));
    this.x = x; this.z = z; this.y = 0; this.yaw = yaw; this.v = 0; this.giro = 0; this.wGiro = 0; this.t = az() * 50;
    // Cada cual con su compás, su espalda y sus manías.
    this.ritmo = ritmo ?? mezcla(.93, 1.07, az());
    this.pers = {espalda: mezcla(-1.5, 3, az()) * GRADO, cabeza: mezcla(-2, 2, az()) * GRADO, ladeo: mezcla(-1.5, 1.5, az()) * GRADO, brazos: mezcla(0, 4, az()) * GRADO, vaiven: mezcla(.7, 1.3, az()), andar: Math.floor(az() * 3), ...ajustes};
    this.andar = ANDARES[datos.id] ?? NEUTRO;
    this.fase = az();
    this.acento = {x:0,v:0};
    this.dominante = this.fase < .16 ? 'L' : 'R';
    this.pers.paso = ajustes.paso ?? .96 + this.fase*.08;
    this.q = datos.huesos.map(h => h.q.slice()); this.pel = datos.huesos[0].t.slice();
    this.antes = null; this.antes2 = null;
    this.sal = {off: this.q.map(() => [0, 0, 0]), vel: this.q.map(() => [0, 0, 0]), poff: [0, 0, 0], pvel: [0, 0, 0]};
    this.fondo = {clip: QUIETO, t: az() * 8, hasta: 6 + az() * 8};
    this.gesto = null; this.gestoTerminado = null; this.asiento = {s: 0, estado: 'pie'};
    this.mira = {q: [0, 0], c: {y: {x: 0, v: 0}, p: {x: 0, v: 0}}, t: {y: {x: 0, v: 0}, p: {x: 0, v: 0}}, retraso: []};
    this.mano = {}; for (const k in DE_MANO) this.mano[k] = {x: 0, v: 0};
    this.pies = ['L', 'R'].map((l, i) => ({l, i, fijo: null, yaw, off: [0, 0, 0], paso: null, apoyo: true}));
    this.baja = {x: 0, v: 0}; this.inclina = {x: 0, v: 0}; this.fatiga = 0; this.atascado = 0;
    this.cara = {}; this.parpadeo = {t: 1 + az() * 3, k: 1}; this.voz = null; this.salto = {t: 0, y: 0, p: 0};
    this.w = this.q.map(() => ({q: [0, 0, 0, 1], p: [0, 0, 0]}));
    this.superiores = datos.huesos.flatMap((h,i) => /Pelvis|Spine$|Thigh|Calf|Foot|Toe|drape|falda|tela/i.test(h.nombre) ? [] : [i]);
    this.filtrados = [...this.superiores,this.b['L Toe0'],this.b['R Toe0']];
    this.prepara();
  }

  prepara() {
    const {huesos, clips} = this.d;
    // Reposo: hacia dónde miran la cabeza y las manos dentro de su hueso.
    this.q.forEach((_, i) => { this.q[i] = huesos[i].q.slice(); });
    this.fk();
    const w = this.w, b = this.b;
    prepararContactos(this);
    this.cabF = qrota(qinv(w[b.Head].q), [0, 0, 1]);
    this.alturaTobillo = w[b['L Foot']].p[1]; this.alturaPunta = w[b['L Toe0']].p[1];
    this.pierna = [largo(menos(w[b['L Calf']].p, w[b['L Thigh']].p)), largo(menos(w[b['L Foot']].p, w[b['L Calf']].p))];
    this.manoRef = {};
    for (const l of 'LR') {
      const m = b[`${l} Hand`], d = qrota(qinv(w[m].q), norma(menos(w[b[`${l} Finger2`]].p, w[m].p)));
      const lado = qrota(qinv(w[m].q), norma(menos(w[b[`${l} Finger1`]].p, w[b[`${l} Finger4`]].p)));
      // Dedos hacia delante y palma hacia arriba en ambos lados.
      const dorso = l === 'L' ? cruz(d, lado) : cruz(lado, d);
      this.manoRef[l] = {base: qbase(d, dorso)};
    }
    // En cada marcha, cuándo está apoyado cada pie (en el espacio del cuerpo retrocede a la velocidad de avance).
    for (const [nombre, c] of Object.entries(clips)) {
      if (!c.velocidad || c.apoyos) continue;
      const pos = [];
      for (let i = 0; i < c.n; i++) { this.muestra(c, c.tiempos[i], this.q, this.pel); this.fk(); pos.push('LR'.split('').map(l => [this.w[b[`${l} Foot`]].p, this.w[b[`${l} Toe0`]].p])); }
      c.apoyos = [0, 1].map(l => pos.map((p, i) => {
        const alto = Math.min(p[l][0][1] - this.alturaTobillo, p[l][1][1] - this.alturaPunta);
        const j = Math.min(i + 1, c.n - 1), k = Math.max(i - 1, 0), dt = c.tiempos[j] - c.tiempos[k] || 1;
        const av = c.avance ? (c.avance[j] - c.avance[k]) / dt : c.velocidad;
        return alto < .035 && Math.abs((pos[j][l][1][2] - pos[k][l][1][2]) / dt + av) < Math.max(.45, .3 * av);
      }));
      // Al caminar siempre queda un pie en contacto. En los huecos entre
      // marcas de la captura, repartir el relevo entre antepié saliente y talón entrante.
      if(c.bucle && /^(andar|pasear)/.test(nombre)){
        const n=c.n-1;
        const libre=i=>!c.apoyos[0][i%n]&&!c.apoyos[1][i%n];
        for(let i=0;i<n;i++){
          if(!libre(i)||libre(i+n-1)) continue;
          let fin=i+1;
          while(fin<i+5 && libre(fin)) fin++;
          if(libre(fin)) continue;
          const sale=c.apoyos[0][(i+n-1)%n]?0:1, entra=c.apoyos[0][fin%n]?0:1;
          for(let j=i;j<fin;j++) c.apoyos[j-i<(fin-i)/2?sale:entra][j%n]=true;
        }
        for(const lado of c.apoyos) lado[n]=lado[0];
      }
      // Al esprintar el contacto ocupa pocos fotogramas. Incluir la recepción del antepié.
      if (nombre === 'correr_deprisa') for(const lado of [0,1]){
        const apoyo=c.apoyos[lado];
        const recibe=apoyo.map((v,i)=>!v&&apoyo[i+1]&&pos[i][lado][1][1]<this.alturaPunta+.055);
        recibe.forEach((v,i)=>{ if(v) apoyo[i]=true; });
      }
    }
    // Dónde quedan los pies respecto a la cadera, de pie y sentado.
    this.muestra(clips[QUIETO], 0, this.q, this.pel); this.fk();
    const zPie = () => (w[b['L Foot']].p[2] + w[b['R Foot']].p[2]) / 2;
    this.piesZ = zPie(); this.pelvisPie = this.pel.slice();
    this.muestra(clips.sentado, 0, this.q, this.pel); this.fk();
    this.sentZ = zPie(); this.pelvisSent = this.pel.slice();
    this.muestra(clips[QUIETO],this.fondo.t,this.q,this.pel);
    this.fk();
  }

  // --- poses
  muestra(c, t, q, pel, desde = 0) {
    t = c.bucle || t < 0 ? ((t % c.segundos) + c.segundos) % c.segundos : Math.min(t, c.segundos);
    const T = c.tiempos;
    let i = Math.min(Math.floor(t / c.segundos * (c.n - 1)) + 1, c.n - 2);
    while (i > 0 && T[i] > t) i--;
    while (i < c.n - 2 && T[i + 1] <= t) i++;
    const f = lim((t - T[i]) / (T[i + 1] - T[i]), 0, 1);
    for (let k = desde; k < this.n; k++) {
      const a = c.q[k]; if (!a) continue;
      const o = i * 4, p = o + 4, s = a[o] * a[p] + a[o + 1] * a[p + 1] + a[o + 2] * a[p + 2] + a[o + 3] * a[p + 3] < 0 ? -f : f, r = 1 - f;
      const x = a[o] * r + a[p] * s, y = a[o + 1] * r + a[p + 1] * s, z = a[o + 2] * r + a[p + 2] * s, u = a[o + 3] * r + a[p + 3] * s, l = Math.hypot(x, y, z, u);
      q[k] = [x / l, y / l, z / l, u / l];
    }
    if (pel) for (let k = 0; k < 3; k++) pel[k] = mezcla(c.pelvis[i * 3 + k], c.pelvis[i * 3 + 3 + k], f);
    return i;
  }

  pose() { return {q: this.q.map(() => [0, 0, 0, 1]), p: [0, 0, 0]}; }
  toma(nombre, t) { const p = this.pose(); p.i = this.muestra(this.d.clips[nombre], t, p.q, p.p); return p; }
  une(a, b, w) { if (w <= 0) return a; if (w >= 1) return b; return {q: a.q.map((q, i) => qmezcla(q, b.q[i], w)), p: a.p.map((v, i) => mezcla(v, b.p[i], w)), i: w > .5 ? b.i : a.i}; }

  // Desde un hueso en adelante (los padres van antes que los hijos).
  fk(desde = 0, fin = this.n) {
    const {huesos} = this.d;
    for (let i = desde; i < fin; i++) {
      const h = huesos[i];
      if (h.padre < 0) { this.w[i] = {q: this.q[i], p: this.pel}; continue; }
      const a = this.w[h.padre];
      this.w[i] = {q: qpor(a.q, this.q[i]), p: mas(a.p, qrota(a.q, h.t))};
    }
  }
  // Gira un hueso en el espacio del cuerpo.
  tuerce(i, r) { const p = this.d.huesos[i].padre; this.pon(i, qpor(r, this.w[i].q)); return p; }
  pon(i, q) { const p = this.d.huesos[i].padre; this.q[i] = qnorma(p < 0 ? q : qpor(qinv(this.w[p].q), q)); }

  // --- desplazamiento
  escalera(estilo) {
    const e = ESTILOS[estilo] ?? ESTILOS.normal, a = e[this.pers.andar % e.length];
    return [a, 'trotar', 'correr', 'correr_deprisa'];
  }
  velocidadDe(modo, estilo, miedo = 0) {
    const [a, t, c, d] = this.escalera(estilo).map(n => this.d.clips[n].velocidad);
    return modo === 'andar' ? Math.max(a, estilo === 'normal' ? 1.32 : estilo === 'aplomo' ? .95 : 0) * this.ritmo * (estilo==='normal'?this.andar.ritmo:1) : modo === 'trotar' ? t * this.ritmo : modo === 'correr' ? mezcla(c, d, suave(miedo) * .45) * this.ritmo : 0;
  }
  // Datos de un paso a esta velocidad: entre qué dos capturas, cuánto de cada una y cadencia.
  marcha(v, estilo) {
    const nombres = this.escalera(estilo), cs = nombres.map(n => this.d.clips[n]);
    const cad = c => c.pisa_izq.length && c.pisa_izq.length < 3 && c.segundos > 1.9 ? c.pisa_izq.length / c.segundos : 1 / c.segundos;
    let i = 0; while (i < 2 && v > cs[i + 1].velocidad) i++;
    if (v <= cs[0].velocidad) { const u = Math.sqrt(lim(v / cs[0].velocidad, 0, 1.001)); return {a: nombres[0], b: nombres[0], w: 0, quieto: 1 - u * suave(v/.34), cadencia: cad(cs[0]) * Math.max(u, .35)}; }
    const w = lim((v - cs[i].velocidad) / (cs[i + 1].velocidad - cs[i].velocidad), 0, 1);
    const L = mezcla(cs[i].velocidad / cad(cs[i]), cs[i + 1].velocidad / cad(cs[i + 1]), w);
    return {a: nombres[i], b: nombres[i + 1], w: suave(w), quieto: 0, cadencia: v / L};
  }
  // Fase 0 = pisa el pie izquierdo.
  enFase(nombre, fase) {
    const c = this.d.clips[nombre], n = c.pisa_izq.length > 1 && c.segundos > 1.9 ? c.pisa_izq.length : 1;
    return this.toma(nombre, c.pisa_izq[0] + (fase % n) * c.segundos / n);
  }

  // Cambia de origen sin que se note: la diferencia se apaga con su velocidad.
  inercia(pose) {
    if (!this.antes) return;
    const s = this.sal, dt = this.dt || 1 / 60;
    for (let i = 0; i < this.n; i++) {
      s.off[i] = qlog(qpor(this.antes.q[i], qinv(pose.q[i])));
      const l = largo(s.off[i]); if (l > 2.6) s.off[i] = por(s.off[i], 2.6 / l);
      const v = this.antes2 ? por(qlog(qpor(this.antes.q[i], qinv(this.antes2.q[i]))), 1 / dt) : [0, 0, 0], m = largo(v);
      s.vel[i] = m > 6 ? por(v, 6 / m) : v;
    }
    s.poff = menos(this.antes.p, pose.p); s.pvel = [0, 0, 0];
  }
  apaga(pose, dt, media) {
    const s = this.sal, y = 2 * .6931 / media, k = Math.exp(-y * dt);
    const paso = (o, v) => { for (let j = 0; j < 3; j++) { const j1 = v[j] + o[j] * y; o[j] = k * (o[j] + j1 * dt); v[j] = k * (v[j] - j1 * y * dt); } };
    for (let i = 0; i < this.n; i++) { paso(s.off[i], s.vel[i]); if (Math.abs(s.off[i][0]) + Math.abs(s.off[i][1]) + Math.abs(s.off[i][2]) > 1e-4) pose.q[i] = qnorma(qpor(qexp(s.off[i]), pose.q[i])); }
    paso(s.poff, s.pvel);
    pose.p = mas(pose.p, s.poff);
  }

  // Un paso de reloj. `orden` sigue el contrato del prompt maestro.
  paso(dt, orden, mundo = {}) {
    dt = Math.min(dt, .05); this.dt = dt; this.t += dt;
    const suelo = mundo.suelo ?? (() => 0), animo = orden.animo ?? {};
    this.libre = mundo.libre;
    this.vecinos = [];
    if (mundo.ojos) for (const id of Object.keys(ANDARES)) {
      if (id===this.d.id) continue;
      const p=mundo.ojos(id);
      if (p && Math.hypot(p.x-this.x,p.z-this.z)<2.4) this.vecinos.push(p);
    }
    const yawPrevio = this.yaw;
    const anterior = this.antes && this.q;
    this.tomaDirecta = null;
    const viaje = this.d.clips[orden.gesto?.nombre];
    if (viaje?.velocidad && orden.modo==='quieto' && (orden.gesto.id!==this.ultimo || this.gesto)) {
      this.tomaDirecta = viaje;
      this.m = this.marcha(0,'normal');
      this.anticipo=this.wGiro=this.v=0;
    } else if (this.asiento.estado === 'pie' && orden.modo !== 'sentado') this.navega(dt, orden, animo);
    else this.sienta(dt, orden);
    this.giro = vuelta(this.yaw - yawPrevio) / dt;
    this.y = mezcla(suelo(this.x, this.z), this.y, Math.exp(-dt * 9));
    this.fatiga = lim(this.fatiga + dt * (this.v > 2 ? .09 : -.03), 0, 1);

    let pose = this.base(dt, orden);
    pose = this.gesticula(dt, orden, pose);
    if (this.cambio) { this.inercia(pose); this.cambio = false; }
    this.apaga(pose, dt, this.media ?? .16);
    this.antes2 = this.antes; this.antes = {q: pose.q.slice(), p: pose.p.slice()};

    this.q = pose.q; this.pel = pose.p.slice();
    // Filtrar los cambios de pendiente del muestreo a 30 Hz antes de calcular los apoyos.
    this.altura ??= {x:this.pel[1],v:0};
    // A velocidad de carrera, recuperar el impulso que atenúa el muelle.
    const impulso=suave((this.v-2.55)/.22);
    this.pel[1] = mezcla(muelle(this.altura,this.pel[1],.022,dt),this.pel[1],impulso*1.13);
    this.vive(dt);
    this.fk();
    this.observa(dt, orden, mundo);
    this.manos(dt);
    this.contactos();
    this.suaviza(anterior,dt);
    this.limitaTorso();
    this.pisa(dt, suelo, anterior);
    contactos(this,anterior);
    this.gesticulaCara(dt, orden, animo);
  }

  navega(dt, orden, animo) {
    const r = orden.ruta ?? [], estilo = orden.estilo ?? 'normal';
    // Lo que ya se ha pasado, fuera; el último punto se pisa de verdad.
    while (r.length > 1 && Math.hypot(r[0].x - this.x, r[0].z - this.z) < .32) r.shift();
    let resto = 0, px = this.x, pz = this.z;
    for (const p of r) { resto += Math.hypot(p.x - px, p.z - pz); px = p.x; pz = p.z; }
    const quiere = r.length && orden.modo !== 'quieto' && resto > .045;
    if (this.estilo !== estilo && this.v > .15) { this.cambio = true; this.media = .12; }
    this.estilo = estilo;
    let meta = quiere ? this.velocidadDe(orden.modo, estilo, animo.miedo) : 0;
    let rumbo = this.yaw;
    if (quiere) {
      // Mira un poco más allá del siguiente punto: las esquinas salen curvas.
      let d = .23 + this.v * .19, ax = this.x, az = this.z, fx = r[0].x, fz = r[0].z;
      for (const p of r) { const l = Math.hypot(p.x - ax, p.z - az); fx = p.x; fz = p.z; if (l >= d) { fx = ax + (p.x - ax) * d / l; fz = az + (p.z - az) * d / l; break; } d -= l; ax = p.x; az = p.z; }
      rumbo = Math.atan2(fx - this.x, fz - this.z);
    } else if (orden.yaw != null) rumbo = orden.yaw;
    const falta = vuelta(rumbo - this.yaw);
    this.anticipo = falta;
    if (r.length > 1 && quiere) {
      const distancia = Math.hypot(r[0].x-this.x,r[0].z-this.z);
      const curva = vuelta(Math.atan2(r[1].x-r[0].x,r[1].z-r[0].z)-this.yaw);
      this.anticipo += vuelta(curva-falta)*suave((1.25-distancia)/.86);
      if (Math.abs(curva) > .72) meta = Math.min(meta, .76 + Math.max(0,distancia-.52)*1.1);
    }
    // Parado, primero se encara; andando, gira mientras avanza.
    const parado = this.v < .12;
    if (quiere) {
      if (parado && Math.abs(falta) > 50 * GRADO) meta = 0;
      meta *= lim(1.15 - Math.abs(falta) / 1.9, .05, 1);
      meta = Math.min(meta, Math.sqrt(2 * 1.5 * Math.max(resto - .01, 0)) + .04);
    }
    // Al iniciar un giro desde parado dejar que la mirada se adelante.
    if (!parado || Math.abs(falta)<.1) this.esperaGiro=0;
    else this.esperaGiro=(this.esperaGiro??0)+dt;
    const tope = parado ? 2.9 : mezcla(2.6, 3.4, lim(this.v / 4, 0, 1));
    const espera = this.esperaGiro>0 && this.esperaGiro<.14 && Math.abs(this.wGiro)<.1;
    const pide = espera || (!quiere && Math.abs(falta)<1.5*GRADO) ? 0 : lim(falta*(parado?3.4:4.2),-tope,tope);
    this.wGiro = mezcla(pide, this.wGiro ?? 0, Math.exp(-dt * 9));
    this.yaw = vuelta(this.yaw + this.wGiro * dt);
    if (this.v===0 && meta>0) {
      this.arranque = {t:0,nombre:meta>2?'arrancar_a_correr':'arrancar_a_andar'};
      this.fase = Math.floor(this.fase) + (this.dominante==='R' ? .22 : .72);
    }
    if (!quiere && this.v>.25 && this.quiere) this.arranque = {t:0,nombre:this.v>2?'frenar':'pararse'};
    const ac = meta > this.v ? (meta > 2 ? 3.2 : 1.7) : (!quiere ? 5.8 : this.v > 2 ? 3.6 : 2.1);
    this.v += lim(meta - this.v, -ac * dt, ac * dt);
    if (!quiere && this.v < .03) this.v = 0;
    if (this.v<.16 && this.m?.quieto<.69) { this.cambio=true; this.media=.085; }
    const m = this.m = this.marcha(this.v, estilo);
    const personal = estilo==='normal' ? 1-suave((this.v-1.6)/.6) : 0;
    this.pesoAndar = mezcla(this.pesoAndar??0,personal*suave(this.v/.8),1-Math.exp(-dt*7));
    this.fase += m.cadencia / (this.pers.paso*mezcla(1,this.andar.paso,this.pesoAndar)) * dt * (this.v > .02 ? 1 : 0);
    let ox = this.x, oz = this.z;
    // Al llegar, el último palmo se corrige de lado sin que patine: los pies lo absorben.
    const l = quiere && resto < .5 ? Math.hypot(r.at(-1).x - this.x, r.at(-1).z - this.z) || 1 : 0;
    const dx = l ? (r.at(-1).x - this.x) / l : Math.sin(this.yaw), dz = l ? (r.at(-1).z - this.z) / l : Math.cos(this.yaw);
    // Al quedar de frente a otra persona, cerrar el último palmo con un paso corto.
    if(this.orientacion!==orden.yaw || quiere) this.acercamiento=0;
    this.orientacion=orden.yaw;
    let ajuste=0;
    if(!this.v && !r.length && orden.yaw!=null && !orden.sitio && this.acercamiento<.18){
      for(const p of this.vecinos){
        const x=p.x-ox,z=p.z-oz,d=Math.hypot(x,z);
        if(d>1.15 && d<1.65 && x*Math.sin(orden.yaw)+z*Math.cos(orden.yaw)>d*.42)
          ajuste=Math.max(ajuste,Math.min(.2,(d-1.15)*4,(.18-this.acercamiento)*5));
      }
    }
    if(ajuste<.005) ajuste=0;

    const paso = (this.v+ajuste) * dt;
    // Adelantar el paso de costado y recuperar el rumbo al dejar atrás al vecino.
    let lado=0;
    for(const p of this.vecinos){
      const x=p.x-ox,z=p.z-oz, frente=x*dx+z*dz, lateral=x*dz-z*dx;
      if(frente<=0) continue;
      const desvio=suave((1.85-frente)/1.1)*suave((.93-Math.abs(lateral))/.48);
      if(desvio>Math.abs(lado)) lado=lateral>.06 ? -desvio : desvio;
    }
    this.desvio=mezcla(quiere?lado:0,this.desvio??0,Math.exp(-dt*9));
    let angulo=ajuste ? orden.yaw : Math.atan2(dx,dz)+this.desvio*1.12;
    // Si la salida está cerrada, dar un paso hacia un hueco libre antes de reintentar.
    if(!quiere || !this.origen || Math.hypot(ox-this.origen.x,oz-this.origen.z)>.12)
      this.origen={x:ox,z:oz,t:this.t};
    if(quiere && this.t-this.origen.t>1.25){
      this.origen.t=this.t;
      for(const giro of [1.78,-1.78,2,-2,2.6,-2.6,Math.PI]){
        const a=rumbo+giro,x=ox+.38*Math.sin(a),z=oz+.38*Math.cos(a);
        if(this.libre && (!this.libre(x,z) || !this.libre(ox+.02*Math.sin(a),oz+.02*Math.cos(a))) || this.vecinos.some(p=>Math.hypot(x-p.x,z-p.z)<.83)) continue;
        this.hueco={a,hasta:this.t+.72};
        break;
      }
    }
    if(!quiere) this.hueco=null;
    if(this.hueco?.hasta>this.t) angulo=this.hueco.a;
    // Si la curva recorta una esquina, retomar el segmento trazado por la cabeza.
    const avanza = (u,w) => {
      const x = ox+paso*u, z = oz+paso*w;
      for(const p of this.vecinos) if(Math.hypot(p.x-x,p.z-z)<Math.min(.802,Math.hypot(p.x-ox,p.z-oz))) return false;
      if (this.libre && !this.libre(x,z)) return false;
      if(ajuste) this.acercamiento+=paso;
      this.x=x; this.z=z;
      return true;
    };
    if (paso && !avanza(Math.sin(angulo),Math.cos(angulo))) {
      const directo = quiere ? Math.atan2(r[0].x-ox,r[0].z-oz) : this.yaw;
      if (!quiere || ![0,.5,-.5,1,-1,1.45,-1.45].some(a=>avanza(Math.sin(directo+a),Math.cos(directo+a)))) {
        this.v=0; this.cambio=true; this.media=.12;
        this.m=this.marcha(0,estilo);
      }
    }
    this.atascado = quiere && Math.hypot(this.x - ox, this.z - oz) < .1 * dt && !(parado && Math.abs(falta) > 40 * GRADO) ? this.atascado + dt : 0;
    this.quiere = quiere;
  }

  // Sentarse y levantarse: la bajada de la cadera y la inclinación del tronco siguen la curva del Atlas.
  sienta(dt, orden) {
    const a = this.asiento, quiere = orden.modo === 'sentado';
    if (a.estado === 'saliendo') {
      this.navega(dt,{modo:'andar',estilo:'paseo',ruta:[a.salida]}, {});
      if (Math.hypot(this.x-a.salida.x,this.z-a.salida.z)<.05) a.estado='pie';
      return;
    }
    if (a.estado === 'pie') {
      const s = orden.asiento ?? {x: this.x - Math.sin(this.yaw) * .4, z: this.z - Math.cos(this.yaw) * .4, yaw: orden.yaw ?? this.yaw, altura: .45};
      const sx = Math.sin(s.yaw), cz = Math.cos(s.yaw);
      // Origen del cuerpo ya sentado, y de pie delante con los pies en el mismo sitio.
      a.fin = {x: s.x - sx * this.pelvisSent[2], z: s.z - cz * this.pelvisSent[2]};
      const d = lim(this.sentZ - this.piesZ,.35,.42);
      a.salida = {x:a.fin.x+sx*.8,z:a.fin.z+cz*.8};
      a.pie = {x: a.fin.x + sx * d, z: a.fin.z + cz * d}; a.yaw = s.yaw; a.altura = s.altura ?? .45;
      // Dos plazas contiguas del banco solo distan 63 cm. Si falta espacio,
      // esperar de pie y dejar que Cerebro cambie de plan si la espera se alarga.
      if(this.vecinos.some(p=>Math.hypot(p.x-a.fin.x,p.z-a.fin.z)<.802)){
        const espera=this.atascado;
        this.navega(dt,{modo:'quieto',yaw:s.yaw,sitio:orden.sitio},{});
        this.atascado=espera+dt;
        return;
      }
      const l = Math.hypot(a.pie.x - this.x, a.pie.z - this.z), giro = Math.abs(vuelta(s.yaw - this.yaw));
      if (l > .07) { this.navega(dt, {...orden, modo: 'andar', estilo: 'paseo', ruta: [{...a.pie}], yaw: null}, {}); return; }
      if (giro > .1 || this.v>.01 || this.pies.some(f=>f.paso || f.error>.08)) { this.navega(dt, {...orden, modo: 'quieto', ruta: [], yaw: s.yaw}, {}); return; }
      // Mantener el frente libre al incorporarse, incluso si se llegó algo de lado.
      a.estado = 'bajando'; a.s = 0; a.de = {x: this.x, z: this.z, yaw: this.yaw};
    }
    if (a.estado === 'bajando') { a.s = Math.min(1, a.s + dt / 1.45); if (a.s === 1) a.estado = 'sentado'; }
    if (a.estado === 'sentado' && !quiere) { a.estado = 'subiendo'; a.de = {...a.pie, yaw: a.yaw}; }
    if (a.estado === 'subiendo') { a.s = Math.max(0, a.s - dt / 1.3); if (a.s === 0) a.estado = 'saliendo'; }
    const k = this.curva = suave(a.s);
    this.x = mezcla(a.de.x, a.fin.x, k); this.z = mezcla(a.de.z, a.fin.z, k); this.yaw = vuelta(a.de.yaw + vuelta(a.yaw - a.de.yaw) * k);
    this.anticipo = this.wGiro = 0; this.v = 0; this.m = this.marcha(0, 'normal'); this.quiere = false; this.atascado = 0;
  }


  base(dt, orden) {
    const f = this.fondo; f.t += dt * mezcla(.94, 1.04, this.pers.vaiven - .3);
    // El reposo cambia de captura de vez en cuando, nunca a la vez que el vecino.
    if (f.t > f.hasta && !this.gesto && this.v < .02 && this.asiento.estado === 'pie') {
      const otros = ['reposo', 'cambiar_el_peso', 'respirar', ...(orden.animo?.miedo > .35 || orden.estilo === 'prisa' ? ['inquieto'] : ['esperar'])].filter(c => c !== f.clip);
      f.clip = otros[Math.floor(this.azar() * otros.length)]; f.t = this.azar() * this.d.clips[f.clip].segundos; f.hasta = f.t + 9 + this.azar() * 14;
      this.cambio = true; this.media = .3;
    }
    if (this.asiento.estado !== 'pie' && this.asiento.estado !== 'saliendo') {
      this.sent = (this.sent ?? 0) + dt;
      const s = this.toma('sentado', this.sent), k = this.curva;
      s.p = [s.p[0], s.p[1] + (this.asiento.altura - (this.pelvisSent[1] - .095)), s.p[2]];
      const p = this.une(this.toma(f.clip, f.t), s, k);
      const inclinacion = .44 * Math.sin(Math.PI * k);
      this.inclinacionAsiento = inclinacion;
      return p;
    }
    this.inclinacionAsiento = 0;
    const m = this.m;
    if (this.v < .02 && m.quieto > .9) return this.toma(f.clip, f.t);
    let p = this.enFase(m.a, this.fase);
    if (m.w > 0) p = this.une(p, this.enFase(m.b, this.fase), m.w);
    if (m.quieto > 0) p = this.une(p, this.toma(f.clip, f.t), m.quieto);
    // La carga del cuerpo al arrancar y al frenar procede de las tomas de transición.
    if (this.arranque) {
      const a = this.arranque, duracion = this.d.clips[a.nombre].segundos;
      a.t += dt;
      if (a.t >= duracion) this.arranque = null;
      else {
        const inicio = this.toma(a.nombre,a.t);
        const peso = .56 * Math.sin(Math.PI*a.t/duracion) * suave(this.v/.45);
        for (const i of this.superiores) p.q[i] = qmezcla(p.q[i],inicio.q[i],peso);
      }
    }
    return p;
  }

  gesticula(dt, orden, pose) {
    const g = orden.gesto;
    if (g && g.id !== this.ultimo) {
      if (this.gesto?.visto) this.cambio = true;
      this.ultimo = g.id;
      const c = this.d.clips[g.nombre];
      if (g.nombre in DE_MANO) this.gesto = {...g, mano: true, t: 0, dura: g.segundos ?? 3.4};
      else if (c && !FONDO.has(g.nombre)) {
        const larga = c.segundos > 9 && !(g.nombre in OBJETOS);
        // De las charlas largas se coge cada vez un trozo distinto.
        const desde = larga && !g.entero ? this.azar() * (c.segundos - 6) : 0;
        const frase = g.nombre.startsWith('hablar') && orden.habla?.segundos;
        const dura = g.segundos ?? (frase || (larga && !g.entero ? 4.5 + this.azar() * 4 : c.segundos));
        this.gesto = {...g, t: desde, dura, ido: 0};
        this.cambio = true; this.media = .2;
      } else if (c) {
        this.gesto = {...g, t:g.entero ? 0 : this.azar()*c.segundos, dura:g.segundos ?? (g.entero ? c.segundos : 6)};
        this.cambio = true; this.media = .28;
      }
    }
    const a = this.gesto;
    if (!a) return pose;
    a.t += dt; a.ido = (a.ido ?? 0) + dt;
    const fin = a.bucle ? !g || g.id !== a.id : a.ido >= a.dura || (g == null && a.ido > .5) || (g && g.id !== a.id);
    if (fin) { this.tomaDirecta=null; this.gestoTerminado = a.id; this.gesto = null; this.cambio = !a.mano; this.media = .24; return pose; }
    if (this.tomaDirecta) {
      const clip=this.tomaDirecta;
      const toma=this.toma(a.nombre,a.t);
      const peso=suave(a.ido/.32)*(a.bucle?1:suave((a.dura-a.ido)/.35));
      const i=toma.i;
      this.v=peso*(clip.avance ? (clip.avance[i+1]-clip.avance[i])/(clip.tiempos[i+1]-clip.tiempos[i]) : clip.velocidad);
      this.x+=Math.sin(this.yaw)*this.v*dt;
      this.z+=Math.cos(this.yaw)*this.v*dt;
      this.fotograma=i;
      return this.une(pose,toma,peso);
    }
    if (a.mano || (a.nombre.startsWith('sentado') && this.asiento.estado !== 'sentado')) return pose;
    if (this.v > .25 && PARADO.has(a.nombre)) { if (a.visto) { this.cambio = true; a.visto = false; } return pose; }
    // Un saludo breve usa la primera elevación. Las tomas completas conservan su duración.
    const tiempo = a.nombre==='saludar' && !a.entero ? Math.min(2.85,a.t*2.85/a.dura) : a.t;
    const gp = this.toma(a.nombre, tiempo), arriba = this.v > .05 || this.asiento.estado !== 'pie';
    if (a.visto !== (arriba ? 1 : 2)) { if (a.visto) { this.cambio = true; this.media = .2; } a.visto = arriba ? 1 : 2; }
    if (!arriba) return gp;
    // En marcha o sentado, solo de cintura para arriba.
    for (const i of this.superiores) if (this.d.clips[a.nombre].q[i]) pose.q[i] = i === this.b.Spine1 ? qmezcla(pose.q[i], gp.q[i], .6) : gp.q[i];
    return pose;
  }

  // Respiración, peso, manías y curva al girar. Se suma a la pose.
  vive(dt) {
    const {b, pers} = this, t = this.t, f = mezcla(.23, .52, this.fatiga), a = mezcla(.011, .034, this.fatiga);
    this.aire = (this.aire ?? this.azar()) + f * dt;
    // Un impulso por palabra larga. Las pausas de la frase descargan el brazo.
    const v = this.voz;
    const letra = v ? v.t/v.dura * v.l.length : 0;
    const pulso = v ? v.pulsos.reduce((m,i)=>Math.max(m,1-Math.abs(letra-i)/3),0) : 0;
    const acento = muelle(this.acento,pulso,.085,dt);
    const alto = this.mano.alto.x;
    const r = Math.sin(this.aire * TAU) + .25 * Math.sin(this.aire * TAU * 2 + .6);

    muelle(this.inclina, lim(-this.v * this.wGiro * .045, -.16, .16), .12, dt);
    const paso=(this.pesoAndar??0)*suave(this.v/.45);
    this.pel[0]*=mezcla(1,this.andar.lateral,paso);
    this.fk(0,b.Head + 1);
    const gira = (n, e, g) => { const i = b[n]; this.pon(i, qpor(qeje(e, g), this.w[i].q)); };
    const n1 = ruido(t * .31, this.semilla) * pers.vaiven, n2 = ruido(t * .23, this.semilla + 9) * pers.vaiven;
    const lento = 1 - lim(this.v / 2, 0, .7);
    gira('Spine1', norma([1, 0, .0001]), pers.espalda - r * a * (.5+.52*alto) + n1 * .014 * lento + this.inclinacionAsiento); this.fk(b.Spine1, b.Spine2 + 1);
    gira('Spine2', [0, 0, 1], n2 * .016 * lento - this.inclina.x * .5); this.fk(b.Spine2, b.Neck + 1);
    gira('Spine2', [1, 0, 0], -r * a * .6); this.fk(b.Spine2, b.Neck + 1);
    gira('Neck', [1, 0, 0], acento*.095 + r * a * .7 - this.inclinacionAsiento * .55 + pers.cabeza + paso*this.andar.cabeza*GRADO); this.fk(b.Neck, b.Head + 1);
    gira('Head', [0, 0, 1], pers.ladeo + ruido(t * .17, this.semilla + 21) * .02);
    for (const [l, s] of [['L', 1], ['R', -1]]) {
      const j = b[`${l} Clavicle`];
      this.fk(j,j+1);
      gira(`${l} Clavicle`, [0, 0, 1], s * (r*a*.55 + n1*.016 + acento*.035)); this.fk(j,j+2); }
    for (const [l, s] of [['L', 1], ['R', -1]]) {
      const j=b[`${l} UpperArm`], mano=b[`${l} Hand`];
      const gesto = !this.gesto || this.gesto.nombre.startsWith('hablar');
      const fuerza = gesto && l===this.dominante ? acento : 0;
      gira(`${l} UpperArm`, [0,0,1], s*(pers.brazos*lento + .08*fuerza));
      if (paso && !this.gesto) {
        this.fk(j,j+1);
        gira(l+' UpperArm',[1,0,0],s*paso*this.andar.brazo*GRADO*Math.cos(TAU*this.fase));
      }
      this.fk(j,mano+1);
      if (fuerza) gira(`${l} Forearm`,[1,0,0],-.88*fuerza);
      const suelto = ruido(t*.83,this.semilla+s*8)*.04;
      this.q[mano]=qpor(this.q[mano],qeje([0,1,0],suelto));
      if (!this.gesto && this.v<2) for(const dedo of [1,2,3,4]){
        const i=b[`${l} Finger${dedo}1`];
        if (i!=null) this.q[i]=qpor(this.q[i],qeje([0,0,1],-.045-.012*dedo+suelto));
      }
    }
    // Vaivén del peso, pequeño y sin compás.
    if (this.v < .1 && this.asiento.estado === 'pie') { this.pel[0] += ruido(t * .19, this.semilla + 4) * .007 * pers.vaiven; this.pel[2] += ruido(t * .27, this.semilla + 5) * .005 * pers.vaiven; }
    this.pel[0] += this.inclina.x * .12;
    if(alto>.001) {
      // Cargar el lado de la mano libre al sostener la señal.
      this.pel[0]+=alto*(.016+.014*Math.sin(t*1.83)+.009*n2);
      this.pel[2]+=alto*(.012+.006*r);
    }
  }

  // Ojos, luego cabeza, luego tronco.
  observa(dt, orden, mundo) {
    const {b, w, mira} = this;
    let obj = orden.mirar;
    if (obj?.persona != null) obj = mundo.ojos?.(obj.persona) ?? null;
    const cab = w[b.Head], F = qrota(cab.q, this.cabF), hy = Math.atan2(F[0], F[2]), hp = Math.asin(lim(F[1], -1, 1));
    let ty = hy, tp = hp, hay = false;
    if (obj) {
      const dx = obj.x - this.x, dz = obj.z - this.z, dy = obj.y - (this.y + cab.p[1] + .08), h = Math.hypot(dx, dz);
      if (h > .25) { ty = vuelta(Math.atan2(dx, dz) - this.yaw); tp = Math.atan2(dy, h); hay = Math.abs(ty) < 118 * GRADO; if (!hay) { ty = hy; tp = hp; } }
    } else if (Math.abs(this.anticipo) > .08) { ty = hy + lim(this.anticipo * .75, -.85, .85); hay = true; }
    // Retardo: los ojos ya, la cabeza a los 80 ms, el tronco a los 200.
    const cola = mira.retraso; if (!cola.length) cola.push([this.t-.25,0,0,false]); cola.push([this.t, ty, tp, hay]); while (cola.length > 2 && cola[1][0] < this.t - .21) cola.shift();
    const hace = s => { let r = cola[0]; for (const e of cola) if (e[0] <= this.t - s) r = e; return r; };
    const [, cy, cp, ch] = hace(.08), [, by, , bh] = hace(.2);
    const zona = (e, m) => Math.sign(e) * Math.max(0, Math.abs(e) - m);
    const tronco = bh ? lim(zona(by, 28 * GRADO) * .42, -LIMITES.troncoGiro * GRADO, LIMITES.troncoGiro * GRADO) : 0;
    muelle(mira.t.y, tronco, .24, dt);
    const tope = LIMITES.cabezaGiro * GRADO;
    const qy = ch ? lim(cy - mira.t.y.x, -tope, tope) - hy : 0, qp = ch ? lim(cp, -LIMITES.cabezaAbajo * GRADO, LIMITES.cabezaArriba * GRADO) - hp : 0;
    muelle(mira.c.y, zona(qy, 7 * GRADO) * .92, .13, dt); muelle(mira.c.p, zona(qp, 5 * GRADO) * .8, .14, dt);
    if (Math.abs(mira.t.y.x) > 1e-4) { this.tuerce(b.Spine2, qeje(Y, mira.t.y.x)); this.fk(b.Spine2); }
    const reparte = (hueso, k) => {
      const lat = [Math.cos(hy + mira.t.y.x + mira.c.y.x), 0, -Math.sin(hy + mira.t.y.x + mira.c.y.x)];
      this.tuerce(hueso, qpor(qeje(Y, mira.c.y.x * k), qeje(lat, -mira.c.p.x * k))); this.fk(hueso, b.Head + 1);
    };
    // En este esqueleto las clavículas cuelgan del cuello. No arrastrar los hombros con la mirada.
    const cuello = w[b.Neck].q;
    reparte(b.Neck, .4); reparte(b.Head, .6);
    const compensa = qpor(qinv(w[b.Neck].q),cuello);
    for(const l of 'LR'){
      const i=b[l+' Clavicle'];
      if(this.d.huesos[i].padre===b.Neck) this.q[i]=qpor(compensa,this.q[i]);
      this.fk(i,b[l+' Hand']+1);
    }
    // Lo que falta lo ponen los ojos, con saltitos.
    const G = qrota(this.w[b.Head].q, this.cabF), gy = Math.atan2(G[0], G[2]), gp = Math.asin(lim(G[1], -1, 1)), s = this.salto;
    if ((s.t -= dt) < 0) { s.t = .35 + this.azar() * 1.6; const r = hay && obj ? 2.2 : 9; s.y = (this.azar() - .5) * 2 * r * GRADO; s.p = (this.azar() - .5) * r * GRADO; if (Math.abs(s.y) > .1 && this.azar() < .4) this.parpadeo.t = 0; }
    const oy = lim((hay ? vuelta(ty - gy) : 0) + s.y, -LIMITES.ojos * GRADO, LIMITES.ojos * GRADO), op = lim((hay ? tp - gp : 0) + s.p, -20 * GRADO, 20 * GRADO);
    const k = 1 - Math.exp(-dt * 38); mira.q[0] += (oy - mira.q[0]) * k; mira.q[1] += (op - mira.q[1]) * k;
  }

  brazo(l, meta, codo, dedos, dorso, peso) {
    const {b, w} = this, s = b[`${l} UpperArm`], c = b[`${l} Forearm`], m = b[`${l} Hand`];
    const guarda = [s, c, m].map(i => this.q[i].slice()), H = w[s].p;
    const la = largo(menos(w[c].p, H)), lb = largo(menos(w[m].p, w[c].p));
    let v = menos(meta, H), d = lim(largo(v), Math.sqrt(la*la+lb*lb+2*la*lb*Math.cos(151*GRADO)), (la + lb) * .995); v = norma(v);
    const x = (la * la + d * d - lb * lb) / (2 * d), polo = norma(menos(codo, por(v, punto(codo, v))));
    const C = mas(mas(H, v, x), polo, Math.sqrt(Math.max(la * la - x * x, 0))), M = mas(H, v, d);
    this.tuerce(s, qentre(menos(w[c].p, H), menos(C, H))); this.fk(s, m + 1);
    this.tuerce(c, qentre(menos(this.w[m].p, this.w[c].p), menos(M, this.w[c].p))); this.fk(c, m + 1);
    this.pon(m, qpor(qbase(dedos, dorso), qinv(this.manoRef[l].base)));
    [s, c, m].forEach((i, k) => { this.q[i] = qmezcla(guarda[k], this.q[i], peso); });
    this.fk(s, b[l+" Finger42"] + 1);
  }

  // Gestos de servicio, con cinemática inversa sobre lo que esté haciendo el resto.
  manos(dt) {
    const {b, mano} = this, g = this.gesto?.mano ? this.gesto.nombre : null;
    for (const k in mano) muelle(mano[k], g === k ? 1 : 0, .14, dt);
    const p = n => this.w[b[n]].p;
    if (mano.alto.x > .004) {
      const h=p('R UpperArm'), v=ruido(this.t*1.3,this.semilla);
      const pulso=ruido(this.t*2.35,this.semilla+17), aire=Math.sin(this.aire*TAU);
      const extiende=.466+.017*v+.008*aire;
      this.brazo('R',[h[0]-.055+.013*pulso,h[1]+.095+.019*v+.007*aire,h[2]+extiende],
        [-.5+.09*v,-.9,0],[.02+.08*pulso,1,.1+.095*v],[.075*pulso,.1,-1],suave(mano.alto.x));
      // Extender las dos falanges distales sin perder la separación de los dedos.
      for (const dedo of [1,2,3,4]) for (const falange of [1,2]) {
        const i=b[`R Finger${dedo}${falange}`];
        this.q[i]=qmezcla(this.q[i],[0,0,0,1],.86*suave(mano.alto.x));
      }
    }
    if (mano.manos_al_cinturon.x > .004) {
      const c = this.pel, k = suave(mano.manos_al_cinturon.x);
      for (const [l, s] of [['L', 1], ['R', -1]]) this.brazo(l, [c[0] + s * .135, c[1] + .1, c[2] + .17], [s, -.25, -.35], [-s * .72, -.62, .2], [s * .25, .25, 1], k);
    }
  }

  // Anclajes del visor. Resolver la muñeca a partir del punto de agarre, no al revés.
  contactos() {
    const {b,w,gesto:g}=this;
    const p=n=>w[b[n]].p;
    const h=p('Head'), pecho=p('Spine2');
    // En conversación las manos se relevan. Un acento levanta un poco más
    // la palma, la pausa siguiente devuelve el peso del brazo a la captura.
    const charla=g?.nombre.startsWith('hablar') ? g : null;
    if(this.d.id==='Policia_Lucia' && (charla || (this.voz && !g))){
      const frase=charla??this.voz, t=charla?.ido??frase.t;
      const envolvente=suave(t/.42)*(charla?.bucle?1:suave((frase.dura-t)/.4));
      for(const [l,s] of [['L',1],['R',-1]]){
        const fase=TAU*(t*.39+.04*Math.sin(t*2.4)) + (s>0?Math.PI:0);
        const abre=suave((Math.sin(fase)+.56)/1.44);
        const acento=this.acento.x;
        const mano=p(l+' Hand');
        const peso=envolvente*abre*suave((pecho[1]+.045-mano[1])/.18);
        if(peso<.001) continue;
        const objetivo=mas(pecho,[s*(.225+.045*Math.cos(fase)),-.105+.094*acento,.32+.055*acento]);
        this.brazo(l,objetivo,[s*.6,-.9,-.35],[-s*.48,.18+.36*acento,1],[s*.65,-1,.12],peso);
      }
    }
    for(const [l,s] of [['L',1],['R',-1]]){
      const m=b[l+' Hand'], actual=w[m].p;
      // Mantener la muñeca fuera de la sección del tronco, también durante el fundido.
      const k=lim((actual[1]-this.pel[1])/(pecho[1]-this.pel[1]||1),0,1);
      const eje=mas(this.pel,menos(pecho,this.pel),k);
      const objetivo=actual.slice();
      const dx=objetivo[0]-eje[0],dz=objetivo[2]-eje[2],r=Math.hypot(dx,dz);
      if(r<.172 && objetivo[1]<pecho[1]+.11 && objetivo[1]>this.pel[1]-.13){
        objetivo[0]+=s*(.172-r);
      }
      if(largo(menos(objetivo,actual))<.001) continue;
      const base=qpor(w[m].q,this.manoRef[l].base);
      this.brazo(l,objetivo,[s*.64,-.9,-.35],qrota(base,[0,0,1]),qrota(base,Y),suave(largo(menos(objetivo,actual))/.055));
    }
  }

  limitaTorso() {
    const {b,w}=this;
    const linea=n=>{
      const v=menos(w[b['L '+n]].p,w[b['R '+n]].p);
      return Math.atan2(-v[2],v[0]);
    };
    const giro=vuelta(linea('UpperArm')-linea('Thigh')), tope=LIMITES.troncoGiro*GRADO;
    if(Math.abs(giro)>tope) {
      this.tuerce(b.Spine2,qeje(Y,lim(giro,-tope,tope)-giro));
      this.fk(b.Spine2);
    }
    const frente=qrota(w[b.Head].q,this.cabF), pecho=linea('UpperArm');
    const horizontal=vuelta(Math.atan2(frente[0],frente[2])-pecho);
    const vertical=Math.asin(lim(frente[1],-1,1));
    const yaw=pecho+lim(horizontal,-LIMITES.cabezaGiro*GRADO,LIMITES.cabezaGiro*GRADO);
    const altura=lim(vertical,-LIMITES.cabezaAbajo*GRADO,LIMITES.cabezaArriba*GRADO);
    const destino=[Math.sin(yaw)*Math.cos(altura),Math.sin(altura),Math.cos(yaw)*Math.cos(altura)];
    this.tuerce(b.Head,qentre(frente,destino));
    this.giroCabeza=vuelta(yaw);
    for(const l of 'LR'){
      const i=b[l+' Forearm'], centro=w[i].p;
      const brazo=norma(menos(centro,w[b[l+' UpperArm']].p));
      const antebrazo=norma(menos(w[b[l+' Hand']].p,centro));
      const angulo=Math.acos(lim(punto(brazo,antebrazo),-1,1));
      if(angulo>LIMITES.codo[1]*GRADO) this.tuerce(i,qeje(norma(cruz(antebrazo,brazo)),angulo-(LIMITES.codo[1]-.1)*GRADO));
    }
  }

  suaviza(anterior,dt) {
    if(!anterior) return;
    const maximo=dt*GRADO*780, umbral=Math.cos(maximo/2);
    for(const i of this.filtrados){
      const a=anterior[i], b=this.q[i];
      if(Math.abs(a[0]*b[0]+a[1]*b[1]+a[2]*b[2]+a[3]*b[3])>=umbral) continue;
      const giro=qlog(qpor(b,qinv(a)));
      this.q[i]=qpor(qexp(por(giro,maximo/largo(giro))),a);
    }
    this.fk();
  }

  // Pies clavados mientras apoyan, y pasitos cuando el cuerpo gira o se recoloca.
  pisa(dt, suelo, anterior) {
    const {b} = this, s = Math.sin(this.yaw), c = Math.cos(this.yaw);
    const fuera = p => [this.x + p[0] * c + p[2] * s, p[1], this.z - p[0] * s + p[2] * c];
    const dentro = p => { const dx = p[0] - this.x, dz = p[2] - this.z; return [dx * c - dz * s, p[1], dx * s + dz * c]; };
    const andando = this.v > .22, m = this.m;
    const marcha = andando ? (m.w > .5 ? m.b : m.a) : null, clip = this.tomaDirecta ?? (marcha && this.d.clips[marcha]);
    let fr = 0;
    if (this.tomaDirecta) fr=this.fotograma;
    else if (clip) { const n = clip.pisa_izq.length > 1 && clip.segundos > 1.9 ? clip.pisa_izq.length : 1; fr = Math.round(frac((clip.pisa_izq[0] + (this.fase % n) * clip.segundos / n) / clip.segundos) * (clip.n - 1)); }
    const metas = [];
    for (const f of this.pies) {
      const a = this.w[b[`${f.l} Foot`]], t = this.w[b[`${f.l} Toe0`]], pt = fuera(t.p), otro = this.pies[1 - f.i];
      let dy = 0, gira = 0;
      if (andando) {
        if(f.paso){
          f.paso=null;
          f.apoyo=false;
          f.recoge=true;
        }
        // En una inversión de marcha, despegar antes de agotar el alcance de la pierna.
        // Esperar al talón entrante antes de soltar la punta trasera al andar.
        const contacto = clip.apoyos[f.i][fr] || (f.apoyo && this.quiere && this.v>.9 && this.v<1.6 &&
          !this.puntas?.[otro.i]?.apoyo && clip.apoyos[otro.i][fr] && !clip.apoyos[f.i][(fr+3)%(clip.n-1)]);
        if (!contacto) f.recoge = false;
        if (f.fijo && f.apoyo) {
          const h = this.w[b[`${f.l} Thigh`]].p, deseado = dentro(f.fijo);
          const brazo = menos(a.p,t.p);
          const alcance = Math.hypot(deseado[0]+brazo[0]-h[0],deseado[2]+brazo[2]-h[2],h[1]-Math.max(this.alturaTobillo,this.alturaPunta+brazo[1]));
          if (alcance>this.pierna[0]+this.pierna[1]+.045+Math.max(.03,this.baja.x)*(1-suave((this.v-1.42)/.55))) f.recoge=true;
        }
        const apoya = contacto && !f.recoge;
        if (f.recoge) dy = .045 * suave(((f.vuelo ?? 0)+dt)/.12);
        if (apoya && (!f.apoyo || !f.fijo)) {
          const previa=this.puntas?.[f.i];
          const cerca=previa && previa.y < this.alturaPunta+.024;
          f.fijo = cerca ? [previa.x,0,previa.z] : [pt[0]+f.off[0],0,pt[2]+f.off[2]];
        }
        // En el despegue, pivotar aún un instante antes de avanzar.
        if ((apoya || f.apoyo) && f.fijo) {
          f.off=[f.fijo[0]-pt[0],0,f.fijo[2]-pt[2]];
        } else {
          const k=Math.exp(-dt*(5+3*suave((f.vuelo??0)/.062)));
          f.off=[f.off[0]*k,0,f.off[2]*k];
        }
        f.apoyo = apoya;
        f.yaw += lim(vuelta(this.yaw-f.yaw),-dt*5,dt*5);
        gira = vuelta(f.yaw-this.yaw);
      } else {
        const yawPie = this.yaw;
        if (!f.apoyo || !f.fijo) { f.fijo = [pt[0] + f.off[0], 0, pt[2] + f.off[2]]; f.apoyo = true; f.yaw += lim(vuelta(yawPie-f.yaw),-dt*5,dt*5); }
        if (f.paso) {
          const e = f.paso; e.t += dt / e.dura;
          // Primero levantar, luego recolocar. Fijar el destino antes del descenso.
          const k = suave((e.t-.14)/.72);
          if(e.t>=.86) e.destino??=pt;
          const fin=e.destino??pt;
          f.fijo = [mezcla(e.de[0], fin[0], k), 0, mezcla(e.de[2], fin[2], k)]; f.yaw = e.yaw + vuelta(yawPie - e.yaw) * k;
          dy = Math.sin(Math.PI * lim(e.t, 0, 1)) * e.alto; if (e.t >= 1) { f.paso = null; f.quieto = 0; }
        } else {
          f.quieto = (f.quieto ?? 0) + dt;
          const l = Math.hypot(f.fijo[0] - pt[0], f.fijo[2] - pt[2]), g = Math.abs(vuelta(yawPie - f.yaw));
          const listo = this.asiento.estado === 'pie' && !otro.paso && f.quieto > .06;
          // Da el paso el pie que peor está.
          if (listo && (l > .075 || g > 17 * GRADO || (this.v < .02 && f.quieto > .5 && (l > .035 || g > 7 * GRADO))) && (l + g * .2 >= (otro.error ?? 0) * .8)) f.paso = {de: f.fijo.slice(), yaw: f.yaw, t: 0, dura: mezcla(.4, .27, lim(Math.abs(this.wGiro ?? 0) / 2.5 + this.v, 0, 1)), alto: lim(.022 + l * .22 + g * .035, .02, .075)};
          f.error = l + g * .2;
        }
        f.off = [f.fijo[0] - pt[0], 0, f.fijo[2] - pt[2]]; gira = vuelta(f.yaw - this.yaw);
      }
      const alto = suelo(pt[0] + f.off[0], pt[2] + f.off[2]) - this.y;
      // El tobillo acompaña a la punta, también al girar el pie sobre ella.
      const rel = menos(a.p, t.p), gr = qeje(Y, gira), rr = qrota(gr, rel), punta = dentro([pt[0] + f.off[0], 0, pt[2] + f.off[2]]);
      // En apoyo rueda sobre el talón o la punta. En vuelo conserva el arco de la captura.
      const minimo = Math.max(this.alturaTobillo - .007, this.alturaPunta + rr[1] - .003);
      f.vuelo = f.apoyo ? 0 : (f.vuelo ?? 0) + dt;
      let vuelo = suave(f.vuelo / .13);
      if (clip && !f.apoyo && !f.recoge) {
        const apoyos = clip.apoyos[f.i];
        for (let j=1; j<=4; j++) if (apoyos[(fr+j)%(clip.n-1)]) {
          vuelo *= suave((j-.5)/4);
          break;
        }
      }
      const arco = Math.max(0,a.p[1]-minimo)*vuelo*suave((this.v-.22)/.42);
      // La punta sale del contacto antes de ganar velocidad horizontal. La
      // recepción empieza por el talón, con la punta todavía elevada.
      const despeje = f.apoyo ? 0 : .021*suave(f.vuelo/.039);
      const altura = Math.max(minimo+arco, this.alturaPunta+rr[1]+despeje);
      // Conservar el impulso vertical al interrumpir un paso de recolocación.
      f.eleva = lim(dy,(f.eleva??0)-dt*.53,(f.eleva??0)+dt*.53);
      // Si cambia la marcha en pleno vuelo, completar el descenso en vez de
      // transportar el tobillo directamente hasta la nueva marca de apoyo.
      const descenso = (f.alturaAnterior ?? 0) - dt*(1.35+(f.apoyo ? (f.rodar??0) : 0));
      const meta = [punta[0]+rr[0],Math.max(altura+f.eleva+alto,descenso),punta[2]+rr[2]];
      metas.push({f, meta, punta:[punta[0],meta[1]-rr[1],punta[2]], q:qpor(gr,a.q)});
    }
    // Si una pierna no llega, baja un poco la cadera; nunca se estira de golpe.
    const [A, B] = this.pierna;
    const alcance = grados => Math.sqrt(A*A+B*B+2*A*B*Math.cos(grados*GRADO));
    // La carga es una envolvente lenta. El paso siguiente empieza con la reserva
    // del anterior, y en curva se prepara algo más de flexión antes de girar.
    const reserva = suave(this.v/.65)*(.016+.008*suave(Math.abs(this.anticipo??0)));
    let carga = reserva, topeBajada = Infinity;
    for (const {f,meta} of metas) {
      const H=this.w[b[f.l+' Thigh']].p;
      const h=Math.hypot(meta[0]-H[0],meta[2]-H[2]);
      if(f.apoyo) carga=Math.max(carga,H[1]-meta[1]-Math.sqrt(Math.max(((A+B)*.99)**2-h*h,0)));
      const corto=alcance(LIMITES.rodilla[1]-1);
      if(h<corto) topeBajada=Math.min(topeBajada,H[1]-meta[1]-Math.sqrt(corto*corto-h*h));
    }
    const estado=this.baja;
    const pesoPaseo=suave((this.v-.8)/.4)*(1-suave((this.v-1.6)/.5));
    const margen=this.d.sexo==='h' ? .011-.006*pesoPaseo : .011;
    const aceleracion=lim((Math.min(margen,carga)-estado.x)*130-23*estado.v,-1.7,1.7);
    estado.v+=aceleracion*dt;
    estado.x+=estado.v*dt;
    this.pel[1]-=Math.min(estado.x,topeBajada);
    this.fk();
    for (const metaPie of metas) {
      const {f,meta,punta}=metaPie;
      let q=metaPie.q;
      f.tope=false;
      const [mu, pa, pi] = ['Thigh', 'Calf', 'Foot'].map(n => b[`${f.l} ${n}`]), H = this.w[mu].p, K = this.w[pa].p, a = largo(menos(K, H)), bb = largo(menos(this.w[pi].p, K));
      // Aproximación tangente al límite de extensión, sin entrar en la singularidad.
      const limite=(a+bb)*.993, ancho=.024-.013*pesoPaseo, distancia=largo(menos(meta,H));
      const exceso=Math.max(0,distancia-limite+ancho);
      const objetivo=exceso ? limite-ancho*Math.exp(-exceso/ancho) : distancia;
      if(exceso>0 || f.rodar>0){
        // El talón gira alrededor del antepié. Conservar su orientación lateral.
        const rel=menos(meta,punta), hacia=menos(H,punta);
        const coseno=(punto(rel,rel)+punto(hacia,hacia)-objetivo*objetivo)/(2*largo(rel)*largo(hacia));
        const angulo=Math.acos(lim(punto(norma(rel),norma(hacia)),-1,1))-Math.acos(lim(coseno,-1,1));
        const atras=suave((H[2]-punta[2])/.26);
        const tope=.21+.29*suave(this.v/.9)*(1-suave((this.v-1.42)/.55))*atras;
        const cerca=suave(this.v/.8)*(1-suave((this.v-1.42)/.55));
        const ideal=mezcla(tope*Math.tanh(Math.max(0,angulo)/tope),lim(angulo+.006*atras*suave(angulo/.12),0,tope),cerca);
        f.rodar=lim(ideal,Math.max(0,(f.rodar??0)-dt*4),(f.rodar??0)+dt*7);
        const giro=qeje([1,0,0],f.rodar);
        const tobillo=mas(punta,qrota(giro,rel));
        if(f.rodar>0){
          q=qpor(giro,q);
          for(let j=0;j<3;j++) meta[j]=tobillo[j];
        }
        const horizontal=(meta[0]-H[0])**2+(meta[2]-H[2])**2;
        meta[1]=Math.max(meta[1],H[1]-Math.sqrt(Math.max(0,objetivo*objetivo-horizontal)));
      }
      let v=menos(meta,H);
      const d=lim(largo(v),alcance(LIMITES.rodilla[1]-.4),limite);
      v=norma(v);
      const x = (a * a + d * d - bb * bb) / (2 * d);
      // La rodilla sigue el plano de la captura y tira un poco hacia delante.
      const eje = norma(menos(this.w[pi].p,H)), muslo = menos(K,H);
      // Proyectar antes de mover el tobillo evita invertir el plano al extender la rodilla.
      let k = mas(menos(muslo,por(eje,punto(muslo,eje))), qrota(qeje(Y,vuelta(f.yaw-this.yaw)*.5),[0,0,1]), .09);
      k = norma(menos(k,por(v,punto(k,v))));
      const N = mas(mas(H, v, x), k, Math.sqrt(Math.max(a * a - x * x, 0)));
      this.tuerce(mu, qentre(menos(K, H), menos(N, H))); this.fk(mu, pi + 1);
      this.tuerce(pa, qentre(menos(this.w[pi].p, this.w[pa].p), menos(mas(H, v, d), this.w[pa].p))); this.fk(pa, pi + 1);
      this.pon(pi, q);
      // En un cambio de apoyo muy rápido, repartir el exceso entre cadera y tobillo.
      // Se mide la punta tras la corrección, nunca se sustituye por su objetivo.
      if(anterior){
        const umbral=Math.cos(540*dt*GRADO);
        for (const i of [mu,pa,pi]) {
          const u=anterior[i],v=this.q[i];
          if (Math.abs(u[0]*v[0]+u[1]*v[1]+u[2]*v[2]+u[3]*v[3])>=umbral) continue;
          f.tope=true;
          const giro=qlog(qpor(v,qinv(u)));
          this.q[i]=qpor(qexp(por(giro,1080*dt*GRADO/largo(giro))),u);
        }
      }
      this.fk(mu, pi + 2);
      f.alturaAnterior=this.w[pi].p[1];
    }
    this.puntas = this.pies.map(f => {
      const [x,y,z]=fuera(this.w[b[f.l+' Toe0']].p);
      const talon=this.w[b[f.l+' Foot']].p[1]-this.alturaTobillo;
      const toca=Math.min(y-this.alturaPunta,talon) < suelo(x,z)-this.y+.012;
      // El ancla puede estar reservada durante el descenso. Solo hay apoyo al llegar.
      return {x,y,z,apoyo:toca && (andando ? f.apoyo : !f.paso)};
    });
  }

  gesticulaCara(dt, orden, animo) {
    const c = {}, p = this.parpadeo;
    p.t -= dt; if (p.t <= 0 && p.k >= 1) { p.k = 0; }
    if (p.k < 1) { p.k += dt / .17; if (p.k >= 1) p.t = this.azar() < .12 ? .12 : 1.8 + this.azar() * 4.2; }
    c.parpadeo = p.k < 1 ? (p.k < .4 ? suave(p.k / .4) : 1 - suave((p.k - .4) / .6)) : 0;
    const [oy, op] = this.mira.q;
    c.mira_izq = lim(oy / (30 * GRADO), 0, 1); c.mira_der = lim(-oy / (30 * GRADO), 0, 1); c.mira_arriba = lim(op / (25 * GRADO), 0, 1); c.mira_abajo = lim(-op / (25 * GRADO), 0, 1);
    c.parpadeo = Math.max(c.parpadeo, c.mira_abajo * .25);
    const {alegria = 0, enfado = 0, miedo = 0} = animo, rie = this.gesto?.nombre === 'reir' ? 1 : 0;
    c.sonrisa = lim(alegria * .55 + rie * .7, 0, 1); c.cejas_bajas = lim(enfado * .8, 0, 1); c.entornar = lim(enfado * .35 + rie * .5 + alegria * .15, 0, 1);
    c.cejas_altas = lim(miedo * .8 + ruido(this.t * .4, this.semilla + 31) * .12, 0, 1); c.ojos_abiertos = miedo * .8; c.disgusto = lim(enfado * .4 + miedo * .3, 0, 1);
    c.abrir = this.fatiga * .14 + rie * (.18 + .12 * Math.sin(this.t * 17)) + (this.gesto?.nombre === 'bostezar' ? .85 * suave(Math.sin(Math.PI * lim(this.gesto.ido / this.gesto.dura, 0, 1)) * 1.6 - .4) : 0);
    // Los labios siguen las letras de la frase.
    const h = orden.habla;
    if (h && h.id !== this.vozId) { this.vozId = h.id; const l = (h.texto ?? '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); this.voz = {l, t: 0, pulsos:Array.from(l.matchAll(/[a-zñ]{4,}/g),m=>m.index+1), dura: h.segundos ?? Math.max(.1,l.length * .065)}; }
    if (this.voz && (!h || this.voz.t > this.voz.dura)) this.voz = null;
    this.habla = !!this.voz;
    const B = {abrir: 0, labios_o: 0, labios_anchos: 0, labio_bajo: 0};
    if (this.voz) {
      const v = this.voz; v.t += dt;
      const ch = v.l[Math.floor(v.t / v.dura * v.l.length)] ?? ' ';
      const f = {a: [.46, 0, .1], e: [.28, 0, .35], i: [.13, 0, .5], y: [.13, 0, .45], o: [.33, .6, 0], u: [.14, .85, 0], f: [.05, 0, .1, .4], v: [.05, 0, 0, .3], ' ': [.04, 0, 0]}[ch] ?? ('bmp,.?!'.includes(ch) ? [0, .1, 0] : [.14, .08, .16]);
      [B.abrir, B.labios_o, B.labios_anchos, B.labio_bajo] = [f[0], f[1], f[2], f[3] ?? .08];
      c.cejas_altas = lim(c.cejas_altas + Math.max(0, ruido(this.t * 1.6, this.semilla + 3)) * .3, 0, 1);
    }
    for (const k in B) c[k] = (c[k] ?? 0) + B[k];
    for (const k in c) this.cara[k] = mezcla(c[k], this.cara[k] ?? 0, Math.exp(-dt * (k === 'parpadeo' || k.startsWith('mira') ? 60 : k in B ? 22 : 5)));
  }

  // Lo que la cabeza necesita saber.
  informe() {
    const r = {x: this.x, z: this.z, yaw: this.yaw, velocidad: this.v, sentado: this.asiento.estado === 'sentado', gestoTerminado: this.gestoTerminado, atascado: this.atascado};
    if (this.asiento.estado !== 'pie') { r.x = this.asiento.salida.x; r.z = this.asiento.salida.z; }
    return r;
  }
}

// Saca esqueleto y capturas de un GLB empaquetado, sin 3D.
export function leeGlb(buffer) {
  const v = new DataView(buffer), n = v.getUint32(12, true), g = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, n))), base = 28 + n;
  const nums = i => {
    const a = g.accessors[i], w = {SCALAR: 1, VEC3: 3, VEC4: 4}[a.type], o = base + (g.bufferViews[a.bufferView].byteOffset ?? 0) + (a.byteOffset ?? 0), c = a.count * w;
    if (a.componentType === 5122) return Float32Array.from(new Int16Array(buffer.slice(o, o + c * 2)), x => x / 32767);
    return new Float32Array(buffer.slice(o, o + c * 4));
  };
  const nodos = g.skins[0].joints, de = new Map(nodos.map((k, i) => [k, i])), padre = new Map();
  g.nodes.forEach((x, k) => x.children?.forEach(h => padre.set(h, k)));
  const huesos = nodos.map(k => ({nombre: g.nodes[k].name, padre: de.get(padre.get(k)) ?? -1, t: g.nodes[k].translation ?? [0, 0, 0], q: g.nodes[k].rotation ?? [0, 0, 0, 1]}));
  const extra = g.scenes[0].extras, clips = {};
  for (const a of g.animations) {
    const c = clips[a.name] = {...extra.movimientos[a.name], q: huesos.map(() => null)};
    for (const {sampler, target} of a.channels) {
      const s = a.samplers[sampler];
      if (target.path === 'translation') { c.tiempos = nums(s.input); c.n = c.tiempos.length; c.pelvis = nums(s.output); } else c.q[de.get(target.node)] = nums(s.output);
    }
    if (c.pisa_izq && !c.pisa_izq.length) c.pisa_izq = [0];
  }
  return {malla:malla(buffer,g,base),id: extra.id, sexo: extra.sexo, edad: extra.edad, zancada: extra.zancada, huesos, clips};
}

// El cerebro reserva un sitio. Solo los bancos tienen una cota de asiento.
export function asientoDe(orden, calle) {
  const s = orden.sitio;
  const banco = s && calle.objetos.find(o => o.id === s.objeto && o.tipo === 'banco');
  const sitio = banco?.sitios[s.indice];
  orden.asiento = sitio ? {x:sitio.x, z:sitio.z, yaw:sitio.yaw, altura:sitio.altura} : null;
  return orden.asiento;
}
