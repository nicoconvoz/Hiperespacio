"""Does the film of a star look the same when it is run backwards? Idea: Nicolas Astorga: from the inside out and from the outside in.
An eclipse, a spot or a sum of free rhythms look alike both ways; what rises fast and falls slowly, or the other way round, does not.
The arrow: the third power of the steps between two moments, which changes its sign when the film turns round. It is measured in eight pieces
of the film, and all of them must agree. Plus: rises faster than it falls. Minus: falls faster than it rises (what a tail of dust does).
Usage: python al_reves.py prueba|barrido <folder with luz.pkl>"""
import pickle, sys, time
import numpy as np
from murcielago import delay_of
SALTOS, PEDAZOS = (1, 2, 3, 6, 12, 24, 48), 8       # in bins of ten minutes: from ten minutes to eight hours
def flecha(k, f, cuarto=None):
    """(arrow, how many times its own error, step in bins, pieces that agree) of the step that speaks clearest."""
    n = int(k[-1])+1; x = np.full(n, np.nan); x[k] = f; mejor = (0., 0., 0, 0); c = np.linspace(0, n, PEDAZOS+1).astype(int); q = np.searchsorted(k, np.linspace(k[0], k[-1]+1, PEDAZOS+1)); c = np.r_[k[q[:-1]], k[-1]+1]
    cuarto = cuarto or delay_of(k, f)             # past a quarter of its rhythm the step sees the other side, and the arrow would turn
    for s in [s for s in SALTOS if s <= cuarto]:
        o = []; d = x[s:]-x[:-s]; ok = np.isfinite(d); e = d[ok].std()
        if not e > 0: continue
        for a, b in zip(c[:-1], c[1:]):
            y = d[a:max(a, b-s)]; y = y[np.isfinite(y)]
            if len(y) > 60: y = y-y.mean(); o.append((y**3).mean()/e**3)
        if len(o) < 6: continue
        o = np.array(o); m = o.mean(); z = m/(o.std(ddof=1)/len(o)**.5+1e-12); j = int((np.sign(o) == np.sign(m)).sum()) - len(o)
        if abs(z) > abs(mejor[1]) and j == 0: mejor = (m, z, s, len(o))
    return mejor
def diente(t, P, w):  # a saw: rises in a part w of its turn and falls in the rest
    p = (t/P) % 1; return np.where(p < w, p/w, (1-p)/(1-w))-.5
def polvo(t, P, cola):   # a shadow that comes at once and leaves slowly, once each turn; tail in days
    p = (t+.37*P) % P; return -np.where(p < .04, p/.04, np.exp(-(p-.04)/cola))
def prueba(luz):
    rng = np.random.default_rng(5); q = [a for a in luz if a[6]/a[5].std() > .55 and len(a[4]) > 2000]; print("estrellas quietas de verdad:", len(q)); r = np.array([flecha(a[4].astype(int), a[5].astype(float), a[7])[1] for a in q[:600]])
    print("quietas tal cual: pasan |z|>5, 8, 10, 12, 15:", [int((abs(r) > z).sum()) for z in (5, 8, 10, 12, 15)], "de", len(r))
    for nom, g in (("un ritmo", lambda t, P: np.sin(2*np.pi*t/P)), ("dos ritmos libres", lambda t, P: np.sin(2*np.pi*t/P)+.7*np.sin(2*np.pi*t/P*1.618+1)), ("eclipse parejo", lambda t, P: -np.exp(-((((t/P) % 1)-.5)*P/.08)**2/2)),
                   ("sierra que sube rapido", lambda t, P: diente(t, P, .25)), ("sierra que baja rapido", lambda t, P: diente(t, P, .75)), ("sombra con cola", lambda t, P: polvo(t, P, .12))):
        for a in (1., 3.):                           # height against the scatter of the quiet star
            z = []
            for i in rng.choice(len(q), 60, replace=False):
                k, f = q[i][4].astype(int), q[i][5].astype(float); s = g(k/144., np.exp(rng.uniform(np.log(.4), np.log(3)))); z.append(flecha(k, f+a*f.std()*s/s.std())[1])
            z = np.array(z); print(f"{nom}, {a:.0f} veces el ruido: flecha + (z>10) {int((z > 10).sum())}/60, flecha - (z<-10) {int((z < -10).sum())}/60, mediana {np.median(z):.1f}", flush=True)
def barrido(luz, S):
    t = time.time(); o = [(a[0], a[1], a[2], a[3], a[6]/a[5].std(), a[5].std())+flecha(a[4].astype(int), a[5].astype(float), a[7]) for a in luz]; pickle.dump(o, open(S+"/flecha.pkl", "wb")); z = np.array([x[7] for x in o]); print(len(o), "curvas,", round(time.time()-t), "s; |z|>5, 8, 10, 15:", [(int((z > c).sum()), int((z < -c).sum())) for c in (5, 8, 10, 15)])
    for sg in (1, -1):
        print("TIC, magnitud, radio, temperatura, ruido, amplitud, flecha, z, salto (min)  signo", "+" if sg > 0 else "-")
        for x in sorted(o, key=lambda x: -sg*x[7])[:22]: print(int(x[0]), round(x[1], 2), round(x[2], 2), int(x[3]), round(x[4], 3), f"{1e6*x[5]:.0f} ppm", round(float(x[6]), 3), round(float(x[7]), 1), 10*x[8])
if __name__ == "__main__":
    luz = pickle.load(open(sys.argv[2]+"/luz.pkl", "rb")); prueba(luz) if sys.argv[1] == "prueba" else barrido(luz, sys.argv[2])
