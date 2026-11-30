package main

import (
	"fmt"
	"os"
	"strings"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

// pisoMurcielago runs floor 6: the bat maps the hidden folds of an organism
// by echo alone, prints what it saw and draws the plate.
func pisoMurcielago() {
	fmt.Println("\n== 6. EL MURCIELAGO: ecolocalizacion de los pliegues escondidos ==")
	const L = 15
	base := tejido.Toro(L, 3)
	w := tejido.PalabraVenn{Regiones: tejido.VennComunes, Criterio: tejido.CritDisperso, Cantidad: 12}
	con := tejido.OrganismoVenn(base, w)
	verdad := tejido.PlieguesVenn(base, w)

	uno := tejido.Ecolocar(base, con, 7)
	fmt.Printf("  desde una sola altura (z=7): %d de %d pliegues, %s\n", aciertos(uno.Pliegues, verdad), len(verdad), falsos(uno.Pliegues, verdad))
	vuelo := tejido.Volar(base, con, []int{2, 7, 12})
	fmt.Printf("  volando a tres alturas (z=2,7,12): %d de %d pliegues, %s, %d ecos de %d lugares\n",
		aciertos(vuelo.Pliegues, verdad), len(verdad), falsos(vuelo.Pliegues, verdad), vuelo.Escuchas, base.N())

	fmt.Println("  lo que oye desde z=7 (distancia al pliegue mas cercano; * = pie de un pliegue):")
	pies := map[int]bool{}
	for _, k := range verdad {
		pies[k%(L*L)] = true
	}
	for y := 0; y < L; y++ {
		var b strings.Builder
		b.WriteString("    ")
		for x := 0; x < L; x++ {
			v := uno.D[x+L*y]
			c := "."
			if v < 10 {
				c = fmt.Sprint(v)
			}
			if pies[x+L*y] {
				c = "*"
			}
			b.WriteString(c + " ")
		}
		fmt.Println(b.String())
	}

	if err := os.WriteFile("docs/mapa-murcielago.svg", []byte(lamina(vuelo, verdad, L)), 0o644); err == nil {
		fmt.Println("  lamina: docs/mapa-murcielago.svg")
	}
}

func aciertos(got, verdad []int) int {
	v := map[int]bool{}
	for _, k := range verdad {
		v[k] = true
	}
	n := 0
	for _, k := range got {
		if v[k] {
			n++
		}
	}
	return n
}

func falsos(got, verdad []int) string {
	f := len(got) - aciertos(got, verdad)
	if f == 0 {
		return "cero falsos"
	}
	return fmt.Sprintf("%d falsos", f)
}

// lamina draws the three listened slices as heat maps of the echo distance,
// with every true fold as a ring at its column (labelled with its height)
// and every fold the bat located as a filled dot.
func lamina(m tejido.Mapa, verdad []int, L int) string {
	const celda, margen, sep = 22.0, 60.0, 50.0
	ancho := margen*2 + float64(len(m.Vistas))*(float64(L)*celda) + float64(len(m.Vistas)-1)*sep
	alto := margen*2 + float64(L)*celda + 90
	var b strings.Builder
	fmt.Fprintf(&b, `<svg xmlns="http://www.w3.org/2000/svg" width="%.0f" height="%.0f" viewBox="0 0 %.0f %.0f">
<rect width="100%%" height="100%%" fill="#0b1526"/>
<text x="%.0f" y="34" font-size="22" text-anchor="middle" font-family="Georgia" fill="#dce8f7">El murcielago en el organismo: el mapa de los pliegues, oido por eco</text>
<text x="%.0f" y="58" font-size="13" text-anchor="middle" font-family="Georgia" fill="#8fa8c7">cada celda: distancia al pliegue mas cercano medida por el primer eco (t = 2 max(d,1)) · anillo = pliegue real · punto = pliegue hallado</text>
`, ancho, alto, ancho, alto, ancho/2, ancho/2)
	encontrado := map[int]bool{}
	for _, k := range m.Pliegues {
		encontrado[k] = true
	}
	for i, v := range m.Vistas {
		ox := margen + float64(i)*(float64(L)*celda+sep)
		oy := margen + 30
		fmt.Fprintf(&b, `<text x="%.0f" y="%.0f" font-size="15" text-anchor="middle" font-family="Georgia" fill="#ffd166">escucha desde z = %d</text>
`, ox+float64(L)*celda/2, oy-10, v.Corte)
		for y := 0; y < L; y++ {
			for x := 0; x < L; x++ {
				d := v.D[x+L*y]
				f := 1 - float64(min(d, 12))/12
				fmt.Fprintf(&b, `<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="rgb(%d,%d,%d)"/>
`, ox+float64(x)*celda, oy+float64(y)*celda, celda-1, celda-1,
					int(20+200*f*f), int(40+120*f), int(90+60*(1-f)))
			}
		}
		for _, k := range verdad {
			x, y, z := k%L, (k/L)%L, k/(L*L)
			h := z - v.Corte
			if h > L/2 {
				h -= L
			}
			if h < -L/2 {
				h += L
			}
			cx, cy := ox+float64(x)*celda+celda/2, oy+float64(y)*celda+celda/2
			fmt.Fprintf(&b, `<circle cx="%.1f" cy="%.1f" r="8" fill="none" stroke="#dce8f7" stroke-width="1.5"/>
<text x="%.1f" y="%.1f" font-size="9" font-family="Consolas" fill="#dce8f7">%+d</text>
`, cx, cy, cx+9, cy-7, h)
			if encontrado[k] && abs(h) <= 2 {
				fmt.Fprintf(&b, `<circle cx="%.1f" cy="%.1f" r="4" fill="#ff5d73"/>
`, cx, cy)
			}
		}
	}
	fmt.Fprintf(&b, `<text x="%.0f" y="%.0f" font-size="13" text-anchor="middle" font-family="Georgia" fill="#8fa8c7">desde una sola altura, un pliegue lejano queda eclipsado por otro mas cercano en su columna · volando a tres alturas el murcielago los oye a todos</text>
</svg>
`, ancho/2, alto-24)
	return b.String()
}

func abs(x int) int {
	if x < 0 {
		return -x
	}
	return x
}
