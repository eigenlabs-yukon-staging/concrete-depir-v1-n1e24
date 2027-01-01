# Ten-position pair retrieval with incident-pair answers

## Claim and scope

This is one native tuple and one pad conversion at 10^24 bits. The protocol has two noncommunicating servers, one round, no client hint or preprocessing advice, perfect individual privacy and zero error. Put w = 32,768, n₀ = binom(h,10) and Q = binom(h,2).

    h=1143,k=24,n0=1008215791591192590877758,w=32768

|quantity|value|
|---|---:|
|S|999,999,999,999,999,999,468,011,521|
|R|35,139,210,476,457,929,169|
|B|35,139,210,476,457,929,169|
|U|1,151,361,612,108,220,075,606,719|
|GP|995,542,905,527,970,846,082,326,957|
|GA|1,578,949,081,499,435,826,337,523|
|Cq|652,653|
|Ca|652,653|
|GQ|2,260,584|
|GR|1,957,958|
|W|2,730,390,730,392,009,249,347,315|
|C|1,305,306|
|L|4,218,542|
|P|1,995,542,905,527,970,845,550,338,478|

The servers have identical resource counts. B and U are upper bounds. The other native counts are exact including repeated reads. W = wR + GA, P = S + GP, C = 2Q and L = GQ + GR. All arithmetic for the deployed protocol is on bits. Procedures identifying gates or checking the public schedule in costs.py are compiler operations.

The local row identity, projections and base layout develop our team's earlier ten-cascade and ten-triad work. We give every definition here. We change the order of six contractions on selected cells, discard 116 third multiplications shared by the previous schedule, use a different Boolean realization for every terminal, fold singleton answers into pairs and use a shared Pascal decoder. The latter also occurs in our nine-position Pascal work. No earlier verdict, computation or theorem is assumed.

## Relationship to published PIR constructions

**Two-server cancellation.** Chor, Goldreich, Kushilevitz and Sudan, [Private Information Retrieval](https://web.cs.ucla.edu/~miodrag/cs259-security/chor95private.pdf), JACM 45(6), 1998, §3.3, use the codewords 000 and 111 for the three-axis cube. In binary design notation the slice calculation is the cyclic sum of λ₁y₂y₃. Under y→y+λ each mixed term occurs twice and the three copies of λ₁λ₂λ₃ sum to one copy. We retain uniform masking and cancellation. Here a record is an unordered ten-set, query entries index pairs, their shifts are products of two membership bits, and the server polynomials have degrees four and five. The cancellation check is over all ten local labels. Neither a three-axis partition nor an eight-subcube simulation is needed.

**Binary design.** The closest algebraic framework is Seyoon Ragavan, [Doubly-Efficient 2-Server PIR with Quasi-Polylogarithmic Communication](https://hexagonmath.org/pdf/2612.01006v3), Hexagon 2612.01006v3, December 2026, §§2 and 4–5. In that language take ten positions, query width two and answer width at most two. For each local destination a use the polynomial f_a(y) whose monomials are the rows with destination a. The design is the sum of λ^a f_a(y). The required shift identity is exactly the coefficient test below. This instantiates the design principle with a fixed explicit table. The manuscript's growing family uses a cycle lift (Lemma 4.7) and lowering (Proposition 5.7). Our verification derives every coefficient from the 7,655 representatives and needs neither operation. Here an unordered pair of ground labels has just one bit shared across all records and all role assignments. The nine incident copies of a selected singleton allow its absorption into pair replies. The resulting per-server traffic is exactly twice binom(h,2) bits at binom(h,10) records. The communication formula scales as the fifth root of that record count for fixed ten-position designs. We make no quasi-polylogarithmic claim.

**Preprocessing.** Beimel, Ishai and Malkin, [Reducing the Servers’ Computation in Private Information Retrieval: PIR with Preprocessing](https://doi.org/10.1007/s00145-004-0134-y), Journal of Cryptology 17, 125–151 (2004), study prior database-dependent storage for reducing server work. Here each precomputed item is a parity for a particular chunk of a legal pivot list. A stripe reads many such parities using one common key. Public chunk lengths, aligned 32,768-bit addresses, repeated reads and the subsequent contraction gates all enter this specific cost calculation. We import no work estimate or optimality assertion from the literature.

### Proof structure

* The protocol section proves correctness and privacy for arbitrary coins and data by one finite coefficient identity. The rank of the local logical differences is used only for wire separation.
* Pascal routing specifies the index bijection, gives a procedure-defined client count and proves the routing gates are observable. Reconstruction is treated in section 2 of wires.md.
* Table construction and Compiled contractions specify the entire server circuit. Exact finite counts proves the two projection formulas. These sections together account for every term in the native costs.
* The accompanying wires.md is the remainder of this proof. Sections 3 and 4 establish output visibility. Sections 5 through 8 cover read positions and data signals, and section 9 handles query-only gates.
* The finite procedures are in costs.py. The additional checks.md reports the finite witnesses, the direct small-geometry enumeration and the independent signal comparison in signals.py.

## Protocol

A database position is a ten-set of labels from 0 to h−1. The next section specifies the exact index ordering. For target H compute its membership vector and unordered pair flags E. Choose Q independent uniform bits Y. The first query is Y and the second is Y XOR E, both in lexicographic pair order. Either query is jointly uniform on its full domain for every valid target. Neither server uses coins.

Split each increasing record D into a triple, one label b and two triples. Within a triple choose the parity outlier as pivot, or the least label when all parities agree. Write the pivot first, then the two remaining labels in increasing order. Call the triples (p,u,v), (a,r,t), (q,c,d). Role order is (q,a,b,p,u,v,d,r,t,c). A mask has bit i for role i. Image means the corresponding unordered ground labels in D.

Each server first forms logical coordinates for every ground singleton and pair. For a row m and destination mask j add to the coordinate at the image of j the data bit of D times the product of the query bits at the images of the masks of m. Do this over all D and listed row-destination pairs. Send only the pair coordinates, after adding both endpoint singleton coordinates to each. In detail, send A_ij XOR A_i XOR A_j by first forming A_i XOR A_j. Use lexicographic order. The client XORs corresponding messages, ANDs each difference with its pair flag and takes a left XOR fold. This costs 3Q−1 gates. Each selected singleton occurs nine times, once for each other target label. Thus the result equals decoding all logical coordinates with their containment flags.

### Finite polynomial

The 7,655 representatives are the literal data at the top of costs.py. Decode base85 into four-byte little-endian unsigned integers. Divide by 55. The remainder indexes the increasing list of nonnegative ten-bit masks of weight one or two. The quotient is the colex rank of a subset of the 45 weight-two masks in increasing order. Ranks below binom(45,4) give four masks. Otherwise subtract that threshold and use five. Colex rank on increasing zero-based indices i₁,…,i_d is the sum of binom(i_j,j) for j beginning at one. Greedily taking the largest possible index from the last down inverts it by Pascal's identity.

Rotate positions 012 and 345 independently through all three offsets, fix 6789, then take the image by (0,1,2,7,8,9,4,5,6,3). Use the set union of row and destination pairs, sorting masks within each row. This gives 39,099 rows and 68,583 terms. There are 957 rows of length four. All masks of a row are distinct. Every term covers all ten roles when the destination is included.

For a fixed D use variables y_e for its 45 query bits and λ_i for the local membership bits of H. Write λ^j for the product on mask j. The decoded coefficient of its data bit is the sum over terms (m,j) of

    λ^j [ product over e in m of (y_e XOR λ^e) XOR product over e in m of y_e ].

The exact expansion in algebra() uses ten low bits for the union of membership masks, then one bit for each surviving y variable. Begin at j and for each e branch into adding e to the union or adding the name of y_e. Drop the last branch of the complete expansion, which contains all y variables and cancels with the unshifted product. Toggle each remaining integer key in a set. The sole survivor is 1023. This finite check proves the coefficient is one precisely when D is a subset of H, hence when D=H. It works for every realization of the coins and all database bits.
## Pascal routing decoder

There are I = 955,278 gates through the singleton flags. This is a procedure-defined count. The compiler route_check uses binary gates only. It checks all the distinctions and reachability conditions below on the actual height. Constants in the compiler, block metadata and labels of wires are public descriptions. There is no uncharged evaluation by the client.

### The rank bijection

A block at level d represents exactly 2^d lists. Describe it by a pair (a,j) consisting of a tuple of labels common to all choices on entry, and either a pointer j to an ordered branch or a null pointer for a unit block. Concatenate a to the list being constructed and, at a branch of level d, use bit d−1 of the rank to choose one of two children at level d−1. Zero goes left. The children have their own common labels. Every path specifies one list.

Here is the full algorithm of build, using mode two except at heights 17 and 1143 where the mode is one. Store one block per set bit of each binomial coefficient. Begin with the empty list for zero elements and empty collections for positive sizes. For m from zero to h−1 make the next row, keeping size zero unchanged. For each size j from one through ten take all the old size j blocks, followed by the old size j−1 blocks with m prefixed to their entry tuples. These disjoint collections are the j-subsets of the first m+1 labels by Pascal's identity. Process their levels in increasing order with an initially absent carry. At a level gather, in order, the old skip block if present, the prefixed take block if present, then the carry if present. For one item keep it in the new row at this level. For three keep the item at the zero-based mode index, leaving the others in order. If two remain, create a fresh ordered branch on those two as the carry for the next level. Otherwise clear the carry. Continue until all levels and carries are exhausted. Branch IDs are given in creation order. Thus the final size-ten row represents every desired set exactly once.

To connect these blocks to the ordinary unsigned rank, put r=floor(log₂ n₀), q=n₀−2^r. On the native domain the low r bits give u in [0,2^r). The high bit r exists as both choices exactly for u<q and is forced zero elsewhere. In inputmap start with the full interval of residues. At a dyadic interval of length 2^d crossing q, split on bit d−1 and recurse on both halves. In an interval wholly below q, split first on bit r and leave a slot of level d on each side. At or above q leave a single such slot. In all cases a slot of level d still has the low d bits completely free.

In match, go from the largest level down. Match as many available subset blocks as possible to slots at that level. Split surplus subset blocks into their two children, prefixing the parent's entry tuple to each. Split surplus slots by the next low-word bit. Use the lists in the code, popping from the end of the block list into the assignment list, appending split children from remaining blocks in list order, left before right. Reconstruct the input tree in zero-first depth-first order. At a slot take the last assignment of its level if available and otherwise split the slot recursively. Total volumes agree and the count of unmatched slots per level is fixed before descending. Hence at unit size every item matches. This defines the order of the database. In particular no arithmetic rank converter is used at query time.

### The emitted gates

Start with the true root, and represent its first two children by the two literals of the tested bit. For each further split of signal z on bit b emit z AND NOT b, then z AND b. All literal polarities are absorbed in two-input truth tables. At an assigned block send its incoming signal to the term list of every entry label, then also to the incoming list for its branch pointer if nonnull. Traverse the input tree in zero-first depth-first order, computing both split gates before either subtree. Visit the stored branches in reverse creation order, skipping empty incoming lists. Combine the incoming signals by an XOR fold, split the result on the branch's specified bit and send each child signal as above, left first. Finally fold each label's term list by XOR in increasing label order, with the fold ordering rule below. A list of one uses its existing signal.

For a valid index exactly one route is taken. In particular arrivals at a branch are disjoint and different emissions of one label are disjoint. The XORs compute their unions. Branches consume only still-free low bits. The result is exactly the singleton vector of the decoded set. Form every pair by AND and then combine with the independent coins. Thus GQ = I+2Q. The first two opposite root literals are two compiler references to one input. I counts every later emitted gate exactly once.

### Exact distinction of wires

Use a sum of weights on valid addresses to distinguish Boolean supports. Take arithmetic modulo p = 2^61−1. Assign lower bit i weight v_i = 37^(73i+59) mod p for one and 1−v_i for zero. Independently weight the top bit the same way if u<q, and give its forced zero weight one otherwise. Multiply along a path. Total mass is one since the two options of each free bit sum to one. The signature of a signal is the sum of the weights where it is one. This is a one-sided test of inequality. No assumption about collisions or primality is needed. Functions equal on all addresses must agree in this test.

A split multiplies the incoming signature by the corresponding two weights, since all bits still to be tested on that path are free with precisely these factors. Fold signatures add by disjointness. Simultaneously count actual support sizes, using the exact path volumes in the initial tree and equal halves afterwards. The top input signature sums the high children of splits testing that bit. The other input signatures are v_i. Complementing a signal replaces its signature by one minus the signature.

The compiler stores all signatures, beginning with the true root. It uses the following ordering and reuse conventions.

1. Before an incoming fold, if its full signature already occurs, use that earlier signal only after checking equal support size and proving containment. Walk backwards from every summand, stopping at the earlier signal. Follow the single route parent of a split child and both summands of a merge. All paths must stop at the named signal, with any lower ID reached before it a failure. Thus each incoming event implies the earlier event. Equality of sizes proves equivalence independently of the signature. This reuse occurs 0 times. The code checks that no label fold uses this shortcut.
2. For ordinary folds start with arrival order, applying one shuffle first on label folds. Test cumulative sums from the second term through the last against earlier signatures of either sign. If any collide shuffle and retry, up to 64 trials, failing on exhaustion. Use the single common seed 95. A shuffle visits indices i from length−1 down through one, updating the seed to (1664525 seed+1013904223) mod 2^32, then swapping indices i and seed mod (i+1). Emit the passing left fold. The subsequent insertion checks include comparisons within the fold.
3. The run checks all built gates have distinct signatures from one another and from both polarities of inputs, constants and other gates. The two literal references to the first tested input are the sole intentional exception. Pair flags are distinct from one another by extending one pair to a target avoiding another. Their support sizes are all binom(h−2,8), less than half the domain. The code checks that neither this size nor its complement occurs among the rank wires or index literals. Independent coins separate all final XORs and their own raw inputs since each pair flag varies.

### Observation on every address

To see why the differences suffice for wire substitutions, the compiler additionally propagates a set of possibly affected membership coordinates and a Boolean guarantee of a nonempty change. Start at every term in a label fold with that singleton change, unconditional because of the XOR path. Combine simultaneous effects only when their possible coordinate sets are disjoint, verified at every addition including the initial terms. Take the union of their sets and the OR of their guarantees. For a merge gate transfer the resulting effect unchanged to both operands. For the two children of a split take the union of their possible sets and the AND of their guarantees, and transfer that to the common route parent. Exactly one of the two children flips when that parent flips. This reverse pass acts on the actual wiring after reuse. A split's controlling bit is always a raw input, never affected by an internal flip. Induction through this XOR and controlled-routing circuit proves the test even when paths reconverge. The code verifies a guaranteed change for every routing gate. Every final label fold gate has a direct XOR path. Any change to a weight-ten vector changes some pair product because its ones are recovered as endpoints of the active pairs. Each pair AND has an unconditional path to a message. Thus every emitted gate is live, and a replacement by any distinct signed non-descendant or constant changes an output on some valid assignment.

The small test at each of h=14,15,17 uses the very same compiler including the reuse checks. It expands the rank bijection independently into all lists, proves uniqueness and cardinality, then evaluates every emitted routing gate bitwise on all 1,001, 3,003 and 19,448 valid indices respectively and compares the singleton outputs. The three runs exercise both mode choices, signature reuse and the shuffle retry on a prefix conflict. Repeating h=15 with the ordinary cleanup path gives identical counts. The compiler checks the same invariants at the stated native height. Pair multiplication and independent coin XORs have direct counts and do not enter I.

## Table construction

Write N(p,s) for the number of columns obtained by fixing all but pivot p and having exactly s legal pivot labels. Below J counts stripes and H₀ counts nonempty groups. The role names distinguish pivots from their indices. The four sets of partners together give thirteen first query masks.

|pivot|partners|grouping labels|
|---|---|---|
|p|q,a,b,u|b,u,v,a,q|
|a|r,t,c|b,min(q,c,d),r,t,c|
|q|r,t,c|max(a,r,t),c,d,r,t|
|b|r,t,c|max(p,u,v),min(a,r,t),r,t,c|

Within a group the increasing list of legal pivot labels and all partner labels are fixed. The function shapes computes the two counts as follows.

For p,a,q the interval between neighboring exterior labels, with sentinels −1 and h, has size m from 3 through h−7. Put e=h−m−1. At offset i from 0 to m−3 of the smaller retained label, the larger has k=floor((m−1−i)/2) choices since their parities agree. Pivots can be any opposite parity label or any earlier same parity label. Thus s=m−1−k. Add k binom(e,6) columns for each pivot. At either extreme there are six exterior labels beyond the fixed neighbor. For the middle interval with boundaries b,z=b+m+1 the sum over b is the same by choosing six exterior labels with the fourth marking the boundary, equivalently summing binom(b,3) binom(h−z−1,2).

For H₀ add k times the corresponding multiplier.

* For p count possible pairs a,q after b. In e consecutive labels the earliest finish offset for the triple with pivot at offset j is respectively 3,2,3 for j=0,1,2, and j for j≥3. For the latter there are two earlier labels of opposite parity. Taking the earliest finish allows every possible subsequent pivot. An interval of length l admits V(l)=l pivots if l≥4, one if l=3 and zero otherwise, by checking windows of four consecutive labels. The multiplier is 3V(e−4)+V(e−3)+sum of V(l) for 0≤l≤e−5.
* For a let z=min(q,c,d). For b≥3 and z≤h−3 every c from z to h−3 is possible. Take d=c+2 and q=z if z<c or q=c+1 otherwise. Summing gives binom(e−4,2).
* For q put e=max(a,r,t). If t=e choose r from 4 through e−2 of the same parity as e and take a=r+1. Otherwise a=e and r,t are two earlier labels of parity opposite e from [4,e). This gives floor((e−4)/2)+binom(floor((e−3)/2),2).

For pivot b set y=max(p,u,v), z=min(a,r,t) and s=z−y−1. Summing binom(y,2) binom(h−z−1,5) gives N=binom(h−s−1,8). At fixed z count z≤r<t<c≤h−3 with r,t of equal parity. These possibilities all work by taking a=z if z<r or a=r+1 otherwise and q=c+1,d=c+2. The count of equal-parity pairs in l consecutive labels has increment floor((l−1)/2) as l increases. Sum those counts for lengths zero through h−3−z to include the choice of c, then sum over y≥2. These are the successive prefix sums in shapes. The code also checks the sum of sN is n₀ for each pivot.

### Physical layout

At each type (pivot,s) choose J=H₀+floor((N−H₀)/w). In a group of n columns the minimum number of stripes is 1+floor((n−1)/w). Summing gives at most J, and J≤N. Begin with the minimum and in lexicographic group order add stripes up to n until reaching J. Distribute each group's lexicographically ordered columns evenly, larger parts first. Each stripe fits w bits per table row.

Split each column of a type into K contiguous balanced chunks of the pivot list, longer chunks first. Write s=Kℓ+z for 0≤z<K. The total number of rows across the chunks per stripe is T(s,K)=(K+z)2^ℓ. Start with K=ceil(s/10). For each possible decrement from i to i−1 down to ceil(s/14), let Δ=J(T(s,i−1)−T(s,i)) and b'=f(wJ+N) for f partners. Visit in descending lexicographic order of (b'/Δ,i,pivot index,s,Δ) by rational comparison. Accept if K is still i and the resulting allocation fits the storage ceiling of 10^(24+3). The initial allocation fits as checked in allocate. All these decisions are public and fixed before any queries.

For each stripe and chunk put one block per possible subset. The bits in column order are parities of data for that subset within the respective column. Use the increasing pivot labels' query bits paired with the given partner, first bit least significant, directly as the address offset. Sort tables by decreasing chunk length then decreasing stripe size, with remaining ties by type, stripe and chunk. The base of each table is a multiple of its own length in blocks because these lengths are powers of two. Thus address high bits are constants. Every address is possible. Every partner uses a different list of independent query bits on a given stripe. Separate stripes and chunks address disjoint blocks.

Each type contributes JT blocks, fJK read instructions, fNK used bits counted with multiplicity, and N(T−s−K) preprocessing XORs. Denote the totals by D₀,R,I₀,GP. The outputs of every read enter their folds including on the empty-subset key. Use B=R and U=I₀ as upper bounds. Earlier partial blocks are followed by zero alignment gaps to preserve the next row's block boundary. A length-one stripe of one column exists at pivot b. Set y=2,z=4,r=h−6,t=h−4,c=h−3. This forces the left triple, a=z, q=c+1,d=c+2. Thus the final block uses one bit, with S=(D₀−1)w+1.

Use the constant zero and raw database wires for the empty and unit subsets. For every larger subset XOR its last bit with the preceding subset parity. Every such signal drives a stored position. Its support identifies the unique varying role, hence the column, chunk and subset. Distinct supports and zero data distinguish all these gates from constants, inputs, other gates and complements.
## Compiled contractions

For a set D of dropped roles a cell fixes every role outside D. Its fibre is the set of records in that cell. Write P(D) for the number of nonempty cells. A wire for a cell stores the sum over its records of their data times the prefix factors evaluated on that record. To multiply once on a cell the next factor must avoid D. To enlarge a drop XOR disjoint cells. All subsequent factors and destinations on this path avoid every removed role.

The public finite table returned by schedule() is part of the definition of the protocol. It associates every sorted row with an ordered list of routes (head, destinations). A head (f,g,D) multiplies f then g and folds to D. A head (f,g,D,e,F) additionally multiplies e then folds to F. A row in moved uses the further drop f union g after a two-factor head. The remaining factors are called the tail. The following explains the table compiler. No optimality assumption about any of its choices is used.

1. The ordinary options in options fully remove the first pair f, then remove one free endpoint of g. For 36 short prefixes remove only the first pivot before multiplying g. The short prefixes use the permutations of the row list on 9017,0336,0323,9007,9067,0356, with digits giving pivot, partner and both endpoints of g. Normally remove both endpoints of g next. If there is no full option, eligible also permits dropping just the pivot and one endpoint of g. Exclude reversals of designated short prefixes from the other choices. In initial prefer a common eligible head when it removes at least as many roles as the first individual choice. Group destinations by equal drop.
2. For a two-role drop D, clusters groups by head and covers all remaining requests with third factors. Try increasing cover sizes up to five, taking one free endpoint of the third pair, lowest free bit first. Avoid previously used unordered triple supports. Prefer more forced single-route witnesses then the lower sum of projection prices P. All schedule prices are evaluated at height 723, including when the deployed height differs.
3. Protect an initial single-route row for each head. Give other single-route rows alternatives using existing heads and existing tails. Use the augmenting-path procedure witnesses to assign each tail a distinct row on which it comes first. For unlocked unmatched rows minimize the projected cell count after the extra fold if possible. Use the extra four-role fold on unlocked single-route ordinary rows where both pairs avoid the remaining factors and destinations.
4. For other single-route quintics with two factors and three roles removed, fourth tries grouping by one more pair and a free endpoint. It reserves a first witness for tails needed on later routes. With volume v summing one plus the destination count over initially unreserved requests, consider groups in descending (v−2)P(D)−(v−1)P(F) order. Use an unused unordered triple when its still available volume exceeds two. The compiler's stable ordering fixes ties.
5. A longer monomial can substitute for an earlier one if the additional bit is required at every observation. The last step prune reverses 116 selected extensions. For every two- or three-factor head take the intersection of its single-route rows including extensions. Mark a triple if its intersection contains a quartic row extending that triple. Also mark a triple extending a two-factor prefix within the latter's intersection when built from a different head, including a different drop. Undo those third factors. The later wire check covers the resulting schedule independently of this selection rule.

The checks give 340 distinct unordered pairs of factors, 2,160 distinct unordered triples for the shared third multiplications and 26,364 further four-role folds counted by row. The 7,579 different local tails all occur on first routes. The code verifies disjointness with later factors and destinations, uniqueness of destinations per row and the required projection orders. These properties prove the compiled cells implement every term of the identity exactly once per record per destination.

### First two factors and shorter folds

First XOR the returned bit positions by chunk to the pivot-only sums and then by partner label to the full first-mask sums. Retain both. This costs I₀−sum_f P(f). On an ordinary prefix multiply g on each f-cell. Then for each prescribed drop D fold those results independently. Charge P(f) plus the sum of P(f)−P(D) over D. For a short prefix with first pivot E multiply g on each E-cell, then fold in order of increasing drops, which are nested. The charge is 2P(E)−P(largest drop). Use increasing lexicographic order of the sorted ten labels for fold order, independently of the database address order, and order cells by least record unless otherwise specified. Singleton folds are references.

For s among r,t,c reverse the short pair (b,s),(a,s) everywhere, using (a,s) first. The six short pairs (a,s),(q,s) and (q,s),(b,s) have a single final drop containing both pivots and s. These allow a further change. In each fix the other eight roles and let X count possible values of the pivot that would remain after the first contraction and Y count possible values of the one removed. If X>Y reverse the two multiplications for just this eight-tuple. Use the corresponding pivot-only inputs in either case. The first pivot and its partner are distinct and the second pair avoids that pivot. Both orders compute the same sum over feasible combinations, even if these combinations are not a Cartesian product. Each reversal removes X−Y multiplications and X−Y XORs. The choice is fixed by the labels.

For a sorted eight-set let g₀,…,g₈ be the gaps before, between and after its labels, totaling h−8. A retained pair in a triple has equal parity. Its pivot may be earlier than both or be any opposite-parity label between them or later. A gap immediately following a retained label contributes ceil(g/2) such labels.

* When a,q are removed, gaps g₅ and g₇ are odd. Both triples can complete in their own interior gaps, allowing either one to project independently into g₆. Hence X=g₆+ceil(g₇/2)+ceil(g₈/2) and Y=g₄+ceil(g₅/2)+ceil(g₆/2). Put g₆=2i+α, g₇=2j+1, g₈=2k+β and g₅=2l+1. With n=i+j+k and u=g₄+l obtain X−Y=n+β−u for bits α,β. The triple i,j,k has binom(n+2,2) choices. Summing l from zero through u contributes (1−x^(u+1))/(1−x) after extracting x^u. Four unrestricted gaps give four further geometric factors. This gives the binomial difference in saved, summing the positive part.
* When q,b are removed, g₃≥1 and g₇ is odd. Now X=g₃ and Y=g₆+ceil(g₇/2)+ceil(g₈/2). Summing max(g₃−Y,0) with weight x^g₃ gives x^(Y+1)/(1−x)². The remaining gaps give in total x³(1+x²)/((1−x)^7(1−x²)(1−x³)^2). Take the coefficient of x^(h−8).

Multiply the combined two sums by six for the three choices of s and two gates saved per term. The deduction is 12,945,131,956,465,960,808,184 gates per server.

For the extra fold to M=f union g use the first ordinary drop X in increasing (cardinality,mask) order. If there is another Y it removes the other endpoint of g. A full M-cell already equal to a Y-cell uses that wire. Within such a cell every X-cell is a single f-cell. Otherwise fold X-cells. If there is also a Y, start with an X-cell varying in the coordinate retained by Y if possible. Failing that start with two differing in this coordinate, possible because the M-cell is larger than a Y-cell. Nontrivial partials then vary in both directions. Charge P(X)−P(M) less the number of f-cells in common M,Y fibres minus the number of common fibres, that is, subtract the entire difference. For each third factor at D extended to F add 2P(D)−P(F).

### Boolean terminals and output assembly

On each final cell the tail consists of two or three fixed ground pairs. Sort these by colex, higher ground endpoint first as the primary key. For the initial two bits y,z compute shared gates O=y OR z and T=y XOR z. With a third bit x compute H=x AND (NOT O) and J=x AND (NOT T). These Boolean functions each cost one two-input gate with any indicated input polarity. Deduplicate on actual ground pairs and tuples.

If the cell value is v, use two gates v AND O, v AND T for a pair tail. For a triple tail use v AND (NOT H), v AND (NOT J). XOR the two contributions to get the terminal. Indeed O XOR T = yz and H XOR J = xyz. The two branches separate suffix computation from data-prefix monomials on the observation domains proved below. Every counted branch affects a terminal by an unmasked XOR edge.

Within one row, for every equal record fibre across routes use the first route supplying that fibre. This is valid since on each record the complete product is the same. First-route witnesses ensure every ground realization of every listed tail is used. There are 46,333,569,601,972,711 distinct ground tuples including the two-bit prefixes. For each row count the union of the sets of final fibres by inclusion-exclusion on the list of drops. Each distinct fibre costs three gates regardless of how many destinations use it. The total number of distinct terminals is 2,590,972,420,959,014,531,497.

At a pair coordinate begin the XOR fold with a quintic term private to that coordinate, choosing the earliest by record then row. At a singleton use a quintic private among singletons. The local check establishes existence in every record. Use all remaining quintics before any quartics. Within each class order by least record then row. Take the final two XORs per pair as specified in the protocol. Every local destination has at least 504 distinct quintic rows, verified by quintic_witnesses in the hosted certificate and displayed with both row IDs and both factor sets in section 4 of wires.md. In particular the first two summands at any coordinate are distinct quintics on its least record. This property proves separation of even the shortest nontrivial answer sums in section 4 of wires.md.

The first component of stages equals 432,759,591,417,665,463,347,565. It sums the folding and multiplication costs above excluding I₀ and before the local reversals' deduction, plus the sum of destination counts times P(final drop) over routes. For assembly subtract Q+h, one per nonempty logical sum. Thus

    GA = I₀ + 432,759,591,417,665,463,347,565 − 12,945,131,956,465,960,808,184 + 3·2,590,972,420,959,014,531,497 + 2·46,333,569,601,972,711 − (Q+h) + 2Q.
## Exact finite counts

### Projected fibres

Represent a record as a length-h word over the roles and blank, one symbol per ground label. In states the nonblank path consumes the triple (p,u,v), singleton b and triples (a,r,t),(q,c,d). In a triple the pivot may appear first, followed by two labels of matching parity. If the smaller retained label appears first the pivot must have opposite parity to it and the other retained label must match it. The transitions implement these three possible positions of the pivot. Blank does not change the parser state and every symbol toggles cursor parity.

For a family of drops let K₀ be their intersection and write F_D(x) for the records agreeing with x outside D. A common fibre is exactly one for which all F_D(x) equal F_K₀(x), since their intersection is F_K₀(x). Count distinct projections outside L restricted to records with this property. Normally L=K₀. For the extra-fold correction with family (M,Y), use L=f to count f-cells, and L=Y to count common fibres. Always L is contained in K₀, so the test is constant on each L-cell.

The procedure polynomial tracks an actual word and bitsets of possible alternate parser states. Projection hides roles by replacing them with blank. For K₀ keep all matching paths. For each strict superset D in the family keep paths matching outside D but already differing outside K₀. These arise by extending old differences with any D-allowed symbol or taking a D-allowed but K₀-forbidden symbol from a K₀-match. Reject on an accepting difference. Separately track lexicographically earlier paths with the same L-projection, ordered numerically by one-bit masks before blank. Continue existing earlier paths or take a smaller allowed symbol at the first difference. Reject on acceptance by such a path. This leaves precisely one representative per desired L-cell.

At each step visit enumerates the run of blanks before the next actual role, including the final blank tail. On blanks each alternate set only grows because an alternate can itself take blank. On repetition two positions apart the deterministic continuation repeats with period two. For a run, transient contributions to its generating series have numerator factor 1−z² and the last two terms describe the periodic tail over that denominator. An actual role contributes z. There are eleven runs. A coefficient c at degree t of the final numerator contributes c binom((h−t)/2+10,10) for t≤h of matching parity. This gives evaluate and justifies all projection and intersection counts without interpolation.

### Shared query tuples

For each of the 1,024 parity patterns of a sorted record the role permutation is fixed. For a tail or its initial pair of masks retain the incidence pattern on the k sorted distinct visible labels and their parities. Write each of the ten original labels as 2v_i+p_i. Strict increase requires the successive v increments to be at least one if the next parity is no greater than the current one, zero otherwise. Add these bounds between retained slots, including the initial distance from zero and final distance to floor(h/2). Add one to the terminal bound if h is even or the last full label is odd. These bounds suffice by filling intermediate slots as early as possible.

For one incidence and visible parity key take the union of the resulting coordinatewise lower bounds on k+1 nonnegative gaps. Their total is floor(h/2). Dominated bounds can be deleted. The packed comparison in minimal is exact since every coordinate is below 16 and each five-bit field has a high bit to avoid borrowing. To see numerator, separate the first coordinate and visit bounds in increasing order. At a bound b the allowed suffix union acquires all suffixes with first requirement b. Multiply the increase in its numerator by z^b. The factor 1/(1−z) accounts for all first-coordinate values from b upward. Recursing to the empty tuple yields a numerator over (1−z)^(k+1). Its coefficient c at degree t contributes c binom(floor(h/2)+k−t,k) when t≤floor(h/2). Summing these disjoint keys counts exactly the shared tuples. Full and initial tuples of differing lengths cannot coincide.
## Scope of checks

There is one native height, one allocation and one index circuit in this theorem. The online gate total uses exact finite counts, except for the explicitly constructed client routing circuit whose gates are counted by emission. Wire admissibility uses the local proofs in wires.md together with the checks in the cost script. The separate eleven-label signal replay is supplementary. Reproduction commands and the output interpretation for the finite tests are in checks.md.
