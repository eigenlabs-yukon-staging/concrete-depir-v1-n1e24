# Split-storage full download: S = P = W = C = n/2

> Written against `rules.md` revision 6.4, sections 2 to 8. Rules §4.3 notes that `S ≥ ⌈n/2⌉` is the
> information-theoretic floor "when the two servers may store different structures (`S_1 + S_2 ≥ n`)". This
> submission attains that floor exactly with the simplest such scheme: each server stores one half of the database
> as it is and forwards it in full; the client selects its bit with a multiplexer tree (the rules' own example of the
> full-download client, §4.2, "a multiplexer tree of `3(n − 1)` gates"). Every cost below is exact for the circuits
> described. `costs.py` evaluates the theorem (§0) and lists one native point (§6). **No count is procedure-defined**:
> every quantity is an explicit integer expression.

Notation. `w = 32768`; `[a, b)` is the set of integers `a ≤ t < b`; ⊕ is XOR.

## 0. The theorem

**Theorem.** For every integer `m ≥ 1`, with `n0 = 2wm`, there is a two-server PIR scheme for `n0`-bit databases,
perfectly correct and perfectly private, in which the two servers store different structures and have, for
`j = 1, 2`,

| `S_j` | `R_j` | `B_j` | `U_j` | `G_A,j` | `G_P,j` | `C_q,j` | `C_a,j` |
|---|---|---|---|---|---|---|---|
| `wm` | `m` | `m` | `wm` | `0` | `0` | `0` | `wm` |

and client counts `G_Q = 0`, `G_R = 3(n0 − 1)`. Scored costs: `W = w·m = n0/2`, `S = n0/2`, `C = n0/2`,
`L = 3(n0 − 1)`, `P = n0/2`. Error bounds: `ε_c = ε_p = 0`.

## 1. The scheme

**Structures (preprocessing).** Server 1 stores `DS_1 = (x_0, …, x_{wm−1})` and server 2 stores
`DS_2 = (x_{wm}, …, x_{2wm−1})`, each bit at its natural position: block `t ∈ [0, m)` of `DS_j` holds
`x_{(j−1)wm + tw}, …, x_{(j−1)wm + tw + w − 1}`. This is wiring: no preprocessing gate (`G_P,j = 0`), `S_j = wm`, and
`S_j` is a multiple of `w`, so there is no partial block and no alignment gap.

**Query.** The client sends nothing: `q_1` and `q_2` are empty strings (`C_q,j = 0`, `G_Q = 0`). It keeps the index
`i` (its `k = ⌈log₂ n0⌉` wires) as state, which is free wiring.

**Answer.** Server `j` has `m` read nodes, the `t`-th at the constant address `t` (`t ∈ [0, m)`), and its answer is the
`wm` read output wires in order: `a_j = DS_j`. There are no gates (`G_A,j = 0`).

**Reconstruction.** The client forms the `n0` wires `d = a_1 ‖ a_2` (so `d_t = x_t` for every `t ∈ [0, n0)`; wiring)
and outputs `Sel(d, i)`, where `Sel` is the range-aware multiplexer tree: at level `κ = 0, 1, …` the current list of
items is paired as `(item_{2s}, item_{2s+1})` and each pair is replaced by
`MUX(i_κ, u, v) = u ⊕ (i_κ ∧ (u ⊕ v))` (3 gates); when the list has odd length, its last item is carried to the next
level unchanged. The tree stops when one item remains, after exactly `k` levels.

## 2. Correctness

By induction on `κ`: after level `κ` the list has `⌈n0/2^{κ+1}⌉` items and item `s` equals `d_t` for the unique
valid `t` with `⌊t/2^{κ+1}⌋ = s` and `t mod 2^{κ+1} = i mod 2^{κ+1}`, whenever such a `t < n0` exists, which is the
case for `s = ⌊i/2^{κ+1}⌋` because `i < n0`. (A mux outputs `u` if `i_κ = 0` and `v` if `i_κ = 1`; a carried last item
has no partner, so `i_κ = 0` necessarily for every valid `i` that reaches it.) After `k` levels the single item is
`d_i = x_i`. This holds for every database and index; correctness is perfect.

## 3. Privacy

Each server receives an empty query, a fixed string independent of the index. Privacy is perfect.

## 4. Exact counts

- `S_j = wm`, `R_j = m` (one read per block, constant addresses `0, …, m − 1`, all in `[0, ⌈S_j/w⌉)`), `B_j = m`
  (all addresses distinct), `U_j = wm` (every read output is an answer output).
- `G_A,j = G_P,j = 0`, `C_q,j = 0`, `C_a,j = wm`, `G_Q = 0`.
- `G_R`: every mux lowers the number of items by one, and the tree goes from `n0` items to one, so it has exactly
  `n0 − 1` muxes and `3(n0 − 1)` gates. No two gates merge (each `u ⊕ v` has a distinct pair of data wires, each AND a
  distinct XOR wire, each outer XOR a distinct AND wire), and no gate has a constant input or two equal inputs.
  This is the count stated in rules §4.2 for the full-download client.

## 5. No padding (rules §5)

1. *Stored bits:* every stored bit is read on every execution and is an answer bit, which the client's output depends
   on for the index of that bit. No alignment gaps (`S_j` is a multiple of `w`).
2. *Message bits:* there are no query bits. Answer bit `t` of `a_j` is `x_{(j−1)wm + t}`; the output depends on it for
   index `(j−1)wm + t`, and no two answer bits are always equal or constant.
3. *Gates and reads:* each read feeds outputs. In `Sel`, consider the mux at level `κ` combining items `u` and `v`;
   both are non-constant functions of disjoint sets of data bits. For a valid index routed through this mux (one with
   `i_κ = 0`, one with `i_κ = 1`, both exist because `v` is a real item), the output equals `u`, respectively `v`.
   Replacing `u ⊕ v` by 0, 1, or any wire not depending on both `u` and `v` changes the output for some database at the
   index that selects `v`; replacing the AND by 0, 1, `i_κ`, `u ⊕ v`, or any other non-descendant wire changes it at an
   index that selects `u` or `v`; the outer XOR is the mux output itself. `small_case_test()` confirms this with an
   exact single-gate scan (replacement by 0, 1, or any existing non-descendant wire, plain or negated) over all
   databases and all valid indices for every `N = 2, …, 14` data bits, including all non-power-of-two shapes up to 14.
4. *Static duplicate reads:* each block of each server is read by exactly one read node.
5. *Error-only subcircuits:* none; the scheme is perfect and uses no coins.

## 6. The listed point and the cost script

One native point: `m = 10^24 / (2w) = 15258789062500000000`, so `n0 = 10^24 = n` exactly (conversion: pad, which is the
identity here). Exact scores: `W = S = C = P = 500000000000000000000000` and `L = 2999999999999999999999997`. The
storage satisfies §4.3 with equality at the floor: `S = n/2 = ⌈n/2⌉`.

`small_case_test()` (about 13 s) checks, as supplementary evidence: a whole-protocol simulation at 10 small `(m, w')`
pairs (block width `w'` in place of `w`; the circuits are the same with `w` replaced by `w'`), whose output equals
`x_i` for every index on four databases, with `S_j`, `R_j`, `B_j`, `C_a,j` and `G_R` re-measured equal to the closed
forms; the exact redundancy scan of `Sel` for `N = 2 … 14`; and `|Sel| = 3(N − 1)` with correct selection for every
`N < 300` and four larger `N`.

## 7. Relation to known constructions

Downloading the whole database is the trivial PIR scheme (Chor, Goldreich, Kushilevitz, Sudan 1995, who also show it is
optimal for a single server). Splitting the database between two non-colluding servers is the observation behind the
§4.3 floor `S_1 + S_2 ≥ n`. Nothing here is new as a scheme; the contribution is the exact concrete cost vector at the
rules' storage floor, which no board point attains: it halves the best storage and preprocessing on the board and is
the first point with `W ≤ n/2` inside the `σ = 1, 1.1, 2` storage budgets.
