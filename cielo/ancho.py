"""The river with its real width, walked by the rule of the ant: the river of today goes back, is struck once or twice, and comes home.
Without a kick every star returns to its place exactly, because the same steps are turned round. Steps of 3 Myr.
Usage: python ancho.py vuelve <folder> | nada <folder> <seed> <kicks> | gd1 <folder> <seed> <kicks: 1 or 2> | planta <folder> <seed> <kicks> <file .npz of a found kick>"""
import os, sys, time
import numpy as np
import juez, union
from juez import *
from union import ritmo
from golpe import sortear
juez.ANCHO = union.ANCHO = ANCHO = (1., .16); DT, NP = 3*MYR, 700
EDAD = int(os.environ.get('EDAD', 300))                      # how many steps back the oldest kick can be: 300 is 900 Myr
class Rio:
    """Stars of today spread along the river with its own width, and where each one was at every step back."""
    def __init__(s, S, semilla=1, n=NP):
        s.m = Marco(tabla(S+"/Table7.fits")); s.p = np.load(S+"/orbita.npy"); r = np.random.default_rng(semilla); X, V, c, i0 = rio_de_hoy(s.p, s.m, 3*EDAD+1); s.X, s.V, s.c, s.i0 = X, V, c, i0
        o = np.arange(i0, len(X)); o = o[np.argsort(c[0][o])]; s.f = c[0][o]; s.o = o; F = np.linspace(-58, -7, n); at = lambda i: np.interp(F, s.f, c[i][o]); K = 4.74047
        d = at(2); w = np.array([.15, .05, .03, .03, 2.])[:, None]*r.standard_normal((5, n)); q = [s.m.de_cielo(F[k], at(1)[k]+w[0, k], d[k]+w[1, k], at(3)[k]+w[2, k]*K*d[k], at(4)[k]+w[3, k]*K*d[k], at(5)[k]+w[4, k]) for k in range(n)]
        x, v = np.array([a for a, _ in q]), np.array([b for _, b in q]); s.hoy = (x, v); s.H = [(x, v)]; a = fuerza(x, s.p[5], s.p[6])
        for _ in range(EDAD): v = v-a*DT/2; x = x-v*DT; a = fuerza(x, s.p[5], s.p[6]); v = v-a*DT/2; s.H.append((x, v))
        s.quieto = s.ver(s.hoy[0][None], s.hoy[1][None])
    def ver(s, x, v):
        q = s.m.a_cielo(x, v); y = lambda i: np.interp(q[0], s.f, s.c[i][s.o]); K = 4.74047; return np.stack([q[0], q[1]-y(1), q[5]-y(5), q[3]/q[2]/K-y(3)/y(2)/K, q[4]/q[2]/K-y(4)/y(2)/K], -1).astype(np.float32)
    def patada(s, g, i, x, v):
        """The kick of the bodies i on their rivers x, v: the same law as golpe.py."""
        T = 3*g["n"][i]; q = s.i0+np.argmin(abs(s.c[0][s.i0:][None]-g["s0"][i][:, None]), 1)-4*T; x0, v0 = s.X[q], s.V[q]; e = v0/np.linalg.norm(v0, axis=1)[:, None]; u = np.cross(e, [0, 0, 1.]); u /= np.linalg.norm(u, axis=1)[:, None]; z = np.cross(e, u); w = g["w"][i]; an = g["an"][i][:, None]
        r = np.cos(an)*u+np.sin(an)*z; r = r-(r*w).sum(1)[:, None]*w; r /= np.linalg.norm(r, axis=1)[:, None]; b, a, dv = g["b"][i], g["a"][i], g["dv"][i]; d = x0[:, None]+(b[:, None]*r)[:, None]-x; d = d-(d*w[:, None]).sum(2)[..., None]*w[:, None]; return v+(dv*(b*b+a*a)/b)[:, None, None]*d/((d**2).sum(2)+a[:, None]**2)[..., None]
    def lanzar(s, G):
        """G: list of one or two sets of bodies; every river starts at its oldest kick."""
        n = len(G[0]["n"]); N = np.max([g["n"] for g in G], 0); o = np.argsort(-N); G = [{k: v[o] for k, v in g.items()} for g in G]; N = N[o]; x = np.empty((n,)+s.hoy[0].shape); v = np.empty_like(x); a = np.empty_like(x)
        for k in range(N[0], 0, -1):
            i = np.nonzero(N == k)[0]
            if len(i): x[i], v[i] = s.H[k]; a[i] = fuerza(s.H[k][0], s.p[5], s.p[6])
            for g in G:
                i = np.nonzero(g["n"] == k)[0]
                if len(i): v[i] = s.patada(g, i, x[i], v[i])
            j = slice(0, np.searchsorted(-N, -k, side="right")); w = v[j]+a[j]*DT/2; x[j] += w*DT; a[j] = fuerza(x[j], s.p[5], s.p[6]); v[j] = w+a[j]*DT/2
        y = np.empty((n, x.shape[1], 5), np.float32); y[o] = s.ver(x, v); return y
def cuerpos(rng, n): g = sortear(rng, n); return dict(n=rng.integers(20, EDAD+1, n), s0=rng.uniform(-50, -15, n), b=np.exp(rng.uniform(np.log(.01), np.log(.5), n)), an=g["an"], a=g["a"], dv=g["dv"], w=g["w"])
def mover(g, j, paso, rng):
    n = len(j); z = lambda s: paso*s*rng.standard_normal(n); w = g["w"][j]+z(.4)[:, None]*rng.standard_normal((n, 3)); return dict(n=np.clip(g["n"][j]*np.exp(z(.25)), 20, EDAD).round().astype(int), s0=np.clip(g["s0"][j]+z(5), -57, -10), b=np.clip(g["b"][j]*np.exp(z(.5)), .005, 1), an=g["an"][j]+z(.6), a=np.clip(g["a"][j]*np.exp(z(.6)), .003, .5), dv=np.clip(g["dv"][j]*np.exp(z(.4)), .1, 30), w=w/np.linalg.norm(w, axis=1)[:, None])
def buscar(R, E, rng, golpes, primera=900, n=300, vueltas=9):
    F = E[RAMA(E) & (E[:, 0] > -40) & (E[:, 0] < -22)]; r = np.clip([PARTE(E, e) for e in F], .05, .95); q = np.random.default_rng(3).permutation(len(F)) % 2 == 0; base = nota(mapa(R.quieto), E)[0][0]
    def medir(G): y = np.concatenate([R.lanzar([{k: v[c:c+50] for k, v in g.items()} for g in G]) for c in range(0, len(G[0]["n"]), 50)]); return y, nota(mapa(y), E)[0]-base, ritmo(y, F[q], r[q]).sum(1)
    G = [cuerpos(rng, primera) for _ in range(golpes)]; Y, A, V = medir(G); paso = 1.
    for _ in range(vueltas):
        i = np.argsort(-(A+V))[:400]; G = [{k: v[i] for k, v in g.items()} for g in G]; Y, A, V = Y[i], A[i], V[i]; j = rng.choice(30, n); N = [mover(g, j, paso, rng) for g in G]
        if golpes == 2:                                   # a third of the tries take the second kick from another good river
            h = rng.random(n) < .33; l = mover(G[1], rng.choice(60, n), paso, rng); N[1] = {k: np.where(h.reshape((-1,)+(1,)*(v.ndim-1)), l[k], v) for k, v in N[1].items()}
        y, a, v = medir(N); G = [{k: np.concatenate([g[k], m[k]]) for k in g} for g, m in zip(G, N)]; Y, A, V = np.concatenate([Y, y]), np.concatenate([A, a]), np.concatenate([V, v]); paso *= .8
    i = np.argsort(-(A+V))[:100]; G = [{k: v[i] for k, v in g.items()} for g in G]; return G, Y[i], A[i], V[i], ritmo(Y[i[:1]], F[~q], r[~q]).sum(1)
def parte(y): x = abs(y[:, 0]+32) < 6; return (x & (y[:, 1] > .8) & (y[:, 1] < 2)).sum()/max(1, x.sum()) if x.sum() > 80 else 0.  # a river wiped out has no branch
def masa(g, i): return g["dv"][i]*(g["b"][i]**2+g["a"][i]**2)/g["b"][i]*200/2/4.30091e-6/1e6
if __name__ == "__main__":
    S = sys.argv[2]; t = time.time(); SEM = int(os.environ.get('SEM', 1)); R = Rio(S, SEM)      # another draw of the stars: a planted river must not be sought with its own stars
    if sys.argv[1] == "vuelve":
        g = cuerpos(np.random.default_rng(1), 50); c = {**g, "dv": np.zeros(50)}; y = R.lanzar([c]); print("without a kick: farthest star from its place", np.abs(y-R.quieto).max((0, 1)), "| 50 rivers in", round(time.time()-t), "s"); t = time.time(); R.lanzar([g, cuerpos(np.random.default_rng(2), 50)]); print("two kicks, 50 rivers", round(time.time()-t, 1), "s"); sys.exit()
    s, k = int(sys.argv[3]), int(sys.argv[4]); rng = np.random.default_rng(s); E = estrellas(S); que = "GD-1"
    if sys.argv[1] == "nada": E = inventar(np.random.default_rng(s+100), R.quieto[0], E, 0); que = "NO KICK"
    if sys.argv[1] == "planta": z = np.load(sys.argv[5]); E = inventar(np.random.default_rng(s+100), z["Y"][0], E, 0); que = f"PLANTED {sys.argv[5][-8:-4]} T {3*z['n0'][0]} place {z['s00'][0]:.1f} share {parte(z['Y'][0]):.2f}"
    G, Y, A, V, C = buscar(R, E, rng, k); print(f"{que} | draw {SEM} | kicks searched {k}, seed {s}: places +{A[0]:.1f}, half seen {V[0]:+.1f}, COVERED {C[0]:+.1f}, share in the branch {parte(Y[0]):.2f} | "+" & ".join(f"T {3*g['n'][0]} place {g['s0'][0]:.1f} pass {1000*g['b'][0]:.0f} pc size {1000*g['a'][0]:.0f} pc kick {g['dv'][0]:.1f} mass {masa(g, 0):.1f}" for g in G), round(time.time()-t), "s", flush=True)
    if que == "GD-1": np.savez(f"{S}/a{k}_{s}{'' if EDAD == 300 else '_'+str(EDAD)}{'' if SEM == 1 else '_r'+str(SEM)}.npz", Y=Y, A=A, V=V, **{f"{n}{i}": v for i, g in enumerate(G) for n, v in g.items()})
