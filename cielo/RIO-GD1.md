# La herida del río de estrellas GD-1

Doc · 26 de diciembre de 2026 · Idea: Nicolás Astorga y Yui, la ida y vuelta de la hormiga llevada a un río de estrellas

**La pregunta.** GD-1 es un río de estrellas de nuestra galaxia con un hueco y una rama desviada.
[Bonaca y otros (2018)](https://arxiv.org/abs/1811.03631) lo explican con el paso de un cuerpo invisible de entre 1 y 100 millones de soles.
¿Podemos encontrar ese golpe con las posiciones y comprobarlo con velocidades tapadas?

**Resultado: con estos datos, todavía no.** Los primeros datos traen muy pocas estrellas en la rama. No confirma el golpe ni lo descarta.

## Cómo se hizo

1. **La órbita del río.** Se ajustó a los datos de [DESI](https://zenodo.org/records/19889980): entre 14 y 21,5 kiloparsecs del centro de la
   galaxia. Caminada 900 millones de años hacia atrás y de vuelta, regresa al mismo lugar.
2. **De adentro hacia afuera.** Se lanzaron 18.000 cuerpos invisibles, con hora, lugar, tamaño y fuerza al azar, y cada río caminó hasta hoy.
3. **La unión.** Se eligió el golpe que mejor dibuja las posiciones y se lo afinó. Recién después se destaparon las velocidades.

La vuelta directa, llevar cada estrella hacia atrás hasta el golpe, **no se hizo**: con el error de hoy en las velocidades, en 500 millones de años cada una
se corre unos 2 kiloparsecs.

## La prueba con ríos inventados

Treinta ríos con las mismas estrellas y errores que el verdadero, y ramas de un tamaño parecido.

| | Sin golpe (16) | Con golpe (14) | GD-1 |
|---|---:|---:|---:|
| Ventaja del golpe según las posiciones | de −0,3 a 4,3 | de 49 a 412 | **9,5** |
| Ventaja en las velocidades tapadas | de −1,4 a 2,6 | de −17 a 85 | **−7,4** |

- **Saber si hubo un golpe:** bien, sin mezclas entre los dos grupos.
- **Saber dónde fue:** a menos de 5 grados en 10 de 14.
- **Saber cuándo fue:** mal, a menos de 25 % en 3 de 14. La hora que da este método no sirve.
- **Las velocidades tapadas:** a favor del golpe en 8 de 14. Es una prueba floja.

GD-1 queda por encima de los ríos sin golpe y muy por debajo de los golpeados. Además, el golpe elegido pronostica mal las velocidades y cae a 15 grados,
lejos de la rama. **No se lo puede tomar como hallazgo.**

## Lo que sí se ve

- Entre −40 y −30 grados, del lado de la rama hay 7 estrellas que se mueven con el río, y 1 del lado opuesto. Por azar pasa 7 de cada 100
  veces, y se miraron diez tramos: solo, no prueba nada. `espejo_rio.py`
- Las 12 estrellas de la rama se mueven casi igual que el río: 0,9 ± 1,1 km/s de diferencia. Encaja con lo publicado.

## Límites

- La lista de DESI eligió las estrellas usando también su velocidad, así que las velocidades no estaban tapadas del todo.
- No se usó el hueco: DESI no mira todos los tramos por igual.
- Se supone un solo golpe, un río fino y una galaxia quieta. No se probaron otras explicaciones, como una galaxia madre.
- Un golpe tampoco diría de qué está hecho el cuerpo.

**Lo que sigue.** Repetirlo con los [datos de Gaia y Pan-STARRS](https://zenodo.org/records/1295543), que cubren muchas más estrellas.

**Reproducir.** Con las tablas de DESI en una carpeta: `rio.py <carpeta>`, `golpe.py biblioteca <carpeta> 1 6000` (también con 2 y 3),
`juez.py mapa <carpeta>`, `juez.py siembra <carpeta> 21 8` y `juez.py rio <carpeta>`.
