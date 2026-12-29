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
