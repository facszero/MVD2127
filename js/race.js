// Lógica de carrera pura (sin gráficos): física en coordenadas de pista, IA, ítems, vueltas.
import { HW } from './track.js';
import { ESCALA } from './vehicles.js';
import { clamp, rng } from './tex.js';

export const CLASES = [
  { id: 'paseo', nombre: 'Paseo', v: 74, ia: 0.9, desc: 'Para conocer la ciudad' },
  { id: 'expreso', nombre: 'Expreso', v: 92, ia: 0.925, desc: 'Ritmo de carrera' },
  { id: 'pampero', nombre: 'Pampero', v: 112, ia: 0.955, desc: 'Sin levantar el pie' },
];
export const ITEMS = {
  turbo: { n: 'Turbo', d: 'Empujón de reactor' }, canitas: { n: 'Cañitas', d: 'Tres cohetes al frente' }, boleadoras: { n: 'Boleadoras', d: 'Buscan al de adelante' },
  garrafas: { n: 'Garrafas', d: 'Minas hacia atrás' }, escudo: { n: 'Escudo', d: 'Cinco segundos intocable' }, pampero: { n: 'Pampero', d: 'Ráfaga que frena a todos los de adelante' },
};
const wrap = (x, L) => { x %= L; return x > L / 2 ? x - L : x < -L / 2 ? x + L : x; };

// ángulo con que se ve el vehículo: rumbo más trompo (los largos se sacuden en vez de dar la vuelta entera)
export const rumbo = r => r.h + (r.giro > 0 ? (r.hl > 3.8 ? Math.sin(r.giro * 9) * r.giro * 0.3 : r.giro * r.giro * 6.283) * (r.i % 2 ? 1 : -1) : 0);

export class Race {
  constructor(track, world, { clase = 1, vueltas = 3, pilotos, modo = 'carrera', asist = false, semilla = 1 }) {
    Object.assign(this, { track, C: CLASES[clase], vueltas, modo, asist, an: track.hw / HW, boost: world.boost, items: world.items, t: 0, cuenta: 3.6, ev: [], pr: [], r: rng(semilla) });
    this.apagados = new Map();
    this.R = pilotos.map((p, i) => {
      const st = p.v.st; return { i, p, st, hl: p.v.L * ESCALA / 2, hw: p.v.W * ESCALA / 2, lim: track.hw - 0.35 - p.v.W * ESCALA / 2, yo: !!p.yo, dist: -(i * 9 + 9), d: (i % 2 ? 1 : -1) * 4.6, h: 0, a: 0, v: 0, steer: 0, brk: 0, vmax: this.C.v * (0.95 + 0.075 * st[0]), acc: this.C.v * (0.3 + 0.28 * st[1]), turn: 0.98 + 0.42 * st[2], dur: 0.7 + 0.75 * st[3], sh: 100, item: null, bT: 0, sT: 0, stun: 0, giro: 0, off: 0, lap: 1, lapT0: 0, laps: [], fin: 0, pos: i + 1, alt: 0, vAlt: 0, linea: (this.r() - 0.5) * 9, hab: this.C.ia + this.r() * 0.035, itT: 0, ch: 0 };
    }); this.yo = this.R.find(r => r.yo); this.orden = [...this.R];
  }
  emit(k, r, x) { this.ev.push([k, r, x]); }
  step(dt, inp) {
    if (this.cuenta > 0) { const c0 = Math.ceil(this.cuenta); this.cuenta -= dt; if (Math.ceil(this.cuenta) !== c0 && c0 <= 4) this.emit('cuenta', null, Math.ceil(this.cuenta)); if (this.cuenta > 0) { if (this.yo) this.yo.pre = inp?.gas && this.cuenta < 0.7 ? (this.yo.pre || this.cuenta) : inp?.gas ? this.yo.pre0 = 1 : 0; return; } if (this.yo?.pre && !this.yo.pre0) { this.yo.bT = 0.9; this.emit('largada', this.yo); } }
    this.t += dt; const L = this.track.L;
    for (const r of this.R) { const c = r.yo && !r.fin && inp ? inp : this.ia(r, dt); this.mover(r, c, dt); }
    this.choques(); this.proyectiles(dt);
    for (const [k, t] of this.apagados) if ((this.apagados.set(k, t - dt), t < dt)) this.apagados.delete(k);
    this.orden.sort((a, b) => (a.fin && b.fin ? a.fin - b.fin : a.fin ? -1 : b.fin ? 1 : b.dist - a.dist)); this.orden.forEach((r, i) => (r.pos = i + 1));
  }
  ia(r, dt) {
    const T = this.track, k0 = T.curv(r.dist + r.v * 0.12), k1 = T.curv(r.dist + r.v * 0.75), c = { gas: 1 };
    let obj = clamp(r.linea * 0.6 + clamp(k1 * 700, -8, 8), -9.5 * this.an, 9.5 * this.an);
    for (const [s, d] of this.boost) { const e = wrap(s - r.dist, T.L); if (e > 0 && e < 130 && r.hab > 0.93) obj = d; }
    if (!r.item) for (const [s, d] of this.items) { const e = wrap(s - r.dist, T.L); if (e > 0 && e < 70 && Math.abs(d - r.d) < 5) obj = d; }
    for (const q of this.pr) if (q.k === 'garrafa') { const e = wrap(q.s - r.dist, T.L); if (e > 0 && e < 60 && Math.abs(q.d - obj) < 3) obj += q.d > 0 ? -5 : 5; }
    for (const o of this.R) if (o !== r) { const e = o.dist - r.dist; const an = o.hw + r.hw + 0.9; if (e > 0 && e < 16 + o.hl + r.hl + Math.max(0, r.v - o.v) * 1.1 && o.v < r.v + 2 && Math.abs(o.d - obj) < an) { let l = r.d >= o.d ? 1 : -1; if (Math.abs(o.d + l * an) > r.lim) l = -l; obj = o.d + l * an; } }
    const want = clamp(Math.atan2(clamp(obj, -10 * this.an, 10 * this.an) - r.d, Math.max(24, r.v * 0.55)), -0.4, 0.4), nec = k0 * r.v / r.turn;
    c.steer = clamp(nec + (want - r.a) * 2.6 + (want - r.h) * 1.4, -1, 1); if (Math.abs(nec) > 0.92) c.brk = Math.sign(nec); c.lev = Math.abs(nec) > 1.5 ? 0.6 : 1;
    // uso de ítems
    if (r.item && !r.fin) { r.itT -= dt; if (r.itT < 0) { const ad = this.orden[r.pos - 2], at = this.orden[r.pos], cerca = ad && ad.dist - r.dist < 160, i = r.item; if (r.sh < 35 && i !== 'escudo') c.absorber = 1; else if ((i === 'turbo' && Math.abs(k1) < 0.004) || (i === 'canitas' && cerca && Math.abs(ad.d - r.d) < 5) || ((i === 'boleadoras' || i === 'pampero') && cerca) || (i === 'garrafas' && at && r.dist - at.dist < 90) || i === 'escudo') c.usar = 1; } }
    return c;
  }
  mover(r, c, dt) {
    const T = this.track, k = T.curv(r.dist), vm0 = r.vmax * (r.yo ? 1 : r.hab);
    let vm = vm0; if (!r.yo && this.yo && !this.yo.fin) { const e = r.dist - this.yo.dist; vm *= 1 + clamp(-e * 0.00022, -0.06, 0.055); } // elástico suave
    if (r.bT > 0) { r.bT -= dt; vm *= 1.32; } if (r.sT > 0) r.sT -= dt; if (r.freno > 0) { r.freno -= dt; vm *= 0.6; }
    if (r.off > 0) { r.off -= dt; r.v *= 1 - 1.6 * dt; if (r.off <= 0) { r.a = r.h = r.giro = 0; const q = this.hueco(r); if (q === null) r.off = 0.1; else { r.sh = 55; r.v = Math.max(r.v, 20); r.sT = 2; r.d = q; this.emit('vuelve', r); } } }
    if (r.stun > 0) r.stun -= dt; r.giro = Math.max(0, r.giro - dt * 1.15);
    let st = clamp(c.steer || 0, -1, 1), bk = clamp(c.brk || 0, -1, 1); const asist = r.yo && !r.fin && this.asist;
    if (asist) { const nec = k * r.v / r.turn; st = clamp(st + nec * 0.8 - (Math.abs(st) < 0.1 ? (r.a + r.h) * 1.1 : 0), -1.15, 1.15); if (Math.abs(nec) > 0.95 && !bk) bk = Math.sign(nec) * 0.7; if (Math.abs(r.d) > r.lim - 4) st -= Math.sign(r.d) * (Math.abs(r.d) - r.lim + 4) * 0.09; }
    r.steer += (st - r.steer) * Math.min(1, dt * 9); r.brk += (bk - r.brk) * Math.min(1, dt * 10);
    const gas = r.off > 0 ? 0 : (c.gas ?? 0) * (c.lev ?? 1), pend = -T.t[T.idx(r.dist)[0]].y * 13;
    if (gas > 0) r.v += (vm > r.v ? r.acc * (1 - (r.v / vm) ** 2.2) * (r.bT > 0 ? 3 : 1) * gas : (vm - r.v) * 1.4) * dt; else r.v -= r.v * 0.35 * dt;
    r.v += pend * dt; if (c.freno) r.v -= Math.min(r.v, 55 * dt); r.v *= 1 - Math.abs(r.brk) * 0.13 * dt; r.v = Math.max(0, r.v);
    const auth = Math.min(1, r.v / 22) * (r.stun > 0 ? 0.35 : 1), ds = r.v * Math.cos(r.a) / Math.max(0.35, 1 - k * r.d) * dt;
    r.h += (r.steer * r.turn + r.brk * 0.85) * auth * dt - k * ds; r.a += -k * ds; const grip = 4.6 - Math.abs(r.brk) * 1.9; r.a += (r.h - r.a) * Math.min(1, grip * dt);
    if (Math.abs(st) < 0.08 && !bk) r.h -= r.h * Math.min(1, 1.1 * dt); r.h = clamp(r.h, -0.95, 0.95); r.a = clamp(r.a, -0.9, 0.9);
    const d0 = r.dist; r.dist += ds; r.d += r.v * Math.sin(r.a) * dt;
    if (Math.abs(r.d) > r.lim) { const s = Math.sign(r.d); r.d = s * r.lim; if (r.a * s > 0) { const f = Math.abs(Math.sin(r.a)); if (f > 0.03 && r.v > 8) { this.dano(r, f * 22, 'muro'); this.emit('muro', r, s * f); } r.v *= 1 - Math.min(0.3, f * 0.75); r.a *= -0.35; r.h = r.h * 0.25 - s * 0.04; } r.v *= 1 - 0.12 * dt; }
    // altura de flotación con resorte: baches de rasante
    const dk = T.t[T.idx(r.dist + 6)[0]].y - T.t[T.idx(r.dist)[0]].y; r.vAlt += (-dk * r.v * 1.5 - r.alt * 34 - r.vAlt * 5.4) * dt * (dt < 0.02 ? 1 : 0.5); r.alt = clamp(r.alt + r.vAlt * dt, -0.7, 3.2);
    // pads
    const L = T.L, s0 = ((d0 % L) + L) % L, s1 = s0 + ds; for (const [s, d] of this.boost) if (s0 < s + 6 && s1 > s - 6 && Math.abs(r.d - d) < 3.7 && r.bT < 0.75) { r.bT = 0.85; r.v = Math.max(r.v, r.vmax * 0.85); this.emit('pad', r); }
    if (!r.item && !r.fin && r.off <= 0 && this.modo !== 'contrarreloj') this.items.forEach(([s, d], i) => { if (s0 < s + 3 && s1 > s - 3 && Math.abs(r.d - d) < 3 && !this.apagados.has(i)) { const q = r.pos / this.R.length, b = q > 0.6 ? ['turbo', 'turbo', 'boleadoras', 'pampero', 'canitas', 'escudo'] : q > 0.25 ? ['turbo', 'canitas', 'boleadoras', 'garrafas', 'escudo'] : ['garrafas', 'escudo', 'canitas', 'garrafas']; r.item = b[(this.r() * b.length) | 0]; r.itT = 0.8 + this.r() * 3; this.apagados.set(i, 1.2); this.emit('item', r); } });
    if (r.item && c.usar && r.off <= 0) this.usar(r); else if (r.item && c.absorber) { r.sh = Math.min(100, r.sh + 22); r.item = null; this.emit('absorbe', r); }
    // vueltas
    if (!r.fin && r.dist >= r.lap * L) { const lt = this.t - r.lapT0; r.laps.push(lt); r.lapT0 = this.t; r.sh = Math.min(100, r.sh + 12); if (r.lap >= this.vueltas) { r.fin = this.t; this.emit('meta', r, lt); } else { r.lap++; this.emit('vuelta', r, lt); } }
  }
  dano(r, n, por, quien) { if (r.sT > 0 || r.off > 0 || r.fin) return false; r.sh -= n / r.dur; if (r.sh <= 0) { r.sh = 0; r.off = 2.1; r.bT = 0; r.item = null; this.emit('explota', r, quien); } return true; }
  golpe(r, n, quien) { if (r.off > 0) return; if (r.sT > 0) { this.emit('bloquea', r); return; } if (this.dano(r, n, 'arma', quien)) { r.v *= 0.5; r.bT = 0; r.stun = 0.9; r.giro = 1; this.emit('golpe', r, quien); } }
  // cuánto se pisan dos rectángulos girados (ejes separadores): [profundidad, eje s, eje d] o null
  solape(a, b, ds = a.dist - b.dist, d = a.d) {
    const g = d - b.d, e = wrap(ds, this.track.L) * clamp(1 - this.track.curv(b.dist) * (d + b.d) / 2, 0.5, 1.6), al = a.hl + b.hl + a.hw + b.hw; if (Math.abs(e) > al || Math.abs(g) > al) return null;
    const A = rumbo(a), B = rumbo(b), ca = Math.cos(A), sa = Math.sin(A), cb = Math.cos(B), sb = Math.sin(B); let m = 1e9, x = 0, y = 0;
    for (const [u, v] of [[ca, sa], [-sa, ca], [cb, sb], [-sb, cb]]) { const t = e * u + g * v, p = a.hl * Math.abs(u * ca + v * sa) + a.hw * Math.abs(v * ca - u * sa) + b.hl * Math.abs(u * cb + v * sb) + b.hw * Math.abs(v * cb - u * sb) + 0.12 - Math.abs(t); if (p <= 0) return null; if (p < m) { m = p; const q = t < 0 ? -1 : 1; x = u * q; y = v * q; } }
    return [m, x, y];
  }
  choques() {
    const R = this.R; for (let n = 0; n < 5; n++) { let hubo = false; for (let i = 0; i < R.length; i++) for (let j = i + 1; j < R.length; j++) {
      const a = R[i], b = R[j]; if (a.off > 0 || b.off > 0) continue; const h = this.solape(a, b); if (!h) continue; hubo = true; const [m, x, y] = h, wa = b.hl * b.hw / (a.hl * a.hw + b.hl * b.hw), qa = clamp(wa, 0.25, 0.75), qb = 1 - qa; // el más pesado cede menos
      let ya = y * m * qa, yb = y * m * qb; const d0 = a.d, d1 = b.d; a.d = clamp(a.d + ya, -a.lim, a.lim); b.d = clamp(b.d - yb, -b.lim, b.lim); a.dist += x * m * qa; b.dist -= x * m * qb;
      const fa = ya - (a.d - d0), fb = yb - (d1 - b.d); if (fa) b.d = clamp(b.d - fa, -b.lim, b.lim); if (fb) a.d = clamp(a.d + fb, -a.lim, a.lim); // lo que frena el riel lo absorbe el otro
      if (n) continue; const vr = (a.v - b.v) * x; if (Math.abs(x) > 0.5 && vr < 0) { const k = -vr * 1.15 * Math.abs(x); a.v = Math.max(0, a.v + Math.sign(x) * k * qa); b.v = Math.max(0, b.v - Math.sign(x) * k * qb); const at = x < 0 ? a : b, ad = at === a ? b : a, l = Math.sign(at.d - ad.d || at.d || 1), z = Math.abs(ad.d + l * (ad.hw + at.hw)) > at.lim ? -l : l; at.d = clamp(at.d + z * 0.035, -at.lim, at.lim); } // de atrás: empuja y se abre hacia el lado libre
      else { a.a += y * Math.min(m, 0.3) * 0.06; b.a -= y * Math.min(m, 0.3) * 0.06; }
      if (a.ch <= this.t) { a.ch = this.t + 0.25; this.emit('toque', a.yo ? a : b, a.d - b.d); }
    } if (!hubo) break; }
  }
  // al volver a pista busca un hueco; si no hay, espera un instante más
  hueco(r) { for (const d of [r.d * 0.3, 0, 5, -5, 9, -9]) { const q = clamp(d, -r.lim, r.lim); if (!this.R.some(o => o !== r && o.off <= 0 && this.solape(r, o, r.dist - o.dist, q))) return q; } return null; }
  usar(r) {
    const i = r.item; r.item = null; this.emit('usa', r, i);
    if (i === 'turbo') r.bT = 1.9; else if (i === 'escudo') r.sT = 5;
    else if (i === 'canitas') for (const q of [-1, 0, 1]) this.pr.push({ k: 'canita', o: r, s: r.dist + 5, d: r.d + q * 1.4, vd: q * 1.6 + Math.sin(r.a) * r.v * 0.5, v: r.v + 95, t: 2.2 });
    else if (i === 'garrafas') for (let q = 0; q < 3; q++) this.pr.push({ k: 'garrafa', o: r, s: r.dist - 7 - q * 9, d: clamp(r.d + (this.r() - 0.5) * 8, -10 * this.an, 10 * this.an), v: 0, vd: 0, t: 16 });
    else if (i === 'boleadoras') { const o = this.orden.slice(0, r.pos - 1).reverse().find(x => !x.fin && x.dist - r.dist < 420); this.pr.push({ k: 'bola', o: r, tg: o, s: r.dist + 5, d: r.d, vd: 0, v: r.v + 70, t: 5 }); if (o?.yo) this.emit('alerta', o); }
    else if (i === 'pampero') { this.pr.push({ k: 'pampero', o: r, s: r.dist + 4, d: 0, vd: 0, v: 260, t: 2, hit: new Set() }); }
  }
  proyectiles(dt) {
    const LIM = this.track.hw - 1.5;
    for (const q of this.pr) {
      q.t -= dt; q.s += q.v * dt; q.d += q.vd * dt; if (q.k === 'bola' && q.tg) { q.d += clamp((q.tg.d - q.d) * 5, -26, 26) * dt; } if (Math.abs(q.d) > LIM && q.k !== 'garrafa') { q.vd *= -1; q.d = clamp(q.d, -LIM, LIM); }
      for (const r of this.R) { if (r.off > 0 || (r === q.o && (q.k !== 'garrafa' || q.t > 15))) continue; const e = q.k === 'garrafa' ? wrap(q.s - r.dist, this.track.L) : q.s - r.dist; const al = Math.max(1.4 + r.hl, q.v * dt + r.hl); if (q.k === 'pampero') { if (Math.abs(e) < al && !q.hit.has(r)) { q.hit.add(r); if (r.sT > 0) this.emit('bloquea', r); else { r.freno = 1.6; r.bT = 0; r.a += (this.r() - 0.5) * 0.5; this.emit('viento', r, q.o); } } } else if (Math.abs(e) < al && Math.abs(q.d - r.d) < 1.3 + r.hw) { this.golpe(r, q.k === 'garrafa' ? 24 : q.k === 'bola' ? 28 : 17, q.o); this.emit('boom', r, q); q.t = 0; break; } }
    } this.pr = this.pr.filter(q => q.t > 0);
  }
}
