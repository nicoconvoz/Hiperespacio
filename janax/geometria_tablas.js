// The tables geometria.py puts into Janax, taken from the engine of the page: same points, frames, turns and speeds.
const M = require('../vivo/nucleo.js'), n4 = v => [...v, 0, 0, 0].slice(0, 4), marcos = [];
// class of drawing: 0 any, 1 the same seen from behind, 2 a disc
const CLASE = [M.OUTLINES.triangulo, M.OUTLINES.cuadrado, M.OUTLINES.disco];
for (const n of [2, 3, 4]) for (const k of [2, 3, 4]) for (const lift of M.LIFTS) for (const o of CLASE) {
  if (k > n) { marcos.push({ m: Array(16).fill(0), justos: 0, si: [], no: [] }); continue; }
  const f = M.figure(o, k, lift, n), no = []; for (let d = 1; d < n; d++) for (let j = 0; j + d < n; j++) no.push([j, j + d]);
  marcos.push({ m: [0, 1, 2, 3].flatMap(i => i < n ? n4(f.frame.map(r => r[i])) : [0, 0, 0, 0]), justos: f.turns.length, si: [...f.turns, ...f.extra], no });
}
const puntos = [2, 3, 4].map(n => { const w = M.world(n, 4000, 20261226 + n); return Array.from({ length: w.N }, (_, i) => n4(w.P.slice(i * n, i * n + n))); });
const lados = [3, 4].map(k => { const f = M.figure(M.OUTLINES.triangulo, k, 'recto', 4); return [f.s, f.H]; });
process.stdout.write(JSON.stringify({ marcos, puntos, lados, veloz: [1, 2, 3, 4, 5, 6].map(M.speeds), dibujos: Object.values(M.OUTLINES).map(o => o.pts) }));
