# Tres Cruces y Parque Batlle

Se arma sin los servidores de la Intendencia. Orden:

| Paso | Qué hace |
|---|---|
| `osm.py`, `limite.py` | Límite para manejar y borde de fondo (`zona.json`, EPSG:32721) |
| `capas_osm.py` | Ejes de calles, carriles, sentidos y túneles |
| `prep.py` | Recorta las parcelas urbanas |
| `grilla.py` | Mosaico de 20 cm: superficie, terreno y ortofoto con infrarrojo |
| `deriva.py` | Plantas de edificios por parcela y árboles con altura y copa |
| `traza.py` | Planta y perfil de la carrera |

Fuentes: modelos de superficie y terreno y ortofoto de la IDE (`fuentes_ide.txt`, unos 5 GB); "Shapes del parcelario rural y urbano" de la Dirección Nacional de Catastro (catalogodatos.gub.uy, licencia de datos abiertos); calles © OpenStreetMap contributors (ODbL).

Límites: las alturas son del vuelo de la remesa 01 de la IDE, así que pueden faltar edificios nuevos. La detección de árboles cuenta también arbustos y hay que filtrarla.
