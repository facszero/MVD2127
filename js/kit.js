// Kit: junta miles de piezas en una sola malla por material (pocas llamadas de dibujo).
import * as THREE from 'three';
import { FACADE_M } from './tex.js';

const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _v = new THREE.Vector3(), _c = new THREE.Color();
const cache = {};
const geo = (k, f) => cache[k] || (cache[k] = f());

export class Kit {
  constructor() { this.b = {}; this.stack = [new THREE.Matrix4()]; }
  get top() { return this.stack[this.stack.length - 1]; }
  at(x, y, z, ry, s, f) {
    const m = new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, 0)), new THREE.Vector3(s, s, s));
    this.stack.push(this.top.clone().multiply(m)); f(this); this.stack.pop();
  }
  buf(k) { return this.b[k] || (this.b[k] = { p: [], n: [], u: [], c: [], i: [] }); }
  // geometría genérica
  add(k, g, x, y, z, { rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1, col = '#fff', mul = 1, uv = 1 } = {}) {
    const b = this.buf(k), o = b.p.length / 3, P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv, I = g.index;
    _m.compose(_p.set(x, y, z), _q.setFromEuler(_e.set(rx, ry, rz)), _s.set(sx, sy, sz)).premultiply(this.top);
    const nm = new THREE.Matrix3().getNormalMatrix(_m); _c.set(col).multiplyScalar(mul);
    for (let i = 0; i < P.count; i++) {
      _v.fromBufferAttribute(P, i).applyMatrix4(_m); b.p.push(_v.x, _v.y, _v.z);
      _v.fromBufferAttribute(N, i).applyMatrix3(nm).normalize(); b.n.push(_v.x, _v.y, _v.z);
      b.u.push(U ? U.getX(i) * uv : 0, U ? U.getY(i) * uv : 0); b.c.push(_c.r, _c.g, _c.b);
    }
    if (I) for (let i = 0; i < I.count; i++) b.i.push(o + I.getX(i)); else for (let i = 0; i < P.count; i++) b.i.push(o + i);
    return this;
  }
  // caja apoyada en y (la base), UV a escala real
  box(k, x, y, z, w, h, d, col = '#fff', o = {}) {
    const g = new THREE.BoxGeometry(w, h, d), U = g.attributes.uv, dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
    for (let f = 0; f < 6; f++) for (let i = 0; i < 4; i++) U.setXY(f * 4 + i, U.getX(f * 4 + i) * dims[f][0] / 5, U.getY(f * 4 + i) * dims[f][1] / 5);
    this.add(k, g, x, y + h / 2, z, { col, ...o }); g.dispose(); return this;
  }
  cyl(k, x, y, z, r0, r1, h, col = '#fff', n = 12, o = {}) { const g = new THREE.CylinderGeometry(r1, r0, h, n); this.add(k, g, x, y + h / 2, z, { col, ...o }); g.dispose(); return this; }
  dome(k, x, y, z, r, sy, col = '#fff', n = 14, o = {}) { this.add(k, geo('dome' + n, () => new THREE.SphereGeometry(1, n, 7, 0, 6.2832, 0, 1.5708)), x, y, z, { sx: r, sy: r * sy, sz: r, col, ...o }); return this; }
  ball(k, x, y, z, r, col = '#fff', o = {}) { this.add(k, geo('ball', () => new THREE.SphereGeometry(1, 12, 9)), x, y, z, { sx: r, sy: r, sz: r, col, ...o }); return this; }
  tor(k, x, y, z, R, r, col = '#fff', o = {}, arc = 6.2832, n = 32) { const g = new THREE.TorusGeometry(R, r, 6, n, arc); this.add(k, g, x, y, z, { col, ...o }); g.dispose(); return this; }
  lathe(k, x, y, z, pts, col = '#fff', n = 16, o = {}) { const g = new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), n); this.add(k, g, x, y, z, { col, ...o }); g.dispose(); return this; }
  ext(k, x, y, z, pts, depth, col = '#fff', o = {}, holes = []) {
    const s = pts instanceof THREE.Shape ? pts : new THREE.Shape(pts.map(p => new THREE.Vector2(p[0], p[1]))); s.holes.push(...holes);
    const g = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: false, curveSegments: 14 }); g.translate(0, 0, -depth / 2);
    this.add(k, g, x, y, z, { col, uv: 0.2, ...o }); g.dispose(); return this;
  }
  // barra entre dos puntos
  bar(k, a, b, r, col = '#fff', mul = 1, n = 5) {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), L = A.distanceTo(B), g = new THREE.CylinderGeometry(r, r, L, n);
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize()); g.applyQuaternion(q);
    this.add(k, g, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2, { col, mul }); g.dispose(); return this;
  }
  // volumen con fachada en las 4 caras (UV en módulos reales) y azotea aparte; base oscurecida
  bld(k, x, y, z, w, h, d, col = '#fff', { ry = 0, roof = '#5a5d60', dark = 0.45, off = 0, rk = 'stone' } = {}) {
    const b = this.buf(k); _m.compose(_p.set(x, y, z), _q.setFromEuler(_e.set(0, ry, 0)), _s.set(1, 1, 1)).premultiply(this.top);
    const nm = new THREE.Matrix3().getNormalMatrix(_m); _c.set(col); const X = w / 2, Z = d / 2, q = off * 0.125;
    for (const [ax, az, bx, bz, nx, nz, L] of [[-X, Z, X, Z, 0, 1, w], [X, Z, X, -Z, 1, 0, d], [X, -Z, -X, -Z, 0, -1, w], [-X, -Z, -X, Z, -1, 0, d]]) {
      const o = b.p.length / 3, us = Math.max(1, Math.round(L / 3.3)) / 8, vs = Math.max(1, Math.round(h / 3.3)) / 8;
      for (const [px, py, pz, u, v] of [[ax, 0, az, 0, 0], [bx, 0, bz, us, 0], [bx, h, bz, us, vs], [ax, h, az, 0, vs]]) {
        _v.set(px, py, pz).applyMatrix4(_m); b.p.push(_v.x, _v.y, _v.z); _v.set(nx, 0, nz).applyMatrix3(nm).normalize(); b.n.push(_v.x, _v.y, _v.z);
        b.u.push(u + q, v + q); const s = py ? 1 : dark; b.c.push(_c.r * s, _c.g * s, _c.b * s);
      } b.i.push(o, o + 1, o + 2, o, o + 2, o + 3);
    }
    if (roof) this.box(rk, x + 0, y + h - 0.2, z, w + 0.6, 0.9, d + 0.6, roof, { ry });
    return this;
  }
  // cilindro con fachada
  rbld(k, x, y, z, r, h, col = '#fff', n = 14, a0 = 0, a1 = 6.2832) {
    const g = new THREE.CylinderGeometry(r, r, h, n, 1, true, a0, a1 - a0), U = g.attributes.uv;
    const us = Math.max(1, Math.round(r * (a1 - a0) / 3.3)) / 8, vs = Math.round(h / 3.3) / 8; for (let i = 0; i < U.count; i++) U.setXY(i, U.getX(i) * us, U.getY(i) * vs);
    this.add(k, g, x, y + h / 2, z, { col }); g.dispose(); return this;
  }
  // cuadrante de atlas; (u0,v0,u1,v1)
  quad(k, x, y, z, w, h, uv, { ry = 0, rx = 0, mul = 1, col = '#fff' } = {}) {
    const g = new THREE.PlaneGeometry(w, h), U = g.attributes.uv; for (let i = 0; i < 4; i++) U.setXY(i, uv[0] + (uv[2] - uv[0]) * U.getX(i), uv[1] + (uv[3] - uv[1]) * U.getY(i));
    this.add(k, g, x, y, z, { ry, rx, mul, col }); g.dispose(); return this;
  }
  signH(i, x, y, z, w, ry, mul = 1.6) { const c = i % 4, r = (i / 4) | 0; return this.quad('sign', x, y, z, w, w / 2, [c / 4, 1 - (r + 1) / 8, (c + 1) / 4, 1 - r / 8], { ry, mul }); }
  signV(i, x, y, z, h, ry, mul = 1.8) { return this.quad('sign', x, y, z, h / 4, h, [i / 8, 0, (i + 1) / 8, 0.5], { ry, mul }); }
  geometry(k) {
    const b = this.b[k], g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(b.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(b.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(b.u, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(b.c, 3)); g.setIndex(b.i);
    return g;
  }
  build(mats, parent) {
    for (const k in this.b) { if (!this.b[k].p.length) continue; const m = new THREE.Mesh(this.geometry(k), mats[k]); m.name = k; m.castShadow = !['glow', 'holo', 'sign'].includes(k); m.receiveShadow = m.castShadow; parent.add(m); }
    this.b = {}; return parent;
  }
}
