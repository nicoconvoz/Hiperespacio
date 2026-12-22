package tejido

import (
	"math/rand"
	"testing"
)

// Pre-registered (docs/gusano.md): from outside nothing is felt. A loop around
// one mouth, or around both, leaves the clock as it was; crossing turns it.
func TestWormholeIsSilentFromOutside(t *testing.T) {
	g := NuevoGusano(41, Tunel{A: [2]int{8, 10}, B: [2]int{26, 22}, M: 3, U: 2})
	for r := 0; r < 9; r++ {
		for _, c := range [][4]int{{7, 9, 11, 13}, {25, 21, 29, 25}, {7, 9, 29, 25}} {
			if got := g.Rodear(c[0], c[1], c[2], c[3], r); got != r {
				t.Fatalf("loop %v from sheet %d ends on %d", c, r, got)
			}
		}
		if x, y, q := g.Paso(7, 11, 1, 0, r); x != 29 || y != 23 || q != 2*r%9 {
			t.Fatalf("crossing from sheet %d: (%d,%d) sheet %d", r, x, y, q)
		}
	}
}

// Every step can be walked back, and brings the clock back with it.
func TestWormholeStepsAreReversible(t *testing.T) {
	g := NuevoGusano(41, Tunel{A: [2]int{8, 10}, B: [2]int{26, 22}, M: 4, U: 5, S: 7})
	for s := range g.vec {
		for _, h := range g.vec[s] {
			back := false
			for _, k := range g.vec[h.a] {
				back = back || k.a == s && (k.u*(h.u*4+h.s)+k.s)%9 == 4 && (k.u*h.s+k.s)%9 == 0
			}
			if !back && !g.hueco[s] {
				t.Fatalf("site %d to %d has no way back", s, h.a)
			}
		}
	}
}

// Pre-registered: on random maps with two tunnels the 4-step echo gives every
// mouth, exact place and size, with none invented; the 2-step echo is deaf;
// and the compass pairs them and reads the hidden turn. With mouths nearer
// than 5 free sites a 4-step walk can go through a tunnel without turn and come
// back: 2 maps in 10,000 failed that way at 3 free sites.
func TestBatFindsWormholesBlind(t *testing.T) {
	rng := rand.New(rand.NewSource(1))
	for n := 0; n < 200; n++ {
		tu := TunelesAlAzar(41, 2, 5, rng)
		g := NuevoGusano(41, tu...)
		for s := range g.vec {
			if e := g.Eco(s, 2); !g.hueco[s] && e != 4 {
				t.Fatalf("map %d: 2-step echo %d", n, e)
			}
		}
		if err := g.Comprobar(tu); err != "" {
			t.Fatalf("map %d %v: %s", n, tu, err)
		}
	}
}

// The two maps that failed: a tunnel without turn, with its mouths 3 sites
// apart. The same map with a turn inside is heard right.
func TestBatHearsItselfThroughANearTunnel(t *testing.T) {
	ts := []Tunel{{A: [2]int{13, 24}, B: [2]int{7, 25}, M: 3, U: 1}}
	if NuevoGusano(41, ts...).Comprobar(ts) == "" {
		t.Fatal("the near tunnel without turn should confuse the 4-step echo")
	}
	ts[0].U = 2
	if e := NuevoGusano(41, ts...).Comprobar(ts); e != "" {
		t.Fatal(e)
	}
}
