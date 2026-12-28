# Acción

55 movimientos a 60 Hz. Metros, Y arriba, +Z al frente. Desde esta carpeta, con Node 24 o en el empaquetador del visor.

```js
import {carga, clips, caraEn, objetosEn} from './accion.mjs'
import * as piezas from './objetos.mjs'

carga(buffer) // ArrayBuffer o Uint8Array de Movimientos-accion.bin, una vez
Object.assign(datos.clips, clips(datos.sexo, datos.id))
const c = datos.clips.directo_derecho
motor.muestra(c, t, motor.q, motor.pel)
motor.fk()
Object.assign(motor.cara, caraEn(c, t))
for (const o of objetosEn(c, t)) {
  // Crear una vez con piezas[o.nombre](THREE) y reutilizar el grupo.
  // Aplicar o.posicion y o.giro en el espacio de o.hueso.
  if (o.cierre) grupo.userData.cierra(o.cierre, o.aros) // grupo de las esposas
}
```

- `clips('h')` y `clips('m')` usan a Mateo y Lucía. Con el id se eligen las proporciones exactas, también las de Ramón y Carmen. Los clips se comparten por id. `pelvis` incluye el recorrido y por eso `velocidad` vale cero. Usar la toma de cuerpo entero sin sumar otro avance ni volver a fijar los pies. Mantener el origen del clip durante el movimiento.
- Hueso 0 es pelvis, 13 derecha y 36 izquierda. Con `null` el objeto está en la escena local. Cuaterniones xyzw. `objetos` guarda intervalos inclusivos y claves, `contactos` los apoyos, `impacto` el primero e `impactos` todos. Tiempos en segundos salvo `primero`, `ultimo` y `vuelo`, que son índices. La plataforma de salida mide 89 cm.
- Elegir en `c.pareja` por `nombre` de la respuesta y `con` (id del otro). Situarlo en (x, 0, z) y sumar `giro` al rumbo del primero. Si el primero está en t, el otro está en t − desfase. Los puntos se expresan respecto al origen del clip.
- Las entradas con `escena` añaden acompañante sin impacto puntual. El visor y los GLB quedan intactos. `Cuerpo.paso` aplica sus propias capas, así que para reproducir estas coreografías hay que dar prioridad a las pistas y aplicar aparte las caras y los objetos.

## Procedencia y lectura de la tabla

BVH del Carnegie Mellon Graphics Lab convertidos por B. Hahne (CGSpeed), a 120 Hz con T en 0. Cada tramo descendente se recorre al revés. Tras el signo + figura la captura independiente de las piernas y el desplazamiento. R y C indican tomas alternativas de Ramón y Carmen. En el resto varían ritmo, altura y amplitud sobre la toma de Mateo o Lucía. Las guardias son fragmentos con entrada y salida propias, sin bucle. Conviene fundir los cambios de clip en el juego.

Cada fila enlaza la tira de Mateo y Lucía. [Detalle](Detalle/) contiene los pilotos anteriores, la guardia y las revisiones de caídas, bate, arma, tensión y empujón en 16 instantes, con primeros planos y las cuatro personas en orden Mateo, Lucía, Ramón y Carmen. El pelo usa la media del color de vértice por primitiva sobre la textura.

**r** es el mínimo de las cuatro correlaciones de Pearson. Centro cada eje de pelvis, tobillos, muñecas y cabeza y reúno las seis trayectorias. La referencia usa la misma adaptación de proporciones, orientación, pasos y tiempo que el clip antes de corregir las poses. En los gestos con brazos manuales, entre paréntesis va el mínimo sin las dos manos. No se exige 0,85 a las trayectorias construidas a mano. Los dedos y expresiones se añaden a todos.

|Movimiento|Mateo|Lucía|r|Trabajo manual|
|---|---|---|---|---|
|[Saltar la valla](Tiras/saltar_la_valla.jpg)|127_25 3–193|127_27 3–193|0,963|trayectoria y apoyos, extremidades|
|[Saltar corriendo](Tiras/saltar_corriendo.jpg)|127_27 2–212|127_25 2–207|0,999|trayectoria y apoyos|
|[Trepar un muro](Tiras/trepar_un_muro.jpg)|01_04 441–1020|01_12 1750–2090|0,633|trayectoria y apoyos, extremidades|
|[Descolgarse](Tiras/descolgarse.jpg)|01_12 2260–2620|01_11 1200–1530|-0,140|trayectoria y apoyos, extremidades|
|[Saltar desde alto](Tiras/saltar_desde_alto.jpg)|01_11 1270–1580|01_11 3510–3790|-0,470|trayectoria y apoyos|
|[Rodar por el suelo](Tiras/rodar_por_el_suelo.jpg)|127_23 38–288|128_10 52–326|0,999|apoyos|
|[Tirarse al suelo](Tiras/tirarse_al_suelo.jpg)|Claves|Claves|0,337|claves por apoyos de cuerpo entero|
|[Pasar por debajo](Tiras/pasar_por_debajo.jpg)|127_29 1–207|127_29 15–203|1,000|apoyos|
|[Avanzar agachado](Tiras/avanzar_agachado.jpg)|139_29 1505–1925|139_29 868–1139|0,989|trayectoria y apoyos, extremidades|
|[Arrastrarse](Tiras/arrastrarse.jpg)|111_03 280–661|111_03 375–794|0,590|trayectoria y apoyos, extremidades|
|[Directo derecho](Tiras/directo_derecho.jpg)|13_17 150–298|17_10 1456–1596|0,989|apoyo y ajuste al impacto|
|[Guardia](Tiras/guardia.jpg)|13_18 476–684 · R 14_02 1075–1330|76_03 370–551 · C 17_10 1355–1540|0,991|apoyo y ajuste al impacto|
|[Directo izquierdo](Tiras/directo_izquierdo.jpg)|135_09 434–620|17_10 1540–1638|0,988|apoyo y ajuste al impacto|
|[Gancho](Tiras/gancho.jpg)|14_02 1703–1880 · R 15_13 1490–1686|17_10 785–965 · C 14_01 1761–1941|0,989|apoyo y ajuste al impacto|
|[Gancho ascendente](Tiras/gancho_ascendente.jpg)|15_13 1490–1686|17_10 2099–2241|0,997|apoyo y ajuste al impacto|
|[Combinación](Tiras/combinacion.jpg)|143_23 237–571 + 13_17 147–483|17_10 1480–1710|0,994|apoyo y ajuste al impacto|
|[Codazo](Tiras/codazo.jpg)|14_02 941–1100|13_17 1995–2162|0,863 (0,990)|brazo activo|
|[Rodillazo](Tiras/rodillazo.jpg)|135_04 288–455|144_05 715–904|0,922|recogida de la pierna|
|[Patada frontal](Tiras/patada_frontal.jpg)|135_04 265–479|144_05 2158–2370|0,997|apoyo y ajuste al impacto|
|[Patada lateral](Tiras/patada_lateral.jpg)|135_11 453–730 · R 135_11 200–456|135_11 1187–1428 · C 135_11 2004–2224|0,998|apoyo y ajuste al impacto|
|[Patada circular](Tiras/patada_circular.jpg)|135_07 10–223|135_07 352–545|0,999|apoyo y ajuste al impacto|
|[Empujón](Tiras/empujon.jpg)|13_17 159–339|13_17 966–1158|0,913 (0,993)|brazos y contacto|
|[Bloquear arriba](Tiras/bloquear_arriba.jpg)|135_10 1050–1286|144_07 870–1108|0,875 (0,987)|brazo activo|
|[Bloquear abajo](Tiras/bloquear_abajo.jpg)|135_05 448–681 · R 135_05 844–1092|144_26 585–819|0,869 (0,990)|brazo activo|
|[Cubrirse la cabeza](Tiras/cubrirse_la_cabeza.jpg)|76_03 805–1048|23_20 16–241 + 76_01 71–279|0,941 (0,999)|brazos y contacto|
|[Esquivar atras](Tiras/esquivar_atras.jpg)|76_01 58–270|76_02 355–603|0,884 (0,963)|altura de manos|
|[Esquivar de lado](Tiras/esquivar_de_lado.jpg)|76_03 583–818 · R 76_03 660–927|139_14 480–665 · C 139_14 627–822|0,998 (0,997)|altura de manos|
|[Agacharse y esquivar](Tiras/agacharse_y_esquivar.jpg)|77_09 126–480 + 76_03 441–621|139_09 534–912 + 139_14 482–680|0,978 (0,997)|altura de manos|
|[Soltarse de un agarre](Tiras/soltarse_de_un_agarre.jpg)|19_03 106–412|19_05 93–320|0,880 (0,997)|brazos y contacto|
|[Agarrar y tirar](Tiras/agarrar_y_tirar.jpg)|18_03 106–412|18_05 93–395|0,990 (0,999)|brazos y contacto|
|[Forcejear](Tiras/forcejear.jpg)|18_05 60–373|19_05 60–373|0,951 (0,999)|brazos y contacto|
|[Proteger a otro](Tiras/proteger_a_otro.jpg)|22_10 31–310|22_10 197–495|0,995|apoyo y ajuste al impacto|
|[Golpe en la cara](Tiras/golpe_en_la_cara.jpg)|76_03 390–594|76_02 146–339|0,934 (0,984)|reacción de cabeza, columna y manos|
|[Golpe en el cuerpo](Tiras/golpe_en_el_cuerpo.jpg)|77_09 119–357 + 76_01 604–789|139_09 524–771 + 76_02 174–359|0,936 (0,990)|reacción de cabeza, columna y manos|
|[Tambalearse](Tiras/tambalearse.jpg)|76_01 10–263|76_02 176–479|0,902 (0,984)|brazos, torso y mirada|
|[Caer de espaldas](Tiras/caer_de_espaldas.jpg)|Claves|Claves|0,075|claves por apoyos de cuerpo entero|
|[Caer de frente](Tiras/caer_de_frente.jpg)|Claves|Claves|0,701|claves por apoyos de cuerpo entero|
|[Levantarse de espaldas](Tiras/levantarse_de_espaldas.jpg)|139_18 129–653|140_08 277–718|0,993|apoyos|
|[Levantarse boca abajo](Tiras/levantarse_boca_abajo.jpg)|140_01 125–625|139_16 87–531|0,987|apoyos|
|[Sacar la pistola](Tiras/sacar_la_pistola.jpg)|139_05 48–253 + 77_03 60–221|139_05 401–195 + 76_01 616–808|0,805 (0,970)|brazos, torso, mirada y arma|
|[Apuntar](Tiras/apuntar.jpg)|79_96 54–247 + 77_03 18–221|80_03 21–182 + 139_14 485–699|0,894 (0,989)|brazos, torso, mirada y arma|
|[Disparar](Tiras/disparar.jpg)|80_03 148–294 + 76_01 600–755 · R 80_03 296–461|79_96 244–408 + 77_03 99–207 · C 79_96 168–323|0,512 (0,927)|brazos, torso, mirada y arma, retroceso|
|[Recargar](Tiras/recargar.jpg)|79_96 120–509 + 76_02 179–492|80_03 231–612 + 139_14 485–699|0,793 (0,996)|brazos, torso, mirada y arma, cargador y mirada|
|[Guardar la pistola](Tiras/guardar_la_pistola.jpg)|139_05 239–36 + 77_03 220–51|139_05 194–394 + 76_01 807–607|0,791 (0,968)|brazos, torso, mirada y arma|
|[Asomarse y cubrirse](Tiras/asomarse_y_cubrirse.jpg)|139_14 342–524|139_14 613–794|0,894 (0,991)|brazos, torso, mirada y arma, regreso por el mismo paso|
|[Sacar el bate](Tiras/sacar_el_bate.jpg)|124_07 50–304 + 77_03 38–272|124_07 750–972 + 76_02 136–343|0,692 (0,989)|brazos, muñecas y cierre de las manos sobre el bate, extracción completa|
|[Guardia con bate](Tiras/guardia_con_bate.jpg)|124_07 98–308 + 124_07 197–337|124_07 736–984 + 76_03 707–916|0,946 (0,985)|brazos, muñecas y cierre de las manos sobre el bate|
|[Batazo lateral](Tiras/batazo_lateral.jpg)|124_07 210–430|124_07 842–1060|0,954 (0,980)|brazos, muñecas y cierre de las manos sobre el bate|
|[Batazo de arriba](Tiras/batazo_de_arriba.jpg)|79_01 247–431 + 77_03 61–225|80_71 651–809 + 135_09 202–340|0,867 (0,997)|brazos, muñecas y cierre de las manos sobre el bate|
|[Parar con el bate](Tiras/parar_con_el_bate.jpg)|124_08 112–339|124_08 415–689 + 76_02 242–508|0,863 (0,995)|brazos, muñecas y cierre de las manos sobre el bate|
|[Encararse](Tiras/encararse.jpg)|76_01 246–12|76_02 491–180|0,944 (0,996)|brazos, torso y mirada|
|[Amenazar con el dedo](Tiras/amenazar_con_el_dedo.jpg)|19_10 139–534|18_10 1209–1490|0,780 (0,987)|brazo activo|
|[Levantar las manos](Tiras/levantar_las_manos.jpg)|77_03 65–360|76_01 60–272|0,529 (0,931)|brazos, torso y mirada|
|[Reducir y esposar](Tiras/reducir_y_esposar.jpg)|19_05 90–368 + 77_03 14–205|19_04 105–357 + 76_01 773–587|0,761 (0,982)|brazos y contacto|
|[Ser esposado](Tiras/ser_esposado.jpg)|18_05 90–368 + 77_03 14–205|18_04 105–357 + 76_01 773–587|0,782 (0,980)|brazos y contacto|

## Comprobaciones y límites

- [Mano izquierda](Comprobacion/identidad-mano.txt). Tras generar la ronda 3, conservar su binario en Referencia. Para reproducir solo este retoque, ejecutar `nice -n 10 node taller/retoque.mjs /tmp/accion-retoque.bin`. Con `BINARIO=/tmp/accion-retoque.bin` se pueden ejecutar tanto las pruebas como `nice -n 10 node taller/identidad-mano.mjs`. La comparación admite cambios del antebrazo izquierdo a las falanges únicamente durante el agarre y sus transiciones.
- En Detalle, los archivos [de apuntado](Detalle/agarre_apuntar.jpg) y [de disparo](Detalle/agarre_disparar.jpg) y los demás con prefijo «agarre_» muestran tres momentos desde la derecha del personaje, de frente y desde la izquierda. Se generan con `bash taller/tiras-mano.sh`. En cada fotograma de agarre se mide la distancia mínima de la palma y de la zona distal de cada dedo a la malla derecha o al mango. La profundidad se contrasta con los triángulos de la derecha y una aproximación de los sólidos del arma. Al unir y separar se comprueba la profundidad, sin exigir contacto. El pulgar derecho conserva su postura original.

- [Comparación clip a clip](Comprobacion/identidad.txt) con `nice -n 10 node taller/ronda.mjs`. Se comparan los bloques binarios y los metadatos de las 152 pistas protegidas, salvo los índices de almacenamiento y la colocación de la pareja de empujón. Usar `pareja.instante` para el contacto, que depende de la talla del receptor.
- Las caídas se resuelven por apoyos. Se mide el hueco bajo la suela más baja hasta que la cadera llega a 12 mm del suelo de espaldas, o hasta el primer apoyo de cadera, rodilla o mano en las otras dos. El límite es 9 mm. [Contraste con la ronda anterior](Comprobacion/caidas.txt) mediante `nice -n 10 node taller/contraste.mjs`. Se registra la proximidad del tronco a 27 mm y la de la cabeza a 12 mm. Se comprueba la gravedad en las fases de vuelo de los saltos.
- En el bate se mide cada falange distal una vez cerrado el agarre. La desviación máxima de muñeca es de 30,72°. El desvío entre el cañón y la dirección de la cabeza al apuntar o disparar llega a 3,27°. Los ojos se aproximan a partir de la cabeza. La mayor separación medida en las falanges distales del bate es de 1,17 mm. No se simula la presión entre las dos manos. Según el ángulo aún se ve hueco entre los puños y el pulgar puede quedar poco cruzado.

- Desde Accion, ejecutar `nice -n 10 node pruebas.mjs Mateo` y repetir con Lucia, Ramon y Carmen. Con `DATOS=1` se imprimen también las columnas de [Comprobacion](Comprobacion/) en orden de correlación completa, sin manos, recorrido máximo de un pie en cm y grados medios frente al referente del otro sexo. [Medidor externo](Comprobacion/vida.txt). Para reconstruir la ronda 3 previa a este retoque, usar `nice -n 10 node taller/fabrica.mjs` y `bash taller/tiras.sh`.
- En LOD0, máximos de 3,64° entre antebrazo y metacarpo medio, 1,57 mm de separación del pulgar en puños, 19,00 mm de arrastre durante los apoyos detectados y 0,06 mm de hundimiento. Impactos en m/s de 6,01–9,80 en puños, 8,04–12,00 en patadas y 18,28–21,67 en la punta del bate.
- 112 encajes, con distancia máxima de 38,15 mm. El empujón se comprueba por las dos manos contra el torso y las clavículas. Con mucha diferencia de talla el contacto queda alto, sobre todo con Mateo y Carmen. Se comprueban las zonas del choque de dos fotogramas antes a seis después, los bates de uno antes a uno después y las pelvis durante toda la escena. Puede haber cruces de ropa o de otras extremidades. Los apoyos se detectan por altura y velocidad. El giro de talón y la transición de carga pueden deslizar fuera de esos intervalos.
- El agarre se mide sobre vértices contra los sólidos principales. Los arcos de las esposas cierran por separado. Se mide el centro respecto al antebrazo. Puede haber cruces con las mangas. El forcejeo puede perder contacto al final. El arrastre alterna apoyos por fase de avance, sin fijar cada codo al suelo. El retroceso y la recarga son gestos manuales. No he probado la reproducción en tiempo real dentro del visor.
