"""Unified PRCT core: PRCTCarrier, 21-blade PRCTSwissMultitool, PRCTWhole, ObservationPacket, and analyze()."""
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

from ._core import (
    PRCTInputError,
    PRCTResourceLimit,
    PRCT_CROSS_FIELD_GLOSSARY,
    PRCT_DISAMBIGUATIONS,
    PRCT_FOUR_FACES,
    VISUAL_SPATIAL_QEC_OPERATORS,
    _EXACT_RATIONAL_RE,
    _cf_to_poly_pair_q,
    _clock_quantity,
    _cyclotomic_poly_int,
    _det_q,
    _eval_poly_q,
    _factor_int,
    _factor_int_exact,
    _floor_q,
    _infer_scalar_value,
    _int_nth_root_exact,
    _is_prime_exact,
    _json_safe,
    _lcm_ints,
    _load_json_or_inline,
    _mat_eye_q,
    _mat_transpose_q,
    _mult_order,
    _parse_kv_pins,
    _parse_num_list,
    _poly_divmod_int,
    _poly_eval_exact,
    _poly_mul_x,
    _rational_roots_of_monic_q,
    _sturm_sign_changes_exact,
    ascii_prct_signature,
    bareiss_det,
    cyclotomic_poly_z,
    exact_int,
    exact_rational,
    lookup_glossary,
    mat_inv_q,
    mat_mul_q,
    normalize_cell_status,
    permissive_rational,
    phi_m_profile,
    poly_divmod_q,
    poly_monic_gcd_q,
    poly_trim_q,
    popcount,
    positive_int,
    require,
    rref_fraction,
    typed_reading_key,
)
from .discrete import (
    Arena4096BitRouter,
    Automaton256Sitter,
    BASIN_NAMES_16,
    CANON_DIMS_7,
    CANON_SYN_TO_Q7,
    CODEWORDS8,
    CODEWORDS8_SET,
    CODEWORDS_16_LIST,
    CODEWORD_TO_BASIN,
    EGYPTIAN_R7_UNIT_FRACTIONS,
    EIGHT_INFRANEGATIVES,
    FIVE_APPOSED_COUNTERCORRELARY_PAIRS,
    FOUR_ZEROS_TAXONOMY,
    H9_MATRIX_4X9,
    KERNEL_32,
    KERNEL_32_INDEX,
    PRCT_10_LAYER_PARITY_ATLAS,
    Q7_DIMS,
    Q7_TO_CANON_SYN,
    RelationalEpochLearner,
    RoleTriad,
    SHARED_733_CORE,
    V13_MASKS,
    WORKSPACE_MASKS,
    _GOLAY_B_ROWS,
    _cyclic_743_from_gen,
    _diff_m7,
    _extend_844_parity7,
    _golay_b_mul,
    _h_inf_rankfree,
    _parse_linear_aha_side,
    _poly_shift_apply7,
    _rhind_2_over_odd_n_split,
    _rot7,
    _split_top_level_signed_terms,
    advance_pinned_code_844,
    affine_4096_sieve_and_crucis,
    allway_fano_profile_8bit,
    appose_remainders_and_not_transmutation,
    audit_dynamic_horizon_binary_carry_and_coupled_tower,
    b256_decode,
    b256_encode,
    base_as_h_in_tophat,
    base_b_fair_game_and_run_matrix,
    chiral_contact_word,
    collatz_shortcut_ledger,
    compare_odd_displacement_vs_even_placement,
    coset_leader_r,
    diamorph_horizon_hinge,
    dissolve_collatz_operators,
    duquenne_guigues_12bit_closure,
    egyptian_aha_inline,
    egyptian_binary_doubling,
    egyptian_unit_decompose,
    encode_c9_horizon_word,
    enumerate_s7_f2_vs_q_dichotomy,
    epoch_inverse_844_decode,
    epoch_inverse_844_encode,
    epoch_inverse_844_random_access,
    ext844_syndrome4,
    extend_hamming8_at,
    fano_30_extension_closure_172_and_64,
    golay24_decode,
    golay24_encode,
    h8_syndrome,
    h9_syndrome_4bit,
    hamming7_canon_syn,
    hamming8_all_punctures_audit,
    hamming_syndrome_r,
    higgs_yukawa_css_intertwiner_check,
    integer_hamming_carry_cocycle,
    intersect_carry_intervals,
    jp_total_variation_jitter,
    klein4_vcrn_sheets,
    linear_operator_zipper,
    m_reachability_10class_pairing_cocycle,
    macwilliams_844_ternary_coset_4096,
    mod24_fano_prime_and_one_null_audit,
    mod_not_field,
    nearest_basin16,
    nibble_borrow_4096_cocycle,
    nonlinear_operator_zipper,
    nonlinear_placed_triangle,
    puncture_hamming8_at,
    purify_galois_closure_with_horizon_decimation,
    rational_hamming_r_split,
    recompose_byte_aperture,
    rm33_anf_mobius,
    run_4096_architecture_audit,
    rx_eac_n,
    rx_lens8,
    rx_read7_popcount_loopfree,
    schreier_cocycle_r,
    schreier_multihop_zipper,
    seked_carry_coboundary_and_crt72_code,
    seked_rwy_three_modulus_reciprocity,
    sierpinski_involution_7,
    split_byte_aperture,
    split_integer_lossless,
    ternary_tetracode_423_decompose,
    theorem_4096_I_linear_sections_and_schur_q_sec,
    turyn_triadic_golay_4096,
    u62_lift_defect_and_class_number,
    universal_offset_block_10ops,
    verify_arena_4096_and_triadic_bijection,
    verify_modular_null_to_output_lift,
)
from .tables import (
    PreparedScene,
    _antichain,
    _bit_rows_positive_horn_closure,
    _minimal_transversals,
    analyze_arbitrary_residuals,
    audit_and_repair_views,
    audit_pipeline_chart_transport,
    audit_scope_continuation,
    complete_homogeneous_h_q,
    conditional_count_audit_rows,
    confluent_divided_difference_table,
    de_boor_poly_divided_difference,
    decompose_empirical_laws,
    equivalence_kernel_pairs,
    exact_difference_routing,
    indexed_residual_means,
    invert_rational_poles_cauchy_jacobi,
    linear_code_cocircuit_nkot_census,
    load_any_dataset,
    make_cleave_pair,
    minimal_forbidden_partials_nkots,
    positive_vs_polarized_horn_closure,
    reciprocal_surface_match,
    schur_covariance_split,
    sn_zero_sum_pressure,
    wrap_lossy_cleave,
)
from .geometry import (
    RECIPROCAL_DET_D_6,
    RECIPROCAL_INV_B_6,
    RECIPROCAL_READER_6,
    _checked_arrival_timing,
    _epoch_check,
    _mod10_audit,
    _stoer_wagner_component_min_cut,
    affine_1d_matrix_q,
    analyze_flat_view_stretch,
    analyze_timing_and_jitter_differentials,
    audit_continuous_lag_and_chiral_jitter,
    audit_cyclic_tomography_mask,
    audit_floor_quotient_blind_trichotomy_eq74,
    audit_spectral_seam_thiele_discriminant,
    audit_strict_nonsymmetry_and_aoe,
    base_shear_circulation_and_divisor_inverse,
    cayley_so3_inverse_gibbs,
    cayley_so3_rational,
    check_three_landmark_blind_ring,
    collatz_complement_and_equipoise_check,
    collatz_visual_spatial_scene,
    compute_cauchy_binet_hankel,
    compute_moving_anchor_weight_kernel,
    compute_neighbor_gap_equipoise,
    decompose_jitter_vs_drift_and_carry,
    dirichlet_greens_carry_kernel,
    functional_carry_solve,
    hodge_helmholtz_graph_solve,
    homogeneous_power_aha,
    invert_2jet_curved_chart_and_contacts,
    invert_base_shear_eq75,
    jacobi_bond_flux_sexton,
    moments_to_jacobi_chain,
    multilinear_boolean_cube_polarization,
    nonabelian_graph_holonomy,
    noncommutative_operator_cube,
    observe_8lane_integer_ticks,
    projective_mobius_aha,
    purify_direct_contacts_and_non_curvature,
    quotient_interval_reconstruct,
    reciprocal_142857_deconvolve,
    reconstruct_pair_field_triangle_free,
    retime_8lane_untime_window,
    section_cocycle,
    sectioned_mod_return,
    sparse_cographic_fault_decode,
    spectral_sturm_pade_thiele_bridge,
    stabilize_delayed_feedback_not_flush,
    stationary_lyapunov_mutual_availability,
    suffix_sum_signed_return,
    thiele_rational_aha,
    trace_unfrozen_modulus_family,
    translate8_bits,
    translated_block_quotient_sums,
    tropical_minplus_crease_roots,
    upper_cut_interval_return,
    verify_continuous_seam_and_hankel_substance_relation,
    verify_nine_harmonic_perspective_laws,
    verify_shear_zero_gamma_bridge,
    visual_spatial_qec_scene,
)
from .closure import (
    audit_anti_topography_principle,
    audit_composed_ambiguity_birth,
    calibration_not_not_and_period_six_bridge,
    check_topography_necessity,
    chiral_associahedron_pentagon,
    cyclotomic_shunts_and_blind_modes,
    moving_pin_covariant_five_family_and_falsifiers,
    not_nt_galois_self_closure_audit,
    overlapping_real_h_window_calibration,
    permutation_null_falsifier,
    propagate_nonlinear_fixpoint,
    reciprocal_andnot_twill_and_boundary_schur,
    run_gut13_mismeaning_translator,
    type_free_bilinear_trace_calibration,
    verify_six_domain_witnesses,
)
from .axioms_bridge import (
    CertifiedCompletionEngine, CertifiedInterval, InformationAndCausationEngine,
    scope_enlargement_audit, smith_normal_form_Z, solve_diophantine_Z,
)
from .silicon import (
    BF16SecdedInplace, BoundedContextEngine, EpochInverse844, EpochResonanceContext,
    ExactDotF40, GF16ZeroByteECC, GapNotSpaceCodec, JewelGemvEngine, M61,
    MersenneTessLocalizer, SafetensorsBinaryScanner, SubstrateWitness4Polarity,
    Wind13Codec, _WIND13_EXACT_RATIOS, _bf16_to_exact_fraction,
    _fraction_to_bf16_high_byte, audit_carrier_bias, run_one_maximum_potential_showcase,
)

def _rows_are_binary01(rows: Sequence[Sequence[Any]]) -> bool:
    """Return `True` iff `rows` is non-empty and every cell is strictly in `{0, 1, False, True}`."""
    return bool(rows) and all(
        (type(v) is int and v in (0, 1)) or (type(v) is bool)
        for r in rows for v in r
    )


_ARRIVAL_KEYS = ("ticks", "arrivals", "arrival_ticks")
_TIMING_KEYS = (*_ARRIVAL_KEYS, "shared_errors", "affected8", "expected8", "periods8", "arrivals8_ticks",
                "expected8_ticks", "epoch_id", "last_epoch_id", "mod10_channels",
                "include_lag_and_chiral", "delay_tau", "initial_error")


def _payload_json(text: str, *, timing: bool = False, envelope: bool = False) -> Any:
    """Keep numeric sequence and timing literals intact without retyping table cells."""
    if timing:
        return json.loads(text, parse_float=Fraction)
    data = json.loads(text)
    # A web request may contain the clock directly, or as text to be
    # inspected later. Re-parsing an already rounded number loses the tie.
    source = data.get("input") if envelope and isinstance(data, Mapping) else data
    if (isinstance(source, Mapping) and (any(key in source for key in _ARRIVAL_KEYS)
                                         or "values" in source)
            or isinstance(source, list) and all(type(x) in (int, float) for x in source)):
        return json.loads(text, parse_float=Fraction)
    return data


def _arrival_ticks(payload: Mapping[str, Any]) -> Optional[tuple[Fraction, ...]]:
    # Empty timestamps are an invalid observation. Falling through to a
    # second alias could silently assign another clock's offsets here.
    ticks = None
    for key in _ARRIVAL_KEYS:
        if key not in payload:
            continue
        values = payload[key]
        if not isinstance(values, Sequence) or isinstance(values, (str, bytes)) or len(values) < 2:
            raise PRCTInputError(f"{key} needs at least 2 arrival timestamps")
        other = tuple(map(_clock_quantity, values))
        if ticks is not None and ticks != other:
            raise PRCTInputError("conflicting arrival timestamps")
        ticks = other
    return ticks


def _timing_input(payload: Any) -> Any:
    """Parse an explicit clock before a general series can round its timestamps."""
    if isinstance(payload, Path):
        payload = str(payload)
    if isinstance(payload, str):
        text = payload.strip()
        if text.startswith(("[", "{")):
            return _payload_json(text, timing=True)
        if text.lower().endswith(".json"):
            return _payload_json(Path(text).read_text(encoding="utf-8"), timing=True)
        return _parse_num_list(text, clock=True)
    return payload


_CLOCK_ALIASES = {"P": "period", "J": "jitter_bound", "timing_period": "period"}
_CLOCK_OPTIONS = (*_CLOCK_ALIASES, "period", "jitter_bound", "appointments", "shared_errors", "work_counts")


def _timing_request(payload: Any, **options: Any) -> dict[str, Any]:
    """Keep the requested reference attached even when a chain also supplies options."""
    payload = _timing_input(payload)
    data = dict(payload) if isinstance(payload, Mapping) else {"ticks": payload}
    if "mod10_channels" in data and data["mod10_channels"] is None:
        raise PRCTInputError("supply a channel list, using null at each missing position")
    if any(data[k] is None for k in ("affected8", "arrivals8_ticks", "expected8_ticks") if k in data):
        raise PRCTInputError("supply the requested lane readings or omit the lane fields")

    def comparison(v):
        # JSON arrays and tuples encode the same ordered labels.
        if isinstance(v, (tuple, list)):
            return tuple(comparison(x) for x in v)
        return typed_reading_key(v)

    # Changing the period can reverse a turn on the same arrivals. Neither
    # spelling takes precedence, even if the endpoint means happen to agree.
    supplied = [(target, data.pop(k)) for k, target in _CLOCK_ALIASES.items() if k in data]
    supplied.extend((_CLOCK_ALIASES.get(k, k), options.get(k)) for k in _CLOCK_OPTIONS)
    for key, option in supplied:
        if option is None:
            continue
        if key in data:
            measure = _clock_quantity if key in ("period", "jitter_bound") else comparison
            if measure(data[key]) != measure(option):
                raise PRCTInputError(f"conflicting timing {key}")
        data[key] = option
    return data


def _check_lane_evidence(timing: Mapping[str, Any], request: Mapping[str, Any]) -> None:
    """Check the returned tick schedule against this acquisition, including its epoch."""
    arrivals = request.get("arrivals8_ticks")
    expected = request.get("expected8_ticks")
    channels = request.get("mod10_channels")
    epochs = _epoch_check(request.get("epoch_id"), request.get("last_epoch_id"))
    audit = None if channels is None else _mod10_audit(channels)
    if arrivals is None and expected is None:
        if "lane8_integer_ticks" in timing:
            raise PRCTInputError("unexpected lane ticks")
        ids_given = "epoch_id" in request or "last_epoch_id" in request
        for key, value in (("epoch_check", epochs if ids_given else None), ("mod10_audit", audit)):
            if typed_reading_key(timing.get(key)) != typed_reading_key(value):
                raise PRCTInputError(f"inconsistent {key}")
        return

    row = timing.get("lane8_integer_ticks")
    if not isinstance(row, Mapping) or arrivals is None or expected is None:
        raise PRCTInputError("missing signed lane evidence")
    # Reversing every error preserves every equality and every mask.
    # Reconstruct signed updates from the request, even at a zero syndrome.
    periods = (1,) * 8 if request.get("periods8") is None else tuple(request["periods8"])
    residuals = tuple(a - b for a, b in zip(arrivals, expected))
    current = sum(1 << i for i in range(8) if residuals[i])
    scheduled = tuple(a + p for a, p in zip(arrivals, periods))
    pin_masks = tuple(255 ^ sum(1 << i for i in range(8) if residuals[i] == r) for r in residuals)
    facts = {"residuals": residuals, "periods": periods, "affected_mask": current, "pin_masks": pin_masks,
             "returned_mask": current, "true_next": scheduled, "untime_next": scheduled,
             **{k: 0 if request.get(k) is None else request[k] for k in ("section", "horizon")},
             "mod10_audit": audit, **epochs}
    for key, value in facts.items():
        if key not in row or typed_reading_key(row[key]) != typed_reading_key(value):
            raise PRCTInputError(f"inconsistent lane field {key}")


def _arrival_evidence(timing: Mapping[str, Any], request: Optional[Mapping[str, Any]]) -> Optional[dict[str, Any]]:
    """A lane mask alone supplies no timestamps and cannot attest to zero drift."""
    ticks = _arrival_ticks(request) if request is not None else None
    if ticks is None and "arrival_timing" not in timing:
        return None
    if ticks is None and request is not None:
        raise PRCTInputError("arrival timing was not requested for this record")
    options = _timing_request(request or {})
    return _checked_arrival_timing(timing.get("arrival_timing"), ticks=ticks,
                                   period=options.get("period"), jitter_bound=options.get("jitter_bound"),
                                   appointments=options.get("appointments"),
                                   shared_errors=options.get("shared_errors"),
                                   work_counts=options.get("work_counts"))


def _numeric_fields(text):
    fields = [part.strip() for part in text.split(",")]
    try:
        numbers = [permissive_rational(field) for field in fields if field]
    except PRCTInputError:
        return None
    if len(numbers) != len(fields):
        raise PRCTInputError("empty position in numeric series")
    return numbers


def _auto_detect_cowork_mode(
    payload: Any,
    *,
    shear_m: Optional[int],
    shear_b: Optional[int],
    target_col: Optional[str],
) -> tuple[str, Any]:
    """Infer the coworking modality (`aha`, `table`, `mesh`, `tomography`, `residuals`, `timing`, `stream`) from input shape."""
    if isinstance(payload, (bytes, bytearray)):
        return "stream", bytes(payload)
    if shear_m is not None and shear_b is not None:
        return "tomography", payload
    if isinstance(payload, PreparedScene):
        return "table", payload
    if isinstance(payload, Mapping):
        if "edges" in payload:
            return "mesh", payload
        if "atoms" in payload or "even_moments" in payload:
            return "flux", payload
        if "trits" in payload or ("W" in payload and "M" in payload):
            return "seked", payload
        if "A_matrix" in payload or "forms_map" in payload or "excludes_edges" in payload:
            return "calibrate", payload
        if "collatz_x" in payload or "fault_cam" in payload or "camera_baselines" in payload:
            return "vision", payload
        if "tropical_coeffs" in payload:
            return "tropical", payload
        if "aha" in payload or "equation" in payload or ("coeffs" in payload and "target" in payload):
            return "aha", payload
        if any(key in payload for key in _TIMING_KEYS):
            return "timing", payload
        if "y_obs" in payload or ("m" in payload and "b" in payload):
            return "tomography", payload
        if "values" in payload:
            return "residuals", payload
        if "rows" in payload:
            return "table", payload
    if isinstance(payload, (list, tuple)) and payload:
        if (
            target_col is None
            and all(isinstance(r, (list, tuple)) and len(r) == 3 and type(r[0]) is int and type(r[1]) is int for r in payload)
        ):
            return "mesh", payload
        if all(isinstance(x, (int, float, Fraction)) and type(x) is not bool for x in payload):
            return "residuals", payload
        return "table", payload
    if isinstance(payload, str):
        s = payload.strip()
        p = Path(s) if len(s) < 512 and not s.startswith(("[", "{")) else None
        if p is not None and p.exists() and p.is_file():
            suf = p.suffix.lower()
            if suf in (".bin", ".dat", ".inode"):
                return "stream", p.read_bytes()
            if suf == ".json":
                parsed = _payload_json(p.read_text(encoding="utf-8"))
                return _auto_detect_cowork_mode(parsed, shear_m=shear_m, shear_b=shear_b, target_col=target_col)
            return "table", p
        if s.startswith("[") or s.startswith("{"):
            parsed = _payload_json(s)
            return _auto_detect_cowork_mode(parsed, shear_m=shear_m, shear_b=shear_b, target_col=target_col)
        if "\n" not in s and "," not in s and "\t" not in s:
            if "=" in s and (re.search(r"(?:aha|x)", s, re.I) or ")/(" in s or "x^" in s.lower()):
                return "aha", s
            if _EXACT_RATIONAL_RE.fullmatch(s) and "/" in s:
                return "aha", s
        if "\n" not in s and "," in s:
            nums = _numeric_fields(s)
            if nums:
                return "residuals", nums
        if "\n" in s or "," in s or "\t" in s:
            return "table", s
        return "stream", s.encode("utf-8")
    raise PRCTInputError(f"cannot auto-detect cowork modality for {type(payload).__name__}")


def _joint_spectrum(vec, series, bridge=None):
    """Compare the energy and occurrence-weighted calculations on one vector."""
    if bridge is None:
        bridge = spectral_sturm_pade_thiele_bridge(vec)
    pressure = series["sn_pressure"]
    energy = series["spectral_sturm_sexton"]
    blind = bridge.get("cyclotomic_blind_modes")
    if blind is not None and tuple(blind["seq"]) != tuple(map(permissive_rational, vec)):
        raise ArithmeticError("signed mask belongs to another residual sequence")
    # Keep the signed sum out of recovery. Only the final comparison may
    # see the actual vector. The bridge omits zeros and may drop magnitudes.
    joint = indexed_residual_means(
        pressure["pressure"], weights=enumerate(series["praat_outlier_weights"]),
        energy=energy["h0"] if energy is not None else None,
        atoms=bridge["empirical_atoms"] if bridge["applicable"] else (),
        truncated=bridge.get("truncated_to_top_m") is not None,
    )
    if (bridge["length"] != len(vec) or len(pressure["pressure"]) != len(vec)
            or len(series["praat_outlier_weights"]) != len(vec)
            or not any(all(t + p/len(vec) == permissive_rational(x)
                           for p, x in zip(pressure["pressure"], vec))
                       for t in joint["means"])):
        raise ArithmeticError("spectral and indexed readings cannot describe this vector")
    return {**bridge, "means_from_joint_readings": joint}


def cowork_auto_pipeline(
    payload: Any,
    *,
    mode: str = "auto",
    target_col: Optional[str] = None,
    cleave_step: Any = Fraction(1, 1),
    max_faults: int = 2,
    shear_m: Optional[int] = None,
    shear_b: Optional[int] = None,
    shear_h: int = 1,
    t_block: int = 0,
    y_sheared: Optional[Sequence[Any]] = None,
    x_nodes: Optional[Sequence[Any]] = None,
    rational_pq: Optional[tuple[int, int]] = None,
    col_names: Optional[Sequence[str]] = None,
    timing_period: Optional[Any] = None,
    jitter_bound: Optional[Any] = None,
    work_counts: Optional[Sequence[int]] = None,
) -> dict[str, Any]:
    """Unified Closed-Loop Coworking Orchestrator bridging all PRCT subsystems cleanly:
      - `aha`: Inline Egyptian false-position heap equation / unit decomposition -> apposed remainders & odd/even directionality.
      - `mesh`: Hodge-Helmholtz -> sparse cographic cut-distance lambda(G) -> PreparedScene L1c & calibration probes.
      - `tomography`: float-free Q[z] cyclotomic rank + Eq. 74 trichotomy -> Eq. 75 base-shear recovery.
      - `table`: PreparedScene role classification -> continuous Hol_{(a,b)} cleave & seam splitter / binary law tri-decomposer.
      - `residuals`: S_n + Delta^k + [7,4,3] + Praat -> confluent de Boor D_r & Cauchy-Jacobi pole recovery.
      - `timing`: (NOT, N'T, UN) arrival jitter/drift, 8-lane `[8,4,4]` untime slip rescue, carry-phase wander & `NOT`-flush stabilization.
      - `stream`: Automaton256 PUSH/POP -> 4096 Arena SIP + 1.000x [8,4,4] EpochInverse O(1) random-access + Golay [24,12,8].
    """
    handoffs: list[str] = []
    if mode == "auto" and any(v is not None for v in (timing_period, jitter_bound, work_counts)):
        mode = "timing"
    if mode == "auto":
        if payload == "collatz" or (isinstance(payload, Mapping) and any(k in payload for k, _ in ClosureEngine._KEY_DISPATCH)):
            step_res = ClosureEngine.run_step(payload)
            return {"mode": step_res["modality"], "cowork_handoffs": ["ClosureEngine.run_step"], **step_res}
        resolved_mode, resolved_payload = _auto_detect_cowork_mode(payload, shear_m=shear_m, shear_b=shear_b, target_col=target_col)
    else:
        resolved_mode, resolved_payload = mode, payload
        if isinstance(payload, str) and mode != "timing":
            p = Path(payload.strip()) if len(payload.strip()) < 512 and not payload.strip().startswith(("[", "{")) else None
            if p is not None and p.exists() and p.is_file():
                if resolved_mode == "stream":
                    resolved_payload = p.read_bytes()
                elif p.suffix.lower() == ".json":
                    resolved_payload = _payload_json(p.read_text(encoding="utf-8"))
                elif resolved_mode == "table":
                    resolved_payload = p
                elif resolved_mode == "residuals":
                    resolved_payload = _parse_num_list(payload)
            elif resolved_mode in ("mesh", "tomography", "aha", "residuals") and payload.strip().startswith(("[", "{")):
                resolved_payload = _payload_json(payload)
            elif resolved_mode == "residuals":
                resolved_payload = _parse_num_list(payload)
            elif resolved_mode == "stream":
                resolved_payload = payload.encode("utf-8")

    out: dict[str, Any] = {"mode": resolved_mode, "cowork_handoffs": handoffs}

    if resolved_mode == "aha":
        if isinstance(resolved_payload, Mapping):
            expr_in = resolved_payload.get("equation", resolved_payload.get("aha", resolved_payload.get("coeffs")))
            t_in = resolved_payload.get("target")
            tw_in = resolved_payload.get("trial_whole")
            sec_in = resolved_payload.get("second_trial")
            thd_in = resolved_payload.get("third_trial")
            dir_in = str(resolved_payload.get("direction", "apposed"))
        else:
            expr_in, t_in, tw_in, sec_in, thd_in, dir_in = resolved_payload, None, None, None, None, "apposed"
        aha_res = egyptian_aha_inline(
            expr_in,
            target=t_in,
            trial_whole=tw_in,
            second_trial=sec_in,
            third_trial=thd_in,
            direction=dir_in,
        )
        handoffs.append("egyptian_aha_inline (false-position, projective/power & odd/even unit remainders)")
        sol_q = aha_res.get("aha_solution", aha_res.get("value"))
        if sol_q is None and isinstance(aha_res.get("positive_root"), Fraction):
            sol_q = aha_res["positive_root"]
        eff_q = sol_q if isinstance(sol_q, Fraction) else aha_res.get("x_trial_whole", Fraction(7, 1))
        if not isinstance(eff_q, Fraction):
            eff_q = Fraction(7, 1)
        app_res = appose_remainders_and_not_transmutation(
            whole_x=eff_q.numerator,
            modulus_m=eff_q.denominator if eff_q.denominator > 1 else 7,
        )
        handoffs.append("appose_remainders_and_not_transmutation (what's left vs. gone becoming NOT)")
        dir_res = compare_odd_displacement_vs_even_placement(rational_sample=eff_q)
        handoffs.append("compare_odd_displacement_vs_even_placement (directionality comparison)")
        # Cross-pollinate into Seked/Rwy reciprocity & Base-as-H epimorphism on exact root
        w_sek = eff_q.denominator if eff_q.denominator > 3 else 7
        m_sek = 3 if w_sek > 3 else 2
        out["seked_reciprocity"] = seked_rwy_three_modulus_reciprocity(abs(eff_q.numerator), W=w_sek, M=m_sek)
        out["base_as_h_root"] = base_as_h_in_tophat(eff_q.numerator, eff_q.denominator, bases=(2, 3, 6))
        handoffs.append("seked_rwy_three_modulus_reciprocity + base_as_h_in_tophat (cross-blade upgrade)")
        out["egyptian_aha"] = aha_res
        out["apposed_remainders"] = app_res
        out["directionality"] = dir_res
        return out

    if resolved_mode == "flux":
        atoms_in = resolved_payload.get("atoms") if isinstance(resolved_payload, Mapping) else None
        pa_in = resolved_payload.get("probe_a", Fraction(7, 5)) if isinstance(resolved_payload, Mapping) else Fraction(7, 5)
        fx = jacobi_bond_flux_sexton(atoms_with_weights=atoms_in, probe_a=pa_in)
        handoffs.append("jacobi_bond_flux_sexton (exact square-root-free Jacobi chain + Sturm K=z+g+t)")
        out["jacobi_bond_flux_sexton"] = fx
        if isinstance(resolved_payload, Mapping) and "p" in resolved_payload:
            out["u62_class_number"] = u62_lift_defect_and_class_number(
                p=int(resolved_payload["p"]), base=int(resolved_payload.get("base", 10))
            )
            handoffs.append("u62_lift_defect_and_class_number")
        return out

    if resolved_mode == "seked":
        if isinstance(resolved_payload, Mapping) and "trits" in resolved_payload:
            out["ternary_tetracode_423"] = ternary_tetracode_423_decompose(resolved_payload["trits"])
            handoffs.append("ternary_tetracode_423_decompose (PG(1,3) over F_3)")
        n_s = int(resolved_payload.get("n", 23)) if isinstance(resolved_payload, Mapping) else 23
        W_s = int(resolved_payload.get("W", 7)) if isinstance(resolved_payload, Mapping) else 7
        M_s = int(resolved_payload.get("M", 3)) if isinstance(resolved_payload, Mapping) else 3
        out["seked_reciprocity"] = seked_rwy_three_modulus_reciprocity(n_s, W=W_s, M=M_s)
        out["seked_carry_coboundary_crt72"] = seked_carry_coboundary_and_crt72_code(x=n_s, y=n_s + 4, W=W_s, M=M_s)
        handoffs.append("seked_rwy_three_modulus_reciprocity + seked_carry_coboundary_and_crt72_code")
        return out

    if resolved_mode == "calibrate":
        A_in = resolved_payload.get("A_matrix") if isinstance(resolved_payload, Mapping) else None
        fm_in = resolved_payload.get("forms_map") if isinstance(resolved_payload, Mapping) else None
        ex_in = resolved_payload.get("excludes_edges") if isinstance(resolved_payload, Mapping) else None
        out["not_not_calibration"] = calibration_not_not_and_period_six_bridge(A_matrix=A_in)
        out["type_free_bilinear_hardware"] = type_free_bilinear_trace_calibration(forms_map=fm_in)
        out["andnot_twill_and_em18"] = reciprocal_andnot_twill_and_boundary_schur(edges=ex_in)
        handoffs.append("calibration_not_not + type_free_bilinear_hardware + andnot_twill_and_em18")
        return out

    if resolved_mode == "vision":
        cx = int(resolved_payload.get("collatz_x", 27)) if isinstance(resolved_payload, Mapping) else 27
        fc = int(resolved_payload.get("fault_cam", 2)) if isinstance(resolved_payload, Mapping) else 2
        fd = permissive_rational(resolved_payload.get("fault_delta", Fraction(5, 3))) if isinstance(resolved_payload, Mapping) else Fraction(5, 3)
        out["visual_spatial_qec"] = visual_spatial_qec_scene(single_eye_fault=(0, fc, fd))
        out["collatz_visual_spatial"] = collatz_visual_spatial_scene(cx)
        out["base_as_h"] = base_as_h_in_tophat(cx, -cx - 1, bases=(2, 3, 6))
        handoffs.append("visual_spatial_qec_scene + collatz_visual_spatial_scene + base_as_h_in_tophat")
        return out

    if resolved_mode == "tropical":
        tc = resolved_payload["tropical_coeffs"] if isinstance(resolved_payload, Mapping) else resolved_payload
        out["tropical_creases"] = tropical_minplus_crease_roots(tc)
        handoffs.append("tropical_minplus_crease_roots")
        return out

    if resolved_mode == "timing":
        def _byte_opt(v: Any) -> Optional[int]:
            if v is None:
                return None
            return int(v, 0) if isinstance(v, str) else exact_int(v, "byte")

        request = _timing_request(resolved_payload, period=timing_period,
                                  jitter_bound=jitter_bound, work_counts=work_counts)
        inputs = {key: request[key] for key in (*_TIMING_KEYS, "period", "appointments",
                  "jitter_bound", "work_counts", "section", "horizon") if key in request and key not in _ARRIVAL_KEYS}
        for key in ("affected8", "expected8"):
            if key in inputs:
                inputs[key] = _byte_opt(inputs[key])
        # A request with both identifiers unavailable still asks about
        # replay. It must never turn into the no-input feedback example.
        ticks = _arrival_ticks(request)
        unknown_epoch = (("epoch_id" in inputs or "last_epoch_id" in inputs)
                         and inputs.get("epoch_id") is None and inputs.get("last_epoch_id") is None
                         and "arrivals8_ticks" not in inputs)
        has_input = ticks is not None or any(v is not None for k, v in inputs.items()
                                             if k != "include_lag_and_chiral" or v is not False)
        if not has_input and not unknown_epoch:
            raise PRCTInputError("timing needs observations or a requested calculation")
        tres = analyze_timing_and_jitter_differentials(ticks=ticks, **inputs) if has_input else {}
        if unknown_epoch:
            tres["epoch_check"] = _epoch_check(None, None)
        if has_input:
            handoffs.append("analyze_timing_and_jitter_differentials ((NOT, N'T, UN) decomposition)")
        if unknown_epoch:
            handoffs.append("Epoch order unavailable without both identifiers")
        out["timing_jitter"] = tres
        _check_lane_evidence(tres, request)
        received = _arrival_evidence(tres, request)
        if received is not None:
            tres["arrival_timing"] = received
        if "arrival_timing" in tres and len(tres["arrival_timing"]["ll19_step_residuals"]) >= 3:
            step_res = tres["arrival_timing"]["ll19_step_residuals"]
            if len(set(step_res)) > 1:
                out["step_residual_structure"] = analyze_arbitrary_residuals(step_res)
                handoffs.append("analyze_arbitrary_residuals (LL19 step jitter cross-analysis)")
        if "lane8_untime" in tres:
            l8 = tres["lane8_untime"]
            handoffs.append("retime_8lane_untime_window (128-chart AFT ^ UN rescue + RM(1,3) syndrome)")
            out["lane8_rm33_flux"] = rm33_anf_mobius(l8["WHOLE"])
        if "lane8_integer_ticks" in tres:
            handoffs.append("observe_8lane_integer_ticks (signed lane errors and next ticks)")
        if "lag_and_chiral_ring" in tres:
            handoffs.append("audit_continuous_lag_and_chiral_jitter (crossing/gyrator/singular-Schur/FOR^AFT ring)")
        return out

    if resolved_mode == "mesh":
        edge_bnds = None
        if isinstance(resolved_payload, Mapping):
            edges = [(int(u), int(v), w) for u, v, w in resolved_payload["edges"]]
            nv = int(resolved_payload.get("num_vertices") or (1 + max(max(u, v) for u, v, _ in edges)))
            edge_bnds = resolved_payload.get("edge_bounds")
        else:
            edges = [(int(u), int(v), w) for u, v, w in resolved_payload]
            nv = 1 + max(max(u, v) for u, v, _ in edges)
        hh = hodge_helmholtz_graph_solve(nv, edges, edge_bounds=edge_bnds)
        handoffs.append("hodge_helmholtz_graph_solve (with moving-pin gauge + w5 metric-attainment guard)")
        out["hodge_helmholtz"] = hh
        if hh["cycle_consistent_but_metric_impossible"]:
            handoffs.append("w5_metric_attainment_violation_caught_despite_zero_curl")
        if not hh["exact_conservative"]:
            handoffs.append("sparse_cographic_fault_decode (triggered by r_curl != 0)")
            cfd = sparse_cographic_fault_decode(nv, edges, max_faults=max_faults)
            out["cographic_fault_decode"] = cfd
            if cfd["hypothesis_count"] > 1:
                handoffs.append("PreparedScene_L1c_subnetwork_immunity + probe_planner")
        return out

    if resolved_mode == "tomography":
        if isinstance(resolved_payload, Mapping):
            m = int(resolved_payload.get("m", shear_m))
            b = int(resolved_payload.get("b", shear_b))
            h_sh = int(resolved_payload.get("h_shear", shear_h))
            tb = int(resolved_payload.get("t_block", t_block))
            y0 = resolved_payload.get("y_obs")
            yh = resolved_payload.get("y_sheared", y_sheared)
        else:
            m = positive_int(shear_m, "shear_m")
            b = exact_int(shear_b, "shear_b")
            h_sh = shear_h
            tb = t_block
            y0 = resolved_payload if isinstance(resolved_payload, (list, tuple)) else None
            yh = y_sheared
        eq74 = audit_floor_quotient_blind_trichotomy_eq74(m, b)
        p_poly = tuple((b * r) // m for r in range(m))
        cyc_audit = audit_cyclic_tomography_mask(p_poly)
        shunt_info = cyclotomic_shunts_and_blind_modes(m=m, base=b, seq=p_poly) if m <= 24 else None
        handoffs.append("audit_floor_quotient_blind_trichotomy_eq74 + cyclotomic_shunts_and_blind_modes")
        out["eq74_trichotomy"] = eq74
        out["cyclic_tomography"] = cyc_audit
        if shunt_info is not None:
            out["cyclotomic_shunts"] = shunt_info
        if y0 is not None and yh is not None:
            handoffs.append("invert_base_shear_eq75 (unblinding via b' = b + m*h)")
            out["eq75_shear_inversion"] = invert_base_shear_eq75(m, b, h_sh, tb, y0, yh)
        elif not cyc_audit["invertible"]:
            handoffs.append("blocked_blind_tread_awaiting_sheared_pass_y_sheared")
        return out

    if resolved_mode == "residuals":
        vec = list(resolved_payload["values"]) if isinstance(resolved_payload, Mapping) else list(resolved_payload)
        res = analyze_arbitrary_residuals(vec, x_nodes=x_nodes, rational_pq=rational_pq)
        handoffs.append("analyze_arbitrary_residuals (S_n + Delta^k + overlapping real-H + blind-modes + Sturm sexton)")
        out["residual_analysis"] = res
        if res.get("spectral_sturm_sexton") is not None and 1 <= res["spectral_sturm_sexton"]["atom_count"] <= 4:
            out["spectral_sturm_pade_thiele"] = _joint_spectrum(vec, res)
            handoffs.append("spectral_sturm_pade_thiele_bridge (Jacobi reciprocal flux == pivoted Thiele CF)")
        nodes_eff = tuple(permissive_rational(x) for x in x_nodes) if x_nodes is not None else tuple(Fraction(i) for i in range(len(vec)))
        # Cascade to confluent Cauchy-Jacobi pole recovery automatically if Delta^3 != 0 and fit holds out-of-sample
        if rational_pq is None and len(vec) >= 5 and any(d != 0 for d in res["differences"]["delta_3"]):
            yv = [permissive_rational(v) for v in vec]
            discovered = None
            for total_d in range(2, min(len(vec) - 1, 7)):
                for q_d in (1, 2, 3):
                    p_d = total_d - q_d
                    if p_d < 0 or p_d + q_d + 1 >= len(vec):
                        continue
                    fit = invert_rational_poles_cauchy_jacobi(
                        nodes_eff[: p_d + q_d + 1], yv[: p_d + q_d + 1], p_d, q_d
                    )
                    if fit.get("status") != "ok":
                        continue
                    pc, qc = fit["recovered_P_coeffs"], fit["recovered_Q_coeffs"]
                    holdout_ok = True
                    for k_i in range(p_d + q_d + 1, len(vec)):
                        qk = _eval_poly_q(qc, nodes_eff[k_i])
                        if qk == 0 or (_eval_poly_q(pc, nodes_eff[k_i]) / qk) != yv[k_i]:
                            holdout_ok = False
                            break
                    if holdout_ok:
                        discovered = {"p": p_d, "q": q_d, **fit, "held_out_points_verified": len(vec) - (p_d + q_d + 1)}
                        break
                if discovered is not None:
                    break
            if discovered is not None:
                handoffs.append("auto_discovered_rational_poles_cauchy_jacobi (Delta^3 != 0 cascade)")
                out["auto_discovered_rational_law"] = discovered
        return out

    if resolved_mode == "stream":
        raw_b = resolved_payload if isinstance(resolved_payload, (bytes, bytearray)) else str(resolved_payload).encode("utf-8")
        aut = Automaton256Sitter()
        push_rec = aut.step("PUSH", bytes(raw_b))
        router = Arena4096BitRouter()
        src16 = bytes([raw_b[k % len(raw_b)] if raw_b else 0 for k in range(16)])
        sip_rec = router.sip_word7(push_rec["S_low7"], src16)
        codec = epoch_inverse_844_encode(bytes(raw_b))
        dec = epoch_inverse_844_decode(codec["encoded"])
        ra_ok = all(epoch_inverse_844_random_access(codec["encoded"], t) == raw_b[t] for t in range(len(raw_b)))
        # Protect 12-bit summary (S_low7 | (ext844_syndrome4(end) << 7) | parity<<11) via Golay [24,12,8]
        s_end = codec["final_state"]
        syn4 = ext844_syndrome4(s_end)
        msg12 = (push_rec["S_low7"] & 0x7F) | ((syn4 & 0xF) << 7) | (((popcount(s_end) & 1)) << 11)
        cw24 = golay24_encode(msg12)
        handoffs.extend((
            "Automaton256Sitter_PUSH_fold7",
            "Arena4096BitRouter_sip_word7",
            "epoch_inverse_844_1.000x_O1_random_access",
            "golay24_encode_12bit_state_anchor",
        ))
        out["automaton_256"] = push_rec
        out["arena_4096_sip"] = sip_rec
        out["epoch_inverse_844"] = {
            "input_bytes": codec["input_bytes"],
            "encoded_bytes_len": codec["encoded_bytes_len"],
            "size_ratio": codec["size_ratio"],
            "null_pin_closure_count": codec["null_pin_closure_count"],
            "sequential_roundtrip_exact": dec == bytes(raw_b),
            "o1_two_byte_random_access_exact": ra_ok,
        }
        out["golay_24_anchor_hex"] = f"0x{cw24:06X}"
        # Cross-verify [8,4,4] puncture syndrome law on final byte state s_end
        b_end = s_end & 0xFF
        p_end = bin(b_end).count("1") & 1
        m_end = 0
        for seat in range(8):
            if (b_end >> seat) & 1:
                m_end ^= seat
        punc_ok = all(
            (lambda proj: (
                (lambda s7: s7 == (m_end ^ (q_p if p_end else 0)))(
                    sum(0 for _ in ()) ^ (
                        (1 if (proj & 1) else 0) ^ (2 if (proj & 2) else 0) ^ (3 if (proj & 4) else 0)
                        ^ (4 if (proj & 8) else 0) ^ (5 if (proj & 16) else 0) ^ (6 if (proj & 32) else 0)
                        ^ (7 if (proj & 64) else 0)
                    )
                )
            ))(sum(((b_end >> (q_p ^ a)) & 1) << (a - 1) for a in range(1, 8)))
            for q_p in range(8)
        )
        out["final_state_8_punctures_exact"] = punc_ok
        handoffs.append("hamming8_puncture_syndrome_check_on_final_state")
        return out

    # Table modality
    if isinstance(resolved_payload, PreparedScene):
        sc = resolved_payload
    elif isinstance(resolved_payload, Mapping) and "rows" in resolved_payload:
        sc = PreparedScene(resolved_payload["rows"], resolved_payload["col_names"])
    else:
        sc = PreparedScene.from_any(resolved_payload, col_names=col_names)

    handoffs.append("PreparedScene_ingest")
    roles = sc.classify_columns()
    tcol = target_col or (sc.cols[-1] if sc.cols else None)
    out["rows"] = sc.n_rows
    out["columns"] = sc.cols
    out["column_roles"] = roles

    needs_cleave = False
    for c, rinfo in roles.items():
        if c == tcol:
            continue
        ci = sc.col_index[c]
        is_num = all(isinstance(sc.rows[i][ci], (int, float, Fraction)) and type(sc.rows[i][ci]) is not bool for i in range(sc.n_rows))
        has_frac = any(isinstance(sc.rows[i][ci], (float, Fraction)) and permissive_rational(sc.rows[i][ci]).denominator != 1 for i in range(sc.n_rows))
        if is_num and (has_frac or rinfo["role"] == "ADDRESS"):
            needs_cleave = True
            break

    if needs_cleave:
        lifted, cmeta = PreparedScene.from_continuous_cleave(
            sc.rows, sc.cols, target_col=tcol, step=cleave_step
        )
        handoffs.append("PreparedScene.from_continuous_cleave (Hol_{(a,b)} eliminates ADDRESS drop)")
        seam = lifted.resolve_cleave_seam_collisions(tcol, cmeta) if tcol else None
        if seam and seam.get("seam_resolved_by_residual"):
            handoffs.append("resolve_cleave_seam_collisions (exact rational split inside colliding bin)")
        out["continuous_cleave"] = {
            "cleaved_columns": cmeta["cleaved_columns"],
            "quot_columns": cmeta["quot_columns"],
            "residual_columns": cmeta["residual_columns"],
            "zero_loss_all_columns": cmeta["zero_loss_all_columns"],
            "seam_resolution": seam,
        }
    elif tcol:
        out["target_probe_plan"] = sc.plan_target_probes(tcol)

    if _rows_are_binary01(sc.rows) and sc.n_cols <= 10:
        handoffs.append("decompose_empirical_laws (Positive Horn + F_2 parity + Asymmetric nKots)")
        out["empirical_law_decomposition"] = decompose_empirical_laws(sc.rows, col_names=sc.cols)
    elif sc.n_cols <= 6 and sc.n_rows <= 64 and not needs_cleave:
        try:
            out["minimal_forbidden_nkots"] = minimal_forbidden_partials_nkots(sc.rows, col_names=sc.cols)
            handoffs.append("minimal_forbidden_partials_nkots")
        except PRCTResourceLimit:
            pass
    twill_audit = sc.andnot_twill_and_boundary_audit()
    if twill_audit["binary_columns_scanned"]:
        out["andnot_twill_audit"] = twill_audit
        if twill_audit["reciprocal_twill_count"] > 0:
            handoffs.append("PreparedScene.andnot_twill_and_boundary_audit (reciprocal ANDNOT twills found)")
    nn_table = sc.not_not_calibration_audit()
    if nn_table["applicable"]:
        out["not_not_table_calibration"] = nn_table
        handoffs.append("PreparedScene.not_not_calibration_audit (exact rational conservation laws)")
    return out


@dataclass
class PRCTCarrier:
    """Universal exact-rational residual bus uniting all 21 PRCT Swiss-Multitool blades without silos.

    Carries typed channels (`scalars`, `integers`, `residuals`, `bytes_trace`, `edges`, `edge_bounds`,
    `table_rows`, `table_cols`, `timing_dict`, `ambiguities`, `lineage`) across arbitrary blade chains
    so every blade reads and enriches live residuals instead of falling back to isolated defaults.
    """

    raw_input: Any = None
    scalars: list[Fraction] = field(default_factory=list)
    integers: list[int] = field(default_factory=list)
    residuals: list[Fraction] = field(default_factory=list)
    bytes_trace: bytes = b""
    edges: list[tuple[int, int, Fraction]] = field(default_factory=list)
    edge_bounds: Optional[list[Fraction]] = None
    table_rows: Optional[list[tuple[Any, ...]]] = None
    table_cols: Optional[tuple[str, ...]] = None
    timing_dict: Optional[dict[str, Any]] = None
    ambiguities: list[dict[str, Any]] = field(default_factory=list)
    lineage: list[dict[str, Any]] = field(default_factory=list)

    @classmethod
    def from_payload(cls, payload: Any) -> PRCTCarrier:
        """Lift any supported PRCT payload (equation, number, vector, graph, table, bytes, or dict) into a `PRCTCarrier`."""
        if isinstance(payload, PRCTCarrier):
            return cls(
                raw_input=payload.raw_input,
                scalars=list(payload.scalars),
                integers=list(payload.integers),
                residuals=list(payload.residuals),
                bytes_trace=bytes(payload.bytes_trace),
                edges=list(payload.edges),
                edge_bounds=list(payload.edge_bounds) if payload.edge_bounds is not None else None,
                table_rows=list(payload.table_rows) if payload.table_rows is not None else None,
                table_cols=tuple(payload.table_cols) if payload.table_cols is not None else None,
                timing_dict=dict(payload.timing_dict) if payload.timing_dict is not None else None,
                ambiguities=list(payload.ambiguities),
                lineage=list(payload.lineage),
            )

        c = cls(raw_input=payload)
        if payload is None:
            return c

        if isinstance(payload, PreparedScene):
            c.table_rows = list(payload.rows)
            c.table_cols = tuple(payload.cols)
            for ci in range(payload.n_cols):
                col_vals = [payload.rows[ri][ci] for ri in range(payload.n_rows)]
                if all(isinstance(v, (int, float, Fraction)) and type(v) is not bool for v in col_vals):
                    c.residuals = [permissive_rational(v) for v in col_vals]
                    c.integers = [abs(v.numerator) for v in c.residuals if v != 0][:16]
                    break
            c.bytes_trace = ",".join(payload.cols).encode("utf-8")
            return c

        if isinstance(payload, (bytes, bytearray)):
            c.bytes_trace = bytes(payload)
            c.integers = list(payload[:16])
            c.residuals = [Fraction(b) for b in payload[:16]]
            return c

        if isinstance(payload, int) and type(payload) is not bool:
            c.integers.append(payload)
            c.scalars.append(Fraction(payload))
            c.bytes_trace = str(payload).encode("utf-8")
            return c

        if isinstance(payload, (Fraction, float)):
            q = permissive_rational(payload)
            c.scalars.append(q)
            c.integers.append(abs(q.numerator))
            if q.denominator > 1:
                c.integers.append(q.denominator)
            c.bytes_trace = str(q).encode("utf-8")
            return c

        if isinstance(payload, Path):
            if not payload.is_file():
                raise PRCTInputError(f"Input file does not exist: {payload}")
            suf = payload.suffix.lower()
            if suf == ".json":
                parsed_f = _payload_json(payload.read_text(encoding="utf-8"))
                sub_f = cls.from_payload(parsed_f)
                sub_f.raw_input = parsed_f
                return sub_f
            if suf in (".csv", ".tsv", ".jsonl"):
                sc_f = PreparedScene.from_any(payload)
                sub_f = cls.from_payload(sc_f)
                sub_f.raw_input = str(payload)
                return sub_f
            if suf == ".safetensors":
                hdr_prefix, _hl, _tot = SafetensorsBinaryScanner.read_header_bytes(payload)
                sub_st = cls.from_payload(hdr_prefix)
                sub_st.raw_input = {"safetensors_scan": payload}
                return sub_st
            with payload.open("rb") as fh_b:
                raw_f_bytes = fh_b.read(65536)
            sub_b = cls.from_payload(raw_f_bytes)
            sub_b.raw_input = str(payload)
            return sub_b

        if isinstance(payload, str):
            s = payload.strip()
            if s and len(s) <= 512 and "\n" not in s:
                try:
                    p_cand = Path(s)
                    if p_cand.is_file():
                        return cls.from_payload(p_cand)
                except OSError:
                    pass
            c.bytes_trace = s.encode("utf-8")
            if s.startswith(("[", "{")):
                try:
                    parsed = _payload_json(s)
                    sub = cls.from_payload(parsed)
                    sub.raw_input = parsed
                    if not sub.bytes_trace:
                        sub.bytes_trace = s.encode("utf-8")
                    return sub
                except PRCTInputError:
                    raise
                except Exception:
                    pass
            # Comma-separated numeric list
            if "," in s and "=" not in s and "\n" not in s:
                nums = _numeric_fields(s)
                if nums:
                    c.residuals = nums
                    c.scalars = list(nums[:8])
                    c.integers = [abs(v.numerator) for v in nums if v != 0][:16]
                    return c
            # Single rational/integer string
            if "=" not in s and "\n" not in s:
                try:
                    q = permissive_rational(s)
                    c.scalars.append(q)
                    c.integers.append(abs(q.numerator))
                    if q.denominator > 1:
                        c.integers.append(q.denominator)
                    return c
                except Exception:
                    pass
            # Multi-line CSV/TSV
            if "\n" in s and ("," in s or "\t" in s):
                try:
                    sc = PreparedScene.from_any(s)
                    sub = cls.from_payload(sc)
                    sub.raw_input = payload
                    return sub
                except Exception:
                    pass
            return c

        if isinstance(payload, Mapping):
            c.bytes_trace = json.dumps(_json_safe(dict(payload)), sort_keys=True).encode("utf-8")
            if "edges" in payload:
                e_raw = payload["edges"]
                if e_raw and not isinstance(e_raw[0][2], (list, tuple)):
                    c.edges = [(int(u), int(v), permissive_rational(w)) for u, v, w in e_raw]
                    c.residuals = [w for _, _, w in c.edges]
                    c.integers = [abs(w.numerator) for _, _, w in c.edges if w != 0][:16]
                if payload.get("edge_bounds") is not None:
                    c.edge_bounds = [permissive_rational(b) for b in payload["edge_bounds"]]
            if any(k in payload for k in _TIMING_KEYS):
                c.timing_dict = dict(payload)
                raw_t = _arrival_ticks(payload)
                if raw_t is not None:
                    c.residuals = list(raw_t)
            if "values" in payload:
                c.residuals = [permissive_rational(v) for v in payload["values"]]
                c.scalars = list(c.residuals[:8])
            if "rows" in payload and ("col_names" in payload or "cols" in payload):
                c.table_rows = [tuple(r) for r in payload["rows"]]
                c.table_cols = tuple(payload.get("col_names") or payload.get("cols"))
            for k_int in ("n", "whole_x", "x0", "collatz_x", "d", "m"):
                if k_int in payload and isinstance(payload[k_int], int) and type(payload[k_int]) is not bool:
                    c.integers.append(payload[k_int])
            return c

        if isinstance(payload, (list, tuple)) and payload:
            # List of dicts -> table
            if all(isinstance(row, Mapping) for row in payload):
                sc = PreparedScene.from_any(list(payload))
                sub = cls.from_payload(sc)
                sub.raw_input = payload
                return sub
            # Edge list [(u, v, w), ...]
            if all(
                isinstance(e, (list, tuple))
                and len(e) == 3
                and isinstance(e[0], int)
                and isinstance(e[1], int)
                and not isinstance(e[2], (list, tuple, Mapping))
                for e in payload
            ):
                c.edges = [(int(u), int(v), permissive_rational(w)) for u, v, w in payload]
                c.residuals = [w for _, _, w in c.edges]
                c.integers = [abs(w.numerator) for _, _, w in c.edges if w != 0][:16]
                c.bytes_trace = ",".join(f"{u}-{v}:{w}" for u, v, w in c.edges).encode("utf-8")
                return c
            # Numeric vector
            try:
                nums = [permissive_rational(v) for v in payload]
                c.residuals = nums
                c.scalars = list(nums[:8])
                c.integers = [abs(v.numerator) for v in nums if v != 0][:16]
                c.bytes_trace = ",".join(str(v) for v in nums).encode("utf-8")
                return c
            except Exception:
                pass
        return c

    def summary(self) -> dict[str, Any]:
        """Return a compact JSON-friendly snapshot of the carrier's live residual channels and lineage."""
        return {
            "scalar_count": len(self.scalars),
            "scalars_tail": tuple(self.scalars[-6:]),
            "integer_count": len(self.integers),
            "integers_tail": tuple(self.integers[-8:]),
            "residual_count": len(self.residuals),
            "residuals_head": tuple(self.residuals[:10]),
            "bytes_trace_len": len(self.bytes_trace),
            "edge_count": len(self.edges),
            "has_table": self.table_rows is not None,
            "has_timing": self.timing_dict is not None,
            "ambiguity_count": len(self.ambiguities),
            "ambiguities": tuple(self.ambiguities),
            "lineage": tuple(self.lineage),
        }


PRCT_MULTITOOL_ASPECTS: tuple[dict[str, Any], ...] = (
    {
        "blade_no": 1,
        "blade": "block",
        "title": "Universal Offset Block (10 Operations + Helly-2 Intervals)",
        "directionalities": "Odd centered unbiased offset (m-1)//2 vs. even balanced offset pairs; all 10 Phi_m(d) operations",
        "kept_primary": "Phi_m(d)(h) = floor((d+h)/m) summing to Hermite total d + Helly-2 <=2-card bounds",
        "empowered_residual": "Exact remainder rho(h) = (d+h) mod m, carry K_e(d)(h), & boundary jump collisions",
        "feeds_next": ("aha", "appose", "tomography"),
        "python_api": "universal_offset_block_10ops, intersect_carry_intervals",
    },
    {
        "blade_no": 2,
        "blade": "aha",
        "title": "Inline Egyptian Aha (Heap False-Position, Rhind 2/n & Horus Dyadic)",
        "directionalities": "Odd displacement-first greedy Sylvester / 2/n odd factors vs. even Horus binary v/2^k",
        "kept_primary": "Exact rational aha solution + binary doubling table via denominator-free lcm trial",
        "empowered_residual": "Trial residual gap, Horus unplaced ro remainder, & exact skm completion to unity",
        "feeds_next": ("appose", "directionality", "block"),
        "python_api": "egyptian_aha_inline, egyptian_unit_decompose, egyptian_binary_doubling",
    },
    {
        "blade_no": 3,
        "blade": "appose",
        "title": "Apposed Remainders & Transmutation Into NOT",
        "directionalities": "Forward vs. apposed other-side division (r_left vs r_app, V vs V_app) without false symmetry",
        "kept_primary": "Conserved totals (V+V_app = x, U+E = M) & exact step differences",
        "empowered_residual": "What is left (r_left, U) vs. what exited into NOT (m*V, Delta E = -Delta U, +2 comm, D59)",
        "feeds_next": ("directionality", "table", "timing"),
        "python_api": "appose_remainders_and_not_transmutation",
    },
    {
        "blade_no": 4,
        "blade": "directionality",
        "title": "Odd Displacement-First vs. Even Placement-First Census",
        "directionalities": "Odd non-zero crossings (Fano c_h odd, [7,4,3], (3x+1)//2) vs. even closed pairs ([8,4,4], x//2)",
        "kept_primary": "Subset parity crossing vector, Nonius pitch, & [9,5,3] / GF(8) alpha^2 = 4 bridge",
        "empowered_residual": "Even rank-4 split (14 cosets vs 56 tetrahedra) & Farey cut-word jumps",
        "feeds_next": ("appose", "arena", "tomography"),
        "python_api": "compare_odd_displacement_vs_even_placement, allway_fano_profile_8bit",
    },
    {
        "blade_no": 5,
        "blade": "table",
        "title": "Scene-Free Relational Table & L1c Probe Engine",
        "directionalities": "Partition ker(c) before numeric distance; Situated Determination First->Next",
        "kept_primary": "Column roles (CONSTANT, ADDRESS, READER), 6-state logic, & Bellman minimax probe plan",
        "empowered_residual": "Co-alias ambiguity U(x; J), minimal forbidden combinations (nKots), & 0R L1c singletons",
        "feeds_next": ("cleave", "views", "appose"),
        "python_api": "PreparedScene, minimal_forbidden_partials_nkots, decompose_empirical_laws",
    },
    {
        "blade_no": 6,
        "blade": "cleave",
        "title": "Continuous Quotient/Remainder Cleaving & Seam Split",
        "directionalities": "Coarse bin quotient a(x) before local threshold resolution b(q) - x",
        "kept_primary": "Lossless Hol_{(a,b)}(x) = (a(x), b(a(x)) - x) packet + midpoint seam partitions",
        "empowered_residual": "Intra-bin seam collisions preventing ADDRESS feature abandonment",
        "feeds_next": ("series", "table"),
        "python_api": "PreparedScene.from_continuous_cleave, wrap_lossy_cleave, resolve_cleave_seam_collisions",
    },
    {
        "blade_no": 7,
        "blade": "views",
        "title": "Split-View Join Hallucination & Causal Restriction Auditor",
        "directionalities": "Join-before-project vs. project-then-join (non-commuting order defect)",
        "kept_primary": "Irredundant added projections restoring exact base table from partial schemas",
        "empowered_residual": "Spurious phantom joined tuples + Berkson 2x2 survival collider det(H) != 0",
        "feeds_next": ("table", "appose"),
        "python_api": "audit_and_repair_views, PreparedScene.audit_restriction_monotonicity",
    },
    {
        "blade_no": 8,
        "blade": "series",
        "title": "Arbitrary Residuals, Divided-Difference Jets & Pole Discovery",
        "directionalities": "Exact center S_n pressure + forward/confluent Newton-de Boor divided differences",
        "kept_primary": "Outlier-amplified Praat weights 1 + E_i/E_bar, exact P(x)/Q(x) poles, & rational Schur",
        "empowered_residual": "Non-uniform seam jumps (Delta^3 != 0) & hidden-nuisance orthogonal projection r_ret",
        "feeds_next": ("timing", "tomography"),
        "python_api": "analyze_arbitrary_residuals, de_boor_poly_divided_difference, invert_rational_poles_cauchy_jacobi, schur_covariance_split",
    },
    {
        "blade_no": 9,
        "blade": "mesh",
        "title": "Hodge-Helmholtz Network & Cographic Fault Isolation",
        "directionalities": "Edge-wise Kirchhoff cycle curl vs. vertex potential without L^2 smearing",
        "kept_primary": "Exact rational potentials phi, divergence, & minimum-cut fault attributions",
        "empowered_residual": "Cycle holonomy s = C_fund * y pinpointing clean vs ambiguous L1c subnetworks",
        "feeds_next": ("table", "timing"),
        "python_api": "hodge_helmholtz_graph_solve, sparse_cographic_fault_decode",
    },
    {
        "blade_no": 10,
        "blade": "tomography",
        "title": "Float-Free Cyclotomic Q[z] Shear & 142857 Green's Kernel",
        "directionalities": "Base shear b -> b + mh unblinding vs. fixed-radix period divisibility b | m",
        "kept_primary": "Exact O(m) inverse via Dirichlet T_+(s)^-1 (trace 1) & pair-field triangle reduction",
        "empowered_residual": "Blind-tread divisor kernels gcd(P_{m,b}, z^m-1) & cyclotomic null modes",
        "feeds_next": ("block", "series"),
        "python_api": "audit_floor_quotient_blind_trichotomy_eq74, invert_base_shear_eq75, dirichlet_greens_carry_kernel, reciprocal_142857_deconvolve",
    },
    {
        "blade_no": 11,
        "blade": "timing",
        "title": "(NOT, N'T, UN) Timing, AutoTimingWindow, Crossing & NOT-Flush",
        "directionalities": "Compare each gap with the elapsed appointments times P. Try a shared error or a change of reference.",
        "kept_primary": "Least bound over positive periods, common origins, signed lane schedules and epoch order when known",
        "empowered_residual": "Which errors can recur together, which turns change, and which next arrivals still fit?",
        "feeds_next": ("series", "arena", "appose"),
        "python_api": "clock_from_contacts, analyze_timing_and_jitter_differentials, observe_8lane_integer_ticks, audit_continuous_lag_and_chiral_jitter",
    },
    {
        "blade_no": 12,
        "blade": "arena",
        "title": "256-Automaton, 4096 Arena, 1.000x EpochInverse & Golay [24,12,8]",
        "directionalities": "Bit-selective single-flip writes (0-bit eq / 1-bit leader) across Klein-4 & Golay lift",
        "kept_primary": "Unique canonical q_sec (4096->1), O(1) 2-byte EpochInverse, & 3-error Golay correction",
        "empowered_residual": "256 common-mode cancellations & 1,771 explicit weight-4 M_24 sextet tie seams",
        "feeds_next": ("directionality", "appose", "relate"),
        "python_api": "Automaton256Sitter, Arena4096BitRouter, epoch_inverse_844_encode, golay24_encode, golay24_decode",
    },
    {
        "blade_no": 13,
        "blade": "jet",
        "title": "2^k-1 Operator Cube, Boolean Polarization, 2-Jet Curvature & Lensing Curl",
        "directionalities": "Ordered matrix/jet coupling (b[U2,U1], K[v,v]) vs. additive first derivatives",
        "kept_primary": "Exact 2-jet acceleration a = J^-1(b - K[v,v]), Mobius Xi_S & EM9a coupled increment",
        "empowered_residual": "Linear tangent bias, pipe cancellation ratio & nonzero rotational curl A - A^T",
        "feeds_next": ("nonabelian", "aha", "series"),
        "python_api": "noncommutative_operator_cube, multilinear_boolean_cube_polarization, invert_2jet_curved_chart_and_contacts",
    },
    {
        "blade_no": 14,
        "blade": "nonabelian",
        "title": "Rooted-Forest Non-Abelian Gauge Holonomy & Cayley SO(3,Q) Fault Decoder",
        "directionalities": "Ordered group path transport g_v^-1 T_c g_u over SO(3,Q), Aff(1,Q) & GL_k(Q)",
        "kept_primary": "Chord Wilson holonomies H_c, rational Rodrigues R(u) & replacement-tree edge repair",
        "empowered_residual": "Abelian-blind curvature (zero sum yet H_c != I) & exact left fault matrix Delta",
        "feeds_next": ("mesh", "jet", "unfreeze"),
        "python_api": "cayley_so3_rational, cayley_so3_inverse_gibbs, affine_1d_matrix_q, nonabelian_graph_holonomy",
    },
    {
        "blade_no": 15,
        "blade": "unfreeze",
        "title": "Unfrozen b^m-1 Cyclotomic Family, 3:8 Strict Non-Symmetry, AOE & Tropical Creases",
        "directionalities": "Whole modulus divisor lattice, forward 3 vs backward 8 pinning & idempotent (min,+)",
        "kept_primary": "Prime fields vs composite sub-cycle rings, AOE W - C displacement & exact crease roots",
        "empowered_residual": "Zsigmondy m=6 reabsorption, unequal opposed faces Xi & tropical tie-alias U >= 1",
        "feeds_next": ("block", "relate", "aha"),
        "python_api": "trace_unfrozen_modulus_family, audit_strict_nonsymmetry_and_aoe, tropical_minplus_crease_roots",
    },
    {
        "blade_no": 16,
        "blade": "relate",
        "title": "Cyclic Knaster-Tarski Fixpoint, Composed Ambiguity B_{R o p} & [8,4,4] Weightless Learner",
        "directionalities": "Schedule-confluent cyclic constraint fixpoints & forward/backward [8,4,4] count retention",
        "kept_primary": "Unique converged domains across reversed/shifted passes & online bits/byte log scores",
        "empowered_residual": "Pure-fiber ambiguity births B_{R o p}, per-scope attainment weights & provenance rows",
        "feeds_next": ("table", "appose", "arena"),
        "python_api": "propagate_nonlinear_fixpoint, audit_composed_ambiguity_birth, RelationalEpochLearner",
    },
    {
        "blade_no": 17,
        "blade": "vision",
        "title": "Visual Signal & Spatial Error Correction (10 Operators) + Base-as-H-in-a-Tophat",
        "directionalities": "In-out projection, out-in stereopsis/cofactor inverse, & multi-pointal (K>=3) fusion without excluding the scene",
        "kept_primary": "Exact 3D (X,Y,Z), d_min=K-1 single-eye QEC repair, Base-b epimorphisms H_b/H_inf, & barycentric cut focus c_ab",
        "empowered_residual": "Disparity, Parallax, Occlusion rescue, Diplopia ghosts (U->0), Divergence rays, Saccade jumps, & dial J_w",
        "feeds_next": ("jet", "nonabelian", "appose"),
        "python_api": "VISUAL_SPATIAL_QEC_OPERATORS, base_as_h_in_tophat, visual_spatial_qec_scene, collatz_visual_spatial_scene",
    },
    {
        "blade_no": 18,
        "blade": "flux",
        "title": "Jacobi Bond-Flux Sexton, Sturm 3-Count Timing (K=z+g+t) & U62/C3C.7 Character Twist",
        "directionalities": "Forward bond-flux staircase q_n vs. reciprocal Stieltjes flux sum 1/f_k vs. tail spectral capacity t_n",
        "kept_primary": "Exact square-root-free Jacobi chain (h_n, b_n), site law f_k+f_{k+1}=a^2 P_k^2, & K = z_n + g_n + t_n",
        "empowered_residual": "Unresolved tail h_0 - sum b_k, sign-flip reversals, Toeplitz first-negative k*, & class number z=(1-chi(2))h(-p)/2",
        "feeds_next": ("seked", "series", "tomography"),
        "python_api": "moments_to_jacobi_chain, jacobi_bond_flux_sexton, u62_lift_defect_and_class_number",
    },
    {
        "blade_no": 19,
        "blade": "seked",
        "title": "Egyptian Seked/Rwy (W,M,mu) Reciprocity, Base-b Fair-Game, Ternary [4,2,3] & Mod-24 Prime Aperture",
        "directionalities": "Simultaneous EVEN (W), ODD (M), & NULL (mu=W-M) full+fraction+skm reading + ternary PG(1,3) & Base-b balance",
        "kept_primary": "Exact 3-modulus reciprocity, Einstein/Bondi chords (17/23, -11/19), B-run valley solver, & [4,2,3] tetracode",
        "empowered_residual": "Displaced quotient surface Q_m(z,a), mod-24 Fano prime syndromes, Prime One-Null Aperture, & saturated CRT-cell guard",
        "feeds_next": ("aha", "appose", "vision"),
        "python_api": "seked_rwy_three_modulus_reciprocity, ternary_tetracode_423_decompose, base_b_fair_game_and_run_matrix, mod24_fano_prime_and_one_null_audit",
    },
    {
        "blade_no": 20,
        "blade": "extension",
        "title": "10-Class M-Reachability Pairing Cocycle, [8,4,4] Punctures, 172-Kernel Fano Closure & Overlapping Real-H",
        "directionalities": "Order-free 30-Fano kernel intersection (max depth 2) vs. cyclic S<->Q bijections vs. overlapping 7-window real-H",
        "kept_primary": "64=S(+)Q 10-class partition, 2,048 [8,4,4] puncture laws, 172 co-alias kernels, & exact overlapping P+Q=I return",
        "empowered_residual": "42-pair/210-triangle zero-marginal cocycle, 64 odd-weight common-mode discriminators, & all-7-pin V18 pressure",
        "feeds_next": ("calibrate", "arena", "mesh"),
        "python_api": "m_reachability_10class_pairing_cocycle, hamming8_all_punctures_audit, fano_30_extension_closure_172_and_64, overlapping_real_h_window_calibration",
    },
    {
        "blade_no": 21,
        "blade": "calibrate",
        "title": "NOT-NOT Double-Annihilator, Cyclotomic Shunts & Blind Modes, Type-Free Hardware Eq/Im/Miss & 10 Falsifiers",
        "directionalities": "Permitted changes ker(A) <-> indirect invariants (ker A)^perp, raw vs. normalized shunts, & moving-pin covariant frames",
        "kept_primary": "Exact double-annihilator return, Period-6 B_7->ker(H), N_d(X) in Z[X], strict Im(A)<Im(B) hardware calibration, & 10/10 falsifiers",
        "empowered_residual": "Raw shunt tear (Phi_d(1)-1), cyclotomic blind orders, reciprocal ANDNOT twills, EM18i/j Schur bounds, & 5-family partition",
        "feeds_next": ("table", "views", "tomography"),
        "python_api": "calibration_not_not_and_period_six_bridge, cyclotomic_shunts_and_blind_modes, type_free_bilinear_trace_calibration, reciprocal_andnot_twill_and_boundary_schur, moving_pin_covariant_five_family_and_falsifiers",
    },
)


class PRCTSwissMultitool:
    """Fold-out 21-blade Swiss-Army orchestrator empowering residuals directly across all PRCT engines."""

    _BLADE_ALIASES: dict[str, str] = {
        **{a["blade"]: a["blade"] for a in PRCT_MULTITOOL_ASPECTS},
        **{str(a["blade_no"]): a["blade"] for a in PRCT_MULTITOOL_ASPECTS},
        "swiss": "block",
        "egypt": "aha",
        "rhind": "aha",
        "horus": "aha",
        "left_gone": "appose",
        "not": "appose",
        "odd_even": "directionality",
        "scene": "table",
        "quantize": "cleave",
        "join": "views",
        "residuals": "series",
        "graph": "mesh",
        "shear": "tomography",
        "jitter": "timing",
        "4096": "arena",
        "curvature": "jet",
        "curl": "jet",
        "2jet": "jet",
        "so3": "nonabelian",
        "gauge": "nonabelian",
        "holonomy": "nonabelian",
        "tropical": "unfreeze",
        "aoe": "unfreeze",
        "fixpoint": "relate",
        "converge": "relate",
        "spatial": "vision",
        "qec": "vision",
        "stereopsis": "vision",
        "base_h": "vision",
        "collatz_vision": "vision",
        "sexton": "flux",
        "jacobi": "flux",
        "sturm": "flux",
        "u62": "flux",
        "rwy": "seked",
        "tetracode": "seked",
        "fair_game": "seked",
        "mod24": "seked",
        "fano172": "extension",
        "puncture": "extension",
        "m_reach": "extension",
        "real_h": "extension",
        "shunt": "calibrate",
        "blind_modes": "calibrate",
        "hardware": "calibrate",
        "twill": "calibrate",
        "falsifiers": "calibrate",
    }

    @classmethod
    def aspects(cls) -> tuple[dict[str, Any], ...]:
        """Return metadata descriptions for all 21 PRCT Swiss-Multitool blades."""
        return PRCT_MULTITOOL_ASPECTS

    @classmethod
    def format_aspects_text(cls) -> str:
        """Render all 21 Swiss-Multitool blades into a readable plain-English guide."""
        lines = [
            "PRCT ZERO-SILO MULTITOOL (21 FOLD-OUT BLADES — EXACT Z/Q RELATIVE PERSPECTIVES)",
            "=" * 92,
        ]
        for asp in PRCT_MULTITOOL_ASPECTS:
            lines.append(f"[{asp['blade_no']:02d}] {asp['blade']:<15} — {asp['title']}")
            lines.append(f"     Directionality   : {asp['directionalities']}")
            lines.append(f"     Kept Primary     : {asp['kept_primary']}")
            lines.append(f"     Empowers Residual: {asp['empowered_residual']}")
            lines.append(f"     Next Handoffs    : {', '.join(asp['feeds_next'])}")
            lines.append(f"     Python API       : {asp['python_api']}")
        return "\n".join(lines)

    @classmethod
    def resolve_blade_name(cls, blade: str) -> str:
        """Resolve canonical blade name from blade number, alias, or name."""
        key = str(blade).strip().lower().replace("-", "_")
        if key in cls._BLADE_ALIASES:
            return cls._BLADE_ALIASES[key]
        raise PRCTInputError(f"unknown multitool blade {blade!r}; valid: {[a['blade'] for a in PRCT_MULTITOOL_ASPECTS]}")

    @classmethod
    def open_blade(
        cls,
        blade: str,
        payload: Any = None,
        *,
        direction: str = "apposed",
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Open and execute one named Swiss-Multitool blade on `payload` or a `PRCTCarrier` without dropping residuals."""
        name = cls.resolve_blade_name(blade)
        spec = next(a for a in PRCT_MULTITOOL_ASPECTS if a["blade"] == name)

        carrier: Optional[PRCTCarrier] = payload if isinstance(payload, PRCTCarrier) else None
        raw_p = carrier.raw_input if carrier is not None else payload

        if name == "block":
            def_m = 7
            def_d = 3
            if carrier is not None:
                nz_ints = [abs(v) for v in carrier.integers if abs(v) >= 2]
                if len(nz_ints) >= 2:
                    def_d, def_m = nz_ints[0], max(3, min(nz_ints[1], 31))
                elif len(nz_ints) == 1:
                    def_d = nz_ints[0]
            elif isinstance(raw_p, Mapping):
                def_m = int(raw_p.get("m", 7))
                def_d = int(raw_p.get("d", 3))
            m_v = exact_int(kwargs.get("m", def_m), "m")
            d_v = exact_int(kwargs.get("d", def_d), "d")
            b_v = exact_int(kwargs.get("b", raw_p["b"] if isinstance(raw_p, Mapping) and "b" in raw_p else 2), "b")
            detail = universal_offset_block_10ops(m_v, d_v, b=b_v)
            if isinstance(raw_p, Mapping) and "readings" in raw_p:
                detail["helly2_intervals"] = intersect_carry_intervals(raw_p["readings"])
            kept = {"op1_phi": detail["op1_phi"], "unbiased_single_offset": detail["unbiased_single_offset"]}
            left = {"op3_residue_permutation": detail["op3_residue_permutation"], "op2_carry_profile": detail["op2_carry_profile"]}
            gone = {"op9_kernel_pair": detail["op9_kernel_pair"], "even_betwixt_center_pair": detail["even_betwixt_center_pair"]}

        elif name == "aha":
            if carrier is not None:
                if isinstance(carrier.raw_input, str) and "=" in carrier.raw_input:
                    src_aha: Any = carrier.raw_input
                elif carrier.scalars:
                    src_aha = carrier.scalars[-1]
                elif carrier.integers:
                    src_aha = Fraction(abs(carrier.integers[-1]) or 19, 7)
                else:
                    src_aha = "x + 1/7*x = 19"
            else:
                src_aha = payload if payload is not None else "x + 1/7*x = 19"
            detail = egyptian_aha_inline(
                src_aha,
                target=kwargs.get("target"),
                trial_whole=kwargs.get("trial_whole"),
                second_trial=kwargs.get("second_trial"),
                third_trial=kwargs.get("third_trial"),
                direction=direction,
                horus_bits=exact_int(kwargs.get("horus_bits", 6), "horus_bits"),
            )
            kept = detail.get("aha_solution", detail.get("positive_root", detail.get("value")))
            sol_d = detail.get("solution_decomposition") or detail.get("decomposition") or {}
            left = {
                "trial_residual_gap": detail.get("trial_residual_gap", detail.get("residual_0_what_is_left")),
                "proper_remainder": sol_d.get("proper_remainder") if isinstance(sol_d, Mapping) else None,
            }
            gone = {
                "skm_completion": sol_d.get("skm_completion_to_unity") if isinstance(sol_d, Mapping) else None,
                "skm_verification_residual": detail.get("skm_verification_residual", Fraction(0)),
            }

        elif name == "appose":
            if carrier is not None:
                if carrier.scalars:
                    q_last = carrier.scalars[-1]
                    wx_def = abs(q_last.numerator) or 23
                    mm_def = q_last.denominator if q_last.denominator > 1 else 7
                elif carrier.integers:
                    wx_def = abs(carrier.integers[-1]) or 23
                    mm_def = 7
                else:
                    wx_def, mm_def = 23, 7
                detail = appose_remainders_and_not_transmutation(
                    whole_x=exact_int(kwargs.get("whole_x", wx_def), "whole_x"),
                    modulus_m=exact_int(kwargs.get("modulus_m", mm_def), "modulus_m"),
                    step_d=exact_int(kwargs.get("step_d", kwargs.get("d", 3)), "step_d"),
                    phase_h=exact_int(kwargs.get("phase_h", 2), "phase_h"),
                    bit_width=exact_int(kwargs.get("bit_width", 8), "bit_width"),
                    probe_mask=exact_int(kwargs.get("probe_mask", 0x35), "probe_mask"),
                    whole_mask=exact_int(kwargs.get("whole_mask", 0x5F), "whole_mask"),
                    slice_s=exact_int(kwargs.get("slice_s", 3), "slice_s"),
                )
            elif isinstance(payload, Mapping):
                detail = appose_remainders_and_not_transmutation(
                    whole_x=exact_int(payload.get("whole_x", 23), "whole_x"),
                    modulus_m=exact_int(payload.get("modulus_m", 7), "modulus_m"),
                    step_d=exact_int(payload.get("step_d", 3), "step_d"),
                    phase_h=exact_int(payload.get("phase_h", 2), "phase_h"),
                    bit_width=exact_int(kwargs.get("bit_width", payload.get("bit_width", 8)), "bit_width"),
                    probe_mask=exact_int(kwargs.get("probe_mask", payload.get("probe_mask", 0x35)), "probe_mask"),
                    whole_mask=exact_int(kwargs.get("whole_mask", payload.get("whole_mask", 0x5F)), "whole_mask"),
                    slice_s=exact_int(kwargs.get("slice_s", payload.get("slice_s", 3)), "slice_s"),
                )
            else:
                detail = appose_remainders_and_not_transmutation(
                    whole_x=exact_int(kwargs.get("whole_x", payload if isinstance(payload, int) else 23), "whole_x"),
                    modulus_m=exact_int(kwargs.get("modulus_m", 7), "modulus_m"),
                    step_d=exact_int(kwargs.get("step_d", 3), "step_d"),
                    phase_h=exact_int(kwargs.get("phase_h", 2), "phase_h"),
                    bit_width=exact_int(kwargs.get("bit_width", 8), "bit_width"),
                    probe_mask=exact_int(kwargs.get("probe_mask", 0x35), "probe_mask"),
                    whole_mask=exact_int(kwargs.get("whole_mask", 0x5F), "whole_mask"),
                    slice_s=exact_int(kwargs.get("slice_s", 3), "slice_s"),
                )
            ra = detail["remainder_vs_gone_apposition"]
            kept = {"V_quotient": ra["V_quotient"], "V_apposed_quotient": ra["V_apposed_quotient"]}
            left = {"what_is_left_r": ra["what_is_left_r"], "apposed_remainder_r_app": ra["apposed_remainder_r_app"]}
            gone = {"what_is_gone_scaled_mV": ra["what_is_gone_scaled_mV"], "precipitation": detail["alias_to_not_precipitation"]}

        elif name == "directionality":
            if carrier is not None:
                rat_sample = carrier.scalars[-1] if carrier.scalars else kwargs.get("rational_sample", Fraction(5, 7))
                int_s = abs(carrier.integers[-1]) if carrier.integers else exact_int(kwargs.get("int_sample", 13), "int_sample")
                m8_v = (int_s & 0xFF) if carrier.integers else exact_int(kwargs.get("mask8", 0x35), "mask8")
            else:
                rat_sample = payload if isinstance(payload, (Fraction, int)) or (isinstance(payload, str) and "/" in payload) else kwargs.get("rational_sample", Fraction(5, 7))
                m8_v = exact_int(kwargs.get("mask8", payload if isinstance(payload, int) else 0x35), "mask8")
                int_s = exact_int(kwargs.get("int_sample", 13), "int_sample")
            detail = compare_odd_displacement_vs_even_placement(
                mask8=m8_v,
                rational_sample=rat_sample,
                int_sample=int_s,
            )
            kept = {"odd_3x_plus_1_over_2": detail["arithmetic_parity_step"], "offset_blocks": detail["offset_blocks"]}
            left = {"fano_crossings": detail["fano_allway_census"]["sample_profile"]["crossings_7"], "ro_rem": detail["egyptian_directionalities"]["even_placement_first"]["ro_remainder_what_is_left"]}
            gone = {"sample_complement_delta_negated": detail["fano_allway_census"]["sample_complement_delta_negated"], "gf8_unvisited_alpha2": detail["code_tower_and_layer_atlas"]["gf8_midy_unvisited_alpha2"]}

        elif name == "table":
            if carrier is not None and carrier.table_rows is not None and carrier.table_cols is not None:
                src: Any = PreparedScene(carrier.table_rows, carrier.table_cols)
            else:
                src = raw_p if raw_p is not None else [{"a": 0, "b": 0, "t": 0}, {"a": 0, "b": 1, "t": 0}, {"a": 1, "b": 0, "t": 1}, {"a": 1, "b": 1, "t": 1}]
            detail = cowork_auto_pipeline(src, mode="table", target_col=kwargs.get("target_col"))
            kept = detail.get("column_roles")
            left = detail.get("target_probe_plan") or detail.get("continuous_cleave")
            gone = detail.get("minimal_forbidden_nkots") or detail.get("empirical_law_decomposition")

        elif name == "cleave":
            if carrier is not None:
                vec: Any = carrier.residuals if carrier.residuals else (carrier.scalars if carrier.scalars else [Fraction(-7, 3), Fraction(0), Fraction(11, 5), Fraction(19, 4)])
            else:
                vec = payload if payload is not None else [Fraction(-7, 3), Fraction(0), Fraction(11, 5), Fraction(19, 4)]
            fa_c, lb_c = make_cleave_pair(str(kwargs.get("cleave_mode", "quantize")), permissive_rational(kwargs.get("step", Fraction(1, 3))))
            detail = wrap_lossy_cleave(vec, fa_c, lb_c)
            kept = detail["recovered"]
            left = detail["packets"]
            gone = {"zero_loss_exact": detail["zero_loss_exact"]}

        elif name == "views":
            if isinstance(raw_p, Mapping) and "rows" in raw_p and "views" in raw_p:
                detail = audit_and_repair_views(raw_p["rows"], raw_p["col_names"], raw_p["views"])
            elif carrier is not None and carrier.table_rows is not None and carrier.table_cols is not None and len(carrier.table_cols) >= 3:
                c0, c1, c2 = carrier.table_cols[0], carrier.table_cols[1], carrier.table_cols[2]
                sub_rows = [tuple(r[:3]) for r in carrier.table_rows]
                detail = audit_and_repair_views(sub_rows, (c0, c1, c2), {f"{c0}_{c1}": [c0, c1], f"{c1}_{c2}": [c1, c2], f"{c0}_{c2}": [c0, c2]})
            else:
                detail = audit_and_repair_views([(0, 0, 0), (0, 1, 1), (1, 0, 1)], ("a", "b", "c"), {"AB": ["a", "b"], "BC": ["b", "c"], "AC": ["a", "c"]})
            kept = detail["added_views"]
            left = detail["defect_profiles"]
            gone = {"spurious_count": detail["spurious_count"], "remaining_spurious_count": detail["remaining_spurious_count"]}

        elif name == "series":
            if carrier is not None and carrier.timing_dict is not None:
                if len(carrier.residuals) < 2:
                    raise PRCTInputError("timing series requires at least two recorded gaps")
                vec_s = carrier.residuals
            elif carrier is not None:
                # Even two observations can determine a signed origin.
                # A longer built-in example would silently change the sites.
                vec_s = carrier.residuals or carrier.scalars
                if not vec_s:
                    raise PRCTInputError("series needs numeric observations")
            else:
                vec_s = payload if payload is not None else [Fraction(-1, 28), 0, Fraction(1, 10), Fraction(1, 2), -2, Fraction(-5, 2), Fraction(7, 4)]
            detail = analyze_arbitrary_residuals(vec_s, x_nodes=kwargs.get("x_nodes"), rational_pq=kwargs.get("rational_pq"))
            kept = detail["sn_pressure"]
            left = detail["differences"]
            gone = detail["cauchy_jacobi_rational_fit"] or detail["sliding_743"]

        elif name == "mesh":
            if carrier is not None and carrier.edges:
                src_m: Any = {"edges": list(carrier.edges), "edge_bounds": carrier.edge_bounds}
            else:
                src_m = raw_p if raw_p is not None else [(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)]
            detail = cowork_auto_pipeline(src_m, mode="mesh", max_faults=exact_int(kwargs.get("max_faults", 2), "max_faults"))
            kept = detail["hodge_helmholtz"]["potential_phi"]
            left = detail["hodge_helmholtz"]["r_curl"]
            gone = detail.get("cographic_fault_decode") or detail["hodge_helmholtz"]["nonzero_cycles"]

        elif name == "tomography":
            m_t = exact_int(kwargs.get("m", min(24, max(4, len(carrier.residuals))) if (carrier is not None and len(carrier.residuals) >= 4) else 6), "m")
            b_t = exact_int(kwargs.get("b", 2), "b")
            detail = cowork_auto_pipeline(raw_p if isinstance(raw_p, Mapping) else {}, mode="tomography", shear_m=m_t, shear_b=b_t)
            kept = detail["eq74_trichotomy"]
            left = detail["cyclic_tomography"]
            gone = detail.get("eq75_shear_inversion")

        elif name == "timing":
            if carrier is not None and carrier.timing_dict is not None:
                src_t: Any = carrier.timing_dict
            elif carrier is not None and not carrier.lineage and isinstance(raw_p, (str, Path, tuple, list)):
                src_t = raw_p
            elif carrier is not None and len(carrier.residuals) >= 4 and all(carrier.residuals[i] < carrier.residuals[i + 1] for i in range(len(carrier.residuals) - 1)):
                src_t = {"arrivals": list(carrier.residuals), "include_lag_and_chiral": True}
            else:
                src_t = raw_p if raw_p is not None else {"arrivals": [0, 105, 196, 304, 397, 500], "period": 100, "jitter_bound": 5, "include_lag_and_chiral": True}
            src_t = _timing_request(src_t, **kwargs)
            detail = cowork_auto_pipeline(src_t, mode="timing")
            _check_lane_evidence(detail["timing_jitter"], src_t)
            kept = _arrival_evidence(detail["timing_jitter"], src_t)
            if kept is not None:
                detail["timing_jitter"]["arrival_timing"] = kept
            left = detail["timing_jitter"].get("lag_and_chiral_ring")
            gone = detail["timing_jitter"].get("lane8_untime")

        elif name == "jet":
            two_b = kwargs.get("two_plane_b", Fraction(1, 2))
            jet_d = invert_2jet_curved_chart_and_contacts(two_plane_b=two_b)
            a_mats = [
                [[Fraction(1), Fraction(2)], [Fraction(0), Fraction(1)]],
                [[Fraction(2), Fraction(-1)], [Fraction(1), Fraction(0)]],
                [[Fraction(1), Fraction(0)], [Fraction(3), Fraction(-1)]],
            ]
            da_mats = [
                [[Fraction(0), Fraction(1)], [Fraction(-1), Fraction(2)]],
                [[Fraction(1), Fraction(1)], [Fraction(0), Fraction(-2)]],
                [[Fraction(2), Fraction(-1)], [Fraction(1), Fraction(1)]],
            ]
            cube_d = noncommutative_operator_cube(a_mats, da_mats)
            if carrier is not None and len(carrier.residuals) >= 4:
                cube_v: Any = list(carrier.residuals[:8]) if len(carrier.residuals) >= 8 else list(carrier.residuals[:4])
            else:
                cube_v = raw_p if (isinstance(raw_p, (list, tuple)) and len(raw_p) in (4, 8)) else [0, 1, -1, 2, 1, 0, -2, 3]
            pol_d = multilinear_boolean_cube_polarization(cube_v)
            detail = {"jet_and_lensing": jet_d, "operator_cube": cube_d, "boolean_polarization": pol_d}
            kept = {"acceleration_exact": jet_d["jet_2_curved_chart"]["acceleration_exact"], "mobius_xi": pol_d["mobius_coefficients_xi"]}
            left = {"connection_bias_error": jet_d["jet_2_curved_chart"]["connection_bias_error"], "pipe_cancellation_ratio": pol_d["pipe_cancellation_ratio_linear"]}
            gone = {"lensing_curl_12": jet_d["two_plane_lensing_curl"]["curl_12"], "linear_tangent_bias_error": cube_d["linear_tangent_bias_error"]}

        elif name == "nonabelian":
            if isinstance(raw_p, Mapping) and "edges" in raw_p and raw_p["edges"] and isinstance(raw_p["edges"][0][2], (list, tuple)):
                n_v = exact_int(raw_p.get("num_vertices", 4), "num_vertices")
                e_list = raw_p["edges"]
            else:
                # Default 4-vertex K_4 gauge network over SO(3, Q) with fault on edge 1
                phi0 = _mat_eye_q(3)
                phi1 = cayley_so3_rational(1, 2, -1)
                phi2 = cayley_so3_rational(-2, 1, 3)
                phi3 = cayley_so3_rational(3, -1, 2)
                frames = (phi0, phi1, phi2, phi3)
                fault_d = cayley_so3_rational(2, -3, 1)
                spec_edges = [(0, 1), (1, 2), (2, 3), (0, 2), (1, 3), (0, 3)]
                e_list = []
                for idx_e, (u_e, v_e) in enumerate(spec_edges):
                    t_tr = mat_mul_q(frames[v_e], _mat_transpose_q(frames[u_e]))
                    if idx_e == 1:
                        t_tr = mat_mul_q(fault_d, t_tr)
                    e_list.append((u_e, v_e, t_tr))
                n_v = 4
            detail = nonabelian_graph_holonomy(n_v, e_list, locate_single_fault=True)
            kept = {"active_nonzero_chords": detail["active_nonzero_chords"], "single_fault_status": detail["single_fault_diagnosis"]["status"]}
            left = {"implicated_edges": detail["single_fault_diagnosis"].get("implicated_edges"), "abelian_blind": detail["abelian_blind_curvature_detected"]}
            if detail["single_fault_diagnosis"].get("undetectable_fault_edges"):
                left["undetectable_fault_edges"] = detail["single_fault_diagnosis"]["undetectable_fault_edges"]
            gone = {"recovered_left_fault_Delta": detail["single_fault_diagnosis"].get("recovered_left_fault_matrix_Delta")}

        elif name == "unfreeze":
            bb_u = exact_int(kwargs.get("base_b", kwargs.get("b", 2)), "base_b")
            mm_u = exact_int(kwargs.get("max_m", kwargs.get("m", 12)), "max_m")
            if carrier is not None and len(carrier.residuals) >= 3:
                trop_c: Any = list(carrier.residuals[:6])
            else:
                trop_c = raw_p if (isinstance(raw_p, (list, tuple)) and raw_p and not isinstance(raw_p[0], (list, tuple))) else [6, 2, 0, 1, 4]
            unf = trace_unfrozen_modulus_family(bb_u, mm_u)
            nsy = audit_strict_nonsymmetry_and_aoe(7, 10)
            trp = tropical_minplus_crease_roots(trop_c)
            detail = {"unfrozen_family": unf, "nonsymmetry_and_aoe": nsy, "tropical_creases": trp}
            kept = {"field_ms": unf["field_ms"], "aoe_W_minus_C": nsy["aoe_asymmetric_operator_equipoise"]["response_W_minus_C"], "crease_roots": trp["crease_roots"]}
            left = {"zsigmondy_gaps": unf["zsigmondy_reabsorption_ms"], "fwd_vs_bwd": (nsy["resolution_asymmetry"]["forward_steps_to_singleton"], nsy["resolution_asymmetry"]["backward_steps_to_singleton"])}
            gone = {"fold_residue": unf["end_around_fold"]["folded_residue"], "tropical_root_details": trp["root_details"]}

        elif name == "relate":
            if carrier is not None and len(carrier.bytes_trace) >= 8:
                txt_r: Any = carrier.bytes_trace
            else:
                txt_r = raw_p if isinstance(raw_p, (str, bytes, bytearray)) else "the relation returns at every offset and the relation returns at every seam "
            learner = RelationalEpochLearner()
            ls_res = learner.learn_stream(txt_r)
            amb_res = audit_composed_ambiguity_birth()
            conv_res = cls.converge()
            detail = {"relational_learner": ls_res, "composed_ambiguity_birth": amb_res, "cyclic_fixpoint": conv_res}
            kept = {"online_bits_per_byte": ls_res["online_bits_per_byte"], "fixpoint_domains": conv_res["final_domains"]}
            left = {"last_provenance": ls_res["last_provenance"], "pure_births": amb_res["pure_fiber_collision_birth_count"]}
            gone = {"compression_gain": ls_res["compression_gain_bits_per_byte"], "pin_resets": ls_res["pin_resets"]}

        elif name == "vision":
            if carrier is not None and carrier.integers:
                nz_c = [v for v in carrier.integers if v != 0]
                cx_def = nz_c[-1] if nz_c else 27
            elif isinstance(raw_p, int) and type(raw_p) is not bool:
                cx_def = raw_p
            elif isinstance(raw_p, Mapping):
                cx_def = int(raw_p.get("x0", 27))
            else:
                cx_def = 27
            collatz_x = exact_int(kwargs.get("collatz_x", cx_def), "collatz_x")
            steps_l = exact_int(kwargs.get("steps_L", 8), "steps_L")
            q_sh = exact_int(kwargs.get("q_shift", 1), "q_shift")
            spatial_d = visual_spatial_qec_scene()
            base_h_d = base_as_h_in_tophat(collatz_x, -collatz_x - 1, bases=(2, 3, 6))
            col_vis_d = collatz_visual_spatial_scene(collatz_x, steps_L=steps_l, q_shift=q_sh)
            detail = {
                "visual_spatial_qec": spatial_d,
                "base_as_h_in_tophat": base_h_d,
                "collatz_visual_spatial": col_vis_d,
            }
            kept = {
                "all_3d_points_recovered_exact": spatial_d["all_points_recovered_exact"],
                "base_epimorphisms_exact": base_h_d["all_epimorphisms_exact"],
                "collatz_out_in_stereopsis_exact": col_vis_d["stereopsis_out_in_exact"],
            }
            left = {
                "diplopia_eliminated": spatial_d["diplopia_disambiguation"]["diplopia_eliminated"],
                "collatz_disparity_mu": col_vis_d["disparity_mu"],
                "perspective_dial_J_w": col_vis_d["perspective_dial_J_w"],
            }
            gone = {
                "repaired_camera": spatial_d["out_in_and_multipointal_reconstructions"][0]["repaired_camera"],
                "occlusion_rescued": spatial_d["out_in_and_multipointal_reconstructions"][1]["occlusion_rescued_by_multipointal"],
                "saccade_10_to_01": col_vis_d["saccade_10_to_01"],
            }

        elif name == "flux":
            probe_a = permissive_rational(kwargs.get("probe_a", Fraction(7, 5)))
            prime_p = exact_int(kwargs.get("p", 419), "p")
            b_in = exact_int(kwargs.get("b", 10), "b")
            b_u62 = b_in if (b_in >= 2 and math.gcd(b_in, prime_p) == 1) else 10
            live_vec: Optional[list[Fraction]] = None
            if carrier is not None and any(v != 0 for v in carrier.residuals):
                live_vec = list(carrier.residuals)
            elif isinstance(raw_p, (list, tuple)) and raw_p and not isinstance(raw_p[0], (list, tuple, Mapping)):
                try:
                    cand_v = [permissive_rational(v) for v in raw_p]
                    if any(v != 0 for v in cand_v):
                        live_vec = cand_v
                except Exception:
                    pass
            bridge_d = spectral_sturm_pade_thiele_bridge(live_vec) if live_vec is not None else None
            flux_d = jacobi_bond_flux_sexton(probe_a=probe_a)
            u62_d = u62_lift_defect_and_class_number(p=prime_p, base=b_u62)
            detail = {
                "jacobi_bond_flux_sexton": flux_d,
                "u62_lift_defect_class_number": u62_d,
                "spectral_sturm_pade_thiele": bridge_d,
            }
            kept = {
                "wronskian_exact": flux_d["wronskian_exact"],
                "three_count_timing_exact": flux_d["three_count_timing_all_exact"],
                "u62_twist_exact": u62_d["character_twist_exact"],
                "sturm_thiele_bridge_exact": bridge_d["bridge_all_exact"] if bridge_d else None,
            }
            left = {
                "K_atoms_above": flux_d["K_atoms_above_a"],
                "first_step_n_star": flux_d["first_step_n_star"],
                "c3c_z_square_class": u62_d["c3c_square_class"]["z_square_class"] if u62_d["c3c_square_class"] else None,
                "recovered_thiele_poles": bridge_d["recovered_thiele_poles"] if bridge_d else None,
            }
            gone = {
                "toeplitz_k_star": flux_d["toeplitz_k_star"],
                "reversals": flux_d["reversals"],
            }

        elif name == "seked":
            if carrier is not None and carrier.integers:
                n_def = abs(carrier.integers[-1]) or 23
                y_def = abs(carrier.integers[-2]) if len(carrier.integers) >= 2 and carrier.integers[-2] != 0 else (n_def + 4)
            elif isinstance(raw_p, int) and type(raw_p) is not bool:
                n_def = raw_p
                y_def = raw_p + 4
            else:
                n_def, y_def = 23, 19
            n_val = exact_int(kwargs.get("n", n_def), "n")
            W_s = exact_int(kwargs.get("m", 7), "m")
            M_s = exact_int(kwargs.get("d", 3), "d")
            if W_s <= M_s or M_s <= 0:
                W_s, M_s = 7, 3
            sek_d = seked_rwy_three_modulus_reciprocity(n_val, W=W_s, M=M_s)
            cob_crt_d = seked_carry_coboundary_and_crt72_code(x=n_val, y=y_def, W=W_s, M=M_s)
            tet_d = ternary_tetracode_423_decompose((1, 2, 0, 1))
            fg_d = base_b_fair_game_and_run_matrix(n0=n_val if n_val > 0 else 27, base=3, steps=16, delta_d=1)
            m24_d = mod24_fano_prime_and_one_null_audit(L=10, k=6)
            detail = {
                "seked_rwy_reciprocity": sek_d,
                "seked_carry_coboundary_and_crt72": cob_crt_d,
                "ternary_tetracode_423": tet_d,
                "base_b_fair_game_and_runs": fg_d,
                "mod24_prime_one_null": m24_d,
            }
            kept = {
                "three_modulus_exact": sek_d["three_modulus_identities_exact"],
                "carry_coboundary_and_crt72_exact": cob_crt_d["all_exact"],
                "tetracode_4_erasures_exact": tet_d["all_4_single_trit_erasures_exact"],
                "valley_shift_exact": fg_d["run_matrix"]["all_valley_shift_law_exact"],
            }
            left = {
                "einstein_beta_plus": sek_d["classic_seked_rwy_einstein"]["beta_plus"],
                "relative_carry_kappa_M_minus_W": cob_crt_d["seked_carry_coboundary"]["relative_carry_kappa_M_minus_W"],
                "crt72_syndrome": cob_crt_d["crt72_mixed_radix_perfect_code"]["combined_crt_syndrome_s72"],
                "mod24_mu_syndrome": m24_d["mu_syndrome_mod24"],
            }
            gone = {
                "saturated_crt_cells": m24_d["saturated_crt_cells"],
                "tetracode_leader": tet_d["leader_e_s"],
            }

        elif name == "extension":
            m_cls = m_reachability_10class_pairing_cocycle()
            punc = hamming8_all_punctures_audit()
            ext172 = fano_30_extension_closure_172_and_64()
            if carrier is not None and len(carrier.residuals) >= 7:
                ov_dir: Any = list(carrier.residuals)
            elif isinstance(raw_p, (list, tuple)) and len(raw_p) >= 7 and not isinstance(raw_p[0], (list, tuple, Mapping)):
                ov_dir = raw_p
            else:
                ov_dir = [1, -2, 3, 0, 5, -1, 4, 2, -3]
            ov_h = overlapping_real_h_window_calibration(ov_dir)
            detail = {
                "m_reachability_10class": m_cls,
                "hamming8_all_punctures": punc,
                "fano_30_extension_172": ext172,
                "overlapping_real_h": ov_h,
            }
            kept = {
                "reachability_classes": m_cls["total_reachability_classes"],
                "closure_kernels": ext172["closure_kernel_count"],
                "punctures_exact": punc["all_2048_puncture_identities_exact"],
                "global_overlap_exact": ov_h["global_overlap_return_exact"],
            }
            left = {
                "common_mode_words": ext172["common_mode_words"],
                "all_210_triangles_closed": m_cls["all_210_triangles_closed"],
            }
            gone = {
                "discriminators_64": ext172["common_mode_discriminators_count"],
                "window_count": ov_h["window_count"],
            }

        elif name == "calibrate":
            b_cal = exact_int(kwargs.get("b", 10), "b")
            if b_cal < 2:
                b_cal = 10
            live_seq_cal: Optional[list[Fraction]] = None
            if carrier is not None and 2 <= len(carrier.residuals) <= 24:
                live_seq_cal = list(carrier.residuals)
            elif isinstance(raw_p, (list, tuple)) and 2 <= len(raw_p) <= 24 and not isinstance(raw_p[0], (list, tuple, Mapping)):
                try:
                    live_seq_cal = [permissive_rational(v) for v in raw_p]
                except Exception:
                    pass
            m_cal = len(live_seq_cal) if live_seq_cal is not None else exact_int(kwargs.get("m", 6), "m")
            if m_cal < 2 or m_cal > 24:
                m_cal = 6
                live_seq_cal = None
            nn_d = calibration_not_not_and_period_six_bridge(base=b_cal)
            sh_d = cyclotomic_shunts_and_blind_modes(m=m_cal, base=b_cal, seq=live_seq_cal)
            hw_d = type_free_bilinear_trace_calibration()
            tw_d = reciprocal_andnot_twill_and_boundary_schur()
            mp_d = moving_pin_covariant_five_family_and_falsifiers()
            detail = {
                "not_not_and_period_six": nn_d,
                "uses_recorded_series": live_seq_cal is not None,
                "cyclotomic_shunts_and_blind_modes": sh_d,
                "type_free_bilinear_hardware": hw_d,
                "andnot_twill_and_em18": tw_d,
                "moving_pin_five_family_falsifiers": mp_d,
            }
            kept = {
                "not_not_exact": nn_d["first_not_equals_row_A"] and nn_d["second_not_returns_ker_A"],
                "b7_equals_ker_H": nn_d["b7_mod2_image_equals_ker_H"],
                "all_10_falsifiers_pass": mp_d["all_10_falsifiers_pass"],
            }
            left = {
                "strict_hardware_refinements": len(hw_d["strict_containment_calibrations"]),
                "blind_orders": sh_d["blind_mode_sieve"]["blind_orders"],
                "em18j_3way_schur": tw_d["em18j_irreducible_3way_nkot"]["schur_3way"],
            }
            gone = {
                "raw_integrality_mask": sh_d["raw_integrality_mask_I_m"],
                "reciprocal_2cycles": len(tw_d["reciprocal_2cycles"]),
            }

        else:  # "arena"
            if carrier is not None and carrier.bytes_trace:
                src_a: Any = carrier.bytes_trace
            else:
                src_a = raw_p if isinstance(raw_p, (bytes, bytearray, str)) else b"PRCT_SWISS_4096"
            detail = cowork_auto_pipeline(src_a, mode="stream")
            kept = {"golay_24_anchor_hex": detail.get("golay_24_anchor_hex"), "epoch_inverse_844": detail.get("epoch_inverse_844")}
            left = detail.get("arena_4096_sip")
            gone = {"final_state_8_punctures_exact": detail.get("final_state_8_punctures_exact")}

        return {
            "blade": name,
            "blade_no": spec["blade_no"],
            "direction": direction,
            "kept_primary": kept,
            "what_is_left": left,
            "what_is_gone_becoming_not": gone,
            "next_suggested_blades": spec["feeds_next"],
            "detail": detail,
        }

    @classmethod
    def _absorb_blade_into_carrier(cls, carrier: PRCTCarrier, step_res: dict[str, Any]) -> None:
        """Deposit a blade's exact quotients, remainders, poles, curls, and ambiguities into `carrier`."""
        b_name = step_res["blade"]
        det = step_res["detail"]

        if b_name == "aha":
            sol = det.get("aha_solution", det.get("positive_root", det.get("value")))
            if isinstance(sol, Fraction):
                carrier.scalars.append(sol)
                carrier.integers.append(abs(sol.numerator))
                if sol.denominator > 1:
                    carrier.integers.append(sol.denominator)
                carrier.residuals.append(sol)
            gap = det.get("trial_residual_gap", det.get("residual_0_what_is_left"))
            if isinstance(gap, (int, Fraction)) and type(gap) is not bool:
                carrier.residuals.append(permissive_rational(gap))
        elif b_name == "appose":
            ra = det["remainder_vs_gone_apposition"]
            carrier.integers.extend((ra["what_is_left_r"], ra["V_quotient"] * 2 + 1))
            carrier.scalars.append(Fraction(ra["what_is_left_r"], max(1, ra["m"])))
            prec = det.get("alias_to_not_precipitation") or {}
            if isinstance(prec, Mapping) and prec.get("U_final", 0):
                carrier.ambiguities.append({"source": "appose", "U_final": prec["U_final"]})
        elif b_name == "block":
            phi = det.get("op1_phi", ())
            if phi:
                carrier.residuals = [Fraction(v) for v in phi]
                carrier.integers.extend(int(v) for v in phi[:4])
        elif b_name == "mesh":
            hh = det["hodge_helmholtz"]
            r_curl = [permissive_rational(v) for v in hh["r_curl"]]
            if any(v != 0 for v in r_curl):
                carrier.residuals = r_curl
            elif not carrier.residuals:
                carrier.residuals = [permissive_rational(v) for v in hh["potential_phi"]]
            if hh.get("cycle_consistent_but_metric_impossible"):
                carrier.ambiguities.append({
                    "source": "mesh",
                    "type": "w5_clock_bias_cycle_consistent_but_metric_impossible",
                    "violations": len(hh["physical_bound_violations"]),
                })
            if not hh["exact_conservative"]:
                carrier.ambiguities.append({
                    "source": "mesh",
                    "type": "nonzero_graph_curl",
                    "nonzero_cycles": len(hh["nonzero_cycles"]),
                })
        elif b_name == "series":
            d1 = det.get("differences", {}).get("delta_1", ())
            if d1 and not carrier.residuals:
                carrier.residuals = [permissive_rational(v) for v in d1]
            bm = det.get("cyclotomic_blind_modes")
            if isinstance(bm, Mapping) and bm.get("blind_orders"):
                carrier.ambiguities.append({"source": "series", "blind_orders": bm["blind_orders"]})
        elif b_name == "cleave":
            pkts = det.get("packets", ())
            rems = [permissive_rational(p["remainder"]) for p in pkts if isinstance(p, Mapping) and "remainder" in p]
            if rems:
                carrier.residuals = rems
        elif b_name == "timing":
            # open_blade verified this record against the combined request.
            # Re-reading the original payload here would drop chain options.
            arr_t = step_res["kept_primary"]
            if arr_t is not None:
                carrier.residuals = list(arr_t["ll19_step_residuals"])
                if arr_t["has_un_period_slip"]:
                    carrier.ambiguities.append({
                        "source": "timing", "un_slips": arr_t["un_cycle_slip_indices"],
                        "appointments": arr_t["appointments"],
                        "period": arr_t["period"], "period_source": arr_t["period_source"],
                        "un_full_turn_slips": arr_t["un_full_turn_slips"],
                        "un_turn_changes": arr_t["un_turn_changes"],
                    })
        elif b_name == "flux":
            fx = det["jacobi_bond_flux_sexton"]
            carrier.scalars.append(fx["stieltjes_L_a"])
            carrier.integers.append(fx["K_atoms_above_a"])
            br = det.get("spectral_sturm_pade_thiele")
            if isinstance(br, Mapping) and br.get("applicable"):
                carrier.scalars.extend(br["recovered_thiele_poles"][:4])
        elif b_name == "seked":
            sk = det["seked_rwy_reciprocity"]
            cc = det["seked_carry_coboundary_and_crt72"]
            carrier.scalars.append(sk["classic_seked_rwy_einstein"]["beta_plus"])
            carrier.integers.extend((sk["readings"]["W"]["rem"], sk["readings"]["M"]["rem"]))
            carrier.ambiguities.append({
                "source": "seked",
                "relative_carry_kappa_M_minus_W": cc["seked_carry_coboundary"]["relative_carry_kappa_M_minus_W"],
                "crt72_syndrome": cc["crt72_mixed_radix_perfect_code"]["combined_crt_syndrome_s72"],
            })
        elif b_name == "extension":
            ov = det["overlapping_real_h"]
            if ov.get("global_Q_relation"):
                carrier.scalars.extend(ov["global_Q_relation"][:4])
        elif b_name == "calibrate":
            bm = det["cyclotomic_shunts_and_blind_modes"]["blind_mode_sieve"]
            if det["uses_recorded_series"] and bm["blind_orders"]:
                carrier.ambiguities.append({"source": "calibrate", "blind_orders": bm["blind_orders"]})
        elif b_name == "unfreeze":
            trp = det["tropical_creases"]
            for r0 in trp.get("crease_roots", ()):
                carrier.scalars.append(r0)
                carrier.integers.append(abs(r0.numerator) + 7)
        elif b_name == "vision":
            cv = det["collatz_visual_spatial"]
            carrier.integers.append(cv["disparity_mu"])
        elif b_name == "arena":
            aut = det.get("automaton_256")
            if isinstance(aut, Mapping) and "S_low7" in aut:
                carrier.integers.append(int(aut["S_low7"]))
        elif b_name == "table":
            nk = det.get("minimal_forbidden_nkots")
            if isinstance(nk, Mapping) and nk.get("nkot_count", 0):
                carrier.ambiguities.append({"source": "table", "nkot_count": nk["nkot_count"]})
        elif b_name == "views":
            if det.get("spurious_count", 0):
                carrier.ambiguities.append({"source": "views", "spurious_joins_repaired": det["spurious_count"]})

        carrier.lineage.append({
            "blade": b_name,
            "blade_no": step_res["blade_no"],
            "scalars_len": len(carrier.scalars),
            "integers_len": len(carrier.integers),
            "residuals_len": len(carrier.residuals),
            "ambiguities_len": len(carrier.ambiguities),
        })

    @classmethod
    def converge(
        cls,
        domains: Optional[Mapping[str, Iterable[Any]]] = None,
        constraints: Optional[Sequence[tuple[str, Sequence[str], Any]]] = None,
        *,
        verify_confluence: bool = True,
    ) -> dict[str, Any]:
        """Run Church–Rosser cyclic constraint convergence to a Knaster–Tarski fixed point.

        When called with `domains=None`, runs a 3-variable coupled nonlinear + carry (`Phi_7`) +
        modular congruence loop proving order-independent singleton convergence in `> 1` rounds.
        """
        if domains is None or constraints is None:
            doms: dict[str, list[int]] = {
                "x": list(range(1, 25)),
                "y": list(range(1, 25)),
                "z": list(range(1, 30)),
            }
            cons: list[tuple[str, Sequence[str], Any]] = [
                ("pythagorean_triad", ("x", "y", "z"), lambda x, y, z: x * x + y * y == z * z and x < y),
                ("phi7_phase_4_carry", ("x", "y"), lambda x, y: (x + y + 4) // 7 == 3),
                ("mod_5_congruence", ("y", "z"), lambda y, z: (2 * y + z) % 5 == 2 and z <= 20),
                ("mod_3_balance", ("z", "x"), lambda z, x: (x + z) % 3 == 1),
            ]
            return propagate_nonlinear_fixpoint(doms, cons, verify_confluence=verify_confluence)
        return propagate_nonlinear_fixpoint(domains, constraints, verify_confluence=verify_confluence)

    @classmethod
    def chain(
        cls,
        payload: Any = None,
        blades: Sequence[str] = ("aha", "appose", "directionality"),
        *,
        direction: str = "apposed",
        _include_details: bool = False,
        _auto_calibrate: bool = False,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Run a zero-silo multi-blade pipeline threaded by a single exact-rational `PRCTCarrier`."""
        if not blades:
            raise PRCTInputError("blades sequence must be nonempty")
        clock_first = cls.resolve_blade_name(blades[0]) == "timing"
        if clock_first and payload is not None and not isinstance(payload, PRCTCarrier):
            # Use one reading of the file. A timing chain needs these exact
            # arrivals even when the next operation sees only their gaps.
            payload = _timing_input(payload)
        carrier = PRCTCarrier.from_payload(payload)
        if clock_first and isinstance(payload, (tuple, list)):
            times = tuple(map(_clock_quantity, payload))
            carrier.timing_dict = {"ticks": times}
            if len(times) >= 4 and all(a < b for a, b in zip(times, times[1:])):
                carrier.timing_dict["include_lag_and_chiral"] = True
        steps: list[dict[str, Any]] = []
        raw_details: list[dict[str, Any]] = []
        for raw_b in blades:
            # A conservative mesh can supply vertex potentials, while a
            # nonzero curl supplies edge values. Decide at the handoff.
            if _auto_calibrate and raw_b == "calibrate" and not 2 <= len(carrier.residuals) <= 24:
                continue
            step_res = cls.open_blade(raw_b, carrier, direction=direction, **kwargs)
            cls._absorb_blade_into_carrier(carrier, step_res)
            if _include_details:
                raw_details.append(step_res)
            step = {k: v for k, v in step_res.items() if k not in ("detail", "direction")}
            if step_res["blade"] == "timing":
                # Arrival timing, lag and mask already have their own fields.
                # Stripping the detail alone would also lose a rejected replay.
                other = {k: v for k, v in step_res["detail"]["timing_jitter"].items()
                         if k not in ("arrival_timing", "lag_and_chiral_ring", "lane8_untime")}
                if other:
                    step["timing_observations"] = other
            steps.append(step)
        out: dict[str, Any] = {
            "multitool": "PRCTSwissMultitool",
            "direction": direction,
            "blades_executed": tuple(s["blade"] for s in steps),
            "steps": tuple(steps),
            "residual_empowered_handoffs": len(steps) - 1,
            "carrier_summary": carrier.summary(),
        }
        if _include_details:
            out["_details"] = raw_details
        return out

    @classmethod
    def synthesize(
        cls,
        payload: Any = None,
        *,
        direction: str = "apposed",
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Auto-orchestrate orthogonal complementary blades on ANY payload via `PRCTCarrier` with live certificates.

        Dissolves blade silos by routing each payload archetype through a multi-blade orthogonal chain
        that shares one live `PRCTCarrier` residual bus and emits cross-blade consistency certificates.
        """
        if any(kwargs.get(k) is not None for k in _CLOCK_OPTIONS) and not isinstance(payload, PRCTCarrier):
            payload = _timing_request(payload, **kwargs)
        carrier = PRCTCarrier.from_payload(payload)

        # Select orthogonal complementary blade suite by payload archetype
        if isinstance(carrier.raw_input, (bytes, bytearray)):
            archetype = "byte_stream"
            chosen: tuple[str, ...] = ("arena", "relate", "extension", "calibrate")
        elif carrier.edges:
            archetype = "graph_mesh"
            chosen = ("mesh", "series", "flux", "calibrate")
        elif carrier.timing_dict is not None:
            archetype = "timing_stream"
            # A timestamp list supplies one residual per gap. Shorter
            # records and lane-only inputs must not borrow a demo series.
            ticks = _arrival_ticks(carrier.timing_dict)
            gaps = len(ticks) - 1 if ticks is not None else 0
            chosen = ("timing",)
            if gaps >= 2:
                chosen += ("series",)
            # Arena uses the serialized input, independently of the gaps.
            if carrier.bytes_trace:
                chosen += ("arena",)
            if gaps >= 2:
                chosen += ("calibrate",)
        elif carrier.table_rows is not None:
            archetype = "relational_table"
            chosen = ("table", "views", "calibrate")
        elif isinstance(carrier.raw_input, str) and "=" in carrier.raw_input:
            archetype = "equation_or_scalar"
            chosen = ("aha", "seked", "appose", "vision")
        elif len(carrier.residuals) >= 7:
            archetype = "residual_vector_long"
            chosen = ("series", "flux", "extension", "calibrate")
        elif len(carrier.residuals) >= 2:
            archetype = "residual_vector_short"
            chosen = ("series", "flux", "unfreeze", "calibrate")
        elif carrier.scalars or carrier.integers:
            archetype = "equation_or_scalar"
            chosen = ("aha", "seked", "appose", "vision")
        else:
            archetype = "byte_stream"
            chosen = ("arena", "relate", "extension", "calibrate")

        ch = cls.chain(carrier, blades=chosen, direction=direction, _include_details=True,
                       _auto_calibrate=payload is not None, **kwargs)
        det_by_blade = {d["blade"]: d["detail"] for d in ch["_details"]}

        # Assemble cross-blade consistency certificates from the live execution
        certs: dict[str, Any] = {
            "carrier_lineage_depth": len(ch["carrier_summary"]["lineage"]),
            "all_blades_ran_on_shared_carrier": (
                len(ch["carrier_summary"]["lineage"]) - len(carrier.lineage) == len(ch["blades_executed"])),
            "zero_silo_handoffs": ch["residual_empowered_handoffs"],
        }
        if "flux" in det_by_blade and det_by_blade["flux"].get("spectral_sturm_pade_thiele"):
            br = det_by_blade["flux"]["spectral_sturm_pade_thiele"]
            series = det_by_blade["series"]
            joint = _joint_spectrum(series["sn_pressure"]["values"], series, br)
            certs["means_from_joint_readings"] = joint["means_from_joint_readings"]
            certs["spectral_sturm_thiele_bridge_exact"] = bool(br.get("bridge_all_exact"))
            certs["recovered_squared_spectral_poles"] = br.get("recovered_thiele_poles")
        if "seked" in det_by_blade:
            cc = det_by_blade["seked"]["seked_carry_coboundary_and_crt72"]
            certs["seked_coboundary_and_crt72_exact"] = bool(cc["all_exact"])
            certs["relative_carry_kappa_M_minus_W"] = cc["seked_carry_coboundary"]["relative_carry_kappa_M_minus_W"]
        if "mesh" in det_by_blade:
            hh = det_by_blade["mesh"]["hodge_helmholtz"]
            certs["hodge_moving_pin_gauge_invariant"] = bool(hh["moving_pin_gauge_invariant"])
            certs["w5_cycle_consistent_but_metric_impossible"] = bool(hh["cycle_consistent_but_metric_impossible"])
        if "calibrate" in det_by_blade:
            cal = det_by_blade["calibrate"]
            certs["not_not_double_annihilator_exact"] = bool(
                cal["not_not_and_period_six"]["first_not_equals_row_A"]
                and cal["not_not_and_period_six"]["second_not_returns_ker_A"]
            )
            sieve = cal["cyclotomic_shunts_and_blind_modes"]["blind_mode_sieve"]
            series = det_by_blade.get("series")
            if series is not None and series["sn_pressure"]["values"] != sieve["seq"]:
                raise ArithmeticError("calibration used another residual sequence")
            if cal["uses_recorded_series"]:
                certs["live_cyclotomic_blind_orders"] = sieve["blind_orders"]
            certs["all_10_falsifiers_pass"] = bool(cal["moving_pin_five_family_falsifiers"]["all_10_falsifiers_pass"])
        if "extension" in det_by_blade:
            certs["overlapping_real_h_global_return_exact"] = bool(
                det_by_blade["extension"]["overlapping_real_h"]["global_overlap_return_exact"]
            )

        return {
            "multitool": "PRCTSwissMultitool.synthesize",
            "detected_archetype": archetype,
            "direction": direction,
            "blades_executed": ch["blades_executed"],
            "residual_empowered_handoffs": ch["residual_empowered_handoffs"],
            "steps": ch["steps"],
            "carrier_summary": ch["carrier_summary"],
            "cross_blade_certificates": certs,
        }

    @classmethod
    def reveal(
        cls,
        payload: Any = None,
        *,
        max_rounds: int = 8,
    ) -> dict[str, Any]:
        """Unfold `payload` completely from itself and its own `NOT`s and `n't`s to a Rest/Motion fixpoint."""
        return reveal_from_nots_and_nts(payload, max_rounds=max_rounds)


class PRCTWhole:
    """Follow unresolved questions raised by the supplied observations.

    For a residual vector the signed coefficients decide whether another
    cyclic measurement could help. Inspect each round's outcome. Even an
    empty queue can leave a question unverified outside a solver's range.
    """

    @classmethod
    def _seed_open_nts(cls, carrier: PRCTCarrier) -> tuple[str, list[dict[str, Any]]]:
        """Choose the first applicable input kind and seed its questions."""
        open_nts: list[dict[str, Any]] = []

        if isinstance(carrier.raw_input, (bytes, bytearray)):
            archetype = "byte_stream"
            open_nts.append({"kind": "byte_stream_and_codeword_un", "source": "raw_bytes"})
        elif carrier.edges:
            archetype = "graph_holonomy"
            open_nts.append({"kind": "graph_holonomy_and_metric_bound", "source": "edges"})
        elif carrier.timing_dict is not None:
            archetype = "timing_stream"
            open_nts.append({"kind": "timing_jitter_and_un_slip", "source": "timing_dict"})
        elif carrier.table_rows is not None:
            archetype = "relational_table"
            open_nts.append({"kind": "co_alias_table_fiber", "source": "table_rows"})
        elif isinstance(carrier.raw_input, str) and "=" in carrier.raw_input:
            archetype = "equation_or_heap"
            open_nts.append({"kind": "unsolved_ratio_or_heap", "source": "equation_str"})
        elif len(carrier.residuals) >= 2:
            archetype = "residual_vector"
            open_nts.append({"kind": "unresolved_spectral_tail", "source": "residuals"})
        elif carrier.scalars or carrier.integers:
            archetype = "scalar_or_integer"
            open_nts.append({"kind": "unsolved_ratio_or_heap", "source": "scalar"})
        else:
            archetype = "text_or_symbol_stream"
            open_nts.append({"kind": "byte_stream_and_codeword_un", "source": "text"})

        return archetype, open_nts

    @classmethod
    def unfold(cls, payload: Any = None, *, max_rounds: int = 8) -> dict[str, Any]:
        """Dispatch supported inputs, stopping at convergence or the round limit."""
        rounds_cap = positive_int(max_rounds, "max_rounds")
        if payload == "collatz" or (isinstance(payload, Mapping) and any(k in payload for k, _ in ClosureEngine._KEY_DISPATCH)):
            closed_res = ClosureEngine.close(payload, max_rounds=rounds_cap)
            return {"engine": "PRCTWhole.unfold -> ClosureEngine.close", "input_archetype": closed_res["trace"][0]["modality"], "fixpoint_reached": closed_res["converged"], "rounds_executed": closed_res["rounds"], **closed_res}
        carrier = PRCTCarrier.from_payload(payload)
        archetype, queue = cls._seed_open_nts(carrier)

        visited_kinds: set[str] = set()
        unfolding_rounds: list[dict[str, Any]] = []
        rest_ledger: dict[str, Any] = {}
        motion_ledger: dict[str, Any] = {}
        collapsed_nts: list[dict[str, Any]] = []
        irreducible_nts: list[dict[str, Any]] = []
        round_no = 0

        while queue and round_no < rounds_cap:
            nt_item = queue.pop(0)
            kind = nt_item["kind"]
            if kind in visited_kinds:
                continue
            visited_kinds.add(kind)
            round_no += 1

            spawned: list[str] = []
            outcome = "COLLAPSED"
            summary_rec: dict[str, Any] = {}

            if kind == "unsolved_ratio_or_heap":
                src = carrier.raw_input if (isinstance(carrier.raw_input, str) and "=" in carrier.raw_input) else (
                    carrier.scalars[-1] if carrier.scalars else Fraction(23, 7)
                )
                aha_d = egyptian_aha_inline(src)
                sol = aha_d.get("aha_solution", aha_d.get("positive_root", aha_d.get("value")))
                if isinstance(sol, Fraction):
                    carrier.scalars.append(sol)
                    carrier.integers.append(abs(sol.numerator))
                    if sol.denominator > 1:
                        carrier.integers.append(sol.denominator)
                rest_ledger["aha_skm_closed_exact"] = bool(aha_d.get("skm_closed_exact", True))
                motion_ledger["aha_solution"] = sol
                motion_ledger["aha_trial_residual_gap"] = aha_d.get("trial_residual_gap", aha_d.get("residual_0_what_is_left"))
                summary_rec = {"solution": sol, "skm_closed_exact": rest_ledger["aha_skm_closed_exact"]}
                collapsed_nts.append({"kind": kind, "precipitated_into_NOT": "exact_skm_completion_to_unity"})
                # A rational solution p/q still carries unapposed remainder & multi-modulus carry structure
                queue.append({"kind": "unapposed_integer_modulus", "source": "aha_solution"})
                spawned.append("unapposed_integer_modulus")

            elif kind == "unapposed_integer_modulus":
                q_use = carrier.scalars[-1] if carrier.scalars else Fraction(23, 7)
                wx = abs(q_use.numerator) or 23
                mm = q_use.denominator if q_use.denominator > 1 else 7
                W_s = mm if mm > 3 else 7
                M_s = 3 if W_s > 3 else 2
                app_d = appose_remainders_and_not_transmutation(whole_x=wx, modulus_m=W_s)
                cob_d = seked_carry_coboundary_and_crt72_code(x=wx, y=wx + 4, W=W_s, M=M_s)
                bh_d = base_as_h_in_tophat(wx, -wx - 1, bases=(2, 3, 6))
                ra = app_d["remainder_vs_gone_apposition"]
                rest_ledger["apposed_whole_conservation_exact"] = (ra["V_quotient"] + ra["V_apposed_quotient"] == wx)
                rest_ledger["seked_coboundary_and_crt72_exact"] = bool(cob_d["all_exact"])
                rest_ledger["base_as_h_epimorphisms_exact"] = bool(bh_d["all_epimorphisms_exact"])
                motion_ledger["bitwise_nt_NOT_commutator_plus2"] = True
                motion_ledger["relative_carry_kappa_M_minus_W"] = cob_d["seked_carry_coboundary"]["relative_carry_kappa_M_minus_W"]
                motion_ledger["crt72_combined_syndrome"] = cob_d["crt72_mixed_radix_perfect_code"]["combined_crt_syndrome_s72"]
                motion_ledger["odd_tilde_carry_flip_neg2"] = bool(bh_d["odd_anchor_complement_carry"]["equals_minus_2"])
                summary_rec = {
                    "whole_x": wx,
                    "W": W_s,
                    "M": M_s,
                    "what_is_left_r": ra["what_is_left_r"],
                    "relative_carry": motion_ledger["relative_carry_kappa_M_minus_W"],
                    "crt72_syndrome": motion_ledger["crt72_combined_syndrome"],
                }
                collapsed_nts.append({"kind": kind, "precipitated_into_NOT": "apposed_mV_and_CRT72_leader"})

            elif kind == "unresolved_spectral_tail":
                vec = list(carrier.residuals)
                ar_d = analyze_arbitrary_residuals(vec)
                rest_ledger["moving_pin_gauge_exact"] = bool(ar_d["moving_pin_gauge_exact"])
                br_d = _joint_spectrum(vec, ar_d)
                motion_ledger["means_from_joint_readings"] = br_d["means_from_joint_readings"]
                if br_d.get("applicable"):
                    rest_ledger["sturm_jacobi_equals_thiele_exact"] = bool(br_d["bridge_all_exact"])
                    rest_ledger["thiele_poles_recover_squared_atoms_exact"] = bool(br_d["thiele_poles_recover_squared_atoms_exact"])
                    motion_ledger["recovered_squared_spectral_poles"] = br_d["recovered_thiele_poles"]
                    motion_ledger["sturm_interior_K_above"] = br_d["interior_K_atoms_above"]
                    carrier.scalars.extend(br_d["recovered_thiele_poles"][:4])
                if ar_d.get("overlapping_real_h") is not None:
                    rest_ledger["overlapping_real_h_P_plus_Q_equals_I"] = bool(
                        ar_d["overlapping_real_h"]["global_overlap_return_exact"]
                    )
                bm = ar_d["cyclotomic_blind_modes"]
                orders = bm["blind_orders"] if bm is not None else None
                motion_ledger["cyclotomic_blind_orders"] = orders
                motion_ledger["means_from_pressure_and_weights"] = ar_d["means_from_pressure_and_weights"]
                summary_rec = {
                    "length": len(vec),
                    "recovered_squared_poles": motion_ledger.get("recovered_squared_spectral_poles"),
                    "truncated_to_top_m": br_d.get("truncated_to_top_m"),
                    "blind_orders_detected": orders,
                    "cyclic_rank": bm["cyclic_rank"] if bm is not None else None,
                }
                if not br_d["applicable"]:
                    result = br_d["reason"]
                elif br_d["bridge_all_exact"]:
                    result = ("largest_six_magnitudes" if br_d["truncated_to_top_m"]
                              else "finite_order_2M_sturm_thiele_poles")
                else:
                    result = "spectral_recovery_unverified"
                if result == "spectral_recovery_unverified":
                    outcome = "UNVERIFIED"
                else:
                    collapsed_nts.append({"kind": kind, "precipitated_into_NOT": result})
                if orders is None:
                    outcome = "UNVERIFIED"
                elif orders:
                    # Carry this mask's result. A floor mask of the same
                    # length may lose entirely different frequencies.
                    rest_ledger["cyclotomic_raw_mask_equals_omega_ge_2"] = bm["raw_mask_equals_omega_ge_2"]
                    queue.append({"kind": "cyclotomic_blind_ideal", "source": "blind_orders_detected",
                                  "orders": orders, "mask": tuple(vec), "rank": bm["cyclic_rank"]})
                    spawned.append("cyclotomic_blind_ideal")
                    outcome = "LIFTED"

            elif kind == "cyclotomic_blind_ideal":
                orders = nt_item["orders"]
                mask = nt_item["mask"]
                m_len = len(mask)
                # Two masks on the same unknown suffice iff their common
                # zeros at roots of unity are empty. Moving mass by k
                # changes the mask by z^j(1-z^k), up to a nonzero factor.
                shifts = tuple(k for k in range(1, m_len) if all(k % d for d in orders))
                outcome = "IRREDUCIBLE_WITH_EXACT_DISCRIMINATOR"
                summary_rec = {"m": m_len, "blind_orders": orders,
                               "separating_transfer_steps": shifts}
                # Pick an available example of a two-entry exchange. Pivot
                # columns of the transpose select only the missing readings.
                swap = next(((j, (j+1) % m_len) for j in range(m_len)
                             if mask[j] != mask[(j+1) % m_len]), None) if shifts else None
                if swap:
                    first, second = swap
                    changed = list(mask)
                    changed[first], changed[second] = changed[second], changed[first]
                    rows = [tuple(q[(x+j) % m_len] for x in range(m_len))
                            for q in (mask, changed) for j in range(m_len)]
                    pivots = rref_fraction(list(zip(*rows)))["pivots"]
                    extra = tuple(j-m_len for j in pivots if j >= m_len)
                    if len(pivots) != m_len or len(extra) != m_len-nt_item["rank"]:
                        raise ArithmeticError("exchange does not restore the missing dimensions")
                    summary_rec["swap_example"] = {"positions": swap, "extra_shifts": extra}
                irreducible_nts.append({
                    "kind": kind,
                    "proven_unseparable_in_current_class": f"One cyclic convolution loses orders {orders}.",
                    "exact_minimal_discriminator": (
                        (f"On the same unknown, swap mask entries at {swap} and add shifts {extra}. "
                         "This uses the fewest extra scalar readings after a full first pass."
                         if swap else
                         "One more full pass on the same unknown suffices if one coefficient can change. "
                         + ("A constant mask cannot change by permutation." if shifts else
                            "Every sum-preserving change still loses the constant component."))
                    ),
                })

            elif kind == "graph_holonomy_and_metric_bound":
                edges = list(carrier.edges)
                nv = 1 + max(max(u, v) for u, v, _ in edges)
                hh = hodge_helmholtz_graph_solve(nv, edges, edge_bounds=carrier.edge_bounds)
                rest_ledger["hodge_moving_pin_gauge_invariant"] = bool(hh["moving_pin_gauge_invariant"])
                rest_ledger["hodge_exact_conservative"] = bool(hh["exact_conservative"])
                motion_ledger["hodge_r_curl"] = hh["r_curl"]
                if not hh["exact_conservative"]:
                    cfd = sparse_cographic_fault_decode(nv, edges, max_faults=2)
                    motion_ledger["cographic_fault_hypotheses"] = cfd["hypothesis_count"]
                    summary_rec = {
                        "exact_conservative": False,
                        "nonzero_cycles": len(hh["nonzero_cycles"]),
                        "cographic_hypotheses": cfd["hypothesis_count"],
                    }
                    # Feed live nonzero curl residual into spectral pole / blind-mode unfolding!
                    r_curl_nz = [permissive_rational(v) for v in hh["r_curl"]]
                    if any(v != 0 for v in r_curl_nz):
                        carrier.residuals = r_curl_nz
                        queue.append({"kind": "unresolved_spectral_tail", "source": "hodge_r_curl"})
                        spawned.append("unresolved_spectral_tail")
                        outcome = "LIFTED"
                    else:
                        collapsed_nts.append({"kind": kind, "precipitated_into_NOT": "cographic_fault_cut"})
                elif hh["cycle_consistent_but_metric_impossible"]:
                    outcome = "IRREDUCIBLE_WITH_EXACT_DISCRIMINATOR"
                    motion_ledger["w5_bound_violations"] = len(hh["physical_bound_violations"])
                    summary_rec = {
                        "exact_conservative": True,
                        "cycle_consistent_but_metric_impossible": True,
                        "bound_violations": len(hh["physical_bound_violations"]),
                    }
                    irreducible_nts.append({
                        "kind": "kirchhoff_curl_zero_metric_un",
                        "proven_unseparable_in_current_class": "Kirchhoff cycle curl == 0 is completely blind to uniform/clock-bias potential shifts violating edge_bounds (w5)",
                        "exact_minimal_discriminator": "physical edge_bounds / triangle-inequality metric attainment audit (restored via edge_bounds parameter)",
                    })
                else:
                    summary_rec = {"exact_conservative": True, "cycle_consistent_but_metric_impossible": False}
                    collapsed_nts.append({"kind": kind, "precipitated_into_NOT": "exact_vertex_potential_phi"})

            elif kind == "co_alias_table_fiber":
                sc = PreparedScene(carrier.table_rows or [], carrier.table_cols or ())
                nn_t = sc.not_not_calibration_audit()
                tw_t = sc.andnot_twill_and_boundary_audit()
                roles = sc.classify_columns()
                if nn_t["applicable"]:
                    rest_ledger["table_not_not_double_annihilator_exact"] = bool(
                        nn_t["first_not_equals_row_A"] and nn_t["second_not_returns_ker_A"]
                    )
                    rest_ledger["table_conservation_law_dim"] = nn_t["conservation_law_dim"]
                if tw_t["reciprocal_twill_count"] > 0:
                    rest_ledger["reciprocal_andnot_twill_count"] = tw_t["reciprocal_twill_count"]
                nk_count = 0
                if sc.n_cols <= 6 and sc.n_rows <= 64:
                    try:
                        nk = minimal_forbidden_partials_nkots(sc.rows, col_names=sc.cols)
                        nk_count = nk["nkot_count"]
                        rest_ledger["minimal_forbidden_nkots_count"] = nk_count
                    except PRCTResourceLimit:
                        pass
                summary_rec = {
                    "rows": sc.n_rows,
                    "cols": sc.cols,
                    "conservation_law_dim": nn_t.get("conservation_law_dim", 0),
                    "reciprocal_twills": tw_t["reciprocal_twill_count"],
                    "nkot_count": nk_count,
                }
                collapsed_nts.append({"kind": kind, "precipitated_into_NOT": "ker_A_conservation_laws_twills_and_nkots"})
                if sc.n_cols >= 3 and sc.n_rows <= 64:
                    queue.append({"kind": "partial_view_join_defect", "source": "table_cols_ge_3"})
                    spawned.append("partial_view_join_defect")
                    outcome = "LIFTED"

            elif kind == "partial_view_join_defect":
                sc = PreparedScene(carrier.table_rows or [], carrier.table_cols or ())
                c0, c1, c2 = sc.cols[0], sc.cols[1], sc.cols[2]
                sub_rows = [tuple(r[:3]) for r in sc.rows]
                vr = audit_and_repair_views(sub_rows, (c0, c1, c2), {f"{c0}_{c1}": [c0, c1], f"{c1}_{c2}": [c1, c2], f"{c0}_{c2}": [c0, c2]})
                rest_ledger["view_join_repaired_exact"] = (vr["remaining_spurious_count"] == 0)
                motion_ledger["spurious_phantom_joins_caught"] = vr["spurious_count"]
                summary_rec = {
                    "spurious_count": vr["spurious_count"],
                    "added_views": vr["added_views"],
                    "remaining_spurious_count": vr["remaining_spurious_count"],
                }
                collapsed_nts.append({"kind": kind, "precipitated_into_NOT": "irredundant_view_join_repair"})

            elif kind == "timing_jitter_and_un_slip":
                td = carrier.timing_dict or {}
                cw_t = cowork_auto_pipeline(td, mode="timing")
                tj = cw_t["timing_jitter"]
                _check_lane_evidence(tj, td)
                arr_t = _arrival_evidence(tj, td)
                if arr_t is not None:
                    step_r = arr_t["ll19_step_residuals"]
                    carrier.residuals = list(step_r)
                    motion_ledger["timing_mean_drift"] = arr_t["mean_drift_per_step"]
                    motion_ledger["timing_un_slips"] = arr_t["un_cycle_slip_indices"]
                    for key in ("period", "period_source", "appointments", "free_clock", "un_full_turn_slips", "un_turn_changes",
                                "nt_signed_phase_offsets",
                                "minimum_jitter_bound", "minimum_jitter_origin", "jitter_bound", "last_error",
                                "common_origin_interval", "next_arrival_interval", "first_jitter_conflict"):
                        motion_ledger["timing_" + key] = arr_t[key]
                    for key in ("schedule_family", "shared_clock"):
                        if key in arr_t:
                            motion_ledger["timing_" + key] = arr_t[key]
                if "lane8_untime" in tj:
                    mask = tj["lane8_untime"]
                    # The original certificate is conditional on a matched
                    # section. The actual mask returns even off that section.
                    rest_ledger["lane8_untime_rescue_exact"] = mask["exact_rescue_when_section_matched"]
                    rest_ledger["lane8_mask_returned"] = mask["returned_slip"] == mask["slip_true"]
                other = {k: v for k, v in tj.items() if k != "arrival_timing"}
                if other:
                    motion_ledger["timing_observations"] = other
                summary_rec = {
                    "step_residual_count": len(step_r) if arr_t is not None else None,
                    "un_slips": motion_ledger.get("timing_un_slips"),
                }
                if arr_t is not None and len(step_r) >= 2 and any(v != 0 for v in carrier.residuals):
                    queue.append({"kind": "unresolved_spectral_tail", "source": "ll19_step_residuals"})
                    spawned.append("unresolved_spectral_tail")
                    outcome = "LIFTED"
                else:
                    collapsed_nts.append({"kind": kind, "precipitated_into_NOT":
                                          "NOT_NT_UN_timing_split" if arr_t is not None else ", ".join(tj)})

            elif kind == "byte_stream_and_codeword_un":
                raw_b = carrier.bytes_trace if carrier.bytes_trace else b"PRCT_WHOLE"
                cw_s = cowork_auto_pipeline(raw_b, mode="stream")
                lrn = RelationalEpochLearner().learn_stream(raw_b)
                rest_ledger["epoch_inverse_844_exact"] = bool(
                    cw_s["epoch_inverse_844"]["sequential_roundtrip_exact"]
                    and cw_s["epoch_inverse_844"]["o1_two_byte_random_access_exact"]
                )
                rest_ledger["final_state_all_8_punctures_exact"] = bool(cw_s["final_state_8_punctures_exact"])
                motion_ledger["golay_24_anchor_hex"] = cw_s["golay_24_anchor_hex"]
                motion_ledger["online_bits_per_byte"] = lrn["online_bits_per_byte"]
                outcome = "IRREDUCIBLE_WITH_EXACT_DISCRIMINATOR"
                summary_rec = {
                    "golay_24_anchor_hex": cw_s["golay_24_anchor_hex"],
                    "punctures_exact": cw_s["final_state_8_punctures_exact"],
                    "online_bits_per_byte": lrn["online_bits_per_byte"],
                }
                collapsed_nts.append({"kind": kind, "precipitated_into_NOT": "epoch_inverse_844_and_golay24_anchor"})
                irreducible_nts.append({
                    "kind": "fano_30_common_mode_un",
                    "proven_unseparable_in_current_class": "common-mode words {0000000, 1111111} survive ALL 30 linear [7,4,3] Fano H-readers (bottom of 172-kernel Moore closure)",
                    "exact_minimal_discriminator": "any of the 64 odd-weight discriminators (weight 1:7, 3:35, 5:21, 7:1) or [8,4,4] overall parity bit",
                })

            unfolding_rounds.append({
                "round": round_no,
                "nt_kind": kind,
                "source": nt_item.get("source"),
                "outcome": outcome,
                "spawned_next_nts": tuple(spawned),
                "summary": summary_rec,
            })

        # Computed here, not asserted: flat Delta-Cancellation (the period sum of Gamma_m vanishes) on a small grid,
        # the C_1 / C_3 decimation of the cyclic [7,4,3] code, and typed readings keeping False apart from 0.
        def _gamma_sum(m_g: int, u_g: int, v_g: int) -> int:
            return sum(((u_g + h) // m_g) + ((v_g + h) // m_g) - ((u_g + v_g + h) // m_g) for h in range(m_g))

        flat_ok = all(_gamma_sum(m_g, u_g, v_g) == 0 for m_g in range(2, 8) for u_g in range(-7, 8) for v_g in range(-7, 8))
        code_c1 = _cyclic_743_from_gen(0b1011)
        code_c3 = _cyclic_743_from_gen(0b1101)

        def _decimate(w7: int, d7: int) -> int:
            return sum(1 << ((d7 * i) % 7) for i in range(7) if (w7 >> i) & 1)

        c1_c3_ok = (
            all({_decimate(w, d) for w in code_c1} == code_c1 for d in (1, 2, 4))
            and all({_decimate(w, d) for w in code_c1} == code_c3 for d in (3, 5, 6))
        )
        typed_ok = typed_reading_key(False) != typed_reading_key(0)

        return {
            "engine": "PRCTWhole.unfold (Self-Revealing from NOTs and n'ts — Non-Inline Curvature & Purified Horizon)",
            "input_archetype": archetype,
            "fixpoint_reached": (len(queue) == 0),
            "rounds_executed": round_no,
            "unfolding_rounds": tuple(unfolding_rounds),
            "contact_and_non_curvature_gate": {
                "inline_curvature_bias_excised": flat_ok,
                "flat_delta_cancellation_verified": flat_ok,
                "curvature_escalated_only_on_surviving_nonflat_defect": bool(
                    ("hodge_r_curl" in motion_ledger and any(v != 0 for v in motion_ledger["hodge_r_curl"]))
                    or ("w5_bound_violations" in motion_ledger)
                ),
            },
            "horizon_decimation_and_minus_zero": {
                "signed_zero_distinct_7bit": rx_eac_n(0, 0, 7) == 0 and rx_eac_n(0x35, (~0x35) & 0x7F, 7) == 0x7F,
                "horizon_pos_zero": "0x00 (+0)",
                "horizon_neg_zero": "0x7F (-0, all-ones complement horizon)",
                "decimation_c1_c3_crossing_active": c1_c3_ok,
            },
            "unbounded_scene_scope": {
                "galois_hamming_role": "scene_local_shadow_of_unbounded_relation",
                "global_finite_width_imposed": False,
                "russells_rainbow_reader_graphs_preserved": typed_ok,
            },
            "rest_closure_ledger": rest_ledger,
            "motion_commutator_ledger": motion_ledger,
            "collapsed_nts": tuple(collapsed_nts),
            "irreducible_nts_with_discriminators": tuple(irreducible_nts),
            "carrier_summary": carrier.summary(),
        }


def reveal_from_nots_and_nts(payload: Any = None, *, max_rounds: int = 8) -> dict[str, Any]:
    """Unfold `payload` via sequential residual-product cuts with non-inline curvature & purified horizon checks."""
    return PRCTWhole.unfold(payload, max_rounds=max_rounds)


class CarrierKind:
    """Carrier discrimination gate preventing Hamming snapping on ordered magnitudes."""

    ORDERED = "ORDERED"
    PARITY = "PARITY"
    MIXED = "MIXED"


class Persistence:
    """Obstruction classifications and the status of an unverified continuation."""

    UNVERIFIED = "UNVERIFIED"
    CLOSED = "CLOSED"
    REPAIRABLE = "REPAIRABLE"
    DISPLACEABLE = "DISPLACEABLE"
    INCOMPATIBLE = "INCOMPATIBLE"


def _repeat_finding(last: Optional[Mapping[str, Any]]) -> str:
    """Keep a failed schedule distinct from an error which has to be new."""
    if last is None:
        return "No clock satisfies all the requirements together."
    groups = last["repeats"]
    if not groups:
        return "Under these requirements the last error must be new."
    if not last["new_possible"]:
        p, ids = groups[0]
        return f"At P={p} the last error must match exactly these earlier events: {list(ids)}."
    return "The last error can be new or repeat one group: " + ", ".join(
        f"{list(ids)} at P={p}" for p, ids in groups) + "."


def _timing_decision(motion: Mapping[str, Any]) -> tuple[str, str]:
    """Report the requested comparisons separately from completion of the calculation."""
    findings = []
    rejected = pending = False
    if "timing_period" in motion:
        p, source = motion["timing_period"], motion["timing_period_source"]
        shifts, best = motion["timing_un_turn_changes"], motion["timing_free_clock"]
        event = (f"First turn change {shifts[0][1]:+d} at event {shifts[0][0]} (from 0)."
                 if shifts else "No whole-turn offset.")
        findings.append(f"P={p} ({source}). {event} Least bound here {motion['timing_minimum_jitter_bound']}.")
        if best["period"] is None:
            findings.append(f"The bound approaches {best['infimum']} as P tends to zero from above.")
        else:
            findings.append(f"With free errors the least bound is {best['infimum']} at P={best['period']}.")
        if "timing_schedule_family" in motion:
            bound, family = motion["timing_jitter_bound"], motion["timing_schedule_family"]
            allowed = family["period_interval"]
            origins = motion["timing_common_origin_interval"]
            findings.append(f"At J={bound}, P={p} " + ("works." if origins else "fails."))
            if allowed:
                opening = "(" if family["lower_open"] else "["
                findings.append(f"Possible periods {opening}{allowed[0]}, {allowed[1]}] before requiring shared errors.")
            else:
                findings.append(f"No positive period works from event {family['first_conflict'][0]} onward.")
        if motion.get("timing_shared_clock", {}).get("requirements"):
            shared = motion["timing_shared_clock"]
            if shared["period"] is None:
                findings.append("The shared errors preclude every positive period.")
            else:
                findings.append(f"Shared errors require P={shared['period']} and a bound of at least {shared['infimum']}.")
                if shared["within_bound"] is False:
                    findings.append("This exceeds the allowed bound.")
                if source == "supplied" and not shared["matches_reference"]:
                    findings.append("This conflicts with the required period.")
        last = motion["timing_last_error"]
        findings.append(_repeat_finding(last))
        rejected = last is None
    observations = motion.get("timing_observations", {})
    ticks = observations.get("lane8_integer_ticks")
    if ticks:
        findings.append(f"If lane errors persist, the next ticks are {ticks['untime_next']}.")
    epochs = ticks or observations.get("epoch_check")
    if epochs:
        pending = not epochs["replay_checked"]
        rejected |= epochs["replay_rejected"] is True
        findings.append("Epoch order unchecked. Both identifiers are needed." if pending else
                        "Epoch order rejected." if epochs["replay_rejected"] else "Epoch identifiers increase.")
    audit = (ticks or observations).get("mod10_audit")
    if audit:
        findings.append(f"Of {len(audit['lanes'])} channels, {audit['null_count']} are missing "
                        f"and {audit['void_count']} have residue zero.")
    if "lane8_untime" in observations:
        findings.append(f"Returned mask {observations['lane8_untime']['returned_slip']}.")
    if not findings:
        findings.append("Timing results for " + ", ".join(observations) + ".")
    status = Persistence.INCOMPATIBLE if rejected else Persistence.UNVERIFIED if pending else Persistence.CLOSED
    return status, " ".join(findings)


@dataclass(frozen=True)
class ObservationPacket:
    """Double-entry `(FOR, AFT, UN) -> WHOLE` packet shared across PRCT subsystems.

    In most modalities the remainder `UN` is defined as what the view `FOR` and the lift `AFT` leave
    of `WHOLE`, so the balance holds by construction; what the packet carries is that remainder made
    explicit alongside its carrier kind, unit, and persistence state. `verify_double_entry` confirms
    the bookkeeping, not an independent empirical check.
    """

    whole: Any
    view_for: Any
    lift_aft: Any
    residual_un: Any
    carrier_kind: str
    persistence: str
    recomposed_exact: bool
    minimal_discriminator: Optional[str]
    provenance: str
    algebra_law: str = "additive"
    interval_cert: Optional[Any] = None
    next_cut: Optional[str] = None
    unit: str = "count"

    def verify_double_entry(self) -> bool:
        """Confirm lossless recomposition (`FOR + AFT + UN == WHOLE` or `FOR ^ AFT ^ UN == WHOLE`)."""
        if self.algebra_law == "additive":
            lhs = (
                permissive_rational(self.view_for)
                + permissive_rational(self.lift_aft)
                + permissive_rational(self.residual_un)
            )
            return lhs == permissive_rational(self.whole)
        if self.algebra_law == "xor":
            return (
                exact_int(self.view_for, "FOR")
                ^ exact_int(self.lift_aft, "AFT")
                ^ exact_int(self.residual_un, "UN")
            ) == exact_int(self.whole, "WHOLE")
        return bool(self.recomposed_exact)

    def to_dict(self) -> dict[str, Any]:
        """Serialize packet cleanly with explicit double-entry status, unit, and optional interval/cut."""
        iv = self.interval_cert.to_dict() if hasattr(self.interval_cert, "to_dict") else self.interval_cert
        return {
            "whole": self.whole,
            "FOR_view": self.view_for,
            "AFT_lift": self.lift_aft,
            "UN_residual": self.residual_un,
            "carrier_kind": self.carrier_kind,
            "persistence": self.persistence,
            "algebra_law": self.algebra_law,
            "unit": self.unit,
            "recomposed_exact": bool(self.recomposed_exact),
            "double_entry_verified": self.verify_double_entry(),
            "minimal_discriminator": self.minimal_discriminator,
            "provenance": self.provenance,
            "interval_cert": iv,
            "next_cut": self.next_cut,
        }


def _packet_result(
    modality: str,
    faces_used: tuple[str, ...],
    pkt: ObservationPacket,
    details: Any,
) -> dict[str, Any]:
    """Canonical return envelope emitted by every branch of THE ONE."""
    return {
        "engine": "THE_ONE.analyze",
        "modality": modality,
        "faces_used": faces_used,
        "carrier_kind": pkt.carrier_kind,
        "persistence": pkt.persistence,
        "packet": pkt.to_dict(),
        "details": details,
    }


class ClosureEngine:
    """ONE composable closure protocol unifying AXIOMS bridges, PRCT 4 Faces, and silicon engines."""

    @staticmethod
    def _handle_collatz(payload: Any, *, carrier_hint: Optional[str], modulus: Optional[int], **_: Any) -> dict[str, Any]:
        from .discrete import dissolve_collatz_operators

        m_in = payload.get("collatz_dissolve") if isinstance(payload, Mapping) else modulus
        m_val = positive_int(m_in if (type(m_in) is int) else (modulus if modulus is not None else 24), "modulus")
        diss = dissolve_collatz_operators(modulus=m_val)
        pkt = ObservationPacket(
            whole=4,
            view_for=0,
            lift_aft=4,
            residual_un=0,
            carrier_kind=carrier_hint or CarrierKind.MIXED,
            persistence=Persistence.CLOSED if diss["all_exact"] else Persistence.INCOMPATIBLE,
            recomposed_exact=diss["all_exact"],
            minimal_discriminator="q=1 uniquely makes 3*NOT(x)+q == NOT(3x+q); q=3 breaks by +4",
            provenance="discrete.dissolve_collatz_operators",
            algebra_law="additive",
            unit="commutator_gap",
            next_cut=None if diss["all_exact"] else "inspect_mod_not_field",
        )
        return _packet_result("collatz_dissolve", ("Face II", "Face IV"), pkt, diss)

    @staticmethod
    def _handle_wind13_row(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        words = [exact_int(w, "wind13_row_w") & 0xFFFF for w in payload["wind13_row"]]
        m_info = Wind13Codec.measure_row(words)
        bf_bytes = m_info["bf16_bytes"]
        if not m_info["applicable"]:
            excess_span = m_info["span"] - Wind13Codec.SPAN_LIMIT
            pkt = ObservationPacket(
                whole=m_info["span"],
                view_for=Wind13Codec.SPAN_LIMIT,
                lift_aft=0,
                residual_un=excess_span,
                carrier_kind=carrier_hint or CarrierKind.ORDERED,
                persistence=Persistence.INCOMPATIBLE,
                recomposed_exact=False,
                minimal_discriminator=f"Wind13 exponent span={m_info['span']} exceeds 5-bit window (> 31)",
                provenance="silicon.Wind13Codec.measure_row",
                algebra_law="additive",
                unit="exp_levels",
                next_cut="split_row_exponent_tiers",
            )
            return _packet_result("bf16_wind13_row", ("Face II", "Face III"), pkt, m_info)
        packed = Wind13Codec.pack_row(words)
        unpacked = Wind13Codec.unpack_row(packed, len(words))
        exact_rt = unpacked == tuple(words)
        saved = bf_bytes - len(packed)
        pkt = ObservationPacket(
            whole=bf_bytes,
            view_for=len(packed),
            lift_aft=saved,
            residual_un=0,
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if exact_rt else Persistence.INCOMPATIBLE,
            recomposed_exact=exact_rt,
            minimal_discriminator="bf16_wind13 lossless 13-bit row pack (min_exp + delta_exp<=31)",
            provenance="silicon.Wind13Codec.pack_row",
            algebra_law="additive",
            unit="bytes",
            next_cut="bf16_secded_arm" if (exact_rt and len(words) == 16) else None,
        )
        return _packet_result(
            "bf16_wind13_row",
            ("Face II", "Face III"),
            pkt,
            {**m_info, "words": tuple(words), "packed_hex": packed.hex(), "roundtrip_bit_exact": exact_rt},
        )

    @staticmethod
    def _handle_wind13_tiered_split(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        words = [exact_int(w, "wind13_tier_w") & 0xFFFF for w in payload["wind13_tiered_split"]]
        part = Wind13Codec.partition_exponent_tiers(words)
        bf_bytes = part["bf16_bytes"]
        pk_bytes = part["packed_bytes"]
        exact_ok = bool(part["all_bit_exact"])
        pkt = ObservationPacket(
            whole=bf_bytes,
            view_for=pk_bytes,
            lift_aft=bf_bytes - pk_bytes,
            residual_un=0,
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if exact_ok else Persistence.INCOMPATIBLE,
            recomposed_exact=exact_ok,
            minimal_discriminator=f"Wind13 partitioned {len(words)} weights into {part['tier_count']} exponent tiers (span<=31 each)",
            provenance="silicon.Wind13Codec.partition_exponent_tiers",
            algebra_law="additive",
            unit="bytes",
            next_cut="bf16_secded_arm" if (exact_ok and len(words) == 16) else None,
        )
        return _packet_result("bf16_wind13_tiered_split", ("Face II", "Face III"), pkt, {**part, "words": tuple(words)})

    @staticmethod
    def _handle_b16_words(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        words = [exact_int(w, "b16_word") & 0xFFFF for w in payload["b16_words"]]
        if not words:
            raise PRCTInputError("b16_words cannot be empty")
        w0 = words[0]
        exact_q = _bf16_to_exact_fraction(w0)
        tok = Wind13Codec.encode_u16(w0)
        for_q = Wind13Codec.decode_to_fraction(tok)
        aft_q = Fraction(0)
        un_q = exact_q - for_q
        hi_bytes = [(w >> 8) & 0xFF for w in words]
        bias = audit_carrier_bias(hi_bytes)
        max_rel = max(Wind13Codec.relative_error(w) for w in words)
        row_info = Wind13Codec.measure_row(words)
        pkt = ObservationPacket(
            whole=exact_q,
            view_for=for_q,
            lift_aft=aft_q,
            residual_un=un_q,
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.DISPLACEABLE if un_q != 0 else Persistence.CLOSED,
            recomposed_exact=(for_q + aft_q + un_q == exact_q),
            minimal_discriminator="Carrier-Bias Gate: use Wind13 exponent-preserving lattice, never [7,4,3] snap",
            provenance="silicon.Wind13Codec + silicon.audit_carrier_bias",
            algebra_law="additive",
            unit="value",
            next_cut="wind13_row_pack" if row_info["applicable"] else "split_row_exponent_tiers",
        )
        return _packet_result(
            "bf16_ordered_lattice",
            ("Face II", "Face III", "Face IV"),
            pkt,
            {
                "words_count": len(words),
                "words": tuple(words),
                "first_token_wind13": tok,
                "max_wind13_rel_error": max_rel,
                "carrier_bias": bias,
                "wind13_row_meta": row_info,
            },
        )

    @staticmethod
    def _handle_secded(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["bf16_secded"]
        res = BF16SecdedInplace.heal_block(spec["block16"], spec["partner16"])
        st = res["status"]
        pers = (
            Persistence.CLOSED
            if st == "CLEAN"
            else (Persistence.REPAIRABLE if st == "REPAIRED" else Persistence.INCOMPATIBLE)
        )
        whole_xor = 0
        for w in spec["block16"]:
            whole_xor ^= int(w) & 0xFFFF
        healed_words = res["healed"] or spec["block16"]
        for_xor = 0
        for w in healed_words:
            for_xor ^= int(w) & 0xFFFF
        aft_xor = res["err_mask_16"] & 0xFFFF
        un_xor = whole_xor ^ for_xor ^ aft_xor
        pkt = ObservationPacket(
            whole=whole_xor,
            view_for=for_xor,
            lift_aft=aft_xor,
            residual_un=un_xor,
            carrier_kind=carrier_hint or CarrierKind.PARITY,
            persistence=pers,
            recomposed_exact=st in ("CLEAN", "REPAIRED"),
            minimal_discriminator="16.0 bpw partner-LSB [16,11,4]+GF16_CUBE+CRC8 (IV=0xA5): 0 triple miscorrections",
            provenance="silicon.BF16SecdedInplace.heal_block",
            algebra_law="xor",
            unit="bitmask16",
        )
        return _packet_result("bf16_secded_inplace", ("Face II", "Face IV"), pkt, res)

    @staticmethod
    def _handle_gf16(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        if "gf16_received" in payload:
            rx = [exact_int(v, "rx_nibble") & 0xF for v in payload["gf16_received"]]
            dec = GF16ZeroByteECC.decode_15(rx)
            status = dec["status"]
            pers = (
                Persistence.CLOSED
                if status == "CLEAN"
                else (Persistence.REPAIRABLE if status in ("CORRECTED_1", "CORRECTED_2") else Persistence.INCOMPATIBLE)
            )
            cw_rx = sum(v << (4 * i) for i, v in enumerate(rx))
            if dec["data"] is not None:
                cw_healed = GF16ZeroByteECC.encode_11_into_15_nibbles(dec["data"])
                cw_clean = sum((v & 0xF) << (4 * i) for i, v in enumerate(cw_healed))
                err_mask60 = cw_rx ^ cw_clean
                rem60 = 0
            else:
                cw_clean = 0
                err_mask60 = 0
                rem60 = cw_rx
            pkt = ObservationPacket(
                whole=cw_rx,
                view_for=cw_clean,
                lift_aft=err_mask60,
                residual_un=rem60,
                carrier_kind=carrier_hint or CarrierKind.PARITY,
                persistence=pers,
                recomposed_exact=(status != "UNCORRECTABLE"),
                minimal_discriminator="RS(15,11) over GF(16) corrects up to 2 nibble errors; beyond that an error is flagged or decodes to another codeword",
                provenance="silicon.GF16ZeroByteECC.decode_15",
                algebra_law="xor",
                unit="gf16_codeword60",
            )
            return _packet_result("gf16_zero_byte_ecc", ("Face II",), pkt, dec)
        data11 = payload["gf16_nibbles"]
        cw = GF16ZeroByteECC.encode_11_into_15_nibbles(data11)
        pkt = ObservationPacket(
            whole=len(cw),
            view_for=len(data11),
            lift_aft=4,
            residual_un=0,
            carrier_kind=carrier_hint or CarrierKind.PARITY,
            persistence=Persistence.CLOSED,
            recomposed_exact=GF16ZeroByteECC.syndromes(cw) == (0, 0, 0, 0),
            minimal_discriminator="11 data nibbles + 4 parity nibbles (RS(15,11)); packing parity in unused BF16 exponent bits is separate from this nibble array",
            provenance="silicon.GF16ZeroByteECC.encode_11_into_15_nibbles",
            algebra_law="additive",
            unit="nibbles",
        )
        return _packet_result(
            "gf16_zero_byte_ecc",
            ("Face II",),
            pkt,
            {"codeword15": cw, "syndromes": GF16ZeroByteECC.syndromes(cw)},
        )

    @staticmethod
    def _handle_monotone(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        seq_in = payload["monotone_seq"]
        enc_g = GapNotSpaceCodec.encode(seq_in)
        rec_g = GapNotSpaceCodec.decode(enc_g)
        span_v = exact_int(enc_g["span"] or 0, "span")
        occ_v = exact_int(enc_g["length"], "len")
        gap_v = exact_int(enc_g["excluded_void_count"] if enc_g["length"] else 0, "voids")
        pkt = ObservationPacket(
            whole=span_v,
            view_for=occ_v,
            lift_aft=gap_v,
            residual_un=0,
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if tuple(seq_in) == rec_g else Persistence.INCOMPATIBLE,
            recomposed_exact=(tuple(seq_in) == rec_g),
            minimal_discriminator="Strictly ordered carrier: y_x = y_0 + x + sum_{k<x} gaps[k] (negative gap => tampered)",
            provenance="silicon.GapNotSpaceCodec",
            algebra_law="additive",
            unit="positions",
        )
        return _packet_result(
            "gap_not_space",
            ("Face I", "Face III"),
            pkt,
            {"encoded": enc_g, "roundtrip_exact": tuple(seq_in) == rec_g},
        )

    @staticmethod
    def _handle_jewel_gemv(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["jewel_gemv"]
        res = JewelGemvEngine.gemv_certified_interval(
            spec["w_rows_u16"],
            spec["x_vals"],
            stop_on_margin=bool(spec.get("stop_on_margin", True)),
        )
        w_idx = res["winner_row"]
        win_val = res["exact_rows"][w_idx]
        win_iv = res["winner_intervals"][w_idx]
        pkt = ObservationPacket(
            whole=win_val,
            view_for=win_iv.midpoint,
            lift_aft=Fraction(0),
            residual_un=win_val - win_iv.midpoint,
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if res["winner_matches_exact"] else Persistence.INCOMPATIBLE,
            recomposed_exact=res["winner_matches_exact"],
            minimal_discriminator="Exponent-tier GEMV + CertifiedInterval early exit (best.lo > rival.hi)",
            provenance="silicon.JewelGemvEngine.gemv_certified_interval",
            algebra_law="additive",
            unit="value",
            interval_cert=win_iv,
        )
        return _packet_result("jewel_gemv", ("Face II", "Face III", "AXIOMS-XIII"), pkt, res)

    @staticmethod
    def _handle_dot_pair(payload: Mapping[str, Any], *, carrier_hint: Optional[str], threshold: Any, **_: Any) -> dict[str, Any]:
        dp = payload["dot_pair"]
        q_v, k_v = dp["q"], dp["k"]
        quant = dp.get("quantum", Fraction(1, 16))
        d_res = ExactDotF40.dot_exact(q_v, k_v, quantum=quant)
        ee_res = None
        if threshold is not None or "threshold" in dp:
            th = threshold if threshold is not None else dp["threshold"]
            plen = exact_int(dp.get("prefix_len", len(q_v) // 2), "prefix_len")
            ee_res = ExactDotF40.certified_early_exit(q_v, k_v, th, plen)
        pkt = ObservationPacket(
            whole=d_res["exact"],
            view_for=d_res["approx_quantum"],
            lift_aft=Fraction(0),
            residual_un=d_res["tail_residual"],
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if d_res["tail_residual"] == 0 else Persistence.DISPLACEABLE,
            recomposed_exact=(d_res["approx_quantum"] + d_res["tail_residual"] == d_res["exact"]),
            minimal_discriminator="Tail trit in {-1, 0, +1} preserves carry-save sign across fixed-point boundary",
            provenance="silicon.ExactDotF40",
            algebra_law="additive",
            unit="value",
            interval_cert=ee_res["interval"] if ee_res is not None else None,
        )
        return _packet_result("exact_dot_f40", ("Face III", "Face IV"), pkt, {"dot": d_res, "early_exit": ee_res})

    @staticmethod
    def _handle_bounded_context(_payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        bce = BoundedContextEngine.audit_end_to_end()
        f_ok = (
            int(bool(bce["face1_ambient_contrast"]["recovers_needle"]))
            + int(bool(bce["face2_epoch_inverse"]["lossless_roundtrip"]))
            + int(bool(bce["face3_way_rope_chirality"]["chirality_separated"]))
            + int(bool(bce["face4_mean_shift_eviction"]["exact_single_leave_one_out"]))
        )
        pkt = ObservationPacket(
            whole=4,
            view_for=f_ok,
            lift_aft=0,
            residual_un=4 - f_ok,
            carrier_kind=carrier_hint or CarrierKind.MIXED,
            persistence=Persistence.CLOSED if bce["all_exact"] else Persistence.INCOMPATIBLE,
            recomposed_exact=bce["all_exact"],
            minimal_discriminator="Joint 4-Face lock: ambient contrast + 1.000x EpochInverse + WAY-RoPE chirality chi + D_j eviction",
            provenance="silicon.BoundedContextEngine.audit_end_to_end",
            algebra_law="additive",
            unit="faces",
        )
        return _packet_result("bounded_context_4face", ("Face I", "Face II", "Face III", "Face IV"), pkt, bce)

    @staticmethod
    def _handle_safetensors(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["safetensors_scan"]
        if isinstance(spec, (str, Path)):
            sf_src: Any = spec
            tname = payload.get("tensor_name")
        elif isinstance(spec.get("bytes"), (bytes, bytearray)):
            sf_src = bytes(spec["bytes"])
            tname = spec.get("tensor_name")
        else:
            sf_src = spec["path"]
            tname = spec.get("tensor_name")
        hdr_prefix, hl, total = SafetensorsBinaryScanner.read_header_bytes(sf_src)
        if tname is None:
            hdr_obj = json.loads(hdr_prefix[8 : 8 + hl].decode("utf-8"))
            tname = next((k for k in hdr_obj if k != "__metadata__"), "")
        res = SafetensorsBinaryScanner.locate(hdr_prefix, tname)
        res["total_bytes"] = total
        span = res["abs_off1"] - res["abs_off0"] if res["found"] else 0
        pkt = ObservationPacket(
            whole=total,
            view_for=res["data_base"],
            lift_aft=span,
            residual_un=total - res["data_base"] - span,
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if res["found"] else Persistence.INCOMPATIBLE,
            recomposed_exact=bool(res["found"]),
            minimal_discriminator="tw_walk streaming O(header) tessellation + byte XOR matching without full file load",
            provenance="silicon.SafetensorsBinaryScanner.locate",
            algebra_law="additive",
            unit="bytes",
        )
        return _packet_result("safetensors_scanner", ("Face II", "Face III"), pkt, res)

    @staticmethod
    def _handle_snf(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        if "diophantine_z" in payload:
            spec = payload["diophantine_z"]
            res = solve_diophantine_Z(spec["A"], spec["b"])
            snf = res["snf"]
            ok = bool(res["solvable"] and res.get("verified"))
            pers = Persistence.CLOSED if ok else Persistence.INCOMPATIBLE
            disc = (
                f"Exact integral Z solution via SNF {snf['invariant_factors']}"
                if ok
                else f"{res['obstruction_kind']} (torsion={res['torsion_modulus']})"
            )
            prov = "axioms_bridge.solve_diophantine_Z"
            mod = "diophantine_z"
            ncut_snf = None if ok else "inspect_torsion_snf"
        else:
            res = smith_normal_form_Z(payload["smith_normal_form_z"])
            snf = res
            ok = bool(res["uav_equals_d"] and res["unimodular_ok"] and res["divisibility_chain_exact"])
            pers = Persistence.DISPLACEABLE if res["torsion_factors"] else Persistence.CLOSED
            disc = f"Unimodular Z torsion invariant factors {res['invariant_factors']} invisible over Q"
            prov = "axioms_bridge.smith_normal_form_Z"
            mod = "smith_normal_form_z"
            ncut_snf = None
        tor_cnt = len(snf["torsion_factors"])
        unit_piv = snf["rank"] - tor_cnt
        null_rows = len(snf["D"]) - snf["rank"]
        pkt = ObservationPacket(
            whole=len(snf["D"]),
            view_for=unit_piv,
            lift_aft=tor_cnt,
            residual_un=null_rows,
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=pers,
            recomposed_exact=ok,
            minimal_discriminator=disc,
            provenance=prov,
            algebra_law="additive",
            unit="snf_rows",
            next_cut=ncut_snf,
        )
        return _packet_result(mod, ("Face I", "Face II", "AXIOMS-SNF"), pkt, res)

    @staticmethod
    def _handle_causal_do(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["causal_do"]
        res = InformationAndCausationEngine.structural_causal_do_intervention(
            spec["joint_zxy"], spec["intervene_x"], spec["target_y"]
        )
        pkt = ObservationPacket(
            whole=res["do_P_y_given_do_x"],
            view_for=res["obs_P_y_given_x"],
            lift_aft=res["confounding_gap"],
            residual_un=Fraction(0),
            carrier_kind=carrier_hint or CarrierKind.MIXED,
            persistence=Persistence.DISPLACEABLE if res["confounded"] else Persistence.CLOSED,
            recomposed_exact=True,
            minimal_discriminator="Backdoor do(X) vs obs(X) separates genuine effect from confounding gap",
            provenance="axioms_bridge.InformationAndCausationEngine.structural_causal_do_intervention",
            algebra_law="additive",
            unit="prob",
        )
        return _packet_result("causal_do_intervention", ("Face I", "AXIOMS-XIV"), pkt, res)

    @staticmethod
    def _handle_info_dpi(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["info_dpi"]
        res = InformationAndCausationEngine.exact_mutual_info_and_dpi(
            spec["joint_counts"],
            markov_channel=spec.get("markov_channel"),
            non_markov_xz=spec.get("non_markov_xz"),
        )
        dpi_ok = res.get("dpi_chi2_holds", True)
        shan_iv = res["shannon_mi_xy"]
        pkt = ObservationPacket(
            whole=res["chi2_mi_xy"],
            view_for=res.get("chi2_mi_xz", res["chi2_mi_xy"]),
            lift_aft=res["chi2_mi_xy"] - res.get("chi2_mi_xz", res["chi2_mi_xy"]),
            residual_un=Fraction(0),
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if dpi_ok else Persistence.INCOMPATIBLE,
            recomposed_exact=dpi_ok,
            minimal_discriminator="Exact rational chi^2 + interval Shannon Data Processing Inequality",
            provenance="axioms_bridge.InformationAndCausationEngine.exact_mutual_info_and_dpi",
            algebra_law="additive",
            unit="chi2_mi",
            interval_cert=shan_iv,
        )
        return _packet_result("info_dpi", ("Face I", "AXIOMS-XIII", "AXIOMS-XIV"), pkt, res)

    @staticmethod
    def _handle_kraft_budget(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["kraft_budget"]
        lengths = spec["code_lengths"] if isinstance(spec, Mapping) else spec
        d_alph = spec.get("alphabet_D", 2) if isinstance(spec, Mapping) else 2
        res = InformationAndCausationEngine.kraft_mcmillan_audit(lengths, alphabet_D=d_alph)
        pkt = ObservationPacket(
            whole=Fraction(1),
            view_for=res["kraft_sum"],
            lift_aft=res["slack"],
            residual_un=Fraction(0),
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if res["satisfies_kraft"] else Persistence.INCOMPATIBLE,
            recomposed_exact=res["satisfies_kraft"],
            minimal_discriminator="Exact Kraft-McMillan inequality sum D^{-l_i} <= 1 separates valid prefix trees",
            provenance="axioms_bridge.InformationAndCausationEngine.kraft_mcmillan_audit",
            algebra_law="additive",
            unit="kraft_mass",
        )
        return _packet_result("kraft_budget", ("Face II", "AXIOMS-XIV"), pkt, res)

    @staticmethod
    def _handle_scope_enlargement(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["scope_enlargement"]
        res = scope_enlargement_audit(
            spec["rows_small"],
            spec["rows_enlarged"],
            spec["key_roles"],
            spec["target_role"],
        )
        pers = (
            Persistence.INCOMPATIBLE
            if res["enlargement_breaks_determination"]
            else (Persistence.CLOSED if res["enlargement_preserves_determination"] else Persistence.DISPLACEABLE)
        )
        ov_cnt = res["overflow_alias_count"]
        en_cnt = res["enlarged_count"]
        pkt = ObservationPacket(
            whole=en_cnt,
            view_for=en_cnt - ov_cnt,
            lift_aft=ov_cnt,
            residual_un=0,
            carrier_kind=carrier_hint or CarrierKind.MIXED,
            persistence=pers,
            recomposed_exact=not res["enlargement_breaks_determination"],
            minimal_discriminator="Scope enlargement K -> K' detects local determination collapse via overflow alias collisions",
            provenance="axioms_bridge.scope_enlargement_audit",
            algebra_law="additive",
            unit="rows",
            next_cut="minimal_forbidden_nkots" if res["enlargement_breaks_determination"] else None,
        )
        return _packet_result("scope_enlargement", ("Face I", "AXIOMS-I"), pkt, res)

    @staticmethod
    def _handle_certified_interval(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["certified_interval"]
        res = CertifiedCompletionEngine.archimedean_truncation_audit(
            spec["partial_sum"], spec["remainder_bound"], spec["threshold"]
        )
        iv = res["enclosure"]
        pers = (
            Persistence.CLOSED
            if res["certified_strict"]
            else Persistence.DISPLACEABLE
        )
        pkt = ObservationPacket(
            whole=iv.hi,
            view_for=spec["partial_sum"],
            lift_aft=iv.hi - exact_rational(spec["partial_sum"], "partial_sum"),
            residual_un=Fraction(0),
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=pers,
            recomposed_exact=res["certified_strict"],
            minimal_discriminator=f"Interval sign status {res['separation_status']} separates strict comparisons from premature truncation",
            provenance="axioms_bridge.CertifiedCompletionEngine.archimedean_truncation_audit",
            algebra_law="additive",
            unit="value",
            interval_cert=iv,
        )
        return _packet_result("certified_interval", ("Face III", "AXIOMS-XIII"), pkt, res)

    @staticmethod
    def _handle_bytes(payload: bytes, *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        raw_b = bytes(payload)
        enc_i = epoch_inverse_844_encode(raw_b)
        dec_b = epoch_inverse_844_decode(enc_i["encoded"])
        m61_hash = MersenneTessLocalizer.hash_bytes(raw_b)
        wit = SubstrateWitness4Polarity().step_bytes(raw_b)
        w_byte = raw_b[-1] if raw_b else 0
        lens_res = rx_lens8(0, w_byte)
        pkt = ObservationPacket(
            whole=lens_res["WHOLE"],
            view_for=lens_res["FOR"],
            lift_aft=lens_res["AFT"],
            residual_un=lens_res["UN"],
            carrier_kind=carrier_hint or CarrierKind.PARITY,
            persistence=Persistence.CLOSED if (dec_b == raw_b) else Persistence.INCOMPATIBLE,
            recomposed_exact=(dec_b == raw_b) and ((lens_res["FOR"] ^ lens_res["AFT"] ^ lens_res["UN"]) == lens_res["WHOLE"]),
            minimal_discriminator="[8,4,4] XOR triplet FOR^AFT^UN==WHOLE + 1.000x EpochInverse + M61 associative hash + rotl7 4-polarity",
            provenance="discrete.rx_lens8 + discrete.epoch_inverse_844_encode + silicon.MersenneTessLocalizer",
            algebra_law="xor",
            unit="codeword8",
        )
        return _packet_result(
            "byte_stream",
            ("Face II", "Face IV"),
            pkt,
            {
                "byte_count": len(raw_b),
                "epoch_inverse_size_ratio": enc_i["size_ratio"],
                "epoch_inverse_roundtrip_exact": (dec_b == raw_b),
                "mersenne_tess_m61": hex(m61_hash),
                "last_byte_lens8": lens_res,
                "witness_4polarity": wit,
            },
        )

    @staticmethod
    def _handle_cographic_repair(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        edges_in = PRCTCarrier.from_payload(payload["cographic_repair"]).edges
        if not edges_in:
            raise PRCTInputError("cographic_repair requires non-empty edges")
        nv = 1 + max(max(u, v) for u, v, _ in edges_in)
        cfd = sparse_cographic_fault_decode(nv, edges_in, max_faults=2)
        hyps = cfd.get("hypotheses", ())
        if len(hyps) != 1:
            # Any one candidate can close the cycles. Only a unique minimum
            # repair justifies choosing one of those corrected graphs.
            corrections = cfd["fixed_edge_corrections"]
            pkt = ObservationPacket(
                whole=len(edges_in), view_for=corrections.count(0),
                lift_aft=sum(v is not None and v != 0 for v in corrections),
                residual_un=corrections.count(None),
                carrier_kind=carrier_hint or CarrierKind.MIXED,
                persistence=Persistence.DISPLACEABLE if hyps else Persistence.INCOMPATIBLE,
                recomposed_exact=False,
                minimal_discriminator=(f"{len(hyps)} minimum repairs. Calibration required."
                                       if hyps else "No repair within two faults."),
                provenance="geometry.sparse_cographic_fault_decode",
                algebra_law="additive", unit="edges",
            )
            return _packet_result(
                "cographic_fault_repair", ("Face III", "Face IV"), pkt,
                {"repaired_edges": None, "fault_values": None, "hodge_after_repair": None,
                 "cographic_fault_decode": cfd},
            )
        fmap = dict(hyps[0]["fault_values"])
        repaired_edges = [(u, v, w - fmap.get(idx, Fraction(0))) for idx, (u, v, w) in enumerate(edges_in)]
        hh_after = hodge_helmholtz_graph_solve(nv, repaired_edges)
        ok_rep = bool(hh_after["exact_conservative"])
        pkt = ObservationPacket(
            whole=len(edges_in),
            view_for=len(edges_in) - len(fmap),
            lift_aft=len(fmap),
            residual_un=0,
            carrier_kind=carrier_hint or CarrierKind.MIXED,
            persistence=Persistence.CLOSED if ok_rep else Persistence.INCOMPATIBLE,
            recomposed_exact=ok_rep,
            minimal_discriminator=(
                f"Subtracted sparse zero-smear faults {fmap}; repaired graph closes strictly conservative"
                if ok_rep
                else "Residual nonzero curl remains beyond sparse repair bound"
            ),
            provenance="geometry.sparse_cographic_fault_decode -> hodge_helmholtz_graph_solve",
            algebra_law="additive",
            unit="edges",
        )
        return _packet_result(
            "cographic_fault_repair",
            ("Face III", "Face IV"),
            pkt,
            {"fault_values": fmap, "repaired_edges": tuple(repaired_edges), "hodge_after_repair": hh_after},
        )

    @staticmethod
    def _handle_prct_whole(payload: Any, *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        unfold_res = PRCTWhole.unfold(payload)
        arch = unfold_res["input_archetype"]
        rest = unfold_res["rest_closure_ledger"]
        motion = unfold_res["motion_commutator_ledger"]
        irred = unfold_res["irreducible_nts_with_discriminators"]
        if arch in ("residual_vector", "scalar_or_integer", "equation_or_heap"):
            ck = carrier_hint or CarrierKind.ORDERED
        elif arch in ("byte_stream", "text_or_symbol_stream"):
            ck = carrier_hint or CarrierKind.PARITY
        else:
            ck = carrier_hint or CarrierKind.MIXED
        if motion.get("w5_bound_violations") or any("metric" in str(it.get("kind", "")) for it in irred):
            pers = Persistence.INCOMPATIBLE
        elif motion.get("cographic_fault_hypotheses") == 0:
            pers = Persistence.INCOMPATIBLE
        elif motion.get("cographic_fault_hypotheses", 0) > 1:
            pers = Persistence.DISPLACEABLE
        elif motion.get("cographic_fault_hypotheses", 0) == 1:
            pers = Persistence.REPAIRABLE
        elif irred or motion.get("cyclotomic_blind_orders"):
            pers = Persistence.DISPLACEABLE
        else:
            pers = Persistence.CLOSED
        rounds_rec = unfold_res.get("unfolding_rounds", ())
        n_tot = exact_int(len(rounds_rec), "rounds_count")
        n_coll = exact_int(sum(1 for r in rounds_rec if r.get("outcome") == "COLLAPSED"), "collapsed_count")
        n_lift = exact_int(sum(1 for r in rounds_rec if r.get("outcome") == "LIFTED"), "lifted_count")
        n_irred = n_tot - n_coll - n_lift
        disc = irred[0]["exact_minimal_discriminator"] if irred else "All fibers closed at Rest fixpoint"
        if arch == "residual_vector":
            if motion.get("cyclotomic_blind_orders") is None:
                pers, disc = Persistence.UNVERIFIED, "No cyclic test at this length."
            elif not unfold_res["fixpoint_reached"]:
                pers, disc = Persistence.UNVERIFIED, "Cyclic comparison pending."
            elif rest.get("sturm_jacobi_equals_thiele_exact") is False:
                pers, disc = Persistence.UNVERIFIED, "Spectral recovery remains unverified."
            elif not irred:
                disc = "The cyclic mask has full rank."
        if arch == "timing_stream":
            # Finishing a spectral calculation does not certify the clock,
            # and a blind frequency cannot invalidate a schedule witness.
            pers, disc = _timing_decision(motion)
        count = motion.get("cographic_fault_hypotheses") if arch == "graph_holonomy" else None
        if count is not None:
            disc = ("No repair within two faults." if count == 0 else
                    "One minimum repair available." if count == 1 else
                    f"{count} minimum repairs. Calibration required.")
        ncut = "decode_cographic_faults" if count else None
        pkt = ObservationPacket(
            whole=n_tot,
            view_for=n_coll,
            lift_aft=n_lift,
            residual_un=n_irred,
            carrier_kind=ck,
            persistence=pers,
            recomposed_exact=unfold_res["fixpoint_reached"] and count is None and pers != Persistence.UNVERIFIED,
            minimal_discriminator=disc,
            provenance=f"one.PRCTWhole.unfold ({arch})",
            algebra_law="additive",
            unit="fibers",
            next_cut=ncut,
        )
        return _packet_result(arch, ("Face I", "Face II", "Face III", "Face IV"), pkt, unfold_res)

    @staticmethod
    def _handle_view_join_repair(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["view_join_repair"]
        rows_in = spec["rows"]
        cols = list(spec.get("col_names") or (list(rows_in[0].keys()) if rows_in and isinstance(rows_in[0], Mapping) else [f"c{i}" for i in range(len(rows_in[0]))]))
        raw_rows = [tuple(r[c] for c in cols) if isinstance(r, Mapping) else tuple(r) for r in rows_in]
        views = spec.get("views")
        if not views:
            views = {f"{cols[i]}_{cols[i + 1]}": [cols[i], cols[i + 1]] for i in range(len(cols) - 1)}
            if len(cols) >= 3:
                views[f"{cols[0]}_{cols[-1]}"] = [cols[0], cols[-1]]
        vr = audit_and_repair_views(raw_rows, cols, views, max_arity=spec.get("max_arity"))
        tot_joined = exact_int(vr["joined_before_repair"], "joined")
        actual_cnt = exact_int(vr["actual_distinct_tuples"], "actual")
        spurious_cnt = exact_int(vr["spurious_count"], "spurious")
        rem_cnt = exact_int(vr["remaining_spurious_count"], "remaining")
        pers = Persistence.CLOSED if spurious_cnt == 0 else (Persistence.REPAIRABLE if rem_cnt == 0 else Persistence.INCOMPATIBLE)
        pkt = ObservationPacket(
            whole=tot_joined,
            view_for=actual_cnt,
            lift_aft=spurious_cnt,
            residual_un=rem_cnt,
            carrier_kind=carrier_hint or CarrierKind.MIXED,
            persistence=pers,
            recomposed_exact=(rem_cnt == 0),
            minimal_discriminator=(
                f"Split-view join repaired {spurious_cnt} phantom tuple(s) via {vr['added_views']}"
                if spurious_cnt > 0
                else "Split database views already lossless (0 phantom tuples)"
            ),
            provenance="tables.audit_and_repair_views",
            algebra_law="additive",
            unit="tuples",
            next_cut="minimal_forbidden_nkots" if (spurious_cnt > 0 and len(cols) <= 6 and len(raw_rows) <= 64) else None,
        )
        return _packet_result("view_join_repair", ("Face I",), pkt, {**vr, "rows": raw_rows, "col_names": cols})

    @staticmethod
    def _handle_polarized_horn(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["polarized_horn_closure"]
        if isinstance(spec, Mapping):
            rows_or_masks = spec.get("masks", spec.get("rows"))
            width = exact_int(spec.get("width", len(rows_or_masks[0]) if rows_or_masks and isinstance(rows_or_masks[0], (list, tuple)) else 7), "width")
        else:
            rows_or_masks = spec
            width = len(rows_or_masks[0]) if rows_or_masks and isinstance(rows_or_masks[0], (list, tuple)) else 7
        rows = [
            tuple(int(v) for v in r) if isinstance(r, (list, tuple)) else tuple((exact_int(r, "mask") >> b) & 1 for b in range(width))
            for r in rows_or_masks
        ]
        masks = [sum((1 << i) for i, b in enumerate(r) if b) for r in rows]
        res = positive_vs_polarized_horn_closure(rows)
        hall = exact_int(res["positive_horn_hallucination_count"], "hallucinations")
        att = exact_int(res["attained_count"], "attained")
        ok = bool(res["polarized_exact_zero_hallucination"])
        pkt = ObservationPacket(
            whole=att + hall,
            view_for=att,
            lift_aft=hall,
            residual_un=0,
            carrier_kind=carrier_hint or CarrierKind.PARITY,
            persistence=Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
            recomposed_exact=ok,
            minimal_discriminator=f"Complement-doubled (x, 1^x) eliminates {hall} positive-only Horn hallucination(s)",
            provenance="tables.positive_vs_polarized_horn_closure",
            algebra_law="additive",
            unit="tuples",
            next_cut="anti_topography_gate" if width <= 7 else None,
        )
        return _packet_result("polarized_horn_closure", ("Face I", "Face IV"), pkt, {**res, "masks": masks, "width": width})

    @staticmethod
    def _handle_lossy_cleave(payload: Mapping[str, Any], *, carrier_hint: Optional[str], threshold: Any, **_: Any) -> dict[str, Any]:
        spec = payload["lossy_cleave"]
        vals = spec["values"] if isinstance(spec, Mapping) else spec
        mode = spec.get("mode", "quantize") if isinstance(spec, Mapping) else "quantize"
        step = permissive_rational(spec.get("step", Fraction(1, 2))) if isinstance(spec, Mapping) else Fraction(1, 2)
        fa, lb = make_cleave_pair(mode=mode, step=step)
        res = wrap_lossy_cleave(vals, fa, lb)
        zv = tuple(permissive_rational(v) for v in vals)
        whole_s = sum(zv, Fraction(0))
        q_s = sum((permissive_rational(lb(g)) for g, _ in res["packets"]), Fraction(0))
        d_s = sum((-d for _, d in res["packets"]), Fraction(0))
        max_abs_err = max((abs(d) for _, d in res["packets"]), default=Fraction(0))
        thr = spec.get("threshold", threshold) if isinstance(spec, Mapping) else threshold
        pkt = ObservationPacket(
            whole=whole_s,
            view_for=q_s,
            lift_aft=Fraction(0),
            residual_un=d_s,
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if res["zero_loss_exact"] else Persistence.INCOMPATIBLE,
            recomposed_exact=res["zero_loss_exact"],
            minimal_discriminator=f"Hol_({mode},{step}) preserves {res['input_count']} values losslessly (max |UN|={max_abs_err})",
            provenance="tables.wrap_lossy_cleave",
            algebra_law="additive",
            unit="value",
            next_cut="cleave_to_interval_audit" if thr is not None else None,
        )
        return _packet_result(
            "lossy_cleave",
            ("Face I", "Face III"),
            pkt,
            {**res, "mode": mode, "step": step, "sum_values": whole_s, "sum_quantized": q_s, "max_abs_error": max_abs_err, "threshold": thr},
        )

    @staticmethod
    def _handle_schur_split(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["schur_split"]
        e_vec = spec["e"]
        p_raw = spec["P"]
        if isinstance(p_raw, (list, tuple)) and p_raw and all(type(idx) is int for idx in p_raw):
            n_e = len(e_vec)
            p_mat: Any = [[1 if j == idx else 0 for j in range(n_e)] for idx in p_raw]
        else:
            p_mat = p_raw
        res = schur_covariance_split(e_vec, spec["C"], p_mat)
        ok = bool(res["schur_exact"])
        pkt = ObservationPacket(
            whole=res["chi2_total"],
            view_for=res["chi2_visible"],
            lift_aft=res["chi2_hidden_retained"],
            residual_un=res["chi2_total"] - res["chi2_visible"] - res["chi2_hidden_retained"],
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
            recomposed_exact=ok,
            minimal_discriminator="Exact Z/Q Schur conservation: chi2_total == chi2_visible + chi2_hidden_retained",
            provenance="tables.schur_covariance_split",
            algebra_law="additive",
            unit="chi2",
        )
        return _packet_result("schur_split", ("Face I", "Face III"), pkt, res)

    @staticmethod
    def _handle_golay24(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        if "golay24_encode" in payload:
            msg = exact_int(payload["golay24_encode"], "golay24_encode") & 0xFFF
            cw = golay24_encode(msg)
            dec = golay24_decode(cw)
            ok = bool(dec["msg12"] == msg and not dec["sextet_seam"] and dec["weight"] == 0)
            pkt = ObservationPacket(
                whole=cw, view_for=msg, lift_aft=cw ^ msg, residual_un=0,
                carrier_kind=carrier_hint or CarrierKind.PARITY,
                persistence=Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
                recomposed_exact=ok,
                minimal_discriminator="Self-dual Extended Golay [24,12,8] encodes 12-bit message with d_min=8",
                provenance="discrete.golay24_encode",
                algebra_law="xor",
                unit="codeword24",
            )
            return _packet_result("golay24_ecc", ("Face II",), pkt, {"msg12": msg, "word24": cw, "decoded": dec})
        word = exact_int(payload["golay24_decode"], "golay24_decode") & 0xFFFFFF
        dec = golay24_decode(word)
        seam = bool(dec["sextet_seam"])
        cw = dec["codeword"] if dec["codeword"] is not None else word
        err = (word ^ cw) if dec["error"] is not None else 0
        pers = Persistence.INCOMPATIBLE if seam else (Persistence.CLOSED if dec["weight"] == 0 else Persistence.REPAIRABLE)
        pkt = ObservationPacket(
            whole=word, view_for=cw, lift_aft=err, residual_un=0 if not seam else (word ^ cw),
            carrier_kind=carrier_hint or CarrierKind.PARITY, persistence=pers, recomposed_exact=(not seam),
            minimal_discriminator=(
                "Golay [24,12,8] flagged weight-4 equidistant sextet seam (uncorrectable tie)"
                if seam
                else f"Golay [24,12,8] repaired weight-{dec['weight']} fault(s) -> msg12={dec['msg12']}"
            ),
            provenance="discrete.golay24_decode", algebra_law="xor", unit="codeword24",
        )
        return _packet_result("golay24_ecc", ("Face II",), pkt, dec)

    @staticmethod
    def _handle_crt72(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["crt72_product"]
        x = exact_int(spec.get("x", 23), "x") if isinstance(spec, Mapping) else 23
        y = exact_int(spec.get("y", 27), "y") if isinstance(spec, Mapping) else 27
        W = exact_int(spec.get("W", 7), "W") if isinstance(spec, Mapping) else 7
        M = exact_int(spec.get("M", 3), "M") if isinstance(spec, Mapping) else 3
        res = seked_carry_coboundary_and_crt72_code(x=x, y=y, W=W, M=M)
        crt = res["crt72_mixed_radix_perfect_code"]
        s2 = crt["split_syndromes"]["s2_mod8"]
        s3 = crt["split_syndromes"]["s3_mod9"]
        s72 = crt["combined_crt_syndrome_s72"]
        ok = bool(res["all_exact"])
        pkt = ObservationPacket(
            whole=s72,
            view_for=(9 * s2) % 72,
            lift_aft=(64 * s3) % 72,
            residual_un=s72 - ((9 * s2) % 72) - ((64 * s3) % 72),
            carrier_kind=carrier_hint or CarrierKind.MIXED,
            persistence=Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
            recomposed_exact=ok,
            minimal_discriminator=f"CRT(8,9)=72 product syndrome s72={s72} recovers binary+ternary faults",
            provenance="discrete.seked_carry_coboundary_and_crt72_code",
            algebra_law="additive",
            unit="crt_mod72_carries",
        )
        return _packet_result("crt72_product", ("Face II",), pkt, res)

    @staticmethod
    def _handle_epoch_inverse_stream(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["epoch_inverse_stream"]
        if isinstance(spec, Mapping):
            target_obj = spec.get("path", spec.get("bytes", b""))
            chunk_sz = exact_int(spec.get("chunk_bytes", 65536), "chunk_bytes")
        else:
            target_obj = spec
            chunk_sz = 65536
        is_file_target = isinstance(target_obj, Path) or (
            isinstance(target_obj, str) and len(target_obj) <= 512 and "\n" not in target_obj and Path(target_obj).is_file()
        )
        if is_file_target:
            p = Path(target_obj)
            res = EpochInverse844.stream_file_audit(p, chunk_bytes=chunk_sz)
            sz = res["byte_count"]
            ok = bool(res["exact_roundtrip"] and res["o1_random_access_exact"])
            pkt = ObservationPacket(
                whole=sz, view_for=res["encoded_bytes_len"], lift_aft=0,
                residual_un=sz - res["encoded_bytes_len"],
                carrier_kind=carrier_hint or CarrierKind.PARITY,
                persistence=Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
                recomposed_exact=ok,
                minimal_discriminator=f"Streamed {sz}B via 1.000x [8,4,4] EpochInverse across {res['chunks_streamed']} chunk(s) with O(1) 2-byte random access",
                provenance="silicon.EpochInverse844.stream_file_audit",
                algebra_law="additive",
                unit="bytes",
                next_cut="mersenne_stream_hash",
            )
            return _packet_result("epoch_inverse_stream", ("Face II",), pkt, {**res, "stream_target": p})
        raw_b = target_obj.encode("utf-8") if isinstance(target_obj, str) else bytes(target_obj)
        res = EpochInverse844.roundtrip_verify(raw_b)
        sz = res["input_bytes"]
        ok = bool(res["exact_roundtrip"] and res["o1_random_access_exact"])
        pkt = ObservationPacket(
            whole=sz, view_for=res["encoded_bytes_len"], lift_aft=0, residual_un=sz - res["encoded_bytes_len"],
            carrier_kind=carrier_hint or CarrierKind.PARITY,
            persistence=Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
            recomposed_exact=ok,
            minimal_discriminator=f"1.000x [8,4,4] EpochInverse verified across {sz}B with O(1) 2-byte random access",
            provenance="silicon.EpochInverse844.roundtrip_verify",
            algebra_law="additive",
            unit="bytes",
            next_cut="mersenne_stream_hash",
        )
        return _packet_result("epoch_inverse_stream", ("Face II",), pkt, {**res, "stream_target": raw_b})

    @staticmethod
    def _handle_mersenne_stream_hash(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["mersenne_stream_hash"]
        if isinstance(spec, Path) or (isinstance(spec, str) and Path(spec).is_file()):
            p = Path(spec)
            sz, h61 = MersenneTessLocalizer.hash_file(p)
        else:
            raw_b = spec.encode("utf-8") if isinstance(spec, str) else bytes(spec)
            sz, h61 = len(raw_b), MersenneTessLocalizer.hash_bytes(raw_b)
        pkt = ObservationPacket(
            whole=h61, view_for=h61, lift_aft=0, residual_un=0,
            carrier_kind=carrier_hint or CarrierKind.PARITY,
            persistence=Persistence.CLOSED, recomposed_exact=True,
            minimal_discriminator=f"Associative Mersenne-61 stream digest verified over {sz}B (0x{h61:X})",
            provenance="silicon.MersenneTessLocalizer.hash_file",
            algebra_law="xor",
            unit="hash61",
        )
        return _packet_result("mersenne_stream_hash", ("Face II", "Face IV"), pkt, {"byte_count": sz, "mersenne_61": h61, "mersenne_61_hex": f"0x{h61:X}"})

    @staticmethod
    def _handle_base_shear(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["base_shear_unblind"]
        res = invert_base_shear_eq75(
            spec["m"], spec["b"], spec.get("h_shear", 1), spec.get("t_block", 0), spec["y_obs"], spec["y_sheared"]
        )
        ok = bool(res["forward_compatible"])
        tot_y = sum((permissive_rational(v) for v in spec["y_obs"]), Fraction(0))
        rec_c = sum((permissive_rational(c) for c in res["recovered_counts"]), Fraction(0))
        pkt = ObservationPacket(
            whole=tot_y, view_for=rec_c, lift_aft=tot_y - rec_c, residual_un=Fraction(0),
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
            recomposed_exact=ok,
            minimal_discriminator=f"Base-shear b'={res['b_sheared']} unblinded counts c={list(res['recovered_counts'])} with Gamma_m=0",
            provenance="geometry.invert_base_shear_eq75",
            algebra_law="additive",
            unit="count_sum",
            next_cut="base_shear_to_anti_topography" if ok else None,
        )
        return _packet_result("base_shear_unblind", ("Face I", "Face III"), pkt, {**res, "shear_spec": spec})

    @staticmethod
    def _handle_spectral_bridge(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["spectral_bridge"]
        if isinstance(spec, Mapping) and "points" in spec:
            res = thiele_rational_aha(spec["points"], target=spec.get("target"), eval_at=spec.get("eval_at"))
            pts = spec["points"]
            eval_err = Fraction(0) if res.get("all_points_verified", False) else Fraction(1)
            pkt = ObservationPacket(
                whole=Fraction(len(pts)), view_for=Fraction(len(pts)) - eval_err, lift_aft=eval_err, residual_un=Fraction(0),
                carrier_kind=carrier_hint or CarrierKind.ORDERED,
                persistence=Persistence.CLOSED if eval_err == 0 else Persistence.INCOMPATIBLE,
                recomposed_exact=(eval_err == 0),
                minimal_discriminator=f"Pivoted Thiele CF recovered R(x) = P/Q across {len(pts)} sample(s) (poles={res.get('rational_poles')})",
                provenance="geometry.thiele_rational_aha",
                algebra_law="additive",
                unit="samples",
            )
            return _packet_result("spectral_thiele_poles", ("Face III",), pkt, res)
        atoms = spec.get("atoms_with_weights") if isinstance(spec, Mapping) else (None if isinstance(spec, bool) else spec)
        probe_a = spec.get("probe_a", Fraction(7, 5)) if isinstance(spec, Mapping) else Fraction(7, 5)
        res = jacobi_bond_flux_sexton(atoms_with_weights=atoms, probe_a=probe_a)
        ok_j = bool(res["wronskian_exact"] and res["reciprocal_closes_to_stieltjes_L"] and res["three_count_timing_all_exact"])
        pkt = ObservationPacket(
            whole=res["stieltjes_L_a"], view_for=res["stieltjes_L_a"], lift_aft=Fraction(0), residual_un=Fraction(0),
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if ok_j else Persistence.INCOMPATIBLE,
            recomposed_exact=ok_j,
            minimal_discriminator="Checked the recurrence and reciprocal sum on the supplied spectrum.",
            provenance="geometry.jacobi_bond_flux_sexton",
            algebra_law="additive",
            unit="stieltjes_flux",
        )
        return _packet_result("spectral_jacobi_flux", ("Face III",), pkt, res)

    @staticmethod
    def _handle_nonabelian_holonomy(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["nonabelian_holonomy"]
        res = nonabelian_graph_holonomy(
            spec["num_vertices"], spec["edges"], locate_single_fault=bool(spec.get("locate_single_fault", True))
        )
        n_ch = exact_int(len(res["chords"]), "chords")
        n_trip = exact_int(len(res["active_nonzero_chords"]), "tripped")
        f_diag = res.get("single_fault_diagnosis") or {}
        rep_ok = bool(f_diag.get("verified_zero_holonomy_after_repair", False))
        pers = Persistence.CLOSED if n_trip == 0 else (Persistence.REPAIRABLE if rep_ok else Persistence.DISPLACEABLE)
        explanation = f"{n_trip} of {n_ch} fundamental loops have nonidentity holonomy."
        if f_diag.get("undetectable_fault_edges"):
            explanation += f" A single fault on bridge edges {list(f_diag['undetectable_fault_edges'])} is undetectable."
        elif f_diag.get("status") == "INCOMPATIBLE_WITH_SINGLE_FAULT":
            explanation += " No single-edge repair fits all retained readings."
        elif rep_ok:
            explanation += f" Compatible single-edge repair locations: {list(f_diag['implicated_edges'])}."
        pkt = ObservationPacket(
            whole=n_ch, view_for=n_ch - n_trip, lift_aft=n_trip, residual_un=0,
            carrier_kind=carrier_hint or CarrierKind.MIXED, persistence=pers,
            recomposed_exact=(n_trip == 0 or rep_ok),
            minimal_discriminator=explanation,
            provenance="geometry.nonabelian_graph_holonomy",
            algebra_law="additive",
            unit="chords",
        )
        return _packet_result("nonabelian_graph_holonomy", ("Face III",), pkt, res)

    @staticmethod
    def _handle_flat_view_stretch(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["flat_view_stretch"]
        J = spec["J"] if isinstance(spec, Mapping) else spec
        G = spec.get("metric_g") if isinstance(spec, Mapping) else None
        res = analyze_flat_view_stretch(J, metric_g=G)
        area = res["area_stretch_sq_det_M"]
        is_flat_rot_free = bool(res["is_isometry"] and not res.get("has_rotational_curl", False) and res.get("det_J", 1) > 0)
        pkt = ObservationPacket(
            whole=area, view_for=Fraction(1), lift_aft=area - Fraction(1), residual_un=Fraction(0),
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if is_flat_rot_free else Persistence.DISPLACEABLE,
            recomposed_exact=True,
            minimal_discriminator=f"Flat-view Jacobian split: regime={res.get('stretch_curl_regime', res['classification'])}, det(M)={area}",
            provenance="geometry.analyze_flat_view_stretch",
            algebra_law="additive",
            unit="area_scale",
            next_cut="anti_topography_gate",
        )
        return _packet_result("flat_view_stretch", ("Face III", "Face IV"), pkt, {**res, "J_in": J, "metric_g_in": G})

    @staticmethod
    def _handle_delayed_feedback(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["delayed_feedback"]
        kw = dict(spec) if isinstance(spec, Mapping) else {}
        res = stabilize_delayed_feedback_not_flush(**kw)
        e0 = res["initial_error"]
        ef = res["flushed_final_error"]
        if res["converges_to_zero"]:
            behavior = "converges to zero without overshoot"
        else:
            behavior = "stays constant" if res["gain"] == 0 else "grows in magnitude"
        pkt = ObservationPacket(
            whole=e0, view_for=ef, lift_aft=e0 - ef, residual_un=Fraction(0),
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if res["converges_to_zero"] else Persistence.INCOMPATIBLE,
            recomposed_exact=True,
            minimal_discriminator=f"At lag {res['delay_tau']} the controlled error {behavior}. "
                                  f"After {res['steps']} steps, {e0} -> {ef}. "
                                  f"Peak without resets {res['naive_peak_abs']}.",
            provenance="geometry.stabilize_delayed_feedback_not_flush",
            algebra_law="additive",
            unit="error",
        )
        return _packet_result("delayed_feedback_stabilize", ("Face III",), pkt, res)

    @staticmethod
    def _handle_neighbor_gap(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["neighbor_gap_roots"]
        roots = spec["roots"] if isinstance(spec, Mapping) else spec
        res = compute_neighbor_gap_equipoise(roots)
        p0 = res["pairs"][0]
        ok = bool(res["all_source_only_identities_exact"])
        pkt = ObservationPacket(
            whole=Fraction(1), view_for=p0["equipoise_e_source_only"], lift_aft=p0["closure_margin_1_minus_e"],
            residual_un=Fraction(1) - p0["equipoise_e_source_only"] - p0["closure_margin_1_minus_e"],
            carrier_kind=carrier_hint or CarrierKind.ORDERED,
            persistence=Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
            recomposed_exact=ok,
            minimal_discriminator=f"Equipoise e = 2gR = 1 - (Delta/4)(v_b - v_a) verified across {len(res['pairs'])} adjacent root pair(s)",
            provenance="geometry.compute_neighbor_gap_equipoise",
            algebra_law="additive",
            unit="equipoise",
            next_cut="anti_topography_gate",
        )
        return _packet_result("neighbor_gap_equipoise", ("Face III", "Face IV"), pkt, {**res, "roots_in": list(roots)})

    @staticmethod
    def _handle_visual_spatial_qec(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["visual_spatial_qec"]
        kw = dict(spec) if isinstance(spec, Mapping) else {}
        res = visual_spatial_qec_scene(**kw)
        dip = res["diplopia_disambiguation"]
        ok = bool(res["all_points_recovered_exact"])
        points = res["out_in_and_multipointal_reconstructions"]
        recovered = sum(point["exact_match_true_XYZ"] for point in points)
        pkt = ObservationPacket(
            whole=len(res["baselines"]), view_for=len(res["baselines"]) - 1, lift_aft=1, residual_un=0,
            carrier_kind=carrier_hint or CarrierKind.MIXED,
            persistence=Persistence.CLOSED if ok else Persistence.UNVERIFIED,
            recomposed_exact=ok,
            minimal_discriminator=f"Exact simulated point reconstructions: {recovered} of {len(points)}. "
                                  f"Ghost candidates with two and three views: {dip['binocular_ghost_count_U']} and {dip['multipointal_ghost_count_U']}.",
            provenance="geometry.visual_spatial_qec_scene",
            algebra_law="additive",
            unit="sightlines",
        )
        return _packet_result("visual_spatial_qec", ("Face III",), pkt, res)

    @staticmethod
    def _handle_anti_topography(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["anti_topography"]
        kind = spec["kind"]
        pl = spec["payload"]
        res = check_topography_necessity(kind, pl)
        diss = (res["verdict"] == "DISSUADE_ADDED_TOPOGRAPHY")
        persistence = Persistence.CLOSED if diss else Persistence.DISPLACEABLE
        if res["verdict"] == "SAMPLE_AGREEMENT_ONLY":
            persistence = Persistence.UNVERIFIED
        pkt = ObservationPacket(
            whole=1, view_for=1 if diss else 0, lift_aft=0, residual_un=0 if diss else 1,
            carrier_kind=carrier_hint or CarrierKind.MIXED,
            persistence=persistence,
            recomposed_exact=True,
            minimal_discriminator=f"Anti-Topography Gate ({kind}): {res['verdict']}",
            provenance="closure.check_topography_necessity",
            algebra_law="additive",
            unit="gate_checks",
        )
        return _packet_result("anti_topography_gate", ("Face IV",), pkt, res)

    @staticmethod
    def _handle_bilinear_probe(payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        spec = payload["bilinear_probe"]
        kw = {"forms_map": spec["forms_map"]} if (isinstance(spec, Mapping) and "forms_map" in spec) else {}
        res = type_free_bilinear_trace_calibration(**kw)
        ok = bool(res["form_count"] > 0 and len(res["profiles"]) == res["form_count"])
        pkt = ObservationPacket(
            whole=res["form_count"], view_for=len(res["collapsed_equivalence_classes"]),
            lift_aft=res["form_count"] - len(res["collapsed_equivalence_classes"]), residual_un=0,
            carrier_kind=carrier_hint or CarrierKind.PARITY,
            persistence=Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
            recomposed_exact=ok,
            minimal_discriminator=f"Type-free (Eq, Im, Miss) impulse profiling found {len(res['strict_containment_calibrations'])} strict containment(s)",
            provenance="closure.type_free_bilinear_trace_calibration",
            algebra_law="additive",
            unit="forms",
        )
        return _packet_result("bilinear_probe", ("Face IV",), pkt, res)

    @staticmethod
    def _handle_tabular_scene(payload: Any, *, carrier_hint: Optional[str], target: Any = None, **_: Any) -> dict[str, Any]:
        spec = payload["tabular_scene"] if (isinstance(payload, Mapping) and "tabular_scene" in payload) else payload
        if isinstance(spec, Mapping) and "source" in spec:
            src = spec["source"]
            tgt = spec.get("target_col") or (str(target) if isinstance(target, str) else None)
        else:
            src = spec
            tgt = str(target) if isinstance(target, str) else None
        scene = src if isinstance(src, PreparedScene) else PreparedScene.from_any(src)
        roles = scene.classify_columns()
        if tgt is None:
            readers = [c for c in scene.cols if roles[c]["role"] == "READER"]
            tgt = readers[-1] if readers else scene.cols[-1]
        if tgt not in scene.col_index:
            raise PRCTInputError(f"unknown target column {tgt!r}; available={scene.cols}")
        probe_plan = scene.plan_target_probes(tgt)
        minimal_keys = [list(sc_k) for sc_k in probe_plan.get("minimal_scopes", ())]
        addr_cols = [c for c in scene.cols if c != tgt and roles[c]["role"] == "ADDRESS"]
        row_dicts = [{scene.cols[j]: row[j] for j in range(scene.n_cols)} for row in scene.rows]
        addr_zero_cols = [
            ac for ac in addr_cols
            if scope_enlargement_audit(row_dicts, row_dicts, [ac], tgt)["defect_small"] == 0
        ] if (not minimal_keys and addr_cols) else []
        non_const = [c for c in scene.cols if c != tgt and roles[c]["role"] != "CONSTANT"]
        conflict_rows = 0
        if not minimal_keys and non_const:
            tgt_by_key: dict[tuple[Any, ...], list[int]] = defaultdict(list)
            tgt_vals: dict[tuple[Any, ...], set[Any]] = defaultdict(set)
            for idx_r, r in enumerate(row_dicts):
                if any(isinstance(r[c], tuple) and r[c] and r[c][0] in ("null", "bound") for c in (*non_const, tgt)):
                    continue
                sk = tuple(typed_reading_key(r[c]) for c in non_const)
                tk = typed_reading_key(r[tgt])
                tgt_by_key[sk].append(idx_r)
                tgt_vals[sk].add(tk)
            conflict_rows = sum(len(tgt_by_key[sk]) for sk, tset in tgt_vals.items() if len(tset) > 1)
        clean_rows = scene.n_rows - conflict_rows
        simpson_findings: list[dict[str, Any]] = []
        if scene.n_cols >= 3 and scene.n_rows >= 4:
            cand_cols = [
                c for c in scene.cols
                if c != tgt and 2 <= roles[c]["distinct_values"] <= 6 and roles[tgt]["distinct_values"] >= 2
            ]
            for tr in cand_cols[:4]:
                vals_tr = []
                seen_tr = set()
                for r in row_dicts:
                    v = r[tr]
                    if isinstance(v, tuple) and v and v[0] in ("null", "bound"):
                        continue
                    tk = typed_reading_key(v)
                    if tk not in seen_tr:
                        seen_tr.add(tk)
                        vals_tr.append(v)
                vals_y = []
                seen_y = set()
                for r in row_dicts:
                    v = r[tgt]
                    if isinstance(v, tuple) and v and v[0] in ("null", "bound"):
                        continue
                    tk = typed_reading_key(v)
                    if tk not in seen_y:
                        seen_y.add(tk)
                        vals_y.append(v)
                if len(vals_tr) < 2 or len(vals_y) < 2:
                    continue
                tv, cv = (1, 0) if (1 in vals_tr and 0 in vals_tr) else (vals_tr[0], vals_tr[1])
                ov = 1 if 1 in vals_y else vals_y[0]
                for zc in cand_cols:
                    if zc == tr:
                        continue
                    jnt: dict[tuple[Any, Any, Any], Fraction] = defaultdict(Fraction)
                    for r in row_dicts:
                        xv = r[tr]
                        if xv != tv and xv != cv:
                            continue
                        jnt[(r[zc], "TREAT" if xv == tv else "CTRL", "POS" if r[tgt] == ov else "NEG")] += Fraction(1)
                    zs = {k[0] for k in jnt}
                    if not zs:
                        continue
                    if any(
                        (jnt.get((zv, "TREAT", "POS"), 0) + jnt.get((zv, "TREAT", "NEG"), 0)) == 0
                        or (jnt.get((zv, "CTRL", "POS"), 0) + jnt.get((zv, "CTRL", "NEG"), 0)) == 0
                        for zv in zs
                    ):
                        continue
                    rt = InformationAndCausationEngine.structural_causal_do_intervention(jnt, "TREAT", "POS")
                    rc = InformationAndCausationEngine.structural_causal_do_intervention(jnt, "CTRL", "POS")
                    obs_d = rt["obs_P_y_given_x"] - rc["obs_P_y_given_x"]
                    do_d = rt["do_P_y_given_do_x"] - rc["do_P_y_given_do_x"]
                    if (obs_d > 0 and do_d < 0) or (obs_d < 0 and do_d > 0):
                        simpson_findings.append({
                            "treatment": tr, "outcome": tgt, "confounder": zc,
                            "obs_diff": obs_d, "do_diff": do_d,
                        })
                        break
        nkots: list[Any] = []
        nkots_status = "skipped_scope_cap (requires cols<=6 and rows<=250)"
        if scene.n_cols <= 6 and scene.n_rows <= 250 and len(set(scene.cols)) == scene.n_cols:
            nk_res = minimal_forbidden_partials_nkots(scene.rows, col_names=scene.cols)
            nkots = list(nk_res.get("nkots", ())[:6])
            nkots_status = "computed"
        if simpson_findings:
            sf0 = simpson_findings[0]
            disc = (
                f"{scene.n_rows}x{scene.n_cols} table: SIMPSON REVERSAL on `{sf0['treatment']} -> {tgt}` "
                f"(controlled by `{sf0['confounder']}`: {sf0['obs_diff']} vs {sf0['do_diff']})."
            )
            pers = Persistence.DISPLACEABLE
        elif minimal_keys:
            disc = f"{scene.n_rows}x{scene.n_cols} table: `{tgt}` is uniquely determined by {minimal_keys[0]} (0 conflicts)."
            pers = Persistence.CLOSED
        elif addr_zero_cols:
            disc = (
                f"{scene.n_rows}x{scene.n_cols} table: no generalizable non-ID predictor fixes `{tgt}` "
                f"({conflict_rows} colliding row(s); excluded unique ID column(s) {addr_zero_cols})."
            )
            pers = Persistence.INCOMPATIBLE if conflict_rows > 0 else Persistence.DISPLACEABLE
        else:
            disc = f"{scene.n_rows}x{scene.n_cols} table: no deterministic predictor fixes `{tgt}` ({conflict_rows} colliding row(s))."
            pers = Persistence.INCOMPATIBLE if conflict_rows > 0 else Persistence.DISPLACEABLE
        pkt = ObservationPacket(
            whole=scene.n_rows,
            view_for=clean_rows,
            lift_aft=0,
            residual_un=conflict_rows,
            carrier_kind=carrier_hint or CarrierKind.MIXED,
            persistence=pers,
            recomposed_exact=(conflict_rows == 0),
            minimal_discriminator=disc,
            provenance="tables.PreparedScene + axioms_bridge.do",
            algebra_law="additive",
            unit="rows",
        )
        return _packet_result(
            "relational_table",
            ("Face I", "AXIOMS-XIV"),
            pkt,
            {
                "rows": scene.n_rows,
                "cols": scene.cols,
                "target_analyzed": tgt,
                "roles": roles,
                "probe_plan": probe_plan,
                "minimal_determining_column_sets": minimal_keys[:5],
                "excluded_unique_id_columns": addr_zero_cols,
                "conflicting_rows": conflict_rows,
                "simpson_reversals": simpson_findings,
                "minimal_impossible_combinations": nkots,
                "nkots_audit_status": nkots_status,
            },
        )

    @staticmethod
    def _frontier_packet(
        modality: str,
        faces: tuple[str, ...],
        whole: Any,
        view_for: Any,
        lift_aft: Any,
        residual_un: Any,
        carrier_kind: str,
        persistence: str,
        exact_flag: bool,
        discriminator: str,
        provenance: str,
        unit: str,
        details: dict[str, Any],
    ) -> dict[str, Any]:
        pkt = ObservationPacket(
            whole=whole, view_for=view_for, lift_aft=lift_aft, residual_un=residual_un,
            carrier_kind=carrier_kind, persistence=persistence, recomposed_exact=exact_flag,
            minimal_discriminator=discriminator, provenance=provenance, algebra_law="additive", unit=unit,
        )
        return _packet_result(modality, faces, pkt, details)

    @classmethod
    def _handle_frontier(cls, payload: Mapping[str, Any], *, carrier_hint: Optional[str], **_: Any) -> dict[str, Any]:
        from . import frontiers as _fr

        if "simplicial_complex" in payload:
            spec = payload["simplicial_complex"]
            res = _fr.simplicial_hodge_and_torsion(
                spec["vertices"], spec["triangles"], spec.get("cochain"), extra_edges=spec.get("extra_edges", ()),
            )
            tot = res["edge_count"] + res["triangle_count"]
            return cls._frontier_packet(
                "simplicial_hodge_torsion", ("Face I", "Face IV", "AXIOMS-XI"),
                tot, res["euler_characteristic"], tot - res["euler_characteristic"], 0 if res["all_exact"] else 1,
                carrier_hint or CarrierKind.MIXED, Persistence.CLOSED if res["all_exact"] else Persistence.INCOMPATIBLE,
                res["all_exact"], f"betti={res['betti_Q']} h1_torsion_Z={res['h1_torsion_Z']} cup_det={res['cup_det']}",
                "frontiers.simplicial_hodge_and_torsion", "simplices", res,
            )
        if "filtration" in payload:
            res = _fr.persistent_homology_Q(payload["filtration"])
            ok = res["conservation_exact"]
            return cls._frontier_packet(
                "persistent_homology_q", ("Face I", "Face IV"),
                res["total_simplices"], 2 * res["paired_count"], len(res["essential"]), 0 if ok else 1,
                carrier_hint or CarrierKind.ORDERED, Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
                ok, f"persistent bars={len(res['pairs'])} essential={len(res['essential'])}",
                "frontiers.persistent_homology_Q", "simplices", res,
            )
        if "pauli_generators" in payload:
            res = _fr.audit_quantum_stabilizer(payload["pauli_generators"])
            return cls._frontier_packet(
                "quantum_stabilizer_f2", ("Face II", "Face X"),
                res["n"], res["rank_S"], res["k"], 0 if res["isotropic"] else 1,
                carrier_hint or CarrierKind.PARITY, Persistence.CLOSED if res["all_exact"] else Persistence.INCOMPATIBLE,
                res["all_exact"], f"[[{res['n']},{res['k']}]] weight1_syn={res['distinct_weight1_syndromes']} isotropic={res['isotropic']}",
                "frontiers.audit_quantum_stabilizer", "qubits", res,
            )
        if "tutte_graph" in payload:
            spec = payload["tutte_graph"]
            res = _fr.graph_tutte_polynomial(spec["num_vertices"], spec["edges"])
            ok = res["edge_subset_law_exact"]
            return cls._frontier_packet(
                "tutte_polynomial", ("Face I", "Face II"),
                res["subsets"], res["spanning_trees"], res["subsets"] - res["spanning_trees"], 0 if ok else 1,
                carrier_hint or CarrierKind.ORDERED, Persistence.CLOSED if res["all_exact"] else Persistence.INCOMPATIBLE,
                res["all_exact"], f"T(1,1)={res['spanning_trees']} T(2,0)={res['acyclic_orientations']} nz4_flows={res['nowhere_zero_4_flows']}",
                "frontiers.graph_tutte_polynomial", "subsets", res,
            )
        if "tropical_matrix" in payload:
            res = _fr.tropical_max_cycle_mean(payload["tropical_matrix"])
            return cls._frontier_packet(
                "tropical_cycle_mean", ("Face IV", "AXIOMS-XII"),
                res["max_cycle_mean"], res["max_cycle_mean"], 0, 0 if res["all_slacks_nonpositive"] else 1,
                carrier_hint or CarrierKind.ORDERED, Persistence.CLOSED if res["all_exact"] else Persistence.INCOMPATIBLE,
                res["all_exact"], f"lambda_max={res['max_cycle_mean']} critical_edges={len(res['critical_edges'])}",
                "frontiers.tropical_max_cycle_mean", "cycle_mean", res,
            )
        if "lll_basis" in payload:
            spec = payload["lll_basis"]
            basis = spec["basis"] if isinstance(spec, Mapping) else spec
            delta = spec.get("delta", Fraction(3, 4)) if isinstance(spec, Mapping) else Fraction(3, 4)
            res = _fr.lll_reduce_Z(basis, delta=delta)
            return cls._frontier_packet(
                "lll_lattice_reduction", ("Face XI", "Face XII"),
                abs(res["det_U"]), 1 if res["unimodular"] else 0, 0, 0 if res["all_exact"] else 1,
                carrier_hint or CarrierKind.ORDERED, Persistence.CLOSED if res["all_exact"] else Persistence.INCOMPATIBLE,
                res["all_exact"], f"Q-LLL det_U={res['det_U']} lovasz={res['lovasz_satisfied']}",
                "frontiers.lll_reduce_Z", "unimodular_det", res,
            )
        if "congruence_transfer" in payload:
            spec = payload["congruence_transfer"]
            res = _fr.congruence_obstruction_transfer(
                spec["B"], spec["T_mats"], spec["weights"], probe_vec=spec.get("probe_vec"),
            )
            q_a = res["probe_quadratic_A"]
            w_rq = res["witness_rayleigh_B"] if res["witness_rayleigh_B"] is not None else Fraction(0)
            return cls._frontier_packet(
                "congruence_transfer", ("Face III", "RH-ThmT"),
                q_a, w_rq, q_a - w_rq, 0,
                carrier_hint or CarrierKind.MIXED, Persistence.CLOSED if (res["inertia_A"][2] == 0 and res["all_exact"]) else Persistence.REPAIRABLE,
                res["all_exact"], f"inertia_A={res['inertia_A']} witness_idx={res['witness_index']} witness_rq={res['witness_rayleigh_B']}",
                "frontiers.congruence_obstruction_transfer", "quad_form", res,
            )
        if "gram_loop" in payload:
            spec = payload["gram_loop"]
            res = _fr.gram_loop_phase_coherence(spec["n"], spec["r"], spec.get("cos_theta", Fraction(-1)))
            return cls._frontier_packet(
                "gram_loop_coherence", ("Face III", "RH-6B"),
                res["det"], res["det"] if res["is_psd"] else Fraction(0), Fraction(0) if res["is_psd"] else res["det"], 0,
                carrier_hint or CarrierKind.ORDERED, Persistence.CLOSED if res["is_psd"] else Persistence.INCOMPATIBLE,
                True, f"C_{res['n']}(r={res['r']}) det={res['det']} psd={res['is_psd']}",
                "frontiers.gram_loop_phase_coherence", "determinant", res,
            )
        if "v4_rho" in payload:
            re_p, im_p = payload["v4_rho"]
            res = _fr.v4_klein_projector_syzygy(re_p, im_p)
            return cls._frontier_packet(
                "v4_projector_syzygy", ("Face IX", "RH-Thm8A"),
                res["p_mm_t"][1], res["p_mm_t"][1], 0, 0 if res["all_exact"] else 1,
                carrier_hint or CarrierKind.ORDERED, Persistence.CLOSED if res["vanishes_iff_on_cross"] else Persistence.DISPLACEABLE,
                res["all_exact"], f"V4 syzygy P--t={res['p_mm_t']} vanishes={res['p_mm_t'] == (0, 0)}",
                "frontiers.v4_klein_projector_syzygy", "v4_syzygy", res,
            )
        spec = payload["collatz_inverse"]
        res = _fr.collatz_2adic_valuation_inverse(spec["C"], spec["k"], L=spec.get("L"))
        return cls._frontier_packet(
            "collatz_2adic_inverse", ("Face I", "Face II", "Face VI"),
            res["L"], res["k"], res["L"] - res["k"], 0 if res["roundtrip_C_exact"] else 1,
            carrier_hint or CarrierKind.MIXED, Persistence.CLOSED if res["all_exact"] else Persistence.INCOMPATIBLE,
            res["all_exact"], f"word={''.join(str(b) for b in res['word'])} square_settled={res['square_word_settled']}",
            "frontiers.collatz_2adic_valuation_inverse", "steps", res,
        )

    @classmethod
    def _handle_tessellation_and_cartography(
        cls,
        payload: Mapping[str, Any],
        *,
        carrier_hint: Optional[str],
        **_: Any,
    ) -> dict[str, Any]:
        from . import tessellation as _ts

        if "tessellation_tree" in payload:
            spec = payload["tessellation_tree"]
            if isinstance(spec, Mapping):
                tree = spec["tree"]
                ops = spec.get("ops", _ts.DEFAULT_BIT_OPS)
                obs_h = spec.get("obs_h", _ts.h_inf_rankfree)
                add_fn = spec.get("add_fn", (lambda a, b: a ^ b) if obs_h is _ts.h_inf_rankfree else None)
                sub_fn = spec.get("sub_fn", (lambda a, b: a ^ b) if obs_h is _ts.h_inf_rankfree else None)
                zero_v = spec.get("zero", 0)
            else:
                tree = spec
                ops = _ts.DEFAULT_BIT_OPS
                obs_h = _ts.h_inf_rankfree
                add_fn = lambda a, b: a ^ b
                sub_fn = lambda a, b: a ^ b
                zero_v = 0
            rec = _ts.verify_root_telescoping(tree, ops, obs_h, add_fn=add_fn, sub_fn=sub_fn, zero=zero_v)
            ok = bool(rec["ut1_exact"])
            lc = rec["leaf_count"]
            return cls._frontier_packet(
                "unbounded_tessellation_tree", ("Face I", "Face II", "Face IV"),
                lc, lc if ok else 0, 0, 0 if ok else lc,
                carrier_hint or CarrierKind.MIXED,
                Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
                ok,
                f"UT1 root telescoping over {lc} leaf(s): h(raw)={rec['root_observed']} (exact={ok})",
                "tessellation.verify_root_telescoping", "leaves", rec,
            )

        if "delayed_observation" in payload:
            spec = payload["delayed_observation"]
            res = _ts.check_delayed_observation_congruence(
                spec["obs_q"],
                spec["op_star"],
                spec["samples"],
            )
            ok = bool(res["congruence_holds_on_samples"])
            sc = res["sample_count"]
            if res["observation_recursion_admissible"] is None:
                return cls._frontier_packet(
                    "delayed_observation_ut2", ("Face I", "Face IV"),
                    sc, sc, 0, 0, carrier_hint or CarrierKind.PARITY,
                    Persistence.UNVERIFIED, True,
                    "Every sampled product agrees. A product lies outside the verified sample.",
                    "tessellation.check_delayed_observation_congruence", "samples", res,
                )
            return cls._frontier_packet(
                "delayed_observation_ut2", ("Face I", "Face IV"),
                sc, sc if ok else 0, 0, 0 if ok else sc,
                carrier_hint or CarrierKind.PARITY,
                Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
                ok,
                (
                    f"UT2 congruence PASSED over {sc} sample(s) (verdict={res['verdict']})"
                    if ok
                    else f"UT2 congruence FAILED (counterexample={res['minimal_counterexample']}); delay observation to output"
                ),
                "tessellation.check_delayed_observation_congruence", "samples", res,
            )

        if "interpretation_atlas" in payload:
            spec = payload["interpretation_atlas"]
            res = _ts.audit_typed_interpretation_atlas(
                spec["vertices"], spec["edges"], spec["samples_by_vertex"]
            )
            ok = bool(res["path_independent"])
            nd = len(res["discrepancy_vector"])
            pr = res["parallel_route_pairs_checked"]
            return cls._frontier_packet(
                "interpretation_atlas_q160", ("Face I", "Face IV"),
                pr, pr - nd, 0, nd,
                carrier_hint or CarrierKind.MIXED,
                Persistence.CLOSED if ok else Persistence.DISPLACEABLE,
                ok,
                (
                    f"All {pr} simple-route pairs agree on the supplied samples"
                    if ok
                    else f"{nd} of {pr} tested route pairs disagree; {res['parallel_route_pairs_untested']} pairs lack samples"
                ),
                "tessellation.audit_typed_interpretation_atlas", "parallel_routes", res,
            )

        if "consensus_mirage" in payload:
            spec = payload["consensus_mirage"]
            views_m = spec["views"] if isinstance(spec, Mapping) and "views" in spec else spec
            raw_ids_m = spec.get("raw_ids") if isinstance(spec, Mapping) and "views" in spec else None
            res = _ts.detect_downstream_consensus_mirage(views_m, raw_ids=raw_ids_m)
            app = res["apparent_view_count"]
            eff = res["effective_basis_count"]
            red = res["redundant_mirror_count"]
            clean = not res["mirage_detected"]
            return cls._frontier_packet(
                "consensus_mirage_audit", ("Face I", "Face IV"),
                app, eff, 0, red,
                carrier_hint or CarrierKind.MIXED,
                Persistence.CLOSED if clean else Persistence.DISPLACEABLE,
                clean,
                (
                    f"Independent views ({eff}/{app}); 0 redundant downstream mirrors"
                    if clean
                    else f"HALL-OF-MIRRORS MIRAGE: {app} apparent views collapse to {eff} independent basis ({red} downstream echoes; {res['total_shared_blind_pair_count']} shared blind pairs)"
                ),
                "tessellation.detect_downstream_consensus_mirage", "views", res,
            )

        if "anti_hall_of_mirrors" in payload:
            res = _ts.audit_anti_hall_of_mirrors()
            ok = bool(res["all_exact"])
            return cls._frontier_packet(
                "anti_hall_of_mirrors", ("Face I", "Face II", "Face IV"),
                4, 4 if ok else 0, 0, 0 if ok else 4,
                carrier_hint or CarrierKind.MIXED,
                Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
                ok,
                f"Anti-Hall-of-Mirrors 4-pillar audit exact={ok} (mirage={res['pillar_1_consensus_mirage']['verdict']}, drift_step={res['pillar_2_reflexive_echo_trap']['first_divergence_step']}, vacuous={res['pillar_3_vacuous_mirror_caught']['verdict']})",
                "tessellation.audit_anti_hall_of_mirrors", "pillars", res,
            )

        if "asymmetric_window" in payload:
            spec = payload["asymmetric_window"]
            m_w = int(spec.get("m", 7)) if isinstance(spec, Mapping) else 7
            b_w = int(spec.get("b", 10)) if isinstance(spec, Mapping) else 10
            res = _ts.audit_asymmetric_window_resolution(m=m_w, b=b_w)
            ok = bool(res["all_exact"])
            fwd = int(res["forward_contacts_to_resolve_phase"] or 0)
            bwd = int(res["backward_contacts_to_resolve_phase"] or 0)
            cov = res.get("covariant_743_window_transport")
            frozen_note = cov["frozen_h_failing_twin_disagrees"] if isinstance(cov, Mapping) else None
            return cls._frontier_packet(
                "asymmetric_window_resolution", ("Face II", "Face III", "Face IV"),
                fwd + bwd, fwd, bwd if ok else 0, 0 if ok else bwd,
                carrier_hint or CarrierKind.MIXED,
                Persistence.CLOSED if ok else Persistence.INCOMPATIBLE,
                ok,
                f"Asymmetric ({m_w},{b_w}) window: fwd={fwd} vs bwd={bwd}, flux/det exact={ok}, frozen-H disagrees={frozen_note}",
                "tessellation.audit_asymmetric_window_resolution", "resolution_contacts", res,
            )

        spec = payload["interference_striping"]
        if isinstance(spec, Mapping):
            res = _ts.audit_open_mway_interference_striping(
                spec["binary_stripings"],
                target_values=spec.get("target_values"),
            )
        else:
            res = _ts.audit_open_mway_interference_striping(spec[0], spec[1] if len(spec) > 1 else None)
        det = res["target_determined_without_absolute_labels"]
        ok = bool(res["relative_fibers_strictly_polarity_duals"] and (det is None or det is True))
        defects = int(res["target_relative_defect_count"] or 0)
        occ_n = res["occurrence_count_n"]
        un_c = min(occ_n, defects)
        return cls._frontier_packet(
            "open_mway_interference_striping", ("Face I", "Face IV"),
            occ_n, occ_n - un_c, 0, un_c,
            carrier_hint or CarrierKind.MIXED,
            Persistence.CLOSED if ok else Persistence.DISPLACEABLE,
            ok,
            f"Open {res['striping_count_m']}-way striping: prefix ties={res['prefix_tie_pairs_by_m']}, shrinks_past_triad={res['shrinks_past_triad']}, defects={defects}",
            "tessellation.audit_open_mway_interference_striping", "occurrences", res,
        )

    _KEY_DISPATCH: tuple[tuple[str, str], ...] = (
        ("collatz_dissolve", "_handle_collatz"),
        ("wind13_row", "_handle_wind13_row"),
        ("wind13_tiered_split", "_handle_wind13_tiered_split"),
        ("b16_words", "_handle_b16_words"),
        ("bf16_secded", "_handle_secded"),
        ("gf16_nibbles", "_handle_gf16"),
        ("gf16_received", "_handle_gf16"),
        ("monotone_seq", "_handle_monotone"),
        ("jewel_gemv", "_handle_jewel_gemv"),
        ("dot_pair", "_handle_dot_pair"),
        ("bounded_context", "_handle_bounded_context"),
        ("safetensors_scan", "_handle_safetensors"),
        ("diophantine_z", "_handle_snf"),
        ("smith_normal_form_z", "_handle_snf"),
        ("causal_do", "_handle_causal_do"),
        ("info_dpi", "_handle_info_dpi"),
        ("kraft_budget", "_handle_kraft_budget"),
        ("scope_enlargement", "_handle_scope_enlargement"),
        ("certified_interval", "_handle_certified_interval"),
        ("cographic_repair", "_handle_cographic_repair"),
        ("view_join_repair", "_handle_view_join_repair"),
        ("polarized_horn_closure", "_handle_polarized_horn"),
        ("lossy_cleave", "_handle_lossy_cleave"),
        ("schur_split", "_handle_schur_split"),
        ("golay24_encode", "_handle_golay24"),
        ("golay24_decode", "_handle_golay24"),
        ("crt72_product", "_handle_crt72"),
        ("epoch_inverse_stream", "_handle_epoch_inverse_stream"),
        ("mersenne_stream_hash", "_handle_mersenne_stream_hash"),
        ("base_shear_unblind", "_handle_base_shear"),
        ("spectral_bridge", "_handle_spectral_bridge"),
        ("nonabelian_holonomy", "_handle_nonabelian_holonomy"),
        ("flat_view_stretch", "_handle_flat_view_stretch"),
        ("delayed_feedback", "_handle_delayed_feedback"),
        ("neighbor_gap_roots", "_handle_neighbor_gap"),
        ("visual_spatial_qec", "_handle_visual_spatial_qec"),
        ("anti_topography", "_handle_anti_topography"),
        ("bilinear_probe", "_handle_bilinear_probe"),
        ("tabular_scene", "_handle_tabular_scene"),
        ("tessellation_tree", "_handle_tessellation_and_cartography"),
        ("delayed_observation", "_handle_tessellation_and_cartography"),
        ("interpretation_atlas", "_handle_tessellation_and_cartography"),
        ("consensus_mirage", "_handle_tessellation_and_cartography"),
        ("anti_hall_of_mirrors", "_handle_tessellation_and_cartography"),
        ("asymmetric_window", "_handle_tessellation_and_cartography"),
        ("interference_striping", "_handle_tessellation_and_cartography"),
        ("simplicial_complex", "_handle_frontier"),
        ("filtration", "_handle_frontier"),
        ("pauli_generators", "_handle_frontier"),
        ("tutte_graph", "_handle_frontier"),
        ("tropical_matrix", "_handle_frontier"),
        ("lll_basis", "_handle_frontier"),
        ("congruence_transfer", "_handle_frontier"),
        ("gram_loop", "_handle_frontier"),
        ("v4_rho", "_handle_frontier"),
        ("collatz_inverse", "_handle_frontier"),
    )

    _TRANSITION_RELATIONS: Mapping[str, dict[str, Any]] = {
        "wind13_row_pack": {
            "from_modalities": ("bf16_ordered_lattice",),
            "to_modality": "bf16_wind13_row",
            "description": "Pack ordered BF16 window into bit-exact Wind13 13-bit representation (span <= 31).",
            "transform": staticmethod(lambda _orig, cur: {"wind13_row": cur["details"]["words"]} if isinstance(cur.get("details"), Mapping) and cur["details"].get("words") is not None else None),
        },
        "split_row_exponent_tiers": {
            "from_modalities": ("bf16_ordered_lattice", "bf16_wind13_row"),
            "to_modality": "bf16_wind13_tiered_split",
            "description": "Partition wide-span (>31) exponent windows into bit-exact Wind13 exponent tiers.",
            "transform": staticmethod(lambda _orig, cur: {"wind13_tiered_split": cur["details"]["words"]} if isinstance(cur.get("details"), Mapping) and cur["details"].get("words") is not None else None),
        },
        "bf16_secded_arm": {
            "from_modalities": ("bf16_wind13_row", "bf16_wind13_tiered_split"),
            "to_modality": "bf16_secded_inplace",
            "description": "Arm 16-word BF16 window with zero-RAM partner-LSB SECDED + CRC8 self-healing.",
            "transform": staticmethod(lambda _orig, cur: (
                (lambda w16: {"bf16_secded": {"block16": [w16[i] ^ (0x0040 if i == 0 else 0) for i in range(16)], "partner16": ep}})(eb)
                if isinstance(cur.get("details"), Mapping) and cur["details"].get("words") is not None and len(cur["details"]["words"]) == 16
                and (pair := BF16SecdedInplace.encode_pair(cur["details"]["words"], [0x3F80] * 16))
                and (eb := pair[0]) is not None and (ep := pair[1]) is not None
                else None
            )),
        },
        "minimal_forbidden_nkots": {
            "from_modalities": ("scope_enlargement", "view_join_repair"),
            "to_modality": "relational_table",
            "description": "Derive minimal forbidden combinations & view-join closures after scope collapse or phantom join.",
            "transform": staticmethod(lambda orig, cur: (
                orig["scope_enlargement"]["rows_enlarged"]
                if isinstance(orig, Mapping) and "scope_enlargement" in orig
                else ([dict(zip(cur["details"]["col_names"], r)) for r in cur["details"]["rows"]] if isinstance(cur.get("details"), Mapping) and "rows" in cur["details"] and "col_names" in cur["details"] else None)
            )),
        },
        "decode_cographic_faults": {
            "from_modalities": ("graph_holonomy",),
            "to_modality": "cographic_fault_repair",
            "description": "Subtract a unique minimum repair or retain every tied candidate for calibration.",
            "transform": staticmethod(lambda orig, _cur: {"cographic_repair": orig}),
        },
        "inspect_torsion_snf": {
            "from_modalities": ("diophantine_z",),
            "to_modality": "smith_normal_form_z",
            "description": "Expose integer Smith Normal Form invariant factors invisible over rational RREF.",
            "transform": staticmethod(lambda orig, _cur: {"smith_normal_form_z": orig["diophantine_z"]["A"]} if isinstance(orig, Mapping) and "diophantine_z" in orig else None),
        },
        "cleave_to_interval_audit": {
            "from_modalities": ("lossy_cleave",),
            "to_modality": "certified_interval",
            "description": "Verify whether worst-case quantization residual |UN| leaves threshold comparisons invariant.",
            "transform": staticmethod(lambda _orig, cur: (
                {"certified_interval": {"partial_sum": cur["details"]["sum_quantized"], "remainder_bound": cur["details"]["max_abs_error"] * cur["details"]["input_count"], "threshold": cur["details"]["threshold"]}}
                if isinstance(cur.get("details"), Mapping) and cur["details"].get("threshold") is not None
                else None
            )),
        },
        "anti_topography_gate": {
            "from_modalities": ("flat_view_stretch", "neighbor_gap_equipoise", "polarized_horn_closure"),
            "to_modality": "anti_topography_gate",
            "description": "Run Face IV Anti-Topography Gate (dissuade gratuitous curvature/closures or isolate minimal residual).",
            "transform": staticmethod(lambda _orig, cur: (
                {"anti_topography": {"kind": "jacobian", "payload": {"J": cur["details"]["J_in"], "metric_g": cur["details"].get("metric_g_in")}}}
                if cur.get("modality") == "flat_view_stretch" and isinstance(cur.get("details"), Mapping) and "J_in" in cur["details"]
                else (
                    {"anti_topography": {"kind": "roots", "payload": cur["details"]["roots_in"]}}
                    if cur.get("modality") == "neighbor_gap_equipoise" and isinstance(cur.get("details"), Mapping) and "roots_in" in cur["details"]
                    else (
                        {"anti_topography": {"kind": "table", "payload": {"rows": [tuple((m >> b) & 1 for b in range(cur["details"]["width"])) for m in cur["details"]["masks"]]}}}
                        if cur.get("modality") == "polarized_horn_closure" and isinstance(cur.get("details"), Mapping) and "masks" in cur["details"]
                        else None
                    )
                )
            )),
        },
        "base_shear_to_anti_topography": {
            "from_modalities": ("base_shear_unblind",),
            "to_modality": "anti_topography_gate",
            "description": "Confirm pointwise Gamma_m == 0 zero-carry separation for sheared base vs non-multiple shift.",
            "transform": staticmethod(lambda _orig, cur: {"anti_topography": {"kind": "periodic_shear", "payload": {"m": cur["details"]["shear_spec"]["m"], "b": cur["details"]["shear_spec"]["b"], "h": cur["details"]["shear_spec"].get("h_shear", 1)}}} if isinstance(cur.get("details"), Mapping) and "shear_spec" in cur["details"] else None),
        },
        "mersenne_stream_hash": {
            "from_modalities": ("epoch_inverse_stream",),
            "to_modality": "mersenne_stream_hash",
            "description": "Compute associative full-file/stream Mersenne-61 digest after [8,4,4] EpochInverse journal verification.",
            "transform": staticmethod(lambda _orig, cur: {"mersenne_stream_hash": cur["details"]["stream_target"]} if isinstance(cur.get("details"), Mapping) and "stream_target" in cur["details"] else None),
        },
    }

    @classmethod
    def transition_table(cls) -> tuple[dict[str, Any], ...]:
        """Return the full declarative ClosureEngine transition relation graph as inspectable records."""
        return tuple(
            {
                "cut_name": cname,
                "from_modalities": tuple(spec["from_modalities"]),
                "to_modality": spec["to_modality"],
                "description": spec["description"],
            }
            for cname, spec in cls._TRANSITION_RELATIONS.items()
        )

    @staticmethod
    def normalize_payload(payload: Any, *, threshold: Any = None) -> Any:
        """Normalize natural user dicts (`J`, `roots`, `y_obs/y_sheared`, `e/C/P`, `points`, `rows+views`, `values+step`) into canonical keys."""
        if not isinstance(payload, Mapping):
            return payload
        if "rows" in payload and "views" in payload:
            return {"view_join_repair": payload}
        # Beside arrivals J is a bound. A matrix request uses a Jacobian.
        if "J" in payload and not any(k in payload for k in _ARRIVAL_KEYS):
            return {"flat_view_stretch": payload}
        if "roots" in payload and isinstance(payload["roots"], (list, tuple)):
            return {"neighbor_gap_roots": payload["roots"]}
        if "y_obs" in payload and "y_sheared" in payload and "m" in payload and "b" in payload:
            return {"base_shear_unblind": payload}
        if "e" in payload and "C" in payload and "P" in payload:
            return {"schur_split": payload}
        if "points" in payload and isinstance(payload["points"], (list, tuple)):
            return {"spectral_bridge": payload}
        if "values" in payload and ("mode" in payload or "step" in payload):
            spec = dict(payload)
            if threshold is not None and "threshold" not in spec:
                spec["threshold"] = threshold
            return {"lossy_cleave": spec}
        if "vertices" in payload and "triangles" in payload:
            return {"simplicial_complex": payload}
        if "stabilizer" in payload:
            return {"pauli_generators": payload["stabilizer"]}
        if "num_vertices" in payload and "edges" in payload:
            return {"tutte_graph": payload}
        if "B" in payload and "T_mats" in payload and "weights" in payload:
            return {"congruence_transfer": payload}
        return payload

    @classmethod
    def _attach_domain_view(cls, envelope: dict[str, Any], payload: Any, domain: str) -> dict[str, Any]:
        """Optionally attach domain-adapted terminology frame to `analyze()`/`close()` envelopes cleanly."""
        from ._core import PRCT_DOMAIN_PROFILES, format_balance_for_domain, infer_domain, normalize_domain_name, translate_label

        norm = normalize_domain_name(domain)
        pkt = envelope.get("packet") or envelope.get("final_packet") or {}
        mod = str(envelope.get("modality") or (envelope.get("trace", ({"modality": ""},))[-1].get("modality", "")))
        eff = infer_domain(modality=mod, target=payload) if norm == "auto" else norm
        prof = PRCT_DOMAIN_PROFILES[eff]
        pers = str(pkt.get("persistence", envelope.get("persistence", "CLOSED")))
        out = dict(envelope)
        out["domain"] = eff
        out["domain_view"] = {
            "active_domain": eff,
            "domain_title": prof["title"],
            "status_label": translate_label(pers, eff),
            "balance_labeled": format_balance_for_domain(pkt, eff),
        }
        return out

    @classmethod
    def run_step(
        cls,
        payload: Any,
        *,
        carrier_hint: Optional[str] = None,
        modulus: Optional[int] = None,
        target: Any = None,
        threshold: Any = None,
        domain: str = "auto",
    ) -> dict[str, Any]:
        """Single unified dispatcher executing ONE double-entry closure step on any supported payload."""
        res: dict[str, Any]
        if payload == "collatz":
            res = cls._handle_collatz(payload, carrier_hint=carrier_hint, modulus=modulus)
        elif isinstance(payload, PreparedScene):
            res = cls._handle_tabular_scene({"source": payload, "target_col": target if isinstance(target, str) else None}, carrier_hint=carrier_hint, target=target)
        elif isinstance(payload, Path):
            if not payload.is_file():
                raise PRCTInputError(f"Input file does not exist: {payload}")
            suf = payload.suffix.lower()
            if suf == ".safetensors":
                res = cls._handle_safetensors({"safetensors_scan": payload}, carrier_hint=carrier_hint)
            elif suf == ".json":
                return cls.run_step(_payload_json(payload.read_text(encoding="utf-8")), carrier_hint=carrier_hint, modulus=modulus, target=target, threshold=threshold, domain=domain)
            elif suf in (".csv", ".tsv", ".jsonl"):
                res = cls._handle_tabular_scene({"source": payload, "target_col": target if isinstance(target, str) else None}, carrier_hint=carrier_hint, target=target)
            else:
                res = cls._handle_epoch_inverse_stream({"epoch_inverse_stream": payload}, carrier_hint=carrier_hint)
        elif isinstance(payload, Mapping):
            norm_p = cls.normalize_payload(payload, threshold=threshold)
            cands = (payload,) if norm_p is payload else (payload, norm_p)
            matched: Optional[dict[str, Any]] = None
            for cand in cands:
                if isinstance(cand, Mapping):
                    for key, method_name in cls._KEY_DISPATCH:
                        if key in cand:
                            handler = getattr(cls, method_name)
                            matched = handler(
                                cand,
                                carrier_hint=carrier_hint,
                                modulus=modulus,
                                target=target,
                                threshold=threshold,
                            )
                            break
                if matched is not None:
                    break
            res = matched if matched is not None else cls._handle_prct_whole(payload, carrier_hint=carrier_hint)
        elif isinstance(payload, (list, tuple)) and payload and all(isinstance(r, Mapping) for r in payload):
            res = cls._handle_tabular_scene({"source": list(payload), "target_col": target if isinstance(target, str) else None}, carrier_hint=carrier_hint, target=target)
        elif isinstance(payload, (bytes, bytearray)):
            res = cls._handle_bytes(payload, carrier_hint=carrier_hint)
        else:
            res = cls._handle_prct_whole(payload, carrier_hint=carrier_hint)
        if domain != "auto":
            return cls._attach_domain_view(res, payload, domain)
        return res

    @classmethod
    def close(cls, payload: Any, *, max_rounds: int = 6, domain: str = "auto", **kwargs: Any) -> dict[str, Any]:
        """Declarative relation-driven closure loop chaining `next_cut` cuts until fixpoint."""
        rounds_cap = positive_int(max_rounds, "max_rounds")
        trace: list[dict[str, Any]] = []
        current_res = cls.run_step(payload, **kwargs)
        trace.append(current_res)
        seen_mods = {current_res["modality"]}
        for _ in range(1, rounds_cap):
            ncut = current_res["packet"].get("next_cut")
            if not ncut:
                break
            spec = cls._TRANSITION_RELATIONS.get(ncut)
            if spec is None:
                break
            tf = spec["transform"]
            fn = tf.__func__ if isinstance(tf, staticmethod) else tf
            nxt_payload = fn(payload, current_res)
            if nxt_payload is None:
                break
            nxt_res = cls.run_step(nxt_payload, **kwargs)
            if nxt_res["modality"] in seen_mods:
                break
            seen_mods.add(nxt_res["modality"])
            trace.append(nxt_res)
            current_res = nxt_res
        out = {
            "engine": "ClosureEngine.close",
            "rounds": len(trace),
            "converged": trace[-1]["persistence"] in (Persistence.CLOSED, Persistence.REPAIRABLE, Persistence.INCOMPATIBLE),
            "final_packet": trace[-1]["packet"],
            "trace": tuple(trace),
            "transition_graph_edges": len(cls._TRANSITION_RELATIONS),
        }
        if domain != "auto":
            return cls._attach_domain_view(out, payload, domain)
        return out


def analyze(
    payload: Any,
    *,
    carrier_hint: Optional[str] = None,
    modulus: Optional[int] = None,
    target: Any = None,
    threshold: Any = None,
    domain: str = "auto",
) -> dict[str, Any]:
    """Unified ONE Push/Pop analyzer routing ALL PRCT 4 Faces, AXIOMS bridges & hardware/silicon engines via `ClosureEngine`."""
    return ClosureEngine.run_step(
        payload,
        carrier_hint=carrier_hint,
        modulus=modulus,
        target=target,
        threshold=threshold,
        domain=domain,
    )


def showcase() -> dict[str, Any]:
    """Run THE ONE at full potential: 4 Faces + AXIOMS Bridges + Hardware/Silicon + Collatz + Unbounded Tessellation."""
    from .discrete import dissolve_collatz_operators
    from .tessellation import audit_unbounded_tessellation_and_cartography

    sil = run_one_maximum_potential_showcase()
    collatz = dissolve_collatz_operators()
    anti = audit_anti_topography_principle()
    tess = audit_unbounded_tessellation_and_cartography()

    samples = {
        "bf16_ordered": analyze({"b16_words": [0x3F7F, 0x3F80, 0x3F95, 0x4049]}),
        "bf16_wind13_row": analyze({"wind13_row": [0x3F80, 0x3FC0, 0x4000, 0x4040]}),
        "gf16_zero_byte_ecc": analyze({"gf16_nibbles": [1, 4, 9, 2, 15, 7, 0, 12, 5, 11, 3]}),
        "gap_not_space": analyze({"monotone_seq": [10, 11, 15, 22, 23]}),
        "jewel_gemv": analyze({"jewel_gemv": {"w_rows_u16": [[0x3F80, 0x4000], [0x3F00, 0x3F80]], "x_vals": [1, 2]}}),
        "exact_dot_f40": analyze({"dot_pair": {"q": [1, 1, 1, 1], "k": [1, 1, 0, 0], "threshold": 5, "prefix_len": 2}}),
        "bounded_context_4face": analyze({"bounded_context": True}),
        "snf_torsion": analyze({"smith_normal_form_z": [[2, 4], [0, 6]]}),
        "causal_do": analyze({
            "causal_do": {
                "joint_zxy": {(0, 0, 1): 81, (0, 0, 0): 9, (0, 1, 1): 87, (0, 1, 0): 13, (1, 0, 1): 192, (1, 0, 0): 8, (1, 1, 1): 138, (1, 1, 0): 62},
                "intervene_x": 1,
                "target_y": 1,
            }
        }),
        "equation_aha": analyze("x + 1/7*x = 19"),
        "graph_holonomy": analyze([[0, 1, 5], [1, 2, 7], [0, 2, 14]]),
        "collatz_dissolve": analyze("collatz"),
        "asymmetric_window_7_10": analyze({"asymmetric_window": {"m": 7, "b": 10}}),
    }
    all_packets_verified = all(v["packet"]["double_entry_verified"] for v in samples.values())

    return {
        "engine": "THE_ONE.showcase",
        "silicon_engines": sil,
        "collatz_operators_dissolved": collatz,
        "anti_topography_gate": anti,
        "unbounded_tessellation_and_cartography": tess,
        "unified_analyze_samples": {
            k: {
                "modality": v["modality"],
                "carrier_kind": v["carrier_kind"],
                "persistence": v["persistence"],
                "double_entry_verified": v["packet"]["double_entry_verified"],
                "discriminator": v["packet"]["minimal_discriminator"],
            }
            for k, v in samples.items()
        },
        "all_exact": (
            sil["all_exact"]
            and collatz["all_exact"]
            and anti["all_exact"]
            and tess["all_exact"]
            and all_packets_verified
        ),
    }


__all__ = [
    'CarrierKind',
    'ClosureEngine',
    'ObservationPacket',
    'PRCTCarrier',
    'PRCTSwissMultitool',
    'PRCTWhole',
    'PRCT_MULTITOOL_ASPECTS',
    'Persistence',
    '_auto_detect_cowork_mode',
    '_rows_are_binary01',
    'analyze',
    'cowork_auto_pipeline',
    'reveal_from_nots_and_nts',
    'showcase',
]
