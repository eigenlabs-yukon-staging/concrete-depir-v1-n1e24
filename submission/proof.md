# Plain CGKS two-server PIR, planar and cubic, with no preprocessing

> Written against `rules.md` revision 6.4, sections 2 to 8. Two shapes of the Chor–Goldreich–Kushilevitz–Sudan
> two-server scheme in which each server stores the database exactly as it is (`S = n0`, no preprocessing gates, so
> `P = n0`): the planar (square) scheme and the three-dimensional scheme with the covering code `{000, 111}`. Every cost
> below is exact for the circuits described; `costs.py` evaluates the cost theorem (§0) and lists two native points
> (§6). **No count is procedure-defined** (rules §3, §8): every quantity is an explicit integer expression.

Notation. `w = 32768`; `[m] = {0, …, m−1}`; ⊕ is XOR; `[P]` is 1 if `P` holds, else 0.

## 0. The theorem

**Theorem.** (a) *Planar.* For integers `R ≥ 2` and `λ ≥ 15`, with `ℓ = 2^λ` and `n0 = Rℓ`, there is a two-server PIR
scheme for `n0`-bit databases, perfectly correct and perfectly private, whose identical servers have

| `S_j` | `R_j` | `B_j` | `U_j` | `G_A,j` | `G_P,j` | `C_q,j` | `C_a,j` |
|---|---|---|---|---|---|---|---|
| `n0` | `n0/w` | `n0/w` | `n0` | `(2R − 1)ℓ` | `0` | `R` | `ℓ` |

and client counts `G_Q = cnt(R) + R`, `G_R = 4ℓ − 3`.

(b) *Cube.* For integers `α ≥ 15`, `β ≥ 1`, `N_3 ≥ 2`, with `N_1 = 2^α`, `N_2 = 2^β`, `n0 = N_1N_2N_3` and
`Σ = N_1 + N_2 + N_3`, there is a two-server PIR scheme for `n0`-bit databases, perfectly correct and perfectly
private, whose identical servers have `S_j = n0`, `R_j = B_j = n0/w`, `U_j = n0`, `G_P,j = 0`, `C_q,j = C_a,j = Σ`,

    G_A,j = N_1N_2(2N_3 − 1) + N_1N_3(2N_2 − 1) + N_1(2N_2 − 1) + N_2(2N_1 − 1) + N_3(2N_1 − 1),

and client counts `G_Q = cnt(N_1) + cnt(N_2) + cnt(N_3) + Σ`, `G_R = 3Σ − 1`.

In both, `cnt` is the integer function defined by the explicit well-founded recursion (both right-hand arguments are
smaller than `N`)

    cnt(1) = cnt(2) = 0,  cnt(3) = 1,  cnt(N) = cnt(2^klo) + cnt(U) + N − [N_top = 1]  (N ≥ 4),
    k = ⌈log₂ N⌉, klo = ⌊k/2⌋, U = ⌈N/2^klo⌉, N_top = N − (U − 1)2^klo,

which is the exact gate count of the one-hot decoder of §4.3 (Lemma 3). Scored costs: `W = w·R_j + G_A,j`,
`S = n0`, `C = C_q + C_a`, `L = G_Q + G_R`, `P = n0`. Error bounds: `ε_c = ε_p = 0`.

## 1. The schemes

**Storage (both shapes).** Each server stores `x` itself, bit `t` at position `t`: block `β` holds bits
`βw, …, βw + w − 1`. `S_j = n0` (a multiple of `w`), no gates.

**Planar.** Row `r ∈ [R]` is `x_r = (x_{rℓ}, …, x_{rℓ+ℓ−1})`, i.e. blocks `rℓ/w, …, (r+1)ℓ/w − 1`. The index `i`
(`⌈log₂ n0⌉ = λ + ⌈log₂ R⌉` wires) splits by wiring into `c = i mod ℓ` (low `λ` bits) and `ρ = ⌊i/ℓ⌋ ∈ [R]`. The client
draws `z ∈ {0,1}^R` and sends `q_1 = z`, `q_2 = z ⊕ e_ρ`; it keeps `c`. On query `q`, the server reads every block
(constant addresses) and returns `a = ⊕_r (q_r ∧ x_r)` (`ℓ` bits). The client outputs bit `c` of `a_1 ⊕ a_2` via a
complete multiplexer tree.

**Cube.** Bit `i = a + N_1 b + N_1N_2 c` is `x_{a,b,c}`; the index splits by wiring into `a` (low `α` bits), `b` (next
`β` bits) and `c` (the rest; `c < N_3` since `i < n0`). The client draws `Z = (Z_1, Z_2, Z_3)` (`Σ` coins), sends
`q_1 = Z` and `q_2 = (Z_1 ⊕ e_a, Z_2 ⊕ e_b, Z_3 ⊕ e_c)`, and keeps `e_a, e_b, e_c`. On `q = (X_1, X_2, X_3)` the server
reads every block (constant addresses) and computes

    T_{a,b} = ⊕_c X_{3,c} ∧ x_{a,b,c},     V_{a,c} = ⊕_b X_{2,b} ∧ x_{a,b,c},
    y_a = ⊕_b X_{2,b} ∧ T_{a,b},   z_b = ⊕_a X_{1,a} ∧ T_{a,b},   u_c = ⊕_a X_{1,a} ∧ V_{a,c},

returning `(y, z, u)`. The client outputs `⊕_v e_{a,v}(y_v ⊕ y'_v) ⊕ ⊕_v e_{b,v}(z_v ⊕ z'_v) ⊕ ⊕_v e_{c,v}(u_v ⊕ u'_v)`.

## 2. Correctness

*Planar.* `q_1` and `q_2` differ only in coordinate `ρ`, so `a_1 ⊕ a_2 = x_ρ` and bit `c` is `x_{ρℓ+c} = x_i`.

*Cube.* Let `A(X_1, X_2, X_3) = ⊕_{a∈X_1, b∈X_2, c∈X_3} x_{a,b,c}`. Then `y_v = ⊕_{b∈X_2, c∈X_3} x_{v,b,c}`, so
`A(X_1 ⊕ {v}, X_2, X_3) = A(X) ⊕ y_v`, and likewise for `z` (second coordinate) and `u` (third). Server 1 thus gives
the four CGKS terms of patterns `000, 100, 010, 001` (XOR `y_a ⊕ z_b ⊕ u_c`), server 2 those of `111, 011, 101, 110`
(XOR `y'_a ⊕ z'_b ⊕ u'_c`, since flipping coordinate `d` of `q_2` at the target gives back `Z_d`). Every bit
`x_{a',b',c'}` is counted `Π_d([a'_d ∈ Z_d] + [a'_d ∈ Z_d ⊕ {target_d}])` times in the XOR of all eight terms, which is
odd exactly for the target, so the output is `x_i`. Correctness is perfect.

## 3. Privacy

Each server sees only its query (its structure is a function of `x`, and it uses no coins). `q_1` is uniform, and
`q_2` is the uniform `Z` shifted by a fixed vector, hence uniform: perfect privacy.

## 4. Circuits and exact counts

### 4.1 Answer

Every block is read exactly once at a constant address: `R_j = n0/w` read nodes, all addresses distinct and in
`[0, n0/w)`, so `B_j = n0/w` and, as every bit read feeds a gate, `U_j = n0`.

*Planar:* for each of the `ℓ` answer bits, `R` ANDs and `R − 1` XORs: `G_A,j = (2R − 1)ℓ`.

*Cube:* `T`: `N_1N_2` inner products of length `N_3` (`N_3` ANDs, `N_3 − 1` XORs each); `V`: `N_1N_3` of length `N_2`;
`y`: `N_1` of length `N_2`; `z`: `N_2` of length `N_1`; `u`: `N_3` of length `N_1`. Every AND has a distinct pair
(selector wire, data wire) — `T` uses `X_3` with `x`, `V` uses `X_2` with `x`, `y` uses `X_2` with `T`, `z` uses `X_1`
with `T`, `u` uses `X_1` with `V` — so nothing merges, and no input is constant. Summing gives `G_A,j`.

### 4.2 Reconstruction

*Planar:* `ℓ` XORs for `a_1 ⊕ a_2` and a complete multiplexer tree of `ℓ − 1` multiplexers
(`MUX(s, u, v) = u ⊕ (s ∧ (u ⊕ v))`, 3 gates) indexed by the `λ` bits of `c`: `G_R = 4ℓ − 3`.
*Cube:* per position `v` one XOR and one AND with the state bit (`2Σ`), then `Σ − 1` XORs: `G_R = 3Σ − 1`. (A state
literal that is a negated index bit, which only occurs for a dimension equal to 2, is absorbed into its AND gate.)

### 4.3 Query

The query circuit applies the one-hot decoder `dec(N)` to each coordinate's bits (`ρ` for the planar shape; `a`, `b`,
`c` on disjoint bit windows for the cube) and one gate `q_{2,v} = z_v ⊕ e_v` per position (`R`, resp. `Σ`, gates with
distinct coin inputs, never constant). `q_1` and the state are wiring.

**`dec(N)`**: input the `k = ⌈log₂ N⌉` bits of `v ∈ [0, N)`; output literals `e_r = [v = r]` (exact on `[0, N)`).
`N = 1`: `e_0 = 1`; `N = 2`: `e_0 = ¬v_0`, `e_1 = v_0`; `N = 3`: `e_0 = NOR(v_0, v_1)` (one gate), `e_1 = v_0`,
`e_2 = v_1`; `N ≥ 4`: `Lo = dec(2^klo)` on bits `[0, klo)`, `Hi = dec(U)` on bits `[klo, k)`, and for
`r = u·2^klo + v'`: `e_r = Hi_u` if `u = U − 1` and `N_top = 1` (the single valid index of the top row), else
`e_r = AND(Hi_u, Lo_{v'})`. Exactness follows by induction since a valid `v` has high part in `[0, U)` and low part in
`[0, 2^klo)`.

**Lemma 3.** `dec(N)` has exactly `cnt(N)` gates. *Proof.* Induction; `N ≤ 3` by inspection. For `N ≥ 4` the
sub-decoders use disjoint bit windows (no merging) and have `cnt(2^klo)`, `cnt(U)` gates by induction
(`2^klo, U < N`); each top-level AND has one non-constant input from each window (`klo ≥ 1`, `U ≥ 2`), so it neither
folds nor merges; exactly `[N_top = 1]` of the `N` outputs is a wire. ∎

So `G_Q = cnt(R) + R` (planar) and `G_Q = cnt(N_1) + cnt(N_2) + cnt(N_3) + Σ` (cube; decoders on disjoint windows).
`costs.py` evaluates `cnt` by its recursion; as supplementary evidence `small_case_test()` builds decoders and query
circuits at small sizes and confirms counts and outputs.

## 5. No padding (rules §5)

1. *Stored bits:* every stored bit is read on every execution and feeds a gate; no gaps or headers.
2. *Message bits:* every query bit is a selector multiplying distinct data (or data-dependent) wires, so it changes some
   answer bit for some database; coins are independent; every answer bit is a distinct non-constant function used by
   the client for some index.
3. *Gates and reads:* each AND `selector ∧ data` is observable (both inputs vary independently), each XOR combines two
   independent non-constant terms, each read's data feeds gates; the reconstruction gates are observable since
   `a_1 ⊕ a_2` (resp. `y ⊕ y'` etc.) is an arbitrary data row; in the query, each output gate depends on its own coin and
   each decoder AND `e_r = [v = r]` differs from `Hi_u` (at least two valid low parts in its row whenever it is built),
   from `Lo_{v'}` (each low part occurs in at least two valid rows: `U ≥ 3` for `N ≥ 5`, `U = N_top = 2` for `N = 4`),
   and from every other decoder wire (pattern indicators on strict sub-windows missing all low or all high bits of the
   top level). There are no NOT gates. `small_case_test()` runs exact single-gate scans (replacement by `0`, `1` or any
   existing non-descendant wire, plain or negated) of decoders and query circuits over all valid indices and coin
   strings, and of the answer circuits with their read nodes over every query and, since each answer is linear in `x`
   for a fixed query, the zero database and all unit-vector databases (an exact test): no removable gate.
4. *Static duplicate reads:* every block is read by exactly one read node.
5. *Error-only subcircuits:* none; the scheme is perfect.

## 6. Listed points and cost script

Exact values (all computed by `costs.py`; scored costs before the pad conversion, which leaves them unchanged here):

| point | `n0` | `W` | `S = P` | `C` | `L` |
|---|---|---|---|---|---|
| planar `(R, λ) = (909494701773, 40)` | 1000000000000078903246848 | 2999999999999137198112768 | 1000000000000078903246848 | 2009006329549 | 6217037834882 |
| cube `(α, β, N_3) = (26, 27, 111022303)` | 1000000004841228600344576 | 5000000058678321086590753 | 1000000004841228600344576 | 624697790 | 1561808819 |

Planar: `W = 3n0 − ℓ`, `C = R + ℓ`, `G_Q = cnt(R) + R = 1818991323781`, `G_R = 4ℓ − 3 = 4398046511101`.
Cube: `Σ = 67108864 + 134217728 + 111022303 = 312348895`, `C = 2Σ = 624697790`, `G_Q = 624762135`,
`G_R = 3Σ − 1 = 937046684`, `G_A,j = 4000000053837092486246177`, `R_j = 30517578272742572032`.

Both points have `n0 ≥ n = 10^24` and are used through the pad conversion. Their storage is `S = n0`, which exceeds
`n` by `78903246848` bits (planar) and `4841228600344576` bits (cube), i.e. by less than `5·10^{-9} n`; both are far
inside the §4.3 limits `⌈n/2⌉ ≤ S ≤ 1000 n`. `small_case_test()` (about 15 s) checks
decoder counts and exactness for every `N ≤ 1100` and eight larger `N`, exact single-gate scans of decoders and query
circuits, and full gate-level simulations of both shapes at small parameters with a small block width in place of `w`
(client output equals `x_i` for every index on several databases and coin strings; `R_j`, `B_j`, `G_A,j`, `G_Q`,
`G_R` re-measured equal to the closed forms; answer-circuit redundancy scan).

## 7. Relation to published constructions

Both shapes are the classic schemes of Chor, Goldreich, Kushilevitz and Sudan (FOCS 1995 / JACM 1998): the planar
two-server XOR scheme and the two-server simulation of the eight-server cube scheme with the covering code
`{000, 111}`. New here are only the exact concrete counts (including the range-aware one-hot decoder, whose outputs
double as the cube client's selection masks) at these parameters. At `n = 10^24` they give the first points with
`P = n0 ≈ n` (one unit per stored bit and no preprocessing gates), half the preprocessing of any earlier point.
