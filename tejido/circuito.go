package tejido

import (
	"math"
	"sort"
)

// THE CIRCUIT OF THE SEVEN (floor 9). A real LC network: a periodic plane of
// junctions joined by 9-wire cables (the faces of the Captain's clock, base
// 10: wire r carries the residue r mod 9, r = 0 standing for 9). Every wire
// segment is an inductor L0 and every wire end a capacitor C0 to ground, so
// the node voltages obey V'' = -(1/L0C0) * Lap V. Across the cut the cable is
// crossed: wire r enters wire 2r. Nothing else is twisted.
//
// Because the cut only permutes wires, the circuit splits EXACTLY into 9
// simple circuits: the plain plane threaded by an Aharonov-Bohm flux of
// 0, 1/6, ..., 5/6 (the ring 1-2-4-8-7-5), 0 and 1/2 (the prison pair 3, 6)
// and 0 (the 9). The Seven vortex is six vortices superposed.

// Circuito is the LC network on an L x L torus with the Seven cut.
type Circuito struct {
	L, m      int
	xc, yc    int // core between x = xc, xc+1 and y = yc, yc+1; xc < 0: none
	filaCorte int // with desvio: the row the cut detours through
	desvio    bool
	vec       []int32 // cached: 4 neighbour node indices per node
}

// NuevoCircuito builds the circuit; xc < 0 gives the plain circuit.
func NuevoCircuito(L, xc, yc int) *Circuito {
	return &Circuito{L: L, m: 9, xc: xc, yc: yc}
}

func (c *Circuito) md(a int) int { return ((a % c.L) + c.L) % c.L }

// giro is the twist exponent of the step (dx, dy) from (x, y): +1 doubles
// the clock, -1 halves it, 0 leaves it. The cut is a dual path from the core
// to the seam; crossing it from its right side to its left doubles.
func (c *Circuito) giro(x, y, dx, dy int) int {
	if c.xc < 0 {
		return 0
	}
	x, y = c.md(x), c.md(y)
	if !c.desvio {
		switch {
		case dy == 1 && y == c.yc && x > c.xc:
			return 1
		case dy == -1 && c.md(y-1) == c.yc && x > c.xc:
			return -1
		}
		return 0
	}
	F := c.filaCorte
	enSubida := func(y int) bool { return y >= c.yc+1 && y <= F }
	switch {
	// up the core's column: x-links between xc and xc+1, rows yc+1..F
	case dx == -1 && x == c.xc+1 && enSubida(y):
		return 1
	case dx == 1 && x == c.xc && enSubida(y):
		return -1
	// along row F: y-links for x > xc
	case dy == 1 && y == F && x > c.xc:
		return 1
	case dy == -1 && c.md(y-1) == F && x > c.xc:
		return -1
	// down the seam: x-links between L-1 and 0, rows yc+1..F
	case dx == 1 && x == c.L-1 && enSubida(y):
		return 1
	case dx == -1 && x == 0 && enSubida(y):
		return -1
	}
	return 0
}

func (c *Circuito) mover(r, w int) int {
	switch w {
	case 1:
		return 2 * r % c.m
	case -1:
		return 5 * r % c.m // 5 = inverse of 2 mod 9
	}
	return r
}

var dirs2D = [4][2]int{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}

// Laplaciano is the full real Laplacian of the circuit, 9 L^2 nodes.
func (c *Circuito) Laplaciano() [][]float64 {
	n := c.L * c.L * c.m
	a := make([][]float64, n)
	for i := range a {
		a[i] = make([]float64, n)
	}
	for y := 0; y < c.L; y++ {
		for x := 0; x < c.L; x++ {
			for r := 0; r < c.m; r++ {
				i := (y*c.L+x)*c.m + r
				for _, d := range dirs2D {
					r2 := c.mover(r, c.giro(x, y, d[0], d[1]))
					j := (c.md(y+d[1])*c.L+c.md(x+d[0]))*c.m + r2
					a[i][i]++
					a[i][j]--
				}
			}
		}
	}
	return a
}

// Flujos lists the Aharonov-Bohm flux of each of the 9 sectors: the ring's
// six Fourier modes, the prison pair (3, 6) and the 9.
func (c *Circuito) Flujos() []float64 {
	return []float64{0, 1.0 / 6, 2.0 / 6, 3.0 / 6, 4.0 / 6, 5.0 / 6, 0, 0.5, 0}
}

// EspectroSector is the sorted spectrum of the plain plane threaded by flux
// f (in turns): the Hermitian Laplacian with phase e^(2 pi i f w) on the cut,
// solved through its real 2n x 2n embedding.
func (c *Circuito) EspectroSector(f float64) []float64 {
	n := c.L * c.L
	re := make([][]float64, n)
	im := make([][]float64, n)
	for i := range re {
		re[i] = make([]float64, n)
		im[i] = make([]float64, n)
	}
	th := 2 * math.Pi * f
	for y := 0; y < c.L; y++ {
		for x := 0; x < c.L; x++ {
			i := y*c.L + x
			for _, d := range dirs2D {
				w := float64(c.giro(x, y, d[0], d[1]))
				j := c.md(y+d[1])*c.L + c.md(x+d[0])
				re[i][i]++
				re[i][j] -= math.Cos(th * w)
				im[i][j] -= math.Sin(th * w)
			}
		}
	}
	big := make([][]float64, 2*n)
	for i := range big {
		big[i] = make([]float64, 2*n)
	}
	for i := 0; i < n; i++ {
		for j := 0; j < n; j++ {
			big[i][j], big[i+n][j+n] = re[i][j], re[i][j]
			big[i][j+n], big[i+n][j] = -im[i][j], im[i][j]
		}
	}
	ev := AutovaloresSim(big)
	out := make([]float64, n)
	for i := range out {
		out[i] = ev[2*i] // the embedding doubles every eigenvalue
	}
	return out
}

// AutovaloresSim returns the sorted eigenvalues of a real symmetric matrix:
// Householder reduction to tridiagonal form, then implicit QL.
func AutovaloresSim(m [][]float64) []float64 {
	n := len(m)
	a := make([][]float64, n)
	for i := range m {
		a[i] = append([]float64(nil), m[i]...)
	}
	d := make([]float64, n)
	e := make([]float64, n)
	for i := n - 1; i > 0; i-- {
		l := i - 1
		h := 0.0
		if l > 0 {
			scale := 0.0
			for k := 0; k <= l; k++ {
				scale += math.Abs(a[i][k])
			}
			if scale == 0 {
				e[i] = a[i][l]
			} else {
				for k := 0; k <= l; k++ {
					a[i][k] /= scale
					h += a[i][k] * a[i][k]
				}
				f := a[i][l]
				g := math.Sqrt(h)
				if f >= 0 {
					g = -g
				}
				e[i] = scale * g
				h -= f * g
				a[i][l] = f - g
				f = 0
				for j := 0; j <= l; j++ {
					g = 0
					for k := 0; k <= j; k++ {
						g += a[j][k] * a[i][k]
					}
					for k := j + 1; k <= l; k++ {
						g += a[k][j] * a[i][k]
					}
					e[j] = g / h
					f += e[j] * a[i][j]
				}
				hh := f / (h + h)
				for j := 0; j <= l; j++ {
					f = a[i][j]
					g = e[j] - hh*f
					e[j] = g
					for k := 0; k <= j; k++ {
						a[j][k] -= f*e[k] + g*a[i][k]
					}
				}
			}
		} else {
			e[i] = a[i][l]
		}
	}
	for i := 0; i < n; i++ {
		d[i] = a[i][i]
	}
	for i := 1; i < n; i++ {
		e[i-1] = e[i]
	}
	e[n-1] = 0
	for l := 0; l < n; l++ {
		for iter := 0; iter < 60; iter++ {
			mm := l
			for ; mm < n-1; mm++ {
				dd := math.Abs(d[mm]) + math.Abs(d[mm+1])
				if math.Abs(e[mm]) <= 1e-15*dd {
					break
				}
			}
			if mm == l {
				break
			}
			g := (d[l+1] - d[l]) / (2 * e[l])
			r := math.Hypot(g, 1)
			if g >= 0 {
				g = d[mm] - d[l] + e[l]/(g+r)
			} else {
				g = d[mm] - d[l] + e[l]/(g-r)
			}
			s, cc, p := 1.0, 1.0, 0.0
			i := mm - 1
			for ; i >= l; i-- {
				f := s * e[i]
				b := cc * e[i]
				r = math.Hypot(f, g)
				e[i+1] = r
				if r == 0 {
					d[i+1] -= p
					e[mm] = 0
					break
				}
				s = f / r
				cc = g / r
				g = d[i+1] - p
				r = (d[i]-g)*s + 2*cc*b
				p = s * r
				d[i+1] = g + p
				g = cc*r - b
			}
			if r == 0 && i >= l {
				continue
			}
			d[l] -= p
			e[l] = g
			e[mm] = 0
		}
	}
	sort.Float64s(d)
	return d
}

// Estado is the circuit in time: node voltages V and their rates W = dV/dt
// (in units where L0 C0 = 1), advanced by velocity Verlet.
type Estado struct {
	c    *Circuito
	V, W []float64
	acc  []float64
}

// Pulso starts the circuit at rest with a Gaussian voltage bump of width
// ancho on wire r around (x, y).
func (c *Circuito) Pulso(x, y, r int, ancho float64) *Estado {
	n := c.L * c.L * c.m
	s := &Estado{c: c, V: make([]float64, n), W: make([]float64, n), acc: make([]float64, n)}
	for yy := 0; yy < c.L; yy++ {
		for xx := 0; xx < c.L; xx++ {
			dx := float64(arco(c.L, xx, x))
			dy := float64(arco(c.L, yy, y))
			s.V[(yy*c.L+xx)*c.m+r] = math.Exp(-(dx*dx + dy*dy) / (2 * ancho * ancho))
		}
	}
	s.aceleracion()
	return s
}

// vecinos builds (once) the table of the 4 wire-ends each node is wired to.
func (c *Circuito) vecinos() []int32 {
	if c.vec != nil {
		return c.vec
	}
	c.vec = make([]int32, 4*c.L*c.L*c.m)
	for y := 0; y < c.L; y++ {
		for x := 0; x < c.L; x++ {
			for r := 0; r < c.m; r++ {
				i := (y*c.L+x)*c.m + r
				for k, d := range dirs2D {
					r2 := c.mover(r, c.giro(x, y, d[0], d[1]))
					c.vec[4*i+k] = int32((c.md(y+d[1])*c.L+c.md(x+d[0]))*c.m + r2)
				}
			}
		}
	}
	return c.vec
}

// aplicarLap writes Lap V into out.
func (c *Circuito) aplicarLap(V, out []float64) {
	vec := c.vecinos()
	for i := range V {
		out[i] = 4*V[i] - V[vec[4*i]] - V[vec[4*i+1]] - V[vec[4*i+2]] - V[vec[4*i+3]]
	}
}

// EnergiaPorHilo is the energy carried by each of the 9 wires, summed over
// the plane: (1/2) W^2 + (1/2) V (Lap V) node by node.
func (s *Estado) EnergiaPorHilo() []float64 {
	e := make([]float64, s.c.m)
	for i := range s.V {
		e[i%s.c.m] += 0.5*s.W[i]*s.W[i] - 0.5*s.V[i]*s.acc[i]
	}
	return e
}

// EnergiaLocal returns, per site and wire, (1/2)(W^2 + V^2 terms): a
// nonnegative local intensity used to paint the plane.
func (s *Estado) EnergiaLocal() []float64 {
	e := make([]float64, len(s.V))
	for i := range s.V {
		e[i] = s.W[i]*s.W[i] + s.V[i]*s.V[i]
	}
	return e
}

// Voltaje reads the voltage of wire r at (x, y).
func (s *Estado) Voltaje(x, y, r int) float64 {
	return s.V[(s.c.md(y)*s.c.L+s.c.md(x))*s.c.m+r]
}

func (s *Estado) aceleracion() {
	s.c.aplicarLap(s.V, s.acc)
	for i := range s.acc {
		s.acc[i] = -s.acc[i]
	}
}

// Paso advances the circuit by dt (velocity Verlet: symplectic).
func (s *Estado) Paso(dt float64) {
	for i := range s.V {
		s.W[i] += dt / 2 * s.acc[i]
		s.V[i] += dt * s.W[i]
	}
	s.aceleracion()
	for i := range s.W {
		s.W[i] += dt / 2 * s.acc[i]
	}
}

// Energia is the stored energy: (1/2) sum W^2 + (1/2) V . Lap V (capacitors
// and inductors, in units of C0).
func (s *Estado) Energia() float64 {
	e := 0.0
	for i := range s.V {
		e += 0.5*s.W[i]*s.W[i] - 0.5*s.V[i]*s.acc[i]
	}
	return e
}
