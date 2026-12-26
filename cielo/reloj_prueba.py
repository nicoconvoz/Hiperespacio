"""The clock test of WZ Sculptoris with three dates. One number is left for each clock: how many seconds the middle date is away
from the straight line through the other two. A companion leaves the same seconds in both clocks.
Usage: python reloj_prueba.py <2018 .fits> <2020 .fits> <2026 .fits>        the test
       python reloj_prueba.py ensayo <2018 .fits> <2026 .fits>              rehearsal with made-up middle dates"""
import os, sys
os.environ["OPENBLAS_NUM_THREADS"] = "1"                                 # one thread a process: four do not fight for the machine
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from firmes import fit, refine
from reloj import DAY, clocks, curve
GOOD = [0, 1]                                                            # 10.424 and 15.207, chosen before looking at 2020
def left(C):
    """From the clocks of three dates: seconds left, and how far from a whole number of turns each count fell."""
    c = [x[0] for x in C]; out = []
    for j in GOOD:
        f = [x[1][j][0] for x in C]; a = [x[1][j][2]/DAY for x in C]; s = np.array([x[1][j][4] for x in C]); g = np.sum(np.array(f)/s**2)/np.sum(1/s**2)
        t = [c[i]+a[i] for i in range(3)]; n = (t[1]-t[0])*g; N = round(n); p = (t[1]-t[0])/N; m = (t[2]-t[1])/p; M = round(m)
        out.append(((t[1]-(t[0]*M+t[2]*N)/(N+M))*DAY, n-N, m-M))
    return out
def model(T, F):
    c, o, r, fs, co = clocks(T, F); return c, o, r, fs, co
def one(a):
    seed, A, B, shift = a; rng = np.random.default_rng(seed); C = []; (Ta, ra), (Tb, rb), fs, co, c0 = A[:2], B[:2], A[2], A[3], A[4]
    for T, r, d in ((Ta, ra, 0), (Ta+733.4, ra, shift), (Tb, rb, 0)):
        z = fit(T-c0-d/DAY, T*0, fs)[0].T@co; w = np.roll(r, rng.integers(len(r)//20, len(r)))*rng.choice([-1, 1]); C.append(clocks(T, z+w)[:2])
    return [x[0] for x in left(C)]
if __name__ == "__main__":
    if sys.argv[1] == "ensayo":
        (Ta, Fa), (Tb, Fb) = curve(sys.argv[2]), curve(sys.argv[3]); a = clocks(Ta, Fa); b = clocks(Tb, Fb); A, B = (Ta, a[2], a[3], a[4], a[0]), (Tb, b[2])
        for shift in map(int, sys.argv[4:] or (0, 8)):
            with ProcessPoolExecutor(3) as e: M = np.array(list(e.map(one, [(100*shift+i, A, B, shift) for i in range(40)])))
            print(f"middle date moved {shift} s: found {np.round(np.median(M, 0), 1)}, spread {np.round(1.4826*np.median(abs(M-np.median(M, 0)), 0), 1)}, difference between clocks {1.4826*np.median(abs(np.diff(M, axis=1)-np.median(np.diff(M, axis=1)))):.1f}, farther than 60 s: {np.sum(abs(M) > 60, 0)} of 40")
    else:
        C = [clocks(*curve(p)) for p in sys.argv[1:4]]
        for c in C: print(f"middle {c[0]:.3f}: " + ", ".join(f"{c[1][j][0]:.5f} ({1e6*c[1][j][1]:.0f} ppm, {c[1][j][3]:.1f} s)" for j in GOOD))
        for j, (d, n, m) in zip(GOOD, left([c[:2] for c in C])): print(f"clock {C[0][1][j][0]:.3f}: {d:+.1f} s left; the counts of turns fell {n:+.3f} and {m:+.3f} from a whole number")
