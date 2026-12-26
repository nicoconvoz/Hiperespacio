// How long one motion without stops takes to fill the ball, in radians of its fastest turn. Run: node vivo/medir.js
const N = require('./nucleo.js'), S = N.OUTLINES;
for (const [o, k, l, n, t] of [['cuadrado', 2, 'recto', 2], ['cuadrado', 3, 'recto', 3], ['cuadrado', 3, 'recto', 3, 1], ['cuadrado', 3, 'recto', 4], ['cuadrado', 3, 'recto', 4, 2], ['cuadrado', 3, 'recto', 4, 1], ['cuadrado', 4, 'recto', 4], ['estrella', 3, 'punta', 4], ['corazon', 3, 'redondo', 4], ['triangulo', 2, 'recto', 4], ['disco', 2, 'recto', 3], ['disco', 3, 'redondo', 4]]) {
  const w = N.world(n, 4000, 7); N.setFigure(w, N.figure(S[o], k, l, n), t); const m = {}; let c = 0, s = Date.now();
  while (w.time < 1500 && w.count < w.reach && Date.now() - s < 6000) { N.advance(w, 1 / 30, 1); c++; for (const q of [.5, .9, .99, .999]) if (!m[q] && w.count >= q * w.reach) m[q] = w.time.toFixed(1); }
  console.log(`${o} ${l} ${k}D in ${n}D, ${w.turns} turns: ${(100 * w.count / w.reach).toFixed(2)} % at ${w.time.toFixed(0)} rad; 50/90/99/99.9 % at ${[.5, .9, .99, .999].map(q => m[q] || '-').join(' / ')}; ${((Date.now() - s) / c).toFixed(2)} ms a frame`);
}
