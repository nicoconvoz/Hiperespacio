"""Read every light curve on disk into one file. Usage: CURVAS=<folder of .fits> python repasar.py <luz.pkl> <ship root>"""
import sys,os,json,time,pickle
import murcielago as m, numpy as np
from multiprocessing import Pool
C=os.environ.get("CURVAS","")+"/"
def una(x):
    try:
        r=m.read(C+x["nom"])
        if r is None: return None
        k,f,e=r; return x["tic"],x["mag"],x["radio"],x["teff"],k.astype(np.int16),f.astype(np.float32),float(e),m.delay_of(k,f)
    except Exception as ex: return repr(ex)
if __name__=="__main__":
    s=[x for x in json.load(open(sys.argv[2]+"/datos/s106/cabeceras.json")) if os.path.exists(C+x["nom"])]; t=time.time(); o=[]; mal=0; sin=0
    with Pool(3) as p:
        for i,r in enumerate(p.imap_unordered(una,s,32)):
            if isinstance(r,tuple): o.append(r)
            elif r is None: sin+=1
            else: mal+=1; mal<4 and print(r,flush=True)
            if i%1000==999: print(i+1,len(s),round(time.time()-t),"s",flush=True)
    pickle.dump(o,open(sys.argv[1],"wb")); print("curvas",len(s),"leidas",len(o),"sin luz util",sin,"errores",mal,round(time.time()-t),"s")
    q=np.array([a[6]/a[5].std() for a in o]); d=np.array([a[7] for a in o]); print("ruido<5%",(q<.05).sum(),"<10%",(q<.1).sum(),"y ritmo corto (<1,7 d)",((q<.1)&(d<60)).sum(),((q<.05)&(d<60)).sum())
