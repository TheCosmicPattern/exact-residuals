"""Unbounded Nonsymmetric Tessellation (UT0-UT8) & Implicatory Cartography (Q160, Asymmetric Windows, Open m-Way Striping).

Replaces a fixed carrier, fixed rank, fixed generator graph, or preselected observation window
as the parent construction. Raw nonsymmetric planar expressions (`RawLeaf` / `RawNode`) evaluate
first without any observation argument; observations, finite code windows, ratios, and typed
interpretation atlases act strictly on completed raw forms, gated by the Delayed-Observation
Congruence Criterion (UT2).

Zero external dependencies; 100% exact `int` / `Fraction` arithmetic throughout.
"""
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from fractions import Fraction
from math import gcd
from typing import Any, Callable, Iterable, Mapping, Optional, Sequence, Union

from ._core import (
    PRCTInputError,
    exact_int,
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
    """Finite deviation `w` from the eventual two's-complement background (`x = c*1 + w`, UT6)."""
    xv = exact_int(x, "x")
    return xv if xv >= 0 else ~xv


def h_inf_rankfree(x: int) -> int:
    """Rank-free terminal bit chart `H_inf(c*1 + w) = XOR_{j-1 in supp(w)} lambda(j)` on `E = Z` (UT6)."""
    word = deviation_word(x)
    out = 0
    pos = 1
    while word:
        if word & 1:
            out ^= pos
        word >>= 1
        pos += 1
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
    left_v = raw_eval(tree.left, ops)
    right_v = raw_eval(tree.right, ops)
    parent_v = ops[tree.op](left_v, right_v)
    defect_v = sub(sub(obs_h(parent_v), obs_h(left_v)), obs_h(right_v))
    return (
        terminal_chord(tree.left, ops, obs_h, sub_fn=sub, address=address + "L")
        + terminal_chord(tree.right, ops, obs_h, sub_fn=sub, address=address + "R")
        + [ChordRecord(address, tree.op, left_v, right_v, parent_v, defect_v)]
    )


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
    root_raw = raw_eval(tree, ops)
    root_obs = obs_h(root_raw)
    leaf_vals = tree_leaves(tree)
    leaf_sum = zero
    for lv in leaf_vals:
        leaf_sum = add(leaf_sum, obs_h(lv))
    chords = terminal_chord(tree, ops, obs_h, sub_fn=sub)
    defect_sum = zero
    for ch in chords:
        defect_sum = add(defect_sum, ch.defect)
    rhs = add(leaf_sum, defect_sum)
    return {
        "root_raw": root_raw,
        "root_observed": root_obs,
        "leaf_count": len(leaf_vals),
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
    recursion is a DIFFERENT operation, and raw evaluation followed by terminal observation is required.
    """
    samples = list(domain_samples)
    if not samples:
        raise PRCTInputError("domain_samples must be non-empty")
    fibers: dict[Any, list[Any]] = defaultdict(list)
    obs_vals: dict[Any, Any] = {}
    for x in samples:
        qx = obs_q(x)
        k = typed_reading_key(qx)
        fibers[k].append(x)
        obs_vals[k] = qx

    induced_table: dict[tuple[Any, Any], Any] = {}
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
                    out_obs = obs_q(out_raw)
                    out_key = typed_reading_key(out_obs)
                    if first_pair is None:
                        first_pair = (x, y, out_obs, out_key)
                        induced_table[(obs_vals[kx], obs_vals[ky])] = out_obs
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
    return {
        "sample_count": len(samples),
        "fiber_count": len(fibers),
        "congruence_holds_on_samples": holds,
        "observation_recursion_admissible": holds,
        "verdict": (
            "CONGRUENCE_ADMISSIBLE"
            if holds
            else "DELAY_OBSERVATION_UNTIL_TERMINAL"
        ),
        "minimal_counterexample": counterexamples[0] if counterexamples else None,
        "counterexample_count_recorded": len(counterexamples),
        "induced_operation_size": len(induced_table) if holds else 0,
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
    rhs = obs_h(state)
    chords: list[ChordRecord] = []
    all_steps_exact = True
    for j, (op_name, star_j, phi_j) in enumerate(step_specs):
        fb = phi_j(state)
        nxt = star_j(state, fb)
        d_j = sub(sub(obs_h(nxt), obs_h(state)), obs_h(fb))
        rhs = add(add(rhs, obs_h(fb)), d_j)
        chords.append(ChordRecord(f"step:{j}", op_name, state, fb, nxt, d_j))
        state = nxt
        if obs_h(state) != rhs:
            all_steps_exact = False
    return {
        "initial_state": x0,
        "final_state": state,
        "steps_executed": len(step_specs),
        "final_observed": obs_h(state),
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

    # 1. UT6.4: [7,4,3] Hamming syndrome IS the 7-bit terminal cylinder of H_inf
    window7_exact = True
    not_blind_7 = True
    for w in range(128):
        syn7 = 0
        for pos in range(7):
            if (w >> pos) & 1:
                syn7 ^= pos + 1
        if h_inf_window(w, 7) != syn7 or h_inf_rankfree(w) != syn7:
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
        window7_exact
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


# =============================================================================
# PART B: IMPLICATORY CARTOGRAPHIC IMPROVEMENTS (Q160, ASYMMETRIC WINDOWS, C09)
# =============================================================================


def audit_typed_interpretation_atlas(
    vertices: Sequence[str],
    edges: Sequence[Mapping[str, Any]],
    samples_by_vertex: Mapping[str, Sequence[Any]],
) -> dict[str, Any]:
    """Q160 Typed Interpretation Atlas: spanning-forest path independence & uncollapsed discrepancy vector.

    Each edge dict declares:
      `{"id": str, "u": str, "v": str, "map": Callable[[Any], Any], "retained": [...], "forgotten": [...]}`
    Checks:
      1. Composes maps along a spanning forest per connected component.
      2. Tests every non-tree chord `(u, v)` against parallel tree routes via `D_(P,Q)(x) = (F_P(x), F_Q(x))`.
      3. Preserves the complete typed discrepancy record (off-diagonal pairs, forgotten structure,
         enlarged kernel fibers `Eq(q) <= Eq(f)`) instead of collapsing to a single pass/fail bit.
    """
    v_set = set(vertices)
    if not v_set:
        raise PRCTInputError("vertices must be non-empty")

    adj_undir: dict[str, list[tuple[str, int, int]]] = defaultdict(list)
    for idx, e in enumerate(edges):
        u, v = str(e["u"]), str(e["v"])
        if u not in v_set or v not in v_set:
            raise PRCTInputError(f"edge {idx} references unknown vertex ({u!r}, {v!r})")
        adj_undir[u].append((v, idx, 1))
        adj_undir[v].append((u, idx, -1))

    # Build directed spanning forest from each reachable root (following forward edges cleanly)
    fwd_adj: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for idx, e in enumerate(edges):
        fwd_adj[str(e["u"])].append((str(e["v"]), idx))

    # Compute all simple directed paths between every pair (u, v) for exact parallel-route comparison
    # plus spanning forest on the undirected underlying graph for fundamental cycle count |E| - |V| + c.
    visited_u: set[str] = set()
    components = 0
    tree_edge_indices: set[int] = set()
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
                    tree_edge_indices.add(eidx)
                    q.append(nxt)

    cycle_rank = len(edges) - len(vertices) + components

    def _compose_path(path_edges: Sequence[int], x: Any) -> Any:
        val = x
        for eidx in path_edges:
            val = edges[eidx]["map"](val)
        return val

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

    for u in vertices:
        u_samples = list(samples_by_vertex.get(u, ()))
        if not u_samples:
            continue
        for v in vertices:
            if u == v:
                continue
            paths = _find_directed_paths(u, v, max_len=len(vertices))
            if len(paths) < 2:
                continue
            p0 = paths[0]
            for pk in paths[1:]:
                parallel_pairs_checked += 1
                off_diag = []
                for x in u_samples:
                    y0 = _compose_path(p0, x)
                    yk = _compose_path(pk, x)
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
        u_samples = list(samples_by_vertex.get(u, ()))
        if not u_samples:
            continue
        fibers: dict[Any, list[Any]] = defaultdict(list)
        for x in u_samples:
            fibers[typed_reading_key(e["map"](x))].append(x)
        collapsed = [tuple(f) for f in fibers.values() if len(f) > 1]
        edge_kernel_audits.append({
            "edge": e.get("id", f"e{idx}"),
            "u": u,
            "v": str(e["v"]),
            "injective_on_samples": len(collapsed) == 0,
            "collapsed_fibers": tuple(collapsed),
            "retained": tuple(e.get("retained", ())),
            "forgotten": tuple(e.get("forgotten", ())),
        })

    return {
        "vertex_count": len(vertices),
        "edge_count": len(edges),
        "components": components,
        "fundamental_cycle_rank": cycle_rank,
        "parallel_route_pairs_checked": parallel_pairs_checked,
        "path_independent": all_parallel_agree,
        "discrepancy_vector": tuple(discrepancies),
        "edge_kernel_audits": tuple(edge_kernel_audits),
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
    exposes the exact complementary polarity-conflict pairs).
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

    # Track progressive defect shrinkage across prefixes k = 1..m (showing no triad cap at k=3)
    prefix_pair_ties: list[int] = []
    for k in range(1, m + 1):
        buckets: dict[tuple[int, ...], int] = defaultdict(int)
        for i in range(n):
            sig = tuple(strips[j][i] for j in range(k))
            buckets[sig] += 1
        ties = sum(c * (c - 1) // 2 for c in buckets.values())
        prefix_pair_ties.append(ties)

    # Purely relative signature (B_0 ^ B_j for j=1..m-1): invariant under global flip sigma <-> 1^sigma
    rel_buckets: dict[tuple[int, ...], list[int]] = defaultdict(list)
    abs_sigs = [tuple(strips[j][i] for j in range(m)) for i in range(n)]
    for i in range(n):
        rel_sig = tuple(strips[0][i] ^ strips[j][i] for j in range(1, m))
        rel_buckets[rel_sig].append(i)

    # Check whether every relative bucket contains at most {sigma, 1^sigma}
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
    if target_values is not None:
        for idxs in rel_buckets.values():
            for a_i in range(len(idxs)):
                for b_i in range(a_i + 1, len(idxs)):
                    ia, ib = idxs[a_i], idxs[b_i]
                    if typed_reading_key(target_values[ia]) != typed_reading_key(target_values[ib]):
                        target_conflicts.append((ia, ib))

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
    }


def audit_unbounded_tessellation_and_cartography() -> dict[str, Any]:
    """Run the complete UT0-UT8 + Implicatory Cartography audit with explicit failing twins."""
    # UT1: mixed-operation planar tree telescoping over rank-free H_inf
    t_mix = RawNode(
        "add",
        RawNode("or", RawNode("and", RawLeaf(-11), RawLeaf(7)), RawLeaf(13)),
        RawNode("nand", RawLeaf(-5), RawNode("xor", RawLeaf(9), RawLeaf(-3))),
    )
    ut1 = verify_root_telescoping(
        t_mix, DEFAULT_BIT_OPS, h_inf_rankfree, add_fn=lambda a, b: a ^ b, sub_fn=lambda a, b: a ^ b, zero=0
    )

    # UT2: XOR is a congruence on H_inf; ADD is NOT (explicit counterexample a=0b111, y=0b1)
    ut2_xor = check_delayed_observation_congruence(h_inf_rankfree, DEFAULT_BIT_OPS["xor"], range(-8, 9))
    ut2_add = check_delayed_observation_congruence(h_inf_rankfree, DEFAULT_BIT_OPS["add"], range(0, 9))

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

    # UT6 - UT7: full rank-free bit chart & [7,4,3] terminal cylinder
    ut67 = audit_rankfree_bit_chart_ut6_ut7()

    # UT8a: exact rational germ factorization
    ut8 = exact_germ_order_ut8([3, -2, 5, 1], 4)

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
    # 5 occurrences: complement-asymmetric codes on 4 stripings where first 3 stripings leave a tie resolved by 4th
    strip4 = [
        [0, 0, 0, 1, 1],
        [0, 0, 1, 0, 1],
        [0, 0, 1, 1, 0],
        [0, 1, 0, 0, 0],
    ]
    c09_clean = audit_open_mway_interference_striping(strip4, target_values=["t0", "t1", "t2", "t3", "t4"])
    # Failing twin: adding complement of occurrence 0 (1,1,1,1) with different target triggers exact polarity conflict
    strip4_twin = [row + [1] for row in strip4]
    c09_twin = audit_open_mway_interference_striping(strip4_twin, target_values=["t0", "t1", "t2", "t3", "t4", "t5"])

    all_exact = (
        ut1["ut1_exact"]
        and ut2_xor["congruence_holds_on_samples"]
        and not ut2_add["congruence_holds_on_samples"]
        and ut3_assoc["ut3_exact"]
        and ut3_assoc["route_retained_despite_endpoint_invariance"]
        and ut3_nonassoc["ut3_exact"]
        and not ut3_nonassoc["endpoint_invariant"]
        and ut4["ut4_exact_every_step"]
        and ut5["internal_count"] == 25
        and ut67["all_exact"]
        and ut8["germ_factorization_exact"]
        and atlas_ok["path_independent"]
        and not atlas_bad["path_independent"]
        and len(atlas_bad["discrepancy_vector"]) == 1
        and asym["all_exact"]
        and asym["forward_contacts_to_resolve_phase"] == 3
        and asym["backward_contacts_to_resolve_phase"] == 8
        and c09_clean["shrinks_past_triad"]
        and c09_clean["target_determined_without_absolute_labels"] is True
        and c09_twin["target_determined_without_absolute_labels"] is False
        and c09_twin["target_relative_defect_count"] == 1
    )
    return {
        "ut1_root_telescoping": {k: v for k, v in ut1.items() if k != "terminal_chord"},
        "ut2_congruence_gate": {"xor_admissible": ut2_xor, "add_rejected_twin": ut2_add},
        "ut3_reassociation": {
            "assoc_add_retains_route": ut3_assoc["route_retained_despite_endpoint_invariance"],
            "nonassoc_nand_moves_endpoint": not ut3_nonassoc["endpoint_invariant"],
            "both_exact": ut3_assoc["ut3_exact"] and ut3_nonassoc["ut3_exact"],
        },
        "ut4_self_feedback": {k: v for k, v in ut4.items() if k != "chord_trace"},
        "ut5_terminal_ratios": ut5,
        "ut6_ut7_rankfree_chart": ut67,
        "ut8_germ_order": ut8,
        "q160_typed_atlas": {"commuting_diamond": atlas_ok, "noncommuting_twin": atlas_bad},
        "asymmetric_window_resolution": asym,
        "c09_open_mway_striping": {"asymmetric_determined": c09_clean, "polarity_conflict_twin": c09_twin},
        "all_exact": all_exact,
    }


__all__ = [
    "ChordRecord",
    "DEFAULT_BIT_OPS",
    "RawLeaf",
    "RawNode",
    "RawTree",
    "audit_asymmetric_window_resolution",
    "audit_open_mway_interference_striping",
    "audit_rankfree_bit_chart_ut6_ut7",
    "audit_typed_interpretation_atlas",
    "audit_unbounded_tessellation_and_cartography",
    "carry_word_binary",
    "check_delayed_observation_congruence",
    "compare_reassociation_chords",
    "deviation_word",
    "exact_germ_order_ut8",
    "h_inf_rankfree",
    "h_inf_window",
    "raw_eval",
    "terminal_chord",
    "terminal_chord_ratios",
    "trace_unbounded_self_feedback",
    "tree_leaves",
    "verify_root_telescoping",
]
