# Exact Residuals — Complete Proofs & Practitioner's Handbook

> **Navigation:** [`TheCosmicPattern`](https://github.com/TheCosmicPattern/TheCosmicPattern) › [`exact-residuals`](../README.md) › **`docs/PROOFS_AND_PLAYBOOKS.md`** · [Specification](SPECIFICATION.md) · [Architecture](../ARCHITECTURE.md)

This handbook is a complete, self-contained mathematical proof reference and operational manual for **`exact-residuals`** (`python3 -m exact_residuals` / `import exact_residuals`, backed by [`relative_perspectives/`](../relative_perspectives/__init__.py) with [`PRCT_TOOL_a1.py`](../PRCT_TOOL_a1.py) preserved as a backward-compatible shim). For the concise architectural specification and cross-field vocabulary, see [SPECIFICATION.md](SPECIFICATION.md) and [`ARCHITECTURE.md`](../ARCHITECTURE.md).

Start with [worked arithmetic](#walkthroughs); consult the proofs by scene: [relational](#relational-scenes), [discrete](#discrete-scenes), [geometry, timing and networks](#geometry-timing-networks), or [closure and calibration](#closure-calibration). The [extension suites](#extension-suites), [Lean verification](#formal-verification) and [practical playbooks](#practical-playbooks) serve different purposes. Compare each claim's hypotheses with a change that breaks its conclusion; the [moving string](#can-the-return-distinguish-motion) shows why algebraic inversion still needs a physical observation law.

---

<a name="walkthroughs"></a>

## Part I — First Principles With Four Worked Arithmetic Walkthroughs

Before any formal theorem, four 30-second pen-and-paper calculations demonstrate the entire core method:

### Walkthrough 1 — Quotient + Remainder & Lossless Defect Pairs
Whenever a measurement $x$ is divided by a step or period $P > 0$, Euclidean division yields $x = qP + r$ ($q = \lfloor x/P \rfloor$, $0 \le r < P$). More generally, let $E$ be an additive abelian group. For any observation $a : E \to Q$ and reconstruction $b : Q \to E$, the following joint record is injective
$$\mathrm{Hol}_{(a,b)}(x) = \bigl(a(x),\; \delta_{\mathrm{raw}}(x)\bigr), \qquad \delta_{\mathrm{raw}}(x) := b(a(x)) - x.$$
- *Numbers:* Quantize $x = 11/5$ onto grid step $h = 1/3$ via $a(x) = \lfloor x/h \rfloor = \lfloor 33/5 \rfloor = 6$ and $b(q) = q h = 6/3 = 2$. Then $\delta_{\mathrm{raw}}(11/5) = 2 - 11/5 = -1/5$, and $b(6) - (-1/5) = 11/5$ recovers $x$ identically. Quantizing $x = -7/3$ gives $q = -7$, $\delta_{\mathrm{raw}} = 0$.
- *Cross-workshop boundary:* Extremal summaries (`min`, `max`, `mean`, `k_r`), floating-point rounding walls, parity blanks, and signed voids are poly-epimorphic views of this same retained-remainder boundary; see the [Atlas cleave compass](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/ATLAS.md#navigating-across-charts-chains-and-primordial-cleaves).

### Walkthrough 2 — Partition Before Metric & Non-XOR Disagreement Poset
Keep duplicate rows verbatim and begin from each column's equivalence kernel $\ker(c) = \{(\omega, \omega') : c(\omega) = c(\omega')\}$ before imposing numeric distances.
- *Numbers:* On the 3-row table $\Omega = \{(\texttt{a}, 0, 0), (\texttt{b}, 1, 0), (\texttt{c}, 0, 1)\}$ anchored at row $\texttt{a}$, the columns disagreeing with $\texttt{a}$ are:
  - $\Sigma_{\texttt{a}}(\texttt{a}) = \varnothing$, $\Sigma_{\texttt{a}}(\texttt{b}) = \{1\}$, $\Sigma_{\texttt{a}}(\texttt{c}) = \{2\}$.
  - Their symmetric difference $\{1\} \oplus \{2\} = \{1, 2\}$ **never occurs** — proving binary $\mathbb{F}_2$ linearity fails on general data.
  - Yet descending Möbius inversion $m(S) = Z(S) - \sum_{S \subsetneq T} m(T)$ on superset counts $Z(\{1,2\}) = 0$, $Z(\{1\}) = 1$, $Z(\{2\}) = 1$, $Z(\varnothing) = 3$ gives exact $m(\{1,2\}) = 0$, $m(\{1\}) = 1$, $m(\{2\}) = 1$, $m(\varnothing) = 1$, summing back to $Z(\varnothing) = 3$.

### Walkthrough 3 — Non-Inline Curvature (`Delta-Cancellation`) & Its Failing Twin
Discrete floor jumps look jagged inline, yet carry **zero curvature**. For modulus $m > 0$, shifted threshold $\Phi_m(w)(h) := \lfloor (w+h)/m \rfloor$, cyclic shift $\sigma_u(h) := (u+h) \bmod m$, and carry 2-cocycle $\kappa_m(x,y) := \lfloor (x+y)/m \rfloor - \lfloor x/m \rfloor - \lfloor y/m \rfloor \in \{0, 1\}$:
$$\Gamma_m(u, v, h) = \Phi_m(v)(h) - \Phi_m(v)(\sigma_u(h)) = \kappa_m(u, h) + \kappa_m(v, h) - \kappa_m(u+v, h) - \kappa_m(u, v), \qquad \sum_{h=0}^{m-1} \Gamma_m(u, v, h) = 0.$$
- *Numbers at $m = 3, u = 2, v = 5$:* $\kappa_3(2, 5) = \lfloor 7/3 \rfloor - \lfloor 2/3 \rfloor - \lfloor 5/3 \rfloor = 2 - 0 - 1 = 1$. Across $h \in \{0, 1, 2\}$:
  - $h = 0$: $\kappa_3(2,0) + \kappa_3(5,0) - \kappa_3(7,0) - 1 = 0 + 0 - 0 - 1 = -1$.
  - $h = 1$: $\kappa_3(2,1) + \kappa_3(5,1) - \kappa_3(7,1) - 1 = 1 + 1 - 0 - 1 = +1$.
  - $h = 2$: $\kappa_3(2,2) + \kappa_3(5,2) - \kappa_3(7,2) - 1 = 1 + 1 - 1 - 1 = 0$.
  - Total $\sum_{h=0}^2 \Gamma_3(2, 5, h) = -1 + 1 + 0 = 0$.
- *Failing twin:* Dropping the constant offset $-\kappa_3(2, 5) = -1$ gives $(0, 2, 1)$ with sum $3 = m \neq 0$, manufacturing spurious curvature out of a flat cyclic shift.

### Walkthrough 4 — Transverse Residual Recruitment (Theorem 0)
A single decimated view hides information inside a blind ideal; a transverse view recruits that discarded remainder without inverting a matrix.
- At $m=4$, offset $a$ rotates each residue before the floor is taken. In block $t=0$ the observation is $y_a=\sum_r c_r\lfloor b((r+a)\bmod 4)/4\rfloor$. At $b=2$ both $\{0,2,2\}$ and $\{1,2,3\}$ give $(2,2,1,1)$. At $b=6$ their readings are $(6,9,3,6)$ and $(8,7,5,4)$. Subtracting the aligned readings recovers each population by the formula in the proof below.

---

<a name="relational-scenes"></a>

## Part II — Face I: Complete Proofs for Multi-View Relational Scenes, Tableaus & Allocations

### Theorem I.1 — Situated Availability, Fiber Preservation, Antitone Duality & Guarded Target Certainty
**Statement.** Let $K$ be a nonempty finite collection of complete occurrences (retaining multiplicity), $J$ an indexed family of views $q_j : K \twoheadrightarrow I_j$, $\mathrm{Eq}(f) := \{(\omega, \omega') \in K^2 : f(\omega) = f(\omega')\}$, and $E_L := \bigcap_{j \in L} \mathrm{Eq}(q_j)$ for $L \subseteq J$.
1. Target $t : K \to I_t$ factors uniquely through the attained image of $\pi_L(\omega) = (q_j(\omega))_{j\in L}$ ($t = \bar{t} \circ \pi_L$) iff $E_L \subseteq \mathrm{Eq}(t)$.
2. If $E_p = E_q$ via $q = b \circ p$, then complete occurrence fibers match identically: $\{\omega \in K : p(\omega) = y\} = \{\omega \in K : q(\omega) = b(y)\}$.
3. On a nonempty surviving slice $F = \{\omega \in \mathrm{dom}_{\mathrm{eq}}(L \cup \{t\}) : \pi_L(\omega) = y_L\}$ with a **closed, finite equating target image $I_{t,\mathrm{eq}}$**, target certainty ($t(\omega) = w^*$ for all $\omega \in F$) holds iff $\lvert \{t(\omega) : \omega \in F\} \rvert = 1$ (equivalently excluded count $E_t = \lvert I_{t,\mathrm{eq}} \rvert - 1$), even when $\lvert F \rvert > 1$ (exact target certainty despite unresolved source ties).

**Proof.**
1. *($\Rightarrow$)* If $t = \bar{t} \circ \pi_L$ and $(\omega, \omega') \in E_L$, then $\pi_L(\omega) = \pi_L(\omega')$, hence $t(\omega) = \bar{t}(\pi_L(\omega)) = t(\omega')$. *($\Leftarrow$)* Set $\bar{t}(y) := t(\omega)$ for any witness $\omega$ with $\pi_L(\omega) = y$; any second witness $\omega'$ satisfies $(\omega, \omega') \in E_L \subseteq \mathrm{Eq}(t)$, so $t(\omega) = t(\omega')$, making $\bar{t}$ unique and well-defined on $\pi_L(K)$.
2. Since $E_p = E_q$, $b$ is a bijection from $\pi_p(K)$ onto $\pi_q(K)$, so $b(p(\omega)) = b(y) \iff p(\omega) = y$, preserving every duplicate occurrence and exact multiplicity.
3. On the equating domain, excluding $\lvert I_{t,\mathrm{eq}} \rvert - 1$ target values leaves a unique value $w^* \in I_{t,\mathrm{eq}}$ on $F$ even when distinct $\omega_1 \neq \omega_2 \in F$ differ on non-$t$ coordinates ($\lvert F \rvert - 1 > 0$). Finally, $L \subseteq L' \Rightarrow E_{L'} \subseteq E_L$ yields the antitone Galois connection $(\mathcal{P}(J), \subseteq) \leftrightarrow (\mathrm{Eq}(K), \supseteq)$. $\blacksquare$

*Failing twin:* Including an out-of-domain tag (`VOID`) or one-sided bound (`AtLeast(k)`) inside $I_{t,\mathrm{eq}}$, or assuming uniqueness on an open domain, breaks $E_t = \lvert I_{t,\mathrm{eq}} \rvert - 1$. (*Verified:* `PreparedScene.query_implicative`, `mutual_availability_audit` — Suites `12, 13, 29`.)

---

### Theorem I.2 — Non-XOR Disagreement Poset, Descending Möbius Inversion & Cardinal Balance
**Statement.** Fix anchor $x \in K$ and retained views $P \subseteq J$. Define each occurrence's disagreement support $\Sigma_x(\omega) := \{j \in P : q_j(\omega) \neq q_j(x)\}$, cumulative superset mass $Z(S) := \lvert \{\omega \in K : S \subseteq \Sigma_x(\omega)\} \rvert$, and descending Möbius transform
$$m(S) := Z(S) - \sum_{S \subsetneq T \subseteq P} m(T).$$
Then $\Sigma_x(K)$ is not generally closed under symmetric difference $\oplus$, yet $Z(S) = \sum_{S \subseteq T} m(T)$ holds unconditionally on every typed dataset, and tie count $U = \lvert H_{\mathrm{ret}} \rvert - \lvert H_{\mathrm{full}} \rvert$ and excluded count $E = \lvert K \rvert - \lvert H_{\mathrm{ret}} \rvert$ obey $M = U + E$ ($\Delta E = -\Delta U$ upon adding any view).

**Proof.** On $\{(\texttt{a},0,0), (\texttt{b},1,0), (\texttt{c},0,1)\}$ anchored at $\texttt{a}$, attained supports are $\varnothing, \{1\}, \{2\}$ while $\{1\} \oplus \{2\} = \{1,2\}$ is unattained. Because $(2^P, \supseteq)$ is a finite poset, downward induction on $\lvert S \rvert$ from $\lvert P \rvert$ gives $Z(S) = m(S) + \sum_{S \subsetneq T} m(T)$. Since $H_{\mathrm{full}} \subseteq H_{\mathrm{ret}} \subseteq K$, disjoint union yields $\lvert K \rvert - \lvert H_{\mathrm{full}} \rvert = (\lvert H_{\mathrm{ret}} \rvert - \lvert H_{\mathrm{full}} \rvert) + (\lvert K \rvert - \lvert H_{\mathrm{ret}} \rvert) = U + E$; refining $H_{\mathrm{ret}}$ shifts occurrences strictly from $U$ to $E$, giving $\Delta E = -\Delta U$. $\blacksquare$

*Failing twin:* Assuming $\mathbb{F}_2$ XOR closure fails on the 3-row witness above. (*Verified:* `PreparedScene.scene_prct_relation` — Suite `12`.)

---

### Theorem I.3 — Injective Raw Cleave Holonomy & Exact Rational Schur $\chi^2$ Conservation
**Statement.**
1. For any map $a : E \to Q$ and lift $b : Q \to E$, the pair $\mathrm{Hol}_{(a,b)}(r) := (a(r),\, b(a(r)) - r)$ is unconditionally injective with exact inverse $r = b(\text{read}) - \text{draw}$.
2. Let $C \in \mathbb{Q}^{n \times n}$ be symmetric positive-definite and $P \in \mathbb{Q}^{k \times n}$ have full row rank $k$. Define $B := C P^T (P C P^T)^{-1} \in \mathbb{Q}^{n \times k}$. For every $e \in \mathbb{Q}^n$, setting $e_{\mathrm{vis}} := B(Pe)$ and $r_{\mathrm{ret}} := (I - BP)e$ satisfies $P r_{\mathrm{ret}} = 0$, $e_{\mathrm{vis}}^T C^{-1} r_{\mathrm{ret}} = 0$, and exact rational $\chi^2$ conservation:
   $$e^T C^{-1} e = (Pe)^T (P C P^T)^{-1} (Pe) + r_{\mathrm{ret}}^T C^{-1} r_{\mathrm{ret}}.$$

**Proof.**
1. Substituting $\text{read} = a(r)$ and $\text{draw} = b(a(r)) - r$ yields $b(\text{read}) - \text{draw} = b(a(r)) - (b(a(r)) - r) = r$ identically.
2. Compute $P B = (P C P^T)(P C P^T)^{-1} = I_k$, so $P r_{\mathrm{ret}} = P e - P B P e = 0$. Next, $e_{\mathrm{vis}}^T C^{-1} r_{\mathrm{ret}} = (Pe)^T (PCP^T)^{-1} P C C^{-1} r_{\mathrm{ret}} = (Pe)^T (PCP^T)^{-1} (P r_{\mathrm{ret}}) = 0$. Expanding $e = e_{\mathrm{vis}} + r_{\mathrm{ret}}$ inside $e^T C^{-1} e$ kills the cross term, leaving $e_{\mathrm{vis}}^T C^{-1} e_{\mathrm{vis}} + r_{\mathrm{ret}}^T C^{-1} r_{\mathrm{ret}} = (Pe)^T (PCP^T)^{-1} (Pe) + r_{\mathrm{ret}}^T C^{-1} r_{\mathrm{ret}}$. $\blacksquare$

*Failing twin:* Exporting $a(r) = 0$ as $r = 0$ drops $\delta_{\mathrm{raw}}(r)$ and destroys injectivity on every non-injective quantizer. (*Verified:* `wrap_lossy_cleave`, `schur_covariance_split` — Suites `18, 41`.)

---

#### Select the next linear measurement by its actual returned residual

Keep the SPD covariance $C$ and full-rank observation matrix $P$ of Theorem I.3, and write

$$K = C - C P^\top (P C P^\top)^{-1} P C.$$

$K$ is the positive semidefinite residual covariance, with $P K = 0$. For a candidate additional row $a^\top$, put $d = a^\top K a$. If $d = 0$ the row is redundant in this exact covariance scene (because $K \succeq 0$ implies $K a = 0$). Otherwise the new retained covariance is

$$K_{\mathrm{new}} = K - \frac{(K a)(K a)^\top}{d}.$$

**Proof.** Substitute the stacked observation matrix with rows $P, a^\top$ into the original formula, and eliminate the existing observation block by its Schur complement $d$. Equivalently write $C = C^{1/2} C^{1/2}$, use the row space of $P C^{1/2}$, and subtract the orthogonal projector onto the residualized row $C^{1/2} a$ in its orthogonal complement. Multiply the resulting projector on both sides by $C^{1/2}$. The formula is valid even if $K$ is singular, and $K_{\mathrm{new}} \succeq 0$. In rational data the computation uses only the displayed rational matrices and division by a certified positive $d$. $\blacksquare$

For a target row $t^\top$ the exact decrease of its residual variance is

$$t^\top K t - t^\top K_{\mathrm{new}} t = \frac{(t^\top K a)^2}{d}.$$

The target, not just the total trace, thus selects the next sensor. For $K = \mathrm{diag}(0, 1, 9)$ and $t = e_2$, the row $a = e_3$ removes nine units of trace but no target uncertainty; row $a = e_2$ removes only one unit of trace and closes the target exactly. For any scalar candidate, Cauchy–Schwarz gives the upper bound $t^\top K t$, and equality means the residualized target and sensor are proportional (or the target was already fixed). With noisy new observations the denominator must include their actual noise covariance; this is the exact row-reading scene, not a noise-independent guarantee.

This is an exact linear-covariance companion of the [finite fault-graph side-reading theorem](https://github.com/TheCosmicPattern/axioms/blob/main/axioms/residual_closure.md#recompute-rival-explanations-before-closing-their-ambiguity). A continuous quadratic residual decreases by a Schur amount, whereas the finite conflict scene gains by removing connecting edges. One intervention can be valuable in either, but they do not share a numerical loss measure without an explicit map.

### Theorem I.4 — Metric-Free Reciprocal Kernel Theorem & Continuation Commutation
**Statement.** Let $f : K \to A$ and $g : K \to B$ be non-constant views on $K$. A unique bijection $b : f(K) \to g(K)$ satisfies $g = b \circ f$ iff $\ker(f) = \ker(g)$. Under transition maps $(T_A, T_B)$ acting on aligned occurrences, dynamics commute across the relabeling iff $b(T_A(f(\omega))) = T_B(b(f(\omega)))$ for all $\omega \in K$.

**Proof.** If $g = b \circ f$ for a bijection $b$, then $g(\omega) = g(\omega') \iff b(f(\omega)) = b(f(\omega')) \iff f(\omega) = f(\omega')$, so $\ker(f) = \ker(g)$. Conversely, if $\ker(f) = \ker(g)$, define $b(f(\omega)) := g(\omega)$; well-definedness follows from $\ker(f) \subseteq \ker(g)$, injectivity from $\ker(g) \subseteq \ker(f)$, and surjectivity from construction onto $g(K)$. Continuation defect $\delta(\omega) := \mathbf{1}[b(T_A(f(\omega))) \neq T_B(g(\omega))]$ vanishes identically iff the diagram commutes. $\blacksquare$

The proof also covers constant observations. Their one-class bijection distinguishes no occurrences. In `reciprocal_surface_match`, both `" x "` and `"x"` belong to the class `"x"`. The comparison uses the same normalization and type distinctions throughout.

**Which continuations agree?** Suite 14 allows several or no successors. At each occurrence $i$ compare the set of labels $g(j)$ for all reported steps $i\to j$ with the set of destinations permitted from $g(i)$. The defect counts the size of their symmetric difference summed over occurrences. For maps with one destination each, a mismatch counts twice. With either relation missing the comparison is unavailable.

Take labels `False` and integer `0`. A swap and two loops have the same labels and the same number of arrows. At each occurrence one destination is missing and another is extra, for a defect of four. Two swaps agree. Now assign the same label to both occurrences. A swap and one label loop agree too, until we remove the step from occurrence 1. The remaining step still exhibits the loop, but occurrence 1 has no successor. Suite 28 separately checks whether steps stay in scope.

---

### Theorem I.5 — Minimal Forbidden Combinations, Irredundant View-Join Repair & Conditional Count Minors
**Statement.**
1. On a finite table $R \subseteq \prod_{j\in J} I_j$, the inclusion-minimal partial assignments $p \notin \pi_{\mathrm{dom}(p)}(R)$ (whose every proper sub-assignment is observed) form an antichain clutter certifying every structural zero.
2. Given views $\{V_k\}$ covering $J$, the natural join $J(R) := \bowtie_k \pi_{V_k}(R)$ satisfies $R \subseteq J(R)$; each phantom row $z \in J(R) \setminus R$ is blocked by adding view scope $W$ iff $W$ hits every disagreement set $\Delta(z, r) = \{j : z_j \neq r_j\}$ ($r \in R$). Selecting a minimal cover of $J(R) \setminus R$ from minimal transversals and pruning redundant scopes yields an irredundant repair where every added view carries at least one exclusive phantom witness, while lossless joins return `spurious_count == 0`, `remaining_spurious_count == 0`.
3. Two columns $X, Y$ are conditionally independent given a positive-count stratum $Z = z$ iff every $2 \times 2$ minor of the stratum count matrix $M_z$ vanishes ($\det M_z|_{2\times 2} = 0$).

**Proof.**
1. By minimality, no minimal forbidden partial assignment strictly contains another, forming a Sperner antichain.
2. Every actual row $r \in R$ agrees with its own projections, so $R \subseteq J(R)$. A phantom row $z \notin R$ disagrees with every $r \in R$ on nonempty $\Delta(z, r)$; $\pi_W(z) \notin \pi_W(R) \iff \forall r \in R,\, W \cap \Delta(z, r) \neq \varnothing$, i.e., $W$ is a transversal of $\{\Delta(z, r)\}_{r\in R}$. Pruning any view whose covered phantom set is contained in the union of the remaining views guarantees each kept view owns an exclusive witness. The same necessity law applies within a scope: for each indispensable reading $j$ in a minimal transversal $W$, some actual disagreement set $D$ satisfies $D\cap W=\{j\}$; otherwise $W\setminus\{j\}$ still meets every requirement. Conversely, such a witness for every $j$ proves irredundancy. [Dossiers](https://github.com/TheCosmicPattern/dossiers/blob/main/PRESENTATION/PRES_14_OPTION_AND_ORIENTATION_WHICH_WAY_DOSSIER.md#how-this-arises-within-the-joint-system) applies the same law to an attained record's target image and to implication throughout a finite scene. These are different requirements, not a requirement to distinguish all source occurrences. `plan_target_probes` reports one source-level necessity witness per selected reading and checks each returned scope, or the impossibility collision; the exact cover algorithm establishes enumeration completeness.
3. A nonnegative matrix has rank $\le 1$ (equivalently $M_{ij} = u_i v_j$, exact conditional independence) iff all $2 \times 2$ minors vanish. $\blacksquare$

*Failing twin:* Dropping the empty-spurious schema fields (`remaining_spurious_count`) crashes lossless tables; ignoring $2 \times 2$ minors misses conditional dependence. (*Verified:* `minimal_forbidden_partials_nkots`, `audit_and_repair_views`, `conditional_count_audit_rows` — Suites `15, 16, 41`.)

---

### Theorem I.6 — Complement-Polarized Rule Closure & Reader-Graph Preservation
**Statement.**
1. On binary rows $A \subseteq \{0, 1\}^n$, closing $A$ under coordinatewise bitwise AND alone (positive Horn / formal concept closure) invents `28` non-codeword hallucinations on the `[7,4,3]` code (`36` on `[8,4,4]`). Doubling each row to $(x, \mathbf{1} \oplus x) \in \{0, 1\}^{2n}$, closing under AND, and filtering consistent pairs ($x_i + \bar{x}_i = 1$) recovers $A$ identically with **`0` hallucinations**.
2. Two candidate views on a finite situation can produce identical local pairwise distinction faces while possessing non-isomorphic value graphs (e.g., `2` vs. `4` fibers); likewise, even parity, odd parity, and $\{0, 1\}^3$ agree on every proper 1-view and 2-view. Hence closure must preserve full value graphs, not distinction faces alone.

**Proof.**
1. Label the eight positions by binary triples. The 16 extended words are precisely the affine binary functions on these triples. Their supports are empty, the full space or one of 14 planes. AND intersects supports. Two nonparallel planes cut out a pair, and three independent equations pick out a point. Every pair and point occurs this way. Thus the new words are exactly $\binom82+8=36$. Removing the origin commutes with intersection. Every remaining pair and singleton still occurs and none is in the seven-place code, giving $\binom72+7=28$. Compare [deleting another position](https://github.com/TheCosmicPattern/Rubicon/blob/cdc6a7633639902c2362e2d77d4215bad27f9780/HORIZON_AND_EVERSION.md#which-places-can-disappear-together). For arbitrary nonempty binary data, doubling each row to $(x,\bar x)$ and intersecting two distinct rows leaves both entries zero at a difference. Further intersections cannot restore that pair. Consistency therefore retains exactly the original rows.
2. On the 4-element domain $K = \{0, 1, 2, 3\}$ with anchor view $a = (0, 0, 1, 1)$, compare $f_1 = (0, 1, 0, 1)$ (`2` fibers of size `2`) and $f_2 = (0, 1, 2, 3)$ (`4` singleton fibers): on every pair inside a fiber of $a$ (`{0,1}` and `{2,3}`), both $f_1$ and $f_2$ separate identically, yet $f_1$ equates `(0,2)` and `(1,3)` while $f_2$ does not. Likewise on $\{0, 1\}^3$, every 2-coordinate projection of even parity (`4` words) and odd parity (`4` words) covers all `4` pairs $\{0, 1\}^2$, matching full $\{0, 1\}^3$ identically. $\blacksquare$

*Failing twin:* Positive-only closure on `[7,4,3]` jumps hallucinations from `0` to `28`. (*Verified:* `positive_vs_polarized_horn_closure`, `purify_galois_closure_with_horizon_decimation` — Suites `40, 61`.)

---

### Theorem I.7 — Row-Restriction Collider Monotonicity, Float-Free $\mathbb{Q}[z]$ Periodic Unblinding & Unit-Trace Carry Kernel
**Statement.**
1. Restricting a table $R$ to any subset $R' \subseteq R$ preserves functional sufficiency ($E_L \subseteq \mathrm{Eq}(t)$) monotonically, yet can create nonzero $2 \times 2$ survival minors breaking independence (Berkson collider bias).
2. At block zero the cyclic observations recover all counts iff $\gcd_{\mathbb Q[z]}(P_{m,b}(z),z^m-1)=1$, where $P_{m,b}(z)=\sum_{r=0}^{m-1}\lfloor br/m\rfloor z^r$. For $m>1$ and $b>1$ coprime to $m$ the matrix has full rank. A proper divisor $1<b<m$ has blind factor $1+\cdots+z^{m/b-1}$, while $b=0,1$ gives the zero row. With integer block $t$, positive period $m$, and a second base $b'=b+mh$ with $h\ne0$, put $S_a=(y'_a-y_a)/h$. The total count is $\ell=2\sum_a S_a/[m(2mt+m-1)]$ whenever the denominator is nonzero. Then $c_{m-1-a}=(\ell+S_a-S_{(a+1)\bmod m})/m$. At $m=1,t=0$ every count gives zero on both passes.
3. For $s\ge1$ put $C_{rh}=s[(r+h)\ge s]-r$ on $0\le r,h<s$. Then $2C^2=sT$, where $T_{rh}=2\min(r,h)(s-\max(r,h))-r(s-r)$. Delete row and column zero to obtain $T_+$. **For $s\ge2$** its inverse is $(I+J)L/(2s)$ with trace one. Here $J$ is all ones and $L$ has diagonal 2 and adjacent entries $-1$. At $s=1$ the program returns `None` for the trace.

**Proof.**
1. If $E_L \subseteq \mathrm{Eq}(t)$ on $R$, intersecting both sides with $R' \times R'$ preserves inclusion; restricting a $2 \times 2$ all-ones matrix to an L-shaped 3-cell subset changes $\det$ from `0` to `-1`.
2. The block-zero cyclic system is invertible exactly when its polynomial is a unit modulo $z^m-1$, giving the gcd criterion. In the two-pass calculation let $n_{r,a}=mt+((r+a)\bmod m)$. Each occurrence contributes $\lfloor bn_{r,a}/m\rfloor-t$ to $y_a$. Changing $b$ to $b+mh$ adds exactly $h n_{r,a}$, hence $S_a=\sum_r c_r n_{r,a}$. Across all offsets each residue visits every position once. Summing gives $\sum_a S_a=m(2mt+m-1)\ell/2$. From one offset to the next all positions advance by one except the position wrapping from $m-1$ to zero. Thus $S_{(a+1)\bmod m}-S_a=\ell-mc_{m-1-a}$. These differences recover the counts in $O(m)$ arithmetic operations once the two passes are available.
3. Row $r$ of $C$ sums to zero. Summing its product with column $h$ gives $(C^2)_{rh}=s(s\min(r,h)-rh)-sr(s-r)/2$. For the active indices write $K_{rh}=\min(r,h)(s-\max(r,h))$. The slopes in $h$ drop by $s$ at $r$, with both endpoints fixed at zero, so $KL=sI$. Row $r$ of $K$ sums to $sr(s-r)/2$. Hence $T_+(I+J)=2K$. Finally $\operatorname{tr}(L)=2(s-1)$ and $\operatorname{tr}(JL)$ is the sum of all entries of $L$, namely two. When $s=2$ the two ends coincide and the single scaled entry is four. $\blacksquare$

*Failing twin:* Applying an identical common-mode offset $\delta$ to both passes breaks forward compatibility; omitting base shear at $m=4, b=2$ collides `{0,2,2}` and `{1,2,3}`. (*Verified:* `audit_restriction_monotonicity`, `audit_floor_quotient_blind_trichotomy_eq74`, `invert_base_shear_eq75`, `dirichlet_greens_carry_kernel` — Suites `37, 38, 41`.)

---

### Theorem I.8 — Stationary Linear-Gaussian Lag Recovery & Non-Commuting Rank-1 Memory Updates
**Statement.** For a stationary linear-Gaussian process $dX = A X\,dt + dW$ with covariance $C = \mathbb{E}[X(0)X(0)^T] \succ 0$, noise covariance $Q = -(AC + CA^T)$, and lag covariance $R(t) = e^{tA} C$:
1. Static covariance $C$ alone is blind to antisymmetric circulation $J := \frac{1}{2}(AC - CA^T)$, whereas short-time lag derivative $S := R'(0^+) = AC$ recovers $J = \frac{1}{2}(S - S^T)$ and $A = (J - \frac{1}{2}Q) C^{-1}$ uniquely.
2. Let $M=C+uu^T$, $N=C+vv^T$, $X=M^{-1}$ and $Y=N^{-1}$. Then $XCY=YCX$ exactly when $u,v$ are dependent or $u^TC^{-1}v=0$. For ordinary composition $XY=YX$ exactly when $M$ commutes with $uu^T-vv^T$. Adding both terms before inversion gives the same inverse in either order.

**Proof.** Differentiate $R(t)$ at $0^+$ to obtain $S=AC$. Its symmetric part is $-Q/2$ and its skew part is $J$, giving $A=(J-Q/2)C^{-1}$. Take $J=\omega\begin{pmatrix}0&1\\-1&0\end{pmatrix}$ with $Q=2I_2$. Every real $\omega$ gives the same $C=I_2$ while $S=-I_2+J$ exposes $\omega$ directly.

**Which comparison detects order?** Put $a=C^{-1}u$, $b=C^{-1}v$. Direct multiplication gives $X=C^{-1}-aa^T/(1+u^Ta)$ and likewise for $Y$. The linear terms cancel in the difference

$$XCY-YCX=\frac{(u^TC^{-1}v)(ab^T-ba^T)}{(1+u^Ta)(1+v^Tb)}.$$

The second factor vanishes precisely for dependent vectors. Inverting the ordinary products instead tests $MN=NM$, equivalently $M(M-N)=(M-N)M$. The inserted covariance matters. Under an invertible change $(C,u,v)\mapsto(GCG^T,Gu,Gv)$ the first product becomes $G^{-T}(XCY)G^{-1}$. Ordinary multiplication inserts $G^{-1}G^{-T}$ between $X$ and $Y$ inside those outer factors.

Use $u=(1,0)^T$ and send the second coordinate into the first. In the first three rows take the [Suite 25](../relative_perspectives/verify.py) covariance with rows $(3,1),(1,2)$. The last uses $I_2$. Each pair gives the two orders. In dimension two this entry decides equality because both differences are skew.

| $v^T$ | $u^TC^{-1}v$ | $XY,\ YX$ | $XCY,\ YCX$ |
|---|---:|---|---|
| $(1,1)$ | $1/5$ | $-1/7,-11/56$ | $-5/28,-11/56$ |
| $(-1,2)$ | $-4/5$ | $-2/161,-2/161$ | $5/161,13/161$ |
| $(1,2)$ | $0$ | $-2/21,-6/35$ | $-1/7,-1/7$ |
| $(0,1)$ | $0$ | $0,0$ | $0,0$ |

For nonzero $u,v$ orthogonal in $C^{-1}$, ordinary commutation holds exactly when both are eigenvectors of $C$. Indeed if $M,N$ commute then $MN^{-1}$ is symmetric. It sends $u$ to $(1+u^Ta)u$ and $v$ to $v/(1+v^Tb)$. The eigenvalues straddle one, forcing ordinary orthogonality. So $uu^T$ and $vv^T$ commute, and $C$ commutes with their difference. It preserves the two lines of opposite eigenvalue. Conversely the eigenvector condition makes the assumed orthogonality ordinary, so all terms commute.

#### Can the same probe recover the direction?

For **every** vector $w$ and symmetric middle matrix $B$, transposition gives $w^TXBYw=w^TYBXw$. Try a directed lag instead. For $B=S$, the difference is exactly $2(Xw)^TJ(Yw)$. Reversing the lag too would hide the effect again. In two dimensions with $J\ne0$, a probe succeeds precisely when the two filtered vectors are independent. If every probe fails, $Y^{-1}X$ preserves every line, so it is scalar by testing a basis and its pairwise sums.

For the last row set $J_{12}=\omega$, $A=-I_2+J$. Every unfiltered reading $w^TR(t)w=e^{-t}\cos(\omega t)\|w\|^2$ loses the sign. Use $w=(1,1)^T$. The two filters halve opposite coordinates. Subtracting the responses with $B=R(t)$ gives

$$-\tfrac32 e^{-t}\sin(\omega t).$$

Sampling at half-turns misses the entire difference. The slopes at zero are $-1-3\omega/4$ and $-1+3\omega/4$, or $-17/8$ and $1/8$ at $\omega=3/2$. With the common term known either slope gives the signed rate. Even if the decay changes to an unknown $\lambda>0$ with $Q=2\lambda I_2$, subtracting the two slopes at the same directed lag cancels the common term $-\lambda$. Their mean recovers it. Changing the decay between measurements would break that inference.

**What could every matched comparison miss?** In four dimensions take $C=I$ and halve the first and second coordinates in the two filters. Any circulation confined to the last two coordinates escapes every such slope difference. Move the second filter to the third coordinate. The old invisible motion becomes detectable, while a different plane disappears. Together the two settings recover every skew entry.

In dimension $d$, keep $C$ and the lag law fixed. For each setting with $X\ne Y$, collect $C^{-1}u,C^{-1}v$. Let their joint span have dimension $r$. Exactly $\binom{d-r}{2}$ independent skew changes escape **all** the matched slope differences. They are precisely the skew matrices annihilating the span. Equal filters give no restriction, even for nonzero updates.

To see this, a skew change $K$ escapes just when $XKY-YKX=0$, since this difference is symmetric. Multiply on both sides by $Y^{-1}$ to get $HK=KH^T$ with $H=Y^{-1}X-I=(vv^T-uu^T)X$. This matrix is similar to the symmetric matrix $X^{1/2}(vv^T-uu^T)X^{1/2}$. Each nonzero eigenvalue is simple. Independent updates give one of each sign, unequal collinear updates give rank one. In a diagonalization $H=P\Lambda P^{-1}$, the skew matrix $P^{-1}KP^{-T}$ therefore has entries only within the zero block. Thus $HK=0$, equivalently $K$ kills the range of $H^T$. For unequal filters that range is $X\,\mathrm{span}(u,v)=C^{-1}\mathrm{span}(u,v)$ by the inverse formula above. The converse follows by substitution.

Consequently $\lceil(d-1)/2\rceil$ freely chosen settings suffice and are necessary for an unrestricted skew part if every matched probe is available. Each adds at most two directions. Pair independent basis directions until at most one remains. This counts filter settings, not individual measurements. For a basis of the orthogonal complement returned as `skew_complement`, form $pq^T-qp^T$ from each distinct pair of basis vectors. This gives every missing direction without searching over rates.

```python
from exact_residuals import geometry

C = [[3, 1], [1, 2]]
for B in (None, C):
    response = geometry.rank_one_order(C, [1, 0], [-1, 2], between=B)
    print(response["directed_witness"], response["matched_witness"])
```

The [calculation](../relative_perspectives/geometry.py) returns both products. A directed witness gives zero-based output and input indices. For a matched witness it tests the diagonal of the difference and then each symmetric off-diagonal sum. These determine the whole quadratic form by expansion. Try `python3 -m exact_residuals timing-jitter --lag-and-chiral --summary` for the slopes. [Tests](../tests/test_clock.py) check the filters separately from lag recovery in Suites 25 and 46.

---

### Theorem I.9 — Unfrozen Cyclotomic Rings, Tropical Tie Creases, Composed Boundary Birth & Confluent Cyclic Fixpoints
**Statement.**
1. Unfreezing modulus $m$ across $b^m - 1 = \prod_{d\mid m} \Phi_d(b)$ splits prime fields ($m = 7, 127$) from composite sub-cycle rings ($m = 6$, $63 = 3^2 \cdot 7$, `999999`), where forward-vs.-backward timing obeys strict non-symmetry (`3` vs. `8` lag ratio on `(7, 10)`).
2. Over the tropical semiring $(\mathbb{Q} \cup \{+\infty\}, \min, +)$ (zero additive inverses), $P_{\mathrm{trop}}(x) = \min_i (c_i + i x)$ achieves its tropical roots strictly at the tie creases $(c_i - c_j)/(j - i)$ where two or more lower-convex-hull monomials tie ($U_{\mathrm{trop}} \ge 1$).
3. Composing two maps $R \circ p$ obeys the exact boundary-birth identity $B_{R\circ p}(E) = \exists_R(B_p(E)) \cup \bigl(\exists_R(\forall_p(E)) \cap \exists_R(\forall_p(K \setminus E))\bigr)$: even when $B_p(E) = \varnothing$, ambiguity is born strictly where $R$ merges an all-$E$ fiber with an all-$E^c$ fiber (`12/256` subsets on a 4-point two-stage witness).
4. Monotone arc-support contraction on any finite product of finite domains converges to the unique greatest fixpoint independently of constraint-evaluation schedule (Knaster–Tarski / Church–Rosser confluence).

**Proof.**
1. Factoring $b^m - 1 = \prod_{d \mid m} \Phi_d(b)$ yields distinct multiplicative sub-orbits on every composite divisor $d \mid m$.
2. The pointwise minimum of affine functions $x \mapsto c_i + i x$ is concave piecewise-linear; breakpoints occur strictly where adjacent facets of the lower convex hull of $\{(i, c_i)\}$ intersect, i.e., $c_i + ix = c_j + jx \iff x = (c_i - c_j)/(j - i)$.
3. A point $z$ lies in $B_{R\circ p}(E)$ iff $(R\circ p)^{-1}(z)$ intersects both $E$ and $E^c$. Partitioning $R^{-1}(z)$ into pure-$E$, pure-$E^c$, and mixed $p$-fibers immediately yields $\exists_R(B_p(E)) \cup (\exists_R(\forall_p(E)) \cap \exists_R(\forall_p(E^c)))$.
4. Each arc-pruning operator $T_c$ is monotone ($D_1 \subseteq D_2 \Rightarrow T_c(D_1) \subseteq T_c(D_2)$) and inflationary-downward ($T_c(D) \subseteq D$) on the finite lattice $\prod_i 2^{X_i}$; by Knaster–Tarski, any fair schedule terminates at the unique greatest common fixpoint. $\blacksquare$

*Failing twin:* Single-pass DAG propagation stops at `216` surviving states on the cyclic Pythagorean+carry+mod system instead of the exact fixpoint `1`. (*Verified:* `trace_unfrozen_modulus_family`, `tropical_minplus_crease_roots`, `audit_composed_ambiguity_birth`, `propagate_nonlinear_fixpoint` — Suite `53`.)

---

<a name="discrete-scenes"></a>

## Part III — Face II: Complete Proofs for Discrete Packing, Mirrors, Horizon Decimation & Dynamic Carries

### Theorem II.1 — Sectioned Hamming Epimorphism, General-$r$ Schreier Multi-Hop Zipper & Integer Carry Winding
**Statement.** For every $r \ge 2$, let $H_r : \mathbb{F}_2^{2^r - 1} \twoheadrightarrow \mathbb{F}_2^r$ have columns `1..2^r - 1` and coset-leader section $e(0) = 0$, $e(s) = \mathbf{1}_{s-1}$ ($s \neq 0$). Then the Schreier 2-cocycle $\kappa_r(s, t) := e(s) \oplus e(t) \oplus e(s \oplus t)$ lies strictly in $\ker H_r$ (with Hamming weight `3` iff $s, t, s \oplus t \neq 0$), and for any multi-hop word chain $h_0, \dots, h_{k-1}$ with syndromes $s_j = H_r h_j$ and running prefix $S_j = \bigoplus_{i \le j} s_i$:
$$e(S_{k-1}) \oplus \bigoplus_{j=0}^{k-1} e(s_j) = \bigoplus_{j=1}^{k-1} \kappa_r(S_{j-1}, s_j) \in \ker H_r.$$

**Proof.** Apply $H_r$ to $\kappa_r(s, t)$: by linearity and $H_r(e(u)) = u$, $H_r(\kappa_r(s, t)) = s \oplus t \oplus (s \oplus t) = 0$, so $\kappa_r(s, t) \in \ker H_r$. When $s, t, s \oplus t$ are distinct nonzero integers in $\{1..2^r - 1\}$, their unit vectors occupy three distinct bits, giving weight `3`. Expanding the right-hand sum telescopes every intermediate $e(S_j)$ ($1 \le j \le k - 2$) in pairs, leaving $e(S_0) \oplus e(S_{k-1}) \oplus \bigoplus_{j=1}^{k-1} e(s_j) = e(S_{k-1}) \oplus \bigoplus_{j=0}^{k-1} e(s_j)$. $\blacksquare$

*Failing twin:* Mixing coset leaders with a codeword word $c_R = \delta \oplus e(s_R)$ instead of $e(s_R)$ produces nonzero syndrome $s_S \oplus s_D \neq 0$. (*Verified:* `schreier_cocycle_r`, `schreier_multihop_zipper`, `integer_hamming_carry_cocycle` — Suites `05, 06`.)

---

### Theorem II.2 — Universal Rational Hamming Gram Inverse, $S_7$ `30 / 172 / 840` Dichotomy & Zero-Sum Pin Pressure
**Statement.**
1. Over $\mathbb{Q}$, the $r \times (2^r - 1)$ binary check matrix $H_r$ ($r \ge 2$) satisfies $H_r H_r^T = 2^{r-2}(I_r + J_r)$ with exact inverse
   $$(H_r H_r^T)^{-1} = 2^{-(r-1)}\Bigl(2 I_r - \frac{2}{r + 1} J_r\Bigr) \qquad \Bigl(r = 3:\;\; \frac{1}{8}(4 I_3 - J_3)\Bigr),$$
   yielding orthogonal exact rational projectors $Q_r = H_r^T (H_r H_r^T)^{-1} H_r$ (rank $r$) and $P_r = I - Q_r$ (rank $2^r - 1 - r$).
2. Under all `5,040` column permutations $S_7$, `[7,4,3]` yields exactly `30 = 5040 / 168` distinct $\mathbb{F}_2$ Fano kernels (whose pairwise intersection lattice closes at depth `2` to `172` subspaces) versus exactly `840 = 5040 / 6` distinct rational projectors $Q_3$ over $\mathbb{Q}$.
3. On any vector $z \in \mathbb{Q}^n$, the zero-sum pressure $p_i := n z_i - \sum_{k=1}^n z_k$ satisfies $\sum p_i = 0$ and recovers $z$ from any single pin $i_0$ via $z_j = z_{i_0} + (p_j - p_{i_0})/n$.

**Proof.**
1. Every row of $H_r$ has $2^{r-1}$ ones and every pair of distinct rows shares $2^{r-2}$ ones, so $H_r H_r^T = 2^{r-2}(I_r + J_r)$. Multiplying $(I_r + J_r)(I_r - \frac{1}{r+1} J_r) = I_r + (1 - \frac{1}{r+1} - \frac{r}{r+1}) J_r = I_r$ gives the exact inverse.
2. Over $\mathbb{F}_2$, the stabilizer of $\ker H_3$ in $S_7$ is $\mathrm{GL}(3, 2)$ of order `168`, giving $5040 / 168 = 30$ kernels. Over $\mathbb{Q}$, permuting columns preserves $Q_3$ iff it permutes the three rows of $H_3$ ($S_3$, order `6`), giving $5040 / 6 = 840$ distinct rational projectors.
3. Subtracting $p_{i_0} = n z_{i_0} - \sum z_k$ from $p_j = n z_j - \sum z_k$ cancels $\sum z_k$ identically, leaving $p_j - p_{i_0} = n(z_j - z_{i_0})$. $\blacksquare$

*Failing twin:* Dropping the pin $z_{i_0}$ leaves the uniform common-mode shift $z \mapsto z + c\mathbf{1}$ unrecoverable from $p$ alone. (*Verified:* `rational_hamming_r_split`, `enumerate_s7_f2_vs_q_dichotomy` — Suites `07, 08`.)

---

### Theorem II.3 — Four-Way 256-State Byte Isomorphism, Klein-4 Symmetries & Loop-Free $\mathrm{GF}(8)$ Popcount
**Statement.** Every byte $z \in \{0..255\}$ maps bijectively across four lossless representations: (a) `(sheet, basin4, syn3) = (z >> 7, (z >> 3) & 0xF, z & 7)`, (b) `[8,4,4]` codeword + coset leader, (c) 3rd-order Reed–Muller `RM(3,3)` algebraic normal form via 3-round XOR Möbius transform, and (d) `(bank, syn, ker_idx)` aperture. The Klein-4 involutions $V(z) = z \oplus \texttt{0x80}$, $C(z) = z \oplus \texttt{0xFF}$, $R(z) = z \oplus \texttt{0x7F}$ (together with arithmetic $N(z) = (-z) \bmod 256$) strictly separate omitted-sheet ties, full complement, and 7-bit mirror reflection. On any 7-bit word $w$, the three masked popcounts $\mathrm{wt}(w \mathbin{\&} M_k) \bmod 2$ compute $\mathrm{syn}_7(w)$ loop-free.

**Proof.** Each of the four encodings partitions `{0..255}` into $2^8$ distinct coordinates with explicit inverse formulas (`recompose_byte_aperture`, `b256_decode`, self-inverse 3-round XOR Möbius transform). Since $\texttt{0x80} \oplus \texttt{0xFF} = \texttt{0x7F}$, $\{I, V, C, R\} \cong \mathbb{Z}_2 \times \mathbb{Z}_2$. Each syndrome bit $k \in \{0,1,2\}$ is literally the mod-2 inner product of $w$ with row $k$ of $H_3$, i.e. $\mathrm{popcount}(w \mathbin{\&} M_k) \bmod 2$. $\blacksquare$

*Failing twin:* Conflating $V = \oplus \texttt{0x80}$ with $C = \oplus \texttt{0xFF}$ collapses sheet parity into full complement and breaks Klein-4 orbit separation. (*Verified:* `Automaton256Sitter`, `rm33_anf_mobius`, `klein4_vcrn_sheets`, `rx_read7_popcount_loopfree` — Suites `09, 11`.)

---

### Theorem II.4 — `10`-Class Adjacent-XOR Reachability, `[8,4,4]` All-8-Puncture Law, `30`-Fano `172`-Kernel Closure & `64` Discriminators
**Statement.**
1. Under cyclic adjacent-XOR $M(w)_i = w_i \oplus w_{(i+1)\bmod 7}$ on $\mathbb{F}_2^7$, $\mathrm{im}(M)$ (`64` even-weight words) splits directly as $S \oplus Q$ ($8 \times 8$) and partitions into `10` exact $M$-reachability classes: `1` zero platform, `1` $S$-class (`7`), `1` $Q$-class (`7`), and `7` mixed bijections $P_c : S\setminus\{0\} \to Q\setminus\{0\}$ closing `42` ordered differences and `210` directed triangles with zero component XOR marginals.
2. For all `256` bytes $w$ with parity $p(w) = \mathrm{wt}(w) \bmod 2$ and 3-bit moment $m(w) = \bigoplus_{j : w_j = 1} j$, puncturing at any seat $q \in \{0..7\}$ via $\mathrm{punc}(w, q)_{a-1} := w_{q \oplus a}$ ($a = 1..7$) obeys identically across all `2,048` `(w, q)` pairs:
   $$\mathrm{syn}_7\bigl(\mathrm{punc}(w, q)\bigr) = m(w) \oplus \bigl(q \cdot p(w)\bigr).$$
3. Closing all `30` distinct `[7,4,3]` Fano kernels under pairwise intersection yields exactly `172` subspaces (`dim 7: 1, 4: 30, 3: 105, 2: 35, 1: 1`, maximum depth `2`), bottom common mode $\{0000000, 1111111\}$, and exactly `64` odd-weight linear discriminators (`wt 1: 7, 3: 35, 5: 21, 7: 1`) separating the common mode.

**Proof.**
1. Write $R$ for left rotation, so here $M=I+R^{-1}$. Over the binary field, $x^7+1$ splits as $(x+1)(x^3+x+1)(x^3+x^2+1)$. On the two cubic components of the even subspace, $M$ multiplies by a field element other than zero or one, hence cycles the seven nonzero entries. Each mixed orbit therefore pairs every nonzero $s$ with one nonzero $q$. Choose one mixed orbit as reference. The seven pairings are its postcompositions by the seven powers of $M$ on $Q$. **Include the zero map** to close under pointwise XOR. Two distinct powers sum to another nonzero multiplier. The 42 ordered differences thus remain pairings and the 210 directed triangles close because each term occurs twice.
2. Substituting $j = q \oplus a$ ($j \neq q \Rightarrow a = q \oplus j$) into $\bigoplus_{a=1}^7 a \cdot w_{q \oplus a}$ gives $\bigoplus_{j=0}^7 (q \oplus j) w_j = q \cdot p(w) \oplus m(w)$ since the $j = q$ term vanishes ($q \oplus q = 0$).
3. Pairwise intersections of the `30` Fano kernels yield `105` `dim-3`, `35` `dim-2` (covered 6-to-1 by `210` pairs), and `1` `dim-1` line $\langle\mathbf{1}\rangle$; all deeper intersections land within these `172` subspaces. A linear functional $v \cdot x \pmod 2$ separates $\mathbf{0}$ from $\mathbf{1}$ iff $\mathrm{wt}(v)$ is odd ($\binom{7}{1}+\binom{7}{3}+\binom{7}{5}+\binom{7}{7} = 64$). $\blacksquare$

*Failing twin:* Order-insertion puncturing fails on all `7` nonzero pins (`q != 0`); even-weight linear functionals separate `{0000000, 1111111}` on `0/64` attempts. (*Verified:* `m_reachability_10class_pairing_cocycle`, `hamming8_all_punctures_audit`, `fano_30_extension_closure_172_and_64` — Suite `57`.)

---

### Theorem II.5 — Symplectic `[7,4,3]` Intertwiner ($CC^2 = -I_{128}$) & Pin-Seat `[8,4,4]` Preservation
**Statement.** Over the `128`-dimensional state space $\mathbb{C}^{128}$ indexed by $\mathbb{F}_2^7$, the symplectic CSS intertwiner $C$ pairing `[7,4,3]` $X$-stabilizers with conjugate $Z$-stabilizers satisfies $C^2 = -I_{128}$, while XOR-addressed extension/puncturing `pin ^ addr` keeps the `16`-word `[8,4,4]` codeword set invariant across all `8` pin seats.

**Proof.** Define $C : \mathbb{C}^{128} \to \mathbb{C}^{128}$ componentwise by $C(v)_w := (-1)^{\mathrm{wt}(w)}\, \overline{v_{w \oplus \texttt{0x7F}}}$. Applying $C$ twice yields
$$C(C(v))_w = (-1)^{\mathrm{wt}(w)} \overline{C(v)_{w \oplus \texttt{0x7F}}} = (-1)^{\mathrm{wt}(w) + \mathrm{wt}(w \oplus \texttt{0x7F})} v_w = (-1)^7 v_w = -v_w$$
because $\mathrm{wt}(w) + \mathrm{wt}(w \oplus \texttt{0x7F}) = 7$ (odd) for every $w \in \mathbb{F}_2^7$, giving $C^2 = -I_{128}$. Extending to $\mathbb{F}_2^8$, $\mathrm{wt}(w) + \mathrm{wt}(w \oplus \texttt{0xFF}) = 8$ (even), so weight-parity squares to $+I_{256}$; replacing $(-1)^{\mathrm{wt}(w)}$ with the pinned-seat sign $(-1)^{(w \gg \mathrm{pin}) \mathbin{\&} 1}$ restores $w_{\mathrm{pin}} + (1 - w_{\mathrm{pin}}) = 1$ (odd), giving $C_{\mathrm{pin}}^2 = -I_{256}$ for all `8` pins while affine shifts $j \mapsto j \oplus \mathrm{pin}$ preserve the `16` RM(1,3) codewords. $\blacksquare$

*Failing twin:* Dropping the parity sign produces $+I_{128}$ instead of $-I_{128}$; shifting higher bits on puncture breaks invariance at `pin = 1..7`. (*Verified:* `higgs_yukawa_css_intertwiner_check`, `extend_hamming8_at`, `puncture_hamming8_at` — Suites `09, 10`.)

---

### Theorem II.6 — Maschke–Schur `4,096 -> 1` Uniqueness of Equivariant Section $q_{\mathrm{sec}}$ & Extended Golay `[24,12,8]` Lift
**Statement.**
1. Which seven positions are we checking? The numbered columns of II.1 give zero on `0x07` and five on its rotation `0x0E`. No operation on that syndrome alone can predict the rotated syndrome. Here use $H_{\rm cyc}$ with columns $(3,6,7,5,1,2,4)$ from the low bit. Of $16^3=4096$ linear sections, just one commutes with left rotation $R$, equivalently with $I+R$ and its induced action on syndromes. The representatives in syndrome order are `00 72 65 17 4B 39 2E 5C` in hexadecimal.
2. Gluing two even `[8,4,4]` codewords $(a, b)$ and a reversed-generator dual word $x$ via chiral Turyn map $(a \oplus x,\; b \oplus x,\; a \oplus b \oplus x)$ lifts `256` states ($d_{\min} = 4$) to the `4,096`-codeword self-dual Extended Golay `[24,12,8]` code ($d_{\min} = 8$), correcting all `2,325` error patterns of weight $\le 3$ and explicitly flagging all `1,771` weight-4 ties as sextet seams.

**Proof.**
1. Identify words with binary polynomials modulo $x^7+1$, with $R$ multiplication by $x$. The columns give the four independent kernel words $x^i(1+x+x^3)$ for $0\le i<4$. Write $D=I+R+R^2+R^4$. Multiplication by $I+R+R^3$ gives $I+R^7=0$. Thus $D$ kills the kernel. Also $D-I=R(I+R+R^3)$, so $Dw$ has the syndrome of $w$. Any equivariant section must give a word killed by $I+R+R^3$, since this polynomial kills the quotient. On every such word $D$ acts as the identity. Hence every section meeting both requirements returns precisely $Dw$. The cyclic columns of II.4 differ by a change of syndrome basis. On basis inputs $1,2,4$ there, send the labels to $3,6,7$ respectively to obtain the columns here.
2. XOR all three blocks to recover $x$, then recover $a,b$ separately. The two length-eight codes use the two reciprocal cubics above with overall parity appended. Their common words are zero and all ones, since divisibility by both cubics leaves just the constant-bit words. The generators $(a,0,a),(0,b,b),(x,x,x)$ have weights divisible by four and are mutually orthogonal modulo two by self-duality of each short code and cancellation across repeated blocks. Thus every weight is divisible by four and dimension twelve gives self-duality. Outside the common words, $x$ makes all three blocks nonzero and even, giving at least six places and hence at least eight. Otherwise each block lies in the first code, and a lone nonzero block must equal $x$, of weight eight. Weight eight occurs with $b=x=0$ and $a$ of weight four. The 2325 errors of weight at most three have different syndromes. No weight-four pattern shares one of these. Two distinct weight-four patterns in the same coset must be disjoint, so at most six fit. Since $\binom{24}{4}=6(4096-2325)$ every remaining coset has exactly six. $\blacksquare$

*Failing twin:* Gluing identical (non-reversed) `[8,4,4]` generators fails to reach $d_{\min} = 8$; minimum-weight coset leaders leave `21` Fano additive defects. (*Verified:* `theorem_4096_I_linear_sections_and_schur_q_sec`, `turyn_triadic_golay_4096`, `golay24_decode` — Suites `31, 36`.)

---

### Theorem II.7 — Exact `1.000x` `[8,4,4]` `EpochInverse` Stream Journal with $O(1)$ Two-Byte Random Access
**Statement.** Given any byte stream $b_0, \dots, b_{n-1} \in \{0..255\}$ and initial state $S_0 = 0$, encode $Y_t := S_t \oplus b_t$ and update $S_{t+1} := 0$ if $\mathrm{syn}_4(Y_t) = 0$, else $S_{t+1} := Y_t$. Then the output has exact length $n$ (`1.000x`, zero framing overhead), and any arbitrary byte $b_t$ is recovered in $O(1)$ from just two consecutive bytes $(Y_{t-1}, Y_t)$ via:
$$b_t = Y_t \oplus \mathbf{1}\bigl[\mathrm{syn}_4(Y_{t-1}) \neq 0\bigr]\, Y_{t-1} \qquad (Y_{-1} := 0).$$

**Proof.** By the recurrence, $S_t$ depends solely on $Y_{t-1}$: it equals `0` whenever $\mathrm{syn}_4(Y_{t-1}) = 0$ (or $t = 0$) and equals $Y_{t-1}$ otherwise. XORing $S_t$ into $Y_t = S_t \oplus b_t$ cancels $S_t$ identically, returning $b_t$ without reading bytes `0..t-2`. $\blacksquare$

**Which byte could you leave out?** At a fixed noninitial position keep $Y_t$ and vary the preceding byte. The 16 closing values all give offset zero and the 240 others give distinct nonzero offsets. Thus exactly 241 answers remain, all attainable by sequential inversion. For example the predecessor `0xFF` resets, so $b_t=Y_t$. Ignoring that reset during decoding complements the answer. Removing it from **both** encoder and decoder still permits local inversion by consecutive XOR, but now all 256 offsets occur. Compare the [journal in Kernels](https://github.com/TheCosmicPattern/kernels/blob/9f66f6acd23ca053dab84b5d0339822df40a556b/docs/epoch_stream.md) and `epoch_inverse_844_random_access` in Suite 43.

---

### Theorem II.8 — Integer-Trial Heap Calculus, Odd/Even Unit Splits, Universal Threshold Block $\Phi_m$ & All-Way Crossing Parity
**Statement.**
1. In $\sum_i c_i x+c_0=T$ take the least common multiple $d$ of the denominators of the rational $c_i$. Put $N=\sum_i(dc_i)$. If $N\ne0$ then $x=d(T-c_0)/N$. If $N=0$ all $x$ work for $T=c_0$ and none otherwise. For an odd $n=spq\ge3$ with $1\le p<q$ put $m=(p+q)/2$. Then $2/n=1/(spm)+1/(sqm)$.
2. The universal threshold array $\Phi_m(d)(h) := \lfloor (d + h)/m \rfloor$ ($h \in \{0..m-1\}$) satisfies Hermite sum $\sum_h \Phi_m(d)(h) = d$, winding $\Phi_m(d + m) = \Phi_m(d) + 1$, exact apposition $\Phi_m(-d)(m-1-h) = -\Phi_m(d)(h)$, and Helly-2 interval preimages $\bigcap_k [m_k q_k - h_k,\, m_k(q_k+1) - h_k - 1]$ certified by at most `2` readings.
3. In eight binary triples a nonzero shift $h$ partitions the positions into four pairs. Write $e_h(U)$ for internal pairs and $c_h(U)$ for crossing pairs. Then $e_h(U)+e_h(U^c)+c_h(U)=4$ and $e_h(U)-e_h(U^c)=|U|-4$. Every odd set crosses in all seven directions. Of the 70 four-sets, 14 are planes with zero crossings in three directions each. The other 56 have no such direction. Indeed invariance under a nonzero shift makes a four-set the union of two parallel pairs, exactly a plane containing that direction.

**Proof.**
1. Linearity gives $\sum c_i (x_{\mathrm{trial}} s) = s \sum c_i x_{\mathrm{trial}} = T - c_0$. For $2/n$, $\frac{1}{spm} + \frac{1}{sqm} = \frac{p+q}{spqm} = \frac{2m}{n m} = \frac{2}{n}$.
2. Write $d = qm + r$ ($0 \le r < m$): $\Phi_m(d)(h)$ equals $q$ on $m - r$ offsets and $q + 1$ on $r$ offsets, summing to $qm + r = d$; 1D Helly's theorem guarantees any intersection of closed intervals equals $[\max \ell_k, \min u_k]$.
3. Each $h \neq 0$ partitions $\mathbb{F}_2^3$ into `4` disjoint pairs $\{x, x \oplus h\}$: summing $\lvert U \rvert = 2 e_h(U) + c_h(U)$ and $\lvert U^c \rvert = 2 e_h(U^c) + c_h(U)$ immediately yields $e_h(U) + e_h(U^c) + c_h(U) = 4$, $e_h(U) - e_h(U^c) = \lvert U \rvert - 4$, and $c_h(U) \equiv \lvert U \rvert \pmod 2$. $\blacksquare$

*Failing twin:* Dropping a jump offset in $\Phi_m$ creates an exact kernel-pair collision; even subsets admit zero-crossing directions ($c_h = 0$). (*Verified:* `egyptian_aha_inline`, `universal_offset_block_10ops`, `intersect_carry_intervals`, `allway_fano_profile_8bit` — Suites `47, 48`.)

---

### Theorem II.9 — Quotient-Remainder Apposition, Non-Commuting `+2` Complement Step & Slice Co-Annihilation
**Statement.**
1. Pairing forward quantity $a = dx + h$ with apposed counter-quantity $a_{\mathrm{app}} = (m - d)x + (m - 1 - h)$ ($0 \le h < m$) yields quotients $V = \lfloor a/m \rfloor$, $V_{\mathrm{app}} = \lfloor a_{\mathrm{app}}/m \rfloor$ and remainders $r_{\mathrm{left}} = a \bmod m$, $r_{\mathrm{app}} = a_{\mathrm{app}} \bmod m$ conserving identically $V + V_{\mathrm{app}} = x$ and $r_{\mathrm{left}} + r_{\mathrm{app}} = m - 1$.
2. Over $w$-bit integers ($M = 2^w$, $w \ge 2$), 1's-complement $\mathrm{Not}(x) = 2^w - 1 - x$ and 2's-complement $\mathrm{Neg}(x) = (2^w - x) \bmod 2^w$ fail to commute by exact constant `+2`:
   $$\mathrm{Neg}(\mathrm{Not}(x)) - \mathrm{Not}(\mathrm{Neg}(x)) \equiv +2 \pmod{2^w}.$$
3. Bitwise asymmetric difference splits $X - W = (X \mathbin{\&} \neg W) - (W \mathbin{\&} \neg X)$, and across dyadic slice $s \ge 1$ interior cut reversals cancel pairwise leaving total $\sum_{k=0}^s (s - k)\binom{s}{k} = s \cdot 2^{s-1}$.

**Proof.**
1. Observe $a + a_{\mathrm{app}} = m x + (m - 1) = m(V + V_{\mathrm{app}}) + (r_{\mathrm{left}} + r_{\mathrm{app}})$. Since $0 \le r_{\mathrm{left}} + r_{\mathrm{app}} \le 2m - 2$ and $r_{\mathrm{left}} + r_{\mathrm{app}} \equiv m - 1 \pmod m$, uniqueness forces $r_{\mathrm{left}} + r_{\mathrm{app}} = m - 1$ and $V + V_{\mathrm{app}} = x$.
2. Compute $\mathrm{Neg}(\mathrm{Not}(x)) \equiv -( -1 - x) = x + 1$ and $\mathrm{Not}(\mathrm{Neg}(x)) \equiv -1 - (-x) = x - 1$; subtracting yields $(x + 1) - (x - 1) \equiv +2 \pmod{2^w}$.
3. At each bit position, $(x_i - w_i) = x_i(1 - w_i) - w_i(1 - x_i)$; differentiating $(1 + t)^s$ at $t = 1$ gives $\sum k\binom{s}{k} = s \cdot 2^{s-1}$. $\blacksquare$

*Failing twin:* Assuming 1's- and 2's-complement commute loses the `+2` motion step. (*Verified:* `appose_remainders_and_not_transmutation` — Suite `49`.)

---

### Theorem II.10 — Three-Modulus Reciprocity, Remainder-Only Carry Coboundary, Ternary `[4,2,3]` & Mixed-Radix `CRT(8, 9) = 72`
**Statement.**
1. For any integer $z$ and moduli $W > M > 0$ ($\mu := W - M$) with Euclidean divisions $z = q_m(z) m + r_m(z)$:
   $$M r_W(z) - W r_M(z) + \mu z = M W \bigl(q_M(z) - q_W(z)\bigr).$$
   Taking the additive coboundary $\delta f(x, y) := f(x + y) - f(x) - f(y)$ cancels $\mu z$ identically, yielding relative carries from remainders alone:
   $$\frac{M\,\delta r_W(x, y) - W\,\delta r_M(x, y)}{M W} = \kappa_M(x, y) - \kappa_W(x, y) \in \{-1, 0, +1\}.$$
2. The ternary `[4,2,3]` tetracode ($H_3 = \begin{pmatrix}1&0&1&1\\0&1&1&2\end{pmatrix} \pmod 3$, `9` syndromes, $d_{\min} = 3$) recovers any single trit erasure uniquely; crossing binary `[7,4,3]` with ternary `[4,2,3]` produces the `10,368`-state (`144` codewords $\times$ `72` zero-slack cosets: `1 + 7 + 8 + 56`) product code indexed by ONE scalar syndrome $s_{72} = (9 s_2 + 64 s_3) \bmod 72$, correcting simultaneous 1-bit + 1-trit faults in a single lookup.
3. For an odd prime $p\ne3$ dividing $2^L-3^k$, let $\chi_a(p)$ be zero for a quadratic residue $a$ and one for a nonresidue. Then $L\chi_2(p)+k\chi_3(p)\equiv0\pmod2$. For $k>0$ the excluded prime cannot divide the difference. An integer $\mu\ge2$ is prime exactly when it has one divisor greater than one.

**Proof.**
1. Substitute $r_W = z - W q_W$ and $r_M = z - M q_M$ into $M r_W - W r_M + (W - M)z = M W(q_M - q_W)$. Applying $\delta$ kills the linear term $\mu z$ and turns $\delta q_m$ into $\kappa_m \in \{0, 1\}$.
2. The 4 columns of $H_3$ are pairwise non-proportional in $\mathbb{F}_3^2 \setminus \{0\}$, so all `8` weight-1 vectors have distinct nonzero syndromes (`1 + 8 = 9`). Since $\gcd(8, 9) = 1$ with $9 \equiv 1 \pmod 8$, $9 \equiv 0 \pmod 9$, $64 \equiv 0 \pmod 8$, $64 \equiv 1 \pmod 9$, the Chinese Remainder Theorem bijects $(s_2, s_3) \leftrightarrow s_{72}$ with $(1+7)(1+8) = 72$ zero-slack cosets.
3. $2^L \equiv 3^k \pmod p \Rightarrow (2/p)^L (3/p)^k = +1 \iff L\chi_2(p) + k\chi_3(p) \equiv 0 \pmod 2$. $\blacksquare$

*Failing twin:* Two simultaneous bit flips in $\mathbb{F}_2^7$ exceed weight-`(1,1)` coset capacity; composite $\mu$ violates the prime one-null aperture. (*Verified:* `seked_rwy_three_modulus_reciprocity`, `ternary_tetracode_423_decompose`, `mod24_fano_prime_and_one_null_audit`, `seked_carry_coboundary_and_crt72_code` — Suites `56, 59`.)

---

### Theorem II.11 — Purified Galois Horizon Bit Decimation ($C_1 \leftrightarrow C_3$), Distinct Signed Zero (`+0 != -0`) & Unbounded Scope
**Statement.**
1. On cyclic `[7,4,3]` ($\mathcal{C}_{g_1}$ generated by $x^3 + x + 1$), Frobenius strides $d \in C_1 = \{1, 2, 4\}$ map $\mathcal{C}_{g_1}$ onto itself, whereas cross-coset decimation $i \mapsto d \cdot i \pmod 7$ with $d \in C_3 = \{3, 5, 6\}$ (uniquely realized by $10 \equiv 3 \pmod 7$ among the decimal wall primes $\{3, 7, 11, 13, 37\}$) maps $\mathcal{C}_{g_1}$ bijectively onto the conjugate code $\mathcal{C}_{g_2}$ ($x^3 + x^2 + 1$), whose exact intersection is $\mathcal{C}_{g_1} \cap \mathcal{C}_{g_2} = \{+0\ (\texttt{0x00}),\; -0\ (\texttt{0x7F})\}$.
2. Under $n$-bit cyclic end-around carry `rx_eac_n(a, b, n)`, empty absence `+0` (`0`) and full-inversion zero `-0` (`2^n - 1`) stay strictly distinct across all $2^{2n}$ pairs (`16,384` at $n = 7$): `x + ~x == -0`, `-0 + -0 == -0`, `+0 + +0 == +0`.
3. Across all `2,048` `(word8, horizon)` pairs, deletion (`[7,4,3]`) and contraction (`[7,3,4]`) at seat `h` satisfy $\mathrm{del}_7(w, h) \oplus \mathrm{con}_7(w, h) = b_h \cdot \texttt{0x7F}$.
4. On the ten positions numbered 1 to 10 the pattern $\{1,4,8\}$ has syndrome 13. In the full fifteen positions one could flip bit 13. Here the shortest allowed alternatives are $\{5,8\},\{4,9\},\{7,10\}$. They all require two flips. A bound of one fault excludes this reading.

**Proof.**
1. The substitution $x\mapsto x^d$ preserves or exchanges the **ideals**, even when it changes the displayed generator. For a root $\alpha$ of $g_1$, the conjugates are the powers with exponents $1,2,4$. Multiplication of the exponents by $d$ either preserves this orbit or exchanges it with $3,5,6$. A word in both ideals is divisible by $g_1g_2=1+x+\cdots+x^6$, leaving only `0x00` and `0x7F`. Of the five stated decimal factors only seven puts ten outside the subgroup generated by two.
2. In ones'-complement addition $s = a + b$, carry-out occurs iff $a + b \ge 2^n$; for $b = (2^n - 1) - a$, $a + b = 2^n - 1 < 2^n$ (zero carry), leaving `-0 = 2^n - 1`; for `-0 + -0 = 2^{n+1} - 2`, wrap-around adds `1`, leaving `2^n - 1 = -0`.
3. Deleting seat `h` reads $w_{h \oplus a}$ directly; contracting XORs $b_h$ into every remaining seat, so their bitwise XOR equals `0x7F` iff $b_h = 1$.
4. Bit positions `1, 4, 8` XOR to `1 ^ 4 ^ 8 = 13`; in an unbounded Hamming check, syndrome `13` addresses bit index `12` ($2^{12} = 4096$), outside the 10-bit window `[0..9]`. $\blacksquare$

*Failing twin:* Wall primes $\{3, 11, 13, 37\}$ stay trapped inside $\langle 2 \rangle$; merging `+0 == -0` erases the horizon bit $b_h$. (*Verified:* `rx_eac_n`, `diamorph_horizon_hinge`, `purify_galois_closure_with_horizon_decimation` — Suite `61`.)

---

### Theorem II.12 — Modular Null-to-Output Connecting Lift (`35` Unordered `4 + 4` Partitions, Index `2`)
**Statement.** On the 8-seat / 28-contact ($K_8$ edges) / 56-section / 105-perfect-matching incidence system with zero-sum vertex space $A_{7,\mathbb{Z}} = \{a \in \mathbb{Z}^8 : \sum a_v = 0\}$, contact incidence $(R a)_{uv} = a_u + a_v$, and matching matrix $M$:
1. $R^T R = 6 I_8 + J_8$ acts as multiplication by `6` on $A_{7,\mathbb{Q}}$, and $R(A_{7,\mathbb{Z}})$ has index `2` inside $K_{\mathbb{Z}} = \ker_{\mathbb{Z}}(M^T)$ (Smith invariant factors $1^6, 2^1$).
2. Reducing modulo `2`, the 1-dimensional reader null $\langle (1,1,1,1,1,1,1,1) \rangle$ lifts integrally through **every one of the `35` unordered `4 + 4` balanced partitions** $Q \sqcup Q^c = \{0..7\}$ ($\lvert Q \rvert = 4$) to the signed contact vector $q_Q = \frac{1}{2} R(a_Q) \in K_{\mathbb{Z}} \setminus R(A_{7,\mathbb{Z}})$ (where $a_Q = +1$ on $Q$, $-1$ on $Q^c$) with $2 q_Q \in R(A_{7,\mathbb{Z}})$, realizing an exact index-2 connecting homomorphism onto $\mathbb{Z}/2\mathbb{Z}$.

**Proof.** Each vertex has degree seven and each distinct pair shares one edge, so $R^TR=6I+J$. This makes $R$ injective. To see the whole integer kernel, take any edge array $y$ with every matching sum zero. Exchange partners on four distinct vertices, leaving the remaining pairs fixed. The three opposite-edge sums agree. Hence $y_{ij}-y_{ik}$ is independent of $i$ outside $j,k$. Equivalently, $a_i=(y_{ij}+y_{ik}-y_{jk})/2$ is independent of the other two vertices (change one at a time). Then $y_{ij}=a_i+a_j$ and a matching sum gives $\sum a_i=0$. All $a_i$ are integers or all are half-integers with odd numerator. Every balanced split realizes the latter case with $a_i=\pm1/2$. Its edge vector vanishes across the cut and equals $\pm1$ within the two parts. Two such lifts differ by the image of an integral zero-sum vector. Thus there are exactly two cosets. Reversing the split reverses the lift while preserving its class. $\blacksquare$

*Failing twin:* Lifting an even-entry integer vector ($a \in 2\mathbb{Z}^8$) divides trivially into $R(A_{7,\mathbb{Z}})$, collapsing to `0` in the quotient. (*Verified:* `verify_modular_null_to_output_lift` — Suite `62`.)

---

### Theorem II.13 — Zero-Constant Mirror Step, Dynamic Signed-Zero Binary-Weight Swap, Bound-Free $s_2(3m)$/$s_2(9m)$ & No Midpoint Bias
**Statement.**
1. **Zero-Constant Mirror Step & Dual Carry:** From two's-complement negation $\neg x = -1 - x$ alone, every odd $x \in \mathbb{Z}$ obeys $(3x + 1)/2 = x - \lfloor (\neg x)/2 \rfloor$, and dual complement carry $Z_L \ge 0$ satisfies $W_L(\neg x_L) = M_L(\neg x_0) - Z_L$ and $Z_L - C_L = W_L - M_L$.
2. **Dynamic Signed-Zero Binary-Weight Swap:** For any odd $y$ with $y + 1 = 2^a o$ ($o$ odd), $N = 3^a o$, $e = v_2(N - 1)$, $y' = (N - 1)/2^e = 2^{a'} o' - 1$, positive horizon ($o > 0$, $\dots 0000_2$) obeys $s_2(3^a o) = s_2(o') + a'$ (odd run $a'$ drains binary weight), whereas negative horizon ($o < 0$, $\dots 1111_2$) obeys exact disjoint bit-concatenation $3^a \lvert o \rvert = (\lvert o' \rvert \ll (e + a')) \mathbin{|} (2^e - 1)$, forcing $s_2(3^a \lvert o \rvert) = s_2(\lvert o' \rvert) + e$ (even run $e$ drains binary weight).
3. **Bound-Free Carry Laws ($s_2(3m)$ & $s_2(9m)$):** Decomposing **any** integer $m \ge 1$ into maximal contiguous `1`-runs $2^p(2^r - 1)$:
   $$s_2(3m) - s_2(m) \le \mathrm{iso}_1(m), \qquad s_2(9m) - s_2(m) \le \mathrm{iso}_1(m) + 2\,\mathrm{runs}_{=2}(m) + 3\,\mathrm{runs}_{=3}(m),$$
   with $r \ge 2$ neutral on $\times 3$, $r \ge 4$ neutral on $\times 9$, and $r = 3$ the unique 2-step peak (`+3`).
4. **Recursive 3-Adic Amplification & No Forced Midpoint Symmetrization (Safeguard #17):** Whenever $a_r > v_3(2^{e_r} - 1)$, $e_r$ amplifies the 3-adic modulus $3^{a_{r+1}} \to 3^{A_{r+1}}$ with exact integral preimage lift $o = ((o' \ll (e + a')) - (2^e - 1))/3^a$. Along any shift $y = x + c$ of $3x + q$, the even/odd offset product $\varepsilon_{\mathrm{even}}\varepsilon_{\mathrm{odd}} = c(q - c)/4$ vanishes **only** at $c \in \{0, q\}$; perturbing odd core $o'$ by $\pm 2$ flips the next even-run regime on `100%` of blocks (`192/192`), and $63 = 2^6 \cdot 1 - 1$ cannot be cleaved independently across prime factors.

**Proof.**
1. Write odd $x = 2k + 1$: $\neg x = -2k - 2$, so $x - \lfloor \neg x / 2 \rfloor = (2k+1) - (-k-1) = 3k + 2 = (3x + 1)/2$.
2. For $o > 0$: since $y' + 1 = 2^{a'} o'$ clears exactly $a'$ trailing ones of $y'$, $s_2(y') = s_2(o') + a' - 1$; because $N = 3^a o = 2^e y' + 1$ adds `1` in bit `0` disjoint from $2^e y'$, $s_2(3^a o) = s_2(y') + 1 = s_2(o') + a'$. For $o < 0$: $\lvert y' \rvert = 2^{a'} \lvert o' \rvert + 1$ gives $3^a \lvert o \rvert = 2^e(2^{a'} \lvert o' \rvert + 1) - 1 = (\lvert o' \rvert \ll (e + a')) + (2^e - 1)$ with disjoint bit supports, forcing $s_2(3^a \lvert o \rvert) = s_2(\lvert o' \rvert) + e$ identically.
3. Subadditivity $s_2(u + v) \le s_2(u) + s_2(v)$ reduces $m = \sum_j 2^{p_j}(2^{r_j} - 1)$ to individual runs: $3(1) = 11_2$ (`+1`); for $r \ge 2$, $3(2^r - 1) = 2^{r+1} + (2^r - 4) + 1$ has binary weight $1 + (r - 2) + 1 = r$ (`+0`); for $r \ge 4$, $9(2^r - 1) = 2^{r+3} + (2^r - 16) + 7$ has weight $1 + (r - 4) + 3 = r$ (`+0`); at $r = 2$, $9(3) = 27 = 11011_2$ (`+2`); at $r = 3$, $9(7) = 63 = 111111_2$ (`+3`).
4. Under $y = x + c$, $y/2 = x/2 + c/2$ and $(3y + q - 3c)/2$ shifts odd step by $(q - c)/2$, giving product $c(q - c)/4$ vanishing solely at $c \in \{0, q\}$. Shifting $o' \mapsto o' \pm 2$ shifts $3^{a'} o'$ by $\pm 2 \cdot 3^{a'} \equiv 2 \pmod 4$, flipping $v_2(N - 1) = 1$ vs. $\ge 2$ on `100%` of blocks. $\blacksquare$

*Failing twin:* On $3x + q$ ($q \in \{5, 7, 13\}$), multi-bit carries break the exact binary-weight drain across `71/100`, `81/100`, and `80/100` tested odd blocks $y = 3, \dots, 201$ ($\ge 71\%$); midpoint centering $c = q/2$ injects non-integral $q/4$ bias. (*Verified:* `collatz_complement_and_equipoise_check`, `audit_dynamic_horizon_binary_carry_and_coupled_tower` — Suites `24, 62`.)

---

<a name="geometry-timing-networks"></a>

## Part IV — Face III: Complete Proofs for Non-Inline Curvature, Flat Views, Networks, Timing, Sightlines & Spectral Cascades

### Theorem III.1 — Dual-Form Flat Delta-Cancellation (Non-Inline Curvature) & Direct-Contact Factor Purification
**Statement.**
1. For any modulus $m \ge 2$ and integers $u, v \in \mathbb{Z}$, define shifted threshold $\Phi_m(w)(h) := \lfloor (w + h)/m \rfloor$ ($h \in \{0..m-1\}$), cyclic shift $\sigma_u(h) := (u + h) \bmod m$, and standard carry 2-cocycle $\kappa_m(x, y) := \lfloor (x+y)/m \rfloor - \lfloor x/m \rfloor - \lfloor y/m \rfloor \in \{0, 1\}$. Then both forms equal $\Gamma_m(u, v, h) \in \{-1, 0, +1\}$ and cancel flatly to zero across the full period:
   $$\Gamma_m(u, v, h) := \Phi_m(u)(h) + \Phi_m(v)(h) - \Phi_m(u + v)(h) = \Phi_m(v)(h) - \Phi_m(v)(\sigma_u(h))$$
   $$= \kappa_m(v, h) - \kappa_m(v, \sigma_u(h)) = \kappa_m(u, h) + \kappa_m(v, h) - \kappa_m(u + v, h) - \kappa_m(u, v), \qquad \sum_{h=0}^{m-1} \Gamma_m(u, v, h) = 0.$$
2. On multi-input factor graphs, enforcing typed factor ports (`source -> factor -> target`) purifies shared-provenance indirect edges to `0` composable cycles; integral difference $M - D = 2P$ separates contact sums ($M = I + P$) from signed graph incidence ($D = I - P$) despite $D_2 = M_2$; four-corner bilinear response satisfies $P_\times = (x_1 - x_0)(y_1 - y_0)$ vs. $P_+ = 0$; and positive wrap-around remainder $\mathrm{posrem}_W(z) := z - W \lfloor (z - 1)/W \rfloor \in \{1..W\}$ keeps exact full multiples (`999999 -> 999999`) distinct from empty zero.

**Proof.**
1. Write $u + h = m\,\Phi_m(u)(h) + \sigma_u(h)$. Substituting into $\Phi_m(u+v)(h) = \lfloor (u + h + v)/m \rfloor = \Phi_m(u)(h) + \lfloor (\sigma_u(h) + v)/m \rfloor = \Phi_m(u)(h) + \Phi_m(v)(\sigma_u(h))$ immediately gives $\Phi_m(u)(h) + \Phi_m(v)(h) - \Phi_m(u+v)(h) = \Phi_m(v)(h) - \Phi_m(v)(\sigma_u(h))$. Subtracting $\lfloor v/m \rfloor$ from both terms turns $\Phi_m(v)(h) - \Phi_m(v)(\sigma_u(h))$ into $\kappa_m(v, h) - \kappa_m(v, \sigma_u(h))$; expanding $\Phi_m(w)(h) = \lfloor w/m \rfloor + \kappa_m(w, h)$ inside $\Phi_m(u) + \Phi_m(v) - \Phi_m(u+v)$ yields $\kappa_m(u, h) + \kappa_m(v, h) - \kappa_m(u+v, h) - \kappa_m(u, v)$. Since $\sigma_u$ is a bijection on $\{0..m-1\}$, summing $\Phi_m(v)(h) - \Phi_m(v)(\sigma_u(h))$ over $h = 0..m-1$ telescopes identically to `0`.
2. Direct algebraic expansion verifies $(I + P) - (I - P) = 2P$, $(x_1 y_1 - x_1 y_0 - x_0 y_1 + x_0 y_0) = (x_1 - x_0)(y_1 - y_0)$, and $1 \le z - W\lfloor(z-1)/W\rfloor \le W$ with equality $W$ iff $W \mid z$. $\blacksquare$

*Failing twin:* Dropping $-\kappa_m(u, v)$ at $(m = 3, u = 2, v = 5)$ gives sum `3 = m != 0`; collapsing multi-input factors into flat binary edges creates spurious provenance loops. (*Verified:* `purify_direct_contacts_and_non_curvature` — Suite `61`.)

---

### Theorem III.2 — Linear vs. Nonlinear Operator Zipper & Placed Triangle Curvature Defect
**Statement.** For composed morphisms $u : (S_u, D_u)$ and $v : (S_v, D_v)$ with exact residual $R := D - S$:
1. For *any* (possibly nonlinear) $S_v$, the exact composition identity is
   $$R_{v \circ u}(x) = R_v(D_u(x)) + S_v(D_u(x)) - S_v(S_u(x)),$$
   For the product rule $R_vD_u+S_vR_u$, the exact requirement is $S_v(z+h)-S_v(z)=S_v(h)$ on the attained pairs $(z,h)=(S_u(x),R_u(x))$. Requiring this for every pair is equivalent to additivity. A nonlinear square already passes whenever $zh=0$ over the rationals.
2. On three states $(x_i, x_j, x_k)$ with transport maps $(S_{ji}, S_{kj}, S_{ki})$ and local residuals $\varepsilon_{ij} = x_j - S_{ji}(x_i)$, defining transported increment $\tau_{ijk} := S_{kj}(S_{ji}(x_i) + \varepsilon_{ij}) - S_{kj}(S_{ji}(x_i))$ isolates exact path curvature:
   $$\varepsilon_{ik} - \varepsilon_{jk} - \tau_{ijk} = S_{kj}(S_{ji}(x_i)) - S_{ki}(x_i).$$

**Proof.** Insert $\pm S_v(D_u(x))$ into $D_v(D_u(x)) - S_v(S_u(x))$ to obtain $R_v(D_u(x)) + S_v(D_u(x)) - S_v(S_u(x))$. On the triangle, $S_{ji}(x_i) + \varepsilon_{ij} = x_j$, so $\tau_{ijk} = S_{kj}(x_j) - S_{kj}(S_{ji}(x_i))$; substituting into $(x_k - S_{ki}(x_i)) - (x_k - S_{kj}(x_j)) - \tau_{ijk}$ cancels $x_k$ and $S_{kj}(x_j)$, leaving $S_{kj}(S_{ji}(x_i)) - S_{ki}(x_i)$. $\blacksquare$

*Failing twin:* Replacing $S_v(D_u) - S_v(S_u)$ with $S_v(R_u)$ on $S_v(y) = y^2$ drops the exact cross-term $2 S_u R_u$. (*Verified:* `linear_operator_zipper`, `nonlinear_operator_zipper`, `nonlinear_placed_triangle` — Suites `03, 04`.)

---

### Theorem III.3 — Rational Hodge–Helmholtz Split, Sparse Cographic Cut Decoding & Cycle-Zero vs. Edge-Bound Guard
**Statement.** On any connected directed graph $G = (V, E)$ with incidence matrix $B$, fundamental cycle matrix $C_{\mathrm{fund}}$, edge-connectivity (min-cut) $\lambda(G)$, edge readings $y \in \mathbb{Q}^E$, and physical distance/latency bounds $L_e \ge 0$:
1. $y$ splits orthogonally over $\mathbb{Q}$ as $y = B^T \phi \oplus r_{\mathrm{curl}}$ ($B r_{\mathrm{curl}} = 0$, $C_{\mathrm{fund}} y = C_{\mathrm{fund}} r_{\mathrm{curl}}$).
2. For $y=B^T\phi+e$, fix one vertex at height zero. If $2|\mathrm{supp}\, e|<\lambda(G)$, the minimum-support repair recovers every fault and every height. At equality a specified rise is certain exactly when its endpoints lie on the same side of every threshold cut arising from a difference of compatible minimum repairs.
3. Kirchhoff cycle consistency ($r_{\mathrm{curl}} = 0$) is invariant under arbitrary vertex clock biases $\phi \mapsto \phi + \beta$ ($y_{uv} \mapsto y_{uv} + \beta_v - \beta_u$) and is therefore strictly blind to metric bound violations $\lvert y_e \rvert > L_e$; enforcing `abs(y_e) <= L_e` directly beside curl detects `cycle_consistent_but_metric_impossible == True`.

**Proof.**
1. Over $\mathbb{Q}$, $\ker(B) = (\mathrm{im}\, B^T)^\perp$, so solving the exact rational normal equations $(B B^T)\phi = B y$ (pinning $\phi_0 = 0$) yields orthogonal $r_{\mathrm{curl}} = y - B^T \phi \in \ker B$.
2. Two candidate repairs of weight at most $w$ for the same readings differ by a gradient on at most $2w$ edges. If their grounded heights differ, choose a threshold strictly between two distinct values of their height difference. The cut at that threshold contains at least $\lambda(G)$ edges, each in the gradient's support. This excludes distinct repairs when $2w<\lambda(G)$. At equality every such cut has exactly the support of the gradient. A rise differs between those repairs precisely when a threshold of their height difference separates its endpoints. The criterion therefore ranges over all compatible repairs. For example, around a directed triangle with reported rises $(1,0,0)$, correcting any one edge by one closes the loop. The resulting grounded heights are $(0,0,0),(0,1,0),(0,1,1)$. Each comparison leaves some edge rise fixed. Across the three repairs every edge rise varies. [Executable triangle comparison](../tests/test_correspondence.py)
3. Around every oriented cycle $C$, $\sum_{(u,v)\in C} (\beta_v - \beta_u) = 0$, leaving $r_{\mathrm{curl}} = 0$. On triangle readings `(11, -9, 2)` under bounds `(1, 1, 2)`, $11 - 9 - 2 = 0$ passes curl while $\lvert 11 \rvert > 1$ and $\lvert -9 \rvert > 1$ violate the edge bounds. $\blacksquare$

*Failing twin:* Least-squares Hodge projection on a 4-node diamond with a single `+5` fault smears `(0, 3, 7, 10)` into `(0, 29/8, 51/8, 25/2)`; curl-only checks miss `(11, -9, 2)` under bounds `[1, 1, 2]`. (*Verified:* `hodge_helmholtz_graph_solve`, `sparse_cographic_fault_decode` — Suites `19, 39, 59`.)

#### Which reading would settle the tie?

The inspector lists corrections in the order of the five input edges. On this diamond it reports `[0, null, 0, null, 0]`: three readings agree with every minimum repair, while edges 1 and 3 have different corrections across the repairs. The corresponding grounded heights agree at vertices 0, 1 and 2. A completely consistent report instead has five corrections of zero. If no repair fits the fault budget, there is no supported correction at any edge.

The five readings in [the example](../examples/catch_four_lies.py) give two possible values for vertex 3. Taking edge 1 out gives 15. Taking edge 3 out gives 10. Both restore every cycle. Even a perfect check of the repaired cycles cannot tell them apart.

Allow each healthy reading to be off by at most `1/5`, and at most one edge to be arbitrary. An **independent** measurement of the difference from vertex 1 to vertex 3 now has two possible ranges before instrument error.

| Edge excluded (zero-based) | True difference | How to obtain it |
| --- | --- | --- |
| 1 | `[58/5, 62/5]` | Add the readings along `1 → 2 → 3`, each accurate to `1/5` |
| 3 | `[34/5, 36/5]` | Use the retained direct reading `7` |

Why are these the *whole* ranges? The two paths from 0 to 3 disagree by 5. Four healthy edges could explain at most `4/5`, so the faulty edge is on one of these paths. Now start at 1. The direct climb is 7 and the climb via 2 is `4 + 8 = 12`. Three healthy edges could explain at most `3/5` of this second discrepancy. The single fault must belong to both sets of edges. Only edges 1 and 3 do.

Write the intermediate potentials as 3 and `7 + t`, with `−1/5 ≤ t ≤ 1/5`. The connecting difference `4 + t` stays admissible. Exclude edge 1 and let the rise from the second intermediate point be `8 + u` with the same error bound on u. The first rise to the destination is then `12 + t + u`. This realizes every point of the first interval. Exclude edge 3 instead and choose the direct rise `7 + u` with t zero. This realizes the entire second interval. The exact case is the [diamond in the E3 letter](https://github.com/TheCosmicPattern/notes/blob/main/tex/E3_Cographic_Holonomy_SLAM_Letter.tex).

The gap is `22/5`. An instrument with absolute error **below `11/5`** always separates the two cases. At equality, a reading of `47/5` fits both. At the same reading with error `219/100`, neither interval is reachable. That rejects the joint assumptions. It does not pick a fault. Reading `7 ± 2` forces edge 3. Reusing the original suspect measurement as an independent check would invalidate this inference.

```python
from exact_residuals import bounded_graph_faults

edges = [(0,1,3), (1,3,7), (0,2,7), (2,3,8), (1,2,4)]
print(bounded_graph_faults(4, edges, noise="1/5")["best_probe"])
checked = bounded_graph_faults(4, edges, noise="1/5", trusted=[(1,3,7,2)])
print(checked["forced_faults"])  # (3,)
```

Use integers, fractions or exact ratio strings. The Python default is one fault. On the existing CLI specify the budget explicitly (`holonomy-mesh` defaults to two).

**What if every individual rise can tie?** Keep all five readings above, with at most one bad link. Raise the healthy-edge tolerance to `5/4`. A fresh observation of three vertices together can distinguish the links. The original five readings alone admit all three explanations.

For healthy-edge tolerance `e` from `5/4` inclusive to `5/3` exclusive, write `g = 5 − 3e`. On the same potential define

```text
x = φ₃ − φ₁ − 7 − e       (link 1→3)
y = 8 − φ₃ + φ₂ − e       (link 2→3)
z = 4 − φ₂ + φ₁ − e       (link 1→2)
```

Their sum is `g > 0`. A healthy link contributes at most zero, so exactly one term is positive and it is at least `g`. Clip each of `x,y` to the interval `[0,g]` and take half their difference. The possible readings are `g/2` for link 1→3, `−g/2` for 2→3 and **zero for 1→2**. In the last case the two clipped terms vanish and the sum still requires a positive third term. At `e = 5/4` the readings are `5/8, −5/8, 0`. Output error strictly below `5/16` separates them. A reading of `5/16 ± 5/16` fits the first and third links.

To see why a single rise can fail, the [running example](../examples/catch_four_lies.py) uses these three compatible vertex potentials, in quarters: `(0,17,28,55)`, `(0,17,28,50)`, `(0,17,23,50)`. The first two agree on every rise among vertices 0, 1 and 2. The last two agree on 0→3 and 1→3. The first and last agree on 2→3. This accounts for all six possible rises, even with an exact instrument. The joint reading uses the same newly observed potentials for both terms.

**Where does the error enter?** The fresh instrument may receive perturbed heights. Suppose every rise in that one set of heights differs from its true value by at most δ. Suppose also that the final scalar reading has absolute error at most η. The clipped instrument distinguishes all three cases when **2δ + 4η < g**.

To see the two allowances separately, subtract δ from each observed excess before clipping and use the ceiling `g − 2δ`. A healthy excess can rise to δ and still clips to zero. The one faulty excess starts at or above `g` and still reaches the ceiling. The spacing of the three outputs is now `(g − 2δ)/2`. Errors of radius η on either side first touch when that spacing equals `2η`. At tolerance 5/4, allowing δ = 5/16 at the input reduces the strict output-error limit from 5/16 to 5/32.

The limit also has a geometric check at tolerance 5/4. Measure distance between two height assignments by the largest change in any rise. Each pair of the three displayed assignments is distance `g = 5/4` apart. If δ reaches `g/2`, the midpoint between two assignments is a possible input for either fault. Below that threshold each input neighborhood can move δ toward the other. For any scalar instrument whose change is bounded by this distance, the gap between the corresponding output intervals is at most `g − 2δ`, even for the two outermost intervals. Two intervening gaps each greater than `2η` can fit only if `4η < g − 2δ`. The neighborhoods have interval images because they are convex and the instrument is continuous.

**Can a measured rise identify the bad link?** Suppose link 02 is unread. Supply the four observed links in order 01, 13, 23, 12:

```sh
python3 -B -m exact_residuals holonomy-mesh --edges '[[0,1,3],[1,3,7],[2,3,3],[1,2,5]]' --noise 0 --max-faults 1
```

The triangle 123 fails to close. Removing any one of its edges leaves a tree, so each choice fixes the heights relative to vertex 0. The three repairs in `bounded_faults.cases` have heights `[0,3,8,11]`, `[0,3,8,10]` and `[0,3,7,10]`. Add `--trusted '[[1,2,5,0]]'` and both of the first two repairs survive. An independent exact reading of 4 leaves only the last repair, with link 12 faulty. Reporting a zero on the unread link adds a different constraint: append `[0,2,0]` to the original list, and no single repair fits.

**What does the independent instrument establish by itself?** Omit `--noise` and retain the check of `7 ± 2` above. The difference from vertex 1 to 3 is in `[5,9]`. With a budget of one, all six exclusion sets survive, including the empty set. For any potentials satisfying the trusted intervals, the largest absolute residual among finitely many ordinary readings is finite. An unspecified common bound can therefore accommodate all of them. Supplying `--noise 0` instead makes every retained ordinary reading exact and forces exclusion of edge 3.

The trusted readings can also constrain one another: rises of `7 ± 2` and `4 ± 1` along a path with a measured total of exactly 8 must be 5 and 3. This still holds when the path has no bounded connection to vertex zero. The command accepts the trusted readings alone and reports their sharp difference intervals in input order.

When ordinary readings also have a known error bound, the range of a trusted difference can depend on which reading is faulty. Suppose vertices 1 and 2 have no measured connection to vertex 0. Two ordinary readings of their difference are 7 and 12, each accurate to 1 when healthy. An independent instrument reads 9 with radius 5. If at most one ordinary reading is faulty, excluding the first leaves [11, 13]; excluding the second leaves [6, 8]. Values between 8 and 11 are impossible. Both vertices still have unrestricted potentials relative to 0. The report keeps the intervals with their respective exclusions.

The healthy-edge bound and the independent instrument’s radius describe different measurements. Use `--noise 0` when the healthy edges are exact. With healthy-edge error `1/5`, independent readings `7 ± 2` and `12 ± 2` each fit a repair, but they fit different repairs. Supplying both for the same vertex difference leaves no compatible repair. Reversing the first reading to `−7 ± 2` from 3 to 1 leaves its conclusion unchanged.

```bash
python3 -B -m exact_residuals holonomy-mesh --edges '[[0,1,3],[1,3,7],[0,2,7],[2,3,8],[1,2,4]]' --max-faults 1 --noise 1/5 --trusted '[[1,3,7,2]]'
```

**Why this is exact.** For every set of up to $k$ excluded edge indices, retain the other readings and every trusted check. A reading $y$ of $x_v-x_u$ with radius $r$ gives arcs $u\to v$ of cost $y+r$ and $v\to u$ of cost $r-y$. Adding inequalities along paths bounds the difference by the shortest path distance $d(u,v)$. A negative cycle contradicts the inequalities. Otherwise distances from any root give feasible potentials in its component by the triangle inequality. Choosing each endpoint in turn as root attains both ends of $[-d(v,u),d(u,v)]$. Convexity fills the interval. Disconnected components translate independently.

- `cases` lists every feasible exclusion set, including supersets. Each gives sharp marginal intervals relative to vertex 0. `None` means unbounded. Endpoints from different coordinates need not be jointly attainable. Keep separate cases to preserve gaps.
- `forced_faults` intersects the sets. A reading violated in every feasible world must be excluded in all of them. Conversely, any excluded reading that could be satisfied could be put back, producing a smaller feasible set. An empty tuple means no edge is forced. `None` means no feasible world.
- `best_probe` compares all unordered vertex pairs. Sort the cases' projected intervals and take the smallest adjacent gap. The largest positive such gap, divided by two, is the **strict** error limit for a single trusted difference to distinguish all exclusion sets. Its `by_case` entries follow `cases` order. Overlap prevents a guarantee. In particular, a feasible set with unused budget also has a feasible superset. `None` means a single pair reading is unnecessary or cannot guarantee full separation. Partial questions can still be decidable.
- Each of $N=\sum_{i=0}^{\min(k,m)}\binom{m}{i}$ exclusions takes $O(n^3+m+t)$ operations for $n$ vertices, $m$ original and $t$ trusted readings. For $F$ feasible sets, probe selection takes $O(n^2 F\log(F+1))$ operations and the stored distance matrices use $O(Fn^2)$ space in addition to inputs and outputs. Use this exact reference on small graphs.

---

### Which tree carried the correction?

Orient a finite connected loopless graph and remove one row of its incidence matrix $B$ to form $H$. A spanning tree gives a basis of columns. A cycle is dependent by signed summation, and successively removing leaves solves every balanced demand uniquely on a tree. Thus the [comparison of two recomputation rules](https://github.com/TheCosmicPattern/dossiers/blob/main/RESIDUAL_TRANSPORT_AND_FIELD_OF_FIELDS_BRIDGE.md#which-coordinates-were-computed) gives a circulation supported on the union of the trees. Every circulation there occurs as a difference, since the union has cycle rank $|T_1\setminus T_2|$.

The general linear probe bound becomes particularly sharp over the rationals. Give every nonroot vertex one unit of demand, balanced at the root. Removing any tree edge leaves a nonroot component of size $k>0$. Summing divergences on it forces flow $\pm k$ on the edge. Thus **one observed flow reveals the entire unknown tree** by its support. Zero demands cannot distinguish trees. Over a field of characteristic $p$ this same probe can lose an edge when $p\mid k$. On the three-vertex path rooted at one end over the binary field the root edge carries zero. The direction of the inference depends on the coefficient system.

For a collection of probes the exact criterion is that every cut into two connected parts with at least two crossing edges has nonzero net demand on one side in at least one probe. Indeed forests with two components span exactly the demands balancing separately on their components. Two distinct ways to reconnect them supply the tied trees if the condition fails. Conversely two tied trees share a forest supporting all the probe solutions. Delete a nonshared edge from the first tree. The common forest stays, the second tree must cross the new cut elsewhere, and every probe balances on both sides. Compare [fault correction with a known graph](https://github.com/TheCosmicPattern/notes#which-cut-matters).

**One demand with incomplete or faulty edge readings.** Use the same rational demand. Observe a fixed set $S$ of edges. The minimum distance between distinct tree reports equals the minimum of $|S\cap C|$ over simple cycles $C$, counting parallel pairs as cycles. A graph with a unique tree needs no observations.

The difference of two flows is a circulation. It is nonzero because each support is exactly its tree. Any edge in its support lies on a cycle there, since a bridge would have zero flow by summing divergences on one side. Conversely extend a cycle minus one edge to a spanning tree. Restore the omitted edge and drop another cycle edge. The union has just that cycle and the two flows differ, so the difference occupies the entire cycle and nothing else. This proves sharpness with one demand, strengthening the [spanning-probe argument](https://github.com/TheCosmicPattern/dossiers/blob/main/RESIDUAL_TRANSPORT_AND_FIELD_OF_FIELDS_BRIDGE.md#which-parts-of-a-response-must-survive).

Consequently recovery survives $t$ wrong readings and $e$ known erasures exactly when every cycle meets $S$ more than $2t+e$ times. With no faults the hidden edges may form any forest. Observing just the complement of a spanning tree suffices, and $|E|-|V|+1$ readings are necessary. Compare [the cut distance for heights](https://github.com/TheCosmicPattern/notes#which-cut-matters).

### Theorem III.4 — Unit-Disk Coprime Full Rank, `142857` Reciprocal Deconvolution & Unimodular Suffix Inversion
**Statement.**
1. A length-$m$ circulant filter with symbol $P_q(z) = \sum_{j=0}^{m-1} q_j z^j$ is invertible over $\mathbb{Q}$ iff no cyclotomic polynomial $\Phi_d(z)$ ($d \mid m$) divides $P_q(z)$.
2. For the decimal reciprocal kernel $q = (1, 4, 2, 8, 5, 7)$ ($m = 6$), $q_j + q_{j+3} = 9$ leaves odd Fourier modes $k \in \{1, 3, 5\}$ nonzero while $\Phi_3(z) = 1 + z + z^2$ divides $P_q(z)$, annihilating modes $\{2, 4\}$ (rank `4`), restored cleanly via `(280, 70, 140, 35, 56, 40)` deconvolution.
3. The upper-triangular first-difference matrix $D_m$ over $\mathbb{Z}^m$ has determinant $\pm 1$ and exact integer inverse equal to the suffix-sum matrix $W_m = D_m^{-1}$.

**Proof.** Reduction modulo $z^m-1=\prod_{d\mid m}\Phi_d(z)$ turns circular convolution into multiplication. A shared factor prevents inversion. Otherwise Bézout gives the inverse. For $m=6$ reduce the two rows at $1,-1$ and modulo $z^2+z+1,z^2-z+1$ respectively. The digit row gives $27,-11,0,-2-6z$. The reciprocal row gives $621,331,135-54z,145+114z$. Thus the latter retains all modes. Finally the suffix matrix has entries $[j\ge i]$. Subtracting row $i+1$ from row $i$ leaves exactly the unit at $j=i$, with a zero row beyond the end. $\blacksquare$

*Failing twin:* Assuming `142857` drops mode $k = 3$ fails because $P_q(-1) = -11 \neq 0$. (*Verified:* `audit_cyclic_tomography_mask`, `reciprocal_142857_deconvolve` — Suites `23, 37`.)

---

### Theorem III.5 — Predecessor-Anchored Jitter, 8-Lane Slip Lock (`255/255`), Static-Tie Unblinding & Zero-Overshoot Delayed Control

#### Can one clock explain every arrival?

Four arrivals at `0, 100, 300, 400` all read zero on a clock that wraps at 100. Count from the first arrival. **Two events lie one turn late and there is one change of turn offset.** Did an event go missing? The same record fits four consecutive events on a schedule starting at 50, with errors $-50,-50,50,50$. Could 565 come next?

```sh
python3 -m exact_residuals timing-jitter --ticks 0,100,300,400 --period 100 --jitter-bound 50 --summary
```

**Recover the turns.** For consecutive event numbers $0,\ldots,K$, $K\ge 1$, and period $P>0$, let $r_k=t_k-t_{k-1}-P$. Add these residuals from $S_0=0$. They telescope to $S_k=t_k-t_0-kP$. Rounding $S_k/P$ to the nearest integer, taking the larger at a tie, gives the signed offset

$$\Delta_k=\lfloor S_k/P+1/2\rfloor.$$

The [program](../relative_perspectives/geometry.py) reports `un_full_turn_slips` at every event, `un_cycle_slip_indices` where $\Delta_k\ne 0$, and `un_turn_changes` as pairs $(k,\Delta_k-\Delta_{k-1})$ at each change, including returns to zero. Here the offsets are $(0,0,1,1)$, the affected events are 2 and 3 and the only jump is $+1$ at 2. Floor division without rounding supplies `un_floor_quotient_shifts`. A negative gap flags a decrease in the supplied order. Sorting would erase that observation.

**Keep the reference with the result.** Run the command without `--period`. The positive mean gap $400/3$ gives four zero offsets and forces zero mean residual. A nonpositive mean selects the fallback period 1. The [workbench](../relative_perspectives/workbench.py) takes the most frequent positive gap of a nonconstant, nondecreasing integer sequence of at least four samples, choosing the first encountered in a tie. It selects 100 here.

**What forces cancellation?** In the [six-event example](../relative_perspectives/verify.py) at $P=100$ the times $0,105,196,304,397,500$ give residuals $5,-9,8,-7,3$. Every sign reverses and the sum is exactly zero. With $J=5$, every origin from 0 through 1 works. Both effects survive this freedom.

Suppose $t_k=a+kP+\varepsilon_k$ with $|\varepsilon_k|\le J$. Then $r_k=\varepsilon_k-\varepsilon_{k-1}$. On **every** subrun of $h$ gaps, the sum is the difference of the endpoint errors and has magnitude at most $2J$. Thus the mean residual tends uniformly to zero over long runs at fixed $J$, and cancels exactly on any return to the same error. Conversely, if every subrun obeys the sum bound then every pair of cumulative errors differs by at most $2J$. That is enough to construct the schedule.

Each event requires $a$ within $J$ of $t_0+S_k$. Intersecting all these intervals proves that the possible origins are precisely

$$[t_0+\max S-J,\ t_0+\min S+J].$$

Reversed limits rule out the entire schedule. The least bound is $(\max S-\min S)/2$, attained at the midpoint of the two extreme requirements. With a supplied bound, `first_jitter_conflict` identifies a conflicting pair at the earliest failing prefix. With no bound requested, the interval is `null` in JSON. An empty array means a supplied bound failed.

**Can the next gap be longer?** Write $m=\min S$, $M=\max S$ for a feasible prefix. A new cumulative error must be within $2J$ of both extremes. This condition also suffices, since it keeps the whole range at most $2J$. Thus

$$M-2J\le S_{K+1}\le m+2J.$$

Add $t_0+(K+1)P$ for `next_arrival_interval`. These are all possible arrivals under this model. Intersect any further ordering or instrument constraints. At the full span $M-m=2J$, the next nonzero change from either extreme must point inward. The six-event record already spans 9 by event 2. At the least bound $9/2$ any nonzero step from that low point must be positive. At $J=5$ a further decrease of 1 is possible. At period 100, arrivals $0,101,202,303$ fit $a=J=3/2$ with three successive positive residuals.

Return to $0,100,300,400$. With $P=100$ and $J=50$ the next gap must lie in $[0,100]$. An arrival at 565 rules out that schedule immediately. Add `--appointments 0,1,3,4` to the original command. The four observations now match $P=100$ and $a=0$ exactly. Neither interpretation proves a missing event.

For strictly increasing integer labels $n_i$, the scheduled time is $a+n_iP$. Subtract $(n_i-n_{i-1})P$ from each observed gap and use $t_0-n_0P$ as the anchor in the origin formula. The mean period uses $n_K-n_0$ appointments elapsed. Observation indices still run from zero. A prediction concerns appointment $n_K+1$.

#### What can the arrivals tell us before we choose a period?

Start with the four arrivals and consecutive appointment numbers. The gaps 100 and 200 both have to lie within $2J$ of the same $P$. Hence $4J\ge100$. At $J=25$ they force $P=150$ and the errors at the first three events must be $25,-25,25$. This fixes $a=-25$. The fourth error is $-25$, so the bound is attained. The next arrival lies in $[550,600]$. The program gives this calculation in `free_clock`, alongside any comparison with a chosen period.

What did the numbering supply? With appointments $0,1,3,4$ the least bound falls to zero. If any increasing integer labels are allowed, a finite strictly increasing record of rational times always admits zero error. Clear denominators and divide every gap by their greatest common divisor to get the appointment gaps. Every further integer subdivision still works. Neither the finest clock nor the number of intervening appointments is determined that way.

**Which errors can be the same?** Give events 0 and 1 a common total error. That forces $P=100$ and raises the least bound to 50. Give 1 and 2 a common error as well. The second requirement forces 200. No allowance reconciles them. One common *component* of error would cancel from the differences while leaving other contributions free.

```python
from relative_perspectives.geometry import clock_from_contacts

t = [0, 100, 300, 400]
print(clock_from_contacts(t)["infimum"])                                  # 25
print(clock_from_contacts(t, [0, 1, 3, 4])["infimum"])                    # 0
print(clock_from_contacts(t, shared_errors=[(0, 1), (1, 2)])["requirements"])    # periods 100 and 200
```

**Can 565 repeat an earlier error?** If event $k$ repeats the error of $i$, subtraction gives $P=(t_k-t_i)/(n_k-n_i)$. Conversely, at this slope the errors agree for every origin. Keep each positive slope that survives the bounds from *all* arrivals. Equal slopes can occur together. Different ones are alternatives.

```sh
python3 -m exact_residuals timing-jitter --ticks 0,100,300,400,565 --jitter-bound 50 --summary
python3 -m exact_residuals timing-jitter --ticks 0,100,300,400 --jitter-bound 50 --shared-errors 0,1 --summary
```

At 565 the possible repeats of events 0 through 3 require periods $565/4,155,265/2,165$, respectively. Half the spread of $t_i-n_iP$ over all five events at each period gives the least allowances $235/8,65/2,135/4,95/2$. So at 50 **any one error can recur, but no two can recur together**. The last error can also be new. A whole interval of periods cannot be covered by finitely many slopes.

Try the first command with `--period 150`. No earlier error matches. Reduce the allowance to 25 and leave the period free. The observations themselves now force 150, and again no error matches. The first repeat becomes possible at $235/8$. At that bound, using the endpoint mean $565/4$ as the reference makes the first and last errors equal by construction. Requiring equal errors at events 1 and 4 instead needs at least $65/2$. The `last_error` result gives the groups that can repeat together, whether a new error is possible, or `null` if no clock meets the request.

The second command asks **before** 565 arrives. Requiring the first two errors to agree sets $P=100$. A free next error permits $[400,500]$ at this bound. Repeating error $i$ predicts $t_i+(n_{\rm next}-n_i)P$, giving 400, 400, 500, 500 in event order. Raising the bound widens the interval and leaves those predictions fixed.

Use `--shared-errors` again for another group. In a JSON request use `"shared_errors":[[0,1],[1,2]]`. The report keeps the unrestricted `schedule_family` beside the additional `shared_clock` requirements. In `inspect --strict` a supplied period must work. A failing endpoint mean still permits another period when none was required. A calculation can finish and establish incompatibility.

**How is the least bound certified?** Plot $(n_i,t_i)$. Subtracting an affine schedule preserves the vertical distance of any point from a chord spanning its appointment. Since the interpolated error on the chord is between the endpoint errors, this distance is at most $2J$.

Take the lower and upper boundaries of the convex hull. Their greatest vertical separation occurs at a vertex because each boundary is piecewise linear. At a positive maximum, one boundary has a vertex strictly inside the appointment range of an edge on the other. Take that edge's slope. After subtracting it, the edge is horizontal and the opposite vertex is locally extreme, hence globally extreme by convexity or concavity. The width is exactly the separation. Half the width therefore suffices, with origin midway between the extremes. Any other slope enlarges the difference from the vertex to one end of the edge. For collinear points the endpoint slope gives width zero.

The program scans each hull edge against the intervening observations. Each contact enters and leaves each hull at most once. It checks the resulting slope independently by finding a high error before a low one and a low before a high. These pairs forbid an improvement by any increase or decrease respectively. At zero width every event belongs to both sets.

Only **positive** periods are admitted. Width is convex in the slope, being the maximum of the affine differences between ordered pairs. If its unrestricted minimum is at a nonpositive slope, the infimum of the required error bound over positive slopes is half the width at zero. A high before a low there proves strict increase above that limit. For example, $5,4,2,1$ permit every bound above 2 and exclude 2 itself. The reported period and origin are then absent. A contradiction among shared errors leaves even the infimum absent.

#### Which periods remain possible?

Try $P=4$, $J=1/2$. The records $(0,5,8,13,16)$ and $(0,5,10,13,16)$ have the same gap counts, both pass every adjacent bound and both end with zero displacement. Their cumulative errors are $(0,1,0,1,0)$ and $(0,1,2,1,0)$. The first permits exactly $a=1/2$. In the second, events 0 and 2 conflict. Even freeing the period cannot help. Comparing every lower limit with every upper limit gives exactly

$$L=\max_{i<j}\frac{t_j-t_i-2J}{n_j-n_i}\ \le P\le\ \min_{i<j}\frac{t_j-t_i+2J}{n_j-n_i}=U,\qquad P>0.$$

Events 0 and 2 require $P\ge9/2$ while events 2 and 4 require $P\le7/2$. With a supplied bound, `schedule_family` gives the decisive pairs and the first prefix that rules out every positive period. Test the claim by changing the middle time and leaving the gap counts intact.

At a later appointment $N$, the least possible time for fixed feasible $P$ is $\max_i(t_i+(N-n_i)P)-2J$. The greatest is $\min_i(t_i+(N-n_i)P)+2J$. Both increase strictly with $P$. Thus take the first at $\max(0,L)$ and the second at $U$. When the lower period limit is zero, both lower endpoints are open. All intermediate times occur because linear interpolation between feasible schedules and their errors preserves the constraints.

At $J=50$ our four arrivals allow periods $[100,500/3]$. With that freedom the next arrival can be anywhere in $[400,2000/3]$, **including 565**. Append $565,730,895$. Even at the least bound 25 all seven errors $25,-25,25,-25,-10,5,20$ fit the schedule with period 150. The alternating extremes force the signs of the first three residuals. Meanwhile the most frequent gap changes from 100 to 165. The workbench revises its offset at 400 from $+1$ to $-1$. Which reference remained fixed?

**Can two possible arrivals follow together?** At $J=50$ try 430 at appointment 4 and 646 at appointment 5. Each alone allows $P=115$ with the original four. The first requires origin 20. The second permits origins 21 through 35. Try each line before reading the joint answer.

```sh
python3 -m exact_residuals timing-jitter --ticks 0,100,300,400,430 --period 115 --jitter-bound 50 --summary
python3 -m exact_residuals timing-jitter --ticks 0,100,300,400,646 --appointments 0,1,2,3,5 --period 115 --jitter-bound 50 --summary
python3 -m exact_residuals timing-jitter --ticks 0,100,300,400,430,646 --period 115 --jitter-bound 50 --summary
```

Together they require $P\ge116$ from appointments 4 and 5, yet $P\le115$ from 2 and 4. Move 646 back to 645. Exactly one clock survives.

The boundary is sharp even when **both** future times move. Substitute $430+r,645+s$, with $|r|,|s|\le1$. The same pairs require

$$115+s-r\le P\le115+r/2.$$

These bounds suffice. For $113\le P\le116$, the smallest $t_i-iP$ is at 4 and the largest at 2 or 5, by substitution. Their spread is at most 100 precisely under the displayed inequalities. Hence a schedule exists exactly when $2s\le3r$. With $r=0$ even $s=10^{-120}$ breaks the last tie. Moving both by that amount restores a whole interval. Rounding before testing can miss both changes.

**Which change would the contrast miss?** The chord from event 2 to 5 places event 4 two thirds of the way across. Thus

$$t_2-3t_4+2t_5=300-3r+2s\le6J.$$

Equality forces errors $+J,-J,+J$ at 2, 4 and 5. Solving gives $P=115+s/3$, $a=20+r/2-s$ and $J=50+(2s-3r)/6$. The other errors are $-20-r/2+s,-35-r/2+2s/3,35-r/2$. They stay strictly inside the limits throughout the stated range, so this is the least bound. A contribution shared by all three extreme contacts has coefficient $1-3+2=0$. If that is the entire error, no period works.

Try $(r,s)=(0,0)$ and $(2/3,1)$. The contrast, its three witnesses and the least bound 50 all agree. The possible next arrivals at that bound move from $[660,760]$ to $[1984/3,2284/3]$. **Can 661 come next?**

```sh
python3 -m exact_residuals timing-jitter --ticks 0,100,300,400,430,645,661 --jitter-bound 50 --summary
python3 -m exact_residuals timing-jitter --ticks 0,100,300,400,1292/3,646,661 --jitter-bound 50 --summary
```

Both runs reject the endpoint mean $661/6$. Even the signed offsets agree there. Read on to the bounds over **all** periods. The first still allows 115. The error at 661 must be $661-(20+6\cdot115)=-49$, distinct from every earlier error. An empty `last_error_matches` proves this. In the second, the last two gaps require $P\ge346/3$ and $P\le115$. No period works, so there is no such list. Its least allowance has risen to $601/12$, forced by the middle of the last three arrivals sitting $601/6$ above their chord.

**Can we keep only today's best period?** Try minimizing the number of distinct offsets $t_i-iP$ instead. A coincidence requires a pair slope. Checking those slopes on $0,100,300,400,430,645$ gives four offsets at both 100 and 150. Append 745, 860 and 975 successively. The minima are four at 100, five at 100 and 115, then five at 115 alone. All three new observations reuse event 3's offset at 115.

In fact, let any $P>0$ have $m$ different offsets. If future contacts are unrestricted, append $m+1$ consecutive appointments at that period using the largest existing offset. They occur strictly after the last arrival. At any other period $Q$, their offsets form a progression of nonzero step $P-Q$. That alone requires at least $m+1$ values. **Every positive period can become the unique winner.** Keeping the numbered observations permits reconsideration without maintaining a list of candidate clocks.

**How can a single pass check all pairs at a given bound?** Keep the greatest lower bound so far. A new point tightens it exactly when $t_j-2J-n_j L$ exceeds the least earlier $t_i-n_i L$. Only the lower convex hull of the earlier points $(n_i,t_i)$ can lower this minimum. A point on or above a chord has value at least the lesser of the two endpoints for every trial slope.

Start the hull with the first point. The second supplies the initial bound. In increasing appointment order the hull slopes increase. When a new point tightens the bound, take the slope from the current minimizing vertex to $(n_j,t_j-2J)$. If it exceeds the next hull slope, the next vertex gives a strictly larger requirement by the weighted average of the two segment slopes. Advance until no increase is possible. A passed vertex can never regain the minimum at a larger bound. Insert $(n_j,t_j)$ at its actual height, removing interior vertices on or above the new chord. If this latest point already minimizes at the new bound, it dominates all predecessors at every larger slope. Keep the earlier witness for a tie in a bound already attained.

Negate the times for the upper bound and reverse the sign of the result. Each point enters and leaves each hull at most once. The number of exact arithmetic operations grows at most linearly with the number of arrivals. The [tests](../tests/test_clock.py) independently enumerate every pair, including ties, signed times, nonconsecutive appointments and the first failed prefix.

**What a tie can hide.** Keep $0,100,t,300$ and $P=100$. Choosing $t=200,150,250,140$ gives offsets $0,0,+1,-1$ respectively at event 2. All four records return to zero at event 3. Only the first is uniform. At the two half turns the least jitter bound is 25 in both cases, but the optimal origins are $-25$ and $+25$. At $t=250$ even the slightest decrease removes the positive offset. Supply the original decimal text or an exact fraction when those digits matter. No parser can recover digits lost before input.

For freely varying errors within the bound, the first-arrival comparison uses $\varepsilon_i-\varepsilon_0$, whose full range for $i>0$ is $[-2J,2J]$. A positive offset first becomes possible at $J=P/4$ and a negative one only above it. Throughout $P/4\le J<P/2$, every event is uniquely nearest its assigned appointment on the actual schedule, yet the first-arrival comparison can show a turn offset. The reference has its own error.

#### Which additional evidence does each timing comparison use?

**Work counts.** Put $\Phi_m(d)_h=\lfloor(d+h)/m\rfloor$ for $0\le h<m$ and integral $d,h,m$ with $m>0$. Divide $d+h$ first and add $e$ to its remainder. This gives $\Phi_m(d+e)_h=\Phi_m(d)_h+\Phi_m(e)_{(h+d)\bmod m}$. Counts divisible by $m$ leave the index fixed. Equal residues give the same shift. Writing $d=qm+r$ shows that $r$ entries equal $q+1$ and the rest equal $q$. The entries sum to $d$ and each is monotone, so $\|\Phi_m(d)-\Phi_m(e)\|_1=|d-e|$. This checks the size of each jump independently. The size alone forgets the affected phases. A separate companion benchmark reported a factor of 3.2 for jitter reduction. The identity alone supplies no performance factor. For integer $b,x$ write $x=qm+r$, $0\le r<m$. Then $\lfloor bx/m\rfloor-b\lfloor x/m\rfloor=\lfloor br/m\rfloor$.

#### What moves when the reference changes?

For observations $S_i$ and references $M_i$ in common additive coordinates, let $Z_i=S_i-M_i$. Relative to contact $a$ the display is $Z_i-Z_a$. Moving the reference to $b$ subtracts the same signed difference from every entry,

$$Z_b-Z_a=(S_b-S_a)-(M_b-M_a).$$

This difference adds along successive changes of reference. No period is needed. Self-comparison always gives zero. Keeping $Z_a$ as well restores the original offsets. If a clock wraps, retain the turns with the phase to apply this identity to the full displacement.

#### Which four lanes settle the tie?

Eight clocks report signed errors relative to their expected ticks. Write a 1 in bit $i$ of a mask when lane $i$ has a nonzero error. Suppose the local check reports only the parity $p$ of the number of changes and the bitwise XOR $m$ of their addresses, numbered 0 through 7. Its syndrome is $2m+p$.

Suppose the syndrome is zero. You also observe that lanes 0, 1, 2 and 3 are quiet. Could anything have changed? Try observing lane 4 **instead of** lane 3. A missing flag is `None`.

```python
from relative_perspectives.geometry import lane_masks

print(lane_masks(0, [0, 0, 0, 0, None, None, None, None]))  # (0, 240)
print(lane_masks(0, [0, 0, 0, None, 0, None, None, None]))  # (0,)
print(lane_masks(0, [0, 0, 0, 1, None, None, None, None]))  # ()
```

The first record permits a change on all of 4, 5, 6, 7 together. The second rules it out. The third contradicts the syndrome. Two possible masks with the same syndrome differ by a set of even size with zero address XOR. A nonempty difference needs at least four places. Any three addresses $i,j,k$ complete a unique such quartet with $i$ XOR $j$ XOR $k$. Thus four observed flags suffice exactly when the unobserved four have nonzero XOR. The eight addresses together have XOR zero, so the same test works on the observed four. Of the 70 choices, $56/4=14$ quartets fail, counting each by its four triples. Fewer flags cannot distinguish the 16 masks per syndrome. Each syndrome has one representative as described below, and the differences from it are the empty set, the fourteen quartets and the full set. Six changes cannot have zero XOR since the remaining pair would too.

**What if a report fails?** Keep the syndrome trustworthy. With five to eight fixed flags, any missing set has at most three places and extends to such a quartet. The least disagreement visible on the chosen flags is therefore four minus the number omitted. To survive a known loss, an unknown wrong flag, or both, the least disagreement must be at least 2, 3 or 4 respectively. A loss can hide one difference and rival corrections can account for two more. Conversely, if that many differences can be hidden, erase one when allowed and split the remaining disagreements between the rivals. So the respective minima are six, seven and eight flags. Errors shared across checks require their own comparison.

**Which updates succeed?** The program chooses a mask of smallest weight, called the leader. Odd parity selects lane $m$. Even parity selects no lane when $m=0$, otherwise the pair $h$ and $h$ XOR $m$, where $h$ is the chosen horizon. This is exactly what translating addresses by XOR with $h$, selecting at zero and translating back gives. Translation changes the moment by $h$ only for odd weight.

Apply the signed errors only at the leader’s lanes and add the positive tick periods. This succeeds precisely when every changed lane was selected, hence when the minimum-weight leader was the actual mask. At each horizon it handles eight singletons and seven pairs among 255 nonempty masks. A particular pair succeeds at either of its own horizons. All 15 nonempty zero-syndrome masks look quiet at every horizon.

In `retime_8lane_untime_window`, XOR the leader with the chosen zero-syndrome codeword to obtain `AFT`. The difference `UN` between this and the actual mask also has zero syndrome. Their XOR recovers the mask in all $16\cdot8$ charts. For next ticks the signed errors already supply the mask. Flags alone cannot say how far a clock moved. The mask operation allows zero wrap counts. Tick spacings must be positive and default to one when omitted.

**Would every reference together recover the signed updates?** Take expected ticks 10 through 17, spacings 1 through 8 and errors $(0,0,0,0,1,1,-1,-1)$. Negate every error. Both assignments have mask 240 and syndrome zero. Each entry of `pin_masks` marks exactly the lanes whose errors differ from that lane's error. Both lists are $(240,240,240,240,207,207,63,63)$. They determine the partition into equal errors. Changing the codeword section or horizon preserves that ambiguity.

Even the multiset of errors leaves the two pairs exchangeable. One signed reading on lanes 4 through 7 resolves the choice. More generally, with the multiset known, $b$ groups of the same size admit $b!$ assignments of the corresponding values. Reading one member of each of $b-1$ groups suffices and leaving two groups unread permits an exchange. Apply this separately at each group size.

The two scheduled updates are $(11,13,15,17,20,22,22,24)$ and $(11,13,15,17,18,20,24,26)$. In the program `true_next` means the schedule that retains each signed error. If the main reference advances by $P_i$, the next observation is $S_i+P_i+(Z'_i-Z_i)$. It agrees with that schedule exactly when the error persists. A common change keeps every relative difference intact while shifting every arrival.

**Can those ticks be used again?** Even perfect arithmetic can reproduce an old update. With both epoch IDs, `replay_rejected` flags a nonincreasing ID. With either ID absent it returns `None`. Try `python3 -m exact_residuals timing-jitter --mod10 None,0,10,-1,2 --epoch-id 3 --summary`. The epoch check remains open. A missing channel (`NULL`), the integers 0 and 10 (both at residue zero, `VOID`), residue 9 and an active residue with complement 7 retain their positions. Add `--last-epoch-id 3`. The replay verdict changes while every channel remains fixed.

#### When do matching values lead to different motions?

**Can a successful reset hide the wrong delay?** At step $t$ try $u=e_t-gd$, with $d$ the error $\tau$ steps earlier. Start with constant history 540. Without resets at lag four the first **five** trials use the initial error, since the fifth reads step zero. With $g=17/25$ the third and fifth updates reach $-2808/5$ and $-1296$. At lag three the fifth reads $e_1$ and gives $-130788/125$ instead.

When $e_t\ne0$ and $ue_t\le0$, replace the proposal by $\kappa e_t$ and start a new constant history there. Otherwise accept $u$. With $\kappa=5/6$ and **any** positive integer lag, starting at $x>0$ gives $8x/25$, then a trial of $-9x/25$, so the reset leaves $4x/15$. After 24 steps both lags give $540(4/15)^{12}<1/2$. The controlled trace alone can never tell them apart. To reproduce a buffer of four slots that includes the current error, use lag three.

**Can we find the lag with the reset rule still active?** Try five updates at gain $1/6$. Lag three gives 105 and lag four gives 90. More generally, for $N$ updates choose $0<g<1/N$ and start at $x>0$. Each update subtracts at most $gx$, so no reset intervenes. Up to step $\tau+1$ the error is $x(1-tg)$. At step $\tau+2$ it first exceeds that line by $g^2x$, because the delayed value is now $(1-g)x$. This first departure identifies the lag. If all $N$ updates stay on the line, exactly the lags $\tau\ge N-1$ remain possible. Even perfectly measured values cannot separate them yet.

For $g>0$ and $0<\kappa<1$ the magnitude contracts by a factor at most $\max(1-g,\kappa)$ even at lag zero. Indeed the retained values start equal. Inductively the delayed value has the current sign and at least the current magnitude. A proposal retaining the sign therefore has magnitude at most $(1-g)|e_t|$. The reset covers every other case. Zero stays zero. From a nonzero start, zero gain holds the error and negative gain increases its magnitude at every step.

**Equal static responses.** For symmetric blocks with entries $(A,C,D)=(3,-1,2)$ and $(9/2,-4,8)$, both $A-C^2/D=5/2$ and $-C/D=1/2$ agree. Under unit mobility, solving $\dot y=-Dy-Cx$ and substituting in $-Cy$ gives the initial term $-Ce^{-Dt}y(0)$ and convolution kernel $C^2e^{-Dt}$. The kernels $e^{-2t}$ and $16e^{-8t}$ meet at $\log(16)/6$. Their logarithmic derivatives still differ, as do the conditional variances $1/D$ in the Gaussian precision model. The program evaluates the crossing in floating point.

At a singular covariance block $B$ the condition $v-BB^+v=0$ asks if $v$ belongs to the range. For the two-by-two matrix of ones, orthogonal projection replaces both entries by their mean. Inputs $(3,3)$ and $(3,4)$ give residuals $(0,0)$ and $(-1/2,1/2)$. Copying the first entry makes the same accept or reject decision but returns the wrong residual in the second case.

[Suites 45 and 46](../relative_perspectives/verify.py) exercise the control and timing calculations. [The clock tests](../tests/test_clock.py) follow the signed turns into the reports and check the exact origin limits independently.

---

### Theorem III.6 — Three-Trial Projective Möbius Inversion, Pivoted Thiele Fractions & Degree-$d$ Power Scaling
**Statement.**
1. Any non-degenerate homographic ratio $y = (ax + b)/(cx + d)$ is uniquely inverted at target $T$ from three distinct samples $(x_0, y_0), (x_1, y_1), (x_2, y_2)$ in one exact cross-ratio step:
   $$[y_0, y_1; y_2, T] = [x_0, x_1; x_2, x] \quad\Longrightarrow\quad x = \frac{Q_T x_1 - P_T x_0}{Q_T - P_T},$$
   where $P_T = (y_0 - y_2)(y_1 - T)(x_1 - x_2)$ and $Q_T = (y_0 - T)(y_1 - y_2)(x_0 - x_2)$, exposing exact pole $x_\infty$ ($T \to \infty$) and saturation asymptote $y_\infty$ ($x \to \infty$) in $\mathbb{P}^1(\mathbb{Q})$.
2. A reduced pole-free rational function $P/Q$ with degree bounds $p,q$ is uniquely determined by $p+q+1$ distinct finite samples. Mixed consecutive jets at distinct locations with total multiplicity at least $p+q+1$ also suffice. Reconstruction by exact homogeneous linear equations followed by reduction and validation works even with unattained degree bounds; a specific Thiele pivot procedure requires its own nonbreakdown proof.
3. For rational $w_j,c_j,T$ and positive integer $d$, put $A=\sum_j w_j c_j^d$. The entire rational solution set of $Ax^d=T$ is determined: if $A=0$, every rational $x$ works for $T=0$ and none otherwise. If $A\ne0$, reduce $T/A=N/D$ with $D>0$. A rational solution exists exactly when $|N|$ and $D$ are integer $d$th powers, with $N\ge0$ required for even $d$. For odd $d$ the sign is determined; for even $d$ a nonzero root has its negative as another solution. At zero there is only one root.

**Proof.** Cross-ratio preservation and the displayed homographic inversion follow by direct cross-multiplication, interpreted in projective coordinates when a denominator vanishes. For the rational reconstruction, solve $P-yQ=0$ at each finite sample; for consecutive jets at $a_i$ through order $m_i-1$, require $P-Qy_i=0$ modulo $(x-a_i)^{m_i}$ with $y_i$ its supplied truncated Taylor polynomial. The coefficient system is homogeneous linear. A true rational function supplies a nonzero solution; any nonzero solution has $Q\ne0$ since a polynomial $P$ of degree at most $p$ cannot have that many zeros counted with multiplicity. For two solutions where at least one is the true pole-free function, $P_1Q_2-P_2Q_1$ vanishes to the supplied total multiplicity and has degree at most $p+q$; it vanishes identically. Cancel common factors and verify the reduced candidate against every actual finite reading, rejecting poles and inconsistent input. The [exact mixed-jet implementation](https://github.com/TheCosmicPattern/notes/blob/main/verify/coalescing_nodes_divided_differences.py) includes the lower-degree and inconsistent cases. For the power problem, if $x=u/v$ with coprime integers $u,v$, $v>0$, then $u^d/v^d$ is already reduced, giving precisely the stated root test. Clearing only the denominators of $c_j$ need not make the trial value integral if the weights themselves are fractional. For instance $A=1/2,d=2,T=1$ gives $x^2=2$ and no rational solution, whereas $A=0,T=0$ admits all rationals. $\blacksquare$

*Failing twin:* 2-trial linear secant misses the pole $5/2$ and saturation $3/2$ of $(3x + 2)/(2x - 5) = 25/4$. (*Verified:* `projective_mobius_aha`, `thiele_rational_aha`, `homogeneous_power_aha` — Suite `50`.)

---

### Theorem III.7 — $2^k - 1$ Operator Cube, Curved 2-Jet Acceleration Inversion & Two-Plane Optical Curl
**Statement.**
1. Perturbing a $k$-factor noncommutative product $\prod_{i=1}^k (A_i + \Delta A_i) - \prod_{i=1}^k A_i$ expands exactly into all $2^k - 1$ nonempty subset interactions $\sum_{\varnothing \neq M \subseteq \{1..k\}} T_M$ (`7` directions at $k = 3$), paired with Boolean Möbius polarization $\Xi_S = \sum_{T \subseteq S} (-1)^{\lvert S \setminus T \rvert} F(T)$.
2. Under a smooth coordinate chart $y = \Phi(x)$ with Jacobian $J = D\Phi(x)$ and second-derivative bilinear map $K[v, v] = D^2\Phi(x)[v, v]$, velocity and acceleration transform as $w = J v$ and $b = J a + K[v, v]$, forcing exact acceleration inversion $a = J^{-1}(b - K[J^{-1} w, J^{-1} w])$ (subtracting $K[v, v]$ **before** applying $J^{-1}$).
3. For symmetric matrices $U_1,U_2$ on two thin optical planes let $A=I-U_1-U_2+bU_2U_1$. Then $A-A^T=b[U_2,U_1]$. A nonzero signal needs both nonzero separation and noncommuting deflections.

**Proof.** Distributing the product over $\{A_i, \Delta A_i\}$ produces one term per subset $M \subseteq \{1..k\}$; subtracting $M = \varnothing$ leaves $2^k - 1$ terms. Differentiating $y(t) = \Phi(x(t))$ twice by the chain rule gives $\dot{y} = J \dot{x}$ and $\ddot{y} = J \ddot{x} + K[\dot{x}, \dot{x}]$; solving for $\ddot{x}$ yields $J^{-1}(\ddot{y} - K[\dot{x}, \dot{x}])$. For symmetric $U_1, U_2$, $(A - A^T) = b(U_2 U_1 - U_1^T U_2^T) = b[U_2, U_1]$. $\blacksquare$

*Failing twin:* Applying naive $J^{-1} b$ drops $J^{-1} K[v, v]$; additive thin-lens sums drop $b[U_2, U_1]$; frozen detectors return `0` on $y = x^2$ across `0 -> 1`. (*Verified:* `noncommutative_operator_cube`, `multilinear_boolean_cube_polarization`, `invert_2jet_curved_chart_and_contacts` — Suite `51`.)

---

### Theorem III.8 — Rational Cayley $\mathrm{SO}(3,\mathbb{Q})$ Parametrization, Abelian-Blind Loops & Alternate-Tree Fault Recovery
**Statement.**
1. For every rational Gibbs vector $u \in \mathbb{Q}^3$ with skew matrix $[u]_\times$, the float-free Cayley transform
   $$R(u) := (I + [u]_\times)(I - [u]_\times)^{-1} \in \mathrm{SO}(3, \mathbb{Q})$$
   is strictly orthogonal with $\det R(u) = +1$, and recovers $u$ from any $R$ with $\det(I + R) \neq 0$ via $[u]_\times = (R - I)(R + I)^{-1}$.
2. On a directed graph with edge matrices $T_e \in G$ ($\mathrm{SO}(3,\mathbb{Q})$ or $\mathrm{Aff}(1,\mathbb{Q})$) and rooted spanning forest $F$ giving vertex gauges $g_v$, each chord $c = (u, v)$ carries loop holonomy $H_c := g_v^{-1} T_c g_u$. Loops such as `[Rx(90), Ry(90), Rx(-90), Ry(-90)]` have zero abelian vector sum `(0, 0, 0)` yet nonzero holonomy $H_c \neq I_3$.
3. For an identified single faulty edge in a connected graph with no bridges, deleting it leaves enough exact edge readings to reconstruct its true value; the $K_4$ demonstration also works when the position is unknown. In general, **unknown** faults on at most $w$ edges of a connected graph are uniquely correctable for every coherent group-valued edge assignment if and only if every nontrivial vertex cut has more than $2w$ edges (for a nontrivial group and at least two vertices).

**Proof.** Since $[u]_\times^T=-[u]_\times$ commutes with $(I\pm[u]_\times)^{-1}$, direct multiplication gives $R^T R=I$ and $\det R=\det(I+[u]_\times)/\det(I-[u]_\times)=1$. If a single faulty edge is identified, every other edge is coherent, and any path remaining after its deletion computes the missing relative group element. For unknown faults, give the coherent assignments the form $T_{uv}=g_vg_u^{-1}$ with $g_v\in G$. Any two candidates each differing from the observations on at most $w$ edges must coincide on the graph after removing the union of their two fault sets. When all cuts exceed $2w$ this graph is connected; multiplying along its paths gives the exact same relative group elements across the entire graph, so the candidates are identical on every edge. This does not require commutativity. Conversely, across a cut of at most $2w$ choose one coherent assignment all identity, and another with vertex labels equal to a fixed nonidentity group element on one side and identity on the other. Exactly the cut edges differ. Choose the observed readings to agree with different candidates on portions of the cut of size at most $w$ each. Both candidates are then admitted and neither can be excluded from those readings. For example a triangle permits two different coherent assignments under one unknown edge fault even though it is two-edge-connected. One can reconstruct when the cut condition holds by considering all deletion sets of size at most $w$, testing consistency of the remaining readings around cycles and completing each coherent assignment; all successful completions agree. A spanning tree may implement the calculation but is not a hypothesis on the actual relations. $\blacksquare$

**Can two active loops name a repair that does not exist?** On $K_4$ let links 01, 02, 03 and 23 read the identity. If links 12 and 13 both read a scale of 2, replacing 01 by 1/2 restores consistency. If 13 reads 3 instead, the same loops are active. Repairing 01 would require it to equal both 1/2 and 1/3. The single-fault report excludes that observation. On a bridge there is no loop to distinguish a healthy reading from a fault. The report lists such edges even when all loops close.

The rotation loop in part 2 has a measured Gibbs sum of zero. A loop containing the stretch $\mathrm{diag}(2,1/2,1)$ has a matrix product and determinant, but no Gibbs sum: the stretch changes lengths. A half-turn preserves lengths and orientation but lies outside this coordinate chart. The graph report retains the product in each case. Its `additive_loop_sum` is null wherever the comparison is unavailable.

For affine maps, follow the loop $1\to2\to0\to1$ with successive maps $x-2$, $x$, $2x+2$. Their individual translations sum to zero. Store the last edge backwards as $x/2-1$. The walk still uses $2x+2$, so `affine_path_translation_sum` remains zero. By contrast, `additive_loop_sum` signs the stored translation coefficients directly and gives $-2-(-1)=-1$. The flag `abelian_blind_curvature_detected` checks `additive_loop_sum`. The actual composite around the walk is $2x-2$; referred to the spanning-tree root at vertex 0, its matrix acts as $2x$. Neither sum substitutes for matrix composition. (*Verified:* Suite `52` and `tests/test_bounded_graph.py`.)

---

### Theorem III.9 — Positional Radix as Check Matrix & $K \ge 4$ Multi-Eye Sightline Error Correction
**Statement.**
1. Positional representation of any signed integer $x \in \mathbb{Z}$ in radix $b \ge 2$ obeys the sectioned check $\mathcal{H}_b(d, q_L; x) := x - \sum_{j=0}^{L-1} d_j b^j - q_L b^L = 0$ with carry 2-cocycle $d_j(x+y) = d_j(x) + d_j(y) + c_j - b c_{j+1}$, and infinite two's-complement check $H_\infty(x+y) \oplus H_\infty(x) \oplus H_\infty(y) = H_\infty(C(x, y))$.
2. Observing a 3D point $(X, Y, Z)$ from $K \ge 4$ calibrated pinhole viewpoints at distinct baselines $B_1, \dots, B_K$ defines triple epipolar checks
   $$s_{ijk} := (B_k - B_j) u_i - (B_k - B_i) u_j + (B_j - B_i) u_k = 0 \qquad \bigl(u_m = (X - B_m)/Z\bigr),$$
   where the image coordinates are normalized by the focal length and $Z\ne0$. A nonzero error in one horizontal measurement can be located and corrected when at least four distinct baselines remain visible. After correction, two horizontal readings recover $Z=(B_j-B_i)/(u_i-u_j)$ and $X=B_i+Zu_i$. Recovering $Y$ also requires a vertical reading $v=Y/Z$. Every $Y$ gives exactly the same horizontal observations.

**Proof.**
1. Direct Euclidean expansion of $x = \sum d_j b^j + q_L b^L$ and carry propagation $d_j(x) + d_j(y) + c_j = d_j(x+y) + b c_{j+1}$ establish both identities.
2. The horizontal readings lie on one affine line as functions of baseline. Two different affine lines agree at most once, and two with different slopes can meet at any chosen baseline. Their minimum distance on $V\ge2$ visible baselines is therefore $V-1$. Substitution makes every healthy triple vanish. Every triple containing the lone faulty index $c$ has residual $\mathrm{coeff}_c\,e_c\ne0$, since the other baselines differ. Four visible views distinguish the index and the signed error. Three views detect inconsistency but admit competing repairs. Two views have no triple check. $\blacksquare$

In the four-camera example, two simultaneous faults exceed the single-fault guarantee. Errors $+1$ on camera 0 and $+6/7$ on camera 1 admit a different one-fault explanation at camera 2. In the separate two-object example, the first two cameras admit two false correspondences and the third excludes both. Those counts depend on the objects and the baselines. (Suite `54` and `test_visible_camera_evidence`.)

---

### Theorem III.10 — Square-Root-Free Jacobi Bond-Flux Chain, Sturm Three-Count Timing & Jacobi–Thiele Pole Isomorphism
**Statement.** Given any symmetric finite atomic measure $\mu = \sum_{j=1}^M \frac{w_j}{2}(\delta_{+x_j} + \delta_{-x_j})$ ($x_1 > \dots > x_M > 0$, $w_j > 0$, $\sum w_j = 1$):
1. The square-root-free monic orthogonal recurrence $p_{n+1}(t) = t p_n(t) - b_n p_{n-1}(t)$ ($b_n = h_n / h_{n-1}$) terminates at $p_{2M}(t) = \prod_{j=1}^M (t^2 - x_j^2)$, with bond flux $f_k(a) := a p_k(a) p_{k-1}(a) / h_{k-1}$ obeying exact site population $f_k + f_{k+1} = a^2 p_k(a)^2 / h_k$, reciprocal Stieltjes sum $\sum_{k=1}^n 1/f_k(a) = q_n^{(2)}(a)/(a p_n(a))$, and three-count timing $K(a) = z_n(a) + g_n(a) + t_n(a)$ (keeping unresolved tail $t_n$ explicit).
2. **How many readings determine the poles?** Let $L(u)=\sum_{j=1}^M w_j/(u-x_j^2)$ with the positive weights summing to one. Given only exact scalar readings at fixed distinct arguments away from the poles, **$2M-1$ suffice** among such transforms with $M$ known. No fixed choice of $2M-2$ arguments suffices in general. For a single pole, $x_1^2=u-1/L(u)$. [Other readings from the same record](#what-if-we-already-have-the-other-readings) can remove the need to sample $L$ at all.

**Proof.** The monic product over the $2M$ sites vanishes on the support and terminates the chain. In the bond identity take $1\le k<2M$ and use $a p_k=p_{k+1}+b_k p_{k-1}$. For the reciprocal sum assume the displayed denominators are nonzero. The identity $q_k^{(2)}p_{k-1}-q_{k-1}^{(2)}p_k=h_{k-1}$ telescopes after division by $a p_k p_{k-1}$. Pairing the two signs of each site gives $L(a^2)=q_{2M}^{(2)}(a)/(a p_{2M}(a))$ away from the poles and zero.

Write $L=P/Q$ with $Q$ monic of degree $M$. Each pole has nonzero weight. Since the weights sum to one, $P$ is monic of degree $M-1$. Cross-multiplication of two candidates cancels the leading terms, leaving degree at most $2M-2$. Thus $2M-1$ agreements force identity. Solve the linear equations $P(u_i)=L(u_i)Q(u_i)$ with the leading coefficients fixed, then validate every reading, pole and residue. Without the known total the general bound from III.6 is $2M$.

**Try to omit one reading.** Pick $2M$ distinct positive integer squares $s_i$ larger than all the proposed $2M-2$ arguments $u_k$. Form
$$R(u)=\frac{\prod_k(u-u_k)}{\prod_i(u-s_i)}.$$
The residues alternate in sign because the numerator is positive at each pole and the derivative of the denominator alternates there. They sum to zero since $R$ decays as $1/u^2$. Splitting the positive and negative parts and dividing by their common mass gives two positive normalized $M$-site transforms with disjoint poles. They agree at every proposed argument. The example is rational for rational arguments. $\blacksquare$

For $M=2$, try poles $(1,9)$ with weights $(7,165)/172$ against poles $(4,16)$ with weights $(35,51)/86$. At $-1$ and $-2$ both return $-5/43$ and $-13/129$ respectively. Predict the next value before reading the test.

```python
from fractions import Fraction

def transform(poles, counts, u):
    return sum(Fraction(n, u - x) for x, n in zip(poles, counts)) / sum(counts)

left = [transform((1, 9), (7, 165), u) for u in (-1, -2, -3)]
right = [transform((4, 16), (35, 51), u) for u in (-1, -2, -3)]
assert left[:2] == right[:2] == [Fraction(-5, 43), Fraction(-13, 129)]
assert (left[2], right[2]) == (Fraction(-31, 344), Fraction(-73, 817))
```

These are arguments of the rational function in $u$. For positive square arguments choose the poles above them as in the construction. The [bridge](../relative_perspectives/geometry.py) instead chooses its sampling range from the largest magnitude. It uses $2M+1$ values for interpolation, with a linear solve if needed, and compares a further value by the Jacobi recurrence. The two calculations start from the **same** empirical atoms. They check arithmetic. They cannot detect an occurrence omitted from both.

#### Recover six unknowns with three more readings

Keep the six coefficients $(1,-2,3,1,-2,3)$. After a full cyclic measurement, **exchange the first two coefficients and read shifts 0, 1 and 2**. These three numbers finish the recovery. Moving every coefficient one place together adds no information.

Here a reading at shift $j$ is $\sum_x r_{(x+j)\bmod n}v_x$. The same unknown vector $v$ participates throughout. The first six readings determine the three opposite sums. Indeed the three distinct rows on those sums have determinant of magnitude 38. So the remaining uncertainty is $(a,b,c,-a,-b,-c)$. On that difference the three exchanged rows give

$$3(b-a),\qquad 3(a+c),\qquad 3(b-c).$$

Vanishing forces $a=b=c=-a$, hence zero. Shifts three apart give opposite answers on this uncertainty. Exactly eight triples work, one choice from each of the three opposite pairs. Fewer than three scalar readings cannot remove three free dimensions. If only whole passes are available, one further pass is necessary and sufficient.

```python
from exact_residuals import PRCTWhole, rref_fraction

mask = (1, -2, 3, 1, -2, 3)
plan = PRCTWhole.unfold(mask)["unfolding_rounds"][1]["summary"]["swap_example"]
i, j = plan["positions"]
second = list(mask)
second[i], second[j] = second[j], second[i]
rows = [mask[k:] + mask[:k] for k in range(6)]
rows += [second[k:] + second[:k] for k in plan["extra_shifts"]]
readings = [18, 20, 4, 18, 20, 4, 21, 5, 7]
print(rref_fraction(rows, readings)["particular"])  # 1, 2, 3, 4, 5, 6
```

**Why did position matter?** Replace the mask by $(-1,2,-3,1,2,3)$. The total is still 4. Every indexed square, both spectral weightings and the poles $9,4,1$ agree. Now the first pass has rank six. No second measurement is needed. The distinction is already in the signed steps.

Write $R(z)=\sum r_jz^j$. Close the adjacent differences by appending minus their sum. At each $n$th root of unity the resulting polynomial is $(z^{-1}-1)R(z)$. Thus the differences alone determine every nonconstant frequency lost by this measurement. Only the constant mode needs the zero status of the total. Cyclic shifts multiply the response at each frequency by phases, and the plus convention reverses the frequency index. The Fourier basis is invertible, so rank is the number of nonvanishing responses. The first mask loses orders 2 and 6. The floor mask $(0,0,0,1,1,1)$ loses order 3. Their lengths agree but a remedy derived for the floor mask needs a new argument here.

**Which exchanges work?** A nonzero transfer between positions separated by $k$ changes the polynomial by a nonzero multiple of $z^j(1-z^k)$. An exchange is such a transfer precisely when the entries differ. A second full pass supplies every missing frequency exactly when **no lost order divides $k$**. A lost constant survives every transfer. Changing one coefficient alone restores all lost frequencies if that intervention is available. For arbitrary permitted linear measurements restrict the new rows to the common kernel of **all** existing readings. Select a basis there to recover the vector, or stop when the requested linear functional lies in their span. A difference in the remaining kernel proves necessity.

#### What if we already have the other readings?

In `analyze-residuals` the roles change. Here $r$ is the observed sequence. Keep its indexed pressure $p_i=nr_i-\sum r_j$ and hide the sequence, its sum and mean. The only possible entries are $r_i=c_i+t$ with $c_i=p_i/n$ and a common unknown mean $t$. Put $V=\sum c_i^2/n$. The same record supplies weights $w_i=1+r_i^2/(V+t^2)$ when the energy is positive. At zero energy the program gives all ones.

**Two indexed weights suffice whenever there are at least three distinct levels.** Take one occurrence at each of the two lowest levels $x<y$ of $c$. Each weight gives the quadratic

$$(2-w_i)t^2+2c_i t+c_i^2-(w_i-1)V=0.$$

If different means $t,u$ agree at a level $c$, cross-multiplication and cancellation give $(t+u)(V-c^2)+2c(V-tu)=0$. For $u=-t$ this requires $c=0$. Otherwise two distinct shared levels would have product $-V$. Yet the average of $(c_i-x)(c_i-y)$ is $V+xy>0$ because there is a higher level and none between the two. No transform sample is required.

**With only two levels, neither complete report need suffice alone.** For $(1,2)$ the pressure is $(-1,1)$. The normalized spectrum also fits $(-2,-1)$. The indexed weights also fit $(-1/3,2/3)$. Only the first vector fits both reports with that pressure.

Try `python3 -m exact_residuals analyze-residuals 1,2 --json`. Under `means_from_pressure_and_weights` both $1/6$ and $3/2$ survive. Move the first weight to the other position in the last calculation below, leaving out the second weight. Now the spectrum and that one weight pick out $-3/2$ instead.

```python
from fractions import Fraction as F
from exact_residuals import indexed_residual_means

p = (-1, 1)
weights = [(0, F(7,5)), (1, F(13,5))]
atoms = [(2, F(1,2)), (1, F(1,2))]
print(indexed_residual_means(p, weights=weights))               # 1/6 and 3/2
print(indexed_residual_means(p, atoms=atoms))                   # -3/2 and 3/2
print(indexed_residual_means(p, weights=weights, atoms=atoms))  # 3/2
```

For the largest reported magnitude $X$, the mean must be $X-\max c$ or $-X-\min c$. Try both against every retained count. The bridge excludes zeros, keeps the six largest distinct magnitudes if necessary and normalizes over **retained occurrences**. Supply `truncated=True` only when smaller magnitudes were dropped. In contrast, the series Jacobi calculation uses count times magnitude squared and runs for one through six distinct nonzero magnitudes. Its $h_0=n(V+t^2)$ fixes $t^2$. One weight at any nonzero $c_i$ then fixes $t$, even if every pole was withheld. At constant nonzero input even the absolute magnitudes leave the sign free. A signed total would fix the mean immediately.

For rational poles, clearing denominators of the monic polynomial gives integer leading coefficient $D$. A reduced rational root has denominator dividing $D$. The [root calculation](../relative_perspectives/_core.py) therefore uses Sturm counts on intervals $(l/D,r/D]$ of the square-free part, starting outside the Cauchy root bound. At width $1/D$ only the right endpoint can be a rational root. Test it exactly and divide the original polynomial repeatedly to obtain its multiplicity. An irrational root in the same interval supplies no extra rational candidate.

The [tests](../tests/test_indexed_residuals.py) move a weight to another index, repeat it, contradict it and vary the mask through all 90 arrangements. A changed index can reverse the recovered sign. Keep the correspondence to the same vector before joining reports.

---

### Theorem III.11 — Nine Exact $\mathbb{Z}/\mathbb{Q}$ Harmonic Perspective Laws
**Statement.** Over exact integer/rational arithmetic, nine geometric perspective laws hold simultaneously (laws 1, 2, 3, 6, and 9 with computed failing twins; laws 4, 5, and 7 as worked witnesses; law 8 as its own contrast):
1. **Overlapping Gluing & Loop Flip:** Consistent local flat views satisfy $\tau_{\gamma\beta} \circ \tau_{\beta\alpha} = \tau_{\gamma\alpha}$ on triple overlaps; handoff sign products $\prod \mathrm{sgn}\det J_{\beta\alpha} = \pm 1$ detect one-sided twists.
2. **Flat-View Stretch Tensor ($M = g^{-1} J^T J$):** Relative stretch $M$ separates size ($\det M$), shape defect ($M - \frac{\mathrm{tr}\, M}{d} I_d$), and distance defect ($M - I_d$); keeping both shape and size forces $M = I_d$ (already flat).
3. **Three Complementary Views of $S^2(\mathbb{Q})$:** Opposite-pole stereographic views $(x,y,z) = (\frac{2u}{1+r^2}, \frac{2v}{1+r^2}, \frac{r^2-1}{1+r^2})$ glued by inversion $(u/r^2, v/r^2)$ with $\lambda^2 = 4/(1+r^2)^2$; central straight-path view $(x/z, y/z)$ tearing at $z = 0$; equal-area wrapping ($\det M = 1$).
4. **Which turns can the endpoints hide?** For period $P>0$ the [clock](#can-one-clock-explain-every-arrival) takes the nearest turn, rounding ties up. This leaves a shortest displacement in $[-P/2,P/2)$. Adding $kH(u)$ turns to a trajectory, with $k$ integral and $H(u)=6u^5-15u^4+10u^3$, preserves the wrapped endpoints, their velocities and their accelerations.
5. **Corner-Gap Balance & Dual Swap:** Measuring full circle as `1` turn, $\sum_v (1 - \sigma_v) = \chi = V - E + F$, conserved identically under face-vertex swap $(V^*, E^*, F^*) = (F, E, V)$.
6. **Sightline Crossing & Blind Ring:** Two sightlines fix a point iff $\det[d_0, d_1] \neq 0$; three-landmark angle sightings fail strictly on the circumcircle $\det[x_i^2 + y_i^2, x_i, y_i, 1] = 0$.
7. **Moving weights.** With $\sum w_i=1$ and $\sum\dot w_i=0$, $\dot b=\sum_i w_iv_i+\sum_i\dot w_i(x_i-b)$. Among unrestricted rational weights and rates the remaining dimension at a feasible contact is $2N$ minus the rank of the joint equations below. The value $2N-2-2d$ requires full row rank.
8. **Boundary-Drawing Majority Reversal:** Regrouping `9` fixed occurrences (`4/9` global share) into two transverse `3`-zone partitions flips regional majorities (`2–1` vs. `1–2`) with zero underlying change.
9. **Spanning-forest agreement.** With invertible maps along the edges and inverse maps on reversal, all parallel routes agree exactly when each fundamental chord loop acts as the identity. Partial maps need a separate comparison of the domains where both routes exist.

**Proof.** Each of the nine laws follows directly by exact rational algebra:
1. On $U_\alpha \cap U_\beta \cap U_\gamma$, $\tau_{\gamma\beta}(\tau_{\beta\alpha}(p)) = (\varphi_\gamma \circ \varphi_\beta^{-1})(\varphi_\beta \circ \varphi_\alpha^{-1}(p)) = \varphi_\gamma(\varphi_\alpha^{-1}(p)) = \tau_{\gamma\alpha}(p)$; multiplying Jacobians around a closed chart loop multiplies $\mathrm{sgn}\det J_{\beta\alpha} \in \{\pm 1\}$.
2. If $M = \lambda I_d$ (zero shape defect) and $\det M = \lambda^d = 1$ (zero size defect) on positive-definite $M$, then $\lambda > 0$ forces $\lambda = 1$, hence $M = I_d$.
3. Direct squaring verifies $(2u)^2 + (2v)^2 + (r^2 - 1)^2 = (1 + r^2)^2$ ($r^2 = u^2 + v^2$), and replacing $(u, v)$ by $(u/r^2, v/r^2)$ negates $z$ while fixing $(x, y)$.
4. Subtracting $P\lfloor x/P+1/2\rfloor$ leaves a remainder of magnitude at most $P/2$. A whole turn cannot shorten it. At $P=360$, steps $-180$ and $180$ both leave $-180$, with turn counts 0 and 1. Choosing the other tied representative would shift each count down by one. For the added motion, $H(0)=0$, $H(1)=1$ and both $H'(u)=30u^2(1-u)^2$ and $H''(u)=60u(1-u)(1-2u)$ vanish at both endpoints.

   <a id="interior-phases"></a> **What does a look inside recover?** Compare with the same known reference in turns. At $u=1/2$ the added phase reveals parity, since $H(1/2)=1/2$. At $1/3$ it gives $17k/81$ modulo one. Together they determine $k$ modulo 162. In general each reduced denominator of $H(u)$ must divide the difference between rival turn counts, and their least common multiple suffices for every rational sample in a finite list. Adding the reflected sample at $2/3$ gains nothing since $H(1-u)=1-H(u)$. The signed velocity difference at the midpoint, measured per unit $u$, gives $15k/8$ and recovers $k$ exactly. A change of clock requires its rate too.
5. Each $k$-gon face contributes $(k - 2)/2$ full turns of interior angles; summing across all $F$ faces using $\sum k_f = 2E$ gives $\sum_v \sigma_v = E - F$, hence $\sum_v(1 - \sigma_v) = V - E + F = \chi$, unchanged by $(V, E, F) \mapsto (F, E, V)$.
6. Four planar points $(x_i, y_i)$ satisfy a nontrivial circle/line equation $a(x^2 + y^2) + bx + cy + d = 0$ iff the $4 \times 4$ matrix $[x_i^2 + y_i^2,\, x_i,\, y_i,\, 1]$ is singular ($\det = 0$).
7. Imposing $\sum w_i = 1, \sum \dot{w}_i = 0, \sum w_i x_i = b \in \mathbb{Q}^d, \sum (w_i v_i + \dot{w}_i x_i) = \dot{b} \in \mathbb{Q}^d$ imposes $2 + 2d$ linear equations on $2N$ rational unknowns $(w, \dot{w})$, leaving exact kernel dimension $2N - 2 - 2d$ whenever rows have full rank (`4` at $N = 5, d = 2$).
8. On the `3x3` binary grid `((1,1,0), (1,0,1), (0,0,0))` (`4/9` total ones), row grouping gives counts `(2, 2, 0)` (`2–1` majority of `1`s) while column grouping gives `(2, 1, 1)` (`1–2` minority of `1`s).
9. Fixing a spanning forest $T$ uniquely defines a tree route between any two connected nodes; any parallel route differs from the tree route by a product of fundamental chord loops, so all parallel routes agree iff every chord loop closes. $\blacksquare$

*Failing twins:* Non-conformal stretch fails shape defect; off-ring point `(6, 6)` breaks circumcircle determinant `0`; swapped gluing order breaks triple cocycle. (*Verified:* `verify_nine_harmonic_perspective_laws`, `analyze_flat_view_stretch`, `check_three_landmark_blind_ring`, `compute_moving_anchor_weight_kernel` — Suites `62, 64, 65`.)

---

### Theorem III.12 — Two Blind Moment Towers, Neighbor-Gap Equipoise ($e = 2gR$), One-Way Continuous Seam & Cauchy–Binet Hankel Law
**Statement.**
1. **Which positions and weights can the two moment towers discern?** For distinct real positions with nonzero real weights, and nonreal positions with nonzero conjugate weights at conjugate positions, let $m$ count actual occupied positions and let $H_n^{(s)}=(\sum_r w_r t_r^{i+j+s})_{i,j<n}$, $s=0,1$. For $n\ge m$, the real inertia of $H_n^{(s)}$ is exact: each real position contributes the sign of $w_jt_j^s$ (zero included); each nonreal conjugate orbit contributes one positive and one negative direction; the remaining $n-m$ directions are zero. Thus both matrices are positive semidefinite precisely for positive weights at nonnegative real positions. Checking a determinant alone misses any even number of negative directions. With unknown support, the [positive Stieltjes rank certificate](https://github.com/TheCosmicPattern/notes/blob/main/notes/B3_SYMPY_CONFLUENT_AUDIT.md#positive-support-without-a-supplied-pole-count) instead derives actual finite support from irregular readings when a positive Gram kernel occurs; the two-tower test does not warrant a finite-support premise on its own.
2. **Neighbor-Gap Equipoise vs. the Rest & Closed Meeting-Time Law:** For any polynomial $F(x) = (x - a)(x - b)\prod_{k \neq a,b}(x - x_k)$ with simple rational roots ($a < b$, $\Delta = b - a$, $g = (\Delta/2)^2$), external rest $R := \sum_{k \neq a,b} ((a - x_k)(b - x_k))^{-1}$ obeys the exact source-only identity (listing **zero** external roots):
   $$e := 2 g R = 1 - \frac{\Delta}{4}(v_b - v_a), \qquad v(r) := \frac{F''(r)}{F'(r)}, \qquad \frac{dg}{d\tau} = 2(1 - e) = 2 - 4 g R.$$
   Holding $R$ at its $\tau = 0$ value integrates $dg/d\tau = 2 - 4gR$ to $g(\tau) = \frac{1}{2R}(1 - (1 - e)e^{-4R\tau})$, giving closed meeting time
   $$\tau^* = \frac{\ln(1 - e)}{4 R} = \frac{g}{2 e}\ln(1 - e) \quad (e < 1; \text{ no meeting for } e \ge 1, \text{ governed by exact rational closure margin } 1 - e),$$
   reducing to the free value $-g/2$ as $e \to 0$ when the dispersed rest $R$ is dropped. Between two heat times $0 \to \tau$, relaxing each initial zero to the nearest surviving zero defines the **two-time landing map** — a lossless split $(q, s, r)$ across time where the landing is the reading, each collected block is a tie fiber, and start-time dependence is the section shift.
3. **One-Way Continuous Signed-Zero Seam (`g -> 0+` vs. `g -> 0-`):** Under backward heat evolution $(\partial_\tau + \partial_{xx}) P_\tau = 0$, $P_\tau(x) = (x - c)^2 - g(\tau)$ with $g(\tau) = g_0 + 2\tau$ passes smoothly through $g = 0$ with constant slope $dg/d\tau = +2 > 0$ and $e = 2 g R = 0$ identically at $g = 0$ regardless of all external roots — joining real roots ($g > 0$, `+0`) and conjugate pairs ($g < 0$, `-0`) across a tear-free one-way seam.
4. **Cauchy–Binet Substance $\times$ Relation Determinant:** For any weighted atoms $\{(t_j, w_j)\}$:
   $$\det H_n^{(0)} = \sum_{\lvert S \rvert = n} \Bigl(\prod_{j \in S} w_j\Bigr) \prod_{i < j \in S} (t_i - t_j)^2.$$
   Positive real atoms keep every term positive; an off-axis conjugate pair $a \pm ib$ contributes exact negative squared difference $(2ib)^2 = -4b^2$, flipping $\det H_n^{(0)} < 0$ strictly when off-axis relations outweigh the real surplus (exact witness: real `(0, 10)` + conjugate `5 ± ib` gives $\det H_2 = 200 - 8 b^2$, `+72` at $b = 4$ vs. `-88` at $b = 6$).

**Proof.**
1. Use the Vandermonde factorization of (4), retaining real columns for real positions and replacing the columns belonging to each nonreal conjugate orbit by the real and imaginary parts $u,v$ of one column. Over the reals this column family is independent for $n\ge m$: its complexification differs from the independent Vandermonde columns by an invertible change of coordinates. Write $w_jt_j^s=c+id$ for a nonreal column's effective weight. Its actual real contribution is
   $$2c(uu^T-vv^T)-2d(uv^T+vu^T)=[u\ v]\begin{pmatrix}2c&-2d\\-2d&-2c\end{pmatrix}[u\ v]^T.$$
   This block has eigenvalues $\pm2\sqrt{c^2+d^2}$, irrespective of phase. A real position has the scalar block $w_jt_j^s$. Extend the independent real column family to a basis; congruence gives exactly the stated inertia with $n-m$ additional zero directions. Consequently two negative real positions with positive weights give positive determinants in both full towers but fail positive semidefiniteness of the shifted tower. An occupied position at zero instead leaves the unshifted rank intact and removes one direction from the shifted rank. For $n<m$ the independent-column argument is unavailable; the [sharp positive-mixture certificate](https://github.com/TheCosmicPattern/axioms/blob/main/axioms/residual_closure.md#when-finitely-many-readings-exclude-every-additional-positive-participant) supplies a different test where the actual measurement law and positivity permit it.
2. Logarithmic differentiation at any simple root $r$ gives $v(r) = F''(r)/F'(r) = 2\sum_{j \neq r} \frac{1}{r - x_j}$. Subtracting $v_a$ from $v_b$:
   $$v_b - v_a = \frac{4}{\Delta} + 2\sum_{k \neq a,b}\Bigl(\frac{1}{b - x_k} - \frac{1}{a - x_k}\Bigr) = \frac{4}{\Delta} - 2\Delta \sum_{k \neq a,b} \frac{1}{(a - x_k)(b - x_k)} = \frac{4}{\Delta} - 2\Delta R.$$
   Multiplying by $\Delta/4$ gives $\frac{\Delta}{4}(v_b - v_a) = 1 - \frac{\Delta^2}{2} R = 1 - 2 g R = 1 - e$, hence $e = 1 - \frac{\Delta}{4}(v_b - v_a)$ identically. Solving the linear constant-$R$ ODE $dg/d\tau + 4Rg = 2$ with $g(0) = e/(2R)$ yields $g(\tau) = \frac{1}{2R}(1 - (1 - e)e^{-4R\tau})$, which vanishes iff $1 - e > 0$ at $\tau^* = \ln(1 - e)/(4R) = \frac{g}{2e}\ln(1 - e)$, converging to $-g/2$ as $e \to 0$.
3. Differentiating $P_\tau(x) = (x - c)^2 - g(\tau)$ yields $\partial_\tau P_\tau + \partial_{xx} P_\tau = -g'(\tau) + 2 = 0 \Rightarrow g'(\tau) = +2$; at $g = 0$, $e = 2(0)R = 0$ for every finite $R$.
4. Factor $H_n^{(0)} = V W V^T$ where $V_{ij} = t_j^i$ ($0 \le i < n$) and $W = \mathrm{diag}(w_j)$, and apply the Cauchy–Binet formula together with the Vandermonde determinant $\det(V_S) = \prod_{i < j \in S}(t_j - t_i)$. $\blacksquare$

*Failing twins:* Dropping source positivity leaves the signed-atom tie open; flipping the sign of $(v_b - v_a)$ breaks $e = 1 - \frac{\Delta}{4}(v_b - v_a)$ on every pair; increasing $b$ from `4` to `6` flips $\det H_2$ from `+72` to `-88`. (*Verified:* `verify_continuous_seam_and_hankel_substance_relation` — Suite `63`.)

---

### Theorem III.13 — Three Exact Cross-Face Bridges (Thiele–Seam–Hankel Discriminant, Rational Stretch–Curl Identity & Pointwise Shear $\Gamma_m = 0$)
**Statement.** Three cross-face bridges unite rational interpolation, continuous seams, Hankel positivity, flat-view geometry, and periodic deconvolution purely over $\mathbb{Z}/\mathbb{Q}$ with zero floating-point arithmetic and zero square roots:
1. **Can the observed poles tell us which parameter moved?** Fix rational $c>0$ and $g$, positive rational weights and known external poles $x_j^2$, all distinct. Require $Q_{\rm pair}(x_j^2)\ne0$ for every $j$, as the program does. In the squared variable the pair contributes equal weights $w_0/2$ at $(c\pm\sqrt{g})^2$, with complex conjugates for $g<0$. Thus
   $$L_g(u) = \frac{w_0\bigl(u - (c^2 + g)\bigr)}{Q_{\mathrm{pair}}(u)} + \sum_{j=1}^r \frac{w_j}{u - x_j^2}, \qquad Q_{\mathrm{pair}}(u) := u^2 - 2(c^2 + g)u + (c^2 - g)^2.$$
   - With the external poles known, divide their factors out of the recovered monic denominator. For $g\ne0$ this gives $Q_{\rm pair}$. The program uses $2(r+2)+1$ distinct pole-free arguments. The discriminant $16c^2g$ gives $g$ **when $c$ is known**. Otherwise the two parameters $c^2,g$ enter symmetrically. For example $(c,g)=(2,1)$ and $(1,4)$ both give poles 1 and 9 with exactly the same transform at every argument. At $g=0$ the pair reduces to one simple pole at $c^2$. Under the specified law $g'=2$ with fixed centre, the discriminant of the unreduced quadratic has derivative $32c^2$.
   - The top $u$-moment Hankel determinant ($M = r + 2$) factors identically over $\mathbb{Q}$ as
     $$\det H_M^{(u)} = \Bigl(\frac{w_0}{2}\Bigr)^2 \Bigl(\prod_{j=1}^r w_j\Bigr) \cdot \underbrace{16 c^2 g}_{\mathrm{disc}_u(Q_{\mathrm{pair}})} \cdot \Bigl(\prod_{j=1}^r Q_{\mathrm{pair}}(x_j^2)\Bigr)^2 \cdot \prod_{1 \le a < b \le r} (x_a^2 - x_b^2)^2,$$
     forcing $\mathrm{sgn}(\det H_M^{(u)}) = \mathrm{sgn}(\mathrm{disc}_u(Q_{\mathrm{pair}})) = \mathrm{sgn}(g)$ identically.
2. **Stretch and orientation.** With a positive definite source metric $g$, $M=g^{-1}J^TJ$ is unchanged by an orthogonal rotation of the output. The skew matrix $W=gJ-J^Tg$ vanishes precisely for $g$-self-adjoint $J$. In two Euclidean dimensions take $J=\begin{pmatrix}a&b\\c&d\end{pmatrix}$. Then
   $$\mathrm{tr}(J)^2 + \det(W) = \mathrm{tr}(M) + 2\det(J), \qquad (a - d)^2 + (b + c)^2 = \mathrm{tr}(M) - 2\det(J),$$
   These identities compare size, sign and skew response. Even all three measurements $(M,W,\det J)$ can agree for different maps. The identity and the half-turn $-I$ both give $(I,0,1)$. A single nonzero input with its signed output distinguishes them.
3. **Why Periodic Base-Shear Unblinding ($b' = b + m h$) Is Carry-Free (Pointwise $\Gamma_m = 0$ Bridge):** By Theorem III.1,
   $$\Phi_m((b + mh)r)(a) - \Phi_m(br)(a) = h r - \Gamma_m(br,\, mhr,\, a) = h r - \bigl(\Phi_m(br)(a) - \Phi_m(br)(\sigma_{mhr}(a))\bigr).$$
   Because $v = mhr$ is a multiple of $m$, cyclic shift $\sigma_{mhr}(a) = (a + mhr) \bmod m = a$ is the identity at every offset $a$, forcing **pointwise** $\Gamma_m(br, mhr, a) \equiv 0$ across all $m^2$ pairs $(r, a)$ (strictly stronger than period-sum cancellation $\sum_a \Gamma_m = 0$) and making $Y'_a - Y_a = h \sum_r r c_r$ exactly linear with zero carry distortion.

**Proof.**
1. Write $u_\pm = c^2 + g \pm 2c\sqrt{g}$ (or $c^2 + g \pm 2ic\sqrt{-g}$ for $g < 0$). Then $u_+ + u_- = 2(c^2 + g)$, $u_+ u_- = (c^2 + g)^2 - 4c^2 g = (c^2 - g)^2$, and $\frac{1}{u - u_+} + \frac{1}{u - u_-} = \frac{2(u - (c^2 + g))}{u^2 - 2(c^2 + g)u + (c^2 - g)^2}$, yielding $L_g(u) \in \mathbb{Q}(u)$ and $\mathrm{disc}_u(Q_{\mathrm{pair}}) = 4(c^2 + g)^2 - 4(c^2 - g)^2 = 16 c^2 g$. At $g = 0$, $Q_{\mathrm{pair}}(u) = (u - c^2)^2$ cancels $(u - c^2)$ against the numerator, dropping the reduced rational degree by `1`. Applying Cauchy–Binet to the $M$-atom $u$-Hankel matrix produces $(u_+ - u_-)^2 = 16 c^2 g$ times $\prod_j ((x_j^2 - u_+)(x_j^2 - u_-))^2 = \prod_j Q_{\mathrm{pair}}(x_j^2)^2$ times the remaining weights and real squared differences.
2. Expanding $(a + d)^2 + (b - c)^2 = a^2 + b^2 + c^2 + d^2 + 2(ad - bc) = \mathrm{tr}(J^T J) + 2\det(J)$ and $(a - d)^2 + (b + c)^2 = \mathrm{tr}(J^T J) - 2\det(J)$ establishes both identities identically over $\mathbb{Q}$.
3. Since $m \mid mhr$, $(a + mhr) \bmod m = a$ for every $a \in \{0..m-1\}$, so $\Gamma_m(br, mhr, a) = \Phi_m(br)(a) - \Phi_m(br)(a) = 0$ identically; multiplying by $c_r$ and summing over $r$ yields $Y'_a - Y_a = h \sum_r r c_r$ independently of $a$. $\blacksquare$

*Failing twins:* (1) Substituting wrong center $c + 1$ breaks $\mathrm{disc}_u = 16 c^2 g$ for every $g \neq 0$; (2) metric-only stretch $M = I_2$ cannot distinguish identity `[[1,0],[0,1]]`, rotation `[[3/5,-4/5],[4/5,3/5]]`, and reflection `[[3/5,4/5],[4/5,-3/5]]`; (3) a non-multiple shift $\delta$ ($m \nmid \delta$, with $m \nmid b$; e.g. $\delta = 1$ at $m = 6$, $b = 2$) preserves period-sum $\sum_a \Gamma_m = 0$ yet produces `12` nonzero pointwise carries $\Gamma_m \neq 0$, distorting individual bin differences. (*Verified:* `audit_spectral_seam_thiele_discriminant`, `analyze_flat_view_stretch`, `verify_shear_zero_gamma_bridge` — Suites `64, 65`.)

---

<a name="closure-calibration"></a>

## Part V — Face IV: Complete Proofs for Closure, Calibration Duality, Anti-Topography & 18 Safeguards

### Theorem IV.1 — Double-Annihilator Calibration, Cyclotomic Shunts (`N_d` vs. `R_d`), Type-Free Bilinear Profiling & Pairwise-Safe 3-Way Schur Failure
**Statement.**
1. For any linear calibration $A \ell = b$ over $\mathbb{Q}^n$, permitted changes $\ker(A)$ and indirect invariant tests $\mathrm{row}(A)$ satisfy exact double-annihilation $(\ker A)^\perp = \mathrm{row}(A)$ and $\mathrm{row}(A)^\perp = \ker(A)$. Arithmetically, period-6 factors $(A, B, C, D) = (b-1, b+1, b^2+b+1, b^2-b+1)$ satisfy $A+B+D = C$, $BD - AC = 2$, $(AC)(BD) = b^6 - 1$, and integral left-invertible $B_7 : \mathbb{Z}^4 \to \mathbb{Z}^7$ obeys $\mathrm{im}(B_7) \bmod 2 = \ker H_3$.
2. For every $d \ge 1$, the normalized cyclotomic shunt $N_d(X) := (\Phi_d(X) - \Phi_d(1))/(X - 1)$ lies strictly in $\mathbb{Z}[X]$ ($N_6(X) = X$, $P_6(b) + 1 = (b + 1)^2$), whereas raw shunt $R_d(X) := (\Phi_d(X) - 1)/(X - 1)$ equals $N_d(X) + (\Phi_d(1) - 1)/(X - 1)$ and lies in $\mathbb{Z}[X]$ iff $\omega(d) \ge 2$ (tearing at $d = 1$ and prime powers $d = p^a$).
3. Probing any black-box bilinear map $Q$ on unit impulses $(i, j)$ extracts type-free $(\mathrm{Eq}, \mathrm{Im}, \mathrm{Miss})$ without bitfield priors, exposing hidden control bits as strict image containments $\mathrm{Im}(A) \subsetneq \mathrm{Im}(B)$.
4. For correlation matrix $C_F = (1 - \rho) I_3 + \rho J_3$ at $\rho = -1/5$ and coupling $v^2 = 32/125$, every 2-way Schur complement is strictly positive ($+9/25 > 0$) while the 3-way Schur complement is strictly negative ($-7/25 < 0$) — an irreducible 3-way obstruction invisible to every pairwise check.
5. Moving pins obey $d_{i\mid q} = d_{i\mid p} - d_{q\mid p}$; moving frames $y = C_t x$ obey covariant derivative $D_t y = \dot{y} - (\dot{C}_t C_t^{-1}) y = C_t \dot{x}$; and the `5` defect families (`Biases, Canaries, Pitfalls, Cleaves, Shunts`) form an orthogonal basis of $\{0, 1\}^5$.

**Proof.**
1. By rank-nullity, $\dim \mathrm{row}(A) + \dim \ker(A) = n$ and $\mathrm{row}(A) \subseteq (\ker A)^\perp$, forcing equality; applying $(\cdot)^\perp$ twice returns $\ker(A)$. Direct expansion checks $A+B+D=C$, $BD - AC = 2$, and $H_3 B_7 \equiv 0 \pmod 2$.
2. By the factor theorem in $\mathbb{Z}[X]$, $(X - 1) \mid (\Phi_d(X) - \Phi_d(1))$ unconditionally; since $\Phi_1(1) = 0$, $\Phi_{p^a}(1) = p$, and $\Phi_d(1) = 1 \iff \omega(d) \ge 2$, the tear term vanishes iff $\omega(d) \ge 2$.
3. Every pair of impulses uniquely probes $Q(e_i, e_j)$ without assuming output encoding.
4. $C_F$ has positive eigenvalues $1 + 2\rho = 3/5$ and $1 - \rho = 6/5$. Every 2-subset gives $1 - 2 v^2/(1+\rho) = 1 - (64/125)/(4/5) = +9/25 > 0$, while the full triple gives $1 - 3 v^2/(1 + 2\rho) = 1 - (96/125)/(3/5) = -7/25 < 0$.
5. Differentiating $y = C_t x$ gives $\dot{y} = \dot{C}_t x + C_t \dot{x} = (\dot{C}_t C_t^{-1}) y + C_t \dot{x}$. $\blacksquare$

*Failing twin:* Raw shunt $R_{p^a}(X)$ leaves a non-polynomial pole; pairwise-only checks miss the `-7/25` 3-way failure. (*Verified:* `calibration_not_not_and_period_six_bridge`, `cyclotomic_shunts_and_blind_modes`, `type_free_bilinear_trace_calibration`, `reciprocal_andnot_twill_and_boundary_schur`, `moving_pin_covariant_five_family_and_falsifiers` — Suite `58`.)

---

### Theorem IV.2 — Sequential Residual-Product Closure & Zero-Silo `PRCTCarrier` Transport
**Statement.** For a linear observation $L:X\to Y$ on finite-dimensional vector spaces and linear correction maps $Q_j:Y\to X$ put $E_j=I_Y-LQ_j$. Set $Q^{[1]}=Q_1$ and $Q^{[j]}=Q^{[j-1]}+Q_jE_{j-1}\cdots E_1$. For an affine observation $Lx+b$ first subtract $b$ from the target. Subsequent corrections use $L$ on increments. Adding the intercept at each correction would count it repeatedly.
1. The exact remaining defect obeys the sequential operator product
   $$I_Y - L Q^{[k]} = E_k E_{k-1} \cdots E_1 =: P.$$
2. Exact correction follows at once for $P=0$, after repeated passes for nilpotent $P$, or by $Q^*=Q^{[k]}(I_Y-P)^{-1}$ if $I_Y-P$ is invertible. For singular $I_Y-P$, a target belongs to the range of this composite correction exactly when every dual fixed mode annihilates it. This restriction belongs to the chosen route. Taking $L=I$ and all $Q_j=0$ blocks every nonzero target on that route although $Lx=y$ has the solution $x=y$.

**Which corrections concern the same input?** A `PRCTCarrier` passes results between operations. In `PRCTSwissMultitool.synthesize` compare the signed sequence used by the series, spectral and calibration calculations. The [two six-place masks](#recover-six-unknowns-with-three-more-readings) have identical poles, totals and squares in every position. Substituting one for the other would spend three readings on a vector already recoverable in one pass.

**Proof.** Induct on $k$. Base case $k = 1$: $I_Y - L Q^{[1]} = E_1$. Step $k - 1 \to k$:
$$I_Y - L Q^{[k]} = (I_Y - L Q^{[k-1]}) - L Q_k (E_{k-1} \cdots E_1) = (I_Y - L Q_k)(E_{k-1} \cdots E_1) = E_k \cdots E_1.$$
If $I_Y-P$ is invertible then $LQ^*=(I_Y-P)(I_Y-P)^{-1}=I_Y$. Otherwise a functional annihilates the range precisely when $(I_Y-P^*)\lambda=0$. Any target outside the range is separated by such a functional, by extending a basis of the range. $\blacksquare$

**Test the order.** Exchanging two corrections changes the residual operator exactly when their error operators fail to commute. For a specified target, apply the commutator to that target. A nonzero operator can still vanish there. Compare `PRCTCarrier` and `PRCTSwissMultitool.synthesize` in Suites 59 and 60.

---

### Theorem IV.3 — Scene-Local Exclusion-Tie Adjunction (Rest), Non-Dual Commutator (Motion) & Self-Unfolding Fixpoint
**Statement.** For observers $S \subseteq \mathcal{O}$ and states $K \subseteq X$, define tie kernel $\mathrm{Tie}(S) := \{v \in X : \forall h \in S,\, h(v) = 0\}$ and invariant annihilator $\mathrm{Excl}(K) := \{h \in \mathcal{O} : \forall v \in K,\, h(v) = 0\}$.
1. **Rest Closure:** $(\mathrm{Tie}, \mathrm{Excl})$ is an antitone Galois connection obeying $\mathrm{Excl} \circ \mathrm{Tie} \circ \mathrm{Excl} = \mathrm{Excl}$ and $\mathrm{Tie} \circ \mathrm{Excl} \circ \mathrm{Tie} = \mathrm{Tie}$, unifying rational conservation $(\ker A)^\perp = \mathrm{row}\, A$, the `30 -> 172` Fano Moore closure lattice + `64` discriminators, relational precipitation $\Delta E = -\Delta U$, and cyclotomic blind-mode ideals (including $d = 1$ zero-drift jitter $\Phi_1(z) = z - 1 \mid P_r(z)$).
2. **Motion Generation:** Operational complement and boundary step do not commute (`+2` modular step, odd mirror carry-flip `-2`, remainder carry coboundary $\kappa_M - \kappa_W$), driving exact transitions and dimensional lifts.
3. **When to stop in `PRCTWhole.unfold`.** For a residual list, read the outcome of each round. The cyclic comparison runs for lengths 2 through 24. For 25 ones the queue empties with `UNVERIFIED`. For $(1,-2,3,1,-2,3)$ the first round finds two lost orders. With `max_rounds=1` the exchange is still pending. The second round gives [three shifts that suffice](#recover-six-unknowns-with-three-more-readings).

**Proof.**
1. $K \subseteq \mathrm{Tie}(S) \iff \forall v \in K, \forall h \in S, h(v) = 0 \iff S \subseteq \mathrm{Excl}(K)$, which forces antitonicity, extensivity, and triple-composition idempotence across all four domain pairings. For zero-drift residuals ($\sum r_k = 0$), $P_r(1) = \sum r_k = 0 \iff (z - 1) \mid P_r(z)$.
2. Proven by Theorems II.9(2), II.10(1), and II.13(1).
3. Each kind of question in the residual queue runs at most once and adds only finitely many entries from a finite list of kinds. Thus the loop terminates. At the round limit, `fixpoint_reached` tests whether the queue is empty. A separate dispatch to `ClosureEngine.close` reports that engine’s own convergence test. $\blacksquare$

*Failing twin:* Clean lossless 6-column tables and live JSON/CSV file paths are verified directly alongside phantom-join and edge-bound failing twins. (*Verified:* `not_nt_galois_self_closure_audit`, `PRCTWhole.unfold`, `reveal_from_nots_and_nts` — Suites `60, 63`.)

---

### Theorem IV.4 — Anti-Topography Law (Positive Structure From Negative Renditions + Dispersed Whole)
**Statement.** Across relational tables, graphs, periodic shifts, rational roots, and spectral seams:
1. If the available constraints already determine the target, no further observation is needed for that target. Processing the evidence preserves recovery exactly when it never merges records requiring different answers (I.1). A reversible transformation always passes. Even an irreversible one can pass for a particular use. Which distinctions are actually lost in the following examples?
   - *Tables:* positive-only conjunction closure adds `+28` hallucinated words on `[7,4,3]` vs. `0` under complement-paired negative exclusions.
   - *Networks:* On the five-link diamond of Theorem III.3, two one-fault repairs give height 10 or 15 at vertex 3. The grounded least-squares fit is `(0, 29/8, 51/8, 25/2)`. Adding the sixth link $0\to3$ makes $K_4$, with cut distance three. If that link reads 10, only the +5 fault on $2\to3$ fits; the least-squares heights are now `(0, 3, 23/4, 45/4)`. A reading of 15 selects the other repair. A reading of $25/2$ leaves the original least-squares fit unchanged yet rules out **both** repairs. Even allowing the sixth link to be the faulty one cannot reconcile the other five. These conclusions assume at most one faulty link and exact healthy readings.
   - *Periodic shifts:* non-multiple shift $\delta = 1$ at $m = 6$ injects `12` nonzero pointwise carries vs. `0` pointwise carries ($\Gamma_m \equiv 0$) under full-period shear $b' = b + mh$.
   - *Roots & Seams:* dropping dispersed rest ($R = 0$) biases every pair with $R \neq 0$, whereas at the continuous seam $g = 0$, the squared-variable Stieltjes function automatically **sheds** `1` rational degree instead of adding structure.
2. **Non-Vacuous Separation:** When a genuine non-flat or rotational obstruction survives after exhausting negative rendition + dispersed whole (such as a pure rotation `[[3/5, -4/5], [4/5, 3/5]]` with $W \neq 0$, curved 2-jet acceleration $K[v,v] \neq 0$, or non-abelian $\mathrm{SO}(3,\mathbb{Q})$ loop $H_c \neq I_3$), `check_topography_necessity` returns `MINIMAL_SURVIVING_RESIDUAL_ONLY`, retaining strictly that minimal obstruction rather than blindly flattening it.

**Proof.**
1. Each of the five dissuasion cases follows directly from the exact identities already proved in Theorems I.6 (`28 -> 0` complement pairing), III.3 ($2w < \lambda(G) \implies$ unique `0`-smear decoding vs. $L^2$ smear), III.13(3) (pointwise $\Gamma_m(br, mhr, a) = 0$ vs. nonzero carries when $m \nmid \delta$), III.12(2) ($e = 2gR = 1 - \frac{\Delta}{4}(v_b - v_a)$), and III.13(1) (factor cancellation $(u - c^2)$ at $g = 0$).
2. On $J = I_2$, distance defect $M - I_2 = 0$, skew curl $W = 0$, and $\det J = +1 > 0$ hold simultaneously (`DISSUADE_ADDED_TOPOGRAPHY`); on $J = \begin{pmatrix} 3/5 & -4/5 \\ 4/5 & 3/5 \end{pmatrix}$, $M = I_2$ yet $W = \begin{pmatrix} 0 & -8/5 \\ 8/5 & 0 \end{pmatrix} \neq 0$, tripping `MINIMAL_SURVIVING_RESIDUAL_ONLY`. $\blacksquare$

*Failing twin:* Replacing $I_2$ with rotation `[[3/5, -4/5], [4/5, 3/5]]` (or feeding curved 2-jet $K[v,v] \neq 0$ / non-abelian $H_c \neq I_3$) flips the gate from `DISSUADE_ADDED_TOPOGRAPHY` to `MINIMAL_SURVIVING_RESIDUAL_ONLY`, proving the gate separates gratuitous topography from genuine irreducible obstructions. (*Verified:* `check_topography_necessity`, `audit_anti_topography_principle` — Suite `66`.)

---

### The Eighteen Structural Safeguards (Grouped by Operational Risk)
- **Scene & Typing Guards (Face I):** `1.` Downstream consensus blindness ($\mathrm{Eq}(q) \subseteq \mathrm{Eq}(f \circ q)$) · `7.` Whole-footprint absence pressure · `8.` Keep all five oppositions strictly disjoint · `13.` $O(n)$ partition kernels & lazy counting without listing · `16.` Explicit scope guards on every lens.
- **Discrete & Arithmetic Guards (Face II):** `2.` Preserve between-step $\nabla = u - 2v + w$ · `4.` Use nonzero discrepancy as exact coordinate locator (`192/192` $\pm 2$ carry flips) · `5.` No premature snapping or position-erasing XOR folds (`Wind13` ordered weights) · `9.` No independent per-prime splitting (breaks at $63 = 2^6 - 1$) · `17.` **No forced midpoint symmetrization** ($c(q-c)/4 = 0 \iff c \in \{0, q\}$; midpoint $c = q/2$ injects $q/4$ bias).
- **Geometry & Dynamics Guards (Face III):** `6.` Zero-aggregate conservation trap (companion benchmark stretch sum `-0.24` hiding terms `-0.74..+0.78`) · `10.` Strict operation order (`FIRST -> NEXT`: subtract $K[v,v]$ before $J^{-1}$, center before scaling) · `12.` Loop-zero balance vs. edge-length bounds · `14.` Single flat view & seam-tear trap ($M = g^{-1} J^T J$, hidden turns) · `15.` Anchor-pinning, blind-ring & boundary-drawing reversal trap.
- **Verification & Parsimony Guards (Face IV):** `3.` Neutralization testing (`ABSORBED`, `DISPLACED`, `REFUSED`, `NO-NEUTRALIZER`) · `11.` Keep structural, transport, and semantic validity gates (plus bound-free proof vs. finite check) strictly separate, and pair every gate with a failing twin · `18.` **Dissuade gratuitous added topography** (`check_topography_necessity`: never pile on models, smoothing, or approximations when Negative Rendition + Dispersed Whole already fix the positive form; keep strictly the minimal surviving residual when an obstruction remains).

---

## Part VI — Unified 21-Blade Engine, Extension & Frontier Suites (67–101), Lean 4 Kernel, Playbooks & CLI

All `21` computational blades in `relative_perspectives` share one exact-rational `PRCTCarrier`, compose iteratively through declarative `ClosureEngine.close()` / `ClosureEngine.transition_table()` / `analyze()` / `showcase()`, expose cross-corpus exact topology/lattice/transfer/Collatz solvers via [`frontiers.py`](../relative_perspectives/frontiers.py), unbounded nonsymmetric tessellation (`UT0`–`UT8b`), implicatory cartography, and Anti-Hall-of-Mirrors / Operating Operators via [`tessellation.py`](../relative_perspectives/tessellation.py), and an everyday domain-adaptive front door in [`workbench.py`](../relative_perspectives/workbench.py) (`.in_domain()`, `.cross_domain_map()`, duck-typed DataFrame/Tensor & sharded Safetensors ingestion, streaming + local HTTP explorer `serve_report_http` with `/api/domains`), and remain callable through both `python3 -m relative_perspectives` and [`PRCT_TOOL_a1.py`](../PRCT_TOOL_a1.py).

<a name="extension-suites"></a>

### Additional Verification Suites `67–101` (Unified Facade + Silicon Hardware + `AXIOMS` & `RH` / `collatz` Frontiers + Unbounded Tessellation, Cartography & Anti-Hall-of-Mirrors + Adaptive Workbench)

| Suite | Subsystem / Theorem Verified | Failing-Twin Separation |
|---:|:---|:---|
| `67` | **BF16 boundaries and Wind13 reconstruction** | Across 1.0 the neighboring magnitudes have ratio `256/255`. Across 2.0 all eight exponent bits differ. The sample bit-flip experiment toggles an exponent bit. Wind13 reconstructs all six finite test words exactly. |
| `68` | **Monotone `GapNotSpaceCodec`** | Exact gap reconstruction (`y_x = y_0 + x + sum gaps[k]`); unsorted/duplicate sequence fails cleanly at encode time. |
| `69` | **`GF16ZeroByteECC` (`RS(15, 11)` over `GF(16)`)** | Exhaustively corrects all `225` single-nibble and `23,625` double-nibble corruptions; flags `(0,4,9)` as `UNCORRECTABLE` while verifying bounded-distance 3-error miscorrection behavior (operates on 15-nibble arrays). |
| `70` | **Carry-Save `ExactDotF40` & Certified Early Exit** | Signed tail trit preserves fixed-point boundary residual; sound envelope pruning vs. tight non-pruned envelope. |
| `71` | **Associative `MersenneTessLocalizer` ($2^{61}-1$)** | Associative tree hashing (`~len/2^61` collision probability per range check); given the clean copy, range bisection isolates exact differing byte positions without losing concatenation order. |
| `72` | **Four-Face `BoundedContextEngine`** | Four constructive showcase illustrations (ambient contrast beats hubs on mean direction; `1.000x` `EpochInverse` KV paging; `WAY`-RoPE reflected vs. unreflected chirality `chi`; exact `D_j` KV eviction) alongside general tests in Suite `78`. |
| `73` | **Zero-`sympy` Collatz Operator Dissolution** | Exact $\mathbb{Z}[x, q]$ commutator $2(q - 1)$ separates commutative `q = 1` from `q = 3` (`+4`) and `q = 5` (`+8`), separating power-of-two XOR from composite `m = 24`. |
| `74` | **Unified `ObservationPacket`, `analyze()` & `showcase()`** | Verifies double-entry bookkeeping conservation (`FOR + AFT + UN == WHOLE` and `FOR ^ AFT ^ UN == WHOLE` where `UN` records the explicit complement of `FOR` and `AFT`) across unified modalities. |
| `75` | **Wind13 rows and in-place fault repair** | Span 32 exceeds the single-row format. On a separate encoded 16-word block the verifier restores every single protected-bit flip (224), detects the chosen masks at 120 two-word and 560 three-word placements, and rejects the injected partner check fault. |
| `76` | **Multiply-Free `JewelGemvEngine`** | Exponent-tier add-only GEMV with `CertifiedInterval` margin early exit rescues the naïve top-tier truncation trap failing twin. |
| `77` | **Zero-Mul `MersenneTessLocalizer` & `SafetensorsBinaryScanner`** | Associative rotate/shift `compose()`, palindrome sieve, binary-tree tamper index isolation, and headerless `tw_walk` `.safetensors` byte-XOR locator (+ truncated failing twin). |
| `78` | **`EpochInverse844`, `EpochResonanceContext` & `d=3 FRACTURE`** | Streaming bounded KV retention with exact `[8,4,4]` replay, non-commutative `4`-polarity `rotl7` witness (`dark_flip = ^ 0x01`), and `FRACTURE` period-`1..6` loop break vs. trapped failing twin. |
| `79` | **`AXIOMS` Bridges (`CertifiedInterval`, $\mathbb{Z}$-SNF Torsion, `do`-Calculus, DPI, `K -> K'`)** | Typed `VOID != 0`, premature truncation trap, torsion `mod 2` invisible over $\mathbb{Q}$, Kraft & Markov DPI (+ bypass violation twin), Simpson paradox `do(X)` reversal, and `scope_enlargement_audit` overflow collision. |
| `80` | **Unified `ClosureEngine.close()` & Full 12-Modality `showcase()`** | Chains `bf16_ordered_lattice -> bf16_wind13_row` and `scope_enlargement -> unfold` via surviving `next_cut` while verifying `ObservationPacket` conservation across all `12` modalities. |
| `81` | **Everyday `solve()` Parser & $\mathbb{Q}/\mathbb{Z}$ Torsion** | Parses string linear systems (multi-equation, rational, scalar) and contrasts exact $\mathbb{Q}$ solutions (`rref_fraction`) against integer $\mathbb{Z}$ solutions (`solve_diophantine_Z`) to expose `mod-d` torsion obstructions. |
| `82` | **Auto-Confounder `causal_effect()` & `compare()` Drift** | Scans discrete CSV/JSON/row-dict confounders for Simpson reversals with exact backdoor adjustment (`InformationAndCausationEngine`) and audits table rule drift (`scope_enlargement_audit`). |
| `83` | **BF16 `protect_weights()`/`heal_weights()`, `.safetensors` & Graphs** | Tests BF16 quantization with lossless `Wind13Codec.pack_row` + zero-RAM `16.0 bpw` partner-LSB SECDED, disk `scan_safetensors()` cross-verification, `check_interval()`, and graph fault/cycle isolation. |
| `84` | **`compare()` Binary Diff, HTML Explorer & Plain Showcase** | Verifies byte-offset tamper localization (`MersenneTessLocalizer`), sequence bijection comparison, standalone HTML5 `generate_report()` output, and `showcase_plain_summary()`. |
| `85` | **Tensor inspection and file differences** | The BF16 inspector reads the requested sample or full tensor. Wide rows use tier payloads and separately retained indices to restore order. File comparison locates differing byte ranges. |
| `86` | **Labeled Graphs, Config Diffs & Integer Timing Streams** | Supports arbitrary string-labeled graphs and edge dicts with physical bounds, columnar JSON tables, `1 != True` config dict diffs, and discrete timing-jitter vs. BF16 float dispatch. |
| `87` | **Composable Multi-Round `ClosureEngine.close()` Chains** | Chains `16`-word `bf16_ordered_lattice -> bf16_wind13_row -> bf16_secded_inplace`, wide-span tiered `Wind13`, `graph_holonomy -> cographic_fault_repair`, and `diophantine_z -> smith_normal_form_z`. |
| `88` | **Pairwise Confounders & Interactive HTML5 SVG/BF16 Labs** | Detects 2-column XOR confounders invisible to single-column marginal scans and emits live interactive Card 4 (BF16 Wind13 + SECDED fault injection) & Card 5 (Graph fault vs. $L^2$ smear SVG). |
| `89` | **Declarative `ClosureEngine.transition_table()` & 4-Face Chains** | Verifies the `10`-edge transition relation graph and cross-Face chains (`view_join_repair`, `polarized_horn_closure`, `lossy_cleave -> certified_interval`, `flat_view_stretch`, `neighbor_gap_equipoise`, `base_shear_unblind` + common-mode corruption twin, plus `nonabelian`, Thiele/Jacobi, delayed feedback, visual QEC, Schur, Golay24, CRT72, bilinear). |
| `90` | **Workbench Face I–IV Dispatch & Directory-Tree `compare()`** | Verifies auto-dispatch for split `views`, `J` Jacobians, `roots`, `(x, y)` curves, labeled non-abelian graphs, Schur splits, lossy cleaves (`close=True`), and recursive directory-tree comparisons. |
| `91` | **Bounded-Memory Binary & Delimited Table Streaming** | Streams multi-chunk (`> 64 KB`) binaries via `MersenneTessLocalizer.hash_file` & `EpochInverse844.stream_file_audit` (+ 1-byte tail tamper twin) alongside streaming CSV/TSV/JSONL key-collision auditing (`stream_table_audit`). |
| `92` | **Interactive Trace Explorer HTML & Stdlib Loopback HTTP UI** | Verifies interactive Card `0` Trace Explorer markers and live `make_report_httpd` (`GET /health`, `GET /`, `POST /api/analyze`, `404` route). |
| `93` | **Adaptive Domain Terminology Lens & Cross-Domain Map** | Verifies auto domain inference + `.in_domain()` invariance across all `7` domains (+ unknown domain failing twin), `23`-concept `map_domains()`, `ClosureEngine` natural normalization parity, CLI `--map`/`--domain`, and HTTP `/api/domains` + `/api/analyze` `"domain"` switching. |
| `94` | **Unit-Pure Packets, Adapters, Sharded Index & Charig Audit** | Verifies explicit commensurable `unit` accounting (`snf_rows`, `commutator_gap`, `exp_levels`, `nibbles`, `gf16_codeword60`, `faces`, `fibers`, `equations`, `edges`, `rows`, `shards`) with zero negatives across shrinking/overflow/torsion cases, unified `close=True` on `.csv`/`list[dict]`, explicit `nkots_audit_status`, duck-typed Tensor/DataFrame zero-import interoperability, multi-shard `*.safetensors.index.json` + chunked `Wind13`, and Charig et al. (1986) kidney-stone Simpson reversal. |
| `95` | **Exponent-Window `MISS` Repair & Zero-`sqrt` Prescreened Argmax** | Verifies single-word catastrophic `MISS` XOR recovery in `BF16SecdedInplace.heal_block(..., emin, emax)` / `heal_stream_with_miss()` (plus `workbench.heal_weights(..., emin, emax)`) alongside float/square-root-free `JewelGemvEngine.prescreened_mean_centered_argmax()`. |
| `96` | **`frontiers.py` Exact Topology, Quantum Stabilizers & Lattice/Algebra** | Verifies simplicial Hodge 3-way decomposition + SNF $\mathbb{Z}$-torsion + Alexander–Whitney cup pairing (`simplicial_hodge_and_torsion`), `persistent_homology_Q` (`dim1_bars`), $\mathbb{F}_2$ `audit_quantum_stabilizer`, `graph_tutte_polynomial`, `tropical_max_cycle_mean`, `lll_reduce_Z`, `hensel_lift_root`, `discover_minimal_recurrence_Q`, and `faddeev_leverrier_inertia_Q`. |
| `97` | **Cross-Corpus `RH` / `collatz` Frontiers & `inspect` Dispatch** | Verifies `congruence_obstruction_transfer` (Theorem T), `v4_klein_projector_syzygy` (Theorem 8A on critical-line/conjugate orbit), `gram_loop_phase_coherence` & `equicorrelation_blindness_audit` (§6B), `collatz_pure_order_inversions` (Theorem C), `collatz_2adic_valuation_inverse`, and natural `ClosureEngine` / `workbench.inspect()` shorthands (`vertices+triangles`, `stabilizer`, `num_vertices+edges`, `B+T_mats+weights`). |
| `98` | **Unbounded Nonsymmetric Tessellation (`UT0`–`UT8`)** | Verifies raw binary expression tree telescoping over rank-free $H_\infty$ (`UT1`), delayed-observation congruence gate (`UT2`: `XOR` passes, `ADD` fails with explicit carry counterexample), reassociation route retention vs. non-associative shift (`UT3`), 25-step unbounded self-feedback (`UT4`) & chord ratios (`UT5`), `[7,4,3]` as terminal 7-bit cylinder of $H_\infty$ across all 5 ops (`UT6`–`UT7`), germ factorization (`UT8a`), plus `ClosureEngine` & `check_topography_necessity("delayed_observation", ...)`. |
| `99` | **Implicatory Cartography (`Q160`, Asymmetric Window, `C09` Striping)** | Verifies `Q160` commuting diamond vs. non-commuting failing twin with uncollapsed discrepancy vector & pairwise factorization `Eq(u) <= Eq(v)`, asymmetric `(7,10)` window resolution (`3` forward vs. `8` backward, full-period phase profile, emitted-period stabilizer, unequal-window flux, $\lvert\det X\rvert=7$ / $\lvert\det Y\rvert=3$ vs. `(14,20) \to \det=0`, covariant `[7,4,3]` transport vs. frozen-$H$ failing twin), `C09` open 4-way interference striping (`shrinks_past_triad`, minimal sufficient cover, polarity-conflict twin), and `ClosureEngine` / `check_topography_necessity("atlas", ...)`. |
| `100` | **Anti-Hall-of-Mirrors & Operating Operators (Order, Offset, Ordinal, Others)** | Verifies `detect_downstream_consensus_mirage` (`3 -> 1` basis, `24` blind pairs broken to `0` by 1 transverse view, plus `filter_trivial_roles=True` separating `ADDRESS`/`CONSTANT` from `READER` views vs. unfiltered failing twin), `audit_reflexive_echo_drift` (floor-quantized self-fed trap at step `2` vs. congruent `mod 7` control), `audit_falsifier_non_vacuity` (`HALL_OF_MIRRORS_VACUOUS` vs. `SEPARATING`), `audit_operating_operators()`, echo-loop escape (`fracture_decode_guard`), external scope-enlargement anchor, automatic `workbench.inspect()` table echo auditing, `ClosureEngine`, and `check_topography_necessity("mirror", ...)`. |
| `101` | **Pure Bitspace Algebra, Universal 16-Op Crossing Lens, Dynamic SEC-DED, Emergent Mersenne Tessellation, RRNS CRT Membrane & Live Package Self-Audit** | Verifies pure-bitwise add/sub/neg/lowest-bit arithmetic across widths, cyclic end-around carry with distinct `+0`/`-0`, the 16-operation crossing lens classifying `+` as code `0x5` while rejecting `*` (outside the span), width-`m` SEC-DED (`m = 7`: 128-bit word repaired at bit `119`, double flip detected), self-sized Mersenne tessellation with delta streaming, multi-pitch phase dissolution (dominant pitch `5`), layout-vs-value separation (`PURE_LAYOUT_DISPLACEMENT`), RRNS CRT single-channel healing vs. a multi-channel unresolved twin, and a live AST self-audit (`101` suites discovered, `0` host-path leaks, `0` broken exports). |

### When may a calculation keep only the observed value?

Suppose a counter reports 0 below three and 1 from three upwards. Start with 0 and 1. Every sum of two starting values reports 0. Yet $1+1$ reaches 2. All three inputs to $(1+1)+1$ report 0, just as in $(0+0)+0$, while the final reports are 1 and 0. The first addition already discarded a distinction needed by the next.

For a fixed observation and operation, compare all products of inputs with the same observed values. A disagreement rules out computing the observed result from those values alone. If every product agrees and every raw result lies in the supplied domain, the observed operation is well defined there. Applying this argument at each internal node covers every finite expression. The executable reports a product whose membership it could not establish when the sampled evidence stops short.

An algebraic identity can supply a wider domain. Under integer addition, subtraction or multiplication, changing either input by a multiple of $m$ changes the result by a multiple of $m$. Thus the remainder modulo any positive $m$ suffices at every depth, including for integers outside the sample. Try `python3 -m exact_residuals tessellate --check-ut2 add --lens mod:7 --summary` to see the operation and the scope of its verdict.

### Which alignments survive a change of subdivision?

Two populations have loads (3,3,3,5,4,5,5) and (5,3,3,4,3,5,5) in seven places. Give each place three labelled sections. Minimize the sum of squared section loads at that place. Moving one from a higher load to a lower one decreases the cost whenever they differ by at least two. Thus every minimum has loads one or two, and all permutations of those loads tie. Four places in each population have three choices each.

For each sign s, take all seven translates of s(1,2,4) modulo seven. Select one occupant at each of the three places of a translate. If their sections are i,j,k, record (j−i,k−i) modulo three. The aligned selections occupy (0,0). The other eight entries retain the distribution of everything excluded by alignment. The two signs suffice for the history +,−,+,+,+ because a placement persists throughout. Changing a placement between contacts would be a different experiment.

The [exhaustion](../tests/test_correspondence.py) counts selections directly. Subtracting the second population's tables from the first gives 729 records from 6,561 placements. Each has nine witnesses. Separate translations of the populations preserve each table. The three possible relative translations each occur three times per record. Among 540 placements tied at (0,0) in both signs, 60 records remain.

**Changing who participates.** The totals alone leave open how one population could become the other. Test one possible connection. Move one person from each of places 3 and 4 to place 0. Each stays in their section. Everyone else stays put. At 4 the double section must supply the departure. At 3 either double section can supply it, except the one already used at 4. Among the nine choices at 3 and 4, three give two departures to choose between at 3 and six give one. Places 5 and 6 contribute another nine choices. Thus 108 transitions are possible. They occupy 36 of the 729 records. Among the 60 tied records, 48 exclude the transfer and 12 permit it in three of their nine placements each. A permitted transfer and an actual history are separate claims.

**Inside every section.** Split each section into k labelled places, k ≥ 2. Each population has fourteen singles and seven doubles across its 21 sections. Keeping every parent load fixed, the number of balanced refinements of one placement is

$$k^{14}\binom{k}{2}^{7}.$$

All nine witnesses of every record inherit the same multiplicity under independent refinement of the populations. If the transfer must keep its fine section too, a donor has two occupied slots and a receiver has one. Choose the moving slot in k ways. Each other occupant has k−1 choices independently. There are two such contacts, twelve unchanged singles and five unchanged doubles. Each admitted transition therefore has

$$k^{14}(k-1)^4\binom{k}{2}^{5}$$

fine realizations. These count load arrangements, without permuting names within one load.

Split again by m. Every occupied fine slot now holds one, so each population acquires a factor of m to the power 28. In a linked transition the same 28 participants choose once each. In independent populations the exponent is 56. If balance is required only at the end, a double has $\binom{km}{2}$ options. Of these, $k\binom{m}{2}$ occupy one intermediate slot together. Requiring intermediate balance excludes exactly those. Generally a parent with load h split into b equal children has $\binom{b}{h\bmod b}$ minima. Multiply over parents and repeat at any finite depth. This counts labelled loads for regular subdivisions. Unequal child capacities or restrictions across parents require their own incidence.

**Which changes of labels are allowed?** Each fixed rotation of three parents lifts to k rotations of a single cycle of length 3k under reduction modulo three. If only the local cyclic orders matter, each parent admits its own rotation and there are k³ lifts. The same recurrence holds within each child. With no chosen cyclic order, a prescribed parent matching instead allows any bijection inside each matched parent. Requiring another incidence to survive can exclude some of these bijections.

For a common integer displacement observed at widths p and q, residues a and b agree on their shared subdivision precisely when gcd(p,q) divides b−a. Indeed, write the displacement as a+pt and divide the congruence pt ≡ b−a modulo q by the gcd. The remaining multiplier is invertible, giving one class modulo lcm(p,q). The [implementation](../relative_perspectives/tessellation.py) retains **every** compatible choice when each observation supplies a set of residues. At width three the sets {0,1}, {1,2}, {2,0} intersect in every proper subfamily yet have no joint witness. At widths 6 and 9, the choices {1,4} and {1,4,7} leave six lifts of the same reading modulo three.

There is a further boundary at unbounded depth. With finite choices per level and compatible truncations, arbitrarily deep witnesses give a coherent infinite family. Starting at the empty restriction, at least one of the finitely many children must itself have arbitrarily deep extensions. Repeat. This does not imply a single integer displacement. For widths $2^n$, prescribe the sum of the even powers of two below that width. These residues agree under every truncation. An integer realizing them would have alternating bits forever, whereas ordinary integers have an eventually constant binary tail. Conversely, once one integer realizes the family, any second would differ by a multiple of every width and hence coincide.

**Beyond cyclic labels.** Let W consist of whole admitted configurations, including any variable correspondences, and let R(w,y) mean that w is compatible with target cell y. No ordering or shared set of participants is needed. A condition P is possible at y if some such w satisfies P. Possibility of its negation is the negation of its possibility exactly when the cell is inhabited and all its witnesses agree on P. Mixed cells support both. Empty cells support neither. For every predicate of a source value at once, the criterion becomes equality of that value across all witnesses, by testing the predicate of equality to any one of them. Their other relationships can still differ. Both statements have [Lean proofs](../lean/PRCTOne/UnboundedTessellation.lean). Incomplete evidence requires a further distinction. The executable keeps unknown readings and refuses to certify exclusion from an incomplete list.

#### Which losses can leave the same occurrences together?

In the [72 addresses](https://github.com/TheCosmicPattern/dossiers/blob/0dde534d4810fe0bfe4ec3fd3711e5703f2e304c/PRESENTATION/00_PRESENTATION_AND_10_PLUS_INTERROGATIVE_ATLAS.md#which-distinctions-persist-while-the-description-changes), WHO, HOW and WHICH agree throughout {64, 67, 69, 70}. No fourth column agrees there. With twelve columns, these four addresses can therefore remain together exactly when all nine other columns are lost. With separate single-column failures that takes nine incidents. One interruption removing the mask and both residues lowers the minimum to seven. Six incidents can remove at most eight columns under that rule.

The [general equivalence](../lean/PRCTOne/UnboundedTessellation.lean) is `shared_loss_iff`. Fix any family of occurrences. Each observation has its own condition for admitting the family together. An allowed collection of incidents leaves the family compatible with all surviving observations exactly when **one and the same allowed collection covers every observation that excludes the family**. Indeed, any uncovered exclusion survives. Conversely, if every exclusion is covered, every surviving condition holds. No ordering or finite bound on the observations or occurrences enters this argument.

The joint condition matters. Suppose the mask and the residues can be interrupted separately, but at least one must remain. Each can disappear. The four addresses still cannot coincide because every one of these three observations varies among them. A test allowing a different incident collection for each exclusion would accept an impossible coincidence.

**While the surviving readings change.** In the proof, compatibility itself can depend on the same incidents. For example, consider a hypothetical instrument which reports a constant mask whenever both residues are interrupted. The mask can now remain available while all four addresses coincide. The original deck records contain no such rule. The [executable comparison](../tests/test_correspondence.py) changes this condition alone. A count based on the original exclusions would miss the change.

#### Which vacancies survive superposition?

Suppose a report admits several whole configurations. A vacancy is conditional on the omitted evidence precisely when the same report has a witness with that vacancy and another without it. Every less restrictive report on these same configurations still has both witnesses. This is the content of `mixed_refinement`. It says nothing about an unsupported report. An empty set of completions cannot supply either witness.

Take the following loads at addresses 0 through 9. At each address t in 9, 2, 7, 4, 3, 5, 1, 8 count the occupants whose addresses plus t end in 3, 6 or 9 and subtract everyone else. Every row gives the same eight results, in that order, namely −4, −2, −4, −2, −6, −2, −2, −2.

| Configuration | Loads | Odd loads | Vacancies |
|---|---|---|---|
| A | 0 1 1 1 1 1 0 1 1 1 | 1 2 3 4 5 7 8 9 | 0 6 |
| B | 2 3 3 0 1 1 0 0 0 0 | 1 2 4 5 | 3 6 7 8 9 |
| C | 1 2 2 0 2 2 1 0 0 0 | 0 6 | 3 7 8 9 |
| D | 0 1 1 0 3 3 2 0 0 0 | 1 2 4 5 | 0 3 7 8 9 |

Even the parity of the sum over **every even-sized subset** agrees between A and C. Every individual parity changed. In general all such reports agree exactly for equal or complementary parity assignments. A common flip cancels an even number of times. Conversely, if some place differs, its relative parity with every other place forces all to differ. The [proof](../lean/PRCTOne/UnboundedTessellation.lean) of `relative_parity_iff` needs no chosen order or bound on the index set. The common flip has to be admissible in the original relation. B and D agree even on odd-sized subsets. Their vacancies still differ.

Now retain the **entire load** at every address after adding two configurations. The result B + D = C + C is (2,4,4,0,4,4,2,0,0,0). In the former decomposition each contributor has a vacancy at one of 0 and 6. In the latter neither has either vacancy. At 3, 7, 8 and 9 every contributor has a vacancy in both decompositions, by nonnegativity. Among ordered choices from this table there are three witnesses, including D + B. Identifying them by their sum changes which vacancy statements one can decide. [The test](../tests/test_correspondence.py) asks the correspondence routine for those very witnesses.

#### What is absent when every carry is known?

At place 0, the contributions in B + D are 2 and 0. In C + C they are 1 and 1. Keeping the units carry distinguishes these, as does keeping the number of vacancies. [The digit balance](https://github.com/TheCosmicPattern/dossiers/blob/8ad98085dadb30338ceeb74cadd5c68adb70dc1a/RESIDUAL_TRANSPORT_AND_FIELD_OF_FIELDS_BRIDGE.md#where-a-vacancy-and-a-carry-give-the-same-information) explains the equivalence here. Change the permitted contributions to all binary numbers below four. Now 0 + 3 and 1 + 2 have the same sum and the same carries in every column. The distinction is whether the two occupied digit positions belong to the same contributor.

**All the possibilities.** Take $k$ named nonnegative integers in base $b\ge2$. Given the sum and each outgoing carry, recover each column total $t_j$ by adding $b$ times its outgoing carry to the result digit and subtracting the incoming carry. The units column has no incoming carry. Include the whole finite expansion. Assume the record is attainable and every placement of digits with these totals is allowed. The possible numbers $m$ of nonzero contributors are exactly

$$\max_j\left\lceil\frac{t_j}{b-1}\right\rceil\ \le m\le\ \min\left(k,\sum_j t_j\right).$$

Each contributor can hold at most $b-1$ units per column and needs at least one unit somewhere. Conversely choose any $m$ names. Assign one available unit to each, using any columns with enough units collectively. In each column the remaining capacity among the same names is at least the unassigned total, so all residual units fit. This proves attainment for **every** such subset, including the empty subset for the all-zero record. Consequently the number of integer values in the interval is exactly the minimum number of extra labels for the vacancy count at this record. Recovering which names are vacant requires the sum of $\binom{k}{m}$ over that range.

**How many realizations have each vacancy count?** The interval above establishes support, not multiplicity. For the unrestricted finite digit placements, put $A_b(z)=1+z+\cdots+z^{b-1}$, with columns indexed by $j$. For any specified set $U$ of names of size $m$, the exact number of realizations with *precisely* these names nonzero is

$$\sum_{V\subseteq U}(-1)^{m-|V|}\prod_j [z^{t_j}]A_b(z)^{|V|}.$$

For each $V$, the product counts exactly the assignments allowed to use only its members, since the entire carry record already fixes all column totals and these digit choices are independent. Inclusion–exclusion removes just those in which a name in $U$ is still vacant. Summing over all $U$ gives the number at each occupancy count. Thus for the two named binary contributions to 3 with no carries, there are two assignments with one occupied name and two with both occupied; equal numbers of each possible count do not follow in general. When admissible digits, named roles, or cross-column conditions change, count their actual occurrences rather than use this unrestricted product. In the four-load table above a count of vacancies at 0 and 6 retained jointly distinguishes B+D and D+B from C+C even though every column total agrees. The [exact joint trace calculation](https://github.com/TheCosmicPattern/axioms/blob/main/axioms/residual_closure.md#when-differences-and-traces-retain-nonuniform-freedom) gives the weighted generating function for a different choice of admitted component relations.

**When placements are related.** For any finite family of admissible occurrences with these records, let $F(S)$ count occurrences in which every name outside $S$ is vacant. The polynomial

$$\sum_{S} F(S) x^{|S|}(y-x)^{k-|S|}$$

counts occurrences by occupied and vacant names. Indeed a single occurrence supported on $U$ contributes through every $S$ containing $U$. Each name outside $U$ contributes $x+(y-x)=y$, leaving exactly $x^{|U|}y^{k-|U|}$. This uses every simultaneous exclusion. It applies to any relation with such support, without digits or an order on its members. A missing count cannot be entered as zero.

One can keep the names themselves. Give each name $i$ its own variables $x_i,y_i$ in the same proof. Each occurrence contributes the product of $x_i$ on its support and $y_i$ off it. The coefficient of that product counts the occurrences with exactly that support. Identifying all the $x_i$ and all the $y_i$ preserves the distribution of sizes but can merge different placements. Different histories on the same support contribute to the same coefficient even with the names retained.

#### What survives when a contribution is subdivided?

In the sum 3 let $a_i$ mark the name holding the units bit and $b_i$ the name holding the twos bit. The four assignments contribute

$$a_1 b_1 + a_1 b_2 + a_2 b_1 + a_2 b_2.$$

The middle terms distinguish 1 + 2 from 2 + 1. The outer terms have a vacancy. Requiring different names gives a binomial. Excluding only the last assignment gives a trinomial. A specified assignment gives a monomial. Multiplication of the unrestricted sums would put the excluded term back. Attach the occupancy and vacancy factors above to **each actual assignment** before collecting terms.

More generally let $W$ contain the admitted occurrences, including which subdivisions belong together. Each place $j$ has a value $d_j(w)$ wherever specified. For finite complete records use one factor $z_{j,d_j(w)}$ per place in the term for $w$. Coefficients count multiplicities. A joint exclusion removes exactly the terms with no admissible witness. If an absence itself is known, give it its own value. Unknown data require the compatible extensions and their actual conditions. Where those extensions have no given multiplicities there is no warrant for equal weights. For an unbounded family, ask which finite specifications have a **common** witness in $W$. Agreement on all finite restrictions need not imply that an infinite assignment occurs. Every finite set of ones can occur in a finite-support binary sequence, yet the all-ones sequence cannot.

For any retained data, an extra label for a requested distinction must distinguish all its possible values **within the same data**. On finite records the largest such count is necessary and sufficient, since labels can be reused across different data. Each additional shared condition can reduce this minimum by removing incompatible rows. Adding unrelated candidate readings to a table does nothing until there is evidence for their values.

#### Can the return distinguish motion?

In the [string experiment](https://github.com/TheCosmicPattern/dossiers/blob/main/RESIDUAL_TRANSPORT_AND_FIELD_OF_FIELDS_BRIDGE.md#what-if-the-string-is-already-moving) let $g$ be initial velocity and $h$ the initial slope times wave speed. The joint conditions at opposite ends for the same release position are $X=g+h$ and $Y=g-h$, each at its own arrival time. Either can vanish throughout the first transit of a moving release.

For unrestricted rational profiles on any set, retain $g+h$ and any joint observation $Q(g-h)$. Both profiles are recoverable exactly when $Q$ is injective. Sufficiency follows by addition and subtraction. For necessity realize every $b$ at the same first arrival zero by taking $g=b/2$ and $h=-b/2$. With restricted shapes, boundary heights or shared calibration, apply the test only among profiles compatible with the **same** first arrival. If the instrument depends on it too, use its actual observation law there.

#### What is distinct without an observable reference?

Suppose the same unknown shift applies at all places in each context. It can vary freely across contexts. Write $c(i)$ for the context of occurrence $i$. The complete record of within-context displacements has precisely the following ambiguity, with no ordering or number of places prescribed.

$$\big[\forall i,j\quad c(i)=c(j)\ \Longrightarrow\ y_i-y_j=x_i-x_j\big]
\quad\Longleftrightarrow\quad
\big[\exists b\quad\forall i\quad y_i=x_i+b(c(i))\big].$$

Indeed $y_i-x_i$ is constant throughout each occupied context. No value on an empty context matters. If only some comparisons exist, use the connected components of the actual comparisons. If admissibility couples the contexts, retain exactly the shifts consistent with **all** those conditions. For example three reports of zero difference permit a common change at all three places. A known sum fixes that change over the rationals. Over integers modulo three, it never does.

At a string junction let $A,B$ be the incoming and outgoing means weighted by impedance, $V$ the shared velocity and $d$ the ratio of damping to total impedance. With readings $X=A+b$ and $Y=B+b$,

$$\frac{X-Y}{2}=dV,\qquad \frac{X+Y}{2}=V+b.$$

At a match $d=1$, the true outgoing mean vanishes and the difference still contains signed velocity. Declaring each channel independently adjustable would erase this information. Treating the reported zero as a physical zero would add a calibration never supplied.

The [Lean proofs](../lean/PRCTOne/UnboundedTessellation.lean) cover the unrestricted release criterion, silent return, branch power, the shared reference equivalence and junction algebra over rational values. The [changing reference calculation](https://github.com/TheCosmicPattern/dossiers/blob/main/RESIDUAL_TRANSPORT_AND_FIELD_OF_FIELDS_BRIDGE.md#what-if-the-recording-reference-moves) treats the continuous heating law and missing observations separately.

#### When does a signed crossing disappear?

The existing function `h_inf_rankfree` takes the exclusive OR of the one-based positions of bits different from the eventual sign bit. Write this value as $H(n)$. Bitwise complement preserves $H$, so $H(-n)=H(n-1)$. The change across the integer boundary at $n$ is therefore also the discrepancy under arithmetic negation.

For $n\ne0$ let $k$ be the exponent of 2 in $|n|$. The carry changes exactly the first $k+1$ bits, with the same sign extension on both sides. Thus

$$H(n)\mathbin{\mathrm{xor}} H(-n) = 1\mathbin{\mathrm{xor}} 2\mathbin{\mathrm{xor}}\cdots\mathbin{\mathrm{xor}}(k+1).$$

Four consecutive positions starting at a multiple of four cancel. The displayed value vanishes exactly for $k\equiv2\pmod4$. The boundary at zero is exceptional. All bits switch from ones to zeros, including the tail. Both deviation sets are empty. At 4 the tail stays fixed and three changes cancel. In a return across 4 the actual crossings still occur even though each is invisible to $H$.

This gives a calculation on the [same steps as Figure 1](https://github.com/TheCosmicPattern/collatz/blob/720ab5d89fdf345053c13f98de32718942b9abe0/manuscript/figures/F1_seam_cascade.svg). Across any integer displacement take the exclusive OR of these boundary changes. Interior values cancel, leaving $H(u)\mathbin{\mathrm{xor}}H(v)$. The nonzero boundaries with exponent $k$ form exactly the offset $2^k$ at width $2^{k+1}$. Hence the parity of their signed count, weighted by the displayed XOR, supplies their whole contribution. This works at every scale and for every finite collection of steps. Reversal changes the signs of the counts while preserving their parity. A zero discrepancy can reflect a stationary step, invisible individual crossings or cancellation across different scales. No hypothetical intermediate Collatz iterates enter this calculation.

Retaining the tree of contributions matters too. At an addition with inputs $a,b$, record $H(a)\mathbin{\mathrm{xor}} H(b)\mathbin{\mathrm{xor}} H(a+b)$. On $(1+3)+5$ the internal records are 1 and 4. On $1+(3+5)$ they are 5 and 0. Both combine to 5. The root is 9 in each case. Each internal value cancels once as an output and once as an input. This explains exactly what an aggregate loses. The argument works with any number of inputs per node. At a shared node count every incidence, since a value cancels only with even multiplicity.

For the signed transfer $h=x-T(x)$, 5 followed by −3 requires the intermediate integer 5. The continuation −3 followed by 1 requires −6 there. Both local records exist. Their proposed overlap fails. The proof of [the exact overlap length](https://github.com/TheCosmicPattern/collatz/blob/720ab5d89fdf345053c13f98de32718942b9abe0/arxiv_submission/Collatz_Residual.tex) uses the shortcut rule. The [Lean file](../lean/PRCTOne/UnboundedTessellation.lean) checks the collision law for all integers, this incompatible continuation and the exclusion criterion for arbitrary families. The latter says that for every admitted occurrence some required condition fails. Which condition fails can depend on the occurrence.

For the unrestricted digits, $F(S)$ is the product over columns of the coefficients of $u^{t_j}$ in $(1+u+\cdots+u^{b-1})^{|S|}$. In the binary example with totals 1 and 1 the polynomial is $2xy+2x^2$. Require the occupied bits to share a name and it becomes $2xy$. Require distinct names and it becomes $2x^2$. Both restricted families give each bit to either name equally often. They still have the same carries. What differs is the incidence of the exclusions. The [independent test](../tests/test_correspondence.py) compares full assignments, coefficients and the correspondence routine on the same occurrences.

#### Which carry distinguishes the common flip?

Keep all relative parities of a nonempty finite family of bits. They express which places differ. They leave the names zero and one interchangeable wherever both assignments are admissible. Write $x,y$ for the sizes of the two classes, allowing one to be empty. Neither class has been selected as the ones. What can the whole contribute without naming a place?

**Least degree.** If $x\ne y$, take the largest power of two $q$ dividing $|x-y|$. Form every product of $q$ distinct bits and take their exclusive OR. This is the first degree at which a permutation-invariant Boolean polynomial can separate the two assignments. Its single bit suffices with the relative parities. When $x=y$, no permutation-invariant function of those bits separates them. One permutation exchanges the classes. The surrounding relationships can still exclude one assignment.

**Proof.** For $t$ ones, the exclusive OR of all products of degree $j$ is the parity of $\binom tj$. These are the coefficients of $(1+z)^t$ modulo two. The difference between the two polynomials is

$$ (1+z)^{\min(x,y)}\left((1+z^q)^{|x-y|/q}-1\right). $$

Repeated squaring gives the identity. The exponent in the brackets is odd, so the first differing coefficient is at $q$. Every Boolean polynomial reduces to a multilinear one by removing repeated factors. The multilinear representation is unique because evaluation on the indicator of each subset gives the sum of its coefficients over all sub-subsets, invertible by subtraction in increasing cardinality. Permutation invariance therefore forces equal coefficients at each degree. This proves minimality for that class of polynomials. The coefficient at $q$ is also the binary digit of weight $q$ in the ones count, by factoring $(1+z)^t$ according to its binary digits. No separate enumeration of products is required.

For A and C, $x,y$ are 8 and 2. Their difference is 6, so the carry of weight two separates them. If the two counts differ by 32, every symmetric polynomial through degree 31 misses the polarity. A single carry bit still suffices. Degree, number of bits and number of possible sources answer different questions.

**The actual three-way return.** For bits $r,d,t$ from runtime, disk and transit, the carry of weight two is $m=rd\oplus rt\oplus dt$. Its value changes under the common flip, even when the three inputs agree. Each bit is $m$ toggled exactly where that input disagrees with all the others. Thus $r=m\oplus((r\oplus d)\land(r\oplus t))$, with the other identities by permutation. This works for each bit position independently. The three relative masks always XOR to zero. Their cancellation is compatible with every possible disagreement pattern.

**What may be skipped.** For a seven-bit input $f$ and resident state $s$, let $d=f\oplus s$. The tile router retains the correction $c(d)$, zero for a zero syndrome and otherwise the bit with that syndrome. Its state update is $s\oplus d\oplus c(d)=f\oplus c(d)$. When all 64 displacements vanish the entire correction step can be omitted, leaving the resident surface and the requested zero deltas exact. Repeating the original input after correction gives displacement $c(d)$. Since $c(c(d))=c(d)$, the state is already fixed even when a displacement still needs reporting. See the proofs of `replay_residual` and `carry_return` in the [kernel](../lean/PRCTOne/UnboundedTessellation.lean). This distinction concerns actual contacts, irrespective of their spacing.

#### What survives every proper subdivision?

Take all residue counts of a population on a cycle of length n, at every proper divisor of n. The widths can be incomparable. All starts, both directions and all complementary counts at these widths still leave exactly φ(n) independent **signed integer variations**. Which of them fit inside an actual population depends on its loads and its other relationships.

For example the seven values floor(10r/7), 0 ≤ r < 7, leave {3,6,9} unoccupied. The counts of these exclusions modulo five require one at each of residues 1, 3 and 4. The counts modulo two require just one even digit. Each residue offers one even and one odd choice. The three possibilities are therefore {1,3,4}, {1,8,9} and {3,6,9}. Every translated or reversed coarse count agrees. Only the last has no adjacent exclusions on the ten-cycle. Even adjacency leaves the first two tied. Their cyclic distances are (2,1,7) and (7,1,2), so a reversal and translation can exchange them. The [actual division and its translated exclusions](https://github.com/TheCosmicPattern/dossiers/blob/7913fd10f5673b7f7e059d80501308d9afc031f7/RESIDUAL_TRANSPORT_AND_FIELD_OF_FIELDS_BRIDGE.md#all-the-starts-at-once) retain finer evidence. Neither modulus alone records which parity occurs at which residue.

**Proof and inverse.** Write n as the product of its maximal prime powers q = pᵉ. By the Chinese remainder theorem each place has one residue modulo each q. Fix all but the highest base-p digit in every such residue. In each resulting array the p choices along that direction have one common reduction modulo n/p. Thus a change is invisible precisely when every line sum in every such direction is zero. These reductions suffice since every proper divisor divides at least one n/p. Translation and reversal permute the bins. With fixed capacities a change to the complementary loads is the negative of the original change.

For each place x with every high digit nonzero, put +1 there. Include every possible substitution of zero for some of those high digits, with sign negative for an odd number of substitutions and positive for an even number. Every line sum vanishes. This gives one variation per such x. Its coefficient in any invisible change is exactly the change at x, since no other variation reaches x. Subtract all these multiples. The remainder vanishes first where no high digit is zero, then where one is zero by the line sum along that digit, and by induction everywhere. No division was needed. There are

$$\prod_{p^e\parallel n}p^{e-1}(p-1)=\varphi(n)$$

such places. The same argument covers n = 1 with no readings. Any other excluded reference digit in each direction gives a basis by the same proof. Zero here only specifies how the coefficients are read.

At width 30,030 one variation has 32 positive and 32 negative positions. The corresponding two populations agree under every proper reduction. Deleting any one prime direction from the construction loses the cancellation along that direction. At a repeated prime the lower digits are already fixed inside each array, so the argument recurs within their common addresses. For a double occupancy refined to n slots, balance at every divisor above one requires the two positions to differ by a unit modulo n. A prime dividing their difference would merge them at that prime. Conversely no merger is then possible. There are nφ(n)/2 such placements for n ≥ 2, compared with n(n−1)/2 if only final balance matters.

The [implementation](../relative_perspectives/tessellation.py) returns the signed variations with their coefficient positions. [The tests](../tests/test_correspondence.py) independently contract them at every proper width through 64, reconstruct translated variations and enumerate the actual decimal alternatives. The theorem concerns compatible residue counts. Incidence among occupants, physical boundaries and a change of participants can impose further exclusions.

<a name="formal-verification"></a>

### Lean 4 verification

The verifier allows 180 seconds each for the build, executable and fresh elaboration. Set a positive budget in seconds with `PRCT_LEAN_BUILD_SECONDS`, `PRCT_LEAN_EXE_SECONDS` or `PRCT_LEAN_ENV_SECONDS` for the corresponding stage. A timeout after successful stages returns `INCOMPLETE`. If a stage already exited with an error, the report remains `FAILED` and retains that stage’s diagnostic alongside the interrupted stage’s partial output.

On success, each promised name below has a matching report and belongs to the set of theorems whose dependencies Lean inspected. For example, replacing the axiom request for `packet_additive_recompose` with one for the valid helper `sumNat_nonneg` still produces 77 reports. The command names the missing packet theorem. Replacing `shared_reference` with a definition of the same name and type still satisfies its type check, but removes its name from the theorem audit.

Run `python3 -B -m relative_perspectives verify --lean` from the checkout. The [harness](../lean/Main.lean) requests individual axiom reports for the 74 theorems below and for `release_observability`, `silent_return` and `junction_power`. Eighteen additional type checks cover transport, exclusions, parity, refinement, carry, replay, signed transfers, the arbitrary-width rank-free fold (`hInfFold_xor_linear`, `hInfFold_or_and_duality`, `hInfFold_complement_shift`, `hInfWindow_complement_blind_of_zero`, `hInfWindow_add_breaks_ut2_all_widths`), `two_scene_eversion_armature`, `shared_reference` and `junction_contrast`. The namespace audit checks the dependencies of all of them. The source inventory counts named axiom requests. A package without the harness reports that count as unavailable. The least-degree argument above remains a written proof with finite checks.
- [`ObservationPacket.lean`](../lean/PRCTOne/ObservationPacket.lean): `packet_additive_recompose`, `packet_xor_recompose`, `lens844_section_shift_recompose`, `packet_chain_two_step`, `closure_k_step_conservation`, `defect_product_two_step`
- [`TablesClosure.lean`](../lean/PRCTOne/TablesClosure.lean): `polarized_pair_consistent_iff_eq`, `hamming7_pos_and_hallucinates_witness`
- [`ModNotCollatz.lean`](../lean/PRCTOne/ModNotCollatz.lean): `modNot_involutive`, `modNot_16_eq_xor`, `modNot_24_neq_xor31`, `collatz_commutator_identity`, `collatz_q1_unique_commuting`, `collatz_q3_obstruction_witness`
- [`SiliconWind13AndSecded.lean`](../lean/PRCTOne/SiliconWind13AndSecded.lean): `wind13_roundtrip_exact`, `wind13_span32_overflow_aliases`, `wind13_tiered_split_exact`, `partnerLsb_top14_disjoint`, `secded_single_flip_recover`, `secded16_single_bit_heal_exact`, `secded16_double_bit_rejected`, `gf16_cube_table_exact`, `gf16_triple_cube_non_aliasing`
- [`MersenneAndDarkKernel.lean`](../lean/PRCTOne/MersenneAndDarkKernel.lean): `rm844_all_ones_dark_kernel`, `hamming7_dark_flip_xor1`, `hamming7_all_ones_blind`, `mersenne_fold_step_mod`, `rotateLeft_xor_distrib`, `epoch844_two_byte_random_access`, `puncture844_syn7_law`
- [`IntervalsAndCancellation.lean`](../lean/PRCTOne/IntervalsAndCancellation.lean): `interval_add_sound`, `interval_strict_separation_sound`, `interval_ambiguous_witness_exists`, `adjDiffs_telescopes`, `barycentric_eviction_exact_conservation`, `triangle_potential_gauge_invariance`, `cographic_fault_zero_smear_cycle`, `cographic_clean_edge_zero_smear`, `base_shear_pointwise_cancel`
- [`DiophantineTorsion.lean`](../lean/PRCTOne/DiophantineTorsion.lean): `linear_mod_obstruction`, `torsion_2x4y_1_split`, `unimodular_det_recover_identity`, `simpson_impossible_under_equal_mix`, `charig_kidney_stones_simpson_reversal`
- [`TransferAndTopology.lean`](../lean/PRCTOne/TransferAndTopology.lean): `theorem_T_positivity_transfer`, `theorem_T_witness_transfer`, `v4_completeness`, `v4_quadratic_syzygy`, `gram_3cycle_factorization`, `miss_single_word_xor_recover`, `inv_down_odd_exact`
- [`UnboundedTessellation.lean`](../lean/PRCTOne/UnboundedTessellation.lean): `ut1_tree_root_telescoping`, `ut2_congruence_necessary`, `ut2_congruence_sufficient`, `ut2_homomorphism_always_congruence`, `ut3_reassociation_displacement`, `ut4_dynamic_self_feedback_telescoping`, `ut6_window7_complement_blind`, `ut6_window7_xor_linear`, `ut7_or_and_duality_window7`, `ut7_add_counterexample_ut2_fails`, `ut8b_dyadic_spectral_gap_multiplicative`, `c09_relative_striping_polarity_flip_invariant`, `cartographic_window_flux_symmetric`, `cartographic_window_flux_oriented`, `downstream_consensus_cannot_split_kernel`, `transverse_view_breaks_mirror`, `mirror_roundtrip_zero_drift_if_congruent`, `vacuous_check_cannot_separate`, `ordinal_address_trivially_refines_all`, `bitspace_crossing_or_eq_xor_xor_and`, `bitspace_delta_stream_zero_iff_eq`, `bitspace_eac_complement_involution`, `bitspace_alignment_absorbs_carry`

```mermaid
flowchart TD
    IN["Compare (1,-2,3,1,-2,3) with (-1,2,-3,1,2,3)"] --> STEP["Close the signed differences and check the total"]
    STEP --> Q{"Which cyclic frequencies vanish?"}
    Q -->|None in the second mask| FULL["Rank six. Recover the unknown in one pass"]
    Q -->|Orders 2 and 6 in the first| PART["Rank three. Recover opposite sums"]
    PART -->|Stop after one round| WAIT["Exchange still pending"]
    PART -->|Allow an exchange| NEXT["Swap the first two coefficients and read shifts 0, 1 and 2"]
    NEXT --> DONE["Recover all six entries"]
```

### The 21 Zero-Silo Blades (`PRCTSwissMultitool`)
| # | Blade | Face | Core Mathematical Capability | Primary Exact Output |
|---:|:---|:---:|:---|:---|
| `1` | `block` | II | Shifted threshold array $\Phi_m(d)(h)$ & Helly-2 intervals | Hermite $\sum_h \Phi_m = d$, carries, exact brackets |
| `2` | `aha` | II/III | Integer-trial linear, Möbius, Thiele & degree-$d$ power solver | Exact $\mathbb{Q}$ roots, poles, saturation asymptotes |
| `3` | `appose` | II | Apposed remainders & `+2` non-commuting complement step | $V + V_{\mathrm{app}} = x$, $r + r_{\mathrm{app}} = m - 1$, $\Delta E = -\Delta U$ |
| `4` | `directionality` | II | All-way odd crossing parity vs. even paired placement | $c_h(U) \equiv \lvert U \rvert \pmod 2$, `14` cosets vs. `56` bases |
| `5` | `table` | I | Multi-view roles, minimal probes, forbidden tuples & certainty | Roles, hitting sets, guarded target certainty ($I_{t,\mathrm{eq}}$) |
| `6` | `cleave` | I | Continuous quantization + intra-bin threshold seam splitter | Lossless $\mathrm{Hol}_{(a,b)}(x) = (a(x), b(a(x)) - x)$ |
| `7` | `views` | I | Split-view natural-join phantom detector & collider auditor | Irredundant repair views (`0` phantoms handled cleanly) |
| `8` | `series` | III | [Pressure and indexed weights](#what-if-we-already-have-the-other-readings), confluent jets and Schur splits | Possible means, orthogonal $r_{\mathrm{ret}}$, poles and [cyclic rank](#recover-six-unknowns-with-three-more-readings) |
| `9` | `mesh` | III | Rational Hodge–Helmholtz, cographic faults & edge bounds | Node potentials $\phi$, `0`-smear fault bonds, bound guard |
| `10` | `tomography` | I/III | Exact base shear and Dirichlet carry kernel | Linear-time shear inverse, $\mathrm{tr}(T_+^{-1})=1$ for $s\ge2$ |
| `11` | `timing` | III | [Which clocks fit?](#which-periods-remain-possible) · [Which direction?](#can-the-same-probe-recover-the-direction) | Periods, origins, next arrivals, signed turns, lag slopes, 255 active masks and delayed control |
| `12` | `arena` | II | 4-way byte codec, `4,096` router, `EpochInverse` & Golay | Unique $q_{\mathrm{sec}}$, `1.000x` $O(1)$ read, 3-bit Golay |
| `13` | `jet` | III | $2^k - 1$ operator cube, curved 2-jets & optical curl | $a = J^{-1}(b - K[v,v])$, Möbius $\Xi_S$, $b[U_2, U_1]$ |
| `14` | `nonabelian` | III | Rooted-tree gauge holonomy & Cayley $\mathrm{SO}(3,\mathbb{Q})$ | Rational $R(u)$, Wilson loops $H_c$, single-fault $\Delta$ |
| `15` | `unfreeze` | I/III | General $b^m - 1$ rings, `3:8` lag & tropical tie creases | Sub-cycle folds, lower-hull breakpoints ($U_{\mathrm{trop}} \ge 1$) |
| `16` | `relate` | I | Confluent cyclic fixpoints & inspectable `[8,4,4]` learner | Unique arc-support fixpoint, exact count tables |
| `17` | `vision` | III | $K \ge 4$ sightline QEC ($d_{\min} = K-1$) & radix-as-check | Exact `(X,Y,Z)`, single-eye repair, ghost collapse $2 \to 0$ |
| `18` | `flux` | III | Square-root-free Jacobi bond flux and Sturm counts | $f_k + f_{k+1} = a^2 p_k(a)^2/h_k$, $K = z_n + g_n + t_n$, class twists |
| `19` | `seked` | II | Three-modulus reciprocity, `[4,2,3]` & `CRT(8,9) = 72` | Remainder carry $\kappa_M - \kappa_W$, `72`-syndrome product code |
| `20` | `extension` | II | `10`-class reachability, `2,048` punctures & `172` Fano lattice | Depth-2 closure, `64` discriminators, overlapping `P + Q = I` |
| `21` | `calibrate` | IV | Double-annihilator $(\ker A)^\perp = \mathrm{row}\, A$, shunts & profiling | $N_d \in \mathbb{Z}[X]$, type-free `Eq/Im/Miss`, `10/10` falsifiers |

<a name="practical-playbooks"></a>

### Eleven Pen-and-Paper + CLI Playbooks

All commands below use `python3 -B -O -m exact_residuals` (with `python3 -B -O -m relative_perspectives` and `python3 -B PRCT_TOOL_a1.py` preserved as aliases):

1. **Unified Analysis, Closure Chaining, Silicon & Lean 4 Verification**. Route an input via `analyze` (add `--close` for iterative `ClosureEngine` chains), run the silicon engines or audit theorem dependencies throughout the Lean namespace.
   - `python3 -B -O -m exact_residuals showcase --summary`
   - `python3 -B -O -m exact_residuals analyze '{"b16_words":[16256,16320,16384]}' --close --summary`
   - `python3 -B -O -m exact_residuals silicon --summary`
   - `python3 -B -O -m exact_residuals lean-verify --summary`
2. **Tabular Records & Minimal Probes:** Keep duplicate rows, separate `CONSTANT` / `ADDRESS` / `READER`, compute minimal hitting sets and forbidden tuples, and check target certainty on closed finite $I_{t,\mathrm{eq}}$.
   - `python3 -B -O -m exact_residuals synthesize-scene clinic.csv --target outcome --pins a=1,b=0 --nkots`
3. **Split Database Views & Phantom-Join Repair:** Subtract base table $R$ from natural join $\bowtie_k \pi_{V_k}(R)$ and cover every phantom row with minimal disagreement transversals.
   - `python3 -B -O -m exact_residuals repair-views joint.csv --views '{"AB":["a","b"],"BC":["b","c"],"AC":["a","c"]}'`
4. **Residuals, Quantizers & Rational Schur Splits:** Center via $p_i = n z_i - \sum z_k$, wrap quantizers losslessly via $\mathrm{Hol}_{(a,b)}(x) = (a(x), b(a(x))-x)$, and split covariance via $B = C P^T (P C P^T)^{-1}$.
   - `python3 -B -O -m exact_residuals analyze-residuals "10,12,15,9,11,14,13,16,10,22"`
   - `python3 -B -O -m exact_residuals wrap-cleave "-7/3,0,11/5,19/4" --mode quantize --step 1/3`
5. **Sensor Meshes, Zero-Smear Cut Faults & Edge-Bound Guards:** Compute chord holonomies $s = C_{\mathrm{fund}} y$, subtract minimal-support faults ($2w < \lambda(G)$), and pass `--edge-bounds` to catch vertex clock biases even when cycle curl vanishes.
   - `python3 -B -O -m exact_residuals holonomy-mesh --num-vertices 4 --edges '[[0,1,3],[1,3,7],[0,2,7],[2,3,8],[1,2,4]]' --locate-faults`
     The two paths to vertex 3 total 10 and 15. Either edge 1 or edge 3 can account for the discrepancy by itself. An additional reading `[0,3,15]` makes edge 1 the unique minimum repair. Edge numbers start at zero in the supplied list.
   - `python3 -B -O -m exact_residuals holonomy-mesh --edges '[[0,1,11],[1,2,-9],[0,2,2]]' --edge-bounds '1,1,2'` *(outputs `exact_conservative: true`, `cycle_consistent_but_metric_impossible: true`, `2` bound violations)*
6. **Periodic Base-Shear Tomography & Cross-Instrument Bijection:** Test $\gcd_{\mathbb{Q}[z]}(P_{m,b}, z^m - 1) = 1$, unblind via sheared base $b' = b + mh$, or check $\ker(f) = \ker(g)$ across aligned tables.
   - `python3 -B -O -m exact_residuals cyclotomic-shear --m 12 --b 3 --bounds "7:0:10,10:0:7,11:2:6"`
   - `python3 -B -O -m exact_residuals reciprocal-match a.csv b.csv --col-a reading --col-b code`
7. **Can a jump identify a missed appointment?** At observation 3 the 207-tick gap requires a period of at least 191 for consecutive appointments. The earlier arrivals cap it at 108. Repeat with `--appointments 0,1,2,4,5`. Period 100 now permits every origin in $[-6,3]$ and the next arrival in $[586,611]$. The jump can be explained by that numbering. The timing data alone cannot tell us why that appointment went unobserved.
   - `python3 -B -O -m exact_residuals timing-jitter --ticks -5,98,195,402,495 --period 100 --jitter-bound 8 --delay-tau 4 --lag-and-chiral`
8. **Binary/Ternary Streams, `EpochInverse` & Golay `[24,12,8]`:** Pack `1.000x` $O(1)$-seekable streams via zero-syndrome resets, decode 3-bit Golay errors, or run `CRT(8, 9) = 72`.
   - `python3 -B -O -m exact_residuals automaton-4096 --audit-all`
   - `python3 -B -O -m exact_residuals automaton-256 --byte 0x5A --hops "0x15,0x63,0x2F"`
9. **Post-Linear Inversion, Non-Abelian Loops & Tropical Creases:** Invert homographic ratios in 3 trials, subtract $K[v,v]$ before $J^{-1}$, repair single $\mathrm{SO}(3,\mathbb{Q})$ faults, and locate lower-hull tropical breakpoints.
   - `python3 -B -O -m exact_residuals aha "(3*x + 2)/(2*x - 5) = 25/4"`
   - `python3 -B -O -m exact_residuals nonlinear --mobius --thiele --jet --nonabelian --unfreeze --tropical --fixpoint`
10. **Multi-Eye Sightline QEC & Spectral/Calibration Engines:** Repair single broken cameras via $s_{ijk} = 0$, compute monic Jacobi bond-flux chains, check normalized shunts $N_d$, and audit `EM` / Schur boundaries.
    - `python3 -B -O -m exact_residuals vision --x 27 --y -5 --fault-cam 2 --fault-delta 5/3`
    - `python3 -B -O -m exact_residuals engines --flux --seked --extension --calibrate`
11. **Unbounded Nonsymmetric Tessellation, Implicatory Cartography, Anti-Topography Gate & Flat-View Probes (`tessellate`, `perspective`, `reveal`):** Run the complete `UT0`–`UT8` rank-free $H_\infty$ audit (with `[7,4,3]` demoted to its 7-bit terminal cylinder) plus `Q160` typed interpretation atlases, asymmetric $(\ell_-, \ell_+)$ `(7, 10)` window resolution (`3` vs. `8`), covariant `[7,4,3]` transport vs. frozen-$H$ failing twin, and `C09` open $m$-way interference striping via `tessellate --all --summary` or `perspective --tessellation --summary`; or test whether Negative Rendition + Dispersed Whole already fixes a structure (`--anti-topography`) and evaluate exact $\mathbb{Z}/\mathbb{Q}$ Jacobians, blind rings, moving anchors, equipoise, Hankel, seam discriminants, or shear bridges.
    - `python3 -B -O -m exact_residuals tessellate --all --summary`
    - `python3 -B -O -m exact_residuals perspective --tessellation --anti-topography --summary`
    - `python3 -B -O -m exact_residuals perspective --stretch-j '[["3/5","-4/5"],["4/5","3/5"]]' --seam-center 3 --seam-g 2,0,-2 --shear-bridge 6:2:1 --summary`
    - `python3 -B -O -m exact_residuals perspective --stretch-j '[[2,0],[0,"1/2"]]' --blind-ring '[[5,0],[0,5],[-5,0]]' --observer '[3,4]' --equipoise-roots '-3,-1,0,2,5' --hankel-atoms '0,10' --hankel-conj '[[5,6,1]]' --summary`
    - `python3 -B -O -m exact_residuals reveal --purify-contacts --horizon-decimation --harmonic-perspectives --summary`
    - `python3 -B -O -m exact_residuals reveal data.json --summary`
    - `python3 -B -O -m exact_residuals cowork data.csv --target outcome --summary`

### Everyday Workbench CLI (`9` Verbs) & Specialist Reference (`--help`)
- **Everyday Workbench (`python3 -m exact_residuals`):** `inspect`, `compare`, `solve`, `causal`, `weights`, `capabilities`, `verify`, `ecosystem`, `report` (add `--domain {auto,plain,ml,data,signal,systems,physics,prct}` to switch terminology lenses; pass `--json` for structured output; all specialist workflows are openly grouped in `--help`):
  - `inspect <INPUT_OR_FILE> [--close] [--stream] [--domain ...]`, `compare <BEFORE> <AFTER>`, `solve <EQUATIONS>`, `causal <FILE_OR_JSON>`, `weights [--demo | ...] [--domain ...]`
  - `verify [--lean] [--summary | --json]`, `report [--showcase | --map [CONCEPT] [--full] | --out PATH | --serve] [--domain ...]`
- **Unified Front Door, Silicon & Lean 4:** `analyze [INPUT] [--close]`, `silicon`, `showcase`, `lean-verify`, `self-test [--json | --summary]`
- **Core, Catalog & Unfolding:** `reveal [INPUT_OR_FILE]`, `cowork <INPUT>`, `multitool` (alias `swiss`), `catalog [--face I..IV] [--disambiguate R|epoch|im|negation|roles|all]`, `glossary [TERM] [--domain ...] [--text]`, `audit-cleaves`
- **Face I (Relational & Views):** `synthesize-scene <FILE>`, `repair-views <FILE> --views JSON`, `reciprocal-match <A> <B>`, `wrap-cleave <DATA>`
- **Face II (Discrete, Arithmetic & Streams):** `tessellate`, `anti-mirror`, `aha <EXPR>`, `appose`, `automaton-256`, `automaton-4096`
- **Faces III–IV (Networks, Geometry, Timing, Sightlines & Calibration):** `analyze-residuals <DATA>`, `holonomy-mesh`, `perspective`, `cyclotomic-shear`, `timing-jitter`, `postlinear` (alias `nonlinear`), `vision`, `engines` (aliases `disk-engines`, `hunt`)

### Runtime Verification & Scope Boundary
`python3 -B -O -m exact_residuals verify` (or `python3 -B -O PRCT_TOOL_a1.py self-test --summary` or `import exact_residuals as er; er.verify_all()`) runs **101 suites** with over 41,000 checks using non-strippable `require()` calls. Compare the results under `python3 -B` and `python3 -B -O`. Run `python3 -B -O -m exact_residuals verify --lean` for the core reports and namespace dependency check described above. [`benchmarks/real_world_audit.py`](../benchmarks/real_world_audit.py) covers the UC Berkeley 1973 and Charig 1986 examples, sharded 65,536-weight BF16 checks and the Operating Operators and Anti-Mirror audits. See [`SPECIFICATION.md`](SPECIFICATION.md) for the seven non-core routine groups using IEEE-754 `float` or `cmath` and the precision budgets for empirical benchmarks.
