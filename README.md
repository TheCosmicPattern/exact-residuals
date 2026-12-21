# Exact Residuals — Recover the Evidence Lost in a Calculation

**A clinical comparison flips from `−4.57` to `+5.37` percentage points when stone-size groups are kept; a broken graph link isolates cleanly with `0` smearing where least squares corrupts every healthy node; a rational linear solver emits `x = −3/2` while hiding that no integer solution exists.** `exact-residuals` is a zero-dependency Python `3.9+` + Lean 4 workbench (`101` non-strippable verification suites) that returns not only an answer, but the exact obstruction, residual, or repair needed to audit and reconstruct it.

## Headline Findings

Every check below runs in pure Python `int`/`Fraction` arithmetic with zero third-party packages (click straight into the verifier, benchmark, or proof):

| Domain | Bottom-Line Result | Verification | Source |
|---|---|---|---|
| **Historical Causal Reversals** | Reproduces exact rational Simpson reversals on **UC Berkeley 1973** (`N = 4,526`: **`+14.16 → −4.26` pp**) and **Charig 1986 Kidney Stones** (`N = 700`: **`−4.57 → +5.37` pp**, exact `−8/175 → 3274803/61016000`), and bounds missing outcomes without silent imputation. | Exact `Fraction` + failing controls | [`benchmarks/real_world_audit.py`](benchmarks/real_world_audit.py) |
| **Zero-Smear Graph Fault Isolation** | Cycle-syndrome cuts isolate broken network/sensor edges with **0 smearing** on healthy vertices — where $L^2$ least squares corrupts healthy nodes to `(29/8, 51/8)` and `25/2` instead of exact `(3, 7, 10/15)` — extending to group-valued links. | Exact proof + `101` suites + Lean 4 | [`docs/PROOFS_AND_PLAYBOOKS.md`](docs/PROOFS_AND_PLAYBOOKS.md) |
| **Exact Integer Torsion Certificates** | Computes exact Smith Normal Form over $\mathbb{Z}$ to surface `mod-2 torsion` and insolubility certificates directly when rational elimination (`2x + 4y = 1; 6y = 6`) silently emits halves (`x = −3/2, y = 1`). | Exact `Z/Q` + Lean 4 | [`examples/catch_four_lies.py`](examples/catch_four_lies.py) |
| **BF16 Cliffs, Packing & Sharded Audits** | Exposes 8-bit (`1.0`) and 15-bit (`2.0`) BF16 Hamming cliffs, checks Wind13 bit-exact packing vs. in-place SECDED (`224` single-bit repairs), streams `20,000`-row CSV audits, and inspects sharded `*.safetensors.index.json` headers in $O(\text{header})$ RAM. | Zero-dep CLI + GitHub Action + pre-commit | [`docs/SPECIFICATION.md`](docs/SPECIFICATION.md) · [`action.yml`](action.yml) |
| **Interval, Recurrence & Collatz Witnesses** | Flags uncertified interval threshold crossings (`check_interval("1001/1000", "1/100", threshold=1)`), checks exact Hankel recurrences and `UT0`–`UT8b` drift audits, and verifies the `14,641`-map Collatz uniqueness & uniform `-2` carry defect. | `101/101` suites under `-B -O` | [`collatz_operators_dissolved.py`](collatz_operators_dissolved.py) · [`relative_perspectives/frontiers.py`](relative_perspectives/frontiers.py) |

Run the four examples below, then [`benchmarks/real_world_audit.py`](benchmarks/real_world_audit.py) for the `700`-case Charig table and `4,526`-case Berkeley table. The treatment contrast is pooled versus stone-size-standardized arithmetic; causal interpretation requires a valid adjustment set. The [exact cut condition](docs/PROOFS_AND_PLAYBOOKS.md) characterizes when graph recovery is possible for every allowed fault, including group-valued links; a new sensor's [target-variance return](docs/PROOFS_AND_PLAYBOOKS.md#select-the-next-linear-measurement-by-its-actual-returned-residual) can be nonzero even when a larger total-variance improvement would leave the intended reading untouched. These are different residuals with explicit maps, not one numerical correction applied to every domain.

The package (`import exact_residuals`, also available as `relative_perspectives`) uses Python 3.9+ with no external dependencies. The report convention `estimate + offset + remainder == whole` offers reproducible balances where those quantities share a declared operation and units. The solver, graph, table, interval and weight tools retain their own mathematical predicates. The [proof guide](docs/PROOFS_AND_PLAYBOOKS.md) covers the Python suites and named Lean checks, including [when a silent return conceals motion](docs/PROOFS_AND_PLAYBOOKS.md#can-the-return-distinguish-motion).

```bash
git clone https://github.com/TheCosmicPattern/exact-residuals.git
cd exact-residuals
python3 -B -O examples/catch_four_lies.py
```

The command runs the four examples below, including the exact input, result and obstruction or failing control.

## How to read those four catches

1. **Rational elimination vs. integer counts (`solve`).** Over fractions, `2x + 4y = 1; 6y = 6` solves cleanly to `x = -3/2, y = 1`. When your variables are whole items (`Z`), a rational answer alone does not report the obstruction that `2x + 4y` is always even while the right side is `1`. Computing exact Smith Normal Form over integers surfaces `mod-2 torsion` directly instead of silently emitting halves.
2. **Which groups can be compared?** Across the synthetic table the success rates are `27/40` and `21/40`, a gap of 15 percentage points. Within each department the gap is −10 points. Giving both groups the same department weights therefore reverses the pooled result. In the [walkthrough](examples/the_one_walkthrough.py), reassign department to match treatment while keeping every treatment and outcome. The pooled gap remains 15 points. Each department now contains only one group, so its within-department contrast is unavailable. Interpreting an adjusted gap as causal also requires a reason to adjust for department.
   A missing outcome changes even the pooled comparison. With one success and one unknown in the first group, and one observed failure in the second, the gap can be either 50 or 100 percentage points. The command reports both endpoints.
3. **Which sensor reading needs correction?** In the five-edge example, one path to vertex 3 totals `3 + 7 = 10`. Another totals `7 + 8 = 15`. The direct reading between the intermediate vertices agrees with both paths up to that point. Correcting edge 1 admits 15 at vertex 3. Correcting edge 3 admits 10. Least squares gives `25/2` there and shifts the two intermediate values to `29/8` and `51/8`. The five readings cannot choose between the two single-edge repairs. Run `inspect` to see both. An independent reading of 15 from vertex 0 to vertex 3 settles which repair fits.
4. **How much can one bit change a weight?** The adjacent BF16 words at 1.0 differ in eight bits (`0x3F7F → 0x3F80`). At 2.0, fifteen bits change (`0x3FFF → 0x4000`). Wind13 preserves the original words. The separate in-place error-correction example stores check bits in the low bits of partner weights. Repair recovers the **encoded** word. For an interval that crosses a numerical threshold, try `check_interval("1001/1000", "1/100", threshold=1)`.
   In the recorded 30-layer model experiment, snapping mantissas to nearby Hamming codewords increased perplexity from 188.54 to 2,254.94. A flip in bit 6 changes the mantissa by 64 times as much as a flip in bit 0. Both have Hamming distance one. [Kernels experiment](https://github.com/TheCosmicPattern/kernels/blob/1edc6af/docs/POSTMORTEM.md)

---

## Start With What You're Working On

| If you work with... | Run one command right now | Python entrypoint (`import exact_residuals as er`) |
| :--- | :--- | :--- |
| **Tabular data & causal audits** (Simpson's paradox, pairwise XOR confounders, downstream echo columns, CSV key breaks) | `python3 -m exact_residuals causal study.csv -t drug -o recovery --explain` | `causal_effect(...)`, `stream_table_audit(...)`, `compare(left, right)` |
| **Exact solvers, matrices & sensor graphs** ($\mathbb{Z}$-torsion, Q-LLL, inertia, stretch/curl, zero-smear cut faults, edge bounds) | `python3 -m exact_residuals inspect "[[2,1],[1,2]]" --explain` | `solve(...)`, `inspect(...)`, `hodge_helmholtz_graph_solve(...)` |
| **Neural weights & `.safetensors`** (bit-exact BF16 packing, in-place fault repair and sharded comparison) | `python3 -m exact_residuals weights --demo` | `protect_weights(...)`, `heal_weights(...)`, `audit_safetensors_weights(...)` |
| **Numerical bounds, recurrences, early-collapse & anti-mirror** (interval guards, exact Hankel recurrences, real-data `UT2` collapse, self-fed drift, `UT0`–`UT8b`) | `python3 -m exact_residuals tessellate --collapse-data "0.1,0.6,0.6" --summary` | `check_interval(...)`, `audit_real_data_early_collapse(...)`, `audit_user_reflexive_drift(...)`, `audit_operating_operators()` |
| **Pure bitspace algebra, vision phase/layout, RRNS CRT & self-audit** (16-op crossing lens, dynamic `[2^m, 2^m-m-1, 4]` SEC-DED, emergent Mersenne, coprime phase + WHT, layout separation, live AST self-audit) | `python3 -m exact_residuals bitspace --self-audit --summary` | `audit_bitspace_playdough()`, `classify_binary_operator(...)`, `audit_layout_vs_value_middle(...)`, `rrns_crt_membrane(...)`, `self_audit_package()` |

**Interactive browser workbench (`0` JS/Python dependencies):** Run `python3 -B -O -m exact_residuals report --serve` to play with all six traps interactively with live sliders, cycle graphs, and BF16 bit flips.

---

<a id="one-simple-rule-underneath-all-of-them"></a>

## Read the reported exact balance

Where a diagnostic supplies an additive or XOR decomposition, the report retains its terms with explicit units and operation:

```text
estimate + offset + remainder == whole
```

The report's terms must be interpreted through the particular computation. For an additive section $s$ of a group map $q$, $x-s(q(x))$ belongs to the kernel. For the integer equation above, the stronger reading is an insolubility certificate, not a real-valued correction to the integer answer. The table, graph and interval examples use different predicates and need their own derivations. Domain-specific labels are translations of the reported values, not identification of the underlying mechanisms.

- **Why terminology adapts to your field (`--domain`):** A remainder means an **ECC bit residual / quantization gap** in ML, a **confounder / collision discrepancy** in CSV pipelines, a **sub-cycle phase slip** in control & timing, or an **isolated edge defect** in networks.
- Add `--domain {plain,ml,data,signal,systems,physics,prct}` on any CLI command (or call `.in_domain(...)` on any report) to translate status labels and balance rows into your field's terms **without changing a single computed number**, or inspect the full alignment table via `python3 -m exact_residuals report --map`.

```python
import exact_residuals as er  # `import relative_perspectives` also works identically

eq = er.solve("2x + 4y = 1; 6y = 6")
assert eq["answer"]["solvable_over_Q"] and not eq["answer"]["solvable_over_Z"]

g = er.inspect([("NYC", "BOS", 3), ("BOS", "DC", 7), ("NYC", "DC", 15)])
repairs = g.in_domain("systems")["answer"]["minimum_repairs"]
print([r["fault_edge_labels"] for r in repairs])  # [['NYC->BOS'], ['BOS->DC'], ['NYC->DC']]

iv = er.check_interval("1001/1000", "1/100", threshold=1)
assert iv["answer"]["truncation_misleads"]
```

*(Install as a package locally via `pip install -e .` to add the `exact-residuals`, `prct`, and `rp` CLI commands directly to your `PATH`.)*

---

## Use on Any Repository (CLI, GitHub Action, or pre-commit)

Audit your repository tree—stream-checking `.csv`/`.tsv`/`.jsonl` tables, verifying `.safetensors` and `*.safetensors.index.json` headers in $O(\text{header})$ memory, and computing an associative Mersenne-61 tree digest—with zero third-party dependencies:

```bash
python3 -B -O -m exact_residuals inspect .
```

To audit the checked-out repository, add these steps to a GitHub Actions job:

```yaml
- uses: actions/checkout@v4
- uses: TheCosmicPattern/exact-residuals@9921f095f7a07c01f3abf1ddf67da27f144a277d
  id: audit
  with:
    target: .   # directory, data.csv, model.safetensors, or weights.safetensors.index.json
```

The [audit action](action.yml) writes a separate report for each invocation. This step's JSON path is `${{ steps.audit.outputs.report-json }}`. The default command is `inspect`. Use `weights` to request a weight audit. Both `strict` and `json` accept `true` or `false`. A misspelling fails the step.

For local commits, add the [hooks](.pre-commit-hooks.yaml) to `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/TheCosmicPattern/exact-residuals
    rev: ca78c8c8c845fa60fb2bf75948aa3f778c09316c
    hooks:
      - id: exact-residuals-inspect
      - id: exact-residuals-weights
```

---

## What Broke on the Way Here — And What This Does Not Do

Following the empirical standard of sibling C99 repository [`TheCosmicPattern/kernels`](https://github.com/TheCosmicPattern/kernels), negative results and scope limits sit next to the passing checks:

- **What does the storage measurement include?** Sixteen BF16 words occupy 32 bytes. When their exponents span at most 31 steps, their Wind13 row takes 27 bytes including its header. Wider rows can be split into tiers. The reported tier payload omits the indices used to put the words back in order. The separate SECDED example uses two low bits per partner weight. Its 224 single-bit repairs restore the encoded block. The numerical effect of the encoding, including a change of winning row in an exact dot product, is demonstrated in [Kernels](https://github.com/TheCosmicPattern/kernels/commit/1edc6af).
- **Historical-table and synthetic-weight benchmarks (`benchmarks/real_world_audit.py`):** Reproduces classic Simpson reversals on **UC Berkeley 1973 Admissions** (`Bickel et al., Science 1975`, `N = 4,526`: `+14.16 -> -4.26` percentage points) and **Charig et al. (1986) Kidney Stones** (`BMJ 1986`, `N = 700`: `-4.57 -> +5.37` percentage points (`-8/175 -> 3274803/61016000`)), scans sharded `*.safetensors.index.json` checkpoints in $O(\text{header})$ RAM, and streams `20,000`-row CSV key audits in bounded memory.
- **Not a float GPU matrix runtime:** Core math runs exclusively in exact Python `int` and `Fraction` (with duck-typed zero-import support for live PyTorch tensors, NumPy arrays, and Pandas/Polars DataFrames); `7` explicitly isolated helper/test routines using `float`/`cmath` are enumerated in [`docs/SPECIFICATION.md`](docs/SPECIFICATION.md).
- **Exact finite algebraic verifiers:** Modules in [`relative_perspectives/frontiers.py`](relative_perspectives/frontiers.py) and [`collatz_operators_dissolved.py`](collatz_operators_dissolved.py) verify exact finite algebraic witnesses (including the `2(q - 1)` commutator law separating `3x + 1` from `3x + q` at modulus `24`, the uniform `-2` $2$-adic complement-carry defect at $n = 0$, and the $14{,}641$-map unrestricted halving-uniqueness check `D7`). The full nonsymmetric scene-level closures and single-carrier scope boundaries live in sibling repositories `collatz` and `relational-distinction` (`§§6–6A, 8.1`).

---

## Verify Everything Locally (Python + Lean 4)

```bash
# Run all 101 verification suites (non-strippable under -B -O)
python3 -B -O -m exact_residuals verify --python

# Run UC Berkeley 1973, Charig 1986 & 65K-weight sharded BF16 benchmarks
python3 -B -O benchmarks/real_world_audit.py

# Run zero-dependency unittest suite and end-to-end walkthroughs
python3 -B -O -m unittest discover -s tests -v
python3 -B -O examples/the_one_walkthrough.py
python3 -B -O collatz_operators_dissolved.py

# Verify the named reports and namespace dependencies from source with Lean 4.36
python3 -B -O -m exact_residuals verify --lean
```

---

## Part of [`TheCosmicPattern`](https://github.com/TheCosmicPattern)

`exact-residuals` is the everyday Python + Lean 4 diagnostics workbench inside [`TheCosmicPattern`](https://github.com/TheCosmicPattern), directly paired with:
- **[`relational-distinction`](https://github.com/TheCosmicPattern/relational-distinction)** (`147`-theorem Lean 4 monograph) & **[`axioms`](https://github.com/TheCosmicPattern/axioms)** (first-principles zero-float relational grammar);
- **[`kernels`](https://github.com/TheCosmicPattern/kernels)** (C99 single-header `Wind13` / exact-dot / SECDED implementations on `SmolLM2-135M-Instruct`) & **[`dossiers`](https://github.com/TheCosmicPattern/dossiers)** (`19` standalone applied demonstrators);
- **[`collatz`](https://github.com/TheCosmicPattern/collatz)** (full pure-order `3x + 1` dynamics behind `collatz_operators_dissolved.py`) & **[`Rubicon`](https://github.com/TheCosmicPattern/Rubicon)** (finite-code chart & governance boundary).

---

## Documentation, Navigation & Licensing

- **Developer navigation & module map:** [`ARCHITECTURE.md`](ARCHITECTURE.md) · [`llms.txt`](llms.txt)
- **Mathematical spec & 18 safeguards:** [`docs/SPECIFICATION.md`](docs/SPECIFICATION.md)
- **Proofs, 101-suite index & 11 CLI playbooks:** [`docs/PROOFS_AND_PLAYBOOKS.md`](docs/PROOFS_AND_PLAYBOOKS.md)
- **Modular-complement operator placement verifier:** [`docs/COLLATZ_OPERATORS_DISSOLVED.md`](docs/COLLATZ_OPERATORS_DISSOLVED.md)
- **Backward compatibility:** [`PRCT_TOOL_a1.py`](PRCT_TOOL_a1.py) and `import relative_perspectives` retain 100% compatibility with all historical symbols.
- **License & governance:** [Apache-2.0](LICENSE) · [`NOTICE`](NOTICE) (defensive prior-art disclosure) · [`CITATION.cff`](CITATION.cff) · [`AI_USE.md`](AI_USE.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md) · [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)

[Explore connected scenes](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/ATLAS.md#what-can-be-certified-when-the-source-remains-unknown) · [Workshop map](https://github.com/TheCosmicPattern/TheCosmicPattern).
