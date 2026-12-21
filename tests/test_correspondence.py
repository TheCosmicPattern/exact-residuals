"""Witnesses for changing participants, subdivisions and declared evidence."""
from collections import Counter
from itertools import combinations, permutations, product
from math import comb, gcd
from pathlib import Path
import unittest

from relative_perspectives import tessellation as t


def placements(totals):
    # Every least-square placement. Rows have load one or two in each section.
    choices = [tuple(combinations(range(3), n - 3)) for n in totals]
    for selected in product(*choices):
        yield tuple(tuple(1 + (j in row) for j in range(3)) for row in selected)


def counts(rows):
    # Sum over the section assignments themselves, then sort by displacement.
    hist = Counter()
    for s, a in product((1, -1), range(7)):
        r, p, q = (rows[(a + s * i) % 7] for i in (1, 2, 4))
        for i, j, k in product(range(3), repeat=3):
            hist[s, (j - i) % 3, (k - i) % 3] += r[i] * p[j] * q[k]
    return tuple(hist[key] for key in sorted(hist))


class Correspondence(unittest.TestCase):
    def test_triangle_equal_cost_repairs(self):
        from relative_perspectives.geometry import sparse_cographic_fault_decode

        edges = [(0, 1, 1), (1, 2, 0), (2, 0, 0)]
        report = sparse_cographic_fault_decode(3, edges, max_faults=1)
        heights = {h["potential_phi"] for h in report["hypotheses"]}
        self.assertEqual(heights, {(0, 0, 0), (0, 1, 0), (0, 1, 1)})
        self.assertEqual(report["fixed_edge_corrections"], (None, None, None))
        for first, second in combinations(heights, 2):
            equal_rises = sum(first[v] - first[u] == second[v] - second[u]
                              for u, v, _ in edges)
            self.assertEqual(equal_rises, 1)

    def test_sensor_repairs_keep_only_shared_corrections(self):
        from relative_perspectives import ClosureEngine
        from relative_perspectives.geometry import sparse_cographic_fault_decode
        from relative_perspectives.workbench import inspect

        clean = [(0,1,3), (1,3,7), (0,2,7), (2,3,3), (1,2,4)]
        no_fault = sparse_cographic_fault_decode(4, clean)
        self.assertEqual(no_fault["hypotheses"][0]["fault_values"], {})
        self.assertEqual(no_fault["fixed_edge_corrections"], (0,0,0,0,0))
        self.assertEqual(inspect(clean)["answer"]["fixed_edge_corrections"], (0,0,0,0,0))

        tied = clean[:3] + [(2,3,8), clean[4]]
        report = inspect(tied)
        answer = report["answer"]
        self.assertIsNone(answer["zero_smear_potential"])
        self.assertEqual(answer["fixed_edge_corrections"], (0,None,0,None,0))
        self.assertEqual([(v["vertex"], v["phi"]) for v in answer["fixed_grounded_potentials"]],
                         [(0,0), (1,3), (2,7)])
        last = ClosureEngine.close(tied)["trace"][-1]
        self.assertIsNone(last["details"]["repaired_edges"])
        for packet in (last["packet"], report["packet"]):
            self.assertEqual((packet["FOR_view"], packet["AFT_lift"], packet["UN_residual"]),
                             (3,0,2))

        # The same graph and fault weight can instead have a single repair.
        unique = inspect(clean[:4] + [(1,2,5)])["answer"]
        self.assertEqual(unique["fault_edges"], (4,))
        self.assertEqual(unique["fixed_edge_corrections"], (0,0,0,0,1))

        # Three edge-disjoint inconsistent circuits each need a correction.
        edges = []
        for u, v in ((1,2), (3,4), (5,6)):
            edges.extend(((0,u,0), (u,v,0), (0,v,1)))
        impossible = inspect(edges)
        self.assertEqual(impossible["answer"]["minimum_repairs"], [])
        self.assertEqual(impossible["answer"]["fixed_edge_corrections"], (None,) * 9)
        self.assertEqual(impossible["packet"]["UN_residual"], 9)

    def test_sampled_agreement_and_recursive_use(self):
        from relative_perspectives import analyze, check_topography_necessity

        def observed(x):
            return int(x >= 3)

        for samples, op, recursive, persistence in (
            ((0, 1), min, True, "CLOSED"),
            ((0, 1), int.__add__, None, "UNVERIFIED"),
            ((0, 1, 2), int.__add__, False, "INCOMPATIBLE"),
        ):
            spec = dict(obs_q=observed, op_star=op, samples=samples)
            result = t.check_delayed_observation_congruence(observed, op, samples)
            self.assertIs(result["observation_recursion_admissible"], recursive)
            self.assertIs(result["congruence_holds_on_samples"], recursive is not False)
            self.assertEqual(analyze({"delayed_observation": spec})["persistence"], persistence)
            gate = check_topography_necessity("delayed_observation", spec)
            self.assertIs(gate["positive_form_fixed_by_negative_and_whole"], recursive)
            if recursive is None:
                self.assertEqual(result["first_unverified_product"], dict(left=1, right=1, product=2))
                wrapper = {"anti_topography": {"kind": "delayed_observation", "payload": spec}}
                self.assertEqual(analyze(wrapper)["persistence"], "UNVERIFIED")

        for op in ("add", "sub", "mul"):
            named = t.check_early_collapse_trap("mod:7", op, samples=[-8, 0, 9])
            self.assertEqual(named["recursion_scope"], "integers")
            self.assertFalse(named["sample_closure_verified"])
        # A callable with a familiar name receives only its own evidence.
        def add(x, y):
            return x + y
        self.assertIsNone(t.check_early_collapse_trap("mod:7", add, samples=[0, 1])
                          ["observation_recursion_admissible"])

    def test_induced_operation_counts_typed_inputs(self):
        for observe in (lambda x: x, lambda x: [x]):
            result = t.check_delayed_observation_congruence(
                observe, lambda x, y: x, [False, 0, (0,)])
            self.assertTrue(result["congruence_holds_on_samples"])
            self.assertEqual(result["fiber_count"], 3)
            self.assertEqual(result["induced_operation_size"], 9)

    def test_equal_readings_can_have_different_next_products(self):
        from relative_perspectives import analyze

        def observe(state):
            return int(state == 1)

        def advance(left, right):
            return 0 if left is False else 1

        # False and its first product 0 both read zero. Counting that first
        # product as a return to False would certify the next step incorrectly.
        for samples, status in (([False], "UNVERIFIED"), ([False, 0], "INCOMPATIBLE")):
            spec = dict(obs_q=observe, op_star=advance, samples=samples)
            self.assertEqual(analyze({"delayed_observation": spec})["persistence"], status)

        evidence = t.check_delayed_observation_congruence(observe, advance, [False, 0])
        witness = evidence["minimal_counterexample"]
        self.assertIs(witness["x"], False)
        self.assertIs(type(witness["x_prime"]), int)
        self.assertEqual((witness["x_prime"], witness["q_x_star_y"],
                          witness["q_x_prime_star_y_prime"]), (0, 0, 1))

    def test_atlas_injectivity_and_factorization_across_routes(self):
        edges = [{"id": "identity", "u": "A", "v": "B", "map": lambda x: x},
                 {"id": "constant", "u": "A", "v": "B", "map": lambda x: False}]
        for order in (edges, edges[::-1]):
            audit = t.audit_typed_interpretation_atlas(["A", "B"], order, {"A": [0, 0, False]})
            checks = {e["edge"]: e for e in audit["edge_kernel_audits"]}
            self.assertTrue(checks["identity"]["injective_on_samples"])
            self.assertFalse(checks["constant"]["injective_on_samples"])
            fiber, = checks["constant"]["collapsed_fibers"]
            self.assertEqual(tuple(map(type, fiber)), (int, int, bool))
            rev, = (row for row in audit["pairwise_factorization"] if row["from_chart"] == "B")
            self.assertFalse(rev["factors_exactly"])
            by_route = {row["from_path"]: row["collision_witness"] for row in rev["route_comparisons"]}
            self.assertIsNone(by_route[("identity",)])
            witness = by_route[("constant",)]
            self.assertIs(type(witness["target_x"]), int)
            self.assertIs(witness["target_x_prime"], False)

        branches = edges + [dict(e, v="C", id=e["id"] + "-C") for e in edges]
        audit = t.audit_typed_interpretation_atlas(["A", "B", "C"], branches, {"A": [0, False]})
        cross, = (row for row in audit["pairwise_factorization"]
                  if (row["from_chart"], row["to_chart"]) == ("B", "C"))
        comparisons = cross["route_comparisons"]
        self.assertEqual(len(comparisons), 4)
        self.assertEqual([(r["from_path"], r["to_path"]) for r in comparisons
                          if r["collision_witness"] is not None], [(("constant",), ("identity-C",))])

    def test_parallel_discrepancies_preserve_each_edge_occurrence(self):
        from relative_perspectives import analyze, check_topography_necessity

        for values in ((0, 0, False), (0, False, 0), (False, 0, 0)):
            edges = [dict(id="report", u="A", v="B", map=lambda x, y=y: y) for y in values]
            edges.extend(dict(id="report", u="C", v="B", map=lambda x: x) for _ in range(2))
            spec = dict(vertices=["A", "B", "C"], edges=edges, samples_by_vertex={"A": [7, 7]})
            result = t.audit_typed_interpretation_atlas(**spec)
            self.assertEqual(result["parallel_route_pairs_checked"], 3)
            self.assertEqual(result["parallel_route_pairs_untested"], 1)
            expected = {frozenset((i, j)) for i, j in combinations(range(3), 2)
                        if type(values[i]) is not type(values[j])}
            actual = set()
            for difference in result["discrepancy_vector"]:
                i, = difference["path_P_indices"]
                j, = difference["path_Q_indices"]
                actual.add(frozenset((i, j)))
                self.assertEqual(difference["path_P"], difference["path_Q"])
                observations = difference["off_diagonal_pairs"]
                self.assertEqual([row["input"] for row in observations], [7, 7])
                self.assertTrue(all(row["path_P_val"] is values[i]
                                    and row["path_Q_val"] is values[j] for row in observations))
            self.assertEqual(actual, expected)
            self.assertEqual(check_topography_necessity("atlas", spec)["discrepancy_count"], 2)
            self.assertIn("2 of 3 tested route pairs disagree", str(analyze({"interpretation_atlas": spec})))

    def test_atlas_reads_a_shared_prefix_once_for_each_sample_occurrence(self):
        calls = []
        def observed(x):
            calls.append(x)
            return len(calls)

        edges = [dict(id="meter", u="A", v="B", map=observed),
                 dict(id="out", u="B", v="C", map=lambda x: x),
                 dict(id="out", u="B", v="C", map=lambda x: x + 10)]
        audit = t.audit_typed_interpretation_atlas(["A", "B", "C"], edges, {"A": [9, 9]})
        self.assertEqual(calls, [9, 9])
        diff, = audit["discrepancy_vector"]
        self.assertEqual({diff["path_P_indices"], diff["path_Q_indices"]}, {(0, 1), (0, 2)})
        self.assertEqual([sorted([row["path_P_val"], row["path_Q_val"]])
                          for row in diff["off_diagonal_pairs"]], [[1, 11], [2, 12]])

    def test_chords_use_the_same_occurrences_as_the_root(self):
        leaf = t.RawLeaf(1)
        branch = t.RawNode("stamp", leaf, leaf)
        root = t.RawNode("stamp", branch, branch)
        calls = []
        observations = []

        def stamp(left, right):
            calls.append((left, right))
            return left + right + len(calls)

        def observe(value):
            self.assertEqual(len(calls), 3)
            observations.append(value)
            return value + len(observations)

        report = t.verify_root_telescoping(root, {"stamp": stamp}, observe)
        self.assertEqual(calls, [(1, 1), (1, 1), (3, 4)])
        self.assertEqual(observations, [1, 1, 3, 1, 1, 4, 10])
        self.assertEqual(report["root_observed"], 17)
        self.assertEqual(report["terminal_chord"][-1].parent, report["root_raw"])
        self.assertTrue(report["ut1_exact"])

    def test_feedback_reuses_each_observation_at_its_actual_step(self):
        calls = []

        def observe(value):
            calls.append(value)
            return value + len(calls)

        empty = t.trace_unbounded_self_feedback(1, [], observe)
        self.assertEqual((calls, empty["final_observed"], empty["telescoped_rhs"]), ([1], 2, 2))
        calls.clear()
        steps = [("add", int.__add__, lambda x: x + 1), ("add", int.__add__, lambda x: x)]
        report = t.trace_unbounded_self_feedback(1, steps, observe)
        self.assertEqual(calls, [1, 2, 3, 3, 6])
        self.assertEqual([c.defect for c in report["chord_trace"]], [0, -2])
        self.assertEqual((report["final_observed"], report["telescoped_rhs"]), (11, 11))
        self.assertTrue(report["ut4_exact_every_step"])

    def test_signed_crossings(self):
        H = t.h_inf_rankfree
        for u,v in product(range(-34,35), repeat=2):
            direct = Counter()
            for n in range(min(u,v)+1,max(u,v)+1):
                k = (n & -n).bit_length()-1
                direct[k] += 1 if v>u else -1
            rows = t.h_inf_crossings(u,v)
            self.assertEqual({k:a for k,(a,b) in rows.items()},dict(direct))
            change = 0
            for k,(count,delta) in rows.items():
                self.assertEqual(delta==0,k==-1 or k%4==2)
                if count%2:
                    change ^= delta
            self.assertEqual(change,H(u)^H(v))
        self.assertEqual(t.h_inf_crossings(3,4),{2:(1,0)})
        self.assertEqual(t.h_inf_crossings(0,-1),{-1:(-1,0)})
        for k in range(130):
            n = -(1<<k)
            self.assertEqual(t.h_inf_crossings(n-1,n),{k:(1,H(n)^H(-n))})
        def defect(*xs):
            value = H(sum(xs))
            for x in xs:
                value ^= H(x)
            return value
        self.assertEqual((defect(1,3),defect(4,5)),(1,4))
        self.assertEqual((defect(3,5),defect(1,8)),(5,0))
        self.assertEqual(defect(1,3,5),5)
        with self.assertRaises(TypeError):
            t.h_inf_crossings(1.5,2)

    def test_proof_evidence(self):
        from relative_perspectives.cli import _run_lean_verify
        from unittest.mock import patch
        import os, subprocess
        calls = []
        def interrupted(cmd, **options):
            calls.append(options["timeout"])
            if cmd[1] == "env":
                raise subprocess.TimeoutExpired(cmd, options["timeout"],
                                                output="74 core theorems\nπ".encode("utf-8"),
                                                stderr=b"pending\n\xe2")
            return subprocess.CompletedProcess(cmd, 0, "zero sorry", "")
        with patch.dict(os.environ, PRCT_LEAN_BUILD_SECONDS="540", PRCT_LEAN_EXE_SECONDS="12",
                        PRCT_LEAN_ENV_SECONDS="91.5"), patch("shutil.which",return_value="lake"), \
                patch("subprocess.run", interrupted):
            report = _run_lean_verify()
        self.assertEqual(calls, [540,12,91.5])
        self.assertEqual(report["status"], "INCOMPLETE")
        self.assertFalse(report["all_exact"])
        self.assertEqual(len(report["finished"]),2)
        self.assertEqual(report["partial_stdout"], "74 core theorems\nπ")
        self.assertEqual(report["partial_stderr"], "pending\n\\xe2")
        def failed_then_interrupted(cmd, **options):
            if cmd[1] == "build":
                return subprocess.CompletedProcess(cmd, 1, "", "rejected declaration")
            return interrupted(cmd, **options)

        with patch("shutil.which", return_value="lake"), patch("subprocess.run", failed_then_interrupted):
            failed = _run_lean_verify()
        self.assertEqual(failed["status"], "FAILED")
        self.assertFalse(failed["all_exact"])
        self.assertEqual(failed["finished"][0]["stderr"], "rejected declaration")
        self.assertEqual(failed["interrupted"], ("env", "lean", "Main.lean"))
        self.assertEqual(failed["partial_stdout"], report["partial_stdout"])
        from relative_perspectives.cli import _lean_evidence
        import re

        harness = (Path(__file__).resolve().parents[1] / "lean/Main.lean").read_text(encoding="utf8")
        names = re.findall(r"^#print axioms (\S+)$", harness, re.M)
        self.assertEqual(len(set(names)), 77)
        guide = (Path(__file__).resolve().parents[1] / "docs/PROOFS_AND_PLAYBOOKS.md").read_text(encoding="utf8")
        listed = []
        for row in guide.splitlines():
            if row.startswith("- [`") and "](../lean/PRCTOne/" in row:
                listed.extend("PRCTOne." + n for n in re.findall(r"`(\w+)`", row.partition("): ")[2]))
        self.assertCountEqual(names, listed + ["PRCTOne.release_observability",
                                               "PRCTOne.silent_return", "PRCTOne.junction_power"])
        lines = [f"'{n}' does not depend on any axioms" for n in names]
        lines.extend(("Checked dependencies of 95 PRCTOne theorems",
                      "PRCTOne.transport_negation_iff {W Y : Type}",
                      "PRCTOne.all_source_exclusions_iff {W X Y : Type}",
                      "PRCTOne.relative_parity_iff {I : Type}",
                      "PRCTOne.mixed_refinement {W : Type}",
                      "PRCTOne.shared_loss_iff {W I E : Type}",
                      "PRCTOne.replay_residual {w : Nat}",
                      "PRCTOne.carry_return (r d t : Bool)",
                      "PRCTOne.joint_exclusion {W I : Type}",
                      "PRCTOne.transfer_collision (x y : Int)",
                      "PRCTOne.transfer_obstruction (x : Int)",
                      "PRCTOne.two_scene_eversion_armature (z y' w q pow2s : Int)",
                      "PRCTOne.hInfFold_xor_linear {r : Nat}",
                      "PRCTOne.hInfFold_or_and_duality {r : Nat}",
                      "PRCTOne.hInfFold_complement_shift {r n : Nat}",
                      "PRCTOne.hInfWindow_complement_blind_of_zero {r n : Nat}",
                      "PRCTOne.hInfWindow_add_breaks_ut2_all_widths (r n : Nat)",
                      "PRCTOne.shared_reference {I T : Type}",
                      "PRCTOne.junction_contrast (a b v d offset : Rat)"))
        typed = re.findall(r"^#check (\S+)$", harness, re.M)
        inventory = "Audited top-level theorems: "
        lines.append(inventory + " ".join(names + typed))

        def accepted(records):
            return _lean_evidence(harness, "\n".join(records))["complete"]

        self.assertTrue(accepted(lines))
        annotated = "/- outer /- inner -/\n#print axioms PRCTOne.omitted\n-/\n" + harness
        self.assertTrue(_lean_evidence(annotated, "\n".join(lines))["complete"])
        self.assertTrue(accepted(list(reversed(lines))))
        # A #check header and the namespace total survive a switch from a
        # theorem to a definition under the same name. Its audit entry does not.
        demoted = "PRCTOne.shared_reference"
        changed = [*lines[:-1], lines[-1].replace(demoted, "PRCTOne.other_theorem")]
        self.assertFalse(accepted(changed))
        self.assertIn(demoted, _lean_evidence(harness, "\n".join(changed))["missing"])
        # All three substitutes exist in the built namespace. The first also
        # has a type check, the second is a helper theorem, the third a definition.
        original = "PRCTOne.packet_additive_recompose"
        for substitute in ("PRCTOne.transport_negation_iff", "PRCTOne.sumNat_nonneg", "PRCTOne.possibleAt"):
            alternate = _lean_evidence(harness.replace(original, substitute),
                                       "\n".join(lines).replace(original, substitute))
            self.assertFalse(alternate["complete"])
            self.assertEqual(alternate["missing"], [original])
        for i in range(1, len(lines) - len(names) + 1):
            forged = list(lines)
            forged[-i] = "skipped " + forged[-i]
            self.assertFalse(accepted(forged))
            self.assertFalse(accepted(lines + [lines[-i]]))
        self.assertFalse(accepted(lines[:77]+["Checked dependencies of 94 PRCTOne theorems"]+lines[78:]))
        for name in ("release_observability","silent_return","junction_power",
                     "shared_reference","junction_contrast","shared_loss_iff"):
            target = "PRCTOne." + name
            fake = "PRCTOne.other_claim"
            report = _lean_evidence(harness.replace(target,fake),
                                    "\n".join(lines).replace(target,fake))
            self.assertFalse(report["complete"])
            self.assertIn(target,report["missing"])
        self.assertFalse(accepted(["74 core theorems verified (zero sorry, standard axioms only)."]))
        self.assertFalse(accepted(lines[:-1]))
        self.assertFalse(accepted([lines[1]] + lines[1:]))
        self.assertFalse(accepted([f"'{names[0]}' depends on axioms: [custom]"] + lines[1:]))

    def test_harness_inventory(self):
        from tempfile import TemporaryDirectory
        from relative_perspectives.bitspace import live_lean_theorem_inventory
        with TemporaryDirectory() as folder:
            root = Path(folder)
            def count():
                return live_lean_theorem_inventory(root)["theorem_count"]
            self.assertIsNone(count())
            source = root/"lean"/"PRCTOne"
            source.mkdir(parents=True)
            (source/"A.lean").write_text("theorem a : True := trivial\n")
            self.assertIsNone(count())
            harness = root/"lean"/"Main.lean"
            harness.write_text("/-\n#print axioms PRCTOne.a\n-/\n")
            self.assertEqual(count(),0)
            harness.write_text("#print axioms PRCTOne.a\n"*2)
            self.assertEqual(count(),1)
            annotation = "/- outer /- example -/\n#print axioms PRCTOne.missing\nsorry\n-/\n"
            quotation = 'def example := r#"a quote " and /-\n#print axioms PRCTOne.quoted\nsorry\n"#\n'
            (source/"A.lean").write_text(annotation + quotation + "theorem a : True := trivial\n")
            harness.write_text(annotation + quotation + "#print axioms PRCTOne.a\n")
            inv = live_lean_theorem_inventory(root)
            self.assertEqual((inv["theorem_count"], inv["all_declarations_count"], inv["sorry_count"]), (1,1,0))

    def test_carry_at_every_order(self):
        # Compute carry digits independently from subsets of active places.
        for n in range(1,13):
            for t in range(n+1):
                carry = [sum(1 for _ in combinations(range(t),1<<i))%2
                         for i in range(n.bit_length())]
                self.assertEqual(sum(v<<i for i,v in enumerate(carry)),t)
                if 2*t!=n:
                    step = abs(n-2*t)
                    bit = step & -step
                    self.assertEqual((t^(n-t)) & (2*bit-1), bit)
        # No distinguished bit or position is needed for an odd number of places.
        for n in range(1,12):
            for word in product((0,1),repeat=n):
                total=sum(word)
                counts=[sum(x^y for y in word) for x in word]
                self.assertEqual([min(x,n-x) for x in counts],[min(total,n-total)]*n)
                if total*2!=n:
                    self.assertEqual(tuple(int(x!=total) for x in counts),word)

    def test_conditional_vacancies(self):
        # Independent counts over complete populations, retaining the decomposition.
        # At multiplicity two, B+D and C+C have identical loads everywhere.
        A, B, C, D = (
            (0,1,1,1,1,1,0,1,1,1), (2,3,3,0,1,1,0,0,0,0),
            (1,2,2,0,2,2,1,0,0,0), (0,1,1,0,3,3,2,0,0,0))
        def add(*rows):
            return tuple(map(sum, zip(*rows)))
        def relative(x):
            return tuple(sum(x[i] for i in s) % 2 for size in range(0,11,2)
                         for s in combinations(range(10), size))
        self.assertEqual(len(relative(A)), 512)
        self.assertEqual(relative(A), relative(C))
        self.assertEqual(relative(B), relative(D))
        self.assertNotEqual(relative(A), relative(B))
        joint = add(B,D)
        self.assertEqual(joint, add(C,C))
        ways = [(add(x,y), (x,y), any(z[0] == 0 for z in (x,y)))
                for x,y in product((A,B,C,D),repeat=2) if add(x,y) == joint]
        cell, = t.audit_joint_correspondence([joint], ways, exhaustive=True)
        self.assertEqual(cell["status"], "mixed")
        self.assertEqual(cell["for"], ((B,D),(D,B)))
        self.assertEqual(cell["against"], ((C,C),))
        # A missing observation of the constituent vacancy cannot prove exclusion.
        pending, = t.audit_joint_correspondence([joint], ways[1:2], exhaustive=False)
        self.assertEqual(pending["status"], "unresolved")

    def test_occupied_names(self):
        for base,width,k in ((2,3,4),(3,2,3),(4,2,3)):
            # Generate whole numbers. Obtain column totals only from the record.
            cells = {}
            for names in product(range(base**width),repeat=k):
                total = sum(names)
                carry = 0
                totals = []
                for j in range(width):
                    place = base**j
                    outgoing = sum(n%(base*place) for n in names)//(base*place)
                    totals.append(total//place%base+base*outgoing-carry)
                    carry = outgoing
                support = tuple(i for i,n in enumerate(names) if n)
                cells.setdefault(tuple(totals),Counter())[support] += 1
            self.assertEqual(len(cells),(k*(base-1)+1)**width)
            for totals,actual in cells.items():
                lower = (max(totals)+base-2)//(base-1)
                upper = min(k,sum(totals))
                self.assertEqual(set(actual),{s for m in range(lower,upper+1)
                                                for s in combinations(range(k),m)})
                # Coefficients with every name outside a chosen subset vacant.
                expected = Counter()
                named = Counter()
                for i in range(k+1):
                    coeff = Counter(map(sum,product(range(base),repeat=i)))
                    restricted = 1
                    for n in totals:
                        restricted *= coeff[n]
                    for subset in combinations(range(k),i):
                        outside = sorted(set(range(k))-set(subset))
                        for j in range(k-i+1):
                            for extra in combinations(outside,j):
                                named[tuple(sorted(subset+extra))] += (-1)**j*restricted
                    f = comb(k,i)*restricted
                    for j in range(k-i+1):
                        expected[i+j] += f*(-1)**j*comb(k-i,j)
                self.assertEqual({s:v for s,v in named.items() if v},dict(actual))
                for m in range(k+1):
                    self.assertEqual(expected[m],sum(v for s,v in actual.items() if len(s)==m))

        joint = [(a,3-a) for a in range(4)]
        for same,verdict in ((True,"forced"),(False,"excluded"),(None,"mixed")):
            witnesses = []
            for row in joint:
                shared = any(n%2 and n//2 for n in row)
                if same is None or same == shared:
                    witnesses.append(((3,0,0),row,0 in row))
            cell, = t.audit_joint_correspondence([(3,0,0)],witnesses,exhaustive=True)
            self.assertEqual(cell["status"],verdict)
            for bit in (1,2):
                self.assertEqual(sum(bool(row[0]&bit) for _,row,_ in witnesses)*2,len(witnesses))

    def test_subdivision(self):
        for p, q in product(range(1, 10), repeat=2):
            d = p * q // gcd(p, q)
            for a, b in product(range(p), range(q)):
                expected = tuple(i for i in range(d) if i % p == a and i % q == b)
                for obs in permutations(((p, (a - p,)), (q, (b,)))):
                    self.assertEqual(t.compatible_offsets(obs), (d, expected))
        self.assertEqual(t.compatible_offsets([]), (1, (0,)))
        self.assertEqual(t.compatible_offsets([(3, ())]), (3, ()))
        # Three sets have pairwise intersections. None survives all three.
        choices = [(3, (0, 1)), (3, (1, 2)), (3, (2, 0))]
        for part in combinations(choices, 2):
            self.assertTrue(t.compatible_offsets(part)[1])
        self.assertEqual(t.compatible_offsets(choices), (3, ()))

    def test_every_proper_subdivision(self):
        def project(load, d):
            return tuple(sum(load[i::d]) for i in range(d))

        for n in range(1, 65):
            divisors = [d for d in range(1, n) if n % d == 0]
            rows = list(t.subdivision_contrasts(n))
            keys = {x for x, _ in rows}
            self.assertEqual(len(keys), sum(gcd(i, n) == 1 for i in range(n)))
            self.assertEqual(len(keys), len(rows))
            if n > 1:
                balanced = sum(all(i % d != j % d for d in divisors if d > 1)
                               for i, j in combinations(range(n), 2))
                self.assertEqual(2*balanced, n*len(rows))
            for x, delta in rows:
                self.assertEqual(set(delta) & keys, {x})
                self.assertEqual(delta[x], 1)
                vector = tuple(delta.get(i, 0) for i in range(n))
                for d in divisors:
                    self.assertEqual(project(vector, d), (0,)*d)
            # Independent invisible change. Multiplication by any unit
            # permutes all proper margins. A translated change is still invisible.
            for step in range(1, n+1):
                if gcd(step, n) != 1:
                    continue
                target = [0]*n
                for x, delta in rows:
                    for i, v in delta.items():
                        target[(step*i+1) % n] += v*(x+1)
                actual = [0]*n
                for x, delta in rows:
                    for i, v in delta.items():
                        actual[i] += target[x]*v
                self.assertEqual(actual, target)

        gaps = set(range(10)) - {10*i//7 for i in range(7)}
        alternatives = []
        for positions in combinations(range(10), 3):
            if all(Counter(x % d for x in positions) == Counter(x % d for x in gaps)
                   for d in (1, 2, 5)):
                alternatives.append(positions)
        self.assertEqual(alternatives, [(1, 3, 4), (1, 8, 9), (3, 6, 9)])
        for positions in alternatives:
            load = [int(i in positions)-int(i in gaps) for i in range(10)]
            for x, delta in t.subdivision_contrasts(10):
                weight = load[x]
                for i, v in delta.items():
                    load[i] -= weight*v
            self.assertEqual(load, [0]*10)
        # Six independent prime directions participate in a single contrast.
        _, delta = next(t.subdivision_contrasts(2*3*5*7*11*13))
        self.assertEqual(Counter(delta.values()), {-1:32, 1:32})
        for bad in (0, -1, True):
            with self.assertRaises(t.PRCTInputError):
                list(t.subdivision_contrasts(bad))

    def test_seven_places(self):
        left = [(a, counts(a)) for a in placements((3, 3, 3, 5, 4, 5, 5))]
        right = [(b, counts(b)) for b in placements((5, 3, 3, 4, 3, 5, 5))]
        self.assertEqual((len(left), len(right)), (81, 81))
        rows = []
        for (a, u), (b, v) in product(left, right):
            diff = tuple(x - y for x, y in zip(u, v))
            self.assertEqual((sum(diff[:9]), sum(diff[9:])), (4, 4))
            # A change of population. Two occupants move to place 0, one
            # from 3 and one from 4. Each keeps its section. All others stay.
            fixed = all(a[i] == b[i] for i in (1, 2, 5, 6))
            possible = fixed and all(
                a[3][j] >= b[3][j] and a[4][j] >= b[4][j] and
                b[0][j] - a[0][j] == a[3][j] - b[3][j] + a[4][j] - b[4][j]
                for j in range(3))
            rows.append((diff, (a, b), possible))
        classes = t.audit_joint_correspondence(tuple(dict.fromkeys(d for d, _, _ in rows)),
                                               rows, exhaustive=True)
        self.assertEqual(len(classes), 729)
        ties = [c for c in classes if c["cell"][0] == c["cell"][9] == 0]
        self.assertEqual(len(ties), 60)
        for c in classes:
            self.assertEqual(len(c["for"]) + len(c["against"]), 9)
            # The second population's relative translation is still free.
            offsets = Counter((b[5].index(1) - a[5].index(1)) % 3
                              for a, b in c["for"] + c["against"])
            self.assertEqual(offsets, {0: 3, 1: 3, 2: 3})
        # Independent count. In A choose a double section at 3, distinct
        # from the double at 4, then move one from each. No choices in B remain.
        moves = sum(sum(row[3][j] == 2 and row[4][j] == 1 for j in range(3))
                    for row, _ in left)
        self.assertEqual(sum(len(c["for"]) for c in classes), moves)
        self.assertEqual(moves, 108)
        self.assertEqual(Counter(c["status"] for c in classes), {"mixed": 36, "excluded": 693})
        self.assertEqual(Counter(c["status"] for c in ties), {"excluded": 48, "mixed": 12})
        self.assertEqual(sum(len(c["for"]) for c in ties), 36)
        # Lift actual transitions. A fine slot can receive a moving person
        # only if the slot is vacant at the destination.
        for k in range(2, 6):
            options = {n: tuple(map(frozenset, combinations(range(k), n))) for n in (1, 2)}
            migrations = sum(len(src - dst) for src, dst in product(options[2], options[1]))
            self.assertEqual(migrations, k * (k - 1)**2)
            for c in ties:
                for a, b in c["for"]:
                    total = 1
                    for j in range(3):
                        changed = [i for i in range(7) if a[i][j] != b[i][j]]
                        if changed:
                            self.assertEqual(len(changed), 2)
                            total *= migrations
                        for i in range(7):
                            if i not in changed:
                                total *= len(options[a[i][j]])
                    self.assertEqual(total, k**14 * comb(k, 2)**5 * (k-1)**4)

    def test_inside_every_section(self):
        for k in range(2, 9):
            for r in range(3):
                lifts = t.compatible_offsets(((3, (r,)), (3*k, range(3*k))))[1]
                self.assertEqual(lifts, tuple(range(r, 3*k, 3)))
                # All rotations inside each parent, compared with rotations
                # preserving one common cyclic order through all parents.
                local = {tuple((j + r) % 3 + 3 * ((j // 3 + shift[j % 3]) % k)
                               for j in range(3*k)) for shift in product(range(k), repeat=3)}
                global_maps = {tuple((j + x) % (3*k) for j in range(3*k)) for x in lifts}
                self.assertEqual(len(local), k**3)
                self.assertTrue(global_maps < local)
            for pop in ((3, 3, 3, 5, 4, 5, 5), (5, 3, 3, 4, 3, 5, 5)):
                for a in placements(pop):
                    ways = 1
                    for row in a:
                        for value in row:
                            ways *= len(tuple(combinations(range(k), value)))
                    self.assertEqual(ways, k**14 * comb(k, 2)**7)
            for m in range(2, 6):
                # Distinct final slots need not have distinct parents.
                kept = sum(x % k != y % k for x, y in combinations(range(k*m), 2))
                self.assertEqual(kept, comb(k, 2) * m**2)
                self.assertEqual(comb(k*m, 2) - kept, k * comb(m, 2))

    def test_joint_exclusions(self):
        # Incidence restricted to 64, 67, 69, 70 in the published deck.
        # Each varying column is injective on these four occurrences.
        fixed = ("WHO","HOW","WHICH")
        separate = ("WHAT","WHERE","WHEN","WHY","WAY","NOT")
        bundle = ("mask","mod8","mod9")
        columns = fixed + separate + bundle
        shared = {c: (0,)*4 if c in fixed else (0,1,2,3) for c in columns}
        for mode, expected in (("single",9),("joint",7),("protected",None),("constant",8)):
            events = [(c,) for c in columns if c not in bundle]
            events.extend([bundle] if mode=="joint" else [(c,) for c in bundle])
            rows = []
            for size in range(len(events)+1):
                for incident in combinations(events,size):
                    lost = {c for part in incident for c in part}
                    if mode in ("protected","constant") and set(bundle) <= lost:
                        continue
                    readings = shared
                    if mode=="constant" and {"mod8","mod9"} <= lost:
                        readings = dict(shared,mask=(0,)*4)
                    live = [readings[c] for c in columns if c not in lost]
                    together = all(len(set(field))==1 for field in live)
                    required = separate + (bundle[1:] if mode=="constant" else bundle)
                    self.assertEqual(together, set(required) <= lost)
                    rows.append((mode,incident,together))
            report, = t.audit_joint_correspondence([mode],rows,exhaustive=True)
            self.assertEqual(min(map(len,report["for"]),default=None),expected)
            self.assertEqual(report["status"],"excluded" if expected is None else "mixed")
            self.assertEqual(len(report["for"]),0 if expected is None else 8)
            self.assertEqual(len(rows),len(report["for"])+len(report["against"]))
        # Every proper projection agrees. All the complete occurrences differ.
        n = 11
        words = list(product((0, 1), repeat=n))
        parity = [set(w for w in words if sum(w) % 2 == b) for b in (0, 1)]
        for j in range(n):
            self.assertEqual(*({w[:j]+w[j+1:] for w in p} for p in parity))
        for p, target in zip(parity, ("forced", "excluded")):
            rows = [(w[:-1], w, w[-1] == sum(w[:-1]) % 2) for w in p]
            verdicts = t.audit_joint_correspondence(list(product((0, 1), repeat=n-1)),
                                                    rows, exhaustive=True)
            self.assertEqual(Counter(c["status"] for c in verdicts), {target: 1024})
        rows = [(0, "one", True), (0, "one", True), (False, "unread", None)]
        cells = t.audit_joint_correspondence([0, False, 2], rows, exhaustive=True)
        self.assertEqual([x["status"] for x in cells], ["forced", "unresolved", "unsupported"])
        self.assertEqual(cells[0]["for"], ("one", "one"))
        self.assertEqual(t.audit_joint_correspondence([0], rows[:2], exhaustive=False)[0]["status"],
                         "unresolved")

    def test_missing_evidence(self):
        for value in (None, "FAIL", 0, 1, [], ()):
            for good, bad in ((True, value), (value, False)):
                result = t.audit_falsifier_non_vacuity(lambda x: x, good, {"other": bad})
                self.assertFalse(result["is_non_vacuous_separator"])
                self.assertEqual(result["verdict"], "INCOMPLETE_EVIDENCE")
        with self.assertRaises(t.PRCTInputError):
            t.audit_rankfree_bit_chart_ut6_ut7([])
        with self.assertRaises(t.PRCTInputError):
            t.audit_spectral_gap_ut8b(dyadic_times=(4, 4))
        with self.assertRaises(t.PRCTInputError):
            t.audit_typed_interpretation_atlas(["a", "b"], [{"u":"a","v":"b","map":int}]*2, {})
        for word in (1920, ~1920):
            report = t.audit_cylinder_tower_ut6(word, max_rank=3)
            self.assertIsNone(report["stabilization_exact"])
            self.assertFalse(report["all_exact"])
            self.assertEqual(report["first_permanent_agreement_rank"], 2)
        # Equal omitted contributions at two different scales cancel only together.
        word = (1 << 3) | (1 << 7) | (1 << 11)
        report = t.audit_cylinder_tower_ut6(word, max_rank=4)
        self.assertEqual([r["matches_h_inf"] for r in report["levels"]], [True, False, True])
        self.assertEqual(report["first_permanent_agreement_rank"], 4)
