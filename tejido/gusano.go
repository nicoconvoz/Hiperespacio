package tejido

import (
	"fmt"
	"math/rand"
)

// THE WOVEN WORMHOLE. The Captain's idea: what happens with a wormhole, is it
// the 7? Two equal squares are taken out of an L-torus and their edges are
// sewn in mirror image, so that whoever enters one mouth comes out of the
// other. Crossing from A to B turns the clock r -> U*r + S (mod 9); from B to A
// it undoes the turn. No other place turns the clock, so nothing is felt by
// walking around the mouths: only by crossing.

// Tunel is one wormhole: top-left corners of its mouths, their side M (2 or
// more) and the hidden turn of the clock.
type Tunel struct {
	A, B [2]int
	M    int
	U, S int
}

type salto struct{ a, u, s int } // a step: arrival site, turn of the clock

// Gusano is the plane with its tunnels.
type Gusano struct {
	L     int
	vec   [][4]salto // steps +x, -x, +y, -y
	hueco []bool
}

var rumbos = [4][2]int{{1, 0}, {-1, 0}, {0, 1}, {0, -1}}

func (g *Gusano) en(x, y int) int {
	return ((y%g.L)+g.L)%g.L*g.L + ((x%g.L)+g.L)%g.L
}

// NuevoGusano weaves the plane.
func NuevoGusano(L int, ts ...Tunel) *Gusano {
	g := &Gusano{L: L, vec: make([][4]salto, L*L), hueco: make([]bool, L*L)}
	for y := 0; y < L; y++ {
		for x := 0; x < L; x++ {
			for d, r := range rumbos {
				g.vec[g.en(x, y)][d] = salto{g.en(x+r[0], y+r[1]), 1, 0}
			}
		}
	}
	for _, t := range ts {
		inv := 1
		for inv*t.U%9 != 1 {
			inv++
		}
		boca := func(a, b [2]int, u, s int) {
			m := t.M
			for i := 0; i < m; i++ {
				for j := 0; j < m; j++ {
					g.hueco[g.en(a[0]+i, a[1]+j)] = true
				}
				g.vec[g.en(a[0]-1, a[1]+i)][0] = salto{g.en(b[0]+m, b[1]+i), u, s}
				g.vec[g.en(a[0]+m, a[1]+i)][1] = salto{g.en(b[0]-1, b[1]+i), u, s}
				g.vec[g.en(a[0]+i, a[1]-1)][2] = salto{g.en(b[0]+m-1-i, b[1]-1), u, s}
				g.vec[g.en(a[0]+i, a[1]+m)][3] = salto{g.en(b[0]+m-1-i, b[1]+m), u, s}
			}
		}
		boca(t.A, t.B, t.U, t.S)
		boca(t.B, t.A, inv, (9-inv*t.S%9)%9)
	}
	return g
}

// Paso walks one step (dx, dy) from (x, y) carrying clock state r.
func (g *Gusano) Paso(x, y, dx, dy, r int) (int, int, int) {
	for d, v := range rumbos {
		if v == [2]int{dx, dy} {
			h := g.vec[g.en(x, y)][d]
			return h.a % g.L, h.a / g.L, (h.u*r + h.s) % 9
		}
	}
	return x, y, r
}

// Rodear carries the clock around the rectangle with corners (x0,y0), (x1,y1).
func (g *Gusano) Rodear(x0, y0, x1, y1, r int) int {
	x, y := x0, y0
	for d, n := range [4]int{x1 - x0, y1 - y0, x1 - x0, y1 - y0} {
		v := [4][2]int{{1, 0}, {0, 1}, {-1, 0}, {0, -1}}[d]
		for i := 0; i < n; i++ {
			x, y, r = g.Paso(x, y, v[0], v[1], r)
		}
	}
	if g.en(x, y) != g.en(x0, y0) {
		return -1 // the loop fell into a mouth
	}
	return r
}

// Eco counts the walks of n steps that leave site s and come back to it on the
// same sheet, whatever the sheet: the echo, as an exact integer out of 4^n.
func (g *Gusano) Eco(s, n int) int {
	var ir func(a, u, b, n int) int
	ir = func(a, u, b, n int) int {
		if n == 0 {
			if a == s && u == 1 && b == 0 {
				return 1
			}
			return 0
		}
		c := 0
		for _, h := range g.vec[a] {
			c += ir(h.a, h.u*u%9, (h.u*b+h.s)%9, n-1)
		}
		return c
	}
	return ir(s, 1, 0, n)
}

// Boca is a mouth as the bat hears it.
type Boca struct{ X, Y, M int }

// firma: the 12 sites that sound weaker around a mouth, three at each corner,
// where one of the four squares of the weave is missing.
func (g *Gusano) firma(b Boca) [12]int {
	x0, y0, x1, y1 := b.X-1, b.Y-1, b.X+b.M, b.Y+b.M
	return [12]int{
		g.en(x0, y0), g.en(x0+1, y0), g.en(x0, y0+1), g.en(x1, y0), g.en(x1-1, y0), g.en(x1, y0+1),
		g.en(x0, y1), g.en(x0+1, y1), g.en(x0, y1-1), g.en(x1, y1), g.en(x1-1, y1), g.en(x1, y1-1)}
}

// Escuchar is the blind bat: it only knows the 4-step echo of every site it
// can stand on, and answers with the mouths. nil if some weak site is left
// without explanation.
func (g *Gusano) Escuchar() []Boca {
	debil := map[int]bool{}
	for s := range g.vec {
		if !g.hueco[s] && g.Eco(s, 4) != 36 {
			debil[s] = true
		}
	}
	var out []Boca
	usado := map[int]bool{}
	for y := 0; y < g.L; y++ {
		for x := 0; x < g.L; x++ {
			for m := 2; m < g.L/2; m++ {
				f, ok := g.firma(Boca{x, y, m}), true
				for _, s := range f {
					ok = ok && debil[s] && !usado[s]
				}
				if ok {
					for _, s := range f {
						usado[s] = true
					}
					out = append(out, Boca{x, y, m})
					break
				}
			}
		}
	}
	if len(usado) != len(debil) {
		return nil
	}
	return out
}

// Giro is what the compass reads by sending the murmur into mouth De: it comes
// out of mouth A with the clock turned r -> U*r + S.
type Giro struct{ De, A, U, S int }

// Leer reads the turn hidden in every tunnel with two probes per mouth (Yui's
// proof): it steps in on sheet 9 (state 0) and on sheet 1 and looks only at
// where each one comes out and on which sheet. With F(r) = U*r + S, the first
// gives S and the difference of the two gives U. It never looks at the weave:
// it gets the side of the plane, the mouths the bat heard and a way to step.
// A mouth whose exit fits no other mouth, or more than one, is left out.
func Leer(L int, bs []Boca, paso func(x, y, dx, dy, r int) (int, int, int)) []Giro {
	var out []Giro
	for i, b := range bs {
		x, y, s := paso((b.X+L-1)%L, b.Y, 1, 0, 0)
		x1, y1, w := paso((b.X+L-1)%L, b.Y, 1, 0, 1)
		u, a, n := (w-s+9)%9, 0, 0
		for j, c := range bs {
			if i != j && c.M == b.M && x == (c.X+c.M)%L && y == c.Y {
				a = j
				n++
			}
		}
		if n == 1 && x == x1 && y == y1 && u%3 != 0 {
			out = append(out, Giro{i, a, u, s})
		}
	}
	return out
}

// TunelesAlAzar draws n tunnels of side 2 to 4 with any of the 54 turns, their
// mouths at least sep free sites apart.
func TunelesAlAzar(L, n, sep int, rng *rand.Rand) []Tunel {
	unidades := [6]int{1, 2, 4, 5, 7, 8}
	for {
		var ts []Tunel
		var bs []Boca
		ok := true
		for i := 0; i < n; i++ {
			m := 2 + rng.Intn(3)
			t := Tunel{A: [2]int{rng.Intn(L), rng.Intn(L)}, B: [2]int{rng.Intn(L), rng.Intn(L)}, M: m, U: unidades[rng.Intn(6)], S: rng.Intn(9)}
			ts, bs = append(ts, t), append(bs, Boca{t.A[0], t.A[1], m}, Boca{t.B[0], t.B[1], m})
		}
		hueco := func(p, mp, q, mq int) int { // free sites between two intervals on the circle
			d := ((q-p)%L + L) % L
			return max(min(d-mp, L-d-mq), -1)
		}
		for i := range bs {
			for j := 0; j < i; j++ {
				a, b := bs[i], bs[j]
				ok = ok && (hueco(a.X, a.M, b.X, b.M) >= sep || hueco(a.Y, a.M, b.Y, b.M) >= sep)
			}
		}
		if ok {
			return ts
		}
	}
}

// Comprobar runs the bat and the compass blind and compares with the truth;
// it returns what went wrong, or nothing.
func (g *Gusano) Comprobar(ts []Tunel) string {
	bs := g.Escuchar()
	if len(bs) != 2*len(ts) {
		return fmt.Sprintf("the bat heard %d mouths of %d", len(bs), 2*len(ts))
	}
	donde := map[Boca]int{}
	for i, b := range bs {
		donde[b] = i
	}
	leido := map[[2]int]Giro{}
	giros := Leer(g.L, bs, g.Paso)
	for _, r := range giros {
		leido[[2]int{r.De, r.A}] = r
	}
	if len(giros) != 2*len(ts) {
		return fmt.Sprintf("the compass read %d crossings of %d", len(giros), 2*len(ts))
	}
	for _, t := range ts {
		a, oka := donde[Boca{t.A[0], t.A[1], t.M}]
		b, okb := donde[Boca{t.B[0], t.B[1], t.M}]
		if !oka || !okb {
			return "a mouth is misplaced"
		}
		r, ok := leido[[2]int{a, b}]
		if !ok || r.U != t.U || r.S != t.S {
			return "wrong pair or wrong turn"
		}
	}
	return ""
}

// Murmullo spreads one drop, placed at (x, y) on sheet r, during n steps, and
// returns the share at every site and sheet: 9 numbers per site. The last two
// steps are averaged, because an even walk never stands on odd sites.
func (g *Gusano) Murmullo(x, y, r, n int) []float64 {
	p := make([]float64, 9*len(g.vec))
	p[9*g.en(x, y)+r%9] = 1
	var antes []float64
	for ; n > 0; n-- {
		q := make([]float64, len(p))
		for s := range g.vec {
			for _, h := range g.vec[s] {
				for k := 0; k < 9; k++ {
					q[9*h.a+(h.u*k+h.s)%9] += p[9*s+k] / 4
				}
			}
		}
		antes, p = p, q
	}
	for i := range antes {
		p[i] = (p[i] + antes[i]) / 2
	}
	return p
}

// Hueco tells whether (x, y) was taken out to make a mouth.
func (g *Gusano) Hueco(x, y int) bool { return g.hueco[g.en(x, y)] }
