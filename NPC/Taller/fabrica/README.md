# Fábrica de personas · NPC

Herramienta GPL-2.0 que combina npc-generator, las animaciones locales y
los peinados de otro proyecto propio. Todos los comandos siguientes parten de Taller.

```bash
bash producir.sh
bash retratar.sh
```

El primer guion compila sin red, fabrica las cuatro personas con todos los
movimientos, peina, empaqueta en ../Personajes y comprueba los 12 GLB.
El segundo renderiza en Cycles por CPU y monta las láminas de Retratos.
Para reutilizar las caras de Salida, ejecutar `bash producir.sh --desde-mallas`.
Para comprobar por separado, `python3 comprobar_personas.py` carga Taller/py por sí solo.

## Pasos independientes

```bash
. fabrica/entorno.sh
bash ejecutar.sh cargo build --manifest-path fabrica/Cargo.toml --release --offline
bash ejecutar.sh "$CARGO_TARGET_DIR/release/npcs" Salida
bash peinar.sh Salida/Policia_* Salida/Ciudadana_Carmen
bash ejecutar.sh python3 fabrica/empaqueta.py Salida ../Personajes
```

entorno.sh apunta a clang, py y target locales, y a Vulkan por procesador.
Se necesitan Bash, Python 3.12, Blender, Rust con su caché de Cargo y Mesa.
ejecutar.sh limita el trabajo a cinco CPU con prioridad reducida.
No usar RAPIDO ni PEINADOS para entregar. El peinado definitivo se hace
después de exportar las mallas. Ver ../pelo/LEEME.md.

## Qué se conserva

Anteriores es la copia de referencia y una entrada imprescindible. No sobrescribir.
El ajuste de escala de npc-generator cambia ligeramente al retocar la cabeza.
conserva.py recupera la geometría vestida, texturas, huesos, poses inversas,
pistas y extras originales. Se separan del atlas las piezas rígidas de la cara.
Se iguala el color de la piel de los brazos y manos de los agentes al de la cara.
La máscara excluye la ropa y el comprobador compara los píxeles de las prendas.
reduce.rs protege los labios y párpados en LOD1 y LOD2 al simplificar la piel.
Para revisar ambos niveles, ejecutar `bash verificar_vistas.sh`. Ver Distancia.jpg.
Los gestos se calculan con todos sus músculos a la vez. La mirada gira el globo.
Las pestañas siguen cada párpado. El iris incluye un pequeño reflejo horneado.
vello.py traza las cejas, los pliegues de Ramón y el color del labio en el atlas.
cabello.py fija el reposo del párpado junto con la pestaña. conserva.py alarga
la visera, adapta el cráneo bajo la copa y prolonga el cuello de Carmen bajo la camisa.
La prueba en Diagnostico aísla los reflejos de los labios y las comisuras
variando el color dental, la rugosidad de la piel y su mapa de normales.

Ronda-*.md recoge la revisión visual. Final, Calle y Original contienen los fotogramas
usados por laminas.py. Los retratos muestran la pose de enlace y gestos puros.
Calle.jpg añade luz lateral cálida de Cycles a las vistas frontal y de tres cuartos.
Si el visor ya estaba empaquetado, su responsable debe regenerar Datos con
los nuevos GLB. Este taller solo escribe en Taller y Personajes.
