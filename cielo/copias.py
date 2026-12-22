"""After the blind test, and because of it (not foreseen): its copies carried only the independent rhythms, without their echoes
(multiples and sums), so an eclipse lost its shape. The same stars again, now with every rhythm found in them, up to 30.
Usage: python copias.py <folder>"""
import pickle, sys
import numpy as np
import murcielago as m
from multiprocessing import Pool
from ritmos import ritmos
from ciegas import quietas, ruido
def una(a):
    (tic, _, _, _, k, f, _, _), noises = a; k = k.astype(int); f = f.astype(float); f = (f-f.mean())/f.std(); fs = ritmos(k, f, 30, True)
    B = np.array([np.ones(len(k))]+[g(2*np.pi*x*k/144) for x in fs for g in (np.sin, np.cos)]); c = np.linalg.lstsq(B.T, f, rcond=None)[0]; e = (f-c@B).std(); D = m.delay_of(k, f); out = []
    for i, g in enumerate([None]+noises):
        X = m.points(k, f if g is None else c@B+e*g, D); out.append(m.listen(X, np.random.default_rng(i), 1200) if len(X) > 900 else np.nan)
    return tic, len(fs), e, out
if __name__ == "__main__":
    d = sys.argv[1]; al = {a[0]: a for a in pickle.load(open(d+"/luz.pkl", "rb"))}; q = quietas(list(al.values())); rng = np.random.default_rng(5); J = []
    for tic in sorted({c[1] for c in pickle.load(open(d+"/clave.pkl", "rb")) if c[0] == "B"}):
        k = al[tic][4].astype(int); G = []
        while len(G) < 5:
            kk, r = ruido(q, rng); g = np.interp(k, kk, r); G.append((g-g.mean())/g.std())
        J.append((al[tic], G))
    with Pool(3) as p: R = [r for r in p.map(una, J, 1) if np.isfinite(r[3]).all()]
    hi = lo = 0
    for t, n, e, v in sorted(R, key=lambda r: r[3][0]):
        w = "highest" if v[0] > max(v[1:]) else "lowest" if v[0] < min(v[1:]) else ""; hi += w == "highest"; lo += w == "lowest"; print(t, "rhythms", n, f"left {100*e:.0f} %", "real", round(v[0], 2), "copies", np.round(v[1:], 2), w)
    print(f"{len(R)} stars, highest {hi}, lowest {lo}, by chance {len(R)/3:.0f} in all")
