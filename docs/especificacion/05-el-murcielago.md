# 05. Piso 6: el murciélago (ecolocalización exacta y mapa)

## Alcance

Este capítulo especifica el piso 6 del paquete `tejido`, implementado en `tejido/murcielago.go` y verificado en
`tejido/murcielago_test.go`, junto con su consumidor en el programa de demostración `cmd/tejido/mapa.go`:

- `PrimerEco(sin, con, src, T)`: el primer paso en que la probabilidad de retorno de un caminante perezoso difiere
  entre un organismo de referencia y uno plegado (`tejido/murcielago.go:22-34`).
- El tipo `Mapa` (`tejido/murcielago.go:36-44`).
- `Ecolocar(base, con, corte)`: el mapa de distancias de una rebanada z = corte y la localización de los pliegues a
  partir de la forma de los mínimos (`tejido/murcielago.go:46-105`).
- `Volar(base, con, cortes)`: la unión de las vistas de varias rebanadas (`tejido/murcielago.go:107-128`).
- `pisoMurcielago`, `aciertos`, `falsos`, `lamina` y `abs` en `cmd/tejido/mapa.go:11-137`.

El capítulo no especifica la construcción del organismo ni el caminante (`Red`, `Toro`, `Calor`, `avanzar`,
`PalabraVenn`, `OrganismoVenn`, `PlieguesVenn`, en `tejido/organismo.go`); esas piezas pertenecen al capítulo del
piso 5 (`04-*.md`) y aquí sólo se resume lo que el murciélago supone de ellas. Los pisos 7 a 9 (nudo, vórtice,
circuito) se tratan en los capítulos hermanos listados en `00-indice-y-arquitectura.md`; el uso del término
"murciélago" en `cmd/tejido/vortice.go:27` pertenece al piso 8 y no usa este código. Los pisos 1 a 4 están en
`01-f1-y-la-superficie.md`, `02-positividad-de-weil.md` y `03-la-cadena.md`.

Todas las rutas son relativas a la raíz del repositorio (módulo `github.com/nicoconvoz/Hiperespacio`, `go.mod:1`).
El resultado medido de referencia es el hallazgo H4 (`docs/HALLAZGOS.md:206-259`).

## Definiciones y notación

| Símbolo | Significado |
|---|---|
| L | Lado del toro base; `base.lado` (`tejido/organismo.go:24`, `tejido/estrategia.go:14`). |
| G₀ = (ℤ/L)³ | Toro base de vecinos más próximos, construido por `Toro(L, 3)` (`tejido/organismo.go:43-60`). |
| n = L³ | Número de sitios de la base, `base.N()` (`tejido/organismo.go:28`). |
| índice de sitio | s = x + L·y + L²·z, con x, y, z ∈ [0, L) (`tejido/murcielago.go:58-61`). |
| F ⊂ [0, n) | Conjunto de pliegues: sitios k de la base unidos por un puente A_k — B_k, entregados por `PlieguesVenn` (`tejido/organismo.go:211-254`). |
| `con` | Organismo plegado: dos copias A (índices 0..n−1) y B (índices n..2n−1) de G₀ más los puentes k — n+k, k ∈ F (`tejido/organismo.go:189-209`). |
| `sin` ("silencio") | El mismo organismo sin puentes: `OrganismoVenn(base, PalabraVenn{})` (`tejido/estrategia.go:13`); con `Regiones = 0`, `PlieguesVenn` devuelve `nil` (`tejido/organismo.go:215-217`). |
| ‖a − b‖ | Distancia de saltos en el toro (métrica ℓ¹ con vuelta), ‖a − b‖ = Σ_j min(|a_j − b_j|, L − |a_j − b_j|); implementada en la prueba como `distToro` (`tejido/murcielago_test.go:8-25`). |
| d(s) | Distancia al pliegue más cercano: d(s) = min_{k∈F} ‖s − k‖. |
| D(s) | Distancia registrada en el mapa: D(s) = max(d(s), 1) (`tejido/murcielago.go:40`). |
| P_s^G(t) | Probabilidad de retorno a s en el paso t del caminante perezoso sobre G, tal como la computa `Calor` en float64 (`tejido/organismo.go:103-116`). |
| E(s) | Primer eco: min{t ∈ [1, T] : P_s^sin(t) ≠ P_s^con(t)}, o 0 si no existe (`tejido/murcielago.go:26-34`). |
| corte | Altura z de la rebanada desde la que se escucha; se reduce módulo L (`tejido/murcielago.go:59`). |
| pie | Celda (x, y) de la rebanada cuya columna contiene un pliegue. |

Caminante perezoso (`tejido/organismo.go:118-131`): en cada paso, cada sitio u conserva p(u)/2 y reparte p(u)/2 en
partes iguales entre sus deg(u) vecinos:

    p_{t+1}(v) = p_t(v)/2 + Σ_{u ~ v} p_t(u) / (2·deg(u)).

En G₀ con L ≥ 3 todo sitio tiene grado 6; en `con`, un pliegue k tiene grado 7 en la copia A y su gemelo n+k grado 7
en la copia B.

## 1. Fundamento: la ley del primer eco

### 1.1 Enunciado

Para todo sitio s de la copia A del organismo,

    E(s) = 2 · max(d(s), 1)    siempre que 2·max(d(s), 1) ≤ T,

(`tejido/murcielago.go:7-11`, `docs/HALLAZGOS.md:216-223`), y E(s) = 0 si F = ∅, porque entonces `sin` y `con` son
idénticos y `PrimerEco` devuelve 0 (`tejido/murcielago.go:22-24`, `:33`).

### 1.2 Argumento

1. El caminante avanza a lo sumo un salto por paso, así que p_t(k) = 0 para t < ‖s − k‖, en las dos redes.
2. Mientras p_t(k) = 0 para todo k ∈ F, `avanzar` saltea esos sitios (`tejido/organismo.go:123-125`) y las dos
   cuentas ejecutan exactamente las mismas operaciones de punto flotante en el mismo orden: el recorrido es por
   índice de sitio u (`tejido/organismo.go:122`) y las listas de adyacencia de la copia A coinciden en orden, porque
   `OrganismoVenn` inserta primero todas las aristas de la base y después los puentes (`tejido/organismo.go:197-207`),
   y `unir` agrega al final (`tejido/organismo.go:30-41`).
3. La primera diferencia nace cuando la masa **sale** de un pliegue k: en `con` cada vecino recibe p(k)/14 en lugar de
   p(k)/12 (grado 7 contra 6), y aparece masa en n+k. Si la masa llega a k en t = d_k = ‖s − k‖, la diferencia
   aparece en los vecinos de k en t = d_k + 1. El sitio k mismo no cambia: q(k) = p(k)/2 y lo que recibe de sus
   vecinos usa los grados de ellos.
4. Desde un vecino de k a distancia d_k − 1 de s faltan d_k − 1 saltos para volver: E(s) = d_k + 1 + (d_k − 1) = 2d_k
   para d_k ≥ 1. Si d_k = 0 (s es pliegue), los vecinos difieren en t = 1 y vuelven en t = 2. De ahí 2·max(d, 1).
5. En aritmética exacta la diferencia en t = 2d es no nula: la contribución de los caminos geodésicos
   s → k → vecino → s se multiplica por 1/14 en vez de 1/12, con el mismo signo para todos ellos.

Consecuencia directa: E(s)/2 = max(d, 1), y d = 0 y d = 1 son indistinguibles por un solo eco
(`docs/HALLAZGOS.md:227-230`); la ambigüedad se resuelve por la forma del pie en el mapa (§3.3).

La predicción original, registrada antes de correr, era 2d + 1 y se corrigió antes de la ejecución
(`docs/HALLAZGOS.md:227-230`; el texto pre-registrado que quedó en la prueba está en
`tejido/murcielago_test.go:41-45`).

## 2. `PrimerEco`

### 2.1 Contrato

`func PrimerEco(sin, con *Red, src, T int) int` (`tejido/murcielago.go:26`).

- Entradas: dos redes con el mismo número de sitios, un sitio de origen `src` ∈ [0, N) y un horizonte T ≥ 1.
- Salida: el menor t ∈ [1, T] con `ps[t] != pc[t]`, o 0 si no hay ninguno (`tejido/murcielago.go:28-33`).
- Precondiciones no verificadas por el código: `src` < min(`sin.N()`, `con.N()`) (si no, `Calor` hace pánico en
  `p[src] = 1`, `tejido/organismo.go:108`); semánticamente `sin` debe ser el mismo cuerpo que `con` sin puentes. El
  código no exige `sin.N() == con.N()`: cada `Calor` reserva sus propios vectores de tamaño `g.N()`
  (`tejido/organismo.go:106-107`) y la comparación recorre `ps[t]` y `pc[t]`, ambos de longitud T + 1. La igualdad es bit a bit (`!=` sobre float64,
  `tejido/murcielago.go:29`), sin tolerancia; ese es el diseño, justificado en §1.2 punto 2
  (`tejido/murcielago.go:24-25`).

### 2.2 Algoritmo

1. `ps := Calor(sin, src, T)`, `pc := Calor(con, src, T)` (`tejido/murcielago.go:27`): dos vectores de T + 1 valores
   P(0..T).
2. Barrido t = 1..T devolviendo el primer índice distinto (`tejido/murcielago.go:28-32`).
3. Devuelve 0 si no hubo diferencia (`tejido/murcielago.go:33`).

### 2.3 Complejidad

Cada `Calor` hace T pasos de `avanzar`, cada uno O(N + Σ deg) (`tejido/organismo.go:110-131`). Para el organismo de
2n sitios sobre G₀, Σ deg = 12n + 2|F|, así que `PrimerEco` cuesta Θ(T·n) en tiempo con constante ≈ 2·(2n + 12n)
operaciones por paso. Memoria: dos vectores de 2n float64 por `Calor` más la salida de T + 1 valores
(`tejido/organismo.go:106-109`), es decir Θ(n + T). No hay corte temprano: los T pasos se computan completos aunque el
eco llegue antes.

### 2.4 Determinismo

Sin aleatoriedad. Dadas las mismas redes, el resultado es idéntico en cualquier plataforma que respete IEEE-754 doble
precisión sin contracción FMA en `avanzar` (supuesto de este documento; no verificado en otras arquitecturas).

### 2.5 Pruebas

`TestFirstEchoIsTwiceTheDistance` (`tejido/murcielago_test.go:46-60`): toro 7³ (`Toro(7, 3)`), palabra Venn
`{VennComunes, CritDisperso, Cantidad: 5}`, T = 40, y para **cada** uno de los 343 sitios de la copia A compara
`PrimerEco` con 2·max(d, 1) (`tejido/murcielago_test.go:56`). La distancia de verdad se calcula con `distToro`
(`tejido/murcielago_test.go:8-25`), y los pliegues de verdad se extraen de la adyacencia del organismo con
`escondidos` (`tejido/murcielago_test.go:27-39`): buscan las aristas k — n+k en lugar de usar la lista de
`PlieguesVenn`, aunque el organismo mismo se construye con ella (`tejido/organismo.go:205-207`); un error en
`PlieguesVenn` afectaría por igual al organismo y a la verdad. Resultado registrado: la ley
se cumplió en los 343 lugares sin excepción (H4, `docs/HALLAZGOS.md:225-226`).

## 3. `Mapa` y `Ecolocar`

### 3.1 El tipo `Mapa`

`tejido/murcielago.go:38-44`:

| Campo | Contenido |
|---|---|
| `Lado` | L de la base. |
| `Corte` | Altura z escuchada (sin reducir módulo L; se guarda el argumento tal cual, `tejido/murcielago.go:62`). |
| `D` | L² enteros; `D[x + L·y]` = D(x, y, corte) o el centinela 2³⁰ si no hubo eco (`tejido/estrategia.go:17-19`). |
| `Pliegues` | Pliegues localizados, como índices de sitio de la base. |
| `Escuchas` | Ecos gastados (llamadas a `PrimerEco`). |
| `Vistas` | Sólo lo llena `Volar`: una `Mapa` por rebanada. |

### 3.2 Contrato de `Ecolocar`

`func Ecolocar(base *Red, con *Red, corte int) Mapa` (`tejido/murcielago.go:48`).

- `base` debe ser un toro tridimensional construido por `Toro(L, 3)`: el índice de sitio usa L² · z
  (`tejido/murcielago.go:60`) y `base.lado` (`tejido/estrategia.go:14`). No se verifica `base.dim == 3`, ni que la
  base sea un toro: si `base.lado == 0` (por ejemplo una `Red` de `Producto` u otra que no venga de `Toro`), `sitio` y
  `d` dividen por cero en `x%L` (`tejido/murcielago.go:59`, `:70`) y la función hace pánico.
- `con` debe ser `OrganismoVenn(base, w)` para alguna palabra w; el silencio se reconstruye internamente
  (`tejido/estrategia.go:13`).
- `corte` es cualquier entero; se reduce módulo L al indexar.
- Horizonte fijo T = 2·(⌊3L/2⌋ + 1) (`tejido/estrategia.go:14`). Como el diámetro de (ℤ/L)³ es 3·⌊L/2⌋ ≤ ⌊3L/2⌋,
  T ≥ 2·(diámetro + 1) y todo pliegue de la base es audible desde cualquier sitio. Para L = 15, T = 46.

### 3.3 Algoritmo

**Fase 1: escucha de la rebanada** (`tejido/murcielago.go:63-69`). Para cada (x, y) ∈ [0, L)², en orden y mayor,
x menor:

    D(x, y) = E(sitio(x, y, corte)) / 2      si E ≠ 0,
            = 2³⁰                            si E = 0.

Por la ley del §1, D(x, y) = max(d(x, y, corte), 1). La función auxiliar `escuchar` incrementa `Escuchas` en cada
llamada (`tejido/murcielago.go:63`), incluidas las de la fase 2.

**Fase 2: lectura de los pies** (`tejido/murcielago.go:70-103`). Con acceso periódico
d(x, y) = D[(x mod L) + L·(y mod L)] (`tejido/murcielago.go:70`), para cada celda con valor v y sus cuatro vecinos
planares (x±1, y), (x, y±1) (`tejido/murcielago.go:74`), sea `unos` la cantidad de vecinos con valor 1
(`tejido/murcielago.go:75-79`). Se aplica el primer caso que corresponda (`tejido/murcielago.go:84-101`):

| Caso | Condición | Interpretación | Eco extra | Pliegue registrado |
|---|---|---|---|---|
| A | v ≥ 2 y los cuatro vecinos > v (mínimo estricto) (`:85`) | todos los pliegues más cercanos están en la columna, a altura ±v | `escuchar(x, y, corte + 1)` (`:87`) | si el eco extra da v − 1: (x, y, corte + v); si no: (x, y, corte − v) (`:87-91`) |
| B | v = 1 y `unos` = 4 (cruz de cinco unos) (`:92`) | pliegue en la rebanada | ninguno | (x, y, corte) (`:93`) |
| C | v = 1 y `unos` = 0 (un uno aislado) (`:94`) | pliegue a altura ±1 | `escuchar(x, y, corte − 1)` (`:96`) | si el eco extra da 2: (x, y, corte + 1); si no: (x, y, corte − 1) (`:95-100`) |

Las celdas con v = 1 y entre uno y tres vecinos en 1 (los brazos de una cruz) y las que no son mínimo estricto se
ignoran. La variable `menor` (`tejido/murcielago.go:75`, `:80-82`) es redundante con la condición estricta del caso A,
que ya la implica.

Justificación geométrica de los casos (`tejido/murcielago.go:13-20`, `docs/HALLAZGOS.md:232-236`):

- Caso A. Si el pliegue más cercano a (x, y, corte) tuviera desplazamiento planar no nulo, moverse un paso en el plano
  hacia él reduciría d en 1, y ese vecino tendría valor ≤ v, contra la hipótesis. Luego todo pliegue a distancia v
  está en la columna, a altura +v o −v. El eco desde (x, y, corte + 1) da v − 1 si hay un pliegue en corte + v;
  si no, da v o más, porque todo pliegue fuera de la columna está a v + 1 o más del pie (corregido en H11).
- Caso B. Un pliegue en (x, y, corte) produce D = max(0, 1) = 1 en el centro y D = 1 en los cuatro vecinos planares.
- Caso C. Un pliegue en (x, y, corte ± 1) produce D = 1 en el centro y D = 2 en los vecinos planares. El eco desde
  (x, y, corte − 1) vale 1 si el pliegue está abajo (d = 0) y 2 si está arriba (d = 2).

**Orden de salida.** `Pliegues` queda en orden de barrido de la rebanada (y mayor, x menor). Dentro de una vista no
hay duplicados: cada celda registra a lo sumo un sitio, de su propia columna.

### 3.4 Invariantes

- `len(m.D) == L²` y cada entrada es max(d, 1) ∈ [1, 3⌊L/2⌋] o 2³⁰ (si F = ∅).
- `m.Escuchas == L² + (número de celdas en los casos A o C)`: cada uno de esos casos gasta exactamente un eco extra.
- Una vista sólo registra pliegues en columnas que son mínimo estricto (caso A) o pie de cruz o de uno aislado.
- Si F = ∅, todas las celdas valen 2³⁰, ninguna es mínimo estricto y `Pliegues` queda vacío.

### 3.5 Complejidad

Tiempo: (L² + e)·Θ(T·n), con e ≤ L² ecos extra, T = Θ(L) y n = L³; en total Θ(L⁶) por rebanada. A esto se suma la
reconstrucción del silencio, Θ(n) (`tejido/estrategia.go:13`), y el silencio se recalcula en cada eco porque
`PrimerEco` llama a `Calor(sin, ...)` (`tejido/murcielago.go:27`). Como cada eco usa un `src` distinto, un caché por
`src` no ahorra; compartir un único silencio entre fuentes por simetría del toro rompería la igualdad bit a bit del
§1.2 punto 2, porque `avanzar` suma en orden de índice de sitio (`tejido/organismo.go:122-129`) y ese orden, relativo
a `src`, cambia con `src`.
Memoria: Θ(n) para el silencio, Θ(n + T) transitoria por eco, Θ(L²) para `D`.

### 3.6 Determinismo

Sin semillas ni aleatoriedad. La fase 1 convierte el eco con división entera `t / 2` (`tejido/estrategia.go:20`), que
es exacta sólo porque la ley garantiza t par; si la ley fallara (Límite 2), un t impar se truncaría sin aviso.
El organismo de las pruebas y del programa usa `CritDisperso`, cuyo orden es el hash
multiplicativo fijo k·2654435761 mod 2³² (`tejido/organismo.go:226-227`) con desempate por índice
(`tejido/organismo.go:236-239`) y truncamiento a `Cantidad` (`tejido/organismo.go:250-252`).

## 4. `Volar`

### 4.1 Contrato

`func Volar(base *Red, con *Red, cortes []int) Mapa` (`tejido/murcielago.go:112`). Mismas precondiciones que
`Ecolocar` para cada elemento de `cortes`.

Salida: una `Mapa` con `Lado` = L, `Escuchas` = suma de las vistas, `Vistas` = las vistas en el orden de `cortes`, y
`Pliegues` = unión sin repetición de los pliegues de cada vista, en orden de primera aparición
(`tejido/murcielago.go:113-127`). Con `cortes` vacío devuelve la `Mapa` cero (`Lado` = 0, sin vistas). `D` queda
`nil` y `Corte` en 0: el mapa de distancias de cada rebanada está sólo en
`Vistas[i].D`.

### 4.2 Algoritmo

Para cada corte c: `m := Ecolocar(base, con, c)`, acumular `Escuchas`, agregar `m` a `Vistas` y agregar a `Pliegues`
cada k aún no visto (conjunto `visto`, `tejido/murcielago.go:113`, `:120-125`).

### 4.3 Motivo: el eclipse

Desde una sola rebanada, un pliegue lejano en la columna (x, y) no produce un mínimo estricto si otro pliegue está
más cerca de alguna celda vecina, o de la misma celda: cada eco sólo informa del más cercano
(`tejido/murcielago.go:107-109`). Escuchar desde otras alturas acerca la rebanada al pliegue eclipsado. La unión no
agrega falsos mientras ninguna vista individual los agregue (`tejido/murcielago.go:109-110`): la unión de conjuntos
correctos es correcta.

### 4.4 Complejidad

|cortes| veces el costo de `Ecolocar`; memoria adicional Θ(|cortes|·L²) para las vistas y Θ(|F|) para el conjunto.

### 4.5 Pruebas

`TestBatMapsEveryHiddenFold` (`tejido/murcielago_test.go:67-83`): toro 15³, palabra
`{VennComunes, CritDisperso, Cantidad: 12}`, `Volar` con cortes {2, 7, 12}; exige igualdad exacta de conjuntos entre
los pliegues hallados y la verdad de `escondidos` (`tejido/murcielago_test.go:75-82`). La igualdad implica cero
falsos en la unión y, por lo tanto, en cada vista; pero ninguna prueba examina una vista por separado. El comentario
de `Volar` ("the tests check both", `tejido/murcielago.go:110-111`) exagera la cobertura: sólo se prueba la unión.

Resultados registrados en H4 (`docs/HALLAZGOS.md:238-244`):

- Una sola rebanada (z = 7): 6 de 12 pliegues, cero falsos. La predicción pre-registrada (12 de 12) falló; los seis
  faltantes estaban eclipsados.
- Tres rebanadas (z = 2, 7, 12): 12 de 12, en el sitio exacto, cero falsos, con 691 ecos para un cuerpo de 3.375
  sitios. La cifra 691 es salida del programa; ninguna prueba ni registro la verifica. La descomposición
  691 = 3·225 + 16 (16 ecos extra entre las tres vistas) se deduce del invariante del §3.4, no se midió aparte.

El resultado de una sola rebanada no tiene prueba automática: sólo lo imprime el programa (§5).

## 5. Programa de demostración: `cmd/tejido/mapa.go`

### 5.1 `pisoMurcielago`

Invocado con `go run ./cmd/tejido -piso 6` (`cmd/tejido/main.go:36-37`) o dentro del edificio completo
(`cmd/tejido/main.go:183`). Pasos (`cmd/tejido/mapa.go:13-52`):

1. Configuración fija: L = 15, `Toro(15, 3)`, palabra `{VennComunes, CritDisperso, Cantidad: 12}`; la verdad sale de
   `PlieguesVenn` (`cmd/tejido/mapa.go:15-19`).
2. `Ecolocar` desde z = 7 e impresión de aciertos y falsos (`cmd/tejido/mapa.go:21-22`).
3. `Volar` con {2, 7, 12} e impresión de aciertos, falsos, ecos y n (`cmd/tejido/mapa.go:23-25`).
4. Volcado ASCII de la rebanada z = 7: dígito si D < 10, `.` si D ≥ 10, `*` si la celda es la columna de algún
   pliegue real a cualquier altura (`pies[k mod L²]`, `cmd/tejido/mapa.go:27-47`).
5. Escritura de la lámina en `docs/mapa-murcielago.svg`, ruta relativa al directorio de trabajo; si falla la
   escritura no se informa el error, sólo se omite el aviso (`cmd/tejido/mapa.go:49-51`).

### 5.2 `aciertos` y `falsos`

`aciertos(got, verdad)` cuenta los elementos de `got` presentes en `verdad` (`cmd/tejido/mapa.go:54-66`); cuenta
repeticiones si `got` las tuviera, lo que no ocurre con la salida de `Volar`. `falsos` es `len(got) − aciertos`
formateado como texto (`cmd/tejido/mapa.go:68-74`).

### 5.3 `lamina`

`cmd/tejido/mapa.go:76-130`. Genera un SVG con una matriz de calor por vista:

- Geometría: celda de 22, margen 60, separación 50 (`cmd/tejido/mapa.go:80`);
  ancho = 2·60 + V·L·22 + (V − 1)·50 y alto = 2·60 + L·22 + 90, con V = número de vistas (`cmd/tejido/mapa.go:81-82`).
- Color de cada celda: f = 1 − min(D, 12)/12 y rgb(20 + 200f², 40 + 120f, 90 + 60(1 − f)), truncado a entero
  (`cmd/tejido/mapa.go:100-104`). El tope 12 es una constante de presentación.
- Cada pliegue real se dibuja como anillo en su columna con su altura relativa con signo
  h = z − corte reducida a [−⌊L/2⌋, ⌊L/2⌋] (`cmd/tejido/mapa.go:107-119`).
- Se dibuja un punto relleno sólo si el pliegue fue hallado por el vuelo **y** |h| ≤ 2 (`cmd/tejido/mapa.go:120-123`):
  la lámina marca como hallado un pliegue sólo en las vistas cercanas a él, no en todas.
- `abs` es el valor absoluto entero auxiliar (`cmd/tejido/mapa.go:132-137`).

### 5.4 Reproducción

`go test ./tejido -run 'TestFirstEchoIsTwiceTheDistance|TestBatMapsEveryHiddenFold'` verifica las dos propiedades.
`go run ./cmd/tejido -piso 6` (`cmd/tejido/main.go:33-38`) o el edificio completo `go run ./cmd/tejido`
(`docs/HALLAZGOS.md:257`) imprimen las cifras de H4 y reescriben `docs/mapa-murcielago.svg`.

## Límites conocidos

1. **Requiere el silencio de referencia.** El murciélago sólo distingue eco comparando contra el mismo cuerpo sin
   pliegues; equivale a conocer la base y buscar sólo lo que cambió (`docs/HALLAZGOS.md:250-255`). No es una
   reconstrucción a ciegas de una geometría desconocida.
2. **Exactitud de punto flotante.** La ley del §1 depende de la igualdad bit a bit antes del eco (garantizada por el
   orden idéntico de operaciones) y de que la diferencia exacta en t = 2d sobreviva al redondeo al llegar a `src`. La
   magnitud de esa diferencia decrece aproximadamente como 12^(−2d) por camino geodésico, frente a una probabilidad de
   retorno del orden de t^(−3/2); para pliegues lejanos y con pocas geodésicas (por ejemplo, alineados con un eje) la
   diferencia podría quedar por debajo de un ulp. La ley sólo está verificada por prueba sobre 7³ con 5 pliegues
   (§2.5); en 15³ se verifica indirectamente a través del mapa (§4.5). No está demostrada para d arbitrario.
3. **Eclipse.** Desde una sola rebanada se pierden pliegues (6 de 12 en H4). `Volar` lo resuelve para la
   configuración probada, pero no hay criterio para elegir los cortes ni garantía de cobertura: {2, 7, 12} es la
   elección de la prueba y del programa, no un resultado general. H11 mide los planes sobre mapas al azar.
4. **Casos ambiguos de la fase 2 no tratados** (inferencias de este documento a partir del código, no observadas en
   las pruebas):
   - Caso A con pliegues a la vez en corte + v y corte − v: se registra sólo el de arriba.
   - Caso C: el eco desde corte − 1 vale 1 si hay **algún** pliegue a distancia ≤ 1 de ese sitio, no necesariamente
     en él; con el verdadero arriba produce un falso y una omisión. El caso A tenía la misma ambigüedad, y fallaba
     siempre en la altura media de un lado impar; H11 la corrigió.
   - Caso B: cuatro pliegues en los vecinos planares de una celda sin pliegue producen una cruz de cinco unos y un
     falso en el centro.
   - Mesetas (dos pliegues equidistantes que impiden el mínimo estricto) no se registran.
   Con pliegues densos estos casos se vuelven probables; las pruebas usan 5 y 12 pliegues dispersos.
5. **Sólo toros tridimensionales.** `Ecolocar` supone `dim = 3` y no lo verifica; la geometría de los casos A a C es
   la de la rebanada planar con vecinos ±x, ±y.
6. **Costo.** Θ(L⁶) por rebanada, sin corte temprano en `Calor` y recalculando el silencio en cada eco (§2.3, §3.5).
   El corte temprano no cambiaría el resultado; compartir el silencio entre fuentes sí podría cambiarlo (§3.5).
7. **Resultado de una sola rebanada sin prueba.** La cifra 6 de 12 de H4 proviene del programa, no de una prueba
   automática; tampoco el número de ecos (691) ni su descomposición en 16 ecos extra, deducida del §3.4.
8. **Lámina.** Los puntos de "hallado" se dibujan sólo para |h| ≤ 2 (§5.3), y un error de escritura del SVG se ignora
   en silencio.
9. **Sin protección de entrada en la fase 1.** La división entera `t / 2` (`tejido/estrategia.go:20`) truncaría un
   eco impar sin aviso; `Ecolocar` con una base que no es toro (`lado == 0`) hace pánico (§3.2).

## 6. Extensión: la intensidad del eco (H12)

`tejido/intensidad.go` reconstruye el conjunto exacto de pliegues F de un toro (ℤ/L)³ con L ≥ 5. Usa la
probabilidad de retorno, no el primer eco, así que no hereda los límites 3 y 4 de arriba. Sí conserva el límite 1.

| Función | Contrato |
|---|---|
| `VolarPorIntensidad(L, oido)` | Solo P₂, resolviendo dudas desde los dos lados. Puede dejar `Indeterminados`; nunca adivina. |
| `VolarCompleto(L, oido, largo)` | Agrega P₄ en las dudas que quedan. Exacto para todo F. |
| `VolarLados(L, oido, largo, lados)` | El vuelo, con cada lado activable por separado. Entra en pánico si L < 5. |
| `OidoIntensidadReal`, `OidoLargo` | `Calor(g, s, 2)[2]` y `Calor(g, s, 4)[4]`. |
| `OidoIntensidadLey` | Forma cerrada de P₂. |

**Lectura.** Con m = pliegues entre los seis vecinos, 7056·P₂ = 2058 − 7m (s ∉ F) o 2052 − 6m (s ∈ F); coinciden
solo en m = 6 (2016), y ese sitio es una *duda*.

**Decisión de una duda s.** Sus seis vecinos están en F.
1. Afuera: si para un vecino u se conocen sus otros cinco vecinos, s = m(u) − (los cinco).
2. Adentro: si un vecino de s también lee 2016, s ∈ F.
3. Eco largo: sean a ∈ [0, 12] los segundos vecinos vacíos en diagonal (dos caminos) y b ∈ [0, 6] los rectos (un
   camino). P₄(s) da, en 1/86436 sobre una constante, 7(4a + b) si s ∉ F y 288 + 6(4a + b) si s ∈ F. La suma de
   vacíos que cuentan los seis vecinos es 2a + b + 6·[s ∉ F].

**Demostración de 3.** Para igual suma, 2a + b + 6 = 2a′ + b′. La diferencia pliegue − vacío,
288 + 6(4a′ + b′) − 7(4a + b), es positiva en los 250 casos posibles, con mínimo 276.
Sin enumerar (Yui): al sustituir 4a′ = 4a + 2b + 12 − 2b′ queda 360 − 4a + 5b − 6b′ ≥ 360 − 48 − 36 = 276.
`TestNoSurroundingFitsBothAnswers` recorre todos los casos y controla esa identidad. L ≥ 5 asegura que los segundos vecinos sean distintos y que
ningún camino de 4 pasos dé la vuelta al toro.

**Pruebas** (`tejido/intensidad_test.go`): `TestStrengthLawIsTheWalker` y `TestLongEchoFormulaIsTheWalker` (las
fórmulas contra el caminante), `TestForcedDoubtIsSolved`, `TestPackedFolds`, `TestBothSidesMeet`,
`TestTwinMapsShareEveryShortEcho` (P₂ solo no alcanza) y `TestMapsMadeToBeatIt`.
