"""Exhaustive zero-dependency self-test harness (Suites 1-101) passing identically under python3 -O."""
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
import tempfile
import threading
from typing import Any, Callable, Iterable, Mapping, Optional, Sequence
import urllib.request

from ._core import (
    PRCTInputError,
    PRCTResourceLimit,
    PRCT_CONCEPT_MAP,
    PRCT_CROSS_FIELD_GLOSSARY,
    PRCT_DISAMBIGUATIONS,
    PRCT_DOMAIN_PROFILES,
    PRCT_FOUR_FACES,
    VISUAL_SPATIAL_QEC_OPERATORS,
    _EXACT_RATIONAL_RE,
    _cf_to_poly_pair_q,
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
    format_balance_for_domain,
    infer_domain,
    lookup_glossary,
    map_domains,
    mat_inv_q,
    mat_mul_q,
    normalize_cell_status,
    normalize_domain_name,
    permissive_rational,
    phi_m_profile,
    poly_divmod_q,
    poly_monic_gcd_q,
    poly_trim_q,
    popcount,
    positive_int,
    require,
    rref_fraction,
    translate_label,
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
    clock_from_contacts,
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
    lane_masks,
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
    rank_one_order,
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
    AtLeast, AtMost, CertifiedCompletionEngine, CertifiedInterval,
    InformationAndCausationEngine, VOID, scope_enlargement_audit,
    smith_normal_form_Z, solve_diophantine_Z, verify_snf_torsion_failing_twin,
)
from .silicon import (
    BF16SecdedInplace, BoundedContextEngine, EpochInverse844, EpochResonanceContext,
    ExactDotF40, GF16ZeroByteECC, GapNotSpaceCodec, JewelGemvEngine,
    M61, MersenneTessLocalizer, SafetensorsBinaryScanner, SubstrateWitness4Polarity,
    Wind13Codec, _WIND13_EXACT_RATIOS, _bf16_to_exact_fraction, _fraction_to_bf16_high_byte,
    audit_carrier_bias, run_one_maximum_potential_showcase,
)
from .one import (
    CarrierKind, ClosureEngine, ObservationPacket, PRCTCarrier, PRCTSwissMultitool,
    PRCTWhole, PRCT_MULTITOOL_ASPECTS, Persistence,
    _auto_detect_cowork_mode, _rows_are_binary01,
    analyze, cowork_auto_pipeline, reveal_from_nots_and_nts, showcase,
)
from .workbench import (
    audit_safetensors_weights, causal_effect, check_interval, compare,
    generate_report, heal_weights, inspect as wb_inspect, make_report_httpd,
    protect_weights, scan_safetensors, showcase_plain_summary,
    solve as wb_solve, stream_table_audit,
)


_SUITE_IDS = frozenset(f"{i:02d}" for i in range(1, 102))


def _suite_result(completed: list[tuple[str, str, int]]) -> dict[str, Any]:
    # The handbook promises suites 01 through 101. Deriving that promise
    # from the surviving calls would let deletion remove its own evidence.
    missing = set(_SUITE_IDS)
    suites = []
    for name, body, count in completed:
        number = name.partition("_")[0]
        if body != "s" + number or number not in missing:
            raise AssertionError(f"Unexpected, repeated or mismatched suite {name}: {body}")
        if count <= 0:
            raise AssertionError(f"No checks ran in suite {name}")
        missing.remove(number)
        suites.append({"suite": name, "checks": count, "status": "PASS"})
    if missing:
        raise AssertionError(f"Missing suites: {', '.join(sorted(missing))}")
    return {
        "status": "ALL_PASS",
        "suite_count": len(suites),
        "total_checks": sum(s["checks"] for s in suites),
        "suites": suites,
    }


def run_self_test() -> dict[str, Any]:
    """Run the numbered suites and report each one's completed checks."""
    checks_passed = 0
    completed: list[tuple[str, str, int]] = []

    def require(cond: bool, msg: str) -> None:
        nonlocal checks_passed
        if not cond:
            raise AssertionError(msg)
        checks_passed += 1

    def run_suite(name: str, fn: Callable[[], None]) -> None:
        before = checks_passed
        fn()
        # A registration in the source can survive an empty or skipped body.
        completed.append((name, fn.__name__, checks_passed - before))

    # 01. ASCII & Type safety
    def s01() -> None:
        sig = ascii_prct_signature()
        require(sig["complement_str"] == "/-<+", "ASCII PRCT complement mismatch")
        require(typed_reading_key(True) != typed_reading_key(1), "bool/int collided")
        require(typed_reading_key(False) != typed_reading_key(0), "bool/zero collided")
        require(typed_reading_key(("null", "NA")) != typed_reading_key("NA"), "null/str collided")
        try:
            exact_rational(True)
            require(False, "exact_rational must reject bool")
        except PRCTInputError:
            checks_passed_tmp = True
            require(checks_passed_tmp, "caught bool")
        try:
            rref_fraction([[1, 2], [3]])
            require(False, "ragged RREF must raise")
        except PRCTInputError:
            require(True, "caught ragged matrix")

    run_suite("01_ascii_type_safety_guards", s01)

    # 02. Exact RREF + Bareiss determinant
    def s02() -> None:
        A = [[2, 1, -1], [-3, -1, 2], [-2, 1, 2]]
        b = [8, -11, -3]
        sol = rref_fraction(A, b)
        require(sol["status"] == "unique", "RREF 3x3 should be unique")
        require(sol["particular"] == (Fraction(2), Fraction(3), Fraction(-1)), "RREF 3x3 wrong solution")
        require(bareiss_det([[2, 1, -1], [-3, -1, 2], [-2, 1, 2]]) == -1, "Bareiss det mismatch")
        inc = rref_fraction([[1, 1], [1, 1]], [1, 2])
        require(inc["status"] == "incompatible", "Expected incompatible")
        cert = inc["incompatibility_certificate"]
        require(cert == (Fraction(-1), Fraction(1)) or cert == (Fraction(1), Fraction(-1)), "Bad left null")

    run_suite("02_exact_rref_and_bareiss", s02)

    # 03. RoleTriad & Linear/Nonlinear Operator Zipper
    def s03() -> None:
        rt = RoleTriad(5, 12)
        require(rt.R == 7 and rt.flip().R == -7 and rt.flip().flip() == rt, "RoleTriad involution")
        S1 = [[Fraction(1), Fraction(2)], [Fraction(0), Fraction(1)]]
        D1 = [[Fraction(2), Fraction(1)], [Fraction(-1), Fraction(3)]]
        S2 = [[Fraction(1), Fraction(-1)], [Fraction(1), Fraction(2)]]
        D2 = [[Fraction(3), Fraction(0)], [Fraction(2), Fraction(1)]]
        zres = linear_operator_zipper([S1, S2], [D1, D2], [4, -7])
        require(zres["exact_match"], "Linear zipper mismatch")
        nres = nonlinear_operator_zipper(lambda t: t * t, lambda t: t * t + t, lambda x: x, lambda x: x + 1, 5)
        require(nres["exact_match"] and nres["nonlinear_discrepancy"] != 0, "Nonlinear zipper failed")

    run_suite("03_triad_and_zippers", s03)

    # 04. Nonlinear Placed Triangle Curvature Defect
    def s04() -> None:
        tri = nonlinear_placed_triangle(2, 5, 30, lambda x: x * x, lambda y: y * y + 1, lambda x: x ** 4 + 2)
        require(tri["defect"] == tri["direct_curvature"], "Nonlinear triangle defect identity failed")
        require(tri["defect"] == (2 * 2) ** 2 + 1 - (2 ** 4 + 2), "Wrong direct curvature")

    run_suite("04_nonlinear_placed_triangle", s04)

    # 05. Schreier Multi-Hop [2^r-1, 2^r-1-r, 3] Zipper (r=3 exhaustive + r=4)
    def s05() -> None:
        for r in (3, 4):
            n_syn = 1 << r
            if r == 3:
                for a, b, c in product(range(n_syn), repeat=3):
                    lhs = schreier_cocycle_r(a, b, r) ^ coset_leader_r(a ^ b, r) ^ coset_leader_r(c, r) ^ coset_leader_r(a ^ b ^ c, r)
                    rhs = schreier_cocycle_r(b, c, r) ^ coset_leader_r(a, r) ^ coset_leader_r(b ^ c, r) ^ coset_leader_r(a ^ b ^ c, r)
                    require(lhs == rhs, "Schreier 2-cocycle associativity failed")
            rng = random.Random(20261118 + r)
            for _ in range(30):
                n_bits = (1 << r) - 1
                hops = [rng.randrange(1 << n_bits) for _ in range(8)]
                zres = schreier_multihop_zipper(hops, r)
                require(zres["exact_match"] and zres["cocycle_syndrome"] == 0, "Multi-hop zipper failed")

    run_suite("05_schreier_multihop_zipper", s05)

    # 06. Integer Hamming Carry 2-Cocycle & Sierpinski Involution (PRCT.13-14b)
    def s06() -> None:
        for s in range(8):
            for t in range(8):
                ic = integer_hamming_carry_cocycle(s, t)
                require(ic["H_times_kappa_Z"] == (0, 0, 0) and ic["mod2_equals_schreier"], "PRCT.13 kappa_Z")
        z_wt = [Fraction(1, 4), Fraction(1, 4), Fraction(0), Fraction(1, 4), Fraction(0), Fraction(0), Fraction(1, 4)]
        si = sierpinski_involution_7(z_wt)
        require(si["complement_identity_holds"] and si["H_delta_identity_holds"], "PRCT.14a-b Sierpinski")
        require(si["H_z"] == (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)) and si["I_z"] != tuple(z_wt), "witness z != I(z)")

    run_suite("06_prct13_prct14_sierpinski", s06)

    # 07. Universal Rational Hamming Gram Inverse (r=2,3,4)
    def s07() -> None:
        for r in (2, 3, 4):
            n = (1 << r) - 1
            vec = [Fraction(i * 3 - 2, i + 1) for i in range(n)]
            sp = rational_hamming_r_split(vec, r)
            require(sp["orthogonal_split_exact"], f"Rational split failed at r={r}")
            # Verify idempotence P^2 z == P z
            sp2 = rational_hamming_r_split(sp["Pz_kernel"], r)
            require(sp2["Pz_kernel"] == sp["Pz_kernel"], "Projector not idempotent")

    run_suite("07_universal_gram_inverse_r2_3_4", s07)

    # 08. S_7 30/172/840 Dichotomy & PG(3,2) Rulings
    def s08() -> None:
        dich = enumerate_s7_f2_vs_q_dichotomy()
        require(dich["f2_kernels"] == 30, "Expected 30 F2 kernels")
        require(dich["q_projectors"] == 840, "Expected 840 Q projectors")
        require(dich["f2_intersection_subspaces"] == 172, "Expected 172 subspaces")
        require(dich["subspace_dim_histogram"] == {1: 1, 2: 35, 3: 105, 4: 30, 7: 1}, "Wrong dim histogram")
        require(dich["pairwise_kernel_even_contacts"] == {"disjoint_even_1": 120, "point_even_2": 210, "line_even_4": 105}, "Wrong PG(3,2) contacts")

    run_suite("08_s7_30_172_840_pg32", s08)

    # 09. Extended [8,4,4] Punctures, Pinned Advancement & Loop-Free GF(8) Popcount
    def s09() -> None:
        for w8 in range(256):
            p, m = h8_syndrome(w8)
            for pin in range(8):
                w7 = puncture_hamming8_at(w8, pin)
                if p == 0:
                    require(extend_hamming8_at(w7, pin) == w8, "Even word extend/puncture failed")
                syn7 = hamming7_canon_syn(w7)
                # Punctured syndrome equals moment ^ (pin if parity else 0)
                require(syn7 == (m ^ (pin if p else 0)), "Puncture syndrome identity failed")
        for pin in (0, 3, 7):
            adv = advance_pinned_code_844(pin, 0x55, 0x2D)
            require(adv["in_rm13"], "Pinned [8,4,4] correction must lie in RM(1,3)")
        for w in range(128):
            lf = rx_read7_popcount_loopfree(w)
            require(lf["popcount_formula"] == popcount(w), f"Loop-free GF(8) popcount failed at {w}")

    run_suite("09_844_punctures_and_gf8_popcount", s09)

    # 10. Higgs-Yukawa Symplectic [7,4,3]/[8,4,4] Pin Intertwiner
    def s10() -> None:
        hy = higgs_yukawa_css_intertwiner_check()
        require(hy["dim_D"] == 8 and hy["dim_D1"] == 8 and hy["gram_scale"] == 8.0, "CSS sizes")
        require(hy["cc7_intertwines_higgs"] and hy["cc7_sq_equals_minus_I"], "CC7 quaternionic check failed")
        require(hy["naive_844_breaks_to_plus_I"] and hy["pin_localized_844_restores_minus_I_for_all_8_pins"], "Pin [8,4,4] repair failed")

    run_suite("10_higgs_yukawa_css_pin_intertwiner", s10)

    # 11. 256-Mode Automaton, Klein-4 VCRN, RM(3,3), rx_lens8 & Byte Aperture
    def s11() -> None:
        seen_ap = set()
        for b in range(256):
            rm = rm33_anf_mobius(b)
            require(rm["involution_exact"], "RM(3,3) Mobius involution failed")
            k4 = klein4_vcrn_sheets(b)
            require(k4["not_cancel_at_r"] == 1 and k4["v_c_commute"], "Klein-4 Q128 cancellation failed")
            dec = b256_decode(b)
            require(b256_encode(dec["sheet_bit"], dec["basin4"], dec["syn3"]) == b, "B256 encode/decode")
            bank, s, ki = split_byte_aperture(b)
            seen_ap.add((bank, s, ki))
            require(recompose_byte_aperture(bank, s, ki) == b, "Byte aperture recompose failed")
        require(len(seen_ap) == 256, "Byte aperture must biject onto 256 triples")
        lens = rx_lens8(0xCA, 0x37, 0x51)
        require(lens["xor_sum_equals_whole"] and lens["un_is_codeword8"], "rx_lens8 failed")
        aut = Automaton256Sitter()
        r1 = aut.step("PUSH", b"sensor_alpha")
        r2 = aut.step("POP", b"sensor_beta")
        require(r1["kappa_in_kerH"] and r2["kappa_in_kerH"], "Automaton kappa must lie in ker H")
        cc = chiral_contact_word(0x5A, 0xC3)
        require(cc["integer_diff"] == cc["exact_diff"], "Chiral contact identity failed")

    run_suite("11_automaton_256_klein4_aperture", s11)

    # 12. Scene-Free Non-XOR PreparedScene, Mobius `mixed` & Cardinal Balance
    def s12() -> None:
        # Check 3-row non-XOR disagreement support counterexample
        non_xor_rows = [("a", 0, 0), ("b", 1, 0), ("c", 0, 1)]
        sc = PreparedScene(non_xor_rows, ("id", "x", "y"))
        rel = sc.scene_prct_relation(0, ("x", "y"))
        require(rel["xor_closed"] is False, "3-row asymmetric supports must NOT be XOR closed")
        require(rel["mobius_identity_exact"], "Descending poset Mobius identity failed")
        require(rel["cardinals"]["U_unresolved"] + rel["cardinals"]["N_excluded"] == rel["cardinals"]["M_total"], "Cardinals failed")
        # Duplicate row occurrence preservation!
        dup_rows = [[1, "A"], [1, "A"], [2, "B"], [2, "B"], [2, "B"]]
        sc_dup = PreparedScene(dup_rows, ("p", "q"))
        ma = sc_dup.mutual_availability_audit(["p"], ["q"])
        require(ma["mutually_available"] and ma["occurrence_fibers_preserved"], "Duplicate fibers must be preserved")

    run_suite("12_scene_free_non_xor_and_occurrences", s12)

    # 13. 6-State Negative Spectrum, L1c Target-Without-Source & Minimal Probes + Bellman
    def s13() -> None:
        # Construct clinical/sensor dataset where `id` is ADDRESS, nulls exist, and one query pins L1c!
        rows = [
            ["ID_1", 1, 0, None, "SAFE", "S1"],
            ["ID_2", 1, 0, 0,    "SAFE", "S2"],  # Same target SAFE despite different NA & source S1!=S2 (L1c!)
            ["ID_3", 0, 1, 1,    "RISK", "S3"],
            ["ID_4", 0, 0, 1,    "RISK", "S4"],
            ["ID_5", 1, 1, 1,    "ALERT", "S5"],
        ]
        sc = PreparedScene(rows, ("patient_id", "biomarker_a", "biomarker_b", "biomarker_c", "risk", "source_state"))
        roles = sc.classify_columns()
        require(roles["patient_id"]["role"] == "ADDRESS" and roles["biomarker_a"]["role"] == "READER", "Auto role failed")
        require(roles["biomarker_c"]["has_nulls"] and roles["biomarker_c"]["null_rows"] == 1, "Null tracking failed")
        q_l1c = sc.query_implicative({"biomarker_a": 1, "biomarker_b": 0}, target_col="risk")
        require(q_l1c["ARE_count"] == 2 and q_l1c["NT_ambiguity"] == 1, "Expect 2 surviving rows (NT=1)")
        require(q_l1c["target_status"]["l1c_target_without_source"] is True, "Failed L1c target-without-source")
        q_void = sc.query_implicative({"biomarker_a": 1, "biomarker_b": 0, "risk": "ALERT"})
        require(q_void["VOID"] and len(q_void["minimal_void_conflicts"]) >= 1, "Failed VOID minimal conflict")
        plan = sc.plan_target_probes("risk")
        require(plan["status"] == "complete" and plan["independent_verification_ok"], "Minimal probe planner failed")
        # Every selected reading must have its own source-level necessity witness.
        redundant_rows = [(0,0,"low"),(0,0,"low"),(1,1,"high"),(1,1,"high")]
        redundant = PreparedScene(redundant_rows, ("a","b","t"))
        proof = redundant.plan_target_probes("t", include_addresses=True)
        require(proof["minimal_scopes"] == [["a"],["b"]]
                and proof["independent_verification_ok"], "Alternative suppliers lost")
        for scope, evidence in zip(proof["minimal_scopes"], proof["minimal_scope_witnesses"]):
            require(set(evidence) == set(scope), "Missing necessity witness")
            for reading, (u,v) in evidence.items():
                k = redundant.cols.index(reading)
                require(redundant_rows[u][k] != redundant_rows[v][k]
                        and redundant_rows[u][2] != redundant_rows[v][2],
                        "Necessity witness does not distinguish target")
        from unittest.mock import patch
        from . import tables as table_module
        for invalid in ([frozenset({0,1})], []):
            with patch.object(table_module, "_minimal_transversals", return_value=invalid):
                bad = redundant.plan_target_probes("t", include_addresses=True)
                require(not bad["independent_verification_ok"], "False scope certificate accepted")
        impossible = PreparedScene([(0,"low"),(0,"high")], ("a","t"))
        conflict = impossible.plan_target_probes("t", include_addresses=True)
        require(conflict["status"] == "impossible" and conflict["collision_witness"] == (0,1)
                and conflict["independent_verification_ok"], "Lost impossibility witness")
        try:
            _minimal_transversals([frozenset({0,1}),frozenset({1,2})], max_candidates=2)
        except PRCTResourceLimit:
            pass
        else:
            require(False, "Retained candidate bypassed declared resource budget")
        # Compare Bellman adaptive <= static
        adapt_rows = [[0, 0, 0, 0], [0, 0, 1, 1], [1, 0, 0, 2], [1, 1, 0, 3]]
        sc_ad = PreparedScene(adapt_rows, ("a", "b", "c", "t"))
        pl_ad = sc_ad.plan_target_probes("t")
        require(pl_ad["minimum_static_readings"] == 3 and pl_ad["minimum_worst_case_adaptive_readings"] == 2, "R35 static=3 adaptive=2 check failed")

    run_suite("13_negative_spectrum_l1c_and_bellman", s13)

    # 14. Reciprocal Surface Kernel Theorem & Continuation Defect
    def s14() -> None:
        # All ternary columns on n labelled occurrences, including repeats.
        n_ok = 0
        for n in range(1, 5):
            funcs = list(product(range(3), repeat=n))
            for f in funcs:
                for g in funcs:
                    res = reciprocal_surface_match(f, g)
                    expected = len(set(zip(f, g))) == len(set(f)) == len(set(g))
                    require(res["kernels_equal"] == expected, "Incorrect class correspondence")
                    if res["kernels_equal"]:
                        require(res["induced_bijection"] == list(dict.fromkeys(zip(f, g))),
                                "Bijection must agree at every occurrence")
                    n_ok += 1
        require(n_ok == 9 + 81 + 729 + 6561, "Reciprocal checks count")
        # Continuation defect witness: matching snapshots with noncommuting transitions
        res_tr = reciprocal_surface_match(
            ("0", "1"), ("a", "b"),
            transitions_f=((0, 1), (1, 0)),
            transitions_g=(("a", "a"), ("b", "b")),
        )
        require(res_tr["kernels_equal"] and res_tr["continuation_defect"]["commutes"] is False, "Expected continuation defect")
        res_tr_ret = reciprocal_surface_match(
            ("0", "1"), ("a", "b"),
            transitions_f=((0, 1), (1, 0)),
            transitions_g=(("a", "b"), ("b", "a")),
        )
        require(res_tr_ret["continuation_defect"]["commutes"] is True, "Returned continuation should commute")

        swap = ((0, 1), (1, 0))
        for u, v in ((False, 0), (True, 1), (0, 0.0), ([0], (0,)), (None, 0)):
            good = reciprocal_surface_match(("a", "b"), (u, v), transitions_f=swap,
                                            transitions_g=((u, v), (v, u)))
            bad = reciprocal_surface_match(("a", "b"), (u, v), transitions_f=swap,
                                           transitions_g=((u, u), (v, v)))
            require(good["continuation_defect"]["commutes"], "Valid typed swap rejected")
            defect = bad["continuation_defect"]
            require(not defect["commutes"] and defect["defect_size"] == 4,
                    "Typed swap and loops must differ at four edges")
            a, b = (typed_reading_key(normalize_cell_status(t)) for t in (u, v))
            require(set(defect["typed_witnesses"]) ==
                    {("f", 0, b), ("f", 1, a), ("g", 0, a), ("g", 1, b)},
                    "Wrong typed destination or route")
        const = reciprocal_surface_match((" x ", "x"), ("v", " v "), transitions_f=swap,
                                         transitions_g=((" v", "v "),))
        require(const["trivial_constant_display"] and const["induced_bijection"] == [("x", "v")]
                and const["continuation_defect"]["commutes"], "Inconsistent normalization")
        partial = reciprocal_surface_match(("x", "x"), ("v", "v"), transitions_f=((0, 1),),
                                           transitions_g=(("v", "v"),))
        require(partial["continuation_defect"]["defect_witnesses"] == [(1, "v")],
                "Repeated source lost an occurrence")
        report = compare((" x ", "x", "y"), (False, 0, 1))
        require(report["answer"]["ambiguous_occurrences"] == [0, 1]
                and report["packet"]["AFT_lift"] == 2, "Sequence report lost a collision")
        require(compare((" x ", "x"), ("v", "v"))["answer"]["trivial_constant_display"],
                "Constant relabeling missing in sequence report")

    run_suite("14_reciprocal_kernel_and_continuation", s14)

    # 15. R35 Minimal Forbidden Partials (nKots)
    def s15() -> None:
        # 4-bit even-parity relation (8 rows of 16) + custom forbidden clause
        even_rows = [[a, b, c, a ^ b ^ c] for a, b, c in product((0, 1), repeat=3)]
        nk = minimal_forbidden_partials_nkots(even_rows, col_names=("a", "b", "c", "d"))
        require(nk["attained_cardinality"] == 8 and nk["excluded_cardinality"] == 8, "8 even rows")
        require(nk["nkot_count"] == 8 and nk["support_reconstruction_exact"], "8 odd 4-tuples are minimal nKots")
        # Pair-forbidden witness (no {c0=1, c1=1})
        rows3 = [[0, 0, 0], [0, 1, 1], [1, 0, 1]]
        nk2 = minimal_forbidden_partials_nkots(rows3, col_names=("x", "y", "xor"))
        require(any(set(d.items()) == {("x", 1), ("y", 1)} for d in nk2["nkots"]) and nk2["support_reconstruction_exact"], "Expected {x:1,y:1} nKot")

    run_suite("15_r35_minimal_forbidden_nkots", s15)

    # 16. R34/R35 Joint View Audit, Irredundant Repair & Conditional Count Audit
    def s16() -> None:
        parity_rows = [[a, b, c] for a, b, c in product((0, 1), repeat=3) if (a ^ b ^ c) == 0]
        rep = audit_and_repair_views(parity_rows, ("a", "b", "c"), {"AB": ["a", "b"], "AC": ["a", "c"], "BC": ["b", "c"]})
        require(rep["status"] == "repaired" and rep["least_sufficient_added_projection_arity"] == 3, "Parity repair failed")
        require(rep["spurious_count"] == 4 and rep["repair_verified"], "Parity spurious count should be 4")
        blocked = audit_and_repair_views(parity_rows, ("a", "b", "c"), {"AB": ["a", "b"], "BC": ["b", "c"]}, max_arity=2)
        require(blocked["status"] == "blocked_by_scope_limit", "max_arity=2 must block parity repair")
        # Support factorizes while integer counts do NOT factorize (`way` vs independent)
        w_rows = [[0, 0, 0], [0, 1, 0], [1, 0, 0], [1, 1, 0], [1, 1, 1]]
        cca = conditional_count_audit_rows(w_rows, ("x", "y", "h"), ["x"], ["y"], ["h"])
        cca_marg = conditional_count_audit_rows([r[:2] for r in w_rows], ("x", "y"), ["x"], ["y"])
        require(cca["support_factorizes"] and cca_marg["support_factorizes"] and not cca_marg["counts_factorize"], "Count audit failed")

    run_suite("16_view_join_repair_and_count_audit", s16)

    # 17. S_n Pressure, Arbitrary Residuals, Praat Weights & Ensemble Form-Diff
    def s17() -> None:
        res = analyze_arbitrary_residuals(
            [10, 12, 15, 9, 11, 14, 13, 16, 10, 22],
            ensemble_rows=[
                [10, 12, 15, 9, 11, 14, 13, 16, 10, 22],
                [12, 12, 13, 11, 11, 12, 13, 14, 12, 20],
            ],
        )
        require(res["sn_pressure"]["pressure_sum_is_zero"] and res["sn_pressure"]["pin_reconstruction_exact"], "S_n pressure failed")
        require(res["differences"]["comparison_cocycle_closed"], "Difference triangles failed")
        require(res["sliding_743_count"] == 4, "Expected 4 sliding 7-windows on length-10")
        require(res["ensemble_form_diff"]["outlines_zero_sum"], "Ensemble outlines must sum to 0 per coordinate")
        # Largest magnitude entry gets highest Praat weight!
        require(res["praat_outlier_weights"][-1] > res["praat_outlier_weights"][0], "Praat weight failed to upweight outlier")

    run_suite("17_sn_pressure_and_arbitrary_residuals", s17)

    # 18. Injective Raw Holonomy Cleave Wrapper + Rational Schur Covariance Split
    def s18() -> None:
        vals = [Fraction(-7, 3), Fraction(0), Fraction(11, 5), Fraction(19, 4), Fraction(2, 7)]
        for mode in ("quantize", "round", "truncate", "rebin"):
            fa, lb = make_cleave_pair(mode, Fraction(1, 3))
            wrapped = wrap_lossy_cleave(vals, fa, lb)
            require(wrapped["zero_loss_exact"], f"Cleave wrapper {mode} lost information")
        sch = schur_covariance_split(
            [2, -1, 3],
            [[4, 1, 0], [1, 3, 1], [0, 1, 2]],
            [[1, 1, 0], [0, 0, 1]],
        )
        require(sch["schur_exact"] and sch["chi2_hidden_retained"] > 0, "Schur covariance split failed")

    run_suite("18_injective_cleave_and_schur_split", s18)

    # 19. Rational Discrete Hodge-Helmholtz Graph Tomography & Fault Localization
    def s19() -> None:
        # 4-vertex diamond with single corrupted chord edge (2->3) carrying +5 error!
        phi_true = (Fraction(0), Fraction(3), Fraction(7), Fraction(10))
        edges_clean = [(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 3), (1, 2, 4)]
        hh_clean = hodge_helmholtz_graph_solve(4, edges_clean)
        require(hh_clean["exact_conservative"] and hh_clean["hodge_orthogonality_exact"], "Clean graph must have 0 curl")
        require(hh_clean["potential_phi"] == phi_true, "Exact potential recovery failed")
        edges_corrupt = [(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)]
        hh_bad = hodge_helmholtz_graph_solve(4, edges_corrupt)
        require(hh_bad["hodge_orthogonality_exact"] and not hh_bad["exact_conservative"], "Corrupted graph curl")
        require(len(hh_bad["nonzero_cycles"]) >= 1, "Fundamental chord cycle failed to detect corruption")

    run_suite("19_discrete_hodge_helmholtz_graph", s19)

    # 20. R35 Functional Carry Return
    def s20() -> None:
        fc_u = functional_carry_solve([1, 2, 0], [2, 2, 2], [1, 1, 1])
        require(fc_u["status"] == "unique" and fc_u["determinant"] == Fraction(7), "Expected det=7 on 3-cycle")
        # det == 0 cycle with nonzero defect -> incompatible + left null cert
        fc_bad = functional_carry_solve([1, 0], [1, 1], [1, 1])
        require(fc_bad["status"] == "incompatible" and fc_bad["determinant"] == 0, "Expected det=0 incompatible")
        # Same cycle with balanced defect -> affine fiber
        fc_aff = functional_carry_solve([1, 0], [1, 1], [2, -2])
        require(fc_aff["status"] == "affine_fiber" and len(fc_aff["kernel"]) == 1, "Expected 1D affine fiber")

    run_suite("20_functional_carry_return", s20)

    # 21. Cyclotomic Suffix-Sum, Sectioned Modular Cocycle & Integer Carry Winding
    def s21() -> None:
        f_orig = (3, -1, 5, 0, 2, -4, 7)
        m = len(f_orig)
        turn = [sum(phi_m_profile(j, m)[h] * f_orig[h] for h in range(m)) for j in range(1, m + 1)]
        ret = suffix_sum_signed_return(turn, [(19, sum(phi_m_profile(19, m)[h] * f_orig[h] for h in range(m)))])
        require(ret["turn_verified"] and ret["consistent"] and ret["field"] == tuple(Fraction(x) for x in f_orig), "Suffix sum inverse")
        # Section cocycle associativity mod 12 with base m=3
        for a, b, c in product(range(3), repeat=3):
            lhs = section_cocycle(12, 3, a, b) + section_cocycle(12, 3, (a + b) % 3, c)
            rhs = section_cocycle(12, 3, b, c) + section_cocycle(12, 3, a, (b + c) % 3)
            require(lhs % 12 == rhs % 12, "Section cocycle associativity failed")
        # Orbit winding invariant under section coboundary t(r)
        t_shift = (0, 2, -1, 3, 0, -2, 1)
        m_w, d_w = 7, 3
        rho = 0
        total_carry = 0
        for _ in range(m_w // math.gcd(m_w, d_w)):
            next_rho = (rho + d_w) % m_w
            c_t = (rho + d_w) // m_w + t_shift[rho] - t_shift[next_rho]
            total_carry += c_t
            rho = next_rho
        require(total_carry == d_w // math.gcd(m_w, d_w), "Section-shift orbit winding failed")

    run_suite("21_suffix_sum_section_cocycle_winding", s21)

    # 22. Multi-Rate Quotient Interval Intersection & Upper-Cut Fibers
    def s22() -> None:
        true_u = 73
        constraints = [(m, h, (true_u + h) // m) for m in (7, 10, 11) for h in range(m)]
        # Withhold h=3 at width seven. The other widths still pin the total.
        subset = [c for c in constraints if not (c[0] == 7 and c[1] == 3)]
        qr = quotient_interval_reconstruct(subset, total_u=true_u, omitted_width_m=7)
        require(qr["feasible"] and qr["singleton_u"] == 73, "Multi-modulus interval failed to pin 73")
        require(qr["forced_omitted_cell"] == {"omitted_h": 3, "forced_value": (73 + 3) // 7}, "Omitted cell failed")
        uc = upper_cut_interval_return([[0, 1], [2, -1], [-2, 3]])
        require(uc["status"] == "unique_residual" and uc["lower"] == Fraction(1), "Upper-cut unique residual")

    run_suite("22_quotient_interval_and_upper_cut", s22)

    # 23. Cyclic Mask, Base-Shear Unit-Disk Full Rank, Divisor Joint Inverse & Reciprocal 142857
    def s23() -> None:
        # Invertible vs blind cyclic masks
        inv_audit = audit_cyclic_tomography_mask([1, 4, 2, 8, 5, 7])
        require(not inv_audit["invertible"] and inv_audit["rank"] == 4 and set(inv_audit["blind_cyclotomic_orders"]) == {3}, "142857 should miss cyclotomic order 3 (even DFT modes [2,4])")
        # Reciprocal 280/d restores rank 6 and decodes exact 6-vector division-free!
        rec_audit = audit_cyclic_tomography_mask(RECIPROCAL_READER_6)
        require(rec_audit["invertible"] and rec_audit["rank"] == 6, "Reciprocal reader must restore full rank 6")
        x6 = (3, -5, 11, 2, 0, 7)
        y6 = tuple(sum(RECIPROCAL_READER_6[k] * x6[(j - k) % 6] for k in range(6)) for j in range(6))
        require(reciprocal_142857_deconvolve(y6) == tuple(Fraction(v) for v in x6), "142857 reciprocal deconvolution failed")
        # Compare the reported regime with the actual row, including the zero row.
        for m, b, rank, mode in ((1, 2, 0, "zero_operator"), (4, 0, 0, "zero_operator"),
                                (4, 1, 0, "zero_operator"), (4, 2, 3, "proper_divisor_shear"),
                                (4, 4, 4, "full_rank"), (4, -1, 4, "full_rank")):
            report = base_shear_circulation_and_divisor_inverse(m, b)
            require((report["rank"], report["mode"], report["strictly_invertible"]) ==
                    (rank, mode, rank == m), f"Incorrect quotient observation at {(m, b)}")
        require(audit_floor_quotient_blind_trichotomy_eq74(1, 2)["trichotomy_exact"],
                "A single residue always has zero unshifted quotient")
        for readings, reason in [((0, 0), "every count"), ((1, 0), "must be zero")]:
            try:
                invert_base_shear_eq75(1, 2, 1, 0, readings[:1], readings[1:])
            except PRCTInputError as error:
                require(reason in str(error), f"Missing reason for singleton readings {readings}")
            else:
                require(False, f"Unexpected reconstruction from singleton readings {readings}")
        singleton = invert_base_shear_eq75(1, 2, 1, 1, [3], [6])
        require(singleton["forward_compatible"] and singleton["recovered_counts"] == (3,),
                "Changing the block restores the count at modulus one")
        for m, b in ((5, 2), (7, 10), (11, 6)):
            bs = base_shear_circulation_and_divisor_inverse(m, b)
            require(bs["strictly_invertible"], f"Coprime ({m},{b}) failed unit disk convexity")
        # Proper divisor constructive joint inverse for (m=12, b=3, ell=4)
        w12 = [Fraction(i * 2 - 5, 3) for i in range(12)]
        g_row = [(3 * x) // 12 for x in range(12)]
        f_circ = [sum((g_row[(x + t) % 12] * w12[x] for x in range(12)), Fraction(0)) for t in range(12)]
        class_s = [sum((w12[j + r * 4] for r in range(3)), Fraction(0)) for j in range(4)]
        rec_bs = base_shear_circulation_and_divisor_inverse(12, 3, f_circ, class_s)
        require(rec_bs["rank_formula_exact"] and rec_bs["recovered_weights"] == tuple(w12), "b|m joint inverse failed")

    run_suite("23_base_shear_and_142857_deconv", s23)

    # 24. Collatz Complement Derivation & 2x3 Equipoise Determinant Identity
    def s24() -> None:
        for x0 in (7, 27, 97, -15):
            for L in (4, 8):
                cr = collatz_complement_and_equipoise_check(x0, L)
                require(
                    cr["block_equation_ok"]
                    and cr["complement_carry_Z_minus_C_equals_W_minus_M"]
                    and cr["equipoise_determinant_identity"],
                    f"Collatz PRCT identity failed for x0={x0}, L={L}",
                )

    run_suite("24_collatz_complement_and_equipoise", s24)

    # 25. Stationary Lyapunov Mutual Availability
    def s25() -> None:
        # Choose symmetric positive definite C and nonsymmetric S = A * C
        C = [[Fraction(3), Fraction(1)], [Fraction(1), Fraction(2)]]
        A_true = [[Fraction(-2), Fraction(1)], [Fraction(-1), Fraction(-3)]]
        S = mat_mul_q(A_true, C)
        ly = stationary_lyapunov_mutual_availability(C, S)
        require(ly["lyapunov_exact"] and ly["A"] == A_true, "Lyapunov recovery failed")
        # The ordinary filters commute for this pair. Inserting their
        # common covariance breaks that agreement at the directed entry.
        for middle, expected in ((None, (-2, -2)), (C, (5, 13))):
            order = rank_one_order(C, [1, 0], [-1, 2], between=middle)
            require(tuple(161 * order[name][0][1] for name in ("forward", "reverse")) == expected,
                    "Covariance insertion changed the wrong response")
            require(order["matched_witness"] is None, "Symmetric middle changed a matched reading")

    run_suite("25_stationary_lyapunov_mutual_avail", s25)

    # 26. Chiral Associahedron Pentagon + 20-Shuffle Non-Commutativity Falsifier
    def s26() -> None:
        mid = lambda a, b: (a + b) / Fraction(2)
        pent = chiral_associahedron_pentagon(mid, Fraction(1), Fraction(4), Fraction(10), Fraction(25))
        require((not pent["associative_3"]) and pent["pentagon_closed"], "Midpoint pentagon failed")
        stream = [Fraction(1), Fraction(4), Fraction(10), Fraction(25), Fraction(3)]
        noncomm_fold = lambda xs: __import__("functools").reduce(mid, xs)
        sym_sum = lambda xs: sum(xs)
        f_nc = permutation_null_falsifier(stream, noncomm_fold, n_shuffles=20)
        f_sm = permutation_null_falsifier(stream, sym_sum, n_shuffles=20)
        require(f_nc["order_sensitive"] and (not f_sm["order_sensitive"]), "20-shuffle falsifier failed")

    run_suite("26_associahedron_and_20_shuffles", s26)

    # 27. Six Domain Hypothesis Witnesses & GUT-13 + Normalized Shunts
    def s27() -> None:
        dom = verify_six_domain_witnesses()
        require(dom["matches_expected_1_0_2_1_10_3"], "Six domain witnesses w1..w6 failed")
        gut = run_gut13_mismeaning_translator()
        require(all(gut.values()), "GUT-13 pathway cleave checks failed")

    run_suite("27_domain_witnesses_and_gut13", s27)

    # 28. Scope Extension Continuation Guard (K -> K')
    def s28() -> None:
        # Even parity vs odd parity nonclosure witness
        even_set = {0b000, 0b011, 0b101, 0b110}
        odd_set = {0b001, 0b010, 0b100, 0b111}
        flips = [(w, w ^ 1) for w in even_set]
        self_guard = audit_scope_continuation(even_set, even_set, flips)
        cross_guard = audit_scope_continuation(even_set, odd_set, flips)
        require((not self_guard["closed"]) and self_guard["nonclosure_count"] == 4, "Expected 4 escape witnesses")
        require(cross_guard["closed"] and cross_guard["nonclosure_count"] == 0, "Expected 0 escape into odd set")

    run_suite("28_scope_continuation_k_guard", s28)

    # 29. End-to-End Scene-Free Byte Stream Ingestion
    def s29() -> None:
        raw = b"PRCT_SCENE_FREE_STREAM_2026"
        sc_b = PreparedScene.from_any(raw, fmt="bytes")
        require(sc_b.n_rows == len(raw) and "sheet" in sc_b.cols and "basin4" in sc_b.cols, "Byte ingestion")
        # Query sheet=0 and check mutual availability of 'byte' -> ('bank', 'syn', 'ker_idx')
        ma = sc_b.mutual_availability_audit(["byte"], ["bank", "syn", "ker_idx"])
        require(ma["mutually_available"], "byte and (bank,syn,ker_idx) must be mutually available")

    run_suite("29_scene_free_byte_stream_exaptation", s29)

    # 30. Four-Face Catalog & Symbol Disambiguation Integrity
    def s30() -> None:
        require(len(PRCT_FOUR_FACES) == 4, "Expected 4 self-reproducing Faces")
        require(len(PRCT_DISAMBIGUATIONS["R"]["entries"]) == 10, "Expected 10 meanings of R")
        require(len(PRCT_DISAMBIGUATIONS["epoch"]["entries"]) == 4, "Expected 4 meanings of epoch")
        all_face_blades = sum(len(f["blades"]) for f in PRCT_FOUR_FACES.values())
        require(all_face_blades == 21, "All 21 blades must partition cleanly across the 4 Faces")

    run_suite("30_four_face_catalog_and_disambiguation_integrity", s30)

    # 31. Theorem 4096-I: 16^3 Linear H-Sections & Maschke-Schur Uniqueness of q_sec
    def s31() -> None:
        t1 = theorem_4096_I_linear_sections_and_schur_q_sec()
        require(t1["total_linear_sections"] == 4096, "Expected 16^3 = 4096 linear H-sections")
        require(t1["equivariant_count"] == 1, "Equivariance must collapse 4096 -> 1 unique q_sec")
        require(t1["maschke_schur_ideal_split"] and t1["a_fixed_point_free"], "Maschke-Schur E=S(+)Q split failed")
        require(t1["q_sec_table"] == (0x00, 0x72, 0x65, 0x17, 0x4B, 0x39, 0x2E, 0x5C) and t1["q_subspace_equals_ann_q"], "q_sec table mismatch")
        require(t1["e_min_fano_pair_defects"] == 21 and t1["e_min_fano_lines"] == 7, "e_min Fano defects != 21")
        require(t1["shared_733_core_match"] and t1["ten_bit_syn13_leader"] == 4096, "SHARED_733_CORE or syn13=4096 mismatch")

    run_suite("31_theorem_4096_I_schur_q_sec", s31)

    # 32. 4096-Byte Bit-Selective Inode Router & 16^3 Triadic Bijection
    def s32() -> None:
        ar = verify_arena_4096_and_triadic_bijection()
        require(ar["triadic_unique_states"] == 4096 and ar["arena_unique_byte_addrs"] == 4096, "4096 triadic bijection failed")
        require(ar["common_mode_cancelled"] == 256, "Expected 256 common-mode kernel cancellations")
        require(ar["eq_zero_bit_touches"] == 16 and ar["off_single_bit_touches"] == 112, "Bit-selective write discipline failed")
        require(ar["peer_bits_preserved"], "Peer bits must remain untouched on slot'(slot, src, aft)")
        require(ar["level1_cast_cancel_ok"] and ar["level1_bilinear_cross_chord_exact"], "Level-1 push-suction cancel failed")

    run_suite("32_arena_4096_router_and_triad", s32)

    # 33. Theorem 4096-III: MacWilliams K=(-8)^4=4096 & 4,096 Nibble Borrow 2-Cocycle
    def s33() -> None:
        mw = macwilliams_844_ternary_coset_4096()
        require(mw["cosets_count"] == 16 and mw["incidences_16x256"] == 4096, "Expected 16 x 256 = 4096 incidences")
        require(mw["macwilliams_K"] == 4096 and mw["exact_closed_form"], "MacWilliams K=4096 ternary coset sum failed")
        nb = nibble_borrow_4096_cocycle((1, 4, 5))
        require(nb["total_triples"] == 4096 and nb["borrow_identity_exact"] and nb["disjoint_hinge_union_exact"], "Nibble borrow 2-cocycle failed")
        require(nb["zero_cocycle_triples"] == 1296 and nb["nonzero_cocycle_triples"] == 2800, "Expected 1296 + 2800 = 4096")
        require(nb["reversal_symmetric_count"] == 4096 and nb["hinge_nonsymmetric_count"] == 4080, "Reversal / hinge count mismatch")
        require(nb["sample"] is not None and nb["sample"]["R_abc"] == 1, "Sample (1,4,5) borrow residual must be 1")

    run_suite("33_macwilliams_844_and_nibble_4096", s33)

    # 34. Theorem 4096-IV/V: Affine 512x8=4096, Core-ASCII 64x64, 3-Lens Crucis & lcm(3,4,6)=12
    def s34() -> None:
        af = affine_4096_sieve_and_crucis()
        require(af["gl32_order"] == 168 and af["agl32_invertible"] == 1344 and af["affine_singular_count"] == 2752, "AGL(3,2) count mismatch")
        require(af["core64_pairs"] == 4096 and af["core64_diag_and_mirror"] == (64, 64), "Core-64 pair counts wrong")
        require(af["crucis_total"] == 4096 and af["crucis_idempotent"] == 784 and af["crucis_staggered"] == 3312, "Experimentum Crucis count wrong")
        require(af["period_lock_lcm_3_4_6"] == 12 and af["petrie_die_ok"], "Period lock lcm=12 or Petrie equator failed")

    run_suite("34_affine_4096_sieve_and_crucis", s34)

    # 35. Theorem 4096-II: 2^12 = 4,096 Formal Concept Closures & Duquenne-Guigues Basis
    def s35() -> None:
        dg = duquenne_guigues_12bit_closure({
            "CONCEPT_4096": 0xF7B,
            "GENERAL_CONT": 0xD7F,
            "STRICT_REF": 0xF7F,
            "ALT_A": 0xA2B,
            "ALT_B": 0x55B,
        })
        require(dg["total_subsets"] == 4096 and dg["duquenne_guigues_forward_complete"], "Duquenne-Guigues 4096 basis incomplete")
        require(dg["half_cube_2048_split_verified"] and dg["absent_attribute_bits"] == [7], "Expected 2048+2048 split at bit 7")
        require(dg["closed_formal_concepts"] >= 5 and dg["duquenne_guigues_basis_size"] >= 1, "Expected nontrivial closed concepts")

    run_suite("35_duquenne_guigues_4096_lattice", s35)

    # 36. Chiral Turyn (FOR, AFT, UN) Glue & Self-Dual Extended Golay [24,12,8] 4096 Phase Space
    def s36() -> None:
        tg = turyn_triadic_golay_4096()
        require(tg["e1_size"] == 16 and tg["e2_size"] == 16 and tg["turyn_unique_codewords"] == 4096, "Turyn 16^3=4096 construction failed")
        require(tg["weight_enumerator"] == {0: 1, 8: 759, 12: 2576, 16: 759, 24: 1}, "Extended Golay weight enumerator mismatch")
        require(tg["betwixt_xor_inversion_exact"] and tg["self_dual_B_involutive"], "Turyn Betwixt XOR or self-dual B^2=I failed")
        require(tg["correctable_wt_le_3_cosets"] == 2325 and tg["weight_4_sextet_seams"] == 1771 and tg["total_syndrome_cosets"] == 4096, "Golay coset split mismatch")
        # Exhaustively verify ALL 2,325 error cosets of weight 0..3 around nontrivial message 0xA5B:
        cw0 = golay24_encode(0xA5B)
        decoded_ok = 0
        for wt in (0, 1, 2, 3):
            for comb in combinations(range(24), wt):
                err = 0
                for bit_i in comb:
                    err |= 1 << bit_i
                dec = golay24_decode(cw0 ^ err)
                require(dec["codeword"] == cw0 and dec["msg12"] == 0xA5B and not dec["sextet_seam"], f"Golay wt={wt} decode failed")
                decoded_ok += 1
        require(decoded_ok == 2325, "Expected 2325 weight<=3 Golay error checks")
        # Verify 200 weight-4 sextet seams are explicitly flagged without mis-correction:
        sextets_checked = 0
        for comb in combinations(range(24), 4):
            err = (1 << comb[0]) | (1 << comb[1]) | (1 << comb[2]) | (1 << comb[3])
            dec = golay24_decode(cw0 ^ err)
            require(dec["sextet_seam"] is True and dec["weight"] == 4 and dec["codeword"] is None, "Weight-4 must flag sextet_seam")
            sextets_checked += 1
            if sextets_checked >= 200:
                break
        require(sextets_checked == 200, "Expected 200 weight-4 sextet seam checks")

    run_suite("36_turyn_golay_24_12_8_phase_space", s36)

    # 37. Float-Free Cyclotomic Q[z] GCD, Eq. (74-75) Blind-Tread Shear & Eq. (76-77) Pair-Field Reducer
    def s37() -> None:
        # Float-free Q[z] cyclotomic division on blind and invertible masks
        inv_a = audit_cyclic_tomography_mask([1, 4, 2, 8, 5, 7])
        require(inv_a["blind_cyclotomic_orders"] == [3] and inv_a["rank"] == 4, "Float-free 142857 missed order 3")
        require(audit_cyclic_tomography_mask([1, 1, 0, 0])["blind_cyclotomic_orders"] == [2], "Period-4 [1,1,0,0] blind order [2]")
        require(audit_cyclic_tomography_mask([1, 0, 1, 0])["blind_cyclotomic_orders"] == [4], "Period-4 [1,0,1,0] blind order [4]")
        # Eq. (74) monic blind-factor trichotomy across all 66 (m, b) pairs in Q[z]
        checked_eq74 = 0
        for mm in (4, 6, 8, 9, 10, 12):
            for bb in (-3, -1, 0, 1, 2, 3, 4, 5, 6, 8, 12):
                tr = audit_floor_quotient_blind_trichotomy_eq74(mm, bb)
                require(tr["trichotomy_exact"], f"Eq 74 trichotomy failed at ({mm},{bb})")
                checked_eq74 += 1
        require(checked_eq74 == 66, "Expected 66 Eq. 74 trichotomy pairs")
        # Concrete blind-tread collision {0,2,2} vs {1,2,3} at (m=4, b=2, t=0) unblinded at b'=6
        c1, c2 = (1, 0, 2, 0), (0, 1, 1, 1)
        y_coll_1 = translated_block_quotient_sums(4, 2, 0, c1)
        y_coll_2 = translated_block_quotient_sums(4, 2, 0, c2)
        require(y_coll_1 == y_coll_2 == (2, 2, 1, 1), "Expected blind-tread collision (2,2,1,1)")
        yp_1 = translated_block_quotient_sums(4, 6, 0, c1)
        yp_2 = translated_block_quotient_sums(4, 6, 0, c2)
        inv1 = invert_base_shear_eq75(4, 2, 1, 0, y_coll_1, yp_1)
        require((yp_1, yp_2) == ((6, 9, 3, 6), (8, 7, 5, 4)), "Rotated residue rows at base six")
        # Placing the offset after multiplication changes the experiment.
        for base, wrong_row in ((2, (1, 1, 2, 2)), (6, (4, 4, 5, 5))):
            for positions in ((0, 3), (1, 2)):
                unrotated = tuple(sum((base * r + a) // 4 for r in positions) for a in range(4))
                require(unrotated == wrong_row, "Unrotated floor keeps the same two populations indistinguishable")
        left = translated_block_quotient_sums(4, 6, 0, (1, 0, 0, 1))
        right = translated_block_quotient_sums(4, 6, 0, (0, 1, 1, 0))
        require(left != right, "Actual second pass must distinguish the unrotated control populations")
        inv2 = invert_base_shear_eq75(4, 2, 1, 0, y_coll_2, yp_2)
        require(inv1["forward_compatible"] and tuple(int(v) for v in inv1["recovered_counts"]) == c1, "Eq 75 unblind c1")
        require(inv2["forward_compatible"] and tuple(int(v) for v in inv2["recovered_counts"]) == c2, "Eq 75 unblind c2")
        # Forward compatibility catches common-mode corruption y + delta, y' + delta
        bad_inv = invert_base_shear_eq75(4, 2, 1, 0, (3, 2, 1, 1), (7, 9, 3, 6))
        require(bad_inv["common_mode_corruption_detected"] and not bad_inv["forward_compatible"], "Common-mode trap missed")
        # Exhaustive shear sweep across all blind regimes
        rng = random.Random(20261121)
        for mm, bb in ((4, 0), (4, 1), (4, 2), (6, 2), (6, 3), (8, 4), (9, 3), (12, 4), (7, -2)):
            for t_blk in (-2, 0, 1, 3):
                for h_sh in (-2, 1):
                    ct = tuple(rng.randint(0, 6) for _ in range(mm))
                    y0 = translated_block_quotient_sums(mm, bb, t_blk, ct)
                    yh = translated_block_quotient_sums(mm, bb + mm * h_sh, t_blk, ct)
                    rec = invert_base_shear_eq75(mm, bb, h_sh, t_blk, y0, yh)
                    require(rec["forward_compatible"] and tuple(int(x) for x in rec["recovered_counts"]) == ct, "Shear regime failed")
        # Matrix-free pair-field triangle reduction (Eqs. 76-77): ALL 1,024 at r=3 and 64 at r=4
        rec_r3 = 0
        for dm in range(128):
            if popcount(dm) & 1:
                continue
            sd = 0
            for s in range(1, 8):
                if (dm >> (s - 1)) & 1:
                    sd ^= s
            for cm in range(128):
                sc = 0
                for s in range(1, 8):
                    if (cm >> (s - 1)) & 1:
                        sc ^= s
                if sd == sc:
                    pf = reconstruct_pair_field_triangle_free(3, dm, cm)
                    require(pf["compatible"] and pf["exact_DC_match"], f"Pair-field r=3 failed at ({dm},{cm})")
                    rec_r3 += 1
        require(rec_r3 == 1024, "Expected all 1,024 compatible (d,c) pairs at r=3")
        incomp = reconstruct_pair_field_triangle_free(3, 1, 0)
        require(not incomp["compatible"], "Incompatible parity must be rejected")
        for trial in range(64):
            f_rand = (1 << (trial % 210)) ^ (1 << ((trial * 17 + 5) % 210)) ^ (1 << ((trial * 53 + 11) % 210))
            dm4, cm4 = 0, 0
            pairs4 = [(u, v) for u in range(1, 16) for v in range(1, 16) if u != v]
            for ip, (u, v) in enumerate(pairs4):
                if (f_rand >> ip) & 1:
                    dm4 ^= (1 << (u - 1)) ^ (1 << (v - 1))
                    cm4 ^= 1 << ((u ^ v) - 1)
            pf4 = reconstruct_pair_field_triangle_free(4, dm4, cm4)
            require(pf4["compatible"] and pf4["exact_DC_match"] and pf4["joint_rank"] == 25, "Pair-field r=4 failed")

    run_suite("37_float_free_eq74_eq75_pair_field", s37)

    # 38. Centered Dirichlet Green's Kernel T(s), C^2=(s/2)T, 3:1 Split & Universal Unit Trace
    def s38() -> None:
        all_alpha = set()
        for s_val in range(2, 13):
            gk = dirichlet_greens_carry_kernel(s_val)
            require(gk["C_times_CT_equals_sK"] and gk["two_C2_equals_sT"], f"Dirichlet kernel C identity failed at s={s_val}")
            require(gk["frobenius_3_to_1_split"], f"3:1 Frobenius split failed at s={s_val}")
            require(gk["active_inverse_exact"] and gk["universal_unit_trace"] == Fraction(1), f"Unit trace failed at s={s_val}")
            require(gk["determinant_formula_exact"], f"det(T_+) failed at s={s_val}")
            if s_val == 2:
                require(gk["scaled_inverse_alphabet"] == [4], "Expected [[4]] at s=2")
            else:
                all_alpha.update(gk["scaled_inverse_alphabet"])
        require(all_alpha == {-1, 0, 1, 2, 3}, "Scaled inverse alphabet for s>=3 must equal {-1,0,1,2,3}")

    run_suite("38_dirichlet_greens_carry_unit_trace", s38)

    # 39. Theorem 17: Cographic Cut-Distance Fault Decoder & L1c Subnetwork Immunity
    def s39() -> None:
        # 1. Diamond (lambda=2) with +5 fault on (2,3): L2 smears (0,3,7,10) to (0,29/8,51/8,25/2),
        #    while cographic decoder finds exact 2-hypothesis fiber and L1c proves phi_1=3, phi_2=7 immune!
        diamond = [(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)]
        dec_d = sparse_cographic_fault_decode(4, diamond, max_faults=2)
        require(dec_d["cut_distance_lambda"] == 2 and dec_d["status"] == "cut_coset_tied_l1c_partial_immunity", "Diamond cut distance")
        require(dec_d["l2_smeared_potential_phi"] == (Fraction(0), Fraction(29, 8), Fraction(51, 8), Fraction(25, 2)), "Expected L2 smear")
        immune_map = {item["vertex"]: item["phi"] for item in dec_d["l1c_immune_vertices"]}
        require(immune_map[1] == Fraction(3) and immune_map[2] == Fraction(7), "Vertices 1,2 must be exact L1c immune")
        require(any(len(sc) == 1 for sc in dec_d["recommended_calibration_probe"]), "Need 1-edge calibration probe on diamond")

        # 2. K_4 (lambda=3): uniquely recovers every single-edge arbitrary rational fault (0 smearing)
        k4_phi = (Fraction(0), Fraction(5, 2), Fraction(-3, 4), Fraction(7))
        k4_base = [(u, v, k4_phi[v] - k4_phi[u]) for u, v in combinations(range(4), 2)]
        for bad_idx in range(len(k4_base)):
            corrupt = [(u, v, w + (Fraction(19, 5) if i == bad_idx else 0)) for i, (u, v, w) in enumerate(k4_base)]
            dec_k4 = sparse_cographic_fault_decode(4, corrupt, max_faults=2)
            require(dec_k4["cut_distance_lambda"] == 3 and dec_k4["within_unique_radius"], "K4 lambda=3 check")
            require(dec_k4["status"] == "unique_fault_recovered" and dec_k4["hypotheses"][0]["potential_phi"] == k4_phi, f"K4 failed on edge {bad_idx}")

        # 3. K_6 (15 edges, lambda=5): uniquely recovers TWO simultaneous arbitrary faults!
        k6_phi = tuple(Fraction(k * 3, k + 1) for k in range(6))  # gauge-pinned phi[0] = 0
        k6_base = [(u, v, k6_phi[v] - k6_phi[u]) for u, v in combinations(range(6), 2)]
        for e_a, e_b in ((0, 14), (2, 11), (5, 9)):
            corrupt6 = [
                (u, v, w + (Fraction(13, 3) if i == e_a else (Fraction(-7, 2) if i == e_b else 0)))
                for i, (u, v, w) in enumerate(k6_base)
            ]
            dec_k6 = sparse_cographic_fault_decode(6, corrupt6, max_faults=2)
            require(dec_k6["cut_distance_lambda"] == 5 and dec_k6["unique_fault_correction_radius"] == 2, "K6 cut distance lambda=5")
            require(dec_k6["within_unique_radius"] and dec_k6["status"] == "unique_fault_recovered", "K6 2-fault unique radius")
            require(dec_k6["hypotheses"][0]["potential_phi"] == k6_phi, "K6 exact zero-smearing potential failed")

    run_suite("39_cographic_cut_fault_and_l1c_immunity", s39)

    # 40. Theorem 18: Cocircuit-nKot-Horn Deficiency, 0-Hallucination Polarization & Empirical Law Tri-Decomposer
    def s40() -> None:
        # Canonical parity-check rows for the [7,4,3] code, positions 0..6 indexed by 1..7
        h7_rows = [0b1010101, 0b1100110, 0b1111000]
        c7 = linear_code_cocircuit_nkot_census(h7_rows, 7)
        require(c7["code_size"] == 16 and c7["dual_cocircuit_count"] == 7, "[7,4,3] dual has 7 cocircuits")
        require(c7["formula_exact"] and c7["actual_nkot_count"] == 56, "Expected 7*8 = 56 cocircuit nKots on [7,4,3]")
        require(c7["horn_comparison"]["positive_horn_hallucination_count"] == 28, "Expected 44 - 16 = 28 Horn hallucinations on [7,4,3]")
        require(c7["horn_comparison"]["polarized_exact_zero_hallucination"], "Polarization must give 0 hallucinations on [7,4,3]")

        # Extended [8,4,4] (all-ones parity + extended Fano dual -> 14 weight-4 cocircuits -> 112 nKots, 36 Horn hallucinations)
        # Extended parity checks: three address-bit rows over columns j = 0..7, plus the all-ones overall parity row
        h8_cols = [
            sum((((j) >> b) & 1) << j for j in range(8)) for b in range(3)
        ] + [0xFF]
        c8 = linear_code_cocircuit_nkot_census(h8_cols, 8)
        require(c8["code_size"] == 16 and c8["dual_cocircuit_count"] == 14, "[8,4,4] dual has 14 weight-4 cocircuits")
        require(c8["formula_exact"] and c8["actual_nkot_count"] == 112, "Expected 14*8 = 112 nKots on [8,4,4]")
        require(c8["horn_comparison"]["positive_horn_hallucination_count"] == 36, "Expected 52 - 16 = 36 Horn hallucinations on [8,4,4]")
        require(c8["horn_comparison"]["polarized_exact_zero_hallucination"], "Polarization must give 0 hallucinations on [8,4,4]")

        # Empirical Law Tri-Decomposer on 5-variable table with Horn + F_2 conservation + Asymmetric exclusion
        mixed_rows = [
            (x0, x1, x2, x3, x4)
            for x0, x1, x2, x3, x4 in product((0, 1), repeat=5)
            if not (x0 == 1 and x1 == 1 and x2 == 0)  # Horn rule: x0 & x1 => x2
            and ((x2 ^ x3 ^ x4) == 0)                  # Hidden F_2 conservation: x2 ^ x3 ^ x4 == 0
            and not (x0 == 0 and x1 == 1 and x3 == 1)  # Asymmetric exclusion not collapsing (x2,x3,x4)
        ]
        laws = decompose_empirical_laws(mixed_rows, col_names=("x0", "x1", "x2", "x3", "x4"))
        require(laws["support_reconstruction_exact"] and laws["polarized_zero_hallucination"], "Law reconstruction exact")
        require(any(set(imp["premise"]) == {"x0", "x1"} and "x2" in imp["implies"] for imp in laws["positive_horn_implications"]), "Missed Horn rule")
        require(any(set(pl["columns"]) == {"x2", "x3", "x4"} and pl["conserved_parity_mod2"] == 0 for pl in laws["f2_affine_parity_laws"]), "Missed F_2 parity conservation")
        require(len(laws["asymmetric_irreducible_nkots"]) >= 2, "Missed asymmetric non-XOR nKots")

    run_suite("40_cocircuit_nkot_horn_law_decomposer", s40)

    # 41. Continuous Cleave Seam Bridge & R35 S3/S4/S5 Monotonicity + Berkson Collider Minor
    def s41() -> None:
        # Raw floats classify as ADDRESS -> plan_target_probes returns status="impossible"
        cont_rows = [
            [Fraction(11, 10), "A"],
            [Fraction(14, 10), "A"],
            [Fraction(22, 10), "A"],
            [Fraction(28, 10), "B"],
            [Fraction(33, 10), "B"],
        ]
        sc_raw = PreparedScene(cont_rows, ("reading", "state"))
        require(sc_raw.classify_columns()["reading"]["role"] == "ADDRESS", "Continuous unique values trigger ADDRESS")
        require(sc_raw.plan_target_probes("state")["status"] == "impossible", "Raw continuous scene hits ADDRESS blindspot")
        # Cowork with Hol_{(a,b)} cleave (step=1): bin [2, 3) collides 2.2 (A) vs 2.8 (B), resolved by *__res!
        lifted, cmeta = PreparedScene.from_continuous_cleave(cont_rows, ("reading", "state"), target_col="state", step=1)
        require(cmeta["zero_loss_all_columns"] and lifted.classify_columns()["reading__quot"]["role"] == "READER", "Cleave lifts to READER")
        seam = lifted.resolve_cleave_seam_collisions("state", cmeta)
        require(seam["seam_resolved_by_residual"], "Residual must resolve bin-2 seam collision")
        require(seam["seam_resolutions"][0]["resolutions"][0]["thresholds"][0]["midpoint_threshold"] == Fraction(5, 2), "Exact seam threshold 5/2")

        # R35 S1 vs S4 Berkson collider minor under restriction X + Y <= 1
        berk_rows = [
            [0, 0, "ok"],
            [0, 1, "edge"],
            [1, 0, "edge"],
            [1, 1, "high"],
        ]
        sc_berk = PreparedScene(berk_rows, ("X", "Y", "Z"))
        mon = sc_berk.audit_restriction_monotonicity(["X"], ["Y"], [0, 1, 2], rest_cols=("Z",), target_col="Z")
        require(mon["s1_target_monotone_preserved"] is True and mon["target_sufficient_after"] is True, "S1 target sufficiency must remain downward-monotone")
        # Marginally on (X, Y), full product factorizes while restricting to X + Y <= 1 breaks S4 with det H == -1
        sc_xy = PreparedScene([r[:2] for r in berk_rows], ("X", "Y"))
        mon_xy = sc_xy.audit_restriction_monotonicity(["X"], ["Y"], [0, 1, 2])
        require(mon_xy["before_count_audit"]["counts_factorize"] and not mon_xy["after_count_audit"]["counts_factorize"], "Filtering broke independence (S4)")
        require((not mon_xy["s4_rectangular_restriction"]) and mon_xy["collider_minor_witnesses"][0]["det2"] == -1, "Missing det=-1 Berkson collider minor")

        # R35 S3 vs S5 pipeline transport on Z_5^4 (full 625 states)
        dom4 = list(product(range(5), repeat=4))
        # S3 state merge destroys target
        s3 = audit_pipeline_chart_transport(dom4, lambda x: x[0], lambda x: (x[1], x[2], x[3]))
        require(s3["s3_permanent_target_obstruction"], "Dropping x0 must trigger S3 target obstruction")
        # All chart tuples occur. Omitting either z_0 or z_1 lets x_0
        # vary with the other three fixed. Their difference gives x_0.
        shear = lambda x: tuple(sum(x[i:]) % 5 for i in range(4))
        s5_coords = audit_pipeline_chart_transport(
            dom4, lambda x: x[0], shear,
            chart_probes=[lambda z, k=k: z[k] for k in range(4)],
        )
        s5_diff = audit_pipeline_chart_transport(
            dom4, lambda x: x[0], shear,
            chart_probes=[lambda z: (z[0] - z[1]) % 5, lambda z: z[0]],
        )
        require(not s5_coords["s3_permanent_target_obstruction"]
                and s5_coords["s5_chart_probe_min_width"] == 2
                and s5_coords["s5_minimal_probe_indices"] == (0, 1),
                "Only the first two chart coordinates are needed")
        require(s5_diff["s5_chart_probe_min_width"] == 1 and s5_diff["s5_minimal_probe_indices"] == (0,), "Full-turn difference restores width 1")

    run_suite("41_continuous_cleave_and_r35_s3_s4_s5", s41)

    # 42. Carl de Boor Coalescing Divided Differences & Confluent Cauchy-Jacobi Pole Inversion
    def s42() -> None:
        # 1. Exact division-free D_r P on completely coalesced nodes
        poly = (Fraction(2), Fraction(-3), Fraction(5), Fraction(1, 2))  # 2 - 3x + 5x^2 + (1/2)x^3
        x_coal = Fraction(3, 2)
        d3 = de_boor_poly_divided_difference(poly, [x_coal, x_coal, x_coal, x_coal])
        require(d3 == Fraction(1, 2), "3rd divided difference of cubic must equal leading coeff 1/2 even at coalesced nodes")
        # 2. Black-box rational R(x) = (3x^2 - 5x + 2) / ((x - 2)^2 * (x + 1/3))
        p_true = (Fraction(2), Fraction(-5), Fraction(3))
        # Q(x) = (x - 2)^2 * (x + 1/3) = (4 - 4x + x^2)(1/3 + x) = 4/3 + 8/3 x - 11/3 x^2 + x^3
        q_true = (Fraction(4, 3), Fraction(8, 3), Fraction(-11, 3), Fraction(1))
        # Distinct irregular nodes
        irr_nodes = [Fraction(-2), Fraction(-1), Fraction(0), Fraction(1, 2), Fraction(1), Fraction(3)]
        irr_vals = [_eval_poly_q(p_true, x) / _eval_poly_q(q_true, x) for x in irr_nodes]
        inv_irr = invert_rational_poles_cauchy_jacobi(irr_nodes, irr_vals, 2, 3)
        require(inv_irr["status"] == "ok" and inv_irr["sample_reconstruction_exact"], "Irregular rational fit failed")
        require(inv_irr["recovered_Q_coeffs"] == q_true and inv_irr["recovered_P_coeffs"] == p_true, "P, Q mismatch")
        require(inv_irr["recovered_poles"] == [(Fraction(-1, 3), 1), (Fraction(2), 2)], "Poles multiplicity mismatch")
        # Coalesced Hermite jets via Taylor power series quotient around x=0 (mult 3), x=1 (mult 2), x=-1 (mult 1)
        def local_jets(x0: Fraction, k_cnt: int) -> list[Fraction]:
            ps = [de_boor_poly_divided_difference(p_true, [x0] * (k + 1)) for k in range(k_cnt)]
            qs = [de_boor_poly_divided_difference(q_true, [x0] * (k + 1)) for k in range(k_cnt)]
            out_j: list[Fraction] = []
            for k in range(k_cnt):
                rem = ps[k] - sum((out_j[j] * qs[k - j] for j in range(k)), Fraction(0))
                out_j.append(rem / qs[0])
            return out_j
        jets = {
            Fraction(0): local_jets(Fraction(0), 3),
            Fraction(1): local_jets(Fraction(1), 2),
            Fraction(-1): local_jets(Fraction(-1), 1),
        }
        inv_coal = invert_rational_poles_cauchy_jacobi(
            [Fraction(0), Fraction(0), Fraction(0), Fraction(1), Fraction(1), Fraction(-1)], jets, 2, 3
        )
        require(inv_coal["status"] == "ok" and inv_coal["recovered_Q_coeffs"] == q_true, "Confluent Hermite Q failed")
        # S3 state merge detection on conflicting duplicate nodes
        s3_tab = confluent_divided_difference_table([0, 0, 1], [5, 6, 7])
        require(s3_tab["status"] == "s3_state_merge_contradiction", "Conflicting duplicate x must flag S3")

    run_suite("42_de_boor_coalescing_cauchy_jacobi", s42)

    # 43. Theorem 19: 1.000x [8,4,4] EpochInverse Stream Journal & O(1) 2-Byte Random Access
    def s43() -> None:
        # Mix all 256 byte values plus repeated codeword bursts triggering null-pin closures S -> 0
        payload = bytes(range(256)) + bytes(CODEWORDS8[i % 16] for i in range(64)) + b"PRCT_COWORK_4096"
        enc = epoch_inverse_844_encode(payload, s0=0x3C)
        require(enc["size_ratio"] == Fraction(1, 1) and enc["encoded_bytes_len"] == len(payload), "Expected exact 1.000x stream length")
        require(enc["null_pin_closure_count"] >= 1, "Expected null-pin [8,4,4] closure reset")
        dec = epoch_inverse_844_decode(enc["encoded"], s0=0x3C)
        require(dec == payload, "Sequential EpochInverse decode mismatch")
        # Theorem 19: verify O(1) 2-byte random access at EVERY index t = 0..len(payload)-1
        ra_ok = all(
            epoch_inverse_844_random_access(enc["encoded"], t, s0=0x3C) == payload[t]
            for t in range(len(payload))
        )
        require(ra_ok, "O(1) 2-byte random-access inversion failed")

    run_suite("43_epoch_inverse_844_o1_random_access", s43)

    # 44. Five inputs to the same dispatcher. Suite 45 adds the timing stream.
    def s44() -> None:
        # 1. Table modality: continuous column colliding at step=1 -> Hol_{(a,b)} cleave -> seam split
        cw_tbl = cowork_auto_pipeline(
            [[Fraction(21, 10), 0], [Fraction(24, 10), 0], [Fraction(27, 10), 1], [Fraction(32, 10), 1]],
            col_names=("sensor_x", "label"), target_col="label", cleave_step=1,
        )
        require(cw_tbl["mode"] == "table" and cw_tbl["continuous_cleave"]["seam_resolution"]["seam_resolved_by_residual"], "Cowork table seam failed")
        # 2. Mesh modality: K_6 with 2 faults -> Hodge curl != 0 -> cographic unique recovery
        phi6 = tuple(Fraction(k * 2) for k in range(6))  # gauge-pinned phi[0] = 0
        edges6 = [(u, v, phi6[v] - phi6[u] + (11 if idx == 1 else (-5 if idx == 12 else 0))) for idx, (u, v) in enumerate(combinations(range(6), 2))]
        cw_mesh = cowork_auto_pipeline(edges6, max_faults=2)
        require(cw_mesh["mode"] == "mesh" and cw_mesh["cographic_fault_decode"]["hypotheses"][0]["potential_phi"] == phi6, "Cowork K6 mesh failed")
        # 3. Tomography modality: (m=4, b=2) blind tread -> Eq.74 repunit + Eq.75 unblinded shear recovery
        c_vec = (2, 0, 1, 3)
        y_m = translated_block_quotient_sums(4, 2, 0, c_vec)
        y_mh = translated_block_quotient_sums(4, 6, 0, c_vec)
        cw_tom = cowork_auto_pipeline(list(y_m), shear_m=4, shear_b=2, shear_h=1, t_block=0, y_sheared=y_mh)
        require(cw_tom["mode"] == "tomography" and not cw_tom["cyclic_tomography"]["invertible"], "Expected blind rank<m")
        require(tuple(int(v) for v in cw_tom["eq75_shear_inversion"]["recovered_counts"]) == c_vec, "Cowork Eq.75 shear failed")
        # 4. Residuals modality: Delta^3 != 0 -> auto-discovers rational pole R(x) = (x+1)/((x-2)(x-5)) from samples
        x_pts = [Fraction(-2), Fraction(-1), Fraction(0), Fraction(1), Fraction(3), Fraction(4), Fraction(6)]
        r_vals = [(x + 1) / ((x - 2) * (x - 5)) for x in x_pts]
        cw_res = cowork_auto_pipeline(r_vals, x_nodes=x_pts)
        require(cw_res["mode"] == "residuals" and "auto_discovered_rational_law" in cw_res, "Cowork auto rational cascade failed")
        require(cw_res["auto_discovered_rational_law"]["recovered_poles"] == [(Fraction(2), 1), (Fraction(5), 1)], "Cowork rational poles mismatch")
        # 5. Stream modality: Automaton256 -> Arena4096 -> EpochInverse 1.000x O(1) -> Golay anchor
        cw_str = cowork_auto_pipeline(b"PRCT_COWORK_CLOSED_LOOP_2026")
        require(cw_str["mode"] == "stream" and cw_str["epoch_inverse_844"]["o1_two_byte_random_access_exact"], "Cowork stream failed")

    run_suite("44_cowork_end_to_end_orchestrator", s44)

    # 45. (NOT, N'T, UN) Timing, Jitter, Carry Wander, NOT-Flush Stabilization & Glossary
    def s45() -> None:
        # 1. All 15 nonzero [8,4,4] codeword slips missed by syndrome-only, rescued 15/15 across 8 horizons
        nonzero_cws = [(sec_idx, cw) for sec_idx, cw in enumerate(CODEWORDS8) if cw != 0]
        require(len(nonzero_cws) == 15, "Expected 15 nonzero RM(1,3) codewords")
        for sec_idx, cw in nonzero_cws:
            for h in range(8):
                rw = retime_8lane_untime_window(
                    cw, 0, (1, 1, 1, 1, 0, 0, 0, 0), section=sec_idx, horizon=h
                )
                require(rw["syndrome_only_blind_to_slip"] and rw["syndrome_only_guess"] == 0, "Syndrome-only must be blind")
                require(rw["exact_rescue_when_section_matched"] is True, f"AFT^UN failed at sec={sec_idx}, h={h}")
                require(rw["nt_alias_count"] == 15 and rw["not_quiet_lanes_mask"] == (0xFF ^ cw), "NOT/N'T fiber mismatch")
        # Exhaustive 128-chart (16 sections x 8 horizons) for noisy slip 0x55 ^ 0x04 = 0x51
        for sec_idx in range(16):
            for h in range(8):
                rw2 = retime_8lane_untime_window(0x51, 0x00, (1, 0, 1, 0, 1, 0, 1, 0), section=sec_idx, horizon=h)
                require(
                    rw2["aft_xor_decoded_in_codewords"]
                    and rw2["un_in_codewords8"]
                    and rw2["for_aft_un_equals_whole"]
                    and rw2["returned_slip"] == 0x51
                    and rw2["exact_rescue_all_charts"],
                    f"128-chart exact closure failed at sec={sec_idx}, h={h}",
                )

        # 2. Continuous arrival jitter vs linear drift vs full-turn UN slips vs PC14 reorder
        tj = decompose_jitter_vs_drift_and_carry([0, 105, 196, 304, 397, 500], period=100, jitter_bound=5)
        require(tj["pc14_order_monotonic"] and tj["mean_drift_per_step"] == 0, "Zero-drift check failed")
        require(tj["ll19_within_2J_window"] is True and tj["ll19_max_abs_step_residual"] <= 10, "LL19 2J bound failed")
        require(len(tj["not_opposite_sign_flip_steps"]) >= 3 and tj["diagnosis"] == "pure_bounded_jitter_zero_drift", "Jitter classification")
        require(not tj["has_un_period_slip"] and tj["un_full_turn_slips"] == (0, 0, 0, 0, 0, 0), "Pure jitter must not trigger UN slip")

        t_un = decompose_jitter_vs_drift_and_carry([0, 100, 300, 400], period=100)
        require(t_un["has_un_period_slip"] and t_un["un_full_turn_slips"] == (0, 0, 1, 1), "UN full-turn slip failed")
        require(set(t_un["nt_wrapped_phases_mod_P"]) == {Fraction(0)}, "Modulo-P collision failed")

        t_pc14 = decompose_jitter_vs_drift_and_carry([0, 110, 95, 200], period=100)
        require(not t_pc14["pc14_order_monotonic"] and t_pc14["pc14_inversion_steps"] == (2,), "PC14 inversion detection")

        # 3. Work-count carry-phase wander Phi_m(d+e) == Phi_m(d) + R^d Phi_m(e)
        fixed_c = decompose_jitter_vs_drift_and_carry([0, 100, 200, 300], period=100, work_counts=[8, 16, 24, 32], carry_modulus=8)
        var_c = decompose_jitter_vs_drift_and_carry([0, 100, 200, 300], period=100, work_counts=[7, 10, 15, 22], carry_modulus=8)
        require(fixed_c["carry_phase_wander"]["twisted_cocycle_exact"] and fixed_c["carry_phase_wander"]["fixed_epoch_aligned"], "Fixed epoch alignment")
        require(var_c["carry_phase_wander"]["twisted_cocycle_exact"] and var_c["carry_phase_wander"]["nt_carry_wander_present"], "Variable carry wander")

        # 4. The controlled trace repeats every two steps up to scale
        # at any positive lag. The fifth raw update detects lag 3 here.
        fb = stabilize_delayed_feedback_not_flush(initial_error=540, steps=24, delay_tau=4)
        require(fb["naive_diverged_past_initial"] and fb["naive_trace_preview"][5] == -1296,
                "The fifth trial still uses the original error at lag four")
        require(fb["monotone_nonincreasing_abs"] and fb["zero_overshoot_sign_flips"], "NOT-flush monotonicity failed")
        require(fb["flushed_peak_abs"] == 540 and fb["flushed_final_error"] == 540 * Fraction(4, 15)**12,
                "Twelve identical contraction cycles required")
        require(fb["initial_frobenius_complement"] == 53, "Sylvester Frobenius complement mismatch")

        # 5. Cross-field glossary (47 entries + verified symbol lookup) & cowork timing modality
        gl = lookup_glossary()
        require(gl["count"] == 47 and len(gl["entries"]) == 47, "Expected 47 glossary entries")
        globs = globals()
        for term_k, entry in gl["entries"].items():
            for fld in ("plain_english", "formula", "statistics_ml", "signal_control_timing", "databases_systems_coding", "physics_applied_math", "python_symbols"):
                require(bool(entry.get(fld)), f"Missing glossary field {fld} on {term_k}")
            for sym_raw in entry["python_symbols"].split(","):
                sym = sym_raw.strip()
                if "." in sym:
                    cls_n, attr_n = sym.split(".", 1)
                    require(cls_n in globs and hasattr(globs[cls_n], attr_n), f"Missing attribute symbol {sym} in glossary[{term_k}]")
                else:
                    require(sym in globs, f"Missing symbol {sym} in glossary[{term_k}]")
        require(lookup_glossary("UN")["matched"] == ["UN"], "Glossary lookup('UN') failed")

        cw_tm = cowork_auto_pipeline({
            "arrivals": [0, 105, 196, 304, 397, 500],
            "period": 100,
            "jitter_bound": 5,
            "affected8": 0x0F,
            "expected8": 0x00,
            "section": CODEWORDS8.index(0x0F),
            "horizon": 3,
            "delay_tau": 4,
            "include_lag_and_chiral": True,
        })
        require(cw_tm["mode"] == "timing", "Cowork timing auto-detect failed")
        require(cw_tm["timing_jitter"]["lane8_untime"]["exact_rescue_when_section_matched"] is True, "Cowork 8-lane rescue")
        require(cw_tm["timing_jitter"]["arrival_timing"]["mean_drift_per_step"] == 0, "Cowork LL19 timing")
        record = cw_tm["timing_jitter"]["arrival_timing"]
        require(record["not_opposite_sign_flip_steps"] == (1, 2, 3, 4)
                and record["common_origin_interval"] == (0, 1), "Reversals at one common origin")
        shifted = cowork_auto_pipeline({"arrivals": [0, 100, 300, 400], "period": 100,
                                        "jitter_bound": 50})["timing_jitter"]["arrival_timing"]
        require(shifted["un_cycle_slip_indices"] == (2, 3) and shifted["un_turn_changes"] == ((2, 1),)
                and shifted["next_arrival_interval"] == (400, 500), "One onset affects two events")
        free = shifted["free_clock"]
        require((free["period"], free["origin"], free["infimum"]) == (150, -25, 25)
                and free["next_arrival_interval"] == (550, 600), "Consecutive clock from the four arrivals")
        require(clock_from_contacts([0, 100, 300, 400], shared_errors=[(0, 1)])["infimum"] == 50,
                "Sharing the first two errors changes the least bound")
        require(cw_tm["timing_jitter"]["delayed_feedback"]["monotone_nonincreasing_abs"], "Cowork NOT-flush")
        require(cw_tm["timing_jitter"]["lag_and_chiral_ring"]["dynamic_crossing_trap"]["unblinded_ratio_nu2_over_nu8"] == 4, "Cowork lag crossing")

    run_suite("45_not_nt_un_timing_and_jitter_differentials", s45)

    # 46. Integer-Tick AutoTimingWindow (255 Masks), Replay Guard, mod-10 NULL!=VOID & Continuous Lag/Chiral Ring
    def s46() -> None:
        exp0 = (100, 200, 300, 400, 500, 600, 700, 800)
        per0 = (24, 24, 24, 24, 48, 48, 48, 48)
        frozen_failed = 0
        syn_only_missed = 0
        untime_locked = 0
        for mask in range(1, 256):
            arr = tuple(exp0[i] + ((3 * i + 5) if ((mask >> i) & 1) else 0) for i in range(8))
            obs = observe_8lane_integer_ticks(arr, exp0, per0, section=mask % 16, horizon=mask % 8)
            if obs["frozen_nominal_failed"]:
                frozen_failed += 1
            if obs["law4_codeword_slip"] and obs["syndrome_only_missed"]:
                syn_only_missed += 1
            if obs["untime_exact_lock"]:
                untime_locked += 1
        require(frozen_failed == 255 and syn_only_missed == 15 and untime_locked == 255, "255-mask integer tick rescue failed")

        # Multi-epoch chained tracking + monotonic replay rejection + mod-10 NULL != VOID
        cur_exp = exp0
        for ep in range(6):
            mask = CODEWORDS8[(ep % 15) + 1] if (ep & 1) else ((0x13 << (ep % 4)) & 0xFF)
            arr = tuple(cur_exp[i] + ((-7 if (i & 1) else 11) if ((mask >> i) & 1) else 0) for i in range(8))
            step_obs = observe_8lane_integer_ticks(
                arr, cur_exp, per0, section=ep % 16, horizon=(ep * 3) % 8,
                epoch_id=ep + 1, last_epoch_id=ep,
                mod10_channels=(None, 0, 1, 2, 3, 6, 8, 9),
            )
            require(step_obs["untime_exact_lock"] and step_obs["replay_rejected"] is False,
                    f"Chained epoch {ep} failed")
            m10 = step_obs["mod10_audit"]
            require(
                m10["null_count"] == 1
                and m10["void_count"] == 1
                and m10["null_distinct_from_void"]
                and m10["active_complement_sum_9_exact"],
                "mod10 NULL != VOID or complement failed",
            )
            cur_exp = step_obs["untime_next"]
        replay = observe_8lane_integer_ticks(cur_exp, cur_exp, per0, epoch_id=5, last_epoch_id=5)
        require(replay["replay_rejected"] is True, "Duplicate epoch_id replay must be rejected")
        single = observe_8lane_integer_ticks(cur_exp, cur_exp, per0, epoch_id=5)
        require(single["untime_exact_lock"] and single["replay_rejected"] is None,
                "A single identifier cannot certify an increase")
        require(lane_masks(0, (0, 0, 0, 0, None, None, None, None)) == (0, 240)
                and lane_masks(0, (0, 0, 0, None, 0, None, None, None)) == (0,),
                "Fourth lane must break the zero-syndrome tie")
        direct, reverse = [observe_8lane_integer_ticks(
            [t + sign * z for t, z in zip(exp0, (0, 0, 0, 0, 1, 1, -1, -1))], exp0, per0)
            for sign in (1, -1)]
        require(direct["pin_masks"] == reverse["pin_masks"] == (240, 240, 240, 240, 207, 207, 63, 63)
                and direct["untime_next"][4] - reverse["untime_next"][4] == 2,
                "Every pin mask agrees but the signed updates differ")
        channels = cowork_auto_pipeline({"mod10_channels": [None, 0, 10, -1]})["timing_jitter"]
        require([row["input"] for row in channels["mod10_audit"]["lanes"]] == [None, 0, 10, -1],
                "A congruence is not a channel identity")

        # Continuous dynamic crossing (K_2 vs K_8), skew gyrator J, zero-jitter singular Schur,
        # scale-before-floor commutator, and chiral FOR^AFT <7,10> Frobenius NOT ring
        lc = audit_continuous_lag_and_chiral_jitter()
        dt = lc["dynamic_crossing_trap"]
        require(
            dt["static_schur_E2_equals_E8"]
            and dt["static_conditional_mean_match"]
            and dt["crossing_gap_abs"] < 1e-12
            and dt["log_derivative_rates"] == (Fraction(-2), Fraction(-8))
            and dt["unblinded_ratio_nu2_over_nu8"] == Fraction(4),
            "K_2 vs K_8 dynamic crossing unblinding failed",
        )
        require(lc["skew_gyrator_lag"]["skew_omega_recovered"], "Skew gyrator J recovery failed")
        require(lc["skew_gyrator_lag"]["slopes_at_matching_ones"] == (Fraction(-17, 8), Fraction(1, 8)),
                "Keep the lag direction fixed while exchanging filters")
        jfs = lc["jitter_free_singular_schur"]
        require(
            jfs["tikhonov_jitter_added"] == 0
            and jfs["consistent_range_zero"]
            and jfs["inconsistent_rejected"]
            and jfs["exact_conditional_variance"] == Fraction(1),
            "Jitter-free singular Schur check failed",
        )
        require(lc["scale_floor_commutator"]["identity_exact_full_period"], "Scale-floor timing commutator failed")
        cr = lc["chiral_for_aft_ring"]
        require(
            cr["total_cost_conserved"]
            and cr["frobenius_53_ring_invariant_ok"]
            and cr["static_skew_ratio"] > Fraction(5, 2)
            and cr["chiral_skew_ratio"] < Fraction(23, 20)
            and cr["midi_6phase_shifts_triggered"] > 0,
            "Chiral FOR^AFT <7,10> ring scheduler failed",
        )

    run_suite("46_integer_tick_autotiming_lag_crossing_and_chiral_ring", s46)

    # 47. Inline Egyptian Aha (RMP 24–38, Two-Trial Secant), Rhind 2/n Odd Split, Sylvester & Horus Dyadic
    def s47() -> None:
        rmp24 = egyptian_aha_inline("x + 1/7*x = 19")
        require(rmp24["aha_solution"] == Fraction(133, 8) and rmp24["skm_closed_exact"], "RMP 24 failed")
        rmp26 = egyptian_aha_inline([1, Fraction(1, 4)], 15)
        require(rmp26["aha_solution"] == Fraction(12, 1) and rmp26["skm_closed_exact"], "RMP 26 failed")
        rmp31 = egyptian_aha_inline("aha + 2/3*aha + 1/2*aha + 1/7*aha = 33")
        require(rmp31["aha_solution"] == Fraction(1386, 97) and rmp31["skm_closed_exact"], "RMP 31 failed")
        aff_aha = egyptian_aha_inline("3/2*x - 5/4 = 10")
        require(aff_aha["aha_solution"] == Fraction(15, 2) and aff_aha["skm_closed_exact"], "Affine aha equation failed")
        sub_aha = egyptian_aha_inline("x - 1/4*x - 1/5*x = 11")
        require(sub_aha["aha_solution"] == Fraction(20, 1) and sub_aha["skm_closed_exact"], "Subtraction aha failed")
        sec = egyptian_aha_inline((4, 3), 10, second_trial=(10, 15))
        require(sec["aha_solution"] == Fraction(15, 2) and sec["residual_0_what_is_left"] == -7, "Two-trial secant failed")

        # Rhind 2/n odd factor split across all 50 odd n in 3..101
        for n_odd in range(3, 102, 2):
            rh = _rhind_2_over_odd_n_split(n_odd)
            d_a, d_b = rh["denominators"]
            require(d_a < d_b and rh["exact_identity"], f"Rhind 2/{n_odd} split failed")
        require(_rhind_2_over_odd_n_split(7)["denominators"] == (4, 28), "Rhind 2/7 canonical (4,28) failed")

        # R/7 canonical dictionary & Sylvester greedy strict numerator descent on 1 <= a < b <= 32
        for r_v, spec_r7 in EGYPTIAN_R7_UNIT_FRACTIONS.items():
            s_r7 = sum((Fraction(1, d) for d in spec_r7["denominators"]), Fraction(0))
            require(s_r7 == Fraction(r_v, 7), f"R/7 table mismatch at {r_v}")
        for b_den in range(2, 33):
            for a_num in range(1, b_den):
                dec_s = egyptian_unit_decompose(Fraction(a_num, b_den), direction="apposed")
                require(dec_s["skm_unity_exact"], "skm unity failed")
                odd_s = dec_s["odd_displacement_first"]
                even_s = dec_s["even_placement_first"]
                require(odd_s["exact_roundtrip"] and odd_s["strictly_decreasing_numerators"], f"Sylvester failed at {a_num}/{b_den}")
                require(even_s["exact_partition"] and even_s["classic_wedjat_6part_unity"], f"Horus partition failed at {a_num}/{b_den}")
        one_sev = egyptian_unit_decompose(Fraction(1, 7), direction="even")
        require(one_sev["even_placement_first"]["binary_repeating_period"] == 3, "1/7 binary period should be 3")

    run_suite("47_egyptian_aha_rhind_horus_and_skm", s47)

    # 48. Odd Displacement-First vs. Even Placement-First & 10-Op Universal Offset Block + Helly-2
    def s48() -> None:
        comp = compare_odd_displacement_vs_even_placement(mask8=0x35, m_odd=7, m_even=8, d_step=3, int_sample=13)
        cen = comp["fano_allway_census"]
        require(
            cen["total_cells_256x7"] == 1792
            and cen["odd_subsets_nonzero_all7"] == 128
            and cen["even_rank4_cosets_432"] == 14
            and cen["even_rank4_tetrahedra_441"] == 56
            and cen["sample_complement_crossings_match"]
            and cen["sample_complement_delta_negated"],
            "All-way Fano odd vs even census failed",
        )
        ct = comp["code_tower_and_layer_atlas"]
        require(
            ct["h9_syndrome_zero"]
            and ct["gf8_midy_unvisited_alpha2"] == 4
            and ct["gf8_half_diffs"] == (4, 4, 4)
            and ct["farey_mediant_cut_word_10_7"] == (1, 1, 2, 1, 2, 1, 2),
            "Code tower / GF(8) / Farey check failed",
        )
        for r_b in (0, 1):
            for d4 in range(16):
                require(h9_syndrome_4bit(encode_c9_horizon_word(r_b, d4)) == 0, f"H9 word failed at ({r_b},{d4})")

        for m_v in range(2, 12):
            for d_v in range(-12, 13):
                blk = universal_offset_block_10ops(m_v, d_v, b=6 if m_v == 11 else 2, carry_e=(d_v % m_v) + 1)
                require(
                    blk["op1_hermite_sum_equals_d"]
                    and blk["op1_winding_exact"]
                    and blk["op2_carry_sum_equals_e_mod_m"]
                    and blk["op3_is_permutation"]
                    and blk["op8_closed_form_matches"]
                    and blk["op9_kernel_pair"]["collides_with_d_plus_1"]
                    and blk["op9_kernel_pair"]["collides_with_d_minus_1"]
                    and blk["op10_apposition_exact"]
                    and blk["op10_two_phase_strip_inverse_exact"],
                    f"Universal offset block failed at m={m_v}, d={d_v}",
                )
                if m_v % 2 == 1:
                    require(blk["unbiased_single_offset"] == (m_v - 1) // 2, "Odd unbiased offset mismatch")
                else:
                    require(blk["unbiased_single_offset"] is None and blk["even_betwixt_center_pair"] is not None, "Even offset center mismatch")

        # Helly-2 <= 2-card interval certificate & odd (3x+1)//2 == x - ((~x)//2)
        h2 = intersect_carry_intervals([(7, 0, 3), (8, 2, 2), (11, 5, 2), (13, 1, 1)])
        require(h2["is_nonempty"] and h2["helly2_certified"] and 21 in range(h2["L_max"], h2["U_min"] + 1), "Helly-2 carry interval failed")
        for x_odd in range(-51, 52, 2):
            require(((3 * x_odd + 1) // 2) == (x_odd - ((~x_odd) // 2)), f"Odd ~x derivation failed at {x_odd}")

    run_suite("48_odd_displacement_even_placement_and_universal_block", s48)

    # 49. Apposed remainders, D59, slice lifecycle and the Swiss multitool
    def s49() -> None:
        for m_k in (2, 5, 7, 8, 9, 10, 11, 16):
            for d_k in (1, m_k // 2, m_k - 1):
                for h_k in (0, m_k - 1):
                    for x_k in (-5, 0, 7, 10):
                        ap = appose_remainders_and_not_transmutation(x_k, m_k, d_k, h_k)
                        ra = ap["remainder_vs_gone_apposition"]
                        require(
                            ra["V_plus_V_app_equals_whole_x"]
                            and ra["r_plus_r_app_equals_m_minus_1"]
                            and ra["apposed_floor_sum_zero_identity"],
                            f"Apposition identity failed at m={m_k}, d={d_k}, h={h_k}, x={x_k}",
                        )
        ap0 = appose_remainders_and_not_transmutation(23, 7, 3, 2, slice_s=4)
        require(
            ap0["remainder_vs_gone_apposition"]["plateaus_7_10_floor_vs_ceil"]["union_142857_gaps"] == (0, 3, 6, 9),
            "(7,10) plateau union failed",
        )
        require(all(st["conservation_U_plus_E_eq_4"] and st["precipitation_exact"] for st in ap0["alias_to_not_precipitation"]), "Precipitation Delta E = -Delta U failed")

        # Non-commuting Not vs n't +2 stepping across widths w in (4, 7, 8)
        for wb in (4, 7, 8):
            mod_w = 1 << wb
            mask_w = mod_w - 1
            for xv in range(0, min(64, mod_w)):
                nt_not = (mod_w - (mask_w - xv)) & mask_w
                not_nt = mask_w - ((mod_w - xv) & mask_w)
                require(((nt_not - not_nt) & mask_w) == 2, f"Not vs n't +2 failed at w={wb}, x={xv}")

        # Exhaustive D59 6-bit (64 x 64 = 4,096) asymmetric bitwise drain & slice sum B(s)
        for xb in range(64):
            for wb_mask in range(64):
                stay = xb & (~wb_mask & 0x3F)
                exited = wb_mask & (~xb & 0x3F)
                require((xb - wb_mask) == (stay - exited) == ((xb ^ wb_mask) - 2 * exited), "D59 drain failed")
        for s_k in range(1, 7):
            sl = appose_remainders_and_not_transmutation(slice_s=s_k)["slice_lifecycle_and_coannihilation"]
            require(sl["B_s_formula_matches"] and sl["slice_sum_B_s"] == s_k * (1 << (s_k - 1)), f"Slice sum B({s_k}) failed")

        # 21-Blade PRCTSwissMultitool (aspects, all 21 open_blade calls, converge, differential chain & cowork 'aha')
        aspects = PRCTSwissMultitool.aspects()
        require(len(aspects) == 21 and "21 FOLD-OUT BLADES" in PRCTSwissMultitool.format_aspects_text(), "Expected 21 multitool blades")
        for asp in aspects:
            res_b = PRCTSwissMultitool.open_blade(asp["blade"])
            require(res_b["blade"] == asp["blade"] and res_b["detail"] is not None, f"open_blade({asp['blade']}) failed")
        ch = PRCTSwissMultitool.chain("x + 1/7*x = 19", blades=("aha", "appose", "directionality"))
        require(ch["blades_executed"] == ("aha", "appose", "directionality") and ch["residual_empowered_handoffs"] == 2, "Multitool chain failed")
        cw_aha = cowork_auto_pipeline("x + 1/7*x = 19")
        require(cw_aha["mode"] == "aha" and cw_aha["egyptian_aha"]["aha_solution"] == Fraction(133, 8), "Cowork auto-detect aha failed")

    run_suite("49_apposed_remainders_not_transmutation_and_swiss_multitool", s49)

    # 50. Projective Mobius Aha (3-Trial Cross-Ratio), Pivoted Thiele CF & Homogeneous Power Aha
    def s50() -> None:
        # 1. Homographic Mobius inversion y = (3x+2)/(2x-5): pole at 5/2, asymptote y_inf = 3/2
        mb = projective_mobius_aha((0, Fraction(-2, 5)), (1, Fraction(-5, 3)), (3, 11), Fraction(25, 4))
        require(
            mb["status"] == "EXACT_FINITE_ROOT"
            and mb["aha_solution"] == Fraction(7, 2)
            and mb["hidden_pole_x"] == Fraction(5, 2)
            and mb["saturation_asymptote_y"] == Fraction(3, 2)
            and not mb["is_affine_linear"]
            and mb["skm_closed_exact"]
            and mb["linearity_bias_error"] != 0,
            "Projective Mobius cross-ratio inversion failed",
        )
        # Inline string homographic & 3-trial form via egyptian_aha_inline
        mb_str = egyptian_aha_inline("(3*x + 2)/(2*x - 5) = 25/4")
        mb_3t = egyptian_aha_inline((0, Fraction(-2, 5)), Fraction(25, 4), second_trial=(1, Fraction(-5, 3)), third_trial=(3, 11))
        require(mb_str["aha_solution"] == Fraction(7, 2) and mb_3t["aha_solution"] == Fraction(7, 2), "Inline Mobius dispatch failed")
        # Saturation asymptote target y_inf = 3/2 -> projective 1/0
        mb_sat = projective_mobius_aha((0, Fraction(-2, 5)), (1, Fraction(-5, 3)), (3, 11), Fraction(3, 2))
        require(mb_sat["status"] == "SATURATION_ASYMPTOTE_AT_INFINITY" and mb_sat["projective_solution"] == "1/0", "Saturation infinity failed")
        # Degenerate affine special case y = 4x - 7 -> pole 1/0, zero bias
        mb_aff = projective_mobius_aha((0, -7), (2, 1), (5, 13), 9)
        require(mb_aff["is_affine_linear"] and mb_aff["projective_pole"] == "1/0" and mb_aff["aha_solution"] == 4 and mb_aff["linearity_bias_error"] == 0, "Affine limit of Mobius failed")

        # 2. Pivoted Thiele rational Aha (including equal-y intermediate pole & non-staircase fallback)
        pts_22 = [(x, Fraction(x * x + 3 * x - 2, 2 * x * x - x + 5)) for x in range(-2, 5)]
        th22 = thiele_rational_aha(pts_22, eval_at=Fraction(-7, 2))
        require(
            th22["degree_pq"] == (2, 2)
            and th22["all_points_verified"]
            and th22["eval_result"]["value"] == Fraction(Fraction(49, 4) - Fraction(21, 2) - 2, Fraction(49, 2) + Fraction(7, 2) + 5),
            "Degree (2,2) Thiele rational reconstruction failed",
        )
        pts_eq = [(x, Fraction(x * x - 1, x + 3)) for x in (-1, 1, 0, 2, 4)]
        th_eq = thiele_rational_aha(pts_eq, target=0, eval_at=-3)
        require(
            th_eq["all_points_verified"]
            and th_eq["eval_result"]["is_pole"]
            and th_eq["eval_result"]["projective_value"] == "1/0"
            and th_eq["rational_poles"] == ((Fraction(-3), 1),)
            and {r for r, _ in th_eq["target_preimages"]["roots"]} == {Fraction(-1), Fraction(1)},
            "Equal-y Thiele pole/root extraction failed",
        )
        # Even non-staircase 1/(x^2 + 1) triggers Cauchy-Jacobi clean recovery
        pts_gap = [(x, Fraction(1, x * x + 1)) for x in (-2, -1, 0, 1, 2)]
        th_gap = thiele_rational_aha(pts_gap, target=Fraction(1, 5))
        require(
            th_gap["degree_pq"] == (0, 2)
            and th_gap["all_points_verified"]
            and {r for r, _ in th_gap["target_preimages"]["roots"]} == {Fraction(-2), Fraction(2)},
            "Non-staircase rational fallback failed",
        )

        # 3. Homogeneous degree-d Power Aha (Berlin Papyrus 6619 & cubic & radical)
        bp = egyptian_aha_inline("x^2 + (3/4*x)^2 = 100")
        bp_w = egyptian_aha_inline("x^2 + 9/16*x^2 = 100")
        cb = egyptian_aha_inline("x^3 + (1/2*x)^3 = 72")
        rad = homogeneous_power_aha(2, [1, Fraction(1, 2)], 10)
        require(bp["x_trial_whole"] == 4 and bp["trial_parts"] == (4, 3) and bp["rational_roots"] == (8, -8) and bp["skm_closed_exact"], "Berlin 6619 failed")
        require(bp_w["positive_root"] == 8 and cb["rational_roots"] == (4,) and cb["skm_closed_exact"], "Power weighted/cubic aha failed")
        require(rad["status"] == "EXACT_ALGEBRAIC_RADICAL" and rad["scale_power_d"] == 2 and rad["x_trial_whole"] == 2, "Algebraic radical power classification failed")

    run_suite("50_projective_mobius_thiele_and_homogeneous_power_aha", s50)

    # 51. 2^k-1 Operator Cube ([7,4,3] Fano k=3), Boolean Polarization Xi_S, 2-Jet Curvature, EM9a & Curl
    def s51() -> None:
        a3 = [
            [[1, 2], [0, 1]],
            [[2, -1], [1, 0]],
            [[1, 0], [3, -1]],
        ]
        da3 = [
            [[0, 1], [-1, 2]],
            [[1, 1], [0, -2]],
            [[2, -1], [1, 1]],
        ]
        c3 = noncommutative_operator_cube(a3, da3)
        c4 = noncommutative_operator_cube(a3 + [[[1, 1], [0, 2]]], da3 + [[[0, -1], [1, 0]]])
        require(
            c3["exact_cube_identity_holds"]
            and c3["nonempty_term_count"] == 7
            and "fano_7_mask_labels" in c3
            and c3["linear_tangent_bias_error"] != [[Fraction(0), Fraction(0)], [Fraction(0), Fraction(0)]],
            "k=3 noncommutative operator cube failed",
        )
        require(c4["exact_cube_identity_holds"] and c4["nonempty_term_count"] == 15, "k=4 operator cube failed")

        # Boolean cube Mobius polarization: additive vs canceling pipe vs full k=3 multilinear
        lin_vals = [3 + 2 * (m & 1) - 5 * ((m >> 1) & 1) + 7 * ((m >> 2) & 1) for m in range(8)]
        p_lin = multilinear_boolean_cube_polarization(lin_vals)
        require(p_lin["mobius_roundtrip_exact"] and p_lin["is_purely_linear_additive"] and p_lin["max_active_interaction_degree"] == 1, "Linear cube polarization failed")
        pipe_vals = [5 * (m & 1) - 5 * ((m >> 1) & 1) for m in range(4)]
        p_pipe = multilinear_boolean_cube_polarization(pipe_vals)
        require(p_pipe["pipe_cancellation_ratio_linear"] == 0, "Pipe cancellation ratio failed")
        nl_vals = [1 + 2 * (m & 1) + ((m & 1) ^ ((m >> 1) & 1)) - 3 * (1 if m == 7 else 0) for m in range(8)]
        p_nl = multilinear_boolean_cube_polarization(nl_vals)
        require(p_nl["mobius_roundtrip_exact"] and p_nl["max_active_interaction_degree"] == 3 and not p_nl["is_purely_linear_additive"], "Nonlinear cube polarization failed")

        # 2-jet curved chart + EM9a coupled reader + two-plane lensing curl
        j2 = invert_2jet_curved_chart_and_contacts()
        require(
            j2["jet_2_curved_chart"]["matches_default_ground_truth"]
            and j2["jet_2_curved_chart"]["gl2_covector_invariance"]
            and j2["jet_2_curved_chart"]["connection_bias_error"] != (Fraction(0), Fraction(0)),
            "2-jet curved-chart inversion failed",
        )
        require(
            j2["em9a_coupled_reader"]["step_0_to_1_frozen_detector"] == 0
            and j2["em9a_coupled_reader"]["step_0_to_1_coupled_exact"] == 1
            and j2["em9a_coupled_reader"]["step_neg2_to_2_endpoint_net"] == 0
            and j2["em9a_coupled_reader"]["step_neg2_to_2_half_way_split"] == (Fraction(-4), Fraction(4)),
            "EM9a coupled-reader contact failed",
        )
        require(
            j2["two_plane_lensing_curl"]["nonzero_curl"]
            and j2["two_plane_lensing_curl"]["swap_negates_curl"]
            and j2["two_plane_lensing_curl"]["additive_drop_b_kills_curl"],
            "Two-plane lensing curl failed",
        )

    run_suite("51_multilinear_cube_2jet_curvature_em9a_and_lensing_curl", s51)

    # 52. Rooted-Forest Non-Abelian Holonomy, Cayley SO(3, Q), Aff(1, Q) & Single-Fault Decoder
    def s52() -> None:
        # 1. Exact rational Cayley SO(3, Q) roundtrips and orthogonality
        eye3 = _mat_eye_q(3)
        for u_vec in ((1, 0, 0), (0, 1, 0), (1, 2, -1), (-2, 1, 3)):
            r_m = cayley_so3_rational(*u_vec)
            require(mat_mul_q(_mat_transpose_q(r_m), r_m) == eye3 and _det_q(r_m) == 1, f"SO(3,Q) orthogonality failed for {u_vec}")
            require(cayley_so3_inverse_gibbs(r_m) == tuple(Fraction(v) for v in u_vec), f"Cayley Gibbs inverse failed for {u_vec}")

        # 2. Abelian-blind curvature on C_4 [Rx(90), Ry(90), Rx(-90), Ry(-90)]: Gibbs sum = 0 while H_c != I
        rx = cayley_so3_rational(1, 0, 0)
        ry = cayley_so3_rational(0, 1, 0)
        c4_edges = [
            (0, 1, rx),
            (1, 2, ry),
            (2, 3, _mat_transpose_q(rx)),
            (0, 3, ry),  # chord 0->3 has H_c = Ry^T (Rx^-1 Ry Rx) != I, while loop Gibbs u_x+u_y-u_x-u_y = 0!
        ]
        c4_hol = nonabelian_graph_holonomy(4, c4_edges, locate_single_fault=False)
        require(
            not c4_hol["is_globally_flat"]
            and c4_hol["abelian_blind_curvature_detected"]
            and c4_hol["chords"][0]["wilson_trace"] == 0,
            "C_4 abelian-blind SO(3,Q) curvature check failed",
        )

        # 3. Aff(1, Q) abelian-blind non-commuting scale+shift loop
        aff_edges = [
            (0, 1, affine_1d_matrix_q(2, 3)),
            (1, 2, affine_1d_matrix_q(3, -5)),
            (2, 3, affine_1d_matrix_q(Fraction(1, 2), -3)),
            (0, 3, affine_1d_matrix_q(3, -5)),  # raw shifts around 0->1->2->3<-0 are 3 - 5 - 3 - (-5) == 0, yet scale breaks commutation!
        ]
        aff_hol = nonabelian_graph_holonomy(4, aff_edges, locate_single_fault=False)
        require(not aff_hol["is_globally_flat"] and aff_hol["abelian_blind_curvature_detected"], "Aff(1,Q) holonomy check failed")

        # 4. Exhaustive single-fault decoding across ALL 6 edges (3 tree edges + 3 chords) of K_4 over SO(3,Q)
        frames4 = (
            eye3,
            cayley_so3_rational(1, 2, -1),
            cayley_so3_rational(-2, 1, 3),
            cayley_so3_rational(3, -1, 2),
        )
        edges_spec = [(0, 1), (1, 2), (2, 3), (0, 2), (1, 3), (0, 3)]
        t_clean = [mat_mul_q(frames4[v], _mat_transpose_q(frames4[u])) for u, v in edges_spec]
        delta_secret = cayley_so3_rational(2, -3, 1)
        for f_idx in range(len(edges_spec)):
            edges_f = [(u, v, mat_mul_q(delta_secret, t_clean[i]) if i == f_idx else t_clean[i]) for i, (u, v) in enumerate(edges_spec)]
            dec = nonabelian_graph_holonomy(4, edges_f, locate_single_fault=True)
            diag = dec["single_fault_diagnosis"]
            require(
                diag["status"] == "UNIQUE_SINGLE_FAULT_RECOVERED"
                and diag["recovered_fault_edge"] == f_idx
                and diag["recovered_true_transport"] == t_clean[f_idx]
                and diag["recovered_left_fault_matrix_Delta"] == delta_secret
                and diag["verified_zero_holonomy_after_repair"],
                f"K_4 single-fault decoding failed at edge {f_idx}",
            )

    run_suite("52_nonabelian_gauge_holonomy_cayley_so3_and_fault_decode", s52)

    # 53. Unfrozen b^m-1 Family, 3:8 Non-Symmetry/AOE, Tropical Creases, Cyclic Fixpoint & Weightless Learner
    def s53() -> None:
        # 1. Unfrozen cyclotomic family b=2 (m=1..12) & b=10 (m=6) + <=3-fold excess reabsorption
        u2 = trace_unfrozen_modulus_family(2, 12)
        u10 = trace_unfrozen_modulus_family(10, 6)
        require(
            u2["field_ms"] == (2, 3, 5, 7)
            and u2["zsigmondy_reabsorption_ms"] == (6,)
            and u2["end_around_fold"]["matches_exact_mod"]
            and u2["end_around_fold"]["folds_used"] <= 3,
            "Unfrozen b=2 cyclotomic trace failed",
        )
        require(
            u10["levels"][5]["prime_periods_ord_p_b"] == {3: 1, 7: 6, 11: 2, 13: 6, 37: 3}
            and u10["end_around_fold"]["matches_exact_mod"]
            and u10["end_around_fold"]["folds_used"] <= 3,
            "Base-10 999999 subcycle trace failed",
        )

        # 2. Strict non-symmetry (3 vs 8 resolution) & Asymmetric Operator Equipoise (AOE)
        nsy = audit_strict_nonsymmetry_and_aoe(7, 10)
        require(
            nsy["nibble_offdiag_strictly_nonsymmetric"] == 240
            and nsy["resolution_asymmetry"]["forward_steps_to_singleton"] == 3
            and nsy["resolution_asymmetry"]["backward_steps_to_singleton"] == 8
            and nsy["codeword_bit_reverse_vs_complement_mismatches"] == 16
            and nsy["aoe_asymmetric_operator_equipoise"]["skew_internal_work_zero"]
            and nsy["aoe_asymmetric_operator_equipoise"]["unequal_opposed_faces"]
            and nsy["aoe_asymmetric_operator_equipoise"]["identical_response_W_minus_C"]
            and nsy["aoe_asymmetric_operator_equipoise"]["opposed_face_skew_tally_exact"],
            "Strict non-symmetry or AOE check failed",
        )

        # 3. Tropical (min,+) tie-alias crease roots (distinct + degenerate triple tie)
        tr1 = tropical_minplus_crease_roots([6, 2, 0, 1, 4])
        tr_tie = tropical_minplus_crease_roots([4, 2, 0, 3])
        require(
            tr1["crease_roots"] == (Fraction(-3), Fraction(-1), Fraction(2), Fraction(4))
            and tr1["strict_singleton_between_creases"],
            "Tropical crease roots [6,2,0,1,4] failed",
        )
        require(
            tr_tie["crease_roots"] == (Fraction(-3), Fraction(2))
            and tr_tie["root_details"][1]["root_x"] == Fraction(2)
            and tr_tie["root_details"][1]["tied_exponents"] == (0, 1, 2)
            and tr_tie["root_details"][1]["tropical_multiplicity"] == 2,
            "Tropical triple-tie multiplicity check failed",
        )

        # 4. Church-Rosser cyclic fixpoint convergence + Composed ambiguity birth B_{R o p}
        conv = PRCTSwissMultitool.converge()
        require(
            conv["singleton_resolved"]
            and conv["all_schedules_identical_fixpoint"]
            and conv["joint_size_after_pass1"] == 216
            and conv["round_joint_trace"] == (216, 27, 4, 1, 1)
            and conv["final_domains"] == {"x": (8,), "y": (15,), "z": (17,)},
            "Church-Rosser cyclic fixpoint convergence failed",
        )
        amb = audit_composed_ambiguity_birth()
        require(
            amb["subsets_checked"] == 256
            and amb["exact_law_holds_all_subsets"]
            and amb["pure_fiber_collision_birth_count"] == 12
            and (0, 1) in amb["sample_pure_birth_subsets"],
            "Composed ambiguity birth law failed",
        )

        # 5. Weightless [8,4,4] RelationalEpochLearner & full 6-postlinear blade chain
        sample_stream = b"ABRACADABRA_01234567_ABRACADABRA_01234567_" * 5
        rl = RelationalEpochLearner(k_scopes=4).learn_stream(sample_stream)
        require(
            rl["bytes_processed"] == len(sample_stream)
            and rl["online_bits_per_byte"] < rl["order0_entropy_bits_per_byte"]
            and rl["compression_gain_bits_per_byte"] > 0
            and rl["pin_resets"] >= 1
            and len(rl["last_provenance"]) >= 1,
            "Weightless RelationalEpochLearner failed to beat order-0 entropy",
        )
        ch_full = PRCTSwissMultitool.chain(
            "x^2 + (3/4*x)^2 = 100",
            blades=("aha", "appose", "jet", "nonabelian", "unfreeze", "relate"),
        )
        require(
            len(ch_full["steps"]) == 6 and ch_full["residual_empowered_handoffs"] == 5,
            "Full 6-blade post-linear multitool chain failed",
        )
        cw_pow = cowork_auto_pipeline("x^2 + (3/4*x)^2 = 100")
        require(cw_pow["mode"] == "aha" and cw_pow["egyptian_aha"]["positive_root"] == 8, "Cowork power-aha auto-detect failed")

    run_suite("53_unfrozen_modulus_tropical_creases_fixpoint_and_relational_learner", s53)

    # 54. Visual Signal & Spatial Error Correction (10 Operators) + Base-as-H-in-a-Tophat
    def s54() -> None:
        # 1. Base-as-H-in-a-Tophat across signed Z (pos, zero, neg) and bases (2, 3, 6, 10)
        for xv in (-37, -17, -5, -1, 0, 1, 5, 27, 42):
            for yv in (-13, 0, 19):
                bh = base_as_h_in_tophat(xv, yv, bases=(2, 3, 6, 10), width=6)
                require(
                    bh["all_epimorphisms_exact"]
                    and bh["all_carry_cocycles_exact"]
                    and bh["ut6_ut7_binary_H_inf"]["ut6_complement_invariant"]
                    and bh["ut6_ut7_binary_H_inf"]["ut7_defect_identity_exact"]
                    and bh["odd_anchor_complement_carry"]["equals_minus_2"]
                    and bh["odd_anchor_complement_carry"]["base6_odd_output_occlusion_exact"],
                    f"Base-as-H epimorphism/carry failed at ({xv}, {yv})",
                )

        # 2. General 4-Camera Projective Spatial QEC (all 10 operators + every single-eye fault c=0..3)
        for fault_c in range(4):
            vs = visual_spatial_qec_scene(single_eye_fault=(0, fault_c, Fraction(7, 5)))
            r0 = vs["out_in_and_multipointal_reconstructions"][0]
            r1 = vs["out_in_and_multipointal_reconstructions"][1]
            require(
                len(vs["operators_10"]) == 10
                and vs["spatial_code_d_min"] == 3
                and vs["all_points_recovered_exact"]
                and r0["multipointal_qec_status"] == "SINGLE_EYE_FAULT_REPAIRED_EXACT"
                and r0["repaired_camera"] == fault_c
                and r0["recovered_fault_delta_u"] == Fraction(7, 5)
                and r1["occlusion_rescued_by_multipointal"]
                and vs["diplopia_disambiguation"]["diplopia_eliminated"]
                and vs["divergence_witness"]["status"] == "DIVERGENT_VIRTUAL_DEPTH"
                and vs["accommodation_and_saccade"]["accommodation_focal_2x_exact"]
                and vs["accommodation_and_saccade"]["saccade_epipolar_syndrome_zero"]
                and vs["accommodation_and_saccade"]["saccade_depth_exact"],
                f"Visual-spatial QEC failed at fault_cam={fault_c}",
            )

        # 3. Full Signed Collatz Scene via 10 Visual-Spatial Operators + Out-In A_w Cofactor + Barycentric Cuts
        for x_test, ll_t, q_t, exp_reg in (
            (27, 8, 1, "DIVERGENT_REPELLING"),
            (27, 15, 1, "DIVERGENT_REPELLING"),
            (5, 3, 1, "CONVERGENT_ATTRACTING"),
            (-5, 3, 1, "DIVERGENT_REPELLING"),
            (-17, 11, 1, "DIVERGENT_REPELLING"),
            (5, 3, -1, "DIVERGENT_REPELLING"),
            (19, 5, 5, "CONVERGENT_ATTRACTING"),
        ):
            cv = collatz_visual_spatial_scene(x_test, steps_L=ll_t, q_shift=q_t)
            require(
                cv["block_equation_exact"]
                and cv["convergence_regime"] == exp_reg
                and cv["stereopsis_out_in_exact"]
                and cv["parallax_all_cuts_barycentric_exact"]
                and cv["perspective_dial_width_exact"]
                and cv["diplopia_delta_plus_plus_minus_equals_mu"],
                f"Collatz visual-spatial scene failed at x0={x_test}, L={ll_t}, q={q_t}",
            )
            if cv["saccade_10_to_01"] is not None:
                sc = cv["saccade_10_to_01"]
                require(
                    sc["carry_jump_exact"] and sc["residue_jump_exact"] and sc["v2_delta_u_equals_j"],
                    f"Collatz saccade check failed at x0={x_test}",
                )

        # 4. Blade 17 ('vision') & 47-entry glossary integration
        vb = PRCTSwissMultitool.open_blade("vision", 27)
        ch_v = PRCTSwissMultitool.chain("x + 1/7*x = 19", blades=("aha", "appose", "vision"))
        require(
            vb["blade"] == "vision"
            and vb["blade_no"] == 17
            and vb["kept_primary"]["all_3d_points_recovered_exact"]
            and vb["kept_primary"]["collatz_out_in_stereopsis_exact"]
            and len(ch_v["steps"]) == 3
            and lookup_glossary()["count"] == 47,
            "Blade 17 vision or 47-entry glossary integration failed",
        )

    run_suite("54_visual_spatial_qec_10ops_and_base_as_h_in_tophat", s54)

    # 55. Jacobi Bond-Flux Sexton, Sturm Three-Count Timing (K = z + g + t), Toeplitz & U62/C3C.7 Class Number
    def s55() -> None:
        # 1. Exact square-root-free Jacobi chain & sexton across multiple probes spanning K = 0..5
        #    (including exact Gauss-node zero a = 5/2 where q_1 == q_2 == q_3!)
        for probe_a, exp_K in (
            (Fraction(7, 2), 0),
            (Fraction(11, 4), 1),
            (Fraction(5, 2), 1),
            (Fraction(7, 4), 2),
            (Fraction(5, 4), 3),
            (Fraction(3, 4), 4),
            (Fraction(1, 4), 5),
        ):
            fx = jacobi_bond_flux_sexton(probe_a=probe_a)
            require(
                fx["K_atoms_above_a"] == exp_K
                and fx["trace_sum_rule_exact"]
                and fx["unit_weight_h0_tail_exact"]
                and fx["wronskian_exact"]
                and fx["site_population_exact"]
                and fx["all_hankel_towers_exact"]
                and fx["node_coincidence_q_exact"]
                and fx["reciprocal_flux_identity_exact"]
                and fx["reciprocal_closes_to_stieltjes_L"]
                and fx["total_reversals_equals_K"]
                and fx["three_count_timing_all_exact"]
                and fx["toeplitz_k_minus_K_odd"],
                f"Jacobi bond-flux sexton failed at probe_a={probe_a}",
            )
        # 2. U62 lift-defect character twist & C3C.7 square-class class-number formula across primes
        for pr, b_u in ((7, 10), (19, 10), (23, 10), (419, 10), (31, 2)):
            u62 = u62_lift_defect_and_class_number(p=pr, base=b_u)
            require(
                u62["u62_lift_defect_digits_exact"]
                and u62["character_twist_exact"]
                and u62["control_b_minus_1_fails"],
                f"U62 character twist failed at p={pr}, base={b_u}",
            )
            if pr % 4 == 3:
                c3c = u62["c3c_square_class"]
                require(
                    c3c is not None and c3c["c3c_formula_exact"] and c3c["vanishes_iff_7_mod_8"],
                    f"C3C.7 class-number formula failed at p={pr}",
                )
        u419 = u62_lift_defect_and_class_number(p=419, base=10)
        require(
            u419["c3c_square_class"]["z_square_class"] == 9
            and u419["c3c_square_class"]["class_number_h_neg_p"] == 9,
            "p=419 witness z = h(-419) = 9 failed",
        )

    run_suite("55_jacobi_bond_flux_sexton_sturm_timing_and_u62_class_number", s55)

    # 56. Egyptian Seked/Rwy (W,M,mu) Reciprocity, Base-b Fair-Game, Ternary [4,2,3] & Mod-24 Prime Aperture
    def s56() -> None:
        # 1. Classic (7,3) & Collatz (16,9), (32,9), (128,81) three-modulus reciprocity + Einstein/Bondi + Q_m surface
        for n_v, W_v, M_v in ((23, 7, 3), (105, 7, 3), (37, 16, 9), (91, 32, 9), (142, 128, 81)):
            sr = seked_rwy_three_modulus_reciprocity(n_v, W=W_v, M=M_v)
            require(
                sr["three_modulus_identities_exact"]
                and sr["classic_seked_rwy_einstein"]["beta_plus_is_17_23"]
                and sr["classic_seked_rwy_einstein"]["beta_minus_is_neg_11_19"]
                and sr["classic_seked_rwy_einstein"]["bondi_k_3_2_exact"]
                and sr["classic_seked_rwy_einstein"]["bondi_k_7_exact"]
                and sr["displaced_quotient_surface_exact"],
                f"Seked/Rwy three-modulus reciprocity failed at ({n_v},{W_v},{M_v})",
            )
        # 2. Exhaustive 81-vector check of Ternary [4,2,3] Perfect Hamming Tetracode (PG(1,3) over F_3)
        cw_count_3 = 0
        for trits in product((0, 1, 2), repeat=4):
            td = ternary_tetracode_423_decompose(trits)
            require(
                td["syndrome_of_c_is_zero"]
                and td["recomposed_exact"]
                and td["perfect_9_syndrome_bijection"]
                and td["all_4_single_trit_erasures_exact"],
                f"Ternary [4,2,3] tetracode failed on {trits}",
            )
            if td["syndrome_f3"] == (0, 0):
                cw_count_3 += 1
        require(cw_count_3 == 9, f"Expected 9 ternary [4,2,3] codewords, got {cw_count_3}")
        # 3. Universal Base-b Fair-Game (b=2,3,4,5) & exact B-run cyclic bidiagonal valley shift law
        for bv in (2, 3, 4, 5):
            fg = base_b_fair_game_and_run_matrix(n0=47, base=bv, steps=25, runs=[(2, 1), (1, 2), (1, 1)], q_shift=1, delta_d=-3)
            require(
                fg["fair_game_mean_equals_1"]
                and fg["first_power_balance_exact"]
                and fg["run_matrix"]["cyclic_matrix_exact"]
                and fg["run_matrix"]["all_valley_shift_law_exact"],
                f"Base-{bv} fair-game / run-matrix failed",
            )
        # 4. Mod-24 [8,4,4] prime syndrome conservation & Prime One-Null Aperture across (L, k) pairs
        for Lv, kv in ((4, 2), (5, 2), (7, 4), (10, 6), (12, 7), (16, 10)):
            m24 = mod24_fano_prime_and_one_null_audit(L=Lv, k=kv)
            require(
                m24["fano_orthogonality_exact"]
                and m24["odd_multiplicity_syndrome_conserved"]
                and m24["prime_one_null_aperture_exact"],
                f"Mod-24 Fano prime audit failed at (L={Lv}, k={kv})",
            )

    run_suite("56_seked_rwy_reciprocity_tetracode_423_fair_game_and_mod24", s56)

    # 57. 10-Class M-Reachability Pairing Cocycle, [8,4,4] All-8-Puncture Law, 172-Kernel Fano Closure & Overlapping Real-H
    def s57() -> None:
        m_cls = m_reachability_10class_pairing_cocycle()
        require(
            m_cls["even_image_size"] == 64
            and m_cls["S_size"] == 8
            and m_cls["Q_size"] == 8
            and m_cls["S_cap_Q_is_zero"]
            and m_cls["total_reachability_classes"] == 10
            and m_cls["mixed_nonsymmetric_classes"] == 7
            and m_cls["directed_comparisons_count"] == 42
            and m_cls["all_42_comparisons_closed"]
            and m_cls["directed_triangles_count"] == 210
            and m_cls["all_210_triangles_closed"]
            and m_cls["all_component_xor_marginals_zero"],
            "10-class M-reachability pairing cocycle check failed",
        )
        punc = hamming8_all_punctures_audit()
        require(
            punc["total_checks"] == 2048 and punc["all_2048_puncture_identities_exact"],
            "[8,4,4] all-8-puncture syndrome law failed",
        )
        ext = fano_30_extension_closure_172_and_64()
        require(
            ext["distinct_fano_systems"] == 30
            and ext["closure_kernel_count"] == 172
            and ext["kernel_dimension_histogram"] == {1: 1, 2: 35, 3: 105, 4: 30, 7: 1}
            and ext["max_intersection_depth"] == 2
            and ext["common_mode_words"] == (0, 127)
            and not ext["zero_reflecting_under_30_linear_H"]
            and ext["transition_count"] == 5160
            and ext["rank_gain_histogram"] == {0: 480, 1: 2310, 2: 2100, 3: 270}
            and ext["common_mode_discriminators_count"] == 64
            and ext["discriminator_support_histogram"] == {1: 7, 3: 35, 5: 21, 7: 1},
            "30-Fano 172-kernel extension closure check failed",
        )
        ov = overlapping_real_h_window_calibration([Fraction(3, 2), -1, 4, 0, Fraction(7, 3), -2, 5, 1, -3, Fraction(11, 4)])
        require(
            ov["window_count"] == 4
            and ov["rank_P_trace"] == 4
            and ov["rank_Q_trace"] == 3
            and ov["all_windows_return_exact"]
            and ov["all_7_pins_v18_exact"]
            and ov["substance_relation_orthogonal_exact"]
            and ov["global_overlap_return_exact"],
            "Overlapping real-H 7-window V18 pressure return failed",
        )

    run_suite("57_m_reachability_10class_punctures_172_fano_and_overlapping_real_h", s57)

    # 58. NOT-NOT Double-Annihilator, Cyclotomic Shunts & Blind Modes, Hardware Eq/Im/Miss, Twill/EM18 & 10 Falsifiers
    def s58() -> None:
        # 1. NOT-NOT double annihilator & Period-6 B_7 generator across bases b = 4, 10, 16
        for bv in (4, 10, 16):
            nn = calibration_not_not_and_period_six_bridge(base=bv)
            require(
                nn["ker_A_dim"] == 1
                and nn["first_not_equals_row_A"]
                and nn["second_not_returns_ker_A"]
                and nn["period_six_identities_exact"]
                and nn["b7_integral_left_inverse_exact"]
                and nn["b7_mod2_image_equals_ker_H"],
                f"NOT-NOT / Period-6 B_7 bridge failed at base={bv}",
            )
        # 2. Cyclotomic divided-difference shunts (N_d vs R_d) & cyclotomic blind-mode sieve
        for mv in (6, 10, 12):
            sh = cyclotomic_shunts_and_blind_modes(m=mv, base=10, seq=[1, 2] * (mv // 2))
            require(
                sh["raw_mask_equals_omega_ge_2"]
                and not sh["blind_mode_sieve"]["uniquely_invertible"],
                f"Cyclotomic shunt/blind-mode check failed at m={mv}",
            )
        sh6 = cyclotomic_shunts_and_blind_modes(m=6, base=10, seq=[1, 0, 0, 0, 0, 0])
        require(
            sh6["m6_shunt_closure"]["N6_is_X"]
            and sh6["m6_shunt_closure"]["P6_plus_1_equals_b_plus_1_sq"]
            and sh6["m6_shunt_closure"]["at_b10_24_and_120"]
            and sh6["blind_mode_sieve"]["uniquely_invertible"],
            "m=6 cyclotomic shunt closure or impulse invertibility failed",
        )
        # 3. Type-free bilinear hardware Eq/Im/Miss calibration
        hw = type_free_bilinear_trace_calibration()
        require(
            hw["form_count"] == 4
            and len(hw["collapsed_equivalence_classes"]) == 3
            and len(hw["strict_containment_calibrations"]) >= 3,
            "Type-free bilinear hardware calibration failed",
        )
        # 4. Reciprocal ANDNOT twill & EM18i/j static-vs-dynamic / irreducible 3-way Schur boundary
        tw = reciprocal_andnot_twill_and_boundary_schur()
        require(
            len(tw["reciprocal_2cycles"]) == 2
            and len(tw["directed_3cycles"]) == 1
            and tw["em18i_static_tie_dynamic_split"]["exact"]
            and tw["em18j_irreducible_3way_nkot"]["exact"],
            "Reciprocal ANDNOT twill or EM18i/j Schur check failed",
        )
        # 5. Moving-pin gauge, epoch drift, covariant frame, 5-family partition, & 10 PRCT falsifiers
        mp = moving_pin_covariant_five_family_and_falsifiers()
        require(
            mp["moving_pin_gauge_return_exact"]
            and mp["epoch_drift_law_exact"]
            and mp["covariant_moving_frame_exact"]
            and mp["raw_cleave_return_exact"]
            and mp["crystal_anneal_reversible_exact"]
            and mp["five_family_mutual_residual_exact"]
            and mp["all_10_falsifiers_pass"],
            "Moving-pin / covariant-frame / 5-family / 10-falsifier audit failed",
        )
        # 6. Blades 18-21 integration
        for bname, bno in (("flux", 18), ("seked", 19), ("extension", 20), ("calibrate", 21)):
            ob = PRCTSwissMultitool.open_blade(bname)
            require(ob["blade"] == bname and ob["blade_no"] == bno and ob["detail"] is not None, f"Blade {bname} failed")

    run_suite("58_not_not_shunts_blind_modes_hardware_twill_and_10_falsifiers", s58)

    # 59. Core Engines, Cross-Blade Theorems 34-36 & Unified PRCTCarrier Synthesis
    def s59() -> None:
        # 1. PreparedScene diagnostics: NOT-NOT exact rational conservation laws & reciprocal ANDNOT twill audit
        sc_nn = PreparedScene(
            rows=[
                (1, 2, 3, 1, 0),
                (2, 5, 7, 0, 1),
                (3, 1, 4, 1, 0),
                (4, 3, 7, 0, 0),
            ],
            col_names=("x", "y", "sum_xy", "flag_a", "flag_b"),
        )
        nn_tbl = sc_nn.not_not_calibration_audit(cols=("x", "y", "sum_xy"))
        tw_tbl = sc_nn.andnot_twill_and_boundary_audit()
        require(
            nn_tbl["applicable"]
            and nn_tbl["conservation_law_dim"] == 1
            and nn_tbl["first_not_equals_row_A"]
            and nn_tbl["second_not_returns_ker_A"]
            and tw_tbl["reciprocal_twill_count"] == 1
            and tw_tbl["reciprocal_twills"][0]["pair"] == ("flag_a", "flag_b"),
            "PreparedScene NOT-NOT or ANDNOT twill upgrade failed",
        )

        # 2. analyze_arbitrary_residuals upgrades: overlapping real-H + blind modes + moving-pin + Sturm sexton
        ar_up = analyze_arbitrary_residuals([1, -2, 3, 1, -2, 3, 1, -2])
        require(
            ar_up["overlapping_real_h"] is not None
            and ar_up["overlapping_real_h"]["global_overlap_return_exact"]
            and ar_up["cyclotomic_blind_modes"] is not None
            and ar_up["moving_pin_gauge_exact"] is True
            and ar_up["spectral_sturm_sexton"] is not None
            and ar_up["spectral_sturm_sexton"]["wronskian_exact"]
            and ar_up["spectral_sturm_sexton"]["three_count_timing_all_exact"],
            "analyze_arbitrary_residuals upgrade fields failed",
        )

        # 3. hodge_helmholtz_graph_solve upgrade: moving-pin invariance + live w5 clock-bias metric guard!
        #    Triangle with clock biases giving [11, -9, 2]: exact curl == 0 (11 + (-9) - 2 == 0) YET
        #    physical bounds [1, 1, 2] are violated because |11| > 1 and |-9| > 1!
        hh_w5 = hodge_helmholtz_graph_solve(
            3,
            [(0, 1, 11), (1, 2, -9), (0, 2, 2)],
            edge_bounds=[1, 1, 2],
        )
        require(
            hh_w5["exact_conservative"] is True
            and hh_w5["moving_pin_gauge_invariant"] is True
            and hh_w5["cycle_consistent_but_metric_impossible"] is True
            and len(hh_w5["physical_bound_violations"]) == 2,
            "Hodge-Helmholtz w5 clock-bias metric guard failed",
        )

        # 4. Theorem 34: spectral_sturm_pade_thiele_bridge exact Jacobi == Thiele & squared pole recovery
        for vec_sp, exp_poles in (
            ([1, -2, 3, 1, -2, 3, 1], (Fraction(9), Fraction(4), Fraction(1))),
            ([Fraction(1, 2), Fraction(-3, 2), Fraction(5, 2), Fraction(-1, 2)], (Fraction(25, 4), Fraction(9, 4), Fraction(1, 4))),
            ([4, -4, 4], (Fraction(16),)),
        ):
            br = spectral_sturm_pade_thiele_bridge(vec_sp)
            require(
                br["applicable"]
                and br["bridge_all_exact"]
                and br["jacobi_equals_thiele_at_holdout"]
                and br["thiele_poles_recover_squared_atoms_exact"]
                and br["recovered_thiele_poles"] == exp_poles,
                f"Theorem 34 spectral_sturm_pade_thiele_bridge failed on {vec_sp}",
            )

        # 5. Theorem 35: Seked/Rwy carry coboundary across all 3 signs {-1, 0, +1} + CRT(8,9)=72 mixed-radix perfect code
        seen_rel_carries: set[int] = set()
        for xv, yv, Wv, Mv in (
            (5, 5, 7, 3),    # r_7: 5+5>=7 (kW=1), r_3: 2+2>=3 (kM=1) -> 0
            (2, 2, 7, 3),    # r_7: 2+2<7 (kW=0), r_3: 2+2>=3 (kM=1) -> +1
            (6, 3, 7, 3),    # r_7: 6+3>=7 (kW=1), r_3: 0+0<3 (kM=0) -> -1
            (23, 19, 7, 3),
            (37, 29, 16, 9),
        ):
            sc35 = seked_carry_coboundary_and_crt72_code(
                x=xv, y=yv, W=Wv, M=Mv, word7=0x07, trits4=(1, 1, 2, 0), bit_fault=xv % 7, trit_fault=(yv % 4, 1 + (xv % 2))
            )
            require(
                sc35["all_exact"]
                and sc35["seked_carry_coboundary"]["coboundary_identity_exact"]
                and sc35["seked_carry_coboundary"]["matches_base_as_h_carry_cocycle"]
                and sc35["crt72_mixed_radix_perfect_code"]["crt_72_bijection_exact"]
                and sc35["crt72_mixed_radix_perfect_code"]["simultaneous_dual_plane_recovery_exact"],
                f"Theorem 35 Seked coboundary / CRT72 failed at ({xv},{yv},{Wv},{Mv})",
            )
            seen_rel_carries.add(sc35["seked_carry_coboundary"]["relative_carry_kappa_M_minus_W"])
        require(seen_rel_carries == {-1, 0, 1}, f"Expected all three relative carry values {{-1,0,+1}}, got {seen_rel_carries}")

        # 6. cowork_auto_pipeline across all supported modes
        cw_res = cowork_auto_pipeline([1, -2, 3, 1, -2, 3, 1])
        cw_sek = cowork_auto_pipeline({"n": 23, "W": 7, "M": 3, "trits": (1, 2, 0, 1)})
        cw_flx = cowork_auto_pipeline({"atoms": [(Fraction(3), Fraction(9)), (Fraction(1), Fraction(1))], "probe_a": Fraction(2)})
        cw_cal = cowork_auto_pipeline({"A_matrix": [[1, 1, -1]]})
        cw_vis = cowork_auto_pipeline({"collatz_x": 27, "fault_cam": 1})
        cw_trp = cowork_auto_pipeline({"tropical_coeffs": [6, 2, 0, 1, 4]})
        cw_str = cowork_auto_pipeline(b"PRCT_ZERO_SILO_UPGRADE")
        require(
            cw_res["mode"] == "residuals" and cw_res["spectral_sturm_pade_thiele"]["bridge_all_exact"]
            and cw_sek["mode"] == "seked" and cw_sek["seked_carry_coboundary_crt72"]["all_exact"]
            and cw_flx["mode"] == "flux" and cw_flx["jacobi_bond_flux_sexton"]["wronskian_exact"]
            and cw_cal["mode"] == "calibrate" and cw_cal["not_not_calibration"]["second_not_returns_ker_A"]
            and cw_vis["mode"] == "vision" and cw_vis["visual_spatial_qec"]["all_points_recovered_exact"]
            and cw_trp["mode"] == "tropical" and len(cw_trp["tropical_creases"]["crease_roots"]) >= 1
            and cw_str["mode"] == "stream" and cw_str["final_state_8_punctures_exact"],
            "Upgraded cowork_auto_pipeline modes failed",
        )

        # 7. Theorem 36: Zero-silo PRCTCarrier + chain across non-adjacent blades + PRCTSwissMultitool.synthesize
        ch_ns = PRCTSwissMultitool.chain(
            [(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)],
            blades=("mesh", "series", "flux", "calibrate"),
        )
        require(
            ch_ns["blades_executed"] == ("mesh", "series", "flux", "calibrate")
            and len(ch_ns["carrier_summary"]["lineage"]) == 4
            and ch_ns["carrier_summary"]["residual_count"] >= 5,
            "Zero-silo PRCTCarrier chain (mesh->series->flux->calibrate) failed",
        )
        for syn_payload, exp_arch in (
            ("x + 1/7*x = 19", "equation_or_scalar"),
            ([1, -2, 3, 1, -2, 3, 1], "residual_vector_long"),
            ({"edges": [(0, 1, 11), (1, 2, -9), (0, 2, 2)], "edge_bounds": [1, 1, 2]}, "graph_mesh"),
            ([{"a": 0, "b": 0, "c": 0}, {"a": 0, "b": 1, "c": 1}, {"a": 1, "b": 0, "c": 1}], "relational_table"),
            ({"arrivals": [0, 105, 196, 304, 397, 500], "period": 100, "jitter_bound": 5}, "timing_stream"),
            (b"PRCT_ZERO_SILO_SYNTHESIS_STREAM", "byte_stream"),
        ):
            sy = PRCTSwissMultitool.synthesize(syn_payload)
            require(
                sy["detected_archetype"] == exp_arch
                and sy["cross_blade_certificates"]["all_blades_ran_on_shared_carrier"]
                and sy["cross_blade_certificates"]["zero_silo_handoffs"] >= 2,
                f"PRCTSwissMultitool.synthesize failed for archetype {exp_arch}",
            )
            if exp_arch == "graph_mesh":
                require(sy["cross_blade_certificates"]["w5_cycle_consistent_but_metric_impossible"] is True, "Synthesize missed w5 guard")
            if exp_arch == "residual_vector_long":
                require(sy["cross_blade_certificates"]["spectral_sturm_thiele_bridge_exact"] is True, "Synthesize missed Sturm-Thiele bridge")
            if exp_arch == "equation_or_scalar":
                require(sy["cross_blade_certificates"]["seked_coboundary_and_crt72_exact"] is True, "Synthesize missed Seked+CRT72 bridge")

    run_suite("59_upgraded_core_engines_collaborator_ahas_and_zero_silo_carrier", s59)

    # 60. The Self-Revealing Non-Dual Whole: Theorem 37 (n't, NOT) Galois Closure & Fixpoint Unfolding
    def s60() -> None:
        # 1. Theorem 37: ONE (n't, NOT) adjunction unifies 4 Rest closures & 3 Motion commutators
        ga = not_nt_galois_self_closure_audit()
        require(
            ga["galois_rest_realizations_all_exact"]
            and ga["non_dual_motion_commutators_all_exact"]
            and ga["rest_and_motion_unified_exact"]
            and ga["rest_galois_closures"]["blind_ideal_intersection_after_shear"] == ()
            and ga["motion_non_dual_commutators"]["attained_relative_carry_signs"] == (-1, 0, 1),
            "Theorem 37 (n't, NOT) Galois Rest/Motion unification audit failed",
        )

        # 2. Self-revealing fixpoint unfolding on equation -> spawns multi-modulus Seked coboundary + CRT72 + +2
        r_eq = reveal_from_nots_and_nts("x + 1/7*x = 19")
        require(
            r_eq["fixpoint_reached"]
            and r_eq["rounds_executed"] == 2
            and r_eq["rest_closure_ledger"]["aha_skm_closed_exact"]
            and r_eq["rest_closure_ledger"]["seked_coboundary_and_crt72_exact"]
            and r_eq["motion_commutator_ledger"]["aha_solution"] == Fraction(133, 8)
            and r_eq["motion_commutator_ledger"]["bitwise_nt_NOT_commutator_plus2"],
            "Self-unfolding on equation failed",
        )

        # 3. Self-revealing fixpoint unfolding on periodic blind vector [1, 2, 1, 2, 1, 2]:
        #    MUST automatically discover blind orders (3, 6) AND lift into cyclotomic_blind_ideal discriminator!
        r_bl = reveal_from_nots_and_nts([1, 2, 1, 2, 1, 2])
        require(
            r_bl["fixpoint_reached"]
            and r_bl["rounds_executed"] == 2
            and r_bl["rest_closure_ledger"]["sturm_jacobi_equals_thiele_exact"]
            and r_bl["motion_commutator_ledger"]["recovered_squared_spectral_poles"] == (Fraction(4), Fraction(1))
            and r_bl["motion_commutator_ledger"]["cyclotomic_blind_orders"] == (3, 6)
            and len(r_bl["irreducible_nts_with_discriminators"]) == 1
            and r_bl["irreducible_nts_with_discriminators"][0]["kind"] == "cyclotomic_blind_ideal",
            "Self-unfolding blind vector automatic lift failed",
        )

        # 4. Self-revealing fixpoint unfolding on faulted graph -> lifts curl into spectral poles!
        r_gf = reveal_from_nots_and_nts([(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)])
        require(
            r_gf["fixpoint_reached"]
            and r_gf["rounds_executed"] == 2
            and not r_gf["rest_closure_ledger"]["hodge_exact_conservative"]
            and r_gf["rest_closure_ledger"]["sturm_jacobi_equals_thiele_exact"]
            and r_gf["motion_commutator_ledger"]["cographic_fault_hypotheses"] >= 1,
            "Self-unfolding faulted graph curl->spectral lift failed",
        )

        # 5. Self-revealing fixpoint unfolding on w5 clock-bias graph -> proves irreducible-to-Kirchhoff UN!
        r_w5 = reveal_from_nots_and_nts({"edges": [(0, 1, 11), (1, 2, -9), (0, 2, 2)], "edge_bounds": [1, 1, 2]})
        require(
            r_w5["fixpoint_reached"]
            and r_w5["rest_closure_ledger"]["hodge_exact_conservative"] is True
            and r_w5["motion_commutator_ledger"]["w5_bound_violations"] == 2
            and len(r_w5["irreducible_nts_with_discriminators"]) == 1
            and r_w5["irreducible_nts_with_discriminators"][0]["kind"] == "kirchhoff_curl_zero_metric_un",
            "Self-unfolding w5 clock-bias irreducible UN check failed",
        )

        # 6. Self-revealing fixpoint unfolding on relational table -> NOT-NOT laws + twill + view-join lift!
        r_tb = reveal_from_nots_and_nts([
            {"a": 0, "b": 0, "c": 0},
            {"a": 0, "b": 1, "c": 1},
            {"a": 1, "b": 0, "c": 1},
        ])
        require(
            r_tb["fixpoint_reached"]
            and r_tb["rounds_executed"] == 2
            and r_tb["rest_closure_ledger"]["view_join_repaired_exact"]
            and r_tb["motion_commutator_ledger"]["spurious_phantom_joins_caught"] == 1,
            "Self-unfolding relational table -> partial view join lift failed",
        )

        # 7. Self-revealing fixpoint unfolding on timing stream & byte stream (+ PRCTSwissMultitool.reveal)
        #    Note the emergent 3-round discovery: zero-drift jitter (sum == 0) automatically exposes
        #    cyclotomic blind order d = 1 (Phi_1(z) = z - 1 divides P_r(z))!
        r_tm = PRCTSwissMultitool.reveal({"arrivals": [0, 105, 196, 304, 397, 500], "period": 100, "jitter_bound": 5})
        r_by = PRCTSwissMultitool.reveal(b"PRCT_SELF_REVEALING_WHOLE")
        require(
            r_tm["fixpoint_reached"]
            and r_tm["rounds_executed"] == 3
            and r_tm["rest_closure_ledger"]["sturm_jacobi_equals_thiele_exact"]
            and r_tm["motion_commutator_ledger"]["timing_mean_drift"] == 0
            and 1 in r_tm["motion_commutator_ledger"]["cyclotomic_blind_orders"]
            and r_by["fixpoint_reached"]
            and r_by["rest_closure_ledger"]["epoch_inverse_844_exact"]
            and r_by["rest_closure_ledger"]["final_state_all_8_punctures_exact"]
            and r_by["irreducible_nts_with_discriminators"][0]["kind"] == "fano_30_common_mode_un",
            "Self-unfolding timing or byte stream failed",
        )

    run_suite("60_self_revealing_whole_not_nt_galois_closure_and_fixpoint_unfolding", s60)

    # 61. Theorem 38A/38B: Non-Inline Curvature (Delta-Cancellation), Direct Contacts, Horizon Decimation & -0 != +0
    def s61() -> None:
        # 1. Theorem 38A: Flat Delta-Cancellation & Direct-Contact Factor-Port Purification
        dc = purify_direct_contacts_and_non_curvature(moduli=(5, 7, 10, 11))
        require(
            dc["all_exact"]
            and dc["flat_delta_cancellation"]["gamma_equals_kappa_diff_exact"]
            and dc["flat_delta_cancellation"]["standard_2cocycle_minus_kappa_uv_exact"]
            and dc["flat_delta_cancellation"]["unshifted_2cocycle_failing_twin_caught"]
            and dc["flat_delta_cancellation"]["phase_sum_zero_exact"]
            and dc["flat_delta_cancellation"]["values_in_minus1_0_plus1"]
            and dc["flat_delta_cancellation"]["inline_curvature_needed"] is False
            and dc["direct_vs_indirect_factor_contacts"]["raw_dyadic_indirect_cycles_found"] >= 1
            and dc["direct_vs_indirect_factor_contacts"]["purified_direct_composable_cycles"] == 0
            and dc["direct_vs_indirect_factor_contacts"]["indirect_loop_purified_to_zero"]
            and dc["integral_M_minus_D_equals_2P"]["binary_D2_equals_M2_coalias"]
            and dc["integral_M_minus_D_equals_2P"]["integral_M_minus_D_equals_2P_exact"]
            and dc["direct_operand_and_17_16_equipoise"]["four_corner_P_mu_exact"]
            and dc["direct_operand_and_17_16_equipoise"]["boolean_eta_even_odd_split"] == (8, 8)
            and dc["direct_operand_and_17_16_equipoise"]["equipoise_17_to_16_injective_49_exact"]
            and dc["direct_operand_and_17_16_equipoise"]["posrem_999999_section_exact"]
            and dc["direct_operand_and_17_16_equipoise"]["posrem_witnesses"][999999]["posrem_W"] == 999999
            and dc["direct_operand_and_17_16_equipoise"]["posrem_witnesses"][1285713]["posrem_W"] == 285714,
            "Theorem 38A non-inline curvature / direct-contact purification failed",
        )

        # 2. Theorem 38B: Purified Galois Closure, Horizon Bit Decimation (C_1 <-> C_3), -0 != +0 & Russell's Rainbow
        pg = purify_galois_closure_with_horizon_decimation()
        require(
            pg["all_exact"]
            and pg["horizon_bit_decimation"]["galois_frobenius_C1_fixes_code"]
            and pg["horizon_bit_decimation"]["nonresidue_C3_crosses_to_conjugate"]
            and pg["horizon_bit_decimation"]["conjugate_code_intersection"] == ("0x00", "0x7F")
            and pg["horizon_bit_decimation"]["intersection_is_plus0_and_minus0"]
            and pg["horizon_bit_decimation"]["p7_unique_wall_prime_escape"]
            and pg["horizon_bit_decimation"]["all_2048_diamorph_horizon_hinges_exact"]
            and pg["signed_zero_horizon_eac"]["plus_zero_0x00_fixed"]
            and pg["signed_zero_horizon_eac"]["minus_zero_0x7F_fixed"]
            and pg["signed_zero_horizon_eac"]["all_128_complements_sum_to_minus_zero"]
            and pg["signed_zero_horizon_eac"]["all_16384_pairs_exact_mod_127"]
            and pg["signed_zero_horizon_eac"]["plus_zero_distinct_from_minus_zero"]
            and pg["purified_closure_and_rainbow"]["g8_even_odd_full_proper_views_identical"]
            and pg["purified_closure_and_rainbow"]["g9_same_distinction_face_distinct_reader_graphs"]
            and pg["purified_closure_and_rainbow"]["g9_fiber_counts_g_vs_h"] == (2, 4)
            and pg["purified_closure_and_rainbow"]["positive_galois_hallucinations_743"] == 28
            and pg["purified_closure_and_rainbow"]["polarized_purified_hallucinations_743"] == 0
            and pg["unbounded_relation_scope_guard"]["embedded_10bit_syn13"] == 13
            and pg["unbounded_relation_scope_guard"]["ambient_single_bit_leader"] == 4096
            and pg["unbounded_relation_scope_guard"]["escapes_10bit_carrier_exact"]
            and pg["unbounded_relation_scope_guard"]["galois_and_hamming_are_scene_local_shadows"],
            "Theorem 38B purified Galois / horizon decimation / -0 != +0 / Russell's Rainbow failed",
        )

        # 3. Direct unit checks on rx_eac_n (8-bit +0 != -0) and diamorph_horizon_hinge (0xFF vs 0x00)
        require(
            rx_eac_n(0, 0, 8) == 0
            and rx_eac_n(0xFF, 0xFF, 8) == 0xFF
            and rx_eac_n(0xA5, 0x5A, 8) == 0xFF
            and diamorph_horizon_hinge(0xFF, 3)["q_bit"] == 1
            and diamorph_horizon_hinge(0xFF, 3)["deletion7"] == 0x7F
            and diamorph_horizon_hinge(0xFF, 3)["contraction7"] == 0x00
            and diamorph_horizon_hinge(0x00, 3)["q_bit"] == 0,
            "8-bit rx_eac_n or diamorph_horizon_hinge check failed",
        )

        # 4. PRCTWhole.unfold non-inline curvature gate (False on flat equation, True on curved/faulted graph)
        u_flat = PRCTWhole.unfold("x + 1/7*x = 19")
        u_curv = PRCTWhole.unfold([(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)])
        require(
            u_flat["contact_and_non_curvature_gate"]["inline_curvature_bias_excised"] is True
            and u_flat["contact_and_non_curvature_gate"]["curvature_escalated_only_on_surviving_nonflat_defect"] is False
            and u_curv["contact_and_non_curvature_gate"]["curvature_escalated_only_on_surviving_nonflat_defect"] is True
            and u_flat["horizon_decimation_and_minus_zero"]["signed_zero_distinct_7bit"] is True
            and u_flat["unbounded_scene_scope"]["galois_hamming_role"] == "scene_local_shadow_of_unbounded_relation"
            and u_flat["unbounded_scene_scope"]["global_finite_width_imposed"] is False
            and u_flat["unbounded_scene_scope"]["russells_rainbow_reader_graphs_preserved"] is True,
            "PRCTWhole.unfold non-inline curvature / horizon / unbounded scope gate failed",
        )

    run_suite("61_direct_contact_non_curvature_purified_galois_horizon_decimation_and_minus_zero", s61)

    # 62. Theorem 39: Nine Harmonic Perspective Laws, Modular Null-to-Output Lift & Dynamic Horizon Binary Carry
    def s62() -> None:
        # 1. All 9 shared-human-perspective exact Z/Q geometric laws (each paired with a failing twin)
        nh = verify_nine_harmonic_perspective_laws()
        require(
            nh["all_exact"]
            and nh["c01_overlapping_gluing_and_loop_flip"]
            and nh["c02_flat_view_stretch_and_shape_size_tradeoff"]
            and nh["c03_three_complementary_s2_views"]
            and nh["c04_seam_shortcut_and_hidden_full_turns"]
            and nh["c05_corner_gap_balance_and_dual_swap"]
            and nh["c06_sightline_crossing_and_blind_ring"]
            and nh["c07_shifting_anchor_and_weight_history_kernel_dim"]["exact"]
            and nh["c07_shifting_anchor_and_weight_history_kernel_dim"]["kernel_dim"] == 4
            and nh["c08_zooming_out_majority_reversal"]["exact"]
            and nh["q160_route_agreement_and_discrepancy_vector"]["exact"],
            "Nine shared-human-perspective harmonic laws failed",
        )

        # 2. Static 8-seat / 28-contact / 56-section / 105-matching modular null-to-output lift (35 partitions)
        mn = verify_modular_null_to_output_lift()
        require(
            mn["all_exact"]
            and mn["counts"] == {"seats": 8, "contacts": 28, "sections": 56, "matchings": 105, "unordered_4_4_partitions": 35}
            and mn["ha1_ha2_ha3_exact"]
            and mn["all_35_qQ_in_ker_MT"]
            and mn["all_35_qQ_outside_R_A7Z_index_2"]
            and mn["failing_twin_even_lift_trivial"],
            "Modular null-to-output connecting lift failed",
        )

        # 3. Dynamic signed-zero swap, bound-free s2(3m)/s2(9m), recursive 3-adic lift, coupled tower & Safeguard #17
        dh = audit_dynamic_horizon_binary_carry_and_coupled_tower(max_m_carry=2000)
        require(
            dh["all_exact"]
            and dh["signed_zero_drain_swap"]["positive_horizon_a_prime_exact"]
            and dh["signed_zero_drain_swap"]["negative_horizon_e_concat_exact"]
            and dh["signed_zero_drain_swap"]["failing_twins_tripped"]
            and dh["binary_carry_bounds"]["step1_s2_3m_violations"] == 0
            and dh["binary_carry_bounds"]["step2_s2_9m_violations"] == 0
            and dh["binary_carry_bounds"]["sharp_peak_witnesses_exact"]
            and dh["recursive_3adic_and_coupled_tower"]["recursive_3adic_amplification_exact"]
            and dh["recursive_3adic_and_coupled_tower"]["bijective_integral_null_lift_exact"]
            and dh["recursive_3adic_and_coupled_tower"]["coupled_2S_3K_tower_exact"]
            and dh["safeguard_17_and_failing_twins"]["no_forced_midpoint_symmetrization_exact"]
            and dh["safeguard_17_and_failing_twins"]["mersenne63_scale_core_indivisible"]
            and dh["safeguard_17_and_failing_twins"]["pm2_carry_flip_100pct_exact"],
            "Dynamic horizon binary carry / coupled tower / Safeguard #17 failed",
        )

    run_suite("62_nine_harmonic_perspectives_modular_null_lift_and_dynamic_horizon_carry", s62)

    # 63. Clean-table & file-path reveal regression + Continuous Signed-Zero Seam, Neighbor-Gap Equipoise & Hankel Law
    def s63() -> None:
        import tempfile

        # 1. Clean-table witness (6 columns, 11 rows, zero phantom joins) must NOT crash reveal_from_nots_and_nts
        clean_cols = ("c0", "c1", "c2", "c3", "c4", "c5")
        clean_rows = [(i, i % 3, i % 2, (i * 2) % 5, i + 10, i * i) for i in range(11)]
        rev_clean = reveal_from_nots_and_nts({"rows": clean_rows, "col_names": list(clean_cols)})
        require(
            rev_clean["fixpoint_reached"]
            and rev_clean["rest_closure_ledger"].get("view_join_repaired_exact") is True
            and rev_clean["motion_commutator_ledger"].get("spurious_phantom_joins_caught") == 0,
            "Clean lossless table failed in reveal_from_nots_and_nts",
        )

        # 2. Existing JSON and CSV file paths must be opened as tables, never hashed as filename text
        with tempfile.TemporaryDirectory() as td:
            p_json = Path(td) / "clean_table.json"
            p_json.write_text(
                json.dumps({"rows": [list(r) for r in clean_rows], "col_names": list(clean_cols)}),
                encoding="utf-8",
            )
            rev_file_json = reveal_from_nots_and_nts(str(p_json))
            require(
                rev_file_json["fixpoint_reached"]
                and rev_file_json["input_archetype"] != "text_or_symbol_stream"
                and rev_file_json["rest_closure_ledger"].get("view_join_repaired_exact") is True,
                "JSON file path was not opened by reveal_from_nots_and_nts",
            )
            p_csv = Path(td) / "clean_table.csv"
            p_csv.write_text(
                ",".join(clean_cols) + "\n" + "\n".join(",".join(str(x) for x in r) for r in clean_rows) + "\n",
                encoding="utf-8",
            )
            rev_file_csv = reveal_from_nots_and_nts(str(p_csv))
            require(
                rev_file_csv["fixpoint_reached"]
                and rev_file_csv["input_archetype"] != "text_or_symbol_stream"
                and rev_file_csv["rest_closure_ledger"].get("view_join_repaired_exact") is True,
                "CSV file path was not opened by reveal_from_nots_and_nts",
            )

        # 3. Exact Z/Q continuous signed-zero seam, neighbor-gap equipoise vs. rest, two blind towers, & Cauchy-Binet Hankel law
        cs = verify_continuous_seam_and_hankel_substance_relation()
        require(
            cs["all_exact"]
            and cs["two_blind_towers_and_source_positivity"]["exact"]
            and cs["neighbor_gap_equipoise"]["exact"]
            and cs["continuous_one_way_signed_zero_seam"]["exact"]
            and cs["cauchy_binet_substance_times_relation"]["real_positive_exact"]
            and cs["cauchy_binet_substance_times_relation"]["surplus_flip_exact"],
            "Continuous seam / neighbor-gap equipoise / Cauchy-Binet Hankel verification failed",
        )

    run_suite("63_reveal_clean_table_filepath_and_continuous_seam_hankel", s63)

    # 64. User-Parameterized Exact Z/Q Perspective Solvers (Stretch, Blind Ring, Moving Anchor, Equipoise, Hankel)
    def s64() -> None:
        # 1. Flat-view stretch tensor: isometry vs. conformal-only vs. equal-area-only
        st_iso = analyze_flat_view_stretch([[Fraction(3, 5), Fraction(-4, 5)], [Fraction(4, 5), Fraction(3, 5)]])
        st_conf = analyze_flat_view_stretch([[2, 0], [0, 2]])
        st_area = analyze_flat_view_stretch([[2, 0], [0, Fraction(1, 2)]])
        require(
            st_iso["is_isometry"] and st_iso["area_stretch_sq_det_M"] == 1
            and st_conf["is_conformal"] and not st_conf["is_isometry"] and st_conf["area_stretch_sq_det_M"] == 16
            and st_area["is_equal_area"] and not st_area["is_conformal"] and st_area["shape_discriminant_2d"] > 0,
            "analyze_flat_view_stretch classification or failing twins broke",
        )

        # 2. Three-landmark blind ring: on-ring (3,4) vs. off-ring (6,6) on radius-5 circle
        br_on = check_three_landmark_blind_ring([(5, 0), (0, 5), (-5, 0)], (3, 4))
        br_off = check_three_landmark_blind_ring([(5, 0), (0, 5), (-5, 0)], (6, 6))
        require(
            br_on["on_blind_ring"] and br_on["circumcenter"] == (0, 0) and br_on["radius_sq"] == 25
            and not br_off["on_blind_ring"] and br_off["circumcircle_det"] != 0,
            "check_three_landmark_blind_ring failed on-ring/off-ring separation",
        )

        # 3. Moving-anchor weight kernel: N=5 in 2D => generic dim = 2*5 - 2 - 4 = 4
        pos5 = [(0, 0), (1, 0), (0, 1), (2, 1), (1, 3)]
        vel5 = [(1, 0), (0, 1), (-1, 1), (2, -1), (0, -2)]
        mk = compute_moving_anchor_weight_kernel(pos5, vel5)
        require(
            mk["kernel_dim"] == 4 and mk["generic_formula_2N_minus_2_minus_2d"] == 4,
            "compute_moving_anchor_weight_kernel dimension mismatch",
        )

        # 4. Neighbor-gap equipoise on arbitrary rational roots (source-only == list form + exact closure margin 1 - e)
        eq = compute_neighbor_gap_equipoise([Fraction(-3), Fraction(-1), Fraction(0), Fraction(2), Fraction(5)])
        require(
            eq["all_source_only_identities_exact"]
            and eq["pair_count"] == 4
            and all(
                p["closure_margin_1_minus_e"] == Fraction(1) - p["equipoise_e_list"]
                and p["closes_under_frozen_rest"] == (p["equipoise_e_list"] < 1)
                for p in eq["pairs"]
            ),
            "compute_neighbor_gap_equipoise failed",
        )

        # 5. Cauchy-Binet Hankel on positive real atoms vs. off-axis conjugate surplus/flip
        hk_real = compute_cauchy_binet_hankel([1, Fraction(1, 2), Fraction(1, 3), Fraction(1, 5)])
        hk_neg = compute_cauchy_binet_hankel([1, Fraction(1, 2), Fraction(1, 3), Fraction(-1, 5)])
        hk_surplus = compute_cauchy_binet_hankel([0, 10], conj_pairs=[(5, 4, 1)], max_order=2)
        hk_flip = compute_cauchy_binet_hankel([0, 10], conj_pairs=[(5, 6, 1)], max_order=2)
        require(
            hk_real["all_even_positive"] and hk_real["all_odd_positive"] and hk_real["cauchy_binet_direct_sum_exact"]
            and hk_neg["all_even_positive"] and not hk_neg["all_odd_positive"]
            and hk_surplus["even_hankel_minors"][1] == 72 and hk_flip["even_hankel_minors"][1] == -88,
            "compute_cauchy_binet_hankel failed passing/failing separation",
        )

    run_suite("64_user_parameterized_perspective_geometry_equipoise_and_hankel", s64)

    # 65. Three Cross-Face Mathematical Discoveries (Thiele-Seam-Hankel Discriminant, Stretch+Curl Dual Split, Pointwise Shear Gamma=0 Bridge)
    def s65() -> None:
        # Discovery 1: Exact Q[u] Jacobi-Thiele-Equipoise-Cauchy-Binet seam discriminant disc_u = 16 c^2 g
        seam = audit_spectral_seam_thiele_discriminant(
            center_c=Fraction(3),
            g_values=(Fraction(2), Fraction(0), Fraction(-2)),
            extra_real_atoms=(Fraction(7), Fraction(11)),
        )
        require(
            seam["all_exact"]
            and seam["backward_heat_disc_slope_d_disc_dtau"] == 32 * 9
            and seam["scans"][0]["regime"] == "real_on_axis_plus0"
            and seam["scans"][0]["disc_u_recovered"] == 16 * 9 * 2
            and seam["scans"][0]["top_u_hankel_det"] > 0
            and seam["scans"][1]["regime"] == "seam_zero_degree_drop"
            and seam["scans"][1]["froissart_degree_drop_at_seam"] is True
            and seam["scans"][1]["top_u_hankel_det"] == 0
            and seam["scans"][2]["regime"] == "off_axis_conjugate_minus0"
            and seam["scans"][2]["disc_u_recovered"] == -16 * 9 * 2
            and seam["scans"][2]["top_u_hankel_det"] < 0
            and all(sc["hankel_equals_positive_square_times_disc"] and sc["failing_twin_wrong_center_breaks_disc"] for sc in seam["scans"]),
            "Discovery 1 (Thiele-Seam-Hankel discriminant bridge) failed",
        )

        # Discovery 2: Exact Q stretch + curl + signed orientation split tr(J)^2 + det(W) = tr(M) + 2 det(J)
        rot = analyze_flat_view_stretch([[Fraction(3, 5), Fraction(-4, 5)], [Fraction(4, 5), Fraction(3, 5)]])
        refl = analyze_flat_view_stretch([[Fraction(3, 5), Fraction(4, 5)], [Fraction(4, 5), Fraction(-3, 5)]])
        shear = analyze_flat_view_stretch([[2, 0], [0, Fraction(1, 2)]])
        ident = analyze_flat_view_stretch([[1, 0], [0, 1]])
        comb = analyze_flat_view_stretch([[2, 1], [0, 1]])
        require(
            rot["stretch_curl_regime"] == "pure_rotation_isometry"
            and rot["has_rotational_curl"] is True
            and rot["det_J"] == 1
            and rot["stretch_curl_identity_exact"] is True
            and rot["cauchy_riemann_defect_sq_2d"] == 0
            and refl["stretch_curl_regime"] == "orientation_reversing_isometry"
            and refl["has_rotational_curl"] is False
            and refl["det_J"] == -1
            and refl["stretch_curl_identity_exact"] is True
            and shear["stretch_curl_regime"] == "equal_area_no_curl"
            and shear["has_rotational_curl"] is False
            and shear["stretch_curl_identity_exact"] is True
            and shear["cauchy_riemann_defect_sq_2d"] > 0
            and ident["stretch_curl_regime"] == "identity_isometry"
            and comb["stretch_curl_regime"] == "combined_stretch_and_curl"
            and comb["stretch_curl_identity_exact"] is True,
            "Discovery 2 (exact Q stretch+curl+orientation split) failed",
        )

        # Discovery 3: Why periodic base-shear unblinding b' = b + mh is carry-free (pointwise Gamma_m == 0) + non-multiple failing twin
        sh6 = verify_shear_zero_gamma_bridge(m=6, b=2, h=1, non_multiple_delta=1)
        sh12 = verify_shear_zero_gamma_bridge(m=12, b=3, h=2, non_multiple_delta=5)
        require(
            sh6["all_exact"]
            and sh6["pointwise_gamma_zero_all_pairs"] is True
            and sh6["failing_twin_period_sum_still_zero"] is True
            and sh6["failing_twin_injects_carry_distortion"] is True
            and sh12["all_exact"]
            and sh12["pointwise_gamma_zero_all_pairs"] is True
            and sh12["failing_twin_nonzero_pointwise_gamma_count"] > 0,
            "Discovery 3 (pointwise Delta-Cancellation shear bridge) failed",
        )

    run_suite("65_three_cross_face_discoveries_thiele_seam_curl_stretch_and_shear_gamma", s65)

    # 66. Anti-Topography Gate: Negative Rendition + Dispersed Whole vs. Gratuitous Added Topography (with Genuine-Obstruction Failing Twin)
    def s66() -> None:
        at = audit_anti_topography_principle()
        require(
            at["all_exact"]
            and at["witness_table"]["verdict"] == "DISSUADE_ADDED_TOPOGRAPHY"
            and at["witness_table"]["added_topography_artifact"]["hallucinated_rows"] == 28
            and at["witness_network"]["verdict"] == "DISSUADE_ADDED_TOPOGRAPHY"
            and at["witness_network"]["added_topography_artifact"]["smears_healthy_nodes"] is True
            and at["witness_periodic_shear"]["verdict"] == "DISSUADE_ADDED_TOPOGRAPHY"
            and at["witness_roots"]["verdict"] == "DISSUADE_ADDED_TOPOGRAPHY"
            and at["witness_seam_degree_shed"]["degree_drops_at_seam_g0"] is True
            and at["failing_twin_genuine_obstruction"]["separates_gratuitous_from_genuine"] is True,
            "Anti-Topography Principle gate or genuine-obstruction failing twin failed",
        )

    run_suite("66_anti_topography_negative_rendition_and_dispersed_whole_gate", s66)

    # 67. Carrier-Bias Law (Ordered Magnitudes vs Parity) & Wind13 Exponent-Preserving Lattice
    def s67() -> None:
        bias = audit_carrier_bias()
        require(
            bias["all_exact"]
            and bias["recommended_carrier"] == CarrierKind.ORDERED
            and bias["forbidden_on_ordered"] == "hamming743_unweighted_snap"
            and bias["bit6_to_bit0_weight_ratio"] == 64
            and bias["cliff_jump_0x7F_to_0x80_hamming_bits"] == 8
            and bias["cliff_jump_0x3F7F_to_0x3F80_factor"] == Fraction(256, 255)
            and bias["wind13_beats_hamming_on_ordered"]
            and bias["parity_carrier_zero_syndrome_codewords"] == 16,
            "Carrier-Bias Gate (ordered vs parity) failed",
        )
        # Wind13 preserves exponent across 0x3F7F..0x3F80 seam without 2^128 cliff blow-up
        for w in (0x3F7F, 0x3F80, 0x3F95, 0x4049, 0xBF80, 0xC049):
            tok = Wind13Codec.encode_u16(w)
            rec_q = Wind13Codec.decode_to_fraction(tok)
            orig_q = _bf16_to_exact_fraction(w)
            rel_err = abs(rec_q - orig_q) / abs(orig_q)
            require(
                tok[1] == ((w >> 7) & 0xFF)
                and tok[0] == ((w >> 15) & 1)
                and rec_q == orig_q and rel_err == 0,
                f"Wind13 exponent/error invariant failed at {hex(w)}",
            )

    run_suite("67_llms_carrier_bias_and_wind13_lattice", s67)

    # 68. GapNotSpace Codec (Void-Gap Lossless Encoding + Non-Monotone Failing Twin)
    def s68() -> None:
        for seq in ((10, 11, 15, 22, 23), (0, 7, 42, 100), (999,), ()):
            pkt = GapNotSpaceCodec.encode(seq)
            rec = GapNotSpaceCodec.decode(pkt)
            require(rec == seq, f"GapNotSpace round-trip failed for {seq}")
            if seq:
                require(pkt["span"] == pkt["length"] + pkt["excluded_void_count"], "GapNotSpace span conservation failed")
        bad_caught = False
        try:
            GapNotSpaceCodec.encode((5, 5, 6))
        except PRCTInputError:
            bad_caught = True
        require(bad_caught, "Failing twin: non-strict monotone sequence must be rejected")

    run_suite("68_llms_gap_not_space_lossless_void_codec", s68)

    # 69. GF(16) RS(15,11): every single (225) and double (23,625) nibble error corrected (exhaustive); beyond radius
    def s69() -> None:
        msg = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
        cw = GF16ZeroByteECC.encode_11_into_15_nibbles(msg)
        require(GF16ZeroByteECC.syndromes(cw) == (0, 0, 0, 0), "RS(15,11) zero syndrome failed")
        for i in range(15):
            for e in range(1, 16):
                cor = list(cw)
                cor[i] ^= e
                res1 = GF16ZeroByteECC.decode_15(cor)
                require(res1["status"] == "CORRECTED_1" and list(res1["data"]) == msg, f"RS single-error ({i},{e}) failed")
        for i in range(15):
            for j in range(i + 1, 15):
                for e in range(1, 16):
                    for f in range(1, 16):
                        cor2 = list(cw)
                        cor2[i] ^= e
                        cor2[j] ^= f
                        res2 = GF16ZeroByteECC.decode_15(cor2)
                        require(res2["status"] == "CORRECTED_2" and list(res2["data"]) == msg, f"RS double-error ({i},{j},{e},{f}) failed")
        # Beyond the correction radius (d_min = 5): (0,4,9) is flagged UNCORRECTABLE, while bounded-distance
        # 3-error patterns within Hamming distance <= 2 of another codeword decode to that codeword. Both are checked honestly.
        cor3 = list(cw)
        cor3[0] ^= 0x1
        cor3[4] ^= 0x2
        cor3[9] ^= 0x4
        res3 = GF16ZeroByteECC.decode_15(cor3)
        require(res3["status"] == "UNCORRECTABLE" and res3["data"] is None, "RS(15,11) triple error (0,4,9) not flagged")
        miscorrected = None
        for i in range(15):
            for e in range(1, 16):
                cand = list(cw)
                cand[0] ^= 0x1
                cand[4] ^= 0x2
                cand[i if i not in (0, 4) else 14] ^= e
                r = GF16ZeroByteECC.decode_15(cand)
                if r["status"] != "UNCORRECTABLE" and list(r["data"]) != msg:
                    miscorrected = (i, e)
                    break
            if miscorrected:
                break
        require(miscorrected is not None, "expected a triple error beyond the radius to decode to another codeword")

    run_suite("69_llms_gf16_zero_byte_rs15_11_ecc", s69)

    # 70. ExactDotF40 Carry-Save Dot, Tail Trit & Certified Early Exit
    def s70() -> None:
        d1 = ExactDotF40.dot_exact([1, 2, 3], [Fraction(1, 2), Fraction(1, 3), Fraction(1, 4)], quantum=Fraction(1, 8))
        d1_rev = ExactDotF40.dot_exact([3, 2, 1], [Fraction(1, 4), Fraction(1, 3), Fraction(1, 2)], quantum=Fraction(1, 8))
        require(
            d1["exact"] == Fraction(23, 12)
            and d1["exact"] == d1_rev["exact"]
            and d1["tail_trit"] == 1
            and d1["approx_quantum"] + d1["tail_residual"] == d1["exact"],
            "ExactDotF40 carry-save / tail trit identity failed",
        )
        ee_pass = ExactDotF40.certified_early_exit([1, 1, 1, 1], [1, 1, 0, 0], threshold=5, prefix_len=2)
        ee_twin = ExactDotF40.certified_early_exit([1, 1, 10, 10], [1, 1, 1, 1], threshold=5, prefix_len=2)
        require(
            ee_pass["pruned"] is True
            and ee_pass["certificate_sound"] is True
            and ee_twin["pruned"] is False
            and ee_twin["certificate_sound"] is True,
            "ExactDotF40 early-exit certificate vs tight failing twin failed",
        )

    run_suite("70_llms_exact_dot_f40_tail_trit_and_early_exit", s70)

    # 71. Mersenne Tess M61 = 2^61 - 1 Associativity & O(log N) Tamper Localization
    def s71() -> None:
        a, b, c = b"FACE_I_", b"FACE_II_III_", b"FACE_IV_ONE"
        ha, hb, hc = (
            MersenneTessLocalizer.hash_bytes(a),
            MersenneTessLocalizer.hash_bytes(b),
            MersenneTessLocalizer.hash_bytes(c),
        )
        hab = MersenneTessLocalizer.combine(ha, hb, len(b))
        hbc = MersenneTessLocalizer.combine(hb, hc, len(c))
        left_assoc = MersenneTessLocalizer.combine(hab, hc, len(c))
        right_assoc = MersenneTessLocalizer.combine(ha, hbc, len(b) + len(c))
        full = a + b + c
        root_tree, _ = MersenneTessLocalizer.build_tree(full, leaf_size=4)
        require(
            left_assoc == right_assoc == MersenneTessLocalizer.hash_bytes(full) == root_tree,
            "M61 associative concatenation invariant failed",
        )
        bad = bytearray(full)
        bad[3] ^= 0x11
        bad[17] ^= 0x80
        loc = MersenneTessLocalizer.localize_tamper(full, bytes(bad))
        clean_loc = MersenneTessLocalizer.localize_tamper(full, full)
        require(
            loc["tamper_indices"] == (3, 17) and not loc["root_match"]
            and clean_loc["tamper_indices"] == () and clean_loc["root_match"],
            "M61 range-bisection localization failed",
        )

    run_suite("71_llms_mersenne_tess_m61_associative_localizer", s71)

    # 72. BoundedContextEngine (All 4 Faces Jointly + Explicit Failing Twin Per Face)
    def s72() -> None:
        bce = BoundedContextEngine.audit_end_to_end()
        require(
            bce["all_exact"]
            and bce["face1_ambient_contrast"]["raw_dot_hijacked_by_hub"]
            and bce["face1_ambient_contrast"]["recovers_needle"]
            and bce["face2_epoch_inverse"]["byte_overhead_ratio"] == Fraction(1, 1)
            and bce["face2_epoch_inverse"]["lossless_roundtrip"]
            and bce["face3_way_rope_chirality"]["chirality_separated"]
            and bce["face4_mean_shift_eviction"]["needle_preserved"],
            "BoundedContextEngine 4-Face unity check failed",
        )

    run_suite("72_llms_bounded_context_four_face_unity", s72)

    # 73. Zero-SymPy Collatz Operator Dissolution & mod NOT Field (m=2^k vs m=24)
    def s73() -> None:
        c24 = dissolve_collatz_operators(modulus=24)
        c16 = dissolve_collatz_operators(modulus=16)
        require(
            c24["all_exact"]
            and c24["zero_external_deps"]
            and c24["sympy_replaced"]
            and c24["d2_polynomial_diff_coeffs_x_q_1"] == [0, 2, -2]
            and c24["bitwise_xor_equals_mod_not"] is False
            and c16["all_exact"]
            and c16["bitwise_xor_equals_mod_not"] is True
            and c24["failing_twin_q3_breaks_commutativity"],
            "Zero-sympy Collatz operator dissolution or mod NOT check failed",
        )

    run_suite("73_zero_sympy_collatz_operator_dissolution_and_mod_not", s73)

    # 74. Unified THE ONE (ObservationPacket Double-Entry, analyze() & showcase())
    def s74() -> None:
        sc_res = showcase()
        require(sc_res["all_exact"], "THE ONE showcase() failed")
        # Test Persistence taxonomy & double-entry across key states
        p_closed = analyze({"gf16_nibbles": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]})
        cw = p_closed["details"]["codeword15"]
        bad1 = list(cw)
        bad1[4] ^= 0x7
        p_rep = analyze({"gf16_received": bad1})
        bad3 = list(cw)
        bad3[0] ^= 0x1
        bad3[5] ^= 0x2
        bad3[10] ^= 0x4
        p_inc = analyze({"gf16_received": bad3})
        p_disp = analyze({"b16_words": [0x3F7F, 0x3F80, 0x3F95]})
        p_bytes = analyze(b"THE_ONE_STREAM_PACKET")
        p_w5 = analyze({"edges": [(0, 1, 11), (1, 2, -9), (0, 2, 2)], "edge_bounds": [1, 1, 2]})
        require(
            p_closed["persistence"] == Persistence.CLOSED
            and p_closed["packet"]["double_entry_verified"]
            and p_rep["persistence"] == Persistence.REPAIRABLE
            and p_rep["packet"]["double_entry_verified"]
            and p_inc["persistence"] == Persistence.INCOMPATIBLE
            and p_disp["carrier_kind"] == CarrierKind.ORDERED
            and p_disp["packet"]["double_entry_verified"]
            and p_bytes["carrier_kind"] == CarrierKind.PARITY
            and p_bytes["packet"]["algebra_law"] == "xor"
            and p_bytes["packet"]["double_entry_verified"]
            and p_w5["persistence"] == Persistence.INCOMPATIBLE
            and p_w5["packet"]["double_entry_verified"],
            "THE ONE unified analyze() Persistence / CarrierKind / double-entry check failed",
        )

    run_suite("74_the_one_unified_analyze_packet_and_showcase", s74)

    def s75() -> None:
        weights = [0x3F80, 0x3FC0, 0x4000, 0x4040, 0xBF80]
        packed = Wind13Codec.pack_row(weights)
        require(len(packed) == Wind13Codec.row_bytes(len(weights)), "Wind13 row_bytes mismatch")
        require(Wind13Codec.unpack_row(packed, len(weights)) == tuple(weights), "Wind13 pack/unpack mismatch")
        w_audit = Wind13Codec.wind13_row_roundtrip_audit(weights)
        require(w_audit["roundtrip_bit_exact"] and w_audit["span32_overflow_rejected"], "Wind13 audit failed")
        # Failing twin: exponent span >= 32 rejected
        rejected = False
        try:
            Wind13Codec.pack_row([0x0080, 0x1080])
        except PRCTInputError:
            rejected = True
        require(rejected, "Wind13 span32 overflow failing twin not rejected")

        # BF16 partner-LSB SECDED (224 singles, 120 doubles, all 560 triples + CRC twin)
        sd = BF16SecdedInplace.verify_560_triples_and_crc_twin()
        require(
            sd["all_exact"] and sd["single_bits_repaired"] == 224
            and sd["double_words_detected"] == 120 and sd["triple_words_detected"] == 560
            and sd["partner_crc_twin_rejected"],
            "BF16SecdedInplace 560-triple + CRC audit failed",
        )
        b16 = [(0x3F80 + i * 0x10) & 0xFFFF for i in range(16)]
        p16 = [(0x4000 + i * 0x10) & 0xFFFF for i in range(16)]
        eb, ep = BF16SecdedInplace.encode_pair(b16, p16)
        require(BF16SecdedInplace.heal_block(eb, ep)["status"] == "CLEAN", "SECDED clean block status wrong")
        eb_1 = list(eb)
        eb_1[5] ^= 0x0020
        healed = BF16SecdedInplace.heal_block(eb_1, ep)
        require(healed["status"] == "REPAIRED" and healed["healed"] == tuple(eb), "SECDED 1-bit heal failed")
        ep_bad = list(ep)
        ep_bad[0] ^= 0x0001
        require(BF16SecdedInplace.heal_block(eb, ep_bad)["status"] == "PARITY_CORRUPT", "SECDED CRC failing twin failed")

    run_suite("75_llms_wind13_row_and_bf16_secded_560_triples", s75)

    def s76() -> None:
        jew = JewelGemvEngine.gemv_certified_interval(
            [[0x3F80, 0x4000, 0x4080], [0x3F00, 0x3F80, 0x3F00]],
            [Fraction(1), Fraction(2), Fraction(4)],
        )
        require(
            jew["winner_matches_exact"]
            and jew["winner_row"] == 0
            and jew["exact_rows"] == (Fraction(21), Fraction(9, 2))
            and len(jew["add_only_lut_demo"]) == 128
            and jew["add_only_lut_demo"][0] == 384,
            "JewelGemvEngine exact certified GEMV failed",
        )
        # Early-exit soundness on clear margin
        fast = JewelGemvEngine.gemv_certified_interval(
            [[0x4080, 0x3C00], [0x3F80, 0x3C00]],
            [Fraction(1), Fraction(1)],
            stop_on_margin=True,
        )
        require(fast["winner_matches_exact"] and fast["early_exited"] and fast["tiers_executed"] < fast["total_tiers"], "Jewel early exit did not trigger cleanly")
        twin = JewelGemvEngine.truncation_trap_failing_twin()
        require(twin["trapped_naive_rescued_by_interval"], "Jewel truncation trap failing twin failed")

    run_suite("76_llms_jewel_gemv_certified_interval_and_truncation_twin", s76)

    def s77() -> None:
        # Zero-mul Mersenne associative compose + palindrome sieve + binary tree tamper localization
        f_ab = MersenneTessLocalizer.fold_bytes(b"HELLO", r=31)
        f_a = MersenneTessLocalizer.fold_bytes(b"HEL", r=31)
        f_b = MersenneTessLocalizer.fold_bytes(b"LO", r=31)
        require(MersenneTessLocalizer.compose(f_a, f_b, 2, r=31) == f_ab, "Mersenne zero-mul compose associativity failed")
        require(MersenneTessLocalizer.sieve_bytes(b"ABCCBA", r=31)["is_palindrome"], "Mersenne palindrome positive check failed")
        require(not MersenneTessLocalizer.sieve_bytes(b"ABCD", r=31)["is_palindrome"], "Mersenne palindrome failing twin failed")
        tamper = MersenneTessLocalizer.localize_tamper(b"PRCT_SILICON_TESS_TEST", b"PRCT_SiLICON_TESS_TEsT")
        require(tamper["tamper_indices"] == (6, 20), f"Mersenne tamper mismatch: {tamper['tamper_indices']}")

        # Safetensors headerless binary tw_walk scanner
        buf = SafetensorsBinaryScanner.build_synthetic_safetensors(
            [
                ("blk.0.attn_q.weight", (4, 8), "BF16", bytes(64)),
                ("blk.1.ffn.weight", (2, 4), "BF16", bytes(16)),
            ]
        )
        hit0 = SafetensorsBinaryScanner.locate(buf, "blk.0.attn_q.weight")
        hit1 = SafetensorsBinaryScanner.locate(buf, "blk.1.ffn.weight")
        miss = SafetensorsBinaryScanner.locate(buf, "blk.9.missing.weight")
        require(
            hit0["found"] and hit0["shape"] == (4, 8) and (hit0["abs_off1"] - hit0["abs_off0"] == 64)
            and hit1["found"] and hit1["abs_off0"] == hit0["abs_off1"]
            and not miss["found"],
            "Safetensors tw_walk scanner locator failed",
        )
        trunc_err = False
        try:
            SafetensorsBinaryScanner.locate(b"\xff\x00\x00\x00\x00\x00\x00\x00abc", "x")
        except PRCTInputError:
            trunc_err = True
        require(trunc_err, "Safetensors truncated buffer failing twin not rejected")

    run_suite("77_llms_mersenne_tess_zeromul_and_safetensors_tw_walk", s77)

    def s78() -> None:
        # EpochInverse [8,4,4] lossless byte journal
        ep = EpochInverse844()
        coords = [ep.feed(b) for b in b"RELATIONAL"]
        require(EpochInverse844.invert(coords) == b"RELATIONAL", "EpochInverse844 roundtrip failed")
        # The first sixteen inputs reach just two codewords. On the whole
        # byte alphabet each codeword must meet every syndrome exactly once.
        joint = {(EpochInverse844.codeword8(b), EpochInverse844.syndrome8(b)) for b in range(256)}
        require(joint == set(product(CODEWORDS8, range(16)))
                and all(EpochInverse844.is_codeword8(c) for c in CODEWORDS8),
                "Incomplete RM(1,3) codeword and syndrome assignments")

        # 4-polarity substrate witness + dark flip (0x7F -> 0x7E) + d=3 FRACTURE loop guard
        wit = SubstrateWitness4Polarity()
        st = wit.step_bytes(b"ABC")
        require(st["pol"]["FOR"] != st["pol"]["AFT"], "4-polarity FOR/AFT must be non-commutative")
        require(SubstrateWitness4Polarity.dark_flip(0x7F) == 0x7E, "Dark flip must toggle parity LSB (0x7F -> 0x7E), not bitwise complement")
        fg_on = SubstrateWitness4Polarity.fracture_decode_guard([1, 2, 1, 2, 1, 2], [5, 10, 2, 1], enable_fracture=True)
        fg_off = SubstrateWitness4Polarity.fracture_decode_guard([1, 2, 1, 2, 1, 2], [5, 10, 2, 1], enable_fracture=False)
        fg_free = SubstrateWitness4Polarity.fracture_decode_guard([0, 3, 4, 5, 2, 6], [5, 10, 2, 1])
        require(
            fg_on["trapped"] and fg_on["fractured"] and fg_on["chosen"] == 0
            and fg_off["trapped"] and (not fg_off["fractured"]) and fg_off["chosen"] == 1
            and (not fg_free["trapped"]) and (not fg_free["fractured"]) and fg_free["chosen"] == 1,
            "FRACTURE decode loop-escape guard check failed",
        )

        # EpochResonanceContext streaming bounded KV cache + exact barycentric conservation + replay
        erc = EpochResonanceContext(budget=8, weft_period=4)
        erc.step(101, Fraction(10))
        erc.step(102, Fraction(20))
        for k in range(12):
            erc.step(200 + k, Fraction(1, 2))
        rec = erc.step(102, Fraction(30))
        require(rec["reinstated_positions"] == (1,) or erc.needle_present(1), "EpochResonanceContext needle reinstatement failed")
        require(erc.replay_exact() and erc.evicted_mass > 0, "EpochResonanceContext [8,4,4] journal replay failed")
        require(BoundedContextEngine.audit_end_to_end()["all_exact"], "BoundedContextEngine end-to-end 4-face audit failed")

    run_suite("78_llms_epoch_resonance_stream_barycentric_cascade_and_fracture", s78)

    def s79() -> None:
        # VOID typing, AtLeast/AtMost bounds, CertifiedInterval brackets & failing twin
        require((VOID == 0) is False and (VOID == None) is False, "VOID typed out-of-domain absence check failed")
        require(AtLeast(Fraction(3)).bound == 3 and AtMost(Fraction(5)).bound == 5, "AtLeast/AtMost wrappers failed")
        sb = CertifiedCompletionEngine.sqrt_bracket(2, steps=16)
        pb = CertifiedCompletionEngine.pi_machin_bracket(terms=6)
        require(sb.lo * sb.lo <= 2 <= sb.hi * sb.hi, "sqrt(2) bracket failed")
        require(Fraction(31415, 10000) < pb.lo < pb.hi < Fraction(31417, 10000), "pi bracket failed")
        ci_twin = CertifiedCompletionEngine.verify_certified_interval_failing_twin()
        require(ci_twin["separates_sound_from_truncated"], "Certified interval failing-twin audit failed")

        # Smith Normal Form over Z & integral torsion failing twin
        snf_twin = verify_snf_torsion_failing_twin()
        require(snf_twin["passed"] and snf_twin["torsion_obstructed_twin"]["torsion_modulus"] == 2, "SNF torsion check failed")

        # Face XIV Kraft-McMillan, Exact DPI, and Simpson Paradox causal do-calculus
        k_ok = InformationAndCausationEngine.kraft_mcmillan_audit([1, 2, 3, 3])
        k_bad = InformationAndCausationEngine.kraft_mcmillan_audit([1, 1, 1])
        require(k_ok["satisfies_kraft"] and k_ok["slack"] == 0 and (not k_bad["satisfies_kraft"]), "Kraft-McMillan audit failed")
        dpi = InformationAndCausationEngine.exact_mutual_info_and_dpi(
            [[4, 1], [1, 4]],
            markov_channel=[[Fraction(3, 4), Fraction(1, 4)], [Fraction(1, 4), Fraction(3, 4)]],
            non_markov_xz=[[9, 0], [0, 9]],
        )
        require(dpi["dpi_chi2_holds"] and dpi["non_markov_violates_dpi"], "Exact MI DPI + failing twin check failed")

        # Simpson's Paradox reversal: obs says X=1 better (27/40 > 21/40), do-calculus says X=0 better (13/20 > 11/20)
        simpson = {
            (0, 1, 1): 24, (0, 1, 0): 6,
            (0, 0, 1): 9,  (0, 0, 0): 1,
            (1, 1, 1): 3,  (1, 1, 0): 7,
            (1, 0, 1): 12, (1, 0, 0): 18,
        }
        do1 = InformationAndCausationEngine.structural_causal_do_intervention(simpson, 1, 1)
        do0 = InformationAndCausationEngine.structural_causal_do_intervention(simpson, 0, 1)
        require(
            do1["obs_P_y_given_x"] == Fraction(27, 40)
            and do0["obs_P_y_given_x"] == Fraction(21, 40)
            and do1["do_P_y_given_do_x"] == Fraction(11, 20)
            and do0["do_P_y_given_do_x"] == Fraction(13, 20)
            and do1["confounding_gap"] == Fraction(-1, 8),
            "Simpson Paradox causal do-calculus reversal check failed",
        )

        # Scope-Enlargement Guard (K -> K')
        small = [{"k": 1, "y": 10}, {"k": 2, "y": 20}]
        big = [{"k": 1, "y": 10}, {"k": 2, "y": 20}, {"k": 1, "y": 99}]
        sea = scope_enlargement_audit(small, big, "k", "y")
        require(
            sea["defect_small"] == 0 and sea["defect_enlarged"] == 1
            and sea["enlargement_breaks_determination"] and sea["overflow_alias_count"] == 1,
            "Scope enlargement K->K' overflow detection failed",
        )

    run_suite("79_axioms_snf_torsion_causal_do_kraft_dpi_and_scope_enlargement", s79)

    def s80() -> None:
        # ClosureEngine multi-round chain (BF16 -> Wind13 row pack; Scope enlargement -> table unfold)
        c1 = ClosureEngine.close({"b16_words": [0x3F80, 0x3FC0, 0x4000, 0x4040]})
        require(
            c1["rounds"] == 2
            and c1["converged"]
            and [t["modality"] for t in c1["trace"]] == ["bf16_ordered_lattice", "bf16_wind13_row"]
            and all(t["packet"]["double_entry_verified"] for t in c1["trace"]),
            "ClosureEngine.close BF16 -> Wind13 chain failed",
        )
        c2 = ClosureEngine.close({
            "scope_enlargement": {
                "rows_small": [{"k": 1, "y": 10}, {"k": 2, "y": 20}],
                "rows_enlarged": [{"k": 1, "y": 10}, {"k": 2, "y": 20}, {"k": 1, "y": 99}],
                "key_roles": "k",
                "target_role": "y",
            }
        })
        require(
            c2["rounds"] == 2
            and c2["trace"][0]["modality"] == "scope_enlargement"
            and all(t["packet"]["double_entry_verified"] for t in c2["trace"]),
            "ClosureEngine.close scope_enlargement chain failed",
        )

        # Unified analyze() across all AXIOMS and Hardware/Silicon modalities
        eb_demo, ep_demo = BF16SecdedInplace.encode_pair(
            [(0x3F80 + i * 0x10) & 0xFFFF for i in range(16)],
            [(0x4000 + i * 0x10) & 0xFFFF for i in range(16)],
        )
        sf_demo = SafetensorsBinaryScanner.build_synthetic_safetensors([("w.0", (2, 2), "BF16", bytes(8))])
        simpson_demo = {
            (0, 1, 1): 24, (0, 1, 0): 6, (0, 0, 1): 9, (0, 0, 0): 1,
            (1, 1, 1): 3, (1, 1, 0): 7, (1, 0, 1): 12, (1, 0, 0): 18,
        }
        payloads = [
            {"wind13_row": [0x3F80, 0x3FC0, 0x4000]},
            {"bf16_secded": {"block16": eb_demo, "partner16": ep_demo}},
            {"jewel_gemv": {"w_rows_u16": [[0x3F80, 0x4000], [0x3F00, 0x3F80]], "x_vals": [1, 2]}},
            {"safetensors_scan": {"bytes": sf_demo, "tensor_name": "w.0"}},
            {"diophantine_z": {"A": [[2, 4], [0, 6]], "b": [1, 6]}},
            {"smith_normal_form_z": [[2, 4], [0, 6]]},
            {"causal_do": {"joint_zxy": simpson_demo, "intervene_x": 1, "target_y": 1}},
            {"kraft_budget": {"code_lengths": [1, 2, 3, 3], "alphabet_D": 2}},
            {"info_dpi": {"joint_counts": [[4, 1], [1, 4]], "markov_channel": [[Fraction(3, 4), Fraction(1, 4)], [Fraction(1, 4), Fraction(3, 4)]]}},
            {"certified_interval": {"partial_sum": Fraction(5, 4), "remainder_bound": Fraction(1, 8), "threshold": 1}},
        ]
        for pl in payloads:
            res = analyze(pl)
            require(res["packet"]["double_entry_verified"], f"analyze() double-entry failed for {list(pl.keys())}")

        sc = showcase()
        require(sc["all_exact"] and len(sc["unified_analyze_samples"]) >= 12, "showcase() failed 12-modality unification check")

    run_suite("80_the_one_unified_closure_engine_chains_and_all_modalities", s80)

    def s81() -> None:
        s_tor = wb_solve("2x + 4y = 1; 6y = 6")
        require(
            s_tor["answer"]["solvable_over_Q"] is True
            and s_tor["answer"]["solvable_over_Z"] is False
            and s_tor["answer"]["rational_solution"] == {"x": Fraction(-3, 2), "y": Fraction(1)}
            and s_tor["answer"]["torsion_modulus"] == 2
            and s_tor["double_entry_verified"],
            "Workbench linear solver Q vs Z torsion split failed",
        )
        s_ok = wb_solve("2x + 4y = 6\n6y = 12")
        require(
            s_ok["answer"]["solvable_over_Z"] is True
            and s_ok["answer"]["integer_solution"] == {"x": -1, "y": 2},
            "Workbench integral linear solve failed",
        )
        s_bad = wb_solve("x + y = 1; x + y = 2")
        require(
            s_bad["answer"]["solvable_over_Q"] is False
            and s_bad["answer"]["solvable_over_Z"] is False
            and s_bad["answer"]["inconsistency_certificate"] is not None,
            "Workbench rank-inconsistent failing twin failed",
        )
        s_mob = wb_solve("(3*x + 2)/(2*x - 5) = 25/4")
        require(s_mob["answer"]["solution"] == Fraction(7, 2), "Workbench Mobius fallback failed")

    run_suite("81_workbench_linear_equation_parser_and_torsion_trap", s81)

    def s82() -> None:
        rows = (
            [{"z": 0, "x": 1, "y": 1}] * 24 + [{"z": 0, "x": 1, "y": 0}] * 6
            + [{"z": 0, "x": 0, "y": 1}] * 9 + [{"z": 0, "x": 0, "y": 0}] * 1
            + [{"z": 1, "x": 1, "y": 1}] * 3 + [{"z": 1, "x": 1, "y": 0}] * 7
            + [{"z": 1, "x": 0, "y": 1}] * 12 + [{"z": 1, "x": 0, "y": 0}] * 18
        )
        ce = causal_effect(rows, "x", "y")
        require(
            ce["answer"]["simpson_reversal"] is True
            and ce["answer"]["confounder_used"] == "z"
            and ce["details"]["best"]["obs_diff"] == Fraction(3, 20)
            and ce["details"]["best"]["do_diff"] == Fraction(-1, 10)
            and ce["double_entry_verified"],
            "Workbench causal_effect auto Simpson confounder scan failed",
        )
        tab = wb_inspect(rows, target_col="y")
        require(tab["double_entry_verified"] and len(tab["answer"]["simpson_reversals"]) == 1, "Workbench inspect table failed")

        small = [{"k": 1, "y": 10}, {"k": 2, "y": 20}]
        big_bad = small + [{"k": 1, "y": 99}]
        big_ok = small + [{"k": 3, "y": 30}]
        c_bad = compare(small, big_bad)
        c_ok = compare(small, big_ok)
        require(
            (not c_bad["answer"]["rule_preserved"]) and len(c_bad["answer"]["conflicting_new_rows"]) == 1
            and c_ok["answer"]["rule_preserved"],
            "Workbench compare table scope-enlargement + clean twin failed",
        )

    run_suite("82_workbench_csv_causal_do_auto_scan_and_scope_compare", s82)

    def s83() -> None:
        import tempfile

        pw = protect_weights([0.99609375, 1.0, 1.125, -1.0] * 8)
        require(
            pw["answer"]["raw_bf16_bytes"] == 64
            and pw["answer"]["wind13_packed_bytes"] == 53
            and pw["answer"]["wind13_bit_exact"]
            and pw["answer"]["secded_single_bit_self_heal"] == "REPAIRED"
            and pw["double_entry_verified"],
            "Workbench protect_weights failed",
        )
        blk = list(pw["details"]["secded_block16"])
        prt = list(pw["details"]["secded_partner16"])
        require(heal_weights(blk, prt)["answer"]["status"] == "CLEAN", "heal_weights CLEAN check failed")
        blk[3] ^= 0x0040
        require(heal_weights(blk, prt)["answer"]["status"] == "REPAIRED", "heal_weights REPAIRED check failed")
        prt_bad = list(prt); prt_bad[0] ^= 0x1
        require(heal_weights(pw["details"]["secded_block16"], prt_bad)["answer"]["status"] == "PARITY_CORRUPT", "heal_weights CRC failing twin failed")

        with tempfile.TemporaryDirectory() as tmp:
            sf_p = Path(tmp) / "m.safetensors"
            sf_p.write_bytes(SafetensorsBinaryScanner.build_synthetic_safetensors([("w0", (2, 2), "BF16", bytes(8))]))
            st = scan_safetensors(sf_p)
            st_hit = scan_safetensors(sf_p, tensor_name="w0")
            sf_rep = wb_inspect(sf_p)
            require(
                st["tensor_count"] == 1 and st["tw_walk_verified"]
                and st_hit["found"] and st_hit["shape"] == (2, 2)
                and sf_rep["kind"] == "safetensors_file",
                "Workbench .safetensors disk scan failed",
            )

        g_rep = wb_inspect([(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)])
        require(
            g_rep["answer"]["fault_edges"] is None
            and g_rep["answer"]["zero_smear_potential"] is None
            and [(h["fault_values"], h["zero_smear_potential"]) for h in g_rep["answer"]["minimum_repairs"]]
            == [({1: -5}, (0, 3, 7, 15)), ({3: 5}, (0, 3, 7, 10))],
            "Workbench must retain both minimum repairs",
        )
        gb_rep = wb_inspect([(0, 1, 11), (1, 2, -9), (0, 2, 2)], bounds=[1, 1, 2])
        require(len(gb_rep["answer"]["bound_violations"]) == 2, "Workbench graph edge-bound twin failed")

        iv_trap = check_interval("1001/1000", "1/100", 1)
        iv_ok = check_interval("5/4", "1/8", 1)
        require(iv_trap["answer"]["truncation_misleads"] and (not iv_ok["answer"]["truncation_misleads"]) and iv_ok["answer"]["status"] == "POSITIVE", "Workbench check_interval twin failed")

    run_suite("83_workbench_weights_safetensors_graph_and_interval_traps", s83)

    def s84() -> None:
        import tempfile

        c_diff = compare(b"ABCDEFGH_TEST", b"ABCxEFGH_TEyT")
        c_same = compare(b"IDENTICAL", b"IDENTICAL")
        require(
            c_diff["answer"]["differing_offsets"] == [3, 11]
            and c_same["answer"]["identical"] is True
            and c_diff["double_entry_verified"],
            "Workbench binary diff compare failed",
        )
        sp = showcase_plain_summary()
        require(sp["all_exact"] and len(sp["headline_examples"]) == 7, "showcase_plain_summary failed")

        rows = [{"k": 1, "y": 10}, {"k": 2, "y": 20}]
        with tempfile.TemporaryDirectory() as tmp:
            hp = Path(tmp) / "rep.html"
            out_h = generate_report(out_path=hp, source=rows)
            txt = hp.read_text(encoding="utf-8")
            require(hp.is_file() and out_h["byte_length"] > 5000 and "Truncation Trap Lab" in txt and "Live Target Inspection" in txt, "Workbench HTML report generation failed")

    run_suite("84_workbench_binary_diff_html_report_and_plain_showcase", s84)

    def s85() -> None:
        import tempfile

        wide_u16 = [0x3F80, 0x4F80, 0x3FC0, 0x4FC0]
        pw_w = protect_weights(wide_u16, u16_words=True)
        require(
            pw_w["answer"]["wind13_tiers"] == 2
            and pw_w["answer"]["wind13_bit_exact"]
            and pw_w["double_entry_verified"],
            "protect_weights wide-span Wind13 tiered split failed",
        )

        # Large >8192B buffer Mersenne tamper + streaming disk diff
        big_a = bytearray(b"PRCT_BLOCK_DATA_" * 640)  # 10,240 bytes
        big_b = bytearray(big_a)
        big_b[123] ^= 0x55
        big_b[9500] ^= 0x1A
        loc_big = MersenneTessLocalizer.localize_tamper(bytes(big_a), bytes(big_b))
        require(loc_big["tamper_indices"] == (123, 9500) and loc_big["compose_homomorphism_exact"], "Large buffer Mersenne tamper failed")

        # Streaming multi-tensor .safetensors BF16 weight audit + .safetensors compare
        w1 = [0x3F80, 0x3F80, 0x3FC0, 0x4000] * 4  # 16 BF16 weights -> 32 bytes
        w1_bytes = b"".join(x.to_bytes(2, "little") for x in w1)
        w1_cor = bytearray(w1_bytes); w1_cor[7] ^= 0x40
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            sf1 = td / "a.safetensors"
            sf2 = td / "b.safetensors"
            sf1.write_bytes(SafetensorsBinaryScanner.build_synthetic_safetensors([
                ("proj.weight", (2, 8), "BF16", w1_bytes),
                ("q4.weight", (2, 2), "U32", bytes(16)),
            ]))
            sf2.write_bytes(SafetensorsBinaryScanner.build_synthetic_safetensors([
                ("proj.weight", (2, 8), "BF16", bytes(w1_cor)),
                ("q4.weight", (2, 2), "U32", bytes(16)),
            ]))
            aud_bf = audit_safetensors_weights(sf1)
            aud_u32 = audit_safetensors_weights(sf1, tensor_name="q4.weight")
            cmp_sf = compare(sf1, sf2)
            cmp_same = compare(sf1, sf1)
            fdiff = MersenneTessLocalizer.localize_file_diffs(sf1, sf2)
            require(
                aud_bf["kind"] == "safetensors_bf16_audit"
                and aud_bf["answer"]["wind13_bit_exact"]
                and aud_bf["answer"]["secded_single_bit_heal"] == "REPAIRED"
                and aud_u32["kind"] == "safetensors_tensor_audit"
                and cmp_sf["kind"] == "safetensors_compare"
                and cmp_sf["answer"]["mutated_tensors"][0]["tensor"] == "proj.weight"
                and cmp_sf["answer"]["mutated_tensors"][0]["first_rel_byte_offset"] == 7
                and cmp_same["answer"]["unchanged_tensors"] == 2
                and len(fdiff["tamper_indices"]) == 1,
                "Streaming .safetensors BF16 audit / diff / localize_file_diffs failed",
            )

    run_suite("85_streaming_safetensors_tiered_wind13_and_file_diff", s85)

    def s86() -> None:
        # String-labeled graphs + edge dicts with bounds
        g_lbl = wb_inspect([("NYC", "BOS", 3), ("BOS", "DC", 7), ("NYC", "DC", 15)])
        require(
            g_lbl["kind"] == "graph_network"
            and g_lbl["answer"]["fault_edge_labels"] is None
            and [h["fault_edge_labels"] for h in g_lbl["answer"]["minimum_repairs"]]
            == [["NYC->BOS"], ["BOS->DC"], ["NYC->DC"]]
            and g_lbl["answer"]["minimum_repairs"][0]["zero_smear_potential"] == {"NYC": 0, "BOS": 8, "DC": 15},
            "Workbench labeled graph inspection failed",
        )
        g_dict = wb_inspect([
            {"from": "n0", "to": "n1", "weight": 11, "bound": 1},
            {"from": "n1", "to": "n2", "weight": -9, "bound": 1},
            {"from": "n0", "to": "n2", "weight": 2, "bound": 2},
        ])
        require(
            len(g_dict["answer"]["bound_violations"]) == 2
            and g_dict["packet"]["persistence"] == Persistence.INCOMPATIBLE
            and not g_dict["packet"]["recomposed_exact"],
            "Workbench edge dict with bounds failed",
        )

        # Columnar JSON dict + JSON dict config diff (respecting 1 != True)
        col_tbl = wb_inspect({"k": [1, 2, 3], "y": [10, 20, 30]})
        cfg_cmp = compare({"lr": 1, "dim": 512, "old": 9}, {"lr": True, "dim": 512, "eps": 2})
        require(
            col_tbl["kind"] == "tabular_dataset" and col_tbl["double_entry_verified"]
            and cfg_cmp["kind"] == "config_dict_compare"
            and cfg_cmp["double_entry_verified"]
            and "lr" in cfg_cmp["answer"]["changed"]
            and "eps" in cfg_cmp["answer"]["added"]
            and "old" in cfg_cmp["answer"]["removed"],
            "Columnar JSON inspect or config dict compare failed",
        )

        # Integer sequence timing vs float BF16 weights routing
        t_drift = wb_inspect([0, 10, 20, 31, 40])
        t_clean = wb_inspect([0, 10, 20, 30])
        w_flt = wb_inspect([0.5, 1.0, 1.5, 2.0])
        require(
            t_drift["kind"] == "timing_sequence" and t_drift["answer"]["nominal_step_period"] == 10
            and t_clean["kind"] == "timing_sequence" and t_clean["packet"]["persistence"] == Persistence.CLOSED
            and w_flt["kind"] == "weights_protection",
            "Integer timing sequence vs float weights inspect dispatch failed",
        )

    run_suite("86_workbench_labeled_graphs_config_diffs_and_timing_streams", s86)

    def s87() -> None:
        # 1. Full 16-word BF16 3-round chain: lattice -> wind13 -> secded
        c16 = ClosureEngine.close({"b16_words": [0x3F80 + i * 0x10 for i in range(16)]})
        require(
            c16["rounds"] == 3
            and [t["modality"] for t in c16["trace"]] == ["bf16_ordered_lattice", "bf16_wind13_row", "bf16_secded_inplace"]
            and all(t["packet"]["double_entry_verified"] for t in c16["trace"]),
            "ClosureEngine 3-round 16-word BF16->Wind13->SECDED chain failed",
        )
        # 2. Wide-span >31 splits cleanly via partition_exponent_tiers
        cw_t = ClosureEngine.close({"b16_words": [0x3F80, 0x4F80, 0x3FC0, 0x4FC0]})
        require(
            cw_t["rounds"] == 2
            and [t["modality"] for t in cw_t["trace"]] == ["bf16_ordered_lattice", "bf16_wind13_tiered_split"]
            and cw_t["trace"][-1]["details"]["tier_count"] == 2,
            "ClosureEngine wide-span tiered Wind13 chain failed",
        )
        # 3. Both alternatives close the cycles. Neither is uniquely justified.
        cg = ClosureEngine.close([(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)])
        require(
            cg["rounds"] == 2
            and [t["modality"] for t in cg["trace"]] == ["graph_holonomy", "cographic_fault_repair"]
            and cg["trace"][-1]["persistence"] == Persistence.DISPLACEABLE
            and not cg["converged"] and cg["trace"][-1]["details"]["repaired_edges"] is None
            and all(t["packet"]["double_entry_verified"] for t in cg["trace"]),
            "ClosureEngine graph_holonomy -> cographic_fault_repair failed",
        )
        # 4. Diophantine torsion chains into SNF matrix witness
        csnf = ClosureEngine.close({"diophantine_z": {"A": [[2, 4], [0, 6]], "b": [1, 6]}})
        require(
            csnf["rounds"] == 2
            and [t["modality"] for t in csnf["trace"]] == ["diophantine_z", "smith_normal_form_z"],
            "ClosureEngine diophantine_z -> smith_normal_form_z chain failed",
        )

    run_suite("87_composable_closure_engine_chains_and_cographic_repair", s87)

    def s88() -> None:
        # Pairwise XOR confounder reversal invisible to every single-column marginal scan
        xor_rows = (
            [{"z1": 0, "z2": 0, "x": 1, "y": 1}] * 24 + [{"z1": 0, "z2": 0, "x": 1, "y": 0}] * 6
            + [{"z1": 0, "z2": 0, "x": 0, "y": 1}] * 9 + [{"z1": 0, "z2": 0, "x": 0, "y": 0}] * 1
            + [{"z1": 1, "z2": 1, "x": 1, "y": 1}] * 24 + [{"z1": 1, "z2": 1, "x": 1, "y": 0}] * 6
            + [{"z1": 1, "z2": 1, "x": 0, "y": 1}] * 9 + [{"z1": 1, "z2": 1, "x": 0, "y": 0}] * 1
            + [{"z1": 0, "z2": 1, "x": 1, "y": 1}] * 3 + [{"z1": 0, "z2": 1, "x": 1, "y": 0}] * 7
            + [{"z1": 0, "z2": 1, "x": 0, "y": 1}] * 12 + [{"z1": 0, "z2": 1, "x": 0, "y": 0}] * 18
            + [{"z1": 1, "z2": 0, "x": 1, "y": 1}] * 3 + [{"z1": 1, "z2": 0, "x": 1, "y": 0}] * 7
            + [{"z1": 1, "z2": 0, "x": 0, "y": 1}] * 12 + [{"z1": 1, "z2": 0, "x": 0, "y": 0}] * 18
        )
        ce_pair = causal_effect(xor_rows, "x", "y")
        require(
            ce_pair["answer"]["simpson_reversal"] is True
            and ce_pair["answer"]["confounder_used"] == "z1, z2"
            and ce_pair["details"]["best"]["obs_diff"] == Fraction(3, 20)
            and ce_pair["details"]["best"]["do_diff"] == Fraction(-1, 10),
            "Pairwise XOR confounder causal reversal detection failed",
        )
        html_out = generate_report(source="2x + 4y = 1; 6y = 6")
        html_txt = html_out["html"] or ""
        require(
            html_out["byte_length"] > 10000
            and "updateWeights" in html_txt
            and "updateGraph" in html_txt
            and "updateTessellation" in html_txt
            and "updateAntiMirror" in html_txt
            and "loadTrapsPreset" in html_txt
            and "GF16_CUBE" in html_txt
            and "Lean 4 from source · verify --lean" in html_txt,
            "Interactive HTML5 BF16/Graph workbench markers missing",
        )

    run_suite("88_pairwise_causal_interactive_html_labs_and_presets", s88)

    def s89() -> None:
        # 89. Unified ClosureEngine declarative transition_table & all Face I-IV chains
        tbl = ClosureEngine.transition_table()
        expected_cuts = {
            "wind13_row_pack", "split_row_exponent_tiers", "bf16_secded_arm",
            "minimal_forbidden_nkots", "decode_cographic_faults", "inspect_torsion_snf",
            "cleave_to_interval_audit", "anti_topography_gate",
            "base_shear_to_anti_topography", "mersenne_stream_hash",
        }
        require(
            len(tbl) == 10 and {r["cut_name"] for r in tbl} == expected_cuts,
            "ClosureEngine.transition_table missing declared edges",
        )
        rows_vj = [{"a": 0, "b": 0, "c": 0}, {"a": 1, "b": 0, "c": 1}, {"a": 0, "b": 1, "c": 0}]
        cl_vj = ClosureEngine.close({"view_join_repair": {"rows": rows_vj, "views": {"AB": ["a", "b"], "BC": ["b", "c"]}}})
        require(
            [s["modality"] for s in cl_vj["trace"]] == ["view_join_repair", "relational_table"]
            and cl_vj["trace"][0]["details"]["spurious_count"] == 2
            and cl_vj["trace"][0]["details"]["remaining_spurious_count"] == 0,
            "view_join_repair -> relational_table chain failed",
        )
        cl_ph = ClosureEngine.close({"polarized_horn_closure": [c & 0x7F for c in CODEWORDS8]})
        require(
            [s["modality"] for s in cl_ph["trace"]] == ["polarized_horn_closure", "anti_topography_gate"]
            and cl_ph["trace"][0]["details"]["positive_horn_hallucination_count"] == 28
            and cl_ph["trace"][1]["details"]["verdict"] == "DISSUADE_ADDED_TOPOGRAPHY",
            "polarized_horn_closure -> anti_topography_gate chain failed",
        )
        cl_lc = ClosureEngine.close({"lossy_cleave": {"values": ["1/3", "1/3"], "mode": "quantize", "step": "1/2", "threshold": "1"}})
        require(
            [s["modality"] for s in cl_lc["trace"]] == ["lossy_cleave", "certified_interval"]
            and cl_lc["trace"][0]["details"]["zero_loss_exact"] is True,
            "lossy_cleave -> certified_interval chain failed",
        )
        cl_id = ClosureEngine.close({"flat_view_stretch": [[1, 0], [0, 1]]})
        cl_rot = ClosureEngine.close({"flat_view_stretch": [[Fraction(3, 5), Fraction(-4, 5)], [Fraction(4, 5), Fraction(3, 5)]]})
        require(
            [s["modality"] for s in cl_id["trace"]] == ["flat_view_stretch", "anti_topography_gate"]
            and cl_id["trace"][1]["details"]["verdict"] == "DISSUADE_ADDED_TOPOGRAPHY"
            and cl_rot["trace"][1]["details"]["verdict"] == "MINIMAL_SURVIVING_RESIDUAL_ONLY",
            "flat_view_stretch -> anti_topography_gate separation failed",
        )
        cl_ng = ClosureEngine.close({"neighbor_gap_roots": [0, 1, 3, 6]})
        require(
            [s["modality"] for s in cl_ng["trace"]] == ["neighbor_gap_equipoise", "anti_topography_gate"]
            and cl_ng["trace"][0]["packet"]["recomposed_exact"] is True,
            "neighbor_gap_equipoise -> anti_topography_gate chain failed",
        )
        cl_bs = ClosureEngine.close({
            "base_shear_unblind": {
                "m": 3, "b": 2, "h_shear": 1, "t_block": 0,
                "y_obs": [0, 2, 1], "y_sheared": [2, 7, 3],
            }
        })
        cl_bs_bad = analyze({
            "base_shear_unblind": {
                "m": 3, "b": 2, "h_shear": 1, "t_block": 0,
                "y_obs": [0, 2, 2], "y_sheared": [2, 7, 3],
            }
        })
        require(
            [s["modality"] for s in cl_bs["trace"]] == ["base_shear_unblind", "anti_topography_gate"]
            and cl_bs["trace"][0]["details"]["recovered_counts"] == (Fraction(1), Fraction(2), Fraction(0))
            and cl_bs["trace"][1]["details"]["verdict"] == "DISSUADE_ADDED_TOPOGRAPHY"
            and cl_bs_bad["details"]["common_mode_corruption_detected"] is True,
            "base_shear_unblind chain + common-mode twin failed",
        )
        an_na = analyze({"nonabelian_holonomy": {"num_vertices": 3, "edges": [(0, 1, [[0, 1], [-1, 0]]), (1, 2, [[1, 0], [0, 1]]), (0, 2, [[1, 0], [0, 1]])]}})
        th_pts = [(Fraction(x), Fraction(x + 1, x - 3)) for x in (0, 1, 2, 4, 5)]
        an_th = analyze({"spectral_bridge": {"points": th_pts}})
        an_jc = analyze({"spectral_bridge": True})
        an_df = analyze({"delayed_feedback": {}})
        an_vq = analyze({"visual_spatial_qec": {}})
        an_sc = analyze({"schur_split": {"e": [1, 2], "C": [[4, 1], [1, 3]], "P": [[1, 1]]}})
        cw_g = golay24_encode(0xA5A)
        an_g1 = analyze({"golay24_encode": 0xA5A})
        an_g2 = analyze({"golay24_decode": cw_g ^ (1 << 5)})
        an_c72 = analyze({"crt72_product": {"x": 23, "y": 27}})
        an_bp = analyze({"bilinear_probe": True})
        require(
            an_na["packet"]["recomposed_exact"] is True
            and an_th["modality"] == "spectral_thiele_poles" and an_th["packet"]["recomposed_exact"] is True
            and an_jc["modality"] == "spectral_jacobi_flux" and an_jc["packet"]["recomposed_exact"] is True
            and an_df["details"]["zero_overshoot_sign_flips"] is True
            and an_vq["details"]["all_points_recovered_exact"] is True
            and an_sc["packet"]["UN_residual"] == 0 and an_sc["details"]["schur_exact"] is True
            and an_g1["details"]["word24"] == cw_g and an_g2["details"]["msg12"] == 0xA5A
            and an_c72["packet"]["recomposed_exact"] is True
            and an_bp["details"]["form_count"] > 0,
            "Face II-IV unified handler dispatch failed",
        )

    run_suite("89_unified_closure_relation_table_and_4face_chains", s89)

    def s90() -> None:
        # 90. Everyday workbench auto-detection across Faces I-IV & directory-tree compare
        rows_vj = [{"a": 0, "b": 0, "c": 0}, {"a": 1, "b": 0, "c": 1}, {"a": 0, "b": 1, "c": 0}]
        r_views = wb_inspect(rows_vj, views={"AB": ["a", "b"], "BC": ["b", "c"]}, close=True)
        r_j = wb_inspect({"J": [[1, 0], [0, 1]]}, close=True)
        r_roots = wb_inspect({"roots": [0, 1, 3, 6]}, close=True)
        r_curve = wb_inspect([(0, Fraction(-1, 3)), (1, -1), (2, -3), (4, 5), (5, Fraction(6, 2))])
        r_na = wb_inspect([("A", "B", [[0, 1], [-1, 0]]), ("B", "C", [[1, 0], [0, 1]]), ("A", "C", [[1, 0], [0, 1]])])
        r_sc = wb_inspect({"e": [1, 2], "C": [[4, 1], [1, 3]], "P": [[1, 1]]})
        r_lc = wb_inspect({"lossy_cleave": {"values": ["1/3", "1/3"], "mode": "quantize", "step": "1/2", "threshold": "1"}}, close=True)
        require(
            r_views["kind"] == "relational_table"
            and r_j["kind"] == "anti_topography_gate" and r_j["answer"]["chain_modalities"] == ["flat_view_stretch", "anti_topography_gate"]
            and r_roots["kind"] == "anti_topography_gate"
            and r_curve["kind"] == "spectral_thiele_poles"
            and r_na["kind"] == "nonabelian_graph_holonomy"
            and r_sc["kind"] == "schur_split"
            and r_lc["answer"]["chain_modalities"] == ["lossy_cleave", "certified_interval"],
            "Workbench natural Face I-IV auto-dispatch failed",
        )
        with tempfile.TemporaryDirectory() as td:
            d1 = Path(td) / "left_tree"
            d2 = Path(td) / "right_tree"
            (d1 / "sub").mkdir(parents=True)
            (d2 / "sub").mkdir(parents=True)
            (d1 / "same.bin").write_bytes(b"\x01\x02\x03\x04")
            (d2 / "same.bin").write_bytes(b"\x01\x02\x03\x04")
            (d1 / "sub" / "drift.bin").write_bytes(b"ABCD")
            (d2 / "sub" / "drift.bin").write_bytes(b"ABXD")
            (d1 / "only_left.txt").write_text("L", encoding="utf-8")
            (d2 / "only_right.txt").write_text("R", encoding="utf-8")
            cmp_dir = compare(d1, d2)
            ans = cmp_dir["answer"]
            require(
                cmp_dir["kind"] == "directory_compare"
                and ans["exact_matches"] == 1
                and len(ans["drifted_files"]) == 1
                and ans["drifted_files"][0]["file"] == "sub/drift.bin"
                and ans["removed_files"] == ["only_left.txt"]
                and ans["added_files"] == ["only_right.txt"]
                and ans["total_files_union"] == 4,
                "Directory tree compare failed",
            )

    run_suite("90_workbench_universal_faces_and_directory_compare", s90)

    def s91() -> None:
        # 91. Bounded-memory multi-chunk binary & delimited table streaming + tamper twin
        raw = bytes(((i * 73 + 19) & 0xFF) for i in range(140_000))
        with tempfile.TemporaryDirectory() as td:
            bf = Path(td) / "stream_blob.bin"
            bf.write_bytes(raw)
            sz, h_file = MersenneTessLocalizer.hash_file(bf)
            h_mem = MersenneTessLocalizer.hash_bytes(raw)
            ep = EpochInverse844.stream_file_audit(bf, chunk_bytes=65536)
            rb = wb_inspect(bf)
            rb_mem = wb_inspect(raw[:128])
            require(
                sz == len(raw) and h_file == h_mem
                and ep["chunks_streamed"] == 3 and ep["exact_roundtrip"] is True and ep["o1_random_access_exact"] is True
                and rb["kind"] == "binary_file" and rb["answer"]["epoch_inverse_1x"] is True
                and rb_mem["kind"] == "binary_stream" and rb_mem["answer"]["epoch_inverse_1x"] is True,
                "Bounded-memory multi-chunk binary streaming check failed",
            )
            tampered = bytearray(raw)
            tampered[-1] ^= 0x01
            bf.write_bytes(bytes(tampered))
            _, h_bad = MersenneTessLocalizer.hash_file(bf)
            require(h_bad != h_file, "Mersenne-61 tail-byte tamper failing twin did not differ")

            csv_good = Path(td) / "clean.csv"
            csv_bad = Path(td) / "conflict.csv"
            lines_g = ["k,x,y"] + [f"{i},{i % 5},{(i % 5) * 3}" for i in range(60)]
            csv_good.write_text("\n".join(lines_g) + "\n", encoding="utf-8")
            lines_b = lines_g + ["5,0,999"]
            csv_bad.write_text("\n".join(lines_b) + "\n", encoding="utf-8")
            st_g = stream_table_audit(csv_good, target_col="y")
            st_b = wb_inspect(csv_bad, target_col="y", stream=True)
            require(
                st_g["kind"] == "tabular_stream_audit" and st_g["answer"]["rows_streamed"] == 60
                and st_g["answer"]["zero_collision_single_keys"] == ["k", "x"]
                and st_b["answer"]["rows_streamed"] == 61 and st_b["answer"]["zero_collision_single_keys"] == []
                and st_b["answer"]["single_key_collisions"] == {"k": 1, "x": 1},
                "stream_table_audit clean vs collision separation failed",
            )
            # The new row shares k=5 with one earlier row and x=0 with twelve.
            # Both columns have one conflicting key, with different witnesses.
            require(
                st_b["answer"]["row_counts_by_key_column"] == {
                    "k": {"consistent": 59, "ambiguous": 2, "untracked": 0},
                    "x": {"consistent": 48, "ambiguous": 13, "untracked": 0},
                } and st_b["answer"]["packet_key_column"] == "k"
                and st_b["packet"]["AFT_lift"] == 2,
                "stream_table_audit lost occurrences inside a conflicting key",
            )

    run_suite("91_universal_streaming_binary_and_delimited_tables", s91)

    def s92() -> None:
        # 92. Interactive HTML5 trace explorer & live loopback stdlib HTTP UI server
        rep_ui = generate_report(source={"J": [[1, 0], [0, 1]]})
        html_ui = rep_ui["html"] or ""
        require(
            "PRCT_TRACE_INIT" in html_ui and "renderTrace" in html_ui
            and "toggleRelationTable" in html_ui and "runLiveApi" in html_ui
            and "updateShearCleave" in html_ui,
            "Interactive trace HTML markers missing",
        )
        srv = make_report_httpd(source="collatz", port=0)
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5) as resp:
                h_json = json.loads(resp.read().decode("utf-8"))
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as resp:
                idx_html = resp.read().decode("utf-8")
            req_ok = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/analyze",
                data=json.dumps({"input": {"J": [[1, 0], [0, 1]]}, "close": True}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req_ok, timeout=5) as resp:
                an_json = json.loads(resp.read().decode("utf-8"))
            got_404 = False
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/nonexistent_path", timeout=5):
                    pass
            except urllib.error.HTTPError as err:
                with err:
                    got_404 = (err.code == 404)
            require(
                h_json["status"] == "OK" and h_json["transition_edges"] == 10
                and h_json["lean_theorems"] == (77 if (Path(__file__).resolve().parents[1]/"lean"/"PRCTOne").is_dir() else None)
                and "PRCT_TRACE_INIT" in idx_html
                and an_json["kind"] == "anti_topography_gate"
                and len(an_json["trace_preview"]["steps"]) == 2
                and got_404,
                "Live loopback PRCT HTTP server endpoint verification failed",
            )
        finally:
            srv.shutdown()
            srv.server_close()

    run_suite("92_interactive_trace_html_and_stdlib_http_ui", s92)

    def s93() -> None:
        # 93. Adaptive domain terminology lens, cross-domain concept map & unified ClosureEngine/workbench parity
        import contextlib
        import io as _io
        from .cli import main as cli_main

        require(
            len(PRCT_DOMAIN_PROFILES) == 7 and len(PRCT_CONCEPT_MAP) == 23,
            "Expected 7 domain profiles and 23 aligned cross-domain concepts",
        )
        require(
            infer_domain("weights_protection") == "ml"
            and infer_domain("tabular_dataset") == "data"
            and infer_domain("timing_sequence") == "signal"
            and infer_domain("graph_network") == "systems"
            and infer_domain("integer_matrix") == "physics"
            and infer_domain("collatz_dissolve") == "prct"
            and infer_domain("scalar_equation") == "plain",
            "Automatic domain inference mismatch",
        )
        dm_all = map_domains()
        require(dm_all["concept_count"] == 23 and len(dm_all["domains"]) == 7, "Full cross-domain map mismatch")
        dm_un = map_domains("UN")
        dm_gate = map_domains("Anti-Topography Gate")
        dm_hol = map_domains("holonomy")
        dm_dir = map_domains("dirichlet")
        dm_miss = map_domains("no_such_concept_xyz")
        require(
            any(c["concept"] == "remainder_un" for c in dm_un["matched_concepts"])
            and any(c["concept"] == "anti_topography_gate" for c in dm_gate["matched_concepts"])
            and any(c["concept"] == "cographic_fault" for c in dm_hol["matched_concepts"])
            and bool(dm_dir["glossary_equivalents"])
            and dm_miss["matched_concepts"] == []
            and dm_miss["glossary_equivalents"] == {},
            "Filtered map_domains / glossary fallback / missing failing-twin check failed",
        )

        # Domain lens switching preserves exact answer & FOR/AFT/UN balance identically
        r_ml = protect_weights([0.99609375, 1.0, 1.125, -1.0] * 4)
        require(r_ml["domain"] == "ml", "protect_weights should auto-select ml domain")
        for dom_key in ("plain", "ml", "data", "signal", "systems", "physics", "prct"):
            r_dom = r_ml.in_domain(dom_key)
            require(
                r_dom["domain"] == dom_key
                and r_dom["answer"] == r_ml["answer"]
                and r_dom["packet"] == r_ml["packet"]
                and isinstance(r_dom["domain_view"]["balance_labeled"], str)
                and len(r_dom.summary()) > 20,
                f"in_domain({dom_key}) invariance check failed",
            )
        r_j_phys = wb_inspect({"J": [[1, 0], [0, 1]]}, close=True, domain="physics")
        r_j_prct = r_j_phys.in_domain("prct")
        require(
            r_j_phys["domain"] == "physics"
            and "DISSUADE_ADDED_TOPOGRAPHY" not in r_j_phys["headline"]
            and "DISSUADE_ADDED_TOPOGRAPHY" in r_j_prct["headline"]
            and bool(r_j_phys.cross_domain_map("Anti-Topography Gate")["matched_concepts"]),
            "Anti-Topography domain adaptation vs PRCT canonical label check failed",
        )
        got_bad_dom = False
        try:
            r_ml.in_domain("bogus_domain_xyz")
        except PRCTInputError:
            got_bad_dom = True
        require(got_bad_dom, "Invalid domain name failing twin did not raise PRCTInputError")

        sp_ml = showcase_plain_summary(domain="ml")
        sp_prct = showcase_plain_summary(domain="prct")
        require(
            sp_ml["all_exact"] and sp_prct["all_exact"]
            and sp_ml["domain"] == "ml" and sp_prct["domain"] == "prct",
            "showcase_plain_summary domain check failed",
        )

        # Unified ClosureEngine & workbench close() normalization fixes
        ce_j = ClosureEngine.close({"J": [[1, 0], [0, 1]]})
        ce_schur = ClosureEngine.close({"schur_split": {"e": [1, 2], "C": [[4, 1], [1, 3]], "P": [0]}})
        r_eq_close = wb_inspect("2x + 4y = 1; 6y = 6", close=True)
        r_col_close = wb_inspect("collatz", close=True)
        with tempfile.TemporaryDirectory() as td:
            raw_p = Path(td) / "arbitrary.raw"
            raw_p.write_bytes(b"\x10\x20\x30\x40\x50\x60\x70\x80")
            r_raw_close = wb_inspect(raw_p, close=True)
        require(
            [t["modality"] for t in ce_j["trace"]] == ["flat_view_stretch", "anti_topography_gate"]
            and ce_schur["trace"][0]["modality"] == "schur_split"
            and [t["modality"] for t in r_eq_close["details"]["trace"]] == ["diophantine_z", "smith_normal_form_z"]
            and len(r_col_close["details"]["trace"]) >= 1
            and [t["modality"] for t in r_raw_close["details"]["trace"]] == ["epoch_inverse_stream", "mersenne_stream_hash"],
            "Unified ClosureEngine natural normalization & close() path parity failed",
        )

        # CLI --map & --domain + fallback UX + table ID disclosure + HTTP /api/domains & /api/analyze
        buf_cli = _io.StringIO()
        buf_compact = _io.StringIO()
        buf_full = _io.StringIO()
        with contextlib.redirect_stdout(buf_cli):
            rc_map = cli_main(["report", "--map", "remainder_un"])
            rc_wt = cli_main(["weights", "1.0,1.5,-1.0,2.0", "--domain", "prct"])
        with contextlib.redirect_stdout(buf_compact):
            rc_compact = cli_main(["report", "--map"])
        with contextlib.redirect_stdout(buf_full):
            rc_full = cli_main(["report", "--map", "--full"])
        out_cli = buf_cli.getvalue()
        out_compact = buf_compact.getvalue()
        out_full = buf_full.getvalue()
        r_fb_txt = wb_inspect("hello world")
        r_fb_txt_p = wb_inspect("hello world", domain="prct")
        r_fb_dict = wb_inspect({"lr": 0.001, "epochs": 3})
        r_fb_dict_p = wb_inspect({"lr": 0.001, "epochs": 3}, domain="prct")
        mixed_rows = [
            {"id": 1, "dept": "eng", "salary": 100, "promoted": 1},
            {"id": 2, "dept": "eng", "salary": 120, "promoted": 0},
            {"id": 3, "dept": "sales", "salary": 90, "promoted": 1},
            {"id": 4, "dept": "sales", "salary": 110, "promoted": 0},
        ]
        r_tbl_id = wb_inspect(mixed_rows, target_col="promoted")
        require(
            rc_map == 0 and rc_compact == 0 and rc_full == 0 and rc_wt == 0
            and "Cross-Domain Concept Map" in out_cli
            and "FOR_view(" in out_cli
            and 15 <= len(out_compact.splitlines()) <= 30
            and len(out_full.splitlines()) > 100
            and r_fb_txt["title"] == "Raw Text Signature"
            and r_fb_dict["title"] == "Unrecognized JSON / Config Dictionary"
            and "odd-weight" in r_fb_txt_p["headline"]
            and "odd-weight" in r_fb_dict_p["headline"]
            and r_tbl_id["answer"]["excluded_unique_id_columns"] == ["id", "salary"]
            and "stream_table_audit()" in r_tbl_id["headline"],
            "CLI --map / --domain, fallback UX, or table ID disclosure check failed",
        )

        srv = make_report_httpd(source={"J": [[1, 0], [0, 1]]}, port=0, domain="data")
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/domains?concept=torsion", timeout=5) as resp:
                dm_http = json.loads(resp.read().decode("utf-8"))
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as resp_h:
                html_dom = resp_h.read().decode("utf-8")
            ans_pair = {}
            for dom_req in ("physics", "prct"):
                req_d = urllib.request.Request(
                    f"http://127.0.0.1:{port}/api/analyze",
                    data=json.dumps({"input": {"J": [[1, 0], [0, 1]]}, "close": True, "domain": dom_req}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req_d, timeout=5) as resp_a:
                    ans_pair[dom_req] = json.loads(resp_a.read().decode("utf-8"))
            require(
                any(c["concept"] == "torsion_obstruction" for c in dm_http["matched_concepts"])
                and "setDomain(" in html_dom and "toggleDomainMap(" in html_dom
                and ans_pair["physics"]["domain"] == "physics"
                and ans_pair["prct"]["domain"] == "prct"
                and ans_pair["physics"]["answer"] == ans_pair["prct"]["answer"]
                and ans_pair["physics"]["trace_preview"]["active_domain"] == "physics",
                "HTTP /api/domains or /api/analyze domain switching failed",
            )
        finally:
            srv.shutdown()
            srv.server_close()

    run_suite("93_adaptive_domain_terminology_and_cross_domain_map", s93)

    def s94() -> None:
        # 94. Unit-pure packets, CSV/table close() parity, duck-typed adapters, sharded safetensors & Charig benchmark
        import struct
        from .silicon import Wind13Codec
        from .workbench import (
            audit_safetensors_weights,
            causal_effect,
            compare,
            inspect as wb_inspect,
            protect_weights,
            scan_safetensors,
            solve as wb_solve,
        )

        # 1. Pure commensurable ObservationPacket units & non-negative splits across torsion, collatz, wind13, gf16, bounded_context, prct_whole
        r_snf_mat = wb_inspect([[2, 0], [0, 4]])
        r_snf_an = analyze({"smith_normal_form_z": [[2, 0], [0, 4]]})
        r_col_wb = wb_inspect("collatz")
        r_col_an = analyze("collatz")
        r_w13_over = analyze({"wind13_row": [0x3F80, 0x4F80]})
        r_gf16 = analyze({"gf16_nibbles": [1, 4, 9, 2, 15, 7, 0, 12, 5, 11, 3]})
        cw_gf = list(r_gf16["details"]["codeword15"])
        cw_gf[2] ^= 0x5
        r_gf16_rx = analyze({"gf16_received": cw_gf})
        r_bce = analyze({"bounded_context": True})
        r_whole = analyze("plain_text_audit")
        r_eq_tor = wb_solve("2x + 4y = 1; 6y = 6")
        r_gr_bnd = wb_inspect([(0, 1, 11), (1, 2, -9), (0, 2, 2)], bounds=[1, 1, 2])
        for name_c, pkt_c, want_u in (
            ("snf_mat", r_snf_mat["packet"], "snf_rows"),
            ("snf_an", r_snf_an["packet"], "snf_rows"),
            ("col_wb", r_col_wb["packet"], "commutator_gap"),
            ("col_an", r_col_an["packet"], "commutator_gap"),
            ("w13_over", r_w13_over["packet"], "exp_levels"),
            ("gf16", r_gf16["packet"], "nibbles"),
            ("gf16_rx", r_gf16_rx["packet"], "gf16_codeword60"),
            ("bce", r_bce["packet"], "faces"),
            ("prct_whole", r_whole["packet"], "fibers"),
            ("eq_tor", r_eq_tor["packet"], "equations"),
            ("gr_bnd", r_gr_bnd["packet"], "edges"),
        ):
            require(
                pkt_c["unit"] == want_u
                and pkt_c["double_entry_verified"] is True
                and pkt_c["whole"] >= 0
                and pkt_c["FOR_view"] >= 0
                and pkt_c["AFT_lift"] >= 0
                and pkt_c["UN_residual"] >= 0,
                f"Unit/non-negativity failure on {name_c}: {pkt_c}",
            )

        # 2. CSV / list[dict] ClosureEngine.close() & workbench close=True unified routing + explicit nkots status
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            csv_s = td / "charig.csv"
            charig_rows = (
                [{"stone_size": "small", "treatment": "A", "success": 1}] * 81
                + [{"stone_size": "small", "treatment": "A", "success": 0}] * 6
                + [{"stone_size": "small", "treatment": "B", "success": 1}] * 234
                + [{"stone_size": "small", "treatment": "B", "success": 0}] * 36
                + [{"stone_size": "large", "treatment": "A", "success": 1}] * 192
                + [{"stone_size": "large", "treatment": "A", "success": 0}] * 71
                + [{"stone_size": "large", "treatment": "B", "success": 1}] * 55
                + [{"stone_size": "large", "treatment": "B", "success": 0}] * 25
            )
            csv_lines = ["stone_size,treatment,success"] + [
                f"{r['stone_size']},{r['treatment']},{r['success']}" for r in charig_rows
            ]
            csv_s.write_text("\n".join(csv_lines), encoding="utf-8")
            r_csv_close = wb_inspect(csv_s, target_col="success", close=True, domain="data")
            r_list_close = wb_inspect(charig_rows, target_col="success", close=True, domain="data")
            ce_charig = causal_effect(
                charig_rows, "treatment", "success", confounders="stone_size",
                treat_val="A", control_val="B", outcome_val=1,
            )
            require(
                r_csv_close["kind"] == "relational_table"
                and r_list_close["kind"] == "relational_table"
                and r_csv_close["packet"]["unit"] == "rows"
                and r_csv_close["answer"]["nkots_audit_status"].startswith("skipped_scope_cap")
                and len(r_csv_close["answer"]["simpson_reversals"]) >= 1
                and ce_charig["answer"]["simpson_reversal"] is True
                and ce_charig["details"]["best"]["obs_diff"] == Fraction(-8, 175)
                and ce_charig["details"]["best"]["do_diff"] > 0,
                "CSV/Charig close=True or nkots_audit_status verification failed",
            )

            # 3. Sharded *.safetensors.index.json + Wind13 full-tensor chunk pack + duck-typed adapters
            w_a = [0x3F80 + (i % 16) for i in range(600)]
            w_b = [0x4000 + (i % 16) for i in range(300)]
            b_a = b"".join(x.to_bytes(2, "little") for x in w_a)
            b_b = b"".join(x.to_bytes(2, "little") for x in w_b)
            h_a = json.dumps({"w.0": {"dtype": "BF16", "shape": [20, 30], "data_offsets": [0, len(b_a)]}}).encode("utf-8")
            h_b = json.dumps({"w.1": {"dtype": "BF16", "shape": [10, 30], "data_offsets": [0, len(b_b)]}}).encode("utf-8")
            s1 = td / "model-00001-of-00002.safetensors"
            s2 = td / "model-00002-of-00002.safetensors"
            s1.write_bytes(struct.pack("<Q", len(h_a)) + h_a + b_a)
            s2.write_bytes(struct.pack("<Q", len(h_b)) + h_b + b_b)
            idx_p = td / "model.safetensors.index.json"
            idx_p.write_text(json.dumps({"metadata": {"total_size": len(b_a) + len(b_b)}, "weight_map": {"w.0": s1.name, "w.1": s2.name}}), encoding="utf-8")
            sc_idx = scan_safetensors(idx_p)
            r_idx = wb_inspect(idx_p, domain="ml")
            aud_full = audit_safetensors_weights(idx_p, tensor_name="w.0", full_tensor=True, domain="ml")
            pk_chunks = Wind13Codec.pack_tensor_chunks(w_a + w_b, chunk_size=256)
            require(
                sc_idx["sharded"] is True and sc_idx["tensor_count"] == 2
                and r_idx["kind"] == "safetensors_index" and r_idx["packet"]["unit"] == "shards"
                and aud_full["answer"]["wind13_bit_exact"] is True
                and aud_full["answer"]["shard"] == s1.name
                and aud_full["answer"]["sampled_raw_bytes"] == len(b_a)
                and pk_chunks["all_bit_exact"] is True and pk_chunks["packed_bytes"] < pk_chunks["bf16_bytes"],
                "Sharded safetensors index or Wind13 chunk compression verification failed",
            )

        class _DuckDF:
            columns = ["grp", "x", "y"]
            def to_dict(self, orient: str = "records") -> list[dict[str, Any]]:
                return [{"grp": "A", "x": 1, "y": 10}, {"grp": "B", "x": 2, "y": 20}]

        class _DuckTensor:
            dtype = "torch.float32"
            shape = (4, 4)
            def detach(self) -> "_DuckTensor": return self
            def cpu(self) -> "_DuckTensor": return self
            def tolist(self) -> list[list[float]]: return [[1.0, 1.125, -1.0, 0.5]] * 4

        class _DuckIntMat:
            dtype = "int64"
            shape = (2, 2)
            def tolist(self) -> list[list[int]]: return [[2, 0], [0, 4]]

        r_ddf = wb_inspect(_DuckDF(), target_col="y", domain="data")
        r_dten = protect_weights(_DuckTensor(), domain="ml")
        r_dimat = wb_inspect(_DuckIntMat())
        r_dclose = analyze({"b16_words": [0x3F80, 0x3FC0, 0x4000, 0x4040]}, domain="ml")
        cmp_shrink = compare([{"k": 1, "y": 10}, {"k": 2, "y": 20}, {"k": 3, "y": 30}], [{"k": 1, "y": 10}, {"k": 1, "y": 99}])
        require(
            r_ddf["kind"] == "tabular_dataset"
            and r_dten["kind"] == "weights_protection" and r_dten["answer"]["wind13_bit_exact"] is True
            and r_dimat["kind"] == "integer_matrix" and r_dimat["packet"]["unit"] == "snf_rows"
            and r_dclose["domain"] == "ml" and "domain_view" in r_dclose
            and cmp_shrink["packet"]["UN_residual"] >= 0 and cmp_shrink["packet"]["unit"] == "rows",
            "Duck-typed adapters, domain analyze(), or shrinking table compare failed",
        )

    run_suite("94_unit_purity_adapters_and_sharded_scale", s94)

    def s95() -> None:
        # 95. Catastrophic MISS [emin,emax] SECDED healing & Q-09 exact mean-centered argmax cascade
        pa = [0x3F80 + (i % 8) * 0x10 for i in range(16)]
        pb = [0x4000 + (i % 8) * 0x10 for i in range(16)]
        enc_a, enc_b = BF16SecdedInplace.encode_pair(pa, pb)
        stream = list(enc_a) + list(enc_b)
        stream[5] = 0x7FC0  # catastrophic multi-bit NaN escape in word 5 of block 0
        stream[16 + 2] ^= 0x0040  # silent single-bit sign/exp/mantissa flip in block 1
        naive_fail = BF16SecdedInplace.heal_block(stream[:16], enc_b)
        st_res = BF16SecdedInplace.heal_stream_with_miss(stream, emin=0x30, emax=0x88)
        wb_miss = heal_weights(stream[:16], enc_b, emin=0x30, emax=0x88, domain="ml")
        bad_stream = list(stream)
        bad_stream[16 + 15] ^= 0x0001
        crc_fail = BF16SecdedInplace.heal_stream_with_miss(bad_stream, emin=0x30, emax=0x88)
        require(
            naive_fail["status"] == "MULTI_DETECTED"
            and st_res["miss_healed"] == 1
            and st_res["silent_healed"] == 1
            and st_res["healed"] == (tuple(enc_a) + tuple(enc_b))
            and wb_miss["answer"]["status"] == "MISS_REPAIRED"
            and wb_miss["packet"]["recomposed_exact"] is True
            and crc_fail["parity_corrupt_blocks"] >= 1,
            "Catastrophic MISS + odd-bit two-pass BF16 SECDED healing failed",
        )

        # Q-09 Mean-centered exact Cauchy-Schwarz argmax cascade vs uncentered L2 failing twin
        w_rows = [
            [1000 + (r - 6), 1000 + (4 if r == 7 else -2), 1000 + (r % 3), 1000 - (r % 5), 1000 + (1 if r == 7 else 0), 1000 + (r % 2), 1000, 1000 - 1]
            for r in range(12)
        ]
        x_q = [10, 9, 5, 4, 1, -1, 1, -1]
        mc = JewelGemvEngine.prescreened_mean_centered_argmax(w_rows, x_q)
        require(
            mc["winner_matches_exact"] is True
            and mc["exact_winner_row"] == 7
            and mc["naive_uncentered_stage1_survivors"] == 12
            and mc["stage2_survivors"] < mc["naive_uncentered_stage1_survivors"]
            and mc["mac_skip_fraction"] > 0,
            "Mean-centered exact Cauchy-Schwarz argmax cascade failed",
        )

    run_suite("95_silicon_miss_healing_and_mean_centered_argmax", s95)

    def s96() -> None:
        # 96. AXIOMS frontiers: simplicial Hodge + Z/2Z torsion + cup products, persistence, F2 stabilizers, Tutte, tropical, Q-LLL, Hensel & recurrences
        import math as _math
        from .frontiers import (
            audit_quantum_stabilizer,
            discover_minimal_recurrence_Q,
            graph_tutte_polynomial,
            hensel_lift_root,
            lll_reduce_Z,
            persistent_homology_Q,
            simplicial_hodge_and_torsion,
            tropical_max_cycle_mean,
        )

        torus_tris = [(i, (i + 1) % 7, (i + 3) % 7) for i in range(7)] + [
            (i, (i + 3) % 7, (i + 2) % 7) for i in range(7)
        ]
        tor = simplicial_hodge_and_torsion(range(7), torus_tris, cochain=[Fraction(i % 3) for i in range(21)])
        rp2_tris = [
            (0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 1),
            (1, 2, 4), (2, 3, 5), (3, 4, 1), (4, 5, 2), (5, 1, 3),
        ]
        rp2 = simplicial_hodge_and_torsion(range(6), rp2_tris)
        wedge = simplicial_hodge_and_torsion(
            range(8),
            [(0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3)],
            extra_edges=((0, 4), (4, 5), (0, 5), (0, 6), (6, 7), (0, 7)),
        )
        require(
            tor["d1_d0_zero"] and tor["betti_Q"] == (1, 2, 1) and tor["h1_torsion_Z"] == () and abs(tor["cup_det"]) == 49
            and tor["reconstructs_exact"] and tor["pairwise_orthogonal"] and tor["harmonic_in_ker"]
            and rp2["betti_Q"] == (1, 0, 0) and rp2["h1_torsion_Z"] == (2,)
            and wedge["betti_Q"] == (1, 2, 1) and wedge["cup_det"] == 0,
            "Simplicial Hodge / Z-torsion / Alexander-Whitney cup verification failed",
        )

        ph = persistent_homology_Q([
            (0, (0,)), (0, (1,)), (0, (2,)), (0, (3,)),
            (1, (0, 1)), (1, (1, 2)), (1, (2, 3)), (1, (0, 3)),
            (3, (0, 2)), (4, (0, 1, 2)), (5, (0, 2, 3)),
        ])
        ph_bad = False
        try:
            persistent_homology_Q([(2, (0,)), (1, (0, 1))])
        except PRCTInputError:
            ph_bad = True
        dim1_bars = tuple(b for b in ph["pairs"] if b[0] == 1)
        require(
            ph["conservation_exact"]
            and dim1_bars == ((1, Fraction(3), Fraction(4)), (1, Fraction(1), Fraction(5)))
            and len(ph["pairs"]) == 5
            and ph["essential"] == ((0, Fraction(0)),)
            and ph_bad,
            "Exact rational persistent homology verification failed",
        )

        st5 = audit_quantum_stabilizer(["XZZXI", "IXZZX", "XIXZZ", "ZXIXZ"])
        st7 = audit_quantum_stabilizer(["IIIXXXX", "IXXIIXX", "XIXIXIX", "IIIZZZZ", "IZZIIZZ", "ZIZIZIZ"])
        st_bad = audit_quantum_stabilizer(["ZZZXI", "IXZZX", "XIXZZ", "ZXIXZ"])
        require(
            st5["all_exact"] and st5["k"] == 1 and st5["distinct_weight1_syndromes"] == 15
            and st7["all_exact"] and st7["k"] == 1 and st7["distinct_weight1_syndromes"] == 21
            and not st_bad["isotropic"],
            "F2 symplectic quantum stabilizer audit failed",
        )

        k4_t = graph_tutte_polynomial(4, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)])
        g1_t = graph_tutte_polynomial(6, [(0, 1), (1, 2), (0, 2), (0, 3), (1, 4), (3, 4), (3, 5), (4, 5)])
        g2_t = graph_tutte_polynomial(6, [(0, 1), (1, 2), (0, 2), (0, 3), (1, 4), (3, 4), (1, 5), (4, 5)])
        trop = tropical_max_cycle_mean([[None, 3, None], [None, None, 1], [5, 2, None]])
        scale = 10 ** 8
        a0 = _math.isqrt(2 * scale * scale) + _math.isqrt(3 * scale * scale)
        pws = [scale, a0]
        for _ in range(3):
            pws.append((pws[-1] * a0) // scale)
        lll_lat = [[1 if j == i else 0 for j in range(5)] + [pws[i]] for i in range(5)]
        lll_res = lll_reduce_Z(lll_lat)
        hlift = hensel_lift_root([-2, 0, 1], 7, 3, 4)
        hl_bad = False
        try:
            hensel_lift_root([-7, 0, 1], 7, 0, 2)
        except PRCTInputError:
            hl_bad = True
        rec = discover_minimal_recurrence_Q([1, 1, 1, 2, 3, 4, 6, 9, 13, 19])
        rec_bad = discover_minimal_recurrence_Q([1, 1, 2, 6, 24, 120])
        require(
            k4_t["spanning_trees"] == 16 and k4_t["acyclic_orientations"] == 24
            and k4_t["proper_3_colorings"] == 0 and k4_t["nowhere_zero_4_flows"] == 6
            and g1_t["coeffs"] == g2_t["coeffs"]
            and trop["all_exact"] and trop["max_cycle_mean"] == Fraction(3) and (2, 0) in trop["critical_edges"]
            and lll_res["all_exact"] and lll_res["reduced_basis"][0][:5] in ((1, 0, -10, 0, 1), (-1, 0, 10, 0, -1))
            and (hlift * hlift - 2) % (7 ** 4) == 0 and hl_bad
            and rec is not None and rec["order"] == 3 and rec["coeffs"] == (Fraction(1), Fraction(0), Fraction(1))
            and rec_bad is None,
            "Tutte / Tropical / Q-LLL / Hensel / Minimal Recurrence verification failed",
        )

    run_suite("96_axioms_frontiers_homology_stabilizers_tutte_tropical_lll", s96)

    def s97() -> None:
        # 97. RH Theorem T congruence transfer, Gram loop threshold & equicorrelation, V4 syzygy, & Collatz pure-order/2-adic inverse
        from .frontiers import (
            collatz_2adic_valuation_inverse,
            collatz_pure_order_inversions,
            congruence_obstruction_transfer,
            equicorrelation_blindness_audit,
            gram_loop_phase_coherence,
            v4_klein_projector_syzygy,
        )

        tr_pos = congruence_obstruction_transfer(
            [[2, 0], [0, 3]],
            [[[1, 0], [0, 1]], [[1, 1], [0, 2]]],
            [1, 2],
        )
        tr_neg = congruence_obstruction_transfer(
            [[1, 0], [0, -1]],
            [[[1, 0], [0, 0]], [[0, 0], [0, 1]]],
            [1, 3],
        )
        tr_twin = congruence_obstruction_transfer(
            [[2, 0], [0, 2]],
            [[[1, 0], [0, 0]], [[0, 0], [0, 1]]],
            [1, -3],
        )
        gr_crit = gram_loop_phase_coherence(3, Fraction(1, 2), -1)
        gr_fail = gram_loop_phase_coherence(3, Fraction(4, 7), -1)
        eq_b = equicorrelation_blindness_audit(4, Fraction(-2, 5))
        v4_off = v4_klein_projector_syzygy(Fraction(3, 4), 2)
        v4_on = v4_klein_projector_syzygy(Fraction(1, 2), 2)
        c_q1 = collatz_pure_order_inversions(12, 3, 1)
        c_bad = collatz_pure_order_inversions(12, 5, 1)
        test_w = (1, 1, 1, 0, 1, 1, 0, 0)
        c_val = sum(test_w[j] * (1 << j) * (3 ** sum(test_w[j + 1 :])) for j in range(len(test_w)))
        c_inv = collatz_2adic_valuation_inverse(c_val, 5, L=8)

        an_simp = analyze({"vertices": range(6), "triangles": [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 1), (1, 2, 4), (2, 3, 5), (3, 4, 1), (4, 5, 2), (5, 1, 3)]})
        wb_gram = wb_inspect({"gram_loop": {"n": 3, "r": Fraction(4, 7), "cos_theta": -1}})
        wb_col = wb_inspect({"collatz_inverse": {"C": c_val, "k": 5, "L": 8}})
        require(
            tr_pos["all_exact"] and tr_pos["inertia_A"][2] == 0
            and tr_neg["all_exact"] and tr_neg["witness_index"] == 1 and tr_neg["transferred_bound_ok"]
            and not tr_twin["all_nonneg_weights"]
            and gr_crit["det"] == 0 and gr_crit["is_psd"] and gr_fail["det"] == Fraction(-121, 343) and not gr_fail["is_psd"]
            and eq_b["hidden_n_body_defect"]
            and v4_off["all_exact"] and v4_off["vanishes_iff_on_cross"] and v4_off["p_mm_t"] != (0, 0)
            and v4_on["all_exact"] and v4_on["p_mm_t"] == (0, 0)
            and c_q1["matches_q1_law"] and not c_bad["matches_q1_law"]
            and c_inv["all_exact"] and c_inv["word"] == test_w and c_inv["b1_anchor_delta"] >= 0
            and an_simp["details"]["h1_torsion_Z"] == (2,)
            and wb_gram["packet"]["persistence"] == Persistence.INCOMPATIBLE
            and wb_col["packet"]["recomposed_exact"] is True,
            "RH Transfer / Gram / V4 / Collatz inverse frontiers verification failed",
        )

    run_suite("97_rh_transfer_gram_v4_and_collatz_pure_order_inverse", s97)

    def s98() -> None:
        # 98. Unbounded Nonsymmetric Tessellation (UT0-UT8): rank-free H_inf, delayed-observation congruence,
        #     reassociation displacement, dynamic feedback, [7,4,3] terminal cylinder & germ factorization
        from .tessellation import (
            DEFAULT_BIT_OPS,
            RawLeaf,
            RawNode,
            audit_rankfree_bit_chart_ut6_ut7,
            check_delayed_observation_congruence,
            compare_reassociation_chords,
            exact_germ_order_ut8,
            h_inf_rankfree,
            terminal_chord_ratios,
            trace_unbounded_self_feedback,
            verify_root_telescoping,
        )

        xor_fn = lambda a, b: a ^ b

        # 1. UT1 tree telescoping over rank-free H_inf
        t_left = RawNode("add", RawNode("or", RawLeaf(35), RawLeaf(17)), RawLeaf(9))
        t_right = RawNode("add", RawLeaf(35), RawNode("or", RawLeaf(17), RawLeaf(9)))
        rec_l = verify_root_telescoping(t_left, DEFAULT_BIT_OPS, h_inf_rankfree, add_fn=xor_fn, sub_fn=xor_fn, zero=0)
        rec_r = verify_root_telescoping(t_right, DEFAULT_BIT_OPS, h_inf_rankfree, add_fn=xor_fn, sub_fn=xor_fn, zero=0)
        require(
            rec_l["ut1_exact"] and rec_r["ut1_exact"] and rec_l["root_raw"] == 60 and rec_r["root_raw"] == 60,
            "UT1 tree root telescoping failed",
        )

        # 2. UT2 delayed-observation congruence gate (XOR passes; ADD fails with explicit counterexample)
        dom16 = tuple(range(16))
        ut2_xor = check_delayed_observation_congruence(h_inf_rankfree, DEFAULT_BIT_OPS["xor"], dom16)
        ut2_add = check_delayed_observation_congruence(h_inf_rankfree, DEFAULT_BIT_OPS["add"], dom16)
        require(
            ut2_xor["congruence_holds_on_samples"] is True
            and ut2_xor["minimal_counterexample"] is None
            and ut2_add["congruence_holds_on_samples"] is False
            and ut2_add["minimal_counterexample"] is not None,
            "UT2 congruence gate (XOR pass vs ADD failing twin) failed",
        )

        # 3. UT3 reassociation displacement (associative route retention vs non-associative endpoint shift)
        t_add_l = RawNode("add", RawNode("add", RawLeaf(3), RawLeaf(5)), RawLeaf(7))
        t_add_r = RawNode("add", RawLeaf(3), RawNode("add", RawLeaf(5), RawLeaf(7)))
        re_assoc = compare_reassociation_chords(t_add_l, t_add_r, DEFAULT_BIT_OPS, h_inf_rankfree, add_fn=xor_fn, sub_fn=xor_fn, zero=0)
        t_nand_l = RawNode("nand", RawNode("nand", RawLeaf(1), RawLeaf(2)), RawLeaf(3))
        t_nand_r = RawNode("nand", RawLeaf(1), RawNode("nand", RawLeaf(2), RawLeaf(3)))
        re_nonassoc = compare_reassociation_chords(t_nand_l, t_nand_r, DEFAULT_BIT_OPS, h_inf_rankfree, add_fn=xor_fn, sub_fn=xor_fn, zero=0)
        require(
            re_assoc["ut3_exact"]
            and re_assoc["endpoint_invariant"] is True
            and re_assoc["route_retained_despite_endpoint_invariance"] is True
            and re_nonassoc["ut3_exact"]
            and re_nonassoc["endpoint_invariant"] is False,
            "UT3 reassociation route retention / non-associative shift failed",
        )

        # 4. UT4 dynamic unbounded self-feedback & UT5 exact chord ratios
        op_cycle = ("xor", "or", "and", "nand", "add")
        step_specs = [
            (op_cycle[j % 5], DEFAULT_BIT_OPS[op_cycle[j % 5]], (lambda s, jj=j: ((s ^ (jj * 7)) & 31) - 16))
            for j in range(25)
        ]
        fb = trace_unbounded_self_feedback(-11, step_specs, h_inf_rankfree, add_fn=xor_fn, sub_fn=xor_fn)
        ratios = terminal_chord_ratios(
            fb["chord_trace"],
            {"add_steps": lambda ch: ch.op == "add", "nonzero_defect": lambda ch: ch.defect != 0},
        )
        require(
            fb["ut4_exact_every_step"]
            and fb["steps_executed"] == 25
            and ratios["internal_count"] == 25
            and ratios["ratios"]["add_steps"]["ratio"] == Fraction(5, 25),
            "UT4 self-feedback telescoping or UT5 chord ratio failed",
        )

        # 5. UT6-UT7 rank-free bit chart: [7,4,3] is terminal cylinder of H_inf; all 5 ops + full GF(2) spans
        u67 = audit_rankfree_bit_chart_ut6_ut7()
        require(
            u67["all_exact"]
            and u67["window7_is_hamming743_cylinder"]
            and u67["window7_complement_blind"]
            and u67["ut6_complement_invariant"]
            and u67["ut2_non_xor_forbid_observation_recursion"]
            and u67["spans_exact"]
            and u67["defect_gf2_spans"]["xor"] == 0,
            "UT6-UT7 rank-free bit chart / [7,4,3] terminal cylinder audit failed",
        )

        # 6. UT6.4 unbounded cylinder stabilization tower, UT3 Catalan fan, UT8a/UT8b spectral gap, & UT2 everyday traps
        from .tessellation import (
            audit_cylinder_tower_ut6,
            audit_spectral_gap_ut8b,
            check_early_collapse_trap,
            enumerate_reassociation_fan_ut3,
        )

        germ = exact_germ_order_ut8([3, -2, 5, 1], 4)
        u8b = audit_spectral_gap_ut8b((0, 3, 7, 11))
        ctow = audit_cylinder_tower_ut6(257, max_rank=6)
        fan_add = enumerate_reassociation_fan_ut3("add", [3, 5, 7, 11])
        fan_nand = enumerate_reassociation_fan_ut3("nand", [1, 2, 3, 5])
        trap_q = check_early_collapse_trap("quantize:1", "add")
        trap_mod = check_early_collapse_trap("mod:7", "add")
        an_tree = analyze({"tessellation_tree": t_left})
        an_ut2_bad = analyze({"delayed_observation": {"obs_q": h_inf_rankfree, "op_star": DEFAULT_BIT_OPS["add"], "samples": dom16}})
        at_ut2_ok = check_topography_necessity("delayed_observation", {"obs_q": h_inf_rankfree, "op_star": DEFAULT_BIT_OPS["xor"], "samples": dom16})
        at_ut2_bad = check_topography_necessity("delayed_observation", {"obs_q": h_inf_rankfree, "op_star": DEFAULT_BIT_OPS["add"], "samples": dom16})
        require(
            germ["germ_factorization_exact"]
            and u8b["all_exact"] and u8b["spectral_gap_delta"] == 3 and u8b["unprojected_twin_hides_gap"]
            and ctow["all_exact"] and ctow["exceeds_7bit_cylinder"] and not ctow["window7_matches_h_inf"] and ctow["stabilization_rank_r"] == 4
            and fan_add["all_exact"] and fan_add["catalan_tree_count"] == 5 and fan_add["endpoint_invariant_across_fan"] and fan_add["route_diversity_preserved"]
            and fan_nand["all_exact"] and not fan_nand["endpoint_invariant_across_fan"]
            and not trap_q["congruence_holds_on_samples"] and trap_mod["congruence_holds_on_samples"]
            and an_tree["packet"]["double_entry_verified"] and an_tree["persistence"] == Persistence.CLOSED
            and an_ut2_bad["packet"]["double_entry_verified"] and an_ut2_bad["persistence"] == Persistence.INCOMPATIBLE
            and at_ut2_ok["verdict"] == "DISSUADE_ADDED_TOPOGRAPHY"
            and at_ut2_bad["verdict"] == "MINIMAL_SURVIVING_RESIDUAL_ONLY",
            "UT6 tower / UT3 Catalan fan / UT8a-UT8b / early-collapse trap / ClosureEngine wiring failed",
        )

    run_suite("98_unbounded_nonsymmetric_tessellation_ut0_to_ut8", s98)

    def s99() -> None:
        # 99. Implicatory Cartography: Q160 typed interpretation atlas, asymmetric (ell_-, ell_+) window resolution,
        #     unequal-window flux, covariant [7,4,3] window transport + frozen-H twin, & C09 open m-way striping
        from .tessellation import (
            audit_asymmetric_window_resolution,
            audit_unbounded_tessellation_and_cartography,
        )

        # 1. Full combined audit (UT0-UT8b + Q160 + (7,10) asymmetric window + C09 4-way striping)
        full_ut = audit_unbounded_tessellation_and_cartography()
        require(
            full_ut["all_exact"]
            and full_ut["ut1_root_telescoping"]["ut1_exact"]
            and full_ut["ut2_congruence_gate"]["xor_admissible"]["congruence_holds_on_samples"]
            and not full_ut["ut2_congruence_gate"]["add_rejected_twin"]["congruence_holds_on_samples"]
            and not full_ut["ut2_congruence_gate"]["quantize_add_trap"]["congruence_holds_on_samples"]
            and full_ut["ut3_reassociation"]["both_exact"]
            and full_ut["ut3_reassociation"]["catalan_fan_add"]["catalan_tree_count"] == 5
            and full_ut["ut4_self_feedback"]["ut4_exact_every_step"]
            and full_ut["ut5_terminal_ratios"]["internal_count"] == 25
            and full_ut["ut6_ut7_rankfree_chart"]["all_exact"]
            and full_ut["ut6_cylinder_tower"]["stabilization_rank_r"] == 4
            and full_ut["ut8_germ_order"]["germ_factorization_exact"]
            and full_ut["ut8b_spectral_gap"]["all_exact"]
            and full_ut["q160_typed_atlas"]["commuting_diamond"]["path_independent"]
            and len(full_ut["q160_typed_atlas"]["commuting_diamond"]["pairwise_factorization"]) > 0
            and not full_ut["q160_typed_atlas"]["noncommuting_twin"]["path_independent"]
            and full_ut["asymmetric_window_resolution"]["all_exact"]
            and full_ut["asymmetric_window_resolution"]["phase_asymmetry_profile"]["asymmetric_phase_count"] > 0
            and full_ut["c09_open_mway_striping"]["asymmetric_determined"]["shrinks_past_triad"]
            and full_ut["c09_open_mway_striping"]["asymmetric_determined"]["minimal_sufficient_subset"] == (0, 1, 2, 3)
            and full_ut["c09_open_mway_striping"]["polarity_conflict_twin"]["target_relative_defect_count"] == 1,
            "Combined unbounded tessellation & implicatory cartography audit failed",
        )

        # 2. Asymmetric window (7, 10) specifics: 3 forward vs 8 backward, flux, det, covariant [7,4,3] vs frozen-H twin
        aw = audit_asymmetric_window_resolution(m=7, b=10)
        require(
            aw["forward_contacts_to_resolve_phase"] == 3
            and aw["backward_contacts_to_resolve_phase"] == 8
            and aw["asymmetric_direction_disambiguation"] is True
            and aw["stabilizer_exact"] is True
            and aw["unequal_window_flux"]["both_flux_identities_exact"] is True
            and aw["determinants"]["abs_det_law_exact"] is True
            and abs(aw["determinants"]["det_X"]) == 7
            and abs(aw["determinants"]["det_Y"]) == 3
            and aw["determinants"]["scaled_2m_2b_det_twin"] == 0
            and aw["covariant_743_window_transport"]["covariant_743_transport_exact"] is True
            and aw["covariant_743_window_transport"]["frozen_h_failing_twin_disagrees"] is True,
            "Asymmetric (7, 10) window resolution / flux / covariant transport check failed",
        )

        # 3. Q160 typed interpretation atlas via ClosureEngine & Anti-Topography Gate (commuting vs non-commuting twin)
        verts_q = ["A", "B", "C", "D"]
        edges_ok = [
            {"id": "ab", "u": "A", "v": "B", "map": lambda x: x + 2, "retained": ["mod4"], "forgotten": []},
            {"id": "bd", "u": "B", "v": "D", "map": lambda x: x % 4, "retained": ["mod4"], "forgotten": ["quotient"]},
            {"id": "ac", "u": "A", "v": "C", "map": lambda x: x % 4, "retained": ["mod4"], "forgotten": ["quotient"]},
            {"id": "cd", "u": "C", "v": "D", "map": lambda x: (x + 2) % 4, "retained": ["mod4"], "forgotten": []},
        ]
        edges_bad = [
            {"id": "ab", "u": "A", "v": "B", "map": lambda x: x + 1, "retained": ["parity"], "forgotten": []},
            {"id": "bd", "u": "B", "v": "D", "map": lambda x: x % 4, "retained": ["mod4"], "forgotten": ["quotient"]},
            {"id": "ac", "u": "A", "v": "C", "map": lambda x: x % 2, "retained": ["parity"], "forgotten": ["bit1", "quotient"]},
            {"id": "cd", "u": "C", "v": "D", "map": lambda x: (x + 1) % 4, "retained": ["parity"], "forgotten": []},
        ]
        samp_q = {"A": list(range(8))}
        an_atlas_ok = analyze({"interpretation_atlas": {"vertices": verts_q, "edges": edges_ok, "samples_by_vertex": samp_q}})
        an_atlas_bad = analyze({"interpretation_atlas": {"vertices": verts_q, "edges": edges_bad, "samples_by_vertex": samp_q}})
        at_atlas_ok = check_topography_necessity("atlas", {"vertices": verts_q, "edges": edges_ok, "samples_by_vertex": samp_q})
        at_atlas_bad = check_topography_necessity("atlas", {"vertices": verts_q, "edges": edges_bad, "samples_by_vertex": samp_q})
        require(
            an_atlas_ok["persistence"] == Persistence.CLOSED
            and an_atlas_bad["persistence"] == Persistence.DISPLACEABLE
            and at_atlas_ok["verdict"] == "DISSUADE_ADDED_TOPOGRAPHY"
            and at_atlas_bad["verdict"] == "MINIMAL_SURVIVING_RESIDUAL_ONLY",
            "Q160 atlas ClosureEngine / Anti-Topography Gate separation failed",
        )

        # 4. C09 open m-way interference striping (4 stripings shrink strictly past triad + polarity-conflict twin)
        strip4 = [
            [0, 0, 0, 1, 1],
            [0, 0, 1, 0, 1],
            [0, 0, 1, 1, 0],
            [0, 1, 0, 0, 0],
        ]
        an_strip = analyze({"interference_striping": {"binary_stripings": strip4, "target_values": ["t0", "t1", "t2", "t3", "t4"]}})
        an_strip_bad = analyze({"interference_striping": {"binary_stripings": [r + [1] for r in strip4], "target_values": ["t0", "t1", "t2", "t3", "t4", "t5"]}})
        an_aw = analyze({"asymmetric_window": {"m": 7, "b": 10}})
        require(
            an_strip["packet"]["double_entry_verified"]
            and an_strip["persistence"] == Persistence.CLOSED
            and an_strip["details"]["striping_count_m"] == 4
            and an_strip["details"]["shrinks_past_triad"] is True
            and an_strip_bad["persistence"] == Persistence.DISPLACEABLE
            and an_strip_bad["details"]["target_relative_defect_count"] == 1
            and an_aw["packet"]["double_entry_verified"]
            and an_aw["persistence"] == Persistence.CLOSED,
            "C09 open m-way striping or asymmetric_window ClosureEngine check failed",
        )

    run_suite("99_implicatory_cartography_q160_asymmetric_window_and_mway_striping", s99)

    def s100() -> None:
        # 100. Anti-Hall-of-Mirrors Engine: downstream consensus mirage detection (Eq(q) <= Eq(f o q)),
        #      transverse source break, reflexive self-fed echo drift & cycle trapping,
        #      failing-twin non-vacuity gate, echo-loop escape & external scope anchor
        from .tessellation import (
            audit_anti_hall_of_mirrors,
            audit_falsifier_non_vacuity,
            audit_reflexive_echo_drift,
            detect_downstream_consensus_mirage,
        )

        # 1. Full 4-pillar Anti-Hall-of-Mirrors audit
        am = audit_anti_hall_of_mirrors()
        require(
            am["all_exact"]
            and am["pillar_1_consensus_mirage"]["verdict"] == "DOWNSTREAM_CONSENSUS_MIRAGE"
            and am["pillar_1_consensus_mirage"]["apparent_view_count"] == 3
            and am["pillar_1_consensus_mirage"]["effective_basis_count"] == 1
            and am["pillar_1_consensus_mirage"]["total_shared_blind_pair_count"] == 24
            and am["pillar_1_transverse_break"]["verdict"] == "INDEPENDENT_VIEWS"
            and am["pillar_1_transverse_break"]["total_shared_blind_pair_count"] == 0
            and am["pillar_2_reflexive_echo_trap"]["verdict"] == "REFLEXIVE_ECHO_DRIFT_DETECTED"
            and am["pillar_2_reflexive_echo_trap"]["first_divergence_step"] == 2
            and am["pillar_2_reflexive_echo_trap"]["mirror_trapped_in_false_cycle"] is True
            and am["pillar_2_congruent_control"]["verdict"] == "MIRROR_EXACT_ZERO_DRIFT"
            and am["pillar_3_vacuous_mirror_caught"]["verdict"] == "HALL_OF_MIRRORS_VACUOUS"
            and am["pillar_3_separating_check_certified"]["verdict"] == "SEPARATING"
            and am["pillar_4_echo_loop_escape"]["fractured"] is True
            and am["pillar_4_scope_enlargement_anchor"]["enlargement_breaks_determination"] is True,
            "Anti-Hall-of-Mirrors 4-pillar audit failed",
        )

        # 2. Identical-mirror relabeling detection + ClosureEngine & Anti-Topography mirror gate
        views_relab = {
            "sensor_a": ["red", "green", "blue", "red", "green", "blue"],
            "sensor_b_relabel": [10, 20, 30, 10, 20, 30],
            "sensor_c_coarse": [0, 1, 1, 0, 1, 1],
        }
        mir_r = detect_downstream_consensus_mirage(views_relab)
        views_clean = {
            "mod3": [x % 3 for x in range(6)],
            "half": [x // 3 for x in range(6)],
        }
        an_mir = analyze({"consensus_mirage": views_relab})
        an_cln = analyze({"consensus_mirage": views_clean})
        an_all = analyze({"anti_hall_of_mirrors": True})
        at_mir = check_topography_necessity("mirror", views_relab)
        at_cln = check_topography_necessity("mirror", views_clean)
        require(
            mir_r["mirage_detected"] is True
            and mir_r["effective_basis_count"] == 1
            and len(mir_r["identical_mirrors"]) == 1
            and an_mir["packet"]["double_entry_verified"] and an_mir["persistence"] == Persistence.DISPLACEABLE
            and an_cln["packet"]["double_entry_verified"] and an_cln["persistence"] == Persistence.CLOSED
            and an_all["packet"]["double_entry_verified"] and an_all["persistence"] == Persistence.CLOSED
            and at_mir["verdict"] == "MINIMAL_SURVIVING_RESIDUAL_ONLY"
            and at_cln["verdict"] == "DISSUADE_ADDED_TOPOGRAPHY",
            "Anti-Hall-of-Mirrors ClosureEngine / Anti-Topography mirror gate separation failed",
        )

        # 3. Direct reflexive echo drift + falsifier non-vacuity CLEAN_REJECTED guard
        rej = audit_falsifier_non_vacuity(lambda x: False, 1, {"twin": 2})
        dr_zero = audit_reflexive_echo_drift(0, lambda x: x ^ 3, lambda x: x & 7, lambda q: q, steps=5)
        require(
            rej["verdict"] == "CLEAN_REJECTED" and dr_zero["mirror_drift_free"] is True,
            "Anti-Hall-of-Mirrors edge-case separation failed",
        )

        # 4. Operating Operators (Order, Offset, Ordinal, Others) + ADDRESS/CONSTANT role filtering + workbench auto-echo audit
        from .tessellation import audit_operating_operators

        ops = audit_operating_operators()
        require(
            ops["all_exact"] is True
            and ops["order"]["exact"] is True
            and ops["offset"]["exact"] is True
            and ops["ordinal"]["exact"] is True
            and ops["others"]["exact"] is True,
            "Operating Operators (Order, Offset, Ordinal, Others) audit failed",
        )
        tbl_rows = [
            {"row_id": i, "study": "S1", "dept": "A" if i % 4 == 0 else ("B" if i % 4 == 1 else "C"), "is_dept_A": 1 if i % 4 == 0 else 0, "y": i // 4}
            for i in range(8)
        ]
        rep_echo = wb_inspect(tbl_rows, target_col="y")
        em = rep_echo["answer"]["downstream_echo_mirrors"]
        require(
            em["mirage_detected"] is True
            and em["redundant_mirror_views"] == ("is_dept_A",)
            and em["skipped_address_views"] == ("row_id",)
            and em["skipped_constant_views"] == ("study",)
            and bool(em["strict_downstream_mirrors"])
            and isinstance(rep_echo["method"]["mechanism"], str)
            and isinstance(rep_echo["method"]["what_it_is_blind_to"], str)
            and "Method        :" in rep_echo.explain(),
            "Workbench automatic READER-only downstream echo detection & glass-box method failed",
        )

        # 5. Real-data UT1/UT2 early-collapse, user reflexive drift, supercharged matrix & recurrence inspection
        from .tessellation import audit_real_data_early_collapse, audit_user_reflexive_drift

        ec_real = audit_real_data_early_collapse([Fraction(3, 5), Fraction(3, 5), Fraction(3, 5)], step=1, mode="floor")
        ud_trap = audit_user_reflexive_drift(0, Fraction(3, 4), step=1, mode="floor", steps=6)
        ud_ok = audit_user_reflexive_drift(0, 2, modulus=7, steps=6)
        rep_fib = wb_inspect([1, 1, 2, 3, 5, 8, 13, 21])
        rep_osc = wb_inspect([1, 0, -1, 0, 1, 0])
        rep_sym = wb_inspect([[2, 1], [1, 2]])
        require(
            ec_real["verdict"] == "EARLY_COLLAPSE_DISTORTS_AGGREGATE"
            and ec_real["ut1_telescoping_exact"] is True
            and ec_real["early_collapse_bin_drift"] == 1
            and ud_trap["first_divergence_step"] == 2
            and ud_trap["mirror_trapped_in_false_cycle"] is True
            and ud_ok["mirror_drift_free"] is True
            and rep_fib["answer"]["minimal_recurrence"]["next_predicted_term"] == Fraction(34)
            and rep_osc["kind"] == "rational_recurrence_sequence"
            and rep_osc["answer"]["minimal_recurrence"]["next_predicted_term"] == Fraction(-1)
            and rep_sym["answer"]["symmetric_charpoly_inertia"]["inertia"] == (2, 0, 0)
            and rep_sym["answer"]["lll_reduced_basis"]["all_exact"] is True,
            "Real-data early-collapse, user drift, matrix spectral/LLL, or recurrence inspection failed",
        )

    run_suite("100_anti_hall_of_mirrors_consensus_echo_vacuity_and_scope", s100)

    def s101() -> None:
        # 101. Pure Bitspace Playdough Algebra, Universal 16-Op Crossing Lens + Self-Classification,
        #      Dynamic Width-m SEC-DED, Emergent Mersenne Tessellation & Continuous Delta Stream,
        #      Coprime-Phase WHT & Layout-vs-Value Separation, Carry-Free RRNS CRT Membrane,
        #      Fixed-Point Self-Consistency, Live Computed Method Self-Derivation & Live AST Package Self-Audit
        from .bitspace import (
            audit_bitspace_playdough,
            audit_layout_vs_value_middle,
            classify_binary_operator,
            coprime_phase_dissolve,
            dynamic_secded_decode,
            dynamic_secded_encode,
            rrns_crt_membrane,
            self_audit_package,
        )

        bs = audit_bitspace_playdough()
        require(
            bs["all_exact"] is True
            and bs["pure_bitwise_arithmetic_exact"] is True
            and bs["cyclic_eac_distinct_zeros_exact"] is True
            and bs["universal_16op_crossing_self_classification_exact"] is True
            and bs["dynamic_width_m_secded_exact"] is True
            and bs["swar_alignment_brent_xs3_exact"] is True
            and bs["emergent_mersenne_and_delta_stream_exact"] is True
            and bs["coprime_phase_and_layout_separation_exact"] is True
            and bs["rrns_crt_membrane_exact"] is True
            and bs["fixed_point_self_consistency_exact"] is True,
            "Bitspace playdough 9-pillar + paired failing-twin audit failed",
        )

        # Live AST & runtime self-audit of relative_perspectives itself (zero hand-maintained lists)
        sa = self_audit_package()
        require(
            sa["all_exact"] is True
            and sa["static_method_prose_eliminated"] is True
            and sa["broken_exports"] == ()
            and sa["host_path_leaks"] == ()
            and sa["discovered_suite_count"] == len(_SUITE_IDS)
            and sa["closure_edges_well_typed"] is True,
            f"Live AST package self-audit failed: {sa}",
        )

        # Live computed method blind-spot derivation reflects actual data parameters (no static stub)
        s_tor = wb_solve("2x + 4y = 1; 6y = 6")
        g_k4 = wb_inspect([(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)])
        require(
            "mod-2" in s_tor["method"]["what_it_is_blind_to"]
            and "lambda=2" in g_k4["method"]["what_it_is_blind_to"],
            "Live computed method blind-spot self-derivation failed",
        )

        # Direct boundary checks: 128-bit dynamic SEC-DED (m=7) + custom coprime RRNS CRT moduli
        enc7 = dynamic_secded_encode(0x123456789ABCDEF, 7)
        dec7 = dynamic_secded_decode(enc7["codeword"] ^ (1 << 119), 7)
        dec7_twin = dynamic_secded_decode(enc7["codeword"] ^ (1 << 3) ^ (1 << 119), 7)
        crt_custom = rrns_crt_membrane(1001, payload_moduli=(11, 13, 17), check_moduli=(19, 23), perturbations=[(2, 5)])
        require(
            enc7["code_n"] == 128 and enc7["data_k"] == 120
            and dec7["status"] == "SINGLE_REPAIRED" and dec7["flipped_bit"] == 119 and dec7["data_bits"] == 0x123456789ABCDEF
            and dec7_twin["status"] == "DOUBLE_DETECTED"
            and crt_custom["status"] == "SINGLE_CHANNEL_HEALED" and crt_custom["named_channel"] == 2 and crt_custom["healed_value"] == 1001
            and classify_binary_operator(lambda a, b: a + b, width=4)["code4"] == 0x5
            and not classify_binary_operator(lambda a, b: a * b, width=4)["in_crossing_span"]
            and coprime_phase_dissolve([((i % 5) * 3) for i in range(30)])["dominant_pitch"] == 5
            and audit_layout_vs_value_middle([1, 2, 3, 4, 5, 6, 7, 8], [3, 2, 1, 4, 7, 6, 5, 8], lane_width=4)["verdict"] == "PURE_LAYOUT_DISPLACEMENT",
            "Dynamic m=7 SEC-DED / custom RRNS CRT / crossing / phase / layout check failed",
        )

    run_suite("101_bitspace_playdough_emergent_mersenne_vision_crt_and_self_audit", s101)

    return _suite_result(completed)


__all__ = ['run_self_test']
