# La herida del río de estrellas GD-1

Doc · 26 de diciembre de 2026 · Idea: Nicolás Astorga y Yui, la ida y vuelta de la hormiga llevada a un río de estrellas

**La pregunta.** GD-1 es un río de estrellas de nuestra galaxia con un hueco y una rama desviada.
[Bonaca y otros (2018)](https://arxiv.org/abs/1811.03631) lo explican con el paso de un cuerpo invisible de entre 1 y 100 millones de soles.
¿Podemos encontrar ese golpe con las posiciones y comprobarlo con velocidades tapadas?

**Resultado.** La rama se ve con claridad: 41 estrellas de un lado del río contra 3 del lado espejo. El río además tiene un ritmo: grumos cada 17 grados.
Un golpe solo mejora mucho el dibujo, pero **no arma la rama entera**. Rebobinando las estrellas reales, la rama vuelve al río en **cinco momentos**
marcados; si hubo un golpe corto, fue en uno de ellos. El de hace 702 millones de años es el que mejor
dibuja la rama, pero no predice sus velocidades. No es una detección de materia oscura.

## Cuarta vuelta: el golpe al revés

Idea de Nicolás Astorga: no buscar el golpe desde el pasado, sino partir de la rama de hoy e invertir el tiempo.

![La rama de GD-1, rebobinada](../docs/gd1-rebobinado.png)

Se tomaron 41 estrellas reales de la rama y 131 del río a su lado, cada una con su movimiento medido, y se las llevó 1.200 millones de años hacia atrás. No se
inventó ningún golpe. **La rama oscila respecto del río y lo cruza cinco veces.** Un golpe corto separa estrellas que estaban en el río, así que tuvo que ocurrir en un cruce.
La velocidad que les sobra ahí es la que dejó el golpe.

| Cruce (millones de años atrás) | Distancia al costado (pársecs) | Velocidad que sobra (km/s) |
|---:|---:|---:|
| 205 ± 14 | 289 ± 199 | 2,7 |
| **431 ± 8** | **96 ± 72** | **3,9** |
| 702 ± 7 | 74 ± 13 | 4,6 |
| 976 ± 8 | 170 ± 96 | 4,6 |
| 1194 ± 9 | 82 ± 188 | 4,3 |

- **Por qué cinco y no uno.** La rama sube y baja como un péndulo, y cada paso por el río se parece a los otros. La cuenta no elige sola.
- **Qué lo decidiría.** La profundidad. Bastaría con que la rama esté entre 14 y 71 pársecs más cerca que el río para que cualquiera de los cinco cruces sea exacto, y
  a 8.000 pársecs eso no se puede medir hoy.
- **El golpe empujó sobre todo hacia arriba o hacia abajo**, fuera del plano en que viaja el río. Si el cuerpo pasó a 200 km/s, 3,9 km/s equivalen a unos 9 millones de
  soles por cada 100 pársecs de distancia a la que pasó.
- **Los errores de la tabla suponen esta galaxia.** Con otras cuatro, de distinta fuerza y achatamiento, el segundo cruce queda entre 412 y 447 y el tercero entre 671 y 736.
- **Que la rama cruce no prueba que haya habido un golpe**: cualquier grupo que oscile cruza el río. Dice cuándo pudo ser, si lo hubo.
- A 24 de las 41 estrellas se les puso la velocidad del medio de la rama: 21 no la tienen medida y 3 la tienen con más de 6 km/s de error. La quinta vuelta
  repite la cuenta sin ellas.

Un primer intento, que ajustaba un golpe para cada hora, no distinguía los momentos: quedó en `al_reves_rio.py`. El que sirvió es `rebobinar.py`, con `cruces.py` y
`dibujar_rebobinado.py`.

## Quinta vuelta: las pruebas de Yui

Yui auditó el informe y propuso las pruebas de esta vuelta.

### Sólo las estrellas con velocidad medida

| Estrellas de la rama | Cruces (millones de años atrás) |
|---|---|
| Las 41 | 205 · 431 · 702 · 976 · 1194 |
| **Las 20 medidas** | **205 · 430 · 701 · 978 · 1192** |
| Las 17 medidas con menos de 6 km/s de error | 205 · 431 · 701 · 979 · 1194 |
| Las 24 restantes, con velocidad supuesta | 213 · 434 · 705 · 975 · no llega a cruzar |

**Los cinco cruces no salen de las velocidades supuestas.**

### La simetría de los intervalos

Yui notó que los intervalos (226, 271, 274, 218) van corto, largo, largo, corto. **Es el reloj de la galaxia, no una huella del golpe.** Una sola estrella de prueba, apartada del
río como la rama de hoy y sin ninguna historia, cruza cada 227, 275, 286 y 244 millones de años, y después repite: 224, 275, 279, 228. El río pasa cerca del centro de la galaxia cada
346 millones de años (hace 351, 696 y 1.044). Los intervalos con ese paso en el medio son los cortos; allí la galaxia tira más fuerte y la hamaca va más rápido.

### Un río nacido de su cúmulo, sin golpe

Un cúmulo recorrió la órbita de GD-1 perdiendo estrellas por sus dos puertas. Fueron 24 nacimientos: tres pesos, cuatro lugares actuales, dos edades, goteo parejo o en pulsos.

| | GD-1 | Río nacido, sin golpe |
|---|---:|---:|
| Estrellas en la rama, −38 a −30° | **26 %** | **0 a 1,2 %** con un ancho parecido al real; hasta 6,6 % con ríos demasiado anchos |
| Fuerza del ritmo de grumos | 0,39 | 0,07 a 0,24 |

**En estos nacimientos, la dinámica propia del río no hace la herida.** Tampoco llega a la fuerza de los grumos, así que a la receta le falta algo. No se probaron una
galaxia con barra, nubes de gas, ni un cúmulo que se deshace de golpe.

### El río nacido, golpeado en cada cruce

Un cuerpo por vez, 500 intentos por búsqueda, elegido sólo por los lugares. Después se destaparon las velocidades.

| Cruce | Búsquedas | Mejora en lugares | Velocidades tapadas | Parte en la rama (real 26 %) |
|---:|---:|---|---|---|
| 205 | 2 | 28 · 39 | −25 · −11 | 6 · 10 % |
| 431 | 3 | 44 · 42 · 46 | 0 · −24 · +3 | 18 · 6 · 15 % |
| **702** | **4** | **72 · 60 · 69 · 61** | −4 · +3 · +1 · −6 | **21 · 19 · 17 · 17 %** |
| 976 | 3 | 41 · 50 · 45 | +2 · 0 · −3 | 8 · 14 · 7 % |
| 1194 | 1 | 48 | −28 | 7 % |

- **El cruce de 702 gana siempre.** Sus cuatro búsquedas, sobre tres ríos distintos, superan a las nueve de las otras fechas, y coinciden: el golpe cae hoy entre −26 y −28°, empuja
  12 a 16 km/s y pesa 6,4 a 7,9 millones de soles si pasó a 200 km/s. Con otra velocidad, el peso cambia en proporción.
- **Falla la exigencia de Yui.** Las velocidades tapadas quedan alrededor de cero: el cuerpo dibuja la rama, pero no predice cómo se mueve. **No está confirmado.**
- Es también el cruce que pasa más nítido por el costado: 74 ± 13 pársecs. Para que sea exacto, la rama tendría que estar 71 ± 16 pársecs más cerca que el río.
- 1194 tiene una sola búsqueda y todas usan la misma galaxia y el mismo peso de cúmulo (10.000 soles).

Programas: `medidas.py`, `nacer.py` y `golpear_nacido.py`.

## Tercera vuelta: todas las herramientas juntas

**El espejo.** Se comparó un lado con el otro por todo el río. Sólo se distingue la rama, entre −40 y −27,5 grados. Entre −35 y −30 no apareció nada igual en
400 ríos con los lados sorteados. `rio_murcielago.py`

**El murciélago.** El murmullo soltado en la rama entra al río alrededor de −32 (entre −36 y −28). Pero la rama corre casi paralela, así que eso dice dónde está y
no de dónde salió. La dimensión del tramo herido, 3,7, no se distingue de la de los tramos quietos, 3,8.

**El eco.** Los grumos vuelven cada 17,4 grados, con 39 % de cambio; no pasó en 600 ríos al azar. Las estrellas de al lado no muestran ese ritmo, así que no
parece cosa del telescopio. Con sólo las brillantes no alcanza: por azar pasa en 5 de cada 100. Ya estaba publicado:
[Ibata y otros (2020)](https://arxiv.org/abs/2002.01488) midieron grumos cada 2,64 ± 0,18 kiloparsecs y los explican sin ningún golpe. Los nuestros son unos 2,4. `rio_ritmo.py`

**La hormiga: un río con ancho real que vuelve exacto.** Setecientas estrellas con el ancho medido caminan hacia atrás, reciben uno o dos golpes y vuelven con los mismos
pasos. Sin golpe, cada una regresa a su lugar con diferencia cero. `ancho.py`

| Control | Se puso | Se leyó, con otras estrellas simuladas |
|---|---|---|
| Hora (millones de años) | 270 · 495 · 585 · 888 | 246 · 822 · 900 · 894 |
| Lugar (grados) | −30,5 · −40,1 · −49,2 · −49,2 | −32,5 · −42,4 · −54,8 · −45,7 |
| Masa (millones de soles, a 200 km/s) | 29 · 54 · 13 · 10 | 24 · 39 · 19 · 5 |
| Río sin golpe | ventaja 4,7 | |

El lugar sale a menos de 6 grados y la masa dentro de un factor 2,2. **La hora no es confiable.** Buscando con las mismas estrellas con que se plantó, todo salía mejor;
esa prueba no vale.

**GD-1, seis búsquedas con un golpe:**

- Ventaja por posiciones entre 82 y 101, contra 4,7 sin golpe y un techo de 228.
- Lugar entre −50 y −36 grados. La hora se va siempre hacia el borde más viejo que se le permite, aun con 1.200 millones de años.
- Masa entre 5 y 10 millones de soles si pasó a 200 km/s; con otra velocidad, cambia en proporción. Cae dentro del rango publicado.
- Pone en la rama entre 3 y 8 % de las estrellas de su tramo; la real tiene 23 %.
- Las velocidades tapadas se oponen en cuatro búsquedas (cerca de −11) y no en las dos con otras estrellas simuladas (+2 y +3).

**Con dos golpes** (tres búsquedas) la ventaja es la misma, de 96 a 102, con el doble de perillas: no hay motivo para preferirlos. Llegan a poner 14 % en la rama, pero abren el
hueco en otro lugar. Un par de golpes plantado tampoco se recuperó.

**Qué cambia de la segunda vuelta.** Allí las seis épocas señalaban de −35 a −32 grados. Con el ancho real ese acuerdo desaparece: era efecto del río fino.

**Qué falta.** El ritmo de grumos indica que el río nació con textura propia, y aquí se lo supuso parejo. Lo próximo sería hacerlo nacer de su cúmulo, con sus grumos, y recién entonces golpearlo.

## Segunda vuelta, con muchas más estrellas

Se usó la [tabla de Tavangar y Price-Whelan](https://zenodo.org/records/15428120), que trae el campo entero. Las estrellas se eligieron por color y movimiento,
**sin mirar de qué lado del río están ni su velocidad hacia nosotros**: 786 estrellas, unas 693 del río y 372 con esa velocidad medida.

| Tramo (grados) | Sobre el río | Lado de la rama | Lado espejo | Fondo esperado |
|---|---:|---:|---:|---:|
| −50 a −45 | 93 | 2 | 2 | 0,8 |
| −45 a −40 | 57 | 2 | 3 | 3,0 |
| −40 a −35 | 54 | **11** | 2 | 0,8 |
| −35 a −30 | 55 | **30** | 1 | 1,5 |
| −30 a −25 | 77 | 10 | 4 | 3,8 |
| −25 a −20 | 38 | 4 | 5 | 2,2 |

El río también se afina entre −45 y −30 y entre −25 y −20. La rama viaja con el río: 34 estrellas dan −0,4 ± 0,9 km/s respecto de la línea del río.
La rama y el hueco ya estaban publicados; esto los vuelve a encontrar con una selección propia.

**El golpe, época por época.** En cada una se buscó el mejor golpe con las posiciones y las velocidades de media rama. La otra mitad quedó tapada.

| Hace (millones de años) | Lugar | Ventaja por posiciones | Mitad tapada | Parte de las estrellas en la rama |
|---|---:|---:|---:|---:|
| 50 a 150 | −35,3 | 65 | −4,0 | 6 % |
| 150 a 300 | −33,7 | 51 | +1,6 | 4 % |
| 300 a 450 | −33,4 | 64 | −0,6 | 4 % |
| 450 a 600 | −33,7 | 59 | −3,9 | 5 % |
| 600 a 750 | −32,1 | 57 | −1,1 | 3 % |
| 750 a 900 | −33,4 | 61 | −0,7 | 4 % |
| **Río verdadero** | | techo: 168 | | **23 %** |

- **Cuándo:** no se sabe. Las seis épocas empatan.
- **Dónde:** todas coinciden en un tramo de tres grados.
- **Con qué:** los mejores golpes piden entre 1 y 19 millones de soles, si el cuerpo pasó a 200 km/s. Como no explican la rama entera, no es una medida.
- **Las velocidades tapadas** no premian ni castigan a estos golpes. Sí descartan al que habían elegido las posiciones solas, reciente y fuerte: −33.
- **Control.** Otros golpes del modelo arman ramas con 15 a 35 % de las estrellas (17 de 3.000), así que puede hacerlas, pero ninguna con la forma de la real.

**Dos errores corregidos en el camino.** Un golpe que no dejaba estrellas en un lugar se contaba como si hubiera pronosticado mal la velocidad. Y el río simulado
tenía muy pocas estrellas justo donde pega el golpe. Las velocidades de la primera vuelta, más abajo, tienen el primer error.

**Qué falta.** Un río con su ancho y su historia real, más de un golpe y otras causas, como una
[galaxia madre](https://arxiv.org/abs/2612.04488). El trabajo de 2018 sí logró una rama con un golpe; no se reprodujo su modelo.

# Primera vuelta, sólo con DESI

## Cómo se hizo

1. **La órbita del río.** Se ajustó a los datos de [DESI](https://zenodo.org/records/19889980): entre 14 y 21,5 kiloparsecs del centro de la
   galaxia. Caminada 900 millones de años hacia atrás y de vuelta, regresa al mismo lugar.
2. **De adentro hacia afuera.** Se lanzaron 18.000 cuerpos invisibles, con hora, lugar, tamaño y fuerza al azar, y cada río caminó hasta hoy.
3. **La unión.** Se eligió el golpe que mejor dibuja las posiciones y se lo afinó. Recién después se destaparon las velocidades.

La vuelta directa, llevar cada estrella hacia atrás hasta el golpe, **no se hizo**: con el error de hoy en las velocidades, en 500 millones de años cada una
se corre unos 2 kiloparsecs.

## La prueba con ríos inventados

Treinta ríos con las mismas estrellas y errores que el verdadero, y ramas de un tamaño parecido.

| | Sin golpe (16) | Con golpe (14) | GD-1 |
|---|---:|---:|---:|
| Ventaja del golpe según las posiciones | de −0,3 a 4,3 | de 49 a 412 | **9,5** |
| Ventaja en las velocidades tapadas | de −1,4 a 2,6 | de −17 a 85 | **−7,4** |

- **Saber si hubo un golpe:** bien, sin mezclas entre los dos grupos.
- **Saber dónde fue:** a menos de 5 grados en 10 de 14.
- **Saber cuándo fue:** mal, a menos de 25 % en 3 de 14. La hora que da este método no sirve.
- **Las velocidades tapadas:** a favor del golpe en 8 de 14. Es una prueba floja.

GD-1 queda por encima de los ríos sin golpe y muy por debajo de los golpeados. Además, el golpe elegido pronostica mal las velocidades y cae a 15 grados,
lejos de la rama. **No se lo puede tomar como hallazgo.**

## Lo que sí se ve

- Entre −40 y −30 grados, del lado de la rama hay 7 estrellas que se mueven con el río, y 1 del lado opuesto. Por azar pasa 7 de cada 100
  veces, y se miraron diez tramos: solo, no prueba nada. `espejo_rio.py`
- Las 12 estrellas de la rama se mueven casi igual que el río: 0,9 ± 1,1 km/s de diferencia. Encaja con lo publicado.

## Límites

- La lista de DESI eligió las estrellas usando también su velocidad, así que las velocidades no estaban tapadas del todo.
- No se usó el hueco: DESI no mira todos los tramos por igual.
- Se supone un solo golpe, un río fino y una galaxia quieta. No se probaron otras explicaciones, como una galaxia madre.
- Un golpe tampoco diría de qué está hecho el cuerpo.

**Reproducir.** Con las tablas de DESI en una carpeta: `rio.py <carpeta>`, `golpe.py biblioteca <carpeta> 1 6000` (también con 2 y 3),
`juez.py mapa <carpeta>`, `juez.py siembra <carpeta> 21 8` y `juez.py rio <carpeta>`.
Segunda vuelta: `rio_tabla.py <tabla.mrt> <carpeta>/campo.npy`, `campo.py <carpeta>`, `epocas.py <carpeta> 2 50 150` (y las demás épocas) y `capaz.py <carpeta>`.
