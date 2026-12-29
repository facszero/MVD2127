# Herramientas

Scripts usados para convertir modelos y probar el juego. Tienen rutas fijas (`/home/claude/mvd` = raíz del juego, `/home/claude/t` = esta carpeta, `/home/claude/t/chk` = capturas y páginas de prueba).

**Dependencias:** npm `three@0.180.0 sharp meshoptimizer @fontsource/orbitron @fontsource/saira-semi-condensed`; pip `playwright numpy scipy pillow opencv-python-headless xatlas`.

| Archivo | Para qué |
|---|---|
| `serve.py` | Servidor local en el puerto 8123 |
| `play.py` | Abre el juego sin pantalla, ejecuta pasos y captura: `play.py salida ancho alto tactil "paso1" "paso2"`. Ayudas: `G(i)` garaje, `IR(f)` posición en pista, `W(n,dt)` avanza cuadros |
| `e2e_run.py` | Prueba completa con clics: menús, garaje, neón, contrarreloj y campeonato |
| `sol.mjs` + `reg.mjs` | Mide solapes de vehículos en 24 carreras simuladas: `node --import ./reg.mjs sol.mjs ruta/race.js` |
| `conv.mjs`, `tx.mjs` | FBX a malla liviana, y texturas |
| `hi2.mjs` + `bake2.py` | Remapeo y horneado para modelos con textura fragmentada |
| `pack.mjs`, `packp2.mjs` | Empaquetan vehículo y personaje |
| `cruz.py` | Cruz cian de la ambulancia y la sanadora |
| `mini.py` | Miniaturas y planos del garaje |
