#!/usr/bin/env python3
"""PRCT_TOOL_a1.py — Backward-compatible unified entrypoint & re-export shim.

This repository has been decomposed out of its monolithic prototype into the
modular zero-dependency package ``relative_perspectives`` (see README.md & ARCHITECTURE.md).

All original public APIs, internal CLI helpers, CLI subcommands, and verification suites
(Suites 01-101, plus THE ONE unified facade, unbounded nonsymmetric tessellation, implicatory
cartography, Anti-Hall-of-Mirrors engine, frontier solvers, and hardware/silicon engines) remain importable
and executable identically via ``PRCT_TOOL_a1.py`` or ``python3 -m relative_perspectives``.
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

from relative_perspectives._core import *  # noqa: F401,F403
from relative_perspectives._core import _json_safe
from relative_perspectives.discrete import *  # noqa: F401,F403
from relative_perspectives.tables import *  # noqa: F401,F403
from relative_perspectives.geometry import *  # noqa: F401,F403
from relative_perspectives.closure import *  # noqa: F401,F403
from relative_perspectives.tessellation import *  # noqa: F401,F403
from relative_perspectives.bitspace import *  # noqa: F401,F403
from relative_perspectives.axioms_bridge import *  # noqa: F401,F403
from relative_perspectives.frontiers import *  # noqa: F401,F403
from relative_perspectives.silicon import *  # noqa: F401,F403
from relative_perspectives.one import *  # noqa: F401,F403
from relative_perspectives.workbench import *  # noqa: F401,F403
from relative_perspectives.verify import *  # noqa: F401,F403
verify_all = run_self_test  # noqa: F405
from relative_perspectives.cli import (
    _EMIT_MODE_CTX,
    _dispatch_cli,
    _emit,
    _format_summary,
    build_parser,
    main,
)


__all__ = [
    # Core errors, containers, and verification
    "PRCTInputError",
    "PRCTResourceLimit",
    "PRCTCarrier",
    "PRCTSwissMultitool",
    "PRCTWhole",
    "PreparedScene",
    "RoleTriad",
    "Automaton256Sitter",
    "Arena4096BitRouter",
    "RelationalEpochLearner",
    "PRCT_FOUR_FACES",
    "PRCT_DISAMBIGUATIONS",
    "PRCT_CROSS_FIELD_GLOSSARY",
    "PRCT_DOMAIN_PROFILES",
    "PRCT_CONCEPT_MAP",
    "DOMAIN_ALIASES",
    "normalize_domain_name",
    "infer_domain",
    "translate_label",
    "format_balance_for_domain",
    "map_domains",
    "PRCT_MULTITOOL_ASPECTS",
    "lookup_glossary",
    "run_self_test",
    "build_parser",
    "main",
    # THE ONE unified envelope & hardware/silicon engines
    "CarrierKind",
    "Persistence",
    "ObservationPacket",
    "analyze",
    "showcase",
    "verify_all",
    "audit_carrier_bias",
    "Wind13Codec",
    "GapNotSpaceCodec",
    "GF16ZeroByteECC",
    "ExactDotF40",
    "MersenneTessLocalizer",
    "BoundedContextEngine",
    "run_one_maximum_potential_showcase",
    "mod_not_field",
    "collatz_shortcut_ledger",
    "dissolve_collatz_operators",
    # Face I — Multi-view tables, schema repair, lossless cleaves, rational Schur
    "audit_and_repair_views",
    "reciprocal_surface_match",
    "minimal_forbidden_partials_nkots",
    "decompose_empirical_laws",
    "wrap_lossy_cleave",
    "make_cleave_pair",
    "analyze_arbitrary_residuals",
    "schur_covariance_split",
    "sn_zero_sum_pressure",
    "de_boor_poly_divided_difference",
    # Face II — Discrete codes, horizon bit decimation, signed zero, lifts & streams
    "b256_decode",
    "klein4_vcrn_sheets",
    "rm33_anf_mobius",
    "split_byte_aperture",
    "epoch_inverse_844_encode",
    "epoch_inverse_844_decode",
    "epoch_inverse_844_random_access",
    "golay24_encode",
    "golay24_decode",
    "run_4096_architecture_audit",
    "rx_eac_n",
    "diamorph_horizon_hinge",
    "purify_galois_closure_with_horizon_decimation",
    "verify_modular_null_to_output_lift",
    "audit_dynamic_horizon_binary_carry_and_coupled_tower",
    "seked_rwy_three_modulus_reciprocity",
    "ternary_tetracode_423_decompose",
    "seked_carry_coboundary_and_crt72_code",
    "base_as_h_in_tophat",
    # Face III — Non-inline curvature, flat-view geometry, networks, timing, sightlines & spectral poles
    "purify_direct_contacts_and_non_curvature",
    "verify_nine_harmonic_perspective_laws",
    "verify_continuous_seam_and_hankel_substance_relation",
    "analyze_flat_view_stretch",
    "check_three_landmark_blind_ring",
    "compute_moving_anchor_weight_kernel",
    "compute_neighbor_gap_equipoise",
    "compute_cauchy_binet_hankel",
    "audit_spectral_seam_thiele_discriminant",
    "verify_shear_zero_gamma_bridge",
    "check_topography_necessity",
    "audit_anti_topography_principle",
    "hodge_helmholtz_graph_solve",
    "bounded_graph_faults",
    "sparse_cographic_fault_decode",
    "functional_carry_solve",
    "cayley_so3_rational",
    "nonabelian_graph_holonomy",
    "base_shear_circulation_and_divisor_inverse",
    "audit_floor_quotient_blind_trichotomy_eq74",
    "invert_base_shear_eq75",
    "dirichlet_greens_carry_kernel",
    "quotient_interval_reconstruct",
    "analyze_timing_and_jitter_differentials",
    "stabilize_delayed_feedback_not_flush",
    "egyptian_aha_inline",
    "projective_mobius_aha",
    "thiele_rational_aha",
    "homogeneous_power_aha",
    "tropical_minplus_crease_roots",
    "visual_spatial_qec_scene",
    "collatz_visual_spatial_scene",
    "moments_to_jacobi_chain",
    "jacobi_bond_flux_sexton",
    "spectral_sturm_pade_thiele_bridge",
    # Face IV — Closure, calibration duality, auto-routing & unfolding
    "cowork_auto_pipeline",
    "reveal_from_nots_and_nts",
    "not_nt_galois_self_closure_audit",
    "calibration_not_not_and_period_six_bridge",
    "cyclotomic_shunts_and_blind_modes",
    "type_free_bilinear_trace_calibration",
    "reciprocal_andnot_twill_and_boundary_schur",
    "verify_six_domain_witnesses",
    "run_gut13_mismeaning_translator",
    "enumerate_s7_f2_vs_q_dichotomy",
    # Workbench intuitive API
    "InspectionReport",
    "inspect",
    "compare",
    "solve",
    "causal_effect",
    "protect_weights",
    "heal_weights",
    "scan_safetensors",
    "audit_safetensors_weights",
    "check_interval",
    "generate_report",
    "make_report_httpd",
    "serve_report_http",
    "stream_table_audit",
    "showcase_plain_summary",
    # Cross-disk Mathematical Frontiers
    "simplicial_hodge_and_torsion",
    "persistent_homology_Q",
    "audit_quantum_stabilizer",
    "graph_tutte_polynomial",
    "tropical_max_cycle_mean",
    "lll_reduce_Z",
    "hensel_lift_root",
    "discover_minimal_recurrence_Q",
    "faddeev_leverrier_inertia_Q",
    "congruence_obstruction_transfer",
    "gram_loop_phase_coherence",
    "equicorrelation_blindness_audit",
    "v4_klein_projector_syzygy",
    "collatz_pure_order_inversions",
    "collatz_2adic_valuation_inverse",
    # Unbounded Nonsymmetric Tessellation (UT0-UT8) & Implicatory Cartography
    "RawLeaf",
    "RawNode",
    "ChordRecord",
    "raw_eval",
    "terminal_chord",
    "verify_root_telescoping",
    "check_delayed_observation_congruence",
    "compare_reassociation_chords",
    "trace_unbounded_self_feedback",
    "h_inf_rankfree",
    "audit_rankfree_bit_chart_ut6_ut7",
    "audit_cylinder_tower_ut6",
    "audit_spectral_gap_ut8b",
    "enumerate_reassociation_fan_ut3",
    "check_early_collapse_trap",
    "audit_typed_interpretation_atlas",
    "audit_asymmetric_window_resolution",
    "audit_open_mway_interference_striping",
    "audit_unbounded_tessellation_and_cartography",
    "detect_downstream_consensus_mirage",
    "audit_reflexive_echo_drift",
    "audit_falsifier_non_vacuity",
    "audit_anti_hall_of_mirrors",
    "audit_operating_operators",
    "audit_real_data_early_collapse",
    "audit_user_reflexive_drift",
    # Pure Bitspace Algebra, Emergent Mersenne, Coprime-Phase, Layout Separation, RRNS CRT & Self-Audit
    "alignment_absorbs_carry",
    "audit_bitspace_playdough",
    "audit_layout_vs_value_middle",
    "audit_self_consistency_fixed_point",
    "classify_binary_operator",
    "continuous_delta_stream",
    "coprime_phase_dissolve",
    "dynamic_h_syndrome",
    "dynamic_secded_decode",
    "dynamic_secded_encode",
    "eac_add",
    "emergent_mersenne_localize",
    "emergent_mersenne_tessellate",
    "emergent_mersenne_width",
    "is_brent_repunit",
    "live_lean_theorem_inventory",
    "rrns_crt_membrane",
    "self_audit_package",
    "universal_crossing_lens",
    "walsh_hadamard_exact_Z",
]


if __name__ == "__main__":
    raise SystemExit(main())
