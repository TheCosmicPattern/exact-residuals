"""Unbounded Nonsymmetric Tessellation (UT0-UT8) & Implicatory Cartography (Q160, Asymmetric Windows, Open m-Way Striping).

Planar expressions specify ordered binary operations. The correspondence audit
also accepts simultaneous conditions of arbitrary arity. Neither a tree nor a
common set of participants is required there. Its witnesses specify which
configurations can actually occur together, including those the readings merge.

Zero external dependencies; 100% exact `int` / `Fraction` arithmetic throughout.
"""
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import gcd
from typing import Any, Callable, Iterable, Mapping, Optional, Sequence, Union

from ._core import (
    PRCTInputError,
    exact_int,
    permissive_rational,
    positive_int,
    typed_reading_key,
)


# =============================================================================
# PART A: UNBOUNDED NONSYMMETRIC TESSELLATION (UT0 - UT8)
# =============================================================================


@dataclass(frozen=True)
class RawLeaf:
    """Ordered leaf of the free nonsymmetric planar operad `Tree_A(Sigma)` (UT0)."""

    value: Any
    label: Optional[str] = None


@dataclass(frozen=True)
class RawNode:
    """Internal binary constructor of `Tree_A(Sigma)` retaining full parenthesization & label (UT0)."""

    op: str
    left: "RawTree"
    right: "RawTree"


RawTree = Union[RawLeaf, RawNode]


@dataclass(frozen=True)
class ChordRecord:
    """Completed terminal chord record at one internal vertex (UT0 / UT3)."""

    address: str
    op: str
    left: Any
    right: Any
    parent: Any
    defect: Any


DEFAULT_BIT_OPS: dict[str, Callable[[int, int], int]] = {
    "xor": lambda x, y: x ^ y,
    "or": lambda x, y: x | y,
    "and": lambda x, y: x & y,
    "nand": lambda x, y: ~(x & y),
    "add": lambda x, y: x + y,
}


def deviation_word(x: int) -> int:
    """Bits differing from the infinite sign extension. Both 5 and -6 give 0b101."""
    xv = exact_int(x, "x")
    return xv if xv >= 0 else ~xv


def h_inf_rankfree(x: int) -> int:
    """XOR the one-based positions that differ from the sign extension (UT6)."""
    word = deviation_word(x)
    out = 0
    pos = 1
    while word:
        if word & 1:
            out ^= pos
        word >>= 1
        pos += 1
    return out


def h_inf_crossings(u: int, v: int) -> dict[int, tuple[int, int]]:
    """Exponent -> (signed count, XOR per crossing). Keep even zero effects.

    Nonzero boundaries are partitioned by exact 2-adic valuation. Key -1
    denotes the sign change at zero. Count boundaries n with
    min(u, v) < n <= max(u, v), with negative counts on a reverse traversal.
    """
    if type(u) is not int or type(v) is not int:
        raise TypeError("integer addresses required")
    out = {}
    if (u < 0) != (v < 0):
        out[-1] = (1 if v > u else -1, 0)
    change = 0
    for k in range(max(abs(u),abs(v)).bit_length()):
        change ^= k+1
        offset = 1 << k
        width = 2*offset
        count = (v-offset)//width - (u-offset)//width
        if count:
            out[k] = (count, change)
    return out


def h_inf_window(w: int, nbits: int) -> int:
    """Terminal finite cylinder of `H_inf` restricted to `nbits` bits (`columns = binary(1..nbits)`, UT6.4)."""
    wv = exact_int(w, "w")
    nb = positive_int(nbits, "nbits")
    s = 0
    for pos in range(nb):
        if (wv >> pos) & 1:
            s ^= pos + 1
    return s


def carry_word_binary(x: int, y: int) -> int:
    """Exact incoming-carry word `C(x, y) = (x + y) ^ x ^ y` in infinite two's-complement (UT7)."""
    xv = exact_int(x, "x")
    yv = exact_int(y, "y")
    return (xv + yv) ^ xv ^ yv


def two_scene_eversion_armature(
    z: int,
    y_next: int,
    w: int,
    q: int,
    pow2s: int,
) -> dict[str, Any]:
    """Residual-kept two-scene eversion armature (mirrors Lean `two_scene_eversion_armature`).

    Given Scene A -> B (`z - pow2s * w == q`) and Scene B -> A (`y_next - w == q`), keeping
    the exact anchor residual `q * (pow2s - 1)` yields both cross-scene identities with zero
    rounding loss:
      1. `z - y_next == (pow2s - 1) * w`
      2. `pow2s * y_next - z == q * (pow2s - 1)`
    while flipping `q -> -q` separates the mirror scene by exact defect `2 * q`.
    """
    zv = exact_int(z, "z")
    yn = exact_int(y_next, "y_next")
    wv = exact_int(w, "w")
    qv = exact_int(q, "q")
    p2 = exact_int(pow2s, "pow2s")
    scene_ab = zv - p2 * wv
    scene_ba = yn - wv
    coupled = (scene_ab == qv) and (scene_ba == qv)
    diff_id = (zv - yn) == (p2 - 1) * wv
    anchor_id = (p2 * yn - zv) == qv * (p2 - 1)
    mirror_gap = scene_ab - (-scene_ab)
    return {
        "scene_ab_residual": scene_ab,
        "scene_ba_residual": scene_ba,
        "coupled_at_q": coupled,
        "cross_scene_difference_exact": diff_id,
        "anchor_residual_exact": anchor_id,
        "mirror_sign_flip_gap": mirror_gap,
        "armature_exact": coupled and diff_id and anchor_id and (mirror_gap == 2 * qv),
    }


def raw_eval(tree: RawTree, ops: Mapping[str, Callable[[Any, Any], Any]]) -> Any:
    """Evaluate a raw planar tree with NO observation argument (UT0)."""
    if isinstance(tree, RawLeaf):
        return tree.value
    if tree.op not in ops:
        raise PRCTInputError(f"unknown operation label {tree.op!r}")
    return ops[tree.op](raw_eval(tree.left, ops), raw_eval(tree.right, ops))


def tree_leaves(tree: RawTree) -> list[Any]:
    """Return ordered raw leaf values of `tree` left-to-right."""
    if isinstance(tree, RawLeaf):
        return [tree.value]
    return tree_leaves(tree.left) + tree_leaves(tree.right)


def _observed_tree(tree, ops, obs_h, sub, address):
    """Evaluate every occurrence once, then observe the completed tree."""
    occurrences = []

    def evaluate(node, place):
        if isinstance(node, RawLeaf):
            value = node.value
        else:
            if node.op not in ops:
                raise PRCTInputError(f"unknown operation label {node.op!r}")
            left = evaluate(node.left, place + "L")
            right = evaluate(node.right, place + "R")
            value = ops[node.op](left, right)
        occurrences.append((place, node, value))
        return value

    root = evaluate(tree, address)
    readings = {}
    leaves = []
    chords = []
    for place, node, value in occurrences:
        observed = obs_h(value)
        readings[place] = value, observed
        if isinstance(node, RawLeaf):
            leaves.append(observed)
        else:
            left, left_obs = readings[place + "L"]
            right, right_obs = readings[place + "R"]
            defect = sub(sub(observed, left_obs), right_obs)
            chords.append(ChordRecord(place, node.op, left, right, value, defect))
    return root, readings[address][1], leaves, chords


def terminal_chord(
    tree: RawTree,
    ops: Mapping[str, Callable[[Any, Any], Any]],
    obs_h: Callable[[Any], Any],
    *,
    sub_fn: Optional[Callable[[Any, Any], Any]] = None,
    address: str = "",
) -> list[ChordRecord]:
    """Annotate defects strictly AFTER raw child and parent values exist (UT0 / UT1 / UT3)."""
    if isinstance(tree, RawLeaf):
        return []
    sub = sub_fn if sub_fn is not None else (lambda a, b: a - b)
    return _observed_tree(tree, ops, obs_h, sub, address)[3]


def verify_root_telescoping(
    tree: RawTree,
    ops: Mapping[str, Callable[[Any, Any], Any]],
    obs_h: Callable[[Any], Any],
    *,
    add_fn: Optional[Callable[[Any, Any], Any]] = None,
    sub_fn: Optional[Callable[[Any, Any], Any]] = None,
    zero: Any = 0,
) -> dict[str, Any]:
    """Verify UT1 root telescoping `h(eval(T)) == sum_leaves h(l) + sum_internal delta` for arbitrary `h`."""
    add = add_fn if add_fn is not None else (lambda a, b: a + b)
    sub = sub_fn if sub_fn is not None else (lambda a, b: a - b)
    root_raw, root_obs, leaves, chords = _observed_tree(tree, ops, obs_h, sub, "")
    leaf_sum = zero
    for reading in leaves:
        leaf_sum = add(leaf_sum, reading)
    defect_sum = zero
    for ch in chords:
        defect_sum = add(defect_sum, ch.defect)
    rhs = add(leaf_sum, defect_sum)
    return {
        "root_raw": root_raw,
        "root_observed": root_obs,
        "leaf_count": len(leaves),
        "internal_vertex_count": len(chords),
        "leaf_boundary_sum": leaf_sum,
        "total_defect_residual": defect_sum,
        "telescoped_rhs": rhs,
        "ut1_exact": root_obs == rhs,
        "terminal_chord": tuple(chords),
    }


def check_delayed_observation_congruence(
    obs_q: Callable[[Any], Any],
    op_star: Callable[[Any, Any], Any],
    domain_samples: Sequence[Any],
) -> dict[str, Any]:
    """UT2 Delayed-Observation Congruence Criterion: test if `ker(q)` is a two-sided congruence for `op_star`.

    An observation `q : X -> Y` may recursively replace raw states under `op_star` IF AND ONLY IF
    `q(x) = q(x') and q(y) = q(y') => q(x * y) = q(x' * y')`. When this fails, observation-only
    recursion can lose a distinction. On a finite sample, agreement gives an induced
    observation for one product. Iteration is certified here only when every product
    stays in the sample. Operations and observations are functions of their arguments.
    """
    samples = list(domain_samples)
    if not samples:
        raise PRCTInputError("domain_samples must be non-empty")
    def state_key(value):
        # Exact scalar values have a specified equality. For opaque objects we
        # can certify a return to the same object without guessing its semantics.
        if type(value) in (type(None), bool, int, str, bytes, Fraction):
            return type(value), value
        return type(value), id(value)

    sample_keys = {state_key(x) for x in samples}
    first_unverified_product = None
    products_checked = 0
    fibers: dict[Any, list[Any]] = defaultdict(list)
    obs_vals: dict[Any, Any] = {}
    for x in samples:
        qx = obs_q(x)
        k = typed_reading_key(qx)
        fibers[k].append(x)
        obs_vals[k] = qx

    counterexamples: list[dict[str, Any]] = []
    fiber_keys = list(fibers.keys())

    for kx in fiber_keys:
        xs = fibers[kx]
        for ky in fiber_keys:
            ys = fibers[ky]
            first_pair: Optional[tuple[Any, Any, Any, Any]] = None
            for x in xs:
                for y in ys:
                    out_raw = op_star(x, y)
                    products_checked += 1
                    if first_unverified_product is None and state_key(out_raw) not in sample_keys:
                        first_unverified_product = {"left": x, "right": y, "product": out_raw}
                    out_obs = obs_q(out_raw)
                    out_key = typed_reading_key(out_obs)
                    if first_pair is None:
                        first_pair = (x, y, out_obs, out_key)
                    elif out_key != first_pair[3]:
                        counterexamples.append({
                            "x": first_pair[0],
                            "x_prime": x,
                            "y": first_pair[1],
                            "y_prime": y,
                            "shared_q_x": obs_vals[kx],
                            "shared_q_y": obs_vals[ky],
                            "q_x_star_y": first_pair[2],
                            "q_x_prime_star_y_prime": out_obs,
                        })
                        break
                if counterexamples and len(counterexamples) >= 8:
                    break
            if counterexamples and len(counterexamples) >= 8:
                break
        if counterexamples and len(counterexamples) >= 8:
            break

    holds = len(counterexamples) == 0
    closed = first_unverified_product is None and products_checked == len(samples)**2
    admissible = False if not holds else True if closed else None
    return {
        "sample_count": len(samples),
        "fiber_count": len(fibers),
        "congruence_holds_on_samples": holds,
        "observation_recursion_admissible": admissible,
        "sample_closure_verified": closed,
        "first_unverified_product": first_unverified_product,
        "products_checked": products_checked,
        "recursion_scope": "supplied sample" if admissible is True else None,
        "verdict": (
            "DELAY_OBSERVATION_UNTIL_TERMINAL" if not holds else
            "CONGRUENCE_ADMISSIBLE" if closed else "SAMPLE_AGREEMENT_ONLY"
        ),
        "minimal_counterexample": counterexamples[0] if counterexamples else None,
        "counterexample_count_recorded": len(counterexamples),
        # With agreement, every ordered pair of typed fibres has one output.
        "induced_operation_size": len(fibers)**2 if holds else 0,
    }


def compare_reassociation_chords(
    tree_a: RawTree,
    tree_b: RawTree,
    ops: Mapping[str, Callable[[Any, Any], Any]],
    obs_h: Callable[[Any], Any],
    *,
    add_fn: Optional[Callable[[Any, Any], Any]] = None,
    sub_fn: Optional[Callable[[Any, Any], Any]] = None,
    zero: Any = 0,
) -> dict[str, Any]:
    """Verify UT3 reassociation displacement `R_h(T) - R_h(T') == h(eval(T)) - h(eval(T'))` & route retention."""
    sub = sub_fn if sub_fn is not None else (lambda a, b: a - b)
    la, lb = tree_leaves(tree_a), tree_leaves(tree_b)
    if [typed_reading_key(v) for v in la] != [typed_reading_key(v) for v in lb]:
        raise PRCTInputError("UT3 requires both trees to carry the same ordered leaf sequence")
    ra = verify_root_telescoping(tree_a, ops, obs_h, add_fn=add_fn, sub_fn=sub, zero=zero)
    rb = verify_root_telescoping(tree_b, ops, obs_h, add_fn=add_fn, sub_fn=sub, zero=zero)
    res_diff = sub(ra["total_defect_residual"], rb["total_defect_residual"])
    obs_diff = sub(ra["root_observed"], rb["root_observed"])
    chords_a = ra["terminal_chord"]
    chords_b = rb["terminal_chord"]
    return {
        "leaves_identical": True,
        "root_raw_a": ra["root_raw"],
        "root_raw_b": rb["root_raw"],
        "endpoint_observed_displacement": obs_diff,
        "residual_displacement": res_diff,
        "ut3_exact": (res_diff == obs_diff) and ra["ut1_exact"] and rb["ut1_exact"],
        "endpoint_invariant": obs_diff == zero,
        "internal_chords_differ": chords_a != chords_b,
        "route_retained_despite_endpoint_invariance": (obs_diff == zero) and (chords_a != chords_b),
        "chord_a": chords_a,
        "chord_b": chords_b,
    }


def trace_unbounded_self_feedback(
    x0: Any,
    step_specs: Sequence[tuple[str, Callable[[Any, Any], Any], Callable[[Any], Any]]],
    obs_h: Callable[[Any], Any],
    *,
    add_fn: Optional[Callable[[Any, Any], Any]] = None,
    sub_fn: Optional[Callable[[Any, Any], Any]] = None,
) -> dict[str, Any]:
    """Verify UT4 dynamic self-feedback `x_{j+1} = x_j star_j phi_j(x_j)` telescoping with no chosen epoch."""
    add = add_fn if add_fn is not None else (lambda a, b: a + b)
    sub = sub_fn if sub_fn is not None else (lambda a, b: a - b)
    state = x0
    state_reading = obs_h(state)
    rhs = state_reading
    chords: list[ChordRecord] = []
    all_steps_exact = True
    for j, (op_name, star_j, phi_j) in enumerate(step_specs):
        fb = phi_j(state)
        nxt = star_j(state, fb)
        feedback_reading = obs_h(fb)
        next_reading = obs_h(nxt)
        d_j = sub(sub(next_reading, state_reading), feedback_reading)
        rhs = add(add(rhs, feedback_reading), d_j)
        chords.append(ChordRecord(f"step:{j}", op_name, state, fb, nxt, d_j))
        state = nxt
        state_reading = next_reading
        if state_reading != rhs:
            all_steps_exact = False
    return {
        "initial_state": x0,
        "final_state": state,
        "steps_executed": len(step_specs),
        "final_observed": state_reading,
        "telescoped_rhs": rhs,
        "ut4_exact_every_step": all_steps_exact,
        "chord_trace": tuple(chords),
    }


def terminal_chord_ratios(
    chords: Sequence[ChordRecord],
    predicates: Mapping[str, Callable[[ChordRecord], bool]],
) -> dict[str, Any]:
    """Compute exact `Fraction` terminal ratios `mu_T(B) = |{v : B(chord(v))}| / |I(T)|` (UT5)."""
    n = len(chords)
    if n == 0:
        raise PRCTInputError("terminal_chord_ratios requires a non-empty completed chord sequence")
    ratios: dict[str, dict[str, Any]] = {}
    for name, pred in predicates.items():
        hits = sum(1 for ch in chords if pred(ch))
        ratios[name] = {"hits": hits, "total": n, "ratio": Fraction(hits, n)}
    return {"internal_count": n, "ratios": ratios}


def _gf2_rank_ints(values: Iterable[int]) -> int:
    basis: dict[int, int] = {}
    for val in values:
        x = val
        while x:
            piv = x.bit_length() - 1
            if piv in basis:
                x ^= basis[piv]
            else:
                basis[piv] = x
                break
    return len(basis)


def audit_rankfree_bit_chart_ut6_ut7(
    values: Sequence[int] = tuple(range(-16, 17)),
    *,
    span_directions: int = 14,
) -> dict[str, Any]:
    """Verify UT6 rank-free bit chart `H_inf`, `[7,4,3]` terminal cylinder, UT7 operation natures & UT2 failures."""
    vals = [exact_int(v, "value") for v in values]
    if not vals:
        raise PRCTInputError("no integer supplied for the operation checks")

    # 1. UT6.4: arbitrary-width H_inf cylinder laws (subsuming width-7 [7,4,3] & width-10 pinnings)
    # Complement blindness holds iff XOR_{j=1}^n j == 0 (i.e. n % 4 == 3); ADD breaks UT2 for every n >= 4.
    arbitrary_width_comp_ok = True
    arbitrary_width_add_break_ok = True
    for nbits in (3, 4, 5, 7, 8, 10, 11, 12, 15):
        all_ones = (1 << nbits) - 1
        expected_blind = (nbits % 4) == 3
        sample_w = (0x5A5A & all_ones)
        is_blind = (h_inf_window(sample_w ^ all_ones, nbits) == h_inf_window(sample_w, nbits))
        if is_blind != expected_blind:
            arbitrary_width_comp_ok = False
        if nbits >= 4:
            if not (
                h_inf_window(7, nbits) == h_inf_window(0, nbits)
                and h_inf_window(8, nbits) != h_inf_window(1, nbits)
            ):
                arbitrary_width_add_break_ok = False

    window7_exact = True
    not_blind_7 = True
    for w in range(128):
        if h_inf_window(w, 7) != h_inf_rankfree(w):
            window7_exact = False
        if h_inf_window(w ^ 0x7F, 7) != h_inf_window(w, 7):
            not_blind_7 = False

    # 2. UT6 & UT7 across both positive (eventual-0) and negative (eventual-1) integer sectors
    comp_inv = True
    xor_lin = True
    or_exact = True
    and_exact = True
    nand_exact = True
    add_exact = True
    duality_exact = True

    def _d(op: str, x: int, y: int) -> int:
        return h_inf_rankfree(DEFAULT_BIT_OPS[op](x, y)) ^ h_inf_rankfree(x) ^ h_inf_rankfree(y)

    for x in vals:
        hx = h_inf_rankfree(x)
        if h_inf_rankfree(~x) != hx:
            comp_inv = False
        for y in vals:
            hy = h_inf_rankfree(y)
            if h_inf_rankfree(x ^ y) != (hx ^ hy):
                xor_lin = False
            d_or = _d("or", x, y)
            d_and = _d("and", x, y)
            if _d("xor", x, y) != 0:
                xor_lin = False
            if d_or != h_inf_rankfree(x & y):
                or_exact = False
            if d_and != h_inf_rankfree(x | y):
                and_exact = False
            if _d("nand", x, y) != h_inf_rankfree(x | y):
                nand_exact = False
            if _d("add", x, y) != h_inf_rankfree(carry_word_binary(x, y)):
                add_exact = False
            if (d_or ^ d_and) != (hx ^ hy):
                duality_exact = False

    # 3. UT2 exact counterexample witness: a = 0b111, y = 0b1 (H_inf(a) == H_inf(0) == 0)
    a_wit, y_wit = 0b111, 0b1
    ut2_splits = {
        op: (h_inf_rankfree(DEFAULT_BIT_OPS[op](0, y_wit)), h_inf_rankfree(DEFAULT_BIT_OPS[op](a_wit, y_wit)))
        for op in ("xor", "or", "and", "nand", "add")
    }
    ut2_expected = {"xor": (1, 1), "or": (1, 0), "and": (0, 1), "nand": (0, 1), "add": (1, 4)}
    ut2_witness_exact = (h_inf_rankfree(a_wit) == 0 == h_inf_rankfree(0)) and (ut2_splits == ut2_expected)

    # 4. Full GF(2) defect spans on OR/AND/NAND/ADD vs 0 on XOR
    d_n = positive_int(span_directions, "span_directions")
    target_rank = d_n.bit_length()
    spans = {
        op: _gf2_rank_ints(_d(op, 1 << j, 1 << j) for j in range(d_n))
        for op in ("xor", "or", "and", "nand", "add")
    }
    spans_exact = (
        spans["xor"] == 0
        and spans["or"] == target_rank
        and spans["and"] == target_rank
        and spans["nand"] == target_rank
        and spans["add"] == target_rank
    )

    all_exact = (
        arbitrary_width_comp_ok
        and arbitrary_width_add_break_ok
        and window7_exact
        and not_blind_7
        and comp_inv
        and xor_lin
        and or_exact
        and and_exact
        and nand_exact
        and add_exact
        and duality_exact
        and ut2_witness_exact
        and spans_exact
    )
    return {
        "arbitrary_width_complement_blind_exact": arbitrary_width_comp_ok,
        "arbitrary_width_add_breaks_ut2_exact": arbitrary_width_add_break_ok,
        "window7_is_hamming743_cylinder": window7_exact,
        "window7_complement_blind": not_blind_7,
        "ut6_complement_invariant": comp_inv,
        "ut6_xor_linear": xor_lin,
        "ut7_or_exact": or_exact,
        "ut7_and_exact": and_exact,
        "ut7_nand_exact": nand_exact,
        "ut7_add_carry_exact": add_exact,
        "ut7_or_and_duality_exact": duality_exact,
        "ut2_counterexample_a7_y1": ut2_splits,
        "ut2_non_xor_forbid_observation_recursion": ut2_witness_exact,
        "defect_gf2_spans": spans,
        "spans_exact": spans_exact,
        "all_exact": all_exact,
    }


def exact_germ_order_ut8(
    tail_coeffs: Sequence[int],
    order: int,
    *,
    dyadic_exponents: Sequence[int] = (1, 2, 3, 4, 5, 6),
) -> dict[str, Any]:
    """Exact rational UT8a germ factorization `f(z) == z^order * g(z)` (`g(0) != 0`), reading order/offset only."""
    r = exact_int(order, "order")
    if r < 0:
        raise PRCTInputError("order must be >= 0")
    tail = [exact_int(c, "tail_coeff") for c in tail_coeffs]
    if not tail or tail[0] == 0:
        raise PRCTInputError("tail_coeffs must have nonzero constant term g(0) != 0")
    coeffs = [0] * r + tail

    def _eval(cs: Sequence[int], z: Fraction) -> Fraction:
        acc = Fraction(0)
        p = Fraction(1)
        for c in cs:
            acc += c * p
            p *= z
        return acc

    checks_ok = True
    samples = []
    for t in dyadic_exponents:
        z = Fraction(1, 1 << positive_int(t, "t"))
        fz = _eval(coeffs, z)
        gz = _eval(tail, z)
        ok = fz == (z ** r) * gz
        if not ok:
            checks_ok = False
        samples.append({"t": t, "z": z, "f_z": fz, "g_z": gz, "exact": ok})
    return {
        "order_r": r,
        "g0": tail[0],
        "germ_factorization_exact": checks_ok,
        "reads_order_only_not_global_location": True,
        "samples": tuple(samples),
    }


def audit_spectral_gap_ut8b(
    eigenvalues: Sequence[Any] = (0, 3, 7, 11),
    *,
    dyadic_times: Sequence[int] = (1, 2, 3, 4),
) -> dict[str, Any]:
    """UT8b exact rational spectral-gap log-slope audit with explicit unprojected failing twin.

    For a nonnegative self-adjoint operator `H` with zero spectral projector `P_0` and
    `Delta = min(spec(H) \\ {0}) > 0`, the dyadic semigroup contraction norm on `I - P_0` is
    `N(t) = 2^(-t * Delta)`, whose exact pairwise ratio obeys `N(t1) / N(t2) == 2^(Delta * (t2 - t1))`.
    Without projecting out `P_0`, any zero eigenvalue pins `N_raw(t) == 1` (slope `0 != Delta`),
    demonstrating that UT8b reads a gap ONLY after `I - P_0` removes the zero kernel.
    """
    eigs = tuple(exact_int(v, "eigenvalue") for v in eigenvalues)
    if not eigs:
        raise PRCTInputError("eigenvalues must be non-empty")
    if any(v < 0 for v in eigs):
        raise PRCTInputError("UT8b requires nonnegative spectrum eigenvalues >= 0")
    times = tuple(positive_int(t, "dyadic_time") for t in dyadic_times)
    if len(set(times)) < 2:
        raise PRCTInputError("dyadic_times requires at least 2 distinct positive integer times")

    has_zero_mode = any(v == 0 for v in eigs)
    pos_eigs = [v for v in eigs if v > 0]
    if not pos_eigs:
        raise PRCTInputError("UT8b requires at least one strictly positive eigenvalue (I - P_0 != 0)")
    delta = min(pos_eigs)

    # Compute each mode before comparing the observed ratio to the predicted gap.
    projected_norms = {t: max(Fraction(1, 1 << (t * v)) for v in pos_eigs) for t in times}
    raw_norms = {t: max(Fraction(1, 1 << (t * v)) for v in eigs) for t in times}

    pairwise_exact = True
    for i in range(len(times)):
        for j in range(i + 1, len(times)):
            t1, t2 = times[i], times[j]
            dt = t2 - t1
            expected_ratio = Fraction(1 << (delta * dt), 1) if dt >= 0 else Fraction(1, 1 << (delta * (-dt)))
            if projected_norms[t1] / projected_norms[t2] != expected_ratio:
                pairwise_exact = False

    unprojected_hides_gap = has_zero_mode and all(v == 1 for v in raw_norms.values())

    return {
        "eigenvalues": eigs,
        "has_zero_mode": has_zero_mode,
        "spectral_gap_delta": delta,
        "dyadic_times": times,
        "projected_norms_exact": projected_norms,
        "pairwise_log2_slope_exact": pairwise_exact,
        "unprojected_twin_norms": raw_norms,
        "unprojected_twin_hides_gap": unprojected_hides_gap,
        "all_exact": pairwise_exact and (not has_zero_mode or unprojected_hides_gap),
    }


def audit_cylinder_tower_ut6(
    word: int = 257,
    *,
    max_rank: int = 6,
) -> dict[str, Any]:
    """UT6.4 unbounded projective cylinder tower `H_{2^r - 1}` (`r = 2..max_rank`) vs rank-free `H_inf`.

    Checks the finite windows through max_rank. The seven-bit window belongs to the family
    `n_r = 2^r - 1` (`3, 7, 15, 31, 63, ...`):
      1. Every rank `r >= 2` is complement-blind (`XOR_{j=1}^{2^r-1} j == 0`).
      2. For any signed integer `word`, `h_inf_window(dev(word), 2^r - 1)` stabilizes identically to
         `h_inf_rankfree(word)` once the entire support is present. Earlier agreement
         can be permanent or temporary. Each omitted shell contributes its own XOR.
      3. Word 257 loses bit 9 in seven positions. In contrast the four omitted
         positions 8,9,10,11 in 1920 have XOR zero. Both claims include the
         negative words given by bitwise complementation.
    """
    wv = exact_int(word, "word")
    mr = positive_int(max_rank, "max_rank")
    if mr < 3:
        raise PRCTInputError("max_rank must be >= 3")
    dev = deviation_word(wv)
    target_h = h_inf_rankfree(wv)
    dev_bits = dev.bit_length()

    levels: list[dict[str, Any]] = []
    stabilization_rank: Optional[int] = None
    all_comp_blind = True
    stabilization_monotone_exact = True

    for r in range(2, mr + 1):
        nbits = (1 << r) - 1
        h_win = h_inf_window(dev, nbits)
        all_ones_syn = h_inf_window((1 << nbits) - 1, nbits)
        comp_blind = all_ones_syn == 0
        if not comp_blind:
            all_comp_blind = False
        matches_inf = h_win == target_h
        if nbits >= dev_bits and not matches_inf:
            stabilization_monotone_exact = False
        if stabilization_rank is None and nbits >= dev_bits and matches_inf:
            stabilization_rank = r
        levels.append({
            "rank_r": r,
            "cylinder_bits": nbits,
            "window_h": h_win,
            "matches_h_inf": matches_inf,
            "complement_blind": comp_blind,
            "contains_full_deviation_support": nbits >= dev_bits,
        })

    win7 = next(lv for lv in levels if lv["rank_r"] == 3)
    # Beyond the support every shell is empty. Within it, permanent agreement
    # starts just after the last shell with nonzero XOR, even beyond max_rank.
    shell_changes: dict[int, int] = {}
    for pos in range(1, dev_bits + 1):
        if dev & (1 << (pos - 1)):
            r = max(2, pos.bit_length())
            shell_changes[r] = shell_changes.get(r, 0) ^ pos
    permanent = max((r for r, change in shell_changes.items() if change), default=2)
    covered = stabilization_rank is not None
    return {
        "word": wv,
        "deviation_word": dev,
        "deviation_bit_length": dev_bits,
        "h_inf_exact": target_h,
        "stabilization_rank_r": stabilization_rank,
        "first_permanent_agreement_rank": permanent,
        "nonempty_shell_changes": tuple(sorted(shell_changes.items())),
        "full_support_reached": covered,
        "window7_matches_h_inf": win7["matches_h_inf"],
        "exceeds_7bit_cylinder": dev_bits > 7,
        "all_ranks_complement_blind": all_comp_blind,
        "stabilization_exact": stabilization_monotone_exact if covered else None,
        "levels": tuple(levels),
        "all_exact": all_comp_blind and stabilization_monotone_exact and covered,
    }


def _all_planar_trees(op_name: str, leaves: Sequence[Any]) -> list[RawTree]:
    """Generate all Catalan `C_{n-1}` full nonsymmetric binary trees for an ordered leaf sequence."""
    n = len(leaves)
    if n == 1:
        return [RawLeaf(leaves[0])]
    out: list[RawTree] = []
    for split in range(1, n):
        left_trees = _all_planar_trees(op_name, leaves[:split])
        right_trees = _all_planar_trees(op_name, leaves[split:])
        for lt in left_trees:
            for rt in right_trees:
                out.append(RawNode(op_name, lt, rt))
    return out


def enumerate_reassociation_fan_ut3(
    op_name: str,
    leaves: Sequence[int],
    *,
    ops: Optional[Mapping[str, Callable[[Any, Any], Any]]] = None,
    obs_h: Callable[[Any], Any] = h_inf_rankfree,
    add_fn: Optional[Callable[[Any, Any], Any]] = None,
    sub_fn: Optional[Callable[[Any, Any], Any]] = None,
    zero: Any = 0,
) -> dict[str, Any]:
    """UT3 full Catalan `C_{n-1}` reassociation fan over an ordered leaf sequence (up to `n = 7`).

    Verifies `UT1` on every planar tree and `UT3` across every pair `(T_0, T_k)`, separating:
      - associative operations (`add`, `or`, `and`, `xor`): `1` raw endpoint yet distinct internal chords;
      - non-associative operations (`nand`, `sub`): multiple raw & observed endpoints matching exact UT3 shifts.
    """
    leaf_vals = [exact_int(v, "leaf") for v in leaves]
    n = len(leaf_vals)
    if n < 2 or n > 7:
        raise PRCTInputError("enumerate_reassociation_fan_ut3 requires 2 <= len(leaves) <= 7")
    op_table = dict(DEFAULT_BIT_OPS)
    op_table.setdefault("sub", lambda x, y: x - y)
    op_table.setdefault("mul", lambda x, y: x * y)
    if ops is not None:
        op_table.update(ops)
    op_key = str(op_name).strip().lower()
    if op_key not in op_table:
        raise PRCTInputError(f"unknown operation {op_name!r}; available: {sorted(op_table)}")

    add_f = add_fn if add_fn is not None else ((lambda a, b: a ^ b) if obs_h is h_inf_rankfree else (lambda a, b: a + b))
    sub_f = sub_fn if sub_fn is not None else ((lambda a, b: a ^ b) if obs_h is h_inf_rankfree else (lambda a, b: a - b))

    trees = _all_planar_trees(op_key, leaf_vals)
    records = [
        verify_root_telescoping(t, op_table, obs_h, add_fn=add_f, sub_fn=sub_f, zero=zero)
        for t in trees
    ]
    all_ut1 = all(r["ut1_exact"] for r in records)
    all_ut3 = all(
        compare_reassociation_chords(trees[0], t, op_table, obs_h, add_fn=add_f, sub_fn=sub_f, zero=zero)["ut3_exact"]
        for t in trees[1:]
    )
    raw_endpoints = tuple(dict.fromkeys(r["root_raw"] for r in records))
    obs_endpoints = tuple(dict.fromkeys(r["root_observed"] for r in records))
    distinct_chords = len({r["terminal_chord"] for r in records})

    return {
        "op": op_key,
        "leaves": tuple(leaf_vals),
        "catalan_tree_count": len(trees),
        "distinct_raw_endpoints": raw_endpoints,
        "distinct_observed_endpoints": obs_endpoints,
        "distinct_chord_traces": distinct_chords,
        "endpoint_invariant_across_fan": len(raw_endpoints) == 1,
        "route_diversity_preserved": distinct_chords > 1,
        "all_ut1_exact": all_ut1,
        "all_ut3_exact": all_ut3,
        "all_exact": all_ut1 and all_ut3,
    }


def check_early_collapse_trap(
    lens_spec: Union[str, Callable[[Any], Any]],
    op_spec: Union[str, Callable[[Any, Any], Any]],
    *,
    samples: Optional[Sequence[Any]] = None,
) -> dict[str, Any]:
    """Everyday UT2 early-collapse bug catcher for quantization, bucketing, modular, or bit-window lenses.

    Tests whether collapsing inputs through `lens_spec` BEFORE applying combiner `op_spec` yields the same
    operation as computing raw then applying `lens_spec` (`UT2`). Supported string lenses:
      - `"h_inf"`            : rank-free terminal bit chart `H_inf`
      - `"window:<N>"`       : N-bit terminal cylinder `h_inf_window(w, N)` (e.g. `"window:7"`)
      - `"mod:<M>"`          : remainder modulo `M` (`x % M`, e.g. `"mod:7"`)
      - `"quantize:<STEP>"`  : floor-quantization to exact rational step (`floor(x / step) * step`)
      - `"sign"`             : sign bucket `(-1, 0, +1)`
    Supported string combiners: `"xor"`, `"add"`, `"sub"`, `"mul"`, `"or"`, `"and"`, `"nand"`, `"max"`, `"min"`.
    """
    if callable(lens_spec):
        lens_name = getattr(lens_spec, "__name__", "custom_lens")
        lens_fn = lens_spec
        default_samples: list[Any] = list(range(-8, 9))
    else:
        lens_name = str(lens_spec).strip().lower()
        if lens_name == "h_inf":
            lens_fn = h_inf_rankfree
            default_samples = list(range(0, 16))
        elif lens_name.startswith("window:"):
            nb = positive_int(int(lens_name.split(":", 1)[1]), "window_bits")
            lens_fn = lambda x, _nb=nb: h_inf_window(x, _nb)
            default_samples = list(range(0, min(32, 1 << nb)))
        elif lens_name.startswith("mod:"):
            mv = positive_int(int(lens_name.split(":", 1)[1]), "modulus")
            lens_fn = lambda x, _m=mv: x % _m
            default_samples = list(range(0, min(32, 2 * mv + 2)))
        elif lens_name.startswith("quantize:"):
            step = Fraction(lens_name.split(":", 1)[1])
            if step <= 0:
                raise PRCTInputError("quantize step must be > 0")
            lens_fn = lambda x, _s=step: (Fraction(x) // _s) * _s
            default_samples = [Fraction(k, 4) * step for k in range(-4, 9)]
        elif lens_name == "sign":
            lens_fn = lambda x: (1 if x > 0 else (-1 if x < 0 else 0))
            default_samples = list(range(-4, 5))
        else:
            raise PRCTInputError(
                f"unsupported lens_spec {lens_spec!r}; use h_inf, window:N, mod:M, quantize:STEP, sign, or callable"
            )

    op_registry: dict[str, Callable[[Any, Any], Any]] = {
        "xor": lambda x, y: x ^ y,
        "add": lambda x, y: x + y,
        "sub": lambda x, y: x - y,
        "mul": lambda x, y: x * y,
        "or": lambda x, y: x | y,
        "and": lambda x, y: x & y,
        "nand": lambda x, y: ~(x & y),
        "max": lambda x, y: x if x >= y else y,
        "min": lambda x, y: x if x <= y else y,
    }
    if callable(op_spec):
        op_name = getattr(op_spec, "__name__", "custom_op")
        op_fn = op_spec
    else:
        op_name = str(op_spec).strip().lower()
        if op_name not in op_registry:
            raise PRCTInputError(f"unsupported op_spec {op_spec!r}; choose from {sorted(op_registry)} or pass callable")
        op_fn = op_registry[op_name]

    use_samples = list(samples) if samples is not None else default_samples
    res = check_delayed_observation_congruence(lens_fn, op_fn, use_samples)
    if (isinstance(lens_spec, str) and lens_name.startswith("mod:")
            and isinstance(op_spec, str) and op_name in ("add", "sub", "mul")
            and all(type(x) is int for x in use_samples)):
        # Replacing either integer by itself plus a multiple of m changes
        # each of these three operations by a multiple of m, at every depth.
        res.update(observation_recursion_admissible=True, recursion_scope="integers",
                   verdict="CONGRUENCE_ADMISSIBLE")
    return {
        "lens": lens_name,
        "op": op_name,
        **res,
    }


# =============================================================================
# PART B: IMPLICATORY CARTOGRAPHIC IMPROVEMENTS (Q160, ASYMMETRIC WINDOWS, C09)
# =============================================================================


def subdivision_contrasts(width: int) -> Iterable[tuple[int, dict[int, int]]]:
    """Integral basis invisible under reduction to every proper divisor.

    A signed change of counts is given as {position: change}. At its
    distinguished position the coefficient is one and all other basis
    elements vanish. This is a coordinate choice for reconstruction.
    Nonnegativity, balance and incidences beyond counts require separate tests.
    """
    n = positive_int(width, "width")
    remaining, p = n, 2
    factors = []
    while p*p <= remaining:
        q = 1
        while remaining % p == 0:
            q *= p
            remaining //= p
        if q > 1:
            factors.append((p, q))
        p += 1
    if remaining > 1:
        factors.append((remaining, remaining))
    # Moving by n/p changes only the highest base-p digit modulo q = p**e.
    axes = [(p, q//p, (n//p)*pow(n//q, -1, p)) for p, q in factors]
    for x in range(n):
        moves = [(x//unit % p)*stride for p, unit, stride in axes]
        if 0 in moves:
            continue
        change = {x: 1}
        for move in moves:
            change.update({(i-move) % n: -sign for i, sign in change.items()})
        yield x, change


def compatible_offsets(
    observations: Iterable[tuple[int, Iterable[int]]],
) -> tuple[int, tuple[int, ...]]:
    """All cyclic offsets satisfying simultaneous restrictions at arbitrary widths.

    Each width supplies its complete allowed set. Empty evidence leaves all
    integers available. An empty allowed set excludes all of them. The returned
    period is the common refinement, which need not be the least period.
    """
    period, allowed = 1, {0}
    for width, choices in observations:
        d = positive_int(width, "width")
        local = {exact_int(c, "offset") % d for c in choices}
        g = gcd(period, d)
        step = d // g
        inv = pow(period // g, -1, step) if step > 1 else 0
        allowed = {
            a + period * (((b - a) // g * inv) % step)
            for a in allowed for b in local if (b - a) % g == 0
        }
        period *= step
    return period, tuple(sorted(allowed))


def audit_joint_correspondence(
    cells: Sequence[Any],
    witnesses: Iterable[tuple[Any, Any, Optional[bool]]],
    *,
    exhaustive: bool,
) -> tuple[dict[str, Any], ...]:
    """Transfer a condition along explicitly admitted joint occurrences.

    Each row gives a target cell, the whole joint witness and the truth of the
    condition there (None for an unavailable reading). Multiple rows can have
    identical contents. Include the alignment itself when it varies. No join
    of marginal tables supplies this relation. Exhaustiveness is a premise
    supplied by the caller, never inferred from success on available rows.

    On a complete relation, existence of a witness for the negation is the
    negation of existence for the condition exactly at nonempty uniform cells.
    A mixed cell has both witnesses. An unsupported cell has neither.
    """
    if type(exhaustive) is not bool:
        raise PRCTInputError("declare whether the joint domain is exhaustive")
    buckets: dict[Any, Any] = {}
    for cell in cells:
        key = typed_reading_key(cell)
        if key in buckets:
            raise PRCTInputError("duplicate target cell")
        buckets[key] = (cell, [], [], [])
    for cell, joint, value in witnesses:
        key = typed_reading_key(cell)
        if key not in buckets:
            raise PRCTInputError("witness outside the declared target")
        if value is not None and type(value) is not bool:
            raise PRCTInputError("a condition requires True, False or None")
        buckets[key][1 if value is True else 2 if value is False else 3].append(joint)
    result = []
    for cell, yes, no, unknown in buckets.values():
        if yes and no:
            state = "mixed"
        elif unknown or not exhaustive:
            state = "unresolved"
        elif not (yes or no):
            state = "unsupported"
        else:
            state = "forced" if yes else "excluded"
        result.append({"cell": cell, "status": state, "exhaustive": exhaustive,
                       "for": tuple(yes), "against": tuple(no), "unknown": tuple(unknown)})
    return tuple(result)


def audit_typed_interpretation_atlas(
    vertices: Sequence[str],
    edges: Sequence[Mapping[str, Any]],
    samples_by_vertex: Mapping[str, Sequence[Any]],
) -> dict[str, Any]:
    """Q160 Typed Interpretation Atlas: parallel-route path independence & uncollapsed discrepancy vector.

    Each edge dict declares:
      `{"id": str, "u": str, "v": str, "map": Callable[[Any], Any], "retained": [...], "forgotten": [...]}`
    Checks:
      1. Counts connected components and the cycle rank `|E| - |V| + c` of the underlying graph.
      2. For distinct endpoints, compares every unordered pair of simple directed routes
         on the same source samples, retaining both edge labels and positions in the edge list.
      3. Preserves the complete typed discrepancy record (off-diagonal pairs, forgotten structure,
         enlarged kernel fibers `Eq(q) <= Eq(f)`) instead of collapsing to a single pass/fail bit.
    """
    v_set = set(vertices)
    if not v_set or len(v_set) != len(vertices):
        raise PRCTInputError("vertices must be non-empty and distinct")

    adj_undir: dict[str, list[tuple[str, int, int]]] = defaultdict(list)
    for idx, e in enumerate(edges):
        u, v = str(e["u"]), str(e["v"])
        if u not in v_set or v not in v_set:
            raise PRCTInputError(f"edge {idx} references unknown vertex ({u!r}, {v!r})")
        adj_undir[u].append((v, idx, 1))
        adj_undir[v].append((u, idx, -1))

    # Forward adjacency, used to enumerate simple directed routes
    fwd_adj: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for idx, e in enumerate(edges):
        fwd_adj[str(e["u"])].append((str(e["v"]), idx))

    # Compute all simple directed paths between every pair (u, v) for exact parallel-route comparison
    # plus spanning forest on the undirected underlying graph for fundamental cycle count |E| - |V| + c.
    visited_u: set[str] = set()
    components = 0
    for v0 in vertices:
        if v0 in visited_u:
            continue
        components += 1
        q = deque([v0])
        visited_u.add(v0)
        while q:
            cur = q.popleft()
            for nxt, eidx, _ in adj_undir[cur]:
                if nxt not in visited_u:
                    visited_u.add(nxt)
                    q.append(nxt)

    cycle_rank = len(edges) - len(vertices) + components

    # Keep each observation with its root sample position and actual route.
    # An edge audit, a longer route and a factorization can all use the same
    # prefix. Parallel edges with the same label remain separate.
    readings = {u: {(): list(samples_by_vertex.get(u, ()))} for u in vertices}

    def route_values(root: str, path: tuple[int, ...]) -> list[Any]:
        cache = readings[root]
        missing = []
        prefix = path
        while prefix not in cache:
            missing.append(prefix)
            prefix = prefix[:-1]
        for extension in reversed(missing):
            observe = edges[extension[-1]]["map"]
            cache[extension] = [observe(x) for x in cache[extension[:-1]]]
        return cache[path]

    def _find_directed_paths(start: str, goal: str, max_len: int) -> list[tuple[int, ...]]:
        res: list[tuple[int, ...]] = []
        stack: list[tuple[str, tuple[int, ...], frozenset[str]]] = [(start, (), frozenset([start]))]
        while stack:
            node, p_edges, seen = stack.pop()
            if node == goal and p_edges:
                res.append(p_edges)
                continue
            if len(p_edges) >= max_len:
                continue
            for nxt, eidx in fwd_adj[node]:
                if nxt not in seen:
                    stack.append((nxt, p_edges + (eidx,), seen | {nxt}))
        return res

    discrepancies: list[dict[str, Any]] = []
    parallel_pairs_checked = 0
    all_parallel_agree = True

    untested = []
    untested_pair_count = 0
    for u in vertices:
        u_samples = readings[u][()]
        for v in vertices:
            if u == v:
                continue
            paths = _find_directed_paths(u, v, max_len=len(vertices))
            if len(paths) < 2:
                continue
            if not u_samples:
                untested.append((u, v))
                untested_pair_count += len(paths) * (len(paths) - 1) // 2
                continue
            outputs = {path: route_values(u, path) for path in paths}
            for p0, pk in combinations(paths, 2):
                parallel_pairs_checked += 1
                off_diag = []
                for x, y0, yk in zip(u_samples, outputs[p0], outputs[pk]):
                    if typed_reading_key(y0) != typed_reading_key(yk):
                        off_diag.append({"input": x, "path_P_val": y0, "path_Q_val": yk})
                if off_diag:
                    all_parallel_agree = False
                    forgotten_p = [f for eidx in p0 for f in edges[eidx].get("forgotten", ())]
                    forgotten_q = [f for eidx in pk for f in edges[eidx].get("forgotten", ())]
                    discrepancies.append({
                        "kind": "off_diagonal_parallel_route_pair",
                        "source": u,
                        "target": v,
                        "path_P_indices": p0,
                        "path_Q_indices": pk,
                        "path_P": tuple(edges[i].get("id", f"e{i}") for i in p0),
                        "path_Q": tuple(edges[i].get("id", f"e{i}") for i in pk),
                        "off_diagonal_pairs": tuple(off_diag),
                        "forgotten_on_P": tuple(forgotten_p),
                        "forgotten_on_Q": tuple(forgotten_q),
                    })

    # Also check Q160.4 information order (enlarged kernel fibers per edge)
    edge_kernel_audits = []
    for idx, e in enumerate(edges):
        u = str(e["u"])
        u_samples = readings[u][()]
        if not u_samples:
            continue
        fibers: dict[Any, list[Any]] = defaultdict(list)
        for x, y in zip(u_samples, route_values(u, (idx,))):
            fibers[typed_reading_key(y)].append(x)
        collapsed = [tuple(f) for f in fibers.values()
                     if len({typed_reading_key(x) for x in f}) > 1]
        edge_kernel_audits.append({
            "edge": e.get("id", f"e{idx}"),
            "edge_index": idx,
            "u": u,
            "v": str(e["v"]),
            "injective_on_samples": len(collapsed) == 0,
            "collapsed_fibers": tuple(collapsed),
            "retained": tuple(e.get("retained", ())),
            "forgotten": tuple(e.get("forgotten", ())),
        })

    def factor_collision(inputs, source, target):
        seen = {}
        for x, u, v in zip(inputs, source, target):
            key = typed_reading_key(u)
            value = typed_reading_key(v)
            if key in seen and value != seen[key][0]:
                return {"x": seen[key][1], "x_prime": x, "shared_source_chart": u,
                        "target_x": seen[key][2], "target_x_prime": v}
            seen.setdefault(key, (value, x, v))
        return None

    # Compare kernels for every simple route to each of the two charts.
    pairwise_factorization: list[dict[str, Any]] = []
    for r_str in vertices:
        r_list = readings[r_str][()]
        if not r_list:
            continue
        chart_vals = {r_str: [((), r_list)]}
        for dst in vertices:
            if dst == r_str:
                continue
            d_paths = _find_directed_paths(r_str, dst, max_len=len(vertices))
            if d_paths:
                chart_vals[dst] = [
                    (path, route_values(r_str, path))
                    for path in d_paths
                ]
        r_charts = list(chart_vals.keys())
        for cu in r_charts:
            for cv in r_charts:
                if cu == cv:
                    continue
                comparisons = []
                for from_path, source in chart_vals[cu]:
                    for to_path, target in chart_vals[cv]:
                        collision = factor_collision(r_list, source, target)
                        comparisons.append({"from_path_indices": from_path, "to_path_indices": to_path,
                                            "from_path": tuple(edges[i].get("id", f"e{i}") for i in from_path),
                                            "to_path": tuple(edges[i].get("id", f"e{i}") for i in to_path),
                                            "collision_witness": collision})
                witness = next((r["collision_witness"] for r in comparisons
                                if r["collision_witness"] is not None), None)
                pairwise_factorization.append({
                    "root": r_str,
                    "from_chart": cu,
                    "to_chart": cv,
                    "factors_exactly": witness is None,
                    "collision_witness": witness,
                    "route_comparisons": tuple(comparisons),
                })

    if all_parallel_agree and (not parallel_pairs_checked or untested):
        raise PRCTInputError(f"parallel-route agreement untested: {parallel_pairs_checked} comparisons, missing {untested}")
    return {
        "vertex_count": len(vertices),
        "edge_count": len(edges),
        "components": components,
        "fundamental_cycle_rank": cycle_rank,
        "parallel_route_pairs_checked": parallel_pairs_checked,
        "parallel_route_pairs_untested": untested_pair_count,
        "untested_parallel_routes": tuple(untested),
        "path_independent": all_parallel_agree,
        "discrepancy_vector": tuple(discrepancies),
        "edge_kernel_audits": tuple(edge_kernel_audits),
        "pairwise_factorization": tuple(pairwise_factorization),
    }


def _ceil_div(num: int, den: int) -> int:
    return -((-num) // den)


def _int_det_exact(mat: Sequence[Sequence[int]]) -> int:
    """Exact integer determinant via Fraction Gaussian elimination (zero floats)."""
    n = len(mat)
    a = [[Fraction(x) for x in row] for row in mat]
    det = Fraction(1)
    for i in range(n):
        piv = next((r for r in range(i, n) if a[r][i] != 0), None)
        if piv is None:
            return 0
        if piv != i:
            a[i], a[piv] = a[piv], a[i]
            det = -det
        pv = a[i][i]
        det *= pv
        for r in range(i + 1, n):
            fac = a[r][i] / pv
            for c in range(i, n):
                a[r][c] -= fac * a[i][c]
    return int(det)


def audit_asymmetric_window_resolution(
    m: int = 7,
    b: int = 10,
    *,
    origin: int = 0,
    max_extent: int = 8,
    unequal_window: tuple[int, int] = (0, 6),
    displacement_d: int = 2,
) -> dict[str, Any]:
    """Unbounded nonsymmetric resolution return: asymmetric left/right fibers, boundary flux, determinant & covariant H transport.

    Verifies without assuming a modular domain:
      1. Ceiling placement reader `c_{m,b}(a) = ceil(m(a+1)/b) - ceil(ma/b)` emits period stabilizer `b_0 = b / gcd(m,b)`
         while retaining the infinite integer winding fiber `r + b_0 Z`.
      2. Independent left/right resolution extents `(ell_-, ell_+)` disambiguate asymmetrically
         (at `(7, 10)` around phase `0`: forward resolves in `3` contacts; backward needs `8`).
      3. Unequal-window boundary flux identities:
         `C11(I,d) - C00(I,d) == M(I) + M(I+d) - |I|` and `C10(I,d) - C01(I,d) == M(I) - M(I+d)`.
      4. General determinant law: `|det X_{m,b}| == m`, `|det Y_{m,b}| == b - m` when `gcd(m,b) == 1`,
         and `det == 0` under uniform scaling `(2m, 2b)` (larger array, zero added resolution).
      5. For `(m, b) == (7, 10)`: covariant `[7,4,3]` crossing-window transport across arbitrary integer
         window origins `t = 7k + u` (`weight=3, transported_syn=1, completed_syn=0`), with a failing twin
         showing frozen H disagrees on shifted origins.
    """
    mv = positive_int(m, "m")
    bv = positive_int(b, "b")
    if mv >= bv:
        raise PRCTInputError("requires 0 < m < b")
    g = gcd(mv, bv)
    b0 = bv // g

    def c_mb(a: int) -> int:
        return _ceil_div(mv * (a + 1), bv) - _ceil_div(mv * a, bv)

    # 1. Emitted least positive stabilizer b0
    period_ok = all(c_mb(a + b0) == c_mb(a) for a in range(-b0, 2 * b0))
    least_period_ok = all(
        any(c_mb(a + p) != c_mb(a) for a in range(b0))
        for p in range(1, b0)
    )

    # 2. Independent forward (0, ell_+) vs backward (ell_-, 0) compatible phase representatives
    def _compat_phases(ell_minus: int, ell_plus: int) -> tuple[int, ...]:
        obs_slice = tuple(c_mb(origin + off) for off in range(-ell_minus, ell_plus + 1))
        return tuple(
            r for r in range(b0)
            if tuple(c_mb(r + off) for off in range(-ell_minus, ell_plus + 1)) == obs_slice
        )

    fwd_curve = {ell: _compat_phases(0, ell) for ell in range(max_extent + 1)}
    bwd_curve = {ell: _compat_phases(ell, 0) for ell in range(max_extent + 1)}
    fwd_resolve_contacts = next((ell + 1 for ell, rs in fwd_curve.items() if len(rs) == 1), None)
    bwd_resolve_contacts = next((ell + 1 for ell, rs in bwd_curve.items() if len(rs) == 1), None)

    # 3. Unequal-window residual overflow & oriented boundary flux
    w_lo, w_hi = exact_int(unequal_window[0], "w_lo"), exact_int(unequal_window[1], "w_hi")
    if w_hi < w_lo:
        raise PRCTInputError("unequal_window must satisfy lo <= hi")
    idx_list = list(range(w_lo, w_hi + 1))
    d_v = exact_int(displacement_d, "displacement_d")
    c11 = sum(1 for a in idx_list if c_mb(a) == 1 and c_mb(a + d_v) == 1)
    c00 = sum(1 for a in idx_list if c_mb(a) == 0 and c_mb(a + d_v) == 0)
    c10 = sum(1 for a in idx_list if c_mb(a) == 1 and c_mb(a + d_v) == 0)
    c01 = sum(1 for a in idx_list if c_mb(a) == 0 and c_mb(a + d_v) == 1)
    m_i = sum(c_mb(a) for a in idx_list)
    m_id = sum(c_mb(a + d_v) for a in idx_list)
    sym_flux_ok = (c11 - c00) == (m_i + m_id - len(idx_list))
    orient_flux_ok = (c10 - c01) == (m_i - m_id)

    # 4. Exact determinant law + uniform-scaling failing twin (2m, 2b) -> det == 0
    x_mat = [[c_mb(s + j) for j in range(bv)] for s in range(bv)]
    y_mat = [[1 - x_mat[s][j] for j in range(bv)] for s in range(bv)]
    det_x = _int_det_exact(x_mat)
    det_y = _int_det_exact(y_mat)
    det_law_ok = (abs(det_x) == mv and abs(det_y) == bv - mv) if g == 1 else (det_x == 0 and det_y == 0)

    def _c_scaled(a: int) -> int:
        return _ceil_div(2 * mv * (a + 1), 2 * bv) - _ceil_div(2 * mv * a, 2 * bv)

    x_scaled = [[_c_scaled(s + j) for j in range(2 * bv)] for s in range(2 * bv)]
    det_scaled_twin = _int_det_exact(x_scaled)

    # 5. Covariant [7,4,3] crossing-window transport for (7,10) across arbitrary integer origins t = 7k + u
    covariant_h_audit: Optional[dict[str, Any]] = None
    if mv == 7 and bv == 10:
        def _q(r: int) -> int:
            return (10 * r) // 7

        def _z(r: int) -> int:
            return _q(r + 1) - _q(r) - 1

        all_origins_ok = True
        frozen_h_disagrees_on_shifted = False
        for t in range(-14, 21):
            k_w, u0 = divmod(t, 7)
            bits = [_z(t + j) for j in range(7)]
            cols = [1 + ((t + j) % 7) for j in range(7)]
            wt = sum(bits)
            syn_trans = 0
            for bit_v, col_v in zip(bits, cols):
                if bit_v:
                    syn_trans ^= col_v
            col1_idx = cols.index(1)
            comp_bits = list(bits)
            comp_bits[col1_idx] ^= 1
            syn_comp = 0
            for bit_v, col_v in zip(comp_bits, cols):
                if bit_v:
                    syn_comp ^= col_v
            # Compare against frozen H (columns 1..7)
            syn_frozen = 0
            for j, bit_v in enumerate(bits):
                if bit_v:
                    syn_frozen ^= (j + 1)
            if u0 != 0 and syn_frozen != syn_trans:
                frozen_h_disagrees_on_shifted = True
            if not (
                wt == 3
                and syn_trans == 1
                and sum(comp_bits) == 4
                and syn_comp == 0
                and _q(t + 7) == _q(t) + 10
                and (7 * k_w + u0 == t)
            ):
                all_origins_ok = False
        covariant_h_audit = {
            "origins_tested": 35,
            "covariant_743_transport_exact": all_origins_ok,
            "frozen_h_failing_twin_disagrees": frozen_h_disagrees_on_shifted,
        }

    # 6. Full-period asymmetry profile across ALL phases r in 0..b0-1 (not just origin=0)
    def _resolve_phase_contacts(phase_r: int, forward: bool) -> Optional[int]:
        for ell in range(b0):
            lo_o, hi_o = (0, ell) if forward else (-ell, 0)
            target_s = tuple(c_mb(phase_r + off) for off in range(lo_o, hi_o + 1))
            hits = [
                cand for cand in range(b0)
                if tuple(c_mb(cand + off) for off in range(lo_o, hi_o + 1)) == target_s
            ]
            if len(hits) == 1:
                return ell + 1
        return None

    phase_profile = tuple(
        {
            "phase": r,
            "fwd_contacts": _resolve_phase_contacts(r, True),
            "bwd_contacts": _resolve_phase_contacts(r, False),
        }
        for r in range(b0)
    )
    asym_phase_count = sum(
        1 for entry in phase_profile
        if entry["fwd_contacts"] != entry["bwd_contacts"]
    )

    all_exact = (
        period_ok
        and least_period_ok
        and sym_flux_ok
        and orient_flux_ok
        and det_law_ok
        and det_scaled_twin == 0
        and (covariant_h_audit is None or (covariant_h_audit["covariant_743_transport_exact"] and covariant_h_audit["frozen_h_failing_twin_disagrees"]))
    )
    return {
        "m": mv,
        "b": bv,
        "gcd_m_b": g,
        "emitted_stabilizer_period": b0,
        "retained_winding_fiber": f"r + {b0}Z",
        "stabilizer_exact": period_ok and least_period_ok,
        "forward_contacts_to_resolve_phase": fwd_resolve_contacts,
        "backward_contacts_to_resolve_phase": bwd_resolve_contacts,
        "asymmetric_direction_disambiguation": fwd_resolve_contacts != bwd_resolve_contacts,
        "phase_asymmetry_profile": {
            "asymmetric_phase_count": asym_phase_count,
            "total_phases": b0,
            "phases": phase_profile,
        },
        "unequal_window_flux": {
            "window": (w_lo, w_hi),
            "displacement_d": d_v,
            "C11_minus_C00": c11 - c00,
            "M_I_plus_M_Id_minus_len": m_i + m_id - len(idx_list),
            "C10_minus_C01": c10 - c01,
            "oriented_boundary_flux_M_I_minus_M_Id": m_i - m_id,
            "both_flux_identities_exact": sym_flux_ok and orient_flux_ok,
        },
        "determinants": {
            "det_X": det_x,
            "det_Y": det_y,
            "abs_det_law_exact": det_law_ok,
            "scaled_2m_2b_det_twin": det_scaled_twin,
        },
        "covariant_743_window_transport": covariant_h_audit,
        "all_exact": all_exact,
    }


def audit_open_mway_interference_striping(
    binary_stripings: Sequence[Sequence[int]],
    target_values: Optional[Sequence[Any]] = None,
) -> dict[str, Any]:
    """Open m-way NULL/ARE interference striping overlay (C09 — zero triad cap, purely relative cross-coincidences).

    Given `m` binary stripings `B_0..B_{m-1}` over `n` occurrences (`0`/`1`), forms the purely relative
    cross-striping signature `(B_0 ^ B_1, B_0 ^ B_2, ..., B_0 ^ B_{m-1})` with ZERO absolute polarity labels.
    This determines the raw striping tuple `sigma(x)` up to global polarity flip `sigma <-> 1 ^ sigma`,
    and functionally determines `target_values` whenever attained `K` breaks complement symmetry (else
    exposes the exact complementary polarity-conflict pairs). Also computes the exact minimal sufficient
    striping subset (when `m <= 12`) and polarity-free decoder table size.
    """
    if not binary_stripings or not binary_stripings[0]:
        raise PRCTInputError("binary_stripings must be a non-empty list of equal-length binary rows/columns")
    m = len(binary_stripings)
    n = len(binary_stripings[0])
    strips: list[tuple[int, ...]] = []
    for s_idx, s in enumerate(binary_stripings):
        if len(s) != n:
            raise PRCTInputError(f"striping {s_idx} has length {len(s)}, expected {n}")
        vals = tuple(exact_int(v, "bit") for v in s)
        if any(v not in (0, 1) for v in vals):
            raise PRCTInputError("binary_stripings entries must be 0 or 1")
        strips.append(vals)

    if target_values is not None and len(target_values) != n:
        raise PRCTInputError("target_values length must match number of occurrences")

    prefix_pair_ties: list[int] = []
    for k in range(1, m + 1):
        buckets: dict[tuple[int, ...], int] = defaultdict(int)
        for i in range(n):
            sig = tuple(strips[j][i] for j in range(k))
            buckets[sig] += 1
        ties = sum(c * (c - 1) // 2 for c in buckets.values())
        prefix_pair_ties.append(ties)

    rel_buckets: dict[tuple[int, ...], list[int]] = defaultdict(list)
    abs_sigs = [tuple(strips[j][i] for j in range(m)) for i in range(n)]
    for i in range(n):
        rel_sig = tuple(strips[0][i] ^ strips[j][i] for j in range(1, m))
        rel_buckets[rel_sig].append(i)

    only_polarity_duals = True
    complementary_pairs: list[tuple[int, int]] = []
    for idxs in rel_buckets.values():
        distinct_abs = list(dict.fromkeys(abs_sigs[i] for i in idxs))
        if len(distinct_abs) > 2:
            only_polarity_duals = False
        elif len(distinct_abs) == 2:
            s0, s1 = distinct_abs
            if tuple(1 ^ b for b in s0) != s1:
                only_polarity_duals = False
            else:
                i0 = next(i for i in idxs if abs_sigs[i] == s0)
                i1 = next(i for i in idxs if abs_sigs[i] == s1)
                complementary_pairs.append((i0, i1))

    target_conflicts: list[tuple[int, int]] = []
    minimal_sufficient_subset: Optional[tuple[int, ...]] = None
    if target_values is not None:
        t_keys = [typed_reading_key(v) for v in target_values]
        for idxs in rel_buckets.values():
            for a_i in range(len(idxs)):
                for b_i in range(a_i + 1, len(idxs)):
                    ia, ib = idxs[a_i], idxs[b_i]
                    if t_keys[ia] != t_keys[ib]:
                        target_conflicts.append((ia, ib))
        if not target_conflicts and m <= 12:
            for sz in range(1, m + 1):
                found_sub: Optional[tuple[int, ...]] = None
                for sub in combinations(range(m), sz):
                    sub_buckets: dict[tuple[int, ...], set[Any]] = defaultdict(set)
                    ok_sub = True
                    for i in range(n):
                        r_sig = tuple(strips[sub[0]][i] ^ strips[j][i] for j in sub[1:])
                        sub_buckets[r_sig].add(t_keys[i])
                        if len(sub_buckets[r_sig]) > 1:
                            ok_sub = False
                            break
                    if ok_sub:
                        found_sub = sub
                        break
                if found_sub is not None:
                    minimal_sufficient_subset = found_sub
                    break

    return {
        "striping_count_m": m,
        "occurrence_count_n": n,
        "prefix_tie_pairs_by_m": tuple(prefix_pair_ties),
        "shrinks_past_triad": (m >= 4) and (prefix_pair_ties[-1] < prefix_pair_ties[2]),
        "relative_buckets_count": len(rel_buckets),
        "relative_fibers_strictly_polarity_duals": only_polarity_duals,
        "complementary_polarity_pairs": tuple(complementary_pairs),
        "target_relative_defect_count": len(target_conflicts) if target_values is not None else None,
        "target_determined_without_absolute_labels": (len(target_conflicts) == 0) if target_values is not None else None,
        "target_polarity_conflicts": tuple(target_conflicts) if target_values is not None else None,
        "minimal_sufficient_subset": minimal_sufficient_subset,
        "polarity_free_decoder_size": len(rel_buckets) if (target_values is not None and not target_conflicts) else None,
    }


def audit_unbounded_tessellation_and_cartography() -> dict[str, Any]:
    """Run the complete UT0-UT8b + Implicatory Cartography audit with explicit failing twins."""
    # UT1: mixed-operation planar tree telescoping over rank-free H_inf
    t_mix = RawNode(
        "add",
        RawNode("or", RawNode("and", RawLeaf(-11), RawLeaf(7)), RawLeaf(13)),
        RawNode("nand", RawLeaf(-5), RawNode("xor", RawLeaf(9), RawLeaf(-3))),
    )
    ut1 = verify_root_telescoping(
        t_mix, DEFAULT_BIT_OPS, h_inf_rankfree, add_fn=lambda a, b: a ^ b, sub_fn=lambda a, b: a ^ b, zero=0
    )

    # UT2: XOR is a congruence on H_inf; ADD & floor-quantization are NOT (explicit counterexamples)
    ut2_xor = check_delayed_observation_congruence(h_inf_rankfree, DEFAULT_BIT_OPS["xor"], range(-8, 9))
    ut2_add = check_delayed_observation_congruence(h_inf_rankfree, DEFAULT_BIT_OPS["add"], range(0, 9))
    ut2_quant = check_early_collapse_trap("quantize:1", "add")

    # UT3: associative ADD has zero endpoint displacement yet distinct internal chords; non-associative NAND moves endpoint
    t_add_l = RawNode("add", RawNode("add", RawLeaf(3), RawLeaf(5)), RawLeaf(7))
    t_add_r = RawNode("add", RawLeaf(3), RawNode("add", RawLeaf(5), RawLeaf(7)))
    ut3_assoc = compare_reassociation_chords(
        t_add_l, t_add_r, DEFAULT_BIT_OPS, h_inf_rankfree, add_fn=lambda a, b: a ^ b, sub_fn=lambda a, b: a ^ b, zero=0
    )
    t_nand_l = RawNode("nand", RawNode("nand", RawLeaf(1), RawLeaf(2)), RawLeaf(3))
    t_nand_r = RawNode("nand", RawLeaf(1), RawNode("nand", RawLeaf(2), RawLeaf(3)))
    ut3_nonassoc = compare_reassociation_chords(
        t_nand_l, t_nand_r, DEFAULT_BIT_OPS, h_inf_rankfree, add_fn=lambda a, b: a ^ b, sub_fn=lambda a, b: a ^ b, zero=0
    )
    ut3_fan_add = enumerate_reassociation_fan_ut3("add", [3, 5, 7, 11])
    ut3_fan_nand = enumerate_reassociation_fan_ut3("nand", [1, 2, 3, 5])

    # UT4: step-varying self-feedback (25 steps, varying ops + feedback, no selected epoch)
    op_names = ("xor", "or", "and", "nand", "add")
    steps = [
        (op_names[(3 * j + 1) % 5], DEFAULT_BIT_OPS[op_names[(3 * j + 1) % 5]], (lambda s, jj=j: ((s ^ (jj * 13)) & 31) - 16))
        for j in range(25)
    ]
    ut4 = trace_unbounded_self_feedback(
        -11, steps, h_inf_rankfree, add_fn=lambda a, b: a ^ b, sub_fn=lambda a, b: a ^ b
    )

    # UT5: terminal chord ratios on completed trace
    ut5 = terminal_chord_ratios(
        ut4["chord_trace"],
        {"nonzero_defect": lambda ch: ch.defect != 0, "add_op": lambda ch: ch.op == "add"},
    )

    # UT6 - UT7: full rank-free bit chart, [7,4,3] terminal cylinder & unbounded cylinder stabilization tower
    ut67 = audit_rankfree_bit_chart_ut6_ut7()
    ut6_tower = audit_cylinder_tower_ut6(257, max_rank=6)

    # UT8a & UT8b: exact rational germ factorization & spectral-gap semigroup log-slope + unprojected twin
    ut8 = exact_germ_order_ut8([3, -2, 5, 1], 4)
    ut8b = audit_spectral_gap_ut8b((0, 3, 7, 11))

    # Q160: typed interpretation atlas (clean commuting diamond vs non-commuting failing twin)
    atlas_ok = audit_typed_interpretation_atlas(
        ["A", "B", "C", "D"],
        [
            {"id": "ab", "u": "A", "v": "B", "map": lambda x: x + 2, "retained": ["mod4"], "forgotten": []},
            {"id": "bd", "u": "B", "v": "D", "map": lambda x: x % 4, "retained": ["mod4"], "forgotten": ["quotient"]},
            {"id": "ac", "u": "A", "v": "C", "map": lambda x: x % 4, "retained": ["mod4"], "forgotten": ["quotient"]},
            {"id": "cd", "u": "C", "v": "D", "map": lambda x: (x + 2) % 4, "retained": ["mod4"], "forgotten": []},
        ],
        {"A": list(range(12))},
    )
    atlas_bad = audit_typed_interpretation_atlas(
        ["A", "B", "C", "D"],
        [
            {"id": "ab", "u": "A", "v": "B", "map": lambda x: x + 1, "retained": ["parity"], "forgotten": []},
            {"id": "bd", "u": "B", "v": "D", "map": lambda x: x % 4, "retained": ["mod4"], "forgotten": ["quotient"]},
            {"id": "ac", "u": "A", "v": "C", "map": lambda x: x % 2, "retained": ["parity"], "forgotten": ["bit1", "quotient"]},
            {"id": "cd", "u": "C", "v": "D", "map": lambda x: (x + 1) % 4, "retained": ["parity"], "forgotten": []},
        ],
        {"A": list(range(8))},
    )

    # Unbounded asymmetric resolution return (7, 10): 3 forward vs 8 backward + flux + det + covariant H
    asym = audit_asymmetric_window_resolution(7, 10)

    # Open m-way interference striping (m=4 shrinks past triad m=3, breaks polarity symmetry without labels)
    strip4 = [
        [0, 0, 0, 1, 1],
        [0, 0, 1, 0, 1],
        [0, 0, 1, 1, 0],
        [0, 1, 0, 0, 0],
    ]
    c09_clean = audit_open_mway_interference_striping(strip4, target_values=["t0", "t1", "t2", "t3", "t4"])
    strip4_twin = [row + [1] for row in strip4]
    c09_twin = audit_open_mway_interference_striping(strip4_twin, target_values=["t0", "t1", "t2", "t3", "t4", "t5"])

    # The two refinements share a three-section reading. The joint restrictions
    # on the six-section and nine-section readings still matter at width 18.
    relative = compatible_offsets(((6, (1, 4)), (9, (1, 4, 7))))
    joint = audit_joint_correspondence(
        (0, 1, 2), ((x % 3, x, x % 6 == 1) for x in relative[1]), exhaustive=True)
    all_exact = (
        ut1["ut1_exact"]
        and relative == (18, (1, 4, 7, 10, 13, 16))
        and joint[1]["for"] == (1, 7, 13) and joint[1]["against"] == (4, 10, 16)
        and tuple(row["status"] for row in joint) == ("unsupported", "mixed", "unsupported")
        and ut2_xor["congruence_holds_on_samples"]
        and not ut2_add["congruence_holds_on_samples"]
        and not ut2_quant["congruence_holds_on_samples"]
        and ut3_assoc["ut3_exact"]
        and ut3_assoc["route_retained_despite_endpoint_invariance"]
        and ut3_nonassoc["ut3_exact"]
        and not ut3_nonassoc["endpoint_invariant"]
        and ut3_fan_add["all_exact"]
        and ut3_fan_add["catalan_tree_count"] == 5
        and ut3_fan_add["endpoint_invariant_across_fan"]
        and ut3_fan_add["route_diversity_preserved"]
        and ut3_fan_nand["all_exact"]
        and not ut3_fan_nand["endpoint_invariant_across_fan"]
        and ut4["ut4_exact_every_step"]
        and ut5["internal_count"] == 25
        and ut67["all_exact"]
        and ut6_tower["all_exact"]
        and ut6_tower["exceeds_7bit_cylinder"]
        and not ut6_tower["window7_matches_h_inf"]
        and ut6_tower["stabilization_rank_r"] == 4
        and ut8["germ_factorization_exact"]
        and ut8b["all_exact"]
        and ut8b["unprojected_twin_hides_gap"]
        and atlas_ok["path_independent"]
        and not atlas_bad["path_independent"]
        and len(atlas_bad["discrepancy_vector"]) == 1
        and asym["all_exact"]
        and asym["forward_contacts_to_resolve_phase"] == 3
        and asym["backward_contacts_to_resolve_phase"] == 8
        and asym["phase_asymmetry_profile"]["asymmetric_phase_count"] > 0
        and c09_clean["shrinks_past_triad"]
        and c09_clean["target_determined_without_absolute_labels"] is True
        and c09_clean["minimal_sufficient_subset"] == (0, 1, 2, 3)
        and c09_twin["target_determined_without_absolute_labels"] is False
        and c09_twin["target_relative_defect_count"] == 1
    )
    return {
        "ut1_root_telescoping": {k: v for k, v in ut1.items() if k != "terminal_chord"},
        "ut2_congruence_gate": {
            "xor_admissible": ut2_xor,
            "add_rejected_twin": ut2_add,
            "quantize_add_trap": ut2_quant,
        },
        "ut3_reassociation": {
            "assoc_add_retains_route": ut3_assoc["route_retained_despite_endpoint_invariance"],
            "nonassoc_nand_moves_endpoint": not ut3_nonassoc["endpoint_invariant"],
            "catalan_fan_add": ut3_fan_add,
            "catalan_fan_nand": ut3_fan_nand,
            "both_exact": ut3_assoc["ut3_exact"] and ut3_nonassoc["ut3_exact"],
        },
        "ut4_self_feedback": {k: v for k, v in ut4.items() if k != "chord_trace"},
        "ut5_terminal_ratios": ut5,
        "ut6_ut7_rankfree_chart": ut67,
        "ut6_cylinder_tower": ut6_tower,
        "joint_offsets": joint,
        "ut8_germ_order": ut8,
        "ut8b_spectral_gap": ut8b,
        "q160_typed_atlas": {"commuting_diamond": atlas_ok, "noncommuting_twin": atlas_bad},
        "asymmetric_window_resolution": asym,
        "c09_open_mway_striping": {"asymmetric_determined": c09_clean, "polarity_conflict_twin": c09_twin},
        "all_exact": all_exact,
    }


# =============================================================================
# PART C: ANTI-HALL-OF-MIRRORS ENGINE (CONSENSUS MIRAGE, REFLEXIVE ECHO, VACUITY)
# =============================================================================


def detect_downstream_consensus_mirage(
    views: Mapping[str, Sequence[Any]],
    *,
    raw_ids: Optional[Sequence[Any]] = None,
    max_pairs_display: int = 16,
    filter_trivial_roles: bool = True,
) -> dict[str, Any]:
    """Detect hall-of-mirrors consensus where multiple views are downstream echoes of one shared kernel.

    Mathematical law (Safeguard #1 + Ordinal/Address separation):
      If `Eq(u) <= Eq(v)` (`v(x) == v(x')` whenever `u(x) == u(x')`), then `v` factors through `u`
      (`v = f o u`) and adds ZERO resolving power beyond `u` — unanimity between `u` and `v` is an
      echo-chamber mirage, never independent confirmation. Only a **transverse view** `w` with
      `Eq(u) </= Eq(w)` can split pairs merged by `u`.

      When `filter_trivial_roles=True` (default), `CONSTANT` views (`|im| <= 1`) and `ADDRESS` /
      ordinal row-ID views (`|im| == n` for `n > 1`, which trivially refine EVERY view because
      injective maps satisfy `a(x) == a(x') => x == x' => v(x) == v(x')`) are separated out first
      and reported explicitly, so echo detection audits strictly genuine classifying `READER` views.
    """
    if not isinstance(views, Mapping) or not views:
        raise PRCTInputError("views must be a non-empty mapping {view_name: sequence_of_values}")
    all_names = [str(k) for k in views.keys()]
    cols: dict[str, list[Any]] = {str(k): list(v) for k, v in views.items()}
    n = len(cols[all_names[0]])
    if n == 0:
        raise PRCTInputError("views sequences must be non-empty")
    for nm, seq in cols.items():
        if len(seq) != n:
            raise PRCTInputError(f"view {nm!r} has length {len(seq)}, expected {n}")

    ids = list(raw_ids) if raw_ids is not None else list(range(n))
    if len(ids) != n:
        raise PRCTInputError("raw_ids length must match view length")

    # O(n) typed equivalence partition keys per view + exact CONSTANT / ADDRESS / READER role classification
    keyed_all: dict[str, tuple[Any, ...]] = {
        nm: tuple(typed_reading_key(v) for v in cols[nm])
        for nm in all_names
    }
    view_roles: dict[str, str] = {}
    skipped_constant: list[str] = []
    skipped_address: list[str] = []
    reader_names: list[str] = []
    for nm in all_names:
        distinct_c = len(set(keyed_all[nm]))
        if distinct_c <= 1:
            view_roles[nm] = "CONSTANT"
            skipped_constant.append(nm)
        elif n > 1 and distinct_c == n:
            view_roles[nm] = "ADDRESS"
            skipped_address.append(nm)
        else:
            view_roles[nm] = "READER"
            reader_names.append(nm)

    names = reader_names if filter_trivial_roles else all_names
    keyed = {nm: keyed_all[nm] for nm in names}
    if not names:
        return {
            "occurrence_count": n,
            "apparent_view_count": 0,
            "effective_basis_count": 0,
            "redundant_mirror_count": 0,
            "minimal_independent_basis": (),
            "redundant_mirror_views": (),
            "mirage_detected": False,
            "identical_mirrors": (),
            "strict_downstream_mirrors": (),
            "joint_partition_buckets": 1,
            "total_shared_blind_pair_count": n * (n - 1) // 2,
            "sample_shared_blind_pairs": (),
            "view_roles": view_roles,
            "skipped_constant_views": tuple(skipped_constant),
            "skipped_address_views": tuple(skipped_address),
            "verdict": "NO_READER_VIEWS",
        }

    def _refines(u_nm: str, v_nm: str) -> bool:
        """Return True iff Eq(u) <= Eq(v), i.e., v factors functionally through u."""
        seen: dict[Any, Any] = {}
        ku_seq, kv_seq = keyed[u_nm], keyed[v_nm]
        for i in range(n):
            ku, kv = ku_seq[i], kv_seq[i]
            prev = seen.get(ku)
            if prev is None:
                seen[ku] = kv
            elif prev != kv:
                return False
        return True

    identical_mirrors: list[tuple[str, str]] = []
    strict_downstream: list[dict[str, str]] = []
    redundant_views: set[str] = set()

    for i, u in enumerate(names):
        for j, v in enumerate(names):
            if i == j:
                continue
            u_ref_v = _refines(u, v)
            v_ref_u = _refines(v, u)
            if u_ref_v and v_ref_u:
                if i < j:
                    identical_mirrors.append((u, v))
                    redundant_views.add(v)
            elif u_ref_v and not v_ref_u:
                strict_downstream.append({"upstream": u, "downstream_mirror": v})
                redundant_views.add(v)

    # Full joint partition across audited views
    joint_buckets: dict[tuple[Any, ...], list[int]] = defaultdict(list)
    for i in range(n):
        sig = tuple(keyed[nm][i] for nm in names)
        joint_buckets[sig].append(i)

    full_bucket_count = len(joint_buckets)
    total_blind_pairs = sum(len(b) * (len(b) - 1) // 2 for b in joint_buckets.values())
    sample_blind_pairs: list[tuple[Any, Any]] = []
    for b in joint_buckets.values():
        if len(b) < 2:
            continue
        for a_i in range(len(b)):
            for b_i in range(a_i + 1, len(b)):
                sample_blind_pairs.append((ids[b[a_i]], ids[b[b_i]]))
                if len(sample_blind_pairs) >= max_pairs_display:
                    break
            if len(sample_blind_pairs) >= max_pairs_display:
                break
        if len(sample_blind_pairs) >= max_pairs_display:
            break

    # Compute minimal independent basis achieving the exact same joint partition
    non_redundant = [nm for nm in names if nm not in redundant_views]
    minimal_basis: tuple[str, ...] = tuple(non_redundant)
    if len(non_redundant) <= 12:
        for sz in range(1, len(non_redundant) + 1):
            found: Optional[tuple[str, ...]] = None
            for sub in combinations(non_redundant, sz):
                sub_sigs = {tuple(keyed[nm][i] for nm in sub) for i in range(n)}
                if len(sub_sigs) == full_bucket_count:
                    found = sub
                    break
            if found is not None:
                minimal_basis = found
                break

    redundant_count = len(names) - len(minimal_basis)
    redundant_mirror_views = tuple(nm for nm in names if nm not in minimal_basis)
    return {
        "occurrence_count": n,
        "apparent_view_count": len(names),
        "effective_basis_count": len(minimal_basis),
        "redundant_mirror_count": redundant_count,
        "minimal_independent_basis": minimal_basis,
        "redundant_mirror_views": redundant_mirror_views,
        "mirage_detected": redundant_count > 0,
        "identical_mirrors": tuple(identical_mirrors),
        "strict_downstream_mirrors": tuple(strict_downstream),
        "joint_partition_buckets": full_bucket_count,
        "total_shared_blind_pair_count": total_blind_pairs,
        "sample_shared_blind_pairs": tuple(sample_blind_pairs),
        "view_roles": view_roles,
        "skipped_constant_views": tuple(skipped_constant),
        "skipped_address_views": tuple(skipped_address),
        "verdict": "DOWNSTREAM_CONSENSUS_MIRAGE" if redundant_count > 0 else "INDEPENDENT_VIEWS",
    }


def audit_reflexive_echo_drift(
    x0: Any,
    raw_step_fn: Callable[[Any], Any],
    obs_q: Callable[[Any], Any],
    lift_s: Callable[[Any], Any],
    *,
    steps: int = 8,
) -> dict[str, Any]:
    """Detect hall-of-mirrors self-feeding drift and echo-cycle trapping (`UT2` + `UT4`).

    Compares:
      - **Raw evolution** observed at each step: `x_{t+1} = F(x_t)`, readout `q(x_t)`
      - **Self-fed mirror evolution**: `m_{t+1} = F(s(q(m_t)))`, readout `q(m_t)`
        (feeding the system's own projected/summarized readout back in as its next state).

    Detects the exact first step `t*` where mirror readout detaches from raw reality, AND whether
    self-feeding traps the trajectory in a periodic echo cycle absent from the raw orbit.
    """
    n_steps = positive_int(steps, "steps")
    raw_cur = x0
    mir_cur = x0
    raw_obs_trace: list[Any] = [obs_q(raw_cur)]
    mir_obs_trace: list[Any] = [obs_q(mir_cur)]
    raw_state_seen: dict[Any, int] = {typed_reading_key(raw_cur): 0}
    mir_state_seen: dict[Any, int] = {typed_reading_key(mir_cur): 0}
    raw_cycle: Optional[tuple[int, int]] = None
    mir_cycle: Optional[tuple[int, int]] = None
    first_div: Optional[int] = None
    drift_records: list[dict[str, Any]] = []

    for t in range(1, n_steps + 1):
        raw_cur = raw_step_fn(raw_cur)
        mir_cur = raw_step_fn(lift_s(obs_q(mir_cur)))
        ro = obs_q(raw_cur)
        mo = obs_q(mir_cur)
        raw_obs_trace.append(ro)
        mir_obs_trace.append(mo)
        rk = typed_reading_key(raw_cur)
        mk = typed_reading_key(mir_cur)
        if raw_cycle is None and rk in raw_state_seen:
            raw_cycle = (raw_state_seen[rk], t - raw_state_seen[rk])
        else:
            raw_state_seen.setdefault(rk, t)
        if mir_cycle is None and mk in mir_state_seen:
            mir_cycle = (mir_state_seen[mk], t - mir_state_seen[mk])
        else:
            mir_state_seen.setdefault(mk, t)
        agrees = typed_reading_key(ro) == typed_reading_key(mo)
        if not agrees and first_div is None:
            first_div = t
        drift_records.append({
            "step": t,
            "raw_observed": ro,
            "mirror_observed": mo,
            "agrees": agrees,
        })

    drift_free = first_div is None
    trapped_in_false_cycle = (mir_cycle is not None) and (raw_cycle is None or mir_cycle != raw_cycle)
    return {
        "steps": n_steps,
        "mirror_drift_free": drift_free,
        "first_divergence_step": first_div,
        "raw_cycle": raw_cycle,
        "mirror_cycle": mir_cycle,
        "mirror_trapped_in_false_cycle": trapped_in_false_cycle,
        "raw_observed_trace": tuple(raw_obs_trace),
        "mirror_observed_trace": tuple(mir_obs_trace),
        "step_drift_records": tuple(drift_records),
        "verdict": "MIRROR_EXACT_ZERO_DRIFT" if drift_free else "REFLEXIVE_ECHO_DRIFT_DETECTED",
    }


def audit_falsifier_non_vacuity(
    check_fn: Callable[[Any], bool],
    clean_input: Any,
    adversarial_twins: Mapping[str, Any],
) -> dict[str, Any]:
    """Anti-mirror non-vacuity gate: reject self-confirming checks that rubber-stamp broken twins.

    A check passes ONLY if it returns `True` on `clean_input` AND `False` on EVERY broken twin
    in `adversarial_twins`. Any check that passes a broken twin is flagged `HALL_OF_MIRRORS_VACUOUS`.
    """
    if not isinstance(adversarial_twins, Mapping) or not adversarial_twins:
        raise PRCTInputError("adversarial_twins must be a non-empty mapping {twin_name: broken_input}")
    clean_result = check_fn(clean_input)
    clean_ok = clean_result is True
    separated: list[str] = []
    rubber_stamped: list[str] = []
    unanswered: list[str] = []
    for name, twin_val in adversarial_twins.items():
        if not isinstance(name, str):
            raise PRCTInputError("use distinct string names for the controls")
        answer = check_fn(twin_val)
        if answer is True:
            rubber_stamped.append(name)
        elif answer is False:
            separated.append(name)
        else:
            unanswered.append(name)
    total_twins = len(adversarial_twins)
    if type(clean_result) is not bool or unanswered:
        verdict = "INCOMPLETE_EVIDENCE"
    elif not clean_ok:
        verdict = "CLEAN_REJECTED"
    elif rubber_stamped:
        verdict = "HALL_OF_MIRRORS_VACUOUS"
    else:
        verdict = "SEPARATING"
    return {
        "verdict": verdict,
        "clean_passed": clean_ok,
        "clean_decided": type(clean_result) is bool,
        "unanswered_twins": tuple(unanswered),
        "separated_twins": tuple(separated),
        "rubber_stamped_twins": tuple(rubber_stamped),
        "separation_ratio": Fraction(len(separated), total_twins),
        "is_non_vacuous_separator": verdict == "SEPARATING",
    }


def audit_anti_hall_of_mirrors() -> dict[str, Any]:
    """Run all four Anti-Hall-of-Mirrors pillars with paired passing controls & failing twins.

    1. Downstream Consensus Mirage (`Eq(q) <= Eq(f_i o q)`): 3 seemingly independent views derived from
       `x % 4` collapse to effective basis 1 with 24 blind pairs, broken immediately by 1 transverse view `x // 4`.
    2. Reflexive Self-Fed Echo Drift: feeding floor-quantized `x` back into `x -> x + 3/4` traps in a
       zero-progress fixed point (`mirror_trapped_in_false_cycle=True`, `first_divergence_step=2`),
       whereas a UT2-congruent `mod 7` lens under `x -> x + 2` has zero mirror drift across all steps.
    3. Falsifier Non-Vacuity Gate: catches a rubber-stamping tautology as `HALL_OF_MIRRORS_VACUOUS`
       while certifying an exact residual separator (`2/2` twins caught) as `SEPARATING`.
    4. Self-Echo Loop Escape & External Scope Anchor: integrates `SubstrateWitness4Polarity.fracture_decode_guard`
       (breaking `[1, 2, 1, 2, 1, 2]` echo loops) + `scope_enlargement_audit` (catching closed-scope mirage).
    """
    from .axioms_bridge import scope_enlargement_audit
    from .silicon import SubstrateWitness4Polarity

    # Pillar 1: Downstream consensus mirage vs transverse external break
    raw_16 = list(range(16))
    echo_views = {
        "judge_mod4": [x % 4 for x in raw_16],
        "judge_parity": [(x % 4) % 2 for x in raw_16],
        "judge_zero_flag": [(x % 4) == 0 for x in raw_16],
    }
    mirage_res = detect_downstream_consensus_mirage(echo_views, raw_ids=raw_16)
    transverse_views = {
        "judge_mod4": echo_views["judge_mod4"],
        "transverse_quot4": [x // 4 for x in raw_16],
    }
    broken_mirage = detect_downstream_consensus_mirage(transverse_views, raw_ids=raw_16)

    # Pillar 2: Reflexive self-fed echo drift (floor-quantize fixed-point trap vs mod-7 exact congruence)
    drift_trap = audit_reflexive_echo_drift(
        Fraction(0),
        raw_step_fn=lambda x: x + Fraction(3, 4),
        obs_q=lambda x: int(x // 1),
        lift_s=lambda q: Fraction(q),
        steps=6,
    )
    drift_clean = audit_reflexive_echo_drift(
        0,
        raw_step_fn=lambda x: x + 2,
        obs_q=lambda x: x % 7,
        lift_s=lambda q: q,
        steps=6,
    )

    # Pillar 3: Non-vacuity mirror gate (rubber-stamp tautology vs genuine residual separator)
    vacuous_gate = audit_falsifier_non_vacuity(
        lambda seq: True,
        clean_input=(1, 2, 3),
        adversarial_twins={"swapped": (1, 3, 2), "corrupted": (1, 2, 99)},
    )
    separating_gate = audit_falsifier_non_vacuity(
        lambda seq: sum(seq) == 6 and seq[0] < seq[1] < seq[2],
        clean_input=(1, 2, 3),
        adversarial_twins={"swapped": (1, 3, 2), "corrupted": (1, 2, 99)},
    )

    # Pillar 4: Self-echo token loop escape + external scope enlargement anchor
    incomplete = audit_falsifier_non_vacuity(
        lambda x: x, True, {"negative": False, "absent": None, "text": "FAIL", "numeric": 0}
    )
    loop_escape = SubstrateWitness4Polarity.fracture_decode_guard(
        [1, 2, 1, 2, 1, 2], [5, 10, 2, 1], enable_fracture=True
    )
    scope_anchor = scope_enlargement_audit(
        [{"k": 1, "y": 10}, {"k": 2, "y": 20}],
        [{"k": 1, "y": 10}, {"k": 2, "y": 20}, {"k": 1, "y": 99}],
        "k",
        "y",
    )

    all_exact = (
        mirage_res["mirage_detected"] is True
        and mirage_res["apparent_view_count"] == 3
        and mirage_res["effective_basis_count"] == 1
        and mirage_res["redundant_mirror_count"] == 2
        and mirage_res["total_shared_blind_pair_count"] == 24
        and broken_mirage["mirage_detected"] is False
        and broken_mirage["effective_basis_count"] == 2
        and broken_mirage["total_shared_blind_pair_count"] == 0
        and drift_trap["mirror_drift_free"] is False
        and drift_trap["first_divergence_step"] == 2
        and drift_trap["mirror_trapped_in_false_cycle"] is True
        and drift_clean["mirror_drift_free"] is True
        and vacuous_gate["verdict"] == "HALL_OF_MIRRORS_VACUOUS"
        and len(vacuous_gate["rubber_stamped_twins"]) == 2
        and separating_gate["verdict"] == "SEPARATING"
        and separating_gate["separation_ratio"] == Fraction(1, 1)
        and incomplete["verdict"] == "INCOMPLETE_EVIDENCE"
        and incomplete["separated_twins"] == ("negative",)
        and incomplete["unanswered_twins"] == ("absent", "text", "numeric")
        and loop_escape["fractured"] is True
        and loop_escape["chosen"] == 0
        and scope_anchor["enlargement_breaks_determination"] is True
    )
    return {
        "pillar_1_consensus_mirage": mirage_res,
        "pillar_1_transverse_break": broken_mirage,
        "pillar_2_reflexive_echo_trap": drift_trap,
        "pillar_2_congruent_control": drift_clean,
        "pillar_3_vacuous_mirror_caught": vacuous_gate,
        "pillar_3_separating_check_certified": separating_gate,
        "pillar_3_incomplete": incomplete,
        "pillar_4_echo_loop_escape": loop_escape,
        "pillar_4_scope_enlargement_anchor": scope_anchor,
        "all_exact": all_exact,
    }


def audit_operating_operators() -> dict[str, Any]:
    """Audit the four Operating Operators (Order, Offset, Ordinal, Others) with paired failing twins.

    1. Order   -- evaluation/observation order: raw-then-observe telescopes identically (UT1) while
                  premature collapse fails UT2 (`floor(0.6) + floor(0.6) != floor(1.2)`), and
                  reassociation of subtraction shifts the endpoint exactly by the defect difference (UT3).
    2. Offset  -- window origin shift: covariant `[7,4,3]` transport holds across all 35 shifted origins
                  of the `(7, 10)` asymmetric window while a frozen-origin check disagrees.
    3. Ordinal -- injective row-address vs quotient reader vs constant: `filter_trivial_roles=True`
                  separates `ADDRESS` (`|im| == n`) and `CONSTANT` (`|im| <= 1`) from `READER` views,
                  preventing an injective ordinal ID from falsely claiming every column as an echo
                  (failing twin: `filter_trivial_roles=False`).
    4. Others  -- transverse external witnesses: three echoes of one base share 24 blind pairs
                  (`DOWNSTREAM_CONSENSUS_MIRAGE`), broken cleanly to 0 blind pairs (`INDEPENDENT_VIEWS`)
                  by one independent external source view.
    """
    # 1. Order: raw-then-observe (UT1) + reassociation (UT3) vs premature collapse twin (UT2)
    q_floor = lambda x: int(x // 1)
    add_ops = {"add": lambda a, b: a + b}
    t_frac = RawNode(
        "add",
        RawNode("add", RawLeaf(Fraction(3, 5)), RawLeaf(Fraction(3, 5))),
        RawLeaf(Fraction(3, 5)),
    )
    order_telescoping = verify_root_telescoping(t_frac, add_ops, q_floor)
    order_early_trap = check_early_collapse_trap("quantize:1", "add")
    sub_ops = {"sub": lambda a, b: a - b}
    order_reassoc = compare_reassociation_chords(
        RawNode("sub", RawNode("sub", RawLeaf(10), RawLeaf(6)), RawLeaf(2)),
        RawNode("sub", RawLeaf(10), RawNode("sub", RawLeaf(6), RawLeaf(2))),
        sub_ops,
        lambda x: x,
    )
    order_ok = (
        order_telescoping["ut1_exact"] is True
        and order_telescoping["root_observed"] == 1
        and order_telescoping["leaf_boundary_sum"] == 0
        and order_telescoping["total_defect_residual"] == 1
        and order_early_trap["observation_recursion_admissible"] is False
        and order_early_trap["verdict"] == "DELAY_OBSERVATION_UNTIL_TERMINAL"
        and order_reassoc["ut3_exact"] is True
        and order_reassoc["endpoint_observed_displacement"] != 0
    )

    # 2. Offset: covariant shifted-window transport vs frozen-origin failing twin
    offset_win = audit_asymmetric_window_resolution(7, 10)
    offset_cov = offset_win["covariant_743_window_transport"]
    offset_ok = (
        offset_cov["covariant_743_transport_exact"] is True
        and offset_cov["frozen_h_failing_twin_disagrees"] is True
    )

    # 3. Ordinal: injective ADDRESS + CONSTANT filtered out vs unfiltered failing twin
    xs = list(range(8))
    ordinal_views = {
        "row_id": list(xs),
        "mod4": [x % 4 for x in xs],
        "half": [x // 4 for x in xs],
        "const": [1 for _ in xs],
    }
    ordinal_clean = detect_downstream_consensus_mirage(ordinal_views, filter_trivial_roles=True)
    ordinal_unfiltered_twin = detect_downstream_consensus_mirage(
        ordinal_views, filter_trivial_roles=False
    )
    ordinal_ok = (
        ordinal_clean["verdict"] == "INDEPENDENT_VIEWS"
        and ordinal_clean["mirage_detected"] is False
        and ordinal_clean["effective_basis_count"] == 2
        and ordinal_clean["skipped_address_views"] == ("row_id",)
        and ordinal_clean["skipped_constant_views"] == ("const",)
        and ordinal_unfiltered_twin["verdict"] == "DOWNSTREAM_CONSENSUS_MIRAGE"
        and ordinal_unfiltered_twin["effective_basis_count"] == 1
        and ordinal_unfiltered_twin["minimal_independent_basis"] == ("row_id",)
    )

    # 4. Others: external transverse witness breaks a closed echo chamber
    xs_others = list(range(16))
    others_echo = detect_downstream_consensus_mirage({
        "base_mod4": [x % 4 for x in xs_others],
        "echo_label": [f"b{x % 4}" for x in xs_others],
        "echo_parity": [(x % 4) % 2 for x in xs_others],
    })
    others_broken = detect_downstream_consensus_mirage({
        "base_mod4": [x % 4 for x in xs_others],
        "external_half": [x // 4 for x in xs_others],
    })
    others_ok = (
        others_echo["mirage_detected"] is True
        and others_echo["effective_basis_count"] == 1
        and others_echo["total_shared_blind_pair_count"] == 24
        and others_broken["mirage_detected"] is False
        and others_broken["effective_basis_count"] == 2
        and others_broken["total_shared_blind_pair_count"] == 0
    )

    return {
        "order": {
            "raw_then_observe_ut1_exact": order_telescoping["ut1_exact"],
            "early_collapse_twin_verdict": order_early_trap["verdict"],
            "reassociation_endpoint_shift": order_reassoc["endpoint_observed_displacement"],
            "exact": order_ok,
        },
        "offset": {
            "window": (7, 10),
            "covariant_transport_all_exact": offset_cov["covariant_743_transport_exact"],
            "frozen_origin_twin_disagrees": offset_cov["frozen_h_failing_twin_disagrees"],
            "exact": offset_ok,
        },
        "ordinal": {
            "filtered_verdict": ordinal_clean["verdict"],
            "filtered_effective_basis": ordinal_clean["effective_basis_count"],
            "skipped_address_views": ordinal_clean["skipped_address_views"],
            "skipped_constant_views": ordinal_clean["skipped_constant_views"],
            "unfiltered_twin_verdict": ordinal_unfiltered_twin["verdict"],
            "unfiltered_twin_basis": ordinal_unfiltered_twin["minimal_independent_basis"],
            "exact": ordinal_ok,
        },
        "others": {
            "echo_chamber_verdict": others_echo["verdict"],
            "echo_chamber_blind_pairs": others_echo["total_shared_blind_pair_count"],
            "transverse_external_verdict": others_broken["verdict"],
            "transverse_external_blind_pairs": others_broken["total_shared_blind_pair_count"],
            "exact": others_ok,
        },
        "all_exact": order_ok and offset_ok and ordinal_ok and others_ok,
    }


def _make_exact_quantizer(
    step: Any = Fraction(1),
    mode: str = "floor",
) -> tuple[Fraction, Callable[[Fraction], int], Callable[[int], Fraction]]:
    """Build exact Fraction quantizer `(step_q, obs_q, lift_s)` with zero floats."""
    step_q = permissive_rational(step)
    if step_q <= 0:
        raise PRCTInputError(f"step must be strictly positive, got {step!r}")
    m = mode.strip().lower()
    if m in ("floor", "quantize"):
        obs_q: Callable[[Fraction], int] = lambda v: int(v // step_q)
    elif m == "round":
        obs_q = lambda v: int(round(v / step_q))
    elif m in ("trunc", "truncate"):
        obs_q = lambda v: int(v / step_q)
    else:
        raise PRCTInputError(f"unsupported quantizer mode {mode!r}; expected 'floor', 'round', or 'truncate'")
    lift_s: Callable[[int], Fraction] = lambda b: Fraction(b) * step_q
    return step_q, obs_q, lift_s


def audit_real_data_early_collapse(
    values: Sequence[Any],
    *,
    step: Any = Fraction(1),
    mode: str = "floor",
) -> dict[str, Any]:
    """Audit UT1 telescoping & UT2 early-collapse drift directly on a user's real numeric data.

    Compares:
      - Delayed terminal observation: `q(sum_i x_i)` (evaluate raw first, observe at root)
      - Premature early collapse:     `sum_i q(x_i)` (quantize/round each item before summing)

    Verifies exact UT1 root telescoping (`collapse_then_sum + total_defect_residual == raw_then_observe`)
    and searches the user's own distinct values for a concrete UT2 congruence counterexample.
    """
    raw_list = list(values)
    if len(raw_list) < 2:
        raise PRCTInputError("audit_real_data_early_collapse requires at least 2 numeric values")
    vals = [permissive_rational(v) for v in raw_list]
    step_q, obs_q, _ = _make_exact_quantizer(step=step, mode=mode)

    # Left-associated raw binary tree over user's exact rational values (UT0)
    tree: RawTree = RawLeaf(vals[0], label="v[0]")
    for idx in range(1, len(vals)):
        tree = RawNode("add", tree, RawLeaf(vals[idx], label=f"v[{idx}]"))

    tel = verify_root_telescoping(tree, {"add": lambda a, b: a + b}, obs_q)
    raw_sum = tel["root_raw"]
    raw_then_obs = tel["root_observed"]
    collapse_then_sum = tel["leaf_boundary_sum"]
    bin_drift = tel["total_defect_residual"]
    val_drift = Fraction(bin_drift) * step_q

    # Search user's own distinct values (capped at 32) for a concrete UT2 congruence counterexample
    uniq_vals: list[Fraction] = []
    seen_u: set[Fraction] = set()
    for v in vals:
        if v not in seen_u:
            seen_u.add(v)
            uniq_vals.append(v)
            if len(uniq_vals) >= 32:
                break
    ut2_user = check_delayed_observation_congruence(obs_q, lambda a, b: a + b, uniq_vals)

    if bin_drift != 0:
        verdict = "EARLY_COLLAPSE_DISTORTS_AGGREGATE"
    elif not ut2_user["congruence_holds_on_samples"]:
        verdict = "ZERO_NET_DRIFT_BUT_UT2_CONGRUENCE_BROKEN"
    else:
        verdict = "EXACT_ON_OBSERVED_VALUES"

    return {
        "sample_count": len(vals),
        "mode": mode.strip().lower(),
        "step": step_q,
        "raw_sum": raw_sum,
        "raw_then_observe_bins": raw_then_obs,
        "collapse_then_sum_bins": collapse_then_sum,
        "early_collapse_bin_drift": bin_drift,
        "raw_then_observe_value": Fraction(raw_then_obs) * step_q,
        "collapse_then_sum_value": Fraction(collapse_then_sum) * step_q,
        "early_collapse_value_drift": val_drift,
        "ut1_telescoping_exact": tel["ut1_exact"],
        "ut2_admissible_on_user_samples": ut2_user["congruence_holds_on_samples"],
        "ut2_minimal_counterexample": ut2_user["minimal_counterexample"],
        "verdict": verdict,
    }


def audit_user_reflexive_drift(
    x0: Any = 0,
    delta: Any = Fraction(3, 4),
    *,
    step: Any = Fraction(1),
    mode: str = "floor",
    modulus: Optional[int] = None,
    steps: int = 8,
) -> dict[str, Any]:
    """Audit reflexive self-fed echo drift on user-specified update `x -> x + delta` and readout lens.

    Supports exact rational quantizers (`mode = 'floor' | 'round' | 'truncate'` at `step > 0`)
    as well as exact modular congruence control (`modulus = M >= 2` on integer `x0, delta`).
    """
    n_steps = positive_int(steps, "steps")
    if modulus is not None:
        m = positive_int(modulus, "modulus")
        if m < 2:
            raise PRCTInputError("modulus must be >= 2")
        x0_q_m = permissive_rational(x0)
        d_q_m = permissive_rational(delta)
        if x0_q_m.denominator != 1 or d_q_m.denominator != 1:
            raise PRCTInputError("modular drift requires integer x0 and delta")
        x0_i = int(x0_q_m.numerator)
        d_i = int(d_q_m.numerator)
        res = audit_reflexive_echo_drift(
            x0_i,
            raw_step_fn=lambda x: x + d_i,
            obs_q=lambda x: x % m,
            lift_s=lambda q: q,
            steps=n_steps,
        )
        res["lens"] = f"mod:{m}"
        res["x0"] = x0_i
        res["delta"] = d_i
        return res

    x0_q = permissive_rational(x0)
    d_q = permissive_rational(delta)
    step_q, obs_q, lift_s = _make_exact_quantizer(step=step, mode=mode)
    res = audit_reflexive_echo_drift(
        x0_q,
        raw_step_fn=lambda x: x + d_q,
        obs_q=obs_q,
        lift_s=lift_s,
        steps=n_steps,
    )
    res["lens"] = f"{mode.strip().lower()}:{step_q}"
    res["x0"] = x0_q
    res["delta"] = d_q
    return res


__all__ = [
    "ChordRecord",
    "DEFAULT_BIT_OPS",
    "RawLeaf",
    "RawNode",
    "RawTree",
    "audit_anti_hall_of_mirrors",
    "audit_asymmetric_window_resolution",
    "audit_cylinder_tower_ut6",
    "audit_falsifier_non_vacuity",
    "audit_joint_correspondence",
    "audit_open_mway_interference_striping",
    "audit_operating_operators",
    "audit_rankfree_bit_chart_ut6_ut7",
    "audit_real_data_early_collapse",
    "audit_reflexive_echo_drift",
    "audit_spectral_gap_ut8b",
    "audit_typed_interpretation_atlas",
    "audit_unbounded_tessellation_and_cartography",
    "audit_user_reflexive_drift",
    "carry_word_binary",
    "check_delayed_observation_congruence",
    "check_early_collapse_trap",
    "compare_reassociation_chords",
    "compatible_offsets",
    "detect_downstream_consensus_mirage",
    "deviation_word",
    "enumerate_reassociation_fan_ut3",
    "exact_germ_order_ut8",
    "h_inf_rankfree",
    "h_inf_window",
    "raw_eval",
    "terminal_chord",
    "terminal_chord_ratios",
    "trace_unbounded_self_feedback",
    "tree_leaves",
    "two_scene_eversion_armature",
    "verify_root_telescoping",
]
