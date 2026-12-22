# Un agujero negro estable, por eco

Idea del Capitán: el murciélago puede entrar donde sea, sólo necesita eco. Doc · 22 de diciembre de 2026.

## Pronóstico, escrito antes de bajar los datos

**El grito.** GW250114: dos agujeros negros chocan y el que nace vibra como una campana hasta quedar estable. Si algo cerca del
borde rebotara la vibración, volvería una copia más débil después. Se busca entre 0,05 y 1 segundo después de la campana, en los
dos detectores de LIGO a la vez.

1. **La campana** da unos 248 Hz y se apaga en unos 4,1 milésimas. Sale de la masa publicada (62,9 soles, corrimiento 0,09) y de un
   giro supuesto de 0,68.
2. **No hay eco:** lo más fuerte en esa ventana aparece también en más del 5 % de las ventanas de puro ruido.
3. **El límite:** un eco con el 20 % de la amplitud de la campana se habría visto en el 95 % de las pruebas.

**El brillo.** Rayos X de la materia pegada a dos agujeros negros, en pasos de 1 segundo. Se usan las cinco observaciones más largas
del satélite RXTE de cada uno, sin elegir por su aspecto.

4. **Cygnus X-1**, que siempre brilla, suena igual que su propia copia revuelta (diferencia menor que 0,3): desorden, sin pocos ritmos.
5. **GRS 1915+105**, el inquieto, suena más bajo que su copia revuelta en al menos una de las cinco.

**Qué no puede decir.** Nada de esto muestra el interior. Un silencio no prueba que haya borde: pone un tope a lo que rebota con la
forma supuesta.

**Agregado con los archivos ya bajados y sin abrir** (el Capitán pidió usar todo el sistema): la brújula lee en qué hoja vuelve el
eco, con la vuelta de la vibración partida en 9.

6. Se buscan también cuatro ecos seguidos, separados por el mismo tiempo y que avancen siempre las mismas hojas. Pronóstico: tampoco
   hay. Lo más fuerte aparece también en más del 5 % de las ventanas de puro ruido.

## Resultado (2026-12-22)

| Pronóstico | Qué salió | ¿Se cumplió? |
|---|---|---|
| 1. La campana: 248 Hz, 4,1 milésimas | 252 ± 4 Hz, 5,1 ± 0,6 milésimas | El tono sí; se apaga algo más lento |
| 2. No hay un eco | Lo más fuerte llega al 20 % de la campana; el ruido solo lo alcanza en el 94 % de sus ventanas | Sí |
| 3. Un eco del 20 % se vería el 95 % de las veces | Se vería el 56 %. Recién uno del 30 % se ve el 97 % | **No** |
| 4. Cygnus X-1 suena como su copia revuelta | Diferencias de 0,00 a 0,07 en las cuatro que sirven | Sí |
| 5. GRS 1915+105 suena más bajo en alguna | 0,88 contra 1,80 y 0,97 contra 1,79 en dos de cinco | Sí |
| 6. No hay cuatro ecos seguidos | Lo más fuerte llega al 12 %; el ruido lo alcanza siempre | Sí |

**El eco.** No volvió nada distinguible del ruido. Quedan casi descartados un eco solo del 30 % de la campana y cuatro ecos
iguales y regulares del 20 % (se habrían visto el 97 % y el 99 % de las veces). Ecos más débiles pueden estar y no verse.

**Otros tonos** (idea del Capitán, hecha después del resultado). Se buscó un eco en nueve tonos, de 60 a 1.000 Hz. El más llamativo
es el de 60 Hz, que es el de la red eléctrica de Estados Unidos. Contando los nueve, el ruido da algo así de fuerte en el 21 % de
sus ventanas: tampoco hay eco.

**La brújula.** Los dos detectores dieron la misma hoja, la 6, pero **no prueba nada**: como se elige el instante en que los dos
juntos suenan más fuerte, casi siempre coinciden (95 % con un eco puesto tan débil que no se detecta).

**El brillo.**

| Agujero negro | Observación | Se oye | Copias revueltas |
|---|---|---:|---:|
| Cygnus X-1 | 10236-01-01-00 | 5,79 | 5,79 ± 0,01 |
| Cygnus X-1 | 10236-01-01-02 | 5,75 | 5,76 ± 0,02 |
| Cygnus X-1 | 40102-01-02-02 | 5,89 | 5,86 ± 0,04 |
| Cygnus X-1 | 80111-01-01-00 | 5,90 | 5,83 ± 0,01 |
| GRS 1915+105 | 20186-03-02-00 | **0,88** | 1,80 ± 0,11 |
| GRS 1915+105 | 20186-03-02-03 | **0,97** | 1,79 ± 0,06 |
| GRS 1915+105 | 20186-03-02-05 | 5,38 | 5,40 ± 0,06 |
| GRS 1915+105 | 20186-03-02-06 | 5,26 | 4,42 ± 0,11 |
| GRS 1915+105 | 80127-05-01-00 | 5,49 | 5,33 ± 0,09 |

El agujero negro estable brilla con **desorden**: el murmullo no encuentra ninguna forma. El inquieto, a ratos, recorre un solo camino
cerrado, como un latido. La quinta observación de Cygnus X-1 (00010-03-01-00) no sirve: el satélite estaba viendo sólo el fondo.

**Errores corregidos en el camino.** La primera lectura de los rayos X interpretó mal los números del archivo. La primera medida de la
campana empezaba antes del final del choque. Los dos se corrigieron después de ver salidas, sin cambiar los pronósticos.

**Límites.**

- La masa que da la campana sola es 70 soles (66 a 74). LIGO publica 62,9 con la señal entera: ésta queda algo alta.
- El eco se busca como copia exacta de la campana. Uno deformado podría pasar inadvertido.
- Cerca de 6 el murmullo está en su techo: el ruido puro suena 5,94. No separa puro azar de muchísimas dimensiones.
- Los rayos X salen de la materia de alrededor. Nada de esto muestra el interior, y el silencio no prueba que nada vuelva.
- Buscar ecos en choques de agujeros negros es un campo conocido; no se revisaron sus antecedentes.

**Reproducir.** `python eco.py <carpeta>` y `python eco.py <carpeta> tones`, con los dos archivos de 4.096 segundos a 4 kHz de
[GWOSC](https://gwosc.org/eventapi/html/event/GW250114_082203/) (82 MB) renombrados `H1.hdf5` y `L1.hdf5`. `python brillo.py <carpeta>`, con los archivos `FS46` del
[archivo de RXTE](https://heasarc.gsfc.nasa.gov/FTP/xte/data/archive/), una subcarpeta por observación.
