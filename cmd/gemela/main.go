// Command gemela is the native twin of janax/murcielago.jsm: the same method and
// the same draws, so both must print the same numbers.
// Usage: go run ./cmd/gemela <seed> <maps> <folds> <goroutines> [check]
package main

import (
	"fmt"
	"math"
	"os"
	"strconv"
	"sync"
	"time"

	"github.com/nicoconvoz/Hiperespacio/tejido"
)

const L, N3 = 15, 3375

var P [N3]int32
var N [N3][6]int32
var code [43]uint8

func preparar() {
	a, b := int32(0), int32(675)
	for s := 0; s < N3; s++ {
		if (s%L+2*(s/L%L))%5 == 0 {
			P[s] = a
			a++
		} else {
			P[s] = b
			b++
		}
	}
	for s := 0; s < N3; s++ {
		x, y, z := s%L, s/L%L, s/225
		id := func(x, y, z int) int32 { return P[(x+L)%L+L*((y+L)%L)+225*((z+L)%L)] }
		N[P[s]] = [6]int32{id(x+1, y, z), id(x-1, y, z), id(x, y+1, z), id(x, y-1, z), id(x, y, z+1), id(x, y, z-1)}
	}
	for i := range code {
		code[i] = 16
	}
	for m := 0; m < 6; m++ {
		code[42-7*m], code[36-6*m] = 1, 3
	}
	code[42], code[36], code[0] = 8, 2, 5
}

func correr(x uint64, mapas, n int, check bool) [7]uint64 {
	var R [N3]int64
	var T [N3]int64
	F := make([]int32, n)
	for i := range R {
		R[i] = 2058
	}
	var ex, esc, hits, fal, amb, bad uint64
	base := tejido.Toro(L, 3)
	for i := 0; i < mapas; i++ {
		var nat []int
		for j := 0; j < n; {
			x ^= x << 13
			x ^= x >> 7
			x ^= x << 17
			s := (x >> 32) * N3 >> 32
			p := P[s]
			if T[p] != 0 {
				continue
			}
			T[p] = 1
			F[j] = p
			j++
			m := int64(0)
			for _, u := range N[p] {
				m += T[u]
				R[u] += T[u] - 7
			}
			R[p] = 2052 - 6*m
			if check {
				nat = append(nat, int(s))
			}
		}
		if check { // the table must be the walker's own return probability
			g := tejido.OrganismoConPliegues(base, nat)
			for s := 0; s < N3; s += 7 {
				if math.Abs(7056*tejido.Calor(g, s, 2)[2]-float64(R[P[s]])) > 1e-8 {
					panic("la tabla no es el eco")
				}
			}
			for _, k := range nat {
				if math.Abs(7056*tejido.Calor(g, k, 2)[2]-float64(R[P[k]])) > 1e-8 {
					panic("la tabla no es el eco")
				}
			}
		}
		var h, f uint64
		oir := func(p int32) uint8 {
			c := code[R[p]-2016]
			if c&4 != 0 {
				amb++
			}
			if c&16 != 0 {
				bad++
			}
			if c&2 != 0 {
				if T[p] != 0 {
					h++
				} else {
					f++
				}
			}
			return c
		}
		for b := 0; b < 675; b += 9 {
			r := R[b : b+9 : b+9]
			if r[0]+r[1]+r[2]+r[3]+r[4]+r[5]+r[6]+r[7]+r[8] == 9*2058 {
				continue
			}
			for k := int32(b); k < int32(b+9); k++ {
				if R[k] != 2058 && oir(k)&1 != 0 {
					for _, u := range N[k][:4] {
						oir(u)
					}
					esc += 4
				}
			}
		}
		esc += 675
		if h == uint64(n) && f == 0 {
			ex++
		}
		hits += h
		fal += f
		for _, p := range F {
			R[p], T[p] = 2058, 0
			for _, u := range N[p] {
				R[u] = 2058
			}
		}
	}
	return [7]uint64{ex, esc, hits, fal, amb, bad, x}
}

func main() {
	a := func(i int) int { v, _ := strconv.Atoi(os.Args[i]); return v }
	preparar()
	var wg sync.WaitGroup
	out := make([][7]uint64, a(4))
	t := time.Now()
	for i := range out {
		wg.Add(1)
		go func() { defer wg.Done(); out[i] = correr(uint64(a(1)+i), a(2), a(3), len(os.Args) > 5) }()
	}
	wg.Wait()
	d := time.Since(t)
	for _, r := range out {
		for _, v := range r {
			fmt.Printf("%016x ", v)
		}
		fmt.Println()
	}
	fmt.Fprintln(os.Stderr, "gemela:", d)
}
