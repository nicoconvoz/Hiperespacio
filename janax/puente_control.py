"""Control of puente.jsm: the frames Janax drew against Yui's own formulas (project and girar of puente-4d.html), in
floating point. Every particle must be there, and every lit cell must have the colour of something that passes by it.
Usage: python puente_control.py <Janax output> <2^k frames a dump> [png prefix]"""
import math, re, struct, sys, zlib
import puente as p
N = p.N; S = p.S; CADA = int(sys.argv[2]); data = open(sys.argv[1], 'rb').read(); yaw, tilt = 2*math.pi*p.YAW/1024, p.TILT/16384
def girar(v, a): x, y, z, w = v; return x, y, z*math.cos(a)-w*math.sin(a), z*math.sin(a)+w*math.cos(a)
def project(v):
    x, y, z, w = v; x -= .5; y -= .5
    return S*(300+158*(x*math.cos(yaw)-y*math.sin(yaw))+121*(w-z)), S*(344+158*tilt*(x*math.sin(yaw)+y*math.cos(yaw))-172*(z+w))
def lugar(q, a):
    m, *v = q; c, s = math.cos(a), math.sin(a); corte = lambda z, w: (p.ZX+p.RADIO*z, p.ZY-p.RADIO*w)
    if m == p.MUNDO: return project(v)
    if m == p.GIRADO: return project(girar(v, a))
    if m == p.PLANO: return v[0], v[1]
    if m == p.CORTE: return corte(v[2], v[3])
    if m == p.CORTEG: return corte(*girar(v, a)[2:])
    return corte(v[0]*c, v[1]*s)
def angulos():                                 # the voyage: there, back, and half way
    a, l = 0, [0]
    for fin, paso in ((p.FIN, p.PASO), (0, -p.PASO), (p.MEDIO, p.PASO)):
        while a != fin: a += paso; l.append(a)
    return l
def nubes():
    i = 0
    while (i := data.find(b'NUBE\x03', i)) >= 0:
        w, h = struct.unpack_from('<HH', data, i+24); bits = data[i+28:i+28+w*h//8]; c = i+28+w*h//8; img = [None]*(w*h)
        for b, v in enumerate(bits):
            for k in range(8):
                if v >> k & 1: img[8*b+k] = tuple(data[c:c+3]); c += 3
        yield img; i = c
def png(img, name):
    raw = b''.join(b'\0'+b''.join(bytes(c or (0, 0, 0)) for c in img[N*y:N*(y+1)]) for y in range(N)); ch = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d))
    open(name, 'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR', struct.pack('>IIBBBBB', N, N, 8, 2, 0, 0, 0))+ch(b'IDAT', zlib.compress(raw))+ch(b'IEND', b''))
A = angulos(); bien = True; n = -1
for n, img in enumerate(nubes()):
    a = math.radians(A[CADA*n]/10); L = [lugar(q, a) for q in p.puntos]; cerca = {}; faltan = 0
    def marca(x, y, r, c):
        global faltan
        X, Y = int(x), int(y); m = cerca.setdefault(c, bytearray(N*N))
        for yy in range(Y-r, Y+r+1): m[N*yy+X-r:N*yy+X+r+1] = b'\1'*(2*r+1)
        faltan += not any(img[N*yy+xx] for yy in range(Y-1, Y+2) for xx in range(X-1, X+2))
    for i, j, h, mask, order, c, capa in p.hilos:
        (x, y), (u, v) = L[i], L[j]; k = 1 << h
        for t in range(k):
            if not (k-t) & mask: marca(x+(u-x)*t/k, y+(v-y)*t/k, 2, c)
    for i, order, c in p.bolas:
        marca(*L[i], 4, c); x, y = L[i]; faltan += img[N*int(y)+int(x)] not in ((c,) if order > 9 else ()) and all(img[N*int(y)+int(x)] != b[2] for b in p.bolas)
    sobran = sum(c is not None and not (c in cerca and cerca[c][i]) for i, c in enumerate(img)); bien &= not faltan and not sobran
    print(f"cuadro {CADA*n:3d}: {A[CADA*n]/10:4.1f} grados, {sum(c is not None for c in img)} celdas; faltan {faltan}, sobran {sobran}")
    if len(sys.argv) > 3: png(img, f"{sys.argv[3]}{n}.png")
m = re.search(rb'([0-9a-f]{16}) ([0-9a-f]{16}) ([0-9a-f]{16}) ([0-9a-f]{16}) \n', data); f, e, q, h = (int(v, 16) for v in m.groups())
print(f"Janax conto: {f} cuadros, {q} esquinas, {h} hilos; mayor diferencia de las 28 distancias al cuadrado: {e/2**60:.2e}")
bien &= f == len(A) and h == len(p.hilos) and n == (len(A)-1)//CADA and e/2**60 < 4*2**-30; print("EXACTO" if bien else "DISTINTO"); sys.exit(not bien)
