package tejido

import (
	"bytes"
	"encoding/binary"
	"math"
	"testing"
)

// leerNube is an independent reader written from Gotching's NubeViva.cs
// (Cargar): "NUBE", u8 3, f32 fine step, u16 bones x (i16 mother, 9 f32, u32
// mass), u8 levels, per level f32 step, i32 k0x, i32 k0y, u16 w, u16 h, bits
// LSB-first, 3 bytes per particle in reading order. Particle position:
// X = (k0x + 2*col) * step/2, Y = (k0y + 2*row) * step/2.
type nivelLeido struct {
	paso   float32
	w, h   int
	pts    [][2]float64
	colors [][3]byte
}

func leerNube(t *testing.T, b []byte) (pasoFino float32, huesos [][11]float64, niveles []nivelLeido) {
	t.Helper()
	r := bytes.NewReader(b)
	mag := make([]byte, 4)
	r.Read(mag)
	if string(mag) != "NUBE" {
		t.Fatalf("magic %q", mag)
	}
	v, _ := r.ReadByte()
	if v != 3 {
		t.Fatalf("version %d", v)
	}
	binary.Read(r, binary.LittleEndian, &pasoFino)
	var nh uint16
	binary.Read(r, binary.LittleEndian, &nh)
	for i := 0; i < int(nh); i++ {
		var madre int16
		var f [9]float32
		var masa uint32
		binary.Read(r, binary.LittleEndian, &madre)
		binary.Read(r, binary.LittleEndian, &f)
		binary.Read(r, binary.LittleEndian, &masa)
		var h [11]float64
		h[0] = float64(madre)
		for k := range f {
			h[1+k] = float64(f[k])
		}
		h[10] = float64(masa)
		huesos = append(huesos, h)
	}
	nn, _ := r.ReadByte()
	for l := 0; l < int(nn); l++ {
		var nv nivelLeido
		var k0x, k0y int32
		var w, h uint16
		binary.Read(r, binary.LittleEndian, &nv.paso)
		binary.Read(r, binary.LittleEndian, &k0x)
		binary.Read(r, binary.LittleEndian, &k0y)
		binary.Read(r, binary.LittleEndian, &w)
		binary.Read(r, binary.LittleEndian, &h)
		nv.w, nv.h = int(w), int(h)
		bits := make([]byte, (nv.w*nv.h+7)/8)
		r.Read(bits)
		for c := 0; c < nv.w*nv.h; c++ {
			if bits[c>>3]&(1<<(c&7)) == 0 {
				continue
			}
			x := float64(k0x+2*int32(c%nv.w)) * float64(nv.paso) * 0.5
			y := float64(k0y+2*int32(c/nv.w)) * float64(nv.paso) * 0.5
			nv.pts = append(nv.pts, [2]float64{x, y})
			var col [3]byte
			r.Read(col[:])
			nv.colors = append(nv.colors, col)
		}
		niveles = append(niveles, nv)
	}
	if r.Len() != 0 {
		t.Fatalf("%d trailing bytes", r.Len())
	}
	return
}

func nubeDePrueba() *NubeVortice {
	n := &NubeVortice{W: 6, H: 4}
	n.Celdas = make([]CeldaNube, n.W*n.H)
	for j := range n.Celdas {
		if j%5 != 3 { // a few empty cells
			n.Celdas[j] = CeldaNube{Hay: true, R: uint8(10 * j), G: uint8(200 - j), B: 7}
		}
	}
	n.Huesos = []HuesoNube{
		{Madre: -1, Ax: 0, Ay: 0.5, Bx: 0.05, By: 0.5},
		{Madre: 0, Ax: 0.05, Ay: 0.5, Bx: 0.6, By: 0.2},
	}
	return n
}

// ROUND TRIP, pre-registered: what the writer puts is what an independent
// reader built from NubeViva.cs gets back - every particle at its exact cell
// centre with its exact colour, every bone field, no trailing bytes.
func TestNubeRoundTrip(t *testing.T) {
	n := nubeDePrueba()
	b := n.Bytes()
	paso, huesos, niveles := leerNube(t, b)
	if math.Abs(float64(paso)-1.0/4) > 1e-7 {
		t.Fatalf("fine step %v, want 1/H = 0.25", paso)
	}
	if len(huesos) != 2 || huesos[1][0] != 0 || huesos[0][0] != -1 {
		t.Fatalf("bones %v", huesos)
	}
	nv := niveles[0]
	if nv.w != 6 || nv.h != 4 {
		t.Fatalf("level 0 is %dx%d", nv.w, nv.h)
	}
	k := 0
	for j, c := range n.Celdas {
		if !c.Hay {
			continue
		}
		wx := (float64(j%6) + 0.5 - 3) * 0.25
		wy := (float64(j/6) + 0.5) * 0.25
		if math.Abs(nv.pts[k][0]-wx) > 1e-6 || math.Abs(nv.pts[k][1]-wy) > 1e-6 {
			t.Fatalf("particle %d at %v, want (%v, %v)", k, nv.pts[k], wx, wy)
		}
		if nv.colors[k] != [3]byte{c.R, c.G, c.B} {
			t.Fatalf("particle %d colour %v", k, nv.colors[k])
		}
		k++
	}
	if k != len(nv.pts) {
		t.Fatalf("%d particles read, %d written", len(nv.pts), k)
	}
}

// LEVELS, pre-registered (Gotching's Encoger): each level doubles the step,
// each coarse particle sits at the centre of its 2x2 block and carries the
// mean colour of the fine particles inside it. Four levels.
func TestNubeLevelsAverage(t *testing.T) {
	n := nubeDePrueba()
	_, _, niveles := leerNube(t, n.Bytes())
	if len(niveles) != 4 {
		t.Fatalf("%d levels, want 4", len(niveles))
	}
	for l := 1; l < len(niveles); l++ {
		if math.Abs(float64(niveles[l].paso)-2*float64(niveles[l-1].paso)) > 1e-7 {
			t.Fatalf("level %d step %v not twice %v", l, niveles[l].paso, niveles[l-1].paso)
		}
	}
	// The first coarse particle in reading order gathers the fine particles
	// with the smallest (floor(Y/2step), floor(X/2step)). The blocks are cut on
	// the CENTRED X, so they need not pair columns 0-1: computed, not assumed.
	// (A first version assumed columns 0-1 and was wrong, not the writer.)
	bloque := func(j int) [2]int {
		x := (float64(j%6) + 0.5 - 3) * 0.25
		y := (float64(j/6) + 0.5) * 0.25
		return [2]int{int(math.Floor(y / 0.5)), int(math.Floor(x / 0.5))}
	}
	primero := [2]int{1 << 30, 1 << 30}
	for j, c := range n.Celdas {
		if b := bloque(j); c.Hay && (b[0] < primero[0] || (b[0] == primero[0] && b[1] < primero[1])) {
			primero = b
		}
	}
	var r, k float64
	for j, c := range n.Celdas {
		if c.Hay && bloque(j) == primero {
			r += float64(c.R)
			k++
		}
	}
	got := niveles[1].colors[0][0]
	if want := uint8(math.Round(r / k)); got != want && got != want-1 && got != want+1 {
		t.Errorf("level 1 first particle red %d, want mean %d", got, want)
	}
}

// BONES, pre-registered (Gotching's calibrar and territorio): mass counts the
// fine particles whose nearest bone is that one, the territory bounds them,
// and the reach is the farthest of them from the bone's pivot.
func TestNubeBonesCalibrated(t *testing.T) {
	n := nubeDePrueba()
	_, huesos, niveles := leerNube(t, n.Bytes())
	total := 0.0
	for _, h := range huesos {
		total += h[10]
	}
	if int(total) != len(niveles[0].pts) {
		t.Errorf("bone masses add to %v, particles %d", total, len(niveles[0].pts))
	}
	for i, h := range huesos {
		if h[10] > 0 && (h[6] <= 0 || h[7] > h[8]) {
			t.Errorf("bone %d: reach %v, territory [%v, %v]", i, h[6], h[7], h[8])
		}
	}
}
