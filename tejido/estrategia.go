package tejido

import "math/rand"

// THE FLIGHT PLAN (H11). Yui's review (H10) left a question open: from which
// heights should the bat listen when the map is unknown? Answering it takes
// thousands of maps, and the walker's ear costs about a second per slice. The
// echo law of floor 6 (first echo at exactly 2*max(d, 1)) gives the same
// distances in closed form; the tests check that both ears draw the same map.

// oidoReal hears with the walker: the first echo against the silent body.
func oidoReal(base, con *Red) func(s int) int {
	sin := OrganismoVenn(base, PalabraVenn{})
	T := 2 * (3*base.lado/2 + 1)
	return func(s int) int {
		t := PrimerEco(sin, con, s, T)
		if t == 0 {
			return 1 << 30
		}
		return t / 2
	}
}

// oidoLey hears with the law: max(hops to the nearest fold, 1) on the 3D torus.
func oidoLey(L int, pliegues []int) func(s int) int {
	eje := func(a, b int) int {
		d := a - b
		if d < 0 {
			d = -d
		}
		return min(d, L-d)
	}
	return func(s int) int {
		x, y, z := s%L, s/L%L, s/(L*L)
		cerca := 1 << 30
		for _, k := range pliegues {
			cerca = min(cerca, eje(x, k%L)+eje(y, k/L%L)+eje(z, k/(L*L)))
		}
		return max(cerca, 1)
	}
}

// EcolocarLey maps one slice of a body with the given folds by the echo law.
func EcolocarLey(L int, pliegues []int, corte int) Mapa {
	return trazar(L, corte, oidoLey(L, pliegues))
}

// OrganismoConPliegues is the two-layer organism with an explicit fold list.
func OrganismoConPliegues(base *Red, pliegues []int) *Red {
	r := OrganismoVenn(base, PalabraVenn{})
	for _, k := range pliegues {
		r.unir(k, base.N()+k)
	}
	return r
}

// PlieguesAlAzar draws cantidad distinct sites of an L-cube, uniformly.
func PlieguesAlAzar(L, cantidad int, rnd *rand.Rand) []int {
	return rnd.Perm(L * L * L)[:cantidad]
}
