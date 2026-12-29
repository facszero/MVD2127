// Los ocho circuitos. x = este, z = sur, y = altura (m). Trazados propios inspirados en cada barrio.
// suelo(x,z) -> [altura, zona]  zonas: ciudad | parque | arena | plaza
import { smooth, clamp } from './tex.js';

const orilla = d => clamp(d * 0.13, -9, 3.2);          // d = metros tierra adentro

const NOCHE = { cielo: ['#0b1740', '#28508f', '#8a7fc0'], nubes: '#6f78b4', cub: 0.55, sol: [-0.4, 0.45, -0.6], solCol: '#9db8ff', luz: 1.5, amb: 1.3, niebla: ['#36437c', 0.0010], noche: 1, estrellas: 1, expo: 1.1 };

export const CIRCUITOS = [
  {
    id: 'ciudad-vieja', nombre: 'Ciudad Vieja', lema: 'Adoquines, puerto y lluvia ácida', colA: '#38d6ff', colB: '#ff4fa0', dif: 2,
    hitos: ['Puerta de la Ciudadela', 'Palacio Salvo', 'Teatro Solís', 'Mercado del Puerto', 'Grúas del puerto'],
    amb: { ...NOCHE, lluvia: 1 },
    p: [[-330, 12, 20], [-140, 12, 6], [60, 12, 0], [250, 13, 0], [430, 15, 0], [600, 22, 30], [730, 26, -40], [745, 28, -190], [620, 30, -290], [440, 30, -290], [260, 24, -350], [80, 18, -430], [-150, 16, -440], [-390, 20, -400], [-600, 22, -270], [-730, 16, -80], [-670, 12, 90], [-510, 12, 100]],
    tunel: [0.46, 0.53],
    suelo(x, z) { const hw = 300 + 0.16 * (x + 760), i = Math.min(hw - Math.abs(z), (x + 690) * 0.9); return [x > 850 ? 3.2 : orilla(i), 'ciudad']; },
    altura: (x, z, r) => (x > 380 ? 26 + r * 44 : 10 + r * r * 34), estilo: 'antiguo',
    lm: [['ciudadela', 430, 0, Math.PI / 2, 1], ['salvo', 625, -80, 0, 1.25], ['solis', 330, 95, 0, 1.15], ['torreEjecutiva', 560, 160, 0, 1], ['mercadoPuerto', -330, -90, 0, 1.4], ['gruas', -120, -330, 0, 1], ['gruas', 170, -270, 0, 1], ['barco', -330, -540, 0.1, 1], ['barco', 200, -560, 3.1, 0.8], ['antel', 560, -760, 0, 1], ['artigas', 505, 62, -1.57, 1]],
  },
  {
    id: 'centro', nombre: 'Centro', lema: '18 de Julio a 500 km/h', colA: '#ffc83d', colB: '#ff3d6e', dif: 3,
    hitos: ['Palacio Salvo', 'Monumento a Artigas', 'Intendencia', 'Palacio Legislativo', 'Torre de las Telecomunicaciones'],
    amb: { ...NOCHE, cielo: ['#1a1048', '#66277f', '#ff6a8a'], nubes: '#b0559a', cub: 0.45, niebla: ['#7a3a78', 0.0009] },
    p: [[-420, 12, 0], [-150, 12, 0], [150, 14, 0], [420, 18, -20], [600, 26, -140], [610, 34, -330], [440, 30, -440], [230, 22, -410], [60, 18, -480], [-110, 22, -620], [-330, 30, -640], [-460, 36, -500], [-430, 30, -320], [-540, 22, -210], [-710, 16, -210], [-790, 14, -80], [-690, 12, 10]],
    tunel: [0.3, 0.36],
    suelo(x, z) { const b = Math.hypot(x + 900, z + 900); return [orilla(b - 330), Math.hypot(x + 520, z - 70) < 60 ? 'plaza' : 'ciudad']; },
    altura: (x, z, r) => 24 + r * 46, estilo: 'mixto',
    lm: [['salvo', -625, -100, 0, 1.15], ['artigas', -500, 62, 1.57, 1.3], ['torreEjecutiva', -620, 110, 0, 1], ['intendencia', 170, -95, 0, 1.1], ['columnaPaz', -60, 50, 0, 1.2], ['legislativo', 150, -620, 0, 1.15], ['antel', -620, -640, 0, 1.1]],
  },
  {
    id: 'tres-cruces', nombre: 'Tres Cruces', lema: 'Por adentro del Estadio Centenario', colA: '#ff8a3d', colB: '#4de0ff', dif: 2,
    hitos: ['Obelisco', 'Cruz de Tres Cruces', 'Terminal de ómnibus', 'Estadio Centenario', 'Torre de los Homenajes'],
    amb: { cielo: ['#24579c', '#e59a6e', '#ffd9a0'], nubes: '#ffd2b0', cub: 0.5, sol: [0.75, 0.26, 0.5], solCol: '#ffc48a', luz: 3.2, amb: 0.8, niebla: ['#e7b592', 0.00075], noche: 0.35, estrellas: 0, expo: 0.95 },
    p: [[-500, 14, 125], [-280, 14, 125], [-60, 16, 112], [140, 28, 80], [330, 38, 62], [530, 38, 44], [690, 32, -50], [690, 26, -230], [530, 24, -340], [330, 20, -310], [160, 16, -200], [-20, 16, -190], [-140, 20, -340], [-320, 24, -450], [-520, 22, -400], [-610, 18, -240], [-700, 14, -60], [-650, 14, 90]],
    suelo(x, z) { const pq = x > 230 && z > -230 && z < 330; return [4 + smooth(-500, 600, x) * 6, pq || Math.hypot(x - 40, z + 40) < 95 || Math.hypot(x + 270, z + 10) < 80 ? 'parque' : 'ciudad']; },
    altura: (x, z, r) => 14 + r * 38, estilo: 'mixto', arboles: 420,
    lm: [['estadio', 430, 53, 0, 1], ['obelisco', 45, 30, 0, 1.5], ['cruz', -330, 62, 0, 1.6], ['bandera', -225, 55, 0, 1.3], ['terminal', -470, 10, 0, 1.2], ['antel', -900, -900, 0, 1]],
  },
  {
    id: 'prado', nombre: 'Prado', lema: 'Rosas, neblina y el Miguelete', colA: '#ff6fae', colB: '#7dffb8', dif: 3,
    hitos: ['Rosedal', 'Iglesia de las Carmelitas', 'Hotel del Prado', 'Jardín Botánico', 'Arroyo Miguelete'],
    amb: { cielo: ['#33285f', '#b2608f', '#ffb7a0'], nubes: '#e79ab4', cub: 0.6, sol: [-0.7, 0.2, 0.4], solCol: '#ffb39a', luz: 2.4, amb: 0.85, niebla: ['#c98aa0', 0.0013], noche: 0.55, estrellas: 0.2, expo: 1 },
    p: [[-400, 12, 270], [-180, 12, 285], [60, 14, 250], [250, 16, 140], [450, 18, 115], [610, 22, 0], [580, 20, -190], [410, 14, -270], [220, 12, -190], [40, 12, -130], [-120, 16, -240], [-290, 24, -390], [-500, 22, -350], [-580, 18, -170], [-490, 14, -20], [-560, 12, 130], [-530, 12, 240]],
    suelo(x, z) { const s = Math.abs(z - (Math.sin(x / 240) * 95 + 40)); const ci = Math.max(Math.abs(x), Math.abs(z)) > 640; return [s < 26 ? -2.5 : 3 + smooth(26, 220, s) * 5, ci ? 'ciudad' : 'parque']; },
    altura: (x, z, r) => 6 + r * r * 16, estilo: 'antiguo', arboles: 1100,
    lm: [['rosedal', 130, 60, 0, 1.4], ['carmelitas', -290, 180, 0, 1.5], ['hotelPrado', 430, 25, 0, 1.4], ['invernadero', -330, -280, 0.4, 1.5], ['antel', 100, 900, 0, 1]],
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
  {
    id: 'pocitos', nombre: 'Pocitos', lema: 'Rambla, arena y rascacielos', colA: '#29c8ff', colB: '#ffe14d', dif: 1,
    hitos: ['Letras de Montevideo', 'Castillo Pittamiglio', 'Edificio Panamericano', 'World Trade Center', 'Playa Pocitos'],
    amb: { cielo: ['#1766c4', '#6fb9ea', '#dff1f7'], nubes: '#ffffff', cub: 0.48, sol: [0.45, 0.72, 0.5], solCol: '#fff4dc', luz: 3.4, amb: 0.95, niebla: ['#bfe0ec', 0.0006], noche: 0.12, estrellas: 0, expo: 0.85 },
    p: [[-560, 13, 95], [-420, 12, 20], [-220, 12, -35], [0, 12, -52], [220, 12, -35], [430, 14, 20], [640, 18, 120], [760, 24, 280], [680, 28, 430], [500, 24, 440], [350, 16, 330], [170, 12, 250], [-30, 12, 270], [-170, 16, 390], [-340, 22, 480], [-540, 22, 460], [-720, 18, 350], [-730, 15, 190]],
    tunel: [0.7, 0.76],
    suelo(x, z) { const zc = 55 + 250 * (Math.min(1000, Math.abs(x)) / 780) ** 2, i = zc - z; return [orilla(i * 0.55), i < 70 ? 'arena' : 'ciudad']; },
    altura: (x, z, r) => (z > -260 ? 34 + r * 12 : 18 + r * 34), estilo: 'apto', arboles: 160,
    lm: [['letras', -560, 178, 0.5, 1.5], ['pittamiglio', -330, -100, 0, 1.4], ['panamericano', 480, -90, -0.35, 1.2], ['wtc', 790, 90, -0.6, 1], ['velas', 200, 420, 0, 1], ['velas', -300, 330, 0, 1]],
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
