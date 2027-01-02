# Montevideo 2127

Juego de carreras antigravedad para navegador, ambientado en una ucronía cyberpunk de Montevideo con vehículos retro voladores.

Creado por Fernando Cañete.

## Qué trae

- 8 circuitos: Ciudad Vieja, Centro, Tres Cruces, Prado, Parque Rodó, Pocitos, Tres Cruces Alto y Cerro.
- 16 vehículos con su plano, sus atributos y, en casi todos, su personaje.
- Ciudad Vieja y Centro con la ciudad real, unidos en la Puerta de la Ciudadela.
- Manejo libre por los dos barrios, a nivel de calle, con tránsito, semáforos, peatones, vidrieras y lluvia por zonas.
- Carrera rápida, campeonato y contrarreloj, en tres velocidades: Paseo, Expreso y Pampero.
- Color de estela y de luz de levitación a elección, guardado por vehículo.
- Teclado, gamepad y pantalla táctil.

## Cómo ejecutarlo

No necesita compilación. Hay que servir la carpeta por HTTP, porque el navegador no carga los módulos si se abre `index.html` con doble clic:

```
python -m http.server 8000
```

Después, abrir http://localhost:8000. Requiere WebGL 2 y conexión a internet, porque Three.js 0.180 y las tipografías se cargan desde un CDN.

## Estructura

| Carpeta | Contenido |
|---|---|
| `js/main.js` | Render, cámara, menús, tablero y bucle principal |
| `js/race.js` | Física, choques, rivales e ítems |
| `js/track.js`, `js/circuits.js` | Trazado y definición de los circuitos |
| `js/world.js`, `js/landmarks.js`, `js/kit.js`, `js/tex.js` | Ciudad, edificios reconocibles y texturas |
| `js/vehicles.js` | Flota, materiales, luces y personajes |
| `js/garaje.js`, `js/holo.js`, `js/ui.js`, `css/ui.css` | Garaje, maqueta de los barrios e interfaz |
| `js/audio.js` | Sonido sintetizado |
| `js/poc.js`, `mapa/poc*.json`, `calle/poc.json` | Pocitos y Buceo reales, generados con `herramientas/pocitos/`; el detalle se baja por zonas |
| `js/pra.js`, `mapa/pra*`, `calle/pra.json` | Prado real completo (parque, Agraciada, Paso Molino, Millán y 19 de Abril) con sus cuatro torres jardín, generado con `herramientas/prado/` a partir del modelo de Fernando |
| `js/rod.js`, `mapa/rod*.json`, `calle/rod.json` | Parque Rodó, la punta del faro y el Parque Sudestada (anexo 2127 en el agua). Ver `herramientas/parquerodo/LEEME.md` |
| `js/alto.js`, `mod/alto.json` | Tres Cruces Alto: terminal flotante sobre Tres Cruces, con su circuito. La plataforma se dibuja por código según las láminas de Fernando; el transbordador y el coche cama son modelos suyos, aligerados con `herramientas/alto/` |
| `js/ciudad.js`, `js/centro.js`, `mapa/` | Centro real: ciudad modelada por Fernando Cañete a partir de datos LiDAR, trazado y capa 2127 |
| `js/cv.js`, `mapa/cv*.json`, `calle/cv.json`, `js/calle/barrio.js` | Ciudad Vieja real: fachadas generadas sobre volúmenes medidos. Proceso en `herramientas/barrio/LEEME.md` |
| `js/libre.js` | Manejo libre: física de calle, choques, freno automático ante peatones y minimapa |
| `js/calle/`, `calle/` | Vida en la calle, portada del visor de Fernando Cañete: tránsito, peatones, clima, veredas, fachadas y modelos. `calle.js` la conecta con el juego |
| `mod/` | Vehículos: versión completa y liviana (`_1`) |
| `per/` | Personajes |
| `img/flota.json` | Miniaturas y planos de la flota, juntos para no gastar archivos |
| `herramientas/` | Scripts de conversión de los FBX y de control. Tienen rutas fijas del entorno donde se usaron, así que hay que adaptarlas |

Los FBX originales no están incluidos por su tamaño.

## Fuentes de los circuitos Centro y Ciudad Vieja

La maqueta usa datos de la Intendencia de Montevideo (LiDAR 2024, cartografía e información patrimonial) y de la Infraestructura de Datos Espaciales de Uruguay. Tres Cruces y Parque Rodó usan además el parcelario de la Dirección Nacional de Catastro. Contiene además datos de © OpenStreetMap contributors, disponibles bajo la licencia [ODbL 1.0](https://www.openstreetmap.org/copyright). Es un trabajo derivado, sin aval de esas instituciones. Las torres, terminales y carteles de 2127 son ficticios.

## Marcas y nombres

Algunas texturas muestran marcas reales. Pertenecen a sus titulares, que no tienen relación con este proyecto.
