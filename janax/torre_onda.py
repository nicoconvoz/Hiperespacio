"""What a wave that moves along the threads leaves in the third dimension. A plain wave equation on a net of cells, by finite
differences: nobody tells it the formula. Threads are closed circles; the first is 2 pi long, each one half the one before.
Usage: python torre_onda.py [picture.png]"""
import sys
import numpy as np
def curva(u, h, ejes):                          # second derivative, from two cells to each side
    s = 0
    for e in ejes: s = s + (16*(np.roll(u, 1, e) + np.roll(u, -1, e)) - np.roll(u, 2, e) - np.roll(u, -2, e) - 30*u)/(12*h*h)
    return s
def notas(largos, tope=20, tiempo=260):         # a tap on one point of the threads, heard at that point: the squares of the notes
    n = 64; h = 2*np.pi/n; dt = h/8; u = np.zeros([round(n*x) for x in largos]); d = np.meshgrid(*[np.minimum(np.arange(k), k-np.arange(k)) for k in u.shape], indexing='ij')
    u += np.exp(-sum(x*x for x in d)/4.); ejes = range(u.ndim); v = u + dt*dt/2*curva(u, h, ejes); o = []
    for _ in range(int(tiempo/dt)): o.append(u.flat[0]); u, v = v, 2*v - u + dt*dt*curva(v, h, ejes)
    o = np.array(o); o -= o.mean(); f = np.abs(np.fft.rfft(o*np.blackman(len(o)), 16*len(o))); w = 2*np.pi*np.arange(len(f))/(16*len(o)*dt)
    i = np.flatnonzero((f[1:-1] > f[:-2]) & (f[1:-1] > f[2:]) & (f[1:-1] > .004*f.max())) + 1; q = w[i]**2; return q[(q > .5) & (q < tope+.5)], w, f
def carrera(modos, k=2., dt=.02, T=24.):        # packets that leave together in the third, each one with its turns along the first thread
    hx = .1; nx = 1200; ny = 32; hy = 2*np.pi/ny; x = hx*np.arange(nx); y = hy*np.arange(ny); r = []
    for n in modos:
        g = np.exp(-((x-30)/6)**2)[:, None]; w = np.sqrt(k*k + n*n)
        def cur(u): return curva(u, hx, [0]) + curva(u, hy, [1])
        # it starts as it is and one instant before as a packet that has not arrived yet; both directions of time are only its own two pictures
        fase = k*x[:, None] + n*y[None]; a = g*np.exp(1j*fase); b = np.exp(-((x-30+k/w*dt)/6)**2)[:, None]*np.exp(1j*(fase + w*dt)); c0 = None; t = 0
        while t < T: a, b = 2*a - b + dt*dt*cur(a), a; t += dt
        p = (np.abs(a)**2).sum(1); r.append(((p*x).sum()/p.sum() - 30)/t)
    return np.array(r)
def esperadas(largos, tope=20):
    s = {0}
    for l in largos: a = round(1/l**2); s = {q + a*m*m for q in s for m in range(int((tope/a)**.5)+1) if q + a*m*m <= tope}
    return np.array(sorted(s - {0}))
if __name__ == '__main__':
    todo = {}
    for nombre, largos in (("un hilo", (1,)), ("dos hilos, la mitad", (1, .5)), ("tres hilos, la mitad de la mitad", (1, .5, .25)), ("dos hilos iguales", (1, 1))):
        q, w, f = notas(largos); e = esperadas(largos); todo[nombre] = (w, f); cerca = e[np.abs(q[:, None] - e).argmin(1)]
        print(f"{nombre}: cuadrados de las notas {q.round(2).tolist()}\n   formula {e.tolist()}; faltan {sorted(set(e) - set(cerca))}, sobran {q[np.abs(q-cerca) > .15].round(2).tolist()}, mayor error {np.abs(q-cerca).max():.3f}")
    v = carrera((0, 1, 2, 3)); print("carrera en la tercera, velocidad con 0, 1, 2 y 3 vueltas por el hilo:", v.round(4), "formula:", (2/np.sqrt(4 + np.arange(4)**2)).round(4))
