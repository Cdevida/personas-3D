import {fuentes,pasos} from './fuentes.mjs'
export function manual(nombre){
 if(/caer|tirarse/.test(nombre))return 'claves por apoyos de cuerpo entero'
 if(/encararse|levantar_las|tambalearse/.test(nombre))return 'brazos, torso y mirada'
 if(!fuentes[nombre])return /levantarse|rodar|pasar_por/.test(nombre)?'apoyos':'trayectoria y apoyos'+(/valla|muro|descolgar|arrastrarse|caer|tirarse|agachado/.test(nombre)?', extremidades':'')
 if(/bate|batazo/.test(nombre))return 'brazos, muñecas y cierre de las manos sobre el bate'+(nombre=='sacar_el_bate'?', extracción completa':'')
 if(/pistola|apuntar|disparar|recargar|asomarse/.test(nombre))return 'brazos, torso, mirada y arma'+({recargar:', cargador y mirada',disparar:', retroceso',asomarse_y_cubrirse:', regreso por el mismo paso'}[nombre]||'')
 if(/espos|soltarse|agarrar|forcejear|levantar_las|empujon|cubrirse/.test(nombre))return 'brazos y contacto'
 if(/bloquear|codazo|amenazar/.test(nombre))return 'brazo activo'
 if(/golpe_en/.test(nombre))return 'reacción de cabeza, columna y manos'
 if(nombre=='rodillazo')return 'recogida de la pierna'
 if(/esquiv/.test(nombre))return 'altura de manos'
 return 'apoyo y ajuste al impacto'
}
export function toma([id,a,b]){return id+' '+a+'–'+b}
export function detalle(n,f,m){
 const paso=pasos[n]?.[+m]
 return toma(f)+(paso?' + '+toma(paso):'')
}
