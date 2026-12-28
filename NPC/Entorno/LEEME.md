# Plaza del Azahar

Calle.glb contiene una escena en metros con Y arriba, 36 mallas por material y texturas integradas.
Ocupa 15 557 220 bytes y tiene 127 698 triángulos. El visor aporta la luz.
Calle.json describe 46 obstáculos, 150 puntos, una patrulla circular, una entrada y 26 sitios.
La calzada discurre por delante de la plaza. El grafo la cruza por el paso de peatones.
Las sillas, mesas y jardineras tienen colisión. Los sitios de terraza son de pie, de tipo apoyo.

## Reproducción

Ejecuta `bash rehacer.sh` aquí. Usa Sculta, Blender 5.3.1 y el Python local de
el sistema con NumPy, SciPy y Pillow. La rotulación usa DejaVu Serif.
texturas.py genera los mapas en Temporal. plaza.py monta las piezas, calcula UV,
exporta ambos archivos y vuelve a importar el GLB para las tres vistas en Cycles CPU.
Las cámaras y el sol de tarde se crean después de exportar.
En modo por lotes, el script termina el proceso tras guardar las vistas para evitar
un bloqueo de PulseAudio al salir de Blender. El comprobador se ejecuta después.
Vista-1.png está tomada desde el frente a 1,66 m. Vista-2.png muestra el conjunto
y Vista-3.png se acerca al quiosco. Las tres son de 1280 × 720 con cuatro muestras.

## Comprobaciones y límites

`python3 comprobar.py` solo necesita la biblioteca estándar. Comprueba los límites, las cotas del pavimento,
la conectividad, los 350 tramos simétricos con 45 cm de margen, la patrulla y los accesos.
Las nueve caderas se separan 63 cm entre sí en cada banco. El programa comprueba su
altura de 46 cm contra los triángulos superiores de los listones del archivo exportado.
Las colisiones se validan sobre cajas y círculos del JSON. Incluyen el alcorque completo.
Los escaparates simulan el interior, las copas usan planos recortados y las portadas
se repiten. No se han probado los personajes ni la tasa de fotogramas del visor.
