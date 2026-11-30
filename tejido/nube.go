package tejido

import (
	"bytes"
	"encoding/binary"
	"math"
)

// THE CLOUD (floor 10). Writes a picture of the organism as a Gotching
// particle cloud, format .nube version 3, exactly as Gotching's exporter
// (herramientas/bichos/cmd/exportarnube) writes it and NubeViva.cs reads it:
//
//	"NUBE", u8 3, f32 fine step, u16 bones,
//	per bone: i16 mother, f32 Ax Ay Bx By, f32 arm, f32 reach,
//	          f32 x0 x1 y1 (territory), u32 mass         (42 bytes)
//	u8 levels; per level: f32 step, i32 k0x, i32 k0y, u16 width, u16 height,
//	          ceil(w*h/8) bytes of bits LSB-first, 3 bytes RGB per particle.
//
// Units: the drawing is 1 tall, X = 0 at its horizontal centre, Y grows
// downward. Every particle sits at the exact centre of its cell, so cells are
// counted in half steps (2X/step is an odd integer): nothing is rounded.

// CeldaNube is one cell of the finest grid: a particle or nothing.
type CeldaNube struct {
	Hay     bool
	R, G, B uint8
}

// HuesoNube is a bone: a segment from A (its pivot) to B, hanging from Madre
// (-1 for a root; mothers come before daughters).
type HuesoNube struct {
	Madre          int
	Ax, Ay, Bx, By float64
}

// NubeVortice is a W x H grid of cells (row-major, row 0 on top) plus bones.
type NubeVortice struct {
	W, H   int
	Celdas []CeldaNube
	Huesos []HuesoNube
}

type ptoNube struct {
	x, y    float64
	r, g, b float64
	hueso   int
}

// fina returns the finest level's particles with their dominant bone.
func (n *NubeVortice) fina() (paso float64, pts []ptoNube) {
	paso = 1 / float64(n.H)
	for j, c := range n.Celdas {
		if !c.Hay {
			continue
		}
		x := (float64(j%n.W) + 0.5 - float64(n.W)/2) * paso
		y := (float64(j/n.W) + 0.5) * paso
		pts = append(pts, ptoNube{x, y, float64(c.R), float64(c.G), float64(c.B), n.dominante(x, y)})
	}
	return
}

// dominante is the bone with the largest weight 1/(d^2 + 1e-6), d the
// distance to the bone's segment: the first of NubeViva.Atar's three.
func (n *NubeVortice) dominante(x, y float64) int {
	mejor, mw := -1, -1.0
	for i, h := range n.Huesos {
		d := distSegmento(h, x, y)
		if w := 1 / (d*d + 1e-6); w > mw {
			mejor, mw = i, w
		}
	}
	return mejor
}

func distSegmento(h HuesoNube, x, y float64) float64 {
	dx, dy := h.Bx-h.Ax, h.By-h.Ay
	l2 := dx*dx + dy*dy
	t := 0.0
	if l2 > 0 {
		t = math.Max(0, math.Min(1, ((x-h.Ax)*dx+(y-h.Ay)*dy)/l2))
	}
	return math.Hypot(x-h.Ax-t*dx, y-h.Ay-t*dy)
}

// encoger is Gotching's Encoger: double the step, gather the particles by
// floor(X/step) cells, place each coarse particle at its cell centre with the
// mean colour, in reading order.
func encoger(paso float64, pts []ptoNube) (float64, []ptoNube) {
	p2 := 2 * paso
	type bolsa struct{ r, g, b, k float64 }
	cubos := map[[2]int]*bolsa{}
	minX, minY, maxX, maxY := 1<<30, 1<<30, -(1 << 30), -(1 << 30)
	for _, p := range pts {
		k := [2]int{int(math.Floor(p.x / p2)), int(math.Floor(p.y / p2))}
		b := cubos[k]
		if b == nil {
			b = &bolsa{}
			cubos[k] = b
		}
		b.r += p.r
		b.g += p.g
		b.b += p.b
		b.k++
		minX, maxX = min(minX, k[0]), max(maxX, k[0])
		minY, maxY = min(minY, k[1]), max(maxY, k[1])
	}
	var sal []ptoNube
	for y := minY; y <= maxY; y++ {
		for x := minX; x <= maxX; x++ {
			b := cubos[[2]int{x, y}]
			if b == nil {
				continue
			}
			sal = append(sal, ptoNube{x: (float64(x) + 0.5) * p2, y: (float64(y) + 0.5) * p2,
				r: b.r / b.k, g: b.g / b.k, b: b.b / b.k})
		}
	}
	return p2, sal
}

func aByte(v float64) uint8 { return uint8(math.Max(0, math.Min(255, math.Round(v)))) }

// rejilla is Gotching's enRejilla: cells in half steps, bits and colours in
// reading order.
func rejillaNube(paso float64, pts []ptoNube) (k0x, k0y, w, h int, bits, col []byte) {
	k0x, k0y = math.MaxInt32, math.MaxInt32
	k1x, k1y := math.MinInt32, math.MinInt32
	ks := make([][2]int, len(pts))
	for i, p := range pts {
		kx, ky := int(math.Round(2*p.x/paso)), int(math.Round(2*p.y/paso))
		ks[i] = [2]int{kx, ky}
		k0x, k1x = min(k0x, kx), max(k1x, kx)
		k0y, k1y = min(k0y, ky), max(k1y, ky)
	}
	w, h = (k1x-k0x)/2+1, (k1y-k0y)/2+1
	bits = make([]byte, (w*h+7)/8)
	tinta := make([][3]byte, w*h)
	hay := make([]bool, w*h)
	for i, k := range ks {
		j := (k[1]-k0y)/2*w + (k[0]-k0x)/2
		hay[j] = true
		tinta[j] = [3]byte{aByte(pts[i].r), aByte(pts[i].g), aByte(pts[i].b)}
		bits[j/8] |= 1 << uint(j%8)
	}
	for j := 0; j < w*h; j++ {
		if hay[j] {
			col = append(col, tinta[j][:]...)
		}
	}
	return
}

// Bytes encodes the cloud: four levels, bones calibrated on the fine level.
func (n *NubeVortice) Bytes() []byte {
	paso, pts := n.fina()
	var buf bytes.Buffer
	w := func(v any) { binary.Write(&buf, binary.LittleEndian, v) }
	buf.WriteString("NUBE")
	w(uint8(3))
	w(float32(paso))
	w(uint16(len(n.Huesos)))
	brazo, alcance, x0, x1, y1, masa := n.calibrar(paso, pts)
	for i, h := range n.Huesos {
		w(int16(h.Madre))
		w(float32(h.Ax))
		w(float32(h.Ay))
		w(float32(h.Bx))
		w(float32(h.By))
		w(float32(brazo[i]))
		w(float32(alcance[i]))
		w(float32(x0[i]))
		w(float32(x1[i]))
		w(float32(y1[i]))
		w(uint32(masa[i]))
	}
	niveles := [][]ptoNube{pts}
	pasos := []float64{paso}
	for len(niveles) < 4 {
		p2, sal := encoger(pasos[len(pasos)-1], niveles[len(niveles)-1])
		niveles, pasos = append(niveles, sal), append(pasos, p2)
	}
	w(uint8(len(niveles)))
	for l, nv := range niveles {
		k0x, k0y, ww, hh, bits, col := rejillaNube(pasos[l], nv)
		w(float32(pasos[l]))
		w(int32(k0x))
		w(int32(k0y))
		w(uint16(ww))
		w(uint16(hh))
		buf.Write(bits)
		buf.Write(col)
	}
	return buf.Bytes()
}

// calibrar is Gotching's calibrar and territorio: reach = farthest own
// particle from the pivot; arm = farthest own particle that touches (4-way) a
// particle of a bone that is not its own descendant; territory = x range and
// lowest y of its particles; mass = how many.
func (n *NubeVortice) calibrar(paso float64, pts []ptoNube) (brazo, alcance, x0, x1, y1 []float64, masa []int) {
	nh := len(n.Huesos)
	brazo, alcance = make([]float64, nh), make([]float64, nh)
	x0, x1, y1, masa = make([]float64, nh), make([]float64, nh), make([]float64, nh), make([]int, nh)
	for i := range x0 {
		x0[i], x1[i], y1[i] = math.Inf(1), math.Inf(-1), math.Inf(-1)
	}
	desciende := func(g, h int) bool {
		for g >= 0 {
			if g == h {
				return true
			}
			g = n.Huesos[g].Madre
		}
		return false
	}
	celda := map[[2]int]int{}
	for i, p := range pts {
		celda[[2]int{int(math.Round(2 * p.x / paso)), int(math.Round(2 * p.y / paso))}] = i
	}
	for _, p := range pts {
		h := p.hueso
		if h < 0 {
			continue
		}
		hb := n.Huesos[h]
		d := math.Hypot(p.x-hb.Ax, p.y-hb.Ay)
		alcance[h] = math.Max(alcance[h], d)
		masa[h]++
		x0[h], x1[h], y1[h] = math.Min(x0[h], p.x), math.Max(x1[h], p.x), math.Max(y1[h], p.y)
		kx, ky := int(math.Round(2*p.x/paso)), int(math.Round(2*p.y/paso))
		for _, dd := range [][2]int{{2, 0}, {-2, 0}, {0, 2}, {0, -2}} {
			j, ok := celda[[2]int{kx + dd[0], ky + dd[1]}]
			if !ok {
				continue
			}
			g := pts[j].hueso
			if g == h || g < 0 || desciende(g, h) {
				continue
			}
			brazo[h] = math.Max(brazo[h], d)
			break
		}
	}
	for i := range x0 {
		if masa[i] == 0 {
			x0[i], x1[i], y1[i] = 0, 0, 0
		}
	}
	return
}
