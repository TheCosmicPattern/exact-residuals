# Security Policy

## Supported Versions

| Version | Supported | Compatibility |
| :--- | :--- | :--- |
| `2.2.x` | Yes | CPython `3.9` – `3.13+`, Lean `v4.36.0` |

## Threat Model & Guarantees

- **Zero Third-Party Dependencies**: `exact-residuals` (import package `relative_perspectives`) runs exclusively on the Python standard library, avoiding transitive supply-chain risk.
- **Typed Exact Core Paths**: Exact algebraic, causal, Diophantine, and coding interfaces use arbitrary-precision integers and `Fraction` values, separating out-of-domain states (`VOID`) and one-sided bounds (`AtLeast`/`AtMost`) from scalar equality; limited IEEE-754 float/complex helpers are isolated and documented explicitly in `docs/SPECIFICATION.md`.
- **Safe Local Parsing & Bounded Header Reads**: `SafetensorsBinaryScanner` validates header lengths against buffer/file size before slicing and streams tensors incrementally without importing PyTorch/NumPy or using `pickle`/`eval`/`exec`.

## Reporting a Vulnerability

If you find a parser bug, buffer/bounds mishandling in binary or `.safetensors` readers, or a verification bypass:

1. Please use **GitHub Private Vulnerability Reporting** on <https://github.com/TheCosmicPattern/exact-residuals/security/advisories/new> instead of opening a public issue if downstream users could be affected.
2. Include a minimal standard-library Python reproduction snippet and your Python version (`python3 --version`).
3. Verified issues are patched with explicit failing-twin regression tests in `relative_perspectives/verify.py` and `tests/test_prct.py`.
