"""Control of dimensiones.jsm: the frames Janax drew against the exact geometry, computed apart in floating point.
Usage: python dimensiones_control.py <Janax output, dumped every 2^k frames> [png prefix] [2^k]"""
import math, struct, sys, zlib, re
N, S = 696, 5
F = round((N/2 - 4)*math.sqrt(7*7 - 7.2)/2.6833)
CADA = int(sys.argv[3]) if len(sys.argv) > 3 else 32
data = open(sys.argv[1], 'rb').read()
def nubes():
    i = 0
    while (i := data.find(b'NUBE\x03', i)) >= 0:
        w, h = struct.unpack_from('<HH', data, i+24); bits = data[i+28:i+28+w*h//8]; c = i+28+w*h//8; img = bytearray(3*w*h)
        for b, v in enumerate(bits):
            for k in range(8):
                if v >> k & 1: j = 3*(8*b+k); img[j:j+3] = data[c:c+3]; c += 3
        yield img; i = c
P = 64                                   # frames a dimension takes to unfold
def estado(f):                            # frame f of the opening: 32 turns a dimension, then 2 a frame
    s = min(f, 4*P); return s, 100 + s//(P//32), 71, 2*min(256, max(0, f-4*P))
def proyecta(s, yaw, pitch, a):
    e = [min(P, max(0, s-P*k))/(2*P) for k in range(4)]; rot = lambda u, v, t: (u*math.cos(t)-v*math.sin(t), u*math.sin(t)+v*math.cos(t))
    A, Y, H = (2*math.pi*t/1024 for t in (a, yaw, pitch)); r = []
    for i in range(S**-(-s//P)):
        x, y, z, v = ((i//S**k % S - 2)*e[k] for k in range(4)); x, v = rot(x, v, A); m = 3/(3-v); x, y, z = x*m, y*m, z*m
        x, z = rot(x, z, Y); y, z = rot(y, z, H); q = F/(7-z); r.append((N/2+x*q, N/2-y*q))
    return r
def png(img, name):
    raw = b''.join(b'\0'+bytes(img[3*N*y:3*N*(y+1)]) for y in range(N)); ch = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d))
    open(name, 'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR', struct.pack('>IIBBBBB', N, N, 8, 2, 0, 0, 0))+ch(b'IDAT', zlib.compress(raw))+ch(b'IEND', b''))
bien = True
for n, img in enumerate(nubes()):
    s, yaw, pitch, a = estado(CADA*n); p = proyecta(s, yaw, pitch, a); lit = [any(img[3*j:3*j+3]) for j in range(N*N)]; permitido = bytearray(N*N); faltan = hilos = 0
    def marca(x, y, r):                   # an exact particle: lit within one cell, and only cells around it may be lit
        X, Y = int(x), int(y)
        for yy in range(Y-r, Y+r+1):
            for xx in range(X-r, X+r+1): permitido[N*yy+xx] = 1
        return any(lit[N*yy+xx] for yy in range(Y-1, Y+2) for xx in range(X-1, X+2))
    for x, y in p: faltan += not marca(x, y, 3)
    for k in range(-(-s//P)):
        for i in range(len(p)):
            if i//S**k % S < S-1:
                hilos += 1; (x, y), (u, v) = p[i], p[i+S**k]
                for t in range(32): faltan += not marca(x+(u-x)*t/32, y+(v-y)*t/32, 2)
    sobran = sum(l and not q for l, q in zip(lit, permitido)); bien &= not faltan and not sobran
    print(f"cuadro {CADA*n:3d}: dimension {-(-s//P)}, {len(p)} puntos, {hilos} hilos, {sum(lit)} celdas; faltan {faltan}, sobran {sobran}")
    if len(sys.argv) > 2: png(img, f"{sys.argv[2]}{n}.png")
m = re.search(rb'([0-9a-f]{16}) ([0-9a-f]{16}) ([0-9a-f]{16}) \n', data); print("Janax conto:", *(int(v, 16) for v in m.groups()), "(cuadros, puntos, hilos)")
print("EXACTO" if bien else "DISTINTO"); sys.exit(not bien)
