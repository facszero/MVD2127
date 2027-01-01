// Los ocho circuitos. x = este, z = sur, y = altura (m). Trazados propios inspirados en cada barrio.
// suelo(x,z) -> [altura, zona]  zonas: ciudad | parque | arena | plaza
import { smooth, clamp } from './tex.js';
import { RUTA, GIRO, suelo, celdas } from './centro.js';
import { RUTA as RUTA_CV, GIRO as GIRO_CV, suelo as sueloCV, celdas as celdasCV } from './cv.js';
import { RUTA as RUTA_POC, GIRO as GIRO_POC, suelo as sueloPoc, celdas as celdasPoc } from './poc.js';
import { RUTA as RUTA_PRA, GIRO as GIRO_PRA, suelo as sueloPra, celdas as celdasPra } from './pra.js';
import { RUTA as RUTA_TCR, GIRO as GIRO_TCR, suelo as sueloTcr, celdas as celdasTcr } from './tcr.js';

const orilla = d => clamp(d * 0.13, -9, 3.2);          // d = metros tierra adentro

const NOCHE = { cielo: ['#0b1740', '#28508f', '#8a7fc0'], nubes: '#6f78b4', cub: 0.55, sol: [-0.4, 0.45, -0.6], solCol: '#9db8ff', luz: 1.5, amb: 1.3, niebla: ['#36437c', 0.0010], noche: 1, estrellas: 1, expo: 1.1 };

export const CIRCUITOS = [
  { // ciudad real, unida al Centro: ver herramientas/barrio/
    id: 'ciudad-vieja', nombre: 'Ciudad Vieja', lema: 'Azoteas, puerto y lluvia ácida', colA: '#38d6ff', colB: '#ff4fa0', dif: 3,
    hitos: ['Aduana', 'Mercado del Puerto', 'Catedral y Plaza Matriz', 'Plaza Zabala', 'Rambla sur'],
    amb: { ...NOCHE, lluvia: 1, niebla: ['#36437c', 0.0006] },
    real: 'cv', mapas: ['cv', 'centro'], medio: [-1900, 420], exacto: true, hw: 10.5, trafico: 150, p: RUTA_CV, celdas: celdasCV, giro: GIRO_CV,
    suelo: (x, z) => [sueloCV(x, z), 'ciudad'], altura: () => 14, estilo: 'antiguo',
    lm: [['ciudadela', -836, 374, Math.PI / 2, 1], ['solis', -861, 568, 0, 1], ['mercadoPuerto', -2129, 247, 0.4, 1.2], ['gruas', -2330, -60, 0, 1]],
  },
  { // ciudad real: maqueta de Fernando Cañete, ver js/ciudad.js y herramientas/centro/
    id: 'centro', nombre: 'Centro', lema: '18 de Julio a 500 km/h', colA: '#ffc83d', colB: '#ff3d6e', dif: 3,
    hitos: ['Palacio Salvo', 'Plaza Independencia', 'Avenida del Libertador', 'Intendencia', 'Columna de la Paz'],
    amb: { ...NOCHE, cielo: ['#120d3a', '#4a2170', '#e0597f'], nubes: '#8d4a92', cub: 0.45, niebla: ['#4d2a62', 0.00055] },
    real: 'centro', exacto: true, hw: 10.5, trafico: 150, p: RUTA, celdas, giro: GIRO,
    suelo: (x, z) => [suelo(x, z), 'ciudad'], altura: () => 20, estilo: 'mixto',
    lm: [['salvo', -555, 390, 0, 0.8], ['artigas', -708, 374, 1.57, 1.2], ['torreEjecutiva', -754, 484, 3.14, 1], ['intendencia', 916, 413, 3.14, 1.1], ['columnaPaz', 286, 295, 0, 1.1]],
  },
  { // barrio real: ver herramientas/trescruces/
    id: 'tres-cruces', nombre: 'Tres Cruces', lema: 'Zambullida al Estadio Centenario', colA: '#ff8a3d', colB: '#4de0ff', dif: 2,
    hitos: ['Obelisco', 'Terminal Tres Cruces', 'Monumento a la Bandera', '8 de Octubre', 'Garibaldi', 'Hospital de Clínicas', 'Estadio Centenario', 'Torre de los Homenajes', 'Pista de Atletismo', 'Parque Batlle'],
    amb: { cielo: ['#22508f', '#d98a72', '#ffd49c'], nubes: '#ffcbb0', cub: 0.5, sol: [-0.72, 0.28, 0.4], solCol: '#ffc08a', luz: 2.9, amb: 0.95, niebla: ['#d3a292', 0.00055], noche: 0.45, estrellas: 0.05, expo: 0.96 },
    real: 'tcr', mapas: ['tcr'], medio: [-560, 340], exacto: true, hw: 9.5, trafico: 150, palmeras: 0, p: RUTA_TCR, celdas: celdasTcr, giro: GIRO_TCR,
    suelo: (x, z) => [sueloTcr(x, z), 'ciudad'], altura: () => 16, estilo: 'mixto', lm: [],
  },
  { // barrio real: ver herramientas/prado/
    id: 'prado', nombre: 'Prado', lema: 'Rosas, neblina y el Miguelete', colA: '#ff6fae', colB: '#7dffb8', dif: 3,
    hitos: ['Viaducto de Agraciada', 'Arroyo Miguelete', 'Lucas Obes', 'Rosedal', 'Parque Viera', 'Hotel del Prado', 'Rural del Prado', 'Paso Molino'],
    amb: { cielo: ['#33285f', '#b2608f', '#ffb7a0'], nubes: '#e79ab4', cub: 0.6, sol: [-0.7, 0.24, 0.4], solCol: '#ffb39a', luz: 2.5, amb: 1.05, niebla: ['#b07a98', 0.00085], noche: 0.58, estrellas: 0.2, expo: 1 },
    real: 'pra', mapas: ['pra'], medio: [0, 0], exacto: true, hw: 9.5, trafico: 130, palmeras: 0, p: RUTA_PRA, celdas: celdasPra, giro: GIRO_PRA,
    suelo: (x, z) => [sueloPra(x, z), 'ciudad'], altura: () => 10, estilo: 'antiguo', lm: [],
  },
  {
    id: 'parque-rodo', nombre: 'Parque Rodó', lema: 'La vuelta a la rueda gigante', colA: '#ffd23d', colB: '#ff5a4d', dif: 2,
    hitos: ['Rueda gigante', 'Castillito', 'Lago', 'Parque Hotel', 'Playa Ramírez', 'Faro de Punta Carretas'],
    amb: { cielo: ['#2b3f86', '#f0785a', '#ffcf73'], nubes: '#ff9d7a', cub: 0.55, sol: [-0.75, 0.17, 0.62], solCol: '#ffb066', luz: 3.2, amb: 0.8, niebla: ['#f0a079', 0.00075], noche: 0.5, estrellas: 0.1, expo: 0.95 },
    p: [[-450, 12, 240], [-200, 12, 245], [80, 12, 245], [330, 14, 225], [560, 20, 240], [700, 24, 130], [670, 30, -40], [500, 34, -130], [330, 28, -70], [170, 22, -60], [30, 20, -160], [-60, 24, -330], [-240, 30, -410], [-420, 28, -320], [-430, 22, -140], [-540, 18, -10], [-690, 14, 50], [-730, 12, 170], [-620, 12, 240]],
    suelo(x, z) { const p = 95 * Math.exp(-(((x - 660) / 130) ** 2)), i = 345 + p - z, l = Math.hypot(x + 190, (z - 50) * 1.2); if (l < 100) return [l < 88 ? -2 : 1, 'parque']; return [orilla(i * 0.6), i < 75 ? 'arena' : z > -290 && x > -330 && x < 560 ? 'parque' : 'ciudad']; },
    altura: (x, z, r) => 16 + r * 36, estilo: 'apto', arboles: 520,
    lm: [['rueda', 190, 160, 0, 1.4], ['montana', 420, 130, 0, 1.1], ['castillito', -70, -150, 0, 1.6], ['parqueHotel', -400, 150, 0, 1.3], ['faro', 660, 330, 0, 1.3], ['calesita', 40, 170, 0, 1.6]],
  },
  { // barrio real: ver herramientas/pocitos/
    id: 'pocitos', nombre: 'Pocitos', lema: 'Rambla, arena y rascacielos', colA: '#29c8ff', colB: '#ffe14d', dif: 2,
    hitos: ['Playa Pocitos', 'Edificio El Malecón', '26 de Marzo', 'Bulevar España', 'Letras de Montevideo', 'Punta Trouville'],
    amb: { cielo: ['#262a78', '#b04f97', '#ffb27c'], nubes: '#e888a6', cub: 0.5, sol: [-0.72, 0.24, 0.4], solCol: '#ffae74', luz: 2.7, amb: 1.05, niebla: ['#a8648f', 0.00045], noche: 0.6, estrellas: 0.25, expo: 1 },
    real: 'poc', mapas: ['poc'], medio: [400, 0], exacto: true, hw: 9.5, trafico: 150, palmeras: 0, p: RUTA_POC, celdas: celdasPoc, giro: GIRO_POC,
    suelo: (x, z) => [sueloPoc(x, z), 'ciudad'], altura: () => 20, estilo: 'apto',
    lm: [['letras', 959, -718, Math.PI / 2, 1], ['pittamiglio', -396, 777, 0, 1], ['wtc', 1261, -1560, 0.4, 1]],
  },
  {
    id: 'carrasco', nombre: 'Carrasco', lema: 'Del hotel al aeropuerto', colA: '#5cffc0', colB: '#ffb13d', dif: 1,
    hitos: ['Hotel Casino Carrasco', 'Puente de las Américas', 'Aeropuerto de Carrasco', 'Iglesia Stella Maris', 'Arroyo Carrasco'],
    amb: { cielo: ['#2f6f9e', '#9ed0d6', '#f3ecd0'], nubes: '#f6f2ea', cub: 0.62, sol: [-0.5, 0.55, 0.55], solCol: '#ffeccb', luz: 2.9, amb: 0.95, niebla: ['#cfe0d8', 0.0007], noche: 0.15, estrellas: 0, expo: 0.88 },
    p: [[-480, 12, 310], [-220, 12, 315], [40, 12, 315], [260, 14, 285], [430, 22, 170], [600, 28, 115], [780, 28, 80], [880, 24, -60], [820, 20, -230], [640, 16, -310], [420, 13, -390], [180, 12, -430], [-60, 14, -420], [-230, 18, -300], [-260, 18, -130], [-400, 16, -10], [-590, 14, 10], [-730, 13, 120], [-680, 12, 270]],
    suelo(x, z) { const a = Math.abs(x - 660 - Math.sin(z / 200) * 25), i = 430 - z; if (a < 45) return [-2.5, 'parque']; return [orilla(i * 0.6), i < 75 ? 'arena' : z < -470 ? 'plaza' : a < 130 ? 'parque' : 'ciudad']; },
    altura: (x, z, r) => 6 + r * r * 9, estilo: 'casas', arboles: 700, palmeras: 60,
    lm: [['hotelCarrasco', -90, 215, 0, 1.2], ['puenteAmericas', 660, 102, 1.75, 1.25], ['aeropuerto', 150, -590, 0, 1.15], ['stellaMaris', 230, 190, 0, 1.5], ['velas', -200, 560, 0, 1]],
  },
  {
    id: 'cerro', nombre: 'Cerro', lema: 'Espiral hasta la Fortaleza', colA: '#ff5d3d', colB: '#ffd23d', dif: 3,
    hitos: ['Cerro de Montevideo', 'Fortaleza General Artigas', 'Bahía', 'Refinería', 'Puerto al otro lado'],
    amb: { cielo: ['#2b3a7d', '#cf7a68', '#ffcb86'], nubes: '#e88f74', cub: 0.5, sol: [-0.8, 0.22, 0.35], solCol: '#ff9a5a', luz: 3, amb: 0.75, niebla: ['#c98468', 0.0006], noche: 0.7, estrellas: 0.3, expo: 1 },
    p: [[-330, 14, 440], [-80, 14, 475], [190, 14, 450], [410, 14, 320], [510, 14, 110], [460, 14, -110], [310, 14, -270], [120, 14, -330], [-90, 14, -325], [-260, 14, -235], [-320, 14, -60], [-250, 14, 90], [-110, 14, 130], [20, 14, 110], [120, 14, 45], [150, 14, -60], [110, 100, -170], [30, 104, -270], [-60, 88, -390], [-220, 60, -490], [-430, 36, -450], [-590, 24, -290], [-650, 16, -50], [-620, 14, 200], [-520, 14, 370]],
    suelo(x, z) { const r = Math.hypot(x, z * 1.05), H = 128 * Math.exp(-((r / 300) ** 2)), i = Math.min(640 - x - 60 * Math.sin(z / 160), 640 - z); const h = orilla(i * 0.6) + (i > 0 ? H : 0); return [r < 58 ? 128 : h, r < 330 ? 'parque' : 'ciudad']; },
    altura: (x, z, r) => 5 + r * r * 13, estilo: 'casas', arboles: 260,
    lm: [['fortaleza', 0, 0, 0, 1.4], ['refineria', 390, -430, 0, 1.2], ['barco', 800, 120, 1.5, 1], ['barco', 880, -240, 1.7, 0.8], ['gruas', 560, 470, 1.57, 1], ['skylineBahia', 1150, -100, 0, 1]],
  },
];
// Manejo libre: el mismo Centro, sin pista y con la vida de la calle
export const LIBRE = { ...CIRCUITOS[1], id: 'centro-libre', libre: true, mapas: ['centro', 'cv'], medio: [-900, 420], nombre: 'Centro y Ciudad Vieja', lema: 'Sin pista, sin apuro', trafico: 170 };
export const LIBRE_POC = { ...CIRCUITOS.find(c => c.id === 'pocitos'), id: 'pocitos-libre', libre: true, nombre: 'Pocitos y Buceo', lema: 'De Trouville al Puertito, sin apuro', trafico: 170 };
// franjas del día para el manejo libre; cada zona tiene la suya de origen y se puede elegir cualquiera
const DIA = { cielo: ['#1766c4', '#6fb9ea', '#dff1f7'], nubes: '#ffffff', cub: 0.48, sol: [0.45, 0.72, 0.5], solCol: '#fff4dc', luz: 3.4, amb: 0.95, niebla: ['#bfe0ec', 0.00045], noche: 0.12, estrellas: 0, expo: 0.85 };
export const LIBRE_PRA = { ...CIRCUITOS.find(c => c.id === 'prado'), id: 'prado-libre', libre: true, nombre: 'El Prado', lema: 'Del Rosedal a Paso Molino, sin apuro', trafico: 150 };
export const LIBRE_TCR = { ...CIRCUITOS.find(c => c.id === 'tres-cruces'), id: 'tcr-libre', libre: true, nombre: 'Tres Cruces y Parque Batlle', lema: 'De la Terminal a la cancha del Centenario, sin apuro', trafico: 160 };
const ALBA = { cielo: ['#3d6db4', '#e3a2a4', '#ffe2b4'], nubes: '#ffd3c4', cub: 0.5, sol: [0.78, 0.2, 0.3], solCol: '#ffd0a0', luz: 2.9, amb: 0.95, niebla: ['#dcb4b0', 0.0007], noche: 0.36, estrellas: 0.05, expo: 0.95 };
const LILA = LIBRE_POC.amb, LUNA = { ...NOCHE, luz: 0.85, amb: 0.95, niebla: ['#2b3768', 0.0005] };
export const FRANJAS = { alba: 'Amanecer', dia: 'Día', tarde: 'Atardecer', noche: 'Noche' };
const HORAS = {
  'centro-libre': { base: 'noche', alba: ALBA, dia: DIA, tarde: LILA, noche: LIBRE.amb },
  'pocitos-libre': { base: 'tarde', alba: ALBA, dia: DIA, tarde: LILA, noche: LUNA },
  'tcr-libre': { base: 'tarde', alba: ALBA, dia: DIA, tarde: LIBRE_TCR.amb, noche: LUNA },
  'prado-libre': { base: 'tarde', alba: { ...ALBA, niebla: ['#d8bdb4', 0.0009] }, dia: { ...DIA, niebla: ['#c9e2e4', 0.0006] }, tarde: LIBRE_PRA.amb, noche: { ...LUNA, niebla: ['#2b3f60', 0.0007] } },
};
export const franjaDe = (d, h) => (FRANJAS[h] ? h : HORAS[d.id].base);
export const aLaHora = (d, h) => { const f = franjaDe(d, h); return { ...d, id: d.id + '-' + f, amb: HORAS[d.id][f] }; };
