# Contributing to `exact-residuals` (`relative_perspectives` / `prct`)

Contributions that improve clarity, add exact counterexamples or checks, expand documentation, or add clean-room benchmarks are welcome.

## Design Standards

1. **Zero External Runtime Dependencies**:
   - All modules under `relative_perspectives/` use the Python `3.9+` standard library only (`dependencies = []`).
   - Do not introduce `numpy`, `scipy`, or other third-party runtime dependencies.
2. **Non-Strippable Verification & Failing Twins**:
   - Verification checks must run identically under `python3 -B` and `python3 -B -O` (`require(...)` rather than `assert`).
   - Every mathematical or engineering claim should carry an explicit failing twin (wrong offset, wrong sign, dropped remainder, or confounded control) showing that the check separates valid cases from near-miss violations.
   - Do not leave compiled `__pycache__/` or `.pyc` files tracked in the workspace.
3. **Front-Door Clarity & Privacy**:
   - Shipped documentation uses plain English alongside standard notation, declares bounded/illustrative scopes honestly, marks separately measured upstream results explicitly, and never embeds machine-specific absolute paths or personal identifiers.

## Local Verification

Run the full verification suite before opening a pull request:

```bash
python3 -B -m unittest discover -s tests -v
python3 -B -O -m unittest discover -s tests -v
python3 -B -O PRCT_TOOL_a1.py self-test --summary
python3 -B -O -m relative_perspectives verify --benchmarks --python --lean
python3 -B -O collatz_operators_dissolved.py
python3 -B -O examples/catch_four_lies.py
python3 -B -O examples/the_one_walkthrough.py
```

If Lean `v4.36.0` is installed locally, verify the formal kernel as well:

```bash
(cd lean && lake build && lake exe check)
```

## Licensing

By submitting a contribution, you agree that your contribution is licensed under the **[Apache License, Version 2.0](LICENSE)** (including its explicit Section 3 patent grant and the public prior-art notice in [`NOTICE`](NOTICE)).
