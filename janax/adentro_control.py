"""Control of adentro.jsm: the frames Janax drew against the same view computed apart, in floating point and by brute
force: every plane, every image of every fold, the graph's own distances. Only the colour table is shared.
Usage: python adentro_control.py <Janax output, dumped> [png prefix or -] [frames between dumps]"""
import struct, sys
from collections import deque
import numpy as np
from PIL import Image
import adentro as A
CADA = int(sys.argv[3]) if len(sys.argv) > 3 else 40
L = A.L; data = open(sys.argv[1], 'rb').read(); FARF = L/2
TAB = np.array([[[[[A.color(b, c, m, k, l) for l in range(64)] for k in range(4)] for m in range(16)] for c in range(2)] for b in range(2)], dtype=float)
puertas = {d: 1 for d in A.DOORS}
def distancias(s):                            # breadth first over (x, y, z, sheet, layer), written from the rules of brujula.go
    dist = np.full((L, L, L, 9, 2), 99); dist[s] = 0; q = deque([s])
    while q:
        x, y, z, r, c = u = q.popleft(); d = dist[u] + 1
        up = 5*r % 9 if x <= A.XA else (r+1) % 9 if x >= A.XB+1 else r; dn = 2*r % 9 if x <= A.XA else (r+8) % 9 if x >= A.XB+1 else r
        v = [((x+1) % L, y, z, r, c), ((x-1) % L, y, z, r, c), (x, y, (z+1) % L, r, c), (x, y, (z-1) % L, r, c), (x, (y+1) % L, z, up if y == A.YC else r, c), (x, (y-1) % L, z, dn if y == A.YC+1 else r, c)]
        if (x, y, z) in puertas: v.append((x, y, z, r, 1-c))
        for n in v:
            if dist[n] == 99: dist[n] = d; q.append(n)
    return dist
def mirada(N, p, yaw, pitch, r, c, front, dist):
    a, b = yaw*2*np.pi/4096, pitch*2*np.pi/4096; f = np.array([np.cos(b)*np.cos(a), np.cos(b)*np.sin(a), np.sin(b)]); R = np.array([np.sin(a), -np.cos(a), 0]); U = np.cross(R, f)
    u = (2*np.arange(N)+1-N)/N*A.TAN; d = f + u[None, :, None]*R - u[:, None, None]*U; d /= np.linalg.norm(d, axis=2, keepdims=True)
    T = np.full((N, N), FARF); mat = np.full((N, N), 14); dr = np.zeros((N, N), int); w, rn = A.W/A.Q16, A.RN/A.Q16; near = lambda v: np.abs(v - np.round(v))
    # the cores: every image of every axis, its distance to the ray and where along it
    h2 = d[..., 0]**2 + d[..., 1]**2
    for xc, k in ((5.5, 11), (13.5, 12), (20.5, 13)):
        for m in (-1, 0, 1):
            for n in (-1, 0, 1):
                cx, cy = xc + m*L - p[0], 10.5 + n*L - p[1]; t = (cx*d[..., 0] + cy*d[..., 1])/h2; e = np.abs(cx*d[..., 1] - cy*d[..., 0])/np.sqrt(h2)
                ok = (t > 0) & (t < T) & (e < np.sqrt(A.TUBE2/A.Q16)); T[ok] = t[ok]; mat[ok] = k
    for i in range(3):
        j, k = [q for q in range(3) if q != i]
        for pl in range(-12, 34):
            with np.errstate(all='ignore'): t = (pl - p[i])/d[..., i]
            ok = (t > A.NEAR/A.Q16) & (t < T)
            if not ok.any(): continue
            v, z = near(p[j] + t*d[..., j]), near(p[k] + t*d[..., k]); h = ok & (((v < w)) | (z < w)); T[h] = t[h]
            dr[h] = np.where(v < w, k, j)[h]; mat[h] = np.where(np.where(v < w, z, v) < rn, 9, 0)[h]   # 0: a thread
    mat0 = mat.copy(); hoja = np.full((N, N), r)
    for m in (-1, 0, 1):                      # the cuts met before the hit
        with np.errstate(all='ignore'): t = (10.5 + m*L - p[1])/d[..., 1]
        x = (p[0] + t*d[..., 0] + .5) % L; ok = (t > 0) & (t < T); iz, de, up = x < 6, x >= 14, d[..., 1] > 0
        for q, g in ((ok & iz & up, 5), (ok & iz & ~up, 2)): hoja[q] = hoja[q]*g % 9
        for q, g in ((ok & de & up, 1), (ok & de & ~up, 8)): hoja[q] = (hoja[q]+g) % 9
    capa = np.full((N, N), c); ev = []
    for D in A.DOORS:                         # the folds: the nearest image of each ball
        q = (np.array(D) - p + L/2) % L - L/2; cc = q@q - A.RHO**2
        if cc < 0 or q@q - A.RHO**2 >= FARF**2: continue
        b_ = d@q; s = b_*b_ - cc; ev.append((np.where((s >= 0) & (b_ > 0), b_ - np.sqrt(np.maximum(s, 0)), 1e9), s < .14*A.RHO**2))
    hecho = np.zeros((N, N), bool)
    if ev:
        t = np.stack([e[0] for e in ev]); rim = np.stack([e[1] for e in ev]); o = np.argsort(t, axis=0)[:2]
        for q in o:
            te = np.take_along_axis(t, q[None], 0)[0]; ri = np.take_along_axis(rim, q[None], 0)[0]; ok = ~hecho & (te < T); b_ = ok & ri
            T[b_] = te[b_]; mat[b_] = 10; dr[b_] = 0; hecho |= b_; pasa = ok & ~ri; capa[pasa] ^= 1; hecho |= ~ok
    banco = np.zeros((N, N), int)
    if front >= 0:
        q = (mat == 0) | (mat == 9); s = np.floor((p + T[..., None]*d) % L + .5).astype(int) % L; dd = dist[s[..., 0], s[..., 1], s[..., 2], hoja, capa]
        banco[q & (dd > front)] = 1; mat[q & (dd <= front) & (dd > front-2)] = 15
    m = np.where((mat == 0) & (mat0 == 0), hoja, mat); dr[(mat0 == 14) | ((mat0 > 10) & (mat0 < 14))] = 0
    return TAB[banco, capa, m, dr, np.minimum((T*6).astype(int), 63)], hoja, capa
i = data.find(b'NUBE\x03') - 64; n = 0; peor = 1;   # the SO greets first
dist = None
def viaje():                                  # the voyage walked apart: sheet and layer after each of its frames
    P = A.recorrido(); r, c, d0 = 1, 0, None; q = np.array(P[0][:3])/A.Q16; out = []
    for g in P:
        n = np.array(g[:3])/A.Q16; dy = n[1]-q[1]
        if abs(dy) < L/2 and (q[1] < 10.5) != (n[1] < 10.5):
            x = (n[0]+.5) % L; up = dy > 0
            if x < 6: r = (5 if up else 2)*r % 9
            elif x >= 14: r = (r + (1 if up else 8)) % 9
        e = next((D for D in A.DOORS if (((n - D + L/2) % L - L/2)**2).sum() < A.RHO**2), None)
        if e and e != d0: c ^= 1
        d0 = e; q = n; out.append((r, c))
    return out
V = viaje(); P = A.recorrido()
while i + 64 < len(data) and data[i+64:i+69] == b'NUBE\x03':
    x, y, z, yaw, pitch, r, c, front = struct.unpack_from('<8q', data, i); N = struct.unpack_from('<H', data, i+64+24)[0]; o = i+64+28+N*N//8
    img = np.frombuffer(data, np.uint8, 3*N*N, o).reshape(N, N, 3); p = np.array([x, y, z])/A.Q16
    if front >= 0:                            # where it cried: the last cry of the voyage
        k = max(j for j in range(len(P)) if P[j][5] and j < CADA*n); g = P[k]; s = tuple((v+A.Q16//2)//A.Q16 % L for v in g[:3]); dist = distancias(s + V[k])
    if n: assert (x, y, z, yaw, pitch) == P[CADA*n-1][:5] and (r, c) == V[CADA*n-1], (n, (x, y, z, yaw, pitch, r, c), P[CADA*n-1], V[CADA*n-1])
    ref, hoja, capa = mirada(N, p, yaw, pitch, r, c, front, dist); igual = (np.abs(ref - img).max(axis=2) <= 12); frac = igual.mean(); peor = min(peor, frac)
    # a border may fall on the next cell: wrong only if no neighbour of the exact view has the colour drawn
    cerca = np.zeros((N, N), bool); R = np.pad(ref, ((1, 1), (1, 1), (0, 0)), mode='edge')
    for a in range(3):
        for b in range(3): cerca |= np.abs(R[a:a+N, b:b+N] - img).max(axis=2) <= 12
    print(f"vista {n:2d} N={N} hoja {r or 9} capa {c} grito {front:2d}: iguales {100*frac:.2f} %, a una celda {100*cerca.mean():.3f} %; hojas a la vista {len(np.unique(hoja))}, del otro lado {100*(capa != c).mean():.1f} %")
    if len(sys.argv) > 2 and sys.argv[2] != '-': Image.fromarray(img).resize((696, 696), 0).save(f"{sys.argv[2]}{n}.png")
    i = o + 3*N*N; n += 1
assert n, 'no frame found'
print(f'{n} vistas; la peor, {100*peor:.2f} % iguales')
