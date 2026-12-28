# Peinados del reparto

Adaptación local de otro proyecto propio. El cálculo usa Blender por su
BVH y sus árboles de vecinos. No hacen falta archivos de aquel proyecto.
Desde Taller, tras generar los GLB sin empaquetar en Salida, ejecutar uno o varios.

```bash
bash peinar.sh Salida/Ciudadana_Carmen
bash peinar.sh Salida/Policia_Lucia
bash peinar.sh Salida/Policia_Mateo
bash peinar.sh Salida/Policia_Ramon
bash ejecutar.sh python3 fabrica/empaqueta.py Salida ../Personajes
bash ejecutar.sh python3 comprobar_personas.py
```

Cada ejecución escribe en Salida por personaje los tubos y el casquete de los
tres niveles y las raíces para pintar el vello. La fábrica aporta las pestañas.
Los cuatro se pueden rehacer juntos con `bash producir.sh --desde-mallas`.

## Recetas

- Carmen lleva la media melena de melenas.py, semilla 5, raya desplazada
  23 mm y ondas. En caida.py, media añade una cortina a cada lado desde la
  raya. El penúltimo anillo redondea la punta y la guía se recoge hacia dentro.
  El límite trasero rodea el cuello levantado de la camisa.
- Lucía usa recogido con mono, semilla 8. El nudo está en (0, 176, −32) mm
  en la cabeza normalizada. Las guías de raya pasan por encima de la oreja
  y hay tres mechones libres. Las vueltas del moño comparten el hueso de la cabeza.
- Mateo parte de degradado, semilla 7. Bajo la gorra se descartan las guías
  superiores. Se conservan las que recorren patilla y nuca. La copa se ajusta
  en la fábrica y en conserva.py. cabello.py coloca el casquete bajo la copa.
- Ramón usa atras, semilla 7. Se reservan raíces en la primera fila y en la
  nuca. El volumen del barrido disminuye al acercarse a las sienes.
  Las canas dependen de la altura y de la distancia al centro. La barba consta
  de vello proyectado en la textura de la piel para que siga a los labios.

## Construcción

construye.py sitúa los ojos en el origen y convierte a X lateral, −Y frontal
y Z vertical. Escala cada eje según la cabeza. peinados.py calcula la máscara
en milímetros. pelo.py siembra raíces por superficie y consulta las colisiones.
melenas.py y caida.py ordenan las guías, las ondulan y dan ancho y grosor.
La malla de cada mechón tiene seis u ocho caras por sección, extremos cerrados,
dorso plano y color por vértice. La textura de vetas se genera en cabello.py.
Pelo es opaco. Nacimiento usa alfa gradual sobre una copia de la piel separada
0,65 mm, oscurecida al 60 %. El pelo bajo reparte peso entre Head, Neck y Spine2.
Las capas lejanas reducen guías o secciones y más ancho por mechón.

El ajuste de colisiones se hace en reposo. No hay simulación de hebras durante
las animaciones. Al girar mucho la cabeza puede haber roces con el cuello.
