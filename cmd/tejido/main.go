// Command tejido weaves the captain's flash - "join dimension-0 points in
// series and parallel" - on three floors, each measured:
//
//  1. THE BASEMENT (F1): parallel adds counts, series multiplies them. Points
//     alone never weave dimension; a thread (the line, count q) is needed.
//  2. THE FABRIC THAT EXISTS: E x E over every good island p <= 3000. The
//     crossing matrix of fibres, diagonal and Frobenius graph has exactly one
//     positive direction (Hodge index), and Hasse follows.
//  3. THE SHADOW OF THE MISSING FABRIC: Weil's positivity form for zeta, built
//     from the primes alone on Gaussian bumps, judged against known zeros,
//     with two controls - an escaped quartet and Cramer decoy primes.
//
// Reproduce: go run ./cmd/tejido      (one floor: go run ./cmd/tejido -piso 8)
package main

import (
	"flag"
	"fmt"
	"math"
	"math/cmplx"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

var ceros = []float64{
	14.134725142, 21.022039639, 25.010857580, 30.424876126, 32.935061588,
	37.586178159, 40.918719012, 43.327073281, 48.005150881, 49.773832478,
	52.970321478, 56.446247697, 59.347044003, 60.831778525, 65.112544048,
	67.079810529, 69.546401711, 72.067157674, 75.704690699, 77.144840069,
}

func main() {
	piso := flag.Int("piso", 0, "corre solo ese piso (6 a 11); 0 = todo el edificio")
	flag.Parse()
	switch *piso {
	case 6:
		pisoMurcielago()
		return
	case 7:
		pisoNudo()
		return
	case 8:
		pisoVortice()
		return
	case 9:
		pisoCircuito()
		return
	case 10:
		pisoPlaca()
		return
	case 11:
		pisoBrujula()
		return
	}
	fmt.Println("== 1. EL SOTANO: serie y paralelo sobre F1 ==")
	x := tejido.Punto()
	for i := 0; i < 20; i++ {
		x = tejido.Serie(tejido.Paralelo(x, tejido.Punto()), tejido.Paralelo(tejido.Punto(), tejido.Punto()))
	}
	fmt.Printf("veinte tejidos de puntos: %.0f puntos, dimension %d\n", x.Contar(1), x.Dimension())
	fmt.Printf("con un hilo (la recta):   dimension %d\n", tejido.Serie(x, tejido.Recta()).Dimension())
	fmt.Printf("[5]_q! en q=4, 2, 1:      %.0f  %.0f  %.0f\n",
		tejido.FactorialQ(5).Contar(4), tejido.FactorialQ(5).Contar(2), tejido.FactorialQ(5).Contar(1))

	fmt.Println("\n== 2. LA TELA QUE EXISTE: E x E ==")
	islas, uno, peor := 0, 0, 0.0
	for _, p := range tejido.PrimosBuenos(3000) {
		islas++
		ev := tejido.Autovalores(tejido.Gram(p))
		pos := 0
		for _, e := range ev {
			if e > 1e-9 {
				pos++
			}
		}
		if pos == 1 {
			uno++
		}
		a := float64(p + 1 - tejido.PuntosCurva(p))
		peor = math.Max(peor, a*a/(4*float64(p)))
	}
	fmt.Printf("islas %d, con una sola direccion positiva: %d\n", islas, uno)
	fmt.Printf("la isla mas tensa usa a^2/4p = %.4f de la tela (Hasse: < 1)\n", peor)

	fmt.Println("\n== 3. LA SOMBRA DE LA TELA PARA Z: la forma de Weil ==")
	w := tejido.NuevaWeil(200000)
	peorDif := 0.0
	for _, c := range []float64{14.13, 21, 25, 30.42, 40, 50} {
		b := []float64{c}
		pr := w.Gram(b, 1)[0][0]
		ce := tejido.GramCeros(b, 1, ceros)[0][0]
		peorDif = math.Max(peorDif, math.Abs(pr-ce))
		fmt.Printf("  bump en %6.2f: primos %.9f  ceros %.9f\n", c, pr, ce)
	}
	fmt.Printf("juez del instrumento: peor diferencia %.1e\n", peorDif)

	b := tejido.Centros(10, 50, 41)
	gp, gc := w.Gram(b, 1), tejido.GramCeros(b, 1, ceros)
	ruido := 0.0
	for i := range gp {
		for j := range gp {
			ruido = math.Max(ruido, math.Abs(gp[i][j]-gc[i][j]))
		}
	}
	fmt.Printf("41 campanas cada 1.0 en [10, 50]; ruido del instrumento %.1e\n", ruido)
	evP := tejido.AutovaloresN(gp)
	evC := tejido.AutovaloresN(tejido.GramCeros(b, 1, ceros))
	fmt.Printf("forma desde los PRIMOS: menor autovalor %+.3e, mayor %+.3e\n", evP[0], evP[len(evP)-1])
	fmt.Printf("forma desde los CEROS:  menor autovalor %+.3e, mayor %+.3e\n", evC[0], evC[len(evC)-1])
	evF := tejido.AutovaloresN(tejido.GramCerosConFuga(b, 1, ceros, 0.4, 30))
	fmt.Printf("control 1, un cuarteto fugado (0.5+-0.4, altura 30): menor %+.3e\n", evF[0])

	negs, peorC := 0, 0.0
	for semilla := int64(1); semilla <= 20; semilla++ {
		d := tejido.NuevaWeilCramer(200000, semilla)
		ev := tejido.AutovaloresN(d.Gram(b, 1))[0]
		peorC = math.Min(peorC, ev)
		if ev < -1000*ruido {
			negs++
		}
	}
	fmt.Printf("control 2, primos falsos de Cramer: %d de 20 sorteos rompen la positividad (peor %+.3e)\n", negs, peorC)

	fmt.Println("\n== 4. LA CADENA: la cuadrica camino x1x2 + x2x3 + ... (serie) contra la estrella (paralelo) ==")
	const q = 101
	fmt.Println("  k   |S| camino / p^k    |S| estrella / p^k")
	for k := 2; k <= 9; k++ {
		pk := math.Pow(q, float64(k))
		fmt.Printf("  %d   %.3e           %.3e\n", k,
			cmplx.Abs(tejido.SumaCadena(q, k, 1))/pk, cmplx.Abs(tejido.SumaEstrella(q, k, 1))/pk)
	}
	fmt.Println("signo solo (k par, p=31): p*N = p^k + eps*(p-1)*p^(k/2)")
	for k := 2; k <= 8; k += 2 {
		n := tejido.ContarCerosCaja(31, k, 31)
		eps := (31*float64(n) - math.Pow(31, float64(k))) / (30 * math.Pow(31, float64(k)/2))
		fmt.Printf("  k=%d  eps=%+.9f\n", k, eps)
	}
	const pg = 1009
	fmt.Printf("cajas de lado L sobre p=%d (raiz de p = %.1f): error relativo |pN/L^k - 1|\n", pg, math.Sqrt(pg))
	fmt.Println("  L \\ k      3          4          5          6          7")
	for _, L := range []int{16, 32, 64, 128} {
		fmt.Printf("  %-5d", L)
		for k := 3; k <= 7; k++ {
			n := tejido.ContarCerosCaja(pg, k, L)
			fmt.Printf("  %.2e", math.Abs(pg*float64(n)/math.Pow(float64(L), float64(k))-1))
		}
		fmt.Println()
	}
	fmt.Print("umbral de la cota, exponente de p: ")
	for _, k := range []int{3, 5, 10, 100, 1000} {
		fmt.Printf("k=%d: %.4f  ", k, tejido.ExponenteUmbral(k))
	}
	fmt.Println()

	fmt.Println("\n== 5. EL ORGANISMO: la dimension medida por un caminante ==")
	for _, c := range []struct{ L, d int }{{2001, 1}, {201, 2}, {41, 3}} {
		g := tejido.Toro(c.L, c.d)
		fmt.Printf("  toro de dimension %d: medida %.3f\n", c.d, tejido.DimEspectral(tejido.Calor(g, 0, 200), g.N(), 100, 200))
	}
	kk := tejido.Producto(tejido.Toro(41, 3), tejido.Toro(6, 1))
	pk := tejido.Calor(kk, 0, 300)
	fmt.Print("  cubo con un anillo de 6 capas en cada lugar, dimension segun la escala:\n   ")
	for _, v := range [][2]int{{2, 4}, {4, 10}, {10, 20}, {20, 40}, {40, 80}, {80, 150}, {150, 300}} {
		fmt.Printf(" [%d,%d]: %.2f", v[0], v[1], tejido.DimEspectral(pk, kk.N(), v[0], v[1]))
	}
	fmt.Println()
	base := tejido.Toro(31, 3)
	n := base.N()
	fmt.Print("  puentes al azar sobre un cubo de 31, dimension en [20,40]:")
	for _, b := range []int{0, n / 40, n / 20, n / 10, n / 5, n} {
		fmt.Printf("  %d: %.2f", b, tejido.DimEspectralMedia(tejido.ConPuentes(base, b, 7), 20, 40, 8, 3))
	}
	fmt.Println()
	b15 := tejido.Toro(15, 3)
	sin := tejido.OrganismoVenn(b15, tejido.PalabraVenn{Regiones: tejido.VennSoloA | tejido.VennSoloB})
	fmt.Printf("  palabra Venn sin la region comun: fuga a la otra capa en 50 pasos = %v\n", tejido.FugaACapa(sin, b15.N(), 0, 50))
	cerca := tejido.OrganismoVenn(b15, tejido.PalabraVenn{Regiones: tejido.VennComunes, Criterio: tejido.CritCercania, Cantidad: 30})
	disp := tejido.OrganismoVenn(b15, tejido.PalabraVenn{Regiones: tejido.VennComunes, Criterio: tejido.CritDisperso, Cantidad: 30})
	c := tejido.Centro(b15)
	fmt.Println("  30 puentes, fuga a la otra capa en 10 pasos:   desde el centro    desde lejos")
	fmt.Printf("    criterio cercania al centro              %.3e         %.3e\n", tejido.FugaACapa(cerca, b15.N(), c, 10), tejido.FugaACapa(cerca, b15.N(), 0, 10))
	fmt.Printf("    criterio disperso                        %.3e         %.3e\n", tejido.FugaACapa(disp, b15.N(), c, 10), tejido.FugaACapa(disp, b15.N(), 0, 10))
	pisoMurcielago()
	pisoNudo()
	pisoVortice()
	pisoCircuito()
	pisoPlaca()
	pisoBrujula()
}
