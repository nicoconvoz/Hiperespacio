"""Both ways at once: a kick must draw the places of the river AND the velocities of half the branch; the other half stays covered until the end.
Usage: python union.py rio|siembra <folder> <seed> [how many]"""
import sys, time
import numpy as np
from juez import *
def ritmo(Y, F, r):
    """Log of the velocities of each star of the branch F under each kick, over the case of a branch that moves exactly with the river."""
    o = np.empty((len(Y), len(F)), np.float32); s0, b0 = np.array([3., .05, .05]), np.array([15, .8, .3])
    for n, e in enumerate(F):
        u = np.isfinite(e[2:5]) & np.isfinite(e[5:8]); z, b = np.hypot(s0, np.nan_to_num(e[5:8]))[u], np.hypot(b0, np.nan_to_num(e[5:8]))[u]; v = e[2:5][u]; g = r[n]*np.exp(-.5*((v/b)**2).sum())/b.prod(); q0 = np.log((1-r[n])*np.exp(-.5*((v/z)**2).sum())/z.prod()+g)
        for i in range(0, len(Y), 500):
            y = Y[i:i+500]; k = np.exp(-.5*((y[..., 0]-e[0])/ANCHO[0])**2-.5*((y[..., 1]-e[1])/ANCHO[1])**2)*(y[..., 5] if y.shape[-1] > 5 else 1); d = sum(((y[..., 2+c]-v[m])/z[m])**2 for m, c in enumerate(np.nonzero(u)[0])); o[i:i+500, n] = np.log((1-r[n])*((k*np.exp(-.5*d)).sum(1)+.1*np.exp(-.5*((v/z)**2).sum()))/(k.sum(1)+.1)/z.prod()+g)-q0      # where a kick leaves no star it foretells nothing: neither prize nor fine
    return o
def buscar(B, M, E, sitio, rng, fuera=None, vueltas=4, n=600):
    F = E[RAMA(E) & (E[:, 0] > -40) & (E[:, 0] < -22)]; r = np.clip([PARTE(E, e) for e in F], .05, .95); q = rng.permutation(len(F)) % 2 == 0; L, _ = nota(M, E); L -= nota(mapa(QUIETO), E)[0][0]
    if fuera is not None: L[fuera] = -1e9
    i = np.argsort(-L)[:2500]; H = {k: v[i] for k, v in B.items()}; A = L[i].copy(); R = ritmo(H["y"], F[q], r[q]).sum(1); paso = 1.
    for _ in range(vueltas):
        T = A+R; j = rng.choice(np.argsort(-T)[:80], n); z = lambda s: paso*s*rng.standard_normal(n)
        g = dict(T=np.clip(H["T"][j]*np.exp(z(.25)), 50, 900).astype(int), s0=np.clip(H["s0"][j]+z(5), -60, -10), b=np.clip(H["b"][j]*np.exp(z(.5)), .02, 1), an=H["an"][j]+z(.5), a=np.clip(H["a"][j]*np.exp(z(.6)), .005, .5), dv=np.clip(H["dv"][j]*np.exp(z(.4)), .3, 20), w=H["w"][j]+z(.4)[:, None]*rng.standard_normal((n, 3))); g["w"] /= np.linalg.norm(g["w"], axis=1)[:, None]
        g["y"] = np.concatenate([lanzar({k: v[c:c+100] for k, v in g.items()}, *sitio) for c in range(0, n, 100)]); l = nota(mapa(g["y"]), E)[0]-nota(mapa(QUIETO), E)[0][0]; H = {k: np.concatenate([H[k], g[k]]) for k in H}; A = np.concatenate([A, l]); R = np.concatenate([R, ritmo(g["y"], F[q], r[q]).sum(1)]); paso *= .7
    T = A+R; i = np.argsort(-T)[:300]; H = {k: v[i] for k, v in H.items()}; return H, A[i], R[i], ritmo(H["y"], F[~q], r[~q]).sum(1), F, q
if __name__ == "__main__":
    S = sys.argv[2]; B = cargar(S); E = estrellas(S); M = np.load(S+"/mapa.npy"); rng = np.random.default_rng(int(sys.argv[3])); t = time.time(); m = Marco(tabla(S+"/Table7.fits")); p = np.load(S+"/orbita.npy"); sitio = (rio_de_hoy(p, m, 901), m, p); np.set_printoptions(precision=2, suppress=True, linewidth=200)
    r = rama_en(M, E); ok = np.nonzero((r > 25) & (r < 70) & (np.abs(B["y"][:, 80:180, 1]).max(1) < 8))[0]
    for c in range(int(sys.argv[4]) if len(sys.argv) > 4 else 1):
        j = None; F0_ = E
        if sys.argv[1] == "siembra": j = rng.choice(ok); F0_ = inventar(rng, B["y"][j], E, 0)
        H, A, R, V, F, q = buscar(B, M, F0_, sitio, rng, j); T = A+R; w = pesos(T); o = leer(H, T, w); print((f"put T {B['T'][j]} place {B['s0'][j]:.0f} mass {B['dv'][j]*(B['b'][j]**2+B['a'][j]**2)/B['b'][j]*200/2/4.30091e-6/1e6:.1f} | " if j is not None else "GD-1 | ")+f"places +{A[0]:.1f}, half seen {R[0]:+.1f}, HALF COVERED {V[0]:+.1f} (branch {len(F)}, with V {np.isfinite(F[:, 2]).sum()}) T {o['T']} place {o['s0']} mass {o['masa a 200 km/s']/1e6}", round(time.time()-t), "s", flush=True)
        if j is None: np.savez(f"{S}/union{sys.argv[3]}.npz", A=A, R=R, V=V, **H); print("best", {k: np.round(v[0], 3).tolist() for k, v in H.items() if k != "y"})
