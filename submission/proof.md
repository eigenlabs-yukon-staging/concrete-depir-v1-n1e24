# Transversal tiles with binary letter suffixes

## 1. Exact theorem and protocol

The theorem covers only the following tuple and the indicated layout. The point uses the challenge's pad conversion once at size 10^24. All four perfect security and correctness declarations (before and after conversion) concern this instance.

    h=16,a=47,e=18,b=12320768,d=1,poly=262183,w=32768,layout=groups,n0=1047372982011970893905920

Let p = 2^e, b = ap and m = hb. Each of d components contains one bit per unordered triple A of symbols in distinct groups. There are h groups and b letters in each. Letter v p + s consists of high digit v and e-bit suffix s. The symbol in group g has number gb+vp+s. All indices start at zero. The native size is d binom(h,3)b³. For the label with groups i < j < k put its high rank in component-major order, then the three high digits in group order (first most significant, base a), then the colex group rank binom(k,3)+binom(j,2)+i. Append three e-bit suffix words, first role most significant. This is a bijection onto the native indices. The upper rank has d binom(h,3)a³ possible values and the lower words are completely independent of it and each other.

Let E be the m-bit indicator of the requested label. Send m independent uniform bits Y to the first server and Y XOR E to the second. Each server returns, for each component then symbol, the corresponding first partial derivative of the multilinear binary cubic whose label coefficients are that component's data, at its own query. There are no hints, server coins or adaptive steps.

Retain the physical E wires. XOR corresponding answers, AND each difference with the associated E bit and XOR these terms in symbol order by a running sum within each component. The sole sum is the output. There are no component flags or mask gates. GR = 3m−1 = 591,396,863.

For each record {i,j,k}, the coefficient after the within-component decoding is the cyclic sum of E_i(E_j Y_k + E_k Y_j + E_j E_k). Cross terms occur twice, the final triple term three times. The result E_i E_j E_k indicates equality with the target label. Thus reconstruction is always correct. A single server's query is uniform at every index, giving perfect privacy.

## 2. Transversal pairs, tables and physical addresses

Represent each letter as an element of the direct product of the prime field modulo a and the binary field of size p, in that order. The low part encodes a polynomial with low coefficient first, reduced modulo the binary polynomial with mask poly in section 1. The cost script checks primality by trial division, and walks the powers of the binary indeterminate starting at 1 until the first return at p−1 steps. This proves every nonzero residue is an invertible power, establishing a field. Both factors have size at least h.

For each ordered pair of product letters (u,v) in lexicographic order take a tile designating the letter u + gv in each group g. Arithmetic is componentwise, with g represented by its ordinary digit in each factor (binary polynomial encoding in the second). Distinct groups give two different field elements in each factor. Inverting the two affine equations independently proves that each pair of symbols in different groups occurs together in exactly one tile. Write T = b².

For each tile, output symbol t and component, take the XOR of records through t and two selected designated symbols outside t's group. A designated symbol is selected by its query bit. The row entry is independent of the bit from t's group. By the pair property the XOR over tiles gives exactly the derivative. Each coordinate uses a separate running XOR in tile order.

Use the groups layout. For every tile, make one bank per output group g. Its key uses just the h−1 designated query bits outside g in increasing group order. The row holds the b output symbols in group g in letter order. Thus banks = 16, key length r = 15, width = 12,320,768, stripes per bank z = 376.

Write w = 32,768 and z = ceil(width/w). A row occupies z stripes of up to w consecutive coordinates each. In the stored array, order the blocks by tile, bank within tile, stripe, then key, all in increasing order. A stripe has 2^r consecutive blocks. The read address is the unchanged r key wires as an offset (lowest group least significant) plus the fixed base of this stripe's range. One read per stripe, per bank and tile. Every key is reachable, and different read ranges are disjoint. Each partial stripe uses the beginning of the block, with the remaining space zeroed for alignment. Deleting even one interior gap position would make the next row fragment straddle two blocks. The final block stops after the last useful position. Thus the number of complete block equivalents before the last row's worth of useful bits gives exactly

    S = (T banks 2^r − 1) z w + width,
    B = R = T banks z, U = Tdm, GA = (T−1)dm, Cq = m, Ca = dm.

Indeed the last used block has width − (z−1)w useful positions and its index is T banks z 2^r − 1. There are no address gates or key-dependent output multiplexers. Every fetched useful position has a fixed input to an XOR chain, including when the selected entry is zero.

## 3. Setup circuit

For fixed component, tile and t, call the other h−1 groups active. The clique on selected active groups gives the row entry. An empty set or singleton gives constant zero and a pair gives a database wire. For each larger set XOR the clique omitting the largest group with the star from that group's designated symbol to all other members. To form a star on two or more leaves XOR the star dropping the highest leaf with the raw record for the dropped edge. A one-leaf star is raw. Computing by increasing size and sharing identical supports forms precisely the required parities.

Per t there are H = 2^(h−1)−1−(h−1)−binom(h−1,2) nontrivial cliques and equally many stars before sharing, since each star corresponds to adjoining its top to its leaves. A clique has exactly one symbol common to all its records, t. The remaining symbols fix the selection and tile. A star has exactly two common symbols, t and the centre. Any two leaves fix the tile. The only double count swaps t and centre when both are designated and all leaves lie below both. These descriptions give the same two parents under the highest-leaf recursion. For lesser common group j there are h−1−j greater choices and 2^j−1−j possible leaf sets. Thus

    GP = dT (2mH − sum_{j=0}^{h−1} (h−1−j)(2^j−1−j)).

## 4. Client gates

Only the upper-rank count I is procedure-defined. Build the arithmetic part on the ordinary binary upper rank, using (d binom(h,3)a³ − 1).bit_length input bits, low bit first. The independent suffix words need no slicing gates. Start the arithmetic domain count at n = d binom(h,3)a³. When d exceeds one, first do a radix d division. Then do three divisions of radix a.

1. Put r = n/radix. Form comparisons at jr for j from 0 to radix inclusive with end comparisons true and false. For a positive internal threshold start with the input bit at its least significant set position. Visit higher positions in increasing order, AND for a set threshold bit and OR otherwise. At each step the result tests the comparison of the processed low bits. AND each comparison with the negation of the next to get digit flags.
2. For each low bit needed for r possible remainders OR the flags whose interval start has that bit set, in adjacent pairs by rounds carrying odd tails. Subtract this number from the input modulo the retained width. For bits a,b and borrow z output (a XOR b) XOR z and propagate ((NOT a) AND b) OR ((NOT (a XOR b)) AND z). Exactly the selected interval start is subtracted, giving the residual in [0,r). Keep the flags, pass the residual to the next stage and replace n by r.
3. Decode the final group rank in a separate stage. For degree p = 3,2,1 form intervals with starts binom(j,p) for j from p−1 through h+p−4. Use the same comparison, interval and residual method with a false comparison at the final exclusive upper bound. Keep flags in each degree and omit the final subtraction. Consecutive starts differ by binom(j,p−1), proving the colex decoding. The code uses identity divisions of radix one before this stage, producing no gates.

For each group g, high digit v and possible role j = 0,1,2 satisfying j ≤ g < j+h−2, AND the corresponding position flag with the high-digit flag of that role. Denote the result by U(j,g,v). Exactly one such bit per role is set. Count the reachable gates through these outputs and any component flags as I. Codes U are indexed in the order g, v, j.

Each arithmetic stage uses a reduced ordered decision diagram (highest variable first, complemented edges, low child normalized nonnegative, equal children collapsed, identical nodes interned). Mask every stage input bit with validity, mapping invalid inputs to zero. The diagram is a compile-time truth representation. The recursive gate operation takes the highest variable, applies the truth table on the two cofactors and interns the result. Induction on that variable establishes exact equality testing. Intern equal functions up to sign in order of generation, including constants and inputs. Absorb signs by permuting gate tables.

In direct-consumer rounds visit live nonterminal gates in increasing order, skipping those with an unconditionally sensitive consumer. Try constant zero, then the two operands, each positive then negative, keeping the first choice preserving every immediate consumer's diagram. Apply compatible edits in order, excluding already edited gates and consumers as in substitute. The retained gate functions are checked again. Emit reachable gates by output-order depth-first traversal visiting left before right. In each further round listed in fixes use local IDs (inputs first, starting at one) in the stage with the named input count. Redirect each specified gate to its listed wire, recursively copying from outputs and omitting unreachable nodes. After every edit compare every signed stage output diagram against the original on the entire stage domain. The edits for domain sizes 2,916 and 324 are test-only. Absorb signed literals into consuming gates. Emit one counted gate per reachable two-input truth table. All diagram operations and rewrites are offline.

Decode each suffix separately in most-significant-bit order. At length one use the bit and its opposite polarity as literals. For each prefix length from 2 to e form every prefix equality by ANDing the parent equality with the corresponding literal of the new bit. All polarities are absorbed into tables. This is 2p−4 gates per suffix. For each position (g,v,s) and possible role j, AND U(j,g,v) with the role's suffix equality for s. Fold the products by XOR in role order to obtain E for that position. These products have disjoint supports because the roles occupy distinct groups. XOR every E with its own coin to form the second message. These last layers have exactly 3(h−2)b products, 3(h−2)b−m fold gates and m coin XORs. Therefore

    GQ = I + 3(2p−4) + 6(h−2)b.

## 5. Output-level irredundancy

### Query

The code scans all I = 4,788 gates of the high-rank circuit against every existing non-descendant high-rank wire of either sign and both constants. The certificate uses 30,860 deterministic valid upper ranks. It generates interval boundaries and bit perturbations, random legal prefixes, every final group rank, and consecutive group triples covering each high digit at every role. For each gate flip the value in all sampled lanes, then recompute descendants in topological order. Where any U or component output changes, a harmless substitution has to agree with the original bit, since on a differing lane the substitution is exactly a flip and its source is unaffected. Intersect all such constraints including both signs, using wire zero for the constant. The code checks there are zero survivors, which is conclusive by individual witnesses. The full-domain correctness proof uses the arithmetic invariants and diagram checks, independently of sampling.

Here is why the finite comparisons for this smaller circuit suffice in the full circuit. At any upper rank where a U bit changes, choose three pairwise distinct suffixes. Each role then occupies a different suffix position, so every such U change yields an E change even on a malformed modified indicator vector. A physical component wire change is directly visible in client state. Thus the witnesses survive composition. For a high-rank gate there are witnesses with each original gate value, by exclusion of both constants. A suffix-only replacement can be held fixed while varying between these witnesses with three distinct suffixes. A later product or partial E fold at suffix s can likewise be held zero by choosing three distinct suffixes avoiding s. A coin or coin XOR candidate varies freely on a fixed witness. This covers all external replacements.

Flipping a suffix-prefix equality changes precisely one descendant leaf (possibly itself) on every suffix input, since each continuation has a unique matching next bit. The role has exactly one active U, so exactly one E bit changes, propagating to the second message. Every product and every running E fold also has a single unconditional XOR path to a message bit. Each final XOR is itself an output. It remains to show that these functions differ from every possible alternative on valid inputs.

* Prefix equalities of length at least two are distinct by their cylinder sets. Their probabilities are at most one quarter, and they depend on suffixes alone. Distinct words are independently assignable. Neither polarity can equal an input literal, a constant or an upper-rank function.
* A product or E fold for a fixed position corresponds to a nonempty set of eligible roles. It depends on both the upper rank and the suffixes. For any included role one can choose its group and high digit, then vary its suffix alone. Conversely with suffix fixed appropriately one can change its high digit while keeping the groups fixed. Thus such a wire differs from every single-domain wire. Two such wires at the same position with different role sets differ by targeting a role in their symmetric difference. At different positions force one indicated symbol and avoid the other. This is possible even with prescribed role because other groups have freely chosen letters. All these functions have probability at most 1/p by uniqueness of a role at a given group, excluding complementary equalities.
* Coins are independent. Changing one coin distinguishes the associated final gate from all other wires except its own coin or the complement, and the corresponding E takes both values. The first message consists of the original coins.


### Other circuits

**Lemma R+ (all wires of reconstruction, honest executions, emitted parameters).** Fix the component c
of the target and let A range over all target labels. Write E for its indicator. In component c put
D_t = A1_t ⊕ A2_t for the two answer bits' difference and G_t = E_t D_t. Every G and every
coordinate-chain gate is observed at the final output on this entire domain: there is just one path through
XORs. D_t is observed on the subdomain t in A. Distinguishing a candidate
on the stated observation domain suffices even when the candidate is an ancestor, since it is unchanged.
All data wires vanish at database zero, disposing of complements of data wires. Data-independent wires
(and their complements) cannot match a function that varies with the database at a fixed index and coins.


For nonempty coordinate set Z put H_Z = XOR of G_t for t in Z. This covers singletons G_t and all prefixes.
At Y = 0 on the database with just record (c,A) set, H_Z is the parity of |Z intersect A|. These signatures
are injective, including the empty set: if a bit vector sums to zero on all legal triples, comparison of
triples with two fixed groups shows that every group is constant, comparison with two common groups shows
all groups have the same constant, and three copies force it to zero. Thus every H_Z is nonzero and differs
from every other such wire. Each answer input has a quadratic term in Y on a single record containing
its coordinate, whereas D and H have degree at most one (the same quadratic cancels in D). D_j differs
from every H_Z: take A avoiding j and a record {j,i,k} with just i in A, choosing k outside A. D_j = Y_k
and all G vanish on this database.

For D_t on t in A, a singleton target record gives 1 at Y = 0 and the zero database gives 0.
D_j for j different from t is distinguished by choosing A containing t but avoiding j and using that
same singleton target record. Any non-descendant H_Z omits t. Choose the other two symbols of A in
distinct groups other than t's, with equal Z membership (at least three groups are available). On the
singleton target at Y = 0 the H value is zero. The quadratic distinction from answer inputs still applies.
This exhausts the reconstruction circuit, including its inputs.

**Lemma S+ (all wires of each server circuit).** Preprocessing computes linear forms in the native
database. Every counted support has size at least two, and section 3 merges equal supports globally.
Indeed a clique fixes t by intersection, then two other symbols fix the tile. A star fixes an unordered
pair of common symbols; two distinct leaves determine the tile, leaving just the possible interchange
already counted. Distinct supports are separated by one database basis vector and complements by zero.
Each clique gate drives a stored bit directly. Each star occurs in the stored clique on its centre and
leaves with coefficient one, since the other summand uses only leaf pairs. Thus any replacement changing
a gate changes a stored output. It can even be observed through decoding: choose the query selecting
exactly these groups in this tile, omitting the group of t, and a target containing t in that component.
A shared star cannot then affect its other coordinate's selected row (that would require t's group).
All uses stay within this tile and component. At the selected row the other summand contains no centre
edge of this star, so the change propagates once. Either server's query can be prescribed freely.

For answering, fix any target containing t in component c; the server query q still ranges freely.
Each data wire for (c,t) is a sum over a nonempty tile set J, a singleton read or a chain prefix, of
monomials x_{c,{t,i,j}} q_i q_j for pairs i,j in its tiles outside t's group. These multilinear polynomials
are distinct and nonzero. Each tile contributes a pair, the pair recovers the unique tile and its
monomial recovers c and t. Equivalently one isolates a term by setting one record and just two query bits.
No query-only wire or constant suffices, and zero data exclude complementary data wires. This covers
every useful read position as well as every fold gate; unused alignment outputs are zero. Every fold
change propagates once to its answer bit and thence to decoding for this choice of target. Removing an
entire read cannot preserve the answer vector either: for any one of its useful coordinates the
corresponding answer chain needs that wire, with all its later prefixes descendants, and no remaining
independent wire equal to it. The same distinctions show no duplicate answer positions. Each query
position can affect a derivative on a basis record; query positions are independent fair bits, and every
answer bit is used on targets containing its symbol in its component. Thus none of these arguments
relies on sampling or on assuming a random database.


## 6. Verification and relation to earlier work

The derivative retrieval identity is the Woodruff–Yekhanin construction. The scheme builds on grouped cubic retrieval, transversal clique tables and their packed variants. The finite parameter choice, physical layout, role-separated high circuit with checked diagram substitutions, and lifting of the all-wire test specify this entry. No general theorem about unlisted field sizes or layouts is asserted.

The procedure-defined count concerns the upper-rank circuit only. The small test builds it with the same code and checks every valid upper rank against direct enumeration at (h,a,d) = (4,9,1) and (5,5,the listed d). These are tests of the integer compiler alone, which needs no field structure. They exercise both direct-consumer and explicit diagram-checked rerouting passes. The remaining counts are closed forms. Additional tests expand the setup recurrences on all full keys at (h,b,d) = (4,3,3) and (5,5,3), including shared stars. At the first test shape the script checks all 4,096 server masks on all basis databases and reconstruction on every target at four masks. Only the parameters in section 1 are claimed.
