"""Writes torre.jsm and torre.datos: the tower of dimensions, from 3 to 12, on Janax.

Idea: Nicolas Astorga: the third dimension weaves itself whole; the fourth is woven over all of the third using the fourth
alone, and so on. 6000 points spread evenly over the ball; each one carries its place on nine threads, one a dimension.
Usage: python torre.py <out folder> [last frame] [script of events: frame,kind,x,y,extra;...]
"""
import ast, io, json, math, os, struct, sys
import numpy as np
argv, sys.argv = sys.argv, ['x']
import geometria as g
from tejedor import Tejedor
sys.argv = argv; AQUI, W, H, C, UNO, A4 = g.AQUI, g.W, g.H, g.C, g.UNO, g.A4
R, NP, CORTE, PASITO, DESCANSO = 262, 6000, round(.08*UNO), 64, 60     # half the cut and the pace are a choice for the eye, not a measure
BX, BY, ALTO, CX, CY = 706, 334, 250, 932, 362
PEDIDOS, EV, VARS, TIT, VTOPE, NB, NT, VUELTA = 0x100, 0x200, 0x600, 0x400, 0x1800, 0, 0, 1 << 32
libre = VTOPE
def lugar(n):
    global libre
    a = libre; libre += (n+7) & ~7; return a
MR, TIEMPO, LUGAR, LARGO, CUENTA = lugar(288), lugar(72), lugar(72), lugar(144), lugar(800)
SENO, COLOR, HEBRA, TINTA, BOTONES, ROTULOS, GUION, CABEZA, PASO, LIMITES, BARRA, RUMBO = lugar(8*8192), lugar(80), lugar(72), lugar(256), lugar(80*20), lugar(8*110), lugar(40*400), lugar(32), lugar(72), lugar(72), lugar(80), lugar(288)
PTS = lugar(96*NP); POZO = libre
BOT, TITULOS = [], [(704, 12, "Cuán lleno está cada piso"), (704, 32, "Cada piso en diez partes; la raya es el 100 %"), (704, 364, "El piso menos lleno"), (704, 392, "Pisos de la torre"), (704, 492, "Largo de los hilos"), (704, 562, "Cómo se ve"), (704, 632, "Movimiento")]
TITULOS += [(BX + 29*i + (9 if i < 7 else 5), BY + 4, str(i+3)) for i in range(10)]
def fila(y, bs, ancho=290):
    b = (ancho - 6*(len(bs)-1))//len(bs)
    for i, (a, v, s) in enumerate(bs): BOT.append((704 + i*(b+6), y, b, 28, a, v, s))
fila(416, [(0, n, str(n)) for n in range(3, 8)]); fila(450, [(0, n, str(n)) for n in range(8, 13)]); fila(516, [(3, 0, "Cada uno la mitad"), (3, 1, "Todos iguales")])
fila(586, [(4, 0, "La torre"), (4, 1, "Desde la tercera")]); fila(656, [(1, 0, "Subir de 3 a 12"), (2, 0, "Pausa")])
FRASES = ("La tercera, llena", "Un hilo por cada punto", "Un hilo sobre otro", "Creciendo un piso", "Recogiendo un piso", "Los hilos no se ven")
NB, NT = len(BOT), len(TITULOS)
# An even spread, not a random one: point i sits at i*RED/NP on every coordinate. RED has no factor in common with NP, so each floor is
# even by itself; it was searched so that floors are also even two by two, and three by three no worse than chance, while the points move
# there and back (torre_red.py measures it). Asking for three at a time was Yui's audit. r^3, height and turn of the ball; then the threads.
RED = [1, 691, 4723, 1633, 4573, 4199, 4079, 4217, 1907, 3181, 1657, 5051]
PAREJO = (np.arange(NP)[:, None]*RED % NP + .5)/NP
rr, hh, vv = np.cbrt(PAREJO[:, 0]), 2*PAREJO[:, 1] - 1, 2*np.pi*PAREJO[:, 2]
PUNTOS = np.round(UNO*np.c_[rr*np.sqrt(1-hh**2)*np.cos(vv), rr*np.sqrt(1-hh**2)*np.sin(vv), rr*hh]).astype(int); FASES = np.floor(131072*PAREJO[:, 3:]).astype(int)
ANGULO = np.pi/2 + np.arange(9)*np.pi*(3-5**.5)                       # each thread points its own way on the screen
def alcance(l): return max(sum(max(0, x*math.cos(a-t)) for x, a in zip(l, ANGULO)) for t in np.linspace(0, 2*np.pi, 720))     # the farthest a tower can lean
LARGOS = [l*(C - R - 8)/alcance(l) for l in (.5**np.arange(9), np.ones(9))]     # each one half the one before, or all the same: as long as the picture lets
RUMBOS = [np.round(256*np.c_[l*np.cos(ANGULO), -l*np.sin(ANGULO)]).astype(int) for l in LARGOS]
def tono(i): t = i/4.5; e = ((86, 140, 255), (127, 215, 168), (255, 209, 102)); j = min(1, int(t)); return [round(x+(y-x)*(t-j)) for x, y in zip(e[j], e[j+1])]
def tablas():
    b = bytearray(0xA0000 + POZO); q = lambda a, *v: struct.pack_into(f'<{len(v)}q', b, a, *[int(x) for x in v]); pozo = [POZO]
    def letra(s, f):
        w, v = g.letras(s, f); a = pozo[0]; q(a, len(v), *[c << 4 | t for c, t in v]); pozo[0] += 8*(len(v)+1); return w, a
    q(SENO, *[round(2**20*math.sin(2*math.pi*i/8192)) for i in range(8192)]); q(PTS, *np.c_[PUNTOS, FASES].ravel()); q(RUMBO, *np.concatenate(RUMBOS).ravel())
    q(COLOR, *[A4(tono(i), 4) for i in range(10)]); q(BARRA, *[A4(tono(i), 5) for i in range(10)]); q(HEBRA, *[A4([x*45//100 for x in tono(i)], 1) for i in range(1, 10)])
    for i in range(16): q(TINTA + 8*i, A4([x + (230-x)*i//15 for x in g.FONDO], 6)); q(TINTA + 128 + 8*i, A4([x + (y-x)*i//15 for x, y in zip(g.ORO, (20, 20, 20))], 6))
    q(LIMITES, *[round(UNO**2*(i/10)**(2/3)) for i in range(1, 10)]); q(PASO, *[round(131072/180*(1 + .13*i)) for i in range(9)])     # the fourth goes and comes back in 180 frames
    for i, (x, y, w, h, a, v, s) in enumerate(BOT): tw, p = letra(s, g.FUENTE(14)); assert tw <= w, s; q(BOTONES + 80*i, x, y, w, h, a, v, p, x + (w-tw)//2, y + 3, 0)
    q(ROTULOS, *[letra(c, g.FUENTE(34, True))[1] for c in "0123456789,"], letra("dimensiones", g.FUENTE(34, True))[1]); q(ROTULOS + 96, *[letra(c, g.FUENTE(16))[1] for c in "0123456789,%"]); q(ROTULOS + 208, *[letra(s, g.FUENTE(16))[1] for s in FRASES])
    for i, (x, y, s) in enumerate(TITULOS): w, p = letra(s, g.FUENTE(13, y not in (32, 364, BY+4))); assert x + w <= W, (s, w); q(ROTULOS + 400 + 24*i, p, x, y)
    e = [[int(x) for x in e.split(',')] for e in argv[3].split(';')] if len(argv) > 3 and argv[3] else []
    for i, v in enumerate(e + [[-1]*5]): q(GUION + 40*i, *v)
    b[CABEZA:CABEZA+32] = g.DATOS[g.CABEZA:g.CABEZA+32]; assert pozo[0] <= 1 << 20, 'Janax reads no more than 1 MiB of data'; return b[:pozo[0]]
MEMORIA = "limite iguales tercera pisos menos filas pk pa pb pr ga gb gang giros pausa cuadros gui resto sucio s meta viaje espera tx0 ty0 tx1 ty1 tc ancho yaw pitch agarre ux uy et ex ey ee fila tinta vivo bx by bw bh nu nt ancha coma".split()
TITULO = "La torre de dimensiones    [flechas: pisos · arrastrar: mirar · espacio: pausa]".encode("latin-1")
DATOS = tablas(); PINTURA = (len(DATOS) + 0xFFFF) & ~0xFFFF; SALIDA = PINTURA + 8*W*H; CUARTO = (SALIDA + 28 + W*H//8 + 3*W*H + 0xFFFF) & ~0xFFFF
CONST = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, int)} | {k: g.CONST[k] for k in "ARO FONDO ORO BLANCO".split()} | dict(GRIS=A4(g.ARO, 5), BASE=A4(tono(0), 2), LEJOS=A4([x*3//10 for x in tono(0)], 1), LT=len(TITULO))
COMUNES = {'geometria.txt': {"pedido", "trazo", "caja", "escribir", "empacar", "aro", "esperar"}, 'esfera.txt': {"girar", "cifras", "evento"}}
def program():
    t = Tejedor(CONST, MEMORIA, VARS, VTOPE, PEDIDOS); w = t.w
    w("; Generated by torre.py from torre.txt, esfera.txt and geometria.txt. Do not edit by hand."); w("include '../escalon0/janax.inc'"); w(f"jfirst j2, 0{CUARTO:X}h"); w("jldi j1, 1"); w("jcall f_todo"); w("jhalt")
    for f, n in COMUNES.items():
        m = ast.Module([x for x in ast.parse(g.PROGRAMA if f == 'geometria.txt' else open(os.path.join(AQUI, f), encoding='utf-8').read()).body if x.name in n], []); assert len(m.body) == len(n); t.teje(ast.unparse(m))
    t.teje(open(os.path.join(AQUI, 'torre.txt'), encoding='utf-8').read()); return t
if __name__ == "__main__":
    t = program(); io.open(os.path.join(AQUI, "torre.jsm"), "w", newline="\n").write("\n".join(t.o) + "\n")
    struct.pack_into('<q', DATOS, t.mem['limite'], int(argv[2]) if len(argv) > 2 else 0); DATOS[TIT:TIT+len(TITULO)] = TITULO
    io.open(os.path.join(argv[1], "torre.datos"), "wb").write(DATOS); json.dump(t.mem, open(os.path.join(argv[1], "torre.mapa.json"), "w")); print(len(t.o), "renglones;", hex(len(DATOS)), "de datos")
