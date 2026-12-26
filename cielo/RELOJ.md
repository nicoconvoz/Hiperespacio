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
