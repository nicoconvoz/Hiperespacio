"""Journeys of anillo.jsm without a window (so in silence). numpy runs the same ring by itself and must end with the same cells; the notes
the bat found are held against the exact solution of anillo_medir.py, and what crossed the tip against its net; Janax is told neither.
Usage: python anillo_pruebas.py <work folder with anillo.bin> <janaxos.exe> [journeys]"""
import concurrent.futures as cf, json, os, shutil, subprocess, sys
import numpy as np
S, JANAX, SOLO = (os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3:]) if len(sys.argv) > 2 else (os.environ["ANI_S"], os.environ["ANI_J"], []); os.environ["ANI_S"], os.environ["ANI_J"] = S, JANAX; J = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x"]
import anillo as e, anillo_medir as am
def tercio(x): return np.sign(x)*(abs(x)//3)
def paso(u, v, N):
    n = np.roll(u, 1) + np.roll(u, -1) - v
    for k in range(1, N): d = 512 >> k; a, b = 512-d, 512+d; n[a] += tercio(u[a-1]-u[a+1]); n[b] += tercio(u[b+1]-u[b-1])
    return n
def anillo(N, bat, solo, cuadros):
    B = np.frombuffer(bytes(e.DATOS), '<i8', 73, e.BULTO); u = np.zeros(1024, 'i8'); i = np.arange(73); u[(bat+i) % 1024] = B; u[(bat-i) % 1024] = B
    if solo and bat != 512: v = np.roll(u, -1 if bat < 512 else 1)
    else: u, v = paso(u, 0*u, N) >> 1, u
    for _ in range(cuadros*e.PASOS): u, v = paso(u, v, N), u
    return u, v
def clic(f, a, v): x, y = next((b[0]+5, b[1]+5) for b in e.BOT if b[4:6] == (a, v)); return [(f, 2, x, y, 1), (f, 3, x, y, 1)]
E = {f'p{N}_b{b}_s{s}': (e.CUADROS+260, clic(2, 3, N) + clic(3, 6, b) + clic(4, 4, s)) for N, b, s in ((1, 128, 1), (2, 64, 0), (3, 64, 1), (6, 128, 1), (10, 64, 0), (10, 64, 1), (4, 0, 1), (10, 0, 0), (10, 512, 0), (6, 896, 1), (8, 192, 1))}
E['vaiven'] = (300, clic(20, 3, 10) + clic(40, 6, 512) + clic(60, 2, 0) + clic(60, 2, 0) + clic(80, 5, 0) + clic(100, 3, 3) + clic(101, 6, 896)); E['pausa'] = (60, clic(50, 2, 0) + clic(50, 5, 0)); E['cruce'] = (105, []); E['dos_vueltas'] = (2000, clic(654, 1, 0))
def uno(n):
    cuadros, ev = E[n]; d = os.path.join(S, 'a_'+n); os.makedirs(d + '/casa', exist_ok=True)
    subprocess.run([sys.executable, J+'/anillo.py', d, str(cuadros), ';'.join(','.join(map(str, x)) for x in ev)], check=True, capture_output=True); shutil.copy(S+'/anillo.bin', d); mem = json.load(open(d+'/anillo.mapa.json'))
    o = subprocess.run([JANAX, (d+'/anillo.bin').replace('\\', '/')], capture_output=True, timeout=100, env=dict(os.environ, JANAX_SIN_VENTANA='1', JANAX_ARCHIVOS=(d+'/casa').replace('\\', '/'), JANAX_CAMBIO='24', JANAX_REMOS='1')).stdout
    base = o.find(e.TITULO) - e.TIT; assert base >= 0, o[:300]; q = lambda a, k=1: np.frombuffer(o, '<i8', k, base+a); v = lambda x: int(q(mem[x])[0]); r = lambda a, k: q(e.POZO + a - e.ONDA_A, k); N, b, solo, c = v('pisos'), v('bat'), v('solo'), v('cuadro')
    x, y = anillo(N, b, solo, c); malas = int((x != r(v('ahora')+8, 1024)).sum() + (y != r(v('antes')+8, 1024)).sum()); bien = malas == 0; lados = min(b, 1024-b); s = ''
    if solo and c*8 >= v('meta'): real = 1000*am.pulso(N, 12., lados); bien &= abs(v('cruzo') - real) < 6; s += f"cruzo la punta {v('cruzo')/10:.1f} % (la red en decimales {real/10:.1f}); "
    if v('canta') == 99:
        h = q(e.HALLA, v('hallados')); oro, azul = ([round(e.ritmo(int(i) >> 1), 3) for i in h if i % 2 == p] for p in (0, 1)); s += f"parejas {oro} espejadas {azul}"
        for l, p in ((oro, 0), (azul, 1)):
            # inside the first floor a note is as loud as its own shape there: near a silence it need not be found
            hay = am.notas(N, p); peor = max([abs(hay-w).min() for w in l], default=0); bien &= peor < .035
            fuerte = [w for w in hay if .5 < w < 6.4 and lados <= 192 and abs((np.sin if p else np.cos)(w*lados*np.pi/512)) > .5]; faltan = [round(float(w), 2) for w in fuerte if min([abs(w-z) for z in l], default=9) > .035]; bien &= not faltan; s += f" ; peor {peor:.3f} faltan {faltan}"
        bien &= bool(oro) and (not azul if b in (0, 512) else bool(azul)) and v('giros') == 0
    if n == 'dos_vueltas':                      # the same shout twice: the same melody, on the same channels
        t = q(e.DIARIO, 128)[:v('sones')].tolist(); k = len(t)//2; igual = t[:k] == t[k:]; bien &= igual and k > 20; s += f"; dos vueltas de {k} sonidos {'iguales' if igual else 'DISTINTAS'}, pintados {v('cuadros')}"
    i = o.find(b'NUBE\x03', base+e.POZO+e.CUARTO-e.ONDA_A); T = e.W*e.H; m = np.unpackbits(np.frombuffer(o, 'u1', T//8, i+28), bitorder='little').astype(bool); im = np.zeros((T, 3), 'u1'); im[m] = np.frombuffer(o, 'u1', 3*int(m.sum()), i+28+T//8).reshape(-1, 3); e.g.Image.fromarray(im.reshape(e.H, e.W, 3)).save(f'{S}/a_{n}.png')
    return bien, f"{n}: {N} pisos, celda {b}, {c} cuadros, sonidos {v('sones')}; celdas distintas {malas}; {s}: {'EXACTO' if bien else 'DISTINTO'}"
if __name__ == '__main__':
    mal = 0
    with cf.ProcessPoolExecutor(min(len(E), os.cpu_count())) as t:
        for ok, s in t.map(uno, [n for n in E if not SOLO or n in SOLO]): mal += not ok; print(s, flush=True)
    print('TODO EXACTO' if not mal else f'{mal} DISTINTOS'); sys.exit(mal != 0)
