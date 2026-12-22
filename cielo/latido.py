"""A hunch of the Captain: the steady black hole beats on another clock, and the two of them turn in opposite senses.

Usage: python latido.py <folder of RXTE observations, as in brillo.py> <folder with cygx1.lc and grs1915.lc from the RXTE all-sky monitor>
"""
import sys, os, glob
import numpy as np
from brillo import longest, table
from murcielago import scramble
rng = np.random.default_rng(6)

def smooth(P, half):
    """The spectrum without its peaks: a straight line in log-log through each neighbourhood, leaving out the point itself."""
    i = np.arange(1, len(P)); x = np.log(i); y = np.log(np.maximum(P[1:], P[1:].max()*1e-12)); out = np.zeros(len(i))
    for j in range(len(i)):
        s = np.r_[max(0, j-half):max(0, j-2), j+3:min(len(i), j+half+1)]; X = x[s]-x[j]; Y = y[s]; X0 = X.mean(); v = ((X-X0)**2).sum(); out[j] = Y.mean()-X0*(X-X0)@Y/v
    return np.r_[P[0], np.exp(out)]

def report(R, C, x, unit, label, m=200):
    """R: height over the smooth spectrum. C: greatest height in each copy with the same spectrum and no rhythm."""
    th = np.quantile(C, .99); top = []
    for j in np.argsort(R)[::-1]:
        if all(abs(j-q) > 3 for q in top): top.append(j)
        if len(top) == 3: break
    print(f"{label} | copies reach {th:.1f} | " + " · ".join(f"{x[j]:.4g} {unit} ({R[j]:.1f})" for j in top) + (" | BEAT" if R[top[0]] > th else " | none"), flush=True)

def slow(p, name, copies=100):
    """Fifteen years in half-day steps, missing steps left at zero, in the data and in the copies alike."""
    t, _ = table(p); s = (t["BAND"][:, :3] == np.array([b"S", b"U", b"M"])).all(1); T, r = (np.asarray(t[c], float).ravel()[s] for c in ("TIME", "RATE"))
    ok = np.isfinite(r) & np.isfinite(T); T, r = T[ok], r[ok]; b = np.floor((T-T.min())*2).astype(int); n = np.bincount(b); m = np.bincount(b, r)/np.maximum(n, 1)
    g = (n > 0) & (m > 0); L = len(n); f = np.fft.rfftfreq(L, .5); q = (f >= 1/500) & (f <= 1/2)
    def height(y): y = np.where(g, y-y[g].mean(), 0); P = np.abs(np.fft.rfft(y))**2; B = smooth(P, 40); return (P/B)[q], B
    np.seterr(invalid="ignore")                                   # the zero frequency, never used
    y = np.where(g, np.log(np.where(g, m, 1)), 0); R, B = height(y); C = []
    for _ in range(copies):
        z = rng.standard_normal(len(B))+1j*rng.standard_normal(len(B)); C.append(height(np.fft.irfft(z*B**.5, L))[0].max())
    report(R, C, 1/f[q], "days", f"{name}, {L/2/365.25:.1f} years, {g.mean()*100:.0f} % observed, slow")

def fast(d, copies=100):
    c = longest(d, 8); n = 512; k = len(c)//n                       # looks of 64 seconds
    if k < 10: return
    x = c[:k*n].reshape(k, n); x = x/x.mean(1, keepdims=True)-1; w = np.hanning(n); A = np.abs(np.fft.rfft(x*w))**2; f = np.fft.rfftfreq(n, 1/8); g = (f >= 1) & (f <= 3.9)
    P = A.mean(0); B = smooth(P, 25); e = (A[:, g]/B[g]).mean(1)**.5; C = []      # e: how strong each look is, kept in the copies
    for _ in range(copies):
        z = (rng.standard_normal((k, len(B)))+1j*rng.standard_normal((k, len(B))))*B**.5*e[:, None]; y = np.fft.irfft(z, n); Q = (np.abs(np.fft.rfft(y*w))**2).mean(0); C.append((Q/smooth(Q, 25))[g].max())
    report((P/B)[g], C, 1/f[g], "s", os.path.basename(d)+" fast")

def sense(f):
    """Positive: rises suddenly and fades slowly. Reversing time changes the sign."""
    a = [];
    for s in (1, 2, 4, 8, 16, 32, 64): d = f[s:]-f[:-s]; a.append((d**3).mean()/(d**2).mean()**1.5)
    return np.array(a)

if __name__ == "__main__":
    for p, n in (("cygx1", "Cygnus X-1"), ("grs1915", "GRS 1915+105")): slow(f"{sys.argv[2]}/{p}.lc", n)
    D = sorted(glob.glob(sys.argv[1]+"/*"))
    for d in D: fast(d)
    print("sense | mean, in deviations of 200 scrambled copies | at 1, 2, 4, 8, 16, 32, 64 s")
    for d in D:
        c = longest(d)
        if len(c) < 1000: continue
        f = c/c.mean()-1; k = np.arange(len(f)); a = sense(f); g = [sense(scramble(k, f, rng)[1]).mean() for _ in range(200)]
        print(f"{os.path.basename(d)} | {a.mean():+.3f}, {(a.mean()-np.mean(g))/np.std(g):+.1f} | "+" ".join(f"{v:+.2f}" for v in a), flush=True)
