package tejido

import (
	"math"
	"math/cmplx"
	"testing"
)

// bruteSuma sums e_p(h*Q(x)) over every x in F_p^k for the path or the star.
func bruteSuma(p, k, h int, forma func([]int) int) complex128 {
	x := make([]int, k)
	var s complex128
	for {
		q := ((h * forma(x)) % p + p) % p
		s += cmplx.Exp(complex(0, 2*math.Pi*float64(q)/float64(p)))
		i := 0
		for i < k {
			x[i]++
			if x[i] < p {
				break
			}
			x[i] = 0
			i++
		}
		if i == k {
			return s
		}
	}
}

func camino(x []int) int {
	s := 0
	for i := 0; i+1 < len(x); i++ {
		s += x[i] * x[i+1]
	}
	return s
}

func estrella(x []int) int {
	s := 0
	for i := 1; i < len(x); i++ {
		s += x[0] * x[i]
	}
	return s
}

// V1: the chain as a product of transfer matrices equals the brute-force sum.
func TestChainTransferMatchesBruteForce(t *testing.T) {
	for _, p := range []int{5, 7} {
		for k := 2; k <= 4; k++ {
			for h := 1; h < p; h++ {
				got, want := SumaCadena(p, k, h), bruteSuma(p, k, h, camino)
				if cmplx.Abs(got-want) > 1e-8 {
					t.Fatalf("p=%d k=%d h=%d: transfer %v, brute %v", p, k, h, got, want)
				}
				gs, ws := SumaEstrella(p, k, h), bruteSuma(p, k, h, estrella)
				if cmplx.Abs(gs-ws) > 1e-8 {
					t.Fatalf("star p=%d k=%d h=%d: %v vs %v", p, k, h, gs, ws)
				}
			}
		}
	}
}

// V2, pre-registered: every link cancels exactly sqrt(p). |S| = p^(k/2) for
// even k (the path is nondegenerate) and p^((k+1)/2) for odd k (rank k-1).
func TestEveryLinkCancelsSqrtP(t *testing.T) {
	for _, p := range []int{11, 101} {
		for k := 2; k <= 9; k++ {
			e := float64(k) / 2
			if k%2 == 1 {
				e = float64(k+1) / 2
			}
			want := math.Pow(float64(p), e)
			for _, h := range []int{1, 2, p - 1} {
				got := cmplx.Abs(SumaCadena(p, k, h))
				if math.Abs(got/want-1) > 1e-9 {
					t.Fatalf("p=%d k=%d h=%d: |S|=%v, want %v", p, k, h, got, want)
				}
			}
		}
	}
}

// CONTROL, pre-registered: the star (every link hanging in parallel from one
// point) cancels once and never again: |S| = p^(k-1) for every length.
func TestStarCancelsOnlyOnce(t *testing.T) {
	p := 101
	for k := 2; k <= 9; k++ {
		got := cmplx.Abs(SumaEstrella(p, k, 1))
		want := math.Pow(float64(p), float64(k-1))
		if math.Abs(got/want-1) > 1e-9 {
			t.Fatalf("k=%d: star |S|=%v, want %v", k, got, want)
		}
	}
}

// V3, "sign only": for even k, p*N = p^k + R with R = (p-1) p^(k/2) * eps and
// eps = +1 or -1 exactly. N counted by an independent dynamic program.
func TestZeroCountIsMainTermPlusSign(t *testing.T) {
	for _, p := range []int{11, 31} {
		for k := 2; k <= 8; k += 2 {
			n := ContarCerosCaja(p, k, p)
			r := float64(p)*float64(n) - math.Pow(float64(p), float64(k))
			eps := r / (float64(p-1) * math.Pow(float64(p), float64(k)/2))
			if math.Abs(math.Abs(eps)-1) > 1e-9 {
				t.Fatalf("p=%d k=%d: eps=%v, want +-1", p, k, eps)
			}
		}
	}
}

// V4, pre-registered: in a box [0, L)^k the error obeys the chain bound
// |p*N - L^k| <= (p-1) p^((k-1)/2) L.
func TestBoxCountObeysChainBound(t *testing.T) {
	p := 101
	for k := 2; k <= 7; k++ {
		for _, L := range []int{5, 10, 20, 40, 101} {
			n := ContarCerosCaja(p, k, L)
			err := math.Abs(float64(p)*float64(n) - math.Pow(float64(L), float64(k)))
			cota := float64(p-1) * math.Pow(float64(p), float64(k-1)/2) * float64(L)
			if err > cota*(1+1e-12) {
				t.Fatalf("k=%d L=%d: error %v above bound %v", k, L, err, cota)
			}
		}
	}
}

// The threshold exponent (k+1)/(2(k-1)) falls toward 1/2 as the chain grows.
func TestThresholdExponentTendsToHalf(t *testing.T) {
	prev := math.Inf(1)
	for k := 3; k <= 60; k++ {
		e := ExponenteUmbral(k)
		if e >= prev || e <= 0.5 {
			t.Fatalf("k=%d: exponent %v not strictly falling toward 1/2", k, e)
		}
		prev = e
	}
	// exactly 1/2 + 1/(k-1): the excess over the half is one over the links
	for _, k := range []int{3, 10, 1001} {
		if d := ExponenteUmbral(k) - 0.5 - 1/float64(k-1); math.Abs(d) > 1e-15 {
			t.Errorf("k=%d: exponent off 1/2 + 1/(k-1) by %v", k, d)
		}
	}
}
