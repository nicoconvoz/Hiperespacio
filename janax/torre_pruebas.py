"""Journeys of torre.jsm without a window. numpy places every point on its threads by itself and compares the ten parts of each
floor and the picture; and seen from the third, the picture must be the same cell by cell with one floor or with ten.
Usage: python torre_pruebas.py <work folder with torre.bin> <janaxos.exe> [journeys]"""
import concurrent.futures as cf, json, math, os, shutil, subprocess, sys
import numpy as np
S, JANAX, SOLO = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3:]; J = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['x']
import torre as e
def clic(f, a, v): x, y = next((b[0]+5, b[1]+5) for b in e.BOT if b[4:6] == (a, v)); return [(f, 2, x, y, 1), (f, 3, x, y, 1)]
GIRO = [(6, 2, 300, 300, 1), (7, 1, 390, 330, 1), (8, 3, 390, 330, 1)]
E = {f'piso{n}': (20 + 64*(n-3), clic(2, 0, n), n) for n in range(3, 13)} | {'iguales': (600, clic(2, 0, 12) + clic(3, 3, 1), 12), 'subir': (1300, [], 12), 'creciendo': (40, clic(2, 0, 4), None), 'recogiendo': (240, clic(2, 0, 6) + clic(200, 0, 3), None), 'mirando': (300, clic(2, 0, 7) + GIRO, 7),
     'pausa': (90, clic(2, 0, 4) + clic(80, 2, 0) + clic(81, 3, 1), 4), 'teclas': (300, [(3, 4, 0, 0, 39), (4, 4, 0, 0, 39), (5, 4, 0, 0, 37), (6, 4, 0, 0, 38)], 5), 'tercera3': (30, clic(2, 0, 3) + clic(3, 4, 1) + GIRO, 3), 'tercera12': (640, clic(2, 0, 12) + clic(3, 4, 1) + GIRO, 12)}
def uno(n):
    cuadros, ev, dim = E[n]; d = os.path.join(S, 't_'+n); os.makedirs(d + '/casa', exist_ok=True)
    subprocess.run([sys.executable, J+'/torre.py', d, str(cuadros)] + ([';'.join(','.join(map(str, x)) for x in ev)] if ev else []), check=True, capture_output=True); shutil.copy(S+'/torre.bin', d); mem = json.load(open(d+'/torre.mapa.json'))
    o = subprocess.run([JANAX, (d+'/torre.bin').replace('\\', '/')], capture_output=True, timeout=100, env=dict(os.environ, JANAX_SIN_VENTANA='1', JANAX_ARCHIVOS=(d+'/casa').replace('\\', '/'), JANAX_CAMBIO='24', JANAX_REMOS='1')).stdout
    base = o.find(e.TITULO) - e.TIT; q = lambda a, k=1: np.frombuffer(o, '<i8', k, base+a); v = lambda x: int(q(mem[x])[0])
    s, pisos = v('s')/4096, v('pisos'); t = (e.FASES[:, :pisos] + q(e.TIEMPO, 9)[:pisos])/131072 % 1; hilo = 1 - np.abs(2*t - 1)          # 0 at the third, 1 at the tip
    P = e.PUNTOS/e.UNO; r3 = np.linalg.norm(P, axis=1)**3; todo = np.c_[r3, hilo]; cuenta = np.array([np.histogram(np.clip(c, 0, .9999999), 10, (0, 1))[0] for c in todo.T]); suya = q(e.CUENTA, 100).reshape(10, 10)[:pisos+1]
    dif = int(np.abs(np.cumsum(cuenta - suya, 1)).max()); lleno = e.NP/10/suya.max(1)*100                                                # on a line between two tenths a point may fall to either side
    pares = max((abs(np.histogram2d(np.clip(todo[:, i], 0, .9999999), np.clip(todo[:, j], 0, .9999999), 5, ((0, 1), (0, 1)))[0]/e.NP*25 - 1).max() for i in range(pisos+1) for j in range(i)), default=0)
    d5 = np.clip(todo*5, 0, 4.999).astype(int); ternas = max((abs(np.bincount(d5[:, i]*25 + d5[:, j]*5 + d5[:, k], minlength=125)*125/e.NP - 1).max() for i in range(pisos+1) for j in range(i) for k in range(j)), default=0)
    a, b = (v(x)/2**32*2*math.pi for x in ('yaw', 'pitch')); V = np.eye(3)
    for k, t in ((0, a), (1, b)): c, h = math.cos(t), math.sin(t); V[:, [k, 2]] = np.c_[c*V[:, k] - h*V[:, 2], h*V[:, k] + c*V[:, 2]]
    x = P@V.T; k = np.abs(x[:, 2]) < e.CORTE/e.UNO - .001; pie = e.C + e.R*x[k][:, :2]*(1, -1); L = e.RUMBOS[v('iguales')][:pisos]/256*np.clip(s - 3 - np.arange(pisos), 0, 1)[:, None]; punta = pie + hilo[k]@L
    i = o.find(b'NUBE\x03', base+e.PTS); T = e.W*e.H; m = np.unpackbits(np.frombuffer(o, 'u1', T//8, i+28), bitorder='little').astype(bool); im = np.zeros((T, 3), 'u1'); im[m] = np.frombuffer(o, 'u1', 3*int(m.sum()), i+28+T//8).reshape(-1, 3); im = im.reshape(e.H, e.W, 3); e.g.Image.fromarray(im).save(f'{S}/t_{n}.png')
    brillo = im.max(2) > 125; ve = lambda z: int((~brillo[np.floor(z[:, 1]).astype(int), np.floor(z[:, 0]).astype(int)]).sum()); faltan = ve(pie) + (0 if v('tercera') else ve(punta))
    bien = dif <= 3 and pares < .1 and ternas < .74 and (suya.sum(1) == e.NP).all() and faltan == 0 and (dim is None or s == dim) and v('cuadros') >= min(cuadros, 80) and v('menos') == int(min(100*e.NP//suya.max(1)))
    return bien, f"{n}: {s:.2f} dimensiones; llenos {lleno.round(1).tolist()}; de a dos pisos, celda más desviada {100*pares:.1f} %, de a tres {100*ternas:.1f} %; puntos corridos {dif}; sin dibujar {faltan}: {'EXACTO' if bien else 'DISTINTO'}", im[82:, :696]
if __name__ == '__main__':
    mal = 0; fotos = {}; V = [n for n in E if not SOLO or n in SOLO]
    with cf.ThreadPoolExecutor(4) as t:
        for n, (ok, s, im) in zip(V, t.map(uno, V)): mal += not ok; fotos[n] = im; print(s, flush=True)
    if 'tercera3' in fotos and 'tercera12' in fotos: d = int((fotos['tercera3'] != fotos['tercera12']).any(2).sum()); mal += d > 0; print('desde la tercera, celdas distintas entre 1 piso y 10:', d)
    print('TODO EXACTO' if not mal else f'{mal} DISTINTOS'); sys.exit(mal != 0)
