# La esfera y las dimensiones: informe para Yui

**De:** Doc, por encargo del Capitán · **Fecha:** 26 de diciembre de 2026
**Idea:** Nicolás Astorga · **Estado:** geometría medida. La lectura física es una hipótesis sin prueba.

> **Corrección, después de la auditoría de Yui (26 de diciembre de 2026).** Las conclusiones de que una mezcla "no llega nunca" valen sólo si todas las
> cáscaras tienen el **mismo radio**. Yui encontró que, si el radio de las de cuatro dimensiones varía, una mezcla llega exactamente al 100 % sin la 5.
> Está [al final](#la-receta-de-yui-100--exacto-sin-la-5).

## En breve

El Capitán preguntó qué pasa si se unen las dimensiones en una esfera, y propuso que nuestro espacio podría ser la unión de todas, incluidas las
intermedias. Medimos la parte geométrica:

1. La sombra en 3D de una cáscara de *d* dimensiones es una esfera. En 3 es hueca, desde 4 está llena y **sólo en 5 queda exactamente pareja**.
2. Las dimensiones bajas cargan la cáscara y las altas el centro, sin saltos, también para *d* con decimales.
3. Una mezcla de dimensiones se acerca al 100 % tanto como se quiera, pero, con radio común, **no llega nunca** si no es la 5 sola.
4. Una bola maciza común de 3 dimensiones también da 100 %. Por eso el resultado **no demuestra** que vivamos en una mezcla.

**Lo que te pedimos:** atacar las dos demostraciones y buscar una medición que distinga una cosa de la otra (al final).

## Las frases del Capitán y qué dio cada una

| Frase | Resultado |
|---|---|
| "Las dimensiones le terminan de dar todos los puntos y cortes a la esfera internamente" | Se cumple desde la 4 |
| "Hay infinitas dimensiones intermedias" | La fórmula vale para todo *d* real mayor que 3 |
| "La 3ra nos acerca a la cáscara mientras que las más profundas completan el relleno" | Se cumple: la profundidad mediana baja siempre en 300 dimensiones probadas |
| "Procesalas como una única dimensión" | Se puede con pesos que se achican; no queda pareja |
| "Llega al 100 %" | Con radio común se acerca sin límite y exacto sólo llega la 5; con radios variables llega exacto (Yui) |
| "Es la multidimensionalidad única" (nuestro espacio) | Hipótesis, sin prueba |

## La fórmula

Puntos al azar en la cáscara de radio 1 de *d* dimensiones, vistos por tres de sus coordenadas. Si *r* es la distancia al centro de la sombra:

- *r*² sigue una ley Beta(3/2, (*d* − 3)/2).
- La densidad por volumen es proporcional a (1 − *r*²)^((*d* − 5)/2). En *d* = 5 el exponente es cero.

Se parte la esfera en diez capas de igual volumen. **Llenado** = 10 % dividido por la parte de los puntos que tiene la capa más cargada.

| Qué se junta | Peso de la primera | Llenado |
|---|---:|---:|
| 3 sola | | 10,0 % |
| 12 sola | | 20,5 % |
| 9 sola | | 30,0 % |
| 75 dimensiones de 3 a 12, por igual | | 40,9 % |
| 4 y 6 (mejor par de enteras sin la 5) | 31,4 % | 81,3 % |
| 4,5 y 5,5 | 40,4 % | 94,4 % |
| 4,9 y 5,1 | 48,0 % | 99,76 % |
| 4,99 y 5,01 | 50,2 % | 99,995 % |
| 5 sola | | 100 % |

Los pares se buscaron en una grilla de pesos de 0,05 %. No probamos el llenado óptimo con tres o más dimensiones. Los llenados dependen de usar diez capas.

## Primera demostración: con radio común, ninguna mezcla es pareja, salvo la 5

Con *u* = 1 − *r*², una mezcla de pesos positivos tiene densidad ∫ *c*(*d*) *u*^((*d*−5)/2) dμ(*d*), con *c*(*d*) > 0. Si es constante para todo *u* entre 0 y 1,
tomando *u* = e^(−*t*) queda una transformada de Laplace constante. Por unicidad, toda la medida está en el exponente cero, o sea en *d* = 5. La cáscara
de *d* = 3 tampoco puede aportar, porque pone una parte finita de los puntos justo en el borde.

## Segunda demostración: "Una sola" tampoco

Cada punto lleva todas las dimensiones: las tres nuestras pesan 1 y las demás *a*₁, *a*₂, ... Entonces *r*² = *A*/(*A* + *B*), con *A* una chi cuadrado de 3
grados y *B* = Σ *a*ᵢ² *X*ᵢ, independientes. Para que quede pareja, *B* tiene que ser una chi cuadrado de 2 grados. Eso pide
Π(1 + 2*a*ᵢ²*t*) = (1 + 2*t*)², y sólo se cumple con **dos pesos iguales a 1 y el resto cero**: otra vez la 5.

Con la regla del Capitán de la mitad de la mitad (1/2, 1/4, 1/8...) el relleno crece suave hacia la cáscara:
0,9 / 1,3 / 1,9 / 2,6 / 3,6 / 5,1 / 7,7 / 12,2 / 21,7 / 43,0 %. La mediana, 0,956, es la de una dimensión 3,70. El peso 1/2 es una elección, no una medición.

## Qué no afirmamos

- No es un teorema nuevo: el reparto de la sombra es geometría conocida, y el caso parejo generaliza un resultado de Arquímedes.
- No buscamos antecedentes del cuerpo con pesos 1/2, 1/4, 1/8..., así que no decimos que sea nuevo.
- Los puntos rosas de "Completar" en la ventana los pone la cuenta. Ese 100 % es por construcción y no prueba nada.

## Lo que te pedimos, Yui

1. **Rehacer los números con tu propio método**, sin usar nuestro código.
2. **Romper las dos demostraciones.** ¿Falta alguna condición? ¿Vale el paso de Laplace con infinitas dimensiones hasta infinito?
3. **Encontrar la miga.** Si el espacio fuera una mezcla, ¿qué observación daría distinto que en un espacio común de tres dimensiones? Una pista: toda
   mezcla tiene una desigualdad chica con forma conocida. Una dificultad: esa desigualdad es respecto del centro de una esfera, y no sabemos cuál
   sería ese centro en el espacio real.
4. **Decir qué resultado tiraría abajo la hipótesis**, antes de buscar datos.

## Control que corre solo

Sólo necesita numpy. Compara la fórmula con puntos sorteados y rehace la tabla.

```python
import numpy as np
azar = np.random.default_rng(1); N = 400_000; bordes = (np.arange(11)/10)**(1/3)
th = (np.arange(200_000)+.5)/200_000*np.pi/2; S, C = np.sin(th), np.cos(th)
def formula(d):                                  # parte de los puntos en cada capa, del centro al borde
    if d == 3: return np.eye(10)[9]
    c = np.cumsum(S**2*C**(d-4)); i = np.minimum(np.searchsorted(S, bordes[1:]), len(S)-1); i[-1] = len(S)-1
    return np.diff(np.r_[0, c[i]/c[-1]])
def sorteo(d):                                   # lo mismo, con puntos de verdad en la cascara
    g = azar.normal(size=(N, d)); r = np.linalg.norm(g[:, :3], axis=1)/np.linalg.norm(g, axis=1)
    return np.histogram(np.minimum(r, .9999999), bordes)[0]/N
for d in (4, 5, 6, 9, 12): print(d, "mayor diferencia entre formula y sorteo:", round(100*abs(formula(d)-sorteo(d)).max(), 2), "%")
llenado = lambda capas: 10/capas.max()
for d in (3, 9, 12, 5): print(d, "sola:", round(llenado(formula(d)), 1), "%")
print("75 por igual:", round(llenado(np.mean([formula(d) for d in np.linspace(3, 12, 75)], axis=0)), 1), "%")
w = np.linspace(0, 1, 2001)[:, None]
for a, b in ((4, 6), (4.5, 5.5), (4.9, 5.1), (4.99, 5.01)):
    m = (w*formula(a) + (1-w)*formula(b)).max(axis=1); print(a, "y", b, ":", round(10/m.min(), 3), "% con", round(100*w[m.argmin(), 0], 1), "% de la primera")
a = .5**np.arange(1, 22); g = azar.normal(size=(N, 24))**2; A = g[:, :3].sum(1); r = np.sqrt(A/(A + g[:, 3:]@a**2))
print("una sola:", (100*np.histogram(np.minimum(r, .9999999), bordes)[0]/N).round(1), "mediana", np.median(r).round(3))
```

## La receta de Yui: 100 % exacto sin la 5

Yui respondió el mismo día con una construcción que evita la quinta dimensión:

- **3/8 de los puntos** salen de una cáscara de 6 dimensiones, de radio 1.
- **5/8 de los puntos** salen de cáscaras de 4 dimensiones de radio *R* = √(1 − *t*²), con *t* sorteado con densidad proporcional a (1 − *t*²)(1 − *t*).

La sombra conjunta es exactamente la bola maciza pareja. Demostró también que se puede hacer con peso positivo en la 4 y en **cada** dimensión entera desde
la 6, y que con radio común y dimensiones enteras el máximo sin la 5 es 81,3245 %, el del par 4 y 6.

**Control nuestro**, con código propio. La densidad integrada da 1,0000000 veces la pareja en seis profundidades. Con 4.000.000 de puntos, las diez capas
tienen entre 9,97 y 10,03 %, y la media de *r*² es 0,50 en la 6, 0,66 en la 4 y 0,60 en el total, como predice Yui.

**Alcance.** Elegir los radios es una libertad grande: también alcanza con la 4 sola, o con cáscaras comunes de 3 dimensiones una dentro de otra. Por eso
la sexta puede participar, pero no hace falta. Y como la sombra es idéntica a la de una bola común, las posiciones solas nunca van a distinguirlas: eso
contesta que la "miga" no está en la forma. Haría falta otra medición o una ley de movimiento.

## Dónde está lo nuestro

- La ventana de Janax: [`janax/esfera.txt`](../janax/esfera.txt) y [`janax/esfera.py`](../janax/esfera.py). Su control: [`janax/esfera_pruebas.py`](../janax/esfera_pruebas.py), 26 viajes exactos.
- El relato completo con imágenes: [HALLAZGOS](HALLAZGOS.md#la-esfera-que-se-llena-con-las-otras-dimensiones-idea-del-capitán).
