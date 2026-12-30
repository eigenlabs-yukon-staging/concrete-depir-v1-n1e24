# Cube chained subset tables: three-dimensional CGKS with prefix-offset subset-XOR tables

> Written against `rules.md` revision 6.4, sections 2 to 8. The scheme is the Chor–Goldreich–Kushilevitz–Sudan
> two-server scheme on a three-dimensional cube with the covering code `{000, 111}` (each server answers for its own
> cube and its three distance-one neighbours), with the two full contractions that the servers must perform done by
> table lookups in two precomputed copies of the database: Beimel–Ishai–Malkin subset-XOR tables, chained by prefix
> offsets so that consecutive tables share one entry. Every cost below is exact for the circuits described. `costs.py`
> evaluates the cost theorem (§0) and lists the 12 native points (§6). **No count is procedure-defined** (rules §3,
> §8): every quantity is an explicit integer expression proved below.

Notation. `w = 32768`. `[m] = {0, …, m−1}`. For `s ∈ {0,1}^g`, `int(s) = Σ_π s_π 2^π`, and we identify `s` with
`int(s)`; `e_π` is the `π`-th unit vector, `1^g` the all-ones vector. `[P]` is 1 if `P` holds and 0 otherwise. All
arithmetic on bits is over F₂; ⊕ is XOR. `d(g) = 2g − 1 − [g = 1]`.

## 0. The theorem

**Theorem.** Let `α ≥ 15`, `β`, `g_A ≥ 1`, `G_A ≥ 2` and `g_B ≥ 2` be integers with `2^β ≥ 2g_B + 1`. Put
`N_1 = 2^α`, `N_2 = 2^β`, `N_3 = G_A·g_A`, `T_A = 2^{g_A} − 1`, `T_B = 2^{g_B} − 1`, `G_B = ⌈N_2 / g_B⌉` (so `G_B ≥ 3`),
`h_B = N_2 − (G_B − 1) g_B` (so `1 ≤ h_B ≤ g_B`), `E_B = (G_B − 1) T_B + 2^{h_B} − 1`,
`ℓ_A = N_1 N_2`, `ℓ_B = N_1 N_3`, `Σ = N_1 + N_2 + N_3`. There is a two-server PIR scheme for databases of
`n0 = N_1 N_2 N_3` bits, with perfect correctness and perfect one-server privacy, whose two servers are identical and
have, for each server `j`,

| Quantity | Value |
|---|---|
| `S_j` | `G_A T_A ℓ_A + (E_B + 1) ℓ_B` |
| `R_j` | `(G_A ℓ_A + (G_B + 1) ℓ_B) / w` |
| `B_j` (worst case) | `(G_A ℓ_A + (G_B + 1) ℓ_B) / w` |
| `U_j` (worst case) | `G_A ℓ_A + (G_B + 1) ℓ_B` |
| `G_A,j` | `G_A ℓ_A + (G_B + 1) ℓ_B + d(g_A) + d(g_B) + N_1(2N_2 − 1) + N_2(2N_1 − 1) + N_3(2N_1 − 1)` |
| `G_P,j` | `ℓ_A (G_A T_A − g_A) + ℓ_B (E_B − g_B + G_B − 2)` |
| `C_q,j`, `C_a,j` | `Σ`, `Σ` |

and, for the client,

    G_Q = cnt(N_1) + cnt(N_2) + cnt(N_3) + Σ,        G_R = 3Σ − 1,

where `cnt` is the integer function defined by the explicit, well-founded recursion (both arguments on the right are
smaller than `N`)

    cnt(1) = cnt(2) = 0,   cnt(3) = 1,
    cnt(N) = cnt(2^klo) + cnt(U) + N − [N_top = 1]      for N ≥ 4,
    k = ⌈log₂ N⌉, klo = ⌊k/2⌋, U = ⌈N / 2^klo⌉, N_top = N − (U − 1)·2^klo;

it is the exact gate count of the decoder of §4.5 (Lemma 5). Since `ℓ_A` and `ℓ_B` are multiples of `w = 2^15`
(`α ≥ 15`), `R_j` is an integer. Scored costs: `W = w·R_j + G_A,j`, `S = S_j`, `C = 2Σ`, `L = G_Q + G_R`,
`P = S_j + G_P,j`. Error bounds: `ε_c = ε_p = 0` (perfect).

## 1. The scheme

### 1.1 Cube and the CGKS identity

Index the database as `x_{a,b,c}` with `(a, b, c) ∈ [N_1] × [N_2] × [N_3]`, bit number `i = a + N_1 b + N_1 N_2 c`.
The index arrives as `⌈log₂ n0⌉ = α + β + ⌈log₂ N_3⌉` wires; `a` is its low `α` bits, `b` the next `β` bits and `c` the
remaining bits (wiring, since `N_1, N_2` are powers of two; `c < N_3` because `i < n0`). For subsets
`X_1 ⊆ [N_1]`, `X_2 ⊆ [N_2]`, `X_3 ⊆ [N_3]` (written as indicator vectors) put
`A(X_1, X_2, X_3) = ⊕_{a ∈ X_1, b ∈ X_2, c ∈ X_3} x_{a,b,c}`.

**CGKS identity.** For every `X` and every target `(a*, b*, c*)`, with `X^1_d = X_d ⊕ {target_d}` and
`X^0_d = X_d`, `⊕_{ε ∈ {0,1}^3} A(X_1^{ε_1}, X_2^{ε_2}, X_3^{ε_3}) = x_{a*,b*,c*}`: the bit `x_{a,b,c}` is counted
`Π_d ([a_d ∈ X_d] + [a_d ∈ X_d ⊕ {target_d}])` times, which is odd exactly when every coordinate equals the target's.

### 1.2 The chained-table lemma

Let `M` rows `r_0, …, r_{M−1}` of `ℓ` bits be given, `M = (G − 1)g + h` with `G ≥ 2` and `1 ≤ h ≤ g`, `ℓ` a multiple
of `w`, and `T = 2^g − 1`. Group `γ` holds the `g_γ` rows `γg, …, γg + g_γ − 1`, where `g_γ = g` for `γ < G − 1` and
`g_{G−1} = h` (the last group may be shorter; `h = g` is the uniform case). Put `c_γ = ⊕_{r < γg} r_r` (so `c_0 = 0`)
and, for `s ∈ {0,1}^{g_γ}`, `E_γ(s) = c_γ ⊕ ⊕_{π: s_π = 1} r_{γg+π}`. Then (F1) `E_γ(s) ⊕ E_γ(s ⊕ e_π) = r_{γg+π}`,
(F2) `E_γ(1^g) = c_{γ+1} = E_{γ+1}(0)` for `γ < G − 1`, and `E_0(0) = 0`. Give `E_γ(s)` the position
`pos(γ, s) = γT + s − 1` (`s ≥ 1`, or `s = 0` with `γ ≥ 1`; consistent with (F2)). The positions used are
`[0, E)` with `E = (G − 1)T + 2^h − 1` (the last group occupies `[(G−1)T − 1, (G−1)T + 2^h − 1)`). A *table copy* of
the rows is `ℓ/w` regions of `E` blocks (or `E + 1` blocks, see "with K" below); block `pos(γ, s)` of region `β` holds
bits `βw … βw + w − 1` of `E_γ(s)`.

*Table answer.* Given selectors `s_0, …, s_{G−1}` (the bits of an `M`-bit vector `X`, `s_γ = (X_{γg}, …,
X_{γg+g_γ−1})`),
the table answer computes, for every region `β`, `([s_0 ≠ 0] ∧ X_0^β) ⊕ ⊕_{γ ≥ 1} block(β, pos(γ, s_γ))`, where
`X_0^β` is block `(β, 0)` for `g = 1`, and block `(β, t)` with `t = (int(s_0) − 1) mod 2^g` for `g ≥ 2` (position `2^g − 1
= pos(1, 1)` when `s_0 = 0`, masked). As in a single-copy analysis, its value is `⊕_γ E_γ(s_γ) = (⊕_{r ∈ X} r_r) ⊕ K`,
where `K = ⊕_{γ ∈ [G]} c_γ` does not depend on `X`.

*With K* (used for copy B only, `G ≥ 3`): each region gets one more block at position `E`, holding the matching
bits of `K = ⊕_{γ=1..G−1} c_γ = ⊕_{γ=0..G−2} E_γ(T)`; the table answer reads it at a constant address and XORs it in,
so its value is exactly `⊕_{r ∈ X} r_r`.

### 1.3 Stored structure (both servers identical)

- **Copy A** (rows along `c`): rows `r_c = (x_{a,b,c})_{a,b}` for `c ∈ [N_3]`, `ℓ_A = N_1 N_2` bits, bit `a + N_1 b`;
  `M = N_3 = G_A g_A`, groups of `g_A`; no K. `G_A T_A ℓ_A` bits.
- **Copy B** (rows along `b`): rows `r'_b = (x_{a,b,c})_{a,c}` for `b ∈ [N_2]`, `ℓ_B = N_1 N_3` bits, bit `a + N_1 c`;
  `M = N_2 = (G_B − 1) g_B + h_B`, groups of `g_B` and a last group of `h_B`; with K. `(E_B + 1) ℓ_B` bits, placed
  after copy A.

All blocks are full; `S_j = G_A T_A ℓ_A + (E_B + 1) ℓ_B`.

### 1.4 Query, answer, reconstruction

**Query.** The client draws `Z = (Z_1, Z_2, Z_3) ∈ {0,1}^{N_1} × {0,1}^{N_2} × {0,1}^{N_3}` (`Σ` coins) and sends
`q_1 = Z` and `q_2 = (Z_1 ⊕ e_a, Z_2 ⊕ e_b, Z_3 ⊕ e_c)`. It keeps the one-hot vectors `e_a, e_b, e_c` as state.

**Answer.** On `q = (X_1, X_2, X_3)` the server computes
- `T = ` table answer of copy A on selectors `X_3`: by §1.2, `T_{a,b} = (⊕_{c ∈ X_3} x_{a,b,c}) ⊕ K^A_{a,b}`;
- `V = ` table answer (with K) of copy B on selectors `X_2`: `V_{a,c} = ⊕_{b ∈ X_2} x_{a,b,c}`;
- `y_a = ⊕_{b} (X_{2,b} ∧ T_{a,b})` for `a ∈ [N_1]`, `z_b = ⊕_a (X_{1,a} ∧ T_{a,b})` for `b ∈ [N_2]`,
  `u_c = ⊕_a (X_{1,a} ∧ V_{a,c})` for `c ∈ [N_3]`;

and sends `(y, z, u)` (`Σ` bits).

**Reconstruction.** With answers `(y, z, u)` from server 1 and `(y', z', u')` from server 2, the client outputs
`⊕_{v} e_{a,v} ∧ (y_v ⊕ y'_v) ⊕ ⊕_v e_{b,v} ∧ (z_v ⊕ z'_v) ⊕ ⊕_v e_{c,v} ∧ (u_v ⊕ u'_v)`, that is
`(y ⊕ y')_a ⊕ (z ⊕ z')_b ⊕ (u ⊕ u')_c`.

## 2. Correctness

Fix `x`, `i = (a, b, c)` and `Z`. Write `X = Z` (server 1) and `X' = q_2` (server 2), `K = K^A`.

Without the offset, `y_v = ⊕_{b' ∈ X_2, c' ∈ X_3} x_{v,b',c'}`, so `A(X_1 ⊕ {v}, X_2, X_3) = A(X) ⊕ y_v`, and similarly
for `z` and `u`; server 2's quantities relate to `A(X')` the same way. So server 1 supplies the four CGKS terms
`A(X), A(X) ⊕ y_a, A(X) ⊕ z_b, A(X) ⊕ u_c` (patterns `000, 100, 010, 001`), whose XOR is `y_a ⊕ z_b ⊕ u_c`, and server 2
the four terms of patterns `111, 011, 101, 110`, whose XOR is `y'_a ⊕ z'_b ⊕ u'_c` (flipping coordinate `d` of `X'` at
the target coordinate gives back `X_d`). By the CGKS identity the XOR of all eight terms is `x_i`.

*The offset of copy A cancels.* The server actually uses `T = T° ⊕ K` (`T°` the offset-free value). This adds
`⊕_{b' ∈ X_2} K_{a,b'}` to `y_a` and `⊕_{b' ∈ X'_2} K_{a,b'}` to `y'_a`, hence `K_{a,b}` to `(y ⊕ y')_a` because
`X'_2 = X_2 ⊕ {b}`; and it adds `⊕_{a' ∈ X_1} K_{a',b}` to `z_b` and `⊕_{a' ∈ X'_1} K_{a',b}` to `z'_b`, hence `K_{a,b}`
to `(z ⊕ z')_b` because `X'_1 = X_1 ⊕ {a}`. The two contributions cancel. (`K` is the same on both servers: it is a
function of the database only.) Copy B is used once, which is why its `K` is stored and removed by the server.

So the output is `x_i` for every database, index and coin string: correctness is perfect.

## 3. Privacy

Each server's view is its structure (a function of `x`) and its query; the servers use no coins. `q_1 = Z` is uniform,
and `q_2 = Z ⊕ (e_a, e_b, e_c)` is uniform for every fixed index. Privacy is perfect.

## 4. Circuits and exact gate counts

Negations are folded into the truth table of the consuming two-input gate; the only NOT gates are the `t_0` of
§4.2 (one per copy with `g ≥ 2`), each feeding a read address only.

### 4.1 Preprocessing: `G_P,j = ℓ_A(G_A T_A − g_A) + ℓ_B(E_B − g_B + G_B − 2)`

For each column of a copy, compute `E_γ(s)` in the order `γ = 0, 1, …`, `s = 1, …, 2^{g_γ} − 1` by
`E_γ(s) = E_γ(s ⊕ 2^h) ⊕ r_{γg+h}` (`h` the highest set bit of `s`; `E_γ(0) = E_{γ−1}(T)` for `γ ≥ 1`, and the
constant 0 for `γ = 0`). The `g` unit entries of group 0 are wires; every other step is one gate with two distinct
non-constant inputs and a distinct input pair: `E − g` gates per column (`E = G·T` for copy A, `E = E_B` for copy
B). For copy B, `K = E_0(T) ⊕ E_1(T) ⊕ … ⊕
E_{G_B−2}(T)` is accumulated left to right, `K_m = K_{m−1} ⊕ E_{m−1}(T)` for `m = 2, …, G_B − 1` (`K_1 = E_0(T)`), which
costs `G_B − 2` more gates per column (`G_B ≥ 3`). Copy A: `ℓ_A(G_A T_A − g_A)`; copy B:
`ℓ_B(E_B − g_B + G_B − 2)`. Every table-entry gate output is stored; of the K gates, the last (`K = K_{G_B−1}`) is
stored and the partial sums `K_2, …, K_{G_B−2}` feed the next K gate.

*Why `g_B ≥ 2`.* With `R_γ` the XOR of the rows of group `γ`, `E_{γ}(T) = c_{γ+1} =
R_0 ⊕ … ⊕ R_γ`, so `K_m = ⊕_{γ < m, m − γ odd} R_γ`. In particular `K_2 = R_1`. For `g_B = 1` this is the single row
`r_1`, an existing input wire, so the gate computing `K_2` would be removable (rules §5 kind 3); for `g_B ≥ 2`, `R_1` is
the XOR of `g_B ≥ 2` rows and is a new linear form (see §5.3).

### 4.2 Answer reads and table gates: `R_j = (G_A ℓ_A + (G_B + 1) ℓ_B)/w`, table part `G_A ℓ_A + (G_B + 1) ℓ_B + d(g_A) + d(g_B)`

A table answer over a copy with `ℓ/w` regions has one read per group and region, plus (with K) one read per region at
the constant position `E`. Addresses: group `γ ≥ 1` uses its `g_γ` offset wires `s_γ` and constant base `(region
start) + γT − 1`; group 0 uses a constant address (`g = 1`) or offset wires `t` with constant base `(region start)`
(`g ≥ 2`). All addresses lie in the copy's region: `pos(γ, s) ∈ [γT − 1, γT + 2^{g_γ} − 2] ⊆ [0, E)` for `γ ≥ 1`, and
`t ∈ [0, 2^g − 1] ⊆ [0, E)` because `E ≥ T + 2^h − 1 ≥ 2^g` (`G ≥ 2`, `h ≥ 1`). Copy A's regions come first, then copy B's, so every address is in `[0, ⌈S_j/w⌉)`.

Group-0 address and mask gates (`g ≥ 2`, `d(g) = 2g − 1`): `t_0 = NOT s_{0,0}` (NOT gate feeding a read address);
`t_j = s_{0,j} ⊕ b_j` for `j = 1..g−1` with `b_1 = ¬s_{0,0}` absorbed (`g − 1` gates); `b_{j+1} = b_j ∧ ¬s_{0,j}` for
`j = 1..g−1` (`g − 1` gates); by induction `b_j = [s_{0,0} = … = s_{0,j−1} = 0]`, so `t = int(s_0) − 1 mod 2^g` and
`[s_0 ≠ 0] = ¬b_g`, absorbed into the masking ANDs. For `g = 1`: no address gate (`d(1) = 0`), mask `= s_{0,0}`.

Data gates per column of the table answer: one masking AND and `G − 1` XORs (`G` gates), plus one XOR with `K` for copy
B. Copy A: `G_A ℓ_A`; copy B: `(G_B + 1) ℓ_B`.

### 4.3 Answer contractions: `N_1(2N_2 − 1) + N_2(2N_1 − 1) + N_3(2N_1 − 1)`

Each `y_a` is an inner product of `N_2` selector bits with `N_2` bits of `T`: `N_2` ANDs and `N_2 − 1` XORs; each `z_b`
and each `u_c` uses `N_1` ANDs and `N_1 − 1` XORs. No AND appears twice (each AND has a distinct pair (selector wire,
data wire): `y` uses `X_2` with `T`, `z` uses `X_1` with `T`, `u` uses `X_1` with `V`). Total
`N_1(2N_2 − 1) + N_2(2N_1 − 1) + N_3(2N_1 − 1)`.

Summing §4.2 and §4.3 gives `G_A,j`.

*Distinct blocks and used bits.* All reads of copy A are in copy A's regions and all reads of copy B in copy B's; at
selectors all equal to 1 (`s_0 = 1` gives `t = 0`), the reads of each region hit positions `0, T, 2T, …, (G−2)T`,
`(G−1)T + 2^{g_{G−1}} − 2 ≥ (G−1)T` for the last group (and `E` for K), all distinct. So the worst case is `B_j = R_j`, and since every bit of every block read feeds a gate,
`U_j = w·B_j`.

### 4.4 Reconstruction: `G_R = 3Σ − 1`

For each of the `Σ` positions `v` (over the three axes): one XOR `y_v ⊕ y'_v` (resp. `z`, `u`) and one AND with the
state bit `e_v` (`2Σ` gates), then `Σ − 1` XORs combine the `Σ` products. Total `3Σ − 1`. (A state literal that is a
negated index bit, which happens only for a dimension equal to 2, is absorbed into its AND gate.)

### 4.5 Query: `G_Q = cnt(N_1) + cnt(N_2) + cnt(N_3) + Σ`

The query circuit applies a one-hot decoder `dec(N_d)` to the bits of each coordinate (disjoint bit windows) and one gate
`q_{2,v} = Z_v ⊕ e_v` per position (`Σ` gates, distinct coin inputs, never constant since `N_d ≥ 2`). `q_1 = Z` and
the state are wiring.

**The decoder `dec(N)`.** Input: the `k = ⌈log₂ N⌉` bits of `v ∈ [0, N)`, LSB first. Output: `N` literals `e_r` with
`e_r = [v = r]` on `[0, N)`.
- `N = 1`: `e_0 = 1`. `N = 2`: `e_0 = ¬v_0`, `e_1 = v_0`. `N = 3`: `e_0 = NOR(v_0, v_1)` (one gate), `e_1 = v_0`,
  `e_2 = v_1` (exact on `[0, 3)`).
- `N ≥ 4`: `Lo = dec(2^klo)` on bits `[0, klo)`, `Hi = dec(U)` on bits `[klo, k)`; for `r = u·2^klo + v'`:
  `e_r = Hi_u` if `u = U − 1` and `N_top = 1` (the top row then holds the single valid index `N − 1`), otherwise
  `e_r = AND(Hi_u, Lo_{v'})`.

Exactness on `[0, N)` follows by induction (the high part of a valid `v` lies in `[0, U)` and the low part in
`[0, 2^klo)`).

**Lemma 5 (exact count).** `dec(N)` has exactly `cnt(N)` gates. *Proof.* Induction on `N`; `N ≤ 3` by inspection.
For `N ≥ 4`, the sub-decoders act on disjoint bit windows, so none of their gates merge, and by induction they have
`cnt(2^klo)` and `cnt(U)` gates (`2^klo, U < N`). Each top-level AND takes one input from each window (two distinct
non-constant wires: `klo ≥ 1` and `U ≥ 2`, so no constant output of `dec(1)` occurs), so it folds with nothing and merges
with no other gate. Exactly `[N_top = 1]` of the `N` outputs is a wire rather than an AND. ∎

Decoders of different coordinates act on disjoint index bits, so their gates do not merge either:
`G_Q = cnt(N_1) + cnt(N_2) + cnt(N_3) + Σ`. `costs.py` evaluates `cnt` by its recursion (depth at most 5 at the listed
points). As supplementary evidence only, `small_case_test()` builds the decoders and query circuits at small sizes and
confirms the counts and outputs.

## 5. No padding (rules §5, kinds 1 to 5)

1. *Stored bits.* In every region of a copy, group `γ ≥ 1` reads positions `γT − 1 + s` for all `s ∈ [0, 2^{g_γ})`,
   group 0 reads `[0, 2^g)` (position 0 for `g = 1`), so all positions `[0, E)` are read on some execution; copy B's
   position `E_B` (K) is read on every execution. Every bit read feeds a gate. No alignment gaps; no stored entry is identically zero
   (`E_0(0) = 0` is not stored; each other entry contains a database row; and
   `K^B = ⊕_{γ ≤ G_B−2, G_B−1−γ odd} R_γ`, with `R_γ` the XOR of the rows of group `γ` of copy B, is non-zero and differs
   from every stored entry, since it contains `R_{G_B−2}` (a full group of `g_B` rows; `G_B − 2 < G_B − 1`) but not
   `R_{G_B−3}`, whereas the only entries containing all of group `G_B − 2` are `E_{G_B−2}(T)` and `E_{G_B−1}(·)`, which
   contain `R_{G_B−3}`).
2. *Message bits.* Every query bit is a selector of copy A (`X_3`) or copy B (`X_2`) and also enters the contractions
   (`X_1`, `X_2`); changing it changes some answer bit for some database. Coins are independent: no two query bits are
   always equal. Answer bits `y_a, z_b, u_c` are distinct non-constant functions; the client's reconstruction uses each
   position `v` (it is selected when the index has that coordinate).
3. *Gates and reads.* All preprocessing gates are XORs, so every preprocessing wire is a linear form over the rows of
   its column (no affine terms), and a gate is removable iff its form is 0, equals a row (input wire), or equals the form
   of another gate. *Table entries:* `E_γ(s)` with `(γ, s) ≠ (0, unit)` is `c_γ` plus a non-empty subset of group `γ`
   (or, for `γ = 0`, a subset of size at least 2), so it is neither 0 nor a single row, and distinct `(γ, s)` give
   distinct forms (the highest group with a partial or complete contribution and the subset there determine `(γ, s)`;
   (F2) identifies `E_γ(T)` with `E_{γ+1}(0)`, which is not a separate wire). *K partial sums (copy B):*
   `K_m = ⊕_{γ < m, m − γ odd} R_γ` (`2 ≤ m ≤ G_B − 1`) contains all of group `m − 1` and nothing of group `m − 2`; a
   table entry containing all of group `m − 1` is `E_γ(·)` with `γ ≥ m` or `E_{m−1}(T)`, and all of these contain
   all of group `m − 2` (`m ≥ 2`), so `K_m` differs from every table entry; distinct `m` give distinct forms (the
   largest group present is `m − 1`); `K_m` is not 0, and not a single row because it contains all of group
   `m − 1`, which has `g_B ≥ 2` rows (group `m − 1 ≤ G_B − 2` is never the short last group). A short last group
   changes none of this: its entries are `c_{G−1}` plus a non-empty subset of its rows. `small_case_test()` re-checks
   all of this exactly (`prep_linear_check`: every gate's form is non-zero, not a single row, and pairwise distinct)
   for every `g ≤ 5, G ≤ 6` without K and every `2 ≤ g ≤ 5, 3 ≤ G ≤ 8, 1 ≤ h ≤ g` with K; the same check fails for
   `g = 1` with K, as it must. In the answer, every XOR combines two
   independent non-constant data-dependent terms; the masking ANDs are needed when `s_0 = 0`; the borrow chain gates are
   observable through the read address (for `s_0 ≠ 0` the offset must be exactly `int(s_0) − 1`, and distinct positions
   hold entries that differ for some database): `t_0` takes 0 at `s_0 = 1` and 1 at `s_0 = 2`; `t_j` takes
   `(s_j, b_j; t_j) = (1, 1; 0)` at `s_0 = 2^j`, `(0, 0; 0)` at `s_0 = 1`, `(1, 0; 1)` at `s_0 = 2^j + 1`; `b_{j+1}`
   (`j < g − 1`) takes `(b_j, s_j; ·) = (1, 0; 1)` at `2^{j+1}`, `(1, 1; 0)` at `2^j`, `(0, 0; 0)` at `1`; `b_g` is 1
   only at `s_0 = 0` (where the mask must remove a non-zero block) and 0 at `s_0 = 1` and `2^{g−1}`, where `¬s_{g−1}`,
   respectively `b_{g−1}`, equal 1 — so none of them equals a constant, one of its inputs, or a negated input. The
   K-XOR of copy B is needed since `K^B ≠ 0`. Each contraction AND `X ∧ (data)` and XOR is observable (the data terms are
   non-constant and independent). In the query, each output gate depends on its own coin; each decoder AND
   `e_r = [v = r]` is non-constant, differs from `Hi_u` (its row has at least two valid low parts whenever the gate is
   built) and from `Lo_{v'}` (each low part occurs in at least two valid rows: `U ≥ 3` for `N ≥ 5`, `U = N_top = 2` for
   `N = 4`); every other decoder wire is a pattern indicator on a strict sub-window of the bits missing all low or all
   high bits of the top level, which cannot equal `[v = r]` on `[0, N)`. In the reconstruction, each XOR, AND and
   combining XOR is observable. The only NOT gates are the `t_0`, which feed read addresses only. `small_case_test()`
   runs exact single-gate scans (replacement by `0`, `1`, or any existing non-descendant wire, plain or negated) of the
   decoders and query circuits over every valid index and coin string, and of the answer circuit with its read nodes
   over every query and every database of a basis (the zero database and all `n0` unit vectors; for a fixed query the
   answer and every wire are linear in the database, so this is exact), at six small parameter sets with `Σ ≤ 14`
   (both copies, `g_A ∈ {1, 2}`, `g_B ∈ {2, 3}` including a short last group of copy B, the K read and K-XOR
   included): no removable gate.
4. *Static duplicate reads.* Reads of different copies or regions address disjoint block ranges; within a region, two
   groups' ranges meet in at most two positions and coincide only for some selector values; the K read is the only
   read of position `E_B`. No static duplicates.
5. *Error-only subcircuits.* None: the only randomness is the `Σ` query coins, and the scheme is perfect.

## 6. Listed points and the cost script

`costs.py` lists 12 native points `(α, β, g_A, G_A, g_B)` with `α = 26`, `β = 27`, `G_A = ⌈10^24 / (g_A 2^53)⌉`
(so `N_3 = G_A g_A ≥ 111022303` and `n0 ≥ 10^24`) and `(g_A, g_B) ∈ {(12,13), (12,12), (11,12), (11,11), (11,10),
(9,9), (7,7), (7,6), (6,6), (5,6), (5,5), (3,3)}` (the short last group of copy B has `h_B ∈ {1, 2, 3, 7, 8}` rows).
Every listed point pads to `n = 10^24` and satisfies §4.3 there (`4.6n ≤ S ≤ 972n ≤ 1000n`). Headline point
(claims 1–5): `(26, 27, 12, 9251859, 13)`, `G_B = 10324441`, `h_B = 8`, `n0 = 1000000049877224874049536`:
`S = 971326935875850119059341312`, `R_j = 4890638078788583424`, `G_A,j = 160256479495702945328972`,
`G_P,j = 971403858732179827099435008`, `C_q = C_a = 312348900`, `G_Q = 624762145`, `G_R = 937046699`.

`small_case_test()` (about 80 s) checks, as supplementary evidence: decoder counts `= cnt(N)` and exactness for every
`N ≤ 1100` and eight larger `N`; exact single-gate scans of decoders and query circuits; the exact preprocessing check of §5.3; query circuit sizes and outputs
at 7 small parameter sets; and a full gate-level simulation of the whole protocol at 13 small parameter sets (with
`g_B ∈ {2, 3, 4, 5}` and `h_B ∈ {1, 2, 4}`) with a
small block width `w'` in place of `w` (the circuits are the same with `w` replaced by `w'`): both preprocessing
copies, the answer circuit with explicit read nodes (addresses asserted in range), query and reconstruction circuits;
the output equals `x_i` for every index on several databases and coin strings, every closed form (`S_j`, `R_j`,
`G_A,j` counting gates that feed answer outputs or read addresses, `G_P,j`, `G_Q`, `G_R`) is re-measured, the
all-ones query attains `R_j` distinct blocks, and the answer-circuit redundancy scan of §5 passes.

## 7. Relation to published constructions, and what is new

- Chor, Goldreich, Kushilevitz, Sudan (FOCS 1995 / JACM 1998): two-server PIR with communication `O(n^{1/3})` by
  simulating the eight-server cube scheme with the covering code `{000, 111}`; this is §1.1 and §1.4.
- Beimel, Ishai, Malkin (CRYPTO 2000), PIR with preprocessing: storing subset-XOR tables of groups of `g` records to
  cut server work by a factor about `g`.
- New here: the prefix-offset chain (consecutive tables share an entry; `2^g − 1` entries per group, no zero entry
  stored), the observation that in the cube scheme the chain offset of the copy used for both `y` and `z` cancels in the
  client's XOR (so only the copy used once stores the single offset-sum `K`), the two-copy layout that turns both
  `n`-sized contractions into table lookups at addresses equal to a constant base plus selector bits, and exact
  concrete counts with a range-aware one-hot decoder whose outputs double as the client's selection masks.
- At `n = 10^24` this gives communication `6.2·10^8` bits and client work `1.6·10^9` gates (the planar
  version gives about `2·10^12` and `6·10^12`), with server work down to `0.32n` at storage `971n`.
