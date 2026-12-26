"""Can the rhythms of WZ Sculptoris be used as clocks? Precision of each clock, and what the orbit of Gaia DR4 would do to it.
A companion moves the star along the line of sight, so its light arrives early or late: the same seconds in every rhythm.
Usage: python reloj.py <light curve .fits> <light curve .fits> [...]"""
import sys
import numpy as np
import murcielago as m
from firmes import fit, refine
from ritmos import ritmos
CLOCKS = [10.424, 15.207, 9.687, 12.330]; DAY = 86400.
def curve(path):
    """Barycentric time (BJD - 2457000) and relative flux of every good cadence, not binned."""
    keep = {}; old = np.frombuffer                              # murcielago.read bins the data: take its table before that
    def spy(*a): keep["t"] = old(*a); return keep["t"]
    np.frombuffer = spy
    try: m.read(path)
    finally: np.frombuffer = old
    t = keep["t"]; T, F, Q = (np.asarray(t[c], float) for c in ("TIME", "PDCSAP_FLUX", "QUALITY")); ok = np.isfinite(T) & np.isfinite(F) & (Q == 0)
    T, F = T[ok], F[ok]; return T, F/np.median(F)-1
def clocks(T, F, n=14):
    """Arrival time of each clock at the middle of the data, its frequency, and the errors from the noise found near each rhythm."""
    c = T.mean(); t = T-c; k, f = (t*144).round().astype(int), F; u, i = np.unique(k, return_inverse=True); b = np.bincount(i, F)/np.bincount(i)
    fs = np.array(ritmos(u-u[0], b-b.mean(), n, True)); fs, A, r = refine(t, F-F.mean(), fs); B, co, r = fit(t, F-F.mean(), fs); o = []
    for x in CLOCKS:
        j = int(np.argmin(abs(fs-x))); a, d = co[1+2*j], co[2+2*j]; ph = np.arctan2(d, a)/(2*np.pi)
        q = np.arange(fs[j]-2.5, fs[j]+2.5, .02); s = np.mean([2*abs(np.mean(r*np.exp(-2j*np.pi*y*t))) for y in q])/np.sqrt(np.pi/2)  # one-axis error of an amplitude
        near = np.sort(abs(fs-fs[j]))[1]*np.ptp(T); o.append((fs[j], A[j], -ph/fs[j]*DAY, s/A[j]/(2*np.pi*fs[j])*DAY, 6**.5*2**.5/2**.5*s/A[j]/(np.pi*np.ptp(T)), near))
    return c, o, r, fs, co
if __name__ == "__main__":
    for p in sys.argv[1:]:
        T, F = curve(p); c, o, r, fs, co = clocks(T, F); print(f"middle {c:.3f}, days {np.ptp(T):.1f}, cadences {len(T)}, left {1e6*r.std():.0f} ppm")
        # check: the same signal on the same times, with what is left turned in time, twenty times; how much each clock moves
        t = T-c; clean = F-F.mean()-r; rng = np.random.default_rng(7); M = []
        for i in range(20):
            z = clean+np.roll(r, rng.integers(len(r)//20, len(r)))*rng.choice([-1, 1]); g, A, w = refine(t, z, fs); B, q, w = fit(t, z, g)
            M.append([((-np.arctan2(q[2+2*j], q[1+2*j])/(2*np.pi)-(-np.arctan2(co[2+2*j], co[1+2*j])/(2*np.pi))+.5) % 1-.5)/fs[j]*DAY for x in CLOCKS for j in [int(np.argmin(abs(fs-x)))]])
        M = np.std(M, 0)
        for x, s in zip(o, M): print(f"  {x[0]:.5f} turns a day, {1e6*x[1]:.0f} ppm: clock good to {x[3]:.2f} s (moving the rest: {s:.2f} s); frequency to {x[4]:.1e}; nearest rhythm {x[5]:.1f} widths away")
