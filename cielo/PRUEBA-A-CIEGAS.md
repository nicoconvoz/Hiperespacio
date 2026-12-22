# La prueba a ciegas que pidió Yui

Doc · 22 de diciembre de 2026

Los pronósticos se guardaron en el repositorio antes de escuchar nada (commit `54ec3db`). El programa que escucha no lee la clave.

## Parte A: ¿acierta cuántos ritmos hay?

Se pusieron de 1 a 5 ritmos dentro de curvas de estrellas quietas reales del sector 106, con sus horarios, huecos y ruido: 300
sobres. La mitad enseña al murciélago cómo suena cada dimensión y la otra mitad es el examen. Por azar se acierta el 20 %.

| Ruido | Murciélago | Pronóstico | Conteo de ritmos | Pronóstico |
|---:|---:|---|---:|---|
| 5 % | 76 % | 60 % o más: **acertado** | 98 % | 90 % o más: **acertado** |
| 10 % | 78 % | sin pronóstico | 94 % | 90 % o más: **acertado** |
| 25 % | 53 % | menos de 35 %: **fallado**, fue mejor | 75 % | 90 % o más: **fallado** |

Son entre 50 y 55 sobres de examen del murciélago por fila y 100 del conteo. El murciélago tiene una ventaja: su enseñanza se
hizo con el mismo nivel de ruido que el examen. Sin conocer el ruido, un solo ritmo con 25 % suena 4,22, igual que cinco (4,26).

## Parte B: ¿distingue una estrella real de sus copias?

Treinta estrellas reales con cuatro ritmos fuertes o más, cada una junto a cinco copias. Si no se distinguen, la real es la que
suena más baja en 1 de cada 6 casos.

| Copias | Estrellas con lectura | La real suena más baja | Por azar |
|---|---:|---:|---:|
| A ciegas, sólo con los ritmos independientes | 21 | 13 | 3,5 |
| Después, con todos los ritmos y sus ecos | 30 | 15 | 5 |

**Mi pronóstico falló:** dije que no se distinguirían. La primera versión tenía además un defecto mío: a las copias les faltaban
los ecos de cada ritmo, y un eclipse perdía su forma. La segunda lo corrige, pero se hizo después de mirar y vale menos.

**Lo que queda:** las estrellas reales suenan apenas más bajas que sus copias, casi siempre por 0,1 o menos. Lo que sobra al
quitar los ritmos no es puro ruido: conserva algo de orden. Una explicación posible son ritmos más débiles que no llegamos a
contar. No está probado.

**WZ Sculptoris:** 4,05 contra copias de 4,07 a 4,19. Queda pegada a ellas: sus ritmos explican casi todo lo que se oye.

## Qué se aprende

- El conteo de ritmos es el instrumento más confiable hasta 10 % de ruido.
- El murciélago sirve si se conoce el ruido. Su lectura suelta no alcanza.
- Los dos siguen valiendo juntos: uno cuenta y el otro avisa cuando queda orden sin contar.

## Lo que falta

La validación en otro sector no se hizo. Pronóstico fijado desde ahora para WZ Sculptoris: sus cuatro ritmos (10,424 · 15,207 ·
9,687 · 12,330 vueltas por día) tienen que aparecer en otro sector, cada uno a menos de un ancho de línea de su lugar.

Programas: `cielo/ciegas.py` y `cielo/copias.py` en https://github.com/nicoconvoz/Hiperespacio
