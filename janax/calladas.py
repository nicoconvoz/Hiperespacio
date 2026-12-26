"""Writes calladas.jsm and calladas.datos: the notes that do not sound, on Janax.

Idea: Nicolas Astorga: play the notes that do not sound and follow them with the bat; and move the source. Reduced model of the moving
source and its two silences: Yui. Here the whole net of both threads is pushed. The program knows which notes the threads have (one row for
each), but not how long an echo takes nor which way the wave turns: that is heard.
Usage: python calladas.py <out folder> [last frame] [script of events: frame,kind,x,y,extra;...]
"""
import ast, io, json, math, os, struct, sys
import numpy as np
argv, sys.argv = sys.argv, ['x']
import suena
from suena import g, clave, COLORES, COMUNES, Tejedor
import torre_calladas
sys.argv = argv; AQUI, W, H, A4 = g.AQUI, g.W, g.H, g.A4
IZQ, ARRIBA, NOTAS, VUELTA, INSTRUMENTO = 60, 130, 24, 1 << 32, 11
HAY = [0, 1, 4, 5, 8, 9, 13, 16, 17, 20]; FILAS = len(HAY); SUENAN = sum(1 << q for q in HAY if q)
BORDE, LEJOS, PASOS, CERCA = 400, 1600, 20, 120            # cells of 1/4 of the first thread's radius: to be let go, up to the wall; instants of 1/8 a picture
LARGO = BORDE + LEJOS + 8; HB = 2*math.pi/64; ASIENTA = round(5/.04/(8*HB/2))   # the net settles in five times what a loss of 0.04 takes
PEDIDOS, EV, VARS, TIT, VTOPE = 0x100, 0x200, 0x600, 0x400, 0x1800
libre = VTOPE
def lugar(n):
    global libre
    a = libre; libre += (n+7) & ~7; return a
R = 8*(NOTAS+1); TOPE = 1700
SENO, COLOR, TINTA, BOTONES, ROTULOS, GUION, CABEZA, CLAVES, NOTA, PESO, ESPONJA, BULTO = lugar(8*8192), lugar(8*31), lugar(256), lugar(80*40), lugar(8*32), lugar(40*100), lugar(32), lugar(24*(NOTAS+1)), lugar(80), lugar(80), lugar(8*BORDE), lugar(8*1100)
RITMO, RITMO2, GRITO, SUBE, VENTANA, FIN, PRONTO, CUENTA_ECO, DERIVA = [lugar(R) for _ in range(9)]; LISTAS = lugar(32); LINEAS = lugar(24*30)
OYE, FUERZA, MARCA, ALTURA, TOCADAS = lugar(16*TOPE), lugar(8*TOPE), lugar(24*24), lugar(8*1440), lugar(64); POZO = libre
FRENA, TIRA, EMPUJE = [round(x) for x in ((1-.04*HB/2)/(1+.04*HB/2)*2**30, 2**30/48/(1+.04*HB/2), HB**2/4*2**20/(1+.04*HB/2))]
def ritmo(z, d): return 2*math.asin(math.sqrt(z)*d/2)       # the turn of an instant that gives exactly the square z in steps of d
def grito(z): return round(38*math.sqrt(z)*8/PASOS)         # pictures the shout lasts: long enough not to be taken for the next note
def factor(z): return math.cos(ritmo(z, 1/8)/2)             # the clock goes in steps, and all the echoes come this much sooner
def llega(z, q): return 2*LEJOS/4*8/PASOS/math.sqrt(1-q/z)*factor(z)      # pictures an echo takes
def dura(z): return min(TOPE-1, round(llega(z, max(q for q in HAY if q < z)) + 1.5*grito(z) + 20))
def ventana(z): return max(4, round(grito(z)/4))
def pesos(): q, p = torre_calladas.red((64, 32), 2*math.pi/64); p = [p[np.abs(q-n) < .1].sum() for n in HAY]; return [round(1024*x/sum(p)) for x in p]
BOT = []
def fila(y, bs, ancho=290, hueco=6):
    b = (ancho - hueco*(len(bs)-1))//len(bs)
    for i, (a, v, s) in enumerate(bs): BOT.append((704 + i*(b+hueco), y, b, 28, a, v, s))
fila(62, [(6, n, str(n)) for n in range(1, 13)], hueco=4); fila(96, [(6, n, str(n)) for n in range(13, 25)], hueco=4)
fila(196, [(3, 0, "Los ecos"), (3, 1, "La fuente se mueve")]); fila(296, [(4, v, s) for v, s in ((-1024, "−0,5"), (-614, "−0,3"), (0, "Quieta"), (614, "0,3"), (1024, "0,5"))])
fila(396, [(1, 0, "Otra vez"), (2, 0, "Pausa")]); fila(496, [(5, 1, "Con sonido"), (5, 0, "Sin sonido")])
SIEMPRE = [(704, 12, "Qué nota tocar"), (704, 34, "Las de raya azul suenan; las otras son calladas"), (704, 172, "Qué mirar"), (704, 272, "Velocidad de la fuente (la onda va a 1)"), (704, 372, "La onda"), (704, 472, "El sonido")]
ECOS = [(60, 86, "La tercera: a la izquierda, la torre; a la derecha, la pared. Un renglón por cada nota de los hilos."), (60, 516, "Lo que oye el murciélago en la torre"), (60, 534, "Primero el grito; después, cada eco delata la nota que lo trajo, y se oye"), (704, 624, "El viaje: hasta el último eco")]
MUEVE = [(60, 86, "Un punto de la tercera, abierto. Oro: la onda va a la derecha. Azul: a la izquierda. Blanco: la fuente."), (60, 446, "Lo que responde donde está la fuente"), (60, 466, "al revés"), (576, 466, "acompaña"), (60, 526, "El giro de toda la onda: suena de ese lado"), (60, 546, "a la izquierda"), (562, 546, "a la derecha"), (704, 624, "Asentándose: después, la lectura vale")]
FINOS = {34, 86, 466, 534, 546}
FRASES = ("Callada: se va por la tercera, y sus ecos cuentan cuáles suenan", "Ésta suena: parte de ella se queda en los hilos", "La fuente da vueltas por el hilo de la cuarta: ¿para dónde gira la onda?")
NB = len(BOT)
def tablas():
    b = bytearray(0x80000 + POZO); q = lambda a, *v: struct.pack_into(f'<{len(v)}q', b, a, *[int(x) for x in v]); pozo = [POZO]
    def letra(s, f):
        w, v = g.letras(s, f); a = pozo[0]; q(a, len(v), *[c << 4 | t for c, t in v]); pozo[0] += 8*(len(v)+1); return w, a
    q(SENO, *[round(2**20*math.sin(2*math.pi*i/8192)) for i in range(8192)]); q(COLOR, *[A4(c, 1) for c in COLORES]); q(NOTA, *HAY); q(PESO, *pesos())
    q(ESPONJA, *[round(2**20*(1 - .02*(1-i/BORDE)**2)) for i in range(BORDE)]); q(BULTO, *[round(2**20*math.exp(-(i/128)**2/4)) for i in range(1100)])
    for n in range(1, NOTAS+1):
        q(CLAVES + 24*n, *clave(n)); e = 2*LEJOS/4*8/PASOS*factor(n)     # pictures an echo takes at full speed
        for t, v in ((RITMO, ritmo(n, 1/8)/2/math.pi*2**32), (RITMO2, ritmo(n, HB/2)/2/math.pi*2**32), (GRITO, grito(n)*PASOS), (SUBE, 2**32//(grito(n)*PASOS)), (VENTANA, ventana(n)), (FIN, dura(n)), (PRONTO, (2*e*.97)**2), (CUENTA_ECO, 64*n*(2*e)**2), (DERIVA, 256*8/math.sqrt(n))): q(t + 8*n, round(v))
    for i in range(16): q(TINTA + 8*i, A4([x + (230-x)*i//15 for x in g.FONDO], 6)); q(TINTA + 128 + 8*i, A4([x + (y-x)*i//15 for x, y in zip(g.ORO, (20, 20, 20))], 6))
    for i, (x, y, w, h, a, v, s) in enumerate(BOT): tw, p = letra(s, g.FUENTE(14 if w > 60 or w < 30 else 13)); assert tw <= w, s; q(BOTONES + 80*i, x, y, w, h, a, v, p, x + (w-tw)//2, y + 3, 0)
    q(ROTULOS, *[letra(str(n), g.FUENTE(13))[1] for n in range(21)]); q(ROTULOS + 208, *[letra(s, g.FUENTE(16))[1] for s in FRASES]); a = LINEAS
    for k, l in enumerate((ECOS, MUEVE)):
        l = SIEMPRE + l + [(14, 6, "Las notas calladas")]; q(LISTAS + 16*k, a, len(l))
        for x, y, s in l: w, p = letra(s, g.FUENTE(34, True) if y == 6 else g.FUENTE(13, y not in FINOS)); assert x + w <= W, (s, w); q(a, p, x, y); a += 24
    assert a <= OYE; e = [[int(x) for x in e.split(',')] for e in argv[3].split(';')] if len(argv) > 3 and argv[3] else []
    for i, v in enumerate(e + [[-1]*5]): q(GUION + 40*i, *v)
    b[CABEZA:CABEZA+32] = g.DATOS[g.CABEZA:g.CABEZA+32]; assert pozo[0] <= 1 << 20, 'Janax reads no more than 1 MiB of data'; return b[:pozo[0]]
MEMORIA = "limite vista vel nota ahora antes paso_n fase pos cuadro delatadas marcas escala pico fi fq jt et2 jj ee2 pc si sq ra rb agu agy sonido son fuerte lado canal sones pk pa pb pr giros pausa cuadros gui resto sucio tx0 ty0 tx1 ty1 tc ancho et ex ey ee fila tinta vivo bx by bw bh".split()
TITULO = "Las notas calladas    [tocar una nota · enter: otra vez · espacio: pausa]".encode("latin-1")
DATOS = tablas(); PINTURA = (len(DATOS) + 0xFFFF) & ~0xFFFF; SALIDA = PINTURA + 8*W*H; RED = (SALIDA + 28 + W*H//8 + 3*W*H + 0xFFFF) & ~0xFFFF; MALLA = RED + 16*LARGO*FILAS; FLUJO = MALLA + 32768; ESTELA = FLUJO + 16384; CUARTO = ESTELA + 16384     # the waves live past the data
CONST = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, int)} | {k: g.CONST[k] for k in "FONDO ORO BLANCO".split()} | dict(GRIS=A4((110, 138, 162), 5), AZUL=A4((86, 140, 255), 2), LT=len(TITULO))
def program():
    t = Tejedor(CONST, MEMORIA, VARS, VTOPE, PEDIDOS); w = t.w
    w("; Generated by calladas.py from calladas.txt and geometria.txt. Do not edit by hand."); w("include '../escalon0/janax.inc'"); w(f"jfirst j2, 0{(CUARTO + 0xFFFF) & ~0xFFFF:X}h"); w("jldi j1, 1"); w("jcall f_todo"); w("jhalt")
    m = ast.Module([x for x in ast.parse(g.PROGRAMA).body if x.name in COMUNES], []); assert len(m.body) == len(COMUNES); t.teje(ast.unparse(m))
    t.teje(open(os.path.join(AQUI, 'calladas.txt'), encoding='utf-8').read()); return t
if __name__ == "__main__":
    t = program(); io.open(os.path.join(AQUI, "calladas.jsm"), "w", newline="\n").write("\n".join(t.o) + "\n")
    struct.pack_into('<q', DATOS, t.mem['limite'], int(argv[2]) if len(argv) > 2 else 0); DATOS[TIT:TIT+len(TITULO)] = TITULO
    io.open(os.path.join(argv[1], "calladas.datos"), "wb").write(DATOS); json.dump(t.mem, open(os.path.join(argv[1], "calladas.mapa.json"), "w")); print(len(t.o), "renglones;", hex(len(DATOS)), "de datos; pesos", pesos(), "duran", [dura(n) for n in range(1, 25)])
