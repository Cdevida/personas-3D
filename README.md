# Personas 3D

Cuatro personas inventadas, tres policías y una ciudadana, con cara, pelo, ropa, 53 movimientos cotidianos, 55 de acción, manos que cogen objetos, comportamiento propio y una plaza donde verlas en el navegador.

- **[Cómo se hacen las personas](Como-se-hacen-las-personas.md)**: la receta completa, con todo el código dentro.
- **[NPC](NPC)**: ese mismo código, ya en carpetas.
- **Descargas**: en la versión publicada de este repositorio (v1.0) están `piezas.zip` (modelos, plaza y movimientos) y los tres vídeos.

## Treinta personas nuevas
En la [versión 2.0](https://github.com/Cdevida/personas-3D/releases/tag/v2.0): servicios (Guardia Civil, sanitarios y militares), UIP, GEO, vecinos y ciudadanos. Cada una trae tres niveles de detalle para el juego y otro de cine, con 54 huesos, expresiones y animaciones.

## Biblioteca de movimientos
901 movimientos y gestos, en la [versión 2.1](https://github.com/Cdevida/personas-3D/releases/tag/v2.1): calle, armas, gestos, acción, oficios, generales, cotidianos, especiales, UIP y vehículos. Vienen en GLB, uno por categoría, y comprimidos en variante de hombre y de mujer.

- [Biblioteca-de-movimientos.zip](https://github.com/Cdevida/personas-3D/releases/download/v2.1/Biblioteca-de-movimientos.zip) · 147 MB

## Taller de modelaje
[NPC/Taller-de-modelaje](NPC/Taller-de-modelaje) reúne las herramientas con las que se han hecho y su visor. Las texturas de base están en `Taller-de-modelaje.zip`, en la misma versión.

## Verlo
1. Descomprime `piezas.zip` dentro de `NPC`.
2. Desde `NPC`, instala las bibliotecas que indica la receta.
3. En `NPC/Visor`, ejecuta `node empaqueta.mjs` y abre `Visor.html`.

## Licencias
**[Creative Commons Atribución 4.0 (CC BY 4.0)](LICENSE)** para todo lo propio: personas, ropa, movimientos, imágenes, guías y código. Cualquiera puede usarlo, modificarlo y venderlo, también en juegos comerciales, si cita al autor. Por ejemplo:

> Personas 3D, por Cdevida (https://github.com/Cdevida/personas-3D), CC BY 4.0

Lo que viene de otros autores conserva su licencia. Todo permite el uso comercial y está en [CREDITOS](NPC/CREDITOS.md): al usar las personas o los movimientos, conserva también esos créditos.

Los escudos, emblemas, nombres y marcas pertenecen a sus dueños y la licencia no los cubre. Las personas son inventadas y el proyecto no tiene relación con los cuerpos y organismos representados.

`NPC/Taller/fabrica` y `NPC/generador.patch` derivan de obras GPL-2.0 y mantienen esa licencia ([texto](LICENSE-GPL-2.0.txt)). Las capturas de movimiento son de Microsoft Rocketbox (MIT) y de Carnegie Mellon (uso libre). El detalle está en [CREDITOS](NPC/CREDITOS.md).
