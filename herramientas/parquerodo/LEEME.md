# Parque Rodó y punta del faro

Se arma sin los servidores de la Intendencia, igual que Tres Cruces. Datos en la carpeta `DATOS_ROD`. Orden:

| Paso | Qué hace |
|---|---|
| `est.py`, `zona.py`, `med.py` | Estudio previo del barrio: lee OpenStreetMap y mide la zona |
| `limite.py` | Límite para manejar y borde de fondo (`zona.json`, EPSG:32721) |
| `capas_osm.py`, `prep.py`, `grilla.py`, `deriva.py` | Calles, parcelas, mosaico de 25 cm, plantas de edificios y árboles |
| `capas.py`, `base.py` | Capas con los nombres que usa el generador; suma playa, roca, lagos, golf y paseos |
| `suelo.py`, `alturas.py` | Terreno, mar, lagos, mallas por clase y cuerpos de cada edificio |
| `traza.py`, `planta.json` | Carrera: puntos de paso y perfil por encima de lo que haya |
| `hitos_rod.py`, `fuera.py` | Castillito, Parque Hotel, museo, faro, Teatro de Verano, Franzini, puente Sarmiento, costa y pista de skate |
| `juegos.py` | Juegos mecánicos, con piezas que giran (zonas 18 y 19 del mapa) |
| `gen_rod.py`, `futuro_rod.py`, `vida_rod.py` | Edificios, árboles, capa 2127, tránsito y peatones |
| `pack_rod.py` | Escribe `mapa/rod*.json`, `calle/rod.json` y `js/rod.js` |

Hojas de la IDE en `fuentes_ide.txt`. Usa las piezas comunes de `herramientas/barrio/` (variable `NUCLEO`).

Límites: la rueda gigante no figura en la ortofoto (2017-2018) y va en el estacionamiento junto a los juegos; los juegos tienen forma propia; la pista de skate estaba en obra en el vuelo, sus rampas son supuestas; las especies de árboles son supuestas; 164 volúmenes del fondo son estimados.
