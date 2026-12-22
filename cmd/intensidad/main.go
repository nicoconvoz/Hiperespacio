// Command intensidad runs H12: the bat that hears the strength of the echo.
// Usage: go run ./cmd/intensidad [-mapas 300]
package main

import (
	"flag"
	"fmt"
	"math/rand"
	"slices"
	"sync"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

const lado = 15

func main() {
	mapas := flag.Int("mapas", 300, "random maps per density and side")
	flag.Parse()

	// Yui's series: H11's generator, 12 folds, 10,000 maps.
	r := rand.New(rand.NewSource(20261234))
	exactos, escuchas, maximo := 0, 0, 0
	for i := 0; i < 10000; i++ {
		p := tejido.PlieguesAlAzar(lado, 12, r)
		v := tejido.VolarPorIntensidad(lado, tejido.OidoIntensidadLey(lado, p))
		if exacto(v, p) {
			exactos++
		}
		escuchas += v.Escuchas
		maximo = max(maximo, v.Escuchas)
	}
	fmt.Printf("12 pliegues: %d de 10000 mapas exactos, %.4f escuchas por mapa, maximo %d\n", exactos, float64(escuchas)/10000, maximo)

	fmt.Printf("\nmapas exactos de %d, segun desde donde se resuelven las dudas\n", *mapas)
	fmt.Println("  pliegues   dudas/mapa   solo afuera   solo adentro   los dos")
	densidades := []int{12, 400, 1000, 2500, 3000, 3100, 3150, 3200, 3250, 3300, 3340, 3365, 3374, 3375}
	filas := make([]string, len(densidades))
	var wg sync.WaitGroup
	for i, n := range densidades {
		wg.Add(1)
		go func() {
			defer wg.Done()
			r := rand.New(rand.NewSource(int64(5000 + n)))
			var bien [3]int
			dudas := 0
			for m := 0; m < *mapas; m++ {
				p := tejido.PlieguesAlAzar(lado, n, r)
				oido := tejido.OidoIntensidadLey(lado, p)
				for j, l := range []tejido.Lados{{Afuera: true}, {Adentro: true}, {Afuera: true, Adentro: true}} {
					v := tejido.VolarLados(lado, oido, nil, l)
					if exacto(v, p) {
						bien[j]++
					}
					if j == 2 {
						dudas += v.Ambiguos
					}
				}
			}
			filas[i] = fmt.Sprintf("  %8d   %10.1f   %11d   %12d   %7d", n, float64(dudas)/float64(*mapas), bien[0], bien[1], bien[2])
		}()
	}
	wg.Wait()
	for _, f := range filas {
		fmt.Println(f)
	}
}

func exacto(v tejido.Vuelo, p []int) bool {
	q := slices.Clone(p)
	slices.Sort(q)
	return len(v.Indeterminados) == 0 && slices.Equal(v.Pliegues, q)
}
