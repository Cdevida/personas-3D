// Utilidades de las pruebas, sin dependencias del visor.
import {readFileSync, readdirSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {leeGlb} from './cuerpo.mjs';

const raiz = process.env.PERSONAJES ? pathToFileURL(process.env.PERSONAJES + '/') : new URL('../Personajes/', import.meta.url);
export const reparto = readdirSync(raiz).filter(id => /^(Policia|Ciudadana)_/.test(id));
export function carga(id) {
  const f = readFileSync(new URL(`${id}/${id}_LOD0.glb`, raiz));
  return leeGlb(f.buffer.slice(f.byteOffset, f.byteOffset + f.length));
}
