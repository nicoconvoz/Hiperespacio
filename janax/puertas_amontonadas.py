"""The 12 folds of the Venn word at each size of the space: how wide a band of x holds them all, against 12 places by
lot, and what that costs in passing to the other side (one sheet, no vortices: they do not change the passage)."""
import numpy as np
def palabra(L): return [(s % L, s//L % L, s//L//L) for s in sorted(range(L**3), key=lambda k: ((k*2654435761) % 2**32, k))[:12]]
def franja(v, L): v = sorted(set(v)); return L+1-max((b-a) for a, b in zip(v, v[1:]+[v[0]+L]))        # the shortest arc with all of them
def paso(D, L, T):
    k = 2-2*np.cos(2*np.pi*np.arange(L)/L); g = np.fft.ifftn(1/(k[:, None, None]+k[None, :, None]+k[None, None, :]+1/T)).real
    G = np.array([[g[(a[2]-b[2]) % L, (a[1]-b[1]) % L, (a[0]-b[0]) % L] for b in D] for a in D]); return .5*T*np.linalg.inv(np.eye(len(D))/2+G).sum()/L**3
az = np.random.default_rng(12); print(" L  franja en x, y, z   sorteos con franja x igual o menor   pasa (T=1000): palabra / sorteo medio [peor, mejor]")
for L in (11, 13, 15, 17, 19, 21, 23, 25, 31):
    D = palabra(L); f = [franja([d[i] for d in D], L) for i in range(3)]; Z = [[tuple(int(i) for i in q) for q in az.integers(0, L, (12, 3))] for _ in range(4000)]
    m = np.mean([franja([d[0] for d in z], L) <= f[0] for z in Z]); p = [paso(z, L, 1000) for z in Z[:200] if len(set(z)) == 12]
    print(f"{L:2d}  {f}  {100*m:.2f} %   {100*paso(D, L, 1000):.2f} / {100*np.mean(p):.2f} [{100*min(p):.2f}, {100*max(p):.2f}]")
