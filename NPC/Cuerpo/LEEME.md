# Movimiento de los cuatro adultos
`Cuerpo.paso(dt, orden, mundo)` recibe el tiempo en segundos.
`asientoDe(orden, calle)` se exporta desde cuerpo y simular. Asigna y devuelve el asiento o `null`.
`mundo.libre(x,z)` veta avances. Para esquivar, `mundo.ojos(id)` debe dar la posición de cada
persona de la tabla o devolver null si falta. En conversación el último paso busca 1,15 m.

## Andar normal
| Persona | Ritmo | Zancada | Rasgo visible |
|---|---:|---:|---|
| Mateo | base | +1,5 % | Suelto y seguro, brazos amplios y barbilla algo alta |
| Lucía | +6 % | −2,5 % | Ligera y ágil, menos vaivén lateral y paso más vivo |
| Ramón | −6 % | +2,5 % | Pesado y tranquilo, carga lateral marcada y brazos contenidos |
| Carmen | −2 % | base | Relajada, balanceo de cadera y cabeza casi neutra |
Cambios relativos a la marcha individual. La semilla y `ajustes.paso` también influyen.
El talón rueda al extender la rodilla con un 0,7 % de margen. En cuatro segundos de marcha
se exige un descenso medio ≤1,5 cm y, corriendo, un p95 vertical del 70 al 110 % de la captura.

## Catálogo
`Movimientos.json` contiene 53 capturas y 3 gestos de policía por cinemática inversa.
`segundos` y `velocidad` distinguen hombre y mujer. Multiplica los m/s por `datos.zancada`.
Usa `gesto:{nombre,id,entero:true}` desde quieto para la toma completa, con un id nuevo.
En la calle usa modo y ruta. Para ambas poses de banco usa modo sentado y asiento.
La voz reparte los acentos a partir del texto y la duración, sin analizar audio.

## Reproducción desde Cuerpo, con Node 24
```sh
export PATH=$HOME/.local/bin:$PATH
export PYTHONPATH=$PWD/../Taller/py
nice -n 10 node calibrar.mjs
nice -n 10 node objetos.mjs todos
nice -n 10 node --v8-pool-size=1 pruebas.mjs
nice -n 10 node --v8-pool-size=1 simular.mjs
nice -n 10 node --v8-pool-size=1 catalogo.mjs
nice -n 10 node --v8-pool-size=1 tiras.mjs | nice -n 10 python3 tiras.py
```
Por defecto lee ../Personajes. PERSONAJES admite una copia con los mismos subdirectorios.
`pruebas.mjs Mateo` filtra por nombre y `--rápido` omite el catálogo. Véase Tiras/Revision.md.
`simular.mjs 2` aísla una semilla. Sin argumentos ejecuta 1, 2 y 3 en procesos sucesivos.

## Objetos
`AGARRES` fija referencias, giros y flexiones iniciales. El calibrador genera `posturas.mjs`
con las tres mallas de cada persona. El empaquetado del visor lo ejecuta también.
`cuerpo.objetos` da posición p y giro q en el espacio del cuerpo. La radio apoya en
los triángulos deformados de la camisa. El mechón se recoge al llamar.
`objetos.mjs todos` mide a 5 Hz el contacto estable y a 60 Hz los saltos, incluida la retirada.
Mide la piel deformada contra cajas redondeadas y cilindros. Para la penetración suma el
relieve máximo de los detalles. Sin `todos` usa el primer nivel. `corto` acorta el muestreo.

Se mantiene el margen de navegación de 32 cm de Cerebro. El visor usa 24 cm ante obstáculos.
