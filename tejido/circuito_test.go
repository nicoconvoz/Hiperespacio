package tejido

import (
	"math"
	"sort"
	"testing"
)

// The tridiagonal QL solver against a matrix with a known spectrum.
func TestSymmetricEigenvaluesKnown(t *testing.T) {
	a := [][]float64{{2, -1, 0, 0}, {-1, 2, -1, 0}, {0, -1, 2, -1}, {0, 0, -1, 2}}
	ev := AutovaloresSim(a)
	for k := 1; k <= 4; k++ {
		want := 2 - 2*math.Cos(float64(k)*math.Pi/5)
		if math.Abs(ev[k-1]-want) > 1e-12 {
			t.Fatalf("eigenvalue %d: %v, want %v", k, ev[k-1], want)
		}
	}
}

// THE TWO ROADS, pre-registered: the spectrum of the whole Seven circuit (9
// wires per junction, the cut wiring r -> 2r mod 9) equals, value by value,
// the union of the 9 sector spectra: the plain lattice threaded by flux
// 0, 1/6, ..., 5/6 (the ring), 0 and 1/2 (the prison pair 3, 6) and 0 (9).
func TestCircuitSpectrumIsSixFluxesSuperposed(t *testing.T) {
	c := NuevoCircuito(6, 2, 2)
	todo := AutovaloresSim(c.Laplaciano())
	var sectores []float64
	for _, f := range c.Flujos() {
		sectores = append(sectores, c.EspectroSector(f)...)
	}
	sort.Float64s(sectores)
	if len(todo) != len(sectores) {
		t.Fatalf("%d eigenvalues vs %d from sectors", len(todo), len(sectores))
	}
	for i := range todo {
		if math.Abs(todo[i]-sectores[i]) > 1e-9 {
			t.Fatalf("eigenvalue %d: whole %v, sectors %v", i, todo[i], sectores[i])
		}
	}
}

// AHARONOV-BOHM, pre-registered: the flux changes the spectrum (1/6 differs
// from 0) although no wire is twisted locally, and flux k/6 sounds exactly
// like (6-k)/6 (time reversal).
func TestFluxShiftsTheSpectrum(t *testing.T) {
	c := NuevoCircuito(8, 3, 3)
	e0, e1, e5 := c.EspectroSector(0), c.EspectroSector(1.0/6), c.EspectroSector(5.0/6)
	dif := 0.0
	for i := range e0 {
		dif = math.Max(dif, math.Abs(e0[i]-e1[i]))
		if math.Abs(e1[i]-e5[i]) > 1e-10 {
			t.Fatalf("flux 1/6 and 5/6 differ at %d: %v vs %v", i, e1[i], e5[i])
		}
	}
	if dif < 1e-6 {
		t.Errorf("flux 1/6 did not move the spectrum (max shift %v)", dif)
	}
}

// ONLY TOPOLOGY MATTERS, pre-registered: moving the cut to another row with
// the same ends (core and seam) leaves every frequency unchanged.
func TestOnlyTopologyMatters(t *testing.T) {
	a := NuevoCircuito(8, 3, 3)
	b := NuevoCircuito(8, 3, 3)
	b.filaCorte = 5 // the cut leaves the core by a different path
	b.desvio = true
	ea, eb := AutovaloresSim(a.Laplaciano()), AutovaloresSim(b.Laplaciano())
	for i := range ea {
		if math.Abs(ea[i]-eb[i]) > 1e-9 {
			t.Fatalf("eigenvalue %d changed with the cut path: %v vs %v", i, ea[i], eb[i])
		}
	}
}

// THE CIRCUIT IN TIME, pre-registered: (a) leapfrog conserves the circuit's
// energy (max relative wobble below 1e-3); (b) the sum of the 9 wires obeys
// the plain circuit exactly: it is the vortex-free shadow.
func TestTimeEvolutionConservesAndProjects(t *testing.T) {
	c := NuevoCircuito(16, 5, 7)
	s := c.Pulso(3, 7, 1, 1.5)
	plano := NuevoCircuito(16, -1, -1)
	sp := plano.Pulso(3, 7, 1, 1.5)
	e0 := s.Energia()
	peor := 0.0
	for paso := 0; paso < 2000; paso++ {
		s.Paso(0.05)
		sp.Paso(0.05)
		peor = math.Max(peor, math.Abs(s.Energia()/e0-1))
	}
	if peor > 1e-3 {
		t.Errorf("energy wobble %v", peor)
	}
	n := c.L * c.L
	for site := 0; site < n; site++ {
		suma, sumaP := 0.0, 0.0
		for r := 0; r < c.m; r++ {
			suma += s.V[site*c.m+r]
			sumaP += sp.V[site*c.m+r]
		}
		if math.Abs(suma-sumaP) > 1e-10 {
			t.Fatalf("site %d: wire sum %v, plain circuit %v", site, suma, sumaP)
		}
	}
}

// pureza is the circular mean of a site's six ring wires on the clock wheel.
func pureza(e []float64) float64 {
	orden := []int{1, 2, 4, 8, 7, 5}
	var zr, zi, tot float64
	for j, r := range orden {
		tot += e[r]
		zr += e[r] * math.Cos(float64(j)*math.Pi/3)
		zi += e[r] * math.Sin(float64(j)*math.Pi/3)
	}
	if tot == 0 {
		return 0
	}
	return math.Hypot(zr, zi) / tot
}

// recortar zeroes the pulse beyond distance R of (x, y): a source with
// compact support, so that it lies wholly outside a chosen region.
func recortar(s *Estado, x, y int, R float64) {
	c := s.c
	for yy := 0; yy < c.L; yy++ {
		for xx := 0; xx < c.L; xx++ {
			dx, dy := float64(arco(c.L, xx, x)), float64(arco(c.L, yy, y))
			if dx*dx+dy*dy > R*R {
				for r := 0; r < c.m; r++ {
					s.V[(yy*c.L+xx)*c.m+r] = 0
				}
			}
		}
	}
	s.aceleracion()
}

// THE WHITE IS PHYSICAL, pre-registered: soldering the crossed connector
// along a different path rotates the clock wheel in the region between the
// two paths but leaves the purity of the colour (how white each site is)
// unchanged, site by site - PROVIDED the injected pulse does not touch that
// region. (First version: a Gaussian pulse whose infinite tail reached into
// the region, so "wire 1" there was physically a different wire in each
// circuit; the purity differed. The claim is narrower than first written.)
func TestWhitenessDoesNotDependOnTheConnector(t *testing.T) {
	a := NuevoCircuito(16, 5, 7)
	b := NuevoCircuito(16, 5, 7)
	b.filaCorte, b.desvio = 11, true
	sa, sb := a.Pulso(2, 2, 1, 1.5), b.Pulso(2, 2, 1, 1.5)
	recortar(sa, 2, 2, 3)
	recortar(sb, 2, 2, 3) // between the cuts: x 6..15, y 8..11 - untouched
	for paso := 0; paso < 1200; paso++ {
		sa.Paso(0.125)
		sb.Paso(0.125)
	}
	ea, eb := sa.EnergiaLocal(), sb.EnergiaLocal()
	distintos := 0
	for site := 0; site < 16*16; site++ {
		pa, pb := pureza(ea[site*9:site*9+9]), pureza(eb[site*9:site*9+9])
		if math.Abs(pa-pb) > 1e-9 {
			t.Fatalf("site %d: purity %v vs %v", site, pa, pb)
		}
		for r := 0; r < 9; r++ {
			if math.Abs(ea[site*9+r]-eb[site*9+r]) > 1e-9 {
				distintos++
				break
			}
		}
	}
	if distintos == 0 {
		t.Errorf("the two connectors gave identical wires everywhere: the control is blind")
	}
}
