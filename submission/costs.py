"""Cost script: three-dimensional CGKS two-server PIR with chained subset tables (rules.md revision 6.4).

Standard library only, exact integers, deterministic. It evaluates exactly the expressions of the cost theorem in
proof.md (section 0) and lists the native points of the submission. There is NO procedure-defined count (rules §3,
§8): every quantity is an explicit integer expression of the theorem.  The query-circuit count uses the integer
function cnt(N) (gates of the range-aware one-hot decoder of proof.md §4.5), which the theorem defines by an explicit
well-founded recursion and proves exact by induction (proof.md Lemma 5); cnt() evaluates exactly that recursion.
As supplementary evidence only, small_case_test() builds the decoder and the query circuits at small parameters and
confirms their gate counts and outputs, runs an exact single-gate redundancy scan of them, and runs a full gate-level
simulation of the whole protocol (with a redundancy scan of the answer circuit including its read nodes).

Parameters: alpha >= 15, beta with 2^beta >= 2 gB + 1, gA >= 1, GA >= 2, gB >= 2.
    N1 = 2^alpha, N2 = 2^beta, N3 = GA gA, TA = 2^gA - 1,
    GB = ceil(N2 / gB), hB = N2 - (GB - 1) gB (1 <= hB <= gB), EB = (GB - 1)(2^gB - 1) + 2^hB - 1,
    lA = N1 N2, lB = N1 N3, n0 = N1 N2 N3, Sigma = N1 + N2 + N3, d(g) = 2g - 1 - [g = 1]
    per server (both identical):
      S  = GA TA lA + (EB + 1) lB
      Rj = Bj = (GA lA + (GB + 1) lB) / w,  Uj = GA lA + (GB + 1) lB
      GA_j = GA lA + (GB + 1) lB + d(gA) + d(gB) + N1 (2 N2 - 1) + N2 (2 N1 - 1) + N3 (2 N1 - 1)
      GP = lA (GA TA - gA) + lB (EB - gB + GB - 2)
      Cq = Ca = Sigma
    client:
      GQ = cnt(N1) + cnt(N2) + cnt(N3) + Sigma
      GR = 3 Sigma - 1
    errors: perfect correctness, perfect privacy.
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


# ============================================================================ the decoder dec(N) (proof.md §4.4)
def _split(N):
    k = (N - 1).bit_length()
    klo = k // 2
    U = -(-N // (1 << klo))
    Ntop = N - (U - 1) * (1 << klo)
    return k, klo, U, Ntop


def build_decoder(c, bits, N):
    """Literals e_r = [v == r] for r in [N], valid for every v in [0, N) given on bits (LSB first,
    len(bits) == ceil(log2 N)).  The construction of proof.md §4.5 (used here only for the supplementary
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


# ============================================================================ the query circuit (proof.md §4.5)
def build_query(alpha, beta, N3):
    """Query circuit.  Inputs: index i (alpha + beta + ceil(log2 N3) wires, LSB first) then coins
    z = (z1, z2, z3) (N1 + N2 + N3 wires).  Outputs: q2 = (z1 ^ e_a, z2 ^ e_b, z3 ^ e_c) and the client state
    (the wires of the one-hot literals e_a, e_b, e_c; a literal is negated only for a dimension equal to 2, and
    its fixed polarity is absorbed by the consuming reconstruction gate)."""
    N1, N2 = 1 << alpha, 1 << beta
    n0 = N1 * N2 * N3
    width = (n0 - 1).bit_length()
    c = Circuit()
    i_w = [c.input() for _ in range(width)]
    z_w = [c.input() for _ in range(N1 + N2 + N3)]
    a_bits, b_bits, c_bits = i_w[:alpha], i_w[alpha:alpha + beta], i_w[alpha + beta:]
    assert len(c_bits) == (N3 - 1).bit_length()
    e = build_decoder(c, a_bits, N1) + build_decoder(c, b_bits, N2) + build_decoder(c, c_bits, N3)
    q2 = [_lit_gate(c, XOR_T, (z_w[r], 0), e[r]) for r in range(len(e))]
    state = [wv for wv, _ in e]          # wires; the (public, fixed) polarities are returned separately
    pol = [ng for _, ng in e]
    return c, i_w, z_w, q2, state, pol


def Q(alpha, beta, N3):
    return cnt(1 << alpha) + cnt(1 << beta) + cnt(N3) + (1 << alpha) + (1 << beta) + N3


def _d(g):
    return 2 * g - 1 - (1 if g == 1 else 0)


# ============================================================================ the cost theorem (proof.md §0)
def _copyB(N2, gB):
    """Copy B's grouping: GB = ceil(N2 / gB) groups, the last of hB = N2 - (GB - 1) gB rows (1 <= hB <= gB), and
    EB = (GB - 1)(2^gB - 1) + 2^hB - 1 table entries per column (the stored K is one more)."""
    GB = -(-N2 // gB)
    hB = N2 - (GB - 1) * gB
    return GB, hB, (GB - 1) * ((1 << gB) - 1) + (1 << hB) - 1


def point(alpha, beta, gA, GA, gB, w=W):
    N1, N2 = 1 << alpha, 1 << beta
    if alpha < 15 or gA < 1 or GA < 2 or gB < 2 or N2 < 2 * gB + 1:
        raise ValueError("needs alpha >= 15, gA >= 1, GA >= 2, gB >= 2, 2^beta >= 2 gB + 1")
    N3 = GA * gA
    GB, hB, EB = _copyB(N2, gB)
    TA = (1 << gA) - 1
    lA, lB = N1 * N2, N1 * N3
    assert lA % w == 0 and lB % w == 0
    sig = N1 + N2 + N3
    reads = (GA * lA + (GB + 1) * lB) // w
    server = dict(
        S=GA * TA * lA + (EB + 1) * lB,
        R=reads,
        B=reads,
        U=GA * lA + (GB + 1) * lB,
        GA=GA * lA + (GB + 1) * lB + _d(gA) + _d(gB) + N1 * (2 * N2 - 1) + N2 * (2 * N1 - 1) + N3 * (2 * N1 - 1),
        GP=lA * (GA * TA - gA) + lB * (EB - gB + GB - 2),
        Cq=sig,
        Ca=sig,
    )
    return dict(family="cube-chained-subset-tables", params=dict(alpha=alpha, beta=beta, gA=gA, GA=GA, gB=gB),
                n0=N1 * N2 * N3, servers=[dict(server), dict(server)],
                GQ=Q(alpha, beta, N3), GR=3 * sig - 1, kc="perfect", kp="perfect")


# ============================================================================ chained-table lemma (proof.md §1.2)
def _sizes(g, G, h):
    return [g] * (G - 1) + [g if h is None else h]


def build_table_prep(cp, row_bit, g, G, ell, w_blk, with_K=False, h=None):
    """Preprocessing of one chained-table copy: rows r in [(G - 1) g + h] of ell bits (groups 0..G-2 of g rows, the
    last group of h rows, 1 <= h <= g; h = None means h = g), row_bit(r, col) a wire.
    Returns the stored bits of the copy in layout order: b = ell / w_blk regions of (G - 1) T + 2^h - 1 blocks (plus,
    with with_K, one more block per region holding piece beta of K = c_1 XOR ... XOR c_{G-1},
    c_gamma = E_{gamma-1}(T))."""
    T = (1 << g) - 1
    sz = _sizes(g, G, h)
    NE = (G - 1) * T + (1 << sz[-1]) - 1 + (1 if with_K else 0)
    b = ell // w_blk
    entry = {}
    Kw = {}
    for col in range(ell):
        for gam in range(G):
            for s in range(1, 1 << sz[gam]):
                hb = s.bit_length() - 1
                prev = s ^ (1 << hb)
                if prev == 0:
                    base_w = ZERO if gam == 0 else entry[(gam - 1, T, col)]
                else:
                    base_w = entry[(gam, prev, col)]
                entry[(gam, s, col)] = cp.gate(XOR_T, base_w, row_bit(gam * g + hb, col))
        if with_K:
            k_ = entry[(0, T, col)]
            for gam in range(1, G - 1):
                k_ = cp.gate(XOR_T, k_, entry[(gam, T, col)])
            Kw[col] = k_
    stored = [None] * (b * NE * w_blk)
    for col in range(ell):
        beta_, u = divmod(col, w_blk)
        for gam in range(G):
            for s in range(1, 1 << sz[gam]):
                stored[(beta_ * NE + gam * T + s - 1) * w_blk + u] = entry[(gam, s, col)]
        if with_K:
            stored[(beta_ * NE + NE - 1) * w_blk + u] = Kw[col]
    assert all(v is not None for v in stored)
    return stored


def build_table_answer(ca, sel_bits, g, G, ell, w_blk, region_base, read, with_K=False, h=None):
    """Answer of one chained-table copy: the ell wires of XOR_gamma E_gamma(s_gamma), which equals
    (XOR of the selected rows) XOR K; with with_K the stored K is read and XORed in, giving exactly the XOR of the
    selected rows."""
    T = (1 << g) - 1
    sz = _sizes(g, G, h)
    NE = (G - 1) * T + (1 << sz[-1]) - 1 + (1 if with_K else 0)
    b = ell // w_blk
    sel = [sel_bits[gam * g:gam * g + sz[gam]] for gam in range(G)]
    assert len(sel_bits) == sum(sz)
    s0 = sel[0]
    if g == 1:
        t_off, mask_lit = [], (s0[0], 0)
    else:
        t_off = [ca.NOT(s0[0])]
        bj = (s0[0], 1)
        for j in range(1, g):
            t_off.append(_lit_gate(ca, XOR_T, (s0[j], 0), bj))
            bj = (_lit_gate(ca, AND_T, bj, (s0[j], 1)), 0)
        mask_lit = (bj[0], 1)
    acc = []
    for beta_ in range(b):
        blk0 = read(region_base + beta_ * NE + 0, t_off)
        terms = [[_lit_gate(ca, AND_T, (v, 0), mask_lit) for v in blk0]]
        for gam in range(1, G):
            terms.append(read(region_base + beta_ * NE + gam * T - 1, sel[gam]))
        if with_K:
            terms.append(read(region_base + beta_ * NE + NE - 1, []))
        cur = terms[0]
        for tm in terms[1:]:
            cur = [ca.gate(XOR_T, p, q) for p, q in zip(cur, tm)]
        acc += cur
    return acc


def _inner(ca, sel, vec):
    """XOR_k (sel_k AND vec_k): len(sel) AND gates and len(sel) - 1 XOR gates."""
    cur = ca.gate(AND_T, sel[0], vec[0])
    for s_, v_ in zip(sel[1:], vec[1:]):
        cur = ca.gate(XOR_T, cur, ca.gate(AND_T, s_, v_))
    return cur


def simulate_protocol(alpha, beta, gA, GA, gB, w_blk, n_db=3):
    """End-to-end gate-level simulation of the cube scheme at small parameters, block width w_blk in place of
    w = 32768 (the circuits are the same with w replaced by w_blk).  Checks the output equals x_i for every
    index, several databases and coin strings, and re-measures every closed form of point()."""
    import random
    rnd = random.Random(99991 * alpha + 9973 * beta + 997 * gA + 97 * GA + gB)
    N1, N2 = 1 << alpha, 1 << beta
    N3 = GA * gA
    GB, hB, EB = _copyB(N2, gB)
    tau = (gB, hB)
    TA = (1 << gA) - 1
    lA, lB = N1 * N2, N1 * N3
    n0 = N1 * N2 * N3
    sig = N1 + N2 + N3
    assert lA % w_blk == 0 and lB % w_blk == 0
    X = lambda a, b_, c_: a + N1 * b_ + N1 * N2 * c_

    cp = Circuit()
    xw = [cp.input() for _ in range(n0)]
    # copy A: rows c, row bit col = a + N1 b;  copy B: rows b, row bit col = a + N1 c
    storedA = build_table_prep(cp, lambda r, col: xw[col + lA * r], gA, GA, lA, w_blk)
    storedB = build_table_prep(cp, lambda r, col: xw[X(col % N1, r, col // N1)], gB, GB, lB, w_blk, with_K=True, h=hB)
    stored = storedA + storedB
    S_meas, GP_meas = len(stored), cp.size(stored)
    blocksA = len(storedA) // w_blk

    ca = Circuit()
    qw = [ca.input() for _ in range(sig)]
    S1, S2, S3 = qw[:N1], qw[N1:N1 + N2], qw[N1 + N2:]
    reads = []
    def read(base, off):
        outs = [ca.input() for _ in range(w_blk)]
        reads.append((base, off, outs))
        return outs
    Tv = build_table_answer(ca, S3, gA, GA, lA, w_blk, 0, read)            # T[a + N1 b]
    Vv = build_table_answer(ca, S2, gB, GB, lB, w_blk, blocksA, read, with_K=True, h=hB)  # V[a + N1 c]
    y = [_inner(ca, S2, [Tv[a + N1 * b_] for b_ in range(N2)]) for a in range(N1)]
    z = [_inner(ca, S1, [Tv[a + N1 * b_] for a in range(N1)]) for b_ in range(N2)]
    u = [_inner(ca, S1, [Vv[a + N1 * c_] for a in range(N1)]) for c_ in range(N3)]
    ans = y + z + u
    GA_meas = ca.size(ans + [o for _, off, _ in reads for o in off])
    R_meas = len(reads)

    cq, i_w, z_w, q2_w, st_w, pol = build_query(alpha, beta, N3)
    GQ_meas = cq.size(q2_w + st_w)
    cr = Circuit()
    a1 = [cr.input() for _ in range(sig)]
    a2 = [cr.input() for _ in range(sig)]
    ew = [cr.input() for _ in range(sig)]
    h = [_lit_gate(cr, AND_T, (e_, ng), (cr.gate(XOR_T, p, q), 0)) for e_, ng, p, q in zip(ew, pol, a1, a2)]
    out_w = h[0]
    for hv in h[1:]:
        out_w = cr.gate(XOR_T, out_w, hv)
    GR_meas = cr.size([out_w])

    def eval1(circ, inputs, outs):
        return circ.evaluate_sliced(inputs, outs, 1)
    nblocks = len(stored) // w_blk
    read_of = {}
    for ridx, (base, off, outs) in enumerate(reads):
        for k_, o in enumerate(outs):
            read_of[o] = (ridx, k_)

    def answer(q, DS):
        val = {ZERO: 0, ONE: 1}
        addr = {}
        distinct = set()
        for uu, nd in enumerate(ca.nodes):
            if nd[0] == "in":
                if uu < sig:
                    val[uu] = q[uu]
                else:
                    ridx, k_ = read_of[uu]
                    if ridx not in addr:
                        base, off, _ = reads[ridx]
                        addr[ridx] = base + sum(val[o] << kk for kk, o in enumerate(off))
                        assert 0 <= addr[ridx] < nblocks
                        distinct.add(addr[ridx])
                    val[uu] = DS[addr[ridx] * w_blk + k_]
            elif nd[0] == "g":
                val[uu] = (nd[1] >> (2 * val[nd[2]] + val[nd[3]])) & 1
            else:
                val[uu] = 1 - val[nd[1]]
        return [val[o] for o in ans], len(distinct)

    max_distinct = 0
    for _ in range(n_db):
        x = [rnd.randrange(2) for _ in range(n0)]
        DS = eval1(cp, x, stored)
        for i in range(n0):
            for _z in range(2):
                zv = rnd.randrange(1 << sig)
                ib = [(i >> k) & 1 for k in range(len(i_w))]
                zb = [(zv >> k) & 1 for k in range(sig)]
                o = eval1(cq, ib + zb, q2_w + st_w)
                q2, st = o[:sig], o[sig:]
                A1, d1 = answer(zb, DS)
                A2, d2 = answer(q2, DS)
                max_distinct = max(max_distinct, d1, d2)
                assert eval1(cr, A1 + A2 + st, [out_w])[0] == x[i], ("wrong output", alpha, beta, gA, GA, tau, i)
    # single-gate redundancy scan of the answer circuit with its read nodes: every gate is tried as 0, 1, or any
    # existing non-descendant wire (plain or negated; plain only for NOT gates); a replacement that leaves the
    # answer unchanged on every query and every tested database would be a removable gate.
    if sig <= ANS_SCAN_MAX_SIG:
        # for a fixed query the answer, and every wire, is a linear function of the database (the selectors are
        # constants then), so the zero database and the n0 unit-vector databases decide equality exactly
        # (12 random databases are tried first only because they reject non-removable candidates quickly)
        n_rand = 12
        xs = [[rnd.randrange(2) for _ in range(n0)] for _ in range(n_rand)] + \
             [[int(j == t) for j in range(n0)] for t in range(-1, n0)]
        DSs = [eval1(cp, xx, stored) for xx in xs]
        qs = [[(qq >> k_) & 1 for k_ in range(sig)] for qq in range(1 << sig)]
        def run_ans(q, DS, ov=None):
            val = {ZERO: 0, ONE: 1}
            addr = {}
            for uu, nd in enumerate(ca.nodes):
                if ov is not None and uu == ov[0]:
                    val[uu] = ov[1]; continue
                if nd[0] == "in":
                    if uu < sig:
                        val[uu] = q[uu]
                    else:
                        ridx, k_ = read_of[uu]
                        if ridx not in addr:
                            base, off, _ = reads[ridx]
                            addr[ridx] = base + sum(val[o] << kk for kk, o in enumerate(off))
                        if not (0 <= addr[ridx] < nblocks):
                            return None, None
                        val[uu] = DS[addr[ridx] * w_blk + k_]
                elif nd[0] == "g":
                    val[uu] = (nd[1] >> (2 * val[nd[2]] + val[nd[3]])) & 1
                else:
                    val[uu] = 1 - val[nd[1]]
            return tuple(val[o] for o in ans), val
        pairs = [(qi, di) for qi in range(len(qs)) for di in range(n_rand)]
        rnd.shuffle(pairs)   # order only affects how fast a non-removable candidate is rejected
        pairs2 = [(qi, di) for qi in range(len(qs)) for di in range(n_rand, len(DSs))]
        rnd.shuffle(pairs2)
        pairs += pairs2
        base_cache = {}

        def base_runs_iter():
            for qi, di in pairs:
                if (qi, di) not in base_cache:
                    base_cache[(qi, di)] = run_ans(qs[qi], DSs[di])
                yield qs[qi], DSs[di], base_cache[(qi, di)]
        cons = {uu: [] for uu in range(len(ca.nodes))}
        for uu, nd in enumerate(ca.nodes):
            if nd[0] == "g":
                for x_ in nd[2:]:
                    if x_ >= 0: cons[x_].append(uu)
            elif nd[0] == "not" and nd[1] >= 0:
                cons[nd[1]].append(uu)
            elif nd[0] == "in" and uu in read_of:
                for o in reads[read_of[uu][0]][1]:
                    if o >= 0: cons[o].append(uu)
        live = set(ans + [o for _, off, _ in reads for o in off])
        stack_ = list(live)
        while stack_:
            uu = stack_.pop()
            nd = ca.nodes[uu]
            kids = list(nd[2:]) if nd[0] == "g" else ([nd[1]] if nd[0] == "not" else [])
            if nd[0] == "in" and uu in read_of:
                kids = [o for o in reads[read_of[uu][0]][1]]
            for x_ in kids:
                if x_ >= 0 and x_ not in live:
                    live.add(x_); stack_.append(x_)
        for g_ in sorted(uu for uu in live if ca.nodes[uu][0] in ("g", "not")):
            desc, st_ = set(), list(cons[g_])
            while st_:
                x_ = st_.pop()
                if x_ not in desc:
                    desc.add(x_); st_ += cons[x_]
            cands = [("c", 0), ("c", 1)]
            for x_ in range(len(ca.nodes)):
                if x_ != g_ and x_ not in desc:
                    cands.append(("w", x_))
                    if ca.nodes[g_][0] != "not":
                        cands.append(("n", x_))
            for kind, x_ in cands:
                same = True
                for q, DS, (outb, vb) in base_runs_iter():
                    rv = x_ if kind == "c" else (vb[x_] if kind == "w" else 1 - vb[x_])
                    r_, _ = run_ans(q, DS, (g_, rv))
                    if r_ != outb:
                        same = False; break
                if same:
                    raise AssertionError(("answer-circuit gate removable", alpha, beta, gA, GA, tau, g_, kind, x_))
    # selectors all equal to 1 attain all-distinct reads
    ones = [1] * sig
    _, dmax = answer(ones, [0] * len(stored))
    assert dmax == R_meas
    ref = dict(S=GA * TA * lA + (EB + 1) * lB, R=(GA * lA + (GB + 1) * lB) // w_blk,
               GA=GA * lA + (GB + 1) * lB + _d(gA) + _d(gB) + N1 * (2 * N2 - 1) + N2 * (2 * N1 - 1)
               + N3 * (2 * N1 - 1),
               GP=lA * (GA * TA - gA) + lB * (EB - gB + GB - 2), GQ=Q(alpha, beta, N3), GR=3 * sig - 1)
    meas = dict(S=S_meas, R=R_meas, GA=GA_meas, GP=GP_meas, GQ=GQ_meas, GR=GR_meas)
    assert meas == ref, (alpha, beta, gA, GA, tau, w_blk, meas, ref)
    assert max_distinct <= R_meas
    return meas


DEC_SMALL = list(range(1, 1101)) + [2047, 2048, 2049, 3001, 4095, 4097, 5 ** 6, 2 ** 13 + 1]
DEC_SCAN = list(range(2, 41)) + [63, 64, 65, 97, 125, 129]
# (alpha, beta, gA, GA, tau, w_blk)
ANS_SCAN_MAX_SIG = 14
# (alpha, beta, gA, GA, gB, w_blk)
PROTO_CASES = [(1, 3, 1, 2, 2, 1), (1, 3, 1, 3, 2, 1), (1, 3, 2, 2, 2, 2), (2, 3, 1, 3, 2, 2), (1, 3, 3, 2, 2, 1),
               (2, 3, 1, 2, 2, 4), (1, 3, 1, 2, 3, 1), (1, 3, 2, 2, 3, 2), (1, 4, 2, 2, 4, 2), (2, 3, 3, 3, 2, 2),
               (1, 4, 1, 2, 3, 2), (1, 4, 2, 2, 5, 1), (1, 4, 3, 2, 3, 2)]
# (g, G, with_K) for the exact preprocessing redundancy check
PREP_CASES = [(g, G, False, None) for g in range(1, 6) for G in range(2, 7)] + \
             [(g, G, True, h) for g in range(2, 6) for G in range(3, 9) for h in range(1, g + 1)]


def prep_linear_check(g, G, with_K, h=None):
    """Exact no-padding check of the preprocessing of one column of a chained-table copy (with_K: groups of g >= 2,
    G >= 3).  Every preprocessing gate is an XOR, so every wire is a linear form in the G g database rows (a bit
    mask).  A gate is removable (rules section 5 kind 3) iff its form is constant or equals the form, or its
    complement, of another wire other than its descendants; since all forms are linear (no complements of a
    linear form are linear) it suffices that every gate form is non-zero, differs from every row, and all gate
    forms are pairwise distinct."""
    cp = Circuit()
    hh = g if h is None else h
    rows = [cp.input() for _ in range((G - 1) * g + hh)]
    stored = build_table_prep(cp, lambda r, col: rows[r], g, G, 1, 1, with_K, h)
    form = {ZERO: 0}
    for k_, r in enumerate(rows):
        form[r] = 1 << k_
    gates = []
    for uu, nd in enumerate(cp.nodes):
        if nd[0] == "g":
            assert nd[1] == XOR_T
            form[uu] = form[nd[2]] ^ form[nd[3]]
            gates.append(uu)
    fs = [form[uu] for uu in gates]
    assert all(f != 0 and (f & (f - 1)) != 0 for f in fs), ("prep gate constant or equal to a row", g, G, with_K)
    assert len(set(fs)) == len(fs), ("two prep gates equal", g, G, with_K)
    assert len(gates) == (G - 1) * ((1 << g) - 1) + (1 << hh) - 1 - g + (G - 2 if with_K else 0)
    assert set(stored) <= set(gates) | {rows[k_] for k_ in range(g)}
    assert len(set(gates) - set(stored)) == (G - 3 if with_K else 0)   # the unstored partial sums of K
    return len(gates)
QUERY_SCAN = [(1, 1, 2), (1, 1, 3), (2, 1, 3), (1, 2, 5), (2, 2, 3), (1, 1, 6), (2, 1, 5)]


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
        for r in range(N):
            assert res[r] == (1 << r), ("decoder", N, r)
        checked += N * N
    for N in DEC_SCAN:
        c = Circuit()
        k = (N - 1).bit_length()
        bits = [c.input() for _ in range(k)]
        e = build_decoder(c, bits, N)
        outs = [wv if not ng else c.NOT(wv) for wv, ng in e]
        assert not _odc_scan(c, outs, bits, N, [], full=True), ("decoder ODC", N)
        checked += 1
    for alpha, beta, N3 in QUERY_SCAN:
        c, i_w, z_w, q2, st, pol = build_query(alpha, beta, N3)
        assert c.size(q2 + st) == Q(alpha, beta, N3)
        n0 = (1 << (alpha + beta)) * N3
        sig = (1 << alpha) + (1 << beta) + N3
        for i in range(n0):
            ib = [(i >> kk) & 1 for kk in range(len(i_w))]
            zb = [0] * sig
            o = c.evaluate_sliced(ib + zb, q2 + st, 1)
            a, b_, c_ = i & ((1 << alpha) - 1), (i >> alpha) & ((1 << beta) - 1), i >> (alpha + beta)
            want = [int(r == a) for r in range(1 << alpha)] + [int(r == b_) for r in range(1 << beta)] + \
                   [int(r == c_) for r in range(N3)]
            assert o[:sig] == want and [v ^ p for v, p in zip(o[sig:], pol)] == want
            checked += 2 * sig
        if sig <= 11:
            assert not _odc_scan(c, q2 + st, i_w, n0, z_w, full=True), ("query ODC", alpha, beta, N3)
    for case in PREP_CASES:
        checked += prep_linear_check(*case)
    for case in PROTO_CASES:
        simulate_protocol(*case)
        checked += 1
    return checked


# ============================================================================ native points
N_GRID = 10 ** 24
ALPHA, BETA = 26, 27


def _GA_for(gA, alpha=ALPHA, beta=BETA, n=N_GRID):
    """Fewest groups along the third axis covering n bits: N3 = GA gA >= n / 2^(alpha + beta)."""
    return -(-n // ((gA << (alpha + beta))))


# (alpha, beta, gA, GA, gB)
PARAMS = [(ALPHA, BETA, gA, _GA_for(gA), gB) for gA, gB in [
    (12, 13), (12, 12), (11, 12), (11, 11), (11, 10), (9, 9), (7, 7), (7, 6), (6, 6), (5, 6), (5, 5), (3, 3)]]


def native_points(grid_sizes=None, cap=None, w=W):
    return [point(*pr, w=w) for pr in PARAMS]


def nominations():
    return []


def _pid(p):
    pr = p["params"]
    return f"a{pr['alpha']}b{pr['beta']}gA{pr['gA']}GA{pr['GA']}gB{pr['gB']}"


# --- Yukon llm-verifier Docker initial_runs entrypoint (stdin JSON -> stdout JSON) ---
def _yukon_entrypoint():
    import json as _json, sys as _sys
    raw = _sys.stdin.read().strip()
    if not raw:
        for p in native_points():
            s = p["servers"][0]
            Wv = W * s["R"] + s["GA"]
            print(_pid(p), "n0=%.4g" % p["n0"], "W=%.4g" % Wv, "S=%.4g" % s["S"],
                  "C=%.4g" % (s["Cq"] + s["Ca"]), "L=%.4g" % (p["GQ"] + p["GR"]),
                  "P=%.4g" % (s["S"] + s["GP"]))
        return
    req = _json.loads(raw)
    mode = req.get("mode")
    if mode == "small_case_test":
        checked = small_case_test()
        print(_json.dumps({"mode": "small_case_test", "passed": True, "checked": checked}))
    elif mode == "size":
        k = int(req["k"])
        out = []
        for p in native_points():
            s1, s2 = p["servers"][0], p["servers"][1]
            out.append({
                "id": _pid(p),
                "n0": str(p["n0"]),
                "s1": [str(s1[f]) for f in ("S", "R", "B", "U", "GA", "GP", "Cq", "Ca")],
                "s2": [str(s2[f]) for f in ("S", "R", "B", "U", "GA", "GP", "Cq", "Ca")],
                "gq": str(p["GQ"]), "gr": str(p["GR"]),
                "kc": "p" if p["kc"] == "perfect" else str(p["kc"]),
                "kp": "p" if p["kp"] == "perfect" else str(p["kp"]),
            })
        print(_json.dumps({"mode": "size", "k": k, "count": len(out), "pts": out,
                           "nominations": nominations()}))
    else:
        raise ValueError(f"unknown mode: {mode}")


if __name__ == "__main__":
    _yukon_entrypoint()
