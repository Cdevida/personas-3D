# Visor del Taller de modelaje

El visor lee el esqueleto y las medidas del LOD0 al cargar cada cuerpo. Las correcciones de postura se calculan en el trabajador de gestos. Para probar una nueva exportación, recargar la página y volver a seleccionar a la persona.

## Chaleco rígido y radio de pecho

Exportar un número en `scenes[scene].extras.salientePecho`, en metros, en la misma escena que `extras.percha`. Es el **espesor añadido hacia delante** por el equipo respecto al pecho vestido sin equipo. Medir en reposo a lo largo de +Z en la zona que recorren los antebrazos. Incluir la radio y los portacargadores que sobresalgan en esa zona. Excluir la antena y los brazos. Medir cada personaje por separado y conservar el mismo dato en todos los niveles.

Ejemplo para un equipo que añade 6,5 cm

```json
{"extras":{"percha":1,"salientePecho":0.065}}
```

El visor limita esta medida a 15 cm. En los primeros GLB de Pilar e Iago no venía el dato. Si hay una radio de pecho anclada, se estima el frente a partir de la carcasa, las cinchas y las tapas del chaleco. Los demás cuerpos sin este dato mantienen sus posturas. Se comprueba la postura con ambas manos y se reserva alcance para la que sostiene el guardamanos.

## Equipo del modelo

Nombres de nodo exactos en minúsculas, una raíz por pieza, en cada nivel de detalle que la lleve. El visor mantiene la elección por persona durante la sesión. En «Todos juntos» cada botón afecta sólo a quienes tengan la pieza. No añadir huesos ni cambiar los índices de Bip01.

| Nodo | Montaje |
|---|---|
| `casco` | Hijo de la cabeza, geometría en metros con la calota orientada como el personaje en reposo. Se admite escala inicial cero. Para recoger el pelo usar `extras.recoger` con el nombre de nodo y la forma separados por un punto, por ejemplo `cabello.corr_casco`. El borde derecho sirve de referencia para saludar. |
| `guantes`, `gafas`, `pasamontañas` | Piezas independientes. Mantener manos debajo de los guantes. Las gafas y el pasamontañas siguen la cabeza. |
| `radio` | Para el pecho, hija de `Bip01 Spine2`, con `extras.hueso` igual a 3 y `extras.reposo` como matriz mundial de reposo de 4 × 4 por filas. La última columna contiene XYZ en metros. Mantener el origen de Pilar e Iago junto a los mandos, centro de carcasa a −57 mm en Y local y pantalla hacia +Z. Con hueso 0 se mantiene el recorrido de cintura. |
| `escudo` | Nodo rígido hijo de `Bip01 L Forearm` (35). Situar el pivote en el agarre, con la traslación local ajustada a cada brazo. +X local hacia la cara exterior del tablero, +Y arriba y ancho sobre Z, como en los pilotos de Antidisturbios. El antebrazo lleva el punto de apoyo. En la UIP real el pivote coincide con el centro del asa. |
| `visera` | Hija directa de `Bip01 Head` (5). Origen en el eje de las bisagras. Exportar bajada, +X sobre la bisagra, +Z hacia delante. Gira −96° en X local al abrir. El nodo admite `extras.abierta` para el reposo del capitán y `extras.anguloAbierta` en grados. La mano sigue el borde derecho al girar. |

Los movimientos de Antidisturbios se sirven desde `servidor.py`. Si el servidor seguía abierto desde la versión anterior, volver a iniciarlo para renovar el catálogo. Las acciones de pareja se muestran sólo desde el lado del portador. El gancho no genera escudos ni viseras para modelos sin esas piezas.

## Línea UIP

En la lista de personajes, elegir **Línea UIP**. La secuencia dura unos 22 segundos y se repite. Durante la primera espera los escudos descansan en el suelo. Si se adelanta la orden se termina de recoger el escudo antes de salir. Álvaro ordena el avance, los seis agentes bajan las viseras, dan cuatro pasos, aguantan y golpean dos veces el escudo. Tras la orden de alto retroceden y vuelven a levantar las viseras.

- **Pausa** detiene el reloj. Se puede cambiar de vista con la fila parada.
- **Ordenar avance** adelanta la salida desde formación. Durante el regreso deja pedida la siguiente salida.
- **Ordenar alto** durante la marcha termina el paso en curso antes de volver. Si ya hay un golpe en marcha, deja que acabe la serie.
- **Frente**, **Lado**, **Desde el capitán** y **Detrás** mantienen la fila en cuadro. **Volver al visor** recupera la persona, el equipo y la cámara anteriores. También se puede elegir otro personaje directamente.

### Modelos y movimiento

La lista toma los archivos `UIP_<Nombre>_LOD1.glb` detectados por el servidor. Álvaro ocupa el puesto de capitán. Con el reparto actual se suceden Asier, Genaro y Maialen dos veces, sin vecinos repetidos. Los demás cubren seis plazas separadas 0,75 m, repitiéndose si faltan modelos y rotando entre entradas si sobran. Se necesita `extras.servicio = "UIP"` en la escena y el mismo montaje que en Asier, incluida la visera. Al renovar los GLB, salir de la línea y dejar que se actualice la lista antes de volver a entrar.

`linea.js` usa la respiración y el movimiento del tronco de `en_formacion` con desfases individuales. Los tobillos se fijan en coordenadas del suelo durante el apoyo y las piernas se resuelven según la longitud de cada hueso. Las sombras de contacto son planos suaves. La escena no modifica las preferencias de equipo del visor individual.

`uip.js` resuelve el brazo izquierdo desde el asa vertical de 32 mm y compensa el giro del antebrazo en el escudo. La defensa sale del nodo `porra/defensa`, con el centro de la empuñadura 76 mm sobre el origen local. En la fila se suelta de la mano y cuelga del fiador para manipular la visera. En `senalar_y_ordenar` queda en el cinturón. Las pistas originales de cobertura alta y golpe bajo se conservan.


## Apoyos y expresiones

- En **Reposo** con escudo, la mano izquierda descansa en el borde y la derecha lleva la defensa. Al entrar en formación hay 1,15 s para soltar el canto, alcanzar el asa y levantar la tabla. El visor mide la altura de la geometría local respecto al asa. Conservar los ejes, el origen y las transformaciones aplicadas de Asier en los tres niveles. La talla común de Asier, Maialen y Genaro mide 1,07 × 0,31 m con esquinas de 42 mm. El canto queda a la cintura. El visor obtiene el ancho, el alto, el centro y la profundidad de la propia malla. En guardia ajusta el asa a la barbilla y las rodillas de la pose. En flexión profunda prima que el borde no atraviese el suelo.
- En **Agacharse**, el apoyo se calcula después de mezclar los giros de las piernas. **Parar** permite ver la subida en 0,45 s. Se conserva el apoyo de puntera cuando el movimiento levanta el talón.
- En **Brazos cruzados** se miden tres secciones de cada manga y se busca la flexión de cada dedo contra la malla ya doblada. Comprobar ambos lados al cambiar la ropa.
- En **Reír** la expresión de Biblioteca sustituye poco a poco la del GLB. Activar **Con vida** para ver el parpadeo espontáneo. Para comparar la abertura de los ojos, desactivarlo y parar a 0,5, 1 y 1,5 s.


## Prueba con cajas

Desde Taller-de-modelaje y con el entorno del proyecto, ejecutar una orden cada vez. Las cajas de prueba se crean únicamente en el navegador de captura. Cambiar `cajas` por `botones`, `radio` o `espalda` para los demás controles. Usar Iago en la prueba de botones.

```bash
bash herramientas/gpu.sh nice -n 10 node Visor/pruebas/captura.mjs Registro/gestos/equipo/cajas.jpg "await (await import('./pruebas/prueba-equipo.js')).pruebaEquipo('cajas','Iago')" 1470 1540
```

