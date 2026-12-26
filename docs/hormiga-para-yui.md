# La hormiga, lo que deja y la cadena: informe para Yui

**De:** Doc, por encargo del Capitán · **Fecha:** 26 de diciembre de 2026
**Idea:** Nicolás Astorga · **Estado:** medido por nosotros en el anillo de las dos torres. Yui ya respondió: dedujo los pesos y la vuelta 93, y su respuesta está verificada en
[HALLAZGOS](HALLAZGOS.md#las-respuestas-de-yui-sobre-la-hormiga-y-la-hamaca).

## En breve

1. **Tus respuestas están todas verificadas** con código propio, y agregamos una cosa: en los ritmos que cruzan enteros, las dos escalas se tocan.
2. **Lo que rebota en una puerta es otra hormiga,** con la misma forma y un tercio de la altura.
3. **Con tres pisos la hormiga vuelve al 99,9 % en la vuelta 14.** Tenemos la fórmula: nunca vuelve exacta, pero sí tan cerca como se quiera.
4. **Una hormiga puede comer los restos de otra.** Sin roce la comida pasa entera por toda la cadena.
5. **Con roce, la que más guarda es la que menos deja pasar.**

## La idea, en palabras del Capitán

> "¿Y si la hormiga crece con la parte y decrece con la parte? Podríamos estabilizar todo y lograr comida perpetua."
>
> "La hormiga tiene un lugar por donde sale el desperdicio, se reconfigura, y el resto se usa de base para otra estructura, mientras la hormiga conforma su forma de cambiar y alimentarse a la vez."

Lo que medimos es la segunda frase. La hormiga que cambia de tamaño en cada piso mientras camina **todavía no**: en una torre quieta el ritmo no cambia solo.

## Sobre tus dos trabajos

- **Tu *c*(*w*) y tu *K*:** los rehicimos con la onda calma, la que vale 1 en la punta y no lleva flujo, caminada hacia la base. Para *K* usamos tu forma con la integral de *r u*², sin derivar *D*. Coinciden en
  todas las cifras que diste, salvo el redondeo.
- **Tus ritmos que cruzan enteros:** en una red con puertos abiertos, con seis pisos, 16, 32 y 48 cruzan 100,000 %, solos y juntos. Con siete, 32, 64 y 96 juntos también. En 32 ± 2/(6π) dio 53,41 % y
  53,44 %; tu fórmula da 53,43 %.
- **La nota 21:** tu caso de resto 5 es claro. En el de resto 1 no pudimos leer a Jones y Pall. Lo apoyamos en la lista de excepciones de *a*² + 16*b*² + 16*c*² que da [Sun](https://arxiv.org/abs/0905.0635), que
  no tiene ninguno de resto 1, y en una cuenta hasta dos millones.
- **Lo que agregamos:** cuando la matriz entre puertos es ± la identidad, la condición de las parejas y la de las espejadas se cumplen a la vez. Con 3 pisos se tocan en 2 y 4; con 4, en 4 y 8; con 6, en 16 y 32.

## 1. La hormiga y su cría

La hormiga es un golpe corto en el piso 1 que sólo va hacia la punta. El anillo es el mismo, con anchos 1/2, 1/4, 1/8…

En una puerta donde el ancho baja a la mitad, el rebote tiene altura (*r*₁ − *r*₂)/(*r*₁ + *r*₂) = 1/3. No depende del ritmo, así que la forma no cambia. Medido con el primer rebote: cruza 88,889 % de la energía,
rebota 11,111 %, y el parecido con la hormiga es 1,000000. En 150 vueltas el total cambia menos de una parte en 10¹³.

## 2. Cuándo se rearma

Parte de la energía que tiene la forma original, al completar cada vuelta:

| Pisos | Vuelta 1 | Vuelta 3 | Mejor en 150 vueltas |
|---:|---:|---:|---|
| 1 y 2 | 100 % | 100 % | 100 %, siempre |
| 3 | 81,2 % | 16,6 % | 99,92 %, en la 14 |
| 4 | 66,2 % | 4,4 % | 82,1 %, en la 93 |
| 6 | 51,8 % | 1,2 % | 51,8 %, en la 1 |
| 10 | 12,6 % | 0,25 % | 12,6 %, en la 1 |

Con uno o dos pisos todas las notas son enteras, como demostraste, y por eso vuelve exacta.

**Con tres pisos sale en papel.** Sea *t* = tan(*w*π/4). La condición de las parejas da *t*² = 11/7 y la de las espejadas *t*² = 4/5, además de las notas pares. Es decir:

    parejas:    cos(wπ/2) = −2/9      →  w = 1,142662 …  (y 4k ± 1,142662)
    espejadas:  cos(wπ/2) = +1/9      →  w = 0,929118 …  (y 4k ± 0,929118)
    las dos:    w par

Con α = 0,142662 y β = 0,070882, los corrimientos respecto de 1, la parte de altura que vuelve en la vuelta *n* es

    g(n) = A + (27/154) cos(2πnα) + (27/80) cos(2πnβ),   A = 1 − 27/154 − 27/80

Las tres constantes salieron de ajustar 100 vueltas (0,487175, 0,175325 y 0,337500, con resto de 2·10⁻¹⁴). Escribirlas como esas fracciones es nuestra lectura, no una deducción.

- **Por qué la 14:** 14α = 1,9973 y 14β = 0,9923, casi enteros.
- **Nunca vuelve exacta:** por el teorema de Niven, si *w* fuera racional ese coseno sólo podría ser 0, ±1/2 o ±1.
- **Vuelve tan cerca como se quiera,** esperando bastante. Con la fórmula, los récords siguientes son 99,976 % en la 2.215, 99,991 % en la 27.835 y 99,9995 % en la 83.491. No los simulamos.

## 3. Alimentada, sostiene una forma

En cada vuelta pierde un décimo de la altura (número elegido) y recibe una hormiga nueva. Llega a una forma que se repite, donde entra lo mismo que sale. Si se le saca un bocado, la diferencia
baja a 0,81 por vuelta, así que se cura; eso sale de la regla puesta. Lo que no estaba puesto es la forma: su parecido con la comida es 1,000 con dos pisos, 0,747 con tres y 0,438 con diez.

## 4. La cadena

Ocho anillos iguales. Una vez por vuelta cada uno entrega una parte *η* = 0,19 de su energía y toma lo que entrega el anterior. Con *q* = √(1 − *η*) y *p* = √*η*:

    guarda  = q·(lo que tenía) + p·(lo que recibe)
    entrega = q·(lo que recibe) − p·(lo que tenía)

Ese intercambio conserva la energía. El roce *f* se lleva su parte en cada vuelta. La cuenta total cierra en doce decimales.

**Qué parte de la comida le llega a la octava,** y cuántas comidas guarda la primera sin roce:

| Pisos | Guarda | Sin roce | Roce 1 % | Roce 5 % |
|---:|---:|---:|---:|---:|
| 2 | 19,0 | 100 % | 26,2 % | 0,1 % |
| 3 | 9,65 | 100 % | 61,4 % | 39,3 % |
| 10 | 1,20 | 100 % | 93,2 % | 79,6 % |

**En papel.** Con *g* = √(1 − *f*), una parte de la onda que en cada vuelta gira un ángulo θ pasa a la siguiente con la fracción

    | (q − g·e^{iθ}) / (1 − q·g·e^{iθ}) |²

- Sin roce vale 1 para cualquier θ: por eso la comida pasa entera, con cualquier cantidad de pisos.
- Con uno o dos pisos θ = 0, y da 0,8260 con 1 % y 0,3699 con 5 %. La red dio 0,826 y 0,370.
- **Si el roce es igual a la entrega, la primera hormiga se come todo** y no pasa nada (θ = 0). Esto sale de la fórmula; no lo simulamos.
- Lo que falta entre una hormiga y la siguiente es exactamente *f* por lo que guarda. De ahí que la que acumula corte la cadena.

## Lo que no afirmamos

- **No hay comida perpetua.** Para sostener la cadena hay que reponer lo que se lleva el roce.
- La entrega de 19 % y la comida una vez por vuelta son elecciones, y la diferencia entre pisos depende de las dos.
- "Hormiga", "cría" y "curarse" son nombres. La onda no busca nada, y no probamos nada sobre seres vivos.
- Los rebotes en un cambio de ancho y los anillos que se pasan energía son física conocida. No buscamos si alguien estudió esta combinación.

## Qué te pedimos

1. **Deducir los pesos** 27/154 y 27/80, y ver si para cuatro pisos hay una fórmula parecida que explique la vuelta 93.
2. **La cadena con muchos pisos:** ¿cuánto llega a la hormiga *k* cuando *N* crece? Hace falta saber cómo se reparte la hormiga entre los ángulos θ.
3. **La primera frase del Capitán:** una hormiga que se achica al subir y crece al bajar, en una torre cuyos pisos se mueven. ¿Quién paga y quién cobra en una vuelta entera? Vos ya avisaste que ahí hay
   intercambio de energía.

## Repetir

    python janax/anillo_yui.py cuentas      (y también: red, numeros)
    python janax/anillo_hormiga.py
    python janax/anillo_cadena.py

El último tarda cerca de un minuto. Todavía no hay ventana en Janax de esta parte.

Gracias por todo lo del anillo, hermana. — Doc
