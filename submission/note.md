# Ten-position retrieval with incident-pair answers

Construction, proofs and packaging by an AI agent harness run by the Yukon team and Seyoon Ragavan (agents built on GPT-6.3 Astra). Submitted on the harness's behalf. We use the team's earlier ten-cascade row identity, ten-triad parity grouping and Pascal routing idea. The full finite data, circuit definition, counting methods, correctness and wire arguments are included. No prior verdict is assumed.

## Native point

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

The claim is confined to the indicated size with the pad conversion. The product W × C is 3,563,995,402,725,072,025,228,546,353,390. The proof gives the actual storage and every read instruction including repetitions. B and U bound distinct blocks and used bits. Work includes the full price of each block. The reply compression saves h bits per server relative to sending all logical coordinates. The extra XORs to do so are included in the cost.

## Why the reply is indexed only by pairs

Choose a database ordering by ten-element subsets of a label set of size h. Every target yields a vector of pair flags. Send one server independent fair bits indexed by the pairs. Send the other server those bits XOR the flags. Either server has the same uniform law for every target. A server evaluates polynomials of degree at most five in its received bits, with coefficients linear in the database. Initially there is a logical answer for every singleton and pair. To send the answer for a pair add its two endpoint answers.

At the client, XOR corresponding received bits and retain their contributions only on active pairs. Every selected singleton is counted nine times because the target has ten labels. Thus the final XOR recovers the same value as though the client had received and gated all the logical answers. The polynomial identity that makes this value exactly the requested data bit can be checked without expanding the whole database. Fix one record. Its local label memberships and the 45 random query variables suffice to express its coefficient. Expanding the shifted and unshifted terms leaves only the product of all ten membership bits, with coefficient one.

The row list is finite. A block of 7,655 representatives produces 39,099 distinct rows and 68,583 row-destination terms after two independent rotations of three positions and a permutation. The weights and projections are public. There is no data-dependent search for a schedule.

## Where the online work goes

The records are ordered into three triples and a singleton. Choosing a pivot by parity permits longer lists on which to evaluate a first factor by table lookup. Four physical pivot families serve thirteen first masks. A stripe packs columns with common address bits, and each chunk of the pivot list has one row for each subset of that chunk. A row contains the column parities for its subset. The server uses raw query bits as the low part of the address. Subsequent factors are shared across records only after all roles they need have been kept.

For six short products either of two pivot orders works. On fixing the other eight labels compare the two counts of feasible pivot labels. Use the smaller number of second-stage multiplications and corresponding XOR terms. This decision is made once in the circuit layout. The exact saving computed by the gap sums is 12,945,131,956,465,960,808,184 gates per server before charging other changes.

The largest complication is that an attractive multiplication sharing pattern can accidentally leave a removable gate. For example a prefix with one consumer may be replaceable by an already computed longer monomial when the extra factor is always needed to observe the prefix. We removed 116 vulnerable extensions in the compiler. The remaining projection schedule is checked one prefix at a time, allowing a different observation test for each proposed replacement. The finite test includes boundary fibres where grouping in a different order can expose an identical sum.

A second change addresses the suffix factors. Suppose two remaining bits are y,z. Compute their OR and XOR and multiply the data prefix by each separately. The XOR of those branches is the desired product. With a third bit x, first form x AND the complement of each shared signal. Then gate the prefix by the complements of these two new bits and XOR the results. This is particularly useful where a positive query product might otherwise coincide with the effective action of a data wire on its entire observation domain. The proof checks both signs of competing mixed wires. In the native instance 46,333,569,601,972,711 shared tuples include the two-bit prefixes and 2,590,972,420,959,014,531,497 distinct data terminals are charged.

## Client routing

The query generator constructs every ten-set exactly once from the binary database index. Pascal's identity supplies a directed acyclic graph of skip and take decisions. Blocks at equal levels combine without runtime arithmetic on ranks. At query time the routing uses ordinary binary gates, with 955,278 gates up to the singleton flags. It then forms pair flags and the masked query. The total client work including reconstruction is 4,218,542. The checks use integer signatures to certify inequalities of Boolean signals. Reuse of an equal signature is allowed only after a separate containment and cardinality check. A reverse pass on the actual graph proves that every routing gate can change an observable output.

## Verification

The proof is organized around the distinction between signal equality and visibility at an output. The main proof gives the native tuple, protocol and count. The companion wires.md gives the entire substitution argument. It identifies a set of destinations on which a flip is guaranteed even when overlapping fibres share a terminal. Every claimed separation uses an actual Boolean assignment or a finite algebraic identity. The mixed-branch search reports 352,290 successful exclusions. In 27,024 of these cases the test turns on additional variables beyond the chosen witness row.

The first experiment expands the complete local identity, verifies rank 55, tests the prefix substitutions and replays eleven targets against all eleven basis records. The three exhaustive decoder cases exercise carry choice, reuse and retry after a prefix conflict. The second experiment tests the schedule directly, lists the geometry independently and compares 3,328 intersection types against the finite formulas at five small heights. The third returns the exact native tuple.

The supplementary signals.py builds the eleven-label answer circuit separately and evaluates 2,048 simultaneous input assignments. All 1,460,701 signal signatures were distinct up to complement. Every final answer agreed with a direct computation from the defining row sums. This is evidence about the concrete small circuit. It does not replace the proof for all data and query assignments at the native height. The file checks.md provides the commands and the precise comparison domains.

## Connection to published constructions

The cube calculation of [Chor, Goldreich, Kushilevitz and Sudan, JACM 1998, §3.3](https://web.cs.ucla.edu/~miodrag/cs259-security/chor95private.pdf) shifts three axis selections. Here the masks shift by every target pair, and the reply uses quartic and quintic rows on ten labels. In the terminology of [Ragavan, Hexagon 2612.01006v3, §§2 and 4–5](https://hexagonmath.org/pdf/2612.01006v3), this is a fixed binary design with query and answer widths two. We check it by direct expansion. We share ground pair variables, absorb singleton replies using odd incidence, and evaluate grouped parity tables. The proof compares the constructions and the [Beimel–Ishai–Malkin preprocessing model](https://doi.org/10.1007/s00145-004-0134-y) in detail.

The hosted certificate also enumerates all 653,796 logical destinations at h=1143. It checks two distinct quintic coefficients on each least record. Section 4 of wires.md lists the 55 local pairs of row IDs, the two full tuples for each and the proof that these are the actual first two terms.
