// Any figure turning about its centre in n dimensions, with all its turns at once and never stopping.
// The place decides the turns: n - 1 fill the ball. A figure already round in m + 1 dimensions needs m fewer.
(function (root) {
  'use strict';
  const GRAIN = .04, SIDE = 257, REACH = 1.125, LIFTS = ['recto', 'punta', 'redondo'], MAX = 6;
  const ring = (n, f) => Array.from({ length: n }, (_, i) => f(i, i / n * 2 * Math.PI));
  const OUTLINES = {
    cuadrado: { pts: [[1, 1], [-1, 1], [-1, -1], [1, -1]] }, triangulo: { pts: ring(3, (i, a) => [Math.cos(a), Math.sin(a)]) },
    estrella: { pts: ring(10, (i, a) => [Math.cos(a) * (i % 2 ? .42 : 1), Math.sin(a) * (i % 2 ? .42 : 1)]) },
    corazon: { pts: ring(60, (i, a) => [16 * Math.sin(a) ** 3, 13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)]) },
    disco: { pts: ring(96, (i, a) => [Math.cos(a), Math.sin(a)]), round: true },
  };
  function random(s) { return () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function ballPoint(n, r) {
    const x = Array.from({ length: n }, () => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r())), s = r() ** (1 / n) / Math.hypot(...x); return x.map(v => v * s);
  }
  // Centre of the smallest circle around the points: from it the farthest tips touch the ball.
  function centre(p) {
    let c = [0, 0], r = -1; const out = q => Math.hypot(q[0] - c[0], q[1] - c[1]) > r + 1e-9;
    const two = (a, b) => { c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; r = Math.hypot(a[0] - b[0], a[1] - b[1]) / 2; };
    const three = (a, b, d) => {
      const x = b[0] - a[0], y = b[1] - a[1], u = d[0] - a[0], v = d[1] - a[1], z = 2 * (x * v - y * u); if (Math.abs(z) < 1e-12) return;
      const e = x * x + y * y, f = u * u + v * v; c = [a[0] + (v * e - y * f) / z, a[1] + (x * f - u * e) / z]; r = Math.hypot(a[0] - c[0], a[1] - c[1]);
    };
    for (let i = 0; i < p.length; i++) if (out(p[i])) { c = p[i]; r = 0; for (let j = 0; j < i; j++) if (out(p[j])) { two(p[i], p[j]); for (let k = 0; k < j; k++) if (out(p[k])) three(p[i], p[j], p[k]); } }
    return c;
  }
  // Signed distance from the drawing to every node of a net: negative inside.
  function net(p) {
    const g = new Float32Array(SIDE * SIDE);
    for (let j = 0; j < SIDE; j++) for (let i = 0; i < SIDE; i++) {
      const x = (i / (SIDE - 1) * 2 - 1) * REACH, y = (j / (SIDE - 1) * 2 - 1) * REACH; let d = 9, s = false;
      for (let a = 0, b = p.length - 1; a < p.length; b = a++) {
        const [x1, y1] = p[a], [x2, y2] = p[b], u = x2 - x1, v = y2 - y1, t = Math.max(0, Math.min(1, ((x - x1) * u + (y - y1) * v) / (u * u + v * v || 1)));
        d = Math.min(d, (x - x1 - t * u) ** 2 + (y - y1 - t * v) ** 2); if ((y1 > y) !== (y2 > y) && x < u * (y - y1) / v + x1) s = !s;
      }
      g[j * SIDE + i] = s ? -Math.sqrt(d) : Math.sqrt(d);
    }
    return g;
  }
  function far(g, x, y) {
    // beyond the net: as far as its border, and the rest of the way
    const px = Math.max(-REACH, Math.min(REACH, x)), py = Math.max(-REACH, Math.min(REACH, y)), rest = Math.abs(x - px) + Math.abs(y - py);
    const a = (px / REACH + 1) / 2 * (SIDE - 1), b = (py / REACH + 1) / 2 * (SIDE - 1), i = Math.min(SIDE - 2, a | 0), j = Math.min(SIDE - 2, b | 0);
    const u = a - i, v = b - j, k = j * SIDE + i; return (g[k] * (1 - u) + g[k + 1] * u) * (1 - v) + (g[k + SIDE] * (1 - u) + g[k + SIDE + 1] * u) * v + rest;
  }
  // k dimensions of body: the drawing (2) and how it goes up into the others: straight, to a point or round.
  function figure(outline, k, lift, n) {
    const c = centre(outline.pts); let p = outline.pts.map(q => [q[0] - c[0], q[1] - c[1]]), r = 0, tip = p[0];
    for (const q of p) if (Math.hypot(...q) > r + 1e-9) { r = Math.hypot(...q); tip = q; }
    const u = tip[0] / r, v = tip[1] / r, H = lift === 'recto' && k > 2 ? Math.SQRT1_2 / Math.sqrt(1 + (k - 2) / 2) : 0, s = H ? H * Math.SQRT2 : 1;
    p = p.map(q => [(q[0] * u + q[1] * v) / r * s, (q[1] * u - q[0] * v) / r * s]); const g = net(p);
    const both = p.some(q => Math.hypot(q[0] + s, q[1]) < .01), flat = k === 2; let star = true; for (let t = 0; t <= 1; t += .01) if (far(g, t * s, 0) > .006) star = false;
    // round contact with the ball: a whole great sphere of dimension m
    let m = 0; if (star) { if (outline.round && (flat || lift === 'punta')) m = 1; else if (lift === 'redondo' && !flat) m = outline.round ? k - 1 : both ? k - 2 : 0; }
    // axes: first the tip, then the ones where it is already round, then the rest
    const unit = i => Array.from({ length: n }, (_, j) => +(i === j)), ups = Array.from({ length: k - 2 }, (_, i) => i + 2), outs = Array.from({ length: n - k }, (_, i) => i + k);
    const first = unit(0); if (H) { first[0] = s; for (const i of ups) first[i] = H; }
    const frame = []; for (const e of [first, ...(outline.round ? [1, ...ups] : [...ups, 1]).map(unit), ...outs.map(unit)]) {
      const w = [...e]; for (const f of frame) { const d = w.reduce((a, x, i) => a + x * f[i], 0); for (let i = 0; i < n; i++) w[i] -= d * f[i]; }
      const l = Math.hypot(...w); if (l > 1e-6) frame.push(w.map(x => x / l));
    }
    for (let i = 0; frame.length < n; i++) { const w = unit(i); for (const f of frame) { const d = w.reduce((a, x, j) => a + x * f[j], 0); for (let j = 0; j < n; j++) w[j] -= d * f[j]; } const l = Math.hypot(...w); if (l > .1) frame.push(w.map(x => x / l)); }
    const turns = []; if (star) for (let j = m; j < n - 1; j++) turns.push([j, j + 1]); else for (let d = 1; d < n; d++) for (let j = 0; j + d < n; j++) turns.push([j, j + d]);
    // the turns a round figure does not need: they carry it over itself, and are there to be seen
    const extra = star ? Array.from({ length: m }, (_, j) => [j, j + 1]) : [];
    return { pts: p, k, n, lift, H, s, g, star, frame, turns, extra, hole: star ? 0 : Math.max(0, far(g, 0, 0)), round: !!outline.round, m };
  }
  function inside(f, x, e) {
    let q = 0, o = 0; for (let i = f.k; i < f.n; i++) o += x[i] * x[i]; if (o > e * e) return false;
    if (f.k === 2) return far(f.g, x[0], x[1]) <= e;
    if (f.H) { for (let i = 2; i < f.k; i++) if (Math.abs(x[i]) > f.H + e) return false; return far(f.g, x[0], x[1]) <= e; }
    if (f.lift === 'punta') for (let i = 2; i < f.k; i++) q += Math.abs(x[i]); else { for (let i = 2; i < f.k; i++) q += x[i] * x[i]; q = Math.sqrt(q); }
    if (q > 1 + e) return false; const t = f.lift === 'punta' ? 1 - q : Math.sqrt(Math.max(0, 1 - q * q)); if (x[0] * x[0] + x[1] * x[1] <= e * e) return true;
    return t > 1e-3 && far(f.g, x[0] / t, x[1] / t) * t <= e;
  }
  // Rows: the axes of the figure seen from the world, after turning by the angles (first turn first).
  function pose(f, angles) {
    const n = f.n, M = Array.from({ length: n }, (_, i) => f.frame.map(r => r[i]));      // column of the figure's axis i, in turning coordinates
    f.turns.forEach(([a, b], j) => { const c = Math.cos(angles[j]), s = Math.sin(angles[j]); for (const v of M) { const x = v[a], y = v[b]; v[a] = c * x - s * y; v[b] = s * x + c * y; } });
    return M;
  }
  const toBody = (f, angles, y) => pose(f, angles).map(r => r.reduce((s, v, i) => s + v * y[i], 0));
  // Angles that carry the part of the figure already round (or its tip) to the direction of y.
  function witness(f, y) {
    const n = f.n, a = []; for (let j = f.m; j < n - 1; j++) { const head = y[j]; a.push(j === n - 2 ? Math.atan2(y[n - 1], head) : Math.atan2(Math.hypot(...y.slice(j + 1)), head)); }
    return a;
  }
  // Speeds with no common measure: powers of the root of x^(d+1) = x + 1 (for d = 1, the golden ratio).
  function speeds(d) { let g = 1.5; for (let i = 0; i < 60; i++) g = (1 + g) ** (1 / (d + 1)); return Array.from({ length: d }, (_, j) => g ** -j); }
  function world(n, N, seed) {
    const r = random(seed), P = new Float64Array(N * n); for (let i = 0; i < N; i++) P.set(ballPoint(n, r), i * n);
    return { n, N, P, hit: new Float64Array(N), angles: new Float64Array(MAX), time: 0, count: 0, reach: N, fig: null, turns: 0 };
  }
  function setFigure(w, f, turns) {
    const all = [...f.turns, ...f.extra], d = Math.min(turns ?? f.turns.length, all.length); w.fig = { ...f, turns: all.slice(0, d) }; w.turns = d; w.speed = speeds(Math.max(1, d)); w.hit.fill(0); w.count = 0; w.time = 0; w.reach = 0;
    for (let i = 0; i < w.N; i++) if (Math.hypot(...w.P.subarray(i * w.n, i * w.n + w.n)) >= f.hole - GRAIN) w.reach++;
  }
  function mark(w) {
    const f = w.fig, n = w.n, M = pose(f, w.angles), x = new Float64Array(n);
    for (let i = 0, o = 0; i < w.N; i++, o += n) { if (w.hit[i]) continue; for (let a = 0; a < n; a++) { let s = 0; for (let b = 0; b < n; b++) s += M[a][b] * w.P[o + b]; x[a] = s; } if (inside(f, x, GRAIN)) { w.hit[i] = w.time || 1e-9; w.count++; } }
  }
  // Moves on without jumping over anything: no point of the figure travels more than one grain between looks.
  function advance(w, dt, pace) {
    const d = w.turns; if (!d) { if (!w.count) mark(w); w.time += dt; return 1; } const total = w.speed.reduce((a, b) => a + b, 0) * pace * dt, steps = Math.max(1, Math.ceil(total / GRAIN));
    for (let i = 0; i < steps; i++) { for (let j = 0; j < d; j++) w.angles[j] += w.speed[j] * pace * dt / steps; w.time += dt / steps; mark(w); } return steps;
  }
  const api = { GRAIN, LIFTS, OUTLINES, random, ballPoint, centre, figure, inside, pose, toBody, witness, speeds, world, setFigure, advance };
  if (typeof module !== 'undefined') module.exports = api; else root.Nucleo = api;
})(this);
