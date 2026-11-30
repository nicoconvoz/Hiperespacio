package tejido

import (
	"math"
	"math/rand"
)

// THE TRACERS (floor 10, the real cloud). The circuit and the particle cloud
// unified: like the odorant added to natural gas, tracers make the vortex's
// energy visible and usable. Each particle lives on a node of the circuit (a
// wire at a junction); its colour is its wire. It moves only along the
// circuit's own energy flux, and it changes wire only where the cable itself
// is crossed (the connector r -> 2r). Nobody paints it.
//
// Energy per node and flux per link, for V'' = -Lap V (velocity W = V'):
//
//	e_i  = W_i^2 / 2 + (1/4) sum_j (V_j - V_i)^2
//	J_ij = -(V_j - V_i) (W_i + W_j) / 2,      de_i/dt = -sum_j J_ij.
//
// A tracer at node i leaves in a step dt with probability
// min(1, dt * sum_j max(J_ij, 0) / e_i) and goes to j in proportion to
// max(J_ij, 0). Then the tracer density n obeys
// dn_i/dt = -n_i out_i/e_i + sum_j n_j max(J_ji, 0)/e_j, and n = c*e is a
// solution: tracers born in proportion to the energy keep following it.

// EnergiaNodo returns e_i for every node.
func (s *Estado) EnergiaNodo() []float64 {
	vec := s.c.vecinos()
	e := make([]float64, len(s.V))
	for i := range s.V {
		v := 0.0
		for k := 0; k < 4; k++ {
			d := s.V[vec[4*i+k]] - s.V[i]
			v += d * d
		}
		e[i] = 0.5*s.W[i]*s.W[i] + 0.25*v
	}
	return e
}

// flujo returns J for the 4 links of every node (J[4i+k], link k of node i).
func (s *Estado) flujo() []float64 {
	vec := s.c.vecinos()
	J := make([]float64, 4*len(s.V))
	for i := range s.V {
		for k := 0; k < 4; k++ {
			j := vec[4*i+k]
			J[4*i+k] = -(s.V[j] - s.V[i]) * (s.W[i] + s.W[j]) / 2
		}
	}
	return J
}

// FlujoSaliente returns the net outgoing flux sum_j J_ij of every node.
func (s *Estado) FlujoSaliente() []float64 {
	J := s.flujo()
	out := make([]float64, len(s.V))
	for i := range out {
		out[i] = J[4*i] + J[4*i+1] + J[4*i+2] + J[4*i+3]
	}
	return out
}

// Trazadores is a population of tracers riding a running circuit.
type Trazadores struct {
	s      *Estado
	Nodo   []int32 // the node each tracer is on (site*9 + wire)
	rnd    *rand.Rand
	alAzar bool // control: hop to a random neighbour, ignoring the flux
}

// NuevosTrazadores places n tracers on the nodes in proportion to their
// energy (inverse transform sampling, seeded).
func NuevosTrazadores(s *Estado, n int, semilla int64) *Trazadores {
	t := &Trazadores{s: s, Nodo: make([]int32, n), rnd: rand.New(rand.NewSource(semilla))}
	e := s.EnergiaNodo()
	cdf := make([]float64, len(e))
	suma := 0.0
	for i, v := range e {
		suma += math.Max(v, 0)
		cdf[i] = suma
	}
	for k := range t.Nodo {
		u := t.rnd.Float64() * suma
		lo, hi := 0, len(cdf)-1
		for lo < hi {
			m := (lo + hi) / 2
			if cdf[m] < u {
				lo = m + 1
			} else {
				hi = m
			}
		}
		t.Nodo[k] = int32(lo)
	}
	return t
}

// Paso moves every tracer along the flux of the present instant, then
// advances the circuit by dt.
func (t *Trazadores) Paso(dt float64) {
	e := t.s.EnergiaNodo()
	J := t.s.flujo()
	vec := t.s.c.vecinos()
	for k, nodo := range t.Nodo {
		i := int(nodo)
		var sal [4]float64
		out := 0.0
		for q := 0; q < 4; q++ {
			sal[q] = math.Max(J[4*i+q], 0)
			out += sal[q]
		}
		if out == 0 || e[i] <= 0 {
			continue
		}
		p := math.Min(1, dt*out/e[i])
		if t.rnd.Float64() >= p {
			continue
		}
		var q int
		if t.alAzar {
			q = t.rnd.Intn(4)
		} else {
			u := t.rnd.Float64() * out
			for q = 0; q < 3 && u >= sal[q]; q++ {
				u -= sal[q]
			}
		}
		t.Nodo[k] = vec[4*i+q]
	}
	t.s.Paso(dt)
}

// PorHilo is the fraction of tracers on each of the 9 wires.
func (t *Trazadores) PorHilo() []float64 {
	f := make([]float64, t.s.c.m)
	for _, n := range t.Nodo {
		f[int(n)%t.s.c.m]++
	}
	for r := range f {
		f[r] /= float64(len(t.Nodo))
	}
	return f
}

// DistanciaAEnergia is the total variation distance, over sites (wires
// summed), between the tracer density and the energy density.
func (t *Trazadores) DistanciaAEnergia() float64 {
	m, L := t.s.c.m, t.s.c.L
	e := t.s.EnergiaNodo()
	pe := make([]float64, L*L)
	pt := make([]float64, L*L)
	tot := 0.0
	for i, v := range e {
		pe[i/m] += v
		tot += v
	}
	for _, n := range t.Nodo {
		pt[int(n)/m]++
	}
	d := 0.0
	for i := range pe {
		d += math.Abs(pe[i]/tot - pt[i]/float64(len(t.Nodo)))
	}
	return d / 2
}
