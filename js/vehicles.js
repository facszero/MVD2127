// Flota de Montevideo 2127: los 15 modelos 3D de Fernando, optimizados, en metros reales.
// Cada modelo tiene dos juegos de archivos en /mod: completo (32 mil triángulos, 2048 px) y liviano (12 mil, 1024 px).
import * as THREE from 'three';

export const ESCALA = 1.3; // única escala del juego: todos los vehículos la comparten, así se respetan las proporciones reales
// L, W, H: largo, ancho de carrocería y alto en metros
export const FLOTA = [
  { id: 'taxi', nombre: 'Taxi 1901', tipo: 'Taxi aéreo de Montevideo', L: 4.49, W: 1.74, H: 1.94, c: '#f2b705', neon: '#ffc42e', tono: 0.78, st: [0.72, 0.64, 0.68, 0.84], frase: 'Bandera baja, reactor arriba. ¿Por la rambla o por 18?' },
  { id: 'patrullero', nombre: 'Patrullero 8', tipo: 'Escarabajo policial', L: 4.07, W: 1.6, H: 1.78, c: '#efe6cf', neon: '#ff4a42', tono: 0.85, st: [0.7, 0.82, 0.86, 0.7], frase: 'Enfriado por aire. Ahora también sostenido por aire.' },
  { id: 'ambu', nombre: 'Ambulancia 105', tipo: 'Furgón de emergencias', L: 5.2, W: 2.70, H: 2.72, c: '#d9d4c8', neon: '#ff3b3b', tono: 0.76, st: [0.8, 0.68, 0.56, 0.92], frase: 'Primero en llegar. Hoy, además, cuenta para el podio.' },
  { id: 'omnibus', nombre: 'El Inglés 570', tipo: 'Ómnibus de la línea 44', L: 10, W: 2.72, H: 3.9, c: '#c4261d', neon: '#ff5a48', tono: 0.58, st: [0.84, 0.34, 0.3, 1], frase: 'Corriéndose al fondo que hay lugar.' },
  { id: 'vespa', nombre: 'Avispa Super', tipo: 'Motoneta', L: 1.77, W: 0.8, H: 1.3, c: '#86a893', neon: '#7dffd8', tono: 1.7, st: [0.56, 1, 1, 0.26], frase: 'La más chica de la grilla. Pasa por donde no pasa nadie.' },
  { id: 'chevette', nombre: 'Chévere 1.6', tipo: 'Sedán compacto', L: 4.1, W: 1.57, H: 1.26, c: '#8f867d', neon: '#ffe14d', tono: 1, st: [0.72, 0.8, 0.78, 0.64], frase: 'Color tierra, cola inquieta y modelo 81.' },
  { id: 'escort', nombre: 'Escolta XR', tipo: 'Hatchback deportivo', L: 4.06, W: 1.64, H: 1.37, c: '#d2150f', neon: '#ff7a3d', tono: 1.1, st: [0.87, 0.82, 0.76, 0.56], frase: 'Techo abierto, faros auxiliares y cero paciencia.' },
  { id: 'fiat', nombre: 'Tana 1100', tipo: 'Sedán italiano', L: 3.86, W: 1.59, H: 1.23, c: '#dc960f', neon: '#ffb53a', tono: 1.12, st: [0.74, 0.76, 0.82, 0.58], frase: 'Cuadrada, liviana y con muy mal genio.' },
  { id: 'r5', nombre: 'Quinto Turbo', tipo: 'Hatchback de caderas anchas', L: 3.66, W: 1.75, H: 1.43, c: '#1450c8', neon: '#4aa8ff', tono: 1.2, st: [0.9, 0.9, 0.74, 0.46], frase: 'Todo el motor donde iba el asiento de atrás.' },
  { id: 'indio', nombre: 'Indio 1400', tipo: 'Rural criolla con toldo', L: 4.1, W: 1.65, H: 1.7, c: '#cf4d12', neon: '#ff8a3d', tono: 0.8, st: [0.66, 0.7, 0.62, 0.9], frase: 'Nacida para el campo. El campo quedó allá abajo.' },
  { id: 'mehari', nombre: 'Dromedario 602', tipo: 'Utilitario playero de plástico', L: 3.52, W: 1.53, H: 1.44, c: '#e0202a', neon: '#ff5a6a', tono: 1.25, st: [0.56, 0.86, 0.94, 0.5], frase: 'Plástico acanalado, lona atada con cuerda y arena en el piso.' },
  { id: 'gol', nombre: 'Golazo 44', tipo: 'Hatchback de competición', L: 3.81, W: 1.6, H: 1.46, c: '#f4f4f2', neon: '#ffe03a', tono: 1.18, st: [0.93, 0.86, 0.86, 0.42], frase: 'Le sacaron los asientos y le pusieron historia.' },
  { id: 'lechero', nombre: 'Carro Lechero 82', tipo: 'Reparto con caballo mecánico', L: 6.4, W: 1.95, H: 2.16, c: '#e8d3a4', neon: '#5aa8ff', tono: 0.7, st: [0.5, 0.94, 0.7, 0.78], frase: 'Un caballo de fuerza. Uno solo, pero qué caballo.' },
  { id: 'wanderbus', nombre: 'Kombinauta', tipo: 'Kombi interestelar', L: 4.95, W: 2.1, H: 2.7, c: '#2f8fa8', neon: '#4a86ff', tono: 0.75, st: [0.95, 0.6, 0.48, 0.8], frase: 'Cuatro turbinas, paneles solares y ningún apuro por volver.' },
  { id: 'cruiser', nombre: 'Crucero Dream', tipo: 'Coche de larga distancia', L: 8.2, W: 2.3, H: 3.82, c: '#1f7f72', neon: '#ff5ac0', tono: 0.62, st: [0.9, 0.42, 0.38, 0.96], frase: 'Óxido por fuera, neón por dentro. Próxima parada: 2127.' },
  { id: 'azure', nombre: 'Vapor Celeste', tipo: 'Coupé a vapor', L: 5.4, W: 2.6, H: 3.2, c: '#7f9fb8', neon: '#ffb04a', tono: 0.66, st: [0.86, 0.72, 0.58, 0.82], frase: 'Nadie sabe quién lo armó. Tampoco cómo frena.' },
];
const BRILLO = { cruiser: 1.75, azure: 1.5, wanderbus: 1.1, lechero: 1.15 }, METAL = { cruiser: 0.45, azure: 0.55, wanderbus: 0.6 };

const cache = new Map(), usoAlta = []; // promesas por id+nivel
const tl = new THREE.TextureLoader();
const b64 = (s, T) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new T(u.buffer); };
async function traer(id, alta) { const d = await armar(`mod/${id}${alta ? '' : '_1'}.json`, alta ? 8 : 4, BRILLO[id] || 1, METAL[id] ?? 0.85, id); d.u.tin.value.copy(claro(luzDe(id, d.J))); d.u.act.value = tinte[id]?.l ? 1 : 0; return d; }

/* ---------- Colores elegidos: e = estela, l = luz de levitación (sin valor: color de fábrica) ---------- */
export const tinte = {}, claro = c => { const k = new THREE.Color(c), m = Math.max(k.r, k.g, k.b); return m < 0.5 ? k.multiplyScalar(0.5 / Math.max(m, 0.02)) : k; }; // un color muy oscuro no llegaría a verse como luz
const fabrica = {}, luzDe = (id, J) => { fabrica[id] = id === 'azure' ? '#ff8a2a' : J.luz; return tinte[id]?.l || fabrica[id]; };
export const deFabrica = id => ({ e: FLOTA.find(f => f.id === id).neon, l: fabrica[id] || '#5af9f1' });
export function tintar(id, k, c) { (tinte[id] ||= {})[k] = c || null; const l = claro(tinte[id].l || deFabrica(id).l); hazM[id]?.color.copy(l); for (const q of [id, id + '+']) { const d = cache.get(q)?.d; if (d) { d.u.tin.value.copy(l); d.u.act.value = tinte[id].l ? 1 : 0; } } }
async function armar(url, aniso, br, metal, id) {
  const r = await fetch(url); if (!r.ok) throw new Error('No se pudo bajar ' + url); const J = await r.json();
  const T = async (k, color) => { const t = await tl.loadAsync(J.t[k]); if (color) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; return t; };
  const [c, nm, o, e] = await Promise.all([T('c', 1), T('n'), T('o'), T('e', 1)]);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(b64(J.g.p, Int16Array), 3, true)); g.setAttribute('normal', new THREE.BufferAttribute(b64(J.g.n, Int8Array), 3, true)); g.setAttribute('uv', new THREE.BufferAttribute(b64(J.g.u, Uint16Array), 2, true)); g.setIndex(new THREE.BufferAttribute(b64(J.g.i, Uint16Array), 1));
  const m = new THREE.MeshStandardMaterial({ map: c, normalMap: nm, roughnessMap: o, metalnessMap: o, roughness: 1, metalness: metal, emissiveMap: e, emissive: '#fff', emissiveIntensity: 2.3, envMapIntensity: 1.1, color: new THREE.Color(br, br, br) });
  // piso de luz propio: de noche los colores no se pierden
  // y, cerca de cada módulo o turbina, reemplazo de la luz original por la elegida (faros y luces traseras no se tocan)
  const zon = id ? [...J.pods.map(([x, y, z, rx, rz]) => new THREE.Vector4(x, y + 0.12, z, Math.max(rx, rz) * 1.25)), ...J.mot.map(([x, y, z, q]) => new THREE.Vector4(x, y, z, q * 1.9))] : [], n = zon.length, u = { zon: { value: zon }, ext: { value: new THREE.Vector3(...J.ext) }, tin: { value: new THREE.Color() }, act: { value: 0 }, des: { value: 0 }, tod: { value: id === 'azure' ? 1 : 0 } };
  m.onBeforeCompile = sh => {
    if (id) { sh.uniforms.des = u.des; sh.fragmentShader = 'uniform float des;\n' + sh.fragmentShader.replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\n if (des > .01 && fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))) < des) discard;'); }
    if (n) { Object.assign(sh.uniforms, u); sh.vertexShader = 'varying vec3 vPm;uniform vec3 ext;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vPm = position * ext;'); sh.fragmentShader = `varying vec3 vPm;uniform vec4 zon[${n}];uniform vec3 tin;uniform float act,tod;\n` + sh.fragmentShader; }
    sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n' + (n ? ` if (act > .5) { float q = 0.; for (int i = 0; i < ${n}; i++) q = max(q, 1. - smoothstep(.85, 1.1, length((vPm - zon[i].xyz) * vec3(1., .9, 1.)) / zon[i].w)); vec3 e = totalEmissiveRadiance; q *= max(tod, step(e.r * .85, e.b)); totalEmissiveRadiance = mix(e, tin * max(e.r, max(e.g, e.b)), q); }\n` : '') + ' totalEmissiveRadiance += diffuseColor.rgb * .13;');
  }; m.customProgramCacheKey = () => (id ? 'veh' : 'per') + n;
  if (J.on) m.normalMapType = THREE.ObjectSpaceNormalMap; // estos tres traen normales horneadas en espacio de objeto
  delete J.g; delete J.t; return { J, g, m, u, tex: [c, nm, o, e] };
}
export function cargar(id, alta) {
  const k = id + (alta ? '+' : ''); if (!cache.has(k)) { const p = traer(id, alta); cache.set(k, p); p.then(d => (p.d = d), () => cache.delete(k)); }
  if (alta) { const i = usoAlta.indexOf(k); if (i >= 0) usoAlta.splice(i, 1); usoAlta.push(k); while (usoAlta.length > 3) { const v = usoAlta.shift(), p = cache.get(v); cache.delete(v); p?.then(d => { d.g.dispose(); d.m.dispose(); d.tex.forEach(t => t.dispose()); }, () => {}); } } // la memoria del teléfono es finita
  return cache.get(k);
}

// personajes del garaje: uno por vehículo; la motoneta y el carro lechero ya traen al suyo arriba
const SIN = ['vespa', 'lechero'], per = new Map();
export function cargarPersona(id) {
  if (SIN.includes(id)) return Promise.resolve(null);
  if (!per.has(id)) { const p = armar(`per/${id}.json`, 8, 1.12, 0.5).then(d => { const m = new THREE.Mesh(d.g, d.m); m.scale.set(...d.J.ext); m.userData.tirar = () => { d.g.dispose(); d.m.dispose(); d.tex.forEach(t => t.dispose()); }; return m; }); per.set(id, p); p.catch(() => per.delete(id)); if (per.size > 4) { const v = per.keys().next().value, q = per.get(v); per.delete(v); q.then(m => m.userData.tirar(), () => {}); } }
  return per.get(id);
}

/* ---------- Luz de los propulsores ---------- */
let halo; const hazM = {};
function haces(J) { // cono que se apaga hacia abajo, uno por propulsor, en una sola malla
  const P = [], A = [], I = [], N = 20, h = 0.42; for (const [x, y, z, rx, rz] of J.pods) { const o = P.length / 3; for (let i = 0; i <= N; i++) { const a = i / N * 6.2832; P.push(x + Math.cos(a) * rx * 0.85, y - 0.01, z + Math.sin(a) * rz * 0.85, x + Math.cos(a) * rx * 1.35, y - h, z + Math.sin(a) * rz * 1.35); A.push(0.55, 0.55, 0.55, 0, 0, 0); if (i < N) { const q = o + i * 2; I.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(A, 3)); g.setIndex(I); return g;
}
const azulS = new THREE.SpriteMaterial({ color: '#2a6bff', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }), sirena = new THREE.SpriteMaterial({ color: '#ff2a1c', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false });
export function pulso(t, mapa) { sirena.map ||= mapa; azulS.map ||= mapa; const a = Math.max(0, -Math.sin(t * 9)) ** 2; azulS.color.setRGB(0.1 * a, 0.5 * a, 2.6 * a); const p = Math.max(0, Math.sin(t * 9)) ** 2; sirena.color.setRGB(2.4 * p, 0.12 * p, 0.08 * p); }

// requiere que cargar() haya terminado
export function crearVehiculo(id, alta) {
  const d = cache.get(id + (alta ? '+' : ''))?.d || cache.get(id)?.d || cache.get(id + '+')?.d, v = FLOTA.find(f => f.id === id), o = new THREE.Group(), g = new THREE.Group(); if (!d) throw new Error('Falta cargar ' + id);
  const m = new THREE.Mesh(d.g, d.m); m.scale.set(...d.J.ext); m.castShadow = true; g.add(m);
  if (d.J.pods.length) { d.J.hz ||= haces(d.J); hazM[id] ||= new THREE.MeshBasicMaterial({ color: claro(luzDe(id, d.J)), vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }); const hz = new THREE.Mesh(d.J.hz, hazM[id]); hz.renderOrder = 7; g.add(hz); }
  if (id === 'ambu') for (const [x, m] of [[-0.46, sirena], [0.46, sirena], [0, azulS]]) { const s = new THREE.Sprite(m); s.position.set(x, 1.93, 1.3); s.scale.setScalar(0.9); s.renderOrder = 8; g.add(s); }
  if (id === 'patrullero') { const s = new THREE.Sprite(sirena); s.position.set(0.373, 1.711, -0.586); s.scale.setScalar(0.95); s.renderOrder = 8; g.add(s); }
  g.scale.setScalar(ESCALA); o.add(g);
  // salidas de estela: turbinas propias o los propulsores traseros
  let T = d.J.mot.map(([x, y, z, r]) => [x, y, z, Math.min(r * 0.62, 0.2)]); if (!T.length) { const zt = Math.min(...d.J.pods.map(p => p[2])); T = d.J.pods.filter(p => p[2] < zt + 0.3).map(([x, y, z, rx, rz]) => [x, y + 0.07, z - rz * 0.92, Math.min(0.13, rx * 0.45)]); }
  d.u.des.value = 0; o.userData = { des: d.u.des, T: T.map(t => t.map(q => q * ESCALA)), v, luz: claro(luzDe(id, d.J)), est: claro(tinte[id]?.e || v.neon), lla: claro(tinte[id]?.e || luzDe(id, d.J)) }; return o;
}
