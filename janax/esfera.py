"""Writes esfera.jsm and esfera.datos: a hollow sphere that opens its dimensions one by one, from 3 to 12, on Janax.

Idea: Nicolas Astorga: the other dimensions give the sphere all its inner points and cuts, until it is the sphere again.
6000 points on the shell of a sphere of 12 dimensions; the ones still closed count nothing. All its planes turn at once
and Janax shows the shadow of the points in our space, cut through the middle, and how they share ten equal layers.
Usage: python esfera.py <out folder> [last frame] [script of events: frame,kind,x,y,extra;...]
"""
import ast, io, json, math, os, struct, subprocess, sys
import numpy as np
argv, sys.argv = sys.argv, ['x']
import geometria as g
from tejedor import Tejedor
sys.argv = argv; AQUI, W, H, C, R, UNO, A4, TINTAS = g.AQUI, g.W, g.H, g.C, g.R, g.UNO, g.A4, None
GRUPOS = 75                                     # dimensions from 3 to 12, all together, 80 points each
NP, CORTE, PASITO, DESCANSO = 6000, round(.15*UNO), 64, 60      # points; half the cut; a dimension opens in 64 frames, and 60 to look at it
BX, BY, ALTO, CX, CY = 706, 352, 290, 932, 376
PEDIDOS, EV, VARS, TIT, VTOPE, NB, NT, VUELTA = 0x100, 0x200, 0x600, 0x400, 0x1800, 0, 0, 1 << 32
libre = VTOPE
def lugar(n):
    global libre
    a = libre; libre += (n+7) & ~7; return a
MR, PESO, PESO2, ANG, CAPA = lugar(1152), lugar(96), lugar(96), lugar(96), lugar(80)
SENO, COLOR, APAGADO, TINTA, BOTONES, ROTULOS, GUION, CABEZA, PASO, LIMITES, BARRA = lugar(8*8192), lugar(512), lugar(512), lugar(256), lugar(80*20), lugar(8*80), lugar(40*400), lugar(32), lugar(88), lugar(72), lugar(80)
PTS, MG, RELLENO, CUBICA = lugar(96*NP), lugar(72), lugar(8*NP), lugar(8*2560); POZO = libre
BOT, TITULOS = [], [(704, 12, "Puntos en cada capa, del centro al borde"), (704, 32, "Capas de igual volumen; la raya es el 10 %"), (704, 378, "En la mitad central (pareja: 12,5 %)"), (704, 404, "Dimensiones de la esfera")]
def fila(y, bs, ancho=290):
    b = (ancho - 6*(len(bs)-1))//len(bs)
    for i, (a, v, s) in enumerate(bs): BOT.append((704 + i*(b+6), y, b, 28, a, v, s))
fila(428, [(0, n, str(n)) for n in range(3, 8)]); fila(462, [(0, n, str(n)) for n in range(8, 13)])
fila(496, [(4, 1, "Todas juntas"), (4, 2, "Una sola")]); TITULOS.append((704, 542, "Movimiento")); fila(566, [(1, 0, "Abrir de 3 a 12"), (2, 0, "Pausa")]); TITULOS.append((704, 612, "Cómo se ve")); fila(636, [(3, 0, "Cortada"), (3, 1, "Entera"), (5, 0, "Completar")])
FRASES = ("Hueca: sólo la cáscara", "Abriendo una dimensión", "Cerrando una dimensión", "Llena, más hacia el borde", "Llena y pareja", "Llena, más hacia el centro", "Azul: bajas. Dorado: altas", "Cada una pesa la mitad", "puntos rosas")
NB, NT = len(BOT), len(TITULOS)
PUNTOS = np.random.default_rng(12).normal(size=(NP, 12)); PUNTOS = np.round(PUNTOS/np.linalg.norm(PUNTOS, axis=1)[:, None]*32768)/32768
azar = np.random.default_rng(27); DIRS = azar.normal(size=(NP, 3)); DIRS = np.round(DIRS/np.linalg.norm(DIRS, axis=1)[:, None]*32767).astype(int); HONDO = azar.integers(0, 256, NP)     # to complete a layer: a direction and a depth inside it
ROSADO = (255, 105, 180)
def tono(r):                                    # by distance to the centre: gold, green, blue
    t = r*2; e = ((255, 209, 102), (127, 215, 168), (86, 140, 255)); j = min(1, int(t)); return [round(x+(y-x)*(t-j)) for x, y in zip(e[j], e[j+1])]
def tablas():
    b = bytearray(0xA0000 + POZO); q = lambda a, *v: struct.pack_into(f'<{len(v)}q', b, a, *[int(x) for x in v]); pozo = [POZO]
    def letra(s, f):
        w, v = g.letras(s, f); a = pozo[0]; q(a, len(v), *[c << 4 | t for c, t in v]); pozo[0] += 8*(len(v)+1); return w, a
    q(SENO, *[round(2**20*math.sin(2*math.pi*i/8192)) for i in range(8192)]); q(PTS, *np.round(PUNTOS*32768).astype(int).ravel())
    q(RELLENO, *[int(x+32768) | int(y+32768) << 16 | int(z+32768) << 32 | int(h) << 48 for (x, y, z), h in zip(DIRS, HONDO)]); q(CUBICA, *[round(UNO*((i+.5)/2560)**(1/3)) for i in range(2560)])
    for i in range(64): c = tono(math.sqrt((i+.5)/64)); q(COLOR + 8*i, A4(c, 2)); q(APAGADO + 8*i, A4([x*3//10 for x in c], 1))
    for i in range(16): q(TINTA + 8*i, A4([x + (230-x)*i//15 for x in g.FONDO], 6)); q(TINTA + 128 + 8*i, A4([x + (y-x)*i//15 for x, y in zip(g.ORO, (20, 20, 20))], 6))
    for i in range(10): q(BARRA + 8*i, A4(tono(((i+.5)/10)**(1/3)), 5))
    q(LIMITES, *[round(UNO**2*(i/10)**(2/3)) for i in range(1, 10)]); v = json.loads(subprocess.run(['node', '-e', "console.log(JSON.stringify(require(process.argv[1]).speeds(11)))", os.path.join(AQUI, '../vivo/nucleo.js')], capture_output=True, check=True).stdout); q(PASO, *[round(.02*x/2/math.pi*2**32) for x in v])
    for i, (x, y, w, h, a, v, s) in enumerate(BOT): tw, p = letra(s, g.FUENTE(14)); assert tw <= w, s; q(BOTONES + 80*i, x, y, w, h, a, v, p, x + (w-tw)//2, y + 3, 0)
    q(ROTULOS, *[letra(c, g.FUENTE(34, True))[1] for c in "0123456789,"], letra("dimensiones", g.FUENTE(34, True))[1]); q(ROTULOS + 96, *[letra(c, g.FUENTE(16))[1] for c in "0123456789,%"], letra("Todas juntas", g.FUENTE(34, True))[1], letra("Una sola", g.FUENTE(34, True))[1]); q(ROTULOS + 208, *[letra(s, g.FUENTE(16))[1] for s in FRASES])
    for i, (x, y, s) in enumerate(TITULOS): w, p = letra(s, g.FUENTE(13, y != 32 and y != 378)); assert x + w <= W, (s, w); q(ROTULOS + 400 + 24*i, p, x, y)
    e = [[int(x) for x in e.split(',')] for e in argv[3].split(';')] if len(argv) > 3 and argv[3] else []
    for i, v in enumerate(e + [[-1]*5]): q(GUION + 40*i, *v)
    b[CABEZA:CABEZA+32] = g.DATOS[g.CABEZA:g.CABEZA+32]; assert pozo[0] <= 1 << 20, 'Janax reads no more than 1 MiB of data'; return b[:pozo[0]]
MEMORIA = "limite completa tope faltan capa todas filas tono desde cuantos pk pa pb pr ga gb gang giros pausa cuadros gui resto sucio s meta viaje espera entera centro tx0 ty0 tx1 ty1 tc ancho yaw pitch agarre ux uy et ex ey ee fila tinta vivo bx by bw bh nu nt ancha coma".split()
TITULO = "La esfera que abre sus dimensiones    [flechas o números: dimensiones · arrastrar: mirar · espacio: pausa]".replace("flechas o números", "flechas").encode("latin-1")
DATOS = tablas(); PINTURA = (len(DATOS) + 0xFFFF) & ~0xFFFF; SALIDA = PINTURA + 8*W*H; CUARTO = (SALIDA + 28 + W*H//8 + 3*W*H + 0xFFFF) & ~0xFFFF
CONST = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, int)} | {k: g.CONST[k] for k in "ARO FONDO ORO BLANCO".split()} | dict(ROSA=A4(ROSADO, 1), ROSABARRA=A4(ROSADO, 5), GRIS=A4(g.ARO, 5), LT=len(TITULO))
COMUNES = {"pedido", "trazo", "caja", "escribir", "empacar", "aro", "esperar"}
def program():
    t = Tejedor(CONST, MEMORIA, VARS, VTOPE, PEDIDOS); w = t.w
    w("; Generated by esfera.py from esfera.txt and geometria.txt. Do not edit by hand."); w("include '../escalon0/janax.inc'"); w(f"jfirst j2, 0{CUARTO:X}h"); w("jldi j1, 1"); w("jcall f_todo"); w("jhalt")
    comun = ast.Module([f for f in ast.parse(g.PROGRAMA).body if f.name in COMUNES], []); assert len(comun.body) == len(COMUNES)
    t.teje(ast.unparse(comun)); t.teje(open(os.path.join(AQUI, 'esfera.txt'), encoding='utf-8').read()); return t
if __name__ == "__main__":
    t = program(); io.open(os.path.join(AQUI, "esfera.jsm"), "w", newline="\n").write("\n".join(t.o) + "\n")
    struct.pack_into('<q', DATOS, t.mem['limite'], int(argv[2]) if len(argv) > 2 else 0); DATOS[TIT:TIT+len(TITULO)] = TITULO
    io.open(os.path.join(argv[1], "esfera.datos"), "wb").write(DATOS); json.dump(t.mem, open(os.path.join(argv[1], "esfera.mapa.json"), "w")); print(len(t.o), "renglones;", hex(len(DATOS)), "de datos")
