"""Writes suena.jsm and suena.datos: the tower that sounds, on Janax.

Idea: Nicolas Astorga: the tower of dimensions, each floor half the one before. The notes were foretold by Yui: the square of each
one is n1^2 + 4 n2^2 + 16 n3^2, and 21 is the first that needs the third thread. Here a wave runs along the threads and the notes are measured by listening at one cell, then played aloud.
Usage: python suena.py <out folder> [last frame] [script of events: frame,kind,x,y,extra;...]
"""
import ast, io, json, math, os, struct, sys
argv, sys.argv = sys.argv, ['x']
import geometria as g
from tejedor import Tejedor
sys.argv = argv; AQUI, W, H, A4 = g.AQUI, g.W, g.H, g.A4
IZQ, MEDIO, BX, BY, ALTO = 60, 376, 706, 250, 180
NOTAS, CELDAS = 24, 64*32*16
MUESTRAS, PRIMERO, BINES = 2560, 4, 7*NOTAS+4  # what is heard: 2560 times; the spectrum: seven places a unit, from 4/7 to 24 3/7
INSTRUMENTO, GRAVE = 11, 45                    # a vibraphone; the first note is an A of 110 Hz: a choice, the threads have no size of their own
PEDIDOS, EV, VARS, TIT, VTOPE, NB, NT, VUELTA = 0x100, 0x200, 0x600, 0x400, 0x1800, 0, 0, 1 << 32
libre = VTOPE
def lugar(n):
    global libre
    a = libre; libre += (n+7) & ~7; return a
SENO, COLOR, TINTA, BOTONES, ROTULOS, GUION, CABEZA, GOLPE, RITMO, CLAVES = lugar(8*8192), lugar(8*31), lugar(256), lugar(80*40), lugar(8*110), lugar(40*400), lugar(32), lugar(8*64), lugar(8*BINES), lugar(24*(NOTAS+1))
OIDO, ESPEC, ESPEC2 = lugar(8*MUESTRAS), lugar(8*BINES), lugar(8*BINES); POZO = libre
BOT, TITULOS = [], [(704, 12, "Lo que se escucha en el punto que tocaste"), (704, 32, "Cuadrado de cada nota; la más grave es 1"), (704, 284, "Notas que suenan: tocalas"), (704, 392, "Cuántos hilos, cada uno la mitad"), (704, 462, "Escuchando: más tiempo, notas más finas"), (704, 516, "La onda, en cámara lenta"), (704, 586, "El sonido")]
TITULOS += [(BX + 12*q - 6 - (4 if q < 10 else 7), BY + 4, str(q)) for q in (1, 5, 10, 15, 21)]
TITULOS += [(60, 86, "Un solo punto de la tercera, abierto: a lo ancho, el hilo de la cuarta; a lo alto, el de la quinta.")]
def fila(y, bs, ancho=290, hueco=6):
    b = (ancho - hueco*(len(bs)-1))//len(bs)
    for i, (a, v, s) in enumerate(bs): BOT.append((704 + i*(b+hueco), y, b, 28, a, v, s))
fila(308, [(6, n, str(n)) for n in range(1, 13)], hueco=4); fila(342, [(6, n, str(n)) for n in range(13, 25)], hueco=4); fila(416, [(3, 1, "Uno"), (3, 32, "Dos"), (3, 16, "Tres"), (3, 64, "2 iguales")])
fila(540, [(1, 0, "Golpear"), (2, 0, "Pausa")]); fila(610, [(4, 0, "Tocar todas"), (5, 1, "Con sonido"), (5, 0, "Callada")])
FRASES = ("Un solo hilo: golpealo donde quieras", "Dos hilos, el segundo la mitad: golpealos donde quieras", "Dos hilos iguales: golpealos donde quieras", "Tres hilos: el de la sexta no se ve, pero se oye")
NB, NT = len(BOT), len(TITULOS)
COLORES = [[x + (y-x)*abs(i-15)//15 for x, y in zip((14, 18, 28), (255, 209, 102) if i > 15 else (86, 140, 255))] for i in range(31)]
def clave(q):                                  # the nearest key and how much to bend it: 8192 is two semitones
    s = GRAVE + 6*math.log2(q); k = round(s); b = 8192 + round((s-k)*4096); return k, (b & 127) | (b >> 7) << 8
def tablas():
    b = bytearray(0x80000 + POZO); q = lambda a, *v: struct.pack_into(f'<{len(v)}q', b, a, *[int(x) for x in v]); pozo = [POZO]
    def letra(s, f):
        w, v = g.letras(s, f); a = pozo[0]; q(a, len(v), *[c << 4 | t for c, t in v]); pozo[0] += 8*(len(v)+1); return w, a
    q(SENO, *[round(2**20*math.sin(2*math.pi*i/8192)) for i in range(8192)]); q(GOLPE, *[round(2**40*math.exp(-i/4)) for i in range(64)])
    q(COLOR, *[A4(c, 1) for c in COLORES])
    q(RITMO, *[round(math.sqrt(i/7)*2**32/64) for i in range(BINES)])      # a sample is 2 pi / 64 of the first thread
    for n in range(1, NOTAS+1): q(CLAVES + 24*n, *clave(n))
    for i in range(16): q(TINTA + 8*i, A4([x + (230-x)*i//15 for x in g.FONDO], 6)); q(TINTA + 128 + 8*i, A4([x + (y-x)*i//15 for x, y in zip(g.ORO, (20, 20, 20))], 6))
    for i, (x, y, w, h, a, v, s) in enumerate(BOT): tw, p = letra(s, g.FUENTE(14)); assert tw <= w, s; q(BOTONES + 80*i, x, y, w, h, a, v, p, x + (w-tw)//2, y + 3, 0)
    q(ROTULOS + 208, *[letra(s, g.FUENTE(16))[1] for s in FRASES])
    for i, (x, y, s) in enumerate(TITULOS + [(14, 6, "La torre que suena")]): w, p = letra(s, g.FUENTE(34, True) if y == 6 else g.FUENTE(13, y not in (32, 86, BY+4))); assert x + w <= W, (s, w); q(ROTULOS + 400 + 24*i, p, x, y)
    e = [[int(x) for x in e.split(',')] for e in argv[3].split(';')] if len(argv) > 3 and argv[3] else []
    for i, v in enumerate(e + [[-1]*5]): q(GUION + 40*i, *v)
    b[CABEZA:CABEZA+32] = g.DATOS[g.CABEZA:g.CABEZA+32]; assert pozo[0] <= 1 << 20, 'Janax reads no more than 1 MiB of data'; return b[:pozo[0]]
NT += 1; assert ROTULOS + 400 + 24*NT <= GUION
MEMORIA = "limite modo ny nz za zb zc zd golx goly ahora antes ver veran vistos maximo pasos muestras nm media binario hecho prendidas pico nota sonido acorde espera alto arriba pk pa pb pr giros pausa cuadros gui resto sucio tx0 ty0 tx1 ty1 tc ancho et ex ey ee fila tinta vivo bx by bw bh".split()
TITULO = "La torre que suena    [tocar el hilo: golpear · enter: golpear otra vez · espacio: pausa]".encode("latin-1")
DATOS = tablas(); PINTURA = (len(DATOS) + 0xFFFF) & ~0xFFFF; SALIDA = PINTURA + 8*W*H; ONDA1 = (SALIDA + 28 + W*H//8 + 3*W*H + 0xFFFF) & ~0xFFFF; ONDA2, ONDA3, ONDA4, CUARTO = [ONDA1 + 8*CELDAS*i for i in range(1, 5)]      # the waves live past the data
CONST = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, int)} | {k: g.CONST[k] for k in "FONDO ORO BLANCO".split()} | dict(GRIS=A4((110, 138, 162), 5), LT=len(TITULO))
COMUNES = {"pedido", "caja", "escribir", "empacar", "esperar"}
def program():
    t = Tejedor(CONST, MEMORIA, VARS, VTOPE, PEDIDOS); w = t.w
    w("; Generated by suena.py from suena.txt and geometria.txt. Do not edit by hand."); w("include '../escalon0/janax.inc'"); w(f"jfirst j2, 0{CUARTO:X}h"); w("jldi j1, 1"); w("jcall f_todo"); w("jhalt")
    m = ast.Module([x for x in ast.parse(g.PROGRAMA).body if x.name in COMUNES], []); assert len(m.body) == len(COMUNES); t.teje(ast.unparse(m))
    t.teje(open(os.path.join(AQUI, 'suena.txt'), encoding='utf-8').read()); return t
if __name__ == "__main__":
    t = program(); io.open(os.path.join(AQUI, "suena.jsm"), "w", newline="\n").write("\n".join(t.o) + "\n")
    struct.pack_into('<q', DATOS, t.mem['limite'], int(argv[2]) if len(argv) > 2 else 0); DATOS[TIT:TIT+len(TITULO)] = TITULO
    io.open(os.path.join(argv[1], "suena.datos"), "wb").write(DATOS); json.dump(t.mem, open(os.path.join(argv[1], "suena.mapa.json"), "w")); print(len(t.o), "renglones;", hex(len(DATOS)), "de datos")
