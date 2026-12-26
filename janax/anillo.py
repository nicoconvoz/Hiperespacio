"""Writes anillo.jsm and anillo.datos: two towers that close in a ring, on Janax.

Idea: Nicolas Astorga: the tower is one half of the whole and its mirror is the other; 0 to +180, 0 to -180, and the circle closes.
The program only knows how wide each floor is. Which notes the ring has, and which are of the pair or of the mirror, is heard.
Usage: python anillo.py <out folder> [last frame] [script of events: frame,kind,x,y,extra;...]
"""
import ast, io, json, math, os, struct, sys
argv, sys.argv = sys.argv, ['x']
import suena
from suena import g, clave, COMUNES, Tejedor
sys.argv = argv; AQUI, W, H, A4 = g.AQUI, g.W, g.H, g.A4
NODOS, PASOS, CUADROS, BINES, UNO = 1024, 8, 640, 576, 1 << 30     # cells of the ring, instants a picture, pictures it listens (five turns), places of the scale
IZQ, EJE, CX, CY, RADIO, INSTRUMENTO, W0, DW, COMPAS = 60, 610, 330, 320, 170, 11, .4, .0106, 770     # a beat of the melody, in thousandths of a second: a choice for the ear
PEDIDOS, EV, VARS, TIT, VTOPE = 0x100, 0x200, 0x600, 0x400, 0x1800
libre = VTOPE
def lugar(n):
    global libre
    a = libre; libre += (n+7) & ~7; return a
SENO, COLOR, TINTA, BOTONES, ROTULOS, GUION, CABEZA, CLAVES, BULTO, RITMO, VALOR, LUGARES, LINEAS = lugar(8*8192), lugar(8*31), lugar(256), lugar(80*30), lugar(8*32), lugar(40*100), lugar(32), lugar(16*BINES), lugar(8*73), lugar(8*BINES), lugar(8*BINES), lugar(24*8), lugar(24*30)
ANCHO, HALLA, FUERZA, DIARIO, TOCADAS = lugar(8*NODOS), lugar(8*24), lugar(16*BINES), lugar(8*128), lugar(64); POZO = libre
def ritmo(i): return W0 + DW*i                              # the ring has radius 1, and the wave runs one radius in a unit of time
def pixeles():                                  # the right half of the band: cell of the screen, cell of the ring, twice the distance to the middle line, jump to its mirror
    o = []
    for y in range(CY-RADIO-44, CY+RADIO+45):
        for x in range(CX, CX+RADIO+45):
            r = math.hypot(x-CX, y-CY)
            if abs(r-RADIO) <= 44: o.append(y*W + x | min(512, round(math.atan2(x-CX, y-CY)/math.pi*512)) << 24 | round(2*abs(r-RADIO)) << 34 | 2*(x-CX) << 41)
    return o
PIX = pixeles(); NPIX = len(PIX)
BOT = []
def fila(y, bs, ancho=290, hueco=6):
    b = (ancho - hueco*(len(bs)-1))//len(bs)
    for i, (a, v, s) in enumerate(bs): BOT.append((704 + i*(b+hueco), y, b, 28, a, v, s))
SITIOS = ((0, "Base"), (64, "22°"), (128, "45°"), (192, "67°"), (512, "Punta"), (896, "−45°"))
fila(56, [(3, n, str(n)) for n in (1, 2, 3, 4, 5, 6, 8, 10)], hueco=4); fila(136, [(6, b, s) for b, s in SITIOS], hueco=4); fila(216, [(4, 1, "Sólo a la punta"), (4, 0, "A los dos lados")])
fila(296, [(1, 0, "Otra vez"), (2, 0, "Pausa")]); fila(376, [(5, 1, "Con sonido"), (5, 0, "Sin sonido")])
TEXTOS = [(14, 6, "El anillo de las dos torres"), (704, 12, "Cuántos pisos tiene cada torre"), (704, 33, "Cada piso: mitad de largo y mitad de ancho"), (704, 112, "Dónde se para el murciélago"), (704, 192, "Para dónde grita"), (704, 272, "La onda"), (704, 352, "El sonido"),
    (704, 430, "Lo que oye el murciélago"), (704, 452, "Oro: parejas. Las dos torres hacen lo mismo."), (704, 472, "Azul: espejadas. Cuando una sube, la otra baja."), (704, 492, "Si oro y azul caen en el mismo lugar del eje,"), (704, 510, "suenan igual; si no, son dos escalas."), (704, 624, "Escucha cinco vueltas y canta lo que oyó"),
    (CX-24, CY-98, "La punta"), (CX-22, CY+78, "La base"), (CX+62, CY-9, "Torre"), (CX-98, CY-9, "Espejo"), (IZQ, 677, "Más grave"), (IZQ+BINES-56, 677, "Más agudo")]
FINOS = {33, 452, 472, 492, 510, 677}; NL = len(TEXTOS); NB = len(BOT)
FRASES = ("Parado en la base: las espejadas suenan, pero acá no se oyen nunca", "Parado en la punta: acá tampoco se oyen las espejadas", "0 a +180, espejo de 0 a −180: el círculo cierra. ¿Y la onda, pasa por la punta?")
def mezcla(a, b, k): return [x + (y-x)*k//15 for x, y in zip(a, b)]
def tablas():
    b = bytearray(0x80000 + POZO + 8*NPIX); q = lambda a, *v: struct.pack_into(f'<{len(v)}q', b, a, *[int(x) for x in v]); pozo = [POZO]
    def letra(s, f):
        w, v = g.letras(s, f); a = pozo[0]; q(a, len(v), *[c << 4 | t for c, t in v]); pozo[0] += 8*(len(v)+1); return w, a
    q(SENO, *[round(2**20*math.sin(2*math.pi*i/8192)) for i in range(8192)]); q(COLOR, *[A4(mezcla((14, 18, 28), (96, 232, 190) if i > 15 else (206, 104, 214), abs(i-15)), 1) for i in range(31)])
    q(BULTO, *[round(UNO*math.exp(-(i/12)**2/2)) for i in range(73)])
    for i in range(BINES): w = ritmo(i); q(RITMO + 8*i, round(w*PASOS/NODOS*2**32)); q(VALOR + 8*i, round(100*w)); q(CLAVES + 16*i, *clave(4*w*w))
    for i, (n, _) in enumerate(SITIOS): a = 2*math.pi*n/NODOS; q(LUGARES + 24*i, n, round(CX + 112*math.sin(a)) - 4, round(CY + 112*math.cos(a)) - 4)
    for i in range(16): q(TINTA + 8*i, A4(mezcla(g.FONDO, (230,)*3, i), 6)); q(TINTA + 128 + 8*i, A4(mezcla(g.ORO, (20,)*3, i), 6))
    for i, (x, y, w, h, a, v, s) in enumerate(BOT): tw, p = letra(s, g.FUENTE(14 if w > 60 or w < 36 else 13)); assert tw <= w, s; q(BOTONES + 80*i, x, y, w, h, a, v, p, x + (w-tw)//2, y + 3, 0)
    q(ROTULOS, *[letra(c, g.FUENTE(13))[1] for c in "0123456789,"], *[letra(c, g.FUENTE(22, True))[1] for c in "0123456789%"], letra("Cruzó la punta", g.FUENTE(13))[1], *[letra(s, g.FUENTE(16))[1] for s in FRASES])
    for i, (x, y, s) in enumerate(TEXTOS): w, p = letra(s, g.FUENTE(34, True) if y == 6 else g.FUENTE(13, y not in FINOS)); assert x + w <= W, (s, w); q(LINEAS + 24*i, p, x, y)
    e = [[int(x) for x in e.split(',')] for e in argv[3].split(';')] if len(argv) > 3 and argv[3] else []
    for i, v in enumerate(e + [[-1]*5]): q(GUION + 40*i, *v)
    global PIXELES
    PIXELES = pozo[0]; q(PIXELES, *PIX); pozo[0] += 8*NPIX
    b[CABEZA:CABEZA+32] = g.DATOS[g.CABEZA:g.CABEZA+32]; assert pozo[0] <= 1 << 20, 'Janax reads no more than 1 MiB of data'; return b[:pozo[0]]
MEMORIA = "limite pisos bat haciala solo ahora antes cuadro pico hallados canta cruzo meta u1 u2 calla num ra rb sonido son fuerte lado canal sones pk pa pb pr giros pausa cuadros gui resto sucio tx0 ty0 tx1 ty1 tc ancho et ex ey ee fila tinta vivo bx by bw bh".split()
TITULO = "El anillo de las dos torres    [tocar un botón · enter: otra vez · espacio: pausa]".encode("latin-1")
DATOS = tablas(); PINTURA = (len(DATOS) + 0xFFFF) & ~0xFFFF; SALIDA = PINTURA + 8*W*H; ONDA_A = (SALIDA + 28 + W*H//8 + 3*W*H + 0xFFFF) & ~0xFFFF; ONDA_B = ONDA_A + 8*NODOS + 16; SUMAS = ONDA_B + 8*NODOS + 16; ESTELA = SUMAS + 32*BINES; TONO = ESTELA + 8*NODOS; CUARTO = TONO + 8*NODOS     # what moves lives past the data
CONST = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, int)} | {k: g.CONST[k] for k in "FONDO ORO BLANCO".split()} | dict(GRIS=A4((110, 138, 162), 5), AZUL=A4((86, 140, 255), 2), LT=len(TITULO))
def program():
    t = Tejedor(CONST, MEMORIA, VARS, VTOPE, PEDIDOS); w = t.w
    w("; Generated by anillo.py from anillo.txt and geometria.txt. Do not edit by hand."); w("include '../escalon0/janax.inc'"); w(f"jfirst j2, 0{(CUARTO + 0xFFFF) & ~0xFFFF:X}h"); w("jldi j1, 1"); w("jcall f_todo"); w("jhalt")
    m = ast.Module([x for x in ast.parse(g.PROGRAMA).body if x.name in COMUNES], []); assert len(m.body) == len(COMUNES); t.teje(ast.unparse(m))
    t.teje(open(os.path.join(AQUI, 'anillo.txt'), encoding='utf-8').read()); return t
if __name__ == "__main__":
    t = program(); io.open(os.path.join(AQUI, "anillo.jsm"), "w", newline="\n").write("\n".join(t.o) + "\n")
    struct.pack_into('<q', DATOS, t.mem['limite'], int(argv[2]) if len(argv) > 2 else 0); DATOS[TIT:TIT+len(TITULO)] = TITULO
    io.open(os.path.join(argv[1], "anillo.datos"), "wb").write(DATOS); json.dump(t.mem, open(os.path.join(argv[1], "anillo.mapa.json"), "w")); print(len(t.o), "renglones;", hex(len(DATOS)), "de datos;", NPIX, "celdas de anillo")
