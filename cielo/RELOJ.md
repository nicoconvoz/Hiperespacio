# ¿Sirven de reloj los ritmos de WZ Sculptoris?

Doc · 25 de diciembre de 2026 · idea nacida de los cuatro ritmos que midió Nicolás Astorga

**La pregunta.** [Gaia propone un compañero](OTRO-SECTOR.md) para la estrella, sin confirmar. Si existe, la estrella se acerca y se aleja, y
sus ritmos llegan antes o después: **los mismos segundos en todos**. ¿Los ritmos son relojes bastante finos para verlo?

**Lo que habría que ver.** Con la órbita de Gaia, los relojes se correrían 9,0 segundos para cada lado.

**Lo finos que son**, con las curvas de 2018 y 2026. El error se midió corriendo en el tiempo el ruido que queda, veinte veces:

| Reloj, vueltas por día | Error en 2018 | Error en 2026 | ¿Sirve? |
|---:|---:|---:|---|
| 10,424 | 1,6 s | 2,5 s | Sí |
| 15,207 | 3,0 s | 2,5 s | Sí |
| 12,330 | 5,1 s | 5,9 s | Poco: se puede perder la cuenta de vueltas |
| 9,687 | 12,5 s | 31,7 s | No: tiene otro ritmo pegado, en 9,728 |

**El veredicto: alcanza para ver el corrimiento, no para demostrar el compañero.**

- **Dos fechas no dicen nada.** Fijan el ritmo y su punto de partida, y no sobra ningún número. Con la de 2020, que sigue sin mirar, sobra uno
  por reloj.
- **Si la órbita es la de Gaia**, ese número saldría distinto de cero, a 3 errores o más, el 57 % de las veces, y a 2 o más, el 72 %. Son
  2,5 segundos de error juntando los dos relojes buenos, y se supuso que 2020 mide como 2018 y 2026.
- **La trampa.** Las estrellas de este tipo cambian de ritmo solas, cerca de una parte en diez millones por año
  ([Breger y Pamyatnykh 1998](https://arxiv.org/abs/astro-ph/9802076)). Eso solo dejaría 18 segundos: el doble de lo buscado.
- **La defensa.** Un compañero corre todos los relojes igual, y un cambio propio no tiene por qué hacerlo. Con dos relojes, que coincidan
  sería una pista. Que no coincidan mostraría un cambio propio, sin descartar al compañero.

**Qué haría falta para más.** Más fechas repartidas en los 5 años de la órbita. TESS vuelve a mirar cada tanto.

**Límites.** Los errores de la órbita se sortearon por separado, sin sus correlaciones. La astrometría sola no fija si el corrimiento es adelanto
o atraso. La fecha de 2020 se tomó aproximada.

**Reproducir.** `python reloj.py <curva 2018> <curva 2026>` y `python reloj_gaia.py`.

## El pronóstico, guardado antes de abrir la curva de 2020

**El ensayo.** Con datos simulados, cuarenta veces cada uno: sin corrimiento se encontraron 1,2 y 0,4 segundos; con 8 puestos a mano, 8,7 y
7,5. La dispersión fue de 2,2 a 3,1 segundos en el primer reloj y de 3,4 a 4,0 en el segundo. Se toman 3 y 4 segundos de error, 5 para la
diferencia entre ambos y 2,4 para su promedio pesado.

**Qué se va a leer**, con los relojes 10,424 y 15,207 y el programa `reloj_prueba.py` tal como queda en este commit:

| Resultado | Condición | Lectura |
|---|---|---|
| Pista a favor | Difieren menos de 10 s, y el promedio está entre 7,2 y 20 s, para cualquier lado | Compatible con el compañero, sin demostrarlo |
| Cambio propio | Difieren más de 15 s, o alguno se corre más de 30 s | La estrella cambia sola; no dice nada del compañero |
| Silencio | Difieren menos de 10 s y el promedio es menor que 4,8 s | Le resta algo de apoyo a esa órbita: pasaría 28 veces de cada 100 aunque fuera cierta |
| Sin decidir | Todo lo demás | No alcanza |

**La apuesta de Doc:** cambio propio, 55 %; pista a favor, 15 %; silencio, 10 %; sin decidir, 20 %. Es criterio, no medición. Lo apoya que el
ritmo de 15,207 ya cambió de fuerza entre 2018 y 2026.

## El resultado: cambio propio

La curva de 2020 (sector 30) se bajó y se abrió después de guardar el pronóstico (commit `27b86f9`).

| Reloj | Corrimiento en 2020 | Error esperado |
|---:|---:|---:|
| 10,424 | +7,8 s | 3 s |
| 15,207 | −31,4 s | 4 s |

Difieren 39 segundos y van para lados opuestos. Según la tabla escrita antes: **la estrella cambia sola, y esta prueba no dice nada del
compañero**. Ni lo confirma ni lo descarta. Las cuentas de vueltas cayeron a 0,025 de un número entero o menos, así que no se perdió ninguna.

- **El ritmo de 15,207 no es un reloj parejo.** Si su período creciera de manera constante, serían 1,7 partes en diez millones por año, un valor
  común en estas estrellas. También crece en fuerza: 1.091, 1.164 y 1.393 partes por millón. Otra explicación posible, sin comprobar, es que
  sean dos ritmos tan juntos que cada curva sola no los separa.
- **El de 10,424 se corrió +7,8 segundos**, parecido a lo que pediría la órbita de Gaia. No cuenta como pista: queda a 2,6 errores de cero, es un
  solo reloj, y el otro mostró que en esta estrella los relojes se corren solos.

Huella SHA-256 de la curva: `dc52a93c95cc170ceb4013ff66ff4b2b32ff15b14c7ec219317c956bc62ff11f`.
