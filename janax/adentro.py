"""Writes adentro.jsm and adentro.datos: a walk INSIDE what was woven, on Janax's own screen.

The space: the plane of the compass (floor 11: L = 21, vortex A at x 5|6, B at 13|14, both at y 10|11) times a third
direction, on two layers joined by 12 folds (the Venn word of the bat's body). A place is (x, y, z, sheet, layer).
Every cell of the screen is a straight ray through the threads. Crossing a cut changes its sheet by the vortex's rule
(A: r -> 2r, B: r -> r+1 mod 9); entering a fold changes its layer. The bat's cry lights the threads by their true
distance in steps, through folds and vortices included. What is a choice, not a measure: the colours, the thickness of
the threads, and a fold drawn as a ball one enters. Usage: python adentro.py <out folder> [dump one frame of every n]
"""
import io, math, os, struct, sys
from collections import deque
L, XA, XB, YC = 21, 5, 13, 10
Q16 = 1 << 16; LL = L*Q16; FAR = LL//2         # the eye reaches half a turn of the space: one image of each thing
RHO = 0.42; W = round(0.035*Q16); RN = round(0.09*Q16); NEAR = round(0.12*Q16); TUBE2 = round(0.13**2*Q16); TAN = 0.9
FAST, FINE = 232, 696                          # cells a side while moving (a third) and when still
INF = 1 << 30
LETRA = [lambda r: r, lambda r: 2*r % 9, lambda r: 5*r % 9, lambda r: (r+1) % 9, lambda r: (r+8) % 9]
DOORS = [(s % L, s//L % L, s//L//L) for s in sorted(range(L**3), key=lambda k: ((k*2654435761) % 2**32, k))[:12]]
def cruza(x, y, dy):                           # the letter of the link (x, y) -> (x, y+dy)
    if dy == 1 and y == YC: return 2 if x <= XA else 3 if x > XB else 0
    if dy == -1 and y == YC+1: return 1 if x <= XA else 4 if x > XB else 0
    return 0
SIN, SQ, INV, LET, NB, DOOR, COLOR, TIT, TOUR = 0x2000, 0xB000, 0x24000, 0x2A000, 0x30000, 0xA8000, 0xC0000, 0xE0000, 0xEC000
DATEND = 0x100000                               # below 1 MiB: the SO silently drops the data past it
assert DATEND <= 1 << 20
DIST, COLA = 0x180000, 0x300000
DIR, T1, T2, OUT, RASTRO, ROOM = 0x480000, 0x1000000, 0x1400000, 0x1800000, 0x1A00000, 0x1C00000
LENTO, ESTELA, ESPERA = 3, 3, 33               # so that nothing flashes (destellos.py): a slow voyage, a cell moves 1/8 of the way a frame, 30 frames a second at most
Q, EV = 0x100, 0x200
names = ("x y z r c dentro yaw pitch n front target tour tlen lastx lasty fine frames shown fx fy fz rx ry rz ux uy uz sx sy cx cy cz cc "
         "dx dy dz ddx ddy ddz tc rc core ptr pout t1 t2 left px py pz x0 x1 y0 y1 hits drops oldy nx ny nz stepq row bx by bz col bfsn dump scale k0 k1 k2 ky rastro").split()
V = {n: 0x300 + 8*i for i, n in enumerate(names)}
HUE = {1: (255, 70, 70), 2: (255, 225, 60), 4: (70, 235, 90), 8: (60, 225, 240), 7: (90, 110, 255), 5: (245, 80, 235), 3: (235, 235, 235), 6: (165, 165, 165), 0: (110, 118, 130)}
FOG = [(4, 6, 16), (226, 236, 255)]
def color(bank, layer, mat, d, lev):
    base = HUE[mat] if mat < 9 else {9: (255, 255, 255), 10: (255, 170, 40), 11: (255, 190, 40), 12: (170, 80, 255), 13: (210, 225, 235), 14: FOG[layer], 15: (255, 255, 255)}[mat]
    if layer and mat < 10: base = tuple(b*0.62 for b in base) if mat < 9 else (40, 44, 70)
    sh = (1, .78, .6, .9)[d] * (.12 if bank else 1); a = max(0, 1 - (lev/62)**1.3)
    if mat == 15: a = max(a, .35)
    fog = tuple(f*(.35 if bank and layer else 1) for f in FOG[layer])
    if mat == 14: return tuple(round(f) for f in fog)
    return tuple(round(b*sh*a + f*(1-a)) for b, f in zip(base, fog))
def suave(a, b, n): n *= LENTO; return [a + (b-a)*(3*t*t - 2*t**3) for t in ((i+1)/n for i in range(n))]
def recorrido():                               # the opening voyage: (x, y, z, yaw, pitch, cry)
    P = []; z = 6.5; puerta = min((d for d in DOORS if 2 < d[2] < 19), key=lambda d: abs(d[0]-9.5) + abs(d[1]-10.5) + abs(d[2]-z))
    P += [(9.5, 10.5, z, 130, 0, i == 4) for i in range(38*LENTO)]
    def vuelta(cx, a0, n, look):
        n *= LENTO
        for i in range(n): a = a0 + 360*(i+1)/n; P.append((cx + 4*math.cos(math.radians(a)), 10.5 + 4*math.sin(math.radians(a)), z, a + look, 0, 0))
    vuelta(5.5, 0, 90, 130); vuelta(5.5, 360, 90, 130)
    y0 = P[-1][3] % 360
    for a in suave(y0, 310, 20): P.append((9.5, 10.5, z, a, 0, 0))
    vuelta(13.5, 180, 90, 130)
    dx, dy, dz = puerta[0]-9.5, puerta[1]-10.5, puerta[2]-z; h = math.hypot(dx, dy); yaw = math.degrees(math.atan2(dy, dx)); pit = math.degrees(math.atan2(dz, h)); n3 = math.sqrt(h*h+dz*dz)
    y0 = P[-1][3] % 360; yaw = y0 + (yaw-y0+180) % 360 - 180
    for a, b in zip(suave(y0, yaw, 25), suave(0, pit, 25)): P.append((9.5, 10.5, z, a, b, 0))
    for s in suave(0, n3+2.6, 80): P.append((9.5+dx*s/n3, 10.5+dy*s/n3, z+dz*s/n3, yaw, pit, 0))
    x, y, zz = P[-1][:3]
    for a, b in zip(suave(yaw, yaw+180, 35), suave(pit, -pit, 35)): P.append((x, y, zz, a, b, 0))
    P += [(x, y, zz, yaw+180, -pit, i == 6) for i in range(45)]
    return [(round((x % L)*Q16) % LL, round((y % L)*Q16) % LL, round((zz % L)*Q16) % LL, round(a*4096/360) % 4096, round(b*4096/360), int(c)) for x, y, zz, a, b, c in P]
def rumbo(r0, m):
    prev = {r0: ''}; q = deque([r0])
    while q:
        r = q.popleft()
        if r == m: return prev[r]
        for l, f in zip('AaBb', (1, 2, 3, 4)):
            s = LETRA[f](r)
            if s not in prev: prev[s] = prev[r] + l; q.append(s)
def datos(dump):
    d = bytearray(DATEND); q = lambda a, v: struct.pack_into('<q', d, a, v); P = recorrido()
    for i in range(4096): q(SIN+8*i, round(Q16*math.sin(2*math.pi*i/4096)))
    for i in range(12000): q(SQ+8*i, round(256*math.sqrt(i)))
    for i in range(2048): q(INV+8*i, round(Q16/math.sqrt(1+(i+.5)/1024)))
    for l in range(5):
        for r in range(9): q(LET+128*l+8*r, LETRA[l](r))
    s = 0
    for z in range(L):
        for y in range(L):
            for x in range(L):
                i = lambda x, y, z: ((z % L)*L + y % L)*L + x % L
                for k, (n, c) in enumerate(((i(x+1, y, z), 0), (i(x-1, y, z), 0), (i(x, y+1, z), cruza(x, y, 1)), (i(x, y-1, z), cruza(x, y, -1)), (i(x, y, z+1), 0), (i(x, y, z-1), 0))): q(NB+48*s+8*k, n*18 | c << 32)
                s += 1
    for k, (x, y, z) in enumerate(DOORS): q(DOOR+24*k, x*Q16); q(DOOR+24*k+8, y*Q16); q(DOOR+24*k+16, z*Q16); q(DOOR+0x400+8*(((z*L)+y)*L+x), 1)
    for b in range(2):
        for c in range(2):
            for m in range(16):
                for k in range(4):
                    for l in range(64): r, g, u = color(b, c, m, k, l); q(COLOR+8*((((b*2+c)*16+m)*4+k)*64+l), r | g << 8 | u << 16)
    for r in range(9):
        for c in range(2):
            for m in range(10):
                n = lambda r: r or 9; w = rumbo(r, m % 9) if m else ''
                b = f"Adentro · hoja {n(r)} de 9 · {'DEL OTRO LADO' if c else 'de este lado'}"
                if m: b += f" · brújula a la hoja {m}: " + ("ya estás" if not w else ' '.join({'A': 'dorado', 'a': 'dorado al revés', 'B': 'violeta', 'b': 'violeta al revés'}[l] for l in w))
                b += "    [flechas: andar · arrastrar: mirar · espacio: grito · 1 a 9: brújula · V: viaje]"; e = b.encode('latin-1'); a = TIT + 256*((r*2+c)*10+m); assert len(e) < 248, len(e); q(a, len(e)); d[a+8:a+8+len(e)] = e
    for i, p in enumerate(P):
        for k, v in enumerate(p): q(TOUR+48*i+8*k, v)
    assert TOUR + 48*len(P) < DATEND
    x, y, z, a, b, _ = P[0]
    for n, v in dict(x=x, y=y, z=z, yaw=a, pitch=b, r=1, c=0, dentro=0, n=FAST, front=-1, target=0, tour=0, tlen=len(P), lastx=-1, shown=-1, dump=dump).items(): q(V[n], v)
    return bytes(d)

o = []; w = o.append; Z = "j15"; lab = [0]
def nl(s="l"): lab[0] += 1; return f"{s}{lab[0]}"
def K(r, v):
    assert -0x8000 <= v < 1 << 31, v          # what two orders can load
    if -0x8000 <= v < 0x8000: w(f"jldi {r}, {v}")
    else: w(f"jldi {r}, {v >> 16}"); w(f"jshi {r}, {v & 0xFFFF}")
def G(r, n): w(f"jld {r}, {Z}, {V[n]}")
def P(r, n): w(f"jst {r}, {Z}, {V[n]}")
def op(k, d, a, b): w(f"j{k} {d}, {a}, {b}")
def S(n, v, t="j14"): K(t, v); P(t, n)
def req(kind, a, b, ans):
    K("j14", 1); w(f"jst j14, {Z}, {Q}"); K("j14", kind); w(f"jst j14, {Z}, {Q+8}"); w(f"jst {a}, {Z}, {Q+16}"); w(f"jst {b}, {Z}, {Q+24}"); K("j14", Q); w("jsys j14, j14"); w(f"jld {ans}, {Z}, {Q+32}")
def fmul(d, a, b, s="j12"): op("mul", d, a, b); op("sar", d, d, s)      # s holds 16
def program():
    w("; Generated by adentro.py. Do not edit by hand."); w("include '../escalon0/janax.inc'"); w(f"jfirst j1, 0{ROOM:X}h"); K(Z, 0)
    # ---- what moves it ----
    w("vuelta:"); w("jcall pintar")
    w("espera:"); G("j3", "tour"); G("j4", "tlen"); op("sub", "j3", "j3", "j4"); G("j4", "front"); K("j5", ESPERA); w("jjn j3, e_pide"); w("jjnn j4, e_pide")
    K("j5", 180); G("j4", "fine"); w("jjz j4, e_pide"); K("j5", -1)     # moving: soon; just stopped: the fine picture; then sleep
    w("e_pide:"); K("j6", EV); req(41, "j6", "j5", "j7"); w("jjn j7, salir"); w("jjnz j7, evento")
    G("j3", "tour"); G("j4", "tlen"); op("sub", "j5", "j3", "j4"); w("jjn j5, viaja"); G("j4", "front"); w("jjnn j4, onda"); G("j4", "fine"); w("jjnz j4, salir")
    S("n", FINE); S("fine", 1); w("jjmp vuelta")
    w("onda:"); w("jcall avanza_onda"); w("jjmp rapida")
    w("viaja:"); K("j4", 48); op("mul", "j4", "j3", "j4"); K("j5", TOUR); op("add", "j4", "j4", "j5")
    for k, n in enumerate(("nx", "ny", "nz", "yaw", "pitch")): w(f"jld j5, j4, {8*k}"); P("j5", n)
    w("jld j6, j4, 40"); P("j6", "hits"); K("j5", 1); op("add", "j3", "j3", "j5"); P("j3", "tour")
    w("jcall mover"); w("jcall avanza_onda"); G("j6", "hits"); w("jjz j6, rapida"); w("jcall grito")
    w("rapida:"); S("n", FAST); S("fine", 0); w("jjmp vuelta")
    w("avanza_onda:"); G("j4", "front"); w("jjn j4, ao_no"); K("j5", 1); op("add", "j4", "j4", "j5"); K("j5", 34); op("sub", "j5", "j4", "j5"); w("jjn j5, ao_si"); K("j4", -1); w("ao_si:"); P("j4", "front"); w("ao_no:"); w("jret")
    w("evento:"); w(f"jld j3, {Z}, {EV}"); w(f"jld j4, {Z}, {EV+8}"); w(f"jld j5, {Z}, {EV+16}"); w(f"jld j6, {Z}, {EV+24}")
    for t, l in ((5, "salir"), (1, "mira"), (2, "baja"), (4, "tecla")): K("j7", t); op("sub", "j7", "j7", "j3"); w(f"jjz j7, {l}")
    w("jjmp espera")
    w("baja:"); w("jcall a_pantalla"); P("j4", "lastx"); P("j5", "lasty"); w("jjmp espera")
    w("a_pantalla:"); G("j7", "scale"); w("jjn j4, ap_no"); op("mul", "j4", "j4", "j7"); op("mul", "j5", "j5", "j7"); w("ap_no:"); w("jret")
    w("mira:"); w("jjz j6, espera"); w("jjn j4, espera"); w("jcall a_pantalla"); G("j7", "lastx"); G("j8", "lasty"); P("j4", "lastx"); P("j5", "lasty"); w("jjn j7, espera"); w("jcall suelta")
    op("sub", "j7", "j4", "j7"); op("sub", "j8", "j5", "j8"); G("j9", "yaw"); op("add", "j9", "j9", "j7"); P("j9", "yaw"); G("j9", "pitch"); op("add", "j9", "j9", "j8"); w("jcall tope"); w("jjmp rapida")
    w("tope:"); K("j10", 1000); op("sub", "j11", "j10", "j9"); w("jjnn j11, t_1"); op("or", "j9", "j10", "j10"); w("t_1:"); op("add", "j11", "j10", "j9"); w("jjnn j11, t_2"); op("sub", "j9", Z, "j10"); w("t_2:"); P("j9", "pitch"); w("jret")
    w("suelta:"); G("j9", "tlen"); P("j9", "tour"); w("jret")            # the voyage ends when one takes the helm
    w("tecla:")
    for ks, l in (((38, 87), "k_ade"), ((40, 83), "k_atr"), ((37,), "k_izq"), ((39,), "k_der"), ((65,), "k_ai"), ((68,), "k_ad"), ((33, 82), "k_sube"), ((34, 70), "k_baja"), ((32,), "k_grito"), ((86,), "k_viaje")):
        for k in ks: K("j7", k); op("sub", "j7", "j7", "j6"); w(f"jjz j7, {l}")
    K("j7", 49); op("sub", "j3", "j6", "j7"); w("jjn j3, espera"); K("j7", 9); op("sub", "j8", "j3", "j7"); w("jjn j8, k_num"); K("j7", 48); op("sub", "j3", "j3", "j7"); w("jjn j3, espera"); K("j7", 9); op("sub", "j8", "j3", "j7"); w("jjnn j8, espera")
    w("k_num:"); K("j7", 1); op("add", "j3", "j3", "j7"); P("j3", "target"); w("jcall titulo"); w("jjmp espera")
    w("k_viaje:"); S("tour", 0)
    for k, n in enumerate(("x", "y", "z")): K("j4", TOUR); w(f"jld j5, j4, {8*k}"); P("j5", n)
    S("r", 1); S("c", 0); S("dentro", 0); S("front", -1); w("jjmp rapida")
    w("k_grito:"); w("jcall suelta"); w("jcall grito"); w("jjmp rapida")
    for l, s in (("k_izq", 48), ("k_der", -48)): w(l+":"); w("jcall suelta"); G("j9", "yaw"); K("j7", s); op("add", "j9", "j9", "j7"); P("j9", "yaw"); w("jjmp rapida")
    for l, v, s in (("k_ade", "f", 1), ("k_atr", "f", -1), ("k_ad", "r", 1), ("k_ai", "r", -1), ("k_sube", "z", 1), ("k_baja", "z", -1)):
        w(l+":"); w("jcall suelta"); w("jcall ejes"); K("j10", s*round(.16*Q16)); K("j12", 16)
        for a in "xyz":
            if v == "z": K("j9", Q16 if a == "z" else 0)
            else: G("j9", v+a)
            fmul("j9", "j9", "j10"); G("j8", a); op("add", "j9", "j9", "j8"); K("j7", LL); op("add", "j9", "j9", "j7"); op("div", "j8", "j9", "j7"); op("mul", "j8", "j8", "j7"); op("sub", "j9", "j9", "j8"); P("j9", "n"+a)
        w("jcall mover"); w("jjmp rapida")
    # one step from (x, y, z) to (nx, ny, nz), all in [0, L): the cut and the folds are the rules of the woven space
    w("mover:"); G("j3", "y"); G("j4", "ny"); K("j5", YC*Q16 + Q16//2); op("sub", "j6", "j3", "j5"); op("sub", "j7", "j4", "j5"); op("xor", "j8", "j6", "j7"); w("jjnn j8, m_puertas")
    op("sub", "j8", "j4", "j3"); K("j9", LL//2); op("add", "j10", "j8", "j9"); w("jjn j10, m_puertas"); op("sub", "j10", "j8", "j9"); w("jjnn j10, m_puertas")   # (the seam is not the cut)
    G("j9", "nx"); w("jcall letra"); w("jjnn j8, m_sube"); w("jcall letra_baja"); w("jjmp m_ap"); w("m_sube:"); w("jcall letra_sube")
    w("m_ap:"); G("j7", "r"); w("jcall aplica"); P("j7", "r")
    w("m_puertas:")
    for a in "xyz": G("j3", "n"+a); P("j3", a)
    K("j3", 12); K("j4", DOOR); K("j13", 0); K("j12", 16)
    w("jwhile j3"); K("j9", 0)
    for k, a in enumerate("xyz"):
        w(f"jld j5, j4, {8*k}"); G("j6", a); w("jcall cerca"); op("mul", "j5", "j5", "j5"); op("add", "j9", "j9", "j5")
    K("j6", 1); K("j5", 24); op("add", "j4", "j4", "j5"); K("j5", round(RHO*RHO*Q16)); op("shl", "j5", "j5", "j12"); op("sub", "j9", "j9", "j5"); w("jjnn j9, m_lejos"); op("or", "j13", "j3", "j3"); w("m_lejos:"); op("sub", "j3", "j3", "j6"); w("jwend")
    G("j5", "dentro"); P("j13", "dentro"); w("jjz j13, m_fin"); op("sub", "j5", "j5", "j13"); w("jjz j5, m_fin"); G("j5", "c"); K("j6", 1); op("xor", "j5", "j5", "j6"); P("j5", "c"); w("m_fin:"); w("jret")
    w("cerca:"); K("j7", LL + LL//2); op("sub", "j5", "j5", "j6"); op("add", "j5", "j5", "j7"); K("j7", LL); op("sub", "j8", "j5", "j7"); w("jjn j8, c_1"); op("or", "j5", "j8", "j8"); w("c_1:"); op("sub", "j8", "j5", "j7"); w("jjn j8, c_2"); op("or", "j5", "j8", "j8"); w("c_2:"); K("j7", LL//2); op("sub", "j5", "j5", "j7"); w("jret")   # j5 - j6, the nearest image
    # j9 = x where the row is crossed -> j10 = which cut: 0 none, 1 A, 2 B (j11: x from the seam)
    w("letra:"); K("j11", Q16//2); op("add", "j11", "j9", "j11"); K("j10", LL); op("sub", "j10", "j11", "j10"); w("jjn j10, le_1"); op("or", "j11", "j10", "j10"); w("le_1:"); K("j10", (XA+1)*Q16); op("sub", "j10", "j11", "j10"); w("jjnn j10, le_2"); K("j10", 1); w("jret"); w("le_2:"); K("j10", (XB+1)*Q16); op("sub", "j10", "j11", "j10"); w("jjn j10, le_3"); K("j10", 2); w("jret"); w("le_3:"); K("j10", 0); w("jret")
    w("letra_sube:"); w("jjz j10, ls_f"); K("j5", 1); op("add", "j10", "j10", "j5"); w("ls_f:"); w("jret")          # up: a (2), B (3)
    w("letra_baja:"); K("j5", 1); op("sub", "j5", "j10", "j5"); w("jjz j5, lb_f"); w("jjn j5, lb_f"); K("j10", 4); w("lb_f:"); w("jret")   # down: A (1), b (4)
    w("aplica:"); K("j5", 4); op("shl", "j10", "j10", "j5"); op("add", "j10", "j10", "j7"); K("j5", LET); w("jldx j7, j5, j10"); w("jret")
    # ---- the bat's cry: true steps from here, by the woven graph ----
    w("grito:"); K("j3", L**3*18); K("j4", DIST); K("j5", 99); K("j6", 8); K("j7", 1)
    w("jwhile j3"); w("jst j5, j4, 0"); op("add", "j4", "j4", "j6"); op("sub", "j3", "j3", "j7"); w("jwend")
    for a in "xyz": G("j4", a); w("jcall sitio"); P("j4", "p"+a)
    w("jcall indice"); G("j5", "c"); K("j6", 9); op("mul", "j5", "j5", "j6"); op("add", "j4", "j4", "j5"); G("j5", "r"); op("add", "j4", "j4", "j5")
    K("j0", DIST); K("j1", COLA); K("j2", 1); w("jst j4, j1, 0"); op("add", "j3", "j0", Z); K("j5", 3); op("shl", "j6", "j4", "j5"); op("add", "j6", "j6", "j0"); w(f"jst {Z}, j6, 0"); K("j3", 0)   # j3 head, j2 tail
    w("g_mas:"); op("sub", "j5", "j3", "j2"); w("jjz j5, g_fin"); w("jldx j4, j1, j3"); K("j5", 1); op("add", "j3", "j3", "j5"); w("jldx j6, j0, j4"); op("add", "j6", "j6", "j5")
    K("j5", 18); op("div", "j7", "j4", "j5"); op("mul", "j8", "j7", "j5"); op("sub", "j8", "j4", "j8"); K("j5", 9); op("sub", "j9", "j8", "j5"); K("j10", 0); w("jjn j9, g_c0"); K("j10", 9); op("or", "j8", "j9", "j9"); w("g_c0:")   # j7 site, j8 sheet, j10 9*layer
    K("j11", 48); op("mul", "j11", "j7", "j11"); K("j12", NB); op("add", "j11", "j11", "j12")
    for k in range(6):
        l = nl("g_"); w(f"jld j12, j11, {8*k}"); K("j13", 32)
        if k in (2, 3): op("shr", "j14", "j12", "j13"); op("shl", "j5", "j14", "j13"); op("sub", "j12", "j12", "j5"); K("j13", 4); op("shl", "j14", "j14", "j13"); op("add", "j14", "j14", "j8"); K("j13", LET); w("jldx j14, j13, j14"); op("add", "j12", "j12", "j14")
        else: op("add", "j12", "j12", "j8")
        op("add", "j12", "j12", "j10"); w("jldx j13, j0, j12"); op("sub", "j13", "j6", "j13"); w(f"jjnn j13, {l}"); w("jcall pone"); w(l+":")
    K("j12", DOOR+0x400); w("jldx j12, j12, j7"); w("jjz j12, g_mas"); K("j12", 9); op("sub", "j12", "j12", "j10"); op("add", "j12", "j12", "j8"); K("j13", 18); op("mul", "j13", "j13", "j7"); op("add", "j12", "j12", "j13"); w("jldx j13, j0, j12"); op("sub", "j13", "j6", "j13"); w("jjnn j13, g_mas"); w("jcall pone"); w("jjmp g_mas")
    w("g_fin:"); P("j2", "bfsn"); S("front", 0); w("jret")
    w("pone:"); K("j13", 3); op("shl", "j14", "j12", "j13"); op("add", "j14", "j14", "j0"); w("jst j6, j14, 0"); op("shl", "j14", "j2", "j13"); op("add", "j14", "j14", "j1"); w("jst j12, j14, 0"); K("j13", 1); op("add", "j2", "j2", "j13"); w("jret")
    w("sitio:"); K("j5", Q16//2 + LL); op("add", "j4", "j4", "j5"); K("j5", 16); op("shr", "j4", "j4", "j5"); K("j5", L); op("div", "j6", "j4", "j5"); op("mul", "j6", "j6", "j5"); op("sub", "j4", "j4", "j6"); w("jret")
    w("indice:"); K("j5", L); G("j4", "pz"); op("mul", "j4", "j4", "j5"); G("j6", "py"); op("add", "j4", "j4", "j6"); op("mul", "j4", "j4", "j5"); G("j6", "px"); op("add", "j4", "j4", "j6"); K("j5", 18); op("mul", "j4", "j4", "j5"); w("jret")
    w("titulo:"); G("j3", "r"); K("j4", 2); op("mul", "j3", "j3", "j4"); G("j4", "c"); op("add", "j3", "j3", "j4"); K("j4", 10); op("mul", "j3", "j3", "j4"); G("j4", "target"); op("add", "j3", "j3", "j4"); G("j4", "shown"); op("sub", "j4", "j4", "j3"); w("jjz j4, ti_f"); P("j3", "shown")
    K("j4", 8); op("shl", "j3", "j3", "j4"); K("j5", TIT); op("add", "j3", "j3", "j5"); w("jld j5, j3, 0"); op("add", "j3", "j3", "j4"); req(43, "j3", "j5", "j6"); w("ti_f:"); w("jret")
    # ---- the eye ----
    w("ejes:"); K("j3", 4095); K("j4", 1024); K("j5", SIN); K("j12", 16); G("j6", "yaw"); op("and", "j7", "j6", "j3"); w("jldx j8, j5, j7"); op("add", "j6", "j6", "j4"); op("and", "j7", "j6", "j3"); w("jldx j9, j5, j7"); G("j6", "pitch"); op("and", "j7", "j6", "j3"); w("jldx j10, j5, j7"); op("add", "j6", "j6", "j4"); op("and", "j7", "j6", "j3"); w("jldx j11, j5, j7")   # j8 sin yaw, j9 cos, j10 sin pitch, j11 cos
    fmul("j3", "j11", "j9"); P("j3", "fx"); fmul("j3", "j11", "j8"); P("j3", "fy"); P("j10", "fz"); P("j8", "rx"); op("sub", "j3", Z, "j9"); P("j3", "ry"); P(Z, "rz")
    fmul("j3", "j10", "j9"); op("sub", "j3", Z, "j3"); P("j3", "ux"); fmul("j3", "j10", "j8"); op("sub", "j3", Z, "j3"); P("j3", "uy"); P("j11", "uz"); w("jret")
    w("pintar:"); w("jcall titulo"); w("jcall ejes"); S("hits", 0); S("drops", 0)
    for n, a, v in (("k0", "x", XA), ("k1", "x", XB), ("k2", "x", L-1), ("ky", "y", YC)): K("j5", v*Q16 + Q16//2); G("j6", a); w("jcall cerca"); P("j5", n)   # the axes, from the eye
    G("j3", "n"); K("j4", FINE); op("div", "j4", "j4", "j3"); P("j4", "scale")
    # the rays' directions, of length one; no fold on any of them yet
    G("j3", "n"); K("j4", round(TAN*Q16)); op("div", "j13", "j4", "j3"); P("j13", "stepq")      # half a cell, Q16
    op("sub", "j3", Z, "j3"); K("j4", 1); op("add", "j3", "j3", "j4"); P("j3", "col"); op("sub", "j3", Z, "j3"); P("j3", "row"); K("j0", DIR); K("j1", T1); K("j2", T2)
    w("d_fila:"); G("j11", "n"); G("j10", "col"); P("j10", "x0")
    G("j9", "row"); K("j5", round(TAN*(1 << 24))); op("mul", "j9", "j9", "j5"); G("j5", "n"); w("jcall divs"); P("j9", "sy")            # v, Q24
    w("d_celda:"); G("j9", "x0"); K("j5", round(TAN*(1 << 24))); op("mul", "j9", "j9", "j5"); G("j5", "n"); w("jcall divs"); G("j8", "sy")
    K("j12", 12); op("sar", "j6", "j9", "j12"); op("mul", "j6", "j6", "j6"); op("sar", "j7", "j8", "j12"); op("mul", "j7", "j7", "j7"); op("add", "j6", "j6", "j7"); K("j12", 14); op("shr", "j6", "j6", "j12"); K("j7", INV); w("jldx j7, j7, j6")   # 1/length, Q16
    K("j12", 24)
    for k, a in enumerate("xyz"): G("j3", "r"+a); op("mul", "j3", "j3", "j9"); G("j4", "u"+a); op("mul", "j4", "j4", "j8"); op("add", "j3", "j3", "j4"); op("sar", "j3", "j3", "j12"); G("j4", "f"+a); op("add", "j3", "j3", "j4"); op("mul", "j3", "j3", "j7"); K("j4", 16); op("sar", "j3", "j3", "j4"); w(f"jst j3, j0, {8*k}")
    K("j3", INF); w("jst j3, j1, 0"); w("jst j3, j2, 0"); K("j3", 8); op("add", "j1", "j1", "j3"); op("add", "j2", "j2", "j3"); K("j3", 24); op("add", "j0", "j0", "j3")
    G("j3", "x0"); K("j4", 2); op("add", "j3", "j3", "j4"); P("j3", "x0"); K("j4", 1); op("sub", "j11", "j11", "j4"); w("jjnz j11, d_celda")
    G("j3", "row"); K("j4", 2); op("sub", "j3", "j3", "j4"); P("j3", "row"); G("j4", "n"); op("add", "j3", "j3", "j4"); w("jjnn j3, d_fila")
    # the folds: where each ray enters each ball
    K("j3", 12); P("j3", "left"); K("j3", DOOR); P("j3", "ptr")
    w("p_una:"); K("j12", 16); K("j13", 0); G("j4", "ptr")
    for k, a in enumerate("xyz"): w(f"jld j5, j4, {8*k}"); G("j6", a); w("jcall cerca"); P("j5", "c"+a); op("mul", "j5", "j5", "j5"); op("add", "j13", "j13", "j5")
    K("j5", round(RHO*RHO*Q16)); op("shl", "j5", "j5", "j12"); op("sub", "j13", "j13", "j5"); w("jjn j13, p_otra"); P("j13", "cc"); K("j5", FAR); op("mul", "j5", "j5", "j5"); op("sub", "j5", "j13", "j5"); w("jjnn j5, p_otra")
    def dot(d, v):
        K(d, 0)
        for a in "xyz": G("j5", "c"+a); G("j6", v+a); op("mul", "j5", "j5", "j6"); op("add", d, d, "j5")
        op("sar", d, d, "j12")
    dot("j7", "f"); K("j5", round(RHO*Q16)); op("add", "j5", "j5", "j7"); w("jjn j5, p_otra")
    G("j11", "n"); P(Z, "x0"); P("j11", "x1"); P(Z, "y0"); P("j11", "y1"); K("j5", Q16); op("sub", "j5", "j7", "j5"); w("jjn j5, p_ras")
    dot("j8", "r"); dot("j9", "u"); K("j5", round(RHO*Q16)); op("sub", "j10", "j7", "j5"); K("j5", round(1.7*RHO/2/TAN*Q16)); op("mul", "j5", "j5", "j11"); op("div", "j10", "j5", "j10"); K("j5", 2); op("add", "j10", "j10", "j5"); P("j10", "bx")
    for v, s, a, b in (("j8", 1, "x0", "x1"), ("j9", -1, "y0", "y1")):
        op("or", "j13", v, v); K("j5", round(Q16/2/TAN)); op("mul", "j13", "j13", "j5"); G("j5", "n"); op("mul", "j13", "j13", "j5"); op("sar", "j13", "j13", "j12")
        op("or", "j0", "j9", "j9"); op("or", "j9", "j13", "j13"); op("or", "j5", "j7", "j7"); w("jcall divs"); op("or", "j13", "j9", "j9"); op("or", "j9", "j0", "j0")
        if s < 0: op("sub", "j13", Z, "j13")
        G("j5", "n"); K("j6", 1); op("shr", "j6", "j5", "j6"); op("add", "j13", "j13", "j6"); G("j10", "bx"); op("sub", "j6", "j13", "j10"); op("add", "j13", "j13", "j10")
        l = nl(); w(f"jjn j6, {l}"); P("j6", a); w(l+":"); l = nl(); op("sub", "j6", "j5", "j13"); w(f"jjn j6, {l}"); P("j13", b); w(l+":")
    w("p_ras:"); G("j11", "y0")
    w("p_fila:"); G("j5", "y1"); op("sub", "j5", "j11", "j5"); w("jjnn j5, p_otra"); G("j10", "x0")
    G("j5", "n"); op("mul", "j9", "j11", "j5"); op("add", "j9", "j9", "j10"); K("j5", 3); op("shl", "j8", "j9", "j5"); K("j5", 24); op("mul", "j9", "j9", "j5"); K("j5", DIR); op("add", "j9", "j9", "j5")
    G("j0", "cx"); G("j1", "cy"); G("j2", "cz"); G("j3", "cc")
    w("p_celda:"); G("j5", "x1"); op("sub", "j5", "j10", "j5"); w("jjnn j5, p_sigfila")
    w("jld j5, j9, 0"); op("mul", "j5", "j5", "j0"); w("jld j6, j9, 8"); op("mul", "j6", "j6", "j1"); op("add", "j5", "j5", "j6"); w("jld j6, j9, 16"); op("mul", "j6", "j6", "j2"); op("add", "j5", "j5", "j6"); op("sar", "j5", "j5", "j12"); w("jjn j5, p_sig")
    op("mul", "j6", "j5", "j5"); op("sub", "j6", "j6", "j3"); w("jjn j6, p_sig"); op("shr", "j6", "j6", "j12"); K("j7", 11999); op("sub", "j7", "j7", "j6"); w("jjnn j7, p_tab"); K("j6", 11999); w("p_tab:")
    K("j7", SQ); w("jldx j7, j7, j6"); op("sub", "j5", "j5", "j7"); K("j7", 1); op("shr", "j5", "j5", "j7"); op("shl", "j5", "j5", "j7"); K("j7", round(.14*RHO*RHO*Q16)); op("sub", "j7", "j6", "j7"); w("jjnn j7, p_nob"); K("j7", 1); op("or", "j5", "j5", "j7"); w("p_nob:")
    K("j6", T1); op("add", "j6", "j6", "j8"); w("jld j7, j6, 0"); op("sub", "j13", "j5", "j7"); w("jjnn j13, p_seg"); w("jst j5, j6, 0"); op("or", "j5", "j7", "j7"); w("p_seg:"); K("j6", T2); op("add", "j6", "j6", "j8"); w("jld j7, j6, 0"); op("sub", "j13", "j5", "j7"); w("jjnn j13, p_sig"); w("jst j5, j6, 0")
    K("j6", INF); op("sub", "j7", "j7", "j6"); w("jjz j7, p_sig"); K("j6", 1); w(f"jldadd j6, {Z}, {V['drops']}")
    w("p_sig:"); K("j5", 24); op("add", "j9", "j9", "j5"); K("j5", 8); op("add", "j8", "j8", "j5"); K("j5", 1); op("add", "j10", "j10", "j5"); w("jjmp p_celda")
    w("p_sigfila:"); K("j5", 1); op("add", "j11", "j11", "j5"); w("jjmp p_fila")
    w("p_otra:"); G("j4", "ptr"); K("j5", 24); op("add", "j4", "j4", "j5"); P("j4", "ptr"); G("j3", "left"); K("j5", 1); op("sub", "j3", "j3", "j5"); P("j3", "left"); w("jjnz j3, p_una")
    # the picture: every cell is a particle; its header and bits, then the rays write the colours in order
    K("j3", OUT); K("j4", 0x4542554E); w("jst j4, j3, 0"); w("jst "+Z+", j3, 8"); w("jst "+Z+", j3, 16"); w("jst "+Z+", j3, 24")
    G("j5", "n")
    for a, v in ((4, 3), (7, 0x80), (8, 0x3F), (11, 1), (14, 0x80), (15, 0x3F)): K("j4", v); w(f"jstb j4, j3, {a}")
    K("j6", 8); op("shr", "j7", "j5", "j6")
    for a in (24, 26): w(f"jstb j5, j3, {a}"); w(f"jstb j7, j3, {a+1}")
    op("mul", "j5", "j5", "j5"); K("j6", 3); op("shr", "j5", "j5", "j6"); K("j6", 28); op("add", "j3", "j3", "j6"); K("j6", 255); K("j7", 1)
    w("jwhile j5"); w("jstb j6, j3, 0"); op("add", "j3", "j3", "j7"); op("sub", "j5", "j5", "j7"); w("jwend"); P("j3", "pout")
    G("j3", "n"); op("mul", "j3", "j3", "j3"); P("j3", "left"); K("j3", DIR); P("j3", "ptr"); K("j3", T1); P("j3", "bx")
    K("j14", 16)                              # from here on: j14 = 16
    w("rayo:"); G("j3", "ptr"); K("j12", Q16-1)
    for i, a in enumerate("xyz"):             # j0 j1 j2: the next plane across each direction; dd: between two of them
        t = f"j{i}"; l1, l2, l3 = nl(), nl(), nl()
        w(f"jld j4, j3, {8*i}"); w(f"jjnz j4, {l1}"); K("j4", 1); w(l1+":"); P("j4", "d"+a); G("j5", a); op("and", "j6", "j5", "j12"); w(f"jjn j4, {l2}"); K("j7", Q16); op("sub", "j6", "j7", "j6"); w(f"jjmp {l3}"); w(l2+":"); op("sub", "j4", Z, "j4"); w(l3+":")
        K("j7", 1); K("j8", 32); op("shl", "j7", "j7", "j8"); op("div", "j7", "j7", "j4"); P("j7", "dd"+a); op("mul", t, "j6", "j7"); op("shr", t, t, "j14")
        K("j8", NEAR); op("sub", "j8", t, "j8"); l = nl(); w(f"jjnn j8, {l}"); op("add", t, t, "j7"); w(l+":")
    # the row of the vortices: when, at which x, which letter, and whether a core is there
    G("j4", "y"); K("j5", YC*Q16+Q16//2); G("j6", "dy"); w("jjn j6, v_baja"); op("sub", "j7", "j5", "j4"); w("jjn j7, v_m"); w("jjnz j7, v_ok"); w("v_m:"); K("j8", LL); op("add", "j7", "j7", "j8"); w("jjmp v_ok")
    w("v_baja:"); op("sub", "j7", "j4", "j5"); w("jjnn j7, v_ok"); K("j8", LL); op("add", "j7", "j7", "j8"); w("v_ok:")
    G("j8", "ddy"); op("mul", "j7", "j7", "j8"); op("shr", "j7", "j7", "j14"); K("j11", FAR); P(Z, "rc"); P(Z, "core"); op("sub", "j8", "j7", "j11"); w("jjnn j8, v_nunca"); P("j7", "tc")
    G("j8", "dx"); op("mul", "j9", "j8", "j7"); op("sar", "j9", "j9", "j14"); G("j5", "x"); op("add", "j9", "j9", "j5"); K("j5", LL); op("add", "j9", "j9", "j5"); op("sub", "j10", "j9", "j5"); w("jjn j10, v_x"); op("or", "j9", "j10", "j10"); w("v_x:"); op("sub", "j10", "j9", "j5"); w("jjn j10, v_x2"); op("or", "j9", "j10", "j10"); w("v_x2:")
    w("jcall letra"); G("j6", "dy"); w("jjn j6, v_lb"); w("jcall letra_sube"); w("jjmp v_l"); w("v_lb:"); w("jcall letra_baja"); w("v_l:"); P("j10", "rc")
    w("jjmp v_fin"); w("v_nunca:"); K("j7", INF); P("j7", "tc"); w("v_fin:"); K("j11", FAR)     # (letra used j11)
    # the cores: how near the ray passes to each axis, and where; the nearest one hides the others
    G("j6", "dx"); G("j7", "dy"); op("mul", "j8", "j6", "j6"); op("mul", "j9", "j7", "j7"); op("add", "j8", "j8", "j9"); op("shr", "j8", "j8", "j14"); K("j9", TUBE2); op("mul", "j9", "j9", "j8")
    for k in range(3):
        l = nl(); G("j4", f"k{k}"); G("j5", "ky"); op("mul", "j10", "j4", "j7"); op("mul", "j3", "j5", "j6"); op("sub", "j10", "j10", "j3"); op("sar", "j10", "j10", "j14"); op("mul", "j10", "j10", "j10"); op("sub", "j10", "j10", "j9"); w(f"jjnn j10, {l}")
        op("mul", "j4", "j4", "j6"); op("mul", "j5", "j5", "j7"); op("add", "j4", "j4", "j5"); w(f"jjn j4, {l}"); op("div", "j4", "j4", "j8"); op("sub", "j5", "j4", "j11"); w(f"jjnn j5, {l}"); op("or", "j11", "j4", "j4"); K("j5", 11+k); P("j5", "core"); w(l+":")
    K("j13", W); K("j10", 2*W)
    # plane by plane: a thread is where the ray meets a plane near a line of the lattice
    w("sig:"); op("sub", "j3", "j0", "j1"); w("jjn j3, s_x"); op("sub", "j3", "j1", "j2"); w("jjn j3, plano1"); w("jjmp plano2"); w("s_x:"); op("sub", "j3", "j0", "j2"); w("jjnn j3, plano2")
    for i, a in enumerate("xyz"):
        t = f"j{i}"; b, c = [q for q in "xyz" if q != a]
        w(f"plano{i}:"); op("sub", "j3", t, "j11"); w("jjnn j3, nada"); op("or", "j4", t, t); G("j3", "dd"+a); op("add", t, t, "j3")
        G("j5", "d"+b); op("mul", "j5", "j5", "j4"); op("sar", "j5", "j5", "j14"); G("j3", b); op("add", "j5", "j5", "j3"); op("add", "j7", "j5", "j13"); op("and", "j7", "j7", "j12"); op("sub", "j7", "j7", "j10"); w(f"jjn j7, h{i}b")
        G("j6", "d"+c); op("mul", "j6", "j6", "j4"); op("sar", "j6", "j6", "j14"); G("j3", c); op("add", "j6", "j6", "j3"); op("add", "j7", "j6", "j13"); op("and", "j7", "j7", "j12"); op("sub", "j7", "j7", "j10"); w("jjnn j7, sig")
        K("j9", "xyz".index(b)); op("or", "j6", "j5", "j5"); w("jjmp hilo")            # near a line of c: the thread runs along b
        w(f"h{i}b:"); G("j6", "d"+c); op("mul", "j6", "j6", "j4"); op("sar", "j6", "j6", "j14"); G("j3", c); op("add", "j6", "j6", "j3"); K("j9", "xyz".index(c)); w("jjmp hilo")
    # j4 distance, j6 where along the thread, j9 its direction -> j8 material (its sheet, or a point)
    w("hilo:"); K("j7", RN); op("add", "j7", "j7", "j6"); op("and", "j7", "j7", "j12"); K("j3", 2*RN); op("sub", "j7", "j7", "j3"); K("j8", 14); w("jjnn j7, hi_no"); K("j8", 9); w("hi_no:"); w("jjmp color")
    w("nada:"); op("or", "j4", "j11", "j11"); K("j9", 0); G("j8", "core"); w("jjnz j8, color"); K("j8", 15)       # 15 here: nothing
    w("color:"); G("j7", "r"); G("j3", "tc"); op("sub", "j3", "j3", "j4"); w("jjnn j3, co_r"); G("j10", "rc"); w("jcall aplica"); w("co_r:")    # j7 = the sheet there
    G("j3", "bx"); w("jld j5, j3, 0"); K("j6", T2-T1); op("add", "j6", "j6", "j3"); w("jld j6, j6, 0"); K("j10", 8); op("add", "j3", "j3", "j10"); P("j3", "bx"); G("j10", "c"); K("j13", 1)
    for q, l in (("j5", "co_1"), ("j6", "co_1")): op("sub", "j3", q, "j4"); w(f"jjnn j3, {l}"); op("and", "j3", q, "j13"); w(f"jjnz j3, borde{q}"); op("xor", "j10", "j10", "j13")
    w("jjmp co_1")
    for q in ("j5", "j6"): w(f"borde{q}:"); op("or", "j4", q, q); K("j8", 10); K("j9", 0); w("jjmp co_1")
    w("co_1:"); K("j11", 0); G("j3", "front"); w("jjn j3, co_2"); K("j5", 9); op("sub", "j5", "j8", "j5"); w("jjz j5, co_o"); K("j5", 14); op("sub", "j5", "j8", "j5"); w("jjnz j5, co_2")
    w("co_o:"); P("j4", "sx"); P("j7", "sy"); P("j8", "bz"); P("j9", "col")
    for a in "xyz": G("j5", "d"+a); G("j4", "sx"); op("mul", "j4", "j4", "j5"); op("sar", "j4", "j4", "j14"); G("j5", a); op("add", "j4", "j4", "j5"); w("jcall sitio"); P("j4", "p"+a)
    w("jcall indice"); K("j5", 9); op("mul", "j5", "j5", "j10"); op("add", "j5", "j5", "j4"); G("j7", "sy"); op("add", "j5", "j5", "j7"); K("j6", DIST); w("jldx j5, j6, j5"); G("j4", "sx"); G("j8", "bz"); G("j9", "col"); G("j3", "front"); op("sub", "j5", "j3", "j5"); w("jjnn j5, co_y"); K("j11", 2); w("jjmp co_2")   # not reached yet: dark
    w("co_y:"); K("j6", 2); op("sub", "j5", "j5", "j6"); w("jjnn j5, co_2"); K("j8", 15); w("jjmp co_3")             # the front itself
    w("co_2:"); K("j5", 14); op("sub", "j5", "j8", "j5"); w("jjn j5, co_3"); w("jjz j5, co_h"); K("j8", 14); w("jjmp co_3"); w("co_h:"); op("or", "j8", "j7", "j7"); w("co_3:")
    op("add", "j11", "j11", "j10"); K("j5", 4); op("shl", "j11", "j11", "j5"); op("add", "j11", "j11", "j8"); K("j5", 2); op("shl", "j11", "j11", "j5"); op("add", "j11", "j11", "j9"); K("j5", 6); op("shl", "j11", "j11", "j5"); op("mul", "j4", "j4", "j5"); op("shr", "j4", "j4", "j14"); op("add", "j11", "j11", "j4"); K("j5", COLOR); w("jldx j5, j5, j11")
    G("j3", "pout"); K("j4", 8); w("jstb j5, j3, 0"); op("shr", "j5", "j5", "j4"); w("jstb j5, j3, 1"); op("shr", "j5", "j5", "j4"); w("jstb j5, j3, 2"); K("j4", 3); op("add", "j3", "j3", "j4"); P("j3", "pout")
    G("j3", "ptr"); K("j4", 24); op("add", "j3", "j3", "j4"); P("j3", "ptr"); G("j3", "left"); K("j4", 1); op("sub", "j3", "j3", "j4"); P("j3", "left"); w("jjnz j3, rayo")
    K("j3", OUT); G("j4", "pout"); op("sub", "j4", "j4", "j3")
    G("j5", "dump"); w("jjz j5, pi_fin"); G("j6", "frames"); op("div", "j7", "j6", "j5"); op("mul", "j7", "j7", "j5"); op("sub", "j7", "j7", "j6"); w("jjnz j7, pi_fin")
    # a dumped frame: where the eye is, in the 8 numbers before its picture
    K("j8", 0x400000)
    for k, n in enumerate(("x", "y", "z", "yaw", "pitch", "r", "c", "front")): G("j9", n); w(f"jst j9, j8, {8*k}")
    K("j9", 64); req(1, "j8", "j9", "j5"); req(1, "j3", "j4", "j5")
    w("pi_fin:"); w("jcall estela"); K("j3", OUT); G("j4", "pout"); op("sub", "j4", "j4", "j3"); req(40, "j3", "j4", "j5"); w("jjn j5, mal"); K("j3", 1); w(f"jldadd j3, {Z}, {V['frames']}"); w("jret")
    # the trail: what is shown goes only a part of the way to the picture just drawn; it starts anew after the fine picture
    w("estela:"); G("j3", "rastro"); G("j4", "fine"); w("jjz j4, es_va"); S("rastro", 0); w("jret")
    w("es_va:"); S("rastro", 1); K("j4", OUT + 28 + FAST*FAST//8); K("j5", RASTRO); K("j6", 3*FAST*FAST); K("j10", 8); K("j11", 1); K("j12", ESTELA)
    w("jwhile j6"); w("jldb j7, j4, 0"); op("shl", "j7", "j7", "j10"); w("jjz j3, es_nueva"); w("jld j8, j5, 0"); op("sub", "j7", "j7", "j8"); op("sar", "j7", "j7", "j12"); op("add", "j7", "j7", "j8"); w("es_nueva:")
    w("jst j7, j5, 0"); op("shr", "j7", "j7", "j10"); w("jstb j7, j4, 0"); op("add", "j4", "j4", "j11"); op("add", "j5", "j5", "j10"); op("sub", "j6", "j6", "j11"); w("jwend"); w("jret")
    # j9 / j5 with sign (j5 > 0): j9
    w("divs:"); w("jjnn j9, dv_p"); op("sub", "j9", Z, "j9"); op("div", "j9", "j9", "j5"); op("sub", "j9", Z, "j9"); w("jret"); w("dv_p:"); op("div", "j9", "j9", "j5"); w("jret")
    w("salir:"); G("j0", "frames"); G("j1", "r"); G("j2", "c"); w("jhalt"); w("mal:"); K("j0", 0xBAD); w("jhalt")
if __name__ == "__main__":
    program(); here = os.path.dirname(os.path.abspath(__file__))
    io.open(os.path.join(here, "adentro.jsm"), "w", newline="\n").write("\n".join(o) + "\n")
    io.open(os.path.join(sys.argv[1], "adentro.datos"), "wb").write(datos(int(sys.argv[2]) if len(sys.argv) > 2 else 0))
    print(len(o), "lineas;", len(recorrido()), "cuadros de viaje; puertas", DOORS)
