"""Yui's blind test. Three separate steps, so that the instruments never see the key:
  python ciegas.py armar  <folder>   rhythms put into real quiet stars; writes sobres.pkl (what is heard) and clave.pkl (the truth)
  python ciegas.py oir    <folder>   reads only sobres.pkl; writes respuestas.pkl
  python ciegas.py abrir  <folder>   opens the key and counts

Fixed before running (2026-12-22):
  Part A. 1 to 5 rhythms, 3 to 25 turns a day, at least 0.3 apart, each 0.15 to 1 times the strongest; the noise is a real
  quiet star of the same sector (its times, gaps and noise), 5, 10 or 25 % of the signal. 20 stars of each kind, 300 in all.
  Half of them (even envelopes) teach the bat how each dimension sounds at each noise; the other half are the exam. Chance: 20 %.
  Part B. 30 real stars with four or more strong rhythms, each beside 5 copies made of its own fitted rhythms plus real quiet
  noise as large as what is left over. If the bat cannot tell them apart, the real one is the highest or the lowest of the six
  in 1 of 3 cases.
  Forecast: the count of rhythms is right in 90 % or more at every noise. The bat is right in 60 % or more at 5 % and falls to
  less than 35 % at 25 %. Real stars and copies: not told apart (extremes in less than half of the stars).
"""
import pickle, sys
import numpy as np
import murcielago as m
from multiprocessing import Pool
from ritmos import ritmos
def quietas(o): return [a for a in o if a[6]/a[5].std() > .4 and len(a[4]) > 2300]
def ruido(q, rng): a = q[rng.integers(len(q))]; r = a[5].astype(float); return a[4].astype(int), (r-r.mean())/r.std()
def fuertes(ind): return sum(x[1] > .1*ind[0][1] for x in ind) if ind else 0
def armar(d):
    o = pickle.load(open(d+"/luz.pkl", "rb")); q = quietas(o); rng = np.random.default_rng(20261222); S, C = [], []; print("quiet stars", len(q))
    for n in range(1, 6):
        for e in (.05, .10, .25):
            for _ in range(20):
                while True:
                    F = rng.uniform(3, 25, n)
                    if n == 1 or np.diff(np.sort(F)).min() > .3: break
                A = np.append(1, np.exp(rng.uniform(np.log(.15), 0, n-1))); k, r = ruido(q, rng)
                s = sum(a*np.sin(2*np.pi*x*k/144+p) for a, x, p in zip(A, F, rng.uniform(0, 6.283, n))); S.append((k, s/s.std()+e*r)); C.append(("A", n, e))
    rit = {x[0]: x for x in pickle.load(open(d+"/ritmos.pkl", "rb"))}; al = {a[0]: a for a in o}
    cand = [t for t, x in rit.items() if fuertes(x[6]) >= 4]; cand = [cand[i] for i in rng.permutation(len(cand))[:30]]
    for tic in cand:
        k, f = al[tic][4].astype(int), al[tic][5].astype(float); f = (f-f.mean())/f.std(); fs = [x[0] for x in rit[tic][6]]
        B = np.array([np.ones(len(k))]+[g(2*np.pi*x*k/144) for x in fs for g in (np.sin, np.cos)]); c = np.linalg.lstsq(B.T, f, rcond=None)[0]; e = (f-c@B).std()
        S.append((k, f)); C.append(("B", tic, "real"))
        for _ in range(5):
            kk, r = ruido(q, rng); g = np.interp(k, kk, r) if len(kk) < len(k) else r[:len(k)]; g = (g-g.mean())/g.std(); S.append((k, c@B+e*g)); C.append(("B", tic, "copy"))
    p = rng.permutation(len(S)); pickle.dump([S[i] for i in p], open(d+"/sobres.pkl", "wb")); pickle.dump([C[i] for i in p], open(d+"/clave.pkl", "wb")); print("envelopes", len(S))
def uno(a):
    i, (k, f) = a; X = m.points(k, f, m.delay_of(k, f)); h = m.listen(X, np.random.default_rng(i), 1200) if len(X) > 900 else np.nan
    return h, fuertes(ritmos(k, f, 12)[0])
def oir(d):
    S = pickle.load(open(d+"/sobres.pkl", "rb"))
    with Pool(3) as p: pickle.dump(p.map(uno, list(enumerate(S)), 8), open(d+"/respuestas.pkl", "wb"))
    print("heard", len(S))
def abrir(d):
    C = pickle.load(open(d+"/clave.pkl", "rb")); R = np.array(pickle.load(open(d+"/respuestas.pkl", "rb")), float); par = np.arange(len(C)) % 2 == 0
    for e in (.05, .10, .25):
        g = np.array([c[0] == "A" and c[2] == e for c in C]); n = np.array([c[1] if c[0] == "A" else 0 for c in C]); ok = g & np.isfinite(R[:, 0])
        med = np.array([np.median(R[ok & par & (n == j), 0]) for j in range(1, 6)]); ex = ok & ~par; dice = 1+np.abs(R[ex, 0][:, None]-med).argmin(1)
        print(f"noise {100*e:.0f} %: bat right {100*np.mean(dice == n[ex]):.0f} % of {ex.sum()}, within one {100*np.mean(abs(dice-n[ex]) <= 1):.0f} %, sounds {np.round(med, 2)} | count right {100*np.mean(R[g, 1] == n[g]):.0f} % of {g.sum()}, by number {[int(100*np.mean(R[g & (n == j), 1] == j)) for j in range(1, 6)]} | without reading {(g & ~ok).sum()}")
    T = {}
    for c, r in zip(C, R):
        if c[0] == "B": T.setdefault(c[1], {"real": [], "copy": []})[c[2]].append(r[0])
    z = [(v["real"][0], np.array(v["copy"])) for v in T.values() if np.isfinite(v["real"]+v["copy"]).all()]
    hi = sum(a > b.max() for a, b in z); lo = sum(a < b.min() for a, b in z); print(f"real beside copies: {len(z)} stars, real highest {hi}, lowest {lo}, by chance {len(z)/3:.0f} in all; median difference {np.median([a-np.median(b) for a, b in z]):+.2f}")
    for t, v in T.items():
        if t == 70489756: print("WZ Sculptoris", np.round(v["real"], 2), "copies", np.round(v["copy"], 2))
if __name__ == "__main__": {"armar": armar, "oir": oir, "abrir": abrir}[sys.argv[1]](sys.argv[2])
