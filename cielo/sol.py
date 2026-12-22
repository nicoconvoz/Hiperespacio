"""The bat, the compass and the murmur over our own Sun.

Usage: python sol.py eco <folder>      sound that crosses the Sun and comes back (golf.bin and manchas.txt)
       python sol.py manchas <folder>  sunspots since 1749 and the field of the two poles (manchas.txt and polos.html)
"""
import sys, gzip, re
import numpy as np
from murcielago import points, delay_of, listen, scramble
from latido import smooth, report, sense

def spots(folder):
    a = np.array([[float(x) for x in l.replace("*", "").split()[:4]] for l in open(folder+"/manchas.txt") if l.strip()]); return a[:, 2], a[:, 3]

def echo(folder):
    b = open(folder+"/golf.bin", "rb").read(); b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b; e = 0
    while b" END "+b" "*20 not in b" "+b[e:e+2880]: e += 2880
    v = np.frombuffer(b, ">f4", 40845600, e+2880); g = np.isfinite(v) & (v != 0); v = np.where(g, v, 0).astype(float); print(f"{len(v)*20/86400/365.25:.1f} years every 20 s, {g.mean()*100:.0f} % observed")
    D = 91*4320; n = 2*D; f = np.fft.rfftfreq(n, 20); band = (f > .002) & (f < .0045); f0 = f[band]; L = 6*3*60*13; A, W, M, Y, S = [], [], [], [], []; edge = np.arange(2430e-6, 3920e-6, 135.1e-6)
    for i in range(len(v)//D):                                      # quarters of 91 days
        x, w = v[i*D:(i+1)*D], g[i*D:(i+1)*D].astype(float)
        if w.mean() < .6: continue
        x = np.where(w > 0, x-x[w > 0].mean(), 0); x = np.where(np.abs(x) < 8*x[w > 0].std(), x, 0); P = np.where(band, np.abs(np.fft.rfft(x, n))**2, 0)
        z = np.zeros(n, complex); z[:len(P)] = P; a = np.fft.ifft(z)[:L]; q = np.fft.irfft(np.abs(np.fft.rfft(w, n))**2)[:L]; a = a/(q/q[0]); A.append(a/a[0].real); u = P[band]*np.exp(2j*np.pi*f0*246*60); S.append([u[(f0 >= e0) & (f0 < e0+135.1e-6)].sum() for e0 in edge]); W.append(q[0]); Y.append(1996.277+(i+.5)*91/365.25); M.append((P[band]@f0)/P[band].sum())
    A, W, Y = np.array(A), np.array(W), np.array(Y); nu = np.mean(M); a = (A*W[:, None]).sum(0)/W.sum(); E = np.abs(a); m = np.arange(L)/3
    s = np.convolve(E, np.ones(15)/15, "same"); pk = [j for j in range(90, L-60) if s[j] == s[j-60:j+61].max()]
    print(f"mean tone: one turn every {1/nu:.0f} s; quarters used: {len(A)}\nechoes: minutes | strength, % of the shout"); [print(f"{m[j]:6.1f} | {E[j]*100:.1f}") for j in pk[:14]]
    T0 = max((j for j in pk if m[j] < 480), key=lambda j: s[j]); print(f"strongest before 8 h: {m[T0]:.1f} min")
    turn = lambda z: np.angle(z)/(2*np.pi)*9; h = [turn(a[n*T0]) % 9 for n in range(1, 13) if n*T0 < L]; print("compass, sheet of each echo:", np.round(h, 1), "| step:", np.round(np.diff([0]+h) % 9, 1))
    # added after seeing the first 7 years: each group of tones against itself, so that a change of loudness between tones cannot pass for a delay
    S = np.array(S); ref = S.sum(0); fix = (np.angle(S*ref.conj())/(2*np.pi*(edge+67.5e-6)))@(np.abs(ref)/np.abs(ref).sum())
    t, r = spots(folder); ph = np.angle(A[:, T0]*np.conj(a[T0]))/(2*np.pi*nu); yr = np.arange(int(Y[0]), int(Y[-1])+1); R = []
    for y in yr:
        k = (Y >= y) & (Y < y+1)
        if k.sum() >= 2: R.append((y, ph[k].mean(), ph[k].std(ddof=1)/k.sum()**.5, np.mean([r[np.abs(t-u) < .125].mean() for u in Y[k]]), fix[k].mean(), fix[k].std(ddof=1)/k.sum()**.5))
    R = np.array(R); print("year | echo ahead by, s: all tones together | tone by tone | sunspots"); [print(f"{int(y)} | {p:+.2f} ± {q:.2f} | {a:+.2f} ± {b:.2f} | {c:.0f}") for y, p, q, c, a, b in R]
    print(f"correlation, yearly: {np.corrcoef(R[:, 1], R[:, 3])[0, 1]:.2f} together, {np.corrcoef(R[:, 4], R[:, 3])[0, 1]:.2f} tone by tone, over {len(R)} years")
    # GOLF listened to the other wing of the sodium line (red) from 30 Oct 1998 to 19 Nov 2002, which weighs the tones differently (arXiv:1502.07607)
    blue = (Y < 1998.5) | (Y > 2003); b0 = (A[blue]*W[blue, None]).sum(0)[T0]; pb = np.angle(A[blue, T0]*np.conj(b0))/(2*np.pi*nu); sb = np.array([r[np.abs(t-u) < .125].mean() for u in Y[blue]]); yb = Y[blue].astype(int)
    G = np.array([(pb[yb == y].mean(), sb[yb == y].mean()) for y in np.unique(yb) if (yb == y).sum() >= 2]); s = np.polyfit(sb, pb, 1)[0]
    print(f"blue wing only: correlation {np.corrcoef(G.T)[0, 1]:.2f} over {len(G)} years; {s*100:+.2f} s ahead per 100 spots; mean ahead in red wing {ph[~blue].mean():+.2f} s")
    np.savez(folder+"/eco.npz", m=m, E=E, years=np.unique(yb)[[(yb == y).sum() >= 2 for y in np.unique(yb)]], G=G)
    print("sheet of the 246-minute echo, blue wing:", np.round(turn((A[blue]*W[blue, None]).sum(0)[[n*T0 for n in range(1, 7)]]) % 9, 1))

def cycle(folder, rng=np.random.default_rng(8)):
    t, r = spots(folder); n = len(r); print(f"{n} months, {t[0]:.0f} to {t[-1]:.1f}"); y = r**.5; f = np.fft.rfftfreq(n, 1/12); q = (f > 1/60) & (f < 1)
    def height(y): P = np.abs(np.fft.rfft(y-y.mean()))**2; P[0] = P[1]; B = smooth(P, 40); return (P/B)[q], B
    R, B = height(y); C = [height(np.fft.irfft((rng.standard_normal(len(B))+1j*rng.standard_normal(len(B)))*B**.5, n))[0].max() for _ in range(300)]; report(R, C, 1/f[q], "years", "clock")
    k = np.arange(n); a = sense(r); g = [sense(scramble(k, r, rng)[1]).mean() for _ in range(300)]; print(f"sense: {(a.mean()-np.mean(g))/np.std(g):+.1f} deviations | at 1 to 64 months:", np.round(a, 2))
    sm = np.convolve(r, np.r_[.5, np.ones(11), .5]/12, "valid")
    for lab, x in (("monthly", r), ("13-month mean", sm)):
        k = np.arange(len(x)); d = delay_of(k, x); X = points(k, x, d); h = listen(X, rng); g = [listen(points(*scramble(k, x, rng), d), rng) for _ in range(8)]; print(f"murmur, {lab}: delay {d} months, {len(X)} moments, heard {h:.2f}, scrambled {np.mean(g):.2f} ± {np.std(g):.2f}", flush=True)
    p = np.array([[float(z) for z in m] for m in re.findall(r"(-?\d+)N +(-?\d+)S +-?\d+Avg +20nhz filt: +(-?\d+)Nf +(-?\d+)Sf", open(folder+"/polos.html", encoding="latin-1").read())])
    print(f"poles: {len(p)} readings, north against south: raw {np.corrcoef(p[:, 0], p[:, 1])[0, 1]:.2f}, yearly wobble removed {np.corrcoef(p[:, 2], p[:, 3])[0, 1]:.2f}; opposite in {np.mean(p[:, 2]*p[:, 3] < 0)*100:.0f} % of them")

if __name__ == "__main__": {"eco": echo, "manchas": cycle}[sys.argv[1]](sys.argv[2])
