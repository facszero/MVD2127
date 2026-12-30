# Generador de Pocitos

A diferencia de Ciudad Vieja, no parte de una maqueta: arma todo con datos abiertos. Dependencias: `numpy scipy shapely pyproj rasterio networkx`. Datos de entrada en la carpeta `DATOS_POC`.

| Paso | Qué hace |
|---|---|
| `base.py` | Origen local (este 577500, norte 6135720), capas de la Intendencia, perímetro y lectura de alturas |
| `alturas.py` | Separa cada silueta en cuerpo y retiros con el modelo de superficie 2024 |
| `suelo.py` | Terreno, calzada, veredas, cordones, playa, rocas, plazas, cebras y palmeras |
| `traza.py` | Pista: planta, centrado entre fachadas y perfil que pasa por arriba de los edificios |
| `gen_poc.py` | Fachadas, techos, árboles, torres 2127. Usa `../barrio/nucleo.py`; ejecuta `hitos_poc.py` (emblemáticos) y `vida_poc.py` (tránsito, peatones, nombres) |
| `pack_poc.py` | Escribe `mapa/poc.json`, `mapa/poc2.json`, `calle/poc.json` y `js/poc.js` |
| `../barrio/despeje.py poc 12.3` | Comprueba que nada invada la pista |

Datos: siluetas, aceras, manzanas, vías, espacios públicos, arbolado, rocas y acera de la rambla (WFS de la Intendencia); modelo de superficie 2024, hojas J-29-C-4-O-2 a O-8; terreno de 1 m y ortoimagen de la IDE; direcciones y senderos de OpenStreetMap.

Al sur de Trouville no hay hoja de alturas: 128 edificios de fondo llevan una altura supuesta.
