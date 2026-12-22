"""Draw the shape that the light of a star walks through: three directions as space, the fourth as brightness of the dot,
and below, the same shape cut in four slices along the fourth. Only measured moments, nothing filled in.
Usage: python dibujar.py <luz.pkl> <picture.png>"""
import pickle, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import murcielago as m
ONE, FOUR = 152825521, 70489756
def load(o, tic):
    a = [a for a in o if a[0] == tic][0]; X = m.points(a[4].astype(int), a[5].astype(float), a[7]); X = X-X.mean(0)
    V = np.linalg.svd(X, full_matrices=False)[2]; Y = X@V[:4].T; return Y/Y.std(0)
def flat(Y, az=.62, el=.5):
    x, y, z = Y[:, 0], Y[:, 1], Y[:, 2]; u = x*np.cos(az)-y*np.sin(az); w = x*np.sin(az)+y*np.cos(az)
    return u, z*np.cos(el)-w*np.sin(el), w*np.cos(el)+z*np.sin(el)
LO, HI = np.array([24, 79, 149]), np.array([205, 226, 251])     # one hue, dark to light
def cloud(im, box, Y, c, r):
    u, v, w = flat(Y); x0, y0, s = box; d = ImageDraw.Draw(im); k = s/5.3
    for i in np.argsort(-w):
        X, Z = x0+s/2+k*u[i], y0+s/2-k*v[i]; q = tuple((LO+(HI-LO)*c[i]).astype(int)); d.ellipse((X-r, Z-r, X+r, Z+r), fill=q)
if __name__ == "__main__":
    o = pickle.load(open(sys.argv[1], "rb")); Q = 2; W, H = 1240*Q, 1190*Q
    im = Image.new("RGB", (W, H), (26, 26, 25)); d = ImageDraw.Draw(im); F = lambda n: ImageFont.truetype("arial.ttf", n*Q)
    T, G = (255, 255, 255), (195, 194, 183); tx = lambda x, y, s, n, c: d.text((x*Q, y*Q), s, font=F(n), fill=c)
    A, B = load(o, ONE), load(o, FOUR); rank = lambda v: np.argsort(np.argsort(v))/(len(v)-1)
    tx(40, 26, "La forma que recorre la luz de dos estrellas reales", 28, T)
    tx(40, 66, "Cada punto es un momento medido por TESS. Tres direcciones son el espacio; la cuarta es el tono, de oscuro a claro.", 17, G)
    for x, Y, t, s in ((40, A, f"TIC {ONE}", "Un solo ritmo: repite siempre el mismo camino cerrado"), (640, B, "WZ Sculptoris (TIC 70489756)", "Cuatro ritmos o más: llena una forma de cuatro dimensiones")):
        tx(x, 112, t, 21, T); tx(x, 140, s, 17, G); cloud(im, (x*Q, 160*Q, 560*Q), Y, rank(Y[:, 3]), 2.1*Q)
    tx(40, 742, "WZ Sculptoris cortada en cuatro rebanadas: así la vería pasar alguien de tres dimensiones", 21, T)
    tx(40, 772, "Cada rebanada junta la cuarta parte de los momentos, según su lugar en la cuarta dirección.", 17, G)
    c = rank(B[:, 3])
    for j in range(4):
        g = (c >= j/4) & (c <= (j+1)/4); x = 40+j*295; cloud(im, (x*Q, 805*Q, 285*Q), B[g], c[g], 1.7*Q); tx(x+84, 1098, f"rebanada {j+1} de 4", 17, G)
    tx(40, 1146, "Es la dimensión del comportamiento de la estrella, no una cuarta dimensión del espacio.", 17, G)
    im.resize((1240, 1190), Image.LANCZOS).save(sys.argv[2])
