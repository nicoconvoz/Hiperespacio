package tejido

import (
	"math"
	"testing"
)

// ENERGY BALANCE, pre-registered: with node energy
// e_i = W_i^2/2 + (1/4) sum_j (V_j - V_i)^2 and link flux
// J_ij = -(V_j - V_i)(W_i + W_j)/2, every node obeys de_i/dt = -sum_j J_ij.
// Checked by finite differences on the running circuit.
func TestFluxConservesEnergyNodeByNode(t *testing.T) {
	c := NuevoCircuito(12, 4, 5)
	s := c.Pulso(2, 5, 1, 1.5)
	for i := 0; i < 80; i++ {
		s.Paso(0.01)
	}
	e0 := s.EnergiaNodo()
	flujo := s.FlujoSaliente()
	const h = 1e-4
	s.Paso(h)
	e1 := s.EnergiaNodo()
	peor, escala := 0.0, 0.0
	for i := range e0 {
		de := (e1[i] - e0[i]) / h
		peor = math.Max(peor, math.Abs(de+flujo[i]))
		escala = math.Max(escala, math.Abs(flujo[i]))
	}
	if peor > 1e-3*escala {
		t.Errorf("energy balance off by %v (flux scale %v)", peor, escala)
	}
}

// THE TRACERS FOLLOW THE CIRCUIT, pre-registered: particles born in
// proportion to the energy and moved along the energy flux keep their
// density equal to the energy: per clock face within 0.02, and over sites
// with a total variation distance below 0.10. CONTROL: particles that hop at
// random to a neighbour (ignoring the flux) must miss by more.
func TestTracersFollowTheEnergy(t *testing.T) {
	c := NuevoCircuito(24, 8, 11)
	s := c.Pulso(4, 11, 1, 1.5)
	tr := NuevosTrazadores(s, 40000, 3)
	azar := NuevosTrazadores(c.Pulso(4, 11, 1, 1.5), 40000, 3)
	azar.alAzar = true
	for paso := 0; paso < 640; paso++ { // t = 80
		tr.Paso(0.125)
		azar.Paso(0.125)
	}
	caras := s.EnergiaPorHilo()
	totE := 0.0
	for _, v := range caras {
		totE += v
	}
	pc := tr.PorHilo()
	for r := 0; r < 9; r++ {
		if d := math.Abs(pc[r] - caras[r]/totE); d > 0.02 {
			t.Errorf("wire %d: particles %v, energy %v", r, pc[r], caras[r]/totE)
		}
	}
	tvTr := tr.DistanciaAEnergia()
	tvAz := azar.DistanciaAEnergia()
	t.Logf("TV tracers %.4f, random hoppers %.4f; per wire tracers %.4f energy %.4f (wire 1), %.4f vs %.4f (wire 2)",
		tvTr, tvAz, pc[1], caras[1]/totE, pc[2], caras[2]/totE)
	if tvTr > 0.10 {
		t.Errorf("tracers miss the energy by TV %v", tvTr)
	}
	if tvAz <= tvTr {
		t.Errorf("control is blind: random hoppers TV %v, tracers %v", tvAz, tvTr)
	}
}

// THE CONNECTOR RECOLOURS, pre-registered: a tracer changes wire only by
// crossing the connector, and then exactly r -> 2r (or r -> 5r backwards).
func TestTracersChangeWireOnlyAtTheConnector(t *testing.T) {
	c := NuevoCircuito(16, 5, 7)
	tr := NuevosTrazadores(c.Pulso(2, 7, 1, 1.5), 5000, 9)
	for paso := 0; paso < 400; paso++ {
		antes := append([]int32(nil), tr.Nodo...)
		tr.Paso(0.125)
		for k, nuevo := range tr.Nodo {
			a, b := int(antes[k]), int(nuevo)
			ra, rb := a%c.m, b%c.m
			if ra == rb {
				continue
			}
			sa, sb := a/c.m, b/c.m
			xa, ya, xb, yb := sa%c.L, sa/c.L, sb%c.L, sb/c.L
			dx, dy := c.md(xb-xa+1)-1, c.md(yb-ya+1)-1
			w := c.giro(xa, ya, dx, dy)
			if w == 0 || c.mover(ra, w) != rb {
				t.Fatalf("tracer %d changed wire %d -> %d on a step (%d,%d) with twist %d", k, ra, rb, dx, dy, w)
			}
		}
	}
}
