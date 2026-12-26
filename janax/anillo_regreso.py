"""Yui's answers about the ant, done again by other roads. Idea of the ant that comes back, feeds the next one and changes its size: Nicolas
Astorga. Formulas under test: Yui. Nothing of hers is run or copied here.
Usage: python anillo_regreso.py vuelve|cadena|movil|hamaca"""
import math, sys
from fractions import Fraction as F
import numpy as np
import anillo_medir as am
C2, SG = 2*am.C, 12.
def celdas(N):                                  # the ring cut in 2^N equal cells, with exact fractions: what one cell does in one step
    M = 2**N; r = [F(1, 2**min(N, next(k for k in range(1, N+1) if i < M//2 - (M//2 >> k) or k == N))) for i in range(M//2)]; r += r[::-1]
    d = [(r[i-1]-r[i])/(r[i-1]+r[i]) for i in range(M)]
    def paso(R, L): return [(1+d[i])*R[i-1] - d[i]*L[i] for i in range(M)], [d[(i+1) % M]*R[i] + (1-d[(i+1) % M])*L[(i+1) % M] for i in range(M)]
    return M, r, paso
def exacto(N, vueltas):                         # how much of the ant is back after each turn, as a fraction with no rounding
    M, r, paso = celdas(N); R, L = [F(int(i == 0)) for i in range(M)], [F(0)]*M; g = [F(1)]
    for _ in range(vueltas):
        for _ in range(M): R, L = paso(R, L)
        g.append(R[0])
    return g
def giro(N):                                    # one whole turn of the net as a square table; lengths squared are energy
    r = am.ancho(N); a = np.roll(r, 1); t, d = 2*np.sqrt(a*r)/(a+r), (a-r)/(a+r); i = np.arange(C2); S = np.zeros((2*C2, 2*C2)); j = (i-1) % C2
    S[C2+i, C2+j] = t; S[C2+i, i] = d; S[j, C2+j] = -d; S[j, i] = t
    for _ in range(int(math.log2(C2))): S = S@S
    return S
def ver(e, N): r = np.sqrt(am.ancho(N)); u, v = e; return np.r_[r*(np.roll(u, -1)-v), r*(np.roll(v, -1)-u)]
def bicho(b): return am.bulto(b, SG), am.bulto(b-1, SG)
def elevar(P, n, x):
    while n:
        if n & 1: x = P@x
        n >>= 1; P = P@P if n else P
    return x
def vuelve():
    g = exacto(3, 24); z1, z2 = F(4097, 6561), F(5921, 6561); T = lambda z: (lambda L: [L.append(2*z*L[-1]-L[-2]) for _ in range(23)] and L)([F(1), z]); A, B = T(z1), T(z2)
    print("tres pisos: su formula es igual a la cuenta con fracciones en las vueltas 0 a 24:", all(x == F(3001, 6160)+F(27, 154)*a+F(27, 80)*b for x, a, b in zip(g, A, B)), "; vuelta 14:", 100*float(g[14]**2))
    print("cuatro pisos, fracciones: vuelta 1", exacto(4, 1)[1], "; vuelta 93:", 100*float(exacto(4, 93)[93]**2))
    for N, ns in ((3, (1, 14, 2215, 83491)), (4, (1, 93, 664929))):
        P = giro(N); h = bicho(128); a = ver(h, N); a /= (a@a)**.5; e = h
        for _ in range(C2): e = am.paso(*e, N), e[0]
        b = ver(e, N)/(ver(h, N)@ver(h, N))**.5; print(N, "pisos: la tabla y la red dan lo mismo, diferencia", f"{abs(P@a-b).max():.0e}", "; energia que vuelve %", {n: round(100*float(a@elevar(P, n, a))**2, 6) for n in ns})
        for s in (1, -1):
            x = ver(bicho(64), N) + s*ver(bicho(192), N); x /= (x@x)**.5; print("   dos copias, signo", s, ": parecido tras una vuelta", round(float(x@P@x), 9))
    print("   lo que ella predice:", 593/729-512/6561, 593/729+512/6561)
    M, r, paso = celdas(4); U = np.array([sum(paso([F(int(k == i)) for i in range(M)], [F(int(k == i+M)) for i in range(M)]), []) for k in range(2*M)], float).T; w = np.sqrt(np.array(r+r, float)); U = U*w[:, None]/w; P = np.linalg.matrix_power(U, M)
    z, Q = np.linalg.eigh((P+P.T)/2); n = np.arange(1, 10**6+1); s = sum(q*q*np.cos(n*(math.acos(c) if c < 1-1e-9 else 0)) for c, q in zip(z, Q[0]))**2; print("cuatro pisos: mejor hasta 150", s[:150].argmax()+1, "; hasta un millon", s.argmax()+1, 100*s.max())
def modos(N, tope=100., dx=.02):                # many floors: notes and weights, with the size of each note added floor by floor
    def sube(w, imp, norma=False):
        u, f = (0*w, w/2) if imp else (1+0*w, 0*w); B = 0*w
        for l, r in am.pisos(N):
            b = f/(r*w); t = w*l; c, s = np.cos(t), np.sin(t)
            if norma: B = B + 2*r*((u*u+b*b)*l/2 + (u*u-b*b)*np.sin(2*t)/(4*w) + u*b*s*s/w)
            u, f = u*c+b*s, r*w*(b*c-u*s)
        return B if norma else (u if imp else f)
    o = []
    for imp in (False, True):
        x = np.arange(.0013, tope, dx); y = sube(x, imp); k = np.where(y[:-1]*y[1:] < 0)[0]; a, b, p = x[k], x[k+1], y[k]
        for _ in range(60): c = (a+b)/2; m = sube(c, imp)*p > 0; a, b = np.where(m, c, a), np.where(m, b, c)
        sg = SG*math.pi/am.C; o.append((a, a*a*np.exp(-(sg*a)**2)/sube(a, imp, True)))
    w, p = np.hstack(o); return w, p/p.sum()
def cadena():
    q, p2 = .81**.5, .19; I = np.eye(2*C2)
    for N in (2, 3, 4, 6, 10):
        P = giro(N); a = ver(bicho(128), N); a /= (a@a)**.5; o = []
        for f in (.01, .05):
            g = (1-f)**.5; H = q*I - p2*g*P@np.linalg.inv(I-q*g*P); x = a
            for k in range(2, 101):
                x = H@x
                if k in (8, 100): o.append(round(100*float(x@x), 3))
        print(N, "pisos, con la red: 8a y 100a con roce 1 %, 8a y 100a con 5 %:", o, flush=True)
    for N in (10, 40, 160, 320):
        w, p = modos(N); o = []
        for f in (.01, .05): c = q*(1-f)**.5; T = 1-p2*f/((1-c)**2+4*c*np.sin(math.pi*w)**2); o += [round(100*float(p@T**(k-1)), 3) for k in (8, 100)]
        print(N, "pisos, por notas:", o, flush=True)
def piso(T, forma, ciclos=1, ancho=True, n=1024):   # a closed floor whose length goes from 1 to 1/2 and back; cells that know only their neighbours
    # own clock s with dt = L ds: one step is one cell. The tube is as wide as it is long, if asked
    L = lambda t: .75+.25*math.cos(math.pi*t/T); h = 2*math.pi/n; x = np.arange(n)*h; t = 0.; av = lambda t: (lambda a: t + h*L(t+a/2))(h*L(t)); r = L if ancho else (lambda t: 1.)
    v, u = forma(x, -h/2), forma(x, h/2); o = []
    en = lambda: (r(t)/L(t))*(((u-v)**2).sum() + (((np.roll(u, -1)-u+np.roll(v, -1)-v)/2)**2).sum())/h
    E0 = en(); meta = T
    while len(o) < 2*ciclos:
        a = t; t1 = av(t); m = a+(t1-a)/2; lam = r(m)
        w = u + (r(a)*(u-v) + lam*(np.roll(u, 1)+np.roll(u, -1)-2*u))/r(t1); v, u, t = u, w, t1
        if t >= meta: o.append(en()/E0); meta += T
    return o
def movil():
    Y = lambda x, s: sum(2.**-k*np.cos(k*(x-s)) for k in range(1, 17)); H = lambda x, s: np.exp(-((x-math.pi-s)*1024/(2*math.pi)/SG)**2/2)
    for nom, f in (("la onda de Yui", Y), ("la hormiga", H)):
        for T in (.5, 2, 8, 32): print(nom, "; tarda", T, "en achicarse: energia chica y de vuelta", [round(float(z), 5) for z in piso(T, f)], "; con el ancho fijo", [round(float(z), 5) for z in piso(T, f, 1, False)], flush=True)
    for T in (.5, 2):
        z = [piso(T, lambda x, s, a=a: np.cos(x)*math.cos(s+a))[1] for a in np.linspace(0, math.pi, 25)[:-1]]; print("onda parada, segun en que momento la agarra; tarda", T, ": vuelve con", round(float(min(z)), 4), "a", round(float(max(z)), 4))
        print("   muchas idas y vueltas, la onda de Yui:", [round(float(z), 3) for z in piso(T, Y, 12)[1::2]], "\n   la hormiga:", [round(float(z), 3) for z in piso(T, H, 12)[1::2]])
def crece(n, T, m=1000):                       # note n, alone, with no net: how much its energy can grow in each go and return
    A = lambda t: np.array([[0, 1/(.75+.25*math.cos(math.pi*t/T))**2], [-n*n, 0]]); X = np.eye(2); h = 2*T/m
    for i in range(m): t = i*h; a = A(t)@X; b = A(t+h/2)@(X+h/2*a); c = A(t+h/2)@(X+h/2*b); d = A(t+h)@(X+h*c); X = X+h/6*(a+2*b+2*c+d)
    return round(float(max(abs(np.linalg.eigvals(X))))**2, 3)
def hamaca():
    H = lambda x, s: np.exp(-((x-math.pi-s)*1024/(2*math.pi)/SG)**2/2)
    for T in (.5, 1, 2): print("tarda", T, "; crece por ida y vuelta, notas 1 a 6:", [crece(n, T) for n in range(1, 7)])
    print("la hormiga tras 12 idas y vueltas rapidas, con redes de 1024, 2048 y 4096:", [round(float(piso(.5, H, 12, True, n)[-1]), 3) for n in (1024, 2048, 4096)], "; con el ancho fijo", round(float(piso(.5, H, 12, False)[-1]), 4))
if __name__ == '__main__': {'vuelve': vuelve, 'cadena': cadena, 'movil': movil, 'hamaca': hamaca}[sys.argv[1]]()
