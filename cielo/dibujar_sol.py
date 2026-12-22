"""Picture of the echo that crosses the Sun. Usage: python dibujar_sol.py <folder after sol.py eco> <out.png>   (needs Pillow)"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
z = np.load(sys.argv[1]+"/eco.npz"); m, E, Y, G = z["m"], z["E"]*100, z["years"], z["G"]; S = 2
im = Image.new("RGB", (1200*S, 860*S), "#1a1a19"); d = ImageDraw.Draw(im); INK, DIM, GRID, BLUE = "#ffffff", "#c3c2b7", "#383835", "#3987e5"
font = lambda n: ImageFont.truetype("arial.ttf", n*S)
def text(x, y, s, n=15, c=DIM, a="la"): d.text((x*S, y*S), s, c, font(n), anchor=a)
text(50, 30, "El eco que atraviesa el Sol", 26, INK); text(50, 66, "Se compara la vibración de la superficie con ella misma, minutos después. SOHO/GOLF, 1996 a 2022.")
X = lambda v: 90+v/780*1060; V = lambda v: 400-v/80*270
for g in (0, 20, 40, 60, 80): d.line([(90*S, V(g)*S), (1150*S, V(g)*S)], GRID, S); text(80, V(g), f"{g} %", 13, a="rm")
for h in range(0, 13, 2): text(X(h*60), 408, f"{h} h", 13, a="ma")
k = (m > 20) & (m < 780); s = np.convolve(E, np.ones(9)/9, "same"); d.line([(X(a)*S, V(b)*S) for a, b in zip(m[k], s[k])], BLUE, 2*S, "curve")
for t, l in ((245.7, "246 minutos: dos idas y vueltas"), (492, "segundo"), (616, "uno impar, que crece"), (739, "tercero")):
    y = s[np.abs(m-t).argmin()]; text(X(t), V(y)-10, l, 14, INK, "mb")
text(50, 100, "Fuerza del eco, en porcentaje del grito", 14)
text(50, 460, "Con más manchas, el eco vuelve antes", 22, INK); text(50, 492, "Cada punto es un año, sólo con el instrumento en la misma posición (ala azul). Correlación: %.2f." % np.corrcoef(G.T)[0, 1])
X2 = lambda v: 90+v/120*1060; V2 = lambda v: 700-v/2*130
for g in (-1, 0, 1, 2): d.line([(90*S, V2(g)*S), (1150*S, V2(g)*S)], GRID if g else DIM, S); text(80, V2(g), f"{g:+d} s" if g else "0", 13, a="rm")
for g in range(0, 121, 20): text(X2(g), 790, str(g), 13, a="ma")
a, b = np.polyfit(G[:, 1], G[:, 0], 1); d.line([(X2(0)*S, V2(b)*S), (X2(118)*S, V2(b+a*118)*S)], DIM, S)
for y, (p, c) in zip(Y, G): u, v = X2(c)*S, V2(p)*S; d.ellipse([u-7*S, v-7*S, u+7*S, v+7*S], BLUE, "#1a1a19", 2*S)
for y in (1996, 2003, 2008, 2014, 2021):
    if y in Y: p, c = G[list(Y).index(y)]; text(X2(c)+11, V2(p)-3, str(y), 13, INK, "lm")
text(50, 530, "Segundos que se adelanta", 14); text(1150, 815, "Manchas del Sol, promedio del año", 14, a="ra")
im.resize((1200, 860), Image.LANCZOS).save(sys.argv[2])
