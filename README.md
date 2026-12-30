# Exact Residuals — Recover the Evidence Lost in a Calculation

> **Navigation:** [`TheCosmicPattern`](https://github.com/TheCosmicPattern/TheCosmicPattern) › [Scene Atlas: Unknown source, certifiable target](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/ATLAS.md#what-can-be-certified-when-the-source-remains-unknown) › **`exact-residuals`** · [Proofs & Playbooks](docs/PROOFS_AND_PLAYBOOKS.md) · [Specification](docs/SPECIFICATION.md) · Peers: [`kernels`](https://github.com/TheCosmicPattern/kernels) · [`dossiers`](https://github.com/TheCosmicPattern/dossiers) · [`axioms`](https://github.com/TheCosmicPattern/axioms) · [`relational-distinction`](https://github.com/TheCosmicPattern/relational-distinction)

**A calculation can settle one question while leaving other relations undetermined.** A stratification weight, cycle cut, integer parity condition or bit-weight cliff can distinguish occurrences that the displayed answer identifies. Retaining the appropriate residual makes that distinction available to the next calculation. This zero-dependency Python `3.9+` + Lean 4 workbench (`import exact_residuals`, also `relative_perspectives`; `101` non-strippable verification suites) returns not only an answer, but the exact residual needed to test, reconstruct, or revise it in the next calculation. **These are domain-explicit residual maps with their own proofs, not one numerical correction applied everywhere.**

---

## Outstanding Findings

Every check below runs in exact Python `int`/`Fraction` arithmetic with zero third-party packages and explicit failing controls:

| Domain | Bottom-Line Verified Finding | Verification | Source |
|---|---|---|---|
| **Historical Causal Reversals** | Reproduces exact rational Simpson reversals on **UC Berkeley 1973** (`N = 4,526`: **`+14.16 → −4.26` pp**) and **Charig 1986 Kidney Stones** (`N = 700`: **`−4.57 → +5.37` pp**, exact `−8/175 → 3274803/61016000`), and brackets missing outcomes without silent imputation. | Exact `Fraction` + failing controls | [`benchmarks/real_world_audit.py`](benchmarks/real_world_audit.py) |
| **Zero-Smear Graph Fault Isolation & 5-vs.-6 Link Collapse** | Cycle-syndrome cuts isolate broken network/sensor edges with **0 smearing** on healthy vertices — where $L^2$ least squares shifts healthy nodes to `(29/8, 51/8)` and `25/2` instead of exact `(3, 7, 10/15)` — and prove that adding a 6th link matching the fitted heights eliminates **all** one-fault repairs where the 5-link diamond admits two (`test_bounded_graph.py`). | Exact cut theorem + `101` suites + Lean 4 (`bounded_graph_five_vs_six_link_repair_collapse`) | [`docs/PROOFS_AND_PLAYBOOKS.md`](docs/PROOFS_AND_PLAYBOOKS.md) |
| **Exact Integer Torsion Certificates** | Computes exact Smith Normal Form over $\mathbb{Z}$ to emit `mod-2 torsion` and insolubility certificates directly when rational elimination (`2x + 4y = 1; 6y = 6`) silently outputs halves (`x = −3/2, y = 1`). | Exact `Z/Q` + Lean 4 | [`examples/catch_four_lies.py`](examples/catch_four_lies.py) |
| **BF16 Cliffs, Packing & Sharded Audits** | Exposes 8-bit (`1.0`) and 15-bit (`2.0`) BF16 Hamming cliffs, checks Wind13 bit-exact packing vs. in-place SECDED (`224` single-bit repairs), streams `20,000`-row CSV audits, and inspects sharded `*.safetensors.index.json` headers in $O(\text{header})$ RAM. | Zero-dep CLI + GitHub Action + `pre-commit` | [`docs/SPECIFICATION.md`](docs/SPECIFICATION.md) · [`action.yml`](action.yml) |
| **Intervals, Recurrences & Collatz Witnesses** | Flags uncertified interval threshold crossings (`check_interval("1001/1000", "1/100", threshold=1)`), verifies exact Hankel recurrences and `UT0`–`UT8b` drift audits, and checks the `14,641`-map Collatz uniqueness & uniform `-2` carry defect (`D7`). | `101/101` suites under `-B -O` | [`collatz_operators_dissolved.py`](collatz_operators_dissolved.py) · [`relative_perspectives/frontiers.py`](relative_perspectives/frontiers.py) |

---

## Try Four Concrete Mechanisms in 5 Seconds

```bash
git clone https://github.com/TheCosmicPattern/exact-residuals.git
cd exact-residuals
python3 -B -O examples/catch_four_lies.py
```

```text
1) 2x + 4y = 1, 6y = 6  -> Q: {'x': '-3/2', 'y': '1'}  | Z: blocked by mod-2 torsion
2) Treatment vs. dept   -> Pooled: 27/40 vs 21/40 (+3/20) | Adjusted: 11/20 vs 13/20 (-1/10) [SIMPSON'S REVERSAL]
3) 5-edge graph (10,15) -> L2 fit: [0, 29/8, 51/8, 25/2]  | Exact repairs: [0, 3, 7, 15] or [0, 3, 7, 10]
4) BF16 step across 2.0 -> 15 bits flip (0x3FFF -> 0x4000) | Wind13: 32B -> 27B (bit-exact=True)
   Interval 1.001 ± 0.01 vs 1 -> TRUNCATION TRAP: true value spans [991/1000, 1011/1000]
```

*(Full runnable script: [`examples/catch_four_lies.py`](examples/catch_four_lies.py) · Historical Berkeley 1973 & Charig 1986 audits: [`benchmarks/real_world_audit.py`](benchmarks/real_world_audit.py) · Proofs: [`docs/PROOFS_AND_PLAYBOOKS.md`](docs/PROOFS_AND_PLAYBOOKS.md).)*

Each example prints the input, standard output, exact obstruction, and failing twin — exposing four distinct mechanisms (not one numerical tweak applied everywhere):

1. **Integer parity vs. rational division (`solve`):** `2x + 4y` is always even while the right-hand side is `1`. Rational elimination hides that obstruction behind `x = -3/2`; integral Smith Normal Form surfaces the `mod-2` insolubility certificate directly (the same lattice structure scaling to elliptic-curve descent in [`bsd`](https://github.com/TheCosmicPattern/bsd)).
2. **Stratified weights, positivity & missing data (`causal`):** On the synthetic table (`27/40` vs. `21/40`, `+15` pp pooled; `−10` pp inside every department), standardizing department weights flips the contrast — while reassigning departments to match treatment in [`examples/the_one_walkthrough.py`](examples/the_one_walkthrough.py) removes within-department overlap completely (`causal` interpretation always requires a valid adjustment set). With one unknown outcome in group 1 and one failure in group 2, the script reports both exact endpoints (`[50, 100]` pp) rather than inventing a point estimate.
3. **Minimal cycle repairs vs. $L^2$ smearing (`inspect`):** On the five-edge graph, two paths to vertex 3 read `3 + 7 = 10` and `7 + 8 = 15`. Correcting edge 1 yields `15`; correcting edge 3 yields `10`; the five readings alone cannot pick between them, while least squares compromises at `25/2` and corrupts healthy intermediate nodes. Adding one independent `0 → 3` reading of `15` resolves the repair uniquely; see also [selecting the next linear measurement by target-variance return](docs/PROOFS_AND_PLAYBOOKS.md#select-the-next-linear-measurement-by-its-actual-returned-residual) and [when a silent return conceals motion](docs/PROOFS_AND_PLAYBOOKS.md#can-the-return-distinguish-motion).
4. **Weighted bit cliffs vs. unweighted code distance (`weights`, `check_interval`):** Adjacent BF16 words jump across `8` bits at `1.0` (`0x3F7F → 0x3F80`) and `15` bits at `2.0` (`0x3FFF → 0x4000`). Flipping mantissa bit `6` shifts magnitude `64×` as much as bit `0` at identical Hamming distance `1` — the exact mechanism behind the `188.54 → 2,254.94` perplexity collapse documented in [`kernels/docs/POSTMORTEM.md`](https://github.com/TheCosmicPattern/kernels/blob/1edc6af/docs/POSTMORTEM.md). Wind13 preserves original words losslessly; in-place SECDED restores the *encoded* block using two partner low bits.

---

## Start With What You're Working On

| If you work with... | Run one command right now | Python entrypoint (`import exact_residuals as er`) |
| :--- | :--- | :--- |
| **Tabular data & causal audits** (Simpson reversals, pairwise XOR confounders, downstream echo columns, CSV key breaks) | `python3 -m exact_residuals causal study.csv -t drug -o recovery --explain` | `causal_effect(...)`, `stream_table_audit(...)`, `compare(left, right)` |
| **Exact solvers, matrices & sensor graphs** ($\mathbb{Z}$-torsion, Q-LLL, inertia, stretch/curl, zero-smear cut faults, edge bounds) | `python3 -m exact_residuals inspect "[[2,1],[1,2]]" --explain` | `solve(...)`, `inspect(...)`, `hodge_helmholtz_graph_solve(...)` |
| **[Can one clock explain every arrival?](docs/PROOFS_AND_PLAYBOOKS.md#can-one-clock-explain-every-arrival)** · Four zero phases hide a change of turn. Could 565 come next? | `python3 -m exact_residuals timing-jitter --ticks 0,100,300,400 --period 100 --jitter-bound 50 --summary` | Compare period 100 with every allowed period. [Let the arrivals determine the least bound](docs/PROOFS_AND_PLAYBOOKS.md#what-can-the-arrivals-tell-us-before-we-choose-a-period) with `inspect([0,100,300,400])["answer"]["free_clock"]`. Try changing which events share an error. |
| **Neural weights & `.safetensors`** (bit-exact BF16 packing, in-place fault repair, sharded header checks) | `python3 -m exact_residuals weights --demo` | `protect_weights(...)`, `heal_weights(...)`, `audit_safetensors_weights(...)` |
| **Numerical bounds, recurrences & reflexive drift** (interval guards, exact Hankel recurrences, real-data `UT2` collapse, `UT0`–`UT8b`) | `python3 -m exact_residuals tessellate --collapse-data "0.1,0.6,0.6" --summary` | `check_interval(...)`, `audit_real_data_early_collapse(...)`, `audit_user_reflexive_drift(...)`, `audit_operating_operators()` |
| **Pure bitspace algebra, layout separation, RRNS CRT & self-audit** (16-op crossing lens, dynamic `[2^m, 2^m-m-1, 4]` SECDED, Mersenne, WHT, live AST self-audit) | `python3 -m exact_residuals bitspace --self-audit --summary` | `audit_bitspace_playdough()`, `classify_binary_operator(...)`, `audit_layout_vs_value_middle(...)`, `rrns_crt_membrane(...)`, `self_audit_package()` |

**Interactive browser workbench (`0` JS/Python dependencies):** Run `python3 -B -O -m exact_residuals report --serve` to test all six traps live with sliders, cycle graphs, and BF16 bit flips.

---

<a id="one-simple-rule-underneath-all-of-them"></a>

## Read the Reported Exact Balance

Whenever a diagnostic supplies an additive or XOR decomposition, its report retains every term with declared units and operation:

```text
estimate + offset + remainder == whole
Visible Readout (d_j, Sigma) (+) Relocated Channel (c_j, Delta, z) == Exact State
```

Each tool retains its own mathematical predicate: for an additive group section $s$ of $q$, $x - s(q(x)) \in \ker q$; for `2x + 4y = 1`, the stronger reading is an integer insolubility certificate rather than a real-valued correction; table, graph, and interval modules keep their own derivations. Across the workshop, the same evaluation-order discipline explains why apparent zeros in a collapsed readout relocate information instead of destroying it — from **Mask 61** ($d_{\mathrm{vis}} = (0,\dots,0)$ carrying `100%` of state in $c = (2,\dots,2)$) and the excised diagonal $\Sigma = 14$ (resolved by pairing $\Delta$ with $\Sigma$ in [`dossiers`](https://github.com/TheCosmicPattern/dossiers/blob/main/demonstrators/spectral_deconvolution_and_secded_stream.py)), to the binary64 k-statistic rounding fiber (diameter `> 6.972×10²⁸³`, forcing an algorithm-independent worst-case error `> 3.486×10²⁸³` across the Pearson kurtosis sign-cleave $c_N = (N^2 - 3)/(N - 1)^2 = 1 + 2(N - 2)/(N - 1)^2$), to **unread vs. measured zero** (where leaving a channel unread raises minimal shared marks from `3 → 4`, whereas measuring `0` collapses them to `2` in [`TheCosmicPattern`](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/RESEARCH.md)). Domain-specific labels are translations of the reported values, not identification of the underlying mechanisms. Add `--domain {plain,ml,data,signal,systems,physics,prct}` on any CLI command (or `.in_domain(...)` in Python) to translate status labels into your field's terminology **without changing a single computed number**, or view the full alignment table via `python3 -m exact_residuals report --map`.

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

*(Install locally via `pip install -e .` to add `exact-residuals`, `prct`, and `rp` to your `PATH`.)*

---

## Use on Any Repository (CLI, GitHub Action, or `pre-commit`)

Stream-check `.csv`/`.tsv`/`.jsonl` tables, inspect `.safetensors` and `*.safetensors.index.json` headers in $O(\text{header})$ memory, and compute an associative Mersenne-61 tree digest with zero dependencies:

```bash
python3 -B -O -m exact_residuals inspect .
```

GitHub Actions (writes a separate JSON report per step at `${{ steps.audit.outputs.report-json }}`; `command` defaults to `inspect` or accepts `weights`; `strict` and `json` require exact `true`/`false`):

```yaml
- uses: actions/checkout@v4
- uses: TheCosmicPattern/exact-residuals@9921f095f7a07c01f3abf1ddf67da27f144a277d
  id: audit
  with:
    target: .   # directory, data.csv, model.safetensors, or weights.safetensors.index.json
```

Local [`pre-commit` hooks](.pre-commit-hooks.yaml):

```yaml
repos:
  - repo: https://github.com/TheCosmicPattern/exact-residuals
    rev: ca78c8c8c845fa60fb2bf75948aa3f778c09316c
    hooks:
      - id: exact-residuals-inspect
      - id: exact-residuals-weights
```

---

## Scope Limits & What This Does Not Do

- **Storage accounting:** Sixteen BF16 words take `32` bytes; when exponents span at most `31` steps, a Wind13 row takes `27` bytes including its header. Tiered payloads omit permutation indices; in-place SECDED restores the *encoded* block, whose numerical effect (including winner flips in exact dots) is demonstrated in [`kernels/commit/1edc6af`](https://github.com/TheCosmicPattern/kernels/commit/1edc6af).
- **Not a float GPU matrix runtime:** Core math runs in exact Python `int` and `Fraction` (with zero-import duck-typed hooks for PyTorch, NumPy, Pandas, and Polars); the `7` isolated helper/test routines using `float`/`cmath` are enumerated in [`docs/SPECIFICATION.md`](docs/SPECIFICATION.md).
- **Finite algebraic frontier witnesses:** [`collatz_operators_dissolved.py`](collatz_operators_dissolved.py) and [`relative_perspectives/frontiers.py`](relative_perspectives/frontiers.py) verify finite witnesses (`2(q - 1)` mod-24 commutator, uniform `-2` carry defect, `14,641`-map check `D7`). Full infinite-frontier standings and open boundaries live in [`collatz`](https://github.com/TheCosmicPattern/collatz) and [`relational-distinction`](https://github.com/TheCosmicPattern/relational-distinction).

---

## Verify Everything Locally (Python + Lean 4)

```bash
python3 -B -O -m exact_residuals verify --python          # all 101 suites (non-strippable under -B -O)
python3 -B -O benchmarks/real_world_audit.py              # Berkeley 1973, Charig 1986 & sharded BF16
python3 -B -O -m unittest discover -s tests -v            # stdlib unit suite
python3 -B -O examples/the_one_walkthrough.py             # end-to-end walkthrough
python3 -B -O collatz_operators_dissolved.py              # exact operator-placement verifier
python3 -B -O -m exact_residuals verify --lean            # verify named Lean 4.36 reports from source
```

---

## Peer Repositories, Documentation & License

- **Peers across [`TheCosmicPattern`](https://github.com/TheCosmicPattern):** Pairs with [`relational-distinction`](https://github.com/TheCosmicPattern/relational-distinction) (bare-`Init` Lean 4 monograph · [`CROSS_KERNEL_MAP.md`](https://github.com/TheCosmicPattern/relational-distinction/blob/main/lean/CROSS_KERNEL_MAP.md)) and [`axioms`](https://github.com/TheCosmicPattern/axioms) (base-free relational grammar), sharing zero-smear graph cut theory with [`dossiers`](https://github.com/TheCosmicPattern/dossiers) & [`notes`](https://github.com/TheCosmicPattern/notes) (`E3`), real-checkpoint BF16 measurements with [`kernels`](https://github.com/TheCosmicPattern/kernels), `[7,4,3]` chart checks with [`Rubicon`](https://github.com/TheCosmicPattern/Rubicon), and finite algebraic witnesses with [`collatz`](https://github.com/TheCosmicPattern/collatz) & [`bsd`](https://github.com/TheCosmicPattern/bsd).
- **Documentation & compatibility:** [`ARCHITECTURE.md`](ARCHITECTURE.md) · [`llms.txt`](llms.txt) · [`docs/SPECIFICATION.md`](docs/SPECIFICATION.md) · [`docs/PROOFS_AND_PLAYBOOKS.md`](docs/PROOFS_AND_PLAYBOOKS.md) · [`docs/COLLATZ_OPERATORS_DISSOLVED.md`](docs/COLLATZ_OPERATORS_DISSOLVED.md) · [`PRCT_TOOL_a1.py`](PRCT_TOOL_a1.py) (100% backward-compatible imports).
- **License & governance:** [Apache-2.0](LICENSE) · [`NOTICE`](NOTICE) · [`CITATION.cff`](CITATION.cff) · [`AI_USE.md`](AI_USE.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md) · [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).

[Explore connected scenes](https://github.com/TheCosmicPattern/TheCosmicPattern/blob/main/ATLAS.md#what-can-be-certified-when-the-source-remains-unknown) · [Workshop Root (`TheCosmicPattern`)](https://github.com/TheCosmicPattern/TheCosmicPattern)
