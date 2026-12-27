"""The branch of GD-1 taken back in time, drawn. Usage: python dibujar_rebobinado.py <rebobinado.npz> <out.png>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
z = np.load(sys.argv[1]); t, d, e = z["t"], z["d"], z["e"]; W, H = 1500, 1010; im = Image.new("RGB", (W, H), "#ffffff"); g = ImageDraw.Draw(im, "RGBA"); F = lambda s, b=0: ImageFont.truetype("C:/Windows/Fonts/segoeui"+("b" if b else "")+".ttf", s); INK, GRIS, AZUL = "#191919", "#666666", "#257de0"
g.text((60, 24), "La rama de GD-1, rebobinada", INK, F(38, 1)); g.text((60, 76), "41 estrellas reales de la rama contra 131 del río. Banda: un error estándar. Números: cuándo cruza.", GRIS, F(23))
CR = (205, 431, 702, 976, 1194); X = lambda a: 130+a/1200*(W-190)
def panel(y0, alto, c, lim, titulo, marcas, cruces):
    Y = lambda v: y0+alto/2-np.clip(v, -lim, lim)/lim*alto/2; g.text((60, y0-46), titulo, INK, F(24, 1))
    for v in marcas: g.line([(130, Y(v)), (W-60, Y(v))], "#d9d9d9" if v else "#666666", 1 if v else 2); s = f"{v:+d}" if v else "río"; g.text((118-g.textlength(s, F(20)), Y(v)-14), s, GRIS, F(20))
    g.polygon([(X(a), Y(v)) for a, v in zip(t, d[:, c]+e[:, c])]+[(X(a), Y(v)) for a, v in zip(t[::-1], (d[:, c]-e[:, c])[::-1])], fill=(37, 125, 224, 45)); g.line([(X(a), Y(v)) for a, v in zip(t, d[:, c])], AZUL, 4, joint="curve")
    for q in CR:
        for yy in range(int(y0), int(y0+alto), 12): g.line([(X(q), yy), (X(q), yy+5)], "#999999", 1)
        v = np.interp(q, t, d[:, c]); g.ellipse([X(q)-9, Y(v)-9, X(q)+9, Y(v)+9], fill="#ffffff"); g.ellipse([X(q)-7, Y(v)-7, X(q)+7, Y(v)+7], fill=AZUL)
        if cruces: s = str(q); x = min(X(q)+10, W-60-g.textlength(s, F(22, 1))); g.text((x, y0+alto-34), s, INK, F(22, 1))
panel(178, 370, 1, 450, "Arriba o abajo del río (pársecs)", (-400, -200, 0, 200, 400), True); panel(622, 270, 0, 600, "Al costado del río (pársecs)", (-500, 0, 500), False)
for a in range(0, 1201, 200): s = "hoy" if a == 0 else str(a); g.text((X(a)-g.textlength(s, F(20))/2, 900), s, GRIS, F(20))
s = "Millones de años hacia atrás"; g.text((X(600)-g.textlength(s, F(22))/2, 936), s, GRIS, F(22)); im.save(sys.argv[2])
