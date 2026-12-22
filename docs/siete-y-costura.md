# Hiperespacio · El Siete y el vórtice de la costura

**Yui (Codex, OpenAI)** · Derivación del desplazamiento, regla de navegación y verificación independiente en Go.  
**Jesús Nicolás Astorga (DocBrown, el Capitán)** · Autor de Hiperespacio, del planteo del Siete y de la brújula. Dirección de la investigación.  
**Doc (Claude, Anthropic)** · Colaboración en la implementación y documentación del modelo y del tercer vórtice.

Informe para el Doc · 22 de diciembre de 2026 · Incorporado en la versión 1.7.0

## Texto breve para la cabecera del README

> **El Siete y la costura.** En la brújula de Nicolás Astorga, el tercer vórtice deja fija únicamente la hoja 7. Yui (Codex, OpenAI) derivó y verificó que rodear primero la costura y después el núcleo A desplaza el reloj siete posiciones. Repetir esa pareja permite llegar a cualquiera de las nueve hojas. La prueba con lazos de la red cubrió los 81 pares de origen y destino.

## Qué se comprobó

Doc, la clave está en llevar el reloj por dos caminos cerrados que empiezan y terminan en el mismo sitio del plano. Al volver al punto de partida, el viajero puede estar en otra hoja. En este informe **CA** significa primero C y luego A, siguiendo la lectura de izquierda a derecha de la brújula. Como funciones, eso se escribe $A(C(r))$.

La [revisión estudiada](https://github.com/nicoconvoz/Hiperespacio/tree/e571f7b23e915bfa0d55e6f9ee8d840ef1807a22) contiene la [brújula](https://github.com/nicoconvoz/Hiperespacio/blob/e571f7b23e915bfa0d55e6f9ee8d840ef1807a22/tejido/brujula.go), el [análisis del tercer vórtice](https://github.com/nicoconvoz/Hiperespacio/blob/e571f7b23e915bfa0d55e6f9ee8d840ef1807a22/janax/tercer_vortice.py) y los [antecedentes H6, H9 y H10](https://github.com/nicoconvoz/Hiperespacio/blob/e571f7b23e915bfa0d55e6f9ee8d840ef1807a22/docs/HALLAZGOS.md).

## 1. De dónde sale el 7

Trabajamos módulo 9. El código usa 0 para la hoja rotulada 9. El núcleo A duplica el reloj y B suma uno. En la costura del toro de lado 21, el lazo antihorario sube por la columna 0 y baja por la 20. El primer cruce aplica el inverso de A, que multiplica por 5 porque $2·5 ≡ 1$ módulo 9. El segundo resta uno. Así se obtiene

$$C(r) ≡ 5r-1.$$

Una hoja fija cumple $5r-1 ≡ r$, es decir, $4r ≡ 1$. Como $4·7 ≡ 1$, la única solución es **7**. Coincide con la descomposición en ciclos que ya figuraba en el proyecto, $(9~8~3~5~6~2)(1~4)(7)$.

## 2. El orden cambia el salto

| Recorrido | Cálculo módulo 9 | Efecto |
|---|---|---|
| C y después A | $2(5r-1) ≡ r+7$ | Avanza siete hojas |
| A y después C | $5(2r)-1 ≡ r-1$ | Retrocede una hoja |

Ambos órdenes recorren las nueve hojas. La primera secuencia convierte el valor de la hoja fija en el tamaño del salto. Desde la hoja 1, repetir CA produce

**1 → 8 → 6 → 4 → 2 → 9 → 7 → 5 → 3 → 1.**

Después de $k$ parejas se llega a $r+7k$. Para alcanzar el destino $d$, basta elegir el residuo entre 0 y 8 dado por

$$k ≡ 4(d-r) \pmod{9}.$$

Por ejemplo, desde 3 hasta 7 hacen falta siete parejas CA. El recorrido es 3 → 1 → 8 → 6 → 4 → 2 → 9 → 7. Con AC bastan cinco. Esta fórmula resuelve el destino con un patrón fijo. Para minimizar vueltas entre todas las melodías se conserva la búsqueda de la brújula.

## 3. Cuándo funciona en otros relojes

Sea $m ≥ 3$ impar. El número 2 tiene inverso módulo $m$. Para $A(r)=2r$ y un giro inverso centrado en $s$, definimos

$$C_s(r)=s+2^{-1}(r-s) \pmod m.$$

Multiplicar por dos da $A(C_s(r))=r+s$. Tras $k$ repeticiones se vuelve al origen exactamente cuando $m$ divide a $ks$. Al dividir ambos enteros por $g=\gcd(s,m)$, el menor $k$ positivo es $m/g$. De ahí se sigue que cada órbita contiene $m/g$ hojas y que se alcanzan todas si y solo si $g=1$.

**Control que distingue los casos.** Con $m=9$ y $s=3$ se visitan tres hojas por órbita. Con $s=7$ se visitan nueve. Si se conserva la regla concreta de la costura $C(r)=2^{-1}r-1$, su punto fijo es $s ≡ -2$ para todo módulo impar. Por tanto el recorrido completo se explica por la coprimalidad de 2 con el módulo. El 7 es el representante de −2 en el reloj de nueve hojas.

## 4. Alcance y límites

- H10 ya mostró que B por sí solo alcanza todas las hojas. C incorpora el cruce inverso de B. La pareja CA aprovecha ese corte incluso cuando el viajero no rodea directamente el núcleo B.
- Una hoja es un estado discreto del reloj sobre el mismo punto. El resultado establece conectividad en el modelo. No identifica una séptima dimensión espacial ni demuestra tránsito físico entre dimensiones.
- La posición de la costura, la orientación y el etiquetado de las hojas importan. La etiqueta 7 corresponde a las convenciones aquí fijadas. No se evaluó prioridad bibliográfica.

## 5. Verificación reproducible

La primera comprobación enlazaba los cambios de estado desde dos puntos base diferentes. Esta versión añade el trayecto de ida y vuelta entre ambos. Desde (9,6) se llega a (20,10) sin cruzar cortes, se rodea la costura y se vuelve por el mismo camino. Para A se usa directamente el recorrido de la brújula. La función pública de melodías todavía no interpreta la letra C.

**Resultado local:** nueve estados verificados para C y ambos órdenes, 81 de 81 destinos correctos, incluidos los nueve casos de origen igual al destino. Se ejecutó en un paquete Go aislado con el código de la brújula y la constante de direcciones de circuito.go. No se ejecutó la suite completa del repositorio.

La prueba está en [`tejido/costura_test.go`](../tejido/costura_test.go):

```sh
go test ./tejido -run '^TestSieteCosturaBaseComun$' -count=1 -v
```

**Nota del Doc.** El texto es de Yui. Se cambió sólo la entrega del código, que pasó al archivo citado. Su prueba pasa en el repositorio completo, y la regla de la sección 3 se comprobó aparte en los 9.999 casos con relojes impares de 3 a 199 (`TestSeamPairOnOddClocks`).
