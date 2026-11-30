# 01. Pisos 1 y 2: F₁ (serie y paralelo) y la superficie E × E

## Alcance

Este capítulo especifica los dos primeros pisos del paquete `tejido`:

- **Piso 1** (`tejido/f1.go`): el álgebra de conteos de puntos N(q) como polinomios en q con coeficientes enteros no
  negativos, con las operaciones *paralelo* (unión disjunta, suma) y *serie* (producto), y su lectura sobre F₁ (q = 1).
- **Piso 2** (`tejido/superficie.go`): la superficie E × E para la curva elíptica E: y² = x³ + x + 1 sobre F_p, la matriz
  de intersección (Gram) de cuatro divisores, su espectro por rotaciones de Jacobi y la verificación del índice de Hodge
  y de la cota de Hasse sobre los primos buenos 5 ≤ p ≤ 3000.

No cubre el piso 3 (la forma de Weil sobre ℤ, `tejido/weil.go`), ni los pisos posteriores (cadena, organismo, circuito,
etc.), ni los autovaloradores de dimensión arbitraria `AutovaloresN` (`tejido/weil.go:210-212`) y `AutovaloresSim`
(`tejido/circuito.go:158-160`); esos se tratan en los capítulos hermanos listados en `00-indice-y-arquitectura.md`. El
programa de línea de comandos que imprime estos resultados (`cmd/tejido/main.go:49-77`) se menciona sólo como consumidor.

Todas las rutas son relativas a la raíz del repositorio (módulo `github.com/nicoconvoz/Hiperespacio`, `go.mod`).

## Definiciones y notación

| Símbolo | Significado |
|---|---|
| F_q | Cuerpo finito de q elementos. |
| F₁ | "Cuerpo de un elemento"; operacionalmente, la evaluación de un conteo en q = 1. |
| N_X(q) | Conteo de puntos del objeto X sobre F_q, representado como polinomio Σ_k c_k q^k. |
| [n]_q | 1 + q + … + q^(n−1) (q-entero); [n]_q! = Π_{k=1..n} [k]_q. |
| E | Curva y² = x³ + x + 1. Discriminante Δ = −16(4·1³ + 27·1²) = −16·31. |
| N, N_p | #E(F_p), incluido el punto en el infinito o. |
| a, a_p | Traza de Frobenius: a = p + 1 − N. |
| π | Endomorfismo de Frobenius de E (grado p, inseparable). |
| f1, f2, D, G | Divisores sobre E × E: E × {o}, {o} × E, diagonal {(x, x)}, gráfico de Frobenius {(x, πx)}. |
| X·Y | Número de intersección de divisores. |
| "isla" | Un primo bueno p (terminología de `docs/HALLAZGOS.md`). |

Convención de grado: el polinomio nulo se representa como `[0]` y tiene `Dimension() = 0`, no −∞ (ver §1.1).

---

## 1. Piso 1: el tipo `Objeto` y el álgebra serie/paralelo

### 1.1 Representación y normalización: `Objeto`, `nuevo`

**Contrato.**

- `type Objeto struct{ coef []float64 }` (`tejido/f1.go:12-13`): `coef[k]` es el coeficiente de q^k. El campo no se
  exporta; los objetos sólo se obtienen por los constructores del paquete.
- `nuevo(c []float64) Objeto` (`tejido/f1.go:15-21`): precondición `c` arbitrario. Devuelve una copia de `c` sin ceros
  finales, conservando al menos un coeficiente.

**Algoritmo.** n ← len(c); mientras n > 1 y c[n−1] = 0, n ← n − 1 (`tejido/f1.go:16-19`); devuelve una copia
independiente de c[:n] (`tejido/f1.go:20`), de modo que el objeto no comparte memoria con el argumento.

**Invariantes.**

- I1 (forma normal): si len(coef) > 1 entonces coef[len−1] ≠ 0. Por lo tanto `Dimension()` es el grado exacto del
  polinomio (`tejido/f1.go:82`).
- I2 (inmutabilidad práctica): ninguna función del archivo modifica `coef` de un objeto existente; todas construyen
  un slice nuevo (`tejido/f1.go:41`, `tejido/f1.go:53`).
- I3 (positividad): los constructores públicos (`Punto`, `Recta`, `Proyectivo`) producen coeficientes enteros no
  negativos, y `Paralelo` y `Serie` preservan esa propiedad (suma y producto de no negativos). En consecuencia no hay
  cancelación del coeficiente principal y vale grado(A·B) = grado(A) + grado(B), que es lo que permite afirmar
  "las dimensiones se suman" (`tejido/f1.go:51`).

**Complejidad.** O(len(c)) tiempo y memoria.

### 1.2 Constructores: `Punto`, `Recta`, `Proyectivo`

**Contrato y fórmula.**

| Función | Referencia | N(q) | Dimensión |
|---|---|---|---|
| `Punto()` | `tejido/f1.go:23-24` | 1 | 0 |
| `Recta()` | `tejido/f1.go:26-27` | q | 1 |
| `Proyectivo(n)` | `tejido/f1.go:29-36` | 1 + q + … + q^n = [n+1]_q | n |

Precondición de `Proyectivo`: n ≥ 0. Con n = −1 se obtiene un `Objeto` de `coef` vacío (`make` de longitud 0,
`tejido/f1.go:31`); con n < −1 `make` entra en pánico. Ver "Límites conocidos".

**Complejidad.** `Proyectivo(n)`: O(n) tiempo y memoria.

### 1.3 `Paralelo(a, b)`: unión disjunta

**Contrato.** Entradas: dos `Objeto`. Salida: N_{a ⊔ b}(q) = N_a(q) + N_b(q) (`tejido/f1.go:38-49`).

**Algoritmo.** Reserva max(len(a.coef), len(b.coef)) coeficientes (`tejido/f1.go:40-41`), acumula coeficiente a
coeficiente (`tejido/f1.go:42-47`) y normaliza con `nuevo` (`tejido/f1.go:48`).

**Invariantes.** Conmutativo y asociativo (suma de polinomios); `Dimension(Paralelo(a,b)) = max(dim a, dim b)` bajo I3.

**Complejidad.** O(max(|a|, |b|)) tiempo y memoria, con |x| = len(x.coef).

**Pruebas.** `TestParallelAddsCounts` (`tejido/f1_test.go:17-26`): para a = P², b = A¹ y q ∈ {2, 5, 1} verifica
igualdad exacta `Paralelo(a,b).Contar(q) == a.Contar(q) + b.Contar(q)`.

### 1.4 `Serie(a, b)`: producto

**Contrato.** N_{a × b}(q) = N_a(q) · N_b(q) (`tejido/f1.go:51-60`). Precondición: len(a.coef) + len(b.coef) ≥ 1
(ver "Límites conocidos").

**Algoritmo.** Convolución directa: c tiene len(a)+len(b)−1 coeficientes (`tejido/f1.go:53`) y
c_{i+j} += a_i · b_j para todo i, j (`tejido/f1.go:54-58`); luego `nuevo` (`tejido/f1.go:59`).

**Invariantes.** Conmutativo, asociativo, distributivo sobre `Paralelo`; `Punto()` es neutro.
Bajo I3, dim(Serie(a,b)) = dim a + dim b.

**Complejidad.** Tiempo O(|a|·|b|); memoria O(|a| + |b|).

**Pruebas.**

- `TestSeriesMultipliesCountsAndAddsDimension` (`tejido/f1_test.go:28-40`): a = P², b = P³; igualdad exacta del producto
  de conteos en q ∈ {2, 5, 1} y dimensión 5.
- `TestSeriesMatchesBruteForceOverF5` (`tejido/f1_test.go:42-53`): (P¹ × P¹)(F₅) = 36 = (5+1)². Ver en
  "Límites conocidos" el alcance real de este "conteo por fuerza bruta".

### 1.5 `FactorialQ(n)`: banderas completas

**Contrato.** [n]_q! = Π_{k=1..n} [k]_q, el número de banderas completas en F_q^n; en q = 1 vale n!
(`tejido/f1.go:62-70`). Precondición: n ≥ 0 (para n ≤ 0 el bucle no itera y devuelve `Punto()`).

**Algoritmo.** x ← Punto(); para k = 1..n, x ← Serie(x, Proyectivo(k−1)) (`tejido/f1.go:65-68`), usando
`Proyectivo(k−1)` = [k]_q.

**Invariantes.** grado([n]_q!) = Σ_{k=1..n}(k−1) = n(n−1)/2; coeficientes enteros no negativos (los números de
Mahonian, inversiones de permutaciones), cuya suma es n!.

**Complejidad.** En el paso k, |x| = (k−1)(k−2)/2 + 1 y |Proyectivo(k−1)| = k, por lo que el costo es Θ(k³) y el
total Θ(n⁴). Memoria Θ(n²).

**Pruebas.** `TestThawToF1` (`tejido/f1_test.go:55-66`): P⁴(F₁) = 5; [5]_q!(1) = 120; [5]_q!(4) = 3.043.425.

### 1.6 `Contar(q)` y `Dimension()`

**Contrato.**

- `(o Objeto) Contar(q float64) float64` (`tejido/f1.go:72-79`): devuelve N(q) redondeado a 9 decimales.
- `(o Objeto) Dimension() int` (`tejido/f1.go:81-82`): devuelve len(coef) − 1.

**Algoritmo de `Contar`.** Horner de mayor a menor grado: s ← s·q + c_k (`tejido/f1.go:74-77`), seguido de
s ← round(s·10⁹)/10⁹ (`tejido/f1.go:78`). El redondeo existe para que las pruebas puedan comparar con `==`.

**Tolerancia numérica.** Para coeficientes enteros y q entero, Horner es exacto en `float64` mientras todos los
valores intermedios sean menores que 2⁵³ ≈ 9,007·10¹⁵. El redondeo a 10⁻⁹ es inocuo en ese régimen, pero para
|s| ≳ 9·10⁶ el producto s·10⁹ ya supera 2⁵³ y el redondeo deja de tener resolución sub-unitaria; la exactitud del
resultado depende entonces de la exactitud de Horner, no del redondeo.

**Complejidad.** `Contar`: O(|o|) tiempo, O(1) memoria. `Dimension`: O(1).

**Pruebas.** `TestPointCountsOneEverywhere` (`tejido/f1_test.go:5-15`): `Punto().Contar(q) = 1` para q ∈ {2, 3, 7, 1} y
dimensión 0.

### 1.7 Propiedad pre-registrada: los puntos solos no tejen dimensión

**Enunciado.** Toda expresión construida sólo con `Punto`, `Paralelo` y `Serie` tiene dimensión 0; agregar un factor
`Recta()` en serie la lleva a 1. Es consecuencia directa de §1.3-1.4: ambas operaciones sobre polinomios de grado 0
dan grado 0, y bajo I3 Serie suma grados.

**Iteración probada.** x₀ = 1, x_{i+1} = (x_i + 1)·2 (`tejido/f1_test.go:74-77`), cuya forma cerrada es
x_n = 3·2ⁿ − 2; para n = 20, x₂₀ = 3.145.726.

**Pruebas.** `TestPointsAloneNeverWeaveDimension` (`tejido/f1_test.go:68-84`): dimensión 0 tras 20 rondas y dimensión 1
tras `Serie(x, Recta())`. El veredicto se fijó antes de correr (comentario en `tejido/f1_test.go:68-72`).

**Resultado medido (H1, piso 1, `docs/HALLAZGOS.md:16-27`).** [5]_q! vale 3.043.425 en q = 4, 9.765 en q = 2 y 120 en
q = 1; veinte rondas de tejido de puntos dan 3.145.726 puntos y dimensión 0; con un hilo, dimensión 1. Lo imprime
`cmd/tejido/main.go:49-57`.

**Determinismo.** Todo el piso 1 es aritmética determinista; no hay semillas ni aleatoriedad.

---

## 2. Piso 2: la superficie E × E

### 2.1 Fundamento matemático

Sobre la superficie S = E × E (E de género 1) se consideran los cuatro divisores f1, f2, D, G. Sus intersecciones,
documentadas en `tejido/superficie.go:16-22`, son:

```
         f1   f2   D    G
  f1  [  0    1    1    p ]
  f2  [  1    0    1    1 ]
  D   [  1    1    0    N ]
  G   [  p    1    N    0 ]
```

Justificación de cada entrada (según el comentario de la fuente):

- Autointersecciones nulas: para una curva de género g, D·D = 2 − 2g = 0; las fibras tienen autointersección 0; G·G =
  deg(π)·(2 − 2g) = 0 (`tejido/superficie.go:18`).
- f1·f2 = f1·D = f2·D = 1 (`tejido/superficie.go:19`).
- f1·G = p: los puntos (x, o) con πx = o; la única raíz es x = o, con multiplicidad deg π = p
  (`tejido/superficie.go:20`).
- f2·G = 1 (`tejido/superficie.go:21`).
- D·G = N: los puntos fijos de π son exactamente E(F_p) (`tejido/superficie.go:22`).

**Índice de Hodge.** En una superficie proyectiva lisa, la forma de intersección sobre el grupo de Néron-Severi tiene
exactamente una dirección positiva. Restringida al plano generado por D y G ortogonalmente a las fibras da
m² + a·m·n + p·n² ≥ 0 para todos m, n enteros, cuyo discriminante obliga a² ≤ 4p; como p es primo y a entero, a² ≠ 4p,
luego a² < 4p (cota de Hasse) (`tejido/superficie.go:24-26`).

**Identidad algebraica (derivación de este capítulo, no presente en el código).** Desarrollando el determinante de la
matriz anterior y sustituyendo N = p + 1 − a:

```
det Gram(p, N) = N² − 2Np − 2N + p² − 2p + 1 = a² − 4p
```

(verificado simbólicamente con SymPy al redactar este capítulo). Por lo tanto la matriz es no singular para todo primo
p, y el signo del determinante distingue los dos regímenes: det < 0 (Hasse cumplida) es compatible con signatura
(1, 3); det > 0 (Hasse violada) obliga a un número par de autovalores negativos, que en los casos probados resulta en
dos positivos. Esto explica por qué el control de §2.6 detecta la ruptura. El código no usa esta identidad: decide por
conteo de autovalores.

### 2.2 `PuntosCurva(p)`: conteo de #E(F_p)

**Contrato.** `PuntosCurva(p int) int` (`tejido/superficie.go:28-42`). Precondición: p primo impar, p ∤ Δ (p ≠ 2, 31).
Devuelve N = 1 + Σ_{x ∈ F_p} (1 + χ(x³ + x + 1)), con χ el símbolo de Legendre.

**Algoritmo.** n ← 1 (punto en el infinito) (`tejido/superficie.go:31`). Para cada x ∈ {0, …, p−1}:
r ← (x²·x + x + 1) mod p (`tejido/superficie.go:33`); si r = 0 suma 1 (`tejido/superficie.go:35-36`); si
r^((p−1)/2) ≡ 1 (mod p), criterio de Euler, suma 2 (`tejido/superficie.go:37-38`); en otro caso no suma.

**Auxiliar `potMod(b, e, m)`** (`tejido/superficie.go:44-54`): exponenciación binaria b^e mod m, O(log e)
multiplicaciones.

**Invariantes y tolerancia.** Aritmética entera exacta. Los productos intermedios son < p², por lo que no hay desborde
de `int` (64 bits en amd64) para p < 3·10⁹.

**Complejidad.** O(p log p) tiempo, O(1) memoria.

**Pruebas.** `TestCurveCountOverF5ByHand` (`tejido/superficie_test.go:8-15`): N₅ = 9 (x = 0, 2, 3, 4 dan dos puntos
cada uno; x = 1 ninguno), de donde a₅ = −3.

### 2.3 `PrimosBuenos(tope)`

**Contrato.** `PrimosBuenos(tope int) []int` (`tejido/superficie.go:56-74`): primos p con 5 ≤ p ≤ tope y p ≠ 31, en
orden creciente.

**Algoritmo.** Criba de Eratóstenes sobre [2, tope] (`tejido/superficie.go:60-68`); selecciona p ≥ 5 y p ≠ 31
(`tejido/superficie.go:69-71`). Los primos malos son 2 y 31 (divisores de Δ = −16·31); el 3 es bueno pero se excluye
por convención, para coincidir con las 427 islas del Hallazgo 167 (`tejido/superficie.go:56-58`).

**Invariante.** |PrimosBuenos(3000)| = π(3000) − 3 = 430 − 3 = 427.

**Complejidad.** O(tope log log tope) tiempo, O(tope) memoria.

### 2.4 `Gram(p)` y `gramConConteo(p, n)`

**Contrato.**

- `Gram(p int) [4][4]float64` (`tejido/superficie.go:76-77`): matriz de §2.1 con N = `PuntosCurva(p)`.
- `gramConConteo(p, n int) [4][4]float64` (`tejido/superficie.go:79-87`): la misma matriz con un conteo n arbitrario;
  existe para inyectar conteos falsos en la prueba de control. Orden de filas y columnas: (f1, f2, D, G).

**Invariantes.** Simétrica, diagonal nula, entradas enteras representadas exactamente en `float64`.

**Complejidad.** La de `PuntosCurva`: O(p log p).

**Pruebas.** `TestGramMatrixOverF5` (`tejido/superficie_test.go:17-30`): igualdad exacta con la matriz esperada para p = 5,
N = 9.

### 2.5 `Autovalores(m)`: Jacobi cíclico 4 × 4

**Contrato.** `Autovalores(m [4][4]float64) []float64` (`tejido/superficie.go:89-128`). Precondición: m simétrica (no se
verifica). Salida: los cuatro autovalores en orden creciente (`tejido/superficie.go:125-127`). El argumento se pasa
por valor (arreglo), por lo que no se modifica.

**Algoritmo.**

1. Hasta 100 barridos (`tejido/superficie.go:93`). En cada uno calcula off = Σ_{i<j} a_ij²
   (`tejido/superficie.go:94-99`) y termina si off < 10⁻³⁰ (`tejido/superficie.go:100-102`).
2. Para cada par (p, q), p < q, con a_pq ≠ 0 (`tejido/superficie.go:103-107`):
   - θ = (a_qq − a_pp) / (2·a_pq) (`tejido/superficie.go:108`);
   - t = sgn(θ) / (|θ| + √(θ² + 1)), la raíz menor de t² + 2θt − 1 = 0 (`tejido/superficie.go:109`); con θ = 0,
     `math.Copysign(1, 0)` = +1, rotación de 45°;
   - c = 1/√(t² + 1), s = t·c (`tejido/superficie.go:110-111`);
   - A ← A·J sobre las columnas p, q (`tejido/superficie.go:112-116`) y A ← Jᵀ·A sobre las filas p, q
     (`tejido/superficie.go:117-121`), con J la rotación de Givens [[c, s], [−s, c]] en el plano (p, q). El resultado
     anula a_pq salvo error de redondeo.
3. Los autovalores son la diagonal final, ordenada con `sort.Float64s` (`tejido/superficie.go:125-126`).

No se acumulan autovectores.

**Invariantes.** Cada rotación es una semejanza ortogonal: preserva el espectro, la simetría (salvo redondeo) y la norma
de Frobenius.

**Tolerancias.** Criterio de parada absoluto off < 10⁻³⁰, no relativo a ‖A‖. Para matrices con entradas del orden de
p ≈ 3000 el error de redondeo residual en los elementos fuera de la diagonal puede no bajar de ese umbral, en cuyo caso
el bucle agota los 100 barridos; el resultado sigue siendo correcto porque Jacobi converge cuadráticamente y el costo
es acotado. Cuál de los dos caminos de salida se toma no está instrumentado (**no verificado**).

**Complejidad.** Por barrido: 6 rotaciones × O(4) actualizaciones por fila/columna; con el tope de 100 barridos, O(1)
tiempo (a lo sumo 600 rotaciones) y O(1) memoria.

**Pruebas.** `TestEigenvaluesKnownMatrix` (`tejido/superficie_test.go:32-42`): la matriz por bloques
[[2,1],[1,2]] ⊕ (−1) ⊕ (5) debe dar {−1, 1, 3, 5} con error absoluto ≤ 10⁻¹².

### 2.6 Propiedades verificadas: índice de Hodge, Hasse y control

| Propiedad | Enunciado | Umbral | Prueba |
|---|---|---|---|
| Índice de Hodge | Para cada p ∈ PrimosBuenos(3000), `Autovalores(Gram(p))` tiene exactamente un valor > 10⁻⁹ | 10⁻⁹ absoluto | `TestHodgeIndexOnEveryGoodIsland` (`tejido/superficie_test.go:44-58`) |
| Cota de Hasse | Para cada p ∈ PrimosBuenos(3000), a² < 4p con a = p + 1 − N_p (aritmética entera) | exacta | `TestHasseFollowsFromTheFabric` (`tejido/superficie_test.go:60-69`) |
| Control negativo | Con p = 101 y conteo falso n = p + 1 + 21 (a = −21, a² = 441 > 404 = 4p), `gramConConteo` debe tener ≥ 2 autovalores > 10⁻⁹ | 10⁻⁹ absoluto | `TestFakeCountBreaksTheFabric` (`tejido/superficie_test.go:71-85`) |

Ambas propiedades positivas están pre-registradas en los comentarios de las pruebas
(`tejido/superficie_test.go:44-45`, `tejido/superficie_test.go:60-61`). La prueba de Hasse no usa el espectro: comprueba
la desigualdad directamente sobre los conteos, que es la conclusión del argumento de Weil, no su paso intermedio.

**Resultados medidos (H1, piso 2, `docs/HALLAZGOS.md:29-40`).** 427 de 427 islas tienen exactamente una dirección
positiva; la isla más tensa alcanza a²/4p = 0,9834; el conteo falso abre una segunda dirección positiva. Los imprime
`cmd/tejido/main.go:59-77`, que usa el mismo umbral 10⁻⁹ (`cmd/tejido/main.go:66`) y calcula
max_p a²/(4p) (`cmd/tejido/main.go:73-74`).

**Determinismo.** No hay aleatoriedad: `PuntosCurva`, `PrimosBuenos`, `Gram` y `Autovalores` son funciones puras de
sus argumentos. Las pruebas del piso 2 corren en conjunto en el orden de 0,3 s en la máquina de desarrollo (salida de
`go test -v`, no es un banco de rendimiento).

---

## Límites conocidos

1. **Valor cero de `Objeto`.** `Objeto{}` (coef nulo) no es un objeto válido: `Dimension()` devuelve −1
   (`tejido/f1.go:82`) y `Serie(Objeto{}, Objeto{})` entra en pánico al pedir `make` de longitud −1
   (`tejido/f1.go:53`). `Proyectivo(n)` con n < −1 también entra en pánico (`tejido/f1.go:31`). No hay validación de
   argumentos.
2. **Grado del polinomio nulo.** Por la normalización de `nuevo` (`tejido/f1.go:17`), el polinomio nulo tiene
   dimensión 0, no −∞. No es alcanzable desde los constructores públicos, pero lo sería si se expusieran coeficientes
   negativos, en cuyo caso I3 y la aditividad de dimensiones dejarían de valer.
3. **Exactitud de `Contar`.** Es exacta para conteos enteros menores que 2⁵³; por encima, `float64` pierde unidades y el
   redondeo a 10⁻⁹ (`tejido/f1.go:78`) no lo compensa. Para |s| > ~1,8·10²⁹⁹, s·10⁹ desborda a +Inf. No se probó
   ningún caso por encima de 3.145.726.
4. **Alcance de `TestSeriesMatchesBruteForceOverF5`.** La "fuerza bruta" sólo cuenta los 6 puntos de P¹(F₅) y los eleva
   al cuadrado (`tejido/f1_test.go:45-49`); no enumera pares ni coordenadas proyectivas. Verifica la aritmética de
   `Serie`, no la geometría de P¹ × P¹.
5. **Las intersecciones no se calculan.** Las entradas de `Gram` están escritas a mano a partir de la teoría
   (`tejido/superficie.go:16-22`); el código no calcula intersecciones geométricas. Lo único que depende de la curva es
   N_p. Las pruebas del índice de Hodge verifican, por lo tanto, una propiedad de la matriz paramétrica (equivalente,
   por la identidad det = a² − 4p, a la cota de Hasse sobre los conteos), no una propiedad de una superficie construida.
6. **Curva única y rango fijo.** Sólo E: y² = x³ + x + 1, sólo 5 ≤ p ≤ 3000, p ≠ 31. El primo 3 se excluye por
   convención (`tejido/superficie.go:56-58`). `PuntosCurva` no es válida para p = 2 (con (p−1)/2 = 0 el criterio de
   Euler devuelve siempre 1) ni para primos malos; no se valida la precondición.
7. **Tolerancias absolutas.** Tanto la parada de Jacobi (10⁻³⁰, `tejido/superficie.go:100`) como el umbral de
   positividad (10⁻⁹, `tejido/superficie_test.go:50`, `tejido/superficie_test.go:79`) son absolutos, no relativos a la
   escala de la matriz. Son criterio, no medición. Con a² cercano a 4p el autovalor positivo pequeño se acerca a cero;
   en el rango probado la isla más tensa (a²/4p = 0,9834, H1) se clasifica correctamente, pero no hay prueba de margen
   que cuantifique la distancia mínima de ese autovalor al umbral (**no verificado**).
8. **Autovalores sin autovectores.** `Autovalores` no devuelve la dirección positiva, sólo cuántas hay; no puede usarse
   para reconstruir la forma m² + a·mn + p·n² explícitamente.
9. **Lectura del resultado.** Que el índice de Hodge "implica" Hasse es un teorema clásico (Weil, 1948), no algo que
   este código demuestre: el código lo comprueba numéricamente en 427 casos finitos y muestra con un control que la
   prueba no es ciega.
