# Chained subset tables: CGKS two-server PIR with Four-Russians tables and a shared-entry chain

> Written against `rules.md` revision 6.4, sections 2 to 8. The scheme is the basic Chor–Goldreich–Kushilevitz–Sudan
> two-server XOR scheme over rows of `ℓ = 2^λ` bits, with the rows grouped `g` at a time and each group stored as a
> table of all its subset-XORs (the Beimel–Ishai–Malkin "precomputed subset sums" idea), plus one new ingredient: the
> tables are offset by a running prefix so that consecutive groups share one entry and no entry is identically zero.
> Every cost below is exact for the circuits described. `costs.py` evaluates the cost theorem (§0) and lists the 17
> native points (§6).

Notation. `w = 32768` (one block). `[m] = {0, …, m−1}`. For a bit vector `s ∈ {0,1}^g`, `int(s) = Σ_π s_π 2^π`, and we
identify `s` with `int(s) ∈ [0, 2^g)`; `e_π` is the unit vector with `int(e_π) = 2^π`; `1^g` is the all-ones vector.
`[P]` is 1 if `P` holds and 0 otherwise. All arithmetic on bits is over F₂; ⊕ is XOR. `T = 2^g − 1`.

## 0. The theorem

**Theorem.** Let `g ≥ 1`, `G ≥ 2` and `λ ≥ 15` be integers. Put `ℓ = 2^λ`, `b = ℓ / w = 2^(λ−15)`, `R = G·g` and
`T = 2^g − 1`. There is a two-server PIR scheme for databases of `n0 = R·ℓ = G·g·2^λ` bits, with perfect correctness
and perfect one-server privacy, whose two servers are identical and have, for each server `j ∈ {1, 2}`,

| Quantity | Value |
|---|---|
| `S_j` (bits stored) | `G·T·ℓ` |
| `R_j` (read nodes) | `G·b` |
| `B_j` (distinct blocks read, worst case) | `G·b` |
| `U_j` (distinct stored bits used, worst case) | `G·ℓ` |
| `G_A,j` (answer gates) | `G·ℓ + 2g − 1 − [g = 1]` |
| `G_P,j` (preprocessing gates) | `ℓ·(G·T − g)` |
| `C_q,j`, `C_a,j` (message lengths) | `R`, `ℓ` |

and, for the client,

    G_Q = cnt(R) + R,          G_R = 4ℓ − 3,

where `cnt` is the integer function defined by the explicit recursion below (both arguments on the right are smaller
than `N`, so it is well founded; it is the exact gate count of the one-hot decoder of §4.4 by Lemma 4). **No count in
this theorem is procedure-defined** in the sense of rules §3/§8: every quantity is this explicit integer expression,
and `costs.py` evaluates exactly these expressions.

    cnt(1) = cnt(2) = 0,   cnt(3) = 1,
    cnt(N) = cnt(2^klo) + cnt(U) + N − [N_top = 1]      for N ≥ 4,
    with k = ⌈log₂ N⌉, klo = ⌊k/2⌋, U = ⌈N / 2^klo⌉, N_top = N − (U − 1)·2^klo.

Hence the scored costs are

    W = 2·G·ℓ + 2g − 1 − [g = 1],   S = G·T·ℓ,   C = G·g + ℓ,
    L = cnt(G·g) + G·g + 4ℓ − 3,     P = ℓ·(2·G·T − g),

with error bounds `ε_c = ε_p = 0` (perfect). The theorem holds for every `(g, G, λ)` in the stated range.

## 1. The scheme

**Rows and index.** The database `x ∈ {0,1}^{n0}` is cut into `R` rows of `ℓ` bits: row `r ∈ [R]` is
`x_r = (x_{rℓ}, …, x_{rℓ+ℓ−1})`. The index `i ∈ [n0]` arrives as `⌈log₂ n0⌉ = λ + ⌈log₂ R⌉` binary wires; its low `λ`
bits are the column `c = i mod ℓ` and its remaining bits are the row `ρ = ⌊i/ℓ⌋ ∈ [R]` (both are wiring because
`ℓ = 2^λ`). Rows are grouped: group `γ ∈ [G]` consists of rows `γg, …, γg + g − 1`, and row `γg + π` is "row `π` of
group `γ`".

**Offsets and entries.** For `γ ∈ [G]` let the offset be the prefix XOR of all earlier groups,

    c_γ = ⊕_{r < γg} x_r          (so c_0 = 0, and c_{γ+1} = c_γ ⊕ ⊕_{π<g} x_{γg+π}),

and for every `s ∈ {0,1}^g` let the entry be

    E_γ(s) = c_γ ⊕ ⊕_{π : s_π = 1} x_{γg+π}       (an ℓ-bit string).

Two facts drive everything: (F1) `E_γ(s) ⊕ E_γ(s ⊕ e_π) = x_{γg+π}` for every `s` and `π`; (F2) `E_γ(1^g) = c_{γ+1} =
E_{γ+1}(0)` for `γ < G − 1` (consecutive groups share one entry), and `E_0(0) = 0`.

**Stored structure (both servers identical).** The *distinct* entries are `E_γ(s)` for `γ ∈ [G]`, `s ∈ [1, 2^g)`
(`G·T` of them; by (F2) every `E_γ(0)` with `γ ≥ 1` is one of them, and `E_0(0) = 0` is not stored). Give
`E_γ(s)` (for `s ≥ 1`, and also for `s = 0` when `γ ≥ 1`) the position

    pos(γ, s) = γ·T + s − 1 ∈ [0, G·T),

which is consistent with (F2): `pos(γ, 0) = γT − 1 = pos(γ − 1, T)`. Cut every entry into `b` pieces of `w` bits
(piece `β` holds bits `βw, …, βw + w − 1` of the entry). The structure consists of `b` regions of `N_E = G·T` blocks;
block `β·N_E + pos(γ, s)` holds piece `β` of `E_γ(s)`. So `S_j = b·N_E·w = G·T·ℓ`, every block is full, and block
addresses run over `[0, ⌈S_j/w⌉) = [0, b·N_E)`.

**Query.** The client draws `z ∈ {0,1}^R` (`R` fair coins) and sends `q_1 = z` and `q_2 = z ⊕ e_ρ`, where `e_ρ` is the
indicator vector of `ρ` in `{0,1}^R`. A query `q ∈ {0,1}^R` is read as `G` selectors: `s_γ = (q_{γg}, …, q_{γg+g−1})`
for group `γ`. The client keeps `c`.

**Answer.** On query `q` with selectors `s_0, …, s_{G−1}`, server `j` computes, for every piece `β ∈ [b]`,

    A^β = ([s_0 ≠ 0] ∧ X_0^β) ⊕ ⊕_{γ=1..G−1} block(β·N_E + pos(γ, s_γ)),

where `X_0^β` is the block read for group 0: for `g = 1` it is block `β·N_E + 0` (piece `β` of `E_0(1)`), and for
`g ≥ 2` it is block `β·N_E + t` with `t = (int(s_0) − 1) mod 2^g`. (When `s_0 ≠ 0`, `t = pos(0, s_0)` and `X_0^β` is piece
`β` of `E_0(s_0)`; when `s_0 = 0`, `t = 2^g − 1 = pos(1, 1)` is a valid block of the region because `G ≥ 2`, and its
content is masked off.) The answer is `a_j = (A^0, …, A^{b−1})`, `ℓ` bits. By (F2), for every `γ ≥ 1` the block
`β·N_E + pos(γ, s_γ)` is piece `β` of `E_γ(s_γ)`, including `s_γ = 0`; and because `E_0(0) = 0` the group-0 term equals
piece `β` of `E_0(s_0)` for every `s_0`. Hence

    a_j = ⊕_{γ ∈ [G]} E_γ(s_γ(q_j)).                                   (1)

**Reconstruction.** The client computes `d = a_1 ⊕ a_2` (`ℓ` bits) and outputs `d_c`, selected by a multiplexer tree
indexed by `c`.

## 2. Correctness

Fix `x`, `i` (so `ρ = γ*·g + π*` and `c`) and `z`. The selectors of `q_1 = z` and `q_2 = z ⊕ e_ρ` agree on every group
`γ ≠ γ*`, and on group `γ*` they differ exactly in bit `π*`. By (1) the terms of groups `γ ≠ γ*` cancel in `a_1 ⊕ a_2`,
and by (F1) the remaining term is `E_{γ*}(s) ⊕ E_{γ*}(s ⊕ e_{π*}) = x_{γ*g+π*} = x_ρ`. So `d = x_ρ` and
`d_c = x_{ρℓ+c} = x_i`, for every database, index and coin string: correctness is perfect (`ε_c = 0`). (F1) holds
because the two entries have the same offset `c_γ` and their subsets differ exactly in row `π`.

## 3. Privacy

Server `j`'s view is its structure (a fixed function of `x`), and the query `q_j`; the servers use no coins, and the
blocks read and the answer are deterministic functions of `(DS_j, q_j)`. `q_1 = z` is uniform on `{0,1}^R`, and for
every fixed `e_ρ`, `q_2 = z ⊕ e_ρ` is uniform too. So each server's view has the same distribution for every two indices:
privacy is perfect (`ε_p = 0`).

## 4. Circuits and exact gate counts

A gate is any function of at most two input bits (cost 1); wires, fan-out and constants are free (rules §3). Negations
are folded into the truth table of the consuming two-input gate; the only NOT gate anywhere is `t_0` below, which
feeds a read address only (the case the rules exempt from absorption). `costs.py` re-measures every count below on a
gate-level simulation of the whole protocol at small parameters (§6).

### 4.1 Preprocessing: `S_j = G·T·ℓ`, `G_P,j = ℓ·(G·T − g)`

For each of the `ℓ` columns independently, compute the entries' bits in the order `γ = 0, 1, …`, and within a group in
increasing `s = 1, …, 2^g − 1`, by

    E_γ(s) = E_γ(s ⊕ 2^h) ⊕ x_{γg+h},   h = ⌊log₂ s⌋ (the highest set bit of s),

where `E_γ(0)` is `E_{γ−1}(T)` (already computed) for `γ ≥ 1` and the constant 0 for `γ = 0`. For `γ = 0` and `s = 2^h`
(a unit vector) this is `0 ⊕ x_h = x_h`, a wire: these `g` entries cost nothing. Every other step has two non-constant,
distinct inputs, and so is one gate: `T − g` gates for group 0 and `T` for each of the `G − 1` other groups, i.e.
`G·T − g` gates per column. No two of these gates have the same input pair (the pair `(E_γ(s ⊕ 2^h), x_{γg+h})`
determines `γ`, `h` and `s`), so no merging occurs, and every gate's output is stored. Total `G_P,j = ℓ·(G·T − g)`;
`S_j = G·T·ℓ` bits are written. The correctness of the recursion is (F1) together with (F2).

### 4.2 Answer: `R_j = B_j = G·b`, `U_j = G·ℓ`, `G_A,j = G·ℓ + 2g − 1 − [g = 1]`

*Reads.* For every piece `β ∈ [b]` and group `γ ∈ [G]` there is one read node: `G·b` read nodes.
- `γ ≥ 1`: offset wires are the `g` selector wires `s_γ` themselves (an unsigned number `int(s_γ)`), constant base
  `β·N_E + γT − 1 ≥ 0`. The address is `β·N_E + pos(γ, s_γ) ∈ β·N_E + [γT − 1, (γ+1)T − 1] ⊆ β·N_E + [0, G·T)`.
- `γ = 0`, `g = 1`: constant address `β·N_E` (no offset wires).
- `γ = 0`, `g ≥ 2`: offset wires `t = (t_0, …, t_{g−1})`, the binary value of `(int(s_0) − 1) mod 2^g`, constant base
  `β·N_E`. The address lies in `β·N_E + [0, 2^g − 1] ⊆ β·N_E + [0, G·T)` because `G ≥ 2`.

So every address lies in `[0, b·N_E) = [0, ⌈S_j/w⌉)` on every execution, and adding the constant base is the only
operation on an offset.

*Address and mask gates (`g ≥ 2` only, `2g − 1` gates).* The decrement-by-one borrow chain on `s_0` (bits LSB first):

    t_0 = NOT s_0                                      (1 NOT gate, feeds the read address only)
    b_1 = NOT s_0                                      (a literal, absorbed below; no gate)
    t_j = s_j ⊕ b_j                 for j = 1..g−1     (g − 1 gates; t_1 = XNOR(s_1, s_0))
    b_{j+1} = b_j ∧ NOT s_j          for j = 1..g−1     (g − 1 gates; b_2 = NOR(s_0, s_1))

By induction `b_j = [s_0 = … = s_{j−1} = 0]` (the borrow into bit `j`), so `t = int(s_0) − 1 mod 2^g`, and
`b_g = [int(s_0) = 0]`; the mask `[s_0 ≠ 0] = NOT b_g` is absorbed into the masking AND gates. For `g = 1` the mask
is the wire `s_0` and there are no address gates.

*Data gates.* For every answer bit (there are `ℓ`): one AND gate `X_0 ∧ [s_0 ≠ 0]`, then `G − 1` XOR gates combining
the `G` terms. That is `ℓ + (G−1)ℓ = G·ℓ` gates, all with non-constant, distinct inputs. Total
`G_A,j = G·ℓ + (2g − 1) − [g = 1]`.

*Distinct blocks and used bits.* No execution reads more than `G·b` distinct blocks. When every selector equals
`1` (for `g ≥ 2`, `s_0 = 1` gives `t = 0`), the reads of group `γ ≥ 1` hit positions `γT` and group 0 hits position 0,
all distinct, so the worst case is exactly `B_j = G·b`. Every bit of every block read feeds an AND or XOR gate, so
`U_j = w·B_j = G·ℓ` (worst case, exact). The answer is `ℓ` output wires.

### 4.3 Reconstruction: `G_R = 4ℓ − 3`

`ℓ` XOR gates form `d = a_1 ⊕ a_2`; a complete binary multiplexer tree over the `ℓ = 2^λ` bits of `d`, indexed by the
`λ` wires of `c` (level `t` uses `c_t`), uses `ℓ − 1` multiplexers `MUX(s, u, v) = u ⊕ (s ∧ (u ⊕ v))` of 3 gates each.
Total `ℓ + 3(ℓ − 1) = 4ℓ − 3`. (This is the same construction as `build_mux_tree` of the reference circuits.)

### 4.4 Query: `G_Q = cnt(R) + R`

The query circuit takes the `⌈log₂ R⌉` wires of `ρ` and the `R` coins `z`, outputs `q_2 = z ⊕ e_ρ` (`q_1 = z` and the
client state `c` are wiring). It is a one-hot decoder `dec(R)` producing literals `e_r = [ρ = r]`, `r ∈ [R]`, valid for
every `ρ ∈ [0, R)`, followed by one gate `q_{2,r} = z_r ⊕ e_r` per `r` (an XNOR when the literal `e_r` is negated):
`R` gates, all with distinct inputs (the coins are distinct) and never constant (`e_r` is not constant since `R ≥ 2`).

**The decoder `dec(N)`** (`build_decoder` in `costs.py`). Input: the `k = ⌈log₂ N⌉` bits of `v ∈ [0, N)`, LSB first.
Output: `N` literals (a wire or its negation) `e_r` with `e_r = [v = r]` for every `v ∈ [0, N)`.
- `N = 1`: `e_0 = 1` (constant). `N = 2`: `e_0 = NOT v_0`, `e_1 = v_0` (literals, no gates).
- `N = 3`: `e_0 = NOR(v_0, v_1)` (one gate), `e_1 = v_0`, `e_2 = v_1`. On `[0, 3)` these are exact: `v_0 = 1` only at
  `v = 1` and `v_1 = 1` only at `v = 2`.
- `N ≥ 4`: with `klo, U, N_top` as in §0, build `Lo = dec(2^klo)` on bits `[0, klo)` and `Hi = dec(U)` on bits
  `[klo, k)`. For `r ∈ [N]` write `r = u·2^klo + v'` (`v' < 2^klo`). If `u = U − 1` and `N_top = 1`, set
  `e_r = Hi_u` (no gate); otherwise `e_r = AND(Hi_u, Lo_{v'})` (one gate, negated inputs absorbed).

*Correctness.* For `v ∈ [0, N)`, the high part `⌊v/2^klo⌋` lies in `[0, U)` and the low part in `[0, 2^klo)`, so by
induction `Hi` and `Lo` are exact there and `AND(Hi_u, Lo_{v'}) = [v = r]`. When `N_top = 1`, the only valid `v` with
high part `U − 1` is `v = N − 1`, so `Hi_{U−1} = [v = N − 1]`.

**Lemma 4 (exact count).** For every `N ≥ 1`, `dec(N)` has exactly `cnt(N)` gates.

*Proof.* Induction on `N`. For `N ≤ 3` it is read off the definition (0, 0 and 1 gates). For `N ≥ 4` the two
sub-decoders act on disjoint bit windows, so no gate of one can merge with a gate of the other, and by induction they
have `cnt(2^klo)` and `cnt(U)` gates (`2^klo < N` and `U < N`). Every top-level AND takes one input from each window,
so it merges with no sub-decoder gate and with no other top-level AND (distinct `(u, v')` pairs), and it never folds:
its inputs are two distinct non-constant wires (`Lo` has `klo ≥ 1` bits and `Hi` has `U ≥ 2` outputs, so neither
returns the constant of `dec(1)`). There are `N` top-level outputs, of which exactly `[N_top = 1]` is a wire rather
than an AND. Hence `cnt(N) = cnt(2^klo) + cnt(U) + N − [N_top = 1]`. ∎

`costs.py` evaluates `cnt` by exactly this recursion (memoised); at the listed points the recursion has depth at most 7,
e.g. `cnt(909494701773) = 909496622008`. As supplementary evidence (not as a procedure-defined count),
`small_case_test()` also builds `dec(N)` and checks that its gate count equals `cnt(N)` and that it is exact on
`[0, N)`, for every `N ≤ 1100` and eight larger `N`.

So `G_Q = cnt(R) + R`, and the whole query circuit is exactly the decoder plus the `R` output gates.

## 5. No padding (rules §5, kinds 1 to 5)

1. *Stored bits.* Group `γ ≥ 1` reads positions `γT − 1 + s` for all `s ∈ [0, 2^g)`, group 0 reads positions `[0, 2^g)`
   (for `g = 1`, position 0, and group 1 reads positions 0 and 1); the union over executions is all of `[0, G·T)` in
   every region, and every bit of every block read feeds a gate. There are no headers, alignment gaps or unused tails.
   `E_0(0) = 0` is the only identically-constant entry and it is not stored. No stored entry is identically zero:
   each `E_γ(s)` with `s ≠ 0` or `γ ≥ 1` contains at least one row of the database.
2. *Message bits.* Every query bit is a selector bit and feeds a read address (or, for `g = 1`, the group-0 mask
   gate, and for `g ≥ 2` the group-0 borrow chain), and changing it changes the answer for some database; the `R` coins
   are independent, so no two query bits are always equal. Answer bit `v` of piece `β` is the XOR of selected entries'
   bit `v` and depends on distinct database bits for distinct `(β, v)`; no answer bit is ignored by the client (the
   reconstruction is a complete multiplexer tree over `d`, over every `c ∈ [0, ℓ)`).
3. *Gates and reads.* (Preprocessing) each gate's output is a stored bit, a distinct non-constant linear form, so it
   cannot be replaced by a constant, an input, or another existing wire. (Answer) each XOR gate combines two terms that
   are independent non-constant functions of the database, and the masking AND is needed whenever `s_0 = 0` and the
   masked block is non-zero; the borrow-chain gates (`g ≥ 2`) are each observable: for `s_0 ≠ 0` the offset must equal
   `int(s_0) − 1` exactly (distinct positions hold distinct entries, which differ for some database), and the mask must
   be 0 at `s_0 = 0`. Writing `(input values; output)`: `t_0` is 0 at `s_0 = 1` and 1 at `s_0 = 2`, so it is neither
   constant nor equal to `s_0`; `t_j` (`1 ≤ j < g`, inputs `s_j, b_j`) takes `(1, 1; 0)` at `s_0 = 2^j`,
   `(0, 0; 0)` at `s_0 = 1` and `(1, 0; 1)` at `s_0 = 2^j + 1`, which rules out `0, 1, s_j, ¬s_j, b_j, ¬b_j`;
   `b_{j+1}` (`1 ≤ j < g − 1`, inputs `b_j, s_j`) takes `(1, 0; 1)` at `s_0 = 2^(j+1)`, `(1, 1; 0)` at `s_0 = 2^j` and
   `(0, 0; 0)` at `s_0 = 1`, which rules out the same six; and `b_g` is 1 exactly at
   `s_0 = 0`, where the mask must remove a non-zero block, and 0 at `s_0 = 1` and `2^(g−1)`, where its inputs `b_{g−1}`
   and `¬s_{g−1}` are 1 respectively. (Query) each `q_{2,r}` depends on its own coin `z_r` and no other wire does except `z_r` itself,
   while `e_r` is not constant. Each decoder AND output `e_r = [v = r]` is not constant (`N ≥ 2`); it is not equal on
   `[0, N)` to `Hi_u` because row `u` has at least two valid low parts whenever the gate is built (rows `u < U − 1` are
   full, and the top row has `N_top ≥ 2` low parts when the gate is built); it is not equal to `Lo_{v'}` because every
   low part occurs in at least two valid rows (`U ≥ 3` when `N ≥ 5`; for `N = 4`, `U = N_top = 2`). More generally every
   other wire of the decoder is the indicator `[v_J = p]` of a pattern on a strict sub-window `J` of the bits, which
   misses either all low bits or all high bits of the top level; varying the missed part inside the valid range keeps
   `[v_J = p]` but changes `[v = r]`, so no gate equals another existing wire. (Reconstruction) the `d` gates and the
   multiplexers are each observable since `d = x_ρ` is an arbitrary row. There are no dead gates and no standalone NOT
   gates except `t_0`, which feeds a read address only. `small_case_test()` additionally runs an exact single-gate
   output-level scan (replacement by `0`, `1`, or any existing non-descendant wire, plain or negated, over every valid
   index and every coin string) on the query circuits and decoders at small parameters, and an exhaustive replacement
   scan of the answer circuit with its read nodes over every query and every database (or 24 random databases) at
   small parameters; none finds a removable gate.
4. *Static duplicate reads.* Two read nodes of the same piece address ranges that meet in at most one position for
   different groups `γ, γ+1 ≥ 1` (position `(γ+1)T − 1`) and in two positions for groups 0 and 1, and they coincide only
   for some selector values; reads of different pieces lie in different regions. No read is a static duplicate.
5. *Error-only subcircuits.* There is no randomness except the client's `R` coins, which are needed for privacy; the
   scheme is perfect.

## 6. Listed points and the cost script

`costs.py` lists 17 native points `(g, G, λ)`; `point(g, G, lam)` evaluates exactly the expressions of §0, with
`cnt` evaluated by its defining recursion (Lemma 4). They are

- `(1, 5^24, 24)`: `n0 = 10^24` exactly, `S = n` (the only listed point with `S ≤ n`);
- `(g, ⌈10^24/(g·2^λ)⌉, λ)` for `(g, λ) ∈ {(1,40), (2,39), (2,40), (3,40), (4,39), (4,40), (5..12, 40), (13,38), (13,40)}`.

Every listed point pads to `n = 10^24` (`n0 ≥ n`) and satisfies §4.3 at that size (`n ≤ S ≤ 631·n`). The headline
point of `submission.json` is `(g, G, λ) = (1, 909494701773, 40)`, `n0 = 1000000000000078903246848`:

| | value |
|---|---|
| `W` | `2000000000000157806493696` |
| `S` | `1000000000000078903246848` |
| `C` | `2009006329549` |
| `L` | `6217037834882` |
| `P` | `1999999999999058294865920` |

`small_case_test()` (run by the `small_case_test` initial run, about 7 s) checks: (i) `dec(N)` gate count `= cnt(N)` and
exactness for every `N ≤ 1100` plus eight larger `N`; (ii) the exact single-gate output-level scan of decoders and
query circuits; (iii) the query circuit's size `= cnt(R) + R` and its outputs on every index `i < n0` for three coin
strings, at 13 small parameter sets (including `g = 13`); (iv) a full gate-level simulation of the protocol at 11
small parameter sets `(g, G, λ, w')` with a small block width `w'` in place of `w` (the circuits are the same with `w`
replaced by `w'`): preprocessing circuit, answer circuit with explicit read nodes (address = constant base plus the
unsigned value of the offset wires, asserted in range), query and reconstruction circuits; it checks the client's
output equals `x_i` for every index and several databases and coin strings, and that the measured `S_j`, `R_j`,
`G_A,j` (gates feeding answer outputs or read addresses), `G_P,j`, `G_Q` and `G_R` equal the closed forms; and the
redundancy scan of the answer circuit described in §5.

## 7. Relation to published constructions, and what is new

- The query/answer structure is the basic two-server XOR scheme of Chor, Goldreich, Kushilevitz and Sudan
  (FOCS 1995 / JACM 1998): `q_2 = q_1 ⊕ e_ρ`, each server XORs the selected rows.
- Storing every subset-XOR of each group of `g` rows, so that one table lookup replaces `g` AND/XOR steps and server
  work drops by a factor `≈ g` at a storage cost of `(2^g)/g`, is the precomputation idea of Beimel, Ishai and Malkin,
  "Reducing the servers' computation in private information retrieval: PIR with preprocessing" (CRYPTO 2000), itself a
  "Four Russians" trick.
- New here: (a) the *prefix offsets* `c_γ`, which make consecutive tables share an entry, so each group costs
  `2^g − 1` stored entries instead of `2^g`, and no stored entry is the zero vector (the single zero entry `E_0(0)` is
  handled by the decrement-and-mask of group 0 rather than stored); for `g = 1` this gives storage exactly `n0` with
  work `2·n0`; (b) the block-level layout that makes every read address a plain constant base plus the selector bits,
  with no address gates for `γ ≥ 1`; (c) exact concrete counts, including the range-aware one-hot decoder of §4.4.
- At `n = 10^24` the family gives the first points with storage `S ≤ 4n` (budgets `σ = 1, 1.1, 2, 4`), and
  communication and client work around `2·10^12` and `6·10^12` bits/gates.
