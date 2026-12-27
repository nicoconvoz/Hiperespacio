"""A river born from its cluster: the cluster walks the orbit of GD-1 and loses stars by its two doors, a few at every step, and nothing strikes it.
Proposal: Yui. How much of the wound can the river make alone? Usage: python nacer.py <folder>"""
import sys, time
import numpy as np
from rebobinar import *
def rio_nacido(masa, lugar, edad=4000, n=6000, semilla=1, foto=(), pulsos=False):
    """masa of the cluster (suns), its place today (degrees), age of the river (Myr). Doors and spreads as in the usual recipe of Fardal and others (2015)."""
    g = np.random.default_rng(semilla); k0 = i0+np.argmin(abs(c[0][i0:]-lugar)); x, v = X[k0][None].copy(), V[k0][None].copy(); a = fuerza(x, p[5], p[6]); H = [(x[0], v[0])]; N = edad//3
    for _ in range(N): v = v-a*DT/2; x = x-v*DT; a = fuerza(x, p[5], p[6]); v = v-a*DT/2; H.append((x[0], v[0]))
    r_ = np.sqrt((np.array([h[0] for h in H[1:]])**2).sum(1)); peso = np.exp(-(r_-r_.min())/.5) if pulsos else np.ones(N); sale = np.sort(g.choice(np.arange(1, N+1), n, p=peso/peso.sum()))[::-1]; Xs, Vs = [], []     # pulsos: stars leave only near the centre of the galaxy
    for s in sale:
        q, w = H[s]; R = np.linalg.norm(q); er = q/R; L = np.cross(q, w); en_ = L/np.linalg.norm(L); et = np.cross(en_, er); O = np.linalg.norm(L)/R**2; h = .05; f = lambda r: -fuerza(er*r, p[5], p[6])@er; rt = (4.30091e-6*masa/(O*O-(f(R+h)-f(R-h))/(2*h)))**(1/3) if O*O-(f(R+h)-f(R-h))/(2*h) > 0 else .05
        s_ = g.choice([-1, 1]); kr = max(.3, g.normal(2, .5)); Xs.append(q+er*s_*kr*rt+en_*g.normal(0, .5)*rt); Vs.append(w+et*(s_*kr*rt*O*(g.normal(.3, .5)))+en_*g.normal(0, .5)*rt*O)
    Xs, Vs = np.array(Xs), np.array(Vs); a = fuerza(Xs, p[5], p[6]); fotos = {}
    for s in range(N, 0, -1):
        if s in foto: fotos[s] = (Xs.copy(), Vs.copy(), sale > s)
        j = slice(0, np.searchsorted(-sale, -s, side="right")); w = Vs[j]+a[j]*DT/2; Xs[j] += w*DT; a[j] = fuerza(Xs[j], p[5], p[6]); Vs[j] = w+a[j]*DT/2
    return Xs, Vs, sale, fotos
def cielo_de(x, v): s = m.a_cielo(x, v); y = lambda i: np.interp(s[0], c[0][o], c[i][o]); return np.stack([s[0], s[1]-y(1), s[5]-y(5), s[3]/s[2]/K-y(3)/y(2)/K, s[4]/s[2]/K-y(4)/y(2)/K], 1)
def centrar(Y, g=np.arange(-75, 11, 5.)):
    """Heights and velocities against the middle of the river itself, as was done with the real one."""
    Y = Y[(Y[:, 0] > -78) & (Y[:, 0] < 12) & (abs(Y[:, 1]) < 8)].copy(); q = np.array([[np.median(Y[(abs(Y[:, 0]-a) < 3), i]) if (abs(Y[:, 0]-a) < 3).sum() > 8 else np.nan for a in g] for i in range(1, 5)]); ok = np.isfinite(q[0])
    for i in range(1, 5): Y[:, i] -= np.interp(Y[:, 0], g[ok], q[i-1][ok])
    return Y
def heridas(Y, W=8):
    """In every stretch of 8 degrees: share of the stars 0.8 to 2 degrees out on one side, and on the other."""
    o_ = []
    for a in np.arange(-58, -12, 2.): s = (Y[:, 0] >= a) & (Y[:, 0] < a+W); n = s.sum(); o_.append((a, n, ((Y[s, 1] > .8) & (Y[s, 1] < 2)).sum()/max(n, 1), ((Y[s, 1] < -.8) & (Y[s, 1] > -2)).sum()/max(n, 1)))
    return np.array(o_)
def ritmo_(x):
    g = np.arange(-60, .1, .5); q = (g[1:]+g[:-1])/2; k = np.exp(-.5*((q[:, None]-q)/12)**2); fr = np.arange(1/40, .3, .0025); n = np.histogram(x, g)[0].astype(float); r = n/np.maximum((k@n)/k.sum(1), 1e-9)-1; A = 2*abs(np.exp(-2j*np.pi*fr[:, None]*q)@(r-r.mean()))/len(r); i = A.argmax(); return 1/fr[i], A[i]
if __name__ == "__main__":
    T0 = time.time(); np.set_printoptions(precision=3, suppress=True, linewidth=190); r = lambda h: (h[np.argmax(np.maximum(h[:, 2], h[:, 3]))])
    s = (E[:, 0] >= -38) & (E[:, 0] < -30); f = E[s, 8].sum(); print("GD-1, -38 to -30: share on the branch side", round((((E[s, 1] > .8) & (E[s, 1] < 2)).sum()-f*.2)/(s.sum()-f), 3), "other side", round(max(0, ((E[s, 1] < -.8) & (E[s, 1] > -2)).sum()-f*.2)/(s.sum()-f), 3), "| rhythm 17.4 degrees, 0.39")
    print('half width of GD-1', (1.4826*np.median(abs(E[abs(E[:, 1]) < .8, 1]-np.median(E[abs(E[:, 1]) < .8, 1])))).round(2))
    for masa, edad, pul in ((3e3, 4000, 0), (1e4, 4000, 0), (3e4, 4000, 0), (3e3, 4000, 1), (1e4, 4000, 1), (1e4, 2500, 1)):
        for lugar in (-60, -40, -20, 0):
            x, v, sale, _ = rio_nacido(masa, lugar, edad, 4000, pulsos=pul); Y = centrar(cielo_de(x, v)); h = heridas(Y); b = r(h); w = 1.4826*np.median(abs(Y[(Y[:, 0] > -55) & (Y[:, 0] < -10), 1])); print(f"{'in pulses' if pul else 'steady'} {edad} Myr, {masa:.0f} suns at {lugar}: in view {len(Y)}, half width {w:.2f} deg | most wounded stretch {b[0]:.0f}: {b[2]:.3f} and other side {b[3]:.3f} | at -38: {h[np.argmin(abs(h[:, 0]+38)), 2:]} | rhythm every {ritmo_(Y[abs(Y[:, 1]) < .4, 0])[0]:.0f} deg, {ritmo_(Y[abs(Y[:, 1]) < .4, 0])[1]:.2f}", round(time.time()-T0), "s", flush=True)
