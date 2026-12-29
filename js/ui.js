// Sistema visual: marcos biselados a 15°, íconos, navegación de menús, radar y tacómetro.
import { clamp } from './tex.js';
const $ = i => document.getElementById(i), NS = 'http://www.w3.org/2000/svg';
export const uPx = () => $('reg').getBoundingClientRect().width / 100;

/* ---------- Marcos ---------- */
// contorno con biseles por esquina y laterales inclinados (L y R: cuánto entra el lado hacia abajo)
export function forma(w, h, { tl = 0, tr = 0, br = 0, bl = 0, L = 0, R = 0 }, o = 0) {
  const p = []; tl ? p.push([L * (1 - tl / h) - o, tl], [L + tl, -o]) : p.push([L - o, -o]); tr ? p.push([w - tr, -o], [w - R * tr / h + o, tr]) : p.push([w + o, -o]);
  br ? p.push([w - R * (h - br) / h + o, h - br], [w - R - br, h + o]) : p.push([w - R + o, h + o]); bl ? p.push([bl, h + o], [L * bl / h - o, h - bl]) : p.push([-o, h + o]); return p;
}
const pts = p => p.map(q => q[0].toFixed(1) + ',' + q[1].toFixed(1)).join(' ');
const TIPO = {
  boton: (h, u) => ({ tl: h * 0.24, br: h * 0.2, R: h * 0.19 }), tab: (h, u) => ({ tl: h * 0.2, L: h * 0.19, R: h * 0.19, br: h * 0.12 }), panel: (h, u) => ({ tl: 40 * u, br: 40 * u }), tag: (h, u) => ({ tl: h * 0.4, br: h * 0.34 }),
  caja: (h, u) => ({ tl: 26 * u, br: 26 * u }), mini: (h, u) => ({ tl: h * 0.22, br: h * 0.22 }), toque: (h, u) => ({ tl: h * 0.22, br: h * 0.22 }), barra: (h, u) => ({ L: h * 0.45, R: h * 0.45 }),
};
function pintar(e) {
  const w = e.offsetWidth, h = e.offsetHeight, k = e.dataset.m; if (!w || !h) return; const u = uPx(), t = TIPO[k](h, u), P = forma(w, h, t), a = pts(P), i = pts(forma(w - 12 * u, h - 12 * u, { ...t, tl: (t.tl || 0) * 0.85, br: (t.br || 0) * 0.85 })), c = Math.min(h * 0.3, 34 * u), q = 9 * u, tl = t.tl || 0, br = t.br || 0, L = t.L || 0, R = t.R || 0, g = 7 * u;
  let s = `<g class="n"><polygon points="${a}"/>${['boton', 'tab', 'tag'].includes(k) ? `<polygon class="in" points="${i}" transform="translate(${6 * u} ${6 * u})"/>` : ''}</g>`;
  if (['boton', 'tab', 'mini', 'tag', 'toque'].includes(k)) {
    s += `<g class="s"><polygon class="f" points="${a}"/><polygon class="r" points="${a}"/><polygon class="b" points="${a}"/>`;
    if (k === 'boton') s += `<path class="y" d="M${L + tl + c * 0.6} ${0} L${L + tl} 0 L0 ${tl} V${tl + c * 0.7} M0 ${h - c * 0.8} V${h} M${w} 0 L${w - R * 0.34} ${h * 0.34} M${w - R * 0.62} ${h * 0.62} L${w - R * (1 - br / h)} ${h - br} L${w - R - br} ${h}"/><path class="gl" d="M${w * 0.06} ${-g * 1.6}h${w * 0.09}M${w * 0.52} ${h + g * 1.5}h${w * 0.05}M${w * 0.8} ${-g * 1.9}h${w * 0.1}M${-g * 3} ${h * 0.3}h${g * 4}M${-g * 6} ${h * 0.62}h${g * 5}M${w} ${h * 0.44}h${g * 5}"/>`;
    else if (k !== 'toque') s += `<path class="y t" d="M${L * (1 - (tl + c) / h) - q} ${tl + c} L${L * (1 - tl / h) - q} ${tl - q * 0.3} L${L + tl - q * 0.3} ${-q} h${c * 1.3} M${w - R * (h - br - c) / h + q} ${h - br - c} L${w - R * (h - br) / h + q} ${h - br + q * 0.3} L${w - R - br + q * 0.3} ${h + q} h${-c * 1.3}"/>`;
    s += '</g>';
  } else if (k === 'caja') s += `<path class="y t" d="M${-q} ${tl + c} V${tl - q * 0.3} L${tl - q * 0.3} ${-q} h${c * 1.4} M${w + q} ${h - br - c} V${h - br + q * 0.3} L${w - br + q * 0.3} ${h + q} h${-c * 1.4}"/>`;
  let v = e.querySelector(':scope>svg.mk'); if (!v) { v = document.createElementNS(NS, 'svg'); v.setAttribute('class', 'mk'); v.setAttribute('aria-hidden', 'true'); e.prepend(v); } v.setAttribute('viewBox', `0 0 ${w} ${h}`); v.innerHTML = s;
}
const ro = new ResizeObserver(L => L.forEach(x => pintar(x.target)));
export const enmarcar = (r = document) => r.querySelectorAll('[data-m]').forEach(e => ro.observe(e));

// panel lateral inclinado que comparten todos los menús
export function lateral(p) {
  const W = innerWidth, H = innerHeight, u = uPx(), s = $('lado'), v = H > W, chico = H <= 500; if (v || !p || p === 'carga') { s.innerHTML = ''; return; }
  const ancho = Math.min(p === 'opciones' || p === 'result' ? 1720 * u : chico ? H * (p === 'titulo' ? 1.02 : 1.06) : 975 * u, W * 0.94), x0 = chico ? -H : 245 * u, k = H * 0.19, kl = H * 0.1415, xr = y => ancho - k * y / H, xl = y => x0 - kl * y / H;
  const ray = (f, y, n, d) => Array.from({ length: n }, (_, i) => { const a = y + i * d; return `M${f(a) - 10 * u} ${a + d * 0.7} l${20 * u} ${-d * 0.62} v${d * 0.5} l${-20 * u} ${d * 0.62}z`; }).join(''), cr = (x, y) => `M${x - 20 * u} ${y}h${40 * u}M${x} ${y - 20 * u}v${40 * u}`;
  s.setAttribute('viewBox', `0 0 ${W} ${H}`); s.innerHTML = `<defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#16222c" stop-opacity=".95"/><stop offset=".5" stop-color="#0d131a" stop-opacity=".95"/><stop offset="1" stop-color="#111c25" stop-opacity=".95"/></linearGradient></defs>
  <path d="M0 0H${xl(0)}L${xl(H)} ${H}H0z" fill="#05090d" opacity=".5"/><path d="M${xl(0)} 0H${ancho}L${xr(H)} ${H}H${xl(H)}z" fill="url(#lg)"/><g fill="none" stroke="#5d8494" stroke-width="${Math.max(1.2, 4 * u)}"><path d="M${xl(0)} 0L${xl(H)} ${H}M${ancho} 0L${xr(H)} ${H}"/></g>
  <g fill="none" stroke="#46616e" stroke-width="${Math.max(1, 2.4 * u)}"><path d="M${xr(0) - 22 * u} 0L${xr(H * 0.07) - 26 * u} ${H * 0.07}l${-32 * u} ${36 * u}L${xr(H * 0.16) - 70 * u} ${H * 0.16}"/><path d="M${xr(H * 0.8) - 42 * u} ${H * 0.86}v${H * 0.05}l${-60 * u} ${44 * u}h${-30 * u}V${H}"/><path d="M${xr(H * 0.235) - 6 * u} ${H * 0.235}l${-30 * u} ${28 * u}L${xr(H * 0.4) - 45 * u} ${H * 0.4}l${16 * u} ${24 * u}"/>${chico ? '' : `<path d="${cr(xl(0) + 36 * u, 48 * u)}${cr(ancho - 74 * u, 48 * u)}${cr(90 * u, H - 48 * u)}"/>`}</g>
  <path fill="none" stroke="#ffe600" stroke-width="${Math.max(1.4, 5 * u)}" d="M${xr(0) + 3 * u} 0L${xr(H * 0.235) + 14 * u} ${H * 0.235}l${-34 * u} ${26 * u}${chico ? '' : `M${xl(H * 0.72) + 2 * u} ${H * 0.72}l${-50 * u} ${38 * u}L${xl(H * 0.87) - 20 * u} ${H * 0.87}`}"/><path fill="#ffe600" d="${ray(y => xr(y) - 14 * u, H * 0.26, 6, 20 * u)}${chico ? '' : ray(y => xl(y) + 14 * u, H * 0.62, 7, 22 * u)}"/>
  <path fill="none" stroke="#ff4fb8" stroke-width="${Math.max(1.4, 5 * u)}" d="M${xr(H * 0.72) + 14 * u} ${H * 0.72}L${xr(H * 0.83) + 10 * u} ${H * 0.83}M${xr(H * 0.9) + 26 * u} ${H * 0.9}L${xr(H) + 12 * u} ${H}"/><path fill="#ff4fb8" d="M${xr(H * 0.845) + 8 * u} ${H * 0.845}l${-60 * u} ${46 * u}v${24 * u}l${54 * u} ${-40 * u}z"/>`;
}

/* ---------- Íconos ---------- */
const S = (c, d) => `<g fill="none" stroke="${c}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">${d}</g>`, F = (c, d) => `<g fill="${c}">${d}</g>`;
export const COL = { turbo: '#2fe6f5', canitas: '#ffe04a', boleadoras: '#ff5cc0', garrafas: '#ff8a2a', escudo: '#b48cff', pampero: '#9df0ff' };
const IC = {
  turbo: c => F(c, '<path d="M43 5c-11 0-20 5-26 14l-7 1-6 8 9 1 6 6 1 9 8-6 1-7C38 25 43 16 43 5zM31 21a4 4 0 1 1 0-8 4 4 0 0 1 0 8z" fill-rule="evenodd"/><path d="M12 33l3 3-9 7zM7 31l3 1-5 4z"/>'),
  canitas: c => S(c, '<path d="M10 41V20l4-9 4 9v21zM20 45V24l4-9 4 9v21zM30 41V20l4-9 4 9v21zM10 27h8M20 31h8M30 27h8"/>'),
  boleadoras: c => S(c, '<circle cx="11" cy="35" r="7"/><circle cx="37" cy="35" r="7"/><circle cx="24" cy="10" r="6"/><path d="M15 29l9-6 9 6M24 23v-7"/>'),
  garrafas: c => S(c, '<path d="M18 5h12v7h-3v4c6 1 9 5 9 11v16H12V27c0-6 3-10 9-11v-4h-3zM12 28h24"/>'),
  escudo: () => '<defs><linearGradient id="ie"><stop offset=".45" stop-color="#4fd8f5"/><stop offset=".55" stop-color="#e64fd0"/></linearGradient></defs><path d="M24 4 41 10v14c0 10-7 16-17 20C14 40 7 34 7 24V10z" fill="none" stroke="#c9b0ff" stroke-width="3"/><path d="M24 10l11 4v10c0 7-4 11-11 14-7-3-11-7-11-14V14z" fill="url(#ie)"/>',
  pampero: c => S(c, '<path d="M4 18h24a6 6 0 1 0-6-6M4 26h34a6 6 0 1 1-6 6M4 34h18a5 5 0 1 1-5 5"/>'),
};
export const icono = i => `<svg viewBox="0 0 48 48" aria-hidden="true">${IC[i](COL[i])}</svg>`;
export const seg = (v, n) => `<div class="seg" style="--v:${v};--n:${n}"><u></u></div>`;

/* ---------- Radar en perspectiva: la pista que viene ---------- */
export class Radar {
  constructor(c) { this.c = c; this.g = c.getContext('2d'); }
  dibujar(T, F, yo, R) {
    const c = this.c, k = Math.min(2, devicePixelRatio || 1), w = Math.round(c.clientWidth * k), h = Math.round(c.clientHeight * k); if (!w) return; if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
    const g = this.g, D = 90, A = 78.7 * h, y0 = -0.094 * h, B = 0.45 * w, ox = F.p.x, oz = F.p.z, l = Math.hypot(F.t.x, F.t.z) || 1, fx = F.t.x / l, fz = F.t.z / l, rx = -fz, rz = fx;
    const loc = (x, z) => { x -= ox; z -= oz; return [x * rx + z * rz, x * fx + z * fz]; }, pr = (a, b) => [w / 2 + B * a / (b + D), y0 + A / (b + D)], lin = (a, b) => { if (a[1] < -60 && b[1] < -60) return; if (a[1] < -60) [a, b] = [b, a]; if (b[1] < -60) { const q = (-60 - a[1]) / (b[1] - a[1]); b = [a[0] + (b[0] - a[0]) * q, -60]; } g.moveTo(...pr(...a)); g.lineTo(...pr(...b)); };
    g.clearRect(0, 0, w, h); g.lineCap = 'round'; g.strokeStyle = 'rgba(96,170,190,.34)'; g.lineWidth = k; g.beginPath(); const C = 60, X = Math.round(ox / C), Z = Math.round(oz / C); for (let i = -12; i <= 12; i++) for (let j = -12; j < 12; j++) { lin(loc((X + i) * C, (Z + j) * C), loc((X + i) * C, (Z + j + 1) * C)); lin(loc((X + j) * C, (Z + i) * C), loc((X + j + 1) * C, (Z + i) * C)); } g.stroke();
    const i0 = T.idx(yo.dist)[0], N = T.n, L = [], Rr = []; let ant = null; for (let i = -8; i <= 190; i += 2) { const j = (i0 + i + N) % N, p = T.p[j], t = T.t[j], q = loc(p.x, p.z); if (q[1] < -60) { if (i > 8) break; continue; } const m = Math.hypot(t.x, t.z) || 1, ax = -t.z / m * 13, az = t.x / m * 13, a = loc(p.x - ax, p.z - az), b = loc(p.x + ax, p.z + az); if (a[1] < -62 || b[1] < -62) continue; L.push(pr(...a)); Rr.push(pr(...b)); ant = q; }
    if (L.length > 1) { g.beginPath(); L.forEach((p, i) => (i ? g.lineTo(...p) : g.moveTo(...p))); [...Rr].reverse().forEach(p => g.lineTo(...p)); g.closePath(); g.fillStyle = 'rgba(70,215,235,.42)'; g.fill(); for (const [lw, cs] of [[5 * k, 'rgba(60,230,250,.25)'], [2 * k, '#6af2ff']]) { g.lineWidth = lw; g.strokeStyle = cs; for (const Q of [L, Rr]) { g.beginPath(); Q.forEach((p, i) => (i ? g.lineTo(...p) : g.moveTo(...p))); g.stroke(); } } }
    for (const r of R) { if (r === yo) continue; let d = (r.dist - yo.dist) % T.L; d = d > T.L / 2 ? d - T.L : d < -T.L / 2 ? d + T.L : d; if (d < -45 || d > 570) continue; const j = T.idx(r.dist)[0], p = T.p[j], v = T.r[j], q = loc(p.x + v.x * r.d, p.z + v.z * r.d); if (q[1] < -45) continue; const [x, y] = pr(...q), z = Math.max(3 * k, Math.min(7 * k, 640 * k / (q[1] + D))); g.fillStyle = 'rgba(255,60,190,.3)'; g.beginPath(); g.arc(x, y, z * 1.7, 0, 7); g.fill(); g.fillStyle = '#ff6ad2'; g.beginPath(); g.arc(x, y, z, 0, 7); g.fill(); }
    const v = T.r[i0], q = loc(T.p[i0].x + v.x * yo.d, T.p[i0].z + v.z * yo.d), [x, y] = pr(q[0], 0), z = 0.075 * w; g.fillStyle = 'rgba(80,240,255,.3)'; g.beginPath(); g.arc(x, y, z * 1.3, 0, 7); g.fill(); g.fillStyle = '#a5fbff'; g.beginPath(); g.moveTo(x, y - z * 1.25); g.lineTo(x + z, y + z * 0.75); g.lineTo(x, y + z * 0.3); g.lineTo(x - z, y + z * 0.75); g.fill();
  }
}

/* ---------- Tacómetro de arco segmentado ---------- */
const ARCO = 'M36 206 L92 126 Q140 58 238 54 L510 54';
export function tacometro(el, n, rojo) { // n: fin de escala en cientos de km/h; rojo: fracción donde empieza el turbo
  el.innerHTML = `<defs><linearGradient id="ta" gradientUnits="userSpaceOnUse" x1="36" y1="0" x2="420" y2="0"><stop offset="0" stop-color="#4a92ff"/><stop offset=".5" stop-color="#5fdcff"/><stop offset="1" stop-color="#b4f7c0"/></linearGradient><path id="tp" d="${ARCO}"/></defs><g fill="none"><use href="#tp" stroke="#a9dbe8" stroke-width="52"/><use href="#tp" stroke="#10181f" stroke-width="47"/><use href="#tp" stroke="#3a444c" stroke-opacity=".75" stroke-width="38"/><path id="arcr" d="${ARCO}" pathLength="100" stroke="#ff3b3b" stroke-width="54" stroke-dasharray="${100 - rojo * 100} 200" stroke-dashoffset="${-rojo * 100}" opacity=".55"/><path d="${ARCO}" pathLength="100" stroke="#241419" stroke-width="47" stroke-dasharray="${100 - rojo * 100} 200" stroke-dashoffset="${-rojo * 100}"/><path id="arco" d="${ARCO}" pathLength="100" stroke="url(#ta)" stroke-width="38" stroke-dasharray="100 200" stroke-dashoffset="100"/></g><g id="tn"></g>`;
  const p = el.querySelector('#tp'), L = p.getTotalLength(); let s = ''; for (let i = 0; i <= n; i++) { const l = L * i / n, a = p.getPointAtLength(l), b = p.getPointAtLength(Math.min(L, l + 1)), c = p.getPointAtLength(Math.max(0, l - 1)), d = Math.hypot(b.x - c.x, b.y - c.y) || 1, nx = (b.y - c.y) / d, ny = -(b.x - c.x) / d, f = q => `${(a.x + nx * q).toFixed(1)} ${(a.y + ny * q).toFixed(1)}`; if (i && i < n) s += `<path d="M${f(-26)}L${f(26)}" stroke="#10181f" stroke-width="4"/>`; s += `<path d="M${f(-26)}L${f(-35)}" stroke="#8fb6c2" stroke-width="2.5"/>`; const [x, y] = f(45).split(' '); s += `<text x="${x}" y="${+y + 9}" text-anchor="middle">${i}</text>`; } el.querySelector('#tn').innerHTML = s;
}

/* ---------- Navegación con teclado y gamepad ---------- */
const visibles = r => [...r.querySelectorAll('button,select,input')].filter(b => b.offsetParent !== null && !b.disabled);
export function elegido(b) { const r = b?.closest('section'); if (!r) return; r.querySelectorAll('.sel').forEach(x => x !== b && x.classList.remove('sel')); b.classList.add('sel'); }
export function mover(sec, dx, dy) {
  const L = visibles(sec), a = L.includes(document.activeElement) ? document.activeElement : sec.querySelector('.sel') || L[0]; if (!a) return; if (dx && a.type === 'range' ) { a.value = +a.value + dx * 5; a.dispatchEvent(new Event('input')); return; }
  const c = e => { const r = e.getBoundingClientRect(); return [r.left + Math.min(r.width / 2, 120), r.top + r.height / 2]; }, [x, y] = c(a); let m = null, best = 1e9; for (const b of L) { if (b === a) continue; const [p, q] = c(b), f = (p - x) * dx + (q - y) * dy, l = Math.abs((p - x) * dy) + Math.abs((q - y) * dx); if (f < 6) continue; const d = f + l * 2.2; if (d < best) { best = d; m = b; } } if (m) { m.focus(); m.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
}
document.addEventListener('focusin', e => e.target.matches?.('button') && elegido(e.target));
document.addEventListener('pointerover', e => { if (e.pointerType !== 'mouse') return; const b = e.target.closest?.('#menu .bt,#pausa .bt'); if (b) b.focus({ preventScroll: true }); });
export const barrasRed = v => clamp(v, 0, 1);
