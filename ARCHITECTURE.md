# Architecture of Exact Residuals (`exact_residuals` / `relative_perspectives`)

`exact-residuals` (`import exact_residuals` or `import relative_perspectives`) unifies exact integer/rational ($\mathbb{Z}/\mathbb{Q}$) relational mathematics, AXIOMS completion/torsion/causal bridges, BF16 coding and bounded-context engines, and a zero-`sorry` Lean 4 proof kernel inside a single zero-dependency Python 3.9+ standard-library package.

---

## Package Layout

```text
exact-residuals/
├── LICENSE                            # Apache-2.0 open-source license (`TheCosmicPattern`)
├── NOTICE                             # Defensive public prior-art disclosure (35 U.S.C. § 102 / EPC Art. 54)
├── AI_USE.md                          # Assistive technology & verification accountability disclosure
├── CITATION.cff                       # Machine-readable software citation metadata (`TheCosmicPattern`)
├── CONTRIBUTING.md                    # Zero-dependency & failing-twin contribution guide
├── SECURITY.md                        # Security & reporting policy
├── CODE_OF_CONDUCT.md                 # Community standards
├── MANIFEST.in                        # Source distribution manifest
├── .gitignore                         # Python & Lean build caches excluded
├── .github/workflows/ci.yml           # Cross-OS Python 3.9–3.13 + Lean 4.36 CI matrix
├── action.yml                         # Drop-in zero-dependency composite GitHub Action
├── .pre-commit-hooks.yaml             # Pre-commit hooks for CSV/JSONL tables & .safetensors headers
├── README.md                          # Problem-first landing page & 10-second quickstart
├── llms.txt                           # Machine-readable capability index for AI coding tools
├── ARCHITECTURE.md                    # Developer navigation map, shorthand key & dataflow
├── pyproject.toml                     # Zero-dependency packaging (`exact-residuals`, `prct`, `rp` scripts + URLs)
├── exact_residuals.py                 # Clean top-level module alias (`import exact_residuals`, `python3 -m exact_residuals`)
├── PRCT_TOOL_a1.py                    # ~200-line backward-compatible shim (all legacy public exports)
├── collatz_operators_dissolved.py     # Standalone zero-SymPy Collatz operator verifier (10 checks)
├── benchmarks/
│   └── real_world_audit.py            # Peer-reviewed UC Berkeley 1973, Charig 1986 & 65K-weight sharded BF16 suite
├── lean/                              # Standalone Lean 4.36 formal kernel (zero sorry, 74 theorems)
│   ├── lean-toolchain                 # `leanprover/lean4:v4.36.0`
│   ├── lakefile.toml                  # Lean library `PRCTOne` + executable `check`
│   ├── Main.lean                      # `#print axioms` verification harness across all 74 theorems
│   ├── PRCTOne.lean                   # Root Lean module importing the 9 core submodules
│   └── PRCTOne/
│       ├── ObservationPacket.lean     # Additive / XOR / [8,4,4] lens, k-step conservation & defect product chains
│       ├── TablesClosure.lean         # Polarized vs positive Horn closure consistency & Hamming Hallucination witness
│       ├── ModNotCollatz.lean         # `mod_not` involution, Collatz 2(q-1) commutator & q=3 obstruction
│       ├── SiliconWind13AndSecded.lean# Wind13 lossless pack + tiered splits, span-32 aliasing, partner-LSB disjointness, full SECDED single-heal/double-reject & GF(16) cube
│       ├── MersenneAndDarkKernel.lean # [8,4,4] all-ones kernel, [7,4,3] dark-flip (^1), 2-byte EpochInverse O(1) random access, syn7 puncture law & Mersenne
│       ├── IntervalsAndCancellation.lean # CertifiedInterval soundness + ambiguous failing witness, telescoping D_j eviction, base-shear cancellation & zero-smear cographic cycles
│       ├── DiophantineTorsion.lean    # Modular linear obstruction, 2x2 unimodular cofactor invariance, No-Simpson equal-mix theorem & Charig witness
│       ├── TransferAndTopology.lean   # Theorem T positivity/witness transfer, Klein-4 quadratic syzygy, Gram 3-cycle factorization, MISS XOR recovery & pure-order Collatz inversion
│       └── UnboundedTessellation.lean # UT1-UT7 rank-free tree telescoping, delayed-observation congruence, reassociation displacement, dynamic feedback, [7,4,3] terminal cylinder & cartographic window flux
├── relative_perspectives/
│   ├── __init__.py                    # Unified public API (`__version__ = "2.2.0"`)
│   ├── __main__.py                    # `python3 -m relative_perspectives` entrypoint
│   ├── _core.py                       # Shared Z/Q linear algebra, cyclotomic polynomials, 7 domain profiles & 23-concept map (`map_domains`), require()
│   ├── discrete.py                    # Face II: binary/ternary codes, horizon decimation, Collatz carrier math
│   ├── tables.py                      # Face I: relational scenes, excluded combinations, view-join repair, cleaves
│   ├── geometry.py                    # Face III: flat-view stretch/curl, Hodge graphs, Jacobi-Thiele spectral poles
│   ├── closure.py                     # Face IV: sequential defect composition, calibration duality, anti-topography gate
│   ├── tessellation.py                # Unbounded nonsymmetric tessellation (UT0-UT8) & implicatory cartography (Q160 atlas, asymmetric window flux/det/transport, C09 open m-way striping)
│   ├── bitspace.py                    # Pure-bitwise playdough arithmetic, universal 16-op crossing lens, dynamic width-m SEC-DED, emergent Mersenne tessellation & continuous delta streams, coprime-phase WHT, layout-vs-value separation, RRNS CRT membranes & live AST package self-audit
│   ├── axioms_bridge.py               # AXIOMS pure-relations engine (CertifiedInterval, Z-SNF torsion, do-calculus, DPI, K->K')
│   ├── frontiers.py                   # Simplicial Hodge/torsion/persistence, F_2 quantum stabilizers, Tutte, tropical cycle mean, LLL, Hensel, Faddeev-Leverrier, RH Theorem T/8A/§6B & pure-order Collatz
│   ├── silicon.py                     # Hardware/silicon & bounded-context engines (Wind13 chunk pack, sharded .safetensors.index.json scan, 16.0bpw SECDED + MISS, Jewel GEMV, streaming EpochInverse844/Mersenne61, BCE)
│   ├── ecosystem.py                   # Optional sibling-repository discovery & bidirectional cross-verification bridges (`discover_ecosystem`, `audit_ecosystem`)
│   ├── one.py                         # Unified declarative relation engine (`ClosureEngine.transition_table()` + `normalize_payload()` + `close()`, `ObservationPacket`, `PRCTCarrier`, `PRCTWhole`, `analyze`, `showcase`)
│   ├── workbench.py                   # Plain-English & domain-adaptive API (`capabilities()`, live computed method self-derivation, `.in_domain()`, `.cross_domain_map()`, duck-typed DataFrame/Tensor & sharded `.safetensors` `inspect`, `compare`, `stream_table_audit`, `generate_report`, `make_report_httpd`)
│   ├── _html_ui.py                    # Self-contained interactive HTML5/SVG explorer template rendered by `workbench.generate_report()`
│   ├── verify.py                      # Non-strippable 101-suite verifier (exact checks under `-O`, plus 7 isolated IEEE-754/`cmath` helpers in SPECIFICATION.md)
│   └── cli.py                         # 9 everyday commands + all specialist workflows openly grouped in `--help` (`bitspace`, `tessellate`, `anti-mirror`, `perspective`, etc.), `--domain` lens, `capabilities`, `verify --benchmarks`
├── examples/
│   ├── catch_four_lies.py             # 1-second 4-trap showcase matching README.md
│   └── the_one_walkthrough.py         # Runnable end-to-end showcase across workbench, domain lenses & all engines
├── tests/
│   └── test_prct.py                   # Standard-library `unittest` regression suite (101 suites incl. bitspace + tessellation/cartography/anti-mirror + adapters + capabilities + `--help` visibility + HTTP UI + Lean 4)
└── docs/
    ├── SPECIFICATION.md               # Formal Four-Face specification, Unbounded Tessellation (UT0-UT8) & 18 structural safeguards
    ├── PROOFS_AND_PLAYBOOKS.md        # Complete inline proofs for Theorems I–IV + Suites 67–101 + 11 playbooks
    └── COLLATZ_OPERATORS_DISSOLVED.md # Modular-complement operator placement verifier guide
```

---

## Open Capability Index (8 Live Pillars via `er.capabilities()`) & Shorthand Key

All functionality—everyday front-end tools, exact algebraic/Lean engines, and declarative closure orchestrators—is exposed openly without hidden subcommands (`python3 -m exact_residuals --help`, `python3 -m exact_residuals capabilities`, and `import exact_residuals as er; er.capabilities()`, with `relative_perspectives`, `prct`, and `rp` preserved as aliases). Top-level `__all__` highlights curated primary APIs while keeping every legacy and research symbol lazily importable:

| Pillar | Primary Surface & Modules | Guarantee |
| :--- | :--- | :--- |
| **1. Equations, Lattices, Torsion & Intervals** | `solve`, `check_interval`, `solve_diophantine_Z`, `smith_normal_form_Z`, `CertifiedCompletionEngine`, `lll_reduce_Z`, `hensel_lift_root`, `faddeev_leverrier_inertia_Q`, `congruence_obstruction_transfer` ([`workbench.py`](relative_perspectives/workbench.py), [`axioms_bridge.py`](relative_perspectives/axioms_bridge.py), [`frontiers.py`](relative_perspectives/frontiers.py)) | Exact `int`/`Fraction` interval arithmetic (`VOID != 0`, `AtLeast`/`AtMost`), $\mathbb{Z}$-torsion detection invisible over $\mathbb{Q}$, LLL, Hensel, Faddeev-Leverrier inertia, and finite algebraic transfer checks. |
| **2. Tables, Schema Repairs & Causal `do`-Calculus** | `inspect`, `compare`, `causal_effect`, `stream_table_audit`, `audit_and_repair_views`, `wrap_lossy_cleave`, `InformationAndCausationEngine`, `scope_enlargement_audit` ([`workbench.py`](relative_perspectives/workbench.py), [`tables.py`](relative_perspectives/tables.py), [`axioms_bridge.py`](relative_perspectives/axioms_bridge.py)) | Exclusion-driven Horn closure without positive-closure hallucinations (`28 -> 0`), phantom-join repair, Kraft/DPI, Simpson-reversal backdoor `do`-calculus, and duck-typed DataFrame/CSV streaming audits. |
| **3. Networks, Simplicial Homology, Stabilizers & Holonomy** | `hodge_helmholtz_graph_solve`, `sparse_cographic_fault_decode`, `nonabelian_graph_holonomy`, `simplicial_hodge_and_torsion`, `persistent_homology_Q`, `audit_quantum_stabilizer`, `graph_tutte_polynomial`, `tropical_max_cycle_mean` ([`geometry.py`](relative_perspectives/geometry.py), [`frontiers.py`](relative_perspectives/frontiers.py)) | Zero-$L^2$-smear edge fault isolation, discrete loop curvature vs flat shifts, simplicial Hodge + $\mathbb{Z}$-torsion + persistence, $\mathbb{F}_2$ stabilizer audits, Tutte & tropical cycle bounds. |
| **4. BF16 Weight Compression, Sharded `.safetensors` & Zero-RAM ECC** | `Wind13Codec`, `BF16SecdedInplace` (`heal_stream_with_miss`), `GF16ZeroByteECC`, `JewelGemvEngine` (`prescreened_mean_centered_argmax`), `SafetensorsBinaryScanner`, `MersenneTessLocalizer`, `BoundedContextEngine` ([`silicon.py`](relative_perspectives/silicon.py)) | Bit-exact BF16 packing (single rows & chunked tensors), partner-LSB `16.0 bpw` SECDED + `MISS` repair, zero-`sqrt` prescreened argmax, $O(\text{header})$ single & sharded `.safetensors.index.json` scanning, and streaming KV verification. |
| **5. Pure Bitspace Algebra, Emergent Mersenne, Multi-Pitch Phase & CRT Membranes** | Pure-bitwise arithmetic, universal 16-op crossing lens, dynamic width-$m$ SEC-DED, emergent Mersenne tessellation, multi-pitch phase dissolution, RRNS CRT membranes, `self_audit_package()` ([`bitspace.py`](relative_perspectives/bitspace.py)) | Width-independent bitwise exactness, `+0 != -0` end-around carry, layout-vs-value separation, single-channel CRT healing, and live AST package self-audit. |
| **6. Spectral Poles, Periodic Base-Shear, $V_4$ & Timing/Control** | `jacobi_bond_flux_sexton`, `thiele_rational_aha`, `invert_base_shear_eq75`, `analyze_flat_view_stretch`, `analyze_timing_and_jitter_differentials`, `v4_klein_projector_syzygy`, `gram_loop_phase_coherence` ([`geometry.py`](relative_perspectives/geometry.py), [`frontiers.py`](relative_perspectives/frontiers.py)) | Base-shear unblinding ($O(m)$), exact rational spectral pole reconstruction, flat-view stretch/curl/orientation splits, predecessor jitter separation, and finite $V_4$/Gram coherence audits. |
| **7. Discrete Parity Codes, Streams & Collatz Order/Inverse** | `dissolve_collatz_operators`, `collatz_pure_order_inversions`, `golay24_encode`, `epoch_inverse_844_encode`, `seked_carry_coboundary_and_crt72_code`, `diamorph_horizon_hinge` ([`discrete.py`](relative_perspectives/discrete.py), [`frontiers.py`](relative_perspectives/frontiers.py)) | Tight parity packing (`[7,4,3]`, `[8,4,4]`, `[24,12,8]`, `CRT(8,9)=72`), `1.000x` $O(1)$ stream journaling, horizon decimation, and pure-order Collatz inversion (no claims on open infinite conjectures). |
| **8. Declarative Closure Graph, Implicatory Cartography & Formal Proofs** | `ClosureEngine` (`10`-edge `transition_table()`), `analyze`, `showcase`, `generate_report`, `serve_report_http`, `check_topography_necessity`, `check_delayed_observation_congruence`, `audit_typed_interpretation_atlas`, `discover_ecosystem`, `verify_all()` ([`one.py`](relative_perspectives/one.py), [`closure.py`](relative_perspectives/closure.py), [`tessellation.py`](relative_perspectives/tessellation.py), [`workbench.py`](relative_perspectives/workbench.py), [`_html_ui.py`](relative_perspectives/_html_ui.py), [`verify.py`](relative_perspectives/verify.py), [`lean/PRCTOne/`](lean/PRCTOne)) | Unit-pure `ObservationPacket` closure across `7` domain lenses, rank-free `UT0`–`UT8` tessellation, `Q160` atlases, Anti-Topography Gate, interactive HTML5/SVG explorer, `101` non-strippable Python suites, and `74` zero-`sorry` Lean 4.36 theorems. |

### 1-to-1 Shorthand Key (Module Identifiers <-> Standard Math)
Internal identifiers in `one.py` and the research modules use four short labels. Each maps 1-to-1 onto standard concepts (`map_domains()` in [`_core.py`](relative_perspectives/_core.py)) and matches the same three-way split used across `relational-distinction` and `axioms` (`Axiom I.5`):
- **`NOT`**: Excluded combinations and kernel annihilators (`row(A)`, forbidden joint tuples $N(\Omega)$, polarity flush — what the scene rules out or what two readings fail to separate).
- **`ARE`**: Attained image and shared equivalence fibers ($\ker(q) \setminus \Delta_K$).
- **`n't` (`nt`)**: Non-commuting step differentials ($\nabla u$, discrete carry gaps, integer torsion walls, or mirror-reflection defects).
- **`FOR` / `AFT` / `UN`**: Observed reading ($q(x)$) + baseline section lift ($s(q(x))$) + conserved remainder ($r$) satisfying `FOR + AFT + UN == whole` (ordered/additive) or `FOR ^ AFT ^ UN == whole` (parity/XOR) in matching `unit`.

---

## How the Pieces Operate as ONE

Every subsystem shares **four universal invariants** instead of inventing domain-local heuristics:

### 1. Lossless Observation-Lift-Remainder Packet (`ObservationPacket`) & `ClosureEngine`

Every reading splits an underlying situation ($w$, `whole`) into an observed projection ($q$, `view_for`), a baseline section lift ($s$, `lift_aft`), and an exact un-erased remainder ($r$, `residual_un`), optionally paired with an exact `interval_cert` (`CertifiedInterval`) and surviving follow-up `next_cut` chained iteratively by `ClosureEngine.close()`. Here `CarrierKind` designates the **implicit local algebraic regime** inferred by the readings (never a prior container box, matching `relational-distinction`'s locality lens $P_s + Q_s = I$):

- **Ordered / Metric Regime (`CarrierKind.ORDERED`):** Additive conservation `view_for + lift_aft + residual_un == whole`.
- **Parity / Linear-Check Regime (`CarrierKind.PARITY`):** Field / bitwise conservation `view_for ^ lift_aft ^ residual_un == whole`.
- **Coupled Mixed Regime (`CarrierKind.MIXED`):** Explicit hybrid persistence with exact double-entry verification (`packet.verify_double_entry()`).

Four persistence states track whether a split closes cleanly:

| State | Meaning | Action |
| :--- | :--- | :--- |
| `Persistence.CLOSED` | Remainder resolves completely to zero residual defect. | Lock invariant and emit exact certificate. |
| `Persistence.REPAIRABLE` | Fault lies strictly inside unique decoding / minimal-cut radius. | Reconstruct exact state with zero $L^2$ smear. |
| `Persistence.DISPLACEABLE` | Single view has a blind ideal or carrier cliff, resolvable via a transverse pass. | Cross-recruit orthogonal view (`Wind13`, sheared base, alternate tree, `next_cut`). |
| `Persistence.INCOMPATIBLE` | Left-null, torsion, CRC, or parity obstruction fails compatibility check (`rref` certificate / >2 nibble errors). | Reject cleanly with minimal failing witness; never silently approximate. |

### 2. Four Self-Reproducing Mathematical Faces + AXIOMS & Lean 4 Kernel

```text
          Face I (tables.py)
       Scenes, Tables & Exclusions
          /       |        \
         /        |         \
Face II       THE ONE       Face III
(discrete.py) (ClosureEngine) (geometry.py)
Codes &       & AXIOMS      Continuum, Meshes
Horizons      (axioms_bridge) & Spectral Poles
         \      |        /
          Face IV (closure.py)
     Defects & Anti-Topography Gate
                |
        Lean 4 (lean/PRCTOne)
```

No single representation acts as a fixed mathematical parent:

- **Face I (`tables.py`)** derives implications directly from excluded joint tuples without positive-closure hallucinations (`28 -> 0`), preserves occurrence multiplicity (`PreparedScene`), repairs phantom natural joins (`audit_and_repair_views`), and wraps lossy quantizers into lossless holonomy pairs (`wrap_lossy_cleave`).
- **Face II (`discrete.py`)** realizes tight parity packing (`[7,4,3]`, `[8,4,4]`, `[24,12,8]`, `[4,2,3]`, `CRT(8,9)=72`), `1.000x` $O(1)$ stream journaling (`epoch_inverse_844_encode`), signed-zero separation (`+0 != -0` via `rx_eac_n`), horizon decimation (`diamorph_horizon_hinge`), modular null lifts, and zero-`sympy` modular-complement Collatz operator placement (`dissolve_collatz_operators`, [`docs/COLLATZ_OPERATORS_DISSOLVED.md`](docs/COLLATZ_OPERATORS_DISSOLVED.md)).
- **Face III (`geometry.py`)** separates flat cyclic floor shifts ($\sum_h \Gamma_m = 0$) from genuine curvature (`purify_direct_contacts_and_non_curvature`), isolates network faults with zero smear (`sparse_cographic_fault_decode`), enforces metric edge bounds beside zero-curl cycles, unblinds periodic convolutions via $O(m)$ base shear (`invert_base_shear_eq75`), reconstructs exact rational spectral poles (`jacobi_bond_flux_sexton` $\leftrightarrow$ `thiele_rational_aha`), and decomposes flat-view distortion into stretch, curl, and orientation (`analyze_flat_view_stretch`).
- **Face IV (`closure.py`)** composes partial right-inverse defects ($E_k \cdots E_1$), calibrates double annihilators (`calibration_not_not_and_period_six_bridge`), runs hardware unit-impulse bit profiling (`type_free_bilinear_trace_calibration`), and enforces `check_topography_necessity` — rejecting gratuitous added models when exclusions + whole input already fix the positive form.
- **AXIOMS Pure-Relations Engine (`axioms_bridge.py`)** provides strict typed out-of-domain absence (`VOID != 0`), `AtLeast`/`AtMost` one-sided bounds, exact $\mathbb{Q}$ `CertifiedInterval` arithmetic and Archimedean truncation audits (`CertifiedCompletionEngine`), exact unimodular Smith Normal Form over $\mathbb{Z}$ exposing integral torsion invisible over $\mathbb{Q}$ (`smith_normal_form_Z`, `solve_diophantine_Z`), Face XIV Kraft-McMillan / exact Data Processing Inequality / structural causal `do`-calculus (`InformationAndCausationEngine`), and Scope-Enlargement determination auditing (`scope_enlargement_audit`).
- **Lean 4 Formal Kernel (`lean/PRCTOne/`):** proves `74` foundational cross-Face theorems across `9` modules directly inside Lean `v4.36.0` (standard axioms `[propext, Classical.choice, Quot.sound]` only, zero `sorry`), executable via `python3 -B -O -m relative_perspectives verify --lean`.

### 3. Hardware & Bounded-Context Engines (`silicon.py`) Bridging Theory to Silicon

Built directly on top of Faces I–IV and companion hardware, coding, and bounded-context kernel algorithms using exact integer/`Fraction` arithmetic:

| Engine | Core Structural Principle | Measured Advantage / Separation |
| :--- | :--- | :--- |
| **`audit_carrier_bias` & `Wind13Codec`** | Separates ordered IEEE BF16 exponents from unweighted Hamming snaps and packs variable-length rows bit-exactly (`row_bytes`, `pack_row`, `unpack_row`, plus `partition_exponent_tiers` & `pack_tensor_chunks` for arbitrary spans). | `8` exponent bits flipped across `0x7F -> 0x80` (`15` word bits across `0x3FFF -> 0x4000` at `2.0`; `8` word bits across `0x3F7F -> 0x3F80` at `1.0`) and up to `3x` unweighted Hamming snap relative error reduced to `0` (`bit-exact`) on `Wind13`; packs full `65,536`-weight tensors (`131,072B -> 106,752B`, `18.55%` reduction) losslessly. |
| **`BF16SecdedInplace`** | Stores `CRC8(IV=0xA5)` + `GF(16)` cube + Hamming position tag inside partner block's low 2 LSBs (`16.0 bpw`, partner-LSB storage), with `heal_stream_with_miss()` recovering single-word `MISS` drops via `[emin, emax]` window XOR. | Exhaustively heals all `224` single-bit faults, detects all `120` double-word & all `560` triple-word corruptions, recovers deterministic single-word `MISS` erasures (`MISS_REPAIRED`), and rejects partner-LSB CRC tampering (formally proven in Lean 4 via `secded16_single_bit_heal_exact`, `secded16_double_bit_rejected`, and `miss_single_word_xor_recover`). |
| **`GF16ZeroByteECC`** | Reed–Solomon `RS(15, 11)` over $\mathrm{GF}(16)$ on `15`-nibble arrays (`11` data + `4` parity nibbles). | Bounded-distance radius `2`; exhaustively corrects all `225` single-nibble (`15` positions) and all `23,625` double-nibble (`105` position pairs) errors; 3-nibble overloads exceed unique decoding radius (`(0, 4, 9)` returns `UNCORRECTABLE`, while a fraction of patterns fall within distance `2` of a neighboring codeword). |
| **`JewelGemvEngine`** | Multiply-free exponent-tier GEMV with add-only mantissa LUT, `CertifiedInterval` early exit, and zero-float/zero-`sqrt` `prescreened_mean_centered_argmax()`. | Certifies exact winner early on clear margin while rescuing the naïve top-tier truncation trap failing twin via remainder intervals, and isolates exact integer mean-centered winners without square roots or floats. |
| **`SafetensorsBinaryScanner`** | Headerless O(header) streaming `read_header_bytes` / `read_tensor_u16_words` / `tw_walk` locator + multi-shard `scan_sharded_index()` / `locate_in_sharded_index()`. | Constant-memory scanning on multi-GB `.safetensors` and `*.safetensors.index.json` recovers exact `(dtype, shape, abs_off0, abs_off1)` and catches missing/truncated shards. |
| **`GapNotSpaceCodec` & `ExactDotF40`** | Strictly monotone gap offsets (`y_{i+1} - y_i - 1 >= 0`) and carry-save exact dot + signed tail trit `{-1,0,+1}`. | Catches duplicates/unsorted streams at encode time; sound early-exit pruning against residual envelopes. |
| **`MersenneTessLocalizer`** | Zero-multiply bitwise rotate/shift associative folding modulo $M_{61} / M_{31}$ with `4096B` pre-screen and `localize_file_diffs()`. | Order-preserving `compose()` & clean-vs-suspect `[lo:hi]` digest bisection pinpoint exact differing byte indices (`tamper_indices`) across arbitrary buffers and files on disk. |
| **`BoundedContextEngine` & `SubstrateWitness4Polarity`** | `4`-Face streaming bounded KV engine (`EpochResonanceContext`, `EpochInverse844`, `WAY`-RoPE, $D_j$ eviction) + `rotl7` 4-polarity witness (`dark_flip ^ 0x01`, `d=3 FRACTURE`). | Contrast lifts `0 -> 2` needle separation past hubs; `1.000x` `[8,4,4]` KV journal; `WAY`-RoPE `chi` chirality separation; exact barycentric eviction conservation + deterministic `FRACTURE` period-`1..6` loop escape (in-package discrete models; external C-runtime throughput comparisons belong to `benchmarks` / [`docs/SPECIFICATION.md`](docs/SPECIFICATION.md)). |

---

## Single Front Door: `ClosureEngine`, `analyze()`, `showcase()` & `lean-verify`

Instead of searching across module internals, call `relative_perspectives.inspect(..., domain="auto")` or `relative_perspectives.analyze(payload)` (or inspect `ClosureEngine.transition_table()` and run `ClosureEngine.close(payload)`) on any object (files, directories, delimited streams, bytes, BF16 words, PyTorch/NumPy tensors, Pandas/Polars DataFrames, Wind13 rows, SECDED pairs, `.safetensors` buffers or `*.safetensors.index.json` paths, nibbles, rational vectors, Jacobians, root polynomials, curves, Schur systems, base-shear passes, equations, edge or matrix graphs, SNF Diophantine systems, causal `do` tables, relational views/scopes, timing streams, or `"collatz"`) to obtain verified unit-pure `ObservationPacket` closure wrapped in the user's choice of domain terminology (`plain`, `ml`, `data`, `signal`, `systems`, `physics`, `prct`), inspect how all domains align via `map_domains()` / `report --map`, launch the live interactive web explorer via `serve_report_http()` / `report --serve`, or invoke `verify` to check all `101` Python suites and `74` Lean 4 proofs.
