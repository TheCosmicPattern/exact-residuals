"""Core exact primitives, catalogs, polynomial/rational helpers, and CLI/JSON utilities for PRCT."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
import csv
from dataclasses import dataclass, field
from fractions import Fraction
import hashlib
import io
from itertools import combinations, permutations, product
import json
import math
from pathlib import Path
import random
import re
import sys
from typing import Any, Callable, Iterable, Mapping, Optional, Sequence

_EXACT_RATIONAL_RE = re.compile(r"^[+-]?\d+(?:/[+-]?\d+)?$")


class PRCTInputError(ValueError):
    """Raised when input violates exact PRCT typing or shape invariants."""


class PRCTResourceLimit(RuntimeError):
    """Raised when an explicit finite enumeration budget is reached (never falsifies)."""

    def __init__(self, label: str, observed: int, limit: int) -> None:
        """Record which finite enumeration limit was exceeded without invalidating exact domain proofs."""
        super().__init__(f"{label} exceeded budget ({observed} > {limit})")
        self.label = label
        self.observed = observed
        self.limit = limit


def popcount(x: int) -> int:
    """Count set bits of integer x cleanly on Python 3.9+ (no int.bit_count needed)."""
    if x < 0:
        raise PRCTInputError("popcount requires nonnegative integer bitmask")
    return bin(x).count("1")


def exact_int(value: Any, label: str = "integer") -> int:
    """Enforce strict integer without accepting bool (`True == 1`) or float coercion."""
    if type(value) is not int:
        raise PRCTInputError(f"{label} must be an exact int, got {type(value).__name__}")
    return value


def positive_int(value: Any, label: str = "positive integer") -> int:
    """Enforce strictly positive exact integer."""
    v = exact_int(value, label)
    if v <= 0:
        raise PRCTInputError(f"{label} must be > 0, got {v}")
    return v


def _ratio_literal(text: str, label: str) -> Fraction:
    """Parse a validated integer or ratio, allowing a sign on either integer."""
    numerator, separator, denominator = text.partition("/")
    try:
        return Fraction(int(numerator), int(denominator) if separator else 1)
    except ZeroDivisionError as exc:
        raise PRCTInputError(f"{label} has zero denominator: {text!r}") from exc


def exact_rational(value: Any, label: str = "rational") -> Fraction:
    """Coerce int, Fraction, or exact integer-ratio string into Fraction (never bool/float)."""
    if type(value) is bool:
        raise PRCTInputError(f"{label} rejects bool alias")
    if isinstance(value, Fraction):
        return value
    if type(value) is int:
        return Fraction(value, 1)
    if isinstance(value, str):
        s = value.strip()
        if _EXACT_RATIONAL_RE.fullmatch(s):
            return _ratio_literal(s, label)
    raise PRCTInputError(f"{label} requires int, Fraction, or exact 'p/q' string, got {value!r}")


def permissive_rational(value: Any, max_den: int = 10 ** 9) -> Fraction:
    """Convert numeric input (including decimal strings/floats from CSV) to bounded exact Fraction."""
    if type(value) is bool:
        raise PRCTInputError("bool is not a numeric residual")
    if isinstance(value, Fraction):
        return value
    if type(value) is int:
        return Fraction(value, 1)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise PRCTInputError(f"non-finite float {value!r}")
        return Fraction(str(value)).limit_denominator(max_den)
    if isinstance(value, str):
        s = value.strip()
        if _EXACT_RATIONAL_RE.fullmatch(s):
            return _ratio_literal(s, "rational")
        try:
            return Fraction(s).limit_denominator(max_den)
        except (ValueError, ZeroDivisionError) as exc:
            raise PRCTInputError(f"cannot parse {value!r} as rational") from exc
    raise PRCTInputError(f"unsupported rational value {value!r}")


def typed_reading_key(value: Any) -> Any:
    """Type-preserving structural hash key (`True` != `1`, `'0'` != `0`, explicit null tuples)."""
    if isinstance(value, tuple):
        return ("tuple", tuple(typed_reading_key(item) for item in value))
    if isinstance(value, list):
        return ("list", tuple(typed_reading_key(item) for item in value))
    if isinstance(value, Mapping):
        # A phase group can keep its size while event 0 is replaced by
        # False. Check both sides of the association, in any printing order.
        return ("mapping", frozenset((typed_reading_key(k), typed_reading_key(v))
                                     for k, v in value.items()))
    if isinstance(value, Fraction):
        return ("Fraction", value.numerator, value.denominator)
    return (type(value).__name__, value)


def _clock_quantity(value: Any) -> Fraction:
    """Preserve a decimal timestamp at the precision supplied by the caller."""
    # Even a tiny difference can put an arrival on the other side of a
    # half period. The general denominator limit would erase that decision.
    if isinstance(value, (str, float)):
        if isinstance(value, str) and _EXACT_RATIONAL_RE.fullmatch(value.strip()):
            return exact_rational(value)
        try:
            return Fraction(str(value).strip())
        except (ValueError, ZeroDivisionError) as exc:
            raise PRCTInputError(f"invalid time {value!r}") from exc
    return exact_rational(value, "time")


def normalize_cell_status(value: Any) -> Any:
    """Lift missing/NA/None cells into explicit typed status tuples without zero-conflation."""
    if value is None:
        return ("null", "none")
    if isinstance(value, str):
        stripped = value.strip()
        if stripped == "":
            return ("null", "empty")
        if stripped.upper() in ("NA", "N/A", "NULL", "NAN", "<MISSING>", "MISSING", "UNDEFINED"):
            return ("null", stripped.upper())
        return stripped
    if isinstance(value, float) and math.isnan(value):
        return ("null", "NaN")
    return value


def ascii_prct_signature() -> dict[str, Any]:
    """Verify `'PRCT' ^ 0x7F == '/-<+'` and return per-letter operator bindings."""
    letters = ("P", "R", "C", "T")
    bytes_in = tuple(ord(ch) for ch in letters)
    comp = tuple(b ^ 0x7F for b in bytes_in)
    comp_chars = "".join(chr(b) for b in comp)
    if comp_chars != "/-<+":
        raise RuntimeError("ASCII 0x7F complement invariant violated")
    return {
        "word": "PRCT",
        "bytes": bytes_in,
        "complement_0x7F": comp,
        "complement_str": comp_chars,
        "roles": {
            "P": {"comp": "/", "meaning": "Projective quotient / cleave boundary"},
            "R": {"comp": "-", "meaning": "Residual / difference cocycle"},
            "C": {"comp": "<", "meaning": "Directed chiral / poset incidence ordering"},
            "T": {"comp": "+", "meaning": "Tomographic return / additive recomposition"},
        },
    }


def rref_fraction(
    A: Sequence[Sequence[Any]],
    b: Optional[Sequence[Any]] = None,
    *,
    strict_rational: bool = True,
) -> dict[str, Any]:
    """Exact rational Gauss-Jordan RREF with row-operation certificate `U` (`U @ A == R`).

    Validates rectangularity and vector length so truncated rows never go unnoticed.
    """
    if not isinstance(A, (list, tuple)) or not A:
        raise PRCTInputError("matrix A must be nonempty")
    n_cols = len(A[0])
    if n_cols == 0 or any(not isinstance(row, (list, tuple)) or len(row) != n_cols for row in A):
        raise PRCTInputError("matrix A must be strictly rectangular with positive width")
    m_rows = len(A)
    def coerce(value, label):
        # The permissive converter's second argument is a denominator
        # bound. A field name there breaks even a decimal identity matrix.
        return exact_rational(value, label) if strict_rational else permissive_rational(value)
    mat = [[coerce(v, f"A[{i}][{j}]") for j, v in enumerate(row)] for i, row in enumerate(A)]
    has_rhs = b is not None
    rhs: list[Fraction] = []
    if b is not None:
        if len(b) != m_rows:
            raise PRCTInputError(f"RHS length {len(b)} != row count {m_rows}")
        rhs = [coerce(v, f"b[{i}]") for i, v in enumerate(b)]
    U = [[Fraction(1 if i == j else 0) for j in range(m_rows)] for i in range(m_rows)]
    pivots: list[int] = []
    r = 0
    for c in range(n_cols):
        piv = next((i for i in range(r, m_rows) if mat[i][c] != 0), None)
        if piv is None:
            continue
        if piv != r:
            mat[r], mat[piv] = mat[piv], mat[r]
            U[r], U[piv] = U[piv], U[r]
            if has_rhs:
                rhs[r], rhs[piv] = rhs[piv], rhs[r]
        scale = mat[r][c]
        mat[r] = [v / scale for v in mat[r]]
        U[r] = [v / scale for v in U[r]]
        if has_rhs:
            rhs[r] = rhs[r] / scale
        for i in range(m_rows):
            if i != r and mat[i][c] != 0:
                fac = mat[i][c]
                mat[i] = [a - fac * p for a, p in zip(mat[i], mat[r])]
                U[i] = [a - fac * p for a, p in zip(U[i], U[r])]
                if has_rhs:
                    rhs[i] = rhs[i] - fac * rhs[r]
        pivots.append(c)
        r += 1
        if r == m_rows:
            break

    nullspace: list[tuple[Fraction, ...]] = []
    piv_set = set(pivots)
    for c in range(n_cols):
        if c not in piv_set:
            vec = [Fraction(0)] * n_cols
            vec[c] = Fraction(1)
            for row_i, piv_c in enumerate(pivots):
                vec[piv_c] = -mat[row_i][c]
            nullspace.append(tuple(vec))

    left_null = [tuple(U[i]) for i in range(r, m_rows)]
    out: dict[str, Any] = {
        "rows": m_rows,
        "cols": n_cols,
        "rank": len(pivots),
        "pivots": tuple(pivots),
        "rref": tuple(tuple(row) for row in mat),
        "row_ops_U": tuple(tuple(row) for row in U),
        "nullspace_basis": tuple(nullspace),
        "left_null_basis": tuple(left_null),
    }
    if has_rhs:
        bad = next((i for i in range(r, m_rows) if rhs[i] != 0), None)
        if bad is not None:
            out["status"] = "incompatible"
            out["particular"] = None
            out["incompatibility_certificate"] = tuple(U[bad])
            out["defect"] = rhs[bad]
        else:
            x0 = [Fraction(0)] * n_cols
            for row_i, piv_c in enumerate(pivots):
                x0[piv_c] = rhs[row_i]
            out["status"] = "unique" if not nullspace else "affine_fiber"
            out["particular"] = tuple(x0)
            out["incompatibility_certificate"] = None
    return out


def mat_mul_q(A: Sequence[Sequence[Fraction]], B: Sequence[Sequence[Fraction]]) -> list[list[Fraction]]:
    """Exact rational matrix multiplication."""
    if not A or not B or len(A[0]) != len(B):
        raise PRCTInputError("incompatible matrix dimensions for multiplication")
    bt = [list(col) for col in zip(*B)]
    return [[sum((a * b for a, b in zip(row, col)), Fraction(0)) for col in bt] for row in A]


def mat_inv_q(A: Sequence[Sequence[Any]], *, strict_rational: bool = True) -> list[list[Fraction]]:
    """Exact rational square matrix inverse via `rref_fraction`."""
    n = len(A)
    if n == 0 or any(len(row) != n for row in A):
        raise PRCTInputError("matrix inversion requires nonempty square matrix")
    res = rref_fraction(A, strict_rational=strict_rational)
    if res["rank"] != n:
        raise PRCTInputError("matrix is singular over Q")
    # U A = R. At full square rank R is the identity, so one reduction
    # already supplies all the columns, including any pivot exchanges.
    return [list(row) for row in res["row_ops_U"]]


def bareiss_det(M: Sequence[Sequence[int]]) -> int:
    """Division-exact integer Bareiss determinant algorithm."""
    n = len(M)
    if n == 0:
        return 1
    if any(len(row) != n for row in M):
        raise PRCTInputError("Bareiss determinant requires square matrix")
    A = [[exact_int(v, "matrix entry") for v in row] for row in M]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            swap = next((r for r in range(k + 1, n) if A[r][k] != 0), None)
            if swap is None:
                return 0
            A[k], A[swap] = A[swap], A[k]
            sign = -sign
        piv = A[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = A[i][j] * piv - A[i][k] * A[k][j]
                if prev != 1:
                    num //= prev
                A[i][j] = num
        prev = piv
    return sign * A[n - 1][n - 1]


PRCT_FOUR_FACES: dict[str, dict[str, Any]] = {
    "I": {
        "name": "Face I — Multi-View Relational Scenes, Tableaus, Legends & Allocations",
        "primitive": "Carrier K retaining multiplicity, surjective views q_j : K -> I_j, lossless split (q, s, r)",
        "blades": ("table", "cleave", "views", "relate"),
        "core_apis": (
            "PreparedScene",
            "reciprocal_surface_match",
            "minimal_forbidden_partials_nkots",
            "positive_vs_polarized_horn_closure",
            "audit_and_repair_views",
            "wrap_lossy_cleave",
            "schur_covariance_split",
        ),
    },
    "II": {
        "name": "Face II — Tight Discrete Packing, Mirror Operations & View Horizons",
        "primitive": "Exact check epimorphisms, horizon bit decimation C_1 <-> C_3, signed zeros +0 != -0, modular null lifts",
        "blades": ("block", "aha", "appose", "directionality", "arena", "seked", "extension"),
        "core_apis": (
            "rational_hamming_r_split",
            "enumerate_s7_f2_vs_q_dichotomy",
            "Automaton256Sitter",
            "Arena4096BitRouter",
            "epoch_inverse_844_encode",
            "golay24_encode",
            "seked_carry_coboundary_and_crt72_code",
            "purify_galois_closure_with_horizon_decimation",
            "verify_modular_null_to_output_lift",
            "audit_dynamic_horizon_binary_carry_and_coupled_tower",
        ),
    },
    "III": {
        "name": "Face III — Non-Inline Curvature, Overlapping Flat Views, Timing & Cascades",
        "primitive": "Dual-form flat Delta-Cancellation Gamma_m (sum=0), stretch M = g^-1 J^T J, spectral poles, continuous seams",
        "blades": ("series", "mesh", "tomography", "timing", "jet", "nonabelian", "unfreeze", "vision", "flux"),
        "core_apis": (
            "purify_direct_contacts_and_non_curvature",
            "verify_nine_harmonic_perspective_laws",
            "verify_continuous_seam_and_hankel_substance_relation",
            "hodge_helmholtz_graph_solve",
            "sparse_cographic_fault_decode",
            "invert_base_shear_eq75",
            "nonabelian_graph_holonomy",
            "visual_spatial_qec_scene",
            "spectral_sturm_pade_thiele_bridge",
            "analyze_timing_and_jitter_differentials",
        ),
    },
    "IV": {
        "name": "Face IV — Sequential Residual Closure, Calibration Duality & 18 Safeguards",
        "primitive": "Partial-inverse defect product I - L Q^[k] = E_k ... E_1, double-annihilator calibration, failing-twin gates",
        "blades": ("calibrate",),
        "core_apis": (
            "PRCTCarrier",
            "PRCTSwissMultitool",
            "PRCTWhole",
            "reveal_from_nots_and_nts",
            "calibration_not_not_and_period_six_bridge",
            "cyclotomic_shunts_and_blind_modes",
            "type_free_bilinear_trace_calibration",
            "cowork_auto_pipeline",
        ),
    },
}


PRCT_DISAMBIGUATIONS: dict[str, dict[str, Any]] = {
    "R": {
        "title": "10 Distinct Mathematical Meanings of `R`",
        "entries": (
            ("R_role", "D - S", "Third role face of 2-DoF (S, D, R=D-S) with involution (D, S, -R)", "RoleTriad"),
            ("R_action", "R(ab,x) = R(a,x) * R(b, a.x)", "Partial associative action 1-cocycle with identity 0_R", "Face I"),
            ("R_borrow", "(a ^ b) & (b ^ c)", "Nibble/triangle borrow 2-cocycle separating XOR vs addition", "Face II"),
            ("R_sheet", "z ^ 0x7F = V(C(z))", "Low-7 sheet reflection in Klein-4 (V, C, R, N) on {0..255}", "Face II"),
            ("R_lag", "R(t) = E[X(t) X(0)^T] = e^{tA} C", "Stationary lag covariance with R(-t) = R(t)^T", "Face III"),
            ("R_bundle", "-S + K -> r' = (-S + K)r", "Linear/hypocoercive residual bundle operator (K^T = -K)", "Face III"),
            ("R_raw_shunt", "(Phi_n(X) - 1)/(X - 1)", "Raw cyclotomic shunt (tears at d=p^a) vs normalized N_n(X)", "Face IV"),
            ("R_retained", "r_ret = (I - BP)e", "Covariance-orthogonal fiber residual after summary projection", "Face I"),
            ("R_rhind", "R / 7 Egyptian unit sum", "Residue remainder modulo 7 decomposed via Sylvester/Rhind units", "Face II"),
            ("R_rest", "sum_{k != a,b} 1/((a-x_k)(b-x_k))", "External zero rest governing neighbor-gap equipoise e = 2gR", "Face III"),
        ),
    },
    "epoch": {
        "title": "4 Distinct Meanings of `Epoch`",
        "entries": (
            ("Content Digest Epoch", "sha256(source bytes)", "Immutable snapshot of verified tables or data streams", "Face IV"),
            ("Data-Selected First Return", "(i, j, y): O(x_i) == O(x_j)", "First observation or Hamming syndrome recurrence index", "Face II"),
            ("Continuous Moving Frame", "y = C_t x, Omega = C'_t C_t^-1", "Time-varying gauge connection transforming velocity and covariance", "Face III"),
            ("Periodic Work-Count Lock", "m | d_k => R^{d_k} = I", "Modulus-aligned work step eliminating carry phase wander", "Face III"),
        ),
    },
    "im": {
        "title": "2 Distinct Meanings of `Im`",
        "entries": (
            ("Im_attained", "Im(Q) = Q(X)", "Set of attained output values / image of operator probe Q", "Face IV"),
            ("Im_signature_collision", "same header/shape, diff body", "Distinct implementations sharing an identical exported signature", "Face I"),
        ),
    },
    "negation": {
        "title": "6 Non-Interchangeable Zero & Negation States",
        "entries": (
            ("0_R", "Cocycle identity", "Zero comparison/transport defect; does not imply target membership", "Face I"),
            ("0_E / ARE", "Surviving fiber F", "Compatible occurrences agreeing on all retained views", "Face I"),
            ("NOT_carrier", "K \\ F (or x ^ 0xFF)", "Complement strictly inside declared carrier K", "Face I/II"),
            ("n't / N'T", "|F| - 1 (or z ^ 0x80)", "Unresolved co-alias multiplicity inside retained fiber, or omitted sheet", "Face I/II"),
            ("Not-Maybes", "v not in pi_c(F)", "Domain values strictly excluded on every surviving member of F", "Face I"),
            ("NULL / VOID / Bounds", "('null', r) / F==empty / AtLeast", "Missing slot vs out-of-domain empty fiber vs one-sided precision bound", "Face I"),
        ),
    },
    "roles": {
        "title": "Column Roles, Generating Media & Defect Authority Lattice",
        "entries": (
            ("CONSTANT", "|im(c)| <= 1", "Zero separating power (ker = K^2)", "Face I"),
            ("ADDRESS", "|im(c)| == |K|", "Singleton occurrence label (row ID/timestamp); not explanatory alone", "Face I"),
            ("READER", "1 < |im(c)| < |K|", "Genuine classifying partition on common attained domain", "Face I"),
            ("GENERATING_MEDIUM", "Group of co-derived views", "Prevents co-derived transforms from posing as independent sensors", "Face I"),
            ("Defect Authority Lattice", "DET < RTR < SEP < CON < CLS", "Five disjoint families: Biases, Canaries, Pitfalls, Cleaves, Shunts", "Face IV"),
        ),
    },
}


PRCT_CROSS_FIELD_GLOSSARY: dict[str, dict[str, str]] = {
    "PRCT": {
        "plain_english": "Tracks BOTH how many whole steps/periods elapsed (the quotient/carry) AND what remainder sits inside the current period, plus how non-commuting sensors fail to match.",
        "formula": "total = q * P + r,  0 <= r < P;  Hol_{(a,b)}(x) = F_a(F_b(x)) - F_b(F_a(x))",
        "statistics_ml": "Factorized partition stratification + non-additive interaction residual",
        "signal_control_timing": "Phase unwrapping (cycle slip count + fractional phase offset)",
        "databases_systems_coding": "Functional dependency + exact quotient/remainder sharding key",
        "physics_applied_math": "Holonomy / discrete curvature on a discrete fiber bundle",
        "python_symbols": "linear_operator_zipper, schreier_cocycle_r, cowork_auto_pipeline",
    },
    "RoleTriad_and_Zipper": {
        "plain_english": "Represents any comparison as a 2-degree-of-freedom triple (Baseline S, Observed D, Residual R = D - S) and expands sequential pipeline mismatches via an exact discrete product rule (zipper) instead of linearizing.",
        "formula": "R_{v o u}(x) = R_v(D_u(x)) + S_v(D_u(x)) - S_v(S_u(x));  kappa_r(s,t) = e(s) ^ e(t) ^ e(s ^ t)",
        "statistics_ml": "Sequential treatment-effect decomposition / non-additive interaction chain",
        "signal_control_timing": "Multi-stage filter error propagation with exact state-carry term",
        "databases_systems_coding": "Incremental view-maintenance delta chain across composed transforms",
        "physics_applied_math": "Twisted 1-cocycle / Leibniz derivation + group-extension Schreier 2-cocycle",
        "python_symbols": "RoleTriad, linear_operator_zipper, nonlinear_operator_zipper, nonlinear_placed_triangle, schreier_multihop_zipper",
    },
    "Hol_(a,b)": {
        "plain_english": "Order defect between two operations: do action A then B, minus do action B then A (or round-trip b(a(r)) - r). Zero iff the operations commute or invert without carry leak.",
        "formula": "Hol_{(a,b)}(x) = (B o A)(x) - (A o B)(x)   (or round-trip (b(a(r)) - r))",
        "statistics_ml": "Non-exchangeable interaction term / quantization reconstruction residual",
        "signal_control_timing": "Path-dependent phase slip / twisted affine carry accumulation",
        "databases_systems_coding": "Write-order conflict / serialization anomaly / lossless cleave packet (a(r), b(a(r)) - r)",
        "physics_applied_math": "Commutator [A, B], discrete Stokes curl, cocycle obstruction",
        "python_symbols": "schreier_cocycle_r, integer_hamming_carry_cocycle, wrap_lossy_cleave, rational_hamming_r_split",
    },
    "Quotient_and_Remainder": {
        "plain_english": "Splitting any integer or timestamp into whole wrap counts (integer division) plus the local offset within one bin (modulo), and intersecting multiple window rates back to an exact interval.",
        "formula": "Delta = floor(t / P),   phi = t mod P,   t = Delta * P + phi",
        "statistics_ml": "Coarse stratum index (quotient) + within-stratum residual (remainder)",
        "signal_control_timing": "Integer cycle count (unwrap) + sub-period phase [0, P)",
        "databases_systems_coding": "Bucket page ID + intra-page byte offset",
        "physics_applied_math": "Winding number / topological charge + periodic angle coordinate",
        "python_symbols": "decompose_jitter_vs_drift_and_carry, quotient_interval_reconstruct, upper_cut_interval_return, epoch_inverse_844_encode",
    },
    "NOT": {
        "plain_english": "Explicit negation or polarity flip INSIDE a fixed universe: bits toggled from 1 to 0, mod-10 paired complement r + (9 - r) = 9, controller proposal sign reversal, or Sylvester Frobenius load mirror.",
        "formula": "NOT(x) = whole ^ x;  flush trigger: proposal * error <= 0;  frob_not = 53 - (cost % 54)",
        "statistics_ml": "Complement class Omega \\ S within a declared sample space",
        "signal_control_timing": "180-degree phase inversion / polarity sign-flip buffer flush trigger",
        "databases_systems_coding": "Bitwise XOR mask with all-ones / strict boolean complement",
        "physics_applied_math": "Z_2 involution / parity flip / half-period reflection",
        "python_symbols": "klein4_vcrn_sheets, stabilize_delayed_feedback_not_flush, observe_8lane_integer_ticks, audit_continuous_lag_and_chiral_jitter",
    },
    "N'T": {
        "plain_english": "Distinct underlying causes, phase offsets, or relaxation curves that collapse onto the EXACT SAME local reading ('couldn't tell them apart with this single probe alone').",
        "formula": "{ y != x : reading(y) == reading(x) };  15 aliases per [8,4,4] syndrome; K_2 vs K_8 share E=5/2 & t*=ln(16)/6",
        "statistics_ml": "Equivalence class / aliasing fiber / non-identifiable confounder set",
        "signal_control_timing": "Sub-tick phase ambiguity / variable-count carry wander / bounded jitter / crossing trap",
        "databases_systems_coding": "Hash collision bucket / projection equivalence under coarse index",
        "physics_applied_math": "Gauge orbit / fiber ker(pi) over base observation / zero-power skew circulation J",
        "python_symbols": "retime_8lane_untime_window, decompose_jitter_vs_drift_and_carry, audit_continuous_lag_and_chiral_jitter",
    },
    "UN": {
        "plain_english": "Structural change invisible to a local parity check or modulo-P clock alone: e.g. an [8,4,4] codeword slip (syndrome = 0) or an integer multiple of full periods P.",
        "formula": "syndrome(e) == 0 with e != 0;   returned = aft ^ un;   Delta_k = floor((t_k - t_0 + P/2)/P) - (n_k - n_0)",
        "statistics_ml": "Unobserved latent shift / invariance kernel invisible to marginal test",
        "signal_control_timing": "Full-period cycle slip / zero-syndrome synchronous timing jump",
        "databases_systems_coding": "Silent undetected corruption in single-check parity (rescued by dual key)",
        "physics_applied_math": "Nullspace kernel of check operator H; pure gauge transformation",
        "python_symbols": "retime_8lane_untime_window, observe_8lane_integer_ticks, rx_lens8, advance_pinned_code_844",
    },
    "ARE_NULL_VOID_NotMaybes": {
        "plain_english": "Distinguish presence (ARE), a scoped opposite (NOT), an alias (N'T), an impossible combination (Not-Maybes), a missing cell (NULL) and an out-of-scope cell (VOID). In the mod-10 channel report VOID instead marks an observed multiple of ten.",
        "formula": "{ARE, NOT, N'T, Not-Maybes, NULL, VOID};  mod-10: NULL (None) != VOID (r % 10 == 0)",
        "statistics_ml": "Observed 1 / Observed 0 / Aliased / Zero structural probability / Missing-at-slot / Out-of-support",
        "signal_control_timing": "Locked / Inverted / Phase-aliased / Forbidden pattern / Dropped channel (NULL) / Boundary null (VOID)",
        "databases_systems_coding": "TRUE / FALSE / Ambiguous-key / Check-constraint Violation / SQL NULL / Unmapped schema",
        "physics_applied_math": "Eigenstate / Complement / Degenerate subspace / Selection rule forbid / Hole / Outside domain",
        "python_symbols": "PreparedScene.query_implicative, normalize_cell_status, minimal_forbidden_partials_nkots, observe_8lane_integer_ticks",
    },
    "Epoch_and_EpochInverse": {
        "plain_english": "Either an exact 1.000x length-preserving [8,4,4] stream journal with O(1) two-byte random access (resetting accumulator to 0 on clean codewords), OR a periodic work-count lock m | d_k that freezes carry rotation R^d.",
        "formula": "Y_t = S_t ^ b_t, S_{t+1} = 0 if syn4(Y_t)==0 else Y_t;  b_t decoded from (Y_{t-1}, Y_t);  R^d = I iff m | d",
        "statistics_ml": "Lossless Markov byte journal + fixed-stratum periodic recalibration checkpoint",
        "signal_control_timing": "O(1) self-resetting frame codec + fixed-work-count PLL phase lock (eliminating R^d wander)",
        "databases_systems_coding": "Zero-overhead 1.000x append journal with O(1) arbitrary-offset read access",
        "physics_applied_math": "Null-pin reset section on F_2^8 + stationary cocycle trivialization m | d",
        "python_symbols": "epoch_inverse_844_encode, epoch_inverse_844_decode, epoch_inverse_844_random_access, decompose_jitter_vs_drift_and_carry",
    },
    "FOR_AFT_UN": {
        "plain_english": "For eight lanes, FOR is the expected mask. AFT selects a representative of the observed syndrome. UN records how the actual change differs from that choice. Together they recover the observed mask in all 128 charts. The signed errors are needed to update the ticks.",
        "formula": "FOR ^ AFT ^ UN == WHOLE;  returned = aft ^ un;  head->core (FOR) balanced against tail->core (AFT)",
        "statistics_ml": "Expected baseline + check residual + unmeasured confounding / bidirectional batch balance",
        "signal_control_timing": "All 15 nonempty zero-syndrome changes look quiet to the check. Keeping the difference from the representative recovers all 255 active masks.",
        "databases_systems_coding": "Expected mask + checksum syndrome + hidden bit-flip mask / two-ended work-stealing deque",
        "physics_applied_math": "Coset split separating local gauge from topological shift / two-ward chiral meet-in-the-middle",
        "python_symbols": "rx_lens8, retime_8lane_untime_window, observe_8lane_integer_ticks, audit_continuous_lag_and_chiral_jitter",
    },
    "B256_and_Klein4_VCRN": {
        "plain_english": "Maps any byte 0..255 losslessly into (active/return sheet bit, 4-bit codeword basin, 3-bit single-axis error), decomposes 8-bit truth tables into affine vs nonlinear interaction bits (Möbius RM(3,3)), and tracks the 4 byte symmetries (N'T ^0x80, NOT ^0xFF, low-7 flip ^0x7F, negated -z).",
        "formula": "addr8 = (sheet << 7) | (basin4 << 3) | syn3;  V(z)=z^0x80, C(z)=z^0xFF, R(z)=z^0x7F, N(z)=(-z)&255",
        "statistics_ml": "ANOVA-like main-effect (affine RM(1,3)) vs 2-way/3-way Boolean interaction flux + signed flip symmetries",
        "signal_control_timing": "1-byte state packet packing frame sheet, codebook index, and 1-lane fault syndrome",
        "databases_systems_coding": "Lossless 8-bit bitfield packing + 3-pass fast XOR Möbius transform",
        "physics_applied_math": "Z_2 x Z_2 Klein-4 dual sheet symmetry on width-128 division quotient q_128",
        "python_symbols": "b256_encode, b256_decode, klein4_vcrn_sheets, rm33_anf_mobius, Automaton256Sitter",
    },
    "Cleaving_and_Cleave_Seam": {
        "plain_english": "Chopping a continuous curve into discrete bins can merge distinct points or separate close neighbors across a bin boundary ('cleave seam'); storing exact residual b(q) - x makes quantization lossless and finds exact midpoints inside collided bins.",
        "formula": "Hol(x) = (q = floor(x/h), d = q*h - x), x = q*h - d;  seam split = (x_i + x_j)/2 inside shared q bin",
        "statistics_ml": "Discretization artifact control / decision-tree cutpoint midpoint refinement",
        "signal_control_timing": "ADC threshold chatter elimination via residual-retained rounding",
        "databases_systems_coding": "Lossless numeric binning retaining intra-bucket offset for exact key separation",
        "physics_applied_math": "Quotient projection fiber with exact branch-cut reconstruction map",
        "python_symbols": "PreparedScene.from_continuous_cleave, PreparedScene.resolve_cleave_seam_collisions, wrap_lossy_cleave",
    },
    "Ker_vs_Metric": {
        "plain_english": "Start from which pairs of items receive identical sensor outputs (equivalence kernel ker(f)) BEFORE imposing numbers or distances; two sensors translate bijectively without loss iff ker(f) == ker(g).",
        "formula": "ker(c) = {(x, y) in Omega x Omega : c(x) == c(y)};  ker(f) == ker(g) <=> f, g share a unique bijection",
        "statistics_ml": "Non-metric partition sufficiency / causal stratification before scoring",
        "signal_control_timing": "Encoder level-set equivalence before SNR normalization",
        "databases_systems_coding": "Relational GROUP BY partition invariance / lossless functional view check",
        "physics_applied_math": "Equivalence fiber ker(f) invariant under arbitrary relabeling of outputs",
        "python_symbols": "equivalence_kernel_pairs, reciprocal_surface_match, PreparedScene.mutual_availability_audit",
    },
    "nKot": {
        "plain_english": "A minimal impossible tuple: a small combination of column values that NEVER occurs in valid data while every proper sub-combination DOES occur (dual to parity cocircuits on linear codes).",
        "formula": "p not in Obs(R), all p' < p in Obs(R);  |nKots(C)| = sum_{w in M(C^perp)} 2^(wt(w)-1)",
        "statistics_ml": "Minimal structural zero cell in contingency tables / irredundant negative exclusion rule",
        "signal_control_timing": "Smallest forbidden transition pattern / illegal state word",
        "databases_systems_coding": "Prime database schema conflict / minimal hitting witness blocking phantom joins",
        "physics_applied_math": "Dual matroid cocircuit exclusion / polarized-Horn exact support boundary",
        "python_symbols": "minimal_forbidden_partials_nkots, linear_code_cocircuit_nkot_census, positive_vs_polarized_horn_closure, decompose_empirical_laws",
    },
    "L1c": {
        "plain_english": "Two related guarantees without global inversion: (1) on tables, tied ambiguous rows still share one exact target ('target certainty without source identifiability'); (2) on graphs, global min-cut lambda(G) lets sparse cycle decoding isolate <= (lambda-1)//2 edge faults without L2 smearing.",
        "formula": "Relational: |F| > 1 and |{t(w): w in F}| == 1 (0R_TARGET_AT_L1C);  Graph: 2*|supp(e)| < lambda(G)",
        "statistics_ml": "Non-identifiable latent stratification that still identifies prediction target / outlier-immune node recovery",
        "signal_control_timing": "Sparse sensor/link outage localization without polluting healthy neighbors",
        "databases_systems_coding": "Unique fault localization on cut-distance >= 3 networks + deterministic partial-key target lookup",
        "physics_applied_math": "Cographic cut-distance decoding of kirchhoff cycle holonomy s = C_fund y",
        "python_symbols": "PreparedScene.query_implicative, sparse_cographic_fault_decode, hodge_helmholtz_graph_solve",
    },
    "Generating_Medium": {
        "plain_english": "Checking whether several columns or transforms come from ONE shared instrument/source so you don't mistake correlated transformations for independent evidence.",
        "formula": "M -> {c_1, ..., c_k}; test transition commutation (h o T_X) ^ (T_B o h) == 0",
        "statistics_ml": "Clustered observations / common-method variance / hierarchical dependence auditing",
        "signal_control_timing": "Co-derived filter banks driven by a single hardware oscillator",
        "databases_systems_coding": "Materialized derived views sharing one base table lineage",
        "physics_applied_math": "Pullback observables along a common state manifold",
        "python_symbols": "audit_pipeline_chart_transport, reciprocal_surface_match, audit_scope_continuation",
    },
    "Schur_Split_and_Dynamic_Crossing": {
        "plain_english": "Factoring covariance chi-square orthogonally into visible vs hidden parts over exact rationals, PLUS resolving continuous dynamics that tie at equilibrium (K_2 vs K_8 sharing E=5/2 and crossing t*) or hide skew circulation J=(S-S^T)/2.",
        "formula": "B = C P^T (P C P^T)^-1, P r_ret = 0;  rate = d/dt log k(t) (-2 vs -8);  A = (J - Q/2) C^-1;  R_range = v_A - C_AA C_AA^+ v_A = 0",
        "statistics_ml": "Generalized least-squares orthogonal variance split / hidden-confounder chi-square / singular Gaussian conditioning",
        "signal_control_timing": "Kalman/Schur innovation decomposition / resolving transient pole-crossing aliases & rotational modes",
        "databases_systems_coding": "Exact Fraction projection eliminating floating-point roundoff and zero-Tikhonov singular solves",
        "physics_applied_math": "Onsager-Machlup static vs dynamical relaxation rate, Lorentz skew gyrator J, zero-jitter range compatibility",
        "python_symbols": "schur_covariance_split, stationary_lyapunov_mutual_availability, rank_one_order, audit_continuous_lag_and_chiral_jitter",
    },
    "Base_Shear_and_Blind_Tread": {
        "plain_english": "Integer-floor periodic histograms go blind along periods dividing b | m ('blind tread'), diagnosed without floating point via Q[z] polynomial GCD; shifting rate by b + m*h yields closed-form deconvolution without matrix inversion.",
        "formula": "gcd_{Q[z]}(P_{m,b}(z), z^m-1) = 1+z+...+z^{m/b-1} when b | m;  T_+(s)^-1 = (I+J)L / (2s), tr=1",
        "statistics_ml": "Poisson/periodic histogram aliasing detection + exact multi-rate deconvolution",
        "signal_control_timing": "Stroboscopic aliasing resolution via frequency-shifted sampling pass (b -> b + m*h)",
        "databases_systems_coding": "Float-free polynomial Euclidean GCD + closed-form O(m) inverse without matrix LU",
        "physics_applied_math": "Cyclotomic vanishing on unit circle, discrete Dirichlet Green's operator T(s), 142857 reciprocal kernel",
        "python_symbols": "audit_floor_quotient_blind_trichotomy_eq74, invert_base_shear_eq75, audit_cyclic_tomography_mask, base_shear_circulation_and_divisor_inverse, dirichlet_greens_carry_kernel, reciprocal_142857_deconvolve",
    },
    "Restriction_S1_to_S6_and_Guardrails": {
        "plain_english": "Row filtering preserves functional predictability (S1) monotonically while non-rectangular 2x2 survival holes break statistical independence (S4 Berkson collider bias); paired with non-commuting associator & 20-shuffle order falsifiers.",
        "formula": "S1 preserved on R' <= R;  S4 broken iff det(H|_{2x2}) != 0;  Tamari C_3=5 pentagon sum == 0",
        "statistics_ml": "Selection-bias / Berkson collider detection vs monotone deterministic sufficiency",
        "signal_control_timing": "Gated sample dropout bias audit + permutation-shuffle order-sensitivity falsifier",
        "databases_systems_coding": "WHERE-clause restriction invariant check + state-merge (S3) vs re-indexing (S5) discriminator",
        "physics_applied_math": "2x2 mask determinant obstruction + Tamari associahedron non-associative 5-cycle + domain counterexamples",
        "python_symbols": "PreparedScene.audit_restriction_monotonicity, conditional_count_audit_rows, audit_pipeline_chart_transport, chiral_associahedron_pentagon, permutation_null_falsifier, verify_six_domain_witnesses, run_gut13_mismeaning_translator",
    },
    "Timing_Jitter_vs_Drift": {
        "plain_english": "Which periods allow one origin to put every arrival within J of its appointment? Consecutive appointments are the default. A passing record can have nonzero mean drift and can cross a half period. Signed turn offsets use the first arrival as reference. A change of offset can include a return to zero.",
        "formula": "S_k = t_k - t_0 - (n_k - n_0)P.  Least J at P = (max S - min S)/2.  With freely varying errors, a positive period minimizes J exactly when both orders of extreme errors occur.  Turn offset = floor(S_k/P + 1/2).  Phi_m(d+e) = Phi_m(d) + R^d Phi_m(e).  floor(bx/m) - b*floor(x/m) = floor(b*(x%m)/m).",
        "statistics_ml": "Differenced MA(1) bounded measurement error vs deterministic trend slope & carry stratification",
        "signal_control_timing": "Cycle-to-cycle period jitter vs ppm clock skew, phase wander, & sequence-order swap",
        "databases_systems_coding": "Packet arrival jitter buffer vs monotonic timestamp drift & out-of-order log entries",
        "physics_applied_math": "Bounded noise vs secular drift, twisted shift multiplier R^d, & scale-floor commutator",
        "python_symbols": "clock_from_contacts, decompose_jitter_vs_drift_and_carry, analyze_timing_and_jitter_differentials, audit_continuous_lag_and_chiral_jitter",
    },
    "Scale_Floor_Commutator_and_Chiral_Ring": {
        "plain_english": "Measures exact discrepancy when scaling before vs after bucketing (floor(bx/m) - b*floor(x/m)), updates 8 parallel integer tick channels without dropping any of 255 nonzero slip patterns, and balances uneven causal batch loads from both ends via half-period mod-54 complements.",
        "formula": "floor(bx/m) - b*floor(x/m) = floor(b*(x%m)/m);  FOR->core<-AFT recycling not = 53 - (cost % 54) on (slot+3)%6",
        "statistics_ml": "Rounding-order carry bias + hierarchical two-ended stratified workload balancing",
        "signal_control_timing": "Scheduled integer ticks assuming persistent signed errors and a six-phase MIDI fractional slot accumulator",
        "databases_systems_coding": "Replay comparison needs both epoch IDs. A missing slot and an observed zero residue have separate status.",
        "physics_applied_math": "Floor-scale non-commutativity + Sylvester <7,10> Frobenius complement ring balancing",
        "python_symbols": "observe_8lane_integer_ticks, audit_continuous_lag_and_chiral_jitter, stabilize_delayed_feedback_not_flush",
    },
    "State_4096": {
        "plain_english": "12-bit (2^12 = 4096) phase space where linear [7,4,3] sections collapse uniquely (4096 -> 1 by Schur's Lemma), bit-selective 4 KB memory writes touch at most 1 bit per word, nibble triangles track carry 2-cocycles, and Turyn chiral gluing lifts [8,4,4] into Extended Golay [24,12,8].",
        "formula": "4096 = 2^12 = 16^3 = 256 x 16;  Golay(a,b,x) = (a^x, b^x, a^b^x) with d_min 4 -> 8",
        "statistics_ml": "12-bit finite lattice / exhaustive Galois closure space & canonical Duquenne-Guigues basis",
        "signal_control_timing": "3-error-correcting [24,12,8] frame protection + 1,771 explicit weight-4 tie seams",
        "databases_systems_coding": "Single 4,096-byte (4 KB) memory page bit-selective router (0x000..0xFF0)",
        "physics_applied_math": "MacWilliams identity K = (-8)^4 = 4096, nibble borrow 2-cocycle, & M_24 sextet lattice",
        "python_symbols": "Arena4096BitRouter, theorem_4096_I_linear_sections_and_schur_q_sec, macwilliams_844_ternary_coset_4096, nibble_borrow_4096_cocycle, affine_4096_sieve_and_crucis, duquenne_guigues_12bit_closure, turyn_triadic_golay_4096, golay24_encode, golay24_decode, run_4096_architecture_audit",
    },
    "Egyptian_Aha_and_Skm": {
        "plain_english": "Ancient Rhind/Horus 'heap' (aha) calculation: pick a denominator-free trial whole (lcm of fractional denominators), evaluate exact residual without premature division, scale to target, and represent remainders inline via odd Sylvester/Rhind 2/n unit sums + even Horus binary fractions with exact skm completion to unity.",
        "formula": "x_trial = lcm(dens);  aha = x_trial * (T / y_trial);  2/n = 1/(s*p*m) + 1/(s*q*m) (m=(p+q)/2);  v/16 + skm = 1",
        "statistics_ml": "Rational scale calibration without rounding drift + binary-dyadic vs greedy unit-weight decomposition",
        "signal_control_timing": "Denominator-free integer pre-scaling + binary doubling shifts + dyadic vernier quantization residual (ro)",
        "databases_systems_coding": "Exact Fraction equation parsing and LCM integerization with zero floating-point division errors",
        "physics_applied_math": "Egyptian fraction greedy Fibonacci-Sylvester descent & two-trial linear secant elimination",
        "python_symbols": "egyptian_unit_decompose, egyptian_aha_inline, egyptian_binary_doubling",
    },
    "Odd_Displacement_vs_Even_Placement": {
        "plain_english": "Natural structural directionalities (not arbitrary binary dualities): odd sizes/moduli flow irreversibly through non-zero boundary crossings (every cut c_h is odd, single exact center (m-1)/2 exists, [7,4,3] displacement, odd step (3x+1)/2), while even sizes/moduli stabilize in zero-mean balanced pairs (evens split 14 vs 56, Nonius verniers, [8,4,4] placement, even halving x/2).",
        "formula": "c_h(U) === |U| (mod 2);  (3x+1)//2 == x - ((~x)//2);  [7,4,3] <-> [8,4,4] <-> [9,5,3] <-> [10,6,4]",
        "statistics_ml": "Unbiased odd-median centering vs paired even strata & parity-sensitive feature projections",
        "signal_control_timing": "Odd displacement-first carry propagation vs even placement-first Hadamard/Nonius quadrature",
        "databases_systems_coding": "7-bit Fano defect triangulation vs byte-aligned 8-bit even-parity self-dual codeword frames",
        "physics_applied_math": "Z_2 parity chirality across PG(2,2) cuts, [1..10] layer parity alternation, & GF(8) alpha^2 locus",
        "python_symbols": "allway_fano_profile_8bit, compare_odd_displacement_vs_even_placement, encode_c9_horizon_word, h9_syndrome_4bit",
    },
    "Apposed_Remainders_and_Becoming_NOT": {
        "plain_english": "Putting forward and reversed divisions face-to-face ('apposed') so nothing vanishes silently: remainder r_left is 'what is left', while the grouped/eliminated multiple a - r_left = m*V is 'what is gone because it stepped into the complementary whole V_app or became NOT that state (Delta E = -Delta U, n't(Not(x)) - Not(n't(x)) == +2, D59 borrow)'.",
        "formula": "V + V_app = x,  r_left + r_app = m - 1;  Delta E = -Delta U;  nt(Not(x)) - Not(nt(x)) === 2 (mod 2^w)",
        "statistics_ml": "Complementary risk partition (unresolved U -> excluded E) + asymmetric set-difference attribution",
        "signal_control_timing": "Apparent-vs-complementary Nonius reading conservation & bidirectional stepping asymmetry (+2)",
        "databases_systems_coding": "Symmetric/asymmetric bitset drain X - W = (X & ~W) - (~X & W) & full 8-kind zero/negative status",
        "physics_applied_math": "Dithered quantizer Hermite apposition, slice-sum co-annihilation B(s) = s*2^(s-1), & 5 countercorrelary pairs",
        "python_symbols": "appose_remainders_and_not_transmutation, intersect_carry_intervals, universal_offset_block_10ops",
    },
    "Swiss_Multitool_and_Universal_Block": {
        "plain_english": "Treats all PRCT engines as 21 fold-out blades of one residuals-empowered multitool connected by the universal exact-rational PRCTCarrier bus and built over the universal offset array Phi_m(d)(h) = floor((d+h)/m), letting any domain invoke, chain, or auto-synthesize complementary blades without silos or forced binary symmetries.",
        "formula": "Phi_m(d)(h) = floor((d+h)/m);  sum_h Phi_m(d)(h) = d;  Phi_m(-d)(m-1-h) = -Phi_m(d)(h)",
        "statistics_ml": "Unified zero-silo workflow across discrete tables, continuous binning, multi-view joins, series, & causal meshes",
        "signal_control_timing": "10-operation division/carry/census/kernel-pair block + Helly-2 <=2-card interval certificates",
        "databases_systems_coding": "Modular 21-blade dispatcher (open_blade / chain / synthesize / PRCTCarrier) preserving all live residuals",
        "physics_applied_math": "Universal cocycle Phi_m(d) (H^1(Z, Z^m) = Z), Hermite exact apposition, & multiplicative-order TV",
        "python_symbols": "PRCTSwissMultitool, PRCTCarrier, PRCT_MULTITOOL_ASPECTS, universal_offset_block_10ops, jp_total_variation_jitter",
    },
    "Projective_Mobius_and_Thiele_Aha": {
        "plain_english": "Lifting Egyptian false-position beyond proportional lines: three trial points invert arbitrary bilinear/homographic ratios y=(ax+b)/(cx+d) in 1 cross-ratio step while uncovering hidden poles & saturation asymptotes; N points build a pivoted Thiele continued fraction P(x)/Q(x); homogeneous power scaling solves degree-d energy/area equations via integer LCM trials without floats.",
        "formula": "[y0,y1; y2,T] = [x0,x1; x2,x];  R(x) = a0 + (x-x0)/(a1 + ...);  sum w_j (c_j x)^d = T",
        "statistics_ml": "Non-linear inverse calibration, rational Padé/Thiele extrapolation & saturation detection",
        "signal_control_timing": "1-step homographic gain/compression inversion & pole-zero frequency localization",
        "databases_systems_coding": "Float-free rational P^1(Q) arithmetic avoiding division-by-zero traps at infinity",
        "physics_applied_math": "PGL_2(Q) projective cross-ratio invariance & Berlin Papyrus degree-d heap homogeneity",
        "python_symbols": "projective_mobius_aha, thiele_rational_aha, homogeneous_power_aha",
    },
    "Multilinear_Cube_and_2Jet_Curvature": {
        "plain_english": "Refusing to approximate composed systems by additive first derivatives: decomposing k-factor updates into all 2^k - 1 linear + bilinear + ... + top k-linear interactions (matching the 7 nonzero [7,4,3] Fano directions at k=3), polarized Boolean cubes Xi_S, curved-chart 2-jet acceleration a = J^-1(b - K[v,v]), coupled readers, and ordered two-plane curl A - A^T.",
        "formula": "prod(A_i + dA_i) - prod A_i = sum_{M!=0} T_M;  Xi_S = sum (-1)^|S\\T| F(T);  A-A^T = b[U2,U1]",
        "statistics_ml": "Full multi-way ANOVA/interaction tensor Xi_S & confounding curvature without linear truncation",
        "signal_control_timing": "Exact 2-jet quadratic connection removal & bilinear cross-coupling in cascaded filters",
        "databases_systems_coding": "Boolean-cube Mobius transform & pipe-edge cancellation ratio across dependent stages",
        "physics_applied_math": "Curved coordinate Christoffel 2-jet inversion, EM9a contact, & ordered lensing curl",
        "python_symbols": "noncommutative_operator_cube, multilinear_boolean_cube_polarization, invert_2jet_curved_chart_and_contacts",
    },
    "NonAbelian_Holonomy_and_Cayley_SO3": {
        "plain_english": "Measuring curvature around graph loops when transforms do not commute (3D rotations SO(3,Q) via float-free rational Cayley vectors u, affine maps Aff(1,Q), or matrices GL_k(Q)): abelianized sums around a closed loop vanish identically while true non-abelian holonomy H_c = g_v^-1 T_c g_u stays non-identity, allowing spanning-tree chord replacement to isolate single faults.",
        "formula": "R(u) = (I+[u]_x)(I-[u]_x)^-1 in SO(3,Q);  H_c = g_v^-1 T_c g_u;  sum u_e = 0 while [Rx,Ry] != I",
        "statistics_ml": "Non-commutative group transport & detecting gauge curvature invisible to additive summaries",
        "signal_control_timing": "Float-free exact rational 3D attitude synchronization & non-abelian sensor loop calibration",
        "databases_systems_coding": "Rooted spanning-tree gauge fixing + alternate-forest path replacement for exact fault recovery",
        "physics_applied_math": "Discrete non-abelian Wilson loops, Rodrigues/Cayley rational rotation, & SU(2)/SO(3) commutator",
        "python_symbols": "cayley_so3_rational, cayley_so3_inverse_gibbs, affine_1d_matrix_q, nonabelian_graph_holonomy",
    },
    "Unfrozen_Modulus_Tropical_and_Fixpoint": {
        "plain_english": "Leaving fixed m=7, linear symmetry, classical (+,*), and DAG assumptions behind: scanning the whole b^m-1 cyclotomic family (with Zsigmondy m=6 reabsorption), 3:8 strict non-symmetry & AOE, piecewise-linear tropical (min,+) tie-alias creases, composed ambiguity birth B_{R o p}, Church-Rosser cyclic fixpoint convergence, and weightless [8,4,4] relational learning.",
        "formula": "b^m - 1 = prod_{d|m} Phi_d(b);  P_trop = min_i(c_i + i*x);  B_{R o p}(E) = E_R(B_p) U ...",
        "statistics_ml": "Schedule-confluent constraint fixpoints, tropical tie creases, & weightless count-table learning",
        "signal_control_timing": "Unfrozen modulus ring subcycles, non-symmetric 3:8 lag resolution, & online [8,4,4] byte prediction",
        "databases_systems_coding": "Cyclic multi-constraint arc propagation & inspectable bounded integer attainment tables",
        "physics_applied_math": "Cyclotomic sub-cycle folding, tropical algebra semirings, & non-Hermitian AOE equipoise",
        "python_symbols": "trace_unfrozen_modulus_family, audit_strict_nonsymmetry_and_aoe, tropical_minplus_crease_roots, propagate_nonlinear_fixpoint, audit_composed_ambiguity_birth, RelationalEpochLearner",
    },
    "Visual_Spatial_QEC_and_Base_as_H": {
        "plain_english": "Never exclude the scene: positional radix/base representation is literally a sectioned check epimorphism H in a tophat (carry 2-cocycle kappa_b + rank-free H_inf on Z), and ten binocular/multi-pointal visual-spatial error-correction operators (Disparity, Convergence, Stereopsis, Parallax, Accommodation, Occlusion, Perspective, Saccade, Divergence, Diplopia) infer in-out, out-in, and multi-pointally across both 3D camera scenes (d_min=3 single-eye fault repair, occlusion rescue, diplopia ghost removal) and multi-base Collatz dynamics.",
        "formula": "H_b(d;x)=x-sum d_j b^j-q_L b^L=0;  s_ijk=(B_k-B_j)u_i-(B_k-B_i)u_j+(B_j-B_i)u_k=0;  c_ab=lambda_a c_a+lambda_b c_b",
        "statistics_ml": "Multi-view correspondence disambiguation (diplopia U->0), missing-view occlusion rescue, & sparse sensor fault repair",
        "signal_control_timing": "Exact rational pinhole epipolar check matrix H_spatial (d_min=K-1), parallax ratio, & discrete saccade refixation",
        "databases_systems_coding": "Radix-as-check-matrix H_b (b=2,3,6) + infinite two's-complement H_inf carry syndrome delta_ADD(x,y)=H_inf(C(x,y))",
        "physics_applied_math": "Projective stereopsis triangulation, barycentric cut focus c_ab, dial J_w=[Delta/mu, u/W), & adj(A_r) out-in inverse",
        "python_symbols": "VISUAL_SPATIAL_QEC_OPERATORS, base_as_h_in_tophat, visual_spatial_qec_scene, collatz_visual_spatial_scene",
    },
    "Jacobi_Bond_Flux_Sexton_and_Sturm_Timing": {
        "plain_english": "Reading any symmetric spectral measure through ONE zero-diagonal Jacobi chain without losing a sign or tail: bond fluxes f_k = a*p_k(a)*p_{k-1}(a)/h_{k-1} sum to the alternating Hankel quadratic form q_n, add pairwise to site populations a^2 P_k(a)^2, sum reciprocally to the Stieltjes log-derivative via the exact Wronskian, and split the total count K of atoms above probe a at every order n into K = z_n (forward flips) + g_n (site bit) + t_n (tail capacity).",
        "formula": "f_k + f_{k+1} = a^2 P_k(a)^2;  sum_{k<=n} 1/f_k = Q_n/(a P_n);  K = z_n + g_n + t_n;  sum b_k = h_0",
        "statistics_ml": "Orthogonal-polynomial spectral quadrature, Gauss-vs-unit node weight gap, & tail-mass accounting",
        "signal_control_timing": "Sturm pace-order bracketing of waveform transitions & size-one Toeplitz first-negative order k* (k*-K odd)",
        "databases_systems_coding": "Exact square-root-free Fraction monic polynomial recurrence & U62/C3C.7 lift-defect character twist",
        "physics_applied_math": "Christoffel-Darboux kernel K_n(a,-a), Weyl m-function, & quadratic class-number formula z = (1-chi(2))h(-p)/2",
        "python_symbols": "moments_to_jacobi_chain, jacobi_bond_flux_sexton, u62_lift_defect_and_class_number",
    },
    "Seked_Rwy_Reciprocity_and_Tetracode_423": {
        "plain_english": "Reading ONE integer or orbit simultaneously across an even modulus W, an odd modulus M, and their differential null modulus mu = W - M (generalizing Egyptian Seked 1/7 and Rwy 2/3 reciprocity 3 r_7 - 7 r_3 + 4n = 21(q_3 - q_7) and Einstein/Bondi velocity chords), paired with the universal Base-b fair-game law (1+(b-1)(b+1))/b^2 = 1, exact B-run cyclic matrix inversion, and the ternary [4,2,3] perfect Hamming tetracode over F_3.",
        "formula": "M r_W - W r_M + mu C = MW(q_M - q_W);  beta_+ = (t_7+t_3)/(1+t_7 t_3) = 17/23;  H_3 = [[1,0,1,1],[0,1,1,2]] mod 3",
        "statistics_ml": "Multi-modulus simultaneous quotient/remainder accounting & all-modulus interval vs saturated CRT-marginal guard",
        "signal_control_timing": "Universal displaced quotient breakpoint Q_m(z,a)-Q_m(z,a+1)=[z==a mod m] & Base-b first-power balance",
        "databases_systems_coding": "Ternary [4,2,3] PG(1,3) 9-syndrome perfect 1-trit erasure recovery & cyclic bidiagonal valley solver",
        "physics_applied_math": "Relativistic velocity composition, Bondi k-calculus, mod-24 [8,4,4] prime syndrome conservation & Prime One-Null Aperture",
        "python_symbols": "seked_rwy_three_modulus_reciprocity, ternary_tetracode_423_decompose, base_b_fair_game_and_run_matrix, mod24_fano_prime_and_one_null_audit",
    },
    "M_Reachability_10Class_and_172_H_Extension": {
        "plain_english": "Beyond a single fixed [7,4,3] matrix: the cyclic adjacent-XOR map M splits the 64 even-weight words into S oplus Q and 10 reachability classes whose 7 mixed S<->Q bijections form an exact 42-pair / 210-triangle PRCT cocycle with zero XOR marginals; all 8 punctures of [8,4,4] obey syn7(puncture(w,p)) = moment ^ (p if parity else 0); and intersecting all 30 Fano H-systems generates exactly 172 co-alias kernels plus 64 odd-weight common-mode discriminators.",
        "formula": "im(M) = S (+) Q (64 = 1+7+7+7*7);  syn7(punc(w,p)) = mom(w) ^ (p*par(w));  |Closure(30 Fano)| = 172",
        "statistics_ml": "Complete order-free reader-intersection lattice (172 states, max depth 2) & overlapping 7-window real-H projection",
        "signal_control_timing": "All-7-pin V18 pressure return p = 7z - (sum z)1 across overlapping spectral windows without event deletion",
        "databases_systems_coding": "Exhaustive 30-Fano co-alias DAG (5,160 transitions) & 64 linear discriminators killing {0000000, 1111111}",
        "physics_applied_math": "Cyclic difference-group orbits, exact rational Q = H^T(HH^T)^-1 H & P = I - Q split, & non-shape information DAG",
        "python_symbols": "m_reachability_10class_pairing_cocycle, hamming8_all_punctures_audit, fano_30_extension_closure_172_and_64, overlapping_real_h_window_calibration",
    },
    "NOT_NOT_Double_Annihilator_Calibration": {
        "plain_english": "Maintaining a calibration without direct isolated measurement: the first NOT maps permitted changes ker(A) to every indirect test row(A) = (ker A)^perp unchanged by them; the second NOT returns row(A)^perp = ker(A). On physical unit changes ell' = ell - D^T t, dimensionless invariants ker(D) and unit-rechart directions im(D^T) are exact double annihilators; arithmetically, the period-6 factors (b-1, b+1, b^2+b+1, b^2-b+1) map integrally via B_7 into ker(H) mod 2.",
        "formula": "(ker A)^perp = row(A),  row(A)^perp = ker(A);  (im D^T)^perp = ker(D);  A+B+D=C, BD-AC=2, im(B_7) mod 2 = ker(H)",
        "statistics_ml": "Identifiability subspace ker(A) vs complete invariant-test annihilator row(A) without overclaiming isolated constants",
        "signal_control_timing": "Buckingham Pi dimensionless calibration groups & 1-parameter EM calibration fiber (alpha, mu0, eps0, Z0)",
        "databases_systems_coding": "Integral left-invertible B_7: Z^4 -> Z^7 generating the 16 binary [7,4,3] codewords from period-6 exponents",
        "physics_applied_math": "Double-polar duality on finite-dimensional spaces & projective period-6 cyclotomic wall b^6 - 1 = (AC)(BD)",
        "python_symbols": "calibration_not_not_and_period_six_bridge",
    },
    "Cyclotomic_Shunts_and_Blind_Mode_Sieve": {
        "plain_english": "Dividing the cyclotomic pole (X-1) out of Phi_d(X): the normalized shunt N_d(X) = (Phi_d(X) - Phi_d(1))/(X - 1) is ALWAYS an integer polynomial (with unique fixed point N_6(X) = X, S_6(10) = 24 = 4!, P_6(10) = 120 = 5!, P_6(b)+1 = (b+1)^2), whereas the raw shunt R_d(X) = (Phi_d(X) - 1)/(X - 1) tears by (Phi_d(1) - 1)/(X - 1) at d=1 and prime powers d=p^a. Dually, any length-m periodic kernel q is uniquely invertible iff no Phi_d(z) (d|m) divides P_q(z).",
        "formula": "N_d(X) = (Phi_d(X)-Phi_d(1))/(X-1) in Z[X];  R_d - N_d = (Phi_d(1)-1)/(X-1);  Phi_d(z) | P_q(z) <=> blind order d",
        "statistics_ml": "Exact polynomial-divisibility invertibility test for cyclic filters & divisor-indexed residual channels",
        "signal_control_timing": "Edition-21 cyclic blind-mode signature screening across m in {6,7,8,10,12} without FFT roundoff",
        "databases_systems_coding": "Raw-integrality mask I(m) = {d|m : omega(d) >= 2} separating integer-polynomial shunts from torn prime-power shunts",
        "physics_applied_math": "Cyclotomic divided differences, Brocard-Ramanujan equivalence P_6(b) = n! <=> n!+1 = (b+1)^2, & circulant kernels",
        "python_symbols": "cyclotomic_shunts_and_blind_modes",
    },
    "Type_Free_Bilinear_Hardware_Calibration": {
        "plain_english": "Probing an undocumented hardware coprocessor or black-box bilinear operator without assuming bitfield names, lane widths, or float layouts: inject unit impulse pairs (i, j), record raw output addresses and bit patterns, extract type-free (Eq, Im, Miss, fan) signatures, collapse duplicate labels, and let strict image containment Im(A) subsetneq Im(B) reveal hidden control bits automatically.",
        "formula": "Eq(Q) = {(x,x'): Q(x)=Q(x')};  Im(Q) = Q(X);  Miss(Q) = Y \\ Im(Q);  Im(A) subsetneq Im(B) => strict refinement",
        "statistics_ml": "Label-free behavioral clustering of black-box bilinear maps & automatic feature-bit discovery",
        "signal_control_timing": "Unit-impulse matrix/vector mode disambiguation across 1/2/4-byte lane widths without manual priors",
        "databases_systems_coding": "Raw-bit silicon/ISA verification (AMX bit-42 discovery methodology) preventing manual-name cleaves",
        "physics_applied_math": "Type-free set-theoretic morphism profiling prior to declaring group, ring, or metric structure",
        "python_symbols": "type_free_bilinear_trace_calibration",
    },
    "Reciprocal_ANDNOT_Twill_and_EM18_Boundary": {
        "plain_english": "In real classification ontologies (such as the 1,447-node SOC) and coupled physical boundaries, scenes carve each other by mutual exclusion (reciprocal ANDNOT 2-cycles A\\B <-> B\\A forming a 4-sector Boolean twill). Static Schur projections can tie distinct interiors (EM18i: K_2 vs K_8 both give K_eff = 5/2 while dynamic variance Theta/2 vs Theta/8 separates them), and higher-arity exclusions emerge irreducibly (EM18j: all 2-way Schur complements +9/25 > 0, yet the 3-way Schur complement is -7/25 < 0).",
        "formula": "Twill(A,B) = (A\\B, B\\A, A&B=0, ~(A|B));  EM18i: K_eff=5/2;  EM18j: S_2=+9/25 > 0, S_3=-7/25 < 0",
        "statistics_ml": "Irreducible 3-way interaction obstructions (nKots) & separating statically tied graphical models dynamically",
        "signal_control_timing": "With unit mobility, couplings 1 and 2 give memory kernels exp(-2t) and 4 exp(-8t). Both integrate to 1/2. The lag example uses 1 and 4, with a different integral at 8.",
        "databases_systems_coding": "Ontology Excludes-graph 2-cycle/3-cycle twill extraction & non-factorizable view-join auditing",
        "physics_applied_math": "Positive-pair / negative-triple Schur complement phase transition & static-vs-dynamic boundary duality",
        "python_symbols": "reciprocal_andnot_twill_and_boundary_schur",
    },
    "Moving_Pin_Five_Family_and_Ten_Falsifiers": {
        "plain_english": "Changing reference pin p -> q shifts relative coordinates d_(i|q) = d_(i|p) - d_(q|p) while conserving v_i = v_q + d_(i|q); across epochs t_0 -> t_1, pairwise deltas drift by beta_j - beta_i; in moving frames y = C_t x, the covariant derivative D_t y = y_dot - (C_dot C^-1) y preserves energy. Every defect falls cleanly into the 5-family mutual-residual partition (Biases, Canaries, Pitfalls, Cleaves, Shunts) audited against PRCT's 10 constructive falsifiers.",
        "formula": "d_(i|q) = d_(i|p) - d_(q|p);  D_t y = y_dot - (C_dot C^-1)y;  r = b(a(r)) - delta_raw(r);  X_i = Whole \\ U_{j!=i} X_j",
        "statistics_ml": "Gauge-invariant re-anchoring, epoch-drift attribution, & reversible model-compression ('crystal anneal') checks",
        "signal_control_timing": "Moving-frame covariant velocity, lossless raw cleave return, & 10-point constructive falsification suite",
        "databases_systems_coding": "5-bit orthogonal defect taxonomy (s_frame, r_raw, f_zero, g_gate, d_ret) preventing silent role promotion",
        "physics_applied_math": "Connection form Omega_t = C_dot C^-1, gauge transport, & falsifier-first mathematical verification",
        "python_symbols": "moving_pin_covariant_five_family_and_falsifiers",
    },
    "Spectral_Sturm_Pade_Thiele_Bridge": {
        "plain_english": "Unifies four blades (series, flux, aha, calibrate) on any rational residual vector: forming the empirical symmetric spectral measure of residual magnitudes gives a finite Jacobi chain terminating at order 2M, whose reciprocal bond-flux Stieltjes function L(a) = q_{2M}^{(2)}(a)/(a p_{2M}(a)) equals the pivoted Thiele continued fraction on 2M+1 squared probes u = a^2 and recovers the exact squared spectral magnitudes {x_1^2, ..., x_M^2} as rational Thiele poles while pairing with the cyclotomic blind-mode sieve.",
        "formula": "L(u) = sum_{j=1}^M w_j/(u - x_j^2) = q_{2M}^{(2)}(sqrt(u))/(sqrt(u) p_{2M}(sqrt(u))) == Thiele_CF(u);  poles(Thiele) = {x_j^2}",
        "statistics_ml": "Exact rational spectral-density pole extraction & empirical residual-spectrum cross-verification without floats",
        "signal_control_timing": "Simultaneous continuous Sturm/Padé pole recovery and discrete periodic cyclotomic blind-mode screening",
        "databases_systems_coding": "Float-free cross-blade consistency certificate linking moments_to_jacobi_chain, thiele_rational_aha, & blind-mode sieve",
        "physics_applied_math": "Finite-measure Stieltjes-Jacobi-Padé isomorphism & Sturm 3-count timing K = z_n + g_n + t_n on empirical spectra",
        "python_symbols": "spectral_sturm_pade_thiele_bridge, jacobi_bond_flux_sexton, thiele_rational_aha, cyclotomic_shunts_and_blind_modes",
    },
    "Seked_Carry_Coboundary_and_CRT72_Code": {
        "plain_english": "Two cross-blade exact arithmetic theorems unifying Seked/Rwy reciprocity, Base-as-H carry cocycles, binary [7,4,3], and ternary [4,2,3]: (1) taking the additive coboundary delta f(x,y) = f(x+y) - f(x) - f(y) cancels the linear term mu*C identically so (M*delta r_W - W*delta r_M)/(MW) == kappa_M(x,y) - kappa_W(x,y) in {-1, 0, +1} computes relative carries from remainders alone; (2) because gcd(8,9)=1, combining [7,4,3] and [4,2,3] yields a 72-syndrome mixed-radix perfect product code (10,368 states = 144 codewords x 72 CRT cosets) correcting a simultaneous binary bit flip AND ternary trit flip via one scalar s_72 = (9*s_2 + 64*s_3) mod 72.",
        "formula": "(M*delta r_W - W*delta r_M)/(M*W) = kappa_M - kappa_W in {-1,0,+1};  s_72 = (9 s_2 + 64 s_3) mod 72;  10368 = 144 * 72",
        "statistics_ml": "Exact remainder-only multi-radix carry inference & joint binary-ternary discrete syndrome factorization",
        "signal_control_timing": "Simultaneous dual-plane (binary + ternary) 1-error algebraic decoding in one mod-72 integer syndrome",
        "databases_systems_coding": "Mixed-radix product ECC over F_2^7 x F_3^4 with 72/72 zero-slack coset bijection (1+7+8+56 = 72)",
        "physics_applied_math": "2-cocycle coboundary annihilation of linear gauge terms + CRT(8,9) direct-product perfect code",
        "python_symbols": "seked_carry_coboundary_and_crt72_code, seked_rwy_three_modulus_reciprocity, ternary_tetracode_423_decompose, base_as_h_in_tophat",
    },
    "PRCTCarrier_Zero_Silo_Synthesis": {
        "plain_english": "Dissolves blade silos by threading one universal exact-rational PRCTCarrier residual bus (scalars, integers, residuals, bytes_trace, edges, edge_bounds, table_rows, timing_dict, ambiguities, lineage) through all 21 Swiss-Multitool blades; PRCTSwissMultitool.synthesize() auto-orchestrates orthogonal blades on any payload and certifies cross-blade consistency (including live w5 clock-bias metric-attainment guards inside Hodge-Helmholtz).",
        "formula": "Carrier_{k+1} = Absorb(Blade_k(Carrier_k));  synthesize(x) -> (archetype, blades, steps, carrier_summary, certificates)",
        "statistics_ml": "Automated multi-view diagnostic pipeline forwarding live residuals across tabular, spectral, & causal engines",
        "signal_control_timing": "End-to-end residual bus linking graph curl, timing jitter, Sturm flux, & cyclotomic blind-mode sieves",
        "databases_systems_coding": "Typed dataclass residual bus + zero-silo multi-blade orchestrator (`swiss --synthesize <payload>`)",
        "physics_applied_math": "Unified gauge-invariant residual transport distinguishing Kirchhoff cycle closure (curl=0) from metric attainment (w5)",
        "python_symbols": "PRCTCarrier, PRCTSwissMultitool.synthesize, PRCTSwissMultitool.chain, hodge_helmholtz_graph_solve",
    },
    "NOT_nt_Galois_Self_Closure_and_Whole_Unfolding": {
        "plain_english": "The larger self-generating form of PRCT revealed completely from its own NOTs and n'ts: one antitone Galois adjunction (n't, NOT) generates ALL Rest invariants via closure (NOT(n't(NOT))=NOT across Q^n conservation ker(A), the F_2^7 30->172 Fano Moore lattice + 64 discriminators, relational precipitation Delta E = -Delta U, and cyclotomic blind-mode ideals), while its nonzero non-dual commutator ([n't, NOT] = +2, carry coboundary kappa_M - kappa_W, odd ~x carry-flip -2) generates ALL Motion and dimensional lifts. PRCTWhole / reveal_from_nots_and_nts unfolds any raw payload iteratively from its live n't queue — WITH inline curvature bias excised first and Galois/Hamming framed strictly as scene-local shadows of an unbounded relation unto itself.",
        "formula": "NOT(n't(NOT(K))) = NOT(K) [Rest];  n't(NOT(x)) - NOT(n't(x)) === +2 [Motion];  Unfold(X) -> Fixpoint(Rest, Motion)",
        "statistics_ml": "Fixpoint self-diagnosis separating identifiable invariants (Rest) from unidentifiable fibers + exact required probes (Motion)",
        "signal_control_timing": "Self-driven residual unfolding that automatically detects blind modes, poles, curl, & w5 bounds without preset scripts",
        "databases_systems_coding": "Moore closure lattice + Duquenne-Guigues nKots + self-unfolding whole CLI (`reveal <payload>`)",
        "physics_applied_math": "Unification of Rest (Galois annihilator closure) and Motion (non-commuting holonomy/carry commutator) in one algebra",
        "python_symbols": "not_nt_galois_self_closure_audit, PRCTWhole, reveal_from_nots_and_nts, PRCTSwissMultitool.reveal",
    },
    "Direct_Contact_vs_Indirect_Locality_and_Non_Curvature": {
        "plain_english": "Curvature bias must NOT be inline or indirect graph/staircase contacts masquerade as implied localities: flat Delta-Cancellation Gamma_m(u,v,h) = kappa_m(v,h) - kappa_m(v,sigma_u(h)) (sum == 0) cancels floor-step jumps without curvature; factor-port incidence (source -> relation factor -> target) purifies raw dyadic loops to 0 composable indirect chains; M - D = 2P separates contact sums from graph incidence; 4-corner P_mu reads direct operand contacts; 42 -> 49 diagonal contacts close 17 -> 16 equipoise Sigma = L + 1 - [L=0 & Delta=0]; and posrem_W(z) keeps 999999 -> 999999 without erasing VOID.",
        "formula": "Gamma_m(u,v,h) = kappa_m(v,h) - kappa_m(v,sigma_u(h)), sum Gamma = 0;  M - D = 2P;  Sigma = L + 1 - [L=0 & Delta=0]",
        "statistics_ml": "Distinguishing genuine direct causal/factor contacts from spurious marginal or provenance-selection indirect loops",
        "signal_control_timing": "Excising artificial floor-staircase curvature & separating graph incidence D=I-P from convolution sum M=I+P",
        "databases_systems_coding": "Multi-port factor-incidence verification preventing shared-provenance indirect edges from posing as executable chains",
        "physics_applied_math": "Non-curvature flat cyclic phase difference + 4-corner bilinear mixed response P_mu + positive end-around section posrem_W",
        "python_symbols": "purify_direct_contacts_and_non_curvature",
    },
    "Purified_Galois_Horizon_Decimation_and_Minus_Zero": {
        "plain_english": "Purifies raw Galois closure (J -> J'' and GF(8) Frobenius <2>) by restoring everything naive closure discards: (1) cross-coset horizon bit decimation i -> d*i mod 7 (d in C_3={3,5,6}, uniquely 10 mod 7 = 3 among wall primes {3,7,11,13,37}) crossing between conjugate [7,4,3] codes x^3+x+1 and x^3+x^2+1 (intersecting ONLY at +0=0x00 and -0=0x7F) plus diamorph horizon hinge deletion ^ contraction == q * 0x7F; (2) distinct signed zero +0 (0) != -0 (2^n - 1) under cyclic Kogge-Stone end-around carry rx_eac_n (x + ~x == -0); (3) Russell's Rainbow (G9) keeping reader graphs distinct when local distinction faces match + parity-mirage guard (G8); and (4) framing Galois-like & Hamming-like structures strictly as scene-local shadows of an unbounded relation unto itself.",
        "formula": "C_1={1,2,4} <-> C_3={3,5,6} (10===3 mod 7);  del ^ con = q*0x7F;  rx_eac_n(x, ~x, n) = 2^n - 1 = -0 != +0",
        "statistics_ml": "Separating local distinction faces from full reader graphs (Russell's Rainbow G9) & stopping positive-closure hallucinations",
        "signal_control_timing": "Cross-coset bit-stride decimation (period 3 -> 6) + ones'-complement end-around carry keeping +0 and -0 distinct",
        "databases_systems_coding": "Typed zero/empty/-0 separation + unbounded colimit scope guard (10-bit syn13 -> 4096 ambient escape)",
        "physics_applied_math": "Conjugate [7,4,3] code crossing, horizon bit q preservation, & unbounded self-distinguishing relation vs finite shadows",
        "python_symbols": "purify_galois_closure_with_horizon_decimation, rx_eac_n, diamorph_horizon_hinge",
    },
    "Nine_Harmonic_Perspective_Laws": {
        "plain_english": "Nine exact Z/Q shared-human-perspective geometric laws (each verified with a non-vacuous failing twin): (1) overlapping local views & 3-way gluing + orientation loop flip; (2) flat-view stretch tensor M = g^-1 J^T J proving shape+size <=> M=I (already flat); (3) three complementary flat views of S^2(Q); (4) seam-edge shortcut (-P/2, P/2] vs hidden full turns H(u)=6u^5-15u^4+10u^3; (5) corner-gap balance sum(1-sigma_v)=V-E+F & face/corner swap; (6) 2-sightline crossing & 3-landmark blind ring det=0; (7) shifting weighted-middle anchor drift & (2N-2-2d)-D unresolved weight-history kernel; (8) zooming-out boundary-drawing majority reversal (2-1 vs 1-2 on 4/9); and (9) spanning-tree chord route agreement keeping complete typed discrepancy vectors.",
        "formula": "tau_{cb} o tau_{ba} = tau_{ca};  M = g^-1 J^T J;  H(u)=6u^5-15u^4+10u^3;  sum(1-sigma_v)=V-E+F;  dim ker = 2N-2-2d",
        "statistics_ml": "Zone re-aggregation reversal (MAUP / Simpson-style grouping flips) & unresolved moving-weight mixture kernels",
        "signal_control_timing": "Wrap-around seam unwrapping vs hidden integer turns invisible to sampled positions, speeds, & accelerations",
        "databases_systems_coding": "Spanning-forest route-agreement checking across typed view graphs retaining full discrepancy vectors",
        "physics_applied_math": "Exact rational chart gluing, stretch tensors, S^2 views, corner curvature defects, blind rings, & moving barycenters",
        "python_symbols": "verify_nine_harmonic_perspective_laws",
    },
    "Dynamic_Horizon_Binary_Carry_and_Modular_Null_Lift": {
        "plain_english": "Exact Z/Q dynamical & modular-lift laws from cross-pollination audits: (1) static 8-seat / 28-contact / 56-section / 105-matching modular null-to-output lift (index-2 saturation, lifting mod-2 null <11111111> through all 35 4+4 partitions); (2) dynamic signed-zero (+0 vs -0) binary-weight drain swap on 3x+1 blocks (odd-run a' vs even-run e drain, with 3x+q failing twins); (3) bound-free 1-step s_2(3m)-s_2(m) <= iso_1(m) & 2-step s_2(9m)-s_2(m) <= iso_1 + 2*runs_2 + 3*runs_3 carry bounds; (4) recursive 3^{A_r} carry decimation + bijective integral null lift & coupled (2^{S_r}, 3^{K_r}) carry-coboundary tower; and (5) Safeguard #17 (no forced midpoint symmetrization: c(q-c)/4=0 iff c in {0,q}), Mersenne-63 anti-cleaving, & 100% 1-block +-2 carry flip.",
        "formula": "s_2(3m)-s_2(m) <= iso_1(m);  s_2(3^a o)=s_2(o')+a' (+0) vs s_2(3^a|o|)=s_2(|o'|)+e (-0);  beta(<11111111>)=[(Ra)/2]",
        "statistics_ml": "Preventing forced midpoint centering bias & detecting coupled scale-core non-separability via failing twins",
        "signal_control_timing": "100% deterministic 1-block parity flip on minimal +-2 core perturbation & dynamic carry-horizon tracking",
        "databases_systems_coding": "Exact bit-weight bounds on binary multiplication by 3 & 9 + modular null-to-output recovery",
        "physics_applied_math": "Bockstein/Smith index-2 connecting lifts, recursive 3-adic decimation, & signed-zero infinite binary horizons",
        "python_symbols": "verify_modular_null_to_output_lift, audit_dynamic_horizon_binary_carry_and_coupled_tower",
    },
}


PRCT_DOMAIN_PROFILES: dict[str, dict[str, Any]] = {
    "plain": {
        "title": "Plain English",
        "summary": "Everyday domain-neutral engineering language",
        "balance_labels": {
            "estimate": "estimate",
            "offset": "offset",
            "remainder": "remainder",
            "whole": "whole",
        },
        "status_labels": {
            "CLOSED": "Exact / Verified",
            "REPAIRABLE": "Auto-Repairable Fault",
            "DISPLACEABLE": "Incomplete Single View (Resolve via Cross-Check)",
            "INCOMPATIBLE": "Blocked / Contradiction",
        },
        "verdict_labels": {
            "DISSUADE_ADDED_TOPOGRAPHY": "Simpler exact fit suffices — extra complexity unnecessary",
            "MINIMAL_SURVIVING_RESIDUAL_ONLY": "Genuine irreducible obstruction — keep minimal residual only",
            "Anti-Topography Gate": "Complexity Necessity Check",
        },
    },
    "ml": {
        "title": "ML Weights & Silicon",
        "summary": "Quantization, BF16 packing, SECDED ECC, and safetensors checkpoints",
        "balance_labels": {
            "estimate": "packed_weights",
            "offset": "parity_tier_tag",
            "remainder": "quant_ecc_residual",
            "whole": "exact_weight_state",
        },
        "status_labels": {
            "CLOSED": "Bit-Exact Verified",
            "REPAIRABLE": "Single-Bit / Single-Tier Healable",
            "DISPLACEABLE": "Multi-Tier / Alternate Check Required",
            "INCOMPATIBLE": "Uncorrectable Corruption / Range Overflow",
        },
        "verdict_labels": {
            "DISSUADE_ADDED_TOPOGRAPHY": "Ordered representation already exact — drop extra smoothing/regularization",
            "MINIMAL_SURVIVING_RESIDUAL_ONLY": "Non-trivial residual survives — isolate minimal correction bits only",
            "Anti-Topography Gate": "Model Complexity Gate",
        },
    },
    "data": {
        "title": "Data, Schemas & Causal Inference",
        "summary": "Relational tables, ETL joins, functional dependencies, and confounder adjustment",
        "balance_labels": {
            "estimate": "observed_aggregate",
            "offset": "stratum_join_shift",
            "remainder": "unexplained_residual",
            "whole": "full_population",
        },
        "status_labels": {
            "CLOSED": "Schema / Rule Consistent",
            "REPAIRABLE": "Phantom Joins / Collisions Repairable",
            "DISPLACEABLE": "Confounded / Ambiguous Slice (Add Column or Stratify)",
            "INCOMPATIBLE": "Rule Break / Causal Reversal / Conflict",
        },
        "verdict_labels": {
            "DISSUADE_ADDED_TOPOGRAPHY": "Observed exclusions already fix dependencies — drop ungrounded inference rules",
            "MINIMAL_SURVIVING_RESIDUAL_ONLY": "Irreducible dependency / confounder gap — retain explicit witness only",
            "Anti-Topography Gate": "Schema Parsimony Audit",
        },
    },
    "signal": {
        "title": "Signals, Control & Timing",
        "summary": "Periodic sampling, base-shear unblinding, jitter/slips, delayed control, and spectral poles",
        "balance_labels": {
            "estimate": "sampled_readout",
            "offset": "carrier_phase_shift",
            "remainder": "carry_timing_residual",
            "whole": "true_signal",
        },
        "status_labels": {
            "CLOSED": "Phase-Locked / Exact Unwrapped Recovery",
            "REPAIRABLE": "Slip / Delay-Flush Correctable",
            "DISPLACEABLE": "Aliased Period / Single-Rate Blind (Use Sheared Pass)",
            "INCOMPATIBLE": "Aliasing / Instability Violation",
        },
        "verdict_labels": {
            "DISSUADE_ADDED_TOPOGRAPHY": "Multiple-period sampling already zero-carry exact — no extra filter needed",
            "MINIMAL_SURVIVING_RESIDUAL_ONLY": "True phase/pole singularity — preserve exact pole/residual parameters only",
            "Anti-Topography Gate": "Filter / Aliasing Necessity Check",
        },
    },
    "systems": {
        "title": "Systems, Networks & Files",
        "summary": "Distributed graphs, sparse link faults, file digests, directory trees, and ECC frames",
        "balance_labels": {
            "estimate": "checked_flow_hash",
            "offset": "tree_syndrome_offset",
            "remainder": "isolated_fault_diff",
            "whole": "complete_system",
        },
        "status_labels": {
            "CLOSED": "Consistent / Integrity Verified",
            "REPAIRABLE": "Sparse Link / Byte Fault Isolated (Zero Smear)",
            "DISPLACEABLE": "Alternate Path / Dual Check Needed",
            "INCOMPATIBLE": "Integrity / Bound Violation",
        },
        "verdict_labels": {
            "DISSUADE_ADDED_TOPOGRAPHY": "Spanning checks + full constraints fix state — avoid L2 smoothing / extra state",
            "MINIMAL_SURVIVING_RESIDUAL_ONLY": "Minimum-cut / multi-route discrepancy — isolate minimal witness set",
            "Anti-Topography Gate": "Minimal Fault Necessity Gate",
        },
    },
    "physics": {
        "title": "Physics, Geometry & Differential Algebra",
        "summary": "Coordinate charts, Jacobians, holonomy loops, Schur variance, and rational geometry",
        "balance_labels": {
            "estimate": "base_projection",
            "offset": "gauge_section_lift",
            "remainder": "holonomy_defect",
            "whole": "invariant_total",
        },
        "status_labels": {
            "CLOSED": "Flat / Conservative / Isometry",
            "REPAIRABLE": "Localized Defect Recoverable",
            "DISPLACEABLE": "Gauge-Blind Chart (Needs Transverse View)",
            "INCOMPATIBLE": "Topological / Torsion Obstruction",
        },
        "verdict_labels": {
            "DISSUADE_ADDED_TOPOGRAPHY": "Flat geometry + boundary data already close system — zero artificial curvature",
            "MINIMAL_SURVIVING_RESIDUAL_ONLY": "Genuine curl / curvature tensor nonzero — retain irreducible obstruction",
            "Anti-Topography Gate": "Curvature Necessity Check",
        },
    },
    "prct": {
        "title": "Formal PRCT (Four-Face Calculus)",
        "summary": "Canonical FOR / AFT / UN packet algebra, discrete codes, and Anti-Topography Gate",
        "balance_labels": {
            "estimate": "FOR_view",
            "offset": "AFT_lift",
            "remainder": "UN_residual",
            "whole": "whole",
        },
        "status_labels": {
            "CLOSED": "CLOSED",
            "REPAIRABLE": "REPAIRABLE",
            "DISPLACEABLE": "DISPLACEABLE",
            "INCOMPATIBLE": "INCOMPATIBLE",
        },
        "verdict_labels": {
            "DISSUADE_ADDED_TOPOGRAPHY": "DISSUADE_ADDED_TOPOGRAPHY",
            "MINIMAL_SURVIVING_RESIDUAL_ONLY": "MINIMAL_SURVIVING_RESIDUAL_ONLY",
            "Anti-Topography Gate": "Anti-Topography Gate",
        },
    },
}

DOMAIN_ALIASES: dict[str, str] = {
    "auto": "auto",
    "plain": "plain",
    "english": "plain",
    "everyday": "plain",
    "universal": "plain",
    "ml": "ml",
    "ai": "ml",
    "llm": "ml",
    "weights": "ml",
    "bf16": "ml",
    "silicon": "ml",
    "data": "data",
    "causal": "data",
    "csv": "data",
    "sql": "data",
    "db": "data",
    "database": "data",
    "tables": "data",
    "etl": "data",
    "stats": "data",
    "signal": "signal",
    "signals": "signal",
    "dsp": "signal",
    "control": "signal",
    "timing": "signal",
    "systems": "systems",
    "system": "systems",
    "network": "systems",
    "graph": "systems",
    "files": "systems",
    "binary": "systems",
    "ecc": "systems",
    "physics": "physics",
    "geometry": "physics",
    "math": "physics",
    "mechanics": "physics",
    "prct": "prct",
    "formal": "prct",
    "canonical": "prct",
    "core": "prct",
}

PRCT_CONCEPT_MAP: dict[str, dict[str, Any]] = {
    "whole": {
        "aliases": ("whole", "total", "ground_truth"),
        "formula": "WHOLE = FOR + AFT + UN   (or FOR ^ AFT ^ UN)",
        "domains": {
            "plain": "Complete exact value / state",
            "ml": "Full precision weight tensor / state",
            "data": "Complete population / base occurrence table",
            "signal": "True unwrapped physical signal",
            "systems": "Complete verified file, frame, or network state",
            "physics": "Invariant total quantity on full manifold",
            "prct": "whole",
        },
    },
    "estimate_for": {
        "aliases": ("for", "for_view", "view_for", "estimate"),
        "formula": "q(x) / FOR_view",
        "domains": {
            "plain": "Direct estimate / observed slice",
            "ml": "Quantized / packed weight readout",
            "data": "Observed aggregate / projected column view",
            "signal": "Wrapped / quantized channel sample",
            "systems": "Checked payload / tree-route digest",
            "physics": "Base coordinate projection",
            "prct": "FOR_view",
        },
    },
    "offset_aft": {
        "aliases": ("aft", "aft_lift", "lift_aft", "shift", "offset"),
        "formula": "s(q(x)) / AFT_lift",
        "domains": {
            "plain": "Known baseline shift / alignment offset",
            "ml": "Exponent tier offset / partner-LSB parity tag",
            "data": "Stratified baseline / schema join key lift",
            "signal": "Carrier phase shift / buffer baseline",
            "systems": "Spanning-tree / ECC syndrome check offset",
            "physics": "Reference gauge section lift",
            "prct": "AFT_lift",
        },
    },
    "remainder_un": {
        "aliases": ("un", "un_residual", "residual_un", "remainder"),
        "formula": "r = whole - FOR - AFT   (or whole ^ FOR ^ AFT)",
        "domains": {
            "plain": "Exact un-discarded remainder / missing detail",
            "ml": "Rounding interval / ECC bit residual",
            "data": "Hidden confounding / collision residual",
            "signal": "Sub-cycle phase error / unwrapped slip residual",
            "systems": "Isolated edge fault / byte-diff residual",
            "physics": "Holonomy loop / curvature / torsion defect",
            "prct": "UN_residual",
        },
    },
    "CLOSED": {
        "aliases": ("closed",),
        "formula": "UN == 0 & double_entry_verified == True",
        "domains": {d: v["status_labels"]["CLOSED"] for d, v in PRCT_DOMAIN_PROFILES.items()},
    },
    "REPAIRABLE": {
        "aliases": ("repairable",),
        "formula": "0 < fault_weight <= unique_correction_radius",
        "domains": {d: v["status_labels"]["REPAIRABLE"] for d, v in PRCT_DOMAIN_PROFILES.items()},
    },
    "DISPLACEABLE": {
        "aliases": ("displaceable",),
        "formula": "UN != 0 in current view; transverse cut resolves",
        "domains": {d: v["status_labels"]["DISPLACEABLE"] for d, v in PRCT_DOMAIN_PROFILES.items()},
    },
    "INCOMPATIBLE": {
        "aliases": ("incompatible",),
        "formula": "Obstruction certificate != 0 (torsion / cycle-bound / overflow)",
        "domains": {d: v["status_labels"]["INCOMPATIBLE"] for d, v in PRCT_DOMAIN_PROFILES.items()},
    },
    "anti_topography_gate": {
        "aliases": ("anti-topography gate", "anti_topography", "parsimony", "check_topography_necessity"),
        "formula": "Negative Rendition + Dispersed Whole -> Positive Form?",
        "domains": {d: v["verdict_labels"]["Anti-Topography Gate"] for d, v in PRCT_DOMAIN_PROFILES.items()},
    },
    "DISSUADE_ADDED_TOPOGRAPHY": {
        "aliases": ("dissuade_added_topography",),
        "formula": "Exclusions + full-context whole uniquely fix form -> added parameters hurt",
        "domains": {d: v["verdict_labels"]["DISSUADE_ADDED_TOPOGRAPHY"] for d, v in PRCT_DOMAIN_PROFILES.items()},
    },
    "MINIMAL_SURVIVING_RESIDUAL_ONLY": {
        "aliases": ("minimal_surviving_residual_only",),
        "formula": "Irreducible obstruction remains after flat-shift / exclusion pass",
        "domains": {d: v["verdict_labels"]["MINIMAL_SURVIVING_RESIDUAL_ONLY"] for d, v in PRCT_DOMAIN_PROFILES.items()},
    },
    "tie_alias_fiber": {
        "aliases": ("n't", "nt", "tie", "alias", "fiber", "ker"),
        "formula": "E(S) \\ Delta_K = {(x, y) : x != y, q(x) == q(y)}",
        "domains": {
            "plain": "Collisions: distinct inputs giving the same output",
            "ml": "Quantization collision / bit-flip syndrome aliasing",
            "data": "Confounding equivalence class / duplicate key bucket",
            "signal": "Sub-period phase aliasing / crossing trajectories",
            "systems": "Hash bucket collision / ambiguous route signature",
            "physics": "Gauge orbit fiber ker(pi)",
            "prct": "N'T tie fiber ker(q) \\ Delta_K",
        },
    },
    "blind_shift": {
        "aliases": ("blind_shift", "blind", "nullspace", "ker"),
        "formula": "q(x + delta) == q(x) with delta != 0",
        "domains": {
            "plain": "Invisible change missed by a single check",
            "ml": "Zero-syndrome partner shift / exponent overflow boundary",
            "data": "Unmeasured latent confounder invisible in marginals",
            "signal": "Stroboscopic aliasing when period divides rate (b | m)",
            "systems": "Valid-codeword shift invisible to local checksum",
            "physics": "Pure gauge / kernel mode of forward map",
            "prct": "Kernel blind shift (UN / Φ_d | P_q)",
        },
    },
    "residual_recruitment": {
        "aliases": ("residual_recruitment", "transverse", "next_cut", "crosswalk"),
        "formula": "E(A) intersect E(B) -> Delta E = -Delta U",
        "domains": {
            "plain": "Cross-checking a second view turns dropped errors into certainty",
            "ml": "Partner-LSB ECC / multi-tier exponent split rescuing truncated weights",
            "data": "Stratification / irredundant view join eliminating phantom rows",
            "signal": "Sheared second sampling rate (b' = b + mh) unblinding signal",
            "systems": "Alternate spanning forest / multi-route check isolating broken edge",
            "physics": "Transverse fiber intersection recovering hidden dynamics",
            "prct": "Transverse Residual Recruitment (Delta E = -Delta U)",
        },
    },
    "lossless_cleave": {
        "aliases": ("cleave", "lossless_cleave", "wrap_lossy_cleave", "hol"),
        "formula": "Hol(r) = (a(r), b(a(r)) - r),  r = b(read) - draw",
        "domains": {
            "plain": "Reversible rounding keeping exact distance to true value",
            "ml": "Quantization bucket + exact intra-bin remainder",
            "data": "Discretized bin + exact per-row residual offset",
            "signal": "ADC bin index + fractional quantization error",
            "systems": "Block/page index + exact intra-block byte offset",
            "physics": "Quotient projection + fiber coordinate",
            "prct": "Lossless Cleave Holonomy Hol_{(a,b)}",
        },
    },
    "torsion_obstruction": {
        "aliases": ("torsion", "snf", "diophantine_z", "smith_normal_form_z"),
        "formula": "Ax = b solvable over Q, blocked mod d in Z",
        "domains": {
            "plain": "Continuous math works, discrete whole-number rule impossible",
            "ml": "Float optimization finds step, discrete integer grid cannot realize it",
            "data": "Fractional shares balance while discrete count constraints fail mod d",
            "signal": "Continuous phase exists while integer tick lattice has mod-d offset",
            "systems": "Flow balances fractionally while integer packet sizing fails mod d",
            "physics": "Real vector solution blocked by discrete lattice torsion Z/dZ",
            "prct": "Integral SNF mod-d Torsion Obstruction",
        },
    },
    "simpson_reversal": {
        "aliases": ("simpson", "causal_do", "confounder", "do_calculus"),
        "formula": "sgn(P(Y|X=1) - P(Y|X=0)) != sgn(P(Y|do(X=1)) - P(Y|do(X=0)))",
        "domains": {
            "plain": "Combined average reverses the true per-group trend",
            "ml": "Pooled feature correlation flips sign inside subgroup slices",
            "data": "Simpson's paradox confounder flipping observational vs do(X) effect",
            "signal": "Aggregate response skew inverting subgroup causal transfer",
            "systems": "Pooled latency/error rate reversing stratified workload outcome",
            "physics": "Mixture projection reversing underlying transition law",
            "prct": "Simpson Stratification & Backdoor Reversal (AXIOMS-XIV)",
        },
    },
    "cographic_fault": {
        "aliases": ("cographic", "cographic_fault_repair", "graph_holonomy", "zero_smear"),
        "formula": "s = C_fund y = C_fund e,  2*|supp(e)| < lambda(G)",
        "domains": {
            "plain": "Isolate exact broken item instead of averaging error everywhere",
            "ml": "Sparse outlier isolation rather than L2 global weight decay",
            "data": "Exact inconsistent record localization without global smoothing",
            "signal": "Sparse glitch / faulty sensor localization (0 cross-channel bleed)",
            "systems": "Minimum-cut link fault isolation (zero L2 smearing across healthy links)",
            "physics": "Sparse 1-chain cocycle fault recovery on loop syndrome s = C_fund y",
            "prct": "Zero-Smear Sparse Cographic Cut Decoding",
        },
    },
    "ut2_delayed_observation": {
        "aliases": ("ut2", "delayed_observation", "early_collapse", "congruence_gate"),
        "formula": "q(x)=q(x') & q(y)=q(y') => q(x*y)=q(x'*y')",
        "domains": {
            "plain": "Rule for when simplifying before combining gives the same answer as after",
            "ml": "Early quantization / activation bucketing trap (quant(x)+quant(y) != quant(x+y))",
            "data": "Pre-aggregation / early roll-up congruence check before downstream joins",
            "signal": "Early decimation / rounding before nonlinear mixing vs terminal readout",
            "systems": "Hash/checksum homomorphism gate (XOR commutes; ADD carries break early collapse)",
            "physics": "Quotient two-sided congruence separating descending observables from raw dynamics",
            "prct": "UT2 Delayed-Observation Congruence Criterion",
        },
    },
    "ut6_cylinder_tower": {
        "aliases": ("ut6", "h_inf", "cylinder_tower", "rank_free"),
        "formula": "w = x XOR background, where background = 0 for x >= 0 and -1 otherwise; H_inf(x) = XOR of the one-based set-bit positions of w; [7,4,3] is the 7-bit cylinder",
        "domains": {
            "plain": "Any fixed-size window is a slice of one unbounded readout that settles once wide enough",
            "ml": "Fixed-width bit/block lens as a finite truncation of exact full-precision support",
            "data": "Fixed schema/column slice stabilizing once all distinguishing attributes are included",
            "signal": "Finite aperture window settling identically once support fits inside width 2^r - 1",
            "systems": "Fixed [7,4,3] syndrome demoted to 7-bit cylinder inside unbounded 3,7,15,31,... ladder",
            "physics": "Rank-free terminal bit chart on eventually constant sequences E = Z",
            "prct": "UT6 Rank-Free Terminal Bit Chart & Cylinder Stabilization Tower",
        },
    },
    "q160_interpretation_atlas": {
        "aliases": ("q160", "interpretation_atlas", "typed_atlas", "discrepancy_vector"),
        "formula": "D_{P,Q}(x) = (F_P(x), F_Q(x));  Eq(A) <= Eq(B)",
        "domains": {
            "plain": "Comparing two conversion routes and keeping every mismatch instead of a pass/fail flag",
            "ml": "Cross-checkpoint / cross-representation conversion audit preserving exact off-diagonal pairs",
            "data": "Multi-schema ETL lineage diamond check & functional-dependency refinement Eq(A) <= Eq(B)",
            "signal": "Parallel transform-path consistency check retaining exact lost-channel witnesses",
            "systems": "Typed protocol/format translation graph with spanning-forest discrepancy vectors",
            "physics": "Non-commuting chart transition atlas preserving uncollapsed off-diagonal fiber pairs",
            "prct": "Q160 Typed Interpretation Atlas & Uncollapsed Discrepancy Vector",
        },
    },
    "asymmetric_window_resolution": {
        "aliases": ("asymmetric_window", "ell_minus_plus", "window_flux", "covariant_743"),
        "formula": "C11-C00 = M(I)+M(I+d)-|I|,  C10-C01 = M(I)-M(I+d);  (7,10): fwd=3 vs bwd=8",
        "domains": {
            "plain": "Looking ahead vs looking back can take very different numbers of steps to locate where you are",
            "ml": "Causal forward vs reverse-context disambiguation length asymmetry",
            "data": "Forward vs backward sequence-window key identification + unequal-window boundary balance",
            "signal": "Asymmetric look-ahead vs look-back phase lock (3 vs 8 contacts) & covariant window shift",
            "systems": "Origin-covariant parity window transport (catching frozen-matrix offset bugs)",
            "physics": "Nonsymmetric ceiling-placement winding fiber r + b_0 Z & oriented boundary flux",
            "prct": "Asymmetric (ell_-, ell_+) Window Resolution & Covariant Transport",
        },
    },
    "anti_hall_of_mirrors": {
        "aliases": ("anti_mirror", "hall_of_mirrors", "consensus_mirage", "reflexive_echo", "non_vacuity"),
        "formula": "Eq(q) <= Eq(f o q) (downstream echo);  q(F(s(q(x)))) != q(F(x)) (mirror drift);  P(clean)!=P(twin)",
        "domains": {
            "plain": "Catching echo-chamber agreement, self-fed summary drift, and rubber-stamp tests",
            "ml": "Detecting derived-metric voting mirages, synthetic self-training collapse, and vacuous evals",
            "data": "Exposing co-derived columns posing as independent confirmations & closed-scope rule breakage",
            "signal": "Catching self-fed quantized feedback trapping vs raw dynamics & downstream filter redundancy",
            "systems": "Separating genuinely independent redundant checks from downstream echoes of one single check",
            "physics": "Distinguishing transverse observables breaking ker(q) from factorized functions f o q",
            "prct": "Anti-Hall-of-Mirrors Engine (Consensus Mirage, Reflexive Echo Drift & Failing-Twin Non-Vacuity)",
        },
    },
}


def normalize_domain_name(domain: Optional[str]) -> str:
    """Resolve user/API domain name or alias into one of {auto, plain, ml, data, signal, systems, physics, prct}."""
    if domain is None:
        return "auto"
    key = str(domain).strip().lower().replace("-", "_").replace(" ", "_")
    if key in DOMAIN_ALIASES:
        return DOMAIN_ALIASES[key]
    raise PRCTInputError(
        f"unknown domain {domain!r}; expected one of auto, plain, ml, data, signal, systems, physics, prct"
    )


def infer_domain(kind: str = "", *, target: Any = None, modality: str = "") -> str:
    """Select the natural application domain automatically from input kind, modality, or payload."""
    sig = f"{kind} {modality}".lower()
    if any(k in sig for k in ("weight", "bf16", "safetensors", "wind13", "secded", "gf16", "jewel", "dot_pair", "bounded_context")):
        return "ml"
    if any(k in sig for k in ("table", "tabular", "causal", "view_join", "scope_enlargement", "polarized_horn", "relational", "columnar")):
        return "data"
    if any(k in sig for k in ("timing", "base_shear", "delayed_feedback", "spectral_", "lossy_cleave")):
        return "signal"
    if any(k in sig for k in ("graph_", "_graph", "cographic", "binary_", "directory_", "epoch_inverse", "mersenne", "golay24", "crt72", "config_diff")):
        return "systems"
    if any(k in sig for k in ("nonabelian", "flat_view", "neighbor_gap", "visual_spatial", "schur_split", "integer_matrix", "jacobian")):
        return "physics"
    if any(k in sig for k in ("collatz", "bilinear_probe", "prct_whole", "unfold", "anti_topography")):
        return "prct"
    if isinstance(target, Mapping):
        keys_l = " ".join(str(k).lower() for k in target.keys())
        if any(k in keys_l for k in ("bf16", "wind13", "safetensors", "gf16", "jewel")):
            return "ml"
        if any(k in keys_l for k in ("rows", "views", "causal", "scope", "horn")):
            return "data"
        if any(k in keys_l for k in ("y_obs", "y_sheared", "delayed", "points", "values")):
            return "signal"
        if any(k in keys_l for k in ("golay", "crt72", "epoch_inverse", "mersenne")):
            return "systems"
        if any(k in keys_l for k in ("j", "roots", "nonabelian", "schur", "visual")):
            return "physics"
    return "plain"


def translate_label(token: str, domain: str = "plain") -> str:
    """Translate a PRCT status, balance field, or verdict token into the active application domain."""
    dom = normalize_domain_name(domain)
    if dom == "auto":
        dom = "plain"
    prof = PRCT_DOMAIN_PROFILES[dom]
    tok = str(token)
    if tok in prof["status_labels"]:
        return prof["status_labels"][tok]
    if tok in prof["verdict_labels"]:
        return prof["verdict_labels"][tok]
    bal = prof["balance_labels"]
    if tok in ("FOR_view", "view_for", "estimate"):
        return bal["estimate"]
    if tok in ("AFT_lift", "lift_aft", "offset", "shift"):
        return bal["offset"]
    if tok in ("UN_residual", "residual_un", "remainder"):
        return bal["remainder"]
    if tok == "whole":
        return bal["whole"]
    if dom != "prct":
        out = tok
        for key, lbl in prof["verdict_labels"].items():
            if key in out:
                out = out.replace(key, lbl)
        if "anti_topography_gate" in out:
            out = out.replace("anti_topography_gate", prof["verdict_labels"]["Anti-Topography Gate"].lower().replace(" ", "_"))
        return out
    return tok


def format_balance_for_domain(
    pkt: Mapping[str, Any],
    domain: str = "plain",
    *,
    fmt_fn: Optional[Callable[[Any], str]] = None,
) -> str:
    """Render an ObservationPacket's exact conservation law using the chosen domain's terminology."""
    dom = normalize_domain_name(domain)
    if dom == "auto":
        dom = "plain"
    fmt = fmt_fn or (lambda v: str(v))
    bal = PRCT_DOMAIN_PROFILES[dom]["balance_labels"]
    op = "^" if pkt.get("algebra_law") == "xor" else "+"
    v_for = fmt(pkt.get("FOR_view", pkt.get("view_for")))
    v_aft = fmt(pkt.get("AFT_lift", pkt.get("lift_aft")))
    v_un = fmt(pkt.get("UN_residual", pkt.get("residual_un")))
    v_wh = fmt(pkt.get("whole"))
    ver = bool(pkt.get("double_entry_verified", False))
    return f"{bal['estimate']}({v_for}) {op} {bal['offset']}({v_aft}) {op} {bal['remainder']}({v_un}) == {bal['whole']}({v_wh}) [verified={ver}]"


def map_domains(
    concept: Optional[str] = None,
    *,
    domains: Optional[Sequence[str]] = None,
) -> dict[str, Any]:
    """Map core invariant concepts across application domains (plain, ml, data, signal, systems, physics, prct)."""
    if domains is None:
        selected_domains = tuple(PRCT_DOMAIN_PROFILES.keys())
    else:
        resolved: list[str] = []
        for d in domains:
            dn = normalize_domain_name(d)
            if dn == "auto":
                dn = "plain"
            if dn not in resolved:
                resolved.append(dn)
        selected_domains = tuple(resolved)

    if concept is None or not str(concept).strip():
        rows = [
            {
                "concept": key,
                "formula": entry["formula"],
                "domains": {d: entry["domains"][d] for d in selected_domains},
            }
            for key, entry in PRCT_CONCEPT_MAP.items()
        ]
        return {
            "domains": selected_domains,
            "domain_titles": {d: PRCT_DOMAIN_PROFILES[d]["title"] for d in selected_domains},
            "concept_count": len(rows),
            "concepts": rows,
        }

    q = str(concept).strip().lower().replace("-", "_").replace(" ", "_")
    matched_concepts: list[dict[str, Any]] = []
    for key, entry in PRCT_CONCEPT_MAP.items():
        aliases = {key.lower(), *(a.lower().replace("-", "_").replace(" ", "_") for a in entry["aliases"])}
        if q == key.lower() or q in aliases or any(q in al for al in aliases):
            matched_concepts.append({
                "concept": key,
                "formula": entry["formula"],
                "domains": {d: entry["domains"][d] for d in selected_domains},
            })

    glossary_hits: dict[str, Any] = {}
    if not matched_concepts:
        gl = lookup_glossary(concept)
        for gkey, gent in gl.get("entries", {}).items():
            glossary_hits[gkey] = {
                "formula": gent["formula"],
                "domains": {
                    d: (
                        gent["plain_english"]
                        if d == "plain"
                        else gent["statistics_ml"]
                        if d in ("ml", "data")
                        else gent["signal_control_timing"]
                        if d == "signal"
                        else gent["databases_systems_coding"]
                        if d == "systems"
                        else gent["physics_applied_math"]
                        if d == "physics"
                        else gent["python_symbols"]
                    )
                    for d in selected_domains
                },
            }

    return {
        "query": concept,
        "domains": selected_domains,
        "matched_concepts": matched_concepts,
        "glossary_equivalents": glossary_hits,
    }


def lookup_glossary(term: Optional[str] = None, *, domain: Optional[str] = None) -> dict[str, Any]:
    """Return one cross-field glossary entry (case-insensitive substring/key match) or all 47 entries."""
    dom = normalize_domain_name(domain) if domain is not None else None
    if dom == "auto":
        dom = "plain"

    def _select(entries: dict[str, dict[str, str]]) -> dict[str, Any]:
        if dom is None:
            return entries
        field_key = (
            "plain_english"
            if dom == "plain"
            else "statistics_ml"
            if dom in ("ml", "data")
            else "signal_control_timing"
            if dom == "signal"
            else "databases_systems_coding"
            if dom == "systems"
            else "physics_applied_math"
            if dom == "physics"
            else "python_symbols"
        )
        return {
            k: {
                "domain": dom,
                "meaning": v[field_key],
                "formula": v["formula"],
                "plain_english": v["plain_english"],
            }
            for k, v in entries.items()
        }

    if term is None or not str(term).strip():
        return {"count": len(PRCT_CROSS_FIELD_GLOSSARY), "entries": _select(PRCT_CROSS_FIELD_GLOSSARY)}
    q = str(term).strip()
    if q in PRCT_CROSS_FIELD_GLOSSARY:
        return {"query": q, "matched": [q], "entries": _select({q: PRCT_CROSS_FIELD_GLOSSARY[q]})}
    ql = q.lower().replace("-", "_").replace(" ", "_")
    exact_ci = [k for k in PRCT_CROSS_FIELD_GLOSSARY if k.lower() == ql]
    if exact_ci:
        return {
            "query": q,
            "matched": exact_ci,
            "entries": _select({k: PRCT_CROSS_FIELD_GLOSSARY[k] for k in exact_ci}),
        }
    partial = [
        k for k, v in PRCT_CROSS_FIELD_GLOSSARY.items()
        if ql in k.lower()
        or q.lower() in v["plain_english"].lower()
        or q.lower() in v["statistics_ml"].lower()
        or q.lower() in v["signal_control_timing"].lower()
        or q.lower() in v["databases_systems_coding"].lower()
        or q.lower() in v["physics_applied_math"].lower()
        or q.lower() in v["python_symbols"].lower()
    ]
    return {
        "query": q,
        "matched": partial,
        "entries": _select({k: PRCT_CROSS_FIELD_GLOSSARY[k] for k in partial}),
    }


def _infer_scalar_value(text: str) -> Any:
    """Safely type-convert CSV/TSV cell string without conflating bool/int/null."""
    s = text.strip()
    if s == "" or s.upper() in ("NA", "N/A", "NULL", "NAN", "<MISSING>", "MISSING", "UNDEFINED"):
        return ("null", s.upper() if s else "empty")
    low = s.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if re.fullmatch(r"[+-]?\d+", s):
        return int(s)
    if _EXACT_RATIONAL_RE.fullmatch(s):
        return _ratio_literal(s, "cell")
    try:
        val = float(s)
        if math.isfinite(val):
            return val
    except ValueError:
        pass
    return s


def _eval_poly_q(coeffs: Sequence[Fraction], x: Fraction) -> Fraction:
    """Division-free Horner polynomial evaluation over Q."""
    if not coeffs:
        return Fraction(0)
    acc = coeffs[-1]
    for c in reversed(coeffs[:-1]):
        acc = acc * x + c
    return acc


def _rational_roots_of_monic_q(monic_coeffs: Sequence[Fraction]) -> list[tuple[Fraction, int]]:
    """Extract all rational roots (with multiplicity) of a monic polynomial over Q without divisor hangs."""
    cur = [Fraction(c) for c in monic_coeffs]
    roots: list[tuple[Fraction, int]] = []
    if len(cur) - 1 <= 0:
        return roots

    # Strip trivial zero roots first so constant term is nonzero
    zero_mult = 0
    while len(cur) > 1 and cur[0] == 0:
        cur = cur[1:]
        zero_mult += 1
    if zero_mult > 0:
        roots.append((Fraction(0), zero_mult))
    if len(cur) - 1 <= 0:
        return roots

    lcm_den = 1
    for c in cur:
        lcm_den = (lcm_den * c.denominator) // math.gcd(lcm_den, c.denominator)
    int_c = [int(c * lcm_den) for c in cur]

    def pos_divs(val: int, max_trial: int = 200_000, max_divs: int = 2048) -> list[int]:
        """Generate positive divisors via prime factorization with safe trial-division and count budgets."""
        n_v = abs(int(val))
        if n_v == 0:
            return [1]
        facs: dict[int, int] = {}
        d = 2
        while d * d <= n_v and d <= max_trial:
            if n_v % d == 0:
                cnt = 0
                while n_v % d == 0:
                    n_v //= d
                    cnt += 1
                facs[d] = cnt
            d += 1 if d == 2 else 2
        if n_v > 1:
            facs[n_v] = facs.get(n_v, 0) + 1
        divs = [1]
        for p_f, exp_f in facs.items():
            new_divs: list[int] = []
            p_pow = 1
            for _ in range(exp_f + 1):
                for base_d in divs:
                    new_divs.append(base_d * p_pow)
                    if len(new_divs) >= max_divs:
                        return sorted(set(new_divs))
                p_pow *= p_f
            divs = new_divs
        return sorted(set(divs))

    cands: set[Fraction] = set()
    p_list = pos_divs(abs(int_c[0]))
    q_list = pos_divs(abs(int_c[-1]))
    for p_div in p_list:
        for q_div in q_list:
            cands.add(Fraction(p_div, q_div))
            cands.add(Fraction(-p_div, q_div))
            if len(cands) >= 8192:
                break
        if len(cands) >= 8192:
            break

    for r_cand in sorted(cands):
        mult = 0
        while len(cur) - 1 >= 1 and _eval_poly_q(cur, r_cand) == 0:
            d_cur = len(cur) - 1
            nxt = [Fraction(0)] * d_cur
            nxt[-1] = cur[-1]
            for k in range(d_cur - 2, -1, -1):
                nxt[k] = cur[k + 1] + r_cand * nxt[k + 1]
            cur = nxt
            mult += 1
        if mult > 0:
            roots.append((r_cand, mult))
    return roots


def phi_m_profile(u: int, m: int) -> tuple[int, ...]:
    """Return the exact `m`-bin carry allocation profile `floor((u + h) / m)` summing to `u`.

    Plain-English Meaning (Balanced Quotient Splitting):
      Splits integer `u` across `m` phase slots `h = 0..m-1` so that the counts are as equal
      as possible (all values within `1` of each other) and always sum identically to `u`.
    """
    mu = positive_int(m, "modulus m")
    uu = exact_int(u, "u")
    return tuple((uu + h) // mu for h in range(mu))


def poly_trim_q(p: Sequence[Any]) -> list[Fraction]:
    """Strip trailing zero coefficients from a polynomial over Q."""
    out = [permissive_rational(c) for c in p]
    while out and out[-1] == 0:
        out.pop()
    return out


def poly_divmod_q(num: Sequence[Any], den: Sequence[Any]) -> tuple[list[Fraction], list[Fraction]]:
    """Exact polynomial Euclidean division `(quot, rem)` over Q[z]."""
    a = poly_trim_q(num)
    b = poly_trim_q(den)
    if not b:
        raise PRCTInputError("polynomial division by zero")
    if len(a) < len(b):
        return [], a
    deg_b = len(b) - 1
    lead_b = b[-1]
    quot = [Fraction(0)] * (len(a) - deg_b)
    rem = list(a)
    for shift in range(len(a) - 1 - deg_b, -1, -1):
        if len(rem) - 1 == shift + deg_b:
            coeff = rem[shift + deg_b] / lead_b
            quot[shift] = coeff
            for j in range(deg_b + 1):
                rem[shift + j] -= coeff * b[j]
            rem = poly_trim_q(rem)
    return poly_trim_q(quot), rem


def poly_monic_gcd_q(a: Sequence[Any], b: Sequence[Any]) -> tuple[Fraction, ...]:
    """Exact monic polynomial GCD in Q[z] (empty tuple if both inputs are zero)."""
    r0 = poly_trim_q(a)
    r1 = poly_trim_q(b)
    while r1:
        _, rem = poly_divmod_q(r0, r1)
        r0, r1 = r1, rem
    if not r0:
        return ()
    lead = r0[-1]
    return tuple(c / lead for c in r0)


def cyclotomic_poly_z(d: int) -> tuple[Fraction, ...]:
    """Compute exact `d`-th cyclotomic polynomial `Phi_d(z)` in Z[z] via Moebius/divisor division."""
    dd = positive_int(d, "cyclotomic order d")
    memo: dict[int, list[Fraction]] = {}
    for m in range(1, dd + 1):
        if dd % m != 0:
            continue
        cur = [Fraction(-1)] + [Fraction(0)] * (m - 1) + [Fraction(1)]
        for k in range(1, m):
            if m % k == 0:
                cur, rem = poly_divmod_q(cur, memo[k])
                if rem:
                    raise RuntimeError("cyclotomic divisor remainder must vanish")
        memo[m] = cur
    return tuple(memo[dd])


def _floor_q(val: Fraction) -> int:
    """Exact float-free floor of a rational `Fraction` (guaranteed `den > 0`)."""
    return val.numerator // val.denominator


def _lcm_ints(vals: Sequence[int]) -> int:
    """Compute exact positive least common multiple of nonzero integers (Python 3.9+ safe)."""
    cur = 1
    for raw in vals:
        v = positive_int(raw, "lcm argument")
        cur = (cur * v) // math.gcd(cur, v)
    return cur


def _det_q(mat: Sequence[Sequence[Fraction]]) -> Fraction:
    """Exact rational matrix determinant over Q via Gaussian elimination."""
    n = len(mat)
    rows = [[Fraction(v) for v in r] for r in mat]
    det = Fraction(1)
    for c in range(n):
        piv = next((r for r in range(c, n) if rows[r][c] != 0), None)
        if piv is None:
            return Fraction(0)
        if piv != c:
            rows[c], rows[piv] = rows[piv], rows[c]
            det = -det
        pv = rows[c][c]
        det *= pv
        for r in range(c + 1, n):
            if rows[r][c] != 0:
                fac = rows[r][c] / pv
                for k in range(c, n):
                    rows[r][k] -= fac * rows[c][k]
    return det


def _mat_transpose_q(mat: Sequence[Sequence[Fraction]]) -> list[list[Fraction]]:
    """Return exact transpose of a rectangular rational matrix."""
    return [[Fraction(mat[r][c]) for r in range(len(mat))] for c in range(len(mat[0]))]


def _mat_eye_q(n: int) -> list[list[Fraction]]:
    """Return the n x n rational identity matrix."""
    return [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]


def _int_nth_root_exact(n: int, d: int) -> Optional[int]:
    """Return exact nonnegative integer `r` with `r**d == n` using binary search, or `None`."""
    if n < 0 or d <= 0:
        return None
    if n in (0, 1) or d == 1:
        return n
    lo, hi = 1, 1 << ((n.bit_length() + d - 1) // d + 1)
    while lo <= hi:
        mid = (lo + hi) // 2
        pw = mid ** d
        if pw == n:
            return mid
        if pw < n:
            lo = mid + 1
        else:
            hi = mid - 1
    return None


def _cf_to_poly_pair_q(chosen_x: Sequence[Fraction], a_denoms: Sequence[Fraction]) -> tuple[list[Fraction], list[Fraction]]:
    """Convert Thiele continued fraction `a0 + (x-x0)/(a1 + ...)` to exact `(P_coeffs, Q_coeffs)`."""
    n_coeffs = [Fraction(a_denoms[-1])]
    d_coeffs = [Fraction(1)]
    for k in range(len(a_denoms) - 2, -1, -1):
        ak = a_denoms[k]
        xk = chosen_x[k]
        deg = max(len(n_coeffs), len(d_coeffs) + 1)
        new_n = [Fraction(0)] * deg
        for i, c in enumerate(n_coeffs):
            new_n[i] += ak * c
        for i, c in enumerate(d_coeffs):
            new_n[i] -= xk * c
            new_n[i + 1] += c
        d_coeffs = list(n_coeffs)
        n_coeffs = poly_trim_q(new_n) or [Fraction(0)]
    return poly_trim_q(n_coeffs) or [Fraction(0)], poly_trim_q(d_coeffs) or [Fraction(0)]


def _factor_int(n_val: int) -> dict[int, int]:
    """Exact trial-division prime factorization for moderate positive integers."""
    n = positive_int(n_val, "n_val")
    facs: dict[int, int] = {}
    d = 2
    while d * d <= n:
        while (n % d) == 0:
            facs[d] = facs.get(d, 0) + 1
            n //= d
        d += 1 if d == 2 else 2
    if n > 1:
        facs[n] = facs.get(n, 0) + 1
    return facs


def _mult_order(base: int, p: int) -> int:
    """Compute exact multiplicative order `ord_p(base)` for `gcd(base, p) == 1`."""
    cur = base % p
    k = 1
    while cur != 1:
        cur = (cur * base) % p
        k += 1
    return k


VISUAL_SPATIAL_QEC_OPERATORS: tuple[dict[str, str], ...] = (
    {
        "op_no": "1",
        "operator": "Disparity",
        "spatial_qec": "Exact retinal offset d_ij = u_i - u_j = f*(B_j - B_i)/Z across baseline pair (B_i, B_j)",
        "base_as_h": "Cross-radix check gap mu = W - M (2^m - 3^k), carry C = W*x_L - M*x_0, & C(x,2x+1)^C(~x,2~x)=-2",
    },
    {
        "op_no": "2",
        "operator": "Convergence",
        "spatial_qec": "Positive vergence d_ij > 0 locking optical axes onto finite positive depth Z = f*(B_j - B_i)/d_ij",
        "base_as_h": "Scale crossing mu = W - M > 0 with attracting balance focus c_w = q*C_w/mu and x_L - c_w = (M/W)*(x_0 - c_w)",
    },
    {
        "op_no": "3",
        "operator": "Stereopsis",
        "spatial_qec": "Exact depth & 3D coordinate inversion (X, Y, Z) from 2+ retinal projections + disparity",
        "base_as_h": "Out-in trajectory reconstruction via A_w = 2P - D_w cofactor inverse mu*x_i = q*C_{rot_i} + Delta*Q_i & 2x3 minors = C",
    },
    {
        "op_no": "4",
        "operator": "Parallax",
        "spatial_qec": "Baseline-shift response du/dB = -f/Z separating finite depth (nonzero parallax) from infinity (zero parallax)",
        "base_as_h": "Shift/cut motion (q in {+-1,+-5,+-7}, x -> x+W, cut w=a*b): barycentric cut focus c_ab = lam_a*c_a + lam_b*c_b & kappa_q = floor(q*u/W)",
    },
    {
        "op_no": "5",
        "operator": "Accommodation",
        "spatial_qec": "Focal-length / window scale adjustment f -> f' locking sharp resolution across a target depth band",
        "base_as_h": "Horizon expansion L -> L+1 (H_r -> H_{r+1}) and dyadic peeling freeze threshold 2^j > |x_0| (pos vs neg ~x_0)",
    },
    {
        "op_no": "6",
        "operator": "Occlusion",
        "spatial_qec": "Foreground blocking an eye (u_i = None); binocular fails while 3rd viewpoint rescues exact (X, Y, Z)",
        "base_as_h": "3|x backward odd-preimage block, Base-6 output occlusion ({2,5} for 3x+1 vs {1,4} for 3x-1), & B^perp={0,1} polarity hiding",
    },
    {
        "op_no": "7",
        "operator": "Perspective",
        "spatial_qec": "Pinhole foreshortening u = f*(X - B)/Z in PGL_2(Q) with vanishing point at Z -> inf",
        "base_as_h": "Projective dial J_w = [Delta_w/mu_w, u_w/W_w) in [0,1) where vanishing point 0 separates q=1 (p=0 only) from q>=5 (p>=1)",
    },
    {
        "op_no": "8",
        "operator": "Saccade",
        "spatial_qec": "Discrete fixation jump (dX, dZ) re-indexing retinal coordinates while preserving 3D parallax invariants",
        "base_as_h": "Discrete 10 -> 01 swap on word w raising C_w by +3^{k_after}*2^j and jumping u_w by -3^{-(k_before+1)}*2^j (mod 2^m)",
    },
    {
        "op_no": "9",
        "operator": "Divergence",
        "spatial_qec": "Non-positive disparity d_ij <= 0 (parallel/spreading rays, Z <= 0 or Z = inf) preventing binocular fusion",
        "base_as_h": "Uncrossed regime mu = W - M < 0 (repelling focus c_w < 0 hosting negative cycles -1,-5,-17 and positive 3x-1 cycles 1,5,17)",
    },
    {
        "op_no": "10",
        "operator": "Diplopia",
        "spatial_qec": "Unmerged double vision: 2 epipolar points yield 2 true + 2 ghost pairings in 2 eyes, eliminated (U: 2->0) by Eye 3",
        "base_as_h": "Double-image aliases: window pair (D, D-mu) fused by horizon bit delta, & opposite-phase T_{+1}(x) - T_{-1}(x) = 1 with Delta^+ + Delta^- = mu",
    },
)


def _poly_mul_x(poly: Sequence[Fraction]) -> list[Fraction]:
    """Multiply a polynomial (ascending powers of t) by t."""
    return [Fraction(0)] + list(poly)


def _poly_eval_exact(poly: Sequence[Fraction], x: Fraction) -> Fraction:
    """Evaluate a polynomial in ascending-power coefficients at exact Fraction x via Horner's rule."""
    acc = Fraction(0)
    for coeff in reversed(poly):
        acc = acc * x + coeff
    return acc


def _sturm_sign_changes_exact(seq: Sequence[Fraction]) -> int:
    """Count strict sign changes in an exact Fraction sequence, skipping exact zeros."""
    changes = 0
    prev: Optional[Fraction] = None
    for val in seq:
        if val == 0:
            continue
        if prev is not None and ((prev > 0 and val < 0) or (prev < 0 and val > 0)):
            changes += 1
        prev = val
    return changes


def _is_prime_exact(n: int) -> bool:
    """Deterministic trial-division primality check for moderate positive integers."""
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    d = 5
    while d * d <= n:
        if n % d == 0 or n % (d + 2) == 0:
            return False
        d += 6
    return True


def _factor_int_exact(n: int) -> dict[int, int]:
    """Return exact prime factorization {p: e} of positive integer |n|."""
    x = abs(int(n))
    facs: dict[int, int] = {}
    d = 2
    while d * d <= x:
        while x % d == 0:
            facs[d] = facs.get(d, 0) + 1
            x //= d
        d += 1 if d == 2 else 2
    if x > 1:
        facs[x] = facs.get(x, 0) + 1
    return facs


def _poly_divmod_int(num: Sequence[int], den: Sequence[int]) -> tuple[list[int], list[int]]:
    """Exact polynomial division over Z[X] for monic denominator `den` (ascending powers)."""
    n_c = list(num)
    while len(n_c) > 1 and n_c[-1] == 0:
        n_c.pop()
    d_c = list(den)
    while len(d_c) > 1 and d_c[-1] == 0:
        d_c.pop()
    if d_c[-1] != 1:
        raise PRCTInputError("cyclotomic divisor must be monic")
    deg_d = len(d_c) - 1
    if len(n_c) - 1 < deg_d:
        return [0], n_c
    q_c = [0] * (len(n_c) - deg_d)
    for k in range(len(n_c) - 1, deg_d - 1, -1):
        coeff = n_c[k]
        q_c[k - deg_d] = coeff
        if coeff != 0:
            for j in range(deg_d + 1):
                n_c[k - deg_d + j] -= coeff * d_c[j]
    rem = n_c[:deg_d] if deg_d > 0 else [0]
    while len(rem) > 1 and rem[-1] == 0:
        rem.pop()
    while len(q_c) > 1 and q_c[-1] == 0:
        q_c.pop()
    return q_c, rem


def _cyclotomic_poly_int(n: int) -> list[int]:
    """Compute exact integer coefficients (ascending powers) of the n-th cyclotomic polynomial Phi_n(X)."""
    if n < 1:
        raise PRCTInputError("cyclotomic index n must be >= 1")
    cache: dict[int, list[int]] = {}
    divs = sorted(d for d in range(1, n + 1) if n % d == 0)
    for d in divs:
        # X^d - 1 divided by prod_{k|d, k<d} Phi_k(X)
        cur = [-1] + [0] * (d - 1) + [1]
        for k in divs:
            if k < d and d % k == 0:
                cur, rem = _poly_divmod_int(cur, cache[k])
                if rem != [0]:
                    raise PRCTInputError(f"Phi_{k} failed to divide X^{d} - 1")
        cache[d] = cur
    return cache[n]


def _json_safe(obj: Any) -> Any:
    """Recursively normalize tuples/sets/Fractions/Paths and tuple dict keys for JSON."""
    if isinstance(obj, Fraction):
        return str(obj) if obj.denominator != 1 else int(obj.numerator)
    if isinstance(obj, Path):
        return str(obj)
    if isinstance(obj, (set, frozenset)):
        return [_json_safe(x) for x in sorted(obj, key=repr)]
    if isinstance(obj, (tuple, list)):
        return [_json_safe(x) for x in obj]
    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            if isinstance(k, (tuple, list)):
                ks = ",".join(str(x) for x in k) if k else "()"
            else:
                ks = str(k)
            out[ks] = _json_safe(v)
        return out
    return obj


def _load_json_or_inline(spec: str) -> Any:
    """Parse `spec` as JSON from a file path if it exists on disk, else as an inline JSON string."""
    p = Path(spec)
    if p.exists() and p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return json.loads(spec)


def _parse_kv_pins(raw: Optional[str]) -> dict[str, Any]:
    """Parse comma-separated `COL=VAL` CLI pin assignments into typed Python scalars."""
    if not raw:
        return {}
    out: dict[str, Any] = {}
    for pair in raw.split(","):
        if "=" not in pair:
            raise PRCTInputError(f"pin {pair!r} must be KEY=VAL")
        k, v = pair.split("=", 1)
        out[k.strip()] = _infer_scalar_value(v)
    return out


def require(condition: bool, message: str = "PRCT invariant violation") -> None:
    """Non-strippable invariant check (identical behavior under python3 -O)."""
    if not condition:
        raise PRCTInputError(message)


def _parse_num_list(spec: str, *, clock: bool = False) -> list[Fraction]:
    """Parse comma/whitespace-separated exact integers, decimals, or `p/q` fractions from a file or string."""
    p = Path(spec)
    try:
        from_file = p.is_file()
    except OSError:
        # A long inline sequence may exceed the length of a file name.
        from_file = False
    txt = p.read_text(encoding="utf-8") if from_file else spec
    if clock:
        # Silently dropping an empty event would renumber every later turn.
        return [_clock_quantity(tok) for field in re.split(r"[,;]", txt)
                for tok in (field.split() or [""])]
    tokens = re.split(r"[\s,;]+", txt.strip()) if from_file else spec.split(",")
    return [permissive_rational(tok) for tok in tokens if tok.strip()]


__all__ = ['DOMAIN_ALIASES', 'PRCTInputError', 'PRCTResourceLimit', 'PRCT_CONCEPT_MAP', 'PRCT_CROSS_FIELD_GLOSSARY', 'PRCT_DISAMBIGUATIONS', 'PRCT_DOMAIN_PROFILES', 'PRCT_FOUR_FACES', 'VISUAL_SPATIAL_QEC_OPERATORS', '_EXACT_RATIONAL_RE', '_cf_to_poly_pair_q', '_cyclotomic_poly_int', '_det_q', '_eval_poly_q', '_factor_int', '_factor_int_exact', '_floor_q', '_infer_scalar_value', '_int_nth_root_exact', '_is_prime_exact', '_json_safe', '_lcm_ints', '_load_json_or_inline', '_mat_eye_q', '_mat_transpose_q', '_mult_order', '_parse_kv_pins', '_parse_num_list', '_poly_divmod_int', '_poly_eval_exact', '_poly_mul_x', '_rational_roots_of_monic_q', '_sturm_sign_changes_exact', 'ascii_prct_signature', 'bareiss_det', 'cyclotomic_poly_z', 'exact_int', 'exact_rational', 'format_balance_for_domain', 'infer_domain', 'lookup_glossary', 'map_domains', 'mat_inv_q', 'mat_mul_q', 'normalize_cell_status', 'normalize_domain_name', 'permissive_rational', 'phi_m_profile', 'poly_divmod_q', 'poly_monic_gcd_q', 'poly_trim_q', 'popcount', 'positive_int', 'require', 'rref_fraction', 'translate_label', 'typed_reading_key']
