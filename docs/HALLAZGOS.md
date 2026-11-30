# Hallazgos

## H1 — El telar: puntos en serie y paralelo, la tela de Weil y su sombra en ℤ

**La idea del capitán.** Si la dimensión 0 es un punto donde 0 y 1 conviven
(el gato de Schrödinger, el cuerpo de un elemento F₁), entonces otras
dimensiones podrían salir de unir dimensiones 0 en paralelo y en serie, con
combinaciones y ramas infinitas.

**A qué se parece en el oficio.** El cuerpo de un elemento (Tits 1957; Soulé,
Deitmar, Connes-Consani, Borger). La pieza que le falta a ese programa es
justamente un producto: la superficie «Spec ℤ × Spec ℤ sobre F₁», el análogo
de la superficie C × C con la que Weil demostró la hipótesis de Riemann para
curvas sobre cuerpos finitos (1948). En el lenguaje del capitán: la serie.

### Piso 1 — el sótano

Cada objeto se registra por su conteo de puntos N(q) sobre F_q, un polinomio
en q. Paralelo es unión disjunta (los conteos se suman); serie es producto
(los conteos se multiplican y las dimensiones se suman). Sobre F₁ se lee en
q = 1.

- [5]_q! vale 3.043.425 en q = 4, 9.765 en q = 2 y **120 = 5!** en q = 1:
  el álgebra lineal se derrite en permutaciones.
- **Veredicto pre-registrado y cumplido:** veinte rondas de tejido de puntos
  dan 3.145.726 puntos y dimensión **0**. Agregar un solo hilo (la recta, cuyo
  conteo es q) da dimensión 1. Los puntos solos nunca tejen dimensión.

### Piso 2 — la tela que existe

La curva E: y² = x³ + x + 1 sobre cada F_p bueno con 5 ≤ p ≤ 3000 (427
islas). Sobre la superficie E × E viven cuatro hilos: las dos fibras, la
diagonal y el gráfico de Frobenius. Sus cruces (derivados a mano en
`tejido/superficie.go`) forman una matriz de 4 × 4.

- **427 de 427 islas** tienen exactamente una dirección positiva (índice de
  Hodge). De ahí sale m² + a·mn + p·n² ≥ 0, es decir, la cota de Hasse.
- La isla más tensa usa a²/4p = 0,9834 de la tela.
- Control: un conteo falso que rompe Hasse le abre a la tela una segunda
  dirección positiva. El detector no es ciego.

### Piso 3 — la sombra de la tela para ℤ

Para los enteros nadie construyó la superficie, pero su índice de Hodge tiene
una sombra conocida: la positividad de Weil. Con campanas gaussianas pares φ_j
de ancho 1, la forma W_jk = Σ_γ φ_j(γ)φ_k(γ) se calcula por la fórmula
explícita **usando solo primos** (von Mangoldt hasta 200.000), el polo y el
lugar arquimediano (digamma). Los veinte primeros ceros se usan solo como juez.

- **Juez del instrumento:** primos contra ceros, peor diferencia 2,6 × 10⁻¹⁰
  por campana; 8,0 × 10⁻¹⁰ en la matriz entera de 41 × 41.
- **La sombra:** 41 campanas cada 1,0 sobre [10, 50]. Menor autovalor desde los
  primos: −6,0 × 10⁻¹⁴, es decir, cero dentro del ruido. Positiva.
- **Control 1, un cuarteto fugado** (β = 0,5 ± 0,4 a altura 30) agregado a los
  ceros: menor autovalor **−0,413**, quinientos millones de veces el ruido.
- **Control 2, primos falsos de Cramér** (cada n es «primo» con probabilidad
  1/log n, misma densidad, sin el orden): **20 de 20 sorteos** rompen la
  positividad, el peor hasta −2,03.

**Lectura honesta.** En esta ventana ya se sabe que los ceros están sobre la
recta, así que la positividad no es una sorpresa: es una medición. Lo que
muestra el experimento es que los primos verdaderos, sin mirar ningún cero, la
reproducen, y que un azar con la misma densidad no. La positividad es una
propiedad del orden de los primos, no de su cantidad.

### El instrumento que mintió

La primera versión usaba nueve campanas separadas cada 5,0. Casi no se
solapaban, así que ninguna combinación podía rodear al cero fugado, y el
control «pasó» porque el menor autovalor dio −1,5 × 10⁻²³: un residuo de
redondeo, no una ruptura. Se corrigió con campanas solapadas cada 1,0 y con un
umbral relativo al ruido medido del propio instrumento (romper = mil veces por
debajo del ruido). Queda anotado en `tejido/weil_test.go`.

### Lo que queda abierto

El piso 2 es una tela de verdad; el piso 3 es solo su sombra, medida en una
ventana finita. Probar la positividad para toda campana posible equivale a la
hipótesis de Riemann (criterio de Weil). La pregunta del Hallazgo 165 sigue en
pie: **¿cómo teje el punto?** O sea, qué objeto hace de superficie para ℤ y qué
cuenta su forma de intersección.

**Reproducir:** `go run ./cmd/tejido`.

---

## H2 — La cadena: la serie cancela √p por eslabón, el paralelo una sola vez

**De dónde sale.** En la nota del anuncio de Alpöge (alpo.ge/remark.pdf, nota
al pie 3) la pieza central es una «demostración de Weil por el signo» con la
cuádrica camino x₁x₂ + x₂x₃ + ··· + xₖ₋₁xₖ y Parseval iterado k veces; la
prueba completa reemplaza la multiplicidad de Stepanov por una cadena de theta
lifts de largo √X, donde cada eslabón gana una unidad. Este piso es un modelo de
juguete de esa idea sobre F_p, no una reproducción de la prueba.

**La idea del capitán, hecha álgebra.** Como cada término de la cuádrica une
dos vecinos, su suma exponencial S_k(h) = Σ e_p(h·Q_k(x)) es un producto de
matrices de transferencia M_ab = e_p(h·a·b): **la serie es un producto de
matrices**. Para h ≠ 0, M/√p es unitaria, así que cada eslabón cancela √p.
El control es la estrella x₁(x₂ + ··· + xₖ), donde todos los eslabones cuelgan
en paralelo de un solo punto.

**Mediciones** (`go run ./cmd/tejido`, p = 101):

| k | \|S\| camino / pᵏ | \|S\| estrella / pᵏ |
|---|---|---|
| 2, 3 | 9,9 × 10⁻³ | 9,9 × 10⁻³ |
| 4, 5 | 9,8 × 10⁻⁵ | 9,9 × 10⁻³ |
| 6, 7 | 9,7 × 10⁻⁷ | 9,9 × 10⁻³ |
| 8, 9 | 9,6 × 10⁻⁹ | 9,9 × 10⁻³ |

- **Veredictos pre-registrados y cumplidos:** \|S\| = p^(k/2) para k par y
  p^((k+1)/2) para k impar, exacto a 10⁻⁹ en p = 11 y 101, k = 2…9. La estrella
  da p^(k−1) para todo largo: cancela una vez y nunca más.
- **La escalera.** La cancelación sube de a dos eslabones: la cuádrica camino
  con k impar es degenerada (rango k − 1). Hace falta cerrar el par para ganar.
- **Solo el signo.** Para k par, p·N = pᵏ + ε·(p − 1)·p^(k/2) con ε = +1
  exacto (p = 31, k = 2…8), contando N con un programa dinámico independiente
  que no usa sumas exponenciales.
- **Cajas.** Contando soluciones en [0, L)ᵏ, el error obedece la cota de la
  cadena \|p·N − Lᵏ\| ≤ (p − 1)·p^((k−1)/2)·L en todos los casos probados. La
  cota gana desde L > p^(½ + 1/(k−1)): **el exceso sobre ½ es uno sobre los
  eslabones**, así que el ½ de Riemann aparece al final de una cadena larga.
  En p = 1009 el error relativo medido baja con L y con k (por ejemplo, L =
  128: 6,9 con k = 3 y 1,6 × 10⁻⁴ con k = 6), con la misma escalera par/impar.

**Lectura honesta.** Todo esto es clásico: sumas de Gauss de formas
cuadráticas. Lo propio es la lectura: la serie como producto de matrices, el
paralelo como control, y el exponente ½ + 1/(k − 1) como la forma en que la
cadena se acerca a la recta crítica. En el caso real el largo de la cadena
está atado a X (√X lifts), y ahí está todo el trabajo que este juguete no hace.

**Un error del Doc, anotado.** El primer test del umbral pedía 0,5 ± 10⁻³ en
k = 1001 y falló: el valor exacto es 0,5 + 1/1000. El test ahora verifica la
fórmula exacta ½ + 1/(k − 1).

**Reproducir:** `go run ./cmd/tejido` (el piso 4 tarda alrededor de un minuto:
el conteo en cajas es un programa dinámico de costo k·L²·p).

---

## H3 — El organismo: la dimensión no se declara, se mide

**La idea del capitán.** Dimensiones agrupadas en un organismo tridimensional
(el cardumen de Razar, Janax, `documentacion/so/ideas.md`, 2026-11-03) que crea
puentes entre direcciones doblándolas, con capas superpuestas que no se tocan.
Y para decidir dónde se dobla, su diagrama de Venn de Janax (`so/venn.inc`):
dos conjuntos, una palabra con regiones, criterio, orden y cantidad.

**A qué se parece en el oficio.** Dimensión espectral (la usa la gravedad
cuántica: Ambjørn, Jurkiewicz y Loll, 2005); redes de mundo pequeño (Watts y
Strogatz, 1998); dimensiones compactas de Kaluza-Klein; capas que comparten
coordenadas sin interactuar. Lo propio: la palabra Venn como el lenguaje que
decide qué pares superpuestos se vuelven puente.

**El instrumento.** Un caminante perezoso (se queda con probabilidad ½) suelta
desde un lugar; la probabilidad de volver cae como t^(−d/2), así que
d_s = −2·dlog P/dlog t. Se resta el equilibrio para que el tamaño finito no
mienta. Juez: en toros chicos de dimensión 1, 2 y 3 la simulación coincide con
la fórmula exacta de autovalores a 10⁻¹².

**Mediciones** (`go run ./cmd/tejido`):

- **La regla:** recta, plano y espacio dan 1,009, 2,011 y 3,090.
- **Kaluza-Klein:** un cubo de 41 con un anillo de 6 capas en cada lugar.
  Dimensión según la escala: [2,4] 2,66 · [4,10] 3,83 · [10,20] 4,28 ·
  [20,40] 3,98 · [40,80] 3,41 · [80,150] 3,09 · [150,300] 3,11. **De cerca se
  ve la cuarta dirección; de lejos desaparece.** La primera ventana está
  dominada por la discreción de la red, y el pico de 4,28 es el sobretiro de la
  transición, cuando el anillo se llena.
- **Doblar con puentes al azar** (cubo de 31, 29.791 lugares, dimensión en
  [20,40]): 0 puentes 3,06 · 744 3,23 · 1.489 3,36 · 2.979 3,67 · 5.958 4,24 ·
  29.791 8,24. Cuantos más pliegues, más dimensiones aparentes: con un puente
  por lugar el organismo ya parece de 8.
- **Superpuestas sin tocarse:** con la palabra Venn sin la región común, la
  fuga a la otra capa en 50 pasos es **0 exacto**.
- **La palabra decide la geometría:** los mismos 30 puentes, fuga a la otra
  capa en 10 pasos:

| criterio | desde el centro | desde lejos |
|---|---|---|
| cercanía al centro | 0,342 | **0 exacto** |
| disperso | 0,030 | 0,147 |

Con los puentes juntos en el centro, desde lejos no se cruza en 10 pasos: el
puente está fuera del alcance del caminante, como fuera de un cono de luz.

**Dos predicciones que fallaron, anotadas.**
1. Kaluza-Klein con un anillo de 12 sobre un cubo de 31 dio 3,76 a escala
   larga, no 3. La ventana [120, 240] caía dentro del tiempo de llenado del
   propio anillo, τ = M²/(π²σ²) ≈ 117 pasos. Se corrigió con la fórmula (anillo
   de 6, τ ≈ 29; cubo de 41, saturación ≈ 1.360), no tanteando.
2. Los puentes iban a subir la dimensión «al menos +1» con n/20 puentes:
   número puesto a ojo, y midió +0,30. Ahora se pre-registra solo la dirección
   (más puentes, más dimensión) y la tabla dice cuánto.

**Lectura honesta.** Nada de esto es una dimensión física nueva: es la
dimensión que percibe un caminante en un grafo. Lo que muestra es que, en el
organismo del capitán, **la dimensión depende de la escala y de los pliegues**,
y que la palabra Venn es un lenguaje suficiente para decidir dónde se dobla.

**Reproducir:** `go run ./cmd/tejido` (el piso 5 tarda unos segundos).

---

## H4 — El murciélago: el mapa de los pliegues, oído por eco

**La idea del capitán.** Su murciélago de los números primos (Diosyunalma,
Hallazgo 157) oye el espectro de zeta y reconstruye los primos sin mirar la
recta. Ahora, con los pisos armados, el murciélago vuela dentro del organismo
del piso 5 y traza el mapa de lo que ve, solo por eco.

**A qué se parece en el oficio.** «¿Se puede oír la forma de un tambor?» (Kac,
1966); sonar y multilateración; tomografía por tiempos de arribo.

**El eco exacto.** El clic es un caminante perezoso nacido en el murciélago.
El murciélago compara lo que vuelve en el organismo con pliegues contra su
propio silencio (el mismo cuerpo sin pliegues). El caminante avanza un salto
por paso, y un pliegue cambia la caminata donde la masa **sale** del sitio
plegado, o sea en sus vecinos, un salto más cerca. Por eso el primer eco no
nulo llega en exactamente **t = 2·máx(d, 1)**, con d los saltos al pliegue más
cercano. Antes de eso, las dos cuentas hacen las mismas operaciones de punto
flotante y la diferencia es cero exacto.

- **Veredicto:** la ley se cumplió en los 343 lugares de un organismo de 7³,
  sin una excepción.
- **Un error del Doc, anotado.** La predicción original era 2d + 1. Se corrigió
  antes de correr, al ver que el cambio nace en los vecinos del pliegue; por
  la misma razón d = 0 y d = 1 suenan igual, y esa ambigüedad la resuelve la
  forma del cono en el mapa.

**El mapa.** Escuchando desde cada lugar de una rebanada, cada pliegue a
altura h dibuja un cono de distancias con el pie en su columna. La forma del
pie dice la altura: una cruz de cinco unos es un pliegue en la rebanada; un uno
solo, a altura 1; un mínimo h ≥ 2, a altura h, y un eco extra desde arriba
decide si es arriba o abajo.

- **Desde una sola altura (z = 7): 6 de 12 pliegues, cero falsos.** Falló la
  predicción pre-registrada (12 de 12). Los seis que faltaban estaban lejos de
  la rebanada, y en su columna otro pliegue más cercano contestaba primero: un
  **eclipse**. Desde un solo lugar cada eco cuenta solo lo más cercano.
- **La regla general, no un parche: el murciélago vuela.** Escuchando desde
  tres alturas (z = 2, 7, 12) y juntando lo visto: **12 de 12, en el lugar
  exacto, cero falsos**, con 691 ecos para un cuerpo de 3.375 lugares.

La lámina está en [mapa-murcielago.svg](mapa-murcielago.svg): las tres
rebanadas escuchadas, cada pliegue real como un anillo con su altura y cada
pliegue hallado como un punto.

**Lectura honesta.** El murciélago necesita su silencio de referencia (el
cuerpo sin pliegues) para saber qué es eco: en el mundo real eso equivale a
conocer el organismo de base y buscar solo lo que cambió. Lo que muestra el
experimento es que, con esa referencia, la geometría escondida se reconstruye
exacta y barata, y que la sombra de un pliegue cercano se vence cambiando de
punto de vista, no afinando el instrumento.

**Reproducir:** `go run ./cmd/tejido` (escribe la lámina en `docs/`).
