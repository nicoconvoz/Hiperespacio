"""The bat and the compass sent over a real shout: does anything bounce back from a newborn, settled black hole?

GW250114: two black holes merge and the remnant rings like a bell. The bat looks for WHEN a weaker copy of the ring comes
back; the compass reads on WHICH SHEET (the phase of the copy, one turn cut in 9). Everything is done in the time domain,
so nothing of the merger leaks into the later windows.
Usage: python eco.py <folder with H1.hdf5 and L1.hdf5 from GWOSC> [tones]     (needs numpy and h5py)
"""
import sys
import numpy as np, h5py

FS, START, GPS, N = 4096, 1420877824, 1420878141.2, 205        # N: 50 ms of data per look
MSUN = 4.925491e-6                                             # one solar mass, in seconds
rng = np.random.default_rng(7)

def load(p):
    d = np.asarray(h5py.File(p, "r")["strain/Strain"], float)*1e21
    return np.r_[0, 0, d[2:]-2*d[1:-1]+d[:-2]]                 # second difference: tames the low-frequency noise, memory of 2 samples

def whitener(d, c):
    """Inverse Cholesky factor of the noise covariance over N samples, measured away from the event."""
    n = 4*FS; w = np.hanning(n); P = []
    for a in range(c-256*FS, c+256*FS, n//2):
        if abs(a+n//2-c) > 8*FS:
            s = d[a:a+n]
            if np.isfinite(s).all(): P.append(np.abs(np.fft.rfft(s*w))**2/(w**2).sum())
    r = np.fft.irfft(np.median(P, 0)/np.log(2))[:N]
    return np.linalg.inv(np.linalg.cholesky(r[np.abs(np.subtract.outer(np.arange(N), np.arange(N)))]))

def loudest(d, c):
    """Sample where the whitened signal (30 to 400 Hz) is strongest within 50 ms of the catalogue time."""
    n = 8*FS; w = np.hanning(n); s = lambda a: np.fft.fft(d[a:a+n]*w); a0 = c-n//2
    P = np.median([np.abs(s(a0+j*n))**2 for j in range(-20, 21) if abs(j) > 1], 0); f = np.fft.fftfreq(n, 1/FS)
    y = np.abs(np.fft.ifft(np.where((f > 30) & (f < 400), s(a0)/P**.5, 0))); return a0+n//2-FS//20+int(y[n//2-FS//20:n//2+FS//20].argmax())

def bell(f, tau):
    """The ring from its start, cosine and sine, passed through the same difference (its first 2 samples are dropped)."""
    t = np.arange(-2, N)/FS; z = np.exp((2j*np.pi*f-1/tau)*t); return z[2:]-2*z[1:-1]+z[:-2]

def basis(Li, f, tau):
    h = bell(f, tau); return Li@np.stack([h.real, -h.imag], 1)  # data = Re(A h)

def amp(d, i, Li, B):
    """Complex amplitude of the ring starting at sample i, its information matrix, and the power it explains."""
    y = Li@d[i:i+N]; G = B.T@B; b = B.T@y; x = np.linalg.solve(G, b); return x[0]+1j*x[1], G, b@x

def series(d, i0, n, Li, B):
    """The same amplitude for every start in [i0, i0+n), as a filter."""
    W = np.linalg.solve(B.T@B, B.T@Li); s = d[i0:i0+n+N-1]
    return np.correlate(s, W[0], "valid")+1j*np.correlate(s, W[1], "valid")

def main(folder):
    D = [load(f"{folder}/{x}.hdf5") for x in ("H1", "L1")]; c = int((GPS-START)*FS)
    L = [whitener(d, c) for d in D]
    pk = [loudest(d, c) for d in D]                            # where the shout is loudest in each detector
    print("loudest start, GPS s after 1420878141: H1 %.4f  L1 %.4f  (L1-H1 %.1f ms)" % (*[(i/FS+START-1420878141) for i in pk], (pk[1]-pk[0])/FS*1e3))
    F, T = np.arange(180, 321, 4.), np.arange(1, 12.1, .5)/1e3; fit = {}
    print("start after the loudest (ms) | ring Hz, fade ms | signal to noise")
    for ms in (0, 1, 2, 3.4, 5, 6.5):
        o = round(ms*FS/1e3); g = np.array([[sum(amp(d, i+o, Li, basis(Li, f, t))[2] for d, Li, i in zip(D, L, pk)) for t in T] for f in F])
        a, b = np.unravel_index(g.argmax(), g.shape); w = np.exp((g-g.max())/2); w /= w.sum(); mf, mt = w.sum(1)@F, w.sum(0)@T
        fit[ms] = (mf, mt); print(f"{ms:4} | {mf:.0f} ± {(w.sum(1)@(F-mf)**2)**.5:.0f}, {mt*1e3:.1f} ± {(w.sum(0)@(T-mt)**2)**.5*1e3:.1f} | {g.max()**.5:.1f}", flush=True)
    f, tau = fit[3.4]; o = round(3.4*FS/1e3); Q = np.pi*f*tau
    if Q > 2.2:
        spin = 1-((Q-.7)/1.4187)**(1/-.499); m = (1.5251-1.1568*(1-spin)**.1292)/(2*np.pi*f)/MSUN
        print(f"mass and spin of the remnant from the ring alone: {m:.0f} suns as seen here ({m/1.09:.0f} at the source), spin {spin:.2f}")
    BB = [basis(Li, f, tau) for Li in L]; A0, I0 = zip(*[amp(d, i+o, Li, B)[:2] for d, i, Li, B in zip(D, pk, L, BB)])
    k = np.array([abs(a)**2*np.trace(G)/2 for a, G in zip(A0, I0)]); k = k/k.sum()        # weight of each detector
    lo, hi, NE = int(.05*FS), FS, 4; span = NE*hi+1; norm = [1/a for a in A0]
    def eps(e0, inj=None):
        """Echo relative to the ring (complex) per detector and together, for every delay up to 4 s after sample e0 (H1)."""
        r = []
        for j, (d, Li, B) in enumerate(zip(D, L, BB)):
            i = e0+pk[j]-pk[0]; s = d[i:i+span+N].copy()
            if inj:
                for dl, z in inj: s[dl:dl+N] += (A0[j]*z*bell(f, tau)).real
            r.append(series(s, 0, span, Li, B)*norm[j])
        return r, k[0]*r[0]+k[1]*r[1]
    dl = np.arange(lo, hi); turn = np.exp(-2j*np.pi*np.outer(np.arange(9), np.arange(1, NE+1))/9)
    one = lambda e: np.abs(e[lo:hi]).max()
    def comb(e):
        C = np.abs(turn@np.stack([e[n*dl] for n in range(1, NE+1)]))/NE; a = np.unravel_index(C.argmax(), C.shape); return C.max(), dl[a[1]]/FS, a[0]
    sheet = lambda z: int(np.round(np.angle(z)/(2*np.pi)*9)) % 9 or 9
    ev, e = eps(pk[0]+o); j = lo+int(np.abs(e[lo:hi]).argmax()); cb = comb(e)
    # the noise: the same looks where nothing happened, on both sides of the event
    off = [c+int(s*FS) for s in np.r_[np.arange(-250, -9, 1.), np.arange(9, 250, 1.)]]
    E = [eps(i)[1] for i in off]; b1 = np.array([one(x) for x in E]); b2 = np.array([comb(x)[0] for x in E])
    sig = np.sqrt(np.mean([np.mean(np.abs(x)**2) for x in E])/2)
    print(f"noise per look, as a fraction of the ring: {sig*100:.1f} %; looks: {len(off)}")
    print(f"ONE ECHO   strongest {abs(e[j])*100:.0f} % at {j/FS*1e3:.0f} ms; noise reaches that in {np.mean(b1 >= abs(e[j]))*100:.0f} % of its looks; sheet together {sheet(e[j])}, H1 {sheet(ev[0][j])}, L1 {sheet(ev[1][j])}")
    print(f"FOUR ECHOES strongest {cb[0]*100:.0f} % every {cb[1]*1e3:.0f} ms, {cb[2]} sheets each; noise reaches that in {np.mean(b2 >= cb[0])*100:.0f} % of its looks")
    # echoes put by hand into real noise
    t1, t2 = np.quantile(b1, .95), np.quantile(b2, .95); print(f"thresholds (5 % of noise looks): one {t1*100:.0f} %, four {t2*100:.0f} %")
    print("echo put by hand | seen, one | seen, four | delay error ms: middle, 16 to 84 % | sheets H1 and L1 within one (one)")
    for a in (.05, .1, .15, .2, .25, .3, .4, .5):
        r = []
        for i in off[::2]:
            q = int(rng.integers(lo, hi)); z = a*np.exp(2j*np.pi*rng.random()); xv, x = eps(i, [(q, z)]); u = lo+int(np.abs(x[lo:hi]).argmax()); ok = (u-q)/FS*1e3
            s = int(rng.integers(9)); y = eps(i, [(n*q, z*np.exp(2j*np.pi*s*n/9)) for n in range(1, NE+1)])[1]
            r.append((one(x) > t1, comb(y)[0] > t2, min((sheet(xv[0][u])-sheet(xv[1][u])) % 9, (sheet(xv[1][u])-sheet(xv[0][u])) % 9) <= 1, ok))
        m = np.mean(r, 0)*100; v = np.quantile([x[3] for x in r], [.5, .16, .84]); print(f"{a*100:4.0f} % | {m[0]:3.0f} % | {m[1]:3.0f} % | {v[0]:.1f}, {v[1]:.1f} to {v[2]:.1f} | {m[2]:3.0f} %", flush=True)

def tones(folder):
    """Idea of the Captain: the hole may give back a tone that is not its own. Nine tones, each fading in 4 of its turns or less."""
    D = [load(f"{folder}/{x}.hdf5") for x in ("H1", "L1")]; c = int((GPS-START)*FS); L = [whitener(d, c) for d in D]; pk = [loudest(d, c) for d in D]
    F = [60, 90, 130, 180, 250, 350, 500, 700, 1000]; lo, hi = int(.05*FS), FS; bank = [[basis(Li, f, 1.2/f) for f in F] for Li in L]
    def best(e0):
        P = np.zeros((len(F), hi-lo))
        for j, (d, Li) in enumerate(zip(D, L)):
            for a, B in enumerate(bank[j]): P[a] += np.abs(series(d, e0+pk[j]-pk[0]+lo, hi-lo, Li, B))**2*np.trace(B.T@B)/2
        return P.max(1)
    ev = best(pk[0]); off = np.array([best(c+int(s*FS)) for s in np.r_[np.arange(-200, -9, 2.), np.arange(9, 200, 2.)]])
    print("tone Hz | strongest echo, signal to noise | noise reaches it in")
    for a, f in enumerate(F): print(f"{f:5} | {ev[a]**.5:.1f} | {np.mean(off[:, a] >= ev[a])*100:.0f} %")
    print(f"any tone: noise reaches the strongest in {np.mean((off/np.median(off, 0)).max(1) >= (ev/np.median(off, 0)).max())*100:.0f} % of {len(off)} looks")

if __name__ == "__main__": (tones if "tones" in sys.argv[2:] else main)(sys.argv[1])
