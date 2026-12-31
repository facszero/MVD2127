// Vida de Ciudad Vieja: tránsito en anillos que no se cruzan y peatones en veredas y peatonales. Datos en calle/cv.json (metros reales).
import { shuttle } from './movimiento.js';
import { carModel } from './transito.js';
import * as THREE from 'three';

export const LARGO = { cohete: 7.3, colossus: 4.52, deportivo: 4.85, carguero: 6.9, desert: 4.92, aerotaxi: 4.7, omnibus: 8.55 }, GENTE = ['sombrero', 'neon', 'n7', 'cy7x', 'shadow', 'centinela', 'inventor', 'viajera', 'ironclad'];
const mod = (x, n) => ((x % n) + n) % n;

export class Barrio {
  constructor(V, suelo, elenco, alto) {
    this.solo = !!V.solo; this.alto = alto; this.puente = V.puente?.ruta; this.vuelo = V.vuelo || 34; this.suelo = suelo; this.elenco = elenco; this.autos = []; this.gente = []; this.bola = new THREE.Sphere(); this.t = null;
    // separación pareja y velocidad propia por anillo: las distancias se cuidan de paragolpes a paragolpes
    let id = 0; this.rutas = V.rutas.map((P, r) => { const n = P.length, S = [0]; for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n]; S.push(S[i] + Math.hypot(b[0] - a[0], b[1] - a[1])); } const L = S[n], q = Math.max(2, Math.round(L / 62)), F = Array.from({ length: q }, (_, i) => { const k = id++, kind = carModel(k * 5 + r); return { k, kind, half: LARGO[kind] / 2, at: L * i / q, v: 7 }; }); return { P, S, L, F, alta: r === this.puente && !!alto, v: (V.solo ? r === V.rutas.length - 1 : r > 8) ? 11 : 6.5 + r % 3 * 0.6 }; });
    this.lineas = V.lineas.map(([x, z, X, Z], i) => { const l = Math.hypot(X - x, Z - z); return { x, z, dx: (X - x) / l, dz: (Z - z) / l, l, cx: (x + X) / 2, cz: (z + Z) / 2, n: l > 42 ? 2 : 1, i }; });
    this.aereo = { P: V.traj, n: 8 }; for (const r of this.rutas) for (const c of r.F) this.autos[c.k] = this.poner(r, c);
  }
  en(r, s) { s = mod(s, r.L); let a = 0, b = r.S.length - 1; while (b - a > 1) { const m = (a + b) >> 1; r.S[m] <= s ? (a = m) : (b = m); } const p = r.P[a], q = r.P[(a + 1) % r.P.length], k = (s - r.S[a]) / (r.S[a + 1] - r.S[a] || 1); return [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k]; }
  poner(r, c) { const a = this.en(r, c.at - c.half * 0.6), b = this.en(r, c.at + c.half * 0.6), x = (a[0] + b[0]) / 2, z = (a[1] + b[1]) / 2; return [x, z, Math.atan2(b[1] - a[1], b[0] - a[0]), c.half, (r.alta ? this.alto(x, z) : this.suelo(x, z)) + 0.3]; }
  mover(dt, yo) {
    for (const r of this.rutas) for (let i = 0; i < r.F.length; i++) {
      const c = r.F[i], n = r.F[(i + 1) % r.F.length]; let g = mod(n.at - c.at, r.L) - c.half - n.half - 2; if (r.F.length < 2) g = 1e3;
      if (yo && Math.abs(this.autos[c.k][4] - yo.y) < 3) { const A = this.autos[c.k], dx = yo.x - A[0], dz = yo.z - A[1], co = Math.cos(A[2]), si = Math.sin(A[2]), a = dx * co + dz * si, b = Math.abs(dz * co - dx * si); if (a > 0 && a < 30 && b < yo.w + 1.9) g = Math.min(g, a - c.half - yo.l - 3); }
      const v = Math.min(r.v, Math.sqrt(Math.max(0, g) * 5)); c.v += Math.max(-6 * dt, Math.min(2.4 * dt, v - c.v)); if (g <= 0) c.v = 0; c.at = mod(c.at + c.v * dt, r.L);
    }
    for (const r of this.rutas) for (const c of r.F) this.autos[c.k] = this.poner(r, c);
  }
  tick(t, cam, fr, eco, yo) {
    const dt = this.t === null ? 0 : Math.min(0.1, Math.max(0, t - this.t)); this.t = t; const px = cam.position.x, pz = cam.position.z, L = []; if (!this.solo && px > 60) { this.gente = []; return; } this.mover(dt, yo);
    const ver = (n, p, r, lim, pose) => { this.bola.center.set(p[0], p[1], p[2]); this.bola.radius = r; const d = cam.position.distanceTo(this.bola.center); if (d < lim && fr.intersectsSphere(this.bola)) L.push([d, n, p, pose]); return d; };
    for (const r of this.rutas) for (const c of r.F) { const A = this.autos[c.k]; if (Math.abs(A[0] - px) < 140 && Math.abs(A[1] - pz) < 140) ver(c.kind, [A[0], A[4] + 0.04 * Math.sin(t * 2 + c.k), A[1], A[2]], 5, eco ? 90 : 135); }
    this.gente = []; const lim = eco ? 40 : 62; for (const l of this.lineas) {
      if (Math.abs(l.cx - px) > lim + l.l / 2 || Math.abs(l.cz - pz) > lim + l.l / 2) continue;
      for (let k = 0; k < l.n; k++) { const id = l.i * 3 + k, w = l.l / l.n, st = shuttle(t + id * 5.327, w - 1.2, 1.1 + (id % 5) * 0.07, 1.3 + id % 5 * 0.4), s = k * w + 0.6 + st.along, p = [l.x + l.dx * s, 0, l.z + l.dz * s, Math.atan2(l.dz, l.dx) + st.heading]; p[1] = this.suelo(p[0], p[2]) - 0.1;
        if (yo && Math.abs(p[1] - yo.y) < 3) { const dx = p[0] - yo.x, dz = p[2] - yo.z, a = dx * yo.c + dz * yo.s, b = dz * yo.c - dx * yo.s, m = yo.l + 1.1 - Math.abs(a), w2 = yo.w + 0.55 * Math.min(1, m / 1.1); if (m > 0 && Math.abs(b) < w2) { const d = (b < 0 ? -w2 : w2) - b; p[0] -= yo.s * d; p[2] += yo.c * d; } }
        const d = ver(GENTE[(l.i * 5 + k * 2) % 9], p, 2, lim, st); if (d < 60) this.gente.push({ p, dist: d }); } }
    L.sort((a, b) => a[0] - b[0]); for (const [d, n, p, pose] of L) this.elenco.show(n, p, d, pose);
    this.volar(t, cam, fr);
  }
  volar(t, cam, fr) { // aerotaxis sobre Sarandí, ida y vuelta en dos carriles
    const { P, n } = this.aereo, l = (P.length - 2) * 2; for (let i = 0; i < n; i++) { const s = mod(t * 17 + i * 2 * l / n, 2 * l), ida = s < l, k = Math.min(P.length - 1.01, (ida ? s : 2 * l - s) / 2), a = P[k | 0], b = P[(k | 0) + 1], u = k % 1, g = Math.atan2(b[1] - a[1], b[0] - a[0]) + (ida ? 0 : Math.PI), x = a[0] + (b[0] - a[0]) * u - Math.sin(g) * 4, z = a[1] + (b[1] - a[1]) * u + Math.cos(g) * 4, y = this.suelo(x, z) + this.vuelo + 0.4 * Math.sin(t * 1.3 + i); this.bola.center.set(x, y, z); this.bola.radius = 5; const d = cam.position.distanceTo(this.bola.center); if (d < 135 && fr.intersectsSphere(this.bola)) this.elenco.show('aerotaxi', [x, y, z, g], d); }
  }
}
