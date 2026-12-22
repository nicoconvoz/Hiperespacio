# 06. Pisos 8 y 11: el vórtice del Siete y la brújula de dos vórtices (campo de gauge discreto con el grupo del reloj)

## Alcance

Este capítulo especifica el tipo `Vortice` del paquete `tejido` (`tejido/vortice.go:22-26`): un toro
tridimensional (ℤ/L)³ en el que cada sitio lleva como fibra el reloj ℤ/m, m = b − 1, sobre el que actúa la
duplicación r ↦ 2r; un corte que sale de un núcleo y duplica el reloj al cruzarlo; la holonomía de lazos
rectangulares; el caminante perezoso sobre el espacio total (sitio, reloj); el eco «con el reloj corrido»
(efecto tipo Aharonov-Bohm); la entrada desde la cárcel al anillo por la puerta de las ramas; y el conteo de
órbitas de r ↦ 2r en las unidades. Las fuentes son `tejido/vortice.go` y su prueba `tejido/vortice_test.go`.
El conductor de línea de comandos es `pisoVortice` (`cmd/tejido/vortice.go:10-47`), despachado por
`-piso 8` (`cmd/tejido/main.go:43`); sólo imprime y no se especifica aquí más allá de las mediciones que
reporta H6. La §7 especifica además la brújula de dos vórtices del piso 11 (`tejido/brujula.go`,
`tejido/brujula_test.go`; H9), que comparte el mecanismo de transporte por corte.

No cubre: el conteo sobre F₁ y la superficie ([01-f1-y-la-superficie.md](01-f1-y-la-superficie.md)), la
positividad de Weil ([02-positividad-de-weil.md](02-positividad-de-weil.md)), la cadena de sumas
exponenciales ([03-la-cadena.md](03-la-cadena.md)), el organismo, el nudo y la membrana
([04-organismo-venn-nudo-membrana.md](04-organismo-venn-nudo-membrana.md)), el murciélago del piso 6
(capítulo 05) ni el circuito del Siete del piso 9 (`tejido/circuito.go`, capítulo 07), que reutiliza la
función `arco` de este archivo (`tejido/circuito.go:290-291`) pero tiene su propia dinámica.

## Definiciones y notación

- **Base y reloj.** b es la base; m = b − 1 es el módulo del reloj (`tejido/vortice.go:31`). El estado del
  reloj es r ∈ ℤ/m = {0, …, m−1}; el estado 0 representa la cifra m (en base 10, el 9).
- **Inverso de 2.** inv2 ∈ {1, …, m−1} con 2·inv2 ≡ 1 (mod m) (`tejido/vortice.go:33-37`). Existe si y sólo si
  m es impar, es decir, b par.
- **Anillo y cárcel.** r pertenece al **anillo** si mcd(r, m) = 1 (unidad de ℤ/m); en caso contrario pertenece
  a la **cárcel** (`tejido/vortice.go:127-133`). Con la convención mcd(0, m) = m, el estado 0 está en la cárcel
  para todo m > 1. En base 10: anillo = {1, 2, 4, 5, 7, 8}, cárcel = {0, 3, 6} (0 ≡ 9).
- **Toro.** Sitios (x, y, z) ∈ (ℤ/L)³; reducción md(a) = ((a mod L) + L) mod L (`tejido/vortice.go:41`).
- **Núcleo.** La línea vertical de centros de plaqueta (xc + ½, yc + ½, z), z ∈ ℤ/L
  (`tejido/vortice.go:24`). xc < 0 significa «sin núcleo y sin corte».
- **Corte.** El conjunto de enlaces +y que van de (x, yc) a (x, yc + 1) con xc < x ≤ L − 1, para todo z
  (`tejido/vortice.go:44-50`).
- **Variable de enlace.** U(e) ∈ ⟨2⟩ ⊂ (ℤ/m)^×, actuando por multiplicación sobre r: U = 2 al recorrer en +y un
  enlace del corte, U = inv2 al recorrerlo en −y, U = 1 en cualquier otro enlace, incluidos todos los enlaces
  en x y en z (`tejido/vortice.go:53-61`).
- **Flujo por plaqueta.** El producto ordenado de U alrededor de la plaqueta de esquina inferior izquierda
  (x, y), en sentido antihorario. Con la definición anterior vale 2 en la plaqueta del núcleo (x = xc, y = yc),
  inv2 en la plaqueta del **antivórtice** (x = L − 1, y = yc, entre la costura L − 1 → 0) y 1 en todas las
  demás. Se deduce de `paso` (`tejido/vortice.go:55-58`): en y = yc el producto es
  2^[x+1 > xc] · inv2^[x > xc], con x + 1 reducido módulo L.
- **Ojo.** Los cuatro sitios (xc, yc), (xc+1, yc), (xc, yc+1), (xc+1, yc+1) en cada altura z
  (`tejido/vortice.go:118-124`, `tejido/vortice.go:177`).
- **Ramas.** Para un estado de cárcel r: n₀ = r (o m si r = 0); n se duplica mientras n < b; el resultado son
  las dos cifras de n en base b, reducidas módulo m: ramas(r) = (⌊n / b⌋ mod m, (n mod b) mod m)
  (`tejido/vortice.go:137-146`). Como n₀ < b y el bucle termina en el primer n ≥ b, n ∈ [b, 2b), de modo que
  ⌊n / b⌋ = 1 y la primera rama es siempre la unidad 1 (`tejido/vortice.go:142-145`). En base 10:
  ramas(3) = ramas(6) = (1, 2) por 12, ramas(0) = (1, 8) por 18.
- **Arco mínimo.** arco(L; p₁, …, p_k) es la longitud del menor arco de la circunferencia ℤ/L que cubre los
  puntos: L menos el mayor hueco entre puntos consecutivos ordenados, contando el hueco de vuelta
  (`tejido/vortice.go:81-98`).

## 1. Construcción: `NuevoVortice`

**Contrato.** `NuevoVortice(L, base, xc, yc int) *Vortice` (`tejido/vortice.go:30-39`). Entradas: lado L del
toro, base b, núcleo (xc, yc). Salida: el vórtice con m = b − 1 e inv2 calculado. Precondiciones (no
verificadas por el código): b par para que exista inv2; L ≥ 2; si hay núcleo, 0 ≤ xc < L − 1 (para que el
corte no sea vacío, pues `enCorte` exige x > xc, `tejido/vortice.go:49`, y para que núcleo ≠ antivórtice, que
está en x = L − 1, `tejido/vortice.go:105`) y 0 ≤ yc < L (yc = L − 1 es válido: el corte cruza la costura en y
y `md` lo resuelve, `tejido/vortice.go:41`).

**Algoritmo.** Recorre r = 1..m−1 y guarda el r con 2r mod m = 1 (`tejido/vortice.go:33-37`). Si m es par
no hay tal r e inv2 queda en 0 (ver «Límites conocidos»).

**Invariantes.** inv2·2 ≡ 1 (mod m) cuando m es impar. Los campos son inmutables tras la construcción; ningún
método modifica `Vortice`.

**Complejidad.** O(m) tiempo, O(1) memoria.

**Pruebas.** Indirecta: todas las pruebas construyen con `vorticeDePrueba` = `NuevoVortice(15, base, 7, 7)`
(`tejido/vortice_test.go:12-14`); el valor de inv2 para m = 9 (inv2 = 5) se verifica a través de la holonomía
del antivórtice (`tejido/vortice_test.go:27-29`).

## 2. Transporte paralelo: `enCorte`, `paso`, `Holonomia`

**Contrato.**
- `enCorte(x, y) bool` (`tejido/vortice.go:44-50`): verdadero si el enlace (x, y) → (x, y+1) pertenece al
  corte, tras reducir x, y módulo L; siempre falso si xc < 0.
- `paso(x, y, dx, dy, r) int` (`tejido/vortice.go:53-61`): transporta r a lo largo del paso unitario (dx, dy)
  desde (x, y). Si dy = +1 y `enCorte(x, y)`: devuelve 2r mod m. Si dy = −1 y `enCorte(x, y−1)`: devuelve
  inv2·r mod m. En otro caso devuelve r.
- `Holonomia(x0, y0, x1, y1, r) int` (`tejido/vortice.go:65-78`): transporta r alrededor del rectángulo de
  esquinas (x0, y0), (x1, y1) en sentido antihorario y devuelve el estado final. Precondición: x1 ≥ x0,
  y1 ≥ y0 para obtener un rectángulo. Como los tramos opuestos usan la misma cantidad
  (`tejido/vortice.go:73-76`), con x1 < x0 o y1 < y0 se saltean ambos tramos de ese eje: el camino queda en un
  segmento de ida y vuelta (o en ningún movimiento) y `Holonomia` devuelve r sin cambios. No hay error, pero el
  resultado no tiene sentido. Las coordenadas pueden exceder L; se reducen dentro de `enCorte`.

**Algoritmo de `Holonomia`.** Cuatro tramos: x1 − x0 pasos en +x, y1 − y0 en +y, x1 − x0 en −x, y1 − y0 en −y
(`tejido/vortice.go:73-76`), aplicando `paso` antes de mover (`tejido/vortice.go:68-70`). Como los enlaces en
x no tienen torsión, sólo cuentan el lado derecho (x = x1, sube) y el izquierdo (x = x0, baja). El resultado
es

  Hol(R) · r = 2^(N₊ − N₋) · r (mod m),

donde N₊ es el número de cruces del corte en +y y N₋ en −y, con la potencia negativa entendida como inv2.
Equivalentemente, Hol(R) es el producto de los flujos de las plaquetas encerradas: 2 por el núcleo, inv2 por
el antivórtice.

**Invariantes.**
- Localmente plano: el flujo de toda plaqueta distinta del núcleo y del antivórtice es 1 (definición de
  flujo, arriba).
- La acción de U preserva mcd(r, m), pues 2 e inv2 son unidades: el anillo y la cárcel son invariantes bajo
  el transporte. Este hecho es la base de la puerta de un solo sentido (sección 5).
- Composición: aplicar `Holonomia` k veces alrededor del núcleo da 2^k · r; en base 10 recorre
  1 → 2 → 4 → 8 → 7 → 5 → 1 (orden de 2 módulo 9 = 6).

**Complejidad.** O(1) por `paso`; O(2·(|x1−x0| + |y1−y0|)) por `Holonomia`; memoria O(1).

**Pruebas.** `TestHolonomyOfTheSeven` (`tejido/vortice_test.go:19-36`), en L = 15, b = 10, núcleo (7, 7):
alrededor del núcleo, rectángulo (6,6)–(9,9), 1 → 2 (`tejido/vortice_test.go:24-26`); alrededor del
antivórtice cruzando la costura, (12,5)–(16,10), 1 → 5 = inv2 (`tejido/vortice_test.go:27-29`); alrededor de
ambos, (5,5)–(17,10), 1 → 1 (`tejido/vortice_test.go:30-32`); alrededor de ninguno, (1,1)–(4,4), 1 → 1
(`tejido/vortice_test.go:33-35`). Las vueltas sucesivas 1 → 2 → 4 → 8 → 7 → 5 → 1 no tienen prueba
automática; están reportadas en H6 a partir de `cmd/tejido/vortice.go:16-21`.

## 3. Geometría de lazos y distancias: `arco`, `LazoMinimo`, `DistanciaAlOjo`, `ojo`

**Contrato.**
- `arco(L int, pts ...int) int` (`tejido/vortice.go:81-98`): precondición len(pts) ≥ 1. Devuelve
  L − max(hueco).
- `LazoMinimo(x, y) int` (`tejido/vortice.go:103-111`): longitud del lazo reticular cerrado más corto por
  (x, y) que rodea el núcleo o el antivórtice, calculada como el perímetro 2(w + h) del menor rectángulo que
  contiene el sitio y la plaqueta del defecto, con w = arco(L; x, p, p+1), h = arco(L; y, yc, yc+1), y p = xc
  (núcleo) o p = L − 1 (antivórtice); devuelve el mínimo de ambos.
- `DistanciaAlOjo(x, y, z) int` (`tejido/vortice.go:216-224`): min sobre los cuatro sitios del ojo de
  arco(L; x, eₓ) + arco(L; y, e_y). El parámetro z no interviene: el ojo existe a toda altura.
- `ojo(x, y) bool` (`tejido/vortice.go:118-124`): pertenencia al ojo. No tiene llamadores en el repositorio;
  `avanzar` y `DistanciaAlOjo` enumeran el ojo explícitamente (`tejido/vortice.go:177`,
  `tejido/vortice.go:218`).

**Algoritmo de `arco`.** Reduce los puntos a [0, L) (`tejido/vortice.go:82-85`), los ordena por inserción
(`tejido/vortice.go:86-90`), inicializa el hueco con el de vuelta L − p_k + p₁ (`tejido/vortice.go:91`) y toma
el mayor hueco entre consecutivos (`tejido/vortice.go:92-96`).

**Invariantes.** 0 ≤ arco < L; arco(L; a, b) es la distancia circular min(|a−b|, L−|a−b|). Para el sitio
(3, 7) con L = 15, núcleo (7, 7): núcleo, w = arco(3, 7, 8) = 5, h = arco(7, 7, 8) = 1, perímetro 12;
antivórtice, w = arco(3, 14, 0) = 4, h = 1, perímetro 10. `LazoMinimo` = 10.

**Complejidad.** `arco`: O(k²) con k puntos (k ≤ 3 en todos los usos), memoria O(k). `LazoMinimo` y
`DistanciaAlOjo`: O(1).

**Pruebas.** `LazoMinimo(3, 7) = 10` se afirma en `tejido/vortice_test.go:47-50`. `DistanciaAlOjo(7, 2, 7)`
alimenta `TestEnteringTheVortexFromTheThirdDimension` (`tejido/vortice_test.go:70`); su valor (5) no se
afirma en la prueba, aparece en H6.

## 4. El caminante sobre el espacio total: `idx`, `avanzar`, `Retorno`

**Contrato.**
- `idx(x, y, z, r) int` (`tejido/vortice.go:113-115`): índice lineal ((md(z)·L + md(y))·L + md(x))·m + r. El
  reloj es la coordenada más rápida, por lo que i mod m = r.
- `avanzar(p, q []float64, conRamas bool)` (`tejido/vortice.go:150-194`): un paso del caminante perezoso;
  escribe en q la distribución siguiente a p. len(p) = len(q) = L³·m. p no se modifica.
- `Retorno(x, y, z, r0, T int) []float64` (`tejido/vortice.go:198-213`): para t = 0..T, la masa que está en
  (x, y, z) con reloj distinto de r0 (el «eco corrido»). Se usa con las ramas cerradas.

**Algoritmo de `avanzar`.**
1. q ← 0 (`tejido/vortice.go:151-153`).
2. Para cada (x, y, z, r) con masa a ≠ 0 (`tejido/vortice.go:156-163`): q(x, y, z, r) += a/2
   (`tejido/vortice.go:164`); para cada una de las seis direcciones d ∈ {±x̂, ±ŷ, ±ẑ}
   (`tejido/vortice.go:155`), q(x+dₓ, y+d_y, z+d_z, paso(x, y, dₓ, d_y, r)) += a/12
   (`tejido/vortice.go:165-168`). Núcleo de transición:
   K((s, r) → (s, r)) = 1/2; K((s, r) → (s + d, U(s → s+d)·r)) = 1/12.
3. Si `conRamas` (`tejido/vortice.go:173-193`): para cada z, cada sitio del ojo y cada estado de cárcel r con
   masa a = q(e, z, r) ≠ 0: q(e, z, r) ← 0 y q(e, z, h) += a/2 para cada h ∈ ramas(r).

**Algoritmo de `Retorno`.** Delta en (x, y, z, r0) (`tejido/vortice.go:199-201`); en cada t = 1..T, `avanzar`
sin ramas, intercambio de búferes y suma de p(x, y, z, r) sobre r ≠ r0 (`tejido/vortice.go:203-211`).
out[0] = 0 por construcción.

**Invariantes.**
- Conservación: a/2 + 6·(a/12) = a, y la apertura en ramas reparte a en dos mitades; la masa total es 1 salvo
  redondeo de coma flotante.
- Positividad y ceros exactos: q se pone en 0.0 y sólo recibe sumandos no negativos; una entrada a la que no
  llega ningún camino de longitud ≤ t queda exactamente en 0.0, sin redondeo.
- Eco corrido: un camino cerrado en (x, y, z) termina con reloj distinto de r0 sólo si su holonomía 2^(n₁−n₂) es ≠ 1,
  lo que requiere n₁ − n₂ ≢ 0 (mod ord_m(2)), donde n₁ y n₂ son los números de vueltas alrededor del núcleo y
  del antivórtice (`tejido/vortice.go:55-58`). En particular exige rodear algún defecto (o, ver «Límites
  conocidos», dar la vuelta al toro en y por x > xc), condición necesaria pero no suficiente: rodear ambos
  defectos una vez da 1 (`tejido/vortice_test.go:30-32`). Como el caminante es perezoso, a tiempo t llegan los caminos de longitud ≤ t. Por
  lo tanto out[t] = 0 exacto para t < `LazoMinimo` y out[`LazoMinimo`] > 0 (con L suficientemente grande).
- Holonomía en z: los pasos en ±z nunca tuercen el reloj (`avanzar` no pasa d[2] a `paso`, `tejido/vortice.go:166`, y en `paso` sólo dy = ±1 tuerce,
  `tejido/vortice.go:55-58`).

**Complejidad.** `avanzar`: O(7·L³·m) por paso en la parte de transporte, más O(L·4·m) con ramas abiertas.
Además, con ramas abiertas `avanzar` llama a `v.ramas(r)` dentro del bucle de apertura y asigna un slice
nuevo de dos enteros por cada (z, sitio del ojo, r de cárcel) con masa (`tejido/vortice.go:188`); ese costo de
asignación no está en la cota anterior.
Memoria: dos búferes de L³·m `float64`; con L = 15, m = 9 son 30 375 entradas, unos 243 KB por búfer.
`Retorno`: O(T·L³·m) tiempo, O(L³·m + T) memoria.

**Determinismo.** No hay aleatoriedad. El orden de suma está fijado por los bucles anidados
(`tejido/vortice.go:156-159`), por lo que el resultado es bit a bit reproducible en una misma plataforma.

**Pruebas.** `TestVortexIsHeardWithoutTouching` (`tejido/vortice_test.go:44-60`): desde (3, 7, 7), base 10,
r0 = 1, exige eco = 0 exacto (comparación `!= 0`, sin tolerancia) para t < 10 (`tejido/vortice_test.go:52-56`)
y eco > 0 en t = 10 (`tejido/vortice_test.go:57-59`). H6 reporta cero exacto en t = 7, 8, 9 y 1,3·10⁻¹⁰ en
t = 10.

## 5. La puerta desde la tercera dimensión: `unidad`, `ramas`, `Entrar`

**Contrato.**
- `unidad(r) bool` (`tejido/vortice.go:127-133`): mcd(r, m) = 1 por el algoritmo de Euclides.
- `ramas(r) []int` (`tejido/vortice.go:137-146`): definida arriba; precondición r en la cárcel (no se
  comprueba).
- `Entrar(x, y, z, r0, T int) (anillo, carcel, total []float64)` (`tejido/vortice.go:229-251`): suelta un
  caminante en (x, y, z, r0) con las ramas abiertas y devuelve, para t = 0..T, la masa en el anillo, en la
  cárcel y la total. Precondición: xc ≥ 0 (existe un ojo).

**Algoritmo de `Entrar`.** Delta inicial (`tejido/vortice.go:230-232`); `medir` clasifica cada entrada por
`unidad(i mod m)` y acumula (`tejido/vortice.go:233-243`); se mide en t = 0 y tras cada `avanzar(p, q, true)`
(`tejido/vortice.go:244-249`). Las tres series tienen longitud T + 1.

**Invariantes.**
- Puerta de un solo sentido: el transporte preserva mcd(r, m) (sección 2), de modo que la masa de cárcel sólo
  cambia de clase en el ojo, y allí sólo hacia ramas(r). Si ramas(r) ⊂ anillo para todo r de cárcel (caso
  base 10), la masa de cárcel es no creciente y la del anillo no decreciente.
- Ceros exactos antes del ojo: nacido en cárcel a distancia d = `DistanciaAlOjo`, la masa del anillo es 0.0
  exacta para t < d, porque ningún camino de longitud < d alcanza el ojo. En t = d la masa que llega al ojo se
  abre en el mismo paso (la apertura se aplica sobre q tras el transporte, `tejido/vortice.go:176-193`).
- Conservación: total(t) = 1 salvo redondeo.

**Complejidad.** O(T·L³·m) tiempo (transporte más `medir`, cada uno lineal en L³·m; `unidad` cuesta
O(log m) por entrada en `medir`, de modo que el término exacto es O(T·L³·m·log m)). Memoria O(L³·m + T).

**Pruebas.** `TestEnteringTheVortexFromTheThirdDimension` (`tejido/vortice_test.go:67-88`): base 10, nacimiento
en (7, 2, 7) con r0 = 3, horizonte 3d. Verifica anillo = 0 exacto para s < d (`tejido/vortice_test.go:72-76`),
anillo(d+1) > 0 (`tejido/vortice_test.go:77-79`), cárcel no creciente con tolerancia 10⁻¹⁵
(`tejido/vortice_test.go:81-83`) y |total − 1| ≤ 10⁻¹² en cada paso s ≥ 1 (`tejido/vortice_test.go:84-86`;
el bucle empieza en s = 1, `tejido/vortice_test.go:80`, así que total[0] no se verifica). La
prueba no afirma anillo(d) > 0; ese dato («recibe masa en el paso 5, justo al llegar») lo reporta H6, junto
con d = 5, 23 % de la masa en el anillo a 200 pasos y masa total 1.

## 6. Cuántos vórtices decide la base: `CarasVisitadas`, `Vortices`

**Contrato.**
- `CarasVisitadas(r0, T int) int` (`tejido/vortice.go:255-279`): número de estados del reloj que alguna vez
  tienen masa > 0, para un caminante nacido en (xc+1, yc+1, ⌊L/2⌋) con estado r0, durante t = 0..T, ramas
  cerradas.
- `Vortices() int` (`tejido/vortice.go:283-296`): número de órbitas de r ↦ 2r mod m sobre las unidades de
  ℤ/m.

**Matemática.** El grupo de holonomía generado por el núcleo y el antivórtice es el subgrupo cíclico
⟨2⟩ ⊂ (ℤ/m)^×, de orden ord_m(2). Las órbitas de la duplicación en las unidades son las coclases de ⟨2⟩, y su
número es

  Vortices(m) = φ(m) / ord_m(2).

Vale 1 exactamente cuando 2 es raíz primitiva módulo m (el «reloj completo»). Un caminante nacido en una
unidad r0 alcanza exactamente la órbita r0·⟨2⟩, de tamaño ord_m(2), siempre que T permita lazos de número de
vueltas neto hasta ⌊ord_m(2)/2⌋ en cada sentido (rodear el antivórtice o el núcleo en sentido horario da inv2;
condición suficiente: ord_m(2) − 1 vueltas alrededor del núcleo).

**Algoritmo.**
- `CarasVisitadas`: cuenta las unidades (`tejido/vortice.go:261-265`); en cada t marca los estados r = i mod m
  con masa positiva (`tejido/vortice.go:269-274`) y avanza sin ramas (`tejido/vortice.go:275-276`). Parada
  temprana cuando el número de caras vistas iguala el de unidades (`tejido/vortice.go:268`), justificada porque
  con r0 en el anillo y ramas cerradas el caminante no entra a la cárcel (`tejido/vortice.go:266-267`).
- `Vortices`: para cada unidad no visitada, cuenta una órbita y marca la órbita completa siguiendo
  s ← 2s mod m hasta volver (`tejido/vortice.go:286-294`).

**Invariantes.** `CarasVisitadas(r0, T)` ≤ número de unidades si r0 es unidad; es no decreciente en T.
Vortices · ord_m(2) = φ(m).

**Complejidad.** `Vortices`: O(m log m) tiempo (Euclides por estado), O(m) memoria. `CarasVisitadas`:
O((T'+1)·L³·m) con T' ≤ T el paso de parada: en la iteración final (t = T, o cuando n alcanza las unidades)
igual se ejecuta un `avanzar` cuyo resultado se descarta (`tejido/vortice.go:275-276`); memoria O(L³·m).

**Pruebas.** `TestTheBaseDecidesHowManyVortices` (`tejido/vortice_test.go:94-105`), con T = 400 y r0 = 1:
base 10 → 6 caras, 1 vórtice; base 8 → 3 caras ({1, 2, 4}), 2 vórtices; base 12 → 10 caras, 1 vórtice;
base 18 → 8 caras, 2 vórtices (`tejido/vortice_test.go:95`). Coinciden con φ(m)/ord_m(2): 6/6, 6/3, 10/10,
16/8. H6 reporta además, desde `cmd/tejido/vortice.go:43-46`, un vórtice en las bases 4, 6, 10, 12, 14 y 20 y
dos en 8, 16, 18 y 22, y que esa lista coincide con la del «reloj completo» del teorema del Siete medida en
otro proyecto (Diosyunalma); esa coincidencia externa no se verifica en este repositorio.

## 7. Piso 11: la brújula de dos vórtices (`tejido/brujula.go`)

Sección agregada por la revisión de completitud: el tipo `Brujula` (commit `c8cb8ad`) no estaba documentado en
ningún capítulo. Es un plano (ℤ/L)² con nueve hilos por sitio y **dos** núcleos cuyos giros no conmutan; reutiliza
la idea de transporte por corte de §2, pero en dos dimensiones y con el reloj fijo en ℤ/9.

### 7.1 Definiciones

- **Hoja.** Estado del reloj r ∈ ℤ/9; la hoja 0 se nombra 9 en la salida (`cmd/tejido/brujula.go:18-23`).
- **Letras** (`letra`, `tejido/brujula.go:37-49`): A: r ↦ 2r; a: r ↦ 5r (inverso de A, pues 2·5 ≡ 1 mod 9);
  B: r ↦ r + 1; b: r ↦ r + 8 (inverso de B). Cualquier otro byte deja r fijo (`tejido/brujula.go:48`).
- **Melodía.** Palabra w = c₁c₂…c_n sobre {A, a, B, b}; se toca de izquierda a derecha:
  Tocar(r, w) = c_n(…c₂(c₁(r))) (`tejido/brujula.go:52-57`). Ejemplo fijado por prueba: Tocar(1, "AB") = 3 y
  Tocar(1, "BA") = 4 (`tejido/brujula_test.go:12-20`).
- **Grupo generado.** ⟨A, B⟩ = {r ↦ u·r + t : u ∈ (ℤ/9)^×, t ∈ ℤ/9}, el grupo afín Aff(ℤ/9), de orden
  φ(9)·9 = 6·9 = 54, porque 2 genera (ℤ/9)^× (orden 6) y B genera las traslaciones (`tejido/brujula.go:16-18`).

### 7.2 Contrato de `Brujula` y `NuevaBrujula`

`Brujula{L, xa, xb, yc int}` (`tejido/brujula.go:27-29`); `NuevaBrujula(L, xa, xb, yc)` sólo copia los campos
(`tejido/brujula.go:32`). Núcleo A entre las columnas xa y xa+1, núcleo B entre xb y xb+1, ambos entre las filas
yc e yc+1 (`tejido/brujula.go:20-21`). xa < 0 o xb < 0 desactiva ese vórtice (`tejido/brujula.go:28`). `md`
reduce módulo L (`tejido/brujula.go:34`).

### 7.3 Transporte: `paso` y `Recorrer`

**`paso(x, y, dx, dy, r)`** (`tejido/brujula.go:60-79`). Sólo los enlaces verticales entre las filas yc e yc+1
transportan. Con x' = md(x):

| Enlace | Condición | Efecto | Referencia |
|---|---|---|---|
| subida (dy = +1) desde md(y) = yc | xa ≥ 0 y x' ≤ xa (corte A, hacia la izquierda) | `letra('a')` | `tejido/brujula.go:62-65` |
| subida (dy = +1) desde md(y) = yc | xb ≥ 0 y x' ≥ xb + 1 (corte B, hacia la derecha) | `letra('B')` | `tejido/brujula.go:66-68` |
| bajada (dy = −1) con md(y−1) = yc | xa ≥ 0 y x' ≤ xa | `letra('A')` | `tejido/brujula.go:70-73` |
| bajada (dy = −1) con md(y−1) = yc | xb ≥ 0 y x' ≥ xb + 1 | `letra('b')` | `tejido/brujula.go:74-76` |

Los cortes salen de cada núcleo en sentidos opuestos hasta la costura, para no superponerse
(`tejido/brujula.go:21-23`). Un lazo antihorario que rodea sólo el núcleo A cruza el corte A una vez en bajada y
aplica A; uno que rodea sólo B cruza el corte B una vez en subida y aplica B.

**`Recorrer(r, w)`** (`tejido/brujula.go:84-121`). Para cada letra recorre un rectángulo real de la red con
base (x₀, y₀) = (xa + 4, yc − 4) y alto 8 (`tejido/brujula.go:85-86`), llamando a `paso` en cada enlace
(`tejido/brujula.go:88-93`): ancho 6 hacia la izquierda para A/a (llega a xa − 2), ancho xb + 4 − x₀ hacia la
derecha para B/b (llega a xb + 4) (`tejido/brujula.go:94-95`); mayúsculas en sentido antihorario, minúsculas en
horario (`tejido/brujula.go:97-118`).

**Invariante (la melodía es la holonomía).** Recorrer(r, w) = Tocar(r, w). Verificado para r = 1 y
w ∈ {A, B, AB, BA, aB, AAb, BBBA} por `TestMelodyIsTheLatticeHolonomy` (`tejido/brujula_test.go:25-32`), con el
plano de prueba `NuevaBrujula(21, 5, 13, 10)` (`tejido/brujula_test.go:8`).

**Precondiciones implícitas de `Recorrer`** (deducidas de la geometría, no validadas por el código): xa ≥ 2
(para que xa − 2 no se reduzca módulo L), xa + 4 ≤ xb (que el tramo vertical de la base no cruce el corte B),
xb + 4 < L, L > 9 (que los tramos verticales de alto 8 no den la vuelta al toro) y ambos vórtices activos. El
plano probado (L = 21, xa = 5, xb = 13, yc = 10) las cumple.

**Complejidad.** `Tocar`: O(|w|). `Recorrer`: O(|w|·(16 + 2·ancho)) llamadas a `paso`, memoria O(1).

### 7.4 Búsquedas en el grupo: `Alcanzables`, `TamanoGrupo`, `Rumbo`

- **`Alcanzables(r0, vortices)`** (`tejido/brujula.go:125-149`): búsqueda en anchura sobre ℤ/9 con las letras de
  `vortices` y sus minúsculas (`tejido/brujula.go:129-131`); devuelve la órbita de r0 en orden ascendente
  (`tejido/brujula.go:142-148`). Con "A" la órbita de 1 es 1·⟨2⟩ = {1, 2, 4, 5, 7, 8} (6 hojas); con "B" solo o con "AB", las 9 (H10).
- **`TamanoGrupo()`** (`tejido/brujula.go:153-173`): búsqueda en anchura sobre permutaciones de 9 elementos
  (arreglos `[9]int` como clave de mapa), componiendo cada permutación con cada letra de "AaBb"
  (`tejido/brujula.go:161-165`); devuelve 54.
- **`Rumbo(r0, meta)`** (`tejido/brujula.go:177-195`): búsqueda en anchura desde r0 sobre las letras en el orden
  A, a, B, b (`tejido/brujula.go:186`); guarda en `previo` la palabra completa de cada estado descubierto
  (`tejido/brujula.go:189`) y devuelve la de `meta`. Es una melodía de longitud mínima; entre varias mínimas
  devuelve la primera en orden de anchura con ese orden de letras. Devuelve "" si r0 = meta.

**Invariante.** Las cuatro funciones algebraicas (`Tocar`, `Alcanzables`, `TamanoGrupo`, `Rumbo`) no consultan
L, xa, xb ni yc; `Alcanzables` recibe el conjunto de vórtices como argumento.

**Complejidad.** `Alcanzables` y `Rumbo`: a lo sumo 9·4 transiciones; `TamanoGrupo`: 54·4 composiciones de 9
entradas y 54 claves. Todas deterministas.

**Pruebas.** `TestTwoVorticesOpenEverySheet` (`tejido/brujula_test.go:38-49`): 6 hojas con "A", 9 con "AB",
grupo de 54. `TestCompassFindsShortestMelody` (`tejido/brujula_test.go:53-66`): para cada meta ∈ {0, …, 8},
Tocar(1, Rumbo(1, meta)) = meta y ninguna palabra más corta (enumeradas por `palabras`,
`tejido/brujula_test.go:68-83`) llega a meta.

### 7.5 Control con caminantes: `MasaPorHilo`

**Contrato.** `MasaPorHilo(x, y, r0, T)` (`tejido/brujula.go:199-230`) suelta masa 1 en (x, y, r0) y devuelve,
tras T pasos, la masa total por hilo (vector de 9).

**Algoritmo.** Índice idx(x, y, r) = (md(y)·L + md(x))·9 + r (`tejido/brujula.go:203`). Caminante perezoso:
en cada paso, para cada estado con masa a ≠ 0, a/2 queda en el lugar y a/8 va a cada uno de los cuatro vecinos
`dirs2D` (`tejido/circuito.go:85`) con el hilo transportado por `paso` (`tejido/brujula.go:209-221`). Doble
búfer p, q intercambiado en cada paso (`tejido/brujula.go:223`). Suma final por r = i mod 9
(`tejido/brujula.go:225-228`).

**Invariantes.** Masa total 1 salvo redondeo (1/2 + 4·1/8 = 1). Con sólo A activo, ×2 y ×5 preservan
mcd(r, 9), de modo que la clase de r0 (anillo o cárcel {0, 3, 6}) se conserva; partiendo del anillo, la masa en
la cárcel es **cero exacto** (nunca se suma nada en esos índices), no un número pequeño.

**Complejidad.** O(T·9L²·5) tiempo y 2·9L² flotantes de memoria. Determinista, sin semillas.

**Prueba.** `TestWalkersReachThePrisonOnlyWithTwoVortices` (`tejido/brujula_test.go:88-101`): L = 21, partida en
(3, 10) hilo 1, T = 300; con `NuevaBrujula(21, 5, -1, 10)` la masa en los hilos 0, 3, 6 es exactamente 0
(`tejido/brujula_test.go:94-96`); con los dos vórtices es > 0 (`tejido/brujula_test.go:97-99`).

### 7.6 Resultado medido (H9)

`docs/HALLAZGOS.md:609-622` registra los cinco veredictos pre-registrados como cumplidos, y
`docs/HALLAZGOS.md:627-636` la tabla de la brújula desde la hoja 1: destino 2 con A, 3 con AB, 4 con AA, 5 con a,
6 con aB, 7 con aa, 8 con bb y 9 con b. El conductor `pisoBrujula` se especifica en el capítulo 08 (§8.6).

## Resultados medidos (H6)

Todos provienen de `docs/HALLAZGOS.md`, hallazgo H6, con `go run ./cmd/tejido -piso 8` en un cubo de lado 15,
base 10, núcleo (7, 7):

| Propiedad | Valor reportado | Prueba que lo fija |
|---|---|---|
| Holonomía núcleo / antivórtice / ambos / ninguno | 2 / 5 / 1 / 1 | `tejido/vortice_test.go:19-36` |
| Vueltas sucesivas alrededor del núcleo | 1 → 2 → 4 → 8 → 7 → 5 → 1 | ninguna |
| Lazo mínimo desde (3, 7, 7) | 10 | `tejido/vortice_test.go:47-50` |
| Eco corrido en t = 7, 8, 9 / t = 10 | 0 exacto / 1,3·10⁻¹⁰ | cero y signo: `tejido/vortice_test.go:52-59` |
| Distancia al ojo desde (7, 2, 7) | 5 | ninguna (sólo se usa) |
| Anillo cero hasta el paso 4, masa en el paso 5 | sí | cero: `tejido/vortice_test.go:72-76`; masa en d + 1: `tejido/vortice_test.go:77-79` |
| Fracción en el anillo a 200 pasos | 23 % | ninguna |
| Masa total | 1 | tolerancia 10⁻¹²: `tejido/vortice_test.go:84-86` |
| Vórtices por base | 1: b ∈ {4, 6, 10, 12, 14, 20}; 2: b ∈ {8, 16, 18, 22} | b ∈ {8, 10, 12, 18}: `tejido/vortice_test.go:95-104` |

## Límites conocidos

- **Base impar no soportada.** Si m es par, inv2 queda en 0 (`tejido/vortice.go:33-37`); cruzar el corte en −y
  lleva el reloj a 0 (`tejido/vortice.go:57-58`) y cruzar en +y lo multiplica por 2, que no es unidad mod m
  (`tejido/vortice.go:55-56`): el transporte deja de preservar mcd(r, m), el anillo deja de ser invariante y
  la puerta de un solo sentido y la parada temprana de `CarasVisitadas` (`tejido/vortice.go:266-268`) pierden
  su fundamento. `Vortices` recorre s ← 2s mod m (`tejido/vortice.go:291`) y sale de las unidades: marca
  estados no unidad y su resultado deja de ser φ(m)/ord_m(2), que ni siquiera está definido. No hay
  validación; el comentario de `NuevoVortice` sólo lo indica (`tejido/vortice.go:28-29`).
- **`LazoMinimo` ignora los lazos que dan la vuelta al toro.** Con la convención del corte, todo lazo que
  rodea el toro en la dirección y por una columna x > xc cruza el corte una vez y tiene holonomía 2. Su
  longitud es al menos L, por lo que `LazoMinimo` es la longitud correcta del primer eco corrido sólo cuando
  `LazoMinimo` ≤ L. En el caso probado (10 ≤ 15) se cumple; para toros pequeños no está garantizado.
- **Ubicación fija del antivórtice.** `LazoMinimo` supone el antivórtice en la plaqueta x = L − 1
  (`tejido/vortice.go:105`), lo cual depende de que el corte llegue hasta la costura; requiere xc < L − 1.
- **Métodos sin núcleo.** Con xc < 0, `avanzar(..., true)` igual aplica la apertura en (xc, yc), (xc+1, yc),
  (xc, yc+1), (xc+1, yc+1) reducidos módulo L; con xc = −1, por ejemplo, (L−1, yc), (0, yc), …
  (`tejido/vortice.go:177`, `tejido/vortice.go:113-115`), lo que no tiene sentido físico. Del mismo modo,
  `LazoMinimo` usa px = xc negativo y un «antivórtice» en L − 1 que no existe (`tejido/vortice.go:105`),
  `DistanciaAlOjo` mide a esos mismos sitios (`tejido/vortice.go:218`) y `CarasVisitadas` suelta al caminante
  en (xc+1, yc+1) (`tejido/vortice.go:258`): todos devuelven números finitos sin sentido. Precondición no
  validada.
- **`idx` no valida r.** `idx` reduce x, y, z pero no r (`tejido/vortice.go:114`). Un r0 fuera de [0, m) en
  `Retorno`, `Entrar` o `CarasVisitadas` cae en el índice de otro sitio o provoca un pánico por índice fuera
  de rango.
- **Orden de la apertura en otras bases.** Si ramas(r) contiene un estado de cárcel h > r, esa masa se vuelve a
  abrir en el mismo paso, porque el bucle en r es ascendente (`tejido/vortice.go:178-191`); si h < r, espera al
  paso siguiente. En base 10 no ocurre (las ramas de 0, 3 y 6 son unidades). Para otras bases la monotonía de
  la cárcel no está garantizada ni probada: `Entrar` sólo se prueba en base 10.
- **`CarasVisitadas` con r0 en la cárcel.** La parada temprana asume r0 unidad; con r0 de cárcel nunca alcanza
  el número de unidades y recorre los T pasos completos (`tejido/vortice.go:268`). El valor devuelto es el
  número de estados de la órbita r0·⟨2⟩ alcanzados en T pasos (igual al tamaño de la órbita si T alcanza),
  pero se recorren siempre los T pasos.
- **Prueba de entrada más débil que la medición.** La prueba exige masa en el anillo en el paso d + 1, no en el
  paso d (`tejido/vortice_test.go:77`); el dato «masa en el paso 5» de H6 no está fijado por una prueba
  automática. Tampoco lo están las vueltas sucesivas, la distancia 5 ni el 23 % a 200 pasos.
- **`ojo` sin uso.** La función existe (`tejido/vortice.go:118-124`) pero el ojo se enumera a mano en dos
  lugares (`tejido/vortice.go:177`, `tejido/vortice.go:218`); un cambio en la definición del ojo debe hacerse
  en los tres.
- **Comentario desalineado.** El comentario de `avanzar` nombra el parámetro `conBranches`
  (`tejido/vortice.go:148-149`); el parámetro real es `conRamas` (`tejido/vortice.go:150`).
- **Brújula: precondiciones geométricas sin validar.** `NuevaBrujula` no comprueba L, xa, xb ni yc
  (`tejido/brujula.go:32`); `Recorrer` sólo es correcta bajo las condiciones de §7.3, y sólo se probó en
  L = 21, xa = 5, xb = 13, yc = 10 (`tejido/brujula_test.go:8`).
- **Brújula: comentario de prueba desalineado.** El comentario de `brujulaDePrueba` dice que cada corte va
  «desde su núcleo hacia la derecha» (`tejido/brujula_test.go:5-7`); en el código el corte A va hacia la
  izquierda (x ≤ xa) y el B hacia la derecha (x ≥ xb + 1) (`tejido/brujula.go:21-23`, `tejido/brujula.go:63`,
  `tejido/brujula.go:66`).
- **Brújula: `Rumbo` no distingue «ya estás» de «inalcanzable».** Ambos casos devuelven la cadena vacía
  (`tejido/brujula.go:183-185`, `tejido/brujula.go:194`). Con los dos generadores fijos todo estado es
  alcanzable, así que el segundo caso no ocurre hoy.
- **Brújula: el álgebra ignora la geometría.** `Tocar`, `Alcanzables`, `TamanoGrupo` y `Rumbo` no leen los
  campos del plano (§7.4): un vórtice desactivado con xa < 0 sigue disponible en ellas. El reloj está fijo en ℤ/9.
- **Brújula: las «hojas» son capas internas.** Como dice H9, son estados del hilo en el mismo sitio, no lugares
  nuevos del espacio físico (`docs/HALLAZGOS.md:644-647`).
- **Alcance de la afirmación.** Como señala H6, el resultado aritmético (la duplicación módulo 9 y sus órbitas)
  es conocido y demostrado; lo que aporta este piso es su realización como campo de gauge discreto sobre un
  retículo y las observables de transporte. No se afirma ninguna propiedad continua ni de límite L → ∞.
