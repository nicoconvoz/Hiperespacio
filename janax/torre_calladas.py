"""The notes that do not sound. Idea: Nicolas Astorga: play them, follow them with the bat, and let none escape. The tower has two closed
threads, the second one half the first. The threads are nets of cells and nobody tells them which notes they have.
Usage: python torre_calladas.py empuje | murcielago | iguales"""
import sys
import numpy as np
from torre_contar import lado
N = 64; H = 2*np.pi/N; TOPE = 24
def golpe(ks): return np.exp(-sum(x*x for x in np.meshgrid(*[np.minimum(np.arange(k), k-np.arange(k)) for k in ks], indexing='ij'))/4.)
def red(ks, h):                                 # the ways a net of closed threads can move by itself, and how much a tap wakes each one
    def anillo(k): c = (-49/18, 3/2, -3/20, 1/90); D = sum(c[abs(s)]*np.roll(np.eye(k), s, 1) for s in range(-3, 4)); return np.linalg.eigh(-D/h**2)
    g = golpe(ks); q = 0
    for e, k in enumerate(ks): l, V = anillo(k); g = np.moveaxis(np.tensordot(V.T, g, (1, e)), 0, e); q = q + l.reshape([-1 if i == e else 1 for i in range(len(ks))])
    q, p = np.broadcast_to(q, g.shape).ravel(), (g**2).ravel(); o = np.argsort(q); q, p = q[o], p[o]; i = np.flatnonzero(np.r_[True, np.diff(q) > .02]); return np.add.reduceat(q*p, i)/np.maximum(np.add.reduceat(p, i), 1e-99), np.add.reduceat(p, i)
def empuje():                                   # pushed without rest at one point, with the rhythm of each note
    ks = (N, N//2); q, p = red(ks, H); s = p > 1e-6*p.max(); q, p = q[s], p[s]; dt = .02; T = 400; res = {}
    for n in range(1, TOPE+1):                  # each way of moving is stepped by itself: it is the same net, seen by parts
        w = 2/dt*np.arcsin(np.sqrt(n)*dt/2); a = np.zeros(len(q)); b = a.copy(); x = []
        for i in range(int(T/dt)): t = i*dt; a, b = b, 2*b - a + dt*dt*(np.sin(w*t)*min(1, t/60)**2 - q*b); x.append(p@b)
        x = np.array(x); t = dt*np.arange(len(x)); f = lambda u, v: 2*np.mean((x*np.sin(w*(t+dt)))[(t >= u) & (t < v)]); amp = lambda u, v: np.abs(x[(t >= u) & (t < v)]).max(); res[n] = amp(330, 400)/amp(90, 160), f(200, 400)
    R = lambda z: (p/(q-z)).sum(); sil = []      # the silences: the rhythms where the pushed point stays still
    for a, b in zip(q, q[1:]):
        if a > TOPE: break
        u, v = a+1e-9, b-1e-9
        for _ in range(80): m = (u+v)/2; u, v = (m, v) if R(m) < 0 else (u, m)
        sil.append((round(a), round(b), round(u, 2)))
    for n, (g, f) in res.items(): print(f"{n:2d}: crece {g:5.2f} veces {'SUENA' if g > 2 else 'callada, ' + ('acompana al empuje' if f > 0 else 'va al reves del empuje')}")
    print("silencios (entre nota y nota):", sil)
def murcielago():                               # the threads and one direction of the third: a wall on the right, open on the left
    q, p = red((N, N//2), H); s = (p > 1e-6*p.max()) & (q < 40); q, p = q[s], p[s]; h = .2; dt = .05; D = 400.; izq = 120.
    x = np.arange(-izq, D, h) + h/2; casa = np.argmin(np.abs(x)); freno = np.clip((-x-20)/100, 0, 1)**2*.6; T = 3300; n = int(T/dt); u = np.zeros((len(q), len(x))); u[:, casa] = 1; v = u.copy(); o = np.empty((n, len(q)), 'f4')
    lam = (dt/h)**2; c = (3/2*lam, -3/20*lam, 1/90*lam); c0 = -49/18*lam - dt*dt*q[:, None]; f1, f2 = 1/(1+freno*dt), 1-freno*dt; e = np.empty((len(q), len(x)+6))
    for i in range(n):
        o[i] = u[:, casa]; e[:, 3:-3] = v; e[:, :3] = 0; e[:, -3:] = v[:, :-4:-1]
        L = c0*v; 
        for k in (1, 2, 3): L += c[k-1]*(e[:, 3-k:len(x)+3-k] + e[:, 3+k:len(x)+3+k])
        u, v = v, (2*v - f2*u + L)*f1
    y = o@p; m = 2**18; Y = np.fft.rfft(y, m); w = 2*np.pi*np.arange(len(Y))/(m*dt); t = dt*np.arange(n); print("notas que tienen los hilos:", np.round(q[q < TOPE+.5], 2).tolist())
    for z in range(1, TOPE+1):                  # the shout: a soft burst of one note, long enough not to be taken for the next one
        w0 = 2/dt*np.arcsin(np.sqrt(z)*dt/2); sg = 2*np.sqrt(z)/.25; t0 = 4*sg; F = np.zeros(m, complex); F[:len(Y)] = Y*np.exp(-((w-w0)*sg)**2/2)*np.exp(-1j*w*t0); env = np.abs(np.fft.ifft(F))[:n]
        pico = env[t < t0+sg].max(); queda = env[np.searchsorted(t, t0+6*sg)]/pico; r = []
        for i in np.flatnonzero((env[1:-1] > env[:-2]) & (env[1:-1] >= env[2:])) + 1:
            if t[i]-t0 > 2*D*.97 and env[i] > .02*pico: r.append(z*(1-min(1, 2*D/(t[i]-t0))**2))
        hay = [round(a) for a in q if a < z-.5]; print(f"{z:2d} {'suena  ' if np.abs(q-z).min() < .1 else 'callada'} queda en casa {100*queda:5.2f} %; ecos {len(r)}: delatan {np.round(r, 1).tolist()} ; hay {hay}", flush=True)
def iguales():                                  # threads all alike, one more each time: where does each note sound for the first time?
    k = 32; h = 2*np.pi/k; casa = {}; dt = h/3; T = 300
    for hilos in (1, 2, 3, 4):
        Ds = lado(k, h).astype('f4'); u = np.exp(-sum(x.astype('f4')**2 for x in np.meshgrid(*[np.arange(k//2+1)]*hilos, indexing='ij'))); 
        def cur(u): return sum(np.moveaxis(np.tensordot(Ds, u, (1, e)), 0, e) for e in range(hilos))
        v = u + dt*dt/2*cur(u); o = np.empty(int(T/dt))
        for i in range(len(o)): o[i] = u.flat[0]; u, v = v, 2*v - u + dt*dt*cur(v)
        o -= o.mean(); f = np.abs(np.fft.rfft(o*np.blackman(len(o)), 8*len(o))); w = (2/dt*np.sin(np.pi*np.arange(len(f))/(8*len(o))))**2
        for z in range(1, TOPE+1):
            j = np.flatnonzero((f[1:-1] > f[:-2]) & (f[1:-1] > f[2:]) & (np.abs(w[1:-1]-z) < .2)) + 1
            if len(j) and f[j].max() > .01*f.max(): casa.setdefault(z, hilos)
        print(hilos, "hilos iguales, suenan por primera vez:", [z for z in casa if casa[z] == hilos], flush=True)
    print("se escaparon:", [z for z in range(1, TOPE+1) if z not in casa])
if __name__ == '__main__': dict(empuje=empuje, murcielago=murcielago, iguales=iguales)[sys.argv[1]]()
