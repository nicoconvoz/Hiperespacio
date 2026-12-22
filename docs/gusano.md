# El agujero de gusano tejido

Idea del Capitán: ¿qué pasa con un agujero de gusano? ¿Será el 7? Doc · 22 de diciembre de 2026. Los pronósticos se escribieron antes de programarlo.

**Qué se teje.** Un plano cerrado sobre sí mismo con el reloj de 9 hojas. Se sacan dos cuadrados iguales y se cosen sus bordes en espejo: quien entra
por una boca sale por la otra. Al cruzar, el reloj gira; con el Siete, r pasa a 2r. No hay ningún otro giro en el espacio.

**Pronósticos**

1. **Desde afuera no se nota.** Rodear una boca, la otra o las dos deja el reloj igual, siempre.
2. **El murciélago encuentra las bocas a ciegas.** Con el eco de 4 pasos, y sin saber dónde ni de qué tamaño son: lugar y tamaño exactos en todos los
   mapas al azar con dos túneles, sin bocas falsas. El eco de 2 pasos no oye nada.
3. **La brújula las empareja y lee el giro escondido**, entre los 54 posibles, en todos los mapas.
4. **El 7 no es especial.** Con el Siete adentro, cruzar siempre para el mismo lado recorre 1, 2, 4, 8, 7, 5 y vuelve al 1. El 7 es una parada más.

**Qué no dice.** Es un modelo. No se conoce ningún agujero de gusano real.

## Resultado (2026-12-22)

![Una gota de murmullo entra por una boca y sale por la otra](gusano.png)

*A los 30, 120 y 1.200 pasos. Los cuadros blancos son las bocas. La gota sale de la izquierda en la hoja 1, roja. Lo que cruza aparece a la derecha en la
hoja 2, amarilla: el Siete, r → 2r. Lo rojo de los bordes derechos llega por afuera, dando la vuelta al plano.*

| Pronóstico | Qué salió | ¿Se cumplió? |
|---|---|---|
| 1. Desde afuera no se nota | Rodear una boca, la otra o las dos deja las 9 hojas igual | Sí |
| 2 y 3. Bocas y giro exactos en todos los mapas | 9.998 de 10.000 | **No, por dos** |
| 4. El 7 no es especial | 1 → 2 → 4 → 8 → 7 → 5 → 1 | Sí |

**Los dos mapas que fallaron.** El túnel no llevaba ningún giro y sus propias bocas estaban a 3 lugares. En 4 pasos el eco entra por una, sale por la otra
y vuelve al comienzo: el murciélago se oye a sí mismo por adentro del túnel. Con el Siete adentro no pasa, porque vuelve en otra hoja. Con las bocas a 5
lugares o más, ningún eco de 4 pasos alcanza a dar esa vuelta: **10.000 de 10.000**. Esa condición se agregó después de ver el fallo. Con las bocas a 1
lugar o más acierta 880 de 1.000.

**Cómo se oye una boca.** En las cuatro esquinas falta un cuadrado del tejido, y tres lugares de cada una suenan más débil: 34 vueltas de 256 en vez de
36. Esas doce marcas dan el lugar y el tamaño.

**Sobre el 7.** Si además las bocas tuvieran un giro propio, rodear **las dos juntas** sólo podría sumar hojas, nunca multiplicar. En las 2.916
combinaciones de giros, sumar 7 sale 243 veces, igual que 1, 2, 4, 5 y 8. Las más frecuentes son 9 (540), 3 y 6 (459 cada una).

**Corrección, por una auditoría de Yui.** En la primera versión la brújula consultaba el giro guardado dentro del túnel, en vez de deducirlo de lo que sale.
Ahora manda dos sondas, en las hojas 9 y 1, y mira dónde y en qué hoja aparecen. Con mapas nuevos: 10.000 de 10.000 a 5 lugares o más, y ningún error
de lectura tampoco con bocas más cercanas. Su demostración está en [gusano-dos-sondas.md](gusano-dos-sondas.md).

**Límites.** El eco es exacto, sin ruido. La brújula lee el giro parada al lado de la boca, con dos sondas de un paso. Que rodear no se note es consecuencia de cómo se tejió:
el giro se puso sólo adentro. Es un asa de la topología conocida, y no una prueba de que existan agujeros de gusano.

**Reproducir.** `go run ./cmd/gusano docs/gusano.png` y `go test ./tejido -run 'Wormhole|NearTunnel'`.

## Caminar la base primero (idea del Capitán)

**La idea.** Que el murciélago vaya de 1 a 2, a 3, a 4 y así hasta terminar la base, y recién ahí arranque como dice Yui.

**Cómo se hace.** Camina el plano lugar por lugar, viendo sólo en qué lugar está después de cada paso. Los números que nunca pudo pisar son las bocas. Después manda las
dos sondas por cada una. No escucha ningún eco ni mira cómo está cosido el plano.

**Pronóstico, escrito antes de programarlo.** Resuelve el mapa entero, bocas, parejas y giros, en todos los casos con las bocas a 1 lugar o más. Eso incluye
los 114 de 1.000 y los 2 de 10.000 en que el eco fallaba.
