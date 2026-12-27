"""Every age of the kick apart: the best that each age can do with places and with half the velocities, and the covered half at the end.
Usage: python epocas.py <folder> <seed> <from Myr> <to Myr> [index of a kick of the library to plant]"""
import sys, time
import numpy as np
from union import *
from golpe import sortear
def probar(E, sitio, rng, t0, t1, primera=1500, n=400, vueltas=7):
    F = E[RAMA(E) & (E[:, 0] > -40) & (E[:, 0] < -22)]; r = np.clip([PARTE(E, e) for e in F], .05, .95); q = np.random.default_rng(3).permutation(len(F)) % 2 == 0; base = nota(mapa(QUIETO), E)[0][0]
    def medir(g): g["y"] = np.concatenate([lanzar({k: v[c:c+100] for k, v in g.items()}, *sitio, lupa=True) for c in range(0, len(g["T"]), 100)]); return nota(mapa(g["y"]), E)[0]-base, ritmo(g["y"], F[q], r[q]).sum(1)
    H = sortear(rng, primera); H["T"] = rng.integers(t0, t1+1, primera); H["s0"] = rng.uniform(-55, -20, primera); H["b"] = np.exp(rng.uniform(np.log(.01), np.log(.4), primera)); A, R = medir(H); paso = 1.
    for _ in range(vueltas):
        j = rng.choice(np.argsort(-(A+R))[:40], n); z = lambda s: paso*s*rng.standard_normal(n)
        g = dict(T=np.clip(H["T"][j]+z((t1-t0)/3), t0, t1).astype(int), s0=np.clip(H["s0"][j]+z(4), -60, -10), b=np.clip(H["b"][j]*np.exp(z(.5)), .005, 1), an=H["an"][j]+z(.6), a=np.clip(H["a"][j]*np.exp(z(.6)), .003, .5), dv=np.clip(H["dv"][j]*np.exp(z(.4)), .2, 30), w=H["w"][j]+z(.5)[:, None]*rng.standard_normal((n, 3))); g["w"] /= np.linalg.norm(g["w"], axis=1)[:, None]
        a, b = medir(g); H = {k: np.concatenate([H[k], g[k]]) for k in g}; A = np.concatenate([A, a]); R = np.concatenate([R, b]); paso *= .75
    i = np.argsort(-(A+R))[:200]; H = {k: v[i] for k, v in H.items()}; return H, A[i], R[i], ritmo(H["y"], F[~q], r[~q]).sum(1)
if __name__ == "__main__":
    S = sys.argv[1]; s, t0, t1 = map(int, sys.argv[2:5]); t = time.time(); rng = np.random.default_rng(s); m = Marco(tabla(S+"/Table7.fits")); p = np.load(S+"/orbita.npy"); sitio = (rio_de_hoy(p, m, 901), m, p); E = estrellas(S); que = "GD-1"
    if len(sys.argv) > 5: B = cargar(S); j = int(sys.argv[5]); E = inventar(np.random.default_rng(j), B["y"][j], E, 0); que = f"planted T {B['T'][j]} place {B['s0'][j]:.0f}"
    H, A, R, V = probar(E, sitio, rng, t0, t1); masa = H["dv"]*(H["b"]**2+H["a"]**2)/H["b"]*200/2/4.30091e-6/1e6
    y = H['y'][0]; n0 = (y[:, 5]*((y[:, 1] > .8) & (y[:, 1] < 2) & (y[:, 0] > -38) & (y[:, 0] < -26))).sum()
    print(f"{que} | {t0}-{t1} Myr: places +{A[0]:.1f}, half seen {R[0]:+.1f}, COVERED {V[0]:+.1f}, sum {A[0]+R[0]:.1f}, share in the branch {n0/(y[:, 5]*(abs(y[:, 0]+32) < 6)).sum():.2f} | T {H['T'][0]} place {H['s0'][0]:.1f} pass {1000*H['b'][0]:.0f} pc size {1000*H['a'][0]:.0f} pc kick {H['dv'][0]:.2f} km/s mass {masa[0]:.2f} million", round(time.time()-t), "s", flush=True)
    if que == "GD-1": np.savez(f"{S}/epoca{t0}.npz", A=A, R=R, V=V, **H)
