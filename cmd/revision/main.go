// Revisión de H4 y H9 hecha por Yui (H10 en docs/HALLAZGOS.md).
// Desde la raíz de Hiperespacio: go run ./cmd/revision carpeta_nueva

package main

import (
	"encoding/csv"
	"fmt"
	t "github.com/nicoconvoz/Hiperespacio/tejido"
	"os"
	"path/filepath"
	"sort"
)

func check(err error) {
	if err != nil {
		panic(err)
	}
}
func must(ok bool) {
	if !ok {
		panic("resultado distinto del registro de referencia")
	}
}
func save(name string, rows [][]string) {
	f, e := os.Create(filepath.Join(os.Args[1], name+".csv"))
	check(e)
	w := csv.NewWriter(f)
	check(w.WriteAll(rows))
	check(f.Close())
}
func row(v ...any) []string {
	s := []string{}
	for _, x := range v {
		s = append(s, fmt.Sprint(x))
	}
	return s
}
func main() {
	if len(os.Args) != 2 {
		panic("indicar carpeta nueva de salida")
	}
	check(os.Mkdir(os.Args[1], 0755))
	base := t.Toro(15, 3)
	w := t.PalabraVenn{Regiones: t.VennComunes, Criterio: t.CritDisperso, Cantidad: 12}
	g := t.OrganismoVenn(base, w)
	truth := map[int]bool{}
	for _, k := range t.PlieguesVenn(base, w) {
		truth[k] = true
	}
	must(len(truth) == 12)
	a := [15]t.Mapa{}
	slices := [][]string{row("z", "escuchas", "sitios_detectados")}
	for i := range a {
		a[i] = t.Ecolocar(base, g, i)
		sort.Ints(a[i].Pliegues)
		slices = append(slices, row(i, a[i].Escuchas, a[i].Pliegues))
	}
	save("alturas", slices)
	score := func(zz ...int) (int, int, int) {
		seen := map[int]bool{}
		e := 0
		for _, z := range zz {
			e += a[z].Escuchas
			for _, k := range a[z].Pliegues {
				seen[k] = true
			}
		}
		h := 0
		for k := range seen {
			if truth[k] {
				h++
			}
		}
		return h, len(seen) - h, e
	}
	triples := [][]string{row("z1", "z2", "z3", "aciertos", "falsos", "escuchas", "equidistante")}
	hist := map[int]int{}
	pares := [][]string{row("z1", "z2", "aciertos", "falsos", "escuchas")}
	fp, even, pairs := 0, 0, 0
	for i := 0; i < 15; i++ {
		for j := i + 1; j < 15; j++ {
			h, f, cost := score(i, j)
			pares = append(pares, row(i, j, h, f, cost))
			if h == 12 && f == 0 {
				pairs++
			}
			for k := j + 1; k < 15; k++ {
				h, f, e := score(i, j, k)
				eq := j-i == 5 && k-j == 5
				triples = append(triples, row(i, j, k, h, f, e, eq))
				hist[h]++
				fp += f
				if eq && h == 12 && f == 0 {
					even++
				}
			}
		}
	}
	save("pares", pares)
	save("ternas", triples)
	fmt.Println("H4", hist, "falsos", fp, "equidistantes completas", even, "pares completos", pairs)
	must(len(triples) == 456 && fp == 0 && even == 5 && pairs == 22)
	for i, n := range []int{11, 14, 37, 73, 59, 261} {
		must(hist[i+7] == n)
	}
	ref := t.Volar(base, g, []int{2, 7, 12})
	must(len(ref.Pliegues) == 12 && ref.Escuchas == 691)
	for _, x := range ref.Pliegues {
		must(truth[x])
	}
	b := t.NuevaBrujula(21, 5, 13, 10)
	paths := [][]string{row("letras", "origen", "destino", "ruta", "vueltas")}
	for _, letters := range []string{"Aa", "Bb", "AaBb"} {
		sum, count, diam := 0, 0, 0
		for src := 0; src < 9; src++ {
			routes := map[int]string{src: ""}
			q := []int{src}
			for len(q) > 0 {
				x := q[0]
				q = q[1:]
				for _, c := range letters {
					v := b.Tocar(x, string(c))
					if _, ok := routes[v]; !ok {
						routes[v] = routes[x] + string(c)
						q = append(q, v)
					}
				}
			}
			if src == 1 {
				fmt.Print(letters, " desde 1 ", len(routes), " hojas ")
			}
			total, m := 0, 0
			for dest := 0; dest < 9; dest++ {
				s, ok := routes[dest]
				if !ok {
					paths = append(paths, row(letters, src, dest, "NA", "NA"))
					continue
				}
				must(b.Recorrer(src, s) == dest)
				if letters == "AaBb" {
					must(len(b.Rumbo(src, dest)) == len(s))
				}
				paths = append(paths, row(letters, src, dest, s, len(s)))
				if src != dest {
					sum += len(s)
					count++
					diam = max(diam, len(s))
					total += len(s)
					m = max(m, len(s))
				}
			}
			if src == 1 {
				fmt.Println("suma", total, "max", m)
			}
		}
		fmt.Println(letters, "vueltas", sum, "pares distintos alcanzables", count, "max", diam)
	}
	save("rutas", paths)
}
