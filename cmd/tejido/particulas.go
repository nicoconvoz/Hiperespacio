package main

import (
	"fmt"
	"image"
	"image/color/palette"
	"image/draw"
	"image/gif"
	"image/png"
	"math"
	"math/rand"
	"os"
	"sort"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

// pisoParticulas renders the vortex the way the Captain's particle system
// forms a figure: no board, no grid, no LEDs. A fixed population of free
// particles is placed where the energy is, so the shape of the vortex is born
// from their density.
//
// Particle k owns a fixed number u_k in [0, 1) and a fixed Gaussian offset
// around its cell centre (sigma 0.7 cell, so cells blend with no square edges). Every frame, the sites are ordered once (row-major) and their
// energies accumulated into a distribution; particle k goes to the site where
// that cumulative distribution crosses u_k (inverse transform sampling).
// Because u_k never changes, when the energy shifts the particles flow with it
// instead of jumping at random. Colour: the clock-wheel mix of the site
// (mezcla), whitening where the vortex mixed all faces.
func pisoParticulas() {
	fmt.Println("\n== 10b. LA NUBE VIVA: el vortice formado solo por particulas ==")
	const L, dt, N, px = 48, 0.125, 40000, 8
	c := tejido.NuevoCircuito(L, 20, 23)
	s := c.Pulso(8, 23, 1, 1.5)
	rnd := rand.New(rand.NewSource(7))
	u := make([]float64, N)
	ox := make([]float64, N)
	oy := make([]float64, N)
	for k := range u {
		u[k], ox[k], oy[k] = rnd.Float64(), 0.5+0.7*rnd.NormFloat64(), 0.5+0.7*rnd.NormFloat64()
	}
	sort.Float64s(u) // neighbours in u stay neighbours in space: smoother flow

	var cuadros []*image.Paletted
	var demoras []int
	fijos := map[int]string{72: "docs/nube-viva-t072.png", 450: "docs/nube-viva-t450.png"}
	paso := 0
	W := L * px
	for t := 0; t <= 474; t += 6 {
		for float64(paso)*dt < float64(t) {
			s.Paso(dt)
			paso++
		}
		e := s.EnergiaLocal()
		tot := make([]float64, L*L)
		cdf := make([]float64, L*L)
		suma := 0.0
		for i := range tot {
			for r := 0; r < 9; r++ {
				tot[i] += e[i*9+r]
			}
			suma += tot[i]
			cdf[i] = suma
		}
		acc := make([][3]float64, W*W)
		for k := 0; k < N; k++ {
			i := sort.SearchFloat64s(cdf, u[k]*suma)
			if i >= L*L {
				i = L*L - 1
			}
			h, sat := mezcla(e[i*9 : i*9+9])
			col := rgbHSL(h, 0.95*sat, 0.55+0.35*(1-sat))
			x := (float64(i%L) + ox[k]) * px
			y := (float64(L-1-i/L) + oy[k]) * px
			cx, cy := int(x), int(y)
			for dy := -2; dy <= 2; dy++ {
				for dx := -2; dx <= 2; dx++ {
					qx, qy := cx+dx, cy+dy
					if qx < 0 || qy < 0 || qx >= W || qy >= W {
						continue
					}
					w := math.Exp(-float64(dx*dx+dy*dy) / 1.6)
					a := &acc[qy*W+qx]
					a[0] += w * float64(col.R) / 255
					a[1] += w * float64(col.G) / 255
					a[2] += w * float64(col.B) / 255
				}
			}
		}
		img := image.NewRGBA(image.Rect(0, 0, W, W))
		for i, a := range acc {
			for j := 0; j < 3; j++ {
				img.Pix[4*i+j] = uint8(255 * (1 - math.Exp(-0.9*a[j])))
			}
			img.Pix[4*i+3] = 255
		}
		if nombre, ok := fijos[t]; ok {
			f, _ := os.Create(nombre)
			png.Encode(f, img)
			f.Close()
		}
		pal := image.NewPaletted(img.Bounds(), palette.Plan9)
		draw.FloydSteinberg.Draw(pal, img.Bounds(), img, image.Point{})
		cuadros = append(cuadros, pal)
		demoras = append(demoras, 16) // lento, para que no destelle: janax/destellos.py
	}
	demoras[len(demoras)-1] = 400
	if f, err := os.Create("docs/nube-viva.gif"); err == nil {
		gif.EncodeAll(f, &gif.GIF{Image: cuadros, Delay: demoras})
		f.Close()
	}
	fmt.Printf("  nube viva: docs/nube-viva.gif (%d particulas, %d cuadros), docs/nube-viva-t072.png, docs/nube-viva-t450.png\n", N, len(cuadros))
}
