"""The union: choose the kick with positions only, and then uncover the velocities. First with rivers made up by us, then with GD-1.
Usage: python juez.py mapa <folder>, then siembra <folder> <seed> <how many>, then rio <folder>"""
import os, sys, time
import numpy as np
from rio import *
from campo import fondo
from golpe import rio_de_hoy, lanzar
ANCHO, SUELO, FONDO, FR = (1., .22), 1e-3, 2.5, np.array([.05, .15, .25, .35, .5])
def cargar(S):
    z = [np.load(f"{S}/golpes{i}.npz") for i in (1, 2, 3)]; return {k: np.concatenate([a[k] for a in z]) for k in z[0].files}
def estrellas(S):
    if os.path.exists(S+"/estrellas.npy"): return np.load(S+"/estrellas.npy")[:, :9]
    t = tabla(S+"/Table7.fits"); q = lambda k: t[k].astype(float); g = (q("P_THIN")+q("P_COCOON") > .5) & (abs(q("phi1")+32.5) < 22.5); return np.stack([q(k)[g] for k in ("phi1", "DELTA_PHI2", "DELTA_VGSR", "DELTA_PM_PHI1", "DELTA_PM_PHI2", "V_ERR", "PM_PHI1_ERR", "PM_PHI2_ERR")], 1)
GX, GY = np.arange(-56, -8.9), np.arange(-4, 4.01, .1)
def mapa(Y):
    """How often each kick puts a star at each height, for every place along the river."""
    o = np.empty((len(Y), len(GX), len(GY)), np.float32)
    for i in range(0, len(Y), 500):
        y = Y[i:i+500]; k = np.exp(-.5*((GX[None, :, None]-y[:, None, :, 0])/ANCHO[0])**2)*(y[:, None, :, 5] if y.shape[-1] > 5 else 1); h = np.exp(-.5*((GY[None, :, None]-y[:, None, :, 1])/ANCHO[1])**2); o[i:i+500] = k@h.transpose(0, 2, 1)/ANCHO[1]/(k.sum(2)+.05)[..., None]
    return o
def nota_campo(M, E):
    """The same note with the whole field: the background is flat across the river and its share was measured at each place (column 8)."""
    i = np.clip(np.rint(E[:, 0]-GX[0]).astype(int), 0, len(GX)-1); j = np.rint((E[:, 1]-GY[0])*10).astype(int); f = E[:, 8].astype(np.float32); L = np.zeros(len(M))
    for a in range(0, len(E), 200): b = slice(a, a+200); L += np.log((1-f[b])*M[:, i[b], j[b]]+f[b]*(2*np.pi)**.5/6).sum(1)
    return L, np.full(len(M), f.mean())
def nota(M, E):
    if E.shape[1] > 8: return nota_campo(M, E)
    """For every kick: how well it draws the places of the stars (log), over a broad background; the best background is kept. Velocities are not read."""
    i = np.clip(np.rint(E[:, 0]-GX[0]).astype(int), 0, len(GX)-1); j = np.rint((E[:, 1]-GY[0])*10).astype(int); d = np.where((j >= 0) & (j < len(GY)), M[:, i, np.clip(j, 0, len(GY)-1)], 0); g = np.exp(-.5*(E[:, 1]/FONDO)**2)/FONDO
    L = np.stack([np.log((1-f)*d+f*g+SUELO).sum(1) for f in FR], 1); return L.max(1), FR[L.argmax(1)]
QUIETO = np.stack([np.arange(-90, 30, .5), *np.zeros((4, 240))], -1)[None]
RAMA = lambda E: (E[:, 1] > .8) & (E[:, 1] < 2.6)
def velocidad(Y, w, E, quieto=False):
    """Log of the hidden velocities (V, pm1, pm2) of the stars of the branch: what the chosen kicks foretell for a star seen at that place, over a broad background."""
    o = []; F = E[RAMA(E)]
    for e in F:
        c = np.zeros((1, 3)); q = np.ones(1); u = np.isfinite(e[2:5]) & np.isfinite(e[5:8]); r = .4
        if E.shape[1] > 8: r = min(.95, max(.05, PARTE(E, e)))
        if not quieto:
            k = (np.exp(-.5*((Y[..., 0]-e[0])/ANCHO[0])**2-.5*((Y[..., 1]-e[1])/ANCHO[1])**2)*w[:, None]); g = k > 1e-9*k.max(); q, c = k[g]/k[g].sum(), Y[g][:, 2:]
        z = np.sqrt(np.array([3., .05, .05])**2+e[5:8]**2)[u]; b = np.sqrt(np.array([15, .8, .3])**2+e[5:8]**2)[u]; o.append(np.log((1-r)*(q*np.exp(-.5*(((e[2:5]-c)[:, u]/z)**2).sum(1))).sum()/z.prod()+r*np.exp(-.5*((e[2:5][u]/b)**2).sum())/b.prod()))
    return np.array(o)
def PARTE(E, e):
    """Share of background among the stars at the height of the branch near this place: the expected ones over the seen ones."""
    k = np.exp(-.5*((E[:, 0]-e[0])/3)**2); return (k*E[:, 8]).sum()*1.8/6/max(1e-9, (k*RAMA(E)).sum())
def inventar(rng, y, E, f, golpe=True):
    """A made-up river: the same places along it and errors as the real stars, drawn from the kick y plus background."""
    o = E.copy()
    for e in o:
        i = rng.choice(len(y), p=(lambda k: k/k.sum())(np.exp(-.5*((y[:, 0]-e[0])/ANCHO[0])**2)+1e-12))
        campo = len(e) > 8; u = np.isfinite(e[2])
        if rng.random() < (e[8] if campo else f): e[1:5] = np.r_[rng.uniform(-3, 3) if campo else rng.standard_normal()*FONDO, rng.standard_normal(3)*[15, .8, .3]]
        else: e[1:5] = y[i, 1:]+rng.standard_normal(4)*[ANCHO[1], 3, .05, .05]
        e[2:5] += rng.standard_normal(3)*np.nan_to_num(e[5:8])
        if campo:
            e[1] = np.clip(e[1], -2.99, 2.99)
            if not u: e[2] = np.nan
    if o.shape[1] > 8: o[:, 8] = fondo(o)          # measured again, as with the real river
    return o
def afinar(B, L, E, sitio, rng, vueltas=3, n=700):
    """The best kicks are moved a little, thrown again and judged again: the library is wide, not fine."""
    H = {k: v[np.argsort(-L)[:60]] for k, v in B.items()}; A = np.sort(L)[::-1][:60].copy(); paso = 1.
    for _ in range(vueltas):
        i = rng.choice(len(A), n, p=pesos(A/3)); z = lambda s: paso*s*rng.standard_normal(n); g = dict(T=np.clip(H["T"][i]*np.exp(z(.25)), 50, 900).astype(int), s0=np.clip(H["s0"][i]+z(5), -60, -10), b=np.clip(H["b"][i]*np.exp(z(.5)), .02, 1), an=H["an"][i]+z(.5), a=np.clip(H["a"][i]*np.exp(z(.6)), .005, .5), dv=np.clip(H["dv"][i]*np.exp(z(.4)), .3, 20), w=H["w"][i]+z(.4)[:, None]*rng.standard_normal((n, 3)))
        g["w"] /= np.linalg.norm(g["w"], axis=1)[:, None]; g["y"] = np.concatenate([lanzar({k: v[j:j+100] for k, v in g.items()}, *sitio) for j in range(0, n, 100)]); l, _ = nota(mapa(g["y"]), E); H = {k: np.concatenate([H[k], g[k]]) for k in H}; A = np.concatenate([A, l]); paso *= .6
    return H, A
def rama_en(M, E):
    """How many stars each kick would put in the branch, given where along the river the stars are."""
    i = np.clip(np.rint(E[:, 0]-GX[0]).astype(int), 0, len(GX)-1); d = M/(M.sum(2)[..., None]+1e-9); q = (GY > .85) & (GY < 2.05); c = d[..., q].sum(2); r = (E[:, 0] > -38) & (E[:, 0] < -25); return (c[:, i[r]]*(1-E[r, 8] if E.shape[1] > 8 else 1)).sum(1)
def leer(B, L, w):
    masa = B["dv"]*(B["b"]**2+B["a"]**2)/B["b"]*200/2/4.30091e-6; q = lambda v: np.array([v[np.argsort(v)][np.searchsorted(np.cumsum(w[np.argsort(v)]), c)] for c in (.05, .5, .95)]); return {"T": q(B["T"].astype(float)), "s0": q(B["s0"]), "masa a 200 km/s": q(masa)}
def pesos(L): w = np.exp(L-L.max()); return w/w.sum()
if __name__ == "__main__":
    S = sys.argv[2]; B = cargar(S); E = estrellas(S); Y = B["y"]; rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 1); t = time.time(); M0 = mapa(QUIETO); M = np.load(S+"/mapa.npy") if sys.argv[1] != "mapa" else None; np.set_printoptions(precision=3, suppress=True, linewidth=200)
    if sys.argv[1] == "mapa": np.save(S+"/mapa.npy", mapa(Y)); print("map made", round(time.time()-t), "s")
    else:
        sitio = (rio_de_hoy(np.load(S+"/orbita.npy"), Marco(tabla(S+"/Table7.fits")), 901), Marco(tabla(S+"/Table7.fits")), np.load(S+"/orbita.npy")); r = rama_en(M, E); ok = np.nonzero((r > float(os.environ.get('MIN', 6))) & (r < float(os.environ.get('MAX', 14))) & (np.abs(Y[:, 80:180, 1]).max(1) < 8))[0]
        def juzgar(F, fuera=None):
            L, _ = nota(M, F)
            if fuera is not None: L[fuera] = -1e9
            H, A = afinar(B, L, F, sitio, rng); w = pesos(A); g = w > 1e-4; H = {k: v[g] for k, v in H.items()}; w = w[g]/w[g].sum(); a, b = velocidad(H["y"], w, F), velocidad(Y, None, F, True); return A.max()-nota(M0, F)[0][0], a-b, leer(H, A, w), H, w
        if sys.argv[1] == "siembra":
            for i in range(int(sys.argv[4])):
                golpe = i % 2 > 0; j = rng.choice(ok); F = inventar(rng, Y[j] if golpe else QUIETO[0], E, .35); z, v, q, *_ = juzgar(F, j if golpe else None); q2 = "  ".join(f"{k} {x}" for k, x in q.items())
                print("kick   " if golpe else "no kick", f"places +{z:.1f}; hidden velocities {v.sum():+.1f}", (f"| put T {B['T'][j]}, place {B['s0'][j]:.0f} | read {q2}" if golpe else ""), round(time.time()-t), "s", flush=True)
        else:
            z, v, q, H, w = juzgar(E); print(f"GD-1: stars {len(E)}; places +{z:.1f}; hidden velocities {v.sum():+.1f}; kicks that count {1/(w**2).sum():.1f}", q); i = w.argmax(); print("best", {k: np.round(x[i], 3).tolist() for k, x in H.items() if k != "y"}); np.save(S+"/mejor.npy", H["y"][i]); f = E[RAMA(E)]; o = np.argsort(f[:, 0]); print("branch: phi1, phi2, V, pm1, pm2, gain"); print(np.c_[f[:, :5], v][o])
