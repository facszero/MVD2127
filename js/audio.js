// Todo el sonido es sintetizado: motor, efectos y una base de candombe con bajo de sintetizador.
let A, out, mus, fx, noise, eng, on = { mus: 0.55, fx: 0.8 }, next = 0, step = 0, timer, inten = 0;
export const audio = {
  init() {
    if (A) { A.resume(); return; } const C = window.AudioContext || window.webkitAudioContext; if (!C) return; A = new C(); out = A.createDynamicsCompressor(); out.threshold.value = -14; out.connect(A.destination);
    mus = A.createGain(); mus.gain.value = on.mus * 0.6; mus.connect(out); fx = A.createGain(); fx.gain.value = on.fx; fx.connect(out);
    noise = A.createBuffer(1, A.sampleRate * 2, A.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    const g = A.createGain(), lp = A.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 700; g.gain.value = 0; lp.connect(g); g.connect(fx);
    const os = [['sawtooth', 1, 0.3], ['square', 0.5, 0.22], ['sawtooth', 2.01, 0.1]].map(([t, m, v]) => { const o = A.createOscillator(), q = A.createGain(); o.type = t; q.gain.value = v; o.connect(q); q.connect(lp); o.start(); return [o, m]; });
    const w = A.createBufferSource(), wf = A.createBiquadFilter(), wg = A.createGain(); w.buffer = noise; w.loop = true; wf.type = 'bandpass'; wf.Q.value = 0.6; wg.gain.value = 0; w.connect(wf); wf.connect(wg); wg.connect(fx); w.start(); eng = { g, lp, os, wf, wg };
    next = A.currentTime + 0.1; timer = setInterval(seq, 60); document.addEventListener('visibilitychange', () => (document.hidden ? A.suspend() : A.resume()));
  },
  vol(k, v) { on[k] = v; if (A) (k === 'mus' ? mus : fx).gain.setTargetAtTime(v * (k === 'mus' ? 0.6 : 1), A.currentTime, 0.1); }, get vols() { return on; },
  motor(q, boost, tono = 1, activo = true) { if (!A) return; const t = A.currentTime, f = (46 + q * 120 + (boost ? 34 : 0)) * tono; eng.os.forEach(([o, m]) => o.frequency.setTargetAtTime(f * m, t, 0.06)); eng.lp.frequency.setTargetAtTime(280 + q * 1500 + (boost ? 1400 : 0), t, 0.08); eng.g.gain.setTargetAtTime(activo ? 0.09 + q * 0.07 : 0, t, 0.1); eng.wf.frequency.setTargetAtTime(420 + q * 2100, t, 0.1); eng.wg.gain.setTargetAtTime(activo ? q * q * 0.2 + (boost ? 0.12 : 0) : 0, t, 0.1); },
  intensidad(v) { inten = v; },
  fx(k) {
    if (!A) return; const t = A.currentTime; const ns = (dur, f0, f1, g, ty = 'bandpass') => { const s = A.createBufferSource(), f = A.createBiquadFilter(), q = A.createGain(); s.buffer = noise; f.type = ty; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(f1, t + dur); q.gain.setValueAtTime(g, t); q.gain.exponentialRampToValueAtTime(0.001, t + dur); s.connect(f); f.connect(q); q.connect(fx); s.start(t, Math.random()); s.stop(t + dur); }, to = (f0, f1, dur, g, ty = 'sine', d = 0) => { const o = A.createOscillator(), q = A.createGain(); o.type = ty; o.frequency.setValueAtTime(f0, t + d); o.frequency.exponentialRampToValueAtTime(f1, t + d + dur); q.gain.setValueAtTime(g, t + d); q.gain.exponentialRampToValueAtTime(0.001, t + d + dur); o.connect(q); q.connect(fx); o.start(t + d); o.stop(t + d + dur); };
    ({ boost: () => { ns(0.9, 500, 4200, 0.5); to(110, 440, 0.6, 0.2, 'sawtooth'); }, muro: () => { ns(0.25, 2600, 500, 0.5); to(140, 50, 0.2, 0.3, 'square'); }, toque: () => ns(0.12, 1500, 600, 0.35), item: () => { to(660, 660, 0.09, 0.2, 'triangle'); to(990, 990, 0.16, 0.2, 'triangle', 0.08); }, tiro: () => { ns(0.5, 3000, 500, 0.4); to(900, 160, 0.35, 0.18, 'sawtooth'); }, boom: () => { ns(1.1, 1200, 60, 0.9, 'lowpass'); to(120, 28, 0.7, 0.6); }, escudo: () => to(220, 880, 0.5, 0.2, 'triangle'), viento: () => ns(1.6, 300, 2600, 0.6), cuenta: () => to(440, 440, 0.18, 0.28, 'square'), ya: () => to(880, 880, 0.55, 0.3, 'square'), vuelta: () => [523, 659, 784].forEach((f, i) => to(f, f, 0.18, 0.18, 'triangle', i * 0.09)), alerta: () => [0, 0.14, 0.28].forEach(d => to(1250, 1250, 0.08, 0.2, 'square', d)), ui: () => to(520, 700, 0.06, 0.1, 'triangle'), fin: () => [392, 523, 659, 784, 1046].forEach((f, i) => to(f, f, 0.4, 0.2, 'triangle', i * 0.12)) })[k]?.();
  },
};
function drum(t, f, dur, g, n = 0) { const o = A.createOscillator(), q = A.createGain(); o.frequency.setValueAtTime(f * 1.7, t); o.frequency.exponentialRampToValueAtTime(f, t + 0.03); q.gain.setValueAtTime(g, t); q.gain.exponentialRampToValueAtTime(0.001, t + dur); o.connect(q); q.connect(mus); o.start(t); o.stop(t + dur); if (n) hit(t, 1800, 0.05, n); }
function hit(t, f, dur, g) { const s = A.createBufferSource(), b = A.createBiquadFilter(), q = A.createGain(); s.buffer = noise; b.type = 'bandpass'; b.frequency.value = f; b.Q.value = 1.4; q.gain.setValueAtTime(g, t); q.gain.exponentialRampToValueAtTime(0.001, t + dur); s.connect(b); b.connect(q); q.connect(mus); s.start(t, Math.random()); s.stop(t + dur); }
function syn(t, f, dur, g, ty, cut) { const o = A.createOscillator(), b = A.createBiquadFilter(), q = A.createGain(); o.type = ty; o.frequency.value = f; b.type = 'lowpass'; b.Q.value = 5; b.frequency.setValueAtTime(cut, t); b.frequency.exponentialRampToValueAtTime(cut * 0.25 + 60, t + dur); q.gain.setValueAtTime(g, t); q.gain.setTargetAtTime(0, t + dur * 0.6, dur * 0.2); o.connect(b); b.connect(q); q.connect(mus); o.start(t); o.stop(t + dur * 1.6); }
const N = m => 440 * 2 ** ((m - 69) / 12), AC = [[45, [57, 60, 64, 69]], [41, [57, 60, 65, 69]], [43, [55, 59, 62, 67]], [40, [56, 59, 64, 68]]];
function seq() { // semicorcheas a 124 bpm: madera, chico, repique, piano + bajo y arpegio
  if (!A || A.state !== 'running') return; const S = 60 / 124 / 4; if (next < A.currentTime - 0.3) next = A.currentTime + 0.05;
  while (next < A.currentTime + 0.2) {
    const i = step % 16, bar = (step / 16) | 0, t = next + (i % 4 === 1 ? 0.006 : i % 4 === 3 ? -0.006 : 0), [b, ch] = AC[(bar >> 1) % 4], full = inten > 0.3 || bar % 16 > 3;
    if ([0, 3, 6, 10, 12].includes(i)) hit(t, 2600, 0.05, 0.4); if (i % 4) drum(t, 330, 0.09, i % 4 === 2 ? 0.16 : 0.22, 0.1); // chico calla en el tiempo
    if (full && [0, 3, 6, 7, 10, 12, 15].includes(i)) drum(t, i === 12 || i === 0 ? 92 : 118, 0.26, i === 12 ? 0.6 : 0.42, 0.06); if (full && ([2, 5, 8, 11, 14].includes(i) || (bar % 4 === 3 && i > 11))) drum(t, 215, 0.12, 0.17, 0.16);
    if (inten > 0 && i % 4 === 0) drum(t, 52, 0.2, 0.75); if (i % 2 === 0 || inten > 0.5) syn(t, N(b - 12 + ([0, 0, 12, 0, 7, 0, 12, 10][(step >> 1) % 8])), S * 1.5, 0.2, 'sawtooth', 500 + inten * 900); if (full && [0, 3, 5, 8, 11, 14].includes(i)) syn(t, N(ch[(step * 3) % 4] + 12), S * 2, 0.055, 'square', 2400); if (i === 0 && bar % 2 === 0) for (const n of ch) syn(t, N(n), S * 28, 0.03, 'sawtooth', 1300);
    next += S; step++;
  }
}
