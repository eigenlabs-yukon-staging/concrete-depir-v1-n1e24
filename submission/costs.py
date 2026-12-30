"""Cost script: split-storage full download, two servers (rules.md revision 6.4).

Standard library only, exact integers, deterministic.  It evaluates exactly the expressions of the cost theorem in
proof.md (section 0) and lists the native point of the submission.  There is NO procedure-defined count: every
quantity is an explicit integer expression.  As supplementary evidence only, small_case_test() builds the client's
selection circuit and runs the whole protocol at small sizes (with a small block width in place of w), checks the
output and every closed form, and runs exact single-gate redundancy scans.

Theorem (proof.md): for every integer m >= 1, n0 = 2 w m.  Server 1 stores x[0, wm), server 2 stores x[wm, 2wm).
    per server:  S = w m,  R = B = m,  U = w m,  GA = 0,  GP = 0,  Cq = 0,  Ca = w m
    client:      GQ = 0,  GR = 3 (n0 - 1)
    errors: perfect correctness, perfect privacy.
"""
W = 32768

# ============================================================================ gate-level builder
# Identical semantics to checkers/reference_circuits.py (Circuit.gate folds constants, one-argument tables,
# f(x, x) and f(x, NOT x), and merges identical gates).  Node formats: ("in",), ("g", table, a, b), ("not", a).
ZERO, ONE = -1, -2


class Circuit:
    def __init__(self):
        self.nodes = []
        self.memo = {}
        self.inputs = []

    def input(self):
        self.nodes.append(("in",))
        idx = len(self.nodes) - 1
        self.inputs.append(idx)
        return idx

    def NOT(self, a):
        if a == ZERO:
            return ONE
        if a == ONE:
            return ZERO
        node = self.nodes[a]
        if node[0] == "not":
            return node[1]
        key = ("not", a)
        if key not in self.memo:
            self.nodes.append(key)
            self.memo[key] = len(self.nodes) - 1
        return self.memo[key]

    def gate(self, table, a, b):
        """table: 4-bit integer, bit (2*x + y) is f(x, y)."""
        f = lambda x, y: (table >> (2 * x + y)) & 1
        consts = {ZERO: 0, ONE: 1}
        if a in consts and b in consts:
            return ONE if f(consts[a], consts[b]) else ZERO
        if a in consts or b in consts:
            if a in consts:
                x = consts[a]; g0, g1 = f(x, 0), f(x, 1); w = b
            else:
                y = consts[b]; g0, g1 = f(0, y), f(1, y); w = a
            if g0 == g1:
                return ONE if g0 else ZERO
            return w if (g0, g1) == (0, 1) else self.NOT(w)
        if a == b:
            g0, g1 = f(0, 0), f(1, 1)
            if g0 == g1:
                return ONE if g0 else ZERO
            return a if (g0, g1) == (0, 1) else self.NOT(a)
        na, nb = self.nodes[a], self.nodes[b]
        if (na[0] == "not" and na[1] == b) or (nb[0] == "not" and nb[1] == a):
            if na[0] == "not" and na[1] == b:
                w, g0, g1 = b, f(1, 0), f(0, 1)
            else:
                w, g0, g1 = a, f(0, 1), f(1, 0)
            if g0 == g1:
                return ONE if g0 else ZERO
            return w if (g0, g1) == (0, 1) else self.NOT(w)
        if a > b:
            a, b = b, a
            table = sum(((table >> (2 * y + x)) & 1) << (2 * x + y) for x in (0, 1) for y in (0, 1))
        if table in (0b1100, 0b0011, 0b1010, 0b0101):
            if table == 0b1100: return a
            if table == 0b0011: return self.NOT(a)
            if table == 0b1010: return b
            return self.NOT(b)
        if table == 0:
            return ZERO
        if table == 0b1111:
            return ONE
        key = ("g", table, a, b)
        if key not in self.memo:
            self.nodes.append(key)
            self.memo[key] = len(self.nodes) - 1
        return self.memo[key]

    def size(self, outputs):
        """Gates reachable from the outputs (unreachable gates are not part of the circuit)."""
        seen, stack = set(), [o for o in outputs if o >= 0]
        while stack:
            v = stack.pop()
            if v in seen:
                continue
            seen.add(v)
            node = self.nodes[v]
            if node[0] == "g":
                stack += [u for u in node[2:] if u >= 0]
            elif node[0] == "not":
                if node[1] >= 0:
                    stack.append(node[1])
        return sum(1 for v in seen if self.nodes[v][0] != "in")

    def evaluate(self, values, outputs):
        """values: one integer per input; integers are bit-sliced (bit t = execution t)."""
        nexec = max(1, max((v.bit_length() for v in values), default=1))
        mask = (1 << max(nexec, 1)) - 1
        return self.evaluate_sliced(values, outputs, mask)

    def evaluate_sliced(self, values, outputs, mask):
        val = {ZERO: 0, ONE: mask}
        for idx, v in zip(self.inputs, values):
            val[idx] = v & mask
        for i, node in enumerate(self.nodes):
            if node[0] == "g":
                t, a, b = node[1], val[node[2]], val[node[3]]
                out = 0
                if t & 1: out |= ~a & ~b
                if t & 2: out |= ~a & b
                if t & 4: out |= a & ~b
                if t & 8: out |= a & b
                val[i] = out & mask
            elif node[0] == "not":
                val[i] = ~val[node[1]] & mask
        return [val[o] for o in outputs]




AND_T, XOR_T = 0b1000, 0b0110


def point(m, w=W):
    if m < 1:
        raise ValueError("needs m >= 1")
    n0 = 2 * w * m
    server = dict(S=w * m, R=m, B=m, U=w * m, GA=0, GP=0, Cq=0, Ca=w * m)
    return dict(family="split-download", params=dict(m=m), n0=n0, servers=[dict(server), dict(server)],
                GQ=0, GR=3 * (n0 - 1), kc="perfect", kp="perfect")


def build_selector(c, data, idx):
    """Range-aware multiplexer tree: data = N wires (N >= 1), idx = ceil(log2 N) index wires (LSB first).  At level k
    the items are paired (2t, 2t + 1) and combined by MUX(idx_k, u, v) = u XOR (idx_k AND (u XOR v)) (3 gates); an
    unpaired last item is passed up unchanged.  Each mux lowers the item count by one: exactly 3 (N - 1) gates."""
    items = list(data)
    k = 0
    while len(items) > 1:
        nxt = []
        for t in range(0, len(items) - 1, 2):
            u, v = items[t], items[t + 1]
            nxt.append(c.gate(XOR_T, u, c.gate(AND_T, idx[k], c.gate(XOR_T, u, v))))
        if len(items) % 2:
            nxt.append(items[-1])
        items = nxt
        k += 1
    assert k == len(idx)
    return items[0]


def simulate(m, w_blk):
    """Whole protocol at n0 = 2 w_blk m with block width w_blk: storage, reads (block addresses), answers, client
    circuit; checks output = x_i for every index on several databases and re-measures every closed form."""
    import random
    rnd = random.Random(1000 * m + w_blk)
    n0 = 2 * w_blk * m
    k = (n0 - 1).bit_length()
    # server j stores DS_j = x[j w m, (j + 1) w m) and reads blocks 0..m-1 at constant addresses
    reads = [[(j, t) for t in range(m)] for j in range(2)]
    cr = Circuit()
    a = [cr.input() for _ in range(n0)]          # a_1 then a_2 = the two answers
    iw = [cr.input() for _ in range(k)]
    out = build_selector(cr, a, iw)
    for _ in range(4):
        x = [rnd.randrange(2) for _ in range(n0)]
        DS = [x[j * w_blk * m:(j + 1) * w_blk * m] for j in range(2)]
        ans = [sum((DS[j][t * w_blk:(t + 1) * w_blk] for (_, t) in reads[j]), []) for j in range(2)]
        for i in range(n0):
            ib = [(i >> b) & 1 for b in range(k)]
            assert cr.evaluate_sliced(ans[0] + ans[1] + ib, [out], 1)[0] == x[i]
    meas = dict(S=len(DS[0]), R=len(reads[0]), B=len(set(reads[0])), Ca=len(ans[0]), GR=cr.size([out]))
    ref = dict(S=w_blk * m, R=m, B=m, Ca=w_blk * m, GR=3 * (n0 - 1))
    assert meas == ref, (m, w_blk, meas, ref)
    return cr, a, iw, out, n0


def scan_selector(N):
    """Exact single-gate redundancy scan of the selector for N data bits over all valid indices and all data:
    replacing any gate by 0, 1, or any other non-descendant wire (plain or negated) changes the output somewhere.
    Uses bit-sliced evaluation over all (data, index) pairs."""
    c = Circuit()
    a = [c.input() for _ in range(N)]
    k = (N - 1).bit_length()
    iw = [c.input() for _ in range(k)]
    out = build_selector(c, a, iw)
    assert c.size([out]) == 3 * (N - 1)
    combos = [(d, i) for d in range(1 << N) for i in range(N)]
    mask = (1 << len(combos)) - 1
    vals = [sum(((d >> v) & 1) << p for p, (d, i) in enumerate(combos)) for v in range(N)] + \
           [sum(((i >> b) & 1) << p for p, (d, i) in enumerate(combos)) for b in range(k)]
    base = {ZERO: 0, ONE: mask}
    for idx_, v in zip(c.inputs, vals):
        base[idx_] = v
    for u, nd in enumerate(c.nodes):
        if nd[0] == "g":
            t, x_, y_ = nd[1], base[nd[2]], base[nd[3]]
            o = 0
            if t & 1: o |= ~x_ & ~y_
            if t & 2: o |= ~x_ & y_
            if t & 4: o |= x_ & ~y_
            if t & 8: o |= x_ & y_
            base[u] = o & mask
    want = base[out]
    cons = {u: [] for u in range(len(c.nodes))}
    for u, nd in enumerate(c.nodes):
        if nd[0] == "g":
            cons[nd[2]].append(u); cons[nd[3]].append(u)
    gates = [u for u, nd in enumerate(c.nodes) if nd[0] == "g"]
    for g_ in gates:
        desc, st = set(), list(cons[g_])
        while st:
            x_ = st.pop()
            if x_ not in desc:
                desc.add(x_); st += cons[x_]
        cands = [0, mask] + [base[x_] for x_ in range(len(c.nodes)) if x_ != g_ and x_ not in desc] + \
                [mask & ~base[x_] for x_ in range(len(c.nodes)) if x_ != g_ and x_ not in desc]
        for rv in cands:
            val = dict(base)
            val[g_] = rv
            for u in range(g_ + 1, len(c.nodes)):
                nd = c.nodes[u]
                if nd[0] == "g" and u in desc:
                    t, x_, y_ = nd[1], val[nd[2]], val[nd[3]]
                    o = 0
                    if t & 1: o |= ~x_ & ~y_
                    if t & 2: o |= ~x_ & y_
                    if t & 4: o |= x_ & ~y_
                    if t & 8: o |= x_ & y_
                    val[u] = o & mask
            assert val[out] != want, ("removable selector gate", N, g_)
    return len(gates)


SIM_CASES = [(1, 1), (1, 2), (2, 1), (3, 1), (3, 2), (5, 1), (2, 4), (7, 3), (16, 1), (25, 2)]
SCAN_N = list(range(2, 15))


def small_case_test():
    checked = 0
    for m, wb in SIM_CASES:
        simulate(m, wb)
        checked += 2 * wb * m
    for N in SCAN_N:
        checked += scan_selector(N)
    for N in list(range(1, 300)) + [1023, 1024, 1025, 4097]:
        c = Circuit()
        a = [c.input() for _ in range(N)]
        iw = [c.input() for _ in range((N - 1).bit_length())]
        o = build_selector(c, a, iw)
        assert c.size([o]) == 3 * (N - 1)
        if N <= 64:
            for i in range(N):
                vals = [int(v == i) for v in range(N)] + [(i >> b) & 1 for b in range(len(iw))]
                assert c.evaluate_sliced(vals, [o], 1)[0] == 1
        checked += 1
    return checked


# ============================================================================ native points
N_GRID = 10 ** 24
M_HEAD = N_GRID // (2 * W)          # n0 = 10^24 exactly


def native_points(grid_sizes=None, cap=None, w=W):
    return [point(M_HEAD, w)]


def nominations():
    return []


def _pid(p):
    return f"split{p['params']['m']}"


def _yukon_entrypoint():
    import json as _json, sys as _sys
    raw = _sys.stdin.read().strip()
    if not raw:
        for p in native_points():
            s = p["servers"][0]
            print(_pid(p), "n0=%d" % p["n0"], "W=%d" % (W * s["R"] + s["GA"]), "S=%d" % s["S"],
                  "C=%d" % (s["Cq"] + s["Ca"]), "L=%d" % (p["GQ"] + p["GR"]), "P=%d" % (s["S"] + s["GP"]))
        return
    req = _json.loads(raw)
    mode = req.get("mode")
    if mode == "small_case_test":
        print(_json.dumps({"mode": "small_case_test", "passed": True, "checked": small_case_test()}))
    elif mode == "size":
        out = []
        for p in native_points():
            s1, s2 = p["servers"]
            out.append({"id": _pid(p), "n0": str(p["n0"]),
                        "s1": [str(s1[f]) for f in ("S", "R", "B", "U", "GA", "GP", "Cq", "Ca")],
                        "s2": [str(s2[f]) for f in ("S", "R", "B", "U", "GA", "GP", "Cq", "Ca")],
                        "gq": str(p["GQ"]), "gr": str(p["GR"]), "kc": "p", "kp": "p"})
        print(_json.dumps({"mode": "size", "k": int(req["k"]), "count": len(out), "pts": out,
                           "nominations": nominations()}))
    else:
        raise ValueError(f"unknown mode: {mode}")


if __name__ == "__main__":
    _yukon_entrypoint()
