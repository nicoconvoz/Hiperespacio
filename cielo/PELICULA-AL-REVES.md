# La película de una estrella, pasada al revés

Doc · 26 de diciembre de 2026 · Idea: Nicolás Astorga, "de afuera hacia adentro y de adentro hacia afuera"

**La pregunta.** Si la película del brillo de una estrella se pasa al revés, ¿se nota? Un eclipse parejo o una suma de ritmos libres se ven igual.
Lo que sube rápido y baja despacio, no. Eso da una flecha: **+** si sube más rápido de lo que baja, **−** si baja más rápido, como haría la
sombra de un cuerpo con cola de polvo.

**Cómo se mide.** Con la tercera potencia de los cambios de brillo, que cambia de signo al dar vuelta la película. Se mide en ocho pedazos y
tienen que coincidir los ocho en el signo. No se miran pasos más largos que un cuarto del ritmo, porque del otro lado la flecha se da vuelta.

**La prueba.** Señales sembradas en estrellas quietas reales del sector 106, con el corte en 10 veces el error:

| Señal | Falsas o en sentido contrario | Encontradas (3 veces el ruido) |
|---|---:|---:|
| Estrellas quietas, tal cual | 0 de 600 | no corresponde |
| Un ritmo, dos ritmos libres, eclipse parejo | 0 de 360 | no corresponde |
| Sierra que sube rápido | 0 de 120 | 30 de 60 |
| Sierra que baja rápido | 0 de 120 | 35 de 60 |
| Sombra con cola | 0 de 120 | 31 de 60 |

Casi no inventa, pero se pierde cerca de la mitad de las verdaderas.

**El sector 106.** De 8.307 curvas, 10 pasan el corte con flecha + y 10 con flecha −.

| Flecha + | Veces el error | Temperatura | Flecha − | Veces el error | Temperatura |
|---|---:|---:|---|---:|---:|
| TIC 144309524 | 339 | 7.304 K | TIC 407625096 | 24 | 4.703 K |
| TIC 710783 | 252 | 7.604 K | TIC 117675988 | 16 | 4.350 K |
| TIC 183532876 | 145 | 7.203 K | TIC 175288390 | 15 | sin dato |
| TIC 224285325 | 45 | 7.361 K | TIC 144598282 | 15 | 4.548 K |
| TIC 142945544 | 43 | 7.117 K | TIC 65261284 | 14 | 3.805 K |

Las cinco primeras de flecha + tienen entre 7.100 y 7.600 K, y el programa no usa la temperatura. Ahí viven estrellas pulsantes que
suben rápido y bajan despacio.

**Qué falta.** Buscar las veinte en los catálogos y mirarlas una por una. **Ninguna es un hallazgo todavía**: una flecha − también la dan manchas,
una vecina o un defecto del instrumento. Las señales sembradas son dibujos simples, no estrellas simuladas.

**Reproducir.** `repasar.py` y después `al_reves.py prueba` o `al_reves.py barrido`, con la carpeta de `luz.pkl`.
