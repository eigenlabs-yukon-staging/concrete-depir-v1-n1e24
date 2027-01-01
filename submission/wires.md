# Wire proof for the ten-position protocol

This is part of the native theorem in proof.md. A substitution here redirects all users of one gate or read to a constant or a possibly complemented existing non-descendant wire. A descendant depends on the tested wire through the circuit graph and cannot be used as a substitute. All claims below are on the entire native input domain. The finite tests inside costs.py are exact. The separate eleven-label example in signals.py illustrates the argument and supplies no native assumption.

## 1. Cases and notation

|Tested signal|Reason a change can be seen|Separation argument|
|---|---|---|
|Preprocessing parity|Stored output|Distinct nonempty supports, proof.md, Physical layout|
|Client routing, pair flags and masked queries|Disjoint propagated effects and explicit message wires|Pascal routing decoder in proof.md|
|Client reply differences and reconstruction|Test on a target equal to a record|Section 2|
|Server mixed branches and complete terms|Unconditional XOR paths|Sections 3 and 4|
|Server answer sums and final two XORs per pair|Unconditional XOR paths|Sections 3 and 4|
|Read positions, data prefixes and their partial sums|A fixed output change under a chosen set of query bits|Sections 5 through 8|
|Pure OR, XOR and three-bit gates|All settings of two or three bits on one record|Section 9|

Fix a record D. On its ten labels, a pair denotes both a local mask and its image, as determined by D. Lower-case letters in Boolean expressions are query bits. Write [M] for the product of the query bits in a set M of factors. For a single-record database with the bit of D equal to one, a wire linear in the data evaluates to its coefficient at D.

All local query assignments can occur because each query is uniform. The calculations can use different assignments to exclude different alternatives. The protocol does not execute any proof checks.

## 2. Reconstruction

Set the target equal to D and take the single-record database. Denote the 55 differences between the two logical reply vectors by δ. They are linearly independent as functions of the local first-server query bits. Here is a finite certificate. In algebra() construct 256 simultaneous assignments. In increasing two-bit mask order, perform eight successive updates of z ← (1664525z+1013904223) mod 2^32 from a single initial value 19. Concatenate the eight words for that mask, first most significant. The second-server query on D complements the resulting vectors. Evaluate each row at both and add its difference to its destinations. Elimination using the highest remaining nonzero bit gives rank 55. A relation on the full domain would also hold on this list.

For an internal pair ij the transmitted difference is δ_ij + δ_i + δ_j. Here and below addition on signals means XOR. For a pair meeting D only at i the difference is δ_i. Disjoint pairs contribute zero. Only the internal pairs are gated through.

* In any XOR of gated terms the coefficient at the independent vector δ_ij is precisely the inclusion bit for the internal pair ij. Vary D to distinguish any two sums, including single terms and zero.
* For an ungated difference at e, take D containing e. Its gated output changes whenever it changes. Another difference lacks δ_e, and any non-descendant sum omits the gated term at e. Conversely no gated sum equals even its own earlier ungated difference. Take D meeting that difference's pair at just one endpoint. Then the difference is a single δ_i, outside the span of the internal pair combinations.
* An input answer for a given pair has a private degree-five term on a record containing it. The term is private among all 55 logical coordinates. Its highest-degree part survives either shift and the endpoint additions. Differences and gated sums have degree at most four in the coins. Here D can contain the pair of the input answer and also any tested pair needing its gate open. These degree comparisons use the unique multilinear representation of Boolean functions, which follows by evaluating on input subsets in order of size.
* Zero data exclude complemented data alternatives. Compare zero and single-record data with the same coins and target to exclude data-independent alternatives. Gates after the differences have unconditional XOR paths.

## 3. Server visibility and coefficient types

At a fixed query every server signal except the query-only logic is linear homogeneous in the data. The change in an earlier data signal passes forward linearly because any multiplier on its path is query-only. At a mixed terminal both branches flip according to those multipliers and their net effect is multiplication by the tail product.

For one tested data gate carrying D, every downstream factor and destination can be read in D's coordinates. At each contraction the already removed roles are absent in the rest of the route. Thus the affected logical destinations lie on D even if other records enter later folds. For tests of pure query gates we instead restrict initially to a single nonzero record D, with the same consequence.

Converting logical changes on D to actual messages is injective. A pair consisting of i in D and any label outside D reveals the singleton change at i. Then internal pairs give the remaining changes. There is always an external label. This proves that one nonzero logical change suffices.

The following table describes the coefficients on D before answer assembly. A wire outside its record support has coefficient zero.

|Type|Coefficient on its support|
|---|---|
|Used read bit or early data wire|[M], with one, two or three factors|
|Two-bit mixed branch|[P] times either O or T|
|Three-bit mixed branch|[P] times either (NOT x) OR O or (NOT x) OR T|
|Complete terminal|[q], with four or five factors|

Here O=y OR z and T=y XOR z. The pair y,z is in increasing ground colex order and x, when present, is the last bit. The two branches for the triple follow from complementing x AND (NOT O) and x AND (NOT T) at their consumers. Each input of each displayed tail function is essential. No one tail input has to be one for the function to be one. The necessary positive factors of a mixed branch are therefore exactly P. The coefficient depends on every variable of its complete row. These facts, checked also on the two- or three-bit truth tables, are used repeatedly.

## 4. Gates having unconditional XOR paths

With a fixed record the complete terminals are distinct positive monomials, one per row. A terminal may serve several destinations but never reaches a given logical destination twice. Equal record sets on routes of a row use just one terminal. Distinct record sets are separated on a record in their symmetric difference. A mixed branch goes directly into the terminal XOR, so it too has a noncancelled effect.

A mixed branch identifies its full row by essential variables and its early factors by necessary positive variables. With the row, prefix and fibre fixed, the ground tail order is fixed. There is at most one copy of either branch, by terminal coalescence. The two Boolean branch functions differ and neither is a monomial. In the unique multilinear representation each mixed coefficient has **at most one monomial of degree five**. For a pair tail there can only be the product of all prefix and both tail variables. For a triple the mixed tail function is 1 + x + xO or 1 + x + xT. Again only the full product can have degree five.

**Lemma (first two terms at every native destination).** Fix a ground singleton or unordered pair G. Let D be the increasing ten-set formed by adding to G the smallest 10−|G| labels outside it. This is the least record containing G by the first differing label. In the answer fold for G, the first two terms both have D in their data support. Their coefficients on D are distinct squarefree quintics, each appearing exactly once in the entire fold.

**Finite certificate.** Number the 38,142 distinct length-five rows from zero in lexicographic order of their increasing five-tuples of decimal masks. For each such row m form A(m) by collecting the destinations over all its routes. The certificate checks there is no repetition in this collection. For local a let I(a) be the increasing list of IDs with a in A(m). A pair's eligible first IDs have A(m)={a}. A singleton's eligible IDs have singleton part of A(m) equal to {a}. Let i be the least eligible ID and j the least member of I(a) other than i. The table below gives **both actual tuples** along with these IDs. Its smallest count of distinct rows is 504. For example, mask 3 uses first ID 17289 and second ID 6903. The former is private and the latter comes earlier in the unrestricted order.

To recompute the table directly, expand the representatives under the nine permutations in proof.md and insert each destination into a set keyed by the sorted five-tuple, ignoring quartics. Sort the keys, collect I(a) and apply the two minimum rules above. The hosted certificate instead reads the final routed rows in costs.py, function quintic_witnesses, and returns triples [a,i,j] in quintics.local_ids. Thus multiple routes of one row cannot be counted as different quintics.

|a|Distinct rows|First ID|First factor masks|Second ID|Second factor masks|
|--:|--:|--:|---|--:|---|
|1|558|12336|10,17,132,288,576|1256|3,24,132,288,576|
|2|558|6949|9,17,132,288,576|1256|3,24,132,288,576|
|3|504|17289|12,17,96,384,640|6903|9,17,96,132,768|
|4|558|6933|9,17,130,288,576|3516|5,24,130,288,576|
|5|504|12267|10,17,96,384,640|6898|9,17,96,130,768|
|6|504|7389|9,18,96,384,640|7333|9,18,96,130,768|
|8|792|919|3,17,132,320,544|925|3,17,160,260,576|
|9|1524|4269|5,96,129,272,514|905|3,17,96,132,768|
|10|1524|2003|3,96,129,272,516|917|3,17,132,288,576|
|12|1524|6533|6,96,129,258,528|3186|5,17,130,288,576|
|16|588|7455|9,18,132,288,576|7522|9,18,160,320,516|
|17|744|12997|10,20,96,144,768|8770|9,34,129,260,576|
|18|744|7970|9,20,96,144,768|6903|9,17,96,132,768|
|20|744|7354|9,18,96,144,768|6898|9,17,96,130,768|
|24|1944|1305|3,33,65,132,768|905|3,17,96,132,768|
|32|594|87|3,9,132,320,528|88|3,9,144,260,576|
|33|978|12639|10,18,130,260,576|1240|3,24,130,260,576|
|34|978|6946|9,17,132,272,576|1240|3,24,130,260,576|
|36|978|6918|9,17,129,258,576|3499|5,24,129,258,576|
|40|1974|891|3,17,80,132,768|896|3,17,80,260,640|
|48|972|81|3,9,130,260,576|82|3,9,130,320,516|
|64|678|189|3,10,132,288,528|198|3,10,144,260,544|
|65|1008|12514|10,18,34,132,768|8468|9,34,36,144,768|
|66|1008|6802|9,17,33,132,768|6809|9,17,33,260,640|
|68|1008|6798|9,17,33,130,768|6807|9,17,33,258,640|
|72|2058|823|3,17,33,132,768|825|3,17,33,260,640|
|80|1068|6927|9,17,130,260,544|6931|9,17,130,288,516|
|96|828|6926|9,17,130,260,528|6928|9,17,130,260,576|
|128|816|33|3,9,48,260,576|35|3,9,48,320,516|
|129|1366|910|3,17,96,260,520|33|3,9,48,260,576|
|130|1366|491|3,12,48,258,576|33|3,9,48,260,576|
|132|1366|31|3,9,48,258,576|34|3,9,48,320,514|
|136|1608|826|3,17,33,320,516|837|3,17,34,260,576|
|144|1590|51|3,9,66,260,544|53|3,9,66,288,516|
|160|1780|9|3,9,17,260,576|11|3,9,17,320,516|
|192|2038|8|3,9,17,260,544|10|3,9,17,288,516|
|256|816|25|3,9,48,132,576|29|3,9,48,192,516|
|257|1366|903|3,17,96,132,520|25|3,9,48,132,576|
|258|1366|484|3,12,48,192,514|25|3,9,48,132,576|
|260|1366|21|3,9,48,130,576|28|3,9,48,192,514|
|264|1608|822|3,17,33,132,576|831|3,17,34,132,576|
|272|1590|45|3,9,66,132,544|49|3,9,66,160,516|
|288|1780|3|3,9,17,132,576|7|3,9,17,192,516|
|320|2038|2|3,9,17,132,544|5|3,9,17,160,516|
|384|1464|80|3,9,96,516,528|72|3,9,96,132,528|
|512|816|23|3,9,48,132,320|27|3,9,48,192,260|
|513|1366|902|3,17,96,132,264|23|3,9,48,132,320|
|514|1366|462|3,12,48,130,320|23|3,9,48,132,320|
|516|1366|19|3,9,48,130,320|26|3,9,48,192,258|
|520|1608|824|3,17,33,192,260|829|3,17,34,132,320|
|528|1590|43|3,9,66,132,288|48|3,9,66,160,260|
|544|1780|1|3,9,17,132,320|6|3,9,17,192,260|
|576|2038|0|3,9,17,132,288|4|3,9,17,160,260|
|640|1464|76|3,9,96,260,272|78|3,9,96,260,528|
|768|1464|68|3,9,96,132,144|70|3,9,96,132,272|

**Transfer to the actual fold.** The role permutation of D is a bijection. Let a be the unique mask mapped to G. A row contributing at D to G has exactly one route for a, and D belongs to exactly one fibre on it. The removed roles are disjoint from a, as checked for every route, so every record in that fibre contains G. Its least record must therefore be D. Merging identical fibres keeps their least record and only merges within a row. Conversely, a term of this fold with least record D must arise from one of these local rows, since at D only a maps to G. This gives a bijection between I(a) and quintic terms of this fold having least record D. The private condition transfers on D by the same bijection of labels. For a private row no other destination of the relevant class occurs anywhere on its routes. A competing destination in the same class at D would contribute there if present. The prescribed private-first rule thus selects i, and the remaining least-record then row order selects j. Quartics come later.

The hosted certificate additionally visits **all 653,796 destinations** at h=1143. It reconstructs D and its role permutation for each G, verifies the image of a and maps each of the two five-tuples to its actual ground edges. It codes an unordered edge u<v as hu+v, injective because v<h. The resulting sets X,Y have five distinct elements each and both set differences are nonempty. These monomials may share factors. Their supports in the basis of squarefree monomials are disjoint singletons. With only D nonzero, enabling just X and then just Y realizes respectively (1,0) and (0,1) on these terms.

At any later step, a term whose fibre misses D contributes zero there. A term meeting D has a different row by the bijection, and the induced permutation on edges preserves distinctness. Uniqueness of multilinear Boolean representation now keeps both coefficients present in every partial sum of length at least two. This separates each such sum from every single terminal, mixed branch, earlier data signal and read position, all of which have at most one degree-five monomial on D.

In the basis (record, complete row), terms in any one logical sum have disjoint supports. Indeed the local destination is unique for a fixed record and ground coordinate, and the record belongs to one cell on that route. Each new term strictly enlarges the support. Each pair fold retains a quintic private among all coordinates. A singleton fold retains one private among singletons. These terms separate partial sums of different coordinates and prove linear independence of the completed logical answers.

The last two additions per pair form the sum of two singletons and then that sum plus the pair answer. Independence separates all these combinations. To compare to a partial fold at a given logical coordinate, use a record containing just one chosen endpoint and avoiding the partial fold's label or one of the labels of its pair. Such an endpoint can always be chosen. On that record the final combination has the nonzero singleton coefficient and the partial fold has zero. The final combination cannot have support within a single terminal or earlier fibre either. Its coefficient is nonzero on records containing just one endpoint with otherwise arbitrary labels, whereas each such fibre fixes at least six labels.

All these signal changes have unconditional nonzero effects under XOR propagation. For a terminal the set of affected destinations is nonempty and confined to a single record's labels. This is enough by section 3. For each final addition there is a direct XOR path. Zero data exclude complemented data signals. Varying data at a fixed query excludes data-independent alternatives.

## 5. A finite visibility test for earlier data wires

For an earlier wire pick any record D in its support and let M be its set of factors. The coefficient is [M]. Fix a set S of query factors on D disjoint from M. Turn on all factors of S and turn off all other query bits except those of M. The bits of M remain free. We now determine whether toggling the wire is observable for every one of those free assignments.

Each continuation corresponds to a row q containing M. Its change is multiplied by [q outside M]. No factor in M is repeated. The continuation therefore passes the change precisely if q outside M is contained in S. Its final routing is independent of the free bits. For each logical destination count active continuations modulo two. If we are uncertain whether a route uses the tested wire, discard the affected destinations altogether. A single surviving odd destination proves observation, with no assumption on what happened at the discarded ones.

The function prefix_audit classifies a tested wire by a name k. This is a classification of **paths through D**. The rules below do not assume that different drops yield different fibres. Let p=(f,g) in the compiler's stored order, even at cells with reversed multiplication. The set M is the unordered set of actual factors already multiplied.

|Name|Wire represented|Rows through this wire on D|
|---|---|---|
|(f,)|One used read position or a partial or completed first-mask sum|All ordinary continuations at f. Short prefixes using f as a potential first mask are possible.|
|p|Second multiplication before folding|Every continuation at this ordered prefix, independent of its actual order on D.|
|(f,g,D₀)|A nontrivial second-stage fold to drop D₀|Every route at this drop. Deeper nested short drops are also possible. See below for extra ordinary folds.|
|(f,g,D₀,e,F)|Shared third multiplication or any of its folds|Every route using this third product.|
|(f,g,−1)|A nontrivial new fold to the union of the first two masks|Every moved route at this prefix.|
|(f,g,−2)|A nontrivial second parallel fold Y when its cell is also the full union cell|Every route at Y and every moved route at this prefix.|

The name of a singleton fold is the name of its actual input wire because a singleton fold adds no gate. Partial sums follow the same rule as completed sums for their contributing records.

For the parallel case let E be the full first pair. The two heads X,Y drop E and respectively the two different endpoints of g. If the union cell equals a Y-cell, every X-cell in it consists of just one E-cell. Thus a **nontrivial** X-fold always feeds the extra fold when there is one, and it is safe to include moved rows at X. For a nontrivial Y-fold the union cell either is larger, in which case moved rows do not pass through Y, or equals this Y-cell, giving name −2. If only X exists the extra fold uses X. The code checks that moved rows use the first drop in the ordering. This exhausts the boundary cases even when equality holds only for some cells of a projection.

A row with a single route in the indicated certain class is guaranteed. For multiroute rows conservatively mark *all* destinations of such a row uncertain if any one of its routes can use the wire. This allows the first route on an equal fibre to supply the actual product and still propagate to other destinations. For short orders the two possible first masks are both included in the uncertainty set whenever they are designated first masks. Treat deeper nested short continuations conservatively too. No discarded case can cancel a surviving destination.

### Exact integer check

For a fixed k, store the set of destinations of each possible row q as the integer with bits at their mask numbers. The routine obs is equivalent to

    known = uncertain = 0
    for d in {4,5}
        for T a subset of S with size d minus size(M)
            q = sorted union of M and T
            if q is guaranteed then known XOR= destinations(q)
            otherwise if q is possible then uncertain OR= destinations(q)
    return known AND (NOT uncertain)

Keep the guaranteed rows q for which obs is nonzero at S=q outside M. Call them witnesses and let C₀ be their intersection. Every name has at least one witness. The check visits 13 names with one factor, 1,410 with two, and 2,160 with three. There are 159,016 successful (name,row) tests. These are constant-size local computations, independent of the number of native cells.

## 6. Eliminating different prefix coefficients

Fix the tested wire, D and M as in section 5. On each witness test, observation is independent of the database. First compare zero data and a singleton database at D with [M]=1. A data-independent candidate cannot give both answers. At zero data any complemented data candidate also fails. A remaining data alternative must agree on D as a function of every free assignment.

**Single monomial.** Its factors must include every factor in M, by varying the free bits individually. Its factors must also be in C₀, by setting all the free bits to one on each test. The following checks in prefix_audit use exactly that interval of sets.

* For one factor, C₀=M.
* For two or three factors, no complete quartic is between M and C₀. If M has two factors, any shared cubic in this interval was built on the same ordered prefix and, when relevant, the same drop. For −2 the corresponding head must be Y. On D that cubic uses the tested gate, so it is a descendant.
* An enclosing quintic can match only on a witness of length five and only if it is that very witness. Its single guaranteed route passes through the tested wire. A length-four witness makes the match impossible.

**Mixed branch with necessary positive set P different from M.** Every factor of P must lie in C₀. Its row u must contain M because its restriction must depend on every free bit. The check iterates all actual candidates with these two properties and skips a mixed descendant only for a guaranteed single-route path. It tries both OR and XOR, and for a triple all three choices of the last ground bit. This covers every ground ordering. If |M|=1 no P of size at least two can lie in C₀.

Here is the test in full. Let b(y,z) be OR or XOR, as appropriate. A two-bit branch is [P]b. A three-bit branch is [P]((NOT x) OR b). For each proposed alternative do the following.

    for a witness row q
        for a subset W of u outside q
            S = (q outside M) union W
            for a subset V of M
                evaluate the alternative on exactly S union V
                if the result differs from [V=M] and obs(k,M,S) is nonzero
                    keep this witness and stop the search for this alternative

The current code records q,V,W, recovers the least surviving destination and checks it has size one or two. The equality test [V=M] is one exactly when all M factors are active. The check obtains a separating witness on every one of 352,290 branch trials. It uses a nonempty W on 27,024 of them. These are counts of trials, with repetitions allowed across local cases. The search requires only one witness per candidate, even though it allows arbitrary height-dependent coincidences in projection sizes.

## 7. Equal prefix set and containment of fibres

It remains possible that a proposed monomial or mixed branch has necessary positive factors exactly M. Its record support must contain the tested support. For any missing record, set just its data bit and use any section 5 witness with all M factors one. The candidate is zero and the tested bit is one.

The compiler has unique unordered two-factor and shared three-factor prefixes. For a record this uniquely identifies the relevant multiplication, with its pivot order fixed on that record. Before the terminal, wire supports at one factor, at short two-factor prefixes and at shared three-factor prefixes are nested along a path and disjoint between cells of a level. The same holds for the sums going into any one ordinary drop. All nontrivial additions strictly enlarge support. A superset in such a chain already uses the tested wire.

The only extra containment issue is the ordinary two-factor stage. Two nontrivial parallel partials vary in different endpoints, so neither contains the other. A new union fold from X starts with variation across Y keys and uses at least two X-cells. Such a partial varies in both directions. It cannot equal either parallel partial. If a Y-cell already is the whole union cell, its wire is reused. Thus equal support with the same factors means the same wire, or a mixed consumer downstream of that wire.

Consider strict containment without descent, for example when a union fold through X contains a partial of Y. Choose an extra record D' in the candidate. In a successful observation test from D with all M bits on, the mixed tail function, if present, must be one to agree. It is constant across that candidate cell at fixed query. Turn on the prefix factors of D' too. The two records agree outside f union g. Any newly needed query edge either has a label outside D or joins two of D's original prefix roles. The tested continuation on D avoids both first-pair roles and cannot repeat g. Thus none of the newly enabled bits affects observation. None affects the mixed tail on D' either, because its factors are disjoint as query variables from its prefix and its ground tail is fixed throughout the cell containing D. With just D' nonzero, the tested wire is zero and the candidate one, a contradiction.

## 8. Earlier signals versus answer accumulators

Set the free bits to one on a witness test. In a partial fold containing only quintics, the only possible nonzero term on D would have to use exactly the five enabled factors. If this occurs it is the guaranteed witness row, hence its unique route uses the tested wire. A four-factor witness cannot activate any quintic.

For an accumulator that has reached the quartics, all quintics for that destination are already present. Choose a fresh D' containing that destination and otherwise disjoint from D. This is outside the tested support since every prefix cell fixes at least six labels. On D' at most the query bit of the destination pair itself is constrained by the original test. For each local pair there is a quintic for it avoiding that pair as a factor, checked in algebra(). This degree-five monomial survives either value of that one bit. Another quintic containing the fixed bit can only have lower degree after restriction. For a singleton there is no common query bit. Set the other bits on D' so its coefficient is nonzero. With just D' nonzero the old signal is zero but the proposed accumulator is one, leaving observation on D unchanged.

For either of the final two additions at a pair, choose D' containing only one endpoint and otherwise fresh. The corresponding singleton coefficient is nonzero. This proves the same exclusion. The argument applies to used read positions as degree-one signals. Distinct partners have distinct address words within a table and disjoint tables have disjoint addresses. Every read has a nonempty used position. A replacement of a whole read would in particular have to replace such a position.

## 9. Pure query gates

Choose an actual use of the tested two-bit gate on a record D. Among all such uses on D take one with a shortest complete row. Use the singleton database at D. Set all factors of this row except the tested two to one, every other query bit outside the two to zero, and leave the tested bits arbitrary. The third multiplier on a triple use is one. The change in the selected terminal propagates for every assignment of the two bits. No other active use can cancel the chosen destination. It would have to use a subset of those outside factors, and a strict subset would be shorter. Equality gives the same row, with a unique contribution to the destination.

For a tested three-bit gate H or J use any actual occurrence and enable its two prefix factors, leaving all three inputs free. No quartic contains a three-bit gate. On the one-record database another active contribution with the same three factors and the same two prefix factors would again be the same row. This gives visibility on the entire three-bit cube. Existence of each required use follows from first-route coverage of every tail in algebra().

**Truth-table comparison.** A matching function must depend on every free bit. Each candidate monomial, pure gate or mixed branch uses at most five distinct query bits on D. In library represent its free bits by distinct symbols and its other variables by zero or one. There are at most five minus the number of free bits fixed ones. Enumerate words of lengths one through five over this alphabet, requiring each free symbol exactly once. For each word compare both signs of its product to the two gates being tested. Also split the word after two or three symbols, using the leading symbols as the candidate's tail and the rest as its prefix. The only allowed prefix lengths are zero for pure gates and two or three for mixed gates. Evaluate the formulas in section 3 and both signs by ordinary bitwise operations on four or eight truth entries.

There are 1,032 signed monomial trials with no agreements and 3,664 signed branch trials with 28 agreements. On every agreement the candidate uses the same initial pair and the same OR or XOR gate. For a tested triple it also uses the same last variable. Consequently the agreement is the tested gate itself or a descendant. Repeated constant symbols here simply allow different outside variables to receive the same fixed value.

In an accumulator of quintics alone the only possible nonzero coefficient on D is the product of all five enabled or free variables. Its two signs have already been excluded. For an accumulator containing all quintics, or a final pair addition, choose D' as in section 8. The tested tuple uses at least three ground labels, so D' misses one even if the destination is a pair. No contribution of D' can use the tested gate. At each chosen assignment of the free bits one can make the coefficient at D' nonzero, as proved in section 8. Toggling that record therefore changes the candidate without changing either the pure gate or its visibility. This excludes both signs and completes the wire proof.
