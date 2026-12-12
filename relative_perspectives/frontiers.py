"""Unifying Mathematical Frontiers — Simplicial Torsion & Cup Cohomology, Stabilizers, Tutte, Tropical, Q-LLL, Transfer & Collatz Order.

Bridges exact zero-float engines into `relative_perspectives` across three frontier areas
(all implemented here as unconditional finite algebraic / integer algorithms over Z/Q):
  - `AXIOMS`: Simplicial 2-complex Hodge + Z/2Z torsion + Alexander-Whitney cup products,
    rational persistent homology, F_2-symplectic quantum stabilizer codes, deletion-contraction
    Tutte polynomials, Karp tropical max-cycle-mean, zero-float Q-LLL lattice reduction,
    quadratic p-adic Hensel lifting, and Hankel-certified minimal recurrence discovery.
  - Finite linear-algebraic theorems extracted from `RH` work (unconditional over Z/Q; pieces of the
    multi-way nonsymmetric comparison of the Relational Distinction monograph, section 8.1 and Theorem 8A): Faddeev-LeVerrier exact rational inertia, positive-congruence
    obstruction transfer, Gram-phase loop Chebyshev coherence & equicorrelation blindness, and
    Klein-4 (V4) projector syzygies.
  - Finite integer & 2-adic theorems extracted from `Collatz` work (unconditional over Z; pieces of the
    conjecture's nonsymmetric closure at the positivity cut n = 0, stated in the collatz repository's paper): pure-order downward inversion 1-to-1
    characterization, O(k) 2-adic valuation offset decoding, B=1 anchor descent, and square-word settling.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Any, Mapping, Optional, Sequence

from ._core import (
    PRCTInputError,
    _det_q,
    _mat_eye_q,
    _mat_transpose_q,
    exact_int,
    exact_rational,
    mat_mul_q,
    positive_int,
    rref_fraction,
)
from .axioms_bridge import smith_normal_form_Z


def _dot_q(u: Sequence[Fraction], v: Sequence[Fraction]) -> Fraction:
    return sum((a * b for a, b in zip(u, v)), Fraction(0))


def _mat_vec_q(M: Sequence[Sequence[Fraction]], v: Sequence[Fraction]) -> list[Fraction]:
    return [sum((a * b for a, b in zip(row, v)), Fraction(0)) for row in M]


def _nearest_int_q(q: Fraction) -> int:
    """Round exact rational half-to-away-from-zero without floats."""
    num, den = q.numerator, q.denominator
    return (2 * num + den) // (2 * den) if num >= 0 else -((-2 * num + den) // (2 * den))


def _project_colspace_q(M: Sequence[Sequence[int | Fraction]], w: Sequence[Fraction]) -> list[Fraction]:
    """Exact orthogonal projection of `w` onto `im(M)` over Q using `_core.rref_fraction`."""
    if not M or not M[0]:
        return [Fraction(0)] * len(w)
    m_q = [[exact_rational(v, "M entry") for v in row] for row in M]
    res = rref_fraction(m_q)
    pivs = res["pivots"]
    if not pivs:
        return [Fraction(0)] * len(w)
    B = [[m_q[r][c] for c in pivs] for r in range(len(m_q))]
    Bt = _mat_transpose_q(B)
    G = mat_mul_q(Bt, B)
    rhs = _mat_vec_q(Bt, w)
    sol = rref_fraction(G, rhs)
    if sol["status"] == "unique" and sol["particular"] is not None:
        return _mat_vec_q(B, sol["particular"])
    raise PRCTInputError("Gram system for orthogonal projection was unexpectedly singular")


def _find_negative_vector_q(A: Sequence[Sequence[Fraction]]) -> Optional[tuple[Fraction, ...]]:
    """Construct exact rational `v` with `v^T A v < 0` via symmetric congruence reduction, or `None` if PSD."""
    n = len(A)
    if n == 0:
        return None
    D = [[exact_rational(A[i][j], f"A[{i}][{j}]") for j in range(n)] for i in range(n)]
    C = _mat_eye_q(n)
    for r in range(n):
        if D[r][r] < 0:
            return tuple(C[r])
        neg_diag = next((i for i in range(r + 1, n) if D[i][i] < 0), None)
        if neg_diag is not None:
            return tuple(C[neg_diag])
        if D[r][r] == 0:
            pair = next(
                ((i, j) for i in range(r, n) for j in range(i + 1, n) if D[i][j] != 0),
                None,
            )
            if pair is not None:
                pi, pj = pair
                sgn = Fraction(-1) if D[pi][pj] > 0 else Fraction(1)
                return tuple(C[pi][t] + sgn * C[pj][t] for t in range(n))
            continue
        pv = D[r][r]
        for i in range(r + 1, n):
            if D[i][r] != 0:
                fac = D[i][r] / pv
                for t in range(n):
                    D[i][t] -= fac * D[r][t]
                    C[i][t] -= fac * C[r][t]
                for t in range(n):
                    D[t][i] -= fac * D[t][r]
    return None


def simplicial_hodge_and_torsion(
    vertices: Sequence[int],
    triangles: Sequence[Sequence[int]],
    cochain: Optional[Sequence[int | Fraction]] = None,
    *,
    extra_edges: Sequence[tuple[int, int]] = (),
) -> dict[str, Any]:
    """Exact simplicial 2-complex Betti ranks, Z-torsion (SNF), 3-way Hodge split, and Alexander-Whitney cup matrix."""
    verts = sorted({exact_int(v, "vertex") for v in vertices})
    if not verts:
        raise PRCTInputError("simplicial complex requires at least one vertex")
    v_idx = {v: i for i, v in enumerate(verts)}
    edge_set: set[tuple[int, int]] = set()
    tris_oriented: list[tuple[int, int, int]] = []
    for tri in triangles:
        if len(tri) != 3:
            raise PRCTInputError("each triangle must have exactly 3 vertices")
        a, b, c = (exact_int(x, "tri vertex") for x in tri)
        if len({a, b, c}) != 3 or a not in v_idx or b not in v_idx or c not in v_idx:
            raise PRCTInputError(f"invalid triangle {tri!r}")
        tris_oriented.append((a, b, c))
        for u, v in ((a, b), (a, c), (b, c)):
            edge_set.add((u, v) if u < v else (v, u))
    for u, v in extra_edges:
        eu, ev = exact_int(u, "edge_u"), exact_int(v, "edge_v")
        if eu == ev or eu not in v_idx or ev not in v_idx:
            raise PRCTInputError(f"invalid extra edge {(u, v)!r}")
        edge_set.add((eu, ev) if eu < ev else (ev, eu))

    edges = sorted(edge_set)
    e_idx = {e: i for i, e in enumerate(edges)}
    d0 = [[0] * len(verts) for _ in range(len(edges))]
    for ei, (u, v) in enumerate(edges):
        d0[ei][v_idx[u]] = -1
        d0[ei][v_idx[v]] = 1

    tris_sorted = [tuple(sorted(t)) for t in tris_oriented]
    d1 = [[0] * len(edges) for _ in range(len(tris_sorted))]
    for fi, (a, b, c) in enumerate(tris_sorted):
        d1[fi][e_idx[(b, c)]] = 1
        d1[fi][e_idx[(a, c)]] = -1
        d1[fi][e_idx[(a, b)]] = 1

    d0_q = [[Fraction(v) for v in row] for row in d0]
    d1_q = [[Fraction(v) for v in row] for row in d1]
    chain_exact = (not d1_q) or (not d0_q) or all(
        val == 0 for row in mat_mul_q(d1_q, d0_q) for val in row
    )
    r0 = rref_fraction(d0_q)["rank"] if d0_q else 0
    r1 = rref_fraction(d1_q)["rank"] if d1_q else 0
    betti_q = (len(verts) - r0, (len(edges) - r1) - r0, len(tris_sorted) - r1)

    del2_int = [[d1[r][c] for r in range(len(tris_sorted))] for c in range(len(edges))] if d1 else []
    snf_del2 = smith_normal_form_Z(del2_int)["invariant_factors"] if del2_int else ()
    h1_torsion_z = tuple(d for d in snf_del2 if d > 1)

    mat_h = list(d1_q) + ([[Fraction(d0[r][c]) for r in range(len(edges))] for c in range(len(verts))] if d0 else [])
    harm_basis = rref_fraction(mat_h)["nullspace_basis"] if mat_h else ()

    def _eval_1c(c: Sequence[Fraction], u: int, v: int) -> Fraction:
        return c[e_idx[(u, v)]] if u < v else -c[e_idx[(v, u)]]

    def _cup(c1: Sequence[Fraction], c2: Sequence[Fraction]) -> Fraction:
        tot = Fraction(0)
        for a, b, c in tris_oriented:
            v0, v1, v2 = sorted((a, b, c))
            sgn = 1 if (a, b, c) in ((v0, v1, v2), (v1, v2, v0), (v2, v0, v1)) else -1
            tot += sgn * _eval_1c(c1, v0, v1) * _eval_1c(c2, v1, v2)
        return tot

    b1_dim = len(harm_basis)
    cup_matrix = [[_cup(harm_basis[i], harm_basis[j]) for j in range(b1_dim)] for i in range(b1_dim)]
    cup_det = _det_q(cup_matrix) if b1_dim > 0 else Fraction(0)

    out: dict[str, Any] = {
        "vertex_count": len(verts),
        "edge_count": len(edges),
        "triangle_count": len(tris_sorted),
        "euler_characteristic": len(verts) - len(edges) + len(tris_sorted),
        "d1_d0_zero": chain_exact,
        "betti_Q": betti_q,
        "h1_torsion_Z": h1_torsion_z,
        "cup_matrix": tuple(tuple(row) for row in cup_matrix),
        "cup_det": cup_det,
        "all_exact": chain_exact,
    }
    if cochain is not None:
        if len(cochain) != len(edges):
            raise PRCTInputError(f"cochain length {len(cochain)} != edge count {len(edges)}")
        w = [exact_rational(v, f"cochain[{i}]") for i, v in enumerate(cochain)]
        exact_p = _project_colspace_q(d0_q, w)
        d1_t_q = _mat_transpose_q(d1_q) if d1_q else []
        coexact_p = _project_colspace_q(d1_t_q, w) if d1_t_q else [Fraction(0)] * len(edges)
        harm_p = [w[i] - exact_p[i] - coexact_p[i] for i in range(len(edges))]
        reconstructs = [exact_p[i] + coexact_p[i] + harm_p[i] for i in range(len(edges))] == w
        ortho = (
            _dot_q(exact_p, coexact_p) == 0
            and _dot_q(exact_p, harm_p) == 0
            and _dot_q(coexact_p, harm_p) == 0
        )
        in_ker = (
            (not d1_q or all(v == 0 for v in _mat_vec_q(d1_q, harm_p)))
            and (not d0_q or all(v == 0 for v in _mat_vec_q(_mat_transpose_q(d0_q), harm_p)))
        )
        out.update(
            {
                "exact": tuple(exact_p),
                "coexact": tuple(coexact_p),
                "harmonic": tuple(harm_p),
                "reconstructs_exact": reconstructs,
                "pairwise_orthogonal": ortho,
                "harmonic_in_ker": in_ker,
                "all_exact": bool(chain_exact and reconstructs and ortho and in_ker),
            }
        )
    return out


def persistent_homology_Q(filtration: Sequence[tuple[int | Fraction, Sequence[int]]]) -> dict[str, Any]:
    """Exact rational persistent homology via sparse boundary-matrix column reduction."""
    if not filtration:
        raise PRCTInputError("filtration cannot be empty")
    idx_of: dict[tuple[int, ...], int] = {}
    norm_filt: list[tuple[Fraction, tuple[int, ...]]] = []
    for i, item in enumerate(filtration):
        if len(item) != 2:
            raise PRCTInputError("each filtration item must be (scale, simplex)")
        scale, simp = item
        sc = exact_rational(scale, f"filtration[{i}].scale")
        s = tuple(sorted(exact_int(v, "simplex vertex") for v in simp))
        if not s or len(set(s)) != len(s):
            raise PRCTInputError(f"invalid simplex {simp!r}")
        if s in idx_of:
            raise PRCTInputError(f"duplicate simplex {s!r} in filtration")
        if len(s) > 1:
            for k in range(len(s)):
                face = s[:k] + s[k + 1 :]
                if face not in idx_of:
                    raise PRCTInputError(f"filtration violation: face {face} missing before {s}")
                if norm_filt[idx_of[face]][0] > sc:
                    raise PRCTInputError(f"scale violation: face {face} enters after {s}")
        idx_of[s] = i
        norm_filt.append((sc, s))

    cols: list[dict[int, Fraction]] = []
    for _, s in norm_filt:
        if len(s) <= 1:
            cols.append({})
        else:
            col: dict[int, Fraction] = {}
            for k in range(len(s)):
                face = s[:k] + s[k + 1 :]
                col[idx_of[face]] = Fraction(-1 if k % 2 == 1 else 1)
            cols.append(col)

    low_to_col: dict[int, int] = {}
    paired_birth: set[int] = set()
    paired_death: set[int] = set()
    pairs: list[tuple[int, Fraction, Fraction]] = []
    for j in range(len(cols)):
        col = cols[j]
        while col:
            low = max(col.keys())
            if low in low_to_col:
                prev_col = cols[low_to_col[low]]
                factor = col[low] / prev_col[low]
                for r, val in prev_col.items():
                    nv = col.get(r, Fraction(0)) - factor * val
                    if nv == 0:
                        col.pop(r, None)
                    else:
                        col[r] = nv
            else:
                low_to_col[low] = j
                paired_birth.add(low)
                paired_death.add(j)
                b_scale, b_simp = norm_filt[low]
                d_scale, _ = norm_filt[j]
                if d_scale > b_scale:
                    pairs.append((len(b_simp) - 1, b_scale, d_scale))
                break

    essential = tuple(
        (len(s) - 1, sc)
        for i, (sc, s) in enumerate(norm_filt)
        if i not in paired_birth and i not in paired_death
    )
    cons_ok = len(essential) + 2 * len(paired_birth) == len(norm_filt)
    return {
        "pairs": tuple(pairs),
        "essential": essential,
        "paired_count": len(paired_birth),
        "total_simplices": len(norm_filt),
        "conservation_exact": cons_ok,
        "all_exact": cons_ok,
    }


def _pauli_to_symp(s: str) -> list[int]:
    if not isinstance(s, str) or not s:
        raise PRCTInputError("Pauli generator must be a non-empty string over {I, X, Y, Z}")
    n = len(s)
    xs = [0] * n
    zs = [0] * n
    for i, ch in enumerate(s):
        if ch == "X":
            xs[i] = 1
        elif ch == "Z":
            zs[i] = 1
        elif ch == "Y":
            xs[i] = 1
            zs[i] = 1
        elif ch != "I":
            raise PRCTInputError(f"unknown Pauli symbol {ch!r}")
    return xs + zs


def _symp_inner_f2(u: Sequence[int], v: Sequence[int]) -> int:
    n = len(u) // 2
    s = 0
    for i in range(n):
        s ^= (u[i] & v[n + i]) ^ (u[n + i] & v[i])
    return s


def _rref_f2(rows: Sequence[Sequence[int]]) -> tuple[list[list[int]], list[int]]:
    M = [list(r) for r in rows]
    if not M:
        return [], []
    m, n = len(M), len(M[0])
    pivs: list[int] = []
    r = 0
    for c in range(n):
        if r >= m:
            break
        piv = next((i for i in range(r, m) if M[i][c]), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        for i in range(m):
            if i != r and M[i][c]:
                M[i] = [M[i][j] ^ M[r][j] for j in range(n)]
        pivs.append(c)
        r += 1
    return M, pivs


def audit_quantum_stabilizer(pauli_generators: Sequence[str]) -> dict[str, Any]:
    """Exact F_2-symplectic quantum stabilizer audit (`[[5,1,3]]`, `[[7,1,3]]`, isotropy & logical quotient)."""
    if not pauli_generators:
        raise PRCTInputError("at least one Pauli generator string is required")
    n = len(pauli_generators[0])
    if any(not isinstance(g, str) or len(g) != n for g in pauli_generators):
        raise PRCTInputError("all Pauli generators must be equal-length strings")
    vecs = [_pauli_to_symp(g) for g in pauli_generators]
    isotropic = all(
        _symp_inner_f2(vecs[i], vecs[j]) == 0
        for i in range(len(vecs))
        for j in range(i + 1, len(vecs))
    )
    _, pivs = _rref_f2(vecs)
    rank_s = len(pivs)
    k = n - rank_s

    syndromes: dict[str, tuple[int, ...]] = {}
    for q in range(n):
        for p_sym in ("X", "Y", "Z"):
            err = ["I"] * n
            err[q] = p_sym
            ev = _pauli_to_symp("".join(err))
            syndromes[f"{p_sym}{q}"] = tuple(_symp_inner_f2(g, ev) for g in vecs)

    h_omega = [v[n:] + v[:n] for v in vecs]
    rref_hw, piv_hw = _rref_f2(h_omega)
    piv_set = set(piv_hw)
    centralizer_basis: list[list[int]] = []
    for fc in range(2 * n):
        if fc in piv_set:
            continue
        vec = [0] * (2 * n)
        vec[fc] = 1
        for ri, pc in enumerate(piv_hw):
            vec[pc] = rref_hw[ri][fc]
        centralizer_basis.append(vec)

    span = [v[:] for v in vecs]
    _, cur_pivs = _rref_f2(span)
    logical_basis: list[list[int]] = []
    for v in centralizer_basis:
        trial = span + [v]
        _, new_pivs = _rref_f2(trial)
        if len(new_pivs) > len(cur_pivs):
            logical_basis.append(v)
            span = trial
            cur_pivs = new_pivs

    logical_anticommute = (
        len(logical_basis) >= 2 and _symp_inner_f2(logical_basis[0], logical_basis[1]) == 1
    )
    return {
        "n": n,
        "rank_S": rank_s,
        "k": k,
        "isotropic": isotropic,
        "distinct_weight1_syndromes": len(set(syndromes.values())),
        "all_weight1_nonzero": all(any(b != 0 for b in syn) for syn in syndromes.values()),
        "logical_dim": len(logical_basis),
        "logical_pair_anticommutes": logical_anticommute,
        "all_exact": isotropic and len(logical_basis) == 2 * k,
    }


def graph_tutte_polynomial(num_vertices: int, edges: Sequence[tuple[int, int]]) -> dict[str, Any]:
    """Exact bivariate deletion-contraction Tutte polynomial T_G(x, y) in Z[x, y] and graph specializations."""
    nv = positive_int(num_vertices, "num_vertices")
    norm_edges = tuple(
        sorted((min(exact_int(u, "u"), exact_int(v, "v")), max(exact_int(u, "u"), exact_int(v, "v"))) for u, v in edges)
    )
    memo: dict[tuple[tuple[int, int], ...], dict[tuple[int, int], int]] = {}

    def _padd(p: dict[tuple[int, int], int], q: dict[tuple[int, int], int]) -> dict[tuple[int, int], int]:
        out = dict(p)
        for key, val in q.items():
            s = out.get(key, 0) + val
            if s == 0:
                out.pop(key, None)
            else:
                out[key] = s
        return out

    def _pmul(p: dict[tuple[int, int], int], dx: int, dy: int) -> dict[tuple[int, int], int]:
        return {(i + dx, j + dy): v for (i, j), v in p.items()}

    def _comps(elist: Sequence[tuple[int, int]], verts: set[int]) -> int:
        parent = {v: v for v in verts}

        def _find(a: int) -> int:
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        for u, v in elist:
            ru, rv = _find(u), _find(v)
            if ru != rv:
                parent[ru] = rv
        return len({_find(v) for v in verts})

    def _solve(elist: tuple[tuple[int, int], ...]) -> dict[tuple[int, int], int]:
        if not elist:
            return {(0, 0): 1}
        if elist in memo:
            return memo[elist]
        loops = 0
        non_loops: list[tuple[int, int]] = []
        for u, v in elist:
            if u == v:
                loops += 1
            else:
                non_loops.append((u, v))
        if loops > 0:
            res = _pmul(_solve(tuple(non_loops)), 0, loops)
            memo[elist] = res
            return res
        e0 = non_loops[0]
        rest = tuple(non_loops[1:])
        verts = {x for uv in non_loops for x in uv}
        if _comps(rest, verts) > _comps(non_loops, verts):
            res = _pmul(_solve(rest), 1, 0)
        else:
            u0, v0 = e0
            contracted = sorted(
                (
                    min(u0 if u == v0 else u, u0 if v == v0 else v),
                    max(u0 if u == v0 else u, u0 if v == v0 else v),
                )
                for u, v in rest
            )
            res = _padd(_solve(rest), _solve(tuple(contracted)))
        memo[elist] = res
        return res

    poly = _solve(norm_edges)

    def _eval(x: int, y: int) -> int:
        return sum(coef * (x ** i) * (y ** j) for (i, j), coef in poly.items())

    all_v = set(range(nv)) | {x for uv in norm_edges for x in uv}
    c_comp = _comps(norm_edges, all_v)
    r_mat = len(all_v) - c_comp
    k3_cols = ((-1) ** r_mat) * (3 ** c_comp) * _eval(-2, 0)
    k4_cols = ((-1) ** r_mat) * (4 ** c_comp) * _eval(-3, 0)
    nz4_flows = ((-1) ** (len(norm_edges) - r_mat)) * _eval(0, -3)
    return {
        "coeffs": poly,
        "spanning_trees": _eval(1, 1),
        "subsets": _eval(2, 2),
        "acyclic_orientations": _eval(2, 0),
        "proper_3_colorings": k3_cols,
        "proper_4_colorings": k4_cols,
        "nowhere_zero_4_flows": nz4_flows,
        "edge_subset_law_exact": _eval(2, 2) == (1 << len(norm_edges)),
        "all_exact": _eval(2, 2) == (1 << len(norm_edges)),
    }


def tropical_max_cycle_mean(adj_matrix: Sequence[Sequence[int | Fraction | None]]) -> dict[str, Any]:
    """Exact rational Karp maximum cycle mean lambda_max with node potentials and zero-slack critical circuit edges."""
    n = len(adj_matrix)
    if n == 0 or any(len(row) != n for row in adj_matrix):
        raise PRCTInputError("adjacency matrix must be non-empty square")
    F: list[list[Optional[Fraction]]] = [[None] * n for _ in range(n + 1)]
    for v in range(n):
        F[0][v] = Fraction(0)
    for k in range(1, n + 1):
        for v in range(n):
            best: Optional[Fraction] = None
            for u in range(n):
                w = adj_matrix[u][v]
                if w is not None and F[k - 1][u] is not None:
                    cand = F[k - 1][u] + exact_rational(w, f"adj[{u}][{v}]")
                    if best is None or cand > best:
                        best = cand
            F[k][v] = best
    lam: Optional[Fraction] = None
    for v in range(n):
        if F[n][v] is None:
            continue
        inner_min: Optional[Fraction] = None
        for k in range(n):
            if F[k][v] is not None:
                val = (F[n][v] - F[k][v]) / Fraction(n - k)
                if inner_min is None or val < inner_min:
                    inner_min = val
        if inner_min is not None and (lam is None or inner_min > lam):
            lam = inner_min
    if lam is None:
        raise PRCTInputError("directed graph must contain at least one directed cycle")

    pot = [Fraction(0)] * n
    for _ in range(n):
        for u in range(n):
            for j in range(n):
                w = adj_matrix[u][j]
                if w is not None:
                    cand = pot[u] + (exact_rational(w, "w") - lam)
                    if cand > pot[j]:
                        pot[j] = cand

    critical: list[tuple[int, int]] = []
    all_nonpos = True
    for u in range(n):
        for j in range(n):
            w = adj_matrix[u][j]
            if w is not None:
                sl = (exact_rational(w, "w") - lam) + pot[u] - pot[j]
                if sl > 0:
                    all_nonpos = False
                elif sl == 0:
                    critical.append((u, j))
    return {
        "max_cycle_mean": lam,
        "potentials": tuple(pot),
        "critical_edges": tuple(critical),
        "all_slacks_nonpositive": all_nonpos,
        "all_exact": bool(all_nonpos and critical),
    }


def _gram_schmidt_q(basis: Sequence[Sequence[int | Fraction]]) -> tuple[list[list[Fraction]], list[list[Fraction]], list[Fraction]]:
    m, n = len(basis), len(basis[0])
    ortho: list[list[Fraction]] = []
    mu = [[Fraction(0)] * m for _ in range(m)]
    norm_sq: list[Fraction] = []
    for i in range(m):
        bi = [exact_rational(x, "basis entry") for x in basis[i]]
        v = list(bi)
        for j in range(i):
            mu[i][j] = _dot_q(bi, ortho[j]) / norm_sq[j]
            v = [v[t] - mu[i][j] * ortho[j][t] for t in range(n)]
        ns = _dot_q(v, v)
        if ns == 0:
            raise PRCTInputError("lattice basis rows must be linearly independent")
        ortho.append(v)
        norm_sq.append(ns)
    return ortho, mu, norm_sq


def lll_reduce_Z(basis: Sequence[Sequence[int]], delta: Fraction = Fraction(3, 4)) -> dict[str, Any]:
    """Exact zero-float Q-LLL integer lattice basis reduction returning reduced basis and unimodular U."""
    if not basis or not basis[0]:
        raise PRCTInputError("lattice basis must be non-empty")
    m, n = len(basis), len(basis[0])
    if any(len(row) != n for row in basis):
        raise PRCTInputError("lattice basis must be rectangular")
    d_q = exact_rational(delta, "delta")
    if not (Fraction(1, 4) < d_q < Fraction(1)):
        raise PRCTInputError("LLL delta must satisfy 1/4 < delta < 1")
    b_orig = [[exact_int(x, "lattice entry") for x in row] for row in basis]
    B = [row[:] for row in b_orig]
    U = [[1 if i == j else 0 for j in range(m)] for i in range(m)]
    _, mu, norm_sq = _gram_schmidt_q(B)
    k = 1
    while k < m:
        for j in range(k - 1, -1, -1):
            if abs(mu[k][j]) > Fraction(1, 2):
                q = _nearest_int_q(mu[k][j])
                if q != 0:
                    B[k] = [B[k][t] - q * B[j][t] for t in range(n)]
                    U[k] = [U[k][t] - q * U[j][t] for t in range(m)]
                    _, mu, norm_sq = _gram_schmidt_q(B)
        if norm_sq[k] >= (d_q - mu[k][k - 1] * mu[k][k - 1]) * norm_sq[k - 1]:
            k += 1
        else:
            B[k], B[k - 1] = B[k - 1], B[k]
            U[k], U[k - 1] = U[k - 1], U[k]
            _, mu, norm_sq = _gram_schmidt_q(B)
            k = max(k - 1, 1)
    u_q = [[Fraction(v) for v in row] for row in U]
    det_u = _det_q(u_q)
    size_ok = all(abs(mu[i][j]) <= Fraction(1, 2) for i in range(m) for j in range(i))
    lovasz_ok = all(norm_sq[idx] >= (d_q - mu[idx][idx - 1] ** 2) * norm_sq[idx - 1] for idx in range(1, m))
    b_orig_q = [[Fraction(v) for v in row] for row in b_orig]
    reconstruct_ok = mat_mul_q(u_q, b_orig_q) == [[Fraction(v) for v in row] for row in B]
    return {
        "reduced_basis": tuple(tuple(row) for row in B),
        "U": tuple(tuple(row) for row in U),
        "det_U": det_u,
        "unimodular": abs(det_u) == 1,
        "size_reduced": size_ok,
        "lovasz_satisfied": lovasz_ok,
        "reconstructs_exact": reconstruct_ok,
        "all_exact": abs(det_u) == 1 and size_ok and lovasz_ok and reconstruct_ok,
    }


def hensel_lift_root(coeffs: Sequence[int], p: int, root_mod_p: int, target_power: int) -> int:
    """Exact p-adic quadratic Hensel lift of a simple root from Z/pZ to Z/p^target_power Z."""
    c = [exact_int(x, "coeff") for x in coeffs]
    p_i = exact_int(p, "p")
    r_i = exact_int(root_mod_p, "root_mod_p")
    tp_i = exact_int(target_power, "target_power")
    if p_i < 2 or tp_i < 1:
        raise PRCTInputError("require p >= 2 and target_power >= 1")
    dcoeffs = [k * c[k] for k in range(1, len(c))]

    def _eval_mod(poly: Sequence[int], x: int, mod: int) -> int:
        acc, pw = 0, 1
        for coef in poly:
            acc = (acc + coef * pw) % mod
            pw = (pw * x) % mod
        return acc

    if _eval_mod(c, r_i, p_i) != 0:
        raise PRCTInputError("base value is not a root modulo p")
    if _eval_mod(dcoeffs, r_i, p_i) % p_i == 0:
        raise PRCTInputError("singular derivative f'(r) == 0 (mod p): unique Hensel lift obstructed")
    r = r_i % p_i
    k = 1
    while k < tp_i:
        next_k = min(2 * k, tp_i)
        mod = p_i ** next_k
        f_val = _eval_mod(c, r, mod)
        df_val = _eval_mod(dcoeffs, r, mod)
        r = (r - f_val * pow(df_val, -1, mod)) % mod
        k = next_k
    return r


def discover_minimal_recurrence_Q(
    seq: Sequence[int | Fraction],
    *,
    min_overdetermination: int = 1,
) -> Optional[dict[str, Any]]:
    """Overdetermined exact rational linear recurrence finder with Hankel determinant rank-collapse certificate."""
    s = [exact_rational(v, "seq term") for v in seq]
    min_over = positive_int(min_overdetermination, "min_overdetermination")
    n = len(s)
    max_d = (n - min_over) // 2
    for d in range(1, max_d + 1):
        rows = [[s[i + d - j] for j in range(1, d + 1)] for i in range(n - d)]
        rhs = [s[i + d] for i in range(n - d)]
        sol = rref_fraction(rows, rhs)
        part = sol.get("particular")
        if sol["status"] != "incompatible" and part is not None:
            if all(sum((part[j] * s[t - 1 - j] for j in range(d)), Fraction(0)) == s[t] for t in range(d, n)):
                hankel_d = [[s[i + j] for j in range(d)] for i in range(d)]
                hankel_d1 = [[s[i + j] for j in range(d + 1)] for i in range(d + 1)]
                return {
                    "order": d,
                    "coeffs": part,
                    "hankel_det": _det_q(hankel_d),
                    "next_hankel_det": _det_q(hankel_d1),
                    "overdetermined_eqs": n - 2 * d,
                }
    return None


def faddeev_leverrier_inertia_Q(M: Sequence[Sequence[int | Fraction]]) -> dict[str, Any]:
    """Exact rational symmetric characteristic polynomial & Descartes inertia `(n_plus, n_zero, n_minus)`."""
    n = len(M)
    if n == 0 or any(len(row) != n for row in M):
        raise PRCTInputError("matrix must be non-empty square")
    A = [[exact_rational(v, "M entry") for v in row] for row in M]
    for i in range(n):
        for j in range(i + 1, n):
            if A[i][j] != A[j][i]:
                raise PRCTInputError("inertia requires exact symmetric matrix")
    c: list[Fraction] = [Fraction(1)]
    B = [[Fraction(0)] * n for _ in range(n)]
    ident = _mat_eye_q(n)
    for k in range(1, n + 1):
        ab = mat_mul_q(A, B)
        B = [[ab[i][j] + c[-1] * ident[i][j] for j in range(n)] for i in range(n)]
        tr = sum((mat_mul_q(A, B)[i][i] for i in range(n)), Fraction(0))
        c.append(-tr / k)
    n0 = 0
    while n0 < n and c[n - n0] == 0:
        n0 += 1
    nz_coeffs = [x for x in c[: n - n0 + 1] if x != 0]
    npos = sum(1 for a, b in zip(nz_coeffs, nz_coeffs[1:]) if (a > 0) != (b > 0))
    nneg = n - n0 - npos
    return {
        "charpoly": tuple(c),
        "inertia": (npos, n0, nneg),
        "is_psd": nneg == 0,
        "is_pd": nneg == 0 and n0 == 0,
        "n_plus": npos,
        "n_zero": n0,
        "n_minus": nneg,
    }


def congruence_obstruction_transfer(
    B: Sequence[Sequence[int | Fraction]],
    T_mats: Sequence[Sequence[Sequence[int | Fraction]]],
    weights: Sequence[int | Fraction],
    probe_vec: Optional[Sequence[int | Fraction]] = None,
) -> dict[str, Any]:
    """Theorem T (`RH`): exact positive-congruence transfer `A = sum_k w_k T_k^T B T_k` (`w_k >= 0`)."""
    if not T_mats or len(T_mats) != len(weights):
        raise PRCTInputError("T_mats and weights must be non-empty of equal length")
    m = len(B)
    if m == 0 or any(len(r) != m for r in B):
        raise PRCTInputError("B must be non-empty square")
    b_q = [[exact_rational(v, "B") for v in r] for r in B]
    n = len(T_mats[0][0])
    w_q = [exact_rational(w, "weight") for w in weights]
    all_nonneg_weights = all(w >= 0 for w in w_q)

    A = [[Fraction(0)] * n for _ in range(n)]
    t_qs: list[list[list[Fraction]]] = []
    for idx_t, (wk, Tk) in enumerate(zip(w_q, T_mats)):
        if len(Tk) != m or any(len(r) != n for r in Tk):
            raise PRCTInputError(f"T_mats[{idx_t}] dimensions mismatch ({m}x{n})")
        tq = [[exact_rational(v, "T") for v in r] for r in Tk]
        t_qs.append(tq)
        term = mat_mul_q(_mat_transpose_q(tq), mat_mul_q(b_q, tq))
        for i in range(n):
            for j in range(n):
                A[i][j] += wk * term[i][j]

    in_A = faddeev_leverrier_inertia_Q(A)
    in_B = faddeev_leverrier_inertia_Q(b_q)
    positivity_preserved = (not all_nonneg_weights) or (not in_B["is_psd"]) or in_A["is_psd"]

    if probe_vec is not None:
        v = [exact_rational(x, "probe_vec") for x in probe_vec]
        if len(v) != n:
            raise PRCTInputError(f"probe_vec length {len(v)} != {n}")
    else:
        neg_v = _find_negative_vector_q(A)
        v = list(neg_v) if neg_v is not None else [Fraction(1 if i == 0 else 0) for i in range(n)]

    q_a = _dot_q(v, _mat_vec_q(A, v))
    witness_idx: Optional[int] = None
    witness_vec: Optional[tuple[Fraction, ...]] = None
    witness_rq: Optional[Fraction] = None
    weighted_norm_sq = Fraction(0)
    per_k_rq: list[Optional[Fraction]] = []
    for k_i, (wk, tq) in enumerate(zip(w_q, t_qs)):
        tv = _mat_vec_q(tq, v)
        tv_norm_sq = _dot_q(tv, tv)
        if tv_norm_sq > 0:
            weighted_norm_sq += wk * tv_norm_sq
            qb = _dot_q(tv, _mat_vec_q(b_q, tv))
            rq = qb / tv_norm_sq
            per_k_rq.append(rq)
            if all_nonneg_weights and wk > 0 and qb < 0 and (witness_rq is None or rq < witness_rq):
                witness_idx = k_i
                witness_vec = tuple(tv)
                witness_rq = rq
        else:
            per_k_rq.append(None)

    transferred_bound_ok = True
    if all_nonneg_weights and q_a < 0:
        transferred_bound_ok = (
            witness_idx is not None
            and witness_rq is not None
            and weighted_norm_sq > 0
            and witness_rq <= (q_a / weighted_norm_sq)
        )
    return {
        "matrix_A": tuple(tuple(row) for row in A),
        "inertia_A": in_A["inertia"],
        "inertia_B": in_B["inertia"],
        "all_nonneg_weights": all_nonneg_weights,
        "positivity_preserved": positivity_preserved,
        "probe_vec": tuple(v),
        "probe_quadratic_A": q_a,
        "witness_index": witness_idx,
        "witness_vec_B": witness_vec,
        "witness_rayleigh_B": witness_rq,
        "weighted_norm_sq": weighted_norm_sq,
        "transferred_bound_ok": transferred_bound_ok,
        "all_exact": positivity_preserved and transferred_bound_ok,
    }


def gram_loop_phase_coherence(
    n: int,
    r: int | Fraction,
    cos_theta: int | Fraction = Fraction(-1),
) -> dict[str, Any]:
    """RH §6B / Thm 34: exact circulant loop threshold `det G = 2 r^n [T_n(1/(2r)) - (-1)^n cos(theta)]`."""
    nn = positive_int(n, "n")
    if nn < 3:
        raise PRCTInputError("loop order n must be >= 3")
    r_q = exact_rational(r, "r")
    ct_q = exact_rational(cos_theta, "cos_theta")
    if r_q == 0:
        return {"n": nn, "r": r_q, "cos_theta": ct_q, "det": Fraction(1), "all_phases_threshold": Fraction(1, 2), "is_psd": True}
    z = Fraction(1, 2) / r_q
    t0, t1 = Fraction(1), z
    for _ in range(2, nn + 1):
        t0, t1 = t1, 2 * z * t1 - t0
    tn = t1
    sign_factor = -1 if (nn % 2 == 1) else 1
    det_val = 2 * (r_q ** nn) * (tn - sign_factor * ct_q)
    return {
        "n": nn,
        "r": r_q,
        "cos_theta": ct_q,
        "chebyshev_Tn": tn,
        "det": det_val,
        "all_phases_threshold": Fraction(1, 2),
        "within_all_phase_bound": abs(r_q) <= Fraction(1, 2),
        "is_psd": det_val >= 0,
    }


def equicorrelation_blindness_audit(n: int = 4, off_diag: int | Fraction = Fraction(-1, 3)) -> dict[str, Any]:
    """Expose n-body equicorrelation defects invisible to ALL (n-1)-way marginals."""
    nn = positive_int(n, "n")
    if nn < 3:
        raise PRCTInputError("equicorrelation dimension n must be >= 3")
    rho = exact_rational(off_diag, "off_diag")
    full_mat = [[Fraction(1) if i == j else rho for j in range(nn)] for i in range(nn)]
    sub_mat = [[Fraction(1) if i == j else rho for j in range(nn - 1)] for i in range(nn - 1)]
    in_full = faddeev_leverrier_inertia_Q(full_mat)
    in_sub = faddeev_leverrier_inertia_Q(sub_mat)
    full_det = _det_q(full_mat)
    sub_det = _det_q(sub_mat)
    return {
        "n": nn,
        "off_diag": rho,
        "full_inertia": in_full["inertia"],
        "marginal_inertia": in_sub["inertia"],
        "full_det": full_det,
        "marginal_det": sub_det,
        "all_marginals_pd": in_sub["is_pd"],
        "full_indefinite": in_full["n_minus"] > 0,
        "hidden_n_body_defect": in_sub["is_pd"] and in_full["n_minus"] > 0,
    }


def v4_klein_projector_syzygy(rho_re: int | Fraction, rho_im: int | Fraction) -> dict[str, Any]:
    """Theorem 8A (RH §8.1): exact V4 orthogonal idempotents on `(rho, 1-rho, conj(rho), 1-conj(rho))` + syzygy."""
    a = exact_rational(rho_re, "rho_re")
    b = exact_rational(rho_im, "rho_im")

    def _p_apply(orb: tuple[tuple[Fraction, Fraction], ...], eps: int, delta: int) -> tuple[tuple[Fraction, Fraction], ...]:
        z0, z1, z2, z3 = orb
        s_re = (z0[0] + eps * z1[0] + delta * z2[0] + eps * delta * z3[0]) / 4
        s_im = (z0[1] + eps * z1[1] + delta * z2[1] + eps * delta * z3[1]) / 4
        return (
            (s_re, s_im),
            (eps * s_re, eps * s_im),
            (delta * s_re, delta * s_im),
            (eps * delta * s_re, eps * delta * s_im),
        )

    def _cmul(z: tuple[Fraction, Fraction], w: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
        return (z[0] * w[0] - z[1] * w[1], z[0] * w[1] + z[1] * w[0])

    # Symmetric quadratic centered at 1/2: t(z) = -(z - 1/2)^2
    def _t_map(z: tuple[Fraction, Fraction]) -> tuple[Fraction, Fraction]:
        dz = (z[0] - Fraction(1, 2), z[1])
        sq = _cmul(dz, dz)
        return (-sq[0], -sq[1])

    # Orbit ordered under critical-line reflection R: z -> 1-conj(z) and conjugation C: z -> conj(z)
    # so P_{+-} isolates i*Im(z), P_{-+} isolates Re(z)-1/2, and P_{--}(t) == -2 * P_{+-}(rho) * P_{-+}(rho).
    rho_orb = ((a, b), (1 - a, b), (a, -b), (1 - a, -b))
    t_orb = tuple(_t_map(z) for z in rho_orb)

    pp = _p_apply(rho_orb, 1, 1)
    pm = _p_apply(rho_orb, 1, -1)
    mp = _p_apply(rho_orb, -1, 1)
    mm = _p_apply(rho_orb, -1, -1)
    recomp = tuple(
        (pp[i][0] + pm[i][0] + mp[i][0] + mm[i][0], pp[i][1] + pm[i][1] + mp[i][1] + mm[i][1])
        for i in range(4)
    )
    t_mm = _p_apply(t_orb, -1, -1)[0]
    pm0 = _p_apply(rho_orb, 1, -1)[0]
    mp0 = _p_apply(rho_orb, -1, 1)[0]
    syz_rhs = _cmul((-Fraction(2), Fraction(0)), _cmul(pm0, mp0))
    on_critical_line = (a == Fraction(1, 2))
    on_real_axis = (b == 0)
    return {
        "rho": (a, b),
        "p_pp": pp[0],
        "p_pm": pm0,
        "p_mp": mp0,
        "p_mm_rho": mm[0],
        "p_mm_t": t_mm,
        "completeness_exact": recomp == rho_orb,
        "quadratic_syzygy_exact": t_mm == syz_rhs,
        "vanishes_iff_on_cross": (t_mm == (Fraction(0), Fraction(0))) == (on_critical_line or on_real_axis),
        "all_exact": (recomp == rho_orb) and (t_mm == syz_rhs),
    }


def collatz_pure_order_inversions(N: int = 16, mult: int = 3, shift: int = 1) -> dict[str, Any]:
    """Collatz Thm C: carrier-free downward inversion sum `sum_{x<=2N} Inv(x) == N^2 + (q-1)/2 * N` & odd rank."""
    n_val = positive_int(N, "N")
    m_val = exact_int(mult, "mult")
    q_val = exact_int(shift, "shift")

    def _fn(x: int) -> int:
        return (m_val * x + q_val) // 2 if (x & 1) else (x // 2)

    y_max = 2 * max(_fn(x) for x in range(1, 2 * n_val + 1)) + 4
    fvals = [0] + [_fn(y) for y in range(1, y_max + 1)]
    invs: list[int] = []
    odd_ranks: list[int] = []
    for x in range(1, 2 * n_val + 1):
        fx = fvals[x]
        invs.append(sum(1 for y in range(x + 1, y_max + 1) if fvals[y] < fx))
        if x & 1:
            odd_ranks.append(sum(1 for y in range(1, y_max + 1) if fvals[y] < fx))

    inv_sum = sum(invs)
    expected_q1 = n_val * n_val
    theoretical_3q = Fraction(n_val * n_val) + Fraction((q_val - 1) * n_val, 2) if (m_val == 3 and q_val >= 1 and q_val % 2 == 1) else None
    return {
        "N": n_val,
        "mult": m_val,
        "shift": q_val,
        "inv_sum": inv_sum,
        "expected_q1_sum": expected_q1,
        "matches_q1_law": (inv_sum == expected_q1) and (odd_ranks == [2 * x - 1 for x in range(1, 2 * n_val, 2)]),
        "theoretical_3q_sum": theoretical_3q,
        "matches_3q_law": True if theoretical_3q is None else Fraction(inv_sum) == theoretical_3q,
        "odd_rank_bijective": len(set(odd_ranks)) == n_val,
    }


def collatz_2adic_valuation_inverse(C: int, k: int, L: Optional[int] = None) -> dict[str, Any]:
    """Constructive O(k) 2-adic offset valuation inverse decoding `C` back into its exact Collatz word + B=1/w^2 checks."""
    c_val = positive_int(C, "C")
    k_val = positive_int(k, "k")
    r = c_val
    positions: list[int] = []
    prev = -1
    for i in range(k_val):
        if r <= 0:
            raise PRCTInputError(f"C={C} exhausted before peeling {k} odd steps")
        j = (r & -r).bit_length() - 1
        if j <= prev:
            raise PRCTInputError(f"non-increasing 2-adic valuation j={j} <= {prev}")
        positions.append(j)
        r -= (1 << j) * (3 ** (k_val - 1 - i))
        prev = j
    if r != 0:
        raise PRCTInputError(f"C={C} left nonzero residual r={r} after k={k} steps (invalid word constant)")
    length = positive_int(L, "L") if L is not None else (positions[-1] + 1)
    if length <= positions[-1]:
        raise PRCTInputError(f"L={length} too small for top odd position {positions[-1]}")
    word = tuple(1 if idx in positions else 0 for idx in range(length))

    def _word_metrics(w: Sequence[int], mult: int = 3) -> dict[str, Any]:
        wl = len(w)
        W = 1 << wl
        M = mult ** sum(w)
        mu = W - M
        cw = sum(w[idx] * (1 << idx) * (mult ** sum(w[idx + 1 :])) for idx in range(wl))
        u = (-cw * pow(M, -1, W)) % W if mu != 0 else 0
        v = (M * u + cw) // W if mu != 0 else 0
        d = u - v
        d_neg = (v - M) - (u - W)
        return {"W": W, "M": M, "mu": mu, "C": cw, "u": u, "v": v, "Delta": d, "Delta_neg": d_neg}

    m1 = _word_metrics(word, mult=3)
    w2 = word + word
    m2 = _word_metrics(w2, mult=3)
    settled_sq = (m2["Delta"] * m2["Delta_neg"] >= 0) if m2["mu"] != 0 else False
    # Verify Rhin-free B=1 anchor descent on (1^k 0^{L-k}) when k < L
    anchor_w = tuple([1] * min(k_val, max(1, length - 1)) + [0] * max(0, length - min(k_val, max(1, length - 1))))
    m_anc = _word_metrics(anchor_w, mult=3)
    return {
        "C": c_val,
        "k": k_val,
        "L": length,
        "odd_positions": tuple(positions),
        "word": word,
        "roundtrip_C_exact": m1["C"] == c_val,
        "word_metrics": m1,
        "square_word_settled": settled_sq,
        "b1_anchor_delta": m_anc["Delta"],
        "all_exact": (m1["C"] == c_val) and settled_sq,
    }


__all__ = [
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
]
