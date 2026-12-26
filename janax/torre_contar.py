"""Counting the threads of the tower by ear. Yui foretold it: 21 = 1 + 4 + 16 needs the third thread. Here a wave runs along two, three
and four closed threads, each half the one before, and nobody tells it the formula: is there a note there or not?
Then the arithmetic: which squares of notes each thread adds.   Usage: python torre_contar.py"""
import sys
import numpy as np
N, T = 64, 500.                                 # cells of the first thread; how long it is heard: enough to tell 112 from 113
def lado(k, h):                                 # second derivative on a thread of k cells struck at cell 0: half of it, for the rest mirrors it
    m = k//2 + 1; D = np.zeros((m, m)); c = (-49/18, 3/2, -3/20, 1/90)
    for i in range(m):
        for s in range(-3, 4): j = (i+s) % k; D[i, min(j, k-j)] += c[abs(s)]/h**2
    return D
def escuchar(hilos):
    h = 2*np.pi/N; dt = h/3; ks = [N >> j for j in range(hilos)]; Ds = [lado(k, h) for k in ks]
    d = np.meshgrid(*[np.arange(k//2+1) for k in ks], indexing='ij'); u = np.exp(-sum(x*x for x in d)/4.)
    def cur(u): return sum(np.moveaxis(np.tensordot(D, u, (1, e)), 0, e) for e, D in enumerate(Ds))
    v = u + dt*dt/2*cur(u); o = np.empty(int(T/dt))
    for i in range(len(o)): o[i] = u.flat[0]; u, v = v, 2*v - u + dt*dt*cur(v)
    o -= o.mean(); f = np.abs(np.fft.rfft(o*np.blackman(len(o)), 8*len(o))); w = 2*np.pi*np.arange(len(f))/(8*len(o)*dt)
    return (2/dt*np.sin(w*dt/2))**2, f/f.max()  # the clock goes in steps: its own error is taken away
def nota(q, f, n):                              # the strongest peak at less than a quarter of n, if there is one
    i = np.flatnonzero((f[1:-1] > f[:-2]) & (f[1:-1] > f[2:]) & (np.abs(q[1:-1]-n) < .25)) + 1
    return max(((f[k], q[k]) for k in i), default=(0, 0))
if __name__ == '__main__':
    for hilos in (2, 3, 4):
        q, f = escuchar(hilos); s = []
        for n in (20, 21, 24, 109, 112, 113): a, p = nota(q, f, n); s.append(f"{n}: {'SUENA en %.2f, fuerza %.4f' % (p, a) if a > .002 else 'nada (%.6f)' % a}")
        print(hilos, 'hilos |', ' | '.join(s), flush=True)
    M = 1_000_000; c = np.zeros(M+1, bool); c[0] = True; antes = None
    for j in range(7):                          # every square of a note up to a million
        b = c.copy(); n = 1
        while 4**j*n*n <= M: b[4**j*n*n:] |= c[:M+1-4**j*n*n]; n += 1
        nuevas = np.flatnonzero(b & ~c); print(f"hilo {j+1}: agrega {len(nuevas)} notas hasta un millon; las primeras {nuevas[:6].tolist()}", flush=True); c = b
    par = c[::4]; print("faltan, de resto 1 al dividir por 4:", int((~c[1::4]).sum()), "; multiplos de 4 que faltan y no son 4 veces un numero de resto 3:", int((~np.delete(par, np.s_[3::4])).sum()))
