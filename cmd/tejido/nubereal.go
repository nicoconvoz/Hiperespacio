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

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

// pisoNubeReal renders the REAL cloud: the tracers themselves, carried by the
// circuit's energy flux (tejido.Trazadores). Every particle is drawn with the
// pure colour of the wire it is on (the clock wheel 1-2-4-8-7-5; grey for the
// prison wires, which stay empty). Nothing mixes colours by formula: white
// appears only where particles of many colours are seen together, as light
// does. Each particle keeps a fixed Gaussian offset around its junction so the
// cloud has no grid. The same tracers, at t = 72 and t = 450, are written as
// Gotching clouds (each fine cell takes the mean colour of the tracers in it).
func pisoNubeReal() {
	fmt.Println("\n== 10c. LA NUBE REAL: el circuito y las particulas, una sola cosa ==")
	const L, dt, N, px = 48, 0.125, 60000, 8
	c := tejido.NuevoCircuito(L, 20, 23)
	tr := tejido.NuevosTrazadores(c.Pulso(8, 23, 1, 1.5), N, 11)
	rnd := rand.New(rand.NewSource(5))
	ox := make([]float64, N)
	oy := make([]float64, N)
	for k := range ox {
		ox[k], oy[k] = 0.5+0.6*rnd.NormFloat64(), 0.5+0.6*rnd.NormFloat64()
	}
	colorHilo := make([][3]float64, 9)
	for r := 0; r < 9; r++ {
		h, ok := colorCara(r)
		sat := 0.95
		if !ok {
			sat = 0
		}
		cc := rgbHSL(h, sat, 0.55)
		colorHilo[r] = [3]float64{float64(cc.R) / 255, float64(cc.G) / 255, float64(cc.B) / 255}
	}
	W := L * px
	var cuadros []*image.Paletted
	var demoras []int
	fijos := map[int]string{72: "docs/nube-real-t072.png", 450: "docs/nube-real-t450.png"}
	nubes := map[int]string{72: "docs/nubes/nube-real-t072.nube", 450: "docs/nubes/nube-real-t450.nube"}
	paso := 0
	for t := 0; t <= 474; t += 6 {
		for float64(paso)*dt < float64(t) {
			tr.Paso(dt)
			paso++
		}
		acc := make([][3]float64, W*W)
		for k, nodo := range tr.Nodo {
			site, r := int(nodo)/9, int(nodo)%9
			x := (float64(site%L) + ox[k]) * px
			y := (float64(L-1-site/L) + oy[k]) * px
			cx, cy := int(x), int(y)
			for dy := -1; dy <= 1; dy++ {
				for dx := -1; dx <= 1; dx++ {
					qx, qy := cx+dx, cy+dy
					if qx < 0 || qy < 0 || qx >= W || qy >= W {
						continue
					}
					w := math.Exp(-float64(dx*dx+dy*dy) / 1.2)
					a := &acc[qy*W+qx]
					for j := 0; j < 3; j++ {
						a[j] += 0.55 * w * colorHilo[r][j]
					}
				}
			}
		}
		img := image.NewRGBA(image.Rect(0, 0, W, W))
		for i, a := range acc {
			for j := 0; j < 3; j++ {
				img.Pix[4*i+j] = uint8(255 * (1 - math.Exp(-a[j])))
			}
			img.Pix[4*i+3] = 255
		}
		if nombre, ok := fijos[t]; ok {
			f, _ := os.Create(nombre)
			png.Encode(f, img)
			f.Close()
		}
		if nombre, ok := nubes[t]; ok {
			n := nubeDeTrazadores(tr.Nodo, ox, oy, L, 4, colorHilo)
			os.WriteFile(nombre, n.Bytes(), 0o644)
			fmt.Printf("  nube: %s (%dx%d celdas)\n", nombre, n.W, n.H)
		}
		pal := image.NewPaletted(img.Bounds(), palette.Plan9)
		draw.FloydSteinberg.Draw(pal, img.Bounds(), img, image.Point{})
		cuadros = append(cuadros, pal)
		demoras = append(demoras, 16) // lento, para que no destelle: janax/destellos.py
	}
	demoras[len(demoras)-1] = 400
	if f, err := os.Create("docs/nube-real.gif"); err == nil {
		gif.EncodeAll(f, &gif.GIF{Image: cuadros, Delay: demoras})
		f.Close()
	}
	fh := tr.PorHilo()
	fmt.Printf("  nube real: docs/nube-real.gif (%d trazadores, %d cuadros); al final, fraccion por cara:", N, len(cuadros))
	for _, r := range ordenReloj {
		fmt.Printf(" %d:%.3f", r, fh[r])
	}
	fmt.Printf("  | distancia a la energia %.3f\n", tr.DistanciaAEnergia())
}

// nubeDeTrazadores writes the tracers as a Gotching cloud: a fine grid of k
// cells per junction; every cell holding tracers becomes one particle with
// their mean colour. Bones as in nubeDeCampo: a root at the core and six arms.
func nubeDeTrazadores(nodos []int32, ox, oy []float64, L, k int, colorHilo [][3]float64) *tejido.NubeVortice {
	n := &tejido.NubeVortice{W: L * k, H: L * k}
	n.Celdas = make([]tejido.CeldaNube, n.W*n.H)
	suma := make([][4]float64, n.W*n.H)
	for q, nodo := range nodos {
		site, r := int(nodo)/9, int(nodo)%9
		x := int(math.Floor((float64(site%L) + ox[q]) * float64(k)))
		y := int(math.Floor((float64(L-1-site/L) + oy[q]) * float64(k)))
		if x < 0 || y < 0 || x >= n.W || y >= n.H {
			continue
		}
		a := &suma[y*n.W+x]
		a[0] += colorHilo[r][0]
		a[1] += colorHilo[r][1]
		a[2] += colorHilo[r][2]
		a[3]++
	}
	for i, a := range suma {
		if a[3] == 0 {
			continue
		}
		n.Celdas[i] = tejido.CeldaNube{Hay: true,
			R: uint8(255 * a[0] / a[3]), G: uint8(255 * a[1] / a[3]), B: uint8(255 * a[2] / a[3])}
	}
	cx, cy := 20.5*float64(k)+float64(k)/2, float64(L-1-23)*float64(k)
	u := func(px, py float64) (float64, float64) {
		return (px + 0.5 - float64(n.W)/2) / float64(n.H), (py + 0.5) / float64(n.H)
	}
	o1, o2 := u(cx, cy)
	n.Huesos = append(n.Huesos, tejido.HuesoNube{Madre: -1, Ax: o1, Ay: o2, Bx: o1 + 0.01, By: o2})
	for j := 0; j < 6; j++ {
		a := float64(j) * math.Pi / 3
		n.Huesos = append(n.Huesos, tejido.HuesoNube{Madre: 0, Ax: o1, Ay: o2, Bx: o1 + 0.45*math.Cos(a), By: o2 - 0.45*math.Sin(a)})
	}
	return n
}
