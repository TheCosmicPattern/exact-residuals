"""Cross-Ecosystem Discovery & Bidirectional Verification Bridges (Optional Sibling Repositories).

Relative Perspectives remains 100% self-contained (`dependencies = []`, stdlib only) when
installed or cloned alone. When sibling repositories from the broader suite are present
on disk alongside PRCT (or named via environment / `roots` overrides), this module verifies
live mathematical, algebraic, C99 bit-layout, deck-geometry, cyclic-channel, and silicon-ABI
consistency bidirectionally across every available companion:

  - `axioms`   : `pure_relations` exact `Z/Q` SNF, certified intervals & mutual info (sibling `AXIOMS` repo / `$PRCT_AXIOMS_DIR`)
  - `dossiers` : standalone `.rxp13` / Collatz horizon-bit demonstrators
  - `kernels`  : freestanding C99 `bf16_wind13.h` & 640-bit `tier_gemv.h` parity
  - `cards`    : OmniDeck V50 72-card physical workbench & 2000-deal verifier
  - `prism`    : cyclic expansion harmonic decomposition & bounded LODA assembly engine
  - `assemble` : native macOS ARM64 / Linux AArch64 `[7,4,3]` silicon suite (`rubicon_suite`)

When any sibling repository or optional toolchain (e.g., `cc`) is absent on a host,
its bridge cleanly reports `"UNAVAILABLE"` rather than failing standalone verification.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Any, Mapping, Sequence

from ._core import PRCTInputError
from .axioms_bridge import (
    CertifiedCompletionEngine as PrctCompletionEngine,
    InformationAndCausationEngine as PrctInfoEngine,
    smith_normal_form_Z as prct_snf_Z,
    solve_diophantine_Z as prct_solve_diophantine_Z,
)
from .discrete import dissolve_collatz_operators, hamming7_canon_syn
from .geometry import reciprocal_142857_deconvolve
from .silicon import JewelGemvEngine, Wind13Codec

_PKG_ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class SiblingSpec:
    """Descriptor for an optional companion repository bridged into PRCT."""

    key: str
    title: str
    role: str
    bridge_fn: str
    marker_relpath: str
    env_vars: tuple[str, ...]


SIBLING_SPECS: tuple[SiblingSpec, ...] = (
    SiblingSpec(
        key="axioms",
        title="AXIOMS (`pure_relations`)",
        role="Exact Z/Q Smith Normal Form, certified completion intervals, Kraft/DPI & do-calculus core",
        bridge_fn="bridge_axioms",
        marker_relpath="pure_relations/__init__.py",
        env_vars=("PRCT_AXIOMS_DIR", "PRCT_ECOSYSTEM_AXIOMS"),
    ),
    SiblingSpec(
        key="dossiers",
        title="Dossiers Demonstrators",
        role="Standalone BF16 compression (13-bpw/Diamorph) and Collatz seam/horizon-bit verifiers",
        bridge_fn="bridge_dossiers",
        marker_relpath="demonstrators/lossless_bf16_weight_compression.py",
        env_vars=("PRCT_DOSSIERS_DIR", "PRCT_ECOSYSTEM_DOSSIERS"),
    ),
    SiblingSpec(
        key="kernels",
        title="Freestanding C99 Kernels (`kernels_github`)",
        role="Single-header `bf16_wind13.h` codec & 640-bit `tier_gemv.h` C99 parity harness",
        bridge_fn="bridge_kernels",
        marker_relpath="include/bf16_wind13.h",
        env_vars=("PRCT_KERNELS_DIR", "PRCT_ECOSYSTEM_KERNELS"),
    ),
    SiblingSpec(
        key="cards",
        title="OmniDeck V50 Physical & HTML Workbench",
        role="72-card spatial-clarity instrument, 2000-deal verifier & interactive card workbench",
        bridge_fn="bridge_cards",
        marker_relpath="omnideck_v50_spatial_clarity_heirloom_deck.py",
        env_vars=("PRCT_CARDS_DIR", "PRCT_ECOSYSTEM_CARDS"),
    ),
    SiblingSpec(
        key="prism",
        title="PRISM Cyclic & Bounded LODA Engine",
        role="Cyclic decimal harmonic splitter + step/memory-bounded LODA assembly interpreter",
        bridge_fn="bridge_prism",
        marker_relpath="prism.py",
        env_vars=("PRCT_PRISM_DIR", "PRCT_ECOSYSTEM_PRISM"),
    ),
    SiblingSpec(
        key="assemble",
        title="Assemble Native `[7,4,3]` Silicon Suite",
        role="Register-resident assembly theorems (0.1..0.17) and C parity harness (`rubicon_suite`)",
        bridge_fn="bridge_assemble",
        marker_relpath="rubicon_suite",
        env_vars=("PRCT_ASSEMBLE_DIR", "PRCT_ECOSYSTEM_ASSEMBLE"),
    ),
)

_SPEC_BY_KEY: dict[str, SiblingSpec] = {spec.key: spec for spec in SIBLING_SPECS}


def _candidate_roots(key: str) -> list[Path]:
    """Return workspace-relative and runtime home-relative search paths without baked PII paths."""
    parent = _PKG_ROOT.parent
    home = Path.home()
    staging = parent / "presub_staging"
    desktop_staging = home / "Desktop" / "presub_staging"
    mapping: dict[str, list[Path]] = {
        "axioms": [
            parent / "AXIOMS",
            parent / "axioms_github",
            staging / "axioms_github",
            home / "Desktop" / "AXIOMS",
            desktop_staging / "axioms_github",
        ],
        "dossiers": [
            parent / "dossiers",
            parent / "dossiers_github",
            home / "OEIS" / "dossiers",
            staging / "dossiers_github",
            desktop_staging / "dossiers_github",
        ],
        "kernels": [
            parent / "kernels_github",
            parent / "kernels",
            staging / "kernels_github",
            desktop_staging / "kernels_github",
        ],
        "cards": [
            parent / "cards",
            home / "Desktop" / "cards",
        ],
        "prism": [
            parent / "prism",
            staging / "prism",
            desktop_staging / "prism",
            home / "Desktop" / "prism",
        ],
        "assemble": [
            parent / "assemble",
            home / "Desktop" / "assemble",
        ],
    }
    seen: set[Path] = set()
    out: list[Path] = []
    for cand in mapping.get(key, []):
        resolved = cand.expanduser()
        if resolved not in seen:
            seen.add(resolved)
            out.append(resolved)
    return out


def _resolve_root(
    spec: SiblingSpec,
    *,
    explicit_root: str | Path | None = None,
    roots_override: Mapping[str, str | Path | None] | None = None,
) -> Path | None:
    if explicit_root is not None:
        cand = Path(explicit_root).expanduser()
        return cand if (cand.is_dir() and (cand / spec.marker_relpath).exists()) else None
    if roots_override is not None:
        raw = roots_override.get(spec.key)
        if raw is None:
            return None
        cand = Path(raw).expanduser()
        return cand if (cand.is_dir() and (cand / spec.marker_relpath).exists()) else None
    for env_name in spec.env_vars:
        env_val = os.environ.get(env_name, "").strip()
        if env_val:
            cand = Path(env_val).expanduser()
            return cand if (cand.is_dir() and (cand / spec.marker_relpath).exists()) else None
    for cand in _candidate_roots(spec.key):
        if cand.is_dir() and (cand / spec.marker_relpath).exists():
            return cand
    return None


def discover_ecosystem(
    roots: Mapping[str, str | Path | None] | None = None,
) -> dict[str, dict[str, Any]]:
    """Discover which optional sibling repositories exist on disk alongside PRCT."""
    out: dict[str, dict[str, Any]] = {}
    for spec in SIBLING_SPECS:
        resolved = _resolve_root(spec, roots_override=roots)
        out[spec.key] = {
            "key": spec.key,
            "title": spec.title,
            "role": spec.role,
            "available": resolved is not None,
            "root": str(resolved) if resolved is not None else None,
            "marker": spec.marker_relpath,
        }
    return out


def _unavailable_result(spec: SiblingSpec, reason: str, root: Path | None = None) -> dict[str, Any]:
    return {
        "key": spec.key,
        "title": spec.title,
        "status": "UNAVAILABLE",
        "root": str(root) if root is not None else None,
        "reason": reason,
        "checks": {},
        "elapsed_ms": 0.0,
    }


def _fail_result(spec: SiblingSpec, reason: str, root: Path | None, t0: float, checks: Mapping[str, Any] | None = None) -> dict[str, Any]:
    return {
        "key": spec.key,
        "title": spec.title,
        "status": "FAIL",
        "root": str(root) if root is not None else None,
        "reason": reason,
        "checks": dict(checks or {}),
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
    }


def bridge_axioms(root: str | Path | None = None) -> dict[str, Any]:
    """Cross-verify PRCT `axioms_bridge` bit-for-bit against a sibling `AXIOMS/pure_relations` checkout."""
    spec = _SPEC_BY_KEY["axioms"]
    t0 = time.perf_counter()
    resolved = _resolve_root(spec, explicit_root=root)
    if resolved is None:
        return _unavailable_result(spec, f"Companion repo missing `{spec.marker_relpath}`")

    prev_dont_write = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    root_str = str(resolved)
    inserted = root_str not in sys.path
    if inserted:
        sys.path.insert(0, root_str)
    try:
        pr_spec = importlib.util.spec_from_file_location(
            "_ecosystem_pure_relations",
            resolved / "pure_relations" / "__init__.py",
            submodule_search_locations=[str(resolved / "pure_relations")],
        )
        if pr_spec is None or pr_spec.loader is None:
            return _fail_result(spec, "Could not load pure_relations package spec", resolved, t0)
        axioms_pr = importlib.util.module_from_spec(pr_spec)
        sys.modules["_ecosystem_pure_relations"] = axioms_pr
        pr_spec.loader.exec_module(axioms_pr)

        mat = [[2, 4], [0, 6]]
        snf_ax = axioms_pr.smith_normal_form_Z(mat)
        snf_prct = prct_snf_Z(mat)
        snf_match = (
            tuple(snf_ax["invariant_factors"]) == tuple(snf_prct["invariant_factors"]) == (2, 6)
            and tuple(snf_ax["torsion_factors"]) == tuple(snf_prct["torsion_factors"]) == (2, 6)
            and bool(snf_ax["uav_equals_d"])
            and bool(snf_prct["uav_equals_d"])
        )

        # Positive case + Q-solvable / Z-torsion-obstructed failing twin
        dio_ok_ax = axioms_pr.solve_diophantine_Z(mat, [6, 12])
        dio_ok_prct = prct_solve_diophantine_Z(mat, [6, 12])
        dio_bad_ax = axioms_pr.solve_diophantine_Z(mat, [1, 6])
        dio_bad_prct = prct_solve_diophantine_Z(mat, [1, 6])
        dio_match = (
            dio_ok_ax["solvable"] is True
            and dio_ok_prct["solvable"] is True
            and dio_ok_ax["solution_verified"] is True
            and dio_ok_prct["verified"] is True
            and dio_bad_ax["solvable"] is False
            and dio_bad_prct["solvable"] is False
            and dio_bad_ax["status"] == dio_bad_prct["obstruction_kind"] == "INTEGRAL_TORSION_OBSTRUCTION"
            and dio_bad_ax["obstruction_modulus"] == dio_bad_prct["torsion_modulus"] == 2
        )

        sqrt_ax = axioms_pr.CertifiedCompletionEngine.sqrt_bracket(2, steps=16)
        sqrt_prct = PrctCompletionEngine.sqrt_bracket(2, steps=16)
        pi_ax = axioms_pr.CertifiedCompletionEngine.pi_machin_bracket(terms=6)
        pi_prct = PrctCompletionEngine.pi_machin_bracket(terms=6)
        intervals_match = (
            sqrt_ax.lo == sqrt_prct.lo
            and sqrt_ax.hi == sqrt_prct.hi
            and pi_ax.lo == pi_prct.lo
            and pi_ax.hi == pi_prct.hi
            and sqrt_ax.lo * sqrt_ax.lo <= 2 <= sqrt_ax.hi * sqrt_ax.hi
        )

        kraft_ok_ax = axioms_pr.InformationAndCausationEngine.kraft_mcmillan_audit([1, 2, 2], 2)
        kraft_ok_prct = PrctInfoEngine.kraft_mcmillan_audit([1, 2, 2], 2)
        kraft_bad_ax = axioms_pr.InformationAndCausationEngine.kraft_mcmillan_audit([1, 1, 2], 2)
        kraft_bad_prct = PrctInfoEngine.kraft_mcmillan_audit([1, 1, 2], 2)
        info_match = (
            kraft_ok_ax["kraft_sum"] == kraft_ok_prct["kraft_sum"] == Fraction(1)
            and kraft_ok_ax["satisfies_kraft"] is True
            and kraft_ok_prct["satisfies_kraft"] is True
            and kraft_bad_ax["satisfies_kraft"] is False
            and kraft_bad_prct["satisfies_kraft"] is False
        )

        checks = {
            "snf_invariant_torsion_match": snf_match,
            "diophantine_z_and_torsion_twin_match": dio_match,
            "certified_sqrt_pi_intervals_match": intervals_match,
            "kraft_mcmillan_positive_and_twin_match": info_match,
        }
        all_ok = all(checks.values())
        return {
            "key": spec.key,
            "title": spec.title,
            "status": "PASS" if all_ok else "FAIL",
            "root": root_str,
            "reason": "Exact Z/Q SNF, torsion failing twin, sqrt/pi brackets & Kraft budgets agree bit-exact"
            if all_ok
            else "Parity mismatch between pure_relations and relative_perspectives.axioms_bridge",
            "checks": checks,
            "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        }
    except Exception as exc:
        return _fail_result(spec, f"Bridge exception: {exc}", resolved, t0)
    finally:
        sys.modules.pop("_ecosystem_pure_relations", None)
        if inserted and root_str in sys.path:
            sys.path.remove(root_str)
        sys.dont_write_bytecode = prev_dont_write


def bridge_kernels(root: str | Path | None = None) -> dict[str, Any]:
    """Compile and cross-verify freestanding C99 `bf16_wind13.h` and `tier_gemv.h` against PRCT `silicon`."""
    spec = _SPEC_BY_KEY["kernels"]
    t0 = time.perf_counter()
    resolved = _resolve_root(spec, explicit_root=root)
    if resolved is None:
        return _unavailable_result(spec, f"Companion repo missing `{spec.marker_relpath}`")
    inc_dir = resolved / "include"
    if not (inc_dir / "tier_gemv.h").is_file():
        return _unavailable_result(spec, "Companion repo missing `include/tier_gemv.h`", resolved)
    cc_bin = shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
    if cc_bin is None:
        return _unavailable_result(spec, "No C99 compiler (`cc`/`clang`/`gcc`) available on PATH", resolved)

    row_a = [0x3F80, 0xBF80, 0x4000, 0xC040, 0x3F00, 0x4120, 0x3D80, 0x4200, 0x3E40]
    row_twin = [0x0000, 0x3F80]
    w_margin = [
        [0x3E80, 0x3C00, 0x0000, 0x0000],
        [0x4080, 0x3D00, 0x0000, 0x0000],
        [0xBF00, 0x3C00, 0x0000, 0x0000],
    ]
    w_trap = [
        [0x3F80, 0x0000],
        [0x3F7F, 0x3D00],
    ]

    c_src = """#include <stdio.h>
#include <stdint.h>
#include "bf16_wind13.h"
#include "tier_gemv.h"

int main(void) {
    const uint16_t row_a[9] = {
        0x3F80u, 0xBF80u, 0x4000u, 0xC040u, 0x3F00u,
        0x4120u, 0x3D80u, 0x4200u, 0x3E40u
    };
    size_t need = bf16_wind13_row_bytes(9u);
    bf16_wind13_row_meta_t ma = bf16_wind13_measure_row(row_a, 9u);
    uint8_t packed[32];
    size_t written = 0u;
    bf16_wind13_status_t st_p = bf16_wind13_pack_row(row_a, 9u, packed, sizeof(packed), &written);
    uint16_t unp[9] = {0};
    bf16_wind13_status_t st_u = bf16_wind13_unpack_row(packed, written, 9u, unp);
    int rt_ok = (st_p == BF16_WIND13_OK && st_u == BF16_WIND13_OK && written == need) ? 1 : 0;
    for (size_t i = 0u; i < 9u; ++i) {
        if (unp[i] != row_a[i]) rt_ok = 0;
    }

    const uint16_t row_twin[2] = {0x0000u, 0x3F80u};
    bf16_wind13_row_meta_t mt = bf16_wind13_measure_row(row_twin, 2u);
    uint8_t packed_twin[16];
    size_t w_twin = 0u;
    bf16_wind13_status_t st_twin = bf16_wind13_pack_row(row_twin, 2u, packed_twin, sizeof(packed_twin), &w_twin);

    const uint16_t W_margin[12] = {
        0x3E80u, 0x3C00u, 0x0000u, 0x0000u,
        0x4080u, 0x3D00u, 0x0000u, 0x0000u,
        0xBF00u, 0x3C00u, 0x0000u, 0x0000u
    };
    const uint32_t x_bits4[4] = {0x3F800000u, 0x3F800000u, 0x3F800000u, 0x3F800000u};
    int32_t sx4[4];
    uint16_t ex4[4];
    tg_i640_t acc3[3];
    size_t rcnt3[3];
    uint16_t rtmax3[3];
    uint8_t pruned3[3];
    tg_stats_t sm;
    tg_status_t st_gm = tier_gemv_argmax_bits(
        W_margin, 3u, 4u, x_bits4, 1u, sx4, ex4, acc3, rcnt3, rtmax3, pruned3, &sm
    );

    const uint16_t W_trap[4] = {
        0x3F80u, 0x0000u,
        0x3F7Fu, 0x3D00u
    };
    tg_stats_t st_t;
    tg_status_t st_gt = tier_gemv_argmax_bits(
        W_trap, 2u, 2u, x_bits4, 1u, sx4, ex4, acc3, rcnt3, rtmax3, pruned3, &st_t
    );

    const uint16_t W_nan[2] = {0x7FC0u, 0x3F80u};
    tg_stats_t snan;
    tg_status_t st_nan = tier_gemv_argmax_bits(
        W_nan, 1u, 2u, x_bits4, 1u, sx4, ex4, acc3, rcnt3, rtmax3, pruned3, &snan
    );

    printf("{\\"wind13_row_bytes\\":%zu,\\"wind13_written\\":%zu,\\"wind13_min_exp\\":%u,"
           "\\"wind13_span\\":%u,\\"wind13_rt_ok\\":%d,\\"wind13_hex\\":\\"",
           need, written, (unsigned)ma.min_exp, (unsigned)ma.span, rt_ok);
    for (size_t i = 0u; i < written; ++i) {
        printf("%02x", (unsigned)packed[i]);
    }
    printf("\\",\\"wind13_twin_app\\":%u,\\"wind13_twin_status\\":%d,"
           "\\"margin_status\\":%d,\\"margin_best\\":%zu,\\"margin_early\\":%d,"
           "\\"margin_tiers\\":%zu,\\"margin_total_tiers\\":%zu,"
           "\\"trap_status\\":%d,\\"trap_best\\":%zu,\\"trap_early\\":%d,"
           "\\"nan_status\\":%d}\\n",
           (unsigned)mt.applicable, (int)st_twin,
           (int)st_gm, sm.best_row, sm.certified_early,
           sm.tiers_evaluated, sm.total_active_tiers,
           (int)st_gt, st_t.best_row, st_t.certified_early,
           (int)st_nan);
    return 0;
}
"""
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            src_path = tmp / "prct_kernel_bridge.c"
            exe_path = tmp / "prct_kernel_bridge"
            src_path.write_text(c_src, encoding="utf-8")
            comp = subprocess.run(
                [cc_bin, "-std=c99", "-O2", "-Wall", "-Wextra", "-Werror", f"-I{inc_dir}", str(src_path), "-o", str(exe_path)],
                capture_output=True,
                text=True,
                timeout=15,
            )
            if comp.returncode != 0:
                return _fail_result(spec, f"C99 compile failed: {comp.stderr.strip()}", resolved, t0)
            run = subprocess.run([str(exe_path)], capture_output=True, text=True, timeout=10)
            if run.returncode != 0:
                return _fail_result(spec, f"C99 runner exited {run.returncode}: {run.stderr.strip()}", resolved, t0)
            c_out = json.loads(run.stdout.strip())

        py_meas = Wind13Codec.measure_row(row_a)
        py_packed = Wind13Codec.pack_row(row_a)
        py_unp = Wind13Codec.unpack_row(bytes.fromhex(c_out["wind13_hex"]), len(row_a))
        twin_meas = Wind13Codec.measure_row(row_twin)
        twin_rejected = False
        try:
            Wind13Codec.pack_row(row_twin)
        except PRCTInputError:
            twin_rejected = True

        wind13_parity = (
            c_out["wind13_rt_ok"] == 1
            and c_out["wind13_row_bytes"] == py_meas["packed_bytes"] == len(py_packed) == 16
            and c_out["wind13_min_exp"] == py_meas["min_exp"]
            and c_out["wind13_span"] == py_meas["span"]
            and c_out["wind13_hex"] == py_packed.hex()
            and py_unp == tuple(row_a)
            and c_out["wind13_twin_app"] == 0
            and c_out["wind13_twin_status"] == 1
            and twin_meas["applicable"] is False
            and twin_rejected is True
        )

        x_ones = [Fraction(1), Fraction(1), Fraction(1), Fraction(1)]
        py_margin = JewelGemvEngine.gemv_certified_interval(w_margin, x_ones, stop_on_margin=True)
        py_trap = JewelGemvEngine.gemv_certified_interval(w_trap, [Fraction(1), Fraction(1)], stop_on_margin=True)
        nan_rejected = False
        try:
            JewelGemvEngine.gemv_certified_interval([[0x7FC0, 0x3F80]], [Fraction(1), Fraction(1)])
        except PRCTInputError:
            nan_rejected = True

        tier_gemv_parity = (
            c_out["margin_status"] == 0
            and c_out["margin_best"] == py_margin["winner_row"] == py_margin["exact_winner_row"] == 1
            and c_out["margin_early"] == 1
            and py_margin["early_exited"] is True
            and c_out["trap_status"] == 0
            and c_out["trap_best"] == py_trap["winner_row"] == py_trap["exact_winner_row"] == 1
            and c_out["nan_status"] == 2
            and nan_rejected is True
        )
        checks = {
            "c99_wall_wextra_werror_clean": True,
            "wind13_bit_exact_c_py_and_overflow_twin": wind13_parity,
            "tier_gemv_640bit_early_exit_trap_and_nan_twin": tier_gemv_parity,
        }
        all_ok = all(checks.values())
        return {
            "key": spec.key,
            "title": spec.title,
            "status": "PASS" if all_ok else "FAIL",
            "root": str(resolved),
            "reason": "Freestanding C99 bf16_wind13 & 640-bit tier_gemv match PRCT silicon bit-for-bit"
            if all_ok
            else "C99 vs PRCT silicon parity mismatch",
            "checks": checks,
            "telemetry": c_out,
            "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        }
    except Exception as exc:
        return _fail_result(spec, f"Bridge exception: {exc}", resolved, t0)


def bridge_dossiers(root: str | Path | None = None) -> dict[str, Any]:
    """Run & cross-verify key standalone dossiers demonstrators against PRCT Collatz & Wind13 engines."""
    spec = _SPEC_BY_KEY["dossiers"]
    t0 = time.perf_counter()
    resolved = _resolve_root(spec, explicit_root=root)
    if resolved is None:
        return _unavailable_result(spec, f"Companion repo missing `{spec.marker_relpath}`")
    demo_dir = resolved / "demonstrators"
    bf16_script = demo_dir / "lossless_bf16_weight_compression.py"
    collatz_script = demo_dir / "collatz_seam_carry_and_horizon_bit.py"
    if not bf16_script.is_file() or not collatz_script.is_file():
        return _unavailable_result(spec, "Companion repo missing BF16 or Collatz demonstrator script", resolved)
    try:
        r_bf16 = subprocess.run(
            [sys.executable, "-B", str(bf16_script), "--json"],
            capture_output=True,
            text=True,
            timeout=25,
        )
        if r_bf16.returncode != 0:
            return _fail_result(spec, f"lossless_bf16_weight_compression exited {r_bf16.returncode}", resolved, t0)
        bf16_json = json.loads(r_bf16.stdout)

        r_col = subprocess.run(
            [sys.executable, "-B", str(collatz_script), "--json"],
            capture_output=True,
            text=True,
            timeout=25,
        )
        if r_col.returncode != 0:
            return _fail_result(spec, f"collatz_seam_carry_and_horizon_bit exited {r_col.returncode}", resolved, t0)
        col_json = json.loads(r_col.stdout)

        prct_col = dissolve_collatz_operators(modulus=24)
        demo_files = sorted(
            p.name for p in demo_dir.glob("*.py")
            if p.name not in ("__init__.py", "run_all.py")
        )
        checks = {
            "bf16_demonstrator_all_verified": bool(bf16_json.get("all_verified")),
            "bf16_zero_bit_errors": int(bf16_json.get("smollm2_135m_verification", {}).get("bit_errors", -1)) == 0,
            "collatz_27_exceptions_verified": int(col_json.get("section5_pinch_exceptions_and_200bit_cert", {}).get("exceptions_count", 0)) == 27,
            "collatz_prct_dissolution_exact": bool(prct_col.get("all_exact")),
        }
        all_ok = all(checks.values())
        return {
            "key": spec.key,
            "title": spec.title,
            "status": "PASS" if all_ok else "FAIL",
            "root": str(resolved),
            "reason": f"Verified standalone BF16/Collatz demonstrators & cross-checked against PRCT ({len(demo_files)} demonstrators on disk)"
            if all_ok
            else "Dossiers demonstrator cross-check failed",
            "checks": checks,
            "demonstrator_count": len(demo_files),
            "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        }
    except Exception as exc:
        return _fail_result(spec, f"Bridge exception: {exc}", resolved, t0)


def bridge_cards(root: str | Path | None = None) -> dict[str, Any]:
    """Run OmniDeck V50 spatial-clarity verifier & cross-check `[7,4,3]` syndrome partitioning."""
    spec = _SPEC_BY_KEY["cards"]
    t0 = time.perf_counter()
    resolved = _resolve_root(spec, explicit_root=root)
    if resolved is None:
        return _unavailable_result(spec, f"Companion repo missing `{spec.marker_relpath}`")
    script = resolved / spec.marker_relpath
    pp_parts = [
        str(resolved / "provenance" / "earlier_prototypes"),
        str(resolved / "provenance" / "history_v24_v38"),
        str(resolved),
    ]
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(pp_parts)
    try:
        run = subprocess.run(
            [sys.executable, "-B", str(script), "--verify-only"],
            capture_output=True,
            text=True,
            timeout=30,
            env=env,
        )
        if run.returncode != 0:
            return _fail_result(spec, f"OmniDeck V50 --verify-only exited {run.returncode}: {run.stderr.strip()}", resolved, t0)
        v50 = json.loads(run.stdout)

        # Cross-verify PRCT [7,4,3] zero-syndrome partition (16 codewords out of 128 states)
        cw_count = sum(1 for w in range(128) if hamming7_canon_syn(w) == 0)
        wb_html = (resolved / "working_notes" / "omnideck_spatial_workbench.html").is_file()
        checks = {
            "v50_proof_verified": v50.get("status") == "OMNIDECK_V50_SPATIAL_CLARITY_HEIRLOOM_VERIFIED",
            "v50_2000_deals_passed": v50.get("simulations") == "OMNIDECK_V50_2000_DEALS_ALL_PASSED" and v50.get("total_deals") == 2000,
            "v50_72_card_fano_split": (
                v50.get("fano_symmetric_codewords") == 9
                and v50.get("fano_broken_pencil_cards") == 63
                and v50.get("inert_8blade_spirals") == 0
                and v50.get("inert_regular_dual_squares") == 0
            ),
            "prct_hamming7_16_codeword_partition": cw_count == 16,
            "workbench_html_present": wb_html,
        }
        all_ok = all(checks.values())
        return {
            "key": spec.key,
            "title": spec.title,
            "status": "PASS" if all_ok else "FAIL",
            "root": str(resolved),
            "reason": "OmniDeck V50 72-card architecture, 2000 simulation deals & workbench HTML verified"
            if all_ok
            else "OmniDeck V50 cross-check failed",
            "checks": checks,
            "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        }
    except Exception as exc:
        return _fail_result(spec, f"Bridge exception: {exc}", resolved, t0)


def bridge_prism(root: str | Path | None = None) -> dict[str, Any]:
    """Cross-verify PRISM cyclic expansion harmonics & bounded LODA execution against PRCT deconvolution."""
    spec = _SPEC_BY_KEY["prism"]
    t0 = time.perf_counter()
    resolved = _resolve_root(spec, explicit_root=root)
    if resolved is None:
        return _unavailable_result(spec, f"Companion repo missing `{spec.marker_relpath}`")

    prev_dont_write = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        p_spec = importlib.util.spec_from_file_location("_ecosystem_prism", resolved / "prism.py")
        if p_spec is None or p_spec.loader is None:
            return _fail_result(spec, "Could not load prism.py spec", resolved, t0)
        prism_mod = importlib.util.module_from_spec(p_spec)
        sys.modules["_ecosystem_prism"] = prism_mod
        p_spec.loader.exec_module(prism_mod)

        sc = prism_mod.scene(10, 7)
        harm = prism_mod.harmonics(10, 7)
        ch3 = [row for row in harm if row["d"] == 3][0]
        dg = sc["digits"]
        deconv = reciprocal_142857_deconvolve([280 // d for d in dg])

        fact = prism_mod.run_loda("mov $1,1 | lpb $0 | mul $1,$0 | sub $0,1 | lpe | mov $0,$1", count=8, offset=0)
        div0_rejected = False
        try:
            prism_mod.run_loda("div $0,0", count=2, offset=0)
        except ValueError:
            div0_rejected = True

        checks = {
            "scene_1_over_7_repetend_exact": (
                sc["period"] == 6
                and sc["repetend"] == 142857
                and dg == [1, 4, 2, 8, 5, 7]
                and sc["carries_modulus"] == [6]
            ),
            "harmonics_phi3_silent_channel": ch3["phi"] == 111 and ch3["silent"] is True and ch3["channel"] == 0,
            "prct_reciprocal_142857_deconv_unit_impulse": deconv == (
                Fraction(1), Fraction(0), Fraction(0), Fraction(0), Fraction(0), Fraction(0)
            ),
            "loda_factorial_and_div0_twin": fact == [1, 1, 2, 6, 24, 120, 720, 5040] and div0_rejected,
        }
        all_ok = all(checks.values())
        return {
            "key": spec.key,
            "title": spec.title,
            "status": "PASS" if all_ok else "FAIL",
            "root": str(resolved),
            "reason": "PRISM 1/7 silent Phi_3 channel, PRCT 142857 deconvolution & bounded LODA match exact"
            if all_ok
            else "PRISM cross-verification failed",
            "checks": checks,
            "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        }
    except Exception as exc:
        return _fail_result(spec, f"Bridge exception: {exc}", resolved, t0)
    finally:
        sys.modules.pop("_ecosystem_prism", None)
        sys.dont_write_bytecode = prev_dont_write


def bridge_assemble(root: str | Path | None = None) -> dict[str, Any]:
    """Run native `rubicon_suite` hardware binary & cross-check `[7,4,3]` syndrome structure with PRCT."""
    spec = _SPEC_BY_KEY["assemble"]
    t0 = time.perf_counter()
    resolved = _resolve_root(spec, explicit_root=root)
    if resolved is None:
        return _unavailable_result(spec, f"Companion repo missing `{spec.marker_relpath}`")
    exe = resolved / "rubicon_suite"
    if not exe.is_file() or not os.access(exe, os.X_OK):
        return _fail_result(spec, f"Executable binary not runnable: {exe}", resolved, t0)
    try:
        run = subprocess.run([str(exe)], cwd=str(resolved), capture_output=True, text=True, timeout=15)
        banner = "ALL CAPABILITIES AND THEOREMS DEMONSTRATED AND VERIFIED ON SILICON"
        syns_single = [hamming7_canon_syn(1 << bit) for bit in range(7)]
        checks = {
            "rubicon_suite_exit_0": run.returncode == 0,
            "silicon_theorems_verified_banner": banner in run.stdout,
            "prct_hamming7_single_bit_bijection_1_to_7": sorted(syns_single) == [1, 2, 3, 4, 5, 6, 7],
        }
        all_ok = all(checks.values())
        return {
            "key": spec.key,
            "title": spec.title,
            "status": "PASS" if all_ok else "FAIL",
            "root": str(resolved),
            "reason": "Native rubicon_suite theorems 0.1..0.17 verified & Hamming [7,4,3] syndrome parity matches PRCT"
            if all_ok
            else f"rubicon_suite verification failed (rc={run.returncode})",
            "checks": checks,
            "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        }
    except Exception as exc:
        return _fail_result(spec, f"Bridge exception: {exc}", resolved, t0)


_BRIDGE_DISPATCH = {
    "axioms": bridge_axioms,
    "dossiers": bridge_dossiers,
    "kernels": bridge_kernels,
    "cards": bridge_cards,
    "prism": bridge_prism,
    "assemble": bridge_assemble,
}


def audit_ecosystem(
    siblings: Sequence[str] | None = None,
    *,
    roots: Mapping[str, str | Path | None] | None = None,
) -> dict[str, Any]:
    """Run all available cross-ecosystem bridges; clean standalone clones report UNAVAILABLE without failing."""
    t0 = time.perf_counter()
    if siblings is None:
        selected = [spec.key for spec in SIBLING_SPECS]
    else:
        selected = []
        for raw in siblings:
            k = str(raw).strip().lower()
            if k not in _BRIDGE_DISPATCH:
                raise PRCTInputError(f"Unknown ecosystem sibling {raw!r}; expected one of {tuple(_BRIDGE_DISPATCH)}")
            if k not in selected:
                selected.append(k)

    discovered = discover_ecosystem(roots=roots)
    bridges: dict[str, dict[str, Any]] = {}
    passed = 0
    failed = 0
    unavailable = 0
    for key in selected:
        root_arg = discovered[key]["root"]
        if root_arg is None and roots is not None:
            res = _unavailable_result(_SPEC_BY_KEY[key], "Not supplied in roots override")
        elif root_arg is None:
            res = _unavailable_result(_SPEC_BY_KEY[key], f"Companion repo missing `{_SPEC_BY_KEY[key].marker_relpath}`")
        else:
            res = _BRIDGE_DISPATCH[key](root_arg)
        bridges[key] = res
        if res["status"] == "PASS":
            passed += 1
        elif res["status"] == "FAIL":
            failed += 1
        else:
            unavailable += 1

    available_count = passed + failed
    all_available_passed = failed == 0
    if failed > 0:
        mode = "ECOSYSTEM_DEGRADED"
    elif available_count == 0:
        mode = "STANDALONE_ONLY"
    else:
        mode = "ECOSYSTEM_CONNECTED"

    return {
        "mode": mode,
        "all_available_passed": all_available_passed,
        "selected_count": len(selected),
        "available_count": available_count,
        "passed_count": passed,
        "failed_count": failed,
        "unavailable_count": unavailable,
        "discovered": discovered,
        "bridges": bridges,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
    }


__all__ = [
    "SIBLING_SPECS",
    "discover_ecosystem",
    "audit_ecosystem",
    "bridge_axioms",
    "bridge_dossiers",
    "bridge_kernels",
    "bridge_cards",
    "bridge_prism",
    "bridge_assemble",
]
