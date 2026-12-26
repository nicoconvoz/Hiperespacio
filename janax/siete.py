"""Writes siete.jsm and siete.datos: the seventh dimension, woven on Janax's own screen with the loom of dimensiones.py.

Two points a side: a point, a line, a square, a cube, and on to the seventh direction (128 points, 448 threads). What
is seen is always a straight shadow: each direction is an arrow in our space, and a point is the sum of its arrows. From
the fourth on, a new direction starts end-on, unseen, and the whole figure turns until it shows; the shadow of every
step is exact (its three rows stay perpendicular and of length 1). The last one looks along the seven at once, evenly.
Usage: python siete.py <out folder> [dump one frame of every 2^k]
"""
import io, math, os, sys
import dimensiones as d
D = 7; ONE = 1 << 14
MAT, COLS, END = 0xA000, 0x1D000, 0x1D000
def suave(t): return t*t*(3-2*t)
def filas(n):                                  # the even look along n >= 3 directions: cos and sin of pi k/n, and the next harmonic
    R = [[math.cos(math.pi*k/n) for k in range(n)], [math.sin(math.pi*k/n) for k in range(n)], [math.cos(3*math.pi*k/n) for k in range(n)]]
    return [[v/math.sqrt(sum(x*x for x in r)) for v in r] + [0]*(D-n) for r in R]
def derecha(M):                                # rows made perpendicular and of length 1
    R = []
    for r in M:
        for q in R: p = sum(a*b for a, b in zip(r, q)); r = [a-p*b for a, b in zip(r, q)]
        l = math.sqrt(sum(a*a for a in r)); assert l > 0.3, "the turn collapses"
        R.append([a/l for a in r])
    return R
def parecida(M, n):                            # the look along n directions nearest to M: turned on the screen, and its arrows dealt again
    E, best = filas(n), None
    for g in range(4*n):
        c, s = math.cos(math.pi*g/(2*n)), math.sin(math.pi*g/(2*n))
        T = [[c*a-s*b for a, b in zip(E[0], E[1])], [s*a+c*b for a, b in zip(E[0], E[1])], E[2]]
        dot = [[sum(M[r][k]*T[r][j] for r in range(3)) for j in range(n)] for k in range(n)]
        mem = {0: (0, ())}                     # the best deal of the arrows, set by set
        for k in range(n):
            new = {}
            for used, (v, l) in mem.items():
                for j in range(n):
                    if not used >> j & 1:
                        x = (v+abs(dot[k][j]), l+(j,)); u = used | 1 << j
                        if u not in new or x[0] > new[u][0]: new[u] = x
            mem = new
        v, l = mem[(1 << n)-1]
        if best is None or v > best[0]+1e-9:
            best = (v, [[T[r][j]*(1 if dot[k][j] >= 0 else -1) for k, j in enumerate(l)] + [0]*(D-n) for r in range(3)])
    return best[1]
def matrices():                                # one 3 x 7 shadow a step
    S = d.STEPS; I = [[float(r == k) for k in range(D)] for r in range(3)]; R = []; M = I
    for s in range(3*S+1): R.append([[I[r][k]*suave(min(1, max(0, s/S-k))) for k in range(D)] for r in range(3)])
    for n in range(4, D+1):
        T = parecida(M, n)
        for i in range(1, S+1): t = suave(i/S); R.append(derecha([[a*(1-t)+b*t for a, b in zip(x, y)] for x, y in zip(M, T)]))
        M = R[-1]
    for s, A in enumerate(R):                  # seen a little from above and from the side, and straight at the end
        t = math.radians(28)*(1-suave(s/(len(R)-1))); c, n = math.cos(t), math.sin(t)
        R[s] = [A[0], [c*a-n*b for a, b in zip(A[1], A[2])], [n*a+c*b for a, b in zip(A[1], A[2])]]
    return R
def figura(q):
    for s, A in enumerate(matrices()):
        for k in range(D):
            for r in range(3): q(MAT + 168*s + 24*k + 8*r, round(ONE*A[r][k]))
PARES_A, PARES_B = ((0, 4), (1, 5), (2, 6)), ((3, 6), (4, 2), (5, 0))      # the pairs of directions turned one into the other
def desplegar(): pass                          # the shadows of the table already are
def proyectar():
    w, K, G = d.w, d.K, d.G
    def turn(s, c, cells):                     # each pair of cells (u, v) -> (u c - v s, u s + v c)
        G("j9", s); G("j10", c)
        for u, v in cells:
            w(f"jld j5, j4, {u}"); w(f"jld j8, j4, {v}")
            w("jmul j11, j5, j10"); w("jmul j12, j8, j9"); w("jsub j11, j11, j12"); w("jmul j12, j5, j9"); w("jmul j13, j8, j10"); w("jadd j12, j12, j13")
            w("jsar j11, j11, j0"); w("jsar j12, j12, j0"); w(f"jst j11, j4, {u}"); w(f"jst j12, j4, {v}")
    w("proyectar:"); G("j3", "s"); K("j4", 168); w("jmul j3, j3, j4"); K("j4", MAT); w("jadd j3, j3, j4"); K("j4", COLS); K("j0", 14)
    for i in range(3*D): w(f"jld j5, j3, {8*i}"); w(f"jst j5, j4, {8*i}")
    for pares, s, c in ((PARES_A, "sa", "ca"), (PARES_B, "sb", "cb")): turn(s, c, [(24*p+8*r, 24*q+8*r) for p, q in pares for r in range(3)])
    turn("sy", "cy", [(24*k, 24*k+16) for k in range(D)]); turn("sp", "cp", [(24*k+8, 24*k+16) for k in range(D)])
    G("j3", "k")                               # the directions not reached yet count nothing
    for k in range(D):
        K("j5", k); w("jsub j5, j5, j3"); w(f"jjn j5, hay{k}")
        for r in range(3): w(f"jst j2, j4, {24*k+8*r}")
        w(f"hay{k}:")
    G("j3", "np"); K("j15", d.PROJ); K("j8", 0)
    w("jwhile j3"); w("jor j9, j8, j8")        # point j8: each arrow forwards or backwards, by its bit
    for r in ("j5", "j6", "j7"): K(r, 0)
    for k in range(D):
        for i, j in enumerate(("j10", "j11", "j12")): w(f"jld {j}, j4, {24*k+8*i}")
        w("jand j13, j9, j1"); w("jshr j9, j9, j1"); w(f"jjz j13, menos{k}")
        for a, b in (("j5", "j10"), ("j6", "j11"), ("j7", "j12")): w(f"jadd {a}, {a}, {b}")
        w(f"jjmp sigue{k}"); w(f"menos{k}:")
        for a, b in (("j5", "j10"), ("j6", "j11"), ("j7", "j12")): w(f"jsub {a}, {a}, {b}")
        w(f"sigue{k}:")
    K("j9", 4)
    for r in ("j5", "j6", "j7"): w(f"jsar {r}, {r}, j9")          # half a side = 1024
    d.perspectiva()
    w("jst j5, j15, 0"); w("jst j6, j15, 8"); w("jst j9, j15, 16"); K("j9", 32); w("jadd j15, j15, j9")
    w("jadd j8, j8, j1"); w("jsub j3, j3, j1"); w("jwend"); w("jret")
d.STEPS, d.FINAL, d.VUELVE = 64, 512, 2
assert MAT + 168*(D*d.STEPS+1) <= COLS and COLS + 168 <= d.FRAME
d.DIMS, d.SIDE, d.HEBRA, d.THRS, d.YAW, d.PITCH = D, 2, 7, 1024, -D*32, 0
d.THR, d.SHADE, d.HEAD, d.PROJ, d.TIT, d.CNT, d.DATEND = 0x3000, 0x5000, 0x7400, 0x8000, 0x9000, 0x60, END
d.COL = [(255, 80, 80), (80, 225, 110), (80, 140, 255), (255, 205, 50), (200, 95, 255), (50, 225, 235), (255, 145, 40), (255, 255, 255)]
d.NOMBRES = ("0: el punto", "1: la línea", "2: el cuadrado", "3: el cubo", "4: la cuarta dirección", "5: la quinta", "6: la sexta", "7: la séptima")
OJO = 24                                       # half sides from the eye: far, so the evenness of the last look is not bent (a choice)
d.D3, d.F = OJO*1024, round((d.N/2 - 4)*math.sqrt(OJO*OJO - D)/math.sqrt(D))      # the farthest corner, sqrt 7 half sides, touches the border
d.GIRO = "la cuarta y más allá"; d.figura, d.desplegar, d.proyectar = figura, desplegar, proyectar
if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data = d.datos(int(sys.argv[2]) if len(sys.argv) > 2 else 0); d.program()
    io.open(os.path.join(here, "siete.jsm"), "w", newline="\n").write("\n".join(d.o).replace("dimensiones.py", "siete.py") + "\n")
    io.open(os.path.join(sys.argv[1], "siete.datos"), "wb").write(data)
