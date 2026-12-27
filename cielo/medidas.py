"""Two checks asked by Yui: the rewinding with only the stars whose line-of-sight velocity was measured, and where the spacing of the crossings comes from.
Usage: python medidas.py <folder>"""
import sys
import numpy as np
from rebobinar import *
paso = 2; t = np.arange(0, ATRAS+1, 3*paso); con = lambda F: F[np.isfinite(F[:, 2]) & (F[:, 5] < 6)]
def cruza(d): return [float(t[k]+(t[1]-t[0])*d[k]/(d[k]-d[k+1])) for k in np.nonzero(d[:-1]*d[1:] < 0)[0] if t[k] > 40]
B = atras(RIO_, 0, paso); Bm = atras(con(RIO_), 0, paso); sin = lambda F: F[~(np.isfinite(F[:, 2]) & (F[:, 5] < 6))]
for n, F, Q in (("all the branch", RAMA_, B), ("only with V measured", con(RAMA_), B), ("only measured, against the river also measured", con(RAMA_), Bm), ("only without V", sin(RAMA_), B)):
    A = atras(F, 0, paso) if n != "only without V" else atras(np.where(np.arange(F.shape[1]) == 2, np.nanmedian(RAMA_[:, 2]), F), 0, paso); d = np.median(A, 1)-np.median(Q, 1); base = cruza(d[:, 1]); M = []
    for _ in range(300): i, j = rng.integers(0, A.shape[1], A.shape[1]), rng.integers(0, Q.shape[1], Q.shape[1]); M.append(cruza(np.median(A[:, i, 1], 1)-np.median(Q[:, j, 1], 1)))
    e = [1.4826*np.median(np.abs(np.array([min(x, key=lambda y: abs(y-b)) for x in M if x])-b)) for b in base]; k = [int(round(b/(t[1]-t[0]))) for b in base]
    print(f"{n}: {A.shape[1]} stars | crossings", [f"{b:.0f}+-{q:.0f}" for b, q in zip(base, e)], "| gaps", np.diff(base).round(0), "| left over km/s", np.sqrt((d[k, 2:]**2).sum(1)).round(1), "| how many repeats give the same number of crossings", np.mean([len(x) == len(base) for x in M]).round(2))
print("\nThe clock of the galaxy: a star pushed 1 km/s out of the plane of the river, at different ages, with no branch at all")
x0, v0 = X[i0+np.argmin(abs(c[0][i0:]+32))], V[i0+np.argmin(abs(c[0][i0:]+32))]; r = lambda x: np.sqrt((x**2).sum(-1))
def separa(z0, w0, T=2400):
    """Distance out of the plane, back in time, of a star that today is z0 (kpc) out and moves w0 (km/s) out."""
    n = np.cross(x0, v0); n /= np.linalg.norm(n); x = np.array([x0, x0+z0*n]); v = np.array([v0, v0+w0*n]); o, ra = [], []; a = fuerza(x, p[5], p[6])
    for k in range(T//3):
        nn = np.cross(x[0], v[0]); o.append((x[1]-x[0])@(nn/np.linalg.norm(nn))); ra.append(r(x[0])); v = v-a*DT/2; x = x-v*DT; a = fuerza(x, p[5], p[6]); v = v-a*DT/2
    return np.array(o), np.array(ra)
for z0, w0 in ((-.153, 3.1), (-.153, 0), (.05, 0), (0.0001, 2.)): o, ra = separa(z0, w0); q = [3*(k+o[k]/(o[k]-o[k+1])) for k in np.nonzero(o[:-1]*o[1:] < 0)[0] if k > 5]; print(f"today {1000*z0:.0f} pc and {w0} km/s out: crossings", np.round(q), "gaps", np.diff(q).round(0))
i = np.nonzero((ra[1:-1] < ra[:-2]) & (ra[1:-1] < ra[2:]))[0]+1; j = np.nonzero((ra[1:-1] > ra[:-2]) & (ra[1:-1] > ra[2:]))[0]+1; print("nearest to the centre at", 3*i, "farthest at", 3*j)
