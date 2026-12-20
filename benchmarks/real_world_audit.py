#!/usr/bin/env python3
"""Peer-Reviewed & Production-Scale Audit Benchmarks for `relative_perspectives` (PRCT).

Zero external dependencies (Python 3.9+ stdlib only):
  1. UC Berkeley Graduate Admissions (Bickel et al., Science 1975, N = 4,526)
     Reproduces aggregate male advantage vs stratified backdoor sign reversal.
  2. Charig et al. (1986) Kidney Stone Treatment (BMJ 1986, N = 700)
     Reproduces doubly-reversed strata vs aggregate efficacy trap.
  3. Multi-Shard 65,536-Weight BF16 `.safetensors.index.json` + Wind13 + 0-RAM SECDED Stress
     Tests O(header) sharded indexing, full-tensor chunk packing (18.55% exact storage
     savings with bit-exact roundtrip), single-bit ECC repair & double-bit rejection.
  4. Duck-Typed Zero-Import Adapter Parity + Algebraic Integrity Benchmarks
     Tests DataFrame / Tensor duck-typing, sparse zero-smear graph faults, and torsion.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
import struct
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from relative_perspectives.silicon import BF16SecdedInplace, Wind13Codec  # noqa: E402
from relative_perspectives.tessellation import (  # noqa: E402
    audit_operating_operators,
    detect_downstream_consensus_mirage,
)
from relative_perspectives.workbench import (  # noqa: E402
    audit_safetensors_weights,
    causal_effect,
    check_interval,
    inspect,
    protect_weights,
    scan_safetensors,
    solve,
)

# Bickel, Hammel, & O'Connell (1975), UC Berkeley Fall 1973 Graduate Admissions (N = 4,526)
_UCB_DEPARTMENTS: tuple[tuple[str, int, int, int, int], ...] = (
    # (dept, male_admit, male_reject, female_admit, female_reject)
    ("A", 512, 313, 89, 19),
    ("B", 353, 207, 17, 8),
    ("C", 120, 205, 202, 391),
    ("D", 138, 279, 131, 244),
    ("E", 53, 138, 94, 299),
    ("F", 22, 351, 24, 317),
)

# Charig, Webb, Payne, & Wickham (1986), Kidney Stone Percutaneous vs Open Surgery (N = 700)
_CHARIG_STRATA: tuple[tuple[str, int, int, int, int], ...] = (
    # (stone_size, A_success, A_fail, B_success, B_fail)
    ("small", 81, 6, 234, 36),
    ("large", 192, 71, 55, 25),
)


def _count_table_gaps(table):
    """Pooled and standardized gaps computed directly from the printed counts."""
    total_a = sum(a + b for _, a, b, _, _ in table)
    total_b = sum(c + d for _, _, _, c, d in table)
    pooled = (Fraction(sum(row[1] for row in table), total_a)
              - Fraction(sum(row[3] for row in table), total_b))
    standardized = sum(
        Fraction(a + b + c + d, total_a + total_b) * (Fraction(a, a + b) - Fraction(c, c + d))
        for _, a, b, c, d in table
    )
    return pooled, standardized


def build_ucb_admissions_rows() -> list[dict[str, Any]]:
    """Construct the exact 4,526-row Bickel et al. (1975) UC Berkeley table."""
    rows: list[dict[str, Any]] = []
    for dept, m_adm, m_rej, f_adm, f_rej in _UCB_DEPARTMENTS:
        rows.extend([{"dept": dept, "gender": "male", "admitted": 1}] * m_adm)
        rows.extend([{"dept": dept, "gender": "male", "admitted": 0}] * m_rej)
        rows.extend([{"dept": dept, "gender": "female", "admitted": 1}] * f_adm)
        rows.extend([{"dept": dept, "gender": "female", "admitted": 0}] * f_rej)
    return rows


def build_charig_kidney_rows() -> list[dict[str, Any]]:
    """Construct the exact 700-row Charig et al. (1986) kidney stone table."""
    rows: list[dict[str, Any]] = []
    for size, a_ok, a_fail, b_ok, b_fail in _CHARIG_STRATA:
        rows.extend([{"stone_size": size, "treatment": "A", "success": 1}] * a_ok)
        rows.extend([{"stone_size": size, "treatment": "A", "success": 0}] * a_fail)
        rows.extend([{"stone_size": size, "treatment": "B", "success": 1}] * b_ok)
        rows.extend([{"stone_size": size, "treatment": "B", "success": 0}] * b_fail)
    return rows


def _make_safetensors_bytes(tensors: dict[str, tuple[str, list[int], bytes]]) -> bytes:
    header: dict[str, Any] = {}
    chunks: list[bytes] = []
    cursor = 0
    for name, (dt, shape, blob) in tensors.items():
        header[name] = {"dtype": dt, "shape": shape, "data_offsets": [cursor, cursor + len(blob)]}
        chunks.append(blob)
        cursor += len(blob)
    hdr_bytes = json.dumps(header, separators=(",", ":")).encode("utf-8")
    return struct.pack("<Q", len(hdr_bytes)) + hdr_bytes + b"".join(chunks)


def _check(cond: bool, msg: str) -> None:
    """Non-strippable invariant check (runs identically under python -B and -O)."""
    if not cond:
        raise AssertionError(msg)


def run_all_benchmarks(*, verbose: bool = True) -> dict[str, Any]:
    results: dict[str, Any] = {}

    # 1. UC Berkeley 1973 Graduate Admissions (N = 4,526)
    t0 = time.perf_counter()
    ucb_rows = build_ucb_admissions_rows()
    _check(len(ucb_rows) == 4526, "Expected exact 4,526 UC Berkeley 1973 rows")
    ce_ucb = causal_effect(
        ucb_rows,
        treatment="gender",
        outcome="admitted",
        confounders="dept",
        treat_val="male",
        control_val="female",
        outcome_val=1,
        domain="data",
    )
    ins_ucb = inspect(ucb_rows, target_col="admitted", close=True, domain="data")
    dt_ucb = time.perf_counter() - t0
    obs_ucb = ce_ucb["details"]["best"]["obs_diff"]
    do_ucb = ce_ucb["details"]["best"]["do_diff"]
    _check((obs_ucb, do_ucb) == _count_table_gaps(_UCB_DEPARTMENTS), "UCB gaps differ from count table")
    _check(obs_ucb > 0 and do_ucb < 0 and ce_ucb["answer"]["simpson_reversal"] is True, "UCB Simpson reversal failed")
    _check(ins_ucb["kind"] == "relational_table", "UCB close=True should stay in relational_table modality")
    _check(ins_ucb["packet"]["unit"] == "rows", "Expected unit='rows' on relational_table packet")
    _check(ins_ucb["answer"]["nkots_audit_status"].startswith("skipped_scope_cap"), "Expected explicit nkots scope cap")
    results["ucb_admissions_1973"] = {
        "rows": len(ucb_rows),
        "obs_male_minus_female": str(obs_ucb),
        "do_male_minus_female": str(do_ucb),
        "simpson_reversal": True,
        "nkots_audit_status": ins_ucb["answer"]["nkots_audit_status"],
        "elapsed_s": round(dt_ucb, 4),
    }

    # 2. Charig et al. 1986 Kidney Stones (N = 700)
    t1 = time.perf_counter()
    charig_rows = build_charig_kidney_rows()
    _check(len(charig_rows) == 700, "Expected exact 700 Charig 1986 rows")
    ce_ch = causal_effect(
        charig_rows,
        treatment="treatment",
        outcome="success",
        confounders="stone_size",
        treat_val="A",
        control_val="B",
        outcome_val=1,
        domain="data",
    )
    dt_ch = time.perf_counter() - t1
    obs_ch = ce_ch["details"]["best"]["obs_diff"]
    do_ch = ce_ch["details"]["best"]["do_diff"]
    _check((obs_ch, do_ch) == _count_table_gaps(_CHARIG_STRATA), "Charig gaps differ from count table")
    _check(obs_ch < 0 and do_ch > 0 and ce_ch["answer"]["simpson_reversal"] is True, "Charig Simpson reversal failed")
    results["charig_kidney_1986"] = {
        "rows": len(charig_rows),
        "obs_A_minus_B": str(obs_ch),
        "do_A_minus_B": str(do_ch),
        "simpson_reversal": True,
        "elapsed_s": round(dt_ch, 4),
    }

    # 3. Sharded 65,536-weight BF16 .safetensors.index.json + Wind13 + 0-RAM SECDED
    t2 = time.perf_counter()
    n_weights_per_tensor = 16384
    w0 = [0x3F80 + (i % 64) for i in range(n_weights_per_tensor)]
    w1 = [0x4000 + (i % 32) for i in range(n_weights_per_tensor)]
    w2 = [0xBF80 + (i % 48) for i in range(n_weights_per_tensor)]
    w3 = [0xC000 + (i % 24) for i in range(n_weights_per_tensor)]
    raw0 = b"".join(w.to_bytes(2, "little") for w in w0)
    raw1 = b"".join(w.to_bytes(2, "little") for w in w1)
    raw2 = b"".join(w.to_bytes(2, "little") for w in w2)
    raw3 = b"".join(w.to_bytes(2, "little") for w in w3)
    total_weights = 4 * n_weights_per_tensor  # 65,536 weights (128 KiB)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        sh1 = tmp / "model-00001-of-00002.safetensors"
        sh2 = tmp / "model-00002-of-00002.safetensors"
        sh1.write_bytes(
            _make_safetensors_bytes({
                "model.layers.0.attn.weight": ("BF16", [128, 128], raw0),
                "model.layers.0.mlp.weight": ("BF16", [128, 128], raw1),
            })
        )
        sh2.write_bytes(
            _make_safetensors_bytes({
                "model.layers.1.attn.weight": ("BF16", [128, 128], raw2),
                "model.layers.1.mlp.weight": ("BF16", [128, 128], raw3),
            })
        )
        idx_path = tmp / "model.safetensors.index.json"
        idx_path.write_text(
            json.dumps({
                "metadata": {"total_size": total_weights * 2},
                "weight_map": {
                    "model.layers.0.attn.weight": sh1.name,
                    "model.layers.0.mlp.weight": sh1.name,
                    "model.layers.1.attn.weight": sh2.name,
                    "model.layers.1.mlp.weight": sh2.name,
                },
            }),
            encoding="utf-8",
        )
        idx_report = inspect(idx_path, domain="ml")
        _check(idx_report["kind"] == "safetensors_index", "Expected safetensors_index report")
        _check(idx_report["answer"]["tensor_count"] == 4, "Expected 4 indexed tensors")
        _check(idx_report["packet"]["unit"] == "shards", "Expected unit='shards' on safetensors index")

        full_aud = audit_safetensors_weights(
            idx_path,
            tensor_name="model.layers.1.attn.weight",
            full_tensor=True,
            domain="ml",
        )
        _check(full_aud["answer"]["wind13_bit_exact"] is True, "Full-tensor Wind13 should be bit-exact")
        _check(full_aud["answer"]["sampled_raw_bytes"] == n_weights_per_tensor * 2, "Expected full tensor raw bytes")
        _check(full_aud["answer"]["sampled_wind13_bytes"] < full_aud["answer"]["sampled_raw_bytes"], "Expected Wind13 compression savings")
        _check(full_aud["details"]["rows"][0]["chunks"] >= 128, "Expected chunked packing on 16K tensor")

    # Chunk pack over all 65,536 weights; SECDED stress over the first 512 of the 2,048 partner-pair blocks (32 words each)
    all_words = w0 + w1 + w2 + w3
    wt_all = Wind13Codec.pack_tensor_chunks(all_words, chunk_size=256)
    _check(wt_all["tensor_words"] == total_weights and wt_all["all_bit_exact"] is True, "65,536-weight Wind13 chunk pack failed")

    secded_ok = 0
    secded_double_rejected = 0
    secded_blocks = total_weights // 32
    for blk in range(0, min(512, secded_blocks)):
        a_blk = all_words[blk * 32 : blk * 32 + 16]
        p_blk = all_words[blk * 32 + 16 : (blk + 1) * 32]
        enc_a, enc_p = BF16SecdedInplace.encode_pair(a_blk, p_blk)
        corrupted = list(enc_a)
        corrupted[blk % 16] ^= 1 << (2 + (blk % 14))
        healed = BF16SecdedInplace.heal_block(corrupted, enc_p)
        _check(healed["status"] == "REPAIRED", f"Expected REPAIRED on block {blk}, got {healed['status']}")
        _check(healed["healed"] == enc_a, "Repair must recover the entire encoded block, including its partner checks")
        secded_ok += 1
        dbl = list(enc_a)
        dbl[0] ^= 1 << 9
        dbl[1] ^= 1 << 10
        _check(BF16SecdedInplace.heal_block(dbl, enc_p)["status"] == "MULTI_DETECTED", "Expected MULTI_DETECTED on 2-word flip")
        secded_double_rejected += 1
    dt_ml = time.perf_counter() - t2
    results["sharded_bf16_wind13_secded"] = {
        "total_weights": total_weights,
        "wind13_chunk_count": wt_all["chunk_count"],
        "raw_bytes": wt_all["bf16_bytes"],
        "wind13_packed_bytes": wt_all["packed_bytes"],
        "bit_savings_pct": round((1 - (wt_all["packed_bytes"] / wt_all["bf16_bytes"])) * 100, 2),
        "secded_single_flip_healed_blocks": secded_ok,
        "secded_double_flip_rejected_blocks": secded_double_rejected,
        "elapsed_s": round(dt_ml, 4),
    }

    # 4. Duck-typed Tensor/DataFrame + Algebraic & Graph Baselines
    t3 = time.perf_counter()
    class _DuckDF:
        columns = ["group", "x", "y"]
        def to_dict(self, orient: str = "records") -> list[dict[str, Any]]:
            return [
                {"group": "g0", "x": 1, "y": 10},
                {"group": "g0", "x": 2, "y": 20},
                {"group": "g1", "x": 3, "y": 30},
            ]

    class _DuckTensor:
        dtype = "torch.float32"
        shape = (2, 8)
        def detach(self) -> "_DuckTensor": return self
        def cpu(self) -> "_DuckTensor": return self
        def tolist(self) -> list[list[float]]: return [[1.0, 1.125, -1.0, 0.5, 2.0, -0.5, 0.25, 1.5]] * 2

    df_rep = inspect(_DuckDF(), target_col="y", domain="data")
    ten_rep = inspect(_DuckTensor(), domain="ml")
    sol_rep = solve("2x + 4y = 1; 6y = 6", domain="systems")
    iv_rep = check_interval("1001/1000", "1/100", 1, domain="ml")
    diamond = [(0, 1, 3), (1, 3, 7), (0, 2, 7), (2, 3, 8), (1, 2, 4)]
    tied = inspect(diamond, domain="systems")["answer"]
    _check(tied["fault_edges"] is None and len(tied["minimum_repairs"]) == 2, "Diamond must tie")
    gr_rep = inspect(diamond + [(0, 3, 15)], domain="systems")
    _check(df_rep["kind"] == "tabular_dataset", "Expected duck-typed DataFrame -> tabular_dataset")
    _check(ten_rep["kind"] == "weights_protection", "Expected duck-typed Tensor -> weights_protection")
    _check(str(sol_rep["answer"]["rational_solution"]["x"]) == "-3/2", "Expected exact x=-3/2 Q-solution")
    _check(not sol_rep["answer"]["solvable_over_Z"], "Expected torsion to block Z solutions")
    _check(iv_rep["answer"]["status"] == "AMBIGUOUS" and iv_rep["answer"]["truncation_misleads"], "Expected AMBIGUOUS truncation interval verdict")
    _check(gr_rep["answer"]["fault_edges"] == (1,), f"Expected localized edge (1,), got {gr_rep['answer']['fault_edges']}")
    dt_alg = time.perf_counter() - t3
    results["adapters_and_algebra"] = {
        "duck_df_kind": df_rep["kind"],
        "duck_tensor_kind": ten_rep["kind"],
        "graph_localized_edge": list(gr_rep["answer"]["fault_edges"]),
        "elapsed_s": round(dt_alg, 4),
    }

    # 5. Anti-Hall-of-Mirrors & Operating Operators (Order, Offset, Ordinal, Others) on Real UCB 1973 Table
    t4 = time.perf_counter()
    ucb_mirror_views: dict[str, list[Any]] = {
        "row_id": list(range(len(ucb_rows))),
        "study_year": [1973] * len(ucb_rows),
        "dept": [r["dept"] for r in ucb_rows],
        "gender": [r["gender"] for r in ucb_rows],
        "admitted": [r["admitted"] for r in ucb_rows],
        "is_dept_A": [1 if r["dept"] == "A" else 0 for r in ucb_rows],
    }
    ucb_echo_clean = detect_downstream_consensus_mirage(ucb_mirror_views, filter_trivial_roles=True)
    ucb_echo_unfiltered = detect_downstream_consensus_mirage(ucb_mirror_views, filter_trivial_roles=False)
    ops_audit = audit_operating_operators()
    dt_ops = time.perf_counter() - t4
    _check(ucb_echo_clean["mirage_detected"] is True, "Expected is_dept_A downstream echo on UCB table")
    _check(ucb_echo_clean["skipped_address_views"] == ("row_id",), "Expected row_id skipped as ADDRESS")
    _check(ucb_echo_clean["skipped_constant_views"] == ("study_year",), "Expected study_year skipped as CONSTANT")
    _check(ucb_echo_clean["effective_basis_count"] == 3, "Expected 3 independent UCB READER columns (dept, gender, admitted)")
    _check(ucb_echo_clean["redundant_mirror_views"] == ("is_dept_A",), "Expected only is_dept_A flagged as redundant mirror")
    _check(
        ucb_echo_unfiltered["effective_basis_count"] == 1
        and ucb_echo_unfiltered["minimal_independent_basis"] == ("row_id",),
        "Expected unfiltered failing twin to collapse basis to row_id alone",
    )
    _check(ops_audit["all_exact"] is True, "Expected all four Operating Operators exact")
    results["anti_mirror_and_operating_operators"] = {
        "ucb_rows": len(ucb_rows),
        "skipped_address_views": list(ucb_echo_clean["skipped_address_views"]),
        "skipped_constant_views": list(ucb_echo_clean["skipped_constant_views"]),
        "effective_reader_basis": ucb_echo_clean["effective_basis_count"],
        "caught_downstream_mirrors": list(ucb_echo_clean["redundant_mirror_views"]),
        "unfiltered_twin_basis": list(ucb_echo_unfiltered["minimal_independent_basis"]),
        "operating_operators_all_exact": ops_audit["all_exact"],
        "elapsed_s": round(dt_ops, 4),
    }

    if verbose:
        ucb_obs = Fraction(results["ucb_admissions_1973"]["obs_male_minus_female"])
        ucb_do = Fraction(results["ucb_admissions_1973"]["do_male_minus_female"])
        ch_obs = Fraction(results["charig_kidney_1986"]["obs_A_minus_B"])
        ch_do = Fraction(results["charig_kidney_1986"]["do_A_minus_B"])
        print("[Exact Residuals :: Real-World & Peer-Reviewed Benchmark Audit]")
        print(
            f"  1. UC Berkeley Admissions (1973, N={results['ucb_admissions_1973']['rows']}): "
            f"pooled={float(ucb_obs) * 100:+.2f} pp ({ucb_obs}), "
            f"standardized={float(ucb_do) * 100:+.2f} pp [exact Q, "
            f"Simpson={results['ucb_admissions_1973']['simpson_reversal']}, {dt_ucb:.3f}s]"
        )
        print(
            f"  2. Charig Kidney Stones (1986, N={results['charig_kidney_1986']['rows']}): "
            f"pooled={float(ch_obs) * 100:+.2f} pp ({ch_obs}), "
            f"standardized={float(ch_do) * 100:+.2f} pp ({ch_do}) "
            f"[Simpson={results['charig_kidney_1986']['simpson_reversal']}, {dt_ch:.3f}s]"
        )
        sh_res = results["sharded_bf16_wind13_secded"]
        print(
            f"  3. Sharded BF16 Index ({sh_res['total_weights']} weights, {sh_res['wind13_chunk_count']} Wind13 chunks): "
            f"{sh_res['bit_savings_pct']}% bit reduction, "
            f"{sh_res['secded_single_flip_healed_blocks']} 16w ECC blocks single-bit healed ({dt_ml:.3f}s)"
        )
        print(
            f"  4. Zero-Dep Adapters & Graph Faults: DataFrame/Tensor duck-typed + fault_edges={gr_rep['answer']['fault_edges']} ({dt_alg:.4f}s)"
        )
        op_res = results["anti_mirror_and_operating_operators"]
        print(
            f"  5. Anti-Mirror & Operating Operators (UCB N={op_res['ucb_rows']}): "
            f"skipped ADDRESS={op_res['skipped_address_views']}/CONSTANT={op_res['skipped_constant_views']}, "
            f"caught echo={op_res['caught_downstream_mirrors']}, basis={op_res['effective_reader_basis']}, "
            f"4-ops={op_res['operating_operators_all_exact']} ({dt_ops:.4f}s)"
        )
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Run PRCT real-world peer-reviewed & scale benchmarks.")
    parser.add_argument("--json", action="store_true", help="Emit JSON metrics instead of human summary.")
    args = parser.parse_args()
    out = run_all_benchmarks(verbose=not args.json)
    if args.json:
        print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
