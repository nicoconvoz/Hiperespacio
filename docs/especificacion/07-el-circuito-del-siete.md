# 07. Piso 9: el circuito LC del Siete (espectro, simulación temporal, color, sonido y formato `.nube`)

## Alcance

Este capítulo especifica el tipo `Circuito` y su estado temporal `Estado` del paquete `tejido`
(`tejido/circuito.go:21-27`, `tejido/circuito.go:277-281`): una red LC ideal sobre un toro bidimensional
(ℤ/L)² con nueve hilos por cruce, cuyo cable va cruzado (hilo r → hilo 2r mod 9) sobre un corte que sale de un
núcleo; su laplaciano real completo; su descomposición exacta en nueve sectores con flujo de Aharonov-Bohm; el
solucionador simétrico `AutovaloresSim` (reducción de Householder a tridiagonal más QL implícito); la integración
temporal por Verlet de velocidades y sus energías. Especifica también el conductor de línea de comandos
`pisoCircuito` (`cmd/tejido/circuito.go:24-115`), despachado por `-piso 9` (`cmd/tejido/main.go:45-47`) y
llamado en la corrida completa (`cmd/tejido/main.go:186`), con la pintura por media circular, las láminas SVG/PNG,
el formato WAV y la sonificación `sonidoReloj` (`cmd/tejido/sonido.go:19-62`). Las pruebas están en
`tejido/circuito_test.go`. La §11 especifica el formato de nube `.nube` v3 (`tejido/nube.go`, pruebas en
`tejido/nube_test.go`), que el piso 10 usa para exportar el campo del circuito. Los resultados medidos que se citan son los de H7 en `docs/HALLAZGOS.md`.

No cubre: el conteo sobre F₁ y la superficie ([01-f1-y-la-superficie.md](01-f1-y-la-superficie.md)), la
positividad de Weil ([02-positividad-de-weil.md](02-positividad-de-weil.md)), la cadena
([03-la-cadena.md](03-la-cadena.md)), el organismo, el nudo y la membrana
([04-organismo-venn-nudo-membrana.md](04-organismo-venn-nudo-membrana.md)), el murciélago del piso 6 (capítulo 05)
ni el vórtice tridimensional del piso 8 ([06-el-vortice-del-siete.md](06-el-vortice-del-siete.md)). De este último
se reutiliza sólo la función `arco` (`tejido/vortice.go:81-98`), en `Pulso` (`tejido/circuito.go:290-291`).

## Definiciones y notación

- **Toro y sitios.** Sitios u = (x, y) ∈ (ℤ/L)²; reducción md(a) = ((a mod L) + L) mod L
  (`tejido/circuito.go:34`). Vecinos en el orden fijo dirs2D = ((1,0), (−1,0), (0,1), (0,−1))
  (`tejido/circuito.go:85`).
- **Hilos (reloj).** m = 9 hilos por sitio, fijado en el constructor (`tejido/circuito.go:31`); el hilo
  r ∈ ℤ/9 representa la cara r del reloj del Siete, con r = 0 en lugar de 9 (`tejido/circuito.go:9-10`).
- **Índice de nodo.** i(x, y, r) = (y·L + x)·9 + r (`tejido/circuito.go:97`, `tejido/circuito.go:349`). Un
  «nodo» es una punta de hilo con su capacitor a tierra; N = 9L² nodos.
- **Órbitas de r ↦ 2r mod 9.** Anillo A = (1, 2, 4, 8, 7, 5) (ciclo de longitud 6), cárcel C = (3, 6) (ciclo
  de longitud 2) y el punto fijo 0 (el 9) (`tejido/circuito.go:15-18`). El orden del anillo es también el orden de
  la rueda de color y de las notas: `ordenReloj` (`cmd/tejido/circuito.go:21`).
- **Núcleo.** La plaqueta de esquina inferior izquierda (xc, yc). xc < 0 significa «sin núcleo ni corte»
  (`tejido/circuito.go:23`, `tejido/circuito.go:29-32`, `tejido/circuito.go:40-42`).
- **Exponente de giro.** w(u, d) ∈ {−1, 0, +1} para el paso desde u en la dirección d (`giro`,
  `tejido/circuito.go:39-73`). Acción sobre el hilo: mover(r, +1) = 2r mod 9, mover(r, −1) = 5r mod 9
  (5 = 2⁻¹ mod 9), mover(r, 0) = r (`tejido/circuito.go:75-83`). Para todo r, mover(mover(r, w), −w) = r
  (porque 2·5 = 10 ≡ 1).
- **Permutación P.** P: r ↦ 2r mod 9 sobre ℤ/9; el cable cruzado es la acción de P^w.
- **Unidades.** Tiempo en unidades de √(L₀C₀); voltajes V y tasas W = dV/dt; energía en unidades de C₀
  (`tejido/circuito.go:275-276`, `tejido/circuito.go:371-372`). El conductor usa L₀ = 10 µH, C₀ = 1 nF y
  f₀ = 1/(2π√(L₀C₀)) = 1,5915494309189535 MHz (`cmd/tejido/circuito.go:16-18`).
- **Laplaciano.** Δ sobre los N nodos: (ΔV)_i = 4·V_i − Σ_{k=0..3} V_{n_k(i)}, donde n_k(i) es el nodo al que
  llega el hilo de i por el paso dirs2D[k] (`tejido/circuito.go:320-325`). Ecuación de la red:
  V'' = −(1/(L₀C₀))·ΔV (`tejido/circuito.go:11-12`).
- **Flujo.** f ∈ [0, 1) en vueltas; θ = 2πf (`tejido/circuito.go:127`).

## 1. Geometría del corte: `giro` y `mover`

### Contrato

`giro(x, y, dx, dy) int` devuelve el exponente w del paso (dx, dy) ∈ dirs2D desde (x, y)
(`tejido/circuito.go:39-73`). Precondiciones: (dx, dy) ∈ dirs2D; en modo desvío, yc + 1 ≤ filaCorte ≤ L − 1,
porque `enSubida` compara filas sin reducción modular (`tejido/circuito.go:54`). `mover(r, w)` aplica P^w
(`tejido/circuito.go:75-83`); sólo es válido para m = 9 (el inverso 5 está fijo en `tejido/circuito.go:80`).

### Algoritmo

1. Si xc < 0, w = 0 en todo enlace (`tejido/circuito.go:40-42`).
2. **Corte recto** (desvio = false, `tejido/circuito.go:44-52`): el corte es el camino dual que cruza los enlaces
   verticales de la fila yc a la fila yc + 1 con x > xc, es decir x ∈ {xc+1, …, L−1}. Subir por uno de esos
   enlaces da w = +1 (`tejido/circuito.go:46-47`); bajar por él, w = −1 (`tejido/circuito.go:48-49`).
3. **Corte con desvío** (desvio = true, F = filaCorte, `tejido/circuito.go:53-71`): el camino dual sube por la
   columna del núcleo (enlaces horizontales entre xc y xc+1 en las filas yc+1..F, `tejido/circuito.go:57-60`),
   corre por la fila F (enlaces verticales F → F+1 con x > xc, `tejido/circuito.go:62-65`) y baja por la costura
   (enlaces horizontales entre L−1 y 0 en las filas yc+1..F, `tejido/circuito.go:67-70`). En los tres tramos,
   salir de la región R = {xc+1 ≤ x ≤ L−1, yc+1 ≤ y ≤ F} da w = +1 y entrar en ella da w = −1.

### Invariantes

- **Hermiticidad del enlace.** w(u, d) = −w(u + d, −d) para todo enlace: cada caso de `tejido/circuito.go:46-49`,
  `tejido/circuito.go:57-70` aparece con su recíproco. Consecuencia: el laplaciano real es simétrico y el sectorial
  es hermítico.
- **Puntas del corte.** Ambos caminos van de la plaqueta del núcleo (xc, yc) a la plaqueta (L−1, yc) de la
  costura. La holonomía antihoraria alrededor de (xc, yc) es P (vórtice) y alrededor de (L−1, yc) es P⁻¹
  (antivórtice); derivado de los casos de `giro`, igual que en el capítulo 06 para el corte recto.
- **Equivalencia de gauge entre caminos.** Los dos caminos difieren en la frontera de R. Si V_a es la solución
  con corte recto y V_b la solución con desvío, y los datos iniciales coinciden fuera de R y valen cero en R,
  entonces V_b(u, r) = V_a(u, 2r mod 9) para u ∈ R y V_b(u, r) = V_a(u, r) fuera de R, para todo t. (Derivación:
  en a, el hilo r de afuera entra a R como 2r por el borde inferior; en b entra como r; en los otros bordes la
  relación se invierte. Se verifica caso por caso sobre `tejido/circuito.go:44-71`.) El laplaciano de b es
  entonces Π·Δ_a·Πᵀ con Π una permutación de nodos: mismo espectro exacto.

### Complejidad

O(1) por llamada.

### Pruebas

`TestOnlyTopologyMatters` (`tejido/circuito_test.go:63-74`) y `TestWhitenessDoesNotDependOnTheConnector`
(`tejido/circuito_test.go:146-174`) ejercitan ambos modos (§4, §8). La región R depende de la fila del desvío:
la prueba de blancura usa F = 11 > yc = 7 (`tejido/circuito_test.go:149`) y `TestOnlyTopologyMatters` usa F = 5 > yc = 3
(`tejido/circuito_test.go:66`). Con F = yc el tramo por la columna y el de la costura quedan vacíos (`enSubida`
exige y ≥ yc + 1, `tejido/circuito.go:54`), R es vacía y el tramo por la fila F tuerce exactamente los enlaces
verticales yc → yc + 1 con x > xc (`tejido/circuito.go:62-65`): el desvío reproduce el corte recto. Ninguna prueba
ejercita ese caso.

## 2. El laplaciano completo: `Laplaciano`

### Contrato

`(*Circuito).Laplaciano() [][]float64` devuelve la matriz densa N × N, N = 9L², del laplaciano de la red
(`tejido/circuito.go:88-108`).

### Algoritmo

Para cada nodo i = (x, y, r) y cada d ∈ dirs2D: r₂ = mover(r, giro(x, y, d)), j = (md(y+d_y)·L + md(x+d_x))·9 + r₂;
a[i][i] += 1, a[i][j] −= 1 (`tejido/circuito.go:94-106`). Las entradas se acumulan, así que para L ≤ 2 (vecinos
repetidos) la matriz es la de un multigrafo.

### Invariantes

- Para L ≥ 3: simétrica (por §1), diagonal 4, Δ = 4·I − A con A la matriz de adyacencia de un grafo 4-regular.
  Para L ≤ 2 es el laplaciano de un multigrafo con lazos posibles: `a[i][i]++` seguido de `a[i][j]--`
  (`tejido/circuito.go:101-102`) con j = i (con L = 1, todo enlace no torcido) deja la diagonal neta por debajo
  de 4, y con L = 2 los vecinos repetidos dan multiplicidades en A.
- Semidefinida positiva con espectro en [0, 8] (Gershgorin y forma cuadrática Σ_enlaces (V_i − V_j)²).
- Como cada enlace sólo permuta hilos, Δ conmuta con la acción diagonal de la permutación de hilos que «sigue» al
  corte; de ahí la descomposición en sectores (§3).

### Complejidad

Tiempo O(N²) por la reserva densa más O(N) de llenado; memoria 8·N² bytes. Con L = 6 (la prueba), N = 324; con
L = 8, N = 576.

### Pruebas

`TestCircuitSpectrumIsSixFluxesSuperposed` (`tejido/circuito_test.go:25-41`), `TestOnlyTopologyMatters`
(`tejido/circuito_test.go:63-74`).

## 3. Descomposición en sectores: `Flujos` y `EspectroSector`

### Matemática

Los hilos de un sitio forman ℂ⁹ y el cable cruzado actúa por la matriz de permutación de P. Diagonalizando P por
órbitas:

- en el anillo A (ciclo de 6), autovalores e^{2πik/6}, k = 0..5;
- en la cárcel C (ciclo de 2), autovalores 1 y −1 = e^{2πi·1/2};
- en el punto fijo 0, autovalor 1.

En la base de autovectores de P, el laplaciano completo es la suma directa de nueve laplacianos escalares del
plano, cada uno con el factor de fase e^{2πi f w} sobre los enlaces del corte:

  H_f[u][u] = 4,  H_f[u][v] = −Σ_{d: u+d = v} e^{2πi f w(u, d)},

con f recorriendo la lista `Flujos` = (0, 1/6, 2/6, 3/6, 4/6, 5/6, 0, 1/2, 0) (`tejido/circuito.go:112-114`).
Por tanto spec(Δ) = ⊎_f spec(H_f) como multiconjunto (`tejido/circuito.go:15-18`).

Consecuencias que se derivan de la lista (no tienen prueba propia salvo donde se indica):

- spec(H_f) = spec(H_{1−f}), porque H_{1−f} = conj(H_f) (w es entero) y una matriz hermítica y su conjugada
  tienen el mismo espectro real. Probado para f = 1/6 y 5/6 (§ Pruebas).
- Hay sólo cuatro espectros sectoriales distintos: f = 0 (tres veces: anillo k = 0, cárcel +, el 9), f = 1/2
  (dos veces: anillo k = 3, cárcel −), f ∈ {1/6, 5/6} y f ∈ {2/6, 4/6}.
- Sin vórtice (xc < 0) todo H_f es el laplaciano plano, con autovalores
  λ(k_x, k_y) = 4 − 2cos(2πk_x/L) − 2cos(2πk_y/L).

### Contrato

`(*Circuito).Flujos() []float64` devuelve la lista literal anterior; no depende del receptor
(`tejido/circuito.go:112-114`). `(*Circuito).EspectroSector(f float64) []float64` devuelve los n = L²
autovalores de H_f en orden creciente (`tejido/circuito.go:119-156`).

### Algoritmo

1. Construye Re = Re(H_f) e Im = Im(H_f) por separado: Re[i][i] += 1 y Re[i][j] −= cos(θw), Im[i][j] −= sin(θw)
   por cada uno de los cuatro pasos (`tejido/circuito.go:128-139`).
2. Inmersión real 2n × 2n: B = [[Re, −Im], [Im, Re]] (`tejido/circuito.go:140-149`). B es simétrica real si H es
   hermítica, y spec(B) = spec(H) con cada autovalor duplicado.
3. ev = AutovaloresSim(B), ordenado; devuelve ev[0], ev[2], …, ev[2n−2] (`tejido/circuito.go:150-155`). Tomar
   un índice par de cada par es exacto en aritmética exacta; numéricamente, si dos autovalores distintos de H
   distan menos que el redondeo, los pares pueden intercalarse, pero el error queda acotado por esa misma
   distancia.

### Complejidad

Tiempo O((2n)³) = O(8L⁶) por el solucionador. Memoria: Re, Im (2n²), B (4n²) y la copia interna de
`AutovaloresSim` (4n²): 10·n² valores float64, 80·L⁴ bytes. Con L = 24 (el conductor,
`cmd/tejido/circuito.go:28`) son 2n = 1152 y unos 26,5 MB por sector, nueve sectores en secuencia.

### Pruebas

- `TestCircuitSpectrumIsSixFluxesSuperposed` (`tejido/circuito_test.go:25-41`): L = 6, núcleo (2, 2). Compara
  `AutovaloresSim(c.Laplaciano())` (324 valores) contra la unión ordenada de los nueve `EspectroSector`;
  tolerancia absoluta 1e-9 valor por valor. Son dos caminos de cálculo independientes.
- `TestFluxShiftsTheSpectrum` (`tejido/circuito_test.go:46-59`): L = 8, núcleo (3, 3). Exige
  |spec(H_{1/6}) − spec(H_{5/6})| ≤ 1e-10 componente a componente y max |spec(H_0) − spec(H_{1/6})| ≥ 1e-6
  (el flujo mueve el espectro aunque ningún enlace esté torcido localmente).

### Resultados medidos (H7)

Con L = 24 y núcleo (8, 11) (`cmd/tejido/circuito.go:28-40`), el conductor imprime las seis frecuencias más bajas
f₀·√max(λ, 0) por sector (`cmd/tejido/circuito.go:37`). H7 reporta: sin flujo, la resonancia más baja es 0; con
flujo sube a 0,083 MHz (1/6), 0,150 MHz (2/6) y 0,182 MHz (1/2); el cuádruple de 0,4155 MHz del plano se abre en
cuatro rayas (docs/HALLAZGOS.md, H7, «Lo que nació, 1»). El valor 0,4155 MHz es consistente con la fórmula del
plano: λ = 2 − 2cos(2π/24), f₀·√λ ≈ 0,4155 (cálculo, no prueba).

## 4. El solucionador simétrico: `AutovaloresSim`

### Contrato

`AutovaloresSim(m [][]float64) []float64` (`tejido/circuito.go:160-273`). Entrada: matriz real simétrica n × n,
n ≥ 1; sólo se lee el triángulo inferior en la reducción. No modifica la entrada (copia fila a fila,
`tejido/circuito.go:162-165`). Salida: los n autovalores en orden creciente (`tejido/circuito.go:271-272`). No
calcula autovectores. No informa falta de convergencia.

### Algoritmo

Variante de `tred2` + `tqli` (esquema de Numerical Recipes) sin acumulación de transformaciones.

1. **Householder a tridiagonal** (`tejido/circuito.go:168-216`). Para i = n−1, …, 1, con l = i − 1:
   - si l > 0: escala = Σ_{k≤l} |a[i][k]| (`tejido/circuito.go:172-175`). Si escala = 0, e[i] = a[i][l] y se omite
     la reflexión (`tejido/circuito.go:176-177`). Si no, normaliza la fila, h = Σ a[i][k]², g = −sign(f)·√h con
     f = a[i][l], e[i] = escala·g, h ← h − f·g, a[i][l] = f − g (`tejido/circuito.go:179-190`); calcula
     p = A·u/h en e[0..l] y K = uᵀp/(2h) (`tejido/circuito.go:191-203`); actualiza el triángulo inferior
     A ← A − u·qᵀ − q·uᵀ con q = p − K·u (`tejido/circuito.go:204-211`).
   - si l = 0: e[i] = a[i][l] (`tejido/circuito.go:213-215`).
   Diagonal d[i] = a[i][i] (`tejido/circuito.go:217-219`); subdiagonal corrida: e[i−1] = e[i], e[n−1] = 0
   (`tejido/circuito.go:220-223`).
2. **QL implícito con desplazamiento de Wilkinson** (`tejido/circuito.go:224-270`). Para cada l:
   - busca el primer mm ≥ l con |e[mm]| ≤ 1e-15·(|d[mm]| + |d[mm+1]|) (`tejido/circuito.go:227-232`); si mm = l,
     d[l] convergió;
   - desplazamiento: g = (d[l+1] − d[l])/(2e[l]), r = hypot(g, 1), g = d[mm] − d[l] + e[l]/(g ± r) con el signo de
     g (`tejido/circuito.go:236-242`);
   - barrido de rotaciones planas de i = mm−1 hasta l, con s, c = f/r, g/r y r = hypot(f, g)
     (`tejido/circuito.go:243-262`); si r = 0 (subdesbordamiento) se corrige d[i+1] y se reinicia la iteración
     (`tejido/circuito.go:250-254`, `tejido/circuito.go:263-265`);
   - cierre: d[l] −= p, e[l] = g, e[mm] = 0 (`tejido/circuito.go:266-268`);
   - a lo sumo 60 iteraciones por l (`tejido/circuito.go:225`).
3. Ordena d con `sort.Float64s` (`tejido/circuito.go:271`).

### Invariantes y tolerancias

- Las reflexiones y rotaciones son ortogonales: el espectro se preserva salvo redondeo (estabilidad regresiva
  estándar de ambos métodos, no verificada aquí más allá de las pruebas).
- Criterio de desacople relativo 1e-15 (`tejido/circuito.go:229`), del orden del épsilon de float64
  (≈ 2,2e-16); con dd = 0 sólo desacopla si e[mm] = 0 exacto.

### Complejidad

Reducción O(n³) tiempo; QL O(n) por barrido y a lo sumo 60 barridos por autovalor, cota O(60·n²); orden
O(n log n). Memoria: copia n² + 2n float64.

### Pruebas

- `TestSymmetricEigenvaluesKnown` (`tejido/circuito_test.go:10-19`): la matriz tridiagonal 4 × 4 con 2 en la
  diagonal y −1 fuera; autovalores 2 − 2cos(kπ/5), k = 1..4, tolerancia 1e-12.
- Indirectamente, `TestCircuitSpectrumIsSixFluxesSuperposed` (n = 324 y n = 72), `TestFluxShiftsTheSpectrum`
  (`tejido/circuito_test.go:46-59`, 2n = 128 con L = 8, tres sectores) y `TestOnlyTopologyMatters` (n = 576).

## 5. El estado temporal: `Pulso`, `Paso`, `Voltaje`

### Contrato

- `(*Circuito).Pulso(x, y, r int, ancho float64) *Estado` (`tejido/circuito.go:285-297`): estado en reposo
  (W = 0) con V(u, r) = exp(−(dx² + dy²)/(2·ancho²)) en el hilo r, donde dx = arco(L, u_x, x) y
  dy = arco(L, u_y, y) son distancias toroidales mínimas (`tejido/circuito.go:290-292`; `arco` con dos puntos
  devuelve min(|a−b|, L−|a−b|), `tejido/vortice.go:81-98`). Los demás hilos valen 0. Calcula la aceleración
  inicial (`tejido/circuito.go:295`). Precondición: ancho > 0, 0 ≤ r < 9. El soporte es todo el toro (cola
  gaussiana infinita).
- `(*Estado).Paso(dt float64)` avanza dt (`tejido/circuito.go:360-369`).
- `(*Estado).Voltaje(x, y, r int) float64` lee V con reducción toroidal de x, y (`tejido/circuito.go:348-350`).

### Algoritmo

- **Tabla de vecinos** (`vecinos`, `tejido/circuito.go:300-317`): se construye una vez y se guarda en c.vec:
  4 índices int32 por nodo, con el mismo cálculo de r₂ y j que `Laplaciano`. `aplicarLap` evalúa
  out_i = 4V_i − Σ_k V_{vec[4i+k]} (`tejido/circuito.go:320-325`). `aceleracion` deja acc = −ΔV
  (`tejido/circuito.go:352-357`).
- **Verlet de velocidades** (patada–deriva–patada), un laplaciano por paso:
  W ← W + (dt/2)·acc; V ← V + dt·W (`tejido/circuito.go:361-364`); acc ← −ΔV (`tejido/circuito.go:365`);
  W ← W + (dt/2)·acc (`tejido/circuito.go:366-368`).

### Invariantes

- **Simplecticidad y estabilidad.** El esquema es simpléctico (`tejido/circuito.go:359`); también es reversible
  en el tiempo y de segundo orden, como todo Verlet de velocidades (teoría estándar, no lo afirma el código ni lo
  mide una prueba). Para el sistema lineal V'' = −ΔV es estable si dt·√λ_max < 2; con λ_max ≤ 8 basta
  dt < 2/√8 ≈ 0,707. Los pasos usados (0,05 en la prueba, 0,125 en el conductor) cumplen la condición con margen
  (teoría estándar; la prueba mide sólo la conservación de energía).
- **Conservación de órbitas.** Δ envía hilos del anillo a hilos del anillo y de la cárcel a la cárcel, porque P
  preserva las órbitas. Un pulso nacido en un hilo del anillo deja los hilos 3, 6 y 0 en **cero exacto** en
  punto flotante: su aceleración es 4·0 − Σ 0 = 0 en cada paso. H7 lo reporta como «0 exacto» en la tabla de
  fracciones.
- **Sombra plana.** S(u) = Σ_r V(u, r) satisface S'' = −Δ_plano S, porque cada paso sólo permuta los hilos de un
  sitio. Con el mismo pulso inicial, S coincide con la solución del circuito sin vórtice.

### Complejidad

`Paso`: O(N) tiempo con N = 9L² (cuatro lecturas indirectas por nodo). Memoria del estado: V, W, acc (3N float64)
más la tabla compartida de 4N int32 (16·N bytes adicionales una sola vez por `Circuito`).

### Determinismo

No hay aleatoriedad ni semillas en este piso: todo es función de L, xc, yc, la posición y el ancho del pulso, dt
y el número de pasos. La reproducibilidad bit a bit entre arquitecturas no está garantizada, porque la
especificación de Go permite fusionar multiplicación y suma (FMA) según el compilador y la plataforma; las
pruebas usan tolerancias, no igualdad de bits.

### Pruebas

`TestTimeEvolutionConservesAndProjects` (`tejido/circuito_test.go:79-105`): L = 16, núcleo (5, 7), pulso en el
hilo 1 en (3, 7) con ancho 1,5, 2000 pasos de dt = 0,05 (t = 100). Exige (a) max_t |E(t)/E(0) − 1| ≤ 1e-3
(`tejido/circuito_test.go:84-93`) y (b) |Σ_r V(u, r) − Σ_r V_plano(u, r)| ≤ 1e-10 en todos los sitios, contra el
mismo pulso en `NuevoCircuito(16, -1, -1)` (`tejido/circuito_test.go:94-104`). Esta prueba usa sólo el corte
recto.

`TestWhitenessDoesNotDependOnTheConnector` (`tejido/circuito_test.go:146-174`) ejercita también `Pulso`, `Paso` y
la tabla de vecinos en modo desvío, con dt = 0,125 durante 1200 pasos (§8). Ninguna prueba ejercita `Voltaje`
(`tejido/circuito.go:348-350`); sólo lo usa el conductor (`cmd/tejido/circuito.go:110`).

## 6. Energías: `Energia`, `EnergiaPorHilo`, `EnergiaLocal`

### Contrato y fórmulas

- `Energia() float64` (`tejido/circuito.go:373-379`):
  E = Σ_i (½W_i² − ½V_i·acc_i) = ½‖W‖² + ½VᵀΔV. Es la energía conservada de la ecuación de onda discreta
  V'' = −ΔV (una forma cuadrática que Verlet casi conserva). No es la energía física ½C₀ΣV² + ½L₀ΣI² de la red,
  que necesitaría las corrientes de las bobinas, que el código no sigue; el comentario de
  `tejido/circuito.go:371-372` la nombra así por analogía. Requiere acc consistente con V, lo que `Pulso` y `Paso`
  garantizan.
- `EnergiaPorHilo() []float64` (`tejido/circuito.go:329-335`): e_r = Σ_{i: i mod 9 = r} (½W_i² − ½V_i·acc_i),
  r = 0..8. Σ_r e_r = E. Cada e_r puede ser negativo en principio, porque V_i·(ΔV)_i no es positivo término a
  término; `sonidoReloj` recorta a max(0, ·) (`cmd/tejido/sonido.go:32`).
- `EnergiaLocal() []float64` (`tejido/circuito.go:339-345`): ε_i = W_i² + V_i², no negativa, por nodo. Es una
  intensidad de pintura, no la energía física local. El comentario de `tejido/circuito.go:337-338` menciona un
  factor ½ que el código no aplica; como sólo se usan cocientes, no altera ningún resultado.

### Invariantes

E es la hamiltoniana exacta del sistema continuo; bajo Verlet no se conserva exactamente sino que oscila de forma
acotada, O((dt·ω)²) (propiedad estándar de integradores simplécticos en sistemas lineales; la cota medida es la
de la prueba de §5).

### Complejidad

O(N) tiempo y, para `EnergiaPorHilo`, O(9) memoria; `EnergiaLocal` reserva N valores.

### Pruebas

`Energia`: `TestTimeEvolutionConservesAndProjects` (`tejido/circuito_test.go:84-93`). `EnergiaLocal`:
`TestWhitenessDoesNotDependOnTheConnector` (`tejido/circuito_test.go:157`). `EnergiaPorHilo` no tiene prueba
propia.

## 7. El conductor `pisoCircuito`

### Contrato

Sin argumentos; imprime en la salida estándar y escribe seis archivos en `docs/`, relativos al directorio de
trabajo: tres láminas (circuito-color.svg, circuito-color.png, circuito-espectro.svg) y tres WAV (sonido-reloj.wav,
sonido-con-vortice.wav, sonido-sin-vortice.wav) (`cmd/tejido/circuito.go:91-96`, `cmd/tejido/circuito.go:101-114`).
Ignora todos los errores de E/S: `os.WriteFile` en `cmd/tejido/circuito.go:91`, `:93` y `:146` (`escribirWAV`), y
`os.Create`/`png.Encode`/`f.Close` en `cmd/tejido/circuito.go:334-339`.

### Algoritmo

1. **Espectro** (`cmd/tejido/circuito.go:28-40`): `NuevoCircuito(24, 8, 11)`; para cada uno de los nueve flujos,
   `EspectroSector` e impresión de las seis primeras frecuencias f₀·√max(λ, 0) en MHz. El recorte max(λ, 0)
   absorbe autovalores −ε por redondeo.
2. **Evolución** (`cmd/tejido/circuito.go:43-67`): L = 48, dt = 0,125, núcleo (20, 23), pulso en el hilo 1 en
   (8, 23), ancho 1,5. Avanza hasta cada tiempo de (10, 20, 30, 45, 70, 120, 200, 300, 450)
   (`cmd/tejido/circuito.go:49`) con la condición paso·dt < T (`cmd/tejido/circuito.go:52`); imprime la fracción
   e_r/Σe por cara del anillo y por los hilos 3, 6, 0; guarda `EnergiaLocal` como foto. Divide por
   tot = Σ_r e_r sin comprobar su signo ni que no sea cero (`cmd/tejido/circuito.go:57-65`; lo mismo en
   `cmd/tejido/sonido.go:27-32`). Como cada e_r puede ser negativo (§6), las fracciones impresas no son fracciones
   de una medida positiva garantizada.
3. **Pureza** (`cmd/tejido/circuito.go:68-90`): para cada foto, sobre los sitios con energía total t ≥ 1e-12,
   pureza media ponderada p̄ = Σ t·sat / Σ t y fracción de sitios «casi blancos» con sat < 0,25, donde sat sale de
   `mezcla` (§8). El umbral 0,25 es criterio de presentación, no medición. `mezcla` normaliza por todos los hilos
   con energía positiva, cárcel incluida, mientras que la prueba de §8 usa `pureza`, que normaliza sólo por el
   anillo. Si ninguna foto tiene sitios con t ≥ 1e-12, wSum = 0 y vivos = 0, y la impresión de
   `cmd/tejido/circuito.go:89` da NaN sin protección.
4. **Láminas** (`cmd/tejido/circuito.go:91-94`): `docs/circuito-color.svg`, `docs/circuito-color.png`,
   `docs/circuito-espectro.svg`.
5. **Sonificación** `docs/sonido-reloj.wav` (§10) (`cmd/tejido/circuito.go:96`).
6. **Sonido del voltaje** (`cmd/tejido/circuito.go:101-114`): con núcleo (20, 23) y sin núcleo (xc = −1), el mismo
   pulso; 24 000 pasos de dt = 0,125 (t = 3000); una muestra por paso, V del hilo 1 en (30, 30); WAV a 8000 Hz.
   Escala: 1 unidad de tiempo = 1 ms, por lo que dt = 0,125 ms (8000 Hz) y 24 000 muestras = 3 s. La banda del
   circuito es ω ≤ √8 rad por unidad, es decir ≤ 0,45 ciclos por unidad = 450 Hz, muy por debajo de la frecuencia
   de Nyquist de 4000 Hz (`cmd/tejido/circuito.go:98-100`).

### Complejidad

Espectro: nueve soluciones de 1152 × 1152 (§3). Evolución: N = 9·48² = 20 736 nodos; 3600 pasos hasta t = 450,
más 3600 en `sonidoReloj` y 2 × 24 000 para los dos WAV de voltaje. H7 reporta unos 35 segundos para la corrida
completa del piso (docs/HALLAZGOS.md, H7, «Reproducir»).

### Resultados medidos (H7)

- Fracción de energía por cara, t = 10 a 120: el 1 domina al principio (0,996 a t = 10); se encienden 2 y 5,
  después 4 y 7, al final 8; la cárcel queda en cero exacto (docs/HALLAZGOS.md, H7, «Lo que nació, 2»).
- A tiempos largos las seis caras tienden a 1/6: a t = 450, 0,157 / 0,162 / 0,170 / 0,167 / 0,174 / 0,170
  (caras 1, 2, 4, 8, 7, 5). La pureza media baja de 0,997 (t = 10) a 0,354 (t = 450) y los sitios casi blancos
  pasan de 0 % a 32 % (docs/HALLAZGOS.md, H7, segunda parte).

## 8. Color: `mezcla`, `colorCara`, `luzMezcla`, `hsl`, `rgbHSL`

### Contrato y fórmulas

- `colorCara(r)` devuelve el tono 60·j grados si r es la cara j de `ordenReloj`, y false para 3, 6, 0
  (`cmd/tejido/circuito.go:150-157`).
- `mezcla(e []float64) (hue, sat float64)` (`cmd/tejido/circuito.go:377-397`) sobre los nueve valores de un sitio:
  ignora w ≤ 0; tot = Σ w sobre todos los hilos (incluida la cárcel); z = Σ_{caras} w_j·e^{iπj/3};
  hue = arg z en grados, llevado a [0, 360]; sat = |z|/tot. Si tot = 0, devuelve (0, 0)
  (`cmd/tejido/circuito.go:389-391`). Una sola cara da sat = 1; seis caras iguales dan sat = 0.
- `luzMezcla(luz, sat) = 0,08 + luz·(0,5 + 0,42·(1 − sat))` (`cmd/tejido/circuito.go:401-403`); rango
  [0,08, 1,0].
- `hsl` y `rgbHSL` son la misma conversión HSL → RGB por sextantes; la primera devuelve una cadena CSS truncando
  con `int`, la segunda un `color.RGBA` truncando con `uint8` (`cmd/tejido/circuito.go:159-179`,
  `cmd/tejido/circuito.go:342-362`).

### Invariante de gauge del blanco

Por §1, mover el corte relabela los hilos de R por r ↦ 2r. En la rueda eso es j ↦ j + 1: z se multiplica por
e^{iπ/3}, el tono gira 60° y |z| no cambia; los hilos de la cárcel se permutan entre sí y tot no cambia. Luego
sat es invariante sitio por sitio, siempre que los datos iniciales sean nulos en R
(`cmd/tejido/circuito.go:364-376`).

### Pruebas

`TestWhitenessDoesNotDependOnTheConnector` (`tejido/circuito_test.go:146-174`): L = 16, núcleo (5, 7); el
circuito b con desvío por la fila 11, con lo que R = {6 ≤ x ≤ 15, 8 ≤ y ≤ 11}. Pulso en el hilo 1 en (2, 2),
ancho 1,5, recortado a cero fuera de radio 3 (`recortar`, `tejido/circuito_test.go:124-137`), de modo que el dato
inicial es nulo en R. 1200 pasos de dt = 0,125 (t = 150). Exige |pureza_a − pureza_b| ≤ 1e-9 en los 256 sitios y,
como control de que la prueba no es ciega, al menos un sitio con algún hilo distinto en más de 1e-9
(`tejido/circuito_test.go:171-173`). La prueba usa su propia `pureza` (`tejido/circuito_test.go:108-120`), que
normaliza sólo por las seis caras del anillo, no `mezcla`; para un pulso nacido en el anillo ambas coinciden
porque la cárcel vale cero exacto (§5). La historia de la primera versión fallida (pulso gaussiano con cola dentro
de R) está en `tejido/circuito_test.go:139-145` y en H7, segunda parte.

## 9. Láminas: `laminaColor`, `pngColor`, `laminaEspectro`

### Algoritmo

- **Brillo** (`cmd/tejido/circuito.go:216-219`, `cmd/tejido/circuito.go:315-316`):
  luz = max(0, 1 + log₁₀(t/maxE)/5), es decir cinco décadas bajo el máximo de la foto; luz = 0 pinta el fondo
  (11, 21, 38). Color = HSL(hue, 0,9·sat, luzMezcla(luz, sat)).
- **SVG de color** (`cmd/tejido/circuito.go:183-243`): celdas de 6 px, tres paneles por fila, y invertido
  (fila L−1 arriba). El corte se dibuja con constantes fijas: fila 23 y x desde 21·celda, con un círculo en el
  núcleo (`cmd/tejido/circuito.go:229-233`). El parámetro `c *tejido.Circuito` no se usa.
- **PNG** (`cmd/tejido/circuito.go:286-340`): la misma pintura, celdas de 6 px, separación 12 px, corte en
  blanco con las mismas constantes (`cmd/tejido/circuito.go:328-332`). Si `os.Create` falla, retorna sin aviso.
- **SVG del espectro** (`cmd/tejido/circuito.go:247-282`): una raya por autovalor en la abscisa
  f₀·√max(λ, 0)/fmax con fmax = f₀·√8 ≈ 4,50 MHz (`cmd/tejido/circuito.go:250`); tonos de anillo para los seis
  primeros sectores y gris para los demás.
- **Leyenda de `laminaColor`** (`cmd/tejido/circuito.go:235-240`): seis cuadrados de 16 px separados 70 px,
  centrados, a 40 px del borde inferior, pintados con hsl(60·j, 0,85, 0,5) y rotulados con la cara r de
  `ordenReloj`. Saturación y luz son fijas y distintas de las de las celdas (0,9·sat y `luzMezcla`), así que la
  leyenda indica el tono, no el color exacto de una celda pura.

### Complejidad

O(fotos·L²) celdas; el SVG crece linealmente en elementos `<rect>` (9 × 2304 para L = 48).

### Pruebas

Ninguna: `cmd/tejido` no tiene archivos `_test.go`.

## 10. Sonido: `escribirWAV` y `sonidoReloj`

### Formato WAV (`escribirWAV`, `cmd/tejido/circuito.go:117-147`)

RIFF/WAVE PCM lineal, mono, 16 bits con signo, little-endian, cabecera de 44 bytes:

| Desplazamiento | Campo | Valor | Referencia |
|---|---|---|---|
| 0 | "RIFF" | | `cmd/tejido/circuito.go:124` |
| 4 | tamaño RIFF | 36 + 2n | `cmd/tejido/circuito.go:125` |
| 8 | "WAVEfmt " | | `cmd/tejido/circuito.go:126` |
| 16 | tamaño del bloque fmt | 16 | `cmd/tejido/circuito.go:127` |
| 20 | formato | 1 (PCM) | `cmd/tejido/circuito.go:128` |
| 22 | canales | 1 | `cmd/tejido/circuito.go:129` |
| 24 | frecuencia de muestreo | tasa | `cmd/tejido/circuito.go:130` |
| 28 | bytes por segundo | 2·tasa | `cmd/tejido/circuito.go:131` |
| 32 | alineación de bloque | 2 | `cmd/tejido/circuito.go:132` |
| 34 | bits por muestra | 16 | `cmd/tejido/circuito.go:133` |
| 36 | "data" | | `cmd/tejido/circuito.go:134` |
| 40 | tamaño de datos | 2n | `cmd/tejido/circuito.go:135` |
| 44 | muestras | int16 | `cmd/tejido/circuito.go:144` |

Muestra i: round(0,9·32767·g_i·x_i/pico), con pico = max|x| de la señal sin fundido
(`cmd/tejido/circuito.go:118-121`). Fundido lineal de F = ⌊tasa·30/1000⌋ muestras en cada borde: g_i = i/F si
i < F, g_i = (n − i)/F si i > n − F, 1 en otro caso (`cmd/tejido/circuito.go:137-143`); F = 240 a 8000 Hz y
F = 661 a 22 050 Hz. El cuerpo de la señal no se filtra.

### Sonificación (`sonidoReloj`, `cmd/tejido/sonido.go:19-62`)

1. Mismo circuito y pulso que §7 paso 2 (`cmd/tejido/sonido.go:20-22`). Mide la fracción
   a_j(t) = max(0, e_{A_j}/Σe) en t = 0, 1, …, 450, con 8 pasos de 0,125 por unidad
   (`cmd/tejido/sonido.go:25-41`).
2. Síntesis a 22 050 Hz durante 9 s (198 450 muestras): u = 50·τ unidades del circuito por segundo de audio τ;
   interpolación lineal de a_j entre ⌊u⌋ y ⌊u⌋+1, con ⌊u⌋ ≤ 449; x(τ) = Σ_j √a_j(u)·sin(2π·ν_j·τ)
   (`cmd/tejido/sonido.go:42-59`). La amplitud √a hace que la potencia de cada nota siga la fracción de energía.
3. Notas ν = (261,63; 293,66; 329,63; 392,00; 440,00; 523,25) Hz para las caras 1, 2, 4, 8, 7, 5
   (`cmd/tejido/sonido.go:10-12`). Son una elección estética declarada como tal en el código, no una medición.
4. Escribe con `escribirWAV` (`cmd/tejido/sonido.go:60`).

Es una sonificación de las fracciones medidas, no el voltaje del circuito (`cmd/tejido/sonido.go:18`; H7, segunda
parte). Los dos WAV de §7 paso 6 sí son el voltaje del hilo 1 en un punto.

### Complejidad

Sonificación: 3600 pasos de circuito más 198 450 × 6 senos. WAV: O(n) tiempo y 2n + 44 bytes.

### Pruebas

Ninguna.

## 11. La nube de partículas `.nube` v3: `NubeVortice` y `Bytes`

Sección agregada por la revisión de completitud: el capítulo 08 remite aquí el formato `.nube` que escriben los
pisos 10 y 10c (`cmd/tejido/placa.go:157-214`, `cmd/tejido/nubereal.go:115-150`), y ningún capítulo lo
especificaba. La fuente es `tejido/nube.go`; las pruebas, `tejido/nube_test.go`.

### 11.1 Tipos

- `CeldaNube{Hay bool; R, G, B uint8}`: una celda de la grilla fina, con o sin partícula (`tejido/nube.go:24-27`).
- `HuesoNube{Madre int; Ax, Ay, Bx, By float64}`: un segmento de A (pivote) a B que cuelga de `Madre`; −1 es raíz
  y las madres deben preceder a las hijas (`tejido/nube.go:31-34`).
- `NubeVortice{W, H int; Celdas []CeldaNube; Huesos []HuesoNube}`: grilla W × H en orden de fila, fila 0 arriba
  (`tejido/nube.go:37-41`).
- `ptoNube{x, y, r, g, b float64; hueso int}`: partícula interna con su hueso dominante (`tejido/nube.go:43-47`).

**Unidades** (`tejido/nube.go:19-21`): el dibujo mide 1 de alto, X = 0 en el centro horizontal, Y crece hacia
abajo. Cada partícula está en el centro exacto de su celda.

### 11.2 Formato binario (little-endian, `tejido/nube.go:158`)

| Campo | Tipo | Valor | Referencia |
|---|---|---|---|
| magia | 4 bytes | `NUBE` | `tejido/nube.go:159` |
| versión | u8 | 3 | `tejido/nube.go:160` |
| paso fino | f32 | 1/H | `tejido/nube.go:51`, `tejido/nube.go:161` |
| huesos | u16 | len(Huesos) | `tejido/nube.go:162` |
| por hueso (42 bytes) | i16 + 9·f32 + u32 | Madre, Ax, Ay, Bx, By, brazo, alcance, x0, x1, y1, masa | `tejido/nube.go:164-176` |
| niveles | u8 | 4 | `tejido/nube.go:179-183` |
| por nivel | f32, i32, i32, u16, u16 | paso, k0x, k0y, w, h | `tejido/nube.go:186-190` |
| bits de presencia | ⌈w·h/8⌉ bytes | bit j = fila·w + columna, LSB primero | `tejido/nube.go:137`, `tejido/nube.go:144`, `tejido/nube.go:191` |
| colores | 3 bytes por partícula | RGB en orden de lectura | `tejido/nube.go:146-150`, `tejido/nube.go:192` |

Posición de lectura de la partícula en (columna c, fila f) de un nivel: X = (k0x + 2c)·paso/2,
Y = (k0y + 2f)·paso/2 (`tejido/nube_test.go:10-14`). El comentario del archivo declara que el formato es el del
exportador y el lector de Gotching (`tejido/nube.go:9-17`); este repositorio no contiene ese código y la
compatibilidad se verifica sólo con el lector independiente de la prueba y con el lector de Janax citado en H8
(`docs/HALLAZGOS.md:508-514`).

### 11.3 Algoritmo de `Bytes` (`tejido/nube.go:155-195`)

1. **Nivel fino** (`fina`, `tejido/nube.go:50-61`): paso = 1/H; para cada celda j con `Hay`,
   x = (j mod W + 0,5 − W/2)·paso, y = (⌊j/W⌋ + 0,5)·paso, y su hueso dominante.
2. **Hueso dominante** (`dominante`, `tejido/nube.go:65-74`): argmax de 1/(d² + 10⁻⁶), con d la distancia de
   `distSegmento` (`tejido/nube.go:76-84`: proyección sobre el segmento con t ∈ [0, 1]; segmento degenerado →
   distancia a A). Equivale al argmin de d; en empate gana el primer índice (comparación estricta); −1 si no hay
   huesos.
3. **Calibración** (`calibrar`, `tejido/nube.go:201-251`), sobre el nivel fino y para cada partícula de hueso
   h ≥ 0: alcance_h = máx ‖p − A_h‖; masa_h = número de partículas; territorio x0_h = mín x, x1_h = máx x,
   y1_h = máx y (`tejido/nube.go:226-230`); brazo_h = máx ‖p − A_h‖ sobre las partículas que tocan (vecindad 4
   en medias celdas, ±2) una partícula de otro hueso g ≥ 0 que no sea h ni descendiente de h
   (`tejido/nube.go:231-243`; `desciende`, `tejido/nube.go:208-216`). Huesos sin masa: territorio 0
   (`tejido/nube.go:245-249`).
4. **Niveles gruesos** (`encoger`, `tejido/nube.go:89-120`), tres veces (`tejido/nube.go:179-182`): paso' = 2·paso;
   agrupa por (⌊x/paso'⌋, ⌊y/paso'⌋); cada grupo es una partícula en el centro de su bloque, ((k + 0,5)·paso'),
   con el color medio; salida en orden de lectura (y exterior, x interior).
5. **Rejilla** (`rejillaNube`, `tejido/nube.go:126-152`): coordenadas en medios pasos k = round(2x/paso),
   enteras porque toda partícula está en un centro de celda; w = (k1x − k0x)/2 + 1, h = (k1y − k0y)/2 + 1;
   colores convertidos con `aByte` = redondeo recortado a [0, 255] (`tejido/nube.go:122`).

**Invariantes.** (i) Ida y vuelta exacta del nivel fino: cada partícula en su centro de celda y con su color
exacto. (ii) paso_{l+1} = 2·paso_l. (iii) Σ_h masa_h = número de partículas finas cuando hay al menos un hueso.
(iv) Ninguna coordenada se redondea más allá de la conversión a f32 del paso.

**Complejidad.** `fina`: O(W·H·|Huesos|). `calibrar`: O(n) con un mapa de n entradas (n partículas finas).
`encoger`: O(n + área de la caja de bloques). `rejillaNube`: O(n + w·h). Memoria O(W·H). Determinista: sin
semillas; el orden de salida no depende del orden de iteración de los mapas, porque `encoger` recorre la caja
en orden de lectura.

### 11.4 Pruebas

Las tres usan la nube 6 × 4 con dos huesos de `nubeDePrueba` (`tejido/nube_test.go:84-97`) y el lector
independiente `leerNube` (`tejido/nube_test.go:22-82`).

- `TestNubeRoundTrip` (`tejido/nube_test.go:102-134`): paso fino 1/4 (10⁻⁷), huesos y madres, nivel 0 de 6 × 4,
  cada partícula en su centro (10⁻⁶) con su color exacto, sin partículas sobrantes.
- `TestNubeLevelsAverage` (`tejido/nube_test.go:139-176`): cuatro niveles, cada paso el doble (10⁻⁷); la primera
  partícula del nivel 1 tiene el rojo medio de su bloque (± 1).
- `TestNubeBonesCalibrated` (`tejido/nube_test.go:181-196`): Σ masa = partículas finas; alcance > 0 y x0 ≤ x1
  para todo hueso con masa.

H8 registra además que el lector de Janax, sin código compartido con el escritor, abre las nubes del piso 10
con 192 × 192 celdas, 36.864 partículas, 7 huesos y 4 niveles (`docs/HALLAZGOS.md:512-514`).

## Límites conocidos

- **m = 9 fijo.** `NuevoCircuito` no acepta base (`tejido/circuito.go:31`), `mover` tiene el inverso 5 fijo
  (`tejido/circuito.go:80`) y `Flujos` es una lista literal válida sólo para las órbitas de r ↦ 2r mod 9
  (`tejido/circuito.go:113`). A diferencia del vórtice del capítulo 06, aquí no se puede cambiar la base.
- **Matrices densas.** `Laplaciano` y `EspectroSector` usan almacenamiento denso y un solucionador O(n³);
  el laplaciano completo es práctico hasta L del orden de 8–10 y el sectorial hasta L del orden de 24–30 (estimación
  por la complejidad de §3 y §4, no medida). No se explota la dispersión ni la invariancia de traslación.
- **Falta de convergencia silenciosa.** Si el QL no desacopla en 60 iteraciones, `AutovaloresSim` sigue sin
  avisar (`tejido/circuito.go:225`).
- **Constructor y accesos sin validar.** `NuevoCircuito` no comprueba L ≥ 1 (con L = 0, `md` divide por cero), ni
  0 ≤ xc, yc < L cuando xc ≥ 0 (`tejido/circuito.go:30-32`). `Pulso` y `Voltaje` no comprueban 0 ≤ r < 9: un r
  fuera de rango produce un pánico por índice o escribe/lee el hilo de otro sitio sin aviso
  (`tejido/circuito.go:292`, `tejido/circuito.go:349`).
- **Fracciones del conductor sin protección.** Las divisiones por tot = Σ_r e_r y por wSum no comprueban signo ni
  cero (`cmd/tejido/circuito.go:57-65`, `cmd/tejido/circuito.go:89`, `cmd/tejido/sonido.go:27-32`).
- **Precondición de desvío no verificada.** `enSubida` asume yc + 1 ≤ filaCorte ≤ L − 1 sin reducción modular
  (`tejido/circuito.go:54`); los campos `filaCorte` y `desvio` no son exportados, así que sólo los fijan las
  pruebas.
- **Caché de vecinos.** `vecinos` se construye perezosamente y no se invalida (`tejido/circuito.go:300-303`):
  cambiar `desvio` o `filaCorte` después del primer `Pulso` deja la tabla vieja. La construcción perezosa no es
  segura para uso concurrente del mismo `Circuito`. Los índices son int32: N = 9L² < 2³¹.
- **Circuito ideal.** Sin resistencias ni pérdidas, en el plano; H7 aclara que en 3D la dirección del núcleo sólo
  sumaría un término separado (docs/HALLAZGOS.md, H7, «El circuito»), afirmación que este repositorio no simula.
- **Color dependiente del gauge.** El tono de cada sitio depende de dónde está soldado el corte; sólo la pureza es
  invariante, y sólo si el dato inicial es nulo en la región entre los dos caminos (§8; H7, «Lo honesto sobre el
  color» y segunda parte).
- **`EnergiaPorHilo` puede ser negativa** por hilo; la sonificación lo recorta a cero sin informarlo
  (`cmd/tejido/sonido.go:32`). `EnergiaLocal` no es la energía física local (§6).
- **Conductor sin pruebas.** Nada en `cmd/tejido` está cubierto por pruebas: `mezcla`, las láminas, el formato WAV
  y la sonificación se verifican sólo por inspección. Las constantes del corte dibujado (fila 23, columna 21) están
  fijas y no se derivan del `Circuito` (`cmd/tejido/circuito.go:229-233`, `cmd/tejido/circuito.go:328-332`).
- **`escribirWAV` con señal nula** divide por pico = 0 y produce NaN, cuya conversión a int16 depende de la
  implementación (`cmd/tejido/circuito.go:144`); no ocurre en las corridas del conductor, pero no está protegido.
  Los errores de escritura de archivos se ignoran.
- **Umbrales de presentación** (sat < 0,25 para «casi blanco», cinco décadas de brillo, 0,08/0,5/0,42 en
  `luzMezcla`, 0,9 de saturación) son criterio estético, no medición.
- **Reproducibilidad bit a bit** entre arquitecturas no garantizada (FMA permitida por la especificación de Go);
  las cifras de H7 se reproducen dentro de la precisión impresa, no por igualdad de bits (no verificado en otra
  arquitectura).
- **`.nube`: nube vacía no contemplada.** Sin partículas, `rejillaNube` deja k0 = MaxInt32 y k1 = MinInt32 y
  calcula w y h a partir de ellos (`tejido/nube.go:127-137`); el resultado no es una grilla válida. No hay guarda
  ni prueba (comportamiento exacto no verificado en ejecución).
- **`.nube`: desbordes de campo sin comprobar.** w y h se escriben como u16 (`tejido/nube.go:189-190`), `Madre`
  como i16 (`tejido/nube.go:165`) y la cantidad de huesos como u16 (`tejido/nube.go:162`), sin verificar rango.
  Una cadena de madres con ciclo haría que `desciende` no termine (`tejido/nube.go:208-216`); la precondición
  «madres antes que hijas» sólo está en el comentario (`tejido/nube.go:30`).
- **`.nube`: compatibilidad externa declarada, no probada aquí.** La equivalencia con el exportador y con
  `NubeViva.cs` de Gotching se afirma en comentarios (`tejido/nube.go:9-11`, `tejido/nube.go:86-88`,
  `tejido/nube.go:197-200`); el código de Gotching no está en el repositorio. H8 aclara que la nube no se cargó
  todavía en el motor del juego (`docs/HALLAZGOS.md:520-522`).
- **`.nube`: los niveles gruesos pierden el hueso.** `encoger` no asigna `hueso` (queda 0 por valor cero,
  `tejido/nube.go:115-116`); no afecta la salida porque la calibración sólo usa el nivel fino
  (`tejido/nube.go:163`).
