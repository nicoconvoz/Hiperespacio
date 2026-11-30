package tejido

// THE VORTEX OF THE SEVEN (floor 8). The Captain's Seven (Diosyunalma,
// F422): in base b, doubling walks the clock r -> 2r modulo b-1; in base 10
// the units turn in ONE ring 1 -> 2 -> 4 -> 8 -> 7 -> 5 -> 1, the prison
// {3, 6, 9} never enters it, and opening a two-digit number into its digits
// (the branches) is the only door from the prison into the ring.
//
// Read as topology, that is a vortex. Every site of a 3D torus carries the
// clock as a hidden fibre. A cut runs from the core (a vertical line of
// plaquette centres) to the seam of the torus: crossing it upward doubles the
// clock, crossing it downward halves it. Going once around the core advances
// the clock one step; around the other end of the cut (the anti-vortex: on a
// closed space vortices come in pairs) it goes one step back. Locally nothing
// is twisted. The twist exists only around.
//
// The eye: the four sites around the core at every height. There, a walker in
// the prison opens into the Captain's branches and enters the ring - a
// one-way door from the third dimension into the vortex.

// Vortice is the organism with its hidden clock.
type Vortice struct {
	L, base, m int // m = base - 1, the clock's modulus
	xc, yc     int // core between x = xc, xc+1 and y = yc, yc+1; xc < 0: none
	inv2       int // inverse of 2 modulo m
}

// NuevoVortice builds a vortex on an L-torus in the given base (b - 1 odd so
// that doubling is a bijection). xc < 0 gives a world with no core and no cut.
func NuevoVortice(L, base, xc, yc int) *Vortice {
	m := base - 1
	v := &Vortice{L: L, base: base, m: m, xc: xc, yc: yc}
	for r := 1; r < m; r++ {
		if 2*r%m == 1 {
			v.inv2 = r
		}
	}
	return v
}

func (v *Vortice) md(a int) int { return ((a % v.L) + v.L) % v.L }

// enCorte reports whether the link from (x, y) to (x, y+1) crosses the cut.
func (v *Vortice) enCorte(x, y int) bool {
	if v.xc < 0 {
		return false
	}
	x, y = v.md(x), v.md(y)
	return y == v.yc && x > v.xc
}

// paso moves the clock state r along a unit step (dx, dy) from (x, y).
func (v *Vortice) paso(x, y, dx, dy, r int) int {
	switch {
	case dy == 1 && v.enCorte(x, y):
		return 2 * r % v.m
	case dy == -1 && v.enCorte(x, y-1):
		return v.inv2 * r % v.m
	}
	return r
}

// Holonomia carries clock state r around the rectangle with corners
// (x0, y0) and (x1, y1), counter-clockwise, and returns what comes back.
func (v *Vortice) Holonomia(x0, y0, x1, y1, r int) int {
	x, y := x0, y0
	mover := func(dx, dy, n int) {
		for i := 0; i < n; i++ {
			r = v.paso(x, y, dx, dy, r)
			x, y = x+dx, y+dy
		}
	}
	mover(1, 0, x1-x0)
	mover(0, 1, y1-y0)
	mover(-1, 0, x1-x0)
	mover(0, -1, y1-y0)
	return r
}

// arco is the shortest arc of a circle of length L covering the given points.
func arco(L int, pts ...int) int {
	ps := make([]int, len(pts))
	for i, p := range pts {
		ps[i] = ((p % L) + L) % L
	}
	for i := 1; i < len(ps); i++ {
		for j := i; j > 0 && ps[j] < ps[j-1]; j-- {
			ps[j], ps[j-1] = ps[j-1], ps[j]
		}
	}
	hueco := L - ps[len(ps)-1] + ps[0]
	for i := 1; i < len(ps); i++ {
		if g := ps[i] - ps[i-1]; g > hueco {
			hueco = g
		}
	}
	return L - hueco
}

// LazoMinimo is the length of the shortest closed lattice loop through
// (x, y) that winds around the core or the anti-vortex: the perimeter of the
// smallest rectangle containing the site and the defect's plaquette.
func (v *Vortice) LazoMinimo(x, y int) int {
	mejor := 1 << 30
	for _, px := range []int{v.xc, v.L - 1} { // core plaquette, anti-vortex plaquette
		w := arco(v.L, x, px, px+1)
		h := arco(v.L, y, v.yc, v.yc+1)
		mejor = min(mejor, 2*(w+h))
	}
	return mejor
}

func (v *Vortice) idx(x, y, z, r int) int {
	return ((v.md(z)*v.L+v.md(y))*v.L+v.md(x))*v.m + r
}

// ojo reports whether (x, y) is one of the four sites around the core.
func (v *Vortice) ojo(x, y int) bool {
	if v.xc < 0 {
		return false
	}
	x, y = v.md(x), v.md(y)
	return (x == v.xc || x == v.xc+1) && (y == v.yc || y == v.yc+1)
}

// unidad reports whether r is in the ring (coprime to m), not in the prison.
func (v *Vortice) unidad(r int) bool {
	a, b := r, v.m
	for b != 0 {
		a, b = b, a%b
	}
	return a == 1
}

// ramas is the Captain's opening of a prison state r: take r (0 read as m),
// double it until it has two digits in the base, and open it into its digits.
func (v *Vortice) ramas(r int) []int {
	n := r
	if n == 0 {
		n = v.m
	}
	for n < v.base {
		n *= 2
	}
	return []int{(n / v.base) % v.m, (n % v.base) % v.m}
}

// avanzar is one lazy step of the walker on (site, clock). With conBranches,
// prison mass landing on an eye site opens into the Captain's branches.
func (v *Vortice) avanzar(p, q []float64, conRamas bool) {
	for i := range q {
		q[i] = 0
	}
	L, m := v.L, v.m
	dirs := [6][3]int{{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}}
	for z := 0; z < L; z++ {
		for y := 0; y < L; y++ {
			for x := 0; x < L; x++ {
				for r := 0; r < m; r++ {
					a := p[v.idx(x, y, z, r)]
					if a == 0 {
						continue
					}
					q[v.idx(x, y, z, r)] += a / 2
					for _, d := range dirs {
						r2 := v.paso(x, y, d[0], d[1], r)
						q[v.idx(x+d[0], y+d[1], z+d[2], r2)] += a / 12
					}
				}
			}
		}
	}
	if !conRamas {
		return
	}
	for z := 0; z < L; z++ {
		for _, e := range [4][2]int{{v.xc, v.yc}, {v.xc + 1, v.yc}, {v.xc, v.yc + 1}, {v.xc + 1, v.yc + 1}} {
			for r := 0; r < m; r++ {
				if v.unidad(r) {
					continue
				}
				i := v.idx(e[0], e[1], z, r)
				a := q[i]
				if a == 0 {
					continue
				}
				q[i] = 0
				for _, h := range v.ramas(r) {
					q[v.idx(e[0], e[1], z, h)] += a / 2
				}
			}
		}
	}
}

// Retorno returns, for t = 0..T, the mass back at (x, y, z) with the clock
// TURNED: in any state other than r0, the state it left with.
func (v *Vortice) Retorno(x, y, z, r0, T int) []float64 {
	p := make([]float64, v.L*v.L*v.L*v.m)
	q := make([]float64, len(p))
	p[v.idx(x, y, z, r0)] = 1
	out := make([]float64, T+1)
	for t := 1; t <= T; t++ {
		v.avanzar(p, q, false)
		p, q = q, p
		for r := 0; r < v.m; r++ {
			if r != r0 {
				out[t] += p[v.idx(x, y, z, r)]
			}
		}
	}
	return out
}

// DistanciaAlOjo is the hop distance from (x, y, z) to the nearest eye site.
func (v *Vortice) DistanciaAlOjo(x, y, z int) int {
	d := 1 << 30
	for _, e := range [4][2]int{{v.xc, v.yc}, {v.xc + 1, v.yc}, {v.xc, v.yc + 1}, {v.xc + 1, v.yc + 1}} {
		dx := arco(v.L, x, e[0])
		dy := arco(v.L, y, e[1])
		d = min(d, dx+dy)
	}
	return d
}

// Entrar releases a walker in clock state r0 at (x, y, z) with the
// branches open, and returns per step the mass in the ring, in the prison,
// and the total.
func (v *Vortice) Entrar(x, y, z, r0, T int) (anillo, carcel, total []float64) {
	p := make([]float64, v.L*v.L*v.L*v.m)
	q := make([]float64, len(p))
	p[v.idx(x, y, z, r0)] = 1
	medir := func() {
		var a, c float64
		for i, w := range p {
			if v.unidad(i % v.m) {
				a += w
			} else {
				c += w
			}
		}
		anillo, carcel, total = append(anillo, a), append(carcel, c), append(total, a+c)
	}
	medir()
	for t := 1; t <= T; t++ {
		v.avanzar(p, q, true)
		p, q = q, p
		medir()
	}
	return
}

// CarasVisitadas counts the clock states that ever hold mass for a walker
// born in state r0 next to the core, over T steps (branches closed).
func (v *Vortice) CarasVisitadas(r0, T int) int {
	p := make([]float64, v.L*v.L*v.L*v.m)
	q := make([]float64, len(p))
	p[v.idx(v.xc+1, v.yc+1, v.L/2, r0)] = 1
	visto := make([]bool, v.m)
	unidades, n := 0, 0
	for r := 1; r < v.m; r++ {
		if v.unidad(r) {
			unidades++
		}
	}
	// Born in the ring with the branches closed, the walker never enters the
	// prison, so it cannot see more faces than the units: stop once it has.
	for t := 0; t <= T && n < unidades; t++ {
		for i, w := range p {
			if w > 0 && !visto[i%v.m] {
				visto[i%v.m] = true
				n++
			}
		}
		v.avanzar(p, q, false)
		p, q = q, p
	}
	return n
}

// Vortices counts the separate rings of the clock: the orbits of r -> 2r on
// the units modulo m. One ring is the Captain's complete clock.
func (v *Vortice) Vortices() int {
	visto := make([]bool, v.m)
	n := 0
	for r := 1; r < v.m; r++ {
		if !v.unidad(r) || visto[r] {
			continue
		}
		n++
		for s := r; !visto[s]; s = 2 * s % v.m {
			visto[s] = true
		}
	}
	return n
}
