"""Two towers that close in a ring. Idea: Nicolas Astorga: the tower is half of the whole, its mirror is the other half; one goes from 0 to
+180, the other from 0 to -180, and the circle closes. Here each floor has half the length of the one before and a closed thread half as wide,
so floor k is a tube of length pi/2^k and radius 1/2^k (the ring has radius 1). The last floor also takes the bit that is left to the tip.
Two ways that share nothing: floor by floor with the exact solution, and a net of cells that only knows its neighbours.
Usage: python anillo_medir.py"""
import math
import numpy as np
def pisos(N): return [(math.pi*2.**-k*(2 if k == N else 1), 2.**-k) for k in range(1, N+1)]
def subir(w, N, u, f, m=0):                     # from the base to the tip: the wave u and what flows, f = radius * slope
    for l, r in pisos(N):
        k2 = w*w - (m/r)**2; k = math.sqrt(abs(k2)) or 1e-12; c, s = (math.cos(k*l), math.sin(k*l)) if k2 > 0 else (math.cosh(k*l), math.sinh(k*l))
        u, f = c*u + s*f/(r*k), (-1 if k2 > 0 else 1)*r*k*s*u + c*f; e = max(abs(u), abs(f)); u, f = u/e, f/e
    return u, f
def notas(N, espejada, m=0, tope=7.):           # the mirror asks: pairs are level at the base and at the tip, mirrored ones are zero at both
    g = lambda w: subir(w, N, 0., 1., m)[0] if espejada else subir(w, N, 1., 0., m)[1]
    x = np.arange(.0503, tope, .001); y = [g(w) for w in x]; o = []
    for a, b, p, q in zip(x, x[1:], y, y[1:]):
        if p*q < 0:
            for _ in range(60): c = (a+b)/2; a, b = (c, b) if g(c)*p > 0 else (a, c)
            o.append(a)
    return np.array(o)
def cruza(w, N):                                # the share that crosses the tip, for a steady wave that comes up floor 1
    M = np.eye(2)
    for l, r in pisos(N)[1:] + pisos(N)[:0:-1]: k = w; M = np.array([[math.cos(k*l), math.sin(k*l)/(r*k)], [-r*k*math.sin(k*l), math.cos(k*l)]])@M
    if N == 1: return 1.
    z = .5*w; a, b, c, d = M.ravel(); return 4/((a+d)**2 + (b*z - c/z)**2)
C = 512                                         # cells of one tower; one instant is one cell, and then the net is exact
def paso(u, v, N):                              # a junction of tubes: each side weighs what its thread is wide
    n = np.roll(u, 1) + np.roll(u, -1) - v
    for k in range(1, N):
        d = C >> k; a, b = C-d, C+d; n[a] = (4*u[a-1] + 2*u[a+1])/3 - v[a]; n[b] = (4*u[b+1] + 2*u[b-1])/3 - v[b]
    return n
def ancho(N): r = np.array([2.**-min(N, k) for k in [next(k for k in range(1, 12) if i < C - (C >> k) or k == 11) for i in range(C)]]); return np.r_[r, r[::-1]]   # of the link i, i+1
def energia(u, v, N): r = ancho(N); e = r*(np.roll(u, -1) - v)**2 + r*(np.roll(v, -1) - u)**2; return e[:C].sum(), e[C:].sum()
def bulto(b, s): i = np.arange(2*C); d = (i-b+C) % (2*C) - C; return np.exp(-(d/s)**2/2)
def pulso(N, s, b=128):                         # a bump sent only towards the tip: how much is in the mirror before anything can come by the base
    u, v = bulto(b, s), bulto(b-1, s)
    for _ in range(int(C-b + C-4*s)): u, v = paso(u, v, N), u
    a, e = energia(u, v, N); return e/(a+e)
def oir(N, b, m=2**13):
    u = bulto(b, 12.); v = paso(u, 0*u, N)/2; o = []
    for _ in range(m): o.append((u[b], u[-b % (2*C)])); u, v = paso(u, v, N), u
    return np.array(o)
def picos(y):
    y = y - y.mean(); f = np.abs(np.fft.rfft(y*np.blackman(len(y)), 4*len(y))); w = 2*np.pi*np.arange(len(f))/(4*len(y))*C/math.pi
    i = np.flatnonzero((f[1:-1] > f[:-2]) & (f[1:-1] >= f[2:]) & (w[1:-1] < 6.5) & (f[1:-1] > .02*f.max())) + 1; return w[i]
if __name__ == '__main__':
    T = lambda x: ' '.join(f'{a:.3f}' for a in x)
    print("giro de los pisos:", [90/2**k for k in range(6)], "... suma de 50:", sum(90/2**k for k in range(50)))
    for N in (1, 2, 3, 4, 6, 8, 10, 30, 100, 1000): print(f"{N:4d} pisos | parejas {T(notas(N, 0, tope=6.5))} | espejadas {T(notas(N, 1, tope=6.5))}")
    print("cruza la punta (%), onda quieta de ritmo .5 1 2 4 8, y un bulto de 12 y de 40 celdas:")
    for N in (1, 2, 3, 4, 6, 8, 10, 30, 100, 1000): print(f"{N:4d} pisos", T(100*cruza(w, N) for w in (.5, 1, 2, 4, 8)), '|', T(100*pulso(N, s) for s in (12, 40)) if N < 11 else '')
    print("por N al cuadrado (ritmo 1):", T(cruza(1, N)*N*N for N in (30, 100, 300, 1000)))
    for N in (1, 3, 10):
        for b in (0, 64, 512):
            y = oir(N, b); e, i = y.sum(1), y[:, 0]-y[:, 1]; p = picos(e); s = 'nada' if np.abs(i).max() < 1e-9 else T(picos(i)); print(f"red, {N} pisos, celda {b}: parejas {T(p)} | espejadas {s}")
    for m in (1, 2): print(f"gira {m} por el hilo, 10 pisos:", T(notas(10, 0, m, 13.)), '|', T(notas(10, 1, m, 13.)))
    print("si el ancho no baja a la mitad sino a otra parte: cruza la punta (%), ritmo 1, con 3 10 30 60 pisos:"); mitad = pisos
    for q in (.3, .4, .5, .55, .6, .7, .85, 1.):
        pisos = lambda N: [(l, .5*q**k) for k, (l, _) in enumerate(mitad(N))]; print(f"{q:.2f}:", T(100*cruza(1, N) for N in (3, 10, 30, 60)))
    pisos = mitad
