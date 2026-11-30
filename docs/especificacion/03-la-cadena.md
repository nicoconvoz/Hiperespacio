# 03. Piso 4: la cuádrica camino como producto de matrices de transferencia

## Alcance

Este capítulo especifica el piso 4 del paquete `tejido`, implementado íntegramente en `tejido/cadena.go` y verificado
en `tejido/cadena_test.go`:

- `SumaCadena(p, k, h)`: la suma exponencial completa de la cuádrica camino Q_k(x) = x₁x₂ + x₂x₃ + … + x_{k−1}x_k
  sobre F_p, calculada como producto de k − 1 matrices de transferencia (`tejido/cadena.go:29-50`).
- `SumaEstrella(p, k, h)`: la misma suma para la forma de control "estrella" x₁(x₂ + … + x_k)
  (`tejido/cadena.go:52-65`).
- `ContarCerosCaja(p, k, L)`: el conteo exacto de ceros de Q_k en la caja [0, L)^k por programación dinámica, sin
  sumas exponenciales (`tejido/cadena.go:67-98`).
- `ExponenteUmbral(k)`: el exponente de p a partir del cual el término principal domina la cota de la cadena
  (`tejido/cadena.go:100-105`).
- La función auxiliar no exportada `raices(p)` (`tejido/cadena.go:21-27`).

El modelo motivador (la nota al pie 3 del anuncio de Alpöge) y su relación con este juguete se describen en
`docs/HALLAZGOS.md:89-94` (H2); este capítulo no reproduce ni evalúa esa prueba. No cubre los pisos 1 y 2
(`01-f1-y-la-superficie.md`), el piso 3 (forma de Weil sobre ℤ, `02-positividad-de-weil.md`) ni los pisos
posteriores, que se tratan en los capítulos hermanos `04-organismo-venn-nudo-membrana.md`, `05-el-murcielago.md`,
`06-el-vortice-del-siete.md` y `07-el-circuito-del-siete.md`. El programa `cmd/tejido` se menciona sólo como
consumidor (`cmd/tejido/main.go:124-153`); su especificación completa está en `08-el-comando-y-la-reproduccion.md`.

Todas las rutas son relativas a la raíz del repositorio (módulo `github.com/nicoconvoz/Hiperespacio`, `go.mod:1`).

## Definiciones y notación

| Símbolo | Significado |
|---|---|
| p | Módulo. Las propiedades matemáticas de este capítulo requieren p primo (ver §1.1); el código no lo verifica. |
| F_p | Cuerpo de p elementos, representado por los enteros 0 … p − 1. |
| e_p(t) | exp(2πi·t/p). Depende sólo de t mod p. |
| k | Número de variables (vértices de la cadena); k − 1 es el número de eslabones. |
| h | Frecuencia; h ≢ 0 (mod p) salvo que se diga lo contrario. |
| Q_k(x) | Cuádrica camino Σ_{i=1}^{k−1} x_i·x_{i+1}. |
| R_k(x) | Cuádrica estrella x₁·(x₂ + … + x_k). |
| S_k(h) | Σ_{x∈F_p^k} e_p(h·Q_k(x)) (suma completa de la cadena). |
| T_k(h) | Σ_{x∈F_p^k} e_p(h·R_k(x)) (suma completa de la estrella). |
| M | Matriz de transferencia p × p, M_{ab} = e_p(h·a·b), a, b ∈ F_p. |
| J | Permutación de reflexión, J_{ac} = 1 si a + c ≡ 0 (mod p), 0 en otro caso. |
| **1** | Vector de unos de longitud p; **1**_L su restricción a [0, L) (unos en 0 … L − 1, ceros después). |
| N(p, k, L) | #{x ∈ [0, L)^k : Q_k(x) ≡ 0 (mod p)}. |
| ε | Signo del término de error: p·N = p^k + ε·(p − 1)·p^(k/2) para k par y L = p. |
| ⌈·⌉ | Techo. |

---

## 1. Fundamento matemático

### 1.1 La serie es un producto de matrices

Como cada término de Q_k une dos variables vecinas, la suma factoriza a lo largo de la cadena:

S_k(h) = Σ_{x₁,…,x_k} Π_{i=1}^{k−1} e_p(h·x_i·x_{i+1}) = **1**ᵀ · M^(k−1) · **1**.

(Lectura del código: `tejido/cadena.go:13-16`.) Para p primo y h ≢ 0 vale la ortogonalidad
Σ_{b∈F_p} e_p(h·b·t) = p·[t ≡ 0], de donde:

- M·M* = p·I, es decir, M/√p es unitaria (`tejido/cadena.go:15-16`). En norma espectral ‖M‖ = √p.
- (M²)_{ac} = Σ_b e_p(h·b·(a + c)) = p·J_{ac}, es decir, M² = p·J, con J² = I.
- M·**1** = p·e₀ (vector canónico del 0), y **1**ᵀJ = **1**ᵀ.

**Valor cerrado (derivación de este capítulo, no afirmación del código).** Sea m = ⌊(k − 1)/2⌋.

- k impar (k − 1 = 2m): S_k(h) = p^m·**1**ᵀJ^m**1** = p^m·p = p^((k+1)/2).
- k par (k − 1 = 2m + 1): S_k(h) = p^m·**1**ᵀJ^m·M·**1** = p^m·**1**ᵀM**1** = p^m·p = p^(k/2).

Por lo tanto, para p primo y h ≢ 0, **S_k(h) = p^⌈k/2⌉, real y positivo, independiente de h**. La fase y el valor
complejo se verifican contra fuerza bruta sólo en p ∈ {5, 7}, k ≤ 4 (V1, §2.4); V2 verifica el módulo |S_k(h)| en
p ∈ {11, 101}, k ≤ 9, y en ese rango la fase positiva no la fija ninguna aserción. ε = +1 (medición del programa,
p = 31, k par, §4.4) es consistente con S_k(h) = p^(k/2) > 0, pero se mide con el conteo (`ContarCerosCaja`), no con
`SumaCadena`, y sólo constata que Σ_h S_k(h) es positivo.

**Lectura por rango.** Equivalentemente, la matriz de Gram de Q_k es ½·A(P_k), con A(P_k) la matriz de adyacencia
del camino de k vértices, cuyo determinante es 0 para k impar y (−1)^(k/2) para k par. Para p impar, Q_k tiene rango
k si k es par y k − 1 si k es impar, y una forma cuadrática de rango r en k variables tiene |S| = p^(k − r/2). Esto es
lo que el comentario de la prueba llama "nondegenerate" y "rank k−1" (`tejido/cadena_test.go:65-66`) y lo que H2 llama
"la escalera": la cancelación sube de a dos eslabones (`docs/HALLAZGOS.md:115-116`).

### 1.2 El paralelo cancela una sola vez

En la estrella todos los eslabones cuelgan del mismo vértice x₁, y la suma no es un producto de transferencias sino una
potencia (`tejido/cadena.go:18-19`, `tejido/cadena.go:52-53`):

T_k(h) = Σ_{x₁∈F_p} ( Σ_{y∈F_p} e_p(h·x₁·y) )^(k−1).

Para p primo y h ≢ 0 la suma interior vale p si x₁ = 0 y 0 en otro caso, así que T_k(h) = p^(k−1) para todo k ≥ 2
(rango 2: p^(k − 2/2)). Contra el máximo trivial p^k, la estrella cancela un factor p una sola vez; la cadena cancela
√p por eslabón.

### 1.3 Conteo de ceros, término principal y cota en cajas

Por ortogonalidad, para L = p:

p·N(p, k, p) = Σ_{h=0}^{p−1} S_k(h) = p^k + (p − 1)·p^⌈k/2⌉,

de modo que para k par ε = +1 exactamente (derivación; ver §4.4 para lo que la prueba fija). Para k impar la misma
identidad da p·N = p^k + (p − 1)·p^((k+1)/2); ni la batería ni el programa lo verifican, porque ambos recorren sólo
k par (`tejido/cadena_test.go:102`, `cmd/tejido/main.go:133`).

Para una caja [0, L)^k con 1 ≤ L ≤ p, sea P la proyección diagonal sobre [0, L). Entonces
S_B(h) := Σ_{x∈[0,L)^k} e_p(h·Q_k(x)) = **1**_Lᵀ·(M·P)^(k−2)·M·**1**_L para k ≥ 2, y con ‖P‖ ≤ 1, ‖M‖ = √p,
‖**1**_L‖² = L:

|S_B(h)| ≤ L·p^((k−1)/2), y sumando sobre los p − 1 valores h ≢ 0:

**|p·N − L^k| ≤ (p − 1)·p^((k−1)/2)·L** (cota de la cadena; `tejido/cadena_test.go:113-114`).

El término principal L^k supera esa cota cuando L^(k−1) > (p − 1)·p^((k−1)/2); usando la condición suficiente con
p en lugar de p − 1, L^(k−1) > p^((k+1)/2), es decir L > p^((k+1)/(2(k−1))) (`tejido/cadena.go:100-102`). Como
(k + 1)/(2(k − 1)) = ½ + 1/(k − 1), el exceso sobre ½ es el inverso del número de eslabones
(`tejido/cadena_test.go:139`; `docs/HALLAZGOS.md:120-123`).

---

## 2. `raices` y `SumaCadena`

### 2.1 `raices(p)`

**Contrato.** `raices(p int) []complex128` (`tejido/cadena.go:21-27`). Precondición: p ≥ 0 (con p < 0 `make` entra en
pánico). Devuelve r con r[j] = exp(2πi·j/p), j = 0 … p − 1 (`tejido/cadena.go:24`), calculado con `cmplx.Exp` sobre
un argumento float64.

**Invariantes.** r[0] = 1 exactamente; |r[j]| = 1 con error de redondeo del orden de 10⁻¹⁶. No se explota simetría
(r[p−j] = conj(r[j])): cada raíz se evalúa por separado.

**Complejidad.** Θ(p) tiempo y memoria.

### 2.2 Contrato de `SumaCadena(p, k, h)`

`func SumaCadena(p, k, h int) complex128` (`tejido/cadena.go:30`).

- Entradas: p, k, h enteros.
- Salida: S_k(h) en complex128.
- Precondiciones de dominio (no verificadas por el código):
  - p ≥ 1; para las propiedades de §1.1, p primo y h ≢ 0 (mod p).
  - h ≥ 0. El índice `(h*a%p*b)%p` (`tejido/cadena.go:40`) se evalúa como ((h·a) mod p)·b mod p con la semántica de
    `%` de Go, que conserva el signo del dividendo; con h < 0 y a > 0 el índice es negativo y la indexación de `e`
    entra en pánico. Los valores h ≥ p son válidos (se reducen en el primer `%`).
  - Desbordamiento: el producto intermedio ((h·a) mod p)·b < p², y h·a < h·p; ambos deben caber en `int`.
  - k ≥ 1. Con k = 1 el bucle no itera y devuelve p, que es correcto (Q_1 ≡ 0). Con k ≤ 0 también devuelve p, que no
    corresponde a ninguna suma definida (ver "Límites conocidos").
- Con h ≡ 0 (mod p), M es la matriz de unos y el resultado es p^k (sin cancelación).
- Sin prueba: los casos k = 1, h ≥ p y h ≡ 0 (mod p) se deducen de la lectura del código; ninguna prueba los ejercita
  (las pruebas usan k ≥ 2 y 1 ≤ h ≤ p − 1).

### 2.3 Algoritmo

1. e ← raices(p) (`tejido/cadena.go:31`).
2. v ← **1** de longitud p (`tejido/cadena.go:32-35`). v[a] representa la suma parcial sobre x₁ … x_{j−1} con
   x_j = a; al inicio j = 1.
3. Para paso = 1 … k − 1 (`tejido/cadena.go:36`): w[b] ← Σ_a v[a]·e[((h·a) mod p)·b mod p]
   (`tejido/cadena.go:37-42`), es decir w = Mᵀv = M·v (M es simétrica); v ← w (`tejido/cadena.go:43`).
4. Devolver Σ_b v[b] (`tejido/cadena.go:45-49`), es decir **1**ᵀ·M^(k−1)·**1**.

**Invariante de bucle.** Tras j pasos, v[b] = Σ_{x₁,…,x_j} e_p(h·Q_{j+1}(x₁,…,x_j,b)), la suma de la cadena de j + 1
vértices con el último fijado en b.

**Complejidad.** Tiempo Θ(k·p²) multiplicaciones complejas (doble bucle p × p por paso, `tejido/cadena.go:38-42`).
Memoria viva Θ(p) (dos vectores y la tabla de raíces); se asigna un vector nuevo por paso
(`tejido/cadena.go:37`), por lo que el total asignado es Θ(k·p) y lo recoge el recolector. No se usa la estructura de
DFT de M (que permitiría Θ(k·p log p)) ni la identidad M² = p·J, que da el valor cerrado p^⌈k/2⌉ sin recorrer la
cadena (O(log k) multiplicaciones).

**Determinismo.** No hay aleatoriedad. El orden de las sumas es fijo, así que el resultado es reproducible en una misma
plataforma; entre arquitecturas puede variar en los últimos bits si el compilador fusiona multiplicación y suma (FMA).

**Error numérico.** Cada paso acumula p productos de módulo ≤ |v|. La estimación O(k·p·u) del error relativo, con
u ≈ 1,1·10⁻¹⁶, es criterio, no medición ni derivación: los vectores intermedios contienen ceros obtenidos por
cancelación (M·**1** = p·e₀), cuyo error absoluto se propaga a los pasos siguientes, y este capítulo no deriva esa
propagación. En el rango probado (p ≤ 101, k ≤ 9) la prueba exige error relativo ≤ 10⁻⁹ en
el módulo y pasa (§2.4).

### 2.4 Pruebas

| Propiedad | Prueba | Rango y tolerancia |
|---|---|---|
| Transferencia = fuerza bruta (valor complejo, incluida la fase) | `TestChainTransferMatchesBruteForce`, etiqueta V1 (`tejido/cadena_test.go:47-63`), aserción en `tejido/cadena_test.go:52-55` | p ∈ {5, 7}, k = 2 … 4, h = 1 … p − 1; \|got − want\| ≤ 10⁻⁸ sobre el complejo (`tejido/cadena_test.go:53`) contra `bruteSuma` con `camino`. |
| \|S_k(h)\| = p^(k/2) (k par), p^((k+1)/2) (k impar) | `TestEveryLinkCancelsSqrtP`, etiqueta V2 (`tejido/cadena_test.go:65-83`) | p ∈ {11, 101}, k = 2 … 9, h ∈ {1, 2, p − 1}; error relativo ≤ 10⁻⁹ en el módulo (`tejido/cadena_test.go:77`); la fase no se comprueba. Pre-registrada. |

Las etiquetas V1 … V4 y CONTROL de los comentarios de la batería (`tejido/cadena_test.go:47`, `:65`, `:85`, `:98`,
`:113`) son propias de la batería; H2 enuncia sus veredictos pre-registrados sin esas etiquetas
(`docs/HALLAZGOS.md:112-114`), y la correspondencia la establece este capítulo por contenido. Sólo V2, CONTROL y V4
están marcadas como pre-registradas en el comentario; V1 (`tejido/cadena_test.go:47`) y V3
(`tejido/cadena_test.go:98`) no.

El oráculo de fuerza bruta `bruteSuma` (`tejido/cadena_test.go:10-29`) recorre F_p^k con un contador mixto
(`tejido/cadena_test.go:16-24`), reduce h·Q(x) a [0, p) con `((h*forma(x))%p + p) % p` (`tejido/cadena_test.go:14`) y
evalúa cada exponencial con `cmplx.Exp`, sin compartir código con `raices`. Su costo es Θ(k·p^k). Las formas de
referencia son `camino` (`tejido/cadena_test.go:31-37`) y `estrella` (`tejido/cadena_test.go:39-45`).

**Resultado medido citado.** Con p = 101 y h = 1, |S| camino / p^k vale 9,9·10⁻³ (k = 2, 3), 9,8·10⁻⁵ (k = 4, 5),
9,7·10⁻⁷ (k = 6, 7) y 9,6·10⁻⁹ (k = 8, 9) (H2, `docs/HALLAZGOS.md:103-110`), producido por
`cmd/tejido/main.go:125-131`. Los veredictos pre-registrados se dan por cumplidos a 10⁻⁹ en p = 11 y 101, k = 2 … 9
(H2, `docs/HALLAZGOS.md:112-114`).

---

## 3. `SumaEstrella`

### 3.1 Contrato

`func SumaEstrella(p, k, h int) complex128` (`tejido/cadena.go:54`). Devuelve T_k(h). Mismas precondiciones sobre p y h
que `SumaCadena` (§2.2), por el mismo índice `(h*x1%p*y)%p` (`tejido/cadena.go:60`). k ≥ 1: con k = 1 la potencia
es `cmplx.Pow(inner, 0)`, que vale 1 para todo `inner` (incluido 0), y el resultado es p, correcto para R_1 ≡ 0.
Ni k = 1 ni h ≥ p ni h ≡ 0 (mod p) tienen prueba.

### 3.2 Algoritmo

1. e ← raices(p) (`tejido/cadena.go:55`).
2. Para cada x₁ ∈ 0 … p − 1 (`tejido/cadena.go:57`): inner ← Σ_y e[((h·x₁) mod p)·y mod p]
   (`tejido/cadena.go:58-61`); s ← s + inner^(k−1) con `cmplx.Pow` y exponente complejo k − 1
   (`tejido/cadena.go:62`).
3. Devolver s (`tejido/cadena.go:64`).

**Invariantes.** Para p primo y h ≢ 0: inner = p para x₁ = 0 (suma exacta de unos) y |inner| del orden del redondeo
(≈ p·u) para x₁ ≠ 0, cuya potencia (k − 1) ≥ 1 es despreciable. `cmplx.Pow` se calcula por exp/log, con error
relativo del orden de k·u sobre p^(k−1).

**Complejidad.** Θ(p²) tiempo más p llamadas a `cmplx.Pow`; Θ(p) memoria. Es independiente de k: el paralelo se
resume en una potencia, no en una cadena de productos.

### 3.3 Pruebas

| Propiedad | Prueba | Rango y tolerancia |
|---|---|---|
| Fórmula de potencia = fuerza bruta | `TestChainTransferMatchesBruteForce`, aserción en `tejido/cadena_test.go:56-59` | p ∈ {5, 7}, k = 2 … 4, h = 1 … p − 1; error absoluto ≤ 10⁻⁸ contra `bruteSuma` con `estrella`. |
| \|T_k(1)\| = p^(k−1) (control) | `TestStarCancelsOnlyOnce`, etiqueta CONTROL (`tejido/cadena_test.go:85-96`) | p = 101, k = 2 … 9, sólo h = 1; error relativo ≤ 10⁻⁹ en el módulo (`tejido/cadena_test.go:92`). Pre-registrada. |

La independencia de h de T_k(h) sólo se comprueba en V1 (p ≤ 7, k ≤ 4); en p = 101 la afirmación "T_k(h) = p^(k−1)
para todo h ≢ 0" no tiene cobertura más allá de h = 1.

**Resultado medido citado.** |S| estrella / p^k = 9,9·10⁻³ para todo k = 2 … 9 con p = 101 (H2,
`docs/HALLAZGOS.md:105-110`; "cancela una vez y nunca más", `docs/HALLAZGOS.md:113-114`).

---

## 4. `ContarCerosCaja`

### 4.1 Contrato

`func ContarCerosCaja(p, k, L int) int64` (`tejido/cadena.go:70`). Devuelve N(p, k, L), el número de x ∈ [0, L)^k
con Q_k(x) ≡ 0 (mod p). No usa sumas exponenciales ni números de punto flotante: es el juez independiente de §1.3
(`tejido/cadena.go:67-69`).

Precondiciones (no verificadas): p ≥ 1, L ≥ 0, k ≥ 1. L puede superar p (la caja se toma en los enteros y se reduce
mod p); este caso, L = 0 y k = 1 no tienen prueba (la batería usa 1 ≤ L ≤ p y k ≥ 2). El conteo cabe en int64 mientras L^k < 2⁶³; los índices s + a·b deben caber en `int`.

### 4.2 Algoritmo (programación dinámica sobre la cadena)

Estado: cuenta[a][s] = número de prefijos (x₁, …, x_j) ∈ [0, L)^j con x_j = a y Q_j(x₁, …, x_j) ≡ s (mod p).

1. Inicialización j = 1: cuenta[a][0] = 1 para cada a ∈ [0, L), resto en 0 (`tejido/cadena.go:71-75`).
2. Para paso = 1 … k − 1 (`tejido/cadena.go:76`): tabla nueva en cero (`tejido/cadena.go:77-80`); para cada a, cada s
   con c = cuenta[a][s] ≠ 0 (`tejido/cadena.go:81-85`) y cada b ∈ [0, L):
   nueva[b][(s + a·b) mod p] += c (`tejido/cadena.go:86-88`). Luego cuenta ← nueva (`tejido/cadena.go:91`).
3. Devolver Σ_a cuenta[a][0] (`tejido/cadena.go:93-97`).

**Invariantes.** Tras cada paso, Σ_{a,s} cuenta[a][s] = L^(j) (cada prefijo se cuenta exactamente una vez); todas las
entradas son no negativas. Es la misma estructura de transferencia que §1.1, pero sobre conteos enteros en el anillo
de grupo ℤ[ℤ/p] en lugar de caracteres.

**Complejidad.** Tiempo O(k·L²·p) en el peor caso (para cada paso, L·p celdas origen por L destinos; el salto de
celdas nulas en `tejido/cadena.go:83-85` sólo poda), coincidente con lo que declara H2 (`docs/HALLAZGOS.md:137-138`).
Memoria Θ(L·p) enteros de 64 bits por tabla, dos tablas vivas a la vez; como cada paso asigna una tabla nueva de
L × p (`tejido/cadena.go:77-80`), el total asignado es Θ(k·L·p) y lo recoge el recolector. Exacto y determinista.

### 4.3 Uso como verificador del término de error

Con L = p, p·N − p^k = (p − 1)·p^⌈k/2⌉ (§1.3). Con L < p, el error p·N − L^k está acotado por la cota de la cadena.

### 4.4 Pruebas

| Propiedad | Prueba | Rango y tolerancia |
|---|---|---|
| "Sólo el signo": p·N = p^k + ε·(p − 1)·p^(k/2), \|ε\| = 1 | `TestZeroCountIsMainTermPlusSign`, etiqueta V3 (`tejido/cadena_test.go:98-111`) | p ∈ {11, 31}, k ∈ {2, 4, 6, 8}, L = p; \| \|ε\| − 1 \| ≤ 10⁻⁹ (`tejido/cadena_test.go:106`). ε se calcula en float64 (`tejido/cadena_test.go:104-105`). No marcada como pre-registrada. |
| Cota de la cadena en cajas | `TestBoxCountObeysChainBound`, etiqueta V4 (`tejido/cadena_test.go:113-127`) | p = 101, k = 2 … 7, L ∈ {5, 10, 20, 40, 101}; error ≤ cota·(1 + 10⁻¹²) (`tejido/cadena_test.go:122`). Pre-registrada. |

Observación: la prueba del signo fija |ε| = 1, no el signo. El valor ε = +1 exacto (p = 31, k = 2 … 8) es un resultado
medido de H2 (`docs/HALLAZGOS.md:117-119`), producido por `cmd/tejido/main.go:132-137`, y coincide con la derivación
de §1.3.

**Resultados medidos citados.** La cota de la cadena se cumple en todos los casos de `TestBoxCountObeysChainBound`
(p = 101). El programa recorre además p = 1009 con L ∈ {16, 32, 64, 128} y k = 3 … 7 (`cmd/tejido/main.go:141-143`),
pero sólo imprime el error relativo |p·N/L^k − 1|, sin comprobar la cota: en esa tabla no hay aserción. El error
relativo baja con L y con k, por ejemplo con L = 128 vale 6,9 para k = 3 y 1,6·10⁻⁴ para k = 6, con la misma escalera
par/impar (H2, `docs/HALLAZGOS.md:120-125`; tabla producida por `cmd/tejido/main.go:138-148`). La
corrida completa del piso 4 tarda alrededor de un minuto (`docs/HALLAZGOS.md:137-138`).

---

## 5. `ExponenteUmbral`

### 5.1 Contrato

`func ExponenteUmbral(k int) float64` (`tejido/cadena.go:103`). Devuelve (k + 1)/(2(k − 1)) en float64
(`tejido/cadena.go:104`), el exponente θ tal que la condición suficiente L > p^θ garantiza L^k > (p − 1)·p^((k−1)/2)·L
(§1.3; `tejido/cadena.go:100-102`).

Dominio útil: k ≥ 2. Con k = 1 el denominador es 0.0 y la división en float64 devuelve +Inf sin pánico. Con k = 2 el
valor es 1,5 y con k = 3 es 1; como una caja dentro de F_p tiene L ≤ p, el umbral sólo es alcanzable (θ < 1) desde
k = 4.

### 5.2 Algoritmo e invariantes

Una división en float64. Identidad exacta: θ(k) = ½ + 1/(k − 1); por lo tanto θ es estrictamente decreciente en
k ≥ 2, θ(k) > ½ y θ(k) → ½ cuando k → ∞.

**Complejidad.** O(1).

### 5.3 Pruebas

`TestThresholdExponentTendsToHalf` (`tejido/cadena_test.go:130-145`):

- Monotonía estricta y θ > ½ para k = 3 … 60 (`tejido/cadena_test.go:131-138`).
- Identidad θ(k) − ½ − 1/(k − 1) con |diferencia| ≤ 10⁻¹⁵ para k ∈ {3, 10, 1001}
  (`tejido/cadena_test.go:139-144`).

Historia registrada: la primera versión de esta prueba exigía 0,5 ± 10⁻³ en k = 1001 y falló, porque el valor exacto es
0,5 + 1/1000; se reemplazó por la identidad exacta (H2, `docs/HALLAZGOS.md:133-135`). El programa imprime θ para
k ∈ {3, 5, 10, 100, 1000} (`cmd/tejido/main.go:149-153`).

---

## 6. Reproducción

- Pruebas: `go test ./tejido -run 'Chain|Link|Star|ZeroCount|BoxCount|Threshold'`.
- Tablas de H2: `go run ./cmd/tejido`, sección "4. LA CADENA" (`cmd/tejido/main.go:124-153`).

Todo es determinista: no hay semillas ni sorteos en este piso.

---

## Límites conocidos

1. **Primalidad no verificada.** Ninguna función comprueba que p sea primo. Con p compuesto y mcd(h, p) > 1 la
   ortogonalidad falla, M/√p deja de ser unitaria y las fórmulas de §1 no valen; las funciones devuelven igualmente la
   suma (o el conteo) que corresponde a ℤ/p.
2. **h negativo provoca pánico** en `SumaCadena` y `SumaEstrella` (índice negativo, `tejido/cadena.go:40`,
   `tejido/cadena.go:60`). Los llamadores deben pasar h ≥ 0.
3. **k ≤ 0 no está tratado.** Para k ≤ 0, `SumaCadena` devuelve p. `SumaEstrella` devuelve basura numérica de
   magnitud enorme, potencialmente ±Inf: cada x₁ ≠ 0 aporta (ruido de redondeo de `inner`)^(k−1) con exponente
   negativo (`tejido/cadena.go:62`), y si `inner` diera exactamente 0 la potencia sería Inf. `ContarCerosCaja` devuelve
   L. `ExponenteUmbral` devuelve (k + 1)/(2(k − 1)) ≤ 0, por ejemplo −0,5 con k = 0, sin pánico ni señal de error, un
   valor que pasaría por un umbral válido. Aparte, `ExponenteUmbral(1)` devuelve +Inf (división por 0.0). Ninguno de
   estos casos tiene prueba.
4. **La fase sólo se prueba en el rango chico.** El valor complejo (fase incluida) de S_k(h) y T_k(h) se verifica contra
   fuerza bruta en p ∈ {5, 7}, k ≤ 4 (V1). V2 y la prueba de la estrella sólo verifican el módulo en p = 11, 101,
   k ≤ 9; en ese rango la fase queda sin prueba, y el valor cerrado p^⌈k/2⌉ no se compara nunca como complejo. La
   prueba del signo exige |ε| = 1, no ε = +1; el valor ε = +1 sólo consta como medición de H2 (p = 31) y como
   derivación de este capítulo.
5. **Rango probado limitado.** Primos 5, 7, 11, 31, 101 en pruebas y 1009 en el programa; k ≤ 9 para las sumas y
   k ≤ 8 para los conteos. Fuera de ese rango el error numérico de `SumaCadena` no se midió; la estimación O(k·p·u) de §2.3 es
   criterio, no medición.
6. **Costo no optimizado.** `SumaCadena` es Θ(k·p²) aunque M sea una DFT; `ContarCerosCaja` es O(k·L²·p) y su memoria
   Θ(L·p) por tabla limita p y L grandes (H2 registra alrededor de un minuto para el piso completo).
7. **Cota sólo como condición suficiente.** `ExponenteUmbral` reemplaza p − 1 por p; el umbral real es ligeramente
   menor. Para k = 2 y 3 el umbral cae fuera de las cajas contenidas en F_p.
8. **Alcance del modelo.** Es un modelo de juguete sobre F_p de la idea descrita en la nota de Alpöge, no una
   reproducción de su prueba; en el caso real el largo de la cadena está atado a X (√X lifts) y ese trabajo no está aquí
   (`docs/HALLAZGOS.md:93-94`, `docs/HALLAZGOS.md:127-131`). Los resultados son clásicos (sumas de Gauss de formas
   cuadráticas); lo propio es la lectura serie/paralelo.
