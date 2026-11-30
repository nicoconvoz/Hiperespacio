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
