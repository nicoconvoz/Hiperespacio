package tejido

import (
	"math"
	"testing"
)

// The vortex of the Seven lives in a 15-cube. Its core is the vertical line
// of plaquette centres (7.5, 7.5, z); the cut is the set of +y links from
// y = 7 to y = 8 with x in 8..14. The cut ends at the core and at the seam
// x = 14.5 -> 0, where the anti-vortex sits.
func vorticeDePrueba(base int) *Vortice {
	return NuevoVortice(15, base, 7, 7)
}

// V1, HOLONOMY, pre-registered: carrying the clock around a closed loop
// multiplies it by 2 (one step of the Captain's clock) around the core, by
// the inverse of 2 around the anti-vortex, and by 1 around both or neither.
func TestHolonomyOfTheSeven(t *testing.T) {
	v := vorticeDePrueba(10)
	rect := func(x0, y0, x1, y1 int) int {
		return v.Holonomia(x0, y0, x1, y1, 1)
	}
	if got := rect(6, 6, 9, 9); got != 2 {
		t.Errorf("around the core: 1 -> %d, want 2", got)
	}
	if got := rect(12, 5, 16, 10); got != 5 { // 2*5 = 10 = 1 mod 9
		t.Errorf("around the anti-vortex: 1 -> %d, want 5", got)
	}
	if got := rect(5, 5, 17, 10); got != 1 {
		t.Errorf("around both: 1 -> %d, want 1", got)
	}
	if got := rect(1, 1, 4, 4); got != 1 {
		t.Errorf("around neither: 1 -> %d, want 1", got)
	}
}

// V2, AHARONOV-BOHM, pre-registered: a bat far from the core listens for
// mass that comes back to it with the clock TURNED (any state other than the
// one it left with). Such mass needs a path around the core or the
// anti-vortex, so it is exactly zero - never touched, no rounding involved -
// until the length of the shortest such loop through the bat, and positive
// at that length. The vortex is heard without being touched.
func TestVortexIsHeardWithoutTouching(t *testing.T) {
	v := vorticeDePrueba(10)
	x, y, z := 3, 7, 7
	want := v.LazoMinimo(x, y)
	if want != 10 { // around the anti-vortex across the seam: 4 wide, 1 tall
		t.Fatalf("shortest loop %d, want 10", want)
	}
	eco := v.Retorno(x, y, z, 1, want+2)
	for t2 := 0; t2 < want; t2++ {
		if eco[t2] != 0 {
			t.Fatalf("turned echo %v at t=%d before the loop length %d", eco[t2], t2, want)
		}
	}
	if eco[want] <= 0 {
		t.Errorf("no turned echo at the loop length %d", want)
	}
}

// V3, ENTERING FROM THE THIRD DIMENSION, pre-registered: born in the prison
// (clock state 3) at hop distance d from the eye, the walker has exactly zero
// mass in the ring until it can reach an eye site (step d); then it enters
// through the Captain's branches, the door is one-way (prison mass never
// grows), and mass is conserved.
func TestEnteringTheVortexFromTheThirdDimension(t *testing.T) {
	v := vorticeDePrueba(10)
	x, y, z := 7, 2, 7
	d := v.DistanciaAlOjo(x, y, z)
	anillo, carcel, total := v.Entrar(x, y, z, 3, 3*d)
	for s := 0; s < d; s++ {
		if anillo[s] != 0 {
			t.Fatalf("ring mass %v at step %d before reaching the eye (d=%d)", anillo[s], s, d)
		}
	}
	if anillo[d+1] <= 0 {
		t.Errorf("no ring mass after reaching the eye")
	}
	for s := 1; s < len(carcel); s++ {
		if carcel[s] > carcel[s-1]+1e-15 {
			t.Fatalf("prison mass grew at step %d: one-way door broken", s)
		}
		if math.Abs(total[s]-1) > 1e-12 {
			t.Fatalf("mass not conserved at step %d: %v", s, total[s])
		}
	}
}

// V4, THE BASE DECIDES HOW MANY VORTICES, pre-registered: a walker born in
// clock state 1 visits every unit of the clock only where 2 is a primitive
// root of b-1. Base 10 (mod 9): all 6 faces, one vortex. Base 8 (mod 7):
// only {1, 2, 4}, two vortices. Base 12 (mod 11): all 10.
func TestTheBaseDecidesHowManyVortices(t *testing.T) {
	casos := []struct{ base, caras, vortices int }{{10, 6, 1}, {8, 3, 2}, {12, 10, 1}, {18, 8, 2}}
	for _, c := range casos {
		v := vorticeDePrueba(c.base)
		if got := v.CarasVisitadas(1, 400); got != c.caras {
			t.Errorf("base %d: walker visited %d faces, want %d", c.base, got, c.caras)
		}
		if got := v.Vortices(); got != c.vortices {
			t.Errorf("base %d: %d vortices, want %d", c.base, got, c.vortices)
		}
	}
}
