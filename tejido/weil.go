package tejido

import (
	"math"
	"math/cmplx"
	"math/rand"
	"sort"
)

// THE SHADOW OF THE MISSING FABRIC. For the integers nobody has built the
// surface "Spec Z x Spec Z", but its Hodge index has a known shadow: Weil's
// positivity. If every zero sits on the line, then for every test function
// phi the quadratic form
//
//	W(phi) = sum over zeros gamma of |phi(gamma)|^2
//
// is >= 0. The explicit formula rewrites that same number using ONLY the
// primes and the archimedean place:
//
//	sum_gamma h(gamma) = h(i/2) + h(-i/2) - g(0) log pi
//	                   + (1/2pi) int h(r) Re psi(1/4 + i r/2) dr
//	                   - 2 sum_n Lambda(n) n^(-1/2) g(log n),
//
// with g(u) = (1/2pi) int h(r) e^(iru) dr. Here h = phi_j * phi_k over a
// family of even Gaussian bumps phi_j(r) = e^(-(r-t_j)^2/2s^2) + e^(-(r+t_j)^2/2s^2),
// so every term has a closed form except the archimedean integral.

// Weil holds the prime-side data: the von Mangoldt weights up to a ceiling.
type Weil struct {
	logn []float64 // log n for every prime power n
	peso []float64 // Lambda(n) / sqrt(n)
}

// NuevaWeil sieves the prime powers up to tope.
func NuevaWeil(tope int) *Weil {
	w := &Weil{}
	criba := make([]bool, tope+1)
	for p := 2; p <= tope; p++ {
		if criba[p] {
			continue
		}
		for m := p * p; m <= tope; m += p {
			criba[m] = true
		}
		lp := math.Log(float64(p))
		for n := p; n <= tope; n *= p {
			w.logn = append(w.logn, math.Log(float64(n)))
			w.peso = append(w.peso, lp/math.Sqrt(float64(n)))
			if n > tope/p {
				break
			}
		}
	}
	return w
}

// NuevaWeilCramer is the decoy: each n >= 3 is declared "prime" with
// probability 1/log n (Cramer's model), weight log n, no prime powers. Same
// density as the true primes, none of their order.
func NuevaWeilCramer(tope int, semilla int64) *Weil {
	r := rand.New(rand.NewSource(semilla))
	w := &Weil{logn: []float64{math.Log(2)}, peso: []float64{math.Log(2) / math.Sqrt(2)}}
	for n := 3; n <= tope; n++ {
		ln := math.Log(float64(n))
		if r.Float64() < 1/ln {
			w.logn = append(w.logn, ln)
			w.peso = append(w.peso, ln/math.Sqrt(float64(n)))
		}
	}
	return w
}

// Centros spreads n bump centres evenly over [a, b].
func Centros(a, b float64, n int) []float64 {
	c := make([]float64, n)
	for i := range c {
		c[i] = a + (b-a)*float64(i)/float64(n-1)
	}
	return c
}

// gauss is one term C * exp(-(r-c)^2 / s^2) of h = phi_j * phi_k.
type gauss struct{ C, c float64 }

func producto(tj, tk, s float64) []gauss {
	var out []gauss
	for _, a := range []float64{tj, -tj} {
		for _, b := range []float64{tk, -tk} {
			out = append(out, gauss{math.Exp(-(a - b) * (a - b) / (4 * s * s)), (a + b) / 2})
		}
	}
	return out
}

// Gram builds the Weil form on the bumps from the primes alone.
func (w *Weil) Gram(centros []float64, s float64) [][]float64 {
	R := 0.0
	for _, t := range centros {
		R = math.Max(R, t)
	}
	R += 12 * s
	const dr = 0.005
	nr := int(R/dr) + 1
	rePsi := make([]float64, nr)
	for i := range rePsi {
		rePsi[i] = real(Digamma(complex(0.25, float64(i)*dr/2)))
	}
	n := len(centros)
	g := make([][]float64, n)
	for j := range g {
		g[j] = make([]float64, n)
	}
	for j := 0; j < n; j++ {
		for k := j; k < n; k++ {
			terms := producto(centros[j], centros[k], s)
			// h(i/2) + h(-i/2) = 2 Re h(i/2)
			var hi complex128
			for _, q := range terms {
				z := complex(-q.c, 0.5)
				hi += complex(q.C, 0) * cmplx.Exp(-z*z/complex(s*s, 0))
			}
			polo := 2 * real(hi)
			// g(u) = sum C s/(2 sqrt pi) cos(c u) e^(-s^2 u^2 / 4)
			gu := func(u float64) float64 {
				v := 0.0
				for _, q := range terms {
					v += q.C * math.Cos(q.c*u)
				}
				return v * s / (2 * math.Sqrt(math.Pi)) * math.Exp(-s*s*u*u/4)
			}
			// archimedean integral, h even: (1/2pi) * 2 * int_0^R
			arq := 0.0
			for i := 0; i < nr; i++ {
				r := float64(i) * dr
				h := 0.0
				for _, q := range terms {
					h += q.C * math.Exp(-(r-q.c)*(r-q.c)/(s*s))
				}
				wt := 1.0
				if i == 0 {
					wt = 0.5
				}
				arq += wt * h * rePsi[i]
			}
			arq *= dr / math.Pi
			primos := 0.0
			for i, lu := range w.logn {
				primos += w.peso[i] * gu(lu)
			}
			v := polo - gu(0)*math.Log(math.Pi) + arq - 2*primos
			g[j][k], g[k][j] = v, v
		}
	}
	return g
}

func bump(t, s float64, z complex128) complex128 {
	a := z - complex(t, 0)
	b := z + complex(t, 0)
	d := complex(2*s*s, 0)
	return cmplx.Exp(-a*a/d) + cmplx.Exp(-b*b/d)
}

// GramCeros is the judge: the same form summed over the given zeros (both
// signs of each ordinate).
func GramCeros(centros []float64, s float64, ceros []float64) [][]float64 {
	return gramSobre(centros, s, ceros, nil)
}

// GramCerosConFuga adds one escaped quartet 1/2 +- delta +- i*altura.
func GramCerosConFuga(centros []float64, s float64, ceros []float64, delta, altura float64) [][]float64 {
	fuga := []complex128{
		complex(altura, -delta), complex(altura, delta),
		complex(-altura, -delta), complex(-altura, delta),
	}
	return gramSobre(centros, s, ceros, fuga)
}

func gramSobre(centros []float64, s float64, ceros []float64, extra []complex128) [][]float64 {
	n := len(centros)
	g := make([][]float64, n)
	for j := range g {
		g[j] = make([]float64, n)
		for k := 0; k < n; k++ {
			var v complex128
			for _, y := range ceros {
				v += 2 * bump(centros[j], s, complex(y, 0)) * bump(centros[k], s, complex(y, 0))
			}
			for _, z := range extra {
				v += bump(centros[j], s, z) * bump(centros[k], s, z)
			}
			g[j][k] = real(v)
		}
	}
	return g
}

// Digamma is psi(z) for Re z > 0: upward recurrence, then the asymptotic series.
func Digamma(z complex128) complex128 {
	var acc complex128
	for cmplx.Abs(z) < 12 {
		acc -= 1 / z
		z++
	}
	z2 := 1 / (z * z)
	serie := z2 * (1.0/12 - z2*(1.0/120-z2*(1.0/252-z2*(1.0/240-z2*(1.0/132)))))
	return acc + cmplx.Log(z) - 1/(2*z) - serie
}

// AutovaloresN returns the sorted eigenvalues of a symmetric matrix
// (cyclic Jacobi rotations).
func AutovaloresN(m [][]float64) []float64 {
	n := len(m)
	a := make([][]float64, n)
	for i := range m {
		a[i] = append([]float64(nil), m[i]...)
	}
	for barrido := 0; barrido < 200; barrido++ {
		off := 0.0
		for i := 0; i < n; i++ {
			for j := i + 1; j < n; j++ {
				off += a[i][j] * a[i][j]
			}
		}
		if off < 1e-40 {
			break
		}
		for p := 0; p < n; p++ {
			for q := p + 1; q < n; q++ {
				if a[p][q] == 0 {
					continue
				}
				th := (a[q][q] - a[p][p]) / (2 * a[p][q])
				t := math.Copysign(1, th) / (math.Abs(th) + math.Sqrt(th*th+1))
				c := 1 / math.Sqrt(t*t+1)
				s := t * c
				for k := 0; k < n; k++ {
					akp, akq := a[k][p], a[k][q]
					a[k][p] = c*akp - s*akq
					a[k][q] = s*akp + c*akq
				}
				for k := 0; k < n; k++ {
					apk, aqk := a[p][k], a[q][k]
					a[p][k] = c*apk - s*aqk
					a[q][k] = s*apk + c*aqk
				}
			}
		}
	}
	ev := make([]float64, n)
	for i := range ev {
		ev[i] = a[i][i]
	}
	sort.Float64s(ev)
	return ev
}
