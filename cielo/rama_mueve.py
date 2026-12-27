"""How the branch moves against the river: the real one, and the ones the kicks make. Usage: python rama_mueve.py <folder>"""
import sys, glob
import numpy as np
from juez import *
S = sys.argv[1]; E = estrellas(S); np.set_printoptions(precision=3, suppress=True, linewidth=180)
def media(d, e, propio):
    o = []
    for c in range(3):
        u = np.isfinite(d[:, c]) & np.isfinite(e[:, c]); x, s = d[u, c], np.hypot(e[u, c], propio[c]); k = abs(x-np.median(x)) < 4*s; o += [(x[k]/s[k]**2).sum()/(1/s[k]**2).sum(), (1/s[k]**2).sum()**-.5]
    return np.array(o)
pr = (3, .05, .05)
for n, y0, y1 in (("branch", .8, 2.), ("river", -.35, .35)): s = (E[:, 1] > y0) & (E[:, 1] < y1) & (E[:, 0] > -36) & (E[:, 0] < -28); print("real", n, s.sum(), "stars: V, pm1, pm2 with errors", media(E[s, 2:5], E[s, 5:8], pr))
def pred(Y): 
    s = (Y[..., 1] > .8) & (Y[..., 1] < 2) & (Y[..., 0] > -36) & (Y[..., 0] < -28); n = s.sum(1); return n, np.stack([np.where(s, Y[..., c], 0).sum(1)/np.maximum(n, 1) for c in (2, 3, 4)], 1)
B = cargar(S); n, v = pred(B["y"]); g = n >= 4; print("library kicks with a branch there:", g.sum(), "| V", np.percentile(v[g, 0], [5, 25, 50, 75, 95]), "pm1", np.percentile(v[g, 1], [5, 25, 50, 75, 95]), "pm2", np.percentile(v[g, 2], [5, 25, 50, 75, 95]))
k = g & (abs(v[:, 0]) < 3) & (abs(v[:, 1]) < .1) & (abs(v[:, 2]) < .1); print("that move with the river (3 km/s, 0.1, 0.1):", k.sum()); L = nota(np.load(S+"/mapa.npy"), E)[0]-nota(mapa(QUIETO), E)[0][0]
for i in np.nonzero(k)[0][np.argsort(-L[k])][:12]: print(f"note {L[i]:.0f} T {B['T'][i]} place {B['s0'][i]:.0f} pass {B['b'][i]:.3f} size {B['a'][i]:.3f} kick {B['dv'][i]:.1f}", v[i], n[i])
print("by age: how many draw it, how many move with the river"); print([(int(a), int((g & (B['T'] >= a) & (B['T'] < a+100)).sum()), int((k & (B['T'] >= a) & (B['T'] < a+100)).sum())) for a in range(50, 850, 100)])
for f in sorted(glob.glob(S+"/epoca*.npz")): z = np.load(f); n, v = pred(z["y"][:1]); print(f[-14:], n, v)
