"""Out and back in. Idea: Nicolas Astorga: from the outside in and from the inside out, and what joins them. The ant goes out and breaks at
each door; then, at one instant, every leftover turns round where it stands, and all of them walk home. Nobody is told where to go.
Usage: python anillo_ida_vuelta.py vuelta|paciencia|parte"""
import sys
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
import numpy as np
import anillo_medir as am
from anillo_regreso import C2, SG, celdas, ver, bicho
def anda(e, N, n):
    for _ in range(n): e = am.paso(*e, N), e[0]
    return e
def parecido(e, h, N): a, b = ver(e, N), ver(h, N); return 100*float((a@b)**2/((a@a)*(b@b)))
def vuelta():
    for N, n in ((4, 93), (4, 7), (10, 1), (10, 60)):
        h = bicho(128); al = (h[1], h[0]); e = anda(h, N, n*C2); f = anda((e[1], e[0]), N, n*C2); E = lambda x: float(ver(x, N)@ver(x, N))     # to turn round is to swap now and before
        print(N, "pisos,", n, "vueltas: antes de girar se parece", round(parecido(e, h, N), 4), "%; tras volver, mirando al otro lado:", f"{parecido(f, al, N):.10f} %; energia al girar / antes: {E((e[1], e[0]))/E(e):.12f}", flush=True)
    for N, n in ((3, 14), (4, 20)):             # the same with fractions: here equal means equal
        M, r, paso = celdas(N); R, L = [F(int(i == 0)) for i in range(M)], [F(0)]*M
        for _ in range(n*M): R, L = paso(R, L)
        R, L = L, R                             # every leftover turns round where it stands
        for _ in range(n*M): R, L = paso(R, L)
        print(N, "pisos, fracciones,", n, "vueltas: lo que queda (celda, cuanto; las del otro sentido empiezan en ", M, "):", [(i, str(x)) for i, x in enumerate(R+L) if x != 0])
    N, n = 4, 93; h = bicho(128); al = (h[1], h[0]); e = anda(h, N, n*C2); r = np.sqrt(am.ancho(N))
    for g in (.01, .05):
        q = (1-g)**.5; e2 = h
        for _ in range(n): e2 = tuple(q*x for x in anda(e2, N, C2))
        e2 = (e2[1], e2[0])
        for _ in range(n): e2 = tuple(q*x for x in anda(e2, N, C2))
        print("con roce", g, ": forma", f"{parecido(e2, al, N):.8f} %; energia que queda {100*float(ver(e2, N)@ver(e2, N)/(ver(h, N)@ver(h, N))):.4f} %")
    N, n = 10, 60; e = anda(h, N, n*C2); x = ver(e, N)**2; en = x[:C2]+x[C2:]; rng = np.random.default_rng(1)     # and if only some places turn round
    for por in (.5, .8, .95):
        m = np.repeat(rng.random(C2//32) < por, 32); f = (np.where(m, e[1], e[0]), np.where(m, e[0], e[1])); print("diez pisos: si gira lo que lleva el", round(100*en[m].sum()/en.sum(), 1), "% de la energia, vuelve", round(parecido(anda(f, N, n*C2), al, N), 1), "%")
# ---- alone, with patience: which turn is best. The notes with many digits, and a net of whole numbers made short from both ends
def giro_fino(N):
    M, r, paso = celdas(N); K = 2*M; c = []
    for k in range(K): R, L = paso([F(int(k == i)) for i in range(M)], [F(int(k == i+M)) for i in range(M)]); c.append(R+L)
    return [[c[k][i] for k in range(K)] for i in range(K)], M
def por(A, B): BT = list(zip(*B)); return [[sum((a*b for a, b in zip(f, c) if a and b), type(f[0])(0)) for c in BT] for f in A]
def notas(N):                                   # the ant's notes: from its first returns, without anybody's formula
    from anillo_regreso import exacto
    g = exacto(N, 14); n = 7; m = lambda k: g[abs(k)]                                    # returns forward and backward are the same number
    A = [[m(i+j)+m(i-j) for j in range(n)] for i in range(n)]; b = [m(i+n)+m(i-n) for i in range(n)]; A = [f+[x] for f, x in zip(A, b)]
    for i in range(n):
        p = next(k for k in range(i, n) if A[k][i]); A[i], A[p] = A[p], A[i]; q = A[i][i]; A[i] = [x/q for x in A[i]]
        for k in range(n):
            if k != i and A[k][i]: q = A[k][i]; A[k] = [x-q*y for x, y in zip(A[k], A[i])]
    co = [f[-1] for f in A]                     # T7 = sum co_j T_j on the ant's notes
    def T(x):
        t = [D(1), x]; d = [D(0), D(1)]
        for _ in range(n-1): t.append(2*x*t[-1]-t[-2]); d.append(2*t[-2]+2*x*d[-1]-d[-2])
        return t, d
    dd = lambda x: D(x.numerator)/D(x.denominator); co = [dd(x) for x in co]; f = lambda x: (lambda t: (t[0][n]-sum(c*y for c, y in zip(co, t[0])), t[1][n]-sum(c*y for c, y in zip(co, t[1]))))(T(x))
    x = np.linspace(-1, 1.0005, 40002); y = np.array([float(f(D(float(z)))[0]) for z in x]); o = []
    for i in np.where(y[:-1]*y[1:] < 0)[0]:
        z = D(float((x[i]+x[i+1])/2))
        for _ in range(60): a, b = f(z); z -= a/b
        o.append(z)
    return o, g, dd
def cosd(x):
    s = t = D(1); k = 0
    while abs(t) > D(10)**-75: k += 2; t = -t*x*x/(k*(k-1)); s += t
    return s
def pid():
    s = D(0)
    for q, c in ((5, 16), (239, -4)):
        t = D(1)/q; k = 1; sg = 1
        while t > D(10)**-80: s += c*sg*t/k; t /= q*q; k += 2; sg = -sg
    return s
def acosd(z):
    import math; x = D(math.acos(min(1., float(z))))
    if x < D("1e-6"): return D(0)
    for _ in range(8): c = cosd(x); s = cosd(x-PI/2); x += (c-z)/s
    return x
def corta(B, n):                                # makes a net of whole numbers short: swap and subtract, nothing else
    B = [list(f) for f in B]; dot = lambda a, b: sum(x*y for x, y in zip(a, b))
    def gs():
        Q, mu, no = [], [[F(0)]*n for _ in range(n)], []
        for i in range(n):
            v = [F(x) for x in B[i]]
            for j in range(i): mu[i][j] = dot(B[i], Q[j])/no[j]; v = [a-mu[i][j]*b for a, b in zip(v, Q[j])]
            Q.append(v); no.append(dot(v, v))
        return mu, no
    mu, no = gs(); k = 1
    while k < n:
        for j in range(k-1, -1, -1):
            q = round(mu[k][j])
            if q:
                B[k] = [a-q*b for a, b in zip(B[k], B[j])]
                for l in range(j): mu[k][l] -= q*mu[j][l]
                mu[k][j] -= q
        if no[k] >= (F(3, 4)-mu[k][k-1]**2)*no[k-1]: k += 1
        else: B[k], B[k-1] = B[k-1], B[k]; mu, no = gs(); k = max(1, k-1)
    return B
def paciencia():
    global PI
    getcontext().prec = 80; PI = pid(); z, g, dd = notas(4); n = len(z); A = [[z[j]**i for j in range(n)] for i in range(n)]
    tt = lambda i, x: cosd(D(i)*acosd(x)); A = np.array([[float(tt(i, x)) for x in z] for i in range(n)]); p = np.linalg.solve(A, [float(x) for x in g[:n]]); nu = [acosd(x)/(2*PI) for x in z]
    print("notas (vueltas) y pesos:", [(round(float(a), 10), round(float(b), 10)) for a, b in sorted(zip(nu, p))], "suma", round(sum(p), 12))
    v = [(a, b) for a, b in zip(nu, p) if a > 0]; k = len(v); Q = 10**45; mejores = {}
    res = lambda t: (sum(D(float(b))*cosd(2*PI*(lambda y: y-y.to_integral_value())(a*t)) for a, b in zip(nu, p)))**2
    for e in range(3, 32):
        w = [int(Q*float(b)**.5) for _, b in v]; B = [[w[i] if i == j else 0 for j in range(k)]+[0] for i in range(k)] + [[int(a*x) for (a, _), x in zip(v, w)]+[Q//10**e]]
        for f in corta(B, k+1):
            t = abs(f[-1])//(Q//10**e)
            if t: mejores[t] = res(t)
    L, tope = [], D(0)
    for t in sorted(mejores):
        if mejores[t] > tope: tope = mejores[t]; L.append((t, tope))
    for t, x in L:
        if x > D("0.9"): print(f"   vuelta {t}: {100*x:.12f} %")
    U, M = giro_fino(4); U = [[dd(x) for x in f] for f in U]; t = next(t for t, x in L if x > D("0.9999")); P = U          # and again with the whole table
    for _ in range(4): P = por(P, P)
    x = [[D(int(i == 0))] for i in range(2*M)]; m = t
    while m:
        if m & 1: x = por(P, x)
        m >>= 1; P = por(P, P) if m else P
    print("la misma cuenta con la tabla entera, vuelta", t, ":", f"{100*x[0][0]**2:.12f} %")
def parte():                                    # only some places turn round: which ones matter. The rule of the biggest difference is Yui's
    from anillo_regreso import giro
    rng = np.random.default_rng(1); i = np.arange(C2); f = lambda x: np.exp(-((x-128)/SG)**2/2)
    for N, n in ((10, 60), (10, 7), (4, 93)):
        P = np.linalg.matrix_power(giro(N), n); h = np.r_[0*i, f(i-1)-f(i+1)]*np.tile(am.ancho(N)**.5, 2); h /= (h@h)**.5; x = P@h; L, R = x[:C2], x[C2:]
        for sg, giro_ in ((1, "se invierte el movimiento"), (-1, "se invierte la pendiente")):           # two ways of turning round; with every place they are the same
            casa = sg*np.r_[h[C2:], h[:C2]]; d = (R-sg*L)**2
            def vuelve(m): y = np.r_[np.where(m, sg*R, L), np.where(m, sg*L, R)]; return float(casa@(P@y)), 1-float(d[~m].sum())
            def primeros(v): m = np.zeros(C2, bool); m[np.argsort(-v, kind='stable')[:512]] = True; return m
            o = {nom: vuelve(primeros(v)) for nom, v in (("desde la base", -i), ("mas energia", R*R+L*L), ("mas diferencia", d))}; azar = max(vuelve(rng.permutation(C2) < 512)[0] for _ in range(100))
            falta = d.sum()-np.r_[0, np.cumsum(np.sort(d)[::-1])]; assert all(abs(a-b) < 1e-9 for a, b in o.values()) and azar < o["mas diferencia"][0]
            print(N, "pisos,", n, "vueltas,", giro_, "en la mitad:", {k: round(100*a*a, 2) for k, (a, b) in o.items()}, "% ; mejor de 100 sorteos", round(100*azar**2, 2), "; lugares para 90, 99 y 99.9 %:", [int(np.argmax(1-falta >= q**.5)) for q in (.9, .99, .999)], flush=True)
if __name__ == '__main__': {'vuelta': vuelta, 'paciencia': paciencia, 'parte': parte}[sys.argv[1]]()
