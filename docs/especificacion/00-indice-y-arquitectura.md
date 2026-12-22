# 00. Índice y arquitectura de Hiperespacio

> **Especificación técnica para ingenieros expertos.** Describe el sistema tal como está implementado en el
> commit `c8cb8ad`: tipos, algoritmos, invariantes, tolerancias, complejidad, determinismo y la prueba que fija
> cada propiedad, con su referencia `ruta:línea` relativa a la raíz del repositorio. Para la idea y los números
> comentados, ver `README.md` y `docs/HALLAZGOS.md`.

## Alcance

Este capítulo es la puerta de entrada: el propósito del sistema, la disposición del repositorio (cada paquete y
cada archivo), las convenciones comunes a todos los capítulos (índices lineales, toros, caminante perezoso,
semillas), el grafo de dependencias entre archivos, la correspondencia entre los once pisos y los capítulos, y la
tabla de contenidos. No especifica ningún algoritmo: cada uno está en su capítulo, de
[01-f1-y-la-superficie.md](01-f1-y-la-superficie.md) a
[08-el-comando-y-la-reproduccion.md](08-el-comando-y-la-reproduccion.md).

## Definiciones y notación

- **Piso.** Cada experimento numerado del 1 al 11. Los pisos 1 a 5 se ejecutan en línea dentro de `main`
  (`cmd/tejido/main.go:55-182`); los pisos 6 a 11 son funciones `piso*` (`cmd/tejido/main.go:183-188`).
- **Hallazgo H*n*.** Sección de `docs/HALLAZGOS.md` que registra las mediciones de uno o varios pisos (tabla de
  §6). Toda cifra medida de esta especificación se cita desde allí.
- **Veredicto pre-registrado.** Condición de aceptación escrita en el comentario de una prueba antes de correrla
  y codificada como aserción (definición completa en el capítulo 08, «Definiciones y notación»).
- **Referencia.** `ruta:línea` o `ruta:línea-línea`, siempre relativa a la raíz del repositorio.
- **Fórmulas.** En texto plano o Unicode: Σ, ·, ⌊·⌋, mód, ℤ/m, F_p, e_p(t) = e^(2πit/p).

## 1. Propósito del sistema

Hiperespacio es un laboratorio de mediciones alrededor de una pregunta: si se pueden «tejer» dimensiones uniendo
puntos de dimensión 0 en serie y en paralelo (`README.md:8-9`). La biblioteca representa un objeto por su
polinomio de conteo de puntos N(q), lee F₁ en q = 1, el paralelo como unión disjunta (suma) y la serie como
producto (multiplicación), y la dimensión como el grado en q (`tejido/f1.go:1-7`). Sobre esa base el
repositorio construye once experimentos sucesivos —superficies sobre cuerpos finitos, la forma de Weil desde los
primos, sumas exponenciales en cadena, caminantes sobre grafos que miden dimensión espectral, campos de gauge
discretos con el grupo de duplicación mód 9, un circuito LC y su exportación como nube de partículas— y mide cada
uno (`README.md:17-29`).

Lo que el sistema **no** afirma está declarado en `README.md:44-53`: publica mediciones de matemática conocida
organizadas alrededor de una idea; no demuestra la Hipótesis de Riemann, y la positividad del piso 3 se mide en
una ventana finita.

## 2. Disposición del repositorio

Módulo `github.com/nicoconvoz/Hiperespacio`, `go 1.26.5`, sin dependencias externas (`go.mod:1-3`;
`README.md:40`). Dos paquetes:

### 2.1 Paquete `tejido` (biblioteca, sin `main`)

| Archivo | Contenido (una línea) | Declaraciones clave | Capítulo |
|---|---|---|---|
| `tejido/f1.go` | Polinomios de conteo con coeficientes enteros ≥ 0; serie, paralelo, [n]_q!, lectura en q. | `Objeto` `:13`, `Serie` `:52`, `Paralelo` `:39`, `Contar` `:73` | 01 |
| `tejido/superficie.go` | Conteo #E(F_p), matriz de Gram 4 × 4 de E × E y Jacobi 4 × 4. | `PuntosCurva` `:30`, `Gram` `:77`, `Autovalores` `:91` | 01 |
| `tejido/weil.go` | Forma de positividad de Weil desde los primos (y desde ceros), señuelo de Cramér, digamma compleja, Jacobi n × n. | `Weil` `:29`, `(*Weil).Gram` `:96`, `GramCeros` `:166`, `Digamma` `:199`, `AutovaloresN` `:212` | 02 |
| `tejido/cadena.go` | Sumas exponenciales de la cuádrica camino por matrices de transferencia, estrella, conteo de ceros en cajas. | `SumaCadena` `:30`, `SumaEstrella` `:54`, `ContarCerosCaja` `:70`, `ExponenteUmbral` `:103` | 03 |
| `tejido/organismo.go` | Grafo `Red`, toros, producto, puentes, núcleo de calor, dimensión espectral, palabra Venn. | `Red` `:22`, `Toro` `:44`, `Calor` `:105`, `DimEspectral` `:135`, `OrganismoVenn` `:194` | 04 |
| `tejido/nudo.go` | Nudo (puentes dentro de una bola), dimensión local, membrana y reparto de masa entre capas. | `Nudo` `:41`, `DimLocal` `:63`, `Membrana` `:76`, `Reparto` `:85` | 04 |
| `tejido/murcielago.go` | Ecolocalización por primer eco y mapa de pliegues a una o varias alturas. | `PrimerEco` `:26`, `Mapa` `:38`, `Ecolocar` `:48`, `Volar` `:112` | 05 |
| `tejido/vortice.go` | Toro 3D con fibra ℤ/(b−1), corte que duplica el reloj, holonomía, caminante sobre (sitio, reloj), puerta de ramas. | `Vortice` `:22`, `Holonomia` `:65`, `Retorno` `:198`, `Entrar` `:229`, `Vortices` `:283` | 06 |
| `tejido/brujula.go` | Plano con dos vórtices no conmutativos (r ↦ 2r, r ↦ r + 1) sobre nueve hojas; melodías y búsqueda de la más corta. | `Brujula` `:27`, `Tocar` `:52`, `Recorrer` `:84`, `Rumbo` `:177`, `MasaPorHilo` `:199` | 06 §7 |
| `tejido/circuito.go` | Red LC de nueve hilos con conector cruzado: laplaciano, sectores de flujo, Householder + QL, Verlet, energías. | `Circuito` `:21`, `Laplaciano` `:88`, `EspectroSector` `:119`, `AutovaloresSim` `:160`, `Estado` `:277` | 07 |
| `tejido/nube.go` | Escritor del formato binario `.nube` v3 (huesos calibrados y cuatro niveles). | `NubeVortice` `:37`, `Bytes` `:155` | 07 §11 |
| `tejido/trazadores.go` | Energía y flujo por nodo del circuito; trazadores que siguen el flujo de energía. | `EnergiaNodo` `:27`, `Trazadores` `:65`, `NuevosTrazadores` `:74`, `Paso` `:101` | 08 §8.4 |

Pruebas (todas `package tejido`, internas): `f1_test.go`, `superficie_test.go`, `weil_test.go`, `cadena_test.go`,
`organismo_test.go`, `nudo_test.go`, `murcielago_test.go`, `vortice_test.go`, `brujula_test.go`,
`circuito_test.go`, `nube_test.go`, `trazadores_test.go`: doce archivos y 55 funciones `Test*`, tabuladas en el
capítulo 08, §9.

### 2.2 Paquete `main` en `cmd/tejido` (comando, sin pruebas)

| Archivo | Contenido (una línea) | Capítulo |
|---|---|---|
| `cmd/tejido/main.go` | Bandera `-piso`, despacho (`:33-54`), pisos 1 a 5 en línea (`:55-182`), llamadas a los pisos 6 a 11 (`:183-188`); ceros de ζ (`:25-30`). | 08 §2-3 |
| `cmd/tejido/mapa.go` | Piso 6: `pisoMurcielago` (`:13`) y la lámina SVG del mapa (`lamina`, `:79`). | 05 §5, 08 §4 |
| `cmd/tejido/nudo.go` | Piso 7: `pisoNudo` (`:11`), sólo salida estándar. | 08 §5 |
| `cmd/tejido/vortice.go` | Piso 8: `pisoVortice` (`:10`), sólo salida estándar. | 08 §6 |
| `cmd/tejido/circuito.go` | Piso 9: `pisoCircuito` (`:24`), `escribirWAV` (`:117`), color (`colorCara` `:150`, `hsl` `:159`, `rgbHSL` `:342`, `mezcla` `:377`, `luzMezcla` `:401`) y láminas. | 07 §7-10, 08 §7 |
| `cmd/tejido/sonido.go` | Sonificación del reloj `sonidoReloj` (`:19`). | 07 §10 |
| `cmd/tejido/placa.go` | Piso 10: `pisoPlaca` (`:30`), `renderPlaca` (`:76`), `nubeDeCampo` (`:157`). | 08 §8.1 |
| `cmd/tejido/particulas.go` | Piso 10b: `pisoParticulas` (`:30`). | 08 §8.2 |
| `cmd/tejido/nubereal.go` | Piso 10c: `pisoNubeReal` (`:25`), `nubeDeTrazadores` (`:115`). | 08 §8.3 |
| `cmd/tejido/brujula.go` | Piso 11: `pisoBrujula` (`:28`), `nota` (`:70`), `rosaBrujula` (`:84`). | 08 §8.6 |

### 2.3 Otros archivos

`go.mod`; `README.md`; `docs/HALLAZGOS.md` (mediciones, H1 a H9); `docs/index.html` (página); `docs/*.svg|png|gif|wav`
y `docs/nubes/*.nube` (artefactos del comando, tabulados en el capítulo 08, §10.4); `.zenodo.json`, `CITATION.cff`,
`LICENSE`, `NOTICE` (publicación y licencia, capítulo 08, §11); `.gitignore`, `.gitattributes`.

## 3. Convenciones comunes

### 3.1 Toros y reducción modular

Todos los espacios con coordenadas son toros (ℤ/L)^d. La reducción es md(a) = ((a mód L) + L) mód L, que da un
representante en [0, L) también para a < 0 (`tejido/vortice.go:41`, `tejido/circuito.go:34`,
`tejido/brujula.go:34`). En `Red`, `Toro(L, d)` une cada sitio con su sucesor en cada coordenada, sin enlaces
dobles cuando L = 2 (`tejido/organismo.go:43-60`; `unir` descarta lazos y duplicados, `tejido/organismo.go:30-41`).

### 3.2 Disposición de índices lineales

| Espacio | Índice lineal | Referencia |
|---|---|---|
| `Toro(L, d)` | v = Σ_j c_j·L^j (coordenada j con paso L^j) | `tejido/organismo.go:51-58` |
| `Producto(g, h)` | (u, v) ↦ u·n_h + v | `tejido/organismo.go:63-78` |
| Organismo de dos capas (`OrganismoVenn`) | capa A: 0 … n−1; capa B: n … 2n−1; puente k ↔ n + k | `tejido/organismo.go:195-210` |
| `Vortice` (3D con reloj) | idx = ((md(z)·L + md(y))·L + md(x))·m + r | `tejido/vortice.go:113-115` |
| `Circuito` (2D, nueve hilos) | i = (y·L + x)·9 + r | `tejido/circuito.go:97`, `tejido/circuito.go:292` |
| `Brujula` (2D, nueve hojas) | idx = (md(y)·L + md(x))·9 + r | `tejido/brujula.go:203` |
| `NubeVortice` (grilla) | j = fila·W + columna, fila 0 arriba | `tejido/nube.go:36`, `tejido/nube.go:56-57` |

El reloj r es siempre el índice más rápido; por eso las sumas «por hilo» se calculan como i mód 9
(`tejido/brujula.go:225-228`).

### 3.3 El reloj, el anillo y la cárcel

Para m = b − 1 (b = 10 en todo el sistema salvo `Vortice`, que acepta la base), el estado r ∈ ℤ/m representa la
cifra r, con 0 leído como m (`tejido/vortice.go:138-141`, `tejido/circuito.go:8-10`). El **anillo** son las
unidades de ℤ/m (en base 10, {1, 2, 4, 5, 7, 8}); la **cárcel**, el resto (en base 10, {0, 3, 6}, es decir
{9, 3, 6}) (`tejido/vortice.go:127-133`). La duplicación r ↦ 2r permuta el anillo en un ciclo
1 → 2 → 4 → 8 → 7 → 5 → 1 (`tejido/vortice.go:3-7`).

### 3.4 Cortes y transporte

Un **núcleo** se ubica en el centro de una plaqueta, entre x = xc, xc+1 e y = yc, yc+1; un **corte** sale de él
hacia la costura del toro y aplica una permutación del reloj al cruzarlo, de modo que localmente nada está
torcido y la torsión sólo existe «alrededor» (`tejido/vortice.go:9-15`, `tejido/circuito.go:12-13`). xc < 0
significa «sin núcleo» (`tejido/vortice.go:24`, `tejido/circuito.go:24`; en `Brujula`, xa < 0 o xb < 0,
`tejido/brujula.go:28`). Detalle por tipo en los capítulos 06 (§2, §7.3) y 07 (§1).

### 3.5 Caminante perezoso

Todos los caminantes son perezosos (la mitad de la masa se queda) y conservan masa en aritmética exacta; el
estado es un vector denso de probabilidades con doble búfer:

| Caminante | Regla de un paso | Referencia |
|---|---|---|
| Grafo `Red` | q_v = p_v/2 + Σ_{u∼v} p_u/(2·deg u) | `tejido/organismo.go:118-131` |
| `Vortice` (6 vecinos) | a/2 queda; a/12 a cada vecino, con el reloj transportado; opcionalmente apertura de ramas en el ojo | `tejido/vortice.go:150-194` |
| `Brujula` (4 vecinos) | a/2 queda; a/8 a cada vecino, con la hoja transportada | `tejido/brujula.go:209-221` |

La pereza elimina la periodicidad de paridad en grafos bipartitos (como los toros de lado par), lo que permite
leer el núcleo de calor p_t(x, x) sin oscilación; las derivaciones están en el capítulo 04, §3.

### 3.6 Determinismo

Las únicas fuentes aleatorias de la biblioteca son `rand.New(rand.NewSource(semilla))` con semilla explícita
del llamador (`tejido/organismo.go:83`, `tejido/organismo.go:144`, `tejido/nudo.go:49`, `tejido/weil.go:61`,
`tejido/trazadores.go:75`). Ninguna prueba usa el reloj del sistema ni paralelismo. Las semillas del comando están
listadas en el capítulo 08, §9.

### 3.7 Unidades

- Circuito: unidad de tiempo τ₀ = √(L₀C₀) con L₀ = 10 µH y C₀ = 1 nF; f₀ = 1/(2π·τ₀) ≈ 1,5915 MHz
  (`cmd/tejido/circuito.go:16-18`); la ecuación de nodos es V'' = −Lap V en esas unidades
  (`tejido/circuito.go:11-12`).
- Nube: el dibujo mide 1 de alto, X = 0 en el centro, Y hacia abajo (`tejido/nube.go:19-21`).
- Audio: PCM de 16 bits, un canal, normalizado a 0,9 del pico (`cmd/tejido/circuito.go:117-147`).

## 4. Grafo de dependencias entre archivos

Aristas «A → B» significan «A llama a o usa un tipo de B». Dentro de `tejido`:

```
f1.go          (independiente)
superficie.go  (independiente)
weil.go        (independiente)
cadena.go      (independiente)
nube.go        (independiente)
vortice.go     (independiente)
organismo.go   (base de grafos)
  ← nudo.go        copiar, unir, Calor, avanzar, distCentro
  ← murcielago.go  Red, Calor
circuito.go    → vortice.go (arco)
  ← trazadores.go  Estado, vecinos, Paso
  ← brujula.go     dirs2D
```

| Arista | Evidencia |
|---|---|
| `circuito.go` → `vortice.go` | `arco` en `tejido/circuito.go:290-291` |
| `trazadores.go` → `circuito.go` | `vecinos()` en `tejido/trazadores.go:28`, `:43`, `:104`; `Estado.Paso` en `tejido/trazadores.go:131` |
| `brujula.go` → `circuito.go` | `dirs2D` en `tejido/brujula.go:217` (declarado en `tejido/circuito.go:85`) |
| `nudo.go` → `organismo.go` | `copiar` `tejido/nudo.go:42`, `unir` `:53`, `Calor` `:69`, `avanzar` `:90`, `distCentro` `:98` |
| `murcielago.go` → `organismo.go` | `Calor` en `tejido/murcielago.go:27` |

Comando `cmd/tejido` → biblioteca:

| Archivo del comando | Usa de `tejido` | Usa de otros archivos del comando |
|---|---|---|
| `main.go` | `f1`, `superficie`, `weil`, `cadena`, `organismo` (`cmd/tejido/main.go:56-182`) | todas las `piso*` |
| `mapa.go` | `Toro`, `OrganismoVenn`, `Ecolocar`, `Volar` (`cmd/tejido/mapa.go:16-23`) | — |
| `nudo.go` | `Toro`, `Nudo`, `Membrana` (`cmd/tejido/nudo.go:13-30`) | — |
| `vortice.go` | `NuevoVortice` (`cmd/tejido/vortice.go:12`, `:44`) | — |
| `circuito.go` | `NuevoCircuito` (`cmd/tejido/circuito.go:28`, `:44`, `:105`) | `sonidoReloj` (`:96`) |
| `sonido.go` | `NuevoCircuito` (`cmd/tejido/sonido.go:21`) | `escribirWAV` (`:60`) |
| `placa.go` | `NuevoCircuito`, `NubeVortice.Bytes` (`cmd/tejido/placa.go:33`, `:56`) | `mezcla`, `rgbHSL`, `luzMezcla`; llama a `pisoParticulas` y `pisoNubeReal` (`:71-72`) |
| `particulas.go` | `NuevoCircuito` (`cmd/tejido/particulas.go:33`) | `mezcla`, `rgbHSL` (`:71-72`) |
| `nubereal.go` | `NuevoCircuito`, `NuevosTrazadores`, `NubeVortice.Bytes` (`cmd/tejido/nubereal.go:28-29`, `:91`) | `rgbHSL`, `colorCara` |
| `brujula.go` | `NuevaBrujula` (`cmd/tejido/brujula.go:30`) | `escribirWAV` (`:56`), `colorCara`, `hsl` (`:121-122`) |

## 5. Los once pisos y sus capítulos

| Piso | Experimento | Biblioteca | Conductor | Hallazgo | Capítulo |
|---|---|---|---|---|---|
| 1 | F₁: serie y paralelo | `tejido/f1.go` | `cmd/tejido/main.go:55-63` | H1 (`docs/HALLAZGOS.md:3`) | 01 §1 |
| 2 | Superficie E × E, índice de Hodge | `tejido/superficie.go` | `cmd/tejido/main.go:65-83` | H1 | 01 §2 |
| 3 | Positividad de Weil desde los primos | `tejido/weil.go` | `cmd/tejido/main.go:85-122` | H1 | 02 |
| 4 | La cadena (serie) contra la estrella (paralelo) | `tejido/cadena.go` | `cmd/tejido/main.go:124-153` | H2 (`docs/HALLAZGOS.md:87`) | 03 |
| 5 | El organismo y la palabra Venn | `tejido/organismo.go` | `cmd/tejido/main.go:155-182` | H3 (`docs/HALLAZGOS.md:142`) | 04 §1-4 |
| 6 | El murciélago | `tejido/murcielago.go`, `tejido/intensidad.go` | `cmd/tejido/mapa.go:13`, `cmd/intensidad/main.go` | H4 (`docs/HALLAZGOS.md:206`), H12 | 05 |
| 7 | El nudo y la membrana | `tejido/nudo.go` | `cmd/tejido/nudo.go:11` | H5 (`docs/HALLAZGOS.md:261`) | 04 §5-6 |
| 8 | El vórtice del Siete | `tejido/vortice.go` | `cmd/tejido/vortice.go:10` | H6 (`docs/HALLAZGOS.md:308`) | 06 §1-6 |
| 9 | El circuito LC del Siete | `tejido/circuito.go` | `cmd/tejido/circuito.go:24` | H7 (`docs/HALLAZGOS.md:352`) | 07 §1-10 |
| 10 | La placa, la nube viva y la nube real | `tejido/nube.go`, `tejido/trazadores.go` | `cmd/tejido/placa.go:30` (y 10b, 10c) | H8 (`docs/HALLAZGOS.md:472`) | 07 §11, 08 §8 |
| 11 | La brújula hiperespacial | `tejido/brujula.go` | `cmd/tejido/brujula.go:28` | H9 (`docs/HALLAZGOS.md:581`) | 06 §7, 08 §8.6 |

## 6. Cómo leer la especificación

1. Leer este índice (§3 fija la notación que los capítulos dan por sabida).
2. Para un piso, ir a su capítulo por la tabla de §5. Cada capítulo tiene la misma forma: **Alcance** (qué cubre
   y qué remite a otros), **Definiciones y notación**, una sección por tipo o grupo de funciones con
   **contrato** (entradas, salidas, precondiciones), **algoritmo**, **invariantes**, **complejidad** y
   **pruebas**, y al final **Límites conocidos**.
3. Para reproducir, ir al capítulo 08: §9 tabula las 55 pruebas con su tolerancia y §10 da los comandos, los
   tiempos documentados y los artefactos.
4. Una cifra medida sólo es válida tal como la reporta `docs/HALLAZGOS.md`; cuando una prueba no la fija, el
   capítulo lo dice. Lo que no se pudo verificar en el código está marcado explícitamente.

## 7. Tabla de contenidos

| Capítulo | Resumen |
|---|---|
| [00-indice-y-arquitectura.md](00-indice-y-arquitectura.md) | Este índice: propósito, disposición, convenciones, dependencias y mapa de pisos. |
| [01-f1-y-la-superficie.md](01-f1-y-la-superficie.md) | Pisos 1 y 2: el álgebra de polinomios de conteo sobre F₁ y la matriz de Gram de E × E con su índice de Hodge. |
| [02-positividad-de-weil.md](02-positividad-de-weil.md) | Piso 3: la forma de Weil construida sólo con primos sobre campanas gaussianas, el juez de ceros, los controles y la digamma. |
| [03-la-cadena.md](03-la-cadena.md) | Piso 4: la suma exponencial de la cuádrica camino como producto de matrices de transferencia, la estrella y el conteo en cajas. |
| [04-organismo-venn-nudo-membrana.md](04-organismo-venn-nudo-membrana.md) | Pisos 5 y 7: grafos, núcleo de calor y dimensión espectral, la palabra Venn, el nudo y la membrana. |
| [05-el-murcielago.md](05-el-murcielago.md) | Piso 6: la ley del primer eco, la ecolocalización de pliegues y el vuelo a varias alturas. |
| [06-el-vortice-del-siete.md](06-el-vortice-del-siete.md) | Pisos 8 y 11: el campo de gauge discreto con r ↦ 2r mód m, holonomía, puerta de ramas, y la brújula de dos vórtices. |
| [07-el-circuito-del-siete.md](07-el-circuito-del-siete.md) | Piso 9 y formato del piso 10: el circuito LC de nueve hilos, sus sectores de flujo, la simulación temporal, color, sonido y `.nube` v3. |
| [08-el-comando-y-la-reproduccion.md](08-el-comando-y-la-reproduccion.md) | El comando `cmd/tejido` piso por piso (incluidos 10, 10b, 10c y 11), los trazadores, la batería de 55 pruebas y la reproducción. |

## Límites conocidos

1. **Documentación del código desalineada con el código.** El comentario de paquete del comando habla de «tres
   pisos» (`cmd/tejido/main.go:1-11`), mientras el comando ejecuta once (`cmd/tejido/main.go:55-188`).
2. **Metadatos de publicación detrás del código.** `.zenodo.json` y `CITATION.cff` siguen en la versión 1.2.0
   (`.zenodo.json:5`, `CITATION.cff:18`) y el bloque de cita del README apunta a v1.2.0 (`README.md:57-62`),
   mientras el README ya describe once pisos (`README.md:13`, `README.md:17-29`). Ver el capítulo 08, §11.
3. **Referencias a `README.md` móviles.** Las citas `README.md:N` de los capítulos se corrigieron a la fecha de
   `c8cb8ad`; la publicación de una versión nueva reescribe el bloque de cita del README y puede desplazarlas.
4. **Sin comprobación automática de referencias.** Las citas `ruta:línea` se verificaron a mano contra
   `c8cb8ad`; cualquier edición posterior de un archivo `.go` puede desplazarlas.
5. **Alcance científico.** Lo que se publica son mediciones en ventanas finitas y sobre parámetros concretos;
   las afirmaciones continuas o asintóticas no se prueban (`README.md:44-53`).
