// Vectores [x,y,z] y giros [x,y,z,w], sin dependencias.
export const TAU = Math.PI * 2, GRADO = Math.PI / 180;
export const lim = (v, a, b) => v < a ? a : v > b ? b : v;
export const mezcla = (a, b, t) => a + (b - a) * t;
export const suave = t => (t = lim(t, 0, 1), t * t * (3 - 2 * t));
export const vuelta = a => { a = (a + Math.PI) % TAU; return (a < 0 ? a + TAU : a) - Math.PI; };
export const frac = v => v - Math.floor(v);
export const mas = (a, b, s = 1) => [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s];
export const menos = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const por = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
export const punto = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const largo = a => Math.hypot(a[0], a[1], a[2]);
export const norma = a => { const l = largo(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export const qpor = (a, b) => [
  a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1],
  a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
  a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3],
  a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
export const qinv = q => [-q[0], -q[1], -q[2], q[3]];
export const qnorma = q => { const l = Math.hypot(...q) || 1; return [q[0] / l, q[1] / l, q[2] / l, q[3] / l]; };
export const qrota = (q, v) => {
  const x = 2 * (q[1] * v[2] - q[2] * v[1]), y = 2 * (q[2] * v[0] - q[0] * v[2]), z = 2 * (q[0] * v[1] - q[1] * v[0]);
  return [v[0] + q[3] * x + q[1] * z - q[2] * y, v[1] + q[3] * y + q[2] * x - q[0] * z, v[2] + q[3] * z + q[0] * y - q[1] * x];
};
export const qeje = (e, a) => { const s = Math.sin(a / 2); return [e[0] * s, e[1] * s, e[2] * s, Math.cos(a / 2)]; };
export const qmezcla = (a, b, t) => {
  const s = a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3] < 0 ? -t : t, r = 1 - t;
  return qnorma([a[0] * r + b[0] * s, a[1] * r + b[1] * s, a[2] * r + b[2] * s, a[3] * r + b[3] * s]);
};
export const qlog = q => {
  const s = q[3] < 0 ? -1 : 1, l = Math.hypot(q[0], q[1], q[2]);
  if (l < 1e-9) return [0, 0, 0];
  const k = s * 2 * Math.atan2(l, s * q[3]) / l;
  return [q[0] * k, q[1] * k, q[2] * k];
};
export const qexp = v => { const a = largo(v); return a < 1e-9 ? [0, 0, 0, 1] : qeje([v[0] / a, v[1] / a, v[2] / a], a); };
export const qentre = (a, b) => {
  a = norma(a); b = norma(b);
  const d = punto(a, b);
  if (d < -.99999) return qeje(norma(cruz(a, Math.abs(a[0]) < .9 ? [1, 0, 0] : [0, 1, 0])), Math.PI);
  const c = cruz(a, b);
  return qnorma([c[0], c[1], c[2], 1 + d]);
};
// Giro que lleva los ejes (delante, arriba) de una base a otra.
export const qbase = (z, y) => {
  z = norma(z); const x = norma(cruz(y, z)); y = cruz(z, x);
  const t = x[0] + y[1] + z[2];
  let q;
  if (t > 0) { const s = Math.sqrt(t + 1) * 2; q = [(y[2] - z[1]) / s, (z[0] - x[2]) / s, (x[1] - y[0]) / s, s / 4]; }
  else if (x[0] > y[1] && x[0] > z[2]) { const s = Math.sqrt(1 + x[0] - y[1] - z[2]) * 2; q = [s / 4, (y[0] + x[1]) / s, (z[0] + x[2]) / s, (y[2] - z[1]) / s]; }
  else if (y[1] > z[2]) { const s = Math.sqrt(1 + y[1] - x[0] - z[2]) * 2; q = [(y[0] + x[1]) / s, s / 4, (z[1] + y[2]) / s, (z[0] - x[2]) / s]; }
  else { const s = Math.sqrt(1 + z[2] - x[0] - y[1]) * 2; q = [(z[0] + x[2]) / s, (z[1] + y[2]) / s, s / 4, (x[1] - y[0]) / s]; }
  return qnorma(q);
};
// Azar propio y ruido suave de una dimensión.
export const azarDe = s => { let a = s >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
const h = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return (s - Math.floor(s)) * 2 - 1; };
export const ruido = (t, s) => { const i = Math.floor(t), f = t - i, u = f * f * f * (f * (f * 6 - 15) + 10); return mezcla(h(i + s * 57), h(i + 1 + s * 57), u); };
// Muelle con amortiguación crítica: llega sin rebotar. `media` es el tiempo en que recorre la mitad.
export const muelle = (e, meta, media, dt) => {
  const y = 2 * .6931 / media, j0 = e.x - meta, j1 = e.v + j0 * y, k = Math.exp(-y * dt);
  e.x = k * (j0 + j1 * dt) + meta; e.v = k * (e.v - j1 * y * dt);
  return e.x;
};
