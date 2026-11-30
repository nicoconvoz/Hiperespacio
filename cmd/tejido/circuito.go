package main

import (
	"encoding/binary"
	"fmt"
	"image"
	"image/color"
	"image/png"
	"math"
	"os"
	"strings"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

// Circuit units: L0 = 10 uH per wire segment, C0 = 1 nF per wire end, so the
// natural frequency 1/(2 pi sqrt(L0 C0)) is 1.5915 MHz.
const f0MHz = 1.5915494309189535

// caraReloj names the wires in the order of the Seven clock.
var ordenReloj = []int{1, 2, 4, 8, 7, 5}

// pisoCircuito runs floor 9: the LC circuit of the Seven, simulated.
func pisoCircuito() {
	fmt.Println("\n== 9. EL CIRCUITO DEL SIETE: bobinas, capacitores y un cable cruzado ==")

	// ---- the spectrum, sector by sector ----
	c := tejido.NuevoCircuito(24, 8, 11)
	fmt.Println("  las 6 frecuencias de resonancia mas bajas de cada sector (MHz, L0 = 10 uH, C0 = 1 nF):")
	nombres := []string{"anillo, flujo 0  ", "anillo, flujo 1/6", "anillo, flujo 2/6", "anillo, flujo 3/6", "anillo, flujo 4/6", "anillo, flujo 5/6", "carcel 3-6, 0    ", "carcel 3-6, 1/2  ", "el 9, flujo 0    "}
	var espectros [][]float64
	for i, f := range c.Flujos() {
		ev := c.EspectroSector(f)
		espectros = append(espectros, ev)
		fmt.Printf("    %s:", nombres[i])
		for _, l := range ev[:6] {
			fmt.Printf(" %.4f", f0MHz*math.Sqrt(math.Max(l, 0)))
		}
		fmt.Println()
	}

	// ---- the circuit in time ----
	const L, dt = 48, 0.125
	cv := tejido.NuevoCircuito(L, 20, 23)
	s := cv.Pulso(8, 23, 1, 1.5)
	fmt.Println("  un pulso en el hilo 1, a la izquierda del nucleo: energia por cara del reloj (fraccion del total)")
	fmt.Println("    tiempo     1      2      4      8      7      5   | carcel 3, 6, 9")
	var fotos [][]float64
	tiempos := []float64{10, 20, 30, 45, 70, 120, 200, 300, 450}
	paso := 0
	for _, T := range tiempos {
		for float64(paso)*dt < T {
			s.Paso(dt)
			paso++
		}
		e := s.EnergiaPorHilo()
		tot := 0.0
		for _, v := range e {
			tot += v
		}
		fmt.Printf("    %5.0f  ", T)
		for _, r := range ordenReloj {
			fmt.Printf(" %.4f", e[r]/tot)
		}
		fmt.Printf("  |  %.0e %.0e %.0e\n", e[3]/tot, e[6]/tot, e[0]/tot)
		fotos = append(fotos, s.EnergiaLocal())
	}
	fmt.Println("  cuanto blanco hay (no depende de donde se solde el conector, si no pasa por donde se inyecta):")
	fmt.Println("    tiempo   pureza media del color (1 = una sola cara, 0 = blanco)   lugares casi blancos (pureza < 0,25)")
	for k, e := range fotos {
		var pSum, wSum float64
		blancos, vivos := 0, 0
		for i := 0; i < L*L; i++ {
			t := 0.0
			for r := 0; r < 9; r++ {
				t += e[i*9+r]
			}
			if t < 1e-12 {
				continue
			}
			_, sat := mezcla(e[i*9 : i*9+9])
			pSum += t * sat
			wSum += t
			vivos++
			if sat < 0.25 {
				blancos++
			}
		}
		fmt.Printf("    %5.0f    %.3f                                                  %5.1f %%\n", tiempos[k], pSum/wSum, 100*float64(blancos)/float64(vivos))
	}
	os.WriteFile("docs/circuito-color.svg", []byte(laminaColor(fotos, tiempos, L, cv)), 0o644)
	pngColor("docs/circuito-color.png", fotos, L)
	os.WriteFile("docs/circuito-espectro.svg", []byte(laminaEspectro(espectros, nombres)), 0o644)
	fmt.Println("  laminas: docs/circuito-color.svg (y .png), docs/circuito-espectro.svg")

	sonidoReloj("docs/sonido-reloj.wav")

	// ---- the sound ----
	// 1 time unit = 1 ms, so the circuit's band (up to 0.45 cycles per unit)
	// lands below 450 Hz; one sample per step of dt = 0.125 gives 8000 Hz.
	for _, caso := range []struct {
		nombre string
		xc     int
	}{{"docs/sonido-con-vortice.wav", 20}, {"docs/sonido-sin-vortice.wav", -1}} {
		cc := tejido.NuevoCircuito(L, caso.xc, 23)
		st := cc.Pulso(8, 23, 1, 1.5)
		muestras := make([]float64, 24000)
		for i := range muestras {
			st.Paso(dt)
			muestras[i] = st.Voltaje(30, 30, 1)
		}
		escribirWAV(caso.nombre, muestras, 8000)
		fmt.Printf("  sonido: %s (3 s, oido en el hilo 1 en (30,30))\n", caso.nombre)
	}
}

func escribirWAV(nombre string, x []float64, tasa int) {
	pico := 0.0
	for _, v := range x {
		pico = math.Max(pico, math.Abs(v))
	}
	n := len(x)
	b := make([]byte, 44+2*n)
	copy(b[0:], "RIFF")
	binary.LittleEndian.PutUint32(b[4:], uint32(36+2*n))
	copy(b[8:], "WAVEfmt ")
	binary.LittleEndian.PutUint32(b[16:], 16)
	binary.LittleEndian.PutUint16(b[20:], 1)
	binary.LittleEndian.PutUint16(b[22:], 1)
	binary.LittleEndian.PutUint32(b[24:], uint32(tasa))
	binary.LittleEndian.PutUint32(b[28:], uint32(2*tasa))
	binary.LittleEndian.PutUint16(b[32:], 2)
	binary.LittleEndian.PutUint16(b[34:], 16)
	copy(b[36:], "data")
	binary.LittleEndian.PutUint32(b[40:], uint32(2*n))
	for i, v := range x {
		// a 30 ms fade at the ends only avoids a click; the body is untouched
		g := 1.0
		if f := tasa * 30 / 1000; i < f {
			g = float64(i) / float64(f)
		} else if i > n-f {
			g = float64(n-i) / float64(f)
		}
		binary.LittleEndian.PutUint16(b[44+2*i:], uint16(int16(math.Round(0.9*32767*g*v/pico))))
	}
	os.WriteFile(nombre, b, 0o644)
}

// colorCara gives each clock face a hue in the order of the Seven.
func colorCara(r int) (float64, bool) {
	for j, c := range ordenReloj {
		if c == r {
			return float64(j) * 60, true
		}
	}
	return 0, false
}

func hsl(h, s, l float64) string {
	c := (1 - math.Abs(2*l-1)) * s
	x := c * (1 - math.Abs(math.Mod(h/60, 2)-1))
	m := l - c/2
	var r, g, b float64
	switch {
	case h < 60:
		r, g, b = c, x, 0
	case h < 120:
		r, g, b = x, c, 0
	case h < 180:
		r, g, b = 0, c, x
	case h < 240:
		r, g, b = 0, x, c
	case h < 300:
		r, g, b = x, 0, c
	default:
		r, g, b = c, 0, x
	}
	return fmt.Sprintf("rgb(%d,%d,%d)", int(255*(r+m)), int(255*(g+m)), int(255*(b+m)))
}

// laminaColor paints each site with the hue of the wire that carries most of
// its energy, and lightness by the log of the total energy there.
func laminaColor(fotos [][]float64, tiempos []float64, L int, c *tejido.Circuito) string {
	const celda, sep, margen = 6.0, 26.0, 40.0
	cols := 3
	panel := float64(L) * celda
	ancho := margen*2 + float64(cols)*panel + float64(cols-1)*sep
	filas := (len(fotos) + cols - 1) / cols
	alto := margen + 70 + float64(filas)*(panel+40) + 70
	var b strings.Builder
	fmt.Fprintf(&b, `<svg xmlns="http://www.w3.org/2000/svg" width="%.0f" height="%.0f" viewBox="0 0 %.0f %.0f">
<rect width="100%%" height="100%%" fill="#0b1526"/>
<text x="%.0f" y="34" font-size="21" text-anchor="middle" font-family="Georgia" fill="#dce8f7">El circuito del Siete: un pulso en el hilo 1 rodea el vortice</text>
<text x="%.0f" y="56" font-size="12.5" text-anchor="middle" font-family="Georgia" fill="#8fa8c7">color = todas las caras mezcladas en la rueda del reloj (1 2 4 8 7 5) · color puro = una sola cara · blanco = el vortice mezclo todas parejo · linea blanca = el corte, del nucleo a la costura</text>
`, ancho, alto, ancho, alto, ancho/2, ancho/2)
	for k, e := range fotos {
		ox := margen + float64(k%cols)*(panel+sep)
		oy := margen + 50 + float64(k/cols)*(panel+40)
		fmt.Fprintf(&b, `<text x="%.0f" y="%.0f" font-size="13" text-anchor="middle" font-family="Georgia" fill="#ffd166">t = %.0f</text>
`, ox+panel/2, oy-6, tiempos[k])
		maxE := 0.0
		for i := 0; i < L*L; i++ {
			t := 0.0
			for r := 0; r < 9; r++ {
				t += e[i*9+r]
			}
			maxE = math.Max(maxE, t)
		}
		for y := 0; y < L; y++ {
			for x := 0; x < L; x++ {
				i := y*L + x
				t := 0.0
				for r := 0; r < 9; r++ {
					t += e[i*9+r]
				}
				luz := 0.0
				if t > 0 {
					luz = math.Max(0, 1+math.Log10(t/maxE)/5) // five decades of light
				}
				col := "rgb(11,21,38)"
				if luz > 0 {
					h, sat := mezcla(e[i*9 : i*9+9])
					col = hsl(h, 0.9*sat, luzMezcla(luz, sat))
				}
				fmt.Fprintf(&b, `<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>`, ox+float64(x)*celda, oy+float64(L-1-y)*celda, celda, celda, col)
			}
		}
		b.WriteString("\n")
		// the cut: between rows 23 and 24, from the core (x = 20.5) to the seam
		cy := oy + float64(L-1-23)*celda
		fmt.Fprintf(&b, `<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ffffff" stroke-width="1.2" opacity="0.8"/>
<circle cx="%.1f" cy="%.1f" r="3" fill="#ffffff"/>
`, ox+21*celda, cy, ox+panel, cy, ox+21*celda, cy)
	}
	ly := alto - 40
	for j, r := range ordenReloj {
		x := ancho/2 - 3*70 + float64(j)*70
		fmt.Fprintf(&b, `<rect x="%.0f" y="%.0f" width="16" height="16" fill="%s"/><text x="%.0f" y="%.0f" font-size="14" font-family="Georgia" fill="#dce8f7">%d</text>
`, x, ly, hsl(float64(j)*60, 0.85, 0.5), x+22, ly+13, r)
	}
	b.WriteString("</svg>\n")
	return b.String()
}

// laminaEspectro draws every resonance of each sector as a tick on a
// frequency axis: the six fluxes of the ring and the prison.
func laminaEspectro(esp [][]float64, nombres []string) string {
	const ancho, fila, margen, izq = 1100.0, 46.0, 40.0, 190.0
	alto := margen*2 + 60 + float64(len(esp))*fila + 30
	fmax := f0MHz * math.Sqrt(8)
	var b strings.Builder
	fmt.Fprintf(&b, `<svg xmlns="http://www.w3.org/2000/svg" width="%.0f" height="%.0f" viewBox="0 0 %.0f %.0f">
<rect width="100%%" height="100%%" fill="#0b1526"/>
<text x="%.0f" y="34" font-size="21" text-anchor="middle" font-family="Georgia" fill="#dce8f7">El espectro del circuito del Siete: seis vortices superpuestos y la carcel</text>
<text x="%.0f" y="56" font-size="12.5" text-anchor="middle" font-family="Georgia" fill="#8fa8c7">cada raya es una frecuencia de resonancia (MHz) · el flujo del vortice corre las rayas aunque ningun tramo este torcido</text>
`, ancho, alto, ancho, alto, ancho/2, ancho/2)
	for k, ev := range esp {
		y := margen + 60 + float64(k)*fila
		h, ok := 0.0, k < 6
		if ok {
			h = float64(k) * 60
		}
		col := hsl(h, 0.85, 0.6)
		if !ok {
			col = "#aab4c4"
		}
		fmt.Fprintf(&b, `<text x="%.0f" y="%.0f" font-size="13" font-family="Consolas" fill="#dce8f7">%s</text>
`, margen, y+5, strings.TrimSpace(nombres[k]))
		for _, l := range ev {
			x := izq + (ancho-izq-margen)*f0MHz*math.Sqrt(math.Max(l, 0))/fmax
			fmt.Fprintf(&b, `<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" opacity="0.8"/>`, x, y-12, x, y+12, col)
		}
		b.WriteString("\n")
	}
	ya := alto - margen
	for f := 0.0; f <= 4.5; f += 0.5 {
		x := izq + (ancho-izq-margen)*f/fmax
		fmt.Fprintf(&b, `<text x="%.1f" y="%.0f" font-size="11" text-anchor="middle" font-family="Georgia" fill="#8fa8c7">%.1f</text>`, x, ya, f)
	}
	b.WriteString("\n</svg>\n")
	return b.String()
}

// pngColor writes the same painting as laminaColor as a PNG (6 px per site),
// panels side by side in rows of three.
func pngColor(nombre string, fotos [][]float64, L int) {
	const celda, sep = 6, 12
	cols := 3
	filas := (len(fotos) + cols - 1) / cols
	W := cols*L*celda + (cols-1)*sep
	H := filas*L*celda + (filas-1)*sep
	img := image.NewRGBA(image.Rect(0, 0, W, H))
	for i := range img.Pix {
		img.Pix[i] = []uint8{11, 21, 38, 255}[i%4]
	}
	for k, e := range fotos {
		ox := (k % cols) * (L*celda + sep)
		oy := (k / cols) * (L*celda + sep)
		maxE := 0.0
		for i := 0; i < L*L; i++ {
			t := 0.0
			for r := 0; r < 9; r++ {
				t += e[i*9+r]
			}
			maxE = math.Max(maxE, t)
		}
		for y := 0; y < L; y++ {
			for x := 0; x < L; x++ {
				i := y*L + x
				t := 0.0
				for r := 0; r < 9; r++ {
					t += e[i*9+r]
				}
				col := color.RGBA{11, 21, 38, 255}
				if t > 0 {
					if luz := math.Max(0, 1+math.Log10(t/maxE)/5); luz > 0 {
						h, sat := mezcla(e[i*9 : i*9+9])
						col = rgbHSL(h, 0.9*sat, luzMezcla(luz, sat))
					}
				}
				for dy := 0; dy < celda; dy++ {
					for dx := 0; dx < celda; dx++ {
						img.Set(ox+x*celda+dx, oy+(L-1-y)*celda+dy, col)
					}
				}
			}
		}
		// the cut, between rows 23 and 24, from the core to the seam
		cy := oy + (L-1-23)*celda
		for x := 21 * celda; x < L*celda; x++ {
			img.Set(ox+x, cy, color.RGBA{255, 255, 255, 255})
		}
	}
	f, err := os.Create(nombre)
	if err != nil {
		return
	}
	defer f.Close()
	png.Encode(f, img)
}

func rgbHSL(h, s, l float64) color.RGBA {
	c := (1 - math.Abs(2*l-1)) * s
	x := c * (1 - math.Abs(math.Mod(h/60, 2)-1))
	m := l - c/2
	var r, g, b float64
	switch {
	case h < 60:
		r, g, b = c, x, 0
	case h < 120:
		r, g, b = x, c, 0
	case h < 180:
		r, g, b = 0, c, x
	case h < 240:
		r, g, b = 0, x, c
	case h < 300:
		r, g, b = x, 0, c
	default:
		r, g, b = c, 0, x
	}
	return color.RGBA{uint8(255 * (r + m)), uint8(255 * (g + m)), uint8(255 * (b + m)), 255}
}

// mezcla paints a site by ALL its wires at once. The colour wheel is the
// Seven clock (face j of 1-2-4-8-7-5 at hue 60*j degrees); each face pulls
// with its energy, and the result is their circular mean:
//
//	z = sum_j w_j e^(i pi j / 3) / sum_j w_j,   hue = arg z,   sat = |z|.
//
// One face alone gives a pure colour (sat = 1); faces mixed evenly cancel
// and give white (sat = 0). Moving the crossed connector only multiplies the
// wires of a region by a power of 2, which rotates the wheel: the hue turns
// but |z| does not. So the whiteness of a site does not depend on where the
// connector is soldered, as long as the connector does not pass through the
// place where the pulse is injected (tested in tejido/circuito_test.go). The prison wires (3, 6, 9) never hold energy for a
// pulse born in the ring; if they did they would count as uncoloured weight.
func mezcla(e []float64) (hue, sat float64) {
	var zr, zi, tot float64
	for r, w := range e {
		if w <= 0 {
			continue
		}
		tot += w
		if h, ok := colorCara(r); ok {
			zr += w * math.Cos(h*math.Pi/180)
			zi += w * math.Sin(h*math.Pi/180)
		}
	}
	if tot == 0 {
		return 0, 0
	}
	hue = math.Atan2(zi, zr) * 180 / math.Pi
	if hue < 0 {
		hue += 360
	}
	return hue, math.Hypot(zr, zi) / tot
}

// luzMezcla lights a site: the energy sets how bright, and the more evenly
// the faces are mixed the closer to white it goes.
func luzMezcla(luz, sat float64) float64 {
	return 0.08 + luz*(0.5+0.42*(1-sat))
}
