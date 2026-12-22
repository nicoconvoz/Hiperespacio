package tejido

import "math"

// THE STRENGTH OF THE ECHO (H12). The first echo arrives at the same instant
// on a fold and beside it; how strong it is tells them apart (Yui). In two
// steps a lazy walker returns with probability
//
//	7056 * P2 = 2058 - 7m   site without fold, m folded neighbours of six
//	            2052 - 6m   site with a fold
//
// and the two rows meet only at m = 6 (2016): a doubtful site. Doubts are
// solved from both sides (the captain):
//
//	from the outside   a folded neighbour tells its own m; with its other five
//	                   neighbours known, the doubtful site is what is left
//	from the inside    a doubtful site has all its neighbours folded, so two
//	                   doubts that touch are two folds
//	where they do not meet   one four-step echo, which crosses the shell and
//	                   comes back; TestNoSurroundingFitsBothAnswers goes over
//	                   every possible surrounding, so any map of folds on a
//	                   torus of side 5 or more is recovered exactly

// Lados says from which sides the doubts are solved.
type Lados struct{ Afuera, Adentro bool }

// Vuelo is what the bat knows after flying with the intensity ear.
type Vuelo struct {
	Pliegues       []int
	Indeterminados []int // ambiguous sites no other reading could settle
	Ambiguos       int   // sites that read 2/7
	Escuchas       int
	Largas         int   // four-step echoes, only where both sides left a doubt
	Consultas      []int // sites heard, in order
}

// VolarPorIntensidad maps the folds of an L-cube from P2 alone, from both sides.
func VolarPorIntensidad(L int, oido func(s int) float64) Vuelo {
	return VolarLados(L, oido, nil, Lados{true, true})
}

// ecoLargo is what a doubtful site returns in four steps, in units of 1/86436
// over the value of an empty site with every second neighbour folded. a and b
// are the empty second neighbours, diagonal (two ways) and straight (one way).
func ecoLargo(pliegue bool, a, b int) int {
	if pliegue {
		return 288 + 6*(4*a+b)
	}
	return 7 * (4*a + b)
}

// decideLargo settles a doubtful site from its four-step echo and from vacios,
// the empties its six folded neighbours count around them (6-m each, added).
// An empty centre is counted six times, a diagonal twice, a straight one once.
func decideLargo(p4 float64, vacios int) (pliegue, seguro bool) {
	q4 := 16*p4 - 1 - 6.0/7
	const base = 1.0/49 + 12*(4.0/1764)*(6.0/7) + 6*(1.0/1764)*(6.0/7) + 6*(1.0/1764)*(6.0/7)
	y := (q4 - base) * 86436
	si, no := false, false
	for a := 0; a <= 12; a++ {
		for b := 0; b <= 6; b++ {
			if 2*a+b == vacios && math.Abs(y-float64(ecoLargo(true, a, b))) < 1e-3 {
				si = true
			}
			if 2*a+b+6 == vacios && math.Abs(y-float64(ecoLargo(false, a, b))) < 1e-3 {
				no = true
			}
		}
	}
	return si, si != no
}

// VolarCompleto adds the long ear (P4), used only where the two sides, from
// the outside and from the inside, could not meet.
func VolarCompleto(L int, oido, largo func(s int) float64) Vuelo {
	return VolarLados(L, oido, largo, Lados{true, true})
}

// VolarLados is the flight itself; largo may be nil. Some doubts then stay in
// Indeterminados: the bat never guesses.
func VolarLados(L int, oido, largo func(s int) float64, lados Lados) Vuelo {
	if L < 5 {
		panic("tejido: the flight needs a torus of side 5 or more")
	}
	n := L * L * L
	const (
		nada = iota
		vacio
		pliegue
		duda
	)
	estado := make([]uint8, n)
	lectura := make([]int, n)
	var v Vuelo
	var dudas []int
	vecinos := func(s int) [6]int {
		x, y, z := s%L, s/L%L, s/(L*L)
		id := func(x, y, z int) int { return (x+L)%L + L*((y+L)%L) + L*L*((z+L)%L) }
		return [6]int{id(x+1, y, z), id(x-1, y, z), id(x, y+1, z), id(x, y-1, z), id(x, y, z+1), id(x, y, z-1)}
	}
	oir := func(s int) {
		if estado[s] != nada {
			return
		}
		v.Escuchas++
		v.Consultas = append(v.Consultas, s)
		p := 7056 * oido(s)
		k := int(math.Round(p))
		if math.Abs(p-float64(k)) > 1e-6 {
			panic("lectura fuera de la tabla")
		}
		lectura[s] = k
		switch {
		case k == 2016:
			estado[s] = duda
			dudas = append(dudas, s)
		case k <= 2058 && k > 2016 && (2058-k)%7 == 0:
			estado[s] = vacio
		case k <= 2052 && k > 2016 && (2052-k)%6 == 0:
			estado[s] = pliegue
		default:
			panic("lectura fuera de la tabla")
		}
	}
	cubierto := make([]bool, n)
	centro := func(s int) {
		oir(s)
		vec := vecinos(s)
		cubierto[s] = true
		for _, u := range vec[:4] {
			cubierto[u] = true
			if lectura[s] != 2058 && lectura[s] != 2052 {
				oir(u)
			}
		}
	}
	for s := 0; s < n; s++ {
		if (s%L+2*(s/L%L))%5 == 0 {
			centro(s)
		}
	}
	for s := 0; s < n; s++ { // sides that are not multiples of five
		if !cubierto[s] {
			centro(s)
		}
	}
	// An ambiguous site has its six neighbours folded. A folded neighbour u
	// reads 2052-6m, so m is known; if its other five neighbours are settled,
	// what is left of m is the ambiguous site itself.
	for avance := true; avance; {
		avance = false
		for i := 0; i < len(dudas); i++ {
			s := dudas[i]
			if estado[s] != duda {
				continue
			}
			if lados.Adentro {
				// from the inside: a doubtful site has every neighbour folded, so
				// a doubt that touches another doubt is a fold
				for _, u := range vecinos(s) {
					oir(u)
					if lectura[u] == 2016 {
						estado[s] = pliegue
						avance = true
						break
					}
				}
				if estado[s] != duda {
					continue
				}
			}
			if !lados.Afuera {
				continue
			}
		busca:
			for _, u := range vecinos(s) {
				oir(u)
				m := (2052 - lectura[u]) / 6
				for _, w := range vecinos(u) {
					if w == s {
						continue
					}
					oir(w)
					switch estado[w] {
					case duda:
						continue busca
					case pliegue:
						m--
					}
				}
				estado[s] = vacio
				if m == 1 {
					estado[s] = pliegue
				}
				avance = true
				break
			}
		}
	}
	if largo != nil {
		for _, s := range dudas {
			if estado[s] != duda {
				continue
			}
			vacios := 0
			for _, u := range vecinos(s) {
				oir(u)
				vacios += 6 - (2052-lectura[u])/6
			}
			v.Largas++
			if si, seguro := decideLargo(largo(s), vacios); seguro {
				estado[s] = vacio
				if si {
					estado[s] = pliegue
				}
			}
		}
	}
	v.Ambiguos = len(dudas)
	for s, e := range estado {
		if e == pliegue {
			v.Pliegues = append(v.Pliegues, s)
		} else if e == duda {
			v.Indeterminados = append(v.Indeterminados, s)
		}
	}
	return v
}

// OidoIntensidadReal is the walker's two-step return on g.
func OidoIntensidadReal(g *Red) func(int) float64 {
	return func(s int) float64 { return Calor(g, s, 2)[2] }
}

// OidoLargo is the walker's four-step return on g.
func OidoLargo(g *Red) func(int) float64 {
	return func(s int) float64 { return Calor(g, s, 4)[4] }
}

// OidoIntensidadLey is the closed form of the two-step return.
func OidoIntensidadLey(L int, pliegues []int) func(int) float64 {
	hay := make([]bool, L*L*L)
	for _, k := range pliegues {
		hay[k] = true
	}
	g := func(s int) float64 {
		if hay[s] {
			return 7
		}
		return 6
	}
	return func(s int) float64 {
		x, y, z := s%L, s/L%L, s/(L*L)
		p := 0.0
		for _, u := range [6]int{(x+1)%L + L*y + L*L*z, (x+L-1)%L + L*y + L*L*z, x + L*((y+1)%L) + L*L*z, x + L*((y+L-1)%L) + L*L*z, x + L*y + L*L*((z+1)%L), x + L*y + L*L*((z+L-1)%L)} {
			p += 1 / g(u)
		}
		if hay[s] {
			p += 1.0 / 7
		}
		return .25 + p/(4*g(s))
	}
}
