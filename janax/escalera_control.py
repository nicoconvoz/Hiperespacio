"""Control of escalera.jsm. First the table: every point marked as covered must have a place of the figure, among those
already swept, that holds it; and at the end of each turn, places at random must not hold any point marked as dark.
Then the frames Janax drew: every lit cell must be explained by something that passes there, and nothing may be missing.
Usage: python escalera_control.py <escalera.datos> <Janax output> <2^k frames a dump> [png prefix]"""
import math, re, struct, sys, zlib
import numpy as np
import escalera as e
N, NP = e.N, e.NP; D = open(sys.argv[1], 'rb').read(); S = open(sys.argv[2], 'rb').read(); CADA = int(sys.argv[3]); bien = True
def testigo(y, Q):                             # n - 1 turns that point the corner at y: how far out of the figure y is left
    n = len(y); G = np.eye(n); ang = [math.atan2(np.linalg.norm(y[j+1:]), y[j]) for j in range(n-2)] + [math.atan2(y[-1], y[-2]) % (2*math.pi)]
    for j, x in enumerate(ang): G = e.giro(n, j, x)@G
    return np.abs(Q@(G.T@y)).max() - 1/math.sqrt(n)
rng = np.random.default_rng(7); LUZ, Y = {}, {}
for i, n in enumerate(e.DIMS):
    w = np.frombuffer(D, '<i2', 8*NP, e.PUNTOS + 16*NP*i).reshape(NP, 8); Y[n] = w[:, :n]/16384; LUZ[n] = np.frombuffer(D, '<u4', 4*NP, e.PUNTOS + 16*NP*i).reshape(NP, 4)[:, 3].astype(int)
    Q, fin, L = e.eje(n), e.tope(n), 1/math.sqrt(n); ini = [next(f for f, v in enumerate(e.VIAJE) if v[:2] == (n, k)) for k in range(n)]
    turno = np.searchsorted(ini, LUZ[n], 'right') - 1; malos = 0; peor = 0
    R = np.eye(n)[None]                        # places at random, one set a turn
    for k in range(n):
        if k:
            a = np.sort(rng.random(4000 if k == 1 else 20000)*fin); base = R[rng.integers(len(R), size=len(a))]; R = np.array([e.giro(n, k-1, x) for x in a])@base
        z = np.abs(np.einsum('pi,mij,kj->pmk', Y[n][turno > k][:400], R[:4000], Q, optimize=True)); malos += int((z.max(2) < L - 1e-3).any(1).sum())
    lejos = np.abs(Y[n][turno == 0]@Q.T).max() - L     # covered at rest, or by an earlier turn: a fine net of its angles must come near
    for k in range(1, n-1):
        h = 2000 if k == 1 else 360; a = np.linspace(0, fin, h); R1 = np.array([e.giro(n, 0, x) for x in a]); y = Y[n][turno == k]; cerca = np.full(len(y), 9.)
        for x in ((0,) if k == 1 else a): z = np.einsum('pi,mij,kj->pmk', y if k == 1 else y@e.giro(n, 1, x), R1, Q, optimize=True); cerca = np.minimum(cerca, np.abs(z).max(2).min(1))
        lejos = max(lejos, cerca.max() - L)
    for p in np.flatnonzero(turno == n-1):     # the last turn: with the corner towards the point, by the angles themselves
        peor = max(peor, testigo(Y[n][p], Q))
    bien &= malos == 0 and peor < 1e-9 and lejos < .01; print(f"dimension {n}: cubierto", *[f"{100*(turno <= k).mean():.1f} %" for k in range(n)], f"; oscuros mal {malos}; afuera a lo sumo {max(lejos, 0):.4f} (red de angulos) y {peor:.1e} (ultimo giro)")
for n in range(2, 11):                         # beyond the screen: n - 1 turns also fill the ball of these dimensions
    x = rng.normal(size=(3000, n)); x /= np.linalg.norm(x, axis=1)[:, None]; x[1500:] *= rng.random((1500, 1))**(1/n); Q = e.eje(n); r = max(testigo(y, Q) for y in x)
    bien &= r < 1e-9; print(f"dimension {n}, {n-1} giros: 3000 puntos, afuera a lo sumo {max(r, 0):.0e}")
def nubes():
    i = 0
    while (i := S.find(b'NUBE\x03', i)) >= 0:
        c = i+28+N*N//8; m = np.unpackbits(np.frombuffer(S, 'u1', N*N//8, i+28), bitorder='little').astype(bool); k = int(m.sum()); g = np.zeros((N*N, 3), 'u1'); g[m] = np.frombuffer(S, 'u1', 3*k, c).reshape(k, 3); yield m.reshape(N, N), g.reshape(N, N, 3); i = c+3*k
def png(img, name):
    raw = b''.join(b'\0'+r.tobytes() for r in img); ch = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d))
    open(name, 'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR', struct.pack('>IIBBBBB', N, N, 8, 2, 0, 0, 0))+ch(b'IDAT', zlib.compress(raw))+ch(b'IEND', b''))
def mancha(xy, r):                             # the cells within r of each place
    m = np.zeros((N, N), bool)
    for a in range(-r, r+1):
        for b in range(-r, r+1): m[np.clip(xy[:, 1].astype(int)+a, 0, N-1), np.clip(xy[:, 0].astype(int)+b, 0, N-1)] = True
    return m
k = -1; mal = []
for k, (m, g) in enumerate(nubes()):
    f = CADA*k; n = e.VIAJE[f][0]; A = e.vista(n, f); W = A@e.postura(f)@e.eje(n).T; casa = lambda q: np.c_[e.C + e.R*q[:, 0], e.C - e.R*q[:, 1]]
    P = casa(Y[n]@A.T); V = casa(np.array(e.esquinas(n))@W.T); hilo = np.concatenate([V[a] + (V[b]-V[a])*np.linspace(0, 1, 600)[:, None] for a, b in e.aristas(n)])
    t = np.linspace(0, 2*math.pi, 5000); aro = np.c_[e.C + (e.R+6)*np.cos(t), e.C + (e.R+6)*np.sin(t)]; luz = LUZ[n] <= f; tur = np.searchsorted([next(i for i, v in enumerate(e.VIAJE) if v[:2] == (n, j)) for j in range(n)], LUZ[n], 'right')-1
    capas = [(e.DARK, P[~luz], 3), (e.RING, aro, 2), (e.WIRE, hilo, 2), (e.CORNER, V, 4)] + [(e.TURNO[j], P[luz & (tur == j)], 3) for j in range(n)]; vale = np.zeros((N, N), bool)
    for c, q, r in capas: vale |= (g == c).all(2) & mancha(q, r)
    sobran = int((m & ~vale).sum()); faltan = sum(int((~m[np.clip(q[:, 1].astype(int), 0, N-1), np.clip(q[:, 0].astype(int), 0, N-1)]).sum()) for q in (P, V))
    if sobran or faltan > 2: mal.append((f, sobran, faltan))
    if len(sys.argv) > 4: png(g, f"{sys.argv[4]}{f:04d}.png")
u = re.search(rb'([0-9a-f]{16}) ([0-9a-f]{16}) ([0-9a-f]{16}) ([0-9a-f]{16}) \n', S); f, l, q, h = (int(v, 16) for v in u.groups())
print(f"{k+1} cuadros comparados, distintos: {mal[:5]}; Janax conto {f} cuadros y {l} de {q} puntos cubiertos al final")
bien &= not mal and f == len(e.VIAJE) and l == q == NP and k == (len(e.VIAJE)-1)//CADA; print("EXACTO" if bien else "DISTINTO"); sys.exit(not bien)
