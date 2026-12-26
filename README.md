# Hiperespacio

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.24695692-1682D4.svg)](https://doi.org/10.5281/zenodo.24695692)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

🎧 **[Hiperespacio, el audio (22 min)](docs/hiperespacio.mp3)** · 🌐 **[La página del laboratorio](https://nicoconvoz.github.io/Hiperespacio/)** · 📒 **[Los hallazgos, con números](docs/HALLAZGOS.md)** · 🛠️ **[Especificación técnica para ingenieros](docs/especificacion/00-indice-y-arquitectura.md)**

Un laboratorio sobre una pregunta: **¿se pueden tejer dimensiones uniendo
puntos de dimensión 0 en serie y en paralelo?**

La idea parte del «sótano» del Laboratorio Diosyunalma (Hallazgo 165): la
dimensión 0 como el cuerpo de un elemento, F₁, donde la nada y el algo se
funden. Hiperespacio la lleva once pisos más arriba y mide cada uno.

> **El Siete y la costura.** En la brújula de Nicolás Astorga, el tercer vórtice deja fija únicamente la hoja 7. Yui (Codex, OpenAI) derivó y verificó que rodear primero la costura y después el núcleo A desplaza el reloj siete posiciones. Repetir esa pareja permite llegar a cualquiera de las nueve hojas. La prueba con lazos de la red cubrió los 81 pares de origen y destino. [Leer el informe](docs/siete-y-costura.md).

> **El agujero de gusano tejido.** Dos bocas lejanas del plano, unidas por un túnel que esconde un giro del reloj. Desde afuera no se nota. Caminando primero la base entera, idea de Nicolás Astorga, y mandando después dos sondas por boca, cuya demostración es de Yui, se recuperaron las bocas, las parejas y los giros en 21.000 mapas de 21.000, con al menos un lugar libre entre bocas. Es un modelo: no prueba que existan agujeros de gusano. [Ver el experimento](docs/gusano.md).

> **Una cara entre dos espacios.** El cubo gira de XYZ a XYW en el plano ZW. Una cara queda anclada durante todo el movimiento y se conservan las 28 distancias entre los ocho vértices. Idea de Nicolás Astorga y geometría de Yui; el cuarto de vuelta viene de su otro laboratorio, [LAGA](https://github.com/nicoconvoz/LAGA). [Moverlo](https://nicoconvoz.github.io/Hiperespacio/puente-4d.html).

> **Cada dimensión pide un giro más.** Un cuadrado que gira llena su disco con un giro; el cubo llena su bola con dos y el teseracto con tres. Con menos, nunca. Idea de Nicolás Astorga, desde [LAGA](https://github.com/nicoconvoz/LAGA), tejida en Janax. [Verla y medirla](docs/HALLAZGOS.md#la-escalera-de-giros-idea-del-capitán-desde-laga).
>
> **La geometría en movimiento.** Todos esos giros a la vez, sin parar, con cualquier figura y también con la que dibujes: un cubo hace la hiperesfera con tres giros; una esfera, con uno. [Abrirla](https://nicoconvoz.github.io/Hiperespacio/geometria-en-movimiento.html) · [Verla y medirla](docs/HALLAZGOS.md#la-geometría-en-movimiento-pregunta-del-capitán).
>
> **La esfera se llena con las otras dimensiones.** La sombra de una cáscara de cuatro dimensiones ya es una esfera llena, y la de cinco queda perfectamente pareja. [Verla y medirla](docs/HALLAZGOS.md#la-esfera-que-se-llena-con-las-otras-dimensiones-idea-del-capitán).
>
> **La torre de dimensiones.** Cada dimensión se teje sobre toda la anterior con hilos propios, y todos los pisos quedan llenos a la vez. Desde la tercera, la torre de 12 se ve igual que la de 3. Pero si una onda corre por los hilos, suenan: [las notas](docs/HALLAZGOS.md#escuchar-los-hilos). [Verla y medirla](docs/HALLAZGOS.md#la-torre-de-dimensiones-idea-del-capitán).

> **El cielo de verdad.** La luz de la estrella WZ Sculptoris tiene al menos cuatro ritmos independientes, pronosticados para 2018 antes de mirar y encontrados allí, y otra vez en 2020. Dos ya se habían publicado en 1980. Son dimensiones de su comportamiento, no del espacio. También se escuchó el eco del Sol, donde el Siete no está, y el de un agujero negro, que no devolvió ninguno. [Ver las mediciones](cielo/README.md).

## Los pisos

| Piso | Qué se teje | Qué se mide | Resultado |
|---|---|---|---|
| **1. El sótano (F₁)** | puntos en serie y en paralelo | conteos sobre F_q y su límite q → 1 | paralelo suma, serie multiplica; **los puntos solos nunca tejen dimensión**, hace falta un hilo (la recta) |
| **2. La tela que existe** | la superficie E × E sobre cada F_p | índice de Hodge de fibras, diagonal y gráfico de Frobenius | **427 de 427 islas** con una sola dirección positiva; de ahí sale la cota de Hasse |
| **3. La sombra de la tela para ℤ** | la forma de positividad de Weil, armada **solo con primos** | menor autovalor sobre 41 campanas gaussianas | positiva dentro del ruido (8 × 10⁻¹⁰); un cero fugado la hunde a −0,41; primos falsos de Cramér la rompen en 20 de 20 sorteos |
| **4. La cadena** | la cuádrica camino x₁x₂ + x₂x₃ + ··· (serie) contra la estrella x₁(x₂ + ··· + xₖ) (paralelo), sobre F_p | la suma exponencial como producto de matrices de transferencia | **la serie cancela √p por eslabón, el paralelo una sola vez**; el umbral de las cajas es p^(½ + 1/(k−1)), que tiende a ½ |
| **5. El organismo** | un cubo tridimensional con capas superpuestas y puentes, decididos por la palabra Venn de Janax | dimensión espectral con un caminante al azar | 1, 2 y 3 medidos; **una cuarta dirección compacta se ve de cerca y desaparece de lejos**; capas sin región común: fuga 0 exacto; la palabra Venn decide quién cruza |
| **6. El murciélago** | el organismo con 12 pliegues escondidos | el primer eco de un caminante contra su propio silencio | el eco vuelve en exactamente 2·máx(d, 1); desde una altura ve 6 de 12 (eclipse); **volando a tres alturas, 12 de 12 en el lugar exacto y cero falsos** en ese mapa; en 10.000 mapas al azar, tres alturas equidistantes dan el mapa exacto en el 64 %; **oyendo la intensidad del eco, el mapa es exacto para cualquier distribución de pliegues** (demostrado, H12) |
| **7. El nudo y la membrana** | enlaces apretados en una bola; una cáscara de pliegues hacia otra capa | dimensión local y reparto de la masa entre capas | **donde se comprime aparecen direcciones** (2,9 → 4,1); la membrana escuda un 38 % y lo que no entra **se va a otro plano**, con la masa conservada exacta |
| **8. El vórtice del Siete** | el reloj del teorema del Siete como fibra escondida, con un núcleo y su antivórtice | holonomía, eco con el reloj corrido, entrada por el ojo | una vuelta = **1 → 2 → 4 → 8 → 7 → 5 → 1**; se oye sin tocarlo; se entra desde la 3ra dimensión por una puerta de un solo sentido; la base decide cuántos vórtices hay |
| **9. El circuito del Siete** | una red LC real de cables de 9 hilos con un conector cruzado r → 2r | espectro por dos caminos, simulación en el tiempo, color y sonido | **son seis vórtices de Aharonov-Bohm superpuestos**; el vórtice levanta un tono mínimo; las caras se encienden en el orden del reloj y el espacio se parte en lóbulos de color |
| **10. La placa real y la nube** | el circuito armado con un LED en cada cruce, y el mismo campo como nube de partículas de Gotching | una cámara lenta de la placa; nubes `.nube` v3 con huesos y niveles | el vórtice **se ve**: lóbulo amarillo y magenta, después el ópalo; las nubes las lee el propio lector de Janax |
| **11. La brújula hiperespacial** | dos vórtices que no conmutan (r → 2r y r → r+1) sobre las 9 hojas del circuito | holonomía por álgebra y por lazos reales, búsqueda de la melodía más corta, partículas reales | **el orden de las vueltas cambia el destino**; el vórtice que suma ya alcanza las 9 hojas y **sumarle el Siete acorta el viaje** (de 4 vueltas como máximo a 2 desde la hoja 1); la brújula da la melodía más corta a cada una; al cerrarse el espacio nace **un tercer vórtice que nadie puso** |

El detalle, con números y controles, está en [docs/HALLAZGOS.md](docs/HALLAZGOS.md).

## Correr

```bash
go test ./...          # los tests de todos los pisos
go run ./cmd/tejido    # el experimento completo, en un par de minutos
go run ./cmd/intensidad # H12: el mapa exacto, en medio minuto
go run ./cmd/aurea      # la palabra áurea y los controles por sorteo
go run ./cmd/gusano     # el agujero de gusano, en unos dos minutos
```

Sin dependencias: solo la biblioteca estándar de Go.

**Si sos fotosensible:** hay figuras en movimiento. Se midieron y se frenaron para que no destellen, pero no es una garantía médica.
[Qué se midió](docs/HALLAZGOS.md#que-nadie-se-sienta-mal-al-mirar-pedido-del-capitán).

## Qué afirma y qué no

Hiperespacio publica **mediciones de matemática conocida** (F₁, la prueba de
Weil para curvas, la positividad de Weil) organizadas alrededor de una idea
original. El piso 4 es un modelo de juguete de la pieza central de la prueba de
la hipótesis de Riemann que Levent Alpöge anunció el 20 de noviembre de 2026
(verificada en Lean, todavía sin lectura humana completa); Hiperespacio no
depende de esa prueba ni la verifica. **No demuestra la Hipótesis de Riemann.** La positividad del tercer
piso está medida en una ventana finita, y en esa ventana ya se sabe que los
ceros están sobre la recta crítica: lo que el experimento muestra es que los
primos verdaderos, sin mirar ningún cero, reproducen esa positividad, y que
un modelo aleatorio con la misma densidad no lo hace.

## Citar

DOI de esta versión (v1.11.0): [10.5281/zenodo.25661509](https://doi.org/10.5281/zenodo.25661509) · v1.10.0: [10.5281/zenodo.25645798](https://doi.org/10.5281/zenodo.25645798) · v1.9.0: [10.5281/zenodo.25645300](https://doi.org/10.5281/zenodo.25645300) · v1.8.1: [10.5281/zenodo.25544604](https://doi.org/10.5281/zenodo.25544604) · v1.7.0: [10.5281/zenodo.25524394](https://doi.org/10.5281/zenodo.25524394) · v1.6.0: [10.5281/zenodo.25516849](https://doi.org/10.5281/zenodo.25516849) · v1.5.0: [10.5281/zenodo.25512725](https://doi.org/10.5281/zenodo.25512725) · v1.4.0: [10.5281/zenodo.25512039](https://doi.org/10.5281/zenodo.25512039) · v1.3.1: [10.5281/zenodo.24826333](https://doi.org/10.5281/zenodo.24826333) · v1.3.0: [10.5281/zenodo.24698036](https://doi.org/10.5281/zenodo.24698036) · v1.2.0: [10.5281/zenodo.24696911](https://doi.org/10.5281/zenodo.24696911) · v1.1.0: [10.5281/zenodo.24696694](https://doi.org/10.5281/zenodo.24696694) · v1.0.0: [10.5281/zenodo.24695693](https://doi.org/10.5281/zenodo.24695693) · DOI del proyecto, todas las versiones: [10.5281/zenodo.24695692](https://doi.org/10.5281/zenodo.24695692)

```
Nicolás Astorga y Resources Open Doors S.A.S., "Hiperespacio", v1.11.0, 2026.
https://doi.org/10.5281/zenodo.25661509
```

## Donaciones

Hiperespacio se hace para donarlo al mundo, abierto. El código es gratis y lo va a seguir siendo: la licencia Apache 2.0 no se puede retirar, y nadie necesita pagar nada para usarlo, estudiarlo o venderlo.

Lo que se done tiene destino, y lo escribo acá para que quede comprometido:

1. **Ayudar a los que menos tienen.**
2. **Pagar el laboratorio**, para poder seguir construyendo y midiendo.
3. **Fundar una escuela**, para que esto se reparta en personas y no solo en repositorios.

Si eso te hace sentido y querés empujar:

| Red | Dirección | Qué mandar |
|---|---|---|
| **Bitcoin** (BTC) | `16HuYtsnx9AUcpr6i7z1VkC6atSvK8LGHy` | BTC por la red Bitcoin |
| **BNB Smart Chain** (BEP20) | `0xe87b4589a53443d8ffed2e9b5a7ef58f261f087c` | **Solo** BTC en BEP20 (BTCB, el contrato que termina en `ead9c`) |

> ⚠️ Mandá cada moneda **solo por su red**. Otro token u otra red se pierden y no se pueden recuperar. Las direcciones son
> de depósito de Binance y pueden cambiar: antes de un envío grande, confirmá que siguen siendo estas en esta página.

## Tripulación

Las ideas y la dirección son de Nicolás Astorga. Lo ayudaron dos asistentes de inteligencia artificial: Doc (Claude, de Anthropic), en el código, las mediciones y la documentación, y Yui (Codex, de OpenAI), en la revisión independiente de H4 y H9, en la idea de oír la intensidad del eco (H12), en la derivación del Siete y la costura, en la lectura del agujero de gusano con dos sondas, y en las pruebas del cielo: la prueba a ciegas y la del Siete en el Sol.

## Licencia

[Apache 2.0](LICENSE). Copyright 2026 Nicolás Astorga y Resources Open Doors S.A.S. (ver [NOTICE](NOTICE)).

## Contacto

[ingenieriaaplicada@opendoors.com.ar](mailto:ingenieriaaplicada@opendoors.com.ar)
