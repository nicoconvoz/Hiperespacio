"""Yui's falsification: is the Seven in the echo of the Sun, or did we put it there by cutting the turn in 9?

Usage: python siete_sol.py toys             suns with no vortex, any spacing and any offset of their tones
       python siete_sol.py <golf.bin> golf  |  python siete_sol.py <virgo.bin> virgo
"""
import sys, gzip
import numpy as np
SHEETS = range(7, 13)

def fits(p):
    b = open(p, "rb").read(); b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b; e = 0; h = {}
    while True:
        for i in range(36):
            c = b[e+80*i:e+80*i+80].decode("latin-1")
            if c[8:9] == "=": h[c[:8].strip()] = c[10:].split("/")[0].strip().strip("'").strip()
        done = any(b[e+80*i:e+80*i+80].strip() == b"END" for i in range(36)); e += 2880
        if done: break
    k = {-32: ">f4", -64: ">f8"}[int(h["BITPIX"])]
    if h["NAXIS"] == "2":                                          # VIRGO: time and signal; its first 64 days are shifted by 30 s, left out
        a = np.frombuffer(b, k, min(int(h["NAXIS2"]), (len(b)-e)//16)*2, e).reshape(-1, 2)[92159:, 1]; h["DATE-BEG"] = "1996-03-27"; return a, float(h["CDELT2"]), h
    return np.frombuffer(b, k, int(h["NAXIS1"]), e), float(h["CDELT1"]), h

def quarters(p, skip_red):
    """Complex echo of each 91-day quarter, 0 to 20 h, and its weight."""
    v, dt, h = fits(p); print({k: h.get(k) for k in ("INSTRUME", "DATE-BEG", "DATE-END")})
    D = int(91*86400/dt); n = 2*D; f = np.fft.rfftfreq(n, dt); band = (f > .002) & (f < .0045); L = int(72000/dt); A, W = [], []
    y0 = float(h["DATE-BEG"][:4])+(float(h["DATE-BEG"][5:7])-1)/12+float(h["DATE-BEG"][8:10])/365.25; nu = []
    for i in range(len(v)//D):
        y = y0+(i+.5)*91/365.25
        if skip_red and 1998.5 < y < 2003: continue
        x = v[i*D:(i+1)*D].astype(float); g = np.isfinite(x) & (x != 0)
        if g.mean() < .6: continue
        x = np.where(g, x-np.median(x[g]), 0); s = 1.4826*np.median(np.abs(x[g])); x[np.abs(x) > 8*s] = 0; w = g.astype(float); P = np.where(band, np.abs(np.fft.rfft(x, n))**2, 0)
        z = np.zeros(n, complex); z[:len(P)] = P; q = np.fft.irfft(np.abs(np.fft.rfft(w, n))**2)[:L]; a = np.fft.ifft(z)[:L]/(q/q[0]); A.append(a/a[0].real); W.append(q[0]); nu.append((P@f)/P.sum())
    return np.array(A), np.array(W), dt, np.mean(nu)

def step(a, dt, nu, move=0.):
    """Turns gained per even echo, mean of the first six, at the exact top of the first; and the minute of that top."""
    t = np.arange(len(a))*dt; b = a*np.exp(-2j*np.pi*nu*t); k = (t > 235*60) & (t < 257*60); i = np.flatnonzero(k); E = np.abs(b); w = max(1, int(round(240/dt)))
    c = np.convolve(E, np.ones(w)/w, "same")[i]; j = c.argmax(); s = i[max(0, j-3*w//2):j+3*w//2+1]; q = np.polyfit(t[s]-t[i[j]], np.convolve(E, np.ones(w)/w, "same")[s], 2); T = t[i[j]]-q[1]/(2*q[0])+move
    at = lambda T: np.angle((np.interp(T, t, b.real)+1j*np.interp(T, t, b.imag))*np.exp(2j*np.pi*nu*T))/(2*np.pi)
    d = np.diff([0]+[at(n*T) for n in range(1, 7)]); m = np.angle(np.exp(2j*np.pi*d).mean())/(2*np.pi) % 1; return m, T/60

def show(m, s):
    print("sheets | gained per echo | distance to a whole number"); [print(f"{n:6} | {n*m:.2f} ± {n*s:.2f} | {abs(n*m-round(n*m)):.2f}") for n in SHEETS]

def toys(N=4000, rng=np.random.default_rng(11)):
    """No vortex anywhere: tones at spacing*(order + degree/2 + offset). The offset is drawn from 0 to 1 whole turn of its range."""
    dt = 20.; t = np.arange(int(26*3600/dt))*dt; M = []
    for _ in range(N):
        D, e = rng.uniform(133, 137), rng.uniform(1, 2); nu = np.concatenate([D*(np.arange(12, 34)+l/2+e)-l*(l+1)*1.5 for l in range(4)])*1e-6; w = np.concatenate([np.full(22, a) for a in (1, 1.8, 1.1, .3)])*np.exp(-((nu*1e6-3100)/450)**2)
        c = (w@nu)/w.sum(); q = np.unique(np.concatenate([np.arange(int((k*246-14)*60/dt), int((k*246+14)*60/dt)) for k in range(1, 7)])); a = np.zeros(len(t), complex); a[q] = np.exp(2j*np.pi*np.outer(t[q], nu))@w/w.sum()*np.exp(-np.pi*1e-6*t[q]); M.append(step(a, dt, c)[0])
    M = np.array(M)*9; print(f"{N} suns without vortex: {np.mean(np.abs(M-7) < .5)*100:.1f} % gain 7 of 9 within half a sheet; share nearest to each sheet 0 to 8:", np.round(np.bincount(np.round(M).astype(int) % 9, minlength=9)/N*100).astype(int))
    m = M/9; near = np.argmin([np.abs(n*m-np.round(n*m)) for n in SHEETS], 0); print("which cut falls nearest to a whole number, 7 to 12 (%):", np.round(np.bincount(near, minlength=6)/N*100).astype(int))

def main(p, name):
    A, W, dt, nu = quarters(p, name == "golf"); a = (A*W[:, None]).sum(0)/W.sum(); m, T = step(a, dt, nu); rng = np.random.default_rng(1); R = []
    for _ in range(300):
        i = rng.integers(len(A), size=len(A)); R.append(step((A[i]*W[i, None]).sum(0)/W[i].sum(), dt, nu))
    R = np.array(R); s = np.std(np.angle(np.exp(2j*np.pi*(R[:, 0]-m))))/(2*np.pi); print(f"{name}: {len(A)} quarters, mean tone {1/nu:.0f} s, top of the echo {T:.2f} ± {R[:, 1].std():.2f} min"); show(m, s)
    print("moving the reading by -30 -20 -10 0 10 20 30 s, sheets of 9:", [round(9*step(a, dt, nu, x)[0], 1) for x in (-30, -20, -10, 0, 10, 20, 30)])
    E = np.abs(a); t = np.arange(len(a))*dt/60; e = {k: E[np.abs(t-k*122.9) < 12].max()*100 for k in range(1, 10)}; print("echo | minutes | strength %"); [print(f"{k} | {k*122.9:.0f} | {v:.1f}") for k, v in e.items()]

if __name__ == "__main__": toys() if sys.argv[1] == "toys" else main(*sys.argv[1:3])
