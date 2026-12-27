"""Can one kick make a branch as full as the real one? 3000 kicks near the wound, and the ceiling of the note. Usage: python capaz.py <folder>"""
import sys
from epocas import *
S=sys.argv[1]; m=Marco(tabla(S+"/Table7.fits")); p=np.load(S+"/orbita.npy"); st=(rio_de_hoy(p,m,901),m,p); rng=np.random.default_rng(5); n=3000; g=sortear(rng,n); g["s0"]=rng.uniform(-45,-25,n)
y=np.concatenate([lanzar({k:v[i:i+100] for k,v in g.items()},*st,lupa=True) for i in range(0,n,100)]); x=abs(y[...,0]+32)<6; w=y[...,5]; tot=(w*x).sum(1); sh=lambda a,b:(w*x*(y[...,1]>a)*(y[...,1]<b)).sum(1)/np.maximum(tot,1e-9)
r,c,esp,rio=sh(.8,2),tot,sh(-2,-.8),sh(-.5,.5); E=estrellas(S); s=(abs(E[:,0]+32)<6); f=1-E[s,8]; N=f.sum(); q=E[s,1]; print("real: rama",round(((q>.8)&(q<2)).sum()/N,2),"rio",round((abs(q)<.5).sum()/N,2),"espejo",round(((q<-.8)&(q>-2)).sum()/N,3))
k=(r>.15)&(r<.35)&(rio>.5)&(c>8); print("golpes con rama 15-35 % y rio en su lugar:",k.sum(),"de",n); L=nota(mapa(y),E)[0]-nota(mapa(QUIETO),E)[0][0]
for i in np.nonzero(k)[0][np.argsort(-L[k])][:10]: print("nota",round(L[i],1),"T",g["T"][i],"s0",round(g["s0"][i],1),"b",round(g["b"][i],3),"a",round(g["a"][i],3),"dv",round(g["dv"][i],1),"rama",round(r[i],2),"rio",round(rio[i],2),"espejo",round(esp[i],2))
# ceiling: the river drawn by its own stars
I=np.stack([E[:,0],E[:,1],*np.zeros((3,len(E)))],1)[E[:,8]<.99][None].astype(np.float32); print("techo (el rio dibujado por sus propias estrellas)",nota(mapa(I),E)[0][0]-nota(mapa(QUIETO),E)[0][0])
