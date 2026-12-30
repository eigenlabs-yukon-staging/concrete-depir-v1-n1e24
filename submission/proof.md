# Two-server PIR from the quadric-cone decoding identity, in one's-complement 32-bit words, at n = 10^24

> Written against `rules.md` revision 6.4. The scheme is the two-server protocol of Henzinger and Ragavan,
> *Doubly-Efficient Private Information Retrieval from Modular Forms* (ePrint 2026/2836, arXiv 2611.11859, §6,
> Theorem 6.1). Each server stores one table of the database's size, built from a quadratic phase and a
> Walsh–Hadamard transform, and answers by reading about `n^0.81` table entries around its query. This submission
> instantiates it concretely:
> - the arithmetic is modulo `M = 2^32 − 1` (one's-complement words), not modulo a prime `p > d`. This is valid because
>   the decoding coefficients have power-of-two denominators, which we verify exactly at the listed point (§1);
> - 1024 independent instances share each 4 KiB block, and 31 database bits sit in each 32-bit word;
> - every circuit is explicit, with exact gate counts.
>
> Everything a cost depends on is proved here. `costs.py` evaluates every formula of §5, solves and checks the
> decoding identity exactly, builds every circuit at small parameters, runs the whole protocol, and checks the
> closed forms against the builders (§7). The theorem and its one native point are at `d = 62` (`qc62`).

Notation. `w = 32768`, `b = 32` (word size), `c = w/b = 1024` (words per block), `M = 2^b − 1`.
`C(a, k)` is a binomial coefficient, zero when `k < 0` or `k > a`, and `V(m, r) = Σ_{s=0..r} C(m, s)`.
For `u ∈ {0,1}^d`, `|u|` is its Hamming weight, `int(u) = Σ_i u_i 2^i`, and `1⃗` is the all-ones vector. `⊕` is XOR.
`⟨x, y⟩ = Σ_i x_i y_i mod 2`. A *word* is `b` wires, least significant first, and it represents the residue of its
unsigned value modulo `M`. Every residue other than 0 has exactly one word; 0 has two, `0…0` and `1…1`.
`¬x` is the bitwise complement of a word `x`, and `¬x ≡ −x (mod M)` because `x + ¬x = 2^b − 1 = M`.
Multiplying by `2^k` modulo `M` is a left rotation of the word by `k` places, because `2^b ≡ 1`. It is wiring.

## 0. The theorem

**Theorem.** Let `d = 62`, `ℓ = (d − 2)/4 = 15` and

    Wset = { u ∈ {0,1}^d : |u| ≤ ℓ  or  |u| ≥ d − ℓ + 1 },     |Wset| = V(d, ℓ) + V(d, ℓ − 1).

There is a two-server PIR scheme for databases of `n0 = 31·c·2^d` bits, with perfect correctness and perfect
one-server privacy, whose circuits have, for each server `t ∈ {0, 1}`,

| Quantity | Value |
|---|---|
| `S_t` (bits stored) | `w·2^d` |
| `R_t` (read nodes) | `|Wset|` |
| `B_t` (distinct blocks read) | `|Wset|` |
| `U_t` (distinct stored bits used) | `w·|Wset|` |
| `G_A,t` (answer gates) | `d` |
| `G_P,t` (preprocessing gates) | `c·G_lane(d)`, `G_lane(d) = 2^{d−1}(11b − 18) + (d − 1)·2^{d−1}(13b − 8)` |
| `C_q,t`, `C_a,t` (message lengths) | `d`, `w·|Wset|` |

and, for the client, `G_Q = d` and `G_R = G_R(62, 32, 1024)` of Lemma 4.4. Error bounds are `ε_c = ε_p = 0`.

The theorem is stated only at `d = 62`, the listed point. Several ingredients are specific to it: the decoding
coefficients (§1), the number of coefficient groups and their popcounts, the rotation `ρ`, and the bit `p` of
Lemma 4.3. The constructions and Lemmas 4.1–4.4 are written for general parameters, and `costs.py` exercises them at
small `d` for its tests (§7), but nothing is claimed outside `d = 62`.

At `d = 62` (§6): `|Wset| = 173427623923712`, `S = 151115727451828646838272`, `W = 5682876380732194878`,
`C = 5682876380732194878`, `G_P = 59553763715469095789920256`, `G_R = 22808427013076914239`,
`n0 = 146393360968959001624576`.

## 1. The decoding identity

**Quadratic form.** For `u ∈ {0,1}^d` let `Q(u) = Σ_{i ≤ j} u_i u_j mod 2`. Since `u_i² = u_i`,
`Q(u) = |u| + C(|u|, 2) = C(|u| + 1, 2) mod 2`. So `Q(u)` depends only on `|u|`, and `Q(u) = 0` exactly when
`|u| mod 4 ∈ {0, 3}`. Write `π(u) = |u| mod 2` and `B(x, y) = |x|·|y| + ⟨x, y⟩ mod 2`.

**Lemma 1.1.** `Q(x ⊕ y) = Q(x) ⊕ Q(y) ⊕ B(x, y)`, and `B` is bilinear and symmetric with `B(x, x) = 0`.

*Proof.* Over F₂, `Q(x ⊕ y) = Σ_i (x_i + y_i) + Σ_{i<j} (x_i + y_i)(x_j + y_j)
= Q(x) + Q(y) + Σ_{i≠j} x_i y_j`. Also `Σ_{i≠j} x_i y_j = |x||y| − ⟨x, y⟩ ≡ |x||y| + ⟨x, y⟩`. Bilinearity and
symmetry are clear, and `B(x, x) = |x|² + |x| ≡ 0`. ∎

**Lemma 1.2.** For `|u| = s` and `0 ≤ a ≤ d`, `Σ_{|w| = a} (−1)^{B(w, u)} = (−1)^{a s} K_a(s)`, where
`K_a(s) = Σ_j (−1)^j C(s, j) C(d − s, a − j)` is the Krawtchouk value.

*Proof.* `(−1)^{|w||u|} = (−1)^{a s}` is constant on the sum. `Σ_{|w|=a} (−1)^{⟨w,u⟩}` counts `w` by
`j = |w ∧ u|`. ∎

**The system.** Unknowns `c_a`, one for each weight `a ∈ A = {0, …, ℓ} ∪ {d − ℓ + 1, …, d}` (`2ℓ + 1` of them).
Equations, one for each `s ∈ {0} ∪ {1 ≤ s ≤ d : s mod 4 ∈ {0, 3}}` (also `2ℓ + 1` of them):

    Σ_{a ∈ A} c_a (−1)^{a s} K_a(s) = [s = 0].

`costs.coefficients(d)` solves this square system exactly over the rationals by Gauss–Jordan elimination. It asserts
that the system is nonsingular, that every `c_a` is nonzero, and that every denominator is a power of two. It writes
`c_a = N_a / 2^e` with integers `N_a`, and re-checks every equation with the integers `N_a`. For `d = 62` (`ℓ = 15`,
`e = 45`), the solution, with weights `a` and `a + 1` sharing one value:

| weights `a` | `N_a` | weights `a` | `N_a` |
|---|---|---|---|
| 0, 1 | −128603 | 48, 49 | 1 |
| 2, 3 | 41941 | 50, 51 | −15 |
| 4, 5 | −12323 | 52, 53 | 121 |
| 6, 7 | 3181 | 54, 55 | −695 |
| 8, 9 | −695 | 56, 57 | 3181 |
| 10, 11 | 121 | 58, 59 | −12323 |
| 12, 13 | −15 | 60, 61 | 41941 |
| 14, 15 | 1 | 62 | −128603 |

The same `c_a` are the Fourier coefficients `c_w = 2^{−d} Σ_v G(v)(−1)^{⟨w,v⟩}`, `G(x) = Π_{j=1..ℓ} (1 − (|x| +
π(x))/(4j))` of HR26 §6. Their Theorem 6.1 proves the identity below for every `d ≡ 2 (mod 4)` modulo every prime
`p > d`. We use only the exact solution above, so nothing here depends on that proof.

**Lemma 1.3 (decoding identity).** With `c_w = c_{|w|}` for `w ∈ Wset`, for every `u ∈ {0,1}^d` with `Q(u) = 0`:

    Σ_{w ∈ Wset} c_w (−1)^{B(w, u)} = [u = 0].

*Proof.* Group the sum by `a = |w|`, apply Lemma 1.2 with `s = |u|`, and note `Q(u) = 0 ⟺ s ∈` the equation set.
For `u ≠ 0` with `Q(u) = 0` we have `s ≥ 3`. ∎

**Modulo M.** The `c_a` have power-of-two denominators, and `2` is invertible modulo the odd `M` with
`2^{−1} ≡ 2^{b−1}`. So Lemma 1.3 holds in `Z_M` with `c_a ≡ N_a · 2^{−e}`. Reconstruction also uses the factor
`1/2`. So put `ρ = −(e + 1) mod b`. Then `½ c_a ≡ N_a · 2^ρ (mod M)`, and multiplying by `2^ρ` is a rotation. At
`d = 62`, `ρ = −46 mod 32 = 18`.

## 2. The scheme

**Index and layout.** `n0 = 31·c·2^d`, so `⌈log₂ n0⌉ = d + 15` (77 at `d = 62`). The index `i` is read as
`i = (β·2^d + v)·c + j`, with `j` the low 10 bits (the *lane*), `v ∈ {0,1}^d` the next `d` bits (the *position*),
and `β ∈ [0, 31)` the top 5 bits (the *bit in the word*). This is wiring. The database is `c` lanes of `2^d` data
words: `DB_{j,v} = Σ_{β<31} x_{(β·2^d + v)·c + j} 2^β`, an integer in `[0, 2^31)`.

**Preprocessing (server t ∈ {0,1}).** For each lane `j` and each `x ∈ {0,1}^d`,

    T_t[x][j] ≡ Σ_v DB_{j,v} · (−1)^{Q(x ⊕ v) + t·Q(v)}   (mod M),

stored as one word, some representative of that residue. Block number `int(x)` holds the `c` words
`T_t[x][0..c−1]`, with word `j` at bits `[32j, 32j + 32)` of the block. So `S_t = w·2^d`, the structure is exactly
`2^d` blocks, and every block is one record.

**Query.** The client draws `r ∈ {0,1}^d` (`d` coins) and sends `q_0 = r` to server 0 and `q_1 = r ⊕ v` to server 1.
It keeps `i`, `r` and `q_1` as its state.

**Answer.** Server `t` reads, for each `w ∈ Wset` in the fixed order of `costs.wset_order` (low weights by weight,
then high weights `w = ¬w'`), block `int(q_t ⊕ w)`, and sends the `|Wset|` blocks in that order.

**Reconstruction.** With `A_{t,w}` the word in lane `j` of the block server `t` returned for `w`:

    R ≡ 2^ρ · Σ_{w ∈ Wset} N_{|w|} · [ (−1)^{Q(q_1 ⊕ w)} A_{0,w} + (−1)^{Q(q_0 ⊕ w) ⊕ Q(v)} A_{1,w} ]   (mod M),

and the output is bit `β` of the canonical value of `R`: `out = R_β ∧ ¬R_31` (§4.4).

## 3. Correctness and privacy

**Theorem 3.1.** `R ≡ DB_{j,v} (mod M)`, and `out = x_i`.

*Proof.* Substitute the tables, using `q_0 = r` and `q_1 = r ⊕ v`. The coefficient of `DB_{j,v'}` in
`Σ_w ½ c_w [ … ]` is

    ½ Σ_w c_w [ (−1)^{Q(r⊕v⊕w) + Q(r⊕w⊕v')} + (−1)^{Q(r⊕w) + Q(v) + Q(r⊕v⊕w⊕v') + Q(v')} ].

Put `y = r ⊕ w` and `u = v ⊕ v'`, and use Lemma 1.1 repeatedly. The first exponent is
`Q(v) + Q(v') + B(y, u) = Q(u) + B(v, u) + B(y, u)`. The second is
`Q(v) + Q(v ⊕ v') + Q(v') + B(y, u) = B(v, u) + B(y, u)`, because `Q(y ⊕ v ⊕ v') = Q(y) + Q(u) + B(y, u)`, and the
`Q(y)` terms cancel. So the coefficient is

    ½ (−1)^{B(v ⊕ r, u)} (1 + (−1)^{Q(u)}) · Σ_w c_w (−1)^{B(w, u)},

which is 0 when `Q(u) = 1`, and equals `(−1)^{B(v⊕r,u)} [u = 0]` by Lemma 1.3 when `Q(u) = 0`. So only
`v' = v` survives, with coefficient 1, and the sum is `≡ DB_{j,v}` exactly (all identities hold in `Z_M`, §1).
Finally, `DB_{j,v} < 2^31`. So the word `R` is either that value (top bit 0) or, when the value is 0, possibly
`1…1`. Then `R_β ∧ ¬R_31` is bit `β` of `DB_{j,v}`, which is `x_i`. ∎

The tables may hold either representative of zero. The proof uses only residues, so this does not matter.
`costs.py` runs the protocol with the words the preprocessing circuit itself produces (§7).

**Privacy (perfect).** Server 0 sees `q_0 = r` and server 1 sees `q_1 = r ⊕ v`. Each is uniform on `{0,1}^d` and
independent of `i`. Answers are deterministic functions of the query and the stored structure. ∎

## 4. Circuits and exact gate counts

Gate model (rules §3). Any two-input function costs 1. Negating a gate input is absorbed into that gate's table,
for free. `costs.Circuit` folds constants, `f(x,x)` and `f(x,¬x)`, merges identical gates, and keeps a gate and its
complement as one node. A complemented circuit output costs a NOT gate unless its node can be complemented in place.

### 4.1 One's-complement addition (`add_mod`)

For words `a`, `b`: `x_i = a_i ⊕ b_i` and `g_i = a_i ∧ b_i`. A ripple-carry chain gives
`s_i = x_i ⊕ c_i` and `c_{i+1} = g_i ∨ (x_i ∧ c_i)`, with `c_0 = 0`, so `s_0 = x_0` and `c_1 = g_0` are free.
Then the carry-out `C = c_b` is added back by an incrementer: `t_0 = C`, `u_i = s_i ⊕ t_i`, and
`t_{i+1} = s_i ∧ t_i` for `i < b − 1`. If `C = 1` then `s ≤ 2^b − 2`, so the increment never overflows and `t_b` is
not built. The result `u` satisfies `u ≡ a + b (mod M)`, since `a + b = C·2^b + s ≡ s + C`. Gates on independent
inputs: `b + b + 3(b−1) + b + (b−1) = 7b − 4 = 220`. Subtraction is `a + ¬b`.

**Butterfly.** `(a + b, a − b)` shares the `b` XORs `x_i`, because `a_i ⊕ ¬b_i` is the complement of `x_i`, the same
node. It costs `b + 2(6b − 4) = 13b − 8 = 408` gates on independent inputs.

### 4.2 Preprocessing (`build_prep_lane`), `G_P,t = c·G_lane(d)`

Lanes are independent, and each lane's circuit is the following.

**Lemma 4.1 (WHT form).** Let `g_t(v) = DB_v (−1)^{(1+t)Q(v)}` and `H[g](y) = Σ_v g(v)(−1)^{⟨y,v⟩}`. Then
`T_t[x] ≡ (−1)^{Q(x)} · H[g_t](x ⊕ π(x)·1⃗)`.

*Proof.* By Lemma 1.1, `Q(x ⊕ v) = Q(x) + Q(v) + |x||v| + ⟨x, v⟩`. If `π(x) = 0` the factor is `(−1)^{⟨x,v⟩}`. If
`π(x) = 1` it is `(−1)^{|v| + ⟨x,v⟩} = (−1)^{⟨x ⊕ 1⃗, v⟩}`. ∎

Since `d` is even, `x ↦ x ⊕ π(x)·1⃗` is a bijection (it preserves parity), so every transform output is stored
exactly once.

**Circuit.** Inputs are the `2^d` data words, 31 wires plus the constant 0 on top. Server 0 complements word `v`
when `Q(v) = 1`. Then come `d` stages of butterflies, stage `i` pairing `v` and `v ⊕ e_i` (the standard in-place
Walsh–Hadamard network). Then the free output permutation `x ↦ x ⊕ π(x)·1⃗`, and the output signs `(−1)^{Q(x)}`.

- **Stage 1 (`2^{d−1}` butterflies, `11b − 18 = 334` gates each).** Inputs are data words `a`, `b'` (top bit 0), with
  `b'` possibly complemented by server 0's sign. Constant folding gives:
  - The sum of two top-0 words: `x_31 = g_31 = 0`, so `C = c_32 = 0` and the whole incrementer folds away. That is
    `(b−1)` g-gates plus `3(b−2)` ripple gates, `s_31 = c_31` being free: `121`.
  - The difference `a + ¬b'`: `(b−1)` gates plus `3(b−2)` ripple, `C = c_31` and `s_31 = ¬c_31` being free, plus
    `(b−1)` incrementer XORs and `(b−2)` incrementer ANDs: `182`. **Lemma 4.2** shows the carry `t_31` is always 0,
    so it and its XOR are not built.
  - The `b−1` shared XORs: `31`. Total `31 + 121 + 182 = 334`.

  If server 0 complemented the first word, `(¬a + y, ¬a − y)` is computed as `(¬(a − y), ¬(a + y))`, the
  complements of the uncomplemented butterfly's outputs. These are equal residues, since `¬z ≡ −z`. The
  complements are free: every consumer is a later gate, or for `d = 1` an output. So every stage-1 butterfly of
  either server costs 334.
- **Lemma 4.2.** In stage 1, for `a, b' < 2^31` and the sum `a + ¬b'`, the incrementer carry into the top bit is 0.
  *Proof.* `a + ¬b' = a + 2^b − 1 − b'`. If `C = 1`, then `s = a − b' − 1 ≤ 2^31 − 2`, so `s_0 … s_30` are not all 1,
  and `t_31 = C ∧ s_0 ∧ … ∧ s_30 = 0`. If `C = 0`, then `t_31 = 0`. ∎
- **Stages 2..d (`(d − 1)·2^{d−1}` butterflies, `13b − 8 = 408` gates each).** Their inputs are outputs of distinct
  earlier adders: non-constant gates, or stage-1's free top-bit literals `c_31` / `¬c_31`. No folding or merging
  occurs, and `costs.py` confirms this by building whole lanes (§7).
- **Signs.** Each output word is one final-stage adder output. Its bits are incrementer XOR gates feeding nothing
  else, so `(−1)^{Q(x)}` complements them in place: XNOR instead of XOR, for free.

So `G_lane(d) = 2^{d−1}·334 + (d−1)·2^{d−1}·408` for both servers. At `d = 62` that is
`58157972378387788857344`, and `G_P = 1024 · G_lane = 59553763715469095789920256`.

### 4.3 Query and answer

**Query.** `q_0` is the coin wires; `q_1 = r ⊕ v` is `d` XOR gates, so `G_Q = d`. `C_q,t = d`.

**Answer.** Address `int(q_t ⊕ w)` has bit `i` equal to `q_i` or `¬q_i`. The `d` NOT gates `¬q_0 … ¬q_{d−1}` feed
read addresses directly, which is allowed (rules §5 kind 3 exempts NOT gates feeding a read address). All `d` are
used, since `e_i ∈ Wset`. Reads have constant base 0 and never wrap, because the addresses lie in `[0, 2^d)`. So
`G_A,t = d`, `R_t = |Wset|`, and `C_a,t = w·|Wset|`, the answer being the read wires.

### 4.4 Reconstruction (`build_recon`), `G_R`

The inputs are the index, `r`, `q_1`, and the `2|Wset|` answer blocks. Write `T = 2|Wset|`. The steps, with their
counts:

1. **Lane selection.** A one-hot decoder of `j` by recursive halving costs `Dec(10) = 1024 + 2·Dec(5) = 1120`, with
   `Dec(5) = 32 + Dec(2) + Dec(3) = 32 + 4 + 12` and `Dec(1) = 0`, since outputs are literals. For each block,
   `y_bit = OR_k (e_k ∧ word_k bit)` costs `b(2c − 1) = 65504` gates. Total `T·65504`.
2. **Sign bits.** `Q(z ⊕ w) = Q(z) ⊕ Q(w) ⊕ π(z)π(w) ⊕ ⟨z, w⟩` (Lemma 1.1). For `z ∈ {q_1, q_0, v}`, a parity chain
   `p ← p ⊕ z_k` with `h ← h ⊕ (p ∧ z_k)` gives `p = π(z)` and `h = C(|z|, 2) mod 2`, so `Q(z) = h ⊕ p`. This costs
   `3d − 4` per vector, `3(3d − 4) = 546` in all.

   Write `w = w'` (low, `|w'| ≤ ℓ`) or `w = ¬w'` (high, `|w'| ≤ ℓ − 1`); `π(¬w') = π(w')` since `d` is even. Then
   `Q(z ⊕ w) = base ⊕ ⟨z, w'⟩ ⊕ Q(w)`, where `base = h ⊕ p` if (low and `π(w')=0`) or (high and `π(w')=1`), else
   `base = h`.

   Server 0's terms use `z = q_1`, with bases `h_1` and `h_1 ⊕ p_1`. Server 1's terms use `z = q_0` and add `Q(v)`,
   with bases `h_0 ⊕ Q(v)` and `h_0 ⊕ Q(v) ⊕ p_0`. That is 4 gates: `h_1 ⊕ p_1`, `Q(v) = h_v ⊕ p_v`, `h_0 ⊕ Q(v)`,
   and one more XOR. All four bases are used once `ℓ ≥ 2`, that is `d ≥ 10`.

   The XORs `⟨z, w'⟩` for `|w'| ≥ 2` are built incrementally, `⟨z, w'⟩ = ⟨z, w' − top⟩ ⊕ z_top`: one gate per
   `w'`. The exception is the `ℓ − 1` prefixes `z_0 ⊕ … ⊕ z_{k−1}` (`2 ≤ k ≤ ℓ`), which are already wires of the
   parity chain. So `2(Σ_{a=2..ℓ} C(d, a) − (ℓ − 1)) = 266480373843478` gates.

   Each term with `w' ≠ 0` needs one XOR `base ⊕ ⟨z, w'⟩`, and `Q(w)` is a free complement. That is
   `2((V(d,ℓ) − 1) + (V(d,ℓ−1) − 1)) = 346855247847420` gates. No two of these coincide, because low and high terms
   with the same `w'` use different bases.
3. **Signed words.** `z_w = y ⊕ sign` costs `b` XORs per term: `T·32 = 11099367931117568`.
4. **Accumulation.** Terms are summed per coefficient group (the 8 distinct values of `N_a`, group `k` holding the
   offsets `w` with `|w|` in its weight set) and per server, along the binary trie of the offsets: the sum over a set
   `X` of offsets that agree below bit `j` is the sum over `X ∩ {w_j = 0}` plus the sum over `X ∩ {w_j = 1}` when both
   are nonempty, and the sum over `X` at bit `j + 1` otherwise; one offset is its own term. This gives
   `S_k^(0)` and `S_k^(1)` with `m − 1` additions for a set of `m` terms. Then `S_k = S_k^(0) + S_k^(1)`
   (8 merges), so `T − 16 + 8 = T − 8` additions in all, whatever the bracketing. Then `total = Σ_k N_k S_k`, where
   `N_k S_k = sgn(N_k)·Σ_{e ∈ bits(|N_k|)} rotl(S_k, e)`. Rotations are free, and a negative `N_k` is a free
   complement of each copy. The `Σ_k popcount(|N_k|) = 50` signed rotated copies are added in the order of Lemma 4.5:
   - phase A: the lowest copy of each of the 8 group sums, in group order, 7 additions;
   - phase B: the remaining 42 copies, each added to the running total, by decreasing rotation `e`, ties by group.

   Popcounts are 12, 9, 5, 7, 7, 5, 4, 1. So this is `49 = (K − 1) + Σ_k (popcount(|N_k|) − 1)` additions, and in
   all `T + 41 = 346855247847465` additions of `7b − 4 = 220` gates each. Finally, `R = rotl(total, ρ)` is free.
5. **Final adder (Lemma 4.3).** Let `p = (b − 1 − ρ) mod b` (13 at `d = 62`), the bit of `total` that becomes the
   top bit of `R`. When `p < b − 1`, the AND `t_{p+1}` is not built; when also `p ≥ 1`, neither is `x_p ∧ c_p`
   (`c_0 = 0` is folded anyway). That is `φ = 2` gates at `d = 62`.
6. **Bit extraction.** A one-hot decoder of `β` on its 31 valid values costs `31 + Dec(2) + Dec(3) = 47`, since
   output 31 is not built. Then `OR_k (e_k ∧ R_k)` costs `31 + 30`, and `out = z ∧ ¬R_31` costs 1. Total 109.

**Lemma 4.3.** Suppose `1 ≤ p ≤ b − 2`, as at `d = 62`. On every execution the final addition `total = A + B`
satisfies two identities, so two gates are not built:
- (i) `t_{p+1} = t_p`, so the AND `t_{p+1} = s_p ∧ t_p` is not built;
- (ii) `c_{p+1} = g_p ∨ c_p`, so the AND `x_p ∧ c_p` is not built.

*Proof.* By Theorem 3.1, `R` is a value below `2^31` or `1…1`, so the result `u` has `u_p = 0` unless `u = 1…1`.

(i) If `t_p = 1`, then `C = 1` and `s_0 = … = s_{p−1} = 1`, so `u_0 = … = u_{p−1} = 0` and `u ≠ 1…1`. Hence
`u_p = s_p ⊕ 1 = 0`, so `s_p = 1`.

(ii) Suppose `c_p = 1` and `a_p = b_p = 0`, which is the only case where the two expressions differ. Then
`s_p = 1`.
- If `C = 0`, then `u = s` has `u_p = 1`, so `u = 1…1` and `A + B = 2^b − 1`. A sum equal to `2^b − 1` has no
  carries (induction from bit 0), which contradicts `c_p = 1`.
- If `C = 1` and `t_p = 0`, then `u_p = 1`, so `u = 1…1`, `s = 2^b − 2`, and `A = B = 1…1`. This contradicts
  `a_p = 0`.
- If `C = 1` and `t_p = 1`, then `s_0..s_{p−1} = 1` and `c_p = 1` force
  `(A mod 2^p) + (B mod 2^p) = 2^p + 2^p − 1`, which exceeds the maximum `2^{p+1} − 2`. ∎

No other gate of the final addition or of the extraction is removable. Lemma 4.8 (C4, C5) gives, at `b = 32`, a
witness for every other replacement on honest executions (§4.6, item 3).

**Lemma 4.5 (order of the multiply-and-sum additions).** The two operands of every addition in step 4 are
independent words: as the group sums range over their values, the pair of operand values ranges over all of
`Z_M × Z_M`. So no gate of these adders is output-level redundant. Two rotations of the *same* word are never added
directly.

*Why the order matters.* Adding correlated operands creates removable gates. For example, in
`S + rotl(S, 1)` the second carry is `c_2 = g_1 ∨ (x_1 ∧ c_1)` with `c_1 = g_0 = S_0 ∧ S_{b−1}`. Whenever
`c_1 = 1`, `S_0 = 1`, so `x_1 = ¬S_1 = ¬g_1`, and `c_2 = g_1 ∨ c_1`: the AND `x_1 ∧ c_1` could be replaced by `c_1`.
The top incrementer gates of that adder are similarly unobservable modulo `M`. So `S·|N|` must not be computed
as a sum of rotations of `S` alone.

*Proof.*
- In phase A, each addition adds the running sum of copies of `S_1, …, S_{k−1}` to `±rotl(S_k, e)`. The two operands
  depend on disjoint sets of group sums, so they are independent.
- In phase B, the running total `A` contains every group sum `S_j` with a coefficient `±2^{e_j}`, which is a unit
  modulo `M`. The added operand `B = ±rotl(S_k, e)` depends on `S_k` only. Fix any `j ≠ k`. For every target
  `(A*, B*)`, choose `S_k` with `B = B*`, then `S_j` with `A = A*`.
- Each group sum is itself an end-around-carry sum of free answer words, so every value modulo `M` occurs.

So none of the 49 adders has a gate that is removable for free operands. Lemma 4.5 alone is about free operands.
§4.6 shows that the protocol's honest operands are free enough (Lemma 4.7(c)) and that every gate has a witness
pair among them which reaches the output (Lemma 4.8). The scans
of §7 cover the term-accumulation adders and the general adder. `costs.py` also checks `mul_sum` (step 4 as built)
exhaustively, over all values of free group sums, for six coefficient sets, one a single free adder and the others
with multi-bit coefficients
(§7, item 9). The checker computes the output value modulo `M` and tries every single-gate replacement
`{0, 1, a, ¬a, b, ¬b}`; there are no findings. On the old order (`S + rotl(S, 1)`) the same tester reports the
three removable gates described above. ∎

**Lemma 4.4 (gate count of `build_recon`).** Let `d ≡ 2 (mod 4)`, `d ≥ 10` (so `ℓ ≥ 2`), with the decoding solution
of §1. Let `K` be the number of distinct values `N_k` among the `N_a`, and `π_k = popcount(|N_k|)`. Let `b` exceed the
bit length of every `|N_k|`, so that the rotations of one group sum are by distinct amounts. Let `c = 2^λ` lanes,
`p = (b − 1 − ρ) mod b`, and `φ = [p < b − 1] + [1 ≤ p < b − 1]`. Let `Dec(λ)` be the recursive-halving decoder
size, and `Dec_β(b)` the same decoder on `⌈log₂(b − 1)⌉` bits with only its `b − 1` used outputs built. Then
`build_recon` has exactly

    G_R(d, b, c) = Dec(λ) + T·b(2c − 1)·[c > 1] + 3(3d − 4) + 4 + 2(Σ_{a=2..ℓ} C(d,a) − (ℓ − 1))
                   + 2(V(d,ℓ) + V(d,ℓ−1) − 2) + T·b + (7b − 4)·((T − K) + Σ_k (π_k − 1) + (K − 1)) − φ
                   + Dec_β(b) + (b − 1) + (b − 2) + 1

gates, with `T = 2|Wset|`.

*Proof.* Steps 1–6 above, term by term: lane decoder and selection; three parity chains; four bases; incremental
XORs, the `ℓ − 1` parity prefixes being shared; one sign XOR per term with `w' ≠ 0`; `b` XORs per term; additions;
Lemma 4.3 (`φ` gates); extraction. When `c = 1` there is no decoder or selection. `costs.gr_closed_form` is exactly
this expression. ∎

At `d = 62`, `b = 32`, `c = 1024`: `K = 8`, `Σ_k (π_k − 1) = 42`, `ρ = 18`, `p = 13`, `φ = 2`, `Dec(10) = 1120`,
`Dec_β(32) = 47`. So

    G_R = 1120 + T·b(2c − 1) + 546 + 4 + 2(Σ_{a=2..15} C(62,a) − 14) + 2(V(62,15) + V(62,14) − 2)
          + T·b + 220·(T + 41) − 2 + 109.

At `d = 62` the terms are:

| term | value |
|---|---|
| lane decoder | 1120 |
| lane selection | 22720406154997661696 |
| parity chains | 546 |
| bases | 4 |
| `⟨z,w'⟩` XORs | 266480373843478 |
| sign XORs | 346855247847420 |
| signed words | 11099367931117568 |
| additions (`220 × 346855247847465`) | 76308154526442300 |
| Lemma 4.3 | −2 |
| bit extraction | 109 |
| **G_R** | **22808427013076914239** |

`costs.py` checks Lemma 4.4 against the builder at `d = 10` (`b ∈ {3, 4, 8, 32}`, `c ∈ {1, 2, 4, 8}`) and
`d = 14` (`b ∈ {3, 4, 8}`, `c ∈ {1, 2, 4}`) (§7).

### 4.6 No removable gate on honest executions

This section proves the rules' kind-3 standard for every circuit of the listed point. For every counted gate `g`
and every replacement `g ← f`, `f ∈ {0, 1, a, ¬a, b, ¬b}` (`a`, `b` the inputs of `g`), some valid execution
changes some output. The executions are honest: the database `x` is arbitrary, and so are the index `i`, the coins
`r` and the stored words, which the preprocessing circuit itself produces. The query wires `q_1 = r ⊕ v` and the
read wires are outputs. So a change in a query XOR or in a stored word that some query reads is a change of an
output. The address NOTs are exempt (§4.3). Write `⊥` for "some output changes".

Two facts are used throughout:
- **(Z)** The adders of §4.1 compute `a + b mod M` for any representatives of their inputs. A nonzero residue has
  exactly one word. So a word of nonzero value is determined by its residue.
- **(B)** If two positions have the same coefficient up to sign in a linear form, their two 31-bit database words
  give that form every residue modulo `M`, because `[0, 2^31)` + `[0, 2^31)` = `[0, 2^32 − 2]` and
  `[0, 2^31)` − `[0, 2^31)` = `(−2^31, 2^31)`, both of length at least `M`.

**Lemma 4.6 (honest terms).** Fix the lane `j`, the query `(r, v)`, and the database `DB_{j,·} = δ·[· = u]` with
`e = u ⊕ v`. The signed term words of step 3 have the values

    z_{1,w} ≡ δ·γ·χ_e(w),   z_{0,w} ≡ δ·γ·(−1)^{Q(e)}·χ_e(w)   (mod M),   γ = (−1)^{B(q_1, e)}, χ_e(w) = (−1)^{B(w, e)}.

For a general database the term is the sum over `u` of these.

*Proof.* `z_{0,w} ≡ (−1)^{Q(q_1⊕w)}·T_0[r⊕w] = δ(−1)^{Q(q_1⊕w) + Q(r⊕w⊕u)}`. Here `r ⊕ w ⊕ u = (q_1 ⊕ w) ⊕ e`, and
Lemma 1.1 gives the exponent `Q(e) + B(q_1, e) + B(w, e)`. Similarly,
`z_{1,w} ≡ (−1)^{Q(r⊕w) + Q(v)}·T_1[q_1⊕w] = δ(−1)^{Q(r⊕w) + Q(v) + Q(r⊕w⊕e) + Q(v⊕e)}`, and Lemma 1.1 leaves
`B(r ⊕ w, e) + B(v, e) = B(q_1, e) + B(w, e)`. ∎ `costs.honest_term_check` compares this with the term words of the
circuit, on circuit-produced tables, for every `r` (§7).

**Lemma 4.7 (honest operands are free).** Fix `(j, v, r)` and `DB_{j,v}`. Let the other database words of lane `j` vary.
- (a) For every addition of a group trie (step 4), the pair of operand residues takes every value in `Z_M × Z_M`.
- (b) The same holds for every merge `S_k^(0) + S_k^(1)`.
- (c) The same holds for every addition of the multiply-and-sum phase except the last. For the last addition, the
  first operand `A` takes every residue; its sum with the second operand is `2^{−ρ}·DB_{j,v}`.

*Proof.* By Lemma 4.6, each operand is `Σ_{u ≠ v} DB_u·α(e)` plus a fixed contribution from `DB_v`, where `α(e)`
depends on the position `e = u ⊕ v` through a closed form.

(a) A trie addition of group `k`, server `t`, at depth `j`, with the bits below `j` fixed to `p` (`P = |p|`), adds
the sums over the children `{w_j = 0}` and `{w_j = 1}`. Here `n_2 = d − j − 1` bits are free, subject to `|w|` being
in group `k`'s weight set `G_k`. For `e` with parity `π`, bit `e_j` and weight `h''` above `j`, the coefficient
pair is, up to the overall sign `±γ(−1)^{⟨p, e_{<j}⟩}`,

    α = Σ_{a ∈ G_k} (−1)^{aπ} K_{n_2}(a − P; h''),   β = Σ_{a ∈ G_k} (−1)^{aπ + e_j} K_{n_2}(a − P − 1; h''),

where `K_n(m; h) = Σ_{|x| = m} (−1)^{⟨x, y⟩}` for `|y| = h` (Lemma 1.2). The number of `e ≠ 0` of each type
`(π, e_j, h'')` is `C(n_2, h'')·2^{j−1}` (`j ≥ 1`) or `C(n_2, h'')` (`j = 0`, where `π = e_j + h''`), minus 1 for `e = 0`.

`costs.freedom_check` enumerates all 5712 types `(k, j, P)` of trie additions at `d = 62`. For each prime
`p ∈ {3, 5, 17, 257, 65537}` of `M`, it checks that the vectors `(α, β)` of the position types with at least two
positions span `F_p^2`. By (B), each such type contributes an arbitrary residue multiple of its vector. So the pair
covers `F_p^2` for each `p`, hence `Z_M^2` by the Chinese remainder theorem (`M` is squarefree). The closed forms
and the type counts are checked against brute force over all positions and the trie as built, at `d = 10` and
`d = 14` (`costs.freedom_formula_check`, §7).

(b) `S_k^(t) = Σ_u DB_u γ σ_t κ_k(|e|)`, where `κ_k(h) = Σ_{a ∈ G_k} (−1)^{ah} K_d(a; h)`, `σ_1 = 1` and
`σ_0 = (−1)^{Q(e)}`. The vectors `κ_k(h)·((−1)^{Q(h)}, 1)`, `1 ≤ h ≤ d − 1`, each from `C(d, h) ≥ 2` positions, span
`F_p^2` for every `p` and `k` (checked).

(c) By (b), honest group sums are `S_k = 2 DB_v κ_k(0) + Σ_{h on-cone, 1 ≤ h ≤ d−1} 2 c_h κ_k(h)`. Off-cone
positions cancel. Each `c_h` is a free residue by (B). Each multiply-and-sum operand is a fixed integer form
`λ·S` (`mul_sum_forms`). The vectors `(λ·κ(h), μ·κ(h))` span `F_p^2` for every addition but the last, and for the
last `λ·κ(h) ≢ 0 (mod p)` for some `h`. Both are checked for all 48 + 1 additions and all five primes. ∎

The phase-B order matters here. With the copies of one group at the end, honest operands are correlated modulo 3
through `Σ_k N_k S_k = 2^{−ρ} DB_v`, and the check fails. By decreasing rotation, it passes.

**Lemma 4.8 (witnesses at `b = 32`).** `costs.certificates` builds each circuit below at `b = 32`. It simulates every
replacement of every gate on several thousand inputs, and asserts that some input satisfies the stated condition.
- **C1, generic adder** (term tries, merges, multiply-and-sum). Operands are nonzero words, and the value of the
  output changes by a unit `Δ` of `Z_M`. Inputs: random pairs, and pairs whose integer sum is `2^k − 1`, `2^k − 1 − 2^m`,
  or those plus `2^b`. These exercise every carry and incrementer chain.
- **C2, generic butterfly** (preprocessing stages `≥ 2`). Operands are nonzero words, and some output value changes.
- **C3, the four stage-1 butterflies** (server 0's sign patterns), on 31-bit data words. Some output value changes.
- **C4, the final addition with the rotation by `ρ`**. Operands `A` (nonzero) and `B = rotr(R, ρ) − A` (nonzero), with
  `R ∈ [0, 2^31)`. The extracted value of the result changes, where `ext(x) = x` if `x_31 = 0` and `ext(x) = 0`
  otherwise. Since the extraction outputs bit `β` of `ext(x)`, some `β` then gives a different output.
- **C5, the bit extraction** (the `β` decoder, the selection, and `∧ ¬R_31`), on every `β < 31` and on valid words
  `R`. The output bit changes.

All 13746 (gate, replacement) pairs have witnesses.

**Lemma 4.9 (placement).** Suppose a replacement changes the reconstruction's residue from `R = DB_{j,v}` to `R + c`. If
`c ≢ 0` is fixed while `DB_{j,v}` is free, then `⊥`. *Proof.* If `c mod M < 2^31`, take `DB_{j,v} = 0`. Otherwise
take `DB_{j,v} = M − c < 2^31`, so the faulty residue is 0. In both cases the faulty residue `R′` is below `2^31`.
The final adder is then exact, since Lemma 4.3 needs only that the result is valid, and the extraction outputs the
bits of `R′`. `R′ ≠ R` gives a bit `β` that differs. ∎

Now the gates, class by class.

1. **Preprocessing.** By (B), a stage-`s` operand (`s ≥ 2`) is a signed sum over `2^{s−1} ≥ 2` positions, and the
   two operands use disjoint positions. So the operand pair is free in `Z_M^2`, and a C2 witness of nonzero words is
   realized. Stage-1 operands are single data words, signed, exactly as in C3. The changed output value `Δ ≢ 0`
   passes through the remaining stages exactly, by (Z), and changes `2^{d−s}` stored words by `±Δ`. Those words are
   read by some query: `⊥`.
2. **Term tries, merges, multiply-and-sum (not last).** By Lemma 4.7(a–c), with `DB_{j,v}` free, a C1 witness pair is
   realized. By (Z) the change `Δ` reaches `total` as `N_k Δ` (tries and merges of group `k`) or as `Δ`. So
   `R′ = R + 2^ρ N_k Δ` with `N_k Δ ≢ 0`, since `Δ` is a unit and `0 < |N_k| < M`. Lemma 4.9: `⊥`.
3. **Final addition and extraction.** By Lemma 4.7(c), `(A, R)` is free, so C4 applies directly. C5 applies because
   `β` and `R = DB_{j,v}` are free.
4. **Signed words `z_i = y_i ⊕ s`.** `y_i` is bit `i` of the stored word `T_t[x][j]`. By (B) it can be prescribed,
   inside a nonzero word, by two positions other than `v`. `s` is the term's sign, and the coins make it 0 or 1. Each
   replacement flips `z_i` for some `(y_i, s)`. The term's value changes by `±2^i`, so `c = ±2^{ρ+i} N_{|w|} ≢ 0`.
   Lemma 4.9: `⊥`.
5. **Lane selection** (`a_k = e_k ∧ W_k[i]`, the chain `o_m = o_{m−1} ∨ a_m`, `y_i = o_{c−1}`). On honest inputs
   `a_k = [k = j] W_j[i]` and `o_m = [j ≤ m] W_j[i]`. Other lanes have their own databases, so every `W_k[i]` is
   free, as in 4. Every replacement flips `y_i` for some `(j, W)`:
   - `a_k ← 0` with `j = k`, `W_j[i] = 1`;
   - `a_k ← 1`, `¬e_k` or `¬W_k[i]` with `j ≠ k`, `W_j[i] = 0` (and `W_k[i] = 0` for `¬W_k[i]`);
   - `a_k ← e_k` with `j = k`, `W_j[i] = 0`;
   - `a_k ← W_k[i]` with `j ≠ k`, `W_k[i] = 1`, `W_j[i] = 0`;
   - `o_m ← 0` or `a_m` with `j ≤ m` (`j < m` for `a_m`), `W_j[i] = 1`;
   - `o_m ← 1`, `¬o_{m−1}` or `¬a_m` with `j > m`, `W_j[i] = 0`;
   - `o_m ← o_{m−1}` with `j = m`, `W_j[i] = 1`.

   The later ORs see `a = 0` and do not mask the flip. Then the argument of 4 applies.
6. **Lane decoder.** `costs.decoder_check` verifies exhaustively that every replacement in `Dec(10)` changes some
   output `e_k` on some `j`. Fix such a `j`, and let `e′` be the faulty one-hot vector. The selected word becomes
   `y′ = OR_{k: e′_k = 1} W_k` in every block.
   - (i) `e′_j = 0`. Give every other lane the zero database. By Lemma 4.10 its words are `0…0` or `1…1`, so every
     `y′` has residue 0, and `R′ ≡ 0`, which is valid. Choose `DB_{j,v}` with bit `β` set: `⊥`.
   - (ii) `e′_j = 1` and some `e′_k = 1`, `k ≠ j`. Give all lanes `k ≠ j` the zero database, and lane `j` the
     database `[· = v]`, so every honest term is 1 (Lemma 4.6, `e = 0`). Take `v = 0` and `|r| = 31`. Every block read
     is at some `x` with `16 ≤ |x| ≤ 46`. By Lemma 4.10 that block's extra word is `1…1` (so `y′ = 1…1`, residue 0)
     exactly when `Q(|x|) = 0`, and `0…0` (no change) otherwise. So `R′ = 1 − κ`, where `κ = 2^ρ Σ N_{|w|}`
     over those blocks of both servers. `costs.decoder_kappa(62, 31)` gives `κ = 2^31 + 2`, so
     `R′ = 2^31 − 2`. That residue is valid and differs from `R = 1`, so `⊥`. The whole case is replayed on the
     reconstruction circuit at `d = 6`, `b = 32` (§7).
7. **Sign network** (the three parity chains, the four bases, the XORs `⟨z, w'⟩`, and the sign XORs).
   - First, each replacement changes some sign bit on some query. The query inputs `r` and `q_1` are independent and
     uniform, and `v = r ⊕ q_1`.
   - A chain is a counter modulo 4 in the encoding `(p, h)`, and every step permutes the state. Each chain gate
     differs from each of its replacements on some `z`. From step 3 on, the state takes all four values and `z_k` is
     free. The first steps are covered by the value-level scans (§7), and the chain does not depend on `d`. So a
     changed intermediate state changes the final `(p, h)`, and at least one base. Each base also serves terms whose
     `w'` avoids bit 0 (`w' = 0` or `e_1`), and those never use a chain wire.
   - `⟨z, w'⟩` (`|w'| ≥ 1`) is not constant, and differs from each of its inputs and their complements on some `z`.
   - `Q(v) = h_v ⊕ p_v` takes all four combinations of `(h_v, p_v)`.
   - The sign XOR `base ⊕ ⟨z, w'⟩` has two independent non-constant inputs.

   A gate of the `q_1` chain affects only server 0's signs. A gate of the `r` or `v` chain affects only server 1's.
   So on that query the fault complements the terms of a nonempty set `F` of one server `t`, and changes each such
   term to `−z`. By Lemma 4.6, with lane `j` holding `δ'` at `v` and `δ` at `u = v ⊕ e`,

       R′ = a·δ' + b·δ,   a = 1 − 2^{ρ+1} Φ_F(0),   b = ∓2^{ρ+1} Φ_F(e),   Φ_F(e) = Σ_{w ∈ F} N_{|w|} χ_e(w).

   - **`b` can be made nonzero.** `Φ_F` takes the values of the Walsh–Hadamard transform of
     `f(w) = N_{|w|}[w ∈ F]`. The even `e` give it directly, and the odd `e` give it at `e ⊕ 1⃗`, because
     `χ_e(w) = (−1)^{⟨w, e ⊕ π(e)1⃗⟩}`. That transform is invertible modulo `M`, and `f ≢ 0`. If `Φ_F(e) ≡ 0` for
     every `e ≠ 0`, then `f` is constant modulo `M`. But `f = 0` outside `Wset` and `f ≢ 0` inside it, so that is
     impossible. Choose `e ≠ 0` with `b ≢ 0`.
   - **(P2) There are `δ', δ ∈ [0, 2^31)` with `R′ ∈ [0, 2^31)` and `R′ ≠ δ'`.**
     - If `b ≢ −1`, take `δ' = 0`. Then `R′ = bδ`. Some `δ` gives `bδ ∈ [1, 2^31)`. If `gcd(b, M) = g > 1`, take the
       `δ < M/g` with `bδ ≡ g`. Otherwise suppose every `bδ` lies in `[2^31, M − 1]`. Then `b ≡ −β` with
       `1 ≤ β < 2^31`, and `β ≥ 2` because `b ≢ −1`. Take `δ = ⌈2^31/β⌉`. Then `bδ ≡ M − βδ ∈ [2^31 − β, 2^31)`.
     - If `b ≡ −1`, take `δ' = 1`, so `R′ = a − δ`. Take `δ = 0` if `a ∈ [0, 2^31)` and `a ≠ 1`. Take `δ = 1` if
       `a = 1`. Otherwise take `δ = a − 2^31 + 1`, which gives `R′ = 2^31 − 1`.

   So `R′` is valid and its extracted bits differ from those of `δ'`: `⊥`.

**Lemma 4.10 (zero-database words).** For the all-zero database of a lane, server `t` stores at `x` the word `1…1`
iff `Q(|x|) = 0`, with two exceptions: `x = 0` on server 1 stores `0…0`, and `x = e_1` on server 0 stores `1…1`.
*Proof.* On words `0…0` / `1…1`, the adder of §4.1 gives `0+0 = 0…0` and `1…1` otherwise (no carry, or carry and
increment of `1…10`). So a butterfly maps patterns `(P, Q)` to `(P ∨ Q, P ∨ ¬Q)`.
- **Server 1.** Stage 1 gives `(0, 1)`. By induction, after stages `1..i` the pattern at node `v` is
  `v_0 ∨ … ∨ v_{i−1}`: two nodes paired at stage `i + 1` carry the same pattern `P`, giving `(P, P ∨ ¬P = 1)`.
  So the transform output is `1…1` iff `y ≠ 0`, and the output sign complements it when `Q(|x|) = 1`.
- **Server 0.** Server 0's input signs and the stage-1 complement rule (§4.2) give the pattern
  `Q(|v ∨ e_0|) ⊕ v_0` after stage 1, a function of `v_0` and `m = |v_{≥1}|`. The same recursion shows that after
  stage 2 each node's pattern is 0 for exactly one residue `c(v_0, v_1)` of the remaining weight modulo 4. After a
  later stage, a node with a 0 bit becomes 1, and a node with a 1 bit keeps the form. So the only 0 output is at
  `y = 1⃗ ⊕ e_1`, that is `x = e_1`.

`costs.decoder_check` compares this rule with the circuit-produced zero tables at `d ≤ 10` and `b ∈ {5, 32}`. ∎

## 5. Cost theorem summary (d = 62)

    W = w·|Wset| + d,   S = w·2^d,   C = d + w·|Wset|,   L = d + G_R,   P = w·2^d + c·G_lane(d),

for both servers. They are identical except for the signs inside preprocessing, which do not change the count.

## 6. The listed point and the board conversion

`qc62`: `d = 62`, `n0 = 146393360968959001624576`, `|Wset| = 173427623923712` (`V(62,15) + V(62,14)`).
Per server: `S = 151115727451828646838272`, `R = B = 173427623923712`, `U = C_a = 5682876380732194816`,
`G_A = 62`, `G_P = 59553763715469095789920256`, `C_q = 62`. Client: `G_Q = 62`, `G_R = 22808427013076914239`.
So `W = 5682876380732194878`, `C = 5682876380732194878`, `L = 22808427013076914301`,
`P = 59704879442920924436758528`.

At `n = 10^24`, `⌈n/n0⌉ = 7` copies (the board's copies conversion, rules §5). The checker (`depir_point`,
reproduced in `submission.json`) gives: `W = 39780134665125364146`, `S = 1057810092162800527867904`
(`= 1.0578 n`, within the `1.1 n`, `2 n` and `4 n` budgets), `C = 39780134665125363774`,
`L = 159658989091538399804`, `P = 417934156100446471057309696`.

**Layout and recorded quantities.** Block `int(x)` is exactly the `c` words of position `x`, so there are no gaps.
Reads are distinct blocks (distinct `w` give distinct `q ⊕ w`), so `B = R`. Every bit of every read block is an
answer output, so `U = w·R`.

**No padding (rules §5).**
1. Every stored block is read on some execution (`q` is uniform), and every read wire is an answer output.
2. Every query bit feeds read addresses. Every answer bit feeds a lane-selection gate. No two message bits are equal
   on every execution, since they are different words or different bits of the table.
3. The constant-folding builder removes constant, single-argument and duplicate gates. Lemmas 4.2 and 4.3 remove the
   gates that are constant or replaceable on valid executions. §4.6 proves that every remaining gate of every circuit
   (preprocessing, query, reconstruction) has, for each replacement in `{0, 1, a, ¬a, b, ¬b}`, an honest execution
   at the listed point on which some output changes. The proof is by gate class. Its finite parts (operand spans at
   `d = 62`, witnesses at `b = 32`, the decoder, and the zero-database words) are checked by `costs.py` (§7). §7 also
   lists the value-level and output-level scans at small parameters: zero findings.
4. The reads address `|Wset|` distinct blocks.
5. Nothing adds error or leakage.

## 7. What `costs.py` checks (`small_case_test`, about 60 s, under 250 MB)

1. The decoding system for every `d ≡ 2 (mod 4)`, `6 ≤ d ≤ 62`: square, nonsingular, all `c_a ≠ 0`, power-of-two
   denominators, every equation re-checked with the integers `N_a`.
2. Butterfly counts: stage 1 equals `11b − 18` for both sign patterns, the generic butterfly `13b − 8`, the adder
   `7b − 4` (`b ∈ {3, 4, 8, 32}`).
3. Whole preprocessing lanes for `b ∈ {3, 4, 8, 32}` and `d ∈ {2, 4, 6}` (`d ≤ 4` for `b ≥ 8`), both servers:
   - the builder's gate count equals `G_lane`;
   - on zero, all-max, every unit-vector and 8 random databases, every output word is `≡` the direct formula of §2
     modulo `2^b − 1`.
4. A value-level padding scan of the preprocessing lane on every database at `d = 2` (`b = 3, 4, 5`): no gate is
   constant, and none equals another wire or its complement.
5. Lemma 4.4 equals the builder at `d = 10` (`b ∈ {3, 4, 8, 32}`, `c ∈ {1, 2, 4, 8}`) and `d = 14`
   (`b ∈ {3, 4, 8}`, `c ∈ {1, 2, 4}`).
6. The whole protocol on every `r`, with the answers read from the tables the preprocessing circuit itself outputs,
   including second zeros:
   - `(d, b, c) = (6, 3, 2)` and `(6, 5, 1)` on every index;
   - `(6, 32, 1)` and `(10, 3, 2)` on sampled indices;
   - zero and random databases.
7. A value-level padding scan of the reconstruction circuit over protocol executions, `(d, b, c) = (6, 5, 2)` and
   `(10, 5, 1)`: zero findings.
8. The bit-extraction stage at `b = 32` on all 31 values of `β` and 533 result words: zero findings, and correct
   output.
9. Lemma 4.5: `mul_sum` (step 4 as built) with coefficients `(1, 1)` (one free adder), `(3, 1)` and `(−5, 3)` at `b = 6`, `(11, −4, 1)` and
   `(7, −3, 5)` at `b = 5`, and `(−15, 1)` at `b = 7`.
   - Exhaustively over all group-sum values, the output is `Σ N_k S_k` modulo `2^b − 1`.
   - The output-level single-gate replacement test modulo `M` (`modm_odc`) reports no removable gate.

10. Lemma 4.6 on the circuit: the term words of the reconstruction circuit equal the formula modulo `2^b − 1`, for
    every `r`. Databases are supported on 1 to 3 positions, plus random other lanes, with circuit-produced tables, at
    `(d, b, c) = (6, 5, 2)` and `(10, 5, 1)`.
11. Lemma 4.7's closed forms (trie operand coefficients, type counts, `κ_k`) against brute force over every
    position and the trie as built: every position at `d = 10`, every 37th position at `d = 14` (all type counts).
12. Lemma 4.7 at `d = 62` (`freedom_check`): 5712 trie-addition types, 8 merges, and 49 multiply-and-sum additions,
    spans modulo 3, 5, 17, 257 and 65537.
13. Lemma 4.8 (`certificates`): C1–C5 at `b = 32`, 13746 (gate, replacement) pairs, each with a witness.
14. §4.6 item 6 and Lemma 4.10 (`decoder_check`):
    - every replacement in `Dec(10)`, exhaustively over the 1024 lane indices;
    - the zero-database words of the preprocessing circuit at `d ≤ 10` against Lemma 4.10;
    - `κ ≠ 0` at `d = 6, 10, 62`;
    - case (ii) replayed on the reconstruction circuit at `d = 6`, `b = 32`, for every `r` of weight 3 and every `β`.

Scope: these are checks at small parameters of circuits whose structure is uniform in `d`, `b` and `c`. The counts at
`d = 62` follow from the closed forms of §4, which are proved there. I also ran the checker's own exact single-gate
ODC scanner (`checkers/odc_scan.py`, `{0, 1, a, ¬a, b, ¬b}` over all outputs) on these circuits at small parameters.
It found the two gates of Lemma 4.3 (since removed) and the stage-1 gate of Lemma 4.2 (since removed).
Its remaining findings appear only at word sizes where the 3-bit `β` decoder has an unused value (`b = 8`, 7 data bits
in a 3-bit field), which do not occur at `b = 32`. Check 8 shows the `b = 32` decoder has none.

## 8. Attribution

The protocol, the quadric-cone decoding identity and the Walsh–Hadamard preprocessing are from Henzinger and
Ragavan, *Doubly-Efficient Private Information Retrieval from Modular Forms* (2026), §6. This submission contributes:
- the one's-complement instantiation modulo `2^32 − 1`, justified by the power-of-two denominators checked in §1;
- the 1024-lane block packing with 31 data bits per word;
- the explicit circuits and their exact counts;
- the listed parameter, chosen for the `n = 10^24` storage budgets `S ≤ 1.1n, 2n, 4n`.
