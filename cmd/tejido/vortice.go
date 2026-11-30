package main

import (
	"fmt"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

// pisoVortice runs floor 8: the vortex of the Captain's Seven.
func pisoVortice() {
	fmt.Println("\n== 8. EL VORTICE DEL SIETE ==")
	v := tejido.NuevoVortice(15, 10, 7, 7)
	fmt.Println("  holonomia (una vuelta lleva el reloj de 1 a):")
	fmt.Printf("    alrededor del nucleo %d · del antivortice %d · de los dos %d · de ninguno %d\n",
		v.Holonomia(6, 6, 9, 9, 1), v.Holonomia(12, 5, 16, 10, 1), v.Holonomia(5, 5, 17, 10, 1), v.Holonomia(1, 1, 4, 4, 1))
	r := 1
	fmt.Print("    vueltas sucesivas alrededor del nucleo: 1")
	for i := 0; i < 6; i++ {
		r = v.Holonomia(6, 6, 9, 9, r)
		fmt.Printf(" -> %d", r)
	}
	fmt.Println("   (el reloj del Siete)")

	x, y, z := 3, 7, 7
	lazo := v.LazoMinimo(x, y)
	eco := v.Retorno(x, y, z, 1, lazo+6)
	fmt.Printf("  el murcielago en (%d,%d,%d), lazo mas corto alrededor de un vortice: %d pasos\n", x, y, z, lazo)
	fmt.Print("    masa que vuelve con el reloj corrido:")
	for t := lazo - 3; t <= lazo+6; t++ {
		fmt.Printf("  t=%d %.2e", t, eco[t])
	}
	fmt.Println()

	ex, ey, ez := 7, 2, 7
	d := v.DistanciaAlOjo(ex, ey, ez)
	an, ca, tot := v.Entrar(ex, ey, ez, 3, 200)
	fmt.Printf("  entrar desde la 3ra dimension: nacido en la carcel (3) a %d saltos del ojo\n", d)
	for _, t := range []int{d - 1, d, d + 1, 10, 20, 50, 100, 200} {
		fmt.Printf("    paso %3d: anillo %.4e  carcel %.4e  total %.12f\n", t, an[t], ca[t], tot[t])
	}

	fmt.Println("  la base decide cuantos vortices hay:")
	for _, b := range []int{4, 6, 8, 10, 12, 14, 16, 18, 20, 22} {
		w := tejido.NuevoVortice(15, b, 7, 7)
		fmt.Printf("    base %2d (reloj mod %2d): %d vortice(s)\n", b, b-1, w.Vortices())
	}
}
