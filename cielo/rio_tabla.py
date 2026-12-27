"""Read the table of GD-1 by Tavangar and Price-Whelan (zenodo 15428120) into a small file. Usage: python rio_tabla.py <table.mrt> <campo.npy>"""
import re, sys
import numpy as np
COL = ("g0", "i0", "phi1", "phi2", "pm1", "pm2", "e_pm1", "e_pm2", "rv", "e_rv", "CMD_cut", "memb_prob", "source_id")
def leer(path):
    pos, filas, rayas = {}, [], 0
    with open(path, encoding="ascii") as f:
        for l in f:
            if l.startswith("-----"): rayas += 1; continue
            if rayas < 4:
                m = re.match(r"\s*(?:(\d+)-\s*)?(\d+)\s+[IFE][\d.]+\s+\S+\s+(\S+)", l)
                if m: pos[m[3]] = (int(m[1] or m[2])-1, int(m[2]))
                continue
            if len(l) > 500: filas.append([l[pos[c][0]:pos[c][1]] for c in COL])
    a = np.array(filas); t = np.zeros(len(a), [(c, "i8" if c == "source_id" else "f8") for c in COL])
    for i, c in enumerate(COL): t[c] = a[:, i].astype(t.dtype[c])
    return t
if __name__ == "__main__": t = leer(sys.argv[1]); np.save(sys.argv[2], t); print(len(t), "stars;", {c: (float(t[c].min()), float(t[c].max())) for c in COL[:-1]})
