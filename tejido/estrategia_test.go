package tejido

import (
	"math/rand"
	"reflect"
	"testing"
)

// THE INSTRUMENT: on random maps the walker's ear and the law's ear must give
// the same distance field, the same located folds (false ones included) and
// the same number of echoes.
func TestLawHearsWhatTheWalkerHears(t *testing.T) {
	rnd := rand.New(rand.NewSource(1))
	for _, c := range []struct{ L, pliegues, mapas int }{{7, 1, 5}, {7, 4, 25}, {7, 12, 25}, {15, 12, 2}} {
		base := Toro(c.L, 3)
		for i := 0; i < c.mapas; i++ {
			p := PlieguesAlAzar(c.L, c.pliegues, rnd)
			corte := rnd.Intn(c.L)
			real := Ecolocar(base, OrganismoConPliegues(base, p), corte)
			if ley := EcolocarLey(c.L, p, corte); !reflect.DeepEqual(real, ley) {
				t.Fatalf("L=%d folds %v slice %d: walker %v, law %v", c.L, p, corte, real.Pliegues, ley.Pliegues)
			}
		}
	}
}

// ONE FOLD, EVERY HEIGHT: with a single fold there is no eclipse, so one slice
// must place it exactly wherever it is, in odd and even bodies.
func TestLoneFoldIsPlacedAtEveryHeight(t *testing.T) {
	for _, L := range []int{7, 8, 15} {
		for z := 0; z < L; z++ {
			k := 2 + L*3 + L*L*z
			if got := EcolocarLey(L, []int{k}, 0).Pliegues; len(got) != 1 || got[0] != k {
				t.Errorf("L=%d fold at height %d (site %d): bat says %v", L, z, k, got)
			}
		}
	}
}

// NO FALSE FOLD AT HEIGHT 2 OR MORE: a strict minimum D = v means that every
// other fold is at least v+1 hops from the foot, so one step up it is heard at
// v or more, and v-1 can only be the fold above.
func TestNoFalseFoldFarFromTheSlice(t *testing.T) {
	const L = 15
	rnd := rand.New(rand.NewSource(2))
	for i := 0; i < 2000; i++ {
		p := PlieguesAlAzar(L, 4+rnd.Intn(21), rnd)
		real := map[int]bool{}
		for _, k := range p {
			real[k] = true
		}
		for _, k := range EcolocarLey(L, p, 0).Pliegues {
			if z := k / (L * L); min(z, L-z) >= 2 && !real[k] {
				t.Fatalf("folds %v: false fold %d at height %d", p, k, z)
			}
		}
	}
}
