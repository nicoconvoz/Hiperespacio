package tejido

import (
	"math/big"
	"math/bits"
)

// THE GOLDEN WORD. The Captain asked whether, between the crowded folds,
// there is "half of the half of the half" without end. There is a ladder, and
// each step is psi = (sqrt5 - 1)/2 of the one before. The scattered word
// (CritDisperso) carries psi cut to 32 bits, so its ladder breaks after the
// step 10946. Here nothing is cut: the place of k is the fraction
//
//	{k psi} = (k sqrt5 - k - 2 floor(k psi)) / 2
//
// and two of them are compared with whole numbers only, whatever their size.

// pisoAureo is floor(k psi), exact, for k >= 0.
func pisoAureo(k *big.Int) *big.Int {
	r := new(big.Int).Mul(k, k)
	r.Mul(r, big.NewInt(5)).Sqrt(r)
	return r.Sub(r, k).Rsh(r, 1)
}

// CompararAureo compares {a psi} with {b psi} exactly: -1, 0 or 1.
func CompararAureo(a, b *big.Int) int {
	// sign of (a-b) sqrt5 - e, with e = (a + 2 floor a) - (b + 2 floor b)
	d := new(big.Int).Sub(a, b)
	e := new(big.Int).Sub(pisoAureo(a), pisoAureo(b))
	e.Lsh(e, 1).Add(e, d)
	sd, se := d.Sign(), e.Sign()
	if sd != se {
		if sd > se {
			return 1
		}
		return -1
	}
	d.Mul(d, d).Mul(d, big.NewInt(5))
	return sd * d.Cmp(e.Mul(e, e))
}

// DistanciaAurea is how near k psi falls to a whole number, with prec good
// bits: the depth of the step k of the ladder.
func DistanciaAurea(k *big.Int, prec uint) *big.Float {
	p := prec + 2*uint(k.BitLen()) + 8
	x := new(big.Float).SetPrec(p).SetInt(new(big.Int).Mul(big.NewInt(5), new(big.Int).Mul(k, k)))
	x.Sqrt(x)
	x.Sub(x, new(big.Float).SetPrec(p).SetInt(new(big.Int).Add(k, new(big.Int).Lsh(pisoAureo(k), 1))))
	x.Quo(x, big.NewFloat(2))
	if y := new(big.Float).SetPrec(p).Sub(big.NewFloat(1), x); y.Cmp(x) < 0 {
		return y
	}
	return x
}

// menorAureo is CompararAureo(a, b) < 0 for 0 <= a, b < 2^31, in machine
// words, with piso[k] = floor(k psi).
func menorAureo(a, b int, piso []int64) bool {
	d := int64(a) - int64(b)
	e := d + 2*(piso[a]-piso[b])
	switch {
	case d == 0:
		return false
	case d > 0 && e <= 0:
		return false
	case d < 0 && e >= 0:
		return true
	}
	dh, dl := bits.Mul64(uint64(d*d), 5)
	eh, el := bits.Mul64(uint64(max(e, -e)), uint64(max(e, -e)))
	menor := dh < eh || dh == eh && dl < el // 5 d^2 < e^2
	return menor == (d > 0)
}

func pisoAureo64(k int) int64 {
	return pisoAureo(big.NewInt(int64(k))).Int64()
}
