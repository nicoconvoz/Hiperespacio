"""The moments when the branch, taken back, crosses the river: when, how near it passes sideways, what depth would make it exact, and the velocity left over.
Usage: python cruces.py <folder>"""
import sys
import numpy as np
from rebobinar import *
paso = 2; t = np.arange(0, ATRAS+1, 3*paso); A, B = atras(RAMA_, 0, paso), atras(RIO_, 0, paso); C = atras(RAMA_, .05, paso); nA, nB = A.shape[1], B.shape[1]
def todos(i, j):
    a, b, h = np.median(A[:, i], 1), np.median(B[:, j], 1), np.median(C[:, i], 1); d = a-b; g = (h-a)/50.; o = []                  # g: change for each pc of depth
    for k in np.nonzero(d[:-1, 1]*d[1:, 1] < 0)[0]: s = d[k, 1]/(d[k, 1]-d[k+1, 1]); q = d[k]+s*(d[k+1]-d[k]); r = g[k]+s*(g[k+1]-g[k]); o.append((t[k]+s*(t[1]-t[0]), q[0], -q[0]/r[0] if abs(r[0]) > .05 else np.nan, *q[2:], *(r[2:])))
    return o
base = todos(np.arange(nA), np.arange(nB)); M = [todos(rng.integers(0, nA, nA), rng.integers(0, nB, nB)) for _ in range(300)]
print("crossing (Myr ago) | sideways (pc) | depth that makes it exact (pc) | velocity left over: along, across, out, total (km/s)")
for b in base:
    if b[0] < 40: continue
    q = np.array([min(x, key=lambda y: abs(y[0]-b[0])) for x in M if x]); q = q[abs(q[:, 0]-b[0]) < 60]; e = 1.4826*np.nanmedian(abs(q-np.nanmedian(q, 0)), 0); kick = np.array(b[3:6]); print(f"{b[0]:.0f} +- {e[0]:.0f} | {b[1]:.0f} +- {e[1]:.0f} = {abs(b[1])/e[1]:.1f} errors | {b[2]:.0f} +- {e[2]:.0f} |", kick.round(1), "+-", e[3:6].round(1), "| total", np.sqrt((kick**2).sum()).round(1))
print("\nif the galaxy pulls differently: crossings when halo speed and flattening change")
import rebobinar as rb
p0 = rb.p.copy(); N, d1 = tabla(S+"/Table3.fits"), tabla(S+"/Table1.fits"); g = (N["phi1"] > -75) & (N["phi1"] < 15); d1 = d1[(d1["phi1"] > -75) & (d1["phi1"] < 15)]
for dv, q in ((-10, .95), (10, 1.0), (0, .9), (0, 1.1)):
    q0 = p0.copy(); q0[5] += dv; q0[6] = q if dv == 0 else p0[6]; h = np.array([.01, .01, .5, .5, .3]); r = restos(q0, m, N[g], d1)                 # orbit fitted again in that galaxy
    for _ in range(6): J = np.array([(restos(q0+np.r_[e_, 0, 0], m, N[g], d1)-r)/a for e_, a in zip(np.diag(h), h)]).T; q0[:5] += np.linalg.lstsq(J, -r, rcond=None)[0]; r = restos(q0, m, N[g], d1)
    rb.p = q0; rb.X, rb.V, rb.c, rb.i0 = rio_de_hoy(q0, m, ATRAS+60); oo = np.arange(rb.i0, len(rb.X)); oo = oo[np.argsort(rb.c[0][oo])]; rb.en = lambda i, x, oo=oo: np.interp(x, rb.c[0][oo], rb.c[i][oo])
    d = np.median(rb.atras(RAMA_, 0, 5), 1)-np.median(rb.atras(RIO_, 0, 5), 1); T = np.arange(0, ATRAS+1, 15); print(f"halo {q0[5]:.0f} flattening {q0[6]:.2f} fit {r@r:.0f} (best {restos(p0, m, N[g], d1)@restos(p0, m, N[g], d1):.0f}):", [int(T[k]+15*d[k, 1]/(d[k, 1]-d[k+1, 1])) for k in np.nonzero(d[:-1, 1]*d[1:, 1] < 0)[0]], "sideways", [int(d[k, 0]) for k in np.nonzero(d[:-1, 1]*d[1:, 1] < 0)[0]])
