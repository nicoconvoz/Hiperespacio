"""One star against copies of itself with 1 to 7 rhythms. Usage: python pared.py <folder with luz.pkl>"""
import sys,pickle
import murcielago as m, numpy as np
from multiprocessing import Pool
TIC=70489756
def f1(a): X,s,n=a; return m.listen(X,np.random.default_rng(s),n)
if __name__=="__main__":
    a=[a for a in pickle.load(open(sys.argv[1]+"/luz.pkl","rb")) if a[0]==TIC][0]; k=a[4].astype(int); f=a[5].astype(float); d=a[7]; t=k/144.; T=np.ptp(t)
    from ritmos import ritmos
    # every frequency, by strength
    r=f-f.mean(); n=int(144*T*8); fr=np.fft.rfftfreq(n,1/144.); fs=[]
    for _ in range(7):
        z=np.zeros(n); z[k-k[0]]=r; A=abs(np.fft.rfft(z)); A[(fr<2/T)|(fr>70)]=0; fs.append(fr[A.argmax()])
        B=np.array([np.ones_like(t)]+[g(2*np.pi*x*t) for x in fs for g in (np.sin,np.cos)]); c=np.linalg.lstsq(B.T,f,rcond=None)[0]; r=f-c@B
    am=np.hypot(c[1::2],c[2::2]); o=np.argsort(-am); print("ruido",a[6]/f.std(),"resto",r.std()/f.std(),"retardo",d); print([(round(fs[j],3),round(am[j]*1e6)) for j in o])
    jobs=[];tag=[]
    def add(name,g):
        X=m.points(k,g,d)
        for s in range(6): jobs.append((X,s,1500)); tag.append(name)
    rng=np.random.default_rng(3); add("la estrella",f)
    h=T/2+t[0]; 
    for q in range(1,8):
        g=sum(np.stack([B[1+2*j],B[2+2*j]]).T@c[1+2*j:3+2*j] for j in o[:q]); add(f"copia {q} ritmos",g+rng.normal(0,a[6],len(k))); 
        rest=(f-f.mean()-(g-g.mean())).std(); add(f"copia {q} ritmos + ruido de todo lo que falta ({100*rest/f.std():.0f} %)",g+rng.normal(0,rest,len(k)))
    with Pool(3) as p: v=np.array(p.map(f1,jobs))
    for x in dict.fromkeys(tag): w=v[[y==x for y in tag]]; print(x,round(w.mean(),2),"+-",round(w.std(),2))
