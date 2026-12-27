"""Which stars speak against a kick. Also draws kicks of a chosen age to plant. Usage: python protesta.py <folder> <found .npz ...>   or   python protesta.py <folder> hacer <from> <to> <file>"""
import sys
import numpy as np
from ancho import *
S = sys.argv[1]; R = Rio(S); np.set_printoptions(precision=2, suppress=True, linewidth=190)
if sys.argv[2] == "hacer":
    a, b = int(sys.argv[3])//3, int(sys.argv[4])//3; rng = np.random.default_rng(a); g = cuerpos(rng, 600); g["n"] = rng.integers(a, b, 600); Y = np.concatenate([R.lanzar([{k: v[i:i+50] for k, v in g.items()}]) for i in range(0, 600, 50)]); q = np.array([parte(y) for y in Y]); i = np.argmin(abs(q-.12)); np.savez(sys.argv[5], Y=Y[i:i+1], **{k+"0": v[i:i+1] for k, v in g.items()}); print("T", 3*g["n"][i], "place", g["s0"][i].round(1), "share", q[i].round(2), "mass", masa(g, i).round(1)); sys.exit()
E = estrellas(S); F = E[RAMA(E) & (E[:, 0] > -40) & (E[:, 0] < -22)]; r = np.clip([PARTE(E, e) for e in F], .05, .95); q = np.random.default_rng(3).permutation(len(F)) % 2 == 0
for f in sys.argv[2:]:
    z = np.load(f); y = z["Y"][:1]; g = ritmo(y, F, r)[0]; o = np.argsort(g); print("\n", f[-10:], "seen", g[q].sum().round(1), "covered", g[~q].sum().round(1), "| worst: phi1 height V pm1 pm2 eV, gain, covered"); print(np.c_[F[o][:9, :6], g[o][:9], ~q[o][:9]]); s = (y[0, :, 1] > .8) & (y[0, :, 1] < 2.6) & (y[0, :, 0] > -40) & (y[0, :, 0] < -22); print("the kick foretells for its branch (median V, pm1, pm2)", np.median(y[0, s, 2:], 0), "stars", s.sum(), "| real", np.nanmedian(F[:, 2:5], 0)); print("without the five that weigh most, covered:", np.sort(g[~q])[5:].sum().round(1))
