"""clique-pack rebuild core: bundled signed compiler, native (bypass-pruned) rank circuit, gate-level
query circuit (E layer + second query) and reconstruction, as plain netlists.

Netlist convention (Net): node 0 unused; node = ('in', name) or (table, a, b) with a, b node ids >= 1,
table bit (2*va + vb) as in the track scanner. Signed literals (~x) are absorbed into tables.
"""
import sys,json,math,itertools
from itertools import combinations, product
from math import comb

BLOCK = 32768

BRANCHES = {}


def hit(name):
    BRANCHES[name] = BRANCHES.get(name, 0) + 1


def base(wire):
    return wire if wire >= 0 else ~wire


# ------------------------------------------------------------------ bundled compiler (verbatim logic)
class Diagram:
    def __init__(self):
        self.nodes = [(-1, 0, 0)]
        self.index = {}
        self.memo = {}

    def node(self, level, low, high):
        if low == high:
            return low
        if low < 0:
            return ~self.node(level, ~low, ~high)
        key = level, low, high
        if key not in self.index:
            self.index[key] = len(self.nodes)
            self.nodes.append(key)
        return self.index[key]

    def children(self, wire, level):
        top, low, high = self.nodes[base(wire)]
        if top != level:
            return wire, wire
        return (low, high) if wire >= 0 else (~low, ~high)

    def gate(self, table, left, right):
        if left < 0:
            table = (table >> 2) | ((table & 3) << 2)
            left = ~left
        if right < 0:
            table = ((table & 10) >> 1) | ((table & 5) << 1)
            right = ~right
        if left > right:
            table = (table & 9) | ((table & 2) << 1) | ((table & 4) >> 1)
            left, right = right, left
        if table & 1:
            return ~self.gate(table ^ 15, left, right)
        if left == 0 or left == right:
            return right if table >> (3 if left else 1) & 1 else 0
        if table in (0, 10, 12):
            return {0: 0, 10: right, 12: left}[table]
        key = table, left, right
        if key not in self.memo:
            level = max(self.nodes[left][0], self.nodes[right][0])
            first = self.children(left, level)
            second = self.children(right, level)
            low = self.gate(table, first[0], second[0])
            high = self.gate(table, first[1], second[1])
            self.memo[key] = self.node(level, low, high)
        return self.memo[key]


def threshold(circuit, bits, bound):
    if not bound:
        return -1
    if bound >= 1 << len(bits):
        return 0
    start = (bound & -bound).bit_length() - 1
    flag = bits[start]
    for offset in range(start + 1, len(bits)):
        flag = circuit.gate(8 if bound >> offset & 1 else 14, flag, bits[offset])
    return flag


class Circuit:
    def __init__(self, count):
        self.diagram = Diagram()
        self.count = count
        self.bits = tuple(range(1, (count - 1).bit_length() + 1))
        inputs = [self.diagram.node(pos, 0, -1) for pos in range(len(self.bits))]
        valid = ~threshold(self.diagram, inputs, count)
        self.functions = [0] + [self.diagram.gate(8, bit, valid) for bit in inputs]
        self.wires = {function: index for index, function in enumerate(self.functions)}
        self.nodes = [None] * len(self.functions)

    def gate(self, table, first, second):
        if first < 0:
            table = (table >> 2) | ((table & 3) << 2)
            first = ~first
        if second < 0:
            table = ((table & 10) >> 1) | ((table & 5) << 1)
            second = ~second
        value = self.diagram.gate(table, self.functions[first], self.functions[second])
        target = base(value)
        if target not in self.wires:
            self.wires[target] = len(self.nodes)
            self.nodes.append((table ^ (15 if value < 0 else 0), first, second))
            self.functions.append(target)
        wire = self.wires[target]
        return ~wire if value < 0 else wire

    def size(self, outputs):
        stack = list(map(base, outputs))
        live = set()
        while stack:
            wire = stack.pop()
            if self.nodes[wire] and wire not in live:
                live.add(wire)
                stack.extend(self.nodes[wire][1:])
        return len(live)


def union(circuit, wires):
    bits = list(wires)
    while len(bits) > 1:
        bits = [circuit.gate(14, bits[pos], bits[pos + 1]) if pos + 1 < len(bits) else bits[pos]
                for pos in range(0, len(bits), 2)]
    return bits[0] if bits else 0


def select(circuit, flags, values, width):
    return [union(circuit, (flag for flag, value in zip(flags, values) if (value >> digit) & 1))
            for digit in range(width)]


def subtract(circuit, bits, other):
    result = []
    borrow = 0
    for first, second in zip(bits, other):
        half = circuit.gate(6, first, second)
        result.append(circuit.gate(6, half, borrow))
        low = circuit.gate(8, ~first, second)
        high = circuit.gate(8, ~half, borrow)
        borrow = circuit.gate(14, low, high)
    return result


def divide(circuit, bits, count, width):
    bounds = [pos * width for pos in range(count)]
    marks = [threshold(circuit, bits, bound) for bound in bounds] + [0]
    flags = [circuit.gate(8, left, ~right) for left, right in zip(marks, marks[1:])]
    starts = select(circuit, flags, bounds, (width - 1).bit_length())
    return flags, subtract(circuit, bits, starts)


def rank_build(groups, count, copies):
    """The rank circuit: component flags, role-0/1/2 block flags, degree-3/2/1 position flags."""
    total = comb(groups, 3)
    circuit = Circuit(total * count ** 3 * copies)
    components, index = divide(circuit, circuit.bits, copies, total * count ** 3)
    parts = dict(components=list(components), blocks=[], positions=[])
    for role in range(3):
        flags, index = divide(circuit, index, count, total * count ** (2 - role))
        parts['blocks'].append(list(flags))
    for degree in (3, 2, 1):
        width = groups + degree - 3
        bounds = [comb(pos, degree) for pos in range(degree - 1, width)]
        marks = [threshold(circuit, index, bound) for bound in bounds] + [0]
        flags = [circuit.gate(8, left, ~right) for left, right in zip(marks, marks[1:])]
        parts['positions'].append(list(flags))
        if degree > 1:
            digits = (comb(width - 1, degree - 1) - 1).bit_length()
            starts = select(circuit, flags, bounds, digits)
            index = subtract(circuit, index, starts)
    outputs = parts['components'] + sum(parts['blocks'], []) + sum(parts['positions'], [])
    return circuit, outputs, parts


# ------------------------------------------------------------------ bundled direct-consumer bypass pass
def mapped(wires, literal):
    return wires[literal] if literal >= 0 else ~wires[~literal]


def uses(nodes, outputs):
    terminal = set(map(base, outputs))
    active = set()
    consumers = {}
    stack = list(terminal)
    while stack:
        wire = stack.pop()
        if wire in active or not nodes[wire]:
            continue
        active.add(wire)
        table, left, right = nodes[wire]
        consumers.setdefault(left, []).append((wire, right, (table & 3) ^ (table >> 2)))
        consumers.setdefault(right, []).append(
            (wire, left, ((table ^ (table >> 1)) & 1) | (((table >> 1) ^ (table >> 2)) & 2)))
        stack.extend((left, right))
    return active, consumers


def substitute(nodes, available, consumers):
    edited = set()
    chosen = {}
    for wire, alternative in sorted(available.items()):
        targets = {target for target, other, condition in consumers.get(wire, [])}
        if wire in edited or targets & edited:
            continue
        for target in targets:
            table, left, right = nodes[target]
            if left == wire:
                left = base(alternative)
                if alternative < 0:
                    table = (table >> 2) | ((table & 3) << 2)
            else:
                assert right == wire
                right = base(alternative)
                if alternative < 0:
                    table = ((table & 10) >> 1) | ((table & 5) << 1)
            assert left and right and left != right
            nodes[target] = table, left, right
        chosen[wire] = alternative
        edited.update(targets | {wire})
    return chosen


def prune(circuit, outputs):
    """Direct-consumer bypass rounds (the native board circuit). Returns nodes, rounds."""
    nodes = circuit.nodes.copy()
    values = circuit.functions
    gate = circuit.diagram.gate
    roots = set(map(base, outputs))
    rounds = []

    def unchanged(target, wire, alternative):
        table, left, right = nodes[target]
        first = mapped(values, alternative if left == wire else left)
        second = mapped(values, alternative if right == wire else right)
        return gate(table, first, second) == values[target]

    while True:
        active, consumers = uses(nodes, outputs)
        available = {}
        for wire in sorted(active - roots):
            targets = consumers.get(wire, [])
            if any(condition == 3 for target, other, condition in targets):
                continue
            for candidate in (0, *nodes[wire][1:]):
                for alternative in (candidate, ~candidate):
                    if all(unchanged(target, wire, alternative) for target, other, condition in targets):
                        available[wire] = alternative
                        break
                if wire in available:
                    break
        chosen = substitute(nodes, available, consumers)
        if not chosen:
            break
        hit('rank bypass round applied')
        rounds.append(sorted(chosen.items()))
    for wire in active:
        table, left, right = nodes[wire]
        assert gate(table, mapped(values, left), mapped(values, right)) == values[wire]
    return nodes, rounds


# ------------------------------------------------------------------ netlist
class Net:
    def __init__(self):
        self.nodes = [None]
        self.names = {}

    def input(self, name):
        self.nodes.append(('in', name))
        self.names[name] = len(self.nodes) - 1
        return len(self.nodes) - 1

    def gate(self, table, a, b):
        if a < 0:
            table = (table >> 2) | ((table & 3) << 2)
            a = ~a
        if b < 0:
            table = ((table & 10) >> 1) | ((table & 5) << 1)
            b = ~b
        assert a > 0 and b > 0 and a != b, (a, b)
        self.nodes.append((table, a, b))
        return len(self.nodes) - 1

    def live(self, outputs):
        seen = set()
        stack = [base(o) for o in outputs]
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            nd = self.nodes[u]
            if nd[0] != 'in':
                stack.extend(nd[1:])
        return seen

    def size(self, outputs):
        return sum(1 for u in self.live(outputs) if self.nodes[u][0] != 'in')


def raw(C,O,net,I):
    nodes,_=prune(C,O)
    wire=dict(zip(C.bits,I))
    def lit(w):
        if w<0:return ~lit(~w)
        if w not in wire:
            t,a,b=nodes[w]
            wire[w]=net.gate(t,lit(a),lit(b))
        return wire[w]
    return [lit(w) for w in O]
def build(h,b,d):
    n=math.comb(h,3)*b**3*d
    net=Net()
    I=[net.input(('x',j)) for j in range((n-1).bit_length())]
    Z=[]
    X=I
    values=[]
    bounds=[]
    for k in ([d] if d>1 else [])+[b,b,b]:
        c=Circuit(n)
        n//=k
        flags,rem=divide(c,c.bits,k,n)
        out=emit(c,flags+rem,net,X)
        values.append(out[:k]);X=out[k:]
        bounds.append(len(net.nodes)-1)
    comp=values[0] if d>1 else []
    letters=values[-3:]
    c,_,parts=rank_build(h,1,1)
    flags=emit(c,sum(parts['positions'][::-1],[]),net,X)
    bounds.append(len(net.nodes)-1)
    E=[]
    for g in range(h):
        for a in range(b):
            L=[net.gate(8,flags[r*(h-2)+g-r],letters[r][a]) for r in range(3) if r<=g<r+h-2]
            E.extend(L)
    q=E
    return net,I,Z,q,comp,E,bounds
fixes=[[[450439920, 1818, 1817], [450439920, 1838, 1837], [450439920, 1858, 1857], [450439920, 1878, 1877], [450439920, 1898, 1897], [450439920, 1918, 1917], [450439920, 1938, 1937], [450439920, 1956, 1955], [450439920, 1958, 1957], [450439920, 1976, 1975], [450439920, 1978, 1977], [450439920, 2002, 2296], [450439920, 2018, 2497], [450439920, 2055, 2330], [450439920, 2226, 2469], [450439920, 2252, 2433], [450439920, 2266, 2647], [450439920, 2270, 2449], [450439920, 2298, 2489], [450439920, 2360, 2535], [450439920, 2362, 2538], [450439920, 2363, 2539], [450439920, 2393, 2045], [450439920, 2398, 2052], [4843440, 1383, 1382], [4843440, 1384, 1382], [4843440, 1395, 1394], [4843440, 1396, 1394], [4843440, 1667, 1820], [52080, 740, 739], [52080, 741, 739], [52080, 747, 746], [52080, 748, 746], [52080, 754, 753], [52080, 755, 753], [52080, 761, 760], [52080, 762, 760], [52080, 766, 281], [52080, 768, 767], [52080, 769, 767], [52080, 997, 785], [2916, 91, 46], [324, 65, 31]], [[450439920, 1986, 793], [450439920, 1988, 793], [450439920, 1997, 1171], [450439920, 2058, 2057], [450439920, 2251, 2213], [450439920, 2269, 2268], [450439920, 2357, 1108], [4843440, 1662, 1157], [4843440, 1667, 1279], [52080, 984, 252], [52080, 986, 330]]]
def emit(C,O,net,I):
    tmp=Net()
    bits=[tmp.input(i) for i in C.bits]
    out=raw(C,O,tmp,bits)
    for edits in fixes:
        edit={}
        def copy(n,inputs):
            wire=dict(zip(bits,inputs))
            def lit(w):
                if w<0:return ~lit(~w)
                if w not in wire:
                    if w in edit:wire[w]=lit(edit[w])
                    else:
                        t,a,b=tmp.nodes[w]
                        wire[w]=n.gate(t,lit(a),lit(b))
                return wire[w]
            return [lit(w) for w in out]
        for n,u,v in edits:
            if n!=C.count:continue
            edit[u]=v
            check=copy(C.diagram,C.functions[1:1+len(bits)])
            assert check==[mapped(C.functions,w) for w in O]
        new=Net()
        inputs=[new.input(i) for i in C.bits]
        out=copy(new,inputs);tmp=new
    wire=dict(zip(bits,I))
    for i in range(1+len(bits),len(tmp.nodes)):
        t,a,b=tmp.nodes[i];wire[i]=net.gate(t,wire[a],wire[b])
    return [mapped(wire,w) for w in out]
def ev(t,x,y,mask):
    if t==8:return x&y
    if t==6:return x^y
    if t==14:return x|y
    if t==2:return ~x&y
    if t==4:return x&~y
    return ((~x&~y if t&1 else 0)|(~x&y if t&2 else 0)|(x&~y if t&4 else 0)|(x&y if t&8 else 0))&mask

def server_closed_form(h, b, d, block=BLOCK, grouped=False):
    m = h * b
    T = b * b
    H = (1 << (h - 1)) - 1 - (h - 1) - comb(h - 1, 2)
    shared = sum((h - 1 - j) * ((1 << j) - 1 - j) for j in range(h))
    width = b if grouped else d*m
    banks = h if grouped else 1
    k = h-1 if grouped else h
    z = (width+block-1)//block
    count = T*banks*z
    assert not grouped or d==1
    if h >= 3:
        hit('clique of two selected symbols is a raw record')
    if H > 0:
        hit('clique extended by its highest star')
    if shared > 0:
        hit('setup value shared (star swap)')
    return dict(S=(T*banks*(1<<k)-1)*z*block+width, B=count, R=count, U=T * d * m, GA=(T - 1) * d * m,
                GP=d * T * (2 * m * H - shared), Cq=m, Ca=d * m)


def recon_closed_form(h, b, d):
    m = h * b
    return d * (3 * m - 1) + d + (d - 1)


def build_preprocess(net, h, b, d, dbwires):
    """Gate-level preprocessing on a Net. dbwires: dict record-key -> input node.
    Returns rows[tile][key] = list of d*m literals (0 means constant-zero stored bit), and gate count.
    Clique(S) = Clique(S - top) xor Star(top, S - top); Star(top, L) = Star(top, L - maxL) xor raw(top, maxL);
    common gates (identical data support) are built once."""
    m = h * b
    tl = tiles(h, b)
    memo = {}

    def xor(x, y, support):
        key = frozenset(support)
        if key not in memo:
            memo[key] = net.gate(6, x, y)
        else:
            hit('setup value shared (star swap)')
        return memo[key]

    rows = []
    for T, letters in enumerate(tl):
        sym = [g * b + letters[g] for g in range(h)]
        table = [[0] * (d * m) for _ in range(1 << h)]
        for c in range(d):
            for t in range(m):
                gt = t // b
                active = [g for g in range(h) if g != gt]

                def raw(g1, g2):
                    return dbwires[c, tuple(sorted((t, sym[g1], sym[g2])))]

                star = {}
                clique = {}

                def get_star(top, L):
                    if len(L) == 1:
                        return raw(top, L[0]), {(top, L[0])}
                    k = (top, L)
                    if k not in star:
                        w0, s0 = get_star(top, L[:-1])
                        s = s0 | {(top, L[-1])}
                        sup = {tuple(sorted((t, sym[x], sym[y]))) for x, y in s}
                        star[k] = (xor(w0, raw(top, L[-1]), {(c,) + r for r in sup}), s)
                    return star[k]

                def get_clique(S):
                    if len(S) < 2:
                        return 0, set()
                    if len(S) == 2:
                        hit('clique of two selected symbols is a raw record')
                        return raw(S[0], S[1]), {(S[0], S[1])}
                    if S not in clique:
                        w0, s0 = get_clique(S[:-1])
                        w1, s1 = get_star(S[-1], S[:-1])
                        s = s0 | s1
                        sup = {tuple(sorted((t, sym[x], sym[y]))) for x, y in s}
                        hit('clique extended by its highest star')
                        clique[S] = (xor(w0, w1, {(c,) + r for r in sup}), s)
                    return clique[S]

                for key in range(1 << h):
                    S = tuple(g for g in active if key >> g & 1)
                    table[key][c * m + t] = get_clique(S)[0]
        rows.append((sym, table))
    return rows


def keys_of(sym, query_bits):
    return sum(query_bits[s] << g for g, s in enumerate(sym))


def build_answer(net, rows, readwires):
    """Answer fold: answer[k] = XOR over tiles (tile order) of read wire k. readwires[T] = list of d*m nodes."""
    L = len(readwires[0])
    out = []
    for k in range(L):
        acc = readwires[0][k]
        for T in range(1, len(readwires)):
            acc = net.gate(6, acc, readwires[T][k])
        out.append(acc)
    return out


def build_reconstruction(net, h, b, d, A1, A2, E, comp):
    """D = A1 xor A2; G = D and E; chain XOR per component in coordinate order; AND component flag;
    XOR over components in order."""
    m = h * b
    terms = []
    for c in range(d):
        acc = None
        for t in range(m):
            dlt = net.gate(6, A1[c * m + t], A2[c * m + t])
            gt = net.gate(8, dlt, E[t])
            acc = gt if acc is None else net.gate(6, acc, gt)
        terms.append(net.gate(8, acc, comp[c]))
    out = terms[0]
    for x in terms[1:]:
        out = net.gate(6, out, x)
    return out


def tiles(h,b):
    assert h<=b+1 and all(b%j for j in range(2,math.isqrt(b)+1))
    return [tuple(v if g==b else (u+g*v)%b for g in range(h)) for u in range(b) for v in range(b)]

def records(h,b,d):
    out=[]
    for c in range(d):
        for L in product(range(b),repeat=3):
            for k in range(2,h):
                for j in range(1,k):
                    for i in range(j):
                        out.append((c,(i*b+L[0],j*b+L[1],k*b+L[2])))
    return out

def simulate(net,X,O,M):
    V=[0]+list(X)
    for t,a,b in net.nodes[len(V):]:V.append(ev(t,V[a],V[b],M))
    return [mapped(V,w)&M for w in O]

def server_test(h,b,d,all_masks):
    m=h*b;T=b*b
    rec=records(h,b,d)
    n=len(rec)
    M=(1<<n)-1
    S=server_closed_form(h,b,d)
    P=Net()
    rows=build_preprocess(P,h,b,d,{a:P.input(i) for i,a in enumerate(rec)})
    all_out=[v for sym,L in rows for row in L for v in row if v]
    assert P.size(all_out)==len(P.nodes)-1-n==S['GP']
    values=[0]+[1<<i for i in range(n)]
    for t,x,y in P.nodes[n+1:]:
        assert t==6
        values.append(values[x]^values[y])
    assert len(set(values))==len(values)
    F=Net()
    A=build_answer(F,rows,[[F.input((j,i)) for i in range(d*m)] for j in range(T)])
    assert F.size(A)==S['GA']
    V=Net()
    def inputs(k):return [V.input(len(V.nodes)) for _ in range(k)]
    R=build_reconstruction(V,h,b,d,inputs(d*m),inputs(d*m),inputs(m),inputs(d))
    assert V.size([R])==recon_closed_form(h,b,d)
    if not all_masks:return n,S['GP']
    answers=[]
    for q in range(1<<m):
        X=[values[v] for sym,L in rows for v in L[sum(((q>>a)&1)<<g for g,a in enumerate(sym))]]
        actual=simulate(F,X,A,M)
        expect=[0]*(d*m)
        for i,(c,(x,y,z)) in enumerate(rec):
            if q>>x&1 and q>>y&1:expect[c*m+z]|=1<<i
            if q>>x&1 and q>>z&1:expect[c*m+y]|=1<<i
            if q>>y&1 and q>>z&1:expect[c*m+x]|=1<<i
        assert actual==expect
        answers.append(actual)
    # All basis databases as parallel bit lanes. Evaluate every target at four masks.
    for j,(c,triple) in enumerate(rec):
        e=sum(1<<a for a in triple)
        flags=[M*int(i in triple) for i in range(m)]+[M*int(i==c) for i in range(d)]
        for q in (0,e,(1<<m)-1,(j*1237+1021)%(1<<m)):
            assert simulate(V,answers[q]+answers[q^e]+flags,[R],M)==[1<<j]
    return n,S['GP']

def check_query(h,a,d):
    net,I,Z,q,C,U,bounds=build(h,a,d)
    rec=records(h,a,d)
    n=len(rec);M=(1<<n)-1
    assert len(net.live(q+C))==len(net.nodes)-1
    X=[sum(((j>>i)&1)<<j for j in range(n)) for i in range(len(I))]
    expected=[]
    for g in range(h):
        for v in range(a):
            for r in range(3):
                if r<=g<r+h-2:
                    expected.append(sum((A[r]==g*a+v)<<j for j,(_,A) in enumerate(rec)))
    if d>1:expected.extend(sum((r==c)<<j for j,(r,_) in enumerate(rec)) for c in range(d))
    assert simulate(net,X,U+C,M)==expected
    return n,net.size(U+C)

import random
def samples(h,b,d):
    N=math.comb(h,3)*b**3*d
    rng=random.Random(88)
    X={rng.randrange(N) for i in range(8192)}
    u=N
    for k in [d,b,b,b]:
        n=u;u//=k
        for j in range(k+1):
            c=j*u
            for i in range(n.bit_length()):
                t=1<<i
                for x in [c-1,c,c-t,c+t,(c//t)*t,(c//t+1)*t-1,c^t,(c-1)^t,((c//t)^1)*t,((c//t)^1)*t+t-1]:
                    if 0<=x<n:X.add(x+n*rng.randrange(N//n))
    for j in range(u):
        for a in range(4):X.add(j+u*rng.randrange(N//u))
    for i in range(h-2):
        j=math.comb(i+2,3)+math.comb(i+1,2)+i
        for z in range(b):X.add(j+u*(z*b*b+((z+1)%b)*b+(z+2)%b))
    S=sorted(X);rng.shuffle(S)
    return S

def scan(h,b,d,part=0):
    net,I,Z,Q,C,E,_=build(h,b,d)
    n=len(I)+len(Z)+1
    G=net.nodes
    assert len(net.live(Q+C))==len(G)-1
    out=set(map(base,Q+C))
    fan=[[] for _ in G]
    for i in range(n,len(G)):
        for a in G[i][1:]:fan[a].append(i)
    S=samples(h,b,d)
    rng=random.Random(253)

    groups=[]
    for l,r in [(0,384),(384,4096),(4096,len(S))]:
        J=S[l:r]
        mask=(1<<len(J))-1
        V=[0]+[sum(((x>>i)&1)<<j for j,x in enumerate(J)) for i in range(len(I))]
        V.extend(rng.getrandbits(len(J)) for z in Z)
        for t,a,b in G[n:]:V.append(ev(t,V[a],V[b],mask))
        groups.append((V,mask))
    failures=[]
    cuts=(n,n+(len(G)-n)//4,len(G))
    first,last=cuts[part:part+2]
    for g in range(first,last):
        reach={g};seq=[g]
        for u in seq:
            for a in fan[u]:
                if a not in reach:reach.add(a);seq.append(a)
        seq=sorted(seq[1:])
        candidates=None
        for V,mask in groups:
            A={g:V[g]^mask}
            obs=mask if g in out else 0
            for u in seq:
                t,a,b=G[u]
                if a in A or b in A:
                    v=ev(t,A.get(a,V[a]),A.get(b,V[b]),mask)
                    if v!=V[u]:
                        A[u]=v
                        if u in out:obs|=v^V[u]
            if not obs:continue
            x=V[g]&obs;z=x^obs
            if candidates is None:
                candidates=[]
                for j,v in enumerate(V):
                    a=v&obs
                    if a==x and j not in reach:candidates.append(j)
                    elif a==z and j not in reach:candidates.append(~j)
            else:
                candidates=[w for w in candidates if (V[w] if w>=0 else ~V[~w])&obs==x]
            if not candidates:break
        if candidates!=[]:failures.append((g,candidates))

    assert failures==[],failures[:4]
    return dict(gates=len(G)-n,part_gates=last-first,executions=len(S),survivors=len(failures))
def small_case_test():
    check=check_query(4,9,1)
    extra=check_query(5,5,D)
    server=server_test(4,3,3,True)
    shared=server_test(5,5,3,False)
    assert all(BRANCHES[x] for x in ['rank bypass round applied','setup value shared (star swap)'])
    return dict(passed=True,native_scan=scan(H,A,D),query=check,extra=extra,server=server,setup=shared,masks=4096)

from collections import Counter
def histogram(h,b,Q,c):
    # Count by number of present groups. Two erased coordinates fix a line.
    delta=Q-b
    pairs={}
    for g in range(h):
        for j in range(g):
            inv=pow(g-j,-1,Q)
            for x in range(delta):
                top=x+c*g*g
                for y in range(delta):
                    v=(top-y-c*j*j)*inv%Q
                    key=v*Q+(top-g*v)%Q
                    pairs[key]=pairs.get(key,0)+1
    counts=Counter(pairs.values())
    f=[0]*(h+1)
    for i in range(2,h+1):
        f[h-i]=counts[comb(i,2)]
    f[h-1]=delta*Q*h-sum((h-r)*f[r] for r in range(h-1))
    f[h]=Q*Q-sum(f)
    assert sum(counts.values())==sum(f[:-2])
    assert min(f)>=0 and not f[1] and not f[2]
    return f

def sparse_side(h,b,d,Q,c,grouped):
    m=h*b
    width=b if grouped else d*m
    z=(width+BLOCK-1)//BLOCK
    f=histogram(h,b,Q,c)
    T=sum(f[3:])
    assert T>1 and (not grouped or d==1)
    def H(r):return (1<<r)-1-r-comb(r,2)
    GP=blocks=0
    for r in range(3,h+1):
        shared=sum((r-1-j)*((1<<j)-1-j) for j in range(r))
        GP+=f[r]*d*(2*b*(r*H(r-1)+(h-r)*H(r))-shared)
        blocks+=f[r]*z*((r*(1<<(r-1))+(h-r)*(1<<r)) if grouped else (1<<r))
    reads=T*z*(h if grouped else 1)
    return dict(S=(blocks-z)*BLOCK+width,R=reads,B=reads,U=T*d*m,GA=(T-1)*d*m,
                GP=GP,Cq=m,Ca=d*m)

K,H,A,e,D,mode,Q,c=24,16,93,17,1,'groups',12189703,0

def native_points():
    p=1<<e
    h,a,b,d=H,A,A*p,D
    m=h*b
    N=comb(h,3)*b**3*d
    assert N>=10**K and h<=Q and Q>b and all(Q%j for j in range(2,math.isqrt(Q)+1))
    net,I,Z,q,C,U,bounds=build(h,a,d)
    assert len(net.live(q+C))==len(net.nodes)-1
    prefix=net.size(q+C)
    G=prefix+3*(2*p-4)+6*(h-2)*b
    side=sparse_side(h,b,d,Q,c,mode=='groups')
    gr=3*m-1 if d==1 else recon_closed_form(h,b,d)
    return [dict(n0=N,params=dict(k=K,h=h,a=a,e=e,b=b,d=d,Q=Q,c=c,I=prefix),servers=[side,side.copy()],GQ=G,
                 GR=gr,kc='perfect',kp='perfect')]

def nominations():return []

def details(k):
    assert k==K
    x=native_points()[0]
    a=x['servers'][0]
    side=[str(a[j]) for j in 'S R B U GA GP Cq Ca'.split()]
    p=dict(id='sparse-tiles-'+str(k),n0=str(x['n0']),s1=side,s2=side,gq=str(x['GQ']),gr=str(x['GR']),kc='p',kp='p')
    S=a['S']
    r=dict(S=S,P=S+a['GP'],W=32768*a['R']+a['GA'],C=a['Cq']+a['Ca'],L=x['GQ']+x['GR'])
    return p,{k:str(v) for k,v in r.items()}

if __name__=='__main__':
    opt=json.load(sys.stdin)
    assert opt['k']==K
    if opt['mode']=='small_case_test':print(json.dumps(small_case_test()))
    else:
        assert opt['mode']=='size'
        scan(H,A,D,1)
        print(json.dumps([dict(point=native_points()[0],scores=details(K)[1])]))
