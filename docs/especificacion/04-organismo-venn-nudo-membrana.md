# 04. Pisos 5 y 7: el organismo, la palabra Venn, el nudo y la membrana

## Alcance

Este capítulo especifica el paquete `tejido` en lo que respecta a los grafos no dirigidos (`Red`), su
construcción (toro, producto cartesiano, puentes al azar), el núcleo de calor del caminante perezoso y la
dimensión espectral que se despeja de él (piso 5); la palabra Venn que decide qué sitios superpuestos de dos
capas se convierten en puentes (`PalabraVenn`, `PlieguesVenn`, `OrganismoVenn`); y las dos construcciones del
piso 7: el nudo (enlaces concentrados en una bola, medidos con la dimensión espectral local) y la membrana
(una cáscara de pliegues hacia la capa B, medida con el reparto de masa). Las fuentes son
`tejido/organismo.go`, `tejido/nudo.go` y sus pruebas `tejido/organismo_test.go` y `tejido/nudo_test.go`.

No cubre: el conteo sobre F₁ y la superficie E × E ([01-f1-y-la-superficie.md](01-f1-y-la-superficie.md)), la
positividad de Weil ([02-positividad-de-weil.md](02-positividad-de-weil.md)), la cadena de sumas
exponenciales (capítulo 03), el murciélago que reconstruye pliegues por eco (capítulo 05, que reutiliza
`Calor` y `OrganismoVenn`, `tejido/murcielago.go:27`, `tejido/estrategia.go:13`), ni el vórtice y el circuito
del Siete, que tienen su propio `avanzar` (`tejido/vortice.go:150`). La impresión de tablas la hace
`cmd/tejido` (`cmd/tejido/main.go:155-182`, `cmd/tejido/nudo.go:11-40`) y no se especifica aquí.

## Definiciones y notación

- **Red** G = (V, E): grafo simple no dirigido, V = {0, …, n−1}, sin lazos ni aristas múltiples. deg(v) es el
  grado; Σ deg = 2|E|.
- **Toro** T(L, d) = (ℤ/L)^d con vecinos a distancia 1 en una coordenada. El sitio v tiene coordenadas
  c_j(v) = ⌊v / L^j⌋ mod L, j = 0..d−1 (codificación de raíz mixta, coordenada 0 la menos significativa).
- **Caminante perezoso**: matriz de transición P(u → u) = 1/2, P(u → v) = 1/(2·deg u) si u ~ v. Su
  distribución estacionaria es π(v) = deg(v) / Σ deg; en una red regular, π = 1/n.
- **Núcleo de calor** (probabilidad de retorno): P_s(t) = (Pᵗ)(s, s), con P_s(0) = 1.
- **Exceso de retorno**: e(t) = P_s(t) − π(s).
- **Dimensión espectral** en la ventana [t₁, t₂]: d_s = −2 · (ln e(t₂) − ln e(t₁)) / (ln t₂ − ln t₁). Se
  fundamenta en que en ℤ^d la probabilidad de retorno decae como t^(−d/2).
- **Distancia de toro** (L1 con vuelta): dist(a, b) = Σ_j min(|a_j − b_j|, L − |a_j − b_j|).
- **Centro** de un toro: el sitio de coordenadas (⌊L/2⌋, …, ⌊L/2⌋).
- **Organismo de dos capas**: sobre una base de n sitios, la capa A ocupa los índices 0..n−1 y la capa B los
  índices n..2n−1; el sitio k de A y el sitio n+k de B están «superpuestos». Un **pliegue** (o puente) es una
  arista k — n+k.
- **Fuga a la capa B**: masa total en los índices ≥ n después de T pasos.

## 1. `Red` y sus primitivas

### Contrato

- `type Red struct { ady [][]int32; lado, dim int }` (`tejido/organismo.go:22-25`). `ady[v]` es la lista de
  vecinos de v. `lado` y `dim` sólo son distintos de cero cuando la red es (o hereda de) un toro; las funciones
  que usan coordenadas (`Centro`, `distCentro`, `distanciaToro`) dependen de ellos.
- `N()` devuelve `len(ady)` (`tejido/organismo.go:28`).
- `unir(a, b)` agrega la arista no dirigida {a, b} (`tejido/organismo.go:30-41`).
- `copiar(g)` hace una copia profunda de listas, `lado` y `dim` (`tejido/organismo.go:95-101`).

### Algoritmo de `unir`

1. Si a = b, no hace nada: no hay lazos (`tejido/organismo.go:31-33`).
2. Recorre `ady[a]`; si ya contiene b, no hace nada: no hay aristas múltiples (`tejido/organismo.go:34-38`).
3. Agrega b a `ady[a]` y a a `ady[b]` (`tejido/organismo.go:39-40`).

### Invariantes

- Simetría: b ∈ ady[a] ⇔ a ∈ ady[b] (ambas inserciones ocurren juntas, `tejido/organismo.go:39-40`).
- Simplicidad: sin lazos ni repetidos. Los llamadores (`ConPuentes`, `Nudo`) detectan si la arista era nueva
  comparando `len(ady[x])` antes y después (`tejido/organismo.go:86-90`, `tejido/nudo.go:52-56`).
- El orden de cada lista de adyacencia es el orden de inserción; de él depende el orden de las sumas de punto
  flotante en `avanzar` y, por lo tanto, el resultado bit a bit.

### Complejidad

`unir`: O(deg(a)) por la búsqueda lineal. Memoria de una `Red`: al menos 4 bytes por entrada de adyacencia
(2|E| entradas `int32`) más una cabecera de slice por sitio. Es una cota inferior: como `append` hace crecer la
capacidad, una lista construida con `unir` puede reservar más de 4·deg bytes; `copiar` sí compacta las listas
(`append([]int32(nil), a...)`, `tejido/organismo.go:98`).

## 2. Constructores: `Toro`, `Producto`, `ConPuentes`

### 2.1 `Toro(L, d)` (`tejido/organismo.go:44-60`)

**Contrato.** Entrada: L ≥ 1, d ≥ 0. Salida: T(L, d) con n = L^d sitios, `lado = L`, `dim = d`
(`tejido/organismo.go:45-49`).

**Algoritmo.** Para cada dirección j con paso = L^j, y cada sitio v: c = ⌊v/paso⌋ mod L,
w = v − c·paso + ((c+1) mod L)·paso, y `unir(v, w)` (`tejido/organismo.go:50-58`). Es decir, se une cada sitio
con su sucesor cíclico en cada dirección; el predecesor queda unido por simetría.

**Invariantes.**
- Para L ≥ 3 la red es 2d-regular.
- Para L = 2 el sucesor y el predecesor coinciden; `unir` descarta el duplicado y la red es d-regular (el
  comentario lo declara: «no double links when L = 2», `tejido/organismo.go:43`). En particular T(2, 1) es una
  única arista entre dos sitios.
- Para L = 1, w = v y `unir` no agrega nada: sitios aislados.

**Complejidad.** O(n·d) llamadas a `unir`, cada una O(d): O(n·d²) tiempo; memoria O(n·d).

### 2.2 `Producto(g, h)` (`tejido/organismo.go:63-78`)

**Contrato.** Producto cartesiano G □ H: (u, v) ~ (u', v) si u ~ u' en G, y (u, v) ~ (u, v') si v ~ v' en H. El
par (u, v) se indexa x = u·|H| + v (`tejido/organismo.go:68`). La salida tiene `lado = dim = 0`
(`tejido/organismo.go:65`): no lleva coordenadas de toro aunque sus factores las tengan.

**Algoritmo.** Para cada (u, v) une x con u'·|H| + v para todo u' ∈ ady_G[u], y con u·|H| + v' para todo
v' ∈ ady_H[v] (`tejido/organismo.go:66-76`).

**Invariante.** deg_{G□H}(u, v) = deg_G(u) + deg_H(v). El producto de dos redes regulares es regular; por
ejemplo T(41, 3) □ T(6, 1) es 8-regular (6 + 2), hecho que usa la prueba de Kaluza-Klein
(`tejido/organismo_test.go:106`).

**Complejidad.** O(|V_G|·|V_H|·(deg_G + deg_H)·deg_max) tiempo por la deduplicación de `unir`; memoria
proporcional a las aristas del producto.

### 2.3 `ConPuentes(g, b, semilla)` (`tejido/organismo.go:81-93`)

**Contrato.** Devuelve una copia de g con exactamente b aristas nuevas. Precondición implícita: b no supera la
cantidad de pares no adyacentes de g; si la supera, el bucle no termina.

**Algoritmo.**
1. r = `copiar(g)`; generador `rand.New(rand.NewSource(semilla))` (`tejido/organismo.go:82-83`).
2. Mientras haya menos de b aristas hechas: sortea x, y uniformes en [0, n) e intenta `unir(x, y)`; cuenta la
   arista sólo si el grado de x creció (`tejido/organismo.go:84-91`). Los sorteos con x = y o con arista
   existente se descartan y se repiten.

**Observación.** El comentario de la función dice «between far-apart pieces» (`tejido/organismo.go:80`), pero
el código no impone ninguna condición de distancia: los extremos son uniformes sobre toda la red. En un toro
grande la mayoría de los pares sorteados quedan lejos, pero no es una garantía (ver «Límites conocidos»).

**Determinismo.** Para la misma g, b y semilla el resultado es idéntico: el único azar es la fuente sembrada.

**Complejidad.** Esperada O(b·deg) mientras b ≪ n²/2; memoria O(n + |E| + b).

## 3. Núcleo de calor y dimensión espectral

### 3.1 `avanzar(g, p, q)` (`tejido/organismo.go:118-131`)

**Contrato.** Dada la distribución p, escribe en q la distribución después de un paso del caminante perezoso:

q(v) = p(v)/2 + Σ_{u ~ v} p(u) / (2·deg u).

**Algoritmo.** Inicializa q(v) = p(v)/2 (`tejido/organismo.go:119-121`); para cada u con p(u) ≠ 0 reparte
m = p(u)/(2·deg u) a cada vecino (`tejido/organismo.go:122-130`). Los sitios con p(u) = 0 se saltan
(`tejido/organismo.go:123-125`), lo que hace que la masa se propague sólo por el soporte.

**Invariantes.**
- Conservación: Σ q = Σ p para toda red sin sitios aislados (cada u entrega p(u)/2 a sí mismo y p(u)/2 repartido
  en deg u partes). Verificada a 10⁻¹² por `TestMembraneSendsMassToAnotherPlane`
  (`tejido/nudo_test.go:55-57`).
- Ceros exactos: si un sitio no es alcanzable desde el soporte de p, su valor permanece 0.0 exacto (sólo recibe
  la asignación p(v)/2 = 0 y ninguna suma). En esto se apoya la afirmación de «fuga 0 exacto»
  (`tejido/organismo_test.go:64-66`).
- La pereza (probabilidad 1/2 de quedarse) elimina la oscilación de paridad de los grafos bipartitos (los
  toros de lado par lo son), de modo que P_s(t) decae en forma monótona en lugar de anularse en los t impares.

**Complejidad.** O(n + 2|E|) por paso; memoria: los dos vectores los provee el llamador.

### 3.2 `Calor(g, src, T)` (`tejido/organismo.go:105-116`)

**Contrato.** Devuelve el vector [P_src(0), …, P_src(T)] de longitud T+1, con P_src(0) = 1
(`tejido/organismo.go:108-109`).

**Algoritmo.** p = δ_src; T veces: `avanzar(g, p, q)`, intercambio de p y q, y se anota p[src]
(`tejido/organismo.go:110-114`).

**Complejidad.** Tiempo O(T·(n + |E|)); memoria O(n + T).

**Pruebas.** `TestHeatKernelMatchesEigenvalues` (`tejido/organismo_test.go:31-41`) compara, en T(6, d) para
d = 1, 2, 3 y t = 0..30, el resultado con el oráculo espectral exacto `oraculoToro`
(`tejido/organismo_test.go:10-27`):

P(t) = (1/n) · Σ_{k ∈ (ℤ/L)^d} λ_kᵗ,  λ_k = 1/2 + (1/(2d)) · Σ_j cos(2π·k_j / L).

Tolerancia: 10⁻¹² absoluta (`tejido/organismo_test.go:36`). El oráculo vale para todo L ≥ 2. Con L = 2 el grado
baja a d (`tejido/organismo.go:53-55`; `unir` descarta el duplicado, `tejido/organismo.go:34-38`) y cada
dirección aporta un solo vecino; los dos efectos se compensan: P = I/2 + A/(2d) y los autovalores de A en el
hipercubo son Σ_j cos(π·k_j) = Σ_j cos(2π·k_j/2), de modo que la fórmula sigue siendo exacta. Sólo falla con
L = 1 (sitios aislados: el oráculo da λ = 1, pero `avanzar` pierde la mitad de la masa en cada paso). La prueba
usa L = 6. Este es el juez del instrumento citado en H3.

### 3.3 `DimEspectral(p, n, t1, t2)` (`tejido/organismo.go:135-138`)

**Contrato.** Entrada: el vector de `Calor` de una red **regular** de n sitios, y 1 ≤ t1 < t2 ≤ len(p)−1.
Salida:

d_s = −2 · (ln(p[t2] − 1/n) − ln(p[t1] − 1/n)) / (ln t2 − ln t1).

Se resta el equilibrio 1/n (`tejido/organismo.go:136`), que sólo es la distribución estacionaria del sitio si la
red es regular. Precondición numérica: p[t_i] > 1/n; si el exceso es ≤ 0 el logaritmo da −Inf o NaN y la
función no lo detecta.

**Complejidad.** O(1).

**Pruebas.**
- `TestSpectralDimensionOfLinePlaneSpace` (`tejido/organismo_test.go:45-54`): T(2001, 1), T(201, 2) y
  T(41, 3), fuente 0, T = 200, ventana [100, 200]; exige |d_s − d| ≤ 0,15 (`tejido/organismo_test.go:50`).
  Valores medidos (H3): 1,009, 2,011 y 3,090.
- `TestCompactFiberVisibleOnlyUpClose` (`tejido/organismo_test.go:111-122`): sobre T(41, 3) □ T(6, 1), exige
  d_s ≥ 3,5 en [4, 10] y |d_s − 3| ≤ 0,2 en [150, 300] (`tejido/organismo_test.go:116-121`). Las ventanas se
  derivan del tiempo de mezcla τ = M²/(π²σ²) con σ² = 1/8 por dirección (el caminante se mueve con
  probabilidad 1/2 y elige una de 8 aristas; cada dirección da ±1 con probabilidad 1/16 cada uno): anillo
  M = 6 → τ ≈ 29 pasos; cubo L = 41 → τ ≈ 1.360 pasos (`tejido/organismo_test.go:105-110`). Perfil completo
  por ventana en H3: [2,4] 2,66 · [4,10] 3,83 · [10,20] 4,28 · [20,40] 3,98 · [40,80] 3,41 · [80,150] 3,09 ·
  [150,300] 3,11. La predicción fallida inicial (M = 12 sobre L = 31, 3,76 en [120, 240], τ ≈ 117) está
  registrada en el comentario de la prueba (`tejido/organismo_test.go:109-110`) y en H3.

### 3.4 `DimEspectralMedia(g, t1, t2, fuentes, semilla)` (`tejido/organismo.go:143-158`)

**Contrato.** Versión para redes no regulares. Sortea `fuentes` sitios uniformes (con reposición) con la
semilla dada (`tejido/organismo.go:144`, `tejido/organismo.go:151`); para cada fuente s calcula `Calor(g, s, t2)`
y el equilibrio propio π(s) = deg(s) / Σ deg (`tejido/organismo.go:145-148`, `tejido/organismo.go:153`), y
acumula los excesos (`tejido/organismo.go:154-155`). Devuelve

d_s = −2 · (ln ē(t2) − ln ē(t1)) / (ln t2 − ln t1),  ē(t) = Σ_s (P_s(t) − π(s)).

Es el cociente de los excesos sumados, no el promedio de las dimensiones por fuente
(`tejido/organismo.go:157`).

**Complejidad.** Tiempo O(fuentes · t2 · (n + |E|)); memoria O(n + t2).

**Determinismo.** Las fuentes dependen sólo de la semilla; con la misma red, el resultado es reproducible.

**Prueba.** `TestBridgesRaiseTheDimension` (`tejido/organismo_test.go:128-139`): T(31, 3) (n = 29.791),
ventana [20, 40], 8 fuentes, semilla 3; con `ConPuentes(base, b, 7)` para b ∈ {n/40, n/20, n/10} =
{744, 1.489, 2.979}, exige que la dimensión crezca estrictamente en cada paso
(`tejido/organismo_test.go:132-137`). Se pre-registra sólo la dirección; la magnitud la reporta H3: 0 puentes
3,06 · 744 3,23 · 1.489 3,36 · 2.979 3,67 · 5.958 4,24 · 29.791 8,24. El umbral original «+1 con n/20 puentes»
midió +0,30 y se retiró (`tejido/organismo_test.go:124-127`, H3). Los valores para n/5 = 5.958 y n = 29.791
salen de la corrida de `cmd/tejido` (`cmd/tejido/main.go:170`), no de la batería de pruebas, que no los exige.

## 4. La palabra Venn

### 4.1 Constantes y tipo (`tejido/organismo.go:163-188`)

Regiones (bits, `tejido/organismo.go:163-167`): `VennComunes = 1` (sitios compartidos, entregados con su par),
`VennSoloA = 2`, `VennSoloB = 4`.

Criterios de orden (`tejido/organismo.go:170-175`) y el valor v(k) que asigna cada uno a la clave k
(`tejido/organismo.go:230-240`):

| criterio | constante | v(k) |
|---|---|---|
| orden natural | `CritOrden = 0` | k |
| cercanía al centro | `CritCercania = 1` | distCentro(k) |
| disperso | `CritDisperso = 2` | (k · 2654435761) mod 2³² |
| áureo | `CritAureo = 3` | {k·ψ}, ψ = (√5 − 1)/2; el orden se decide con enteros, sin recorte (`tejido/aurea.go`) |

El criterio disperso es el hash multiplicativo de Knuth en 32 bits (2654435761 ≈ 2³²/φ): una permutación fija
que reparte claves consecutivas por todo el rango. Un `Criterio` fuera de {1, 2, 3} cae en el orden natural
(`tejido/organismo.go:239`).

`PalabraVenn` (`tejido/organismo.go:179-188`): `Regiones int`, `Criterio int`, `Desc bool`, `Cantidad int`
(0 = todas), y el rango `Desde, Hasta float64` (ambos 0 = sin filtro).

### 4.2 `PlieguesVenn(base, w)` (`tejido/organismo.go:214-270`)

**Contrato.** Devuelve, en orden de entrega, la lista de sitios k ∈ [0, n) cuyos pares (k, n+k) se convierten
en pliegues. Si `Regiones` no incluye `VennComunes`, devuelve `nil` (`tejido/organismo.go:216-218`). Las
regiones `VennSoloA` y `VennSoloB` no producen pliegues: en este organismo A y B cubren los mismos sitios, de
modo que ambas regiones son vacías (`tejido/organismo.go:190-194`).

**Algoritmo.**
1. claves = [0, 1, …, n−1] (`tejido/organismo.go:219-222`).
2. Orden estable por (s·v(k), k) ascendente, con s = −1 si `Desc` y s = +1 si no; los empates se resuelven por
   clave ascendente también en modo descendente (`tejido/organismo.go:241-256`).
3. Filtro de rango, si `Desde ≠ 0` o `Hasta ≠ 0`: conserva las claves con Desde ≤ v(k) ≤ Hasta, sobre el valor
   sin signo, preservando el orden (`tejido/organismo.go:257-265`). Es una selección «where» en el sentido de
   Codd (`tejido/organismo.go:184-186`).
4. Truncado: si 0 < `Cantidad` < len(claves), conserva las primeras `Cantidad` (`tejido/organismo.go:266-268`).

**Invariantes.**
- La salida no tiene repetidos y es un subconjunto de [0, n).
- Con `CritCercania` y Desde = Hasta = R, la salida es exactamente la cáscara L1 de radio R alrededor del
  centro. En ℤ³ esa cáscara tiene 4R² + 2 sitios para R ≥ 1; en T(21, 3) con R = 6 no hay vuelta (R ≤ 10) y
  son 146. Verificado por `TestVennRangeSelectsAShell` (`tejido/nudo_test.go:27-40`), que comprueba la
  cardinalidad y que cada sitio esté a distancia exactamente 6.
- Determinismo total: no hay azar; el resultado depende sólo de la base y de la palabra.

**Complejidad.** Tiempo O(n log n · d + n log² n): `sort.SliceStable` (`tejido/organismo.go:241`) hace
O(n log n) llamadas a la comparación, cada una de costo O(d) porque `valor` se recalcula y `distCentro` cuesta
O(d), y O(n log² n) intercambios (así lo documenta la biblioteca estándar de Go para el orden estable). El
filtro de rango vuelve a evaluar `valor` sobre las n claves (`tejido/organismo.go:260`) y agrega O(n·d).
Memoria O(n).

### 4.3 `Centro` y `distCentro` (`tejido/organismo.go:273-297`)

- `Centro(base)` = Σ_j ⌊L/2⌋·L^j (`tejido/organismo.go:273-280`).
- `distCentro(base, k)` = Σ_j min(|c_j(k) − ⌊L/2⌋|, L − |c_j(k) − ⌊L/2⌋|) (`tejido/organismo.go:282-297`).
- Ambas requieren `lado` y `dim` de toro. En una red con `dim = 0` (por ejemplo, la salida de `Producto`)
  devuelven 0 para todo sitio, sin error.

### 4.4 `OrganismoVenn(base, w)` (`tejido/organismo.go:195-210`)

**Contrato.** Devuelve una red de 2n sitios que hereda `lado` y `dim` de la base (`tejido/organismo.go:197`):
dos copias de la base (A en 0..n−1, B en n..2n−1) más una arista k — n+k por cada k en `PlieguesVenn(base, w)`.

**Algoritmo.**
1. Para cada arista {u, v} de la base con v > u, une u—v y n+u—n+v (`tejido/organismo.go:198-205`).
2. Para cada k entregado, une k—n+k (`tejido/organismo.go:206-208`).

**Invariantes.**
- Sin la región común no hay ninguna arista entre capas; un caminante nacido en A nunca alcanza B, con masa
  en B igual a 0,0 exacto (por el invariante de ceros exactos de `avanzar`).
- Con todos los pares entregados, el organismo es isomorfo a base □ T(2, 1), y el sitio 0 de A corresponde al
  sitio 0 del producto. Los núcleos de calor coinciden a 10⁻¹² (no bit a bit: el orden de las listas de
  adyacencia difiere y cambia el orden de las sumas).
- Con entregas parciales, la red deja de ser regular: los sitios plegados tienen grado deg_base + 1. Por eso
  sobre organismos se usa `DimEspectralMedia` o `DimLocal`, que restan el equilibrio de cada fuente, y no
  `DimEspectral`.

**Complejidad.** Tiempo O(n·d²) para una base toroidal más el costo de `PlieguesVenn`; memoria O(n·d).

### 4.5 `FugaACapa(g, n, src, T)` (`tejido/organismo.go:301-314`)

**Contrato.** Evoluciona δ_src durante T pasos con `avanzar` y devuelve Σ_{v ≥ n} p(v).

**Complejidad.** O(T·(n_g + |E_g|)) tiempo, O(n_g) memoria.

### 4.6 Pruebas de la palabra Venn

- `TestVennWithoutSharedRegionNeverTouches` (`tejido/organismo_test.go:61-71`): T(11, 3); con
  `Regiones = VennSoloA | VennSoloB`, la fuga desde el sitio 0 en 50 pasos debe ser exactamente 0
  (comparación `!= 0`, `tejido/organismo_test.go:64`); con `VennComunes` y `Cantidad = 20`, debe ser > 0.
  H3 reporta 0 exacto en la corrida de `cmd/tejido` sobre T(15, 3) (`cmd/tejido/main.go:174-176`); la prueba
  lo exige sobre T(11, 3).
- `TestVennAllPairsIsTheProduct` (`tejido/organismo_test.go:74-84`): T(7, 3); el organismo con todos los pares
  y `Producto(base, Toro(2, 1))` tienen el mismo núcleo de calor desde 0 en t = 0..40, a 10⁻¹².
- `TestVennCriterionDecidesWhereSpaceFolds` (`tejido/organismo_test.go:89-100`): T(15, 3), 30 pliegues, 10
  pasos. Desde el centro la fuga con `CritCercania` supera a la de `CritDisperso`; desde el sitio 0 ocurre lo
  contrario. Valores medidos (H3): cercanía 0,342 desde el centro y 0 exacto desde lejos; disperso 0,030 y
  0,147. El cero exacto desde lejos es consecuencia de la localidad: en 10 pasos el caminante recorre a lo
  sumo 10 saltos, y los 30 pliegues más cercanos al centro quedan fuera de ese alcance.

## 5. El nudo (piso 7)

### 5.1 `distanciaToro(base, a, b)` (`tejido/nudo.go:21-37`)

Distancia L1 con vuelta entre dos sitios de un toro, coordenada por coordenada:
Σ_j min(|a_j − b_j|, L − |a_j − b_j|). Tiempo O(d). Generaliza `distCentro` a un par arbitrario.

### 5.2 `Nudo(base, centro, radio, puentes, semilla)` (`tejido/nudo.go:41-59`)

**Contrato.** Copia la base y agrega exactamente `puentes` aristas nuevas con ambos extremos en la bola
B = {v : dist(v, centro) ≤ radio}. Precondiciones implícitas: base toroidal (`lado`, `dim` válidos); B no
vacía (si B queda vacía, por ejemplo con radio < 0, y `puentes` > 0, `rand.Intn(0)` entra en pánico,
`tejido/nudo.go:51`); `puentes` ≤ C(|B|, 2) menos las aristas ya presentes dentro de B, o el bucle no termina.

**Algoritmo.**
1. r = `copiar(base)`; enumera B recorriendo todos los sitios (`tejido/nudo.go:42-48`).
2. Fuente sembrada (`tejido/nudo.go:49`); mientras falten aristas, sortea x, y uniformes en B y cuenta la
   arista sólo si es nueva (`tejido/nudo.go:50-57`).

**Dimensiones de referencia.** En ℤ³ la bola L1 de radio r tiene (2r+1)(2r²+2r+3)/3 sitios; para r = 3 son 63, y
C(63, 2) = 1.953 es una cota superior de las aristas admisibles. Las corridas de H5 (hasta 600 enlaces) quedan
por debajo.

**Complejidad.** Enumeración O(n·d); sorteo esperado O(puentes·deg) mientras la bola no se sature.

**Determinismo.** Mismo resultado para la misma semilla.

### 5.3 `DimLocal(g, src, t1, t2)` (`tejido/nudo.go:63-72`)

**Contrato.** Dimensión espectral vista desde un solo sitio:

d_loc = −2 · (ln(P_src(t2) − π(src)) − ln(P_src(t1) − π(src))) / (ln t2 − ln t1),  π(src) = deg(src)/Σ deg

(`tejido/nudo.go:64-71`). En una ventana corta el caminante no ha visto lejos, de modo que la medición es local.
Precondición numérica: excesos positivos.

**Complejidad.** O(t2·(n + |E|)) tiempo, O(n + t2) memoria.

**Prueba.** `TestKnotRaisesLocalDimension` (`tejido/nudo_test.go:12-24`): T(21, 3), nudo en el centro, radio 3,
300 enlaces, semilla 11, ventana [3, 8]. Exige d_loc(centro) > d_loc(sitio 0) y |d_loc(sitio 0) − 3| ≤ 0,3.
Tabla medida (H5), dimensión local en el sitio centro + d·ê_x (`cmd/tejido/nudo.go:18-24`); los sitios se
desplazan d pasos sobre el eje x, no se promedia sobre la cáscara de distancia d:

| enlaces | d = 0 | d = 2 | d = 4 | d = 6 | d = 10 |
|---|---|---|---|---|---|
| 0 | 2,89 | 2,89 | 2,89 | 2,89 | 2,89 |
| 100 | 3,33 | 3,55 | 2,98 | 2,89 | 2,89 |
| 300 | 3,80 | 3,87 | 3,12 | 2,89 | 2,89 |
| 600 | 4,12 | 4,13 | 3,16 | 2,89 | 2,89 |

El valor 2,89 de la base en esta ventana corta (y no 3) es efecto de la discreción de la red a pocos pasos y es
el mismo en todas las filas. Como observación, queda dentro de la tolerancia de 0,3 de la prueba; ni el código
ni H5 presentan ese valor como origen de la tolerancia (el comentario de la prueba sólo dice «stays at 3 within
0.3», `tejido/nudo_test.go:11`). Además, la prueba mide «lejos» en el sitio 0 (`tejido/nudo_test.go:17`), a
distancia de toro 30 del centro, mientras que la tabla de H5 mide sitios desplazados a lo largo del eje x
(d = 0..10): la tabla no contiene el punto que verifica la prueba.

## 6. La membrana (piso 7)

### 6.1 `Membrana(base, R)` (`tejido/nudo.go:76-80`)

**Contrato.** Equivale a `OrganismoVenn(base, PalabraVenn{Regiones: VennComunes, Criterio: CritCercania,
Desde: R, Hasta: R})`: una cáscara de pliegues hacia B exactamente a distancia R del centro.

**Invariante.** Sobre T(21, 3) con R = 6, 146 pliegues (sección 4.2).

### 6.2 `Reparto(g, n, src, R, T)` (`tejido/nudo.go:85-103`)

**Contrato.** Evoluciona δ_src T pasos (`tejido/nudo.go:86-92`) y devuelve:
- `dentroA` = Σ p(v) sobre v < n con distCentro(v) < R;
- `enB` = Σ p(v) sobre v ≥ n;
- `total` = Σ p(v) sobre todo v (`tejido/nudo.go:93-101`).

La clasificación evalúa primero v ≥ n (`tejido/nudo.go:96`), de modo que `distCentro` sólo se aplica a índices
de la capa A; usa `lado`/`dim` heredados por `OrganismoVenn`.

**Complejidad.** O(T·(n_g + |E_g|) + n_g·d) tiempo, O(n_g) memoria.

### 6.3 Probabilidad de cruce por paso

En un sitio de la cáscara de un toro tridimensional el grado es 6 + 1 = 7. Por `avanzar`, el caminante
transfiere por cada arista p/(2·7) (`tejido/organismo.go:126`): la probabilidad de cruzar a B en un paso es
1/14. H5 lo reporta así: el escudo es parcial, no una pared, y el caminante puede volver.

### 6.4 Prueba y mediciones

`TestMembraneSendsMassToAnotherPlane` (`tejido/nudo_test.go:47-64`): T(21, 3), membrana de radio 6, fuente en
(19, 10, 10) a distancia 9 del centro (`tejido/nudo_test.go:52`, ayudante `sitioEn` en
`tejido/nudo_test.go:66-69`), 60 pasos. Contra el organismo sin pliegues (`PalabraVenn{}`) exige: masa total 1
a 10⁻¹² en ambos (`tejido/nudo_test.go:55-57`); menos masa dentro de A con membrana
(`tejido/nudo_test.go:58-60`); masa positiva en B (`tejido/nudo_test.go:61-63`).

Mediciones (H5), caminante nacido a distancia 9. Es una selección: `cmd/tejido` imprime también las filas de
40 y 100 pasos (`cmd/tejido/nudo.go:34`), que H5 no reproduce:

| pasos | adentro, sin membrana | adentro, con membrana | en B | control 146 dispersos: adentro / en B |
|---|---|---|---|---|
| 20 | 3,41e-3 | 2,72e-3 | 4,48e-3 | 3,37e-3 / 1,14e-3 |
| 60 | 1,76e-2 | 1,25e-2 | 2,76e-2 | 1,67e-2 / 1,67e-2 |
| 200 | 3,17e-2 | 1,95e-2 | 1,02e-1 | 2,71e-2 / 1,02e-1 |

Lectura de H5: a 200 pasos la membrana reduce un 38 % la masa interior; el control con la misma cantidad de
pliegues en orden disperso reduce sólo un 15 %. Que envíe a B lo mismo a 200 pasos es
propio de esa palabra: por sorteo es 0,147 [0,113 a 0,257] (`cmd/aurea`). La masa total es 1 a doce
decimales. El control lo arma `cmd/tejido` (`cmd/tejido/nudo.go:31`), no la batería de pruebas.

## Límites conocidos

- **Interpretación.** La dimensión medida es la que percibe un caminante aleatorio en un grafo; no es una
  dimensión física (H3, «Lectura honesta»). La membrana y el nudo son modelos combinatorios del marco del
  paradigma de la membrana, sin ninguna afirmación física probada (H5).
- **Ventanas y tamaño finito.** `DimEspectral` sólo es válida en redes regulares; en redes irregulares hay que
  usar `DimEspectralMedia` o `DimLocal`. Ninguna de las tres comprueba que el exceso sea positivo: fuera de
  la ventana útil (cerca de la saturación) devuelven −Inf, +Inf o NaN sin aviso. Tampoco validan t1 ≥ 1: con
  t1 = 0 el denominador contiene ln(0) = −Inf. Las ventanas de las pruebas
  se eligieron con la fórmula del tiempo de mezcla; fuera de ellas, la medición está dominada por la discreción
  de la red (ventanas cortas, por ejemplo el 2,89 de H5) o por la saturación (ventanas largas).
- **Sitios aislados.** `avanzar` no conserva la masa si un sitio con masa no tiene vecinos: la mitad que debería
  repartirse se pierde. Con aritmética IEEE calcula m = p/(2·0) = +Inf (`tejido/organismo.go:126`); no se
  propaga porque la lista de vecinos está vacía. Ocurre en `Toro(1, d)` (cada sitio se une consigo mismo y
  `unir` lo descarta, `tejido/organismo.go:31-33`) y en el caso degenerado `Toro(L, 0)`, que produce un único
  sitio aislado (n = 1). No ocurre en los toros con L ≥ 2 y d ≥ 1 ni en los organismos construidos sobre ellos.
- **Bucles sin cota.** `ConPuentes` y `Nudo` repiten sorteos hasta lograr la cantidad pedida; si se pide más que
  el número de pares libres, no terminan. No hay validación de argumentos.
- **Comentario inexacto.** `ConPuentes` declara puentes «between far-apart pieces» (`tejido/organismo.go:80`)
  pero elige pares uniformes sin restricción de distancia.
- **Rango Venn en cero.** `Desde = Hasta = 0` significa «sin filtro» (`tejido/organismo.go:257`), por lo que no
  se puede seleccionar sólo el centro (la cáscara de radio 0). En particular, `Membrana(base, 0)` entrega todos
  los pares y produce base □ T(2, 1), no una membrana puntual.
- **Regiones no implementadas.** `VennSoloA` y `VennSoloB` no tienen efecto: en este organismo ambas capas cubren
  los mismos sitios y esas regiones son vacías.
- **Coordenadas.** `Centro`, `distCentro`, `distanciaToro`, `Nudo`, `Membrana` y `Reparto` suponen una base
  toroidal; sobre la salida de `Producto` (`dim = 0`) las distancias valen 0 en silencio.
- **Determinismo de punto flotante.** Los resultados son reproducibles bit a bit para una misma construcción
  porque el orden de las listas de adyacencia es determinista. Redes isomorfas construidas por caminos
  distintos coinciden sólo a 10⁻¹² (`tejido/organismo_test.go:80`). La estabilidad de la secuencia de
  `math/rand` sembrada entre versiones de Go no está verificada en este repositorio.
- **Escala de las pruebas.** Las propiedades del nudo, la membrana y el criterio Venn están pre-registradas
  como direcciones (desigualdades), no como magnitudes; las magnitudes son las reportadas en H3 y H5 para los
  tamaños indicados y no se afirman para otros tamaños.
