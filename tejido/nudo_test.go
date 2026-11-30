package tejido

import (
	"math"
	"testing"
)

// THE KNOT, pre-registered as a direction: random links packed inside a ball
// of radius 3 around the centre of a 21-cube. The local spectral dimension
// (window [3, 8]) is higher at the knot than far from it, and far from it
// stays at 3 within 0.3.
func TestKnotRaisesLocalDimension(t *testing.T) {
	base := Toro(21, 3)
	c := Centro(base)
	g := Nudo(base, c, 3, 300, 11)
	enNudo := DimLocal(g, c, 3, 8)
	lejos := DimLocal(g, 0, 3, 8)
	if enNudo <= lejos {
		t.Errorf("at the knot %v, far %v: want higher at the knot", enNudo, lejos)
	}
	if math.Abs(lejos-3) > 0.3 {
		t.Errorf("far from the knot %v, want 3 +- 0.3", lejos)
	}
}

// The Venn range selects a shell: exactly the sites at distance R.
func TestVennRangeSelectsAShell(t *testing.T) {
	base := Toro(21, 3)
	w := PalabraVenn{Regiones: VennComunes, Criterio: CritCercania, Desde: 6, Hasta: 6}
	k := PlieguesVenn(base, w)
	// sites at L1 distance exactly 6 in 3D: 4*6^2 + 2 = 146
	if len(k) != 146 {
		t.Fatalf("shell has %d sites, want 146", len(k))
	}
	for _, s := range k {
		if distCentro(base, s) != 6 {
			t.Fatalf("site %d at distance %d", s, distCentro(base, s))
		}
	}
}

// THE MEMBRANE, pre-registered: a shell of folds to layer B at radius 6.
// A walker born outside reaches the inside of layer A less than without the
// membrane; the mass it misses is found in layer B; nothing is lost (total
// mass 1 to 1e-12). What hits the membrane is not destroyed: it goes to
// another plane.
func TestMembraneSendsMassToAnotherPlane(t *testing.T) {
	base := Toro(21, 3)
	n := base.N()
	sin := OrganismoVenn(base, PalabraVenn{})
	con := Membrana(base, 6)
	src := sitioEn(base, 10+9, 10, 10) // outside the shell, distance 9
	dentroSin, _, totSin := Reparto(sin, n, src, 6, 60)
	dentroCon, enB, totCon := Reparto(con, n, src, 6, 60)
	if math.Abs(totSin-1) > 1e-12 || math.Abs(totCon-1) > 1e-12 {
		t.Fatalf("mass not conserved: %v, %v", totSin, totCon)
	}
	if dentroCon >= dentroSin {
		t.Errorf("inside A with membrane %v, without %v: want less", dentroCon, dentroSin)
	}
	if enB <= 0 {
		t.Errorf("mass in layer B %v, want > 0", enB)
	}
}

func sitioEn(base *Red, x, y, z int) int {
	L := base.lado
	return (x%L+L)%L + L*((y%L+L)%L) + L*L*((z%L+L)%L)
}
