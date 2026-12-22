package main

import (
	"fmt"
	"math"
	"os"
	"strings"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

// notaHoja gives each of the 9 sheets a note. The ring keeps the notes of
// sonido.go (1 C4, 2 D4, 4 E4, 8 G4, 7 A4, 5 C5); the prison sheets 3, 6, 9
// get the three notes left out of that scale (F4, B3, B4). Taste, not data.
var notaHoja = map[int]float64{1: 261.63, 2: 293.66, 4: 329.63, 8: 392.00, 7: 440.00, 5: 523.25,
	3: 349.23, 6: 246.94, 0: 493.88}

func nombreHoja(r int) int {
	if r == 0 {
		return 9
	}
	return r
}

// pisoBrujula runs floor 11: the hyperspace compass. For every sheet it prints
// the shortest melody from sheet 1, the sheets the melody passes through, and
// writes one song per destination and the compass rose.
func pisoBrujula() {
	fmt.Println("\n== 11. LA BRUJULA HIPERESPACIAL: la melodia que lleva a cada hoja ==")
	b := tejido.NuevaBrujula(21, 5, 13, 10)
	fmt.Printf("  el orden importa: A y despues B lleva el 1 al %d; B y despues A, al %d\n", b.Tocar(1, "AB"), b.Tocar(1, "BA"))
	fmt.Printf("  hojas alcanzables desde el 1: solo con el Siete %v; solo con B %v; con los dos vortices %v; movimientos del grupo: %d\n",
		nombres(b.Alcanzables(1, "A")), nombres(b.Alcanzables(1, "B")), nombres(b.Alcanzables(1, "AB")), b.TamanoGrupo())
	fmt.Println("  destino   melodia   camino por las hojas")
	var muestras []float64
	const tasa = 22050
	for meta := 1; meta <= 9; meta++ {
		m := meta % 9
		w := b.Rumbo(1, m)
		camino := []int{1}
		r := 1
		for i := 0; i < len(w); i++ {
			r = b.Tocar(r, w[i:i+1])
			camino = append(camino, r)
		}
		etiqueta := w
		if etiqueta == "" {
			etiqueta = "(ya estas)"
		}
		fmt.Printf("    %d       %-9s %v\n", meta, etiqueta, nombres(camino))
		for _, h := range camino {
			muestras = append(muestras, nota(notaHoja[h], 0.32, tasa)...)
		}
		muestras = append(muestras, make([]float64, tasa/3)...)
	}
	escribirWAV("docs/sonido-brujula.wav", muestras, tasa)
	os.WriteFile("docs/brujula.svg", []byte(rosaBrujula(b)), 0o644)
	fmt.Println("  cancion de cada destino: docs/sonido-brujula.wav · rosa de los vientos: docs/brujula.svg")
}

func nombres(rs []int) []int {
	out := make([]int, len(rs))
	for i, r := range rs {
		out[i] = nombreHoja(r)
	}
	return out
}

// nota is a tone with a short attack and decay, so melodies are heard as notes.
func nota(f, seg float64, tasa int) []float64 {
	n := int(seg * float64(tasa))
	x := make([]float64, n)
	for i := range x {
		t := float64(i) / float64(tasa)
		env := math.Min(1, t/0.01) * math.Exp(-3*t/seg)
		x[i] = env * (math.Sin(2*math.Pi*f*t) + 0.3*math.Sin(4*math.Pi*f*t))
	}
	return x
}

// rosaBrujula draws the 9 sheets on a circle and every move between them:
// A (the Seven, r -> 2r) and B (r -> r+1), with the ring coloured as the clock
// and the prison in grey.
func rosaBrujula(b *tejido.Brujula) string {
	const W, R = 720.0, 250.0
	cx, cy := W/2, W/2+20
	pos := func(r int) (float64, float64) {
		a := -math.Pi/2 + 2*math.Pi*float64(nombreHoja(r)-1)/9
		return cx + R*math.Cos(a), cy + R*math.Sin(a)
	}
	var s strings.Builder
	fmt.Fprintf(&s, `<svg xmlns="http://www.w3.org/2000/svg" width="%.0f" height="%.0f" viewBox="0 0 %.0f %.0f">
<rect width="100%%" height="100%%" fill="#0b1526"/>
<defs><marker id="pa" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#ffd166"/></marker>
<marker id="pb" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#7fb2ff"/></marker></defs>
<text x="%.0f" y="36" font-size="21" text-anchor="middle" font-family="Georgia" fill="#dce8f7">La brujula hiperespacial: las 9 hojas y los dos vortices</text>
<text x="%.0f" y="58" font-size="12.5" text-anchor="middle" font-family="Georgia" fill="#8fa8c7">flecha dorada: rodear el vortice A (el Siete, r a 2r) · flecha azul: rodear el vortice B (r a r+1) · gris: la carcel</text>
`, W, W+40, W, W+40, W/2, W/2)
	for r := 0; r < 9; r++ {
		x1, y1 := pos(r)
		for _, c := range []struct {
			l   string
			col string
			m   string
		}{{"A", "#ffd166", "pa"}, {"B", "#7fb2ff", "pb"}} {
			s2 := b.Tocar(r, c.l)
			if s2 == r {
				continue
			}
			x2, y2 := pos(s2)
			dx, dy := x2-x1, y2-y1
			d := math.Hypot(dx, dy)
			ux, uy := dx/d, dy/d
			fmt.Fprintf(&s, `<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2" opacity="0.75" marker-end="url(#%s)"/>
`, x1+26*ux, y1+26*uy, x2-30*ux, y2-30*uy, c.col, c.m)
		}
	}
	for r := 0; r < 9; r++ {
		x, y := pos(r)
		col := "#8a93a3"
		if h, ok := colorCara(r); ok {
			col = hsl(h, 0.85, 0.55)
		}
		fmt.Fprintf(&s, `<circle cx="%.1f" cy="%.1f" r="24" fill="%s"/><text x="%.1f" y="%.1f" font-size="20" text-anchor="middle" font-family="Georgia" fill="#0b1526">%d</text>
`, x, y, col, x, y+7, nombreHoja(r))
	}
	s.WriteString("</svg>\n")
	return s.String()
}
