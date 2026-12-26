"""How much a moving picture flashes, by the general flash rule of WCAG 2.3.1: a flash is a rise and a fall (or the other way) of the
relative luminance of a tenth or more, with the darker side under 0.80. More than three in any second, over more than a quarter of any
341 x 256 block, is over the limit. It is stricter than the rule: it adds up cells that do not flash at the same time.
It is a measure to look after people, not a certificate.   Usage: python destellos.py <animated picture> [...]"""
import sys
import numpy as np
LINEAL = np.array([(v/255/12.92 if v/255 <= .04045 else ((v/255+.055)/1.055)**2.4) for v in range(256)], 'f4')
def luz(im): return LINEAL[im[..., 0]]*.2126 + LINEAL[im[..., 1]]*.7152 + LINEAL[im[..., 2]]*.0722
def medir(cuadros, tiempos, bloque=(341, 256), paso=1):   # (n, h, w, 3) bytes and their seconds; the block in cells of the full picture
    n = len(cuadros); ref = luz(cuadros[0]); dir_ = np.zeros(ref.shape, 'i1'); cambios = np.zeros((n,)+ref.shape, bool)
    for k in range(1, n):                                  # ref follows the last extreme; a change counts when it goes a tenth back from it
        l = luz(cuadros[k]); sube = (l - ref >= .1) & (ref < .8) & (dir_ <= 0); baja = (ref - l >= .1) & (l < .8) & (dir_ >= 0); cambios[k] = sube | baja
        dir_ = np.where(sube, 1, np.where(baja, -1, dir_)); ref = np.where(cambios[k] | ((dir_ > 0) & (l > ref)) | ((dir_ < 0) & (l < ref)), l, ref)
        quieto = dir_ == 0; ref = np.where(quieto & (np.abs(l-ref) < .1), ref, ref)
    t = np.asarray(tiempos); peor = 0; area = 0.; suma = np.zeros(ref.shape, 'i2'); i = 0; bh, bw = max(1, bloque[1]//paso), max(1, bloque[0]//paso)
    for k in range(n):
        suma += cambios[k]
        while t[k] - t[i] >= 1: suma -= cambios[i]; i += 1
        peor = max(peor, int(suma.max())//2); mal = suma > 6
        if mal.any():
            c = np.pad(np.cumsum(np.cumsum(mal, 0), 1), ((1, 0), (1, 0))); y, x = min(bh, mal.shape[0]), min(bw, mal.shape[1]); area = max(area, float((c[y:, x:] - c[:-y, x:] - c[y:, :-x] + c[:-y, :-x]).max())/(bh*bw))
    return peor, area
def dice(nombre, r): return f"{nombre}: en la celda que más destella, {r[0]} por segundo; bloque con más de 3 por segundo: {100*r[1]:.1f} % (límite 25 %): {'BIEN' if r[1] < .25 else 'SE PASA'}"
if __name__ == '__main__':
    from PIL import Image
    for p in sys.argv[1:]:
        f = Image.open(p); c = []; t = [0.]; k = max(1, max(f.size)//500)
        for i in range(2*min(f.n_frames, 200)): f.seek(i % f.n_frames); c.append(np.asarray(f.convert('RGB'))[::k, ::k]); t.append(t[-1] + f.info.get('duration', 100)/1000)
        print(dice(p, medir(np.array(c), t[:-1], paso=k)))
