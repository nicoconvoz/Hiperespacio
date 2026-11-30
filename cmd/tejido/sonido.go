package main

import (
	"fmt"
	"math"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

// notasReloj gives each clock face a note, in the order 1-2-4-8-7-5:
// C4, D4, E4, G4, A4, C5 (Hz). A choice of taste, not a measurement.
var notasReloj = []float64{261.63, 293.66, 329.63, 392.00, 440.00, 523.25}

// sonidoReloj sonifies the measured equalisation of the clock: the circuit of
// floor 9 is run to t = 450 and, every time unit, the energy fraction of each
// face sets the loudness of that face's note (amplitude = sqrt of the
// fraction, so loudness follows energy). 450 time units become 9 seconds.
// This is a sonification of measured data, not the voltage of the circuit.
func sonidoReloj(nombre string) {
	const L, dt, tasa = 48, 0.125, 22050
	c := tejido.NuevoCircuito(L, 20, 23)
	s := c.Pulso(8, 23, 1, 1.5)
	const unidades = 450
	frac := make([][6]float64, unidades+1)
	medir := func(t int) {
		e := s.EnergiaPorHilo()
		tot := 0.0
		for _, v := range e {
			tot += v
		}
		for j, r := range ordenReloj {
			frac[t][j] = math.Max(0, e[r]/tot)
		}
	}
	medir(0)
	for t := 1; t <= unidades; t++ {
		for k := 0; k < 8; k++ { // 8 steps of 0.125 = 1 time unit
			s.Paso(dt)
		}
		medir(t)
	}
	segundos := 9.0
	n := int(segundos * tasa)
	x := make([]float64, n)
	for i := range x {
		tt := float64(i) / tasa
		u := tt / segundos * unidades // time unit being played
		k := int(u)
		if k >= unidades {
			k = unidades - 1
		}
		f := u - float64(k)
		v := 0.0
		for j, nota := range notasReloj {
			a := (1-f)*frac[k][j] + f*frac[k+1][j]
			v += math.Sqrt(a) * math.Sin(2*math.Pi*nota*tt)
		}
		x[i] = v
	}
	escribirWAV(nombre, x, tasa)
	fmt.Printf("  sonido: %s (9 s: el reloj igualandose, una nota por cara)\n", nombre)
}
