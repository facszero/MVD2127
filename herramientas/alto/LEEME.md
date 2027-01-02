# Tres Cruces Alto

- `conv.mjs` (carpeta de arriba) simplifica los FBX de Meshy: `node conv.mjs m.fbx nave 16000 3500` y `... coche 20000 4000`. Los archivos que entrega Meshy con extensión `.fbx` pueden ser ZIP: hay que descomprimirlos primero.
- `empaca.py` junta las dos mallas de cada modelo, el color, la luz propia y el relieve en `mod/alto.json`. Medidas: transbordador 70 m, coche cama 26 m.
- La terminal de Meshy (`term`) se usó sólo como plano: a 450 m de lado la textura queda borrosa de cerca y no tiene parte de abajo. Todo lo demás está en `js/alto.js`.
- `js/alto.js`: `TRAMOS` es el trazado en planta y `trazar()` le da altura; `plataforma()` dibuja la terminal (con `lejos` sólo lo que se ve desde la calle); `interior()` es la bóveda; `subsuelo()`, las dársenas; `entorno()`, la ciudad hasta la costa y las nubes.
- `img/flota.json`: se arma con las miniaturas que genera `mini.py`, en base64, con la clave `id` o `id_p`.
