// Run: node --test vivo/
const test = require('node:test'), ok = require('node:assert'), N = require('./nucleo.js');
const world = (o, k, lift, n, turns) => { const w = N.world(n, 1500, 7); N.setFigure(w, N.figure(o, k, lift, n), turns); return w; };
const run = (w, s) => { for (let i = 0; i < s * 30; i++) N.advance(w, 1 / 30, 2); return w.count / w.reach; };
const S = N.OUTLINES;
test('the turns a round figure does not need still move it, and it fills all the same', () => {
  for (const [k, n] of [[3, 3], [3, 4], [2, 3], [4, 4]]) {
    const f = N.figure(N.OUTLINES.disco, k, k > 2 ? 'redondo' : 'recto', n); ok.equal(f.turns.length + f.extra.length, n - 1);
    const w = N.world(n, 800, 5); N.setFigure(w, f, n - 1); for (let i = 0; i < 3000 && w.count < w.reach; i++) N.advance(w, .04, 1); ok.equal(w.count, w.reach); ok.ok(w.angles.slice(0, n - 1).every(a => a > 0));
  }
});
test('how many turns: the place decides, and roundness saves turns', () => {
  const t = (o, k, l, n) => N.figure(S[o], k, l, n).turns.length;
  ok.equal(t('cuadrado', 2, 'recto', 2), 1); ok.equal(t('cuadrado', 3, 'recto', 3), 2); ok.equal(t('cuadrado', 3, 'recto', 4), 3);
  ok.equal(t('cuadrado', 4, 'recto', 4), 3); ok.equal(t('estrella', 2, 'recto', 4), 3); ok.equal(t('disco', 2, 'recto', 3), 1);
  ok.equal(t('disco', 3, 'redondo', 4), 1); ok.equal(t('disco', 3, 'redondo', 3), 0);
});
test('every figure is centred, its tip touches the ball and the pole is that tip', () => {
  for (const o in S) for (const l of N.LIFTS) for (const k of [2, 3, 4]) {
    const f = N.figure(S[o], k, l, 4), tip = f.frame[0]; ok.ok(Math.abs(Math.hypot(...tip) - 1) < 1e-9);
    ok.ok(N.inside(f, tip, .02), `${o} ${l} ${k}`); ok.ok(!N.inside(f, tip.map(x => x * 1.05), .02));
    for (let a = 0; a < 4; a++) for (let b = 0; b < 4; b++) ok.ok(Math.abs(f.frame[a].reduce((s, x, i) => s + x * f.frame[b][i], 0) - (a === b)) < 1e-9);
  }
});
test('witness: for every point there are angles that bring a star-shaped figure to it', () => {
  const r = N.random(3);
  for (const n of [2, 3, 4]) for (const o in S) for (const l of N.LIFTS) for (let k = 2; k <= n; k++) {
    const f = N.figure(S[o], k, l, n); if (!f.star) continue;
    for (let i = 0; i < 60; i++) { const y = N.ballPoint(n, r); ok.ok(N.inside(f, N.toBody(f, N.witness(f, y), y), .02), `${o} ${l} ${k} in ${n}`); }
  }
});
test('one motion without stops fills the ball', () => {
  ok.ok(run(world(S.cuadrado, 2, 'recto', 2), 20) > .999); ok.ok(run(world(S.cuadrado, 3, 'recto', 3), 90) > .99);
});
test('with one turn less it never fills, however long it runs', () => {
  const a = world(S.cuadrado, 3, 'recto', 4, 2), x = run(a, 150), y = run(a, 150); ok.ok(y < .9 && y - x < .02, `${x} ${y}`);
});
test('changing the figure does not stop or restart the motion', () => {
  const w = world(S.cuadrado, 3, 'recto', 4); run(w, 5); const a = [...w.angles]; N.setFigure(w, N.figure(S.estrella, 3, 'punta', 4)); ok.deepEqual([...w.angles], a); ok.equal(w.count, 0);
  N.advance(w, 1 / 30, 2); ok.ok(w.angles[0] > a[0]);
});
test('a hollow drawing leaves the hole and uses every turn', () => {
  const c = []; for (let i = 0; i <= 40; i++) { const a = .6 + i / 40 * 5.1; c.push([Math.cos(a), Math.sin(a)]); } for (let i = 40; i >= 0; i--) { const a = .6 + i / 40 * 5.1; c.push([.6 * Math.cos(a), .6 * Math.sin(a)]); }
  const w = world({ pts: c }, 2, 'recto', 3); ok.equal(w.fig.star, false); ok.equal(w.fig.turns.length, 3); ok.ok(w.reach < w.N); const p = run(w, 90); ok.ok(p > .97, String(p));
  for (let i = 0; i < w.N; i++) if (w.hit[i]) ok.ok(Math.hypot(...w.P.subarray(i * 3, i * 3 + 3)) > .5);
});
