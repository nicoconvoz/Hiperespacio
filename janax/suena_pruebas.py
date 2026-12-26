"""Journeys of suena.jsm without a window (so in silence). numpy runs the wave by itself, whole number by whole number, and must end with
the same threads; it takes the spectrum again; and the notes that are lit must be those of n1^2 + 4 n2^2 + 16 n3^2, which Janax is never told.
Usage: python suena_pruebas.py <work folder with suena.bin> <janaxos.exe> [journeys]"""
import concurrent.futures as cf, json, math, os, shutil, subprocess, sys
import numpy as np
S, JANAX, SOLO = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3:]; J = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['x']
import suena as e, destellos
def golpe(nz, ny, gx, gy):
    a, b, c = (np.minimum((np.arange(k)-o) % k, (o-np.arange(k)) % k)**2 for k, o in ((ny, gy), (64, gx), (nz, 0))); r = c[:, None, None] + a[:, None] + b; G = np.array([round(2**40*math.exp(-i/4)) for i in range(64)]); return np.where(r < 64, G[np.minimum(r, 63)], 0)
def vecinos(k): return [(np.arange(k)+s) % k for s in (1, -1, 2, -2)]
def paso(u, w):
    L = -90*u
    for eje in range(3):
        for s, f in zip(vecinos(u.shape[eje]), (16, 16, -1, -1)): L += f*np.take(u, s, eje)
    return 2*u - w + np.sign(L)*(np.abs(L)//48), u
def parpadeo(nz, ny, veces, n, ritmo=30):                # the map as the eye gets it, 30 pictures a second at most (15 with three threads): does it flash?
    u = w = golpe(nz, ny, 20, ny//2); m = 0; C = np.array(e.COLORES, 'u1'); f = []
    for _ in range(n):
        for _ in range(veces): u, w = paso(u, w)
        p = u[0]; m = max(int(np.abs(p).max()), m - m//64 + 1); f.append(C[15 + np.sign(p)*(np.abs(p)//(m//15 + 1))])
    return destellos.medir(np.array(f), np.arange(n)/ritmo, bloque=(341, 256) if ny > 1 else (341, 28), paso=9)
def clic(f, a, v): x, y = next((b[0]+5, b[1]+5) for b in e.BOT if b[4:6] == (a, v)); return [(f, 2, x, y, 1), (f, 3, x, y, 1)]
def toque(f, x, y): return [(f, 2, x, y, 1), (f, 3, x, y, 1)]
E = {'mitad': (345, []), 'uno': (345, clic(2, 3, 1)), 'iguales': (345, clic(2, 3, 64)), 'tres': (345, clic(2, 3, 16)), 'tres_y_dos': (200, clic(2, 3, 16) + toque(40, 200, 300) + clic(90, 3, 32) + clic(120, 3, 16)), 'corto': (120, []), 'otro_lugar': (500, toque(150, 600, 300)), 'dos_golpes': (400, clic(50, 3, 64) + toque(52, 100, 500) + clic(53, 1, 0)), 'pausa': (90, clic(60, 2, 0) + clic(61, 5, 0)), 'acorde': (400, clic(350, 4, 0) + clic(390, 6, 5) + clic(391, 6, 2))}
def uno(n):
    cuadros, ev = E[n]; d = os.path.join(S, 's_'+n); os.makedirs(d + '/casa', exist_ok=True)
    subprocess.run([sys.executable, J+'/suena.py', d, str(cuadros)] + ([';'.join(','.join(map(str, x)) for x in ev)] if ev else []), check=True, capture_output=True); shutil.copy(S+'/suena.bin', d); mem = json.load(open(d+'/suena.mapa.json'))
    o = subprocess.run([JANAX, (d+'/suena.bin').replace('\\', '/')], capture_output=True, timeout=100, env=dict(os.environ, JANAX_SIN_VENTANA='1', JANAX_ARCHIVOS=(d+'/casa').replace('\\', '/'), JANAX_CAMBIO='24', JANAX_REMOS='1')).stdout
    base = o.find(e.TITULO) - e.TIT; assert base >= 0, o[:300]; q = lambda a, k=1: np.frombuffer(o, '<i8', k, base+a); v = lambda x: int(q(mem[x])[0]); nz, ny, gx, gy = v('nz'), v('ny'), v('golx'), v('goly'); onda = lambda a: q(e.POZO + v(a) - e.ONDA1, 64*ny*nz).reshape(nz, ny, 64)
    u = w = a = b = golpe(nz, ny, gx, gy); oido = []
    for i in range(v('pasos')):
        if i % 2 == 0 and len(oido) < e.MUESTRAS: oido.append(int(u[0, gy, gx]))
        u, w = paso(u, w)
    for _ in range(v('vistos')): a, b = paso(a, b)
    distintas = int((u != onda('ahora')).sum()) + int((a != onda('ver')).sum()) + int((np.array(oido) != q(e.OIDO, len(oido))).sum()); nm = len(oido); bien = distintas == 0 and nm == v('muestras')
    luces = [i for i in range(1, e.NOTAS+1) if v('prendidas') >> i & 1]; error = 0
    toca = lambda q, k: q in {i*i + (64//ny)**2*j*j + 16*l*l for i in range(5) for j in range(5 if ny > 1 else 1) for l in range(2 if nz > 1 else 1)}
    if v('hecho'):
        x = np.array(oido, float); x = (x - x.mean())*(1 - np.cos(2*np.pi*np.arange(nm)/nm)); f = np.sqrt(np.arange(e.PRIMERO, e.BINES)/7)*2*np.pi/64; s = np.abs(np.exp(-1j*np.outer(f, np.arange(nm)))@x); z = q(e.ESPEC, e.BINES)[e.PRIMERO:]; error = float(np.abs(s/s.max() - z/z.max()).max()); bien &= error < .005
    # with little time only the low notes can be told apart; what was heard until the last whole round is at most what there is now
    largo = v('nm') if not v('hecho') else nm; deben = [i for i in range(1, e.NOTAS+1) if toca(i, ny) and nm*nm > 262144*i]; bien &= luces == deben if v('hecho') else set(luces) <= set(deben)
    i = o.find(b'NUBE\x03', base+e.POZO+32*e.CELDAS); T = e.W*e.H; m = np.unpackbits(np.frombuffer(o, 'u1', T//8, i+28), bitorder='little').astype(bool); im = np.zeros((T, 3), 'u1'); im[m] = np.frombuffer(o, 'u1', 3*int(m.sum()), i+28+T//8).reshape(-1, 3); e.g.Image.fromarray(im.reshape(e.H, e.W, 3)).save(f'{S}/s_{n}.png')
    return bien, f"{n}: hilos de 64, {ny} y {nz} celdas, {v('pasos')} pasos, {nm} escuchas; notas {luces}; celdas de la onda distintas {distintas}; error del espectro {100*error:.2f} %: {'EXACTO' if bien else 'DISTINTO, debian ser ' + str(deben)}"
if __name__ == '__main__':
    mal = 0
    with cf.ThreadPoolExecutor(4) as t:
        for ok, s in t.map(uno, [n for n in E if not SOLO or n in SOLO]): mal += not ok; print(s, flush=True)
    for nz, ny, s in (() if SOLO else ((1, 1, 'un hilo'), (1, 32, 'dos'), (1, 64, 'dos iguales'), (16, 32, 'tres'))): r = parpadeo(nz, ny, 1, 300, 30 if nz == 1 else 15); mal += r[1] >= .25 or r[0] > 3; print(destellos.dice('destellos con ' + s, r))
    print('TODO EXACTO' if not mal else f'{mal} DISTINTOS'); sys.exit(mal != 0)
