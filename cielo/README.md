# El cielo de verdad: ¿se fuga gravedad hacia otra dimensión?

Esta carpeta no usa el espacio tejido: usa datos públicos de un choque real de estrellas de neutrones, GW170817.

**La pregunta.** La luz da la distancia a la galaxia del choque, NGC 4993: 40,7 ± 1,4 ± 1,9 Mpc
([Cantiello et al. 2018](https://arxiv.org/abs/1801.06080)). La fuerza de la onda gravitatoria da otra. Si parte de la onda
se perdiera en una dimensión extra, llegaría más débil y su distancia saldría mayor que la de la luz.

**El resultado (2026-12-22).** Distancia por gravedad: 43,0 Mpc (68 %: 41,3 a 44,7). Amplitud que falta:
**5 %, con un rango del 95 % de −8 % a +18 %**. El cero está adentro: no se ve fuga. Pérdidas mayores que 18 % quedan fuera
de ese rango. Las dos muestras de LIGO (giro bajo y alto) y las dos distribuciones previas probadas dan 5 o 6 %.

**De qué depende.** El ángulo del choque se toma del chorro visto con luz, entre 14° y 28°
([Mooley et al. 2022](https://arxiv.org/abs/2210.06568) da 19° a 25°, con el mismo resultado). Sin ese dato no hay medida
útil: el rango va de −145 % a +14 % en el peor caso, porque un choque inclinado y uno lejano suenan parecido.

**Control.** Una fuga agregada a mano se recupera. La de 10 % ya aparece fuera del cero, pero ayudada por el 5 % de partida;
la sensibilidad propia es de unos 13 puntos para cada lado.

**Qué no dice.** No descarta dimensiones extra pequeñas y enrolladas, ni una fuga que empiece más lejos que esta galaxia.
La cuenta es conocida: [Pardo et al. 2018](https://arxiv.org/abs/1801.08160) obtuvieron D = 4,02 (+0,07/−0,10);
aquí, con la fuga empezando a 1 Mpc, D = 4,03 ± 0,04.

**Reproducir.** Bajar los dos archivos `*_spin_PhenomPNRT_posterior_samples.dat.gz` de
[LIGO P1800061](https://dcc.ligo.org/LIGO-P1800061/public) (1,4 MB en total) y correr `python -I fuga.py <carpeta>`.
El programa comprueba su huella SHA-256. Los datos no se copian en este repositorio.

## Agujeros negros primordiales: candidatos, ninguno confirmado (consulta del 2026-12-22)

| Candidato | Qué es | ¿Sirve para medir la fuga? |
|---|---|---|
| S251112cm | Alerta de ondas de un choque con masa menor que la del Sol; [sin validar](https://arxiv.org/abs/2603.25795) | No: sin luz asociada falta la segunda distancia |
| Abell 2744-QSO1 | [50 millones de soles, dos tercios o más de la masa de su sistema](https://www.esa.int/Science_Exploration/Space_Science/Webb/Webb_reveals_black_hole_that_formed_before_its_galaxy) | No: hay luz, pero no onda gravitatoria |
| KM3-230213A | Un neutrino; hay una [propuesta](https://arxiv.org/abs/2505.23414) de agujero negro primordial de cinco dimensiones | No: es un solo evento y admite otras explicaciones |

## El murciélago sobre la luz de las estrellas (2026-12-22)

![La forma que recorre la luz de WZ Sculptoris](../docs/estrella-cuatro-dimensiones.png)

**Qué se hace.** Cada momento de una estrella es un punto: su brillo ahora y en ocho momentos anteriores. Los momentos
parecidos son vecinos. El mismo murmullo del espacio tejido se esparce por esos vecinos, y su forma de volver da la dimensión.
Mide **el comportamiento de la estrella, no el espacio que la rodea**: un ritmo es un camino cerrado (1), dos ritmos
independientes una superficie (2), cuatro una forma de cuatro dimensiones.

**La regla de lectura.** Con 1, 2, 3, 4 y 5 ritmos puestos a mano y 5 % de ruido se oye 1,07 · 2,16 · 2,60 · 3,18 · 3,57:
ordena bien, pero las altas suenan bajas y el valor depende de la señal. Con ruido de 20 % ya no sirve; el ruido puro suena 5,94.

**Lo barrido.** 8.307 curvas del sector 106 de TESS; 283 con ruido menor que 10 % y ritmo corto; 247 con momentos suficientes.
De las 22 que suenan más altas, 19 tienen más de 7.000 K, donde viven las estrellas que pulsan con muchos modos. El programa
no usa la temperatura.

**WZ Sculptoris (TIC 70489756).** Tiene al menos cuatro ritmos independientes: 10,424 · 15,207 · 9,687 · 12,330 vueltas por
día, entre 42 y 222 veces por encima de lo que queda. Los cuatro aparecen en cada mitad de los datos (13 veces o más), y
ninguna combinación de hasta seis términos los relaciona a menos de 3 anchos de línea. Por eso su luz recorre **al menos cuatro
dimensiones**. Es una pulsante ya conocida: el [catálogo VSX](https://vsx.aavso.org) le da 0,095938 días, 10,423 vueltas por día.

**Lo que el murciélago no prueba solo.** La estrella suena 4,17 ± 0,02. Copias con 3 ritmos suenan 2,61 y con 4 a 7, entre 3,84
y 3,93. Pero 3 ritmos con todo el sobrante (26 %) puesto como ruido suenan 4,23. El murciélago la señaló; las cuatro
dimensiones las sostiene el conteo de ritmos (`firmes.py`). La estrella se eligió después de mirar las que sonaban cerca de 4.

**Confirmado en otra época.** Los cuatro ritmos se pronosticaron para otro sector antes de mirarlo. En la curva de 2018 son los
cuatro más fuertes, a 0,02 anchos de línea o menos de su lugar. Los dos primeros ya
estaban publicados desde 1980 (Morris y DuPuy); los otros dos no se encontraron. Detalle en [OTRO-SECTOR.md](OTRO-SECTOR.md).

**La prueba a ciegas de Yui.** Con ritmos puestos en estrellas quietas reales, el conteo acierta 98, 94 y 75 % con ruido de 5, 10
y 25 %; el murciélago, 76, 78 y 53 % si conoce el ruido (azar: 20 %). Las estrellas reales suenan apenas más bajas que sus
copias: en el sobrante queda algo de orden. Detalle y pronósticos fallados en [PRUEBA-A-CIEGAS.md](PRUEBA-A-CIEGAS.md).

**Límites.** El conteo de ritmos y la dimensión se parecen poco en el conjunto (correlación de rangos cerca de 0,3, según cómo se ordenen los empates): los eclipses
engañan al conteo, porque un solo ritmo anguloso parece muchos. La estrella de la izquierda del dibujo suena 0,91.
En las que suenan cerca de 5, muchos ritmos y ruido no se separan.

**Reproducir.** `repasar.py`, `oir.py`, `ritmos.py`, `pared.py`, `firmes.py` y `dibujar.py`, en ese orden. Las curvas no se guardan aquí.

## Un agujero negro estable, por eco (2026-12-22)

Idea del Capitán. Se buscó si algo rebota en el agujero negro que nació del choque GW250114: **no volvió ningún eco**; uno solo del
30 % de la campana se habría visto el 97 % de las veces. En rayos X, Cygnus X-1 brilla con desorden y GRS 1915+105, a ratos, con un
solo ritmo. Pronósticos, uno fallado, y límites en [AGUJERO-NEGRO.md](AGUJERO-NEGRO.md).

**La corazonada del Capitán: el estable late en otra dirección.** En otro reloj, sí: Cygnus X-1 late cada 5,599 días, el período ya
conocido de su órbita, y GRS 1915+105 no muestra latido ahí. Los sentidos de giro no salieron opuestos. Detalle en
[CORAZONADA.md](CORAZONADA.md).

## El Sol, por eco (2026-12-22)

![El eco que atraviesa el Sol](../docs/eco-del-sol.png)

El murciélago encuentra el sonido que cruza el Sol y vuelve: el eco más fuerte llega a los 245,7 minutos. Con el instrumento en una misma
posición, se adelanta 1,63 segundos cada 100 manchas. Dos pronósticos fallaron. Detalle en [SOL.md](SOL.md).

**¿Está el Siete en el Sol?** No. La prueba la propuso Yui: con otro instrumento el avance es otro, y soles sin vórtice lo imitan una de cada nueve
veces. Los ecos impares que crecen sí se repiten en los dos instrumentos. Detalle en [SIETE-EN-EL-SOL.md](SIETE-EN-EL-SOL.md).

## La película de una estrella, al revés (2026-12-26)

Separa las estrellas que suben rápido y bajan despacio de las que hacen lo contrario. En el sector 106 quedan veinte por identificar. Detalle en
[PELICULA-AL-REVES.md](PELICULA-AL-REVES.md).

## El río de estrellas GD-1 (2026-12-26)

La rama desviada se ve clara: 41 estrellas de un lado del río y 3 del otro. El río también tiene grumos cada 17 grados, un ritmo ya publicado. El golpe de un cuerpo
invisible mejora el dibujo, pero no arma la rama entera. Rebobinando las estrellas reales, la rama vuelve al río en cinco momentos: ahí pudo ser el golpe, y el de hace 702 millones de años es el que mejor dibuja la rama, sin confirmar. Detalle en [RIO-GD1.md](RIO-GD1.md).
