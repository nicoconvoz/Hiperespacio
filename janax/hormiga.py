"""Writes hormiga.jsm and hormiga.datos: the ant that breaks at each door and walks home, on Janax.

Idea: Nicolas Astorga: from the inside out, from the outside in, and what joins them. The leftovers turn round where they stand and the same
doors put the ant together again. Which ones should turn first, by the biggest difference between the two waves of a cell, is Yui's rule.
Usage: python hormiga.py <out folder> [last frame] [script of events: frame,kind,x,y,extra;...]
"""
import ast, io, json, math, os, struct, sys
argv, sys.argv = sys.argv, ['x']
import suena
from suena import g, clave, COMUNES, Tejedor
sys.argv = argv; AQUI, W, H, A4 = g.AQUI, g.W, g.H, g.A4
NODOS, CX, CY, RADIO, GRUESO, INSTRUMENTO, COMPAS, REPOSO, PROMESA = 1024, 340, 376, 232, 44, 11, 420, 30, 400     # a beat (thousandths of a second) and the pictures it takes to settle are choices
LARGO = 395                                     # cells a picture when it walks fast: the golden part of a turn, so that the ant is never seen twice at the same places
PEDIDOS, EV, VARS, TIT, VTOPE = 0x100, 0x200, 0x600, 0x400, 0x1C00
OPCIONES = (2, 3, 4, 6, 10); libre = VTOPE
def lugar(n):
    global libre
    a = libre; libre += (n+7) & ~7; return a
BICHO, CELDAS, NIVELES, VERDE, NARANJA, TINTA, BOTONES, FRASES, GRANDES, CHICAS, CANTO, CLAVES, LINEAS, CABEZA, GUION = lugar(8*NODOS), lugar(8*NODOS*len(OPCIONES)), lugar(40), lugar(8*64), lugar(8*64), lugar(256), lugar(80*30), lugar(40), lugar(96), lugar(96), lugar(24), lugar(16*64), lugar(24*30), lugar(32), lugar(40*100)
DIARIO, TOCADAS = lugar(8*128), lugar(64); POZO = libre
def nivel(i, N): i = min(i, 1023-i); return next(k for k in range(1, N+1) if k == N or i < 512 - (512 >> k))     # the floor of a cell
def bicho(): f = lambda x: math.exp(-(x/12)**2/2); return [round(2**30*(f(i-129)-f(i-127))) for i in range(NODOS)]
HORMIGA = bicho(); UNIDAD = sum((x >> 8)**2 << 9 for x in HORMIGA)//10**6; ESCALA = (max(HORMIGA) >> 8)*724//16128 + 1     # a millionth of its energy; its peak is the brightest
def pixeles():                                  # the right half of the band: cell of the screen, cell of the ring, twice the distance to the middle line, jump to its mirror, outside or inside
    o = []; t = RADIO + GRUESO
    for y in range(CY-t, CY+t+1):
        for x in range(CX, CX+t+1):
            r = math.hypot(x-CX, y-CY)
            if abs(r-RADIO) <= GRUESO: o.append(y*W + x | min(511, int(math.atan2(x-CX, y-CY)/math.pi*512)) << 24 | round(2*abs(r-RADIO)) << 34 | 2*(x-CX) << 41 | (r >= RADIO) << 51)
    return o
PIX = pixeles(); NPIX = len(PIX); BOT = []
def fila(y, bs, ancho=290, hueco=6, alto=28):
    b = (ancho - hueco*(len(bs)-1))//len(bs)
    for i, (a, v, s) in enumerate(bs): BOT.append((704 + i*(b+hueco), y, b, alto, a, v, s))
fila(38, [(3, i, str(n)) for i, n in enumerate(OPCIONES)]); fila(110, [(4, n, str(n)) for n in (1, 7, 14, 60, 93)]); fila(182, [(6, n, s) for n, s in ((1024, "Todos"), (768, "3 de 4"), (512, "La mitad"), (256, "1 de 4"))])
fila(254, [(7, 0, "Diferencia"), (7, 1, "Energía"), (7, 2, "Desde la base")]); fila(326, [(1, 0, "¡A casa!")], alto=36); fila(440, [(8, 0, "Otra vez"), (2, 0, "Pausa")]); fila(512, [(5, 1, "Con sonido"), (5, 0, "Sin sonido")])
TEXTOS = [(14, 6, "La hormiga vuelve a casa"), (704, 14, "Cuántos pisos tiene cada torre"), (704, 86, "Cuántas vueltas sale a caminar"), (704, 158, "Cuántos restos se dan vuelta"), (704, 230, "Quiénes giran primero"), (704, 302, "Que cada resto se dé vuelta donde está"),
    (704, PROMESA, "Por la cuenta, va a volver el"), (704, 488, "El sonido"), (704, 562, "Verde camina para un lado; naranja, para el otro."), (704, 582, "En cada puerta una parte rebota y otra sigue."), (704, 602, "Diferencia: primero los lugares donde verde y"), (704, 620, "naranja son más distintos. La regla es de Yui."), (704, 652, "La primera y la última vuelta van despacio."),
    (CX-62, CY-62, "Se parece a la hormiga"), (CX-36, CY+34, "Vuelta"), (CX-24, CY-RADIO+58, "La punta"), (CX-22, CY+RADIO-76, "La base"), (CX+212, CY+196, "Casa")]
NL = len(TEXTOS); NB = len(BOT); DICE = ("Sale entera, y en cada puerta se rompe un poco más", "Se desparramó, pero no se perdió nada. Tocá «¡A casa!»", "Los restos desandan el camino por las mismas puertas", "¡Volvió entera! Sin perder ni un numerito", "Volvió lo que pudieron traer los que giraron")
def mezcla(a, b, k): return [round(x + (y-x)*k) for x, y in zip(a, b)]
def tablas():
    b = bytearray(0x80000 + POZO + 8*NPIX); q = lambda a, *v: struct.pack_into(f'<{len(v)}q', b, a, *[int(x) for x in v]); pozo = [POZO]
    def letra(s, f):
        w, v = g.letras(s, f); a = pozo[0]; q(a, len(v), *[c << 4 | t for c, t in v]); pozo[0] += 8*(len(v)+1); return w, a
    q(BICHO, *HORMIGA); q(NIVELES, *OPCIONES); q(CANTO, *(round((w-.4)/.06) for w in (1., 1.48, 1.96)))
    for i in range(64): w = .4 + .06*i; q(CLAVES + 16*i, *clave(4*w*w)); q(VERDE + 8*i, A4(mezcla((20, 30, 44), (91, 248, 214), (i/63)**.5), 1)); q(NARANJA + 8*i, A4(mezcla((20, 30, 44), (255, 170, 100), (i/63)**.5), 1))
    for j, N in enumerate(OPCIONES):            # each cell: its thread, the root of it, and how wide it is drawn
        q(CELDAS + 8*NODOS*j, *[1 << 10-k | round(1024*2**(-k/2)) << 10 | max(3, 2*GRUESO >> k-1) << 20 for k in (nivel(i, N) for i in range(NODOS))])
    for i in range(16): q(TINTA + 8*i, A4(mezcla(g.FONDO, (230,)*3, i/15), 6)); q(TINTA + 128 + 8*i, A4(mezcla(g.ORO, (20,)*3, i/15), 6))
    for i, (x, y, w, h, a, v, s) in enumerate(BOT): tw, p = letra(s, g.FUENTE(18, True) if a == 1 else g.FUENTE(13)); assert tw <= w, s; q(BOTONES + 80*i, x, y, w, h, a, v, p, x + (w-tw)//2, y + 4, 0)
    q(GRANDES, *[letra(c, g.FUENTE(46))[1] for c in "0123456789,%"]); q(CHICAS, *[letra(c, g.FUENTE(15, True))[1] for c in "0123456789,%"]); q(FRASES, *[letra(s, g.FUENTE(16))[1] for s in DICE])
    for i, (x, y, s) in enumerate(TEXTOS): w, p = letra(s, g.FUENTE(34, True) if y == 6 else g.FUENTE(13, y < 500 and x > 700)); assert x + w <= W, (s, w); q(LINEAS + 24*i, p, x, y)
    e = [[int(x) for x in e.split(',')] for e in argv[3].split(';')] if len(argv) > 3 and argv[3] else []
    for i, v in enumerate(e + [[-1]*5]): q(GUION + 40*i, *v)
    global PIXELES
    PIXELES = pozo[0]; q(PIXELES, *PIX); pozo[0] += 8*NPIX
    b[CABEZA:CABEZA+32] = g.DATOS[g.CABEZA:g.CABEZA+32]; assert pozo[0] <= 1 << 20, 'Janax reads no more than 1 MiB of data'; return b[:pozo[0]]
MEMORIA = "limite pisos opc vueltas cuantos regla tabla corre tramo pasos fase queda canta es dira prometio num cifras avance sonido son fuerte lado canal sones pk pa pb pr giros pausa cuadros gui resto sucio tx0 ty0 tx1 ty1 tc ancho et ex ey ee fila tinta vivo bx by bw bh".split()
TITULO = "La hormiga vuelve a casa    [tocar un botón · enter: a casa · espacio: pausa]".encode("latin-1")
DATOS = tablas(); PINTURA = (len(DATOS) + 0xFFFF) & ~0xFFFF; SALIDA = PINTURA + 8*W*H; DER = (SALIDA + 28 + W*H//8 + 3*W*H + 0xFFFF) & ~0xFFFF; IZQU, NUEVA, VAL, DIF, ESTELA, TONO, CUARTO = (DER + 8*NODOS*k for k in (1, 2, 4, 5, 6, 8, 10))     # what moves lives past the data
CONST = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, int)} | {k: g.CONST[k] for k in "FONDO ORO BLANCO".split()} | dict(LT=len(TITULO))
def program():
    t = Tejedor(CONST, MEMORIA, VARS, VTOPE, PEDIDOS); w = t.w
    w("; Generated by hormiga.py from hormiga.txt and geometria.txt. Do not edit by hand."); w("include '../escalon0/janax.inc'"); w(f"jfirst j2, 0{(CUARTO + 0xFFFF) & ~0xFFFF:X}h"); w("jldi j1, 1"); w("jcall f_todo"); w("jhalt")
    m = ast.Module([x for x in ast.parse(g.PROGRAMA).body if x.name in COMUNES], []); assert len(m.body) == len(COMUNES); t.teje(ast.unparse(m))
    t.teje(open(os.path.join(AQUI, 'hormiga.txt'), encoding='utf-8').read()); return t
if __name__ == "__main__":
    t = program(); io.open(os.path.join(AQUI, "hormiga.jsm"), "w", newline="\n").write("\n".join(t.o) + "\n")
    struct.pack_into('<q', DATOS, t.mem['limite'], int(argv[2]) if len(argv) > 2 else 0); DATOS[TIT:TIT+len(TITULO)] = TITULO
    io.open(os.path.join(argv[1], "hormiga.datos"), "wb").write(DATOS); json.dump(t.mem, open(os.path.join(argv[1], "hormiga.mapa.json"), "w")); print(len(t.o), "renglones;", hex(len(DATOS)), "de datos;", NPIX, "celdas de anillo")
