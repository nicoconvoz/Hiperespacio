package tejido

import (
	"math/big"
	"testing"
)

func esFibonacci(n int) bool {
	a, b := 1, 2
	for a < n {
		a, b = b, a+b
	}
	return a == n
}

// saltosVecinos are the distinct gaps between folds along the thread.
func saltosVecinos(sitios []int) map[int]bool {
	dentro := map[int]bool{}
	max := 0
	for _, s := range sitios {
		dentro[s] = true
		if s > max {
			max = s
		}
	}
	saltos := map[int]bool{}
	prev := -1
	for s := 0; s <= max; s++ {
		if dentro[s] {
			if prev >= 0 {
				saltos[s-prev] = true
			}
			prev = s
		}
	}
	return saltos
}

// The exact order against 400 bits of the golden ratio.
func TestCompararAureo(t *testing.T) {
	psi := new(big.Float).SetPrec(400).Sqrt(new(big.Float).SetPrec(400).SetInt64(5))
	psi.Sub(psi, big.NewFloat(1)).Quo(psi, big.NewFloat(2))
	frac := func(k int64) *big.Float {
		x := new(big.Float).SetPrec(400).Mul(psi, new(big.Float).SetPrec(400).SetInt64(k))
		e, _ := x.Int(nil)
		return x.Sub(x, new(big.Float).SetPrec(400).SetInt(e))
	}
	ks := []int64{0, 1, 2, 3, 609, 610, 987, 10946, 17711, 28657, 1 << 40, 1<<62 + 1, 4052739537881, 6557470319842}
	for k := int64(5); k < 1<<61; k = k*3 + 7 {
		ks = append(ks, k)
	}
	for _, a := range ks {
		for _, b := range ks {
			if got, want := CompararAureo(big.NewInt(a), big.NewInt(b)), frac(a).Cmp(frac(b)); got != want {
				t.Fatalf("CompararAureo(%d, %d) = %d, want %d", a, b, got, want)
			}
		}
	}
}

// Past the step where the 32-bit word breaks (10946), the golden word keeps
// its ladder: every gap between folds is still a Fibonacci number.
func TestPalabraAureaNoSeCorta(t *testing.T) {
	for _, L := range []int{21, 61} {
		base := Toro(L, 3)
		aurea := PlieguesVenn(base, PalabraVenn{Regiones: VennComunes, Criterio: CritAureo, Cantidad: 12})
		if len(aurea) != 12 {
			t.Fatalf("L=%d: %d folds, want 12", L, len(aurea))
		}
		for s := range saltosVecinos(aurea) {
			if !esFibonacci(s) {
				t.Errorf("L=%d: golden gap %d is not a Fibonacci number", L, s)
			}
		}
		rota := false
		for s := range saltosVecinos(PlieguesVenn(base, PalabraVenn{Regiones: VennComunes, Criterio: CritDisperso, Cantidad: 12})) {
			rota = rota || !esFibonacci(s)
		}
		if rota != (L == 61) {
			t.Errorf("L=%d: the 32-bit word broken = %v", L, rota)
		}
	}
}

// Each step of the ladder is a new record of nearness, by exhaustion.
func TestEscaleraAurea(t *testing.T) {
	lejos := func(k int64) *big.Float { return DistanciaAurea(big.NewInt(k), 200) }
	mejor := lejos(1)
	var records []int64
	for k := int64(2); k <= 60000; k++ {
		if d := lejos(k); d.Cmp(mejor) < 0 {
			mejor, records = d, append(records, k)
		}
	}
	if ult := records[len(records)-1]; ult != 46368 {
		t.Errorf("last record %d, want 46368", ult)
	}
	for _, r := range records {
		if !esFibonacci(int(r)) {
			t.Errorf("record %d is not a Fibonacci number", r)
		}
	}
}

// The machine-word order is the exact one.
func TestMenorAureo(t *testing.T) {
	const n = 1500
	piso := make([]int64, n)
	for k := range piso {
		piso[k] = pisoAureo64(k)
	}
	for a := 0; a < n; a++ {
		for b := 0; b < n; b++ {
			if menorAureo(a, b, piso) != (CompararAureo(big.NewInt(int64(a)), big.NewInt(int64(b))) < 0) {
				t.Fatalf("menorAureo(%d, %d) disagrees with the exact order", a, b)
			}
		}
	}
}
