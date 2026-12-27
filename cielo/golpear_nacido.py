"""A body thrown at the river born from its cluster, at one of the moments when the real branch crosses it. The kick is chosen with the places only; then the
velocities are uncovered. Proposal: Yui. Usage: python golpear_nacido.py <folder> <seed> <age Myr> [<age> ...]   (RIO=8 draws another river)"""
import os, sys, time
import numpy as np
import juez, union
from nacer import *
from union import ritmo
juez.ANCHO = union.ANCHO = (1., .16)
Z = np.load(S+"/rebobinado.npz"); F = estrellas(S); G_ = F[RAMA(F) & (F[:, 0] > -40) & (F[:, 0] < -22)]; pr = np.clip([PARTE(F, e) for e in G_], .05, .95); rng = np.random.default_rng(int(sys.argv[2])); NN = 1800
def al_cielo(x, v):
    """Every struck river, set against its own middle."""
    s = m.a_cielo(x, v); y = lambda i: np.interp(s[0], c[0][o], c[i][o]); Y = np.stack([s[0], s[1]-y(1), s[5]-y(5), s[3]/s[2]/K-y(3)/y(2)/K, s[4]/s[2]/K-y(4)/y(2)/K], -1); g = np.arange(-58, -6, 4.)
    for q in Y:
        M = np.array([np.median(q[(abs(q[:, 0]-a) < 3) & (abs(q[:, 1]) < 3), 1:], 0) if ((abs(q[:, 0]-a) < 3) & (abs(q[:, 1]) < 3)).sum() > 5 else np.full(4, np.nan) for a in g]); ok = np.isfinite(M[:, 0])
        if ok.sum() > 3: q[:, 1:] -= np.stack([np.interp(q[:, 0], g[ok], M[ok, i]) for i in range(4)], 1)
    return Y.astype(np.float32)
def golpear(x0, v0, T, g):
    """One kick at T; its strongest pull points where the branch was thrown."""
    n = len(g["s0"]); q = np.array([i0+np.argmin(abs(c[0][i0:]-a)) for a in g["s0"]])-4*T; X0, V0 = X[q], V[q]; e = V0/np.linalg.norm(V0, axis=1)[:, None]; N_ = np.cross(X0, V0); N_ /= np.linalg.norm(N_, axis=1)[:, None]; u = np.cross(N_, e); k = g["k"][:, :1]*e+g["k"][:, 1:2]*u+g["k"][:, 2:]*N_; f = np.linalg.norm(k, axis=1)[:, None]; k = k/f; w = g["w"]-(g["w"]*k).sum(1)[:, None]*k; w /= np.linalg.norm(w, axis=1)[:, None]
    b, a = g["b"], g["a"]; P0 = X0+b[:, None]*k; x = np.repeat(x0[None], n, 0); d = P0[:, None]-x; d = d-(d*w[:, None]).sum(2)[..., None]*w[:, None]; v = v0[None]+(f[:, 0]*(b*b+a*a)/b)[:, None, None]*d/((d**2).sum(2)+a[:, None]**2)[..., None]; A = fuerza(x, p[5], p[6])
    for _ in range(T//3): h = v+A*DT/2; x = x+h*DT; A = fuerza(x, p[5], p[6]); v = h+A*DT/2
    return al_cielo(x, v)
if __name__ == "__main__":
    for T in map(int, sys.argv[3:]):
        t0 = time.time(); T = T//3*3; xh, vh, sale, ft = rio_nacido(1e4, -20, 4000, NN, int(os.environ.get('RIO', 7)), (T//3,)); x0, v0, ya = ft[T//3]; hoy = al_cielo(xh[None], vh[None]); base = nota(mapa(hoy), F)[0][0]; x0, v0 = x0[ya], v0[ya]; ki = np.argmin(abs(Z["t"]-T)); k0 = Z["d"][ki, 2:]
        def medir(g): y = np.concatenate([golpear(x0, v0, T, {q: r[i:i+25] for q, r in g.items()}) for i in range(0, len(g["b"]), 25)]); return y, nota(mapa(y), F)[0]-base
        n = 200; g = dict(s0=rng.uniform(-50, -20, n), k=(k0+rng.standard_normal((n, 3)))*rng.uniform(.8, 3, n)[:, None], b=np.exp(rng.uniform(np.log(.01), np.log(.4), n)), a=np.exp(rng.uniform(np.log(.005), np.log(.3), n)), w=rng.standard_normal((n, 3))); Y, A_ = medir(g); paso = 1.
        for _ in range(3):
            i = np.argsort(-A_)[:15]; j = rng.choice(i, 100); z = lambda s: paso*s*rng.standard_normal(100); h = dict(s0=g["s0"][j]+z(4), k=g["k"][j]*np.exp(z(.3))[:, None]+paso*rng.standard_normal((100, 3)), b=np.clip(g["b"][j]*np.exp(z(.5)), .005, 1), a=np.clip(g["a"][j]*np.exp(z(.5)), .003, .5), w=g["w"][j]+paso*.4*rng.standard_normal((100, 3))); y, l = medir(h); g = {q: np.concatenate([g[q], h[q]]) for q in g}; Y = np.concatenate([Y, y]); A_ = np.concatenate([A_, l]); paso *= .7
        i = A_.argmax(); y = Y[i]; s = (y[:, 0] >= -38) & (y[:, 0] < -30); L = lambda q: (((q[..., 0] >= -38) & (q[..., 0] < -30) & (q[..., 1] > .8) & (q[..., 1] < 2)).sum(-1)/np.maximum(1, ((q[..., 0] >= -38) & (q[..., 0] < -30)).sum(-1))); fz = np.linalg.norm(g["k"][i]); masa = fz*(g["b"][i]**2+g["a"][i]**2)/g["b"][i]*200/2/4.30091e-6/1e6
        print(f"struck {T} Myr ago: places +{A_[i]:.1f}, HIDDEN velocities {ritmo(Y[i:i+1], G_, pr).sum():+.1f} | branch share {L(y):.2f} (without the body {L(hoy[0]):.2f}, real 0.26), other side {((y[s, 1] < -.8) & (y[s, 1] > -2)).sum()/max(1, s.sum()):.2f} | place {g['s0'][i]:.0f} kick {fz:.1f} km/s pass {1000*g['b'][i]:.0f} pc mass {masa:.1f} million | best branch share among the ten best {L(Y[np.argsort(-A_)[:10]]).max():.2f}", round(time.time()-t0), "s", flush=True)
