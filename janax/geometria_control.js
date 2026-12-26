// Control of geometria.jsm: the engine of the page, in floating point, makes the same journey as Janax with the same
// drawing, and every point must be reached at the same step (or have been within a hair of it).
// Usage: node geometria_control.js <folder with geometria.mapa.json and salida.bin> [picture.ppm]
const fs = require('fs'), M = require('../vivo/nucleo.js'), dir = process.argv[2], mapa = JSON.parse(fs.readFileSync(dir + '/geometria.mapa.json')), S = fs.readFileSync(dir + '/' + (process.argv[4] || 'salida.bin')), D = fs.readFileSync(dir + '/geometria.datos');
const base = S.indexOf('La geometr', 0, 'latin1') - 0x400, q = a => Number(S.readBigInt64LE(base + a)), v = k => q(mapa.mem[k]), d = mapa.dir, U = 16384, HAIR = .006;
const n = v('n'), k = v('k'), lift = M.LIFTS[v('lift')], m = v('m'), dib = v('dib'), giros = v('giros'), justos = v('justos'), pasos = v('pasos'), clase = [1, 0, 0, 0, 2, 0][dib];
const pts = Array.from({ length: m }, (_, i) => [q(d.DIB + 16 * i) / U, q(d.DIB + 16 * i + 8) / U]), crudo = Array.from({ length: m }, (_, i) => [q(d.CRUDO + 16 * i), -q(d.CRUDO + 16 * i + 8)]);
const f = M.figure({ pts: crudo, round: clase === 2 }, k, lift, n);
// the drawing Janax normalised, against the one of the engine: up to which of the equally far tips is on the right
const lejos = Math.max(...pts.map(p => Math.hypot(...p))), centro = M.centre(pts); let bien = Math.abs(lejos - 1) < .003 && Math.hypot(...centro) < .01;
const g = M.figure({ pts, round: clase === 2 }, k, lift, n); g.g = f.g.constructor.from(g.g);
// the engine turns the tip of its choice to the right; here the drawing is already placed: its own net, as Janax sees it
const red = i => q(d.RED + 8 * i) / U; let peorRed = 0;
const seg = (x, y) => { let e = 9, s = false; for (let a = 0, b = m - 1; a < m; b = a++) { const [x1, y1] = pts[a], u = pts[b][0] - x1, w = pts[b][1] - y1, t = Math.max(0, Math.min(1, ((x - x1) * u + (y - y1) * w) / (u * u + w * w || 1))); e = Math.min(e, Math.hypot(x - x1 - t * u, y - y1 - t * w)); if ((y1 > y) !== (y1 + w > y) && x < u * (y - y1) / w + x1) s = !s; } return s ? -e : e; };
for (let j = 0; j < 145; j += 3) for (let i = 0; i < 145; i += 2) peorRed = Math.max(peorRed, Math.abs(seg((i - 72) / 64, (j - 72) / 64) - red(j * 145 + i)));
for (let j = 0; j < 257; j++) for (let i = 0; i < 257; i++) f.g[j * 257 + i] = f.s * seg((i / 128 - 1) * 1.125 / f.s, (j / 128 - 1) * 1.125 / f.s);
bien &&= peorRed < .002; const recta = v('recta');
// two tips may be equally far, and only one of them straight from the centre: what counts is the one Janax put on the right
let derecho = true; for (let i = 0; i <= 64; i++) if (seg(i / 64, 0) > .006) derecho = false;
if (Boolean(recta) !== derecho) { bien = false; console.log('derecho a la punta: Janax', recta, 'control', derecho); }
if (derecho !== f.star) { f.turns = []; f.extra = []; for (let c = 1; c < (derecho ? 2 : n); c++) for (let j = 0; j + c < n; j++) f.turns.push([j, j + c]); }
bien &&= justos === f.turns.length || dib === 5; f.turns = [...f.turns, ...f.extra].slice(0, giros); const vel = M.speeds(Math.max(1, giros)), suma = vel.reduce((a, b) => a + b), ang0 = Array.from({ length: 6 }, (_, i) => q(d.ANG0 + 8 * i) / 2 ** 32 * 2 * Math.PI);
const N = mapa.np, P = Array.from({ length: N }, (_, i) => Array.from({ length: n }, (_, j) => Number(D.readBigInt64LE(d.PTS + 32 * (N * (n - 2) + i) + 8 * j)) / U)), hit = Array.from({ length: N }, (_, i) => q(d.TOCADO + 8 * i));
let tarde = 0, falso = 0, luces = 0; const vivos = new Set(P.keys());
for (let s = 1; s <= pasos && vivos.size; s++) {
  const A = M.pose(f, ang0.map((a, j) => a + (s - 1) * .04 * (vel[j] || 0) / suma));
  for (const i of vivos) {
    const x = A.map(r => r.reduce((a, b, j) => a + b * P[i][j], 0));
    if (hit[i] === s) { if (!M.inside(f, x, M.GRAIN + HAIR)) falso++; luces++; vivos.delete(i); } else if (M.inside(f, x, M.GRAIN - HAIR)) { tarde++; vivos.delete(i); }
  }
}
bien &&= !tarde && !falso && luces === v('luces');
console.log(`dibujo ${dib} (${m} esquinas), ${k} dimensiones, ${lift}, en ${n}; ${giros} de ${justos} giros; ${pasos} pasos: ${(100 * v('luces') / N).toFixed(1)} % cubierto; red ${peorRed.toFixed(5)}, tarde ${tarde}, de mas ${falso}: ${bien ? 'EXACTO' : 'DISTINTO'}`);
if (process.argv[3]) { const o = S.indexOf('NUBE\x03', 0, 'latin1'), W = mapa.w, H = mapa.h, b = Buffer.alloc(W * H * 3); let c = o + 28 + W * H / 8; for (let i = 0; i < W * H; i++) if (S[o + 28 + (i >> 3)] >> (i & 7) & 1) { S.copy(b, i * 3, c, c + 3); c += 3; } fs.writeFileSync(process.argv[3], Buffer.concat([Buffer.from(`P6 ${W} ${H} 255\n`), b])); }
process.exit(bien ? 0 : 1);
