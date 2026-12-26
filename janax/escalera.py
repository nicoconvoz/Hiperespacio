"""Writes escalera.jsm and escalera.datos: the staircase of turns, on Janax's own screen.

Idea: Nicolas Astorga. In LAGA, his other laboratory, a filled square that turns about its centre covers its whole disc.
Here the cube and the tesseract follow, and each dimension asks for one turn more. The turns come one after another:
the first sweeps the figure, the second sweeps all that the first left, and so on. The first axis points to a corner;
turn k mixes the axes k and k+1, a quarter for the square and half a turn for the others (the figures are symmetrical).
4000 points at random fill each ball: dark until the figure passes over them, then the colour of the turn that reached
them. This file finds when; Janax draws and counts. It makes one voyage and then rests, and costs nothing.
Usage: python escalera.py <out folder> [dump one frame of every 2^k]
"""
import io, math, os, struct, sys
import numpy as np
import dimensiones as d
N, NP, R, C = d.N, 4000, 330, d.N//2
PASOS, PAUSA = 120, 24                         # frames a turn takes, and a rest
DARK, RING, WIRE, CORNER = (74, 36, 48), (70, 98, 122), (150, 170, 190), (255, 255, 255)
TURNO = ((255, 209, 102), (127, 215, 168), (127, 178, 255), (214, 140, 255))      # reached: at rest, by turn 1, 2, 3
DIMS = (2, 3, 4)
def eje(n):                                    # axes by columns; the first one points to a corner of the figure
    A = np.eye(n); A[:, 0] = 1; Q = np.linalg.qr(A)[0]; return Q*np.sign(Q[0, 0])
def giro(n, i, a):
    G = np.eye(n); G[i, i] = G[i+1, i+1] = math.cos(a); G[i, i+1] = -math.sin(a); G[i+1, i] = math.sin(a); return G
def tope(n): return math.pi/2 if n == 2 else math.pi
def quieta(y, Q): return (np.abs(y@Q.T) <= 1/math.sqrt(len(Q)) + 1e-9).all(-1)
def primero(y, Q, fin):                        # the first angle of turn 1 that covers each point, exact: it can only begin where a face is touched
    n = len(Q); L = 1/math.sqrt(n); A = y[:, :1]*Q[:, 0] + y[:, 1:2]*Q[:, 1]; B = y[:, 1:2]*Q[:, 0] - y[:, :1]*Q[:, 1]; D = y[:, 2:]@Q[:, 2:].T
    ro, fa = np.hypot(A, B), np.arctan2(B, A); t = [np.zeros((len(y), 1))]
    for v in (L, -L):
        x = (v-D)/np.maximum(ro, 1e-12); ac = np.arccos(np.clip(x, -1, 1)); ac[np.abs(x) > 1] = np.nan
        t += [(fa+ac) % (2*math.pi), (fa-ac) % (2*math.pi)]
    t = np.concatenate(t, 1); t[~(t <= fin)] = np.nan; c, s = np.cos(t), np.sin(t); ok = ~np.isnan(t)
    for j in range(n): ok &= np.abs(A[:, j:j+1]*c + B[:, j:j+1]*s + D[:, j:j+1]) <= L + 1e-9
    return np.where(ok, t, np.inf).min(1)
def cuando(y, n):                              # (turn, part of it) that reaches each point
    Q, fin = eje(n), tope(n); turno = np.full(len(y), -1); parte = np.zeros(len(y)); turno[quieta(y, Q)] = 0
    falta = np.flatnonzero(turno < 0); t = primero(y[falta], Q, fin); si = t < np.inf; turno[falta[si]] = 1; parte[falta[si]] = t[si]/fin
    for k in range(2, n):
        falta = np.flatnonzero(turno < 0); mejor = np.full(len(falta), np.inf)
        for a in np.linspace(0, fin, PASOS+1)[::-1]:
            z = y[falta]@giro(n, k-1, a); dentro = np.zeros(len(z), bool)
            for b in ((0,) if k == 2 else np.linspace(0, fin, 61)):
                q = np.flatnonzero(~dentro)
                if len(q): dentro[q] = primero(z[q]@giro(n, 1, b) if k == 3 else z[q], Q, fin) < np.inf
            mejor[dentro] = a
        if k == n-1:                           # the last turn: the corner looks at the point, and nothing is left out
            mejor = np.minimum(mejor, np.arctan2(y[falta, n-1], y[falta, n-2]) % fin)
        si = mejor < np.inf; turno[falta[si]] = k; parte[falta[si]] = mejor[si]/fin
    assert (turno >= 0).all(); return turno, parte
def nube(n):                                   # points at random in the ball, along the axes, as Janax will hold them
    g = np.random.default_rng(20261225+n); x = g.normal(size=(NP, n)); x *= (g.random(NP)**(1/n)*.9999/np.linalg.norm(x, axis=1))[:, None]
    return np.round(x*16384)/16384
def viaje():                                   # each frame: (dimension, turn, turns, part of the turn)
    F = []
    for n in DIMS:
        F += [(n, 0, n-1, 0.)]*PAUSA*2
        for k in range(1, n): F += [(n, k, n-1, i/PASOS) for i in range(1, PASOS+1)] + [(n, k, n-1, 1.)]*PAUSA
    return F
VIAJE = viaje()
def vista(n, f):                               # a straight look: two rows, perpendicular and of length 1
    M = np.eye(n)
    if n == 2: return np.array([[0, 1.], [1, 0]])
    if n == 4: M = np.block([[giro(2, 0, f*.0061), np.zeros((2, 2))], [np.zeros((2, 2)), giro(2, 0, f*.0043+.6)]]); M = giro(4, 1, .7+f*.0052)@M
    a, t = f*.0087, .36; E = np.eye(n)
    E[:3, :3] = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]])@np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    return (E@M)[:2]
def postura(f):                                # one place of the swept figure: the turn of now, and the earlier ones coming and going
    n, k, m, p = VIAJE[f]; G = np.eye(n)
    for j in range(1, k): u = f/45*(1+.37*j) % 2; G = giro(n, j-1, tope(n)*min(u, 2-u))@G
    return giro(n, k-1, tope(n)*p)@G if k else G
def cuadro(turno, parte, n):                   # the frame that lights each point
    ini = {k: next(i for i, v in enumerate(VIAJE) if v[:2] == (n, k)) for k in range(n)}
    return [ini[t] if t == 0 else ini[t] + max(0, math.ceil(p*PASOS - 1e-6) - 1) for t, p in zip(turno.tolist(), parte.tolist())]
esquinas = lambda n: [[(1 if i >> k & 1 else -1)/math.sqrt(n) for k in range(n)] for i in range(1 << n)]
aristas = lambda n: [(i, i | 1 << k) for i in range(1 << n) for k in range(n) if not i >> k & 1]
MARCO, FICHA, PUNTOS = 0x1000, 0x800, 0x29000  # a frame: 2 x 4 arrows of the points, 2 x 4 of the figure, dimension, turn, turns, degrees
PROJ, FRAME = 0x500000, 0x70000
ANILLO = PUNTOS + 16*NP*len(DIMS); HILOS = ANILLO + 16*96; HEAD = HILOS + 32*(96*3 + sum(len(aristas(n)) for n in DIMS)); VERTS = HEAD + 32
TIT = VERTS + 32*sum(1 << n for n in DIMS); DATEND = TIT + 256
assert MARCO + 160*len(VIAJE) <= PUNTOS and DATEND <= FRAME and FRAME + 8*N*N <= PROJ < d.OUT and d.OUT + 28 + N*N//8 + 3*N*N <= d.ROOM
TITULO = ("Escalera de giros · dimensión 0 · giro 0 de 0 · 000 grados · cubierto 000.0 %    [espacio: viaje · 2, 3, 4: dimensión · "
          "flechas o arrastrar: adelante y atrás]").encode("latin-1")
assert len(TITULO) < 256
def cifra(antes, n): a = antes.encode("latin-1"); assert TITULO.count(a) == 1, antes; return TIT + TITULO.index(a) + len(a) + n - 1
def datos(dump):
    b = bytearray(DATEND); q = lambda a, v: struct.pack_into('<q', b, a, int(v)); color = lambda o, c: o << 24 | c[0] | c[1] << 8 | c[2] << 16
    q(d.DUMP, dump)
    for f, (n, k, m, p) in enumerate(VIAJE):
        A = vista(n, f); W = A@postura(f)@eje(n).T
        for h, M in enumerate((A, W)):
            for r in range(2):
                for c in range(n): q(MARCO + 160*f + 64*h + 32*r + 8*c, round((R if r == 0 else -R)*65536*M[r, c]))
        for i, v in enumerate((DIMS.index(n), k, m, round(math.degrees(tope(n))*p))): q(MARCO + 160*f + 128 + 8*i, v)
    for i in range(96): a = 2*math.pi*i/96; q(ANILLO + 16*i, round(256*(C+(R+6)*math.cos(a)))); q(ANILLO + 16*i + 8, round(256*(C+(R+6)*math.sin(a))))
    h, v = HILOS, VERTS
    for i, n in enumerate(DIMS):
        y = nube(n); turno, parte = cuando(y, n); luz = cuadro(turno, parte, n)
        for j in range(NP):
            struct.pack_into('<4h', b, PUNTOS + 16*(NP*i+j), *[round(x*16384) for x in y[j]], *[0]*(4-n)); q(PUNTOS + 16*(NP*i+j) + 8, luz[j] << 32 | color(2, TURNO[turno[j]]))
        ini = h
        for j in range(96): struct.pack_into('<4q', b, h, ANILLO + 16*j, ANILLO + 16*((j+1) % 96), 5, color(3, RING)); h += 32
        for a, z in aristas(n): struct.pack_into('<4q', b, h, PROJ + 16*a, PROJ + 16*z, 8, color(4, WIRE)); h += 32
        inicio = next(f for f, u in enumerate(VIAJE) if u[0] == n)
        for j, x in enumerate((PUNTOS + 16*NP*i, ini, (h-ini)//32, v, 1 << n, inicio)): q(FICHA + 64*i + 8*j, x)
        for e in esquinas(n): struct.pack_into('<4q', b, v, *[round(x*16384) for x in e], *[0]*(4-n)); v += 32
    b[HEAD:HEAD+28] = b'NUBE' + struct.pack('<BfHB', 3, 1/N, 0, 1) + struct.pack('<fiiHH', 1/N, 1-N, 1, N, N); b[TIT:TIT+len(TITULO)] = TITULO
    return bytes(b)
d.V = {n: 0x280 + 8*i for i, n in enumerate("f anda rest lastx frames lit points threads cnt ptr marco ficha".split())}
d.HEAD, d.FRAME = HEAD, FRAME; w, K, G, PO, V = d.w, d.K, d.G, d.P, d.V
def pon(n, v): K("j3", v); PO("j3", n)
def program():
    fin = len(VIAJE)-1
    w("; Generated by escalera.py. Do not edit by hand."); w("include '../escalon0/janax.inc'"); w("jfirst j2, 0700000h"); K("j1", 1)
    for n, v in dict(anda=1, rest=33, lastx=-1).items(): pon(n, v)
    w("vuelta:"); w("jcall pintar")
    w("espera:"); K("j5", -1); G("j3", "anda"); w("jjz j3, e_pide"); G("j5", "rest")       # still: it sleeps until somebody touches it
    w("e_pide:"); K("j6", d.EV); d.req(41, "j6", "j5", "j7"); w(f"jld j5, j2, {d.Q+24}"); PO("j5", "rest")
    w("jjn j7, salir"); w("jjnz j7, evento"); G("j3", "anda"); w("jjz j3, salir")
    pon("rest", 33); G("j3", "f"); w("jadd j3, j3, j1"); PO("j3", "f"); K("j4", fin); w("jsub j4, j3, j4"); w("jjn j4, vuelta"); PO("j2", "anda"); w("jjmp vuelta")
    w("evento:"); w(f"jld j3, j2, {d.EV}"); w(f"jld j4, j2, {d.EV+8}"); w(f"jld j6, j2, {d.EV+24}")
    for t, l in ((5, "salir"), (1, "mueve"), (2, "baja"), (4, "tecla")): K("j7", t); w("jsub j7, j7, j3"); w(f"jjz j7, {l}")
    w("jjmp espera"); w("baja:"); PO("j4", "lastx"); w("jjmp espera")
    w("tecla:")
    for k, l in ((32, "k_viaje"), (37, "k_menos"), (40, "k_menos"), (39, "k_mas"), (38, "k_mas")): K("j7", k); w("jsub j7, j7, j6"); w(f"jjz j7, {l}")
    for i, n in enumerate(DIMS):
        for k in (48+n, 96+n): K("j7", k); w("jsub j7, j7, j6"); w(f"jjz j7, k_dim{i}")
    w("jjmp espera")
    for i in range(len(DIMS)): w(f"k_dim{i}:"); w(f"jld j3, j2, {FICHA+64*i+40}"); PO("j3", "f"); PO("j1", "anda"); pon("rest", 33); w("jjmp vuelta")
    w("k_menos:"); K("j3", -4); w("jjmp mano"); w("k_mas:"); K("j3", 4)
    w("mano:"); PO("j2", "anda"); G("j4", "f"); w("jadd j3, j3, j4"); w("jjnn j3, m_si"); K("j3", 0); w("m_si:"); K("j4", fin); w("jsub j5, j4, j3"); w("jjnn j5, m_no"); w("jor j3, j4, j4"); w("m_no:"); PO("j3", "f"); w("jjmp vuelta")
    w("k_viaje:"); G("j3", "anda"); w("jxor j3, j3, j1"); PO("j3", "anda"); w("jjz j3, espera"); pon("rest", 33)
    G("j3", "f"); K("j4", fin); w("jsub j3, j3, j4"); w("jjn j3, espera"); PO("j2", "f"); w("jjmp vuelta")      # at the end: again from the start
    w("mueve:"); w("jjz j6, espera"); w("jjn j4, espera"); G("j7", "lastx"); PO("j4", "lastx"); w("jjn j7, espera"); w("jsub j3, j4, j7"); w("jjz j3, espera"); w("jjmp mano")
    d.salida(("frames", "lit", "points", "threads"))
    # ---- one frame ----
    w("pintar:"); G("j3", "f"); K("j4", 160); w("jmul j3, j3, j4"); K("j4", MARCO); w("jadd j3, j3, j4"); PO("j3", "marco")
    w("jld j4, j3, 128"); K("j5", 6); w("jshl j4, j4, j5"); K("j5", FICHA); w("jadd j4, j4, j5"); PO("j4", "ficha")
    for r in ("nubear", "titular", "esquinar", "hilar", "puntear", "empacar"): w(f"jcall {r}")
    w("jor j11, j1, j1"); w(f"jldadd j11, j2, {V['frames']}"); w("jret")
    # the points: the straight shadow of their four coordinates, dark until their frame comes
    w("nubear:"); G("j4", "ficha"); w("jld j4, j4, 0"); K("j3", NP); PO("j3", "points"); PO("j2", "lit"); K("j0", 48)
    w("jwhile j3"); G("j5", "marco"); w("jld j6, j4, 0"); K("j7", 0); K("j8", 0)
    for k in range(4):                         # the last coordinate first: it is on top of the word
        c = 3-k; w("jsar j9, j6, j0")
        if k < 3: K("j10", 16); w("jshl j6, j6, j10")
        for r, off in (("j7", 0), ("j8", 32)): w(f"jld j10, j5, {off+8*c}"); w("jmul j10, j10, j9"); w(f"jadd {r}, {r}, j10")
    K("j10", 30); w("jsar j7, j7, j10"); w("jsar j8, j8, j10"); K("j10", C); w("jadd j7, j7, j10"); w("jadd j8, j8, j10")
    w("jld j11, j4, 8"); K("j10", 32); w("jshr j12, j11, j10"); w("jshl j11, j11, j10"); w("jshr j11, j11, j10"); G("j13", "f"); w("jsub j13, j13, j12"); w("jjnn j13, n_luz")
    K("j11", 1 << 24 | DARK[0] | DARK[1] << 8 | DARK[2] << 16); w("jjmp n_pinta"); w("n_luz:"); w("jor j13, j1, j1"); w(f"jldadd j13, j2, {V['lit']}")
    w("n_pinta:"); K("j10", N); w("jmul j8, j8, j10"); w("jadd j8, j8, j7"); K("j10", 3); w("jshl j8, j8, j10"); K("j10", FRAME); w("jadd j8, j8, j10")
    for i, off in enumerate(8*(N*a+b) for a in (-1, 0, 1, 2) for b in (-1, 0, 1, 2)): w(f"jld j7, j8, {off}"); w("jsub j7, j7, j11"); w(f"jjnn j7, n{i}"); w(f"jst j11, j8, {off}"); w(f"n{i}:")
    K("j10", 16); w("jadd j4, j4, j10"); w("jsub j3, j3, j1"); w("jwend"); w("jret")
    w("titular:"); G("j5", "marco")
    w("jld j10, j5, 128"); K("j6", DIMS[0]); w("jadd j10, j10, j6"); K("j9", cifra("giros · dimensión ", 1)); K("j11", 1); w("jcall cifras"); G("j5", "marco")
    for off, a, n in ((136, "· giro ", 1), (144, "giro 0 de ", 1), (152, " de 0 · ", 3)): w(f"jld j10, j5, {off}"); K("j9", cifra(a, n)); K("j11", n); w("jcall cifras")
    G("j10", "lit"); K("j6", 1000); w("jmul j10, j10, j6"); K("j6", NP); w("jdiv j10, j10, j6"); K("j9", cifra("cubierto ", 5)); K("j11", 1); w("jcall cifras"); w("jsub j9, j9, j1"); K("j11", 3); w("jcall cifras")
    K("j5", TIT); K("j6", len(TITULO)); d.req(43, "j5", "j6", "j7"); w("jret")
    w("cifras:"); K("j13", 10); K("j15", 48); w("jwhile j11"); w("jdiv j14, j10, j13"); w("jmul j12, j14, j13"); w("jsub j12, j10, j12"); w("jadd j12, j12, j15"); w("jstb j12, j9, 0"); w("jor j10, j14, j14"); w("jsub j9, j9, j1"); w("jsub j11, j11, j1"); w("jwend"); w("jret")
    w("esquinar:"); G("j5", "ficha"); w("jld j3, j5, 32"); w("jld j4, j5, 24"); G("j5", "marco"); K("j15", PROJ); K("j0", 22)
    w("jwhile j3")
    for off, dst in ((64, 0), (96, 8)):
        K("j6", C << 30)
        for k in range(4): w(f"jld j8, j4, {8*k}"); w(f"jld j9, j5, {off+8*k}"); w("jmul j9, j9, j8"); w("jadd j6, j6, j9")
        w("jsar j6, j6, j0"); w(f"jst j6, j15, {dst}")
    K("j9", 32); w("jadd j4, j4, j9"); K("j9", 16); w("jadd j15, j15, j9"); w("jsub j3, j3, j1"); w("jwend"); w("jret")
    w("hilar:"); G("j5", "ficha"); w("jld j3, j5, 16"); PO("j3", "cnt"); PO("j3", "threads"); w("jld j3, j5, 8"); PO("j3", "ptr")
    w("hilo:"); G("j4", "ptr"); w("jld j5, j4, 0"); w("jld j6, j4, 8"); w("jld j0, j4, 16"); w("jld j10, j4, 24")
    w("jld j8, j5, 0"); w("jld j11, j6, 0"); w("jsub j11, j11, j8"); w("jshl j8, j8, j0"); w("jld j9, j5, 8"); w("jld j12, j6, 8"); w("jsub j12, j12, j9"); w("jshl j9, j9, j0")
    w("jshl j3, j1, j0"); K("j7", 8); w("jadd j0, j0, j7"); K("j13", 3); K("j14", FRAME)
    w("jwhile j3"); w("jshr j5, j9, j0"); K("j6", N); w("jmul j5, j5, j6"); w("jshr j6, j8, j0"); w("jadd j5, j5, j6"); w("jshl j5, j5, j13"); w("jadd j5, j5, j14")
    for i, off in enumerate((0, 8, 8*N, 8*N+8)): w(f"jld j7, j5, {off}"); w("jsub j7, j7, j10"); w(f"jjnn j7, z{i}"); w(f"jst j10, j5, {off}"); w(f"z{i}:")
    w("jadd j8, j8, j11"); w("jadd j9, j9, j12"); w("jsub j3, j3, j1"); w("jwend")
    K("j3", 32); w(f"jldadd j3, j2, {V['ptr']}"); G("j3", "cnt"); w("jsub j3, j3, j1"); PO("j3", "cnt"); w("jjnz j3, hilo"); w("jret")
    w("puntear:"); G("j5", "ficha"); w("jld j3, j5, 32"); K("j4", PROJ); K("j0", 8); K("j10", 8*N); K("j11", 5 << 24 | 0xFFFFFF)      # the corners, seven cells wide
    w("jwhile j3"); w("jld j5, j4, 8"); w("jshr j5, j5, j0"); K("j7", N); w("jmul j5, j5, j7"); w("jld j7, j4, 0"); w("jshr j7, j7, j0"); w("jadd j5, j5, j7"); K("j7", 3); w("jshl j5, j5, j7"); K("j7", FRAME - 8*(3*N+3)); w("jadd j5, j5, j7"); K("j9", 7)
    w("jwhile j9")
    for i in range(7): w(f"jst j11, j5, {8*i}")
    w("jadd j5, j5, j10"); w("jsub j9, j9, j1"); w("jwend"); K("j7", 16); w("jadd j4, j4, j7"); w("jsub j3, j3, j1"); w("jwend"); w("jret")
    d.empacar_sin_estela()
if __name__ == "__main__":
    program(); here = os.path.dirname(os.path.abspath(__file__))
    io.open(os.path.join(here, "escalera.jsm"), "w", newline="\n").write("\n".join(d.o) + "\n")
    io.open(os.path.join(sys.argv[1], "escalera.datos"), "wb").write(datos(int(sys.argv[2]) if len(sys.argv) > 2 else 0))
    print(len(VIAJE), "cuadros;", hex(DATEND))
