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
