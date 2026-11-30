package tejido

import (
	"math"
	"testing"
)

// The first twenty zeros of zeta (Odlyzko's tables). Used ONLY as the judge:
// the prime side never reads them.
var cerosJuez = []float64{
	14.134725142, 21.022039639, 25.010857580, 30.424876126, 32.935061588,
	37.586178159, 40.918719012, 43.327073281, 48.005150881, 49.773832478,
	52.970321478, 56.446247697, 59.347044003, 60.831778525, 65.112544048,
	67.079810529, 69.546401711, 72.067157674, 75.704690699, 77.144840069,
}

// Complex digamma against known values: psi(1) = -gamma_Euler,
// psi(1/2) = -gamma - 2 ln 2.
func TestDigammaKnownValues(t *testing.T) {
	const ge = 0.5772156649015329
	if d := real(Digamma(1)) + ge; math.Abs(d) > 1e-12 {
		t.Errorf("psi(1) off by %v", d)
	}
	if d := real(Digamma(0.5)) + ge + 2*math.Ln2; math.Abs(d) > 1e-12 {
		t.Errorf("psi(1/2) off by %v", d)
	}
}

// THE INSTRUMENT: for one bump the prime side of the explicit formula must
// equal the sum over the judge's zeros.
func TestPrimeSideMatchesZeroSide(t *testing.T) {
	w := NuevaWeil(200000)
	for _, c := range []float64{14.13, 25, 40} {
		b := []float64{c}
		primos := w.Gram(b, 1)[0][0]
		ceros := GramCeros(b, 1, cerosJuez)[0][0]
		if math.Abs(primos-ceros) > 1e-6 {
			t.Errorf("bump at %v: primes %v vs zeros %v", c, primos, ceros)
		}
	}
}

// ruido is the instrument's own noise: the largest entrywise gap between the
// prime-side and the zero-side forms on the same bumps.
func ruido(w *Weil, b []float64) float64 {
	p, c := w.Gram(b, 1), GramCeros(b, 1, cerosJuez)
	r := 0.0
	for i := range p {
		for j := range p {
			r = math.Max(r, math.Abs(p[i][j]-c[i][j]))
		}
	}
	return r
}

// Bumps every 1.0 over [10, 50] with width 1: they overlap, so combinations
// can wrap around any single point. (A first version with bumps every 5.0
// could not, and its control "passed" on a -1.5e-23 rounding residue - a
// blind detector. Kept here as the reason for the spacing.)
var centrosDensos = Centros(10, 50, 41)

// THE SHADOW, pre-registered: the Weil form built from primes alone is
// positive semidefinite within the instrument's own noise.
func TestWeilFormFromPrimesIsPositive(t *testing.T) {
	w := NuevaWeil(200000)
	n := ruido(w, centrosDensos)
	if n > 1e-8 {
		t.Fatalf("instrument noise %v too large to judge", n)
	}
	ev := AutovaloresN(w.Gram(centrosDensos, 1))
	if ev[0] < -10*n*float64(len(centrosDensos)) {
		t.Errorf("lowest eigenvalue %v below the noise floor %v", ev[0], n)
	}
}

// CONTROL, pre-registered: one escaped quartet (beta = 0.5 +- 0.4 at height
// 30) added to the judge's zeros must push the lowest eigenvalue a thousand
// times below the instrument's noise. The form is not blind.
func TestEscapedZeroBreaksTheForm(t *testing.T) {
	n := ruido(NuevaWeil(200000), centrosDensos)
	g := GramCerosConFuga(centrosDensos, 1, cerosJuez, 0.4, 30)
	if ev := AutovaloresN(g); ev[0] > -1000*n {
		t.Errorf("escaped quartet: lowest %v, not below -1000*noise = %v", ev[0], -1000*n)
	}
}
