package tejido

import (
	"math/rand"
	"testing"
)

// Pre-registered (docs/gusano.md): walking the whole base first, and only then
// sending the two probes, solves every map with mouths 1 free site apart or
// more, the ones that confused the echo included.
func TestWalkingTheBaseFindsNearMouths(t *testing.T) {
	sordo := 0
	for i := 0; i < 300; i++ {
		ts := TunelesAlAzar(41, 2, 1, rand.New(rand.NewSource(int64(91000000+i))))
		g := NuevoGusano(41, ts...)
		if g.Comprobar(ts) != "" {
			sordo++
		}
		if bs, _ := CaminarBase(g.L, g.Paso); Puntuar(ts, bs, Leer(g.L, bs, g.Paso)) != "" {
			t.Fatalf("map %d %v: %s", i, ts, Puntuar(ts, bs, Leer(g.L, bs, g.Paso)))
		}
	}
	if sordo == 0 {
		t.Fatal("no map confused the echo: this test proves nothing")
	}
	t.Logf("300 maps solved walking; the echo failed in %d of them", sordo)
}

// The walk sees nothing but where it stands: on a plane without tunnels it
// finds no mouth, and it always starts on a site that exists.
func TestWalkingAnEmptyBase(t *testing.T) {
	g := NuevoGusano(21)
	if bs, n := CaminarBase(g.L, g.Paso); len(bs) != 0 || n < 21*21-1 {
		t.Fatalf("mouths %v in %d steps", bs, n)
	}
}

// The two maps out of 10,000 where the echo first failed, and a walker dropped
// inside a mouth.
func TestWalkingSolvesTheTwoFirstFailures(t *testing.T) {
	for _, semilla := range []int64{3000617, 3003761} {
		ts := TunelesAlAzar(41, 2, 3, rand.New(rand.NewSource(semilla)))
		g := NuevoGusano(41, ts...)
		if g.Comprobar(ts) == "" {
			t.Fatalf("seed %d should confuse the echo", semilla)
		}
		bs, _ := CaminarBase(g.L, g.Paso)
		if e := Puntuar(ts, bs, Leer(g.L, bs, g.Paso)); e != "" {
			t.Fatalf("seed %d: %s", semilla, e)
		}
	}
	ts := []Tunel{{A: [2]int{40, 40}, B: [2]int{20, 20}, M: 3, U: 2, S: 5}}
	g := NuevoGusano(41, ts...)
	if !g.Hueco(0, 0) {
		t.Fatal("the walker should start inside a mouth")
	}
	bs, _ := CaminarBase(g.L, g.Paso)
	if e := Puntuar(ts, bs, Leer(g.L, bs, g.Paso)); e != "" {
		t.Fatal(e)
	}
}
