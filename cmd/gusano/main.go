// The woven wormhole: the bat and the compass look for it blind on random
// maps, and a picture shows what comes out of the other mouth.
//
// Usage: go run ./cmd/gusano [picture.png]
package main

import (
	"fmt"
	"image"
	"image/color"
	"image/png"
	"math"
	"math/rand"
	"os"
	"runtime"
	"sync"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

func ciegas(n, sep int) (int, map[string]int) {
	var mu sync.Mutex
	var wg sync.WaitGroup
	bien, mal := 0, map[string]int{}
	w := max(1, runtime.NumCPU()-2)
	for k := 0; k < w; k++ {
		wg.Add(1)
		go func(k int) {
			defer wg.Done()
			for i := k; i < n; i += w {
				ts := tejido.TunelesAlAzar(41, 2, sep, rand.New(rand.NewSource(int64(90000000+1000000*sep+i))))
				e := tejido.NuevoGusano(41, ts...).Comprobar(ts)
				mu.Lock()
				if e == "" {
					bien++
				} else {
					mal[e]++
				}
				mu.Unlock()
			}
		}(k)
	}
	wg.Wait()
	return bien, mal
}

// caminatas solves n maps by walking; the first set is the one where the echo
// was measured with mouths 1 site apart or more.
func caminatas(semilla, n, sep int) (int, map[string]int, float64) {
	bien, total, mal := 0, 0, map[string]int{}
	for i := 0; i < n; i++ {
		ts := tejido.TunelesAlAzar(41, 2, sep, rand.New(rand.NewSource(int64(semilla+i))))
		g := tejido.NuevoGusano(41, ts...)
		bs, p := tejido.CaminarBase(g.L, g.Paso)
		total += p
		if e := tejido.Puntuar(ts, bs, tejido.Leer(g.L, bs, g.Paso)); e == "" {
			bien++
		} else {
			mal[e]++
		}
	}
	return bien, mal, float64(total) / float64(n)
}

func main() {
	if len(os.Args) > 1 {
		dibujar(os.Args[1])
	}
	fmt.Println("free sites between mouths | maps | all exact | what failed")
	for _, c := range [][2]int{{5, 10000}, {3, 2000}, {1, 1000}} {
		b, m := ciegas(c[1], c[0])
		fmt.Printf("%d or more | %d | %d | %v\n", c[0], c[1], b, m)
	}
	fmt.Println("walking the whole base first, then the two probes")
	for _, c := range [][3]int{{91000000, 1000, 1}, {120000000, 10000, 1}, {130000000, 10000, 5}} {
		b, m, p := caminatas(c[0], c[1], c[2])
		fmt.Printf("%d or more | %d | %d | %v | mean steps %.0f\n", c[2], c[1], b, m, p)
	}
	r := 1
	fmt.Print("crossing always the same way, with the Seven inside: 1")
	for i := 0; i < 6; i++ {
		r = 2 * r % 9
		fmt.Print(" -> ", r)
	}
	fmt.Println()
}

// Colours of the sheets, as in the circuit of the Seven: 1 red, 2 yellow,
// 4 green, 8 cyan, 7 blue, 5 magenta.
var tinta = map[int][3]float64{1: {1, .15, .15}, 2: {1, .85, .1}, 4: {.1, .85, .25}, 8: {.2, .85, 1}, 7: {.25, .35, 1}, 5: {1, .25, .9}}

func dibujar(ruta string) {
	const L, px, sepa = 61, 6, 18
	g := tejido.NuevoGusano(L, tejido.Tunel{A: [2]int{12, 27}, B: [2]int{42, 27}, M: 7, U: 2})
	im := image.NewRGBA(image.Rect(0, 0, 3*L*px+4*sepa, L*px+2*sepa))
	for i := range im.Pix {
		im.Pix[i] = 26 + 229*uint8(b2i(i%4 == 3))
	}
	for f, n := range []int{30, 120, 1200} {
		p := g.Murmullo(10, 30, 1, n)
		tope, fuera, hojas := 0., 0., [9]float64{}
		for i, v := range p {
			hojas[i%9] += v
		}
		for i := 0; i < len(p); i += 9 { // the brightest site, all its sheets together
			s := 0.
			for _, v := range p[i : i+9] {
				s += v
			}
			tope = math.Max(tope, s)
		}
		for y := 0; y < L; y++ {
			for x := 0; x < L; x++ {
				c, s := [3]float64{}, 0.
				for k := 0; k < 9; k++ {
					v := p[9*(y*L+x)+k]
					s += v
					for q := range c {
						c[q] += v * tinta[k][q]
					}
				}
				luz := 0.
				if s > 0 {
					luz = math.Max(0, 1+math.Log10(s/tope)/3.5) // three and a half decades of light
				}
				if x > 36 {
					fuera += s
				}
				q := color.RGBA{255, 255, 255, 255}
				if !g.Hueco(x, y) {
					q = color.RGBA{uint8(26 + 229*luz*c[0]/math.Max(s, 1e-300)), uint8(26 + 229*luz*c[1]/math.Max(s, 1e-300)), uint8(26 + 229*luz*c[2]/math.Max(s, 1e-300)), 255}
				}
				for a := 0; a < px*px; a++ {
					im.Set(sepa+f*(L*px+sepa)+x*px+a%px, sepa+y*px+a/px, q)
				}
			}
		}
		fmt.Printf("step %d: sheets 1,2,4,8,7,5 hold %.3f %.3f %.3f %.3f %.3f %.3f; right half %.3f\n", n, hojas[1], hojas[2], hojas[4], hojas[8], hojas[7], hojas[5], fuera)
	}
	w, err := os.Create(ruta)
	if err != nil {
		panic(err)
	}
	defer w.Close()
	if err := png.Encode(w, im); err != nil {
		panic(err)
	}
}

func b2i(b bool) int {
	if b {
		return 1
	}
	return 0
}
