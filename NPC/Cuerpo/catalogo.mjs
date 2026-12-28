import {writeFileSync} from 'node:fs';
import {carga,reparto} from './datos.mjs';
import {DE_MANO} from './cuerpo.mjs';

const titulos = {
  andar_2:'Andar con paso corto', andar_3:'Andar con paso largo', escribir_en_el_movil:'Escribir en el móvil',
  llamar_por_telefono:'Llamar por teléfono', reir:'Reír', alto:'Dar el alto', radio:'Hablar por radio',
  manos_al_cinturon:'Manos al cinturón', sentado_mirando:'Mirar alrededor sentado', sentado:'Permanecer sentado',
};
function grupo(n){
  if(n in DE_MANO) return 'Policía';
  if(/correr|trotar|frenar/.test(n)) return 'Correr';
  if(/andar|pararse|pasear/.test(n)) return 'Andar';
  if(n.startsWith('sentado')) return 'Sentarse';
  if(/hablar|asentir|escuchar|negar|calma|saludar|hombros|indicar|reir|aplaudir/.test(n)) return 'Hablar';
  if(/reposo|respirar|esperar|inquieto|peso|pensar|mirar_alrededor/.test(n)) return 'En reposo';
  return 'Cotidianos';
}
const tipos={};
for(const id of reparto){
  const d=carga(id);
  tipos[d.sexo==='h'?'hombre':'mujer']??=d;
}
const nombres = new Set([...Object.values(tipos).flatMap(d=>Object.keys(d.clips)),...Object.keys(DE_MANO)]);
const lista=Array.from(nombres,nombre=>{
  const titulo=titulos[nombre]??nombre[0].toUpperCase()+nombre.slice(1).replaceAll('_',' ');
  const mano=nombre in DE_MANO;
  const ficha={nombre,titulo,grupo:grupo(nombre),bucle:false,segundos:{},velocidad:{},origen:mano?'Cinemática inversa de Cuerpo':'Microsoft Rocketbox (MIT)'};
  for(const [sexo,d] of Object.entries(tipos)){
    const c=d.clips[nombre];
    ficha[sexo]=mano||!!c;
    ficha.bucle ||= !!c?.bucle;
    ficha.segundos[sexo]=mano?3.4:c?.segundos??null;
    ficha.velocidad[sexo]=Number(((c?.velocidad??0)/d.zancada).toFixed(4));
  }
  return ficha;
});
writeFileSync(new URL('./Movimientos.json',import.meta.url),JSON.stringify(lista,null,2)+'\n');
