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

def ranks(h,b):
    return math.comb(h+1,3)*b-math.comb(h,2)

def upper(h,b):
    S=ranks(h,b)
    c=Circuit(S)
    Z,X=divide(c,c.bits,b,math.comb(h+1,3))
    positions=[]
    for p in (3,2,1):
        width=h+1+p-3
        starts=[math.comb(j,p) for j in range(p-1,width)]
        marks=[threshold(c,X,w) for w in starts]+[0]
        flags=[c.gate(8,a,~v) for a,v in zip(marks,marks[1:])]
        positions.append([0]*(p-1)+flags+[0]*(3-p))
        if p>1:
            digits=(math.comb(width-1,p-1)-1).bit_length()
            X=subtract(c,X,select(c,flags,starts,digits))
    K,J,I=positions
    split=b//2
    B=K[h]
    left=c.gate(8,B,union(c,Z[:split]))
    right=c.gate(8,B,~left)
    G0=[union(c,[c.gate(8,I[g],~right),c.gate(8,J[g],right)]) for g in range(h)]
    G1=[union(c,[c.gate(8,J[g],~left),c.gate(8,I[g],left)]) for g in range(h)]
    G2=[union(c,[K[g],c.gate(8,I[g],right),c.gate(8,J[g],left)]) for g in range(h)]
    direct=[c.gate(8,v,~B) for v in Z]
    delta=[c.gate(8,B,c.gate(14,Z[j],Z[j+split])) for j in range(split)]
    return c,G0+G1+G2+direct+delta

def radices(d):
    factors=[]
    for a in range(2,d+1):
        while d%a==0:
            factors.extend([a]*3)
            d//=a
    return factors

def build(h,b,d):
    n=ranks(h,b)*b*b*d**3
    net=Net()
    I=[net.input(('x',j)) for j in range((n-1).bit_length())]
    Z=[]
    X=I
    values=[]
    bounds=[]
    for k in radices(d)+[b,b]:
        c=Circuit(n)
        n//=k
        flags,rem=divide(c,c.bits,k,n)
        out=emit(c,flags+rem,net,X)
        values.append(out[:k]);X=out[k:]
        bounds.append(len(net.nodes)-1)
    comp=sum(values[:-2],[])
    A,F=values[-2:]
    c,O=upper(h,b)
    flags=emit(c,O,net,X)
    bounds.append(len(net.nodes)-1)
    direct=flags[3*h:3*h+b]
    delta=flags[3*h+b:]
    M=[]
    for i in range(b):
        v=direct[i]
        for j,y in enumerate(delta,1):
            v=net.gate(6,v,net.gate(8,y,A[(i-j)%b]))
        M.append(v)
    letters=[A,M,F]
    E=[]
    for g in range(h):
        for a in range(b):
            L=[net.gate(8,flags[r*h+g],letters[r][a]) for r in range(3)]
            E.extend(L)
    q=E
    return net,I,Z,q,comp,E,bounds
fixes=[[[1866375, 403, 216], [1866375, 404, 216], [8295, 631, 24], [8295, 643, 67]], [[1866375, 404, 403]], [[130, 74, 56], [130, 132, 12], [130, 136, 16]], [[90, 55, 37]]]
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

def simulate(net,X,O,M):
    V=[0]+list(X)
    for t,a,b in net.nodes[len(V):]:V.append(ev(t,V[a],V[b],M))
    return [mapped(V,w)&M for w in O]

def labels(h,a,d):
    rec=[]
    for c in range(d**3):
        for x in range(a):
            for z in range(a):
                for digit in range(a):
                    for k in range(h+int(digit<a-1)):
                        for j in range(k):
                            for i in range(j):
                                if k<h:T=(i*a+x,j*a+digit,k*a+z)
                                else:
                                    g,u=(i,j) if digit<a//2 else (j,i)
                                    T=(g*a+x,g*a+(x+1+digit%(a//2))%a,u*a+z)
                                rec.append((c,T))
    assert len(set((c,tuple(sorted(T))) for c,T in rec))==len(rec)==d**3*(comb(h*a,3)-h*comb(a,3))
    return rec

def check_query(h,a,d):
    net,I,Z,q,C,U,bounds=build(h,a,d)
    rec=labels(h,a,d)
    n=len(rec);M=(1<<n)-1
    assert len(net.live(U+C))==len(net.nodes)-1
    X=[sum(((j>>i)&1)<<j for j in range(n)) for i in range(len(I))]
    Y=[sum((T[r]==g)<<j for j,(_,T) in enumerate(rec)) for g in range(h*a) for r in range(3)]
    w=d**3
    for k in radices(d):
        w//=k
        Y.extend(sum(((index//w)%k==j)<<i for i,(index,_) in enumerate(rec)) for j in range(k))
    assert simulate(net,X,U+C,M)==Y
    return n,net.size(U+C)

import random
def samples(h,b,d):
    N=ranks(h,b)*b*b*d**3
    rng=random.Random(88)
    X={rng.randrange(N) for i in range(8192)}
    u=N
    for k in radices(d)+[b,b]:
        n=u;u//=k
        for j in range(k+1):
            c=j*u
            for i in range(n.bit_length()):
                t=1<<i
                for x in [c-1,c,c-t,c+t,(c//t)*t,(c//t+1)*t-1,c^t,(c-1)^t,((c//t)^1)*t,((c//t)^1)*t+t-1]:
                    if 0<=x<n:X.add(x+n*rng.randrange(N//n))
    for j in range(u):
        X.add(j+u*rng.randrange(N//u))
    L=math.comb(h+1,3)
    for a in range(b):
        for z in range(b-1):
            x=z*L+math.comb(h,3)+(a+z)%math.comb(h,2)
            X.add(x+u*(a*b+(a+z)%b))
    S=sorted(X);rng.shuffle(S)
    return S

def scan(h,b,d,part):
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
    values={}
    for j in range(len(G)):
        values.setdefault(tuple(V[j] for V,mask in groups),[]).append(j)
    failures=[]
    cuts=(n,len(G)) if parts==1 else (n,n+(len(G)-n)//4,len(G))
    begin,end=cuts[part:part+2]
    for g in range(begin,end):
        reach={g};seq=[g]
        for u in seq:
            for a in fan[u]:
                if a not in reach:reach.add(a);seq.append(a)
        if g in out:
            for key in (tuple(V[g] for V,mask in groups),tuple(V[g]^mask for V,mask in groups)):
                assert all(j in reach for j in values.get(key,[])),g
            continue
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
    return dict(gates=len(G)-n,checked=end-begin,start=begin,executions=len(S),survivors=len(failures))
def small_case_test():
    check=check_query(5,5,3)
    extra=check_query(5,7,1)
    assert extra[0]==(comb(35,3)-5*comb(7,3))
    return dict(passed=True,native_scan=scan(H,A,D,0),query=check,extra=extra)

K,H,A,e,D,t,Q,c,parts=24,15,15,15,25,819229,12288011,73,1

def side(h,a,p,R,Q,c):
    d=1
    b=a*p;m=h*b
    z=(d*m+BLOCK-1)//BLOCK
    w=(d*(m-b)+BLOCK-1)//BLOCK
    f=histogram(h,b,Q,c)
    T=sum(f[3:])
    assert T>1
    def L(r):return (1<<r)-1-r-comb(r,2)
    gp=blocks=0
    for r in range(3,h+1):
        shared=sum((r-1-j)*((1<<j)-1-j) for j in range(r))
        gp+=f[r]*d*(2*(r*p*L(r-1)+(m-r*p)*L(r))-shared)
        blocks+=f[r]*z*(1<<r)
    g=histogram(a,p,R,c)
    J=h*sum(g[3:])
    gp+=2*h*(m-b)*sum(g[j]*L(j) for j in range(3,a+1))
    blocks+=h*w*sum(g[j]*(1<<j) for j in range(3,a+1))
    reads=T*z+J*w
    U=m*T+(m-b)*J
    return dict(S=(blocks-w)*BLOCK+m-b,R=reads,B=reads,U=U,GA=U-m,GP=gp,Cq=m,Ca=m)

def native_points():
    p=D<<e;h,a,d=H,A,D
    b=a*p;m=h*b
    N=(comb(h*a,3)-h*comb(a,3))*p**3
    assert a%2==1 and e>=2 and N>=10**K and h<=Q and Q>b and t>p and t>=a
    for prime in (Q,t):assert all(prime%j for j in range(2,math.isqrt(prime)+1))
    net,I,Z,q,C,U,bounds=build(h,a,d)
    assert len(net.live(q+C))==len(net.nodes)-1
    prefix=net.size(q+C)
    u=1<<e
    G=prefix+3*(2*u-4)+6*m
    for j in radices(d)[::3]:
        u*=j
        G+=3*u
    assert u==p
    srv=side(h,a,p,t,Q,c)
    gr=3*m-1
    return [dict(n0=N,params=dict(k=K,h=h,a=a,e=e,b=b,d=d,R=t,Q=Q,c=c,I=prefix),servers=[srv,srv.copy()],GQ=G,
                 GR=gr,kc='perfect',kp='perfect')]

def nominations():return []

def details(k):
    assert k==K
    x=native_points()[0]
    a=x['servers'][0]
    side=[str(a[j]) for j in 'S R B U GA GP Cq Ca'.split()]
    p=dict(id='nested-'+str(k),n0=str(x['n0']),s1=side,s2=side,gq=str(x['GQ']),gr=str(x['GR']),kc='p',kp='p')
    S=a['S']
    r=dict(S=S,P=S+a['GP'],W=32768*a['R']+a['GA'],C=a['Cq']+a['Ca'],L=x['GQ']+x['GR'])
    return p,{k:str(v) for k,v in r.items()}

if __name__=='__main__':
    opt=json.load(sys.stdin)
    assert opt['k']==K
    if opt['mode']=='small_case_test':print(json.dumps(small_case_test()))
    else:
        assert opt['mode']=='size'
        if parts>1:scan(H,A,D,parts-1)
        print(json.dumps([dict(point=native_points()[0],scores=details(K)[1])]))
