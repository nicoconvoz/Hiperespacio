# 08. El comando `cmd/tejido`, la batería de pruebas y la reproducción

## Alcance

Este capítulo especifica el programa de línea de comandos `cmd/tejido` (paquete `main`, archivos
`cmd/tejido/main.go`, `mapa.go`, `nudo.go`, `vortice.go`, `circuito.go`, `sonido.go`, `placa.go`,
`particulas.go`, `nubereal.go` y `brujula.go`: diez archivos): su única bandera, el despacho por pisos, qué calcula e
imprime cada piso, qué archivos escribe en `docs/` y con qué formato, y su costo. Especifica además la
biblioteca de trazadores `tejido/trazadores.go`, que sólo usa el piso 10 (§8.4), la batería de pruebas
versionada del paquete `tejido` (55 funciones `Test*` en doce archivos `*_test.go`, estado del commit
`c8cb8ad`), los metadatos de publicación (`go.mod`, `.zenodo.json`, `CITATION.cff`, `README.md`) y el
procedimiento de reproducción.

No especifica los algoritmos de la biblioteca, que tienen su capítulo propio: F₁ y la superficie E × E
([01-f1-y-la-superficie.md](01-f1-y-la-superficie.md)), la positividad de Weil
([02-positividad-de-weil.md](02-positividad-de-weil.md)), la cadena de sumas exponenciales
([03-la-cadena.md](03-la-cadena.md)), el organismo, la palabra Venn, el nudo y la membrana
([04-organismo-venn-nudo-membrana.md](04-organismo-venn-nudo-membrana.md)), el murciélago
([05-el-murcielago.md](05-el-murcielago.md)), el vórtice del Siete
([06-el-vortice-del-siete.md](06-el-vortice-del-siete.md)) y el circuito del Siete con el formato `.nube`
(capítulo 07). Aquí esas funciones aparecen sólo como llamadas, con los parámetros con que el comando las invoca.

Los resultados numéricos se citan exclusivamente tal como los reporta `docs/HALLAZGOS.md` (hallazgos H1 a H9).
Este capítulo no agrega mediciones propias, salvo una observación de tiempo marcada explícitamente como tal.

## Definiciones y notación

- **Piso.** Cada uno de los once experimentos que el comando ejecuta en secuencia. Los pisos 1 a 5 están
  escritos en línea dentro de `main` (`cmd/tejido/main.go:55-182`); los pisos 6 a 11 son funciones propias
  (`pisoMurcielago`, `pisoNudo`, `pisoVortice`, `pisoCircuito`, `pisoPlaca`, `pisoBrujula`; llamadas en
  `cmd/tejido/main.go:183-188`). El piso 10 tiene tres partes: `pisoPlaca` (10), `pisoParticulas` (10b) y
  `pisoNubeReal` (10c); las dos últimas las invoca `pisoPlaca` al terminar (`cmd/tejido/placa.go:71-72`).
- **Edificio.** La ejecución completa, pisos 1 a 11 en orden (`cmd/tejido/main.go:55-188`).
- **Lámina.** Archivo gráfico (SVG, PNG o GIF) escrito por el comando en `docs/`.
- **Veredicto pre-registrado.** Condición de aceptación fijada en el comentario de la prueba antes de correrla;
  la prueba la codifica como aserción. Cuando el comentario de la prueba no la declara pre-registrada, la tabla
  de §9 lo indica.
- **Instrumento / control.** Una prueba de *instrumento* verifica que el método de medida reproduce un valor
  conocido; una prueba de *control* verifica que el detector distingue un caso que debe fallar (que no es ciego).
- **Reloj del Siete.** Orden de las caras del anillo, `ordenReloj = {1, 2, 4, 8, 7, 5}`
  (`cmd/tejido/circuito.go:21`); la cara de índice j tiene tono 60·j grados (`cmd/tejido/circuito.go:150-157`).
- **Unidad de tiempo del circuito.** τ₀ = √(L₀C₀) con L₀ = 10 µH y C₀ = 1 nF; f₀ = 1/(2π τ₀) =
  1,5915494309189535 MHz (`cmd/tejido/circuito.go:16-18`). Las frecuencias impresas son f₀·√λ para cada
  autovalor λ ≥ 0 del laplaciano (`cmd/tejido/circuito.go:37`).

## 1. Módulo, dependencias y cadena de herramientas

**Contrato.** El módulo es `github.com/nicoconvoz/Hiperespacio` y declara `go 1.26.5` (`go.mod:1-3`). No
tiene directivas `require`: sólo usa la biblioteca estándar (`go.mod:1-3`; `README.md:40`). La directiva `go`
exige una cadena de herramientas ≥ 1.26.5; con una anterior, el comando `go` intentará descargar la versión
requerida según `GOTOOLCHAIN`. El código usa las funciones integradas `min` y `max` (p. ej.
`cmd/tejido/mapa.go:101`, `tejido/murcielago_test.go:54-56`), que requieren Go ≥ 1.21, condición que la
directiva ya cubre.

**Estructura.** Dos paquetes: la biblioteca `tejido/` (sin `main`) y el comando `cmd/tejido/` (sin pruebas:
`go test ./...` informa `[no test files]` para él). Todas las pruebas son pruebas internas del paquete
`tejido` (`package tejido`, p. ej. `tejido/circuito_test.go:1`), por lo que acceden a campos no exportados
(`filaCorte`, `desvio`, `L`, `m`, `V`, `c`, `ady`, `lado`, `dim`; `tejido/circuito_test.go:66-67`,
`tejido/circuito_test.go:94-98`, `tejido/murcielago_test.go:10-11`, `tejido/murcielago_test.go:32`).

## 2. `main`: bandera y despacho

**Contrato.** Una sola bandera entera, `-piso` (valor por omisión 0), con texto de ayuda «corre solo ese piso
(6 a 11); 0 = todo el edificio» (`cmd/tejido/main.go:33`).

| Valor de `-piso` | Efecto | Referencia |
|---|---|---|
| 6 | `pisoMurcielago()` y termina | `cmd/tejido/main.go:36-38` |
| 7 | `pisoNudo()` y termina | `cmd/tejido/main.go:39-41` |
| 8 | `pisoVortice()` y termina | `cmd/tejido/main.go:42-44` |
| 9 | `pisoCircuito()` y termina | `cmd/tejido/main.go:45-47` |
| 10 | `pisoPlaca()` (que a su vez llama a `pisoParticulas()` y `pisoNubeReal()`) y termina | `cmd/tejido/main.go:48-50`, `cmd/tejido/placa.go:71-72` |
| 11 | `pisoBrujula()` y termina | `cmd/tejido/main.go:51-53` |
| cualquier otro (0, 1–5, negativos, > 11) | el edificio completo, pisos 1 a 11 | `cmd/tejido/main.go:55-188` |

**Invariante.** No existe forma de ejecutar aisladamente los pisos 1 a 5: cualquier valor no listado cae en
el edificio completo, porque el `switch` no tiene rama `default` y el flujo continúa tras él
(`cmd/tejido/main.go:35-54`). El programa no valida el valor ni informa error.

**Directorio de trabajo.** Todas las rutas de salida son relativas (`"docs/..."`), p. ej.
`cmd/tejido/circuito.go:91-96`, `cmd/tejido/mapa.go:49`, `cmd/tejido/placa.go:38-40`. El comando debe
ejecutarse desde la raíz del repositorio; desde otro directorio las escrituras fallan (ver §10).

**Salida estándar.** Cada piso imprime un encabezado `== N. ... ==` y sus tablas en texto plano, en
castellano sin tildes. El formato de las líneas es el de los `fmt.Printf` citados en cada sección.

## 3. Pisos 1 a 5 (en línea en `main`)

### 3.1 Piso 1: el sótano sobre F₁

**Algoritmo** (`cmd/tejido/main.go:55-63`).
1. x ← `Punto()`; veinte veces x ← `Serie(Paralelo(x, Punto()), Paralelo(Punto(), Punto()))`
   (`cmd/tejido/main.go:56-59`).
2. Imprime x.Contar(1) y x.Dimension() (`cmd/tejido/main.go:60`), y la dimensión de `Serie(x, Recta())`
   (`cmd/tejido/main.go:61`).
3. Imprime [5]_q! evaluado en q = 4, 2, 1 (`cmd/tejido/main.go:62-63`).

**Resultado de referencia (H1).** 3.145.726 puntos, dimensión 0; con un hilo, dimensión 1; [5]_q! = 3.043.425,
9.765 y 120 (`docs/HALLAZGOS.md:23-27`).

### 3.2 Piso 2: la superficie E × E

**Algoritmo** (`cmd/tejido/main.go:65-83`). Para cada p en `PrimosBuenos(3000)`: autovalores de la matriz de
Gram 4 × 4 (`Autovalores(Gram(p))`), cuenta de autovalores > 10⁻⁹ (`cmd/tejido/main.go:72`) y
a = p + 1 − #E(F_p); acumula el máximo de a²/(4p) (`cmd/tejido/main.go:79-80`). Imprime el número de islas,
cuántas tienen exactamente una dirección positiva, y el máximo.

**Resultado de referencia (H1).** 427 de 427 islas con una sola dirección positiva; máximo a²/4p = 0,9834
(`docs/HALLAZGOS.md:36-38`).

### 3.3 Piso 3: la forma de Weil desde los primos

**Algoritmo** (`cmd/tejido/main.go:85-122`).
1. w ← `NuevaWeil(200000)` (primos hasta 2·10⁵; `cmd/tejido/main.go:86`).
2. Juez por campana: para c ∈ {14,13; 21; 25; 30,42; 40; 50}, compara la entrada 1 × 1 del lado de primos
   `w.Gram({c}, 1)` con el lado de ceros `GramCeros({c}, 1, ceros)` y acumula la máxima diferencia
   (`cmd/tejido/main.go:88-95`). `ceros` son los veinte primeros ceros de ζ con nueve decimales
   (`cmd/tejido/main.go:25-30`).
3. 41 centros equiespaciados en [10, 50] (`Centros(10, 50, 41)`, `cmd/tejido/main.go:97`); *ruido* :=
   max_{i,j} |G^primos_ij − G^ceros_ij| (`cmd/tejido/main.go:98-105`).
4. Menor y mayor autovalor de ambas formas (`cmd/tejido/main.go:106-109`).
5. Control 1: autovalores de `GramCerosConFuga(b, 1, ceros, 0.4, 30)`, un cuarteto β = ½ ± 0,4 a altura 30
   (`cmd/tejido/main.go:110-111`).
6. Control 2: para semillas 1..20, `NuevaWeilCramer(200000, semilla)`; cuenta los sorteos cuyo menor autovalor
   es < −1000·ruido y registra el peor (`cmd/tejido/main.go:113-122`).

**Determinismo.** Las veinte semillas son fijas (`cmd/tejido/main.go:114`) y alimentan
`rand.New(rand.NewSource(semilla))` (`tejido/weil.go:61`); la secuencia de `math/rand` con fuente sembrada es
reproducible entre versiones de Go.

**Resultado de referencia (H1).** Peor diferencia por campana 2,6·10⁻¹⁰; ruido de la matriz 41 × 41 8,0·10⁻¹⁰;
menor autovalor desde los primos −6,0·10⁻¹⁴; con el cuarteto fugado −0,413; Cramér rompe la positividad en 20
de 20 sorteos, el peor −2,03 (`docs/HALLAZGOS.md:50-58`).

### 3.4 Piso 4: la cadena

**Algoritmo** (`cmd/tejido/main.go:124-153`).
1. Para q = 101 y k = 2..9 imprime |S_k^camino(1)|/q^k y |S_k^estrella(1)|/q^k, con
   S_k(h) = Σ_{x∈F_q^k} e_q(h·Q_k(x)) (`cmd/tejido/main.go:125-131`).
2. Para p = 31 y k ∈ {2, 4, 6, 8}: N ← `ContarCerosCaja(31, k, 31)` y
   ε = (p·N − p^k)/((p − 1)·p^{k/2}) (`cmd/tejido/main.go:133-137`).
3. Para p = 1009, L ∈ {16, 32, 64, 128} y k = 3..7: error relativo |p·N/L^k − 1| con
   N = `ContarCerosCaja(1009, k, L)` (`cmd/tejido/main.go:138-148`).
4. `ExponenteUmbral(k)` para k ∈ {3, 5, 10, 100, 1000} (`cmd/tejido/main.go:149-153`).

**Complejidad.** El paso 3 domina: según H2, el conteo en cajas es un programa dinámico de costo k·L²·p y el
piso tarda alrededor de un minuto (`docs/HALLAZGOS.md:137-138`).

**Resultado de referencia (H2).** Tabla |S|/p^k (`docs/HALLAZGOS.md:105-110`); ε = +1 exacto para p = 31,
k = 2..8 (`docs/HALLAZGOS.md:117-119`); en p = 1009, L = 128: 6,9 con k = 3 y 1,6·10⁻⁴ con k = 6
(`docs/HALLAZGOS.md:124-125`).

### 3.5 Piso 5: el organismo

**Algoritmo** (`cmd/tejido/main.go:155-182`).
1. Regla: dimensión espectral de toros (L, d) ∈ {(2001, 1), (201, 2), (41, 3)} en la ventana [100, 200],
   fuente 0 (`cmd/tejido/main.go:156-159`).
2. Kaluza-Klein: `Producto(Toro(41, 3), Toro(6, 1))`, núcleo de calor hasta t = 300 y dimensión en siete
   ventanas [2,4] … [150,300] (`cmd/tejido/main.go:160-166`).
3. Puentes: sobre `Toro(31, 3)` (n = 29.791), b ∈ {0, n/40, n/20, n/10, n/5, n} puentes con
   `ConPuentes(base, b, 7)` y `DimEspectralMedia(·, 20, 40, 8, 3)` (8 fuentes, semilla 3)
   (`cmd/tejido/main.go:167-173`).
4. Venn: fuga a la capa B en 50 pasos sin región común (`cmd/tejido/main.go:174-176`); 30 puentes por
   criterio de cercanía y disperso, fuga en 10 pasos desde el centro y desde el sitio 0
   (`cmd/tejido/main.go:177-182`).

**Determinismo.** Semilla 7 en `ConPuentes` (`tejido/organismo.go:83`), semilla 3 en `DimEspectralMedia`
(`tejido/organismo.go:144`); el criterio disperso es un orden por hash fijo k·2654435761 mod 2³²
(`tejido/organismo.go:226-227`), sin aleatoriedad.

**Resultado de referencia (H3).** 1,009; 2,011; 3,090 (`docs/HALLAZGOS.md:164`); serie Kaluza-Klein
(`docs/HALLAZGOS.md:165-170`); serie de puentes 3,06 … 8,24 (`docs/HALLAZGOS.md:171-174`); fuga 0 exacta sin
región común (`docs/HALLAZGOS.md:175-176`); tabla de criterios (`docs/HALLAZGOS.md:180-183`). H3 indica que el
piso tarda «unos segundos» (`docs/HALLAZGOS.md:202`).

## 4. Piso 6: `pisoMurcielago` (`cmd/tejido/mapa.go:13-52`)

**Contrato.** Sin entradas; imprime y escribe `docs/mapa-murcielago.svg`.

**Algoritmo.**
1. Base `Toro(15, 3)`; palabra Venn de 12 pliegues, criterio disperso (`cmd/tejido/mapa.go:15-19`).
2. `Ecolocar` desde la rebanada z = 7 e informe de aciertos y falsos (`cmd/tejido/mapa.go:21-22`).
3. `Volar` sobre z ∈ {2, 7, 12} e informe con el número de escuchas (`cmd/tejido/mapa.go:23-25`).
4. Mapa ASCII 15 × 15 de distancias de eco desde z = 7: dígito si d < 10, `.` si no, `*` en el pie de un
   pliegue verdadero (`cmd/tejido/mapa.go:27-47`).
5. Escribe la lámina si `os.WriteFile` no falla e imprime su ruta (`cmd/tejido/mapa.go:49-51`).

`aciertos` cuenta los elementos hallados que pertenecen a la verdad (`cmd/tejido/mapa.go:54-66`); `falsos`
es la diferencia con el total hallado (`cmd/tejido/mapa.go:68-74`).

**Lámina** (`cmd/tejido/mapa.go:79-130`). SVG con una vista por rebanada, celdas de 22 px; color de celda con
f = 1 − min(d, 12)/12 y RGB = (20 + 200f², 40 + 120f, 90 + 60(1 − f)) (`cmd/tejido/mapa.go:100-104`); anillo
por pliegue verdadero con su altura relativa h envuelta a (−L/2, L/2] (`cmd/tejido/mapa.go:107-119`); punto
relleno si el pliegue fue hallado y |h| ≤ 2 (`cmd/tejido/mapa.go:120-122`).

**Resultado de referencia (H4).** Desde z = 7: 6 de 12, cero falsos; volando: 12 de 12, cero falsos, 691 ecos
para 3.375 lugares (`docs/HALLAZGOS.md:238-244`).

## 5. Piso 7: `pisoNudo` (`cmd/tejido/nudo.go:11-40`)

**Algoritmo.**
1. Base `Toro(21, 3)`, centro c (`cmd/tejido/nudo.go:13-15`).
2. Nudo: para 0, 100, 300 y 600 enlaces, `Nudo(base, c, 3, puentes, 11)` y `DimLocal(g, c + d, 3, 8)` con
   d ∈ {0, 2, 4, 6, 10} (desplazamiento sobre el índice lineal, es decir en x) (`cmd/tejido/nudo.go:18-26`).
3. Membrana: sin membrana, con `Membrana(base, 6)` y control con 146 pliegues dispersos; fuente en c + 9;
   `Reparto(·, n, src, 6, T)` para T ∈ {20, 40, 60, 100, 200}, imprimiendo además la masa total con 12
   decimales (`cmd/tejido/nudo.go:28-39`).

**Determinismo.** Semilla 11 (`cmd/tejido/nudo.go:20`, `tejido/nudo.go:49`).

**Resultado de referencia (H5).** Tabla del nudo (`docs/HALLAZGOS.md:276-281`) y de la membrana
(`docs/HALLAZGOS.md:291-295`); escudo del 38 % a 200 pasos y masa total 1 a doce decimales
(`docs/HALLAZGOS.md:297-299`).

## 6. Piso 8: `pisoVortice` (`cmd/tejido/vortice.go:10-47`)

**Algoritmo.**
1. `NuevoVortice(15, 10, 7, 7)` (`cmd/tejido/vortice.go:12`).
2. Holonomía de cuatro rectángulos (núcleo, antivórtice, ambos, ninguno) y seis vueltas sucesivas alrededor
   del núcleo partiendo de 1 (`cmd/tejido/vortice.go:13-22`).
3. Eco con el reloj corrido desde (3, 7, 7): `LazoMinimo`, `Retorno(…, 1, lazo + 6)` e impresión para
   t ∈ [lazo − 3, lazo + 6] (`cmd/tejido/vortice.go:24-32`).
4. Entrada desde la cárcel (estado 3) en (7, 2, 7): `DistanciaAlOjo` y `Entrar(…, 3, 200)`, impresos en
   t ∈ {d − 1, d, d + 1, 10, 20, 50, 100, 200} (`cmd/tejido/vortice.go:34-40`).
5. Número de vórtices para bases 4, 6, …, 22 (`cmd/tejido/vortice.go:42-46`).

**Resultado de referencia (H6).** Holonomías 2, 5, 1, 1 y ciclo 1 → 2 → 4 → 8 → 7 → 5 → 1
(`docs/HALLAZGOS.md:323-326`); lazo de 10 pasos, cero exacto en t = 7, 8, 9 y 1,3·10⁻¹⁰ en t = 10
(`docs/HALLAZGOS.md:329-332`); d = 5, anillo nulo hasta el paso 4, 23 % a 200 pasos
(`docs/HALLAZGOS.md:333-336`); bases con uno y dos vórtices (`docs/HALLAZGOS.md:337-341`).

## 7. Piso 9: `pisoCircuito` y sus salidas (`cmd/tejido/circuito.go`, `cmd/tejido/sonido.go`)

### 7.1 Algoritmo de `pisoCircuito` (`cmd/tejido/circuito.go:24-115`)

1. **Espectro por sector.** `NuevoCircuito(24, 8, 11)`; para cada uno de los nueve flujos de `Flujos()`
   (anillo 0, 1/6, …, 5/6; cárcel 3-6 con 0 y ½; el 9 con 0), `EspectroSector(f)`; imprime las seis
   frecuencias más bajas f₀·√max(λ, 0) (`cmd/tejido/circuito.go:28-40`).
2. **Evolución temporal.** L = 48, dt = 0,125 (`cmd/tejido/circuito.go:43`); `NuevoCircuito(48, 20, 23)` y
   `Pulso(8, 23, 1, 1.5)`: pulso gaussiano de ancho 1,5 en el hilo 1 centrado en (8, 23)
   (`cmd/tejido/circuito.go:44-45`). Avanza con `Paso(dt)` hasta cada T ∈ {10, 20, 30, 45, 70, 120, 200,
   300, 450} (`cmd/tejido/circuito.go:49-55`) e imprime la fracción de energía E_r/ΣE de cada cara en el
   orden del reloj y de los hilos 3, 6 y 0 (`cmd/tejido/circuito.go:56-65`). Guarda `EnergiaLocal()` de cada
   instante (`cmd/tejido/circuito.go:66`).
3. **Blancura.** Para cada instante y sitio con energía total t ≥ 10⁻¹², calcula (hue, sat) = `mezcla` y
   acumula la pureza media ponderada por energía Σ t·sat / Σ t, y el porcentaje de sitios con sat < 0,25
   (`cmd/tejido/circuito.go:70-90`).
4. **Láminas.** Escribe `docs/circuito-color.svg`, `docs/circuito-color.png` y `docs/circuito-espectro.svg`
   (`cmd/tejido/circuito.go:91-94`).
5. **Sonido del reloj.** `sonidoReloj("docs/sonido-reloj.wav")` (`cmd/tejido/circuito.go:96`; §7.4).
6. **Sonido del circuito.** Dos casos: con vórtice (x_c = 20) y sin vórtice (x_c = −1); 24.000 pasos de
   dt = 0,125, una muestra por paso del voltaje `Voltaje(30, 30, 1)`; escritos a 8.000 Hz
   (`cmd/tejido/circuito.go:101-114`). Escala declarada: 1 unidad de tiempo = 1 ms, por lo que 8 muestras =
   1 unidad y la duración es 3 s (`cmd/tejido/circuito.go:99-100`).

El integrador es Verlet de velocidad (simpléctico) (`tejido/circuito.go:359-369`); su especificación está en
el capítulo 07.

### 7.2 Pintura por media circular: `mezcla` y `luzMezcla`

**Contrato.** `mezcla(e)` recibe las nueve energías de un sitio y devuelve (hue ∈ [0, 360), sat ∈ [0, 1])
(`cmd/tejido/circuito.go:377-397`).

**Fórmula.** Con w_r = e_r para e_r > 0 y θ_j = 60·j grados para la cara j del reloj:

  z = Σ_{caras j} w_{r_j} · e^{iθ_j} / Σ_{todo r con w_r > 0} w_r,   hue = arg z,   sat = |z|
  (`cmd/tejido/circuito.go:379-396`).

El denominador incluye los hilos de la cárcel (3, 6) y el 0, que no aportan a z: cuentan como peso sin color
(`cmd/tejido/circuito.go:383-387`). Si el total es 0 devuelve (0, 0) (`cmd/tejido/circuito.go:389-391`).

**Invariante (gauge).** Mover el conector cruzado multiplica los hilos de una región por una potencia de 2,
lo que rota la rueda: cambia hue y conserva |z| (`cmd/tejido/circuito.go:371-375`). La prueba
`TestWhitenessDoesNotDependOnTheConnector` lo verifica con la salvedad de que el pulso no toque la región
entre ambos conectores (§9).

**Luminosidad.** luz = max(0, 1 + log₁₀(t/t_max)/5) (cinco décadas; `cmd/tejido/circuito.go:216-219`) y
`luzMezcla(luz, sat) = 0,08 + luz·(0,5 + 0,42·(1 − sat))` (`cmd/tejido/circuito.go:401-403`): a menor
saturación, más cerca del blanco. Color final HSL(hue, 0,9·sat, luzMezcla) (`cmd/tejido/circuito.go:223`,
`cmd/tejido/circuito.go:318`). La conversión HSL → RGB está duplicada en dos funciones con la misma fórmula,
una que produce texto `rgb(...)` y otra `color.RGBA` (`cmd/tejido/circuito.go:159-179`,
`cmd/tejido/circuito.go:342-362`).

Los coeficientes 0,08, 0,5, 0,42, 0,9 y el umbral de blancura 0,25 (`cmd/tejido/circuito.go:85`) son
elecciones de presentación; el código no documenta una medición de la que provengan.

### 7.3 Láminas del piso 9

| Archivo | Generador | Contenido |
|---|---|---|
| `docs/circuito-color.svg` | `laminaColor` (`cmd/tejido/circuito.go:183-243`) | nueve paneles 48 × 48 (tres por fila), celdas de 6 px, línea blanca del corte entre las filas 23 y 24 desde x = 21 hasta el borde, leyenda de las seis caras |
| `docs/circuito-color.png` | `pngColor` (`cmd/tejido/circuito.go:286-340`) | la misma pintura, 6 px por sitio, separación 12 px; fondo RGB (11, 21, 38) |
| `docs/circuito-espectro.svg` | `laminaEspectro` (`cmd/tejido/circuito.go:247-282`) | una fila por sector; una raya por autovalor en la abscisa f₀·√λ, escala hasta f₀·√8 (`cmd/tejido/circuito.go:250`) |

El SVG de color emite un `<rect>` por sitio y por panel (9 × 48² = 20.736 rectángulos;
`cmd/tejido/circuito.go:209-227`); el archivo en el repositorio pesa 1,6 MB.

### 7.4 Sonidos

**`escribirWAV(nombre, x, tasa)`** (`cmd/tejido/circuito.go:117-147`). RIFF/WAVE PCM lineal, 1 canal,
16 bits, cabecera de 44 bytes: `fmt ` de 16 bytes, formato 1, canales 1, tasa, tasa de bytes 2·tasa,
alineación 2, 16 bits por muestra, bloque `data` de 2n bytes (`cmd/tejido/circuito.go:123-135`). Muestra
i-ésima: round(0,9 · 32767 · g_i · x_i / pico), con pico = max |x| (`cmd/tejido/circuito.go:118-121`,
`cmd/tejido/circuito.go:144`) y g_i una rampa lineal de 30 ms en cada extremo (`cmd/tejido/circuito.go:137-143`).
El cuerpo de la señal no se filtra ni comprime.

| Archivo | Tasa | Duración | Señal | Referencia |
|---|---|---|---|---|
| `docs/sonido-con-vortice.wav` | 8.000 Hz | 3 s (24.000 muestras) | voltaje del hilo 1 en (30, 30), circuito con corte en x_c = 20 | `cmd/tejido/circuito.go:101-114` |
| `docs/sonido-sin-vortice.wav` | 8.000 Hz | 3 s | ídem, sin corte (x_c = −1) | `cmd/tejido/circuito.go:104` |
| `docs/sonido-reloj.wav` | 22.050 Hz | 9 s | sonificación de las fracciones de energía por cara | `cmd/tejido/sonido.go:19-62` |

**`sonidoReloj`** (`cmd/tejido/sonido.go:19-62`). Corre el mismo circuito que §7.1 paso 2 hasta t = 450,
midiendo en cada unidad entera (8 pasos de 0,125) las fracciones a_j(t) = max(0, E_{r_j}/ΣE)
(`cmd/tejido/sonido.go:20-41`). La señal es

  x(τ) = Σ_j √(â_j(u)) · sin(2π ν_j τ),   u = 450·τ/9,

con â_j la interpolación lineal entre unidades consecutivas (`cmd/tejido/sonido.go:45-58`) y
ν = (261,63; 293,66; 329,63; 392,00; 440,00; 523,25) Hz para las caras 1, 2, 4, 8, 7, 5
(`cmd/tejido/sonido.go:12`). Las notas son «elección de gusto, no medición» (`cmd/tejido/sonido.go:11`);
la amplitud √a hace que la potencia siga a la fracción de energía (`cmd/tejido/sonido.go:15-17`). No es el
voltaje del circuito (`cmd/tejido/sonido.go:18`).

### 7.5 Complejidad y resultado de referencia

Estado del circuito: L²·9 = 20.736 voltajes y otras tantas corrientes por instante (`tejido/circuito.go:286-287`).
El piso avanza el circuito de 48 × 48 cuatro veces: 3.600 pasos para las fotos, 3.600 para `sonidoReloj` y
24.000 por cada uno de los dos sonidos (`cmd/tejido/circuito.go:49-55`, `cmd/tejido/sonido.go:36-41`,
`cmd/tejido/circuito.go:107-111`); cada paso es lineal en el número de hilos. H7 documenta «unos 35 segundos»
para el piso completo (`docs/HALLAZGOS.md:423-424`).

**Resultado de referencia (H7).** Tono mínimo 0,083 / 0,150 / 0,182 MHz para flujos 1/6, 2/6, ½
(`docs/HALLAZGOS.md:381-386`); tabla de fracciones por cara hasta t = 120 (`docs/HALLAZGOS.md:391-396`) y
hasta t = 450 (`docs/HALLAZGOS.md:441-445`); pureza media de 0,997 a 0,354 y sitios casi blancos de 0 % a 32 %
(`docs/HALLAZGOS.md:448-450`); cárcel en cero exacto (`docs/HALLAZGOS.md:399-400`).

## 8. Piso 10: la placa, la nube viva y la nube real (`cmd/tejido/placa.go`, `particulas.go`, `nubereal.go`)

**Estado.** El piso 10 está versionado (commits `dd0d22b`, «feat(placa): piso 10», y `db72ee6`, que agrega
`tejido/trazadores.go`, `cmd/tejido/particulas.go` y `cmd/tejido/nubereal.go`), y sus artefactos existen en
`docs/` y `docs/nubes/` (§10.4). Está documentado en H8 (`docs/HALLAZGOS.md:472-577`, con una segunda parte
sobre la nube real y los trazadores desde `docs/HALLAZGOS.md:526`) y figura en la tabla de pisos del README
(`README.md:28`). Los tres sub-pisos comparten el mismo circuito y pulso que el piso 9: L = 48, dt = 0,125,
`NuevoCircuito(48, 20, 23)`, `Pulso(8, 23, 1, 1.5)` (`cmd/tejido/placa.go:32-34`,
`cmd/tejido/particulas.go:32-34`, `cmd/tejido/nubereal.go:27-29`), y el mismo calendario de cuadros:
t = 0, 6, …, 474, es decir 80 cuadros (`cmd/tejido/placa.go:42`, `cmd/tejido/particulas.go:49`,
`cmd/tejido/nubereal.go:52`). Cada uno vuelve a simular el circuito desde t = 0.

**Salida estándar.** Tres encabezados: `== 10. LA PLACA REAL Y LA NUBE DE GOTCHING ==`
(`cmd/tejido/placa.go:31`), `== 10b. LA NUBE VIVA: el vortice formado solo por particulas ==`
(`cmd/tejido/particulas.go:31`) y `== 10c. LA NUBE REAL: el circuito y las particulas, una sola cosa ==`
(`cmd/tejido/nubereal.go:26`). Bajo ellos, una línea por nube escrita (`cmd/tejido/placa.go:57`,
`cmd/tejido/nubereal.go:92`), una línea de resumen por animación (`cmd/tejido/placa.go:70`,
`cmd/tejido/particulas.go:112`, `cmd/tejido/nubereal.go:105`) y, en 10c, la fracción final de trazadores por
cara en el orden del reloj y la distancia de variación total a la energía (`cmd/tejido/nubereal.go:104-109`).

### 8.1 `pisoPlaca` (`cmd/tejido/placa.go:30-73`)

1. Celda de 10 px por cruce (`cmd/tejido/placa.go:32`).
2. Para cada t del calendario: avanza con `Paso(dt)` mientras paso·dt < t, toma `EnergiaLocal()` y renderiza
   la placa (`cmd/tejido/placa.go:42-48`).
3. En t = 72 y t = 450 guarda `docs/placa-t072.png` y `docs/placa-t450.png` (`cmd/tejido/placa.go:38`,
   `cmd/tejido/placa.go:49-53`), y las nubes `docs/nubes/vortice-t072.nube` y `docs/nubes/vortice-t450.nube`
   con k = 4 partículas por lado de cruce (`cmd/tejido/placa.go:39`, llamada en `cmd/tejido/placa.go:54-58`).
   Crea `docs/nubes` con `os.MkdirAll` (`cmd/tejido/placa.go:40`).
4. Cuantiza cada cuadro a la paleta Plan 9 con difusión de error Floyd-Steinberg
   (`cmd/tejido/placa.go:59-60`); demora de 8 centésimas por cuadro (`cmd/tejido/placa.go:62`) y 200 en el
   último (`cmd/tejido/placa.go:64`); escribe `docs/placa-vortice.gif` (`cmd/tejido/placa.go:65-69`).
5. Llama a `pisoParticulas()` y `pisoNubeReal()` (`cmd/tejido/placa.go:71-72`).

**Render de la placa: `renderPlaca`** (`cmd/tejido/placa.go:76-149`). Imagen de W × W con W = L·celda =
480 px (`cmd/tejido/placa.go:77`). Fondo de sustrato y pistas de cobre (`cmd/tejido/placa.go:80-87`); el
conector cruzado como trazo entre las filas 23 y 24 para x > 20 (`cmd/tejido/placa.go:88-96`). Exposición
automática por cuadro respecto del cruce más brillante, en cuatro décadas (máximo en
`cmd/tejido/placa.go:98-105`):

  b = max(0, 1 + log₁₀(t_i/t_max)/4)   (`cmd/tejido/placa.go:113`).

Cada LED aporta, en un cuadrado de 17 × 17 px (halo = 8, `cmd/tejido/placa.go:106`),

  k(r²) = 0,25·e^{−r²/14} + 1,6·[r² ≤ 6]   (`cmd/tejido/placa.go:127-131`)

y acumula b²·k·(0,25 + c_j) por canal, con c = HSL(hue, 0,95·sat, 0,5) (`cmd/tejido/placa.go:117-118`,
`cmd/tejido/placa.go:121-137`). Curva de tono de recorte suave v = 255·(1 − e^{−1,6·a})
(`cmd/tejido/placa.go:144`). El comentario del archivo aclara que la animación es estroboscópica: un cuadro
cada 6 unidades de tiempo, mientras el circuito real oscila cerca de 1 MHz (`cmd/tejido/placa.go:27-29`).

**Nube de campo: `nubeDeCampo`** (`cmd/tejido/placa.go:157-214`). Grilla de L·k × L·k = 192 × 192 celdas; cada
cruce con b > 0 es un bloque k × k de color HSL(hue, 0,9·sat, luzMezcla(b, sat)) (`cmd/tejido/placa.go:168-186`);
el conector como línea de partículas blancas (`cmd/tejido/placa.go:187-192`); el núcleo como anillo blanco de
radio 1,5 cruces muestreado cada 0,01 rad (`cmd/tejido/placa.go:193-201`); huesos: una raíz corta y seis brazos
de longitud 0,45 a 60° (`cmd/tejido/placa.go:207-212`). La serialización es `NubeVortice.Bytes`, formato
`.nube` versión 3 con cuatro niveles (`tejido/nube.go:13-17`, `tejido/nube.go:155-195`), especificado en el
capítulo 07.

### 8.2 `pisoParticulas`, piso 10b (`cmd/tejido/particulas.go:30-113`)

**Contrato.** Sin entradas. N = 40.000 partículas, px = 8 píxeles por cruce, imagen de 384 × 384
(`cmd/tejido/particulas.go:32`, `cmd/tejido/particulas.go:48`).

**Algoritmo.**
1. Con `rand.New(rand.NewSource(7))` (`cmd/tejido/particulas.go:35`), cada partícula k recibe un número fijo
   u_k ∈ [0, 1) y un desplazamiento fijo (ox_k, oy_k) = (0,5 + 0,7·Z₁, 0,5 + 0,7·Z₂), Z gaussianas estándar:
   σ = 0,7 celda (`cmd/tejido/particulas.go:39-41`). Los u se ordenan (`cmd/tejido/particulas.go:42`).
2. Por cuadro: energía total por sitio t_i = Σ_r e_{9i+r} y su acumulada CDF_i en orden fila por fila
   (`cmd/tejido/particulas.go:55-64`).
3. Muestreo de transformada inversa: la partícula k va al sitio i = mín{i : CDF_i ≥ u_k·Σt}, con búsqueda
   binaria `sort.SearchFloat64s` y recorte a L² − 1 (`cmd/tejido/particulas.go:67-70`). Como u_k es fijo,
   las partículas fluyen con la energía en lugar de saltar al azar.
4. Color rgbHSL(h, 0,95·sat, 0,55 + 0,35·(1 − sat)) con (h, sat) = `mezcla` del sitio
   (`cmd/tejido/particulas.go:71-72`); posición ((x_i + ox_k)·px, (L − 1 − y_i + oy_k)·px)
   (`cmd/tejido/particulas.go:73-74`); núcleo gaussiano 5 × 5 de peso e^{−r²/1,6}
   (`cmd/tejido/particulas.go:76-88`); tono v = 255·(1 − e^{−0,9·a}) (`cmd/tejido/particulas.go:93`).
5. En t = 72 y 450 escribe `docs/nube-viva-t072.png` y `docs/nube-viva-t450.png`
   (`cmd/tejido/particulas.go:46`, `cmd/tejido/particulas.go:97-101`); al final, `docs/nube-viva.gif`
   (Plan 9, Floyd-Steinberg, demoras 8 y 200; `cmd/tejido/particulas.go:102-111`).

**Invariante.** La distribución de las partículas por sitio es, por construcción, la cuantización de la
energía por sitio de cada instante; no hay dinámica de partículas: la población se re-muestrea en cada cuadro.

### 8.3 `pisoNubeReal` y `nubeDeTrazadores`, piso 10c (`cmd/tejido/nubereal.go:25-110`, `:115-150`)

**Contrato.** Sin entradas. N = 60.000 trazadores, px = 8 (`cmd/tejido/nubereal.go:27`).

**Algoritmo.**
1. `tejido.NuevosTrazadores(c.Pulso(...), 60000, 11)` (`cmd/tejido/nubereal.go:29`; §8.4).
2. Desplazamiento fijo por trazador (0,5 + 0,6·Z₁, 0,5 + 0,6·Z₂), σ = 0,6 celda, con semilla 5
   (`cmd/tejido/nubereal.go:30-35`).
3. Color puro por hilo: HSL(60·j, 0,95, 0,55) para la cara j del reloj y gris (sat 0) para los hilos 0, 3 y 6
   (`cmd/tejido/nubereal.go:36-45`, `cmd/tejido/circuito.go:150-157`). No se mezcla color por fórmula: el
   blanco aparece por suma aditiva de trazadores de varios colores.
4. Por cuadro: avanza con `tr.Paso(dt)` (que mueve los trazadores y luego el circuito) mientras paso·dt < t
   (`cmd/tejido/nubereal.go:53-56`); dibuja cada trazador con núcleo 3 × 3 de peso 0,55·e^{−r²/1,2}
   (`cmd/tejido/nubereal.go:58-76`); tono v = 255·(1 − e^{−a}) (`cmd/tejido/nubereal.go:80`).
5. En t = 72 y 450: `docs/nube-real-t072.png`, `docs/nube-real-t450.png` (`cmd/tejido/nubereal.go:49`,
   `cmd/tejido/nubereal.go:84-88`) y `docs/nubes/nube-real-t072.nube`, `docs/nubes/nube-real-t450.nube`
   (`cmd/tejido/nubereal.go:50`, `cmd/tejido/nubereal.go:89-93`). Al final, `docs/nube-real.gif`
   (`cmd/tejido/nubereal.go:99-103`) y la línea con `PorHilo` y `DistanciaAEnergia`
   (`cmd/tejido/nubereal.go:104-109`), evaluadas en el último instante simulado, t = 474.

**`nubeDeTrazadores(nodos, ox, oy, L, k, colorHilo)`** (`cmd/tejido/nubereal.go:115-150`). Grilla fina de
L·k × L·k; cada trazador cae en la celda (⌊(x_s + ox)·k⌋, ⌊(L − 1 − y_s + oy)·k⌋), descartándose los que
quedan fuera (`cmd/tejido/nubereal.go:119-131`); cada celda ocupada es una partícula con el color medio de sus
trazadores (`cmd/tejido/nubereal.go:132-138`). Huesos como en `nubeDeCampo` (`cmd/tejido/nubereal.go:139-148`).

### 8.4 Biblioteca de trazadores (`tejido/trazadores.go`)

**Definiciones.** Para el circuito V'' = −Lap V con W = V', sobre los 9L² nodos (sitio·9 + hilo) y sus cuatro
vecinos `vecinos()` (que ya aplican el giro del conector; `tejido/circuito.go:300-317`):

  e_i  = W_i²/2 + ¼·Σ_j (V_j − V_i)²   (`EnergiaNodo`, `tejido/trazadores.go:27-39`)
  J_ij = −(V_j − V_i)(W_i + W_j)/2      (`flujo`, `tejido/trazadores.go:42-52`)
  de_i/dt = −Σ_j J_ij                   (`tejido/trazadores.go:15-18`; H8, `docs/HALLAZGOS.md:540-547`)

`FlujoSaliente` devuelve Σ_j J_ij por nodo (`tejido/trazadores.go:55-62`).

**Tipo** `Trazadores{s, Nodo []int32, rnd, alAzar}` (`tejido/trazadores.go:65-70`); `alAzar` es el modo de
control (salto a un vecino uniforme, ignorando el flujo), sólo accesible desde el paquete.

**`NuevosTrazadores(s, n, semilla)`** (`tejido/trazadores.go:74-97`). Muestreo de transformada inversa sobre
la CDF de max(e_i, 0), con `rand.New(rand.NewSource(semilla))` (`tejido/trazadores.go:75`) y búsqueda binaria
propia (`tejido/trazadores.go:83-95`).

**`Paso(dt)`** (`tejido/trazadores.go:101-132`). Con e y J del instante presente: para cada trazador en i,
out_i = Σ_q max(J_iq, 0); si out_i = 0 o e_i ≤ 0 no se mueve (`tejido/trazadores.go:113-115`); si no, sale con
probabilidad p = min(1, dt·out_i/e_i) (`tejido/trazadores.go:116-119`) hacia el vecino q con probabilidad
max(J_iq, 0)/out_i (o uniforme en modo `alAzar`; `tejido/trazadores.go:120-129`). Después avanza el circuito
(`tejido/trazadores.go:131`). El salto de hilo ocurre sólo si el enlace cruza el conector, y entonces es
r → 2r o r → 5r mod 9 (`tejido/circuito.go:75-83`).

**Invariante (densidad).** La densidad esperada cumple dn_i/dt = −n_i·out_i/e_i + Σ_j n_j·max(J_ji, 0)/e_j, de
la que n = c·e es solución (`tejido/trazadores.go:20-24`). Es una afirmación del límite dt → 0 y del valor
esperado; el truncamiento min(1, ·) y el muestreo finito la rompen en O(dt) y O(1/√N).

**`PorHilo`** (`tejido/trazadores.go:135-144`): fracción de trazadores por hilo. **`DistanciaAEnergia`**
(`tejido/trazadores.go:148-166`): distancia de variación total, sumando hilos por sitio, ½·Σ_s |p^E_s − p^T_s|.

**Complejidad.** `Paso`: O(9L²) para e y J más O(N) para los trazadores; memoria O(9L² + N). Con L = 48,
9L² = 20.736 nodos.

### 8.5 Complejidad y resultado de referencia del piso 10

Tres simulaciones independientes de 474/0,125 = 3.792 pasos del circuito (`pisoPlaca`, `pisoParticulas`,
`pisoNubeReal`). Renders: 80 de 480² px con hasta 2.304 LEDs × 289 px de halo (`pisoPlaca`); 80 de 384² px
con 40.000 partículas × 25 px (`pisoParticulas`); 80 de 384² px con 60.000 trazadores × 9 px más 3.792 pasos
de trazadores (`pisoNubeReal`). Más la cuantización Floyd-Steinberg de 240 cuadros. H8 documenta «alrededor
de un minuto» para `-piso 10` (`docs/HALLAZGOS.md:524`), sin indicar máquina.

**Resultado de referencia (H8).**
- Placa: a t = 72 el lóbulo amarillo arriba del conector y el magenta abajo; a t = 450, «el ópalo»
  (`docs/HALLAZGOS.md:487-489`); un cuadro cada 6 unidades (`docs/HALLAZGOS.md:492`).
- Nubes del vórtice: el lector de Janax abre ambas con 192 × 192 celdas, 36.864 partículas, 7 huesos y
  4 niveles (`docs/HALLAZGOS.md:512-514`). Que el vórtice gire dentro de Gotching no se probó
  (`docs/HALLAZGOS.md:520-522`).
- Trazadores: TV = 0,054 a t = 80 y por hilo 0,256 contra 0,270 (hilo 1) y 0,272 contra 0,268 (hilo 2);
  control al azar 0,209 (`docs/HALLAZGOS.md:552-557`). Estas cifras corresponden a la configuración de
  `TestTracersFollowTheEnergy` (L = 24, 40.000 trazadores, 640 pasos), no a la del comando (§9.11).
- Nube real: fracciones finales por cara de 0,148 a 0,180 (`docs/HALLAZGOS.md:566-567`); nube `.nube` de
  192 × 192 celdas con 25.166 partículas, 7 huesos y 4 niveles (`docs/HALLAZGOS.md:569-572`); la distancia a
  la energía crece de 0,054 (t = 80) a 0,079 (t = 450) (`docs/HALLAZGOS.md:575-577`).

### 8.6 Piso 11: `pisoBrujula` (`cmd/tejido/brujula.go:28-59`)

Sección agregada por la revisión de completitud (commit `c8cb8ad`). La biblioteca que usa, `tejido/brujula.go`,
se especifica en [06-el-vortice-del-siete.md](06-el-vortice-del-siete.md), §7.

**Contrato.** Sin entradas. Despachado por `-piso 11` (`cmd/tejido/main.go:51-53`) y llamado al final del
edificio (`cmd/tejido/main.go:188`). Escribe `docs/sonido-brujula.wav` y `docs/brujula.svg`
(`cmd/tejido/brujula.go:56-57`).

**Algoritmo.**
1. Plano `NuevaBrujula(21, 5, 13, 10)` (`cmd/tejido/brujula.go:30`), el mismo de las pruebas
   (`tejido/brujula_test.go:8`).
2. Imprime Tocar(1, "AB") y Tocar(1, "BA"), las hojas alcanzables desde 1 con "A" y con "AB", y `TamanoGrupo()`
   (`cmd/tejido/brujula.go:31-33`). Las hojas se imprimen con `nombres`, que aplica `nombreHoja` (0 → 9) a cada
   elemento (`cmd/tejido/brujula.go:61-67`, `cmd/tejido/brujula.go:18-23`).
3. Para cada destino meta = 1 … 9 (m = meta mod 9): w = Rumbo(1, m); reconstruye el camino tocando la melodía
   letra por letra (`cmd/tejido/brujula.go:37-45`); imprime destino, melodía (o «(ya estas)» si es vacía) y camino
   (`cmd/tejido/brujula.go:46-50`).
4. Audio a tasa 22.050 Hz (`cmd/tejido/brujula.go:36`): por cada hoja del camino, una nota
   `nota(notaHoja[h], 0,32 s, tasa)`; tras cada destino, un silencio de tasa/3 muestras (1/3 s)
   (`cmd/tejido/brujula.go:51-54`). `nota` genera n = ⌊0,32·tasa⌋ muestras de
   x(t) = mín(1, t/0,01)·e^(−3t/0,32)·(sen(2πft) + 0,3·sen(4πft)) (`cmd/tejido/brujula.go:70-79`). `notaHoja`
   asigna al anillo las notas de `sonidoReloj` y a la cárcel 3, 6, 9 las notas F4, B3 y B4; el propio código las
   declara «gusto, no datos» (`cmd/tejido/brujula.go:12-16`). La señal se escribe con `escribirWAV`
   (`cmd/tejido/brujula.go:56`; formato en el capítulo 07, §10).
5. Rosa de los vientos `rosaBrujula` (`cmd/tejido/brujula.go:84-129`): SVG de 720 × 760; la hoja r en el ángulo
   −π/2 + 2π·(nombreHoja(r) − 1)/9 sobre un círculo de radio 250 centrado en (360, 380)
   (`cmd/tejido/brujula.go:85-90`); una flecha dorada r → Tocar(r, "A") y una azul r → Tocar(r, "B") para cada r,
   omitidas si son puntos fijos (A fija la hoja 9) (`cmd/tejido/brujula.go:99-117`); nodos del anillo con el tono
   de `colorCara` y la cárcel en gris (`cmd/tejido/brujula.go:118-126`).

**Determinismo y complejidad.** Sin aleatoriedad. Costo dominado por la síntesis de audio: 22 notas de
7.056 muestras más 9 silencios de 7.350 (camino de 1 + |w| hojas por destino, con las melodías de H9). H9
documenta «un segundo» para `-piso 11` (`docs/HALLAZGOS.md:639`).

**Resultado de referencia (H9).** Tabla de destinos en `docs/HALLAZGOS.md:617-626`; el orden importa (3 contra
4) y el grupo tiene 54 movimientos (`docs/HALLAZGOS.md:600-607`).

## 9. La batería de pruebas

**Ejecución.** `go test ./...` (`README.md:36`). Las 55 pruebas versionadas son deterministas: las únicas
fuentes aleatorias de la biblioteca son `rand.NewSource(semilla)` con semilla explícita (`tejido/organismo.go:83`,
`tejido/organismo.go:144`, `tejido/nudo.go:49`, `tejido/weil.go:61`, `tejido/trazadores.go:75`; las pruebas
de trazadores usan las semillas 3 y 9, `tejido/trazadores_test.go:42-43`, `tejido/trazadores_test.go:76`), y
ninguna prueba usa el reloj del sistema. El comando siembra además sus propias fuentes: semilla 7 en
`pisoParticulas` (`cmd/tejido/particulas.go:35`), 11 en `NuevosTrazadores` y 5 en los desplazamientos de
`pisoNubeReal` (`cmd/tejido/nubereal.go:29-30`). Ninguna prueba usa `t.Parallel`, subpruebas, `testing.Short` ni archivos dorados.

Columna «Pre-reg.»: **sí** si el comentario de la prueba la declara pre-registrada; **instr.** si es una
prueba de instrumento; **control** si es un control; **—** si es una verificación unitaria.

### 9.1 Piso 1 — `tejido/f1_test.go` (capítulo 01)

| Prueba | Ubicación | Qué verifica (tolerancia) | Pre-reg. |
|---|---|---|---|
| `TestPointCountsOneEverywhere` | `tejido/f1_test.go:6` | `Punto().Contar(q) = 1` para q ∈ {2, 3, 7, 1} y dimensión 0 (igualdad exacta) | — |
| `TestParallelAddsCounts` | `tejido/f1_test.go:18` | N_{A⊔B}(q) = N_A(q) + N_B(q) con A = P², B = A¹, q ∈ {2, 5, 1} (exacta) | — |
| `TestSeriesMultipliesCountsAndAddsDimension` | `tejido/f1_test.go:29` | N_{A×B} = N_A·N_B para P² × P³ y dimensión 5 (exacta) | — |
| `TestSeriesMatchesBruteForceOverF5` | `tejido/f1_test.go:44` | #(P¹ × P¹)(F₅) = 36 contra conteo directo | — |
| `TestThawToF1` | `tejido/f1_test.go:56` | #P⁴(F₁) = 5; [5]_q!(1) = 120; [5]_q!(4) = 3.043.425 | — |
| `TestPointsAloneNeverWeaveDimension` | `tejido/f1_test.go:73` | veinte rondas de tejido de puntos tienen dimensión 0; con `Recta()` dimensión 1 | sí (veredicto «NO») |

### 9.2 Piso 2 — `tejido/superficie_test.go` (capítulo 01)

| Prueba | Ubicación | Qué verifica (tolerancia) | Pre-reg. |
|---|---|---|---|
| `TestCurveCountOverF5ByHand` | `tejido/superficie_test.go:11` | #E(F₅) = 9 para y² = x³ + x + 1, contado a mano | — |
| `TestGramMatrixOverF5` | `tejido/superficie_test.go:19` | `Gram(5)` igual a la matriz 4 × 4 derivada a mano (exacta) | — |
| `TestEigenvaluesKnownMatrix` | `tejido/superficie_test.go:33` | Jacobi 4 × 4 reproduce {−1, 1, 3, 5} (10⁻¹²) | instr. |
| `TestHodgeIndexOnEveryGoodIsland` | `tejido/superficie_test.go:46` | exactamente un autovalor > 10⁻⁹ para todo p bueno ≤ 3000 | sí |
| `TestHasseFollowsFromTheFabric` | `tejido/superficie_test.go:62` | a² < 4p para todo p bueno ≤ 3000 | — |
| `TestFakeCountBreaksTheFabric` | `tejido/superficie_test.go:73` | con p = 101 y a = −21 (a² = 441 > 404) aparecen ≥ 2 direcciones positivas | control |

### 9.3 Piso 3 — `tejido/weil_test.go` (capítulo 02)

| Prueba | Ubicación | Qué verifica (tolerancia) | Pre-reg. |
|---|---|---|---|
| `TestDigammaKnownValues` | `tejido/weil_test.go:19` | ψ(1) = −γ y ψ(½) = −γ − 2 ln 2 (10⁻¹²) | instr. |
| `TestPrimeSideMatchesZeroSide` | `tejido/weil_test.go:31` | lado de primos = lado de ceros para campanas en 14,13; 25; 40 (10⁻⁶) | instr. |
| `TestWeilFormFromPrimesIsPositive` | `tejido/weil_test.go:64` | ruido ≤ 10⁻⁸ y λ_min ≥ −10·ruido·41 en 41 campanas sobre [10, 50] | sí |
| `TestEscapedZeroBreaksTheForm` | `tejido/weil_test.go:79` | con un cuarteto β = ½ ± 0,4 a altura 30, λ_min ≤ −1000·ruido | sí (control) |

El ruido se define en `tejido/weil_test.go:45-54`; los centros densos y el motivo de su espaciado (la versión
con campanas cada 5,0 era un detector ciego) en `tejido/weil_test.go:56-60` (H1, `docs/HALLAZGOS.md:66-73`).
Los ceros juez (`tejido/weil_test.go:10-15`) son una copia de `ceros` en `cmd/tejido/main.go:25-30`.

### 9.4 Piso 4 — `tejido/cadena_test.go` (capítulo 03)

| Prueba | Ubicación | Qué verifica (tolerancia) | Pre-reg. |
|---|---|---|---|
| `TestChainTransferMatchesBruteForce` | `tejido/cadena_test.go:48` | V1: matrices de transferencia = suma por fuerza bruta (`tejido/cadena_test.go:10-29`) para camino y estrella, p ∈ {5, 7}, k = 2..4, todo h ≠ 0 (10⁻⁸) | instr. |
| `TestEveryLinkCancelsSqrtP` | `tejido/cadena_test.go:67` | V2: \|S\| = p^{k/2} (k par), p^{(k+1)/2} (k impar), p ∈ {11, 101}, k = 2..9, h ∈ {1, 2, p − 1} (relativa 10⁻⁹) | sí |
| `TestStarCancelsOnlyOnce` | `tejido/cadena_test.go:87` | \|S_estrella\| = p^{k−1}, p = 101, k = 2..9 (relativa 10⁻⁹) | sí (control) |
| `TestZeroCountIsMainTermPlusSign` | `tejido/cadena_test.go:100` | V3: p·N − p^k = ε(p − 1)p^{k/2} con \|ε\| = 1, p ∈ {11, 31}, k par 2..8 (10⁻⁹) | — |
| `TestBoxCountObeysChainBound` | `tejido/cadena_test.go:115` | V4: \|p·N − L^k\| ≤ (p − 1)p^{(k−1)/2}L, p = 101, k = 2..7, L ∈ {5, 10, 20, 40, 101} (holgura relativa 10⁻¹²) | sí |
| `TestThresholdExponentTendsToHalf` | `tejido/cadena_test.go:130` | (k+1)/(2(k−1)) estrictamente decreciente y > ½ para k = 3..60; igual a ½ + 1/(k − 1) para k ∈ {3, 10, 1001} (10⁻¹⁵) | — |

### 9.5 Piso 5 — `tejido/organismo_test.go` (capítulo 04)

| Prueba | Ubicación | Qué verifica (tolerancia) | Pre-reg. |
|---|---|---|---|
| `TestHeatKernelMatchesEigenvalues` | `tejido/organismo_test.go:31` | P_t simulado = (1/n)Σ_k λ_k^t con λ_k = ½ + (1/2d)Σ_j cos(2πk_j/L) (`tejido/organismo_test.go:10-27`), toros 6^d, d = 1..3, t ≤ 30 (10⁻¹²) | instr. |
| `TestSpectralDimensionOfLinePlaneSpace` | `tejido/organismo_test.go:45` | d_s ∈ d ± 0,15 para toros (2001, 1), (201, 2), (41, 3) en [100, 200] | sí |
| `TestVennWithoutSharedRegionNeverTouches` | `tejido/organismo_test.go:61` | sin región común, fuga a B en 50 pasos = 0 exacto; con 20 pares, > 0 | sí |
| `TestVennAllPairsIsTheProduct` | `tejido/organismo_test.go:74` | entregar todos los pares = `Producto(base, Toro(2, 1))` (núcleo de calor, 10⁻¹²) | — |
| `TestVennCriterionDecidesWhereSpaceFolds` | `tejido/organismo_test.go:89` | 30 puentes: desde el centro fuga(cercanía) > fuga(disperso); desde el sitio 0 lo inverso | sí |
| `TestCompactFiberVisibleOnlyUpClose` | `tejido/organismo_test.go:111` | `Producto(Toro(41,3), Toro(6,1))`: d_s[4,10] > 3,5 y d_s[150,300] ∈ 3 ± 0,2 | sí |
| `TestBridgesRaiseTheDimension` | `tejido/organismo_test.go:128` | d_s[20,40] estrictamente creciente con 0, n/40, n/20, n/10 puentes (semillas 7 y 3) | sí (dirección) |

### 9.6 Piso 6 — `tejido/murcielago_test.go` (capítulo 05)

| Prueba | Ubicación | Qué verifica (tolerancia) | Pre-reg. |
|---|---|---|---|
| `TestFirstEchoIsTwiceTheDistance` | `tejido/murcielago_test.go:46` | primer eco = 2·max(d, 1) para cada uno de los 343 sitios de un 7³ con 5 pliegues (exacta) | sí |
| `TestBatMapsEveryHiddenFold` | `tejido/murcielago_test.go:67` | `Volar` sobre z ∈ {2, 7, 12} recupera exactamente los 12 pliegues de un 15³, sin falsos | sí |

La verdad se obtiene de la adyacencia del organismo (`tejido/murcielago_test.go:27-39`) y la distancia de
toro de forma independiente (`tejido/murcielago_test.go:9-25`).

### 9.7 Piso 7 — `tejido/nudo_test.go` (capítulo 04)

| Prueba | Ubicación | Qué verifica (tolerancia) | Pre-reg. |
|---|---|---|---|
| `TestKnotRaisesLocalDimension` | `tejido/nudo_test.go:12` | 300 enlaces en bola de radio 3 (semilla 11): d_local(centro) > d_local(0) y d_local(0) ∈ 3 ± 0,3 | sí (dirección) |
| `TestVennRangeSelectsAShell` | `tejido/nudo_test.go:27` | rango Desde = Hasta = 6 selecciona 146 = 4·6² + 2 sitios, todos a distancia L1 6 | — |
| `TestMembraneSendsMassToAnotherPlane` | `tejido/nudo_test.go:47` | a 60 pasos: masa total 1 ± 10⁻¹² en ambos casos; adentro con membrana < sin membrana; masa en B > 0 | sí |

### 9.8 Piso 8 — `tejido/vortice_test.go` (capítulo 06)

| Prueba | Ubicación | Qué verifica (tolerancia) | Pre-reg. |
|---|---|---|---|
| `TestHolonomyOfTheSeven` | `tejido/vortice_test.go:19` | V1: holonomía 2 (núcleo), 5 (antivórtice), 1 (ambos), 1 (ninguno), base 10 | sí |
| `TestVortexIsHeardWithoutTouching` | `tejido/vortice_test.go:44` | V2: lazo mínimo 10 desde (3, 7); eco corrido = 0 exacto para t < 10 y > 0 en t = 10 | sí |
| `TestEnteringTheVortexFromTheThirdDimension` | `tejido/vortice_test.go:67` | V3: anillo = 0 exacto antes de d; > 0 en d + 1; cárcel no crece (10⁻¹⁵); masa 1 ± 10⁻¹² | sí |
| `TestTheBaseDecidesHowManyVortices` | `tejido/vortice_test.go:94` | V4: (base, caras, vórtices) ∈ {(10, 6, 1), (8, 3, 2), (12, 10, 1), (18, 8, 2)} | sí |

### 9.9 Piso 9 — `tejido/circuito_test.go` (capítulo 07)

| Prueba | Ubicación | Qué verifica (tolerancia) | Pre-reg. |
|---|---|---|---|
| `TestSymmetricEigenvaluesKnown` | `tejido/circuito_test.go:10` | QL tridiagonal: autovalores 2 − 2cos(kπ/5), k = 1..4 (10⁻¹²) | instr. |
| `TestCircuitSpectrumIsSixFluxesSuperposed` | `tejido/circuito_test.go:25` | espectro del laplaciano completo (L = 6) = unión ordenada de los 9 sectores, valor por valor (10⁻⁹) | sí |
| `TestFluxShiftsTheSpectrum` | `tejido/circuito_test.go:46` | flujo 1/6 corre el espectro (desplazamiento máximo ≥ 10⁻⁶) y 1/6 ≡ 5/6 (10⁻¹⁰) | sí |
| `TestOnlyTopologyMatters` | `tejido/circuito_test.go:63` | mover el corte a la fila 5 con desvío deja todas las frecuencias iguales (10⁻⁹) | sí |
| `TestTimeEvolutionConservesAndProjects` | `tejido/circuito_test.go:79` | 2.000 pasos de dt = 0,05: oscilación relativa de energía ≤ 10⁻³; suma de los 9 hilos = circuito sin vórtice en cada sitio (10⁻¹⁰) | sí |
| `TestWhitenessDoesNotDependOnTheConnector` | `tejido/circuito_test.go:146` | pulso recortado a radio 3 (`tejido/circuito_test.go:124-137`), 1.200 pasos: pureza (`tejido/circuito_test.go:108-120`) igual sitio por sitio (10⁻⁹) y al menos un sitio con hilos distintos | sí (con control de ceguera) |

### 9.10 Piso 10 — `tejido/nube_test.go` (capítulo 07)

| Prueba | Ubicación | Qué verifica (tolerancia) | Pre-reg. |
|---|---|---|---|
| `TestNubeRoundTrip` | `tejido/nube_test.go:102` | un lector independiente (`tejido/nube_test.go:22-82`) recupera paso fino 1/H (10⁻⁷), huesos, cada partícula en su centro exacto (10⁻⁶) con su color, y no quedan bytes sobrantes | sí |
| `TestNubeLevelsAverage` | `tejido/nube_test.go:139` | cuatro niveles, cada paso el doble del anterior (10⁻⁷); la primera partícula gruesa tiene el rojo medio de su bloque 2 × 2 (± 1) | sí |
| `TestNubeBonesCalibrated` | `tejido/nube_test.go:181` | la suma de masas de huesos = número de partículas finas; alcance > 0 y territorio x0 ≤ x1 para huesos con masa | sí |

### 9.10b Piso 10c — `tejido/trazadores_test.go` (§8.4)

| Prueba | Ubicación | Qué verifica (tolerancia) | Pre-reg. |
|---|---|---|---|
| `TestFluxConservesEnergyNodeByNode` | `tejido/trazadores_test.go:12` | circuito L = 12 tras 80 pasos de 0,01; diferencia finita de e_i con h = 10⁻⁴ contra −Σ_j J_ij: máx \|de_i/dt + Σ_j J_ij\| ≤ 10⁻³·máx \|Σ_j J_ij\| (`tejido/trazadores_test.go:20-31`) | sí |
| `TestTracersFollowTheEnergy` | `tejido/trazadores_test.go:39` | L = 24, 40.000 trazadores (semilla 3), 640 pasos de 0,125 (t = 80): por hilo \|PorHilo − E_r/ΣE\| ≤ 0,02 con `EnergiaPorHilo` (`tejido/trazadores_test.go:49-59`), TV < 0,10, y el control `alAzar` con TV mayor (`tejido/trazadores_test.go:60-69`) | sí (con control) |
| `TestTracersChangeWireOnlyAtTheConnector` | `tejido/trazadores_test.go:74` | L = 16, 5.000 trazadores (semilla 9), 400 pasos: todo cambio de hilo ocurre en un enlace con giro w ≠ 0 y lleva r a `mover(r, w)`, es decir r → 2r o r → 5r mod 9 (`tejido/trazadores_test.go:80-92`) | sí |

### 9.10c Piso 11 — `tejido/brujula_test.go` (capítulo 06, §7)

| Prueba | Ubicación | Qué verifica (tolerancia) | Pre-reg. |
|---|---|---|---|
| `TestMelodyOrderMatters` | `tejido/brujula_test.go:12` | Tocar(1, "AB") = 3 y Tocar(1, "BA") = 4 (exacta) | sí |
| `TestMelodyIsTheLatticeHolonomy` | `tejido/brujula_test.go:25` | `Recorrer` = `Tocar` para siete palabras (exacta) | — |
| `TestTwoVorticesOpenEverySheet` | `tejido/brujula_test.go:38` | 6 hojas con A, 9 con A y B, grupo de 54 (exacta) | sí |
| `TestCompassFindsShortestMelody` | `tejido/brujula_test.go:53` | `Rumbo` llega a cada meta y ninguna palabra más corta lo hace (exacta) | sí |
| `TestWalkersReachThePrisonOnlyWithTwoVortices` | `tejido/brujula_test.go:88` | L = 21, T = 300: masa en los hilos 0, 3, 6 igual a 0 exacto con A solo y > 0 con A y B | sí (control) |

### 9.11 Correspondencia entre pruebas y salidas del comando

Las pruebas no ejecutan `cmd/tejido`: verifican las propiedades de la biblioteca con parámetros propios, que
en general son menores que los del comando (p. ej. L = 6 a 16 en el circuito contra L = 24 y 48 en el comando;
`tejido/circuito_test.go:26`, `tejido/circuito_test.go:80`, `cmd/tejido/circuito.go:28`,
`cmd/tejido/circuito.go:44`). Coinciden en parámetros en el piso 2 (p ≤ 3000), el piso 3 (2·10⁵ primos,
41 campanas en [10, 50]), la regla de dimensión del piso 5, el piso 6 (15³, 12 pliegues, z = 2, 7, 12) y el
vórtice de base 10 en un 15³. Los trazadores se prueban en L = 12, 16 y 24 (`tejido/trazadores_test.go:13`,
`tejido/trazadores_test.go:40`, `tejido/trazadores_test.go:75`), no en el L = 48 de `pisoNubeReal`
(`cmd/tejido/nubereal.go:27-28`). Las salidas impresas, las láminas y los sonidos no tienen prueba automática.

## 10. Reproducción

### 10.1 Requisitos

- Go ≥ 1.26.5 (`go.mod:3`). Sin dependencias externas ni red (salvo la posible descarga de la cadena de
  herramientas por `GOTOOLCHAIN`).
- Directorio de trabajo: la raíz del repositorio (rutas relativas `docs/...`, §2).

### 10.2 Comandos

```bash
# batería completa (55 pruebas versionadas del paquete tejido)
go test ./...

# una prueba o un grupo, con detalle
go test -run 'TestHodgeIndexOnEveryGoodIsland' -v ./tejido
go test -run 'Circuit|Flux|Topology|Whiteness|TimeEvolution' -v ./tejido

# el edificio completo: pisos 1 a 11, reescribe todas las láminas y sonidos de docs/
go run ./cmd/tejido

# un solo piso (sólo 6 a 11)
go run ./cmd/tejido -piso 6    # murciélago      -> docs/mapa-murcielago.svg
go run ./cmd/tejido -piso 7    # nudo y membrana (sólo salida estándar)
go run ./cmd/tejido -piso 8    # vórtice del Siete (sólo salida estándar)
go run ./cmd/tejido -piso 9    # circuito        -> docs/circuito-*.svg|png, docs/sonido-*.wav
go run ./cmd/tejido -piso 10   # placa, nube viva y nube real (once artefactos, §10.4):
                               #   docs/placa-t072.png, docs/placa-t450.png, docs/placa-vortice.gif,
                               #   docs/nube-viva.gif, docs/nube-viva-t072.png, docs/nube-viva-t450.png,
                               #   docs/nube-real.gif, docs/nube-real-t072.png, docs/nube-real-t450.png,
                               #   docs/nubes/vortice-t{072,450}.nube, docs/nubes/nube-real-t{072,450}.nube
go run ./cmd/tejido -piso 11   # brújula         -> docs/sonido-brujula.wav, docs/brujula.svg
```

Los comandos de reproducción que citan los hallazgos son `go run ./cmd/tejido` (H1, H2, H3, H4;
`docs/HALLAZGOS.md:83`, `docs/HALLAZGOS.md:137`, `docs/HALLAZGOS.md:202`, `docs/HALLAZGOS.md:257`),
`-piso 7` y `-piso 8` (H6, `docs/HALLAZGOS.md:348`), `-piso 9` (H7, `docs/HALLAZGOS.md:423`), `-piso 10`
(H8, `docs/HALLAZGOS.md:524`) y `-piso 11` (H9, `docs/HALLAZGOS.md:639`). H5 no incluye línea de reproducción; su piso es el 7.

### 10.3 Tiempos documentados

| Ejecución | Tiempo documentado | Fuente |
|---|---|---|
| `go run ./cmd/tejido` completo | «un par de minutos» | `README.md:37` |
| piso 4 | alrededor de un minuto | `docs/HALLAZGOS.md:137-138` |
| piso 5 | unos segundos | `docs/HALLAZGOS.md:202` |
| piso 9 | unos 35 segundos | `docs/HALLAZGOS.md:423` |
| piso 10 | alrededor de un minuto | `docs/HALLAZGOS.md:524` |
| piso 11 | un segundo | `docs/HALLAZGOS.md:639` |
| `go test ./...` | no documentado | — |

Una observación de redacción anterior (31,8 s para `go test -count=1 ./...`) se tomó antes de que existiera
`tejido/trazadores_test.go`, cuya prueba más cara mueve 2 × 40.000 trazadores durante 640 pasos
(`tejido/trazadores_test.go:42-48`); queda **obsoleta** y no se reemplaza por una cifra nueva. La cifra del
README («un par de minutos») es anterior a los sub-pisos 10b y 10c.

### 10.4 Artefactos

| Artefacto | Piso | Generador | En control de versiones |
|---|---|---|---|
| `docs/mapa-murcielago.svg` | 6 | `cmd/tejido/mapa.go:49` | sí |
| `docs/circuito-color.svg` | 9 | `cmd/tejido/circuito.go:91` | sí |
| `docs/circuito-color.png` | 9 | `cmd/tejido/circuito.go:92` | sí |
| `docs/circuito-espectro.svg` | 9 | `cmd/tejido/circuito.go:93` | sí |
| `docs/sonido-reloj.wav` | 9 | `cmd/tejido/circuito.go:96` | sí |
| `docs/sonido-con-vortice.wav` | 9 | `cmd/tejido/circuito.go:104` | sí |
| `docs/sonido-sin-vortice.wav` | 9 | `cmd/tejido/circuito.go:104` | sí |
| `docs/placa-t072.png`, `docs/placa-t450.png` | 10 | `cmd/tejido/placa.go:38` | sí |
| `docs/placa-vortice.gif` | 10 | `cmd/tejido/placa.go:65` | sí |
| `docs/nubes/vortice-t072.nube`, `docs/nubes/vortice-t450.nube` | 10 | `cmd/tejido/placa.go:39` | sí |
| `docs/nube-viva-t072.png`, `docs/nube-viva-t450.png` | 10b | `cmd/tejido/particulas.go:46` | sí |
| `docs/nube-viva.gif` | 10b | `cmd/tejido/particulas.go:108` | sí |
| `docs/nube-real-t072.png`, `docs/nube-real-t450.png` | 10c | `cmd/tejido/nubereal.go:49` | sí |
| `docs/nube-real.gif` | 10c | `cmd/tejido/nubereal.go:100` | sí |
| `docs/nubes/nube-real-t072.nube`, `docs/nubes/nube-real-t450.nube` | 10c | `cmd/tejido/nubereal.go:50` | sí |
| `docs/sonido-brujula.wav` | 11 | `cmd/tejido/brujula.go:56` | sí |
| `docs/brujula.svg` | 11 | `cmd/tejido/brujula.go:57` | sí |

`docs/index.html` y `docs/HALLAZGOS.md` se escriben a mano; el comando no los genera. `.gitignore` excluye
`*.exe`, `*.test`, `*.out`, `log_*.txt` y los SVG de la raíz (`/*.svg`), no los de `docs/`.

### 10.5 Verificación de una reproducción

1. `go test ./...` debe informar `ok` para `tejido`.
2. Las líneas impresas por `go run ./cmd/tejido` deben coincidir con los valores citados en §3 a §7 para cada
   hallazgo, con el redondeo del formato de impresión.
3. Tras regenerar, `git diff --stat docs/` indica qué artefactos cambiaron. Que el contenido sea idéntico byte
   a byte entre plataformas **no está verificado** (ver Límites conocidos).

## 11. Metadatos de publicación

| Campo | Valor | Fuente |
|---|---|---|
| Título | «Hiperespacio: tejer dimensiones uniendo puntos de dimensión 0» | `.zenodo.json:2`, `CITATION.cff:3` |
| Versión | 1.2.0 | `.zenodo.json:5`, `CITATION.cff:18` |
| Fecha | 2026-11-30 | `CITATION.cff:20` |
| Licencia | Apache-2.0 | `.zenodo.json:11`, `CITATION.cff:15` |
| Tipo | software | `.zenodo.json:4`, `CITATION.cff:10` |
| Idioma | `spa` | `.zenodo.json:36` |
| DOI de concepto (todas las versiones) | 10.5281/zenodo.24695692 | `CITATION.cff:19`, `README.md:3`, `README.md:57` |
| DOI de la versión 1.2.0 | 10.5281/zenodo.24696911 | `README.md:57`, `README.md:61` |
| Repositorio | https://github.com/nicoconvoz/Hiperespacio | `CITATION.cff:16` |
| Página | https://nicoconvoz.github.io/Hiperespacio/ | `CITATION.cff:17` |

`CITATION.cff` declara el DOI de concepto, que resuelve siempre a la última versión; la cita de una versión
concreta usa el DOI de versión del README (`README.md:59-62`, DOI en `README.md:61`).

**Inconsistencia de metadatos pendiente.** El README ya habla de «once pisos» (`README.md:13`) y su tabla
incluye los pisos 10 y 11 (`README.md:28-29`), mientras `.zenodo.json` y `CITATION.cff` siguen en la versión 1.2.0
(`.zenodo.json:5`, `CITATION.cff:18`) y describen «nueve pisos» (`.zenodo.json:3`, `CITATION.cff:7`), y el
bloque de cita del README sigue apuntando a v1.2.0 (`README.md:57`, `README.md:59-62`). Una nueva versión
publicada con los pisos 10 y 11 debe actualizar versión, fecha, descripción y DOI de versión en los tres archivos.

## Límites conocidos

1. **Pisos 10 y 11 versionados pero no publicados.** Ambos están en el control de versiones (último commit
   `c8cb8ad`) y en H8 y H9, pero no en los metadatos de la versión 1.2.0 (§11). La observación de una redacción
   anterior, según la cual `tejido/brujula_test.go` no compilaba por faltar el tipo `Brujula`, quedó resuelta: el
   tipo existe (`tejido/brujula.go:27-29`) y las cinco pruebas del archivo pasan. Las cifras de este capítulo
   (55 pruebas, doce archivos) corresponden a `c8cb8ad`.
2. **Pisos 1 a 5 no son ejecutables por separado.** Cualquier valor de `-piso` fuera de 6..11 ejecuta el
   edificio completo, sin aviso (`cmd/tejido/main.go:35-54`).
3. **Errores de escritura ignorados.** `os.WriteFile` en `cmd/tejido/circuito.go:91`,
   `cmd/tejido/circuito.go:93` y `cmd/tejido/circuito.go:146` descarta el error; `pngColor` retorna en silencio
   si no puede crear el archivo (`cmd/tejido/circuito.go:334-337`); en el piso 10 se descartan los errores de
   `os.MkdirAll` (`cmd/tejido/placa.go:40`), `os.Create` (`cmd/tejido/placa.go:50`,
   `cmd/tejido/particulas.go:98`, `cmd/tejido/nubereal.go:85`) y `os.WriteFile` (`cmd/tejido/placa.go:56`,
   `cmd/tejido/nubereal.go:91`), y los de `png.Encode` y `gif.EncodeAll`; en el piso 11, el de `os.WriteFile`
   (`cmd/tejido/brujula.go:57`). Ejecutado fuera de la raíz del repositorio, el comando imprime las
   rutas como si hubiera escrito los archivos. Sólo `pisoMurcielago` condiciona el mensaje al éxito
   (`cmd/tejido/mapa.go:49-51`).
4. **Normalización de WAV sin guarda.** `escribirWAV` divide por el pico (`cmd/tejido/circuito.go:144`); una
   señal idénticamente nula produciría NaN convertido a entero, con resultado dependiente de la
   implementación. No ocurre con las señales del comando, pero no hay comprobación.
5. **Reproducibilidad bit a bit no verificada entre arquitecturas.** La especificación de Go permite fusionar
   x·y + z en una sola instrucción FMA en algunas arquitecturas; los artefactos y las últimas cifras impresas
   pueden diferir entre plataformas. Las igualdades «cero exacto» de las pruebas comparan dos cálculos
   ejecutados en la misma máquina y no dependen de esto. Ninguna prueba compara artefactos contra una
   referencia guardada.
6. **Salidas sin prueba automática.** Las líneas impresas, las láminas, los sonidos y las nubes del comando no
   se verifican automáticamente; los valores de referencia son los de `docs/HALLAZGOS.md`, cotejados a mano.
7. **Constantes de presentación sin medición.** Los coeficientes de luminosidad, halo, recorte de tono,
   décadas de exposición (cinco en el piso 9, cuatro en el 10), el umbral de blancura 0,25 y las notas de
   `sonidoReloj` son elecciones de presentación (`cmd/tejido/circuito.go:85`,
   `cmd/tejido/circuito.go:218`, `cmd/tejido/circuito.go:401-403`, `cmd/tejido/placa.go:113`,
   `cmd/tejido/placa.go:128-131`, `cmd/tejido/placa.go:144`, `cmd/tejido/sonido.go:10-12`); lo mismo los σ de
   desplazamiento 0,7 y 0,6, los núcleos de dibujo y las curvas de tono de 10b y 10c
   (`cmd/tejido/particulas.go:40`, `cmd/tejido/particulas.go:82`, `cmd/tejido/particulas.go:93`,
   `cmd/tejido/nubereal.go:34`, `cmd/tejido/nubereal.go:69-72`, `cmd/tejido/nubereal.go:80`), y la envolvente,
   duración y notas del piso 11 (`cmd/tejido/brujula.go:12-16`, `cmd/tejido/brujula.go:70-79`). Sólo las notas
   (de `sonidoReloj` y de `notaHoja`) están declaradas como tales en el código.
8. **Datos duplicados.** Los veinte ceros de ζ están copiados en `cmd/tejido/main.go:25-30` y
   `tejido/weil_test.go:10-15`; la fórmula HSL → RGB, en `cmd/tejido/circuito.go:159-179` y
   `cmd/tejido/circuito.go:342-362`; la pureza circular, en `cmd/tejido/circuito.go:377-397` y
   `tejido/circuito_test.go:108-120` (esta última sin el peso de los hilos de la cárcel en el denominador).
   Un cambio en una copia no se propaga a la otra.
9. **Tiempos.** Los tiempos de §10.3 son los documentados, sin indicación de máquina; el de la batería no está
   documentado y la observación previa de 31,8 s es obsoleta.
10. **Procedencia de cifras de H8.** TV = 0,054 a t = 80 y el control 0,209 coinciden con la configuración de
    `TestTracersFollowTheEnergy` (L = 24), no con la del comando (L = 48). El valor 0,079 «a t = 450»
    (`docs/HALLAZGOS.md:576`) no tiene en el código un punto de medición en t = 450: `pisoNubeReal` imprime
    `DistanciaAEnergia` una sola vez, en el último instante simulado t = 474 (`cmd/tejido/nubereal.go:52`,
    `cmd/tejido/nubereal.go:109`). No se verificó cómo se obtuvo.
11. **Trazadores: invariante sólo en el límite.** n = c·e es solución de la ecuación de densidad esperada en
    tiempo continuo (`tejido/trazadores.go:20-24`); con dt = 0,125, el truncamiento min(1, dt·out/e) y N finito
    hay error de discretización y de muestreo que ninguna prueba acota por separado.
12. **Alcance científico.** El comando publica mediciones de matemática conocida y no demuestra la Hipótesis de
    Riemann; la positividad del piso 3 está medida en una ventana finita (`README.md:44-53`,
    `docs/HALLAZGOS.md:60-64`, `docs/HALLAZGOS.md:75-81`).
