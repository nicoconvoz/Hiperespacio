"""Time turned round, with the real stars only. Idea: Nicolas Astorga. Every star of the branch of GD-1 and of the river beside it starts from where it is
today, with its own measured motion, and walks back. When does the branch lie on the river? What velocity is left over there?
Usage: python rebobinar.py <folder>   (writes rebobinado.npz)"""
import sys
import numpy as np
from ancho import *
S = sys.argv[1]; E = np.load(S+"/estrellas.npy"); m = Marco(tabla(S+"/Table7.fits")); p = np.load(S+"/orbita.npy"); K = 4.74047; ATRAS = 1200; np.set_printoptions(precision=2, suppress=True, linewidth=190); rng = np.random.default_rng(1)
X, V, c, i0 = rio_de_hoy(p, m, ATRAS+60); o = np.arange(i0, len(X)); o = o[np.argsort(c[0][o])]; en = lambda i, x: np.interp(x, c[0][o], c[i][o])
limpia = (abs(E[:, 3]) < .35) & (abs(E[:, 4]) < .35) & ~(abs(E[:, 2]) > 12); lugar = (E[:, 0] > -40) & (E[:, 0] < -25)
RAMA_, RIO_ = E[limpia & lugar & (E[:, 1] > .75) & (E[:, 1] < 2.1)], E[limpia & lugar & (abs(E[:, 1]) < .35)]
def atras(F, dist=0., paso=5):
    """Walk the stars F back; at every 15 Myr: across the river in its plane (pc), out of its plane (pc), and the velocity against the river there (km/s: along, across, out)."""
    vm = np.nanmedian(F[:, 2]); v = np.where(np.isfinite(F[:, 2]) & (F[:, 5] < 6), F[:, 2], vm); q = []
    for f, vv in zip(F, v): r = en(2, f[0]); q.append(m.de_cielo(f[0], en(1, f[0])+f[1], r+dist, en(3, f[0])*(r+dist)/r+f[3]*K*r, en(4, f[0])*(r+dist)/r+f[4]*K*r, en(5, f[0])+vv))
    x, w = np.array([a for a, _ in q]), np.array([b for _, b in q]); a = fuerza(x, p[5], p[6]); s = []
    for k in range(ATRAS//3+1):
        if k % paso == 0:
            j0 = max(0, i0-12*k-400); C = X[j0:len(X)-12*k if k else None][::2]; W = V[j0:len(X)-12*k if k else None][::2]; j = np.array([((C-b)**2).sum(1).argmin() for b in x]); e = W[j]/np.linalg.norm(W[j], axis=1)[:, None]; n = np.cross(C[j], W[j]); n /= np.linalg.norm(n, axis=1)[:, None]; u = np.cross(n, e); d, z = x-C[j], w-W[j]; s.append(np.stack([(d*u).sum(1)*1e3, (d*n).sum(1)*1e3, (z*e).sum(1), (z*u).sum(1), (z*n).sum(1)], 1))
        w = w-a*DT/2; x = x-w*DT; a = fuerza(x, p[5], p[6]); w = w-a*DT/2
    return np.array(s)
if __name__ == "__main__":
    t = np.arange(0, ATRAS+1, 15); A, B = atras(RAMA_), atras(RIO_); print("branch", len(RAMA_), "stars (with V", np.isfinite(RAMA_[:, 2]).sum(), "), river", len(RIO_))
    def medio(D): i = rng.integers(0, D.shape[1], (300, D.shape[1])); q = np.median(D[:, i], 2); return np.median(D, 1), q.std(1)
    a, ea = medio(A); b, eb = medio(B); d, e = a-b, np.hypot(ea, eb)
    print("Myr back | branch minus river: across, out of plane (pc) with errors | distance | leftover velocity along, across, out (km/s)")
    for k in range(0, len(t), 2): print(t[k], d[k, :2].round(0), e[k, :2].round(0), "|", round(float(np.hypot(*d[k, :2]))), "|", d[k, 2:].round(1), e[k, 2:].round(1))
    for r in (-.3, .3): h = np.median(atras(RAMA_, r), 1)-b; print(f"if the branch is {r:+.1f} kpc from the river in depth: distance every 60 Myr", np.hypot(h[::4, 0], h[::4, 1]).round(0))
    np.savez(S+"/rebobinado.npz", t=t, d=d, e=e, A=A, B=B)
