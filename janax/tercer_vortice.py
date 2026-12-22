"""What the compass hides: ring the plane of 9 sheets and look, blind, for the places where the sound does not return.
The murmur is a walk spreading at random; the map is its return to each place against a plain weave.
Usage: python tercer_vortice.py <picture.png>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
L=21; XA,XB,YC=5,13,10
def lap(vort):
    n=L*L*9; M=np.zeros((n,n)); I=lambda x,y,r:((y%L)*L+x%L)*9+r
    for y in range(L):
        for x in range(L):
            for r in range(9):
                s=r
                if vort and y==YC: s=5*r%9 if x<=XA else (r+1)%9 if x>=XB+1 else r
                for q in (I(x+1,y,r),I(x,y+1,s)): p=I(x,y,r); M[p,p]+=1;M[q,q]+=1;M[p,q]-=1;M[q,p]-=1
    return M
z={}
for v,s in ((0,'0'),(1,'')):
    w,U=np.linalg.eigh(lap(v)); z['w'+s]=w; z['D'+s]=(U**2).reshape(L*L,9,-1).sum(1)
mapa=lambda t:(((z['D']*np.exp(-t*z['w'])).sum(1))/((z['D0']*np.exp(-t*z['w0'])).sum(1))).reshape(L,L)
q=mapa(2); 
# blind: places quieter than all their 8 neighbours or tied, grouped
hoyos=[(y,x) for y in range(L) for x in range(L) if q[y,x]<=min(q[(y+a)%L,(x+b)%L] for a in(-1,0,1) for b in(-1,0,1))+1e-3 and q[y,x]<.95]
print('hoyos a ciegas (y,x):',hoyos)
def cruce(x,XA,XB): return (lambda r:5*r%9) if XA is not None and x<=XA else (lambda r:(r+1)%9) if XB is not None and x>=XB+1 else (lambda r:r)
def nucleos(XA,XB,YC=10):  # turn around every tile: down one side and up the other
    out={}
    for y in range(L):
        for x in range(L):
            if y!=YC: continue            # no link crosses a cut anywhere else
            f,g=cruce(x,XA,XB),cruce((x+1)%L,XA,XB); inv={f(r):r for r in range(9)}; v={r:inv[g(r)] for r in range(9)}
            if any(k!=a for k,a in v.items()):
                vis=set();c=[]
                for r in range(9):
                    if r in vis: continue
                    o=[];s=r
                    while s not in vis: vis.add(s);o.append(s or 9);s=v[s]
                    c.append(o)
                out[x+.5]=c
    return out
for a,b in ((5,13),(5,None),(None,13),(3,15),(8,11)): print('A en',a,'B en',b,'->',nucleos(a,b))
F=ImageFont.truetype('arial.ttf',22); G=ImageFont.truetype('arial.ttf',17); W=Image.new('RGB',(1500,640),(8,10,20)); d=ImageDraw.Draw(W)
d.text((20,14),'Lo que se oye: cuánto vuelve el sonido a cada lugar, comparado con un tejido liso',font=F,fill=(235,235,240))
for k,(t,n) in enumerate(((2,'recién gritado'),(10,'un rato después'),(40,'mucho después'))):
    m=np.roll(mapa(t),(0,3),(0,1)); e=np.clip((m-.45)/.55,0,1); rgb=np.stack([255*e**1.6,235*e**1.1,60+180*e**.8],2).astype(np.uint8)
    W.paste(Image.fromarray(rgb).resize((460,460),0),(20+495*k,90)); d.text((20+495*k,58),n+f'  (mínimo {100*m.min():.0f} %)',font=G,fill=(200,205,220))
    if k==0:
        for x,s in ((5.5,'dorado'),(13.5,'violeta'),(20.5,'¿?')):
            px=20+((x+3.5)%L)*460/L; py=90+11*460/L; d.ellipse((px-34,py-34,px+34,py+34),outline=(255,120,40),width=3); d.text((px-26,py+40),s,font=G,fill=(20,20,30))
d.text((20,566),'Claro: suena como si no hubiera nada. Oscuro: el sonido no vuelve. Pusimos dos vórtices; el sonido encuentra tres.',font=G,fill=(200,205,220))
W.save(sys.argv[1])
