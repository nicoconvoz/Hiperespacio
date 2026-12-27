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

**Corrección (2026-12-22):** el 0,147 no mide «desde lejos». La palabra dispersa
elige siempre el lugar 0, que es donde nacía ese caminante: nacía sobre un
puente. Con 1.000 sorteos de 30 lugares la fuga típica es 0,001 [0,000 a 0,031],
y la media de la palabra sobre todos los nacimientos es 0,006 (`cmd/aurea`). El
0 exacto de la primera fila no cambia.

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
  exacto, cero falsos**, con 691 ecos para un cuerpo de 3.375 lugares. (H10 mide todas las parejas y ternas de alturas; H11, mapas al azar, y corrige el eco que decide arriba o abajo.)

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

---

## H5 — El nudo y la membrana: donde se comprime nacen direcciones, y lo que choca se va a otro plano

**Las ideas del capitán.** «Donde se comprime se genera dirección nueva y
espacio nuevo, que explica a dónde se va la masa, pero en otro plano.» Y: «la
membrana de un agujero negro es una mezcla de campos, como el escudo de una
nave». Sin descartar nada: se buscó el marco donde las dos se miden.

**A qué se parece en el oficio.** El paradigma de la membrana (Thorne, Price y
Macdonald, 1986: el horizonte se comporta como una membrana conductora de
377 Ω); universos hijos tras el colapso (Smolin, 1992; Popławski, 2010).
Nada de eso se prueba acá: es el marco.

**El nudo** (cubo de 21, enlaces al azar apretados en una bola de radio 3;
dimensión local en la ventana [3, 8], según la distancia d al centro):

| enlaces | d = 0 | d = 2 | d = 4 | d = 6 | d = 10 |
|---|---|---|---|---|---|
| 0 | 2,89 | 2,89 | 2,89 | 2,89 | 2,89 |
| 100 | 3,33 | 3,55 | 2,98 | 2,89 | 2,89 |
| 300 | 3,80 | 3,87 | 3,12 | 2,89 | 2,89 |
| 600 | 4,12 | 4,13 | 3,16 | 2,89 | 2,89 |

**Donde se comprime aparecen direcciones**, y lejos del nudo no cambia nada.
(En esta ventana corta la red de base da 2,89 y no 3: es la discreción de la
red a pocos pasos, la misma en todas las filas.)

**La membrana:** una cáscara de 146 pliegues hacia la capa B en radio 6,
elegida por la palabra Venn con un rango (`Desde = Hasta = 6`, un «select
where» de Codd). Caminante nacido a distancia 9:

| pasos | adentro, sin membrana | adentro, con membrana | en la capa B | control: 146 pliegues dispersos, adentro / en B |
|---|---|---|---|---|
| 20 | 3,41e-3 | 2,72e-3 | 4,48e-3 | 3,37e-3 / 1,14e-3 |
| 60 | 1,76e-2 | 1,25e-2 | 2,76e-2 | 1,67e-2 / 1,67e-2 |
| 200 | 3,17e-2 | 1,95e-2 | 1,02e-1 | 2,71e-2 / 1,02e-1 |

- **La membrana escuda:** a 200 pasos llega un 38 % menos al interior.
- **Lo que no entra no se destruye: se fue a otro plano.** La masa total es
  1 exacto a doce decimales.
- **El control dice que importa la forma, no la cantidad:** los mismos 146
  pliegues dispersos mandan a la capa B lo mismo a la larga, pero escudan solo
  un 15 %. La cáscara intercepta justo en el borde.
- **Corrección (2026-12-22):** «lo mismo a la larga» era casualidad de la
  palabra. Contra 200 sorteos de 146 lugares, lo que llega a B a los 200 pasos
  es 0,147 [0,113 a 0,257], no 0,102. El escudo sí se sostiene: adentro queda
  2,70e-2 [2,38e-2 a 2,84e-2], contra 1,95e-2 con la cáscara (`cmd/aurea`).
- **Lo honesto:** el escudo es parcial, no una pared. Un caminante que choca
  la cáscara cruza a B con probabilidad 1/14 por paso, y puede volver.

---

## H6 — El vórtice del Siete: se entra desde la tercera dimensión

**La idea del capitán.** «El vórtice que necesitamos está en el piso 7: mi
teorema del Siete.» Y: «necesitamos entrar a él desde la tercera dimensión».

**El marco.** El teorema del Siete (Diosyunalma, F422): en base b, duplicar
camina el reloj r → 2r módulo b − 1; en base 10 las unidades giran en un solo
anillo 1 → 2 → 4 → 8 → 7 → 5 → 1, la cárcel {3, 6, 9} nunca entra, y abrir en
ramas es la única puerta. Leído como topología, eso es un vórtice: cada lugar
de un cubo tridimensional lleva el reloj como fibra escondida, y cruzar un
corte que sale del núcleo duplica el reloj. Es un campo de gauge discreto con
el grupo del reloj; dar una vuelta es la holonomía.

**Mediciones** (`go run ./cmd/tejido -piso 8`, cubo de 15):

- **Holonomía:** una vuelta alrededor del núcleo lleva el reloj de 1 a **2**;
  alrededor del antivórtice, a **5** (el inverso de 2 módulo 9); alrededor de
  los dos o de ninguno, a **1**. Vueltas sucesivas alrededor del núcleo:
  **1 → 2 → 4 → 8 → 7 → 5 → 1**, el reloj del Siete dibujado por el espacio.
- **Un vórtice viene con su antivórtice.** En un espacio cerrado el corte tiene
  dos puntas: la entrada y la salida. Son los dos lentes del capitán.
- **Se oye sin tocarlo (Aharonov-Bohm):** desde (3, 7, 7) el lazo más corto
  alrededor de un vórtice mide 10 pasos. La masa que vuelve al murciélago con
  el reloj corrido es **cero exacto** en t = 7, 8 y 9, y aparece en t = 10
  (1,3e-10). Localmente nada está torcido: la torsión existe solo alrededor.
- **Entrar desde la tercera dimensión:** nacido en la cárcel (3) a 5 saltos
  del ojo, el anillo tiene **cero exacto** hasta el paso 4 y recibe masa en el
  paso 5, justo al llegar. La puerta es de un solo sentido: la cárcel nunca
  crece. A 200 pasos ya entró el 23 %. Masa total: 1 exacto.
- **La base decide cuántos vórtices hay** (órbitas de r → 2r en las unidades):
  un vórtice en las bases 4, 6, 10, 12, 14 y 20; dos en las bases 8, 16, 18 y
  22. **Coincide exactamente con la lista del «reloj completo» del teorema del
  Siete en Diosyunalma**, medida allá jugando la regla con cifras: dos
  instrumentos distintos, la misma lista.

**Lectura honesta.** El Siete es aritmética módulo 9, demostrada. Lo nuevo es
leerlo como la topología de un vórtice y construirlo: un remolino que no se
ve de cerca, que se oye desde lejos, con una puerta de un solo sentido desde
la tercera dimensión, y cuya cantidad de remolinos la decide la base.

**Reproducir:** `go run ./cmd/tejido -piso 7` y `go run ./cmd/tejido -piso 8`.

---

## H7 — El circuito del Siete: qué nace, de qué color y con qué forma

**La idea del capitán.** «¿Cómo podemos crear un circuito que genere el
vórtice? Simulá todo, lo más exacto que puedas, y veamos qué nace, qué color y
qué forma hay en él.»

**El circuito.** Una red LC real: un plano periódico de cruces unidos por
cables de 9 hilos (las caras del reloj del Siete). Cada tramo de hilo es una
bobina L₀ = 10 µH y cada punta un capacitor C₀ = 1 nF a tierra; la frecuencia
natural es 1/(2π√(L₀C₀)) = 1,5915 MHz. Sobre el corte el cable va cruzado: el
hilo r entra al hilo 2r. Nada más está torcido. Circuito ideal, sin pérdidas,
en el plano (en 3D la dirección del núcleo solo suma un término separado).

**La sorpresa de la matemática.** Como el corte solo permuta hilos, el
circuito se desarma **exacto** en 9 circuitos simples: el plano atravesado por
un flujo de Aharonov-Bohm de 0, 1/6, 2/6, 3/6, 4/6 y 5/6 de vuelta (el anillo
1-2-4-8-7-5), 0 y ½ (la cárcel 3-6) y 0 (el 9). **El vórtice del Siete son
seis vórtices superpuestos.**

**Controles, todos cumplidos:**
- El espectro del circuito entero y la unión de los 9 sectores coinciden
  **valor por valor** a 10⁻⁹: dos caminos independientes.
- El flujo **corre las frecuencias** aunque ningún tramo esté torcido, y el
  flujo k/6 suena idéntico a (6 − k)/6 (inversión del tiempo).
- **Solo importa la topología:** mover el corte por otro camino con las mismas
  puntas deja todas las frecuencias iguales.
- En el tiempo, la energía se conserva (integrador simpléctico) y **la suma de
  los 9 hilos repite exacto al circuito sin vórtice**: es su sombra plana.

**Lo que nació, 1 — un tono mínimo.** Sin vórtice, el circuito tiene una
resonancia en 0 (una carga pareja que no oscila). Con flujo, **ese piso se
levanta**: la frecuencia más baja pasa a 0,083 MHz (flujo 1/6), 0,150 (2/6) y
0,182 (½). El vórtice le impone al circuito una nota mínima: no deja que la
carga se reparta pareja alrededor suyo. Y el cuádruple 0,4155 MHz del plano se
abre en cuatro rayas distintas. (Es independiente de dónde esté el conector.)

**Lo que nació, 2 — el color, en el orden del reloj.** Un pulso en el hilo 1
a la izquierda del núcleo. Fracción de la energía por cara:

| tiempo | 1 | 2 | 4 | 8 | 7 | 5 | cárcel |
|---|---|---|---|---|---|---|---|
| 10 | 0,996 | 0,002 | 0 | 0 | 0 | 0,002 | 0 exacto |
| 45 | 0,954 | 0,026 | 0,0001 | 0 | 0 | 0,021 | 0 exacto |
| 70 | 0,677 | 0,163 | 0,002 | 0 | 0,002 | 0,156 | 0 exacto |
| 120 | 0,486 | 0,222 | 0,038 | 0,001 | 0,037 | 0,215 | 0 exacto |

Las caras se encienden **por distancia en el reloj**: primero el 1; después el
2 y el 5 (una vuelta en cada sentido); después el 4 y el 7; al final el 8. La
cárcel queda en cero exacto: la puerta desde el anillo no existe.

**Lo que nació, 3 — la forma.** En la lámina
([circuito-color.png](circuito-color.png)), cada punto lleva el color del hilo
que más energía tiene (1 rojo, 2 amarillo, 4 verde, 8 celeste, 7 azul,
5 magenta). Un anillo rojo se expande; al rozar el núcleo nacen bordes
amarillos arriba del corte y magenta abajo; a t = 70 **el vórtice parte el
espacio en dos lóbulos de color**, amarillo arriba y magenta abajo; a t = 120
aparecen islas verdes y azules, la segunda vuelta del reloj.

**Lo honesto sobre el color.** Qué color tiene cada punto depende de dónde
está soldado el conector cruzado: moverlo cambia los lóbulos de lugar (es la
libertad de gauge). Lo que no depende de eso es el espectro, el tono mínimo,
el orden en que se encienden las caras y que una vuelta lleve el 1 al 2. En un
circuito de verdad, con el conector en un lugar fijo, los colores sí se
pueden medir hilo por hilo.

**El sonido.** Tres segundos de lo que oye un punto del hilo 1, con vórtice
([sonido-con-vortice.wav](sonido-con-vortice.wav)) y sin vórtice
([sonido-sin-vortice.wav](sonido-sin-vortice.wav)). Escala: 1 unidad de tiempo
del circuito = 1 ms, así la banda del circuito cae debajo de 450 Hz. Solo se
aplicó un fundido de 30 ms en los bordes para evitar el chasquido.

**Reproducir:** `go run ./cmd/tejido -piso 9` (unos 35 segundos; escribe las
láminas y los sonidos en `docs/`).

### H7, segunda parte — multicolor, con blanco: el vórtice iguala el reloj

**El pedido del capitán.** «Tratá de que sea multicolor, con mayor cantidad de
blanco.»

**La pintura nueva.** La rueda de colores es el reloj del Siete (cara j de
1-2-4-8-7-5 a 60·j grados). Cada punto se pinta con **todas** sus caras a la
vez: cada una tira con su energía y el color es su media circular. Una sola
cara da un color puro; las caras mezcladas parejo se compensan y dan
**blanco**. La lámina ([circuito-color.png](circuito-color.png)) ahora tiene
nueve tiempos, hasta t = 450.

**Lo que mostró.** A tiempos largos la energía queda repartida casi exacto en
sextos entre las seis caras:

| tiempo | 1 | 2 | 4 | 8 | 7 | 5 |
|---|---|---|---|---|---|---|
| 200 | 0,307 | 0,189 | 0,128 | 0,059 | 0,127 | 0,191 |
| 300 | 0,195 | 0,165 | 0,149 | 0,165 | 0,151 | 0,176 |
| 450 | 0,157 | 0,162 | 0,170 | 0,167 | 0,174 | 0,170 |

(1/6 = 0,167.) **El vórtice iguala el reloj:** con tiempo, ninguna cara manda.
La pureza media del color baja de 0,997 (t = 10) a 0,354 (t = 450), y los
lugares casi blancos pasan de 0 % a 32 %. La última fila de la lámina es un
ópalo: multicolor, salpicado de blanco.

**Lo que es físico y lo que no.** Mover el conector solo gira la rueda en la
zona entre el conector viejo y el nuevo, así que el tono cambia pero la pureza
no. **Con un error del Doc, anotado:** la primera prueba falló porque el pulso
gaussiano tenía una cola que entraba a esa zona, y ahí «hilo 1» era
físicamente otro hilo en cada circuito. La afirmación correcta es más chica:
**el blanco no depende de dónde se suelde el conector, siempre que el conector
no pase por donde se inyecta la señal.** Con un pulso recortado lejos de la
zona, la pureza coincide punto por punto a 10⁻⁹, y el control confirma que
los hilos sí eran distintos.

**El sonido del reloj igualándose** ([sonido-reloj.wav](sonido-reloj.wav)).
Una nota por cara (1 Do, 2 Re, 4 Mi, 8 Sol, 7 La, 5 Do agudo; las notas son
elección de gusto, no medición), cada una con amplitud igual a la raíz de la
fracción de energía medida en su cara, de t = 0 a t = 450 comprimido en 9
segundos. Se oye una nota sola, después Re y Do agudo, después Mi y La, al
final Sol, y termina en un acorde parejo. Es una sonificación de los datos
medidos, no el voltaje del circuito.

---

## H8 — La placa real y la nube de Gotching: el vórtice, visible

**Los pedidos del capitán.** «Quiero ver la simulación como se vería en la vida
real: volvelo real.» Y: «que entre en mi sistema nube de Gotching y se
materialice en partículas».

**La placa** ([placa-vortice.gif](placa-vortice.gif), fotos fijas
[t = 72](placa-t072.png) y [t = 450](placa-t450.png)). Es lo que se vería si el
circuito del piso 9 se armara con un LED RGB en cada uno de sus 48 × 48 cruces:
el color de cada LED es la mezcla de las caras del reloj en sus nueve hilos, y
su brillo sigue la energía que pasa por ahí. La imagen imita una cámara: cada
LED es un disco con halo, la luz se suma, y los muy encendidos se saturan a
blanco, como en cualquier foto de LEDs. Se ven la plaqueta, las pistas de cobre
y el conector cruzado.

- A t = 72 la placa muestra el lóbulo amarillo arriba del conector y el
  magenta abajo; a t = 450, el ópalo: LEDs de todos los colores del reloj, muchos
  casi blancos.
- **Lo honesto sobre la escala:** el circuito real (10 µH, 1 nF) oscila cerca de
  un megahertz y el ojo vería un brillo quieto. La animación es una **cámara
  lenta estroboscópica**, un cuadro cada 6 unidades de tiempo del circuito. La
  exposición es automática cuadro a cuadro, como la de un teléfono: muestra
  dónde está la energía relativa al cruce más brillante de cada instante.

**La nube** ([docs/nubes/](nubes/)). El mismo campo, escrito como nube de
partículas `.nube` versión 3, el formato de Gotching que también es la pantalla
de Janax. El escritor (`tejido/nube.go`) sigue al exportador de Gotching
(`herramientas/bichos/cmd/exportarnube`) en cada detalle: partículas en el
centro exacto de su celda contadas en medios pasos, cuatro niveles que
duplican el paso y promedian el color, y huesos calibrados como en `calibrar`
y `territorio` (brazo, alcance, territorio y masa). El vórtice cuelga de siete
huesos: una raíz corta en el núcleo y seis brazos a 60°, uno por cara del
reloj. El conector se dibuja como un trazo de partículas blancas y el núcleo
como un anillo (una curva) de partículas, a la manera de los vectores de
partículas de Janax.

- **Controles.** Un lector independiente escrito desde `NubeViva.cs` lee de
  vuelta cada partícula en su celda exacta con su color exacto, cada campo de
  cada hueso, y ningún byte sobrante; los niveles duplican el paso y
  promedian; las masas de los huesos suman las partículas del nivel fino. Y el
  lector de Janax (`razar/cuerpo/ver_pantalla.py`), que no comparte código con
  el escritor, abre las dos nubes: 192 × 192 celdas, 36.864 partículas, 7
  huesos, 4 niveles.
- **Un error del Doc, anotado.** La primera prueba de niveles suponía que el
  primer bloque grueso junta las columnas 0 y 1. Gotching corta los bloques sobre
  la X centrada, y con 6 columnas la columna 0 y la 1 caen en bloques distintos:
  el escritor estaba bien y la prueba mal. Ahora la prueba calcula el bloque con
  la misma regla.
- **Lo que no se probó:** que el vórtice gire dentro del juego. Gotching anima
  los huesos según su propia lógica (pensada para la marcha de los bichos); la
  nube es válida byte por byte, pero no se cargó todavía en Godot.

**Reproducir:** `go run ./cmd/tejido -piso 10` (alrededor de un minuto).

### H8, segunda parte — La nube real: el circuito y las partículas, una sola cosa

**El pedido del capitán.** «Mi sistema de partículas no necesita LED: la figura
se forma sola en el espacio. Es como darle olor al gas: esto es darle color al
vórtice y saber cómo usarlo. Unificá el circuito con la nube de partículas
real.»

**A qué se parece en el oficio.** Los trazadores: el humo en un túnel de
viento, la tinta en el agua, el odorante del gas natural. Son partículas que
no cambian el flujo pero lo hacen visible.

**La unificación** (`tejido/trazadores.go`). Cada partícula vive en un nodo del
circuito (un hilo de un cruce) y su color es su hilo. Se mueve solo por el flujo
de energía del propio circuito, y cambia de hilo solo donde el cable está
cruzado. Energía por nodo y flujo por cable:

    e_i  = W_i²/2 + (1/4) Σ_j (V_j − V_i)²
    J_ij = −(V_j − V_i)(W_i + W_j)/2,        de_i/dt = −Σ_j J_ij

Una partícula sale de su nodo en un paso dt con probabilidad
min(1, dt·Σ_j máx(J_ij, 0)/e_i) y va a j en proporción a máx(J_ij, 0). Su
densidad cumple entonces la misma ecuación que la energía: partículas nacidas
en proporción a la energía la siguen.

**Controles, pre-registrados y cumplidos:**
- El balance de energía nodo por nodo se verifica por diferencias finitas.
- **Los trazadores siguen a la energía:** a t = 80 la distancia de variación
  total entre su densidad y la energía es 0,054, del orden del ruido de 40.000
  partículas; por hilo, 0,256 contra 0,270 (hilo 1) y 0,272 contra 0,268
  (hilo 2).
- **El control al azar falla, como debe:** partículas que saltan a un vecino sin
  mirar el flujo quedan a 0,209.
- **Cambian de color solo en el conector**, y exactamente r → 2r (o r → 5r hacia
  atrás): verificado en cada salto de 5.000 trazadores durante 400 pasos.

**Lo que se ve** ([nube-real.gif](nube-real.gif), [t = 72](nube-real-t072.png),
[t = 450](nube-real-t450.png)): 60.000 partículas, cada una de su color puro.
A t = 72 la onda roja en cruz y, a los lados del conector, el lóbulo amarillo y
el magenta, hechos de partículas que el cable cambió de hilo. A t = 450, confeti
de los seis colores; el blanco aparece solo donde se juntan partículas de
muchos colores, como la luz. Al final, las partículas quedan repartidas entre
las caras como la energía: 0,148 a 0,180 (un sexto es 0,167).

**La nube para Gotching y Janax** (`docs/nubes/nube-real-t072.nube` y
`nube-real-t450.nube`): cada celda fina toma el color medio de los trazadores
que caen en ella. El lector de Janax la abre: 192 × 192 celdas, 25.166
partículas, 7 huesos, 4 niveles.

**Lo honesto.** Las partículas son trazadores: hacen visible el flujo, no lo
cambian. El salto es estocástico con un paso finito de tiempo; la distancia a la
energía crece de 0,054 (t = 80) a 0,079 (t = 450) a medida que la energía se
reparte por más nodos y el ruido de muestreo pesa más.

---

## H9 — La brújula hiperespacial: la melodía que lleva a cada hoja

**La idea del capitán.** «Hay algo escondido: es una melodía. La melodía de
los colores hace que los pasos lleguen a lugares inexplorados. Creamos una
brújula hiperespacial.»

**El marco.** Los 9 hilos del circuito son 9 hojas del mismo plano,
superpuestas sin tocarse: mismo lugar, distinto hilo. Rodear un vórtice te
lleva a otra hoja. Con un solo vórtice solo importa cuántas vueltas; con dos
vórtices cuyos giros no conmutan, **importa el orden**, y la secuencia de
vueltas (la melodía) decide a qué hoja llegás. En el oficio, la melodía es una
palabra del grupo de holonomía, y las hojas son las capas de un espacio
recubridor.

**Los dos vórtices** (`tejido/brujula.go`): A, el Siete (r → 2r mod 9), y B
(r → r + 1 mod 9). Los cortes salen de cada núcleo hacia lados opuestos, para
que no se pisen.

**Veredictos pre-registrados, todos cumplidos:**
- **El orden importa:** A y después B lleva el 1 al 3; B y después A, al 4.
- **La melodía es la geometría:** tocar las letras en el álgebra da lo mismo que
  llevar el reloj por lazos reales de la red que rodean cada núcleo (siete
  palabras probadas, con vueltas en los dos sentidos).
- **Se abren los lugares inexplorados:** solo con el Siete se alcanzan las 6
  hojas del anillo; con los dos vórtices, las 9, la cárcel incluida, sin ramas. (Corregido en H10: B solo ya alcanza las 9; combinar acorta el camino.)
  Los dos giros generan 54 movimientos: el grupo afín de Z/9 (9 traslaciones
  por 6 unidades).
- **La brújula:** para cada hoja de destino devuelve la melodía más corta, y se
  comprobó que ninguna más corta llega.
- **El control con partículas reales:** caminantes nacidos en el hilo 1 sobre el
  plano de 9 hilos. Solo con el Siete, los hilos de la cárcel tienen masa
  **cero exacto**; con los dos vórtices, reciben masa.

**La tabla de la brújula** (desde la hoja 1; A y B rodean en sentido
antihorario, a y b al revés):

| destino | melodía | camino |
|---|---|---|
| 2 | A | 1 → 2 |
| 3 | AB | 1 → 2 → 3 |
| 4 | AA | 1 → 2 → 4 |
| 5 | a | 1 → 5 |
| 6 | aB | 1 → 5 → 6 |
| 7 | aa | 1 → 5 → 7 |
| 8 | bb | 1 → 9 → 8 |
| 9 | b | 1 → 9 |

Las hojas 3, 6 y 9, la cárcel que con el Siete solo era inalcanzable, tienen
ahora su camino. Cada destino tiene su canción
([sonido-brujula.wav](sonido-brujula.wav): una nota por hoja del camino; las
notas son elección de gusto) y el mapa está en la rosa de los vientos
([brujula.svg](brujula.svg)).

**Lo honesto.** Las «hojas» son capas internas del circuito (qué hilo), no
lugares nuevos del espacio físico: la brújula dice cómo llegar a otra capa
desde el mismo punto. Es la primera vez en el laboratorio que el orden de las
vueltas cambia el destino.

**Reproducir:** `go run ./cmd/tejido -piso 11` (un segundo).

---

## H10 — La revisión de Yui: desde dónde escuchar y cuánto acorta el Siete

**Autoría.** Yui (Codex, un asistente de inteligencia artificial) revisó H4 y H9 el 22 de diciembre de 2026; el diseño, el
programa y los dos textos que siguen son suyos. El Doc volvió a correr su
programa, obtuvo las cuatro tablas idénticas y contrastó las distancias de la
brújula con un cálculo aparte. Son análisis posteriores a los ensayos
originales, no predicciones pre-registradas.

**Qué corrige.** A H9 le faltaba el control con B solo. Que se alcancen las 9
hojas no se debe a combinar los dos vórtices: B solo alcanza. Lo que agrega
el Siete es acortar el camino.

### H4 · Barrido de alturas y costo de escucha

Ampliación exploratoria posterior al ensayo original. En el mismo toro de lado 15 con doce pliegues dispersos, se evaluaron las 15 alturas y todas las uniones de dos y tres vistas. **Ninguna vista aislada bastó, 22 de 105 parejas y 261 de 455 ternas recuperaron los doce sitios exactos.** Ninguna vista introdujo falsos positivos. Las cinco ternas equidistantes tuvieron éxito. En 30 de las 261 ternas completas, entre ellas (2, 7, 12), quitar cualquiera de las vistas dejó pliegues sin detectar. En cambio, la pareja (5, 12) resolvió el mismo mapa en 460 escuchas frente a las 691 del ejemplo original. Se eligió después de examinar todo el mapa. Queda por comprobar qué estrategia sirve en otras distribuciones de pliegues.

### H9 · Cobertura y costo de navegación

Control exploratorio con B solo. Desde la hoja 1, A y su inversa alcanzan seis hojas. B y su inversa ya alcanzan las nueve porque B avanza una posición módulo 9. **La ventaja de combinar A y B se ve en las distancias.** Al contar una vuelta por letra, el destino más lejano desde la hoja 1 pasa de cuatro vueltas a dos. Entre los 72 pares ordenados de hojas distintas, la suma de distancias mínimas baja de 180 a 122 vueltas (32,2 % menos) y el máximo global baja de cuatro a tres. Se verificaron los recorridos en la red. Estas cifras miden vueltas, sin asignarles un costo físico.

**Reproducir:** `go run ./cmd/revision carpeta_nueva` (unos 20 segundos; la
carpeta de salida no debe existir).

---

## H11 — El plan de vuelo: ¿sirven las alturas equidistantes en mapas desconocidos?

**La pregunta.** En H10 las cinco ternas de alturas equidistantes acertaron
todo, pero en un solo mapa. ¿Es una regla o fue suerte del mapa?

**Predicciones, escritas antes de correr** (cubo de 15, 12 pliegues sorteados
al azar, 10.000 mapas). Salen de la ley del eco: un pliegue a altura h se
pierde desde una rebanada cuando otro cae a h + 1 saltos o menos de su
columna. Tratando las tres vistas como independientes:

1. Las equidistantes **no** son una regla segura: mapa exacto en cerca del
   62 % de los casos. Se da por fallada fuera del intervalo de 50 a 72 %.
2. Le ganan al promedio de las 455 ternas por 10 puntos o más.
3. Aparecen pliegues falsos en algunos mapas: el eco extra que decide arriba o
   abajo puede contestarlo un tercer pliegue. El «cero falsos» de H4 no es una
   garantía.

**El instrumento.** Sortear miles de mapas con el caminante es demasiado
lento, así que `EcolocarLey` usa la ley exacta del eco, máx(d, 1), y comparte
con el murciélago real todas las decisiones. En 57 mapas al azar los dos
dieron las mismas distancias, los mismos pliegues (falsos incluidos) y la
misma cantidad de ecos. Cada plan se promedia sobre todas sus alturas de
partida, y todos los planes ven los mismos mapas.

**El error que apareció, y es del Doc.** Había pliegues falsos, y **más
cuantos menos pliegues**: al revés de lo que daría una interferencia. El
murciélago decidía arriba o abajo escuchando en el lugar sospechado, a +h, y
esperaba un 1. Pero a distancia 0 y a distancia 1 el eco es el mismo, y en un
cubo de 15 las alturas +7 y −7 son vecinas: ahí contestaba siempre «arriba».
Un solo pliegue, sin nadie que moleste, quedaba mal ubicado. El mapa de H4 no
lo mostraba.

**La regla corregida.** Escuchar un paso hacia arriba y preguntar si el
pliegue se acercó: oye h − 1 si está arriba, y h o más si no. Para h ≥ 2 no
puede fallar: en un mínimo estricto todo pliegue fuera de la columna está a
h + 1 saltos o más del pie, y a h o más desde un paso arriba. Cuesta el mismo
eco. H4 (12 de 12, 691 ecos) y las cuatro tablas de H10 salen idénticos.

**Mapas exactos** (12 pliegues, 10.000 mapas; error estándar de 0,5 puntos o
menos):

| Plan | antes | corregido | pliegues hallados | ecos |
|---|---|---|---|---|
| 1 altura | 0,0 % | 0,0 % | 51,1 % | 230 |
| 2 a distancia 7 | 17,8 % | 19,5 % | 87,0 % | 461 |
| 3 pegadas | 0,1 % | 0,2 % | 64,0 % | 691 |
| 3 cualquiera (promedio de 455) | 21,3 % | 24,3 % | 85,9 % | 691 |
| **3 equidistantes** | 56,5 % | **64,0 %** | 95,9 % | 691 |
| 5 equidistantes | 71,5 % | 87,7 % | 98,6 % | 1.152 |
| las 15 | 52,7 % | 96,1 % | 100,0 % | 3.455 |

**Según cuántos pliegues haya** (mapas exactos, corregido):

| Pliegues | 2 a distancia 7 | 3 cualquiera | 3 equidistantes | 5 equidistantes | las 15 |
|---|---|---|---|---|---|
| 4 | 94,1 % | 88,1 % | 98,5 % | 99,3 % | 99,7 % |
| 8 | 58,8 % | 53,4 % | 87,2 % | 95,6 % | 98,3 % |
| 12 | 19,5 % | 24,3 % | 64,0 % | 87,7 % | 96,1 % |
| 16 | 2,8 % | 8,2 % | 35,6 % | 74,9 % | 92,4 % |
| 24 | 0,0 % | 0,5 % | 4,9 % | 43,8 % | 83,1 % |

**Veredictos.**
1. Cumplida: las equidistantes no son una regla segura. La predicción de papel
   era 62 %; se midió 56,5 % con el detector original y 64,0 % corregido.
2. Cumplida: le ganan al promedio de las ternas por 35 puntos (40 corregido),
   con los mismos ecos.
3. Cumplida, pero **por otra causa**: casi todos los falsos venían de la altura
   del medio, no de un tercer pliegue. Con 12 pliegues, por vista, bajaron de
   0,0450 a 0,0026.

**Qué queda.** Repartir las alturas conviene siempre; cuántas hacen falta
depende de cuán poblado esté el cuerpo. Los falsos que quedan son todos de
altura 1, donde el eco sigue confundiendo 0 con 1. No se probó que la terna
equidistante sea la mejor de todas, solo que le gana al promedio. Todo vale
para pliegues sorteados parejo en un cubo de 15.

**Reproducir:** `go run ./cmd/alturas` (algo más de un minuto).

## H12 — La intensidad del eco: el mapa exacto de cualquier cuerpo

**La pregunta.** En H11 el murciélago oía **cuándo** vuelve el eco, y ningún
plan de vuelo garantizaba el mapa. ¿Y si oye **cuánto** vuelve? La idea es de
Yui. Todo vale para un cubo cerrado de lado 5 o más, con la probabilidad de
retorno exacta. Este hallazgo no tuvo predicciones escritas de antemano: es una
regla con su demostración, y los números la verifican.

**Lo que se oye en 2 pasos.** Con m vecinos plegados, de los seis del cubo, el
caminante vuelve con probabilidad P₂:

- lugar sin pliegue: 7056 · P₂ = 2058 − 7m
- lugar con pliegue: 7056 · P₂ = 2052 − 6m

Las dos cuentas coinciden solo en m = 6, donde valen 2016. Una sola lectura
dice si hay pliegue, salvo que los seis vecinos estén plegados: ahí queda una
**duda**. Además no hace falta escuchar todo: 45 centros por altura (los que
cumplen x + 2y ≡ 0 mod 5) tocan a todos los demás.

**Las dudas se resuelven desde los dos lados.** La idea es de Nicolás Astorga.

1. **De afuera hacia adentro.** Los vecinos de una duda son todos pliegues, y
   cada uno dice cuántos pliegues tiene alrededor. Si se conocen sus otros
   cinco vecinos, la duda sale por resta, y puede destrabar a la siguiente.
2. **De adentro hacia afuera.** Si dos dudas se tocan, las dos son pliegues:
   cada una es vecina de la otra.

Mapas exactos de 300 al azar, cubo de 15 (3.375 lugares):

| Pliegues | dudas por mapa | solo afuera | solo adentro | los dos lados |
|---|---|---|---|---|
| 12 | 0 | 300 | 300 | **300** |
| 400 | 0 | 300 | 298 | **300** |
| 1.000 | 2 | 300 | 43 | **300** |
| 2.500 | 557 | 300 | 0 | **300** |
| 3.100 | 2.026 | 300 | 0 | **300** |
| 3.150 | 2.232 | 299 | 0 | **300** |
| 3.200 | 2.451 | 89 | 0 | **300** |
| 3.250 | 2.690 | 0 | 0 | **300** |
| 3.374 | 3.369 | 0 | 0 | **300** |
| 3.375 (lleno) | 3.375 | 0 | 300 | **300** |

**Donde no alcanza: los mapas gemelos.** Hay cuerpos distintos con el mismo P₂
en todos sus lugares. Un par de 3.300 pliegues: los vacíos van en
x + y + z ≡ 0 (mod 15) y en una sola de las tres clases de y + 2z (mod 3).
Ningún método que use solo P₂ puede separarlos. El murciélago deja 225 lugares
sin decidir y no inventa ninguno.

**Lo que une a los dos lados: un eco de 4 pasos.** Llega a los vecinos de los
vecinos y vuelve. Sean a los segundos vecinos vacíos en diagonal y b los que
están en línea recta. En unidades de 1/86436, sobre el mismo valor de base:

- la duda es un vacío: 7 · (4a + b)
- la duda es un pliegue: 288 + 6 · (4a + b)

Los seis vecinos ya dieron otra cuenta: los vacíos que ven suman 2a + b, más 6
si la duda es un vacío. Con a de 0 a 12 y b de 0 a 6 hay 250 pares de entornos,
uno con vacío y otro con pliegue, que dan la misma suma. **En los 250 el
pliegue suena más fuerte**, con una diferencia mínima de 276. Una duda se
decide siempre, sin importar qué tenga alrededor. Por eso el mapa es exacto
para **cualquier** distribución de pliegues.

**El regalo de Yui: la demostración sin enumerar.** Llegó después de publicar
la v1.5.0. Sean (a, b) los segundos vecinos vacíos si la duda es un vacío, y
(A, B) si es un pliegue. Que los seis vecinos den la misma suma significa
2A + B = 2a + b + 6. La diferencia entre el pliegue y el vacío es

Δ = 288 + 6 · (4A + B) − 7 · (4a + b) = 360 − 4a + 5b − 6B

y como a ≤ 12, b ≥ 0 y B ≤ 6, resulta Δ ≥ 360 − 48 − 36 = **276**. La cota se
alcanza en a = 12, b = 0, A = 12, B = 6: es el mínimo exacto, el mismo que dio
el recorrido de los 250 pares, que queda como control.

**Mapas armados para vencerlo.** Todos salieron exactos:

| Mapa | cuántos | ecos largos por mapa |
|---|---|---|
| los gemelos, sus tres clases | 3 | 225 |
| gemelos en todas las hojas | 1 | 1.125 |
| damero puro, lado 8 | 1 | 256 |
| damero con la otra mitad al azar, lado 6 | 1.200 | de 0 a 108 |
| damero con la mitad de la otra mitad, lado 14 | 10 | 1.254 |
| al azar, de vacío a lleno, lados 5, 6 y 7 | 4.500 | 0 |

**Adentro del Janax SO.** El mismo vuelo, escrito en Janax, corrió en el
sistema solo, sin nada más adentro: 40 millones de mapas al azar de 12
pliegues, **todos exactos y sin falsos**, en 74 segundos con cuatro remeros. La
gemela en Go, con los mismos sorteos, dio los mismos números dígito por dígito,
en esos 40 millones y en mapas de 12 a 3.375 pliegues. Con el motor Espejo del
Capitán y Yui, más registros y un control de memoria por grupo, Janax bajó
después a **41 segundos**, con los mismos resultados. La gemela tarda 18: en
cuenta pura Janax todavía va 2,3 veces más lento. La versión de Janax cuenta las
dudas, no las resuelve.

**Costo.** Con 12 pliegues, 732 escuchas por mapa contra 691 de las tres
alturas de H11, que acertaban el 64 %. Cuando el cuerpo está muy lleno, el
murciélago termina escuchando los 3.375 lugares.

**Qué no dice.** La garantía supone la probabilidad exacta. Estimarla contando
caminantes pediría del orden de 7 × 10⁸ por escucha, y con ruido no hay
garantía. Tampoco cubre lados menores de 5 ni otras formas de cuerpo.

**Reproducir:** `go run ./cmd/intensidad` (medio minuto) y `go test ./tejido`.
La gemela es `go run ./cmd/gemela 777000001 10000000 12 4`. La versión de Janax
está en `janax/`, y `janax/correr.sh` la arma y la corre si se tiene el Janax SO.

## La escalera áurea (idea del Capitán)

El Capitán preguntó si dentro del amontonamiento de puertas hay «infinitamente
la mitad de la mitad de la mitad», corto en tres dimensiones y gigante en otras.

- **Hay niveles dentro de niveles, con razón 0,618 y no 0,5.** Los saltos entre
  puertas vecinas son números de Fibonacci en los nueve tamaños probados. En el
  cuerpo de 21 se amontonan porque 987 = 47 × 21 (`janax/profundidad.py`).
- **Corto en 3D, largo en 1D:** 8,6 pasos contra 816 entre puertas vecinas.
  Hacia dimensiones más altas la distancia no crece.
- **La palabra de 32 bits se corta en el salto 10.946.** La palabra áurea exacta
  (`CritAureo`) no: seguida hasta el escalón 100.000, cuyo salto tiene 20.899
  cifras, el cociente entre escalones da ψ con las 40 cifras impresas.
- **Lo honesto:** ψ está en la palabra porque la elegimos así. La palabra áurea
  no evita el amontonamiento; en los cuerpos chicos elige las mismas puertas.

## El tercer vórtice, y lo que oye el murmullo (idea del Capitán)

El Capitán propuso que el ruido de la imagen podía ser objetos de la cuarta
dimensión, y pidió ver qué hay más allá en vez de dibujarlo.

- **Las motas eran redondeo.** Corriendo la mirada 0,05 de celda se explica el
  92,6 % y con 0,5 el 98,8 % (placebo: 26 % y 35 %).
- **El sonido evita tres lugares y se pusieron dos vórtices.** Un murmullo que se
  desparrama al azar vuelve menos a los dos núcleos de la brújula y a un tercero,
  en la costura (`janax/tercer_vortice.py`, `docs/tercer-vortice.png`).
- **El tercero tiene carácter propio.** Mezcla las hojas (9 8 3 5 6 2)(1 4)(7):
  no es el inverso de ninguno de los dos. Sigue al mover los otros dos.
- **Doce puertas y ninguna más.** En el espacio entero (21³ lugares, 9 hojas, 2
  lados) el murmullo encuentra a ciegas las doce y ningún otro hueco, en cinco
  plazos. Los vórtices no cambian cuánto pasa al otro lado (diferencia 1e-15).
  Una cuenta aparte, nudo por nudo, coincide a nueve cifras en tres lugares
  (`janax/escuchar_puertas.py`, `docs/puertas-escuchadas.png`).
- **Lo honesto:** que exista el tercero es obligado, porque en un toro la vuelta
  total tiene que cerrar; su lugar depende de dónde terminan los cortes elegidos.
  Es una propiedad del espacio tejido, no una prueba de una cuarta dimensión. No
  hubo predicciones escritas de antemano.

## El Siete y la costura (derivación de Yui)

**Autoría.** Yui (Codex, OpenAI) derivó el salto y escribió la prueba, sobre la brújula de Nicolás Astorga. Texto completo:
[siete-y-costura.md](siete-y-costura.md).

- **De dónde sale el 7.** Rodear la costura (C) lleva el reloj de r a 5r − 1, módulo 9. La única hoja que no se mueve es la 7.
- **Para qué sirve.** Rodear primero la costura y después el núcleo A avanza siete hojas: 1 → 8 → 6 → 4 → 2 → 9 → 7 → 5 → 3 → 1.
  Repitiendo la pareja se llega a las nueve. En el orden contrario se retrocede una.
- **Comprobado.** Los 81 pares de origen y destino, con lazos de la red (`tejido/costura_test.go`). La regla general, una órbita de
  m/mcd(s, m) hojas en un reloj impar m, se cumple en los 9.999 casos con m de 3 a 199.
- **Lo honesto.** El 7 es el −2 del reloj de nueve hojas y depende de las etiquetas elegidas. B solo ya alcanzaba todas (H10). Es
  una propiedad del modelo, no una séptima dimensión del espacio.

## El cielo de verdad

Con datos públicos, no con el espacio tejido. Detalle, límites y programas en [cielo/](../cielo/README.md).

- **¿Se fuga gravedad?** En el choque de estrellas de neutrones GW170817 falta un 5 % de amplitud, con un rango del 95 % de −8 % a
  +18 %. El cero está adentro: no se ve fuga. La cuenta es conocida (Pardo et al. 2018).
- **Una estrella de cuatro ritmos.** La luz de WZ Sculptoris tiene al menos cuatro ritmos independientes: su comportamiento recorre
  al menos cuatro dimensiones. **No dice nada de una cuarta dimensión del espacio.**
- **Pronóstico cumplido.** Los cuatro se escribieron antes de mirar la curva de 2018, y allí son los cuatro más fuertes.
- **Qué ya se sabía.** Dos de los cuatro los publicaron [Morris y DuPuy en 1980](https://doi.org/10.1086/130667). Los otros dos no se
  encontraron publicados; faltó consultar ADS y SIMBAD, así que no se afirma que sean nuevos.
- **La prueba a ciegas de Yui.** El conteo de ritmos acierta 98, 94 y 75 % con ruido de 5, 10 y 25 %. El murciélago, 76, 78 y 53 %.
  Dos pronósticos fallaron y quedaron escritos. Las cuatro dimensiones las sostiene el conteo, no el murciélago.

- **El Sol, por eco.** El eco más fuerte llega a los 245,7 minutos y se adelanta 1,63 segundos cada 100 manchas. Ese cambio ya lo habían medido
  [Vasilyev y Gizon en 2023](https://arxiv.org/abs/2312.01528). [El Siete no está en ese eco](../cielo/SIETE-EN-EL-SOL.md), en una prueba propuesta por Yui.
- **Un agujero negro.** Después del choque GW250114 [no volvió ningún eco](../cielo/AGUJERO-NEGRO.md); uno del 30 % se habría visto el 97 % de las veces.
- **La corazonada del Capitán.** Cygnus X-1 [late en un reloj lento](../cielo/CORAZONADA.md), 5,599 días, que es su órbita ya conocida. Los sentidos no
  salieron opuestos.

## El agujero de gusano tejido (idea del Capitán)

![Una gota entra por una boca y sale por la otra en otra hoja](gusano.png)

Dos bocas lejanas unidas por un túnel que esconde un giro del reloj. Desde afuera no se nota. El murciélago encuentra las bocas a ciegas y la brújula lee
el giro: 10.000 mapas de 10.000 con las bocas a 5 lugares o más. A 3 lugares fallaron 2 de 10.000, contra lo pronosticado. El 7 no es especial. Yui
corrigió la lectura del giro y demostró que bastan dos sondas ([gusano-dos-sondas.md](gusano-dos-sondas.md)). Caminando
primero la base entera, idea del Capitán, se resuelven también los mapas con bocas a 1 lugar: 11.000 de 11.000. Detalle en [gusano.md](gusano.md).

## Los puentes entre dimensiones (idea del Capitán, geometría de Yui)

![El cubo a 0, 45 y 88 grados, en la pantalla de Janax](puente-janax.png)

Un cubo gira de XYZ a XYW: (x, y, z, 0) pasa a (x, y, z cos θ, z sen θ). Una cara queda quieta todo el viaje y las 28
distancias entre los ocho vértices se conservan. Los dos cubos de los extremos son celdas vecinas del teseracto y comparten
esa cara.

- **La misma regla sube cualquier escalón.** Girar un cuarto de vuelta la última dirección hacia una nueva une un cubo de
  dimensión n con el vecino, por una cara de dimensión n − 1. Las distancias no cambian porque Δ²(cos² θ + sen² θ) = Δ².
- **En Janax**, cada espacio es un juego de flechas en la pantalla y el giro mezcla dos. Los 29 cuadros comparados coinciden con
  las fórmulas de Yui, y un puente roto a propósito falla en los 29. Janax mide las 28 distancias en enteros.
- **La séptima dimensión.** El mismo telar arma, desde un punto, el cubo de siete dimensiones: 128 puntos y 448 hilos. Los 45
  cuadros comparados coinciden con la cuenta exacta. Su sombra en tres dimensiones tiene 42 caras y 44 vértices; los otros 84
  puntos quedan adentro.
- **De dónde viene.** El cuarto de vuelta es la pieza de [LAGA](https://github.com/nicoconvoz/LAGA), el otro laboratorio del
  Capitán y Yui: allí, una diagonal girada 90° predice las otras dos esquinas del cuadrado. Aquí, una dirección girada 90° abre
  la dimensión que sigue.

**Qué no dice.** Es geometría euclídea. No muestra una vía física entre dimensiones.

**Reproducir:** las ventanas de Janax salen de `janax/puente.py` y `janax/siete.py`, con sus controles al lado.

![El cubo de siete dimensiones, un color por dirección](siete-dimensiones.png)

## La escalera de giros (idea del Capitán, desde LAGA)

![Arriba el cuadrado, en el medio el cubo y abajo el teseracto: quietos, a mitad de camino y con todos sus giros](escalera-giros.png)

En [LAGA](https://github.com/nicoconvoz/LAGA), un cuadrado relleno que gira un cuarto de vuelta sobre su centro cubre su disco entero. ¿Y
el cubo, y el teseracto? **Cada dimensión pide un giro más.** Los giros van uno detrás del otro: el primero barre la figura y cada uno de
los siguientes barre todo lo que dejó el anterior.

| Figura | Quieta | 1 giro | 2 giros | 3 giros |
|---|---:|---:|---:|---:|
| Cuadrado | 62,8 % | **100 %** | | |
| Cubo | 35,7 % | 67,0 % | **100 %** | |
| Teseracto | 20,8 % | 45,0 % | 65,4 % | **100 %** |

Son 4.000 puntos al azar en cada bola, contados por Janax. El valor exacto del cuadrado quieto es 2/π = 63,7 %. El cuadrado gira 90° y
los demás, media vuelta por giro. Los porcentajes intermedios dependen de los planos elegidos; el 100 % final, no.

- **Con n − 1 giros alcanza.** Se pone un eje apuntando a un vértice. Los n − 1 ángulos pueden llevar ese vértice hacia cualquier
  dirección, y el segmento del centro al vértice cubre todos los puntos que hay en ella.
- **Con menos nunca.** El borde de la bola tiene n − 1 dimensiones, y los vértices sólo recorren tantas como giros haya. Siempre queda una
  parte sin tocar.
- **Más allá de la pantalla.** De la dimensión 2 a la 10, con 3.000 puntos en cada una, ninguno quedó afuera. La séptima pide seis giros.
- **En Janax.** Los 32 cuadros comparados coinciden con la cuenta aparte, y el control rechaza dos escaleras rotas a propósito. La ventana
  hace un viaje y descansa: quieta, no gasta procesador.

**En qué se diferencia del puente.** El puente abre un cubo hacia la dimensión que sigue y conserva sus distancias. La escalera mide cuánto
espacio llena una figura al girar.

**Qué no dice.** Es matemática elemental, el conteo de ángulos de las coordenadas esféricas, y no se afirma prioridad. No muestra que
existan otras dimensiones. En la cuarta se ve la sombra de los puntos, no la bola.

**Reproducir:** `janax/escalera.py` y `janax/escalera_control.py`.

## La geometría en movimiento (pregunta del Capitán)

> *"Si un cuadrado girando genera un disco, ¿qué movimientos necesita un cubo para generar una hiperesfera? Para cualquier figura, en tiempo
> real, sin necesidad de parar y volver a empezar."* — Nicolás Astorga

**El cubo necesita tres giros. Y no lo decide el cubo: lo decide el lugar.** Para llenar la bola de *n* dimensiones hacen falta *n* − 1 giros con
cualquier figura cuyo centro llegue derecho hasta su punta más lejana: un cuadrado, una estrella o un dibujo a mano.

**Lo redondo ahorra giros.** Si la figura ya contiene una bola entera de *m* + 1 dimensiones, hacen falta *m* menos. Un disco llena la esfera con
un giro, y una esfera llena la hiperesfera con uno.

Por defecto las ventanas hacen todos los giros del lugar, también con las figuras redondas, para que se las vea girar; "Justos" deja sólo los necesarios.

**Todos los giros a la vez.** La [escalera](#la-escalera-de-giros-idea-del-capitán-desde-laga) hacía un giro, paraba y seguía con lo barrido. Aquí la
misma figura hace todos sus giros juntos, a velocidades sin medida común, y nunca repite el camino. Se puede cambiar o dibujar la figura sin que el
movimiento se detenga.

| Figura | Dónde | Giros | Avance del giro más rápido para llenar el 99 % |
|---|---|---:|---:|
| Cuadrado | plano | 1 | 1,3 radianes |
| Cubo | espacio | 2 | 15,7 |
| Disco | espacio | 1 | 3,0 |
| Esfera | cuarta dimensión | 1 | 3,0 |
| Corazón redondeado | cuarta dimensión | 3 | 30,6 |
| Teseracto | cuarta dimensión | 3 | 124,5 |
| Cubo | cuarta dimensión | 3 | 306,6 |
| Cubo, con un giro menos | espacio | 1 | nunca: se queda en 81 % |

**Qué no dice.**

- Un punto cuenta como tocado cuando la figura pasa a menos del 4 % del radio. Sin ese grosor, las puntas trazan una línea que se acerca a todo
  el borde sin terminar nunca de cubrirlo.
- Se mide con 4.000 puntos al azar. El argumento de los *n* − 1 giros no depende de ellos: siempre hay ángulos que llevan la figura a un punto
  dado, y las pruebas los calculan para cada figura.
- Si el centro no llega derecho a la punta, como en una letra C, la página usa todos los giros posibles y puede quedar un hueco. Ahí se mide, no se
  demuestra.
- Es geometría elemental, sin prioridad afirmada, y no muestra que existan otras dimensiones.

**Reproducir:** abrir `vivo/geometria-en-movimiento.html`; `node --test vivo/` y `node vivo/medir.js`.

### En Janax, y con tu propio dibujo

![La geometría en movimiento, en la pantalla de Janax](geometria-en-movimiento.png)

La misma idea corre dentro de Janax ([`janax/geometria.txt`](../janax/geometria.txt)). Nada está grabado: Janax gira la figura, busca cuáles de los
4.000 puntos toca y los dibuja. Hay nueve botones de figura, entre ellos el cubo, la esfera y el teseracto. En el cuadro de arriba se dibuja la propia:
Janax busca el centro del trazo, lleva la punta más lejana al borde y calcula la distancia de cada lugar al dibujo.

**Control.** El motor de la página, escrito aparte y con otra aritmética, repite cada viaje paso por paso. En 23 viajes, con toques, teclas y varios
dibujos a mano, los 4.000 puntos se encienden en el mismo paso, con una tolerancia de 0,006 del radio. En la ventana real usa 12,5 % de un núcleo
mientras gira y nada en pausa.

**Reproducir:** `python janax/geometria.py <carpeta>`, armar `janax/geometria.jsm` con Janax y correr `python janax/geometria_pruebas.py <carpeta> <janaxos.exe>`.

## La esfera que se llena con las otras dimensiones (idea del Capitán)

> *"¿Qué pasa si unís las 12 dimensiones en una esfera? Creo que las dimensiones le terminan de dar todos los puntos y cortes a la esfera
> internamente, formando la propia esfera otra vez."* — Nicolás Astorga

![Una esfera hueca de 3, 4, 5 y 12 dimensiones, cortada al medio](esfera-dimensiones.png)

Se toma sólo la **cáscara** de una esfera de *n* dimensiones y se mira su sombra en nuestro espacio, con 400.000 puntos al azar:

| Dimensiones | Puntos en la mitad central | Qué se ve |
|---:|---:|---|
| 3 | 0,00 % | Hueca |
| 4 | 5,78 % | Llena, más hacia el borde |
| 5 | 12,40 % | Llena y pareja (parejo es 12,50 %) |
| 6 | 19,61 % | Llena, más hacia el centro |
| 12 | 56,46 % | Llena, más hacia el centro |
| 100 | 100,00 % | Casi todo cerca del centro |

La sombra es siempre una esfera del mismo radio, y basta una dimensión de más para llenarla. La densidad a distancia *r* del centro es proporcional a
(1 − *r*²)^((*n* − 5)/2): en cinco dimensiones el exponente es cero y el reparto es exactamente parejo. Los cortes de la bola maciza por nuestro
espacio también son esferas, de todos los tamaños hasta un punto.

**En Janax** ([`janax/esfera.txt`](../janax/esfera.txt)), 6.000 puntos giran en todos los planos a la vez mientras las dimensiones se abren de a una. Diez
barras cuentan los puntos de diez capas de igual volumen.

**Todas juntas, con las intermedias.** El Capitán siguió: *"hay infinitas dimensiones intermedias... la 3ra nos acerca a la cáscara mientras que las más
profundas completan el relleno"*. La fórmula vale para cualquier *n* mayor que 3, también con decimales. La distancia al centro que deja la mitad de los
puntos a cada lado baja siempre al subir la dimensión (300 dimensiones probadas, sin repetir): 0,981 en 3,5; 0,794 en 5; 0,470 en 12; 0,015 en 10.000.

![Todas las dimensiones de 3 a 12 juntas](esfera-todas.png)

El botón "Todas juntas" reparte los 6.000 puntos entre 75 dimensiones, de 3 a 12; en la ventana, una intermedia es una dimensión a medio abrir. Las diez
capas quedan con 23,8 / 16,6 / 12,4 / 9,8 / 7,8 / 6,1 / 5,2 / 4,0 / 4,2 / 10,2 % de los puntos: más en el centro y un refuerzo en la cáscara. Cada
dimensión tiene su profundidad típica, pero sus puntos se reparten y las capas se mezclan. Con radio común, una mezcla de varias nunca queda exactamente
pareja; sólo la quinta sola. Con radios variables sí se puede: es la [receta de Yui](esfera-para-yui.md#la-receta-de-yui-100--exacto-sin-la-5).

**Una sola.** *"Ahora no las pongas por separado, procesalas como una única dimensión"*. En vez de repartir los puntos, cada punto lleva todas las
dimensiones. Las tres nuestras pesan entero y cada una de las siguientes la mitad que la anterior, según otra regla suya (*"la mitad de la mitad de la
mitad"*). Todas giran juntas y el punto se lleva a la cáscara con su largo completo.

![Todas las dimensiones en un solo cuerpo](esfera-unica.png)

Así entran infinitas dimensiones en un solo cuerpo: con 1.500.000 puntos, usar 24 en vez de 12 movió cada punto a lo sumo 0,00015 del radio. Las diez
capas tienen 0,9 / 1,3 / 1,9 / 2,6 / 3,6 / 5,1 / 7,7 / 12,2 / 21,7 / 43,0 % de los puntos: crecen sin saltos del centro a la cáscara. La profundidad
mediana, 0,956, es la de una dimensión 3,70, aunque el reparto no es igual al de esa dimensión. El peso de la mitad es una elección: con 0,79 la mediana
pasa a la de la dimensión 5, y con 0,9 a la de 7,6.

**Lo que falta.** *"¿Qué falta para completar los espacios vacíos?"* El botón "Completar" agrega en rosa los puntos que necesita cada capa para igualar a
la más llena, y así muestra la forma del hueco.

![La esfera de nueve dimensiones, completada en rosa](esfera-completar.png)

En nueve dimensiones el hueco está hacia el borde; en tres es todo el interior: 54.000 puntos para una cáscara de 6.000. En cinco no falta nada: los pocos
rosas que aparecen (510 en la prueba) son la desigualdad del azar. En nueve, con diez capas, faltan unos 14.000; con capas infinitamente finas serían
20.250, porque una esfera pareja sólo puede tener 8/35 de sus puntos repartidos como los de la novena. Entre las mezclas de 3 a 12 sin la quinta, la más
pareja usa las dos vecinas de la cinco: 32 % de la cuarta y 68 % de la sexta. Los puntos rosas salen de esta cuenta, no de otra dimensión.

**Control.** numpy vuelve a ubicar los 6.000 puntos por su cuenta en 26 viajes. Ninguno aparece en otra capa, salvo los que están a menos de 0,002
del radio de una raya, y no falta dibujar ninguno.

**Qué no dice.** Es geometría conocida: el reparto parejo generaliza un resultado de Arquímedes. Que una cáscara de cinco dimensiones dé una esfera
pareja no prueba que nuestro espacio sea la sombra de otro.

**Reproducir:** `python janax/esfera.py <carpeta>`, armar `janax/esfera.jsm` con Janax y correr `python janax/esfera_pruebas.py <carpeta> <janaxos.exe>`.

## La torre de dimensiones (idea del Capitán)

> *"Y si la tercera teje todo, y la cuarta se teje sobre la tercera toda usando sólo la cuarta, y así con todas... formando una multidimensionalidad
> plena."* — Nicolás Astorga

![La torre con siete dimensiones](torre-siete.png)

La tercera es una bola llena. De cada uno de sus puntos sale un hilo que usa sólo la cuarta; de cada punto de eso, un hilo de la quinta, y así.
Comparamos tres maneras de tejerla con 1.000.000 de puntos. "Lleno" es 10 % dividido por la parte de los puntos que tiene la capa más cargada:

| Cómo se teje | La tercera | El piso 12 |
|---|---:|---:|
| Redonda, un punto por hilo | 99,4 % | 11,8 % |
| Redonda, con el piso de arriba lleno | 17,4 % | 99,5 % |
| Hilos del mismo largo en cada piso | 100 % | 100 % |

Las dos primeras filas son muestras al azar, donde 99,4 % ya es lleno. La tercera es exacta por construcción. Si el cuerpo tiene que ser redondo, queda
lleno un piso o el otro, porque cerca del borde hay menos lugar para el hilo. Si en cada piso todos los hilos miden lo mismo, **todos los pisos quedan
llenos a la vez**, para cualquier cantidad de pisos y con cualquier largo. También si cada piso tiene hilos la mitad de largos que el anterior: así
entran infinitas dimensiones en un cuerpo de tamaño finito.

**En Janax** ([`janax/torre.txt`](../janax/torre.txt)), 6.000 puntos repartidos parejo, no al azar, van y vienen por sus hilos. Cada hilo apunta a un lado
distinto de la pantalla para poder verlo; esa dirección es un dibujo. Al girar la bola los hilos no giran, porque son perpendiculares a la tercera.

![La misma torre de doce dimensiones, vista desde la tercera](torre-desde-la-tercera.png)

**Control.** En 19 viajes, numpy ubica los puntos por su cuenta: todos los pisos quedan llenos al 99,8 % o más. De a dos pisos, en una tabla de 5 por 5,
ninguna celda se aparta más de 7,5 % de su parte; de a tres, la red se aparta como el azar (Yui encontró que la primera red era peor). Desde la tercera, la imagen de la torre con 3 dimensiones y con 12 es la misma: **0 celdas distintas**.

**Qué no dice.** El cuerpo es un producto de espacios, una construcción conocida; la física usa productos así para imaginar dimensiones extra pequeñas. La
torre entera no es una esfera: lo es su sombra en la tercera. Y como esa sombra no cambia, mirar dónde están las cosas no alcanza para saber si hay hilos.

**Reproducir:** `python janax/torre.py <carpeta>`, armar `janax/torre.jsm` con Janax y correr `python janax/torre_pruebas.py <carpeta> <janaxos.exe>`.

### Escuchar los hilos

La forma no delata los hilos, pero el movimiento sí. Simulamos una onda en una torre de hilos cerrados, por diferencias finitas y **sin darle la fórmula**
([`janax/torre_onda.py`](../janax/torre_onda.py)). Se golpea un punto y se escucha qué notas suenan. En unidades de la nota más grave del primer hilo, el
cuadrado de cada nota dio:

| Torre | Cuadrados de las notas, hasta 20 |
|---|---|
| Un hilo | 1, 4, 9, 16 |
| Dos hilos, el segundo la mitad | 1, 4, 5, 8, 9, 13, 16, 17, 20 |
| Tres hilos, cada uno la mitad | 1, 4, 5, 8, 9, 13, 16, 17, 20 |
| Dos hilos iguales | 1, 2, 4, 5, 8, 9, 10, 13, 16, 17, 18, 20 |

Son todas las que predice Yui (*q* = *n*₁² + 4*n*₂² + 16*n*₃² + ...), sin faltar ni sobrar ninguna, con un error menor que 0,005.

- **La regla de la mitad tiene una firma:** el cuadrado de la nota nunca deja resto 2 ni 3 al dividirlo por 4. Una nota 2 o 3 la descarta.
- **Aparece √5** apenas hay un segundo hilo de la mitad: es dar una vuelta por cada uno a la vez.
- **El tercer hilo no agrega notas nuevas hasta 20.** Sólo refuerza las de 16 en adelante. La primera nueva es la 21: ver [contar los hilos](#contar-los-hilos-de-oído-hallazgo-de-yui).

![La torre que suena, en Janax](torre-que-suena.png)

**La torre que suena, en Janax** ([`janax/suena.txt`](../janax/suena.txt)). El mapa es un solo punto de la tercera, abierto: a lo ancho el hilo de la cuarta
y a lo alto el de la quinta. Se golpea con un toque, la onda corre, y las notas se prenden cuando se escuchó lo suficiente para separarlas de su vecina. Cada una
suena por los parlantes a su altura exacta; que la más grave sea un La de 110 Hz es una elección. El programa no conoce la fórmula: mide.

Se comprobó en 10 viajes. numpy corre la misma onda por su cuenta y todas las celdas, hasta 32.768, terminan iguales, número por número; el espectro difiere menos
de 0,2 %; y las notas prendidas son las esperadas con uno, dos y tres hilos, y con dos iguales. Se repite con `python janax/suena_pruebas.py <carpeta> <janaxos.exe>`.

**Desde la tercera, dar vueltas por el hilo se ve como peso.** Cuatro paquetes de onda salen con el mismo empuje y con 0, 1, 2 y 3 vueltas por el hilo.
Avanzan a 1,000, 0,893, 0,706 y 0,554 de la velocidad máxima; la fórmula da 1, 0,894, 0,707 y 0,555.

**Qué no dice.** Es la física conocida de Kaluza y Klein aplicada a esta torre, en una simulación. Nadie observó estas notas en el universo. El
experimento de gravedad de [Lee y colaboradores (2020)](https://arxiv.org/abs/2002.11761) limita el radio de la mayor dimensión extra a menos de 30 µm bajo
sus supuestos; trasladado a un hilo cerrado son unos 0,19 mm de largo. No calculamos si ese límite vale tal cual para la torre.

### Contar los hilos de oído (hallazgo de Yui)

Yui señaló que justo después del 20 aparece la primera nota que delata al tercer hilo: **21 = 1² + 4·1² + 16·1²**. Con dos hilos es imposible. Con la más
grave en 110 Hz son 504,083 Hz. Esto corrige lo que decíamos antes, que contar hilos exigía medir la intensidad. Al seguir la misma cuenta, el cuarto
hilo también tiene su nota: la **112**.

Se probó con la onda, que no conoce la fórmula ([`janax/torre_contar.py`](../janax/torre_contar.py)). La fuerza es relativa a la nota más fuerte:

| Hilos, cada uno la mitad | Nota 21 | Nota 112 |
|---:|---:|---:|
| 2 | nada (0,0003) | nada (0,0003) |
| 3 | **suena** (0,40) | nada (0,0004) |
| 4 | **suena** (0,23) | **suena** (0,19) |

![La ventana con tres hilos: la 21 y la 24 encendidas](torre-tres-hilos.png)

**En la ventana de Janax** el botón "Tres" suma el hilo de la sexta. No entra en el dibujo, pero se oye: se prenden la 21 y la 24, que con dos hilos quedan
siempre apagadas. Llega hasta la 24, así que la 112 sólo está en el programa de arriba.

**Del quinto hilo en adelante no aparece ninguna nota nueva.** Contadas todas hasta un millón, los hilos agregan 1.000, 161.406, 264.680, 10.414, y después
0, 0 y 0. Con cuatro hilos ya suena todo lo que la regla de la mitad permite: los cuadrados con resto 1 al dividir por 4, y los que son 4 veces un número
que no deja resto 3. Así que por las notas se distinguen uno, dos, tres y "cuatro o más" hilos. Para seguir contando sí hace falta la intensidad.

**Qué está demostrado.** Para los múltiplos de 4, vale siempre. Con *q* = 4*m* hay que escribir *m* = *a*² + *b*² + 4*c*² + 16*d*², y *m* nunca deja resto 3 al
dividirlo por 4. Por el teorema de los tres cuadrados de Legendre, alcanza con *d* = 0 salvo que *m* = 4^*k* (8*j* + 7), con *k* mayor que 0. En ese caso, con
*d* = 1 si *k* = 1, o *d* = 2^(*k* − 2) si es mayor, lo que queda ya no tiene esa forma.

Para los impares lo cerró **Yui**, y alcanzan tres hilos. Si *q* deja resto 5 al dividir por 8, Legendre da tres cuadrados y sus restos sólo pueden ser 1, 4 y 0: un impar, un
par y un múltiplo de cuatro. Si deja resto 1, sale de un teorema de Jones y Pall (1939) sobre *a*² + 16*b*² + 16*c*². No pudimos leer el original; la lista de números que
esa forma no alcanza, en [Sun, *On universal sums of polygonal numbers*](https://arxiv.org/abs/0905.0635), no tiene ninguno de resto 1, y hasta dos millones no falta ninguno.

**Límites.** Es aritmética de formas cuadráticas, un tema clásico, y no se afirma prioridad. Vale para el modelo ideal, con hilos que miden exactamente la
mitad, y si el golpe despierta esa nota y se escucha lo suficiente para separarla de sus vecinas.

### Las notas que no suenan (idea del Capitán)

El Capitán pidió tocar las notas calladas, seguirlas con el murciélago y que no se escapara ninguna. Se hizo con las 24 primeras, en la torre de dos hilos
([`janax/torre_calladas.py`](../janax/torre_calladas.py)). Suenan 1, 4, 5, 8, 9, 13, 16, 17 y 20. Las otras quince son calladas.

**1. Si los hilos están cerrados, la callada no junta fuerza.** Al empujar un punto sin parar, las que suenan crecen unas 3 veces en el tiempo medido y las
calladas entre 1,0 y 1,4. Hay un efecto inverso: justo encima de cada nota, el punto se mueve **al revés** del empuje (6, 10, 14, 18, 21, 22 y 23). Más arriba
vuelve a acompañarlo (2, 3, 7, 11, 12, 15, 19 y 24). Entre los dos comportamientos hay un **silencio**, un ritmo en el que el punto empujado queda quieto. Hay
uno entre cada nota y la siguiente: 1,44, 4,41, 6,24, 8,63, 10,46, 14,03, 16,46, 18,32 y 23,08. El lugar exacto depende del ancho del golpe.

**2. Si se abre la tercera, la callada se va y vuelve contando.** Se agregó una dirección de la tercera con una pared lejos, y el murciélago gritó cada nota:

| | Queda en los hilos cuando el grito ya pasó |
|---|---:|
| Las que suenan | 7 a 23 % |
| Las calladas | 0,02 % o menos |

La callada se reparte en varias ondas, una por cada nota de los hilos que es más grave que ella. Cada onda viaja a su propia velocidad, así que la pared
devuelve **varios ecos**, y la demora de cada uno dice qué nota lo trajo. El 2 vuelve con dos ecos, que delatan 0 y 1. El 7 vuelve con cuatro: 0, 1, 4 y 5. Es
decir, la callada no suena, pero **dice cuáles suenan**. Entre las quince hubo 75 ecos, cada uno de una nota distinta de su lista. Las listas suman 102: los
27 que faltan son débiles o llegan pegados a otro, sobre todo del 18 en adelante. De los 75, 67 caen a menos de 0,25 de la nota y el peor a 0,5.

**3. Cada callada suena en otra torre.** Con hilos **todos iguales**, sumados de a uno, aparecen por primera vez así:

| Hilos iguales | Notas nuevas hasta 24 |
|---:|---|
| 1 | 1, 4, 9, 16 |
| 2 | **2**, 5, 8, 10, 13, 17, 18, 20 |
| 3 | **3**, 6, 11, 12, 14, 19, 21, 22, 24 |
| 4 | 7, 15, 23 |

**No se escapa ninguna.** El 2 es 1 + 1 y necesita dos hilos iguales; el 3 es 1 + 1 + 1 y necesita tres. Con la regla de la mitad, en cambio, el 2 y el 3 no suenan
nunca, por más hilos que se agreguen, porque ninguna nota deja resto 2 o 3 al dividirla por 4.

**Límites.** Es una simulación de física de ondas conocida (guías de onda y resonancia), no una señal del universo. Que cuatro hilos iguales alcancen para
todas las notas, sin límite, es el teorema de los cuatro cuadrados de Lagrange. Aquí sólo se escuchó hasta la 24, y no se afirma prioridad.

### La torre empujada por algo que se mueve (idea del Capitán, modelo de Yui)

El Capitán preguntó si las respuestas a favor, al revés y nula siguen ahí cuando la fuente se mueve. Yui lo resolvió en un modelo reducido de tres amplitudes,
con el emisor girando por el primer hilo a velocidad *v* y escuchando en el mismo lugar. Aquí se rehizo con otro código, sin ejecutar el suyo
([`janax/torre_movimiento.py`](../janax/torre_movimiento.py)), y se probó lo que dejó pendiente.

**Lo de Yui se confirma.** En 17 casos la simulación coincide con su fórmula. El peor error baja de 0,0028 a 0,0007 y a 0,0002 al reducir el paso a la mitad dos
veces, como pedía su ensayo. El movimiento parte una resonancia en dos, aparece un segundo silencio, y girar al revés deja la misma lectura. En un anillo de
celdas, con ondas libres, la circulación se conserva: +1, −1 y 0, y en un caso intermedio de 0,80 varía 0,0002 con 128 celdas.

**En la torre entera también vale, y con una regla general.** Cada nota de ritmo *E* con *n* vueltas en el primer hilo se parte en (*E* − *nv*)² y (*E* + *nv*)², con
pesos (*E* ∓ *nv*)/2*E*. Si *v* es menor que 1 los dos pesos son positivos, porque *E* nunca es menor que *n*. Entonces la respuesta sólo crece entre nota y nota, y hay
**exactamente un silencio entre cada nota y la siguiente**, quieta o en movimiento. Contados hasta 24, sin pérdidas:

| Velocidad | Notas | Silencios |
|---:|---:|---:|
| 0 | 10 | 9 |
| 0,1 | 26 | 25 |
| 0,2 | 25 | 24 |
| 0,3 | 28 | 27 |
| 0,5 | 33 | 32 |

La 4 y la 16 siguen siempre en su lugar: también las da el segundo hilo solo, que no siente el movimiento. La red de 64 × 32 celdas, con un golpe que de verdad se
desplaza, coincide con esta cuenta en ocho casos, con diferencias de 0,05 a 2,6 %.

**Las cifras del modelo reducido no son las de la torre entera.** En reposo, el ritmo 2 va al revés en el modelo reducido y acompaña en la torre. En la torre pasa a ir
al revés a velocidad 0,3 y vuelve a acompañar a 0,5. El silencio de 2,5 baja a 2,0 al agregar dos vueltas, y a 1,87 con cuatro.

**El oído no distingue el sentido, pero la circulación sí.** Es un agregado a lo de Yui. En su modelo, con pérdidas de 0,04, la lectura es idéntica para *v* y −*v*. En
cambio el giro que la fuente le da a la onda cambia de signo:

| Ritmo | Lectura con ±0,5 | Giro con +0,5 | Giro con −0,5 |
|---:|---:|---:|---:|
| 2 | 2,852 − 1,171*i* | −7,01 | +7,01 |
| 3 | −0,076 − 0,319*i* | −1,07 | +1,07 |

En esos ritmos, y en el modelo reducido, la onda gira **en contra** de la fuente. En el silencio de abajo (0,586) gira a favor (+0,78) y en el de arriba (3,039) en contra (−0,98): aunque la parte
en fase casi se anula, la onda sigue circulando.

**En la torre entera el sentido depende de la nota.** El giro sigue cambiando de signo al invertir la fuente, pero no siempre va en contra. Medido de −1 a +1 (todo a la
izquierda o todo a la derecha), con la fuente a +0,3 el ritmo 2 gira **a favor**: +0,75. Sumando los modos, entre las 24 primeras notas van en contra sólo la 6 y la
12 a velocidad 0,3, y la 9 y la 20 a 0,5. A velocidad 0,1 van en contra seis: 5, 6, 9, 10, 15 y 19.

### La ventana de las notas calladas, en Janax

![El 7 y sus cuatro ecos](notas-calladas-ecos.png)

[`janax/calladas.txt`](../janax/calladas.txt) tiene dos vistas. En **Los ecos** se toca una nota y su onda sale por la tercera hasta una pared lejana y vuelve. Hay un renglón
por cada nota de los hilos; el programa las conoce, pero no cuánto tarda cada eco: lo escucha en la suma de todos y de la demora deduce cuál lo trajo. En **La fuente
se mueve**, un golpe da vueltas por la red de 64 × 32 celdas. El oro es la onda que va a la derecha, y el azul la que va a la izquierda.

![La fuente a 0,3 con la nota 2: responde apenas al revés y la onda gira a favor](notas-calladas-fuente.png)

**Se oye.** El grito suena a su altura exacta. Cada eco toca la nota que delata; el del 0, que no tiene altura, repite el grito. Con la fuente en movimiento suena una
vez por vuelta, más fuerte cuanto más responde y del parlante hacia donde gira la onda. Es una elección para el oído: el eco real vuelve con el ritmo del grito.

**Comprobado en 15 viajes.** numpy corre las mismas ondas por su cuenta y todas las celdas terminan iguales. La respuesta coincide con la suma de los modos de la misma
red dentro del 3 %. Se repite con `python janax/calladas_pruebas.py <carpeta> <janaxos.exe>`.

**Dónde falla.** Los ecos que llegan pegados no se separan: con el 2, el 3 y el 7 se reconocen todos, pero con el 24 se reconocen 5 de 10. La red de celdas también tiene
su error: frente a la cuenta ideal, en 72 casos la diferencia típica es 1,6 % y la peor 32 %. En dos cambia el bando, el 19 a 0,5 y el 20 a 0,3, ambos casi en silencio.

**Destellos.** Sin estela, la nota 20 con la fuente a 0,5 pasaba el límite: 34 % del bloque, contra 25 %. Con estela baja a 0,1 %.

**Límites.** Es una simulación de ondas y del efecto Doppler, física conocida. La velocidad está impuesta. Ni el signo de la respuesta ni el del giro son una carga
eléctrica, ni identifican partículas, como ya advierte Yui.

## El anillo de las dos torres (idea del Capitán)

> *"Es la relación 1/2 de la relación total 1: son dos torres que se cierran en anillo. Es 0 a +180, espejo 0 a −180. Cierra el círculo."*

La torre tiene infinitos pisos y mide 1: el primero es la mitad, y todos los demás juntos son la otra mitad. Si cada piso dobla según lo que mide, dobla 90°,
45°, 22,5°… y la torre entera, 180°. Su espejo pone los otros 180°: el círculo cierra exacto y con la misma curva en todas partes.

**Lo que se eligió para medir.** Cada piso es un tubo con la mitad de largo **y** la mitad de ancho que el anterior. El ancho del primero también es una
elección (radio 1/2, con el anillo de radio 1), y cambia los números cuando la onda gira por el hilo. Con un número finito de pisos, el último llega hasta la punta.

**La punta se cierra de a poco.** Como el largo y el ancho bajan juntos, cada piso que se agrega le suma el mismo estorbo a una
onda lenta, y con infinitos el estorbo no tiene fin. Parte de la energía que cruza de una torre a la otra por la punta, onda de ritmo 1:

| Pisos | 1 | 3 | 6 | 10 | 30 | 100 |
|---|---:|---:|---:|---:|---:|---:|
| Cruza | 100 % | 53 % | 9,9 % | 3,7 % | 0,43 % | 0,04 % |

Baja como 3,93 dividido el cuadrado de los pisos. Un golpe corto pasa mejor (47 % con diez pisos), pero también se corta. En el límite, el círculo cierra para el que
lo mira y la onda sólo pasa de una torre a la otra **por la base**.

**La mitad es la frontera.** Si el ancho baja más despacio que a la mitad, la punta queda abierta: a 0,6 por piso cruza 13 % aunque haya 60 pisos. A la mitad o más
rápido, se cierra. El detalle, con los esbozos de demostración, está en [el informe para Yui](anillo-para-yui.md).

**La onda que sí pasa (idea del Capitán, demostración de Yui).** Todo lo anterior vale para una onda que no cambia. Si por cada piso nuevo se duplica el ritmo y se baja la
altura a la mitad, la onda cruza **entera**: con *N* pisos pasan completos el ritmo 2^(*N* − 2) y todos sus múltiplos, así que se pueden sumar infinitos. La potencia media no cambia al subir de
piso. Hay que acertarle cada vez mejor: el margen se angosta como 2/(π*N*). Ninguna onda fija pasa por la torre infinita.

Se comprobó mandando ondas por una red con una salida abierta en cada punta ([`janax/anillo_yui.py`](../janax/anillo_yui.py)):

| Pisos | Ritmo | Cruza en la red | Fórmula |
|---:|---|---:|---:|
| 6 | 1 | 9,887 % | 9,887 % |
| 6 | 16, 32 o 48 | 100,000 % | 100 % |
| 6 | 16 + 32 + 48 juntos | 100,000 % | 100 % |
| 7 | 32 + 64 + 96 juntos | 100,000 % | 100 % |
| 6 | 32,106, corrido apenas | 53,41 % | 53,43 % |

En esos mismos ritmos **las dos escalas se tocan**: la pareja y la espejada suenan igual. Con tres pisos pasa en el 2 y el 4; con cuatro, en el 4 y el 8; con seis, en el 16 y el 32.

**Dos escalas.** Cada nota es de las *parejas* (las dos torres hacen lo mismo) o de las *espejadas* (cuando una sube, la otra baja). Con uno o dos pisos las dos
escalas coinciden. Desde tres se separan, y con muchos quedan intercaladas:

| Pisos | Parejas | Espejadas |
|---|---|---|
| 1 y 2 | 1 · 2 · 3 · 4 | 1 · 2 · 3 · 4 |
| 3 | 1,14 · 2 · 2,86 · 4 | 0,93 · 2 · 3,07 · 4 |
| 10 | 1,26 · 2,19 · 3,23 · 4,11 | 0,78 · 1,75 · 2,89 · 3,67 |
| 1000 | 1,26 · 2,19 · 3,23 · 4,11 | 0,72 · 1,67 · 2,81 · 3,56 |

Las parejas se acomodan enseguida; las espejadas siguen bajando muy despacio, porque son las que sienten la punta.

**Dónde pararse.** En la base y en la punta las espejadas valen cero: ahí el murciélago no las oye nunca, aunque estén sonando. Le alcanza con correrse al costado.

**La ventana en Janax** ([`anillo.py`](../janax/anillo.py), [`anillo.txt`](../janax/anillo.txt)) deja elegir los pisos, el lugar del murciélago y para dónde grita.
El programa sólo sabe el ancho de cada piso; escucha cinco vueltas y canta las notas que encontró, las parejas a la derecha y las espejadas a la izquierda.

![El anillo con seis pisos](anillo-dos-torres.png)

**Comprobado.** Dos cuentas separadas, piso por piso y con una red de celdas, dan las mismas notas ([`anillo_medir.py`](../janax/anillo_medir.py)). Catorce viajes de la
ventana terminan con las mismas celdas que numpy, y cada nota oída cae a menos de 0,035 de la exacta. Destellos: 0,4 % del bloque en el peor de los tres casos
medidos, contra 25 %. Se midió el volumen en los parlantes. Usa 15 % de un núcleo, y 1 % cuando termina.

**La segunda melodía sonaba distinta.** Lo oyó el Capitán: nunca se soltaban las notas, y las viejas quedaban debajo de las nuevas. Ahora cada melodía suelta todo antes
de empezar, y una prueba exige que dos gritos iguales den los mismos sonidos. El canto va por tiempo y no por cuadros. Los golpes de cada paso de la onda siguen a la
pantalla, y entre una vuelta y otra se pueden correr hasta medio segundo.

**Límites.** Es una simulación de ondas en tubos que se angostan, física conocida; no se buscó si alguien ya estudió este anillo. Que un tramo deje pasar todo cuando le caben justo medias ondas también es conocido. La forma es una construcción nuestra, distinta de la torre
donde todos los hilos están en cada punto, y no dice que exista en el mundo. Los pisos infinitos no se miden: se deducen de la tendencia y de la suma de estorbos.

### La hormiga y lo que deja (idea del Capitán)

> *"La hormiga tiene un lugar por donde sale el desperdicio, se reconfigura, y el resto se usa de base para otra estructura."*

La hormiga es un golpe corto que da vueltas al anillo en un solo sentido. Lo que rebota en cada puerta es lo que deja ([`janax/anillo_hormiga.py`](../janax/anillo_hormiga.py)).

**El resto es otra hormiga.** En la primera puerta cruza 8/9 de la energía y rebota 1/9, y ese rebote tiene **exactamente la misma forma**, con un tercio de la altura y en
sentido contrario. No falta ni sobra nada: en 150 vueltas el total cambia menos de una parte en 10¹³.

**Se rearma según los pisos.** Parte de la hormiga original que hay al completar cada vuelta:

| Pisos | Vuelta 1 | Vuelta 3 | Mejor regreso en 150 vueltas |
|---:|---:|---:|---|
| 1 y 2 | 100 % | 100 % | 100 %, en todas |
| 3 | 81 % | 17 % | **99,9 %, en la 14** |
| 4 | 66 % | 4 % | 82 %, en la 93 |
| 6 | 52 % | 1,2 % | 52 %, en la 1 |
| 10 | 13 % | 0,3 % | 13 %, en la 1 |

Con tres pisos vuelve porque catorce veces cada nota da casi un número entero. Sus notas tienen fórmula, cos(*w*π/2) = −2/9 y 1/9, y por eso nunca vuelve
exacta aunque se acerque tanto como se quiera: está en [el informe para Yui](hormiga-para-yui.md). Con más pisos los restos siguen todos ahí, repartidos.

**Alimentada, se queda quieta.** Si en cada vuelta pierde un décimo de la altura (número elegido, no medido) y recibe una hormiga nueva, llega a una forma que se repite, y lo que entra es igual a lo
que sale. Si se le saca un bocado, en diez vueltas le falta la octava parte del daño, y en cuarenta casi nada. Sin comida, en cuarenta vueltas le queda 0,02 %. Con diez pisos la forma
que se sostiene se parece poco a la comida: 0,44 de 1.

**Límites.** No hay comida perpetua: la forma dura lo que dura el alimento. Que se cure sale de las reglas puestas, porque cada vuelta olvida un décimo. La onda no decide ni busca nada; "hormiga"
es una manera de nombrarla. La onda que rebota en un cambio de ancho es física conocida.

### La cadena de hormigas (idea del Capitán)

Ocho anillos iguales en fila. La primera hormiga recibe una comida por vuelta y cada una de las otras come sólo lo que le pasa la anterior. En cada vuelta un anillo entrega el 19 % de su energía
(número elegido). El roce, cuando lo hay, se lleva su parte y no se la da a nadie. La cuenta de energía cierra en doce decimales ([`janax/anillo_cadena.py`](../janax/anillo_cadena.py)).

**Sin roce, la cadena no se acaba.** Una vez que se estabiliza, las ocho reciben la misma comida entera. **Con roce, depende de cuánto guarda cada una:**

| Pisos | Guarda la primera, sin roce | Le llega a la octava, roce 1 % | Roce 5 % |
|---:|---:|---:|---:|
| 2 | 19 comidas | 26 % | 0,1 % |
| 3 | 9,65 | 61 % | 39 % |
| 10 | 1,2 | **93 %** | **80 %** |

El roce cobra por lo que se tiene: lo que una hormiga le saca a la siguiente es el roce por lo que guarda. La que acumula mucho corta la cadena; la que guarda poco deja pasar.

Con dos pisos todas las hormigas tienen la misma forma. Desde tres, cada una toma la suya: con diez, la octava se parece a la comida original 0,06 de 1, sin roce.

**Límites.** Para sostener la cadena hay que reponer justo lo que se lleva el roce. Que las diferencias entre pisos sean tan grandes depende también de que la comida llegue una vez por vuelta: con uno o dos
pisos cae siempre a tiempo sobre la hormiga entera, y con diez, no. Comparar esto con hormigas o bosques de verdad es una imagen, no un resultado.

### Las respuestas de Yui sobre la hormiga, y la hamaca

Yui (ChatGPT) contestó lo que le pedimos. Se rehízo con código propio, sin ejecutar el suyo ([`janax/anillo_regreso.py`](../janax/anillo_regreso.py)).

**Por qué vuelve.** Dedujo los pesos 27/154 y 27/80 que aquí se habían encontrado ajustando. Su fórmula para tres pisos es igual, fracción por fracción, a la cuenta sin redondeo en las vueltas 0 a 24.
Con cuatro pisos explica la vuelta 93 (82,0948 %) y encuentra una mejor: la **664.929, con 97,5097 %**. Las dos salen también de nuestra red, igual que la 83.491 de tres pisos (99,9995 %), que antes
teníamos sólo por fórmula. También predijo que dos hormigas juntas vuelven distinto si van iguales (0,7354 de parecido tras una vuelta) o al revés (0,8915). La red da eso.

**La cadena larga.** Lo que le llega a cada hormiga, con el 19 % entregado por vuelta:

| Pisos | 8ª, roce 1 % | 8ª, roce 5 % | 100ª, roce 1 % | 100ª, roce 5 % |
|---:|---:|---:|---:|---:|
| 3 | 61,4 % | 39,3 % | 25,5 % | 4,5 % |
| 4 | 72,2 % | 49,1 % | 35,4 % | 10,0 % |
| 10 | 93,2 % | 79,6 % | 65,1 % | 32,4 % |
| 320 | 97,0 % | 88,2 % | 76,3 % | 43,8 % |

Con más pisos llega más, pero hay un techo cerca de 97,05 % para la octava con 1 % de roce (estimación de Yui; nosotros llegamos hasta 320 pisos). Con cualquier roce, una cadena sin fin se apaga.

**La hormiga que cambia de tamaño.** Es la primera frase del Capitán: "crece con la parte y decrece con la parte". Se midió en un solo piso cerrado que se achica a la mitad y vuelve, no en la torre entera.
Al achicarse, la hormiga conserva la forma y **su energía se duplica**. Al agrandarse la devuelve. Lo paga y lo cobra quien mueve el piso.

- Si el ancho del hilo no cambia, la cuenta vuelve siempre a 1, a cualquier velocidad.
- Si el ancho cambia junto con el largo y se hace despacio, también. Si se hace rápido, no: la onda de prueba de Yui vuelve con 1,454 y la hormiga, con 1,006.

**La hamaca (medido aquí).** Repetido rápido, ese sobrante se acumula: en doce idas y vueltas la hormiga tiene **87,5 veces** su energía, con redes de tres finuras (87,71, 87,53 y 87,49). No crece toda, sino
una sola nota, la que está afinada con el vaivén: la segunda, que puede multiplicarse por 2,327 en cada ida y vuelta. Al doble de lento le toca a la primera; a un cuarto de esa velocidad, a ninguna.
Es como una hamaca, que sólo sube si se la empuja a su ritmo. Empujada a destiempo frena: una onda parada puede volver con 0,40 o con 2,54 según cuándo la agarre.

**Límites.** No es comida gratis: toda esa energía la pone quien mueve el piso. Además, lo que crece es esa nota y no la forma de la hormiga. Falta la torre con puertas que se mueven. El empuje a ritmo es
física conocida (resonancia paramétrica).

### De afuera hacia adentro y de adentro hacia afuera: la hormiga vuelve al 100 %

El Capitán no se conformó con 97,5 %: "¿cuándo nos hemos conformado?". Su regla es ir de adentro hacia afuera, de afuera hacia adentro, y buscar lo que une a ambos.

La hormiga sale y se rompe en cada puerta. En un instante, todos los restos se dan vuelta en el lugar donde están y siguen con las mismas reglas de siempre. **Vuelven a armar la hormiga entera**, mirando
para el otro lado ([`janax/anillo_ida_vuelta.py`](../janax/anillo_ida_vuelta.py)).

| Pisos | Vueltas de ida | Se parece a la hormiga antes de girar | Después de volver |
|---:|---:|---:|---:|
| 4 | 93 | 82,09 % | **100 %** |
| 4 | 7 | 8,98 % | **100 %** |
| 10 | 60 | 0,01 % | **100 %** |

No es un redondeo. Con fracciones, para 3 y 4 pisos, queda exactamente 1 en una sola celda y cero en todas las demás. Vale para cualquier cantidad de pisos y en cualquier momento, porque cada puerta
deshace al revés lo que hizo: ningún resto se había perdido. En la red, darse vuelta es sólo cambiar el ahora por el antes, y no agrega energía.

- **Con roce parejo**, la forma vuelve igual al 100 %, pero más chica: tras 93 vueltas de ida y 93 de vuelta le queda 15,4 % de la energía con 1 % de roce, y 0,007 % con 5 %.
- **Tienen que girar todos.** Con diez pisos y 60 vueltas, si gira sólo lo que lleva el 55 %, el 70 % o el 90 % de la energía, vuelve el 11 %, el 43 % o el 94 % (un solo sorteo de lugares por caso).

**Sola, sin que nadie la gire, también mejora con paciencia.** Con cuatro pisos:

| Vuelta | Vuelve |
|---:|---:|
| 664.929 | 97,51 % |
| 687.688.359 | 99,84 % |
| 48.919.259.431.273 | 99,998 % |
| 107.226.191.696.664.085.057.276.765 | 99,9999997 % |

Se buscaron achicando desde las dos puntas una red de números enteros, así que puede haber vueltas anteriores igual de buenas. La tercera se rehízo por otro camino, con la tabla completa de la torre, y da
lo mismo; la última es sólo por fórmula. Exacta no puede ser nunca: haría falta que los cosenos de sus notas dieran números que esas fracciones no permiten.

**Límites.** El 100 % exacto pide que alguien haga girar todos los restos a la vez. Aquí es una orden en la cuenta, no un aparato. Que las ondas se puedan desandar es física conocida (inversión temporal).

### ¿Qué restos conviene girar primero? (hallazgo de Yui)

Yui (ChatGPT) preguntó qué pasa si gira sólo la mitad de los lugares, y encontró cuáles importan más. Con diez pisos y 60 vueltas, sus números salen iguales con nuestra red
(`python janax/anillo_ida_vuelta.py parte`):

| Qué mitad gira | Invirtiendo la pendiente (Yui) | Invirtiendo el movimiento (nosotros) |
|---|---:|---:|
| Desde la base | 27,61 % | 12,04 % |
| Los de más energía | 73,94 % | 76,49 % |
| **Los de mayor diferencia entre los dos sentidos** | **90,29 %** | **87,49 %** |
| Todos | 100 % | 100 % |

**La regla de Yui es la mejor posible.** Lo que se pierde es una suma, un término por cada lugar que no gira, así que conviene girar primero los términos más grandes. Vale mientras lo recuperado quede con su
signo, como en todos estos casos.

**Por qué hay dos columnas.** Una onda en un lugar tiene pendiente y movimiento, y para que desande el camino alcanza con invertir una de las dos cosas. Con todos los lugares da lo mismo. Con una parte, no: si se
invierte el movimiento, los lugares quietos no hace falta tocarlos; si se invierte la pendiente, los que no hace falta tocar son los planos.

**Cuántos hacen falta.** Con diez pisos, para volver al 90 % hay que girar cerca de la mitad de los 1.024 lugares, y para el 99,9 %, unos 900.

La ventana `Hormiga.html` de Yui se probó en el navegador: los botones, la ida, el giro de la mitad y el regreso dan lo que dice su informe. **Con diez pisos destella de más:** según nuestro medidor
llega a 44 % del bloque en la vuelta 60, y a 33 % en la velocidad más lenta. El límite es 25 %. Antes de compartirla conviene calmarla.

### La ventana: la hormiga vuelve a casa

En Janax ([`hormiga.py`](../janax/hormiga.py), [`hormiga.txt`](../janax/hormiga.txt)). La hormiga sale, se rompe en cada puerta y se desparrama. Se toca «¡A casa!» y los restos vuelven. Se eligen los pisos,
las vueltas, cuántos restos giran y cuáles primero, con la regla de Yui. Antes de girar, dice cuánto va a volver. Se puede girar en cualquier instante, sin completar una vuelta.

![La hormiga después de sesenta vueltas, antes de girar](hormiga-vuelve.png)

**Vuelve sin perder una sola unidad.** El programa usa números enteros. En cada puerta suma a las dos ondas un tercio de su diferencia, con redondeo y todo, y al volver resta exactamente lo mismo. Después de
60 o 93 vueltas de ida y otras tantas de regreso, las 1.024 celdas quedan iguales a las del comienzo.

**Comprobado.** Quince viajes terminan con los mismos números que una cuenta aparte en numpy ([`hormiga_pruebas.py`](../janax/hormiga_pruebas.py)), y girando la mitad salen los tres porcentajes de Yui: 90,29,
73,94 y 27,61. Destellos: 2,1 % del bloque en el peor de los dos viajes medidos, contra 25 %. Se midió el volumen en
los parlantes al girar y al llegar. Usa cerca de 20 % de un núcleo mientras camina, y nada cuando espera.

## Que nadie se sienta mal al mirar (pedido del Capitán)

Las imágenes que destellan pueden provocar crisis en personas fotosensibles. El Capitán vio que los gráficos iban demasiado rápido y pidió cuidarlo. Se midió
todo lo que se mueve con [`janax/destellos.py`](../janax/destellos.py), según el criterio de destellos generales de WCAG 2.3.1: no más de tres por segundo en más
de un cuarto de un bloque de 341 × 256. El medidor es más estricto que la norma, porque suma zonas que no destellan a la vez.

| Qué | Antes | Ahora |
|---|---:|---:|
| Tejido dimensional | 100 % | 0 % |
| La dimensión 7 | 99,7 % | 0,2 % |
| Dimensiones que se arman | 58,2 % | 0 % |
| `nube-viva.gif` | 70,8 % | 2,1 % |
| `nube-real.gif` | 31,4 % | 0,4 % |
| La torre que suena, con un hilo | 33 % | 0 % |
| Geometría en movimiento, la página | 27,8 % | 13,8 % |

Es la parte del bloque que destella más de tres veces por segundo; el límite es 25 %. Las demás ventanas ya estaban por debajo de 10 %.

Los remedios: en las figuras y en el tejido cada punto cambia de color de a poco, como una estela, y así no destella aunque la figura se sacuda con el mouse.
La torre muestra su onda en cámara lenta, y la que se escucha corre aparte. En la página, el contorno se ve más tenue cuanto más rápido gira. Las animaciones
tienen las mismas imágenes, al doble de tiempo.

**No es un certificado.** No se midió el rojo saturado, que la norma trata aparte, ni se probó con personas. Quien sea fotosensible debe tener cuidado igual.
Las versiones ya archivadas en Zenodo conservan las animaciones viejas.
