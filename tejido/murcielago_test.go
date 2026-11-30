package tejido

import (
	"sort"
	"testing"
)

// distToro is the hop distance on the torus base (the truth the bat never sees).
func distToro(base *Red, a, b int) int {
	d, L := 0, base.lado
	for j := 0; j < base.dim; j++ {
		x, y := a%L, b%L
		a /= L
		b /= L
		dx := x - y
		if dx < 0 {
			dx = -dx
		}
		if L-dx < dx {
			dx = L - dx
		}
		d += dx
	}
	return d
}

func escondidos(base *Red, w PalabraVenn) []int {
	g := OrganismoVenn(base, w)
	n := base.N()
	var out []int
	for k := 0; k < n; k++ {
		for _, v := range g.ady[k] {
			if int(v) == n+k {
				out = append(out, k)
			}
		}
	}
	return out
}

// THE EXACT ECHO, pre-registered: a lazy walker moves one hop per step, and a
// fold changes the walk where mass LEAVES the folded site, i.e. at its
// neighbours, one hop closer to the bat. So the difference between the folded
// organism and its silent twin is exactly zero at the bat until 2*max(d, 1),
// d = hops to the nearest fold. For every source of a small organism.
func TestFirstEchoIsTwiceTheDistance(t *testing.T) {
	base := Toro(7, 3)
	w := PalabraVenn{Regiones: VennComunes, Criterio: CritDisperso, Cantidad: 5}
	plie := escondidos(base, w)
	con, sin := OrganismoVenn(base, w), OrganismoVenn(base, PalabraVenn{})
	for src := 0; src < base.N(); src++ {
		d := 1 << 30
		for _, k := range plie {
			d = min(d, distToro(base, src, k))
		}
		if got := PrimerEco(sin, con, src, 40); got != 2*max(d, 1) {
			t.Fatalf("src %d: first echo %d, want 2*max(%d,1)", src, got, d)
		}
	}
}

// THE MAP, pre-registered: listening from every site of three slices
// (z = 2, 7, 12) and resolving above/below with one extra echo per foot, the
// bat recovers the 12 hidden folds of a 15-cube exactly, with zero false
// ones. (First attempt, one slice z = 7: 6 of 12, zero false. The other six
// were eclipsed: a nearer fold in their column answers first.)
func TestBatMapsEveryHiddenFold(t *testing.T) {
	base := Toro(15, 3)
	w := PalabraVenn{Regiones: VennComunes, Criterio: CritDisperso, Cantidad: 12}
	verdad := escondidos(base, w)
	m := Volar(base, OrganismoVenn(base, w), []int{2, 7, 12})
	got := append([]int(nil), m.Pliegues...)
	sort.Ints(got)
	sort.Ints(verdad)
	if len(got) != len(verdad) {
		t.Fatalf("found %v, truth %v", got, verdad)
	}
	for i := range got {
		if got[i] != verdad[i] {
			t.Fatalf("found %v, truth %v", got, verdad)
		}
	}
}
