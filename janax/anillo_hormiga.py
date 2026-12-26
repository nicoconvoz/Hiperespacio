"""The ant of the ring. Idea: Nicolas Astorga: what the ant leaves behind is the base of another structure, while the ant keeps its form by
feeding. The ant is a bump that only goes one way round the ring of the two towers; what bounces at each door is what it leaves behind.
Usage: python anillo_hormiga.py [floors]"""
import concurrent.futures as cf, sys
import numpy as np
import anillo_medir as am
C2 = 2*am.C
class Anillo:
    def __init__(s, N): s.N = N; s.r = np.sqrt(am.ancho(N))
    def ver(s, e): u, v = e; return np.r_[s.r*(np.roll(u, -1)-v), s.r*(np.roll(v, -1)-u)]      # seen like this, the square is the energy
    def anda(s, e, n):
        u, v = e
        for _ in range(n): u, v = am.paso(u, v, s.N), u
        return u, v
    def hormiga(s, b, sg=12., d=1): return am.bulto(b, sg), am.bulto(b-d, sg)
def uno(N):
    A = Anillo(N); h = A.hormiga(128); a = A.ver(h); E = a@a; a = a/E**.5; o = [f"--- {N} pisos"]
    e = A.anda(h, 128+80); x = A.ver(e); eco = A.ver(A.hormiga(256-80, d=-1)); eco /= (eco@eco)**.5; p = eco@x      # just after the first door
    r = x - p*eco; der = np.r_[np.r_[np.zeros(256), np.ones(512), np.zeros(256)]]; der = np.r_[der, der]; o.append(f"primera puerta: cruza {100*(r*r*der).sum()/E:.3f} %, rebota {100*p*p/E:.3f} %; parecido del rebote con la hormiga {abs(p)/max(1e-99, ((x*(1-der))**2).sum()**.5) if N > 1 else 0:.6f}")
    e = h; f = []; tot = []
    for t in range(150): e = A.anda(e, C2); x = A.ver(e); tot.append(x@x/E); f.append((a@x)**2/E)
    f = np.array(f); o.append(f"total de energia, peor cambio en 150 vueltas: {max(abs(np.array(tot)-1)):.1e}; hormiga entera tras 1, 2, 3, 10 vueltas (%): {np.round(100*f[[0, 1, 2, 9]], 2).tolist()}; mejor regreso {100*f.max():.2f} % en la vuelta {f.argmax()+1}; promedio {100*f.mean():.1f} %")
    def viva(come, pierde, vueltas, e):         # each turn it loses a share of its height and is fed one ant
        L = []
        for t in range(vueltas): e = A.anda(e, C2); e = tuple(x*(1-pierde) for x in e); e = tuple(x + come*y for x, y in zip(e, h)); L.append(A.ver(e))
        return e, L
    q = .1; e, L = viva(1, q, 120, h); x = L[-1]; n = lambda z: z/(z@z)**.5; m = x/(1)  # fed: does it settle?
    antes = A.ver(A.anda(e, C2)); entra = x@x - ((1-q)*antes)@((1-q)*antes); sale = (1-(1-q)**2)*(antes@antes)
    o.append(f"alimentada: forma quieta (parecido entre dos vueltas seguidas) {n(L[-1])@n(L[-2]):.6f}; por vuelta entra {entra/E:.4f} y sale {sale/E:.4f}; se parece a la comida {n(x)@a:.3f}; tiene {x@x/E:.2f} hormigas de energia")
    u, v = e; k = np.ones(C2); k[64:192] = 0; m = (u*k, v*k); d0 = A.ver(m)-x; m2, M = viva(1, q, 40, m); o.append(f"le sacan un bocado de {100*(d0@d0)/(x@x):.1f} %: le falta, tras 1, 10, 20, 40 vueltas (%): {[round(100*float((M[i]-L[-1])@(M[i]-L[-1])/(x@x)), 3) for i in (0, 9, 19, 39)]}")
    m2, M = viva(0, q, 40, e); o.append(f"sin comida: le queda tras 1, 10, 40 vueltas (%): {[round(100*float(M[i]@M[i]/(x@x)), 3) for i in (0, 9, 39)]}"); return '\n'.join(o)
if __name__ == '__main__':
    with cf.ProcessPoolExecutor(3) as t:
        for s in t.map(uno, [int(x) for x in sys.argv[1:]] or [1, 2, 3, 4, 6, 10]): print(s, flush=True)
