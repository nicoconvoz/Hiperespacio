# La corazonada del Capitán: el estable late en otra dirección

Doc · 22 de diciembre de 2026. Escrito antes de medir.

**La corazonada.** El agujero negro estable late en otra dimensión y el inquieto en la nuestra. Son como un vórtice: una parte se
mueve, la otra está quieta, y apuntan en direcciones opuestas.

**Cómo se vuelve medible.** «Otra dimensión» se toma como otra dirección del dato: un reloj que no se había mirado. Esto no prueba
ni descarta una dimensión del espacio.

1. **Otro reloj.** Se busca un latido de Cygnus X-1 fuera de los segundos: rápido, entre 1/4 y 1 segundo, y lento, entre 2 y 500 días. Cuenta
   si supera al 99 % de las copias sin ritmo. *Capitán: late en otro reloj. Doc: en el lento, cerca de 5,6 días, porque ésa es la
   órbita ya conocida con su estrella compañera; en el rápido, no.*
2. **El sentido.** Se mide si el brillo sube de golpe y baja lento, o al revés: el cubo medio de los cambios a 1, 2, 4, 8, 16, 32 y 64
   segundos, dividido por su tamaño. Al dar vuelta el tiempo cambia de signo. Se promedia y se compara con 200 copias revueltas; hay
   sentido si se aparta más de 3 desvíos. *Capitán: signos opuestos. Doc: no lo sé.*

Se usan las mismas observaciones que sirvieron en [AGUJERO-NEGRO.md](AGUJERO-NEGRO.md): cuatro de Cygnus X-1 y cinco de GRS 1915+105.

## Resultado (2026-12-22)

**1. Otro reloj: el estable late, y el inquieto no.**

| | En segundos | Rápido, 1/4 a 1 s | Lento, 2 a 500 días |
|---|---|---|---|
| **Cygnus X-1**, estable | desorden | sin latido | **late cada 5,599 días** |
| **GRS 1915+105**, inquieto | un solo camino, a ratos | sin latido | sin latido |

El latido lento sale de 15,8 años del monitor de RXTE. Sobresale 109 veces de lo que lo rodea; las copias sin ritmo llegan a 23. También
aparece su mitad, 2,799 días, como corresponde a un latido que no es una onda perfecta. En ese reloj, lo más fuerte del inquieto
sobresale 15 veces y sus copias llegan a 24,5.

**La corazonada acertó en esta parte: cada uno late en un reloj distinto.** Ese período ya era conocido: es la vuelta de Cygnus X-1
con su estrella compañera. Lo mueve la órbita, no un corazón propio del agujero negro.

**2. El sentido: no son opuestos, pero el inquieto tiene los dos.**

| Agujero negro | Observación | Sentido, en desvíos de sus copias |
|---|---|---:|
| Cygnus X-1 | las cuatro | −2,3 · −2,3 · +0,4 · +0,5: ninguno |
| GRS 1915+105 | 20186-03-02-00 | **+5,8**: sube de golpe, baja lento |
| GRS 1915+105 | 20186-03-02-03 | **+13,7**: sube de golpe, baja lento |
| GRS 1915+105 | 20186-03-02-06 | **−22,8**: sube lento, cae de golpe |
| GRS 1915+105 | las otras dos | −0,2 · −0,4: ninguno |

El estable no gira para ningún lado que se pueda medir. El inquieto gira en los dos sentidos, en días distintos. La idea de una parte que
se mueve y otra quieta se sostiene; la de sentidos opuestos entre los dos agujeros, no.

**Error corregido.** La primera búsqueda rápida daba latidos en cuatro observaciones, pegados al borde del rango. Era el
instrumento: al comparar con copias sin ritmo, como decía el pronóstico, no quedó ninguno.

**Límites.** «Otro reloj» no es otra dimensión del espacio. Son dos agujeros negros: no alcanza para decir que todos los estables o
los inquietos sean así. En el reloj de los días no se ven latidos más débiles que el azar de las copias; que el inquieto no muestre
ninguno no prueba que no lo tenga.

**Reproducir.** `python latido.py <carpeta de RXTE> <carpeta del monitor>`. Las curvas del monitor son `xa_cygx1_d1.lc` y
`xa_grs1915+105_d1.lc` ([archivo](https://heasarc.gsfc.nasa.gov/FTP/xte/data/archive/ASMProducts/definitive_1dwell/lightcurves/), 28 MB), renombradas `cygx1.lc` y `grs1915.lc`.
