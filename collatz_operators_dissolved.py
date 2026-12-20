#!/usr/bin/env python3
r"""The arithmetic and bitwise operators dissolved into their native place in the 3x+q / corollary structure,
combined with PRCT (negative rendition + dispersed whole) and the Operators atlas (OP_02..OP_09), and the mod NOT field defined.
Zero floats and no third-party package.

Operator placements in the ledger 2^L * v = 3^k * v + C (Operators atlas OP_02..OP_09):
  +  (OP_03)  the offset q / accumulated C ; via x+y = (x^y) + 2*(x&y) = (x|y) + (x&y)
  -  (OP_02)  corollary negation x -> -x : F_{3,1}(-x) = -F_{3,-1}(x) (couples 3x+1 <-> 3x-1 across sign)
  *  (OP_04)  odd-step multiplier 3 ; M = 3^k is k odd steps
  /  (OP_05)  halving ; W = 2^L is L halvings, floor quotient x // 2
  %  (OP_08)  residue class x mod 2^k (block determinant) ; kernel = dropped winding x // 2^k
  &  (OP_06)  carry fiber in x+y (the 2*(x&y) term) ; bit overlap of 2^e - 1 runs
  ^  (OP_07)  XOR with m-1 equals modular complement on every residue iff m is a power of two
  !  (OP_09)  carrier-relative complement NOT(x) = -1 - x ; mod NOT field; commutes with the affine formula on Z iff q = 1

Identities verified:
  - D1 (+ dissolved, OP_03): x + y == (x ^ y) + 2*(x & y) == (x | y) + (x & y)
  - D2 (ledger 2^L * v == 3^k * v + C) from native operators *, /, +
  - D3 (mod NOT field, OP_08 + OP_09): NOT_m(x) = (-1 - x) mod m is an involution with center (m-1)/2
  - D4 / D4b (uniqueness of 3x+1): 3*NOT(x) + q == NOT(3x+q) + 2*(q - 1) identically over Z[x, q]
  - D5 / D5b (corollary sign conjugation, OP_02): F_{3,1}(-x) == -F_{3,-1}(x), matching negative/positive cycle minima
  - D6 (Euclidean block/winding split, OP_08): x == (x // m)*m + (x % m)
  - CT (adversarial failing twin): odd step commutes with NOT for all q is REJECTED (only q=1 on Z)

These identities are pieces of the conjecture's nonsymmetric closure: the affine formula commutes with NOT on Z only at q = 1 (D4),
and sign reversal carries the cycles of 3x - 1 onto the negative face of 3x + 1 (D5, D5b). The closure itself is stated at
the positivity cut n = 0 in the paper of the collatz repository (When Remainders Are Retained, concluding section).
"""
from __future__ import annotations

import json
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from relative_perspectives.discrete import (  # noqa: E402
    collatz_shortcut_ledger,
    dissolve_collatz_operators,
    mod_not_field,
)


def run_collatz_dissolution_checks() -> dict[str, object]:
    """Run all standalone Collatz operator-dissolution checks D1..D6, D4b, D5b + CT without sympy."""
    passed = 0

    def check(tag: str, cond: bool, msg: str) -> None:
        nonlocal passed
        print(f"[{'PASS' if cond else 'FAIL'}] {tag}: {msg}")
        if not cond:
            raise AssertionError(f"{tag} failed: {msg}")
        passed += 1

    core = dissolve_collatz_operators(modulus=24, q_values=(1, 3, 5, 7, 13))

    # D1: + dissolved into ^ and &: x+y = (x^y) + 2(x&y) = (x|y) + (x&y), on 2,000 seeded pairs below 2^20
    rng = random.Random(20261126)
    pairs = [(rng.randrange(1 << 20), rng.randrange(1 << 20)) for _ in range(2000)]
    d1_ok = all((a + b) == ((a ^ b) + 2 * (a & b)) == ((a | b) + (a & b)) for a, b in pairs)
    check("D1", d1_ok, "+ dissolved into ^ + 2& and | + & across 2,000 seeded pairs")

    # D2: ledger 2^L * v = 3^k * v + C for the cycle of 3x+5 through 19 (computed inside discrete.dissolve_collatz_operators)
    led = core["ledger_3x_plus_5_through_19"]
    check(
        "D2",
        core["ledger_19_mu_equals_q_exact"],
        f"W = 2^L = {led['W']} (/), M = 3^k = {led['M']} (*), C = {led['C']} (+): "
        f"{led['W']}*19 = {led['M']}*19 + {led['C']}, mu = {led['mu']} = q",
    )

    # D3: mod NOT field involution, reflected remainder, & center (m-1)/2
    inv_ok = all(mod_not_field(mod_not_field(a, m), m) == a for m in range(2, 60) for a in range(m))
    eqv_ok = all(mod_not_field(a, m) == (m - 1 - (a % m)) % m for m in range(2, 60) for a in range(2 * m))
    fix_ok = all(mod_not_field((m - 1) // 2, m) == (m - 1) // 2 for m in range(3, 60, 2))
    check("D3", inv_ok and eqv_ok and fix_ok, "mod NOT field (-1 - x) mod m is an exact involution with center (m-1)/2")

    for m in range(2, 60):
        all_xor = all((a ^ (m - 1)) == mod_not_field(a, m) for a in range(m))
        all_masked = all(((~a) & (m - 1)) == mod_not_field(a, m) for a in range(m))
        if all_xor != (m & (m - 1) == 0) or all_masked != all_xor:
            raise ArithmeticError(f"Complement mask disagrees with the power-of-two criterion at m={m}")

    # D4: exact polynomial identity 3*(-1-x)+q - (-1-(3*x+q)) == 2*(q-1) computed from operators in Z[x,q]
    check("D4", core["symbolic_identity_exact"], f"Z[x,q] identity residual coeffs (x,q,1)={core['d2_polynomial_diff_coeffs_x_q_1']} == [0,2,-2]")

    # D4b: explicit defect witness at x = 7: q=1 gives 0, q=5 gives 2*(5-1) = 8
    d1 = (3 * (-1 - 7) + 1) - (-1 - (3 * 7 + 1))
    d5 = (3 * (-1 - 7) + 5) - (-1 - (3 * 7 + 5))
    check("D4b", d1 == 0 and d5 == 2 * (5 - 1), f"at x=7: q=1 defect {d1}, q=5 defect {d5} == 2*(5-1)")

    # D5: F_{3,1}(-x) == -F_{3,-1}(x) over Q
    def fr(xx: int, qq: int) -> Fraction:
        return Fraction(xx, 2) if xx % 2 == 0 else Fraction(3 * xx + qq, 2)

    d5_ok = all(fr(-n, 1) == -fr(n, -1) for n in range(1, 500))
    check("D5", d5_ok, "minus conjugates F_{3,1}(-x) == -F_{3,-1}(x) for n=1..499")

    # D5b: cycles carried across sign for every nonzero start up to 2000
    cm = core["corollary_cycle_minima"]
    check(
        "D5b",
        core["corollary_cycles_exact"],
        f"3x-1 on 1..2000 reaches {cm['3x-1 from 1..2000']}; 3x+1 on -2000..-1 reaches {cm['3x+1 from -2000..-1']}",
    )

    # D6: % split x == (x // 2^k)*2^k + (x % 2^k)
    check("D6", (27 // 16) * 16 + (27 % 16) == 27, "mod block residue + dropped winding split")

    # D7: 2-adic complement-carry ruler & unrestricted all-map pure-order halving uniqueness (zero odd monotonicity)
    def carry2(a_c: int, b_c: int) -> int:
        return (a_c + b_c) ^ a_c ^ b_c

    def v2_int(n_v: int) -> int:
        return (abs(n_v) & -abs(n_v)).bit_length() - 1

    ruler_ok = all(
        (carry2(xc, yc) ^ carry2(-1 - xc, -1 - yc)) == (0 if xc + yc == -1 else -(1 << (v2_int(xc + yc + 1) + 1)))
        for xc in range(-20, 21)
        for yc in range(-20, 21)
    ) and all((carry2(xo, 2 * xo + 1) ^ carry2(-1 - xo, -1 - (2 * xo + 1))) == -2 for xo in range(-25, 26, 2))
    uniq_4 = [
        (o0, o1, o2, o3)
        for o0 in range(1, 12)
        for o1 in range(1, 12)
        for o2 in range(1, 12)
        for o3 in range(1, 12)
        if tuple(
            max(0, (vm - 1) - (mi + 1) + 1) + sum(1 for ri in range(mi + 1, 4) if (o0, o1, o2, o3)[ri] < vm)
            for mi, vm in enumerate((o0, o1, o2, o3))
        )
        == (1, 3, 5, 7)
    ]
    check(
        "D7",
        ruler_ok and uniq_4 == [(2, 5, 8, 11)],
        f"2-adic complement-carry ruler (odd-step defect -2) & unrestricted {11**4:,}-map pure-order uniqueness",
    )

    # CT: q=1 unique NOT-equivariant constant; failing twin q!=1 rejected
    checks_q = core["q_commutativity_checks"]
    commute_all = all(c["commutes_on_z"] for c in checks_q)
    check(
        "CT",
        (not commute_all)
        and core["failing_twin_q3_breaks_commutativity"]
        and [c["q"] for c in checks_q if c["commutes_on_z"]] == [1]
        and [c["q"] for c in checks_q if c["commutes_mod_m"]] == [1, 13]
        and checks_q[-1]["commutator_residual"] == 24,
        "Among 1,3,5,7,13 only 1 commutes on Z. Modulo 24 both 1 and 13 commute. Offset 3 leaves +4.",
    )

    l27 = collatz_shortcut_ledger(27, q=1, max_steps=160)
    print(f"\n{passed} checks pass (zero sympy / zero external dependencies); q=1 trajectory from 27 closed={l27['reached_one']}. Its closure is the nonsymmetric one at the positivity cut n = 0 (collatz repository, the paper's concluding section).")
    return {"checks_passed": passed, "core": core}


if __name__ == "__main__":
    if "--json" in sys.argv:
        print(json.dumps(dissolve_collatz_operators(), indent=2, default=str))
    else:
        run_collatz_dissolution_checks()
