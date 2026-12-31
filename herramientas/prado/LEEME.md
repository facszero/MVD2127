# Generador del Prado

Orden: `extraer.py` y `hitos_zip.py` (leen el modelo de Fernando) → `alturas.py` → `suelo.py` → `viaducto.py` → `traza.py` ⇄ `hitos_pra.py` → `gen_pra.py` → `pack_pra.py`.
`traza.py` necesita `hitos.pkl` y `hitos_pra.py` necesita `viaducto.pkl` y `suelo.pkl`; si cambia un edificio alto junto a la pista se corren de nuevo los dos.

- `perimetro.py`: origen local (este 572150, norte 6141920) y límite del núcleo.
- Datos: capas de la Intendencia y MDT de 1 m de IDE Uruguay en `DATOS_PRADO`; el modelo (`PRADO_PASO_EXPLORADOR_05_4c`) en `MODELO_PRADO`.
- `NUCLEO` apunta a `../barrio` (piezas comunes de fachada). `SALIDA` es la raíz del juego.
- Zonas propias del paquete: 14 agua del Miguelete y del lago, 15 carteles (`mapa/pra_carteles.webp`).
- `puente.py`: viaducto transitable (altura del tablero, rampas, salida y anillo de tránsito). El juego lo lee de `puente` en `calle/pra.json`; los dos niveles se resuelven en `js/calle/calle.js` (`puente`, `piso`, `ocupado`).
