package tejido

import (
	"math"
	"math/rand"
	"sort"
)

// THE ORGANISM (floor 5). A three-dimensional body of pieces, each talking
// only to its neighbours (the Razar shoal of Janax), whose dimension is not
// declared but MEASURED: release a lazy random walker and watch how its
// return probability decays. In d dimensions it falls like t^(-d/2), so
//
//	d_s = -2 * dlog P(t) / dlog t        (the spectral dimension).
//
// Folding space is adding bridges; superposing is laying two layers on the
// same sites. Which shared sites become bridges is decided by the captain's
// Venn word (Janax, so/venn.inc): regions, criterion, order and quantity.

// Red is an undirected graph by adjacency lists. lado and dim are set for a
// torus base (0 otherwise), so that coordinates make sense.
type Red struct {
	ady       [][]int32
	lado, dim int
}

// N is the number of pieces.
func (r *Red) N() int { return len(r.ady) }

func (r *Red) unir(a, b int) {
	if a == b {
		return
	}
	for _, x := range r.ady[a] {
		if int(x) == b {
			return
		}
	}
	r.ady[a] = append(r.ady[a], int32(b))
	r.ady[b] = append(r.ady[b], int32(a))
}

// Toro is (Z/L)^d with nearest-neighbour links (no double links when L = 2).
func Toro(L, d int) *Red {
	n := 1
	for i := 0; i < d; i++ {
		n *= L
	}
	r := &Red{ady: make([][]int32, n), lado: L, dim: d}
	paso := 1
	for j := 0; j < d; j++ {
		for v := 0; v < n; v++ {
			c := (v / paso) % L
			w := v - c*paso + ((c+1)%L)*paso
			r.unir(v, w)
		}
		paso *= L
	}
	return r
}

// Producto is the Cartesian product G x H: (u, v) touches (u', v) and (u, v').
func Producto(g, h *Red) *Red {
	ng, nh := g.N(), h.N()
	r := &Red{ady: make([][]int32, ng*nh)}
	for u := 0; u < ng; u++ {
		for v := 0; v < nh; v++ {
			x := u*nh + v
			for _, u2 := range g.ady[u] {
				r.unir(x, int(u2)*nh+v)
			}
			for _, v2 := range h.ady[v] {
				r.unir(x, u*nh+int(v2))
			}
		}
	}
	return r
}

// ConPuentes copies g and adds b random links between far-apart pieces.
func ConPuentes(g *Red, b int, semilla int64) *Red {
	r := copiar(g)
	rnd := rand.New(rand.NewSource(semilla))
	for hechos := 0; hechos < b; {
		x, y := rnd.Intn(r.N()), rnd.Intn(r.N())
		antes := len(r.ady[x])
		r.unir(x, y)
		if len(r.ady[x]) > antes {
			hechos++
		}
	}
	return r
}

func copiar(g *Red) *Red {
	r := &Red{ady: make([][]int32, g.N()), lado: g.lado, dim: g.dim}
	for i, a := range g.ady {
		r.ady[i] = append([]int32(nil), a...)
	}
	return r
}

// Calor returns P_src(t) for t = 0..T: the probability that a lazy walker
// (stays with probability 1/2) born at src is back at src after t steps.
func Calor(g *Red, src, T int) []float64 {
	p := make([]float64, g.N())
	q := make([]float64, g.N())
	p[src] = 1
	out := []float64{1}
	for t := 1; t <= T; t++ {
		avanzar(g, p, q)
		p, q = q, p
		out = append(out, p[src])
	}
	return out
}

func avanzar(g *Red, p, q []float64) {
	for v := range q {
		q[v] = p[v] / 2
	}
	for u, vec := range g.ady {
		if p[u] == 0 {
			continue
		}
		m := p[u] / (2 * float64(len(vec)))
		for _, v := range vec {
			q[v] += m
		}
	}
}

// DimEspectral measures d_s between t1 and t2 on a regular graph of n
// pieces, subtracting the equilibrium 1/n so the finite size does not lie.
func DimEspectral(p []float64, n, t1, t2 int) float64 {
	e1, e2 := p[t1]-1/float64(n), p[t2]-1/float64(n)
	return -2 * (math.Log(e2) - math.Log(e1)) / (math.Log(float64(t2)) - math.Log(float64(t1)))
}

// DimEspectralMedia averages the excess return probability over random
// sources (needed once bridges break the symmetry), with the equilibrium of
// each source deg/sum(deg).
func DimEspectralMedia(g *Red, t1, t2, fuentes int, semilla int64) float64 {
	rnd := rand.New(rand.NewSource(semilla))
	total := 0
	for _, a := range g.ady {
		total += len(a)
	}
	e1, e2 := 0.0, 0.0
	for i := 0; i < fuentes; i++ {
		s := rnd.Intn(g.N())
		p := Calor(g, s, t2)
		eq := float64(len(g.ady[s])) / float64(total)
		e1 += p[t1] - eq
		e2 += p[t2] - eq
	}
	return -2 * (math.Log(e2) - math.Log(e1)) / (math.Log(float64(t2)) - math.Log(float64(t1)))
}

// ---- the captain's Venn word ----

// Venn regions (so/venn.inc bits 0-2).
const (
	VennComunes = 1 // shared: same key in both layers, delivered with its pair
	VennSoloA   = 2
	VennSoloB   = 4
)

// Criteria for ranking the shared sites.
const (
	CritOrden    = 0 // natural order of the set
	CritCercania = 1 // torus distance to the centre, nearest first
	CritDisperso = 2 // a fixed hash order: spread over the body
	CritAureo    = 3 // the golden order, never cut (aurea.go); its value is {k psi}
)

// PalabraVenn is the subset of the Venn word the organism uses: which
// regions, by which criterion, descending or not, and how many (0 = all).
type PalabraVenn struct {
	Regiones int
	Criterio int
	Desc     bool
	Cantidad int
	// Desde and Hasta keep only the sites whose criterion value lies in
	// [Desde, Hasta] (a "select where" in the sense of Codd); both 0 = no
	// filter. With CritCercania and Desde = Hasta = R it selects a shell.
	Desde, Hasta float64
}

// OrganismoVenn lays two copies A and B of base on the same sites (pieces
// 0..n-1 and n..2n-1) and asks the Venn word which shared sites are
// delivered with their pair: those become bridges A_k - B_k. Shared sites not
// delivered stay superposed without touching. Here A and B cover the same
// sites, so the "only A" and "only B" regions are empty.
func OrganismoVenn(base *Red, w PalabraVenn) *Red {
	n := base.N()
	r := &Red{ady: make([][]int32, 2*n), lado: base.lado, dim: base.dim}
	for u, vec := range base.ady {
		for _, v := range vec {
			if int(v) > u {
				r.unir(u, int(v))
				r.unir(n+u, n+int(v))
			}
		}
	}
	for _, k := range PlieguesVenn(base, w) {
		r.unir(k, n+k)
	}
	return r
}

// PlieguesVenn lists the shared sites the Venn word delivers with their pair,
// in delivery order: the folds of the organism.
func PlieguesVenn(base *Red, w PalabraVenn) []int {
	n := base.N()
	if w.Regiones&VennComunes == 0 {
		return nil
	}
	claves := make([]int, n)
	for i := range claves {
		claves[i] = i
	}
	var piso []int64
	if w.Criterio == CritAureo {
		piso = make([]int64, n)
		for k := range piso {
			piso[k] = pisoAureo64(k)
		}
	}
	valor := func(k int) float64 {
		switch w.Criterio {
		case CritCercania:
			return float64(distCentro(base, k))
		case CritDisperso:
			return float64(uint32(k) * 2654435761)
		case CritAureo:
			return float64(k)*(math.Sqrt(5)-1)/2 - float64(piso[k])
		}
		return float64(k)
	}
	sort.SliceStable(claves, func(i, j int) bool {
		if w.Criterio == CritAureo {
			if w.Desc {
				i, j = j, i
			}
			return menorAureo(claves[i], claves[j], piso)
		}
		vi, vj := valor(claves[i]), valor(claves[j])
		if w.Desc {
			vi, vj = -vi, -vj
		}
		if vi != vj {
			return vi < vj
		}
		return claves[i] < claves[j]
	})
	if w.Desde != 0 || w.Hasta != 0 {
		filtradas := claves[:0]
		for _, k := range claves {
			if v := valor(k); v >= w.Desde && v <= w.Hasta {
				filtradas = append(filtradas, k)
			}
		}
		claves = filtradas
	}
	if w.Cantidad > 0 && w.Cantidad < len(claves) {
		claves = claves[:w.Cantidad]
	}
	return claves
}

// Centro is the piece at (L/2, ..., L/2) of a torus base.
func Centro(base *Red) int {
	c, paso := 0, 1
	for j := 0; j < base.dim; j++ {
		c += (base.lado / 2) * paso
		paso *= base.lado
	}
	return c
}

func distCentro(base *Red, k int) int {
	d, L := 0, base.lado
	for j := 0; j < base.dim; j++ {
		x := k % L
		k /= L
		dx := x - L/2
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

// FugaACapa is the mass that a walker born at src has carried into layer B
// (pieces >= n) after T steps.
func FugaACapa(g *Red, n, src, T int) float64 {
	p := make([]float64, g.N())
	q := make([]float64, g.N())
	p[src] = 1
	for t := 0; t < T; t++ {
		avanzar(g, p, q)
		p, q = q, p
	}
	f := 0.0
	for v := n; v < g.N(); v++ {
		f += p[v]
	}
	return f
}
