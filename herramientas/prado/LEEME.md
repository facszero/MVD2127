# Generador del Prado

Orden: `extraer.py` y `hitos_zip.py` (leen el modelo de Fernando) → `alturas.py` → `suelo.py` → `viaducto.py` → `traza.py` ⇄ `hitos_pra.py` → `traza_viera.py` → `torres_pra.py sitios` → `gen_pra.py` (unos 9 min) → `torres_pra.py` → `pack_pra.py`.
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

## Retiros y fondo norte (IDE, sin la Intendencia)
- `filas.py <hojas>` baja la superficie de 10 cm a 50 cm pidiendo una fila de cada cinco (1 minuto por hoja); `orto.py <hojas>` baja la ortofoto en color. Van en `DATOS_PRADO/ide/`, junto con el terreno de K29D3M4, M5 y M6 (`*_MDT.npz`). Hojas: K29D2P3, P6, P9, K29D3M4 a M9 y K29D3O1 a O9.
- `retiros.py` → `retiros.pkl`: cuerpos y retiros de cada edificio. La altura general sigue siendo la del modelo de Fernando; si la IDE no coincide, el edificio queda como estaba. `verde.pkl` separa árboles de techos (ajustado en Tres Cruces, donde hay infrarrojo).
- `fondo_ide.py` → `fondo_ide.pkl`: ciudad de fondo al norte, sobre el parcelario de Catastro (`PARCELARIO`).
- Orden: `alturas.py` → `suelo.py` → `hitos_pra.py` → `retiros.py` y `fondo_ide.py` → `gen_pra.py` → `torres_pra.py` → `pack_pra.py`.

## Carrera por el Parque Viera
- `traza.py` escribe `traza_base.npy` (trazado por Buschental) y `traza_viera.py` cambia sólo el tramo del estadio y escribe `traza.npy`. Para volver atrás: copiar la base sobre `traza.npy`, sacar `en_viera` y `gala_viera` de `futuro_pra.py`, y repetir `gen_pra.py`, `torres_pra.py` y `pack_pra.py`.
- Público, gradas flotantes, arcos, anillo y focos: `en_viera` y `gala_viera` en `futuro_pra.py`. Las gradas flotantes no tienen choque (en manejo libre se pasa por debajo).
