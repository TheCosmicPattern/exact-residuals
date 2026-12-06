#!/usr/bin/env python3
"""Catch four everyday quantitative lies in under one second (zero dependencies).

Run directly from a fresh clone:
    python3 -B -O examples/catch_four_lies.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from exact_residuals import (  # noqa: E402
    audit_carrier_bias,
    causal_effect,
    check_interval,
    inspect,
    protect_weights,
    solve,
)


def main() -> int:
    print("Exact Residuals — Four Everyday Shortcuts Caught Live")
    print("=" * 60)

    def _fmt(v: object) -> object:
        if isinstance(v, (list, tuple)):
            return [_fmt(x) for x in v]
        return str(v) if type(v).__name__ == "Fraction" else v

    # 1. Float / rational linear solver hides integer impossibility
    eq = solve("2x + 4y = 1; 6y = 6")
    q_sol = {k: str(v) for k, v in eq["answer"]["rational_solution"].items()}
    print("\n1) Integer vs. Rational Trap: `2x + 4y = 1; 6y = 6`")
    print("   Naive R/Q solver :", q_sol)
    print("   Exact integer Z  :", eq["headline"])

    # 2. Pooled group statistics hide Simpson reversal
    rows = (
        [{"dept": "easy", "drug": 1, "ok": 1}] * 24 + [{"dept": "easy", "drug": 1, "ok": 0}] * 6
        + [{"dept": "easy", "drug": 0, "ok": 1}] * 9 + [{"dept": "easy", "drug": 0, "ok": 0}] * 1
        + [{"dept": "hard", "drug": 1, "ok": 1}] * 3 + [{"dept": "hard", "drug": 1, "ok": 0}] * 7
        + [{"dept": "hard", "drug": 0, "ok": 1}] * 12 + [{"dept": "hard", "drug": 0, "ok": 0}] * 18
    )
    cz = causal_effect(rows, treatment="drug", outcome="ok")
    print("\n2) Pooled Study Reversal (`drug` -> `ok`)")
    print("   Pooled average   :", cz["answer"]["obs_P_treat_vs_ctrl"])
    print("   Causal P(Y|do(X)):", cz["answer"]["causal_do_treat_vs_ctrl"])
    print("   Finding          :", cz["headline"])

    # 3. Least-squares smears one broken edge over every healthy neighbor
    edges = [(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)]
    gr = inspect(edges)
    print("\n3) Single Broken Sensor Link (`0->1->3->2->0`)")
    print("   L2 smeared nodes :", _fmt(gr["answer"]["l2_smeared_potential"]))
    print("   Zero-smear nodes :", _fmt(gr["answer"]["zero_smear_potential"]), f"(isolated edge {list(gr['answer']['fault_edges'])})")

    # 4. Naive [7,4,3] Hamming quantization breaks across BF16 power-of-two boundary
    bias = audit_carrier_bias()
    pw = protect_weights([0.99609375, 1.0, 1.125, -1.0] * 4)
    iv = check_interval("1001/1000", "1/100", threshold=1)
    print("\n4) BF16 Power-of-Two Cliff (exp `0x7F -> 0x80` at `2.0`) & Interval Truncation")
    print("   Naive Hamming    :", f"flips {bias['cliff_jump_0x7F_to_0x80_hamming_bits']} exponent bits (15 word bits across 0x3FFF -> 0x4000; up to {bias['max_hamming_snap_rel_error']}x relative snap error)")
    print("   Wind13 + SECDED  :", pw["headline"])
    print("   Interval guard   :", iv["headline"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
