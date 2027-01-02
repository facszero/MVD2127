// Ciudad real (circuito Centro): descomprime la maqueta, arma mallas por sector con dos niveles de detalle y suma la capa de neón.
import * as THREE from 'three';
import { prepararCalle, datosCV } from './calle/calle.js';
import { suelo as sueloCentro } from './centro.js';
import { suelo as sueloCV } from './cv.js';
import { suelo as sueloPoc } from './poc.js';
import { suelo as sueloPra } from './pra.js';
import { suelo as sueloTcr } from './tcr.js';
import { suelo as sueloRod } from './rod.js';
import { prepararAlto } from './alto.js';

export const detalle = { k: 1 }, APARTE = { poc: sueloPoc, pra: sueloPra, tcr: sueloTcr, rod: sueloRod }; // barrios que no tocan el Centro: cada uno es un mapa solo
const datos = new Map(); let imgs = null, carteles = null, nica = null; // los barrios comparten el atlas del Centro
const bajar = async (u, f) => { let e; for (let i = 0; i < 3; i++) try { const r = await fetch(u); if (!r.ok) throw new Error('No se pudo bajar ' + u); return await f(r); } catch (x) { e = x; await new Promise(k => setTimeout(k, 400 * (i + 1))); } throw e; };
const imagen = u => bajar(u, async r => createImageBitmap(await r.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }));

// baja y descomprime una sola vez; el archivo guarda diferencias en zigzag con los bytes altos y bajos separados
export async function prepararCiudad(def) {
  if (!def.real) return; const M = def.mapas || [def.real]; await prepararCalle(def.libre, M.includes('cv') ? 'cv' : M.find(m => APARTE[m]) || null); for (const k of datos.keys()) if (!M.includes(k) && (APARTE[k] || APARTE[M[0]])) datos.delete(k); /* los mapas aparte no conviven en memoria */ imgs ||= await Promise.all(['color', 'normal', 'mr', 'luz', 'futuro'].map(k => imagen(`mapa/centro_${k}.webp`)));
  for (const m of M) if (!datos.has(m)) await prepararMapa(m); if (M.includes('pra')) carteles ||= await imagen('mapa/pra_carteles.webp');
  if (M.includes('tcr')) nica ||= await Promise.all(['nic', 'ace', 'goe', 'nicn'].map(k => imagen(`mapa/tcr_${k}.webp`))); // frentes de Nicaragua y de Acevedo Díaz
  if (def.plataforma) await prepararAlto();
}
async function prepararMapa(m) {
  const b = 'mapa/' + m, [J, X] = await Promise.all([bajar(b + '.json', r => r.json()), bajar(b + '2.json', r => r.json())]);
  datos.set(m, { meta: J.meta, vivos: J.vivos, D: await inflar(J.b), X, det: (J.det || []).map(([u, x, z, X, Z, m, P]) => ({ u: b + (P || u) + '.json', en: P && u, caja: [x, z, X, Z], m, k: m ? u.slice(1, -1) : u.slice(1) })) });
}
async function inflar(b) { const z = Uint8Array.from(atob(b), c => c.charCodeAt(0)); return new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()); }
// detalle fino por zonas: se baja al acercarse y queda comprimido en memoria sólo como datos; cada malla se arma recién cuando hace falta
const paq = new Map(), paquete = u => { let p = paq.get(u); if (!p) { paq.set(u, p = bajar(u, x => x.json())); p.catch(() => paq.delete(u)); setTimeout(() => paq.delete(u), 20000); } return p; }; // varias zonas vecinas en un archivo
const traer = d => (d.p ||= (d.en ? paquete(d.u).then(J => J[d.en]) : bajar(d.u, x => x.json())).then(async J => { const D = await inflar(J.b); let k = 0; d.S = new Map(J.meta.map(m => { const o = [m[0] + m[1], { D, m, k }]; k += m[3] * (9 + (m[7] ? 4 : 0)) + m[4] * 3; return o; })); }).catch(e => { console.warn(e); d.p = null; d.no = performance.now() + 8000; }));

function* mallas({ meta, D, k0 = 0 }) {
  let k = k0; const u16 = (n, c) => { const o = new Uint16Array(n * c), a = k, b = k + n * c; k += 2 * n * c; for (let j = 0, q = 0; j < c; j++) { let p = 0; for (let i = 0; i < n; i++, q++) { const z = D[a + q] | (D[b + q] << 8); p = (p + ((z >> 1) ^ -(z & 1))) & 65535; o[i * c + j] = p; } } return o; };
  for (let q0 = 0; q0 < meta.length; q0++) { const [zona, clave, lod, n, m, o, A, uv] = meta[q0];
    const saltar = yield { zona, clave, lod, indice: q0 }; if (saltar) { k += n * (6 + (uv ? 4 : 0) + 3) + m * 3; continue; }
    const q = u16(n, 3), U = uv ? u16(n, 2) : null, P = new Float32Array(n * 3), C = new Uint8Array(n * 3), I = new (n < 65536 ? Uint16Array : Uint32Array)(m);
    for (let i = 0; i < n * 3; i++) P[i] = o[i % 3] + q[i] * A[i % 3] / 65535;
    for (let j = 0; j < 3; j++) { let p = 0; for (let i = 0; i < n; i++) C[i * 3 + j] = p = (p + D[k++]) & 255; }
    for (let i = 0, p = 0; i < m; i++) { const z = D[k + i] | (D[k + m + i] << 8) | (D[k + 2 * m + i] << 16); I[i] = p += (z >>> 1) ^ -(z & 1); } k += m * 3;
    yield { P, U, C, I, n };
  }
}

// una vez en la placa, la copia en memoria sobra (si la placa se reinicia, main.js rearma el mundo)
function vaciar() { this.array = null; }
const soltar = g => { for (const a of [...Object.values(g.attributes), g.index]) a.onUpload(vaciar); };

export function ciudadReal(def, scene, q, kit, up, clima, W = {}) {
  const M = def.mapas || [def.real], a = def.amb, dia = a.noche < 0.4, tx = imgs.map((im, i) => { const t = new THREE.Texture(im); t.flipY = false; t.anisotropy = q.sombras ? 8 : 4; if (i === 0 || i > 2) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; });
  // la luz de la calle sube por las fachadas y se apaga con la altura; el color cambia por tramo
  const calle = (m, base, k, lej = 1) => { m.onBeforeCompile = s => { Object.assign(s.uniforms, { cA: { value: new THREE.Color(def.colA) }, cB: { value: new THREE.Color(def.colB) } }); s.vertexShader = 'attribute float alto;varying float vA;varying vec3 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvA=alto;vW=position;'); s.fragmentShader = 'varying float vA;varying vec3 vW;uniform vec3 cA,cB;\n' + s.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      { float o=.5+.5*sin(vW.x*.017+sin(vW.z*.013)*2.),e=exp(-max(vA,0.)*.075);vec3 c=mix(mix(cA,vec3(1.,.55,.25),.45),mix(cB,vec3(.35,.45,1.),.35),smoothstep(.25,.75,o));
        totalEmissiveRadiance+=diffuseColor.rgb*(vec3(.62,.66,1.)*${base.toFixed(3)}+c*e*${k.toFixed(3)}*(.65+.35*cos(vW.x*.09+vW.z*.07))); }`); }; m.customProgramCacheKey = () => 'calle' + base + k; return m; };
  const edif = calle(new THREE.MeshStandardMaterial({ map: tx[0], normalMap: q.sombras ? tx[1] : null, metalnessMap: tx[2], roughnessMap: tx[2], emissiveMap: tx[3], emissive: '#fff', emissiveIntensity: dia ? 0.12 : 0.5 + a.noche * 1.15, roughness: 1, metalness: dia ? 0.35 : 0.8, color: dia ? '#efece6' : '#a9a5c4', vertexColors: true, side: THREE.DoubleSide, alphaTest: 0.46 }), dia ? 0.03 : 0.12, dia ? 0.05 : 0.85);
  if (APARTE[M[0]]) { const f = edif.onBeforeCompile; edif.onBeforeCompile = s => { f(s); s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\nif(vMapUv.x<.125&&vMapUv.y>.875){if(vColor.b>vColor.g*1.5)diffuseColor.rgb=vec3(1.35,1.5,1.35)*dot(diffuseColor.rgb,vec3(2.2));else diffuseColor.rgb*=vec3(2.2,2.7,2.1);}'); }; edif.customProgramCacheKey = () => 'callepra'; if (M.includes('pra')) edif.metalness *= 0.35; } // el follaje recibe más luz y el jacarandá se pinta violeta
  const piso = calle(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: dia ? 0.9 : 0.42, metalness: dia ? 0 : 0.15, side: THREE.DoubleSide }), dia ? 0.02 : 0.08, dia ? 0.03 : 0.5);
  const br = 0.9 + a.noche * 0.8, fut = { 8: new THREE.MeshBasicMaterial({ map: tx[4], vertexColors: true, side: THREE.DoubleSide, color: new THREE.Color().setScalar(br) }), 9: new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, color: new THREE.Color().setScalar(br * 0.8) }), 10: new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, color: new THREE.Color().setScalar(br * 1.3) }) }, vivos = [], giran = [];
  if (M.includes('pra') || M.includes('tcr') || M.includes('rod')) { piso.roughness = 0.92; piso.metalness = 0; }
  clima.mojar(piso); fut[12] = fut[8]; fut[13] = fut[9]; fut[19] = fut[9]; if (M.includes('rod')) { const m = fut[14] = agua(def, up, 0.05, 0.45); m.color.set('#4f9fb0'); m.emissive.set('#17404e'); m.emissiveIntensity = 1 - a.noche * 0.5; } if (M.includes('pra')) { fut[14] = agua(def, up); fut[16] = cascada(def, up); fut[17] = new THREE.MeshStandardMaterial({ color: '#d6fff0', roughness: 0.08, metalness: 0.1, transparent: true, opacity: 0.3, side: THREE.DoubleSide, depthWrite: false, emissive: '#6fe0a8', emissiveIntensity: dia ? 0.05 : 0.32 }); const t = new THREE.Texture(carteles); t.flipY = false; t.anisotropy = 4; t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; fut[15] = new THREE.MeshBasicMaterial({ map: t, side: THREE.DoubleSide, color: new THREE.Color().setScalar(dia ? 0.95 : 1.05), polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }); } // 11 a 13: árboles y toldos que en carrera ocuparía la pista
  if (q.sombras) edif.normalScale.set(0.55, 0.55);
  // Nicaragua y Acevedo Díaz: un atlas por calle; el canal alfa guarda qué vidrios se encienden de noche y los relieves vienen apilados en un archivo
  const calles = {}; if (M.includes('tcr')) {
    const [A, B, G, R] = nica, T = (im, srgb, y = 0, h = im.height, e = 1) => { let f = im; if (e !== 1 || h !== im.height) { f = document.createElement('canvas'); f.width = im.width * e; f.height = h * e; f.getContext('2d').drawImage(im, 0, y, im.width, h, 0, 0, f.width, f.height); } const t = new THREE.Texture(f); t.flipY = false; t.anisotropy = q.sombras ? 16 : 4; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    for (const [k, im, y] of [['nic', A, 0], ['ace', B, A.height / 2], ['goe', G, (A.height + B.height) / 2]]) {
      const m = calles[k] = calle(new THREE.MeshStandardMaterial({ map: T(im, true, 0, im.height, q.sombras ? 1 : 0.5), normalMap: q.sombras ? T(R, false, y, im.height / 2) : null, roughness: 0.9, metalness: 0, color: dia ? '#efece6' : '#a9a5c4', vertexColors: true, side: THREE.DoubleSide }), dia ? 0.03 : 0.12, dia ? 0.05 : 0.6);
      const f = m.onBeforeCompile; m.onBeforeCompile = s => { f(s); s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\nfloat luzN=clamp((1.-diffuseColor.a)*1.5-.06,0.,1.);diffuseColor.a=1.;').replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vec3(1.,.72,.4)*luzN*(.25+diffuseColor.rgb)*${(a.noche < 0.4 ? 0 : a.noche * 1.5).toFixed(2)};`); }; m.customProgramCacheKey = () => 'nica' + a.noche;
    }
  }
  const armar = ({ P, U, C, I, n }, zona, clave, alt) => {
    const g = new THREE.BufferGeometry();
    const al = new Float32Array(n); for (let i = 0; i < n; i++) al[i] = P[i * 3 + 1] - alt(P[i * 3], P[i * 3 + 2]);
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3, true)); g.setAttribute('alto', new THREE.BufferAttribute(al, 1)); if (U) g.setAttribute('uv', new THREE.BufferAttribute(U, 2, true)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeVertexNormals(); { const N = g.attributes.normal.array, B = new Int8Array(n * 4); for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) B[i * 4 + j] = Math.round(N[i * 3 + j] * 127); g.setAttribute('normal', new THREE.BufferAttribute(B, 4, true)); } g.computeBoundingBox(); g.computeBoundingSphere();
    soltar(g); const m = new THREE.Mesh(g, zona === 7 && calles[clave] ? calles[clave] : U ? edif : piso); m.receiveShadow = true; m.castShadow = q.sombras && zona !== 4 && zona !== 3; m.matrixAutoUpdate = false; m.name = 'real' + zona + clave; scene.add(m);
    return m;
  };
  const grupos = new Map(), lejanas = new Map(), nivel = q.sombras ? 2 : q.bloom ? 1 : 0;
  for (const nm of M) { const d = datos.get(nm), G = mallas(d), hay = new Set(d.meta.filter(m => m[2]).map(m => m[0] + m[1])), alt = APARTE[nm] || (nm === 'cv' ? sueloCV : sueloCentro), quitar = nm === 'centro' && M.includes('cv') ? datosCV().quitar : null, lejos = def.real === 'cv' && nm === 'centro'; // en la carrera de Ciudad Vieja el Centro es fondo
  for (let e = G.next(); !e.done;) {
    const { zona, clave, lod, indice } = e.value, doble = hay.has(zona + clave), fino = !lejos && (nivel === 2 || (nivel === 1 && [0, 5, 6, 7].includes(zona)));
    if (def.libre ? zona === 3 && ['aceras', 'marcas'].includes(clave) : zona > 10 && zona < 14) { e = G.next(true); continue; }
    if ((doble && !lod && !fino) || (nivel === 0 && clave === 'mob') || (def.plataforma === 'arriba' && nivel < 2 && /^v(cordones|marcas)/.test(clave))) { e = G.next(true); continue; }
    const { P, U, C, I, n } = G.next(false).value; e = G.next(); for (const [k, c] of quitar?.[indice] || []) I.fill(0, k * 3, (k + c) * 3);
    if (zona === 18 || zona === 19) { // juegos mecánicos: la pieza viene alrededor de su eje y gira sola
      const v = d.vivos[+clave.slice(1)]; let m; if (zona === 18) { m = armar({ P, U, C, I, n }, zona, clave, v[3] === 't' ? () => 0 : () => alt(v[0], v[2]) - v[1]); m.castShadow = false; m.matrixAutoUpdate = true; m.frustumCulled = v[3] !== 't'; } else { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3, true)); g.setIndex(new THREE.BufferAttribute(I, 1)); m = new THREE.Mesh(g, v[3] === 'f' ? new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: a.noche * 0.55 }) : fut[19]); m.name = 'giro' + clave; scene.add(m); }
      m.position.set(v[0], v[1], v[2]); m.rotation.order = 'YXZ'; m.rotation.y = v[5]; giran.push([m, v, d.X]); continue;
    }
    if (zona > 7 && zona !== 11) { const g = new THREE.BufferGeometry(); // capa 2127: ya viene iluminada
      g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3, true)); if (U) g.setAttribute('uv', new THREE.BufferAttribute(U, 2, true)); g.setIndex(new THREE.BufferAttribute(I, 1)); if (zona === 14 || zona === 17) g.computeVertexNormals(); const m = new THREE.Mesh(g, fut[zona]); m.name = 'futuro' + clave; scene.add(m); if (zona === 10) { m.position.fromArray(d.vivos[vivos.length]); vivos.push(m); } continue;
    }
    const m = armar({ P, U, C, I, n }, zona, clave, alt);
    if (lod === 2) { const z = clave.replace(/^[a-z]+/, ''); (lejanas.get(z) || lejanas.set(z, []).get(z)).push(m); continue; } // volúmenes simples de una zona entera
    const k = zona + clave, o = grupos.get(k) || grupos.set(k, { L: [], box: new THREE.Box3(), clave, zona, borde: nivel < 2 && /^v(cordones|marcas|manzanas2)/.test(clave) /* de lejos no se ven */ }).get(k); o.L[lod] = m; o.box.union(m.geometry.boundingBox);
  } }
  // detalle fino sólo cerca; `detalle` baja solo si el equipo no llega y cada cuadro sube a la placa un sector nuevo como mucho
  const ap = APARTE[M[0]], cerca = nivel === 2 ? (ap ? 150 : 210) : 90, todas = M.flatMap(m => datos.get(m).det), zonas = nivel ? todas.filter(d => !d.m) : [], medias = todas.filter(d => d.m), radio = [480, 680, 900][nivel], dist = (c, p) => Math.hypot(Math.max(c[0] - p.x, 0, p.x - c[2]), Math.max(c[1] - p.z, 0, p.z - c[3])); let cu = 0;
  const fina = o => { for (const d of zonas) { const f = d.S?.get(o.zona + o.clave); if (f) { const G = mallas({ meta: [f.m], D: f.D, k0: f.k }); G.next(); return (o.L[0] = armar(G.next(false).value, o.zona, o.clave, ap)); } } };
  // detalle medio por zonas (mapas grandes): cerca se arma por sectores; lejos vuelve el volumen simple y se libera la memoria
  for (const d of medias) { d.st = 0; d.H = []; d.p = d.S = null; }
  const mirar = (d, on) => { for (const m of lejanas.get(d.k) || []) m.visible = on; };
  const montar = (d, max) => { d.cola ||= [...d.S]; while (max-- > 0 && d.cola.length) { const [k, f] = d.cola.pop(), G = mallas({ meta: [f.m], D: f.D, k0: f.k }); G.next(); const [zona, clave] = f.m, m = armar(G.next(false).value, zona, clave, ap); m.visible = false; d.H.push([k, { L: [null, m], box: m.geometry.boundingBox.clone(), clave, zona }]); } if (d.cola.length) return; for (const [k, o] of d.H) grupos.set(k, o); d.st = 2; d.cola = d.S = null; mirar(d, false); };
  const soltarZona = d => { for (const [k, o] of d.H) { for (const m of o.L) if (m) { scene.remove(m); m.geometry.dispose(); } if (grupos.get(k) === o) grupos.delete(k); } d.H = []; d.st = 0; d.cola = d.S = d.p = null; mirar(d, true); };
  const medio = p => { let max = 2; for (const d of medias) { const s = dist(d.caja, p); if (s < radio) { if (d.st) continue; if (!d.p && !(performance.now() < d.no)) traer(d); else if (d.S && max) { montar(d, max); max = 0; } } else if (s > radio * 1.3 && (d.st || d.H.length)) soltarZona(d); } if (medias.length && cu % 60 === 7) for (const d of zonas) if (d.S && dist(d.caja, p) > cerca + 700) d.S = d.p = null; };
  W.traer = async p => { await Promise.all([...zonas.filter(d => dist(d.caja, p) < cerca), ...medias.filter(d => dist(d.caja, p) < radio)].map(traer)); for (const d of medias) if (d.S && !d.st) montar(d, 1e9); };
  up.push((dt, t, cam) => {
    if (!cam) return; const p = cam.position; cu++; if (medias.length) medio(p); if (zonas.length && cu % 20 === 1) for (const d of zonas) if (!d.p && !(performance.now() < d.no) && dist(d.caja, p) < cerca + 260) traer(d);
    let sube = cu < 4 ? 99 : 1; for (const o of grupos.values()) {
      const s = o.box.distanceToPoint(p); if ((o.clave === 'mob' && s > 320) || (o.borde && s > 420)) { for (const m of o.L) if (m) m.visible = false; continue; }
      const vago = zonas.length && o.L[1] && (nivel === 2 || o.zona === 0); if (!o.L[1] || (!o.L[0] && !vago)) { (o.L[0] || o.L[1]).visible = true; continue; }
      let f = s < cerca * detalle.k * (o.fino ? 1.15 : 1);
      if (f && !o.listo) { if (sube > 0 || s < 12) { if (!o.L[0] && !fina(o)) f = false; else { sube--; o.listo = true; } } else f = false; }
      if (vago && o.listo && s > cerca * 2.2) { scene.remove(o.L[0]); o.L[0].geometry.dispose(); o.L[0] = null; o.listo = false; } // lo que quedó lejos se suelta
      o.fino = f; if (o.L[0]) o.L[0].visible = f; o.L[1].visible = !f;
    }
  });
  // capa 2127: carteles en las fachadas, cornisas encendidas y hologramas sobre las azoteas
  // recorridos (montaña rusa, botes, tranvía): `p` trae posición y vertical a paso parejo; la tabla pasa de tiempo a metros
  const vias = new Map(), A3 = new THREE.Vector3(), B3 = new THREE.Vector3(), C3 = new THREE.Vector3(), M4 = new THREE.Matrix4(), via = (X, i) => { const w = X.vias[i]; let o = vias.get(w); if (o) return o; const n = w.p.length, d = Math.hypot(...[0, 1, 2].map(k => w.p[1][k] - w.p[0][k])), T = [0]; for (let k = 0; k < n; k++) T.push(T[k] + d / w.v[k] + (k === w.pausa ? w.espera : 0)); if (w.vaiven) T[n - 1] = T[n] = Math.max(T[n - 1], 0.1); vias.set(w, o = { ...w, n, d, T, tot: w.vaiven ? 2 * (T[n - 1] + w.espera) : T[n], L: d * n }); return o; };
  const metros = (o, t) => { t %= o.tot; if (o.vaiven) { const m = o.tot / 2; if (t > m) t = Math.max(0, o.tot - t); t = Math.min(t, o.T[o.n - 1]); } let a = 0, b = o.vaiven ? o.n - 1 : o.n; while (b - a > 1) { const m = (a + b) >> 1; o.T[m] <= t ? (a = m) : (b = m); } const e = a === o.pausa ? o.espera : 0; return o.d * (a + Math.min(1, Math.max(0, t - o.T[a] - e) / (o.T[a + 1] - o.T[a] - e || 1))); };
  const enVia = (m, v, X, t) => { const o = via(X, v[6]), vuelta = o.vaiven ? 0 : 1; let s = metros(o, t) + (o.vaiven ? 9 * 1.3 : 0) + v[7]; if (vuelta) s = ((s % o.L) + o.L) % o.L; else s = Math.min(Math.max(s, 0), o.L - o.d * 1.01); const u = s / o.d, i = Math.min(u | 0, o.n - 1), j = vuelta ? (i + 1) % o.n : Math.min(i + 1, o.n - 1), k = u - i, P = o.p[i], Q = o.p[j]; A3.set(Q[0] - P[0], Q[1] - P[1], Q[2] - P[2]).normalize(); B3.set(P[3] + (Q[3] - P[3]) * k, P[4] + (Q[4] - P[4]) * k, P[5] + (Q[5] - P[5]) * k); C3.crossVectors(A3, B3).normalize(); B3.crossVectors(C3, A3); M4.makeBasis(A3, B3, C3); m.quaternion.setFromRotationMatrix(M4); m.position.set(P[0] + (Q[0] - P[0]) * k, P[1] + (Q[1] - P[1]) * k, P[2] + (Q[2] - P[2]) * k); };
  up.push((dt, t) => { for (const [m, v, X] of giran) switch (v[3]) {
    case 'y': case 'f': m.rotation.y = v[5] + t * v[4]; break; case 'p': m.rotation.z = 1.02 * Math.sin(t * v[4]); break; case 't': enVia(m, v, X, t + 40); break;
    case 's': { const f = (t * v[4] * 0.16 + v[7]) % 1; m.position.y = v[1] + v[6] * (f < 0.55 ? THREE.MathUtils.smoothstep(f, 0, 0.55) : f < 0.66 ? 1 : f < 0.78 ? 1 - THREE.MathUtils.smoothstep(f, 0.66, 0.78) * 0.82 : 0.18 * (1 - THREE.MathUtils.smoothstep(f, 0.82, 1))); break; }
    case 'h': { const h = new Date(); m.rotation.z = -Math.PI / 6 * v[4] * (h.getHours() % 12 + h.getMinutes() / 60 + h.getSeconds() / 3600); break; } // la hora real
    default: m.rotation.z = t * v[4]; } });
  const neon = [def.colA, def.colB, '#36d8ff', '#ff4fa0', '#b56bff'];
  up.push((dt, t) => vivos.forEach((m, i) => { if (i === 1) { m.rotation.z = t * 0.36; m.rotation.y = 0.34 * Math.sin(t * 0.55); } else m.rotation.y = t * 0.53; }));
  for (const nm of M) { const d = datos.get(nm);
  for (const [k, x, y, z, s, ry, i] of d.X.carteles) if (k === 'V') for (const g of [ry, ry + Math.PI]) kit.signV(i, x + Math.sin(g) * 0.2, y, z + Math.cos(g) * 0.2, s, g, br); else { kit.signH(i, x, y, z, s, ry, br); if (k === 'T') { const c = Math.cos(ry), n = Math.sin(ry); for (const e of [-0.4, 0.4]) kit.bar('metal', [x + c * s * e, y - s / 4 - 2.2, z - n * s * e], [x + c * s * e, y + s / 4, z - n * s * e], 0.16, '#3a434d'); } }
  for (const [x, y, z, x2, y2, z2, c] of d.X.cornisas) kit.bar('glow', [x, y, z], [x2, y2, z2], 0.17, neon[c], 2.1, 4);
  if (d.X.niebla) bruma(d.X.niebla, def, scene, up, nivel);
  for (const [x, y, z, ry, i] of d.X.holos) kit.quad('holo', x, y, z, 30, 30, [i / 4, 0, (i + 1) / 4, 1], { ry, mul: 0.7 + a.noche * 0.7 }); }
}

// cascadas de las torres jardín: hebras de agua que bajan; u va de lado a lado en 16 m y v de arriba abajo en 64 m
function cascada(def, up) {
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { t: { value: 0 }, c: { value: new THREE.Color('#dff6ff').lerp(new THREE.Color(def.amb.cielo[2]), 0.25) }, b: { value: def.amb.noche < 0.4 ? 1 : 0.85 }, n: { value: new THREE.Color(def.amb.niebla[0]) }, d: { value: def.amb.niebla[1] } },
    vertexShader: 'varying vec2 u;varying float l;void main(){u=vec2(uv.x*16.,uv.y*64.);vec4 p=modelViewMatrix*vec4(position,1.);l=-p.z;gl_Position=projectionMatrix*p;}',
    fragmentShader: 'uniform float t,b,d;uniform vec3 c,n;varying vec2 u;varying float l;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}float r(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y);}void main(){float v=u.y-t*7.5;float a=.55*r(vec2(u.x*5.,v*.35))+.45*r(vec2(u.x*11.,v*.9+3.));float e=smoothstep(.0,.5,u.x);float k=mix(smoothstep(.28,.75,a),.55,smoothstep(120.,500.,l))*.85+.12;float g=exp(-d*d*l*l);gl_FragColor=vec4(mix(n,c*(b*(.55+.6*a)),g),k*e);}' });
  up.push((dt, t) => (m.uniforms.t.value = t % 600)); return m;
}
// arroyo y lago: superficie calma con ondas chicas, sin textura
function agua(def, up, tinte = 0.22, onda = 1) {
  const m = new THREE.MeshStandardMaterial({ color: new THREE.Color('#33504a').lerp(new THREE.Color(def.amb.cielo[1]), tinte), roughness: 0.14 + (1 - onda) * 0.3, metalness: 0.2, side: THREE.DoubleSide }), h = { value: 0 };
  m.onBeforeCompile = s => { s.uniforms.h = h; s.vertexShader = 'varying vec3 vA;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvA=position;'); s.fragmentShader = 'varying vec3 vA;uniform float h;\n' + s.fragmentShader.replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
    { vec2 p=vA.xz;float a=sin(p.x*.9+p.y*.5+h*1.1)+.6*sin(p.x*2.3-p.y*1.7+h*1.7)+.4*sin(p.x*4.9+p.y*5.3-h*2.3),b=cos(p.y*1.1-p.x*.4+h*.9)+.6*sin(p.y*2.7+p.x*1.3-h*1.4)+.4*sin(p.y*5.7-p.x*4.1+h*2.1);normal=normalize(normal+(viewMatrix*vec4(a,0.,b,0.)).xyz*${(0.055 * onda).toFixed(4)}*smoothstep(260.,20.,length(vViewPosition))); }`); }; m.customProgramCacheKey = () => 'arroyo' + onda; up.push((dt, t) => (h.value = t)); return m;
}
// niebla baja: bancos blandos que miran a la cámara y se deshacen al tenerlos encima
function bruma(L, def, scene, up, nivel) {
  if (!nivel) L = L.filter((_, i) => i % 2); const n = L.length, P = new Float32Array(n * 12), U = new Float32Array(n * 8), R = new Float32Array(n * 8), I = new Uint16Array(n * 6);
  L.forEach(([x, y, z, r], i) => { for (let k = 0; k < 4; k++) { P.set([x, y, z], i * 12 + k * 3); U.set([k & 1, k >> 1], i * 8 + k * 2); R.set([r, i * 1.7], i * 8 + k * 2); } I.set([0, 1, 3, 0, 3, 2].map(k => k + i * 4), i * 6); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); g.setAttribute('r', new THREE.BufferAttribute(R, 2)); g.setIndex(new THREE.BufferAttribute(I, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, c: { value: new THREE.Color(def.amb.niebla[0]).lerp(new THREE.Color('#ffffff'), 0.3) }, k: { value: def.amb.noche < 0.4 ? 0.1 : 0.3 } },
    vertexShader: `attribute vec2 r;uniform float t;varying vec2 u;varying float f;void main(){u=uv;vec3 o=position+vec3(sin(t*.05+r.y)*6.,sin(t*.11+r.y*2.)*.5,cos(t*.043+r.y)*6.);vec3 d=cameraPosition-o;float l=length(d.xz);vec2 s=vec2(d.z,-d.x)/max(l,.01);vec2 q=uv-vec2(.5,.32);o.xz+=s*q.x*r.x*2.4;o.y+=q.y*r.x*.62;f=smoothstep(12.,46.,l)*(1.-smoothstep(330.,620.,l));gl_Position=projectionMatrix*viewMatrix*vec4(o,1.);}`,
    fragmentShader: 'uniform vec3 c;uniform float k;varying vec2 u;varying float f;void main(){vec2 q=(u-.5)*2.;float a=1.-smoothstep(0.,1.,length(q));a*=smoothstep(0.,.35,u.y);gl_FragColor=vec4(c,a*a*f*k);}' });
  const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 6; o.name = 'bruma'; scene.add(o); up.push((dt, t) => (m.uniforms.t.value = t));
}
