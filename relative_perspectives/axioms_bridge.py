"""AXIOMS Bridges — Exact Z/Q Engines from Faces XIII, XIV, and Lattice Torsion.

Pure Python 3.9+ standard library (`dependencies = []`, zero float in exact paths):
  * `CertifiedInterval` & `CertifiedCompletionEngine` (Face XIII exact `[lo, hi]` over `Q`,
    irrational brackets `sqrt`, `pi`, `exp`, `ln`, `log2`, `archimedean_truncation_audit`)
  * `smith_normal_form_Z` & `solve_diophantine_Z` (unimodular `U * A * V == D` over `Z`,
    exposing integral torsion invisible to rational Gaussian elimination)
  * `InformationAndCausationEngine` (Face XIV Kraft-McMillan prefix budgets, exact `chi^2`
    and interval-certified Shannon mutual information, Data Processing Inequality, and
    discrete backdoor `do`-calculus causal intervention separation)
  * `scope_enlargement_audit` (`K -> K'` guard separating invariant laws from colliding aliases)
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Iterable, Mapping, Sequence

from ._core import (
    PRCTInputError,
    _det_q,
    exact_int,
    exact_rational,
    typed_reading_key,
)


class _VoidType:
    """Typed structural absence (`VOID`); never equal to `None`, `0`, or `False`."""

    __slots__ = ()

    def __repr__(self) -> str:
        return "VOID"


VOID = _VoidType()


@dataclass(frozen=True)
class AtLeast:
    """Typed one-sided lower bound (`>= bound`) in exact `Fraction`; never equates in N'T."""

    bound: Fraction

    def __init__(self, bound: int | Fraction) -> None:
        object.__setattr__(self, "bound", _strict_q(bound))

    def __repr__(self) -> str:
        return f"AtLeast({self.bound})"


@dataclass(frozen=True)
class AtMost:
    """Typed one-sided upper bound (`<= bound`) in exact `Fraction`; never equates in N'T."""

    bound: Fraction

    def __init__(self, bound: int | Fraction) -> None:
        object.__setattr__(self, "bound", _strict_q(bound))

    def __repr__(self) -> str:
        return f"AtMost({self.bound})"


def _strict_q(val: Any, label: str = "exact_rational") -> Fraction:
    """Coerce `int` or `Fraction` to `Fraction`, strictly rejecting `bool`, `float`, `complex`."""
    return exact_rational(val, label=label)


def _round_div_z(a: int, b: int) -> int:
    """Exact nearest-integer quotient using integer arithmetic only."""
    if b == 0:
        raise PRCTInputError("division by zero in _round_div_z")
    if b < 0:
        a, b = -a, -b
    q, r = divmod(a, b)
    if 2 * r > b:
        q += 1
    return q


def _matmul_z(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> list[list[int]]:
    """Exact integer matrix multiplication."""
    if not A or not B:
        return [[] for _ in A]
    cols = len(B[0])
    inner = len(B)
    return [
        [sum(A[i][k] * B[k][j] for k in range(inner)) for j in range(cols)]
        for i in range(len(A))
    ]


def _bridge_typed_key(val: Any) -> Any:
    """Typed equality lifting `VOID`, `AtLeast`, `AtMost` alongside PRCT `typed_reading_key`."""
    if val is VOID:
        return ("VOID",)
    if isinstance(val, AtLeast):
        return ("AtLeast", val.bound.numerator, val.bound.denominator)
    if isinstance(val, AtMost):
        return ("AtMost", val.bound.numerator, val.bound.denominator)
    return typed_reading_key(val)


def _is_non_equating_cell(val: Any) -> bool:
    return val is VOID or isinstance(val, (AtLeast, AtMost))


class CertifiedInterval:
    """Exact zero-float rational enclosure `[lo, hi]` (open or closed endpoints) over `Q`."""

    __slots__ = ("lo", "hi", "closed_lo", "closed_hi")

    def __init__(
        self,
        lo: int | Fraction,
        hi: int | Fraction,
        closed_lo: bool = True,
        closed_hi: bool = True,
    ) -> None:
        self.lo = _strict_q(lo, "lo")
        self.hi = _strict_q(hi, "hi")
        self.closed_lo = bool(closed_lo)
        self.closed_hi = bool(closed_hi)
        if self.lo > self.hi:
            raise PRCTInputError(f"invalid CertifiedInterval: lo={self.lo} > hi={self.hi}")
        if self.lo == self.hi and not (self.closed_lo and self.closed_hi):
            raise PRCTInputError("degenerate single-point interval must have closed endpoints")

    @property
    def width(self) -> Fraction:
        return self.hi - self.lo

    @property
    def midpoint(self) -> Fraction:
        return (self.lo + self.hi) / Fraction(2)

    def contains(self, x: int | Fraction) -> bool:
        xq = _strict_q(x, "x")
        ok_lo = (xq >= self.lo) if self.closed_lo else (xq > self.lo)
        ok_hi = (xq <= self.hi) if self.closed_hi else (xq < self.hi)
        return ok_lo and ok_hi

    def intersects(self, other: CertifiedInterval) -> bool:
        hi_lt = (self.hi < other.lo) or (
            self.hi == other.lo and not (self.closed_hi and other.closed_lo)
        )
        lo_gt = (self.lo > other.hi) or (
            self.lo == other.hi and not (self.closed_lo and other.closed_hi)
        )
        return (not hi_lt) and (not lo_gt)

    def strictly_greater_than(self, other: CertifiedInterval | int | Fraction) -> bool:
        o = other if isinstance(other, CertifiedInterval) else CertifiedInterval(other, other)
        return self.lo > o.hi or (
            self.lo == o.hi and not (self.closed_lo and o.closed_hi)
        )

    def strictly_less_than(self, other: CertifiedInterval | int | Fraction) -> bool:
        o = other if isinstance(other, CertifiedInterval) else CertifiedInterval(other, other)
        return o.strictly_greater_than(self)

    def bisect(self) -> tuple[CertifiedInterval, CertifiedInterval]:
        mid = self.midpoint
        return (
            CertifiedInterval(self.lo, mid, self.closed_lo, True),
            CertifiedInterval(mid, self.hi, True, self.closed_hi),
        )

    def sign_status(self) -> str:
        if self.lo == 0 and self.hi == 0:
            return "ZERO"
        if self.lo > 0 or (self.lo == 0 and not self.closed_lo):
            return "POSITIVE"
        if self.hi < 0 or (self.hi == 0 and not self.closed_hi):
            return "NEGATIVE"
        return "AMBIGUOUS"

    def to_dict(self) -> dict[str, Any]:
        return {
            "lo": self.lo,
            "hi": self.hi,
            "width": self.width,
            "closed_lo": self.closed_lo,
            "closed_hi": self.closed_hi,
            "sign_status": self.sign_status(),
        }

    def __neg__(self) -> CertifiedInterval:
        return CertifiedInterval(-self.hi, -self.lo, self.closed_hi, self.closed_lo)

    def __add__(self, other: CertifiedInterval | int | Fraction) -> CertifiedInterval:
        o = other if isinstance(other, CertifiedInterval) else CertifiedInterval(other, other)
        return CertifiedInterval(
            self.lo + o.lo,
            self.hi + o.hi,
            self.closed_lo and o.closed_lo,
            self.closed_hi and o.closed_hi,
        )

    def __sub__(self, other: CertifiedInterval | int | Fraction) -> CertifiedInterval:
        o = other if isinstance(other, CertifiedInterval) else CertifiedInterval(other, other)
        return self + (-o)

    def __mul__(self, other: CertifiedInterval | int | Fraction) -> CertifiedInterval:
        o = other if isinstance(other, CertifiedInterval) else CertifiedInterval(other, other)
        prods = [
            (
                self.lo * o.lo,
                (self.closed_lo and o.closed_lo)
                or (self.lo == 0 and self.closed_lo)
                or (o.lo == 0 and o.closed_lo),
            ),
            (
                self.lo * o.hi,
                (self.closed_lo and o.closed_hi)
                or (self.lo == 0 and self.closed_lo)
                or (o.hi == 0 and o.closed_hi),
            ),
            (
                self.hi * o.lo,
                (self.closed_hi and o.closed_lo)
                or (self.hi == 0 and self.closed_hi)
                or (o.lo == 0 and o.closed_lo),
            ),
            (
                self.hi * o.hi,
                (self.closed_hi and o.closed_hi)
                or (self.hi == 0 and self.closed_hi)
                or (o.hi == 0 and o.closed_hi),
            ),
        ]
        min_v = min(v for v, _ in prods)
        max_v = max(v for v, _ in prods)
        c_lo = any(c for v, c in prods if v == min_v)
        c_hi = any(c for v, c in prods if v == max_v)
        return CertifiedInterval(min_v, max_v, c_lo, c_hi)

    def __truediv__(self, other: CertifiedInterval | int | Fraction) -> CertifiedInterval:
        o = other if isinstance(other, CertifiedInterval) else CertifiedInterval(other, other)
        if o.contains(Fraction(0)):
            raise ZeroDivisionError(f"interval division undefined when denominator {o!r} contains 0")
        inv_o = CertifiedInterval(Fraction(1) / o.hi, Fraction(1) / o.lo, o.closed_hi, o.closed_lo)
        return self * inv_o

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, CertifiedInterval):
            return False
        return (
            self.lo == other.lo
            and self.hi == other.hi
            and self.closed_lo == other.closed_lo
            and self.closed_hi == other.closed_hi
        )

    def __hash__(self) -> int:
        return hash((self.lo, self.hi, self.closed_lo, self.closed_hi))

    def __repr__(self) -> str:
        lb = "[" if self.closed_lo else "("
        rb = "]" if self.closed_hi else ")"
        return f"CertifiedInterval{lb}{self.lo}, {self.hi}{rb}"


class CertifiedCompletionEngine:
    """Face XIII Engine: zero-float Archimedean certified completions & truncation-boundary audits."""

    @staticmethod
    def sqrt_bracket(radicand: int | Fraction, steps: int = 24) -> CertifiedInterval:
        r = _strict_q(radicand, "radicand")
        if r < 0:
            raise PRCTInputError("radicand must be >= 0 for real square root")
        if r == 0:
            return CertifiedInterval(0, 0)
        lo = Fraction(0)
        hi = Fraction(1) if r < 1 else r
        n_steps = exact_int(steps, "steps")
        for _ in range(n_steps):
            mid = (lo + hi) / Fraction(2)
            if mid * mid <= r:
                lo = mid
            else:
                hi = mid
        return CertifiedInterval(lo, hi)

    @staticmethod
    def pi_machin_bracket(terms: int = 8) -> CertifiedInterval:
        """Machin-formula certified enclosure pi = 16*arctan(1/5) - 4*arctan(1/239)."""
        n = exact_int(terms, "terms")
        if n < 2:
            raise PRCTInputError("terms must be >= 2")

        def _atan_recip(k: int) -> CertifiedInterval:
            s1 = Fraction(0)
            k2 = k * k
            pow_k = Fraction(1, k)
            for j in range(n):
                term = pow_k / Fraction(2 * j + 1)
                s1 = s1 + term if (j & 1) == 0 else s1 - term
                pow_k /= Fraction(k2)
            term_next = pow_k / Fraction(2 * n + 1)
            s2 = s1 + term_next if (n & 1) == 0 else s1 - term_next
            lo, hi = (s1, s2) if s1 <= s2 else (s2, s1)
            return CertifiedInterval(lo, hi)

        return (CertifiedInterval(16, 16) * _atan_recip(5)) - (CertifiedInterval(4, 4) * _atan_recip(239))

    @staticmethod
    def _ln_from_gt1_bracket(m: Fraction, terms: int = 14) -> CertifiedInterval:
        if m == 1:
            return CertifiedInterval(0, 0)
        y = (m - Fraction(1)) / (m + Fraction(1))
        y2 = y * y
        t = exact_int(terms, "terms")
        s = Fraction(0)
        ypow = y
        for j in range(t):
            s += ypow / Fraction(2 * j + 1)
            ypow *= y2
        s *= Fraction(2)
        rem = (Fraction(2) * ypow) / (Fraction(2 * t + 1) * (Fraction(1) - y2))
        return CertifiedInterval(s, s + rem)

    @classmethod
    def exp_and_log_bracket(cls, x: int | Fraction, u: int | Fraction, terms: int = 12) -> dict[str, Any]:
        """Exact certified brackets for exp(x) and ln(1 + u) with |u| <= 1/2."""
        xq = _strict_q(x, "x")
        uq = _strict_q(u, "u")
        if uq < Fraction(-1, 2) or uq > Fraction(1, 2):
            raise PRCTInputError("u must lie in [-1/2, 1/2] for certified ln(1 + u)")
        t = exact_int(terms, "terms")
        if t < 2:
            raise PRCTInputError("terms must be >= 2")

        if xq == 0:
            exp_iv = CertifiedInterval(1, 1)
        else:
            r = xq
            k = 0
            while abs(r) > Fraction(1, 2):
                r /= Fraction(2)
                k += 1
            n_even = t if (t & 1) == 0 else (t + 1)
            s_cur = Fraction(0)
            term = Fraction(1)
            for j in range(n_even):
                s_cur += term
                term = term * r / Fraction(j + 1)
            if r > 0:
                exp_r = CertifiedInterval(s_cur, s_cur + Fraction(2) * term)
            else:
                s_next = s_cur + term
                lo, hi = (s_cur, s_next) if s_cur <= s_next else (s_next, s_cur)
                exp_r = CertifiedInterval(lo, hi)
            exp_iv = exp_r
            for _ in range(k):
                exp_iv = exp_iv * exp_iv

        if uq == 0:
            ln_iv = CertifiedInterval(0, 0)
        elif uq > 0:
            s1 = Fraction(0)
            upow = uq
            for j in range(1, t + 1):
                term = upow / Fraction(j)
                s1 = s1 + term if (j & 1) == 1 else s1 - term
                upow *= uq
            s2 = s1 + (upow / Fraction(t + 1) if ((t + 1) & 1) == 1 else -(upow / Fraction(t + 1)))
            lo, hi = (s1, s2) if s1 <= s2 else (s2, s1)
            ln_iv = CertifiedInterval(lo, hi)
        else:
            au = -uq
            s_hi = Fraction(0)
            apow = au
            for j in range(1, t + 1):
                s_hi -= apow / Fraction(j)
                apow *= au
            rem_mag = apow / (Fraction(t + 1) * (Fraction(1) - au))
            ln_iv = CertifiedInterval(s_hi - rem_mag, s_hi)

        return {"exp": exp_iv, "ln1p": ln_iv}

    @classmethod
    def log2_bracket(cls, val: int | Fraction, terms: int = 12) -> CertifiedInterval:
        v = _strict_q(val, "val")
        if v <= 0:
            raise PRCTInputError("log2 argument must be strictly positive")
        k = 0
        m = v
        while m >= Fraction(2):
            m /= Fraction(2)
            k += 1
        while m < Fraction(1):
            m *= Fraction(2)
            k -= 1
        ln2 = cls._ln_from_gt1_bracket(Fraction(2), terms=terms)
        lnm = cls._ln_from_gt1_bracket(m, terms=terms)
        return CertifiedInterval(k, k) + (lnm / ln2)

    @staticmethod
    def archimedean_truncation_audit(
        partial_sum: int | Fraction,
        remainder_bound: int | Fraction,
        threshold: int | Fraction,
    ) -> dict[str, Any]:
        """Audit whether `[S - R, S + R]` certifies strict comparison against `threshold`."""
        s = _strict_q(partial_sum, "partial_sum")
        r = _strict_q(remainder_bound, "remainder_bound")
        th = _strict_q(threshold, "threshold")
        if r < 0:
            raise PRCTInputError("remainder_bound must be >= 0")
        iv = CertifiedInterval(s - r, s + r)
        diff = iv - CertifiedInterval(th, th)
        status = diff.sign_status()
        uncertified = status == "AMBIGUOUS"
        return {
            "enclosure": iv,
            "threshold": th,
            "separation_status": status,
            "certified_strict": not uncertified,
            "naive_truncation_claims_above": s > th,
            "truncation_misleads": uncertified,
        }

    @classmethod
    def verify_certified_interval_failing_twin(cls) -> dict[str, Any]:
        """Positive + failing twin: point truncation flips above threshold while tail permits negative."""
        certified = cls.archimedean_truncation_audit(
            partial_sum=Fraction(5, 4),
            remainder_bound=Fraction(1, 8),
            threshold=Fraction(1),
        )
        failing_twin = cls.archimedean_truncation_audit(
            partial_sum=Fraction(1001, 1000),
            remainder_bound=Fraction(1, 100),
            threshold=Fraction(1),
        )
        ok = (
            certified["separation_status"] == "POSITIVE"
            and certified["certified_strict"] is True
            and failing_twin["separation_status"] == "AMBIGUOUS"
            and failing_twin["naive_truncation_claims_above"] is True
            and failing_twin["truncation_misleads"] is True
        )
        if not ok:
            raise PRCTInputError("certified interval failing-twin audit failed")
        return {
            "certified_case": certified,
            "failing_twin_ambiguity": failing_twin,
            "separates_sound_from_truncated": ok,
        }


def smith_normal_form_Z(A: Sequence[Sequence[int]]) -> dict[str, Any]:
    """Exact unimodular Smith Normal Form `U * A * V == D` over `Z`, exposing torsion invisible over `Q`."""
    r = len(A)
    c = len(A[0]) if r > 0 else 0
    if any(len(row) != c for row in A):
        raise PRCTInputError("input matrix must be rectangular (non-ragged rows)")
    M = [[exact_int(A[i][j], f"A[{i}][{j}]") for j in range(c)] for i in range(r)]
    U = [[1 if i == j else 0 for j in range(r)] for i in range(r)]
    V = [[1 if i == j else 0 for j in range(c)] for i in range(c)]

    def swap_rows(i1: int, i2: int) -> None:
        if i1 != i2:
            M[i1], M[i2] = M[i2], M[i1]
            U[i1], U[i2] = U[i2], U[i1]

    def swap_cols(j1: int, j2: int) -> None:
        if j1 != j2:
            for row in M:
                row[j1], row[j2] = row[j2], row[j1]
            for row in V:
                row[j1], row[j2] = row[j2], row[j1]

    def add_row(dst: int, src: int, mult: int) -> None:
        if mult == 0:
            return
        for j in range(c):
            M[dst][j] += mult * M[src][j]
        for j in range(r):
            U[dst][j] += mult * U[src][j]

    def add_col(dst: int, src: int, mult: int) -> None:
        if mult == 0:
            return
        for i in range(r):
            M[i][dst] += mult * M[i][src]
        for i in range(c):
            V[i][dst] += mult * V[i][src]

    def neg_row(i0: int) -> None:
        for j in range(c):
            M[i0][j] = -M[i0][j]
        for j in range(r):
            U[i0][j] = -U[i0][j]

    s = 0
    lim = min(r, c)
    while s < lim:
        best_pos: tuple[int, int] | None = None
        best_abs = 0
        for i in range(s, r):
            for j in range(s, c):
                v = abs(M[i][j])
                if v > 0 and (best_pos is None or v < best_abs):
                    best_abs = v
                    best_pos = (i, j)
        if best_pos is None:
            break
        swap_rows(s, best_pos[0])
        swap_cols(s, best_pos[1])

        while True:
            min_i, min_v = -1, 0
            for i in range(s + 1, r):
                if M[i][s] != 0:
                    q = _round_div_z(M[i][s], M[s][s])
                    add_row(i, s, -q)
                    av = abs(M[i][s])
                    if av > 0 and (min_i == -1 or av < min_v):
                        min_i, min_v = i, av
            if min_i != -1:
                swap_rows(s, min_i)
                continue
            min_j, min_v = -1, 0
            for j in range(s + 1, c):
                if M[s][j] != 0:
                    q = _round_div_z(M[s][j], M[s][s])
                    add_col(j, s, -q)
                    av = abs(M[s][j])
                    if av > 0 and (min_j == -1 or av < min_v):
                        min_j, min_v = j, av
            if min_j != -1:
                swap_cols(s, min_j)
                continue
            piv = M[s][s]
            bad_i = -1
            for i in range(s + 1, r):
                for j in range(s + 1, c):
                    if M[i][j] % piv != 0:
                        bad_i = i
                        break
                if bad_i != -1:
                    break
            if bad_i != -1:
                add_row(s, bad_i, 1)
                continue
            break

        if M[s][s] < 0:
            neg_row(s)
        s += 1

    inv_factors = tuple(M[i][i] for i in range(s))
    torsion = tuple(d for d in inv_factors if d > 1)
    A_int = [[exact_int(A[i][j], f"A[{i}][{j}]") for j in range(c)] for i in range(r)]
    uav = _matmul_z(_matmul_z(U, A_int), V) if (r > 0 and c > 0) else [[] for _ in range(r)]
    div_ok = all(inv_factors[i + 1] % inv_factors[i] == 0 for i in range(len(inv_factors) - 1))
    unim_u = True if r == 0 else (abs(_det_q([[Fraction(v) for v in row] for row in U])) == 1)
    unim_v = True if c == 0 else (abs(_det_q([[Fraction(v) for v in row] for row in V])) == 1)
    kernel_basis = tuple(tuple(V[row][col] for row in range(c)) for col in range(s, c))
    return {
        "D": tuple(tuple(row) for row in M),
        "U": tuple(tuple(row) for row in U),
        "V": tuple(tuple(row) for row in V),
        "rank": s,
        "invariant_factors": inv_factors,
        "torsion_factors": torsion,
        "free_cokernel_rank": r - s,
        "kernel_basis_Z": kernel_basis,
        "divisibility_chain_exact": div_ok,
        "uav_equals_d": uav == M,
        "unimodular_ok": unim_u and unim_v,
    }


def solve_diophantine_Z(A: Sequence[Sequence[int]], b: Sequence[int]) -> dict[str, Any]:
    """Solve `A * x == b` over `Z`, separating `Q`-solvable systems blocked by finite torsion."""
    r = len(A)
    c = len(A[0]) if r > 0 else 0
    b_int = [exact_int(v, f"b[{idx}]") for idx, v in enumerate(b)]
    if len(b_int) != r:
        raise PRCTInputError("right-hand side length must match matrix row count")
    snf = smith_normal_form_Z(A)
    U, V, D, k = snf["U"], snf["V"], snf["D"], snf["rank"]
    rhs = [sum(U[i][j] * b_int[j] for j in range(r)) for i in range(r)]
    for i in range(k, r):
        if rhs[i] != 0:
            return {
                "solvable": False,
                "obstruction_kind": "RANK_INCONSISTENT",
                "obstruction_vector": U[i],
                "obstruction_value": rhs[i],
                "torsion_modulus": 0,
                "snf": snf,
            }
    for i in range(k):
        if rhs[i] % D[i][i] != 0:
            return {
                "solvable": False,
                "obstruction_kind": "INTEGRAL_TORSION_OBSTRUCTION",
                "obstruction_vector": U[i],
                "obstruction_value": rhs[i],
                "torsion_modulus": D[i][i],
                "snf": snf,
            }
    y = [rhs[i] // D[i][i] if i < k else 0 for i in range(c)]
    x = [sum(V[j][t] * y[t] for t in range(c)) for j in range(c)]
    A_int = [[exact_int(A[i][j], f"A[{i}][{j}]") for j in range(c)] for i in range(r)]
    verified = all(sum(A_int[i][j] * x[j] for j in range(c)) == b_int[i] for i in range(r))
    return {
        "solvable": True,
        "particular_solution_Z": tuple(x),
        "kernel_basis_Z": snf["kernel_basis_Z"],
        "verified": verified,
        "snf": snf,
    }


def verify_snf_torsion_failing_twin() -> dict[str, Any]:
    """Show `2x == 1` has `rank=1`, solvable over `Q` as `1/2`, yet obstructed over `Z` by torsion `2`."""
    solvable = solve_diophantine_Z([[2, 4], [0, 6]], [6, 12])
    obstructed = solve_diophantine_Z([[2, 4], [0, 6]], [1, 6])
    ok = (
        solvable["solvable"] is True
        and solvable["verified"] is True
        and obstructed["solvable"] is False
        and obstructed["obstruction_kind"] == "INTEGRAL_TORSION_OBSTRUCTION"
        and obstructed["torsion_modulus"] == 2
    )
    if not ok:
        raise PRCTInputError("SNF torsion failing-twin check failed")
    return {"solvable_case": solvable, "torsion_obstructed_twin": obstructed, "passed": ok}


class InformationAndCausationEngine:
    """Face XIV Engine: exact Kraft-McMillan prefix budgets, exact DPI, and do-calculus."""

    @staticmethod
    def kraft_mcmillan_audit(code_lengths: Sequence[int], alphabet_D: int = 2) -> dict[str, Any]:
        D = exact_int(alphabet_D, "alphabet_D")
        if D < 2:
            raise PRCTInputError("alphabet_D must be >= 2")
        ls = [exact_int(l, "code_length") for l in code_lengths]
        if any(l < 0 for l in ls):
            raise PRCTInputError("code lengths must be non-negative")
        kraft_sum = sum((Fraction(1, D ** l) for l in ls), Fraction(0))
        return {
            "alphabet_D": D,
            "code_lengths": tuple(ls),
            "kraft_sum": kraft_sum,
            "satisfies_kraft": kraft_sum <= Fraction(1),
            "slack": Fraction(1) - kraft_sum,
        }

    @staticmethod
    def exact_mutual_info_and_dpi(
        joint_counts: Sequence[Sequence[int | Fraction]],
        markov_channel: Sequence[Sequence[int | Fraction]] | None = None,
        non_markov_xz: Sequence[Sequence[int | Fraction]] | None = None,
    ) -> dict[str, Any]:
        """Exact `chi^2` MI, interval-certified Shannon MI (bits), and Markov Data Processing Inequality."""

        def _mi(grid: Sequence[Sequence[int | Fraction]]) -> tuple[Fraction, CertifiedInterval]:
            mat = [[_strict_q(v, "joint_cell") for v in row] for row in grid]
            nx = len(mat)
            ny = len(mat[0]) if nx else 0
            tot = sum((v for row in mat for v in row), Fraction(0))
            if tot <= 0:
                raise PRCTInputError("joint table total weight must be strictly positive")
            Pxy = [[v / tot for v in row] for row in mat]
            Px = [sum(row, Fraction(0)) for row in Pxy]
            Py = [sum((Pxy[i][j] for i in range(nx)), Fraction(0)) for j in range(ny)]
            chi2 = Fraction(0)
            shan = CertifiedInterval(0, 0)
            for i in range(nx):
                for j in range(ny):
                    if Px[i] == 0 or Py[j] == 0:
                        continue
                    diff = Pxy[i][j] - Px[i] * Py[j]
                    chi2 += (diff * diff) / (Px[i] * Py[j])
                    if Pxy[i][j] > 0:
                        ratio = Pxy[i][j] / (Px[i] * Py[j])
                        l2 = CertifiedCompletionEngine.log2_bracket(ratio, terms=10)
                        shan = shan + (CertifiedInterval(Pxy[i][j], Pxy[i][j]) * l2)
            return chi2, shan

        chi2_xy, shan_xy = _mi(joint_counts)
        out: dict[str, Any] = {
            "chi2_mi_xy": chi2_xy,
            "shannon_mi_xy": shan_xy,
            "independent": chi2_xy == 0,
        }
        if markov_channel is not None:
            K = [[_strict_q(v, "channel_cell") for v in row] for row in markov_channel]
            for row in K:
                if sum(row, Fraction(0)) != Fraction(1):
                    raise PRCTInputError("each row of Markov channel must sum to 1")
            J_q = [[_strict_q(v, "joint_cell") for v in row] for row in joint_counts]
            nx = len(J_q)
            ny = len(J_q[0])
            nz = len(K[0])
            if len(K) != ny:
                raise PRCTInputError("Markov channel row count must equal |Y|")
            Pxz = [
                [sum((J_q[i][j] * K[j][k] for j in range(ny)), Fraction(0)) for k in range(nz)]
                for i in range(nx)
            ]
            chi2_xz, shan_xz = _mi(Pxz)
            out["chi2_mi_xz"] = chi2_xz
            out["shannon_mi_xz"] = shan_xz
            out["dpi_chi2_holds"] = chi2_xz <= chi2_xy
            out["dpi_shannon_consistent"] = shan_xz.lo <= shan_xy.hi
        if non_markov_xz is not None:
            chi2_nm, shan_nm = _mi(non_markov_xz)
            out["non_markov_chi2_xz"] = chi2_nm
            out["non_markov_violates_dpi"] = chi2_nm > chi2_xy
            out["non_markov_shannon_xz"] = shan_nm
        return out

    @staticmethod
    def structural_causal_do_intervention(
        joint_zxy: Mapping[tuple[Any, Any, Any], int | Fraction],
        intervene_x: Any,
        target_y: Any,
    ) -> dict[str, Any]:
        """Exact discrete backdoor `do`-calculus `P(Y=y | do(X=x))` vs `P(Y=y | X=x)`."""
        norm = {k: _strict_q(v, "joint_weight") for k, v in joint_zxy.items()}
        tot = sum(norm.values(), Fraction(0))
        if tot <= 0:
            raise PRCTInputError("total weight must be > 0")
        P = {k: v / tot for k, v in norm.items()}
        zs = sorted({k[0] for k in P}, key=repr)
        xs = sorted({k[1] for k in P}, key=repr)
        ys = sorted({k[2] for k in P}, key=repr)
        p_x = sum((v for (_z, x, _y), v in P.items() if x == intervene_x), Fraction(0))
        if p_x == 0:
            raise PRCTInputError("intervened x has zero observational support")
        p_xy = sum((v for (_z, x, y), v in P.items() if x == intervene_x and y == target_y), Fraction(0))
        obs_prob = p_xy / p_x

        do_prob = Fraction(0)
        for z in zs:
            pz = sum((v for (zz, _x, _y), v in P.items() if zz == z), Fraction(0))
            pzx = sum((v for (zz, x, _y), v in P.items() if zz == z and x == intervene_x), Fraction(0))
            if pzx == 0:
                raise PRCTInputError(f"positivity violated at z={z!r}, x={intervene_x!r}")
            pzxy = sum(
                (v for (zz, x, y), v in P.items() if zz == z and x == intervene_x and y == target_y),
                Fraction(0),
            )
            do_prob += pz * (pzxy / pzx)

        return {
            "intervene_x": intervene_x,
            "target_y": target_y,
            "obs_P_y_given_x": obs_prob,
            "do_P_y_given_do_x": do_prob,
            "confounding_gap": do_prob - obs_prob,
            "confounded": do_prob != obs_prob,
            "support_sizes": (len(zs), len(xs), len(ys)),
        }


def _extract_rows_dict(rows: Any) -> tuple[tuple[str, ...], list[dict[str, Any]]]:
    """Normalize `Sequence[Mapping]` or `PreparedScene` into `(role_names, row_dicts)`."""
    if hasattr(rows, "rows") and hasattr(rows, "columns"):
        cols = tuple(str(c) for c in rows.columns)
        return cols, [dict(r) for r in rows.rows]
    if not isinstance(rows, Sequence):
        raise PRCTInputError("rows must be a sequence of mappings or PreparedScene")
    out: list[dict[str, Any]] = []
    cols_seen: list[str] = []
    seen_set: set[str] = set()
    for row in rows:
        if not isinstance(row, Mapping):
            raise PRCTInputError("each row must be a mapping")
        d = {str(k): v for k, v in row.items()}
        for k in d:
            if k not in seen_set:
                seen_set.add(k)
                cols_seen.append(k)
        out.append(d)
    return tuple(cols_seen), out


def scope_enlargement_audit(
    rows_small: Any,
    rows_enlarged: Any,
    key_roles: str | Sequence[str],
    target_role: str,
) -> dict[str, Any]:
    """Scope-Enlargement Guard (`K -> K'`): detect when widening scope breaks functional determination."""
    keys = (key_roles,) if isinstance(key_roles, str) else tuple(str(r) for r in key_roles)
    target = str(target_role)
    cols_s, r_small = _extract_rows_dict(rows_small)
    cols_b, r_big = _extract_rows_dict(rows_enlarged)
    for role in (*keys, target):
        if role not in cols_s or role not in cols_b:
            raise PRCTInputError(f"role {role!r} missing from small or enlarged table")

    def _defect_and_map(row_list: Sequence[Mapping[str, Any]]) -> tuple[int, dict[Any, set[Any]], set[tuple[Any, Any]]]:
        sk_to_tks: dict[Any, set[Any]] = defaultdict(set)
        pairs: set[tuple[Any, Any]] = set()
        for row in row_list:
            kvals = [row[k] for k in keys]
            tval = row[target]
            if any(_is_non_equating_cell(v) for v in kvals) or _is_non_equating_cell(tval):
                continue
            sk = tuple(_bridge_typed_key(v) for v in kvals)
            tk = _bridge_typed_key(tval)
            sk_to_tks[sk].add(tk)
            pairs.add((sk, tk))
        defect = sum(1 for tks in sk_to_tks.values() if len(tks) > 1)
        return defect, sk_to_tks, pairs

    defect_small, small_map, small_pairs = _defect_and_map(r_small)
    defect_enlarged, _, _ = _defect_and_map(r_big)

    overflow_aliases: list[dict[str, Any]] = []
    for row in r_big:
        kvals = [row[k] for k in keys]
        tval = row[target]
        if any(_is_non_equating_cell(v) for v in kvals) or _is_non_equating_cell(tval):
            continue
        sk = tuple(_bridge_typed_key(v) for v in kvals)
        tk = _bridge_typed_key(tval)
        if sk in small_map and any(prev != tk for prev in small_map[sk]) and (sk, tk) not in small_pairs:
            overflow_aliases.append(dict(row))

    return {
        "key_roles": keys,
        "target_role": target,
        "defect_small": defect_small,
        "defect_enlarged": defect_enlarged,
        "enlargement_preserves_determination": (defect_small == 0) and (defect_enlarged == 0),
        "enlargement_breaks_determination": (defect_small == 0) and (defect_enlarged > 0),
        "overflow_alias_occurrences": tuple(overflow_aliases),
        "overflow_alias_count": len(overflow_aliases),
        "small_count": len(r_small),
        "enlarged_count": len(r_big),
    }


__all__ = [
    "VOID",
    "AtLeast",
    "AtMost",
    "CertifiedInterval",
    "CertifiedCompletionEngine",
    "smith_normal_form_Z",
    "solve_diophantine_Z",
    "verify_snf_torsion_failing_twin",
    "InformationAndCausationEngine",
    "scope_enlargement_audit",
]
