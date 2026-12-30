"""Cost script: chained subset-table two-server PIR (rules.md revision 6.4).

Standard library only, exact integers, deterministic. It evaluates exactly the expressions of the cost theorem in
proof.md (section 0) and lists the native points of the submission. There is NO procedure-defined count (rules §3,
§8): every quantity is an explicit integer expression of the theorem.  The query-circuit count uses the integer
function cnt(N) (gates of the range-aware one-hot decoder of proof.md §4.4), which the theorem defines by an explicit
well-founded recursion and proves exact by induction (proof.md Lemma 4); cnt() below evaluates exactly that
recursion, just as V(m, r) or Z(m, D) would be evaluated as sums.  As supplementary evidence only, small_case_test()
also builds the decoder with build_decoder() and confirms its gate count equals cnt(N) for every N <= 1100 and a set
of larger N, with an exhaustive functional check and an exact single-gate redundancy scan (checkers/odc_scan.py
semantics, re-implemented here in a self-contained form) of every built query circuit at small parameters, and a
full gate-level simulation of the protocol.

Parameters: g >= 1 (rows per group), G >= 2 (groups), lam >= 15 (entry length ell = 2^lam bits, b = ell / w blocks).
    R  = G g rows of ell bits,  n0 = R ell = G g 2^lam
    per server (both identical):
      S  = G (2^g - 1) ell
      Rj = Bj = G b,  Uj = G ell
      GA = G ell + (2g - 1) - [g = 1]
      GP = ell (G (2^g - 1) - g)
      Cq = R,  Ca = ell
    client:
      GQ = cnt(R) + R
      GR = 4 ell - 3
    errors: perfect correctness, perfect privacy.
"""
from math import comb  # noqa: F401  (kept for parity with the starter's interface)

W = 32768
LAM_MIN = 15               # ell = 2^lam must be a whole number of 4 KiB blocks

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
    len(bits) == ceil(log2 N)).  The construction of proof.md §4.4 (used here only for the supplementary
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
    """The theorem's integer expression cnt(N) (proof.md §0, Lemma 4): cnt(1) = cnt(2) = 0, cnt(3) = 1, and for N >= 4
    cnt(N) = cnt(2^klo) + cnt(U) + N - [Ntop == 1], k = ceil(log2 N), klo = floor(k/2), U = ceil(N / 2^klo),
    Ntop = N - (U - 1) 2^klo.  Both arguments are < N, so the recursion is well founded."""
    if N in _CNT:
        return _CNT[N]
    k, klo, U, Ntop = _split(N)
    v = cnt(1 << klo) + cnt(U) + N - (1 if Ntop == 1 else 0)
    _CNT[N] = v
    return v


# ============================================================================ the query circuit (proof.md §4.4)
def build_query(g, G, lam):
    """Query circuit.  Inputs: index i (ceil(log2 n0) wires, LSB first) then coins z (R wires).
    Outputs: q2 (R wires; q1 = z is wiring) and the client state c = i mod 2^lam (lam wires, wiring)."""
    R = G * g
    n0 = R << lam
    width = (n0 - 1).bit_length()
    c = Circuit()
    i_w = [c.input() for _ in range(width)]
    z_w = [c.input() for _ in range(R)]
    rho = i_w[lam:]
    assert len(rho) == (R - 1).bit_length()
    e = build_decoder(c, rho, R)
    q2 = [_lit_gate(c, XOR_T, (z_w[r], 0), e[r]) for r in range(R)]
    state = i_w[:lam]
    return c, i_w, z_w, q2, state


def Q(g, G, lam):
    R = G * g
    return cnt(R) + R


# ============================================================================ the cost theorem (proof.md §0)
def point(g, G, lam, w=W):
    if g < 1 or G < 2 or lam < LAM_MIN:
        raise ValueError("needs g >= 1, G >= 2, lam >= 15")
    ell = 1 << lam
    b = ell // w
    R = G * g
    server = dict(
        S=G * ((1 << g) - 1) * ell,
        R=G * b,
        B=G * b,
        U=G * ell,
        GA=G * ell + (2 * g - 1) - (1 if g == 1 else 0),
        GP=ell * (G * ((1 << g) - 1) - g),
        Cq=R,
        Ca=ell,
    )
    return dict(family="chained-subset-tables", params=dict(g=g, G=G, lam=lam),
                n0=R * ell, servers=[dict(server), dict(server)],
                GQ=Q(g, G, lam), GR=4 * ell - 3, kc="perfect", kp="perfect")


# ============================================================================ small-case verification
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


def simulate_protocol(g, G, lam, w_blk, trials_z=None):
    """End-to-end gate-level simulation of the whole scheme at small parameters with block width w_blk
    (the theorem uses w = 32768; the circuits are the same with w replaced by w_blk).  Builds the
    preprocessing circuit, the answer circuit (read nodes modelled explicitly: an address is a constant base
    plus the unsigned value of its offset wires), the query circuit and the reconstruction circuit; checks
    the client's output equals x_i for every index i, several databases and coin strings; and checks every
    cost quantity against the closed forms of point() (with w -> w_blk)."""
    import random
    rnd = random.Random(1000003 * g + 7919 * G + lam)
    ell = 1 << lam
    assert ell % w_blk == 0
    b = ell // w_blk
    R = G * g
    n0 = R * ell
    T = (1 << g) - 1
    NE = G * T                                       # entries (blocks) per block column

    # ---- preprocessing circuit: inputs x (n0 wires); outputs the stored bits in layout order
    cp = Circuit()
    xw = [cp.input() for _ in range(n0)]
    def xrow(r, col):
        return xw[r * ell + col]
    entry = {}                                       # (gamma, s, col) -> wire
    for col in range(ell):
        for gam in range(G):
            for s in range(1, 1 << g):
                hb = s.bit_length() - 1
                prev = s ^ (1 << hb)
                if prev == 0:
                    base_w = ZERO if gam == 0 else entry[(gam - 1, T, col)]
                else:
                    base_w = entry[(gam, prev, col)]
                entry[(gam, s, col)] = cp.gate(XOR_T, base_w, xrow(gam * g + hb, col))
    stored = [None] * (b * NE * w_blk)
    def pos(gam, s):                                 # position of E_gamma(s), s >= 1 (or s = 0, gamma >= 1)
        return gam * T + s - 1
    for col in range(ell):
        beta, u = divmod(col, w_blk)
        for gam in range(G):
            for s in range(1, 1 << g):
                stored[(beta * NE + pos(gam, s)) * w_blk + u] = entry[(gam, s, col)]
    assert all(v is not None for v in stored)
    S_meas = len(stored)
    GP_meas = cp.size(stored)

    # ---- answer circuit (one server; both are identical).  Inputs: q (R wires) and the read outputs.
    ca = Circuit()
    qw = [ca.input() for _ in range(R)]
    reads = []                                       # (const base, [offset wires], [w_blk output wires])
    def read(base, off):
        outs = [ca.input() for _ in range(w_blk)]
        reads.append((base, off, outs))
        return outs
    sel = [qw[gam * g:(gam + 1) * g] for gam in range(G)]
    # group 0: t = (s_0 - 1) mod 2^g and mask = [s_0 != 0]   (g = 1: constant address, mask = s_0)
    s0 = sel[0]
    if g == 1:
        t_off, mask_w = [], s0[0]
    else:
        t_off = [ca.NOT(s0[0])]                       # t_0 = NOT s_0 (feeds a read address)
        bj = (s0[0], 1)                              # literal b_1 = NOT s_0 (absorbed)
        for j in range(1, g):
            t_off.append(_lit_gate(ca, XOR_T, (s0[j], 0), bj))          # t_j = s_j XOR b_j
            bj = (_lit_gate(ca, AND_T, bj, (s0[j], 1)), 0)              # b_{j+1} = b_j AND NOT s_j
        mask_lit = (bj[0], 1)                         # [s_0 != 0] = NOT b_g (absorbed into the AND)
    acc = []
    for beta in range(b):
        blk0 = read(beta * NE + 0, t_off)
        if g == 1:
            terms = [[ca.gate(AND_T, v, mask_w) for v in blk0]]
        else:
            terms = [[_lit_gate(ca, AND_T, (v, 0), mask_lit) for v in blk0]]
        for gam in range(1, G):
            terms.append(read(beta * NE + gam * T - 1, sel[gam]))
        cur = terms[0]
        for tm in terms[1:]:
            cur = [ca.gate(XOR_T, p, q) for p, q in zip(cur, tm)]
        acc += cur
    ans = acc                                        # ell answer wires
    # gates feeding a read address are part of the answer circuit too (a read node consumes its offset wires)
    GA_meas = ca.size(ans + [o for _, off, _ in reads for o in off])
    R_meas = len(reads)

    # ---- query and reconstruction circuits
    cq, i_w, z_w, q2_w, st_w = build_query(g, G, lam)
    cr = Circuit()
    a1 = [cr.input() for _ in range(ell)]
    a2 = [cr.input() for _ in range(ell)]
    cw = [cr.input() for _ in range(lam)]
    d = [cr.gate(XOR_T, p, q) for p, q in zip(a1, a2)]
    items = [[v] for v in d]
    level = 0
    while len(items) > 1:
        nxt = []
        for a in range(0, len(items) - 1, 2):
            u, v = items[a][0], items[a + 1][0]
            nxt.append([cr.gate(XOR_T, u, cr.gate(AND_T, cw[level], cr.gate(XOR_T, u, v)))])
        if len(items) % 2:
            nxt.append(items[-1])
        items, level = nxt, level + 1
    out_w = items[0][0]
    GR_meas = cr.size([out_w])
    GQ_meas = cq.size(q2_w + st_w)

    # ---- run the protocol
    def eval1(circ, inputs, outs):
        return circ.evaluate_sliced(inputs, outs, 1)

    nblocks = len(stored) // w_blk
    max_distinct = 0
    for trial in range(3):
        x = [rnd.randrange(2) for _ in range(n0)]
        DS = eval1(cp, x, stored)
        def answer(q):
            vals = list(q)
            distinct = set()
            for base, off, outs in reads:
                offv = sum(eval1(ca, vals + [0] * (len(ca.inputs) - len(vals)), [o])[0] << k
                           for k, o in enumerate(off)) if off else 0
                # the offset wires depend only on q, so evaluate them on q alone (read outputs unused)
                addr = base + offv
                assert 0 <= addr < nblocks, ("address out of range", addr)
                distinct.add(addr)
                vals += DS[addr * w_blk:(addr + 1) * w_blk]
            return eval1(ca, vals, ans), len(distinct)
        for i in range(n0):
            zs = trials_z if trials_z is not None else [rnd.randrange(1 << R) for _ in range(2)]
            for z in zs:
                ib = [(i >> k) & 1 for k in range(len(i_w))]
                zb = [(z >> k) & 1 for k in range(R)]
                outq = eval1(cq, ib + zb, q2_w + st_w)
                q2, st = outq[:R], outq[R:]
                A1, d1 = answer(zb)
                A2, d2 = answer(q2)
                max_distinct = max(max_distinct, d1, d2)
                o = eval1(cr, A1 + A2 + st, [out_w])[0]
                assert o == x[i], ("wrong output", g, G, lam, i, z)
    # ---- single-gate redundancy scan of the answer circuit (read nodes included): every gate is tried as
    # 0, 1, or any existing non-descendant wire (plain or negated); the scan fails if some replacement leaves
    # the answer unchanged for every query q in {0,1}^R and every one of several random structures.
    if R <= 8:
        read_of = {}
        for ridx, (base, off, outs) in enumerate(reads):
            for k_, o in enumerate(outs):
                read_of[o] = (ridx, k_)
        nq = len(qw)
        if n0 <= 8:
            xs = [[(xv >> k_) & 1 for k_ in range(n0)] for xv in range(1 << n0)]
        else:
            xs = [[rnd.randrange(2) for _ in range(n0)] for _ in range(24)]
        DSs = [eval1(cp, xx, stored) for xx in xs]
        def run_ans(q, DS, ov=None):
            val = {ZERO: 0, ONE: 1}
            addr_cache = {}
            for u, nd in enumerate(ca.nodes):
                if ov is not None and u == ov[0]:
                    val[u] = ov[1](val); continue
                if nd[0] == "in":
                    if u < nq:
                        val[u] = q[u]
                    else:
                        ridx, k_ = read_of[u]
                        if ridx not in addr_cache:
                            base, off, _ = reads[ridx]
                            addr_cache[ridx] = base + sum(val[o] << kk for kk, o in enumerate(off))
                        a_ = addr_cache[ridx]
                        if not (0 <= a_ < nblocks):
                            return None
                        val[u] = DS[a_ * w_blk + k_]
                elif nd[0] == "g":
                    val[u] = (nd[1] >> (2 * val[nd[2]] + val[nd[3]])) & 1
                else:
                    val[u] = 1 - val[nd[1]]
            return tuple(val[o] for o in ans), val
        qs = [[(qq >> k_) & 1 for k_ in range(R)] for qq in range(1 << R)]
        bases = {}
        for qi, q in enumerate(qs):
            for di, DS in enumerate(DSs):
                bases[(qi, di)] = run_ans(q, DS)
        gl = [u for u, nd in enumerate(ca.nodes) if nd[0] in ("g", "not")]
        reach_outs = ans + [o for _, off, _ in reads for o in off]
        cons = {u: [] for u in range(len(ca.nodes))}
        for u, nd in enumerate(ca.nodes):
            if nd[0] == "g":
                for x in nd[2:]:
                    if x >= 0: cons[x].append(u)
            elif nd[0] == "not" and nd[1] >= 0:
                cons[nd[1]].append(u)
            elif nd[0] == "in" and u in read_of:          # a read output depends on its offset wires
                for o in reads[read_of[u][0]][1]:
                    if o >= 0: cons[o].append(u)
        for g_ in gl:
            desc, st_ = set(), list(cons[g_])
            while st_:
                x = st_.pop()
                if x not in desc:
                    desc.add(x); st_ += cons[x]
            cands = [lambda v: 0, lambda v: 1]
            for x in range(len(ca.nodes)):
                if x == g_ or x in desc:
                    continue
                cands.append(lambda v, x=x: v.get(x, 0))
                if ca.nodes[g_][0] != "not":            # a NOT gate replaced by a negated wire saves nothing
                    cands.append(lambda v, x=x: 1 - v.get(x, 0))
            for fn in cands:
                same = True
                for (qi, di), (outb, vb) in bases.items():
                    def fn2(v, fn=fn, vb=vb):
                        return fn(vb)
                    r_ = run_ans(qs[qi], DSs[di], (g_, fn2))
                    if r_ is None or r_[0] != outb:
                        same = False; break
                if same:
                    raise AssertionError(("answer-circuit gate removable", g, G, lam, g_, ca.nodes[g_], cands.index(fn), ca.nodes[:12]))
    # all-ones selectors attain G b distinct blocks
    pt = point(g, G, lam, w=w_blk) if lam >= LAM_MIN else None
    ref = dict(S=G * T * ell, R=G * b, GA=G * ell + (2 * g - 1) - (1 if g == 1 else 0),
               GP=ell * (G * T - g), GQ=Q(g, G, lam), GR=4 * ell - 3)
    meas = dict(S=S_meas, R=R_meas, GA=GA_meas, GP=GP_meas, GQ=GQ_meas, GR=GR_meas)
    assert meas == ref, (g, G, lam, w_blk, meas, ref)
    assert max_distinct <= G * b
    return meas


DEC_SMALL = list(range(1, 1101)) + [2047, 2048, 2049, 3001, 4095, 4097, 5 ** 6, 2 ** 13 + 1]
DEC_SCAN = list(range(2, 41)) + [63, 64, 65, 97, 125, 129]
PROTO_CASES = [(1, 2, 1, 1), (1, 3, 2, 2), (1, 5, 1, 1), (2, 2, 1, 1), (2, 3, 2, 2), (2, 5, 1, 1),
               (3, 2, 1, 1), (3, 3, 2, 1), (4, 2, 1, 1), (4, 3, 1, 1), (5, 2, 1, 1)]
QUERY_SCAN = [(1, 2, 1), (1, 3, 1), (1, 5, 1), (1, 7, 1), (2, 2, 1), (2, 3, 1), (3, 2, 1), (3, 3, 1),
              (4, 2, 1), (5, 2, 1), (1, 9, 0), (3, 5, 0), (13, 2, 0)]


def small_case_test(verbose=False):
    checked = 0
    # 1. decoder: built size == cnt(N), and exhaustive functional check on [0, N)
    for N in DEC_SMALL:
        c = Circuit()
        k = (N - 1).bit_length()
        bits = [c.input() for _ in range(k)]
        e = build_decoder(c, bits, N)
        outs = []
        for (wv, ng) in e:
            outs.append(wv if not ng else c.NOT(wv))
        gates = c.size([wv for wv, _ in e])
        assert gates == cnt(N), ("cnt", N, gates, cnt(N))
        vals = [sum(((v >> kb) & 1) << v for v in range(N)) for kb in range(k)]
        res = c.evaluate_sliced(vals, outs, (1 << N) - 1)
        for r in range(N):
            assert res[r] == (1 << r), ("decoder", N, r)
        checked += N * N
    # 2. ODC scan of the decoder followed by the XOR with coins (that is, the query circuit's gates)
    for N in DEC_SCAN:
        c = Circuit()
        k = (N - 1).bit_length()
        bits = [c.input() for _ in range(k)]
        e = build_decoder(c, bits, N)
        z = [c.input() for _ in range(N)] if N <= 8 else []
        if z:
            outs = [_lit_gate(c, XOR_T, (z[r], 0), e[r]) for r in range(N)]
        else:
            outs = [wv if not ng else c.NOT(wv) for wv, ng in e]
        f = _odc_scan(c, outs, bits, N, z, full=True)
        assert not f, ("decoder ODC", N, f)
        checked += 1
    # 3. full query circuits: size == Q, exhaustive functional check, ODC scan over all (i, z) for small R
    for g, G, lam in QUERY_SCAN:
        c, i_w, z_w, q2, st = build_query(g, G, lam)
        R = G * g
        assert c.size(q2 + st) == Q(g, G, lam)
        n0 = R << lam
        for i in range(n0):
            for z in (0, (1 << R) - 1, 0x5A5A5A5A & ((1 << R) - 1)):
                ib = [(i >> kk) & 1 for kk in range(len(i_w))]
                zb = [(z >> kk) & 1 for kk in range(R)]
                o = c.evaluate_sliced(ib + zb, q2 + st, 1)
                rho = i >> lam
                assert o[:R] == [zb[r] ^ (1 if r == rho else 0) for r in range(R)]
                assert o[R:] == [(i >> kk) & 1 for kk in range(lam)]
                checked += R + lam
        if R <= 10:
            f = _odc_scan(c, q2 + st, i_w, n0, z_w, full=True)
            assert not f, ("query ODC", g, G, lam, f)
    # 4. whole-protocol gate-level simulations (correctness on every index; every closed form re-measured)
    for g, G, lam, w_blk in PROTO_CASES:
        simulate_protocol(g, G, lam, w_blk)
        checked += 1
    return checked


# ============================================================================ native points
N_GRID = 10 ** 24
# (g, G, lam): see proof.md section 6 for the role of each point.
def _G_for(g, lam, n=N_GRID):
    """Fewest groups covering n bits: G = ceil(n / (g 2^lam))."""
    return -(-n // (g << lam))


# (g, G, lam).  The first point has n0 = 10^24 exactly (S = n); the others use G = ceil(n / (g 2^lam)).
PARAMS = [(1, 5 ** 24, 24)] + [(g, _G_for(g, lam), lam) for g, lam in [
    (1, 40), (2, 39), (2, 40), (3, 40), (4, 39), (4, 40), (5, 40), (6, 40), (7, 40),
    (8, 40), (9, 40), (10, 40), (11, 40), (12, 40), (13, 38), (13, 40)]]


def native_points(grid_sizes=None, cap=None, w=W):
    return [point(g, G, lam, w) for g, G, lam in PARAMS]


def nominations():
    return []


def _pid(p):
    pr = p["params"]
    return f"g{pr['g']}G{pr['G']}L{pr['lam']}"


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
