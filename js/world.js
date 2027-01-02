// Arma el mundo de un circuito: cielo, terreno, río, manzanas, hitos, pista, tránsito aéreo.
import * as THREE from 'three';
import { Kit } from './kit.js';
import { Track } from './track.js';
import { ciudadReal, APARTE } from './ciudad.js';
import { Calle, Clima } from './calle/calle.js';
import { LM } from './landmarks.js';
import { plataforma, entorno, RUTA as RUTA_ALTO } from './alto.js';
import * as X from './tex.js';
const { rng, clamp, lerp, smooth } = X;

let T; // texturas compartidas entre circuitos
function shared() {
  return T ||= { fac: Object.fromEntries(['apto', 'vidrio', 'antiguo', 'ladrillo', 'cyber'].map((k, i) => [k, X.facade(k, 40 + i)])), plaster: X.plaster(), sign: X.signAtlas(), holo: X.holoAtlas(), block: X.cityBlock(), grass: X.grass(), sand: X.sand(), wn: X.waterNormal(), pads: X.pads(), dot: X.glowDot(), sky: X.skyline(77) };
}
export function skyMaterial(a) {
  const c = h => new THREE.Color(h);
  return new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, toneMapped: false,
    uniforms: { A: { value: c(a.cielo[0]) }, B: { value: c(a.cielo[1]) }, C: { value: c(a.cielo[2]) }, N: { value: c(a.nubes) }, S: { value: c(a.solCol) }, d: { value: new THREE.Vector3(...a.sol).normalize() }, cub: { value: a.cub }, est: { value: a.estrellas }, noc: { value: a.noche }, t: { value: 0 } },
    vertexShader: 'varying vec3 v;void main(){v=normalize(position);vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
    fragmentShader: `varying vec3 v;uniform vec3 A,B,C,N,S,d;uniform float cub,est,t,noc;
    float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
    float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
    float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.07+3.1;a*=.5;}return s;}
    void main(){vec3 r=normalize(v);float y=max(r.y,0.);vec3 c=mix(C,B,smoothstep(0.,.22,y));c=mix(c,A,smoothstep(.14,.75,y));
    float s=max(dot(r,d),0.);c+=S*(pow(s,6.)*.16+pow(s,60.)*.35)*(1.-noc*.4)+S*smoothstep(.9993,.9997,s)*mix(6.,1.6,step(.95,noc));
    if(est>0.){vec2 q=floor(r.xz/(r.y+.35)*230.);float k=h(q);c+=vec3(.8,.9,1.)*step(.9965,k)*h(q+7.)*est*smoothstep(.05,.4,y);}
    if(r.y>.015){vec2 p=r.xz/(r.y+.16)*1.7+t*.012;float f=fb(p),g=fb(p+d.xz*.22);float m=smoothstep(1.-cub-.12,1.-cub+.3,f)*smoothstep(.015,.14,r.y);vec3 nn=mix(N*.55,N*1.12,smoothstep(-.12,.16,f-g))+S*pow(s,8.)*.35;c=mix(c,nn,m*.88);}
    gl_FragColor=vec4(c,1.);}` });
}

export function buildWorld(def, renderer, q) {
  const S = shared(), a = def.amb, r = rng(def.id.length * 97 + def.p.length), scene = new THREE.Scene(), track = new Track(def), HW = track.hw, an = HW / 13, real = !!def.real, up = [];
  const W = { scene, track, def, up, noche: a.noche };
  scene.fog = new THREE.FogExp2(a.niebla[0], a.niebla[1]);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(1000, 32, 20), skyMaterial(a)); sky.frustumCulled = false; sky.renderOrder = -10; scene.add(sky); up.push((dt, t) => (sky.material.uniforms.t.value = t));
  { const es = new THREE.Scene(), m = new THREE.Mesh(sky.geometry, skyMaterial(a)); es.add(m); const suelo = new THREE.Mesh(new THREE.CircleGeometry(900, 24), new THREE.MeshBasicMaterial({ color: new THREE.Color(a.niebla[0]).multiplyScalar(0.35) })); suelo.rotation.x = -Math.PI / 2; suelo.position.y = -60; es.add(suelo); if (a.noche > 0.4) for (let i = 0; i < 10; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(40, 260, 40), new THREE.MeshBasicMaterial({ color: new THREE.Color(i % 2 ? def.colA : def.colB).multiplyScalar(2.2 * a.noche) })); b.position.set(Math.cos(i * 0.63) * 600, 40, Math.sin(i * 0.63) * 600); es.add(b); } const pm = new THREE.PMREMGenerator(renderer), rt = pm.fromScene(es, 0.01, 1, 3000); scene.environment = rt.texture; scene.environmentIntensity = 0.55 + 0.35 * (1 - a.noche); W.env = rt; pm.dispose(); }
  scene.add(new THREE.HemisphereLight(new THREE.Color(a.cielo[1]).lerp(new THREE.Color('#fff'), 0.35), '#4a4a50', a.amb * (0.9 + 0.8 * a.noche)));
  const sun = W.sun = new THREE.DirectionalLight(a.solCol, a.luz); W.sunDir = new THREE.Vector3(...a.sol).normalize(); sun.position.copy(W.sunDir).multiplyScalar(300); scene.add(sun, sun.target);
  if (q.sombras) { sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); const c = sun.shadow.camera; c.left = c.bottom = -130; c.right = c.top = 130; c.near = 10; c.far = 700; sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.5; }

  const em = 0.25 + a.noche * 1.7, M = {
    stone: new THREE.MeshStandardMaterial({ vertexColors: true, map: S.plaster, roughness: 0.88 }), metal: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.45, metalness: 0.35, side: THREE.DoubleSide }), chrome: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.2, metalness: 1 }),
    glass: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.1, metalness: 0.5, emissive: '#ffcf90', emissiveIntensity: 0.25 + a.noche * 0.5 }), agua: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.05, metalness: 0.6 }), pasto: new THREE.MeshStandardMaterial({ vertexColors: true, map: S.grass, roughness: 1 }), hoja: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95 }), ladr: new THREE.MeshStandardMaterial({ vertexColors: true, map: S.plaster, roughness: 0.9 }), tela: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8, side: THREE.DoubleSide }),
    glow: new THREE.MeshBasicMaterial({ vertexColors: true }), sign: new THREE.MeshBasicMaterial({ vertexColors: true, map: S.sign, side: THREE.DoubleSide }), holo: new THREE.MeshBasicMaterial({ vertexColors: true, map: S.holo, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }), haz: new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.06 + a.noche * 0.08, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }),
  };
  for (const k in S.fac) M[k] = new THREE.MeshStandardMaterial({ vertexColors: true, ...S.fac[k], emissive: '#fff', emissiveIntensity: em, roughness: k === 'vidrio' ? 0.16 : 0.8, metalness: k === 'vidrio' ? 0.65 : k === 'cyber' ? 0.35 : 0.02 });
  const foco = (m, f) => { m.onBeforeCompile = sh => { sh.uniforms.foco = { value: f }; sh.fragmentShader = 'uniform float foco;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb * foco;'); }; m.customProgramCacheKey = () => 'foco'; return m; };
  const ML = {}; for (const k in M) { ML[k] = M[k]; if (M[k].isMeshStandardMaterial) { ML[k] = foco(M[k].clone(), 0.05 + a.noche * 0.42); foco(M[k], 0.03 + a.noche * 0.1); } }
  W.mats = M;
  const kl = new Kit(), kit = new Kit(), alt = (x, z) => def.suelo(x, z)[0];

  /* hitos */
  const occ = [];
  for (const [n, x, z, ry, s] of real ? [] : def.lm) {
    const piso = n === 'barco' || n === 'velas' ? 1 : Math.max(alt(x, z), n === 'puenteAmericas' ? 0 : 1.5), nr = track.near(x, z, 60);
    kl.at(x, piso, z, ry, s, k => LM[n](k, track, (nr.y < 1e8 ? nr.y - piso : 20) / s, { piso: piso / s, r }));
    occ.push([x, z, { estadio: 165, aeropuerto: 215, skylineBahia: 0, panamericano: 95, terminal: 80, rosedal: 100, hotelCarrasco: 85, refineria: 130, gruas: 85, montana: 75, parqueHotel: 75, intendencia: 72, legislativo: 78, wtc: 85, castillito: 40, columnaPaz: 14, obelisco: 34, cruz: 16, bandera: 16, artigas: 18, letras: 66, puenteAmericas: 40 }[n] ?? 48 * s]);
  }
  const libre = (x, z, rad) => occ.every(o => Math.hypot(o[0] - x, o[1] - z) > o[2] + rad);

  kl.build(ML, scene);

  /* terreno: celdas de 18 m con material por zona */
  const N = 132, C = 18, O = -N * C / 2, geos = { ciudad: [], parque: [], arena: [], plaza: [] }, H = new Float32Array((N + 1) * (N + 1)), Z = [];
  for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const [h, z] = def.suelo(O + i * C, O + j * C); H[j * (N + 1) + i] = h; Z[j * (N + 1) + i] = z; }
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const o = j * (N + 1) + i; if (real || Math.max(H[o], H[o + 1], H[o + N + 1], H[o + N + 2]) < -4) continue; geos[Z[o]].push(o, o + N + 1, o + 1, o + 1, o + N + 1, o + N + 2); }
  const P = new Float32Array(H.length * 3), U = { ciudad: new Float32Array(H.length * 2), parque: new Float32Array(H.length * 2) };
  for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const o = j * (N + 1) + i, x = O + i * C, z = O + j * C; P.set([x, H[o], z], o * 3); U.ciudad.set([x / 90, -z / 90], o * 2); U.parque.set([x / 14, z / 14], o * 2); }
  const pa = new THREE.BufferAttribute(P, 3), mt = { ciudad: new THREE.MeshStandardMaterial({ ...S.block, emissive: '#fff', emissiveIntensity: 0.15 + a.noche * 1.25, roughness: a.lluvia ? 0.35 : 0.9, metalness: a.lluvia ? 0.3 : 0 }), parque: new THREE.MeshStandardMaterial({ map: S.grass, roughness: 1, color: '#a9c088' }), arena: new THREE.MeshStandardMaterial({ map: S.sand, roughness: 1 }), plaza: new THREE.MeshStandardMaterial({ map: S.plaster, roughness: 0.8, color: '#b9b4a6' }) };
  for (const k in geos) { if (!geos[k].length) continue; const g = new THREE.BufferGeometry(); g.setAttribute('position', pa); g.setAttribute('uv', new THREE.BufferAttribute(k === 'ciudad' ? U.ciudad : U.parque, 2)); g.setIndex(geos[k]); g.computeVertexNormals(); const m = new THREE.Mesh(g, mt[k]); m.receiveShadow = true; scene.add(m); }
  { // Río de la Plata
    const wn = S.wn.clone(); wn.needsUpdate = true; wn.repeat.set(160, 160); const g = new THREE.PlaneGeometry(6000, 6000), m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: new THREE.Color(a.noche > 0.8 ? '#0d1a26' : '#5b6f62').lerp(new THREE.Color(a.cielo[1]), 0.25), roughness: 0.12, metalness: 0.55, normalMap: wn, normalScale: new THREE.Vector2(0.55, 0.55) })); m.rotation.x = -Math.PI / 2; if (def.medio) { m.position.set(def.medio[0], 0, def.medio[1]); m.scale.setScalar(1.6); wn.repeat.set(256, 256); } scene.add(m); up.push((dt, t) => wn.offset.set(t * 0.02, t * 0.013));
  }
  if (!real) { // horizonte urbano (solo del lado de tierra)
    const Pp = [], Uu = [], I = [], R = 1500, n = 72; for (let i = 0; i < n; i++) { const t0 = i / n * 6.2832, t1 = (i + 1) / n * 6.2832, tm = (t0 + t1) / 2; if (alt(Math.cos(tm) * 1150, Math.sin(tm) * 1150) < 0) continue; const o = Pp.length / 3; for (const [t, y, u, v] of [[t0, 0, i, 0], [t1, 0, i + 1, 0], [t1, 150, i + 1, 1], [t0, 150, i, 1]]) { Pp.push(Math.cos(t) * R, y, Math.sin(t) * R); Uu.push(u * 6 / n, v); } I.push(o, o + 2, o + 1, o, o + 3, o + 2); }
    if (I.length) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(Pp, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(Uu, 2)); g.setIndex(I); g.computeVertexNormals(); scene.add(new THREE.Mesh(g, new THREE.MeshLambertMaterial({ ...S.sky, color: new THREE.Color(a.niebla[0]).multiplyScalar(0.55), emissive: '#fff', emissiveIntensity: 0.3 + a.noche * 2.2, alphaTest: 0.5, side: THREE.DoubleSide }))); }
  }

  /* manzanas de 90 m */
  const EST = { antiguo: [['antiguo', 6], ['apto', 1], ['cyber', 2], ['ladrillo', 1]], mixto: [['antiguo', 2], ['apto', 4], ['vidrio', 2], ['cyber', 2], ['ladrillo', 1]], apto: [['apto', 7], ['vidrio', 2], ['cyber', 1], ['ladrillo', 1]], casas: [['antiguo', 3], ['ladrillo', 2], ['apto', 2]] }[def.estilo], tot = EST.reduce((s, e) => s + e[1], 0);
  const TINT = { antiguo: ['#e9dcc0', '#d8c4b0', '#cfd3c4', '#e2cdb8', '#c9b7a8'], apto: ['#f2efe8', '#d9d4ca', '#e6d9c6', '#cfd6d8', '#e9e2d0'], vidrio: ['#bcd8e4', '#9fc2d0', '#cfe2e2'], ladrillo: ['#e0a890', '#d49478', '#eabfa6'], cyber: ['#c9d3dc', '#aeb9c6', '#d6cbd6'] }, neon = [def.colA, def.colB, '#ffffff', '#36d8ff', '#ff4fa0'], dens = q.densidad;
  let nb = 0;
  if (real) { W.clima = APARTE[def.real] ? { mojar() {}, tick: () => false, lluvia: () => 0 } : new Clima((Math.random() * 1e6) | 0, (def.mapas || []).includes('cv')); /* en Pocitos y el Prado no llueve */ ciudadReal(def, scene, q, kit, up, W.clima, W); W.calle = new Calle(def, scene, q, W.clima); up.push((dt, t, cam) => W.calle.tick(dt, cam)); }
  else for (let bx = -12; bx < 12; bx++) for (let bz = -12; bz < 12; bz++) {
    const cx = bx * 90 + 45, cz = bz * 90 + 45, dn = track.near(cx, cz, 420).d; if (dn > 400 * dens) continue;
    const n = def.estilo === 'casas' ? 3 : r() < 0.35 ? 3 : 2, L = 70 / n;
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      if (n === 3 && i === 1 && j === 1) continue; // corazón de manzana
      const x = cx - 35 + L * (i + 0.5), z = cz - 35 + L * (j + 0.5), [h0, zn] = def.suelo(x, z); if (zn !== 'ciudad' || h0 < 1.6 || r() < 0.07) continue;
      const w = L * (0.8 + r() * 0.18), d = L * (0.8 + r() * 0.18), rad = Math.hypot(w, d) / 2; if (!libre(x, z, rad)) continue;
      let h = Math.max(4, def.altura(x, z, r())); const nr = track.near(x, z, 60), cl = nr.d - rad - HW - 9;
      if (cl < 0) { h = Math.min(h, nr.y - h0 - 5); if (h < 4) continue; }
      let e = r() * tot, k = EST[0][0]; for (const [t, p] of EST) { if ((e -= p) <= 0) { k = t; break; } }
      if (h > 48 && k === 'antiguo') k = 'cyber'; const tn = TINT[k], col = tn[(r() * tn.length) | 0], off = (r() * 8) | 0; nb++;
      const cyb = h > 26 && r() < 0.45, casa = def.estilo === 'casas' && h < 9;
      if (casa) { kit.bld(k, x, h0 - 1, z, w * 0.8, h * 0.6 + 1, d * 0.8, col, { off }); if (r() < 0.6) { const g = new THREE.CylinderGeometry(0.01, 0.7072, 1, 4); g.rotateY(Math.PI / 4); kit.add('stone', g, x, h0 + h * 0.6 + 1.7, z, { sx: w * 0.88, sy: 3.4, sz: d * 0.88, col: '#b5573c' }); } else if (r() < 0.5) kit.bar('glow', [x - w * 0.4, h0 + h * 0.6 + 0.9, z + d * 0.41], [x + w * 0.4, h0 + h * 0.6 + 0.9, z + d * 0.41], 0.09, neon[(r() * 5) | 0], 1.6); continue; }
      kit.bld(k, x, h0 - 1, z, w, h * (cyb ? 0.72 : 1) + 1, d, col, { off, roof: cyb ? '#4b535c' : '#8b8478' });
      if (cyb) { const w2 = w * 0.72, d2 = d * 0.72, y1 = h0 + h * 0.72; kit.bld('cyber', x, y1, z, w2, h * 0.42, d2, '#c4ced8', { off, dark: 0.8, roof: '#39424c' }); const nc = neon[(r() * 5) | 0], ys = y1 + 0.9; for (const s of [1, -1]) { kit.bar('glow', [x - w / 2, ys, z + s * d / 2], [x + w / 2, ys, z + s * d / 2], 0.16, nc, 2.2); kit.bar('glow', [x + s * w / 2, ys, z - d / 2], [x + s * w / 2, ys, z + d / 2], 0.16, nc, 2.2); } if (r() < 0.6) kit.bar('glow', [x + w2 / 2, y1, z + d2 / 2], [x + w2 / 2, y1 + h * 0.42, z + d2 / 2], 0.16, nc, 2.2); }
      const yt = h0 + h * (cyb ? 1.14 : 1); // azotea: tanque de agua, sala de máquinas, antenas, aire
      if (h > 9) { kit.box('stone', x + w * 0.1, yt, z - d * 0.1, 5, 3.2, 4.4, '#a8a296'); if (r() < 0.6) kit.cyl('stone', x - w * 0.15, yt + 0.4, z + d * 0.12, 1.5, 1.5, 2.4, '#5d7c93', 8); if (r() < 0.4) { kit.cyl('metal', x, yt, z, 0.16, 0.08, 7 + r() * 9, '#99a', 5); kit.ball('glow', x, yt + 9, z, 0.24, '#ff2a2a', { mul: 4 }); } for (let q = 0; q < 2; q++) if (r() < 0.6) kit.box('metal', x + (r() - 0.5) * w * 0.6, yt + 0.5, z + (r() - 0.5) * d * 0.6, 2, 1.4, 2, '#c5c9cc'); }
      if (h > 14 && nr.d < 150 && r() < 0.42) { // cartel mirando hacia la pista
        let b = null, bd = 1e9; for (let i = 0; i < track.n; i += 6) { const p = track.p[i], e = Math.hypot(p.x - x, p.z - z); if (e < bd) { bd = e; b = p; } } const dx = b.x - x, dz = b.z - z, Xd = Math.abs(dx) > Math.abs(dz), sx = Math.sign(dx), sz = Math.sign(dz);
        if (r() < 0.5) { const hs = Math.min(20, h * 0.6); kit.signV((r() * 8) | 0, x + (Xd ? sx * (w / 2 + 0.6) : 0), h0 + h * 0.4, z + (Xd ? 0 : sz * (d / 2 + 0.6)), hs, Xd ? sx * Math.PI / 2 : sz > 0 ? 0 : Math.PI, 0.9 + a.noche * 0.9); }
        else { const ws = Math.min(w * 0.9, 20); kit.signH((r() * 16) | 0, x + (Xd ? sx * w * 0.42 : 0), yt + ws / 4 + 1.4, z + (Xd ? 0 : sz * d * 0.42), ws, Xd ? sx * Math.PI / 2 : sz > 0 ? 0 : Math.PI, 0.9 + a.noche * 0.8); }
      }
    }
  }

  // terminal flotante: recorrido en Tres Cruces Alto; en Tres Cruces se la ve desde abajo
  if (def.plataforma === 'arriba') { plataforma(def, scene, q, up, track, false); entorno(def, scene, q, up, S.block); }
  else if (def.plataforma) plataforma(def, scene, q, up, new Track({ exacto: true, hw: 9.5, p: RUTA_ALTO, colA: '#3fe6ee', colB: '#ff4b3e' }), true);

  /* pista */ 
  const kp = def.libre ? new Kit() : kit; // en manejo libre la pista se calcula pero no se dibuja
  const claro = a.noche < 0.4, fl = X.trackFloor(def.colA, def.colB, claro), wl = X.trackWall(def.colA, claro), wr = X.trackWall(def.colB, claro), tm = 0.7 + a.noche * 0.9;
  const mk = (t, o = {}) => { for (const k of ['map', 'emissiveMap', 'orm']) if (t[k]) { t[k].rotation = o.rot || 0; } return t; };
  const mF = new THREE.MeshStandardMaterial({ map: fl.map, emissiveMap: fl.emissiveMap, roughnessMap: fl.orm, metalnessMap: fl.orm, emissive: '#fff', emissiveIntensity: tm, roughness: a.lluvia ? 0.55 : 1, metalness: 1 });
  const add = (g, m, sh = true) => { const o = new THREE.Mesh(g, m); o.receiveShadow = sh; o.castShadow = sh; if (!def.libre) scene.add(o); return o; };
  add(track.strip([[-HW, 0], [-HW / 2, 0], [0, 0], [HW / 2, 0], [HW, 0]]), mF);
  if (W.clima) W.clima.mojar(mF, 1, 0.22);
  const wallM = t => { for (const m of [t.map, t.emissiveMap]) { m.rotation = Math.PI / 2; m.center.set(0, 0); } return new THREE.MeshStandardMaterial({ ...t, emissive: '#fff', emissiveIntensity: tm * 1.3, roughness: 0.5, metalness: 0.4, side: THREE.DoubleSide }); };
  add(track.strip([[-HW, 0], [-HW - 0.7, 1.2], [-HW - 2, 2.2]], { flip: true, tile: 16 }), wallM(wl)); add(track.strip([[HW, 0], [HW + 0.7, 1.2], [HW + 2, 2.2]], { tile: 16 }), wallM(wr));
  const conc = new THREE.MeshStandardMaterial({ color: claro ? '#c4cacd' : '#6a737d', map: S.plaster, roughness: 0.75, side: THREE.DoubleSide });
  add(track.strip([[-HW - 2, 2.2], [-HW - 3, 2.2], [-HW - 3, -0.6], [-HW + 3, -2.6], [HW - 3, -2.6], [HW + 3, -0.6], [HW + 3, 2.2], [HW + 2, 2.2]], { tile: 5, us: [0, 0.2, 0.8, 2, 6, 7.2, 7.8, 8] }), conc);
  const neonM = c => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(claro ? 1.7 : 2.4), side: THREE.DoubleSide });
  add(track.strip([[-HW - 2.05, 2.24], [-HW - 2.5, 2.27]]), neonM(def.colA), false); add(track.strip([[HW + 2.05, 2.24], [HW + 2.5, 2.27]]), neonM(def.colB), false); add(track.strip([[-HW - 3.05, 0.2], [-HW - 3.05, 0.6]]), neonM(def.colB), false); add(track.strip([[HW + 3.05, 0.2], [HW + 3.05, 0.6]]), neonM(def.colA), false);
  // pilares, farolas, chevrones, publicidad de baranda
  const v = new THREE.Vector3(), F = { p: new THREE.Vector3(), t: new THREE.Vector3(), r: new THREE.Vector3(), u: new THREE.Vector3() }, yaw = s => { track.frame(s, F); return Math.atan2(F.t.x, F.t.z); };
  const cols = '#8b9299'; if (def.plataforma !== 'arriba') for (let s = 20; s < track.L; s += 54) { track.pos(s, 0, 0, v); const g = Math.max(alt(v.x, v.z), -3), top = v.y - 2.4; if (top - g < 3) continue; let ok = true; for (let i = 0; i < track.n; i += 3) { const p = track.p[i]; if (p.y < v.y - 9 && Math.hypot(p.x - v.x, p.z - v.z) < 24) ok = false; } if (!ok) continue; const ry = yaw(s); kp.at(v.x, 0, v.z, ry, 1, () => { kp.box('stone', 0, g, 0, 3.4, top - g - 2, 4.6, cols); kp.ext('stone', 0, top - 4, 0, [[-1.7, 0], [1.7, 0], [10, 4], [-10, 4]], 3.4, cols); kp.box('glow', 0, g + (top - g) * 0.35, 2.36, 0.4, (top - g) * 0.4, 0.1, def.colA, { mul: 2 }); kp.box('glow', 0, g + (top - g) * 0.35, -2.36, 0.4, (top - g) * 0.4, 0.1, def.colB, { mul: 2 }); }); }
  const chm = [def.colA, def.colB].map(c => { const t = X.chevron(c); return new THREE.MeshBasicMaterial({ map: t, side: THREE.DoubleSide, color: new THREE.Color(1, 1, 1).multiplyScalar(claro ? 1.1 : 1.5) }); });
  { let s0 = null; const TH = 0.0062, segs = []; for (let s = 0; s <= track.L; s += 6) { const k = track.curv(s), sg = Math.abs(k) > TH ? Math.sign(k) : 0; if (s0 && s0[1] !== sg) { if (s - s0[0] > 24) segs.push([s0[0], s, s0[1]]); s0 = null; } if (!s0 && sg) s0 = [s, sg]; } W.curvas = segs; for (const [x0, x1, sg] of segs) { const D = -sg; const g = track.strip([[D * (HW + 2.3), 2.5], [D * (HW + 2.9), 5.6]], { s0: x0, s1: x1, tile: 9, closed: false }); const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getY(i), u.getX(i)); add(g, chm[sg > 0 ? 0 : 1], false); } }
  for (let s = 60, i = 0; s < track.L; s += 108, i++) { if (Math.abs(track.curv(s)) > 0.009) continue; const sd = i % 2 ? 1 : -1, ry = yaw(s); track.pos(s, sd * (HW + 2.6), 2, v); kp.at(v.x, v.y, v.z, ry, 1, () => { const x = -sd; kp.bar('metal', [0, 0, 0], [0, 9, 0], 0.22, '#49525c'); kp.bar('metal', [0, 9, 0], [-x * 5, 11, 0], 0.2, '#49525c'); kp.box('glow', -x * 4.6, 10.7, 0, 3.4, 0.16, 0.7, '#fff2dc', { mul: 1.6 + a.noche }); if (i % 3 === 0) kp.signH((i * 5) % 16, x * 4, 5.4, 0, 9, Math.PI, 1 + a.noche * 0.5); }); }
  // pórtico de largada
  { const ry = yaw(0); track.pos(0, 0, 0, v); kp.at(v.x, v.y, v.z, ry, an, () => { for (const x of [-18, 18]) { kp.box('metal', x, -6, 0, 3, 24, 4, '#2d343d'); kp.box('glow', x * 0.915, 0, 0, 0.12, 16, 2.4, x < 0 ? def.colA : def.colB, { mul: 2 }); } kp.box('metal', 0, 14, 0, 39, 7, 3, '#2d343d'); kp.signH(8, 0, 17.5, -1.7, 12.5, Math.PI, 1.8); kp.signH(8, 0, 17.5, 1.7, 12.5, 0, 1.8); for (const x of [-11.4, 11.4]) { kp.signH(12, x, 17.5, -1.7, 9.6, Math.PI, 1.3); kp.signH(7, x, 17.5, 1.7, 9.6, 0, 1.3); } }); const g = track.strip([[-HW, 0.07], [HW, 0.07]], { s0: -3, s1: 3, closed: false, tile: 6 }), [c, cg] = X.canvas(256, 64, '#111'); cg.fillStyle = '#f2f2ee'; for (let i = 0; i < 16; i++) for (let j = 0; j < 4; j++) if ((i + j) % 2) cg.fillRect(i * 16, j * 16, 16, 16); add(g, new THREE.MeshStandardMaterial({ map: X.tex(c), roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -2 }), false).castShadow = false; }
  // tribunas flotantes en la recta
  if (!real) for (const sd of [1, -1]) for (let i = 0; i < 4; i++) { const s = -70 + i * 46 + (i > 1 ? 30 : 0), ry = yaw(s); track.pos(s, sd * (HW + 9), 0, v); if (!libre(v.x, v.z, 4)) continue; kp.at(v.x, v.y + 1, v.z, ry + (sd > 0 ? Math.PI / 2 : -Math.PI / 2), 1, () => { const f = 1; for (let q = 0; q < 6; q++) { kp.box('stone', 0, q * 1.3, -q * 1.7 * f, 40, 1.3, 1.8, '#7d858d'); for (let m = 0; m < 38; m++) if (r() < 0.8) kp.box('hoja', -19 + m, q * 1.3 + 1.3, -q * 1.7, 0.55, 1.2 + r() * 0.3, 0.5, ['#e8e6de', '#d1433f', '#3f7fc4', '#f0c14a', '#2b323a', '#6fb58c'][(r() * 6) | 0]); } kp.box('metal', 0, 14, -6, 42, 0.5, 13, '#d9dee2', { rx: 0.12 }); kp.box('glow', 0, 13.5, 0.4, 42, 0.25, 0.25, sd > 0 ? def.colB : def.colA, { mul: 2.4 }); for (const x of [-19, 0, 19]) kp.bar('metal', [x, 6, -10], [x, 14, -10], 0.3, '#556'); }); }
  if (def.tunel) { // túnel de costillas y vidrio
    const [t0, t1] = def.tunel.map(f => f * track.L), prof = []; for (let i = 0; i <= 12; i++) { const an = Math.PI * i / 12; prof.push([-Math.cos(an) * 16.5, 1.5 + Math.sin(an) * 13]); }
    const g = track.strip(prof, { s0: t0, s1: t1, tile: 12, closed: false }), [c, cg] = X.canvas(512, 256, '#1a232c'), [c2, h] = X.canvas(512, 256, '#000'); for (let i = 0; i < 8; i++) { cg.fillStyle = '#39454f'; cg.fillRect(i * 64, 0, 7, 256); cg.fillStyle = i % 2 ? '#273340' : '#2f4152'; cg.fillRect(i * 64 + 14, 40, 44, 180); } cg.fillStyle = '#4b5964'; cg.fillRect(0, 0, 512, 22); h.fillStyle = def.colB; h.fillRect(0, 26, 512, 6); h.fillStyle = '#cfefff'; for (const x of [130, 254, 378]) h.fillRect(x, 60, 5, 150); add(g, new THREE.MeshStandardMaterial({ map: X.tex(c), emissiveMap: X.tex(c2), emissive: '#fff', emissiveIntensity: 1.8, roughness: 0.35, metalness: 0.6, side: THREE.DoubleSide }));
  }
  // pads
  W.boost = []; W.items = []; { const L = track.L, nB = Math.round(L / 330); for (let i = 0; i < nB; i++) { const s = 180 + i * (L - 200) / nB, k = track.curv(s + 25); W.boost.push([s, an * clamp(k * 900, -7.5, 7.5) || an * (i % 2 ? 6 : -6)]); } for (let i = 0; i < Math.round(L / 520); i++) { const s = 330 + i * (L - 380) / Math.round(L / 520); for (const d of [-8, 0, 8]) W.items.push([s, d * an]); }
    const pm = new THREE.MeshBasicMaterial({ map: S.pads, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, color: new THREE.Color(1.5, 1.5, 1.5) }), put = (s, d, w, l, u0) => { const g = track.strip([[d - w, 0.09], [d + w, 0.09]], { s0: s - l, s1: s + l, closed: false, tile: l * 2 }), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setX(i, u0 + u.getX(i) * 0.5); const m = add(g, pm, false); m.castShadow = false; m.renderOrder = 2; }; for (const [s, d] of W.boost) put(s, d, 3.1, 7, 0); for (const [s, d] of W.items) put(s, d, 2.4, 3, 0.5); }

  // hologramas grandes sobre la ciudad
  if (!real) for (let i = 0; i < 5; i++) { const s = track.L * (i + 0.6) / 5, sd = i % 2 ? 1 : -1, ry = yaw(s); track.pos(s, sd * 62, 0, v); const y = Math.max(v.y + 34, alt(v.x, v.z) + 60); kit.quad('holo', v.x, y, v.z, 36, 36, [(i % 4) / 4, 0, (i % 4 + 1) / 4, 1], { ry: ry + Math.PI, mul: 0.7 + a.noche * 0.9 }); }
  // pasto y árboles
  kit.build(M, scene); up.push((dt, t) => (M.holo.opacity = 0.78 + Math.sin(t * 21) * 0.05 + (Math.sin(t * 1.7) > 0.97 ? -0.4 : 0)));
  const arbol = (n, tipo) => { if (!n) return; const kt = new Kit(), rr = rng(9); if (tipo === 'p') { for (let i = 0; i < 6; i++) kt.cyl('a', Math.sin(i * 0.2) * 0.25, i * 1.6, 0, 0.34 - i * 0.02, 0.32 - i * 0.02, 1.65, i % 2 ? '#8c7759' : '#7a6649', 6); for (let i = 0; i < 13; i++) { const an = i * 2.4, up1 = i % 3 * 0.5; kt.at(0.24, 9.5, 0, an, 1, () => { kt.ext('a', 0, 0, 0, [[0, 0], [1.6, 0.9 + up1], [3.2, 0.5 + up1], [4.3, -1.2 + up1], [2.8, 0.1 + up1], [1.4, 0.4 + up1]], 0.5, i % 2 ? '#5c8b43' : '#4b7638'); }); } }
    else { kt.cyl('a', 0, 0, 0, 0.42, 0.25, 4, '#6a5a48', 6); for (let i = 0; i < 6; i++) { const g = new THREE.IcosahedronGeometry(1.9 + rr() * 0.9, q.sombras ? 1 : 0), p = g.attributes.position; for (let j = 0; j < p.count; j++) { const m = 0.86 + Math.abs(Math.sin(p.getX(j) * 5 + p.getY(j) * 7 + p.getZ(j) * 3)) * 0.24; p.setXYZ(j, p.getX(j) * m, p.getY(j) * m, p.getZ(j) * m); } g.computeVertexNormals(); const an = i * 1.05, R = i ? 1.7 : 0; kt.add('a', g, Math.cos(an) * R, 5.4 + rr() * 1.7 + (i ? 0 : 1.6), Math.sin(an) * R, { col: ['#6d9a4a', '#5b8540', '#7ba656'][i % 3] }); } }
    const im = new THREE.InstancedMesh(kt.geometry('a'), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95 }), n), m = new THREE.Matrix4(), qn = new THREE.Quaternion(), sc = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), cc = new THREE.Color(); let c = 0;
    for (let i = 0; i < n * 14 && c < n; i++) { const s = r() * track.L, sd = r() < 0.5 ? 1 : -1; track.pos(s, sd * (HW + 10 + r() * r() * 190), 0, v); const [h, zn] = def.suelo(v.x, v.z); if (h < 1.7 || (tipo === 'p' ? zn !== 'arena' && !(zn === 'ciudad' && def.palmeras) : zn !== 'parque' && !(zn === 'ciudad' && def.estilo === 'casas' && r() < 0.5)) || !libre(v.x, v.z, 2)) continue; const nr = track.near(v.x, v.z, 60); let e = 0.9 + r() * 1.1; if (nr.d < HW + 9 || (nr.d < HW + 16 && h + 9 * e > nr.y)) continue; m.compose(v.set(v.x, h - 0.2, v.z), qn.setFromAxisAngle(Y, r() * 6.28), sc.setScalar(e * 1.15)); im.setMatrixAt(c, m); im.setColorAt(c++, cc.setHSL(0.24 + r() * 0.08, 0.15, 0.75 + r() * 0.25)); } im.count = c; im.castShadow = true; im.computeBoundingSphere(); scene.add(im); };
  arbol(real ? 0 : Math.round((def.arboles || 60) * dens), 'o'); arbol(Math.round((def.palmeras ?? (def.id === 'pocitos' || def.id === 'parque-rodo' ? 60 : 0)) * dens), 'p');
  { // tránsito aéreo
    const n = Math.round(150 * dens), g = new THREE.BoxGeometry(1, 0.6, 1), im = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial({ fog: true }), n * 2), L = [], m = new THREE.Matrix4(), c = new THREE.Color(); for (let i = 0; i < n; i++) { const ln = i % 6; L.push({ o: (r() - 0.5) * 2200, l: ln, y: (def.trafico || 72) + ln * 13 + r() * 5, x: (ln - 2.5) * 210 + (r() - 0.5) * 12, v: (ln % 2 ? 1 : -1) * (38 + r() * 20) }); im.setColorAt(i * 2, c.set('#ff4a3a').multiplyScalar(2.2)); im.setColorAt(i * 2 + 1, c.set('#eaf6ff').multiplyScalar(2.2)); } im.frustumCulled = false; if (def.medio) im.position.set(def.medio[0], 0, def.medio[1]); scene.add(im);
    up.push((dt) => { for (let i = 0; i < n; i++) { const o = L[i]; o.o += o.v * dt; if (Math.abs(o.o) > 1100) o.o = -Math.sign(o.v) * 1100; const h = o.l % 2, s = Math.sign(o.v); for (let j = 0; j < 2; j++) { const q = o.o + (j ? s * 1.6 : -s * 1.6); m.makeScale(h ? 1.6 : 2.2, 1, h ? 2.2 : 1.6); m.setPosition(h ? o.x : q, o.y, h ? q : o.x); im.setMatrixAt(i * 2 + j, m); } } im.instanceMatrix.needsUpdate = true; });
  }
  if (a.lluvia || W.clima) { const n = 1400, B = 70, p = new Float32Array(n * 6), b = []; for (let i = 0; i < n; i++) b.push([r() * B, r() * B, r() * B]); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); const l = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: '#a9c8ff', transparent: true, opacity: 0.28, fog: false })); l.frustumCulled = false; scene.add(l); up.push((dt, t, cam, vel) => { if (W.clima) { const k = W.clima.lluvia(cam.position); l.visible = k > 0.03; if (!l.visible) return; l.material.opacity = 0.36 * k; } const c = cam.position, w = (x, o) => ((x - o) % B + B) % B - B / 2; for (let i = 0; i < n; i++) { const q = b[i], x = w(q[0], c.x) + c.x, y = w(q[1] - t * 46, c.y) + c.y, z = w(q[2], c.z) + c.z; p.set([x, y, z, x - vel.x * 0.012, y + 1.3 - vel.y * 0.012, z - vel.z * 0.012], i * 6); } g.attributes.position.needsUpdate = true; }); }
  W.nb = nb;
  W.dispose = () => { const keep = new Set(); const walk = o => { for (const x of Object.values(o)) x?.isTexture ? keep.add(x) : x && typeof x === 'object' && walk(x); }; walk(S); scene.traverse(o => { if (o.userData.keep) return; o.geometry?.dispose(); if (o.material) for (const m of [].concat(o.material)) { for (const x of Object.values(m)) if (x?.isTexture && !keep.has(x)) x.dispose(); m.dispose(); } }); W.env.dispose(); };
  return W;
}
