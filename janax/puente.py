"""Writes puente.jsm and puente.datos: the bridge between the third and the fourth dimension, on Janax's own screen.

Idea: Nicolas Astorga. Geometry, page and first tests: Yui (ChatGPT, OpenAI), docs of 2026-12-25. This is her bridge
woven for Janax: a cube turns from XYZ to XYW, (x, y, z, 0) -> (x, y, z cos t, z sin t); its green face never moves.
Every space is a set of arrows on the screen, one a direction, and a point is the sum of its arrows; the turn mixes two
arrows and touches no point. The 28 distances are measured by Janax itself, in integers, on the vertices turned in R4.
It makes one voyage, there and back, rests half way (45 degrees), and still it costs nothing.
Usage: python puente.py <out folder> [dump one frame of every 2^k]
"""
import io, math, os, struct, sys
import dimensiones as d
N = d.N; S = N/600                             # Yui's drawing is 600 wide
PASO, MEDIO, FIN = 5, 450, 900                 # tenths of a degree: a step, half way, the end
YAW, TILT = round(.57*1024/(2*math.pi)), round(.31*16384); TILT_MIN, TILT_MAX = round(.08*16384), round(.41*16384)
SIN, GIRO, MARCOS, PUNTOS = 0x1000, 0x3000, 0x6A00, 0x7000
RADIO, ZX, ZY = 120, 278, 668                  # the ZW cut, under the world
GREEN, BLUE, GOLD, VIOLET, WHITE, GRID = (127, 215, 168), (127, 178, 255), (255, 209, 102), (194, 166, 255), (219, 234, 250), (30, 48, 66)
MUNDO, GIRADO, PLANO, CORTE, CORTEG, PIES = range(6)     # the sets of arrows: world, turned world, screen, the cut, turned cut, feet of the cut's point
ONE = 1 << 14
puntos, hilos, bolas = [], [], []              # (set, x, y, z, w); (point, point, 2^h particles, skipped where the count has this bit, order, colour, layer); (point, order, colour)
def P(m, x=0, y=0, z=0, w=0): puntos.append((m, x, y, z, w)); return len(puntos)-1
def H(a, b, h, mask, order, c, capa=1): hilos.append((a, b, h, mask, order, c, capa))
def letra(l, x, y, c, k=16):
    T = {'X': ((0, 0, 1, 1), (1, 0, 0, 1)), 'Y': ((0, 0, .5, .5), (1, 0, .5, .5), (.5, .5, .5, 1)), 'Z': ((0, 0, 1, 0), (1, 0, 0, 1), (0, 1, 1, 1)),
         'W': ((0, 0, .25, 1), (.25, 1, .5, .3), (.5, .3, .75, 1), (.75, 1, 1, 0))}[l]
    for a, b, e, f in T: H(P(PLANO, x+a*k*.8, y+b*k), P(PLANO, x+e*k*.8, y+f*k), 5, 0, 9, c)
def escena():
    for i in range(-4, 5):                     # the floor XY
        H(P(MUNDO, .5+i/4, -.5), P(MUNDO, .5+i/4, 1.5), 8, 0, 1, GRID); H(P(MUNDO, -.5, .5+i/4), P(MUNDO, 1.5, .5+i/4), 8, 0, 1, GRID)
    tenue = lambda c: tuple(round(v*.3) for v in c)
    for i in range(96):                        # the two faces, filled
        t = i/95; H(P(MUNDO, 0, t), P(MUNDO, 1, t), 7, 0, 2, tenue(GREEN)); H(P(GIRADO, 0, t, 1), P(GIRADO, 1, t, 1), 7, 0, 3, tenue(GOLD))
    lados = ((0, 1), (1, 3), (3, 2), (2, 0)); base = [P(MUNDO, i & 1, i >> 1) for i in range(4)]
    for eje, c in (((1, 0), BLUE), ((0, 1), VIOLET)):       # where it starts, and where it ends
        q = [P(MUNDO, i & 1, i >> 1, *eje) for i in range(4)]
        for a, b in lados: H(q[a], q[b], 8, 8, 4, c, 2)
        for i in range(4): H(base[i], q[i], 8, 8, 4, c, 2)
    for i in range(4):                         # the way of each corner: a quarter of a circle in ZW
        q = [P(MUNDO, i & 1, i >> 1, math.cos(t*math.pi/40), math.sin(t*math.pi/40)) for t in range(21)]
        for a, b in zip(q, q[1:]): H(a, b, 4, 6, 5, GOLD, 4)
    alto = [P(GIRADO, i & 1, i >> 1, 1) for i in range(4)]
    for a, b in lados: H(base[a], base[b], 8, 0, 6, GREEN); H(alto[a], alto[b], 8, 0, 8, GOLD)
    for i in range(4): H(base[i], alto[i], 9, 0, 7, WHITE)
    for q in base: bolas.append((q, 10, GREEN))
    for q in alto: bolas.append((q, 10, GOLD))
    o = P(CORTE); punta = P(CORTEG, 0, 0, 1)
    H(o, P(CORTE, 0, 0, 1.18), 8, 0, 1, BLUE); H(o, P(CORTE, 0, 0, 0, 1.12), 8, 0, 1, VIOLET)
    q = [P(CORTE, 0, 0, math.cos(t*math.pi/40), math.sin(t*math.pi/40)) for t in range(21)]
    for a, b in zip(q, q[1:]): H(a, b, 4, 0, 2, VIOLET)
    H(P(PIES, 1), punta, 7, 8, 3, BLUE); H(P(PIES, 0, 1), punta, 7, 8, 3, BLUE); H(o, punta, 8, 0, 8, GOLD)
    bolas.extend(((o, 10, GREEN), (punta, 10, GOLD)))
    for i, l in enumerate("XYZ"): letra(l, 146*S-29+20*i, 58*S-14, BLUE)
    for i, l in enumerate("XYW"): letra(l, 454*S-29+20*i, 58*S-14, VIOLET)
    letra('Z', ZX+RADIO*1.18+9, ZY-8, BLUE); letra('W', ZX-6, ZY-RADIO*1.12-22, VIOLET)
escena()
HILOS = PUNTOS + 40*len(puntos); BOLAS = HILOS + 56*len(hilos); PARES = BOLAS + 16*len(bolas); HEAD = PARES + 24*28; TIT = HEAD + 32; DATEND = TIT + 256
PROJ, VERT = 0x600000, 0x610000                # made while it runs
assert DATEND <= d.FRAME and PROJ + 16*len(puntos) <= VERT and d.OUT + 28 + N*N//8 + 3*N*N <= 0x700000
TITULO = ("Puente 3D-4D · 00.0° · Z 0.0000 · W 0.0000 · error 0.0000000000    [espacio: viaje · 0 a 9: ángulo · flechas: paso a paso · "
          "arrastrar: vista · botón derecho: girar en ZW · E: extremos · T: trayectorias]").encode("latin-1")
assert len(TITULO) < 256
def cifra(antes, n): return TIT + TITULO.index(antes.encode("latin-1")) + len(antes.encode("latin-1")) + n - 1       # the last digit of a number
def datos(dump):
    b = bytearray(DATEND); q = lambda a, v: struct.pack_into('<q', b, a, v)
    q(d.DUMP, dump)
    for i in range(1024): q(SIN + 8*i, round(16384*math.sin(2*math.pi*i/1024)))
    for i in range(FIN+1): q(GIRO + 16*i, round(math.cos(math.radians(i/10))*2**30)); q(GIRO + 16*i + 8, round(math.sin(math.radians(i/10))*2**30))
    marco = lambda m, *v: [q(MARCOS + 80*m + 8*i, round(x*65536)) for i, x in enumerate(v)]
    marco(MUNDO, 0, 0, 0, 0, 0, 0, -121*S, -172*S, 121*S, -172*S); marco(PLANO, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0)
    marco(CORTE, ZX, ZY, 0, 0, 0, 0, RADIO, 0, 0, -RADIO); marco(PIES, ZX, ZY, 0, 0, 0, 0, 0, 0, 0, 0)
    color = lambda order, c: order << 24 | c[0] | c[1] << 8 | c[2] << 16
    for i, (m, *v) in enumerate(puntos):
        q(PUNTOS + 40*i, MARCOS + 80*m)
        for k, x in enumerate(v): q(PUNTOS + 40*i + 8 + 8*k, round(x*ONE))
    for i, (p, r, h, mask, order, c, capa) in enumerate(hilos):
        for k, v in enumerate((PROJ + 16*p, PROJ + 16*r, h, mask, color(order, c), capa, 1 << h)): q(HILOS + 56*i + 8*k, v)
    for i, (p, order, c) in enumerate(bolas): q(BOLAS + 16*i, PROJ + 16*p); q(BOLAS + 16*i + 8, color(order, c))
    n = 0
    for i in range(8):
        for j in range(i): q(PARES + 24*n, VERT + 32*i); q(PARES + 24*n + 8, VERT + 32*j); q(PARES + 24*n + 16, bin(i ^ j).count('1') << 60); n += 1
    h = b'NUBE' + struct.pack('<BfHB', 3, 1/N, 0, 1) + struct.pack('<fiiHH', 1/N, 1-N, 1, N, N); b[HEAD:HEAD+28] = h; b[TIT:TIT+len(TITULO)] = TITULO
    return bytes(b)
d.V = {n: 0x280 + 8*i for i, n in enumerate("ang dir vueltas anda yaw tilt rest lastx lasty frames points threads capas error c s sy cy cnt ptr".split())}
d.HEAD = HEAD; w, K, G, PO, V = d.w, d.K, d.G, d.P, d.V
def pon(n, v): K("j3", v); PO("j3", n)
def tope(r, lo, hi, l):                        # lo <= r <= hi
    K("j14", lo); w(f"jsub j13, {r}, j14"); w(f"jjnn j13, {l}a"); w(f"jor {r}, j14, j14"); w(f"{l}a:"); K("j14", hi); w(f"jsub j13, j14, {r}"); w(f"jjnn j13, {l}b"); w(f"jor {r}, j14, j14"); w(f"{l}b:")
def program():
    w("; Generated by puente.py. Do not edit by hand."); w("include '../escalon0/janax.inc'"); w("jfirst j2, 0700000h"); K("j1", 1)
    for n, v in dict(dir=1, vueltas=2, anda=1, yaw=YAW, tilt=TILT, rest=33, lastx=-1, capas=7).items(): pon(n, v)
    w("vuelta:"); w("jcall pintar")
    w("espera:"); K("j5", -1); G("j3", "anda"); w("jjz j3, e_pide"); G("j5", "rest")       # still: it sleeps until somebody touches it
    w("e_pide:"); K("j6", d.EV); d.req(41, "j6", "j5", "j7"); w(f"jld j5, j2, {d.Q+24}"); PO("j5", "rest")
    w("jjn j7, salir"); w("jjnz j7, evento"); G("j3", "anda"); w("jjz j3, salir")
    pon("rest", 33); G("j3", "ang"); G("j4", "dir"); K("j5", PASO); w("jmul j5, j5, j4"); w("jadd j3, j3, j5")
    K("j6", FIN); w("jsub j5, j3, j6"); w("jjnn j5, a_fin"); w("jjn j3, a_cero"); w("jjz j3, a_cero")
    G("j5", "vueltas"); w("jjnz j5, a_pon"); w("jjn j4, a_pon"); K("j6", MEDIO); w("jsub j5, j3, j6"); w("jjn j5, a_pon"); w("jor j3, j6, j6"); PO("j2", "anda"); w("jjmp a_pon")
    w("a_fin:"); w("jor j3, j6, j6"); K("j4", -1); w("jjmp a_dobla")
    w("a_cero:"); K("j3", 0); K("j4", 1)
    w("a_dobla:"); PO("j4", "dir"); G("j5", "vueltas"); w("jjz j5, a_pon"); w("jsub j5, j5, j1"); PO("j5", "vueltas")
    w("a_pon:"); PO("j3", "ang"); w("jjmp vuelta")
    w("evento:"); w(f"jld j3, j2, {d.EV}"); w(f"jld j4, j2, {d.EV+8}"); w(f"jld j5, j2, {d.EV+16}"); w(f"jld j6, j2, {d.EV+24}")
    for t, l in ((5, "salir"), (1, "mueve"), (2, "baja"), (4, "tecla")): K("j7", t); w("jsub j7, j7, j3"); w(f"jjz j7, {l}")
    w("jjmp espera")
    w("baja:"); PO("j4", "lastx"); PO("j5", "lasty"); w("jjmp espera")
    w("tecla:")
    for k, l in ((32, "k_viaje"), (37, "k_menos"), (40, "k_menos"), (39, "k_mas"), (38, "k_mas"), (69, "k_ext"), (84, "k_tra")): K("j7", k); w("jsub j7, j7, j6"); w(f"jjz j7, {l}")
    K("j7", 48); w("jsub j3, j6, j7"); w("jjn j3, espera"); K("j7", 10); w("jsub j8, j3, j7"); w("jjn j8, k_num")
    K("j7", 48); w("jsub j3, j3, j7"); w("jjn j3, espera"); K("j7", 10); w("jsub j8, j3, j7"); w("jjnn j8, espera")
    w("k_num:"); K("j7", 100); w("jmul j3, j3, j7"); w("jjmp mano")
    w("k_menos:"); G("j3", "ang"); K("j7", 10); w("jsub j3, j3, j7"); w("jjmp mano")
    w("k_mas:"); G("j3", "ang"); K("j7", 10); w("jadd j3, j3, j7")
    w("mano:"); tope("j3", 0, FIN, "t_ang"); PO("j3", "ang"); PO("j2", "anda"); w("jjmp vuelta")       # by hand, the voyage stops
    w("k_viaje:"); G("j3", "anda"); w("jxor j3, j3, j1"); PO("j3", "anda"); w("jjz j3, espera"); PO("j1", "dir"); pon("vueltas", 2); pon("rest", 33); w("jjmp espera")
    for l, bit in (("k_ext", 2), ("k_tra", 4)): w(l+":"); G("j3", "capas"); K("j4", bit); w("jxor j3, j3, j4"); PO("j3", "capas"); w("jjmp vuelta")
    w("mueve:"); w("jjz j6, espera"); w("jjn j4, espera"); G("j7", "lastx"); G("j8", "lasty"); PO("j4", "lastx"); PO("j5", "lasty")
    w("jjn j7, espera"); w("jsub j7, j4, j7"); w("jsub j8, j5, j8"); K("j9", 2); w("jand j9, j6, j9"); w("jjnz j9, m_zw")
    G("j9", "yaw"); w("jadd j9, j9, j7"); PO("j9", "yaw"); K("j10", 48); w("jmul j8, j8, j10"); G("j9", "tilt"); w("jadd j9, j9, j8"); tope("j9", TILT_MIN, TILT_MAX, "t_til"); PO("j9", "tilt"); w("jjmp vuelta")
    w("m_zw:"); K("j9", 3); w("jmul j7, j7, j9"); G("j3", "ang"); w("jadd j3, j3, j7"); w("jjmp mano")
    d.salida(("frames", "error", "points", "threads"))
    # ---- one frame ----
    w("pintar:"); G("j3", "ang"); K("j4", 4); w("jshl j3, j3, j4"); K("j4", GIRO); w("jadd j3, j3, j4"); w("jld j4, j3, 0"); PO("j4", "c"); w("jld j4, j3, 8"); PO("j4", "s")
    w("jcall medir"); w("jcall titular"); w("jcall flechas"); w("jcall proyectar"); w("jcall hilar"); w("jcall puntear"); w("jcall empacar"); w("jor j11, j1, j1"); w(f"jldadd j11, j2, {V['frames']}"); w("jret")
    # the 8 vertices turned in R4 (2^30 = one side) and their 28 distances, squared, against those of the cube at rest
    w("medir:"); K("j3", VERT); K("j5", 1 << 30)
    for i in range(8):
        for k, r in enumerate(("j5" if i & 1 else "j2", "j5" if i & 2 else "j2")): w(f"jst {r}, j3, {32*i+8*k}")
        for k, n in ((2, "c"), (3, "s")):
            if i & 4: G("j4", n); w(f"jst j4, j3, {32*i+8*k}")
            else: w(f"jst j2, j3, {32*i+8*k}")
    K("j3", 28); K("j4", PARES); K("j10", 0)
    w("jwhile j3"); w("jld j5, j4, 0"); w("jld j6, j4, 8"); w("jld j7, j4, 16"); w("jsub j7, j2, j7")
    for k in range(4): w(f"jld j8, j5, {8*k}"); w(f"jld j9, j6, {8*k}"); w("jsub j8, j8, j9"); w("jmul j8, j8, j8"); w("jadd j7, j7, j8")
    w("jjnn j7, me_mas"); w("jsub j7, j2, j7"); w("me_mas:"); w("jsub j8, j7, j10"); w("jjn j8, me_no"); w("jor j10, j7, j7"); w("me_no:")
    K("j8", 24); w("jadd j4, j4, j8"); w("jsub j3, j3, j1"); w("jwend"); PO("j10", "error"); w("jret")
    # the title: degrees, Z, W, and the largest difference found, in decimal
    w("titular:"); G("j10", "ang"); K("j9", cifra("4D · 00.", 1)); K("j11", 1); w("jcall cifras"); w("jsub j9, j9, j1"); K("j11", 2); w("jcall cifras")
    for n, a in (("c", "Z "), ("s", "W ")):
        G("j10", n); K("j12", 10000); w("jmul j10, j10, j12"); K("j12", 1 << 29); w("jadd j10, j10, j12"); K("j12", 30); w("jshr j10, j10, j12")
        K("j9", cifra(a, 6)); K("j11", 4); w("jcall cifras"); w("jsub j9, j9, j1"); K("j11", 1); w("jcall cifras")
    G("j10", "error"); K("j12", 24); w("jshr j10, j10, j12"); K("j12", 10**10); w("jmul j10, j10, j12"); K("j12", 36); w("jshr j10, j10, j12")       # an error under 2^-31 fits
    K("j9", cifra("error ", 12)); K("j11", 10); w("jcall cifras")
    K("j5", TIT); K("j6", len(TITULO)); d.req(43, "j5", "j6", "j7"); w("jret")
    w("cifras:"); K("j13", 10); K("j15", 48); w("jwhile j11"); w("jdiv j14, j10, j13"); w("jmul j12, j14, j13"); w("jsub j12, j10, j12"); w("jadd j12, j12, j15"); w("jstb j12, j9, 0"); w("jor j10, j14, j14"); w("jsub j9, j9, j1"); w("jsub j11, j11, j1"); w("jwend"); w("jret")
    # the arrows of this frame: X and Y by the view, Z and W by the turn
    w("flechas:"); K("j3", 1023); K("j5", SIN); G("j6", "yaw"); w("jand j7, j6, j3"); w("jldx j10, j5, j7"); K("j4", 256); w("jadd j6, j6, j4"); w("jand j7, j6, j3"); w("jldx j11, j5, j7")
    K("j12", round(158*S*65536)); K("j0", 14); G("j13", "tilt"); w("jmul j10, j10, j12"); w("jsar j10, j10, j0"); w("jmul j11, j11, j12"); w("jsar j11, j11, j0")
    w("jmul j8, j10, j13"); w("jsar j8, j8, j0"); w("jmul j9, j11, j13"); w("jsar j9, j9, j0"); w("jsub j10, j2, j10")      # X = (j11, j8), Y = (j10, j9)
    K("j4", MARCOS); K("j5", MARCOS + 80)
    for r, k in (("j11", 2), ("j8", 3), ("j10", 4), ("j9", 5)): w(f"jst {r}, j4, {8*k}"); w(f"jst {r}, j5, {8*k}")
    for a, b, o, k in (("j11", "j10", 300, 0), ("j8", "j9", 344, 1)):
        w(f"jadd j6, {a}, {b}"); w("jsar j6, j6, j1"); K("j7", round(o*S*65536)); w("jsub j6, j7, j6"); w(f"jst j6, j4, {8*k}"); w(f"jst j6, j5, {8*k}")
    G("j10", "c"); G("j11", "s"); K("j0", 30)
    for a, b in ((MUNDO, GIRADO), (CORTE, CORTEG)):       # Z -> Z c + W s, W -> W c - Z s
        K("j4", MARCOS + 80*a); K("j5", MARCOS + 80*b)
        if a == CORTE:
            for k in range(2): w(f"jld j6, j4, {8*k}"); w(f"jst j6, j5, {8*k}")
        for k in range(2):
            w(f"jld j6, j4, {48+8*k}"); w(f"jld j7, j4, {64+8*k}")
            w("jmul j8, j6, j10"); w("jmul j9, j7, j11"); w("jadd j8, j8, j9"); w("jsar j8, j8, j0"); w(f"jst j8, j5, {48+8*k}")
            w("jmul j8, j7, j10"); w("jmul j9, j6, j11"); w("jsub j8, j8, j9"); w("jsar j8, j8, j0"); w(f"jst j8, j5, {64+8*k}")
    K("j5", MARCOS + 80*PIES)
    for k in range(2):                         # j4 is the cut: its Z arrow as long as Z, its W arrow as long as W
        for r, src, dst in (("j10", 48, 16), ("j11", 64, 32)): w(f"jld j6, j4, {src+8*k}"); w(f"jmul j6, j6, {r}"); w("jsar j6, j6, j0"); w(f"jst j6, j5, {dst+8*k}")
    w("jret")
    w("proyectar:"); K("j3", len(puntos)); K("j4", PUNTOS); K("j15", PROJ); K("j0", 14); K("j14", 22)
    w("jwhile j3"); w("jld j5, j4, 0"); w("jld j6, j5, 0"); w("jshl j6, j6, j0"); w("jld j7, j5, 8"); w("jshl j7, j7, j0")
    for k in range(4): w(f"jld j8, j4, {8+8*k}"); w(f"jld j9, j5, {16+16*k}"); w("jmul j9, j9, j8"); w("jadd j6, j6, j9"); w(f"jld j9, j5, {24+16*k}"); w("jmul j9, j9, j8"); w("jadd j7, j7, j9")
    w("jsar j6, j6, j14"); w("jsar j7, j7, j14"); w("jst j6, j15, 0"); w("jst j7, j15, 8"); K("j9", 40); w("jadd j4, j4, j9"); K("j9", 16); w("jadd j15, j15, j9"); w("jsub j3, j3, j1"); w("jwend"); w("jret")
    # the threads: 2^h particles each, two cells wide; the higher order stays on top
    w("hilar:"); PO("j2", "threads"); pon("cnt", len(hilos)); pon("ptr", HILOS)
    w("hilo:"); G("j4", "ptr"); w("jld j5, j4, 40"); G("j6", "capas"); w("jand j5, j5, j6"); w("jjz j5, h_otro")
    w("jld j5, j4, 0"); w("jld j6, j4, 8"); w("jld j0, j4, 16"); w("jld j8, j5, 0"); w("jld j11, j6, 0"); w("jsub j11, j11, j8"); w("jshl j8, j8, j0"); w("jld j9, j5, 8"); w("jld j12, j6, 8"); w("jsub j12, j12, j9"); w("jshl j9, j9, j0")
    K("j7", 8); w("jadd j0, j0, j7"); w("jld j15, j4, 24"); w("jld j10, j4, 32"); w("jld j3, j4, 48"); K("j13", 3); K("j14", d.FRAME)
    w("jwhile j3"); w("jand j4, j3, j15"); w("jjnz j4, h_salta")
    w("jshr j5, j9, j0"); K("j6", N); w("jmul j5, j5, j6"); w("jshr j6, j8, j0"); w("jadd j5, j5, j6"); w("jshl j5, j5, j13"); w("jadd j5, j5, j14")
    for i, off in enumerate((0, 8, 8*N, 8*N+8)): w(f"jld j7, j5, {off}"); w("jsub j7, j7, j10"); w(f"jjnn j7, z{i}"); w(f"jst j10, j5, {off}"); w(f"z{i}:")
    w("h_salta:"); w("jadd j8, j8, j11"); w("jadd j9, j9, j12"); w("jsub j3, j3, j1"); w("jwend"); w("jor j3, j1, j1"); w(f"jldadd j3, j2, {V['threads']}")
    w("h_otro:"); K("j3", 56); w(f"jldadd j3, j2, {V['ptr']}"); G("j3", "cnt"); w("jsub j3, j3, j1"); PO("j3", "cnt"); w("jjnz j3, hilo"); w("jret")
    w("puntear:"); K("j3", len(bolas)); PO("j3", "points"); K("j4", BOLAS); K("j0", 8); K("j10", 8*N)      # the corners, seven cells wide
    w("jwhile j3"); w("jld j8, j4, 0"); w("jld j6, j4, 8"); w("jld j5, j8, 8"); w("jshr j5, j5, j0"); K("j7", N); w("jmul j5, j5, j7"); w("jld j7, j8, 0"); w("jshr j7, j7, j0"); w("jadd j5, j5, j7"); K("j7", 3); w("jshl j5, j5, j7"); K("j7", d.FRAME - 8*(3*N+3)); w("jadd j5, j5, j7"); K("j9", 7)
    w("jwhile j9")
    for i in range(7): w(f"jst j6, j5, {8*i}")
    w("jadd j5, j5, j10"); w("jsub j9, j9, j1"); w("jwend"); K("j7", 16); w("jadd j4, j4, j7"); w("jsub j3, j3, j1"); w("jwend"); w("jret")
    d.empacar_sin_estela()
if __name__ == "__main__":
    program(); here = os.path.dirname(os.path.abspath(__file__))
    io.open(os.path.join(here, "puente.jsm"), "w", newline="\n").write("\n".join(d.o) + "\n")
    io.open(os.path.join(sys.argv[1], "puente.datos"), "wb").write(datos(int(sys.argv[2]) if len(sys.argv) > 2 else 0))
    print(len(puntos), "puntos,", len(hilos), "hilos,", len(bolas), "esquinas;", hex(DATEND))
