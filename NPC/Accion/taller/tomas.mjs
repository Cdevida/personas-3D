import {fuentes} from './fuentes.mjs'
// Nombre, fuente y extremos en el BVH (T = 0), duración en intervalos de 1/60 s.
export const tomas=[]
let grupo
for(const linea of `
Saltar
saltar_corriendo 127_27 2 212 105 127_25 2 207 102
trepar_un_muro 01_04 441 1020 152 01_12 1750 2090 145
descolgarse 01_12 2260 2620 121 01_11 1200 1530 116
saltar_desde_alto 01_11 1270 1580 92 01_11 3510 3790 88
rodar_por_el_suelo 127_23 38 288 125 128_10 52 326 130
tirarse_al_suelo 90_18 15 219 98 128_09 42 172 72
pasar_por_debajo 127_29 1 207 103 127_29 15 203 89
avanzar_agachado 139_29 1505 1925 200 139_29 868 1139 132
arrastrarse 111_03 280 661 178 111_03 375 794 183
Golpear
guardia *
directo_izquierdo *
gancho *
gancho_ascendente *
combinacion *
codazo *
rodillazo *
patada_frontal *
patada_lateral *
patada_circular *
empujon *
Defenderse
bloquear_arriba *
bloquear_abajo *
cubrirse_la_cabeza *
esquivar_atras *
esquivar_de_lado *
agacharse_y_esquivar *
soltarse_de_un_agarre *
agarrar_y_tirar *
forcejear *
proteger_a_otro *
Recibir
golpe_en_la_cara *
golpe_en_el_cuerpo *
tambalearse *
caer_de_espaldas 90_17 274 575 110 90_16 297 569 102
caer_de_frente 90_18 12 266 100 90_18 29 308 97
levantarse_de_espaldas 139_18 129 653 226 140_08 277 718 208
levantarse_boca_abajo 140_01 125 625 222 139_16 87 531 204
Arma
sacar_la_pistola *
apuntar *
disparar *
recargar *
guardar_la_pistola *
asomarse_y_cubrirse *
Bate
guardia_con_bate *
batazo_lateral *
batazo_de_arriba *
parar_con_el_bate *
Tensión
encararse *
amenazar_con_el_dedo *
levantar_las_manos *
reducir_y_esposar *
ser_esposado *
`.trim().split('\n')){
 const [n,h,a,b,c,m,x,y,z]=linea.split(' ')
 if(!h)grupo=n
 else if(h=="*")tomas.push([n,grupo,...fuentes[n]])
 else tomas.push([n,grupo,[h,+a,+b,+c],[m,+x,+y,+z]])
}
