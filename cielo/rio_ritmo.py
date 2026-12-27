"""The rhythm of the river: is it the river or the way it was looked at, and does the walk of the river foretell it? Usage: python rio_ritmo.py <folder>"""
import sys
import numpy as np
from campo import *
S = sys.argv[1]; T = preparar(S); rng = np.random.default_rng(3); g = np.arange(-60, .1, .5); m = (g[1:]+g[:-1])/2; k = np.exp(-.5*((m[:, None]-m)/12)**2); fr = np.arange(1/40, .3, .0025); B = np.exp(-2j*np.pi*fr[:, None]*m)
def eco(n): r = n/((k@n)/k.sum(1))-1; r = r-r.mean(); return 2*abs(B@r)/len(r)
def mira(nombre, q):
    n = np.histogram(q, g)[0].astype(float); liso = (k@n)/k.sum(1); A = eco(n); C = np.array([eco(rng.poisson(liso)) for _ in range(600)]); Z = A/C.mean(0); i = Z.argmax(); print(f"{nombre}: {len(q)} stars, every {1/fr[i]:.1f} degrees, {100*A[i]:.0f} %, {Z[i]:.1f} times chance, chance {((C/C.mean(0)).max(1) >= Z[i]).mean():.3f} | per 5 degrees", np.histogram(q, np.arange(-60, 1, 5))[0]); return A
for b in (18.5, 19.5, 20., 20.5): E = elegir(T, b); mira(f"river g<{b}", E[abs(E[:, 1]) < .4, 0])
E = elegir(T, 20.); mira("river, bright half", E[(abs(E[:, 1]) < .4) & (E[:, 10] < 18.5), 0]); mira("river, faint half", E[(abs(E[:, 1]) < .4) & (E[:, 10] >= 18.5), 0])
lejos = (T[:, 8] > 0) & (T[:, 10] < 20) & (T[:, 6] < .4) & (abs(T[:, 1]) > 1) & (abs(T[:, 1]) < 2.5) & ((abs(T[:, 3]) > 1.2) | (abs(T[:, 4]) > 1)); mira("stars of the same colour beside the river (the look of the telescope)", T[lejos, 0])
# what the walk says: time between two nearest passes, and how far the river runs in one turn of the small circle
m_ = Marco(tabla(S+"/Table7.fits")); p = np.load(S+"/orbita.npy"); X, V = curva(p, m_, (1500, 1500)); R = np.hypot(X[:, 0], X[:, 1]); r = np.sqrt((X**2).sum(1)); q = np.nonzero((r[1:-1] < r[:-2]) & (r[1:-1] < r[2:]))[0]; print("nearest passes every", np.diff(q), "Myr; from the centre", r.min().round(1), "to", r.max().round(1))
Rg = np.median(r); f = lambda R: -fuerza(np.array([R, 0, 0.]), p[5], p[6])[0]; O = np.sqrt(f(Rg)/Rg); h = .01; k2 = (f(Rg+h)-f(Rg-h))/(2*h)+3*f(Rg)/Rg; ka = k2**.5; print("small circle against the turn", ka/O, "guide radius", Rg.round(1))
