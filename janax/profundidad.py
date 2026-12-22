"""The Captain's question: between the crowded folds, is there half of the half of the half, short in three dimensions and
huge in others? Levels of the gaps of the word, their ratio, where they stop, and the same places read in d dimensions."""
import numpy as np
P, M = 2654435761, 2**32
def elegidas(n, c): return sorted(sorted(range(n), key=lambda k: ((k*P) % M, k))[:c])
def saltos(v): return sorted({b-a for a, b in zip(v, v[1:])})
fib = [1, 2]
while fib[-1] < M: fib.append(fib[-1]+fib[-2])
print("1. saltos entre puertas vecinas a lo largo del hilo (12 puertas)")
for L in (11, 13, 15, 17, 19, 21, 23, 25, 31): g = saltos(elegidas(L**3, 12)); print(f"   L={L}: {g}  Fibonacci {[x in fib for x in g]}  resto al dar vueltas de {L}: {[min(x % L, L-x % L) for x in g]}")
az = np.random.default_rng(3); print("   al azar, L=21:", saltos(sorted(int(x) for x in az.choice(9261, 12, replace=False))))
print("2. niveles: el acercamiento record a la primera puerta, a medida que el hilo se alarga")
rec = []; mejor = M; k = 1; a, b = 0, 1                                     # exact records by the continued fraction of P/M
x, y = P, M; q0, q1 = 0, 1; coc = []
while x: q = y//x; coc.append(q); y, x = x, y-q*x; q0, q1 = q1, q*q1+q0; d = (q1*P) % M; rec.append((q1, min(d, M-d)/M))
print("   cocientes:", coc)
r = [b[1]/a[1] for a, b in zip(rec, rec[1:]) if a[1] and b[1]]; n1 = next((i for i, c in enumerate(coc[2:], 2) if c != 1), len(coc))
print(f"   niveles seguidos iguales: {n1}; razon de achique en los niveles 5 a {n1-4}: {min(r[5:n1-5]):.5f} a {max(r[5:n1-5]):.5f} (mitad = 0.5; oro = {(5**.5-1)/2:.5f}); se corta en el salto {rec[n1-1][0]:,}")
print("   suma de todos los niveles sobre el primero:", round(sum((( 5**.5-1)/2)**i for i in range(200)), 4), "(con mitades: 2)")
print("3. los mismos 4096 lugares y las mismas 12 puertas, tejidos en d dimensiones: pasos medios entre puertas / entre lugares al azar")
D = elegidas(4096, 12); Z = [int(v) for v in az.integers(0, 4096, 4000)]
def pasos(u, v, L, d):
    t = 0
    for _ in range(d): e = abs(u % L-v % L); t += min(e, L-e); u //= L; v //= L
    return t
for d in (1, 2, 3, 4, 6, 12):
    L = round(4096**(1/d)); p = np.mean([pasos(a, b, L, d) for a, b in zip(D, D[1:])]); q = np.mean([pasos(a, b, L, d) for a, b in zip(Z[::2], Z[1::2])]); print(f"   d={d:2d} (lado {L}): vecinas {p:8.2f}   azar {q:8.2f}   cociente {p/q:.2f}")
D = elegidas(9261, 12); print("   en el cuerpo de 21: vecinas en el hilo a", round(float(np.mean(np.diff(D))), 1), "pasos en d=1 y", round(float(np.mean([pasos(a, b, 21, 3) for a, b in zip(D, D[1:])])), 2), "en d=3")
print("4. prediccion escrita antes de medir: 34, 55 y 89 (numeros de la escalera) amontonan en x")
def franja(v, L): v = sorted(set(v)); return L+1-max((b-a) for a, b in zip(v, v[1:]+[v[0]+L]))
def doce(L):                                                              # the 12 lowest of L^3 without sorting them all
    n = L**3; h = (np.arange(n, dtype=np.uint64)*np.uint64(P)) % np.uint64(M); return np.argpartition(h, 12)[:12]
f = {L: franja([int(s) % L for s in doce(L)], L)/L for L in range(11, 101)}
print("   franja/lado:", {L: round(f[L], 2) for L in (13, 21, 34, 55, 89)}, "; los demas de 11 a 100: mediana", round(float(np.median([v for L, v in f.items() if L not in (13, 21, 34, 55, 89)])), 2)); print("   los mas amontonados:", [(L, round(v, 2)) for L, v in sorted(f.items(), key=lambda t: t[1])[:16]])
