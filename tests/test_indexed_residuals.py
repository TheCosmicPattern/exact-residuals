"""End-to-end checks on the same indexed residuals with different evidence withheld."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product
import json
import subprocess
import sys
import unittest
from unittest.mock import patch

import exact_residuals as er
from relative_perspectives import _core, closure


def ranks(*masks, extra=()):
    """Row-reduce the actual cyclic shifts, without polynomial division."""
    basis = {}
    rows = [m[j:] + m[:j] for m in masks for j in range(len(m))]
    for reading in rows + list(extra):
        row = list(map(F, reading))
        for k in range(len(row)):
            x = row[k]
            if x and k in basis:
                row = [a - x*b for a, b in zip(row, basis[k])]
            elif x:
                basis[k] = [a/x for a in row]
                break
    return len(basis)


class IndexedResiduals(unittest.TestCase):
    def test_two_reconstructions_disagree_until_joined(self):
        # Neither receiver gets the raw vector, sum or mean.
        report = er.cowork_auto_pipeline([1, 2], mode="residuals")
        series = report["residual_analysis"]
        bridge = report["spectral_sturm_pade_thiele"]
        p = series["sn_pressure"]["pressure"]
        h0 = series["spectral_sturm_sexton"]["h0"]
        w = series["praat_outlier_weights"]
        atoms = bridge["empirical_atoms"]
        self.assertEqual(bridge["means_from_joint_readings"]["means"], (F(3,2),))
        self.assertEqual((p, h0, w), ((-1,1), 5, (F(7,5), F(13,5))))
        self.assertEqual(series["means_from_pressure_and_weights"]["means"], (F(1,6), F(3,2)))
        for shared in (dict(energy=h0), dict(atoms=atoms)):
            def means(*readings):
                return er.indexed_residual_means(p, weights=readings, **shared)["means"]
            self.assertEqual(means(), (F(-3,2), F(3,2)))
            self.assertEqual(means((0,w[0])), (F(3,2),))
            self.assertEqual(means((1,w[0])), (F(-3,2),))
            self.assertEqual(means((0,w[0]), (0,w[1])), ())
            self.assertEqual(means((0,w[0]), (0,w[0])), (F(3,2),))
        # A weight at zero centered displacement leaves both signs.
        self.assertEqual(er.indexed_residual_means(
            [-3,0,3], energy=14, weights=[(1,F(13,7))])["means"], (-2,2))

    def test_wrong_occurrence_in_receiver(self):
        from relative_perspectives import one
        original = one.analyze_arbitrary_residuals

        # Same signed total, indexed squares, poles and occurrence counts.
        # The other vector would change which measurements to buy.
        other = er.spectral_sturm_pade_thiele_bridge([-1,2,-3,1,2,3])
        with patch.object(one, "spectral_sturm_pade_thiele_bridge", return_value=other):
            with self.assertRaisesRegex(ArithmeticError, "another residual sequence"):
                er.cowork_auto_pipeline([1,-2,3,1,-2,3])

        def exchange(*args, **kwargs):
            data = original(*args, **kwargs)
            data["praat_outlier_weights"] = data["praat_outlier_weights"][::-1]
            return data

        # Even the opposite signed vector is a valid joint realization.
        # The receiving check must still reject it for the requested one.
        with patch.object(one, "analyze_arbitrary_residuals", exchange):
            with self.assertRaisesRegex(ArithmeticError, "this vector"):
                er.cowork_auto_pipeline([1,2], mode="residuals")
            with self.assertRaisesRegex(ArithmeticError, "this vector"):
                er.PRCTWhole.unfold([1,2])

    def test_withdrawals(self):
        recover = er.indexed_residual_means
        self.assertEqual(recover([0,0])["domain"], "all_rational")
        self.assertEqual(recover([0,0], weights=[(0,2)])["domain"], "nonzero_rational")
        self.assertEqual(recover([0,0], weights=[(0,1)])["means"], (0,))
        self.assertEqual(recover([0,0], weights=[(0,1),(1,2)])["domain"], "incompatible")
        self.assertEqual(recover([0,0], energy=1)["means"], ())  # no rational mean
        self.assertEqual(recover([0,0], atoms=[])["means"], (0,))
        with self.assertRaises(ValueError):
            recover([0,1])
        for index in (-1, False, 2):
            with self.assertRaises(ValueError):
                recover([-1,1], weights=[(index,1)])
        for v in product(range(-2,3), repeat=4):
            if len(set(v)) < 3:
                continue
            t = F(sum(v),4)
            p = tuple(4*(x-t) for x in v)
            # Select by pressure alone. The two smallest levels have
            # product different from minus the variance unless only two exist.
            i, j = (p.index(x) for x in sorted(set(p))[:2])
            w = [(k, 1+F(4*v[k]*v[k], sum(x*x for x in v))) for k in (i,j)]
            self.assertEqual(recover(p, weights=w)["means"], (t,), v)

    def test_same_poles_different_next_action(self):
        a, b = (1,-2,3,1,-2,3), (-1,2,-3,1,2,3)
        self.assertEqual(sum(a),sum(b))
        self.assertEqual(tuple(map(abs,a)),tuple(map(abs,b)))
        for v, rank, orders, rounds in ((a,3,(2,6),2), (b,6,(),1)):
            report = er.cowork_auto_pipeline(v, mode="residuals")
            series = report["residual_analysis"]
            bridge = report["spectral_sturm_pade_thiele"]
            self.assertEqual(bridge["recovered_thiele_poles"], (9,4,1))
            self.assertEqual(series["spectral_sturm_sexton"]["h0"], 28)
            self.assertEqual(bridge["empirical_atoms"], tuple((x,F(1,3)) for x in (3,2,1)))
            self.assertEqual(ranks(v),rank)
            unfolded = er.PRCTWhole.unfold(v)
            self.assertEqual(unfolded["rounds_executed"],rounds)
            first = unfolded["unfolding_rounds"][0]["summary"]
            self.assertEqual((first["cyclic_rank"],first["blind_orders_detected"]), (rank,orders))
        # These are different operators at length six.
        self.assertEqual(ranks((0,0,0,1,1,1)),4)
        for v in (a, (1,2,1,2,1,2), (1,-1), (0,0)):
            allowed = []
            for k in range(1,len(v)):
                changed = list(v)
                changed[0] += 1
                changed[k] -= 1
                if ranks(v, tuple(changed)) == len(v):
                    allowed.append(k)
            again = er.PRCTWhole.unfold(v)["unfolding_rounds"][1]["summary"]
            self.assertEqual(again["separating_transfer_steps"],tuple(allowed))
        self.assertEqual(er.analyze([1]*25)["persistence"],"UNVERIFIED")
        self.assertFalse(er.PRCTWhole.unfold(a, max_rounds=1)["fixpoint_reached"])

    def test_exchange_uses_the_actual_shifts(self):
        a = (1,-2,3,1,-2,3)
        self.assertEqual(Counter(ranks(a,b) for b in set(permutations(a))), {3:6,5:30,6:54})
        plan = er.PRCTWhole.unfold(a)["unfolding_rounds"][1]["summary"]["swap_example"]
        i, j = plan["positions"]
        b = list(a)
        b[i], b[j] = b[j], b[i]
        shifts = [b[k:] + b[:k] for k in range(6)]
        good = {s for s in combinations(range(6),3)
                if ranks(a, extra=[shifts[k] for k in s]) == 6}
        self.assertEqual(good, {tuple(sorted(t)) for t in product((0,3),(1,4),(2,5))})
        self.assertIn(plan["extra_shifts"],good)
        self.assertEqual(ranks(a,a[1:]+a[:1]),3)
        self.assertNotIn("swap_example",er.PRCTWhole.unfold([1,1])["unfolding_rounds"][1]["summary"])

    def test_changed_order_at_fixed_count(self):
        old = closure.cyclotomic_shunts_and_blind_modes
        def wrong(**kw):
            result = old(**kw)
            result["blind_mode_sieve"]["blind_orders"] = (3,6)
            return result
        with patch.object(closure, "cyclotomic_shunts_and_blind_modes", wrong):
            with self.assertRaisesRegex(ArithmeticError, "signed differences"):
                er.analyze_arbitrary_residuals([1,-2,3,1,-2,3])

    def test_mesh_selects_calibration_after_absorption(self):
        # The same 24 edges can leave 24 supplied weights or 25 potentials.
        for n, supplied, length in ((1,False,2), (23,False,24), (24,False,25), (24,True,24)):
            edges = [(0,i,F(1)) for i in range(1,n+1)]
            graph = er.PRCTCarrier(edges=edges, residuals=[F(1)]*n if supplied else [])
            result = er.PRCTSwissMultitool.synthesize(graph)
            values = result["steps"][1]["kept_primary"]["values"]
            self.assertEqual(len(values), length)
            certs = result["cross_blade_certificates"]
            self.assertTrue(certs["all_blades_ran_on_shared_carrier"])
            self.assertEqual("calibrate" in result["blades_executed"], length <= 24)
            self.assertEqual("live_cyclotomic_blind_orders" in certs, length <= 24)
        rows = [{"a": 0, "b": 0}, {"a": 1, "b": 1}]
        result = er.PRCTSwissMultitool.synthesize(rows)
        self.assertIn("live_cyclotomic_blind_orders",result["cross_blade_certificates"])
        rows = [{"a": "u", "b": "a"}, {"a": "w", "b": "d"}]
        result = er.PRCTSwissMultitool.synthesize(rows)
        self.assertNotIn("calibrate", result["blades_executed"])
        self.assertNotIn("live_cyclotomic_blind_orders",result["cross_blade_certificates"])

    def test_cut_and_normalization(self):
        for consumer in (er.cowork_auto_pipeline, er.PRCTWhole.unfold):
            with self.assertRaisesRegex(ValueError, "empty position"):
                consumer("1,,2")
        for v in ([1,2], [0,0], [1]*25):
            result = er.PRCTSwissMultitool.synthesize(v)
            self.assertEqual(result["steps"][0]["kept_primary"]["values"], tuple(v))
            certs = result["cross_blade_certificates"]
            if len(v) == 25:
                self.assertNotIn("live_cyclotomic_blind_orders", certs)
            elif any(v):
                self.assertEqual(certs["means_from_joint_readings"]["means"], (F(3,2),))
        v = (0,1,1,2,3,4,5,6,7)
        series = er.analyze_arbitrary_residuals(v)
        self.assertIsNone(series["spectral_sturm_sexton"])
        p = series["sn_pressure"]["pressure"]
        atoms = er.spectral_sturm_pade_thiele_bridge(v)["empirical_atoms"]
        self.assertEqual(atoms,tuple((x,F(1,6)) for x in range(7,1,-1)))
        self.assertEqual(er.indexed_residual_means(p, atoms=atoms, truncated=True)["means"], (F(29,9),))
        self.assertEqual(er.indexed_residual_means(p, atoms=atoms)["means"], ())

    def test_precision_and_multiplicity(self):
        gap = F(1,10**120)
        value = "1." + "0"*119 + "1"
        bridge = er.spectral_sturm_pade_thiele_bridge(["1", value])
        for mode in ("auto", "residuals"):
            report = er.cowork_auto_pipeline("[1,"+value+"]", mode=mode)
            joint = report["spectral_sturm_pade_thiele"]["means_from_joint_readings"]
            self.assertEqual(joint["means"], (1 + gap/2,))
        self.assertTrue(bridge["bridge_all_exact"])
        self.assertEqual(bridge["recovered_thiele_poles"], ((1+gap)**2,1))
        cmd = [sys.executable, "-B", "-m", "exact_residuals", "analyze-residuals"]
        raw = json.loads(subprocess.check_output(cmd+["1,"+value, "--json"]))
        self.assertEqual(tuple(map(F,raw["sn_pressure"]["pressure"])), (-gap,gap))
        self.assertNotEqual(subprocess.run(cmd+["1,,2"], capture_output=True).returncode, 0)
        # Include a repeated cut exactly at zero and two irrational roots.
        poly = [-2,0,1]
        factors = [0,0,F(-1,7),F(-1,7),F(3,5),1+gap]
        for x in factors:
            poly = [a-b*x for a,b in zip([0]+poly,poly+[0])]
        self.assertEqual(dict(_core._rational_roots_of_monic_q(poly)),Counter(factors))
