package tejido

import (
	"math"
	"math/rand"
)

// THE KNOT AND THE MEMBRANE (floor 7). Two of the captain's ideas framed in
// the organism:
//
//   - "Where space is compressed, a new direction is born." A knot is many
//     links packed inside a small ball. Measured by the LOCAL spectral
//     dimension: the decay of the return probability at one site over a short
//     window, before the walker has seen far away.
//   - "The membrane of a black hole mixes fields, like a ship's shield, and
//     the mass goes to another plane." A membrane is a shell of folds to
//     layer B: what reaches it may leave layer A for another plane. Nothing is
//     destroyed: the total mass is conserved exactly.

// distanciaToro is the hop distance between two sites of a torus base.
func distanciaToro(base *Red, a, b int) int {
	d, L := 0, base.lado
	for j := 0; j < base.dim; j++ {
		x, y := a%L, b%L
		a /= L
		b /= L
		dx := x - y
		if dx < 0 {
			dx = -dx
		}
		if L-dx < dx {
			dx = L - dx
		}
		d += dx
	}
	return d
}

// Nudo copies base and adds `puentes` random links between sites inside the
// ball of radius `radio` around `centro`.
func Nudo(base *Red, centro, radio, puentes int, semilla int64) *Red {
	r := copiar(base)
	var bola []int
	for v := 0; v < base.N(); v++ {
		if distanciaToro(base, v, centro) <= radio {
			bola = append(bola, v)
		}
	}
	rnd := rand.New(rand.NewSource(semilla))
	for hechos := 0; hechos < puentes; {
		x, y := bola[rnd.Intn(len(bola))], bola[rnd.Intn(len(bola))]
		antes := len(r.ady[x])
		r.unir(x, y)
		if len(r.ady[x]) > antes {
			hechos++
		}
	}
	return r
}

// DimLocal is the spectral dimension seen from one site over [t1, t2],
// subtracting that site's equilibrium deg/sum(deg).
func DimLocal(g *Red, src, t1, t2 int) float64 {
	total := 0
	for _, a := range g.ady {
		total += len(a)
	}
	eq := float64(len(g.ady[src])) / float64(total)
	p := Calor(g, src, t2)
	e1, e2 := p[t1]-eq, p[t2]-eq
	return -2 * (math.Log(e2) - math.Log(e1)) / (math.Log(float64(t2)) - math.Log(float64(t1)))
}

// Membrana is the organism whose Venn word delivers, with their pair, exactly
// the shared sites at distance R from the centre: a shell of folds to B.
func Membrana(base *Red, R int) *Red {
	return OrganismoVenn(base, PalabraVenn{
		Regiones: VennComunes, Criterio: CritCercania, Desde: float64(R), Hasta: float64(R),
	})
}

// Reparto evolves a walker born at src for T steps and returns the mass
// inside layer A within distance < R of the centre, the mass in layer B
// (pieces >= n), and the total mass.
func Reparto(g *Red, n, src, R, T int) (dentroA, enB, total float64) {
	p := make([]float64, g.N())
	q := make([]float64, g.N())
	p[src] = 1
	for t := 0; t < T; t++ {
		avanzar(g, p, q)
		p, q = q, p
	}
	for v, m := range p {
		total += m
		switch {
		case v >= n:
			enB += m
		case distCentro(g, v) < R:
			dentroA += m
		}
	}
	return dentroA, enB, total
}
