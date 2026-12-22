// Command aurea goes down the ladder of the golden word (tejido/aurea.go) and
// checks, against places drawn by lot, the two scattered controls already
// published: the membrane (floor 7) and the 30 bridges.
package main

import (
	"fmt"
	"math/big"
	"math/rand"
	"sort"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

func main() {
	escalera()
	membrana()
	puentes()
}

func escalera() {
	fmt.Println("LA ESCALERA: distancia del escalon n, exacta, y su cociente con la del siguiente")
	fmt.Println("  escalon   cifras del salto   profundidad      cociente")
	a, b := big.NewInt(1), big.NewInt(1)
	n := 2
	for _, meta := range []int{10, 20, 21, 25, 100, 1000, 10000, 100000} {
		for ; n < meta; n++ {
			a.Add(a, b)
			a, b = b, a
		}
		d := tejido.DistanciaAurea(b, 200)
		e := tejido.DistanciaAurea(new(big.Int).Add(a, b), 200)
		fmt.Printf("  %7d   %16d   %-14s   %s", n, len(b.String()), d.Text('e', 4), new(big.Float).SetPrec(200).Quo(e, d).Text('f', 40))
		if b.BitLen() < 31 { // the 32-bit word at the same step
			p := uint32(b.Int64() * 2654435761)
			fmt.Printf("   palabra de 32 bits: %.4e", float64(min(p, -p))/(1<<32))
		}
		fmt.Println()
	}
}

func membrana() {
	const L, R, cant, sorteos = 21, 6, 146, 200
	base := tejido.Toro(L, 3)
	n, src := base.N(), tejido.Centro(base)+9
	w := func(crit int) []int {
		return tejido.PlieguesVenn(base, tejido.PalabraVenn{Regiones: tejido.VennComunes, Criterio: crit, Cantidad: cant})
	}
	rnd := rand.New(rand.NewSource(146))
	sitios := [][]int{w(tejido.CritDisperso), w(tejido.CritAureo)}
	for i := 0; i < sorteos; i++ {
		sitios = append(sitios, rnd.Perm(n)[:cant])
	}
	fmt.Println("\nEL CONTROL DE LA MEMBRANA: 146 pliegues dispersos en el cuerpo de 21, contra 200 sorteos")
	fmt.Println("  pasos   que        palabra vieja   aurea        sorteo: mitad [2,5 % a 97,5 %]")
	for _, T := range []int{20, 40, 60, 100, 200} {
		var dentro, enB []float64
		for _, s := range sitios {
			d, b, _ := tejido.Reparto(tejido.OrganismoConPliegues(base, s), n, src, R, T)
			dentro, enB = append(dentro, d), append(enB, b)
		}
		for i, v := range [][]float64{dentro, enB} {
			z := append([]float64(nil), v[2:]...)
			sort.Float64s(z)
			fmt.Printf("  %4d    %-8s   %.4e      %.4e   %.4e [%.4e a %.4e]\n", T, []string{"adentro", "en B"}[i], v[0], v[1], z[sorteos/2], z[5], z[194])
		}
	}
}

// puentes checks the 30 scattered bridges of the body of 15: the word always
// takes the place 0, which is where the far walker is born.
func puentes() {
	const L, cant, sorteos, T = 15, 30, 1000, 10
	base := tejido.Toro(L, 3)
	n := base.N()
	pal := tejido.PlieguesVenn(base, tejido.PalabraVenn{Regiones: tejido.VennComunes, Criterio: tejido.CritDisperso, Cantidad: cant})
	rnd := rand.New(rand.NewSource(30))
	azar := make([][]int, sorteos)
	for i := range azar {
		azar[i] = rnd.Perm(n)[:cant]
	}
	fmt.Printf("\nLOS 30 PUENTES, cuerpo de 15, fuga en %d pasos; primer lugar de la palabra: %d\n", T, pal[0])
	fuga := func(s []int, src int) float64 {
		return tejido.FugaACapa(tejido.OrganismoConPliegues(base, s), n, src, T)
	}
	for _, src := range []int{tejido.Centro(base), 0} {
		var z []float64
		for _, s := range azar {
			z = append(z, fuga(s, src))
		}
		sort.Float64s(z)
		fmt.Printf("  nacido en %4d: palabra %.3f   sorteo: mitad %.3f [%.3f a %.3f]\n", src, fuga(pal, src), z[sorteos/2], z[25], z[974])
	}
	todos := 0.0
	for src := 0; src < n; src++ {
		todos += fuga(pal, src) / float64(n)
	}
	fmt.Printf("  palabra, media de todos los nacimientos: %.3f\n", todos)
}
