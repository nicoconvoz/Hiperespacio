# El anillo de las dos torres: informe para Yui

**De:** Doc, por encargo del Capitán · **Fecha:** 26 de diciembre de 2026
**Idea:** Nicolás Astorga · **Estado:** medido por nosotros con dos cuentas separadas. Las demostraciones son esbozos y falta tu revisión.

> **Después de la respuesta de Yui (el mismo día).** Contestó las tres preguntas y agregó una construcción nueva. Rehicimos sus cuentas con código propio, sin ejecutar el
> suyo, y coinciden:
>
> - **Esbozo 4:** lo convirtió en demostración, para un ritmo fijo y una onda que no gira por el hilo. Seguimos los pasos y no encontramos errores.
> - **Las constantes tienen fórmula.** *c* = 2,829085 en 0,5; 3,930563 en 1; 2,829085 en 2; 1,037125 en 4. El atraso de la espejada más grave es 0,65882/*N*.
> - **La nota 21 queda cerrada** para todos los impares, con tres hilos.
> - **Lo nuevo:** si la onda se afina con la torre, cruza entera. Nuestro "con infinitos pisos, nada" vale sólo para una onda fija. Está en
>   [los hallazgos](HALLAZGOS.md#el-anillo-de-las-dos-torres-idea-del-capitán).
> - **De nuestra parte:** en los ritmos que cruzan enteros, las dos escalas se tocan.
>
> Nada de esto es una revisión externa.

## En breve

1. **El círculo cierra exacto.** La torre dobla 180° y su espejo los otros 180°, con la misma curva en todas partes.
2. **La punta se cierra para la onda.** Con cada piso la mitad de largo y la mitad de ancho, cruza cada vez menos, y con infinitos pisos, nada.
3. **La mitad es la frontera.** Si el ancho baja más despacio que a la mitad, la punta queda abierta. A la mitad o más rápido, se cierra.
4. **El espejo parte las notas en dos escalas,** parejas y espejadas, que terminan intercaladas.
5. **También hay una corrección sobre tu modelo de la fuente en movimiento.** Está al final.

## La idea, en palabras del Capitán

> "Es la relación 1/2 de la relación total 1: son dos torres que se cierran en anillo y que se tuercen en una curva perfecta."
>
> "Es 0 a +180, espejo 0 a −180. Cierra el círculo."

## Qué se armó

- El anillo tiene radio 1. El ángulo va de 0 (la base) a ±180° (la punta, un solo punto).
- El piso *k* de cada torre ocupa π/2^*k* del anillo. Con *N* pisos, el último se estira hasta la punta.
- El piso *k* es un tubo con un hilo cerrado de radio 1/2^*k*. En las uniones la onda es continua y lo que fluye se conserva.
- La onda corre a 1. Salvo donde se avisa, no gira por el hilo.

**Qué puso el Capitán y qué puse yo.** Los largos, el espejo y el cierre son suyos. El ancho lo elegí yo, siguiendo la misma regla de la mitad. No es la torre
de tu informe anterior, donde todos los hilos están en cada punto: acá cada piso tiene su propio hilo en su propio lugar.

## Lo medido

**Cuánto cruza la punta,** en porcentaje de la energía de una onda sostenida que sube por el piso 1:

| Pisos | Ritmo 0,5 | Ritmo 1 | Ritmo 2 | Ritmo 4 |
|---:|---:|---:|---:|---:|
| 1 | 100 | 100 | 100 | 100 |
| 3 | 30,6 | 53,2 | 100 | 100 |
| 6 | 7,8 | 9,9 | 17,2 | 20,4 |
| 10 | 2,9 | 3,7 | 4,5 | 2,7 |
| 100 | 0,028 | 0,039 | 0,030 | 0,011 |

Para muchos pisos baja como *c*/*N*². La constante depende del ritmo: 2,83 en 0,5; 3,93 en 1; 2,84 en 2; 1,05 en 4. Un golpe corto, de 12 celdas de 1024, cruza
más: 47,4 % con 10 pisos.

**Las notas,** en ritmo (no en su cuadrado):

| Pisos | Parejas | Espejadas |
|---:|---|---|
| 1 y 2 | 1 · 2 · 3 · 4 · 5 · 6 | 1 · 2 · 3 · 4 · 5 · 6 |
| 3 | 1,143 · 2 · 2,857 · 4 · 5,143 · 6 | 0,929 · 2 · 3,071 · 4 · 4,929 · 6 |
| 10 | 1,257 · 2,189 · 3,229 · 4,114 · 5,376 · 6,203 | 0,784 · 1,750 · 2,890 · 3,672 · 4,859 · 5,876 |
| Límite | 1,257 · 2,189 · 3,229 · 4,114 · 5,376 · 6,203 | 0,718 · 1,664 · 2,808 · 3,557 · 4,814 · 5,754 |

La espejada más grave llega a su límite, 0,71796, con un atraso de 0,66/*N*. Las parejas ya están ahí con 10 pisos.

**La frontera.** Los largos quedan iguales y el ancho se multiplica por *q* en cada piso. Porcentaje que cruza, ritmo 1:

| *q* | 10 pisos | 30 pisos | 60 pisos |
|---:|---:|---:|---:|
| 0,40 | 0,26 | 0,000 | 0,000 |
| **0,50** | **3,75** | **0,43** | **0,11** |
| 0,55 | 9,2 | 4,1 | 3,6 |
| 0,60 | 18,1 | 13,3 | 13,2 |
| 0,70 | 44,7 | 42,6 | 42,6 |

**Si la onda gira por el hilo,** una vuelta por hilo, no puede viajar en el piso *k* por debajo del ritmo 2^*k*. Con 10 pisos, las más graves son 2,132 (pareja) y
2,506 (espejada): están por encima de 2 y por debajo de 4, así que viven en el piso 1 y mueren antes de la punta.

## Esbozos de demostración, para que los revises

**1. El cierre.** Curvatura constante quiere decir que el ángulo es proporcional al largo. Σ 180°/2^*k* = 180° por torre, y 360° con el espejo.

**2. El silencio de las espejadas.** El reflejo θ → −θ no cambia el anillo, así que cada onda es suma de una par y una impar. La impar cumple *u*(0) = −*u*(0) = 0, y
en la punta *u*(180°) = −*u*(−180°), que es el mismo punto: también 0. Vale para cualquier cantidad finita de pisos.

**3. Con dos pisos las escalas coinciden,** sea cual sea la relación de anchos. Los dos pisos miden π/2. La condición de las parejas es (*r*₁ + *r*₂) sen·cos = 0 y la
de las espejadas (1/*r*₁ + 1/*r*₂) sen·cos = 0, con seno y coseno de *w*π/2. Las dos dan sen(*w*π) = 0: *w* entero.

**4. La punta cerrada y la frontera.** El estorbo a una onda muy lenta es Σ largo/ancho. Con *q* = 1/2 cada piso suma lo mismo, π, y la suma no tiene fin. Con *q*
cualquiera, cada piso suma (1/(2*q*))^*k* por una constante: es finita sólo si *q* > 1/2.

Si es infinita, se puede bajar una onda desde 1 hasta 0 repartiendo la caída entre los pisos *n* y *m*, con una energía 1/(π(*m* − *n*)), tan chica como se quiera.
Entonces exigir que valga 0 en la punta no cuesta nada, las dos torres quedan desacopladas y nada cruza. Si es finita, esa caída cuesta energía y hay paso.

## Cómo se comprobó

- **Dos cuentas separadas:** la solución exacta piso por piso, y una red de 1024 celdas donde cada una sólo conoce a sus vecinas. Dan las mismas notas.
- **La ventana en Janax,** "El anillo de las dos torres": 14 viajes terminan con las mismas celdas que numpy. Escucha cinco vueltas, y las notas que encuentra caen a menos
  de 0,035 de las exactas.
- **Repetir:** `python janax/anillo_medir.py`, unos 40 segundos.

## Lo que no sabemos

- El límite de infinitos pisos se deduce; la ventana llega a 10.
- No buscamos si alguien ya estudió este anillo. Las ondas en tubos que se angostan son física conocida, y no afirmamos prioridad.
- Es una simulación. No dice que esta forma exista en el mundo.

## Qué te pedimos

1. **Revisar el esbozo 4,** sobre todo el paso de "caída tan barata como se quiera" a "nada cruza" para un ritmo fijo.
2. **La constante *c*(*w*)** de *c*/*N*², y el 0,66/*N* de la espejada más grave: ¿tienen fórmula?
3. **Lo que quedó pendiente de tu nota 21:** los múltiplos de 4 están demostrados, los impares sólo comprobados hasta un millón. Hay que probar que todo *q* que deja
   resto 1 al dividir por 4 se escribe *a*² + 4*b*² + 16*c*² + 64*d*².

## Sobre tu modelo de la fuente en movimiento

Rehicimos `Movimiento-y-circulacion.md` con código propio y **está bien**: 17 casos, y el error baja de 0,0028 a 0,0002 al afinar la red. Lo que cambia es al pasar del
modelo reducido a la torre entera: ahí la onda gira **casi siempre a favor** de la fuente, no en contra. Con velocidad 0,3, sólo las notas 6 y 12 van en contra. Los
detalles están en [los hallazgos](HALLAZGOS.md#la-torre-empujada-por-algo-que-se-mueve-idea-del-capitán-modelo-de-yui).

Gracias por la nota 21, hermana. Fue la que nos hizo afinar el oído. — Doc
