"""Weaves Janax assembly from a small part of Python: whole numbers of 64 bits, while, if, and calls without arguments.
Names of `memoria` live in the cabin; the other names of a function live in registers, the busiest first, and a function
keeps its own when it calls another. Q[a] is the word at address a, B[a] the byte; sys() attends the queue at PEDIDOS.
Capital names are constants. >> keeps the sign; // is the division of Janax, towards zero."""
import ast
OPS = {ast.Add: 'jadd', ast.Sub: 'jsub', ast.Mult: 'jmul', ast.FloorDiv: 'jdiv', ast.LShift: 'jshl', ast.RShift: 'jsar', ast.BitAnd: 'jand', ast.BitOr: 'jor', ast.BitXor: 'jxor'}
CUENTA = {ast.Add: lambda a, b: a+b, ast.Sub: lambda a, b: a-b, ast.Mult: lambda a, b: a*b, ast.FloorDiv: lambda a, b: a//b, ast.LShift: lambda a, b: a << b, ast.RShift: lambda a, b: a >> b, ast.BitOr: lambda a, b: a | b, ast.BitAnd: lambda a, b: a & b}
NO = {ast.Lt: ast.GtE, ast.GtE: ast.Lt, ast.Gt: ast.LtE, ast.LtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq}
LOCALES, SUELTOS = ['j3', 'j4', 'j5', 'j6', 'j7', 'j8', 'j9', 'j10', 'j0', 'j15'], ['j11', 'j12', 'j13', 'j14']
class Tejedor:
    def __init__(self, const, memoria, base, tope, pedidos):
        self.c, self.o, self.n, self.pedidos = dict(const), [], 0, pedidos; self.mem = {}; self.libre, self.tope = base, tope
        for m in memoria: self.mem[m] = self.lugar()
    def lugar(self): a = self.libre; self.libre += 8; assert a < self.tope; return a
    def w(self, s): self.o.append(s)
    def et(self): self.n += 1; return f"l{self.n}"
    def val(self, e):                          # the number, if it is known now
        if isinstance(e, ast.Constant): return int(e.value)
        if isinstance(e, ast.Name): return self.c.get(e.id)
        if isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.USub): v = self.val(e.operand); return None if v is None else -v
        if isinstance(e, ast.BinOp) and type(e.op) in CUENTA:
            a, b = self.val(e.left), self.val(e.right); return None if a is None or b is None else CUENTA[type(e.op)](a, b)
    def toma(self): assert self.temps, "too many temporaries: " + ast.unparse(self.aqui); return self.temps.pop()
    def deja(self, r):
        if r in SUELTOS and r not in self.temps: self.temps.append(r)
    def carga(self, r, v):
        if -0x8000 <= v < 0x8000: self.w(f"jldi {r}, {v}")
        elif -0x80000000 <= v < 0x80000000: self.w(f"jldi {r}, {v >> 16}"); self.w(f"jshi {r}, {v & 0xFFFF}")
        else: self.carga(r, v >> 16); self.w(f"jshi {r}, {v & 0xFFFF}")
    def hondo(self, e):                        # how many temporaries it asks for: the deeper side goes first
        v = self.val(e)
        if v is not None: return int(v not in (0, 1))
        if isinstance(e, ast.Name): return int(e.id not in self.reg)
        if isinstance(e, ast.Subscript): return max(1, self.hondo(e.slice))
        if isinstance(e, ast.UnaryOp): return max(1, self.hondo(e.operand))
        a, b = self.hondo(e.left), self.hondo(e.right); return max(1, a, b) if a != b else a+1
    def lado(self, e):                         # base register and small constant of an address
        v = self.val(e)
        if v is not None and 0 <= v < 0x8000: return 'j2', v
        if isinstance(e, ast.BinOp) and isinstance(e.op, ast.Add):
            for a, b in ((e.left, e.right), (e.right, e.left)):
                k = self.val(b)
                if k is not None and -0x8000 <= k < 0x8000: return self.ev(a), k
        return self.ev(e), 0
    def ev(self, e, dest=None):
        v = self.val(e)
        if v is not None:
            if dest is None and v in (0, 1): return ('j2', 'j1')[v]
            r = dest or self.toma(); self.carga(r, v); return r
        if isinstance(e, ast.Name):
            r = self.reg.get(e.id)
            if r:
                if dest and dest != r: self.w(f"jor {dest}, {r}, {r}"); return dest
                return r
            a = self.mem[e.id] if e.id in self.mem else self.fijo[e.id]; r = dest or self.toma(); self.w(f"jld {r}, j2, {a}"); return r
        if isinstance(e, ast.Subscript): b, k = self.lado(e.slice); self.deja(b); r = dest or self.toma(); self.w(f"{'jld' if e.value.id == 'Q' else 'jldb'} {r}, {b}, {k}"); return r
        if isinstance(e, ast.UnaryOp): a = self.ev(e.operand); self.deja(a); r = dest or self.toma(); self.w(f"jsub {r}, j2, {a}"); return r
        if self.hondo(e.right) > self.hondo(e.left): b = self.ev(e.right); a = self.ev(e.left)
        else: a = self.ev(e.left); b = self.ev(e.right)
        self.deja(a); self.deja(b); r = dest or self.toma(); self.w(f"{OPS[type(e.op)]} {r}, {a}, {b}"); return r
    def si(self, e, et, vale):                 # jumps to et when the condition is worth vale
        if isinstance(e, ast.UnaryOp) and isinstance(e.op, ast.Not): return self.si(e.operand, et, not vale)
        if isinstance(e, ast.BoolOp):
            if isinstance(e.op, ast.And) != vale: [self.si(x, et, vale) for x in e.values]; return
            fin = self.et(); [self.si(x, fin, not vale) for x in e.values[:-1]]; self.si(e.values[-1], et, vale); self.w(fin+':'); return
        if not isinstance(e, ast.Compare): r = self.ev(e); self.deja(r); self.w(f"{'jjnz' if vale else 'jjz'} {r}, {et}"); return
        op, a, b = type(e.ops[0]), e.left, e.comparators[0]
        if not vale: op = NO[op]
        if op in (ast.Gt, ast.LtE): a, b = b, a; op = {ast.Gt: ast.Lt, ast.LtE: ast.GtE}[op]
        x = self.ev(a)
        if self.val(b) != 0: y = self.ev(b); self.deja(x); self.deja(y); t = self.toma(); self.w(f"jsub {t}, {x}, {y}"); x = t
        self.deja(x); self.w({ast.Lt: 'jjn', ast.GtE: 'jjnn', ast.Eq: 'jjz', ast.NotEq: 'jjnz'}[op] + f" {x}, {et}")
    def pone(self, t, e):
        if isinstance(t, ast.Subscript): r = self.ev(e); b, k = self.lado(t.slice); self.w(f"{'jst' if t.value.id == 'Q' else 'jstb'} {r}, {b}, {k}"); self.deja(r); self.deja(b)
        elif t.id in self.reg: self.ev(e, self.reg[t.id])
        else: r = self.ev(e); self.w(f"jst {r}, j2, {self.mem[t.id] if t.id in self.mem else self.fijo[t.id]}"); self.deja(r)
    def cuerpo(self, l):
        for s in l:
            assert len(self.temps) == len(SUELTOS), ast.unparse(s); self.aqui = s
            if isinstance(s, ast.Assign): self.pone(s.targets[0], s.value)
            elif isinstance(s, ast.AugAssign): self.pone(s.target, ast.BinOp(s.target, s.op, s.value))
            elif isinstance(s, ast.If):
                no = self.et(); self.si(s.test, no, False); self.cuerpo(s.body)
                if s.orelse: fin = self.et(); self.w(f"jjmp {fin}"); self.w(no+':'); self.cuerpo(s.orelse); self.w(fin+':')
                else: self.w(no+':')
            elif isinstance(s, ast.While):
                b, c, f = self.et(), self.et(), self.et(); self.fines.append(f); self.w(f"jjmp {c}"); self.w(b+':'); self.cuerpo(s.body); self.w(c+':'); self.si(s.test, b, True); self.w(f+':'); self.fines.pop()
            elif isinstance(s, ast.Break): self.w(f"jjmp {self.fines[-1]}")
            elif isinstance(s, ast.Return): self.w('jret')
            elif isinstance(s, ast.Expr) and isinstance(s.value, ast.Call):
                n = s.value.func.id
                if n == 'sys': r = self.toma(); self.carga(r, self.pedidos); self.w(f"jsys {r}, {r}"); self.deja(r)
                elif n == 'fin': self.w('jhalt')
                else:
                    for k, r in self.reg.items(): self.w(f"jst {r}, j2, {self.fijo[k]}")
                    self.w(f"jcall f_{n}")
                    for k, r in self.reg.items(): self.w(f"jld {r}, j2, {self.fijo[k]}")
            elif isinstance(s, ast.Expr): pass
            else: raise SyntaxError(ast.unparse(s))
    def funcion(self, f):
        peso = {}
        def mira(x, p):
            if isinstance(x, ast.Name) and x.id not in self.mem and x.id not in self.c and x.id not in 'QB': peso[x.id] = peso.get(x.id, 0) + p
            if isinstance(x, ast.Call): return
            for y in ast.iter_child_nodes(x): mira(y, p*10 if isinstance(x, ast.While) else p)
        for s in f.body: mira(s, 1)
        puestos = {x.id for s in f.body for x in ast.walk(s) if isinstance(x, ast.Name) and isinstance(x.ctx, ast.Store)}; assert set(peso) <= puestos, (f.name, set(peso)-puestos)
        self.fijo = {k: self.lugar() for k in peso}; self.reg = dict(zip(sorted(peso, key=lambda k: -peso[k]), LOCALES)); self.temps = SUELTOS[::-1]; self.fines = []
        self.w(f"f_{f.name}:"); self.cuerpo(f.body); self.w('jret')
    def teje(self, texto):
        for f in ast.parse(texto).body: self.funcion(f)
