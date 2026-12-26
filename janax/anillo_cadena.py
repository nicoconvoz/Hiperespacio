"""A chain of ants. Idea: Nicolas Astorga: what one leaves is the base of the next. Each ring is the ring of the two towers with its ant
inside. Once a turn it hands over a share of its energy and takes in what the ring before hands over; the first one gets a new ant each turn.
The handing over neither makes nor loses energy. The rubbing, if there is any, takes its share of the energy each turn and gives it to nobody.
Usage: python anillo_cadena.py [floors]"""
import concurrent.futures as cf, sys
import numpy as np
import anillo_medir as am
C2, NIVELES, VUELTAS, ROCES, PASA = 2*am.C, 8, 330, (0., .01, .05), .19    # the share handed over is a choice: a tenth of the height
def vuelta(u, v, N):                            # one whole turn of many rings at once: a ring in each column
    for _ in range(C2):
        n = np.roll(u, 1, 0) + np.roll(u, -1, 0) - v
        for k in range(1, N): d = am.C >> k; a, b = am.C-d, am.C+d; n[a] += (u[a-1]-u[a+1])/3; n[b] += (u[b+1]-u[b-1])/3
        u, v = n, u
    return u, v
def uno(N):
    r = np.sqrt(am.ancho(N)).reshape(-1, 1); ver = lambda u, v: np.concatenate([r*(np.roll(u, -1, 0)-v), r*(np.roll(v, -1, 0)-u)])
    M = len(ROCES)*NIVELES; h = np.stack([am.bulto(128, 12.), am.bulto(127, 12.)]); a = ver(h[0][:, None], h[1][:, None])[:, 0]; E = a@a; x = np.zeros((2, C2, M)); q, p = (1-PASA)**.5, PASA**.5
    g = np.repeat([(1-f)**.5 for f in ROCES], NIVELES); entro = np.zeros(M//NIVELES); salio = entro.copy(); calor = entro.copy()
    for t in range(VUELTAS):
        y = np.stack(vuelta(x[0], x[1], N)); e0 = (ver(*y)**2).sum(0); y = y*g; calor += (e0 - (ver(*y)**2).sum(0)).reshape(-1, NIVELES).sum(1)
        c = np.empty_like(x)                    # what each one is given
        for j in range(M):
            c[:, :, j] = h if j % NIVELES == 0 else sale
            x[:, :, j] = q*y[:, :, j] + p*c[:, :, j]; sale = q*c[:, :, j] - p*y[:, :, j]
            if j % NIVELES == NIVELES-1: ult = ver(sale[0][:, None], sale[1][:, None]); salio[j//NIVELES] += (ult**2).sum()
        entro += E
    X, Y = ver(*x), ver(*c); o = [f"--- {N} pisos"]
    for i, f in enumerate(ROCES):
        s = slice(i*NIVELES, (i+1)*NIVELES); tiene, come = (X[:, s]**2).sum(0)/E, (Y[:, s]**2).sum(0)/E; par = np.abs(a@X[:, s])/np.sqrt(tiene*E*E); cuenta = (tiene.sum()*E + salio[i] + calor[i])/entro[i]
        o.append(f"roce {100*f:.0f} %: come cada una {np.round(come, 3).tolist()}\n   tiene {np.round(tiene, 2).tolist()}\n   parecido con la primera comida {np.round(par, 2).tolist()}; la cuenta cierra en {cuenta:.12f}")
    return '\n'.join(o)
if __name__ == '__main__':
    q = (1-PASA)**.5; print("en papel, con uno o dos pisos, parte que pasa a la siguiente:", {f: round(((q-g)/(1-q*g))**2, 4) for f in ROCES for g in [(1-f)**.5]})
    with cf.ProcessPoolExecutor(3) as t:
        for s in t.map(uno, [int(x) for x in sys.argv[1:]] or [2, 3, 10]): print(s, flush=True)
