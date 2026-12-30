"""Unified CLI entrypoint and formatters for exact-residuals / relative_perspectives."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
from contextvars import ContextVar
import csv
from dataclasses import dataclass, field
from fractions import Fraction
import hashlib
import io
from itertools import combinations, permutations, product
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
from typing import Any, Callable, Iterable, Mapping, Optional, Sequence

from ._core import (
    DOMAIN_ALIASES,
    PRCTInputError,
    PRCTResourceLimit,
    PRCT_CONCEPT_MAP,
    PRCT_CROSS_FIELD_GLOSSARY,
    PRCT_DISAMBIGUATIONS,
    PRCT_DOMAIN_PROFILES,
    PRCT_FOUR_FACES,
    VISUAL_SPATIAL_QEC_OPERATORS,
    format_balance_for_domain,
    infer_domain,
    map_domains,
    normalize_domain_name,
    translate_label,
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
_LEGACY_CLI_READY = False


def _load_legacy_cli_globals() -> None:
    """Lazily populate Face I-IV, silicon, workbench, and verifier globals only when needed."""
    global _LEGACY_CLI_READY
    if _LEGACY_CLI_READY:
        return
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
        bounded_graph_faults,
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
    from .silicon import (
        BoundedContextEngine, ExactDotF40, GF16ZeroByteECC, GapNotSpaceCodec, M61,
        MersenneTessLocalizer, Wind13Codec, _WIND13_EXACT_RATIOS,
        _bf16_to_exact_fraction, _fraction_to_bf16_high_byte, audit_carrier_bias,
        run_one_maximum_potential_showcase,
    )
    from .one import (
        CarrierKind, ClosureEngine, ObservationPacket, PRCTCarrier, PRCTSwissMultitool,
        PRCTWhole, PRCT_MULTITOOL_ASPECTS, Persistence,
        _auto_detect_cowork_mode, _payload_json, _rows_are_binary01,
        analyze, cowork_auto_pipeline, reveal_from_nots_and_nts, showcase,
    )
    from .workbench import (
        audit_safetensors_weights, causal_effect, compare, generate_report, heal_weights,
        inspect as wb_inspect, protect_weights, scan_safetensors, serve_report_http,
        showcase_plain_summary, solve as wb_solve, stream_table_audit,
    )
    from .verify import run_self_test
    g = globals()
    for k, v in locals().items():
        if k not in ("g", "k", "v"):
            g[k] = v
    _LEGACY_CLI_READY = True

def _arrival_lines(data: Mapping[str, Any]) -> list[str]:
    """Render the same indexed offsets in direct, cowork, chain and motion reports."""
    from .one import _repeat_finding

    if "period_source" not in data:
        return []
    lines = [
        f"  Period {data['period']} ({data['period_source']}). Observation indices start at 0.",
        f"  Appointments {data['appointments']}",
        f"  Mean residual {data['mean_drift_per_step']}. Least bound at this period {data['minimum_jitter_bound']}.",
        f"  Signed turn offsets {data['un_full_turn_slips']}",
        f"  Phase left after those turns, in ticks {data['nt_signed_phase_offsets']}",
        f"  Affected events {data['un_cycle_slip_indices']}",
        f"  Changes [event, signed jump] {data['un_turn_changes']}",
        *([f"  Origins at J={data['jitter_bound']}: {data['common_origin_interval'] or 'none'}",
           f"  Next arrival: {data['next_arrival_interval'] or 'none'}"]
          if data.get("jitter_bound") is not None else []),
        *([f"  First conflict at events {data['first_jitter_conflict']}"]
          if data.get("first_jitter_conflict") is not None else []),
    ]
    if "free_clock" in data:
        free = data["free_clock"]
        if free["period"] is None:
            lines.append(f"  Over positive periods the bound approaches {free['infimum']} as P tends to 0. "
                         "No minimum is attained.")
        else:
            lines.append(f"  Least bound over positive periods {free['infimum']} at P={free['period']}, "
                         f"origin {free['origin']}. Next arrival at this bound {free['next_arrival_interval']}.")
            lines.append(f"  Lowest errors at events {free['low_events']}, highest at {free['high_events']}.")
    if "schedule_family" in data:
        family = data["schedule_family"]
        lo, left = family["lower_requirement"]
        hi, right = family["upper_requirement"]
        lines.append(f"  All positive periods: events {left} require P >= {lo}, events {right} require P <= {hi}.")
        if family["period_interval"]:
            bracket = "(" if family["lower_open"] else "["
            a, b = family["period_interval"]
            c, d = family["next_arrival_interval"]
            lines.append(f"  Possible periods {bracket}{a}, {b}]. Next arrival over those periods {bracket}{c}, {d}].")
        else:
            j, left, right = family["first_conflict"]
            lines.append(f"  No positive period works. First impossible at event {j}, with pairs {left} and {right}.")
    if "shared_clock" in data:
        shared = data["shared_clock"]
        lines.append(f"  Now require equal errors within {shared['groups']}. "
                     f"Required periods [event, event, P] {shared['requirements']}.")
        if not shared["requirements"]:
            lines.append("  Repeating an index adds no constraint.")
        elif shared["period"] is None:
            lines.append("  No positive period permits this sharing, at any bound.")
        else:
            lines.append(f"  With sharing P={shared['period']}, least bound {shared['infimum']}. "
                         f"Selected period agrees: {shared['matches_reference']}.")
            if shared["within_bound"] is not None:
                lines.append(f"  Next with sharing at J={data['jitter_bound']}: {shared['next_at_bound'] or 'none'}.")
            lines.append(f"  At any feasible bound, next if event i's error repeats (in index order): "
                         f"{shared['next_if_repeated']}.")
    lines.append("  " + _repeat_finding(data["last_error"]))
    return lines


def _timing_lines(data: Mapping[str, Any]) -> list[str]:
    lines = _arrival_lines(data.get("arrival_timing", {}))
    if "lane8_untime" in data:
        mask = data["lane8_untime"]
        lines.append(f"  Mask {mask['slip_true']} = {mask['AFT']} XOR {mask['UN']}. "
                     f"Wraps {mask['un_period_wraps']}.")
    if "lane8_integer_ticks" in data:
        ticks = data["lane8_integer_ticks"]
        lines.append(f"  Lane errors {ticks['residuals']}. Periods {ticks['periods']}.")
        lines.append(f"  Changed lanes (mask) {ticks['affected_mask']}. "
                     f"Syndrome leader {ticks['syndrome_leader']} at horizon {ticks['horizon']}.")
        lines.append(f"  Changed lanes when each lane sets the reference (masks) {ticks['pin_masks']}.")
        lines.append(f"  Next scheduled ticks if signed errors persist {ticks['untime_next']}.")
    epochs = data.get("lane8_integer_ticks", data.get("epoch_check"))
    if epochs is not None:
        if not epochs["replay_checked"]:
            result = "unchecked (need both IDs)"
        else:
            result = "rejected" if epochs["replay_rejected"] else "increasing"
        lines.append(f"  Epochs {epochs['last_epoch_id']} -> {epochs['epoch_id']}: {result}.")
    audit = data.get("lane8_integer_ticks", data).get("mod10_audit")
    if audit is not None:
        lines.append(f"  Modulo 10, {len(audit['lanes'])} channels (index, input, residue, status, complement)")
        for row in audit["lanes"]:
            lines.append(f"    {row['lane']}, {row['input']}, {row['raw']}, {row['status']}, {row['complement']}")
    if "lag_and_chiral_ring" in data:
        lag = data["lag_and_chiral_ring"]
        crossing, skew = lag["dynamic_crossing_trap"], lag["skew_gyrator_lag"]
        lines.append(f"  Equal responses at t = {crossing['crossing_time_t_star']:.6g}. "
                     f"Log slopes {crossing['log_derivative_rates']}.")
        lines.append(f"  Matched lag slopes at (1,1) in opposite filter orders "
                     f"{skew['slopes_at_matching_ones']}. Recovered omega {skew['omega_from_slopes']}.")
    if "delayed_feedback" in data:
        feedback = data["delayed_feedback"]
        lines.append(f"  Delayed feedback at lag {feedback['delay_tau']}. "
                     f"After {feedback['steps']} steps with resets: {feedback['flushed_final_error']}.")
        values = ", ".join(map(str, feedback["naive_trace_preview"]))
        lines.append(f"  Without resets, starting at step 0: {values}.")
    return lines


def _format_summary(cmd: Optional[str], data: Any) -> str:
    """Format a compact, human-readable terminal verdict for any CLI command (`--summary`)."""
    lines: list[str] = []
    if not isinstance(data, dict):
        return str(data)
    header = f"[Exact Residuals :: {cmd or 'output'}]"
    lines.append(header)

    if cmd == "self-test":
        lines.append(f"  status       : {data.get('status')} ({data.get('suite_count')} suites, {data.get('total_checks')} checks)")
        return "\n".join(lines)

    if cmd == "synthesize-scene":
        roles = data.get("column_roles", {})
        role_map = {k: v.get("role") if isinstance(v, dict) else v for k, v in roles.items()} if isinstance(roles, dict) else roles
        lines.append(f"  table        : {data.get('rows')} rows x {len(data.get('columns', []))} cols {data.get('columns')}")
        lines.append(f"  column roles : {role_map}")
        tp = data.get("target_probe_plan")
        if isinstance(tp, dict):
            lines.append(
                f"  min probes   : {tp.get('minimal_scopes')} "
                f"(static={tp.get('minimum_static_readings')}, adaptive={tp.get('minimum_worst_case_adaptive_readings')})"
            )
        nsq = data.get("negative_spectrum_query")
        if isinstance(nsq, dict):
            ts = nsq.get("target_status") if isinstance(nsq.get("target_status"), dict) else {}
            lines.append(
                f"  slice query  : matched={nsq.get('ARE_count')} excluded={nsq.get('NOT_count')} "
                f"ties={nsq.get('NT_ambiguity')} | target_determined={ts.get('target_determined')} "
                f"attained={ts.get('attained_values')} gate={ts.get('gate_state')}"
            )
        mf = data.get("minimal_forbidden_combinations") or data.get("minimal_forbidden_nkots")
        if isinstance(mf, dict):
            cnt = mf.get("nkot_count", mf.get("minimal_forbidden_count", len(mf.get("nkots", []))))
            lines.append(f"  forbidden    : count={cnt} excluded_tuples={mf.get('excluded_cardinality')}")
        return "\n".join(lines)

    if cmd == "repair-views":
        lines.append(
            f"  status       : {data.get('status')} | actual_rows={data.get('actual_distinct_tuples')} | "
            f"joined_before_repair={data.get('joined_before_repair')}"
        )
        lines.append(
            f"  phantoms     : {data.get('spurious_count')} before -> {data.get('remaining_spurious_count')} after | "
            f"verified={data.get('repair_verified')}"
        )
        lines.append(f"  added views  : {data.get('added_views', [])}")
        return "\n".join(lines)

    if cmd == "holonomy-mesh":
        hh = data.get("hodge_helmholtz")
        if isinstance(hh, dict):
            pbv = hh.get("physical_bound_violations") or []
            lines.append(f"  potentials   : {hh.get('potential_phi')}")
            lines.append(
                f"  conservative : {hh.get('exact_conservative')} | r_curl={hh.get('r_curl')} | "
                f"nonzero_cycles={len(hh.get('nonzero_cycles') or [])}"
            )
            if pbv or hh.get("cycle_consistent_but_metric_impossible"):
                lines.append(
                    f"  edge bounds  : violations={len(pbv)} | "
                    f"cycle_consistent_but_metric_impossible={hh.get('cycle_consistent_but_metric_impossible')}"
                )
        fd = data.get("cographic_fault_decode")
        if isinstance(fd, dict):
            hyps = fd.get("hypotheses") or []
            imm = fd.get("l1c_immune_vertices") or []
            imm_compact = [(v["vertex"], v["phi"]) for v in imm if isinstance(v, dict)]
            lines.append(
                f"  fault decode : status={fd.get('status')} lambda={fd.get('cut_distance_lambda')} "
                f"min_weight={fd.get('minimum_fault_weight')} immune={imm_compact}"
            )
            if len(hyps) > 1:
                lines.append(f"  tied repairs : {[h['fault_edges'] for h in hyps]}")
            elif hyps:
                top_h = hyps[0]
                lines.append(
                    f"  unique repair: edges={top_h.get('fault_edges')} values={top_h.get('fault_values')} "
                    f"repaired_phi={top_h.get('potential_phi')}"
                )
        if "bounded_faults" in data:
            bounded = data["bounded_faults"]
            if bounded.get("ordinary_noise_unbounded"):
                lines.append("  only the trusted intervals constrain the potentials")
                for check in bounded["trusted_differences"] or ():
                    lines.append(f"  trusted difference {check['pair']}: {check['interval']}")
                if bounded["cases"]:
                    relative = bounded["cases"][0]["relative_to_zero"]
                    free = [v for v, interval in enumerate(relative) if interval is None]
                    if free:
                        lines.append(f"  vertices unbounded relative to vertex 0: {free}")
            else:
                for case in bounded["cases"]:
                    for check in case.get("trusted_differences", ()):
                        lines.append(f"  excluding {case['excluded']}, difference {check['pair']}: {check['interval']}")
            lines.append(f"  compatible exclusions: {[case['excluded'] for case in bounded['cases']]}")
            if bounded["forced_faults"] is None:
                lines.append("  no repair fits all readings within the stated bounds")
            else:
                lines.append(f"  required exclusions: {bounded['forced_faults']}")
                if bounded["best_probe"] is not None:
                    probe = bounded["best_probe"]
                    lines.append(f"  independent measurement: {probe['pair']}, error strictly below {probe['error_below']}")
        fc = data.get("functional_carry")
        if isinstance(fc, dict):
            lines.append(f"  carry solve  : {fc.get('status', 'ok')} sol={fc.get('solution', fc.get('x'))}")
        return "\n".join(lines)

    if cmd == "perspective":
        st = data.get("flat_view_stretch")
        if isinstance(st, dict):
            lines.append(
                f"  flat stretch : {st.get('classification')} | stretch+curl={st.get('stretch_curl_regime')} | "
                f"det(M)={st.get('area_stretch_sq_det_M')} | det(J)={st.get('det_J')} | curl={st.get('has_rotational_curl')}"
            )
            if "stretch_curl_identity_exact" in st:
                lines.append(
                    f"  2D Q-law     : tr(J)^2+det(W)==tr(M)+2det(J): {st.get('stretch_curl_identity_exact')} | "
                    f"Cauchy-Riemann defect={st.get('cauchy_riemann_defect_sq_2d')}"
                )
        br = data.get("three_landmark_blind_ring")
        if isinstance(br, dict):
            lines.append(f"  blind ring   : on_blind_ring={br.get('on_blind_ring')} det={br.get('circumcircle_det')} center={br.get('circumcenter')} r^2={br.get('radius_sq')}")
        mk = data.get("moving_anchor_weight_kernel")
        if isinstance(mk, dict):
            lines.append(f"  anchor kern  : N={mk.get('num_points_N')} d={mk.get('dimension_d')} kernel_dim={mk.get('kernel_dim')} (2N-2-2d={mk.get('generic_formula_2N_minus_2_minus_2d')})")
        eq = data.get("neighbor_gap_equipoise")
        if isinstance(eq, dict):
            pairs_s = [(p["pair"], p["equipoise_e_list"], p["toward_smaller_tau"]) for p in eq.get("pairs", [])]
            lines.append(f"  equipoise    : source_only_exact={eq.get('all_source_only_identities_exact')} | pairs={pairs_s}")
        hk = data.get("cauchy_binet_hankel")
        if isinstance(hk, dict):
            lines.append(f"  hankel       : even={hk.get('even_hankel_minors')} odd={hk.get('odd_shifted_hankel_minors')} cb_exact={hk.get('cauchy_binet_direct_sum_exact')}")
        sm = data.get("spectral_seam_thiele_discriminant")
        if isinstance(sm, dict):
            scans_s = [(s["g"], s["regime"], s["disc_u_recovered"], s["top_u_hankel_det"]) for s in sm.get("scans", [])]
            lines.append(f"  seam disc_u  : all_exact={sm.get('all_exact')} d(disc)/dtau={sm.get('backward_heat_disc_slope_d_disc_dtau')} | (g,regime,disc,detH)={scans_s}")
        sb = data.get("shear_zero_gamma_bridge")
        if isinstance(sb, dict):
            lines.append(
                f"  shear bridge : all_exact={sb.get('all_exact')} b'={sb.get('sheared_base_b_prime')} "
                f"pointwise_Gamma=0:{sb.get('pointwise_gamma_zero_all_pairs')} | "
                f"twin(delta={sb.get('failing_twin_delta')}): sum=0:{sb.get('failing_twin_period_sum_still_zero')} "
                f"nonzero_pts={sb.get('failing_twin_nonzero_pointwise_gamma_count')}"
            )
        at = data.get("anti_topography_gate")
        if isinstance(at, dict):
            ft = at.get("failing_twin_genuine_obstruction", {})
            lines.append(
                f"  anti-topo    : all_exact={at.get('all_exact')} | "
                f"dissuaded(table:+{at.get('witness_table', {}).get('added_topography_artifact', {}).get('hallucinated_rows')} hall, "
                f"net:L2_smear={at.get('witness_network', {}).get('added_topography_artifact', {}).get('smears_healthy_nodes')}, "
                f"shear:+{at.get('witness_periodic_shear', {}).get('added_topography_artifact', {}).get('nonzero_pointwise_carries')} carries, "
                f"seam_drop={at.get('witness_seam_degree_shed', {}).get('degree_drops_at_seam_g0')})"
            )
            lines.append(
                f"  twin gate    : identity={ft.get('identity_jacobian_verdict')} vs. "
                f"rotation={ft.get('pure_rotation_jacobian_verdict')} "
                f"(separates={ft.get('separates_gratuitous_from_genuine')})"
            )
        ut = data.get("unbounded_tessellation_and_cartography")
        if isinstance(ut, dict):
            aw = ut.get("asymmetric_window_resolution", {})
            ut1 = ut.get("ut1_root_telescoping", {})
            ut2 = ut.get("ut2_congruence_gate", {})
            ut8 = ut.get("ut8_germ_order", {})
            q1 = ut.get("q160_typed_atlas", {})
            st_c = ut.get("c09_open_mway_striping", {}).get("asymmetric_determined", {})
            ut2_ok = bool(
                ut2.get("xor_admissible", {}).get("congruence_holds_on_samples")
                and not ut2.get("add_rejected_twin", {}).get("congruence_holds_on_samples", True)
            )
            q1_twin = not q1.get("noncommuting_twin", {}).get("path_independent", True)
            lines.append(
                f"  tessellation : all_exact={ut.get('all_exact')} | "
                f"UT1/UT2/UT8={ut1.get('ut1_exact')}/{ut2_ok}/{ut8.get('germ_factorization_exact')} | "
                f"asym({aw.get('m')},{aw.get('b')})=fwd:{aw.get('forward_contacts_to_resolve_phase')}/bwd:{aw.get('backward_contacts_to_resolve_phase')} | "
                f"Q160_twin={q1_twin} | "
                f"C09_mway={st_c.get('shrinks_past_triad')}"
            )
        if len(lines) == 1:
            for k, v in data.items():
                lines.append(f"  {k}: all_exact={v.get('all_exact') if isinstance(v, dict) else v}")
        return "\n".join(lines)

    if cmd == "tessellate":
        if "all_exact" in data:
            lines.append(f"  all_exact    : {data['all_exact']}")
        if "additional_checks_passed" in data:
            lines.append(f"  additional checks passed: {data['additional_checks_passed']}")
        u67 = data.get("ut6_ut7_rankfree_chart") or data.get("ut6_ut7_rankfree_bit_chart")
        if isinstance(u67, dict):
            lines.append(
                f"  UT6/UT7      : window7=[7,4,3]_cylinder={u67.get('window7_is_hamming743_cylinder')} | "
                f"complement_blind={u67.get('window7_complement_blind')} | "
                f"op_spans={u67.get('defect_gf2_spans')} | non_xor_forbids_UT2={u67.get('ut2_non_xor_forbid_observation_recursion')}"
            )
        aw = data.get("asymmetric_window_resolution")
        if isinstance(aw, dict):
            cv = aw.get("covariant_743_window_transport") or {}
            fl = aw.get("unequal_window_flux") or {}
            dt = aw.get("determinants") or {}
            lines.append(
                f"  asym_window  : ({aw.get('m')},{aw.get('b')}) fwd={aw.get('forward_contacts_to_resolve_phase')} vs bwd={aw.get('backward_contacts_to_resolve_phase')} | "
                f"flux_exact={fl.get('both_flux_identities_exact')} | det_exact={dt.get('abs_det_law_exact')} | "
                f"covariant_743={cv.get('covariant_743_transport_exact')} (frozen_H_disagrees={cv.get('frozen_h_failing_twin_disagrees')})"
            )
        q1 = data.get("q160_typed_atlas")
        if isinstance(q1, dict):
            lines.append(
                f"  Q160_atlas   : commuting_ok={q1.get('commuting_diamond', {}).get('path_independent')} | "
                f"noncommuting_twin_detected={not q1.get('noncommuting_twin', {}).get('path_independent', True)}"
            )
        c09 = data.get("c09_open_mway_striping")
        if isinstance(c09, dict):
            c_ok = c09.get("asymmetric_determined", {})
            c_tw = c09.get("polarity_conflict_twin", {})
            lines.append(
                f"  C09_striping : {c_ok.get('striping_count_m')}-way ties={c_ok.get('prefix_tie_pairs_by_m')} | "
                f"shrinks_past_triad={c_ok.get('shrinks_past_triad')} | "
                f"min_subset={c_ok.get('minimal_sufficient_subset')} | "
                f"polarity_twin_defects={c_tw.get('target_relative_defect_count')}"
            )
        ct = data.get("ut6_cylinder_tower")
        if isinstance(ct, dict):
            lines.append(
                f"  UT6_tower    : word={ct.get('word')} (dev_bits={ct.get('deviation_bit_length')}) | "
                f"H_inf={ct.get('h_inf_exact')} | win7_ok={ct.get('window7_matches_h_inf')} | "
                f"stabilizes_at_r={ct.get('stabilization_rank_r')} | all_ranks_comp_blind={ct.get('all_ranks_complement_blind')}"
            )
        u8b = data.get("ut8b_spectral_gap")
        if isinstance(u8b, dict):
            lines.append(
                f"  UT8b_gap     : Delta={u8b.get('spectral_gap_delta')} | log2_slope_exact={u8b.get('pairwise_log2_slope_exact')} | "
                f"unprojected_twin_hides_gap={u8b.get('unprojected_twin_hides_gap')}"
            )
        ec = data.get("early_collapse_ut2")
        if isinstance(ec, dict):
            lines.append(
                f"  UT2_trap     : lens={ec.get('lens')} op={ec.get('op')} -> verdict={ec.get('verdict')} | "
                f"scope={ec.get('recursion_scope') or 'sampled products only'}"
            )
            if ec["minimal_counterexample"] is not None:
                lines.append(f"  counterexample: {ec['minimal_counterexample']}")
            elif ec["observation_recursion_admissible"] is None:
                lines.append(f"  unverified product: {ec['first_unverified_product']}")
        rf = data.get("reassociation_fan_ut3")
        if isinstance(rf, dict):
            lines.append(
                f"  UT3_fan      : op={rf.get('op')} leaves={rf.get('leaves')} | C_(n-1)={rf.get('catalan_tree_count')} trees | "
                f"endpoints={rf.get('distinct_raw_endpoints')} | distinct_chords={rf.get('distinct_chord_traces')}"
            )
        rc = data.get("real_data_early_collapse")
        if isinstance(rc, dict):
            lines.append(
                f"  UT2_data     : verdict={rc.get('verdict')} | mode={rc.get('mode')}:{rc.get('step')} | "
                f"raw_then_obs={rc.get('raw_then_observe_value')} vs collapse_then_sum={rc.get('collapse_then_sum_value')} "
                f"(drift={rc.get('early_collapse_value_drift')}, ut1_exact={rc.get('ut1_telescoping_exact')})"
            )
            if rc.get("ut2_minimal_counterexample") is not None:
                lines.append(f"  UT2_witness  : {rc.get('ut2_minimal_counterexample')}")
        return "\n".join(lines)

    if cmd == "anti-mirror":
        if "order" in data and "offset" in data and "ordinal" in data and "others" in data:
            lines.append(f"  all_exact    : {data.get('all_exact')}")
            for op_key in ("order", "offset", "ordinal", "others"):
                op_d = data.get(op_key, {}) if isinstance(data.get(op_key), dict) else {}
                lines.append(f"  {op_key:<13s}: exact={op_d.get('exact')} | { {k: v for k, v in op_d.items() if k != 'exact'} }")
            return "\n".join(lines)
        if "mirror_drift_free" in data and "raw_observed_trace" in data:
            lines.append(
                f"  verdict      : {data.get('verdict')} | lens={data.get('lens')} (x0={data.get('x0')}, delta={data.get('delta')}) "
                f"| first_div={data.get('first_divergence_step')} | trapped_cycle={data.get('mirror_trapped_in_false_cycle')}"
            )
            lines.append(f"  raw_trace    : {data.get('raw_observed_trace')}")
            lines.append(f"  mirror_trace : {data.get('mirror_observed_trace')}")
            return "\n".join(lines)
        if "all_exact" in data:
            lines.append(f"  all_exact    : {data.get('all_exact')}")
            p1 = data.get("pillar_1_consensus_mirage", {})
            p1b = data.get("pillar_1_transverse_break", {})
            p2 = data.get("pillar_2_reflexive_echo_trap", {})
            p3 = data.get("pillar_3_vacuous_mirror_caught", {})
            p3b = data.get("pillar_3_separating_check_certified", {})
            lines.append(
                f"  P1 consensus : {p1.get('verdict')} ({p1.get('apparent_view_count')}->{p1.get('effective_basis_count')} basis, "
                f"blind={p1.get('total_shared_blind_pair_count')}) | transverse_break blind={p1b.get('total_shared_blind_pair_count')}"
            )
            lines.append(
                f"  P2 echo_drift: {p2.get('verdict')} (first_div={p2.get('first_divergence_step')}, trapped={p2.get('mirror_trapped_in_false_cycle')})"
            )
            lines.append(
                f"  P3 vacuity   : tautology={p3.get('verdict')} vs separator={p3b.get('verdict')}"
            )
        else:
            lines.append(
                f"  verdict      : {data.get('verdict')} | views={data.get('apparent_view_count')} -> "
                f"basis={data.get('effective_basis_count')} ({data.get('redundant_mirror_count')} downstream echoes)"
            )
            lines.append(
                f"  basis        : {data.get('minimal_independent_basis')} | shared_blind_pairs={data.get('total_shared_blind_pair_count')} "
                f"| skipped_addr={data.get('skipped_address_views')} | skipped_const={data.get('skipped_constant_views')}"
            )
        return "\n".join(lines)

    if cmd == "bitspace":
        if "discovered_modules" in data and "lean_inventory" in data:
            li = data.get("lean_inventory", {})
            lines.append(f"  all_exact    : {data.get('all_exact')}")
            lines.append(
                f"  package      : {data.get('module_count')} modules | {data.get('exported_symbol_count')} exports (broken={len(data.get('broken_exports', ()))}) | "
                f"closure_edges={data.get('closure_edge_count')} | suites={data.get('discovered_suite_count')}"
            )
            lines.append(
                f"  hygiene      : static_prose_eliminated={data.get('static_method_prose_eliminated')} | "
                f"host_path_leaks={len(data.get('host_path_leaks', ()))}"
            )
            lines.append(
                "  lean_kernel  : source harness unavailable" if li.get('theorem_count') is None else
                f"  lean_kernel  : {li['theorem_count']} named axiom checks in source (sorry tokens={li.get('sorry_count')})"
            )
            return "\n".join(lines)
        if "in_crossing_span" in data:
            lines.append(
                f"  crossing     : in_span={data.get('in_crossing_span')} | name={data.get('crossing_name')} | "
                f"code4={data.get('code4')} | formula={data.get('exact_formula')} | xor_linear={data.get('xor_linear')}"
            )
            if data.get("separating_witness") is not None:
                lines.append(f"  witness      : {data.get('separating_witness')}")
            return "\n".join(lines)
        if "best_layout_permutation" in data:
            lines.append(
                f"  verdict      : {data.get('verdict')} | perm={data.get('best_layout_permutation')} | "
                f"raw_mismatches={data.get('raw_mismatches')} -> residual_value_mismatches={data.get('residual_value_mismatches')}"
            )
            return "\n".join(lines)
        if "lcm_period" in data:
            lines.append(
                f"  phase        : dominant_pitch={data.get('dominant_pitch')} (exact_lock={data.get('exact_periodic_lock')}, "
                f"explained={data.get('dominant_explained_ratio')}) | LCM={data.get('lcm_period')} | wht_seq={data.get('wht_dominant_sequency')}"
            )
            return "\n".join(lines)
        if "dynamic_range_R" in data:
            lines.append(
                f"  crt_membrane : R={data.get('dynamic_range_R')} | status={data.get('status')} | "
                f"named_channel={data.get('named_channel')} | healed={data.get('healed_value')} (exact={data.get('exact_recovery')})"
            )
            return "\n".join(lines)
        lines.append(f"  all_exact    : {data.get('all_exact')}")
        for k_b in (
            "pure_bitwise_arithmetic_exact",
            "cyclic_eac_distinct_zeros_exact",
            "universal_16op_crossing_self_classification_exact",
            "dynamic_width_m_secded_exact",
            "swar_alignment_brent_xs3_exact",
            "emergent_mersenne_and_delta_stream_exact",
            "coprime_phase_and_layout_separation_exact",
            "rrns_crt_membrane_exact",
            "fixed_point_self_consistency_exact",
        ):
            if k_b in data:
                lines.append(f"  {k_b:<49s}: {data.get(k_b)}")
        pa = data.get("package_self_audit")
        if isinstance(pa, dict):
            lines.append(
                f"  self_audit   : all_exact={pa.get('all_exact')} | suites={pa.get('discovered_suite_count')} | "
                f"lean={pa.get('lean_inventory', {}).get('theorem_count')} | static_prose_gone={pa.get('static_method_prose_eliminated')}"
            )
        return "\n".join(lines)

    if cmd == "aha":
        lines.append(f"  mode         : {data.get('aha_mode', data.get('mode'))}")
        for key in (
            "aha_solution", "positive_root", "hidden_pole_x", "saturation_asymptote_y",
            "linearity_bias_error", "skm_closed_exact", "degree_pq", "rational_poles", "all_points_verified",
        ):
            if key in data and data[key] is not None:
                lines.append(f"  {key:<22s}: {data[key]}")
        return "\n".join(lines)

    if cmd == "timing-jitter":
        lines.extend(_timing_lines(data))
        return "\n".join(lines)

    if cmd in ("reveal", "multitool"):
        motion = data.get("unfolded_whole", data).get("motion_commutator_ledger", {})
        lines.extend(_timing_lines(motion.get("timing_observations", {})))
        if "timing_period_source" in motion:
            clock = {k[len("timing_"):]: v for k, v in motion.items() if k.startswith("timing_")}
            clock["mean_drift_per_step"] = motion["timing_mean_drift"]
            clock["un_cycle_slip_indices"] = motion["timing_un_slips"]
            lines.extend(_arrival_lines(clock))
        steps = data.get("steps")
        for step in steps if isinstance(steps, list) else [data]:
            if isinstance(step, dict) and step.get("blade") == "timing":
                if "detail" in step:
                    report = step["detail"]["timing_jitter"]
                else:
                    report = dict(step.get("timing_observations", {}))
                    for key, field in (("arrival_timing", "kept_primary"), ("lag_and_chiral_ring", "what_is_left"),
                                       ("lane8_untime", "what_is_gone_becoming_not")):
                        if step.get(field) is not None:
                            report[key] = step[field]
                lines.extend(_timing_lines(report))
        if cmd == "multitool" and len(lines) > 1:
            if data.get("blades_executed"):
                lines.append(f"  Executed: {', '.join(data['blades_executed'])}")
            if data.get("rounds_executed") is not None:
                lines.append(f"  Rounds: {data['rounds_executed']}. Fixed point: {data['fixpoint_reached']}.")
            if not steps or all(step.get("blade") in ("timing", "arena") for step in steps):
                return "\n".join(lines)

    if cmd in ("cowork", "reveal"):
        if cmd == "cowork":
            lines.extend(_timing_lines(data.get("timing_jitter", {})))
            lines.append(f"  mode         : {data.get('mode')}")
            lines.append(f"  handoffs     : {len(data.get('cowork_handoffs', []))} -> {data.get('cowork_handoffs')}")
            for k in data:
                if k == "timing_jitter":
                    lines.append(f"  Timing results: {', '.join(data[k])}")
                elif k not in ("mode", "cowork_handoffs"):
                    v = data[k]
                    if isinstance(v, dict):
                        brief = {sk: sv for sk, sv in v.items() if isinstance(sv, (bool, int, str)) and len(str(sv)) < 60}
                        lines.append(f"  {k}: {dict(list(brief.items())[:6])}")
            return "\n".join(lines)
        for k, v in data.items():
            if isinstance(v, dict):
                brief = {sk: sv for sk, sv in v.items() if isinstance(sv, (bool, int, str)) and len(str(sv)) < 60}
                lines.append(f"  {k}: {dict(list(brief.items())[:6])}")
        return "\n".join(lines)

    if cmd == "analyze":
        pkt = data.get("final_packet") if "final_packet" in data else (data.get("packet", {}) if isinstance(data.get("packet"), dict) else {})
        if "rounds" in data and "trace" in data:
            mods = [t.get("modality") for t in data.get("trace", []) if isinstance(t, dict)]
            lines.append(f"  closure_chain: rounds={data.get('rounds')} | converged={data.get('converged')} | modalities={mods}")
        else:
            lines.append(f"  modality     : {data.get('modality')} | faces={data.get('faces_used')}")
            lines.append(f"  carrier/state: carrier={data.get('carrier_kind')} | persistence={data.get('persistence')}")
        if isinstance(pkt, dict) and pkt:
            lines.append(
                f"  packet       : WHOLE={pkt.get('whole')} | FOR={pkt.get('FOR_view')} | "
                f"AFT={pkt.get('AFT_lift')} | UN={pkt.get('UN_residual')} | "
                f"double_entry={pkt.get('double_entry_verified')}"
            )
            if pkt.get("interval_cert") is not None:
                lines.append(f"  interval_cert: {pkt.get('interval_cert')}")
            if pkt.get("next_cut"):
                lines.append(f"  next_cut     : {pkt.get('next_cut')}")
            if pkt.get("minimal_discriminator"):
                lines.append(f"  discriminator: {pkt.get('minimal_discriminator')}")
        return "\n".join(lines)

    if cmd == "silicon":
        lines.append(f"  all_exact    : {data.get('all_exact')}")
        cb = data.get("carrier_bias", {}) if isinstance(data.get("carrier_bias"), dict) else {}
        if cb:
            lines.append(
                f"  carrier_bias : rec={cb.get('recommended_carrier')} | "
                f"sample exponent-bit flip error={cb.get('max_exponent_flip_error')} (absolute at zero), Wind13 error={cb.get('max_wind13_rel_error')}"
            )
        w13 = data.get("wind13_row", {}) if isinstance(data.get("wind13_row"), dict) else {}
        if w13:
            lines.append(f"  wind13_row   : exact={w13.get('roundtrip_bit_exact')} | span32_rejected={w13.get('span32_overflow_rejected')}")
        sd = data.get("secded_inplace", {}) if isinstance(data.get("secded_inplace"), dict) else {}
        if sd:
            lines.append(f"  secded_16bpw : all_exact={sd.get('all_exact')} | triples={sd.get('triple_words_detected')} | crc_ok={sd.get('partner_crc_twin_rejected')}")
        gf = data.get("gf16_zero_byte_ecc", {}) if isinstance(data.get("gf16_zero_byte_ecc"), dict) else {}
        if gf:
            lines.append(f"  gf16_ecc     : 2err_ok={gf.get('2_nibble_corrected')} | 3err_flagged={gf.get('3_nibble_uncorrectable_flagged')}")
        jg = data.get("jewel_gemv", {}) if isinstance(data.get("jewel_gemv"), dict) else {}
        if jg:
            lines.append(f"  jewel_gemv   : winner_ok={jg.get('winner_matches_exact')} | early_exited={jg.get('early_exited')} ({jg.get('tiers_executed')}/{jg.get('total_tiers')})")
        ts = data.get("mersenne_tess", {}) if isinstance(data.get("mersenne_tess"), dict) else {}
        if ts:
            lines.append(f"  mersenne_m61 : tamper_indices={ts.get('tamper_indices')}")
        sf = data.get("safetensors_scanner", {}) if isinstance(data.get("safetensors_scanner"), dict) else {}
        if sf:
            hit = sf.get("hit", {}) if isinstance(sf.get("hit"), dict) else {}
            lines.append(f"  safetensors  : hit={hit.get('found')} shape={hit.get('shape')} | miss_found={sf.get('miss_found')}")
        bc = data.get("bounded_context_4face", {}) if isinstance(data.get("bounded_context_4face"), dict) else {}
        if bc:
            lines.append(f"  4face_bce    : all_exact={bc.get('all_exact')}")
        return "\n".join(lines)

    if cmd == "lean-verify":
        lines.append(f"  status       : {data.get('status')} | theorem_axiom_checks={data.get('theorem_axiom_checks')}")
        lines.append(f"  verdict      : {data.get('verdict')}")
        lines.append(f"  lean_dir     : {data.get('lean_dir')}")
        return "\n".join(lines)

    if cmd == "showcase":
        lines.append(f"  all_exact    : {data.get('all_exact')}")
        ua = data.get("unified_analyze_samples", {}) if isinstance(data.get("unified_analyze_samples"), dict) else {}
        for name_s, item_s in ua.items():
            if isinstance(item_s, dict):
                lines.append(
                    f"  {name_s:<21s}: carrier={item_s.get('carrier_kind'):<7s} "
                    f"state={item_s.get('persistence'):<12s} exact={item_s.get('double_entry_verified')}"
                )
        return "\n".join(lines)

    # Generic concise summary fallback for all remaining commands
    for k, v in data.items():
        if isinstance(v, dict):
            brief = {sk: sv for sk, sv in v.items() if isinstance(sv, (bool, int, str)) and len(str(sv)) < 60}
            lines.append(f"  {k}: {dict(list(brief.items())[:6]) if brief else list(v.keys())[:6]}")
        elif isinstance(v, list):
            lines.append(f"  {k}: list[{len(v)}] {v[:4]}")
        else:
            lines.append(f"  {k}: {v}")
    return "\n".join(lines)


def _run_lean_verify() -> dict[str, Any]:
    """Build and verify the Lean 4 `PRCTOne` formal kernel under `<repo>/lean`."""
    lean_dir = Path(__file__).resolve().parent.parent / "lean"
    if not lean_dir.is_dir():
        raise PRCTInputError(f"Lean project directory not found: {lean_dir}")
    candidate_bins: list[str] = []
    tc_file = lean_dir / "lean-toolchain"
    if tc_file.is_file():
        tc = tc_file.read_text(encoding="utf-8").strip().replace("/", "--").replace(":", "---")
        tc_bin = Path.home() / ".elan" / "toolchains" / tc / "bin"
        if (tc_bin / "lake").is_file():
            candidate_bins.append(str(tc_bin))
    default_tc = Path.home() / ".elan" / "toolchains" / "leanprover--lean4---v4.36.0" / "bin"
    if (default_tc / "lake").is_file() and str(default_tc) not in candidate_bins:
        candidate_bins.append(str(default_tc))
    env = dict(os.environ)
    if candidate_bins:
        env["PATH"] = os.pathsep.join(candidate_bins + ([env["PATH"]] if env.get("PATH") else []))
    lake_bin = shutil.which("lake", path=env.get("PATH"))
    if not lake_bin:
        return {
            "status": "MISSING_TOOLCHAIN",
            "all_exact": False,
            "lean_dir": str(lean_dir),
            "theorem_axiom_checks": 0,
            "verdict": "No working `lake` binary found on PATH or in ~/.elan/toolchains",
        }
    import time
    import math
    stages = (("build",), ("exe", "check"), ("env", "lean", "Main.lean"))
    runs, timings = [], []
    for stage in stages:
        key = "PRCT_LEAN_" + stage[0].upper() + "_SECONDS"
        try:
            budget = float(env.get(key, "180"))
            if not math.isfinite(budget) or budget <= 0:
                raise ValueError
        except ValueError:
            raise PRCTInputError(f"{key} requires a finite positive number of seconds")
        start = time.monotonic()
        try:
            result = subprocess.run([lake_bin, *stage], cwd=str(lean_dir), env=env,
                                    capture_output=True, text=True, timeout=budget)
        except subprocess.TimeoutExpired as exc:
            def partial_text(stream):
                # TimeoutExpired can contain bytes even with text=True. A timeout
                # can also interrupt a UTF-8 character between its bytes.
                return stream.decode("utf-8", errors="backslashreplace") if isinstance(stream, bytes) else stream or ""

            failed = [entry for entry in timings if entry["returncode"] != 0]
            verdict = (f"{stage} interrupted after {failed[0]['stage']} failed."
                       if failed else f"{stage} interrupted. No final proof report.")
            return {"status": "FAILED" if failed else "INCOMPLETE", "all_exact": False, "lean_dir": str(lean_dir),
                    "finished": timings, "interrupted": stage, "budget_seconds": budget,
                    "elapsed_seconds": time.monotonic()-start,
                    "partial_stdout": partial_text(exc.stdout), "partial_stderr": partial_text(exc.stderr),
                    "verdict": verdict}
        timings.append({"stage":stage, "seconds":time.monotonic()-start,
                        "budget_seconds":budget, "returncode":result.returncode})
        if result.returncode:
            timings[-1].update(stdout=result.stdout, stderr=result.stderr)
        runs.append(result)
    b_res, c_res, direct = runs
    combined = "\n".join([b_res.stdout, b_res.stderr, c_res.stdout, c_res.stderr,
                          direct.stdout, direct.stderr])
    evidence = _lean_evidence((lean_dir / "Main.lean").read_text(encoding="utf-8"), direct.stdout)
    c_lines = [ln.strip() for ln in c_res.stdout.splitlines() if ln.strip()]
    verdict_lines = [ln for ln in c_lines if "PRCTOne kernel:" in ln]
    verdict = verdict_lines[-1] if verdict_lines else (c_lines[-1] if c_lines else "")
    no_sorry = ("sorryAx" not in combined) and ("uses 'sorry'" not in combined)
    ok = b_res.returncode == c_res.returncode == direct.returncode == 0 and no_sorry and evidence["complete"]
    if not ok:
        if failed_stages := [entry["stage"][0] for entry in timings if entry["returncode"]]:
            verdict = "Lean stage failed: " + ", ".join(failed_stages)
        elif evidence["missing"]:
            verdict = "Missing theorem evidence: " + ", ".join(evidence["missing"])
        elif not no_sorry:
            verdict = "Lean reported a sorry dependency."
        else:
            verdict = "Named declarations, dependencies or audit counts disagree."
    return {
        "status": "ALL_PASS" if ok else "FAILED",
        "all_exact": ok,
        "lean_dir": str(lean_dir),
        "lake_bin": lake_bin,
        "finished": timings,
        "build_returncode": b_res.returncode,
        "check_returncode": c_res.returncode,
        "direct_returncode": direct.returncode,
        "theorem_axiom_checks": len(evidence["lines"]),
        "no_sorry_confirmed": ok,
        "missing_declarations": evidence["missing"],
        "verdict": verdict,
        "axiom_lines": evidence["lines"],
    }


_EMIT_MODE_CTX: ContextVar[tuple[bool, Optional[str]]] = ContextVar("_EMIT_MODE_CTX", default=(False, None))


# The public proof guide promises these individual reports. Read the actual
# requests separately: substituting a different valid theorem can keep every
# count and every exit status unchanged.
_NAMED_AXIOM_REPORTS = frozenset("PRCTOne." + n for n in """
    packet_additive_recompose packet_xor_recompose lens844_section_shift_recompose
    packet_chain_two_step closure_k_step_conservation defect_product_two_step
    polarized_pair_consistent_iff_eq hamming7_pos_and_hallucinates_witness
    modNot_involutive modNot_16_eq_xor modNot_24_neq_xor31
    collatz_commutator_identity collatz_q1_unique_commuting collatz_q3_obstruction_witness
    wind13_roundtrip_exact wind13_span32_overflow_aliases wind13_tiered_split_exact
    partnerLsb_top14_disjoint secded_single_flip_recover secded16_single_bit_heal_exact
    secded16_double_bit_rejected gf16_cube_table_exact gf16_triple_cube_non_aliasing
    rm844_all_ones_dark_kernel hamming7_dark_flip_xor1 hamming7_all_ones_blind
    mersenne_fold_step_mod rotateLeft_xor_distrib epoch844_two_byte_random_access puncture844_syn7_law
    interval_add_sound interval_strict_separation_sound interval_ambiguous_witness_exists
    adjDiffs_telescopes barycentric_eviction_exact_conservation triangle_potential_gauge_invariance
    cographic_fault_zero_smear_cycle cographic_clean_edge_zero_smear base_shear_pointwise_cancel
    linear_mod_obstruction torsion_2x4y_1_split unimodular_det_recover_identity
    simpson_impossible_under_equal_mix charig_kidney_stones_simpson_reversal
    theorem_T_positivity_transfer theorem_T_witness_transfer v4_completeness v4_quadratic_syzygy
    gram_3cycle_factorization miss_single_word_xor_recover inv_down_odd_exact
    ut1_tree_root_telescoping ut2_congruence_necessary ut2_congruence_sufficient
    ut2_homomorphism_always_congruence ut3_reassociation_displacement ut4_dynamic_self_feedback_telescoping
    ut6_window7_complement_blind ut6_window7_xor_linear ut7_or_and_duality_window7 ut7_add_counterexample_ut2_fails
    ut8b_dyadic_spectral_gap_multiplicative c09_relative_striping_polarity_flip_invariant
    cartographic_window_flux_symmetric cartographic_window_flux_oriented downstream_consensus_cannot_split_kernel
    transverse_view_breaks_mirror mirror_roundtrip_zero_drift_if_congruent vacuous_check_cannot_separate
    ordinal_address_trivially_refines_all bitspace_crossing_or_eq_xor_xor_and
    bitspace_delta_stream_zero_iff_eq bitspace_eac_complement_involution bitspace_alignment_absorbs_carry
    release_observability silent_return junction_power
""".split())


def _lean_evidence(harness: str, output: str) -> dict[str, Any]:
    """Match names, multiplicities and dependencies in direct Lean output."""
    from .bitspace import _lean_code_text
    harness = _lean_code_text(harness)
    name = r"(PRCTOne[.][A-Za-z0-9_']+)"
    expected = Counter(re.findall(r"^[ \t]*#print[ \t]+axioms[ \t]+" + name + r"[ \t]*$", harness, re.M))
    observed = Counter()
    lines = []
    approved = True
    for line in output.splitlines():
        match = re.fullmatch("'" + name + r"' (?:does not depend on any axioms|depends on axioms: \[([^\]]*)\])", line)
        if match:
            lines.append(line)
            observed[match[1]] += 1
            if match[2]:
                approved &= set(match[2].split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}
    scopes = re.findall(r"^Checked dependencies of (\d+) PRCTOne theorems$", output, re.M)
    extra = ("transport_negation_iff", "all_source_exclusions_iff",
             "relative_parity_iff", "mixed_refinement", "shared_loss_iff",
             "replay_residual", "carry_return",
             "joint_exclusion", "transfer_collision", "transfer_obstruction",
             "two_scene_eversion_armature", "hInfFold_xor_linear",
             "hInfFold_or_and_duality", "hInfFold_complement_shift",
             "hInfWindow_complement_blind_of_zero",
             "hInfWindow_add_breaks_ut2_all_widths",
             "shared_reference", "junction_contrast")
    declared = Counter(re.findall(r"^[ \t]*#check[ \t]+" + name + r"[ \t]*$", harness, re.M))
    headers = Counter(re.findall(r"^" + name + r" (?=[({])", output, re.M))
    required = Counter("PRCTOne." + n for n in extra)
    inventories = re.findall(r"^Audited top-level theorems: (.+)$", output, re.M)
    audited = inventories[0].split() if len(inventories) == 1 else []
    promised = _NAMED_AXIOM_REPORTS | required.keys()
    missing = ((_NAMED_AXIOM_REPORTS - (expected.keys() & observed.keys()))
               | (required.keys() - (declared.keys() & headers.keys()))
               | (promised - set(audited)))
    complete = (approved and expected == observed == Counter(_NAMED_AXIOM_REPORTS)
                and not missing and len(audited) == len(set(audited))
                and len(scopes) == 1 and int(scopes[0]) >= len(audited)
                and declared == required == headers)
    return {"complete": complete, "missing": sorted(missing), "lines": lines}


def _emit(
    payload: Any,
    as_json: bool = True,
    *,
    summary: Optional[bool] = None,
    cmd: Optional[str] = None,
) -> None:
    """Print `payload` to stdout as indented JSON (default), compact `--summary`, or plain text."""
    ctx_sum, ctx_cmd = _EMIT_MODE_CTX.get()
    use_summary = ctx_sum if summary is None else summary
    use_cmd = ctx_cmd if cmd is None else cmd
    if use_summary:
        print(_format_summary(use_cmd, _json_safe(payload)))
    elif as_json:
        print(json.dumps(_json_safe(payload), indent=2))
    else:
        print(payload)


def _print_welcome_guide() -> None:
    """Print an approachable 1-screen guide surfacing quick demos and everyday commands."""
    print(
        "Exact Residuals — keep exact remainders alongside every estimate (zero dependencies)\n"
        "\n"
        "Try one in 5 seconds:\n"
        "  exact-residuals timing-jitter --ticks 0,100,300,400,565 --jitter-bound 50 --summary\n"
        "      Can the last error repeat? Try again with --period 150.\n"
        "  exact-residuals solve \"2x + 4y = 1; 6y = 6\"                         # R/Q succeeds; Z blocked at mod 2\n"
        "  exact-residuals inspect \"[[0,1,3],[1,3,7],[0,2,7],[2,3,8],[1,2,4]]\"  # two possible repairs: edge 1 or 3\n"
        "  exact-residuals weights --demo                                       # bit-exact BF16 pack + SECDED healing\n"
        "  exact-residuals causal study.csv -t drug -o outcome                  # Simpson reversal & XOR confounder scan\n"
        "\n"
        "Commands (`--explain` for full method+witness; `--json` for JSON; `--domain {auto,plain,ml,data,signal,systems,physics,prct}`):\n"
        "  inspect <input>         Inspect CSV/JSON/.safetensors/.safetensors.index.json, graphs, equations, or tensors\n"
        "  compare <left> <right>  Locate table rule breaks, byte-level file tampering, or directory diffs\n"
        "  solve \"<eq1; eq2>\"      Solve linear systems over both Q and Z (catching integer mod-d torsion)\n"
        "  causal <csv> -t X -o Y  Detect Simpson reversals & pairwise XOR confounders with exact P(Y | do(X))\n"
        "  weights [target]        Bit-exact Wind13 BF16 compression, partner-LSB SECDED healing, .safetensors scan\n"
        "  report [--map|--serve]  Launch interactive local UI (`--serve`), HTML explorer, or concept map (`--map`)\n"
        "  verify [--lean|--ecosystem]  Run 101 Python suites, Lean 4 dependency checks, or benchmarks\n"
        "  capabilities            Browse all 8 capability pillars & domain mappings (add `--help` for specialist solvers)\n"
        "  ecosystem [--discover]  Discover & cross-verify sibling repos (AXIOMS, kernels, dossiers, prism)\n"
    )


_CLI_EPILOG = """Specialist Solvers & Engines (directly runnable with `<cmd> --help` or `inspect '<json>'`):
  Graphs, Topology, Transfer & Spectral Poles:
    holonomy-mesh      Exact Hodge-Helmholtz, 0-smear cographic cut faults & edge bounds
    inspect <json>     Also auto-routes simplicial Z-torsion/cup, persistent homology, Pauli stabilizers,
                       Tutte polynomials, tropical cycle-means, Q-LLL, Theorem T transfer, Gram loops, V4, Collatz 2-adic inverse
    aha                Inline Egyptian heap, projective Mobius 3-trial & Thiele poles
    perspective        Flat-view stretch/curl, blind rings, equipoise, Hankel, seam discriminant & tessellation
    tessellate         Unbounded nonsymmetric tessellation (UT0-UT8b), Q160 atlas, asymmetric windows & m-way striping
    anti-mirror        Anti-Hall-of-Mirrors: downstream consensus mirage detector, reflexive echo drift & vacuous check gate
    bitspace           Pure-bitwise playdough algebra, 16-op crossing lens, dynamic SEC-DED, emergent Mersenne, phase/layout, RRNS CRT & live AST self-audit
    cyclotomic-shear   O(m) periodic base-shear recovery & Dirichlet Green's carry kernel
    timing-jitter      Arrival jitter, 8-lane cycle slips, carry wander & lag-flush control
    postlinear         Mobius/Thiele/power, 2-jet curl, SO(3,Q) holonomy & tropical creases

  Tables, Joins, Discrete Codes & Streams:
    synthesize-scene   Minimal hitting-set probes, forbidden partial tuples & guarded certainty
    repair-views       Detect spurious partial-view joins & compute irredundant view repairs
    reciprocal-match   Exact Reciprocal Kernel Theorem ker(f) == ker(g) correspondence check
    wrap-cleave        Wrap lossy quantizers/truncators into injective Hol_{(a,b)} pairs
    analyze-residuals  Exact Z/Q residual centering, confluent jets, rational poles & Schur split
    automaton-256      256-mode H-automaton, Klein-4, RM(3,3) & 1.000x [8,4,4] EpochInverse codec
    automaton-4096     4,096-state phase space, inode bit-router & Golay [24,12,8]

  Unified Closure, Research & Reference:
    analyze            Unified Push/Pop closure analyzer (use `--close` for iterative fixpoint)
    multitool          Run or chain any of the 21 computational blades (`alias: swiss`)
    cowork             Closed-loop multi-subsystem auto-routing pipeline
    reveal             Sequential exclusion-to-fixpoint payload unfolding
    showcase           End-to-end showcase across all 4 Faces, AXIOMS bridges & Collatz
    silicon            Run Wind13, 16.0 bpw SECDED, GF(16), Jewel GEMV & BCE
    vision / appose    Multi-eye spatial QEC / Collatz 10-operator scene & apposed remainders
    engines            Spectral flux, 3-modulus reciprocity, Fano extension & calibration
    ecosystem          Discover & cross-verify optional companion repos (AXIOMS, kernels, cards, prism, assemble)
    glossary / catalog Cross-field vocabulary map (47 terms) & Four-Face architecture catalog
"""


def _group_or_outcome_value(text: str) -> Any:
    value = json.loads(text)
    if value is None or isinstance(value, (list, dict)):
        raise argparse.ArgumentTypeError("use a JSON string, number or boolean")
    return value


def build_parser(*, show_all: bool = False) -> argparse.ArgumentParser:
    """Construct CLI `ArgumentParser` with primary workflows plus organized grouped solver discovery."""
    def _h(text: str) -> str:
        return text if show_all else argparse.SUPPRESS

    def _lsub(name: str, text: str) -> argparse.ArgumentParser:
        return sub.add_parser(name, **({"help": text} if show_all else {}))

    domain_choices = ("auto", *PRCT_DOMAIN_PROFILES.keys())

    def _add_domain_arg(sp: argparse.ArgumentParser, default: str = "auto") -> None:
        sp.add_argument(
            "--domain",
            default=default,
            choices=domain_choices,
            help="Terminology lens: auto (infer from input), plain, ml, data, signal, systems, physics, or prct",
        )

    p = argparse.ArgumentParser(
        prog="exact-residuals",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description="Exact Residuals (`exact-residuals` / `relative_perspectives`): exact Z/Q diagnostics, causality, integer torsion & lossless BF16 weights (zero dependencies)",
        epilog=_CLI_EPILOG,
    )
    p.add_argument("--help-all", action="store_true", help="Expand full argparse option listings for all specialist subcommands")
    p.add_argument("--self-test", action="store_true", help=_h("Run all 101 verification suites (each with failing twins, plus Suite 72 showcase illustrations and Suite 74 bookkeeping checks)"))
    p.add_argument("--json", action="store_true", help=_h("Emit machine-readable JSON for --self-test"))
    p.add_argument("--summary", action="store_true", help=_h("Print concise summary verdict for legacy JSON commands"))
    sub = p.add_subparsers(
        dest="cmd",
        metavar="{inspect,compare,solve,causal,weights,capabilities,verify,report,...}" if not show_all else None,
    )

    # --- Everyday & discovery front door ---
    s_in = sub.add_parser("inspect", help="Inspect ANY file, directory, repo (.csv/.json/.safetensors/.bin), equations, graphs, or floats/weights")
    s_in.add_argument("input", nargs="*", default=None, help="File(s), directory, JSON literal, equations, numbers, or 'collatz'")
    s_in.add_argument("--target", default=None, help="Target column name for CSV/table rule & confounder audit")
    s_in.add_argument("--bounds", default=None, help="Comma-separated or JSON physical edge bounds for graphs")
    s_in.add_argument("--threshold", default=None, help="Optional threshold for certified interval check")
    s_in.add_argument("--close", action="store_true", help="Run iterative ClosureEngine.close() fixpoint chain")
    s_in.add_argument("--stream", action="store_true",
                      help="Stream tables or binary files. For JSONL, collect field names across the selected rows, "
                           "then count key conflicts. The default target is the last field of the first nonempty object.")
    s_in.add_argument("--strict", action="store_true", help="Exit with code 1 when incompatible residuals or file errors are found")
    s_in.add_argument("--explain", action="store_true", help="Show full glass-box method, blind spots, hand-check witness & untruncated answer")
    _add_domain_arg(s_in)
    s_in.add_argument("--json", action="store_true", default=False, help="Emit raw JSON instead of plain-English output")

    s_cmp = sub.add_parser("compare", help="Compare two tables (rule breaks), binary files (corrupted byte offsets), .safetensors, or directory trees")
    s_cmp.add_argument("left", help="Baseline CSV/JSON/file/bytes/text/directory")
    s_cmp.add_argument("right", help="Expanded CSV/JSON or suspect file/bytes/text/directory")
    s_cmp.add_argument("--key", default=None, help="Comma-separated key columns for table comparison")
    s_cmp.add_argument("--target", default=None, help="Target column for table comparison")
    s_cmp.add_argument("--explain", action="store_true", help="Show full glass-box method, blind spots, hand-check witness & untruncated answer")
    _add_domain_arg(s_cmp)
    s_cmp.add_argument("--json", action="store_true", default=False, help="Emit raw JSON")

    s_slv = sub.add_parser("solve", help="Solve linear systems over BOTH Q and Z (catching integer mod-d torsion traps)")
    s_slv.add_argument("problem", nargs="+", help="Equation string(s) e.g. '2x + 4y = 1; 6y = 6' or JSON matrix A")
    s_slv.add_argument("--rhs", default=None, help="Optional comma-separated or JSON RHS vector when passing matrix A")
    s_slv.add_argument("--explain", action="store_true", help="Show full glass-box method, blind spots, hand-check witness & untruncated answer")
    _add_domain_arg(s_slv)
    s_slv.add_argument("--json", action="store_true", default=False, help="Emit raw JSON")

    s_cz = sub.add_parser("causal", help="Compare pooled and standardized rates and flag Simpson reversals")
    s_cz.add_argument("source", help="CSV, TSV, JSON, or JSONL path or inline data")
    s_cz.add_argument("-t", "--treatment", required=True, help="Treatment column name")
    s_cz.add_argument("-o", "--outcome", required=True, help="Outcome column name")
    s_cz.add_argument("-c", "--confounder", default=None, help="Optional confounder column(s); omit to scan all columns")
    for flag in ("treatment-value", "control-value", "outcome-value"):
        s_cz.add_argument("--" + flag, type=_group_or_outcome_value, metavar="JSON",
                          help='Observed value as a JSON scalar, e.g. 1, true, or \'"A"\'')
    s_cz.add_argument("--explain", action="store_true", help="Show full glass-box method, blind spots, hand-check witness & untruncated answer")
    _add_domain_arg(s_cz)
    s_cz.add_argument("--json", action="store_true", default=False, help="Emit raw JSON")

    s_wt = sub.add_parser("weights", help="Measure bit-exact BF16 packing, demonstrate in-place fault repair, or inspect .safetensors")
    s_wt.add_argument("target", nargs="*", default=None, help=".safetensors / .safetensors.index.json path(s), or floats/hex words")
    s_wt.add_argument("--tensor", default=None, help="Optional tensor name inside .safetensors checkpoint")
    s_wt.add_argument("--u16", action="store_true", help="Treat integer inputs as raw BF16 uint16 codes")
    s_wt.add_argument("--demo", action="store_true", help="Run full Wind13 + 16.0 bpw SECDED + Interval GEMV demonstration")
    s_wt.add_argument("--strict", action="store_true", help="Exit with code 1 on incompatible tensor or checksum errors")
    s_wt.add_argument("--explain", action="store_true", help="Show full glass-box method, blind spots, hand-check witness & untruncated answer")
    _add_domain_arg(s_wt)
    s_wt.add_argument("--json", action="store_true", default=False, help="Emit raw JSON")

    s_cap = sub.add_parser("capabilities", help="Show the full 8-pillar capability catalog across Python API & CLI commands")
    s_cap.add_argument("--json", action="store_true", default=False, help="Emit raw JSON")

    s_vr = sub.add_parser("verify", help="Run all 101 Python suites, Lean 4 dependency checks, benchmarks, or optional companion checks")
    s_vr.add_argument("--python", action="store_true", help="Run only the Python exact Z/Q verification suites")
    s_vr.add_argument("--lean", action="store_true", help="Run only the Lean 4 PRCTOne proof check")
    s_vr.add_argument("--benchmarks", action="store_true", help="Run UC Berkeley 1973, Charig 1986 & sharded BF16 benchmark suite")
    s_vr.add_argument("--ecosystem", action="store_true", help="Run bidirectional verification against available companion repos")
    s_vr.add_argument("--all", action="store_true", help="Run Python + Lean 4 (+ benchmarks/ecosystem if requested)")
    s_vr.add_argument("--json", action="store_true", default=False, help="Emit raw JSON")

    s_eco = sub.add_parser("ecosystem", help="Discover and cross-verify optional sibling repos (AXIOMS, dossiers, kernels, cards, prism, assemble)")
    s_eco.add_argument("--discover", action="store_true", help="Probe companion paths without executing cross-checks")
    s_eco.add_argument("--sibling", action="append", default=None, help="Limit audit to specific companion key(s)")
    s_eco.add_argument("--json", action="store_true", default=False, help="Emit raw JSON")

    s_rp = sub.add_parser("report", help="Show naive-vs-exact trap lessons, cross-domain concept map, export HTML, or serve UI")
    s_rp.add_argument("--out", default=None, help="Output HTML path (e.g. report.html)")
    s_rp.add_argument("--input", default=None, help="Optional file/expression/data to inspect inside the HTML report")
    s_rp.add_argument("--showcase", action="store_true", help="Print the 7 concrete trap-prevention headlines")
    s_rp.add_argument("--map", nargs="?", const="", default=None, help="Show cross-domain concept alignment table across all 7 domains (optional concept filter)")
    s_rp.add_argument("--full", action="store_true", help="Show all 7 domains in full detail when using `--map` without a filter")
    s_rp.add_argument("--serve", action="store_true", help="Serve the live interactive HTML5 + JSON API explorer on localhost")
    s_rp.add_argument("--port", type=int, default=8765, help="Port for --serve (default 8765; 0 picks a free port)")
    s_rp.add_argument("--no-open", action="store_true", help="Do not automatically open a browser tab when using --serve")
    _add_domain_arg(s_rp)
    s_rp.add_argument("--json", action="store_true", default=False, help="Emit raw JSON")

    # --- Legacy & expert subcommands (hidden from default `--help`, visible with `--help-all`) ---
    s_st = _lsub("self-test", "Run all 101 verification suites (failing twins, plus Suite 72 illustrations and Suite 74 bookkeeping checks)")
    s_st.add_argument("--json", action="store_true")

    s_an = _lsub("analyze", "Legacy Push/Pop analyzer over any file, JSON, graph, table, equation, BF16, ECC, AXIOMS, or Collatz")
    s_an.add_argument("input", nargs="?", default="collatz", help="File path, JSON literal, equation, numbers, or 'collatz'")
    s_an.add_argument("--carrier-hint", default=None, choices=["ORDERED", "PARITY", "MIXED"])
    s_an.add_argument("--modulus", type=int, default=None)
    s_an.add_argument("--close", action="store_true", help="Run iterative ClosureEngine.close() fixpoint chain")
    s_an.add_argument("--json", action="store_true", default=True)

    s_si = _lsub("silicon", "Run all hardware/silicon zero-dependency engines + Carrier-Bias Gate")
    s_si.add_argument("--b16-bytes", default=None, help="Optional comma-separated high bytes (hex/int) for Carrier-Bias audit")
    s_si.add_argument("--json", action="store_true", default=True)

    s_sh = _lsub("showcase", "Run end-to-end showcase across exact algebra, AXIOMS bridges, BF16/coding engines, and Collatz dissolution")
    s_sh.add_argument("--json", action="store_true", default=True)

    s_lv = _lsub("lean-verify", "Build and verify the Lean 4 PRCTOne formal proof kernel (zero sorry)")
    s_lv.add_argument("--json", action="store_true", default=True)

    s_gl = _lsub("glossary", "Cross-field vocabulary table across ML, Signal, Databases & Physics")
    s_gl.add_argument("query", nargs="?", default=None, help="Optional positional term/keyword to search")
    s_gl.add_argument("--term", default=None, help="Optional term or keyword flag (omit both to list all 47)")
    _add_domain_arg(s_gl)
    s_gl.add_argument("--text", action="store_true", help="Print plain-English multi-line breakdown instead of JSON")
    s_gl.add_argument("--json", action="store_true", default=True)

    s_cat = _lsub("catalog", "Inspect the Four-Face architecture map & symbol disambiguation tables")
    s_cat.add_argument("--face", "--frame", dest="face", choices=list(PRCT_FOUR_FACES.keys()), default=None)
    s_cat.add_argument("--disambiguate", choices=list(PRCT_DISAMBIGUATIONS.keys()) + ["all"], default="all")
    s_cat.add_argument("--json", action="store_true", default=True)

    s_syn = _lsub("synthesize-scene", "Analyze any CSV/TSV/JSON/bytes table: roles, minimal probes, forbidden tuples & certainty")
    s_syn.add_argument("input", help="File path, JSON literal, or '-' for stdin")
    s_syn.add_argument("--format", default="auto", choices=["auto", "csv", "tsv", "json", "jsonl", "lines", "bytes"])
    s_syn.add_argument("--target", default=None, help="Target column for probe planning & guarded target certainty")
    s_syn.add_argument("--known", default="", help="Comma-separated known columns")
    s_syn.add_argument("--pins", default="", help="Comma-separated COL=VAL conditioning assignments")
    s_syn.add_argument("--anchor", type=int, default=0, help="Anchor row index for disagreement poset")
    s_syn.add_argument("--nkots", action="store_true", help="Compute minimal forbidden partial assignments (small schemas)")
    s_syn.add_argument("--cleave-continuous", default=None, help="Quantum step P/Q to losslessly cleave continuous features")
    s_syn.add_argument("--decompose-laws", action="store_true", help="Factor binary table into Horn + F_2 parity + minimal forbidden rules")
    s_syn.add_argument("--json", action="store_true", default=True)

    s_res = _lsub("analyze-residuals", "Exact Z/Q residual centering, outlier weights, confluent jets, rational poles & Schur split")
    s_res.add_argument("numbers", help="Comma-separated numbers/fractions or file path")
    s_res.add_argument("--cov", default=None, help="Optional JSON covariance matrix path")
    s_res.add_argument("--summary-p", default=None, help="Optional JSON summary projection matrix P path")
    s_res.add_argument("--x-nodes", default=None, help="Optional irregular/coalescing x-node coordinates")
    s_res.add_argument("--rational-pq", default=None, help="Optional P,Q rational Cauchy-Jacobi degrees")
    s_res.add_argument("--json", action="store_true", default=True)

    s_wc = _lsub("wrap-cleave", "Wrap any lossy quantizer/truncator into lossless Hol_{(a,b)}")
    s_wc.add_argument("numbers", help="Comma-separated numbers/fractions or file path")
    s_wc.add_argument("--mode", default="quantize", choices=["quantize", "round", "truncate", "rebin"])
    s_wc.add_argument("--step", default="1/2", help="Step/quantum size as int or exact p/q")
    s_wc.add_argument("--json", action="store_true", default=True)

    s_hm = _lsub("holonomy-mesh", "Exact rational Hodge-Helmholtz, sparse cut fault decoding, edge-bound checks & carry cycles")
    s_hm.add_argument("--num-vertices", type=int, default=None)
    s_hm.add_argument("--edges", default=None, help="JSON list/file of [u, v, reading] edges with integer vertex indices")
    s_hm.add_argument("--edge-bounds", default=None, help="Optional comma-separated or JSON list of physical edge length/latency bounds L_e")
    s_hm.add_argument("--locate-faults", action="store_true", help="Run zero-smear sparse cographic cut-distance fault decoder")
    s_hm.add_argument("--max-faults", type=int, default=2)
    s_hm.add_argument("--noise", help="Exact absolute error bound per retained reading (integer or p/q)")
    s_hm.add_argument("--trusted", help="JSON list of independent [u,v,reading,radius] checks. Without --noise, only these checks bound the potentials.")
    s_hm.add_argument("--tau", default=None, help="Comma-separated functional carry targets")
    s_hm.add_argument("--multipliers", default=None)
    s_hm.add_argument("--defects", default=None)
    s_hm.add_argument("--json", action="store_true", default=True)

    s_rm = _lsub("reciprocal-match", "Test Planetary Reciprocal Kernel Theorem ker(f)==ker(g)")
    s_rm.add_argument("left", help="CSV/JSON/comma-list for observer f")
    s_rm.add_argument("right", help="CSV/JSON/comma-list for observer g")
    s_rm.add_argument("--col-a", default=None)
    s_rm.add_argument("--col-b", default=None)
    s_rm.add_argument("--json", action="store_true", default=True)

    s_rv = _lsub("repair-views", "Detect spurious partial-view joins & compute irredundant repair")
    s_rv.add_argument("table", help="CSV/TSV/JSON table path")
    s_rv.add_argument("--views", required=True, help="JSON mapping or path {view_name: [cols...]}")
    s_rv.add_argument("--max-arity", type=int, default=None)
    s_rv.add_argument("--json", action="store_true", default=True)

    s_cs = _lsub("cyclotomic-shear", "Base-shear circulation, Eq.74-77, Dirichlet Green's & intervals")
    s_cs.add_argument("--m", type=int, required=True)
    s_cs.add_argument("--b", type=int, default=10)
    s_cs.add_argument("--f-circ", default=None, help="Optional comma-separated F_circ values")
    s_cs.add_argument("--class-totals", default=None, help="Optional comma-separated class totals S")
    s_cs.add_argument("--eq74", action="store_true", help="Audit Eq. 74 Q[z] blind-factor trichotomy at (m,b)")
    s_cs.add_argument("--y-obs", default=None, help="Observed base-b block quotient sums for Eq. 75 recovery")
    s_cs.add_argument("--y-sheared", default=None, help="Sheared base-(b+mh) block quotient sums for Eq. 75 recovery")
    s_cs.add_argument("--h-shear", type=int, default=1)
    s_cs.add_argument("--t-block", type=int, default=0)
    s_cs.add_argument("--greens-s", type=int, default=None, help="Optional side length s >= 2 for Dirichlet Green's kernel")
    s_cs.add_argument("--pair-field", default=None, help="Optional R:D_MASK:C_MASK for Eq. 76-77 triangle solver")
    s_cs.add_argument("--turn-y", default=None, help="Optional turn Y(1..m) for W_m=D_m^-1")
    s_cs.add_argument("--bounds", default=None, help="Optional m:h:c comma-separated floor bounds")
    s_cs.add_argument("--shear-bridge", action="store_true", help="Verify pointwise Delta-Cancellation Gamma_m == 0 bridge explaining carry-free base shear")
    s_cs.add_argument("--json", action="store_true", default=True)

    s_au = _lsub("automaton-256", "256-mode H-automaton, Klein-4, RM(3,3) & EpochInverse 1.000x codec")
    s_au.add_argument("--byte", type=lambda s: int(s, 0), default=None)
    s_au.add_argument("--text", default=None)
    s_au.add_argument("--epoch-codec", action="store_true", help="Encode/decode/random-access via [8,4,4] EpochInverse")
    s_au.add_argument("--hops", default=None, help="Comma-separated integers for Schreier zipper")
    s_au.add_argument("--r-hamming", type=int, default=3)
    s_au.add_argument("--json", action="store_true", default=True)

    s_4k = _lsub("automaton-4096", "4,096-state (2^12) phase space, inode router & Golay [24,12,8]")
    s_4k.add_argument("--audit-all", action="store_true", help="Run all 4096 theorem checks")
    s_4k.add_argument("--text", default=None, help="Fold UTF-8 text into 4096-byte bit-selective Arena4096BitRouter")
    s_4k.add_argument("--epoch-codec", action="store_true", help="Also run 1.000x EpochInverse O(1) random-access check")
    s_4k.add_argument("--golay-msg", type=lambda s: int(s, 0), default=None, help="12-bit state (0..4095) to encode/decode")
    s_4k.add_argument("--golay-corrupt", default="", help="Comma-separated bit indices (0..23) to corrupt")
    s_4k.add_argument("--nibble-triple", default=None, help="Comma-separated nibble triple a,b,c in 0..15")
    s_4k.add_argument("--json", action="store_true", default=True)

    _lsub("audit-cleaves", "Run 6 domain witnesses, GUT-13 cleaves & S_7 dichotomy audit")

    s_tj = _lsub("timing-jitter", "Arrival jitter, 8-lane bit/tick slips, carry wander, lag crossing & flush stabilization")
    s_tj.add_argument("--ticks", default=None, help="Comma-separated arrival timestamps or file path")
    s_tj.add_argument("--period", default=None, help="Positive period P. Default uses elapsed time per appointment if positive, else 1.")
    s_tj.add_argument("--jitter-bound", default=None, help="Also show every possible period at this bound. The least bound is computed from the arrivals.")
    s_tj.add_argument("--appointments", help="Increasing integer labels, one per timestamp. Default: 0,1,2,...")
    s_tj.add_argument("--shared-errors", action="append", metavar="i,j,...",
                      help="Require equal total error at these observation indices. Repeat for another group.")
    s_tj.add_argument("--work-counts", default=None, help="Optional comma-separated integer work counts d_k for carry wander")
    s_tj.add_argument("--arrivals8", type=lambda s: int(s, 0), default=None, help="8-lane byte mask (e.g. 0x0F)")
    s_tj.add_argument("--expected8", type=lambda s: int(s, 0), help="Expected byte for --arrivals8 (default 0)")
    s_tj.add_argument("--periods8", help="Eight comma-separated positive tick spacings (default 1) or signed mask wraps (default 0)")
    s_tj.add_argument("--arrivals8-ticks", default=None, help="Comma-separated 8 integer arrival ticks for AutoTimingWindow")
    s_tj.add_argument("--expected8-ticks", default=None, help="Comma-separated 8 expected integer ticks for AutoTimingWindow")
    s_tj.add_argument("--epoch-id", type=int, default=None, help="Current monotonic epoch ID for replay guard")
    s_tj.add_argument("--last-epoch-id", type=int, default=None, help="Previous epoch ID to guard against replay")
    s_tj.add_argument("--mod10", help="Show residues and complements. Use None for an unread channel, e.g. None,0,10,-1,2")
    s_tj.add_argument("--lag-and-chiral", action="store_true", help="Include continuous K_2/K_8 crossing, gyrator J, singular Schur & ring audit")
    s_tj.add_argument("--section", type=int, help="[8,4,4] codeword section index 0..15 (default 0)")
    s_tj.add_argument("--horizon", type=int, help="[8,4,4] XOR horizon pin 0..7 (default 0)")
    s_tj.add_argument("--delay-tau", type=int, default=None, help="Delay in steps. Zero uses the current error.")
    s_tj.add_argument("--initial-error", help="Run the delayed controller from this error (default 540)")
    s_tj.add_argument("--json", action="store_true", default=True)

    s_cw = _lsub("cowork", "Closed-loop auto-routing pipeline bridging all PRCT subsystems")
    s_cw.add_argument("input", help="File path, JSON/CSV literal, number list, text, equation, or '-' for stdin")
    s_cw.add_argument(
        "--mode",
        default="auto",
        choices=["auto", "aha", "table", "mesh", "tomography", "residuals", "timing", "stream", "flux", "seked", "calibrate", "vision", "tropical"],
    )
    s_cw.add_argument("--target", default=None, help="Optional target column for table mode")
    s_cw.add_argument("--cleave-step", default="1", help="Quantum step P/Q for continuous cleave")
    s_cw.add_argument("--max-faults", type=int, default=2, help="Max simultaneous edge faults for mesh decoder")
    s_cw.add_argument("--m", type=int, default=None, help="Period m for tomography mode")
    s_cw.add_argument("--b", type=int, default=None, help="Base b for tomography mode")
    s_cw.add_argument("--h-shear", type=int, default=1)
    s_cw.add_argument("--t-block", type=int, default=0)
    s_cw.add_argument("--y-sheared", default=None, help="Comma-separated sheared observations for Eq. 75")
    s_cw.add_argument("--x-nodes", default=None, help="Comma-separated node coordinates for residual rational fit")
    s_cw.add_argument("--rational-pq", default=None, help="Optional P,Q degrees for rational fit")
    s_cw.add_argument("--period", default=None, help="Optional period P for timing mode")
    s_cw.add_argument("--jitter-bound", default=None, help="Optional jitter bound J for timing mode")
    s_cw.add_argument("--json", action="store_true", default=True)

    s_mt = _lsub("multitool", "Inspect, converge, chain, or zero-silo synthesize across all 21 PRCT Swiss-Army blades (alias: swiss)")
    s_mt.add_argument("input", nargs="?", default=None, help="Optional payload (equation, fraction, list, JSON, or file)")
    s_mt.add_argument("--aspects", action="store_true", help="List all 21 multitool blades and what residuals each empowers")
    s_mt.add_argument("--converge", action="store_true", help="Run Church-Rosser cyclic Knaster-Tarski constraint convergence")
    s_mt.add_argument("--synthesize", action="store_true", help="Auto-orchestrate orthogonal blades via shared PRCTCarrier with live certificates")
    s_mt.add_argument("--reveal", action="store_true", help="Self-unfold payload from its own exclusions to a fixpoint")
    s_mt.add_argument("--blade", default=None, help="Single blade name/number (block, aha, appose, ..., vision, flux, seked, extension, calibrate)")
    s_mt.add_argument("--blades", default="aha,appose,directionality", help="Comma-separated blade chain when running pipeline")
    s_mt.add_argument("--direction", default="apposed", choices=["apposed", "odd", "even", "odd_displacement_first", "even_placement_first"])
    s_mt.add_argument("--m", type=int, default=7)
    s_mt.add_argument("--d", type=int, default=3)
    s_mt.add_argument("--b", type=int, default=2)
    s_mt.add_argument("--target", default=None)
    s_mt.add_argument("--text", action="store_true", help="Print readable plain-English blade manual instead of JSON")
    s_mt.add_argument("--json", action="store_true", default=True)

    s_aha = _lsub("aha", "Inline Egyptian heap, projective Mobius 3-trial, Thiele rational, & power solver")
    s_aha.add_argument("expr", nargs="?", default="x + 1/7*x = 19", help="Equation, homographic '(3*x+2)/(2*x-5)=25/4', power 'x^2+(3/4*x)^2=100', or 'x0,y0'")
    s_aha.add_argument("--target", default=None, help="Optional explicit target value")
    s_aha.add_argument("--trial", default=None, help="Optional explicit trial_whole (or eval_at with --thiele)")
    s_aha.add_argument("--trial2", default=None, help="Optional second trial 'x1,y1' for secant or Mobius cross-ratio")
    s_aha.add_argument("--trial3", default=None, help="Optional third trial 'x2,y2' activating 3-trial projective Mobius cross-ratio")
    s_aha.add_argument("--thiele", default=None, help="Optional 'x0:y0,x1:y1,...' or JSON pairs for pivoted Thiele rational P(x)/Q(x)")
    s_aha.add_argument("--direction", default="apposed", choices=["apposed", "odd", "even", "odd_displacement_first", "even_placement_first"])
    s_aha.add_argument("--horus-bits", type=int, default=6)
    s_aha.add_argument("--json", action="store_true", default=True)

    s_app = _lsub("appose", "Apposed remainders & odd/even directionality compare")
    s_app.add_argument("--x", type=int, default=23, help="Whole quantity x")
    s_app.add_argument("--m", type=int, default=7, help="Modulus m")
    s_app.add_argument("--d", type=int, default=3, help="Step multiplier d")
    s_app.add_argument("--h", type=int, default=2, help="Offset phase h")
    s_app.add_argument("--bits", type=int, default=8, help="Bit width for complement commutator & D59")
    s_app.add_argument("--probe", type=lambda s: int(s, 0), default=0x35)
    s_app.add_argument("--whole", type=lambda s: int(s, 0), default=0x5F)
    s_app.add_argument("--slice-s", type=int, default=3)
    s_app.add_argument("--mask8", type=lambda s: int(s, 0), default=0x35)
    s_app.add_argument("--direction-compare", action="store_true", help="Include full odd-displacement vs. even-placement comparison")
    s_app.add_argument("--json", action="store_true", default=True)

    s_pl = _lsub("postlinear", "Post-linear toolkit: Mobius/Thiele/power, 2-jet curl, SO(3,Q) holonomy, b^m-1, tropical & fixpoint (alias: nonlinear)")
    s_pl.add_argument("--mobius", action="store_true", help="Include 3-trial projective Mobius & affine bias witness")
    s_pl.add_argument("--thiele", action="store_true", help="Include pivoted Thiele rational & pole witness")
    s_pl.add_argument("--power", action="store_true", help="Include homogeneous Berlin 6619 power heap witness")
    s_pl.add_argument("--jet", action="store_true", help="Include 2-jet curved chart, 2^k-1 cube, EM9a & two-plane lensing curl")
    s_pl.add_argument("--nonabelian", action="store_true", help="Include C_4 Cayley SO(3,Q) abelian-blind curvature & K_4 single-fault decode")
    s_pl.add_argument("--unfreeze", action="store_true", help="Include unfrozen b^m-1 cyclotomic trace, 3:8 non-symmetry & AOE")
    s_pl.add_argument("--tropical", nargs="?", const="6,2,0,1,4", default=None, help="Include tropical (min,+) crease roots (optional comma coeffs)")
    s_pl.add_argument("--fixpoint", action="store_true", help="Include Church-Rosser cyclic constraint fixpoint witness")
    s_pl.add_argument("--ambiguity-birth", action="store_true", help="Include composed ambiguity birth B_{R o p}(E) theorem")
    s_pl.add_argument("--relate-text", default=None, help="Optional text to learn with weightless [8,4,4] RelationalEpochLearner")
    s_pl.add_argument("--json", action="store_true", default=True)

    s_vis = _lsub("vision", "Visual Signal & Spatial Error Correction (10 operators) + Base-as-H-in-a-Tophat")
    s_vis.add_argument("--x", type=int, default=27, help="Signed integer x for Base-as-H epimorphism & carry 2-cocycle")
    s_vis.add_argument("--y", type=int, default=-5, help="Signed integer y for Base-as-H addition carry check")
    s_vis.add_argument("--bases", default="2,3,6", help="Comma-separated radices >= 2 (default: 2,3,6)")
    s_vis.add_argument("--collatz-x", type=int, default=27, help="Signed Collatz start x0 for full-scene 10-operator audit")
    s_vis.add_argument("--steps-L", type=int, default=8, help="Word length L for Collatz out-in stereopsis & parallax cuts")
    s_vis.add_argument("--q-shift", type=int, default=1, help="Odd shift q for 3x+q (default: 1; try -1, 5, 7)")
    s_vis.add_argument("--fault-cam", type=int, default=2, help="Single faulty camera index 0..3 for multi-pointal QEC repair")
    s_vis.add_argument("--fault-delta", default="5/3", help="Exact rational fault delta_u injected on --fault-cam")
    s_vis.add_argument("--json", action="store_true", default=True)

    s_dk = _lsub("engines", "Spectral flux, multi-modulus reciprocity, Fano extension & calibration engines (aliases: disk-engines, hunt)")
    s_dk.add_argument("--flux", action="store_true", help="Run Jacobi bond-flux sexton, Sturm 3-count timing, & character-twist class number")
    s_dk.add_argument("--seked", action="store_true", help="Run three-modulus reciprocity, [4,2,3] tetracode, Base-b fair-game, & mod-24 audit")
    s_dk.add_argument("--extension", action="store_true", help="Run 10-class reachability, 2048 [8,4,4] punctures, 172 Fano kernels, & overlapping real-H")
    s_dk.add_argument("--calibrate", action="store_true", help="Run double-annihilator calibration, cyclotomic shunts/blind modes, hardware Eq/Im/Miss & 10 falsifiers")
    s_dk.add_argument("--p", type=int, default=419, help="Odd prime p for character twist & class number (default: 419)")
    s_dk.add_argument("--n", type=int, default=23, help="Integer n for three-modulus reciprocity (default: 23)")
    s_dk.add_argument("--m", type=int, default=6, help="Modulus m for cyclotomic shunts & blind-mode sieve (default: 6)")
    s_dk.add_argument("--b", type=int, default=10, help="Radix/base b for period-6 bridge & shunts (default: 10)")
    s_dk.add_argument("--json", action="store_true", default=True)

    s_rev = _lsub("reveal", "Unfold any payload (file path, JSON, CSV, equation, graph, residuals, ticks) via sequential cuts")
    s_rev.add_argument("input", nargs="?", default=None, help="File path (.json/.csv/.tsv/.jsonl), equation, vector, graph JSON, timing JSON, or bytes")
    s_rev.add_argument("--galois-audit", action="store_true", help="Run the Face-IV exclusion-tie adjunction & Rest/Motion audit")
    s_rev.add_argument("--purify-contacts", action="store_true", help="Run the Face-III non-inline curvature (Delta-Cancellation) & direct-contact audit")
    s_rev.add_argument("--horizon-decimation", action="store_true", help="Run the Face-II horizon bit decimation, +0 != -0 & reader-graph audit")
    s_rev.add_argument("--harmonic-perspectives", action="store_true", help="Run the 9 harmonic perspective laws, modular null lift, binary carry & continuous seam audits")
    s_rev.add_argument("--max-rounds", type=int, default=8, help="Maximum sequential unfolding rounds (default: 8)")
    s_rev.add_argument("--json", action="store_true", default=True)

    s_per = _lsub("perspective", "Exact Z/Q flat-view stretch+curl, blind-ring test, moving-anchor kernel, equipoise, Hankel, seam & shear bridge")
    s_per.add_argument("--stretch-j", default=None, help="JSON matrix J for flat-view stretch M = g^{-1} J^T J and rotational curl W = gJ - J^T g")
    s_per.add_argument("--metric-g", default=None, help="Optional JSON source metric matrix g (default: identity)")
    s_per.add_argument("--blind-ring", default=None, help="JSON list of 3 planar landmarks [[x1,y1],[x2,y2],[x3,y3]]")
    s_per.add_argument("--observer", default=None, help="JSON planar observer point [x0,y0] for --blind-ring")
    s_per.add_argument("--anchor-pos", default=None, help="JSON list of N d-D positions for moving-anchor weight kernel")
    s_per.add_argument("--anchor-vel", default=None, help="JSON list of N d-D velocities for moving-anchor weight kernel")
    s_per.add_argument("--equipoise-roots", default=None, help="Comma-separated distinct rational roots for e = 2gR = 1 - (Delta/4)(v_b - v_a)")
    s_per.add_argument("--hankel-atoms", default=None, help="Comma-separated real rational atoms for exact Cauchy-Binet Hankel minors")
    s_per.add_argument("--hankel-weights", default=None, help="Optional comma-separated rational weights for --hankel-atoms")
    s_per.add_argument("--hankel-conj", default=None, help="Optional JSON list of [re, im, weight] conjugate atom pairs")
    s_per.add_argument("--seam-center", default=None, help="Positive rational center c for exact Q[u] Thiele-Seam-Hankel discriminant 16 c^2 g")
    s_per.add_argument("--seam-g", default="1,0,-1", help="Comma-separated rational g values for --seam-center (default: 1,0,-1)")
    s_per.add_argument("--seam-extra", default="7", help="Comma-separated extra real atoms for --seam-center (default: 7)")
    s_per.add_argument("--shear-bridge", default=None, help="M:B:H or M:B:H:DELTA spec verifying pointwise Gamma_m == 0 base-shear bridge")
    s_per.add_argument("--anti-topography", action="store_true", help="Run the Anti-Topography Gate (Negative Rendition + Dispersed Whole vs. added topography)")
    s_per.add_argument("--tessellation", action="store_true", help="Run the Unbounded Nonsymmetric Tessellation (UT0-UT8) & Implicatory Cartography (Q160/asymmetric/C09) audit")
    s_per.add_argument("--json", action="store_true", default=True)

    s_ts = _lsub("tessellate", "Unbounded nonsymmetric tessellation (UT0-UT8b), Q160 typed atlas, asymmetric (ell_-,ell_+) window & open m-way striping")
    s_ts.add_argument("--ut6-ut7", action="store_true", help="Run UT6-UT7 rank-free bit chart & [7,4,3] terminal cylinder audit")
    s_ts.add_argument("--asymmetric", action="store_true", help="Run asymmetric (m,b) window resolution, flux, determinant & covariant [7,4,3] transport audit")
    s_ts.add_argument("--m", type=int, default=7, help="Modulus m for asymmetric window resolution (default: 7)")
    s_ts.add_argument("--b", type=int, default=10, help="Base b for asymmetric window resolution (default: 10)")
    s_ts.add_argument("--check-ut2", default=None, help="Check UT2 early-collapse trap for combiner (xor, add, sub, mul, or, and, nand, max, min)")
    s_ts.add_argument("--lens", default="h_inf", help="Observation lens for --check-ut2 (h_inf, window:N, mod:M, quantize:STEP, sign)")
    s_ts.add_argument("--reassociate", default=None, help="Enumerate full Catalan C_(n-1) UT3 reassociation fan for op (add, xor, or, and, nand, sub, mul)")
    s_ts.add_argument("--leaves", default="3,5,7,11", help="Comma-separated integer leaves for --reassociate (2..7 leaves)")
    s_ts.add_argument("--cylinder-tower", type=lambda s: int(s, 0), default=None, help="Audit UT6.4 cylinder stabilization ladder (3,7,15,31,63) on signed integer WORD")
    s_ts.add_argument("--ut8b", action="store_true", help="Run UT8b exact spectral-gap log-slope audit + unprojected failing twin")
    s_ts.add_argument("--spectrum", default="0,3,7,11", help="Comma-separated nonnegative integer eigenvalues for --ut8b")
    s_ts.add_argument("--collapse-data", default=None, help="Comma-separated exact numbers/fractions to audit real-data UT1/UT2 early-collapse drift")
    s_ts.add_argument("--collapse-csv", default=None, help="CSV/TSV file path to audit a numeric column for UT1/UT2 early-collapse drift")
    s_ts.add_argument("--col", default=None, help="Column name for --collapse-csv")
    s_ts.add_argument("--step", default="1", help="Quantizer step size for --collapse-data/--collapse-csv (default: 1)")
    s_ts.add_argument("--mode", default="floor", choices=["floor", "round", "truncate"], help="Quantizer mode for --collapse-data/--collapse-csv")
    s_ts.add_argument("--all", action="store_true", help="Run full UT0-UT8b + Q160 + asymmetric window + C09 m-way striping audit")
    s_ts.add_argument("--json", action="store_true", default=True)

    s_am = _lsub("anti-mirror", "Anti-Hall-of-Mirrors & Operating Operators audit: downstream consensus mirages, reflexive echo drift & vacuous check gate")
    s_am.add_argument("--views", default=None, help="JSON dict (inline or file) mapping {view_name: [values...]} to detect downstream echoes")
    s_am.add_argument("--csv", default=None, help="CSV/TSV table file path to audit columns for downstream consensus echoes")
    s_am.add_argument("--operators", action="store_true", help="Run the 4 Operating Operators (Order, Offset, Ordinal, Others) audit with paired failing twins")
    s_am.add_argument("--drift", action="store_true", help="Run reflexive self-fed echo drift audit on user-specified x -> x + delta through a quantizer or modulus")
    s_am.add_argument("--x0", default="0", help="Initial state x0 for --drift (default: 0)")
    s_am.add_argument("--delta", default="3/4", help="Per-step additive increment delta for --drift (default: 3/4)")
    s_am.add_argument("--step", default="1", help="Quantizer step size for --drift (default: 1)")
    s_am.add_argument("--mode", default="floor", choices=["floor", "round", "truncate"], help="Quantizer mode for --drift")
    s_am.add_argument("--modulus", type=int, default=None, help="Optional integer modulus M >= 2 for congruent --drift control")
    s_am.add_argument("--steps", type=int, default=8, help="Number of iteration steps for --drift (default: 8)")
    s_am.add_argument("--json", action="store_true", default=True)

    s_bs = _lsub("bitspace", "Pure-bitwise playdough algebra, 16-op crossing lens, dynamic SEC-DED, emergent Mersenne, multi-pitch phase, layout separation, RRNS CRT & live AST self-audit")
    s_bs.add_argument("--self-audit", action="store_true", help="Run live AST + runtime package self-audit (zero hardcoded lists)")
    s_bs.add_argument("--classify", default=None, help="Self-classify binary operator (xor, and, or, add, nand, nor, xnor, mul, sub) in the 16-op crossing span")
    s_bs.add_argument("--width", type=int, default=4, help="Bit-width for --classify (default: 4)")
    s_bs.add_argument("--phase", default=None, help="Comma-separated integers for multi-pitch phase + exact integer WHT dissolution")
    s_bs.add_argument("--layout", nargs=2, metavar=("EMITTED", "RECEIVED"), default=None, help="Two comma-separated int sequences to separate lane layout swap from value faults")
    s_bs.add_argument("--lane-width", type=int, default=4, help="Lane width for --layout (default: 4)")
    s_bs.add_argument("--crt", type=int, default=None, help="Encode value into carry-free RRNS CRT membrane (R=999999) and test optional perturbation")
    s_bs.add_argument("--perturb", default=None, help="Optional 'ch:delta,ch2:delta2' channel perturbations for --crt")
    s_bs.add_argument("--json", action="store_true", default=True)
    for _sp in sub.choices.values():
        _sp.add_argument("--summary", action="store_true", help=_h("Print concise human-readable terminal verdict"))
    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point supporting intuitive no-arg quickstart, `--help-all`, and all PRCT subcommands."""
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    if not raw_argv:
        _print_welcome_guide()
        return 0
    show_all = False
    if "--help-all" in raw_argv:
        show_all = True
        raw_argv = ["--help" if tok == "--help-all" else tok for tok in raw_argv]
    want_summary = False
    if "--summary" in raw_argv and "-h" not in raw_argv and "--help" not in raw_argv:
        want_summary = True
        raw_argv = [tok for tok in raw_argv if tok != "--summary"]
    if raw_argv and raw_argv[0] == "swiss":
        raw_argv[0] = "multitool"
    elif raw_argv and raw_argv[0] == "nonlinear":
        raw_argv[0] = "postlinear"
    elif raw_argv and raw_argv[0] in ("hunt", "disk-engines"):
        raw_argv[0] = "engines"
    # Allow negative leading number lists (e.g. "-7/3,0,11/5") as positional input or value-flag args
    if raw_argv and raw_argv[0] in ("inspect", "solve", "weights", "analyze", "silicon", "analyze-residuals", "wrap-cleave", "cowork", "cyclotomic-shear", "holonomy-mesh", "timing-jitter", "glossary", "multitool", "aha", "appose", "postlinear", "vision", "engines", "reveal", "perspective", "tessellate", "anti-mirror") and "--" not in raw_argv:
        value_flags = {
            "--cov", "--summary-p", "--mode", "--step", "--x-nodes", "--rational-pq",
            "--target", "--key", "--rhs", "--tensor", "--out", "--input",
            "-t", "--treatment", "-o", "--outcome", "-c", "--confounder",
            "--treatment-value", "--control-value", "--outcome-value",
            "--cleave-step", "--max-faults", "--m", "--b", "--h-shear",
            "--t-block", "--y-sheared", "--y-obs", "--f-circ", "--class-totals",
            "--turn-y", "--bounds", "--edge-bounds", "--noise", "--trusted", "--multipliers", "--defects",
            "--ticks", "--period", "--appointments", "--shared-errors", "--jitter-bound", "--work-counts", "--arrivals8",
            "--expected8", "--periods8", "--arrivals8-ticks", "--expected8-ticks",
            "--epoch-id", "--last-epoch-id", "--mod10",
            "--section", "--horizon", "--delay-tau",
            "--initial-error", "--term",
            "--blade", "--blades", "--direction", "--d", "--trial", "--trial2", "--trial3", "--thiele",
            "--horus-bits", "--x", "--y", "--h", "--bits", "--probe", "--whole",
            "--slice-s", "--mask8", "--relate-text", "--collatz-x", "--steps-L", "--q-shift", "--fault-cam", "--fault-delta", "--bases",
            "--stretch-j", "--metric-g", "--blind-ring", "--observer", "--anchor-pos", "--anchor-vel",
            "--equipoise-roots", "--hankel-atoms", "--hankel-weights", "--hankel-conj",
            "--seam-center", "--seam-g", "--seam-extra", "--shear-bridge",
            "--carrier-hint", "--modulus", "--b16-bytes", "--threshold",
            "--x0", "--delta", "--collapse-data", "--leaves", "--spectrum",
        }
        cleaned = [raw_argv[0]]
        trailing_nums: list[str] = []
        i = 1
        while i < len(raw_argv):
            tok = raw_argv[i]
            if tok in value_flags and i + 1 < len(raw_argv):
                val_tok = raw_argv[i + 1]
                if val_tok.startswith("-") and not val_tok.startswith("--"):
                    cleaned.append(f"{tok}={val_tok}")
                else:
                    cleaned.extend((tok, val_tok))
                i += 2
            elif raw_argv[0] in ("inspect", "solve", "weights", "analyze", "analyze-residuals", "wrap-cleave", "cowork", "aha", "multitool", "reveal") and re.fullmatch(r"-[0-9./]+(?:,[+-]?[0-9./]+)*", tok):
                trailing_nums.append(tok)
                i += 1
            else:
                cleaned.append(tok)
                i += 1
        if trailing_nums:
            cleaned.append("--")
            cleaned.extend(trailing_nums)
        raw_argv = cleaned
    parser = build_parser(show_all=show_all)
    args = parser.parse_args(raw_argv)
    want_summary = want_summary or bool(getattr(args, "summary", False))
    eff_cmd = "self-test" if (args.self_test or args.cmd == "self-test") else args.cmd
    ctx_tok = _EMIT_MODE_CTX.set((want_summary, eff_cmd))
    try:
        return _dispatch_cli(parser, args, want_summary=want_summary)
    except PRCTInputError as exc:
        if args.cmd not in ("timing-jitter", "cowork", "reveal", "multitool"):
            raise
        parser.error(str(exc))
    finally:
        _EMIT_MODE_CTX.reset(ctx_tok)


def _dispatch_cli(parser: argparse.ArgumentParser, args: argparse.Namespace, *, want_summary: bool = False) -> int:
    """Dispatch parsed CLI arguments with lazy module loading for fast startup."""
    if args.self_test or args.cmd == "self-test":
        from .verify import run_self_test

        res = run_self_test()
        if want_summary:
            _emit(res, True, summary=True, cmd="self-test")
        elif args.json:
            _emit(res, True)
        else:
            print(f"PRCT SELF-TEST: {res['status']} ({res['suite_count']} suites, {res['total_checks']} checks)")
            for row in res["suites"]:
                print(f"  [PASS] {row['suite']:<42s} checks={row['checks']}")
        return 0 if res.get("status") == "ALL_PASS" else 1

    if args.cmd == "glossary":
        query_term = args.term if args.term is not None else args.query
        dom_arg = None if args.domain == "auto" else args.domain
        res_gl = lookup_glossary(query_term, domain=dom_arg)
        if args.text:
            if not res_gl["entries"]:
                print(f"No glossary matches for {query_term!r}")
                return 0
            for k_gl, v_gl in res_gl["entries"].items():
                print(f"=== {k_gl} ===")
                if dom_arg is not None and "meaning" in v_gl:
                    print(f"  Domain ({v_gl['domain']}): {v_gl['meaning']}")
                    print(f"  Plain English : {v_gl['plain_english']}")
                    print(f"  Formula       : {v_gl['formula']}")
                else:
                    print(f"  Plain English : {v_gl['plain_english']}")
                    print(f"  Formula       : {v_gl['formula']}")
                    print(f"  Stats / ML    : {v_gl['statistics_ml']}")
                    print(f"  Signal / Ctrl : {v_gl['signal_control_timing']}")
                    print(f"  DB / Systems  : {v_gl['databases_systems_coding']}")
                    print(f"  Physics / Math: {v_gl['physics_applied_math']}")
                    print(f"  Python API    : {v_gl['python_symbols']}")
                print()
        else:
            _emit(res_gl)
        return 0

    if args.cmd == "report" and args.map is not None:
        q_map = args.map.strip() or None
        dm = map_domains(q_map)
        if args.json:
            _emit(dm, True, summary=False)
            return 0
        rows_map = dm.get("concepts") if "concepts" in dm else dm.get("matched_concepts", ())
        if q_map is None and not getattr(args, "full", False):
            def _clip(txt: str, n: int = 27) -> str:
                return txt if len(txt) <= n else txt[: n - 3] + "..."

            print(f"[Exact Residuals :: Cross-Domain Concept Map ({len(rows_map)} invariants -> compact)]")
            print(f"  {'Concept':<31s} | {'Plain English':<27s} | {'ML / Silicon':<27s} | {'Data / Causal':<27s} | {'Formal PRCT':<24s}")
            print("  " + "-" * 144)
            for entry in rows_map:
                doms = entry["domains"]
                print(
                    f"  {entry['concept']:<31s} | {_clip(doms['plain']):<27s} | "
                    f"{_clip(doms['ml']):<27s} | {_clip(doms['data']):<27s} | {_clip(doms['prct'], 24):<24s}"
                )
            print()
            print("Tip: filter by concept (`report --map UN`, `torsion`, `gate`) or pass `--full` for all 7 domains in detail.")
            return 0
        print("[Exact Residuals :: Cross-Domain Concept Map]" + (f" (filter={q_map!r})" if q_map else ""))
        if not rows_map:
            geq = dm.get("glossary_equivalents", {})
            if not geq:
                print(f"  No concept or glossary equivalents found for {q_map!r}.")
                return 0
            for gkey, gent in geq.items():
                print(f"\n  [{gkey}]  formula: {gent['formula']}")
                for d_key in dm["domains"]:
                    print(f"    {PRCT_DOMAIN_PROFILES[d_key]['title']:<32s}: {gent['domains'][d_key]}")
            return 0
        for entry in rows_map:
            print(f"\n  * {entry['concept']}  ({entry['formula']})")
            for d_key in dm["domains"]:
                print(f"    {PRCT_DOMAIN_PROFILES[d_key]['title']:<32s}: {entry['domains'][d_key]}")
        return 0

    if args.cmd == "capabilities":
        from .workbench import capabilities

        cap = capabilities()
        if args.json:
            _emit(cap, True, summary=False)
        else:
            n = cap["lean_theorems"]
            lean_text = "Lean source unavailable" if n is None else f"{n} named Lean axiom checks"
            print(f"[Exact Residuals :: {len(cap['pillars'])} Capability Pillars | {cap['transition_edges']} Closure Edges | {lean_text}]")
            for idx_p, pil in enumerate(cap["pillars"], start=1):
                print(f"  {idx_p}. {pil['name']}")
                print(f"     {pil['summary']}")
                print(f"     Python: {', '.join(pil['python_api'])} | CLI: {', '.join(pil['cli_commands'])}")
            eco_info = cap.get("ecosystem", {})
            avail_keys = [k for k, v in eco_info.items() if v.get("available")]
            print(f"\n  Adaptive domains (`--domain` / `.in_domain`): {', '.join(cap['domains'])}")
            print(f"  Optional ecosystem companions: {len(avail_keys)}/{len(eco_info)} present ({', '.join(avail_keys) or 'none; standalone mode'})")
        return 0

    if args.cmd == "ecosystem":
        from .ecosystem import audit_ecosystem, discover_ecosystem

        if bool(getattr(args, "discover", False)):
            disc = discover_ecosystem()
            if args.json:
                _emit(disc, True, summary=False)
            else:
                print("[Exact Residuals :: Companion Ecosystem Discovery]")
                for key_s, row_s in disc.items():
                    st_lbl = "AVAILABLE" if row_s["available"] else "UNAVAILABLE"
                    loc_s = row_s["root"] or row_s["marker"]
                    print(f"  {key_s:<10s} : {st_lbl:<11s} ({loc_s})")
            return 0

        eco_rep = audit_ecosystem(siblings=getattr(args, "sibling", None))
        if args.json:
            _emit(eco_rep, True, summary=False)
        else:
            print(
                f"[Exact Residuals :: Cross-Ecosystem Audit | {eco_rep['mode']} | "
                f"{eco_rep['passed_count']}/{eco_rep['available_count']} available passed "
                f"({eco_rep['unavailable_count']} unavailable, {eco_rep['elapsed_ms']} ms)]"
            )
            for key_b, br in eco_rep["bridges"].items():
                print(f"  {key_b:<10s} : {br['status']:<11s} ({br.get('elapsed_ms', 0.0)} ms) :: {br.get('reason')}")
        return 0 if eco_rep["all_available_passed"] else 1

    if args.cmd == "verify":
        run_bench = bool(getattr(args, "benchmarks", False))
        run_eco = bool(getattr(args, "ecosystem", False))
        explicit_sel = args.python or args.lean or run_bench or run_eco or args.all
        run_py = args.python or args.all or (not explicit_sel)
        run_ln = args.lean or args.all or (not explicit_sel)
        out_v: dict[str, Any] = {}
        ok = True
        if run_py:
            from .verify import run_self_test

            py_res = run_self_test()
            out_v["python"] = {"status": py_res["status"], "suite_count": py_res["suite_count"], "total_checks": py_res["total_checks"]}
            ok = ok and (py_res["status"] == "ALL_PASS")
        if run_ln:
            ln_res = _run_lean_verify()
            out_v["lean"] = ln_res
            ok = ok and bool(ln_res.get("all_exact"))
        if run_bench:
            repo_root = Path(__file__).resolve().parent.parent
            if str(repo_root) not in sys.path:
                sys.path.insert(0, str(repo_root))
            try:
                from benchmarks.real_world_audit import run_all_benchmarks
            except ImportError as exc:
                raise PRCTInputError(f"benchmarks module not found alongside repository root ({repo_root}): {exc}") from exc
            try:
                bm_res = run_all_benchmarks(verbose=False)
                bm_ok = bool(
                    isinstance(bm_res, dict)
                    and bm_res.get("ucb_admissions_1973", {}).get("simpson_reversal") is True
                    and bm_res.get("charig_kidney_1986", {}).get("simpson_reversal") is True
                    and bm_res.get("sharded_bf16_wind13_secded", {}).get("secded_single_flip_healed_blocks", 0) > 0
                    and bm_res.get("status", "PASS") in ("PASS", "ALL_PASS")
                    and bm_res.get("all_passed", True) is True
                )
                bm_out = dict(bm_res) if isinstance(bm_res, dict) else {"raw": bm_res}
                bm_out["status"] = "PASS" if bm_ok else "FAIL"
                bm_out["all_passed"] = bm_ok
                out_v["benchmarks"] = bm_out
            except Exception as exc:
                bm_ok = False
                out_v["benchmarks"] = {"status": "FAIL", "all_passed": False, "error": str(exc)}
            ok = ok and bm_ok
        if run_eco:
            from .ecosystem import audit_ecosystem

            eco_res = audit_ecosystem()
            out_v["ecosystem"] = eco_res
            ok = ok and bool(eco_res["all_available_passed"])
        out_v["all_passed"] = ok
        if args.json:
            _emit(out_v, True, summary=False)
        else:
            print("[Exact Residuals :: Verification]")
            if "python" in out_v:
                pr = out_v["python"]
                print(f"  Python exact verifier : {pr['status']} ({pr['suite_count']} suites, {pr['total_checks']} checks)")
            if "lean" in out_v:
                lr = out_v["lean"]
                print(f"  Lean 4 formal kernel  : {lr.get('status')} ({lr.get('verdict')})")
            if "benchmarks" in out_v:
                bm = out_v["benchmarks"]
                bm_status = bm.get("status", "PASS" if bm.get("all_passed") else "FAIL")
                if bm_status in ("PASS", "ALL_PASS") and "sharded_bf16_wind13_secded" in bm:
                    sh = bm["sharded_bf16_wind13_secded"]
                    print(
                        f"  Dataset & BF16 suite  : {bm_status} (UCB N={bm['ucb_admissions_1973']['rows']}, "
                        f"Charig N={bm['charig_kidney_1986']['rows']}, "
                        f"{sh['total_weights']} BF16 weights -> {sh['bit_savings_pct']}% saved)"
                    )
                else:
                    print(f"  Dataset & BF16 suite  : {bm_status} ({bm.get('error', 'benchmark check failed')})")
            if "ecosystem" in out_v:
                ec = out_v["ecosystem"]
                print(
                    f"  Cross-ecosystem audit : {ec['mode']} ({ec['passed_count']}/{ec['available_count']} available passed, "
                    f"{ec['unavailable_count']} unavailable)"
                )
        return 0 if ok else 1

    if args.cmd in ("inspect", "compare", "solve", "causal", "weights", "report"):
        from .workbench import (
            audit_safetensors_weights, causal_effect, compare, generate_report,
            inspect as wb_inspect, protect_weights, serve_report_http,
            showcase_plain_summary, solve as wb_solve,
        )

    if args.cmd == "inspect":
        eb = None
        if args.bounds:
            bs = args.bounds.strip()
            eb = json.loads(bs) if bs.startswith("[") else _parse_num_list(bs)
        thr = permissive_rational(args.threshold) if args.threshold is not None else None
        raw_inputs = list(args.input) if args.input else ["collatz"]
        if len(raw_inputs) > 1 and all(Path(x).exists() for x in raw_inputs):
            targets = raw_inputs
        else:
            targets = [" ".join(raw_inputs)] if len(raw_inputs) > 1 else raw_inputs
        reports = []
        for tgt in targets:
            try:
                reports.append(wb_inspect(
                    tgt, target_col=args.target, bounds=eb, threshold=thr,
                    close=args.close, stream=args.stream, domain=args.domain,
                ))
            except (PRCTInputError, json.JSONDecodeError, UnicodeDecodeError, csv.Error) as exc:
                print(f"inspect: {tgt}: {exc}", file=sys.stderr)
                return 2
        if args.json:
            _emit(reports[0] if len(reports) == 1 else reports, True, summary=False)
        else:
            for idx_r, rep in enumerate(reports):
                if idx_r > 0:
                    print()
                print(rep.summary(explain=bool(args.explain)))
                det = rep.get("details")
                trace_rows = det.get("trace") if isinstance(det, dict) else None
                if args.close and isinstance(trace_rows, (list, tuple)) and trace_rows:
                    eff_dom = rep.get("domain", "plain")
                    dom_title = PRCT_DOMAIN_PROFILES.get(eff_dom, {}).get("title", eff_dom)
                    print(f"\n[Closure Trace :: {dom_title}]")
                    for idx, step in enumerate(trace_rows, 1):
                        spkt = step.get("packet", {})
                        st_lbl = translate_label(str(step.get("persistence", "")), eff_dom)
                        bal_txt = format_balance_for_domain(spkt, eff_dom)
                        disc_txt = translate_label(str(spkt.get("minimal_discriminator", "")), eff_dom)
                        print(f"  {idx}. {step.get('modality')} [{st_lbl}] {bal_txt} -> {disc_txt}")
        if args.strict:
            for rep in reports:
                ans_r = rep.get("answer") or {}
                if rep["packet"]["persistence"] == "INCOMPATIBLE" or (isinstance(ans_r, dict) and bool(ans_r.get("errors"))):
                    return 1
        return 0

    if args.cmd == "compare":
        k_cols = [x.strip() for x in args.key.split(",") if x.strip()] if args.key else None
        rep = compare(args.left, args.right, key_cols=k_cols, target_col=args.target, domain=args.domain)
        if args.json:
            _emit(rep, True, summary=False)
        else:
            print(rep.summary(explain=bool(args.explain)))
        return 0

    if args.cmd == "solve":
        prob_str = " ".join(args.problem).strip()
        if args.rhs is not None:
            a_mat = json.loads(prob_str) if prob_str.startswith("[") else _load_json_or_inline(prob_str)
            rs = args.rhs.strip()
            b_vec = json.loads(rs) if rs.startswith("[") else _parse_num_list(rs)
            rep = wb_solve(a_mat, b_vec, domain=args.domain)
        elif prob_str.startswith("{") or (prob_str.startswith("[") and "=" not in prob_str):
            rep = wb_solve(json.loads(prob_str), domain=args.domain)
        else:
            rep = wb_solve(prob_str, domain=args.domain)
        if args.json:
            _emit(rep, True, summary=False)
        else:
            print(rep.summary(explain=bool(args.explain)))
        return 0

    if args.cmd == "causal":
        confs = [c.strip() for c in args.confounder.split(",") if c.strip()] if args.confounder else None
        src_cz: Any = args.source
        if isinstance(src_cz, str) and Path(src_cz).is_file():
            src_cz = Path(src_cz)
        elif isinstance(src_cz, str) and src_cz.strip().startswith("["):
            src_cz = json.loads(src_cz)
        try:
            rep = causal_effect(src_cz, args.treatment, args.outcome, confounders=confs,
                                treat_val=args.treatment_value, control_val=args.control_value,
                                outcome_val=args.outcome_value, domain=args.domain)
        except PRCTInputError as exc:
            print(f"causal: {exc}", file=sys.stderr)
            return 2
        if args.json:
            _emit(rep, True, summary=False)
        else:
            print(rep.summary(explain=bool(args.explain)))
        return 0

    if args.cmd == "weights":
        raw_wt = list(args.target) if args.target else []
        if args.demo or not raw_wt:
            from .silicon import run_one_maximum_potential_showcase

            si = run_one_maximum_potential_showcase()
            pw = protect_weights([0.99609375, 1.0, 1.125, -1.0] * 4, domain=args.domain)
            if args.json:
                _emit({"weights_demo": pw, "silicon_showcase": si}, True, summary=False)
            else:
                print(pw.summary(explain=bool(args.explain)))
                print()
                print("[BF16 Weight Protection & Early-Exit Summary]")
                print(f"  16.0 bpw SECDED : {si['secded_inplace']['single_bits_repaired']}/224 1-bit fixed, {si['secded_inplace']['double_words_detected']}/120 2-word + {si['secded_inplace']['triple_words_detected']}/560 3-word detected, CRC tamper rejected={si['secded_inplace']['partner_crc_twin_rejected']}")
                print(f"  RS(15,11) GF(16): 2-nibble exact fix={si['gf16_zero_byte_ecc']['2_nibble_corrected']} | 3-nibble reject={si['gf16_zero_byte_ecc']['3_nibble_uncorrectable_flagged']}")
                print(f"  Interval GEMV   : exact winner={si['jewel_gemv']['winner_matches_exact']} | truncation trap rescued={si['jewel_truncation_twin']['trapped_naive_rescued_by_interval']}")
                print(f"  Bounded KV Cache: exact={si['bounded_context_4face']['all_exact']}")
            return 0
        if len(raw_wt) > 1 and all(Path(x).exists() for x in raw_wt):
            sf_reports = []
            failed_input = False
            for filename in raw_wt:
                try:
                    if filename.lower().endswith((".safetensors", ".safetensors.index.json")):
                        report = audit_safetensors_weights(filename, tensor_name=args.tensor, domain=args.domain)
                    else:
                        report = wb_inspect(filename, domain=args.domain)
                except (PRCTInputError, OSError) as exc:
                    print(f"{filename}: {exc}", file=sys.stderr)
                    failed_input = True
                    continue
                sf_reports.append(report)
                if not args.json:
                    print(f"{filename}:")
                    print(report.summary(explain=bool(args.explain)))
            if failed_input:
                return 1
            if args.json:
                _emit(sf_reports, True, summary=False)
            if args.strict and any(r["packet"]["persistence"] == "INCOMPATIBLE" for r in sf_reports):
                return 1
            return 0
        tgt_w = " ".join(raw_wt).strip() if len(raw_wt) > 1 else raw_wt[0].strip()
        if Path(tgt_w).is_file() and tgt_w.lower().endswith((".safetensors", ".safetensors.index.json")):
            try:
                rep_sf = audit_safetensors_weights(tgt_w, tensor_name=args.tensor, domain=args.domain)
            except (PRCTInputError, OSError) as exc:
                print(f"{tgt_w}: {exc}", file=sys.stderr)
                return 1
            if args.json:
                _emit(rep_sf, True, summary=False)
            else:
                print(rep_sf.summary())
                if not args.tensor:
                    hdr = rep_sf.get("details", {}).get("header", {})
                    t_list = hdr.get("tensors", ())
                    if t_list:
                        print(f"\n  Header summary ({hdr.get('tensor_count')} tensors, tw_walk_verified={hdr.get('tw_walk_verified')}):")
                        for t in t_list[:12]:
                            print(f"    - {t['name']} | {t['dtype']} {list(t['shape'])} | bytes {t['abs_off0']}..{t['abs_off1']} ({t['byte_len']}B)")
            if args.strict and rep_sf["packet"]["persistence"] == "INCOMPATIBLE":
                return 1
            return 0
        vals = json.loads(tgt_w) if tgt_w.startswith("[") else [s.strip() for s in tgt_w.split(",") if s.strip()]
        rep_w = protect_weights(vals, u16_words=args.u16, domain=args.domain)
        if args.json:
            _emit(rep_w, True, summary=False)
        else:
            print(rep_w.summary())
        return 0

    if args.cmd == "report":
        src_r: Any = args.input
        # Let inspect read the original literals, just as it does for a file.
        if args.serve:
            serve_report_http(
                out_path=args.out,
                source=src_r,
                port=args.port,
                open_browser=not args.no_open,
                domain=args.domain,
            )
            return 0
        if args.out:
            rep_html = generate_report(out_path=args.out, source=src_r, domain=args.domain)
            if args.json:
                _emit(rep_html, True, summary=False)
            else:
                print(f"Interactive HTML report written to {rep_html['path']} ({rep_html['byte_length']} bytes).")
            return 0
        sp = showcase_plain_summary(domain=args.domain)
        if args.json:
            _emit(sp, True, summary=False)
        else:
            dom_hdr = f" ({PRCT_DOMAIN_PROFILES[args.domain]['title']})" if args.domain != "auto" else ""
            print(f"[Exact Residuals :: 7 Naive-vs-Exact Traps{dom_hdr}]")
            for k_ex, msg_ex in sp["headline_examples"].items():
                print(f"  {k_ex:<28s} -> {msg_ex}")
            print()
            print("Tip: pass `--domain ml|data|signal|systems|physics|prct`, `--map`, `--out report.html`, or `--serve`.")
        return 0

    _load_legacy_cli_globals()

    if args.cmd == "analyze":
        src_an: Any = args.input
        if isinstance(src_an, str) and src_an.strip().startswith(("[", "{")):
            src_an = _payload_json(src_an)
        elif isinstance(src_an, str) and "," in src_an and "\n" not in src_an:
            try:
                src_an = _parse_num_list(src_an)
            except PRCTInputError:
                pass
        if args.close:
            _emit(ClosureEngine.close(src_an, carrier_hint=args.carrier_hint, modulus=args.modulus))
        else:
            _emit(analyze(src_an, carrier_hint=args.carrier_hint, modulus=args.modulus))
        return 0

    if args.cmd == "lean-verify":
        lv = _run_lean_verify()
        _emit(lv)
        return 0 if lv.get("all_exact") else 1

    if args.cmd == "silicon":
        from .silicon import run_one_maximum_potential_showcase

        if args.b16_bytes:
            bs = [int(x.strip(), 0) for x in args.b16_bytes.split(",") if x.strip()]
            out_si = run_one_maximum_potential_showcase()
            out_si["carrier_bias"] = audit_carrier_bias(bs)
            _emit(out_si)
        else:
            _emit(run_one_maximum_potential_showcase())
        return 0

    if args.cmd == "showcase":
        _emit(showcase())
        return 0

    if args.cmd == "catalog":
        out: dict[str, Any] = {
            "ascii_signature": ascii_prct_signature(),
            "four_faces": {args.face: PRCT_FOUR_FACES[args.face]} if args.face else PRCT_FOUR_FACES,
            "disambiguations": (
                PRCT_DISAMBIGUATIONS if args.disambiguate == "all"
                else {args.disambiguate: PRCT_DISAMBIGUATIONS[args.disambiguate]}
            ),
        }
        _emit(out)
        return 0

    if args.cmd == "synthesize-scene":
        src: Any = sys.stdin.read() if args.input == "-" else (
            Path(args.input) if Path(args.input).exists() else args.input
        )
        scene = PreparedScene.from_any(src, fmt=args.format)
        known = [k.strip() for k in args.known.split(",") if k.strip()]
        pins = _parse_kv_pins(args.pins)
        out = {
            "rows": scene.n_rows,
            "columns": scene.cols,
            "column_roles": scene.classify_columns(),
            "disagreement_poset": scene.scene_prct_relation(args.anchor),
            "negative_spectrum_query": scene.query_implicative(pins, target_col=args.target) if (pins or args.target) else None,
            "target_probe_plan": scene.plan_target_probes(args.target, known_cols=known) if args.target else None,
        }
        if args.cleave_continuous is not None:
            lifted, cmeta = PreparedScene.from_continuous_cleave(
                scene.rows, scene.cols, target_col=args.target, step=permissive_rational(args.cleave_continuous)
            )
            out["continuous_cleave"] = {
                "cleaved_columns": cmeta["cleaved_columns"],
                "quot_columns": cmeta["quot_columns"],
                "residual_columns": cmeta["residual_columns"],
                "zero_loss_all_columns": cmeta["zero_loss_all_columns"],
                "seam_resolution": (
                    lifted.resolve_cleave_seam_collisions(args.target, cmeta) if args.target else None
                ),
            }
        if args.nkots:
            mf = minimal_forbidden_partials_nkots(scene.rows, col_names=scene.cols)
            out["minimal_forbidden_nkots"] = mf
            out["minimal_forbidden_combinations"] = mf
        if args.decompose_laws:
            out["empirical_law_decomposition"] = decompose_empirical_laws(scene.rows, col_names=scene.cols)
        _emit(out)
        return 0

    if args.cmd == "analyze-residuals":
        nums = _parse_num_list(args.numbers)
        cov = _load_json_or_inline(args.cov) if args.cov else None
        p_mat = _load_json_or_inline(args.summary_p) if args.summary_p else None
        xn = _parse_num_list(args.x_nodes) if args.x_nodes else None
        rpq = None
        if args.rational_pq:
            p_s, q_s = args.rational_pq.split(",")
            rpq = (int(p_s), int(q_s))
        _emit(analyze_arbitrary_residuals(nums, cov_matrix=cov, summary_P=p_mat, x_nodes=xn, rational_pq=rpq))
        return 0

    if args.cmd == "wrap-cleave":
        nums = _parse_num_list(args.numbers)
        fa, lb = make_cleave_pair(args.mode, permissive_rational(args.step))
        _emit(wrap_lossy_cleave(nums, fa, lb))
        return 0

    if args.cmd == "holonomy-mesh":
        out_hm: dict[str, Any] = {}
        if args.edges is None and args.edge_bounds is not None:
            raise PRCTInputError("--edge-bounds requires --edges")
        if args.edges is None and args.locate_faults:
            raise PRCTInputError("--locate-faults requires --edges")
        if args.noise is not None and args.edges is None and args.trusted is None:
            raise PRCTInputError("--noise requires --edges")
        if args.edges is not None or args.trusted is not None:
            edges_raw = _load_json_or_inline(args.edges) if args.edges is not None else []
            if args.edges is not None and not edges_raw:
                raise PRCTInputError("edges must be nonempty")
            edges = [(exact_int(u, "u"), exact_int(v, "v"), w) for u, v, w in edges_raw]
            trusted_raw = _load_json_or_inline(args.trusted) if args.trusted is not None else []
            trusted = [(exact_int(u, "u"), exact_int(v, "v"), y, r) for u, v, y, r in trusted_raw]
            if not (edges or trusted):
                raise PRCTInputError("supply at least one edge or trusted measurement")
            nv = args.num_vertices
            if nv is None:
                nv = 1 + max(max(row[:2]) for row in [*edges, *trusted])
            if args.noise is not None or args.trusted is not None:
                out_hm["bounded_faults"] = bounded_graph_faults(
                    nv, edges, noise=args.noise, max_faults=args.max_faults, trusted=trusted,
                )
        if args.edges is not None:
            eb_vals = None
            if args.edge_bounds is not None:
                eb_s = args.edge_bounds.strip()
                eb_vals = _load_json_or_inline(eb_s) if eb_s.startswith("[") else _parse_num_list(eb_s)
            out_hm["hodge_helmholtz"] = hodge_helmholtz_graph_solve(nv, edges, edge_bounds=eb_vals)
            if args.locate_faults:
                out_hm["cographic_fault_decode"] = sparse_cographic_fault_decode(
                    nv, edges, max_faults=args.max_faults
                )
        if args.tau is not None:
            tau = [int(x) for x in args.tau.split(",") if x.strip()]
            mults = _parse_num_list(args.multipliers) if args.multipliers else [1] * len(tau)
            defs = _parse_num_list(args.defects) if args.defects else [0] * len(tau)
            out_hm["functional_carry"] = functional_carry_solve(tau, mults, defs)
        if not out_hm:
            raise PRCTInputError("supply --edges and/or --tau")
        _emit(out_hm)
        return 0

    if args.cmd == "reciprocal-match":
        def read_vec(spec: str, col: Optional[str]) -> list[Any]:
            p = Path(spec)
            if p.exists():
                sc = PreparedScene.from_any(p)
                c = col if col else sc.cols[-1]
                ix = sc.col_index[c]
                return [r[ix] for r in sc.rows]
            if spec.strip().startswith("["):
                return list(json.loads(spec))
            return [s.strip() for s in spec.split(",")]

        fa = read_vec(args.left, args.col_a)
        gb = read_vec(args.right, args.col_b)
        _emit(reciprocal_surface_match(fa, gb))
        return 0

    if args.cmd == "repair-views":
        sc = PreparedScene.from_any(Path(args.table))
        views = _load_json_or_inline(args.views)
        _emit(audit_and_repair_views(sc.rows, sc.cols, views, max_arity=args.max_arity))
        return 0

    if args.cmd == "cyclotomic-shear":
        fc = _parse_num_list(args.f_circ) if args.f_circ else None
        st = _parse_num_list(args.class_totals) if args.class_totals else None
        res_cs: dict[str, Any] = {
            "base_shear": base_shear_circulation_and_divisor_inverse(args.m, args.b, fc, st),
        }
        if args.eq74:
            res_cs["eq74_trichotomy"] = audit_floor_quotient_blind_trichotomy_eq74(args.m, args.b)
        if args.y_obs and args.y_sheared:
            res_cs["eq75_shear_inversion"] = invert_base_shear_eq75(
                args.m, args.b, args.h_shear, args.t_block,
                _parse_num_list(args.y_obs), _parse_num_list(args.y_sheared),
            )
        if args.greens_s is not None:
            res_cs["dirichlet_greens"] = dirichlet_greens_carry_kernel(args.greens_s)
        if args.pair_field is not None:
            r_s, d_s, c_s = args.pair_field.split(":")
            res_cs["pair_field_reduction"] = reconstruct_pair_field_triangle_free(
                int(r_s, 0), int(d_s, 0), int(c_s, 0)
            )
        if args.turn_y:
            res_cs["suffix_sum_return"] = suffix_sum_signed_return(_parse_num_list(args.turn_y))
        if args.bounds:
            parsed_b = []
            for item in args.bounds.split(","):
                m_s, h_s, c_s = item.split(":")
                parsed_b.append((int(m_s), int(h_s), int(c_s)))
            res_cs["quotient_intervals"] = quotient_interval_reconstruct(parsed_b)
        if args.shear_bridge:
            res_cs["shear_zero_gamma_bridge"] = verify_shear_zero_gamma_bridge(m=args.m, b=args.b, h=args.h_shear)
        _emit(res_cs)
        return 0

    if args.cmd == "automaton-256":
        res_au: dict[str, Any] = {}
        if args.byte is not None:
            b = args.byte & 0xFF
            bank, syn, ki = split_byte_aperture(b)
            res_au["byte_decomposition"] = {
                "b256": b256_decode(b),
                "klein4": klein4_vcrn_sheets(b),
                "rm33": rm33_anf_mobius(b),
                "aperture": {"bank": bank, "syn": syn, "kernel_idx": ki, "kernel_val": KERNEL_32[ki]},
            }
        if args.text is not None:
            raw_b = args.text.encode("utf-8")
            aut = Automaton256Sitter()
            res_au["text_push"] = aut.step("PUSH", raw_b)
            if args.epoch_codec:
                enc = epoch_inverse_844_encode(raw_b)
                dec = epoch_inverse_844_decode(enc["encoded"])
                res_au["epoch_inverse_844"] = {
                    **{k: v for k, v in enc.items() if k != "encoded"},
                    "encoded_hex": enc["encoded"].hex(),
                    "sequential_roundtrip_exact": dec == raw_b,
                    "o1_random_access_exact": all(
                        epoch_inverse_844_random_access(enc["encoded"], t) == raw_b[t] for t in range(len(raw_b))
                    ),
                }
        if args.hops is not None:
            hops = [int(x, 0) for x in args.hops.split(",") if x.strip()]
            res_au["schreier_zipper"] = schreier_multihop_zipper(hops, args.r_hamming)
        _emit(res_au)
        return 0

    if args.cmd == "automaton-4096":
        res_4k: dict[str, Any] = {}
        if args.audit_all:
            res_4k["architecture_audit"] = run_4096_architecture_audit()
        if args.text is not None:
            router = Arena4096BitRouter()
            raw_b = args.text.encode("utf-8")
            aut = Automaton256Sitter()
            push_rec = aut.step("PUSH", raw_b)
            src16 = bytes([raw_b[k % len(raw_b)] if raw_b else 0 for k in range(16)])
            sip_rec = router.sip_word7(push_rec["S_low7"], src16)
            res_4k["arena_4096_sip"] = {"fold7": push_rec, "sip": sip_rec}
            if args.epoch_codec:
                enc = epoch_inverse_844_encode(raw_b)
                res_4k["epoch_inverse_844"] = {
                    "size_ratio": enc["size_ratio"],
                    "null_pin_closure_count": enc["null_pin_closure_count"],
                    "o1_random_access_exact": all(
                        epoch_inverse_844_random_access(enc["encoded"], t) == raw_b[t] for t in range(len(raw_b))
                    ),
                }
        if args.golay_msg is not None:
            cw24 = golay24_encode(args.golay_msg)
            err_bits = [int(x.strip(), 0) for x in args.golay_corrupt.split(",") if x.strip()]
            err_mask = 0
            for eb in err_bits:
                if not (0 <= eb < 24):
                    raise PRCTInputError(f"bit index {eb} out of 0..23")
                err_mask ^= 1 << eb
            dec = golay24_decode(cw24 ^ err_mask)
            res_4k["golay_24_12_8"] = {
                "msg12": args.golay_msg & 0xFFF,
                "encoded_24bit_hex": f"0x{cw24:06X}",
                "applied_error_mask_hex": f"0x{err_mask:06X}",
                "decoded": dec,
            }
        if args.nibble_triple is not None:
            parts_n = [int(x.strip(), 0) for x in args.nibble_triple.split(",") if x.strip()]
            if len(parts_n) != 3:
                raise PRCTInputError("--nibble-triple requires exactly 3 comma-separated ints")
            res_4k["nibble_borrow_4096"] = nibble_borrow_4096_cocycle((parts_n[0], parts_n[1], parts_n[2]))
        if not res_4k:
            res_4k["architecture_audit"] = run_4096_architecture_audit()
        _emit(res_4k)
        return 0

    if args.cmd == "audit-cleaves":
        _emit({
            "six_domain_witnesses": verify_six_domain_witnesses(),
            "gut13_cleaves": run_gut13_mismeaning_translator(),
            "s7_dichotomy": enumerate_s7_f2_vs_q_dichotomy(),
        })
        return 0

    if args.cmd == "timing-jitter":
        t_list = _parse_num_list(args.ticks, clock=True) if args.ticks is not None else None
        per_v = _clock_quantity(args.period) if args.period is not None else None
        jb_v = _clock_quantity(args.jitter_bound) if args.jitter_bound is not None else None
        # Losing an empty position silently reassigns the following events.
        def integers(spec: Optional[str]) -> Optional[list[int]]:
            if spec is None:
                return None
            try:
                return [int(x.strip(), 0) for x in spec.split(",")]
            except ValueError as exc:
                raise PRCTInputError("need a comma-separated list of integers with no gaps") from exc

        wc_list = integers(args.work_counts)
        per8 = integers(args.periods8)
        arr8_t = integers(args.arrivals8_ticks)
        exp8_t = integers(args.expected8_ticks)
        m10_c = None
        if args.mod10 is not None:
            try:
                m10_c = [None if x.strip().lower() in ("none", "null", "na") else int(x.strip(), 0)
                         for x in args.mod10.split(",")]
            except ValueError as exc:
                raise PRCTInputError("--mod10 needs an integer or None at every position") from exc
        _emit(
            analyze_timing_and_jitter_differentials(
                ticks=t_list,
                period=per_v,
                jitter_bound=jb_v,
                appointments=integers(args.appointments),
                shared_errors=[integers(group) for group in args.shared_errors or ()] or None,
                work_counts=wc_list,
                affected8=args.arrivals8,
                expected8=args.expected8,
                periods8=per8,
                arrivals8_ticks=arr8_t,
                expected8_ticks=exp8_t,
                epoch_id=args.epoch_id,
                last_epoch_id=args.last_epoch_id,
                mod10_channels=m10_c,
                section=args.section,
                horizon=args.horizon,
                delay_tau=args.delay_tau,
                initial_error=_clock_quantity(args.initial_error) if args.initial_error is not None else None,
                include_lag_and_chiral=args.lag_and_chiral,
            )
        )
        return 0

    if args.cmd == "cowork":
        src_cw: Any = sys.stdin.read() if args.input == "-" else args.input
        ys_sh = _parse_num_list(args.y_sheared) if args.y_sheared else None
        xn = _parse_num_list(args.x_nodes) if args.x_nodes else None
        rpq = None
        if args.rational_pq:
            p_s, q_s = args.rational_pq.split(",")
            rpq = (int(p_s), int(q_s))
        _emit(
            cowork_auto_pipeline(
                src_cw,
                mode=args.mode,
                target_col=args.target,
                cleave_step=permissive_rational(args.cleave_step),
                max_faults=args.max_faults,
                shear_m=args.m,
                shear_b=args.b,
                shear_h=args.h_shear,
                t_block=args.t_block,
                y_sheared=ys_sh,
                x_nodes=xn,
                rational_pq=rpq,
                timing_period=_clock_quantity(args.period) if args.period is not None else None,
                jitter_bound=_clock_quantity(args.jitter_bound) if args.jitter_bound is not None else None,
            )
        )
        return 0

    if args.cmd == "multitool":
        if args.aspects:
            if args.text:
                print(PRCTSwissMultitool.format_aspects_text())
            else:
                _emit({"blade_count": len(PRCT_MULTITOOL_ASPECTS), "aspects": PRCTSwissMultitool.aspects()})
            return 0
        if args.converge:
            _emit(PRCTSwissMultitool.converge())
            return 0
        mt_payload: Any = args.input
        # A selected timing operation parses its own literals before the
        # shared carrier sees them, including when selected by alias.
        if mt_payload and (args.reveal or args.synthesize or args.blade):
            if mt_payload.strip().startswith(("[", "{")):
                timing = bool(args.blade and PRCTSwissMultitool.resolve_blade_name(args.blade) == "timing")
                mt_payload = _payload_json(mt_payload, timing=timing)
        if args.reveal:
            res_mt = PRCTSwissMultitool.reveal(mt_payload if mt_payload is not None else "x + 1/7*x = 19")
        elif args.synthesize:
            res_mt = PRCTSwissMultitool.synthesize(
                mt_payload if mt_payload is not None else "x + 1/7*x = 19",
                direction=args.direction,
                m=args.m,
                d=args.d,
                b=args.b,
            )
        elif args.blade:
            res_mt = PRCTSwissMultitool.open_blade(
                args.blade,
                mt_payload,
                direction=args.direction,
                m=args.m,
                d=args.d,
                b=args.b,
                target=args.target,
            )
        else:
            b_list = [x.strip() for x in args.blades.split(",") if x.strip()]
            res_mt = PRCTSwissMultitool.chain(
                mt_payload if mt_payload is not None else "x + 1/7*x = 19",
                blades=b_list,
                direction=args.direction,
                m=args.m,
                d=args.d,
                b=args.b,
            )
        _emit(res_mt)
        return 0

    if args.cmd == "aha":
        t_val = permissive_rational(args.target) if args.target is not None else None
        tw_val = permissive_rational(args.trial) if args.trial is not None else None
        if args.thiele is not None:
            th_raw = args.thiele.strip()
            if th_raw.startswith("["):
                pts_th = [(p[0], p[1]) for p in json.loads(th_raw)]
            else:
                pts_th = []
                for pair_s in th_raw.split(","):
                    if ":" not in pair_s:
                        raise PRCTInputError("--thiele pairs must be 'x:y,x:y,...' or JSON list")
                    xs_p, ys_p = pair_s.split(":", 1)
                    pts_th.append((xs_p.strip(), ys_p.strip()))
            _emit(thiele_rational_aha(pts_th, target=t_val, eval_at=tw_val))
            return 0
        sec_t = None
        thd_t = None
        expr_arg: Any = args.expr
        if args.trial2 is not None or args.trial3 is not None:
            p0 = [permissive_rational(x.strip()) for x in str(args.expr).split(",")]
            if len(p0) != 2:
                raise PRCTInputError("multi-trial aha requires 'x0,y0' as positional arg with --trial2 x1,y1")
            expr_arg = (p0[0], p0[1])
            if args.trial2 is not None:
                p1 = [permissive_rational(x.strip()) for x in str(args.trial2).split(",")]
                if len(p1) != 2:
                    raise PRCTInputError("--trial2 must be 'x1,y1'")
                sec_t = (p1[0], p1[1])
            if args.trial3 is not None:
                p2 = [permissive_rational(x.strip()) for x in str(args.trial3).split(",")]
                if len(p2) != 2:
                    raise PRCTInputError("--trial3 must be 'x2,y2'")
                thd_t = (p2[0], p2[1])
        _emit(
            egyptian_aha_inline(
                expr_arg,
                target=t_val,
                trial_whole=tw_val,
                second_trial=sec_t,
                third_trial=thd_t,
                direction=args.direction,
                horus_bits=args.horus_bits,
            )
        )
        return 0

    if args.cmd == "appose":
        out_app = appose_remainders_and_not_transmutation(
            whole_x=args.x,
            modulus_m=args.m,
            step_d=args.d,
            phase_h=args.h,
            bit_width=args.bits,
            probe_mask=args.probe,
            whole_mask=args.whole,
            slice_s=args.slice_s,
        )
        if args.direction_compare:
            out_app["odd_vs_even_directionality"] = compare_odd_displacement_vs_even_placement(
                mask8=args.mask8,
                m_odd=args.m if (args.m % 2 == 1) else 7,
                m_even=args.m if (args.m % 2 == 0) else 8,
                d_step=args.d,
            )
        _emit(out_app)
        return 0

    if args.cmd == "postlinear":
        all_flags = not any((
            args.mobius,
            args.thiele,
            args.power,
            args.jet,
            args.nonabelian,
            args.unfreeze,
            args.tropical is not None,
            args.fixpoint,
            args.ambiguity_birth,
            args.relate_text is not None,
        ))
        res_pl: dict[str, Any] = {}
        if all_flags or args.mobius:
            res_pl["projective_mobius"] = projective_mobius_aha((0, Fraction(-2, 5)), (1, Fraction(-5, 3)), (3, 11), Fraction(25, 4))
        if all_flags or args.thiele:
            res_pl["thiele_rational"] = thiele_rational_aha([(x, Fraction(x * x - 1, x + 3)) for x in (-1, 1, 0, 2, 4)], target=0, eval_at=-3)
        if all_flags or args.power:
            res_pl["homogeneous_power_berlin6619"] = egyptian_aha_inline("x^2 + (3/4*x)^2 = 100")
        if all_flags or args.jet:
            res_pl["curvature_and_2jet"] = PRCTSwissMultitool.open_blade("jet")["detail"]
        if all_flags or args.nonabelian:
            res_pl["nonabelian_so3_holonomy"] = PRCTSwissMultitool.open_blade("nonabelian")["detail"]
        if all_flags or args.unfreeze:
            res_pl["unfrozen_and_aoe"] = {
                "b2_m1_to_12": trace_unfrozen_modulus_family(2, 12),
                "strict_nonsymmetry_and_aoe": audit_strict_nonsymmetry_and_aoe(7, 10),
            }
        if all_flags or args.tropical is not None:
            t_spec = args.tropical if args.tropical is not None else "6,2,0,1,4"
            t_coeffs = [None if c.strip().lower() in ("none", "inf", "+inf") else c.strip() for c in t_spec.split(",")]
            res_pl["tropical_creases"] = tropical_minplus_crease_roots(t_coeffs)
        if all_flags or args.fixpoint:
            res_pl["cyclic_fixpoint"] = PRCTSwissMultitool.converge()
        if all_flags or args.ambiguity_birth:
            res_pl["composed_ambiguity_birth"] = audit_composed_ambiguity_birth()
        if all_flags or args.relate_text is not None:
            rtxt = args.relate_text if args.relate_text is not None else "the relation returns at every offset and the relation returns at every seam "
            res_pl["relational_epoch_learner"] = RelationalEpochLearner().learn_stream(rtxt)
        _emit(res_pl)
        return 0

    if args.cmd == "vision":
        bases_t = tuple(int(s.strip(), 0) for s in args.bases.split(",") if s.strip())
        _emit({
            "base_as_h_in_tophat": base_as_h_in_tophat(args.x, args.y, bases=bases_t),
            "visual_spatial_qec_scene": visual_spatial_qec_scene(
                single_eye_fault=(0, args.fault_cam, permissive_rational(args.fault_delta))
            ),
            "collatz_visual_spatial_scene": collatz_visual_spatial_scene(
                args.collatz_x, steps_L=args.steps_L, q_shift=args.q_shift, bases=bases_t
            ),
        })
        return 0

    if args.cmd == "engines":
        run_all_dk = not any((args.flux, args.seked, args.extension, args.calibrate))
        res_dk: dict[str, Any] = {}
        if run_all_dk or args.flux:
            res_dk["flux"] = PRCTSwissMultitool.open_blade("flux", p=args.p, b=args.b)["detail"]
        if run_all_dk or args.seked:
            res_dk["seked"] = PRCTSwissMultitool.open_blade("seked", n=args.n)["detail"]
        if run_all_dk or args.extension:
            res_dk["extension"] = PRCTSwissMultitool.open_blade("extension")["detail"]
        if run_all_dk or args.calibrate:
            res_dk["calibrate"] = PRCTSwissMultitool.open_blade("calibrate", m=args.m, b=args.b)["detail"]
        _emit(res_dk)
        return 0

    if args.cmd == "reveal":
        rev_payload: Any = args.input
        if rev_payload and isinstance(rev_payload, str) and rev_payload.strip().startswith(("[", "{")):
            rev_payload = _payload_json(rev_payload)
        out_rev: dict[str, Any] = {}
        run_default_audits = (rev_payload is None) and not any((
            args.galois_audit, args.purify_contacts, args.horizon_decimation, args.harmonic_perspectives
        ))
        if args.galois_audit or run_default_audits:
            out_rev["theorem_37_galois_audit"] = not_nt_galois_self_closure_audit()
        if args.purify_contacts or run_default_audits:
            out_rev["theorem_38A_direct_contacts_and_non_curvature"] = purify_direct_contacts_and_non_curvature()
        if args.horizon_decimation or run_default_audits:
            out_rev["theorem_38B_purified_galois_horizon_decimation"] = purify_galois_closure_with_horizon_decimation()
        if args.harmonic_perspectives or run_default_audits:
            th39 = {
                "nine_harmonic_perspectives": verify_nine_harmonic_perspective_laws(),
                "modular_null_to_output_lift": verify_modular_null_to_output_lift(),
                "dynamic_horizon_binary_carry": audit_dynamic_horizon_binary_carry_and_coupled_tower(),
                "continuous_seam_and_hankel_substance_relation": verify_continuous_seam_and_hankel_substance_relation(),
            }
            th39["all_exact"] = all(part.get("all_exact") is True for part in th39.values())
            out_rev["theorem_39_harmonic_perspectives_null_lift_and_dynamic_carry"] = th39
        if rev_payload is not None:
            out_rev["unfolded_whole"] = reveal_from_nots_and_nts(rev_payload, max_rounds=args.max_rounds)
        _emit(out_rev)
        return 0

    if args.cmd == "perspective":
        out_per: dict[str, Any] = {}
        if args.stretch_j is not None:
            J_mat = _load_json_or_inline(args.stretch_j)
            G_mat = _load_json_or_inline(args.metric_g) if args.metric_g is not None else None
            out_per["flat_view_stretch"] = analyze_flat_view_stretch(J_mat, metric_g=G_mat)
        if args.blind_ring is not None:
            if args.observer is None:
                raise PRCTInputError("--blind-ring requires --observer '[x0, y0]'")
            out_per["three_landmark_blind_ring"] = check_three_landmark_blind_ring(
                _load_json_or_inline(args.blind_ring), _load_json_or_inline(args.observer)
            )
        if args.anchor_pos is not None:
            if args.anchor_vel is None:
                raise PRCTInputError("--anchor-pos requires --anchor-vel")
            out_per["moving_anchor_weight_kernel"] = compute_moving_anchor_weight_kernel(
                _load_json_or_inline(args.anchor_pos), _load_json_or_inline(args.anchor_vel)
            )
        if args.equipoise_roots is not None:
            out_per["neighbor_gap_equipoise"] = compute_neighbor_gap_equipoise(_parse_num_list(args.equipoise_roots))
        if args.hankel_atoms is not None or args.hankel_conj is not None:
            h_atoms = _parse_num_list(args.hankel_atoms) if args.hankel_atoms else []
            h_weights = _parse_num_list(args.hankel_weights) if args.hankel_weights else None
            h_conj = [tuple(row) for row in _load_json_or_inline(args.hankel_conj)] if args.hankel_conj else ()
            out_per["cauchy_binet_hankel"] = compute_cauchy_binet_hankel(
                h_atoms, real_weights=h_weights, conj_pairs=h_conj
            )
        if args.seam_center is not None:
            g_list = _parse_num_list(args.seam_g)
            ext_list = _parse_num_list(args.seam_extra) if args.seam_extra else []
            out_per["spectral_seam_thiele_discriminant"] = audit_spectral_seam_thiele_discriminant(
                center_c=permissive_rational(args.seam_center),
                g_values=g_list,
                extra_real_atoms=ext_list,
            )
        if args.shear_bridge is not None:
            sb_parts = [int(x.strip(), 0) for x in args.shear_bridge.split(":") if x.strip()]
            if len(sb_parts) not in (3, 4):
                raise PRCTInputError("--shear-bridge must be M:B:H or M:B:H:DELTA")
            m_sb, b_sb, h_sb = sb_parts[0], sb_parts[1], sb_parts[2]
            d_sb = sb_parts[3] if len(sb_parts) == 4 else 1
            out_per["shear_zero_gamma_bridge"] = verify_shear_zero_gamma_bridge(
                m=m_sb, b=b_sb, h=h_sb, non_multiple_delta=d_sb
            )
        if args.anti_topography:
            out_per["anti_topography_gate"] = audit_anti_topography_principle()
        if args.tessellation:
            from .tessellation import audit_unbounded_tessellation_and_cartography

            out_per["unbounded_tessellation_and_cartography"] = audit_unbounded_tessellation_and_cartography()
        if not out_per:
            from .tessellation import audit_unbounded_tessellation_and_cartography

            out_per = {
                "anti_topography_gate": audit_anti_topography_principle(),
                "unbounded_tessellation_and_cartography": audit_unbounded_tessellation_and_cartography(),
                "nine_harmonic_perspectives": verify_nine_harmonic_perspective_laws(),
                "continuous_seam_and_hankel": verify_continuous_seam_and_hankel_substance_relation(),
                "spectral_seam_thiele_discriminant": audit_spectral_seam_thiele_discriminant(),
                "shear_zero_gamma_bridge": verify_shear_zero_gamma_bridge(),
            }
        _emit(out_per)
        return 0

    if args.cmd == "tessellate":
        from .tessellation import (
            audit_asymmetric_window_resolution,
            audit_cylinder_tower_ut6,
            audit_rankfree_bit_chart_ut6_ut7,
            audit_real_data_early_collapse,
            audit_spectral_gap_ut8b,
            audit_unbounded_tessellation_and_cartography,
            check_early_collapse_trap,
            enumerate_reassociation_fan_ut3,
        )

        has_specific = any((
            args.ut6_ut7,
            args.asymmetric,
            args.check_ut2 is not None,
            args.reassociate is not None,
            args.cylinder_tower is not None,
            args.ut8b,
            args.collapse_data is not None,
            args.collapse_csv is not None,
        ))
        run_all_ts = args.all or not has_specific
        if run_all_ts:
            out_ts = audit_unbounded_tessellation_and_cartography()
            if (args.m, args.b) != (7, 10):
                out_ts["asymmetric_window_resolution"] = audit_asymmetric_window_resolution(m=args.m, b=args.b)
                out_ts["all_exact"] = bool(out_ts["all_exact"] and out_ts["asymmetric_window_resolution"]["all_exact"])
        else:
            out_ts = {}
            ok_ts = True
            if args.ut6_ut7:
                u67 = audit_rankfree_bit_chart_ut6_ut7()
                out_ts["ut6_ut7_rankfree_bit_chart"] = u67
                ok_ts = ok_ts and bool(u67["all_exact"])
            if args.asymmetric:
                aw = audit_asymmetric_window_resolution(m=args.m, b=args.b)
                out_ts["asymmetric_window_resolution"] = aw
                ok_ts = ok_ts and bool(aw["all_exact"])
            if args.check_ut2 is not None:
                ec = check_early_collapse_trap(args.lens, args.check_ut2)
                out_ts["early_collapse_ut2"] = ec
            if args.reassociate is not None:
                leaves_int = [int(tok.strip(), 0) for tok in args.leaves.split(",") if tok.strip()]
                rf = enumerate_reassociation_fan_ut3(args.reassociate, leaves_int)
                out_ts["reassociation_fan_ut3"] = rf
                ok_ts = ok_ts and bool(rf["all_exact"])
            if args.cylinder_tower is not None:
                ct = audit_cylinder_tower_ut6(args.cylinder_tower)
                out_ts["ut6_cylinder_tower"] = ct
                ok_ts = ok_ts and bool(ct["all_exact"])
            if args.ut8b:
                eigs_int = [int(tok.strip(), 0) for tok in args.spectrum.split(",") if tok.strip()]
                u8b = audit_spectral_gap_ut8b(eigs_int)
                out_ts["ut8b_spectral_gap"] = u8b
                ok_ts = ok_ts and bool(u8b["all_exact"])
            if args.collapse_data is not None:
                vals_c = _parse_num_list(args.collapse_data)
                rc = audit_real_data_early_collapse(vals_c, step=args.step, mode=args.mode)
                out_ts["real_data_early_collapse"] = rc
                ok_ts = ok_ts and bool(rc["ut1_telescoping_exact"])
            if args.collapse_csv is not None:
                csv_c: Any = Path(args.collapse_csv) if Path(args.collapse_csv).exists() else args.collapse_csv
                sc_c = PreparedScene.from_any(csv_c)
                if not sc_c.rows:
                    raise PRCTInputError(f"no rows loaded from {args.collapse_csv!r}")
                col_c = args.col if args.col is not None else sc_c.cols[-1]
                if col_c not in sc_c.col_index:
                    raise PRCTInputError(f"unknown column {col_c!r}; available={sc_c.cols}")
                idx_c = sc_c.col_index[col_c]
                vals_csv = [r[idx_c] for r in sc_c.rows]
                rc = audit_real_data_early_collapse(vals_csv, step=args.step, mode=args.mode)
                rc["column"] = col_c
                out_ts["real_data_early_collapse"] = rc
                ok_ts = ok_ts and bool(rc["ut1_telescoping_exact"])
            if "early_collapse_ut2" not in out_ts:
                out_ts["all_exact"] = ok_ts
            elif len(out_ts) > 1:
                out_ts["additional_checks_passed"] = ok_ts
        _emit(out_ts)
        return 0 if out_ts.get("all_exact", out_ts.get("additional_checks_passed", True)) else 1

    if args.cmd == "anti-mirror":
        from .tessellation import (
            audit_anti_hall_of_mirrors,
            audit_operating_operators,
            audit_user_reflexive_drift,
            detect_downstream_consensus_mirage,
        )

        if args.operators:
            out_am = audit_operating_operators()
            _emit(out_am)
            return 0 if out_am.get("all_exact", True) else 1
        if args.drift:
            out_am = audit_user_reflexive_drift(
                args.x0,
                args.delta,
                step=args.step,
                mode=args.mode,
                modulus=args.modulus,
                steps=args.steps,
            )
            _emit(out_am)
            return 0
        if args.views is not None:
            views_obj = _load_json_or_inline(args.views)
            out_am = detect_downstream_consensus_mirage(views_obj)
            _emit(out_am)
            return 0
        if args.csv is not None:
            csv_src: Any = Path(args.csv) if Path(args.csv).exists() else args.csv
            sc_am = PreparedScene.from_any(csv_src)
            if not sc_am.rows:
                raise PRCTInputError(f"no rows loaded from {args.csv!r}")
            views_csv = {c: [r[i] for r in sc_am.rows] for i, c in enumerate(sc_am.cols)}
            out_am = detect_downstream_consensus_mirage(views_csv)
            _emit(out_am)
            return 0
        out_am = audit_anti_hall_of_mirrors()
        _emit(out_am)
        return 0 if out_am.get("all_exact", True) else 1

    if args.cmd == "bitspace":
        from .bitspace import (
            audit_bitspace_playdough,
            audit_layout_vs_value_middle,
            classify_binary_operator,
            coprime_phase_dissolve,
            rrns_crt_membrane,
            self_audit_package,
        )

        if args.self_audit:
            out_bs = self_audit_package()
            _emit(out_bs)
            return 0 if out_bs.get("all_exact") else 1
        if args.classify is not None:
            op_map: dict[str, Callable[[int, int], int]] = {
                "xor": lambda a, b: a ^ b,
                "and": lambda a, b: a & b,
                "or": lambda a, b: a | b,
                "add": lambda a, b: a + b,
                "nand": lambda a, b: ~(a & b),
                "nor": lambda a, b: ~(a | b),
                "xnor": lambda a, b: ~(a ^ b),
                "mul": lambda a, b: a * b,
                "sub": lambda a, b: a - b,
            }
            op_k = str(args.classify).strip().lower()
            if op_k not in op_map:
                raise PRCTInputError(f"unknown --classify operator {args.classify!r}; choose from {sorted(op_map)}")
            _emit(classify_binary_operator(op_map[op_k], width=args.width))
            return 0
        if args.phase is not None:
            nums_p = [int(x.strip(), 0) for x in args.phase.split(",") if x.strip()]
            _emit(coprime_phase_dissolve(nums_p))
            return 0
        if args.layout is not None:
            em_v = [int(x.strip(), 0) for x in args.layout[0].split(",") if x.strip()]
            rc_v = [int(x.strip(), 0) for x in args.layout[1].split(",") if x.strip()]
            _emit(audit_layout_vs_value_middle(em_v, rc_v, lane_width=args.lane_width))
            return 0
        if args.crt is not None:
            perts: list[tuple[int, int]] = []
            if args.perturb:
                for tok in args.perturb.split(","):
                    if ":" not in tok:
                        raise PRCTInputError("--perturb entries must be 'channel:delta'")
                    c_s, d_s = tok.split(":", 1)
                    perts.append((int(c_s.strip(), 0), int(d_s.strip(), 0)))
            _emit(rrns_crt_membrane(args.crt, perturbations=perts))
            return 0
        out_bs = audit_bitspace_playdough()
        _emit(out_bs)
        return 0 if out_bs.get("all_exact") else 1

    parser.print_help()
    return 0


__all__ = ['_EMIT_MODE_CTX', '_dispatch_cli', '_emit', '_format_summary', 'build_parser', 'main']


if __name__ == "__main__":
    raise SystemExit(main())
