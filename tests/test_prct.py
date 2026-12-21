"""Zero-dependency stdlib unit test suite for unified Relative Perspectives (`THE ONE`)."""
from __future__ import annotations

from fractions import Fraction
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import PRCT_TOOL_a1  # noqa: E402
import relative_perspectives as rp  # noqa: E402
from relative_perspectives import (  # noqa: E402
    BF16SecdedInplace, BoundedContextEngine, CarrierKind,
    CertifiedCompletionEngine, ClosureEngine, ExactDotF40,
    GF16ZeroByteECC, GapNotSpaceCodec, InformationAndCausationEngine,
    JewelGemvEngine, MersenneTessLocalizer, ObservationPacket, Persistence,
    SafetensorsBinaryScanner, SubstrateWitness4Polarity, Wind13Codec,
    analyze, audit_carrier_bias, causal_effect, check_interval, compare,
    dissolve_collatz_operators, generate_report, heal_weights, infer_domain, inspect,
    make_report_httpd, map_domains, mod_not_field, protect_weights, scan_safetensors,
    scope_enlargement_audit, showcase, showcase_plain_summary, solve,
    solve_diophantine_Z, stream_table_audit, verify_snf_torsion_failing_twin,
)


class TestRelativePerspectivesUnified(unittest.TestCase):
    """Executable comparisons for the unified package and its public entry points."""

    def test_visible_camera_evidence(self):
        scene = rp.visual_spatial_qec_scene
        for count in (4, 5, 6):
            for index in range(count):
                result = scene(baselines=range(count), occluded_views=[], single_eye_fault=(0, index, 2))
                first = result["out_in_and_multipointal_reconstructions"][0]
                self.assertEqual(first["repaired_camera"], index)
                self.assertTrue(result["all_points_recovered_exact"])
                self.assertEqual(result["in_out_projections"][1]["occluded_cameras"], ())
        three = scene(baselines=(0, 1, 3), single_eye_fault=(0, 0, 2))
        point = three["out_in_and_multipointal_reconstructions"][0]
        self.assertIsNotNone(point["binocular_01_XYZ"])
        self.assertIsNone(point["multipointal_XYZ"])
        self.assertEqual(point["multipointal_convergence"], "INCONSISTENT_VIEWS")
        two = scene(baselines=(0, 1, 3), occluded_views=[(0, 2)], saccade_shift=(2, -6))
        point = two["out_in_and_multipointal_reconstructions"][0]
        self.assertEqual(point["multipointal_qec_status"], "TWO_VIEWS_NO_TRIPLE_CHECK")
        self.assertTrue(point["exact_match_true_XYZ"])
        move = two["accommodation_and_saccade"]
        self.assertFalse(move["saccade_projection_defined"])
        self.assertIsNone(move["saccade_depth_exact"])
        self.assertIsNone(move["saccade_epipolar_syndrome_zero"])

    def test_bf16_boundary_words_and_separate_repair(self):
        from relative_perspectives.silicon import _fraction_to_bf16_u16
        from relative_perspectives.workbench import audit_safetensors_weights
        from tempfile import TemporaryDirectory

        step = Fraction(1, 1 << 133)
        for sign, flag in [(1, 0), (-1, 0x8000)]:
            for count in range(128):
                self.assertEqual(_fraction_to_bf16_u16(sign * count * step),
                                 (flag | count) if count else 0)
                halfway = sign * (count + Fraction(1, 2)) * step
                self.assertEqual(_fraction_to_bf16_u16(halfway), flag | (count + count % 2))
            self.assertEqual(_fraction_to_bf16_u16(sign * (Fraction(511, 2) * (1 << 120))),
                             flag | 0x7F7F)

        words = (0x7F80, 0xFF80, 0x7FC3, 0xFF81)
        packed = Wind13Codec.pack_row(words)
        self.assertEqual(Wind13Codec.unpack_row(packed, len(words)), words)
        report = protect_weights(words, u16_words=True)
        self.assertIsNone(report["answer"]["max_quantization_rel_err"])
        self.assertEqual(report["answer"]["finite_quantization_count"], 0)
        with TemporaryDirectory() as temp:
            path = Path(temp, "special.safetensors")
            data = b"".join(w.to_bytes(2, "little") for w in words)
            path.write_bytes(SafetensorsBinaryScanner.build_synthetic_safetensors([("w", (1, 4), "BF16", data)]))
            for full in (False, True):
                audit = audit_safetensors_weights(path, full_tensor=full)["answer"]
                self.assertEqual((audit["sampled_raw_bytes"], audit["sampled_wind13_bytes"]), (8, 8))
                self.assertTrue(audit["wind13_bit_exact"])

        for partner, expected in [(0, 0), (12, 3)]:
            report = protect_weights([0] * 32, partner_values=[partner], u16_words=True)
            self.assertEqual(report["details"]["secded_block16"][0], expected)
            self.assertEqual(report["answer"]["secded_sampled_words"], 16)
            self.assertEqual(report["answer"]["secded_changed_words"],
                             sum(w != 0 for w in report["details"]["secded_block16"]))
            self.assertTrue(report["packet"]["recomposed_exact"])

    def test_weight_audit_separates_tier_order_and_fault_repair(self):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from relative_perspectives.workbench import audit_safetensors_weights

        low, high = 0x0001, 0x7F81
        first, second = (low, high, low, high), (high, low, high, low)
        self.assertNotEqual(first, second)
        self.assertEqual(Wind13Codec.partition_exponent_tiers(first),
                         Wind13Codec.partition_exponent_tiers(second))
        with TemporaryDirectory() as temp:
            path = Path(temp, "two-tiers.safetensors")
            data = b"".join(w.to_bytes(2, "little") for w in first)
            path.write_bytes(SafetensorsBinaryScanner.build_synthetic_safetensors([("w", (1, 4), "BF16", data)]))
            for full in (False, True):
                answer = audit_safetensors_weights(path, full_tensor=full)["answer"]
                self.assertTrue(answer["tier_reordering_required"])
                self.assertEqual(answer["secded_sampled_words"], 4)
                self.assertTrue(answer["wind13_bit_exact"])
            false_repair = {"status": "REPAIRED", "healed": (0,) * 16}
            with patch.object(BF16SecdedInplace, "heal_block", return_value=false_repair):
                for report in (audit_safetensors_weights(path), protect_weights(first, u16_words=True)):
                    self.assertTrue(report["answer"]["wind13_bit_exact"])
                    self.assertFalse(report["answer"]["secded_repair_matches_encoded"])
                    self.assertFalse(report["packet"]["recomposed_exact"])
                    self.assertEqual(report["packet"]["persistence"], "INCOMPATIBLE")

    def test_rendered_comparisons(self):
        from tempfile import TemporaryDirectory
        from relative_perspectives._html_ui import render_explorer_html

        chrome = shutil.which("google-chrome") or shutil.which("chromium")
        if not chrome:
            mac = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
            if not mac.is_file():
                self.skipTest("Chrome or Chromium needed to exercise the generated page")
            chrome = str(mac)
        html = render_explorer_html(user_section_html="", trace_json_safe="{}", active_domain_json='"ml"')
        checks = """<script>
        const elem = id => document.getElementById(id);
        const checks = [];
        function enter(id, value) {
          elem(id).value = value;
          elem(id).dispatchEvent(new Event('input'));
        }
        const graph = elem('g_edges').value;
        for (const edges of [graph, graph.split(';').reverse().join(';')]) {
          enter('g_edges', edges);
          const out = elem('g_out').textContent;
          checks.push(out.includes('[0, 3, 7, 10]') && out.includes('[0, 3, 7, 15]'));
        }
        enter('sp_w0','30,10');
        checks.push(elem('sp_out').textContent.includes('reverses sign'));
        enter('sp_w0','40,0'); enter('sp_w1','0,40');
        checks.push(elem('sp_out').textContent.includes('Pooled: Treat=80.0% vs Ctrl=40.0%') &&
                    elem('sp_out').textContent.includes('Adjusted contrast unavailable'));
        enter('w_vals','1.006'); enter('w_fault','0:0040');
        checks.push(elem('w_out').textContent.includes('0x3F81') && elem('w_out').textContent.includes('REPAIRED'));
        enter('w_vals','0x0001,0x7F81'); enter('w_fault','0:0001');
        const out = elem('w_out').textContent;
        checks.push(out.includes('more than one tier') && out.includes('CLEAN') && out.includes('original: false'));
        document.body.dataset.comparisons = checks.join(',');
        </script>"""
        with TemporaryDirectory() as temp:
            page = Path(temp, "report.html")
            page.write_text(html.replace("</body>", checks + "</body>"), encoding="utf-8")
            run = subprocess.run([chrome, "--headless", "--disable-gpu", "--disable-dev-shm-usage",
                                  "--user-data-dir=" + str(Path(temp, "profile")), "--dump-dom", page.as_uri()],
                                 capture_output=True, text=True, timeout=60, check=True)
            self.assertIn('data-comparisons="true,true,true,true,true,true"', run.stdout)

    def test_full_101_suites(self) -> None:
        res = rp.verify_all()
        self.assertEqual(res["status"], "ALL_PASS")
        self.assertEqual(res["suite_count"], 101)
        self.assertGreaterEqual(res["total_checks"], 41080)

    def test_backward_compatibility_shim(self) -> None:
        import exact_residuals as er

        self.assertEqual(len(rp.PRCTSwissMultitool.aspects()), 21)
        self.assertIn("21 FOLD-OUT BLADES", rp.PRCTSwissMultitool.format_aspects_text())
        self.assertEqual(rp.glossary()["count"], 47)
        self.assertIs(er.inspect, rp.inspect)
        self.assertIs(er.solve, rp.solve)
        self.assertIs(er.verify_all, rp.verify_all)
        with self.assertRaises(AttributeError):
            _ = getattr(er, "json")
        self.assertIs(PRCT_TOOL_a1.analyze, rp.analyze)
        self.assertIs(PRCT_TOOL_a1.run_self_test, rp.verify_all)
        # Verify lazy resolution across all shim exports without leaking stdlib imports
        for sym in PRCT_TOOL_a1.__all__:
            self.assertIs(getattr(rp, sym), getattr(PRCT_TOOL_a1, sym), sym)
        with self.assertRaises(AttributeError):
            _ = getattr(rp, "json")
        self.assertEqual(PRCT_TOOL_a1.main(["self-test", "--summary"]), 0)
        cli_er = subprocess.run(
            [sys.executable, "-B", "-O", "-m", "exact_residuals", "solve", "2x + 4y = 1; 6y = 6"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(cli_er.returncode, 0, cli_er.stderr)
        self.assertIn("mod-2", cli_er.stdout)

    def test_carrier_bias_and_wind13(self) -> None:
        bias = audit_carrier_bias()
        self.assertTrue(bias["all_exact"])
        self.assertEqual(bias["recommended_carrier"], CarrierKind.ORDERED)
        self.assertEqual(bias["cliff_jump_0x7F_to_0x80_hamming_bits"], 8)
        self.assertLess(bias["max_wind13_rel_error"], bias["max_hamming_snap_rel_error"])
        # Exact exponent preservation across boundary
        tok = Wind13Codec.encode_u16(0x3F80)
        self.assertEqual(tok, (0, 127, 0))
        self.assertEqual(Wind13Codec.decode_to_fraction(tok), Fraction(1))

    def test_gap_not_space_with_failing_twin(self) -> None:
        pkt = GapNotSpaceCodec.encode([10, 11, 15, 22])
        self.assertEqual(GapNotSpaceCodec.decode(pkt), (10, 11, 15, 22))
        with self.assertRaises(rp.PRCTInputError):
            GapNotSpaceCodec.encode([10, 10, 15])

    def test_gf16_zero_byte_ecc(self) -> None:
        msg = [1, 4, 9, 2, 15, 7, 0, 12, 5, 11, 3]
        cw = GF16ZeroByteECC.encode_11_into_15_nibbles(msg)
        self.assertEqual(GF16ZeroByteECC.syndromes(cw), (0, 0, 0, 0))
        corrupt = list(cw)
        corrupt[1] ^= 0x3
        corrupt[14] ^= 0xD
        dec = GF16ZeroByteECC.decode_15(corrupt)
        self.assertEqual(dec["status"], "CORRECTED_2")
        self.assertEqual(list(dec["data"]), msg)
        # Beyond the radius: this particular triple error is flagged (some other triples miscorrect; see suite 69)
        corrupt[5] ^= 0x8
        dec3 = GF16ZeroByteECC.decode_15(corrupt)
        self.assertEqual(dec3["status"], "UNCORRECTABLE")

    def test_exact_dot_f40_and_mersenne_tess(self) -> None:
        dot = ExactDotF40.dot_exact([1, 2, 3], [Fraction(1, 2), Fraction(1, 3), Fraction(1, 4)], quantum=Fraction(1, 8))
        self.assertEqual(dot["exact"], Fraction(23, 12))
        self.assertEqual(dot["tail_trit"], 1)
        ee_prune = ExactDotF40.certified_early_exit([1, 1, 1, 1], [1, 1, 0, 0], threshold=5, prefix_len=2)
        ee_keep = ExactDotF40.certified_early_exit([1, 1, 10, 10], [1, 1, 1, 1], threshold=5, prefix_len=2)
        self.assertTrue(ee_prune["pruned"] and ee_prune["certificate_sound"])
        self.assertTrue((not ee_keep["pruned"]) and ee_keep["certificate_sound"])

        raw = b"RELATIONAL_M61_CHECK"
        tampered = bytearray(raw)
        tampered[2] ^= 1
        tampered[15] ^= 8
        loc = MersenneTessLocalizer.localize_tamper(raw, bytes(tampered))
        self.assertEqual(loc["tamper_indices"], (2, 15))

    def test_bounded_context_engine_and_collatz_zero_sympy(self) -> None:
        bce = BoundedContextEngine.audit_end_to_end()
        self.assertTrue(bce["all_exact"])
        col = dissolve_collatz_operators(modulus=24)
        self.assertTrue(col["all_exact"] and col["zero_external_deps"])
        self.assertEqual(mod_not_field(0, 24), 23)

    def test_unified_analyze_and_showcase(self) -> None:
        pkt = ObservationPacket(
            whole=Fraction(10),
            view_for=Fraction(7),
            lift_aft=Fraction(2),
            residual_un=Fraction(1),
            carrier_kind=CarrierKind.ORDERED,
            persistence=Persistence.DISPLACEABLE,
            recomposed_exact=True,
            minimal_discriminator="exact split",
            provenance="unit_test",
        )
        self.assertTrue(pkt.verify_double_entry())
        self.assertEqual(analyze("collatz")["persistence"], Persistence.CLOSED)
        self.assertTrue(showcase()["all_exact"])

    def test_real_silicon_upgrades(self) -> None:
        w = [0x3F80, 0x3FC0, 0x4000, 0x4040, 0xBF80]
        packed = Wind13Codec.pack_row(w)
        self.assertEqual(Wind13Codec.unpack_row(packed, len(w)), tuple(w))
        with self.assertRaises(rp.PRCTInputError):
            Wind13Codec.pack_row([0x0080, 0x1080])

        sd = BF16SecdedInplace.verify_560_triples_and_crc_twin()
        self.assertTrue(sd["all_exact"] and sd["triple_words_detected"] == 560 and sd["partner_crc_twin_rejected"])

        jew = JewelGemvEngine.gemv_certified_interval([[0x3F80, 0x4000], [0x3F00, 0x3F80]], [1, 2])
        self.assertTrue(jew["winner_matches_exact"])
        self.assertTrue(JewelGemvEngine.truncation_trap_failing_twin()["trapped_naive_rescued_by_interval"])

        sf = SafetensorsBinaryScanner.build_synthetic_safetensors([("w.0", (2, 2), "BF16", bytes(8))])
        hit = SafetensorsBinaryScanner.locate(sf, "w.0")
        self.assertTrue(hit["found"] and hit["shape"] == (2, 2))
        self.assertFalse(SafetensorsBinaryScanner.locate(sf, "missing.0")["found"])

        fg_on = SubstrateWitness4Polarity.fracture_decode_guard([1, 2, 1, 2, 1, 2], [5, 10, 2, 1], enable_fracture=True)
        fg_off = SubstrateWitness4Polarity.fracture_decode_guard([1, 2, 1, 2, 1, 2], [5, 10, 2, 1], enable_fracture=False)
        self.assertTrue(fg_on["fractured"] and fg_on["chosen"] == 0 and fg_off["chosen"] == 1)

    def test_axioms_bridge_and_closure_engine(self) -> None:
        self.assertTrue(CertifiedCompletionEngine.verify_certified_interval_failing_twin()["separates_sound_from_truncated"])
        snf_twin = verify_snf_torsion_failing_twin()
        self.assertTrue(snf_twin["passed"] and snf_twin["torsion_obstructed_twin"]["torsion_modulus"] == 2)
        self.assertFalse(solve_diophantine_Z([[2, 4], [0, 6]], [1, 6])["solvable"])

        simpson = {
            (0, 1, 1): 24, (0, 1, 0): 6, (0, 0, 1): 9, (0, 0, 0): 1,
            (1, 1, 1): 3, (1, 1, 0): 7, (1, 0, 1): 12, (1, 0, 0): 18,
        }
        d1 = InformationAndCausationEngine.structural_causal_do_intervention(simpson, 1, 1)
        d0 = InformationAndCausationEngine.structural_causal_do_intervention(simpson, 0, 1)
        self.assertGreater(d1["obs_P_y_given_x"], d0["obs_P_y_given_x"])
        self.assertLess(d1["do_P_y_given_do_x"], d0["do_P_y_given_do_x"])

        sea = scope_enlargement_audit([{"k": 1, "y": 10}], [{"k": 1, "y": 10}, {"k": 1, "y": 99}], "k", "y")
        self.assertTrue(sea["enlargement_breaks_determination"])

        chain = ClosureEngine.close({"b16_words": [0x3F80, 0x3FC0, 0x4000, 0x4040]})
        self.assertEqual(chain["rounds"], 2)
        self.assertTrue(chain["converged"])

    def test_lean4_kernel_zero_sorry(self) -> None:
        lean_dir = ROOT / "lean"
        self.assertTrue(lean_dir.is_dir())
        tc_bin = Path.home() / ".elan" / "toolchains" / "leanprover--lean4---v4.36.0" / "bin"
        env = dict(os.environ)
        if (tc_bin / "lake").is_file():
            env["PATH"] = os.pathsep.join([str(tc_bin)] + ([env["PATH"]] if env.get("PATH") else []))
        lake_bin = shutil.which("lake", path=env.get("PATH"))
        if not lake_bin:
            self.skipTest("Lean 4 toolchain not installed")
        from relative_perspectives.cli import _run_lean_verify
        report = _run_lean_verify()
        self.assertTrue(report["all_exact"], report)
        self.assertEqual(report["theorem_axiom_checks"], 77)
        self.assertEqual(report["missing_declarations"], [])
        self.assertEqual([r["returncode"] for r in report["finished"]], [0,0,0])

    def test_comparison_requires_both_groups_in_each_requested_stratum(self) -> None:
        rows = [{"x": x, "y": x, "z": x} for x in (0, 0, 1, 1)]
        with self.assertRaisesRegex(rp.PRCTInputError, "positivity"):
            causal_effect(rows, "x", "y", "z")
        for selection in (None, ()):
            report = causal_effect(rows, "x", "y", selection)
            self.assertEqual(report["details"]["best"]["obs_diff"], 1)
            self.assertIsNone(report["details"]["best"]["do_diff"])
            self.assertIsNone(report["answer"]["simpson_reversal"])
            self.assertIsNone(report["answer"]["causal_do_treat_vs_ctrl"])
            self.assertEqual(bool(report["details"]["unavailable_adjustments"]), selection is None)
            self.assertIn("Pooled", report["method"]["mechanism"])
        for i, row in enumerate(rows):
            row["z"] = i % 2
        supported = causal_effect(rows, "x", "y", "z")
        self.assertEqual(supported["details"]["best"]["do_diff"], 1)
        self.assertIs(supported["answer"]["simpson_reversal"], False)

    def test_group_selection_retains_the_supplied_values_and_types(self) -> None:
        rows = [{"x": x, "y": x, "z": z} for z in ("a", "b") for x in (False, 0)]
        for conf in ("z", ()):
            report = causal_effect(rows, "x", "y", conf, treat_val=0, outcome_val=False)
            self.assertEqual(report["details"]["best"]["obs_diff"], -1)
            report = causal_effect(rows, "x", "y", conf, control_val=0, outcome_val=False)
            self.assertEqual(report["details"]["best"]["obs_diff"], 1)
        with self.assertRaisesRegex(rp.PRCTInputError, "both treatment and control"):
            causal_effect(rows + [{"x": 2, "y": 2, "z": "a"}], "x", "y", treat_val=0)
        with self.assertRaisesRegex(rp.PRCTInputError, "distinct"):
            causal_effect(rows, "x", "y", treat_val=False, control_val=False)
        float_rows = [{"x": x, "y": 1, "z": 0} for x in (0.0, 1.0)]
        observed = causal_effect(float_rows, "x", "y", "z", outcome_val=1)
        self.assertEqual(observed["details"]["best"]["do_diff"], 0)

    def test_stratum_identity_survives_counting_and_display(self) -> None:
        rows = [{"x": x, "y": x, "z": False if x else 0, "w": 1} for x in (0, 0, 1, 1)]
        for grouping in ("z", ("w", "z")):
            with self.assertRaisesRegex(rp.PRCTInputError, "positivity"):
                causal_effect(rows, "x", "y", grouping)
        rows = [{"x": x, "y": int(z == "0"), "z": z} for z in (0, "0") for x in (0, 1)]
        rates = causal_effect(rows, "x", "y", "z")["answer"]["per_stratum_rates"]
        self.assertEqual(len(rates), 2)
        self.assertEqual({row["treat_rate"] for row in rates.values()}, {0, 1})
        self.assertTrue(all(row["n_treat"] == row["n_ctrl"] == 1 for row in rates.values()))

    def test_missing_outcome_preserves_both_pooled_endpoints(self) -> None:
        rows = [{"x": x, "y": y, "z": "s"} for x, y in [(1, 1), (1, None), (0, 0), (0, "NA")]]
        for grouping in (None, (), "z"):
            with self.assertRaisesRegex(rp.PRCTInputError, "pooled gap ranges from 0 to 1"):
                causal_effect(rows, "x", "y", grouping, outcome_val=1)
        gaps = set()
        for a in (0, 1):
            for b in (0, 1):
                complete = [dict(row) for row in rows]
                complete[1]["y"], complete[3]["y"] = a, b
                gaps.add(causal_effect(complete, "x", "y", "z", outcome_val=1)["details"]["best"]["do_diff"])
        self.assertEqual(gaps, {0, Fraction(1, 2), 1})
        other = [{"x": 2, "y": None, "z": "s"}] + complete
        report = causal_effect(other, "x", "y", "z", treat_val=1, control_val=0, outcome_val=1)
        self.assertEqual(report["details"]["best"]["rows_used"], 4)

    def test_missing_stratum_can_hide_different_supported_comparisons(self) -> None:
        observed = [{"x": x, "y": y, "z": z} for x in (1, 0) for y, z in ((0, "a"), (1, "b"))]
        def compare_placements(a, b):
            rows = observed + [{"x": 1, "y": 1, "z": a}, {"x": 0, "y": 0, "z": b}]
            return causal_effect(rows, "x", "y", "z", treat_val=1, control_val=0, outcome_val=1)
        recorded = compare_placements(None, None)
        self.assertIn("missing-value markers on 2 rows", recorded["headline"])
        self.assertEqual(recorded["details"]["best"]["do_diff"], Fraction(1, 3))
        gaps = set()
        for a in ("a", "b"):
            for b in ("a", "b"):
                completed = compare_placements(a, b)["details"]["best"]
                self.assertEqual(completed["obs_diff"], Fraction(1, 3))
                self.assertEqual(completed["missing_stratum_rows"], 0)
                gaps.add(completed["do_diff"])
        self.assertEqual(gaps, {0, Fraction(1, 3), Fraction(1, 2)})

    def test_larger_shift_in_same_direction_does_not_hide_a_reversal(self) -> None:
        rows = []
        for dept, x, successes, failures in [(0, 1, 24, 6), (0, 0, 9, 1),
                                            (1, 1, 3, 7), (1, 0, 12, 18)]:
            for outcome, count in [(1, successes), (0, failures)]:
                rows.extend({"x": x, "y": outcome, "dept": dept, "other": x} for _ in range(count))
        for x, outcome in [(1, 1), (0, 0)]:
            next(row for row in rows if row["x"] == x and row["y"] == outcome)["other"] = 1 - x
        for fields in [("dept", "other"), ("other", "dept")]:
            ordered = [{k: row[k] for k in ("x", "y", *fields)} for row in rows]
            result = causal_effect(ordered, "x", "y")
            gaps = {r["confounders"]: r["do_diff"] for r in result["details"]["scanned_confounders"]}
            self.assertEqual(gaps, {("dept",): Fraction(-1, 10), ("other",): Fraction(22, 39)})
            self.assertEqual(result["answer"]["confounder_used"], "dept")
            self.assertIs(result["answer"]["simpson_reversal"], True)

    def test_workbench_real_inputs_and_cli(self) -> None:
        import tempfile

        s_bad = solve("2x + 4y = 1; 6y = 6")
        self.assertTrue(s_bad["answer"]["solvable_over_Q"])
        self.assertFalse(s_bad["answer"]["solvable_over_Z"])
        self.assertEqual(s_bad["answer"]["torsion_modulus"], 2)

        s_ok = solve("2x + 4y = 6\n6y = 12")
        self.assertTrue(s_ok["answer"]["solvable_over_Z"])
        self.assertEqual(s_ok["answer"]["integer_solution"], {"x": -1, "y": 2})

        pw = protect_weights([0.99609375, 1.0, 1.125, -1.0] * 4)
        self.assertEqual(pw["answer"]["raw_bf16_bytes"], 32)
        self.assertEqual(pw["answer"]["wind13_packed_bytes"], 27)
        self.assertTrue(pw["answer"]["wind13_bit_exact"])
        bad_blk = list(pw["details"]["secded_block16"])
        bad_blk[1] ^= 0x0020
        healed = heal_weights(bad_blk, pw["details"]["secded_partner16"])
        self.assertEqual(healed["answer"]["status"], "REPAIRED")

        pw_wide = protect_weights([0x3F80, 0x4F80, 0x3FC0, 0x4FC0], u16_words=True)
        self.assertEqual(pw_wide["answer"]["wind13_tiers"], 2)
        self.assertTrue(pw_wide["answer"]["wind13_bit_exact"])
        self.assertTrue(pw_wide["double_entry_verified"])

        g_lbl = inspect([("NYC", "BOS", 3), ("BOS", "DC", 7), ("NYC", "DC", 15)])
        self.assertEqual(g_lbl["kind"], "graph_network")
        self.assertIsNone(g_lbl["answer"]["fault_edge_labels"])
        self.assertEqual([h["fault_edge_labels"] for h in g_lbl["answer"]["minimum_repairs"]],
                         [["NYC->BOS"], ["BOS->DC"], ["NYC->DC"]])

        g_close = rp.ClosureEngine.close([(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)])
        self.assertEqual([t["modality"] for t in g_close["trace"]], ["graph_holonomy", "cographic_fault_repair"])
        self.assertEqual(g_close["trace"][-1]["persistence"], rp.Persistence.DISPLACEABLE)
        self.assertFalse(g_close["converged"])
        self.assertIsNone(g_close["trace"][-1]["details"]["repaired_edges"])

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
        self.assertTrue(ce_pair["answer"]["simpson_reversal"])
        self.assertEqual(ce_pair["answer"]["confounder_used"], "z1, z2")

        rows = (
            [{"z": 0, "x": 1, "y": 1}] * 24 + [{"z": 0, "x": 1, "y": 0}] * 6
            + [{"z": 0, "x": 0, "y": 1}] * 9 + [{"z": 0, "x": 0, "y": 0}] * 1
            + [{"z": 1, "x": 1, "y": 1}] * 3 + [{"z": 1, "x": 1, "y": 0}] * 7
            + [{"z": 1, "x": 0, "y": 1}] * 12 + [{"z": 1, "x": 0, "y": 0}] * 18
        )
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            csv_p = td / "study.csv"
            lines = ["z,x,y"] + [f"{r['z']},{r['x']},{r['y']}" for r in rows]
            csv_p.write_text("\n".join(lines), encoding="utf-8")
            rep_csv = inspect(csv_p, target_col="y")
            self.assertTrue(rep_csv["double_entry_verified"])
            self.assertEqual(len(rep_csv["answer"]["simpson_reversals"]), 1)

            w_raw = b"".join((0x3F80).to_bytes(2, "little") for _ in range(16))
            w_mut = bytearray(w_raw); w_mut[3] ^= 0x10
            sf_p = td / "weights.safetensors"
            sf_p2 = td / "weights_mut.safetensors"
            sf_p.write_bytes(SafetensorsBinaryScanner.build_synthetic_safetensors([("w0", (4, 4), "BF16", w_raw)]))
            sf_p2.write_bytes(SafetensorsBinaryScanner.build_synthetic_safetensors([("w0", (4, 4), "BF16", bytes(w_mut))]))
            st = scan_safetensors(sf_p)
            self.assertEqual(st["tensor_count"], 1)
            self.assertTrue(st["tw_walk_verified"])
            aud = rp.audit_safetensors_weights(sf_p)
            self.assertEqual(aud["answer"]["secded_single_bit_heal"], "REPAIRED")
            sf_cmp = rp.compare(sf_p, sf_p2)
            self.assertEqual(sf_cmp["kind"], "safetensors_compare")
            self.assertEqual(sf_cmp["answer"]["mutated_tensors"][0]["first_rel_byte_offset"], 3)

            html_p = td / "explorer.html"
            out_h = generate_report(out_path=html_p, source=csv_p)
            self.assertTrue(html_p.is_file() and out_h["byte_length"] > 10000)

        self.assertTrue(showcase_plain_summary()["all_exact"])

        import contextlib
        import io

        def _run_cli(args):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = rp.cli_main(args)
            return code, buf.getvalue()

        c0, out0 = _run_cli([])
        self.assertEqual(c0, 0)
        self.assertIn("inspect", out0)
        self.assertIn("solve", out0)

        c1, out1 = _run_cli(["solve", "2x + 4y = 1; 6y = 6"])
        self.assertEqual(c1, 0)
        self.assertIn("-3/2", out1)
        self.assertIn("2", out1)

        c2, out2 = _run_cli(["inspect", "[[0,1,3],[1,3,7],[0,2,7],[2,3,8],[1,2,4]]"])
        self.assertEqual(c2, 0)
        self.assertIn("2 minimum repairs", out2)
        self.assertNotIn("Localized 1", out2)

        mesh = ["holonomy-mesh", "--summary", "--locate-faults", "--edges"]
        diamond = [[0, 1, 3], [1, 3, 7], [0, 2, 7], [2, 3, 8], [1, 2, 4]]
        for extra, expected in [
            ([], "tied repairs : [[1], [3]]"),
            ([[0, 3, 15]], "unique repair: edges=[1]"),
            ([[0, 3, 10]], "unique repair: edges=[3]"),
        ]:
            with self.subTest(extra=extra):
                code, output = _run_cli(mesh + [json.dumps(diamond + extra)])
                self.assertEqual(code, 0)
                self.assertIn(expected, output)

        # Three separate inconsistent triangles require more than two corrections.
        edges = [edge for i in (1, 3, 5) for edge in ((0, i, 1), (i, i + 1, 1), (0, i + 1, 3))]
        report = inspect(edges)
        self.assertEqual(report["answer"]["minimum_repairs"], [])
        self.assertIsNone(report["answer"]["zero_smear_potential"])
        self.assertEqual(report["packet"]["UN_residual"], len(edges))

        c3, out3 = _run_cli(["report", "--showcase"])
        self.assertEqual(c3, 0)
        self.assertGreater(len(out3.strip()), 200)

        c4, out4 = _run_cli(["inspect", '{"J": [[1, 0], [0, 1]]}', "--close"])
        self.assertEqual(c4, 0)
        self.assertIn("[Closure Trace ::", out4)
        self.assertIn("(physics)", out4)

    def test_unified_transition_graph_streaming_and_http_ui(self) -> None:
        import json
        import tempfile
        import threading
        import urllib.request

        tbl = ClosureEngine.transition_table()
        self.assertEqual(len(tbl), 10)
        r_j = inspect({"J": [[1, 0], [0, 1]]}, close=True)
        self.assertEqual(r_j["answer"]["chain_modalities"], ["flat_view_stretch", "anti_topography_gate"])
        r_curve = inspect([(0, Fraction(-1, 3)), (1, -1), (2, -3), (4, 5), (5, Fraction(6, 2))])
        self.assertEqual(r_curve["kind"], "spectral_thiele_poles")

        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            d1, d2 = td / "d1", td / "d2"
            d1.mkdir(); d2.mkdir()
            (d1 / "a.bin").write_bytes(b"ABCD")
            (d2 / "a.bin").write_bytes(b"ABXD")
            dc = compare(d1, d2)
            self.assertEqual(dc["kind"], "directory_compare")
            self.assertEqual(dc["answer"]["drifted_files"][0]["file"], "a.bin")

            big_bin = td / "stream.bin"
            payload_b = bytes(((i * 37 + 11) & 0xFF) for i in range(70_000))
            big_bin.write_bytes(payload_b)
            aud_b = inspect(big_bin)
            self.assertEqual(aud_b["kind"], "binary_file")
            self.assertTrue(aud_b["answer"]["epoch_inverse_1x"])

            csv_s = td / "stream.csv"
            csv_s.write_text("k,y\n1,10\n2,20\n", encoding="utf-8")
            aud_t = stream_table_audit(csv_s, target_col="y")
            self.assertEqual(aud_t["answer"]["rows_streamed"], 2)
            self.assertEqual(aud_t["answer"]["zero_collision_single_keys"], ["k"])

        srv = make_report_httpd(source="collatz", port=0)
        port = srv.server_address[1]
        thr = threading.Thread(target=srv.serve_forever, daemon=True)
        thr.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5) as resp:
                hd = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(hd["lean_theorems"], 77)
                self.assertEqual(hd["transition_edges"], 10)
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/analyze",
                data=json.dumps({"input": {"J": [[1, 0], [0, 1]]}, "close": True}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                aj = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(len(aj["trace_preview"]["steps"]), 2)
        finally:
            srv.shutdown()
            srv.server_close()

    def test_adaptive_domain_lens_and_cross_domain_map(self) -> None:
        import contextlib
        import io
        import json
        import tempfile
        import threading
        import urllib.request

        self.assertEqual(infer_domain("weights_protection"), "ml")
        self.assertEqual(infer_domain("tabular_dataset"), "data")
        self.assertEqual(infer_domain("timing_sequence"), "signal")
        self.assertEqual(infer_domain("graph_network"), "systems")
        self.assertEqual(infer_domain("integer_matrix"), "physics")
        self.assertEqual(infer_domain("collatz_dissolve"), "prct")
        self.assertEqual(infer_domain("anti_topography_gate"), "prct")
        self.assertEqual(infer_domain("scalar_equation"), "plain")
        self.assertEqual(inspect({"J": [[1, 0], [0, 1]]}, close=True)["domain"], "physics")

        dm = map_domains()
        self.assertEqual(dm["concept_count"], 23)
        self.assertEqual(len(dm["domains"]), 7)
        self.assertTrue(any(c["concept"] == "remainder_un" for c in map_domains("UN")["matched_concepts"]))

        rw = protect_weights([0.99609375, 1.0, 1.125, -1.0] * 4)
        self.assertEqual(rw["domain"], "ml")
        rw_prct = rw.in_domain("prct")
        rw_phys = rw.in_domain("physics")
        self.assertEqual(rw_prct["answer"], rw["answer"])
        self.assertEqual(rw_phys["packet"], rw["packet"])
        self.assertIn("FOR_view(", rw_prct["domain_view"]["balance_labeled"])
        with self.assertRaises(rp.PRCTInputError):
            rw.in_domain("unknown_domain_xyz")

        ce_schur = ClosureEngine.close({"schur_split": {"e": [1, 2], "C": [[4, 1], [1, 3]], "P": [0]}})
        self.assertEqual(ce_schur["trace"][0]["modality"], "schur_split")
        eq_close = inspect("2x + 4y = 1; 6y = 6", close=True)
        self.assertEqual([t["modality"] for t in eq_close["details"]["trace"]], ["diophantine_z", "smith_normal_form_z"])
        with tempfile.TemporaryDirectory() as tmp:
            raw_p = Path(tmp) / "raw_payload.dat"
            raw_p.write_bytes(b"\x01\x02\x03\x04\x05\x06\x07\x08")
            raw_close = inspect(raw_p, close=True)
            self.assertEqual(raw_close["details"]["trace"][0]["modality"], "epoch_inverse_stream")

        buf = io.StringIO()
        buf_compact = io.StringIO()
        buf_full = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = rp.cli_main(["report", "--map", "remainder_un"])
        with contextlib.redirect_stdout(buf_compact):
            code_c = rp.cli_main(["report", "--map"])
        with contextlib.redirect_stdout(buf_full):
            code_f = rp.cli_main(["report", "--map", "--full"])
        self.assertEqual(code, 0)
        self.assertEqual(code_c, 0)
        self.assertEqual(code_f, 0)
        self.assertIn("Cross-Domain Concept Map", buf.getvalue())
        self.assertLessEqual(len(buf_compact.getvalue().splitlines()), 30)
        self.assertGreater(len(buf_full.getvalue().splitlines()), 100)

        r_txt = inspect("hello world")
        r_dict = inspect({"lr": 0.001, "epochs": 3})
        self.assertEqual(r_txt["title"], "Raw Text Signature")
        self.assertEqual(r_dict["title"], "Unrecognized JSON / Config Dictionary")
        self.assertIn("odd-weight", inspect("hello world", domain="prct")["headline"])

        mixed_rows = [
            {"id": 1, "dept": "eng", "salary": 100, "promoted": 1},
            {"id": 2, "dept": "eng", "salary": 120, "promoted": 0},
            {"id": 3, "dept": "sales", "salary": 90, "promoted": 1},
            {"id": 4, "dept": "sales", "salary": 110, "promoted": 0},
        ]
        r_tbl = inspect(mixed_rows, target_col="promoted")
        self.assertEqual(r_tbl["answer"]["excluded_unique_id_columns"], ["id", "salary"])
        self.assertIn("stream_table_audit()", r_tbl["headline"])
        self.assertTrue({"inspect", "analyze", "verify_all"}.issubset(set(rp.__all__)))
        self.assertTrue({"inspect", "analyze", "verify_all"}.issubset(set(dir(rp))))

        srv = make_report_httpd(source="collatz", port=0, domain="data")
        port = srv.server_address[1]
        thr = threading.Thread(target=srv.serve_forever, daemon=True)
        thr.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/domains?concept=torsion", timeout=5) as resp:
                dm_http = json.loads(resp.read().decode("utf-8"))
                self.assertTrue(any(c["concept"] == "torsion_obstruction" for c in dm_http["matched_concepts"]))
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/analyze",
                data=json.dumps({"input": {"J": [[1, 0], [0, 1]]}, "close": True, "domain": "physics"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp2:
                aj = json.loads(resp2.read().decode("utf-8"))
                self.assertEqual(aj["domain"], "physics")
                self.assertEqual(aj["trace_preview"]["active_domain"], "physics")
        finally:
            srv.shutdown()
            srv.server_close()

    def test_unit_packets_adapters_and_sharded_index(self) -> None:
        import json
        import struct
        import tempfile

        # Pure commensurable ObservationPacket units & non-negative splits
        r_snf = inspect([[2, 0], [0, 4]])
        r_col = inspect("collatz")
        r_w13 = analyze({"wind13_row": [0x3F80, 0x4F80]})
        self.assertEqual(r_snf["packet"]["unit"], "snf_rows")
        self.assertEqual(r_snf["packet"]["UN_residual"], 0)
        self.assertEqual(r_col["packet"]["unit"], "commutator_gap")
        self.assertEqual(r_w13["packet"]["unit"], "exp_levels")

        # Duck-typed DataFrame + Tensor zero-import integration
        class _DuckDF:
            columns = ["z", "x", "y"]
            def to_dict(self, orient: str = "records"):
                return [{"z": 0, "x": 1, "y": 1}] * 2 + [{"z": 1, "x": 0, "y": 0}] * 2

        class _DuckTensor:
            dtype = "torch.float32"
            shape = (4, 4)
            def detach(self): return self
            def cpu(self): return self
            def tolist(self): return [[1.0, 1.125, -1.0, 0.5]] * 4

        self.assertEqual(inspect(_DuckDF(), target_col="y", close=True)["kind"], "relational_table")
        self.assertEqual(inspect(_DuckTensor(), domain="ml")["kind"], "weights_protection")

        # Sharded *.safetensors.index.json + Wind13 chunk pack
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            words = [0x3F80 + (i % 16) for i in range(512)]
            raw = b"".join(w.to_bytes(2, "little") for w in words)
            hdr = json.dumps({"w.0": {"dtype": "BF16", "shape": [16, 32], "data_offsets": [0, len(raw)]}}).encode("utf-8")
            sh = td / "model-00001-of-00001.safetensors"
            sh.write_bytes(struct.pack("<Q", len(hdr)) + hdr + raw)
            idx_p = td / "model.safetensors.index.json"
            idx_p.write_text(json.dumps({"metadata": {"total_size": len(raw)}, "weight_map": {"w.0": sh.name}}), encoding="utf-8")
            r_idx = inspect(idx_p, domain="ml")
            self.assertEqual(r_idx["kind"], "safetensors_index")
            self.assertEqual(r_idx["packet"]["unit"], "shards")
            aud = rp.audit_safetensors_weights(idx_p, "w.0", full_tensor=True, domain="ml")
            self.assertTrue(aud["answer"]["wind13_bit_exact"])
            self.assertEqual(aud["answer"]["sampled_raw_bytes"], len(raw))

    def test_happy_medium_capabilities_cli_visibility_and_html_ui(self) -> None:
        import contextlib
        import io
        import json
        import tempfile

        cap = rp.capabilities()
        self.assertEqual(len(cap["pillars"]), 8)
        self.assertEqual(cap["transition_edges"], 10)
        self.assertEqual(cap["lean_theorems"], 77)
        self.assertEqual(cap["python_suites"], 101)
        self.assertTrue(cap["self_audit_exact"])
        self.assertEqual(len(cap["domains"]), 7)
        self.assertIn("ml", cap["domains"])

        # Curated top-level exports + frontier solvers + 100% preserved lazy historical symbols.
        for pub_sym in (
            "capabilities",
            "hodge_helmholtz_graph_solve",
            "dissolve_collatz_operators",
            "PRCTSwissMultitool",
            "simplicial_hodge_and_torsion",
            "persistent_homology_Q",
            "audit_quantum_stabilizer",
            "graph_tutte_polynomial",
            "tropical_max_cycle_mean",
            "lll_reduce_Z",
            "congruence_obstruction_transfer",
            "gram_loop_phase_coherence",
            "v4_klein_projector_syzygy",
            "collatz_2adic_valuation_inverse",
            "frontiers",
        ):
            self.assertIn(pub_sym, rp.__all__)
        self.assertIs(rp.cowork, rp.cowork_auto_pipeline)
        self.assertIs(rp.cowork, rp.one.cowork_auto_pipeline)
        self.assertIs(rp.unfold, rp.reveal_from_nots_and_nts)
        self.assertIs(rp.unfold, rp.one.reveal_from_nots_and_nts)
        self.assertIsNotNone(rp.VOID)
        self.assertTrue(callable(rp.PRCTWhole))
        self.assertIsInstance(rp.DOMAIN_ALIASES, dict)

        # CLI open visibility: `capabilities`, welcome guide, and full grouped `--help`.
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            c_cap = rp.cli_main(["capabilities"])
        self.assertEqual(c_cap, 0)
        cap_txt = buf.getvalue()
        self.assertIn("8 Capability Pillars", cap_txt)
        self.assertIn("77 named Lean axiom checks", cap_txt)
        self.assertIn("holonomy-mesh", cap_txt)

        buf_json = io.StringIO()
        with contextlib.redirect_stdout(buf_json):
            c_cap_j = rp.cli_main(["capabilities", "--json"])
        self.assertEqual(c_cap_j, 0)
        cap_json = json.loads(buf_json.getvalue())
        self.assertEqual(len(cap_json["pillars"]), 8)
        self.assertEqual(cap_json["lean_theorems"], 77)

        buf_welcome = io.StringIO()
        with contextlib.redirect_stdout(buf_welcome):
            c_w = rp.cli_main([])
        self.assertEqual(c_w, 0)
        self.assertIn("capabilities", buf_welcome.getvalue())

        buf_help = io.StringIO()
        with contextlib.redirect_stdout(buf_help):
            with self.assertRaises(SystemExit) as ex:
                rp.cli_main(["--help"])
        self.assertEqual(ex.exception.code, 0)
        help_txt = buf_help.getvalue()
        for expected_cmd in (
            "inspect",
            "capabilities",
            "holonomy-mesh",
            "cyclotomic-shear",
            "perspective",
            "multitool",
        ):
            self.assertIn(expected_cmd, help_txt)

        # Direct inspect routing on cross-disk frontier specs
        r_tutte = rp.inspect({"num_vertices": 4, "edges": [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]})
        self.assertEqual(r_tutte["answer"]["spanning_trees"], 16)
        r_stab = rp.inspect({"stabilizer": ["XZZXI", "IXZZX", "XIXZZ", "ZXIXZ"]})
        self.assertEqual(r_stab["answer"]["distinct_weight1_syndromes"], 15)

        # Separated _html_ui explorer preserves all interactive widgets and theorem counts.
        with tempfile.TemporaryDirectory() as tmp:
            html_p = Path(tmp) / "explorer.html"
            out_h = rp.generate_report(out_path=html_p, domain="ml")
            html_txt = html_p.read_text(encoding="utf-8")
            self.assertGreater(out_h["byte_length"], 10000)
            for marker in (
                "PRCT_TRACE_INIT",
                "updateWeights",
                "updateGraph",
                "GF16_CUBE",
                "setDomain(",
                "Lean 4 from source · verify --lean",
            ):
                self.assertIn(marker, html_txt)

    def test_cross_ecosystem_bridge_standalone_and_cli(self) -> None:
        import contextlib
        import io
        import json

        # Standalone clean-clone guarantee: missing sibling roots report UNAVAILABLE cleanly.
        standalone = rp.audit_ecosystem(roots={})
        self.assertEqual(standalone["mode"], "STANDALONE_ONLY")
        self.assertTrue(standalone["all_available_passed"])
        self.assertEqual(standalone["available_count"], 0)
        self.assertEqual(standalone["unavailable_count"], 6)

        cap = rp.capabilities()
        self.assertIn("ecosystem", cap)
        self.assertIn("ecosystem", cap["pillars"][-1]["cli_commands"])

        buf_disc = io.StringIO()
        with contextlib.redirect_stdout(buf_disc):
            rc_disc = rp.cli_main(["ecosystem", "--discover", "--json"])
        self.assertEqual(rc_disc, 0)
        disc_json = json.loads(buf_disc.getvalue())
        self.assertEqual(set(disc_json.keys()), {"axioms", "dossiers", "kernels", "cards", "prism", "assemble"})

        live = rp.audit_ecosystem()
        self.assertTrue(live["all_available_passed"])
        self.assertEqual(live["failed_count"], 0)
        if live["available_count"] > 0:
            buf_eco = io.StringIO()
            with contextlib.redirect_stdout(buf_eco):
                rc_v = rp.cli_main(["verify", "--ecosystem", "--json"])
            self.assertEqual(rc_v, 0)
            v_json = json.loads(buf_eco.getvalue())
            self.assertTrue(v_json["all_passed"])
            self.assertEqual(v_json["ecosystem"]["mode"], "ECOSYSTEM_CONNECTED")

    def test_directory_audit_and_failing_twin(self) -> None:
        from pathlib import Path
        import tempfile

        rep_ex = rp.inspect(Path(__file__).resolve().parent.parent / "examples")
        self.assertEqual(rep_ex["kind"], "directory_audit")
        self.assertEqual(rep_ex["packet"]["unit"], "files")
        self.assertTrue(rep_ex["packet"]["double_entry_verified"])
        self.assertTrue(rep_ex["packet"]["recomposed_exact"])
        self.assertGreaterEqual(rep_ex["answer"]["files_scanned"], 2)
        self.assertEqual(rep_ex["answer"]["errors"], [])

        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            (td / "clean.csv").write_text("k,y\n1,10\n2,20\n", encoding="utf-8")
            (td / "ok.safetensors").write_bytes(
                rp.SafetensorsBinaryScanner.build_synthetic_safetensors([("w0", (2, 2), "BF16", bytes(8))])
            )
            rep_clean = rp.inspect(td)
            self.assertEqual(rep_clean["kind"], "directory_audit")
            self.assertTrue(rep_clean["packet"]["recomposed_exact"])
            self.assertEqual(len(rep_clean["answer"]["safetensors_files"]), 1)
            self.assertEqual(len(rep_clean["answer"]["tables"]), 1)

            # Failing twin: truncated safetensors shard inside directory triggers flagged residual
            (td / "broken.safetensors").write_bytes(b"\xff\x00\x00\x00\x00\x00\x00\x00abc")
            rep_bad = rp.inspect(td)
            self.assertEqual(rep_bad["kind"], "directory_audit")
            self.assertEqual(rep_bad["packet"]["persistence"], rp.Persistence.INCOMPATIBLE)
            self.assertFalse(rep_bad["packet"]["recomposed_exact"])
            self.assertEqual(rep_bad["packet"]["UN_residual"], 1)
            self.assertTrue(rep_bad["packet"]["double_entry_verified"])

        rep_str = rp.inspect("no_such_dir_xyz_12345")
        self.assertNotEqual(rep_str["kind"], "directory_audit")

    def test_strict_cli_and_reusable_action_files(self) -> None:
        import contextlib
        import io
        import json
        from pathlib import Path
        import tempfile

        root = Path(__file__).resolve().parent.parent
        action_txt = (root / "action.yml").read_text(encoding="utf-8")
        hooks_txt = (root / ".pre-commit-hooks.yaml").read_text(encoding="utf-8")
        self.assertIn("using: 'composite'", action_txt)
        self.assertIn("INPUT_STRICT", action_txt)
        self.assertIn("id: exact-residuals-inspect", hooks_txt)
        self.assertIn("id: exact-residuals-weights", hooks_txt)

        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            csv_p = td / "ok.csv"
            sf_p = td / "ok.safetensors"
            bad_p = td / "bad.safetensors"
            csv_p.write_text("k,y\n1,10\n2,20\n", encoding="utf-8")
            sf_p.write_bytes(rp.SafetensorsBinaryScanner.build_synthetic_safetensors([("w0", (2, 2), "BF16", bytes(8))]))
            bad_p.write_bytes(b"\xff\x00\x00\x00\x00\x00\x00\x00abc")

            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(rp.cli_main(["inspect", str(csv_p), str(sf_p), "--strict"]), 0)
                self.assertEqual(rp.cli_main(["weights", str(sf_p), str(sf_p), "--strict"]), 0)
                self.assertEqual(rp.cli_main(["inspect", str(td), "--strict"]), 1)
                self.assertEqual(rp.cli_main(["inspect", str(td)]), 0)

            for inputs in ([bad_p, sf_p], [sf_p, bad_p], [bad_p]):
                with self.subTest(inputs=inputs):
                    output, errors = io.StringIO(), io.StringIO()
                    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                        self.assertEqual(rp.cli_main(["weights", "--strict", *map(str, inputs)]), 1)
                    self.assertIn(str(bad_p) + ": ", errors.getvalue())
                    if sf_p in inputs:
                        self.assertIn(str(sf_p) + ":\n", output.getvalue())

            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(rp.cli_main(["weights", "--json", str(sf_p), str(sf_p)]), 0)
            self.assertEqual(len(json.loads(output.getvalue())), 2)

    def test_streamed_table_scope(self) -> None:
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "rows.jsonl"
            source.write_text('{"k":0,"y":1}\n{"k":0,"y":2}\ninvalid JSON\n', encoding="utf-8")
            for limit, keys in ((1, ["k"]), (2, [])):
                result = stream_table_audit(source, max_rows=limit)
                self.assertEqual(result["answer"]["zero_collision_single_keys"], keys)
                self.assertEqual(result["answer"]["rows_streamed"], limit)
            with self.assertRaises(json.JSONDecodeError):
                stream_table_audit(source)
            csv_path = Path(folder) / "rows.csv"
            for header in ("k,y, y", ",col_0,y"):
                csv_path.write_text(header + "\n0,1,0\n0,1,1\n", encoding="utf-8")
                with self.assertRaisesRegex(rp.PRCTInputError, "duplicate column"):
                    stream_table_audit(csv_path)

    def test_streamed_collision_counts_cover_earlier_rows(self) -> None:
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "rows.csv"
            for values in ("001", "010", "100"):
                source.write_text("k,y\n" + "".join(f"A,{v}\n" for v in values) + "B,1\n")
                report = stream_table_audit(source)
                self.assertEqual(report["answer"]["row_counts_by_key_column"]["k"],
                                 {"consistent": 1, "ambiguous": 3, "untracked": 0})
                self.assertEqual(report["packet"]["AFT_lift"], 3)
            prefix = "".join(f"{i},0\n" for i in range(16))
            source.write_text("k,y\n" + prefix + "16,0\n16,1\n")
            limited = stream_table_audit(source, max_distinct_track=16)
            self.assertEqual(limited["packet"]["persistence"], "UNVERIFIED")
            self.assertEqual(limited["packet"]["UN_residual"], 2)
            self.assertEqual(limited["answer"]["columns"]["k"], "AtLeast(17)")
            complete = stream_table_audit(source, max_distinct_track=17)
            self.assertEqual(complete["packet"]["persistence"], "DISPLACEABLE")
            self.assertEqual(complete["packet"]["AFT_lift"], 2)
            source.write_text("y\n1\n2\n")
            only = stream_table_audit(source)
            self.assertIsNone(only["answer"]["packet_key_column"])
            self.assertEqual(only["packet"]["UN_residual"], 2)

    def test_json_table_members_on_the_observed_rows(self) -> None:
        import tempfile
        from relative_perspectives.tables import load_any_dataset
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "rows.jsonl"
            source.write_text('{"x":1,"y":0}\n{"y":1,"later":null,"x":1}\n', encoding="utf-8")
            cols, rows = load_any_dataset(source)
            self.assertEqual(cols, ("x", "y", "later"))
            self.assertEqual([row[-1] for row in rows], [("null", "absent"), ("null", "none")])
            report = stream_table_audit(source)
            self.assertEqual(report["answer"]["target_analyzed"], "y")
            self.assertEqual(report["answer"]["single_key_collisions"], {"x": 1, "later": 0})
            self.assertEqual(report["details"]["absent_members"], {"x": 0, "y": 0, "later": 1})
            self.assertEqual(stream_table_audit(source, target_col="later")["answer"]["single_key_collisions"],
                             {"x": 1, "y": 0})
            with self.assertRaisesRegex(rp.PRCTInputError, "unknown target"):
                stream_table_audit(source, target_col="later", max_rows=1)
            source.write_text('{"x":1,"y":0}\n{"x":1,"y":1,"y":0}\n', encoding="utf-8")
            for read in (stream_table_audit, load_any_dataset):
                with self.assertRaisesRegex(rp.PRCTInputError, "Duplicate JSON member 'y'"):
                    read(source)
            self.assertEqual(stream_table_audit(source, max_rows=1)["answer"]["rows_streamed"], 1)
            csv_path = Path(folder) / "rows.csv"
            csv_path.write_text("k,y\n1\n1,\n", encoding="utf-8")
            self.assertEqual(load_any_dataset(csv_path)[1], [(1, ("null", "absent")), (1, ("null", "empty"))])
            result = stream_table_audit(csv_path)
            self.assertEqual(result["answer"]["single_key_collisions"], {"k": 1})
            self.assertEqual(result["details"]["absent_members"]["y"], 1)
            csv_path.write_text("k,y\n1,2,3\n", encoding="utf-8")
            for read in (load_any_dataset, stream_table_audit):
                with self.assertRaisesRegex(rp.PRCTInputError, "3 cells for 2 header columns"):
                    read(csv_path)

    def test_audit_regressions(self) -> None:
        import contextlib
        import io
        import tempfile
        from unittest import mock

        import exact_residuals as er
        from relative_perspectives.tables import PreparedScene, load_any_dataset, make_cleave_pair
        from relative_perspectives.workbench import _pick_binary_or_first_two

        # 1. Lazy alias hygiene on exact_residuals
        self.assertIs(er.inspect, rp.inspect)
        self.assertNotIn("sys", vars(er))
        self.assertEqual(er.__version__, rp.__version__)

        # 2. stream_table_audit(..., max_rows=2) exercises positive_int import
        with tempfile.TemporaryDirectory() as tmp:
            csv_p = Path(tmp) / "four_rows.csv"
            csv_p.write_text("k,y\n1,10\n2,20\n3,30\n4,40\n", encoding="utf-8")
            aud = stream_table_audit(csv_p, target_col="y", max_rows=2)
            self.assertEqual(aud["answer"]["rows_streamed"], 2)
            self.assertEqual(aud["answer"]["zero_collision_single_keys"], ["k"])

        # 3. make_cleave_pair(mode="round") exact Fraction without float overflow/loss + step <= 0 guards
        fwd_r, lift_r = make_cleave_pair("round", Fraction(1, 1))
        huge = Fraction(10 ** 400) + Fraction(1, 3)
        self.assertEqual(fwd_r(huge), 10 ** 400)
        self.assertEqual(lift_r(fwd_r(huge)), Fraction(10 ** 400))
        big_half = Fraction(10 ** 30 + 1, 2)
        self.assertEqual(fwd_r(big_half), round(big_half))
        for bad_mode in ("quantize", "round", "rebin"):
            with self.assertRaises(rp.PRCTInputError):
                make_cleave_pair(bad_mode, Fraction(0))
            with self.assertRaises(rp.PRCTInputError):
                make_cleave_pair(bad_mode, Fraction(-1, 2))

        # 4. Bool vs int separation, empty input guard, zero-matrix not_not_calibration_audit
        self.assertEqual(_pick_binary_or_first_two([False, True]), (True, False))
        self.assertIs(_pick_binary_or_first_two([False, True])[0], True)
        self.assertEqual(_pick_binary_or_first_two([0, 1]), (1, 0))
        self.assertIs(type(_pick_binary_or_first_two([0, 1])[0]), int)
        bool_mat_rep = rp.inspect([[True, False], [False, True]])
        self.assertNotEqual(bool_mat_rep["kind"], "integer_matrix")
        with self.assertRaises(rp.PRCTInputError):
            load_any_dataset("   \n  ")
        zero_nn = PreparedScene([[0, 0], [0, 0]], ["a", "b"]).not_not_calibration_audit()
        self.assertTrue(zero_nn["first_not_equals_row_A"])
        self.assertTrue(zero_nn["second_not_returns_ker_A"])

        # 5. CLI self-test exit code propagation & negative leading weights vector
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(rp.cli_main(["weights", "-1.0,1.0"]), 0)
            with mock.patch(
                "relative_perspectives.verify.run_self_test",
                return_value={"status": "FAIL", "suite_count": 1, "total_checks": 1, "suites": []},
            ):
                self.assertEqual(rp.cli_main(["self-test"]), 1)
            with mock.patch(
                "relative_perspectives.verify.run_self_test",
                return_value={"status": "ALL_PASS", "suite_count": 1, "total_checks": 1, "suites": []},
            ):
                self.assertEqual(rp.cli_main(["self-test"]), 0)

    def test_unbounded_tessellation_and_implicatory_cartography(self) -> None:
        import contextlib
        import io
        import json

        from relative_perspectives.tessellation import (
            DEFAULT_BIT_OPS,
            RawLeaf,
            RawNode,
            audit_unbounded_tessellation_and_cartography,
            h_inf_rankfree,
            verify_root_telescoping,
        )

        # Full UT0-UT8 + Q160 + asymmetric (7,10) + C09 4-way striping audit
        full = audit_unbounded_tessellation_and_cartography()
        self.assertTrue(full["all_exact"])
        self.assertTrue(full["ut6_ut7_rankfree_chart"]["window7_is_hamming743_cylinder"])
        self.assertTrue(full["ut6_ut7_rankfree_chart"]["ut2_non_xor_forbid_observation_recursion"])
        self.assertEqual(full["asymmetric_window_resolution"]["forward_contacts_to_resolve_phase"], 3)
        self.assertEqual(full["asymmetric_window_resolution"]["backward_contacts_to_resolve_phase"], 8)
        self.assertTrue(full["asymmetric_window_resolution"]["covariant_743_window_transport"]["frozen_h_failing_twin_disagrees"])
        self.assertFalse(full["q160_typed_atlas"]["noncommuting_twin"]["path_independent"])
        self.assertTrue(full["c09_open_mway_striping"]["asymmetric_determined"]["shrinks_past_triad"])
        self.assertEqual(full["c09_open_mway_striping"]["polarity_conflict_twin"]["target_relative_defect_count"], 1)

        # Top-level exports + ClosureEngine analyze() + Anti-Topography Gate
        for sym in (
            "RawLeaf",
            "RawNode",
            "h_inf_rankfree",
            "check_delayed_observation_congruence",
            "audit_typed_interpretation_atlas",
            "audit_asymmetric_window_resolution",
            "audit_open_mway_interference_striping",
            "audit_unbounded_tessellation_and_cartography",
            "tessellation",
        ):
            self.assertIn(sym, rp.__all__)
            self.assertIsNotNone(getattr(rp, sym))

        tree = RawNode("add", RawLeaf(35), RawLeaf(17))
        self.assertTrue(
            verify_root_telescoping(
                tree, DEFAULT_BIT_OPS, h_inf_rankfree, add_fn=lambda a, b: a ^ b, sub_fn=lambda a, b: a ^ b, zero=0
            )["ut1_exact"]
        )
        an_tree = analyze({"tessellation_tree": tree})
        self.assertEqual(an_tree["persistence"], Persistence.CLOSED)
        self.assertTrue(an_tree["packet"]["double_entry_verified"])

        an_aw = analyze({"asymmetric_window": {"m": 7, "b": 10}})
        self.assertEqual(an_aw["persistence"], Persistence.CLOSED)
        self.assertTrue(an_aw["packet"]["double_entry_verified"])

        # CLI `tessellate` and `perspective --tessellation`
        buf_ts = io.StringIO()
        with contextlib.redirect_stdout(buf_ts):
            rc_ts = rp.cli_main(["tessellate", "--all", "--summary"])
        self.assertEqual(rc_ts, 0)
        self.assertIn("all_exact    : True", buf_ts.getvalue())
        self.assertIn("fwd=3 vs bwd=8", buf_ts.getvalue())

        buf_per = io.StringIO()
        with contextlib.redirect_stdout(buf_per):
            rc_per = rp.cli_main(["perspective", "--tessellation", "--summary"])
        self.assertEqual(rc_per, 0)
        self.assertIn("tessellation : all_exact=True", buf_per.getvalue())
        self.assertIn("asym(7,10)=fwd:3/bwd:8", buf_per.getvalue())

        # User-driven tessellate CLI modes: UT2 early-collapse trap, UT3 Catalan fan, UT6 cylinder tower, UT8b spectral gap
        for cli_args, expected_tok in (
            (["tessellate", "--check-ut2", "add", "--lens", "quantize:1", "--summary"], "DELAY_OBSERVATION_UNTIL_TERMINAL"),
            (["tessellate", "--check-ut2", "add", "--lens", "mod:7", "--summary"], "CONGRUENCE_ADMISSIBLE"),
            (["tessellate", "--reassociate", "add", "--leaves", "3,5,7,11", "--summary"], "C_(n-1)=5 trees"),
            (["tessellate", "--cylinder-tower", "257", "--summary"], "stabilizes_at_r=4"),
            (["tessellate", "--ut8b", "--spectrum", "0,3,7,11", "--summary"], "Delta=3"),
        ):
            buf_m = io.StringIO()
            with contextlib.redirect_stdout(buf_m):
                rc_m = rp.cli_main(cli_args)
            self.assertEqual(rc_m, 0, cli_args)
            self.assertIn(expected_tok, buf_m.getvalue(), cli_args)

    def test_anti_hall_of_mirrors(self) -> None:
        import contextlib
        import io
        import tempfile

        from relative_perspectives.closure import check_topography_necessity
        from relative_perspectives.tessellation import (
            audit_anti_hall_of_mirrors,
            audit_falsifier_non_vacuity,
            audit_reflexive_echo_drift,
            detect_downstream_consensus_mirage,
        )

        # 1. Full 4-pillar Anti-Hall-of-Mirrors audit
        am = audit_anti_hall_of_mirrors()
        self.assertTrue(am["all_exact"])
        self.assertEqual(am["pillar_1_consensus_mirage"]["verdict"], "DOWNSTREAM_CONSENSUS_MIRAGE")
        self.assertEqual(am["pillar_1_consensus_mirage"]["effective_basis_count"], 1)
        self.assertEqual(am["pillar_1_transverse_break"]["total_shared_blind_pair_count"], 0)
        self.assertEqual(am["pillar_2_reflexive_echo_trap"]["first_divergence_step"], 2)
        self.assertTrue(am["pillar_2_reflexive_echo_trap"]["mirror_trapped_in_false_cycle"])
        self.assertTrue(am["pillar_2_congruent_control"]["mirror_drift_free"])
        self.assertEqual(am["pillar_3_vacuous_mirror_caught"]["verdict"], "HALL_OF_MIRRORS_VACUOUS")
        self.assertEqual(am["pillar_3_separating_check_certified"]["verdict"], "SEPARATING")

        # 2. Top-level exports + ClosureEngine + Anti-Topography mirror gate
        for sym in (
            "detect_downstream_consensus_mirage",
            "audit_reflexive_echo_drift",
            "audit_falsifier_non_vacuity",
            "audit_anti_hall_of_mirrors",
        ):
            self.assertIn(sym, rp.__all__)
            self.assertIsNotNone(getattr(rp, sym))

        views_echo = {"m4": [x % 4 for x in range(8)], "m2": [x % 2 for x in range(8)]}
        views_indep = {"m4": [x % 4 for x in range(8)], "q4": [x // 4 for x in range(8)]}
        self.assertEqual(analyze({"consensus_mirage": views_echo})["persistence"], Persistence.DISPLACEABLE)
        self.assertEqual(analyze({"consensus_mirage": views_indep})["persistence"], Persistence.CLOSED)
        self.assertEqual(check_topography_necessity("mirror", views_echo)["verdict"], "MINIMAL_SURVIVING_RESIDUAL_ONLY")
        self.assertEqual(check_topography_necessity("mirror", views_indep)["verdict"], "DISSUADE_ADDED_TOPOGRAPHY")
        self.assertEqual(analyze({"anti_hall_of_mirrors": True})["persistence"], Persistence.CLOSED)

        # 3. CLI `anti-mirror` (default 4-pillar, inline JSON views, and real CSV file)
        buf_am = io.StringIO()
        with contextlib.redirect_stdout(buf_am):
            rc_am = rp.cli_main(["anti-mirror", "--summary"])
        self.assertEqual(rc_am, 0)
        self.assertIn("DOWNSTREAM_CONSENSUS_MIRAGE", buf_am.getvalue())
        self.assertIn("HALL_OF_MIRRORS_VACUOUS", buf_am.getvalue())

        buf_v = io.StringIO()
        with contextlib.redirect_stdout(buf_v):
            rc_v = rp.cli_main(["anti-mirror", "--views", '{"a":[0,1,2,3,0,1,2,3],"b":[0,1,0,1,0,1,0,1]}', "--summary"])
        self.assertEqual(rc_v, 0)
        self.assertIn("1 downstream echoes", buf_v.getvalue())

        with tempfile.TemporaryDirectory() as tmp:
            csv_p = Path(tmp) / "mirrors.csv"
            csv_p.write_text("row_id,const_c,m4,m2,flag\n1,K,0,0,1\n2,K,1,1,0\n3,K,2,0,0\n4,K,3,1,0\n5,K,0,0,1\n6,K,1,1,0\n", encoding="utf-8")
            buf_c = io.StringIO()
            with contextlib.redirect_stdout(buf_c):
                rc_c = rp.cli_main(["anti-mirror", "--csv", str(csv_p), "--summary"])
            self.assertEqual(rc_c, 0)
            self.assertIn("DOWNSTREAM_CONSENSUS_MIRAGE", buf_c.getvalue())
            self.assertIn("skipped_addr=['row_id']", buf_c.getvalue())
            self.assertIn("skipped_const=['const_c']", buf_c.getvalue())

            # Workbench inspect() automatically flags READER echoes while skipping ADDRESS & CONSTANT columns
            rep_csv = rp.inspect(csv_p, target_col="flag")
            em = rep_csv["answer"]["downstream_echo_mirrors"]
            self.assertTrue(em["mirage_detected"])
            self.assertEqual(em["skipped_address_views"], ("row_id",))
            self.assertEqual(em["skipped_constant_views"], ("const_c",))
            self.assertEqual(em["effective_reader_basis"], ("m4",))

        # 4. Operating Operators (Order, Offset, Ordinal, Others) API + CLI --operators
        ops = rp.audit_operating_operators()
        self.assertTrue(ops["all_exact"])
        self.assertTrue(ops["order"]["exact"] and ops["offset"]["exact"] and ops["ordinal"]["exact"] and ops["others"]["exact"])
        buf_op = io.StringIO()
        with contextlib.redirect_stdout(buf_op):
            rc_op = rp.cli_main(["anti-mirror", "--operators", "--summary"])
        self.assertEqual(rc_op, 0)
        self.assertIn("all_exact    : True", buf_op.getvalue())
        self.assertIn("ordinal      : exact=True", buf_op.getvalue())

        # 5. Glass-box method transparency (--explain), real-data UT2 collapse, user drift, supercharged matrix & sequence
        rep_fib = rp.inspect([1, 1, 2, 3, 5, 8, 13, 21])
        self.assertEqual(rep_fib["answer"]["minimal_recurrence"]["next_predicted_term"], Fraction(34))
        self.assertIn("Method        :", rep_fib.summary())
        self.assertIn("Check witness :", rep_fib.explain())

        rep_osc = rp.inspect([1, 0, -1, 0, 1, 0])
        self.assertEqual(rep_osc["kind"], "rational_recurrence_sequence")
        self.assertEqual(rep_osc["answer"]["minimal_recurrence"]["next_predicted_term"], Fraction(-1))

        rep_sym = rp.inspect([[2, 1], [1, 2]])
        self.assertEqual(rep_sym["answer"]["symmetric_charpoly_inertia"]["inertia"], (2, 0, 0))
        self.assertTrue(rep_sym["answer"]["lll_reduced_basis"]["all_exact"])
        self.assertEqual(rep_sym["answer"]["flat_view_stretch_curl"]["det_J"], Fraction(3))

        tbl_frac = [
            {"id": 1, "group": "A", "amt": "0.6", "y": 1},
            {"id": 2, "group": "A", "amt": "0.6", "y": 0},
            {"id": 3, "group": "B", "amt": "0.6", "y": 1},
        ]
        rep_tf = rp.inspect(tbl_frac, target_col="y")
        self.assertIsNotNone(rep_tf["answer"]["first_conflict_witness"])
        self.assertEqual(len(rep_tf["answer"]["numeric_early_collapse_traps"]), 1)
        self.assertEqual(rep_tf["answer"]["numeric_early_collapse_traps"][0]["early_collapse_drift"], 1)

        for cli_args, expected_tok in (
            (["solve", "2x + 4y = 1; 6y = 6", "--explain"], "Measures (FOR):"),
            (["tessellate", "--collapse-data", "0.6,0.6,0.6", "--summary"], "EARLY_COLLAPSE_DISTORTS_AGGREGATE"),
            (["anti-mirror", "--drift", "--delta", "3/4", "--summary"], "REFLEXIVE_ECHO_DRIFT_DETECTED"),
            (["anti-mirror", "--drift", "--delta", "2", "--modulus", "7", "--summary"], "MIRROR_EXACT_ZERO_DRIFT"),
        ):
            buf_g = io.StringIO()
            with contextlib.redirect_stdout(buf_g):
                rc_g = rp.cli_main(cli_args)
            self.assertEqual(rc_g, 0, cli_args)
            self.assertIn(expected_tok, buf_g.getvalue(), cli_args)

    def test_delta_packet_replays_without_source_frames(self) -> None:
        histories = ([100, 100, 101, 101], [102, 102, 103, 103],
                     [100, 100, 101, 101, 101], [-3, 0, -1], [0], [-5, -5])
        packets = [rp.continuous_delta_stream(frames) for frames in histories]
        self.assertEqual(packets[0]["routed_deltas"], packets[1]["routed_deltas"])
        self.assertEqual(packets[0]["routed_deltas"], packets[2]["routed_deltas"])
        for frames, packet in zip(histories, packets):
            with self.subTest(frames=frames):
                value = packet["initial_frame"]
                replay = []
                for event in packet["routed_deltas"]:
                    replay.extend([value] * (event["index"] - len(replay)))
                    value ^= event["delta"]
                replay.extend([value] * (packet["frame_count"] - len(replay)))
                self.assertEqual(replay, frames)
                self.assertTrue(packet["exact_roundtrip"])

    def test_bitspace_playdough_and_self_audit(self) -> None:
        import contextlib
        import io

        # 1. Master pure-bitwise, emergent Mersenne, visionOS phase/layout, RRNS CRT & self-audit
        res = rp.audit_bitspace_playdough()
        self.assertTrue(res["all_exact"])
        self.assertTrue(res["package_self_audit"]["all_exact"])
        self.assertTrue(res["package_self_audit"]["static_method_prose_eliminated"])
        self.assertEqual(res["package_self_audit"]["discovered_suite_count"], 101)
        self.assertEqual(res["package_self_audit"]["lean_inventory"]["theorem_count"], 77)
        self.assertEqual(res["package_self_audit"]["lean_inventory"]["sorry_count"], 0)
        self.assertEqual(res["package_self_audit"]["broken_exports"], ())
        self.assertEqual(res["package_self_audit"]["host_path_leaks"], ())

        # 2. Live CLI modes for bitspace
        for cli_args, expected_tok in (
            (["bitspace", "--summary"], "all_exact    : True"),
            (["bitspace", "--self-audit", "--summary"], "static_prose_eliminated=True"),
            (["bitspace", "--classify", "add", "--summary"], "name=ADD | code4=5"),
            (["bitspace", "--classify", "mul", "--summary"], "in_span=False"),
            (["bitspace", "--layout", "10,20,30,255,40,50,60,255", "30,20,10,255,60,50,40,255", "--summary"], "PURE_LAYOUT_DISPLACEMENT"),
            (["bitspace", "--phase", "0,10,20,0,10,20,0,10,20", "--summary"], "dominant_pitch=3"),
            (["bitspace", "--crt", "142857", "--perturb", "2:3", "--summary"], "SINGLE_CHANNEL_HEALED"),
            (["bitspace", "--crt", "142857", "--perturb", "0:5,3:4", "--summary"], "UNRESOLVED_MULTI_CHANNEL"),
        ):
            buf_b = io.StringIO()
            with contextlib.redirect_stdout(buf_b):
                rc_b = rp.cli_main(cli_args)
            self.assertEqual(rc_b, 0, cli_args)
            self.assertIn(expected_tok, buf_b.getvalue(), cli_args)


if __name__ == "__main__":
    unittest.main()
