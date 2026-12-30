"""Cost script: plain CGKS two-server PIR, planar and cubic shapes, no preprocessing (rules.md revision 6.4).

Standard library only, exact integers, deterministic. It evaluates exactly the expressions of the cost theorem in
proof.md (section 0) and lists the native points of the submission. There is NO procedure-defined count (rules §3,
§8): every quantity is an explicit integer expression of the theorem.  The query-circuit counts use the integer
function cnt(N) (gates of the range-aware one-hot decoder of proof.md §4.3), which the theorem defines by an explicit
well-founded recursion and proves exact by induction (proof.md Lemma 3); cnt() evaluates exactly that recursion.
As supplementary evidence only, small_case_test() builds decoders and query circuits at small parameters, runs exact
single-gate redundancy scans of them, and runs full gate-level simulations of both protocols.

Shape "planar" (R >= 2 rows, ell = 2^lam, lam >= 15):   n0 = R ell
    S = n0, Rj = Bj = n0 / w, Uj = n0, GA = (2R - 1) ell, GP = 0, Cq = R, Ca = ell,
    GQ = cnt(R) + R, GR = 4 ell - 3.
Shape "cube" (N1 = 2^alpha, alpha >= 15; N2 = 2^beta, beta >= 1; N3 >= 2):   n0 = N1 N2 N3, Sigma = N1 + N2 + N3
    S = n0, Rj = Bj = n0 / w, Uj = n0,
    GA = N1 N2 (2 N3 - 1) + N1 N3 (2 N2 - 1) + N1 (2 N2 - 1) + N2 (2 N1 - 1) + N3 (2 N1 - 1), GP = 0,
    Cq = Ca = Sigma, GQ = cnt(N1) + cnt(N2) + cnt(N3) + Sigma, GR = 3 Sigma - 1.
Errors: perfect correctness, perfect privacy.
"""
from math import comb  # noqa: F401  (kept for parity with the starter's interface)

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


# ----------------------------------------------------------------------------- signed literals
# A literal is (wire, neg).  Negations are never materialised as NOT gates inside the decoder: they are folded
# into the truth table of the consuming two-input gate (so the query circuit has no standalone NOT gate).
def _lit_gate(c, table, la, lb):
    (a, na), (b, nb) = la, lb
    if na:
        table = sum(((table >> (2 * (1 - x) + y)) & 1) << (2 * x + y) for x in (0, 1) for y in (0, 1))
    if nb:
        table = sum(((table >> (2 * x + (1 - y))) & 1) << (2 * x + y) for x in (0, 1) for y in (0, 1))
    return c.gate(table, a, b)


AND_T, XOR_T = 0b1000, 0b0110


# ============================================================================ the decoder dec(N) (proof.md §4.3)
def _split(N):
    k = (N - 1).bit_length()
    klo = k // 2
    U = -(-N // (1 << klo))
    Ntop = N - (U - 1) * (1 << klo)
    return k, klo, U, Ntop


def build_decoder(c, bits, N):
    """Literals e_r = [v == r] for r in [N], valid for every v in [0, N) given on bits (LSB first,
    len(bits) == ceil(log2 N)).  The construction of proof.md §4.3 (used here only for the supplementary
    small-case checks; the theorem's count is the proven expression cnt(N))."""
    if N == 1:
        return [(ONE, 0)]
    if N == 2:
        return [(bits[0], 1), (bits[0], 0)]
    if N == 3:
        e0 = (_lit_gate(c, AND_T, (bits[0], 1), (bits[1], 1)), 0)
        return [e0, (bits[0], 0), (bits[1], 0)]
    k, klo, U, Ntop = _split(N)
    lo = build_decoder(c, bits[:klo], 1 << klo)
    hi = build_decoder(c, bits[klo:k], U)
    out = []
    for r in range(N):
        u, v = r >> klo, r & ((1 << klo) - 1)
        if u == U - 1 and Ntop == 1:
            out.append(hi[u])                       # the top row holds a single valid index
        else:
            out.append((_lit_gate(c, AND_T, hi[u], lo[v]), 0))
    return out


_CNT = {1: 0, 2: 0, 3: 1}


def cnt(N):
    """The theorem's integer expression cnt(N) (proof.md §0, Lemma 5): cnt(1) = cnt(2) = 0, cnt(3) = 1, and for N >= 4
    cnt(N) = cnt(2^klo) + cnt(U) + N - [Ntop == 1], k = ceil(log2 N), klo = floor(k/2), U = ceil(N / 2^klo),
    Ntop = N - (U - 1) 2^klo.  Both arguments are < N, so the recursion is well founded."""
    if N in _CNT:
        return _CNT[N]
    k, klo, U, Ntop = _split(N)
    v = cnt(1 << klo) + cnt(U) + N - (1 if Ntop == 1 else 0)
    _CNT[N] = v
    return v


def _odc_scan(c, outputs, idx_wires, n_idx, coin_wires, full=True):
    """Self-contained exact single-gate ODC scan (same standard as checkers/odc_scan.py, plus --full):
    for every reachable gate, test replacement by 0, 1, each own input (plain or negated) and, with full=True,
    every other existing non-descendant wire (plain or negated), comparing ALL outputs over ALL index values
    in [0, n_idx) and ALL coin assignments.  Also flags standalone NOT gates feeding only two-input gates.
    Returns the list of findings (empty means irredundant)."""
    nodes = c.nodes
    ncoin = len(coin_wires)
    nexec = n_idx << ncoin
    mask = (1 << nexec) - 1
    vals = {}
    for bit, wv in enumerate(idx_wires):
        col = 0
        for e in range(nexec):
            if ((e >> ncoin) >> bit) & 1:
                col |= 1 << e
        vals[wv] = col
    for bit, wv in enumerate(coin_wires):
        col = 0
        for e in range(nexec):
            if (e >> bit) & 1:
                col |= 1 << e
        vals[wv] = col

    def run(override=None):
        val = {ZERO: 0, ONE: mask}
        for idx in c.inputs:
            val[idx] = vals.get(idx, 0)
        for u, nd in enumerate(nodes):
            if override is not None and u == override[0]:
                val[u] = override[1](val)
                continue
            if nd[0] == "g":
                t, a, b = nd[1], val[nd[2]], val[nd[3]]
                o = 0
                if t & 1: o |= ~a & ~b
                if t & 2: o |= ~a & b
                if t & 4: o |= a & ~b
                if t & 8: o |= a & b
                val[u] = o & mask
            elif nd[0] == "not":
                val[u] = ~val[nd[1]] & mask
        return val

    base = run()
    ref = [base[o] for o in outputs]
    reach, stack = set(), [o for o in outputs if o >= 0]
    while stack:
        u = stack.pop()
        if u in reach:
            continue
        reach.add(u)
        nd = nodes[u]
        if nd[0] == "g":
            stack += [x for x in nd[2:] if x >= 0]
        elif nd[0] == "not" and nd[1] >= 0:
            stack.append(nd[1])
    consumers = {u: [] for u in reach}
    for u in reach:
        nd = nodes[u]
        if nd[0] == "g":
            for x in nd[2:]:
                if x >= 0:
                    consumers[x].append(u)
        elif nd[0] == "not" and nd[1] >= 0:
            consumers[nd[1]].append(u)
    findings = []
    out_set = set(outputs)
    gates = sorted(u for u in reach if nodes[u][0] in ("g", "not"))
    for g_ in gates:
        nd = nodes[g_]
        if nd[0] == "not" and g_ not in out_set and consumers[g_] and \
                all(nodes[x][0] == "g" for x in consumers[g_]):
            findings.append((g_, "absorbable_not"))
        desc, q = set(), list(consumers[g_])
        while q:
            x = q.pop()
            if x not in desc:
                desc.add(x)
                q += consumers.get(x, [])
        cands = [("0", lambda v: 0), ("1", lambda v: mask)]
        own = [x for x in (nd[2:] if nd[0] == "g" else nd[1:]) if x >= 0]
        others = own if not full else [x for x in sorted(reach | set(c.inputs)) if x != g_ and x not in desc]
        for x in others:
            # x is not a descendant of g_, so its value is unchanged by the replacement: use the base run
            cands.append((f"w{x}", lambda v, x=x: base[x]))
            if nd[0] != "not":                    # a NOT gate replaced by a negated wire saves nothing
                cands.append((f"~w{x}", lambda v, x=x: ~base[x] & mask))
        for name, fn in cands:
            if g_ in out_set and name.startswith("~"):
                continue                      # an output cannot be replaced by a negated wire for free
            val = run((g_, fn))
            if [val[o] for o in outputs] == ref:
                findings.append((g_, name))
                break
    return findings



# ============================================================================ query circuits (proof.md §4.3)
def build_query_planar(R, lam):
    """Inputs: index i (ceil(log2 (R 2^lam)) wires) then coins z (R wires).  Outputs: q2 = z ^ e_rho (R wires)
    and the client state c = i mod 2^lam (lam wires, wiring)."""
    n0 = R << lam
    width = (n0 - 1).bit_length()
    c = Circuit()
    i_w = [c.input() for _ in range(width)]
    z_w = [c.input() for _ in range(R)]
    e = build_decoder(c, i_w[lam:], R)
    q2 = [_lit_gate(c, XOR_T, (z_w[r], 0), e[r]) for r in range(R)]
    return c, i_w, z_w, q2, i_w[:lam]


def build_query_cube(alpha, beta, N3):
    """Inputs: index i then coins (Z1, Z2, Z3).  Outputs: q2 = (Z1 ^ e_a, Z2 ^ e_b, Z3 ^ e_c) and the state (the
    wires of the one-hot literals; their fixed polarities are returned separately and absorbed by the consumer)."""
    N1, N2 = 1 << alpha, 1 << beta
    n0 = N1 * N2 * N3
    width = (n0 - 1).bit_length()
    c = Circuit()
    i_w = [c.input() for _ in range(width)]
    z_w = [c.input() for _ in range(N1 + N2 + N3)]
    e = build_decoder(c, i_w[:alpha], N1) + build_decoder(c, i_w[alpha:alpha + beta], N2) + \
        build_decoder(c, i_w[alpha + beta:], N3)
    q2 = [_lit_gate(c, XOR_T, (z_w[r], 0), e[r]) for r in range(len(e))]
    return c, i_w, z_w, q2, [wv for wv, _ in e], [ng for _, ng in e]


# ============================================================================ the cost theorem (proof.md §0)
def point_planar(R, lam, w=W):
    if R < 2 or lam < 15:
        raise ValueError("planar needs R >= 2, lam >= 15")
    ell = 1 << lam
    n0 = R * ell
    server = dict(S=n0, R=n0 // w, B=n0 // w, U=n0, GA=(2 * R - 1) * ell, GP=0, Cq=R, Ca=ell)
    return dict(family="plain-cgks", params=dict(shape="planar", R=R, lam=lam), n0=n0,
                servers=[dict(server), dict(server)], GQ=cnt(R) + R, GR=4 * ell - 3, kc="perfect", kp="perfect")


def point_cube(alpha, beta, N3, w=W):
    if alpha < 15 or beta < 1 or N3 < 2:
        raise ValueError("cube needs alpha >= 15, beta >= 1, N3 >= 2")
    N1, N2 = 1 << alpha, 1 << beta
    n0 = N1 * N2 * N3
    sig = N1 + N2 + N3
    GA = N1 * N2 * (2 * N3 - 1) + N1 * N3 * (2 * N2 - 1) + N1 * (2 * N2 - 1) + N2 * (2 * N1 - 1) + N3 * (2 * N1 - 1)
    server = dict(S=n0, R=n0 // w, B=n0 // w, U=n0, GA=GA, GP=0, Cq=sig, Ca=sig)
    return dict(family="plain-cgks", params=dict(shape="cube", alpha=alpha, beta=beta, N3=N3), n0=n0,
                servers=[dict(server), dict(server)], GQ=cnt(N1) + cnt(N2) + cnt(N3) + sig, GR=3 * sig - 1,
                kc="perfect", kp="perfect")


# ============================================================================ whole-protocol simulations
def _inner(ca, sel, vec):
    cur = ca.gate(AND_T, sel[0], vec[0])
    for s_, v_ in zip(sel[1:], vec[1:]):
        cur = ca.gate(XOR_T, cur, ca.gate(AND_T, s_, v_))
    return cur


def _run_answer(ca, ans, nq, reads, DS, w_blk, q, ov=None):
    """Evaluate an answer circuit whose inputs are the nq query wires followed by the read outputs."""
    read_of = {}
    for ridx, (base, outs) in enumerate(reads):
        for k_, o in enumerate(outs):
            read_of[o] = (ridx, k_)
    val = {ZERO: 0, ONE: 1}
    for uu, nd in enumerate(ca.nodes):
        if ov is not None and uu == ov[0]:
            val[uu] = ov[1]; continue
        if nd[0] == "in":
            if uu < nq:
                val[uu] = q[uu]
            else:
                ridx, k_ = read_of[uu]
                val[uu] = DS[reads[ridx][0] * w_blk + k_]
        elif nd[0] == "g":
            val[uu] = (nd[1] >> (2 * val[nd[2]] + val[nd[3]])) & 1
        else:
            val[uu] = 1 - val[nd[1]]
    return tuple(val[o] for o in ans), val


def _scan_answer(ca, ans, nq, reads, DSs, w_blk, tag):
    """Exhaustive single-gate replacement scan (0, 1, any non-descendant wire plain or negated) over every query."""
    qs = [[(qq >> k_) & 1 for k_ in range(nq)] for qq in range(1 << nq)]
    base_runs = [(q, DS, _run_answer(ca, ans, nq, reads, DS, w_blk, q)) for q in qs for DS in DSs]
    cons = {uu: [] for uu in range(len(ca.nodes))}
    for uu, nd in enumerate(ca.nodes):
        if nd[0] == "g":
            for x_ in nd[2:]:
                if x_ >= 0: cons[x_].append(uu)
        elif nd[0] == "not" and nd[1] >= 0:
            cons[nd[1]].append(uu)
    for g_ in [uu for uu, nd in enumerate(ca.nodes) if nd[0] in ("g", "not")]:
        desc, st_ = set(), list(cons[g_])
        while st_:
            x_ = st_.pop()
            if x_ not in desc:
                desc.add(x_); st_ += cons[x_]
        cands = [("c", 0), ("c", 1)] + [(k, x_) for x_ in range(len(ca.nodes)) if x_ != g_ and x_ not in desc
                                        for k in ("w", "n")]
        for kind, x_ in cands:
            ok = True
            for q, DS, (outb, vb) in base_runs:
                rv = x_ if kind == "c" else (vb[x_] if kind == "w" else 1 - vb[x_])
                if _run_answer(ca, ans, nq, reads, DS, w_blk, q, (g_, rv))[0] != outb:
                    ok = False; break
            if ok:
                raise AssertionError(("answer-circuit gate removable", tag, g_, kind, x_))


def simulate_planar(R, lam, w_blk):
    import random
    rnd = random.Random(31 * R + lam)
    ell = 1 << lam
    n0 = R * ell
    nb = n0 // w_blk
    ca = Circuit()
    qw = [ca.input() for _ in range(R)]
    reads = []
    rows = []
    for r in range(R):
        row = []
        for beta_ in range(ell // w_blk):
            outs = [ca.input() for _ in range(w_blk)]
            reads.append(((r * ell) // w_blk + beta_, outs))
            row += outs
        rows.append(row)
    ans = [_inner(ca, qw, [rows[r][col] for r in range(R)]) for col in range(ell)]
    cq, i_w, z_w, q2_w, st_w = build_query_planar(R, lam)
    cr = Circuit()
    a1 = [cr.input() for _ in range(ell)]
    a2 = [cr.input() for _ in range(ell)]
    cw = [cr.input() for _ in range(lam)]
    items = [cr.gate(XOR_T, p, q) for p, q in zip(a1, a2)]
    level = 0
    while len(items) > 1:
        items = [cr.gate(XOR_T, items[k], cr.gate(AND_T, cw[level], cr.gate(XOR_T, items[k], items[k + 1])))
                 for k in range(0, len(items), 2)]
        level += 1
    out_w = items[0]
    for _ in range(3):
        x = [rnd.randrange(2) for _ in range(n0)]
        for i in range(n0):
            for _z in range(2):
                zv = rnd.randrange(1 << R)
                ib = [(i >> k) & 1 for k in range(len(i_w))]
                zb = [(zv >> k) & 1 for k in range(R)]
                o = cq.evaluate_sliced(ib + zb, q2_w + st_w, 1)
                A1 = _run_answer(ca, ans, R, reads, x, w_blk, zb)[0]
                A2 = _run_answer(ca, ans, R, reads, x, w_blk, o[:R])[0]
                assert cr.evaluate_sliced(list(A1) + list(A2) + o[R:], [out_w], 1)[0] == x[i]
    meas = dict(S=n0, R=len(reads), B=len({b for b, _ in reads}), GA=ca.size(ans), GQ=cq.size(q2_w + st_w),
                GR=cr.size([out_w]))
    ref = dict(S=n0, R=n0 // w_blk, B=n0 // w_blk, GA=(2 * R - 1) * ell, GQ=cnt(R) + R, GR=4 * ell - 3)
    assert meas == ref, (R, lam, w_blk, meas, ref)
    if R <= 6:
        # for a fixed query every answer bit (and every wire it could be replaced by) is linear in x, so the
        # zero database and the n0 unit-vector databases decide equality exactly
        _scan_answer(ca, ans, R, reads, [[int(j == t) for j in range(n0)] for t in range(-1, n0)], w_blk,
                     ("planar", R, lam))
    return meas


def simulate_cube(alpha, beta, N3, w_blk):
    import random
    rnd = random.Random(7 * alpha + 11 * beta + 13 * N3)
    N1, N2 = 1 << alpha, 1 << beta
    n0 = N1 * N2 * N3
    sig = N1 + N2 + N3
    ca = Circuit()
    qw = [ca.input() for _ in range(sig)]
    X1, X2, X3 = qw[:N1], qw[N1:N1 + N2], qw[N1 + N2:]
    reads = []
    xv = [None] * n0
    for blk in range(n0 // w_blk):
        outs = [ca.input() for _ in range(w_blk)]
        reads.append((blk, outs))
        for k_, o in enumerate(outs):
            xv[blk * w_blk + k_] = o
    X = lambda a, b_, c_: xv[a + N1 * b_ + N1 * N2 * c_]
    T = {(a, b_): _inner(ca, X3, [X(a, b_, c_) for c_ in range(N3)]) for b_ in range(N2) for a in range(N1)}
    V = {(a, c_): _inner(ca, X2, [X(a, b_, c_) for b_ in range(N2)]) for c_ in range(N3) for a in range(N1)}
    y = [_inner(ca, X2, [T[(a, b_)] for b_ in range(N2)]) for a in range(N1)]
    z = [_inner(ca, X1, [T[(a, b_)] for a in range(N1)]) for b_ in range(N2)]
    u = [_inner(ca, X1, [V[(a, c_)] for a in range(N1)]) for c_ in range(N3)]
    ans = y + z + u
    cq, i_w, z_w, q2_w, st_w, pol = build_query_cube(alpha, beta, N3)
    cr = Circuit()
    a1 = [cr.input() for _ in range(sig)]
    a2 = [cr.input() for _ in range(sig)]
    ew = [cr.input() for _ in range(sig)]
    h = [_lit_gate(cr, AND_T, (e_, ng), (cr.gate(XOR_T, p, q), 0)) for e_, ng, p, q in zip(ew, pol, a1, a2)]
    out_w = h[0]
    for hv in h[1:]:
        out_w = cr.gate(XOR_T, out_w, hv)
    for _ in range(3):
        x = [rnd.randrange(2) for _ in range(n0)]
        for i in range(n0):
            for _z in range(2):
                zv = rnd.randrange(1 << sig)
                ib = [(i >> k) & 1 for k in range(len(i_w))]
                zb = [(zv >> k) & 1 for k in range(sig)]
                o = cq.evaluate_sliced(ib + zb, q2_w + st_w, 1)
                A1 = _run_answer(ca, ans, sig, reads, x, w_blk, zb)[0]
                A2 = _run_answer(ca, ans, sig, reads, x, w_blk, o[:sig])[0]
                assert cr.evaluate_sliced(list(A1) + list(A2) + o[sig:], [out_w], 1)[0] == x[i]
    GA = N1 * N2 * (2 * N3 - 1) + N1 * N3 * (2 * N2 - 1) + N1 * (2 * N2 - 1) + N2 * (2 * N1 - 1) + N3 * (2 * N1 - 1)
    meas = dict(R=len(reads), GA=ca.size(ans), GQ=cq.size(q2_w + st_w), GR=cr.size([out_w]))
    ref = dict(R=n0 // w_blk, GA=GA, GQ=cnt(N1) + cnt(N2) + cnt(N3) + sig, GR=3 * sig - 1)
    assert meas == ref, (alpha, beta, N3, w_blk, meas, ref)
    if sig <= CUBE_SCAN_MAX_SIG:
        _scan_answer(ca, ans, sig, reads, [[int(j == t) for j in range(n0)] for t in range(-1, n0)], w_blk,
                     ("cube", alpha, beta, N3))
    return meas


DEC_SMALL = list(range(1, 1101)) + [2047, 2048, 2049, 3001, 4095, 4097, 5 ** 6, 2 ** 13 + 1]
DEC_SCAN = list(range(2, 41)) + [63, 64, 65, 97, 125, 129]
PLANAR_CASES = [(2, 1, 1), (3, 1, 2), (5, 2, 2), (6, 1, 1), (7, 2, 4)]
CUBE_CASES = [(1, 1, 2, 1), (1, 1, 3, 2), (1, 2, 3, 1), (2, 1, 2, 2), (2, 2, 5, 4)]
CUBE_SCAN_MAX_SIG = 7


def small_case_test(verbose=False):
    checked = 0
    for N in DEC_SMALL:
        c = Circuit()
        k = (N - 1).bit_length()
        bits = [c.input() for _ in range(k)]
        e = build_decoder(c, bits, N)
        outs = [wv if not ng else c.NOT(wv) for (wv, ng) in e]
        assert c.size([wv for wv, _ in e]) == cnt(N), ("cnt", N)
        vals = [sum(((v >> kb) & 1) << v for v in range(N)) for kb in range(k)]
        res = c.evaluate_sliced(vals, outs, (1 << N) - 1)
        assert all(res[r] == (1 << r) for r in range(N)), ("decoder", N)
        checked += N * N
    for N in DEC_SCAN:
        c = Circuit()
        k = (N - 1).bit_length()
        bits = [c.input() for _ in range(k)]
        e = build_decoder(c, bits, N)
        outs = [wv if not ng else c.NOT(wv) for wv, ng in e]
        assert not _odc_scan(c, outs, bits, N, [], full=True), ("decoder ODC", N)
        checked += 1
    for R, lam in [(2, 1), (3, 1), (5, 1), (7, 0), (9, 0)]:
        c, i_w, z_w, q2, st = build_query_planar(R, lam)
        assert c.size(q2 + st) == cnt(R) + R
        if R <= 9:
            assert not _odc_scan(c, q2 + st, i_w, R << lam, z_w, full=True), ("planar query ODC", R, lam)
        checked += 1
    for alpha, beta, N3 in [(1, 1, 2), (1, 1, 3), (2, 1, 3), (1, 2, 3)]:
        c, i_w, z_w, q2, st, pol = build_query_cube(alpha, beta, N3)
        sig = (1 << alpha) + (1 << beta) + N3
        assert c.size(q2 + st) == cnt(1 << alpha) + cnt(1 << beta) + cnt(N3) + sig
        assert not _odc_scan(c, q2 + st, i_w, (1 << (alpha + beta)) * N3, z_w, full=True), ("cube query ODC",)
        checked += 1
    for case in PLANAR_CASES:
        simulate_planar(*case)
        checked += 1
    for case in CUBE_CASES:
        simulate_cube(*case)
        checked += 1
    return checked


# ============================================================================ native points
N_GRID = 10 ** 24


def native_points(grid_sizes=None, cap=None, w=W):
    return [point_planar(-(-N_GRID // (1 << 40)), 40, w),
            point_cube(26, 27, -(-N_GRID // (1 << 53)), w)]


def nominations():
    return []


def _pid(p):
    pr = p["params"]
    if pr["shape"] == "planar":
        return f"plainR{pr['R']}L{pr['lam']}"
    return f"plaincube{pr['alpha']}x{pr['beta']}x{pr['N3']}"


def _yukon_entrypoint():
    import json as _json, sys as _sys
    raw = _sys.stdin.read().strip()
    if not raw:
        for p in native_points():
            s = p["servers"][0]
            print(_pid(p), "n0=%.4g" % p["n0"], "W=%.4g" % (W * s["R"] + s["GA"]), "S=%.4g" % s["S"],
                  "C=%.4g" % (s["Cq"] + s["Ca"]), "L=%.4g" % (p["GQ"] + p["GR"]), "P=%.4g" % (s["S"] + s["GP"]))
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
