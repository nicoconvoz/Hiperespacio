package main

import (
	"fmt"
	"image"
	"image/color/palette"
	"image/draw"
	"image/gif"
	"image/png"
	"math"
	"os"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

// pisoPlaca runs floor 10: what the circuit of the Seven would look like if
// it were built, and the same field materialised as Gotching particle clouds.
//
// The board: one RGB LED at every junction of the 48 x 48 circuit. Its colour
// is the clock-wheel mix of the energy in its nine wires (see mezcla) and its
// brightness follows that energy. The rendering imitates a camera: each LED
// is a small disc with a soft halo, light adds up, and a soft-clip tone curve
// makes very bright LEDs saturate towards white, as LEDs do in photographs.
// Exposure is automatic per frame (like a phone camera), so the picture shows
// where the energy is relative to the brightest junction of that moment.
//
// Honest scale: the real circuit (L0 = 10 uH, C0 = 1 nF) oscillates near
// 1 MHz; an eye would see a steady glow. The animation is a slow-motion,
// stroboscopic view: one frame every 6 circuit time units.
func pisoPlaca() {
	fmt.Println("\n== 10. LA PLACA REAL Y LA NUBE DE GOTCHING ==")
	const L, dt, celda = 48, 0.125, 10
	c := tejido.NuevoCircuito(L, 20, 23)
	s := c.Pulso(8, 23, 1, 1.5)

	var cuadros []*image.Paletted
	var demoras []int
	fijos := map[int]string{72: "docs/placa-t072.png", 450: "docs/placa-t450.png"}
	nubes := map[int]string{72: "docs/nubes/vortice-t072.nube", 450: "docs/nubes/vortice-t450.nube"}
	os.MkdirAll("docs/nubes", 0o755)
	paso := 0
	for t := 0; t <= 474; t += 6 {
		for float64(paso)*dt < float64(t) {
			s.Paso(dt)
			paso++
		}
		e := s.EnergiaLocal()
		img := renderPlaca(e, L, celda, t)
		if nombre, ok := fijos[t]; ok {
			f, _ := os.Create(nombre)
			png.Encode(f, img)
			f.Close()
		}
		if nombre, ok := nubes[t]; ok {
			n := nubeDeCampo(e, L, 4)
			os.WriteFile(nombre, n.Bytes(), 0o644)
			fmt.Printf("  nube: %s (%dx%d celdas, %d huesos)\n", nombre, n.W, n.H, len(n.Huesos))
		}
		pal := image.NewPaletted(img.Bounds(), palette.Plan9)
		draw.FloydSteinberg.Draw(pal, img.Bounds(), img, image.Point{})
		cuadros = append(cuadros, pal)
		demoras = append(demoras, 16) // lento, para que no destelle: janax/destellos.py
	}
	demoras[len(demoras)-1] = 400
	f, err := os.Create("docs/placa-vortice.gif")
	if err == nil {
		gif.EncodeAll(f, &gif.GIF{Image: cuadros, Delay: demoras})
		f.Close()
	}
	fmt.Printf("  placa: docs/placa-vortice.gif (%d cuadros, camara lenta), docs/placa-t072.png, docs/placa-t450.png\n", len(cuadros))
	pisoParticulas()
	pisoNubeReal()
}

// renderPlaca draws the LED board for one instant.
func renderPlaca(e []float64, L, celda, t int) *image.RGBA {
	W := L * celda
	acc := make([][3]float64, W*W)
	// the board: dark substrate and copper traces between junctions
	for y := 0; y < W; y++ {
		for x := 0; x < W; x++ {
			acc[y*W+x] = [3]float64{0.025, 0.05, 0.035}
			if x%celda == celda/2 || y%celda == celda/2 {
				acc[y*W+x] = [3]float64{0.09, 0.06, 0.025}
			}
		}
	}
	// the crossed connector: the cut between rows 23 and 24, x > 20
	cy := (L - 1 - 23) * celda
	for x := 21 * celda; x < W; x++ {
		for d := -1; d <= 0; d++ {
			if yy := cy + d; yy >= 0 && yy < W {
				acc[yy*W+x] = [3]float64{0.35, 0.28, 0.12}
			}
		}
	}
	// exposure: the brightest junction of this instant
	maxE := 0.0
	tot := make([]float64, L*L)
	for i := range tot {
		for r := 0; r < 9; r++ {
			tot[i] += e[i*9+r]
		}
		maxE = math.Max(maxE, tot[i])
	}
	const halo = 8
	for y := 0; y < L; y++ {
		for x := 0; x < L; x++ {
			i := y*L + x
			if tot[i] <= 0 {
				continue
			}
			b := math.Max(0, 1+math.Log10(tot[i]/maxE)/4) // four decades of exposure
			if b == 0 {
				continue
			}
			h, sat := mezcla(e[i*9 : i*9+9])
			c := rgbHSL(h, 0.95*sat, 0.5)
			col := [3]float64{float64(c.R) / 255, float64(c.G) / 255, float64(c.B) / 255}
			px, py := x*celda+celda/2, (L-1-y)*celda+celda/2
			for dy := -halo; dy <= halo; dy++ {
				for dx := -halo; dx <= halo; dx++ {
					qx, qy := px+dx, py+dy
					if qx < 0 || qy < 0 || qx >= W || qy >= W {
						continue
					}
					r2 := float64(dx*dx + dy*dy)
					k := 0.25 * math.Exp(-r2/14) // the halo
					if r2 <= 6 {
						k += 1.6 // the LED die
					}
					a := &acc[qy*W+qx]
					for j := 0; j < 3; j++ {
						a[j] += b * b * k * (0.25 + col[j])
					}
				}
			}
		}
	}
	img := image.NewRGBA(image.Rect(0, 0, W, W))
	for i, a := range acc {
		var v [3]uint8
		for j := 0; j < 3; j++ {
			v[j] = uint8(255 * (1 - math.Exp(-1.6*a[j]))) // soft clip: bright saturates to white
		}
		img.Pix[4*i], img.Pix[4*i+1], img.Pix[4*i+2], img.Pix[4*i+3] = v[0], v[1], v[2], 255
	}
	return img
}

// nubeDeCampo turns one instant of the circuit into a Gotching cloud: each
// junction becomes a k x k block of particles with its clock-wheel colour and
// exposure-based lightness; empty junctions hold no particles. The crossed
// connector is drawn as a line of white particles and the core as a ring (a
// curve) of white particles. Bones: a short root at the core and six arms, one
// per clock face, radiating at 60 degrees: the pinwheel the cloud hangs from.
func nubeDeCampo(e []float64, L, k int) *tejido.NubeVortice {
	n := &tejido.NubeVortice{W: L * k, H: L * k}
	n.Celdas = make([]tejido.CeldaNube, n.W*n.H)
	maxE := 0.0
	tot := make([]float64, L*L)
	for i := range tot {
		for r := 0; r < 9; r++ {
			tot[i] += e[i*9+r]
		}
		maxE = math.Max(maxE, tot[i])
	}
	for y := 0; y < L; y++ {
		for x := 0; x < L; x++ {
			i := y*L + x
			b := 0.0
			if tot[i] > 0 {
				b = math.Max(0, 1+math.Log10(tot[i]/maxE)/4)
			}
			if b == 0 {
				continue
			}
			h, sat := mezcla(e[i*9 : i*9+9])
			c := rgbHSL(h, 0.9*sat, luzMezcla(b, sat))
			for dy := 0; dy < k; dy++ {
				for dx := 0; dx < k; dx++ {
					n.Celdas[((L-1-y)*k+dy)*n.W+x*k+dx] = tejido.CeldaNube{Hay: true, R: c.R, G: c.G, B: c.B}
				}
			}
		}
	}
	blanco := tejido.CeldaNube{Hay: true, R: 255, G: 255, B: 255}
	// the connector: a straight stroke of particles
	fila := (L - 1 - 23) * k
	for x := 21 * k; x < n.W; x++ {
		n.Celdas[fila*n.W+x] = blanco
	}
	// the core: a ring of particles, radius 1.5 junctions, around (20.5, 23.5)
	cx, cy := 20.5*float64(k)+float64(k)/2, float64(L-1-23)*float64(k)
	for a := 0.0; a < 2*math.Pi; a += 0.01 {
		px := int(math.Round(cx + 1.5*float64(k)*math.Cos(a)))
		py := int(math.Round(cy + 1.5*float64(k)*math.Sin(a)))
		if px >= 0 && py >= 0 && px < n.W && py < n.H {
			n.Celdas[py*n.W+px] = blanco
		}
	}
	// bones, in drawing units (1 tall, X centred, Y down)
	u := func(px, py float64) (float64, float64) {
		return (px + 0.5 - float64(n.W)/2) / float64(n.H), (py + 0.5) / float64(n.H)
	}
	ox, oy := u(cx, cy)
	n.Huesos = append(n.Huesos, tejido.HuesoNube{Madre: -1, Ax: ox, Ay: oy, Bx: ox + 0.01, By: oy})
	for j := 0; j < 6; j++ {
		a := float64(j) * math.Pi / 3
		n.Huesos = append(n.Huesos, tejido.HuesoNube{Madre: 0, Ax: ox, Ay: oy,
			Bx: ox + 0.45*math.Cos(a), By: oy - 0.45*math.Sin(a)})
	}
	return n
}
