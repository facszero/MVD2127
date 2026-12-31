# Generador del Prado

Orden: `extraer.py` y `hitos_zip.py` (leen el modelo de Fernando) → `alturas.py` → `suelo.py` → `viaducto.py` → `traza.py` ⇄ `hitos_pra.py` → `torres_pra.py sitios` → `gen_pra.py` (unos 9 min) → `torres_pra.py` → `pack_pra.py`.
`traza.py` necesita `hitos.pkl` y `hitos_pra.py` necesita `viaducto.pkl` y `suelo.pkl`; si cambia un edificio alto junto a la pista se corren de nuevo los dos.

- `perimetro.py`: origen local (este 572150, norte 6141920) y límite del núcleo.
- Datos: capas de la Intendencia y MDT de 1 m de IDE Uruguay en `DATOS_PRADO`; el modelo (`PRADO_PASO_EXPLORADOR_05_4c`) en `MODELO_PRADO`.
- `NUCLEO` apunta a `../barrio` (piezas comunes de fachada). `SALIDA` es la raíz del juego.
- Zonas propias del paquete: 14 agua del Miguelete y del lago, 15 carteles (`mapa/pra_carteles.webp`).
- `puente.py`: viaducto transitable (altura del tablero, rampas, salida y anillo de tránsito). El juego lo lee de `puente` en `calle/pra.json`; los dos niveles se resuelven en `js/calle/calle.js` (`puente`, `piso`, `ocupado`).

## Barrio completo (6,8 km²)
- `perimetro.py` toma el límite del modelo de Fernando. Al norte de z = -1250 las capas de la Intendencia bajadas se cortan: `base.py` completa huellas, veredas y ejes con el modelo; en la punta norte, sin hoja de terreno, la cota sale de cada huella.
- Tres niveles de detalle. `mapa/pra.json` trae suelo, fondo y volúmenes simples de todo el barrio; `pra_<x>_<z>m.json` el detalle medio y `pra_<x>_<z>.json` el fino, por zonas de 650 m. El juego las baja al acercarse y las suelta al alejarse (`montar`, `soltarZona` en `js/ciudad.js`).
- `calle/pra.json` va comprimido: `{z: base64(gzip(JSON))}`.

## Torres jardín
- `torres_pra.py`: Rosedal, Miguelete, Invernadero y Monte (198 a 231 m). `SIT` fija las manzanas; `sitios` lista las casas que dejan lugar. Cada torre es una función; se pueden retocar sin repetir `gen_pra.py`: alcanza con `torres_pra.py` y `pack_pra.py`.
- Zonas del paquete: 16 cascadas (agua animada) y 17 vidrio.
