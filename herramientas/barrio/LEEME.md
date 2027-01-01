# Generador de barrios (Ciudad Vieja)

Viste los volúmenes medidos de un barrio con fachadas, medianeras, azoteas, faroles, carteles, árboles, tránsito y peatones, y lo une con el Centro. Dependencias: `numpy scipy shapely pyproj networkx`. Carpetas de entrada: variables `MODELO_CV` y `MODELO_CENTRO`.

| Paso | Qué hace |
|---|---|
| `gen.py` | Genera la geometría en metros reales (unos 10 s). 14 tipos de fachada elegidos por altura, zona y azar con semilla fija por edificio. Dos niveles de detalle. Rasgos propios para los emblemáticos |
| `pack.py` | Escribe `mapa/cv.json`, `mapa/cv2.json`, `calle/cv.json` y `js/cv.js`. Recorta el suelo del Centro en la costura y lista los triángulos del Centro que se ocultan |
| `despeje.py` | Comprueba que ningún triángulo del barrio invada la pista |

- Entrada: muros por cuerpos, grilla de suelo, ejes, terreno y perfil del circuito del paquete MODELO_CIUDAD_VIEJA (etapa 3). La Catedral, el Cabildo, el Club Uruguay y los objetos de la Plaza Matriz salen de ahí, pasados al atlas del Centro.
- El barrio no agrega texturas: usa `mapa/centro_*.webp`.
- El tipo de fachada no reproduce cada casa real. `FORZAR` fija el de los edificios con nombre.
- `azar.js` y `dr2.js` son las pruebas de manejo; se corren con `../lib.sh`.

En el juego: `js/calle/barrio.js` mueve tránsito y peatones, `js/calle/calle.js` junta los dos suelos y el perímetro, `js/ciudad.js` carga la lista `mapas` de cada circuito.

`hitos.py` tiene los edificios emblemáticos hechos a mano: una función por edificio, registrada con su `gid`. `gen.py` la ejecuta en lugar de la fachada genérica. La torre del Correo está corrida 3,6 m hacia adentro porque la pista pasa a su altura.

`norte.py` une Cerrito y Piedras con el Centro: define el área por Paysandú, Cerro Largo, Florida y Andes, su grilla de suelo (sale del paquete del Centro) y los edificios de esa zona, que `gen.py` vuelve a vestir y `pack.py` oculta en el Centro.

`casas.py`: frentes de casas comunes a Pocitos y Prado (colores, ladrillo y piedra, porches, garajes, cercos, chimeneas y columnas de luz). Lo cargan `gen_poc.py` y `gen_pra.py` después de `nucleo.py` y `hitos.py`.
