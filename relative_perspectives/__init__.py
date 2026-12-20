"""Exact Residuals (`exact_residuals` / `relative_perspectives`) — Zero-Dependency Exact Z/Q Engine.

Everyday high-level workflow (zero external dependencies):
  * `inspect(target)`      — Inspect any CSV/JSON/.safetensors file, equations, edges, floats, or bytes
  * `compare(left, right)` — Audit table rule drift or locate exact differing binary byte offsets
  * `solve(problem)`       — Solve linear/scalar systems over both Q and Z (exposing mod-d torsion)
  * `causal_effect(...)`   — Detect Simpson reversals & compute exact backdoor P(Y | do(X))
  * `protect_weights(...)` — Check Wind13 packing of BF16 words and demonstrate in-place repair on a separate block
  * `generate_report(...)` — Emit standalone interactive HTML explorer + diagnostics
  * `verify_all()`         — Run all 101 exact Z/Q verification suites (paired with failing twins)

Lower-level unified engines & modular layers:
  * `analyze` / `ClosureEngine` / `showcase` (`one`)
  * `tessellation` (UT0-UT8 & Implicatory Cartography) | `tables` (I) | `discrete` (II) | `geometry` (III) | `closure` (IV) | `axioms_bridge` | `silicon`
"""
from __future__ import annotations

import importlib
from typing import TYPE_CHECKING, Any, Optional, Sequence

from ._core import (
    DOMAIN_ALIASES,
    PRCTInputError,
    PRCTResourceLimit,
    PRCT_CONCEPT_MAP,
    PRCT_DOMAIN_PROFILES,
    format_balance_for_domain,
    infer_domain,
    lookup_glossary as glossary,
    map_domains,
    normalize_domain_name,
    translate_label,
)

if TYPE_CHECKING:
    from . import axioms_bridge, closure, discrete, ecosystem, geometry, one, silicon, tables, verify, workbench
    from .ecosystem import audit_ecosystem, discover_ecosystem
    from .axioms_bridge import (
        AtLeast,
        AtMost,
        CertifiedCompletionEngine,
        CertifiedInterval,
        InformationAndCausationEngine,
        VOID,
        scope_enlargement_audit,
        smith_normal_form_Z,
        solve_diophantine_Z,
        verify_snf_torsion_failing_twin,
    )
    from .closure import (
        audit_anti_topography_principle as audit_anti_topography,
        check_topography_necessity as check_topography,
    )
    from .tables import (
        audit_and_repair_views,
        minimal_forbidden_partials_nkots,
    )
    from .discrete import (
        collatz_shortcut_ledger,
        dissolve_collatz_operators,
        golay24_encode,
        mod_not_field,
    )
    from .geometry import (
        analyze_flat_view_stretch,
        analyze_timing_and_jitter_differentials,
        hodge_helmholtz_graph_solve,
        invert_base_shear_eq75,
        nonabelian_graph_holonomy,
        bounded_graph_faults,
        sparse_cographic_fault_decode,
        thiele_rational_aha,
    )
    from .one import (
        CarrierKind,
        ClosureEngine,
        ObservationPacket,
        PRCTCarrier,
        PRCTSwissMultitool,
        PRCTWhole,
        Persistence,
        analyze,
        cowork_auto_pipeline as cowork,
        reveal_from_nots_and_nts as unfold,
        showcase,
    )
    from .silicon import (
        BF16SecdedInplace,
        BoundedContextEngine,
        EpochInverse844,
        EpochResonanceContext,
        ExactDotF40,
        GF16ZeroByteECC,
        GapNotSpaceCodec,
        JewelGemvEngine,
        MersenneTessLocalizer,
        SafetensorsBinaryScanner,
        SubstrateWitness4Polarity,
        Wind13Codec,
        audit_carrier_bias,
    )
    from .verify import run_self_test as verify_all
    from .workbench import (
        InspectionReport,
        audit_safetensors_weights,
        capabilities,
        causal_effect,
        check_interval,
        compare,
        generate_report,
        heal_weights,
        inspect,
        make_report_httpd,
        protect_weights,
        scan_safetensors,
        serve_report_http,
        showcase_plain_summary,
        solve,
        stream_table_audit,
    )

_LAZY_SUBMODULES: frozenset[str] = frozenset(
    ("_html_ui", "axioms_bridge", "bitspace", "closure", "discrete", "ecosystem", "frontiers", "geometry", "one", "silicon", "tables", "tessellation", "verify", "workbench")
)

_COMPAT_EXPORT_MODULES: tuple[str, ...] = (
    "one",
    "workbench",
    "bitspace",
    "tessellation",
    "tables",
    "discrete",
    "geometry",
    "closure",
    "axioms_bridge",
    "frontiers",
    "silicon",
    "ecosystem",
    "verify",
    "cli",
    "_core",
)

_LAZY_SYMBOLS: dict[str, tuple[str, str]] = {
    # bitspace (pure-bitwise playdough, emergent Mersenne, visionOS phase/layout, RRNS CRT, self-audit)
    "alignment_absorbs_carry": ("bitspace", "alignment_absorbs_carry"),
    "audit_bitspace_playdough": ("bitspace", "audit_bitspace_playdough"),
    "audit_layout_vs_value_middle": ("bitspace", "audit_layout_vs_value_middle"),
    "audit_self_consistency_fixed_point": ("bitspace", "audit_self_consistency_fixed_point"),
    "classify_binary_operator": ("bitspace", "classify_binary_operator"),
    "continuous_delta_stream": ("bitspace", "continuous_delta_stream"),
    "coprime_phase_dissolve": ("bitspace", "coprime_phase_dissolve"),
    "dynamic_h_syndrome": ("bitspace", "dynamic_h_syndrome"),
    "dynamic_secded_decode": ("bitspace", "dynamic_secded_decode"),
    "dynamic_secded_encode": ("bitspace", "dynamic_secded_encode"),
    "eac_add": ("bitspace", "eac_add"),
    "emergent_mersenne_localize": ("bitspace", "emergent_mersenne_localize"),
    "emergent_mersenne_tessellate": ("bitspace", "emergent_mersenne_tessellate"),
    "emergent_mersenne_width": ("bitspace", "emergent_mersenne_width"),
    "is_brent_repunit": ("bitspace", "is_brent_repunit"),
    "live_lean_theorem_inventory": ("bitspace", "live_lean_theorem_inventory"),
    "rrns_crt_membrane": ("bitspace", "rrns_crt_membrane"),
    "self_audit_package": ("bitspace", "self_audit_package"),
    "universal_crossing_lens": ("bitspace", "universal_crossing_lens"),
    "walsh_hadamard_exact_Z": ("bitspace", "walsh_hadamard_exact_Z"),
    # tessellation (UT0-UT8 & Implicatory Cartography)
    "ChordRecord": ("tessellation", "ChordRecord"),
    "RawLeaf": ("tessellation", "RawLeaf"),
    "RawNode": ("tessellation", "RawNode"),
    "audit_anti_hall_of_mirrors": ("tessellation", "audit_anti_hall_of_mirrors"),
    "audit_asymmetric_window_resolution": ("tessellation", "audit_asymmetric_window_resolution"),
    "audit_cylinder_tower_ut6": ("tessellation", "audit_cylinder_tower_ut6"),
    "audit_falsifier_non_vacuity": ("tessellation", "audit_falsifier_non_vacuity"),
    "audit_open_mway_interference_striping": ("tessellation", "audit_open_mway_interference_striping"),
    "audit_operating_operators": ("tessellation", "audit_operating_operators"),
    "audit_rankfree_bit_chart_ut6_ut7": ("tessellation", "audit_rankfree_bit_chart_ut6_ut7"),
    "audit_real_data_early_collapse": ("tessellation", "audit_real_data_early_collapse"),
    "audit_reflexive_echo_drift": ("tessellation", "audit_reflexive_echo_drift"),
    "audit_spectral_gap_ut8b": ("tessellation", "audit_spectral_gap_ut8b"),
    "audit_typed_interpretation_atlas": ("tessellation", "audit_typed_interpretation_atlas"),
    "audit_unbounded_tessellation_and_cartography": ("tessellation", "audit_unbounded_tessellation_and_cartography"),
    "audit_user_reflexive_drift": ("tessellation", "audit_user_reflexive_drift"),
    "check_delayed_observation_congruence": ("tessellation", "check_delayed_observation_congruence"),
    "check_early_collapse_trap": ("tessellation", "check_early_collapse_trap"),
    "compare_reassociation_chords": ("tessellation", "compare_reassociation_chords"),
    "detect_downstream_consensus_mirage": ("tessellation", "detect_downstream_consensus_mirage"),
    "enumerate_reassociation_fan_ut3": ("tessellation", "enumerate_reassociation_fan_ut3"),
    "h_inf_rankfree": ("tessellation", "h_inf_rankfree"),
    "raw_eval": ("tessellation", "raw_eval"),
    "terminal_chord": ("tessellation", "terminal_chord"),
    "trace_unbounded_self_feedback": ("tessellation", "trace_unbounded_self_feedback"),
    "verify_root_telescoping": ("tessellation", "verify_root_telescoping"),
    # frontiers (cross-disk mathematical findings)
    "audit_quantum_stabilizer": ("frontiers", "audit_quantum_stabilizer"),
    "collatz_2adic_valuation_inverse": ("frontiers", "collatz_2adic_valuation_inverse"),
    "collatz_pure_order_inversions": ("frontiers", "collatz_pure_order_inversions"),
    "congruence_obstruction_transfer": ("frontiers", "congruence_obstruction_transfer"),
    "discover_minimal_recurrence_Q": ("frontiers", "discover_minimal_recurrence_Q"),
    "equicorrelation_blindness_audit": ("frontiers", "equicorrelation_blindness_audit"),
    "faddeev_leverrier_inertia_Q": ("frontiers", "faddeev_leverrier_inertia_Q"),
    "gram_loop_phase_coherence": ("frontiers", "gram_loop_phase_coherence"),
    "graph_tutte_polynomial": ("frontiers", "graph_tutte_polynomial"),
    "hensel_lift_root": ("frontiers", "hensel_lift_root"),
    "lll_reduce_Z": ("frontiers", "lll_reduce_Z"),
    "persistent_homology_Q": ("frontiers", "persistent_homology_Q"),
    "simplicial_hodge_and_torsion": ("frontiers", "simplicial_hodge_and_torsion"),
    "tropical_max_cycle_mean": ("frontiers", "tropical_max_cycle_mean"),
    "v4_klein_projector_syzygy": ("frontiers", "v4_klein_projector_syzygy"),
    # axioms_bridge
    "AtLeast": ("axioms_bridge", "AtLeast"),
    "AtMost": ("axioms_bridge", "AtMost"),
    "CertifiedCompletionEngine": ("axioms_bridge", "CertifiedCompletionEngine"),
    "CertifiedInterval": ("axioms_bridge", "CertifiedInterval"),
    "InformationAndCausationEngine": ("axioms_bridge", "InformationAndCausationEngine"),
    "VOID": ("axioms_bridge", "VOID"),
    "scope_enlargement_audit": ("axioms_bridge", "scope_enlargement_audit"),
    "smith_normal_form_Z": ("axioms_bridge", "smith_normal_form_Z"),
    "solve_diophantine_Z": ("axioms_bridge", "solve_diophantine_Z"),
    "verify_snf_torsion_failing_twin": ("axioms_bridge", "verify_snf_torsion_failing_twin"),
    # closure
    "audit_anti_topography": ("closure", "audit_anti_topography_principle"),
    "check_topography": ("closure", "check_topography_necessity"),
    # tables
    "audit_and_repair_views": ("tables", "audit_and_repair_views"),
    "minimal_forbidden_partials_nkots": ("tables", "minimal_forbidden_partials_nkots"),
    # discrete
    "collatz_shortcut_ledger": ("discrete", "collatz_shortcut_ledger"),
    "dissolve_collatz_operators": ("discrete", "dissolve_collatz_operators"),
    "golay24_encode": ("discrete", "golay24_encode"),
    "mod_not_field": ("discrete", "mod_not_field"),
    # geometry
    "analyze_flat_view_stretch": ("geometry", "analyze_flat_view_stretch"),
    "analyze_timing_and_jitter_differentials": ("geometry", "analyze_timing_and_jitter_differentials"),
    "hodge_helmholtz_graph_solve": ("geometry", "hodge_helmholtz_graph_solve"),
    "invert_base_shear_eq75": ("geometry", "invert_base_shear_eq75"),
    "nonabelian_graph_holonomy": ("geometry", "nonabelian_graph_holonomy"),
    "bounded_graph_faults": ("geometry", "bounded_graph_faults"),
    "sparse_cographic_fault_decode": ("geometry", "sparse_cographic_fault_decode"),
    "thiele_rational_aha": ("geometry", "thiele_rational_aha"),
    # one
    "CarrierKind": ("one", "CarrierKind"),
    "ClosureEngine": ("one", "ClosureEngine"),
    "ObservationPacket": ("one", "ObservationPacket"),
    "PRCTCarrier": ("one", "PRCTCarrier"),
    "PRCTSwissMultitool": ("one", "PRCTSwissMultitool"),
    "PRCTWhole": ("one", "PRCTWhole"),
    "Persistence": ("one", "Persistence"),
    "analyze": ("one", "analyze"),
    "cowork": ("one", "cowork_auto_pipeline"),
    "cowork_auto_pipeline": ("one", "cowork_auto_pipeline"),
    "reveal_from_nots_and_nts": ("one", "reveal_from_nots_and_nts"),
    "unfold": ("one", "reveal_from_nots_and_nts"),
    "showcase": ("one", "showcase"),
    # silicon
    "BF16SecdedInplace": ("silicon", "BF16SecdedInplace"),
    "BoundedContextEngine": ("silicon", "BoundedContextEngine"),
    "EpochInverse844": ("silicon", "EpochInverse844"),
    "EpochResonanceContext": ("silicon", "EpochResonanceContext"),
    "ExactDotF40": ("silicon", "ExactDotF40"),
    "GF16ZeroByteECC": ("silicon", "GF16ZeroByteECC"),
    "GapNotSpaceCodec": ("silicon", "GapNotSpaceCodec"),
    "JewelGemvEngine": ("silicon", "JewelGemvEngine"),
    "MersenneTessLocalizer": ("silicon", "MersenneTessLocalizer"),
    "SafetensorsBinaryScanner": ("silicon", "SafetensorsBinaryScanner"),
    "SubstrateWitness4Polarity": ("silicon", "SubstrateWitness4Polarity"),
    "Wind13Codec": ("silicon", "Wind13Codec"),
    "audit_carrier_bias": ("silicon", "audit_carrier_bias"),
    # ecosystem
    "audit_ecosystem": ("ecosystem", "audit_ecosystem"),
    "discover_ecosystem": ("ecosystem", "discover_ecosystem"),
    # verify
    "verify_all": ("verify", "run_self_test"),
    # workbench
    "InspectionReport": ("workbench", "InspectionReport"),
    "audit_safetensors_weights": ("workbench", "audit_safetensors_weights"),
    "capabilities": ("workbench", "capabilities"),
    "causal_effect": ("workbench", "causal_effect"),
    "check_interval": ("workbench", "check_interval"),
    "compare": ("workbench", "compare"),
    "generate_report": ("workbench", "generate_report"),
    "heal_weights": ("workbench", "heal_weights"),
    "inspect": ("workbench", "inspect"),
    "make_report_httpd": ("workbench", "make_report_httpd"),
    "protect_weights": ("workbench", "protect_weights"),
    "scan_safetensors": ("workbench", "scan_safetensors"),
    "serve_report_http": ("workbench", "serve_report_http"),
    "showcase_plain_summary": ("workbench", "showcase_plain_summary"),
    "solve": ("workbench", "solve"),
    "stream_table_audit": ("workbench", "stream_table_audit"),
}


def __getattr__(name: str) -> Any:
    """Lazily resolve submodules, capability engines, and compatibility symbols."""
    if name in _LAZY_SUBMODULES:
        mod = importlib.import_module(f".{name}", __name__)
        globals()[name] = mod
        return mod
    spec = _LAZY_SYMBOLS.get(name)
    if spec is not None:
        submod, attr = spec
        mod = importlib.import_module(f".{submod}", __name__)
        val = getattr(mod, attr)
        globals()[name] = val
        return val
    if not name.startswith("_"):
        for submod in _COMPAT_EXPORT_MODULES:
            mod = importlib.import_module(f".{submod}", __name__)
            if name in getattr(mod, "__all__", ()):
                val = getattr(mod, name)
                globals()[name] = val
                return val
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))


def cli_main(argv: Optional[Sequence[str]] = None) -> int:
    """Lazy CLI entrypoint avoiding eager submodule import before `-m relative_perspectives.cli`."""
    from .cli import main

    return main(argv)


__version__ = "2.2.0"

# Concise curated top-level surface; legacy/helper symbols remain importable via __getattr__
__all__ = [
    "__version__",
    # Everyday entrypoints & discovery
    "capabilities",
    "inspect",
    "compare",
    "solve",
    "causal_effect",
    "check_interval",
    "stream_table_audit",
    "protect_weights",
    "heal_weights",
    "scan_safetensors",
    "audit_safetensors_weights",
    "generate_report",
    "serve_report_http",
    "map_domains",
    "discover_ecosystem",
    "audit_ecosystem",
    "ecosystem",
    "verify_all",
    "InspectionReport",
    # Core algebraic, graph, spectral & discrete solvers
    "analyze",
    "ClosureEngine",
    "ObservationPacket",
    "CarrierKind",
    "Persistence",
    "CertifiedInterval",
    "smith_normal_form_Z",
    "solve_diophantine_Z",
    "InformationAndCausationEngine",
    "scope_enlargement_audit",
    "audit_and_repair_views",
    "hodge_helmholtz_graph_solve",
    "bounded_graph_faults",
    "sparse_cographic_fault_decode",
    "thiele_rational_aha",
    "invert_base_shear_eq75",
    "analyze_flat_view_stretch",
    "analyze_timing_and_jitter_differentials",
    "dissolve_collatz_operators",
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
    # Unbounded nonsymmetric tessellation (UT0-UT8) & implicatory cartography (Q160)
    "RawLeaf",
    "RawNode",
    "ChordRecord",
    "deviation_word",
    "h_inf_rankfree",
    "h_inf_window",
    "terminal_chord",
    "verify_root_telescoping",
    "check_delayed_observation_congruence",
    "check_early_collapse_trap",
    "compare_reassociation_chords",
    "enumerate_reassociation_fan_ut3",
    "trace_unbounded_self_feedback",
    "audit_rankfree_bit_chart_ut6_ut7",
    "audit_cylinder_tower_ut6",
    "audit_spectral_gap_ut8b",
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
    # Pure bitspace algebra, emergent Mersenne, visionOS phase/layout, RRNS CRT & self-audit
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
    # Hardware / ML compression & ECC
    "Wind13Codec",
    "BF16SecdedInplace",
    "GF16ZeroByteECC",
    "JewelGemvEngine",
    "MersenneTessLocalizer",
    "SafetensorsBinaryScanner",
    # Multi-blade orchestrator & domain submodules
    "PRCTSwissMultitool",
    "workbench",
    "bitspace",
    "one",
    "tables",
    "discrete",
    "geometry",
    "closure",
    "tessellation",
    "axioms_bridge",
    "frontiers",
    "silicon",
    "verify",
    "cli_main",
    "PRCTInputError",
    "PRCTResourceLimit",
]
