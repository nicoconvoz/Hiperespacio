package tejido

import "testing"

// Yui's test (Codex, OpenAI): the seam loop C fixes only sheet 7, and the pair
// C then A moves the clock seven places, so repeating it reaches every sheet.
func TestSieteCosturaBaseComun(t *testing.T) {
	b := NuevaBrujula(21, 5, 13, 10)
	// Same base (9,6) as Recorrer. Go and come back without crossing any cut.
	C := func(r int) int {
		x, y := 9, 6
		andar := func(dx, dy, n int) {
			for i := 0; i < n; i++ {
				r = b.paso(x, y, dx, dy, r)
				x += dx
				y += dy
			}
		}
		andar(1, 0, 11)
		andar(0, 1, 4)
		andar(1, 0, 1)
		andar(0, 1, 1)
		andar(-1, 0, 1)
		andar(0, -1, 1)
		andar(0, -1, 4)
		andar(-1, 0, 11)
		if x != 9 || y != 6 {
			t.Fatal("open loop")
		}
		return r
	}
	for r := 0; r < 9; r++ {
		if C(r) != (5*r+8)%9 || (C(r) == r) != (r == 7) {
			t.Fatalf("C(%d)=%d", r, C(r))
		}
		if b.Recorrer(C(r), "A") != (r+7)%9 || C(b.Recorrer(r, "A")) != (r+8)%9 {
			t.Fatalf("order from %d", r)
		}
		for d := 0; d < 9; d++ {
			k := 4 * (d - r + 9) % 9
			s := r
			for i := 0; i < k; i++ {
				s = b.Recorrer(C(s), "A")
			}
			if s != d {
				t.Fatalf("from %d to %d k %d arrived at %d", r, d, k, s)
			}
		}
	}
	t.Log("9 states, both orders, 81 pairs verified")
}

// Yui's general rule: on an odd clock m, halving around s and then doubling
// moves by s, so every orbit has m/gcd(s,m) sheets.
func TestSeamPairOnOddClocks(t *testing.T) {
	for m := 3; m < 200; m += 2 {
		half := (m + 1) / 2
		for s := 0; s < m; s++ {
			r, k := 0, 0
			for {
				r = 2 * (s + half*(r-s+m)) % m
				k++
				if r == 0 || k > m {
					break
				}
			}
			g, h := m, s
			for h != 0 {
				g, h = h, g%h
			}
			if k != m/g {
				t.Fatalf("clock %d, centre %d: orbit %d, want %d", m, s, k, m/g)
			}
		}
	}
}
