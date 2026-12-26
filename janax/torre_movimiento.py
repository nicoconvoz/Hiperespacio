"""The tower pushed by something that moves. Idea: Nicolas Astorga. Reduced model and formulas: Yui. Here everything is done again with other
code (nothing of hers is run), and then what she left pending: the mesh of cells, and the whole tower instead of three amplitudes.
Usage: python torre_movimiento.py reducido | circulacion | torre | signos"""
import sys
import numpy as np
from torre_calladas import golpe, N, H as PASO
C = (-49/18, 3/2, -3/20, 1/90)
def ajuste(t, y, w):                            # the part of y that follows cos(wt), and the part a quarter of a turn away
    a, b = np.linalg.lstsq(np.c_[np.cos(w*t), -np.sin(w*t)], y, rcond=None)[0]; return complex(a, b)
def D(a, x, g): return 1/(a - x*x + 2j*g*x)
def yui(q, v, g): w = np.sqrt(q); return (D(1, w+v, g) + D(1, w-v, g))/2 + D(4, w, g)
def ceros(v): r = np.sqrt(9 + 62*v*v - 7*v**4); return (7+v*v-r)/4, (7+v*v+r)/4
def reducido():
    casos = [(q, v) for v in (0, .3, -.3, .5, -.5) for q in (2, 2.5, 3)] + [(q, .5) for q in ceros(.5)]; q, v = np.array(casos).T; w = np.sqrt(q); g = .04
    print("formula sin perdidas contra la reducida a un denominador:", max(abs((2*a*a-(7+b*b)*a+(1-b*b)*(5-b*b))/((4-a)*((1-a-b*b)**2-4*a*b*b)) - yui(a, b, 0).real) for a, b in casos[:15]))
    for dt in (.04, .02, .01):
        n = round(400/dt); a = np.zeros((3, len(q))); b = a.copy(); k = np.array([1, 1, 4])[:, None]; s = np.empty((n, len(q))); J = np.zeros(len(q)); c = 0
        for i in range(n):
            t = i*dt; e = np.array([np.cos(v*t), np.sin(v*t), np.ones(len(q))]); s[i] = (b*e).sum(0); z = (2*b - (1-g*dt)*a + dt*dt*(e*np.cos(w*t) - k*b))/(1+g*dt)
            if t >= 300: d = (z-a)/(2*dt); J += b[0]*d[1] - b[1]*d[0]; c += 1
            a, b = b, z
        t = dt*np.arange(n); m = t >= 300; h = np.array([ajuste(t[m], s[m, i], w[i]) for i in range(len(q))]); teo = yui(q, v, g); jt = ((w+v)*abs(D(1, w+v, g))**2 - (w-v)*abs(D(1, w-v, g))**2)/4
        print(f"paso {dt}: peor error contra Yui {abs(h-teo).max():.6f}; giro empujado, peor error {abs(J/c-jt).max():.4f}")
    for i, (a, b) in enumerate(casos): print(f"  q {a:.4f} v {b:+.1f}: respuesta {h[i].real:+.4f} {h[i].imag:+.4f}i ; giro {J[i]/c:+.4f}")
def circulacion():                              # free waves on a ring of cells, one way, the other and both: does the flow stay?
    for k in (32, 64, 128):
        h = 2*np.pi/k; x = h*np.arange(k); dt = h/4; r = []
        for A, B in ((1, 0), (0, 1), (.5**.5, .5**.5), (.9, .3)):
            L = lambda u: (np.roll(u, 1)+np.roll(u, -1)-2*u)/h**2
            u = (A+B)*np.cos(x); v = u + dt*(A-B)*np.sin(x) + dt*dt/2*L(u); s = []
            for i in range(round(100/dt)):
                z = 2*v - u + dt*dt*L(v); ut = (z-u)/(2*dt); ux = (np.roll(v, -1)-np.roll(v, 1))/(2*h); s.append(-np.mean(ut*ux)/np.mean((ut**2+ux**2)/2)); u, v = v, z
            r.append(f"{(A*A-B*B)/(A*A+B*B):+.2f}: entre {min(s):+.5f} y {max(s):+.5f}")
        print(k, "celdas |", " | ".join(r))
def modos():                                    # every way the net can move: its square, how many turns it has on the first thread, how much the bump wakes it
    ks = (N, N//2); p = abs(np.fft.fft2(golpe(ks)))**2/(N*N//2); l = [-(C[0] + 2*sum(C[s]*np.cos(2*np.pi*s*np.arange(k)/k) for s in (1, 2, 3)))/PASO**2 for k in ks]
    n = np.fft.fftfreq(N, 1/N); return (l[0][:, None]+l[1]).ravel(), np.repeat(n, N//2), p.ravel()
def entera(q, v, g, tope=99): e, n, p = modos(); s = (abs(n) <= tope); w = np.sqrt(q); return (p[s]*D(e[s], w+n[s]*v, g)).sum()
def torre():                                    # the whole net of cells, with a bump that moves along the first thread and listens where it is
    ks = (N, N//2); g = .04; f = 2*np.pi*np.fft.fftfreq(N); G = np.fft.fft(golpe(ks), axis=0); dt = .02; peor = 0
    casos = [(2, 0), (2, .3), (2, -.3), (3, .3), (3, .5), (6.24, .3), (10, .1), (14, .2)]; q, v = np.array(casos, float).T; w = np.sqrt(q)
    a = np.zeros((len(q), *ks)); b = a.copy(); n = round(260/dt); s = np.empty((n, len(q))); y = np.exp(-np.minimum(np.arange(N//2), N//2-np.arange(N//2))**2/4.); x = np.arange(N)
    for i in range(n):
        t = i*dt; d = (x - (v*t/PASO)[:, None] + N/2) % N - N/2; F = np.exp(-d*d/4)[:, :, None]*y; s[i] = (F*b).sum((1, 2)); L = 2*C[0]*b
        for r in (1, 2, 3): L += C[r]*(np.roll(b, r, 1)+np.roll(b, -r, 1)+np.roll(b, r, 2)+np.roll(b, -r, 2))
        a, b = b, (2*b - (1-g*dt)*a + dt*dt*(F*np.cos(w*t)[:, None, None] + L/PASO**2))/(1+g*dt)
    t = dt*np.arange(n); m = t >= 170
    for i, (qq, vv) in enumerate(casos): h = ajuste(t[m], s[m, i], w[i]); z = entera(qq, vv, g); print(f"q {qq} v {vv:+.1f}: la red de celdas {h.real:+.3f} {h.imag:+.3f}i ; sumando sus modos {z.real:+.3f} {z.imag:+.3f}i ; diferencia {abs(h-z)/abs(z)*100:.2f} %", flush=True)
def signos():                                   # without losses: notes and silences up to 24, standing still and moving
    e, n, p = modos(); s = p > 1e-9*p.max(); e, n, p = np.sqrt(np.maximum(e[s], 0)), n[s], p[s]
    for v in (0, .1, .2, .3, .5):
        polo = (e+n*v)**2; peso = p*np.where(e > 1e-6, (e+n*v)/np.maximum(e, 1e-9), 1); o = np.argsort(polo); a, b = polo[o], peso[o]; i = np.flatnonzero(np.r_[True, np.diff(a) > 1e-3]); a, b = np.add.reduceat(a*b, i)/np.add.reduceat(b, i), np.add.reduceat(b, i)
        R = lambda z: (b/(a-z)).sum(); k = a < 24.5; c = 0
        for x, y in zip(a[k], a[k][1:]): z = np.linspace(x, y, 4003)[1:-1]; r = np.array([R(u) for u in z]); c += int(((r[:-1] < 0) & (r[1:] >= 0)).sum())
        inv = [z for z in range(1, 25) if abs(a-z).min() > .03 and R(z) < 0]; bien = [z for z in range(1, 25) if abs(a-z).min() > .03 and R(z) > 0]
        print(f"v {v}: {k.sum()} notas, {c} silencios entre ellas, pesos todos positivos: {bool((b > 0).all())}; al reves {inv}; acompanan {bien}; sobre una nota {[z for z in range(1, 25) if z not in inv+bien]}", flush=True)
    for v in (0, .3, .5):                       # Yui's step 4: her silences as turns are added to the first thread, all of the same strength
        for tope in (1, 2, 3, 4):
            z = np.linspace(.01, 3.99, 200001); r = sum(((k-k*v)/k/((k-k*v)**2-z) + (k+k*v)/k/((k+k*v)**2-z))/2 for k in range(1, tope+1)) + 1/(4-z); j = np.flatnonzero((r[:-1] < 0) & (r[1:] >= 0) & (r[1:]-r[:-1] < 1)); print(f"  v {v}, hasta {tope} vueltas en el primer hilo: silencios {np.round(z[j], 3).tolist()}")
if __name__ == '__main__': globals()[sys.argv[1]]()
