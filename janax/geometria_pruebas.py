"""Seventeen journeys of geometria.jsm without a window, with clicks, keys and drawings made by hand, each one compared
with the engine of the page by geometria_control.js. A picture of every last frame is left in the folder.
Usage: python geometria_pruebas.py <work folder with geometria.bin> <janaxos.exe>"""
import concurrent.futures as cf, json, math, os, shutil, subprocess, sys
S, JANAX = os.path.abspath(sys.argv[1]), sys.argv[2]; J = os.path.dirname(os.path.abspath(__file__)); sys.argv = ['x']
import geometria as g
def bot(a,v): b=next(b for b in g.BOT if b[4]==a and b[5]==v); return b[0]+5,b[1]+5
def clic(f,a,v): x,y=bot(a,v); return [(f,2,x,y,1),(f,3,x,y,1)]
def trazo(f,pts): P=[(round(g.PX+124+100*x),round(g.PY+124-100*y)) for x,y in pts]; return [(f,2,*P[0],1)]+[(f,1,*p,1) for p in P[1:]]+[(f,3,*P[-1],1)]
flor=trazo(3,[((.6+.38*math.cos(5*a))*math.cos(a),(.6+.38*math.cos(5*a))*math.sin(a)) for a in (i/110*6.283 for i in range(110))])
ce=trazo(3,[(r*math.cos(a),r*math.sin(a)) for r,o in ((.95,1),(.7,-1)) for a in ([.6+o0*5/50 for o0 in range(50)][::o])])
E={'cubo':(400,[]),'cuadrado':(60,clic(2,0,0)),'teseracto':(300,clic(2,0,2)),'disco':(60,clic(2,0,3)+clic(3,3,3)),'esfera':(90,clic(2,0,4)+clic(4,3,4)),'triangulo':(200,clic(2,0,5)),'estrella':(200,clic(2,0,6)+clic(3,3,4)),
'corazon':(300,clic(2,0,7)+clic(9,3,4)),'flor':(300,flor),'flor_punta':(300,flor+clic(8,2,1)+clic(9,3,4)),'ce':(300,ce),'dos_giros':(300,clic(5,4,2)),'cuarta_red':(200,clic(2,0,6)+clic(3,1,4)+clic(4,2,2)),'vuelve':(200,flor+clic(5,0,0)+clic(7,0,8)+clic(8,5,2)),'pisado': (60, flor + clic(5, 0, 4) + clic(7, 1, 4) + clic(12, 0, 5) + clic(15, 0, 8)), 'sin_giros': (60, clic(2, 0, 4) + clic(3, 4, 8) + clic(4, 3, 3) + flor[:0] + [(e[0]+3, *e[1:]) for e in flor]), 'esfera_todos': (90, clic(2, 0, 4) + clic(3, 3, 3)), 'fija': (40, clic(2, 0, 4) + clic(3, 3, 3) + clic(9, 5, 0) + clic(10, 1, 3)), 'ida_y_vuelta': (40, clic(2, 0, 4) + clic(3, 3, 3) + clic(9, 5, 0) + clic(10, 1, 4) + clic(11, 1, 3) + clic(12, 1, 4) + clic(13, 1, 3)),
'plano_y_vuelta': (40, clic(2, 0, 1) + clic(3, 3, 3) + clic(4, 3, 2) + clic(5, 3, 3)), 'punto':(100,trazo(3,[(0,0),(.05,0),(.05,.05),(.1,.05),(0,.1),(0,.02)])),
'arrastre':(200,[(4,2,300,300,1),(4,1,380,330,1),(5,3,380,330,1),(6,2,300,300,2),(6,1,350,380,2),(6,3,350,380,2)]),'pausa':(200,clic(5,5,0)+clic(5,0,4)+clic(5,3,4)+clic(5,5,0)+[(9,4,0,0,32),(9,4,0,0,32),(9,4,0,0,39)])}
def uno(n):
    c, ev = E[n]; d = os.path.join(S, 'c_'+n); os.makedirs(os.path.join(d, 'casa'), exist_ok=True)
    subprocess.run([sys.executable, J+'/geometria.py', d, str(c)] + ([';'.join(','.join(map(str, e)) for e in ev)] if ev else []), check=True, capture_output=True); shutil.copy(S+'/geometria.bin', d)
    env = dict(os.environ, JANAX_SIN_VENTANA='1', JANAX_ARCHIVOS=(d+'/casa').replace('\\', '/'), JANAX_CAMBIO='24', JANAX_REMOS='1')
    subprocess.run([JANAX, (d+'/geometria.bin').replace('\\', '/')], stdout=open(d+'/salida.bin', 'wb'), env=env, timeout=100)
    r = subprocess.run(['node', J+'/geometria_control.js', d, d+'/a.ppm'], capture_output=True, text=True, encoding='utf-8')
    if r.returncode == 0: g.Image.open(d+'/a.ppm').save(f'{S}/{n}.png')
    return r.returncode, f"{n}: {(r.stdout + r.stderr[-300:]).strip()}"
if __name__ == '__main__':
    mal = 0
    with cf.ThreadPoolExecutor(4) as p:
        for c, t in p.map(uno, E): mal += c != 0; print(t, flush=True)
    a, b = (open(f'{S}/c_{n}/a.ppm', 'rb').read() for n in ('fija', 'ida_y_vuelta')); mal += a != b; print('ir a 4 y volver a 3 da la misma imagen:', a == b)
    plano = json.load(open(f'{S}/c_plano_y_vuelta/geometria.mapa.json')); d = open(f'{S}/c_plano_y_vuelta/salida.bin', 'rb').read(); base = d.find('La geometría'.encode('latin1')) - 0x400
    k, n = (int.from_bytes(d[base+plano['mem'][v]:][:8], 'little') for v in 'kn'); mal += (k, n) != (3, 3); print('un cubo que pasa por el plano vuelve a ser cubo en el espacio:', (k, n) == (3, 3))
    print('TODO EXACTO' if not mal else f'{mal} DISTINTOS'); sys.exit(mal != 0)
