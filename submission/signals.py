"""Independent eleven-label signal separation and raw answer cross-check.
Use python3 -I -B signals.py from the submission directory.
This finite auxiliary example is independent of all native cost calculations.
"""
from pathlib import Path
from random import Random
from collections import defaultdict
from functools import cache,reduce
from itertools import combinations
from operator import or_
from math import comb
import sys,runpy
c=runpy.run_path(str(Path(__file__).with_name("costs.py")));h=11
D,V=c['schedule']()
frequency=defaultdict(int)
for m,r in D.items():
 if len(m)==5:
  for head,ans in r:
   for a in ans:frequency[a]+=1
assert len(frequency)==55 and min(frequency.values())>=2
print('minimum quintic count',min(frequency.values()))
L,B,deep=c['levels']()
records=[c['roles'](t) for t in combinations(range(h),10)]
# Assignment j occupies bit j. The parity of a table response is a
# linear combination of one or two data bits at this height.
size=2048
ones=(1<<size)-1
rng=Random(872)
signatures=set()
cnt=0
def gate(t,a,b,x=0,y=0):
 global cnt
 if not t:v=0
 elif t in (1,2):v=rng.getrandbits(size)
 elif t==3:v=(a&b)^(x&y)
 elif t==5:v=a|b
 elif x:v=a^b
 else:v=a&(ones^b if y else b)
 # Complementary vectors share a key. Equality of functions would imply
 # equality of the keys for every possible choice of the assignments.
 z=min(v,ones^v)%((1<<61)-1)
 assert z not in signatures,(cnt,t)
 signatures.add(z)
 cnt+=1
 return v
gate(0,0,0)
Q={u:gate(1,0,0) for u in combinations(range(h),2)}
db=[gate(2,0,0) for r in records]
@cache
def where(i,mask):
 return tuple(sorted(records[i][t] for t in range(10) if mask>>t&1))
@cache
def fixed(i,d):
 return tuple(v for j,v in enumerate(records[i]) if not d>>j&1)
@cache
def fibres(d):
 x=defaultdict(int)
 for i,v in enumerate(records):x[fixed(i,d)]|=1<<i
 return tuple(x.values())
@cache
def first(s):return (s&-s).bit_length()-1
def fold(inputs,t):
 z=inputs[0]
 for j in inputs[1:]:z=gate(t,z,j,1)
 return z
def merge(w,d):
 v=defaultdict(list)
 for s,z in w.items():v[fixed(first(s),d)].append(z)
 return {a:fold(v[fixed(first(a),d)],4) for a in fibres(d)}
@cache
def key(i,mask):
 return Q[where(i,mask)]
full={};pivot={};reads=[]
for f,b in c['MODEL'].first.items():
 v={}
 for s in fibres(b):
  pairs=[(db[i],key(i,f)) for i in range(len(records)) if s>>i&1]
  assert len(pairs)<3
  v[s]=gate(3,*pairs[0],*(pairs[1] if len(pairs)>1 else (0,0)))
  reads.append(v[s])
 pivot[f]=v
 full[f]=merge(v,f)
cells={}
for p,drops in L.items():
 f,g=c['start'](*p)
 v={}
 if p in c['SHORT'] and p[0] in pivot and p[1] in pivot and p not in c['REVERSE'] and (p[0]&p[1]) in (128,256,512):
  d=c['MODEL'].first[f]|c['MODEL'].first[g]
  for fibre in fibres(d):
   options=[[(z,s,a) for s,z in pivot[t].items() if s&fibre] for t,a in [(f,g),(g,f)]]
   for z,s,a in min(options,key=len):v[s]=gate(4,z,key(first(s),a))
 else:
  for s,z in (pivot[f] if p in c['SHORT'] else full[f]).items():v[s]=gate(4,z,key(first(s),g))
 for d in drops:
  cells[p+(d,)]=merge(v,d)
  if p in c['SHORT']:v=cells[p+(d,)]
for k in sorted(B):
 v={s:gate(4,z,key(first(s),k[3])) for s,z in cells[k[:3]].items()}
 cells[k]=merge(v,k[4])
for p in sorted(deep):
 d=p[0]|p[1];x=L[p][0]
 alt=cells[p+(L[p][1],)] if len(L[p])==2 else {}
 v={}
 for fibre in fibres(d):
  if fibre in alt:v[fibre]=alt[fibre];continue
  parts=[s for s in cells[p+(x,)] if s&fibre]
  if alt and len(parts)>1:
   j=(x^p[0]).bit_length()-1
   coords=lambda s:{r[j] for i,r in enumerate(records) if s>>i&1}
   single=next((s for s in parts if len(coords(s))>1),None)
   if single is not None:parts.remove(single);parts.insert(0,single)
   else:
    other=next(s for s in parts if coords(s)!=coords(parts[0]))
    parts.remove(other);parts.insert(1,other)
  v[fibre]=fold([cells[p+(x,)][s] for s in parts],4)
 cells[p]=v
pure={}
def helpers(t):
 if t not in pure:
  if len(t)==2:
   y,z=map(Q.get,t)
   pure[t]=gate(5,y,z),gate(6,y,z,1)
  else:
   a,b=helpers(t[:2]);x=Q[t[2]]
   pure[t]=gate(7,x,a,0,1),gate(7,x,b,0,1)
 return pure[t]
terms=defaultdict(list)
terminal=0
for m,r in D.items():
 seen={}
 allA=[u for k,a in r for u in a]
 singles=sum(u.bit_count()==1 for u in allA)
 for k,a in r:
  w=c['tail'](m,k)
  for s,z in cells[V.get(m,k)].items():
   i=first(s)
   if s not in seen:
    t=tuple(sorted((where(i,e) for e in w),key=lambda e:e[::-1]))
    a0,b0=helpers(t)
    q1=gate(8,z,a0,0,int(len(t)==3));q2=gate(8,z,b0,0,int(len(t)==3))
    seen[s]=gate(9,q1,q2,1)
   for u in a:
    exclusive=(len(m)==5 and (len(allA)==1 or (u.bit_count()==1 and singles==1)))
    terms[where(i,u)].append((5-len(m),i,m,seen[s],exclusive))
 terminal+=len(seen)
A={}
for key0,w in terms.items():
 w.sort()
 leader=next(u for u in w if u[-1])
 w.remove(leader)
 # The first two summands are quintics from the least record supplying this coordinate.
 assert w[0][0]==0 and leader[1]==w[0][1] and leader[2]!=w[0][2]
 A[key0]=fold([leader[3]]+[u[3] for u in w],10)
out=[]
for t in Q:
 out.append(gate(11,A[t],gate(11,A[t[:1]],A[t[1:]],1),1))

main,total=c['stages'](h)
assert len(reads)==120 and total==terminal
G=120+main-6*sum(c['saved'](h))+3*total+2*len(pure)-h+len(Q)
assert cnt==1+len(Q)+len(db)+len(reads)+G

# Form the defining row sums directly on the very same database and query.
# Every compressed answer must agree with the compiled DAG.
expected=defaultdict(int)
for i in range(len(records)):
 for m,r in D.items():
  v=db[i]
  for a in m:v&=Q[where(i,a)]
  for p,dest in r:
   for u in dest:expected[where(i,u)]^=v
for t,w in zip(Q,out):assert w==expected[t]^expected[t[:1]]^expected[t[1:]]
print(dict(inputs=size,signals=cnt,distinct=len(signatures),answers=len(out),gates=G,read_bits=len(reads)))
