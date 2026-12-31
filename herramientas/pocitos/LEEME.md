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

## Notas de rendimiento y paredes
- `tramos()` (en `herramientas/barrio/nucleo.py`) parte cada pared según la altura del vecino a lo largo de ella. Mirar sólo el punto medio dejaba sin pared el frente de las medianeras cuando el vecino estaba retirado.
- La malla `debajo` va por debajo del mínimo del terreno: con la grilla gruesa asomaba en la calzada.
- El detalle fino se ve a 150 unidades en Pocitos (210 en los demás). `detalle.k` (js/ciudad.js) lo achica solo si el equipo no llega.
- Los búferes de la ciudad se sueltan al subirlos a la placa; si se pierde el contexto WebGL, `js/main.js` rearma el mundo y vuelve al mismo lugar.

## Extensión al Buceo
- `PER` llega ahora a Montevideo Shopping, World Trade Center, Rambla Armenia y Puertito del Buceo.
- `hitos_este.py`: Shopping, torres del WTC, Panamericano, Torres Náuticas, Torres del Puerto, Caelus, Forum y Yacht Club, con plantas y alturas medidas y rasgos vistos en fotos de Wikimedia Commons (no se usa ninguna imagen).
- `barcos.py` detecta barcos y muelles en la ortofoto y escribe `puerto.json`.
- `pack_poc.py` separa el detalle fino en `mapa/poc_<x>_<z>.json` (zonas de 520 m). El juego baja `mapa/poc.json` para empezar y cada zona al acercarse; lo que queda lejos se suelta de la placa.

## Capa 2127
- `futuro_poc.py`: murales de luz en medianeras, cornisas y aristas, módulos, cúpulas, mástiles, molinos y plataformas en azoteas comunes, línea de luz de la rambla, anillos en palmeras, tótems, tres puentes en el World Trade Center y tres plataformas flotantes en el Puertito. Respeta la pista y no toca los demás emblemáticos.
- Usa el atlas `mapa/centro_futuro.webp`. Se guarda en las zonas 8 y 9, por celdas de 400 m.
- Pocitos es al atardecer (`js/circuits.js`); `LIBRE_POC_DIA` es el mismo paseo de día, con el botón "Hora".
- `torres_poc.py` ubica nueve torres residenciales de 142 a 186 m: libera los lotes de casas y edificios comunes que ocupan (74 siluetas). `torres_viste.py` las viste y enciende. Para sumar o quitar una, editar `SITIOS`.
