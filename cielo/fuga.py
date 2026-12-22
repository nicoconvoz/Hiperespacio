"""Does gravity leak on its way here? GW170817: the same event measured with light and with gravity.

Light gives the distance to the host galaxy NGC 4993: 40.7 +- 1.4 (random) +- 1.9 (systematic) Mpc
(Cantiello et al. 2018, surface brightness fluctuations). Gravity gives its own distance from the strength of the wave:
if part of it leaked into another dimension, the wave would arrive weaker and gravity would say "farther".
Fraction of the wave's amplitude that arrives = light distance / gravity distance.

Data: LIGO/Virgo posterior samples, DCC P1800061 (not stored in this repository). Usage: python -I fuga.py <folder with the two .dat.gz>
"""
import gzip, hashlib, os, sys
import numpy as np

SHA = {"low": "c641b776bc4a65fc101d84989b8f12597d2936031219c65d69a5c824d69c464a",
       "high": "619c3469e23a3fb324bc6f2cf12229c15cac907e424c2fc4f134294cdca4bb2c"}
DL, SL = 40.7, np.hypot(1.4, 1.9)      # Mpc
N = 400_000
rng = np.random.default_rng(170817)

def read(folder, spin):
    p = os.path.join(folder, f"{spin}_spin_PhenomPNRT_posterior_samples.dat.gz")
    b = open(p, "rb").read()
    assert hashlib.sha256(b).hexdigest() == SHA[spin], "the file is not the published one"
    t = np.loadtxt(gzip.decompress(b).decode().splitlines(), skiprows=1, usecols=(0, 1))
    a = np.degrees(np.arccos(t[:, 0]))
    return np.minimum(a, 180 - a), t[:, 1]   # tilt of the axis to the line of sight, gravity distance

# Angle of the jet, seen with light (radio and optical), so it does not use the strength of the wave.
ANGLES = {"no angle": None, "jet 14-28 deg": (14, 28), "jet 19-25 deg": (19, 25)}

def weights(a, d, ang, power):
    w = d ** -power                          # LIGO's prior is d^2; 3 leaves it flat in log(distance), 0 leaves it as it is
    if ang: w = w * ((a >= ang[0]) & (a <= ang[1])) / np.sin(np.radians(a))   # isotropic prior replaced by the jet's
    return w / w.sum()

def q(x): return np.percentile(x, [2.5, 16, 50, 84, 97.5])

def run(a, d, ang, power, leak=0.0):
    w = weights(a, d, ang, power)
    g = rng.choice(d, N, p=w) / (1 - leak)
    l = rng.normal(DL, SL, N)
    miss = 1 - l / g                         # amplitude that is missing (negative: more than expected)
    dim = 4 + 2 * np.log(g / l) / np.log(l)  # leak starting at 1 Mpc: h ~ d^-(D-2)/2
    return g, miss, dim, 1 / (w ** 2).sum()

if __name__ == "__main__":
    for spin in ("low", "high"):
        a, d = read(sys.argv[1], spin)
        print(f"\n== {spin} spin, {len(d)} samples; as published by LIGO, distance 5/50/95 % = {np.percentile(d, [5, 50, 95]).round(1)}")
        for name, ang in ANGLES.items():
            for power in (3, 0):
                g, m, dim, ess = run(a, d, ang, power)
                print(f"{name:14} prior d^{2-power:+d} n_eff {ess:6.0f} | gravity distance {q(g)[[1,2,3]].round(1)} | missing % 95: {(100*q(m)).round(0)[[0,2,4]]} 68: {(100*q(m)).round(0)[[1,3]]} | P(missing>0) {(m>0).mean():.2f} | D {q(dim)[[1,2,3]].round(2)}")
    print("\n== control: a leak put in by hand; is it recovered and is zero left outside the 95 %?")
    a, d = read(sys.argv[1], "low")
    base = np.median(run(a, d, ANGLES["jet 14-28 deg"], 3)[1])
    for leak in (0, .1, .2, .3, .4, .5):
        m = run(a, d, ANGLES["jet 14-28 deg"], 3, leak)[1]
        lo, _, mid, _, hi = q(m)
        print(f"put {100*leak:3.0f} % -> expected {100*(1-(1-base)*(1-leak)):5.1f} %, measured {100*mid:5.1f} % [{100*lo:.0f}, {100*hi:.0f}] seen: {lo > 0}")
