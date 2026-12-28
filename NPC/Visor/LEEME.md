# Azahar
Abre **Visor.html** con doble clic en un navegador con WebGL 2.
Mantén juntos Visor.html, Visor.js y Datos/. Funciona sin servidor ni conexión.
Auto empieza en media y evalúa cada dos segundos el ritmo y los fotogramas lentos.
Para volver a probar una calidad descartada, cambia de calidad y vuelve a Auto.
En Calle arrastra para girar, acerca con la rueda o dos dedos y toca a alguien
para ver su actividad, seguirle o hablarle. Cine alterna cara, pies en marcha y grupo.
A pie usa WASD, Mayús y arrastre del ratón. En táctil lleva la palanca al borde para correr.
En Movimientos, Comparar añade un intérprete del otro sexo. El paso manual avanza 1/60 s.
Las seis acciones con objeto tienen plano medio y detalle con Manos o `visor.plano('manos')`.

En Acción elige quién actúa, cambia su pareja o pulsa Con pareja para ver la toma en solitario.
Auto sigue el recorrido, Manos acerca el arma y Comparar muestra hasta dos parejas.

## Rehacer y probar con Node 24 desde Visor
```sh
export PATH="$HOME/.local/bin:$PATH" RAYON_NUM_THREADS=4
nice -n 10 node empaqueta.mjs
nice -n 10 taskset -c 0-3 node pruebas.mjs principal 2 --movil
```
Relee los 13 GLB y ../Accion, incluido el binario. Con --sin-calibrar conserva ../Cuerpo/posturas.mjs.
Sin esa opción recalcula los agarres al sustituir las mallas. Three y Rolldown se leen de NPC.
Las pruebas usan playwright-core de NPC y Chromium de ~/.cache/ms-playwright.
El número fija la calidad de 1 a 3. Hay pruebas separadas.
- `vistas`, `calle` y `catalogo` cubren subtítulos, 3600 pasos y 53 tomas en Mateo y Lucía.
- `movil` abre en vertical y `detalle` recoge lluvia, pelo, móvil y vaso.
- `revision` reúne `controles` y `objetos`. `directo` prueba Auto con lectura síncrona de un píxel.
- `planos` sigue la carrera y Cine. `rostros` comprueba las 16 deformaciones y el ánimo.
- `medida` registra simulación, recogidas de memoria, cargas y programas al cambiar la distancia.
- `manos` recoge los seis detalles. Para las 24 láminas usa `node laminas.mjs 0123 2 && python3 laminas.py`.
- `node pruebas.mjs accion 1 0` admite grupos 0 a 6 en orden de menú y 7 para controles.
  Para dividir un grupo, ejecuta 1a y luego 1b, por ejemplo. El 0 mide los pies a 60 Hz en las cuatro mallas LOD0.
Aquí Chromium necesitó /tmp/visor-local.so para cerrar canales locales. El visor funciona sin ella.
Espera a `window.visor.listo`. Expone mundo, personas, camara, ips, nivel, ir('Calle'),
ir('Movimientos'), movimientos, reproducir(nombre), comparar(true), detener(), avanzar(segundos),
pintar() y reanudar(). Con ?manual arranca detenido. En reproducción, visor.registro() recoge
hasta 1200 intervalos, tiempos de CPU y cambios que coinciden con demoras de al menos 40 ms.
`visor.accion('empujon',{pareja:true,con:'Policia_Lucia'})` abre Acción. También admite el nombre de la persona.
Consulta `visor.movimientosAccion` y `visor.tomaAccion` para duración, instante y tiempo de la escena.
Los golpes sin pareja propia usan una reacción aproximada trasladada al impacto. En Combinación responde al último.
El fondo de marcha se repite cada 40 m. En comparación puede patinar el segundo intérprete al cambiar
de ritmo. El reflejo usa la altura de la acera. La transluz de orejas es aproximada.

## Vídeo de Cotidianos
`Movimientos.mp4` y `Agarres.mp4` están al día con los agarres del 28/12/2026. Para rehacerlo con los 53 movimientos y 3 gestos de policía, usa
```sh
node graba.mjs /ruta/fotogramas 0 1
blender -b --python une.py -- /ruta/fotogramas "$PWD/Movimientos.mp4"
```

### Vídeo de la acción
```sh
node graba-accion.mjs /ruta/fotogramas-accion 0 1
blender -b --python une.py -- /ruta/fotogramas-accion "$PWD/Accion.mp4"
```
En las escenas de dos personas, primero actúa él y después ella.
