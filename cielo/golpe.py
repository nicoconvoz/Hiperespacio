"""What struck the river GD-1? Thousands of invisible bodies are thrown at it, one at a time, and each river walks until today.
From the inside out: a body passes at a time T ago, kicks the stars near it, and they walk. From the outside in: the same walk turned round.
Usage: python golpe.py biblioteca <folder> <seed> <how many>   (writes golpes<seed>.npz)"""
import sys, time
import numpy as np
from rio import *
PASO, PASOS = .25, 300
def rio_de_hoy(p, m, atras):
    """The orbit every quarter of Myr; index 0 is the most forward star. Returns states and which of them are the river of today."""
    x, v = m.de_cielo(F0, *p[:5]); a = andar(x, v, 45*MYR, p[5], p[6], PASO*MYR, True); b = andar(x, v, -(65+atras)*MYR, p[5], p[6], PASO*MYR, True)
    X, V = np.concatenate([b[0][:0:-1], a[0]]), np.concatenate([b[1][:0:-1], a[1]]); c = np.array(m.a_cielo(X, V)); n = int(110/PASO)+1; return X, V, c, len(X)-n
def sortear(rng, n):
    """The bodies: when (Myr), where on the river (degrees of today), closest pass (kpc), its angle, size (kpc), strongest kick (km/s), direction."""
    w = rng.standard_normal((n, 3)); w /= np.linalg.norm(w, axis=1)[:, None]
    return dict(T=rng.integers(50, 901, n), s0=rng.uniform(-60, -10, n), b=np.exp(rng.uniform(np.log(.02), np.log(1), n)), an=rng.uniform(0, 2*np.pi, n), a=np.exp(rng.uniform(np.log(.005), np.log(.5), n)), dv=np.exp(rng.uniform(np.log(.3), np.log(20), n)), w=w)
def lanzar(g, R, m, p, paso=2, lupa=False):
    """The river of today after each kick: phi1, and what each star departs from the river at its place: phi2, V, pm1, pm2.
    With lupa the stars within 3 Myr of the struck place are five times denser, each worth a fifth (sixth column)."""
    X, V, c, i0 = R; ix = np.arange(i0, len(X), paso); o = np.arange(i0, len(X)); o = o[np.argsort(c[0][o])]; f = c[0][o]; n = len(g["T"]); T = np.asarray(g["T"]); k = (T/PASO).astype(int); j = ix[None]-k[:, None]; x, v = X[j], V[j]
    q = i0+np.argmin(abs(c[0][i0:][None]-np.asarray(g["s0"])[:, None]), 1)-k; x0, v0 = X[q], V[q]; e = v0/np.linalg.norm(v0, axis=1)[:, None]; u = np.cross(e, [0, 0, 1.]); u /= np.linalg.norm(u, axis=1)[:, None]; z = np.cross(e, u)
    w = g["w"]; r = np.cos(g["an"])[:, None]*u+np.sin(g["an"])[:, None]*z; r = r-(r*w).sum(1)[:, None]*w; r /= np.linalg.norm(r, axis=1)[:, None]          # nearest point of its path, square to it
    peso = np.ones(x.shape[:2])
    if lupa:
        l = np.arange(-2.95, 3, .1)/PASO; y = np.clip(q[:, None]+l[None], 0, len(X)-2); b = y.astype(int); s = (y-b)[..., None]; H = PASO*MYR; f0, f1, g0, g1 = X[b], X[b+1], V[b]*H, V[b+1]*H
        xx = f0*(1+2*s)*(1-s)**2+g0*s*(1-s)**2+f1*s*s*(3-2*s)+g1*s*s*(s-1); vv = V[b]*(1-s)+V[b+1]*s; peso = np.concatenate([(abs(j-q[:, None])*PASO > 3)*1., np.full((n, len(l)), .1/(paso*PASO))], 1); x, v = np.concatenate([x, xx], 1), np.concatenate([v, vv], 1)
    d = x0[:, None]+(g["b"][:, None]*r)[:, None]-x; d = d-(d*w[:, None]).sum(2)[..., None]*w[:, None]; F = g["dv"]*(g["b"]**2+g["a"]**2)/g["b"]            # F = 2GM/w: the kick at the place is dv
    v = v+F[:, None, None]*d/((d**2).sum(2)+g["a"][:, None]**2)[..., None]; h = (T*MYR/PASOS)[:, None, None]; a = fuerza(x, p[5], p[6])
    for _ in range(PASOS): v = v+a*h/2; x = x+v*h; a = fuerza(x, p[5], p[6]); v = v+a*h/2
    s = m.a_cielo(x, v); y = lambda i: np.interp(s[0], f, c[i][o]); K = 4.74047
    return np.stack([s[0], s[1]-y(1), s[5]-y(5), s[3]/s[2]/K-y(3)/y(2)/K, s[4]/s[2]/K-y(4)/y(2)/K]+([peso] if lupa else []), -1).astype(np.float32)
if __name__ == "__main__":
    S = sys.argv[2]; m = Marco(tabla(S+"/Table7.fits")); p = np.load(S+"/orbita.npy"); R = rio_de_hoy(p, m, 901); rng = np.random.default_rng(int(sys.argv[3])); n = int(sys.argv[4]); t = time.time()
    z = sortear(rng, 6); z["dv"][:] = 0; y = lanzar(z, R, m, p); q = (y[..., 0] > -60) & (y[..., 0] < 10); print("without a kick the river must not move: worst phi2, V, pm", np.abs(y[q]).max(0)[1:], flush=True)
    g = sortear(rng, n); o = [lanzar({k: v[i:i+100] for k, v in g.items()}, R, m, p) for i in range(0, n, 100)]; np.savez(f"{S}/golpes{sys.argv[3]}.npz", y=np.concatenate(o), **g); print(n, "bodies thrown,", round(time.time()-t), "s")
