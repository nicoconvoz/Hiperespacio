package tejido

// THE BAT (floor 6). The captain's bat of Diosyunalma (Finding 157) heard the
// primes in the echo of the zeta spectrum. This one flies inside the
// organism of floor 5 and maps its hidden folds by echo alone.
//
// The click is a lazy walker born at the bat. The bat compares what returns
// in the folded organism with its own silence (the same body without folds).
// Because the walker moves one hop per step and a fold alters the walk where
// mass leaves the folded site (at its neighbours), the first nonzero echo
// arrives at exactly t = 2*max(d, 1), d = hops to the nearest fold.
//
// The map: listen from every site of one slice. Each fold k at height h above
// or below the slice draws a cone D(s) = max(dist, 1) whose foot is the
// column of k. The shape of the foot tells the height:
//
//	minimum D = h >= 2    fold at height h: one extra echo from one step up
//	                      decides up or down (D' = h-1 there if the fold is up)
//	single D = 1          fold right above or below: one extra echo decides
//	cross of five D = 1   fold inside the slice, at the centre of the cross

// PrimerEco is the first step at which the return probability of a walker
// born at src differs between sin (silence) and con (folded); 0 if none
// within T steps. The comparison is exact: before the echo arrives both
// computations perform the same floating-point operations.
func PrimerEco(sin, con *Red, src, T int) int {
	ps, pc := Calor(sin, src, T), Calor(con, src, T)
	for t := 1; t <= T; t++ {
		if ps[t] != pc[t] {
			return t
		}
	}
	return 0
}

// Mapa is what the bat saw: the measured distance field over the slice and
// the folds it located.
type Mapa struct {
	Lado, Corte int
	D           []int  // D[x + L*y] = max(distance to nearest fold, 1)
	Pliegues    []int  // located folds, as base-site indices
	Escuchas    int    // echoes spent
	Vistas      []Mapa // the slices a flying bat listened from
}

// Ecolocar maps the folds of con (an OrganismoVenn over base, a 3D torus)
// listening only from the slice z = corte, plus one extra echo per foot.
func Ecolocar(base *Red, con *Red, corte int) Mapa {
	return trazar(base.lado, corte, oidoReal(base, con))
}

// trazar draws the map of one slice with any ear: oido(s) is the distance to
// the nearest fold heard at site s, max(d, 1). The walker's ear (oidoReal) and
// the exact law of the echo (oidoLey) share every decision below, so the fast
// instrument cannot drift from the real one.
// Both ears live in estrategia.go.
func trazar(L, corte int, oido func(s int) int) Mapa {
	sitio := func(x, y, z int) int {
		x, y, z = (x%L+L)%L, (y%L+L)%L, (z%L+L)%L
		return x + L*y + L*L*z
	}
	m := Mapa{Lado: L, Corte: corte, D: make([]int, L*L)}
	escuchar := func(s int) int { m.Escuchas++; return oido(s) }

	for y := 0; y < L; y++ {
		for x := 0; x < L; x++ {
			m.D[x+L*y] = escuchar(sitio(x, y, corte))
		}
	}
	d := func(x, y int) int { return m.D[(x%L+L)%L+L*((y%L+L)%L)] }
	for y := 0; y < L; y++ {
		for x := 0; x < L; x++ {
			v := d(x, y)
			vec := []int{d(x+1, y), d(x-1, y), d(x, y+1), d(x, y-1)}
			unos, menor := 0, true
			for _, w := range vec {
				if w == 1 {
					unos++
				}
				if w < v {
					menor = false
				}
			}
			switch {
			case v >= 2 && menor && vec[0] > v && vec[1] > v && vec[2] > v && vec[3] > v:
				arriba := sitio(x, y, corte+v)
				if escuchar(sitio(x, y, corte+1)) == v-1 {
					m.Pliegues = append(m.Pliegues, arriba)
				} else {
					m.Pliegues = append(m.Pliegues, sitio(x, y, corte-v))
				}
			case v == 1 && unos == 4:
				m.Pliegues = append(m.Pliegues, sitio(x, y, corte))
			case v == 1 && unos == 0:
				arriba := sitio(x, y, corte+1)
				if escuchar(sitio(x, y, corte-1)) == 2 {
					m.Pliegues = append(m.Pliegues, arriba)
				} else {
					m.Pliegues = append(m.Pliegues, sitio(x, y, corte-1))
				}
			}
		}
	}
	return m
}

// Volar listens from several slices and joins what each one saw. From one
// slice a fold can be eclipsed: in its column another fold sits nearer and the
// first echo only tells of the nearest. Flying to other heights uncovers it.
// Joining views adds no false fold as long as no single view adds one; the
// tests check both. The returned Mapa keeps every slice in Vistas.
func Volar(base *Red, con *Red, cortes []int) Mapa {
	visto := map[int]bool{}
	var total Mapa
	for _, c := range cortes {
		m := Ecolocar(base, con, c)
		total.Lado = m.Lado
		total.Escuchas += m.Escuchas
		total.Vistas = append(total.Vistas, m)
		for _, k := range m.Pliegues {
			if !visto[k] {
				visto[k] = true
				total.Pliegues = append(total.Pliegues, k)
			}
		}
	}
	return total
}
