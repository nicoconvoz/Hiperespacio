"""Journeys of esfera.jsm without a window. For each one, numpy places the 6000 points by itself, from the angles and the
opening Janax ended with, and compares the ten layers, the central half and the picture.
Usage: python esfera_pruebas.py <work folder with esfera.bin> <janaxos.exe>"""
import concurrent.futures as cf, json, math, os, shutil, subprocess, sys
import numpy as np
S, JANAX = os.path.abspath(sys.argv[1]), sys.argv[2]; SOLO = sys.argv[3:]; J = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['x']
import esfera as e
def bot(a, v): return next((b[0]+5, b[1]+5) for b in e.BOT if b[4:6] == (a, v))
def clic(f, a, v): x, y = bot(a, v); return [(f, 2, x, y, 1), (f, 3, x, y, 1)]
E = {f'dim{n}': (60 + 70*(n-3), clic(2, 0, n), n) for n in range(3, 13)} | {'viaje': (1300, [], 12), 'abriendo': (40, clic(2, 0, 4), None), 'cerrando': (210, clic(2, 0, 6) + clic(195, 0, 5), None), 'vuelve': (300, clic(2, 0, 5) + clic(140, 0, 3), 3),
     'entera': (200, clic(2, 0, 5) + clic(3, 3, 1), 5), 'pausa': (90, clic(2, 0, 4) + clic(80, 2, 0) + [(81, 2, 300, 300, 1), (82, 1, 380, 340, 1), (83, 3, 380, 340, 1)], 4), 'todas': (400, clic(2, 0, 7) + clic(3, 4, 1), None), 'unica': (400, clic(2, 4, 2), None), 'unica_y_vuelve': (300, clic(2, 4, 2) + clic(40, 0, 5), 5), 'todas_y_vuelve': (300, clic(2, 4, 1) + clic(40, 0, 5), 5), 'completa9': (480, clic(2, 0, 9) + clic(3, 5, 0) + [(4, 2, 300, 300, 1), (5, 1, 380, 340, 1), (6, 3, 380, 340, 1)], 9), 'completa3': (60, clic(2, 0, 3) + clic(3, 5, 0), 3), 'completa5': (200, clic(2, 0, 5) + clic(3, 5, 0) + clic(4, 3, 1), 5), 'completa_unica': (200, clic(2, 4, 2) + clic(3, 5, 0), None), 'completa_y_no': (200, clic(2, 0, 5) + clic(3, 5, 0) + clic(40, 5, 0), 5), 'teclas': (300, [(3, 4, 0, 0, 39), (4, 4, 0, 0, 39), (5, 4, 0, 0, 37), (6, 4, 0, 0, 38)], 5)}
def turno(M, a, b, t): c, s = math.cos(t), math.sin(t); M[:, [a, b]] = np.c_[c*M[:, a] - s*M[:, b], s*M[:, a] + c*M[:, b]]
def uno(n):
    cuadros, ev, dim = E[n]; d = os.path.join(S, 'e_'+n); os.makedirs(d + '/casa', exist_ok=True)
    subprocess.run([sys.executable, J+'/esfera.py', d, str(cuadros)] + ([';'.join(','.join(map(str, x)) for x in ev)] if ev else []), check=True, capture_output=True); shutil.copy(S+'/esfera.bin', d); mem = json.load(open(d+'/esfera.mapa.json'))
    o = subprocess.run([JANAX, (d+'/esfera.bin').replace('\\', '/')], capture_output=True, timeout=100, env=dict(os.environ, JANAX_SIN_VENTANA='1', JANAX_ARCHIVOS=(d+'/casa').replace('\\', '/'), JANAX_CAMBIO='24', JANAX_REMOS='1')).stdout
    base = o.find(e.TITULO) - e.TIT; q = lambda a, k=1: np.frombuffer(o, '<i8', k, base+a); v = lambda x: int(q(mem[x])[0])
    s = v('s')/4096; rad = lambda a: a/2**32*2*math.pi; todas = v('todas')
    def sombra(P, s):
        w = np.clip(s - np.arange(12), 0, 1); M = np.eye(3, 12); turno(M, 0, 2, rad(v('yaw'))); turno(M, 1, 2, rad(v('pitch')))
        for j, a in enumerate(q(e.ANG, 11).tolist()):
            if w[j+1] == 1 or w[j+1] and not todas: turno(M, j, j+1, rad(a - (a >= 2**31)*2**32)*w[j+1])
        p = P*w; return p/np.linalg.norm(p, axis=1)[:, None]@M.T
    G = e.GRUPOS; x = np.concatenate([sombra(P, 3 + int(i*9*4096/(G-1))/4096) for i, P in enumerate(np.split(e.PUNTOS, G))]) if todas == 1 else sombra(e.PUNTOS, s)
    if todas == 2:                             # all of its dimensions turn together; then each one weighs half the one before
        M = np.eye(12); turno(M, 0, 2, rad(v('yaw'))); turno(M, 1, 2, rad(v('pitch')))
        for j, a in enumerate(q(e.ANG, 11).tolist()): turno(M, j, j+1, rad(a))
        p = e.PUNTOS@M.T*np.array([1, 1, 1] + [.5**i for i in range(1, 10)]); x = p[:, :3]/np.linalg.norm(p, axis=1)[:, None]
    if todas == 1: z = np.median(np.linalg.norm(x, axis=1).reshape(5, -1), axis=1).round(3); print('  de las dimensiones bajas a las altas, distancia al centro:', z.tolist())
    r = np.sort(np.linalg.norm(x, axis=1)); PELO = .002      # the whole numbers of Janax may move a point this much
    suyas = q(e.CAPA, 10); cuenta = lambda raya, k: max(0, int(np.searchsorted(r, raya-PELO)) - k, k - int(np.searchsorted(r, raya+PELO)))     # points on the wrong side of a line
    dif = sum(cuenta((i/10)**(1/3), int(suyas[:i].sum())) for i in range(1, 10)); centro = cuenta(.5, v('centro'))
    i = o.find(b'NUBE\x03', base+e.PTS); T = e.W*e.H; m = np.unpackbits(np.frombuffer(o, 'u1', T//8, i+28), bitorder='little').astype(bool); im = np.zeros((T, 3), 'u1'); im[m] = np.frombuffer(o, 'u1', 3*int(m.sum()), i+28+T//8).reshape(-1, 3); im = im.reshape(e.H, e.W, 3); e.g.Image.fromarray(im).save(f'{S}/e_{n}.png')
    a = (np.abs(x[:, 2]) < e.CORTE/e.UNO - .001) | (v('entera') == 1); faltan = int((im[(e.C - e.R*x[a, 1]).round().astype(int), (e.C + e.R*x[a, 0]).round().astype(int)].sum(1) == 0).sum())
    rosa = (np.abs(im.astype(int) - e.ROSADO).max(2) <= 2); extra = ''; bien = True; dentro = np.hypot(*np.mgrid[-e.C:e.H-e.C, -e.C:e.W-e.C]) < e.R-6
    if v('completa'):                          # the pink points, placed again: each in its layer, and all of them on the picture
        V = np.eye(3); turno(V, 0, 2, rad(v('yaw'))); turno(V, 1, 2, rad(v('pitch'))); f = suyas.max() - suyas; Y = []
        for i, k in enumerate(f):
            D = np.empty((k, 3)); U = e.DIRS[:k]/32767
            for j in range(3): D[:, (j+i) % 3] = U[:, j]*(-1 if i >> j & 1 else 1)
            Y.append(D*((i + (e.HONDO[:k]+.5)/256)/10)[:, None]**(1/3)@V.T)
        t = np.concatenate([x] + Y); h = np.histogram(np.minimum(np.linalg.norm(t, axis=1), .999999), (np.arange(11)/10)**(1/3))[0]; Y = np.concatenate(Y); a = (np.abs(Y[:, 2]) < e.CORTE/e.UNO - .001) | (v('entera') == 1)
        z = int((im[(e.C - e.R*Y[a, 1]).round().astype(int), (e.C + e.R*Y[a, 0]).round().astype(int)].sum(1) == 0).sum()); bien = v('faltan') == f.sum() == len(Y) and z == 0 and (np.abs(h - suyas.max()) <= 20).all() and (not len(Y) or rosa[dentro].any())
        extra = f" completada con {len(Y)}, capas {h.tolist()}, sin dibujar {z};"
    else: bien = not rosa[dentro].any()
    exacto = bien and int(suyas.sum()) == e.NP and dif == 0 and centro == 0 and faltan == 0 and (dim is None or s == dim) and v('cuadros') >= min(cuadros, 80)
    return exacto, f"{n}: {s:.2f} dimensiones, {v('cuadros')} cuadros; mitad central {v('centro')/e.NP*100:.1f} %; capas {(suyas/e.NP*100).round(1).tolist()}; fuera de su capa {dif}, del centro {centro}; sin dibujar {faltan};{extra} {'EXACTO' if exacto else 'DISTINTO'}"
if __name__ == '__main__':
    mal = 0
    with cf.ThreadPoolExecutor(4) as t:
        for ok, s in t.map(uno, [n for n in E if not SOLO or n in SOLO]): mal += not ok; print(s, flush=True)
    print('TODO EXACTO' if not mal else f'{mal} DISTINTOS'); sys.exit(mal != 0)
