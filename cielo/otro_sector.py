"""The forecast for WZ Sculptoris in another sector, written before looking (commit 4ea1b31): its four rhythms must be there,
each within one line width of its place. The rhythms are found here from nothing, by strength, and compared afterwards.
Usage: python otro_sector.py <light curve .fits>"""
import sys
import numpy as np
import murcielago as m
from ritmos import ritmos
from firmes import refine
FORECAST = [10.424, 15.207, 9.687, 12.330]
if __name__ == "__main__":
    k, f, e = m.read(sys.argv[1]); t = k/144.; T = np.ptp(t); f = f-f.mean(); w = 1/T
    fs = ritmos(k, f, 12, True); F, A, r = refine(t, f, fs); o = np.argsort(-A); q = np.arange(.3, 70, .02)
    P = np.array([2*abs(np.mean(r*np.exp(-2j*np.pi*y*t))) for y in q]); near = lambda x: P[abs(q-x) < 2.5].mean()
    print(f"days {T:.1f}, moments {len(k)}, line width {w:.3f}, noise {100*e/f.std():.0f} %, left {100*r.std()/f.std():.0f} %")
    for i in o: print(f"  found {F[i]:.4f} turns a day, {1e6*A[i]:.0f} ppm, {A[i]/near(F[i]):.0f} times what is left")
    top = [F[i] for i in o]; hits = 0
    for x in FORECAST:
        j = int(np.argmin([abs(y-x) for y in top])); d = abs(top[j]-x)/w; hits += d < 1; print(f"forecast {x}: nearest {top[j]:.4f}, place {j+1} by strength, off by {d:.2f} widths", "YES" if d < 1 else "NO")
    # by luck: rhythms found, thrown at random between 3 and 25 turns a day
    n = sum(3 < y < 25 for y in top); p = 1-(1-2*w/22)**n; print(f"hits {hits} of 4; by luck each has {100*p:.0f} %, all four {p**4:.1e}")
