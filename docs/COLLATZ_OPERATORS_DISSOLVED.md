# Modular-Complement Operator Placement in $3x + q$ (`collatz_operators_dissolved.py`)

A Relative Perspectives application: the standard arithmetic and bitwise operators `+ - * / % & ^ !` are placed in their native algebraic roles inside a single relation, applying exact **negative rendition** (modular carrier-relative complement $C_m(x) = (-1 - x) \bmod m$) together with the **dispersed whole** (polynomial evaluation across all $x$ simultaneously).

Two standalone, zero-external-dependency paths execute every check identically under `python3 -B` and `python3 -B -O` (with `sympy` completely removed):

- Standalone CLI script: [`collatz_operators_dissolved.py`](../collatz_operators_dissolved.py) (`python3 -B -O collatz_operators_dissolved.py`)
- Package & suite integration: `relative_perspectives.discrete.dissolve_collatz_operators()` and Suite `73` in [`relative_perspectives/verify.py`](../relative_perspectives/verify.py)

---

## The Single Trajectory Relation

A $3x + q$ shortcut orbit returning after $k$ odd branches and $L$ halvings obeys the exact integer balance:

$$2^L \cdot v = 3^k \cdot v + C \quad\Longleftrightarrow\quad \mu \cdot v = C \qquad (\mu := 2^L - 3^k),$$

with exact rational barycenter $v = C / \mu$. Each arithmetic or bitwise operator occupies a distinct structural role inside this identity:

| Operator | Atlas | Structural Role in $3x + q$ | Exact Mechanism |
| :--- | :---: | :--- | :--- |
| `*` | `OP_04` | Odd-step scaling | Multiplies by $3$ prior to carry accumulation ($M = 3^k$ across $k$ odd branches). |
| `/` | `OP_05` | 2-adic halving reduction | Exact floor division $x // 2$ removing trailing zero valuations $W = 2^L$. |
| `+` | `OP_03` | Shift & accumulated remainder offset | Adds odd offset $q$ and carry accumulation $C$, related bitwise via $x + y = (x \oplus y) + 2(x \mathbin{\&} y)$. |
| `&` | `OP_06` | Binary carry overlap | Captures bit-carry intersections $2(x \mathbin{\&} y)$ and contiguous $2^e - 1$ runs. |
| `^` | `OP_07` | Carry-free bitwise sum | XOR remainder modulo $2$; matches modular complement $C_m(x)$ **if and only if** $m = 2^k$. |
| `-` | `OP_02` | Sign-mirror duality | Couples $3x + q$ and $3x - q$ across sign: $F_{3,q}(-x) = -F_{3,-q}(x)$. |
| `%` | `OP_08` | Modular residue projection | Isolates finite residue classes modulo $m$ ($x \bmod 2^k$ parity gating) whose kernel records integer wrap count. |
| `!` | `OP_09` | Carrier-relative complement | Maps $x \mapsto (-1 - x) \bmod m$ inside modulus $m$, reversing the parity of the standard representatives exactly when $m$ is even. |

---

## The Modular Complement Field (`mod_not_field`)

On $K = \mathbb{Z}/m\mathbb{Z}$, the carrier-relative complement is the exact involution:

$$C_m(x) := (m - 1 - x) \bmod m \equiv (-1 - x) \pmod{m}.$$

- $C_m(C_m(x)) = x$ identically for every $x \in \mathbb{Z}/m\mathbb{Z}$.
- Note the structural boundary separating base-$2$ bitwise complement from general modular complement: bitwise XOR `(~x) & (m - 1)` coincides with $C_m(x)$ **only when $m = 2^k$** (such as $m = 8$ or $m = 16$), and diverges on composite mixed-factor moduli such as $m = 24$ (since $24$ is not a power of two). Keeping both forms explicit prevents conflating bit-width masking with modular arithmetic.

---

## Which offsets can a complement test distinguish?

Comparing the two orders of the affine formula (extended to both parities) $x \mapsto 3x + q$ around $C(x) = -1 - x$ over exact $\mathbb{Z}[x, q]$ yields the commutator identity:

$$D_2(x, q) := \bigl(3 \cdot (-1 - x) + q\bigr) - \bigl(-1 - (3x + q)\bigr) = 2(q - 1).$$

**Over the integers**, the two orders agree exactly at $q=1$. For $q=3,5$ the respective differences are 4 and 8. An even difference $d$ recovers the offset as $1+d/2$. An odd difference is impossible. If the offset must be odd, the difference must be divisible by four.

**Modulo $m$**, agreement means $m$ divides $2(q-1)$. Cancelling their common factor gives

$$q \equiv 1 \pmod{m/\gcd(m,2)}.$$

For all offset classes there is one solution when $m$ is odd and two when $m$ is even. For $m=24$ those two classes are **1 and 13**, both odd. Here is the information lost when the difference wraps once.

| $x=7$ | Affine after complement | Complement after affine | Integer difference | Difference modulo 24 |
| --- | ---: | ---: | ---: | ---: |
| $q=1$ | −23 | −23 | 0 | 0 |
| $q=13$ | −11 | −35 | 24 | 0 |

The *zero difference* confuses these offsets. The common output modulo 24 still distinguishes them (1 versus 13). Keeping the signed number of wraps also restores the integer difference. For instance, $q=-11$ gives −24, another modular zero with the opposite winding. In the package output, `mod_exact` checks the identity. `commutes_mod_m` asks whether the resulting residue vanishes.

The affine calculation extends $3x+q$ to every input. The parity-dependent shortcut instead sends 7 to 11 and −8 to −4 at $q=1$. Complementing 11 gives −12. The two shortcut displacements agree even though the shortcut does not commute with complement. [Recover the starting integer from successive changes](https://github.com/TheCosmicPattern/dossiers/blob/main/org_constellation/complement-and-carry/README.md#how-far-did-it-move).

Sign reversal is another operation. The identity $F_{3,1}(-x)=-F_{3,-1}(x)$ pairs the tested minima −1, −5 and −17 with 1, 5 and 17. Cycle membership needs the actual parity word. For $q=5$ the shortcut path $19,31,49,76,38,19$ gives $W=32$, $M=27$, $C=95$ and $(W-M)19=95$.

*Open in working notes:* Earlier working notes also read cycle minima as the repunit `11` in the relative base $p = n - 1$; because every integer $n \ge 3$ writes as $11_{(n-1)}$, that remark does not yet select cycles independently — the verified selector here is the ledger identity $\mu = 2^L - 3^k$, and what the base-$(n-1)$ reading adds remains an open question.

*Scope Note:* This script verifies exact finite algebraic operator placement and the `2(q - 1)` equivariance defect inside the $3x + q$ carrier relation; the full nonsymmetric scene-level closure and single-carrier scope boundaries live in sibling repository `TheCosmicPattern/collatz`.
