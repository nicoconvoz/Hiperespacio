"""The bat of the woven space, sent over real light: how many dimensions does the light of a star walk through?

Every moment of the light curve becomes a point (its brightness now and at eight earlier times). Moments that look alike
are neighbours. A murmur spreads over those links; the way its return fades gives the dimension: return ~ t^(-d/2).
A star with one rhythm draws a ring (1), with two independent rhythms a torus (2), with four a shape of dimension 4.
This is the dimension of the star's behaviour, not of the space around it.
Usage: python murcielago.py control
"""
import sys
import numpy as np

M, K, N = 9, 12, 2000                   # coordinates per moment, neighbours, moments

def read(path):
    """TIME and PDCSAP_FLUX of a TESS light curve in 10-minute bins (bin number, relative flux, noise of a bin)."""
    b = open(path, "rb").read(); p = 0; hdu = 0
    code = {"D": ">f8", "E": ">f4", "J": ">i4", "I": ">i2", "K": ">i8", "B": "u1"}
    while True:
        h = {}; end = False
        while not end:
            for i in range(36):
                c = b[p+80*i:p+80*i+80].decode("ascii")
                if c[:3] == "END": end = True; break
                if c[8:9] == "=": h[c[:8].strip()] = c[10:].split("/")[0].strip().strip("'").strip()
            p += 2880
        size = abs(int(h["BITPIX"]))//8*int(np.prod([int(h[f"NAXIS{i+1}"]) for i in range(int(h["NAXIS"]))])) if int(h["NAXIS"]) else 0
        if hdu == 1: break
        p += -(-size//2880)*2880; hdu += 1
    dt = []
    for i in range(1, int(h["TFIELDS"])+1):
        f = h[f"TFORM{i}"]; n = int(f[:-1] or 1); dt.append((h[f"TTYPE{i}"], code[f[-1]], (n,)) if n > 1 else (h[f"TTYPE{i}"], code[f[-1]]))
    t = np.frombuffer(b, np.dtype(dt), int(h["NAXIS2"]), p)
    T, F, Q = (np.asarray(t[c], float) for c in ("TIME", "PDCSAP_FLUX", "QUALITY"))
    ok = np.isfinite(T) & np.isfinite(F) & (Q == 0); T, F = T[ok], F[ok]
    if len(T) < 5000 or np.median(F) <= 0: return None
    F = F/np.median(F)-1; d = np.diff(F); noise = np.median(np.abs(d-np.median(d)))*1.4826/2**.5
    k = ((T-T[0])*144).astype(int); n = np.bincount(k); s = np.bincount(k, F); g = n >= 3
    return np.nonzero(g)[0], s[g]/n[g], noise/np.median(n[g])**.5

def points(k, f, delay):
    """The moments: brightness now and at M-1 earlier times, only where all of them were observed."""
    full = np.full(k[-1]+1, np.nan); full[k] = (f-f.mean())/f.std()
    i = np.arange((M-1)*delay, len(full)); X = np.stack([full[i-j*delay] for j in range(M)], 1); g = np.isfinite(X).all(1)
    return X[g]

def delay_of(k, f):
    """A quarter of the main rhythm: where the light stops looking like itself."""
    full = np.zeros(k[-1]+1); full[k] = f-f.mean(); a = np.fft.irfft(np.abs(np.fft.rfft(full, 2*len(full)))**2)[:len(full)//4]
    z = np.nonzero(a < 0)[0]; return int(max(1, z[0])) if len(z) else len(a)//M

def listen(X, rng, n=N):
    """Exact return of the murmur over the links; the dimension is read where the slope is flattest, away from both ends."""
    if len(X) > n: X = X[np.sort(rng.choice(len(X), n, replace=False))]
    n = len(X); q = (X**2).sum(1); D = q[:, None]+q[None]-2*X@X.T; np.fill_diagonal(D, np.inf)
    v = np.argpartition(D, K, 1)[:, :K]; A = np.zeros((n, n)); A[np.repeat(np.arange(n), K), v.ravel()] = 1; A = np.maximum(A, A.T)
    g = A.sum(1)**-.5; w = np.clip(1-np.linalg.eigvalsh(A*g[:, None]*g[None]), 0, None)
    t = np.geomspace(1, 3000, 60); P = np.exp(-np.outer(t, w)).mean(1)-(w < 1e-9).sum()/n
    good = P > 5/n; t, P = t[good], P[good]
    if len(t) < 12: return np.nan
    s = -2*np.gradient(np.log(P), np.log(t)); L = 8; m = [(np.ptp(s[i:i+L]), s[i:i+L].mean()) for i in range(3, len(s)-L)]
    return min(m)[1] if m else np.nan

def scramble(k, f, rng):
    """The control: same rhythms' strengths and same brightness values, with the relation between phases erased."""
    y = np.fft.rfft(f-f.mean()); y = y*np.exp(2j*np.pi*rng.random(len(y))); y[0] = 0; g = np.fft.irfft(y, len(f))
    return k, np.sort(f)[np.argsort(np.argsort(g))]

if __name__ == "__main__":
    rng = np.random.default_rng(4); k = np.arange(3700)
    P = np.array([1, 2**.5, 3**.5*.77, 5**.5*.71, 7**.5*.33])*31.7
    print("rhythms put | noise 0, 2, 5, 10, 20 % of the signal: dimension heard")
    for d in range(1, 6):
        r = []
        for noise in (0, .02, .05, .1, .2):
            f = sum(np.sin(2*np.pi*k/P[i]+i) for i in range(d)); f = f+noise*f.std()*rng.standard_normal(len(k)); r.append(listen(points(k, f, delay_of(k, f)), rng))
        print(d, np.round(r, 2), flush=True)
    f = rng.standard_normal(len(k)); print("only noise", round(listen(points(k, f, 1), rng), 2))
