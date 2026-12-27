"""The river of stars GD-1: its frame, a galaxy to walk in, and the orbit that follows the river. Units: kpc, km/s, and time in kpc/(km/s) (978 Myr).
Usage: python rio.py <folder with the DESI tables of zenodo 19889980>   (fits the orbit and writes orbita.npy there)"""
import sys
import numpy as np
G, SUN_R, SUN_Z, MYR = 4.30091e-6, 8.178, .0208, 1/977.79
D = np.pi/180
def tabla(path):
    """First table of a FITS file."""
    b = open(path, "rb").read(); p = 0; C = {"D": ">f8", "E": ">f4", "J": ">i4", "I": ">i2", "K": ">i8", "B": "u1", "L": "S1"}
    for hdu in range(2):
        h = {}; end = False
        while not end:
            for i in range(36):
                c = b[p+80*i:p+80*i+80].decode("ascii", "replace")
                if c[:8].strip() == "END": end = True; break
                if c[8:9] == "=": h[c[:8].strip()] = c[10:].split("/")[0].strip().strip("'").strip()
            p += 2880
        if hdu == 0:
            n = int(h["NAXIS"]); s = abs(int(h["BITPIX"]))//8*int(np.prod([int(h[f"NAXIS{i+1}"]) for i in range(n)])) if n else 0; p += -(-s//2880)*2880
    dt = []
    for i in range(1, int(h["TFIELDS"])+1):
        f = h[f"TFORM{i}"]; k = f[-1]; n = int(f[:-1] or 1); m = h[f"TTYPE{i}"]; dt.append((m, f"S{n}") if k == "A" else (m, C[k], (n,)) if n > 1 else (m, C[k]))
    return np.frombuffer(b, np.dtype(dt), int(h["NAXIS2"]), p)
def uni(a, b): a, b = np.asarray(a)*D, np.asarray(b)*D; return np.stack([np.cos(a)*np.cos(b), np.sin(a)*np.cos(b), np.sin(b)], -1)
def giro(A, B):
    """The rotation that takes the directions A to B, by least squares."""
    u, s, v = np.linalg.svd(B.T@A); return u@np.diag([1, 1, np.linalg.det(u@v)])@v
def ecu_gal():
    p, n = uni(192.85948, 27.12825), 122.93192; z = uni(0, 90); x = z-p*(z@p); x /= np.linalg.norm(x); y = np.cross(p, x); return np.stack([np.cos(n*D)*x-np.sin(n*D)*y, np.sin(n*D)*x+np.cos(n*D)*y, p])
class Marco:
    """From the sky of the river (phi1, phi2) to the galaxy and back. The rotation is recovered from the table itself."""
    def __init__(s, t):
        A, B = uni(t["RA"], t["Dec"]), uni(t["phi1"], t["phi2"]); s.R = giro(A.astype(float), B.astype(float)); s.error = np.abs(A@s.R.T-B).max()/D; s.M = ecu_gal()@s.R.T; s.sol = np.array([-SUN_R, 0, SUN_Z])
    def a_cielo(s, x, v):
        """phi1, phi2, distance, and velocity at rest with the galaxy: along phi1, along phi2 (km/s) and along the line of sight."""
        q = (x-s.sol)@s.M; w = v@s.M; r = np.sqrt((q**2).sum(-1)); f, g = np.arctan2(q[..., 1], q[..., 0]), np.arcsin(q[..., 2]/r); c, e, k, l = np.cos(f), np.sin(f), np.cos(g), np.sin(g)
        return f/D, g/D, r, -e*w[..., 0]+c*w[..., 1], -c*l*w[..., 0]-e*l*w[..., 1]+k*w[..., 2], c*k*w[..., 0]+e*k*w[..., 1]+l*w[..., 2]
    def de_cielo(s, f, g, r, a, b, l):
        n = uni(f, g); f, g = f*D, g*D; e1 = np.array([-np.sin(f), np.cos(f), 0]); e2 = np.array([-np.cos(f)*np.sin(g), -np.sin(f)*np.sin(g), np.cos(g)]); return s.sol+s.M@(r*n), s.M@(a*e1+b*e2+l*n)
def fuerza(x, vh, q):
    """A bulge, a disk and a halo with a flat turn: the classic three pieces. vh and q (flattening) are fitted to the river."""
    X, Y, Z = x[..., 0], x[..., 1], x[..., 2]; r2 = X*X+Y*Y+Z*Z; r = np.sqrt(r2)+1e-9; b = -G*.5e10/(r*(r+.5)**2); k = np.sqrt(Z*Z+.28**2); d = -G*6.8e10*(X*X+Y*Y+(3+k)**2)**-1.5; h = -vh*vh/(X*X+Y*Y+(Z/q)**2+12.**2)
    c = b+d+h; return np.stack([X*c, Y*c, Z*(b+d*(3+k)/k+h/q/q)], -1)
def andar(x, v, T, vh, q, paso=1*MYR, guardar=False):
    """Walk T (negative: backwards). Leapfrog: it returns to the start when T is turned round."""
    n = max(1, int(np.ceil(abs(T)/paso))); h = T/n; o = [(x, v)]; a = fuerza(x, vh, q)
    for _ in range(n):
        v = v+a*h/2; x = x+v*h; a = fuerza(x, vh, q); v = v+a*h/2
        if guardar: o.append((x, v))
    return (np.array([i[0] for i in o]), np.array([i[1] for i in o])) if guardar else (x, v)
F0 = -39.4845                                     # the orbit starts at the seventh node of the river
def curva(p, m, lado=(60, 85)):
    x, v = m.de_cielo(F0, *p[:5]); a = andar(x, v, lado[0]*MYR, p[5], p[6], MYR, True); b = andar(x, v, -lado[1]*MYR, p[5], p[6], MYR, True); return np.concatenate([b[0][:0:-1], a[0]]), np.concatenate([b[1][:0:-1], a[1]])
def restos(p, m, N, dist):
    X, V = curva(p, m); c = np.array(m.a_cielo(X, V)); o = np.argsort(c[0]); f = c[0][o]; c = c[:, o]; k = 4.74047
    g = lambda i, x: np.interp(x, f, c[i]); x = N["phi1"].astype(float); r = g(2, x); u = lambda a, piso: np.hypot((N[a+"_err_plus"]+N[a+"_err_minus"])/2, piso)
    return np.concatenate([(g(1, x)-N["phi2"])/u("phi2", .15), (g(3, x)/r/k-N["mu_phi1"])/u("mu_phi1", .1), (g(4, x)/r/k-N["mu_phi2"])/u("mu_phi2", .05), (g(5, x)-N["V_GSR"])/u("V_GSR", 3.), (5*np.log10(g(2, dist["phi1"].astype(float)))+10-dist["m-M"])/.1, [(p[5]-200)/40, (p[6]-.95)/.15]])
def ajustar(m, N, dist, p=(.19, 7.7, -265., -8., -38.5, 200., .95)):
    p = np.array(p, float); lam = 1.; r = restos(p, m, N, dist); h = np.array([.01, .01, .5, .5, .3, 1., .01])
    for _ in range(60):
        J = np.array([(restos(p+e, m, N, dist)-r)/a for e, a in zip(np.diag(h), h)]).T; A = J.T@J; s = np.linalg.solve(A+lam*np.diag(np.diag(A)), -J.T@r); w = restos(p+s, m, N, dist)
        if np.isfinite(w).all() and w@w < r@r: done = r@r-w@w < 1e-4; p, r, lam = p+s, w, lam/4
        else: lam *= 5; done = lam > 1e7
        if done: break
    return p, r
if __name__ == "__main__":
    S = sys.argv[1]; t, N, d = (tabla(f"{S}/Table{i}.fits") for i in (7, 3, 1)); m = Marco(t); g = (N["phi1"] > -75) & (N["phi1"] < 15); d = d[(d["phi1"] > -75) & (d["phi1"] < 15)]; np.set_printoptions(precision=3, suppress=True, linewidth=200)
    n = uni(t["phi1"], t["phi2"]).astype(float)@m.M.T; w = (t["VGSR"]-t["V_LOS"]).astype(float); c = np.linalg.lstsq(n, w, rcond=None)[0]; print("motion of the Sun recovered from the table (known: about 12, 245, 7)", c, "misses by", np.abs(n@c-w).max())
    x, v = m.de_cielo(-30., 1., 8., -200., 5., -60.); a = m.a_cielo(x, v); print("frame recovered to", m.error, "degrees; there and back", np.array(a)); A = andar(x, v, -900*MYR, 200, .95); B = andar(*A, 900*MYR, 200, .95); print("walk 900 Myr back and return: misses by", np.abs(B[0]-x).max(), "kpc")
    p, r = ajustar(m, N[g], d); n = g.sum(); print("orbit: phi2, distance, v1, v2, vlos, halo speed, flattening", p, "chi2", r@r, "from", len(r)-7)
    for i, q in enumerate(("phi2", "mu1", "mu2", "V")): print(q, r[i*n:(i+1)*n])
    print("distance", r[4*n:-2]); np.save(S+"/orbita.npy", p)
    X, V = curva(p, m, (400, 400)); R = np.sqrt((X**2).sum(1)); print("nearest and farthest from the centre", R.min(), R.max()); vc = [np.sqrt(8.178*-fuerza(np.array([8.178, 0, 0.]), p[5], p[6])[0])]; print("turning speed at the Sun", vc)
