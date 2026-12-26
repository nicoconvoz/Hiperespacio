"""How much would the companion proposed by Gaia DR4 move the clocks of WZ Sculptoris, and could three dates show it?
Three dates (2018, 2020, 2026) fix the rhythm and its phase and leave ONE number a clock: how far the middle date is from the
straight line. Orbit errors are drawn independently (the correlations of the solution are not used: this is an approximation)."""
import numpy as np
rng = np.random.default_rng(7); N = 200000; g = lambda x, s: rng.normal(x, s, N)
T = np.array([1396.129, 2129.5, 4246.887]); w = (T[2]-T[1])/(T[2]-T[0]); L = np.array([-w, 1, w-1])    # middle date of sector 30: approximate
P, e, i, o = g(1871.34, 321.5), np.clip(g(.3267, .2535), 0, .9), np.radians(g(115.31, 12.98)), np.radians(g(23.17, 26.27))
tp, a = 936.875+g(-835.28, 132.8), np.clip(g(.21970, .02961), .01, None)/10.7394                       # epoch J2017.5; orbit of the light, in au
ok = P > 600; P, e, i, o, tp, a = (x[ok] for x in (P, e, i, o, tp, a)); D = np.zeros(len(P))
for t, l in zip(T, L):
    M = 2*np.pi*(t-tp)/P; E = M+e*np.sin(M)
    for _ in range(60): E -= (E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu = 2*np.arctan2(np.sqrt(1+e)*np.sin(E/2), np.sqrt(1-e)*np.cos(E/2)); D += l*a*499.005*(1-e*np.cos(E))*np.sin(i)*np.sin(nu+o)
print(f"half swing of the clocks: {np.median(a*499.005*np.sin(i)):.1f} s"); q = np.percentile(D, [5, 16, 50, 84, 95])
print("the number left, seconds: 5 % {:.1f}, 16 % {:.1f}, middle {:.1f}, 84 % {:.1f}, 95 % {:.1f}; sign not fixed by astrometry".format(*q))
err = {}
for n, s in (("10.424", (1.64, 2.5, 2.91)), ("15.207", (3.68, 3.7, 3.09)), ("12.330", (7.38, 8., 7.96)), ("9.687", (12.5, 20., 31.7))):
    err[n] = np.sqrt(np.sum((L*np.array(s))**2)); print(f"clock {n}: error of that number {err[n]:.1f} s")
s = 1/np.sqrt(sum(1/err[n]**2 for n in ("10.424", "15.207"))); print(f"two best clocks together: {s:.1f} s")
for k in (2, 3): print(f"chance that the orbit shows at {k} errors or more: {100*np.mean(abs(D+rng.normal(0, s, len(D))) > k*s):.0f} %")
d = T[1]-T[0]
for n, f, x in (("10.424", 10.424, 4.4e-5), ("15.207", 15.207, 1.6e-4), ("12.330", 12.33, 2.5e-4), ("9.687", 9.687, 3.8e-4)): print(f"clock {n}: turns between 2018 and 2020 known to {x*d/2**.5:.2f} of a turn")
for r in (1e-8, 1e-7): print(f"a rhythm that changes by itself {r:.0e} a year leaves {abs(.5*r/365.25*(T[1]-T[0])*(T[1]-T[2]))*86400:.1f} s")
