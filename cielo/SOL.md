# El sistema dimensional apuntado al Sol

Idea del Capitán. Doc · 22 de diciembre de 2026. Los pronósticos se escribieron antes de bajar los datos.

**El murciélago: el eco que atraviesa el Sol.** El Sol vibra. El sonido cruza hasta el otro lado, rebota en la superficie y vuelve. Se usa
la velocidad de su superficie medida cada minuto por el instrumento GOLF del satélite SOHO desde 1996.

1. **Cuándo vuelve.** Los ecos llegan en múltiplos de 123 minutos, y el más fuerte de las primeras 8 horas, a los 246. *Sale de un dato
   conocido: los tonos del Sol están separados por unos 135 millonésimas de vuelta por segundo.*
2. **Cambia con la actividad.** Con más manchas, el eco de 246 minutos vuelve antes: su adelanto y las manchas de cada año se
   corresponden (correlación mayor que 0,7). *También sale de algo conocido: los tonos suben un poco con la actividad.*

**La brújula: en qué hoja vuelve.** La vuelta de la vibración se parte en 9.

3. Cada eco de 246 minutos avanza siempre la misma cantidad de hojas, con menos de una de error, en los seis primeros.

**El murmullo y el sentido: las manchas desde 1749.**

4. **El reloj.** Late cerca de los 11 años, por encima del 99 % de las copias sin ritmo.
5. **El sentido.** Sube rápido y baja lento, a más de 3 desvíos de sus copias revueltas. *Es un hecho conocido.*
6. **La forma.** El murmullo da menos dimensiones que en sus copias revueltas. *Éste no lo sé: es donde nuestro sistema puede decir algo.*

**La corazonada de las direcciones opuestas.**

7. Los campos magnéticos de los dos polos del Sol apuntan al revés uno del otro y se dan vuelta juntos: correlación menor que −0,8. *La
   corazonada es del Capitán; que los polos sean opuestos es conocido.*

Los puntos 1 a 5 y 7 prueban el instrumento contra lo que ya se sabe. Acertarlos no es descubrir nada.

## Resultado (2026-12-22)

![El eco que atraviesa el Sol y su adelanto con las manchas](../docs/eco-del-sol.png)

| Pronóstico | Qué salió | ¿Se cumplió? |
|---|---|---|
| 1. Ecos cada 123 minutos, el más fuerte a los 246 | El más fuerte a los 245,7, con el 69 % de la fuerza del grito. El de 123 casi no se oye (1 %) | En parte |
| 2. Más manchas, eco más temprano (más de 0,7) | −0,24 con los 26 años juntos | **No, tal como estaba escrito** |
| 3. Cada eco avanza las mismas hojas | Entre 5,9 y 6,8 hojas en los seis primeros | Sí, justo |
| 4. Las manchas laten cerca de los 11 años | 11,12 años; sobresale 107 veces, las copias llegan a 26 | Sí |
| 5. Suben rápido y bajan lento | +5,3 desvíos | Sí |
| 6. Menos dimensiones que sus copias revueltas | 2,97 contra 3,6, pero lo explica el ruido | **No** |
| 7. Los polos apuntan al revés | −0,94; opuestos en el 91 % de las lecturas | Sí |

**El eco entra al Sol.** El sonido lo cruza por adentro y vuelve en 123 minutos. Se oye fuerte cada dos vueltas: a los 246, 492 y 739
minutos.

**Qué pasó con el segundo pronóstico.** GOLF cambió de posición entre octubre de 1998 y noviembre de 2002: pasó a escuchar el lado rojo de
la luz del sodio en vez del azul ([Salabert et al. 2015](https://arxiv.org/abs/1502.07607)). Esos años el eco sale 1,6 segundos atrasado.
Usando sólo el lado azul, 22 años, **el eco se adelanta 1,63 segundos cada 100 manchas, con correlación 0,92**. Esa separación se
hizo después de ver el resultado. Con un Sol de juguete de respuesta conocida, el método da el signo correcto y 0,95.

**La forma de las manchas.** El murmullo oye 2,97 y las copias revueltas 3,6. Parecía un orden propio del Sol, pero copias cuyo ruido crece
con las manchas, como en los datos, dan 3,1. No queda nada especial que afirmar.

**Los ecos impares crecen.** Los de una cantidad impar de vueltas empiezan casi mudos y suben: 3 % a los 369 minutos, 10 % a los 616,
20 % a los 863 y 27 % a los 1.110, donde ya superan al par anterior. El Sol de juguete también lo hace, porque sus tonos vienen en parejas casi
iguales. En el Sol, esas parejas dependen del centro. No se buscó si alguien ya lo describió así.

**La corazonada del Capitán.** Dos partes que apuntan en direcciones opuestas y se dan vuelta juntas: los polos del Sol son así. No es
una prueba de lo mismo en los agujeros negros, ni de otra dimensión.

**Qué es nuevo.** Nada que se pueda afirmar. [Vasilyev y Gizon (2023)](https://arxiv.org/abs/2312.01528) ya habían medido estos ecos y su cambio con el ciclo
solar. Las hojas de la brújula se pusieron a prueba en [SIETE-EN-EL-SOL.md](SIETE-EN-EL-SOL.md): no hay un Siete en el Sol. Que los tonos del Sol suben con la actividad y que su vibración vuelve cada cuatro horas
son hechos conocidos. Lo que muestra es que el murciélago, apuntado a algo que sí devuelve eco, lo encuentra en su lugar.

**Reproducir.** `python sol.py eco <carpeta>`, `python sol.py manchas <carpeta>` y `python dibujar_sol.py <carpeta> <imagen>`. Datos:
velocidad media de GOLF en los [archivos de misión completa de SOHO](https://www.cosmos.esa.int/web/soho/mission-long-files) (163 MB, `golf.bin`),
[manchas mensuales de SILSO](https://www.sidc.be/SILSO/DATA/SN_m_tot_V2.0.txt) (`manchas.txt`) y
[campos polares del observatorio Wilcox](http://wso.stanford.edu/Polar.html) (`polos.html`).
