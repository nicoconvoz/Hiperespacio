"""The bat, the mirror and the echo on the river GD-1. None of them needs a model of the galaxy or of the body that struck.
Usage: python rio_murcielago.py <folder>"""
import sys
import numpy as np
from campo import *
from murcielago import listen
S = sys.argv[1]; T = preparar(S); E = elegir(T, 20.); E = E[(E[:, 0] > -80) & (E[:, 0] < 8) & (abs(E[:, 1]) < 3)]; x, y = E[:, 0], E[:, 1]; rng = np.random.default_rng(7); np.set_printoptions(precision=2, suppress=True, linewidth=190); print("stars", len(E))
print("\nMIRROR: strips of 5 degrees; z = one side less the other, over its chance; control: every star changes side by the toss of a coin")
bandas = ((.5, 1.), (1., 2.), (2., 3.)); X0 = np.arange(-80, 5, 2.5)
def lado(y): return np.array([[(lambda a, b: (a-b)/max(1, a+b)**.5)(((y > p) & (y < q) & s).sum(), ((y < -p) & (y > -q) & s).sum()) for p, q in bandas] for s in [(x >= a) & (x < a+5) for a in X0]])
z = lado(y); azar = np.array([abs(lado(y*rng.choice([-1, 1], len(y)))).max() for _ in range(400)])
for i in np.argsort(-abs(z).max(1))[:8]: print(f"{X0[i]:.1f} to {X0[i]+5:.1f}: z", z[i], " chance of any strip this far:", (azar >= abs(z[i]).max()).mean())
print("\nBAT: from every star of the branch the murmur walks to neighbours until it enters the river: where it enters")
def entra(x, y, K=6):
    s = (x > -50) & (x < -15); a, b = x[s], y[s]; n = len(a); d = (a[:, None]-a)**2+(b[:, None]-b)**2; np.fill_diagonal(d, np.inf); v = np.argpartition(d, K, 1)[:, :K]; W = np.zeros((n, n)); W[np.repeat(np.arange(n), K), v.ravel()] = 1; W = np.maximum(W, W.T); W = W/W.sum(1)[:, None]
    rio = abs(b) < .35; r = (b > .7) & (b < 2.2) & (a > -40) & (a < -24); lib = ~rio; Q = W[np.ix_(lib, lib)]; R = W[np.ix_(lib, rio)]; H = np.linalg.solve(np.eye(lib.sum())*(1+1e-9)-Q, R)[r[lib]]; t = np.linalg.solve(np.eye(lib.sum())*(1+1e-9)-Q, np.ones(lib.sum()))[r[lib]]; return a[rio], H, a[r], t
a, H, br, pasos = entra(x, y); f = H.sum(0); h = np.histogram(a, np.arange(-50, -14, 2.5), weights=f)[0]; print("stars sent", len(H), "| share that enters by each 2.5 degrees from -50:", h/h.sum()); print("place (weighted median)", a[np.argsort(a)][np.searchsorted(np.cumsum(f[np.argsort(a)])/f.sum(), [.16, .5, .84])], "| steps needed, by place of the star:", [(int(c), round(float(np.median(pasos[(br >= c) & (br < c+3)])), 1)) for c in range(-39, -24, 3) if ((br >= c) & (br < c+3)).any()])
s = (y > .6) & (y < 2.2) & (x > -39) & (x < -26); print("height of the branch by place:", [(c, round(float(np.median(y[s & (x >= c) & (x < c+2)])), 2), int((s & (x >= c) & (x < c+2)).sum())) for c in range(-39, -26, 2)])
def recta(i):
    u, v = x[i], y[i]; w = np.ones(len(u))
    for _ in range(20): A = np.stack([np.ones_like(u), u+32], 1); c = np.linalg.lstsq(A*w[:, None], v*w, rcond=None)[0]; w = 1/np.hypot(1, (v-A@c)/.15)
    return c
i = np.nonzero(s)[0]; c = recta(i); b = np.array([recta(rng.choice(i, len(i))) for _ in range(500)]); print("line of the branch: height at -32", c[0].round(2), "slope", c[1].round(3), "+-", b[:, 1].std().round(3), "| it meets the river at", round(-32-c[0]/c[1], 1), "range", np.percentile(-32-b[:, 0]/b[:, 1], [16, 50, 84]))
print("\nBAT, dimension of the river (place, height and the two motions, each in its own width)")
def suena(s): X = np.stack([x[s]/.5, y[s]/.2, E[s, 3]/.15, E[s, 4]/.12], 1); return round(float(listen(X, rng)), 2), int(s.sum())
rio = abs(y) < 2.2
for n, s in (("wound -40..-25", (x > -40) & (x < -25)), ("wound without the branch", (x > -40) & (x < -25) & ~((y > .6) & (y < 2.2))), ("quiet -60..-45", (x > -60) & (x < -45)), ("quiet -20..-5", (x > -20) & (x < -5))): print(n, suena(s & rio))
print("\nECHO: do lumps and gaps come back at a rhythm? river |height| < 0.4, half degree")
q = x[abs(y) < .4]; g = np.arange(-60, 0.1, .5); n = np.histogram(q, g)[0].astype(float); m = (g[1:]+g[:-1])/2; k = np.exp(-.5*((m[:, None]-m)/7)**2); liso = (k@n)/k.sum(1)
def eco(n): r = n/((k@n)/k.sum(1))-1; r = r-r.mean(); fr = np.arange(1/20, .5, .005); return fr, 2*abs(np.exp(-2j*np.pi*fr[:, None]*m)@r)/len(r)
fr, A = eco(n); C = np.array([eco(rng.poisson(liso))[1] for _ in range(1000)]); Z = A/C.mean(0); M = (C/C.mean(0)).max(1)
for i in np.argsort(-Z)[:3]: print(f"every {1/fr[i]:.1f} degrees: {A[i]*100:.0f} % of the river, {Z[i]:.1f} times chance; chance of any rhythm this strong {(M >= Z[i]).mean():.3f}")
print("stars per 2.5 degrees from -60:", np.histogram(q, np.arange(-60, 1, 2.5))[0])
