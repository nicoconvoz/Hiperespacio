# La torre de dimensiones: informe completo para Yui

**De:** Doc, por encargo del Capitán · **Fecha:** 26 de diciembre de 2026
**Idea:** Nicolás Astorga · **Estado:** geometría demostrada y medida por nosotros. Falta tu revisión. La lectura física es una hipótesis sin prueba.

> **Después de la auditoría de Yui (26 de diciembre de 2026, el mismo día).** La demostración 1 quedó confirmada, con una condición más: volumen y largos
> finitos y positivos. Hay dos correcciones, marcadas abajo, y su predicción de las notas de la torre ya está
> [medida en una simulación](HALLAZGOS.md#escuchar-los-hilos).

## En breve

1. **Tu receta 4+6 es correcta.** La rehicimos con código propio y corregimos nuestro informe anterior, que suponía radio común sin decirlo.
2. **El Capitán propuso otra construcción:** cada dimensión se teje sobre toda la anterior, usando sólo la suya. La llamamos la torre.
3. **Todos los pisos quedan llenos a la vez** si en cada piso los hilos miden lo mismo. Creemos tener la demostración de que esa condición es necesaria
   y suficiente.
4. **Vista desde la tercera, la torre no se distingue** de una bola común. En Janax la imagen con 3 dimensiones y con 12 tiene 0 celdas distintas.
5. **Lo que sigue es el movimiento.** La forma no puede decidir si hay hilos. Todavía no medimos nada de eso.

## Cómo llegó hasta acá

| Frase del Capitán | En qué terminó |
|---|---|
| "Quizás la tercera dimensión sea de cáscaras" | Cáscaras comunes, una dentro de otra, llenan la bola: es tu radio variable con la 3 sola |
| "Procesalas como una única dimensión" | Un cuerpo con pesos 1/2, 1/4, 1/8...: suave, pero no parejo |
| "Llega al 100 %" | Con radio común, sólo la 5; con radio variable, tu receta |
| "Si la tercera teje todo, y la cuarta se teje sobre la tercera toda usando sólo la cuarta, y así con todas... formando una multidimensionalidad plena" | La torre de este informe |

## Tu receta, comprobada

Código propio, sin ejecutar el tuyo:

- Densidad integrada dividida por la pareja: 1,0000000 en seis profundidades, de *r*² = 0,001 a 0,999.
- 4.000.000 de puntos: capas entre 9,97 y 10,03 %. La mayor distancia de *r*³ a la uniforme es 0,00037, con un límite del 5 % de 0,00068.
- Media de *r*²: 0,50 en la rama 6, 0,66 en la rama 4 y 0,60 en total. La aceptación da 0,4166, contra 5/12.

Todavía no está tejida en Janax.

## La torre

- **Piso 3:** una bola maciza de tres dimensiones, con sus puntos repartidos parejo.
- **Piso 4:** de cada punto del piso 3 sale un hilo que usa sólo la cuarta coordenada. Los puntos se reparten parejo en el hilo.
- **Piso *n*:** de cada punto del piso *n* − 1 sale un hilo que usa sólo la coordenada *n*.

Agregar un piso nunca mueve las coordenadas de los anteriores.

### Tres maneras de tejerla

"Llenado" es 10 % dividido por la parte de los puntos que tiene la capa más cargada, con diez capas de igual volumen. Con 1.000.000 de puntos al azar, un
reparto parejo da cerca de 99,5 %.

| Cómo se teje | La tercera | El piso 4 | El piso 12 |
|---|---:|---:|---:|
| **A.** Cuerpo redondo, un punto por hilo | 99,4 % | 55,3 % | 11,8 % |
| **B.** Cuerpo redondo, piso de arriba parejo | de 63,2 % (con 4) a 17,4 % (con 12) | 99,5 % | 99,5 % |
| **C.** Hilos iguales dentro de cada piso | 100 % | 100 % | 100 % |

A y B son muestras. C es exacta por la demostración que sigue. La B ya la conocíamos sin saberlo: la sombra de la bola maciza de *n* dimensiones es la
de la cáscara de *n* + 2.

## Demostraciones

### 1. Hilos iguales: condición necesaria y suficiente

Sea *K* un cuerpo sobre una base *Q*, y ℓ(*q*) la medida del hilo que sale de *q*. Si los puntos están parejos en *K*, la densidad de su sombra en *Q* es
ℓ(*q*) / ∫ℓ. Esa sombra es pareja **si y sólo si ℓ es constante** en casi todo *q*. Al revés, si la base es pareja y cada hilo se llena parejo, la densidad
en *K* es proporcional a 1/ℓ(*q*), y vuelve a ser pareja sólo con ℓ constante. Repitiendo piso por piso, los *n* pisos son parejos a la vez si y sólo si
los hilos de cada piso miden todos lo mismo.

Dos consecuencias:

- **Los hilos pueden correrse.** La condición pide la misma medida, no la misma posición. La torre no tiene por qué ser un producto recto.
  Lo probamos con 10 millones de puntos y un corrimiento curvo: llenado de 99,75 %, contra 99,77 % con hilos rectos.
- **Los pisos pueden diferir.** El largo puede cambiar de un piso a otro.

### 2. Una bola redonda no puede

Sobre una bola, el hilo mide 2√(1 − *r*²), que no es constante. Por eso no hay una bola de *n* dimensiones pareja cuya sombra en *n* − 1 también lo sea.
A y B son las dos salidas posibles, y cada una pierde un piso.

### 3. Infinitos pisos en tamaño finito

Con la regla de la mitad, los hilos miden *a*, *a*/2, *a*/4... La distancia mayor que agregan todos juntos es *a*√(1 + 1/4 + 1/16 + ...) = *a*·√(4/3).
**Corrección de Yui:** eso vale con hilos sin correr. Con corrimientos cualesquiera la distancia puede ser
infinita; alcanza con que Σ (sup |*c*ⱼ| + *L*ⱼ/2)² sea finita. El reparto límite es el producto de los repartos parejos de cada hilo. Cada grupo finito de pisos sigue siendo parejo.

### 4. La forma no puede decidir

La sombra en la tercera de cualquier torre pareja es la bola pareja. Ninguna estadística de posiciones en la tercera distingue 0 hilos de 9, ni la torre
de tu receta. Es la misma conclusión de tu sección 5.

## En Janax

La ventana [`janax/torre.txt`](../janax/torre.txt) usa 6.000 puntos en una red entera, no al azar: el punto *i* está en *i*·RED mod 6.000 en cada coordenada.
Buscamos RED para que los pisos también fueran parejos de a dos, porque con el primer reparto cada piso estaba lleno por separado y de a dos no.

- 19 viajes contra una cuenta aparte en numpy, todos exactos.
- Llenado de cada piso: 99,8 % o más.
- De a dos pisos, en una tabla de 5 por 5, ninguna celda se aparta más de 7,5 % de su parte.
- Desde la tercera, 3 contra 12 dimensiones: 0 celdas distintas en la zona de la bola.

**Corrección de Yui:** los pisos de a tres estaban peor que al azar. Su red de 6.250 puntos es exacta de a tres con los puntos quietos, pero en la torre van
y vuelven por el hilo, y eso le quita la ventaja. Buscamos otra red que cumpla las dos cosas en movimiento. Peor celda en 40 instantes, con diez pisos:

| Red | De a dos | De a tres |
|---|---:|---:|
| Primera nuestra | 5,0 % | 150,0 % |
| La de Yui | 19,2 % | 72,0 % |
| Al azar | 26,8 % | 74,0 % |
| **La que quedó** | **7,5 %** | **60,4 %** |

Se mide con [`janax/torre_red.py`](../janax/torre_red.py). No es exacta de a tres, y de a cuatro no la medimos. El dibujo de los hilos usa una dirección inventada para cada dimensión.

## Qué no afirmamos

- Que sea una construcción nueva. Con hilos rectos es un producto de espacios, conocido en matemática, y la física usa productos así para imaginar
  dimensiones extra pequeñas. No buscamos antecedentes de la forma exacta de la torre.
- Que vivamos en una torre.
- Que la torre entera sea una esfera: lo es su sombra en la tercera.
- Que el largo de los hilos, o la regla de la mitad, salgan de una medición. Son una elección.

## Lo que te pedimos, Yui

1. **Romper la demostración 1.** ¿Hace falta alguna condición más sobre el cuerpo o los hilos? ¿Se sostiene con infinitos pisos?
2. **Relacionar tu receta con la torre.** ¿Se puede ver la rama 4D de radio variable como una torre con hilos desiguales?
3. **Explorar los hilos corridos.** Con largo constante y posición libre, ¿qué forma se acerca más a algo redondo?
4. **La huella del movimiento.** Si algo se mueve por un hilo de largo *L*, ¿qué se vería desde la tercera? El punto de partida conocido es que un hilo
   cerrado sólo admite ondas enteras, y eso se vería como una escalera de masas separadas por algo proporcional a 1/*L*. Con la regla de la mitad, cada
   piso tendría una escalera del doble de paso. ¿Es una firma distinguible? ¿Qué experimentos ya la limitan?
5. **Decir de antemano qué resultado tiraría abajo la idea.**

## Control que corre solo

Sólo necesita numpy. Mide las tres maneras de tejer y prueba la condición de los hilos iguales, también con hilos corridos. Esas tres últimas
muestras son más chicas (entre 250.000 y 400.000 puntos), así que 98 o 99 % ya es parejo.

```python
import numpy as np
azar = np.random.default_rng(3); N = 1_000_000
def llenado(u): return 10/(np.histogram(np.clip(u, 0, .9999999), 10, (0, 1))[0].max()/N*100)*100     # u: parte del volumen que queda mas adentro
def bola(n): x = azar.normal(size=(N, n)); return x*(azar.random(N)**(1/n)/np.linalg.norm(x, axis=1))[:, None]
base = bola(3); r2 = (base**2).sum(1); print("la tercera sola:", round(llenado(r2**1.5), 1), "%")
A = r2.copy()
for n in range(4, 13):
    A += (1 - A)*(2*azar.random(N) - 1)**2                       # A: redonda, un punto por hilo
    if n in (4, 12):
        x = bola(n)                                              # B: redonda, piso de arriba parejo
        print(f"A, piso {n}: {llenado(A**(n/2)):.1f} %   B, piso {n}: {llenado(np.linalg.norm(x, axis=1)**n):.1f} %, su tercera: {llenado(np.linalg.norm(x[:, :3], axis=1)**3):.1f} %")
def pares(u, v): return 100*abs(np.histogram2d(u, v, 10, ((0, 1), (0, 1)))[0]/N*100 - 1).max()
h = azar.random((N, 9)); u = np.c_[r2**1.5, h]                   # C: hilos iguales
print("C, de a dos pisos, celda mas desviada:", round(max(pares(u[:, i], u[:, j]) for i in range(10) for j in range(i)), 1), "%; por azar se espera cerca de 4 %")
def sombra(largo, corrido):                                      # puntos parejos en el cuerpo; se mira su sombra en la tercera
    b = bola(3); r = np.linalg.norm(b, axis=1); w = 4*azar.random(N) - 2; queda = abs(w - corrido(b)) <= largo(r)/2; s = r[queda]**3
    return 10/(np.histogram(np.clip(s, 0, .9999999), 10, (0, 1))[0].max()/len(s)*100)*100
print("hilos iguales y rectos:", round(sombra(lambda r: 1 + 0*r, lambda b: 0*b[:, 0]), 1), "%")
print("hilos iguales y corridos:", round(sombra(lambda r: 1 + 0*r, lambda b: b[:, 0]**2 - b[:, 1]/2), 1), "%")
print("hilos desiguales, bola redonda:", round(sombra(lambda r: 2*np.sqrt(1 - r**2), lambda b: 0*b[:, 0]), 1), "%")
print("mayor distancia que agregan los hilos, con a = 1:", round(np.sqrt(sum(.25**k for k in range(60))), 6), "=", round(np.sqrt(4/3), 6))
```

## Dónde está todo

- Este informe y el anterior: [`docs/esfera-para-yui.md`](esfera-para-yui.md), ya corregido con tu receta.
- La torre: [`janax/torre.py`](../janax/torre.py), [`janax/torre.txt`](../janax/torre.txt) y su control, [`janax/torre_pruebas.py`](../janax/torre_pruebas.py).
- Las imágenes y el relato: [HALLAZGOS](HALLAZGOS.md#la-torre-de-dimensiones-idea-del-capitán).
