"""Writes dimensiones.jsm and dimensiones.datos: the dimensions, woven on Janax's own screen.

A point; points in a row are a line; lines, a plane; planes, a body; bodies, the fourth dimension. Five points a
side, joined to their neighbours along each direction, one colour per direction. The figure is turned in four
dimensions, seen in perspective from the fourth and then from the third, and shown as a .nube cloud (request 40).
It redraws only when something changes. Usage: python dimensiones.py <out folder> [dump one frame of every 2^k]
"""
import io, math, os, struct, sys
DIMS = 4                              # siete.py weaves seven with this same loom: it changes these names
HEBRA, THRS = 5, 8000                 # particles a thread (2^5), bytes of thread table a direction
YAW, PITCH = 100, 71
N, SIDE, STEPS = 696, 5, 64           # cells of the screen (the multiple of 8 that fits a 1366x768 desktop), points a side, frames a dimension takes to unfold
FINAL, VUELVE = 256, 2                 # the last turn: frames, and 1024ths of a turn a frame
D4, D3 = 3072, 7168                   # distance of the eye in the 4th and in the 3rd direction (half a side = 1024)
F = round((N/2 - 4)*math.sqrt(7*7 - 7.2)/2.6833)   # the farthest corner (2.6833 half sides, 4D perspective in) touches the border
FRAME, OUT, RASTRO, ROOM = 0x20000, 0x510000, 0x700000, 0xAC0000; LANES = 1 | 1 << 20 | 1 << 40; COLA = 24    # frames until the trail settles
SIN, DIG, THR, SHADE, HEAD, PROJ, TIT = 0x1000, 0x3000, 0x8000, 0x10000, 0x11400, 0x12000, 0x17000
Q, EV = 0x100, 0x200
names = ("s target yaw pitch a b finale rest lastx lasty dimshown frames sa ca sb cb sy cy sp cp e0 e1 e2 e3 "
         "np nt points threads k ptr base cnt cola queda entra mascara altos").split()
V = {n: 0x280 + 8*i for i, n in enumerate(names)}
DUMP, POW, CNT = 0x0, 0x10, 0x40
COL = [(255, 92, 92), (90, 230, 120), (90, 150, 255), (255, 200, 60), (255, 255, 255)]
NOMBRES = ("0: el punto", "1: la línea", "2: el plano", "3: el cuerpo", "4: la cuarta dirección")
GIRO = "la cuarta"
DATEND = TIT + (DIMS+1)*256

def figura(q):                            # the digits of each point: its place along each direction
    for i in range(SIDE**4):
        for k in range(4): q(DIG + 32*i + 8*k, i//SIDE**k % SIDE - SIDE//2)
def datos(dump):
    d = bytearray(DATEND)
    q = lambda a, v: struct.pack_into('<q', d, a, v)
    q(DUMP, dump)
    for i in range(DIMS+1): q(POW + 8*i, SIDE**i); q(CNT + 8*i, 0 if i == 0 else (SIDE-1)*SIDE**(i-1))
    for i in range(1024): q(SIN + 8*i, round(16384*math.sin(2*math.pi*i/1024)))
    figura(q)
    for k in range(DIMS):
        l = [i for i in range(SIDE**DIMS) if i//SIDE**k % SIDE < SIDE-1]
        for j, i in enumerate(l): q(THR + THRS*k + 16*j, 32*i); q(THR + THRS*k + 16*j + 8, 32*(i + SIDE**k))
    far, near = ((F << 20)/(D3 + s*2744)/2048 for s in (1, -1))
    for c in range(DIMS+1):
        for l in range(128):              # nearer is brighter
            t = 0.45 + 0.55*min(1, max(0, (l-far)/(near-far)))
            r, g, b = (round(x*t) for x in COL[c]); q(SHADE + 1024*c + 8*l, r | g << 8 | b << 16)
    h = b'NUBE' + struct.pack('<BfHB', 3, 1/N, 0, 1) + struct.pack('<fiiHH', 1/N, 1-N, 1, N, N)
    assert len(h) == 28; d[HEAD:HEAD+28] = h
    for i, n in enumerate(NOMBRES):
        p, t = SIDE**i, i*(SIDE-1)*SIDE**(i-1) if i else 0
        s = (f"Hiperespacio · dimensión {n} · {p} punto{'s'*(p>1)}, {t} hilos    "
             f"[teclas 0 a {DIMS}: dimensión · arrastrar: girar · botón derecho: girar en {GIRO}]").encode("latin-1")     # the window takes a byte a letter
        assert len(s) < 248; q(TIT + 256*i, len(s)); d[TIT+256*i+8:TIT+256*i+8+len(s)] = s
    return bytes(d)

o = []; w = o.append
def K(r, v):
    if -0x8000 <= v < 0x8000: w(f"jldi {r}, {v}")
    else: K(r, v >> 16); w(f"jshi {r}, {v & 0xFFFF}")
def G(r, n): w(f"jld {r}, j2, {V[n]}")
def P(r, n): w(f"jst {r}, j2, {V[n]}")
def req(kind, a, b, ans):                 # one request; a and b are registers; ans may not be j14
    w(f"jst j1, j2, {Q}"); K("j14", kind); w(f"jst j14, j2, {Q+8}")
    w(f"jst {a}, j2, {Q+16}"); w(f"jst {b}, j2, {Q+24}"); K("j14", Q); w("jsys j14, j14"); w(f"jld {ans}, j2, {Q+32}")
def turn(u, v, s, c):                 # (u, v) -> (u c - v s, u s + v c)
    G("j9", s); G("j10", c); w(f"jmul j11, {u}, j10"); w(f"jmul j12, {v}, j9"); w("jsub j11, j11, j12"); w(f"jmul j12, {u}, j9"); w(f"jmul j13, {v}, j10"); w("jadd j12, j12, j13")
    w(f"jsar {u}, j11, j0"); w(f"jsar {v}, j12, j0")
def desplegar():                          # j3 = the step, j5 = STEPS: both stay
    K("j6", 1024//(SIDE//2)//STEPS)
    for k in range(4):                    # how far each direction is unfolded
        K("j4", STEPS*k); w("jsub j4, j3, j4"); w(f"jjnn j4, x_pos{k}"); K("j4", 0)
        w(f"x_pos{k}:"); w("jsub j7, j4, j5"); w(f"jjn j7, x_ok{k}"); w("jor j4, j5, j5")
        w(f"x_ok{k}:"); w("jmul j4, j4, j6"); P("j4", f"e{k}")
def perspectiva():                        # the 3rd's: j5, j6, j7 -> the cell (24.8) in j5, j6, the scale in j9
    K("j9", D3); w("jsub j9, j9, j7"); K("j10", F << 20); w("jdiv j9, j10, j9"); K("j12", 12); K("j11", N//2 << 8)
    w("jmul j5, j5, j9"); w("jsar j5, j5, j12"); w("jadd j5, j11, j5"); w("jmul j6, j6, j9"); w("jsar j6, j6, j12"); w("jsub j6, j11, j6")
def proyectar():
    # each point: coordinates, two turns with the 4th, its perspective, two turns, the 3rd's perspective
    w("proyectar:"); G("j3", "np"); K("j4", DIG); K("j0", 14)
    w("jwhile j3")
    for r, k in (("j5", 0), ("j6", 1), ("j7", 2), ("j8", 3)): w(f"jld {r}, j4, {8*k}"); G("j9", f"e{k}"); w(f"jmul {r}, {r}, j9")
    turn("j5", "j8", "sa", "ca"); turn("j7", "j8", "sb", "cb")
    K("j9", D4); w("jsub j9, j9, j8"); K("j10", D4 << 14); w("jdiv j9, j10, j9")
    for r in ("j5", "j6", "j7"): w(f"jmul {r}, {r}, j9"); w(f"jsar {r}, {r}, j0")
    turn("j5", "j7", "sy", "cy"); turn("j6", "j7", "sp", "cp")
    perspectiva()
    K("j10", PROJ-DIG); w("jadd j10, j10, j4"); w("jst j5, j10, 0"); w("jst j6, j10, 8"); w("jst j9, j10, 16")
    K("j9", 32); w("jadd j4, j4, j9"); w("jsub j3, j3, j1"); w("jwend"); w("jret")
def salida(cuentas):                      # the way out: what was counted in the last frame, in hexadecimal
    w("salir:")
    K("j9", 0x400)
    for n in cuentas: G("j10", n); w("jcall hexa")
    K("j10", 10); w("jstb j10, j9, 0"); w("jadd j9, j9, j1"); K("j3", 0x400); w("jsub j4, j9, j3"); req(1, "j3", "j4", "j5"); w("jhalt")
    w("mal:"); K("j0", 0xBAD); w("jhalt")
    w("hexa:"); K("j11", 16); K("j12", 60); K("j15", 4)
    w("jwhile j11"); w("jshr j13, j10, j12"); w("jshl j10, j10, j15"); K("j14", 10); w("jsub j14, j13, j14"); w("jjn j14, h_cifra"); K("j14", 39); w("jadd j13, j13, j14")
    w("h_cifra:"); K("j14", 48); w("jadd j13, j13, j14"); w("jstb j13, j9, 0"); w("jadd j9, j9, j1"); w("jsub j11, j11, j1"); w("jwend")
    K("j13", 32); w("jstb j13, j9, 0"); w("jadd j9, j9, j1"); w("jret")
def empacar_sin_estela():                 # for the windows that move little (escalera, puente): the picture as a .nube cloud; every cell read is left empty for the next frame
    w("empacar:"); K("j3", OUT); K("j4", HEAD)
    for i in range(4): w(f"jld j5, j4, {8*i}"); w(f"jst j5, j3, {8*i}")
    K("j4", 28); w("jadd j4, j3, j4"); K("j5", OUT + 28 + N*N//8); K("j6", FRAME); K("j7", N*N//8); K("j9", 8); K("j10", 16); K("j11", 64)
    w("jwhile j7"); K("j8", 0)
    for i in range(8):
        w(f"jld j12, j6, {8*i}"); w(f"jjz j12, c{i}"); w(f"jst j2, j6, {8*i}"); K("j13", 1 << i); w("jor j8, j8, j13")
        w("jstb j12, j5, 0"); w("jshr j12, j12, j9"); w("jstb j12, j5, 1"); w("jshr j12, j12, j9"); w("jstb j12, j5, 2"); K("j13", 3); w("jadd j5, j5, j13"); w(f"c{i}:")
    w("jstb j8, j4, 0"); w("jadd j4, j4, j1"); w("jadd j6, j6, j11"); w("jsub j7, j7, j1"); w("jwend")
    w("jsub j5, j5, j3"); req(40, "j3", "j5", "j7"); w("jjn j7, mal")
    w(f"jld j7, j2, {DUMP}"); w("jjz j7, e_fin"); w("jsub j7, j7, j1"); G("j8", "frames"); w("jand j7, j7, j8"); w("jjnz j7, e_fin"); req(1, "j3", "j5", "j7")
    w("e_fin:"); w("jret")
def empacar():                            # the picture as a .nube cloud; every cell read is left empty for the next frame
    # the trail: a cell goes a quarter of the way to its new colour each frame, so a thread that sweeps by does not flash at any speed
    # (destellos.py). Its three colours go in one word, 8.8 each, 20 bits apart. A dumped frame has no trail: it is compared with the exact one
    w("empacar:"); K("j3", OUT); K("j4", HEAD)
    for i in range(4): w(f"jld j5, j4, {8*i}"); w(f"jst j5, j3, {8*i}")
    K("j4", 28); w("jadd j4, j3, j4"); K("j5", OUT + 28 + N*N//8); K("j6", FRAME); K("j7", N*N//8); K("j9", 8); K("j11", 64); K("j0", RASTRO)
    for n, v in dict(queda=3, entra=1, mascara=0xFFFF*LANES, altos=0xFF00*LANES).items(): K("j12", v); P("j12", n)
    w(f"jld j12, j2, {DUMP}"); w("jjz j12, con_estela"); P("j2", "queda"); K("j12", 4); P("j12", "entra"); w("con_estela:")
    w("jwhile j7"); K("j8", 0)
    for i in range(8):
        w(f"jld j12, j6, {8*i}"); w(f"jld j13, j0, {8*i}"); w("jor j14, j12, j13"); w(f"jjz j14, c{i}"); w(f"jst j2, j6, {8*i}")
        K("j14", 0xFF); w("jand j15, j12, j14")
        for m, s in ((0xFF00, 12), (0xFF0000, 24)): K("j14", m); w("jand j10, j12, j14"); K("j14", s); w("jshl j10, j10, j14"); w("jor j15, j15, j10")
        w("jshl j15, j15, j9"); G("j14", "entra"); w("jmul j15, j15, j14"); G("j14", "queda"); w("jmul j13, j13, j14"); w("jadd j13, j13, j15"); K("j14", 2); w("jshr j13, j13, j14")
        G("j14", "mascara"); w("jand j13, j13, j14"); w(f"jst j13, j0, {8*i}"); G("j14", "altos"); w("jand j14, j13, j14"); w(f"jjz j14, c{i}")
        K("j14", 1 << i); w("jor j8, j8, j14"); K("j14", 20); w("jshr j12, j13, j9"); w("jstb j12, j5, 0"); w("jshr j12, j12, j14"); w("jstb j12, j5, 1"); w("jshr j12, j12, j14"); w("jstb j12, j5, 2")
        K("j14", 3); w("jadd j5, j5, j14"); w(f"c{i}:")
    w("jstb j8, j4, 0"); w("jadd j4, j4, j1"); w("jadd j6, j6, j11"); w("jadd j0, j0, j11"); w("jsub j7, j7, j1"); w("jwend")
    w("jsub j5, j5, j3"); req(40, "j3", "j5", "j7"); w("jjn j7, mal")
    w(f"jld j7, j2, {DUMP}"); w("jjz j7, e_fin"); w("jsub j7, j7, j1"); G("j8", "frames"); w("jand j7, j7, j8"); w("jjnz j7, e_fin"); req(1, "j3", "j5", "j7")
    w("e_fin:"); w("jret")
def program():
    w("; Generated by dimensiones.py. Do not edit by hand."); w("include '../escalon0/janax.inc'")
    w(f"jfirst j2, 0{ROOM:X}h"); K("j1", 1)
    for n, v in dict(target=DIMS*STEPS, yaw=YAW, pitch=PITCH, finale=FINAL, rest=33, dimshown=-1, lastx=-1).items(): K("j3", v); P("j3", n)
    w("vuelta:"); w("jcall pintar")
    w("espera:")                          # how long: a frame while it moves, for ever when still
    G("j3", "s"); G("j4", "target"); w("jsub j3, j3, j4"); G("j4", "finale"); w("jor j3, j3, j4"); G("j4", "cola"); w("jor j3, j3, j4")
    K("j5", -1); w("jjz j3, e_pide"); G("j5", "rest")
    w("e_pide:"); K("j6", EV); req(41, "j6", "j5", "j7"); w(f"jld j5, j2, {Q+24}"); P("j5", "rest")
    w("jjn j7, salir"); w("jjnz j7, evento"); w("jjz j3, salir")
    K("j5", 33); P("j5", "rest")          # time is up: one step further
    G("j3", "s"); G("j4", "target"); w("jsub j4, j4, j3"); w("jjz j4, a_final"); w("jjn j4, a_baja")
    w("jadd j3, j3, j1"); P("j3", "s"); w("jjmp a_giro")
    w("a_baja:"); w("jsub j3, j3, j1"); P("j3", "s")
    w("a_giro:")
    if STEPS > 32: G("j3", "s"); K("j4", STEPS//32 - 1); w("jand j3, j3, j4"); w("jjnz j3, movio")    # 32 turns a dimension, however slow it unfolds
    G("j3", "yaw"); w("jadd j3, j3, j1"); P("j3", "yaw")
    w("movio:"); K("j3", COLA); P("j3", "cola"); w("jjmp vuelta")       # still, a few frames more and it sleeps
    w("a_final:"); G("j3", "finale"); w("jjz j3, a_cola"); w("jsub j3, j3, j1"); P("j3", "finale"); G("j3", "a"); K("j4", VUELVE); w("jadd j3, j3, j4"); P("j3", "a"); w("jjmp movio")
    w("a_cola:"); G("j3", "cola"); w("jsub j3, j3, j1"); P("j3", "cola"); w("jjmp vuelta")
    w("evento:"); w(f"jld j3, j2, {EV}"); w(f"jld j4, j2, {EV+8}"); w(f"jld j5, j2, {EV+16}"); w(f"jld j6, j2, {EV+24}")
    for t, l in ((5, "salir"), (1, "mueve"), (2, "baja"), (4, "tecla")): K("j7", t); w("jsub j7, j7, j3"); w(f"jjz j7, {l}")
    w("jjmp espera")
    w("baja:"); P("j4", "lastx"); P("j5", "lasty"); P("j2", "finale"); w("jjmp espera")
    w("tecla:"); K("j7", 48); w("jsub j3, j6, j7"); w("jjn j3, espera"); K("j7", DIMS+1); w("jsub j8, j3, j7"); w("jjn j8, t_si")
    K("j7", 48); w("jsub j3, j3, j7"); w("jjn j3, espera"); K("j7", DIMS+1); w("jsub j8, j3, j7"); w("jjnn j8, espera")
    w("t_si:"); K("j7", STEPS); w("jmul j3, j3, j7"); P("j3", "target"); P("j2", "finale"); K("j5", 33); P("j5", "rest"); w("jjmp espera")
    w("mueve:"); w("jjz j6, espera"); w("jjn j4, espera"); G("j7", "lastx"); G("j8", "lasty"); P("j4", "lastx"); P("j5", "lasty")
    w("jjn j7, espera"); w("jsub j7, j4, j7"); w("jsub j8, j5, j8")
    K("j9", 2); w("jand j9, j6, j9"); w("jjnz j9, m_cuarta")
    G("j9", "yaw"); w("jsub j9, j9, j7"); P("j9", "yaw"); G("j9", "pitch"); w("jadd j9, j9, j8"); P("j9", "pitch"); w("jjmp movio")
    w("m_cuarta:"); G("j9", "a"); w("jsub j9, j9, j7"); P("j9", "a"); G("j9", "b"); w("jadd j9, j9, j8"); P("j9", "b"); w("jjmp movio")
    salida(("frames", "points", "threads"))
    # ---- one frame ----
    w("pintar:"); K("j3", 1023); K("j4", 256); K("j5", SIN)
    for ang, s, c in (("a", "sa", "ca"), ("b", "sb", "cb"), ("yaw", "sy", "cy"), ("pitch", "sp", "cp")):
        G("j6", ang); w("jand j7, j6, j3"); w("jldx j7, j5, j7"); P("j7", s); w("jadd j6, j6, j4"); w("jand j7, j6, j3"); w("jldx j7, j5, j7"); P("j7", c)
    G("j3", "s"); K("j5", STEPS)
    desplegar()
    K("j4", STEPS-1); w("jadd j3, j3, j4"); w("jdiv j3, j3, j5"); K("j4", POW); w("jldx j5, j4, j3"); P("j5", "np"); K("j4", CNT); w("jldx j5, j4, j3"); P("j5", "nt")
    P("j3", "k")                          # k: the dimension now
    G("j4", "dimshown"); w("jsub j4, j4, j3"); w("jjz j4, sin_titulo"); P("j3", "dimshown")
    K("j4", 8); w("jshl j5, j3, j4"); K("j6", TIT); w("jadd j5, j5, j6"); w("jld j6, j5, 0"); w("jadd j5, j5, j4"); req(43, "j5", "j6", "j7")
    w("sin_titulo:"); w("jcall proyectar")
    P("j2", "threads"); P("j2", "points"); K("j3", THR); P("j3", "ptr"); K("j3", SHADE); P("j3", "base")
    w("hilos:"); G("j3", "k"); w("jjz j3, puntos"); w("jsub j3, j3, j1"); P("j3", "k"); w("jcall hilar")
    K("j3", THRS); w(f"jldadd j3, j2, {V['ptr']}"); K("j3", 1024); w(f"jldadd j3, j2, {V['base']}"); w("jjmp hilos")
    w("puntos:"); w("jcall puntear"); w("jcall empacar")
    w("jor j11, j1, j1"); w(f"jldadd j11, j2, {V['frames']}"); w("jret")
    proyectar()
    # the threads of one direction: 2^HEBRA particles each, a straight line on the screen too
    w("hilar:"); G("j3", "nt"); P("j3", "cnt")
    w("hilo:"); G("j4", "ptr"); G("j3", "cnt"); G("j5", "nt"); w("jsub j5, j5, j3"); K("j6", 4); w("jshl j5, j5, j6"); w("jadd j4, j4, j5")
    w("jld j5, j4, 0"); w("jld j6, j4, 8"); K("j7", PROJ); w("jadd j5, j5, j7"); w("jadd j6, j6, j7"); K("j0", HEBRA)
    for a, st, off in (("j8", "j11", 0), ("j9", "j12", 8), ("j10", "j13", 16)):
        w(f"jld {a}, j5, {off}"); w(f"jld {st}, j6, {off}"); w(f"jsub {st}, {st}, {a}"); w(f"jshl {a}, {a}, j0")
    G("j15", "base"); K("j3", 1 << HEBRA)
    w("jwhile j3")
    K("j4", 8 + HEBRA); w("jshr j5, j9, j4"); K("j6", N); w("jmul j5, j5, j6"); w("jshr j6, j8, j4"); w("jadd j5, j5, j6"); K("j6", 3); w("jshl j5, j5, j6"); K("j6", FRAME); w("jadd j5, j5, j6")
    w("jshr j6, j10, j0"); K("j4", 11); w("jshr j7, j6, j4"); w("jldx j7, j15, j7"); K("j4", 24); w("jshl j6, j6, j4"); w("jor j6, j6, j7")
    for i, off in enumerate((0, 8, 8*N, 8*N+8)): w(f"jld j7, j5, {off}"); w("jsub j7, j7, j6"); w(f"jjnn j7, z{i}"); w(f"jst j6, j5, {off}"); w(f"z{i}:")
    w("jadd j8, j8, j11"); w("jadd j9, j9, j12"); w("jadd j10, j10, j13"); w("jsub j3, j3, j1"); w("jwend")
    w("jor j3, j1, j1"); w(f"jldadd j3, j2, {V['threads']}")
    G("j3", "cnt"); w("jsub j3, j3, j1"); P("j3", "cnt"); w("jjnz j3, hilo"); w("jret")
    # the points, five cells wide
    w("puntear:"); G("j3", "np"); K("j4", PROJ)
    w("jwhile j3"); w("jld j5, j4, 8"); K("j0", 8); w("jshr j5, j5, j0"); K("j6", N); w("jmul j5, j5, j6"); w("jld j6, j4, 0"); w("jshr j6, j6, j0"); w("jadd j5, j5, j6")
    K("j6", 3); w("jshl j5, j5, j6"); K("j6", FRAME - 8*(2*N+2)); w("jadd j5, j5, j6")
    w("jld j6, j4, 16"); K("j7", 11); w("jshr j7, j6, j7"); K("j8", SHADE + 1024*DIMS); w("jldx j7, j8, j7"); K("j8", 24); w("jshl j6, j6, j8"); w("jor j6, j6, j7"); K("j9", 5); K("j10", 8*N)
    w("jwhile j9")
    for i in range(5): w(f"jld j7, j5, {8*i}"); w("jsub j7, j7, j6"); w(f"jjnn j7, y{i}"); w(f"jst j6, j5, {8*i}"); w(f"y{i}:")
    w("jadd j5, j5, j10"); w("jsub j9, j9, j1"); w("jwend")
    w("jor j7, j1, j1"); w(f"jldadd j7, j2, {V['points']}"); K("j7", 32); w("jadd j4, j4, j7"); w("jsub j3, j3, j1"); w("jwend"); w("jret")
    empacar()
if __name__ == "__main__":
    program(); s = "\n".join(l for l in o) + "\n"
    here = os.path.dirname(os.path.abspath(__file__))
    io.open(os.path.join(here, "dimensiones.jsm"), "w", newline="\n").write(s)
    io.open(os.path.join(sys.argv[1], "dimensiones.datos"), "wb").write(datos(int(sys.argv[2]) if len(sys.argv) > 2 else 0))
