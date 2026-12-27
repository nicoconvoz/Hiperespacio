"""The whole field round GD-1, both sides alike: colour and motion of the river, without asking for the place across it nor for the line-of-sight velocity.
Usage: python campo.py <folder with Table1, Table3, Table7, orbita.npy and campo.npy>   (writes estrellas.npy)"""
import sys
import numpy as np
from rio import *
K, LADO = 4.74047, 3.
def suave(x, y):
    """A smooth curve through the nodes of the river."""
    n = len(x); h = np.diff(x); A = np.eye(n); b = np.zeros(n)
    for i in range(1, n-1): A[i, i-1:i+2] = h[i-1], 2*(h[i-1]+h[i]), h[i]; b[i] = 6*((y[i+1]-y[i])/h[i]-(y[i]-y[i-1])/h[i-1])
    c = np.linalg.solve(A, b)
    def f(q): i = np.clip(np.searchsorted(x, q)-1, 0, n-2); u, v = x[i+1]-q, q-x[i]; return (c[i]*u**3+c[i+1]*v**3)/6/h[i]+(y[i]/h[i]-c[i]*h[i]/6)*u+(y[i+1]/h[i]-c[i+1]*h[i]/6)*v
    return f
def preparar(S):
    t = np.load(S+"/campo.npy"); N, d, e = (tabla(f"{S}/{n}.fits") for n in ("Table3", "Table1", "Table7")); m = Marco(e); q = lambda a, c: a[c].astype(float); g = q(N, "phi1") > -80
    s, i, j = np.intersect1d(t["source_id"], e["SOURCE_ID"], return_indices=True); cero = np.median(t["phi1"][i]-e["phi1"][j]); x = t["phi1"]-cero; y = t["phi2"]; c = {k: suave(q(N, "phi1")[g], q(N, k)[g]) for k in ("phi2", "mu_phi1", "mu_phi2", "V_GSR")}; r = 10**(suave(q(d, "phi1"), q(d, "m-M"))(x)/5-2)
    n = uni(e["phi1"], e["phi2"]).astype(float)@m.M.T; sol = np.linalg.lstsq(n, q(e, "VGSR")-q(e, "V_LOS"), rcond=None)[0]@m.M; a, b = x*D, y*D
    e1, e2, l = np.stack([-np.sin(a), np.cos(a), 0*a], 1)@sol, np.stack([-np.cos(a)*np.sin(b), -np.sin(a)*np.sin(b), np.cos(b)], 1)@sol, uni(x, y)@sol
    p1, p2 = t["pm1"]+e1/r/K-c["mu_phi1"](x), t["pm2"]+e2/r/K-c["mu_phi2"](x); print("zero of the table moved", cero, "| my rest motion against the one of DESI:", np.abs(np.median(p1[i]-q(e, "DELTA_PM_PHI1")[j])), np.abs(np.median(p2[i]-q(e, "DELTA_PM_PHI2")[j])))
    v = np.where(t["e_rv"] < 10, t["rv"]+l-c["V_GSR"](x), np.nan); ev = np.where(t["e_rv"] < 10, t["e_rv"], np.nan); v[i], ev[i] = q(e, "DELTA_VGSR")[j], q(e, "V_ERR")[j]
    return np.stack([x, y-c["phi2"](x), v, p1, p2, ev, t["e_pm1"], t["e_pm2"], t["CMD_cut"], np.nan_to_num(t["memb_prob"]), t["g0"], t["phi2"]], 1)
def elegir(T, brillo=20.):
    return T[(T[:, 8] > 0) & (T[:, 10] < brillo) & (abs(T[:, 3]) < np.hypot(.5, 2*T[:, 6])) & (abs(T[:, 4]) < np.hypot(.35, 2*T[:, 7])) & (T[:, 6] < .4)]
def fondo(E):
    """Share of the stars at each place along the river that belong to the background, from the strips 2.2 to 3 degrees away on both sides."""
    x, y = E[:, 0], E[:, 1]; o = np.empty(len(E)); w = abs(y) < LADO
    for i in range(len(E)): k = np.exp(-.5*((x-x[i])/3)**2); lejos = (abs(y) > 2.2) & w; o[i] = min(.98, (k*lejos).sum()/(LADO-2.2)*LADO/(k*w).sum())
    return o
if __name__ == "__main__":
    S = sys.argv[1]; T = preparar(S); np.set_printoptions(precision=2, suppress=True, linewidth=200)
    for b in (19, 20, 20.5):
        E = elegir(T, b); w = (abs(E[:, 0]+32.5) < 22.5) & (abs(E[:, 1]) < LADO); E = E[w]; f = fondo(E); print("g <", b, "stars", len(E), "of the river about", round((1-f).sum()), "with line-of-sight velocity", np.isfinite(E[:, 2]).sum())
        if b == 20: np.save(S+"/estrellas.npy", np.c_[E[:, :8], f, E[:, 9:11]]); F = E
    print("phi1 | on the river (0.5) | branch side 0.8-2 | mirror side | expected from the background | lower edge of the field")
    for a in range(-55, -10, 5): g = (F[:, 0] >= a) & (F[:, 0] < a+5); y = F[g, 1]; print(a, (abs(y) < .5).sum(), ((y > .8) & (y < 2)).sum(), ((y < -.8) & (y > -2)).sum(), round((abs(y) > 2.2).sum()/1.6*1.2, 1), round(F[g, 11].max(), 1) if g.any() else "")
