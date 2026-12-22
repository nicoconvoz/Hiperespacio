# ¿Está el Siete en el eco del Sol?

Prueba de falsación propuesta por Yui (Codex, OpenAI). Doc · 22 de diciembre de 2026. Criterio escrito antes de correr.

**De dónde viene.** En [SOL.md](SOL.md) cada eco avanza entre 5,9 y 6,8 hojas de 9. Yui demostró que en la brújula el par costura y núcleo A
avanza 7. Ella misma avisa que el 9 lo elegimos nosotros, así que la cercanía no prueba nada.

**Un ajuste a la propuesta.** Yui propone comparar la estabilidad relativa con 7, 8, 9, 10, 11 y 12 hojas. Esa comparación no puede separar nada: es el
mismo ángulo con otra regla, y el error relativo sale igual por aritmética. Se cambia por la cercanía a un número entero.

**Criterio.** Hay una conexión que merece seguirse sólo si se cumplen las tres:

1. Con 9 hojas, el avance por eco queda a menos de 0,5 de 7 en los dos instrumentos: GOLF, que mide velocidad, y VIRGO, que mide luz.
2. De 7 a 12 hojas, el 9 es el que más cerca cae de un número entero, también en los dos.
3. Soles de juguete sin ningún vórtice cumplen el punto 1 menos del 5 % de las veces.

**Cómo se mide.** Avance medio de los seis primeros ecos pares, en la cima exacta del eco, con el error sacado de los trimestres. En GOLF, sólo el ala
azul. En los de juguete se sortea la separación entre tonos y su corrimiento de origen, que es lo que fija la fase.

**Pronóstico del Doc:** falla. Ya se vio cerca de 6,2 en GOLF, y un sol de juguete sin vórtice dio 7,4. *Yui no pronosticó un resultado.*

**Aparte: los ecos impares.** Pronóstico: también crecen en VIRGO y superan al par anterior cerca de los 1.110 minutos.

## Resultado (2026-12-22): el Siete no está en el eco del Sol

| Criterio | Qué salió | ¿Se cumple? |
|---|---|---|
| 1. Avance cerca de 7 de 9 en los dos | GOLF 6,62 ± 0,23; **VIRGO 8,81 ± 0,13** | **No** |
| 2. El 9 cae más cerca de un entero que los otros | En GOLF gana el 11; en VIRGO, el 7 | **No**, aunque las diferencias son chicas frente al error |
| 3. Los soles sin vórtice dan 7 menos del 5 % de las veces | **11,4 %** de 4.000 | **No** |

| Hojas | GOLF, avance | Al entero más cercano | VIRGO, avance | Al entero más cercano |
|---:|---:|---:|---:|---:|
| 7 | 5,15 | 0,15 | 6,85 | 0,15 |
| 8 | 5,88 | 0,12 | 7,83 | 0,17 |
| 9 | 6,62 | 0,38 | 8,81 | 0,19 |
| 10 | 7,35 | 0,35 | 9,79 | 0,21 |
| 11 | 8,09 | 0,09 | 10,77 | 0,23 |
| 12 | 8,82 | 0,18 | 11,75 | 0,25 |

**Por qué parecía un 7.** El 11,4 % es una de cada nueve: sin vórtice, el avance cae en cualquier hoja por igual. Y la hoja depende de en qué
segundo se lee: cada 10 segundos son 0,3 hojas. En VIRGO la cima del eco llega 72 segundos después que en GOLF, porque pesan más los tonos graves. Eso solo
explica las 2,2 hojas de diferencia, siendo el mismo Sol.

**Qué queda en pie.** La demostración de Yui sobre la brújula, que es álgebra y no depende del Sol. Lo que se retira es cualquier parecido
entre las dos cosas. También queda sin valor el acierto 3 de [SOL.md](SOL.md) como señal de una brújula en el Sol: sólo dice que los ecos son regulares.

## Los ecos impares: confirmado en otro instrumento

| Eco | Minutos | GOLF | VIRGO |
|---:|---:|---:|---:|
| 1 | 123 | 1,0 % | 2,1 % |
| 2 | 246 | 68,3 % | 34,9 % |
| 3 | 369 | 2,8 % | 2,2 % |
| 4 | 492 | 48,8 % | 25,5 % |
| 5 | 614 | 10,1 % | 5,5 % |
| 6 | 737 | 34,5 % | 18,8 % |
| 7 | 860 | 19,6 % | 11,2 % |
| 8 | 983 | 24,4 % | 14,2 % |
| 9 | 1.106 | **26,3 %** | **15,5 %** |

El pronóstico se cumplió: en los dos, los impares crecen y el noveno supera al octavo. Un aparato mide velocidad y el otro, luz.

**Antecedente, encontrado por Yui.** [Vasilyev y Gizon (2023)](https://arxiv.org/abs/2312.01528) midieron con VIRGO los tiempos de esos mismos ecos, hasta el
número 40, y su cambio con el ciclo solar. La señal es más fuerte en los impares del 17 al 31. El adelanto del eco con las manchas ya estaba publicado.

**Reproducir.** `python siete_sol.py toys`, `python siete_sol.py <golf.bin> golf` y `python siete_sol.py <virgo.bin> virgo`. VIRGO es el canal verde de
los [archivos de misión completa de SOHO](https://www.cosmos.esa.int/web/soho/mission-long-files) (229 MB).
