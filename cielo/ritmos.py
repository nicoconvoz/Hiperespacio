"""Independent rhythms of each star, counted one by one: the check on the bat. Usage: python ritmos.py <folder with luz.pkl and oido.pkl>"""
import sys,pickle,itertools,time
import murcielago as m, numpy as np
from multiprocessing import Pool
def ritmos(k,f,mx=30,todos=False):
    t=k/144.; T=np.ptp(t); r=f-f.mean(); fs=[]
    fr=np.arange(1,int(60*T*8))/(T*8); n=int(round(144*T*8)); fr=np.fft.rfftfreq(n,1/144.)
    while len(fs)<mx:
        z=np.zeros(n); z[k-k[0]]=r; A=2*np.abs(np.fft.rfft(z))/len(k); A[fr<2/T]=0; A[fr>70]=0; i=A.argmax()
        w=(abs(fr-fr[i])<5)&(fr>2/T); 
        if A[i]<5*np.median(A[w])*1.0/.83: break      # 5 times the mean of a noise spectrum around it
        fs.append(fr[i])
        for _ in range(2):                             # all frequencies refined together, one Newton step each
            B=np.concatenate([[np.ones_like(t)]]+[[np.sin(2*np.pi*x*t),np.cos(2*np.pi*x*t)] for x in fs]); c=np.linalg.lstsq(B.T,f,rcond=None)[0]
            a,b=c[1::2],c[2::2]; D=np.array([2*np.pi*(t-t.mean())*(a[j]*np.cos(2*np.pi*x*t)-b[j]*np.sin(2*np.pi*x*t)) for j,x in enumerate(fs)])
            s=np.linalg.lstsq(np.concatenate([B,D]).T,f,rcond=None)[0][-len(fs):]; fs=[x+np.clip(q,-.3/T,.3/T) for x,q in zip(fs,s)]
        B=np.concatenate([[np.ones_like(t)]]+[[np.sin(2*np.pi*x*t),np.cos(2*np.pi*x*t)] for x in fs]); c=np.linalg.lstsq(B.T,f,rcond=None)[0]; r=f-c@B
    if not fs: return [] if todos else ([],[],1.)
    am=np.hypot(c[1::2],c[2::2]); o=np.argsort(-am); ind=[]
    for j in o:
        x=fs[j]; tol=.5/T; comb=any(abs(x-abs(sum(p*q for p,q in zip(n_,b_))))<tol for L in (1,2) for b_ in itertools.combinations([i[0] for i in ind[:3]]+[i[0]/2 for i in ind[:1]],L) for n_ in itertools.product(*[[-3,-2,-1,1,2,3,4,5,6,7,8] if L==1 else [-2,-1,1,2]]*L))
        close=any(abs(x-fs[l])<1.5/T for l in o[:list(o).index(j)])
        if not comb and not close: ind.append((x,am[j]))
    return fs if todos else (ind,len(fs),r.std()/f.std())
def una(a):
    tic,mag,R,T,k,f,e,d=a; k=k.astype(int); f=f.astype(float); rng=np.random.default_rng(tic+7); X=m.points(k,f,d)
    if len(X)<900: return None
    ind,n,res=ritmos(k,f); return tic,mag,R,T,e/f.std(),d,ind,n,res,f.std()
if __name__=="__main__":
    k=np.arange(3700); rng=np.random.default_rng(1); P=np.array([1,2**.5,3**.5*.77,5**.5*.71,7**.5*.33])*31.7
    for d in (1,2,4,5): f=sum(np.sin(2*np.pi*k/P[i]+i) for i in range(d)); f+=.05*f.std()*rng.standard_normal(3700); q=ritmos(k,f); print("control",d,"independientes",len(q[0]),"total",q[1])
    q=ritmos(k,rng.standard_normal(3700)); print("control ruido",len(q[0]))
    oi={x[0]:x[7:9] for x in pickle.load(open(sys.argv[1]+"/oido.pkl","rb"))}
    o=[a for a in pickle.load(open(sys.argv[1]+"/luz.pkl","rb")) if a[0] in oi and np.isfinite(oi[a[0]][0])]; t=time.time()
    with Pool(3) as p: r=[x for x in p.imap_unordered(una,o,2) if x]
    r=[x+oi[x[0]] for x in r]; pickle.dump(r,open(sys.argv[1]+"/ritmos.pkl","wb")); print(round(time.time()-t),"s")
    def fuertes(x): return sum(q[1]>.1*x[6][0][1] for q in x[6]) if x[6] else 0
    n=np.array([fuertes(x) for x in r]); h=np.array([x[10] for x in r]); print("ritmos fuertes -> cuantas, dimension mediana [16,84]")
    for i in range(0,31):
        g=n==i
        if g.any(): print(i,g.sum(),np.round(np.percentile(h[g],[50,16,84]),2))
    rk=lambda v:np.argsort(np.argsort(v)); print("correlacion de rangos",np.corrcoef(rk(n),rk(h))[0,1])
    print("CON 4 RITMOS FUERTES"); 
    for x in sorted([x for x in r if fuertes(x)==4],key=lambda x:x[8]): print(x[0],np.round(x[1:6],3),"oido",round(x[10],2),"azar",round(x[11],2),"resto",round(x[8],3),"total",x[7],[(round(a,3),round(b*1e6)) for a,b in x[6][:6]])
