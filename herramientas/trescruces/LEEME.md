# Tres Cruces y Parque Batlle

Se arma sin los servidores de la Intendencia. Datos en la carpeta `DATOS_TCR`. Orden:

| Paso | Qué hace |
|---|---|
| `osm.py`, `limite.py` | Límite para manejar y borde de fondo (`zona.json`, EPSG:32721) |
| `capas_osm.py`, `prep.py`, `grilla.py`, `deriva.py` | Calles, parcelas, mosaico de 20 cm, plantas de edificios y árboles |
| `traza_planta.py` | Planta de la carrera sobre las alturas |
| `capas.py`, `base.py` | Capas con los nombres que usa el generador |
| `suelo.py`, `alturas.py` | Terreno, mallas por clase y cuerpos de cada edificio |
| `traza.py` | Carrera definitiva: esquiva edificios altos y monumentos |
| `arma_gen.py` | Crea `gen_tcr.py`, `futuro_tcr.py` y `vida_tcr.py` a partir de Pocitos |
| `nic_pinta.py` | Pinta los 19 frentes de Nicaragua entre Acevedo Díaz y Duvimioso Terra (carpeta `nic/`) |
| `nicaragua.py` | Volúmenes, balcones, rejas, plátanos y vereda de esa cuadra; lo ejecuta `gen_tcr.py` |
| `ace_pinta.py`, `acevedo.py` | Lo mismo para Acevedo Díaz entre Nicaragua y Miguelete: iglesia, muros pintados, ocho frentes y pasaje |
| `goe_pinta.py`, `goes.py` | Lo mismo para Acevedo Díaz entre Miguelete y Goes: hotel de la esquina y los frentes de las dos veredas |
| `gen_tcr.py`, `hitos_tcr.py` | Edificios, emblemáticos, parque, tránsito y peatones |
| `pack_tcr.py` | Escribe `mapa/tcr*.json`, `calle/tcr.json` y `js/tcr.js` |

Usa `herramientas/barrio/nucleo.py`, `hitos.py`, `casas.py` y `letras.py` (variable `NUCLEO`).

Límites: los túneles de 8 de Octubre y de Avenida Italia están cerrados a nivel de calle; pueden faltar edificios posteriores al vuelo de la IDE; las especies de los árboles son supuestas; 383 volúmenes del fondo, fuera de la hoja de alturas, son estimados.

Cuadra de Nicaragua: ancho, planta y altura salen del modelo de superficie de la IDE. Vanos, materiales y colores siguen dos láminas de Fernando Cañete hechas con IA (variable `LAMINAS`, archivos `N.png` y `S.png`, no incluidos); no se copian píxeles de ellas. Para corregir una casa: editar su función en `nic_pinta.py`, y correr `nic_pinta.py`, `gen_tcr.py` y `pack_tcr.py`.

Cuadra de Acevedo Díaz: láminas `W.png` (iglesia) y `E.png`. Los murales son composiciones propias. El límite se corrió a la vereda oeste (`base.py`) y la barrera no se dibuja frente a esa cuadra (`calado` en `calle/tcr.json`). `mapa/tcr_nicn.webp` lleva apilados los relieves de los dos atlas, a media resolución.

Cuadra entre Miguelete y Goes: láminas `F.png` (este, hotel) y `G.png` (oeste). El relieve va en el tercer tramo de `mapa/tcr_nicn.webp`. Los carteles ilegibles se omiten y no hay logotipos.
