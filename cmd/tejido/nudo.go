package main

import (
	"fmt"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

// pisoNudo runs floor 7: the knot (local dimension around compressed links)
// and the membrane (a shell of folds that sends mass to another plane).
func pisoNudo() {
	fmt.Println("\n== 7. EL NUDO Y LA MEMBRANA ==")
	base := tejido.Toro(21, 3)
	c := tejido.Centro(base)
	n := base.N()

	fmt.Println("  el nudo: 300 enlaces apretados en una bola de radio 3; dimension local [3,8] segun la distancia al centro")
	sitio := func(dx int) int { return c + dx }
	for _, puentes := range []int{0, 100, 300, 600} {
		g := tejido.Nudo(base, c, 3, puentes, 11)
		fmt.Printf("    %3d enlaces:", puentes)
		for _, d := range []int{0, 2, 4, 6, 10} {
			fmt.Printf("  d=%d %.2f", d, tejido.DimLocal(g, sitio(d), 3, 8))
		}
		fmt.Println()
	}

	fmt.Println("  la membrana: caminante nacido a distancia 9, cascara de pliegues a la capa B en radio 6")
	sin := tejido.OrganismoVenn(base, tejido.PalabraVenn{})
	con := tejido.Membrana(base, 6)
	desp := tejido.OrganismoVenn(base, tejido.PalabraVenn{Regiones: tejido.VennComunes, Criterio: tejido.CritDisperso, Cantidad: 146})
	src := c + 9
	fmt.Println("    pasos   adentro sin membrana   adentro con membrana   en la capa B   | control: 146 pliegues dispersos, adentro / en B")
	for _, T := range []int{20, 40, 60, 100, 200} {
		ds, _, _ := tejido.Reparto(sin, n, src, 6, T)
		dc, bc, tot := tejido.Reparto(con, n, src, 6, T)
		dd, bd, _ := tejido.Reparto(desp, n, src, 6, T)
		fmt.Printf("    %4d    %.4e             %.4e             %.4e     |  %.4e / %.4e   (masa total %.12f)\n", T, ds, dc, bc, dd, bd, tot)
	}
}
