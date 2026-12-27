"""Journeys of hormiga.jsm without a window (so in silence). numpy walks the same ant by itself, cell by cell, and must end with the same whole
numbers; when every leftover turns, the ant must be home without one unit missing; and half of them must give Yui's percentages.
Usage: python hormiga_pruebas.py <work folder with hormiga.bin> <janaxos.exe> [journeys]"""
import concurrent.futures as cf, json, math, os, shutil, subprocess, sys
import numpy as np
S, JANAX, SOLO = (os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3:]) if len(sys.argv) > 2 else (os.environ["HOR_S"], os.environ["HOR_J"], []); os.environ["HOR_S"], os.environ["HOR_J"] = S, JANAX; J = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x"]
import hormiga as e
def tercio(x): return np.sign(x)*(abs(x)//3)
def anda(R, L, N, n):
    j = np.array([512-(512 >> k) for k in range(1, N)] + [512+(512 >> k) for k in range(1, N)], int); sg = np.r_[np.ones(N-1, 'i8'), -np.ones(N-1, 'i8')]
    for _ in range(n): R = np.roll(R, 1); L = np.roll(L, -1); c = sg*tercio(R[j]-L[j-1]); R[j] += c; L[j-1] += c
    return R, L
def viaje(N, V, cuantos, regla, vuelve=True, pasos=None):
    h = np.array(e.HORMIGA, 'i8'); n = pasos or V*1024; R, L = anda(h.copy(), 0*h, N, n); w = np.array([1 << 10-e.nivel(i, N) for i in range(1024)]); x, y = R >> 8, L >> 8; d = (x-y)**2*w; i = np.arange(1024)
    m = np.zeros(1024, bool); m[np.argsort(-(d, (x*x+y*y)*w, -i)[regla], kind='stable')[:cuantos]] = True; dira = 10**6 - int(d[~m].sum())//e.UNIDAD
    if vuelve: R, L = anda(np.where(m, L, R), np.where(m, R, L), N, n)
    return R, L, dira
def clic(f, a, v): x, y = next((b[0]+5, b[1]+5) for b in e.BOT if b[4:6] == (a, v)); return [(f, 2, x, y, 1), (f, 3, x, y, 1)]
def cuadros(V): return 128 + math.ceil((V-1)*1024/e.LARGO)
E = {}; YUI = {(10, 60, 512, 0): 90.29, (10, 60, 512, 1): 73.94, (10, 60, 512, 2): 27.61}      # what she found on her own
for N, V, c, r in ((10, 60, 1024, 0), (10, 60, 512, 0), (10, 60, 512, 1), (10, 60, 512, 2), (10, 93, 768, 0), (4, 93, 1024, 0), (4, 14, 256, 0), (3, 14, 1024, 2), (2, 1, 1024, 0), (2, 7, 256, 1), (6, 7, 512, 0)):
    E[f'p{N}_v{V}_c{c}_r{r}'] = (2*cuadros(V)+60, clic(2, 3, e.OPCIONES.index(N)) + clic(3, 4, V) + clic(4, 6, c) + clic(5, 7, r) + clic(cuadros(V)+12, 1, 0), (N, V, c, r))
E['antes_de_tiempo'] = (150, clic(40, 1, 0), None); E['ida'] = (300, [], (10, 60, 1024, 0)); E['pausa'] = (60, clic(50, 2, 0) + clic(50, 5, 0), None)
E['vaiven'] = (420, clic(20, 1, 0) + clic(25, 6, 256) + clic(30, 7, 2) + clic(35, 2, 0) + clic(35, 2, 0) + clic(40, 3, 0) + clic(41, 4, 7) + clic(90, 1, 0) + clic(92, 1, 0) + clic(95, 3, 3) + clic(96, 6, 1024) + clic(300, 8, 0), None)
def uno(n):
    tope, ev, pide = E[n]; d = os.path.join(S, 'h_'+n); os.makedirs(d + '/casa', exist_ok=True)
    subprocess.run([sys.executable, J+'/hormiga.py', d, str(tope), ';'.join(','.join(map(str, x)) for x in ev)], check=True, capture_output=True); shutil.copy(S+'/hormiga.bin', d); mem = json.load(open(d+'/hormiga.mapa.json'))
    o = subprocess.run([JANAX, (d+'/hormiga.bin').replace('\\', '/')], capture_output=True, timeout=100, env=dict(os.environ, JANAX_SIN_VENTANA='1', JANAX_ARCHIVOS=(d+'/casa').replace('\\', '/'), JANAX_CAMBIO='24', JANAX_REMOS='1')).stdout
    base = o.find(e.TITULO) - e.TIT; assert base >= 0, o[:300]; q = lambda a, k=1: np.frombuffer(o, '<i8', k, base+a); v = lambda x: int(q(mem[x])[0]); r = lambda a: q(e.POZO + a - e.DER, 1024); fase, k = v('fase'), v('corre'); i = np.arange(1024)
    R, L = r(e.DER)[(i-k) % 1024], r(e.IZQU)[(i+k) % 1024]; N, c, regla = v('pisos'), v('cuantos'), v('regla'); s = ''; h = np.array(e.HORMIGA)
    if pide: assert (N, v('vueltas'), c, regla) == pide, (N, v('vueltas'), c, regla)
    if fase in (0, 1): x, y, dira = viaje(N, 0, c, regla, False, v('pasos')); bien = v('dira') == dira and v('pasos') > 0
    elif fase == 3: V = v('vueltas')*1024 if pide else 8*int(round(k/8)); x, y, dira = viaje(N, 0, c, regla, True, V); bien = v('prometio') == dira and abs(v('es')-dira) < 40 and v('pasos') == 0 and v('canta') == 3 and v('giros') == 0
    else: x, y = R, L; bien = False; dira = 0
    malas = int((x != R).sum() + (y != L).sum()); bien &= malas == 0; par = (v('es')/10**6)**2*100
    if fase == 3 and c == 1024: entera = bool((L == h).all() and not R.any() and v('es') == 10**6); bien &= entera; s = '; ENTERA, ni una unidad de menos' if entera else '; NO VOLVIO ENTERA'
    if pide in YUI: bien &= abs(par - YUI[pide]) < .006; s += f'; Yui dice {YUI[pide]}'
    if n == 'pausa': bien &= v('pausa') == 1 and v('sonido') == 0
    j = o.find(b'NUBE\x03', base+e.POZO+e.CUARTO-e.DER); T = e.W*e.H; m = np.unpackbits(np.frombuffer(o, 'u1', T//8, j+28), bitorder='little').astype(bool); im = np.zeros((T, 3), 'u1'); im[m] = np.frombuffer(o, 'u1', 3*int(m.sum()), j+28+T//8).reshape(-1, 3); e.g.Image.fromarray(im.reshape(e.H, e.W, 3)).save(f'{S}/h_{n}.png')
    return bien, f"{n}: {N} pisos, fase {fase}, {v('cuadros')} cuadros, sonidos {v('sones')}; celdas distintas {malas}; se parece {par:.4f} %{s}: {'EXACTO' if bien else 'DISTINTO'}"
if __name__ == '__main__':
    mal = 0
    with cf.ProcessPoolExecutor(min(len(E), os.cpu_count()//2 or 1)) as t:
        for ok, s in t.map(uno, [n for n in E if not SOLO or n in SOLO]): mal += not ok; print(s, flush=True)
    print('TODO EXACTO' if not mal else f'{mal} DISTINTOS'); sys.exit(mal != 0)
