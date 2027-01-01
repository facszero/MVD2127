// Vida en la calle: conecta los módulos del visor de Fernando (en metros reales) con la escena del juego (x1,3 y desplazada).
import * as THREE from 'three';
import { avenue, circuit, cityLife } from './ciudad.js';
import { crossings } from './transito.js';
import { cast } from './reparto.js';
import { installStreet } from './esquinas.js';
import { relief, pavement } from './cordones.js';
import { districts } from './barrios.js';
import { frontage, installLibertador, streetContact, blocks as FRENTES } from './libertador.js';
import { climate, W, H, X, Z, step } from './clima.js';
import { atmosphere } from './atmosfera.js';
import TRAMOS from './tramos-datos.js';
import { Barrio, GENTE, LARGO } from './barrio.js';
import { shuttle } from './movimiento.js';

export const E = 1.3, OX = 450, OY = -21.2, OZ = -280; // escala y origen, en metros reales
export const LIM = [-330, 1292, -331, 258]; // caja que contiene el perímetro; crece cuando se carga Ciudad Vieja
export const aJuego = (x, y, z, o = new THREE.Vector3()) => o.set((x - OX) * E, (y - OY) * E, (z - OZ) * E);
const F = THREE.MathUtils.clamp, L = THREE.MathUtils.lerp;
let D = null, T = null, V = null, BOR = null, FC = null, FN = null;
const enPol = (P, x, z) => { let d = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a[1] > z) !== (b[1] > z) && x < a[0] + (z - a[1]) * (b[0] - a[0]) / (b[1] - a[1])) d = !d; } return d; };
export const enCV = (x, z) => !!V && (!!V.solo || (x < -100 && enPol(V.pol, x, z))), fuera = (x, z) => x < LIM[0] || x > LIM[1] || z < LIM[2] || z > LIM[3] || (!!BOR && (V.solo || !(x > -320 && z > -331 && z < 258)) && !enPol(BOR, x, z)) /* dentro del Centro no hace falta mirar el polígono */, datosCV = () => V;
const pedir = async (u, f) => { let e; for (let i = 0; i < 3; i++) try { const r = await fetch(u); if (!r.ok) throw new Error('No se pudo bajar ' + u); return await f(r); } catch (x) { e = x; await new Promise(k => setTimeout(k, 400 * (i + 1))); } throw e; };
const POR = new Map(), i16 = b => new Int16Array(Uint8Array.from(atob(b), c => c.charCodeAt(0)).buffer), CAJA = [...LIM]; // barrios ya bajados: 'cv' va unido al Centro; 'poc' y 'pra' son mapas aparte
export const solo = () => !!V?.solo;
export async function prepararCalle(libre, cual) { // cual: 'cv', 'poc', 'pra' o nada (solo el Centro)
  if (cual && !POR.has(cual)) { let v = await pedir(`calle/${cual}.json`, r => r.json()); if (v.z) v = JSON.parse(await new Response(new Blob([Uint8Array.from(atob(v.z), c => c.charCodeAt(0))]).stream().pipeThrough(new DecompressionStream('gzip'))).text()); POR.set(cual, { v, f: i16(v.suelo), n: v.norte ? i16(v.norte.b) : null }); }
  const q = POR.get(cual || 'cv'); V = q?.v || null; FC = q?.f || null; FN = q?.n || null; BOR = V?.borde || null;
  if (V) { const xs = BOR.map(p => p[0]), zs = BOR.map(p => p[1]); LIM.splice(0, 4, Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs)); } else LIM.splice(0, 4, ...CAJA);
  D ||= await pedir('calle/datos.json', r => r.json()); if (libre && !solo()) T ||= await pedir('calle/terreno.json', async r => Uint8Array.from(atob((await r.json()).b), c => c.charCodeAt(0)).buffer);
}

const grilla = (G, f, p, x, z) => { const u = F((x - f.x0) / p, 0, f.nx - 1.01), v = F((z - f.z0) / p, 0, f.nz - 1.01), i = Math.floor(u) + f.nx * Math.floor(v); return L(L(G[i], G[i + 1], u % 1), L(G[i + f.nx], G[i + f.nx + 1], u % 1), v % 1) / 100 + 0.17; };
export function suelo(x, z) { // altura del terreno, con la cubierta de Plaza Independencia
  if (enCV(x, z)) return grilla(FC, V.fi, V.fi.paso, x, z);
  if (FN && z < -340 && x < 105) return grilla(FN, V.norte, 4, x, z); // calles al norte del Centro
  const a = (x - 0.079 * z) / 1.003116, b = (-z - 0.079 * x) / 1.003116, qx = Math.max(Math.abs(a + 96) - 70, 0), qz = Math.max(Math.abs(b - 0.4) - 29, 0), u = F((x + 360) / 4, 0, 419.99), v = F((z + 360) / 4, 0, 159.99), i = Math.floor(u) + 421 * Math.floor(v), A = D.floor;
  const t = L(L(A[i], A[i + 1], u % 1), L(A[i + 421], A[i + 422], u % 1), v % 1) / 100 + 0.17, d = Math.hypot(qx, qz); if (d >= 18.9) return t;
  let h = 0.37 - 0.000456 * (b - 0.5) ** 2; if ((Math.abs(a + 147) < 27 || Math.abs(a + 43) < 27) && Math.abs(Math.abs(b) - 22) < 9) h += 0.22; return d > 16.6 ? L(h, t, (d - 16.6) / 2.3) : h;
}

// clima compartido: la textura guarda lluvia, sombra de nube y agua en el piso cada 3 m
export class Clima {
  constructor(semilla, cv) {
    this.cv = { value: cv ? 1 : 0 }; this.h = { value: 0 }; this.f = climate(D.length, D.traj); this.f.reset({ mode: 'dynamic', seed: semilla, rain: false }); this.cvU = this.cv; this.horaU = this.h; this.t = new THREE.DataTexture(this.f.pixels, W, H); this.t.magFilter = this.t.minFilter = THREE.LinearFilter; this.t.needsUpdate = true; this.u = { value: this.t };
  }
  nube(x, z) { const t = this.h.value, s = THREE.MathUtils.smoothstep; return this.cv.value * s(-x, 128, 200) * s(Math.sin(x * 0.006 + t * 0.021) * Math.sin(z * 0.0075 - t * 0.013 + 1) + 0.35 * Math.sin((x + z) * 0.0031 + t * 0.009), 0.12, 0.6); } // chaparrones de Ciudad Vieja: la misma cuenta que hace el piso
  tick(t) { this.h.value = t; if (this.f.advance(t)) { this.t.needsUpdate = true; return true; } return false; }
  lluvia(p) { const x = p.x / E + OX, z = p.z / E + OZ; return x < X || x > X + W * step || z < Z || z > Z + H * step ? this.nube(x, z) : this.f.sample(x, z); }
  // moja un material: baja la rugosidad donde hay agua, así refleja el neón
  mojar(m, seco = 1, pulido = 0.14) {
    const yo = this, ant = m.onBeforeCompile, k = m.customProgramCacheKey(), u = this.u;
    m.onBeforeCompile = function (s, r) { ant.call(this, s, r); s.uniforms.mojado = u; s.uniforms.esCV = yo.cvU; s.uniforms.hora = yo.horaU; s.vertexShader = 'varying vec3 vMj;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nvMj=(modelMatrix*vec4(transformed,1.)).xyz;'); s.fragmentShader = 'varying vec3 vMj;uniform sampler2D mojado;uniform float esCV,hora;\n' + s.fragmentShader.replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      { vec2 q=(vMj.xz/${E}+vec2(${OX - X}.,${OZ - Z}.))/vec2(${W * step}.,${H * step}.);float en=step(0.,q.x)*step(q.x,1.)*step(0.,q.y)*step(q.y,1.),mj=texture2D(mojado,q).b*en;if(esCV>.5){vec2 r=vMj.xz/${E}+vec2(${OX}.,${OZ}.);float n=sin(r.x*.006+hora*.021)*sin(r.y*.0075-hora*.013+1.)+.35*sin((r.x+r.y)*.0031+hora*.009);mj=mix(mj,.4+.6*smoothstep(.05,.6,n),smoothstep(128.,200.,-r.x));}
        float ch=smoothstep(.35,.75,.5+.25*sin(vMj.x*.31+sin(vMj.z*.23)*2.)+.25*sin(vMj.z*.37+vMj.x*.11));roughnessFactor=mix(roughnessFactor*${seco.toFixed(2)},mix(.34,${pulido.toFixed(2)},ch),mj);diffuseColor.rgb*=1.-.35*mj; }`); };
    m.customProgramCacheKey = () => k + 'mojado' + pulido; m.needsUpdate = true;
  }
}

function leerTerreno() { // mismos triángulos sueltos que espera el módulo de veredas
  const B = T, n = new DataView(B).getUint32(12, true), g = JSON.parse(new TextDecoder().decode(new Uint8Array(B, 20, n))), off = n + 28, leer = i => { const a = g.accessors[i], v = g.bufferViews[a.bufferView], C = { 5126: Float32Array, 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array }[a.componentType]; return new C(B, off + v.byteOffset, v.byteLength / C.BYTES_PER_ELEMENT); };
  const G = new THREE.Group(); for (const m of g.meshes) { const p = m.primitives[0], pos = leer(p.attributes.POSITION); if (m.name.includes('relieve')) { G.userData.relief = relief(pos, 1); continue; } const a = m.name.includes('aceras'), k = m.name.includes('marcas'); if (!a && !k) continue;
    const c = leer(p.attributes.COLOR_0), I = leer(p.indices), P = new Float32Array(I.length * 3), R = new Uint8Array(I.length * 3); let j = 0; for (const i of I) for (let q = 0; q < 3; q++) { P[j] = pos[i * 3 + q]; R[j++] = c[i * 4 + q]; } const ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.BufferAttribute(P, 3)); ge.setAttribute('color', new THREE.BufferAttribute(R, 3, true));
    const o = new THREE.Mesh(ge, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7 })); o.userData[a ? 'aceras' : 'marks'] = true; G.add(o); }
  return G;
}

export class Calle {
  constructor(def, scene, q, clima, colores) {
    const g = this.g = new THREE.Group(), libre = this.libre = !!def.libre, movil = !q.sombras; this.eco = !q.bloom; this.movil = movil; this.clima = clima; this.cam = new THREE.PerspectiveCamera(); this.cam.matrixAutoUpdate = false; this.fr = new THREE.Frustum(); this.m4 = new THREE.Matrix4(); this.noche = def.amb.noche > 0.5; this.t = 0;
    g.name = 'calle'; g.scale.setScalar(E); g.position.set(-OX * E, -OY * E, -OZ * E); scene.add(g); this.capas = Array.from({ length: 8 }, () => ({ visible: true, children: [] }));
    if (V?.solo) return this.aparte(g, def, movil, scene);
    this.barrios = libre ? districts(D, suelo) : null; this.frentes = installLibertador(g, D, suelo, frontage(D, suelo), this.barrios || undefined); this.aire = atmosphere(g, clima.f);
    this.gente = cast(g, D, suelo, () => {}, movil, false, () => {}); this.taxis = { traj: D.traj.slice(0, 426), length: 850 }; this.bola = new THREE.Sphere();
    if (!libre) { if (def.real === 'cv') this.sobre = new Barrio({ ...V, rutas: [], lineas: [] }, suelo, this.gente); return; }
    const ter = leerTerreno(); this.pav = pavement(D, ter, g); if (V && def.mapas) for (const m of ter.children) { const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i += 3) { const x = (p.getX(i) + p.getX(i + 1) + p.getX(i + 2)) / 3, z = (p.getZ(i) + p.getZ(i + 1) + p.getZ(i + 2)) / 3; if (enCV(x, z)) for (let k = 1; k < 3; k++) p.setXYZ(i + k, p.getX(i), p.getY(i), p.getZ(i)); } } for (const m of ter.children) { this.alumbrar(m.material, def); clima.mojar(m.material); }
    this.kit = installStreet(D, g, this.pav, this.capas); this.contacto = streetContact(D); this.gente.spots.push(...this.kit.crowd); this.vida = cityLife(g, D, suelo, (x, z, h) => this.ocupado(x, z, h), this.pav);
    this.grilla = new Map(); if (V) this.barrio = new Barrio(V, suelo, this.gente); const qm = new Set(V?.quitarMuros); for (const w of D.walls.filter((_, i) => !qm.has(i)).concat(V?.muros || [], D.blocks.map(([l, r, n, f, lo, hi]) => [lo, hi, [[l, n], [r, n], [r, f], [l, f]].map(([s, b]) => [s + 0.079 * b, b - 0.079 * s]), 1]))) { const xs = w[2].map(p => p[0]), zs = w[2].map(p => p[1]); for (let x = Math.floor((Math.min(...xs) - 1) / 16); x <= Math.floor((Math.max(...xs) + 1) / 16); x++) for (let z = Math.floor((Math.min(...zs) - 1) / 16); z <= Math.floor((Math.max(...zs) + 1) / 16); z++) { const k = x * 1000 + z; (this.grilla.get(k) || this.grilla.set(k, []).get(k)).push(w); } }
    this.calles = [...TRAMOS.map(r => [r[0], r[1], r[7]]), ...FRENTES.map(r => [r[0], r[1], 'LIBERTADOR'])].map(([id, e, n]) => { const p = D.walls[id][2], a = p[e], b = p[(e + 1) % p.length]; return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, n]; });
    this.barrera(scene, def);
  }
  aparte(g, def, movil, scene) { // barrio que no toca el Centro: solo su tránsito, su gente y sus muros
    this.aislado = true; this.gente = cast(g, D, suelo, () => {}, movil, false, () => {}); this.gente.spots.length = 0; const nada = { yo: {}, at() { return []; } }; this.vida = { flujo: nada, autos: [], gente: [], yo: null };
    if (!this.libre) { this.sobre = new Barrio(V, suelo, this.gente); return; }
    this.barrio = new Barrio(V, suelo, this.gente, (x, z) => this.alto(x, z)); this.grilla = new Map(); for (const w of V.muros) this.anotar(w); this.barrera(scene, def);
  }
  anotar(w) { const xs = w[2].map(p => p[0]), zs = w[2].map(p => p[1]); for (let x = Math.floor((Math.min(...xs) - 1) / 16); x <= Math.floor((Math.max(...xs) + 1) / 16); x++) for (let z = Math.floor((Math.min(...zs) - 1) / 16); z <= Math.floor((Math.max(...zs) + 1) / 16); z++) { const k = x * 1000 + z; (this.grilla.get(k) || this.grilla.set(k, []).get(k)).push(w); } }
  alumbrar(m, def) { // la vereda recibe el resplandor de vidrieras y carteles
    m.onBeforeCompile = s => { Object.assign(s.uniforms, { cA: { value: new THREE.Color(def.colA) }, cB: { value: new THREE.Color(def.colB) } }); s.vertexShader = 'varying vec3 vL;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvL=position;'); s.fragmentShader = 'varying vec3 vL;uniform vec3 cA,cB;\n' + s.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n{float o=.5+.5*sin(vL.x*.022+sin(vL.z*.017)*2.);totalEmissiveRadiance+=diffuseColor.rgb*(vec3(.10,.11,.17)+mix(mix(cA,vec3(1.,.55,.25),.5),mix(cB,vec3(.35,.45,1.),.4),o)*(.2+.13*cos(vL.x*.39+vL.z*.31)));}'); }; m.customProgramCacheKey = () => 'vereda';
  }
  get autos() { return this.barrio ? this.vida.autos.concat(this.barrio.autos) : this.vida.autos; }
  get peatones() { return this.barrio ? this.vida.gente.concat(this.barrio.gente) : this.vida.gente; }
  mover() { if (this.aislado) return; const f = this.vida.flujo.at(this.t); f.forEach((c, i) => { const p = circuit(D, c.position, 2.85); this.vida.autos[i] = [p[0], p[2], p[3], c.half, p[1]]; }); }
  // viaducto: dos niveles en el mismo lugar. Devuelve [altura del tablero, distancia al eje] o nada
  puente(x, z) { const T = V?.puente; if (!T) return null; const P = T.p; if (!T.c) { T.c = P.reduce((c, p) => [Math.min(c[0], p[0]), Math.max(c[1], p[0]), Math.min(c[2], p[1]), Math.max(c[3], p[1])], [1e9, -1e9, 1e9, -1e9]); } if (x < T.c[0] - 9 || x > T.c[1] + 9 || z < T.c[2] - 9 || z > T.c[3] + 9) return null; let m = 81, r = null; for (let i = 0; i < P.length - 1; i++) { const a = P[i], b = P[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], t = ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz); if ((i === 0 && t < 0) || (i === P.length - 2 && t > 1)) continue; const k = F(t, 0, 1), d = (x - a[0] - dx * k) ** 2 + (z - a[1] - dz * k) ** 2; if (d < m) { m = d; r = [a[2] + (b[2] - a[2]) * k, Math.sqrt(d)]; } } return r; }
  alto(x, z) { const t = this.puente(x, z); return t && t[1] < V.puente.w ? t[0] : suelo(x, z); } // piso para el tránsito que va por arriba
  piso(x, z, y) { if (V?.puente) { const t = this.puente(x, z); if (t && t[1] < V.puente.w + 1 && (y ?? suelo(x, z)) > t[0] - 1.1) return t[0]; } return this.pav && x > 61 && x < 1300 && z > -340 && z < 265 ? this.pav.surface(x, z) : suelo(x, z); }
  ocupado(x, z, h) {
    if (fuera(x, z)) return true;
    if (V?.puente) { const t = this.puente(x, z), w = V.puente.w; if (t) { const [H, d] = t; if (h > H - 0.1) { if (d < w) return false; /* sobre el tablero */ if (d < (H - suelo(x, z) > 1.1 && h < H + 1.6 ? w + 2.2 : w + 0.7) && H - suelo(x, z) > 0.2 && h < H + 1.6) return true; /* baranda */ } else if (d < w + 0.3 && h + 1.6 > H - 1) return true; /* debajo, donde ya no hay altura */ } }
    if (this.kit?.solid(x, z, h)) return true; if (this.contacto?.(x, z, h) || this.barrios?.solid(x, z, h, this.capas)) return true;
    if (this.gente.block(x, z, h, { traffic: true, parks: true })) return true;
    for (const [lo, hi, P, caja] of this.grilla?.get(Math.floor(x / 16) * 1000 + Math.floor(z / 16)) || []) { if (caja ? h < lo || h > hi : h + 0.18 < lo || h - 1.51 > hi) continue; let d = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [a, c] = P[i], [e, k] = P[j], dx = e - a, dz = k - c; if ((c > z) !== (k > z) && x < a + (z - c) * dx / dz) d = !d; const t = F(((x - a) * dx + (z - c) * dz) / (dx * dx + dz * dz || 1), 0, 1); if ((x - a - dx * t) ** 2 + (z - c - dz * t) ** 2 < 0.094) return true; } if (d) return true; }
    return false;
  }
  lugar(x, z) { // nombre de la calle o plaza
    if (enCV(x, z) || (V && z < -331 && x < 62)) { if (!V.solo && Math.abs((x + 440) * 0.92 + (z - 55) * 0.39) < 48 && Math.abs((z - 55) * 0.92 - (x + 440) * 0.39) < 42 && z > 0) return 'Plaza Matriz'; let m = 1e9, n = V.solo ? V.nombre || 'Pocitos' : 'Ciudad Vieja'; for (const c of V.nombres) { const d = (c[0] - x) ** 2 + (c[1] - z) ** 2; if (d < m) { m = d; n = c[2]; } } return n.toLowerCase().replace(/^rbla/, 'rambla').replace(/(^|[ .])\p{L}/gu, c => c.toUpperCase()).replace(/ (De|Del|Y|La) /g, c => c.toLowerCase()); }
    const b = (z + 0.079 * x) / 1.0031; if (x < 8 && x > -205 && Math.abs(b) < 62) return 'Plaza Independencia'; if (x > 352 && x < 462 && b < -12 && b > -105) return 'Plaza Fabini'; if (x > 612 && x < 728 && Math.abs(b) < 48) return 'Plaza Cagancha'; if (x > 0 && x < 1085 && Math.abs(b) < 13) return '18 de Julio'; if (x > 1085 && x < 1210 && b > 8 && b < 60) return 'Explanada municipal';
    let m = 900, n = 'Centro'; for (const c of this.calles) { const d = (c[0] - x) ** 2 + (c[1] - z) ** 2; if (d < m) { m = d; n = c[2]; } } return n === 'Centro' ? n : n.toLowerCase().replace(/(^|[ .])\p{L}/gu, c => c.toUpperCase()).replace(/ (De|Del|Y|La) /g, c => c.toLowerCase());
  }
  barrera(scene, def) { // muro holográfico que marca el perímetro
    const [a, b, c, d] = LIM, P = [], U = [], I = []; let u = 0; const Q = V ? [...BOR, BOR[0]] : [[a, c], [b, c], [b, d], [a, d], [a, c]]; for (let i = 0; i < Q.length - 1; i++) { const [x, z] = Q[i], [X2, Z2] = Q[i + 1], l = Math.hypot(X2 - x, Z2 - z), n = Math.ceil(l / 12); for (let j = 0; j < n; j++) { const o = P.length / 3; if ((V?.calado || []).some(([p, q, r, s, e]) => { const mx = L(x, X2, (j + .5) / n), mz = L(z, Z2, (j + .5) / n), D = (r - p) ** 2 + (s - q) ** 2, h = Math.min(1, Math.max(0, ((mx - p) * (r - p) + (mz - q) * (s - q)) / D)); return Math.hypot(mx - p - h * (r - p), mz - q - h * (s - q)) < e; })) continue; /* donde una fachada real ya cierra el paso */ for (const k of [j / n, (j + 1) / n]) { const px = L(x, X2, k), pz = L(z, Z2, k), y = suelo(px, pz), g = aJuego(px, y, pz); P.push(g.x, g.y - 2, g.z, g.x, g.y + 16, g.z); U.push(u + l * k, 0, u + l * k, 1); } I.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); } u += l; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I);
    this.mb = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, yo: { value: new THREE.Vector3() }, A: { value: new THREE.Color(def.colB) }, B: { value: new THREE.Color('#36d8ff') } }, vertexShader: 'varying vec2 u;varying vec3 w;void main(){u=uv;w=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u;varying vec3 w;uniform float t;uniform vec3 yo,A,B;void main(){float d=distance(w,yo),c=smoothstep(110.,12.,d);vec2 q=vec2(u.x*.5,u.y*9.);float h=step(.5,fract((q.x+abs(fract(q.y)-.5)*1.4)*.5-t*.6));float r=smoothstep(.06,.0,abs(fract(u.y*3.)-.5))+smoothstep(.04,0.,abs(u.y-.97))*2.;float f=pow(clamp(1.-u.y,0.,1.),1.6); /* el borde puede dar u.y>1 y pow de negativo no existe */ vec3 k=mix(B,A,c);gl_FragColor=vec4(max(vec3(0.),k)*(r*.55+h*(.10+.5*c)+.12)*(f+.12)*(.55+c),1.);}' });
    this.muro = new THREE.Mesh(g, this.mb); this.muro.renderOrder = 7; scene.add(this.muro);
  }
  // manejo libre: baja y prepara a todo el elenco durante la carga, para que nadie aparezca con un tirón
  async precargar(rn, scene, cam, rt, paso) {
    const todos = [...GENTE, ...Object.keys(LARGO), ...(this.barrio && V?.solo ? [] : ['pino', 'abedul'])], hay = await this.gente.preload(todos, paso), p = this.camara(cam).position, pose = shuttle(1, 20, 1.2, 1.5), ant = rn.getRenderTarget(), vistas = new Set();
    rn.setRenderTarget(rt); // se compila para el mismo destino en el que después se dibuja
    for (let i = 0; i < hay.length; i += 5) { this.gente.begin(false, this.noche, 0, false); for (const n of hay.slice(i, i + 5)) this.gente.show(n, [p.x, p.y, p.z, 0], 30, pose); try { rn.compile(scene, cam); } catch {} this.g.traverse(o => { for (const m of o.isMesh ? [].concat(o.material) : []) for (const x of [m.map, m.normalMap, m.emissiveMap, m.metalnessMap, m.roughnessMap]) if (x?.image && !vistas.has(x)) { vistas.add(x); rn.initTexture(x); } }); await new Promise(r => setTimeout(r, 0)); }
    this.gente.begin(this.eco, this.noche, 0, false); rn.setRenderTarget(ant);
  }
  camara(cam) { const c = this.cam; c.fov = cam.fov; c.aspect = cam.aspect; c.near = cam.near; c.far = cam.far; c.position.set(cam.position.x / E + OX, cam.position.y / E + OY, cam.position.z / E + OZ); c.quaternion.copy(cam.quaternion); c.projectionMatrix.copy(cam.projectionMatrix); c.matrix.compose(c.position, c.quaternion, c.scale); c.matrixWorld.copy(c.matrix); c.matrixWorldInverse.copy(c.matrix).invert(); c.updateMatrixWorld = () => {}; this.fr.setFromProjectionMatrix(this.m4.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); return c; }
  tick(dt, cam) {
    if (this.aislado) { const t = this.t += dt, c = this.camara(cam), B = this.barrio || this.sobre; this.gente.begin(this.eco, this.noche, t, false); if (this.barrio || !this.eco) B.tick(t, c, this.fr, this.eco, this.barrio ? this.vida.yo : null); else B.volar(t, c, this.fr); if (this.mb) this.mb.uniforms.t.value = t; return; }
    const t = this.t += dt, c = this.camara(cam), camb = this.clima.tick(t); this.aire.update(c, this.noche, true, camb);
    this.frentes(c, this.fr, this.noche, this.eco, true, true, this.movil, this.capas);
    if (this.libre) { this.pav.update(c, this.fr, this.movil, this.eco); this.kit.update(c, this.fr, this.movil, this.eco, true); this.kit.lights(t); this.vida.tick(t, c, { eco: this.eco, night: this.noche, field: this.clima.f, detail: this.gente }); this.barrio?.tick(t, c, this.fr, this.eco, this.vida.yo); this.mb.uniforms.t.value = t; return; }
    // en carrera solo se ven los aerotaxis: el tramo termina antes de que la pista baje de las azoteas
    this.gente.begin(this.eco, this.noche, t, false); if (this.sobre) return this.sobre.volar(t, c, this.fr); const n = 17, l = 2 * (this.taxis.length - 26 + Math.PI * 3.5), v = []; for (let i = 0; i < n; i++) { const p = circuit(this.taxis, 20.2 * t + l * i / n + 61, 3.5); p[1] += 21.6 + 0.31 * Math.sin(t * 1.4 + i); this.bola.center.set(p[0], p[1], p[2]); this.bola.radius = 5; const d = c.position.distanceTo(this.bola.center); if (d < 135 && this.fr.intersectsSphere(this.bola)) v.push([d, p]); } v.sort((a, b) => a[0] - b[0]); for (const [d, p] of v) this.gente.show('aerotaxi', p, d);
  }
}
export { avenue, crossings, D as datosCalle };
export const datos = () => D;
