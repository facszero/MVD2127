// Trazado: spline cerrada con peralte automático. Todo el juego corre en coordenadas de pista (s, d, h).
import * as THREE from 'three';
import { clamp } from './tex.js';

export const HW = 13;                    // semiancho útil de fábrica; cada circuito puede traer el suyo (def.hw)
const V = () => new THREE.Vector3();
const PASO = 3;

export class Track {
  constructor(def) {
    this.def = def; this.hw = def.hw ?? HW; const ex = def.exacto; // exacto: puntos ya medidos, sin correcciones de altura
    const pts = def.p.map(([x, y, z]) => ex ? new THREE.Vector3(x, y, z) : new THREE.Vector3(x, Math.max(y, Math.max(...[[0, 0], [22, 0], [-22, 0], [0, 22], [0, -22]].map(([a, b]) => def.suelo(x + a, z + b)[0])) + 8), z));
    const c = new THREE.CatmullRomCurve3(pts, true, 'centripetal'); c.arcLengthDivisions = Math.max(2400, pts.length * 16);
    const L = c.getLength(), n = this.n = Math.round(L / PASO); this.L = L; this.st = L / n;
    let raw = c.getSpacedPoints(n).slice(0, n);
    const sh = ex ? 0 : Math.round(120 / this.st); raw = raw.slice(sh).concat(raw.slice(0, sh));
    const at = (a, i) => a[((i % n) + n) % n];
    if (!ex) {
    // evita que el terreno muerda la pista, después suaviza alturas
    let ys = raw.map(p => Math.max(p.y, Math.max(def.suelo(p.x, p.z)[0], def.suelo(p.x + 18, p.z)[0], def.suelo(p.x - 18, p.z)[0], def.suelo(p.x, p.z + 18)[0], def.suelo(p.x, p.z - 18)[0]) + 5));
    for (let k = 0; k < 8; k++) ys = ys.map((_, i) => (at(ys, i - 3) + at(ys, i - 1) + ys[i] * 2 + at(ys, i + 1) + at(ys, i + 3)) / 6);
    const ol = def.ola ?? 5, q1 = Math.round(L / 430), q2 = Math.round(L / 190);
    raw.forEach((p, i) => { const a = i / n * 6.28318; p.y = ys[i] + ol * (1 - Math.cos(a * q1)) + ol * 0.32 * Math.sin(a * q2 + 1); });
    }
    this.p = raw; this.t = raw.map((_, i) => V().subVectors(at(raw, i + 1), at(raw, i - 1)).normalize());
    const Y = new THREE.Vector3(0, 1, 0), R0 = this.t.map(t => V().crossVectors(t, Y).normalize());
    let k = this.t.map((_, i) => V().subVectors(at(this.t, i + 1), at(this.t, i - 1)).dot(R0[i]) / (2 * this.st));
    const blur = (a, w) => a.map((_, i) => { let s = 0; for (let j = -w; j <= w; j++) s += at(a, i + j); return s / (2 * w + 1); });
    k = blur(blur(k, 4), 4); this.k = k;
    const bank = blur(blur(k, 9), 7).map(v => clamp(v * 42, -0.5, 0.5));
    this.r = []; this.u = [];
    for (let i = 0; i < n; i++) {
      const u0 = V().crossVectors(R0[i], this.t[i]), c1 = Math.cos(bank[i]), s1 = Math.sin(bank[i]);
      this.r.push(V().copy(R0[i]).multiplyScalar(c1).addScaledVector(u0, -s1)); this.u.push(V().copy(u0).multiplyScalar(c1).addScaledVector(R0[i], s1));
    }
    // hash espacial para despejar edificios
    this.hash = new Map(); raw.forEach((p, i) => { const q = Math.floor(p.x / 60) + ',' + Math.floor(p.z / 60); (this.hash.get(q) || this.hash.set(q, []).get(q)).push(i); });
  }
  idx(s) { const f = (((s / this.st) % this.n) + this.n) % this.n, i = Math.floor(f); return [i, (i + 1) % this.n, f - i]; }
  curv(s) { const [i, j, f] = this.idx(s); return this.k[i] + (this.k[j] - this.k[i]) * f; }
  // marco interpolado: escribe en o = {p,t,r,u}
  frame(s, o) { const [i, j, f] = this.idx(s); o.p.lerpVectors(this.p[i], this.p[j], f); o.t.lerpVectors(this.t[i], this.t[j], f).normalize(); o.r.lerpVectors(this.r[i], this.r[j], f).normalize(); o.u.lerpVectors(this.u[i], this.u[j], f).normalize(); return o; }
  pos(s, d, h, out) { const [i, j, f] = this.idx(s); out.lerpVectors(this.p[i], this.p[j], f); const g = 1 - f; return out.addScaledVector(this.r[i], d * g).addScaledVector(this.r[j], d * f).addScaledVector(this.u[i], h * g).addScaledVector(this.u[j], h * f); }
  // {d: distancia horizontal al eje, y: altura mínima de pista cercana}
  near(x, z, rad) {
    let d = 1e9, y = 1e9; const q = Math.ceil(rad / 60), cx = Math.floor(x / 60), cz = Math.floor(z / 60);
    for (let a = -q; a <= q; a++) for (let b = -q; b <= q; b++) for (const i of this.hash.get(cx + a + ',' + (cz + b)) || []) { const p = this.p[i], e = Math.hypot(p.x - x, p.z - z); if (e < d) d = e; if (e < rad && p.y < y) y = p.y; }
    return { d, y };
  }
  // tira a lo largo de la pista con un perfil [[d,h],...]
  strip(prof, { s0 = 0, s1 = this.L, tile = 27, closed = true, us = null, flip = false } = {}) {
    const n = Math.max(2, Math.round((s1 - s0) / this.st)), P = [], U = [], I = [], v = V(), m = prof.length, rep = closed ? Math.round(this.L / tile) : (s1 - s0) / tile;
    for (let i = 0; i <= n; i++) for (let j = 0; j < m; j++) { this.pos(s0 + (s1 - s0) * i / n, prof[j][0], prof[j][1], v); P.push(v.x, v.y, v.z); U.push(us ? us[j] : j / (m - 1), i / n * rep); }
    for (let i = 0; i < n; i++) for (let j = 0; j < m - 1; j++) { const a = i * m + j, b = a + 1, c = a + m, d = c + 1; flip ? I.push(a, c, b, b, c, d) : I.push(a, b, c, b, d, c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); return g;
  }
}
