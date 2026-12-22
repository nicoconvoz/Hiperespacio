package tejido

import "fmt"

// CaminarBase is the Captain's walk: from 1 to 2 to 3 and on until the whole
// base is done, before anything else is tried. The walker gets the side of the
// plane and a way to step, and sees only where it stands after each step. The
// numbers it never managed to stand on are the mouths. It answers with them
// and with the steps walked; nil if what is missing is not made of squares.
//
// It assumes mouths narrower than the plane and at least one free site apart,
// and the mirror sewing: a tunnel crossed sideways is undone by the opposite
// step, and one crossed up or down by the same step.
func CaminarBase(L int, paso func(x, y, dx, dy, r int) (int, int, int)) ([]Boca, int) {
	en := func(x, y int) int { return (y+L)%L*L + (x+L)%L }
	pisado := make([]bool, L*L)
	pasos, faltan := 0, L*L
	mover := func(s int, d [2]int) int {
		pasos++
		x, y, _ := paso(s%L, s/L, d[0], d[1], 0)
		return en(x, y)
	}
	// Nothing on the plane steps into a hole, so after one row it stands on a
	// real site even if it was dropped inside a mouth.
	s := 0
	for i := 0; i < L; i++ {
		s = mover(s, [2]int{1, 0})
	}
	type rastro struct {
		sitio  int
		vuelta [2]int // the step that undoes the one that led here
	}
	pisado[s] = true
	faltan--
	for camino := []rastro{{sitio: s}}; len(camino) > 0; {
		aca := camino[len(camino)-1]
		avanzo := false
		for _, d := range [4][2]int{{1, 0}, {0, 1}, {-1, 0}, {0, -1}} {
			vecino := en(aca.sitio%L+d[0], aca.sitio/L+d[1])
			if pisado[vecino] {
				continue // already known to exist
			}
			a := mover(aca.sitio, d)
			vuelta := [2]int{-d[0], -d[1]}
			if a != vecino && d[1] != 0 {
				vuelta = d
			}
			if !pisado[a] {
				pisado[a] = true
				faltan--
				camino = append(camino, rastro{a, vuelta})
				avanzo = true
				break
			}
			if mover(a, vuelta) != aca.sitio {
				return nil, pasos // lost: this is not a mirror sewing
			}
		}
		if !avanzo {
			camino = camino[:len(camino)-1]
			if len(camino) > 0 && mover(aca.sitio, aca.vuelta) != camino[len(camino)-1].sitio {
				return nil, pasos
			}
		}
	}
	var bs []Boca
	for y := 0; y < L; y++ {
		for x := 0; x < L; x++ {
			if pisado[en(x, y)] || !pisado[en(x-1, y)] || !pisado[en(x, y-1)] {
				continue
			}
			m := 1
			for m < L && !pisado[en(x+m, y)] {
				m++
			}
			for i := 0; i < m*m; i++ {
				if pisado[en(x+i%m, y+i/m)] {
					return nil, pasos
				}
			}
			faltan -= m * m
			bs = append(bs, Boca{x, y, m})
		}
	}
	if faltan != 0 {
		return nil, pasos
	}
	return bs, pasos
}

// Puntuar compares the mouths and turns somebody found with the true tunnels;
// it returns what went wrong, or nothing.
func Puntuar(ts []Tunel, bs []Boca, giros []Giro) string {
	if len(bs) != 2*len(ts) {
		return fmt.Sprintf("found %d mouths of %d", len(bs), 2*len(ts))
	}
	if len(giros) != 2*len(ts) {
		return fmt.Sprintf("the compass read %d crossings of %d", len(giros), 2*len(ts))
	}
	leido := map[[2]Boca]Giro{}
	for _, r := range giros {
		leido[[2]Boca{bs[r.De], bs[r.A]}] = r
	}
	for _, t := range ts {
		a, b := Boca{t.A[0], t.A[1], t.M}, Boca{t.B[0], t.B[1], t.M}
		ida, ok := leido[[2]Boca{a, b}]
		vuelta, ok2 := leido[[2]Boca{b, a}]
		if !ok || !ok2 {
			return "a mouth is misplaced or paired wrong"
		}
		if ida.U != t.U || ida.S != t.S || vuelta.U*t.U%9 != 1 || (vuelta.U*t.S+vuelta.S)%9 != 0 {
			return "wrong turn"
		}
	}
	return ""
}
