"""Independent witnesses for exact bounded graph diagnosis and calibration."""
from fractions import Fraction as F
from itertools import combinations, product
import json
import subprocess
import sys
import unittest

import exact_residuals as er

DIAMOND = [(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)]


class BoundedGraphTests(unittest.TestCase):
    def test_signed_denominators_in_graph_and_table_readings(self):
        from relative_perspectives.tables import load_any_dataset

        for literal, expected in (("7/-2", F(-7, 2)), ("-7/-2", F(7, 2)),
                                  ("7/+2", F(7, 2)), ("0/-2", F(0))):
            edge = [(0, 1, literal)]
            self.assertEqual(er.hodge_helmholtz_graph_solve(2, edge)["potential_phi"], (0, expected))
            case, = er.bounded_graph_faults(2, edge, noise=0, max_faults=0)["cases"]
            self.assertEqual(case["relative_to_zero"][1], (expected, expected))
            columns, rows = load_any_dataset(f"rise\n{literal}\n", fmt="csv")
            self.assertEqual((columns, rows), (("rise",), [(expected,)]))
        for bad in ("7/0", "7/+0", "7/-0"):
            edge = [(0, 1, bad)]
            with self.assertRaisesRegex(er.PRCTInputError, "zero denominator"):
                er.hodge_helmholtz_graph_solve(2, edge)
            with self.assertRaisesRegex(er.PRCTInputError, "zero denominator"):
                er.bounded_graph_faults(2, edge, noise=0)
            with self.assertRaisesRegex(er.PRCTInputError, "zero denominator"):
                load_any_dataset(f"rise\n{bad}\n", fmt="csv")

    def test_sixth_measurement_at_the_fitted_height(self):
        def diagnose(edges):
            return er.sparse_cographic_fault_decode(4, edges, max_faults=1)

        diamond = diagnose(DIAMOND)
        rivals = {h["potential_phi"][3]: h["fault_edges"] for h in diamond["hypotheses"]}
        self.assertEqual(rivals, {10: (3,), 15: (1,)})
        for height, fault in rivals.items():
            complete = diagnose(DIAMOND + [(0, 3, height)])
            self.assertEqual(complete["cut_distance_lambda"], 3)
            self.assertEqual([h["fault_edges"] for h in complete["hypotheses"]], [fault])
        fitted = diamond["l2_smeared_potential_phi"]
        self.assertEqual(fitted, (0, F(29, 8), F(51, 8), F(25, 2)))
        middle = diagnose(DIAMOND + [(0, 3, fitted[3])])
        self.assertEqual(middle["l2_smeared_potential_phi"], fitted)
        self.assertEqual(middle["status"], "exceeded_max_faults")

    def test_probe_and_return(self):
        report = er.bounded_graph_faults(4, DIAMOND, noise="1/5")
        self.assertEqual(report["forced_faults"], ())
        self.assertEqual(report["best_probe"], {
            "pair": (1, 3), "error_below": F(11, 5),
            "by_case": ((F(58, 5), F(62, 5)), (F(34, 5), F(36, 5))),
        })
        for y, r, forced in [(7, 2, (3,)), (12, 2, (1,)), ("47/5", "11/5", ()),
                             ("47/5", "219/100", None)]:
            got = er.bounded_graph_faults(4, DIAMOND, noise="1/5", trusted=[(1, 3, y, r)])
            self.assertEqual(got["forced_faults"], forced)

    def test_one_joint_output(self):
        from examples.catch_four_lies import compatible_edges, triangle_outputs
        for e in [F(5, 4), F(4, 3), F(10, 7), F(3, 2), F(19, 12)]:
            g, h = 5-3*e, 4*e-5
            self.assertIsNone(er.bounded_graph_faults(4, DIAMOND, noise=e)["best_probe"])
            def witness(x, y, fault):
                phi = (0, 3+e, 7+x+y-g, 10+2*e+x)
                bad = [i for i, (u, v, d) in enumerate(DIAMOND) if abs(phi[v]-phi[u]-d) > e]
                self.assertEqual(bad, [fault])
                output = triangle_outputs(phi, e)
                self.assertEqual(output, triangle_outputs([7+v for v in phi], e))
                self.assertEqual(compatible_edges(output[1], 0, e), (fault,))
                return phi, output
            worlds = [witness(g, 0, 1), witness(0, g, 3), witness(0, 0, 4)]
            for (p, _), (q, _) in combinations(worlds, 2):
                diff = [a-b for a, b in zip(p, q)]
                self.assertEqual(max(diff)-min(diff), g)
            self.assertEqual([v for _, v in worlds], [(g/2, g/2), (-g/2, -g/2), (0, 0)])
            self.assertEqual(compatible_edges(g/4, g/4, e), (1, 4))
            self.assertEqual(compatible_edges(-g/4, g/4, e), (3, 4))
            self.assertEqual(witness(-h, 0, 4)[1], (-h/2, 0))
            self.assertEqual(witness(0, -h, 4)[1], (h/2, 0))
            witness(0, g+e, 3)
            witness(-2*e, g+2*e, 3)
            delta = g/4
            for i, (p, _) in enumerate(worlds):
                fault = (1, 3, 4)[i]
                for shift in product((0, delta), repeat=4):
                    shifted = [x+z for x, z in zip(p, shift)]
                    code = triangle_outputs(shifted, e, delta)[1]
                    self.assertEqual(code, (g/4, -g/4, 0)[i])
                    for noise in (-g/9, g/9):
                        self.assertEqual(compatible_edges(code+noise, g/9, e, delta), (fault,))
            self.assertEqual(compatible_edges(g/8, g/8, e, delta), (1, 4))
            with self.assertRaises(ValueError):
                triangle_outputs(worlds[0][0], e, g/2)
            if g <= h:
                self.assertEqual(witness(0, -g, 4)[1][0], worlds[0][1][0])
        with self.assertRaises(ValueError):
            compatible_edges(0, 0, F(5, 3))

    def test_k4_sharp_threshold(self):
        # Two worlds: phi = (0,0,0,0) and (0,4,2,2). Both explain the
        # observations to within one, except for a +6 fault in the first.
        for eps in (F(1, 20), F(1, 5), F(1)):
            for j in range(6):
                pairs = list(combinations(range(4), 2))
                u, v = pairs[j]
                alt = [2, 2, 2, 2]
                alt[u], alt[v] = 0, 4
                for delta in (0, F(1, 1000)):
                    data = [(a, b, (5 + delta if i == j else F(alt[b] - alt[a], 2)) * eps)
                            for i, (a, b) in enumerate(pairs)]
                    out = er.bounded_graph_faults(4, data, noise=eps)
                    self.assertEqual(out["forced_faults"], (j,) if delta else ())
                    if not delta:
                        self.assertEqual(out["cases"][0]["excluded"], ())

    def test_exhaustive_triangle_against_integer_grid(self):
        # Every surviving tree has path length <= 2. Integer difference
        # bounds attain their extrema at integer potentials in [-6, 6].
        pairs = [(0, 1), (1, 2), (0, 2)]
        for ys in product(range(-2, 3), repeat=3):
            edges = [(u, v, y) for (u, v), y in zip(pairs, ys)]
            result = er.bounded_graph_faults(3, edges, noise=1)
            oracle = {}
            for skip in ((), (0,), (1,), (2,)):
                worlds = [(0, x, z) for x, z in product(range(-6, 7), repeat=2)
                          if all(i in skip or abs((x, z-x, z)[i] - y) <= 1
                                 for i, y in enumerate(ys))]
                if worlds:
                    oracle[skip] = tuple((min(col), max(col)) for col in zip(*worlds))
            self.assertEqual({c["excluded"]: c["relative_to_zero"] for c in result["cases"]}, oracle)
            self.assertIsNone(result["best_probe"])

    def test_parallel_free_and_infeasible(self):
        self.assertEqual(er.bounded_graph_faults(2, [(0, 1, 1)], noise=0)["cases"][1]
                         ["relative_to_zero"], ((0, 0), None))
        conflict = [(0, 1, 1), (1, 0, -4)]
        self.assertIsNone(er.bounded_graph_faults(2, conflict, noise=1, max_faults=0)["forced_faults"])
        self.assertEqual(er.bounded_graph_faults(2, conflict, noise=1)["best_probe"]["error_below"], F(1, 2))
        self.assertEqual(er.bounded_graph_faults(1, [(0, 0, 2)], noise=1)["forced_faults"], (0,))
        # A consistent pair still permits either deletion under a larger budget.
        redundant = er.bounded_graph_faults(2, [(0, 1, 0), (0, 1, 1)], noise=1)
        self.assertEqual(len(redundant["cases"]), 3)
        self.assertIsNone(redundant["best_probe"])
        for invalid in (True, 0.2, -1, "1/0"):
            with self.assertRaises(er.PRCTInputError):
                er.bounded_graph_faults(4, DIAMOND, noise=invalid)

    def test_no_decision_before_repair(self):
        first = er.ClosureEngine.close(DIAMOND)["trace"][0]["packet"]
        self.assertFalse(first["recomposed_exact"])
        self.assertIn("2 minimum repairs", first["minimal_discriminator"])
        impossible = er.ClosureEngine.close([(0, 1, i) for i in range(5)])["final_packet"]
        self.assertEqual(impossible["persistence"], er.Persistence.INCOMPATIBLE)
        self.assertFalse(impossible["recomposed_exact"])
        clean = er.ClosureEngine.run_step({"cographic_repair": [(0, 1, 3), (1, 2, 7), (0, 2, 10)]})
        self.assertEqual(clean["details"]["fault_values"], {})
        self.assertTrue(clean["packet"]["recomposed_exact"])

    def test_independent_readings_share_one_repair(self):
        def forced(*checks):
            return er.bounded_graph_faults(4, DIAMOND, noise="1/5", trusted=checks)["forced_faults"]

        low = (1, 3, 7, 2)
        high = (1, 3, 12, 2)
        self.assertEqual(forced(low), (3,))
        self.assertEqual(forced(high), (1,))
        self.assertIsNone(forced(low, high))
        self.assertEqual(forced(low, (3, 1, -7, 2)), (3,))
        exact = er.bounded_graph_faults(4, DIAMOND, noise=0)
        self.assertEqual([case["relative_to_zero"][3] for case in exact["cases"]],
                         [(F(15), F(15)), (F(10), F(10))])

    def test_trusted_intervals_follow_each_exclusion(self):
        command = [sys.executable, "-B", "-m", "exact_residuals", "holonomy-mesh",
                   "--edges", "[[1,2,7],[1,2,12]]", "--max-faults", "1",
                   "--noise", "1", "--trusted", "[[1,2,9,5],[2,1,-9,5]]"]
        cases = json.loads(subprocess.check_output(command))["bounded_faults"]["cases"]
        self.assertEqual([case["excluded"] for case in cases], [[0], [1]])
        self.assertTrue(all(case["relative_to_zero"] == [[0, 0], None, None] for case in cases))
        self.assertEqual([[c["interval"] for c in case["trusted_differences"]] for case in cases],
                         [[[11, 13], [-13, -11]], [[6, 8], [-8, -6]]])
        report = subprocess.check_output(command + ["--summary"], text=True)
        self.assertIn("excluding [0], difference [1, 2]: [11, 13]", report)
        self.assertIn("excluding [1], difference [2, 1]: [-8, -6]", report)

    def test_loop_signatures_require_one_joint_transport_repair(self):
        edges = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]

        def diagnose(scales):
            graph = [(u, v, [[s]]) for (u, v), s in zip(edges, scales)]
            return er.nonabelian_graph_holonomy(4, graph)["single_fault_diagnosis"]

        good = diagnose([1, 1, 1, 2, 2, 1])
        self.assertEqual(good["recovered_fault_edge"], 0)
        self.assertEqual(good["recovered_true_transport"], [[F(1, 2)]])
        self.assertTrue(good["verified_zero_holonomy_after_repair"])
        for readings in ([1, 1, 1, 2, 3, 1], [1, 1, 1, 2, 3, 2]):
            self.assertEqual(diagnose(readings), {"status": "INCOMPATIBLE_WITH_SINGLE_FAULT", "implicated_edges": ()})
        flat = diagnose([1] * 6)
        self.assertEqual(flat["undetectable_fault_edges"], ())
        bridge = diagnose([2])
        self.assertEqual(bridge["status"], "FLAT_ZERO_CURVATURE")
        self.assertEqual(bridge["undetectable_fault_edges"], (0,))

    def test_loop_coordinates_have_a_domain(self):
        def loop(matrix):
            return er.nonabelian_graph_holonomy(1, [(0, 0, matrix)], locate_single_fault=False)

        for matrix in ([[2, 0, 0], [0, F(1, 2), 0], [0, 0, 1]],
                       [[-1, 0, 0], [0, 1, 0], [0, 0, 1]],
                       [[-1, 0, 0], [0, -1, 0], [0, 0, 1]]):
            with self.assertRaises(er.PRCTInputError):
                er.cayley_so3_inverse_gibbs(matrix)
            result = loop(matrix)
            self.assertFalse(result["is_globally_flat"])
            self.assertIsNone(result["chords"][0]["additive_loop_sum"])
            self.assertFalse(result["abelian_blind_curvature_detected"])
        self.assertIsNone(loop([[1, 0], [0, 2]])["chords"][0]["additive_loop_sum"])
        self.assertTrue(loop([[2, 0], [0, 1]])["abelian_blind_curvature_detected"])
        rotation = er.cayley_so3_rational(1, 2, 3)
        self.assertEqual(loop(rotation)["chords"][0]["additive_loop_sum"], (1, 2, 3))
        self.assertEqual(loop(er.cayley_so3_rational(0, 0, 0))["chords"][0]["additive_loop_sum"], (0, 0, 0))

    def test_affine_translations_along_the_same_path(self):
        for scale, shift in product((1, 3), (-2, 1)):
            for stored_backwards in (False, True):
                edge = ((1, 0, [[F(1, 2), -1], [0, 1]]) if stored_backwards
                        else (0, 1, [[2, 2], [0, 1]]))
                edges = [edge, (1, 2, [[scale, shift], [0, 1]]), (0, 2, [[1, 0], [0, 1]])]
                report = er.nonabelian_graph_holonomy(3, edges, locate_single_fault=False)
                chord, = report["chords"]
                # Follow 1 -> 2 -> 0 -> 1. The last map on that walk is 2x+2.
                self.assertEqual(chord["affine_path_translation_sum"], shift + 2)
                self.assertEqual(chord["holonomy_H_c"], [[2*scale, shift + 2*scale], [0, 1]])
                stored_sum = shift + (1 if stored_backwards else 2)
                self.assertEqual(chord["additive_loop_sum"], (stored_sum,))
                self.assertEqual(report["abelian_blind_curvature_detected"], stored_sum == 0)

    def test_cli_preserves_vertex_identity(self):
        command = [sys.executable, "-B", "-m", "exact_residuals", "holonomy-mesh", "--edges"]
        for flags in ([], ["--noise", "0"]):
            with self.subTest(flags=flags):
                output = subprocess.check_output(command + ["[[0,1,4]]"] + flags)
                self.assertTrue(json.loads(output)["hodge_helmholtz"]["exact_conservative"])
                loop = subprocess.check_output(command + ["[[0,1,4],[1,1,3]]"] + flags)
                self.assertEqual(json.loads(loop)["hodge_helmholtz"]["r_curl"], [0, 3])
            for u, v, name in ((False, 1, "u"), (0, 1.9, "v"), (0, "1", "v")):
                with self.subTest(flags=flags, u=u, v=v):
                    result = subprocess.run(command + [json.dumps([[u, v, 4]])] + flags,
                                            capture_output=True, text=True)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(f"{name} must be an exact int", result.stderr)

    def test_network_report_uses_the_supplied_graph(self):
        network = {"num_vertices": 2, "edges": [(0, 1, 4), (1, 1, 3)], "max_faults": 1}
        report = er.check_topography("network", network)
        self.assertEqual(report["repaired_potentials"], (0, 4))
        for change in ({"edges": [(0, 1.9, 4), (1, True, 3)]},
                       {"num_vertices": 2.9}, {"max_faults": True}):
            with self.subTest(change=change), self.assertRaises(er.PRCTInputError):
                er.check_topography("network", {**network, **change})

    def test_cli(self):
        out = subprocess.check_output([
            sys.executable, "-B", "-O", "-m", "exact_residuals", "holonomy-mesh",
            "--edges", json.dumps(DIAMOND), "--max-faults", "1", "--noise", "1/5",
            "--trusted", "[[1,3,7,2]]",
        ])
        self.assertEqual(json.loads(out)["bounded_faults"]["forced_faults"], [3])

    def test_trusted_with_unspecified_ordinary_error(self):
        # Vertices 1,2,3 have no bounded connection to vertex zero. The third
        # reading still sharpens the first two when all are imposed together.
        checks = [(1, 2, 7, 2), (2, 3, 4, 1), (1, 3, 8, 0)]
        command = [sys.executable, "-B", "-m", "exact_residuals", "holonomy-mesh",
                   "--num-vertices", "3", "--summary", "--trusted"]
        for measurements, difference, unbounded in (
            ([[0, 1, 0, 0]], "trusted difference [0, 1]: [0, 0]", "[2]"),
            ([[1, 2, 8, 0]], "trusted difference [1, 2]: [8, 8]", "[1, 2]"),
        ):
            report = subprocess.check_output(command + [json.dumps(measurements)], text=True)
            self.assertIn(difference, report)
            self.assertIn(f"vertices unbounded relative to vertex 0: {unbounded}", report)
        conflict = subprocess.check_output(command + ["[[0,1,0,0],[0,1,1,0]]"], text=True)
        self.assertIn("no repair fits", conflict)
        self.assertNotIn("vertices unbounded", conflict)
        for flags in (["--edge-bounds", "0"], ["--locate-faults"]):
            request = [sys.executable, "-B", "-m", "exact_residuals", "holonomy-mesh",
                       "--trusted", json.dumps(checks), *flags]
            result = subprocess.run(request, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(flags[0] + " requires --edges", result.stderr)
        command = [sys.executable, "-B", "-m", "exact_residuals", "holonomy-mesh",
                   "--trusted", json.dumps(checks)]
        for flags, exclusions in [([], [[]]), (["--edges", "[[0,1,99]]"], [[], [0]])]:
            report = json.loads(subprocess.check_output(command + flags))["bounded_faults"]
            self.assertTrue(report["ordinary_noise_unbounded"])
            self.assertEqual([c["excluded"] for c in report["cases"]], exclusions)
            self.assertEqual(report["cases"][0]["relative_to_zero"], [[0, 0], None, None, None])
            self.assertEqual([c["interval"] for c in report["trusted_differences"]],
                             [[5, 5], [3, 3], [8, 8]])
        bad = er.bounded_graph_faults(4, DIAMOND, trusted=checks + [(1, 3, 9, 0)])
        self.assertIsNone(bad["trusted_differences"])
        self.assertIsNone(bad["forced_faults"])
        free = er.bounded_graph_faults(4, DIAMOND, trusted=[(1, 3, 7, 2)])
        self.assertEqual(len(free["cases"]), 6)
        self.assertEqual(free["forced_faults"], ())
        self.assertEqual(er.bounded_graph_faults(4, DIAMOND, noise=0, trusted=[(1, 3, 7, 2)])
                         ["forced_faults"], (3,))
