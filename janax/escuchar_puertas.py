"""Listen to the whole woven space: 21 x 21 x 21 places, 9 sheets, two sides, 12 folds, with nothing told about where.
A murmur spreads at random from a place and fades with a mean life T. Exactly, for every place: how much of it returns,
and how much ends on the other side. The two sides split into their sum (which does not see the folds) and their
difference (which loses 2 at each fold), so the folds are a correction of rank 12 x 9 over the plane times the height.
Usage: python escuchar_puertas.py <out.npz> <picture.png>"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adentro import DOORS
L, XA, XB, YC = 21, 5, 13, 10; ALT = 2 - 2*np.cos(2*np.pi*np.arange(L)/L)
def sube(x, r): return 5*r % 9 if x <= XA else (r+1) % 9 if x >= XB+1 else r
def plano():
    n = L*L*9; M = np.zeros((n, n)); I = lambda x, y, r: ((y % L)*L + x % L)*9 + r
    for y in range(L):
        for x in range(L):
            for r in range(9):
                p = I(x, y, r)
                for q in (I(x+1, y, r), I(x, y+1, sube(x, r) if y == YC else r)): M[p, p] += 1; M[q, q] += 1; M[p, q] -= 1; M[q, p] -= 1
    return M
def murmullo(w, U, T, puertas=DOORS):
    s = 1/T; nd = len(puertas); ix = np.concatenate([(y*L+x)*9+np.arange(9) for x, y, z in puertas]); zd = np.repeat([z for *_, z in puertas], 9)
    g = np.stack([(U*(1/(w+k+s)))@U[ix].T for k in ALT])                               # plane x fold, one for each tone of the height
    fase = np.cos(2*np.pi*np.outer(np.arange(L), np.arange(L))/L)/L; G = np.tensordot(fase, g, 1)  # by difference of height
    dens = (U**2).reshape(L*L, 9, -1).sum(1); R0 = sum((dens/(w+k+s)).sum(1) for k in ALT)/L          # return without folds, over the 9 sheets
    Gdd = G[(zd[:, None]-zd[None, :]) % L, ix[:, None], np.arange(9*nd)[None, :]]; C = np.linalg.inv(np.eye(9*nd)/2 + Gdd)
    vuelve = np.empty((L, L, L)); pasa = np.empty((L, L, L))                           # [z, y, x]
    for z in range(L):
        X = G[(z-zd) % L, :, np.arange(9*nd)].T                                       # plane x fold
        XC = X@C; vuelve[z] = (R0 - .5*(XC*X).sum(1).reshape(L*L, 9).sum(1)).reshape(L, L); pasa[z] = (.5*XC.sum(1)).reshape(L*L, 9).mean(1).reshape(L, L)
    return R0.reshape(L, L), vuelve, pasa, Gdd                                          # pasa: fraction of the murmur's life on the other side
def aparte(T, x, y, z, r=0):                                                           # the control: the whole space, link by link
    def ap(u):                                                                         # u[side, z, y, x, sheet]
        v = (6+1/T)*u; v -= np.roll(u, 1, 1)+np.roll(u, -1, 1)+np.roll(u, 1, 3)+np.roll(u, -1, 3); a = np.roll(u, 1, 2); b = np.roll(u, -1, 2)
        for X in range(L):
            for r in range(9): a[:, :, YC+1, X, sube(X, r)] = u[:, :, YC, X, r]; b[:, :, YC, X, r] = u[:, :, YC+1, X, sube(X, r)]
        v -= a+b
        for X, Y, Z in DOORS: d = u[0, Z, Y, X]-u[1, Z, Y, X]; v[0, Z, Y, X] += d; v[1, Z, Y, X] -= d
        return v
    b = np.zeros((2, L, L, L, 9)); b[0, z, y, x, r] = 1; u = np.zeros_like(b); e = b.copy(); p = e.copy(); q = (e*e).sum()
    while q > 1e-22: h = ap(p); a = q/(p*h).sum(); u += a*p; e -= a*h; n = (e*e).sum(); p = e+n/q*p; q = n
    return u[0, z, y, x, r], u[1].sum()/T
if __name__ == "__main__":
    w, U = np.linalg.eigh(plano()); out = {}
    for T in (2, 10, 40, 200, 1000):
        R0, v, p, Gdd = murmullo(w, U, T); out.update({f"r{T}": R0, f"v{T}": v, f"p{T}": p}); q = v/R0
        hoy = [(x, y, z) for z in range(L) for y in range(L) for x in range(L) if all(q[z, y, x] < q[(z+a) % L, (y+b) % L, (x+c) % L] for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if a or b or c)]
        cim = [(x, y, z) for z in range(L) for y in range(L) for x in range(L) if all(p[z, y, x] > p[(z+a) % L, (y+b) % L, (x+c) % L] for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if a or b or c)]
        fin = lambda A, f: tuple(int(i) for i in np.unravel_index(f(A), A.shape)[::-1])
        print(f"T {T}: huecos {len(hoy)}, que no son puerta {[h for h in hoy if h not in DOORS]}; puertas sin hueco {[h for h in DOORS if h not in hoy]}; vuelve minimo {q.min():.3f}")
        print(f"   pasa al otro lado: media {100*p.mean():.2f} %, maximo {100*p.max():.2f} % en {fin(p, np.argmax)}, minimo {100*p.min():.2f} % en {fin(p, np.argmin)}; cimas fuera de puerta {[c for c in cim if c not in DOORS]}")
        print("   por puerta", {d: (round(float(q[d[2], d[1], d[0]]), 3), f"{100*p[d[2], d[1], d[0]]:.1f}%") for d in DOORS})
    np.savez(sys.argv[1], **out); T = 40
    for x, y, z in ((2, 5, 7), (9, 10, 6), (12, 3, 1)):
        a = [aparte(T, x, y, z, r) for r in range(9)] if x == 2 else None
        if a: print("control", (x, y, z), "vuelve", sum(i for i, _ in a), out["v40"][z, y, x], "pasa", np.mean([j for _, j in a]), out["p40"][z, y, x])
        else: _, j = aparte(T, x, y, z); print("control", (x, y, z), "pasa", j, out["p40"][z, y, x])
    # do the folds and the vortices notice each other? the same passage in a weave of one sheet and no vortex
    k3 = ALT[:, None, None]+ALT[None, :, None]+ALT[None, None, :]; liso = {}
    for T in (2, 10, 40, 200, 1000):
        g = np.fft.ifftn(1/(k3+1/T)).real; liso[T] = g[0, 0, 0]*9; D = np.array(DOORS); zz, yy, xx = np.indices((L, L, L)); Gx = np.stack([g[(zz-c) % L, (yy-b) % L, (xx-a) % L] for a, b, c in DOORS], -1)
        Gd = np.stack([g[(D[:, 2]-c) % L, (D[:, 1]-b) % L, (D[:, 0]-a) % L] for a, b, c in DOORS], -1); C = np.linalg.inv(np.eye(12)/2+Gd); p1 = .5*(Gx@C).sum(-1); una = .5*g.sum()/(L**3)/(.5+g[0, 0, 0])
        print(f"T {T}: paso sin vortices, diferencia maxima {np.abs(p1-out[f'p{T}']).max():.1e}; doce puertas dejan pasar {out[f'p{T}'].mean()/una:.2f} veces lo de una")
    from PIL import Image, ImageDraw, ImageFont
    F = ImageFont.truetype("arial.ttf", 22); H = ImageFont.truetype("arial.ttf", 17); W = Image.new("RGB", (1240, 720), (8, 10, 20)); d = ImageDraw.Draw(W)
    def panel(x0, m, t, abajo):
        m = np.roll(m, 3, 1); e = (m-m.min())/(m.max()-m.min()); rgb = np.stack([255*e**1.6, 235*e**1.1, 60+180*e**.8], 2).astype(np.uint8)
        W.paste(Image.fromarray(rgb).resize((580, 580), 0), (x0, 64)); d.text((x0, 20), t, font=F, fill=(235, 235, 240)); d.text((x0, 658), abajo, font=H, fill=(200, 205, 220))
    panel(20, (out["v2"]/liso[2]).min(0), "Dónde no vuelve el sonido", "Oscuro: no vuelve. Tres vórtices en fila y doce puertas."); panel(640, out["p2"].max(0), "Desde dónde pasa al otro lado", "Claro: pasa. Sólo se ven las doce puertas.")
    for x, n in ((5.5, "dorado"), (13.5, "violeta"), (20.5, "el tercero")): X = 20+((x+3.5) % L)*580/L; Y = 64+11*580/L; d.ellipse((X-36, Y-36, X+36, Y+36), outline=(255, 120, 40), width=3); d.text((X-32, Y+40), n, font=H, fill=(255, 120, 40))
    W.save(sys.argv[2])
