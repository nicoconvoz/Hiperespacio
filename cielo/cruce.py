"""Everything together: the real river against the best rivers of one and two kicks, seen by the mirror, the bat and the echo. Usage: python cruce.py <folder> <file .npz> ..."""
import sys
import numpy as np
from ancho import *
S = sys.argv[1]; E = estrellas(S); R = Rio(S); f = 1-E[:, 8]; np.set_printoptions(precision=2, suppress=True, linewidth=190); B = np.arange(-54, -11, 6.); T5 = np.arange(-55, -9.9, 5)
def reparto(x, y, w=1): w = np.broadcast_to(w, x.shape).astype(float); o = [[(w*(x >= a)*(x < a+6)*(y > p)*(y < q)).sum() for a in B] for p, q in ((.8, 2), (-2, -.8), (-.5, .5))]; return np.array(o)
def cuenta(n, Y, w=1):
    r = reparto(Y[:, 0], Y[:, 1], w); t = r.sum(0); print(f"{n}\n   branch share by place", np.round(r[0]/t, 2), "| mirror side", np.round(r[1]/t, 2)); return r
print("places from", B); fondo_ = [(E[:, 8]*(E[:, 0] >= a)*(E[:, 0] < a+6)).sum()*1.2/6 for a in B]; r = reparto(E[:, 0], E[:, 1]); t = r.sum(0)-2.2*np.array(fondo_); print("GD-1 (background taken away)\n   branch share by place", np.round((r[0]-fondo_)/t, 2), "| mirror side", np.round((r[1]-fondo_)/t, 2)); cuenta("river without a kick", R.quieto[0])
I = np.stack([E[:, 0], E[:, 1], *np.zeros((3, len(E)))], 1)[None].astype(np.float32); print("ceiling of the note", round(float(nota(mapa(I), E)[0][0]-nota(mapa(R.quieto), E)[0][0]), 1))
for a in sys.argv[2:]:
    z = np.load(a); Y = z["Y"][0]; cuenta(a[-9:-4], Y); d = np.histogram(Y[:, 0], T5)[0]/np.histogram(R.quieto[0][:, 0], T5)[0]; print("   what the kick does to the crowd every 5 degrees", d.round(2))
n = np.array([(f*(abs(E[:, 1]) < .6)*(E[:, 0] >= a)*(E[:, 0] < a+5)).sum() for a in T5[:-1]]); print("GD-1 crowd against its mean", (n/n.mean()).round(2))
