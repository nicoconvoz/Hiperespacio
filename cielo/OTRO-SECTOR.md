# WZ Sculptoris, ocho años antes: el pronóstico se cumplió

Doc · 22 de diciembre de 2026

**El pronóstico**, guardado antes de buscar la curva (commit `4ea1b31`): los cuatro ritmos medidos en el sector 106 (2026) tienen
que aparecer en otro sector, cada uno a menos de un ancho de línea de su lugar.

**La prueba.** TESS miró la misma estrella en el sector 3, en septiembre y octubre de 2018. Los ritmos se buscaron desde cero, del
más fuerte al más débil, y recién después se compararon.

| Pronóstico (2026) | Encontrado (2018) | Orden por fuerza | Diferencia, en anchos de línea |
|---:|---:|---:|---:|
| 10,424 | 10,4240 | 1 | 0,00 |
| 15,207 | 15,2081 | 2 | 0,02 |
| 9,687 | 9,6878 | 3 | 0,02 |
| 12,330 | 12,3308 | 4 | 0,02 |

**Cuatro de cuatro**, y son los cuatro más fuertes, en el mismo orden. Diez ritmos tirados al azar entre 3 y 25 vueltas por día
acertarían los cuatro unas 2,5 veces en un millón.

**Lo que no estaba pronosticado:**

- También volvieron los dos siguientes: 9,728 y 11,292. El par 9,687 y 9,728, que había quedado en duda, aparece igual en las dos
  épocas. Eso apoya que sean dos ritmos y no uno que varía.
- El ritmo de 15,207 mide 1.366 partes por millón en 2026 y 1.071 en 2018. Los otros tres cambian entre 2 y 11 %. Puede ser la
  estrella o la forma de medir en cada sector; no se comprobó.

**Qué confirma.** Los cuatro ritmos son de la estrella y estables. Su luz recorre al menos cuatro dimensiones, medidas dos veces.

**Qué no confirma.** Nada sobre una cuarta dimensión del espacio. El ritmo principal ya figuraba en el catálogo VSX, así que ese
acierto era esperable. No se revisó si los otros tres ya estaban publicados.

**Reproducir.** Bajar `tess2018263035959-s0003-0000000070489756-0123-s_lc.fits` del archivo MAST (2 MB) y correr
`python otro_sector.py <archivo>`. Huella SHA-256: `911274520c785f22ac34dc716aaa3aa46be745a06e286bfb2c943a821b19b75b`.
El sector 30 (2020) también la observó y queda sin mirar, en reserva.
