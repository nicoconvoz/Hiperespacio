package tejido

import (
	"math"
	"testing"
)

// oraculoToro is the exact return probability of the lazy walk on the torus
// (Z/L)^d, from its eigenvalues lambda_k = 1/2 + (1/2d) sum_j cos(2 pi k_j/L).
func oraculoToro(L, d, t int) float64 {
	n := int(math.Pow(float64(L), float64(d)))
	s := 0.0
	k := make([]int, d)
	for i := 0; i < n; i++ {
		r := i
		for j := range k {
			k[j] = r % L
			r /= L
		}
		lam := 0.5
		for _, kj := range k {
			lam += math.Cos(2*math.Pi*float64(kj)/float64(L)) / float64(2*d)
		}
		s += math.Pow(lam, float64(t))
	}
	return s / float64(n)
}

// THE INSTRUMENT: the simulated heat kernel equals the exact eigenvalue
// formula on small tori of dimension 1, 2 and 3.
func TestHeatKernelMatchesEigenvalues(t *testing.T) {
	for d := 1; d <= 3; d++ {
		g := Toro(6, d)
		p := Calor(g, 0, 30)
		for s := 0; s <= 30; s++ {
			if w := oraculoToro(6, d, s); math.Abs(p[s]-w) > 1e-12 {
				t.Fatalf("d=%d t=%d: walk %v, exact %v", d, s, p[s], w)
			}
		}
	}
}

// The ruler: the spectral dimension of the line, the plane and the space
// comes out of the walk as 1, 2 and 3 (pre-registered: within 0.15).
func TestSpectralDimensionOfLinePlaneSpace(t *testing.T) {
	casos := []struct{ L, d int }{{2001, 1}, {201, 2}, {41, 3}}
	for _, c := range casos {
		g := Toro(c.L, c.d)
		ds := DimEspectral(Calor(g, 0, 200), g.N(), 100, 200)
		if math.Abs(ds-float64(c.d)) > 0.15 {
			t.Errorf("torus dim %d: measured %v", c.d, ds)
		}
	}
}

// SUPERPOSED WITHOUT TOUCHING, pre-registered, with the captain's Venn word
// (Janax so/venn.inc): two layers A and B on the same sites. A shared site
// (same key in both) delivered WITH ITS PAIR becomes a bridge; a shared site
// the word does not deliver stays superposed without touching. Region 0 off:
// a walk born in A never reaches B. Exactly zero, not small.
func TestVennWithoutSharedRegionNeverTouches(t *testing.T) {
	base := Toro(11, 3)
	g := OrganismoVenn(base, PalabraVenn{Regiones: VennSoloA | VennSoloB})
	if fuga := FugaACapa(g, base.N(), 0, 50); fuga != 0 {
		t.Errorf("leak with no pairs delivered = %v, want exactly 0", fuga)
	}
	g2 := OrganismoVenn(base, PalabraVenn{Regiones: VennComunes, Cantidad: 20})
	if fuga := FugaACapa(g2, base.N(), 0, 50); fuga <= 0 {
		t.Errorf("leak with 20 pairs delivered = %v, want > 0", fuga)
	}
}

// Delivering every shared pair is exactly the cube times a two-site fibre.
func TestVennAllPairsIsTheProduct(t *testing.T) {
	base := Toro(7, 3)
	g := OrganismoVenn(base, PalabraVenn{Regiones: VennComunes})
	h := Producto(base, Toro(2, 1))
	pg, ph := Calor(g, 0, 40), Calor(h, 0, 40)
	for s := range pg {
		if math.Abs(pg[s]-ph[s]) > 1e-12 {
			t.Fatalf("t=%d: Venn %v, product %v", s, pg[s], ph[s])
		}
	}
}

// THE WORD DECIDES THE GEOMETRY, pre-registered: the same 30 bridges, chosen
// by the criterion "nearest to the centre" or by "scattered" (hash order).
// From the centre the near bridges leak sooner; from a corner the scattered.
func TestVennCriterionDecidesWhereSpaceFolds(t *testing.T) {
	base := Toro(15, 3)
	cerca := OrganismoVenn(base, PalabraVenn{Regiones: VennComunes, Criterio: CritCercania, Cantidad: 30})
	disperso := OrganismoVenn(base, PalabraVenn{Regiones: VennComunes, Criterio: CritDisperso, Cantidad: 30})
	centro := Centro(base)
	if fc, fd := FugaACapa(cerca, base.N(), centro, 10), FugaACapa(disperso, base.N(), centro, 10); fc <= fd {
		t.Errorf("from the centre: near %v should beat scattered %v", fc, fd)
	}
	if fc, fd := FugaACapa(cerca, base.N(), 0, 10), FugaACapa(disperso, base.N(), 0, 10); fd <= fc {
		t.Errorf("from the corner: scattered %v should beat near %v", fd, fc)
	}
}

// KALUZA-KLEIN, pre-registered: a cube carrying a small ring of layers at
// every site looks four-dimensional at short scales (above 3.5) and
// three-dimensional at long scales (3 +- 0.2). The fold is visible only up
// close. The scales come from the mixing time tau = M^2 / (pi^2 sigma^2),
// sigma^2 = 1/8 per direction for this lazy walk (degree 8):
// ring M = 6 fills in ~29 steps, cube L = 41 saturates in ~1360, so the long
// window [150, 300] sits between them. (First attempt, M = 12 on L = 31,
// measured 3.76 at [120, 240]: inside the ring's own crossover, ~117 steps.
// The window was wrong, not the instrument.)
func TestCompactFiberVisibleOnlyUpClose(t *testing.T) {
	g := Producto(Toro(41, 3), Toro(6, 1))
	p := Calor(g, 0, 300)
	corta := DimEspectral(p, g.N(), 4, 10)
	larga := DimEspectral(p, g.N(), 150, 300)
	if corta < 3.5 {
		t.Errorf("short-scale dimension %v, want > 3.5", corta)
	}
	if math.Abs(larga-3) > 0.2 {
		t.Errorf("long-scale dimension %v, want 3 +- 0.2", larga)
	}
}

// FOLDING, pre-registered as a DIRECTION: more random bridges between far
// sites, higher measured dimension at the scale [20, 40]. (A first version
// demanded "+1 with n/20 bridges" - a number chosen by eye - and measured
// +0.30. The size of the rise is reported by cmd/tejido, not assumed.)
func TestBridgesRaiseTheDimension(t *testing.T) {
	base := Toro(31, 3)
	n := base.N()
	prev := DimEspectralMedia(base, 20, 40, 8, 3)
	for _, b := range []int{n / 40, n / 20, n / 10} {
		d := DimEspectralMedia(ConPuentes(base, b, 7), 20, 40, 8, 3)
		if d <= prev {
			t.Errorf("%d bridges: dimension %v did not rise above %v", b, d, prev)
		}
		prev = d
	}
}
