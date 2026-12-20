# Exact Residuals — recover the evidence lost in a calculation

A Python workbench for exact linear systems, inconsistent graph measurements, grouped tables, intervals and weight arithmetic. Return not just an answer but the information needed to test, reconstruct or revise it in the next calculation.

**A treatment comparison changes from `−4.57` to `+5.37` percentage points when stone-size groups are retained. A broken graph link can be isolated without moving the healthy node values. A rational solution can be accompanied by an exact certificate that no integer solution exists.** The same approach separates lossless BF16 weight packing from parity-based fault protection.

Run the four examples below, then [`benchmarks/real_world_audit.py`](benchmarks/real_world_audit.py) for the `700`-case Charig table and `4,526`-case Berkeley table. The treatment contrast is pooled versus stone-size-standardized arithmetic; causal interpretation requires a valid adjustment set. The [exact cut condition](docs/PROOFS_AND_PLAYBOOKS.md) characterizes when graph recovery is possible for every allowed fault, including group-valued links; a new sensor's [target-variance return](docs/PROOFS_AND_PLAYBOOKS.md#select-the-next-linear-measurement-by-its-actual-returned-residual) can be nonzero even when a larger total-variance improvement would leave the intended reading untouched. These are different residuals with explicit maps, not one numerical correction applied to every domain.

The package (`import exact_residuals`, also available as `relative_perspectives`) uses Python 3.9+ with no external dependencies. The identity `estimate + offset + remainder == whole` connects the solver, graph, table, interval and weight tools. The [proof guide](docs/PROOFS_AND_PLAYBOOKS.md) covers the Python suites and named Lean checks, including [when a silent return conceals motion](docs/PROOFS_AND_PLAYBOOKS.md#can-the-return-distinguish-motion).

```bash
git clone https://github.com/TheCosmicPattern/exact-residuals.git
cd exact-residuals
python3 -B -O examples/catch_four_lies.py
```

```text
Exact Residuals — Four Everyday Shortcuts Caught Live
============================================================

1) Integer vs. Rational Trap: `2x + 4y = 1; 6y = 6`
   Naive R/Q solver : {'x': '-3/2', 'y': '1'}
   Exact integer Z  : Rational solution exists ({x=-3/2, y=1}), cleanly blocked over Z by mod-2 torsion.

2) Pooled Study Reversal (`drug` -> `ok`)
   Pooled average   : 27/40 vs 21/40 (diff=3/20)
   Causal P(Y|do(X)): 11/20 vs 13/20 (diff=-1/10)
   Finding          : SIMPSON'S REVERSAL via [dept]: observational gap 3/20 flips to causal gap -1/10.

3) Single Broken Sensor Link (`0->1->3->2->0`)
   L2 smeared nodes : ['0', '29/8', '51/8', '25/2']
   Zero-smear nodes : ['0', '3', '7', '15'] (isolated edge [1])

4) BF16 Power-of-Two Cliff (exp `0x7F -> 0x80` at `2.0`) & Interval Truncation
   Naive Hamming    : flips 8 exponent bits (15 word bits across 0x3FFF -> 0x4000; up to 3x relative snap error)
   Wind13 + SECDED  : Packed 16 weights: 32B -> 27B Wind13 (bit-exact=True), plus 16.0 bpw SECDED fault protection.
   Interval guard   : TRUNCATION TRAP (AMBIGUOUS): naive estimate says > 1, but true value can fall anywhere in [991/1000, 1011/1000].
```

## How to read those four catches

1. **Rational elimination vs. integer counts (`solve`).** Over fractions, `2x + 4y = 1; 6y = 6` solves cleanly to `x = -3/2, y = 1`. When your variables are whole items (`Z`), a rational answer alone does not report the obstruction that `2x + 4y` is always even while the right side is `1`. Computing exact Smith Normal Form over integers surfaces `mod-2 torsion` directly instead of silently emitting halves.
2. **Pooled averages vs. stratified cause (`causal_effect`).** Pooling the synthetic example makes the treatment success rate look `15` percentage points higher (`27/40` vs `21/40`, difference `+3/20`). Stratifying by `dept` (or scanning pairwise XOR confounders automatically) evaluates the exact rational backdoor formula `P(Y | do(X))` and catches the reversal to `−10` percentage points (`-1/10`) under the example’s declared adjustment model.
3. **Least squares vs. localized faults (`inspect`).** On the five-edge, four-node graph in the example, edge `1` carries a `-5` error while every other edge matches clean potentials `[0, 3, 7, 15]`. Least-squares smoothing spreads that `-5` across all three non-anchor vertices (`29/8, 51/8, 25/2`), blaming healthy links. Cycle-cut isolation recovers `[0, 3, 7, 15]` and tags edge `[1]` alone.
4. **Unordered Hamming distances vs. magnitude boundaries (`protect_weights`, `check_interval`).** Crossing `1.0` (`0x3F7F -> 0x3F80`, exponent `0x7E -> 0x7F`) toggles `8` word bits in a single value step, and crossing `2.0` (`0x3FFF -> 0x4000`, exponent `0x7F -> 0x80`) toggles all `8` exponent bits (`15` word bits total), so unweighted binary Hamming snapping introduces huge relative errors—while `Wind13` packs weights losslessly (`32B -> 27B`, zero bit loss) and keeps parity checks strictly inside partner-LSB SECDED error healing (`16.0 bpw`). Meanwhile, `check_interval("1001/1000", "1/100", threshold=1)` catches that `1.001 +- 0.01` straddles `1` before code branches on point estimates.

---

## Start With What You're Working On

| If you work with... | Run one command right now | Python entrypoint (`import exact_residuals as er`) |
| :--- | :--- | :--- |
| **Tabular data & causal audits** (Simpson's paradox, pairwise XOR confounders, downstream echo columns, CSV key breaks) | `python3 -m exact_residuals causal study.csv -t drug -o recovery --explain` | `causal_effect(...)`, `stream_table_audit(...)`, `compare(left, right)` |
| **Exact solvers, matrices & sensor graphs** ($\mathbb{Z}$-torsion, Q-LLL, inertia, stretch/curl, zero-smear cut faults, edge bounds) | `python3 -m exact_residuals inspect "[[2,1],[1,2]]" --explain` | `solve(...)`, `inspect(...)`, `hodge_helmholtz_graph_solve(...)` |
| **Neural weights & `.safetensors`** (bit-exact `Wind13`, `0`-added-RAM SECDED ECC, sharded diffing) | `python3 -m exact_residuals weights --demo` | `protect_weights(...)`, `heal_weights(...)`, `audit_safetensors_weights(...)` |
| **Numerical bounds, recurrences, early-collapse & anti-mirror** (interval guards, exact Hankel recurrences, real-data `UT2` collapse, self-fed drift, `UT0`–`UT8b`) | `python3 -m exact_residuals tessellate --collapse-data "0.1,0.6,0.6" --summary` | `check_interval(...)`, `audit_real_data_early_collapse(...)`, `audit_user_reflexive_drift(...)`, `audit_operating_operators()` |
| **Pure bitspace algebra, vision phase/layout, RRNS CRT & self-audit** (16-op crossing lens, dynamic `[2^m, 2^m-m-1, 4]` SEC-DED, emergent Mersenne, coprime phase + WHT, layout separation, live AST self-audit) | `python3 -m exact_residuals bitspace --self-audit --summary` | `audit_bitspace_playdough()`, `classify_binary_operator(...)`, `audit_layout_vs_value_middle(...)`, `rrns_crt_membrane(...)`, `self_audit_package()` |

**Interactive browser workbench (`0` JS/Python dependencies):** Run `python3 -B -O -m exact_residuals report --serve` to play with all six traps interactively with live sliders, cycle graphs, and BF16 bit flips.

---

## One Simple Rule Underneath All of Them

Every check splits what you measured into three commuting parts (`int` / `Fraction` / `int` XOR, with explicit units):

```text
estimate + offset + remainder == whole
```

In plain terms, `estimate` ($`s(q(x))`$) is the single summary a tool reports, `remainder` ($r$) is what differentiates that reading from the whole, and `offset` is the bridge jump exposed whenever two readings meet — like the half-unit blocked by integer parity in `2x + 4y = 1`, the hidden department reversing a hospital average, or the 8 exponent bits flipping at `2.0`. Auditing all three together preserves exact conservation across views and stops what is impossible, what is merely tied, and what is reflected from collapsing into one silent error.

- **Why terminology adapts to your field (`--domain`):** A remainder means an **ECC bit residual / quantization gap** in ML, a **confounder / collision discrepancy** in CSV pipelines, a **sub-cycle phase slip** in control & timing, or an **isolated edge defect** in networks.
- Add `--domain {plain,ml,data,signal,systems,physics,prct}` on any CLI command (or call `.in_domain(...)` on any report) to translate status labels and balance rows into your field's terms **without changing a single computed number**, or inspect the full alignment table via `python3 -m exact_residuals report --map`.

```python
import exact_residuals as er  # `import relative_perspectives` also works identically

eq = er.solve("2x + 4y = 1; 6y = 6")
assert eq["answer"]["solvable_over_Q"] and not eq["answer"]["solvable_over_Z"]

g = er.inspect([("NYC", "BOS", 3), ("BOS", "DC", 7), ("NYC", "DC", 15)])
print(g.in_domain("systems"))  # -> one sparse candidate; triangle redundancy cannot identify a unique fault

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

Add [`action.yml`](action.yml) in any GitHub Actions workflow:

```yaml
- uses: TheCosmicPattern/exact-residuals@v2.2.0
  with:
    target: .   # directory, data.csv, model.safetensors, or weights.safetensors.index.json
```

Or add [`pre-commit`](https://pre-commit.com/) hooks ([`.pre-commit-hooks.yaml`](.pre-commit-hooks.yaml)) in `.pre-commit-config.yaml`:

```yaml
- repo: https://github.com/TheCosmicPattern/exact-residuals
  rev: v2.2.0
  hooks:
    - id: exact-residuals-inspect
    - id: exact-residuals-weights
```

---

## What Broke on the Way Here — And What This Does Not Do

Following the empirical standard of sibling C99 repository [`TheCosmicPattern/kernels`](https://github.com/TheCosmicPattern/kernels), negative results and scope limits sit next to the passing checks:

- **Why binary `[7,4,3]` weight snapping fails:** Snapping 7-bit `bfloat16` mantissas to nearest `[7,4,3]` Hamming codewords ignores positional bit significance (LSB moves a weight by `0.78%`, bit 6 moves it by `50%`—both Hamming distance `1`). Tested on a real 30-layer transformer in [`TheCosmicPattern/kernels`](https://github.com/TheCosmicPattern/kernels), naive snapping drove perplexity from `188.54` to `2,254.94`. Here, ordered exponent-tier packing (`Wind13`) preserves every weight bit-exactly (`18.55%` measured reduction on `65,536` weights across `256` synthetic chunks), while finite-field parity stays strictly in error recovery (`BF16SecdedInplace`: `224/224` 1-bit heals, `560/560` 3-word detections, and partner-LSB CRC tamper rejection).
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
