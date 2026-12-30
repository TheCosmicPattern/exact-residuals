"""Human-first intuitive workbench unifying ALL PRCT engines (`THE ONE`).

Every capability in `relative_perspectives` (tables, causal inference, linear Diophantine
torsion, graph fault decoding, BF16/Wind13/SECDED silicon hardening, binary `.safetensors`
scanning, certified interval checks, time-series slips, and interactive HTML reporting)
is exposed through plain inputs and plain-English diagnostics backed by exact Z/Q packets.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import csv
from fractions import Fraction
import html as _html
from itertools import combinations
import json
import os
from pathlib import Path
import re
from typing import Any, Mapping, Optional, Sequence

from ._core import (
    PRCTInputError,
    PRCT_CONCEPT_MAP,
    PRCT_DOMAIN_PROFILES,
    _floor_q,
    _json_safe,
    _lcm_ints,
    _parse_num_list,
    exact_int,
    exact_rational,
    format_balance_for_domain,
    infer_domain,
    map_domains,
    normalize_cell_status,
    normalize_domain_name,
    permissive_rational,
    positive_int,
    rref_fraction,
    translate_label,
    typed_reading_key,
)
from .axioms_bridge import (
    CertifiedCompletionEngine,
    CertifiedInterval,
    InformationAndCausationEngine,
    VOID,
    scope_enlargement_audit,
    smith_normal_form_Z,
    solve_diophantine_Z,
)
from .discrete import dissolve_collatz_operators, egyptian_aha_inline, epoch_inverse_844_encode
from .geometry import (
    _checked_arrival_timing,
    _last_error,
    analyze_timing_and_jitter_differentials,
    hodge_helmholtz_graph_solve,
    sparse_cographic_fault_decode,
)
from .one import (
    CarrierKind,
    ClosureEngine,
    ObservationPacket,
    Persistence,
    _TIMING_KEYS,
    _packet_result,
    _payload_json,
    _repeat_finding,
    analyze,
    showcase,
)
from .silicon import (
    BF16SecdedInplace,
    BoundedContextEngine,
    EpochInverse844,
    GapNotSpaceCodec,
    JewelGemvEngine,
    MersenneTessLocalizer,
    SafetensorsBinaryScanner,
    SubstrateWitness4Polarity,
    Wind13Codec,
    _bf16_to_exact_fraction,
    _fraction_to_bf16_u16,
    audit_carrier_bias,
)
from .tables import (
    PreparedScene,
    _delimited_cells,
    _delimited_columns,
    _object_cells,
    _unique_json_members,
    audit_and_repair_views,
    minimal_forbidden_partials_nkots,
    reciprocal_surface_match,
)


def _fmt_val(v: Any, *, full: bool = False) -> str:
    """Format exact values cleanly for human terminal summaries (`full=True` disables truncation)."""
    if isinstance(v, Fraction):
        return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"
    if isinstance(v, (tuple, list)):
        if (not full) and len(v) > 8:
            return "[" + ", ".join(_fmt_val(x, full=False) for x in v[:6]) + f", ... ({len(v)} total)]"
        return "[" + ", ".join(_fmt_val(x, full=full) for x in v) + "]"
    if isinstance(v, dict):
        items = list(v.items()) if full else list(v.items())[:6]
        body = ", ".join(f"{k}={_fmt_val(val, full=full)}" for k, val in items)
        return "{" + body + (", ..." if (not full and len(v) > 6) else "") + "}"
    return str(v)


def _coerce_external_tensor_payload(target: Any) -> Optional[dict[str, Any]]:
    """Duck-type live PyTorch tensors / NumPy arrays cleanly with ZERO external imports."""
    if isinstance(target, (list, tuple, bytes, bytearray, Mapping, str, Path, PreparedScene)):
        return None
    tolist_fn = getattr(target, "tolist", None)
    if not callable(tolist_fn) or not hasattr(target, "shape"):
        return None
    obj = target
    detach_fn = getattr(obj, "detach", None)
    if callable(detach_fn):
        obj = detach_fn()
    cpu_fn = getattr(obj, "cpu", None)
    if callable(cpu_fn):
        obj = cpu_fn()
    dtype_str = str(getattr(obj, "dtype", ""))
    shape_t = tuple(int(d) for d in getattr(obj, "shape", ()))
    is_bf16_tensor = "bfloat16" in dtype_str.lower()
    raw_py = obj.tolist()
    u16_flat: Optional[list[int]] = None
    if is_bf16_tensor:
        view_fn = getattr(obj, "view", None)
        if callable(view_fn):
            try:
                # Avoid importing torch; probe integer dtype via sibling tensor or int16/uint16 `.view` if caller supplies dtype
                int_dt = getattr(type(obj), "__module__", "")
                if int_dt:
                    import sys as _sys
                    mod_t = _sys.modules.get(int_dt.split(".")[0])
                    u16_dt = getattr(mod_t, "uint16", None) if mod_t is not None else None
                    if u16_dt is not None:
                        u16_raw = obj.view(u16_dt).tolist()
                        u16_flat = []
                        stk = [u16_raw]
                        while stk:
                            cur = stk.pop()
                            if isinstance(cur, list):
                                for item in reversed(cur):
                                    stk.append(item)
                            else:
                                u16_flat.append(int(cur) & 0xFFFF)
            except Exception:
                u16_flat = None
    flat_vals: list[Any] = []
    stack = [raw_py]
    while stack:
        cur = stack.pop()
        if isinstance(cur, list):
            for item in reversed(cur):
                stack.append(item)
        else:
            flat_vals.append(cur)
    return {
        "shape": shape_t,
        "dtype": dtype_str,
        "py": raw_py,
        "flat": flat_vals,
        "u16_words": u16_flat,
    }


def _coerce_external_dataframe(target: Any) -> Optional[list[dict[str, Any]]]:
    """Duck-type Pandas/Polars DataFrames (`to_dict` + `columns`) cleanly with ZERO external imports."""
    if isinstance(target, (list, tuple, bytes, bytearray, Mapping, str, Path, PreparedScene)):
        return None
    to_dict_fn = getattr(target, "to_dict", None)
    if not callable(to_dict_fn) or not hasattr(target, "columns"):
        return None
    try:
        rows = to_dict_fn(orient="records")
    except TypeError:
        try:
            rows = to_dict_fn(as_series=False)
            if isinstance(rows, Mapping):
                cols = list(rows.keys())
                n_r = len(next(iter(rows.values()))) if cols else 0
                return [{c: rows[c][i] for c in cols} for i in range(n_r)]
        except Exception:
            return None
    except Exception:
        return None
    return list(rows) if isinstance(rows, list) else None


_DOMAIN_KIND_TITLES: dict[str, dict[str, str]] = {
    "ml": {
        "tabular_dataset": "Training Dataset & Confounder Audit",
        "graph_network": "Sparse Weight / Residual Outlier Locator",
        "linear_system_QZ": "Continuous vs. Discrete Grid Solvability Check",
        "weights_protection": "BF16 Weight Compression & Zero-RAM SECDED Hardening",
    },
    "data": {
        "tabular_dataset": "Relational Table, Rule-Drift & Simpson Confounder Audit",
        "graph_network": "Record Consistency & Minimal Cut Audit",
        "linear_system_QZ": "Fractional vs. Integral Count Solvability Audit",
    },
    "signal": {
        "tabular_dataset": "Multi-Channel Observation & Confounder Audit",
        "graph_network": "Sensor Network Zero-Smear Fault & Bound Locator",
        "timing_sequence": "Clock Progression, Jitter & Unwrapped Slip Audit",
    },
    "systems": {
        "tabular_dataset": "Schema Integrity & Key Collision Audit",
        "graph_network": "Distributed Link Fault & Metric-Bound Locator",
        "binary_file": "Streaming Byte Integrity & 1.000x [8,4,4] Journal",
    },
    "physics": {
        "tabular_dataset": "Relational State Fiber & Confounder Partition",
        "graph_network": "1-Chain Cocycle Holonomy & Minimal Fault Decoder",
        "linear_system_QZ": "Rational Vector vs. Integral Lattice Torsion Solver",
    },
    "prct": {
        "tabular_dataset": "Face I Scene Exclusions, Probes & Axial Confounders",
        "graph_network": "Face III Cographic Cut & w5 Metric-Attainment Audit",
        "linear_system_QZ": "Q-vs-Z Smith Normal Form Torsion Split",
    },
}


def _domain_translate_headline(raw_headline: str, domain: str) -> str:
    """Adapt canonical PRCT headlines into the selected domain's vocabulary without losing facts."""
    dom = normalize_domain_name(domain)
    if dom in ("auto", "prct"):
        return raw_headline
    out = raw_headline
    replacements = (
        ("DISSUADE_ADDED_TOPOGRAPHY", translate_label("DISSUADE_ADDED_TOPOGRAPHY", dom)),
        ("MINIMAL_SURVIVING_RESIDUAL_ONLY", translate_label("MINIMAL_SURVIVING_RESIDUAL_ONLY", dom)),
        ("Anti-Topography Gate", translate_label("Anti-Topography Gate", dom)),
        ("anti_topography_gate", translate_label("Anti-Topography Gate", dom).lower().replace(" ", "_")),
        ("FOR^AFT^UN==WHOLE", format_balance_for_domain({"FOR_view": "estimate", "AFT_lift": "offset", "UN_residual": "remainder", "whole": "whole", "algebra_law": "xor", "double_entry_verified": True}, dom)),
        ("FOR + AFT + UN == WHOLE", format_balance_for_domain({"FOR_view": "estimate", "AFT_lift": "offset", "UN_residual": "remainder", "whole": "whole", "algebra_law": "additive", "double_entry_verified": True}, dom)),
    )
    for src_tok, dst_tok in replacements:
        if src_tok in out:
            out = out.replace(src_tok, dst_tok)
    return out


def _build_domain_view(
    *,
    kind: str,
    packet: Mapping[str, Any],
    raw_headline: str,
    domain: str,
    target: Any = None,
    base_title: str = "",
) -> tuple[str, dict[str, Any]]:
    """Compute effective application domain and full domain-labeled metadata for any InspectionReport."""
    norm = normalize_domain_name(domain)
    eff_dom = infer_domain(kind=kind, target=target) if norm == "auto" else norm
    prof = PRCT_DOMAIN_PROFILES[eff_dom]
    pers = str(packet.get("persistence", "CLOSED"))
    verdict_raw = (
        "DISSUADE_ADDED_TOPOGRAPHY"
        if "DISSUADE_ADDED_TOPOGRAPHY" in raw_headline
        else ("MINIMAL_SURVIVING_RESIDUAL_ONLY" if "MINIMAL_SURVIVING_RESIDUAL_ONLY" in raw_headline else None)
    )
    adapted_hl = _domain_translate_headline(raw_headline, eff_dom)
    adapted_title = _DOMAIN_KIND_TITLES.get(eff_dom, {}).get(kind, base_title)
    return eff_dom, {
        "active_domain": eff_dom,
        "domain_title": prof["title"],
        "domain_summary": prof["summary"],
        "adapted_title": adapted_title or base_title,
        "status_label": ("Observed gaps compared with the first modal positive gap"
                         if kind == "timing_sequence" else pers if kind == "timing_stream"
                         else translate_label(pers, eff_dom)),
        "verdict_label": translate_label(verdict_raw, eff_dom) if verdict_raw else None,
        "balance_labeled": format_balance_for_domain(packet, eff_dom, fmt_fn=_fmt_val),
        "balance_labels": dict(prof["balance_labels"]),
        "raw_headline": raw_headline,
        "adapted_headline": adapted_hl,
    }


def _derive_method_from_evidence(
    *,
    kind: str,
    answer: Mapping[str, Any],
    packet: Mapping[str, Any],
    details: Optional[Mapping[str, Any]],
    naive_trap: str,
) -> tuple[str, str, str]:
    """Compute mechanism, measured invariant, and exact blind-spot boundary from live evidence (zero static prose)."""
    prov = str(packet.get("provenance") or kind)
    alg = str(packet.get("algebra_law") or "additive")
    unit = str(packet.get("unit") or "units")
    whole = packet.get("whole")
    v_for = packet.get("FOR_view")
    v_aft = packet.get("AFT_lift")
    v_un = packet.get("UN_residual")
    pers = str(packet.get("persistence") or "CLOSED")
    det = details if isinstance(details, Mapping) else {}

    if kind == "linear_system_QZ":
        vars_t = det.get("variables", ())
        n_v = len(vars_t) if isinstance(vars_t, (list, tuple)) else 0
        inv_f = answer.get("invariant_factors_Z", ())
        free_d = answer.get("free_dimensions")
        t_mod = answer.get("torsion_modulus")
        mech = f"Exact RREF over Q + unimodular Smith Normal Form (U*A*V = D) over Z ({_fmt_val(whole)} eqs, {n_v} vars)"
        meas = f"Q-solvable={answer.get('solvable_over_Q')}, Z-solvable={answer.get('solvable_over_Z')}, invariant_factors={inv_f}"
        if t_mod:
            blind = f"Q-only views miss mod-{t_mod} lattice obstruction; equations outside these {n_v} linear variables are not constrained"
        elif free_d:
            blind = f"Unconstrained {free_d}D kernel fiber inside the {n_v}-variable space (any kernel lift leaves A*x invariant)"
        else:
            blind = f"Exact linear hull over {n_v} variable(s); nonlinear couplings or unmodeled variables lie outside A*x = b"
        return mech, meas, blind

    if kind == "tabular_dataset":
        echo = answer.get("downstream_echo_mirrors", {}) if isinstance(answer.get("downstream_echo_mirrors"), Mapping) else {}
        shared_blind = echo.get("total_shared_blind_pair_count", 0)
        skip_addr = echo.get("skipped_address_views", ())
        skip_const = echo.get("skipped_constant_views", ())
        nk_st = str(answer.get("nkots_audit_status", ""))
        traps = answer.get("numeric_early_collapse_traps", ())
        mech = (
            f"Exact occurrence partition kernels Eq(col) + minimal hitting-set probes + backdoor P(Y|do(X)) "
            f"+ READER-only echo test + UT2 numeric collapse audit ({answer.get('shape', '')})"
        )
        meas = (
            f"target={answer.get('target_analyzed')!r}, minimal_keys={len(answer.get('minimal_determining_column_sets', ()))}, "
            f"simpson_reversals={len(answer.get('simpson_reversals', ()))}, numeric_collapse_traps={len(traps)}"
        )
        blind_parts = [f"shared_blind_row_pairs={shared_blind}"]
        if skip_addr:
            blind_parts.append(f"excluded_ADDRESS_ids={list(skip_addr)}")
        if skip_const:
            blind_parts.append(f"excluded_CONSTANT_cols={list(skip_const)}")
        if "skipped" in nk_st:
            blind_parts.append(f"nkots={nk_st}")
        blind_parts.append("latent confounders outside table columns")
        return mech, meas, "; ".join(blind_parts)

    if kind in ("causal_do_calculus", "causal_do_analysis"):
        best = det.get("best", {}) if isinstance(det.get("best"), Mapping) else {}
        scanned = det.get("scanned_confounders", ())
        n_rows_used = best.get("rows_used", 0)
        confs_used = best.get("confounders", ())
        if best and best.get("do_diff") is None:
            return (f"Pooled outcome frequencies on {n_rows_used} rows",
                    f"Observed difference={_fmt_val(best['obs_diff'])}",
                    "No adjusted comparison is available from the selected strata.")
        mech = f"Exact standardization over the observed strata ({len(scanned)} supported candidate sets, {n_rows_used} rows)"
        meas = (
            f"confounder={answer.get('confounder_used')}, simpson_reversal={answer.get('simpson_reversal')}, "
            f"obs_vs_do_shift={_fmt_val(best.get('confounding_shift', 0))}"
        )
        blind = (
            f"A causal interpretation requires independent grounds for using {list(confs_used)} "
            "as an adjustment set."
        )
        return mech, meas, blind

    if kind == "graph_network":
        lam = answer.get("cut_distance_lambda")
        n_edges = whole
        mech = f"Exact rational Hodge-Helmholtz split y = B^T phi + r_curl + cographic sparse cut decoder ({n_edges} edges)"
        meas = f"conservative={answer.get('conservative')}, fault_edges={answer.get('fault_edges')}, cut_distance_lambda={lam}"
        if isinstance(lam, int) and lam > 0:
            uniq_r = (lam - 1) // 2
            blind = f"Uniqueness is guaranteed for fault weight w <= {uniq_r} (2w < lambda={lam}). Beyond that guarantee, inspect the actual alternatives."
        else:
            blind = "Uniform shifts phi -> phi + c preserve all edge differences and their bounds"
        return mech, meas, blind

    if kind == "integer_matrix":
        da = answer.get("double_annihilator_dim", {}) if isinstance(answer.get("double_annihilator_dim"), Mapping) else {}
        rank_m = answer.get("rank", 0)
        cols_m = da.get("cols", 0)
        ker_m = da.get("dim_ker_A", max(0, cols_m - rank_m))
        tor = answer.get("torsion", ())
        mech = f"Exact Z Smith Normal Form (U*A*V = D) + Q-LLL basis + stretch/curl + Faddeev-Leverrier inertia (rank={rank_m}, cols={cols_m})"
        meas = f"invariant_factors={answer.get('invariant_factors')}, torsion={tor}, dim_ker={ker_m}"
        blind = f"Exact nullspace kernel has dimension {ker_m} (vectors in ker(A) map to 0); non-integral rescalings lie outside Z-lattice torsion"
        return mech, meas, blind

    if kind == "timing_stream":
        motion = answer.get("final_result", answer)["motion_commutator_ledger"]
        if "timing_period" in motion:
            return (
                "Subtract each appointment number times the period from its arrival. Half the range is the least bound.",
                f"Appointments {list(motion['timing_appointments'])}. Signed turns {list(motion['timing_un_full_turn_slips'])}.",
                "A turn relative to the first event does not prove an appointment was missed.",
            )
        return ("Check each supplied observation at its own index.",
                ", ".join(motion["timing_observations"]),
                "A mask cannot determine the signed lane errors. A single epoch cannot establish order.")
    if kind == "timing_sequence":
        best = answer["free_clock"]
        return (
            "Sum each gap minus the period from event 0. Round the sum in periods to the nearest integer, taking the larger at a tie.",
            f"At the selected period {answer['nominal_step_period']} the least bound is {answer['minimum_jitter_bound']}. "
            f"Across positive periods it is {best['infimum']} at period {best['period']}. "
            + _repeat_finding(answer["last_error"]),
            "These bounds use consecutive appointments. Other numberings can change both the turn count and the least bound.",
        )
    if kind == "rational_recurrence_sequence":
        n_samp = int(answer.get("sample_count", 0) or 0)
        max_ord = max(0, (n_samp - 1) // 2)
        rec = answer.get("minimal_recurrence")
        mech = f"Rational Hankel/RREF recurrence (N={n_samp})"
        meas = (
            f"recurrence_order={rec.get('order') if isinstance(rec, Mapping) else None}, "
            f"residual_span={_fmt_val(v_un)}"
        )
        blind = f"Overdetermined Hankel identification is bounded by order d <= {max_ord} on N={n_samp} samples; perturbations beyond sample prefix are unseen"
        return mech, meas, blind

    if kind in ("weights_protection", "safetensors_bf16_audit"):
        mech = "Wind13 reconstructs the BF16 words. A separate partner block supplies the checks for the repair example."
        meas = f"raw={_fmt_val(whole)}B, Wind13 payload={_fmt_val(v_for)}B, bit_exact={answer.get('wind13_bit_exact')}"
        blind = "The repair comparison begins with the encoded block. Encoding can change the two low bits of each supplied weight."
        return mech, meas, blind

    if kind == "certified_interval":
        mech = f"Exact rational interval enclosure {answer.get('interval')} tested strictly against threshold {_fmt_val(answer.get('threshold'))}"
        meas = f"status={answer.get('status')}, max_error={_fmt_val(answer.get('max_error'))}, truncation_misleads={answer.get('truncation_misleads')}"
        blind = f"Guarantee holds strictly for true error |err| <= {_fmt_val(answer.get('max_error'))}; errors exceeding that certified bound invalidate the sign"
        return mech, meas, blind

    if kind == "binary_diff_localizer":
        mech = f"Associative Mersenne-61 rolling-hash dichotomy over {answer.get('left_bytes')}B vs {answer.get('right_bytes')}B"
        meas = f"identical={answer.get('identical')}, differing_count={answer.get('differing_count')}, xor_hash_residual={_fmt_val(v_un)}"
        blind = "Requires both baseline and suspect copies; single-copy corruption without a baseline requires an ECC code (SECDED / RRNS CRT)"
        return mech, meas, blind

    if kind in ("table_scope_compare", "scope_enlargement_compare"):
        mech = f"Exact key-fiber determination audit ({answer.get('tested_rule')}) across {answer.get('rows_before_after')} rows"
        meas = f"clean_rows={answer.get('rows_clean')}, conflicting_rows={answer.get('rows_conflicting')}, rule_preserved={answer.get('rule_preserved')}"
        blind = "Tracks collisions on the tested key->target fiber; mutations that alter non-key/non-target columns without colliding keys pass unchanged"
        return mech, meas, blind

    mech = f"Exact Z/Q relational balance via {prov} (algebra={alg}, unit={unit})"
    meas = f"whole={_fmt_val(whole)}, view={_fmt_val(v_for)}, lift={_fmt_val(v_aft)}, residual={_fmt_val(v_un)} ({pers})"
    blind = f"Scoped strictly to observed packet carrier ({alg}, {unit}); variables or perturbations outside this observation fiber are unobserved"
    return mech, meas, blind


def _build_method_card(
    *,
    kind: str,
    answer: Mapping[str, Any],
    packet: Mapping[str, Any],
    naive_trap: str,
    details: Optional[Mapping[str, Any]] = None,
    override: Optional[Mapping[str, Any]] = None,
) -> dict[str, Any]:
    mech, meas, blind = _derive_method_from_evidence(
        kind=kind,
        answer=answer,
        packet=packet,
        details=details,
        naive_trap=naive_trap,
    )
    card: dict[str, Any] = {
        "mechanism": mech,
        "what_it_measures": meas,
        "what_it_is_blind_to": blind,
        "hand_check_witness": None,
        "failing_twin": naive_trap,
    }
    if override:
        for k, v in override.items():
            if v is not None:
                card[k] = v
    if card["hand_check_witness"] is None:
        # Auto-derive a concise hand-checkable witness from key answer fields when available
        for wk in (
            "first_conflict_witness",
            "ut2_minimal_counterexample",
            "fault_values",
            "bound_violations",
            "rational_solution",
            "minimal_recurrence",
            "differing_offsets",
            "simpson_reversals",
        ):
            val = answer.get(wk)
            if val:
                card["hand_check_witness"] = {wk: val}
                break
    return card


class InspectionReport(dict):
    """Dictionary-compatible adaptive inspection result with domain-selectable `.in_domain()`, `.summary()`, & `.explain()`."""

    def in_domain(self, domain: str) -> "InspectionReport":
        """Return a shallow copy of this report re-labeled using the requested domain terminology."""
        norm = normalize_domain_name(domain)
        pkt = self.get("packet", {})
        dv_old = self.get("domain_view") if isinstance(self.get("domain_view"), Mapping) else {}
        raw_hl = str(dv_old.get("raw_headline") or self.get("headline") or "")
        base_title = str(self.get("title") or "")
        eff_dom, dv_new = _build_domain_view(
            kind=str(self.get("kind", "")),
            packet=pkt if isinstance(pkt, Mapping) else {},
            raw_headline=raw_hl,
            domain=norm,
            base_title=base_title,
        )
        copy_rep = InspectionReport(dict(self))
        copy_rep["domain"] = eff_dom
        copy_rep["domain_view"] = dv_new
        copy_rep["headline"] = dv_new["adapted_headline"]
        if dv_new.get("adapted_title") and norm != "auto":
            copy_rep["domain_adapted_title"] = dv_new["adapted_title"]
        return copy_rep

    def cross_domain_map(self, concept: Optional[str] = None) -> dict[str, Any]:
        """Map concepts from this report across all supported domains relative to each other."""
        return map_domains(concept)

    def explain(self, *, domain: Optional[str] = None) -> str:
        """Render the full glass-box report: exact method, blind spots, hand-check witness, and untruncated answer."""
        return self.summary(domain=domain, explain=True)

    def summary(self, *, domain: Optional[str] = None, explain: bool = False) -> str:
        rep = self.in_domain(domain) if domain is not None else self
        lines: list[str] = []
        dv = rep.get("domain_view") if isinstance(rep.get("domain_view"), Mapping) else None
        title = str(
            rep.get("domain_adapted_title")
            or (dv.get("adapted_title") if (dv and domain is not None) else None)
            or rep.get("title")
            or rep.get("kind")
            or "PRCT Inspection"
        ).strip()
        lines.append(f"[{title}]")
        if dv:
            lines.append(f"  Domain        : {dv.get('domain_title')} ({dv.get('active_domain')})")
            if dv.get("status_label"):
                lines.append(f"  Status        : {dv.get('status_label')}")
        if rep.get("headline"):
            lines.append(f"  Finding       : {rep['headline']}")
        if rep.get("naive_trap"):
            lines.append(f"  Naive trap    : {rep['naive_trap']}")
        meth = rep.get("method")
        if isinstance(meth, Mapping) and meth:
            if meth.get("mechanism"):
                lines.append(f"  Method        : {meth['mechanism']}")
            if explain and meth.get("what_it_measures"):
                lines.append(f"  Measures (FOR): {meth['what_it_measures']}")
            if meth.get("what_it_is_blind_to"):
                lines.append(f"  Blind to (UN) : {meth['what_it_is_blind_to']}")
            if explain and meth.get("hand_check_witness") is not None:
                lines.append(f"  Check witness : {_fmt_val(meth['hand_check_witness'], full=True)}")
        ans = rep.get("answer")
        if isinstance(ans, Mapping) and ans:
            lines.append("  Exact answer  :")
            for k, v in ans.items():
                lines.append(f"    - {k}: {_fmt_val(v, full=explain)}")
        elif ans is not None:
            lines.append(f"  Exact answer  : {_fmt_val(ans, full=explain)}")
        pkt = rep.get("packet")
        if isinstance(pkt, Mapping) and pkt:
            bal_str = (
                str(dv["balance_labeled"])
                if dv and dv.get("balance_labeled")
                else format_balance_for_domain(pkt, str(rep.get("domain") or "plain"), fmt_fn=_fmt_val)
            )
            unit_s = pkt.get("unit")
            unit_sfx = f" [{unit_s}]" if unit_s and unit_s != "count" else ""
            lines.append(f"  Balance check : {bal_str}{unit_sfx}")
            if pkt.get("interval_cert") is not None:
                lines.append(f"  Interval cert : {pkt['interval_cert']}")
        acts = rep.get("next_actions")
        if isinstance(acts, (list, tuple)) and acts:
            lines.append(f"  Next step     : {acts[0]}")
        return "\n".join(lines)

    def __str__(self) -> str:
        return self.summary()


def _make_report(
    *,
    kind: str,
    title: str,
    headline: str,
    naive_trap: str,
    answer: Mapping[str, Any],
    packet: ObservationPacket | Mapping[str, Any],
    details: Optional[Mapping[str, Any]] = None,
    next_actions: Sequence[str] = (),
    domain: str = "auto",
    target: Any = None,
    method: Optional[Mapping[str, Any]] = None,
) -> InspectionReport:
    pkt_dict = packet.to_dict() if isinstance(packet, ObservationPacket) else dict(packet)
    if kind == "timing_stream":
        title = "Timing evidence"
        naive_trap = "The calculation can finish even when the observations exclude every allowed clock."
    eff_dom, dom_view = _build_domain_view(
        kind=kind,
        packet=pkt_dict,
        raw_headline=headline,
        domain=domain,
        target=target,
        base_title=title,
    )
    method_card = _build_method_card(
        kind=kind,
        answer=answer,
        packet=pkt_dict,
        naive_trap=naive_trap,
        details=details,
        override=method,
    )
    out_d: dict[str, Any] = {
        "kind": kind,
        "title": title,
        "headline": dom_view["adapted_headline"],
        "domain": eff_dom,
        "domain_view": dom_view,
        "naive_trap": naive_trap,
        "method": method_card,
        "answer": dict(answer),
        "packet": pkt_dict,
        "details": dict(details or {}),
        "next_actions": tuple(next_actions),
        "double_entry_verified": bool(pkt_dict.get("double_entry_verified", False)),
    }
    if normalize_domain_name(domain) != "auto" and dom_view.get("adapted_title"):
        out_d["domain_adapted_title"] = dom_view["adapted_title"]
    return InspectionReport(out_d)


def _to_exact_q(val: Any, label: str = "value") -> Fraction:
    if isinstance(val, bool):
        raise PRCTInputError(f"{label} cannot be bool")
    if isinstance(val, (int, Fraction)):
        return Fraction(val)
    if isinstance(val, float):
        return permissive_rational(val)
    if isinstance(val, str):
        return permissive_rational(val.strip())
    raise PRCTInputError(f"cannot parse {label}={val!r} as exact rational")


def _split_equation_lines(text: str) -> list[str]:
    """Split multi-equation strings cleanly across `;`, newlines, or `,` between `=` clauses."""
    chunks: list[str] = []
    for raw_line in re.split(r"[;\n]+", text.strip()):
        ln = raw_line.strip()
        if not ln:
            continue
        if ln.count("=") > 1 and "," in ln:
            sub_parts = [p.strip() for p in ln.split(",") if p.strip()]
            if all("=" in p for p in sub_parts):
                chunks.extend(sub_parts)
                continue
        chunks.append(ln)
    return chunks


_TERM_RE = re.compile(
    r"([+-])?\s*(?:(\d+(?:\.\d+)?(?:/\d+)?)\s*\*?\s*([A-Za-z_][A-Za-z0-9_]*)|([A-Za-z_][A-Za-z0-9_]*)|(\d+(?:\.\d+)?(?:/\d+)?))\s*"
)


def _parse_linear_side(side: str) -> tuple[dict[str, Fraction], Fraction] | None:
    """Strictly parse a linear combination like `2x - 3/4*y + 5`; returns None on nonlinear syntax."""
    s = side.strip()
    if not s:
        return None
    if any(ch in s for ch in ("(", ")", "^")):
        return None
    pos = 0
    coeffs: dict[str, Fraction] = defaultdict(Fraction)
    const = Fraction(0)
    first = True
    while pos < len(s):
        while pos < len(s) and s[pos].isspace():
            pos += 1
        if pos >= len(s):
            break
        m = _TERM_RE.match(s, pos)
        if not m or m.start() != pos:
            return None
        sign_tok, num_var_coef, var_with_coef, bare_var, bare_num = m.groups()
        if not first and sign_tok is None:
            return None
        first = False
        sgn = -1 if sign_tok == "-" else 1
        if var_with_coef is not None:
            c_q = permissive_rational(num_var_coef) * sgn
            coeffs[var_with_coef] += c_q
        elif bare_var is not None:
            coeffs[bare_var] += Fraction(sgn)
        elif bare_num is not None:
            const += permissive_rational(bare_num) * sgn
        else:
            return None
        pos = m.end()
    return dict(coeffs), const


def _try_parse_linear_system(text: str) -> tuple[tuple[str, ...], list[list[Fraction]], list[Fraction]] | None:
    clauses = _split_equation_lines(text)
    if not clauses or any(cl.count("=") != 1 for cl in clauses):
        return None
    parsed: list[tuple[dict[str, Fraction], Fraction]] = []
    var_order: list[str] = []
    seen_vars: set[str] = set()
    for cl in clauses:
        lhs_s, rhs_s = cl.split("=", 1)
        p_lhs = _parse_linear_side(lhs_s)
        p_rhs = _parse_linear_side(rhs_s)
        if p_lhs is None or p_rhs is None:
            return None
        l_c, l_k = p_lhs
        r_c, r_k = p_rhs
        row_c: dict[str, Fraction] = defaultdict(Fraction)
        for v, q in l_c.items():
            row_c[v] += q
        for v, q in r_c.items():
            row_c[v] -= q
        for v in list(l_c.keys()) + list(r_c.keys()):
            if v not in seen_vars:
                seen_vars.add(v)
                var_order.append(v)
        parsed.append((row_c, r_k - l_k))
    if not var_order:
        var_order = ["x"]
    A_q = [[rc.get(v, Fraction(0)) for v in var_order] for rc, _ in parsed]
    b_q = [rhs_val for _, rhs_val in parsed]
    return tuple(var_order), A_q, b_q


def solve(problem: Any, rhs: Optional[Sequence[Any]] = None, *, domain: str = "auto") -> InspectionReport:
    """Solve linear equations/matrices over BOTH Q and Z (catching mod-d torsion) or scalar equations.

    Accepts:
      - Human equation strings: `"2x + 4y = 1; 6y = 6"`, `"x + 1/7*x = 19"`, `"(3x+2)/(2x-5) = 25/4"`
      - Matrix + RHS vector: `solve([[2, 4], [0, 6]], [1, 6])`
    """
    var_names: tuple[str, ...]
    A_q: list[list[Fraction]]
    b_q: list[Fraction]

    if isinstance(problem, str) and rhs is None:
        sys_parsed = _try_parse_linear_system(problem)
        if sys_parsed is None:
            # Delegate scalar nonlinear / Mobius / power equation to egyptian_aha_inline
            aha = egyptian_aha_inline(problem)
            sol = aha.get("aha_solution", aha.get("positive_root", aha.get("value")))
            rem = aha.get("trial_residual_gap", aha.get("residual_0_what_is_left", Fraction(0)))
            sol_q = exact_rational(sol, "solution") if isinstance(sol, (int, Fraction)) else Fraction(0)
            pkt = ObservationPacket(
                whole=sol_q,
                view_for=sol_q,
                lift_aft=Fraction(0),
                residual_un=Fraction(0),
                carrier_kind=CarrierKind.ORDERED,
                persistence=Persistence.CLOSED,
                recomposed_exact=True,
                minimal_discriminator="Exact rational solver without premature decimal rounding",
                provenance="workbench.solve (scalar)",
                algebra_law="additive",
                unit="value",
            )
            return _make_report(
                kind="scalar_equation",
                title="Exact Equation Solver",
                headline=f"Exact rational solution x = {_fmt_val(sol)}.",
                naive_trap="Floating-point solvers round recurring rationals; cross-ratio / LCM heap keeps denominators exact.",
                answer={"solution": sol, "trial_residual": rem, "details": aha.get("kind", "scalar")},
                packet=pkt,
                details=aha, domain=domain,
            )
        var_names, A_q, b_q = sys_parsed
    else:
        if isinstance(problem, tuple) and len(problem) == 2 and rhs is None:
            A_raw, b_raw = problem
        elif isinstance(problem, Mapping) and "A" in problem and "b" in problem:
            A_raw, b_raw = problem["A"], problem["b"]
        elif rhs is not None:
            A_raw, b_raw = problem, rhs
        else:
            raise PRCTInputError("solve() expects an equation string, `(A, b)`, or `A` with `rhs=b`")
        r_cnt = len(A_raw)
        if r_cnt == 0 or not len(A_raw[0]):
            raise PRCTInputError("matrix A must be non-empty")
        c_cnt = len(A_raw[0])
        if any(len(row) != c_cnt for row in A_raw):
            raise PRCTInputError("matrix rows must have uniform width")
        if len(b_raw) != r_cnt:
            raise PRCTInputError("rhs length must match matrix row count")
        A_q = [[_to_exact_q(v, "A") for v in row] for row in A_raw]
        b_q = [_to_exact_q(v, "b") for v in b_raw]
        var_names = tuple(f"x{i + 1}" for i in range(c_cnt))

    m_rows = len(A_q)
    n_vars = len(var_names)

    # Exact rational solution via _core.rref_fraction(A_q, b_q)
    rref_out = rref_fraction(A_q, b_q, strict_rational=True)
    q_consistent = rref_out["status"] != "incompatible"
    q_rank = int(rref_out["rank"])
    q_part: Optional[dict[str, Fraction]] = None
    q_nullspace: list[dict[str, Fraction]] = []
    if q_consistent and rref_out["particular"] is not None:
        part = rref_out["particular"]
        q_part = {var_names[j]: part[j] for j in range(n_vars)}
        for nvec in rref_out["nullspace_basis"]:
            q_nullspace.append({var_names[j]: nvec[j] for j in range(n_vars)})

    # Exact integer Smith Normal Form & torsion analysis (clear denominators first)
    row_scales = [
        _lcm_ints([q.denominator for q in A_q[i]] + [b_q[i].denominator])
        for i in range(m_rows)
    ]
    A_z = [[int((A_q[i][j] * row_scales[i])) for j in range(n_vars)] for i in range(m_rows)]
    b_z = [int((b_q[i] * row_scales[i])) for i in range(m_rows)]
    z_res = solve_diophantine_Z(A_z, b_z)
    snf = z_res["snf"]
    z_solvable = bool(z_res["solvable"])

    if not q_consistent:
        headline = "Inconsistent system: no solution exists over Q or Z."
        naive_trap = "Regularized least-squares invents a minimum-norm vector hiding exact contradiction `0 = nonzero`."
        pers = Persistence.INCOMPATIBLE
        ok_recomp = False
        sol_summary: dict[str, Any] = {
            "solvable_over_Q": False,
            "solvable_over_Z": False,
            "inconsistency_certificate": rref_out["incompatibility_certificate"],
            "invariant_factors_Z": snf["invariant_factors"],
        }
        for_v, aft_v, un_v = Fraction(q_rank), Fraction(0), Fraction(m_rows - q_rank)
    elif z_solvable:
        z_part = {var_names[j]: z_res["particular_solution_Z"][j] for j in range(n_vars)}
        if q_nullspace:
            headline = f"Solvable over BOTH Q and Z (parametric family with dim(kernel) = {len(q_nullspace)})."
        else:
            headline = f"Unique exact solution over BOTH Q and Z: {_fmt_val(z_part)}."
        naive_trap = "Standard floating-point Gaussian elimination loses exact integer lattice structure on near-singular bases."
        pers = Persistence.CLOSED
        ok_recomp = True
        sol_summary = {
            "solvable_over_Q": True,
            "solvable_over_Z": True,
            "rational_solution": q_part,
            "integer_solution": z_part,
            "free_dimensions": len(q_nullspace),
            "integer_kernel_basis": z_res["kernel_basis_Z"],
            "invariant_factors_Z": snf["invariant_factors"],
        }
        for_v, aft_v, un_v = Fraction(q_rank), Fraction(0), Fraction(m_rows - q_rank)
    else:
        # Classic Q vs Z torsion split!
        t_mod = z_res.get("torsion_modulus", 0)
        q_desc = _fmt_val(q_part) if len(q_nullspace) == 0 else f"{_fmt_val(q_part)} + nullspace({len(q_nullspace)}D)"
        headline = (
            f"Rational solution exists ({q_desc}), cleanly blocked over Z by mod-{t_mod} torsion."
        )
        naive_trap = (
            f"Solvers over R/Q succeed silently (`{q_desc}`), hiding that an integral combination makes "
            f"LHS divisible by {t_mod} while RHS gives {z_res.get('obstruction_value')}."
        )
        pers = Persistence.INCOMPATIBLE
        ok_recomp = False
        sol_summary = {
            "solvable_over_Q": True,
            "solvable_over_Z": False,
            "rational_solution": q_part,
            "obstruction_kind": z_res.get("obstruction_kind"),
            "torsion_modulus": t_mod,
            "obstruction_combination": z_res.get("obstruction_vector"),
            "obstruction_rhs_value": z_res.get("obstruction_value"),
            "invariant_factors_Z": snf["invariant_factors"],
        }
        tor_cnt = len(snf["torsion_factors"])
        snf_rank = snf["rank"]
        for_v = Fraction(snf_rank - tor_cnt)
        aft_v = Fraction(tor_cnt)
        un_v = Fraction(m_rows - snf_rank)

    pkt = ObservationPacket(
        whole=Fraction(m_rows),
        view_for=for_v,
        lift_aft=aft_v,
        residual_un=un_v,
        carrier_kind=CarrierKind.ORDERED,
        persistence=pers,
        recomposed_exact=ok_recomp,
        minimal_discriminator=headline,
        provenance="workbench.solve",
        algebra_law="additive",
        unit="equations",
    )
    return _make_report(
        kind="linear_system_QZ",
        title="Exact Linear & Integer Torsion Solver",
        headline=headline,
        naive_trap=naive_trap,
        answer=sol_summary,
        packet=pkt,
        details={"variables": var_names, "rational": rref_out, "integer_diophantine": z_res},
        domain=domain, next_actions=(f"smith_normal_form_Z({A_z})",),
    )


def _pick_binary_or_first_two(vals: Sequence[Any], first: Any = None, second: Any = None) -> tuple[Any, Any]:
    """Select meaningful positive/baseline pair from distinct column values."""
    uniq = []
    seen = set()
    for v in vals:
        if isinstance(v, tuple) and v and v[0] in ("null", "bound"):
            continue
        k = typed_reading_key(v)
        if k not in seen:
            seen.add(k)
            uniq.append(v)
    if first is not None or second is not None:
        for choice in (first, second):
            if choice is not None and typed_reading_key(choice) not in seen:
                raise PRCTInputError(f"requested treatment or control {choice!r} is absent")
        if first is not None and second is not None:
            if typed_reading_key(first) == typed_reading_key(second):
                raise PRCTInputError("treatment and control must be distinct")
            return first, second
        supplied = first if first is not None else second
        others = [v for v in uniq if typed_reading_key(v) != typed_reading_key(supplied)]
        if len(others) != 1:
            raise PRCTInputError("specify both treatment and control when the other group is ambiguous or absent")
        return (first, others[0]) if first is not None else (others[0], second)
    if len(uniq) < 2:
        raise PRCTInputError("column must have at least 2 distinct non-null values")
    if any(type(v) is bool and v is True for v in uniq) and any(type(v) is bool and v is False for v in uniq):
        return True, False
    one = next((v for v in uniq if type(v) is not bool and v == 1), None)
    zero = next((v for v in uniq if type(v) is not bool and v == 0), None)
    if one is not None and zero is not None:
        return one, zero
    return uniq[0], uniq[1]


def _compute_do_for_confounders(
    rows: Sequence[Mapping[str, Any]],
    treatment: str,
    outcome: str,
    confounders: Sequence[str],
    treat_val: Any,
    ctrl_val: Any,
    out_val: Any,
) -> dict[str, Any]:
    """Compute exact observational vs backdoor `do`-intervention probabilities from raw rows."""
    joint: dict[tuple[Any, Any, Any], Fraction] = defaultdict(Fraction)
    strata_counts: dict[Any, dict[str, int]] = defaultdict(lambda: {"n_treat": 0, "y_treat": 0, "n_ctrl": 0, "y_ctrl": 0})
    strata_values = {}
    missing_stratum_rows = 0
    obs_n_t = obs_y_t = obs_n_c = obs_y_c = 0
    treat_key, ctrl_key, outcome_key = map(typed_reading_key, (treat_val, ctrl_val, out_val))
    for row in rows:
        xv = typed_reading_key(row[treatment])
        yv = typed_reading_key(row[outcome])
        if xv != treat_key and xv != ctrl_key:
            continue
        fields = tuple(row[c] for c in confounders)
        if any(isinstance(v, tuple) and v[:1] == ("null",) for v in fields):
            missing_stratum_rows += 1
        value = fields if len(fields) > 1 else fields[0]
        zv = typed_reading_key(value)
        strata_values[zv] = value
        x_key = "TREAT" if xv == treat_key else "CTRL"
        y_key = "POS" if yv == outcome_key else "NEG"
        joint[(zv, x_key, y_key)] += Fraction(1)
        if x_key == "TREAT":
            obs_n_t += 1
            strata_counts[zv]["n_treat"] += 1
            if y_key == "POS":
                obs_y_t += 1
                strata_counts[zv]["y_treat"] += 1
        else:
            obs_n_c += 1
            strata_counts[zv]["n_ctrl"] += 1
            if y_key == "POS":
                obs_y_c += 1
                strata_counts[zv]["y_ctrl"] += 1

    if obs_n_t == 0 or obs_n_c == 0:
        raise PRCTInputError(f"both treatment={treat_val!r} and control={ctrl_val!r} must occur")

    # Verify positivity before delegating to InformationAndCausationEngine
    zs = {k[0] for k in joint}
    missing_positivity = [
        z for z in zs
        if (joint.get((z, "TREAT", "POS"), 0) + joint.get((z, "TREAT", "NEG"), 0)) == 0
        or (joint.get((z, "CTRL", "POS"), 0) + joint.get((z, "CTRL", "NEG"), 0)) == 0
    ]
    if missing_positivity:
        missing = [strata_values[z] for z in sorted(missing_positivity, key=repr)]
        raise PRCTInputError(f"positivity violated at confounder strata {missing[:3]!r}")

    res_t = InformationAndCausationEngine.structural_causal_do_intervention(joint, "TREAT", "POS")
    res_c = InformationAndCausationEngine.structural_causal_do_intervention(joint, "CTRL", "POS")
    obs_diff = res_t["obs_P_y_given_x"] - res_c["obs_P_y_given_x"]
    do_diff = res_t["do_P_y_given_do_x"] - res_c["do_P_y_given_do_x"]
    simpson_reversal = (obs_diff > 0 and do_diff < 0) or (obs_diff < 0 and do_diff > 0)
    labels = {z: str(value) for z, value in strata_values.items()}
    if len(set(labels.values())) != len(labels):
        # JSON object keys are strings. Keep labels distinct even for 0 and "0".
        labels = {z: repr(z) for z in strata_values}
    per_stratum = {
        labels[z]: {
            "treat_rate": Fraction(d["y_treat"], d["n_treat"]),
            "ctrl_rate": Fraction(d["y_ctrl"], d["n_ctrl"]),
            "n_treat": d["n_treat"],
            "n_ctrl": d["n_ctrl"],
        }
        for z, d in sorted(strata_counts.items(), key=lambda kv: repr(kv[0]))
    }
    return {
        "confounders": tuple(confounders),
        "obs_treat": res_t["obs_P_y_given_x"],
        "obs_ctrl": res_c["obs_P_y_given_x"],
        "obs_diff": obs_diff,
        "do_treat": res_t["do_P_y_given_do_x"],
        "do_ctrl": res_c["do_P_y_given_do_x"],
        "do_diff": do_diff,
        "confounding_shift": do_diff - obs_diff,
        "simpson_reversal": simpson_reversal,
        "per_stratum": per_stratum,
        "rows_used": obs_n_t + obs_n_c,
        "missing_stratum_rows": missing_stratum_rows,
    }


def causal_effect(
    source: Any,
    treatment: str,
    outcome: str,
    confounders: str | Sequence[str] | None = None,
    *,
    treat_val: Any = None,
    control_val: Any = None,
    outcome_val: Any = None, domain: str = "auto",
) -> InspectionReport:
    """Compare pooled rates with stratum-standardized rates in CSV, JSON or row dictionaries.

    An explicit adjustment requires both groups in every admitted stratum.
    Automatic selection compares eligible columns individually. With two to six
    candidates and no individual reversal, it also tries pairs. Among supported
    adjustments, reversals take precedence, then the absolute change in the gap.
    All supported comparisons are available in details["scanned_confounders"].
    With no supported adjustment the result reports the pooled comparison alone.
    Missing outcomes in either selected group leave the pooled gap undetermined.
    The input error reports its attainable endpoints with both group sizes retained.
    Interpreting a standardized contrast as an intervention requires a justified adjustment set.
    """
    df_rows = _coerce_external_dataframe(source)
    if df_rows is not None:
        scene = PreparedScene.from_any(df_rows)
    else:
        scene = source if isinstance(source, PreparedScene) else PreparedScene.from_any(
            Path(source) if isinstance(source, str) and Path(source).is_file() else source
        )
    if treatment not in scene.col_index:
        raise PRCTInputError(f"unknown treatment column {treatment!r}; available={scene.cols}")
    if outcome not in scene.col_index:
        raise PRCTInputError(f"unknown outcome column {outcome!r}; available={scene.cols}")

    row_dicts = [{scene.cols[j]: row[j] for j in range(scene.n_cols)} for row in scene.rows]
    t_vals = [r[treatment] for r in row_dicts]
    tv, cv = _pick_binary_or_first_two(t_vals, treat_val, control_val)
    groups = {typed_reading_key(tv): [], typed_reading_key(cv): []}
    y_vals = []
    for row in row_dicts:
        group = typed_reading_key(row[treatment])
        if group in groups:
            groups[group].append(row[outcome])
            y_vals.append(row[outcome])
    ov = outcome_val
    if ov is None:
        try:
            ov = _pick_binary_or_first_two(y_vals)[0]
        except PRCTInputError as exc:
            raise PRCTInputError("specify outcome_val (--outcome-value) with fewer than two observed outcome levels in the selected groups") from exc

    if isinstance(ov, tuple) and ov[:1] == ("null",):
        raise PRCTInputError("select an observed outcome value instead of a missing-data marker")

    # An unobserved outcome can match the chosen event or miss it. Keep it
    # in its group's denominator and show the attainable pooled endpoints.
    if any(isinstance(v, tuple) and v[:1] == ("null",) for v in y_vals):
        event_key = typed_reading_key(ov)
        intervals = []
        for values in groups.values():
            missing = sum(isinstance(v, tuple) and v[:1] == ("null",) for v in values)
            matches = sum(typed_reading_key(v) == event_key for v in values)
            intervals.append((Fraction(matches, len(values)), Fraction(matches + missing, len(values))))
        (t_lo, t_hi), (c_lo, c_hi) = intervals
        raise PRCTInputError(f"unobserved outcomes in the selected groups: pooled gap ranges "
                             f"from {t_lo - c_hi} to {t_hi - c_lo} across their completions")

    candidates: list[tuple[str, ...]] = []
    if confounders is not None:
        confs = (confounders,) if isinstance(confounders, str) else tuple(confounders)
        for c in confs:
            if c not in scene.col_index:
                raise PRCTInputError(f"unknown confounder column {c!r}")
        if confs:
            candidates.append(confs)
    else:
        col_roles = scene.classify_columns()
        for c in scene.cols:
            if c in (treatment, outcome):
                continue
            info = col_roles[c]
            if info["distinct_values"] >= 2 and info["distinct_values"] <= max(2, scene.n_rows // 2):
                candidates.append((c,))

    scanned: list[dict[str, Any]] = []
    unavailable = []
    for conf_tuple in candidates:
        try:
            r_c = _compute_do_for_confounders(row_dicts, treatment, outcome, conf_tuple, tv, cv, ov)
            scanned.append(r_c)
        except PRCTInputError as exc:
            if confounders is not None:
                raise
            unavailable.append({"confounders": conf_tuple, "reason": str(exc)})
    if confounders is None and 2 <= len(candidates) <= 6 and not any(r["simpson_reversal"] for r in scanned):
        for (c1,), (c2,) in combinations(candidates, 2):
            try:
                r_pair = _compute_do_for_confounders(row_dicts, treatment, outcome, (c1, c2), tv, cv, ov)
                scanned.append(r_pair)
            except PRCTInputError as exc:
                unavailable.append({"confounders": (c1, c2), "reason": str(exc)})

    best_res = max(scanned, default=None,
                   key=lambda r: (r["simpson_reversal"], abs(r["confounding_shift"])))
    if best_res is None:
        # Pure observational slice (no valid discrete confounder with positivity)
        treat_key, ctrl_key, outcome_key = map(typed_reading_key, (tv, cv, ov))
        obs_t = [r for r in row_dicts if typed_reading_key(r[treatment]) == treat_key]
        obs_c = [r for r in row_dicts if typed_reading_key(r[treatment]) == ctrl_key]
        if not obs_t or not obs_c:
            raise PRCTInputError(f"both treatment={tv!r} and control={cv!r} must occur")
        p_t = Fraction(sum(typed_reading_key(r[outcome]) == outcome_key for r in obs_t), len(obs_t))
        p_c = Fraction(sum(typed_reading_key(r[outcome]) == outcome_key for r in obs_c), len(obs_c))
        best_res = {
            "confounders": (),
            "obs_treat": p_t,
            "obs_ctrl": p_c,
            "obs_diff": p_t - p_c,
            "do_treat": None,
            "do_ctrl": None,
            "do_diff": None,
            "confounding_shift": None,
            "simpson_reversal": None,
            "per_stratum": {},
            "rows_used": len(obs_t) + len(obs_c),
        }

    rev = best_res["simpson_reversal"]
    confs_lbl = ", ".join(best_res["confounders"]) or "none"
    if rev is None:
        headline = f"Pooled gap {_fmt_val(best_res['obs_diff'])}. No adjusted comparison available."
        naive_trap = "Both groups occur in the pooled data. This alone supplies no within-stratum comparison."
        pers = Persistence.DISPLACEABLE
    elif rev:
        headline = (
            f"SIMPSON'S REVERSAL via [{confs_lbl}]: observational gap {_fmt_val(best_res['obs_diff'])} "
            f"flips to adjusted gap {_fmt_val(best_res['do_diff'])}."
        )
        naive_trap = (
            f"Pooling raw outcomes sees P({outcome}={ov}|{treatment}={tv})={_fmt_val(best_res['obs_treat'])} vs "
            f"{_fmt_val(best_res['obs_ctrl'])}; conditioning on [{confs_lbl}] reverses the conclusion cleanly."
        )
        pers = Persistence.DISPLACEABLE
    elif best_res["confounding_shift"] != 0:
        headline = (
            f"Adjusted gap on [{confs_lbl}]: {_fmt_val(best_res['do_diff'])} "
            f"(observational was {_fmt_val(best_res['obs_diff'])})."
        )
        naive_trap = f"Standardizing on [{confs_lbl}] changes the pooled gap by {_fmt_val(best_res['confounding_shift'])}."
        pers = Persistence.DISPLACEABLE
    else:
        headline = f"Pooled and adjusted gaps agree on [{confs_lbl}] at {_fmt_val(best_res['do_diff'])}."
        naive_trap = "Observational and backdoor-adjusted effects coincide on tested discrete strata."
        pers = Persistence.CLOSED

    if best_res.get("missing_stratum_rows"):
        headline += (f" Grouping uses recorded missing-value markers on "
                     f"{best_res['missing_stratum_rows']} rows.")
        naive_trap = ("The standardized rates describe the recorded groups. Assigning the unknown "
                      "memberships to underlying groups can change the contrast.")
        pers = Persistence.DISPLACEABLE

    reported_rate = best_res["obs_treat"] if rev is None else best_res["do_treat"]
    pkt = ObservationPacket(
        whole=reported_rate,
        view_for=best_res["obs_treat"],
        lift_aft=reported_rate - best_res["obs_treat"],
        residual_un=Fraction(0),
        carrier_kind=CarrierKind.MIXED,
        persistence=pers,
        recomposed_exact=True,
        minimal_discriminator=headline,
        provenance="workbench.causal_effect",
        algebra_law="additive",
        unit="prob",
    )
    return _make_report(
        kind="causal_do_analysis",
        title="Causal Effect & Simpson Confounder Audit",
        headline=headline,
        naive_trap=naive_trap,
        answer={
            "treatment": f"{treatment} ({tv} vs {cv})",
            "outcome": f"{outcome} == {ov}",
            "confounder_used": confs_lbl,
            "obs_P_treat_vs_ctrl": f"{_fmt_val(best_res['obs_treat'])} vs {_fmt_val(best_res['obs_ctrl'])} (diff={_fmt_val(best_res['obs_diff'])})",
            "causal_do_treat_vs_ctrl": None if rev is None else f"{_fmt_val(best_res['do_treat'])} vs {_fmt_val(best_res['do_ctrl'])} (diff={_fmt_val(best_res['do_diff'])})",
            "simpson_reversal": rev,
            "per_stratum_rates": best_res["per_stratum"],
        },
        packet=pkt,
        details={"best": best_res, "scanned_confounders": scanned, "unavailable_adjustments": unavailable}, domain=domain,
    )


def check_interval(
    estimate: Any,
    max_error: Any,
    threshold: Any = 0, domain: str = "auto",
) -> InspectionReport:
    """Check whether `estimate +- max_error` strictly clears `threshold` or hits a truncation trap."""
    est_q = _to_exact_q(estimate, "estimate")
    err_q = abs(_to_exact_q(max_error, "max_error"))
    thr_q = _to_exact_q(threshold, "threshold")
    res = CertifiedCompletionEngine.archimedean_truncation_audit(est_q, err_q, thr_q)
    iv: CertifiedInterval = res["enclosure"]
    st = res["separation_status"]
    if st in ("POSITIVE", "NEGATIVE", "ZERO"):
        headline = f"CERTIFIED {st}: whole interval [{_fmt_val(iv.lo)}, {_fmt_val(iv.hi)}] cleanly avoids ambiguity vs threshold {_fmt_val(thr_q)}."
        naive_trap = "Early truncation matches exact certified ordering here because remainder bound cannot cross the threshold."
        pers = Persistence.CLOSED
    else:
        headline = f"TRUNCATION TRAP (AMBIGUOUS): naive estimate says {'>' if est_q > thr_q else '<='} {_fmt_val(thr_q)}, but true value can fall anywhere in [{_fmt_val(iv.lo)}, {_fmt_val(iv.hi)}]."
        naive_trap = "Point truncation flips inequality sign before remainder tail is narrowed."
        pers = Persistence.DISPLACEABLE

    pkt = ObservationPacket(
        whole=iv.hi,
        view_for=est_q,
        lift_aft=iv.hi - est_q,
        residual_un=Fraction(0),
        carrier_kind=CarrierKind.ORDERED,
        persistence=pers,
        recomposed_exact=(pers == Persistence.CLOSED),
        minimal_discriminator=headline,
        provenance="workbench.check_interval",
        algebra_law="additive",
        unit="value",
        interval_cert=iv,
    )
    return _make_report(
        kind="certified_interval", domain=domain,
        title="Certified Truncation & Error-Bound Check",
        headline=headline,
        naive_trap=naive_trap,
        answer={
            "estimate": est_q,
            "max_error": err_q,
            "threshold": thr_q,
            "interval": f"[{_fmt_val(iv.lo)}, {_fmt_val(iv.hi)}]",
            "status": st,
            "truncation_misleads": res["truncation_misleads"],
        },
        packet=pkt,
        details=res,
    )


def _is_safetensors_index_path(source: Any) -> bool:
    if not isinstance(source, (str, Path)):
        return False
    p = Path(source)
    if not p.is_file():
        return False
    low = p.name.lower()
    if low.endswith(".safetensors.index.json"):
        return True
    if low.endswith(".json") and p.stat().st_size <= 8 * 1024 * 1024:
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
            return isinstance(obj, Mapping) and isinstance(obj.get("weight_map"), Mapping)
        except Exception:
            return False
    return False


def scan_safetensors(source: Any, tensor_name: Optional[str] = None) -> dict[str, Any]:
    """Scan `.safetensors` shards or `*.safetensors.index.json` indexes in O(header) RAM via `tw_walk`."""
    if _is_safetensors_index_path(source):
        if tensor_name is not None:
            return SafetensorsBinaryScanner.locate_in_sharded_index(source, tensor_name)
        idx = SafetensorsBinaryScanner.scan_sharded_index(source)
        tensors_all: list[dict[str, Any]] = []
        dtype_counts: Counter[str] = Counter()
        for sh in idx["present_shards"]:
            sub = scan_safetensors(sh["path"])
            for t in sub["tensors"]:
                dtype_counts[t["dtype"]] += 1
                tensors_all.append({**t, "shard": sh["shard"], "shard_path": sh["path"]})
        return {
            "sharded": True,
            "index_path": idx["index_path"],
            "shard_count": idx["shard_count"],
            "present_shards": idx["present_shards"],
            "missing_shards": idx["missing_shards"],
            "all_shards_present": idx["all_shards_present"],
            "total_bytes": idx["total_shard_bytes"],
            "header_bytes": sum(int(s["header_bytes"]) for s in idx["present_shards"]),
            "data_base": idx["present_shards"][0]["header_bytes"] + 8 if idx["present_shards"] else 0,
            "tensor_count": idx["tensor_count"],
            "dtype_counts": dict(dtype_counts),
            "tw_walk_verified": True,
            "tensors": tuple(tensors_all),
        }

    hdr_prefix, hl, total_bytes = SafetensorsBinaryScanner.read_header_bytes(source)

    if tensor_name is not None:
        loc = SafetensorsBinaryScanner.locate(hdr_prefix, tensor_name)
        loc["total_bytes"] = total_bytes
        return {"tensor_name": tensor_name, **loc}

    header_obj = json.loads(hdr_prefix[8 : 8 + hl].decode("utf-8"))
    tensors: list[dict[str, Any]] = []
    dtype_counts_s: Counter[str] = Counter()
    for k, meta in header_obj.items():
        if k == "__metadata__" or not isinstance(meta, Mapping):
            continue
        offs = meta.get("data_offsets", [0, 0])
        dt = str(meta.get("dtype", "?"))
        dtype_counts_s[dt] += 1
        tensors.append({
            "name": k,
            "dtype": dt,
            "shape": tuple(meta.get("shape", ())),
            "abs_off0": 8 + hl + int(offs[0]),
            "abs_off1": 8 + hl + int(offs[1]),
            "byte_len": int(offs[1]) - int(offs[0]),
        })
    tw_verified = True
    if tensors:
        first = tensors[0]
        probe = SafetensorsBinaryScanner.locate(hdr_prefix, first["name"])
        tw_verified = bool(
            probe["found"]
            and probe["abs_off0"] == first["abs_off0"]
            and probe["abs_off1"] == first["abs_off1"]
            and probe["shape"] == first["shape"]
        )
    return {
        "total_bytes": total_bytes,
        "header_bytes": hl,
        "data_base": 8 + hl,
        "tensor_count": len(tensors),
        "dtype_counts": dict(dtype_counts_s),
        "tw_walk_verified": tw_verified,
        "tensors": tuple(tensors),
    }


def audit_safetensors_weights(
    source: Any,
    tensor_name: Optional[str] = None,
    *,
    max_rows: int = 8,
    max_words: int = 512,
    full_tensor: bool = False,
    domain: str = "auto",
) -> InspectionReport:
    """Stream real tensor weights from `.safetensors` or sharded `.safetensors.index.json` files."""
    info = scan_safetensors(source)
    tensors = info["tensors"]
    if not tensors:
        raise PRCTInputError(".safetensors contains zero tensor entries")

    chosen: Optional[dict[str, Any]] = None
    if tensor_name is not None:
        for t in tensors:
            if t["name"] == tensor_name:
                chosen = t
                break
        if chosen is None:
            raise PRCTInputError(f"tensor {tensor_name!r} not found among {len(tensors)} tensors")
    else:
        bf16_list = [t for t in tensors if t["dtype"] == "BF16" and t["byte_len"] >= 2]
        if bf16_list:
            two_d = [t for t in bf16_list if len(t["shape"]) >= 2]
            chosen = two_d[0] if two_d else bf16_list[0]
        else:
            chosen = tensors[0]

    if chosen is None:
        raise PRCTInputError("no candidate safetensors tensor selected")
    eff_source: Any = chosen.get("shard_path", source)
    shape = tuple(chosen["shape"])
    eff_max_words = max(1, chosen["byte_len"] // 2) if full_tensor else max_words
    row_width = int(shape[-1]) if shape and int(shape[-1]) > 0 else 64
    row_width = max(1, min(row_width, eff_max_words))
    dt = chosen["dtype"]

    if dt == "BF16" and chosen["byte_len"] >= 2:
        words = list(
            SafetensorsBinaryScanner.read_tensor_u16_words(
                eff_source,
                chosen["abs_off0"],
                chosen["abs_off1"],
                max_words=eff_max_words,
            )
        )
        if full_tensor:
            pk_info = Wind13Codec.pack_tensor_chunks(words, chunk_size=min(256, max(16, row_width)))
            raw_tot = pk_info["bf16_bytes"]
            packed_sampled_bytes = pk_info["packed_bytes"]
            all_bit_exact = pk_info["all_bit_exact"]
            tiered_fallback_rows = pk_info["tiered_chunks"]
            row_results: list[dict[str, Any]] = [{"chunks": pk_info["chunk_count"], "effective_bpw": pk_info["effective_bpw"]}]
        else:
            row_results = []
            packed_sampled_bytes = 0
            all_bit_exact = True
            tiered_fallback_rows = 0
            for r_i in range(min(max_rows, max(1, (len(words) + row_width - 1) // row_width))):
                chunk = words[r_i * row_width : (r_i + 1) * row_width]
                if not chunk:
                    break
                meas = Wind13Codec.measure_row(chunk)
                if meas["applicable"]:
                    p_bytes = Wind13Codec.pack_row(chunk)
                    unp = Wind13Codec.unpack_row(p_bytes, len(chunk))
                    ok_rt = (unp == tuple(chunk))
                    p_len = len(p_bytes)
                else:
                    part = Wind13Codec.partition_exponent_tiers(chunk)
                    ok_rt = bool(part["all_bit_exact"])
                    p_len = int(part["packed_bytes"])
                    tiered_fallback_rows += 1
                all_bit_exact = all_bit_exact and ok_rt
                packed_sampled_bytes += p_len
                row_results.append({
                    "row": r_i, "words": len(chunk), "span": meas["span"],
                    "raw_bytes": 2 * len(chunk), "wind13_bytes": p_len, "bit_exact": ok_rt,
                })
            raw_tot = sum(r["raw_bytes"] for r in row_results)
        saved = raw_tot - packed_sampled_bytes
        blk16 = (words + [0] * 16)[:16]
        enc_a, enc_b = BF16SecdedInplace.encode_pair(blk16, [0x3F80] * 16)
        cor = list(enc_a); cor[0] ^= 0x0040
        healed = BF16SecdedInplace.heal_block(cor, enc_b)
        repair_exact = healed["status"] == "REPAIRED" and healed["healed"] == enc_a
        bias = audit_carrier_bias([(w >> 8) & 0xFF for w in words[:64]] or [0x3F])
        scope_lbl = "full tensor" if full_tensor else "sampled"
        tier_note = " Original indices are needed to reorder tiers and excluded from the byte count." if tiered_fallback_rows else ""
        sampled = min(16, len(words))
        changed = sum(a != b for a, b in zip(words[:sampled], enc_a))
        headline = (
            f"Streamed BF16 tensor `{chosen['name']}` {list(shape)} ({chosen['byte_len']}B on disk): "
            f"{scope_lbl} Wind13 payload {raw_tot}B -> {packed_sampled_bytes}B (bit-exact={all_bit_exact}). "
            f"Separate SECDED example: encoding changed {changed} of the first {sampled} supplied words. "
            f"Injected fault: {healed['status']}.{tier_note}"
        )
        pkt = ObservationPacket(
            whole=raw_tot,
            view_for=packed_sampled_bytes,
            lift_aft=saved,
            residual_un=0,
            carrier_kind=CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if all_bit_exact and repair_exact else Persistence.INCOMPATIBLE,
            recomposed_exact=all_bit_exact and repair_exact,
            minimal_discriminator=headline,
            provenance="workbench.audit_safetensors_weights",
            algebra_law="additive",
            unit="bytes",
        )
        ans_sf: dict[str, Any] = {
            "tensor": chosen["name"],
            "dtype": dt,
            "shape": shape,
            "total_file_bytes": info["total_bytes"],
            "sampled_raw_bytes": raw_tot,
            "sampled_wind13_bytes": packed_sampled_bytes,
            "tiered_split_rows": tiered_fallback_rows,
            "tier_reordering_required": bool(tiered_fallback_rows),
            "wind13_bit_exact": all_bit_exact,
            "secded_single_bit_heal": healed["status"],
            "secded_repair_matches_encoded": repair_exact,
            "secded_sampled_words": sampled,
            "secded_changed_words": changed,
            "carrier_recommended": bias["recommended_carrier"],
        }
        if chosen.get("shard"):
            ans_sf["shard"] = chosen["shard"]
            ans_sf["shard_count"] = info.get("shard_count")
        return _make_report(
            kind="safetensors_bf16_audit", domain=domain,
            title="Streaming .safetensors BF16 Weight Audit",
            headline=headline,
            naive_trap="Standard tools read multi-GB weight blobs into RAM before running compression or ECC; streaming tw_walk slices only the header + inspected rows.",
            answer=ans_sf,
            packet=pkt,
            details={"header": info, "tensor": chosen, "rows": row_results},
        )

    slice_bytes = SafetensorsBinaryScanner.read_tensor_u16_words(
        eff_source, chosen["abs_off0"], chosen["abs_off1"], max_words=eff_max_words
    )
    m61_sample = MersenneTessLocalizer.hash_bytes(
        b"".join(w.to_bytes(2, "little") for w in slice_bytes)
    )
    headline = (
        f"Streamed `{chosen['name']}` ({dt} {list(shape)}, {chosen['byte_len']}B) from {info['total_bytes']}B "
        f"file cleanly in O(header) RAM (tw_walk_verified={info['tw_walk_verified']})."
    )
    file_base_ref = info.get("data_base", 0)
    pkt = ObservationPacket(
        whole=chosen["byte_len"],
        view_for=chosen["byte_len"],
        lift_aft=0,
        residual_un=0,
        carrier_kind=CarrierKind.PARITY,
        persistence=Persistence.CLOSED,
        recomposed_exact=bool(info["tw_walk_verified"]),
        minimal_discriminator=headline,
        provenance="workbench.audit_safetensors_weights",
        algebra_law="additive",
        unit="bytes",
    )
    return _make_report(
        kind="safetensors_tensor_audit", domain=domain,
        title="Streaming .safetensors Tensor Layout & Integrity Audit",
        headline=headline,
        naive_trap="Loading full 4-bit/F16 shards into RAM wastes gigabytes when only headerless byte ranges + sampled words are needed.",
        answer={
            "tensor": chosen["name"],
            "dtype": dt,
            "shape": shape,
            "tensor_bytes": chosen["byte_len"],
            "total_file_bytes": info["total_bytes"],
            "tensor_count": info["tensor_count"],
            "dtype_counts": info["dtype_counts"],
            "tw_walk_verified": info["tw_walk_verified"],
            "sample_mersenne61_hex": f"0x{m61_sample:X}",
        },
        packet=pkt,
        details={"header": info, "tensor": chosen},
    )


def _coerce_bf16_u16_list(values: Sequence[Any], *, u16_words: bool = False) -> tuple[list[int], list[Optional[Fraction]]]:
    """Convert floats, Fractions, hex strings (`0x3F80`), or raw uint16 BF16 tokens cleanly."""
    u16s: list[int] = []
    exacts: list[Optional[Fraction]] = []
    for i, v in enumerate(values):
        if isinstance(v, str) and v.strip().lower().startswith("0x"):
            w = int(v.strip(), 16) & 0xFFFF
            u16s.append(w)
            exacts.append(None if (w >> 7 & 0xFF) == 255 else _bf16_to_exact_fraction(w))
        elif u16_words and isinstance(v, int) and not isinstance(v, bool):
            w = exact_int(v, f"weights[{i}]") & 0xFFFF
            u16s.append(w)
            exacts.append(None if (w >> 7 & 0xFF) == 255 else _bf16_to_exact_fraction(w))
        else:
            q = _to_exact_q(v, f"weights[{i}]")
            w = _fraction_to_bf16_u16(q)
            u16s.append(w)
            exacts.append(q)
    return u16s, exacts


def protect_weights(
    values: Any,
    *,
    tensor_name: Optional[str] = None,
    partner_values: Optional[Sequence[Any]] = None,
    u16_words: bool = False,
    full_tensor: bool = False,
    domain: str = "auto",
) -> InspectionReport:
    """Measure Wind13 packing of BF16 words and exercise a separate 16-word in-place repair."""
    if isinstance(values, (str, Path)) and Path(values).is_file():
        low_s = str(values).lower()
        if low_s.endswith(".safetensors") or _is_safetensors_index_path(values):
            return audit_safetensors_weights(values, tensor_name=tensor_name, full_tensor=full_tensor, domain=domain)
    ext_t = _coerce_external_tensor_payload(values)
    if ext_t is not None:
        if ext_t["u16_words"] is not None:
            values = ext_t["u16_words"]
            u16_words = True
        else:
            values = ext_t["flat"]
    if not values:
        raise PRCTInputError("values must be non-empty")
    u16s, orig_q = _coerce_bf16_u16_list(values, u16_words=u16_words)
    bf16_rel_errs = [
        Fraction(0) if q == 0 else abs(_bf16_to_exact_fraction(w) - q) / abs(q)
        for q, w in zip(orig_q, u16s) if q is not None
    ]

    wind13_packed = b""
    tier_info: Optional[dict[str, Any]] = None
    meas = Wind13Codec.measure_row(u16s)
    if meas["applicable"]:
        wind13_packed = Wind13Codec.pack_row(u16s)
        unpacked = Wind13Codec.unpack_row(wind13_packed, len(u16s))
        wind13_roundtrip = (unpacked == tuple(u16s))
        packed_bytes = len(wind13_packed)
        tier_count = 1
    else:
        tier_info = Wind13Codec.partition_exponent_tiers(u16s)
        wind13_roundtrip = bool(tier_info["all_bit_exact"])
        packed_bytes = int(tier_info["packed_bytes"])
        tier_count = int(tier_info["tier_count"])

    raw_bytes = 2 * len(u16s)
    saved_bytes = raw_bytes - packed_bytes

    block16 = (u16s + [0] * 16)[:16]
    if partner_values is not None:
        ext_p = _coerce_external_tensor_payload(partner_values)
        p_in = ext_p["u16_words"] if (ext_p is not None and ext_p["u16_words"] is not None) else (ext_p["flat"] if ext_p is not None else partner_values)
        p_u16, _ = _coerce_bf16_u16_list(p_in, u16_words=(ext_p is not None and ext_p["u16_words"] is not None) or u16_words)
        partner16 = (p_u16 + [0x3F80] * 16)[:16]
    else:
        partner16 = [0x3F80] * 16
    enc_block16, enc_partner16 = BF16SecdedInplace.encode_pair(block16, partner16)

    corrupted = list(enc_block16)
    corrupted[0] ^= 0x0040
    healed = BF16SecdedInplace.heal_block(corrupted, enc_partner16)

    bias_audit = audit_carrier_bias([(w >> 8) & 0xFF for w in u16s[:256]])

    sampled = min(16, len(u16s))
    changed = sum(a != b for a, b in zip(u16s[:sampled], enc_block16))
    layout = "one row" if tier_count == 1 else f"{tier_count} tiers with original positions retained separately"
    headline = (
        f"Wind13 payload for {len(u16s)} BF16 words in {layout}: {raw_bytes}B -> {packed_bytes}B "
        f"(bit-exact={wind13_roundtrip}). Separate SECDED example: encoding changed "
        f"{changed} of the first {sampled} supplied words."
    )
    repair_exact = healed["status"] == "REPAIRED" and healed["healed"] == enc_block16
    pers = Persistence.CLOSED if wind13_roundtrip and repair_exact else Persistence.INCOMPATIBLE

    pkt = ObservationPacket(
        whole=Fraction(raw_bytes),
        view_for=Fraction(packed_bytes),
        lift_aft=Fraction(saved_bytes),
        residual_un=Fraction(0),
        carrier_kind=CarrierKind.ORDERED,
        persistence=pers,
        recomposed_exact=wind13_roundtrip and repair_exact,
        minimal_discriminator=headline,
        provenance="workbench.protect_weights",
        algebra_law="additive",
        unit="bytes",
    )
    return _make_report(
        kind="weights_protection", domain=domain,
        title="BF16 packing and in-place fault repair",
        headline=headline,
        naive_trap="The adjacent positive BF16 words across 2.0 differ in all eight exponent bits.",
        answer={
            "weight_count": len(u16s),
            "bf16_hex": [f"0x{w:04X}" for w in u16s[:16]],
            "raw_bf16_bytes": raw_bytes,
            "wind13_packed_bytes": packed_bytes,
            "wind13_tiers": tier_count,
            "tier_reordering_required": tier_count > 1,
            "wind13_bit_exact": wind13_roundtrip,
            "max_quantization_rel_err": max(bf16_rel_errs, default=None),
            "finite_quantization_count": len(bf16_rel_errs),
            "secded_single_bit_self_heal": healed["status"],
            "secded_repair_matches_encoded": repair_exact,
            "secded_sampled_words": sampled,
            "secded_changed_words": changed,
            "carrier_recommended": bias_audit["recommended_carrier"],
        },
        packet=pkt,
        details={
            "wind13_bytes_hex": wind13_packed.hex() if tier_count == 1 else None,
            "wind13_tiered_partition": tier_info,
            "secded_block16": enc_block16,
            "secded_partner16": enc_partner16,
            "bias_audit": bias_audit,
        },
        next_actions=("heal_weights(res['details']['secded_block16'], res['details']['secded_partner16'])",),
    )


def heal_weights(
    block16: Sequence[int],
    partner16: Sequence[int],
    *,
    emin: Optional[int] = None,
    emax: Optional[int] = None,
    domain: str = "auto",
) -> InspectionReport:
    """Verify and repair up to a single BF16 word bit-flip or `MISS` exponent escape at 0 extra RAM bytes."""
    res = BF16SecdedInplace.heal_block(block16, partner16, emin=emin, emax=emax)
    st = res["status"]
    if st == "CLEAN":
        headline = "All 16 BF16 weights passed integrity + partner CRC8 cleanly."
        pers = Persistence.CLOSED
    elif st == "MISS_REPAIRED":
        headline = f"Repaired catastrophic MISS exponent fault in word #{res['bad_idx']} (mask 0x{res['err_mask_16']:04X})."
        pers = Persistence.REPAIRABLE
    elif st == "REPAIRED":
        headline = f"Repaired single-word bit corruption in word #{res['bad_idx']} (mask 0x{res['err_mask_16']:04X})."
        pers = Persistence.REPAIRABLE
    elif st == "MULTI_DETECTED":
        headline = "Uncorrectable multi-word corruption detected across block (>= 2 words modified)."
        pers = Persistence.INCOMPATIBLE
    else:
        headline = "Partner LSB CRC8 integrity check failed (parity metadata itself was tampered)."
        pers = Persistence.INCOMPATIBLE

    whole_x = 0
    for w in block16:
        whole_x ^= int(w) & 0xFFFF
    healed_w = res["healed"] or block16
    for_x = 0
    for w in healed_w:
        for_x ^= int(w) & 0xFFFF
    aft_x = res["err_mask_16"] & 0xFFFF
    pkt = ObservationPacket(
        whole=whole_x,
        view_for=for_x,
        lift_aft=aft_x,
        residual_un=whole_x ^ for_x ^ aft_x,
        carrier_kind=CarrierKind.PARITY,
        persistence=pers,
        recomposed_exact=st in ("CLEAN", "REPAIRED", "MISS_REPAIRED"),
        minimal_discriminator=headline,
        provenance="workbench.heal_weights",
        algebra_law="xor",
        unit="bitmask16",
    )
    return _make_report(
        kind="weights_ecc_heal", domain=domain,
        title="Zero-RAM BF16 SECDED Verification & Repair",
        headline=headline,
        naive_trap="Silent single-bit GPU/RAM flips corrupt activations undetected without ECC; storing external parity wastes memory bandwidth.",
        answer={
            "status": st,
            "repaired_word_index": res["bad_idx"],
            "error_mask_hex": f"0x{res['err_mask_16']:04X}",
            "healed_hex": [f"0x{w:04X}" for w in res["healed"]] if res["healed"] else None,
        },
        packet=pkt,
        details=res,
    )


def _load_table_if_possible(src: Any) -> Optional[PreparedScene]:
    if isinstance(src, PreparedScene):
        return src
    df_rows = _coerce_external_dataframe(src)
    if df_rows is not None:
        return PreparedScene.from_any(df_rows)
    if isinstance(src, Mapping):
        unwrapped = _unwrap_json_container(src)
        if unwrapped is not src and isinstance(unwrapped, list) and unwrapped and isinstance(unwrapped[0], Mapping):
            return PreparedScene.from_any(unwrapped)
        return None
    if isinstance(src, (str, Path)):
        p = Path(src)
        if p.is_file() and p.suffix.lower() in (".csv", ".tsv", ".jsonl", ".json"):
            if p.suffix.lower() == ".json":
                parsed = _unwrap_json_container(json.loads(p.read_text(encoding="utf-8")))
                if isinstance(parsed, dict) and "rows" in parsed and "features" in parsed:
                    return PreparedScene.from_any(parsed)
                if not isinstance(parsed, list):
                    return None
                return PreparedScene.from_any(parsed)
            return PreparedScene.from_any(p)
        if isinstance(src, str) and not p.exists():
            st = src.strip()
            if st.startswith(("[", "{")):
                parsed = _unwrap_json_container(json.loads(st))
                if isinstance(parsed, list) and parsed and isinstance(parsed[0], dict):
                    return PreparedScene.from_any(parsed)
            elif "\n" in st and "," in st.splitlines()[0]:
                return PreparedScene.from_any(st, fmt="csv")
    if isinstance(src, list) and src and isinstance(src[0], Mapping):
        return PreparedScene.from_any(src)
    return None


def _coerce_dict_if_json(src: Any) -> Optional[Mapping[str, Any]]:
    if isinstance(src, Mapping):
        return src
    if isinstance(src, (str, Path)):
        p = Path(src)
        if p.is_file() and p.suffix.lower() == ".json":
            parsed = json.loads(p.read_text(encoding="utf-8"))
            return parsed if isinstance(parsed, Mapping) else None
        if isinstance(src, str) and not p.exists() and src.strip().startswith("{"):
            parsed = json.loads(src)
            return parsed if isinstance(parsed, Mapping) else None
    return None


def compare(
    left: Any,
    right: Any,
    *,
    key_cols: str | Sequence[str] | None = None,
    target_col: Optional[str] = None, domain: str = "auto",
) -> InspectionReport:
    """Compare two directories, tables, `.safetensors` checkpoints, JSON configs, binary files, or sequences."""
    # 00. Directory tree structural & file-by-file exact comparison
    if isinstance(left, (str, Path)) and isinstance(right, (str, Path)):
        dl, dr = Path(left), Path(right)
        if dl.is_dir() and dr.is_dir():
            def _list_rel(root: Path) -> set[str]:
                out: set[str] = set()
                for p in root.rglob("*"):
                    if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store":
                        out.add(p.relative_to(root).as_posix())
                        if len(out) >= 512:
                            break
                return out

            fls, frs = _list_rel(dl), _list_rel(dr)
            added = sorted(frs - fls)
            removed = sorted(fls - frs)
            common = sorted(fls & frs)
            drifted: list[dict[str, Any]] = []
            exact_matches: list[str] = []
            for rel in common:
                sub = compare(dl / rel, dr / rel, key_cols=key_cols, target_col=target_col, domain=domain)
                st_p = sub["packet"]["persistence"]
                same = bool(sub["packet"].get("recomposed_exact", False)) and st_p == Persistence.CLOSED
                if same:
                    exact_matches.append(rel)
                else:
                    drifted.append({"file": rel, "kind": sub["kind"], "persistence": st_p, "headline": sub["headline"]})
            tot = len(fls | frs)
            changed_n = len(added) + len(removed) + len(drifted)
            if changed_n == 0:
                headline = f"Exact directory match across all {tot} file(s)."
                pers = Persistence.CLOSED
            else:
                headline = f"Directory drift across {tot} file(s): {len(drifted)} drifted, {len(added)} added, {len(removed)} removed."
                pers = Persistence.INCOMPATIBLE if any(d["persistence"] == Persistence.INCOMPATIBLE for d in drifted) else Persistence.DISPLACEABLE
            pkt = ObservationPacket(
                whole=tot, view_for=len(exact_matches), lift_aft=len(drifted), residual_un=len(added) + len(removed),
                carrier_kind=CarrierKind.MIXED, persistence=pers, recomposed_exact=(changed_n == 0),
                minimal_discriminator=headline, provenance="workbench.compare (directory)", algebra_law="additive",
                unit="files",
            )
            return _make_report(
                kind="directory_compare", domain=domain,
                title="Multi-Format Directory Audit & Diff",
                headline=headline,
                naive_trap="File-only diffs miss dataset rule drift, config type shifts (1 vs True), and tensor offsets in one view.",
                answer={
                    "total_files_union": tot,
                    "exact_matches": len(exact_matches),
                    "drifted_files": drifted[:16],
                    "added_files": added[:16],
                    "removed_files": removed[:16],
                },
                packet=pkt,
                details={"exact": exact_matches, "drifted": drifted, "added": added, "removed": removed},
            )

    # 0. Streaming .safetensors shard / checkpoint structural + byte comparison
    if (
        isinstance(left, (str, Path)) and isinstance(right, (str, Path))
        and str(left).lower().endswith(".safetensors") and str(right).lower().endswith(".safetensors")
        and Path(left).is_file() and Path(right).is_file()
    ):
        sl = scan_safetensors(left)
        sr = scan_safetensors(right)
        map_l = {t["name"]: t for t in sl["tensors"]}
        map_r = {t["name"]: t for t in sr["tensors"]}
        names_l = set(map_l)
        names_r = set(map_r)
        added = sorted(names_r - names_l)
        removed = sorted(names_l - names_r)
        changed_meta: list[str] = []
        mutated_tensors: list[dict[str, Any]] = []
        for tname in sorted(names_l & names_r):
            tl, tr = map_l[tname], map_r[tname]
            if tl["dtype"] != tr["dtype"] or tl["shape"] != tr["shape"] or tl["byte_len"] != tr["byte_len"]:
                changed_meta.append(tname)
                continue
            # Stream up to 64KB slices at start of each matching tensor cleanly without loading full file
            span = tl["byte_len"]
            with Path(left).open("rb") as fl, Path(right).open("rb") as fr:
                checked = 0
                while checked < span:
                    want = min(65536, span - checked)
                    fl.seek(tl["abs_off0"] + checked)
                    fr.seek(tr["abs_off0"] + checked)
                    bl = fl.read(want)
                    br = fr.read(want)
                    if bl != br:
                        loc_t = MersenneTessLocalizer.localize_tamper(bl, br)
                        first_off = checked + loc_t["tamper_indices"][0] if loc_t["tamper_indices"] else checked
                        mutated_tensors.append({
                            "tensor": tname,
                            "shape": tl["shape"],
                            "dtype": tl["dtype"],
                            "first_rel_byte_offset": first_off,
                        })
                        break
                    checked += len(bl)
        total_t = len(names_l | names_r)
        diff_cnt = len(added) + len(removed) + len(changed_meta) + len(mutated_tensors)
        unchanged_cnt = max(0, total_t - diff_cnt)
        if diff_cnt == 0:
            headline = f"Exact .safetensors match across all {total_t} tensors ({sl['total_bytes']} bytes)."
            pers = Persistence.CLOSED
        else:
            parts = []
            if mutated_tensors:
                parts.append(f"{len(mutated_tensors)} mutated weight tensor(s) ({mutated_tensors[0]['tensor']}@{mutated_tensors[0]['first_rel_byte_offset']})")
            if added or removed or changed_meta:
                parts.append(f"added={len(added)}, removed={len(removed)}, meta_changed={len(changed_meta)}")
            headline = f".safetensors drift detected across {total_t} tensors: " + "; ".join(parts) + "."
            pers = Persistence.DISPLACEABLE
        pkt = ObservationPacket(
            whole=total_t, view_for=unchanged_cnt, lift_aft=diff_cnt, residual_un=0,
            carrier_kind=CarrierKind.ORDERED, persistence=pers, recomposed_exact=(diff_cnt == 0),
            minimal_discriminator=headline, provenance="workbench.compare (.safetensors)", algebra_law="additive",
            unit="tensors",
        )
        return _make_report(
            kind="safetensors_compare", domain=domain,
            title="Streaming .safetensors Checkpoint Diff",
            headline=headline,
            naive_trap="File-level hashes fail on multi-GB weights without naming which tensor shifted or at what byte offset.",
            answer={
                "total_tensors_union": total_t,
                "unchanged_tensors": unchanged_cnt,
                "mutated_tensors": mutated_tensors[:10],
                "added_tensors": added[:10],
                "removed_tensors": removed[:10],
                "meta_changed_tensors": changed_meta[:10],
            },
            packet=pkt,
            details={"left": sl, "right": sr, "mutated": mutated_tensors},
        )

    # 1. Table comparison (scope enlargement K -> K')
    sc_l = _load_table_if_possible(left)
    sc_r = _load_table_if_possible(right)
    if sc_l is not None and sc_r is not None:
        common_cols = [c for c in sc_l.cols if c in sc_r.col_index]
        if len(common_cols) < 2:
            raise PRCTInputError(f"tables must share >= 2 columns; found {common_cols}")
        tgt = target_col or common_cols[-1]
        if tgt not in common_cols:
            raise PRCTInputError(f"target_col {tgt!r} missing from common columns {common_cols}")
        rows_l = [{sc_l.cols[j]: row[j] for j in range(sc_l.n_cols)} for row in sc_l.rows]
        rows_r = [{sc_r.cols[j]: row[j] for j in range(sc_r.n_cols)} for row in sc_r.rows]

        if key_cols is not None:
            keys = (key_cols,) if isinstance(key_cols, str) else tuple(key_cols)
        else:
            other = [c for c in common_cols if c != tgt]
            chosen_keys: tuple[str, ...] = tuple(other[:1])
            for c in other:
                try:
                    probe = scope_enlargement_audit(rows_l, rows_l, c, tgt)
                    if probe["defect_small"] == 0:
                        chosen_keys = (c,)
                        break
                except PRCTInputError:
                    continue
            else:
                if len(other) >= 2:
                    chosen_keys = tuple(other[:2])
            keys = chosen_keys

        sea = scope_enlargement_audit(rows_l, rows_r, keys, tgt)
        n_l, n_r = sea["small_count"], sea["enlarged_count"]
        breaks = sea["enlargement_breaks_determination"]
        if breaks:
            n_col = sea["overflow_alias_count"]
            row_word = "row" if n_col == 1 else "rows"
            headline = (
                f"RULE BROKEN on widening scope ({n_l} -> {n_r} rows): `{', '.join(keys)} -> {tgt}` "
                f"held with 0 conflicts in baseline but collides in {n_col} new {row_word}."
            )
            pers = Persistence.INCOMPATIBLE
        elif sea["enlargement_preserves_determination"]:
            headline = (
                f"Rule preserved across scope expansion ({n_l} -> {n_r} rows): `{', '.join(keys)} -> {tgt}` "
                f"stays 100% deterministic."
            )
            pers = Persistence.CLOSED
        else:
            headline = f"Baseline already had {sea['defect_small']} key conflicts; expanded scope has {sea['defect_enlarged']}."
            pers = Persistence.DISPLACEABLE

        key_targets_r: dict[tuple[Any, ...], set[str]] = defaultdict(set)
        for row in rows_r:
            key_targets_r[tuple(typed_reading_key(row[k]) for k in keys)].add(typed_reading_key(row[tgt]))
        conflicting_rows_r = sum(
            1 for row in rows_r if len(key_targets_r[tuple(typed_reading_key(row[k]) for k in keys)]) > 1
        )
        pkt = ObservationPacket(
            whole=n_r,
            view_for=n_r - conflicting_rows_r,
            lift_aft=conflicting_rows_r,
            residual_un=0,
            carrier_kind=CarrierKind.MIXED,
            persistence=pers,
            recomposed_exact=not breaks,
            minimal_discriminator=headline,
            provenance="workbench.compare (tables)",
            algebra_law="additive",
            unit="rows",
        )
        return _make_report(
            kind="table_scope_compare", domain=domain,
            title="Dataset Rule-Drift & Scope-Enlargement Audit",
            headline=headline,
            naive_trap="Assuming rules calibrated on a small table continue to hold without auditing new rows creates silent label collisions.",
            answer={
                "tested_rule": f"{list(keys)} -> {tgt}",
                "rows_before_after": f"{n_l} -> {n_r}",
                "rows_clean": n_r - conflicting_rows_r,
                "rows_conflicting": conflicting_rows_r,
                "rule_preserved": sea["enlargement_preserves_determination"],
                "conflicting_new_rows": sea["overflow_alias_occurrences"][:5],
            },
            packet=pkt,
            details=sea,
        )

    # 1b. Config / JSON dictionary diff
    d_l = _coerce_dict_if_json(left)
    d_r = _coerce_dict_if_json(right)
    if d_l is not None and d_r is not None:
        kl, kr = set(d_l), set(d_r)
        union_k = sorted(kl | kr)
        added_k = sorted(kr - kl)
        removed_k = sorted(kl - kr)
        changed_k = [
            k for k in sorted(kl & kr)
            if typed_reading_key(d_l[k]) != typed_reading_key(d_r[k])
        ]
        same_k = [k for k in sorted(kl & kr) if k not in changed_k]
        if not (added_k or removed_k or changed_k):
            headline = f"Exact structural match across all {len(union_k)} config keys."
            pers = Persistence.CLOSED
        else:
            headline = (
                f"Config drift across {len(union_k)} keys: {len(changed_k)} changed, "
                f"{len(added_k)} added, {len(removed_k)} removed."
            )
            pers = Persistence.DISPLACEABLE
        pkt = ObservationPacket(
            whole=len(union_k),
            view_for=len(same_k),
            lift_aft=len(changed_k) + len(added_k),
            residual_un=len(removed_k),
            carrier_kind=CarrierKind.MIXED,
            persistence=pers,
            recomposed_exact=not (added_k or removed_k or changed_k),
            minimal_discriminator=headline,
            provenance="workbench.compare (json_dict)",
            algebra_law="additive",
            unit="keys",
        )
        return _make_report(
            kind="config_dict_compare", domain=domain,
            title="JSON Config / Dictionary Diff",
            headline=headline,
            naive_trap="Naive equality fails silently on type shifts (1 vs True vs '1') and hides added/removed keys.",
            answer={
                "total_keys": len(union_k),
                "unchanged_count": len(same_k),
                "changed": {k: {"before": d_l[k], "after": d_r[k]} for k in changed_k[:12]},
                "added": {k: d_r[k] for k in added_k[:12]},
                "removed": {k: d_l[k] for k in removed_k[:12]},
            },
            packet=pkt,
            details={"unchanged": same_k, "changed": changed_k, "added": added_k, "removed": removed_k},
        )

    # 2. Disk files (streaming) vs in-memory byte streams / strings
    if isinstance(left, (str, Path)) and isinstance(right, (str, Path)):
        pl, pr = Path(left), Path(right)
        if pl.is_file() and pr.is_file():
            fdiff = MersenneTessLocalizer.localize_file_diffs(pl, pr)
            h_l, h_r = fdiff["root_left"], fdiff["root_right"]
            diffs = list(fdiff["tamper_indices"])
            if fdiff["identical"]:
                headline = f"Exact bit-for-bit match across all {fdiff['left_bytes']} bytes (Mersenne-61=0x{h_l:X})."
                pers = Persistence.CLOSED
            else:
                headline = f"Detected {fdiff['differing_count']} differing byte position(s): first offsets {diffs[:10]}."
                pers = Persistence.DISPLACEABLE
            pkt = ObservationPacket(
                whole=h_l, view_for=h_r, lift_aft=0, residual_un=h_l ^ h_r,
                carrier_kind=CarrierKind.PARITY, persistence=pers, recomposed_exact=fdiff["identical"],
                minimal_discriminator=headline, provenance="workbench.compare (file_stream)", algebra_law="xor",
                unit="hash61",
            )
            return _make_report(
                kind="binary_diff_localizer", domain=domain,
                title="Exact Streaming Byte Tamper & Hash Localizer",
                headline=headline,
                naive_trap="Plain checksums say files differ without telling which byte coordinates mutated.",
                answer={
                    "left_bytes": fdiff["left_bytes"],
                    "right_bytes": fdiff["right_bytes"],
                    "identical": fdiff["identical"],
                    "differing_count": fdiff["differing_count"],
                    "differing_offsets": diffs[:32],
                    "sample_changes": [
                        f"@{s['offset']}: {s['before']} -> {s['after']}"
                        for s in fdiff["sample_changes"]
                    ],
                },
                packet=pkt,
                details=fdiff,
            )

    b_l: Optional[bytes] = None
    b_r: Optional[bytes] = None
    if isinstance(left, (bytes, bytearray)) and isinstance(right, (bytes, bytearray)):
        b_l, b_r = bytes(left), bytes(right)
    elif isinstance(left, str) and isinstance(right, str):
        b_l, b_r = left.encode("utf-8"), right.encode("utf-8")

    if b_l is not None and b_r is not None:
        common = min(len(b_l), len(b_r))
        diffs = []
        if common > 0:
            loc = MersenneTessLocalizer.localize_tamper(b_l[:common], b_r[:common])
            diffs.extend(loc["tamper_indices"])
        if len(b_l) != len(b_r):
            diffs.extend(range(common, max(len(b_l), len(b_r))))
        h_l = MersenneTessLocalizer.hash_bytes(b_l)
        h_r = MersenneTessLocalizer.hash_bytes(b_r)
        if not diffs:
            headline = f"Exact bit-for-bit match across all {len(b_l)} bytes (Mersenne-61=0x{h_l:X})."
            pers = Persistence.CLOSED
        else:
            headline = f"Detected {len(diffs)} differing byte position(s): first offsets {diffs[:10]}."
            pers = Persistence.DISPLACEABLE
        pkt = ObservationPacket(
            whole=h_l,
            view_for=h_r,
            lift_aft=0,
            residual_un=h_l ^ h_r,
            carrier_kind=CarrierKind.PARITY,
            persistence=pers,
            recomposed_exact=(len(diffs) == 0),
            minimal_discriminator=headline,
            provenance="workbench.compare (bytes)",
            algebra_law="xor",
            unit="hash61",
        )
        return _make_report(
            kind="binary_diff_localizer", domain=domain,
            title="Exact Byte Tamper & Hash Localizer",
            headline=headline,
            naive_trap="Plain checksums say files differ without telling which byte coordinates mutated.",
            answer={
                "left_bytes": len(b_l),
                "right_bytes": len(b_r),
                "identical": len(diffs) == 0,
                "differing_count": len(diffs),
                "differing_offsets": diffs[:32],
                "sample_changes": [
                    f"@{idx}: {b_l[idx] if idx < len(b_l) else None} -> {b_r[idx] if idx < len(b_r) else None}"
                    for idx in diffs[:8]
                ],
            },
            packet=pkt,
            details={"diffs": diffs, "m61_left": h_l, "m61_right": h_r},
        )

    # 3. Sequence / column reciprocal correspondence
    if isinstance(left, (list, tuple)) and isinstance(right, (list, tuple)) and len(left) == len(right):
        rec = reciprocal_surface_match(left, right)
        is_bij = rec["kernels_equal"]
        headline = (
            f"One normalized class across {len(left)} items. No occurrences distinguished."
            if rec["trivial_constant_display"] else
            f"Exact relabeling of {rec['f_classes']} normalized classes across {len(left)} items."
            if is_bij
            else f"Ordered collisions on the left {rec['f_aliases_g_separates_count']}, "
                 f"on the right {rec['g_aliases_f_separates_count']}."
        )
        nonbij_items = len(rec["ambiguous_occurrences"])
        pkt = ObservationPacket(
            whole=len(left),
            view_for=len(left) - nonbij_items,
            lift_aft=nonbij_items,
            residual_un=0,
            carrier_kind=CarrierKind.MIXED,
            persistence=Persistence.CLOSED if is_bij else Persistence.INCOMPATIBLE,
            recomposed_exact=is_bij,
            minimal_discriminator=headline,
            provenance="workbench.compare (sequences)",
            algebra_law="additive",
            unit="items",
        )
        return _make_report(
            kind="reciprocal_equivalence", domain=domain,
            title="Sequence / Column Bijection Check",
            headline=headline,
            naive_trap="Row-wise visual similarity misses silent value collisions breaking invertibility.",
            answer=rec,
            packet=pkt,
            details=rec,
        )

    raise PRCTInputError("compare() supports two tables, two files/byte streams, or two equal-length sequences")


def _audit_table_scene(scene: PreparedScene, *, target_col: Optional[str] = None, label: str = "table", domain: str = "auto") -> InspectionReport:
    roles = scene.classify_columns()
    row_dicts = [{scene.cols[j]: row[j] for j in range(scene.n_cols)} for row in scene.rows]

    # Pick most informative target column if not provided
    tgt = target_col
    if tgt is None:
        readers = [c for c in scene.cols if roles[c]["role"] == "READER"]
        tgt = readers[-1] if readers else scene.cols[-1]
    if tgt not in scene.col_index:
        raise PRCTInputError(f"unknown target column {tgt!r}; available={scene.cols}")

    probe_plan = scene.plan_target_probes(tgt)
    minimal_keys = [list(sc) for sc in probe_plan.get("minimal_scopes", ())]
    addr_cols = [c for c in scene.cols if c != tgt and roles[c]["role"] == "ADDRESS"]
    addr_zero_cols: list[str] = []
    if not minimal_keys and addr_cols:
        for ac in addr_cols:
            if scope_enlargement_audit(row_dicts, row_dicts, [ac], tgt)["defect_small"] == 0:
                addr_zero_cols.append(ac)
    # Check deterministic conflict count even across all other non-ID columns
    non_addr = [c for c in scene.cols if c != tgt and roles[c]["role"] not in ("CONSTANT", "ADDRESS")]
    conflicts_on_full = 0
    if non_addr:
        conflicts_on_full = scope_enlargement_audit(row_dicts, row_dicts, non_addr, tgt)["defect_small"]
    conflict_rows = 0
    first_conflict_witness: Optional[dict[str, Any]] = None
    if not minimal_keys and non_addr:
        key_tgts: dict[tuple[str, ...], set[str]] = defaultdict(set)
        key_first_row: dict[tuple[str, ...], tuple[int, Any]] = {}
        for idx_r, r in enumerate(row_dicts):
            kk = tuple(typed_reading_key(r[c]) for c in non_addr)
            tk = typed_reading_key(r[tgt])
            key_tgts[kk].add(tk)
            if kk not in key_first_row:
                key_first_row[kk] = (idx_r, r[tgt])
            elif first_conflict_witness is None and typed_reading_key(key_first_row[kk][1]) != tk:
                first_conflict_witness = {
                    "row_indices": (key_first_row[kk][0], idx_r),
                    "shared_key": {c: r[c] for c in non_addr[:6]},
                    "target_values": (key_first_row[kk][1], r[tgt]),
                }
        conflict_rows = sum(
            1 for r in row_dicts if len(key_tgts[tuple(typed_reading_key(r[c]) for c in non_addr)]) > 1
        )

    # Automatic Simpson scan on binary/small columns if table has >= 3 columns and >= 4 rows
    simpson_findings: list[dict[str, Any]] = []
    if scene.n_cols >= 3 and scene.n_rows >= 4:
        bin_cols = [
            c for c in scene.cols
            if c != tgt and 2 <= roles[c]["distinct_values"] <= 6 and roles[tgt]["distinct_values"] >= 2
        ]
        for tr in bin_cols[:4]:
            try:
                ce = causal_effect(scene, tr, tgt, domain=domain)
                if ce["answer"]["simpson_reversal"]:
                    simpson_findings.append({
                        "treatment": tr,
                        "outcome": tgt,
                        "confounder": ce["answer"]["confounder_used"],
                        "obs_diff": ce["details"]["best"]["obs_diff"],
                        "do_diff": ce["details"]["best"]["do_diff"],
                    })
            except PRCTInputError:
                continue

    # Minimal impossible combinations on compact discrete tables
    nkots: list[Any] = []
    if scene.n_cols <= 6 and scene.n_rows <= 250 and len(set(scene.cols)) == scene.n_cols:
        nk_res = minimal_forbidden_partials_nkots(scene.rows, col_names=scene.cols)
        nkots = list(nk_res.get("nkots", ())[:6])
        nkots_status = f"computed ({len(nkots)} minimal impossible combination(s) shown)"
    else:
        nkots_status = f"skipped_scope_cap (requires cols<=6 and rows<=250; got {scene.n_rows}x{scene.n_cols})"

    # Anti-Hall-of-Mirrors: detect downstream echo columns strictly across READER columns
    # (excluding ADDRESS row-IDs and CONSTANT columns so ordinal keys never trigger false echoes).
    downstream_echo: dict[str, Any] = {
        "status": "skipped_scope_cap",
        "mirage_detected": False,
        "redundant_mirror_views": (),
    }
    if 2 <= scene.n_cols <= 32 and 2 <= scene.n_rows <= 50000 and len(set(scene.cols)) == scene.n_cols:
        from .tessellation import detect_downstream_consensus_mirage

        echo_views = {c: [r[i] for r in scene.rows] for i, c in enumerate(scene.cols)}
        echo_res = detect_downstream_consensus_mirage(echo_views, filter_trivial_roles=True)
        downstream_echo = {
            "verdict": echo_res["verdict"],
            "mirage_detected": echo_res["mirage_detected"],
            "effective_reader_basis": echo_res["minimal_independent_basis"],
            "redundant_mirror_views": echo_res["redundant_mirror_views"],
            "strict_downstream_mirrors": echo_res["strict_downstream_mirrors"][:8],
            "identical_mirrors": echo_res["identical_mirrors"][:8],
            "total_shared_blind_pair_count": echo_res["total_shared_blind_pair_count"],
            "sample_shared_blind_pairs": echo_res["sample_shared_blind_pairs"][:4],
            "skipped_address_views": echo_res["skipped_address_views"],
            "skipped_constant_views": echo_res["skipped_constant_views"],
        }

    # UT2 early-collapse check on any fractional numeric columns (quantize-before-sum vs sum-then-quantize)
    numeric_collapse_traps: list[dict[str, Any]] = []
    if 2 <= scene.n_rows <= 5000 and scene.n_cols <= 32:
        from .tessellation import audit_real_data_early_collapse

        for j_c, col_nm in enumerate(scene.cols):
            raw_col = [r[j_c] for r in scene.rows]
            if any(isinstance(v, bool) or v is None for v in raw_col):
                continue
            try:
                q_col = [permissive_rational(v) for v in raw_col]
            except PRCTInputError:
                continue
            if any(v.denominator > 1 for v in q_col):
                ec_col = audit_real_data_early_collapse(q_col, step=Fraction(1), mode="floor")
                if ec_col["early_collapse_bin_drift"] != 0:
                    numeric_collapse_traps.append({
                        "column": col_nm,
                        "raw_sum": ec_col["raw_sum"],
                        "raw_then_floor": ec_col["raw_then_observe_bins"],
                        "floor_then_sum": ec_col["collapse_then_sum_bins"],
                        "early_collapse_drift": ec_col["early_collapse_bin_drift"],
                        "ut2_counterexample": ec_col["ut2_minimal_counterexample"],
                    })
                    if len(numeric_collapse_traps) >= 3:
                        break

    if simpson_findings:
        sf0 = simpson_findings[0]
        headline = (
            f"{scene.n_rows}x{scene.n_cols} table: SIMPSON REVERSAL found on `{sf0['treatment']} -> {tgt}` "
            f"(controlled by `{sf0['confounder']}`: {_fmt_val(sf0['obs_diff'])} flips to {_fmt_val(sf0['do_diff'])})."
        )
        pers = Persistence.DISPLACEABLE
    elif minimal_keys:
        headline = (
            f"{scene.n_rows}x{scene.n_cols} table: `{tgt}` is uniquely determined by {minimal_keys[0]} (0 conflicts)."
        )
        pers = Persistence.CLOSED
    elif addr_zero_cols:
        headline = (
            f"{scene.n_rows}x{scene.n_cols} table: no generalizable non-ID predictor fixes `{tgt}` "
            f"({conflicts_on_full} key collision group(s); excluded unique ID column(s) {addr_zero_cols} "
            f"that separate every row — use stream_table_audit() for unique-key checks)."
        )
        pers = Persistence.INCOMPATIBLE if conflicts_on_full > 0 else Persistence.DISPLACEABLE
    else:
        headline = (
            f"{scene.n_rows}x{scene.n_cols} table: no clean deterministic predictor fixes `{tgt}` "
            f"({conflicts_on_full} key collision group(s))."
        )
        pers = Persistence.INCOMPATIBLE if conflicts_on_full > 0 else Persistence.DISPLACEABLE

    pkt = ObservationPacket(
        whole=scene.n_rows,
        view_for=scene.n_rows - conflict_rows,
        lift_aft=0,
        residual_un=conflict_rows,
        carrier_kind=CarrierKind.MIXED,
        persistence=pers,
        recomposed_exact=True,
        minimal_discriminator=headline,
        provenance=f"workbench.inspect ({label})",
        algebra_law="additive",
        unit="rows",
    )
    tbl_witness: Any = None
    if simpson_findings:
        tbl_witness = {"simpson_reversal": simpson_findings[0]}
    elif first_conflict_witness is not None:
        tbl_witness = {"first_conflict_rows": first_conflict_witness}
    elif downstream_echo.get("mirage_detected"):
        tbl_witness = {
            "downstream_mirrors": downstream_echo.get("strict_downstream_mirrors") or downstream_echo.get("identical_mirrors"),
            "sample_shared_blind_pairs": downstream_echo.get("sample_shared_blind_pairs"),
        }
    elif numeric_collapse_traps:
        tbl_witness = {"numeric_early_collapse_trap": numeric_collapse_traps[0]}
    return _make_report(
        kind="tabular_dataset",
        title="Relational Table, Rules & Confounding Audit",
        headline=headline,
        naive_trap="Blindly fitting models or pooling observational rates misses conflicting key collisions, spurious join rules, downstream echo columns, and Simpson reversals.",
        answer={
            "shape": f"{scene.n_rows} rows x {scene.n_cols} columns",
            "columns": {c: f"{roles[c]['role']} ({roles[c]['distinct_values']} distinct)" for c in scene.cols},
            "target_analyzed": tgt,
            "minimal_determining_column_sets": minimal_keys[:5],
            "excluded_unique_id_columns": addr_zero_cols,
            "first_conflict_witness": first_conflict_witness,
            "simpson_reversals": simpson_findings,
            "downstream_echo_mirrors": downstream_echo,
            "numeric_early_collapse_traps": numeric_collapse_traps,
            "minimal_impossible_combinations": nkots,
            "nkots_audit_status": nkots_status,
        },
        packet=pkt,
        details={
            "roles": roles,
            "probe_plan": probe_plan,
            "first_conflict_witness": first_conflict_witness,
            "simpson": simpson_findings,
            "downstream_echo_mirrors": downstream_echo,
            "numeric_early_collapse_traps": numeric_collapse_traps,
            "nkots_audit_status": nkots_status,
        },
        next_actions=(f"compare('before.csv', 'after.csv', target_col={tgt!r})",),
        domain=domain,
        method={"hand_check_witness": tbl_witness},
    )


def _unwrap_json_container(obj: Any) -> Any:
    """Normalize wrapped JSON tables (`{rows/records/data}`), columnar dicts `{col: [...]}`, `{edges}`, or `{equations}`."""
    if not isinstance(obj, Mapping):
        return obj
    if "rows" in obj and isinstance(obj["rows"], list):
        if "features" in obj and "targets" in obj:
            return obj
        return obj["rows"]
    for k in ("records", "data"):
        if k in obj and isinstance(obj[k], list) and obj[k]:
            return obj[k]
    if "edges" in obj and isinstance(obj["edges"], list) and obj["edges"]:
        return obj["edges"]
    if "equations" in obj and isinstance(obj["equations"], list) and obj["equations"]:
        return "; ".join(str(x) for x in obj["equations"])
    # Column-oriented JSON dict: {"x": [...], "y": [...]} -> list[dict]
    if len(obj) >= 2 and all(isinstance(k, str) for k in obj) and all(isinstance(v, (list, tuple)) and len(v) > 0 for v in obj.values()):
        lengths = {len(v) for v in obj.values()}
        if len(lengths) == 1 and all(not isinstance(v[0], (list, tuple, Mapping)) for v in obj.values()):
            n = next(iter(lengths))
            cols = list(obj.keys())
            return [{c: obj[c][i] for c in cols} for i in range(n)]
    return obj


def _coerce_graph_edges(target: Any, *, bounds: Optional[Sequence[Any]] = None) -> tuple[list[tuple[int, int, Any]], list[Any], Optional[list[Any]], bool] | None:
    """Detect & normalize directed graphs from 3-tuples, 4-tuples, string-labeled edges, or edge dicts."""
    if not isinstance(target, (list, tuple)) or not target:
        return None
    raw_edges: list[tuple[Any, Any, Any, Any]] = []
    if all(isinstance(e, Mapping) for e in target):
        for e in target:
            u = e.get("from", e.get("src", e.get("source", e.get("u"))))
            v = e.get("to", e.get("dst", e.get("target", e.get("v"))))
            w = e.get("reading", e.get("weight", e.get("flow", e.get("value"))))
            b = e.get("bound", e.get("limit"))
            if u is None or v is None or w is None or isinstance(u, (list, tuple, Mapping)) or isinstance(v, (list, tuple, Mapping)):
                return None
            raw_edges.append((u, v, w, b))
    elif all(isinstance(e, (list, tuple)) and len(e) in (3, 4) for e in target):
        has_bound = all(len(e) == 4 for e in target)
        if not has_bound and not all(len(e) == 3 for e in target):
            return None
        for e in target:
            u, v, w = e[0], e[1], e[2]
            b = e[3] if len(e) == 4 else None
            if isinstance(u, (list, tuple, Mapping, bool)) or isinstance(v, (list, tuple, Mapping, bool)):
                return None
            if isinstance(w, (list, tuple, Mapping, bool)):
                return None
            # Reject string matrix cells unless scalar numeric reading is valid
            try:
                _to_exact_q(w, "edge_reading")
            except Exception:
                return None
            raw_edges.append((u, v, w, b))
    else:
        return None

    all_int_endpoints = all(type(u) is int and type(v) is int for u, v, _, _ in raw_edges)
    if all_int_endpoints:
        min_v = min(min(u, v) for u, v, _, _ in raw_edges)
        max_v = max(max(u, v) for u, v, _, _ in raw_edges)
        if min_v >= 0 and max_v <= len(raw_edges) + 3:
            labels = list(range(max_v + 1))
            edges_norm = [(int(u), int(v), w) for u, v, w, _ in raw_edges]
            bnds = [b for _, _, _, b in raw_edges] if any(b is not None for _, _, _, b in raw_edges) else bounds
            return edges_norm, labels, (list(bnds) if bnds is not None else None), False

    labels_ordered: list[Any] = []
    seen_lbl: dict[Any, int] = {}
    for u, v, _, _ in raw_edges:
        for ep in (u, v):
            if ep not in seen_lbl:
                seen_lbl[ep] = len(labels_ordered)
                labels_ordered.append(ep)
    edges_mapped = [(seen_lbl[u], seen_lbl[v], w) for u, v, w, _ in raw_edges]
    bnds = [b for _, _, _, b in raw_edges] if any(b is not None for _, _, _, b in raw_edges) else bounds
    return edges_mapped, labels_ordered, (list(bnds) if bnds is not None else None), True


def stream_table_audit(
    source: str | Path,
    *,
    target_col: Optional[str] = None,
    max_distinct_track: int = 10_000,
    max_rows: Optional[int] = None, domain: str = "auto",
) -> InspectionReport:
    """Count observed key conflicts. JSONL uses one pass for column names and one for values."""
    p = Path(source)
    if not p.is_file():
        raise PRCTInputError(f"table file not found: {source}")
    suf = p.suffix.lower()
    if suf not in (".csv", ".tsv", ".jsonl"):
        raise PRCTInputError(f"stream_table_audit supports .csv/.tsv/.jsonl, got {p.suffix}")

    cap = max(16, exact_int(max_distinct_track, "max_distinct_track"))
    row_limit = positive_int(max_rows, "max_rows") if max_rows is not None else None
    file_bytes = p.stat().st_size
    default_target = None

    def json_records(fh):
        count = 0
        for line_number, line in enumerate(fh, 1):
            if not line.strip():
                continue
            obj = json.loads(line.decode("utf-8"), object_pairs_hook=_unique_json_members)
            if not isinstance(obj, dict):
                raise PRCTInputError(f"Expected a JSON object on line {line_number}")
            yield obj
            count += 1
            if count == row_limit:
                return

    def _row_iter():
        nonlocal default_target
        if suf in (".csv", ".tsv"):
            delim = "\t" if suf == ".tsv" else ","
            with p.open("r", encoding="utf-8", errors="replace", newline="") as fh:
                reader = csv.reader(fh, delimiter=delim)
                hdr = next(reader, None)
                if hdr is None:
                    return
                cols_h = _delimited_columns(hdr)
                width = len(cols_h)
                yield cols_h
                for row in reader:
                    if not row:
                        continue
                    yield _delimited_cells(row, width, reader.line_num)
        else:
            with p.open("rb") as fh:
                before = os.fstat(fh.fileno())
                names = {}
                for obj in json_records(fh):
                    if default_target is None and obj:
                        default_target = next(reversed(obj))
                    names.update(dict.fromkeys(obj))
                columns = tuple(names)
                yield columns
                fh.seek(0)
                for obj in json_records(fh):
                    yield _object_cells(obj, columns)
                after = os.fstat(fh.fileno())
                if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                    raise PRCTInputError("JSONL file changed during the audit")

    it = _row_iter()
    cols = next(it, ())
    if not cols:
        raise PRCTInputError("empty table stream")
    n_cols = len(cols)
    tgt = cols[-1] if default_target is None else default_target
    if target_col is not None:
        tgt = target_col
    if tgt not in cols:
        raise PRCTInputError(f"unknown target column {tgt!r}; available={cols}")
    tgt_idx = cols.index(tgt)

    col_distinct: list[set[Any]] = [set() for _ in range(n_cols)]
    absent_counts = [0] * n_cols
    col_capped = [False] * n_cols
    col_tgt_map: dict[int, dict[Any, Any]] = {j: {} for j in range(n_cols) if j != tgt_idx}
    col_colliding_keys: dict[int, set[Any]] = {j: set() for j in col_tgt_map}
    key_counts = {j: Counter() for j in col_tgt_map}

    n_rows = 0
    while suf == ".jsonl" or row_limit is None or n_rows < row_limit:
        typed_vals = next(it, None)
        if typed_vals is None:
            break
        n_rows += 1
        t_key = typed_reading_key(typed_vals[tgt_idx])
        for j, val in enumerate(typed_vals):
            if val == ("null", "absent"):
                absent_counts[j] += 1
            k = typed_reading_key(val)
            if not col_capped[j]:
                if len(col_distinct[j]) < cap or k in col_distinct[j]:
                    col_distinct[j].add(k)
                else:
                    col_capped[j] = True
            if j in col_tgt_map:
                m = col_tgt_map[j]
                if k not in m:
                    if len(m) == cap:
                        continue
                    m[k] = t_key
                elif m[k] != t_key:
                    col_colliding_keys[j].add(k)
                key_counts[j][k] += 1

    zero_coll_cols = [cols[j] for j in sorted(col_tgt_map) if not col_colliding_keys[j] and not col_capped[j]]
    row_counts = {}
    for j, counts in key_counts.items():
        tracked = sum(counts.values())
        ambiguous = sum(counts[k] for k in col_colliding_keys[j])
        row_counts[cols[j]] = {"consistent": tracked - ambiguous, "ambiguous": ambiguous, "untracked": n_rows - tracked}
    # Compare complete columns first. A lower bound from a truncated column
    # cannot establish that it has fewer conflicts than a fully checked column.
    best_j = min(col_tgt_map, key=lambda j: (col_capped[j], len(col_colliding_keys[j]),
                 row_counts[cols[j]]["ambiguous"]), default=None)
    selected = cols[best_j] if best_j is not None else None
    split = row_counts.get(selected, {"consistent": 0, "ambiguous": 0, "untracked": n_rows})
    if zero_coll_cols:
        headline = f"In {n_rows} streamed rows and {n_cols} columns, each of {zero_coll_cols} has one observed `{tgt}` per key value."
        pers = Persistence.CLOSED
    elif best_j is not None:
        headline = (f"For `{selected}`, {split['ambiguous']} of {n_rows} rows belong to keys with conflicting "
                    f"targets; {split['untracked']} rows have untracked keys.")
        pers = Persistence.DISPLACEABLE if all(col_colliding_keys.values()) else Persistence.UNVERIFIED
    else:
        headline = f"The {n_rows} rows contain only the target column."
        pers = Persistence.UNVERIFIED

    pkt = ObservationPacket(
        whole=n_rows,
        view_for=split["consistent"],
        lift_aft=split["ambiguous"],
        residual_un=split["untracked"],
        carrier_kind=CarrierKind.MIXED,
        persistence=pers,
        recomposed_exact=True,
        minimal_discriminator=headline,
        provenance=f"workbench.stream_table_audit ({p.name})",
        algebra_law="additive",
        unit="rows",
    )
    col_summary = {
        cols[j]: (f"AtLeast({len(col_distinct[j]) + 1})" if col_capped[j] else f"{len(col_distinct[j])} distinct")
        for j in range(n_cols)
    }
    return _make_report(
        kind="tabular_stream_audit", domain=domain,
        title="Streaming Relational Table Audit",
        headline=headline,
        naive_trap="A key that appears only once cannot exhibit conflicting targets. Further rows can change the result.",
        answer={
            "file_bytes": file_bytes,
            "rows_streamed": n_rows,
            "columns": col_summary,
            "target_analyzed": tgt,
            "zero_collision_single_keys": zero_coll_cols,
            "row_counts_by_key_column": row_counts,
            "packet_key_column": selected,
            "single_key_collisions": {cols[j]: len(col_colliding_keys[j]) for j in sorted(col_tgt_map)},
        },
        packet=pkt,
        details={"cols": cols, "max_rows": row_limit, "absent_members": dict(zip(cols, absent_counts)),
                 "capped_columns": [cols[j] for j in range(n_cols) if col_capped[j]]},
    )


def _apply_domain(rep: InspectionReport, domain: str) -> InspectionReport:
    """Apply requested domain lens (preserving auto-detected domain when `domain == 'auto'`)."""
    return rep if normalize_domain_name(domain) == "auto" else rep.in_domain(domain)


def _report_from_closure(
    payload: Any,
    *,
    close: bool = False,
    threshold: Any = None,
    domain: str = "auto",
    target_col: Optional[str] = None,
) -> InspectionReport:
    """Wrap either `analyze()` or iterative `ClosureEngine.close()` into an everyday `InspectionReport`."""
    if close:
        closed = ClosureEngine.close(payload, threshold=threshold, target=target_col, domain=domain)
        trace = closed["trace"]
        final_res = trace[-1]
        pkt = final_res["packet"]
        mods = [t["modality"] for t in trace]
        first_mod = str(mods[0]) if mods else str(final_res["modality"])
        eff_close_domain = domain if normalize_domain_name(domain) != "auto" else infer_domain(kind=first_mod, target=payload)
        fin_det = final_res.get("details")
        ans_close: dict[str, Any] = {
            "rounds": closed["rounds"],
            "converged": closed["converged"],
            "chain_modalities": mods,
            "status": final_res["persistence"],
            "final_result": fin_det,
        }
        if first_mod == "relational_table" and isinstance(fin_det, Mapping):
            for k_tab in (
                "target_analyzed",
                "minimal_determining_column_sets",
                "excluded_unique_id_columns",
                "simpson_reversals",
                "nkots_audit_status",
            ):
                if k_tab in fin_det:
                    ans_close[k_tab] = fin_det[k_tab]
        return _make_report(
            kind=str(final_res["modality"]),
            title=f"Unified Closure Chain ({closed['rounds']} round{'s' if closed['rounds'] != 1 else ''})",
            headline=f"Chain {' -> '.join(mods)}: {pkt.get('minimal_discriminator')}",
            naive_trap="Single-pass heuristics halt before recruiting remaining structural cuts across Faces I-IV.",
            answer=ans_close,
            packet=pkt,
            details=closed,
            domain=eff_close_domain,
            target=payload,
        )
    res = analyze(payload, threshold=threshold, target=target_col, domain=domain)
    pkt = res["packet"]
    kind_s = str(res["modality"])
    raw_disc = str(pkt.get("minimal_discriminator") or f"Completed {kind_s}")
    title_s = f"Unified Analysis ({kind_s})"
    hl_s = raw_disc
    det_s = res.get("details")
    ans_s: dict[str, Any] = {"status": res["persistence"]}
    if isinstance(det_s, Mapping) and kind_s != "text_or_symbol_stream":
        for dk, dv in det_s.items():
            if dk not in ans_s:
                ans_s[dk] = dv
    ans_s["result"] = det_s
    eff_d = normalize_domain_name(domain)
    if kind_s == "text_or_symbol_stream" and eff_d != "prct":
        if isinstance(payload, Mapping):
            keys_p = list(payload.keys())
            title_s = "Unrecognized JSON / Config Dictionary"
            hl_s = (
                f"Config/JSON dict ({len(keys_p)} key(s): {keys_p[:6]}) — no specialized schema matched; "
                f"use compare(left, right) to diff dicts or pass named keys (J, roots, points, rows+views)."
            )
            ans_s = {
                "status": res["persistence"],
                "key_count": len(keys_p),
                "keys": keys_p[:20],
                "preview": {str(k): _fmt_val(v) for k, v in list(payload.items())[:6]},
                "parity_discriminator": raw_disc,
            }
        elif isinstance(payload, str):
            raw_b = payload.encode("utf-8")
            title_s = "Raw Text Signature"
            hl_s = (
                f"Raw text ({len(raw_b)}B, preview={payload[:32]!r}) — no table, CSV, equation, graph, "
                f"or number list matched; pass a valid file path or structured expression."
            )
            ans_s = {
                "status": res["persistence"],
                "byte_length": len(raw_b),
                "preview": payload[:80],
                "parity_discriminator": raw_disc,
            }
    return _make_report(
        kind=kind_s,
        title=title_s,
        headline=hl_s,
        naive_trap="Direct float/naive heuristics omit residual & obstruction certificates.",
        answer=ans_s,
        packet=pkt,
        details=res,
        domain=domain,
        target=payload,
    )


def _coerce_nonabelian_edges(target: Any) -> Optional[dict[str, Any]]:
    """Detect directed matrix-weighted graphs `[(u, v, [[...]]), ...]` for non-abelian holonomy."""
    if not isinstance(target, (list, tuple)) or not target:
        return None
    if not all(isinstance(e, (list, tuple)) and len(e) == 3 and isinstance(e[2], (list, tuple)) and e[2] and isinstance(e[2][0], (list, tuple)) for e in target):
        return None
    labels: list[Any] = []
    seen: dict[Any, int] = {}
    edges_norm: list[tuple[int, int, Any]] = []
    for u, v, mat in target:
        if isinstance(u, (list, tuple, Mapping, bool)) or isinstance(v, (list, tuple, Mapping, bool)):
            return None
        for ep in (u, v):
            if ep not in seen:
                seen[ep] = len(labels)
                labels.append(ep)
        edges_norm.append((seen[u], seen[v], mat))
    return {"num_vertices": len(labels), "edges": edges_norm, "labels": labels}


def _coerce_curve_points(target: Any) -> Optional[list[tuple[Any, Any]]]:
    """Detect rational/numeric 2D sample curves `[(x0, y0), ...]` for Thiele pole recovery."""
    if not isinstance(target, (list, tuple)) or len(target) < 3:
        return None
    if not all(
        isinstance(p, (list, tuple)) and len(p) == 2
        and all(isinstance(v, (int, float, Fraction, str)) and type(v) is not bool for v in p)
        for p in target
    ):
        return None
    try:
        pts_q = [(_to_exact_q(x, "x"), _to_exact_q(y, "y")) for x, y in target]
    except Exception:
        return None
    if len({x for x, _ in pts_q}) != len(pts_q):
        return None
    return pts_q


def inspect(
    target: Any,
    *,
    target_col: Optional[str] = None,
    bounds: Optional[Sequence[Any]] = None,
    compare_to: Any = None,
    threshold: Any = None,
    views: Optional[Mapping[str, Sequence[str]]] = None,
    close: bool = False,
    stream: bool = False,
    domain: str = "auto",
) -> InspectionReport:
    """Universal adaptive entry point across files, tables, equations, graphs, curves, transforms & binaries."""
    rep = _inspect_impl(
        target,
        target_col=target_col,
        bounds=bounds,
        compare_to=compare_to,
        threshold=threshold,
        views=views,
        close=close,
        stream=stream,
        domain=domain,
    )
    return _apply_domain(rep, domain)


def _inspect_impl(
    target: Any,
    *,
    target_col: Optional[str] = None,
    bounds: Optional[Sequence[Any]] = None,
    compare_to: Any = None,
    threshold: Any = None,
    views: Optional[Mapping[str, Sequence[str]]] = None,
    close: bool = False,
    stream: bool = False,
    domain: str = "auto",
) -> InspectionReport:
    if compare_to is not None:
        if isinstance(target, (list, tuple)) and target and isinstance(target[0], (list, tuple)) and not (isinstance(target[0][0], int) and len(target[0]) == 3):
            return solve(target, compare_to, domain=domain)
        return compare(target, compare_to, target_col=target_col, domain=domain)

    df_rows = _coerce_external_dataframe(target)
    if df_rows is not None:
        if views is not None:
            sc_v = PreparedScene.from_any(df_rows)
            return _report_from_closure(
                {"view_join_repair": {"rows": sc_v.rows, "col_names": sc_v.cols, "views": views}},
                close=close,
                threshold=threshold,
                domain=domain,
                target_col=target_col,
            )
        if close:
            return _report_from_closure(
                {"tabular_scene": {"source": df_rows, "target_col": target_col}},
                close=True,
                threshold=threshold,
                domain=domain,
                target_col=target_col,
            )
        return _audit_table_scene(PreparedScene.from_any(df_rows), target_col=target_col, label="dataframe", domain=domain)

    ext_t = _coerce_external_tensor_payload(target)
    if ext_t is not None:
        dt_low = ext_t["dtype"].lower()
        if "int" in dt_low and "uint" not in dt_low and "float" not in dt_low and len(ext_t["shape"]) in (1, 2):
            return _inspect_impl(
                ext_t["py"],
                target_col=target_col,
                bounds=bounds,
                threshold=threshold,
                views=views,
                close=close,
                stream=stream,
                domain=domain,
            )
        return protect_weights(target, domain=domain)

    if views is not None and not isinstance(target, Mapping):
        sc_v = PreparedScene.from_any(target) if isinstance(target, (Path, str, list, tuple)) else target
        if isinstance(sc_v, PreparedScene):
            return _report_from_closure(
                {"view_join_repair": {"rows": sc_v.rows, "col_names": sc_v.cols, "views": views}},
                close=close,
                threshold=threshold,
                domain=domain,
                target_col=target_col,
            )

    # 1. Interval trap, wrapped JSON dict, natural Face dicts, matrix, or ClosureEngine dict
    if isinstance(target, Mapping):
        if ("estimate" in target or "partial_sum" in target) and ("max_error" in target or "remainder_bound" in target):
            est = target.get("estimate", target.get("partial_sum"))
            err = target.get("max_error", target.get("remainder_bound"))
            thr = target.get("threshold", threshold if threshold is not None else 0)
            return check_interval(est, err, thr, domain=domain)
        if "A" in target and "b" in target:
            return solve(target["A"], target["b"], domain=domain)
        norm_t = ClosureEngine.normalize_payload(target, threshold=threshold)
        if norm_t is not target and any(k in norm_t for k, _ in ClosureEngine._KEY_DISPATCH):
            return _report_from_closure(norm_t, close=close, threshold=threshold, domain=domain, target_col=target_col)
        # Paired lane readings or appointments and arrivals can look like
        # equal-length table columns. Keep their declared roles together.
        if any(key in target for key in _TIMING_KEYS) and target_col is None and views is None:
            return _report_from_closure(target, close=close, threshold=threshold, domain=domain)
        unwrapped = _unwrap_json_container(target)
        if unwrapped is not target:
            eff_bounds = bounds if bounds is not None else (target.get("edge_bounds") if isinstance(target, Mapping) else None)
            return _inspect_impl(unwrapped, target_col=target_col, bounds=eff_bounds, threshold=threshold, views=views, close=close, stream=stream, domain=domain)
        if any(k in target for k, _ in ClosureEngine._KEY_DISPATCH):
            return _report_from_closure(target, close=close, threshold=threshold, domain=domain, target_col=target_col)

    # 2. Existing file paths on disk
    if isinstance(target, (Path, str)) and not (isinstance(target, str) and len(target) > 512):
        p = Path(target) if isinstance(target, (Path, str)) else None
        if p is not None and p.is_file():
            suf = p.suffix.lower()
            if suf == ".safetensors":
                st = scan_safetensors(p)
                names = [t["name"] for t in st["tensors"][:6]]
                headline = (
                    f"Indexed {st['tensor_count']} tensors ({st['total_bytes']} bytes, header={st['header_bytes']}B) "
                    f"via binary tw_walk (tw_walk_verified={st['tw_walk_verified']})."
                )
                pkt = ObservationPacket(
                    whole=st["total_bytes"],
                    view_for=st["data_base"],
                    lift_aft=st["total_bytes"] - st["data_base"],
                    residual_un=0,
                    carrier_kind=CarrierKind.ORDERED,
                    persistence=Persistence.CLOSED,
                    recomposed_exact=True,
                    minimal_discriminator=headline,
                    provenance="workbench.inspect (.safetensors)",
                    algebra_law="additive",
                    unit="bytes",
                )
                return _make_report(
                    kind="safetensors_file", domain=domain,
                    title="Headerless .safetensors Binary Inspector",
                    headline=headline,
                    naive_trap="Standard loaders require third-party runtimes or parse full tensor blobs before reporting offsets/layouts.",
                    answer={
                        "tensor_count": st["tensor_count"],
                        "total_bytes": st["total_bytes"],
                        "dtype_counts": st["dtype_counts"],
                        "first_tensors": names,
                    },
                    packet=pkt,
                    details=st,
                )
            if suf in (".csv", ".tsv", ".jsonl"):
                if stream or p.stat().st_size > 2_000_000:
                    return stream_table_audit(p, target_col=target_col, domain=domain)
                if close:
                    return _report_from_closure(p, close=True, threshold=threshold, domain=domain, target_col=target_col)
                return _audit_table_scene(PreparedScene.from_any(p), target_col=target_col, label=p.name, domain=domain)
            if suf == ".json":
                if _is_safetensors_index_path(p):
                    idx_info = scan_safetensors(p)
                    n_sh = int(idx_info["shard_count"])
                    n_ok = len(idx_info["present_shards"])
                    n_miss = len(idx_info["missing_shards"])
                    hl_idx = (
                        f"Sharded .safetensors index: {idx_info['tensor_count']} tensor(s) across "
                        f"{n_ok}/{n_sh} shard(s) ({idx_info['total_bytes']} bytes)."
                    )
                    pkt_idx = ObservationPacket(
                        whole=n_sh, view_for=n_ok, lift_aft=0, residual_un=n_miss,
                        carrier_kind=CarrierKind.ORDERED,
                        persistence=Persistence.CLOSED if n_miss == 0 else Persistence.INCOMPATIBLE,
                        recomposed_exact=(n_miss == 0),
                        minimal_discriminator=hl_idx,
                        provenance="workbench.inspect (.safetensors.index.json)",
                        algebra_law="additive",
                        unit="shards",
                    )
                    return _make_report(
                        kind="safetensors_index", domain=domain,
                        title="Sharded .safetensors Index & Layout Audit",
                        headline=hl_idx,
                        naive_trap="Parsing sharded checkpoints usually loads every shard's weights; tw_walk indexes all shards in O(header) RAM.",
                        answer={
                            "shard_count": n_sh,
                            "present_shards": n_ok,
                            "missing_shards": idx_info["missing_shards"],
                            "tensor_count": idx_info["tensor_count"],
                            "total_bytes": idx_info["total_bytes"],
                            "dtype_counts": idx_info["dtype_counts"],
                            "first_tensors": [t["name"] for t in idx_info["tensors"][:8]],
                        },
                        packet=pkt_idx,
                        details=idx_info,
                    )
                parsed = _payload_json(p.read_text(encoding="utf-8"))
                return _inspect_impl(parsed, target_col=target_col, bounds=bounds, threshold=threshold, views=views, close=close, stream=stream, domain=domain)
            # Full-file bounded-RAM binary audit via Mersenne-61 combine + 1.000x streaming [8,4,4] journal
            if close:
                return _report_from_closure({"epoch_inverse_stream": p}, close=True, threshold=threshold, domain=domain)
            file_sz, h61 = MersenneTessLocalizer.hash_file(p)
            ep = EpochInverse844.stream_file_audit(p)
            headline = (
                f"Binary file ({file_sz}B): full-file Mersenne-61=0x{h61:X}, "
                f"1.000x [8,4,4] journal exact={ep['exact_roundtrip']} across {ep['chunks_streamed']} chunk(s)."
            )
            pkt = ObservationPacket(
                whole=h61, view_for=h61, lift_aft=0, residual_un=0,
                carrier_kind=CarrierKind.PARITY, persistence=Persistence.CLOSED,
                recomposed_exact=bool(ep["exact_roundtrip"]), minimal_discriminator=headline,
                provenance="workbench.inspect (.bin_stream)", algebra_law="xor",
                unit="hash61",
            )
            return _make_report(
                kind="binary_file", domain=domain,
                title="Streaming Binary Integrity & 1.000x [8,4,4] Journal",
                headline=headline,
                naive_trap="Non-associative hashes or truncated head checks miss tail mutations in multi-MB/GB binary streams.",
                answer={
                    "bytes": file_sz,
                    "mersenne_61_hex": f"0x{h61:X}",
                    "epoch_inverse_1x": ep["exact_roundtrip"],
                    "o1_random_access_exact": ep["o1_random_access_exact"],
                    "chunks_streamed": ep["chunks_streamed"],
                },
                packet=pkt,
                details={"mersenne_61": h61, "epoch_inverse": ep},
            )
        if p is not None and p.is_dir():
            skip_dirs = {
                ".git", ".lake", "__pycache__", "node_modules", ".venv", "venv",
                ".mypy_cache", ".pytest_cache", ".ruff_cache", "dist", "build", ".tox", ".eggs",
            }
            max_files = 512
            rel_files: list[str] = []
            truncated = False
            for dirpath, dirnames, filenames in os.walk(p):
                dirnames[:] = sorted(
                    d for d in dirnames
                    if d not in skip_dirs and not d.endswith(".egg-info")
                )
                rel_dir = Path(dirpath).relative_to(p)
                for fn in sorted(filenames):
                    if fn == ".DS_Store":
                        continue
                    fp = Path(dirpath) / fn
                    if fp.is_symlink() or not fp.is_file():
                        continue
                    rel_files.append((rel_dir / fn).as_posix() if rel_dir != Path(".") else fn)
                    if len(rel_files) >= max_files:
                        truncated = True
                        break
                if truncated:
                    break

            ext_counts: Counter[str] = Counter()
            safetensors_list: list[dict[str, Any]] = []
            index_list: list[dict[str, Any]] = []
            tables_list: list[dict[str, Any]] = []
            errors: list[dict[str, str]] = []
            total_bytes = 0
            root_h61 = 0

            for rel in rel_files:
                fp = p / rel
                suf = fp.suffix.lower()
                ext_counts[suf or "(no_ext)"] += 1
                try:
                    sz, h_file = MersenneTessLocalizer.hash_file(fp)
                    total_bytes += sz
                    rel_b = rel.encode("utf-8", errors="replace")
                    h_rel = MersenneTessLocalizer.hash_bytes(rel_b)
                    root_h61 = MersenneTessLocalizer.combine(root_h61, h_rel, len(rel_b))
                    root_h61 = MersenneTessLocalizer.combine(root_h61, h_file, sz)
                except (OSError, PRCTInputError) as exc:
                    errors.append({"file": rel, "error": str(exc)})
                    continue

                if suf == ".safetensors":
                    try:
                        st = scan_safetensors(fp)
                        safetensors_list.append({
                            "file": rel,
                            "tensor_count": st["tensor_count"],
                            "total_bytes": st["total_bytes"],
                            "tw_walk_verified": bool(st["tw_walk_verified"]),
                        })
                        if not st["tw_walk_verified"]:
                            errors.append({"file": rel, "error": "safetensors tw_walk verification failed"})
                    except PRCTInputError as exc:
                        errors.append({"file": rel, "error": str(exc)})
                elif _is_safetensors_index_path(fp):
                    try:
                        idx_info = scan_safetensors(fp)
                        n_miss = len(idx_info["missing_shards"])
                        index_list.append({
                            "file": rel,
                            "shard_count": idx_info["shard_count"],
                            "present_shards": len(idx_info["present_shards"]),
                            "missing_shards": n_miss,
                            "tensor_count": idx_info["tensor_count"],
                        })
                        if n_miss > 0:
                            errors.append({"file": rel, "error": f"{n_miss} missing shard(s)"})
                    except PRCTInputError as exc:
                        errors.append({"file": rel, "error": str(exc)})
                elif suf in (".csv", ".tsv", ".jsonl") and sz <= 25_000_000:
                    try:
                        st_tbl = stream_table_audit(fp, target_col=target_col, domain=domain)
                        ans_t = st_tbl["answer"]
                        tables_list.append({
                            "file": rel,
                            "rows_streamed": ans_t["rows_streamed"],
                            "columns": ans_t["columns"],
                            "zero_collision_single_keys": ans_t["zero_collision_single_keys"],
                        })
                    except PRCTInputError as exc:
                        errors.append({"file": rel, "error": str(exc)})

            err_n = len(errors)
            ok_n = len(rel_files) - err_n
            dir_label = p.resolve().name or str(p)
            trunc_note = f" (capped at {max_files})" if truncated else ""
            if err_n > 0:
                headline = (
                    f"Audited {len(rel_files)} file(s){trunc_note} in {dir_label}/ "
                    f"({total_bytes} bytes, M61=0x{root_h61:X}): {err_n} issue(s) flagged."
                )
            elif safetensors_list or index_list or tables_list:
                headline = (
                    f"Audited {len(rel_files)} file(s){trunc_note} in {dir_label}/ "
                    f"({total_bytes} bytes, M61=0x{root_h61:X}): "
                    f"{len(safetensors_list)} checkpoint(s), {len(index_list)} index(es), "
                    f"{len(tables_list)} table(s), 0 issues."
                )
            else:
                headline = (
                    f"Audited {len(rel_files)} file(s){trunc_note} in {dir_label}/ "
                    f"({total_bytes} bytes, M61=0x{root_h61:X}): all clean (0 issues)."
                )
            pkt_dir = ObservationPacket(
                whole=len(rel_files),
                view_for=ok_n,
                lift_aft=0,
                residual_un=err_n,
                carrier_kind=CarrierKind.MIXED,
                persistence=Persistence.CLOSED if err_n == 0 else Persistence.INCOMPATIBLE,
                recomposed_exact=(err_n == 0),
                minimal_discriminator=headline,
                provenance="workbench.inspect (directory)",
                algebra_law="additive",
                unit="files",
            )
            return _make_report(
                kind="directory_audit",
                domain=domain,
                title="Repository & Directory Integrity Audit",
                headline=headline,
                naive_trap="Passing a directory path usually crashes or hashes the folder name instead of auditing checkpoints, tables, and tree integrity.",
                answer={
                    "directory": str(p),
                    "files_scanned": len(rel_files),
                    "truncated": truncated,
                    "total_bytes": total_bytes,
                    "mersenne_61_hex": f"0x{root_h61:X}",
                    "extension_counts": dict(ext_counts.most_common(12)),
                    "safetensors_files": safetensors_list[:16],
                    "safetensors_indices": index_list[:16],
                    "tables": tables_list[:16],
                    "errors": errors[:16],
                },
                packet=pkt_dir,
                details={
                    "files": rel_files,
                    "extension_counts": dict(ext_counts),
                    "safetensors_files": safetensors_list,
                    "safetensors_indices": index_list,
                    "tables": tables_list,
                    "errors": errors,
                },
            )

    # 3. Special literal `"collatz"`
    if target == "collatz":
        if close:
            return _report_from_closure("collatz", close=True, threshold=threshold, domain=domain)
        col = dissolve_collatz_operators(modulus=24, q_values=(1, 3, 5, 13))
        headline = "The affine formula and complement commute at q=1 over the integers. Modulo 24 the offset q=13 also commutes: its integer difference is 24."
        pkt = ObservationPacket(
            whole=4, view_for=0, lift_aft=4, residual_un=0,
            carrier_kind=CarrierKind.MIXED, persistence=Persistence.CLOSED,
            recomposed_exact=True, minimal_discriminator=headline,
            provenance="workbench.inspect (collatz)", algebra_law="additive",
            unit="commutator_gap",
        )
        return _make_report(
            kind="collatz_dissolve", domain=domain,
            title="Modular-Complement Operator Dissolution (Zero SymPy)",
            headline=headline,
            naive_trap="Power-of-two mod arithmetic matches XOR complement cleanly, masking that composite bases (mod 24) and q!=1 add irreducible commutation defect 2(q-1).",
            answer={"commutator_identity": "2*(q - 1)", "q1_defect": 0, "q3_defect": 4, "all_checks_passed": col["all_exact"]},
            packet=pkt,
            details=col,
        )

    # 4. Equation / JSON string / CSV string / comma-numbers
    if isinstance(target, str):
        st = target.strip()
        if st.startswith(("[", "{")):
            try:
                parsed = _payload_json(st)
            except json.JSONDecodeError:
                pass
            else:
                # A valid request with conflicting readings must reach the
                # caller as an error, not fall through to a text signature.
                return _inspect_impl(parsed, target_col=target_col, bounds=bounds, threshold=threshold, views=views, close=close, stream=stream, domain=domain)
        if "=" in st:
            if close:
                sys_lin = _try_parse_linear_system(st)
                if sys_lin is not None:
                    var_names, A_q, b_q = sys_lin
                    row_scales = [
                        _lcm_ints([q.denominator for q in A_q[i]] + [b_q[i].denominator])
                        for i in range(len(A_q))
                    ]
                    A_z = [[int(A_q[i][j] * row_scales[i]) for j in range(len(var_names))] for i in range(len(A_q))]
                    b_z = [int(b_q[i] * row_scales[i]) for i in range(len(A_q))]
                    return _report_from_closure({"diophantine_z": {"A": A_z, "b": b_z}}, close=True, threshold=threshold, domain=domain)
            return solve(st, domain=domain)
        if "\n" in st and ("," in st.splitlines()[0] or "\t" in st.splitlines()[0]):
            fmt_t = "tsv" if "\t" in st.splitlines()[0] else "csv"
            sc_inline = PreparedScene.from_any(st, fmt=fmt_t)
            if close:
                return _report_from_closure(
                    {"tabular_scene": {"source": sc_inline, "target_col": target_col}},
                    close=True, threshold=threshold, domain=domain, target_col=target_col,
                )
            return _audit_table_scene(sc_inline, target_col=target_col, label="inline_table", domain=domain)
        if "," in st:
            parts_csv = [p.strip() for p in st.split(",")]
            # Keep integer spelling for dispatch. Converting the same ticks
            # to Fractions here sends them to the weight inspector instead.
            if any(parts_csv) and all(not p or re.fullmatch(r"[+-]?[0-9]+", p) for p in parts_csv):
                if not all(parts_csv):
                    raise PRCTInputError("empty integer position would renumber later observations")
                return _inspect_impl([int(p) for p in parts_csv], target_col=target_col, bounds=bounds,
                                     threshold=threshold, views=views, close=close, stream=stream, domain=domain)
            if parts_csv and all(p.lower().startswith("0x") for p in parts_csv):
                return protect_weights(parts_csv, u16_words=True, domain=domain)
            try:
                nums = _parse_num_list(st)
                return _inspect_impl(nums, target_col=target_col, bounds=bounds, threshold=threshold, views=views, close=close, stream=stream, domain=domain)
            except PRCTInputError:
                pass

    # 5. List / tuple inputs
    if isinstance(target, (bytes, bytearray)):
        raw_b = bytes(target)
        if close:
            return _report_from_closure({"epoch_inverse_stream": raw_b}, close=True, threshold=threshold, domain=domain)
        h61 = MersenneTessLocalizer.hash_bytes(raw_b)
        ep = EpochInverse844.roundtrip_verify(raw_b)
        headline = f"Byte stream ({len(raw_b)}B): Mersenne-61=0x{h61:X}, 1.000x [8,4,4] journal exact={ep['exact_roundtrip']}."
        pkt = ObservationPacket(
            whole=h61, view_for=h61, lift_aft=0, residual_un=0,
            carrier_kind=CarrierKind.PARITY, persistence=Persistence.CLOSED,
            recomposed_exact=ep["exact_roundtrip"], minimal_discriminator=headline,
            provenance="workbench.inspect (bytes)", algebra_law="xor",
            unit="hash61",
        )
        return _make_report(
            kind="binary_stream", domain=domain, title="Byte Stream Integrity & 1.000x Journal",
            headline=headline,
            naive_trap="Naive XOR loses byte order (`AB == BA`); rotating Mersenne folding preserves permutation sensitivity cleanly.",
            answer={
                "bytes": len(raw_b),
                "mersenne_61_hex": f"0x{h61:X}",
                "epoch_inverse_1x": ep["exact_roundtrip"],
                "o1_random_access_exact": ep["o1_random_access_exact"],
            },
            packet=pkt, details=ep,
        )

    if isinstance(target, (list, tuple)) and target:
        nonab = _coerce_nonabelian_edges(target)
        if nonab is not None:
            return _report_from_closure({"nonabelian_holonomy": nonab}, close=close, threshold=threshold, domain=domain)
        pts_2d = _coerce_curve_points(target)
        if pts_2d is not None:
            return _report_from_closure({"spectral_bridge": {"points": pts_2d}}, close=close, threshold=threshold, domain=domain)
        coerced_g = _coerce_graph_edges(target, bounds=bounds)
        if coerced_g is not None:
            edges_mapped, labels, eff_bounds, custom_lbls = coerced_g
            nv = len(labels)
            hh = hodge_helmholtz_graph_solve(nv, edges_mapped, edge_bounds=eff_bounds)
            if close and not hh["cycle_consistent_but_metric_impossible"]:
                return _report_from_closure(edges_mapped, close=True, threshold=threshold, domain=domain)
            pot_display: Any = (
                {str(labels[i]): hh["potential_phi"][i] for i in range(nv)}
                if custom_lbls
                else hh["potential_phi"]
            )
            n_fault_edges = 0
            unresolved_edges = 0
            if hh["cycle_consistent_but_metric_impossible"]:
                viols = hh["physical_bound_violations"]
                viol_idx = {v["edge_index"] for v in viols if isinstance(v, Mapping) and "edge_index" in v}
                n_fault_edges = len(viol_idx) if viol_idx else min(len(edges_mapped), len(viols))
                headline = f"LOOP-ZERO BOUND TRAP: cycles sum to 0, yet {len(viols)} edge(s) exceed physical bounds!"
                naive_trap = "Cycle-only Kirchhoff checks declare consistency even under arbitrary vertex bias shifts hiding bound overflows."
                ans = {"conservative": True, "bound_violations": viols, "potential_phi": pot_display}
                pers = Persistence.INCOMPATIBLE
                recomp = False
            elif hh["exact_conservative"]:
                headline = f"Graph flow is conservative ({nv} nodes, {len(edges_mapped)} edges) with exact potential phi."
                naive_trap = "No hidden faults or bound violations detected."
                ans = {"conservative": True, "potential_phi": pot_display,
                       "fixed_edge_corrections": (0,) * len(edges_mapped),
                       "fixed_grounded_potentials": [
                           {"vertex": label, "phi": phi}
                           for label, phi in zip(labels, hh["potential_phi"])
                       ]}
                pers = Persistence.CLOSED
                recomp = True
            else:
                cfd = sparse_cographic_fault_decode(nv, edges_mapped, max_faults=2)
                hyps = cfd.get("hypotheses", ())
                def candidate(h):
                    indices = h["fault_edges"]
                    phi = h["potential_phi"]
                    return {
                        "fault_edges": indices,
                        "fault_edge_labels": [
                            f"{labels[edges_mapped[i][0]]}->{labels[edges_mapped[i][1]]}" for i in indices
                        ] if custom_lbls else None,
                        "fault_values": h["fault_values"],
                        "zero_smear_potential": {str(labels[i]): phi[i] for i in range(nv)} if custom_lbls else phi,
                    }

                candidates = [candidate(h) for h in hyps]
                unique = len(candidates) == 1
                corrections = cfd["fixed_edge_corrections"]
                n_fault_edges = sum(v is not None and v != 0 for v in corrections)
                unresolved_edges = corrections.count(None)
                ans = {
                    "conservative": False,
                    "fault_edges": None, "fault_edge_labels": None,
                    "fault_values": None, "zero_smear_potential": None,
                    "minimum_repairs": candidates,
                    "fixed_edge_corrections": corrections,
                    "fixed_grounded_potentials": [
                        {"vertex": labels[v["vertex"]], "phi": v["phi"]}
                        for v in cfd["l1c_immune_vertices"]
                    ],
                    "l2_smeared_potential": pot_display,
                    "cut_distance_lambda": cfd["cut_distance_lambda"],
                }
                if unique:
                    ans.update(candidates[0])
                    ids = ans["fault_edge_labels"] if custom_lbls else list(ans["fault_edges"])
                    headline = f"One minimum repair isolates {n_fault_edges} faulted edge(s) {ids}."
                elif candidates:
                    headline = f"{len(candidates)} minimum repairs agree with the readings. No unique repair."
                else:
                    headline = "No conservative repair within two edge faults."
                naive_trap = f"Least squares returns {_fmt_val(pot_display)}. These fitted values alone cannot identify which edge failed."
                if unique:
                    pers = Persistence.REPAIRABLE
                elif candidates:
                    pers = Persistence.DISPLACEABLE
                else:
                    pers = Persistence.INCOMPATIBLE
                recomp = unique
            pkt = ObservationPacket(
                whole=len(edges_mapped), view_for=len(edges_mapped) - n_fault_edges - unresolved_edges,
                lift_aft=n_fault_edges, residual_un=unresolved_edges,
                carrier_kind=CarrierKind.MIXED, persistence=pers, recomposed_exact=recomp,
                minimal_discriminator=headline, provenance="workbench.inspect (graph)", algebra_law="additive",
                unit="edges",
            )
            return _make_report(
                kind="graph_network", domain=domain, title="Graph Flow & Zero-Smear Fault Locator",
                headline=headline, naive_trap=naive_trap, answer=ans, packet=pkt, details=hh,
            )
        # Equations list (e.g. ["2x + 4y = 1", "6y = 6"])
        if all(isinstance(x, str) and "=" in x for x in target):
            return solve("; ".join(target), domain=domain)
        # Table rows (list[dict])
        if all(isinstance(r, Mapping) for r in target):
            if close:
                return _report_from_closure(
                    {"tabular_scene": {"source": target, "target_col": target_col}},
                    close=True, threshold=threshold, domain=domain, target_col=target_col,
                )
            return _audit_table_scene(PreparedScene.from_any(target), target_col=target_col, label="rows", domain=domain)
        # Matrix -> SNF torsion + Q-LLL lattice basis + flat-view stretch/curl + symmetric Faddeev-Leverrier inertia
        if all(isinstance(r, (list, tuple)) for r in target) and all(isinstance(x, int) and not isinstance(x, bool) for r in target for x in r):
            snf = smith_normal_form_Z(target)
            tor = snf["torsion_factors"]
            unit_piv = max(0, snf["rank"] - len(tor))
            n_rows_m = len(target)
            n_cols_m = len(target[0]) if n_rows_m else 0
            is_square_m = n_rows_m > 0 and n_rows_m == n_cols_m
            stretch_summary: Optional[dict[str, Any]] = None
            inertia_summary: Optional[dict[str, Any]] = None
            lll_summary: Optional[dict[str, Any]] = None
            extra_det: dict[str, Any] = {"snf": snf}
            if is_square_m and n_rows_m <= 8:
                from .geometry import analyze_flat_view_stretch

                try:
                    sc_m = analyze_flat_view_stretch(target)
                    stretch_summary = {
                        "regime": sc_m["stretch_curl_regime"],
                        "det_J": sc_m["det_J"],
                        "has_rotational_curl": sc_m["has_rotational_curl"],
                    }
                    extra_det["flat_view_stretch"] = sc_m
                except PRCTInputError:
                    pass
                is_sym_m = all(target[i][j] == target[j][i] for i in range(n_rows_m) for j in range(i + 1, n_rows_m))
                if is_sym_m:
                    from .frontiers import faddeev_leverrier_inertia_Q

                    try:
                        fl_m = faddeev_leverrier_inertia_Q(target)
                        inertia_summary = {
                            "charpoly": fl_m["charpoly"],
                            "inertia": fl_m["inertia"],
                            "is_psd": fl_m["is_psd"],
                            "is_pd": fl_m["is_pd"],
                        }
                        extra_det["faddeev_leverrier_inertia"] = fl_m
                    except PRCTInputError:
                        pass
            if 1 <= n_rows_m <= 8 and n_cols_m <= 8 and snf["rank"] == n_rows_m:
                from .frontiers import lll_reduce_Z

                try:
                    lll_m = lll_reduce_Z(target)
                    lll_summary = {
                        "reduced_basis": lll_m["reduced_basis"],
                        "det_U": lll_m["det_U"],
                        "all_exact": lll_m["all_exact"],
                    }
                    extra_det["lll_reduce_Z"] = lll_m
                except PRCTInputError:
                    pass
            headline = (
                f"Integer SNF invariant factors {snf['invariant_factors']}: "
                + (f"torsion mod {list(tor)} blocks solutions invisible over Q." if tor else "unimodular / torsion-free.")
            )
            pkt = ObservationPacket(
                whole=len(snf["D"]), view_for=unit_piv, lift_aft=len(tor),
                residual_un=len(snf["D"]) - snf["rank"],
                carrier_kind=CarrierKind.ORDERED,
                persistence=Persistence.DISPLACEABLE if tor else Persistence.CLOSED,
                recomposed_exact=True, minimal_discriminator=headline,
                provenance="workbench.inspect (matrix_Z)", algebra_law="additive",
                unit="snf_rows",
            )
            ans_mat: dict[str, Any] = {
                "rank": snf["rank"],
                "invariant_factors": snf["invariant_factors"],
                "torsion": tor,
                "double_annihilator_dim": {
                    "dim_row_A": snf["rank"],
                    "dim_ker_A": n_cols_m - snf["rank"],
                    "cols": n_cols_m,
                },
            }
            if stretch_summary is not None:
                ans_mat["flat_view_stretch_curl"] = stretch_summary
            if inertia_summary is not None:
                ans_mat["symmetric_charpoly_inertia"] = inertia_summary
            if lll_summary is not None:
                ans_mat["lll_reduced_basis"] = lll_summary
            return _make_report(
                kind="integer_matrix", domain=domain, title="Smith Normal Form, Lattice & Spectral Matrix Audit",
                headline=headline,
                naive_trap="Rational rank sees full invertibility while missing finite integral torsion, lattice basis skewness, and rotational curl.",
                answer=ans_mat,
                packet=pkt,
                details=extra_det,
                method={"hand_check_witness": {"invariant_factors": snf["invariant_factors"], "torsion": tor, "lll_basis": lll_summary["reduced_basis"] if lll_summary else None}},
            )
        # Integer timestamp/monotone step sequence, exact rational recurrence, or BF16 float/weight vector
        if all(isinstance(x, (int, float, Fraction)) and not isinstance(x, bool) for x in target):
            if len(target) >= 4 and all(type(x) is int for x in target):
                from .frontiers import discover_minimal_recurrence_Q

                rec_q: Optional[dict[str, Any]] = None
                if len(target) <= 64:
                    rec_raw = discover_minimal_recurrence_Q(target)
                    if rec_raw is not None:
                        d_r = int(rec_raw["order"])
                        coeffs_r = rec_raw["coeffs"]
                        next_term = sum(
                            (coeffs_r[j] * Fraction(target[len(target) - 1 - j]) for j in range(d_r)),
                            Fraction(0),
                        )
                        rec_q = {
                            "order": d_r,
                            "coeffs": coeffs_r,
                            "next_predicted_term": next_term,
                            "hankel_det": rec_raw["hankel_det"],
                            "next_hankel_det": rec_raw["next_hankel_det"],
                            "overdetermined_eqs": rec_raw["overdetermined_eqs"],
                        }

                diffs = [target[i + 1] - target[i] for i in range(len(target) - 1)]
                if all(d >= 0 for d in diffs) and target[-1] > target[0]:
                    pos_diffs = [d for d in diffs if d > 0]
                    modal_p = Counter(pos_diffs).most_common(1)[0][0]
                    tj = analyze_timing_and_jitter_differentials(ticks=target, period=modal_p)
                    # Equal endpoints can hide opposite excursions. Recover
                    # each gap before deciding uniformity, even on older reports.
                    arr = _checked_arrival_timing(tj.get("arrival_timing"), ticks=target, period=modal_p)
                    arr["period_source"] = "first_modal_positive_gap"
                    # This period was selected here. It was never a condition
                    # on which earlier events could match the last one.
                    arr["last_error"] = _last_error(arr)
                    tj["arrival_timing"] = arr
                    resids = arr["ll19_step_residuals"]
                    gap_enc = GapNotSpaceCodec.encode(target) if all(d > 0 for d in diffs) else None
                    changed = [k for k, r in enumerate(resids, 1) if r]
                    if changed and rec_q is not None and rec_q["order"] >= 2 and rec_q["next_hankel_det"] == 0:
                        headline = (
                            f"Exact order-{rec_q['order']} linear recurrence found (coeffs={_fmt_val(rec_q['coeffs'])}, "
                            f"next={_fmt_val(rec_q['next_predicted_term'])}). "
                            f"{len(changed)} gaps differ from P={modal_p}."
                        )
                        pers = Persistence.CLOSED
                    elif changed:
                        headline = (
                            f"With period {modal_p}, the gap first differs at event {changed[0]} "
                            f"(counting from 0)."
                        )
                        pers = Persistence.DISPLACEABLE
                    else:
                        headline = f"Exact uniform integer progression (step={modal_p}, zero jitter across {len(target)} samples)."
                        pers = Persistence.CLOSED
                    if changed:
                        shifts = arr["un_turn_changes"]
                        headline += (f" First turn change {shifts[0][1]:+d} at event {shifts[0][0]}."
                                     if shifts else " No whole-turn offset.")
                    tot_span = Fraction(target[-1] - target[0])
                    est_span = Fraction(modal_p * (len(target) - 1))
                    pkt = ObservationPacket(
                        whole=tot_span,
                        view_for=est_span,
                        lift_aft=Fraction(0),
                        residual_un=tot_span - est_span,
                        carrier_kind=CarrierKind.ORDERED,
                        persistence=pers,
                        recomposed_exact=True,
                        minimal_discriminator=headline,
                        provenance="workbench.inspect (integer_sequence_timing)",
                        algebra_law="additive",
                        unit="ticks",
                    )
                    ans_seq: dict[str, Any] = {
                        "sample_count": len(target),
                        "nominal_step_period": modal_p,
                        "step_residuals": resids,
                        **{key: arr[key] for key in (
                            "period_source", "mean_drift_per_step", "minimum_jitter_bound", "free_clock", "last_error",
                            "un_cycle_slip_indices", "un_full_turn_slips", "un_turn_changes",
                            "has_un_period_slip", "nt_signed_phase_offsets",
                        )},
                        "gap_not_space_voids": gap_enc["excluded_void_count"] if gap_enc else None,
                    }
                    if rec_q is not None:
                        ans_seq["minimal_recurrence"] = rec_q
                    return _make_report(
                        kind="timing_sequence", domain=domain,
                        title="Monotone Integer Sequence, Clock Jitter & Exact Recurrence Audit",
                        headline=headline,
                        naive_trap="Use the most frequent positive gap, taking the first in a tie. A turn offset can persist or return to zero. It does not prove an event was lost.",
                        answer=ans_seq,
                        packet=pkt,
                        details={"timing_jitter": tj, "gap_not_space": gap_enc, "minimal_recurrence": rec_q},
                        method={"hand_check_witness": rec_q if rec_q is not None else {"step_residuals": resids}},
                    )
                if rec_q is not None:
                    headline = (
                        f"Discovered exact order-{rec_q['order']} rational recurrence "
                        f"(coeffs={_fmt_val(rec_q['coeffs'])}, det(H_{{d+1}})=0, next={_fmt_val(rec_q['next_predicted_term'])})."
                    )
                    pkt_r = ObservationPacket(
                        whole=len(target),
                        view_for=len(target) - rec_q["order"],
                        lift_aft=rec_q["order"],
                        residual_un=0,
                        carrier_kind=CarrierKind.ORDERED,
                        persistence=Persistence.CLOSED,
                        recomposed_exact=True,
                        minimal_discriminator=headline,
                        provenance="workbench.inspect (rational_recurrence_sequence)",
                        algebra_law="additive",
                        unit="terms",
                    )
                    return _make_report(
                        kind="rational_recurrence_sequence",
                        domain=domain,
                        title="Exact Rational Minimal Recurrence & Hankel Collapse",
                        headline=headline,
                        naive_trap="Polynomial regression or floating-point FFT misses exact rational linear recurrences and Hankel rank collapse.",
                        answer={
                            "sample_count": len(target),
                            "minimal_recurrence": rec_q,
                        },
                        packet=pkt_r,
                        details={"minimal_recurrence": rec_q},
                        method={"hand_check_witness": rec_q},
                    )
            return protect_weights(target, domain=domain)

    # 6. Fallback via unified ClosureEngine
    return _report_from_closure(
        target,
        close=close,
        threshold=threshold,
        domain=domain,
        target_col=target_col,
    )


def _build_closure_trace_preview(source: Any, *, domain: str = "auto") -> dict[str, Any]:
    """Build a compact JSON-safe ClosureEngine trace + transition graph + cross-domain map payload for HTML explorer cards."""
    norm_dom = normalize_domain_name(domain)
    inferred_src_dom = norm_dom
    if source is None:
        sample = ClosureEngine.close({"b16_words": [0x3F80 + i * 0x10 for i in range(16)]})
        if norm_dom == "auto":
            inferred_src_dom = "ml"
    elif isinstance(source, InspectionReport):
        if norm_dom == "auto":
            inferred_src_dom = str(source.get("domain") or infer_domain(kind=str(source.get("kind", ""))))
        det = source.get("details")
        if isinstance(det, Mapping) and isinstance(det.get("trace"), (list, tuple)):
            sample = dict(det)
        else:
            sample = {
                "rounds": 1,
                "converged": True,
                "trace": (
                    {
                        "modality": source.get("kind", "inspection"),
                        "faces_used": ("Workbench",),
                        "persistence": source.get("packet", {}).get("persistence", "CLOSED"),
                        "packet": source.get("packet", {}),
                    },
                ),
            }
    else:
        try:
            norm = ClosureEngine.normalize_payload(source) if isinstance(source, Mapping) else source
            sample = ClosureEngine.close(norm)
        except Exception:
            rep_s = inspect(source, domain=domain)
            return _build_closure_trace_preview(rep_s, domain=domain)
    steps = []
    for idx, step in enumerate(sample.get("trace", ()), start=1):
        pkt = step.get("packet", {})
        raw_disc = str(pkt.get("minimal_discriminator") or "")
        steps.append({
            "round": idx,
            "modality": step.get("modality", "step"),
            "faces_used": list(step.get("faces_used", ())),
            "persistence": step.get("persistence", pkt.get("persistence", "")),
            "whole": _fmt_val(pkt.get("whole")),
            "FOR_view": _fmt_val(pkt.get("FOR_view")),
            "AFT_lift": _fmt_val(pkt.get("AFT_lift")),
            "UN_residual": _fmt_val(pkt.get("UN_residual")),
            "double_entry_verified": bool(pkt.get("double_entry_verified", False)),
            "algebra_law": pkt.get("algebra_law", "additive"),
            "next_cut": pkt.get("next_cut"),
            "discriminator": raw_disc,
        })
    if inferred_src_dom == "auto":
        first_mod = str(steps[0]["modality"]) if steps else ""
        inferred_src_dom = infer_domain(modality=first_mod, target=source)
    return {
        "rounds": len(steps),
        "converged": bool(sample.get("converged", True)),
        "active_domain": inferred_src_dom,
        "steps": steps,
        "transition_graph": list(ClosureEngine.transition_table()),
        "domain_profiles": PRCT_DOMAIN_PROFILES,
        "concept_map": map_domains()["concepts"],
    }


def generate_report(
    out_path: str | Path | None = None,
    source: Any = None,
    *,
    domain: str = "auto",
) -> dict[str, Any]:
    """Generate a self-contained zero-dependency interactive HTML workbook with live domain adaptation."""
    user_section_html = ""
    rep: Optional[InspectionReport] = None
    if source is not None:
        rep = source.in_domain(domain) if (isinstance(source, InspectionReport) and normalize_domain_name(domain) != "auto") else (source if isinstance(source, InspectionReport) else inspect(source, domain=domain))
        dv_u = rep.get("domain_view", {})
        ans_rows = "".join(
            f"<tr><th>{_html.escape(str(k))}</th><td><code>{_html.escape(_fmt_val(v, full=rep['kind'] in ('timing_stream', 'timing_sequence')))}</code></td></tr>"
            if k != "result" or rep["kind"] != "timing_stream" else ""
            for k, v in (rep.get("answer", {}) if isinstance(rep.get("answer"), Mapping) else {"result": rep.get("answer")}).items()
        )
        user_section_html = f"""
        <section class="card highlight" id="live_user_card">
          <h2>Live Target Inspection: {_html.escape(str(rep.get('title', 'Inspection')))} <span class="pill" id="live_user_dom_pill">{_html.escape(str(dv_u.get('domain_title', rep.get('domain', 'plain'))))}</span></h2>
          <p class="headline" id="live_user_headline">{_html.escape(str(rep.get('headline', '')))}</p>
          <p class="trap"><strong>What standard tools miss:</strong> {_html.escape(str(rep.get('naive_trap', '')))}</p>
          <p class="muted" id="live_user_balance"><code>{_html.escape(str(dv_u.get('balance_labeled', '')))}</code></p>
          <table>{ans_rows}</table>
        </section>
        """

    trace_payload = _build_closure_trace_preview(rep if rep is not None else source, domain=domain)
    trace_json_safe = json.dumps(_json_safe(trace_payload)).replace("<", "\\u003c")

    from ._html_ui import render_explorer_html

    html_doc = render_explorer_html(
        user_section_html=user_section_html,
        trace_json_safe=trace_json_safe,
        active_domain_json=json.dumps(str(normalize_domain_name(domain))),
    )
    written_path: Optional[str] = None
    if out_path is not None:
        p = Path(out_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(html_doc, encoding="utf-8")
        written_path = str(p)
    return {
        "status": "GENERATED",
        "path": written_path,
        "byte_length": len(html_doc.encode("utf-8")),
        "domain": trace_payload["active_domain"],
        "html": html_doc if written_path is None else None,
    }


def make_report_httpd(
    source: Any = None,
    *,
    host: str = "127.0.0.1",
    port: int = 0,
    domain: str = "auto",
) -> Any:
    """Create a stdlib local HTTP server exposing the adaptive HTML UI + `/api/analyze` & `/api/domains` endpoints."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import parse_qs, urlparse

    default_domain = normalize_domain_name(domain)
    html_bytes = (generate_report(source=source, domain=default_domain)["html"] or "").encode("utf-8")

    class _PRPHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _send_json(self, code: int, obj: Any) -> None:
            raw = json.dumps(_json_safe(obj)).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path == "/":
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html_bytes)))
                self.end_headers()
                self.wfile.write(html_bytes)
                return
            if parsed.path == "/health":
                from .bitspace import live_lean_theorem_inventory

                lean_n = live_lean_theorem_inventory()["theorem_count"]
                self._send_json(200, {"status": "OK", "transition_edges": len(ClosureEngine.transition_table()), "lean_theorems": lean_n, "domains": tuple(PRCT_DOMAIN_PROFILES.keys())})
                return
            if parsed.path == "/api/domains":
                qs = parse_qs(parsed.query)
                concept = qs.get("concept", [None])[0]
                self._send_json(200, map_domains(concept))
                return
            self._send_json(404, {"error": f"not found: {self.path}"})

        def do_POST(self) -> None:  # noqa: N802
            if self.path != "/api/analyze":
                self._send_json(404, {"error": f"not found: {self.path}"})
                return
            try:
                clen = min(1_048_576, max(0, int(self.headers.get("Content-Length", "0"))))
                body = self.rfile.read(clen) if clen else b"{}"
                req = _payload_json(body.decode("utf-8"), envelope=True)
                if not isinstance(req, Mapping) or "input" not in req:
                    raise PRCTInputError("expected an object with an input field")
                raw_val = req["input"]
                close_flag = req.get("close", True)
                if not isinstance(close_flag, bool):
                    raise PRCTInputError("close must be true or false")
                req_dom = normalize_domain_name(req.get("domain", default_domain))
                rep = inspect(raw_val, close=close_flag, domain=req_dom)
                self._send_json(
                    200,
                    {
                        "kind": rep["kind"],
                        "domain": rep["domain"],
                        "domain_view": rep["domain_view"],
                        "title": rep["title"],
                        "headline": rep["headline"],
                        "answer": rep["answer"],
                        "packet": rep["packet"],
                        "trace_preview": _build_closure_trace_preview(rep, domain=req_dom),
                    },
                )
            except (PRCTInputError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                self._send_json(400, {"error": str(exc)})
            except Exception as exc:
                self._send_json(500, {"error": str(exc)})

    return ThreadingHTTPServer((host, exact_int(port, "port")), _PRPHandler)


def serve_report_http(
    out_path: str | Path | None = None,
    source: Any = None,
    *,
    host: str = "127.0.0.1",
    port: int = 8765,
    open_browser: bool = True,
    domain: str = "auto",
) -> dict[str, Any]:
    """Launch the zero-dependency local PRCT HTTP workbench UI until interrupted."""
    if out_path is not None:
        generate_report(out_path=out_path, source=source, domain=domain)
    srv = make_report_httpd(source=source, host=host, port=port, domain=domain)
    actual_port = srv.server_address[1]
    url = f"http://{host}:{actual_port}/"
    print(f"PRCT THE ONE workbench serving at {url} (Ctrl+C to stop)")
    if open_browser:
        import webbrowser
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return {"status": "STOPPED", "url": url, "port": actual_port}


def showcase_plain_summary(domain: str = "auto") -> dict[str, Any]:
    """Run THE ONE end-to-end showcase with domain-adaptive naive-vs-exact lessons alongside machine checks."""
    dom = normalize_domain_name(domain)
    raw = showcase()
    examples = {
        "1_integer_torsion_trap": solve("2x + 4y = 1; 6y = 6", domain=dom).get("headline"),
        "2_truncation_trap": check_interval("1001/1000", "1/100", 1, domain=dom).get("headline"),
        "3_bf16_wind13_vs_hamming": protect_weights([0.99609375, 1.0, 1.125, -1.0] * 4, domain=dom).get("headline"),
        "4_zero_smear_graph_fault": inspect([(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)], domain=dom).get("headline"),
        "5_loop_zero_bound_violation": inspect([(0, 1, 11), (1, 2, -9), (0, 2, 2)], bounds=[1, 1, 2], domain=dom).get("headline"),
        "6_simpson_causal_reversal": causal_effect(
            [{"z": 0, "x": 1, "y": 1}] * 24 + [{"z": 0, "x": 1, "y": 0}] * 6
            + [{"z": 0, "x": 0, "y": 1}] * 9 + [{"z": 0, "x": 0, "y": 0}] * 1
            + [{"z": 1, "x": 1, "y": 1}] * 3 + [{"z": 1, "x": 1, "y": 0}] * 7
            + [{"z": 1, "x": 0, "y": 1}] * 12 + [{"z": 1, "x": 0, "y": 0}] * 18,
            "x", "y", domain=dom,
        ).get("headline"),
        "7_scope_enlargement_drift": compare(
            [{"k": 1, "y": 10}, {"k": 2, "y": 20}],
            [{"k": 1, "y": 10}, {"k": 2, "y": 20}, {"k": 1, "y": 99}],
            domain=dom,
        ).get("headline"),
    }
    return {
        "all_exact": raw["all_exact"],
        "domain": dom,
        "headline_examples": examples,
        "raw_showcase": raw,
    }


def capabilities() -> dict[str, Any]:
    """Return a live self-derived map of every analytical, bitspace, silicon, topology, discrete, and Lean 4 capability."""
    from .bitspace import live_lean_theorem_inventory, self_audit_package
    from .ecosystem import discover_ecosystem

    lean_inv = live_lean_theorem_inventory()
    pkg_inv = self_audit_package()
    live_lean_n = lean_inv["theorem_count"]
    live_suite_n = pkg_inv["discovered_suite_count"]

    return {
        "pillars": (
            {
                "name": "Equations, Lattices, Torsion & Intervals",
                "summary": "Exact Z/Q linear, Smith Normal Form torsion, Q-LLL lattice reduction, Hensel lifts, Hankel recurrences & certified truncation bounds.",
                "python_api": ("solve", "check_interval", "smith_normal_form_Z", "solve_diophantine_Z", "lll_reduce_Z", "hensel_lift_root", "discover_minimal_recurrence_Q", "CertifiedInterval"),
                "cli_commands": ("solve", "inspect", "aha"),
            },
            {
                "name": "Tables, Schema Repairs & Causal do-Calculus",
                "summary": "Simpson reversals, pairwise XOR confounders, pandas/polars DataFrame & streaming CSV checks, and irredundant view joins.",
                "python_api": ("causal_effect", "stream_table_audit", "compare", "scope_enlargement_audit", "audit_and_repair_views"),
                "cli_commands": ("causal", "compare", "inspect --stream", "synthesize-scene", "repair-views", "reciprocal-match"),
            },
            {
                "name": "Networks, Simplicial Homology, Stabilizers & Holonomy",
                "summary": "Zero-smear cographic faults, simplicial Z-torsion & cup pairings, persistent homology, F2 Pauli stabilizers, Tutte polynomials, tropical cycle-means, Theorem T transfer & Gram coherence.",
                "python_api": ("inspect", "simplicial_hodge_and_torsion", "persistent_homology_Q", "audit_quantum_stabilizer", "graph_tutte_polynomial", "tropical_max_cycle_mean", "congruence_obstruction_transfer", "gram_loop_phase_coherence", "hodge_helmholtz_graph_solve", "sparse_cographic_fault_decode", "nonabelian_graph_holonomy"),
                "cli_commands": ("inspect --bounds", "holonomy-mesh"),
            },
            {
                "name": "BF16 Weight Compression, Sharded .safetensors & Zero-RAM ECC",
                "summary": "Bit-exact Wind13 compression (multi-tier & chunked), 16.0 bpw SECDED + catastrophic MISS exponent recovery, RS(15,11), and mean-centered exact GEMV cascades.",
                "python_api": ("protect_weights", "heal_weights", "scan_safetensors", "audit_safetensors_weights", "Wind13Codec", "BF16SecdedInplace", "GF16ZeroByteECC", "JewelGemvEngine"),
                "cli_commands": ("weights", "compare"),
            },
            {
                "name": "Pure Bitspace Algebra, Emergent Mersenne, Multi-Pitch Phase & CRT Membranes",
                "summary": "Pure-bitwise Kogge-Stone/EAC arithmetic, universal 16-op crossing lens with automatic GF(2) operator classification, arbitrary-width [2^m, 2^m-m-1, 4] SEC-DED, self-sizing Mersenne tessellation & continuous delta streams, coprime-phase WHT dissolution, layout-vs-value permutation separation, carry-free RRNS CRT membranes, and live AST self-audit.",
                "python_api": ("audit_bitspace_playdough", "universal_crossing_lens", "classify_binary_operator", "dynamic_secded_encode", "dynamic_secded_decode", "eac_add", "emergent_mersenne_tessellate", "emergent_mersenne_localize", "continuous_delta_stream", "coprime_phase_dissolve", "audit_layout_vs_value_middle", "rrns_crt_membrane", "audit_self_consistency_fixed_point", "self_audit_package"),
                "cli_commands": ("bitspace", "bitspace --self-audit", "bitspace --classify", "bitspace --layout"),
            },
            {
                "name": "Spectral Poles, Periodic Base-Shear, V4 & Timing/Control",
                "summary": "Thiele/Jacobi rational poles, O(m) cyclotomic base-shear unblinding, asymmetric window resolution & flux, flat-view stretch+curl, Klein-4 syzygies, arrival jitter & lag-flush stabilization.",
                "python_api": ("analyze", "thiele_rational_aha", "v4_klein_projector_syzygy", "invert_base_shear_eq75", "audit_asymmetric_window_resolution", "analyze_flat_view_stretch", "analyze_timing_and_jitter_differentials", "clock_from_contacts", "lane_masks", "rank_one_order"),
                "cli_commands": ("perspective", "tessellate", "cyclotomic-shear", "timing-jitter", "analyze-residuals", "wrap-cleave", "postlinear"),
            },
            {
                "name": "Discrete Parity Codes, Streams & Collatz Order/Inverse",
                "summary": "1.000x [8,4,4] EpochInverse O(1) journaling, Mersenne-61 associative file diffs, Golay [24,12,8], rank-free H_inf unbounded tessellation (UT0-UT8), pure-order downward inversions & O(k) 2-adic Collatz inverse.",
                "python_api": ("dissolve_collatz_operators", "collatz_pure_order_inversions", "collatz_2adic_valuation_inverse", "check_delayed_observation_congruence", "audit_rankfree_bit_chart_ut6_ut7", "MersenneTessLocalizer", "EpochInverse844", "GapNotSpaceCodec", "golay24_encode"),
                "cli_commands": ("tessellate", "automaton-256", "automaton-4096", "vision", "appose", "inspect collatz"),
            },
            {
                "name": "Declarative Closure Graph, Implicatory Cartography & Formal Proofs",
                "summary": f"Iterative {len(ClosureEngine.transition_table())}-edge ClosureEngine, 21-blade PRCTSwissMultitool, Q160 typed interpretation atlases, Anti-Hall-of-Mirrors & Operating Operators engine, open m-way interference striping, 7-domain terminology lenses, interactive HTML/HTTP UI, optional 6-repo cross-ecosystem bridges, {live_suite_n} Python suites. Run verify --lean from source for proof evidence.",
                "python_api": ("ClosureEngine", "PRCTSwissMultitool", "audit_typed_interpretation_atlas", "audit_open_mway_interference_striping", "audit_unbounded_tessellation_and_cartography", "audit_anti_hall_of_mirrors", "audit_operating_operators", "audit_real_data_early_collapse", "audit_user_reflexive_drift", "detect_downstream_consensus_mirage", "audit_reflexive_echo_drift", "audit_falsifier_non_vacuity", "audit_spectral_gap_ut8b", "audit_cylinder_tower_ut6", "enumerate_reassociation_fan_ut3", "check_early_collapse_trap", "map_domains", "generate_report", "serve_report_http", "verify_all", "discover_ecosystem", "audit_ecosystem"),
                "cli_commands": ("inspect --explain/--close", "analyze --close", "tessellate --collapse-data/--collapse-csv", "anti-mirror --operators/--drift", "bitspace", "multitool", "cowork", "reveal", "engines", "report --map/--serve", "ecosystem", "verify --ecosystem"),
            },
        ),
        "domains": tuple(PRCT_DOMAIN_PROFILES.keys()),
        "transition_edges": len(ClosureEngine.transition_table()),
        "python_suites": live_suite_n,
        "lean_theorems": live_lean_n,
        "self_audit_exact": pkg_inv["all_exact"],
        "ecosystem": discover_ecosystem(),
    }


__all__ = [
    "InspectionReport",
    "audit_safetensors_weights",
    "capabilities",
    "causal_effect",
    "check_interval",
    "compare",
    "generate_report",
    "heal_weights",
    "inspect",
    "make_report_httpd",
    "protect_weights",
    "scan_safetensors",
    "serve_report_http",
    "showcase_plain_summary",
    "solve",
    "stream_table_audit",
]
