"""The mirror of the river: the stars on one side against the same strip on the other side. A cloud round the river fills both; a branch only one.
Usage: python espejo_rio.py <folder with Table7.fits>"""
import sys
from math import comb
import numpy as np
from rio import tabla
t = tabla(sys.argv[1]+"/Table7.fits"); q = lambda n: t[n].astype(float); x, y, v, a, b = map(q, ("phi1", "DELTA_PHI2", "DELTA_VGSR", "DELTA_PM_PHI1", "DELTA_PM_PHI2")); ok = q("P_THIN")+q("P_COCOON") > .5; frio = ok & (abs(v) < 10) & (abs(a) < .5) & (abs(b) < .4)
print("strip of phi1 | all members: one side, the other | the ones that move with the river: one side, the other   (0.8 to 2 degrees away)")
r = []
for f in np.arange(-80, 15, 10):
    s = (x >= f) & (x < f+10); n = [(g & s & (abs(k*y-1.4) < .6)).sum() for g in (ok, frio) for k in (1, -1)]; r.append(n); print(int(f), n)
r = np.array(r); N, k = r[:, 2]+r[:, 3], np.maximum(r[:, 2], r[:, 3]); p = np.array([2*sum(comb(n, i) for i in range(m, n+1))/2**n if n else 1 for n, m in zip(N, k)]).clip(max=1); i = p.argmin(); print("most one-sided strip:", int(np.arange(-80, 15, 10)[i]), "chance", p[i], "after looking at", len(p), "strips", min(1, p[i]*len(p)))
s = frio & (y > .8) & (y < 2) & (x > -40) & (x < -20); e = np.stack([q("V_ERR"), q("PM_PHI1_ERR"), q("PM_PHI2_ERR")], 1)[s]; d = np.stack([v, a, b], 1)[s]; w = 1/(e**2+np.array([2.5, .06, .06])**2); m = (d*w).sum(0)/w.sum(0); print("the branch moves apart from the river by: V, pm1, pm2", m.round(3), "+-", (w.sum(0)**-.5).round(3), "from", s.sum(), "stars")
