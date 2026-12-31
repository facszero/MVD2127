// Manejo libre por el Centro: física de calle, choques y minimapa. Cumple la misma interfaz que Race para reusar cámara, tablero y efectos.
import * as THREE from 'three';
import { ESCALA } from './vehicles.js';
import { E, OX, OY, OZ, LIM, aJuego, avenue, datos, datosCV, enCV, fuera } from './calle/calle.js';
import { clamp, lerp } from './tex.js';

const CL = [{ id: 'paseo', nombre: 'Paseo', v: 30 }, { id: 'expreso', nombre: 'Expreso', v: 42 }, { id: 'pampero', nombre: 'Pampero', v: 56 }], Y = new THREE.Vector3(0, 1, 0);

export class Libre {
  constructor(W, { clase = 1, pilotos, desde }) {
    const p = pilotos.find(x => x.yo), v = p.v, st = v.st; this.W = W; this.calle = W.calle; this.modo = 'libre'; this.desde = desde; this.C = CL[clase]; this.vueltas = 1; this.cuenta = 0; this.t = 0; this.ev = []; this.pr = []; this.lib = 20;
    this.yo = { i: 0, p, st, yo: true, hl: v.L * ESCALA / 2, hw: v.W * ESCALA / 2, dist: 0, d: 0, h: 0, a: 0, v: 0, steer: 0, brk: 0, vmax: this.C.v * (0.94 + 0.09 * st[0]), acc: 13 + 13 * st[1], turn: 1.35 + 0.5 * st[2], sh: 100, item: 'turbo', bT: 0, sT: 0, stun: 0, giro: 0, off: 0, lap: 1, lapT0: 0, laps: [], fin: 0, pos: 1, alt: 0, vAlt: 0 }; this.R = this.orden = [this.yo];
    this.pos = new THREE.Vector3(); this.f = new THREE.Vector3(); this.fc = new THREE.Vector3(); this.r = new THREE.Vector3(); this.rc = new THREE.Vector3(); this.u = Y.clone(); this.recarga = 0; this.nac = 0; this.inicio();
    // "pista" que acompaña al vehículo: adelante y atrás siguen el rumbo suavizado de la cámara
    const S = this; this.track = { L: 1e9, hw: 1e9, frame(s, o) { o.p.copy(S.pos); o.t.copy(S.f); o.r.copy(S.r); o.u.copy(S.u); return o; }, pos(s, d, h, o) { let k = s - S.yo.dist; if (k < 0) k = Math.max(k, -S.lib); const c = Math.abs(k) > 0.01; return o.copy(S.pos).addScaledVector(c ? S.fc : S.f, k).addScaledVector(c ? S.rc : S.r, d).addScaledVector(S.u, h); } };
  }
  inicio() { // sale por la mano derecha, a la altura del Salvo; si hay algo encima busca el hueco siguiente
    this.calle.mover(); const V = datosCV(), i0 = V?.salidas?.[this.desde === 'pue' ? 1 : 0] ?? 40; if (V && (V.solo || (this.x === undefined ? this.desde === 'cv' : enCV(this.x, this.z)))) { for (let i = V.solo ? i0 : 86; i < (V.solo ? i0 + 160 : 200); i += 2) { const [x, z] = V.traj[i], [X, Z] = V.traj[i + 1]; this.x = x; this.z = z; this.yaw = this.yc = Math.atan2(Z - z, X - x); if (!this.choca(x, z, this.yaw)) break; } this.yo.v = this.yo.a = 0; return this.ubicar(1); }
    for (let s = 24; s < 1000; s += 4) { const [x, , z, a] = avenue(datos(), s, 2.9); this.x = x; this.z = z; this.yaw = this.yc = a; if (!this.choca(x, z, a) && this.calle.autos.every(A => Math.cos(A[2] - a) < 0 || Math.hypot(A[0] - x, A[1] - z) > 15)) break; } this.yo.v = this.yo.a = 0; this.ubicar(1);
  }
  puntos(x, z, a) { const c = Math.cos(a), s = Math.sin(a), l = this.yo.hl / E, w = this.yo.hw / E, P = []; for (const [i, j] of [[1, 1], [1, 0], [1, -1], [0.5, 1], [0.5, -1], [0, 1], [0, -1], [-0.5, 1], [-0.5, -1], [-1, 1], [-1, 0], [-1, -1]]) P.push([x + c * l * i - s * w * j, z + s * l * i + c * w * j, i]); return P; }
  choca(x, z, a) { for (const [p, q, i] of this.puntos(x, z, a)) if (this.calle.ocupado(p, q, this.calle.piso(p, q) + 1)) return [p, q, i]; return null; }
  auto(x, z, a) { // vehículos del tránsito, como fila de círculos
    const c = Math.cos(a), s = Math.sin(a), l = this.yo.hl / E, w = this.yo.hw / E; for (const A of this.calle.autos) { if (!A) continue; const dx = A[0] - x, dz = A[1] - z; if (dx * dx + dz * dz > (l + A[3] + 2) ** 2) continue; const cc = Math.cos(A[2]), ss = Math.sin(A[2]); for (const i of [-1, 0, 1]) for (const j of [-1, 0, 1]) { const px = x + c * i * (l - w) - (A[0] + cc * j * (A[3] - 1)), pz = z + s * i * (l - w) - (A[1] + ss * j * (A[3] - 1)), d = Math.hypot(px, pz); if (d < w + 1.05) return [px / (d || 1), pz / (d || 1), w + 1.05 - d]; } } return null;
  }
  ubicar(k) { const c = Math.cos(this.yaw), s = Math.sin(this.yaw), l = this.yo.hl / E * 0.8, P = this.calle, a = P.piso(this.x + c * l, this.z + s * l), b = P.piso(this.x - c * l, this.z - s * l), m = P.piso(this.x, this.z), y = Math.max((a + b) / 2, m); this.y = this.y === undefined || k === 1 ? y : lerp(this.y, y, k); this.inc = lerp(this.inc || 0, (a - b) / (2 * l), k); aJuego(this.x, this.y, this.z, this.pos); this.f.set(c, this.inc, s).normalize(); this.r.crossVectors(this.f, Y).normalize(); this.u.crossVectors(this.r, this.f); this.fc.set(Math.cos(this.yc), this.inc, Math.sin(this.yc)).normalize(); this.rc.crossVectors(this.fc, Y).normalize(); }
  step(dt, inp) {
    const y = this.yo, C = this.calle; if (inp?.usar) this.pide = 1; if (inp?.absorber) this.vuelve = 1; if ((this.par = !this.par)) return; dt *= 2; this.t += dt; // la calle se calcula a 60 por segundo
    inp ||= { steer: 0, brk: 0, gas: 0, freno: 0 }; if (this.vuelve) { this.vuelve = 0; this.inicio(); this.ev.push(['volver', y]); }
    if (this.pide && this.recarga <= 0) { y.bT = 1.5; this.recarga = 6; y.item = null; this.ev.push(['turbo', y]); } this.pide = 0; if (this.recarga > 0 && (this.recarga -= dt) <= 0) y.item = 'turbo'; if (y.bT > 0) y.bT -= dt;
    y.steer += (inp.steer - y.steer) * Math.min(1, dt * 8); y.brk += (inp.brk - y.brk) * Math.min(1, dt * 8);
    const vm = y.vmax * (y.bT > 0 ? 1.35 : 1); if (inp.freno) y.v = y.v > 0.4 ? Math.max(0, y.v - 46 * dt) : Math.max(-9, y.v - 14 * dt); else if (inp.gas) y.v += y.v < 0 ? 40 * dt : y.v < vm ? y.acc * (y.bT > 0 ? 2 : 1) * (1 - (y.v / vm) ** 2) * inp.gas * dt : -(y.v - vm) * 1.5 * dt; else y.v -= y.v * 0.7 * dt; if (Math.abs(y.brk) > 0.05) y.v *= 1 - Math.abs(y.brk) * 0.5 * dt;
    // freno automático: nadie atropella a nadie
    const c = Math.cos(this.yaw), s = Math.sin(this.yaw); this.peaton = false; if (y.v > 0) for (const g of C.peatones) { const dx = g.p[0] - this.x, dz = g.p[2] - this.z, a = dx * c + dz * s - y.hl / E, b = Math.abs(dz * c - dx * s); if (a > -y.hl / E * 2 && a < 26 && b < y.hw / E + 0.75 && Math.abs(g.p[1] - this.y) < 3) { const q = Math.sqrt(2 * 30 * Math.max(0, a - 1.3) * E); if (y.v > q) { y.v = q; this.peaton = true; } } } if (this.peaton && this.t > this.nac) { this.nac = this.t + 3; this.ev.push(['peaton', y]); }
    const gi = (y.steer * y.turn + y.brk * 0.75) * clamp(y.v / 9, -1, 1) * (1 - 0.42 * clamp(y.v / 60, 0, 1)), yaw = this.yaw + gi * dt; y.h = lerp(y.h, clamp(gi * 0.1 * clamp(y.v / 25, 0, 1), -0.3, 0.3), Math.min(1, dt * 5)); const m = y.v * dt / E; let nx = this.x + Math.cos(yaw) * m, nz = this.z + Math.sin(yaw) * m, g = null;
    if (!this.choca(nx, nz, yaw)) this.yaw = yaw; // camino libre: una sola consulta
    else { if (this.choca(this.x, this.z, this.yaw)) this.salir(); if (!this.choca(this.x, this.z, yaw)) this.yaw = yaw; nx = this.x + Math.cos(this.yaw) * m; nz = this.z + Math.sin(this.yaw) * m; g = this.choca(nx, nz, this.yaw); }
    if (!g) { this.x = nx; this.z = nz; } else { // resbala contra la pared
      const v0 = Math.abs(y.v); let ok = false; for (const [k, l] of [[nx, this.z], [this.x, nz]]) if (!ok && Math.hypot(k - this.x, l - this.z) > Math.abs(m) * 0.35 && !this.choca(k, l, this.yaw)) { this.x = k; this.z = l; ok = true; } y.v *= ok ? 1 - 2.2 * dt : -0.12; if (v0 > 7 && this.t > (this.gol || 0)) { this.gol = this.t + 0.35; const li = fuera(g[0], g[1]); this.ev.push([li ? 'limite' : 'pared', y, { p: aJuego(g[0], this.y + 0.9, g[1]), f: ok ? 0.15 : clamp(v0 / 45, 0.2, 1) }]); } }
    const A = this.auto(this.x, this.z, this.yaw); if (A) { const px = this.x + A[0] * A[2], pz = this.z + A[1] * A[2]; if (!this.choca(px, pz, this.yaw)) { this.x = px; this.z = pz; } const k = A[0] * Math.cos(this.yaw) + A[1] * Math.sin(this.yaw); if (y.v * k < 0) y.v *= 1 - Math.min(0.9, Math.abs(k)); if (this.t > (this.toc || 0)) { this.toc = this.t + 0.4; this.ev.push(['choque', y]); } }
    const D = datos(), fl = C.vida.flujo, sx = (this.x - 0.079 * this.z) / 1.006241, bz = Math.abs(this.z + 0.079 * this.x) < 9 && this.x > 10 && this.x < 1078 ? this.z + 0.079 * this.x : null; const n = D.length - 26, ar = Math.PI * 2.85; C.mb.uniforms.yo.value.copy(this.pos); C.vida.yo = { x: this.x, z: this.z, y: this.y, c: Math.cos(this.yaw), s: Math.sin(this.yaw), l: y.hl / E, w: y.hw / E }; fl.yo.half = y.hl / E; fl.yo.at = bz === null || Math.abs(Math.abs(bz) - 2.85) > 1 + y.hw / E ? null : bz > 0 ? sx - 13 : 2 * n + ar - (sx - 13);
    let dy = this.yaw - this.yc; this.yc += dy * Math.min(1, dt * 5.5); y.dist += y.v * dt; y.alt = 0.12 * Math.abs(y.v) / 40; this.ubicar(Math.min(1, dt * 12));
    if ((this.k = (this.k || 0) + 1) % 6 === 0) { let l = 1.5; const cc = Math.cos(this.yc), ss = Math.sin(this.yc); for (; l < 15; l += 0.6) if (this.calle.ocupado(this.x - cc * l, this.z - ss * l, this.y + 3.4)) break; const q = Math.max(3.5, (l - 1) * E); this.lib = lerp(this.lib, q, q < this.lib ? 0.3 : 0.1); }
  }
  salir() { for (let r = 0.3; r < 9; r += 0.4) for (let i = 0; i < 16; i++) { const x = this.x + Math.cos(i * 0.3927) * r, z = this.z + Math.sin(i * 0.3927) * r; if (!this.choca(x, z, this.yaw)) { this.x = x; this.z = z; return; } } this.inicio(); }
  ia() { return null; }
}

// Minimapa: plano de manzanas con el rumbo hacia arriba
let plano = null, deQue = null; const PX = 1;
export function minimapa(c, L) {
  const k = Math.min(2, devicePixelRatio || 1), w = Math.round(c.clientWidth * k), h = Math.round(c.clientHeight * k); if (!w) return; if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
  if (deQue !== datosCV()) { plano = null; deQue = datosCV(); }
  if (!plano) { plano = document.createElement('canvas'); plano.width = (LIM[1] - LIM[0]) * PX; plano.height = (LIM[3] - LIM[2]) * PX; const g = plano.getContext('2d'); g.fillStyle = '#0d2029'; g.fillRect(0, 0, plano.width, plano.height); g.fillStyle = '#1f4f5e'; g.strokeStyle = '#3f8b9c'; g.lineWidth = 0.45; const V = datosCV(), qm = new Set(V?.quitarMuros); for (const [, , P] of (V?.solo ? [] : datos().walls).filter((_, i) => !qm.has(i)).concat(V?.muros || [])) { g.beginPath(); P.forEach(([x, z], i) => g[i ? 'lineTo' : 'moveTo']((x - LIM[0]) * PX, (z - LIM[2]) * PX)); g.closePath(); g.fill(); g.stroke(); } g.strokeStyle = '#ff4fa0'; g.lineWidth = 6; g.lineWidth = 4; g.beginPath(); for (const [x, z] of V ? V.borde : [[LIM[0], LIM[2]], [LIM[1], LIM[2]], [LIM[1], LIM[3]], [LIM[0], LIM[3]]]) g.lineTo((x - LIM[0]) * PX, (z - LIM[2]) * PX); g.closePath(); g.stroke(); }
  const g = c.getContext('2d'), z = 0.99 * k; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, h); g.save(); g.translate(w / 2, h * 0.62); g.rotate(-L.yc - Math.PI / 2); g.scale(z, z); g.translate(-(L.x - LIM[0]) * PX, -(L.z - LIM[2]) * PX); g.drawImage(plano, 0, 0); g.fillStyle = '#ffc83d'; for (const a of L.calle.autos) if (a) { g.beginPath(); g.arc((a[0] - LIM[0]) * PX, (a[1] - LIM[2]) * PX, 2.1, 0, 7); g.fill(); } g.fillStyle = '#ff6ad2'; for (const a of L.calle.peatones) { g.beginPath(); g.arc((a.p[0] - LIM[0]) * PX, (a.p[2] - LIM[2]) * PX, 1.4, 0, 7); g.fill(); } g.restore();
  const s = 0.05 * w; g.save(); g.translate(w / 2, h * 0.62); g.rotate(L.yaw - L.yc); g.fillStyle = '#a5fbff'; g.shadowColor = '#5ff'; g.shadowBlur = 8 * k; g.beginPath(); g.moveTo(0, -s * 1.3); g.lineTo(s, s); g.lineTo(0, s * 0.5); g.lineTo(-s, s); g.fill(); g.restore();
}
