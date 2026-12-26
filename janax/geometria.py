"""Writes geometria.jsm and geometria.datos: geometry in motion, alive on Janax's own screen.

Idea: Nicolas Astorga. A square that turns makes a disc; which movements does a cube need to make a hypersphere? Three
turns, all at once and without ever stopping, and the same for any figure, also one drawn with the mouse. Nothing is
recorded: Janax turns the figure, finds which of 4000 points it passes over, and draws.
Usage: python geometria.py <out folder> [last frame] [script of events: frame,kind,x,y,extra;...]
"""
import io, json, math, os, struct, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
from tejedor import Tejedor
AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, C, R, NP = 1000, 696, 348, 306, 4000     # screen, centre and radius of the ball, points
UNO, CELDA, LADO = 16384, 256, 145              # one unit of length; the net of distances: a node every 1/64
GRANO, MAXP, NIVELES = round(.04*UNO), 96, 13                # a point counts as touched this near; corners a drawing may keep
PX, PY, PL = 728, 8, 248                        # the pad: place and side
DIBUJOS = ('cuadrado', 'triangulo', 'estrella', 'corazon', 'disco', 'mia'); CLASE = (1, 0, 0, 0, 2, 0)
FONDO, HILO, ARO, PUNTA, OSCURO = (24, 32, 48), (235, 225, 190), (70, 98, 122), (255, 255, 255), (74, 36, 48)
ORO = (255, 200, 60)
# ---- memory ----
PEDIDOS, EV, VARS, VTOPE = 0x100, 0x200, 0x280, 0x1800
libre = VTOPE
def lugar(n):
    global libre
    a = libre; libre += (n+7) & ~7; return a
MA, MM, MW, ANG, ANG0 = lugar(64), lugar(128), lugar(64), lugar(48), lugar(48)
DIB, SEG, CRUDO, PROJ, MIO = lugar(16*(MAXP+1)), lugar(40*MAXP), lugar(16*(MAXP+1)), lugar(16*(MAXP+1)*NIVELES), lugar(16*(MAXP+1))
TOCADO, RED = lugar(8*NP), lugar(8*LADO*LADO)
QUIETO = libre                                  # from here on, what the data bring
SENO = lugar(8*8192); RAIZ = lugar(8*4100); PASO = lugar(8*6*7); MARCOS = lugar(256*81); PTS = lugar(32*NP*3); LADOS = lugar(32)
MOLDES = lugar(8*6); FORMAS = lugar(8*7); COLOR = lugar(8*64); TINTA = lugar(8*32); BOTONES = lugar(8*10*40); ROTULOS = lugar(8*64); GUION = lugar(40*400); QFORMA = lugar(32*9); CABEZA = lugar(32)
POZO = libre                                    # drawings, levels and letters, one after another
A4 = lambda c, o=0: o << 24 | c[0] | c[1] << 8 | c[2] << 16
FUENTE = lambda n, b=False: ImageFont.truetype("C:/Windows/Fonts/segoeui" + ("b" if b else "") + ".ttf", n)
def letras(s, f):                               # (width, [(cell, shade 1..15)])
    w = round(f.getlength(s)) + 2; im = Image.new('L', (w, f.size*3//2)); ImageDraw.Draw(im).text((0, 0), s, 255, f); p = im.load()
    return w, [(y*W + x, p[x, y] >> 4) for y in range(im.height) for x in range(w) if p[x, y] >> 4]
def niveles(k, l):                              # copies of the drawing: (scale, 3rd, 4th direction), and which are joined
    if k == 2: return [(1, 0, 0)], []
    if l == 0:
        s, h = T['lados'][k-3]; v = [(s, a*h, b*h) for b in ((-1, 1) if k == 4 else (0,)) for a in (-1, 1)]
        return v, [(0, 1)] + ([(2, 3), (0, 2), (1, 3)] if k == 4 else [])
    v, u = [(1, 0, 0)], []
    for e in range(k-2):
        for g in (-1, 1):
            antes = 0
            for a in ((90,) if l == 1 else (30, 60, 90)):
                t = 0 if a == 90 else math.cos(math.radians(a)); z = g*math.sin(math.radians(a)); u.append((antes, len(v))); antes = len(v); v.append((t, z if e == 0 else 0, z if e else 0))
    return v, u
BOT = []                                        # x, y, width, height, action, value, text
def fila(y, accion, textos, x=704, ancho=290):
    g = 6; b = (ancho - g*(len(textos)-1))//len(textos)
    for i, (v, s) in enumerate(textos): BOT.append((x + i*(b+g), y, b, 26, accion, v, s))
FORMA = [(0, 2, 0, 1), (0, 3, 0, 1), (0, 4, 0, 1), (4, 2, 0, 1), (4, 3, 2, 1), (1, 3, 1, 0), (2, 3, 0, 0), (3, 3, 2, 0), (5, 3, 0, 0)]   # drawing, dimensions, body, exact
TITULOS = [(704, 260, "Dibujá tu figura en el cuadro, o elegí una")]
for i, l in enumerate((((0, "Cuadrado"), (1, "Cubo"), (2, "Teseracto")), ((3, "Disco"), (4, "Esfera"), (5, "Triángulo")), ((6, "Estrella"), (7, "Corazón"), (8, "Mi dibujo")))): fila(282 + 32*i, 0, l)
for y, a, t, l in ((382, 1, "Dimensiones de la figura", ((2, "2, plana"), (3, "3, cuerpo"), (4, "4"))), (440, 2, "Cómo toma cuerpo", ((0, "Derecha"), (1, "En punta"), (2, "Redonda"))),
                   (498, 3, "Dónde gira", ((2, "Plano"), (3, "Espacio"), (4, "Cuarta"))), (556, 4, "Giros a la vez", ((1, "1"), (2, "2"), (3, "3"), (8, "Justos"), (9, "Todos"))),
                   (614, 5, "Velocidad", ((0, "Pausa"), (1, "Más lento"), (2, "Más rápido")))): TITULOS.append((704, y, t)); fila(y+22, a, l)
LUGAR = ("el disco", "la esfera", "la hiperesfera")
RENGLON = [("Sin girar" if d == 0 else "1 giro" if d == 1 else f"{d} giros a la vez") for d in range(7)] + [s for l in LUGAR for s in (f"Llena {l}", "No alcanza", "Puede quedar un hueco")]
def tablas():
    b = bytearray(0xA0000 + POZO); q = lambda a, *v: struct.pack_into(f'<{len(v)}q', b, a, *[int(x) for x in v]); pozo = [POZO]
    def guarda(v): a = pozo[0]; q(a, *v); pozo[0] += 8*len(v); return a
    q(SENO, *[round(2**20*math.sin(2*math.pi*i/8192)) for i in range(8192)]); q(RAIZ, *[round(UNO*math.sqrt(min(i, 4096)/4096)) for i in range(4100)])
    for i, v in enumerate(T['veloz']): q(PASO + 48*i, *[round(.04*x/sum(v)/2/math.pi*2**32) for x in v])
    for i, m in enumerate(T['marcos']): q(MARCOS + 256*i, *[round(2**20*x) for x in m['m']], *[v for l, z, c in ((m['si'], 3, m['justos']), (m['no'], 6, len(m['no']))) for v in ([c] + [8*x << 8 | 8*y for x, y in l] + [0]*(z-len(l)))])
    for i, p in enumerate(T['puntos']): q(PTS + 32*NP*i, *[round(UNO*x) for y in p for x in y])
    q(LADOS, *[round(UNO*x) for v in T['lados'] for x in v])
    for i, p in enumerate(T['dibujos']):
        a0, a1 = ((min(z) + max(z))/2 for z in zip(*p)); s = 108*16/max(math.hypot(x-a0, y-a1) for x, y in p); q(MOLDES + 8*i, guarda([len(p)] + [round(v) for x, y in p for v in ((PL/2*16 + s*(x-a0)), PL/2*16 - s*(y-a1))]))
    q(MOLDES + 40, MIO)                         # the last one drawn by hand
    for i, (k, l) in enumerate([(2, 0)] + [(k, l) for k in (3, 4) for l in range(3)]): v, u = niveles(k, l); assert len(v) <= NIVELES; q(FORMAS + 8*i, guarda([len(v), len(u)] + [round(UNO*x) for y in v for x in y] + [x for y in u for x in y]))
    for i in range(64):                         # just touched: gold; later green and blue
        t = i/21; e = ((255, 209, 102), (127, 215, 168), (86, 150, 245), (76, 128, 232)); j = min(2, int(t)); t = min(1, t-j); q(COLOR + 8*i, A4([round(x+(y-x)*t) for x, y in zip(e[j], e[j+1])], 2))
    for i in range(16): q(TINTA + 8*i, A4([x + (230-x)*i//15 for x in FONDO], 6)); q(TINTA + 128 + 8*i, A4([x + (y-x)*i//15 for x, y in zip(ORO, (20, 20, 20))], 6))
    letra = lambda s, f: (lambda w, v: (w, guarda([len(v)] + [z for c, t in v for z in (c << 4 | t,)])))(*letras(s, f))
    for i, (x, y, w, h, a, v, s) in enumerate(BOT): tw, p = letra(s, FUENTE(14)); assert tw <= w, s; q(BOTONES + 80*i, x, y, w, h, a, v, p, x + (w-tw)//2, y + 2, 0)
    q(ROTULOS, *[letra(c, FUENTE(34, True))[1] for c in "0123456789,%"]); q(ROTULOS + 96, *[letra(s, FUENTE(16))[1] for s in RENGLON]); q(ROTULOS + 96 + 8*16, *[z for x, y, s in TITULOS for z in (letra(s, FUENTE(14, True))[1], x, y)])
    q(QFORMA, *[x for f in FORMA for x in f]); g = [[int(x) for x in e.split(',')] for e in sys.argv[3].split(';')] if len(sys.argv) > 3 else []
    for i, e in enumerate(g + [[-1]*5]): q(GUION + 40*i, *e)
    b[CABEZA:CABEZA+28] = b'NUBE' + struct.pack('<BfHB', 3, 1/W, 0, 1) + struct.pack('<fiiHH', 1/W, 1-W, 1, W, H); assert pozo[0] <= len(b); assert pozo[0] <= 1 << 20, 'Janax reads no more than 1 MiB of data'; return bytes(b[:pozo[0]])
T = json.loads(subprocess.run(['node', os.path.join(AQUI, 'geometria_tablas.js')], capture_output=True, check=True).stdout)
DATOS = bytearray(tablas()); PINTURA = (len(DATOS) + 0xFFFF) & ~0xFFFF; SALIDA = PINTURA + 8*W*H; CUARTO = (SALIDA + 28 + W*H//8 + 3*W*H + 0xFFFF) & ~0xFFFF; TIT = 0x400
TITULO = "La geometría en movimiento    [dibujar en el cuadro · arrastrar la bola: mirar · botón derecho: mirar en la cuarta · espacio: pausa]".encode("latin-1"); assert len(TITULO) < 0x200 and TIT == 0x400
MEMORIA = ("limite suyo lugar pk pa pb pr ga gb gang gm gr dib k lift n elegidos vel pausa giros justos recta pasos luces cuadros gui resto sucio m mc cx0 cy0 r2 tx0 ty0 tx1 ty1 tc ancho "
           "yaw pitch wa wb agarre ux uy trazando sep et ex ey ee cfg fila fx fy tinta nx ny vivo px0 py0 bx by bw bh bc").split()
CONST = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, int)} | dict(VUELTA=1 << 32, NB=len(BOT), NT=len(TITULOS), MITAD=CELDA*(LADO//2), HILO=A4(HILO, 4), ARO=A4(ARO, 3), PUNTA=A4(PUNTA, 5), OSCURO=A4(OSCURO, 1), FONDO=A4(FONDO, 1), ORO=A4(ORO, 6), BLANCO=A4((235, 225, 190), 6), GRANO2=GRANO*GRANO, LT=len(TITULO))
OCHO = '\n        '.join(f"c = Q[p+{8*i}]\n        if c: Q[p+{8*i}] = 0; d = d + {1 << i}; B[b] = c; B[b+1] = c >> 8; B[b+2] = c >> 16; b += 3" for i in range(8))
PROGRAMA = open(os.path.join(AQUI, 'geometria.txt'), encoding='utf-8').read().replace('OCHO', '\n        ' + OCHO)
def program():
    base = 0x600; t = Tejedor(CONST, MEMORIA, base, VTOPE, PEDIDOS); w = t.w
    w("; Generated by geometria.py from geometria.txt. Do not edit by hand."); w("include '../escalon0/janax.inc'"); w(f"jfirst j2, 0{CUARTO:X}h"); w("jldi j1, 1"); w("jcall f_todo"); w("jhalt"); t.teje(PROGRAMA); return t
if __name__ == "__main__":
    t = program(); io.open(os.path.join(AQUI, "geometria.jsm"), "w", newline="\n").write("\n".join(t.o) + "\n")
    struct.pack_into('<q', DATOS, t.mem['limite'], int(sys.argv[2]) if len(sys.argv) > 2 else 0); DATOS[TIT:TIT+len(TITULO)] = TITULO
    io.open(os.path.join(sys.argv[1], "geometria.datos"), "wb").write(DATOS); json.dump(dict(mem=t.mem, dir={k: globals()[k] for k in "ANG ANG0 DIB CRUDO TOCADO RED SALIDA PASO MARCOS PTS".split()}, np=NP, w=W, h=H), open(os.path.join(sys.argv[1], "geometria.mapa.json"), "w"))
    print(len(t.o), "renglones;", hex(len(DATOS)), "de datos;", hex(CUARTO), "de cuarto")
