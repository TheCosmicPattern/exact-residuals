"""Compare the arrivals with each public account of the same numbered events."""
import http.client
import itertools
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from fractions import Fraction as Q
from pathlib import Path
from unittest.mock import patch

import exact_residuals as er
from relative_perspectives import geometry as geo, one, workbench
from relative_perspectives._core import PRCTInputError


ROOT = Path(__file__).resolve().parents[1]
TICKS = [0, 100, 300, 400]
REQUEST = {"arrivals": TICKS, "period": 100}


def altered(operation, omit=(), **replace):
    def inject(*args, **kwargs):
        result = operation(*args, **kwargs)
        timing = result.get("timing_jitter", result).get("arrival_timing")
        if timing is None:
            return result
        for key in omit:
            timing.pop(key, None)
        timing.update(replace)
        return result
    return inject


class Clock(unittest.TestCase):
    def test_inspection_entrances(self):
        for text in ("0,100,300,400", "[0,100,300,400]", "+0, 100, 300, 400"):
            report = er.inspect(text)
            self.assertEqual(report["kind"], "timing_sequence")
            self.assertEqual(report["answer"]["un_cycle_slip_indices"], (2, 3))
            self.assertIn("Across positive periods it is 25 at period 150", report.explain())
        self.assertEqual(er.inspect("0.1,0.2,0.3,0.4")["kind"], "weights_protection")
        for text in ("0,,100,300,400", "0,100,300,400,", ",0,100,300,400"):
            with self.assertRaisesRegex(PRCTInputError, "renumber"):
                er.inspect(text)
        below = "249." + "9"*120
        for literal, offset in ((below, 0), ("250", 1)):
            record = er.inspect('{"ticks":[0,100,' + literal + ',300],"period":100}')
            motion = record["answer"]["motion_commutator_ledger"]
            self.assertEqual(motion["timing_un_full_turn_slips"][2], offset)

    def test_live_entrances(self):
        # Send the actual browser envelope as well as a structured input.
        # Rounding before dispatch makes the opposite sides of a turn agree.
        with workbench.make_report_httpd() as server, tempfile.TemporaryDirectory() as folder:
            worker = threading.Thread(target=server.serve_forever, args=(0.02,))
            worker.start()

            def post(body, expected=200):
                conn = http.client.HTTPConnection(*server.server_address, timeout=10)
                try:
                    conn.request("POST", "/api/analyze", body, {"Content-Type": "application/json"})
                    response = conn.getresponse()
                    report = json.load(response)
                    self.assertEqual(response.status, expected, report.get("error"))
                    return report
                finally:
                    conn.close()

            try:
                for stamp, turn in (("249." + "9"*120, 0), ("250", 1)):
                    text = '{"ticks":[0,100,' + stamp + ',300],"period":100,"jitter_bound":2}'
                    name = Path(folder, "arrivals.json")
                    name.write_text(text, encoding="utf-8")
                    record = one.ClosureEngine.run_step(name)["details"]["motion_commutator_ledger"]
                    self.assertEqual(record["timing_un_full_turn_slips"][2], turn)
                    for wrapped, close in itertools.product((text, json.dumps(text)), (False, True)):
                        report = post('{"input":' + wrapped + ',"close":' + json.dumps(close) + '}')
                        data = report["answer"]
                        detail = data["final_result"] if close else data
                        offset = detail["motion_commutator_ledger"]["timing_un_full_turn_slips"]
                        self.assertEqual(offset[2], turn, "HTTP turn at the original precision")
                        self.assertIn("First turn change +1" if turn else "No whole-turn offset", report["headline"])
                        self.assertIn("No positive period", report["headline"])
                        self.assertEqual(report["packet"]["persistence"], "INCOMPATIBLE")
                        self.assertTrue(detail["fixpoint_reached"])
                post('{"input":{"ticks":[1,2],"arrivals":[1,3]}}', 400)
                post('{}', 400)
                post('{"input":{"ticks":[1,2]},"close":"false"}', 400)
                post('{"input":', 400)
            finally:
                server.shutdown()
                worker.join()

    def test_requested_clock(self):
        # An endpoint mean can fail when an admissible alternative exists.
        # Requiring that very period changes the answer to a strict request.
        conditions = (
            ({"jitter_bound": 25}, "CLOSED", "Possible periods [150, 150]"),
            ({"period": "400/3", "jitter_bound": 25}, "INCOMPATIBLE", "P=400/3 fails"),
            ({"period": 100, "jitter_bound": 50}, "CLOSED", "P=100 works"),
            ({"jitter_bound": 24}, "INCOMPATIBLE", "No positive period"),
            ({"shared_errors": [[1, 2]], "jitter_bound": 50}, "INCOMPATIBLE", "at least 100"),
            ({"shared_errors": [[0, 1]], "period": 150}, "INCOMPATIBLE", "required period"),
            ({"shared_errors": [[0, 1], [1, 2]]}, "INCOMPATIBLE", "preclude every"),
            ({"appointments": [0, 1, 3, 4]}, "CLOSED", "least bound is 0"),
            ({"epoch_id": 1}, "UNVERIFIED", "unchecked"),
            ({"epoch_id": 1, "last_epoch_id": 1}, "INCOMPATIBLE", "rejected"),
            ({"epoch_id": 1, "last_epoch_id": 0}, "CLOSED", "increase"),
        )
        for options, expected, phrase in conditions:
            for close in (True, False):
                report = er.inspect({"arrivals": TICKS, **options}, close=close)
                self.assertEqual(report["kind"], "timing_stream")
                self.assertIn(phrase, report["headline"])
                self.assertEqual(report["packet"]["persistence"], expected, "requested timing verdict")
        lanes = er.inspect({"arrivals8_ticks": list(range(8)), "expected8_ticks": [0]*8})
        self.assertIn("next ticks are (1, 2, 3, 4, 5, 6, 7, 8)", lanes["headline"])
        self.assertEqual(er.inspect({"ticks": TICKS, "marks": [2, 4, 6, 8]}, target_col="marks")
                         ["kind"], "tabular_dataset")

    def test_shared_continuation(self):
        # At 565 every earlier error can individually recur. No two
        # repeats can coexist because all four required periods differ.
        arrived = {"ticks": TICKS + [565], "jitter_bound": 50}
        row = one.cowork_auto_pipeline(arrived)["timing_jitter"]["arrival_timing"]
        candidates = (Q(565, 4), 155, Q(265, 2), 165)
        self.assertEqual(row["schedule_family"]["last_error_matches"], tuple(enumerate(candidates)),
                         "joint repeat witnesses")
        for i, p in enumerate(candidates):
            spec = {**arrived, "shared_errors": [(i, 4)]}
            record = one.PRCTSwissMultitool.reveal(spec)["motion_commutator_ledger"]["timing_shared_clock"]
            self.assertEqual(record["period"], p)
            self.assertIs(record["within_bound"], True)
            for j in range(i):
                pair = {**spec, "shared_errors": [(i, 4), (j, 4)]}
                self.assertEqual(er.inspect(pair)["packet"]["persistence"], "INCOMPATIBLE")
        for bound in (49, 50, 75, 100):
            request = {"ticks": TICKS, "shared_errors": [(1, 0)], "jitter_bound": bound}
            shared = one.cowork_auto_pipeline(request)["timing_jitter"]["arrival_timing"]["shared_clock"]
            self.assertEqual(shared["next_if_repeated"], (400, 400, 500, 500))
            self.assertEqual(shared["next_at_bound"], (500 - 2*bound, 400 + 2*bound) if bound >= 50 else ())
            with patch.object(one, "cowork_auto_pipeline",
                              altered(one.cowork_auto_pipeline, shared_clock={**shared, "groups": ((2, 3),)})):
                with self.assertRaisesRegex(PRCTInputError, "shared_clock"):
                    one.PRCTSwissMultitool.reveal(request)
        repeated = er.inspect({"ticks": TICKS, "period": 100, "shared_errors": [(1, 1)]})
        self.assertEqual(repeated["packet"]["persistence"], "CLOSED")
        self.assertEqual(repeated["answer"]["motion_commutator_ledger"]["timing_shared_clock"],
                         {"groups": ((1, 1),), "requirements": ()})
        for bad in (False, [0, 1], [(1,)], [(0, False)], [(0, 4)], "0,1"):
            with self.assertRaises(PRCTInputError):
                er.inspect({"ticks": TICKS, "shared_errors": bad})

    def test_joint_repeats(self):
        # At 565, error equality specifies a chord slope. Evaluate the
        # entire record there independently of the admissible-period hull.
        times = TICKS + [565]
        starts = {}
        for i in range(4):
            p = Q(times[-1] - times[i], 4-i)
            z = [t-j*p for j, t in enumerate(times)]
            starts[(p, (i,))] = (max(z)-min(z))/2
        self.assertEqual(tuple(starts.values()), (Q(235, 8), Q(65, 2), Q(135, 4), Q(95, 2)))
        for limit, change in itertools.product(starts.values(), (-Q(1, 10**120), 0, Q(1, 10**120))):
            bound = limit + change
            expected = tuple(pair for pair, need in starts.items() if need <= bound)
            got = er.inspect({"ticks": times, "jitter_bound": bound})
            answer = got["answer"]["motion_commutator_ledger"]["timing_last_error"]
            self.assertEqual(answer, {"repeats": expected, "new_possible": True}, "admitted repeats")
        cases = (
            (TICKS, {"jitter_bound": 25}, ((150, (1,)),), False),
            (times, {"jitter_bound": 25}, (), True),
            (times, {"jitter_bound": 50, "period": 150}, (), True),
            (times, {"shared_errors": [(1, 4)]}, ((155, (1,)),), False),
            (times, {}, tuple(starts), True),
            (times, {"period": 150, "shared_errors": [(1, 4)]}, None, None),
            (times, {"jitter_bound": 50, "shared_errors": [(0, 1)]}, None, None),
            (times, {"jitter_bound": 24}, None, None),
            (TICKS, {"appointments": (0, 1, 3, 4), "jitter_bound": 0}, ((100, (0, 1, 2)),), False),
            ([5, 4, 2, 1], {}, (), True),
        )
        for ticks, opts, groups, new in cases:
            expected = None if groups is None else {"repeats": groups, "new_possible": new}
            row = geo.decompose_jitter_vs_drift_and_carry(ticks, **opts)
            self.assertEqual(row["last_error"], expected)
            spec = {"ticks": ticks, **opts}
            with patch.object(one, "cowork_auto_pipeline", altered(one.cowork_auto_pipeline, omit=("last_error",))):
                self.assertEqual(one.PRCTSwissMultitool.reveal(spec)["motion_commutator_ledger"]
                                 ["timing_last_error"], expected)
            with patch.object(one, "cowork_auto_pipeline", altered(one.cowork_auto_pipeline, last_error={})):
                with self.assertRaisesRegex(PRCTInputError, "last_error"):
                    one.PRCTSwissMultitool.chain(spec, blades=("timing",))
        self.assertEqual(er.inspect(times)["answer"]["last_error"],
                         {"repeats": tuple(starts), "new_possible": True})

    def test_short_answer(self):
        report = er.inspect(TICKS)
        self.assertEqual(report["answer"]["un_cycle_slip_indices"], (2, 3), "affected events")
        for row in (report["answer"], report["details"]["timing_jitter"]["arrival_timing"]):
            self.assertEqual(row["un_full_turn_slips"], (0, 0, 1, 1))
            self.assertEqual(row["un_turn_changes"], ((2, 1),), "single onset")
            self.assertEqual(row["mean_drift_per_step"], Q(100, 3))
            self.assertEqual(row["period_source"], "first_modal_positive_gap")
        # A portable check when the recipient has no timestamps or detailed report.
        ans = report["answer"]
        compact = {"period": Q(ans["nominal_step_period"]), "steps": ans["sample_count"] - 1,
                   "ll19_step_residuals": ans["step_residuals"]}
        self.assertEqual(geo._checked_arrival_timing(compact)["un_cycle_slip_indices"], (2, 3))
        for lost in compact:
            with self.assertRaises(PRCTInputError):
                geo._checked_arrival_timing({k: v for k, v in compact.items() if k != lost})

    def test_consumers(self):
        tool = one.PRCTSwissMultitool
        chain = tool.chain(REQUEST, blades=("timing",))
        ambiguities = chain["carrier_summary"]["ambiguities"]
        self.assertEqual(len(ambiguities), 1, "carrier must keep the excursion")
        motion = tool.reveal(REQUEST, max_rounds=1)
        ledger = motion["motion_commutator_ledger"]
        self.assertEqual(ledger["timing_un_slips"], (2, 3), "motion events")
        self.assertEqual(motion["unfolding_rounds"][0]["summary"]["un_slips"], (2, 3))
        self.assertEqual(ambiguities[0]["un_slips"], (2, 3))
        for key, expected in (("un_turn_changes", ((2, 1),)), ("un_full_turn_slips", (0, 0, 1, 1)),
                              ("period", 100), ("period_source", "supplied")):
            self.assertEqual(ambiguities[0][key], expected)
            self.assertEqual(ledger["timing_" + key], expected)
        lane = tool.reveal({"affected8": 3})
        self.assertIsNone(lane["unfolding_rounds"][0]["summary"]["un_slips"])
        self.assertNotIn("timing_un_slips", lane["motion_commutator_ledger"])
        self.assertIsNone(lane["rest_closure_ledger"]["lane8_untime_rescue_exact"])
        self.assertIs(lane["rest_closure_ledger"]["lane8_mask_returned"], True)

    def test_ends_do_not_decide_uniformity(self):
        for t, shift in ((200, 0), (150, 0), (250, 1), (140, -1)):
            report = er.inspect([0, 100, t, 300])
            answer = report["answer"]
            self.assertEqual("uniform integer progression" in report["headline"], t == 200,
                             "gap uniformity")
            self.assertEqual(answer["step_residuals"], (0, t - 200, 200 - t))
            self.assertEqual(answer["un_full_turn_slips"], (0, 0, shift, 0))
            self.assertEqual(answer["un_turn_changes"], ((2, shift), (3, -shift)) if shift else ())
            self.assertEqual(answer["mean_drift_per_step"], 0)
            self.assertEqual(answer["minimum_jitter_bound"], Q(abs(t - 200), 2))

    def test_withdrawal_and_contradiction(self):
        # Keep the original events in sight. Lose the projections singly and
        # together at the producer and again between the two receiving calls.
        projections = ("ll19_step_residuals", "un_cycle_slip_indices",
                       "un_full_turn_slips", "un_turn_changes", "has_un_period_slip")
        op = "analyze_timing_and_jitter_differentials"
        for missing in [(k,) for k in projections] + [projections]:
            with patch.object(workbench, op, altered(getattr(workbench, op), missing)):
                self.test_ends_do_not_decide_uniformity()
                self.test_short_answer()
            with patch.object(one, op, altered(getattr(one, op), missing)):
                self.assertEqual(one.cowork_auto_pipeline(REQUEST)["timing_jitter"]["arrival_timing"]
                                 ["un_cycle_slip_indices"], (2, 3))
            with patch.object(one, "cowork_auto_pipeline", altered(one.cowork_auto_pipeline, missing)):
                self.test_consumers()
        for key, wrong in (("ll19_step_residuals", ()), ("un_cycle_slip_indices", ()),
                           ("un_cycle_slip_indices", (1, 2)), ("un_turn_changes", ((3, 1),)),
                           ("un_full_turn_slips", (False, 0, 1, 1)), ("period", 110),
                           ("has_un_period_slip", False)):
            with patch.object(workbench, op, altered(getattr(workbench, op), **{key: wrong})):
                with self.assertRaisesRegex(PRCTInputError, key):
                    er.inspect(TICKS)
            with patch.object(one, "cowork_auto_pipeline", altered(one.cowork_auto_pipeline, **{key: wrong})):
                with self.assertRaisesRegex(PRCTInputError, key):
                    one.PRCTSwissMultitool.chain(REQUEST, blades=("timing",))
                with self.assertRaisesRegex(PRCTInputError, key):
                    one.PRCTSwissMultitool.reveal(REQUEST)
        with patch.object(workbench, op, return_value={}):
            with self.assertRaisesRegex(PRCTInputError, "unavailable"):
                er.inspect(TICKS)

    def test_schedule(self):
        run = geo.decompose_jitter_vs_drift_and_carry
        # Same multiset of gaps and endpoint drift, different witnesses.
        a = run([0, 5, 8, 13, 16], 4, jitter_bound="1/2")
        b = run([0, 5, 10, 13, 16], 4, jitter_bound="1/2")
        self.assertEqual(sorted(a["delta_times"]), sorted(b["delta_times"]))
        self.assertTrue(a["ll19_within_2J_window"] and b["ll19_within_2J_window"])
        self.assertEqual(a["common_origin_interval"], (Q(1, 2),) * 2)
        self.assertEqual(b["common_origin_interval"], (), "common origin")
        self.assertEqual(b["first_jitter_conflict"], (0, 2))
        self.assertEqual(b["diagnosis"], "incompatible_jitter_bound")
        self.assertIsNone(run(TICKS, 100)["common_origin_interval"])
        self.assertEqual(run(TICKS, 100, jitter_bound=50)["common_origin_interval"], (50, 50))
        c = run([0, 101, 202, 303], 100, jitter_bound="3/2")
        self.assertEqual(c["mean_drift_per_step"], 1)
        self.assertEqual(c["not_opposite_sign_flip_steps"], ())
        self.assertEqual(c["common_origin_interval"], (Q(3, 2),) * 2)
        # The previous successful example still has the full interval.
        self.assertEqual(run([0, 105, 196, 304, 397, 500], 100, jitter_bound=5)
                         ["common_origin_interval"], (0, 1))

    def test_predictions(self):
        run = geo.decompose_jitter_vs_drift_and_carry
        self.assertEqual(run(TICKS, 100, jitter_bound=50)["next_arrival_interval"], (400, 500))
        self.assertEqual(run(TICKS + [565], 100, jitter_bound=50)["first_jitter_conflict"], (0, 4))
        # A new gap can change an old verdict when a period is reselected.
        extended = TICKS + [565, 730, 895]
        for size, modal, offset in ((4, 100, 1), (5, 100, 1), (6, 100, 1), (7, 165, -1)):
            ticks = extended[:size]
            short = er.inspect(ticks)["answer"]
            self.assertEqual(short["nominal_step_period"], modal)
            self.assertEqual(short["un_full_turn_slips"][3], offset)
            family = run(ticks, 150, jitter_bound=25)
            self.assertEqual(family["common_origin_interval"], (-25, -25))
            self.assertEqual(family["next_arrival_interval"], (150 * size - 50, 150 * size))
        delta = Q(1, 10**120)
        for j, lower, upper in ((25 - delta, 0, 0), (25, 0, 1), (25 + delta, -1, 1)):
            for a, b, offset in ((-j, j, upper), (j, -j, lower)):
                timed = run([a, 100 + b], 100, jitter_bound=j)
                self.assertEqual(timed["un_full_turn_slips"], (0, offset))
                self.assertEqual(timed["common_origin_interval"], (0, 0))

    def test_continuations(self):
        run = geo.decompose_jitter_vs_drift_and_carry
        clock = run(TICKS, 100, jitter_bound=50)
        self.assertEqual(clock["schedule_family"]["period_interval"], (100, Q(500, 3)))
        self.assertEqual(clock["schedule_family"]["next_arrival_interval"], (400, Q(2000, 3)))
        delta = Q(1, 10**120)
        # Both future observations separately permit P=115. Compare their
        # origins at the original appointments, preserving the gap at 4.
        first = run(TICKS + [430], 115, jitter_bound=50)
        other = run(TICKS + [645 + delta], 115, appointments=[0, 1, 2, 3, 5], jitter_bound=50)
        self.assertEqual(first["common_origin_interval"], (20, 20))
        self.assertEqual(other["common_origin_interval"], (20 + delta, 35))
        for r, s in itertools.product((-1, -delta, 0, delta, 1), repeat=2):
            joint = run(TICKS + [430 + r, 645 + s], 115, jitter_bound=50)
            family = joint["schedule_family"]
            possible = 2 * s <= 3 * r
            self.assertEqual(bool(family["period_interval"]), possible, "shared continuation")
            if possible:
                self.assertEqual(family["period_interval"], (115 + s - r, 115 + Q(r, 2)))
            else:
                self.assertEqual(family["first_conflict"], (5, (4, 5), (2, 4)))
        marked = run(TICKS, 100, appointments=(-3, -2, 0, 1), jitter_bound=0)
        self.assertEqual(marked["common_origin_interval"], (300, 300))
        self.assertEqual(marked["un_full_turn_slips"], (0,) * 4)
        self.assertEqual(marked["schedule_family"]["period_interval"], (100, 100))
        for bad in ((0, 1, 3), (0, 1, 1, 3), (0, 3, 2, 4), (False, 1, 2, 3)):
            with self.assertRaises(PRCTInputError):
                run(TICKS, 100, appointments=bad)

    def test_free_clock(self):
        # A change invisible to the extreme contrast moves the time
        # of the next contact. Compare both settings before adding 661.
        run = geo.clock_from_contacts
        for r, s in itertools.product((-1, 0, Q(1, 10**120), Q(2, 3), 1), repeat=2):
            ticks = TICKS + [430 + r, 645 + s]
            period, origin, allowance = 115 + Q(s, 3), 20 + Q(r, 2) - s, 50 + Q(2*s - 3*r, 6)
            free = run(ticks)
            self.assertEqual((free["low_events"], free["high_events"]), ((4,), (2, 5)))
            self.assertEqual((free["period"], free["origin"], free["infimum"]), (period, origin, allowance))
            mid = origin + 6 * period
            self.assertEqual(free["next_arrival_interval"], (mid - allowance, mid + allowance),
                             "continuation at the least bound")
            self.assertEqual(run(ticks, shared_errors=[(5, 2)])["infimum"], allowance)
            self.assertIsNone(run(ticks, shared_errors=[(5, 2, 4)])["infimum"])
        for r, s, fits in ((0, 0, True), (Q(2, 3), 1, False)):
            ticks = TICKS + [430 + r, 645 + s]
            self.assertEqual(run(ticks)["infimum"], 50)
            self.assertEqual(run(ticks + [661])["infimum"] <= 50, fits)
        for ticks, origin in ((TICKS, -25), ([v + 1000 for v in TICKS], 975)):
            base = run(ticks)
            self.assertEqual(base["origin"], origin)
            self.assertEqual(er.inspect(ticks)["answer"]["free_clock"], base)
            for period in (None, 100, 150, 175):
                request = {"ticks": ticks, "period": period}
                chain = one.PRCTSwissMultitool.chain(request, blades=("timing",))
                self.assertEqual(chain["steps"][0]["kept_primary"]["free_clock"], base)
                motion = one.PRCTSwissMultitool.reveal(request)["motion_commutator_ledger"]
                self.assertEqual(motion["timing_free_clock"], base)
        self.assertEqual(run(TICKS, (0, 1, 3, 4))["infimum"], 0)
        self.assertEqual(run(TICKS, shared_errors=[(0, 1), (2, 3)])["infimum"], 50)
        impossible = run(TICKS, shared_errors=[(0, 1), (1, 2)])
        self.assertIsNone(impossible["infimum"])
        self.assertEqual(impossible["requirements"], ((0, 1, 100), (1, 2, 200)))
        for group in [(0,), (0, True), (-1, 0), (0, 4)]:
            with self.assertRaises(PRCTInputError):
                run(TICKS, shared_errors=[group])

    def test_coincidences(self):
        # Equal offsets require a pair slope. Compare all such slopes,
        # including candidates that lost on an earlier prefix.
        ticks = TICKS + [430, 645, 745, 860, 975]
        for size, target in enumerate(((4, {100, 150}), (4, {100}), (5, {100, 115}), (5, {115})), 6):
            slopes = {Q(ticks[j] - ticks[i], j - i) for i, j in itertools.combinations(range(size), 2)}
            counts = {p: len({t - p*i for i, t in enumerate(ticks[:size])}) for p in slopes}
            least = min(counts.values())
            self.assertEqual((least, {p for p in slopes if counts[p] == least}), target)
            self.assertEqual(geo.clock_from_contacts(ticks[:size])["period"], 115)

    def test_every_pair(self):
        # Independent of either envelope. Use all earlier timestamps even
        # when an extreme is tied or a later event replaces its witness.
        for numbers, ticks, bound in itertools.product(
                (range(4), (-3, -2, 0, 5)), itertools.product(range(-2, 3), repeat=4), (0, Q(1, 3), 2)):
            record = geo.decompose_jitter_vs_drift_and_carry(ticks, 1, appointments=numbers, jitter_bound=bound)
            family = record["schedule_family"]
            if bound == 0:
                # Width is linear between pair slopes. Zero is a limiting
                # slope only. A descending sequence need not have a minimum.
                slopes = {Q(0)} | {Q(ticks[j] - ticks[i], numbers[j] - numbers[i])
                                   for i, j in itertools.combinations(range(4), 2) if ticks[i] < ticks[j]}
                def span(p):
                    z = [t - n*p for t, n in zip(ticks, numbers)]
                    return max(z) - min(z)
                w, p = min((span(p), p) for p in slopes)
                free = record["free_clock"]
                self.assertEqual((free["infimum"], free["period"]), (w/2, p or None))
                self.assertEqual(bool(free["next_arrival_interval"]), bool(p))
            ends = []
            first = None
            for j in range(1, len(numbers)):
                for i in range(j):
                    dt, dn = ticks[j] - ticks[i], numbers[j] - numbers[i]
                    ends.append((Q(dt - 2 * bound, dn), Q(dt + 2 * bound, dn), (i, j)))
                low, _, a = max(ends, key=lambda v: v[0])
                _, high, b = min(ends, key=lambda v: v[1])
                if first is None and (high <= 0 or low > high):
                    first = (j, a, b)
            self.assertEqual(family["lower_requirement"], (low, a), "lower witness")
            self.assertEqual(family["upper_requirement"], (high, b), "upper witness")
            self.assertEqual(family["first_conflict"], first)
            self.assertEqual(family["lower_open"], None if first else low <= 0)
            self.assertEqual(family["period_interval"], () if first else (max(0, low), high))
            if first:
                self.assertEqual(family["next_arrival_interval"], ())
                self.assertNotIn("last_error_matches", family)
            else:
                matches = []
                for i in range(3):
                    p = Q(ticks[-1] - ticks[i], numbers[-1] - numbers[i])
                    z = [t - n*p for t, n in zip(ticks, numbers)]
                    if p > 0 and max(z) - min(z) <= 2*bound:
                        matches.append((i, p))
                self.assertEqual(family["last_error_matches"], tuple(matches))
                for side, period in enumerate(family["period_interval"]):
                    possible = [t - period * n for t, n in zip(ticks, numbers)]
                    limit = (max(possible) - bound, min(possible) + bound)[side]
                    predicted = limit + (numbers[-1] + 1) * period + (-bound, bound)[side]
                    self.assertEqual(family["next_arrival_interval"][side], predicted)

    def test_lost_associations(self):
        counts = [-5, 3, 4, 12]
        payload = {**REQUEST, "work_counts": counts, "jitter_bound": 50}
        run = one.cowork_auto_pipeline
        raw = run(payload)["timing_jitter"]["arrival_timing"]
        self.assertEqual(raw["carry_phase_wander"]["carry_profile_l1_jumps"], (8, 1, 8))
        for key, wrong in (("nt_same_phase_collision_groups", {"0": [False, 1, 2, 3]}),
                           ("carry_phase_wander", {**raw["carry_phase_wander"], "work_counts": tuple(reversed(counts))}),
                           ("schedule_family", {**raw["schedule_family"], "lower_open": True}),
                           ("appointments", (0, 1, 3, 4))):
            with patch.object(one, "cowork_auto_pipeline", altered(run, **{key: wrong})):
                with self.assertRaisesRegex(PRCTInputError, key):
                    one.PRCTSwissMultitool.reveal(payload)
                with self.assertRaisesRegex(PRCTInputError, key):
                    one.PRCTSwissMultitool.chain(payload, blades=("timing",))

    def test_same_gaps_wrong_clock(self):
        missing = ("common_origin_interval", "minimum_jitter_origin", "next_arrival_interval",
                   "jitter_bound_compatible", "first_jitter_conflict", "nt_wrapped_phases_mod_P",
                   "un_floor_quotient_shifts", "nt_signed_phase_offsets")
        for period, bound, offset in itertools.product(
                (None, 50, 100, "400/3", 150, 165), (None, 0, 25, 49, 50, 51), (-5, 0, 1000)):
            times = [t + offset for t in TICKS]
            raw = geo.analyze_timing_and_jitter_differentials(
                ticks=times, period=period, jitter_bound=bound)["arrival_timing"]
            kept = {k: v for k, v in raw.items() if k not in missing}
            checked = geo._checked_arrival_timing(kept, ticks=times, period=period, jitter_bound=bound)
            self.assertEqual(checked, raw)
            relative = geo._checked_arrival_timing(raw)
            self.assertNotIn("minimum_jitter_origin", relative)
            self.assertEqual(relative["first_jitter_conflict"], raw["first_jitter_conflict"])
        request = {**REQUEST, "jitter_bound": 50}
        shifted = {**request, "arrivals": [t + 1000 for t in TICKS]}
        moved = one.PRCTSwissMultitool.reveal(shifted)["motion_commutator_ledger"]
        self.assertEqual(moved["timing_common_origin_interval"], (1050, 1050), "translated schedule")
        self.assertEqual(moved["timing_next_arrival_interval"], (1400, 1500))
        saved = one.cowork_auto_pipeline(request)
        with patch.object(one, "cowork_auto_pipeline", return_value=saved):
            with self.assertRaisesRegex(PRCTInputError, "origin"):
                one.PRCTSwissMultitool.chain(shifted, blades=("timing",))
            with self.assertRaisesRegex(PRCTInputError, "origin"):
                one.PRCTSwissMultitool.reveal(shifted)
        for key, value in (("jitter_bound", Q(49)), ("minimum_jitter_origin", Q(49)),
                           ("first_jitter_conflict", (0, 2)), ("jitter_bound_compatible", False),
                           ("nt_wrapped_phases_mod_P", (0, 0, 1, 0)), ("un_floor_quotient_shifts", (0,) * 4),
                           ("common_origin_interval", (Q(-50), Q(50))), ("next_arrival_interval", ())):
            with patch.object(one, "cowork_auto_pipeline", altered(one.cowork_auto_pipeline, **{key: value})):
                with self.assertRaisesRegex(PRCTInputError, key):
                    one.PRCTSwissMultitool.reveal(request)
                with self.assertRaisesRegex(PRCTInputError, key):
                    one.PRCTSwissMultitool.chain(request, blades=("timing",))

    def test_independent_origin_and_turns(self):
        # Exhaust all restarts on this grid, including equal and decreasing times.
        # Enumerate possible origins at half-tick spacing and compare every
        # pair of requirements independently of the running extremes.
        for ticks in itertools.product(range(-2, 3), repeat=4):
            d = tuple(t - 2 * i for i, t in enumerate(ticks))
            radii = [(max(abs(u - x) for u in d), x) for x in map(lambda i: Q(i, 2), range(-20, 9))]
            arr = geo.decompose_jitter_vs_drift_and_carry(ticks, 2, jitter_bound=2)
            self.assertEqual((arr["minimum_jitter_bound"], arr["minimum_jitter_origin"]), min(radii))
            ok = [x for r, x in radii if r <= 2]
            self.assertEqual(arr["common_origin_interval"], (ok[0], ok[-1]) if ok else ())
            failures = [(i, j) for j in range(4) for i in range(j) if abs(d[j] - d[i]) > 4]
            pair = arr["first_jitter_conflict"]
            if failures:
                self.assertIn(pair, failures)
                self.assertEqual(pair[1], failures[0][1])
            else:
                self.assertIsNone(pair)
            # Nearest nominal event, preferring the later one at equality.
            nearest = [min(range(-2, 3), key=lambda n: (abs(t - ticks[0] - 2 * n), -n)) for t in ticks]
            self.assertEqual(arr["un_full_turn_slips"], tuple(n - k for k, n in enumerate(nearest)))

    def test_clock_options(self):
        # The endpoint mean fails at 25. A chain that drops either
        # argument loses the unique schedule at the requested allowance.
        tool = one.PRCTSwissMultitool
        options = dict(period=150, jitter_bound=25, shared_errors=[(0, 2)])
        for values in (TICKS, {"arrivals": TICKS}, "0,100,300,400", json.dumps(TICKS)):
            row = tool.chain(values, blades=("timing",), **options)["steps"][0]["kept_primary"]
            self.assertEqual((row["period"], row["common_origin_interval"]), (150, (-25, -25)),
                             "chain period and origin")
            self.assertEqual(row["shared_clock"]["next_at_bound"], (550, 600))
        self.assertIn("dynamic_crossing_trap", tool.chain(TICKS, blades=("timing",))["steps"][0]["what_is_left"])
        for source in (TICKS, {"ticks": TICKS, "period": "150/1"}, "0 100 300 400", json.dumps(TICKS)):
            combined = tool.synthesize(source, **options)
            self.assertEqual(combined["steps"][0]["kept_primary"]["ll19_step_residuals"], (-50, 50, -50))
            direct = one.cowork_auto_pipeline(source, timing_period=150, jitter_bound=25)
            self.assertEqual(direct["timing_jitter"]["arrival_timing"]["common_origin_interval"], (-25, -25))
        for payload in ({"ticks": TICKS, "P": 150, "J": 25}, {"ticks": TICKS, "timing_period": 150,
                                                           "jitter_bound": 25}):
            self.assertIn("At J=25, P=150 works", er.inspect(payload)["headline"])
            with self.assertRaisesRegex(PRCTInputError, "conflicting timing period"):
                er.inspect({**payload, "period": 100})
        for key, value in (("period", 100), ("jitter_bound", 50), ("shared_errors", [[1, 2]]),
                           ("appointments", [False, 1, 2, 3])):
            with self.assertRaisesRegex(PRCTInputError, "conflicting timing " + key):
                tool.chain({"ticks": TICKS, key: value}, blades=("timing",),
                           appointments=(0, 1, 2, 3), **options)
        # Equal displays across direct, chained and file inputs can agree
        # for the wrong reason if they all round before the turn test.
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder, "times.json")
            for token, expected in (("249." + "9"*120, 0), ("250", 1)):
                raw = "0,100," + token + ",300"
                f.write_text("[" + raw + "]", encoding="utf-8")
                for values in (raw, "[" + raw + "]", f, str(f)):
                    row = tool.chain(values, blades=("jitter",), timing_period=100)
                    self.assertEqual(row["steps"][0]["kept_primary"]["un_full_turn_slips"][2], expected)
        for values in ([0, 1, 5], "0,1,5", "[0,1,5]", {"ticks": [0, 1, 5]}):
            row = tool.chain(values, blades=("11", "series"))
            self.assertEqual(row["steps"][1]["what_is_left"]["delta_1"], (3,))
        with self.assertRaisesRegex(PRCTInputError, "at least two recorded gaps"):
            tool.chain([0, 1], blades=("timing", "series"))

    def test_reference(self):
        for gaps in itertools.permutations((50, 100, 150)):
            times = [0, *itertools.accumulate(gaps)]
            self.assertEqual(er.inspect(times)["answer"]["nominal_step_period"], gaps[0])
        for ticks, period, source in ((TICKS, Q(400, 3), "endpoint_mean"),
                                      ([8, 3, 4, 5], 1, "fallback_one")):
            row = er.analyze_timing_and_jitter_differentials(ticks=ticks)["arrival_timing"]
            self.assertEqual((row["period"], row["period_source"]), (period, source))
        self.assertEqual(one.cowork_auto_pipeline({"ticks": TICKS})["timing_jitter"]
                         ["arrival_timing"]["un_cycle_slip_indices"], ())
        for payload in ({"ticks": []}, {**REQUEST, "ticks": []}, {**REQUEST, "ticks": TICKS[::-1]},
                        {"expected8_ticks": [0] * 8}, {"arrivals8_ticks": [1] * 8}):
            with self.assertRaises(PRCTInputError):
                one.cowork_auto_pipeline(payload)
        with self.assertRaises(PRCTInputError):
            one.cowork_auto_pipeline(REQUEST, timing_period=110)

    def test_lane_recovery(self):
        # Construct check classes by XOR of actual addresses, independently
        # of the codeword table and of the choice of a representative.
        fibers = [[] for _ in range(16)]
        supports = []
        for mask in range(256):
            sites = {i for i in range(8) if mask & (1 << i)}
            moment = 0
            for i in sites:
                moment ^= i
            fibers[2 * moment + len(sites) % 2].append(mask)
            supports.append(sites)
        for syndrome, masks in enumerate(fibers):
            self.assertEqual(geo.lane_masks(syndrome, [None] * 8), tuple(masks))
            for mask in masks:
                actual = geo.retime_8lane_untime_window(mask)
                self.assertEqual(set(actual["nt_equal_syndrome_aliases"]), set(masks) - {mask})
            # Group every candidate by the flags actually visible on
            # each subset. No hidden lane reaches the decoder.
            minima = {}
            for seen in range(256):
                groups = {}
                for mask in masks:
                    groups.setdefault(seen & mask, []).append(mask)
                for value, group in groups.items():
                    obs = [(value >> i) & 1 if i in supports[seen] else None for i in range(8)]
                    self.assertEqual(geo.lane_masks(syndrome, obs), tuple(group))
                distance = min(len(supports[seen] & supports[m ^ masks[0]]) for m in masks[1:])
                if distance:
                    minima.setdefault(distance, []).append(len(supports[seen]))
            self.assertEqual([(min(v), v.count(min(v))) for _, v in sorted(minima.items())],
                             [(4, 56), (6, 28), (7, 8), (8, 1)])
        self.assertEqual(geo.lane_masks(0, [0, 0, 0, 0, None, None, None, None]), (0, 240))
        self.assertEqual(geo.lane_masks(0, [0, 0, 0, None, 0, None, None, None]), (0,))
        self.assertEqual(geo.lane_masks(0, [0, 0, 0, 1, None, None, None, None]), ())
        for flags in ([1] * 7, [False] * 8, [-1] * 8, ["1"] * 8):
            with self.assertRaises(PRCTInputError):
                geo.lane_masks(0, flags)

    def test_lane_predictions(self):
        periods = tuple(range(1, 9))
        nominal = tuple(range(-4, 4))
        for h in range(8):
            for section in range(16):
                successes = set()
                for mask in range(256):
                    sites = {i for i in range(8) if mask & (1 << i)}
                    # Alternating signed displacements. Neither changed
                    # flags nor period wraps alone specify the next ticks.
                    arrivals = [t + ((-1)**i * (9 - i) if i in sites else 0)
                                for i, t in enumerate(nominal)]
                    target = tuple(a + p for a, p in zip(arrivals, periods))
                    obs = geo.observe_8lane_integer_ticks(arrivals, nominal, periods,
                                                          section=section, horizon=h)
                    self.assertEqual(obs["AFT"] ^ obs["UN"], mask)
                    self.assertEqual(obs["untime_next"], target)
                    self.assertEqual(obs["frozen_nominal_failed"], bool(mask))
                    if obs["syndrome_only_next"] == target:
                        successes.add(mask)
                    self.assertEqual(obs["syndrome_only_missed"], mask not in successes)
                    self.assertEqual(obs["syndrome_leader"] == mask, mask in successes)
                self.assertEqual(successes, {0} | {1 << i for i in range(8)}
                                 | {(1 << i) | (1 << h) for i in range(8) if i != h})

    def test_pin_transfer(self):
        ref = tuple(range(10, 18))
        steps = tuple(range(1, 9))
        errors = (0, 0, 0, 0, 1, 1, -1, -1)
        masks = (240, 240, 240, 240, 207, 207, 63, 63)
        for pin, chart, horizon in itertools.product(range(8), range(16), range(8)):
            rows = []
            for sign in (1, -1):
                actual = [v + sign * (z - errors[pin]) for v, z in zip(ref, errors)]
                row = geo.observe_8lane_integer_ticks(actual, ref, steps, section=chart, horizon=horizon)
                self.assertEqual(row["pin_masks"], masks)
                self.assertEqual(row["affected_mask"], masks[pin])
                self.assertEqual(row["untime_next"], tuple(t + d for t, d in zip(actual, steps)),
                                 "signed schedule at the chosen pin")
                rows.append(row)
            a, b = rows
            for key in ("affected_mask", "slip_syndrome4", "syndrome_leader", "AFT", "UN", "returned_mask"):
                self.assertEqual(a[key], b[key])
            self.assertNotEqual(a["untime_next"], b["untime_next"])

        # A coherent answer from the other acquisition passes even the
        # complete set of pin comparisons. It must fail at both receivers.
        request = {"expected8_ticks": ref, "periods8": steps,
                   "arrivals8_ticks": [v + z for v, z in zip(ref, errors)]}
        other = {**request, "arrivals8_ticks": [v - z for v, z in zip(ref, errors)]}
        saved = one.cowork_auto_pipeline(other)
        with patch.object(one, "cowork_auto_pipeline", return_value=saved):
            with self.assertRaisesRegex(PRCTInputError, "residuals"):
                one.PRCTSwissMultitool.chain(request, blades=("timing",))
            with self.assertRaisesRegex(PRCTInputError, "residuals"):
                one.PRCTSwissMultitool.reveal(request)
        with patch.object(one, "analyze_timing_and_jitter_differentials", return_value=saved["timing_jitter"]):
            with self.assertRaisesRegex(PRCTInputError, "residuals"):
                one.cowork_auto_pipeline(request)

    def test_epoch_evidence(self):
        request = {"arrivals8_ticks": list(range(8)), "expected8_ticks": [0] * 8}
        for now, last, verdict in ((None, None, None), (0, None, None), (None, 0, None),
                                   (0, 0, True), (-1, 0, True), (1, 0, False)):
            ids = {"epoch_id": now, "last_epoch_id": last}
            row = one.cowork_auto_pipeline({**request, **ids})["timing_jitter"]["lane8_integer_ticks"]
            self.assertEqual(row["untime_next"], tuple(range(1, 9)))
            self.assertIs(row["replay_checked"], verdict is not None)
            self.assertIs(row["replay_rejected"], verdict, "epoch evidence")
            alone = one.cowork_auto_pipeline(ids)["timing_jitter"]
            self.assertEqual(set(alone), {"epoch_check"})
            self.assertIs(alone["epoch_check"]["replay_rejected"], verdict)
        for data in ({"epoch_id": None}, {"last_epoch_id": None, "ticks": TICKS}):
            self.assertEqual(er.inspect(data)["packet"]["persistence"], "UNVERIFIED")
        for name in ("mod10_channels", "affected8", "arrivals8_ticks", "expected8_ticks"):
            with self.assertRaises(PRCTInputError):
                er.inspect({name: None})
        for invalid in ({"periods8": [0] * 8}, {"periods8": []}, {"epoch_id": False},
                        {"last_epoch_id": 0.0}, {"mod10_channels": [False]}, {"expected8": 5}):
            with self.assertRaises(PRCTInputError):
                one.cowork_auto_pipeline({**request, **invalid})
        self.assertEqual(one.cowork_auto_pipeline({"affected8": 0, "periods8": [0] * 8})
                         ["timing_jitter"]["lane8_untime"]["un_period_wraps"], (0,) * 8)

    def test_channel_incidence(self):
        raw = [None, 10, 0, -1, -12, 1]
        labels = ["NULL", "VOID", "VOID", "BOUNDARY_9", "ACTIVE_ARE", "ACTIVE_ARE"]
        request = {"mod10_channels": raw}
        report = one.cowork_auto_pipeline(request)["timing_jitter"]
        self.assertEqual(set(report), {"mod10_audit"})
        rows = report["mod10_audit"]["lanes"]
        self.assertEqual([(r["lane"], r["input"], r["status"], r["raw"], r["complement"]) for r in rows],
                         list(zip(range(6), raw, labels, [None, 0, 0, 9, 8, 1], [None, None, None, 0, 1, 8])),
                         "channel assignments")
        self.assertEqual(one.cowork_auto_pipeline({"mod10_channels": []})["timing_jitter"]
                         ["mod10_audit"]["lanes"], ())
        tool = one.PRCTSwissMultitool
        for order in (raw, raw[::-1], raw[1:] + raw[:1], raw[-1:] + raw[:-1]):
            product = {"mod10_channels": order}
            channel = one.cowork_auto_pipeline(product)["timing_jitter"]
            self.assertEqual([r["input"] for r in channel["mod10_audit"]["lanes"]], order)
            synthetic = tool.synthesize(product)
            self.assertNotIn("series", synthetic["blades_executed"])
            self.assertEqual(synthetic["steps"][0]["timing_observations"], channel)
            self.assertEqual(tool.reveal(product)["motion_commutator_ledger"], {"timing_observations": channel})
        self.assertEqual(tool.synthesize({"ticks": [0, 1, 5]})["steps"][1]["what_is_left"]["delta_1"], (3,))

    def test_inverse_certificate(self):
        from relative_perspectives import _core as core
        # One row reduction must undo every input direction, including
        # a row swap. Test on both sides with the original coefficients.
        A = [[0, 1, 0], [2, 3, -1], [1, 0, 1]]
        with patch.object(core, "rref_fraction", wraps=core.rref_fraction) as reduce:
            inv = core.mat_inv_q(A)
            self.assertEqual(reduce.call_count, 1)
        for x, y in ((A, inv), (inv, A)):
            for i, row in enumerate(x):
                for j, col in enumerate(zip(*y)):
                    self.assertEqual(sum(a * b for a, b in zip(row, col)), int(i == j))
        self.assertEqual(core.mat_inv_q([[0.5, 1], ["2.5", 0]], strict_rational=False),
                         [[0, Q(2, 5)], [1, Q(-1, 5)]])
        self.assertEqual(core.rref_fraction([[2.0]], ["1.5"], strict_rational=False)["particular"],
                         (Q(3, 4),))
        for bad in ([[1, 2], [1, 2]], [[True]], [[0.5]], [["0.5"]]):
            with self.assertRaises(PRCTInputError):
                core.mat_inv_q(bad)

    def test_lag(self):
        # At either lag the reset run has exactly the same accepted values.
        # Change the reference to the unreset run at the first different read.
        four = geo.stabilize_delayed_feedback_not_flush(delay_tau=4)
        three = geo.stabilize_delayed_feedback_not_flush(delay_tau=3)
        self.assertEqual(four["naive_trace_preview"][5], -1296, "fifth lag-four update")
        self.assertEqual(three["naive_trace_preview"][5], Q(-130788, 125))
        self.assertEqual(four["naive_trace_preview"][:5], three["naive_trace_preview"][:5])
        self.assertEqual(four["flushed_trace_preview"], three["flushed_trace_preview"])
        self.assertEqual(four["flushed_final_error"], 540 * Q(4, 15)**12)
        self.assertEqual(four["flush_step_indices"], tuple(range(1, 24, 2)))
        # A smaller gain leaves the first departure from the line visible.
        # All longer delays still agree until an updated error can arrive.
        for n in range(1, 7):
            g = Q(1, n + 1)
            for lag in range(n + 3):
                trial = geo.stabilize_delayed_feedback_not_flush(
                    steps=n, delay_tau=lag, gain_num=g.numerator, gain_den=g.denominator)
                self.assertEqual(trial["flush_count"], 0)
                departures = [(t, e - 540 * (1 - g * t))
                              for t, e in enumerate(trial["flushed_trace_preview"])
                              if e != 540 * (1 - g * t)]
                if lag + 2 <= n:
                    self.assertEqual(departures[0], (lag + 2, 540 * g**2))
                else:
                    self.assertEqual(departures, [])
                if n == 5 and lag in (3, 4):
                    self.assertEqual(trial["flushed_final_error"], 105 if lag == 3 else 90)
        # Explicit prior slots, excluding the current error. This tests
        # the reset boundary too, including a trial landing exactly at 0.
        for lag, gain, start in itertools.product((0, 1, 3, 4, 9), (-1, 0, 1, 3, 5, 7), (-4, 0, 5)):
            kw = dict(delay_tau=lag, gain_num=gain, gain_den=5, initial_error=start)
            result = geo.stabilize_delayed_feedback_not_flush(**kw)
            for reset, key in ((False, "naive"), (True, "flushed")):
                x, past, changed = Q(start), [Q(start)] * lag, []
                for t in range(24):
                    y = x - Q(gain, 5) * (past[0] if past else x)
                    if reset and x and x * y <= 0:
                        y = x * Q(5, 6)
                        past = [y] * lag
                        changed.append(t)
                    else:
                        past = (past + [x])[1:]
                    x = y
                self.assertEqual(result[key + "_final_error"], x)
                if reset:
                    self.assertEqual(result["flush_step_indices"], tuple(changed))
            packet = er.inspect({"delayed_feedback": kw})["packet"]
            self.assertTrue(packet["recomposed_exact"])
            self.assertEqual(packet["persistence"], "CLOSED" if gain > 0 or start == 0 else "INCOMPATIBLE")
            expected = ("converges" if gain > 0 or start == 0 else "grows" if gain < 0 else "constant")
            self.assertIn(expected, packet["minimal_discriminator"])
        with self.assertRaises(PRCTInputError):
            geo.stabilize_delayed_feedback_not_flush(delay_tau=-1)

    def test_seam(self):
        seam = geo.verify_nine_harmonic_perspective_laws()["seam"]
        self.assertEqual(seam["half_turns"], ((0, -180), (1, -180)), "signed half turns")
        self.assertEqual(seam["midpoint"], (Q(1, 2), Q(15, 8), 0))
        self.assertEqual(seam["third"][0], Q(17, 81))
        # Use the supplied appointments, including the jumps between them.
        # Every choice has the same wrapped endpoints. Even keeping both
        # interior phases allows a change of 162 whole turns.
        phases = {}
        for k in range(-162, 163):
            times = [i + k * v for i, v in zip((0, 2, 3, 6),
                     (0, seam["third"][0], seam["midpoint"][0], 1))]
            answer = geo.decompose_jitter_vs_drift_and_carry(times, 1, appointments=[0, 2, 3, 6])
            key = tuple(answer["nt_signed_phase_offsets"])
            self.assertEqual(key[0], 0)
            self.assertEqual(key[-1], 0)
            self.assertEqual(key[2], -Q(k % 2, 2))
            self.assertEqual(answer["un_full_turn_slips"][-1], k)
            self.assertEqual(phases.setdefault(key, k % 162), k % 162)
            if k in (-162, -1, 0, 1, 162):
                motion = er.inspect({"ticks": times, "appointments": [0, 2, 3, 6],
                                     "period": 1})["answer"]["motion_commutator_ledger"]
                self.assertEqual(tuple(motion["timing_nt_signed_phase_offsets"]), key)
                self.assertEqual(motion["timing_un_full_turn_slips"][-1], k)
        self.assertEqual(len(phases), 162)

    def test_crossing(self):
        result = geo.audit_continuous_lag_and_chiral_jitter()
        crossing = result["dynamic_crossing_trap"]
        self.assertEqual(crossing["kernel_amplitudes"], (1, 16))
        self.assertLess(crossing["crossing_gap_abs"], 1e-12)
        residual = result["jitter_free_singular_schur"]["inconsistent_range_residual"]
        self.assertEqual(residual, (Q(-1, 2), Q(1, 2)))
        self.assertEqual(sum(residual), 0)

    def test_directed_order(self):
        C = [[3, 1], [1, 2]]
        I = [[1, 0], [0, 1]]
        for cov, v, plain, weighted in (
                (C, [1, 1], (Q(-1, 7), Q(-11, 56)), (Q(-5, 28), Q(-11, 56))),
                (C, [-1, 2], (Q(-2, 161),) * 2, (Q(5, 161), Q(13, 161))),
                (C, [1, 2], (Q(-2, 21), Q(-6, 35)), (Q(-1, 7),) * 2),
                (I, [0, 1], (0, 0), (0, 0))):
            for B, pair in ((None, plain), (cov, weighted)):
                result = geo.rank_one_order(cov, [1, 0], v, between=B)
                self.assertEqual(tuple(result[key][0][1] for key in ("forward", "reverse")), pair)
                self.assertEqual(result["directed_witness"], None if pair[0] == pair[1] else (0, 1))
                self.assertIsNone(result["matched_witness"])

        # Transposing the middle operator and exchanging the two filters
        # keeps a matched measurement unchanged. Reverse just one at a time.
        for omega in (Q(-3, 2), 0, Q(3, 2), Q(1, 10**120)):
            S = [[-1, omega], [-omega, -1]]
            result = geo.rank_one_order(I, [1, 0], [0, 1], between=S)
            self.assertEqual(result["matched_witness"], (1, 1) if omega else None)
            lag = geo.audit_continuous_lag_and_chiral_jitter(gyrator_omega=omega)["skew_gyrator_lag"]
            self.assertEqual(lag["omega_from_slopes"], omega, "signed filtered lag")
            self.assertEqual(lag["slopes_at_matching_ones"],
                             (-1 - Q(3, 4) * omega, -1 + Q(3, 4) * omega))
            rev = geo.rank_one_order(I, [0, 1], [1, 0], between=list(zip(*S)))
            self.assertEqual(list(zip(*rev["forward"])), list(map(tuple, result["forward"])))
            self.assertEqual(geo.rank_one_order(C, [1, 0], [0, 1], between=S)["matched_witness"],
                             (1, 0) if omega else None)
        # With an unknown common decay, use both orders. Allow separate
        # decays and even a different rotation can give both old slopes.
        def slopes(rate, a, b):
            return tuple(sum(map(sum, geo.rank_one_order(
                I, [1, 0], [0, 1], between=[[-d, rate], [-rate, -d]])[name]))
                         for d, name in ((a, "forward"), (b, "reverse")))

        for decay in (Q(1, 2), 1, 2, 5):
            first, second = slopes(1, decay, decay)
            self.assertEqual((first - second, first + second), (Q(-3, 2), -2 * decay))
        self.assertEqual(slopes(1, 2, 2), slopes(0, Q(11, 4), Q(5, 4)))
        for bad in ([[1, 0], [0, 0]], [[1, 0], [0, -1]], [[2, 1], [0, 2]], [[1, 0], [1]]):
            with self.assertRaises(PRCTInputError):
                geo.rank_one_order(bad, [1, 0], [0, 1])

    def test_invisible_circulation(self):
        # Give each skew entry its own impulse. On diagonal covariances
        # the mixed probe e_i+e_j isolates it even with all others present.
        I = [[int(i == j) for i in range(4)] for j in range(4)]
        pairs = list(itertools.combinations(range(4), 2))
        hidden = []
        for v, free in ((I[1], 2), (I[2], 2), ([2, 0, 0, 0], 3), ([-1, 0, 0, 0], 4)):
            missed = set()
            for i, j in pairs:
                K = [[0] * 4 for _ in range(4)]
                K[i][j], K[j][i] = 1, -1
                trial = geo.rank_one_order(I, I[0], v, between=K)
                self.assertEqual(len(trial["skew_complement"]), free)
                if trial["matched_witness"] is None:
                    missed.add((i, j))
                else:
                    self.assertEqual(trial["matched_witness"], tuple(int(k in (i, j)) for k in range(4)))
            hidden.append(missed)
        self.assertEqual(hidden, [{(2, 3)}, {(1, 3)}, {(1, 2), (1, 3), (2, 3)}, set(pairs)])
        self.assertFalse(hidden[0] & hidden[1])

        # Holding the *same* coordinate impulses after shearing C can
        # reveal a rotation that the original setting missed.
        C = [[2, 0, 1, 0], [0, 1, 0, 0], [1, 0, 1, 0], [0, 0, 0, 1]]
        rotation = [[0] * 4 for _ in range(4)]
        rotation[2][3], rotation[3][2] = 1, -1
        trial = geo.rank_one_order(C, I[0], I[1], between=rotation)
        self.assertIsNotNone(trial["matched_witness"])
        p, q = trial["skew_complement"]
        self.assertTrue(all(w[0] == w[2] and w[1] == 0 for w in (p, q)))
        unseen = [[a * y - b * x for x, y in zip(p, q)] for a, b in zip(p, q)]
        self.assertTrue(any(map(any, unseen)))
        self.assertIsNone(geo.rank_one_order(C, I[0], I[1], between=unseen)["matched_witness"])

    def test_terminal(self):
        def run(*args):
            return subprocess.check_output([sys.executable, "-B", "-O", "-m", "exact_residuals", *args],
                                           text=True, cwd=ROOT)
        before = "249." + "9" * 120
        decimal = run("timing-jitter", "--mod10", "None,10,0,-1", "--summary")
        self.assertIn("1, 10, 0, VOID, None", decimal)
        self.assertNotIn("feedback", decimal)
        for bad in ("", "0,,10", "0,None,", ",0"):
            command = [sys.executable, "-B", "-m", "exact_residuals", "timing-jitter",
                       "--ticks", "0,100", "--mod10", bad]
            proc = subprocess.run(command, text=True, capture_output=True, cwd=ROOT)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("integer or None at every position", proc.stderr)
        replay = json.dumps({"arrivals8_ticks": [1] * 8, "expected8_ticks": [1] * 8,
                             "epoch_id": 5, "last_epoch_id": 5, "mod10_channels": [None, 10, 0, -1]})
        for args in (["cowork"], ["reveal"], ["multitool", "--blade", "timing"],
                     ["multitool", "--blades", "timing"], ["multitool", "--synthesize"],
                     ["multitool", "--reveal"]):
            lines = run(*args, replay, "--summary")
            self.assertIn("Epochs 5 -> 5: rejected", lines)
            self.assertIn("1, 10, 0, VOID, None", lines)
            self.assertNotIn("Mean residual", lines)
        below = f"0,100,{before},300"
        raw = run("timing-jitter", "--ticks", below, "--period", "100")
        self.assertEqual(json.loads(raw)["arrival_timing"]["un_turn_changes"], [])
        for flag, blade in (("--blade", "timing"), ("--blade", "JITTER"),
                            ("--blades", "11"), ("--blades", "timing,series")):
            self.assertIn("Affected events []", run("multitool", "[" + below + "]", flag, blade, "--summary"))
        self.assertIn("First conflict at events [0, 2]", run("timing-jitter", "--ticks", "0,5,10,13,16",
                                                            "--period", "4", "--jitter-bound", "1/2", "--summary"))
        demo = ["timing-jitter", "--ticks", "-5,98,195,402,495", "--period", "100",
                "--jitter-bound", "8", "--lag-and-chiral", "--summary"]
        plain = run(*demo)
        self.assertIn("First impossible at event 3", plain)
        self.assertIn("Recovered omega 3/2", plain)
        self.assertIn("-1296", run("timing-jitter", "--delay-tau", "4", "--summary"))
        self.assertIn("in ticks [0, -50, -50, 0]", run(
            "timing-jitter", "--ticks", "0,50,250,300", "--period", "100", "--summary"))
        self.assertNotIn("-1296", run("timing-jitter", "--delay-tau", "3", "--summary"))
        self.assertIn("Next arrival: [586, 611]", run(*demo, "--appointments", "0,1,2,4,5"))
        later = "645." + "0" * 119 + "1"
        together = run("timing-jitter", "--ticks", "0,100,300,400,430," + later,
                       "--jitter-bound", "50", "--summary")
        self.assertIn("First impossible at event 5", together)
        separate = run("timing-jitter", "--ticks", "0,100,300,400," + later,
                       "--appointments", "0,1,2,3,5", "--jitter-bound", "50", "--summary")
        self.assertIn("Possible periods", separate)
        # The endpoint mean rejects both records and gives identical turns.
        # Someone choosing a clock needs the independent all-period verdict.
        for middle, verdict, least in (("430,645", "Possible periods [115, 115]", "50 at P=115"),
                                        ("1292/3,646", "First impossible at event 6", "601/12 at P=691/6")):
            output = run("timing-jitter", "--ticks", f"0,100,300,400,{middle},661",
                         "--jitter-bound", "50", "--summary")
            self.assertIn("Origins at J=50: none", output)
            self.assertIn("Signed turn offsets [0, 0, 1, 1, 0, 1, 0]", output)
            self.assertIn(verdict, output)
            self.assertIn("Least bound over positive periods " + least, output)
        marked = '{"arrivals":[0,100,300,400],"appointments":[-3,-2,0,1],"jitter_bound":0}'
        literal = '{"ticks":[' + below + '],"period":100}'
        self.assertIn("No whole-turn offset", run("inspect", literal, "--close"))
        self.assertIn("No whole-turn offset", run("analyze", literal))
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder, "clock.html")
            run("report", "--input", literal, "--out", str(out))
            self.assertIn("No whole-turn offset", out.read_text(encoding="utf-8"))
        shared = run("timing-jitter", "--ticks", "0,100,300,400", "--shared-errors", "0,1",
                     "--jitter-bound", "50", "--summary")
        self.assertIn("Next with sharing at J=50: [400, 500]", shared)
        self.assertIn("[400, 400, 500, 500]", shared)
        for extra, expected in (((), "can be new or repeat one group"),
                                (("--period", "150"), "last error must be new"),
                                (("--shared-errors", "1,4"), "match exactly these earlier events: [1]"),
                                (("--shared-errors", "0,1"), "No clock satisfies")):
            answer = run("timing-jitter", "--ticks", "0,100,300,400,565", "--jitter-bound", "50",
                         "--summary", *extra)
            self.assertIn(expected, answer.splitlines()[-1])
        self.assertIn("last error must be new", run("timing-jitter", "--ticks", "0,100,300,400,430,645,661",
                                                     "--jitter-bound", "50", "--summary"))
        strict = [sys.executable, "-B", "-m", "exact_residuals", "inspect", "--strict"]
        for bound, status in ((24, 1), (25, 0), (50, 0), (51, 0)):
            proc = subprocess.run(strict + [json.dumps({"ticks": TICKS, "jitter_bound": bound})],
                                  capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(proc.returncode, status, proc.stderr)
        for mode, extra in (("cowork", []), ("reveal", []), ("multitool", ["--blade", "timing"]),
                            ("multitool", ["--blades", "timing"]), ("multitool", ["--reveal"])):
            actual = run(mode, json.dumps(REQUEST), *extra, "--summary")
            self.assertIn("Affected events [2, 3]", actual)
            self.assertIn("Least bound over positive periods 25 at P=150, origin -25", actual)
            self.assertIn("[[2, 1]]", actual)
            self.assertIn("Affected events []", run(mode, literal, *extra, "--summary"))
            exact = run(mode, marked, *extra, "--summary")
            self.assertIn("Origins at J=0: [300, 300]", exact)
            self.assertIn("Possible periods [100, 100]", exact)
        for spec in ("", "0,100,,300", ",100,200", "1,2,3,"):
            with self.assertRaises(PRCTInputError):
                one.cowork_auto_pipeline(spec, mode="timing")


def challenge_checks():
    """A green suite must also reject a plausible false answer for the expected reason."""
    from relative_perspectives import verify

    # Capture a real run. Moving checks between suites preserves the total
    # while erasing all evidence that the timing assertions ran.
    with patch.object(verify, "_suite_result", wraps=verify._suite_result) as report:
        verify.run_self_test()
        completed, = report.call_args.args
    clock = next(row for row in completed if row[1] == "s45")
    lanes = next(row for row in completed if row[1] == "s46")
    rest = [row for row in completed if row not in (clock, lanes)]
    verify._suite_result([lanes, clock, *rest])
    rejected = set()
    for key, pair, reason in (
        ("omitted", [lanes], "Missing suites: 45"),
        ("empty", [(clock[0], clock[1], 0), (lanes[0], lanes[1], clock[2] + lanes[2])],
         "No checks ran in suite 45"),
        ("duplicate", [lanes, lanes], "repeated or mismatched suite 46"),
        ("swapped", [(clock[0], lanes[1], lanes[2]), (lanes[0], clock[1], clock[2])],
         "repeated or mismatched suite 45"),
    ):
        try:
            verify._suite_result([*rest, *pair])
        except AssertionError as failure:
            if reason not in str(failure):
                raise
            rejected.add(key)
            print(f"Rejected {key} suite evidence")
        else:
            raise RuntimeError(f"Accepted {key} suite evidence")

    # Alter the received result after its internal consistency checks.
    # An omitted, skipped or empty test cannot witness the specified failure.
    def changed(method, path, key, value):
        def mutate(*args, **kwargs):
            result = method(*args, **kwargs)
            target = result
            for part in path:
                target = target[part]
            if key in target:
                target[key] = value
            return result
        return mutate

    for name, owner, method, path, key, value, reason in (
        ("test_seam", geo, "verify_nine_harmonic_perspective_laws", ("seam",), "half_turns",
         ((-1, 180), (0, 180)), "signed half turns"),
        ("test_lag", geo, "stabilize_delayed_feedback_not_flush", (), "naive_trace_preview",
         geo.stabilize_delayed_feedback_not_flush(delay_tau=3)["naive_trace_preview"], "fifth lag-four update"),
        ("test_short_answer", er, "inspect", ("answer",), "un_cycle_slip_indices", (), "affected events"),
        ("test_short_answer", er, "inspect", ("answer",), "un_turn_changes", ((2, 1), (3, 1)), "single onset"),
        ("test_requested_clock", er, "inspect", ("packet",), "persistence", "CLOSED", "requested timing verdict"),
        ("test_clock_options", one.PRCTSwissMultitool, "chain", ("steps", 0, "kept_primary"),
         "period", Q(400, 3), "chain period and origin"),
        ("test_shared_continuation", geo, "_schedule_family", (), "last_error_matches", (), "joint repeat witnesses"),
        ("test_joint_repeats", er, "inspect", ("answer", "motion_commutator_ledger"),
         "timing_last_error", {"new_possible": True, "repeats": ()}, "admitted repeats"),
        ("test_same_gaps_wrong_clock", one.PRCTSwissMultitool, "reveal", ("motion_commutator_ledger",),
         "timing_common_origin_interval", (50, 50), "translated schedule"),
        ("test_every_pair", geo, "_schedule_family", (), "upper_requirement", (1, (0, 1)), "upper witness"),
        ("test_epoch_evidence", one, "cowork_auto_pipeline", ("timing_jitter", "lane8_integer_ticks"),
         "replay_rejected", False, "epoch evidence"),
        ("test_channel_incidence", one, "cowork_auto_pipeline", ("timing_jitter", "mod10_audit"),
         "lanes", (), "channel assignments"),
        ("test_pin_transfer", geo, "observe_8lane_integer_ticks", (), "untime_next",
         (11, 13, 15, 17, 18, 20, 24, 26), "signed schedule at the chosen pin"),
        ("test_free_clock", geo, "clock_from_contacts", (), "next_arrival_interval",
         (660, 760), "continuation at the least bound"),
    ):
        test = Clock(name)
        with patch.object(owner, method, changed(getattr(owner, method), path, key, value)):
            result = test.run()
        if (result.testsRun != 1 or result.skipped or result.errors or len(result.failures) != 1
                or reason not in result.failures[0][1]):
            raise RuntimeError(f"{name} failed to expose {key}")
        print(f"Rejected altered {key} in {name}")
        rejected.add(key)
    return rejected


if __name__ == "__main__":
    challenge_checks()
    unittest.main()
