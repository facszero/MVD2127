# Circuito Centro real

Convierte la maqueta "MODELO CENTRO" de Fernando Cañete (ZIP) en los archivos del juego. Dependencias: `numpy scipy opencv-python-headless playwright`, y `serve.py` corriendo. Las rutas fijas (`/home/claude/...`) hay que adaptarlas; la carpeta del ZIP se indica con la variable `MODELO_CENTRO`.

| Paso | Qué hace |
|---|---|
| `mapa.py` | Mapa de alturas de los edificios (`H.npy`) |
| `ruta.py` | Mapa del suelo real (`G.npy`) |
| `ruta3.py` | Trazado: toma `puntos3.json` (metros reales; `c` calle, `a` azotea, `p` plaza), centra la pista en la calle y calcula la altura contra los techos |
| `futuro.py` | Genera la capa 2127 con el código del visor (`i.html`, `futuro.js`, `arte.js`, `infra.js`; `d.json` sale de `dsF.json`) |
| `gen.py` | `js/centro.js` (trazado, suelo, maqueta del menú) y `mapa/centro2.json` (carteles, cornisas, hologramas) |
| `pack.py` | `mapa/centro.json`: 646 mil triángulos en 3 MB. Saca árboles y objetos que invaden la pista |

Para una versión nueva de la maqueta: borrar `H.npy`, `H2.npy` y `G.npy`, y correr los pasos en orden. Si cambian las texturas, copiarlas a `mapa/centro_color|normal|mr|luz.webp`.

En `futuro.js` hay tres cambios respecto del visor: los carteles en bandera suben y se arriman a la fachada, no se agregan frentes a partir del metro 872 (ahí la pista baja de las azoteas) y se limitan los colores a 255.

`../fis.mjs` corre carreras sin gráficos y cuenta golpes contra el riel por tramo. `../vis.sh` captura el circuito en puntos de la vuelta.

## Vida en la calle

`js/calle/` contiene los módulos del visor casi sin cambios (metros reales); `calle.js` los monta en un grupo a escala 1,3 con una cámara equivalente. Cambios: el tránsito frena detrás del jugador (`transito.js`), los peatones lo rodean (`ciudad.js`), las nubes se orientan sin `lookAt` (`atmosfera.js`) y las imágenes de los GLB se leen con `<img>` (`reparto.js`).

- `modelos.mjs entrada salida`: aligera los 18 GLB (33 a 19 MB). Dependencias: `@gltf-transform/core|functions|extensions sharp`.
- `calle/datos.json`: muros, suelo, eje y cajas de la capa 2127 (`bloques.json` sale de `futuro.py`). `calle/terreno.json` es `centro_terreno_calles.glb`.
- Los GLB se guardan en base64 dentro de `.json` (`{"b": ...}`): el artefacto entrega los `.glb` como descarga y no los da en links públicos.
- `pack.py` guarda aparte (zonas 11 a 13) los árboles y toldos que la pista quita, para mostrarlos en manejo libre.
- `../lib.sh` abre el modo libre y captura; `../e2l.py` lo prueba con clics.
