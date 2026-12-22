package tejido

import "testing"

// The compass plane: a 21-torus with two vortices on the row y = 10.
// Vortex A (the Seven, r -> 2r mod 9) at x = 5.5; vortex B (r -> r+1 mod 9)
// at x = 13.5. Each cut runs from its core rightwards to the seam.
func brujulaDePrueba() *Brujula { return NuevaBrujula(21, 5, 13, 10) }

// ORDER MATTERS, pre-registered: going around A then B takes the clock from 1
// to 3; around B then A, from 1 to 4. Different melody, different place.
func TestMelodyOrderMatters(t *testing.T) {
	b := brujulaDePrueba()
	if got := b.Tocar(1, "AB"); got != 3 {
		t.Errorf("A then B: 1 -> %d, want 3", got)
	}
	if got := b.Tocar(1, "BA"); got != 4 {
		t.Errorf("B then A: 1 -> %d, want 4", got)
	}
}

// The melody played on the lattice: carrying the clock around a real loop
// that encircles A, then a real loop that encircles B, gives the same result
// as the word. The compass's algebra is the plane's geometry.
func TestMelodyIsTheLatticeHolonomy(t *testing.T) {
	b := brujulaDePrueba()
	for _, w := range []string{"A", "B", "AB", "BA", "aB", "AAb", "BBBA"} {
		if got, want := b.Recorrer(1, w), b.Tocar(1, w); got != want {
			t.Errorf("word %s: lattice %d, algebra %d", w, got, want)
		}
	}
}

// UNEXPLORED PLACES, pre-registered: with the Seven alone the walker reaches
// the 6 ring faces; with both vortices it reaches all 9 sheets, the prison
// included, with no branches. The two twists generate 54 moves (the affine
// group of Z/9: 9 shifts times 6 units).
func TestTwoVorticesOpenEverySheet(t *testing.T) {
	b := brujulaDePrueba()
	if n := len(b.Alcanzables(1, "A")); n != 6 {
		t.Errorf("with A alone %d sheets, want 6", n)
	}
	if n := len(b.Alcanzables(1, "AB")); n != 9 {
		t.Errorf("with A and B %d sheets, want 9", n)
	}
	if n := b.TamanoGrupo(); n != 54 {
		t.Errorf("group of moves has %d elements, want 54", n)
	}
}

// THE COMPASS, pre-registered: for every target sheet it returns a shortest
// melody that, played, lands exactly there; and no shorter melody does.
func TestCompassFindsShortestMelody(t *testing.T) {
	b := brujulaDePrueba()
	for meta := 0; meta < 9; meta++ {
		w := b.Rumbo(1, meta)
		if got := b.Tocar(1, w); got != meta {
			t.Fatalf("target %d: melody %q lands on %d", meta, w, got)
		}
		for _, corta := range palabras(len(w) - 1) {
			if b.Tocar(1, corta) == meta {
				t.Fatalf("target %d: %q is shorter than %q", meta, corta, w)
			}
		}
	}
}

func palabras(n int) []string {
	if n < 0 {
		return nil
	}
	out := []string{""}
	for k := 0; k < n; k++ {
		var sig []string
		for _, p := range out {
			for _, c := range "AaBb" {
				sig = append(sig, p+string(c))
			}
		}
		out = append(out, sig...)
	}
	return out
}

// THE CONTROL, pre-registered: real walkers on the 9-wire plane, born on wire
// 1. With only the Seven, the prison wires hold exactly zero mass; with both
// vortices they hold mass. The compass's unexplored places are really there.
func TestWalkersReachThePrisonOnlyWithTwoVortices(t *testing.T) {
	soloA := NuevaBrujula(21, 5, -1, 10)
	dos := brujulaDePrueba()
	ma := soloA.MasaPorHilo(3, 10, 1, 300)
	md := dos.MasaPorHilo(3, 10, 1, 300)
	for _, r := range []int{0, 3, 6} {
		if ma[r] != 0 {
			t.Errorf("A alone: prison wire %d holds %v, want exactly 0", r, ma[r])
		}
		if md[r] <= 0 {
			t.Errorf("A and B: prison wire %d holds %v, want > 0", r, md[r])
		}
	}
}

// Yui's control (H10): B alone already reaches the 9 sheets, so coverage is
// not what the pair adds. Distances are: over the 72 ordered pairs of distinct
// sheets, the shortest melodies add up to 180 turns with B and 122 with both.
func TestSevenShortensTheTripBAloneCovers(t *testing.T) {
	b := brujulaDePrueba()
	if n := len(b.Alcanzables(1, "B")); n != 9 {
		t.Errorf("with B alone %d sheets, want 9", n)
	}
	for _, c := range []struct {
		letras    string
		suma, max int
	}{{"Bb", 180, 4}, {"AaBb", 122, 3}} {
		suma, lejos := 0, 0
		for origen := 0; origen < 9; origen++ {
			dist := map[int]int{origen: 0}
			for cola := []int{origen}; len(cola) > 0; cola = cola[1:] {
				for _, l := range c.letras {
					s := b.Tocar(cola[0], string(l))
					if _, ok := dist[s]; !ok {
						dist[s] = dist[cola[0]] + 1
						cola = append(cola, s)
					}
				}
			}
			for _, d := range dist {
				suma += d
				lejos = max(lejos, d)
			}
		}
		if suma != c.suma || lejos != c.max {
			t.Errorf("%s: total %d, farthest %d; want %d, %d", c.letras, suma, lejos, c.suma, c.max)
		}
	}
}
