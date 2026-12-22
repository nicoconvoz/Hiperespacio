"""Are the four rhythms of WZ Sculptoris there, in each half of the data, and is none a sum of the others?
Usage: python firmes.py <folder with luz.pkl>"""
import itertools, pickle, sys
import numpy as np
TIC = 70489756
def fit(t, f, fs):
    B = np.array([np.ones_like(t)]+[g(2*np.pi*x*t) for x in fs for g in (np.sin, np.cos)]); c = np.linalg.lstsq(B.T, f, rcond=None)[0]
    return B, c, f-c@B
def refine(t, f, fs):
    fs = np.array(fs, float)
    for _ in range(6):
        B, c, r = fit(t, f, fs); a, b = c[1::2], c[2::2]
        D = np.array([2*np.pi*(t-t.mean())*(a[j]*np.cos(2*np.pi*x*t)-b[j]*np.sin(2*np.pi*x*t)) for j, x in enumerate(fs)])
        J = np.concatenate([B, D]).T; s = np.linalg.lstsq(J, f, rcond=None)[0][-len(fs):]; fs = fs+np.clip(s, -.01, .01)
    B, c, r = fit(t, f, fs); return fs, np.hypot(c[1::2], c[2::2]), r
if __name__ == "__main__":
    a = [a for a in pickle.load(open(sys.argv[1]+"/luz.pkl", "rb")) if a[0] == TIC][0]; t = a[4]/144.; f = a[5].astype(float); T = np.ptp(t)
    def level(r, t, x):                                          # mean amplitude of what is left, within 2.5 turns a day of x
        q = np.arange(max(.2, x-2.5), x+2.5, .02); return np.mean([2*abs(np.mean(r*np.exp(-2j*np.pi*y*t))) for y in q])
    f0 = [10.423, 15.208, 9.684, 12.331]; F, A, r = refine(t, f, f0+[9.729, 11.292, 2.707])
    print(f"days {T:.1f}, width of a line {1/T:.3f}"); print("whole  ", np.round(F, 4), np.round(A*1e6), "times the noise", np.round([A[i]/level(r, t, F[i]) for i in range(7)], 1))
    for n, g in (("first half", t < t[0]+T/2), ("second half", t >= t[0]+T/2)):
        x, y, r = refine(t[g], f[g], f0); print(n, np.round(x, 3), np.round(y*1e6), "times the noise", np.round([y[i]/level(r, t[g], x[i]) for i in range(4)], 1))
    best = {}
    for n in itertools.product(range(-4, 5), repeat=4):
        o = sum(map(abs, n))
        if 0 < o <= 6 and next(q for q in n if q) > 0: best.setdefault(o, []).append((abs(np.dot(n, F[:4])), n))
    for o in sorted(best): d, n = min(best[o]); print(f"closest relation with {o} terms: {n} misses by {d:.3f} ({d*T:.1f} widths); {len(best[o])} tried")
