"""How evenly the points of the tower share the cells of every two and every three floors, five parts a floor, still and at 40 instants
of their going there and back. Compares the net in use, the one before, Yui's (exact by threes when still and not folded) and chance.
Usage: python torre_red.py"""
import itertools as it, sys
import numpy as np
sys.argv = ['x']; import torre as e
def yui(semilla=1):
    z=np.random.default_rng(semilla);U=np.array(list(it.product(range(5),repeat=4)));V=np.array([(1,x,y,(x*x+2*y*y)%5) for x in range(5) for y in range(5)]);D=[]
    for _ in range(10): b=U@V[z.permutation(25)[:12]].T%5;D.append(np.column_stack([z.permutation(5)[c] for c in b.T]))
    D=np.vstack(D);P=np.empty(D.shape)
    for j in range(12):
        for k in range(5): P[D[:,j]==k,j]=(k*1250+z.permutation(1250)+.5)/6250
    return P
C={k:list(it.combinations(range(10),k)) for k in (2,3)}
def peor(q,k):
    n=len(q);w=0
    for c in C[k]:
        i=q[:,c[0]]
        for x in c[1:]: i=i*5+q[:,x]
        w=max(w,abs(np.bincount(i,minlength=5**k)*5**k/n-1).max())
    return 100*w
paso=np.array([round(131072/180*(1+.13*i)) for i in range(9)])/131072
def mide(P,ts):
    r=[]
    for t in ts:
        h=1-abs(2*((P[:,3:]+t*paso)%1)-1);q=(np.clip(np.c_[P[:,0],h],0,.9999999)*5).astype(int);r.append((peor(q,2),peor(q,3)))
    r=np.array(r);return 'de a dos: quieta %.1f, moviendose %.1f a %.1f | de a tres: quieta %.1f, moviendose %.1f a %.1f'%(r[0,0],r[1:,0].min(),r[1:,0].max(),r[0,1],r[1:,1].min(),r[1:,1].max())
ts=[0,*np.random.default_rng(4).integers(1,5000,40)]
z=np.random.default_rng(6)
for n,P in (('en uso',e.PAREJO),('la anterior',(np.arange(6000)[:,None]*np.array([1,2279,1813,733,1663,209,649,761,2323,917,2099,2621])%6000+.5)/6000),('la de Yui',yui()),('al azar',np.random.default_rng(6).random((6250,12)))): print(n,mide(P,ts),flush=True)
