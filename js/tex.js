// Texturas procedurales (canvas). Nada se descarga: todo se dibuja al cargar.
import * as THREE from 'three';

export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

export function canvas(w, h, bg) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  if (bg) { g.fillStyle = bg; g.fillRect(0, 0, w, h); }
  return [c, g];
}
export function tex(c, { srgb = true, repeat = true, aniso = 8 } = {}) {
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = aniso;
  return t;
}
function grime(g, w, h, r, n, alpha) {
  for (let i = 0; i < n; i++) {
    const x = r() * w, y = r() * h, s = 4 + r() * 60;
    g.fillStyle = `rgba(${r() < 0.5 ? '0,0,0' : '255,255,255'},${r() * alpha})`;
    g.fillRect(x, y, s * (0.2 + r()), s * (0.2 + r() * 1.6));
  }
}

/* ---------- Fachadas: 8 x 8 módulos de 3,3 m ---------- */
export const FACADE_M = 26.4;
const WARM = ['#ffd9a0', '#ffc070', '#fff0cf', '#ffb35c'];
const COOL = ['#8fe9ff', '#5ad1ff', '#ff6fb5', '#b6fff0', '#fff'];
export function facade(kind, seed) {
  const S = 512, m = 64, r = rng(seed);
  const [c, g] = canvas(S, S), [e, h] = canvas(S, S, '#000');
  const lit = (x, y, w, hh, p, cool) => {
    if (r() > p) return;
    const pal = r() < cool ? COOL : WARM;
    h.globalAlpha = 0.45 + r() * 0.55;
    h.fillStyle = pal[(r() * pal.length) | 0];
    h.fillRect(x, y, w, hh);
    if (r() < 0.4) { h.fillStyle = '#000'; h.globalAlpha = 0.45; h.fillRect(x, y, w * (0.2 + r() * 0.5), hh); }
    h.globalAlpha = 1;
  };
  if (kind === 'apto') {               // propiedad horizontal años 60-80, balcones corridos
    g.fillStyle = '#c9c4ba'; g.fillRect(0, 0, S, S); grime(g, S, S, r, 160, 0.05);
    for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) {
      const x = i * m, y = j * m, bal = (i % 4) < 3;
      g.fillStyle = '#20262e'; g.fillRect(x + 7, y + 10, 50, bal ? 46 : 30);
      g.fillStyle = '#3d4a58'; g.fillRect(x + 7, y + 10, 24, bal ? 46 : 30);
      lit(x + 8, y + 11, 48, bal ? 30 : 28, 0.42, 0.25);
      if (r() < 0.35) { g.fillStyle = '#ddd6c8'; g.fillRect(x + 7, y + 10, 50, 8 + r() * 20); }
      if (bal) {
        g.fillStyle = 'rgba(0,0,0,.4)'; g.fillRect(x, y + 58, m, 6);
        g.fillStyle = '#e9e4da'; g.fillRect(x, y + 40, m, 16);
        h.fillStyle = '#000'; h.fillRect(x, y + 40, m, 16);
      }
    }
  } else if (kind === 'vidrio') {      // muro cortina
    g.fillStyle = '#1b2f3d'; g.fillRect(0, 0, S, S);
    for (let j = 0; j < 8; j++) {
      const on = r() < 0.5;
      for (let i = 0; i < 16; i++) {
        const v = 40 + r() * 40;
        g.fillStyle = `rgb(${v * 0.6},${v * 1.2},${v * 1.6})`; g.fillRect(i * 32 + 2, j * m + 8, 28, 54);
        lit(i * 32 + 2, j * m + 8, 28, 50, on ? 0.6 : 0.12, 0.6);
      }
      g.fillStyle = '#9fb4c0'; g.fillRect(0, j * m, S, 5);
    }
  } else if (kind === 'antiguo') {     // eclecticismo: balcón francés, cornisa, almohadillado
    g.fillStyle = '#cdbf9f'; g.fillRect(0, 0, S, S); grime(g, S, S, r, 260, 0.07);
    for (let j = 0; j < 4; j++) {
      const y = j * 128;
      g.fillStyle = '#e9dfc4'; g.fillRect(0, y, S, 9); g.fillStyle = 'rgba(0,0,0,.38)'; g.fillRect(0, y + 9, S, 5);
      for (let i = 0; i < 8; i++) {
        const x = i * m;
        g.fillStyle = '#e6dbbe'; g.fillRect(x + 11, y + 26, 42, 90);
        g.fillStyle = '#1d2329'; g.fillRect(x + 16, y + 34, 32, 80);
        g.beginPath(); g.arc(x + 32, y + 36, 16, Math.PI, 0); g.fill();
        lit(x + 17, y + 36, 30, 60, 0.45, 0.2);
        g.fillStyle = r() < 0.5 ? '#3f5a4c' : '#6d4a35'; g.fillRect(x + 14, y + 38, 6, 76); g.fillRect(x + 44, y + 38, 6, 76);
        g.strokeStyle = '#15181c'; g.lineWidth = 2;
        for (let k = 0; k < 9; k++) { g.beginPath(); g.moveTo(x + 9 + k * 6, y + 94); g.lineTo(x + 9 + k * 6, y + 116); g.stroke(); }
        g.fillStyle = '#e9dfc4'; g.fillRect(x + 6, y + 116, 52, 6);
        g.fillStyle = 'rgba(0,0,0,.12)'; g.fillRect(x, y + 14, 3, 114);
      }
    }
  } else if (kind === 'ladrillo') {    // ladrillo visto (Intendencia y afines)
    g.fillStyle = '#9c5b42'; g.fillRect(0, 0, S, S);
    for (let y = 0; y < S; y += 5) { g.fillStyle = `rgba(0,0,0,${0.08 + r() * 0.12})`; g.fillRect(0, y, S, 1); }
    grime(g, S, S, r, 200, 0.06);
    for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) {
      const x = i * m, y = j * m;
      g.fillStyle = '#d8cdb8'; g.fillRect(x + 9, y + 11, 46, 40); g.fillStyle = '#1f262d'; g.fillRect(x + 12, y + 14, 40, 34);
      g.fillStyle = '#d8cdb8'; g.fillRect(x + 31, y + 14, 2, 34);
      lit(x + 12, y + 14, 40, 34, 0.45, 0.3);
    }
  } else {                             // 'cyber': placas, ductos y tiras de luz
    g.fillStyle = '#39414c'; g.fillRect(0, 0, S, S); grime(g, S, S, r, 320, 0.09);
    for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) {
      const x = i * m, y = j * m, k = r();
      g.strokeStyle = 'rgba(0,0,0,.55)'; g.lineWidth = 2; g.strokeRect(x + 1, y + 1, m - 2, m - 2);
      if (k < 0.55) { g.fillStyle = '#12181f'; g.fillRect(x + 6, y + 20, 52, 22); lit(x + 6, y + 20, 52, 22, 0.6, 0.6); }
      else if (k < 0.72) { for (let q = 0; q < 6; q++) { g.fillStyle = '#1a2028'; g.fillRect(x + 8, y + 9 + q * 8, 48, 4); } }
      else if (k < 0.82) { h.fillStyle = COOL[(r() * 4) | 0]; h.fillRect(x + 30, y, 4, m); }
      else { g.fillStyle = '#59636f'; g.fillRect(x + 10, y + 8, 18, 48); g.fillRect(x + 36, y + 8, 18, 48); }
    }
  }
  return { map: tex(c), emissiveMap: tex(e) };
}

export function plaster() {
  const r = rng(5), [c, g] = canvas(256, 256, '#e4e4e4');
  grime(g, 256, 256, r, 420, 0.05);
  g.strokeStyle = 'rgba(0,0,0,.13)'; g.lineWidth = 1.5;
  for (let y = 0; y < 256; y += 32) {
    g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke();
    for (let x = (y / 32) % 2 ? 32 : 0; x < 256; x += 64) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 32); g.stroke(); }
  }
  return tex(c);
}

/* ---------- Cartelería: 16 horizontales (2:1) y 8 verticales (1:4) ---------- */
export const SIGNS_H = [
  ['MATE DIGITAL', '#0b3d36', '#7dffcf'], ['CHIVITO 24H', '#5c0f1f', '#ffe08a'], ['YERBA SINTÉTICA', '#143a14', '#d9ff7a'], ['TORTAS FRITAS', '#6b2b06', '#ffd28a'],
  ['QUINIELA CUÁNTICA', '#2a0f55', '#ff9bf0'], ['FAINÁ DEL ORILLO', '#7a4a00', '#fff0b0'], ['GRAPPAMIEL', '#6a3b00', '#ffc95a'], ['CANDOMBE FM', '#7c1030', '#ffd9e4'],
  ['MONTEVIDEO 2127', '#06364f', '#8fe3ff'], ['MEDIO Y MEDIO', '#4a4200', '#fff48a'], ['TANNAT ORBITAL', '#3b0826', '#ff7ab8'], ['LA GARÚA', '#0c2b4a', '#a9d8ff'],
  ['EL PAMPERO', '#103a4a', '#7af2ff'], ['BIZCOCHOS', '#5a2a12', '#ffd9b0'], ['FERIA VIRTUAL', '#123f30', '#9dffcb'], ['ROU—BOT SERVICE', '#3a1020', '#ff9aa8'],
];
export const SIGNS_V = [['CAFÉ', '#ff4d7e'], ['HOTEL', '#59d8ff'], ['TANGO', '#ffcf4a'], ['MATE', '#6dffb0'], ['CINE', '#ff7ae0'], ['BAR', '#ffa04a'], ['ASADO', '#ff5a3c'], ['KIOSCO', '#8cf0ff']];
export function signAtlas() {
  const [c, g] = canvas(1024, 1024, '#05070a');
  g.textAlign = 'center'; g.textBaseline = 'middle';
  SIGNS_H.forEach(([t, bg, fg], i) => {
    const x = (i % 4) * 256, y = ((i / 4) | 0) * 128;
    g.fillStyle = bg; g.fillRect(x + 3, y + 3, 250, 122);
    g.strokeStyle = fg; g.lineWidth = 4; g.strokeRect(x + 10, y + 10, 236, 108);
    g.fillStyle = fg;
    const w = t.split(' '), two = t.length > 9 && w.length > 1, lines = two ? [w.slice(0, Math.ceil(w.length / 2)).join(' '), w.slice(Math.ceil(w.length / 2)).join(' ')] : [t];
    lines.forEach((l, k) => { g.font = `800 ${two ? 40 : 46}px "Saira Extra Condensed","Arial Narrow",sans-serif`; g.fillText(l, x + 128, y + 64 + (two ? (k - 0.5) * 44 : 0), 220); });
  });
  SIGNS_V.forEach(([t, fg], i) => {
    const x = i * 128, y = 512;
    g.fillStyle = '#0a0d14'; g.fillRect(x + 4, y + 4, 120, 504);
    g.strokeStyle = fg; g.lineWidth = 6; g.strokeRect(x + 14, y + 14, 100, 484);
    g.fillStyle = fg; g.font = '800 88px "Saira Extra Condensed","Arial Narrow",sans-serif';
    const st = 470 / t.length; [...t].forEach((ch, k) => g.fillText(ch, x + 64, y + 26 + st * (k + 0.5)));
  });
  return tex(c, { repeat: false });
}
// Hologramas: mate, tambor, sol y gaviota (dibujos propios)
export function holoAtlas() {
  const [c, g] = canvas(1024, 256, '#000');
  g.lineWidth = 7; g.lineJoin = 'round'; g.lineCap = 'round';
  const at = (i, col, f) => { g.save(); g.translate(i * 256 + 128, 128); g.strokeStyle = g.fillStyle = col; f(); g.restore(); };
  at(0, '#5dffb8', () => {
    g.beginPath(); g.moveTo(-48, -30); g.bezierCurveTo(-90, 30, -60, 100, 0, 100); g.bezierCurveTo(60, 100, 90, 30, 48, -30); g.stroke();
    g.beginPath(); g.ellipse(0, -30, 48, 15, 0, 0, 7); g.stroke();
    g.beginPath(); g.moveTo(8, -30); g.lineTo(44, -100); g.lineTo(76, -108); g.stroke();
    for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(-34 + i * 22, -58); g.quadraticCurveTo(-48 + i * 22, -76, -32 + i * 22, -96); g.stroke(); }
  });
  at(1, '#ff6a9c', () => {
    g.beginPath(); g.ellipse(0, -80, 52, 18, 0, 0, 7); g.stroke();
    g.beginPath(); g.moveTo(-52, -80); g.bezierCurveTo(-82, 0, -50, 70, -34, 100); g.lineTo(34, 100); g.bezierCurveTo(50, 70, 82, 0, 52, -80); g.stroke();
    for (const y of [-40, 50]) { g.beginPath(); g.ellipse(0, y, y < 0 ? 66 : 54, 16, 0, 0, Math.PI); g.stroke(); }
    for (let i = -2; i < 3; i++) { g.beginPath(); g.moveTo(i * 22, -50); g.lineTo(i * 18, 60); g.stroke(); }
  });
  at(2, '#ffd34d', () => {
    g.beginPath(); g.arc(0, 0, 44, 0, 7); g.stroke();
    for (let i = 0; i < 16; i++) { g.save(); g.rotate(i * Math.PI / 8); g.beginPath(); if (i % 2) { g.moveTo(0, -56); g.quadraticCurveTo(12, -76, 0, -90); g.quadraticCurveTo(-10, -100, 0, -112); } else { g.moveTo(-9, -54); g.lineTo(0, -112); g.lineTo(9, -54); } g.stroke(); g.restore(); }
  });
  at(3, '#79dcff', () => {
    g.beginPath(); g.moveTo(-112, -30); g.quadraticCurveTo(-50, -74, -6, 0); g.quadraticCurveTo(44, -84, 112, -46); g.quadraticCurveTo(56, -40, 22, 26); g.lineTo(44, 60); g.lineTo(0, 40); g.quadraticCurveTo(-50, -24, -112, -30); g.stroke();
  });
  g.fillStyle = 'rgba(0,0,0,.4)'; for (let y = 0; y < 256; y += 6) g.fillRect(0, y, 1024, 2);
  return tex(c, { repeat: false });
}

/* ---------- Suelo ---------- */
export function cityBlock() {          // una manzana de 90 m con sus calles
  const S = 1024, r = rng(11), k = S / 90;
  const [c, g] = canvas(S, S, '#30343a'), [e, h] = canvas(S, S, '#000');
  grime(g, S, S, r, 500, 0.05);
  g.fillStyle = '#77756f'; g.fillRect(8 * k, 8 * k, 74 * k, 74 * k);
  g.strokeStyle = 'rgba(0,0,0,.2)'; g.lineWidth = 1; for (let i = 8; i < 82; i += 1.5) { g.beginPath(); g.moveTo(i * k, 8 * k); g.lineTo(i * k, 82 * k); g.moveTo(8 * k, i * k); g.lineTo(82 * k, i * k); g.stroke(); }
  g.fillStyle = '#55554f'; g.fillRect(12 * k, 12 * k, 66 * k, 66 * k);
  g.fillStyle = '#d9d4b8'; for (let i = 10; i < 80; i += 6) { g.fillRect(i * k, 0, 3 * k, 3); g.fillRect(0, i * k, 3, 3 * k); }
  for (let i = 0; i < 7; i++) { g.fillRect((i * 2 + 1 - 8) * k + 0, 9 * k, k, 0); }
  for (let i = 14; i < 80; i += 16) for (const s of [6, 84]) for (const [x, y] of [[i, s], [s, i]]) {
    const q = h.createRadialGradient(x * k, y * k, 0, x * k, y * k, 6.5 * k); q.addColorStop(0, 'rgba(255,190,110,.8)'); q.addColorStop(1, 'rgba(255,150,70,0)'); h.fillStyle = q; h.fillRect((x - 7) * k, (y - 7) * k, 14 * k, 14 * k);
  }
  for (let i = 0; i < 26; i++) {       // tránsito a nivel de calle
    const p = 8 + r() * 74, dir = r() < 0.5, hor = r() < 0.5, o = dir ? 3 : 87;
    h.fillStyle = dir ? '#ff3b2f' : '#f4f8ff'; if (hor) h.fillRect(p * k, o * k, 2.2 * k, 1.1 * k); else h.fillRect(o * k, p * k, 1.1 * k, 2.2 * k);
  }
  return { map: tex(c), emissiveMap: tex(e) };
}
export function grass() { const r = rng(3), [c, g] = canvas(256, 256, '#8f9c74'); for (let i = 0; i < 5000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '40,60,20' : '190,205,130'},${r() * 0.35})`; g.fillRect(r() * 256, r() * 256, 1 + r() * 2, 2 + r() * 4); } return tex(c); }
export function sand() { const r = rng(4), [c, g] = canvas(256, 256, '#dccaa2'); for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '120,95,60' : '255,250,225'},${r() * 0.25})`; g.fillRect(r() * 256, r() * 256, 2, 2); } return tex(c); }
export function waterNormal() {
  const S = 256, r = rng(8), H = new Float32Array(S * S), w = [];
  for (let i = 0; i < 26; i++) w.push([Math.round((r() - 0.5) * 26), Math.round((r() - 0.5) * 26), r() * 6.28, 0.4 + r()]);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { let v = 0; for (const [a, b, p, m] of w) v += Math.sin((a * x + b * y) / S * 6.2832 + p) * m / (2 + Math.hypot(a, b) * 0.35); H[y * S + x] = v; }
  const [c, g] = canvas(S, S), im = g.createImageData(S, S);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const i = y * S + x, dx = H[y * S + (x + 1) % S] - H[i], dy = H[((y + 1) % S) * S + x] - H[i];
    im.data[i * 4] = 128 - dx * 170; im.data[i * 4 + 1] = 128 - dy * 170; im.data[i * 4 + 2] = 235; im.data[i * 4 + 3] = 255;
  }
  g.putImageData(im, 0, 0); return tex(c, { srgb: false });
}

/* ---------- Pista ---------- */
export function trackFloor(colA, colB, light) {
  const S = 1024, r = rng(21), [c, g] = canvas(S, S, light ? '#68737c' : '#4a535d'), [e, h] = canvas(S, S, '#000'), [q, o] = canvas(S, S, '#008c50');
  grime(g, S, S, r, 500, 0.05);
  const hex = (G, x0, x1, R, st, lw, fill) => {
    G.save(); G.beginPath(); G.rect(x0, 0, x1 - x0, S); G.clip(); G.strokeStyle = st; G.lineWidth = lw;
    const H = S / 32, W = H * 1.1547;
    for (let i = -1; i * W * 0.75 < S + W; i++) for (let j = -1; j < 34; j++) {
      const cx = i * W * 0.75, cy = (j + (i & 1) * 0.5) * H; G.beginPath();
      for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; G[k ? 'lineTo' : 'moveTo'](cx + Math.cos(a) * W * 0.5 * R, cy + Math.sin(a) * W * 0.5 * R); }
      G.closePath(); if (fill && r() < 0.05) { G.fillStyle = fill; G.fill(); } G.stroke();
    } G.restore();
  };
  // franja central lisa, carriles de malla hexagonal
  for (const [a, b] of [[90, 400], [624, 934]]) {
    g.fillStyle = light ? '#46515b' : '#2f3943'; g.fillRect(a, 0, b - a, S);
    o.fillStyle = '#005590'; o.fillRect(a, 0, b - a, S);
    hex(g, a, b, 0.92, 'rgba(160,185,205,.42)', 2);
    hex(h, a, b, 0.92, colA + '30', 2, colA + '66');
  }
  g.fillStyle = 'rgba(0,0,0,.4)'; for (const y of [0, 512]) g.fillRect(0, y, S, 5);
  for (const x of [512]) { g.fillStyle = '#c9d2d8'; for (let y = 0; y < S; y += 256) g.fillRect(x - 5, y + 40, 10, 130); }
  // bordes luminosos recortados
  const edge = (G, col, lw) => { G.strokeStyle = col; G.lineWidth = lw; for (const s of [1, -1]) { G.beginPath(); const X = v => s > 0 ? v : S - v; G.moveTo(X(84), 0); G.lineTo(X(84), 380); G.lineTo(X(130), 440); G.lineTo(X(130), 584); G.lineTo(X(84), 644); G.lineTo(X(84), S); G.stroke(); } };
  edge(g, '#e8f4fa', 9); edge(h, colA, 9);
  h.fillStyle = colB; for (const X of [410, 608]) h.fillRect(X, 0, 6, 420); g.fillStyle = '#ddd'; for (const X of [410, 608]) g.fillRect(X, 0, 6, 420);
  // franjas diagonales gastadas junto al borde
  g.save(); g.fillStyle = 'rgba(240,185,40,.6)'; for (const X of [8, 948]) for (let y = 0; y < S; y += 64) { g.beginPath(); g.moveTo(X, y + 40); g.lineTo(X + 64, y); g.lineTo(X + 64, y + 26); g.lineTo(X, y + 66); g.fill(); } g.restore();
  for (let i = 0; i < 60; i++) { g.strokeStyle = `rgba(0,0,0,${r() * 0.3})`; g.lineWidth = 2 + r() * 7; const x = 100 + r() * 820; g.beginPath(); g.moveTo(x, 0); g.lineTo(x, S); g.stroke(); }
  return { map: tex(c), emissiveMap: tex(e), orm: tex(q, { srgb: false }) };
}
export function trackWall(col, light) {
  const [c, g] = canvas(512, 128, light ? '#aeb8bf' : '#59636d'), [e, h] = canvas(512, 128, '#000'), r = rng(31);
  grime(g, 512, 128, r, 160, 0.09);
  g.fillStyle = '#1b2129'; g.fillRect(0, 88, 512, 40);
  for (let i = 0; i < 4; i++) { g.fillStyle = 'rgba(0,0,0,.5)'; g.fillRect(i * 128, 0, 3, 128); g.fillStyle = '#252c35'; g.fillRect(i * 128 + 18, 26, 92, 40); h.fillStyle = col; h.fillRect(i * 128 + 18, 74, 92, 6); }
  return { map: tex(c), emissiveMap: tex(e) };
}
export function chevron(col) {
  const [c, g] = canvas(256, 128, '#0c1015'); g.fillStyle = col;
  for (let i = 0; i < 2; i++) { const x = i * 128 + 20; g.beginPath(); g.moveTo(x, 14); g.lineTo(x + 44, 14); g.lineTo(x + 92, 64); g.lineTo(x + 44, 114); g.lineTo(x, 114); g.lineTo(x + 48, 64); g.fill(); }
  return tex(c);
}
export function pads() {               // izq: turbo · der: ítem
  const [c, g] = canvas(512, 256, '#000');
  for (let i = 0; i < 3; i++) { g.fillStyle = `rgba(70,190,255,${0.45 + i * 0.27})`; const y = 200 - i * 70; g.beginPath(); g.moveTo(24, y); g.lineTo(128, y - 62); g.lineTo(232, y); g.lineTo(232, y + 34); g.lineTo(128, y - 28); g.lineTo(24, y + 34); g.fill(); }
  g.strokeStyle = '#ffb43a'; g.lineWidth = 12; g.strokeRect(280, 24, 208, 208); g.lineWidth = 8; g.beginPath(); g.moveTo(384, 60); g.lineTo(450, 128); g.lineTo(384, 196); g.lineTo(318, 128); g.closePath(); g.stroke(); g.fillStyle = '#ffd98a'; g.fillRect(368, 112, 32, 32);
  return tex(c, { repeat: false });
}
export function glowDot() { const [c, g] = canvas(64, 64); const q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, '#fff'); q.addColorStop(0.3, 'rgba(255,255,255,.55)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); return tex(c, { repeat: false }); }
export function skyline(seed) {
  const r = rng(seed), [c, g] = canvas(2048, 256), [e, h] = canvas(2048, 256, '#000'); g.fillStyle = '#fff';
  let x = 0; while (x < 2048) {
    const w = 14 + r() * 40, H = 30 + r() * r() * 190; g.fillRect(x, 256 - H, w, H); if (r() < 0.2) g.fillRect(x + w / 2, 256 - H - 24, 2, 24);
    for (let y = 256 - H + 5; y < 252; y += 6) for (let q = x + 3; q < x + w - 3; q += 5) if (r() < 0.3) { h.fillStyle = r() < 0.75 ? '#ffc987' : '#7fe0ff'; h.fillRect(q, y, 2, 2); }
    x += w + (r() < 0.3 ? r() * 22 : 0);
  } return { map: tex(c), emissiveMap: tex(e) };
}
