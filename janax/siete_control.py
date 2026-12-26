"""Control of siete.jsm: the frames Janax drew against the exact geometry, computed apart in floating point, and every
shadow of the table checked to be a true one. Usage: python siete_control.py <Janax output> <2^k frames a dump> [png prefix]"""
import math, re, struct, sys, zlib
import siete
N, D = 696, 7; OJO = 24; F = round((N/2 - 4)*math.sqrt(OJO*OJO - 7)/math.sqrt(7)); M = siete.matrices(); CADA = int(sys.argv[2])
S = 64; FIN = S*D       # frames a direction takes to unfold; the figure turns 32 a direction meanwhile, and 2 a frame at the end
assert len(M) == FIN+1
for A in M[3*S:]:                               # three perpendicular rows of length 1: a straight shadow of the true figure
    for i in range(3):
        for j in range(3): assert abs(sum(a*b for a, b in zip(A[i], A[j])) - (i == j)) < 1e-9
salto = max(abs(a-b) for A, B in zip(M, M[1:]) for x, y in zip(A, B) for a, b in zip(x, y)); print(f"{len(M)} sombras; el mayor salto entre dos pasos: {salto:.3f} de medio lado")
data = open(sys.argv[1], 'rb').read()
def nubes():
    i = 0
    while (i := data.find(b'NUBE\x03', i)) >= 0:
        w, h = struct.unpack_from('<HH', data, i+24); bits = data[i+28:i+28+w*h//8]; c = i+28+w*h//8; img = bytearray(3*w*h)
        for b, v in enumerate(bits):
            for k in range(8):
                if v >> k & 1: j = 3*(8*b+k); img[j:j+3] = data[c:c+3]; c += 3
        yield img; i = c
rot = lambda u, v, t: (u*math.cos(t)-v*math.sin(t), u*math.sin(t)+v*math.cos(t))
def proyecta(f):
    s = min(f, FIN); dim = -(-s//S); C = [[M[s][r][k] for r in range(3)] for k in range(D)]; a, yaw = (2*math.pi*t/1024 for t in (2*min(512, max(0, f-FIN)), s//(S//32) - 32*D))
    for p, q in ((0, 4), (1, 5), (2, 6)):
        for r in range(3): C[p][r], C[q][r] = rot(C[p][r], C[q][r], a)
    P = []
    for i in range(2**dim):
        x, y, z = (sum(C[k][r]*(1 if i >> k & 1 else -1) for k in range(dim)) for r in range(3)); x, z = rot(x, z, yaw); q = F/(OJO-z); P.append((N/2+x*q, N/2-y*q))
    return dim, P
def png(img, name):
    raw = b''.join(b'\0'+bytes(img[3*N*y:3*N*(y+1)]) for y in range(N)); ch = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d))
    open(name, 'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR', struct.pack('>IIBBBBB', N, N, 8, 2, 0, 0, 0))+ch(b'IDAT', zlib.compress(raw))+ch(b'IEND', b''))
bien = True; n = -1
for n, img in enumerate(nubes()):
    dim, p = proyecta(CADA*n); lit = [any(img[3*j:3*j+3]) for j in range(N*N)]; permitido = bytearray(N*N); faltan = hilos = 0
    def marca(x, y, r):                        # an exact particle: lit within one cell, and only cells around it may be lit
        X, Y = int(x), int(y)
        for yy in range(Y-r, Y+r+1): permitido[N*yy+X-r:N*yy+X+r+1] = b'\1'*(2*r+1)
        return any(lit[N*yy+xx] for yy in range(Y-1, Y+2) for xx in range(X-1, X+2))
    for x, y in p: faltan += not marca(x, y, 3)
    for k in range(dim):
        for i in range(len(p)):
            if not i >> k & 1:
                hilos += 1; (x, y), (u, v) = p[i], p[i | 1 << k]
                for t in range(128): faltan += not marca(x+(u-x)*t/128, y+(v-y)*t/128, 2)
    sobran = sum(l and not q for l, q in zip(lit, permitido)); bien &= not faltan and not sobran
    print(f"cuadro {CADA*n:3d}: dimension {dim}, {len(p)} puntos, {hilos} hilos, {sum(lit)} celdas; faltan {faltan}, sobran {sobran}")
    if len(sys.argv) > 3: png(img, f"{sys.argv[3]}{n}.png")
m = re.search(rb'([0-9a-f]{16}) ([0-9a-f]{16}) ([0-9a-f]{16}) \n', data); print("Janax conto:", *(int(v, 16) for v in m.groups()), "(cuadros, puntos, hilos)")
bien &= n >= (FIN+512)//CADA; print("EXACTO" if bien else "DISTINTO"); sys.exit(not bien)
