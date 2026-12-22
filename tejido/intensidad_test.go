package tejido

import (
	"math/rand"
	"reflect"
	"sort"
	"testing"
)

func igual(a, b []int) bool {
	a, b = append([]int{}, a...), append([]int{}, b...)
	sort.Ints(a)
	sort.Ints(b)
	return reflect.DeepEqual(a, b)
}

// THE INSTRUMENT: the walker and the closed form give the same flight, the
// sites consulted included.
func TestStrengthLawIsTheWalker(t *testing.T) {
	t.Parallel()
	r := rand.New(rand.NewSource(7))
	for _, c := range [][3]int{{15, 12, 25}, {15, 400, 4}, {7, 20, 40}, {8, 150, 20}} {
		for i := 0; i < c[2]; i++ {
			p := PlieguesAlAzar(c[0], c[1], r)
			a := VolarPorIntensidad(c[0], OidoIntensidadReal(OrganismoConPliegues(Toro(c[0], 3), p)))
			b := VolarPorIntensidad(c[0], OidoIntensidadLey(c[0], p))
			if !reflect.DeepEqual(a, b) {
				t.Fatal(c, "distinto")
			}
		}
	}
}

// Six folds around a site, with and without a fold inside: 2/7 both times.
func TestForcedDoubtIsSolved(t *testing.T) {
	t.Parallel()
	vec := []int{1, 14, 15, 15 * 14, 225, 225 * 14}
	lejos := []int{1000, 1200, 1500, 1700, 1900, 2100}
	for _, p := range [][]int{append(append([]int{}, vec...), lejos...), append(append([]int{0}, vec...), lejos[:5]...)} {
		g := OrganismoConPliegues(Toro(15, 3), p)
		v := VolarPorIntensidad(15, OidoIntensidadReal(g))
		t.Logf("%d pliegues: P2(0)*7=%.12f exacto=%v ambiguos=%d indet=%d escuchas=%d", len(p), 7*Calor(g, 0, 2)[2], igual(v.Pliegues, p), v.Ambiguos, len(v.Indeterminados), v.Escuchas)
		if !igual(v.Pliegues, p) || v.Ambiguos != 1 {
			t.Fail()
		}
	}
}

// Twelve folds packed in a 3-cube, where doubts are likely.
func TestPackedFolds(t *testing.T) {
	t.Parallel()
	r := rand.New(rand.NewSource(8))
	con, mal := 0, 0
	for i := 0; i < 5000; i++ {
		var p []int
		for _, k := range r.Perm(27)[:12] {
			p = append(p, (k%3+14)%15+15*((k/3%3+14)%15)+225*((k/9+14)%15))
		}
		v := VolarPorIntensidad(15, OidoIntensidadLey(15, p))
		if v.Ambiguos > 0 {
			con++
		}
		if !igual(v.Pliegues, p) || len(v.Indeterminados) > 0 {
			mal++
		}
	}
	t.Logf("12 en caja 3x3x3: 5000 mapas, %d con ambiguo, %d fallados", con, mal)
	if mal > 0 {
		t.Fail()
	}
}

// Two different bodies with the same echo at every site: the empties sit on
// the sheet x+y+z = 0 (mod 15), on one of its three classes y+2z (mod 3).
func TestTwinMapsShareEveryShortEcho(t *testing.T) {
	arma := func(clase int) (p []int) {
		for s := 0; s < 3375; s++ {
			x, y, z := s%15, s/15%15, s/225
			if (x+y+z)%15 != 0 || (y+2*z)%3 != clase {
				p = append(p, s)
			}
		}
		return
	}
	a, b := arma(0), arma(1)
	ga, gb := OrganismoConPliegues(Toro(15, 3), a), OrganismoConPliegues(Toro(15, 3), b)
	for s := 0; s < 3375; s++ {
		d := Calor(ga, s, 2)[2] - Calor(gb, s, 2)[2]
		if d > 1e-14 || d < -1e-14 {
			t.Fatal("se distinguen en", s)
		}
	}
	va := VolarPorIntensidad(15, OidoIntensidadLey(15, a))
	hay := map[int]bool{}
	for _, k := range a {
		hay[k] = true
	}
	falsos := 0
	for _, k := range va.Pliegues {
		if !hay[k] {
			falsos++
		}
	}
	if igual(a, b) || falsos != 0 || len(va.Indeterminados) != 225 {
		t.Errorf("twins: %d doubts left, %d false; want 225, 0", len(va.Indeterminados), falsos)
	}
	t.Logf("pliegues %d y %d, iguales=%v, mismo eco en 3375 sitios; indeterminados=%d falsos=%d", len(a), len(b), igual(a, b), len(va.Indeterminados), falsos)
}

// THE CAPTAIN'S TWO SIDES: in a nearly full body the outside alone fails, the
// inside alone fails, and together they recover every map.
func TestBothSidesMeet(t *testing.T) {
	r := rand.New(rand.NewSource(9))
	for _, n := range []int{3250, 3340, 3374} {
		for i := 0; i < 15; i++ {
			p := PlieguesAlAzar(15, n, r)
			ley := OidoIntensidadLey(15, p)
			for _, c := range []struct {
				l      Lados
				exacto bool
			}{{Lados{true, false}, false}, {Lados{false, true}, false}, {Lados{true, true}, true}} {
				v := VolarLados(15, ley, nil, c.l)
				if (igual(v.Pliegues, p) && len(v.Indeterminados) == 0) != c.exacto {
					t.Fatalf("n=%d sides %+v: exact=%v", n, c.l, !c.exacto)
				}
			}
		}
	}
}

// EVERY CASE: whatever surrounds a doubtful site, no reading fits both answers.
func TestNoSurroundingFitsBothAnswers(t *testing.T) {
	casos, margen := 0, 1<<30
	for a := 0; a <= 12; a++ {
		for b := 0; b <= 6; b++ {
			for a2 := 0; a2 <= 12; a2++ {
				for b2 := 0; b2 <= 6; b2++ {
					if 2*a+b+6 != 2*a2+b2 {
						continue
					}
					casos++
					d := ecoLargo(true, a2, b2) - ecoLargo(false, a, b)
					margen = min(margen, d)
					if d != 360-4*a+5*b-6*b2 { // Yui's proof: this is at least 276
						t.Fatalf("Yui's identity fails at (%d,%d) (%d,%d)", a, b, a2, b2)
					}
					if d <= 0 {
						t.Fatalf("vacio(%d,%d) y pliegue(%d,%d) se confunden", a, b, a2, b2)
					}
				}
			}
		}
	}
	if casos != 250 || margen != 276 {
		t.Errorf("%d pairs, margin %d; want 250, 276", casos, margen)
	}
	t.Logf("%d pares posibles, el pliegue siempre suena mas fuerte; margen minimo %d/86436", casos, margen)
}

// The formula against the walker, on random surroundings of a doubtful site.
func TestLongEchoFormulaIsTheWalker(t *testing.T) {
	r := rand.New(rand.NewSource(3))
	for _, L := range []int{5, 6, 7} {
		base := Toro(L, 3)
		for i := 0; i < 400; i++ {
			hay := make([]bool, L*L*L)
			q := r.Float64()
			for k := range hay {
				hay[k] = r.Float64() < q
			}
			for _, u := range base.ady[0] {
				hay[u] = true
			}
			hay[0] = i%2 == 0
			var p []int
			for k, h := range hay {
				if h {
					p = append(p, k)
				}
			}
			g := OrganismoConPliegues(base, p)
			vacios := 0
			for _, u := range base.ady[0] {
				for _, w := range base.ady[u] {
					if !hay[w] {
						vacios++
					}
				}
			}
			si, seguro := decideLargo(Calor(g, 0, 4)[4], vacios)
			if !seguro || si != hay[0] {
				t.Fatalf("L=%d caso %d: dice %v seguro=%v, es %v", L, i, si, seguro, hay[0])
			}
		}
	}
}

func completo(t *testing.T, nombre string, L int, p []int) (dudas, largas int) {
	base := Toro(L, 3)
	g := OrganismoConPliegues(base, p)
	v := VolarCompleto(L, OidoIntensidadLey(L, p), OidoLargo(g))
	if !igual(v.Pliegues, p) || len(v.Indeterminados) > 0 {
		t.Errorf("%s: L=%d n=%d indeterminados=%d: NO EXACTO", nombre, L, len(p), len(v.Indeterminados))
	}
	return v.Ambiguos, v.Largas
}

func TestMapsMadeToBeatIt(t *testing.T) {
	r := rand.New(rand.NewSource(4))
	corre := func(nombre string, L, N int, f func(x, y, z int) bool) {
		d, l, sinLargo := 0, 0, 0
		for i := 0; i < N; i++ {
			var p []int
			for s := 0; s < L*L*L; s++ {
				if f(s%L, s/L%L, s/(L*L)) {
					p = append(p, s)
				}
			}
			a, b := completo(t, nombre, L, p)
			d += a
			l += b
			if b > 0 {
				sinLargo++
			}
		}
		t.Logf("%-34s L=%2d mapas=%4d necesitaron eco largo=%4d dudas/mapa=%.0f ecos largos/mapa=%.1f", nombre, L, N, sinLargo, float64(d)/float64(N), float64(l)/float64(N))
	}
	for c := 0; c < 3; c++ {
		corre("gemelos, clase fija", 15, 1, func(x, y, z int) bool { return (x+y+z)%15 != 0 || (y+2*z)%3 != c })
	}
	corre("gemelos en todas las hojas", 15, 1, func(x, y, z int) bool { return (x+y+z)%3 != 0 || (y+2*z)%3 != 1 })
	corre("damero puro", 8, 1, func(x, y, z int) bool { return (x+y+z)%2 == 0 })
	for _, q := range []float64{0, .3, .5, .7, .9, .98} {
		corre("damero, la otra mitad al azar", 6, 200, func(x, y, z int) bool { return (x+y+z)%2 == 0 || r.Float64() < q })
	}
	corre("damero, la otra mitad al azar", 14, 10, func(x, y, z int) bool { return (x+y+z)%2 == 0 || r.Float64() < .5 })
	for _, L := range []int{5, 6, 7} {
		corre("al azar, cualquier densidad", L, 1500, func() func(x, y, z int) bool {
			q := 0.0
			return func(x, y, z int) bool {
				if x+y+z == 0 {
					q = r.Float64()
				}
				return r.Float64() < q
			}
		}())
	}
	corre("todo lleno", 15, 1, func(x, y, z int) bool { return true })
	corre("vacio", 15, 1, func(x, y, z int) bool { return false })
}
