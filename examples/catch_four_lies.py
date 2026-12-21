#!/usr/bin/env python3
"""Four worked examples of what a numerical answer lets you conclude.

Run directly from a fresh clone:
    python3 -B -O examples/catch_four_lies.py
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from exact_residuals import (  # noqa: E402
    audit_carrier_bias,
    bounded_graph_faults,
    causal_effect,
    check_interval,
    inspect,
    protect_weights,
    solve,
)


def triangle_outputs(phi, e, delta=0):
    """Ideal outputs on the five-record example, before instrument error."""
    if not Fraction(5, 4) <= e < Fraction(5, 3):
        raise ValueError("Expected three possible locations for one fault")
    gap = 5 - 3*e - 2*delta
    if delta < 0 or gap <= 0:
        raise ValueError("Need nonnegative input error below half the cycle gap")
    _, p1, p2, p3 = phi
    x, y = p3 - p1 - 7 - e, 8 - p3 + p2 - e

    def clip(t):
        return min(gap, max(Fraction(0), t-delta))

    return (x-y)/2, (clip(x)-clip(y))/2


def compatible_edges(reading, radius, e, delta=0):
    """Keep every fault compatible with a noisy clipped output."""
    if radius < 0 or not Fraction(5, 4) <= e < Fraction(5, 3):
        raise ValueError("Invalid instrument radius or edge tolerance")
    half = (5-3*e)/2 - delta
    if delta < 0 or half <= 0:
        raise ValueError("Need nonnegative input error below half the cycle gap")
    return tuple(i for i, v in ((1, half), (3, -half), (4, 0)) if abs(reading-v) <= radius)


def main() -> int:
    print("Exact Residuals — What does this answer let you conclude?")

    def _fmt(v: object) -> object:
        if isinstance(v, (list, tuple)):
            return [_fmt(x) for x in v]
        return str(v) if type(v).__name__ == "Fraction" else v

    # 1. Float / rational linear solver hides integer impossibility
    eq = solve("2x + 4y = 1; 6y = 6")
    q_sol = {k: str(v) for k, v in eq["answer"]["rational_solution"].items()}
    print("\n1) Can whole-number counts satisfy 2x + 4y = 1 and 6y = 6?")
    print("   Rational solution:", q_sol)
    print("   Integer check    :", eq["headline"])

    # 2. Pooled group statistics hide Simpson reversal
    rows = (
        [{"dept": "easy", "drug": 1, "ok": 1}] * 24 + [{"dept": "easy", "drug": 1, "ok": 0}] * 6
        + [{"dept": "easy", "drug": 0, "ok": 1}] * 9 + [{"dept": "easy", "drug": 0, "ok": 0}] * 1
        + [{"dept": "hard", "drug": 1, "ok": 1}] * 3 + [{"dept": "hard", "drug": 1, "ok": 0}] * 7
        + [{"dept": "hard", "drug": 0, "ok": 1}] * 12 + [{"dept": "hard", "drug": 0, "ok": 0}] * 18
    )
    cz = causal_effect(rows, treatment="drug", outcome="ok")
    print("\n2) Does the treatment advantage survive adjustment for department?")
    print("   Pooled average   :", cz["answer"]["obs_P_treat_vs_ctrl"])
    print("   Adjusted difference under the example's causal model:", cz["answer"]["causal_do_treat_vs_ctrl"])
    print("   Finding          :", cz["headline"])

    # 3. Either one of two repairs fits the same five readings.
    edges = [(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)]
    gr = inspect(edges)
    print("\n3) One path totals 10 and another totals 15. Which link failed?")
    print("   Least-squares fit:", _fmt(gr["answer"]["l2_smeared_potential"]))
    for repair in gr["answer"]["minimum_repairs"]:
        for index in repair["fault_edges"]:
            source, target, measured = edges[index]
            corrected = measured - repair["fault_values"][index]
            print(f"   Possible repair  : {source} -> {target}, change {measured} to {corrected},",
                  "with node potentials", _fmt(repair["zero_smear_potential"]))
    instrument = [(1, 3, 7, 2)]
    unbounded = bounded_graph_faults(4, edges, trusted=instrument)
    print("   Independent rise with ordinary errors unspecified:",
          _fmt(unbounded["trusted_differences"][0]["interval"]),
          "from 1 to 3;", len(unbounded["cases"]), "possible exclusion sets.")
    checked = bounded_graph_faults(4, edges, noise="1/5", trusted=instrument)
    print("   Independent rise 7 ± 2 from 1 to 3, healthy-edge error ≤ 1/5:")
    for index in checked["forced_faults"]:
        source, target, measured = edges[index]
        print(f"   Edge requiring correction: {source} -> {target}, measured {measured}.")

    tolerance = Fraction(5, 4)
    print("   With healthy-edge error 5/4, every single rise leaves a possible tie.")
    for quarters in ((0, 17, 28, 55), (0, 17, 28, 50), (0, 17, 23, 50)):
        potentials = tuple(Fraction(value, 4) for value in quarters)
        _, reading = triangle_outputs(potentials, tolerance)
        index, = compatible_edges(reading, 0, tolerance)
        source, target, _ = edges[index]
        print(f"   Joint reading {reading} identifies link {source} -> {target}.")
    midpoint = Fraction(5, 16)
    print("   At 5/16 ± 5/16 the possible edge indices are",
          compatible_edges(midpoint, midpoint, tolerance))

    # 4. Naive [7,4,3] Hamming quantization breaks across BF16 power-of-two boundary
    bias = audit_carrier_bias()
    pw = protect_weights([0.99609375, 1.0, 1.125, -1.0] * 4)
    iv = check_interval("1001/1000", "1/100", threshold=1)
    print("\n4) How many bits change in one BF16 step across 2.0?")
    print("   Adjacent weights :", f"{bias['cliff_jump_0x7F_to_0x80_hamming_bits']} exponent bits differ, 15 word bits in total (0x3FFF to 0x4000).")
    print("   Storage and repair:", pw["headline"])
    print("   Can 1.001 ± 0.01 settle which side of 1 the value is on?", iv["headline"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
