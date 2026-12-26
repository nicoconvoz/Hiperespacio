"""Yui's two answers about the ring of the two towers, done again by other ways. Idea of the ring: Nicolas Astorga. Proofs: Yui.
Her constants come here from the wave that is calm at the tip, walked back to the base; her frequencies that cross whole are sent along
a net of cells with an open end on each side, where the wave that comes, the one that returns and the one that crosses are apart.
Usage: python anillo_yui.py cuentas | red | numeros"""
import math, sys
import numpy as np
import anillo_medir as am
def calma(w, desde=1, N=45):                    # the wave that is worth 1 at the tip and carries nothing there, seen at the start of floor `desde`
    u, f, area = 1., 0., 0.
    for l, r in am.pisos(N)[:desde-1:-1] + am.pisos(N)[desde-1:desde]:
        x = (np.arange(2000)+.5)*l/2000; area += r*((u*np.cos(w*x) + f*np.sin(w*x)/(r*w))**2).mean()*l
        c, s = math.cos(w*l), math.sin(w*l); u, f = c*u + s*f/(r*w), -r*w*s*u + c*f
    return u, -f, area                          # the slope is turned: it was walked from the tip to the base
def cuentas():
    print("c(w) de c/N^2:", {w: round((w/2)**2/(math.pi*(f*f + (w/2)**2*u*u))**2, 6) for w in (.5, 1, 2, 4) for u, f, _ in [calma(w, 2)]})
    o = []
    for i, w in enumerate(am.notas(40, 1, tope=6.5)):      # her K: one over the area under the calm wave
        a, b = w-.06, w
        for _ in range(60): c = (a+b)/2; a, b = (c, b) if calma(c)[0]*calma(w-.06)[0] > 0 else (a, c)
        o.append((round(a, 6), round(1/(2*math.pi*a*calma(a)[2]), 5)))
    print("espejadas, limite y K:", o)
    print("pasan enteras, peor caso de N 3 a 12 y k 1 a 9:", max(abs(am.cruza(k*2.**(N-2), N)-1) for N in range(3, 13) for k in range(1, 10)))
    print("correr 2^(N-1) no cambia nada, peor caso:", max(abs(am.cruza(m*2.**(N-1)+d, N) - am.cruza(d, N)) for N in range(2, 12) for m in (1, 2, 5) for d in (.07, .3, 1.1)))
    print("T a x/N, x = 2/pi:", {N: round(am.cruza(2/math.pi/N, N), 5) for N in (6, 10, 100, 900)}, "; limite x = .2:", round(1/(1+(math.pi*.1)**2), 6), round(am.cruza(.2/900, 900), 6))
    print("paquete finito que se afina con N (%):", {N: round(100*np.mean([am.cruza((i+.5)/400/N**2, N) for i in range(400)]), 4) for N in (6, 10, 20, 50, 100)})
    for N in (3, 4, 5, 6): P, E = am.notas(N, 0, tope=2.**(N-2)*2+.5), am.notas(N, 1, tope=2.**(N-2)*2+.5); print(f"{N} pisos: las dos escalas se tocan en", [round(float(p), 4) for p in P if abs(E-p).min() < 1e-6])
def puerto(N, ws, amps, C=512, T=260., q=.5):   # the mean is taken over eight whole turns of rhythm 1, which hold whole turns of every whole rhythm;
    # the net: floor 1 goes on for ever to both sides, so nothing comes back from outside
    h = math.pi/C; L = [C//2**k for k in range(2, N)] + [2*C//2**N]*(N > 1); r = [.5*q**k for k in range(1, N)]; L, r = L + L[::-1], r + r[::-1]; a = 8
    n = 2*a + sum(L); ra = np.full(n, .5); i = a
    for l, x in zip(L, r): ra[i:i+l] = x; i += l
    ri, rd = ra[:-1], ra[1:]; u = np.zeros(n+1); v = u.copy(); pasos = int(T/h); ta = T/3; vuelta = 2*C; ent = []; sal = []
    g = lambda t: sum(A*math.sin(w*t) for w, A in zip(ws, amps))*(math.sin(math.pi/2*min(1, max(0, t/ta)))**2)
    for k in range(pasos):
        m = np.empty(n+1); m[1:-1] = 2*(ri*u[:-2] + rd*u[2:])/(ri+rd) - v[1:-1]; m[0] = g((k+1)*h) + u[1] - g((k-1)*h); m[-1] = u[-2]
        if k >= pasos-8*vuelta: ent.append(g((k+1)*h) - g(k*h)); sal.append(m[-1] - u[-1])
        u, v = m, u
    return np.mean(np.square(sal))/np.mean(np.square(ent)), np.mean(np.square(ent))/h**2
def red():
    d = 2/(6*math.pi)
    for N, C, ws, amps in ((6, 512, [16], [1]), (6, 512, [32], [1]), (6, 512, [48], [1]), (6, 512, [16, 32, 48], [1/32, 1/64, 1/128]), (7, 512, [32, 64, 96], [1/64, 1/128, 1/256]), (6, 512, [32+d], [1]), (6, 512, [32-d], [1]), (6, 1024, [32+d], [1]), (6, 512, [1], [1]), (6, 512, [31], [1])):
        t, p = puerto(N, ws, amps, C); print(f"{N} pisos, {C} celdas, ritmos {np.round(ws, 3).tolist()}: cruza {100*t:.3f} %, por la formula {100*am.cruza(ws[0], N) if len(ws) == 1 else 100:.3f} %; potencia que llega {p:.5f}", flush=True)
def numeros(M=2000000):                         # 21 and its family: every m = 1 mod 4 as a^2 + 4 b^2 + 16 c^2, and the form behind the case 1 mod 8
    for nombre, (x, y), resto, mod in (("a2+4b2+16c2", (4, 16), 1, 4), ("a2+16b2+16c2", (16, 16), 1, 8)):
        s = np.zeros(M+1, bool); c = np.arange(int(M**.5)+1)**2; h = np.unique((x*c[:, None] + y*c)[(x*c[:, None] + y*c) <= M])
        for a in c: k = h[h <= M-a]+a; s[k] = True
        m = np.arange(resto, M+1, mod); print(nombre, f"faltan hasta {M}, resto {resto} de {mod}:", m[~s[m]][:5].tolist())
if __name__ == '__main__': dict(cuentas=cuentas, red=red, numeros=numeros)[sys.argv[1]]()
