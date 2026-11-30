package tejido

import (
	"math"
	"math/cmplx"
)

// THE CHAIN (floor 4). The toy behind the central trick of Alpöge's
// announced proof (remark.pdf, footnote 3): the "path" quadric
//
//	Q_k(x) = x1*x2 + x2*x3 + ... + x(k-1)*xk   over F_p,
//
// and its exponential sum S_k(h) = sum_x e_p(h * Q_k(x)). Each term of Q
// links two neighbours, so the sum is a product of transfer matrices
// M_ab = e_p(h*a*b): SERIES IS A MATRIX PRODUCT. For h != 0, M/sqrt(p) is
// unitary, so every link cancels exactly sqrt(p).
//
// The control is the star x1*(x2 + ... + xk): every link hangs in PARALLEL
// from one point. It cancels once and never again.

func raices(p int) []complex128 {
	r := make([]complex128, p)
	for j := range r {
		r[j] = cmplx.Exp(complex(0, 2*math.Pi*float64(j)/float64(p)))
	}
	return r
}

// SumaCadena computes S_k(h) for the path by k-1 transfer steps.
func SumaCadena(p, k, h int) complex128 {
	e := raices(p)
	v := make([]complex128, p)
	for a := range v {
		v[a] = 1
	}
	for paso := 1; paso < k; paso++ {
		w := make([]complex128, p)
		for b := 0; b < p; b++ {
			for a := 0; a < p; a++ {
				w[b] += v[a] * e[(h*a%p*b)%p]
			}
		}
		v = w
	}
	var s complex128
	for _, x := range v {
		s += x
	}
	return s
}

// SumaEstrella computes the sum for the star x1*(x2+...+xk):
// sum over x1 of (sum over y of e_p(h*x1*y))^(k-1).
func SumaEstrella(p, k, h int) complex128 {
	e := raices(p)
	var s complex128
	for x1 := 0; x1 < p; x1++ {
		var inner complex128
		for y := 0; y < p; y++ {
			inner += e[(h*x1%p*y)%p]
		}
		s += cmplx.Pow(inner, complex(float64(k-1), 0))
	}
	return s
}

// ContarCerosCaja counts x in [0, L)^k with Q_k(x) = 0 mod p, by a dynamic
// program over (last coordinate, partial sum mod p). It never uses the
// exponential sums: it is the independent judge.
func ContarCerosCaja(p, k, L int) int64 {
	cuenta := make([][]int64, L)
	for a := range cuenta {
		cuenta[a] = make([]int64, p)
		cuenta[a][0] = 1
	}
	for paso := 1; paso < k; paso++ {
		nueva := make([][]int64, L)
		for b := range nueva {
			nueva[b] = make([]int64, p)
		}
		for a := 0; a < L; a++ {
			for s, c := range cuenta[a] {
				if c == 0 {
					continue
				}
				for b := 0; b < L; b++ {
					nueva[b][(s+a*b)%p] += c
				}
			}
		}
		cuenta = nueva
	}
	var n int64
	for a := range cuenta {
		n += cuenta[a][0]
	}
	return n
}

// ExponenteUmbral is the box size, as a power of p, above which the main
// term L^k beats the chain bound (p-1) p^((k-1)/2) L:
// L^(k-1) > p^((k+1)/2), i.e. L > p^((k+1)/(2(k-1))). It falls to 1/2.
func ExponenteUmbral(k int) float64 {
	return float64(k+1) / float64(2*(k-1))
}
