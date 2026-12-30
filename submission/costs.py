"""Cost script: two-server PIR from the quadric-cone decoding identity (Henzinger-Ragavan 2026, ePrint 2026/2836 §6),
in one's-complement 32-bit words, at rules.md revision 6.4.

Standard library only, exact integers, deterministic.  It evaluates exactly the cost expressions of proof.md §0/§5
and lists the native point of the submission.  It also solves and checks the decoding identity exactly (§1), and
contains gate-level builders of every circuit (preprocessing, query, reconstruction) with constant folding and
merging of identical and complementary gates; small_case_test() builds them at small parameters, checks the closed
forms against them, runs the whole protocol, and runs value-level padding scans (proof.md §7).

Parameters (the theorem is stated for d = 62 only; the formulas below are evaluated there, and the builders and
closed forms are also exercised at small d for the tests): d = 2 (mod 4);  l = (d - 2)/4;  words of b = 32 bits;  c = w/b = 1024 words per block;
arithmetic modulo M = 2^32 - 1.
    Wset = {u in {0,1}^d : |u| <= l  or  |u| >= d - l + 1},   |Wset| = V(d, l) + V(d, l - 1)
    n0 = 31 * c * 2^d
    per server t in {0, 1}:
      S = w 2^d,  R = B = |Wset|,  U = w |Wset|,  GA = d,  Cq = d,  Ca = w |Wset|,
      GP = c * Glane(d),  Glane(d) = 2^(d-1) (11b - 18) + (d - 1) 2^(d-1) (13b - 8)
    client:  GQ = d,  GR = gr_closed_form(d)  (proof.md §4.4)
    errors: perfect correctness, perfect privacy.
"""
from fractions import Fraction
from math import comb
import random

W = 32768           # block size w (bits)
WB = 32             # word size b (bits)
NW = W // WB        # words per block


def V(m, r):
    return sum(comb(m, s) for s in range(r + 1)) if r >= 0 else 0


def ell(d):
    return (d - 2) // 4


def weights(d):
    """The Hamming weights a with c_a != 0 (the support of the decoding function)."""
    l = ell(d)
    return list(range(0, l + 1)) + list(range(d - l + 1, d + 1))


def wset_size(d):
    return V(d, ell(d)) + V(d, ell(d) - 1)


def Qs(s):
    """Q(u) = sum_{i<=j} u_i u_j mod 2 depends only on s = |u|: it is C(s+1, 2) mod 2."""
    return ((s + 1) * s // 2) & 1


def kraw(d, a, s):
    """Krawtchouk value: sum over |u| = a of (-1)^<u, x> for any x with |x| = s."""
    return sum((-1) ** j * comb(s, j) * comb(d - s, a - j) for j in range(0, min(a, s) + 1))


# ----------------------------------------------------------------------------- the decoding coefficients (§2)
_COEF = {}


def coefficients(d):
    """Exact rational c_a (a in weights(d)) solving, for u in {0,1}^d with Q(u) = 0,
           sum_{w in Wset} c_{|w|} (-1)^{B(w,u)} = [u = 0],     B(w,u) = |w||u| + <w,u> mod 2,
    as a function of s = |u| (the left side depends only on s).  Returns (N, e) with c_a = N[a] / 2^e, N integers.
    Raises unless the system is square, nonsingular, and every c_a is nonzero with a power-of-two denominator."""
    if d in _COEF:
        return _COEF[d]
    if d % 4 != 2 or d < 6:
        raise ValueError("d = 2 (mod 4), d >= 6")
    A = weights(d)
    svals = [0] + [s for s in range(1, d + 1) if Qs(s) == 0]
    rows = [[Fraction(((-1) ** (a * s)) * kraw(d, a, s)) for a in A] + [Fraction(1 if s == 0 else 0)]
            for s in svals]
    m = len(A)
    assert len(rows) == m, ("system not square", d, len(rows), m)
    for col in range(m):                                   # Gauss-Jordan over Q
        piv = next(i for i in range(col, m) if rows[i][col] != 0)
        rows[col], rows[piv] = rows[piv], rows[col]
        inv = 1 / rows[col][col]
        rows[col] = [x * inv for x in rows[col]]
        for i in range(m):
            if i != col and rows[i][col] != 0:
                f = rows[i][col]
                rows[i] = [x - f * y for x, y in zip(rows[i], rows[col])]
    c = {a: rows[i][m] for i, a in enumerate(A)}
    e = 0
    for a in A:
        den = c[a].denominator
        assert c[a] != 0 and den & (den - 1) == 0, ("coefficient", d, a, c[a])
        e = max(e, den.bit_length() - 1)
    N = {a: int(c[a] * 2 ** e) for a in A}
    # re-verify the identity with the integers N: for each s with Q(s) = 0
    for s in svals:
        tot = sum(N[a] * ((-1) ** (a * s)) * kraw(d, a, s) for a in A)
        assert tot == (2 ** e if s == 0 else 0), ("identity", d, s)
    _COEF[d] = (N, e)
    return N, e


def rot_amount(d, b=WB):
    """1/2 * 2^-e = 2^rho modulo 2^b - 1 (2^b = 1 there)."""
    _, e = coefficients(d)
    return (-(e + 1)) % b


def groups(d):
    """Weights grouped by equal coefficient: list of (N, [weights]) in order of first appearance."""
    N, _ = coefficients(d)
    out = []
    for a in weights(d):
        for g in out:
            if g[0] == N[a]:
                g[1].append(a)
                break
        else:
            out.append((N[a], [a]))
    return out


# ----------------------------------------------------------------------------- gate-level builder
# Literals: 2*node + neg.  Node 0 is the constant 0, so literal 0 = false and literal 1 = true.  A gate is any
# function of two input bits (cost 1); negations of gate inputs are absorbed into the gate's table (free), and a
# gate and its complement are one node (complements are literals).  Constants are folded, f(x, x) and f(x, ~x)
# folded, single-argument tables reduced, identical gates merged.
FALSE, TRUE = 0, 1


class Circuit:
    def __init__(self):
        self.nodes = [("c",)]
        self.memo = {}
        self.inputs = []

    def input(self):
        self.nodes.append(("in",))
        self.inputs.append(len(self.nodes) - 1)
        return 2 * (len(self.nodes) - 1)

    def gate(self, table, la, lb):
        """table: 4-bit integer, bit (2*x + y) is f(x, y)."""
        f = [(table >> k) & 1 for k in range(4)]          # f[2x+y]
        if la & 1:
            f = [f[2], f[3], f[0], f[1]]
        if lb & 1:
            f = [f[1], f[0], f[3], f[2]]
        a, b = la >> 1, lb >> 1
        if a == 0:                                         # x is the constant 0
            f = [f[0], f[1], f[0], f[1]]
        if b == 0:
            f = [f[0], f[0], f[2], f[2]]
        if a == b:                                         # f(x, x)
            f = [f[0], f[0], f[3], f[3]]
        dep_a = f[0] != f[2] or f[1] != f[3]
        dep_b = f[0] != f[1] or f[2] != f[3]
        if not dep_a and not dep_b:
            return TRUE if f[0] else FALSE
        if not dep_b:                                      # f depends on x only
            return 2 * a + (1 if f[0] else 0)
        if not dep_a:
            return 2 * b + (1 if f[0] else 0)
        if a > b:
            a, b = b, a
            f = [f[0], f[2], f[1], f[3]]
        neg = f[0]
        if neg:
            f = [1 - v for v in f]
        t = f[0] | (f[1] << 1) | (f[2] << 2) | (f[3] << 3)
        key = (t, a, b)
        node = self.memo.get(key)
        if node is None:
            self.nodes.append(("g", t, a, b))
            node = len(self.nodes) - 1
            self.memo[key] = node
        return 2 * node + neg

    def AND(self, a, b): return self.gate(0b1000, a, b)
    def OR(self, a, b): return self.gate(0b1110, a, b)
    def XOR(self, a, b): return self.gate(0b0110, a, b)

    # ----- measurement -------------------------------------------------------------------------------------
    def reachable(self, outputs):
        seen, stack = set(), [o >> 1 for o in outputs]
        while stack:
            v = stack.pop()
            if v in seen:
                continue
            seen.add(v)
            nd = self.nodes[v]
            if nd[0] == "g":
                stack += [nd[2], nd[3]]
        return seen

    def size(self, outputs):
        """Gates reachable from the outputs, plus one NOT gate for each node that an output needs complemented and
        that cannot be complemented in place (an input, or a gate that another output uses uncomplemented)."""
        seen = self.reachable(outputs)
        gates = sum(1 for v in seen if self.nodes[v][0] == "g")
        pos = {o >> 1 for o in outputs if not o & 1}
        negs = {o >> 1 for o in outputs if o & 1}
        nots = sum(1 for v in negs if v != 0 and (self.nodes[v][0] == "in" or v in pos))
        return gates + nots

    def evaluate(self, values, outputs, mask=1):
        """values: one int per input (bit-sliced over executions); returns ints for the output literals."""
        val = [0] * len(self.nodes)
        for idx, v in zip(self.inputs, values):
            val[idx] = v
        for i, nd in enumerate(self.nodes):
            if nd[0] == "g":
                t, x, y = nd[1], val[nd[2]], val[nd[3]]
                r = 0
                if t & 1: r |= ~x & ~y
                if t & 2: r |= ~x & y
                if t & 4: r |= x & ~y
                if t & 8: r |= x & y
                val[i] = r & mask
        return [(val[o >> 1] ^ (mask if o & 1 else 0)) for o in outputs]

    def export(self, outputs):
        """Node list in the format of checkers/odc_scan.py (("in",), ("g", table, a, b), ("not", a)), with the
        output wires; complemented outputs become complemented gates or explicit NOT nodes as counted by size()."""
        pos = {o >> 1 for o in outputs if not o & 1}
        negs = {o >> 1 for o in outputs if o & 1}
        flip = {v for v in negs if v != 0 and self.nodes[v][0] == "g" and v not in pos}
        nodes, idmap, inputs = [], {}, []
        for i, nd in enumerate(self.nodes):
            if nd[0] == "c":
                continue
            if nd[0] == "in":
                idmap[i] = len(nodes); inputs.append(len(nodes)); nodes.append(("in",))
            else:
                t = nd[1] ^ 0b1111 if i in flip else nd[1]
                a = idmap[nd[2]] if nd[2] else -1
                b = idmap[nd[3]] if nd[3] else -1
                idmap[i] = len(nodes); nodes.append(("g", t, a, b))
        notmap, outs = {}, []
        for o in outputs:
            v = o >> 1
            if v == 0:
                outs.append(-2 if o & 1 else -1)
            elif not o & 1:
                outs.append(idmap[v])
            elif v in flip:
                outs.append(idmap[v])
            else:
                if v not in notmap:
                    notmap[v] = len(nodes); nodes.append(("not", idmap[v]))
                outs.append(notmap[v])
        return nodes, outs, inputs


def neg(lit):
    return lit ^ 1


def word_neg(x):
    return [l ^ 1 for l in x]


def rotl(x, k):
    """x * 2^k modulo 2^b - 1: a rotation of the wires (free)."""
    b = len(x)
    k %= b
    return [x[(i - k) % b] for i in range(b)]


# ----------------------------------------------------------------------------- arithmetic modulo 2^b - 1 (§4.1)
def add_mod(c, a, b, shared_x=None, fixed_bit=None):
    """One's-complement sum a + b modulo 2^len - 1 (LSB first).  Ripple-carry adder, then the carry-out is added
    back (end-around carry) by an incrementer whose own carry-out is provably 0 and is not built.
    shared_x: optional precomputed x_i = a_i XOR b_i literals (used by the butterfly)."""
    n = len(a)
    x = shared_x if shared_x is not None else [c.XOR(a[i], b[i]) for i in range(n)]
    g = [c.AND(a[i], b[i]) for i in range(n)]
    s, carry = [], FALSE
    for i in range(n):
        s.append(c.XOR(x[i], carry))
        # fixed_bit = p: on every valid execution c_p = 1 implies x_p = 1 or g_p = 1 (proof.md §4.4), so
        # c_{p+1} = g_p OR c_p and the AND x_p c_p is not built.
        carry = c.OR(g[i], carry) if i == fixed_bit else c.OR(g[i], c.AND(x[i], carry))
    # If one operand is below 2^(n-1) (top bit the constant 0) and the other is the complement of such a word (top
    # bit the constant 1), the incrementer never carries into the top bit (proof.md §3.2): that AND and XOR are not
    # built.
    top_carry = {a[n - 1], b[n - 1]} != {FALSE, TRUE}
    t, out = carry, []
    last = n - 1 if top_carry else n - 2
    for i in range(n):
        out.append(c.XOR(s[i], t) if i <= last else s[i])
        if i < last and i != fixed_bit:
            t = c.AND(s[i], t)
        # fixed_bit = p (final adder of the reconstruction, proof.md §4.4): every valid result has bit p equal to 0
        # unless it is all-ones, which forces s_p = 1 whenever t_p = 1, so t_{p+1} = t_p and no AND is built.
    return out


def butterfly(c, a, b):
    """(a + b, a - b) modulo 2^len - 1; a - b = a + ~b.  The XORs a_i ^ b_i are shared (a_i ^ ~b_i is their
    complement)."""
    x = [c.XOR(a[i], b[i]) for i in range(len(a))]
    return add_mod(c, a, b, x), add_mod(c, a, word_neg(b), [neg(l) for l in x])


def adder_gates(b=WB):
    """Gates of add_mod on two words of independent wires: 2b (x, g) + 3(b-1) (ripple) + (2b-1) (incrementer)
    = 7b - 4."""
    return 2 * b + 3 * (b - 1) + 2 * b - 1


def butterfly_gates(b=WB):
    """Gates of butterfly on independent wires: b shared XORs + 2 (adder without its XORs) = 13b - 8."""
    return b + 2 * (adder_gates(b) - b)


# ----------------------------------------------------------------------------- preprocessing (§3)
_BF1 = {}


def stage1_butterfly_gates(sa, sb, b=WB):
    """Gates of the stage-1 butterfly, built by the same builder (constant folding included): inputs are data words
    (b - 1 data wires, top bit the constant 0); sb = 1 complements the second input; sa = 1 (complemented first input)
    is built as the complement of the sa = 0 butterfly, so it costs the same.  Equals 11 b - 18 (proof.md §4.2)."""
    key = (sb, b)
    if key not in _BF1:
        c = Circuit()
        x = [c.input() for _ in range(b - 1)] + [FALSE]
        y = [c.input() for _ in range(b - 1)] + [FALSE]
        if sb:
            y = word_neg(y)
        s, t = butterfly(c, x, y)
        _BF1[key] = c.size(s + t)
    return _BF1[key]


def glane(d, t, b=WB):
    """Closed form of the preprocessing gates of server t (t = 0, 1; the same for both) for one word lane
    (proof.md §4.2): 2^(d-1) stage-1 butterflies of 11b - 18 gates and (d-1) 2^(d-1) butterflies of 13b - 8 gates."""
    return 2 ** (d - 1) * (11 * b - 18) + (d - 1) * 2 ** (d - 1) * (13 * b - 8)


def build_prep_lane(d, t, b=WB):
    """Server t's preprocessing for one word lane: inputs DB_v (b - 1 bits each, v = 0..2^d-1, bit i of v is u_i),
    outputs T_t[x] (b bits each) with T_t[x] = sum_v DB_v (-1)^{Q(x ^ v) + t Q(v)} mod 2^b - 1."""
    c = Circuit()
    vals = []
    for v in range(2 ** d):
        word = [c.input() for _ in range(b - 1)] + [FALSE]
        if t == 0 and Qs(bin(v).count("1")):
            word = word_neg(word)
        vals.append(word)
    for i in range(d):                                      # Walsh-Hadamard butterflies, stage i along bit i
        for v in range(2 ** d):
            if not (v >> i) & 1:
                a, y = vals[v], vals[v | (1 << i)]
                if i == 0 and a[b - 1] == TRUE:
                    # a = ~a' (server 0's sign): (~a' + y, ~a' - y) = (~(a' - y), ~(a' + y)) modulo 2^b - 1
                    p, m = butterfly(c, word_neg(a), y)
                    vals[v], vals[v | (1 << i)] = word_neg(m), word_neg(p)
                else:
                    vals[v], vals[v | (1 << i)] = butterfly(c, a, y)
    outs = []
    full = 2 ** d - 1
    for x in range(2 ** d):
        k = bin(x).count("1")
        y = x ^ full if k & 1 else x
        word = vals[y]
        if Qs(k):
            word = word_neg(word)
        outs.append(word)
    return c, outs


def prep_reference(d, t, db, b=WB):
    """Direct evaluation: T_t[x] = sum_v db[v] (-1)^{Q(x ^ v) + t Q(v)} mod 2^b - 1."""
    Mb = 2 ** b - 1
    out = []
    for x in range(2 ** d):
        tot = 0
        for v in range(2 ** d):
            e = Qs(bin(x ^ v).count("1")) + t * Qs(bin(v).count("1"))
            tot += -db[v] if e & 1 else db[v]
        out.append(tot % Mb)
    return out


_PREP = {}


def prep_tables(d, t, b, lanes):
    """Server t's stored words, as produced by the preprocessing circuit itself: lanes[j][v] = (b-1)-bit data
    words; returns tables[j][x] (b-bit words, possibly the second representation 2^b - 1 of zero)."""
    key = (d, t, b)
    if key not in _PREP:
        c, outs = build_prep_lane(d, t, b)
        _PREP[key] = (c, [l for wd in outs for l in wd])
    c, flat = _PREP[key]
    K = len(lanes)
    vals = []
    for v in range(2 ** d):
        for bit in range(b - 1):
            vals.append(sum(((lanes[k][v] >> bit) & 1) << k for k in range(K)))
    res = c.evaluate(vals, flat, (1 << K) - 1)
    return [[sum(((res[x * b + bit] >> k) & 1) << bit for bit in range(b)) for x in range(2 ** d)]
            for k in range(K)]


# ----------------------------------------------------------------------------- query and answer (§3)
def wset_lists(d):
    """Wset as (low, high) lists of offsets w' with |w'| <= l (low: w = w') and |w'| <= l - 1 (high: w = ~w');
    fixed order: by weight, then colexicographic."""
    l = ell(d)
    def ball(r):
        out = []
        for s in range(r + 1):
            out += sorted((sum(1 << p for p in S) for S in _subsets(d, s)), key=lambda m: m)
        return out
    return ball(l), ball(l - 1)


def _subsets(d, s):
    from itertools import combinations
    return combinations(range(d), s)


def wset_order(d):
    """The reads in answer order: list of w in {0,1}^d (as ints)."""
    low, high = wset_lists(d)
    full = 2 ** d - 1
    return low + [full ^ wp for wp in high]


def build_query(d):
    """Client query: index v (d bits) and coins r (d bits); q0 = r (wires), q1 = r XOR v (d gates)."""
    c = Circuit()
    v = [c.input() for _ in range(d)]
    r = [c.input() for _ in range(d)]
    q1 = [c.XOR(r[i], v[i]) for i in range(d)]
    return c, r + q1


def answer_addresses(d):
    """Answer circuit of either server: q (d wires) -> addresses q ^ w for w in wset_order; the complemented query
    bits come from d NOT gates feeding read addresses."""
    return [(lambda q, w=w: q ^ w) for w in wset_order(d)]


# ----------------------------------------------------------------------------- reconstruction (§4)
def decoder(c, bits, used=None):
    """One-hot decoder (LSB-first bits) by recursive halving: outputs list of 2^k literals (None if unused)."""
    k = len(bits)
    n = 2 ** k
    if used is None:
        used = set(range(n))
    if k == 0:
        return [TRUE]
    if k == 1:
        return [neg(bits[0]) if 0 in used else None, bits[0] if 1 in used else None]
    h = k // 2
    lo_bits, hi_bits = bits[:h], bits[h:]
    lo_used = {u & ((1 << h) - 1) for u in used}
    hi_used = {u >> h for u in used}
    lo = decoder(c, lo_bits, lo_used)
    hi = decoder(c, hi_bits, hi_used)
    out = [None] * n
    for u in sorted(used):
        out[u] = c.AND(hi[u >> h], lo[u & ((1 << h) - 1)])
    return out


def decoder_gates(k, used=None):
    c = Circuit()
    bits = [c.input() for _ in range(k)]
    outs = [o for o in decoder(c, bits, used) if o is not None]
    return sum(1 for v in c.reachable(outs) if c.nodes[v][0] == "g")   # outputs feed gates: no NOTs


def popcount_mod4(c, z):
    """(p, h) with p = |z| mod 2 and h = C(|z|, 2) mod 2 (= bit 1 of |z|), built incrementally: 3 gates per bit
    after the first two (2 gates)."""
    p, h = z[0], FALSE
    for k in range(1, len(z)):
        h = c.XOR(h, c.AND(p, z[k]))
        p = c.XOR(p, z[k])
    return p, h


def mul_sum(c, sums, Ns, fixed_bit=None):
    """sum_k N_k * sums[k] modulo 2^b - 1 by rotations, complements and one's-complement additions, in the order of
    proof.md Lemma 4.5: one rotated copy of every group sum first (phase A, in group order), then the remaining
    copies (phase B) by decreasing rotation e, ties by group.
    The last addition gets fixed_bit.  Uses sum_k popcount(|N_k|) - 1 additions."""
    if len(Ns) == 1 and bin(abs(Ns[0])).count("1") > 1:
        raise ValueError("a single coefficient group with |N| not a power of two is not supported")
    copies_a, copies_b = [], []
    for gi, Nk in enumerate(Ns):
        mag = abs(Nk)
        bits = [i for i in range(mag.bit_length()) if (mag >> i) & 1]
        for k, e in enumerate(bits):
            (copies_a if k == 0 else copies_b).append((gi, e, Nk < 0))
    seq = copies_a + sorted(copies_b, key=lambda x: (-x[1], x[0]))      # phase B: decreasing e, then group
    total = None
    for k, (gi, e, negk) in enumerate(seq):
        term = rotl(sums[gi], e)
        if negk:
            term = word_neg(term)
        total = term if total is None else add_mod(c, total, term, fixed_bit=fixed_bit if k == len(seq) - 1 else None)
    return total


def modm_odc(c, cols, out_word, mask, b, first):
    """Output-level single-gate replacement test for a word-valued subcircuit whose output is only used modulo
    M = 2^b - 1 (all-ones and zero are the same value): for every gate from node `first` on, tries the replacements
    {0, 1, a, ~a, b, ~b}; returns those that leave the output value modulo M unchanged on every column."""
    def sim(ov=None):
        val = [0] * len(c.nodes)
        for idx, v in zip(c.inputs, cols):
            val[idx] = v
        for i, nd in enumerate(c.nodes):
            if nd[0] != "g":
                continue
            if ov is not None and ov[0] == i:
                val[i] = ov[1](val) & mask
                continue
            t, x, y = nd[1], val[nd[2]], val[nd[3]]
            r = 0
            if t & 1: r |= ~x & ~y
            if t & 2: r |= ~x & y
            if t & 4: r |= x & ~y
            if t & 8: r |= x & y
            val[i] = r & mask
        return [(val[l >> 1] ^ (mask if l & 1 else 0)) for l in out_word]
    def cls(sl):
        z, o = mask, mask
        for v in sl:
            z &= ~v
            o &= v
        return z, o
    ref = sim()
    rz, ro = cls(ref)
    found = []
    for g in range(first, len(c.nodes)):
        nd = c.nodes[g]
        if nd[0] != "g":
            continue
        reps = [("0", lambda v: 0), ("1", lambda v: -1)]
        for nm, src in (("a", nd[2]), ("b", nd[3])):
            if src:
                reps += [(nm, lambda v, s=src: v[s]), ("~" + nm, lambda v, s=src: ~v[s])]
        for nm, f in reps:
            new = sim((g, f))
            nz, no = cls(new)
            eq = mask
            for x, y in zip(ref, new):
                eq &= ~(x ^ y)
            if (eq | (rz & no) | (ro & nz)) & mask == mask:
                found.append((g, nm))
    return found


def build_recon(d, b=WB, nw=NW):
    """Reconstruction circuit.  Inputs: index i (nidx bits: j = low log2(nw) bits, then v (d bits), then beta),
    coins r = q0 (d), q1 (d), then the answers: for server 0 then server 1, for each w in wset_order(d), nw words
    of b bits.  Output: one bit."""
    N, e = coefficients(d)
    rho = (-(e + 1)) % b
    lj = nw.bit_length() - 1
    assert 2 ** lj == nw
    lbeta = (b - 2).bit_length()
    c = Circuit()
    jbits = [c.input() for _ in range(lj)]
    vbits = [c.input() for _ in range(d)]
    bbits = [c.input() for _ in range(lbeta)]
    r = [c.input() for _ in range(d)]
    q1 = [c.input() for _ in range(d)]
    order = wset_order(d)
    ans = [[[[c.input() for _ in range(b)] for _ in range(nw)] for _ in order] for _ in range(2)]
    phases = [("inputs", len(c.nodes))]
    # 1. lane selection
    onehot = decoder(c, jbits)
    def select(block):
        out = []
        for bit in range(b):
            acc = None
            for k in range(nw):
                term = c.AND(onehot[k], block[k][bit]) if nw > 1 else block[k][bit]
                acc = term if acc is None else c.OR(acc, term)
            out.append(acc)
        return out
    phases.append(("decoder_j", len(c.nodes)))
    # 2. signs: s0_w = Q(q1 ^ w), s1_w = Q(q0 ^ w) ^ Q(v)
    p1, h1 = popcount_mod4(c, q1)
    p0, h0 = popcount_mod4(c, r)
    pv, hv = popcount_mod4(c, vbits)
    qv = c.XOR(pv, hv)
    base = {0: (h1, c.XOR(h1, p1))}                        # server 0: (h, h ^ p)
    h0v = c.XOR(h0, qv)
    base[1] = (h0v, c.XOR(h0v, p0))                        # server 1: (h ^ Qv, h ^ Qv ^ p)
    ys = {0: q1, 1: r}
    low, high = wset_lists(d)
    full = 2 ** d - 1
    xcache = {0: {0: FALSE}, 1: {0: FALSE}}
    def X(t, wp):
        if wp in xcache[t]:
            return xcache[t][wp]
        top = wp.bit_length() - 1
        rest = wp ^ (1 << top)
        val = ys[t][top] if rest == 0 else c.XOR(X(t, rest), ys[t][top])
        xcache[t][wp] = val
        return val
    def sign(t, w):
        k = bin(w).count("1")
        if k <= ell(d):                                    # low: w' = w
            wp, hi = w, 0
        else:
            wp, hi = full ^ w, 1
        par = bin(wp).count("1") & 1
        h, hp = base[t]
        bsel = hp if (par == 0) == (hi == 0) else h
        return c.XOR(bsel, X(t, wp)) ^ Qs(k)
    phases.append(("popcount_bases", len(c.nodes)))
    # 3. signed selected words, accumulated per coefficient group
    grp_of = {}
    for gi, (_, ws) in enumerate(groups(d)):
        for a in ws:
            grp_of[a] = gi
    G = groups(d)
    pfix = (b - 1 - rho) % b                  # bit of the final sum that lands on the top bit after rotation
    pfix = pfix if pfix < b - 1 else None
    final_in_acc = len(G) == 1 and bin(abs(G[0][0])).count("1") == 1
    # Each group sum is accumulated along a binary trie (proof.md §4.4 step 4 and §4.6): for each server t, the
    # terms of the group are split on coordinate 0, then 1, ...; every addition adds the sums of two sibling
    # subtries.  Then S_k = S_k^(0) + S_k^(1).  Any bracketing uses (#terms - 1) additions.
    zw = {}
    for t in range(2):
        for wi, w in enumerate(order):
            y = select(ans[t][wi])
            s = sign(t, w)
            zw[(t, w)] = [c.XOR(y[i], s) for i in range(b)]
    def trie_sum(t, ws, j):
        if len(ws) == 1:
            return zw[(t, ws[0])]
        A = [w for w in ws if not (w >> j) & 1]
        B = [w for w in ws if (w >> j) & 1]
        if not A or not B:
            return trie_sum(t, ws, j + 1)
        return add_mod(c, trie_sum(t, A, j + 1), trie_sum(t, B, j + 1))
    acc = []
    for gi in range(len(G)):
        ws = [w for w in order if grp_of[bin(w).count("1")] == gi]
        fb = pfix if final_in_acc else None
        acc.append(add_mod(c, trie_sum(0, ws, 0), trie_sum(1, ws, 0), fixed_bit=fb))
    phases.append(("terms_accumulate", len(c.nodes)))
    # 4. constant multiplications and the final sum (proof.md §4.4 step 4).  total = sum_k N_k S_k, where
    # N_k S_k = sign(N_k) sum_{e in bits(|N_k|)} rotl(S_k, e).  The rotated copies are added in an order in which the
    # two operands of every addition are independent (proof.md Lemma 4.5): first one copy of every group sum
    # (phase A), then each remaining copy of S_k into the running total, which already contains the other groups'
    # sums with unit coefficients (phase B).  Adding two rotations of the same word directly would create
    # output-level redundancies (correlated operands).  The very last addition gets fixed_bit (Lemma 4.3).
    if final_in_acc:
        total = acc[0]
        if G[0][0] < 0:
            total = word_neg(total)
    else:
        total = mul_sum(c, acc, [Nk for Nk, _ in G], pfix)
    phases.append(("multiply_sum", len(c.nodes)))
    res = rotl(total, rho)
    # 5. bit extraction: bit beta of the canonical value (all-ones is the second zero; top bit set iff all-ones)
    bo = decoder(c, bbits, set(range(b - 1)))
    z = None
    for k in range(b - 1):
        term = c.AND(bo[k], res[k])
        z = term if z is None else c.OR(z, term)
    out = c.AND(z, neg(res[b - 1]))
    phases.append(("extract", len(c.nodes)))
    return c, out, dict(j=jbits, v=vbits, beta=bbits, r=r, q1=q1, ans=ans, res=res, phases=phases, terms=zw)


def gr_closed_form(d, b=WB, nw=NW):
    """G_R(d, b, c) of proof.md Lemma 4.4 (d = 2 mod 4, d >= 10, b > bit length of every |N_a|); the theorem uses
    it at d = 62, b = 32, c = 1024 only."""
    assert d >= 10 and all(abs(Nk).bit_length() < b for Nk, _ in groups(d))
    l = ell(d)
    T = 2 * wset_size(d)
    lj = nw.bit_length() - 1
    lbeta = (b - 2).bit_length()
    g = groups(d)
    sel = T * b * (2 * nw - 1) if nw > 1 else 0
    dec_j = decoder_gates(lj)
    pop = 3 * (3 * d - 4)
    bases = 4
    xs = 2 * (sum(comb(d, a) for a in range(2, l + 1)) - (l - 1))   # prefixes y_0^...^y_{k-1}, 2<=k<=l, are parity-chain wires
    signs = 2 * ((V(d, l) - 1) + (V(d, l - 1) - 1))
    negs = T * b
    adds = (T - len(g)) + sum(bin(abs(Nk)).count("1") - 1 for Nk, _ in g) + (len(g) - 1)
    extract = decoder_gates(lbeta, set(range(b - 1))) + (b - 1) + (b - 2) + 1
    rho = rot_amount(d, b)
    p = (b - 1 - rho) % b
    # final adder: no AND t_{p+1} (if p < b-1) and no AND x_p c_p (if 1 <= p; c_0 = 0 is folded anyway) (§4.4)
    fixed = ((1 if p < b - 1 else 0) + (1 if p >= 1 else 0)) if p < b - 1 else 0
    return dec_j + sel + pop + bases + xs + signs + negs + adds * adder_gates(b) - fixed + extract


# ----------------------------------------------------------------------------- whole-protocol simulation
def run_protocol(d, b, nw, db_words, trials_idx=None, rng=None):
    """db_words[j][v] = (b-1)-bit integer for lane j at position v.  Runs preprocessing (reference formula, checked
    against the preprocessing circuit separately), queries for every index (or a sample) and every r, the reads,
    and the reconstruction circuit (bit-sliced over all r).  Returns the number of checked (index, r) pairs."""
    Mb = 2 ** b - 1
    c, out, io = build_recon(d, b, nw)
    tables = [prep_tables(d, t, b, db_words) for t in range(2)]
    order = wset_order(d)
    lj = nw.bit_length() - 1
    lbeta = (b - 2).bit_length()
    R = 2 ** d
    mask = (1 << R) - 1
    pos = {w: k for k, w in enumerate(c.inputs)}
    idx_list = []
    for beta in range(b - 1):
        for v in range(2 ** d):
            for j in range(nw):
                idx_list.append((beta, v, j))
    if trials_idx is not None:
        idx_list = (rng or random).sample(idx_list, min(trials_idx, len(idx_list)))
    checked = 0
    for beta, v, j in idx_list:
        vals = [0] * len(c.inputs)
        def setw(lit, col):
            vals[pos[lit >> 1]] = col
        for k in range(lj):
            setw(io["j"][k], mask if (j >> k) & 1 else 0)
        for k in range(d):
            setw(io["v"][k], mask if (v >> k) & 1 else 0)
        for k in range(lbeta):
            setw(io["beta"][k], mask if (beta >> k) & 1 else 0)
        # coins r over all 2^d values, bit-sliced
        for k in range(d):
            colr = sum(1 << rr for rr in range(R) if (rr >> k) & 1)
            colq = sum(1 << rr for rr in range(R) if ((rr ^ v) >> k) & 1)
            setw(io["r"][k], colr)
            setw(io["q1"][k], colq)
        for t in range(2):
            for wi, w in enumerate(order):
                for lane in range(nw):
                    cols = [0] * b
                    for rr in range(R):
                        q = rr if t == 0 else rr ^ v
                        word = tables[t][lane][q ^ w]
                        for bit in range(b):
                            if (word >> bit) & 1:
                                cols[bit] |= 1 << rr
                    for bit in range(b):
                        setw(io["ans"][t][wi][lane][bit], cols[bit])
        got = c.evaluate(vals, [out], mask)[0]
        want = mask if (db_words[j][v] >> beta) & 1 else 0
        assert got == want, ("reconstruction", d, b, nw, beta, v, j)
        checked += R
    return checked


# ----------------------------------------------------------------------------- honest operand freedom (§4.6)
PRIMES_M = (3, 5, 17, 257, 65537)        # 2^32 - 1 = 3 * 5 * 17 * 257 * 65537 (squarefree)


def Bform(x, y):
    """B(x, y) = |x||y| + <x, y> mod 2, the polar form of Q."""
    return (bin(x).count("1") * bin(y).count("1") + bin(x & y).count("1")) & 1


def honest_term(t, w, e, r, v):
    """Proof.md Lemma 4.6: the signed term of server t for offset w when the database is the unit word at
    position u = v XOR e (lane j), as a sign: z = sign * DB_u.  gamma = (-1)^B(q1, e), server 0 also (-1)^Q(e)."""
    q1 = r ^ v
    s = Bform(q1, e) ^ Bform(w, e)
    if t == 0:
        s ^= Qs(bin(e).count("1"))
    return -1 if s else 1


def honest_term_check(d, b, nw, positions, rng):
    """Evaluates the reconstruction circuit's signed term words on databases supported on the given positions
    (random words) and compares them, modulo 2^b - 1, with sum_u DB_u * honest_term(...) for every r."""
    Mb = 2 ** b - 1
    c, out, io = build_recon(d, b, nw)
    order = wset_order(d)
    lj = nw.bit_length() - 1
    lbeta = (b - 2).bit_length()
    R = 2 ** d
    mask = (1 << R) - 1
    pos = {w: k for k, w in enumerate(c.inputs)}
    checked = 0
    for v, j, us in positions:
        db = [[0] * R for _ in range(nw)]
        for u in us:
            db[j][u] = rng.randrange(1, 2 ** (b - 1))
        for lane in range(nw):
            if lane != j:
                db[lane] = [rng.randrange(2 ** (b - 1)) for _ in range(R)]
        tables = [prep_tables(d, t, b, db) for t in range(2)]
        vals = [0] * len(c.inputs)
        def setw(lit, col):
            vals[pos[lit >> 1]] = col
        for k in range(lj):
            setw(io["j"][k], mask if (j >> k) & 1 else 0)
        for k in range(d):
            setw(io["v"][k], mask if (v >> k) & 1 else 0)
            setw(io["r"][k], sum(1 << rr for rr in range(R) if (rr >> k) & 1))
            setw(io["q1"][k], sum(1 << rr for rr in range(R) if ((rr ^ v) >> k) & 1))
        for k in range(lbeta):
            setw(io["beta"][k], 0)
        for t in range(2):
            for wi, w in enumerate(order):
                for lane in range(nw):
                    cols = [0] * b
                    for rr in range(R):
                        word = tables[t][lane][(rr if t == 0 else rr ^ v) ^ w]
                        for bit in range(b):
                            if (word >> bit) & 1:
                                cols[bit] |= 1 << rr
                    for bit in range(b):
                        setw(io["ans"][t][wi][lane][bit], cols[bit])
        lits = [(key, lit) for key, word in io["terms"].items() for lit in word]
        got = c.evaluate(vals, [lit for _, lit in lits], mask)
        for (t, w), word in io["terms"].items():
            k0 = [i for i, (key, _) in enumerate(lits) if key == (t, w)][0]
            for rr in range(R):
                val = sum(((got[k0 + bit] >> rr) & 1) << bit for bit in range(b)) % Mb
                want = sum(db[j][u] * honest_term(t, w, u ^ v, rr, v) for u in us) % Mb
                assert val == want, ("honest term", d, b, v, j, us, t, w, rr)
                checked += 1
    return checked


_KR = {}


def kr(n, m, h):
    """K(n, m, h) = sum over x in {0,1}^n with |x| = m of (-1)^<x, y>, |y| = h (0 if m is out of range)."""
    if m < 0 or m > n:
        return 0
    key = (n, m, h)
    if key not in _KR:
        _KR[key] = kraw(n, m, h)
    return _KR[key]


def _span_full(vectors, p):
    """True if the integer 2-vectors span F_p^2."""
    first = None
    for x, y in vectors:
        x %= p
        y %= p
        if first is None:
            if x or y:
                first = (x, y)
        elif (first[0] * y - first[1] * x) % p:
            return True
    return False


def trie_node_types(d):
    """All (k, j, P) with an addition of the group-k trie at depth j with prefix weight P: both children
    {w_<j = p, w_j = 0} and {w_<j = p, w_j = 1} (restricted to the weights of group k) are nonempty."""
    G = groups(d)
    out = []
    for k, (_, ws) in enumerate(G):
        for j in range(d):
            n2 = d - j - 1
            for P in range(0, j + 1):
                A = any(0 <= a - P <= n2 for a in ws)
                B = any(0 <= a - P - 1 <= n2 for a in ws)
                if A and B:
                    out.append((k, j, P))
    return out


def trie_node_vectors(d, k, j, P):
    """Proof.md Lemma 4.7: the coefficient vectors (alpha, beta) of the two operands of a trie addition, per
    position type (pi = |e| mod 2, e_j, h'' = weight of e beyond j), with the number of positions e != 0 of the
    type.  Overall signs (gamma_e, server factor, (-1)^<p, e_<j>) are omitted: they do not change spans."""
    ws = groups(d)[k][1]
    n2 = d - j - 1
    out = []
    for pi in (0, 1):
        for ej in (0, 1):
            for h2 in range(n2 + 1):
                if j == 0 and (ej + h2) % 2 != pi:
                    continue
                copies = comb(n2, h2) * (2 ** (j - 1) if j >= 1 else 1)
                if pi == 0 and ej == 0 and h2 == 0:
                    copies -= 1                       # e = 0 is the queried position itself
                alpha = sum((-1) ** (a * pi) * kr(n2, a - P, h2) for a in ws)
                beta = sum((-1) ** (a * pi + ej) * kr(n2, a - P - 1, h2) for a in ws)
                out.append(((pi, ej, h2), copies, (alpha, beta)))
    return out


def group_kappa(d, k, h):
    """kappa_k(h) = sum over w of group k of (-1)^B(w, e), |e| = h."""
    return sum((-1) ** (a * h) * kr(d, a, h) for a in groups(d)[k][1])


def freedom_formula_check(d, stride=1):
    """Brute force at small d: for every addition of every group trie (as build_recon brackets it) and every
    position e, the operand coefficients sum_{w in child} (-1)^B(w, e) equal the closed form of
    trie_node_vectors up to the sign (-1)^<p, e_<j>>, and the type counts match; likewise kappa_k(|e|)."""
    G = groups(d)
    order = wset_order(d)
    full = 2 ** d
    checked = 0
    cnts = {}
    for k in range(len(G)):
        ws_all = [w for w in order if bin(w).count("1") in G[k][1]]
        assert sorted(ws_all) == sorted(w for w in range(full) if bin(w).count("1") in G[k][1])
        for e in range(full):
            assert sum((-1) ** Bform(w, e) for w in ws_all) == group_kappa(d, k, bin(e).count("1"))
        nodes = []
        def walk(ws, j, p):
            if len(ws) == 1:
                return
            A = [w for w in ws if not (w >> j) & 1]
            B = [w for w in ws if (w >> j) & 1]
            if not A or not B:
                walk(ws, j + 1, p | ((ws[0] >> j) & 1) << j)
                return
            nodes.append((j, p, A, B))
            walk(A, j + 1, p)
            walk(B, j + 1, p | 1 << j)
        walk(ws_all, 0, 0)
        types = set(trie_node_types(d))
        for j, p, A, B in nodes:
            P = bin(p).count("1")
            assert (k, j, P) in types
            vec = {ty: (cp, v) for ty, cp, v in trie_node_vectors(d, k, j, P)}
            if j not in cnts:
                cnt = {}
                for e in range(1, full):
                    ty = (bin(e).count("1") & 1, (e >> j) & 1, bin(e >> (j + 1)).count("1"))
                    cnt[ty] = cnt.get(ty, 0) + 1
                cnts[j] = cnt
            cnt = cnts[j]
            for e in range(1, full, stride):
                ty = (bin(e).count("1") & 1, (e >> j) & 1, bin(e >> (j + 1)).count("1"))
                sg = (-1) ** bin(p & e & ((1 << j) - 1)).count("1")
                al = sum((-1) ** Bform(w, e) for w in A)
                be = sum((-1) ** Bform(w, e) for w in B)
                assert (al, be) == (sg * vec[ty][1][0], sg * vec[ty][1][1]), ("trie formula", d, k, j, p, e)
                checked += 1
            for ty, (cp, v) in vec.items():
                assert cnt.get(ty, 0) == cp, ("type count", d, k, j, P, ty)
    return checked


def freedom_check(d=62):
    """Proof.md §4.6: for every addition of the reconstruction, the honest operand pair ranges over all of
    Z_M x Z_M (the final addition: its first operand ranges over Z_M).  Checks the spans modulo every prime of
    M = 2^32 - 1, using only position types with at least two positions.  Returns the number of additions types."""
    count = 0
    # (a) trie additions
    for k, j, P in trie_node_types(d):
        vecs = [v for _, cp, v in trie_node_vectors(d, k, j, P) if cp >= 2]
        for p in PRIMES_M:
            assert _span_full(vecs, p), ("trie node", k, j, P, p)
        count += 1
    G = groups(d)
    K = len(G)
    # (b) server-merge additions S_k = S_k^(0) + S_k^(1): vectors kappa_k(h) ((-1)^Q(h), 1), 1 <= h <= d - 1
    for k in range(K):
        vecs = [(group_kappa(d, k, h) * (-1) ** Qs(h), group_kappa(d, k, h)) for h in range(1, d)]
        for p in PRIMES_M:
            assert _span_full(vecs, p), ("merge", k, p)
        count += 1
    # (c) multiply-and-sum additions: operands are linear forms in the group sums; honest group sums are
    # S = 2 DB_v kappa(0) + sum over on-cone h (1 <= h <= d - 1) of c_h 2 kappa(h), c_h free.
    hs = [h for h in range(1, d) if Qs(h) == 0]
    kap = {h: [group_kappa(d, k, h) for k in range(K)] for h in hs}
    for lam, mu, final in mul_sum_forms([Nk for Nk, _ in G]):
        if final:
            for p in PRIMES_M:
                assert any(sum(l * x for l, x in zip(lam, kap[h])) % p for h in hs), ("final A", p)
        else:
            vecs = [(sum(l * x for l, x in zip(lam, kap[h])), sum(m_ * x for m_, x in zip(mu, kap[h]))) for h in hs]
            for p in PRIMES_M:
                assert _span_full(vecs, p), ("mul_sum", lam, mu, p)
        count += 1
    return count


def mul_sum_forms(Ns, b=WB):
    """The operands of the additions of mul_sum as integer coefficient vectors over the group sums (mod 2^b - 1):
    yields (lam, mu, is_last)."""
    Mb = 2 ** b - 1
    copies_a, copies_b = [], []
    for gi, Nk in enumerate(Ns):
        mag = abs(Nk)
        bits = [i for i in range(mag.bit_length()) if (mag >> i) & 1]
        for k, e in enumerate(bits):
            (copies_a if k == 0 else copies_b).append((gi, e, Nk < 0))
    seq = copies_a + sorted(copies_b, key=lambda x: (-x[1], x[0]))
    total = None
    for k, (gi, e, negk) in enumerate(seq):
        vec = [0] * len(Ns)
        vec[gi] = (-(2 ** e) if negk else 2 ** e) % Mb
        if total is not None:
            yield list(total), vec, k == len(seq) - 1
            total = [(x + y) % Mb for x, y in zip(total, vec)]
        else:
            total = vec


# ----------------------------------------------------------------------------- witness certificates (§4.6)
def _sim(c, cols, mask, ov=None):
    val = [0] * len(c.nodes)
    for idx, v in zip(c.inputs, cols):
        val[idx] = v
    for i, nd in enumerate(c.nodes):
        if nd[0] != "g":
            continue
        if ov is not None and ov[0] == i:
            val[i] = ov[1](val) & mask
            continue
        t, x, y = nd[1], val[nd[2]], val[nd[3]]
        r = 0
        if t & 1: r |= ~x & ~y
        if t & 2: r |= ~x & y
        if t & 4: r |= x & ~y
        if t & 8: r |= x & y
        val[i] = r & mask
    return val


def _word_at(val, lits, mask, k):
    return sum(((val[l >> 1] ^ (mask if l & 1 else 0)) >> k & 1) << i for i, l in enumerate(lits))


def witness_certificate(c, cols, out_words, mask, first, accept):
    """For every gate from node `first` on and every replacement in {0, 1, a, ~a, b, ~b} (a, b its non-constant
    inputs), finds an execution (a column k) on which accept(k, ref_words, new_words) holds, where the words are
    the integer values of out_words.  Returns the number of (gate, replacement) pairs; asserts each is found."""
    ref = _sim(c, cols, mask)
    flat = [l for w in out_words for l in w]
    n = 0
    for g in range(first, len(c.nodes)):
        nd = c.nodes[g]
        if nd[0] != "g":
            continue
        reps = [("0", lambda v: 0), ("1", lambda v: -1)]
        for nm, src in (("a", nd[2]), ("b", nd[3])):
            if src:
                reps += [(nm, lambda v, s=src: v[s]), ("~" + nm, lambda v, s=src: ~v[s])]
        for nm, f in reps:
            new = _sim(c, cols, mask, (g, f))
            diff = 0
            for l in flat:
                diff |= ref[l >> 1] ^ new[l >> 1]
            ok = False
            while diff and not ok:
                k = (diff & -diff).bit_length() - 1
                diff &= diff - 1
                rw = [_word_at(ref, w, mask, k) for w in out_words]
                nw_ = [_word_at(new, w, mask, k) for w in out_words]
                ok = accept(k, rw, nw_)
            assert ok, ("no witness", g, nm)
            n += 1
    return n


def _unit(x, Mb):
    from math import gcd
    return gcd(x % Mb, Mb) == 1


def certificates(rng, ncand=3000):
    """Proof.md Lemma 4.8 (C1-C5), at the exact word size b = 32."""
    b = WB
    Mb = 2 ** b - 1
    total = 0
    def cols_of(vecs, widths):
        cols = []
        for wi, wd in enumerate(widths):
            for k in range(wd):
                cols.append(sum(((vec[wi] >> k) & 1) << i for i, vec in enumerate(vecs)))
        return cols
    def free_word():
        x = rng.choice([rng.getrandbits(b), (1 << rng.randrange(b + 1)) - 1, Mb ^ ((1 << rng.randrange(b + 1)) - 1),
                        1 << rng.randrange(b), Mb ^ (1 << rng.randrange(b)), rng.getrandbits(rng.randrange(1, b + 1))])
        return x if x not in (0, Mb) else 1
    # C1: one's-complement adder on two free nonzero operands; the value of the sum changes by a unit of Z_M
    c = Circuit()
    A = [c.input() for _ in range(b)]
    B = [c.input() for _ in range(b)]
    first = len(c.nodes)
    out = add_mod(c, A, B)
    def carry_pairs(n):
        # pairs whose integer sum is (2^k - 1 [- 2^m]) [+ 2^b]: exercise every carry and incrementer chain
        out_ = []
        while len(out_) < n:
            k = rng.randrange(b + 1)
            m = rng.randrange(k) if k and rng.random() < 0.6 else None
            st = (1 << k) - 1 - ((1 << m) if m is not None else 0) + (rng.randrange(2) << b)
            lo, hi = max(0, st - Mb), min(st, Mb)
            if lo > hi:
                continue
            a = rng.randint(lo, hi)
            if a in (0, Mb) or st - a in (0, Mb):
                continue
            out_.append((a, st - a))
        return out_
    vecs = [(free_word(), free_word()) for _ in range(ncand // 2)] + carry_pairs(ncand - ncand // 2)
    total += witness_certificate(c, cols_of(vecs, (b, b)), [out], (1 << ncand) - 1, first,
                                 lambda k, r, nw_: _unit(nw_[0] - r[0], Mb))
    # C2: butterfly (a + b, a - b) on two free nonzero operands; the pair of output values changes
    c = Circuit()
    A = [c.input() for _ in range(b)]
    B = [c.input() for _ in range(b)]
    first = len(c.nodes)
    p, m = butterfly(c, A, B)
    vecs = ([(free_word(), free_word()) for _ in range(ncand // 3)] + carry_pairs(ncand // 3)
            + [(x, Mb ^ y) for x, y in carry_pairs(ncand - 2 * (ncand // 3))])     # a - b = a + ~b chains
    total += witness_certificate(c, cols_of(vecs, (b, b)), [p, m], (1 << ncand) - 1, first,
                                 lambda k, r, nw_: (nw_[0] - r[0]) % Mb != 0 or (nw_[1] - r[1]) % Mb != 0)
    # C3: the stage-1 butterflies of build_prep_lane, for the four sign patterns of their two input words (server 0
    # negates DB_v when Q(v) = 1; server 1 never), on 31-bit database words: the pair of output values changes
    for sa in (0, 1):
        for sy in (0, 1):
            c = Circuit()
            a = [c.input() for _ in range(b - 1)] + [FALSE]
            y = [c.input() for _ in range(b - 1)] + [FALSE]
            first = len(c.nodes)
            if sa:
                a = word_neg(a)
            if sy:
                y = word_neg(y)
            if a[b - 1] == TRUE:
                p, m = butterfly(c, word_neg(a), y)
                o1, o2 = word_neg(m), word_neg(p)
            else:
                o1, o2 = butterfly(c, a, y)
            top = (1 << (b - 1)) - 1
            def dbw():
                return rng.choice([rng.getrandbits(b - 1), 0, top, 1 << rng.randrange(b - 1),
                                   (1 << rng.randrange(b)) - 1 & top, top ^ (1 << rng.randrange(b - 1))])
            nc3 = 4 * ncand
            vecs = [(dbw(), dbw()) for _ in range(nc3 // 4)]
            while len(vecs) < nc3:                    # pairs with a prescribed sum or difference (carry chains)
                k = rng.randrange(b + 1)
                st = (1 << k) - 1
                if k and rng.random() < 0.5:
                    st -= 1 << rng.randrange(k)
                st += rng.choice((0, 0, Mb))
                x = rng.randint(0, top)
                cand = [yv for yv in (st - x, x - st, x + top - st, st - x - top, x - st + Mb) if 0 <= yv <= top]
                if cand:
                    vecs.append((x, rng.choice(cand)))
            total += witness_certificate(c, cols_of(vecs, (b - 1, b - 1)), [o1, o2], (1 << nc3) - 1, first,
                                         lambda k, r, nw_: (nw_[0] - r[0]) % Mb != 0 or (nw_[1] - r[1]) % Mb != 0)
    # C4: the final addition (Lemma 4.3) and the rotation by rho, at d = 62: operands A and B = rotr(R, rho) - A,
    # both nonzero, R in [0, 2^31) the queried word.  Witness: the extracted bits (x_beta AND NOT x_31, beta < 31)
    # of the result pattern differ for some beta.
    rho = rot_amount(62, b)
    pfix = (b - 1 - rho) % b
    c = Circuit()
    A = [c.input() for _ in range(b)]
    B = [c.input() for _ in range(b)]
    first = len(c.nodes)
    res = rotl(add_mod(c, A, B, fixed_bit=pfix), rho)
    vecs = []
    nc4 = 4 * ncand
    top = (1 << (b - 1)) - 1
    while len(vecs) < nc4:
        R = rng.choice([rng.getrandbits(b - 1), 1 << rng.randrange(b - 1), (1 << rng.randrange(b)) - 1 & top,
                        top ^ (1 << rng.randrange(b - 1)), 0])
        Tv = ((R >> rho) | (R << (b - rho))) & Mb
        if rng.random() < 0.5:
            Av = free_word()
            Bv = (Tv - Av) % Mb
        else:
            Bv = free_word()
            Av = (Tv - Bv) % Mb
        if Av in (0, Mb) or Bv in (0, Mb):
            continue
        vecs.append((Av, Bv))
    def valid_change(k, r, nw_):
        # the extraction outputs x_beta AND NOT x_31 for any pattern x (C5 builds exactly this): some beta differs
        ext = lambda x: 0 if x >> (b - 1) else x
        return ext(r[0]) != ext(nw_[0])
    total += witness_certificate(c, cols_of(vecs, (b, b)), [res], (1 << nc4) - 1, first, valid_change)
    # C5: the extraction (beta decoder, selection, top-bit test) on every valid word pattern class and every beta
    c = Circuit()
    bb = [c.input() for _ in range(5)]
    res = [c.input() for _ in range(b)]
    first = len(c.nodes)
    bo = decoder(c, bb, set(range(b - 1)))
    z = None
    for k in range(b - 1):
        term = c.AND(bo[k], res[k])
        z = term if z is None else c.OR(z, term)
    out = c.AND(z, neg(res[b - 1]))
    words = [Mb, 0, top] + [1 << k for k in range(b - 1)] + [top ^ (1 << k) for k in range(b - 1)]
    words += [rng.getrandbits(b - 1) for _ in range(40)]
    vecs = [(be, wd) for be in range(b - 1) for wd in words]
    total += witness_certificate(c, cols_of(vecs, (5, b)), [[out]], (1 << len(vecs)) - 1, first,
                                 lambda k, r, nw_: r[0] != nw_[0])
    return total


# ----------------------------------------------------------------------------- small-case tests
def zero_pattern(d, t, x):
    """Lemma 4.10: the word server t stores at x when its lane's database is all zero is 1...1 (returned 1) or
    0...0 (returned 0): 1...1 iff Q(|x|) = 0, except x = 0 on server 1 (0...0) and x = e_1 on server 0 (1...1)."""
    if t == 1 and x == 0:
        return 0
    if t == 0 and x == 2:
        return 1
    return 1 - Qs(bin(x).count("1"))


def decoder_kappa(d, s):
    """Proof.md §4.6 item 6 (ii): kappa = 2^rho * sum over the terms (t, w) whose zero-database word is 1...1, of N_|w|, for a
    query with v = 0 and |r| = s (so q_0 = q_1 = r) avoiding the exceptions of zero_pattern; returned mod M."""
    Mb = 2 ** WB - 1
    N, e = coefficients(d)
    rho = rot_amount(d)
    L = ell(d)
    tot = 0
    for a in range(d + 1):
        if not (a <= L or a >= d - L + 1):
            continue
        for i in range(max(0, a - (d - s)), min(a, s) + 1):        # |r & w| = i
            h = s + a - 2 * i
            assert h >= 2, ("exception reachable", d, s)
            if Qs(h) == 0:
                tot += 2 * N[a] * comb(s, i) * comb(d - s, a - i)    # both servers
    return pow(2, rho, Mb) * tot % Mb


def decoder_check(rng):
    """Proof.md §4.6 item 6 and Lemma 4.10 mechanically: (a) the lane decoder Dec(10) as built has no single-gate replacement that
    leaves all 1024 outputs unchanged on all 1024 lane indices; (b) zero_pattern equals the words the preprocessing
    circuit stores for the zero database (d = 2..10, b = 5 and 32); (c) at d = 6 the reconstruction circuit on the
    lane words W^D OR W^0 (D = e_v) outputs the bits of 1 - kappa, and kappa != 0 there and at d = 62."""
    checked = 0
    c = Circuit()
    jb = [c.input() for _ in range(10)]
    first = len(c.nodes)
    oh = decoder(c, jb)
    cols = [sum(1 << j for j in range(1024) if (j >> k) & 1) for k in range(10)]
    checked += witness_certificate(c, cols, [oh], (1 << 1024) - 1, first, lambda k, r, nw_: r[0] != nw_[0])
    for d in (2, 4, 6, 8, 10):
        for b in ((5, 32) if d <= 6 else (5,)):
            for t in (0, 1):
                tab = prep_tables(d, t, b, [[0] * 2 ** d])[0]
                for x in range(2 ** d):
                    assert tab[x] == (2 ** b - 1) * zero_pattern(d, t, x), ("zero pattern", d, t, b, x)
                    checked += 1
            _PREP.clear()
    Mb = 2 ** WB - 1
    for d, s in ((6, 3), (10, 5), (62, 31)):
        kap = decoder_kappa(d, s)
        assert kap != 0, ("kappa", d)
        checked += 1
    d, b = 6, WB
    kap = decoder_kappa(d, 3)
    want = (1 - kap) % Mb
    c, out, io = build_recon(d, b, 2)
    order = wset_order(d)
    full = 2 ** d
    v = 0
    dbD = [1 if u == v else 0 for u in range(full)]
    tabs = [prep_tables(d, t, b, [dbD, [0] * full]) for t in range(2)]
    _PREP.clear()
    rs = [r for r in range(full) if bin(r).count("1") == 3]
    pos = {w: k for k, w in enumerate(c.inputs)}
    lbeta = (b - 2).bit_length()
    for r in rs:
        for beta in range(b - 1):
            vals = [0] * len(c.inputs)
            setw = lambda lit, bit: vals.__setitem__(pos[lit >> 1], 1 if bit else 0)
            for k in range(d):
                setw(io["v"][k], (v >> k) & 1)
                setw(io["r"][k], (r >> k) & 1)
                setw(io["q1"][k], ((r ^ v) >> k) & 1)
            setw(io["j"][0], 0)
            for k in range(lbeta):
                setw(io["beta"][k], (beta >> k) & 1)
            for t in range(2):
                for wi, w in enumerate(order):
                    wd = tabs[t][0][r ^ w] | tabs[t][1][r ^ w]       # lane 0 (selected) OR lane 1 (extra)
                    for bit in range(b):
                        setw(io["ans"][t][wi][0][bit], (wd >> bit) & 1)
                        setw(io["ans"][t][wi][1][bit], 0)
            got = c.evaluate(vals, [out], 1)[0]
            exp = 0 if want >> (b - 1) else (want >> beta) & 1
            assert got == exp, ("decoder witness", r, beta)
            checked += 1
    return checked


def value_check(c, outs, cols, mask):
    """Value-level padding test of rules §5 kind 3 on a set of executions (bit-sliced input columns): returns the
    reachable gates whose value is constant, or equal or complementary to another reachable node's value."""
    reach = c.reachable(outs)
    val = [0] * len(c.nodes)
    for idx, v in zip(c.inputs, cols):
        val[idx] = v
    for i, nd in enumerate(c.nodes):
        if nd[0] == "g":
            t, x, y = nd[1], val[nd[2]], val[nd[3]]
            r = 0
            if t & 1: r |= ~x & ~y
            if t & 2: r |= ~x & y
            if t & 4: r |= x & ~y
            if t & 8: r |= x & y
            val[i] = r & mask
    seen, bad = {}, []
    for i in sorted(reach):
        v = val[i]
        if c.nodes[i][0] == "g" and v in (0, mask):
            bad.append(("constant", i))
            continue
        key = min(v, v ^ mask)
        if key in seen:
            if c.nodes[i][0] == "g":
                bad.append(("duplicate", i, seen[key]))
        else:
            seen[key] = i
    return bad


def recon_columns(d, b, nw, dbs, idx_per_db, rng):
    """Input columns of the reconstruction circuit over executions (database, index, every r), with the answers
    read from the tables that the preprocessing circuit itself produces."""
    c, out, io = build_recon(d, b, nw)
    pos = {n: k for k, n in enumerate(c.inputs)}
    order = wset_order(d)
    lj, lb = nw.bit_length() - 1, (b - 2).bit_length()
    cols, K = [0] * len(c.inputs), 0
    idx_all = [(be, v, j) for be in range(b - 1) for v in range(2 ** d) for j in range(nw)]
    for db in dbs:
        tables = [prep_tables(d, t, b, db) for t in range(2)]
        idxs = idx_all if idx_per_db is None else rng.sample(idx_all, idx_per_db)
        for be, v, j in idxs:
            for r in range(2 ** d):
                bit = 1 << K
                K += 1
                def put(lit, on):
                    if on:
                        cols[pos[lit >> 1]] |= bit
                for k in range(lj): put(io["j"][k], (j >> k) & 1)
                for k in range(d):
                    put(io["v"][k], (v >> k) & 1); put(io["r"][k], (r >> k) & 1); put(io["q1"][k], ((r ^ v) >> k) & 1)
                for k in range(lb): put(io["beta"][k], (be >> k) & 1)
                for t in range(2):
                    q = r if t == 0 else r ^ v
                    for wi, w in enumerate(order):
                        for lane in range(nw):
                            word = tables[t][lane][q ^ w]
                            for bb in range(b): put(io["ans"][t][wi][lane][bb], (word >> bb) & 1)
    return c, out, cols, (1 << K) - 1


def small_case_test(verbose=False):
    rng = random.Random(20261230)
    checked = 0
    # (a) the decoding identity (exact, over Q) for every d = 2 (mod 4) up to the listed points
    for d in range(6, max(PARAMS) + 1, 4):
        coefficients(d)
        checked += 1
    # (b) preprocessing circuits: closed-form lane count, and output = direct formula modulo 2^b - 1
    for b in (3, 4, 8, 32):
        for sb in (0, 1):
            assert stage1_butterfly_gates(0, sb, b) == 11 * b - 18, ("stage 1", b, sb)
        assert butterfly_gates(b) == 13 * b - 8 and adder_gates(b) == 7 * b - 4
    for b in (3, 4, 8, 32):
        for d in (2, 4, 6):
            if b >= 8 and d > 4:
                continue
            for t in (0, 1):
                c, outs = build_prep_lane(d, t, b)
                flat = [l for wd in outs for l in wd]
                assert c.size(flat) == glane(d, t, b), ("glane", d, t, b, c.size(flat), glane(d, t, b))
                dbs = [[0] * 2 ** d, [2 ** (b - 1) - 1] * 2 ** d]
                for v in range(2 ** d):
                    one = [0] * 2 ** d; one[v] = 1; dbs.append(one)
                for _ in range(8):
                    dbs.append([rng.randrange(2 ** (b - 1)) for _ in range(2 ** d)])
                got = prep_tables(d, t, b, dbs)
                for k in range(len(dbs)):
                    ref = prep_reference(d, t, dbs[k], b)
                    for x in range(2 ** d):
                        assert got[k][x] % (2 ** b - 1) == ref[x], ("prep", d, t, b, k, x)
                        checked += 1
    # (c) value-level padding scan of the preprocessing circuit on every database (d = 2, b = 3, 4, 5)
    for b in (3, 4, 5):
        for t in (0, 1):
            c, outs = build_prep_lane(2, t, b)
            flat = [l for wd in outs for l in wd]
            nin = len(c.inputs)
            cols = [sum(((e >> k) & 1) << e for e in range(2 ** nin)) for k in range(nin)]
            assert value_check(c, flat, cols, (1 << 2 ** nin) - 1) == [], ("prep scan", b, t)
            checked += 2 ** nin
    # (d) the reconstruction closed form (proof.md Lemma 4.4) vs the builder
    for d, bs, nws in ((10, (3, 4, 8, 32), (1, 2, 4, 8)), (14, (3, 4, 8), (1, 2, 4))):
        for b in bs:
            for nw in nws:
                c, out, _ = build_recon(d, b, nw)
                assert c.size([out]) == gr_closed_form(d, b, nw), ("GR", d, b, nw)
                checked += 1
                del c
    # (e) whole protocol: every r, every index (or a sample), answers from the preprocessing circuit's tables
    for d, b, nw, ndb, sample in ((6, 3, 2, 3, None), (6, 5, 1, 2, None), (6, 32, 1, 1, 64), (10, 3, 2, 1, 24)):
        dbs = [[[0] * 2 ** d for _ in range(nw)]]
        for _ in range(ndb):
            dbs.append([[rng.randrange(2 ** (b - 1)) for _ in range(2 ** d)] for _ in range(nw)])
        for db in dbs:
            checked += run_protocol(d, b, nw, db, sample, rng)
        _PREP.clear()
    # (f) value-level padding scan of the reconstruction circuit (d = 6, b = 5, two lanes; d = 10, b = 5)
    for d, b, nw, nrand, nunit, per in ((6, 5, 2, 3, 4, 24), (10, 5, 1, 2, 2, 12)):
        dbs = [[[0] * 2 ** d for _ in range(nw)]]
        for _ in range(nrand):
            dbs.append([[rng.randrange(2 ** (b - 1)) for _ in range(2 ** d)] for _ in range(nw)])
        for _ in range(nunit):
            db = [[0] * 2 ** d for _ in range(nw)]
            db[rng.randrange(nw)][rng.randrange(2 ** d)] = rng.randrange(1, 2 ** (b - 1))
            dbs.append(db)
        c, out, cols, mask = recon_columns(d, b, nw, dbs, per, rng)
        assert value_check(c, [out], cols, mask) == [], ("recon scan", d, b, nw)
        checked += mask.bit_length()
        _PREP.clear()
    # (g) the bit-extraction stage at b = 32 (31 valid values of beta, 5-bit decoder) on many result words
    c = Circuit()
    bb = [c.input() for _ in range(5)]
    res = [c.input() for _ in range(WB)]
    bo = decoder(c, bb, set(range(WB - 1)))
    z = None
    for k in range(WB - 1):
        term = c.AND(bo[k], res[k])
        z = term if z is None else c.OR(z, term)
    out = c.AND(z, neg(res[WB - 1]))
    words = [2 ** WB - 1, 0] + [1 << k for k in range(WB - 1)] + [rng.getrandbits(WB - 1) for _ in range(500)]
    ex = [(be, wd) for be in range(WB - 1) for wd in words]
    cols = [sum(((be >> k) & 1) << i for i, (be, wd) in enumerate(ex)) for k in range(5)]
    cols += [sum(((wd >> k) & 1) << i for i, (be, wd) in enumerate(ex)) for k in range(WB)]
    assert value_check(c, [out], cols, (1 << len(ex)) - 1) == []
    vals = c.evaluate(cols, [out], (1 << len(ex)) - 1)[0]
    for i, (be, wd) in enumerate(ex):
        want = 0 if wd == 2 ** WB - 1 else (wd >> be) & 1
        assert (vals >> i) & 1 == want
    checked += len(ex)
    # (i) Lemma 4.6 on the circuit itself: signed term words on databases supported on few positions
    rng2 = random.Random(5)
    checked += honest_term_check(6, 5, 2, [(5, 0, [5]), (5, 1, [7]), (9, 1, [10, 1, 40]), (0, 0, [63, 12]),
                                           (17, 0, [46])], rng2)
    checked += honest_term_check(10, 5, 1, [(100, 0, [97]), (3, 0, [3, 700, 1000])], rng2)
    _PREP.clear()
    # (j) Lemma 4.7's closed forms against brute force (d = 10 every position, d = 14 every 37th position)
    checked += freedom_formula_check(10) + freedom_formula_check(14, 37)
    # (k) §4.6: honest operand freedom of every addition at d = 62
    checked += freedom_check(62)
    # (l) Lemma 4.8: witness certificates at b = 32
    checked += certificates(random.Random(1))
    # (m) §4.6 item 6 and Lemma 4.10: lane decoder, zero-database words, and the decoder witness at d = 6, b = 32
    _PREP.clear()
    checked += decoder_check(random.Random(3))
    _PREP.clear()
    # (h) Lemma 4.5: the multiply-and-sum phase has no output-level redundant gate, exhaustively over free group sums
    for Ns, bw in (([1, 1], 6), ([3, 1], 6), ([-5, 3], 6), ([11, -4, 1], 5), ([7, -3, 5], 5), ([-15, 1], 7)):
        c = Circuit()
        sums = [[c.input() for _ in range(bw)] for _ in Ns]
        first = len(c.nodes)
        tot = mul_sum(c, sums, Ns)
        nv = 2 ** (bw * len(Ns))
        mask = (1 << nv) - 1
        cols = [sum(1 << j for j in range(nv) if (j >> k) & 1) for k in range(bw * len(Ns))]
        Mw = 2 ** bw - 1
        vals = c.evaluate(cols, tot, mask)
        for j in range(nv):
            got = sum(((vals[k] >> j) & 1) << k for k in range(bw)) % Mw
            want = sum(N * ((j >> (bw * gi)) & Mw) for gi, N in enumerate(Ns)) % Mw
            assert got == want, ("mul_sum value", Ns, bw, j)
        assert modm_odc(c, cols, tot, mask, bw, first) == [], ("mul_sum redundancy", Ns, bw)
        checked += nv
    return checked


# ----------------------------------------------------------------------------- the cost theorem (§5)
def point(d, w=W):
    if d not in PARAMS:
        raise ValueError("the theorem (proof.md §0) is stated for d = 62 only")
    size = wset_size(d)
    base = dict(S=w * 2 ** d, R=size, B=size, U=w * size, GA=d, Cq=d, Ca=w * size)
    s0 = dict(base, GP=NW * glane(d, 0))
    s1 = dict(base, GP=NW * glane(d, 1))
    return dict(family="quadric-cone-pir", variant="ones-complement-32", params=dict(d=d, b=WB, words=NW),
                source_stated=True, n0=(WB - 1) * NW * 2 ** d, servers=[s0, s1],
                GQ=d, GR=gr_closed_form(d), kc="perfect", kp="perfect")


PARAMS = [62]


def native_points(grid_sizes=None, cap=None, w=W):
    return [point(d, w) for d in PARAMS]


# --- Yukon llm-verifier Docker initial_runs entrypoint (stdin JSON -> stdout JSON) ---
def _yukon_entrypoint():
    import json as _json, sys as _sys
    raw = _sys.stdin.read().strip()
    if not raw:
        for p in native_points():
            for s in p["servers"]:
                Wv = W * s["R"] + s["GA"]
                print(p["params"], "n0=%d" % p["n0"], "W=%d" % Wv, "S=%d" % s["S"],
                      "C=%d" % (s["Cq"] + s["Ca"]), "L=%d" % (p["GQ"] + p["GR"]), "P=%d" % (s["S"] + s["GP"]))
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
                "id": f"qc{p['params']['d']}",
                "n0": str(p["n0"]),
                "s1": [str(s1[f]) for f in ("S", "R", "B", "U", "GA", "GP", "Cq", "Ca")],
                "s2": [str(s2[f]) for f in ("S", "R", "B", "U", "GA", "GP", "Cq", "Ca")],
                "gq": str(p["GQ"]), "gr": str(p["GR"]),
                "kc": "p", "kp": "p",
            })
        print(_json.dumps({"mode": "size", "k": k, "count": len(out), "pts": out}))
    else:
        raise ValueError(f"unknown mode: {mode}")


if __name__ == "__main__":
    _yukon_entrypoint()
