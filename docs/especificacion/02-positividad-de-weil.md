# 02. Piso 3: la forma de positividad de Weil desde los primos

> **Especificación técnica para ingenieros expertos.** Describe `tejido/weil.go` tal como está implementado, con su
> referencia `ruta:línea` (relativa a la raíz del repositorio). Lo que no está cubierto por una prueba automática se
> dice explícitamente.

## Alcance

Este capítulo cubre el tercer piso del Hallazgo H1: la construcción de la forma cuadrática de Weil sobre una familia de
campanas gaussianas pares, calculada por la fórmula explícita **usando sólo primos** (pesos de von Mangoldt), el término
del polo y el lugar arquimediano (digamma compleja); el juez que la recalcula sumando sobre ceros conocidos de ζ; el
control del cuarteto fugado; el señuelo de Cramér; y el diagonalizador simétrico por rotaciones de Jacobi
(`AutovaloresN`). Todo está en `tejido/weil.go:1-256` y sus pruebas en `tejido/weil_test.go:1-85`; el programa que
imprime las mediciones de H1 está en `cmd/tejido/main.go:85-122`.

No cubre los pisos 1 y 2 de H1 (conteos sobre F₁ y la superficie E × E, `tejido/f1.go`, `tejido/superficie.go`; la
función homónima `Gram(p int)` de `tejido/superficie.go:77` es otra cosa y se documenta allí), ni los hallazgos H2 a H7.
Esos temas están en los capítulos hermanos de este directorio, enumerados en el índice `00-indice-y-arquitectura.md`.

## Definiciones y notación

- ζ(s): función zeta de Riemann. Sus ceros no triviales se escriben ρ = 1/2 + iγ. Bajo la hipótesis de Riemann (HR),
  γ ∈ ℝ.
- Λ(n): función de von Mangoldt; Λ(pᵏ) = log p, Λ(n) = 0 si n no es potencia de primo.
- ψ(z): función digamma, ψ = Γ'/Γ.
- s > 0: ancho común de las campanas (en el código, parámetro `s`; las pruebas usan s = 1).
- Campana par centrada en t:
  φ_t(r) = e^(−(r−t)²/(2s²)) + e^(−(r+t)²/(2s²)).
- Para dos centros t_j, t_k: h_jk(r) = φ_{t_j}(r) · φ_{t_k}(r), y su transformada
  g_jk(u) = (1/2π) ∫_ℝ h_jk(r) e^(iru) dr.
- Fórmula explícita (forma de Weil para ζ), válida para h par, holomorfa en |Im r| ≤ 1/2 + ε y de decaimiento
  suficiente:

  Σ_γ h(γ) = h(i/2) + h(−i/2) − g(0)·log π + (1/2π) ∫_ℝ h(r)·Re ψ(1/4 + ir/2) dr − 2 Σ_{n≥2} Λ(n)·n^(−1/2)·g(log n).

  (Enunciada en el comentario de cabecera `tejido/weil.go:17-26`.) La suma de la izquierda recorre todos los γ con
  multiplicidad, positivos y negativos.
- Forma de Weil sobre la familia {φ_{t_1}, …, φ_{t_N}}: W_jk = Σ_γ h_jk(γ). Si todo γ es real, para todo v ∈ ℝᴺ
  vᵀWv = Σ_γ (Σ_j v_j φ_{t_j}(γ))² ≥ 0, es decir W es semidefinida positiva. El criterio de Weil afirma que la
  positividad para **toda** función de prueba admisible equivale a HR; aquí sólo se mide una ventana finita.
- «Lado de los primos»: W calculada por el lado derecho de la fórmula explícita (`Weil.Gram`). «Lado de los ceros» o
  «juez»: W calculada sumando sobre una lista de γ (`GramCeros`).
- Ruido del instrumento: máx_{j,k} |W^primos_jk − W^ceros_jk| (función de prueba `ruido`, `tejido/weil_test.go:45-54`).

## 1. Datos del lado de los primos: `Weil`, `NuevaWeil`

### Contrato

- `type Weil struct { logn, peso []float64 }` (`tejido/weil.go:29-32`). Para cada potencia de primo n ≤ tope guarda
  `logn = log n` y `peso = Λ(n)/√n`. Los dos cortes tienen la misma longitud y se recorren en paralelo.
- `NuevaWeil(tope int) *Weil` (`tejido/weil.go:35-55`). Precondición: `tope ≥ 2` para obtener algún término
  (con `tope` ∈ {−1, 0, 1} devuelve una estructura vacía y el lado de los primos vale 0; con `tope ≤ −2` entra en
  pánico, porque `make([]bool, tope+1)` recibe una longitud negativa, `tejido/weil.go:37`). Salida: todas las potencias pᵏ ≤ tope,
  ordenadas por primo p creciente y, dentro de cada p, por k creciente (no por n).

### Algoritmo

1. Criba de Eratóstenes sobre `criba[0..tope]` (`tejido/weil.go:37-44`): para cada p no tachado se tachan p², p²+p, …
2. Para cada primo p, con lp = log p, se recorre n = p, p², p³, … ≤ tope y se agrega (log n, lp/√n)
   (`tejido/weil.go:45-48`).
3. Guardia contra desbordamiento: si n > ⌊tope/p⌋ el siguiente producto excedería `tope` y se corta antes de
   multiplicar (`tejido/weil.go:49-51`). La guardia protege sólo las potencias, no la criba: `p*p`
   (`tejido/weil.go:42`) se calcula para todo primo p ≤ tope y desborda `int` cuando p > ~3 × 10⁹ con `int` de 64 bits
   (p > 46340 si `int` fuera de 32 bits).

### Invariantes

- `len(logn) == len(peso)` y `peso[i] == Λ(n_i)/√n_i` con `logn[i] == log n_i`.
- Cada potencia de primo ≤ tope aparece exactamente una vez; ningún otro n aparece.

### Complejidad

Tiempo O(tope · log log tope) por la criba; memoria O(tope) bytes transitorios (`[]bool`) más O(π(tope)) para la salida.

### Pruebas

No hay prueba unitaria directa de `NuevaWeil`. Se valida de forma indirecta por la concordancia primos–ceros
(`TestPrimeSideMatchesZeroSide`, `tejido/weil_test.go:31-41`, con `tope = 200000`).

## 2. Señuelo de Cramér: `NuevaWeilCramer`

### Contrato

`NuevaWeilCramer(tope int, semilla int64) *Weil` (`tejido/weil.go:60-71`). Produce un `Weil` con la misma estructura,
pero con «primos» aleatorios: el mismo lado arquimediano y el mismo polo, y un lado aritmético con la densidad de los
primos y sin su orden.

### Algoritmo

1. Generador `rand.New(rand.NewSource(semilla))` (`tejido/weil.go:61`).
2. n = 2 se incluye siempre, con peso log 2/√2 (`tejido/weil.go:62`), aun cuando `tope < 2`. Es una asimetría con
   `NuevaWeil`, que con `tope < 2` devuelve una estructura vacía.
3. Para cada n en 3..tope se extrae un `Float64()` y n se declara «primo» si la extracción es < 1/log n; entonces se
   agrega (log n, log n/√n) (`tejido/weil.go:63-69`).

Diferencias con `NuevaWeil`: no hay potencias de primo (el peso es el de un primo, log n, sin términos pᵏ con k ≥ 2), y la
probabilidad 1/log n reproduce la densidad del teorema de los números primos.

### Invariantes y determinismo

- Se consume exactamente una extracción por cada n ∈ [3, tope], así que la salida es función determinista de
  (`tope`, `semilla`) para un mismo algoritmo de `math/rand` (fuente v1 de la biblioteca estándar).
- `len(logn) == len(peso)`; las entradas salen ordenadas por n creciente.

### Complejidad

Tiempo O(tope); memoria O(tope/log tope) esperada.

### Pruebas

**Ninguna prueba automática.** El control se ejecuta sólo en `cmd/tejido/main.go:113-122`: semillas 1..20,
`tope = 200000`, la misma familia de 41 campanas, y un sorteo cuenta como ruptura si su menor autovalor es menor que
−1000·ruido (`cmd/tejido/main.go:118`). Resultado registrado en H1: 20 de 20 sorteos rompen la positividad, el peor hasta
−2,03 (`docs/HALLAZGOS.md:56-58`).

## 3. Familia de campanas: `Centros`, `gauss`, `producto`, `bump`

### Contrato

- `Centros(a, b float64, n int) []float64` (`tejido/weil.go:74-80`): t_i = a + (b−a)·i/(n−1), i = 0..n−1.
  Precondición: n ≥ 2 (con n = 1 la división 0/0 produce NaN; con n = 0 devuelve un corte vacío).
- `gauss{C, c}` (`tejido/weil.go:83`): un término C·e^(−(r−c)²/s²).
- `producto(tj, tk, s) []gauss` (`tejido/weil.go:85-93`): descompone h_jk en exactamente cuatro términos.
- `bump(t, s, z complex128) complex128` (`tejido/weil.go:157-162`): evalúa φ_t(z) en z complejo, con denominador 2s²
  (`tejido/weil.go:160`).

### Matemática de `producto`

Para a ∈ {t_j, −t_j}, b ∈ {t_k, −t_k}:

(r−a)² + (r−b)² = 2(r − (a+b)/2)² + (a−b)²/2,

de modo que

e^(−(r−a)²/(2s²)) · e^(−(r−b)²/(2s²)) = e^(−(a−b)²/(4s²)) · e^(−(r−c)²/s²), con c = (a+b)/2.

Es exactamente `gauss{exp(−(a−b)²/(4s²)), (a+b)/2}` (`tejido/weil.go:89`), y h_jk = Σ de los cuatro términos.

### Invariantes

- El conjunto de los cuatro pares (C, c) es simétrico bajo c → −c con el mismo C (el par (a, b) → (−a, −b)). De ahí que
  h_jk sea par y de coeficientes reales, lo que justifica las simplificaciones del §4.
- 0 ≤ C ≤ 1 en cada término (C > 0 en aritmética exacta; en float64 se anula por underflow cuando
  (a−b)²/(4s²) > ~745, por ejemplo con centros lejanos y s pequeño).

### Pruebas

No hay pruebas unitarias directas. `Centros` se usa en la familia de prueba `centrosDensos = Centros(10, 50, 41)`
(`tejido/weil_test.go:60`): 41 centros cada 1,0 sobre [10, 50].

## 4. La forma desde los primos: `(*Weil).Gram`

### Contrato

`func (w *Weil) Gram(centros []float64, s float64) [][]float64` (`tejido/weil.go:96-155`). Entrada: N centros y un
ancho s > 0. Salida: matriz N × N simétrica W con W_jk igual al lado derecho de la fórmula explícita evaluado en h_jk.
Nunca lee ceros de ζ.

### Algoritmo

1. **Ventana arquimediana.** R = máx(0, máx_j t_j) + 12s (`tejido/weil.go:97-101`); paso dr = 0,005
   (`tejido/weil.go:102`); nr = ⌊R/dr⌋ + 1 nodos r_i = i·dr (`tejido/weil.go:103`).
2. **Tabla de digamma.** Re ψ(1/4 + i·r_i/2) para i = 0..nr−1, calculada una sola vez y compartida por todas las
   entradas (`tejido/weil.go:104-107`).
3. Para cada par j ≤ k (`tejido/weil.go:113-114`), con los cuatro términos de `producto` (`tejido/weil.go:115`):
   1. **Polo.** h(i/2) + h(−i/2) = 2·Re h(i/2), porque h es par y de coeficientes reales. Se evalúa
      h(i/2) = Σ C·exp(−(i/2 − c)²/s²) con z = −c + i/2 (`tejido/weil.go:116-122`).
   2. **Transformada cerrada.** Para un término C·e^(−(r−c)²/s²):
      (1/2π) ∫ C e^(−(r−c)²/s²) e^(iru) dr = C·s/(2√π)·e^(icu)·e^(−s²u²/4).
      Sumando sobre el conjunto simétrico de c, la parte imaginaria se cancela:
      g(u) = (s/(2√π))·e^(−s²u²/4)·Σ C·cos(c·u) (`tejido/weil.go:123-130`).
   3. **Integral arquimediana.** Como h(r)·Re ψ(1/4 + ir/2) es par en r,
      (1/2π) ∫_ℝ = (1/π) ∫_0^∞ ≈ (dr/π)·[½·f(r_0) + Σ_{i≥1} f(r_i)], regla del trapecio truncada en R, con peso ½ sólo
      en r = 0 (`tejido/weil.go:131-145`). El último nodo es r_{nr−1} = (nr−1)·dr = ⌊R/dr⌋·dr ≤ R y lleva peso 1, no ½:
      la regla no cierra exactamente en R. El error es despreciable por el decaimiento gaussiano en R, pero existe.
   4. **Suma de primos.** P = Σ_i peso_i · g(logn_i) (`tejido/weil.go:146-149`).
   5. **Ensamblado.** W_jk = polo − g(0)·log π + arq − 2P, y se escribe en (j, k) y (k, j)
      (`tejido/weil.go:150-151`).

### Invariantes

- W es simétrica por construcción (`tejido/weil.go:151`).
- W depende de los datos aritméticos sólo a través de `w.logn` y `w.peso`; con un `Weil` de Cramér el polo y la integral
  arquimediana son idénticos y sólo cambia P.
- Resultado determinista: el orden de las sumas es fijo y no hay aleatoriedad.

### Tolerancias numéricas (análisis, no medición)

- Corte de la integral en R: todo centro c cumple |c| ≤ máx t_j, de modo que para r > R cada término es ≤ e^(−144)
  veces un factor logarítmico de ψ; despreciable en doble precisión.
- Paso dr = 0,005 es **absoluto**, no relativo a s. Para s = 1 el integrando es analítico en una franja (los polos de
  ψ(1/4 + ir/2) están en r = i(2m + 1/2), m ≥ 0) y el trapecio sobre una función par es espectralmente preciso; para s
  mucho menor que 1 esa garantía se pierde (ver «Límites conocidos»).
- Corte de la suma de primos en `tope`: g(log n) decae como e^(−s²(log n)²/4); con s = 1 y tope = 200000
  (log n ≈ 12,2) la cola es del orden de 10⁻¹³ o menor. Es una cota analítica gruesa, criterio y no medición.
- La concordancia efectivamente medida está en el §6.

### Complejidad

Sean N = `len(centros)`, P = número de potencias de primo ≤ tope y nr = ⌊R/dr⌋ + 1. Tiempo
O(nr·T_ψ + N²·(nr + P)), con T_ψ el costo de una digamma (§7) y constantes ×4 por los cuatro términos; se calculan
N(N+1)/2 entradas. Memoria O(N² + nr). Por entrada, la suma de primos hace P iteraciones con cuatro cosenos y una
exponencial cada una (`gu`, `tejido/weil.go:124-130`, `146-149`) y la integral arquimediana nr iteraciones con cuatro
exponenciales (`tejido/weil.go:133-144`). Para la familia de las pruebas (N = 41, R = 62, nr = 12401, P = 18120
potencias de primo ≤ 200000; P obtenido ejecutando una copia del código, no registrado en H1) domina el término N²·P
(suma de primos), seguido de cerca por N²·nr.

### Pruebas

- `TestPrimeSideMatchesZeroSide` (`tejido/weil_test.go:31-41`): para campanas aisladas en 14,13, 25 y 40, s = 1,
  `tope = 200000`, |W^primos − W^ceros| ≤ 10⁻⁶ en la entrada (0, 0).
- `TestWeilFormFromPrimesIsPositive` (`tejido/weil_test.go:64-74`), §9.

## 5. El juez y el control fugado: `GramCeros`, `GramCerosConFuga`, `gramSobre`

### Contrato

- `GramCeros(centros, s, ceros)` (`tejido/weil.go:166-168`): W sumando sobre ordenadas reales γ > 0 dadas, contando
  ±γ.
- `GramCerosConFuga(centros, s, ceros, delta, altura)` (`tejido/weil.go:171-177`): agrega un cuarteto fuera de la recta,
  γ ∈ {altura − iδ, altura + iδ, −altura − iδ, −altura + iδ} (`tejido/weil.go:172-175`), es decir
  ρ = 1/2 + iγ = 1/2 ± δ ± i·altura.
- `gramSobre` (`tejido/weil.go:179-196`) hace el trabajo: para γ real suma 2·φ_j(γ)·φ_k(γ) (el factor 2 por ±γ, usando
  que φ es par; `tejido/weil.go:186-188`); para cada γ complejo del cuarteto suma φ_j(γ)·φ_k(γ) sin duplicar
  (`tejido/weil.go:189-191`); devuelve la parte real (`tejido/weil.go:192`).

### Por qué el cuarteto puede romper la forma

Para γ real, φ_j(γ)φ_k(γ) es un término de rango uno vvᵀ y la suma es semidefinida positiva. Para γ complejo se suma
φ_j(γ)φ_k(γ), no |φ(γ)|²: con u = (φ_{t_j}(altura − iδ))_j, la conjugación da φ(γ̄) = ū y la paridad φ(−γ) = φ(γ),
así que el cuarteto aporta 2(u uᵀ + ū ūᵀ) = 4(Re u·Re uᵀ − Im u·Im uᵀ), que tiene una dirección negativa cuando
Im u ≠ 0. Ésta es la firma de un cero fuera de la recta en la forma de Weil.

### Invariantes

- La matriz se calcula entera (no se explota la simetría), pero es simétrica porque el sumando lo es.
- El juez sólo es exacto en la medida en que la lista `ceros` contenga todos los γ que pesan en las campanas: con s = 1,
  un cero a distancias Δ_j, Δ_k de los centros t_j, t_k aporta ≈ 2·e^(−(Δ_j²+Δ_k²)/2) a W_jk (≈ 2·e^(−Δ²) en la
  diagonal), porque cada campana vale ≈ e^(−Δ²/(2s²)) (`tejido/weil.go:157-161`) y el sumando es 2·φ_j(γ)·φ_k(γ)
  (`tejido/weil.go:187`).

### Datos del juez

`cerosJuez` (`tejido/weil_test.go:10-15`) y `ceros` de `cmd/tejido/main.go:25-30`: los veinte primeros γ de ζ con nueve
decimales, de 14,134725142 a 77,144840069. Sólo se usan como juez; el lado de los primos nunca los lee
(`tejido/weil_test.go:8-9`).

### Complejidad

Tiempo O(N²·(Z + 4)) con Z = `len(ceros)`; memoria O(N²).

### Pruebas

- `TestPrimeSideMatchesZeroSide` (`tejido/weil_test.go:31-41`).
- `TestEscapedZeroBreaksTheForm` (`tejido/weil_test.go:79-85`), §9.

## 6. Ruido del instrumento

`ruido(w, b)` (`tejido/weil_test.go:45-54`) es la máxima diferencia entrada a entrada entre `w.Gram(b, 1)` y
`GramCeros(b, 1, cerosJuez)`. Es la escala contra la que se juzgan todos los umbrales del §9, de modo que éstos son
relativos al instrumento y no absolutos. La misma cantidad se calcula en `cmd/tejido/main.go:97-104` y se imprime en `cmd/tejido/main.go:105`.

Valores registrados en H1 (`docs/HALLAZGOS.md:50-51`): peor diferencia 2,6 × 10⁻¹⁰ por campana aislada (seis centros
en `cmd/tejido/main.go:88`) y 8,0 × 10⁻¹⁰ en la matriz entera de 41 × 41.

## 7. Digamma compleja: `Digamma`

### Contrato

`Digamma(z complex128) complex128` (`tejido/weil.go:199-208`). Precondición (documentada, no comprobada): Re z > 0. En
`Gram` siempre se evalúa en Re z = 1/4.

### Algoritmo

1. **Recurrencia hacia arriba.** Mientras |z| < 12: acc ← acc − 1/z, z ← z + 1 (`tejido/weil.go:201-204`), usando
   ψ(z) = ψ(z+1) − 1/z.
2. **Serie asintótica** (`tejido/weil.go:205-207`), con w = 1/z²:
   ψ(z) ≈ log z − 1/(2z) − [w/12 − w²/120 + w³/252 − w⁴/240 + w⁵/132],
   que son los términos B_{2k}/(2k·z^{2k}) para k = 1..5, evaluados en forma de Horner.
3. Resultado: acc + (serie en el z desplazado).

### Tolerancia

El primer término omitido es 691/(32760·z¹²); con |z| ≥ 12 su módulo es ≤ 2,4 × 10⁻¹⁵ (cota analítica). Se usa la rama
principal de `cmplx.Log`, válida porque Re z > 0 tras la recurrencia.

### Complejidad

Como mucho ⌈12 − Re z⌉ pasos de recurrencia (≤ 12 para Re z = 1/4), porque |z + k| ≥ Re z + k, más una serie de
cinco términos: O(1). Una cota en función de |z| sería falsa: con z = 0,25 + 10i, |z| ≈ 10,003, y el bucle hace 7 pasos. En `Gram`, |1/4 + ir/2| ≥ 12 para
r ≳ 24, así que la recurrencia sólo actúa en la parte baja de la tabla.

### Pruebas

`TestDigammaKnownValues` (`tejido/weil_test.go:19-27`): ψ(1) = −γ_E y ψ(1/2) = −γ_E − 2 log 2, con tolerancia 10⁻¹²
sobre la parte real. No se prueba ningún valor fuera del eje real.

## 8. Autovalores simétricos: `AutovaloresN`

### Contrato

`AutovaloresN(m [][]float64) []float64` (`tejido/weil.go:212-256`). Entrada: matriz cuadrada simétrica (no se
comprueba). Salida: los N autovalores en orden creciente (`tejido/weil.go:254`). No modifica la entrada: trabaja sobre
una copia (`tejido/weil.go:214-217`). No devuelve autovectores.

### Algoritmo (Jacobi cíclico)

1. Hasta 200 barridos (`tejido/weil.go:218`).
2. Al inicio de cada barrido, off = Σ_{i<j} a_ij²; si off < 10⁻⁴⁰ se termina (`tejido/weil.go:219-227`).
3. Para cada par (p, q), p < q, en orden de filas (`tejido/weil.go:228-229`), si a_pq ≠ 0 (`tejido/weil.go:230-232`):
   θ = (a_qq − a_pp)/(2a_pq), t = sgn(θ)/(|θ| + √(θ² + 1)) (con sgn(±0) = ±1 según el bit de signo de θ, por `math.Copysign`; cuando a_pp = a_qq, θ = ±0, t = ±1 y cualquiera de
   los dos signos anula a_pq), c = 1/√(t² + 1),
   s = t·c (`tejido/weil.go:233-236`). Es la elección de la raíz menor, |t| ≤ 1, que da la rotación estable.
4. Se aplica la rotación por columnas y luego por filas, A ← Jᵀ A J (`tejido/weil.go:237-246`).
5. Los autovalores son la diagonal final, ordenada (`tejido/weil.go:250-255`).

### Invariantes

- Cada paso es una semejanza ortogonal: preserva espectro, simetría y norma de Frobenius (salvo redondeo).
- off decrece monótonamente en aritmética exacta; la convergencia final es cuadrática.

### Tolerancias

- El criterio 10⁻⁴⁰ es **absoluto** sobre la suma de cuadrados fuera de la diagonal, no relativo a ‖A‖.
- Si no se alcanza en 200 barridos, la función devuelve la diagonal sin aviso.
- Comprobación hecha al redactar este capítulo (copia instrumentada del código en un directorio temporal, fuera del
  repositorio y fuera de las pruebas): con la matriz de primos de 41 × 41 de las pruebas el criterio se alcanza en
  menos de diez barridos y el menor autovalor coincide con el que registra H1. Esta comprobación **no es reproducible
  con el código del repositorio**: no hay instrumentación ni prueba que cuente barridos.

### Complejidad

O(N³) tiempo por barrido (N(N−1)/2 rotaciones de costo O(N)); memoria O(N²).

### Pruebas

Sin prueba unitaria directa; se ejercita en `TestWeilFormFromPrimesIsPositive` (`tejido/weil_test.go:70`) y
`TestEscapedZeroBreaksTheForm` (`tejido/weil_test.go:82`), que no verifican sus autovalores contra una referencia.

## 9. Propiedades pre-registradas y sus pruebas

Familia común: `centrosDensos`, 41 campanas de ancho 1 cada 1,0 sobre [10, 50] (`tejido/weil_test.go:60`). El
espaciado denso es requisito: las campanas se solapan y una combinación lineal puede rodear cualquier punto de la
ventana (`tejido/weil_test.go:56-59`).

| Propiedad | Prueba | Umbral |
| --- | --- | --- |
| ψ correcta en el eje real | `TestDigammaKnownValues`, `tejido/weil_test.go:19-27` | 10⁻¹² |
| Lado de primos = lado de ceros, campana aislada | `TestPrimeSideMatchesZeroSide`, `tejido/weil_test.go:31-41` | 10⁻⁶ |
| El instrumento puede juzgar | `TestWeilFormFromPrimesIsPositive`, `tejido/weil_test.go:66-69` | ruido ≤ 10⁻⁸ |
| La forma desde los primos es semidefinida positiva | ídem, `tejido/weil_test.go:70-73` | λ_min ≥ −10·ruido·41 |
| Un cuarteto fugado la rompe | `TestEscapedZeroBreaksTheForm`, `tejido/weil_test.go:79-85` | λ_min ≤ −1000·ruido |

El control fugado usa δ = 0,4 y altura 30 (`tejido/weil_test.go:81`). El umbral de positividad −10·ruido·N es criterio
(escala de ruido por dimensión, con margen 10), no medición; el código no lo deriva.

Resultados registrados en H1 (`docs/HALLAZGOS.md:50-58`): menor autovalor desde los primos −6,0 × 10⁻¹⁴ (cero dentro del
ruido); con el cuarteto fugado, −0,413; con primos de Cramér, 20 de 20 sorteos rompen la positividad (peor −2,03).

El programa imprime además, como referencia, el menor y el mayor autovalor de la forma calculada desde los **ceros**
(`cmd/tejido/main.go:107`, `109`). H1 no registra esos valores, por lo que este capítulo no los cita.

Reproducción: `go test ./tejido -run 'Digamma|PrimeSide|WeilForm|EscapedZero'` para las propiedades, y
`go run ./cmd/tejido` (sección 3 de su salida, `cmd/tejido/main.go:85-122`) para los números de H1. Las cuatro pruebas
pasan en una copia limpia del código; el tiempo observado fue de unos 19 s, de los cuales unos 8,5 s corresponden a
`TestWeilFormFromPrimesIsPositive` (observación de una ejecución, no medición registrada en H1). Si el árbol de trabajo
contiene archivos `_test.go` transitorios ajenos a este capítulo que no compilan, la orden falla antes de correr estas
pruebas.

### Antecedente: el instrumento ciego

La primera versión usaba nueve campanas cada 5,0, casi sin solapamiento; el control fugado «pasó» con un menor autovalor
de −1,5 × 10⁻²³, un residuo de redondeo (`docs/HALLAZGOS.md:66-73`, `tejido/weil_test.go:56-59`). De ahí el espaciado
1,0 y los umbrales relativos al ruido medido.

## Límites conocidos

1. **No es una prueba de HR.** La positividad se comprueba sólo en una ventana finita (41 campanas sobre [10, 50],
   s = 1). La positividad para toda función de prueba admisible equivale a HR (criterio de Weil); además, en esa ventana
   ya se sabe que los ceros están sobre la recta (`docs/HALLAZGOS.md:60-64`, `75-81`). Lo medido es que los primos
   reproducen la positividad sin leer ceros y que un azar de igual densidad no.
2. **Juez limitado a veinte ceros con nueve decimales.** Para centros cercanos a 77 o mayores el juez omite ceros que
   pesan. El origen del ruido medido (≈10⁻¹⁰) no está identificado; una explicación plausible, **no verificada**, es la
   precisión de nueve decimales de los γ del juez.
3. **El control de Cramér no tiene prueba automática.** Sólo existe en `cmd/tejido/main.go:113-122`; su resultado
   depende además del generador de `math/rand`.
4. **Parámetros numéricos absolutos en `Gram`.** dr = 0,005 es absoluto y no se adapta a s (`tejido/weil.go:102`);
   el corte R = máx(0, máx t_j) + 12s sí escala con s (`tejido/weil.go:97-101`). Para s ≪ 1 la integral arquimediana
   pierde precisión sin aviso. R se calcula con máx(0, máx t_j), pensado para centros no negativos.
5. **Precondiciones no comprobadas.** `Centros` con n = 1 devuelve NaN; `Digamma` con Re z ≤ 0 puede pasar por un polo;
   `AutovaloresN` no verifica simetría y su tolerancia es absoluta, de modo que con entradas de gran módulo puede agotar
   los 200 barridos y devolver la diagonal sin aviso.
6. **Sin pruebas unitarias directas** de `NuevaWeil` (conteo de potencias de primo), `Centros`, `producto` ni
   `AutovaloresN`; se validan sólo de forma indirecta: `NuevaWeil`, `Centros` y `producto` por la concordancia
   primos–ceros; `AutovaloresN` sólo porque se usa en las pruebas de positividad y de fuga, que no verifican sus
   autovalores. Tampoco hay pruebas de los casos borde de `NuevaWeil` (pánico con `tope ≤ −2`, desbordamiento de `p*p`).
7. **Costo.** `Gram` es O(N²·(nr + P)) y recalcula por cada par una suma completa de primos e integral; no hay
   factorización (por ejemplo, tabular g en los log n por término) ni paralelismo.
