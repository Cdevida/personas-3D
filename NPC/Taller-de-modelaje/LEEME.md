# Taller de modelaje

Conjunto de herramientas y pasos para hacer personajes 3D realistas para videojuegos: de ocho fotos de una persona inventada a un modelo con cuerpo, cara, piel, pelo, ropa, expresiones, 54 huesos y cuatro niveles de detalle.

Estas son solo las herramientas. Los personajes terminados se descargan aparte, en la versión publicada del repositorio.

## Qué hace falta

- Linux, Blender 5.3 con la extensión MPFB y sus recursos de sistema de MakeHuman, Python 3 con `numpy` y `Pillow`, Node 24 y `g++`.
- Una tarjeta gráfica NVIDIA es recomendable, no obligatoria: `herramientas/gpu_blender.py` pasa al procesador si no la encuentra.
- Los datos de base (`herramientas/datos/`: texturas, maniquí y patrones) van en `Taller-de-modelaje.zip`, en la versión publicada. La carpeta del repositorio lleva solo el código.
- Los guiones buscan las bibliotecas de Python en `../Taller/py`. Si las tienes instaladas en el sistema, no hace falta esa carpeta.

## Empezar

1. Crea `Personajes/<Nombre>/fotos/` con las ocho fotos (01 cuerpo, 02 tres cuartos, 03 cara, 04 perfil, 05 pelo, 06 manos, 07 ropa y 08 en la calle).
2. Copia `ejemplo/ficha.py` en `Personajes/<Nombre>/` y ajusta las medidas a tus fotos.
3. Sigue los pasos en orden, siempre desde la carpeta del taller.

Algunos guiones llevan el nombre del personaje para el que se escribieron (Yeray, Miriam, Manuel…). Sirven de ejemplo de ese tipo de cuerpo, pelo o ropa.

## Los pasos, en orden

Cada paso se mira en foto antes de pasar al siguiente. Un fallo se arregla donde nace, no encima.

| | Paso | Herramienta | Se mira |
|---|---|---|---|
| 1 | **Fotos realistas**, ocho por persona, y `ficha.md` | generador de imágenes | misma persona en las ocho; manos y rótulos |
| 2 | **Cuerpo y cara** HM08 con la ficha | `ficha.py`, `anat.py`, `encaje.py`, `cuerpo.py`, `esq.py` | gris, sin pelo, al lado de las fotos 01, 03 y 04 |
| 3 | **Piel** | `piel.py`, `retrato.py`, `dorso.py` | cara y brazo de cerca, foto 06 |
| 4 | **Prendas**, con patrón y simulación | `ropa.py`, `tela.cpp`, `liso.py` | cuatro lados; cero vértices dentro del cuerpo |
| 5 | **Pelo** desde el cuero cabelludo | `melena.py`, `peinado.py`, `vello.py` | frente, lado, detrás y arriba, foto 05 |
| 6 | **Uniforme y equipo** | `uniforme.py`, `viste.py`, `telas.py`, `botas.py`, `mats.py` | rótulos del derecho, cinturón de cerca, foto 07 |
| 7 | **Gesto y postura** | `esq.py`, `gesto.py` | codos relajados, manos sin cruces, mangas por detrás |
| 8 | **Montaje y fotos** | `ver8.py` monta, `muestra.py` y `escena.py` fotografían | cuerpo, cara, torso, cinto, pelo, manos y brazo |
| 9 | **Modelo para el juego** | exportador | 54 huesos, expresiones, tres niveles, abierto en Blender |
| 10 | **Láminas** junto a las fotos del paso 1 | | mismo encuadre y tamaño |

## Estudio de cuerpo, piel y pelo

Desde la raíz del taller, con las ocho fotos aprobadas y la ficha individual preparada, ejecutar una orden cada vez. Sustituir el nombre para la segunda persona.

```bash
export PATH="$HOME/.local/bin:$PATH"
export PYTHONPATH="$PWD/../Taller/py"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
set -e
nombre=Vera
bash herramientas/taller.sh "$nombre" gris
nice -n 10 python3 herramientas/compara.py --persona "$nombre"
bash herramientas/taller.sh "$nombre" cuerpo
PYTHONPATH="herramientas:$PYTHONPATH" nice -n 10 python3 -c 'import compara; compara.entero()' --persona "$nombre"
bash herramientas/prepara.sh "$nombre"
bash herramientas/taller.sh "$nombre" piel
bash herramientas/taller.sh "$nombre" pelo
bash herramientas/final.sh "$nombre"
bash herramientas/revisa.sh "$nombre"
nice -n 10 python3 herramientas/cotas.py --persona "$nombre"
```

Tras completar el estudio de ambos, ejecutar `bash herramientas/grupo.sh Vera Bruno` una sola vez. Para el segundo agente se usó `nombre=Bruno`. Su edad de ficha es 46 y el ajuste morfológico aprobado se conserva por separado.

Mirar los pares y superposiciones de `datos/` en cada parada. Las pruebas sustituyen los renders sueltos. Solo la pasada final guarda `datos/estudio.blend` y los pares grandes de `laminas/`. Tras cambiar la anatomía hay que repetir la preparación de mapas. Para ajustar solo el peinado basta con la pasada final si ya están los mapas.

`cotas.py` analiza los píxeles de los pares definitivos. Guarda las mezclas al 50 % en `laminas/encima-03.png` y `laminas/encima-05.png`. Alinea el frontal por las dos pupilas con escala uniforme. En el perfil traslada la punta de la nariz sin cambiar el tamaño. En `datos/cotas.png` el ámbar sigue la piel visible de la foto y el turquesa la del modelo. Revisar los bordes antes de interpretar `datos/cotas.txt`. A la altura de los pómulos la silueta incluye orejas y en las sienes llega al pelo. La barba, las sombras y el flequillo afectan al resultado.

La escena de estudio usa tirantes y pantalón corto opacos. El detalle del brazo se fotografía aparte con los dedos relajados. Las láminas de pelo separan las tres vistas de 05. El grupo de caras se guarda en `Personajes/comparacion-gris.png`, con la muestra de la policía a la derecha.

## Uniforme de servicio y modelos de juego

Usar la misma ficha y los mapas del estudio. Si cambia la anatomía, ejecutar antes `bash herramientas/prepara.sh "$nombre"`. Cada persona tiene su patrón, sus texturas y sus archivos intermedios. Desde la raíz y con las variables del apartado anterior, completar una persona antes de empezar otra.

```bash
bash herramientas/sim.sh "$nombre"
bash herramientas/corre.sh monta "$nombre"
bash herramientas/corre.sh texturas "$nombre"
bash herramientas/corre.sh prepara "$nombre"
bash herramientas/corre.sh LOD0 "$nombre"
bash herramientas/cierre.sh "$nombre"
bash herramientas/prueba_cierre.sh "$nombre"
# Revisar expresiones.jpg, desenfunde.jpg, los tres renders blender-* y datos/trayectoria.txt.
for etapa in LOD1 LOD2 cine cuerpo
do
    bash herramientas/corre.sh "$etapa" "$nombre"
done
nice -n 10 python3 herramientas/comprueba.py Personajes/"$nombre"/modelo/*.glb
nice -n 10 python3 herramientas/valida.py --persona "$nombre"
bash herramientas/muestra.sh "$nombre" prueba frente lado espalda torso cara
bash herramientas/muestra.sh "$nombre" todo
bash herramientas/muestra.sh "$nombre" cuerpo cara pelo
nice -n 10 python3 herramientas/pares_servicio.py --persona "$nombre"
bash herramientas/movimientos.sh "$nombre"
bash herramientas/revision.sh "$nombre"
nice -n 10 python3 herramientas/pares_visor.py --persona "$nombre"
```

- `sim.sh` compila el simulador localmente. Admite una segunda palabra, `polo` o `pantalon`, para repetir solo una prenda. El informe de tela.cpp es anterior al ajuste contra el maniquí de `viste.py`.
- `monta` guarda la geometría y resuelve el agarre. `texturas` prepara el atlas de servicio y los mapas de cada nivel. `prepara` calcula expresiones y correcciones. Volver a montar y preparar si cambian las piezas.
- `exporta.py` conserva la geometría del pelo bajo la gorra. Se puede ocultar la pieza gorra por `extras.nombre`. La versión deportiva lleva el pelo libre, sin el ajuste a la copa. El nodo radio incluye antena y mandos, con el origen en el centro de su caja. Los objetos cuelgan de la pelvis. En la versión deportiva solo quedan sus anclas vacías.
- `base_juego.py` lleva los vértices a la postura común con las rotaciones de `Visor/reposo-hm08.json`. La postura vestida se recupera con la acción `reposo`. El canal 17 es la corrección `corr_espalda`. Para reproducir la acción `reposo_vivo` tal cual en el visor, desactivar «Con vida» y evitar sumar dos veces los parpadeos.
- `muestra.sh` usa Blender con la RTX. Admite un nivel y vistas concretas, por ejemplo `prueba LOD2 frente espalda cara`. La toma calle usa un decorado local y una postura de paso. `movimientos.sh` usa el visor real con las correcciones de Biblioteca y guarda dos láminas de doce vistas por persona. Cada par recoge un instante desde dos ángulos. La tercera lámina, `axilas.jpg`, aísla el giro a 90° y 150° con las clavículas en reposo. `detalle.jpg` sigue el directo y el desenfunde a 60 Hz en seis instantes de cada acción.

- `revision.sh` toma doce vistas de LOD0 con luz de Estudio mediante `Visor/pruebas/captura.mjs`. La última usa la animación `reir` del GLB. Revisar la dentadura ampliada incluso si pasa `comprueba.py`. El grupo dientes incluye encía, esmalte dental y lengua.
- `pares_visor.py` coloca las fotos locales a la izquierda. Para reproducir la medición de hombros del segundo agente se usa `hombros.py --persona Bruno` con los recortes de su 01 y ambas capturas de Estudio.

## Pelo, cejas y arrugas en Estudio

- Comparar el GLB en el visor con luz de Estudio junto a la 03. Si el castaño vira a rojo, revisar juntos el atlas, el color por vértice y el factor lineal del material. Ajustar también las hebras de brillo y comprobar la sien de perfil.
- Mirar las cejas ampliadas y a distancia de conversación. Conservar los pelos separados y la cola fina. Ajustar primero el color y después el ancho de cada hebra. Una sombra continua debajo puede convertirlas en bloques.
- Revisar la edad aparente en reposo y en la risa. Atenuar por zonas el contraste de la foto proyectada y el relieve del mapa de normales en la frente, la ojera y el surco nasolabial. Graduar aparte el surco que añade la expresión y conservar el poro.

## Qué hubo que repetir con la primera pareja

1. **Referencias.** Generar primero 03, después 01 con el retrato y luego las demás con ambas fotos. El perfil y el frontal se ajustan antes del uniforme. Medir el contorno en imagen evitó repetir el error de fiarse de marcas de la malla.
2. **Simulación.** Se repitió el polo al detectar soporte de busto en el patrón masculino. Comprobar la rama de la ficha y los bajos antes de montar. Revisar la axila con los brazos a 90° y 150°. La sisa auxiliar dejaba un hilo suspendido y hubo que quitarlo. Aligerar la manga conservando la altura de las clavículas.
3. **Prueba corta.** Validar primero un LOD0. Si solo cambian la gorra, los pesos de la manga, el acabado dental o el desenfunde, reutilizar `datos/preparado.pkl` y empezar en `corre.sh LOD0`. Si cambia la generación de los dientes desde HM08, repetir también `prepara`. Si cambia la anatomía, empezar por el estudio. Las texturas de piel se regeneran desde los originales para no desaturar dos veces.
4. **Risa.** El esmalte sin entrada propia heredaba plástico negro. Aclararlo sin sombra producía una fila blanca. Revisar el marfil contra la esclerótica, las encías, la oscuridad del paladar y la fila inferior. `cierre.sh` usa las pistas del GLB con la vida adicional desactivada. Captura frente y tres cuartos de sonreír y reír a 0,5, 1,5 y 2,5 s. `revision.sh` permite contrastar después con la vida del visor.
5. **Desenfunde.** En el selector del modelo elegir «sacar la pistola». La lista de Biblioteca carga otra pista con un objeto aparte. Solo el modelo vestido lleva la pista propia. El primer intento invertía el arma al cambiar de ejes. Otro parecía correcto de frente pero doblaba la muñeca y metía los dedos en el polo. Validar la transformación inicial y final contra el nodo de funda y revisar desde ambos lados. El control de Blender comprueba el cruce entre la malla de mano y antebrazo derechos y las superficies de piqué y canesú. La vuelta reproduce el recorrido inverso.
6. **Cierre.** Repetir los demás niveles después del visto bueno visual de la prueba. Guardar la salida de comprueba.py y valida.py en datos/comprobacion.txt. Las láminas de movimientos de Biblioteca siguen siendo una prueba aparte. No sobrescribir las de otra persona.

## Visor

Para ver los personajes: doble clic en `Visor/abre.sh` o, en una terminal:

```bash
bash Visor/abre.sh
```

- Los personajes aparecen solos, sin tocar nada: vale cualquier `<Oficio>_<Nombre>_LOD0.glb` (o LOD1, LOD2, cine y cuerpo) en `Personajes/<Nombre>/modelo/`. Mientras no hay modelo, enseña las fotos.
- Tiene vistas de cerca, foto al lado, gris y malla, tres luces, movimientos, expresiones y «Con vida» (parpadeo, mirada, respiración). Los modelos de servicio ya traen su propio reposo animado.
- `servidor.py` solo escucha en este equipo. La cara de la tarjeta sale de la foto 03 o de `Visor/caras/<Nombre>.jpg`.

## Carpetas

- `herramientas/`: guiones comunes. Los datos de base (`datos/`) sirven de partida: cada personaje genera los suyos.
- `Personajes/<Nombre>/`: `fotos/`, `ficha.md`, `ficha.py`, `datos/`, `laminas/` y `modelo/`.

### Gestos en el visor
- La biblioteca de gestos se lee de `../Biblioteca`, que no va incluida: sin ella el visor muestra las animaciones propias de cada modelo. `Visor/adapta.js` lleva los gestos a cada cuerpo; los arreglos están en `Visor/retoques.js` y valen para todos.
- Hombros: la base es 1 en las mujeres y 0,5 en los hombres. El modelo dice en `extras.percha` la altura que ya trae y el visor no la repite.
- `Visor/pruebas/revisa.mjs` mide los fallos de todos los gestos; `Visor/pruebas/captura.mjs` hace láminas con la RTX (con `herramientas/gpu.sh`).
- `Visor/abre.sh` abre el visor con la RTX en un Firefox aparte; `abre.sh normal`, en el navegador de siempre.

### Perfil del torso masculino
Antes de exportar la serie, pon el LOD0 vestido de perfil y de frente junto a la 01. El pectoral debe apoyar el polo arriba, cerca de la axila. Comprueba en tres cuartos que cae casi recto hasta el cinto, sin dos bultos ni pinza debajo. En polos, `comprueba.py` corta el tejido en reposo a cinco alturas y avisa si el delantero se abomba o se recoge demasiado. Revisa la imagen aunque pase el control.

### Hombros y espalda
Cuanto más grande sea el hombre, más deben llenar el dorsal y el trapecio la unión del brazo con el tronco. No separes los hombros sin darles ese apoyo. Compara la espalda vestida con la 01. En reposo, `comprueba.py` avisa si la distancia entre articulaciones respecto a la altura sale del 19–21,5 % en hombres o del 18–20,5 % en mujeres.

### Telas estampadas
Mide el motivo en la foto junto a una pieza de tamaño conocido y comprueba su tono en Estudio. Corta cada paño con desplazamiento y giro propios, sin reflejos, a escala constante y con los cambios de proyección en las costuras. Revisa casco, espalda y entrepierna también de lejos.

### Botas y bajos
Ajusta el borde completo del pantalón a la caña, recoge la tela sobrante sobre el collarín y comprueba el contacto de frente y de perfil al flexionar. Modela puntera, refuerzos, ojales y cordones con volumen y contrasta el acabado mate con la foto.

## Licencias

- Lo propio: Cdevida, CC BY 4.0.
- Cuerpo base HM08, piel de partida, ojos, pestañas, dientes y lengua: MakeHuman, CC0.
- `Visor/three`: three.js, MIT (ver su `LICENSE`).
