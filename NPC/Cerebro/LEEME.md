# Cerebro de la calle

- `cerebro.mjs` exporta `crearMundo({calle, personas, semilla})`. Módulo ES puro.
- Las decisiones se reparten a 10 Hz por persona. Llama a `mundo.paso(dt)` con segundos.
- El motor lee `orden`, actualiza `cuerpo` y devuelve el identificador de gesto terminado.
- `explica` sirve para pantalla. `sabe` conserva hechos recientes con su origen y certeza.
- `visitante`, `suceso` y `hablar` siguen el contrato del encargo. Usa `'visitante'` como autor del jugador.
- Hay 176 entradas de diálogo, incluidos doce relatos de cuatro entregas para el reparto inicial.
- `calle-prueba.json` es un escenario fijo. Las pruebas añaden `../Entorno/Calle.json` si existe.

## Repetir las pruebas

Desde esta carpeta, con Node 24.11 y sin instalar dependencias ni compilar nada.

```sh
export PATH=$HOME/.local/bin:$PATH TMPDIR=$PWD/Temporal
mkdir -p "$TMPDIR"
nice -n 10 node pruebas.mjs
```

## Comprobado con el cuerpo simulado

Cinco semillas por calle, 30 minutos por semilla, a 60 pasos por segundo.
Las diez simulaciones tardaron 4,70 s en conjunto. La mayor media de la cabeza fue
0,0016 ms por paso. Cada persona inició entre 14 y 17 actividades distintas.
Se comprueban límites, colisiones con el entorno, reservas, atascos, repetición
y arranque simultáneo de gestos, marcha en paralelo y determinismo.
Hay escenas dirigidas de percepción, miedo, aviso telefónico, turnos y distancias,
persecución, rendición y búsqueda tras un muro con cierre a los 40 s sin pistas.

## Límites

El oído usa 14 m por unidad de fuerza. La visión ignora obstáculos de menos de 1,55 m.
La evitación es local. La pareja puede separarse al rodear obstáculos y los tríos son poco frecuentes.
El cuerpo falso se queda delante del banco. El real resuelve el contacto con el asiento.
Quedan por validar con el motor la colocación de pies, las articulaciones, las transiciones y los FPS.
