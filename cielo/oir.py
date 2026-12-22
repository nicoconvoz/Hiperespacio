"""Dimension of every clear star with a short rhythm. Usage: python oir.py <folder with luz.pkl>"""
import sys,pickle,time
import murcielago as m, numpy as np
from multiprocessing import Pool
def una(a):
    tic,mag,R,T,k,f,e,d=a; k=k.astype(int); f=f.astype(float); rng=np.random.default_rng(tic)
    X=m.points(k,f,d)
    if len(X)<900: return tic,mag,R,T,e/f.std(),d,len(X),np.nan,np.nan,f.std()
    kk,g=m.scramble(k,f,rng); return tic,mag,R,T,e/f.std(),d,len(X),m.listen(X,rng,1200),m.listen(m.points(kk,g,d),rng,1200),f.std()
if __name__=="__main__":
    o=[a for a in pickle.load(open(sys.argv[1]+"/luz.pkl","rb")) if a[6]/a[5].std()<.1 and a[7]<60]; t=time.time()
    rng=np.random.default_rng(1); k=np.arange(3700); P=np.array([1,2**.5,3**.5*.77,5**.5*.71,7**.5*.33])*31.7
    for d in range(1,6): f=sum(np.sin(2*np.pi*k/P[i]+i) for i in range(d)); f+=.05*f.std()*rng.standard_normal(3700); print("control",d,round(m.listen(m.points(k,f,m.delay_of(k,f)),rng,1200),2))
    with Pool(3) as p: r=list(p.imap_unordered(una,o,4))
    pickle.dump(r,open(sys.argv[1]+"/oido.pkl","wb")); v=np.array([x[:10] for x in r],float); h=v[:,7]; ok=np.isfinite(h); print("oidas",ok.sum(),"sin puntos",(~ok).sum(),round(time.time()-t),"s"); print("dimension",np.histogram(h[ok],[0,.8,1.3,1.8,2.4,2.9,3.4,4,5,9]))
    v=v[ok][np.argsort(-h[ok])]; print("TIC mag radio Teff ruido retardo puntos DIM azar amplitud"); 
    for x in v[:22]: print(int(x[0]),*np.round(x[1:],4))
    print("mas simples"); [print(int(x[0]),*np.round(x[1:],4)) for x in v[-6:]]
