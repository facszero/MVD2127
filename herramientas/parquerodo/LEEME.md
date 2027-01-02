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

Límites: los juegos tienen forma propia; la pista de skate estaba en obra en el vuelo, sus rampas son supuestas; las especies de árboles son supuestas; 164 volúmenes del fondo son estimados.

## Parque Sudestada (anexo 2127)

Parque flotante inventado, frente a la playa Ramírez: óvalo de 260 x 170 m con el centro a unos 290 m de la arena, unido por un muelle de 240 m. Diseño propio en `sudestada.py`, inspirado en láminas de Fernando. Coordenadas (u, v, h) sobre la cubierta con `sP` y `S3` (`base.py`).

- La Rueda del Tiempo (cuadrantes con la hora del equipo), Aeróstatos, Los Pistones, Corriente Sur, El Pampero y el tranvía del muelle.
- La carrera entra por el muelle, cruza el parque y sale por dentro del rulo de El Pampero. La traza está en `planta.json` y `traza.py`.
- Las piezas móviles van en `vivos` de `mapa/rod2.json`: `t` sigue un recorrido de `vias`, `s` sube y baja, `h` son agujas de reloj.
- `bash todo.sh x 3` rehace edificios y anexo; con `s` rehace también el suelo.
- Medido en calidad de celular: 833 mil triángulos como máximo.

## Zona de juegos (2026)

`juegos26.py` rehace los juegos como están desde 2026. Cuáles hay, colores y orden salen de un recorrido en video indicado por Fernando (https://youtu.be/P1Ry9Wl7jvc, usado sólo como referencia visual); los lugares, de OpenStreetMap y la ortofoto.

- Nuevos: montaña rusa, torre de caída, UFO, Saltamontes y Spin. Rehechos: La Casa del Terror, Gusano Loco (mudado al lado de la torre), Mambo y Rock and Samba. Retirados: pista Indianápolis, Mini Scooter, calesitas y helicópteros.
- Montaña rusa: predio de 42 x 25 m. La altura publicada no coincide (9 m según la diaria, 14 m según otra nota): se usaron unos 11 m. El orden de la trepada, el rulo y el tirabuzón es una interpretación.
- Supuesto: que el juego de dos torres amarillas es el Spin, y los lugares exactos de la montaña rusa, el UFO, la torre y el Gusano Loco, que no están en la ortofoto.
