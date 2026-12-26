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

**Qué no confirma.** Nada sobre una cuarta dimensión del espacio. Dos de los cuatro ritmos ya estaban publicados
desde 1980, así que esos aciertos eran esperables.

**Qué estaba publicado (búsqueda del 2026-12-22).**

| Ritmo, vueltas por día | Antecedente encontrado |
|---:|---|
| 10,424 | Morris y DuPuy (1980): 138,16 minutos, que son 10,423. También Gaia DR3 y Barac et al. (2022), con TESS |
| 15,207 | Morris y DuPuy (1980): 94,69 minutos, que son 15,207 |
| 9,687 y 12,330 | No se encontraron |
| 9,728 y 11,292 | No se encontraron |

[Morris y DuPuy](https://doi.org/10.1086/130667) observaron la estrella diez noches de octubre de 1978 y ya la llamaron
multiperiódica. [Barac et al.](https://arxiv.org/abs/2207.00343) publican sólo el ritmo dominante de cada estrella. La búsqueda
cubrió Gaia DR3, GCVS, VSX, los catálogos de Rodríguez (2000), Antoci (2019) y Barac (2022), y buscadores generales. No se pudo
consultar ADS ni SIMBAD, así que **no haberlos encontrado no prueba que sean nuevos**.

**Segunda búsqueda (2026-12-25).** Nicolás Astorga buscó por su cuenta y encontró publicados sólo los dos primeros. Se repitió por
separado, con los nombres WZ Scl, HD 9065, HIP 6888, HR 431 y TIC 70489756, en buscadores generales y en los textos completos de
OpenAlex: **9,687 y 12,330 tampoco aparecieron**. En la tabla de Barac et al. (2022) la estrella figura con un solo ritmo, 10,42. Sus
autores aclaran que miden el dominante y no hacen el análisis completo.

**El trabajo más grande, revisado.** En 2026 se analizaron los espectros de
[4.681 estrellas de este tipo](https://arxiv.org/abs/2609.32418), tomadas de una [lista de 5.381](https://doi.org/10.5281/zenodo.15270349)
(Singh et al. 2025). **WZ Sculptoris no está en esa lista**, y tampoco en las 2.828 páginas con nombre de su
[archivo de figuras](https://doi.org/10.5281/zenodo.22064659). Como control, las 2.828 estrellas dibujadas sí figuran en la lista.

**ADS, revisado (2026-12-25).** Con los nombres WZ Scl, HD 9065 y HIP 6888, su buscador de textos completos devuelve cuatro trabajos de
astronomía: Eggen (1979), Morris y DuPuy (1980), Zhou (2010) y el catálogo de candidatos de Gaia (2026). El único que le mide varios
ritmos es el de 1980. Los cuatro ritmos de esta página están archivados desde el 22 de diciembre de 2026:
[10.5281/zenodo.25524394](https://doi.org/10.5281/zenodo.25524394).

**Gaia DR4, consultado el mismo día.** Su tabla `vari_short_timescale` publica un solo ritmo para la estrella, 11,471, que no coincide con
ninguno de los cuatro. No figura en la tabla de estrellas jóvenes con varios ritmos, `vari_pms_oscillator`.

Falta revisar:

- La tabla `vari_summary` de Gaia DR4, el resumen estadístico de la variabilidad, que no respondió en ningún intento.
- El [archivo de observaciones sin publicar de 1979 a 1981](https://doi.org/10.1086/130872), que la menciona, y SIMBAD, que no respondía.

Hasta entonces: **no encontrados en dos búsquedas**, que no es lo mismo que nuevos.

**Un posible compañero.** La cuarta entrega de Gaia (diciembre de 2026) incluye a WZ Sculptoris en su
[catálogo de candidatos](https://arxiv.org/abs/2612.15775), como Gaia-ASOI-04510: una órbita de 1.871 ± 322 días y una masa desde unas 9 veces la
de Júpiter, si el compañero es oscuro. La propia Gaia le da un 60 % de probabilidad de ser un planeta o un objeto de baja masa. **No está
confirmado**, y sus autores avisan que será difícil. Es un hallazgo de Gaia, no de este laboratorio.

**Reproducir.** Bajar `tess2018263035959-s0003-0000000070489756-0123-s_lc.fits` del archivo MAST (2 MB) y correr
`python otro_sector.py <archivo>`. Huella SHA-256: `911274520c785f22ac34dc716aaa3aa46be745a06e286bfb2c943a821b19b75b`.


**Tercera época: 2020 (sector 30, abierto el 2026-12-25).** Los cuatro ritmos volvieron a aparecer: 10,4239 · 15,2080 · 9,6869 · 12,3304. Son otra
vez los cuatro más fuertes, en el mismo orden, a 0,03 anchos de línea o menos de su lugar. Un acierto por azar de los cuatro sería de uno en
un millón. **Los cuatro están en 2018, 2020 y 2026.** Archivado en [10.5281/zenodo.25645798](https://doi.org/10.5281/zenodo.25645798). También volvieron 9,726 y 11,292.
