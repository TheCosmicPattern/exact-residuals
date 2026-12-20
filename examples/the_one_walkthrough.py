#!/usr/bin/env python3
"""Executable examples of the Relative Perspectives Python interface.

Run directly with zero external dependencies (identical under `python3 -B` and `python3 -B -O`):
    python3 -B -O examples/the_one_walkthrough.py
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import relative_perspectives as rp  # noqa: E402
from relative_perspectives import (  # noqa: E402
    BF16SecdedInplace, BoundedContextEngine, CarrierKind,
    CertifiedCompletionEngine, ClosureEngine, ExactDotF40,
    GF16ZeroByteECC, GapNotSpaceCodec, InformationAndCausationEngine,
    JewelGemvEngine, MersenneTessLocalizer, ObservationPacket, PRCTWhole,
    Persistence, SafetensorsBinaryScanner, SubstrateWitness4Polarity,
    Wind13Codec, analyze, audit_carrier_bias, causal_effect, check_interval,
    compare, dissolve_collatz_operators, inspect, protect_weights,
    scope_enlargement_audit, showcase, solve, solve_diophantine_Z,
)


def _check(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def _banner(title: str) -> None:
    print()
    print(f"=== {title} ===")


def main() -> int:
    print("EXACT RESIDUALS (`exact_residuals` / `relative_perspectives`) — End-to-End Walkthrough")
    print("Zero external dependencies | Plain-English diagnostics backed by exact Z/Q & Lean 4 proofs")

    # 0. Intuitive Everyday Entrypoints (solve, inspect, causal_effect, compare, protect_weights)
    _banner("0. Everyday Plain-English Workbench")
    s_tor = solve("2x + 4y = 1; 6y = 6")
    _check(s_tor["answer"]["solvable_over_Q"] and not s_tor["answer"]["solvable_over_Z"], "solve torsion failed")
    print(f"solve('2x+4y=1;6y=6') -> {s_tor['headline']}")
    simpson_rows = (
        [{"z": 0, "x": 1, "y": 1}] * 24 + [{"z": 0, "x": 1, "y": 0}] * 6
        + [{"z": 0, "x": 0, "y": 1}] * 9 + [{"z": 0, "x": 0, "y": 0}] * 1
        + [{"z": 1, "x": 1, "y": 1}] * 3 + [{"z": 1, "x": 1, "y": 0}] * 7
        + [{"z": 1, "x": 0, "y": 1}] * 12 + [{"z": 1, "x": 0, "y": 0}] * 18
    )
    cz = causal_effect(simpson_rows, "x", "y")
    gaps = cz["details"]["best"]
    _check(gaps["obs_diff"] == Fraction(3, 20) and gaps["do_diff"] == Fraction(-1, 10),
           "expected the pooled gap to reverse under the common stratum weights")
    print(f"causal_effect(rows)     -> {cz['headline']}")
    # Keep every treatment and outcome. With z=x, neither stratum contains both groups.
    separated = causal_effect([dict(row, z=row["x"]) for row in simpson_rows], "x", "y")
    _check(separated["details"]["best"]["obs_diff"] == gaps["obs_diff"] and
           separated["answer"]["causal_do_treat_vs_ctrl"] is None,
           "the pooled comparison survives but the adjusted one is unavailable")
    print(f"same outcomes, z=x      -> {separated['headline']}")
    iv_rep = check_interval("1001/1000", "1/100", 1)
    _check(iv_rep["answer"]["truncation_misleads"], "interval trap check failed")
    print(f"check_interval(1.001)   -> {iv_rep['headline']}")
    pw_rep = protect_weights([0.99609375, 1.0, 1.125, -1.0] * 4)
    _check(pw_rep["answer"]["wind13_bit_exact"], "protect_weights failed")
    print(f"protect_weights(16)     -> {pw_rep['headline']}")
    zero_block = [0] * 16
    for partner, expected_first in [(0, 0), (12, 3)]:
        encoded = protect_weights(zero_block, partner_values=[partner], u16_words=True)
        _check(encoded["details"]["secded_block16"][0] == expected_first,
               "the first word must carry the checks for the supplied partner")
        print(f"Raw first word 0x0000, partner starts at 0x{partner:04x}: "
              f"encoded first word 0x{expected_first:04x}")
    cmp_rep = compare(b"CLEAN_BUFFER_2026", b"CLExN_BUFFER_20y6")
    _check(cmp_rep["answer"]["differing_offsets"] == [3, 15], "compare bytes failed")
    print(f"compare(bytes)          -> {cmp_rep['headline']}")

    # 1. Unified Packet Algebra (FOR + AFT + UN == WHOLE, FOR ^ AFT ^ UN == WHOLE)
    _banner("1. Unified ObservationPacket Double-Entry Law")
    pkt_add = ObservationPacket(
        whole=Fraction(23, 7),
        view_for=Fraction(3),
        lift_aft=Fraction(0),
        residual_un=Fraction(2, 7),
        carrier_kind=CarrierKind.ORDERED,
        persistence=Persistence.REPAIRABLE,
        recomposed_exact=True,
        minimal_discriminator="Remainder 2/7 survives integer quotient 3",
        provenance="walkthrough.additive",
        algebra_law="additive",
    )
    pkt_xor = ObservationPacket(
        whole=0xCA,
        view_for=0x37,
        lift_aft=0x51,
        residual_un=0xCA ^ 0x37 ^ 0x51,
        carrier_kind=CarrierKind.PARITY,
        persistence=Persistence.DISPLACEABLE,
        recomposed_exact=True,
        minimal_discriminator="XOR-sum residual closes 8-lane parity check",
        provenance="walkthrough.xor",
        algebra_law="xor",
    )
    _check(pkt_add.verify_double_entry(), "Additive double-entry invariant failed")
    _check(pkt_xor.verify_double_entry(), "XOR double-entry invariant failed")
    print(f"Additive packet : {pkt_add.to_dict()['whole']} = {pkt_add.to_dict()['FOR_view']} + {pkt_add.to_dict()['UN_residual']}")
    print(f"XOR packet      : 0x{pkt_xor.whole:02X} = 0x{pkt_xor.view_for:02X} ^ 0x{pkt_xor.lift_aft:02X} ^ 0x{pkt_xor.residual_un:02X}")

    # 2. Silicon Carrier-Bias Gate & Wind13 Exponent-Preserving Lattice
    _banner("2. Silicon Carrier-Bias Gate & Wind13 vs. Hamming [7,4,3]")
    bias = audit_carrier_bias()
    _check(bias["all_exact"], "Carrier bias audit failed")
    _check(bias["recommended_carrier"] == CarrierKind.ORDERED, "Expected ORDERED carrier")
    tok = Wind13Codec.encode_u16(0x3F95)
    rel_err = Wind13Codec.relative_error(0x3F95)
    print(f"Ordered BF16 cliff (0x7F -> 0x80) : {bias['cliff_jump_0x7F_to_0x80_hamming_bits']} Hamming bit flips")
    print(f"Sample exponent-bit flip error    : {bias['max_exponent_flip_error']} (relative for nonzero values, absolute at zero)")
    print(f"Max Wind13 relative error         : {bias['max_wind13_rel_error']}")
    print(f"Wind13(0x3F95) token={tok}, rel_err={rel_err}")

    # 3. RS(15,11) over GF(16) on nibble arrays (up to 2 nibble errors corrected; 1 triple error shown flagged)
    _banner("3. RS(15,11) over GF(16)")
    msg11 = [1, 4, 9, 2, 15, 7, 0, 12, 5, 11, 3]
    cw15 = GF16ZeroByteECC.encode_11_into_15_nibbles(msg11)
    bad2 = list(cw15)
    bad2[2] ^= 0xA
    bad2[13] ^= 0x5
    dec2 = GF16ZeroByteECC.decode_15(bad2)
    _check(dec2["status"] == "CORRECTED_2" and list(dec2["data"]) == msg11, "GF16 2-error recovery failed")
    bad3 = list(bad2)
    bad3[7] ^= 0x9
    dec3 = GF16ZeroByteECC.decode_15(bad3)
    _check(dec3["status"] == "UNCORRECTABLE", "GF16 triple error should be flagged here")
    print(f"2-nibble fault decode : {dec2['status']} -> exact payload match={list(dec2['data']) == msg11}")
    print(f"3-nibble error (beyond radius; flagged) : {dec3['status']}")

    # 4. Monotone GapNotSpace Codec & Mersenne-61 Associative Range-Bisection Localizer
    _banner("4. GapNotSpace Codec & Mersenne-61 Associative Localizer")
    offsets = (10, 11, 15, 22, 30)
    pkt_gap = GapNotSpaceCodec.encode(offsets)
    _check(GapNotSpaceCodec.decode(pkt_gap) == offsets, "GapNotSpace roundtrip failed")
    raw_msg = b"RELATIVE_PERSPECTIVES_THE_ONE_2026"
    tampered = bytearray(raw_msg)
    tampered[5] ^= 0x04
    tampered[24] ^= 0x10
    loc = MersenneTessLocalizer.localize_tamper(raw_msg, bytes(tampered))
    _check(loc["tamper_indices"] == (5, 24), "Mersenne-61 tamper localization mismatch")
    print(f"GapNotSpace : base={pkt_gap['base']}, gaps={pkt_gap['gaps']}, excluded_voids={pkt_gap['excluded_void_count']}")
    print(f"Mersenne-61 : given clean copy, localized differing byte indices {loc['tamper_indices']}")

    # 5. ExactDotF40 Carry-Save + Signed Tail Trit & Certified Early Exit
    _banner("5. ExactDotF40 Tail Trit & Certified Early Exit")
    dot = ExactDotF40.dot_exact([1, 2, 3], [Fraction(1, 2), Fraction(1, 3), Fraction(1, 4)], quantum=Fraction(1, 8))
    ee_yes = ExactDotF40.certified_early_exit([1, 1, 1, 1], [1, 1, 0, 0], threshold=5, prefix_len=2)
    ee_no = ExactDotF40.certified_early_exit([1, 1, 10, 10], [1, 1, 1, 1], threshold=5, prefix_len=2)
    _check(dot["exact"] == Fraction(23, 12) and dot["tail_trit"] == 1, "ExactDotF40 mismatch")
    _check(ee_yes["pruned"] and ee_yes["certificate_sound"], "Certified early exit should prune")
    _check((not ee_no["pruned"]) and ee_no["certificate_sound"], "Tight envelope must not prune")
    print(f"Dot exact={dot['exact']}, approx={dot['approx_quantum']}, residual={dot['tail_residual']} (trit={dot['tail_trit']})")
    print(f"Early-exit soundness  : pruned={ee_yes['pruned']} | tight_kept={not ee_no['pruned']}")

    # 6. Four-Face Bounded Context Attention Engine
    _banner("6. Four-Face Bounded Context Attention Engine")
    bce = BoundedContextEngine.audit_end_to_end()
    _check(bce["all_exact"], "BoundedContextEngine audit failed")
    print(
        f"Face I Ambient contrast : hub={bce['face1_ambient_contrast']['contrast_hub_score']} "
        f"vs. needle={bce['face1_ambient_contrast']['contrast_needle_score']}"
    )
    print(f"Face II EpochInverse    : ratio={bce['face2_epoch_inverse']['byte_overhead_ratio']} (lossless={bce['face2_epoch_inverse']['lossless_roundtrip']})")
    print(
        f"Face III WAY-RoPE       : with_chi={bce['face3_way_rope_chirality']['with_chi_score']} "
        f"vs. without_chi={bce['face3_way_rope_chirality']['without_chi_score']}"
    )
    print(
        f"Face IV Mean-shift D_j  : cascade_eviction_max_err={bce['face4_mean_shift_eviction']['cascade_eviction_max_err']} "
        f"(needle_preserved={bce['face4_mean_shift_eviction']['needle_preserved']})"
    )

    # 7. Hardware & Silicon Production Engines (Wind13 Row Pack, BF16 SECDED, Jewel GEMV, Safetensors, FRACTURE)
    _banner("7. Hardware & Silicon Engines")
    w_row = [0x3F80, 0x3FC0, 0x4000, 0x4040, 0xBF80]
    w_packed = Wind13Codec.pack_row(w_row)
    _check(Wind13Codec.unpack_row(w_packed, len(w_row)) == tuple(w_row), "Wind13 row roundtrip failed")
    secded = BF16SecdedInplace.verify_560_triples_and_crc_twin()
    jewel = JewelGemvEngine.gemv_certified_interval([[0x3F80, 0x4000], [0x3F00, 0x3F80]], [1, 2])
    tied = JewelGemvEngine.gemv_certified_interval([[0x3F80, 0x3F80], [0x3F80, 0x3F80]], [1, 2])
    _check(jewel["exact_rows"] == (5, Fraction(5, 2)) and jewel["early_exited"]
           and jewel["cells_visited"] == 1 and jewel["total_nonzero_cells"] == 4,
           "scores 5 and 5/2 should separate on the first tier")
    _check(tied["exact_rows"] == (3, 3) and tied["winner_row"] == 0
           and not tied["early_exited"] and tied["cells_visited"] == 4,
           "a tied maximum keeps both scores through the last tier")
    sf_buf = SafetensorsBinaryScanner.build_synthetic_safetensors([("attn.w", (2, 2), "BF16", bytes(8))])
    sf_hit = SafetensorsBinaryScanner.locate(sf_buf, "attn.w")
    fg = SubstrateWitness4Polarity.fracture_decode_guard([1, 2, 1, 2, 1, 2], [5, 10, 2, 1])
    _check(secded["all_exact"] and jewel["winner_matches_exact"] and sf_hit["found"] and fg["fractured"], "Silicon check failed")
    print(f"Wind13 row ({len(w_row)} w -> {len(w_packed)}B) | SECDED triples={secded['triple_words_detected']} | Jewel winner={jewel['winner_row']}")
    print("Scores 5 and 5/2 separate after 1 of 4 terms. Scores 3 and 3 use all 4; row 0 wins the tie.")
    print("Both runs form all four products before the tier scan. The counts measure additions in that scan.")
    print(f"Safetensors tw_walk     : found={sf_hit['found']} shape={sf_hit['shape']} | FRACTURE loop-escape chosen={fg['chosen']}")

    # 8. AXIOMS Bridges (CertifiedInterval, SNF Torsion, Simpson Causal do, Scope Enlargement)
    _banner("8. AXIOMS Bridges (Z/Q Completion, Torsion & Causation)")
    ci_twin = CertifiedCompletionEngine.verify_certified_interval_failing_twin()
    snf = solve_diophantine_Z([[2, 4], [0, 6]], [1, 6])
    simpson = {
        (0, 1, 1): 24, (0, 1, 0): 6, (0, 0, 1): 9, (0, 0, 0): 1,
        (1, 1, 1): 3, (1, 1, 0): 7, (1, 0, 1): 12, (1, 0, 0): 18,
    }
    do_x1 = InformationAndCausationEngine.structural_causal_do_intervention(simpson, 1, 1)
    sea = scope_enlargement_audit([{"k": 1, "y": 10}], [{"k": 1, "y": 10}, {"k": 1, "y": 99}], "k", "y")
    _check(ci_twin["separates_sound_from_truncated"] and (not snf["solvable"]) and sea["enlargement_breaks_determination"], "AXIOMS check failed")
    print(f"CertifiedInterval twin  : separated={ci_twin['separates_sound_from_truncated']} | SNF torsion_mod={snf['torsion_modulus']}")
    print(f"Simpson do-calculus     : P(y|x)={do_x1['obs_P_y_given_x']} vs P(y|do(x))={do_x1['do_P_y_given_do_x']} | Scope break={sea['enlargement_breaks_determination']}")

    # 9. Collatz Operators Dissolved + ClosureEngine.close + Unified analyze()
    _banner("9. Collatz Operators Dissolved & Unified ClosureEngine")
    col = dissolve_collatz_operators(modulus=24)
    _check(col["all_exact"] and col["zero_external_deps"], "Collatz dissolution failed")
    for payload_label, payload in (
        ("equation", "x + 1/7*x = 19"),
        ("graph", [(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)]),
        ("collatz", "collatz"),
    ):
        res = analyze(payload)
        _check(res["packet"]["double_entry_verified"], f"analyze({payload_label}) double entry failed")
        print(
            f"analyze({payload_label:<8s}) -> modality={res['modality']:<18s} "
            f"carrier={res['carrier_kind']:<7s} persistence={res['persistence']}"
        )

    chain = ClosureEngine.close({"b16_words": [0x3F80, 0x3FC0, 0x4000, 0x4040]})
    _check(chain["rounds"] == 2 and chain["converged"], "ClosureEngine.close failed")
    g_repair = ClosureEngine.close([(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)])
    _check([t["modality"] for t in g_repair["trace"]] == ["graph_holonomy", "cographic_fault_repair"], "Graph cographic repair chain failed")
    g_lbl = inspect([("NYC", "BOS", 3), ("BOS", "DC", 7), ("NYC", "DC", 15)])
    _check([h["fault_edge_labels"] for h in g_lbl["answer"]["minimum_repairs"]] == [["NYC->BOS"], ["BOS->DC"], ["NYC->DC"]], "Labeled graph localization failed")
    tbl = ClosureEngine.transition_table()
    _check(len(tbl) == 10, "ClosureEngine.transition_table should declare 10 edges")
    j_chain = inspect({"J": [[1, 0], [0, 1]]}, close=True)
    _check(j_chain["answer"]["chain_modalities"] == ["flat_view_stretch", "anti_topography_gate"], "Flat-view chain failed")
    unfold_res = PRCTWhole.unfold("x + 1/7*x = 19")
    _check(unfold_res["fixpoint_reached"], "PRCTWhole.unfold failed")
    print(f"ClosureEngine.table     : {len(tbl)} declared relation edges")
    print(f"ClosureEngine.close     : rounds={chain['rounds']}, chain={[t['modality'] for t in chain['trace']]}")
    print(f"Cross-Face J chain      : {j_chain['answer']['chain_modalities']} -> {j_chain['headline']}")
    print(f"Cographic graph repair  : {[t['modality'] for t in g_repair['trace']]} | triangle alternatives={[h['fault_edge_labels'] for h in g_lbl['answer']['minimum_repairs']]}")
    print(f"PRCTWhole.unfold        : rounds={unfold_res['rounds_executed']}, fixpoint={unfold_res['fixpoint_reached']}")

    # 10. Adaptive Domain Terminology & Cross-Domain Concept Map
    _banner("10. Adaptive Domain Lens & Cross-Domain Concept Map")
    dm = rp.map_domains("remainder_un")
    un_doms = dm["matched_concepts"][0]["domains"]
    _check(len(rp.map_domains()["concepts"]) == 23 and len(un_doms) == 7, "Cross-domain concept map failed")
    pw_prct = pw_rep.in_domain("prct")
    pw_phys = pw_rep.in_domain("physics")
    _check(pw_prct["answer"] == pw_rep["answer"] == pw_phys["answer"], "Domain switch altered exact answer")
    print(f"Auto domain (`weights`) : {pw_rep['domain']} -> {pw_rep['domain_view']['balance_labeled']}")
    print(f"Same truth (`prct`)     : {pw_prct['domain']} -> {pw_prct['domain_view']['balance_labeled']}")
    print(f"Same truth (`physics`)  : {pw_phys['domain']} -> {pw_phys['domain_view']['balance_labeled']}")
    print(f"Cross-domain `UN`       : ML={un_doms['ml']} | Data={un_doms['data']} | Signal={un_doms['signal']}")

    # 11. Pure Bitspace Playdough, Vision Phase/Layout, RRNS CRT & Live AST Self-Audit
    _banner("11. Bitspace Playdough & Live Package Self-Audit")
    sa = rp.self_audit_package()
    bs = rp.audit_bitspace_playdough()
    _check(sa["all_exact"] and bs["all_exact"], "Bitspace playdough or live self-audit failed")
    cls_add = rp.classify_binary_operator(lambda a, b: a + b, width=4)
    cls_mul = rp.classify_binary_operator(lambda a, b: a * b, width=4)
    print(f"16-op crossing lens     : ADD -> code4={cls_add['code4']} ({cls_add['exact_formula']}) | MUL -> in_span={cls_mul['in_crossing_span']}")
    print(f"Live AST self-audit     : all_exact={sa['all_exact']} ({sa['discovered_suite_count']} suites, {sa['lean_inventory']['theorem_count']} Lean 4 theorems, static_prose_gone={sa['static_method_prose_eliminated']})")

    # 12. Full Showcase Gate (+ Lean 4 & Local Web Explorer CLI Notes)
    _banner("12. Unified Maximum-Potential Showcase")
    sc = showcase()
    _check(sc["all_exact"], "showcase() failed")
    print(f"ALL_EXACT={sc['all_exact']} | Unified modalities={len(sc['unified_analyze_samples'])}")
    print(f"Formal kernel check     : python3 -B -O -m relative_perspectives verify ({sa['discovered_suite_count']} suites + {sa['lean_inventory']['theorem_count']} Lean 4 theorems)")
    print("Interactive web UI      : python3 -B -O -m relative_perspectives report --serve")
    print("Cross-domain map CLI    : python3 -B -O -m relative_perspectives report --map")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
