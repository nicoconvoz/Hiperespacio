// Command alturas runs H11: which heights let the bat map unknown bodies.
// Usage: go run ./cmd/alturas [-mapas 10000] [-semilla 20261222]
package main

import (
	"flag"
	"fmt"
	"math"
	"math/rand"
	"strings"
	"sync"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

const lado = 15

// plan is a family of flights; its score on a map is the mean over the family,
// so no lucky starting height is picked.
type plan struct {
	nombre string
	vuelos [][]int
}

// equiespaciados lists every distinct flight of n heights paso apart.
func equiespaciados(n, paso int) [][]int {
	inicios := lado
	if n*paso == lado {
		inicios = paso
	}
	var out [][]int
	for z := 0; z < inicios; z++ {
		var v []int
		for i := 0; i < n; i++ {
			v = append(v, (z+i*paso)%lado)
		}
		out = append(out, v)
	}
	return out
}

func todasLasTernas() [][]int {
	var out [][]int
	for i := 0; i < lado; i++ {
		for j := i + 1; j < lado; j++ {
			for k := j + 1; k < lado; k++ {
				out = append(out, []int{i, j, k})
			}
		}
	}
	return out
}

type suma struct{ exacto, exacto2, hallados, falsos, escuchas float64 }

func main() {
	mapas := flag.Int("mapas", 10000, "random maps per density")
	semilla := flag.Int64("semilla", 20261222, "seed")
	flag.Parse()
	planes := []plan{
		{"1 altura", equiespaciados(1, 1)},
		{"2 a distancia 7", equiespaciados(2, 7)},
		{"3 pegadas", equiespaciados(3, 1)},
		{"3 cualquiera (455)", todasLasTernas()},
		{"3 equidistantes", equiespaciados(3, 5)},
		{"5 equidistantes", equiespaciados(5, 3)},
		{"15, todas", equiespaciados(15, 1)[:1]},
	}
	densidades := []int{4, 8, 12, 16, 24}
	tablas := make([]string, len(densidades))
	var wg sync.WaitGroup
	for i, n := range densidades {
		wg.Add(1)
		go func() {
			defer wg.Done()
			tablas[i] = medir(planes, n, *mapas, *semilla)
		}()
	}
	wg.Wait()
	fmt.Print(strings.Join(tablas, ""))
}

// medir draws the maps of one density and scores every plan on the same maps.
func medir(planes []plan, n, mapas int, semilla int64) string {
	var b strings.Builder
	rnd := rand.New(rand.NewSource(semilla + int64(n)))
	sumas := make([]suma, len(planes))
	for i := 0; i < mapas; i++ {
		pliegues := tejido.PlieguesAlAzar(lado, n, rnd)
		var vistas [lado]tejido.Mapa
		for z := range vistas {
			vistas[z] = tejido.EcolocarLey(lado, pliegues, z)
		}
		real := make(map[int]bool, n)
		for _, k := range pliegues {
			real[k] = true
		}
		for j, p := range planes {
			sumas[j].agregar(p.vuelos, &vistas, real)
		}
	}
	fmt.Fprintf(&b, "\n%d pliegues, %d mapas\n", n, mapas)
	fmt.Fprintln(&b, "  plan                  mapa exacto (± error)   hallados   falsos/mapa   escuchas")
	N := float64(mapas)
	for j, p := range planes {
		s := sumas[j]
		media := s.exacto / N
		err := math.Sqrt(max(0, s.exacto2/N-media*media) / N)
		fmt.Fprintf(&b, "  %-20s  %6.2f %% ± %.2f        %6.2f %%   %8.4f     %7.1f\n",
			p.nombre, 100*media, 100*err, 100*s.hallados/N/float64(n), s.falsos/N, s.escuchas/N)
	}
	return b.String()
}

func (s *suma) agregar(vuelos [][]int, vistas *[lado]tejido.Mapa, real map[int]bool) {
	peso := 1 / float64(len(vuelos))
	exacto := 0.0
	visto := make(map[int]bool, 2*len(real))
	for _, vuelo := range vuelos {
		clear(visto)
		bien, mal := 0, 0
		for _, z := range vuelo {
			s.escuchas += peso * float64(vistas[z].Escuchas)
			for _, k := range vistas[z].Pliegues {
				if visto[k] {
					continue
				}
				visto[k] = true
				if real[k] {
					bien++
				} else {
					mal++
				}
			}
		}
		if bien == len(real) && mal == 0 {
			exacto += peso
		}
		s.hallados += peso * float64(bien)
		s.falsos += peso * float64(mal)
	}
	s.exacto += exacto
	s.exacto2 += exacto * exacto
}
