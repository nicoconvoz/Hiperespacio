"""Journeys of calladas.jsm without a window (so in silence). numpy runs the same waves by itself, whole number by whole number, and must
end with the same cells. The notes the bat gives away are taken again from the sound; the answer to the moving source is held against the
sum of the ways the net can move, which Janax is never told; turning the other way must mirror the flow.
Usage: python calladas_pruebas.py <work folder with calladas.bin> <janaxos.exe> [journeys]"""
import concurrent.futures as cf, json, math, os, shutil, subprocess, sys
import numpy as np
S, JANAX, SOLO = (os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3:]) if len(sys.argv) > 2 else (os.environ["CAL_S"], os.environ["CAL_J"], []); os.environ["CAL_S"], os.environ["CAL_J"] = S, JANAX; J = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["x"]
import calladas as e, torre_movimiento as tm
D = lambda a, k=1: np.frombuffer(bytes(e.DATOS), '<i8', k, a)
SENO = D(e.SENO, 8192); uno8 = lambda a, n: int(D(a+8*n)[0])
_p = abs(np.fft.fft2(tm.golpe((64, 32))))**2/2048; _n = np.fft.fftfreq(64, 1/64); _l = [(30 - 32*np.cos(2*np.pi*np.arange(k)/k) + 2*np.cos(4*np.pi*np.arange(k)/k))/12/e.HB**2 for k in (64, 32)]; _K = _l[0][:, None] + _l[1]
def malla(z, v, g=.04):                         # the ways this very net can move, with its cells and its instants, added up
    d = e.HB/2; x = e.ritmo(z, d)/d + _n[:, None]*v; return (_p/(_K - (2/d*np.sin(x*d/2))**2 + 2j*g*np.sin(x*d)/d)).sum()
def corta(a, b): return np.sign(a)*(np.abs(a)//b)
def ecos(z, cuadros):
    u = np.zeros((e.FILAS, e.LARGO), 'i8'); w = u.copy(); q = D(e.NOTA, e.FILAS); p = D(e.PESO, e.FILAS); esp = D(e.ESPONJA, e.BORDE); fase = 0; o = []; n = 0; cerrada = q > z; G, su, ri = (uno8(t, z) for t in (e.GRITO, e.SUBE, e.RITMO)); m = slice(4, e.LARGO-4)
    for _ in range(cuadros):
        si = sq = 0
        for _ in range(e.PASOS):
            c = int(SENO[fase >> 19]); h = 0
            if n < G: h = ((1 << 20) - int(SENO[(n*su >> 19) + 2048 & 8191]) >> 1)*c >> 6
            b = 270*(u[:, 3:-5]+u[:, 5:-3]) - 27*(u[:, 2:-6]+u[:, 6:-2]) + 2*(u[:, 1:-7]+u[:, 7:-1]) - 490*u[:, m]
            z1 = np.zeros_like(u); z1[:, m] = 2*u[:, m] - w[:, m] + corta(b, 720) - (q[:, None]*u[:, m] >> 6); z1[:, 4:4+e.BORDE] = np.where(q[:, None] > z, z1[:, 4:4+e.BORDE], z1[:, 4:4+e.BORDE]*esp >> 20); z1[cerrada, :4+e.BORDE-e.CERCA] = 0; z1[cerrada, 4+e.BORDE+e.CERCA:] = 0; z1[:, 4+e.BORDE] += h
            s = int(((z1[:, 4+e.BORDE] >> 10)*p).sum()) >> 20; u, w = z1, u; n += 1; fase = fase + ri & e.VUELTA-1; si += s*(int(SENO[fase >> 19]) >> 6) >> 10; sq += s*(int(SENO[(fase >> 19)+2048 & 8191]) >> 6) >> 10
        o.append((si, sq))
    return u, w, np.array(o)
def fuente(z, v, cuadros):
    u = np.zeros((32, 64), 'i8'); w = u.copy(); fl = u.copy(); fase = pos = fi = fq = jt = 0; et = 1; B = D(e.BULTO, 1100); ri = uno8(e.RITMO2, z); gy = np.array([B[abs(i)*128] for i in range(-8, 9)])
    R = lambda a, k, x: np.roll(a, -k, x)
    for _ in range(cuadros):
        si = sq = 0
        for _ in range(8):
            c = int(SENO[(fase >> 19)+2048 & 8191]); pc = pos >> 12; r, l, a, b = R(u, 1, 1), R(u, -1, 1), R(u, 1, 0), R(u, -1, 0)
            L = 16*(r+l+a+b) - R(u, 2, 1) - R(u, -2, 1) - R(u, 2, 0) - R(u, -2, 0) - 60*u; n = u + (((u-w) >> 10)*e.FRENA + (L >> 10)*e.TIRA >> 20)
            x = r-l >> 20; y = n-w >> 19; d = a-b >> 20; E = int((x*x+y*y+d*d >> 1).sum()); f = -(x*y); fl += np.roll(f, -pc, 1)-fl >> 8
            k = np.arange(-8, 9); ds = np.abs((k << 12) - (pos & 4095)); gx = np.where(ds < 32768, B[np.minimum(ds >> 5, 1099)], 0); g = gx*gy[:, None] >> 20; cols = pc+k & 63; bl = np.ix_(np.arange(8, 25), cols)
            s = int((g*(u[bl] >> 20)).sum()) >> 20; n[bl] += (g*c >> 20)*e.EMPUJE; si += s*c >> 20; sq -= s*int(SENO[fase >> 19]) >> 20; jt += int(f.sum())-jt >> 9; et += E-et >> 9
            u, w = n, u; fase = fase + ri & e.VUELTA-1; pos = pos+v & 262143
        fi += int(corta(np.int64((si << 8)-fi), 64)); fq += int(corta(np.int64((sq << 8)-fq), 64))
    return u, w, fl, fi, fq, jt, et
def clic(f, a, v): x, y = next((b[0]+5, b[1]+5) for b in e.BOT if b[4:6] == (a, v)); return [(f, 2, x, y, 1), (f, 3, x, y, 1)]
E = {f'eco_{z}': (e.dura(z)+6, clic(2, 6, z)) for z in (2, 3, 7, 13, 15, 24)} | {f'fuente_{z}_{v}': (e.ASIENTA+80, clic(2, 6, z) + clic(3, 4, v)) for z, v in ((2, 0), (2, 614), (2, -614), (2, 1024), (3, 1024), (7, -1024), (24, 614))}
E['vaiven'] = (330, clic(40, 4, 1024) + clic(60, 3, 0) + clic(62, 6, 5) + clic(70, 2, 0) + clic(71, 2, 0) + clic(75, 1, 0) + clic(90, 6, 6)); E['pausa'] = (90, clic(60, 2, 0) + clic(61, 5, 0))
def uno(n):
    cuadros, ev = E[n]; d = os.path.join(S, 'c_'+n); os.makedirs(d + '/casa', exist_ok=True)
    subprocess.run([sys.executable, J+'/calladas.py', d, str(cuadros), ';'.join(','.join(map(str, x)) for x in ev)], check=True, capture_output=True); shutil.copy(S+'/calladas.bin', d); mem = json.load(open(d+'/calladas.mapa.json'))
    o = subprocess.run([JANAX, (d+'/calladas.bin').replace('\\', '/')], capture_output=True, timeout=100, env=dict(os.environ, JANAX_SIN_VENTANA='1', JANAX_ARCHIVOS=(d+'/casa').replace('\\', '/'), JANAX_CAMBIO='24', JANAX_REMOS='1')).stdout
    base = o.find(e.TITULO) - e.TIT; assert base >= 0, o[:300]; q = lambda a, k=1: np.frombuffer(o, '<i8', k, base+a); v = lambda x: int(q(mem[x])[0]); r = lambda a, k: q(e.POZO + a - e.RED, k); z, c = v('nota'), v('cuadro')
    if v('vista') == 0:
        u, w, s = ecos(z, c); F = lambda a: r(v(a), e.LARGO*e.FILAS).reshape(e.FILAS, e.LARGO); malas = int((u != F('ahora')).sum() + (w != F('antes')).sum() + (s != q(e.OYE, 2*c).reshape(c, 2)).sum()); bien = malas == 0
        L = e.ventana(z); t = np.array([math.hypot(*s[max(0, i-L+1):i+1].sum(0)) for i in range(c)]); y = q(e.FUERZA, c); bien &= np.abs(t-y).max() <= 1; hay = [a for a in e.HAY if a < z]; m = q(e.MARCA, 3*v('marcas')).reshape(-1, 3) if v('marcas') else np.zeros((0, 3), int)
        dice = [round(float(x[2])/64, 2) for x in m]; vistas = [e.HAY[i] for i in range(e.FILAS) if v('delatadas') >> i & 1]; lejos = max([abs(x-e.HAY[int(i)]) for x, i in zip(dice, m[:, 1])], default=0); bien &= lejos <= .52 and (z > 7 or z in e.HAY or c < e.dura(z) or vistas == hay)
        bien &= v('sones') == 2 + len(m) or n in ('vaiven', 'pausa'); s = f"nota {z}, {c} cuadros; sonidos {v('sones')}; celdas distintas {malas}; los ecos dicen {dice}; delatadas {vistas} de {hay}; queda en la torre {100*y[min(c-1, e.grito(z)*2)]/y.max():.2f} %"
    else:
        vel = v('vel'); u, w, fl, fi, fq, jt, et = fuente(z, vel, c); F = lambda a: r(v(a), 2048).reshape(32, 64); malas = int((u != F('ahora')).sum() + (w != F('antes')).sum() + (fl != r(e.FLUJO, 2048).reshape(32, 64)).sum() + sum(a != v(b) for a, b in ((fi, 'fi'), (fq, 'fq'), (jt, 'jt'), (et, 'et2'))))
        pos = np.arange(c+1)*8*vel; vueltas = int((np.diff(pos // 262144) != 0).sum()) if vel else c//60; dio = v('sones')-3; h = complex(v('fi'), v('fq'))/2**30; bien = malas == 0 and abs(dio-vueltas) <= 1; T = malla(z, vel/2048)
        if c > e.ASIENTA: bien &= abs(h-T) < .03*abs(T)+.005
        s = f"nota {z}, velocidad {vel/2048:+.2f}, {c} cuadros; vueltas {vueltas}, sonidos {dio}; celdas distintas {malas}; responde {h.real:+.3f} {h.imag:+.3f}i, sumando modos {T.real:+.3f} {T.imag:+.3f}i; giro {v('jt')/v('et2'):+.3f}"
    i = o.find(b'NUBE\x03', base+e.POZO+e.CUARTO-e.RED); T = e.W*e.H; m = np.unpackbits(np.frombuffer(o, 'u1', T//8, i+28), bitorder='little').astype(bool); im = np.zeros((T, 3), 'u1'); im[m] = np.frombuffer(o, 'u1', 3*int(m.sum()), i+28+T//8).reshape(-1, 3); e.g.Image.fromarray(im.reshape(e.H, e.W, 3)).save(f'{S}/c_{n}.png')
    return bien, f"{n}: {s}: {'EXACTO' if bien else 'DISTINTO'}"
if __name__ == '__main__':
    mal = 0
    with cf.ProcessPoolExecutor(6) as t:
        for ok, s in t.map(uno, [n for n in E if not SOLO or n in SOLO]): mal += not ok; print(s, flush=True)
    print('TODO EXACTO' if not mal else f'{mal} DISTINTOS'); sys.exit(mal != 0)
