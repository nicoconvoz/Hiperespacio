"""The kick run backwards. Idea: Nicolas Astorga: start from the river of today, turn time round and see when the branch is back on the river.
At that moment its stars are in their place with a velocity left over: that velocity is the kick. The branch of today (height, and the velocities that
were measured) is taken back to every age; one kick, changing smoothly along the branch, must explain all its stars at once.
Usage: python al_reves_rio.py prueba <folder> <seed> <how many> | rio <folder>"""
import sys, time
import numpy as np
import ancho
from ancho import *
EDADES = np.arange(30, 1201, 15); PH = np.arange(-42., -21.9, 2.); PROPIO = np.array([.3, 3., .06, .06])
def respuestas(R):
    """What a kick of 1 km/s, in each of three directions and at each age, leaves today at each place: height, V, pm1, pm2 (and distance)."""
    m, p = R.m, R.p; X, V, c, i0 = rio_de_hoy(p, m, int(EDADES[-1])+1); q = np.array([i0+np.argmin(abs(c[0][i0:]-a)) for a in PH]); h = 1.; x, v, n = [], [], []
    for T in EDADES:
        for k in q-4*T:
            e = V[k]/np.linalg.norm(V[k]); u = np.cross(e, [0, 0, 1.]); u /= np.linalg.norm(u); z = np.cross(e, u)
            for d in (e, u, z):
                for s in (1, -1): x.append(X[k]); v.append(V[k]+s*h*d); n.append(T//3)
    x, v, n = np.array(x), np.array(v), np.array(n); a = fuerza(x, p[5], p[6])
    for k in range(n.max(), 0, -1): j = slice(np.searchsorted(n, k), None); w = v[j]+a[j]*DT/2; x[j] += w*DT; a[j] = fuerza(x[j], p[5], p[6]); v[j] = w+a[j]*DT/2
    s = m.a_cielo(x, v); o = np.arange(i0, len(X)); o = o[np.argsort(c[0][o])]; y = lambda i: np.interp(s[0], c[0][o], c[i][o]); K = 4.74047; r = np.stack([s[1]-y(1), s[5]-y(5), s[3]/s[2]/K-y(3)/y(2)/K, s[4]/s[2]/K-y(4)/y(2)/K, s[2]-y(2)], -1)
    r = r.reshape(len(EDADES), len(PH), 3, 2, 5); return (r[:, :, :, 0]-r[:, :, :, 1])/(2*h)
def rama(E): return E[(E[:, 1] > .75) & (E[:, 1] < 2.1) & (E[:, 0] > -40) & (E[:, 0] < -24)]
def rebobinar(J, E, tope=15.):
    """For every age: how badly the best single kick fails (chi2, with a cap for strangers), and that kick (km/s along the river, across, up)."""
    F = rama(E); d = F[:, 1:5]; s = np.stack([np.full(len(F), PROPIO[0])]+[np.hypot(PROPIO[i+1], F[:, 5+i]) for i in range(3)], 1); ok = np.isfinite(d) & np.isfinite(s); t = (F[:, 0]+32)/5; chi, kick = [], []
    for k in range(len(EDADES)):
        A = np.stack([[np.interp(F[:, 0], PH, J[k, :, a, b]) for a in range(3)] for b in range(4)]).transpose(2, 0, 1); A = np.concatenate([A, A*t[:, None, None]], 2)     # star, observable, kick and its slope
        a = A[ok]/s[ok][:, None]; b = d[ok]/s[ok]; w = np.ones(len(b)); P = np.diag(np.r_[np.full(3, 1/tope), np.full(3, 1/5.)]); 
        for _ in range(12): c = np.linalg.lstsq(np.concatenate([a*w[:, None], P]), np.concatenate([b*w, np.zeros(6)]), rcond=None)[0]; r = b-a@c; w = 1/np.sqrt(1+(r/3)**2)
        chi.append((9*np.log1p((r/3)**2)).sum()+((P@c)**2).sum()); kick.append(c)
    return np.array(chi), np.array(kick), len(F), ok.sum()
def valles(chi, n=4):
    i = np.nonzero((chi <= np.r_[np.inf, chi[:-1]]) & (chi <= np.r_[chi[1:], np.inf]))[0]; i = i[np.argsort(chi[i])][:n]; return [(int(EDADES[k]), round(float(chi[k]-chi.min()), 1)) for k in i]
if __name__ == "__main__":
    S = sys.argv[2]; t = time.time(); np.set_printoptions(precision=2, suppress=True, linewidth=190); E = estrellas(S); R = Rio(S, 1); J = respuestas(R)
    if sys.argv[1] == "prueba":
        rng = np.random.default_rng(int(sys.argv[3])); R2 = Rio(S, 100+int(sys.argv[3])); n = 1200; g = cuerpos(rng, n); g["s0"] = rng.uniform(-45, -22, n); Y = np.concatenate([R2.lanzar([{k: v[i:i+50] for k, v in g.items()}]) for i in range(0, n, 50)]); q = np.array([parte(y) if np.abs(y[200:500, 1]).max() < 6 else 0 for y in Y]); I = np.nonzero((q > .1) & (q < .4))[0]; print("planted kicks that make a branch:", len(I), round(time.time()-t), "s")
        o = []
        for i in I[:int(sys.argv[4])]:
            F = inventar(rng, Y[i], E, 0); c, k, m, _ = rebobinar(J, F)
            if m < 20: continue
            T = 3*g["n"][i]; v = valles(c); o.append((T, v[0][0], min(abs(a-T) for a, b in v if b < 9), c[np.argmin(abs(EDADES-T))]-c.min(), len([1 for a, b in v if b < 9]))); print(f"put {T}: stars {m}, valleys (age, worse by) {v}, true age worse by {o[-1][3]:.1f}")
        o = np.array(o); print("planted", len(o), "| deepest valley within 45 Myr:", (abs(o[:, 0]-o[:, 1]) <= 45).sum(), "| some good valley within 45 Myr:", (o[:, 2] <= 45).sum(), "| by chance of ages:", round(np.mean([(np.abs(EDADES-T) <= 45).mean() for T in o[:, 0]]), 2))
    else:
        c, k, m, n = rebobinar(J, E); i = c.argmin(); print("GD-1 branch", m, "stars,", n, "measurements | valleys (age, worse by)", valles(c, 8)); print("age, worse by, kick (along, across, up):"); [print(int(EDADES[a]), round(c[a]-c.min(), 1), k[a][:3], "changes per 5 degrees", k[a][3:]) for a in range(0, len(EDADES), 3)]
