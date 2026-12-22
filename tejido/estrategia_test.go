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
