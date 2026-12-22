package tejido

import (
	"math/rand"
	"testing"
)

// Yui's test (Codex, OpenAI). Her reader is independent of Leer: it only gets
// the side of the plane, the mouths the bat heard and the step operation.
func leerDosSondas(L int, bs []Boca, paso func(int, int, int, int, int) (int, int, int)) ([]Giro, bool) {
	var out []Giro
	for i, b := range bs {
		x, y, s := paso((b.X+L-1)%L, b.Y, 1, 0, 0)
		xx, yy, w := paso((b.X+L-1)%L, b.Y, 1, 0, 1)
		if x != xx || y != yy {
			return nil, false
		}
		u := (w - s + 9) % 9
		if u%3 == 0 {
			return nil, false
		}
		destino := -1
		for j, c := range bs {
			if i != j && c.M == b.M && x == (c.X+c.M)%L && y == c.Y {
				if destino != -1 {
					return nil, false
				}
				destino = j
			}
		}
		if destino < 0 {
			return nil, false
		}
		out = append(out, Giro{De: i, A: destino, U: u, S: s})
	}
	return out, true
}

func verificarSondas(t *testing.T, ts []Tunel, caso int) {
	t.Helper()
	g := NuevoGusano(41, ts...)
	bs := g.Escuchar()
	giros, ok := leerDosSondas(41, bs, g.Paso)
	if !ok || len(giros) != 2*len(ts) {
		t.Fatalf("case %d: detection or reading failed", caso)
	}
	// The truth of the generator is looked at only to score.
	pares := map[[2]Boca]Giro{}
	for _, h := range giros {
		pares[[2]Boca{bs[h.De], bs[h.A]}] = h
	}
	for _, p := range ts {
		a, b := Boca{p.A[0], p.A[1], p.M}, Boca{p.B[0], p.B[1], p.M}
		ida, i := pares[[2]Boca{a, b}]
		vuelta, j := pares[[2]Boca{b, a}]
		if !i || !j || ida.U != p.U || ida.S != p.S || vuelta.U*p.U%9 != 1 || (vuelta.U*p.S+vuelta.S)%9 != 0 {
			t.Fatalf("case %d, tunnel %+v, out %+v, back %+v", caso, p, ida, vuelta)
		}
	}
}

func TestGusanoDosSondas(t *testing.T) {
	for _, u := range []int{1, 2, 4, 5, 7, 8} {
		for s := 0; s < 9; s++ {
			verificarSondas(t, []Tunel{{A: [2]int{4, 5}, B: [2]int{24, 25}, M: 3, U: u, S: s}}, 9*u+s)
		}
	}
	for i := 0; i < 1000; i++ {
		r := rand.New(rand.NewSource(5000000 + int64(i)))
		verificarSondas(t, TunelesAlAzar(41, 2, 5, r), i)
	}
	t.Log("54 turns on a fixed map and 1000 maps of two tunnels, both ways")
}

// Leer against the wiring, which only this check may look at: every tunnel,
// both ways, and none of its answers comes from inside.
func TestLeerMatchesTheWiring(t *testing.T) {
	for i := 0; i < 100; i++ {
		g := NuevoGusano(41, TunelesAlAzar(41, 2, 5, rand.New(rand.NewSource(int64(8000000+i))))...)
		bs := g.Escuchar()
		giros := Leer(g.L, bs, g.Paso)
		if len(giros) != 4 {
			t.Fatalf("map %d: %d readings", i, len(giros))
		}
		for _, r := range giros {
			if h := g.vec[g.en(bs[r.De].X-1, bs[r.De].Y)][0]; h.u != r.U || h.s != r.S {
				t.Fatalf("map %d: read %+v, wired %+v", i, r, h)
			}
		}
	}
}

// Two probes are enough when their sheets differ by a unit of the clock, and
// only then; one probe always leaves six candidates.
func TestWhichProbesAreEnough(t *testing.T) {
	for a := 0; a < 9; a++ {
		for b := 0; b < 9; b++ {
			vistos := map[[2]int]int{}
			for _, u := range []int{1, 2, 4, 5, 7, 8} {
				for s := 0; s < 9; s++ {
					vistos[[2]int{(u*a + s) % 9, (u*b + s) % 9}]++
				}
			}
			if a == b && vistos[[2]int{0, 0}] != 6 {
				t.Fatalf("one probe on %d leaves %d", a, vistos[[2]int{0, 0}])
			}
			if (len(vistos) == 54) != ((a-b)%3 != 0) {
				t.Fatalf("probes %d and %d tell %d turns apart", a, b, len(vistos))
			}
		}
	}
}
