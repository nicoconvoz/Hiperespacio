"""The murmur over the X-ray light of two black holes: Cygnus X-1, which never goes out, and GRS 1915+105, the restless one.

Usage: python brillo.py <folder with one subfolder per RXTE observation, each with its FS46 (Standard-1) files>
"""
import sys, gzip, glob, os
import numpy as np
from murcielago import points, delay_of, listen, scramble

def table(p):
    """First binary table of a FITS file: columns as arrays, plus its header."""
    b = (gzip.open if p.endswith(".gz") else open)(p, "rb").read(); q = 0; hdu = 0; code = {"D": ">f8", "E": ">f4", "J": ">i4", "I": ">i2", "B": "u1", "X": "u1", "A": "S1"}
    while True:
        h = {}; end = False
        while not end:
            for i in range(36):
                c = b[q+80*i:q+80*i+80].decode("ascii", "replace")
                if c[:3] == "END": end = True; break
                if c[8:9] == "=": h[c[:8].strip()] = c[10:].split(" /")[0].strip().strip("'").strip()
            q += 2880
        if hdu == 1: break
        n = int(h["NAXIS"]); size = abs(int(h["BITPIX"]))//8*int(np.prod([int(h[f"NAXIS{i+1}"]) for i in range(n)])) if n else 0
        q += -(-size//2880)*2880; hdu += 1
    dt = []; zero = {}
    for i in range(1, int(h["TFIELDS"])+1):
        f = h[f"TFORM{i}"].strip(); n = int(f[:-1] or 1); n = -(-n//8) if f[-1] == "X" else n; dt.append((h[f"TTYPE{i}"], code[f[-1]], (n,))); zero[h[f"TTYPE{i}"]] = float(h.get(f"TZERO{i}", 0))
    return np.frombuffer(b, np.dtype(dt), int(h["NAXIS2"]), q), zero

def longest(folder, r=1):
    """Longest stretch with no gap and the same detectors on, in steps of 1/r second (r = 1, 2, 4 or 8): counts."""
    best = np.zeros(0)
    T, C = [], []
    for p in sorted(glob.glob(folder+"/FS46*")):
        t, zero = table(p); X = np.stack([np.asarray(t[f"XeCntPcu{i}"], float)+zero[f"XeCntPcu{i}"] for i in range(5)], 2);   # rows, 1024 bins of 1/8 s, 5 detectors
        X = X.reshape(len(t), 128*r, 8//r, 5).sum(2); T.append((t["Time"][:, :1]+np.arange(128*r)/r).ravel()); C.append(X.reshape(-1, 5))
    if not T: return best
    T, C = np.concatenate(T), np.concatenate(C); o = np.argsort(T); T, C = T[o], C[o]
    on = C > 100/r; key = on@(1 << np.arange(5)); cut = np.nonzero((np.abs(np.diff(T)-1/r) > .01) | (np.diff(key) != 0))[0]+1
    for a, b in zip(np.r_[0, cut], np.r_[cut, len(T)]):
        if key[a] and b-a > len(best): best = C[a:b].sum(1)
    return best

if __name__ == "__main__":
    rng = np.random.default_rng(5)
    print("observation | seconds, counts/s, swing %, noise share % | delay s | heard | its scrambled copies (5)")
    for d in sorted(glob.glob(sys.argv[1]+"/*")):
        c = longest(d); n = len(c)
        if n < 1000: print(os.path.basename(d), n, "seconds: too short"); continue
        k = np.arange(n); f = c/c.mean()-1; dl = delay_of(k, f); X = points(k, f, dl)
        s = f"{os.path.basename(d)} | {n}, {c.mean():.0f}, {f.std()*100:.1f}, {c.mean()**-.5/f.std()*100:.0f} | {dl}"
        if len(X) < 600: print(s, "| too few moments", len(X)); continue
        g = [listen(points(*scramble(k, f, rng), dl), rng) for _ in range(5)]; print(s, f"| {listen(X, rng):.2f} | {np.mean(g):.2f} ± {np.std(g):.2f}", flush=True)
