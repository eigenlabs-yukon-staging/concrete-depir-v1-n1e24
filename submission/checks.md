# Reproducing the finite checks

The theorem is for the one native tuple in proof.md. The universal arguments are the local polynomial expansion, the counting identities and the substitution proofs, including the explicitly bounded finite enumerations. The small geometry checks and eleven-label signal experiment provide separate consistency tests. They do not extrapolate sampled results to the native height.

Run in the submission directory with Python 3 and the standard library.

```sh
echo '{"mode":"small_case_test","k":24}' | python3 -I -B costs.py
echo '{"mode":"certificate","k":24}' | python3 -I -B costs.py
echo '{"mode":"size","k":24}' | python3 -I -B costs.py
python3 -I -B signals.py
```

## Local checks and decoder

The first command contains the following computations.

|Function|Domain and expected result|
|---|---|
|algebra|39,099 rows and 68,583 terms. The expanded set of odd keys is exactly {1023}. The 55 logical differences have binary rank 55 on the stated assignments.|
|prefix_audit|3,583 prefix names. The 159,016 successful row observations support 352,290 mixed-branch exclusions, of which 27,024 use an extra nonempty subset.|
|library|1,032 signed monomial tests and 3,664 signed branch tests. The 28 branch matches only use the gate itself or its descendants.|
|route_check|14, 15 and 17 labels. Gate counts 507, 690 and 1,311, with 0, 2 and 0 earlier signals reused.|
|check|Both counts of pivot changes give one at height 11. The total saving is twelve gates.|
|replay|All 121 target and basis-record combinations on 11 labels. The 78 reads return 120 used positions counting multiplicities.|

The decoder cases test both block-selection modes. Fourteen labels exercises reordering after a prefix collision. Fifteen exercises signature reuse, including the explicit containment proof, and runs again with the same cleanup as the native compiler. Seventeen exercises mode one. The exhaustive decoder comparisons have 1,001, 3,003 and 19,448 valid addresses. Every code path building a counted routing gate is shared with the native procedure.

In prefix_audit a sufficient observation can be inspected as an explicit tuple of small sets. After the search the variables k, h, u, x and op specify the tested path and the alternative. The tuple q,V,W identifies the witness row, enabled prefix variables and additional outside variables. The local query has exactly ((q outside M) union V union W) enabled. The variable output identifies one logical coordinate with an odd change independent of uncertain routes. Section 6 of wires.md explains why this is a certificate on every record of that path, including at native projection boundaries.

## Schedule and geometry

The second command checks the entire routing table. It verifies that each prefix uses actual row variables, all later masks and destinations avoid removed positions, third steps remove exactly one new endpoint, every moved prefix takes the prescribed drop, the six switchable groups have exactly the required two first-mask choices, and all ordinary first masks remain used. The unsigned prefix sets are unique at each level. The counts of rows with one, two, three, four, five and six routes are respectively 37,752, 610, 635, 21, 27 and 54.

|Row size|Early factors|Removed positions|Routes|
|---|---|---|---:|
|4|2|4|957|
|5|2|3|5,736|
|5|2|4|25,407|
|5|3|3|180|
|5|3|4|9,140|

The field branches lists [number of routes, number of rows]. The field routes follows the table order above. The field quintics gives height 1143, ground_checked 653,796, minimum_distinct 504 and the 55 triples [local destination mask, private first ID, remaining second ID] tabulated in section 4 of wires.md. This last check visits every native singleton and pair on its least record. It independently verifies that two different sets of five ground query variables are present there. The geometry tests below have their own smaller domains.

The direct geometry test does not use the parity parser to list the records. It stably sorts each triple by the size of the label's parity class. This places an outlier first and leaves a monochromatic triple unchanged. It enumerates 75,582 records across heights 10 through 18. It counts the nonempty columns and anchor groups, checks the common addresses within each group, and compares the number of first-pivot exchanges with the two gap sums.

At heights 10 through 14 the same test identifies each actual record fibre by an integer bit set, with one bit per record. Set intersection on these integers as objects gives common fibres. This compares 264 projection types, 3,328 intersection types and the sharing corrections against polynomial and evaluate. It also forms the set of ground tuples, including every two-bit prefix, before comparing the union count to product_count.

|Ground size|Records|Distinct shared tuples|
|---|---:|---:|
|10|1|7,708|
|11|11|22,597|
|12|66|43,722|
|13|286|74,806|
|14|1,001|120,882|

The third command computes the actual native point, including the full Pascal routing graph and all finite projection sums. It returns the two equal server vectors and the exact decimal scores.

## Independent eleven-label signal construction

The fourth command uses the row table and counts from costs.py and independently builds the data supports, orientations, fold orders, mixed products and answer sums. It has no role in evaluating the native costs. For this small height each read uses a column of length one or two. The returned parity is computed directly from the data and the selected query bits. The raw defining sum is evaluated separately without contractions. The test checks every actual pair reply against it.

For each query and database input take a deterministic 2,048-bit assignment vector from Python's Random(872). A signal vector is the simultaneous result on these 2,048 valid assignments. Let L=2^2048−1. Store the smaller of v and L XOR v, reduced modulo 2^61−1. If two Boolean functions agree up to sign on all valid assignments, their stored integers have to be equal. Pairwise inequality therefore proves separation of the tested signals. Hash collisions would cause a failed assertion, never a false claim of inequality.

On eleven labels the script confirms 1,460,701 distinct signed classes. The count includes 1,460,514 answer gates, 120 used read positions, 55 query variables, 11 basis data variables and the zero constant. Every one of the 55 answers also matches the direct evaluation on all 2,048 assignments. The step through the row list independently confirms the minimum of 504 quintic terms per logical destination, and the assembly loop verifies the first two quintics are on the same record and are different rows.

This last experiment proves functional distinctions in the small instance. Functional distinction alone would not rule out a substitution masked by later gates. The observation and activation arguments in wires.md handle that stronger condition.

## Reading the size output

The size command returns a JSON object with one point in `pts` and five exact decimal values in `claimed_scores`. Both fields can be compared directly with the corresponding fields of the protected check input. For each server the entries in order are S, R, B, U, GA, GP, Cq and Ca. All large integers use decimal strings to preserve precision. The function `native_points()` retains the full native data, including the intermediate counts.
