"""Pure Bitspace Algebra, Emergent Mersenne Tessellation, Multi-Pitch Phase Dissolution, CRT Membranes & Self-Audit.

Zero external dependencies; pure bitwise operations (`& | ^ ~ << >>`) and exact `int`/`Fraction`
arithmetic throughout. Every width, carrier geometry, stopping epoch, and package invariant is
derived from the data or the live source tree wherever it can be; the fixed tables that remain
(the 16 crossing-lens labels and the default pitch set) are named as such where they appear.

Five integrated layers:
  A. Pure-bitwise arithmetic (smear, prefix-AND, Kogge-Stone carry, cyclic end-around carry with
     distinct `+0` and `-0`), universal 16-operation crossing lens + automatic GF(2) operator
     self-classification, and arbitrary-width `[2^m, 2^m - m - 1, 4]` binary-count SEC-DED.
  B. Topology-emergent self-sizing Mersenne tessellation (`w = 2^r - 1` derived from data bit
     extent), mirror-pair displacement classification, top-down dichotomy localization, and
     continuous delta streaming (one indexed event per change between sampled frames).
  C. Multi-pitch phase dissolution (default pitches `{3, 5, 7, 11, 13, 15}`, not pairwise coprime
     since 15 shares factors with 3 and 5; their `LCM = 15015`) + exact integer
     Walsh-Hadamard spectrum (zero floats/FFT) and layout-before-value permutation separation.
  D. Carry-free Redundant Residue Number System (RRNS) CRT membrane (`999999 = 27*7*11*13*37`
     with check moduli `{41, 43}`, or arbitrary pairwise-coprime moduli) localizing 100% of
     single-channel faults and flagging multi-channel faults explicitly as unresolved.
  E. Self-selfing engine: fixed-point self-consistency audit with Brent repunit cycle closure
     and live AST + runtime self-audit of the `relative_perspectives` package itself.
"""
from __future__ import annotations

import ast
from fractions import Fraction
import importlib
from itertools import permutations
from math import gcd
from pathlib import Path
import re
from typing import Any, Callable, Mapping, Optional, Sequence

from ._core import PRCTInputError, exact_int, positive_int


# =============================================================================
# PART A: PURE-BITWISE PLAYDOUGH ARITHMETIC & UNIVERSAL 16-OP CROSSING LENS
# =============================================================================


def bit_mask(width: int) -> int:
    """Return the `width`-bit all-ones mask `(1 << width) - 1`."""
    w = positive_int(width, "width")
    return (1 << w) - 1


def smear_up(x: int, width: int = 64) -> int:
    """Smear the lowest set bit of `x` upward to bit `width - 1` using only `|` and `<<`."""
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    v = exact_int(x, "x") & mask
    shift = 1
    while shift < w:
        v = (v | (v << shift)) & mask
        shift <<= 1
    return v


def smear_dn(x: int, width: int = 64) -> int:
    """Smear the highest set bit of `x` downward to bit `0` using only `|` and `>>`."""
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    v = exact_int(x, "x") & mask
    shift = 1
    while shift < w:
        v = v | (v >> shift)
        shift <<= 1
    return v & mask


def prefix_and(x: int, width: int = 64) -> int:
    """Compute the trailing-ones prefix-AND mask `~smear_up(~x)` using pure bitwise operations."""
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    inv = (~exact_int(x, "x")) & mask
    return (~smear_up(inv, w)) & mask


def lowest_bit(x: int, width: int = 64) -> int:
    """Isolate the lowest set bit of `x` without subtraction or negation."""
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    su = smear_up(x, w)
    return (su ^ ((su << 1) & mask)) & mask


def highest_bit(x: int, width: int = 64) -> int:
    """Isolate the highest set bit of `x` using only smear-down, shift, and XOR."""
    w = positive_int(width, "width")
    sd = smear_dn(x, w)
    return sd ^ (sd >> 1)


def nz_mask(x: int, width: int = 64) -> int:
    """Return all-ones (`bit_mask(width)`) if `x & mask != 0`, else `0`, without branches or arithmetic."""
    w = positive_int(width, "width")
    return smear_up(smear_dn(x, w) & 1, w)


def bit_inc(x: int, width: int = 64) -> int:
    """Increment `x` modulo `2^width` purely via trailing-ones prefix flip: `x ^ ((prefix_and(x) << 1) | 1)`."""
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    v = exact_int(x, "x") & mask
    flips = ((prefix_and(v, w) << 1) | 1) & mask
    return v ^ flips


def bit_dec(x: int, width: int = 64) -> int:
    """Decrement `x` modulo `2^width` by complement conjugation: `~bit_inc(~x)`."""
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    v = exact_int(x, "x") & mask
    return (~bit_inc((~v) & mask, w)) & mask


def bit_neg(x: int, width: int = 64) -> int:
    """Two's-complement negation modulo `2^width` purely from bitwise complement + `bit_inc`."""
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    v = exact_int(x, "x") & mask
    return bit_inc((~v) & mask, w)


def kogge_stone_carry(a: int, b: int, width: int = 64) -> tuple[int, int, int]:
    """Pure-bitwise Kogge-Stone parallel-prefix adder returning `(sum_w, carry_in_word, carry_out_bit)`."""
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    av = exact_int(a, "a") & mask
    bv = exact_int(b, "b") & mask
    p0 = av ^ bv
    p = p0
    g = av & bv
    shift = 1
    while shift < w:
        g = (g | (p & (g << shift))) & mask
        p = (p & (p << shift)) & mask
        shift <<= 1
    carry_in = (g << 1) & mask
    carry_out = (g >> (w - 1)) & 1
    sum_w = (p0 ^ carry_in) & mask
    return sum_w, carry_in, carry_out


def bit_add(a: int, b: int, width: int = 64) -> int:
    """Add `a` and `b` modulo `2^width` using only pure bitwise Kogge-Stone carry propagation."""
    s, _, _ = kogge_stone_carry(a, b, width)
    return s


def bit_sub(a: int, b: int, width: int = 64) -> int:
    """Subtract `a - b` modulo `2^width` by complement conjugation: `~bit_add(~a, b)`."""
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    av = exact_int(a, "a") & mask
    bv = exact_int(b, "b") & mask
    return (~bit_add((~av) & mask, bv, w)) & mask


def bit_lt(a: int, b: int, width: int = 64) -> bool:
    """Unsigned strict less-than `a < b` on `width`-bit words as the carry-out of `(~a) + b`."""
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    av = exact_int(a, "a") & mask
    bv = exact_int(b, "b") & mask
    _, _, cout = kogge_stone_carry((~av) & mask, bv, w)
    return cout == 1


def eac_add(a: int, b: int, width: int = 8) -> int:
    """Cyclic End-Around Carry (ones'-complement) addition modulo `2^width - 1` preserving `+0 != -0`."""
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    s, _, cout = kogge_stone_carry(a, b, w)
    return bit_add(s, cout, w) & mask


def eac_neg(a: int, width: int = 8) -> int:
    """Ones'-complement negation in `Z / (2^width - 1)`: pure bitwise complement `~a & mask`."""
    w = positive_int(width, "width")
    return (~exact_int(a, "a")) & ((1 << w) - 1)


def eac_sub(a: int, b: int, width: int = 8) -> int:
    """End-Around Carry subtraction `a - b` via `eac_add(a, ~b)` with zero borrow chain."""
    return eac_add(a, eac_neg(b, width), width)


def eac_double(a: int, width: int = 8) -> int:
    """Doubling in `Z / (2^width - 1)` is a pure 1-bit cyclic left rotation."""
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    v = exact_int(a, "a") & mask
    return (((v << 1) | (v >> (w - 1))) & mask)


def is_brent_repunit(n: int, width: int = 64) -> bool:
    """Pure-bitwise Brent checkpoint predicate: `n` is a binary repunit `2^k - 1` iff `(n & inc(n)) == 0`."""
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    v = exact_int(n, "n") & mask
    return (v & bit_inc(v, w)) == 0


def alignment_absorbs_carry(base: int, offset: int) -> dict[str, Any]:
    """Verify exact carry-free alignment law: `(base & offset) == 0 <=> (base | offset) == (base + offset)`."""
    bv = exact_int(base, "base")
    ov = exact_int(offset, "offset")
    if bv < 0 or ov < 0:
        raise PRCTInputError("alignment_absorbs_carry requires nonnegative integers")
    overlap = bv & ov
    or_val = bv | ov
    add_val = bv + ov
    aligned = overlap == 0
    return {
        "base": bv,
        "offset": ov,
        "bit_overlap": overlap,
        "aligned_disjoint": aligned,
        "bitwise_or": or_val,
        "arithmetic_sum": add_val,
        "carry_residual": add_val - or_val,
        "law_exact": aligned == (or_val == add_val),
    }


def has_zero_byte_carry_free(word: int, n_bytes: int = 8) -> dict[str, Any]:
    """Lane-parallel SWAR carry-free zero-byte detection verified against byte inspection."""
    nb = positive_int(n_bytes, "n_bytes")
    w_bits = nb * 8
    mask = (1 << w_bits) - 1
    wv = exact_int(word, "word") & mask
    lo = 0
    hi = 0
    for i in range(nb):
        lo |= 0x01 << (8 * i)
        hi |= 0x80 << (8 * i)
    swar_mask = bit_sub(wv, lo, w_bits) & ((~wv) & mask) & hi
    zero_lanes = tuple(i for i in range(nb) if ((wv >> (8 * i)) & 0xFF) == 0)
    swar_lanes = tuple(i for i in range(nb) if ((swar_mask >> (8 * i + 7)) & 1) == 1)
    return {
        "word_hex": f"0x{wv:0{nb * 2}X}",
        "n_bytes": nb,
        "has_zero_byte": swar_mask != 0,
        "swar_zero_lanes": swar_lanes,
        "exact_zero_lanes": zero_lanes,
        "exact_match": swar_lanes == zero_lanes,
    }


def xs3_nibble_adjust(word: int, n_nibbles: int = 8) -> int:
    """Lane-parallel Double-Dabble excess-3 adjustment (`nibble >= 5 => nibble += 3`) with zero branches."""
    nn = positive_int(n_nibbles, "n_nibbles")
    w_bits = nn * 4
    mask = (1 << w_bits) - 1
    wv = exact_int(word, "word") & mask
    threes = 0
    eights = 0
    for i in range(nn):
        threes |= 0x3 << (4 * i)
        eights |= 0x8 << (4 * i)
    ge5_hi = bit_add(wv, threes, w_bits) & eights
    ge5_lo = ge5_hi >> 3
    add3 = ge5_lo | (ge5_lo << 1)
    return bit_add(wv, add3, w_bits)


_CROSSING_LABELS: dict[int, str] = {
    0x0: "ZERO",
    0x1: "XOR",
    0x2: "AND",
    0x3: "OR",
    0x4: "CARRY_IN",
    0x5: "ADD",
    0x6: "AND_XOR_CARRY",
    0x7: "OR_XOR_CARRY",
    0x8: "ALL_ONES",
    0x9: "XNOR",
    0xA: "NAND",
    0xB: "NOR",
    0xC: "NOT_CARRY_IN",
    0xD: "NOT_ADD",
    0xE: "NAND_XOR_CARRY",
    0xF: "NOR_XOR_CARRY",
}


def universal_crossing_lens(code4: int, a: int, b: int, width: int = 64) -> int:
    """ONE 4-bit crossing expression `(p & Lp) ^ (g & Lg) ^ (C & Lc) ^ Ln` realizing all 16 crossings."""
    c4 = exact_int(code4, "code4")
    if c4 < 0 or c4 > 15:
        raise PRCTInputError("code4 must lie in 0..15")
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    av = exact_int(a, "a") & mask
    bv = exact_int(b, "b") & mask
    p = av ^ bv
    g = av & bv
    _, carry_in, _ = kogge_stone_carry(av, bv, w)
    lp = mask if (c4 & 1) else 0
    lg = mask if (c4 & 2) else 0
    lc = mask if (c4 & 4) else 0
    ln = mask if (c4 & 8) else 0
    return ((p & lp) ^ (g & lg) ^ (carry_in & lc) ^ ln) & mask


def classify_binary_operator(
    op_fn: Callable[[int, int], int],
    *,
    width: int = 4,
) -> dict[str, Any]:
    """Self-derive whether ANY binary operator `op_fn(a, b)` lies in the 16-op `(p, g, C, 1)` crossing span.

    Replaces hardcoded operator dispatch tables with direct algebraic probing: solves exact
    4-bit lens code `code4` over the full `width`-bit truth table (for `width <= 5`) or a
    structured spanning basis, and emits a minimal separating counter-witness when `op_fn`
    lies outside the span (e.g. multiplication or subtraction).
    """
    w = positive_int(width, "width")
    mask = (1 << w) - 1
    if w <= 4:
        pairs = [(a, b) for a in range(1 << w) for b in range(1 << w)]
    else:
        basis_vals = sorted(
            {
                0,
                1,
                mask,
                mask >> 1,
                1 << (w - 1),
                0x5555555555555555 & mask,
                0xAAAAAAAAAAAAAAAA & mask,
            }
            | {1 << k for k in range(min(w, 8))}
            | {(1 << k) - 1 for k in range(1, min(w, 8))}
        )
        pairs = [(a, b) for a in basis_vals for b in basis_vals]

    observed = [(a, b, exact_int(op_fn(a, b), "op_fn_output") & mask) for a, b in pairs]
    best_code = 0
    best_mismatches = len(observed) + 1
    first_witness_by_code: dict[int, Optional[dict[str, int]]] = {}

    for c4 in range(16):
        mism = 0
        wit: Optional[dict[str, int]] = None
        for a, b, got in observed:
            pred = universal_crossing_lens(c4, a, b, w)
            if pred != got:
                mism += 1
                if wit is None:
                    wit = {"a": a, "b": b, "op_output": got, "lens_output": pred}
        first_witness_by_code[c4] = wit
        if mism < best_mismatches:
            best_mismatches = mism
            best_code = c4
            if mism == 0:
                break

    in_span = best_mismatches == 0
    terms = []
    if best_code & 1:
        terms.append("p")
    if best_code & 2:
        terms.append("g")
    if best_code & 4:
        terms.append("carry_in")
    if best_code & 8:
        terms.append("all_ones")
    formula = " ^ ".join(terms) if terms else "0"

    return {
        "width": w,
        "pairs_tested": len(observed),
        "in_crossing_span": in_span,
        "code4": best_code if in_span else None,
        "crossing_name": _CROSSING_LABELS[best_code] if in_span else "OUTSIDE_16OP_SPAN",
        "exact_formula": formula if in_span else None,
        "xor_linear": in_span and (best_code in (0x0, 0x1, 0x8, 0x9)),
        "uses_carry": in_span and bool(best_code & 0x4),
        "closest_code4": best_code,
        "closest_mismatches": best_mismatches,
        "separating_witness": None if in_span else first_witness_by_code[best_code],
    }


def dynamic_h_syndrome(word: int, m: int) -> int:
    """Compute the `m`-bit binary-count Hamming syndrome over `2^m`-bit words for ANY `m >= 3`."""
    mv = exact_int(m, "m")
    if mv < 3:
        raise PRCTInputError("dynamic_h_syndrome requires m >= 3 (container width 2^m >= 8)")
    n_bits = 1 << mv
    wv = exact_int(word, "word") & ((1 << n_bits) - 1)
    syn = 0
    for idx in range(1, n_bits):
        if (wv >> idx) & 1:
            syn ^= idx
    return syn


def h_index_onehot(one_hot: int, m: int) -> int:
    """Binary-count `H` as a zero-table priority/address decoder: `H(1 << k) == k` for `1 <= k < 2^m`."""
    return dynamic_h_syndrome(one_hot, m)


def _secded_data_positions(m: int) -> tuple[int, ...]:
    n_bits = 1 << m
    return tuple(pos for pos in range(1, n_bits) if (pos & (pos - 1)) != 0)


def dynamic_secded_encode(data_bits: int, m: int) -> dict[str, Any]:
    """Encode payload into the extended Hamming SEC-DED code `[2^m, 2^m - m - 1, 4]` for ANY `m >= 3`."""
    mv = exact_int(m, "m")
    if mv < 3:
        raise PRCTInputError("dynamic_secded_encode requires m >= 3")
    n_bits = 1 << mv
    data_pos = _secded_data_positions(mv)
    k_bits = len(data_pos)
    dv = exact_int(data_bits, "data_bits")
    if dv < 0 or dv >= (1 << k_bits):
        raise PRCTInputError(f"data_bits must lie in 0..{(1 << k_bits) - 1} for m={mv}")
    word = 0
    for bit_i, pos in enumerate(data_pos):
        if (dv >> bit_i) & 1:
            word |= 1 << pos
    syn = dynamic_h_syndrome(word, mv)
    for p_bit in range(mv):
        if (syn >> p_bit) & 1:
            word |= 1 << (1 << p_bit)
    # Set bit 0 for overall even parity
    if bin(word).count("1") & 1:
        word |= 1
    return {
        "m": mv,
        "code_n": n_bits,
        "data_k": k_bits,
        "distance": 4,
        "data_bits": dv,
        "codeword": word,
        "syndrome": dynamic_h_syndrome(word, mv),
        "overall_parity": bin(word).count("1") & 1,
    }


def dynamic_secded_decode(codeword: int, m: int) -> dict[str, Any]:
    """Decode & heal any single-bit flip, or flag double-bit corruption, in `[2^m, 2^m - m - 1, 4]`."""
    mv = exact_int(m, "m")
    if mv < 3:
        raise PRCTInputError("dynamic_secded_decode requires m >= 3")
    n_bits = 1 << mv
    mask = (1 << n_bits) - 1
    cw = exact_int(codeword, "codeword") & mask
    syn = dynamic_h_syndrome(cw, mv)
    par = bin(cw).count("1") & 1
    data_pos = _secded_data_positions(mv)

    def _extract(w_val: int) -> int:
        out = 0
        for bit_i, pos in enumerate(data_pos):
            if (w_val >> pos) & 1:
                out |= 1 << bit_i
        return out

    if syn == 0 and par == 0:
        return {
            "m": mv,
            "status": "CLEAN",
            "syndrome": 0,
            "overall_parity": 0,
            "flipped_bit": None,
            "repaired_codeword": cw,
            "data_bits": _extract(cw),
            "unique_recovery": True,
        }
    if par == 1:
        healed = cw ^ (1 << syn)
        return {
            "m": mv,
            "status": "SINGLE_REPAIRED",
            "syndrome": syn,
            "overall_parity": 1,
            "flipped_bit": syn,
            "repaired_codeword": healed,
            "data_bits": _extract(healed),
            "unique_recovery": True,
        }
    return {
        "m": mv,
        "status": "DOUBLE_DETECTED",
        "syndrome": syn,
        "overall_parity": 0,
        "flipped_bit": None,
        "repaired_codeword": None,
        "data_bits": None,
        "unique_recovery": False,
    }


# =============================================================================
# PART B: TOPOLOGY-EMERGENT MERSENNE TESSELLATION & CONTINUOUS DELTA STREAM
# =============================================================================


def emergent_mersenne_width(values: Sequence[int]) -> tuple[int, int]:
    """Derive the minimal Mersenne rank `r >= 3` and width `w = 2^r - 1` from the data itself."""
    if not values:
        return 3, 7
    max_bits = 0
    for v in values:
        iv = abs(exact_int(v, "value"))
        bl = iv.bit_length()
        if bl > max_bits:
            max_bits = bl
    r = 3
    while ((1 << r) - 1) < max_bits:
        r += 1
    return r, (1 << r) - 1


def mersenne_mod_fold(value: int, r: int) -> int:
    """Reduce nonnegative integer modulo `2^r - 1` by pure shift-and-add bit-folding (zero divide/mul)."""
    rv = positive_int(r, "r")
    v = exact_int(value, "value")
    if v < 0:
        raise PRCTInputError("mersenne_mod_fold requires nonnegative integer")
    mod = (1 << rv) - 1
    while v > mod:
        v = (v & mod) + (v >> rv)
    return 0 if v == mod else v


def mirror_bits(v: int, w: int) -> int:
    """Reverse the low `w` bits of `v`."""
    wv = positive_int(w, "w")
    x = exact_int(v, "v") & ((1 << wv) - 1)
    out = 0
    for i in range(wv):
        if (x >> i) & 1:
            out |= 1 << (wv - 1 - i)
    return out


def mirror_displacement_class(v: int, w: int) -> dict[str, Any]:
    """Classify mirror-pair symmetry `d = (v ^ mirror_w(v)) & mask(w >> 1)` into closed/positioned/open."""
    wv = positive_int(w, "w")
    vv = exact_int(v, "v") & ((1 << wv) - 1)
    half = wv >> 1
    half_mask = (1 << half) - 1
    d = (vv ^ mirror_bits(vv, wv)) & half_mask
    if d == 0:
        cls_code, cls_name, pair_idx = 0, "PALINDROME_CLOSED", None
    elif (d & (d - 1)) == 0:
        cls_code, cls_name, pair_idx = 1, "UNIQUE_POSITIONED_CLOSURE", d.bit_length() - 1
    else:
        cls_code, cls_name, pair_idx = 2, "OPEN_DISPLACEMENT", None
    return {
        "value": vv,
        "width": wv,
        "mirror_diff_half": d,
        "class_code": cls_code,
        "class_name": cls_name,
        "unique_pair_index": pair_idx,
    }


def _emergent_fold_pair(left_v: int, right_v: int, w: int, r: int) -> int:
    """Non-commutative order-carrying mirrored fold combining bitwise carry-addition with mirrored rotation."""
    mask = (1 << w) - 1
    lv = left_v & mask
    rv = right_v & mask
    ml = mirror_bits(lv, w)
    rot_ml = ((ml << 2) | (ml >> (w - 2))) & mask if w >= 3 else ml
    rot_lv = ((lv << 1) | (lv >> (w - 1))) & mask if w >= 2 else lv
    return (bit_add(rv, rot_ml, w) ^ rot_lv) & mask


def emergent_mersenne_tessellate(stream: Sequence[int]) -> dict[str, Any]:
    """Self-sizing bottom-up Mersenne tessellation: derives `w = 2^r - 1` and organic epochs from data."""
    vals = [exact_int(x, "stream_item") for x in stream]
    if not vals:
        raise PRCTInputError("stream must be non-empty")
    r, w = emergent_mersenne_width(vals)
    mask = (1 << w) - 1
    base_words = [v & mask for v in vals]

    # Data-driven epoch segmentation: close an epoch whenever running folded state hits
    # mirror-pair closure (class_code <= 1) instead of forcing a fixed block size.
    epochs: list[tuple[int, int, int, str]] = []
    acc = 0
    start = 0
    for idx, word in enumerate(base_words):
        acc = word if idx == start else _emergent_fold_pair(acc, word, w, r)
        mc = mirror_displacement_class(acc, w)
        if idx > start and mc["class_code"] <= 1:
            epochs.append((start, idx + 1, acc, mc["class_name"]))
            start = idx + 1
            acc = 0
    if start < len(base_words):
        mc = mirror_displacement_class(acc, w)
        epochs.append((start, len(base_words), acc, mc["class_name"]))

    # Binary order-preserving ascent tree for exact O(log N) dichotomy localization
    levels: list[list[int]] = [list(base_words)]
    cur = list(base_words)
    while len(cur) > 1:
        nxt: list[int] = []
        i = 0
        while i < len(cur):
            if i + 1 < len(cur):
                nxt.append(_emergent_fold_pair(cur[i], cur[i + 1], w, r))
            else:
                nxt.append(mirror_bits(cur[i], w))
            i += 2
        levels.append(nxt)
        cur = nxt

    return {
        "item_count": len(base_words),
        "derived_rank_r": r,
        "derived_mersenne_width": w,
        "organic_epoch_count": len(epochs),
        "organic_epochs": tuple(
            {"start": s, "end": e, "digest": d, "closure": c} for s, e, d, c in epochs
        ),
        "ascent_levels": len(levels),
        "root_digest": levels[-1][0],
        "levels": tuple(tuple(lv) for lv in levels),
    }


def emergent_mersenne_localize(stream_a: Sequence[int], stream_b: Sequence[int]) -> dict[str, Any]:
    """Top-down dichotomy localization over the self-sized emergent Mersenne tree in O(k log N)."""
    va = [exact_int(x, "stream_a") for x in stream_a]
    vb = [exact_int(x, "stream_b") for x in stream_b]
    if len(va) != len(vb) or not va:
        raise PRCTInputError("emergent_mersenne_localize requires equal-length non-empty sequences")
    r, w = emergent_mersenne_width(va + vb)
    mask = (1 << w) - 1

    def _build_tree(seq: list[int]) -> list[list[int]]:
        lvls = [[x & mask for x in seq]]
        cur = lvls[0]
        while len(cur) > 1:
            nxt = []
            for i in range(0, len(cur), 2):
                if i + 1 < len(cur):
                    nxt.append(_emergent_fold_pair(cur[i], cur[i + 1], w, r))
                else:
                    nxt.append(mirror_bits(cur[i], w))
            lvls.append(nxt)
            cur = nxt
        return lvls

    ta = _build_tree(va)
    tb = _build_tree(vb)
    nodes_visited = 0
    found: list[int] = []

    def _descend(lvl: int, idx: int) -> None:
        nonlocal nodes_visited
        nodes_visited += 1
        if ta[lvl][idx] == tb[lvl][idx]:
            return
        if lvl == 0:
            found.append(idx)
            return
        left_i = idx * 2
        right_i = left_i + 1
        if left_i < len(ta[lvl - 1]):
            _descend(lvl - 1, left_i)
        if right_i < len(ta[lvl - 1]):
            _descend(lvl - 1, right_i)

    _descend(len(ta) - 1, 0)
    exact_diffs = [i for i in range(len(va)) if (va[i] & mask) != (vb[i] & mask)]
    return {
        "length": len(va),
        "derived_mersenne_width": w,
        "root_equal": ta[-1][0] == tb[-1][0],
        "localized_indices": tuple(found),
        "exact_indices": tuple(exact_diffs),
        "nodes_visited": nodes_visited,
        "localization_exact": found == exact_diffs,
    }


def continuous_delta_stream(frames: Sequence[int], *, stride_bits: int = 3) -> dict[str, Any]:
    """Record integer frames by their starting value, sample count and indexed XOR changes.

    At an index without an event, replay repeats the previous sample. Every input
    sample is inspected. `work_fraction` is the fraction of transitions emitting
    an event, with zero for a single frame. The stride is metadata on each event.
    """
    vals = [exact_int(f, "frame") for f in frames]
    if not vals:
        raise PRCTInputError("frames must be non-empty")
    sb = positive_int(stride_bits, "stride_bits")
    stride_mask = (1 << sb) - 1
    r, w = emergent_mersenne_width(vals)

    prev = vals[0]
    routed_deltas: list[dict[str, int]] = []
    skipped_static = 0
    for idx in range(1, len(vals)):
        curr = vals[idx]
        delta = curr ^ prev
        if delta == 0:
            skipped_static += 1
            continue
        folded = mersenne_mod_fold(abs(delta), r)
        adaptive_stride = 1 + (folded & stride_mask)
        routed_deltas.append({"index": idx, "delta": delta, "adaptive_stride": adaptive_stride})
        prev = curr

    packet = {
        "initial_frame": vals[0],
        "frame_count": len(vals),
        "derived_mersenne_width": w,
        "routed_delta_count": len(routed_deltas),
        "skipped_static_frames": skipped_static,
        "work_fraction": Fraction(len(routed_deltas), max(1, len(vals) - 1)),
        "routed_deltas": tuple(routed_deltas),
    }
    reconstructed = [packet["initial_frame"]]
    changes = {event["index"]: event["delta"] for event in packet["routed_deltas"]}
    for index in range(1, packet["frame_count"]):
        reconstructed.append(reconstructed[-1] ^ changes.get(index, 0))
    packet["exact_roundtrip"] = reconstructed == vals
    return packet


# =============================================================================
# PART C: MULTI-PITCH PHASE DISSOLUTION & LAYOUT-BEFORE-VALUE MIDDLE-EPOCH AUDIT
# =============================================================================


def walsh_hadamard_exact_Z(samples: Sequence[int]) -> dict[str, Any]:
    """Exact integer Walsh-Hadamard transform (auto-sized power-of-2 length, zero floats; involutive up to the scale n, since WHT(WHT(x)) = n * x)."""
    vals = [exact_int(v, "sample") for v in samples]
    if not vals:
        raise PRCTInputError("samples must be non-empty")
    n_orig = len(vals)
    n_pad = 1
    while n_pad < n_orig:
        n_pad <<= 1
    buf = vals + [0] * (n_pad - n_orig)

    def _wht_inplace(arr: list[int]) -> list[int]:
        out = list(arr)
        h = 1
        while h < len(out):
            for i in range(0, len(out), h << 1):
                for j in range(i, i + h):
                    u = out[j]
                    v = out[j + h]
                    out[j] = u + v
                    out[j + h] = u - v
            h <<= 1
        return out

    spec = _wht_inplace(buf)
    inv_scaled = _wht_inplace(spec)
    involution_exact = all(inv_scaled[i] == n_pad * buf[i] for i in range(n_pad))
    # Dominant non-DC sequency mode
    non_dc = [(abs(spec[k]), k, spec[k]) for k in range(1, n_pad)]
    dom_k, dom_v = (0, spec[0])
    if non_dc:
        _, dom_k, dom_v = max(non_dc, key=lambda t: (t[0], -t[1]))
    return {
        "original_length": n_orig,
        "dyadic_length": n_pad,
        "spectrum_Z": tuple(spec),
        "dc_sum": spec[0],
        "dominant_sequency": dom_k,
        "dominant_amplitude": dom_v,
        "involution_exact": involution_exact,
    }


def coprime_phase_dissolve(
    samples: Sequence[int],
    *,
    pitches: Sequence[int] = (3, 5, 7, 11, 13, 15),
) -> dict[str, Any]:
    """Dissolve stream periodicity across a set of pitches (default set not pairwise coprime) + exact integer WHT (zero floats/FFT)."""
    vals = [exact_int(v, "sample") for v in samples]
    if len(vals) < 3:
        raise PRCTInputError("coprime_phase_dissolve requires at least 3 samples")
    pitch_list = tuple(positive_int(p, "pitch") for p in pitches)
    if not pitch_list:
        raise PRCTInputError("pitches must be non-empty")

    # Compute exact LCM of the pitch family
    lcm_period = 1
    for p in pitch_list:
        lcm_period = (lcm_period * p) // gcd(lcm_period, p)

    overall_mean = Fraction(sum(vals), len(vals))
    total_ss = sum((Fraction(v) - overall_mean) ** 2 for v in vals)

    pitch_profiles: list[dict[str, Any]] = []
    for p in pitch_list:
        buckets: list[list[int]] = [[] for _ in range(p)]
        for i, v in enumerate(vals):
            buckets[i % p].append(v)
        means = [Fraction(sum(b), len(b)) if b else Fraction(0) for b in buckets]
        between_ss = sum(len(b) * (m - overall_mean) ** 2 for b, m in zip(buckets, means) if b)
        explained = Fraction(0) if total_ss == 0 else between_ss / total_ss
        within_zero = all(len(set(b)) <= 1 for b in buckets if b)
        pitch_profiles.append({
            "pitch": p,
            "explained_variance_ratio": explained,
            "exact_periodic_lock": within_zero and total_ss > 0,
            "bucket_means": tuple(means),
        })

    best_pitch = max(
        pitch_profiles,
        key=lambda d: (1 if d["exact_periodic_lock"] else 0, d["explained_variance_ratio"], -d["pitch"]),
    )
    wht = walsh_hadamard_exact_Z(vals)
    return {
        "sample_count": len(vals),
        "pitches": pitch_list,
        "lcm_period": lcm_period,
        "total_variance_exact": Fraction(total_ss, len(vals)),
        "dominant_pitch": best_pitch["pitch"],
        "dominant_explained_ratio": best_pitch["explained_variance_ratio"],
        "exact_periodic_lock": best_pitch["exact_periodic_lock"],
        "pitch_profiles": tuple(pitch_profiles),
        "wht_dominant_sequency": wht["dominant_sequency"],
        "wht_involution_exact": wht["involution_exact"],
    }


def audit_layout_vs_value_middle(
    emitted: Sequence[int],
    received: Sequence[int],
    *,
    lane_width: int = 4,
) -> dict[str, Any]:
    """Separate structural lane-permutation layout displacement (e.g. BGRA vs RGBA) from value faults."""
    em = [exact_int(x, "emitted") for x in emitted]
    rc = [exact_int(x, "received") for x in received]
    lw = positive_int(lane_width, "lane_width")
    if lw > 6:
        raise PRCTInputError("audit_layout_vs_value_middle supports lane_width <= 6 (exact S_k search)")
    if not em or len(em) != len(rc) or len(em) % lw != 0:
        raise PRCTInputError(f"emitted and received must be equal-length non-empty multiples of lane_width={lw}")

    n_records = len(em) // lw
    xor_middle = tuple(a ^ b for a, b in zip(em, rc))
    identity = tuple(range(lw))
    raw_mismatches = sum(1 for a, b in zip(em, rc) if a != b)

    best_perm = identity
    best_mismatches = raw_mismatches
    for perm in permutations(range(lw)):
        mism = 0
        for rec in range(n_records):
            base = rec * lw
            for lane in range(lw):
                if em[base + perm[lane]] != rc[base + lane]:
                    mism += 1
                    if mism >= best_mismatches:
                        break
            if mism >= best_mismatches:
                break
        if mism < best_mismatches:
            best_mismatches = mism
            best_perm = perm
            if mism == 0:
                break

    if raw_mismatches == 0:
        verdict = "IDENTICAL"
    elif best_perm != identity and best_mismatches == 0:
        verdict = "PURE_LAYOUT_DISPLACEMENT"
    elif best_perm != identity and best_mismatches < raw_mismatches:
        verdict = "LAYOUT_PLUS_VALUE_FAULT"
    else:
        verdict = "PURE_VALUE_DISPLACEMENT"

    residual_value_faults = []
    for rec in range(n_records):
        base = rec * lw
        for lane in range(lw):
            expected_v = em[base + best_perm[lane]]
            got_v = rc[base + lane]
            if expected_v != got_v:
                residual_value_faults.append({
                    "record": rec,
                    "lane": lane,
                    "expected_after_layout": expected_v,
                    "received": got_v,
                    "xor_residual": expected_v ^ got_v,
                })

    return {
        "lane_width": lw,
        "record_count": n_records,
        "verdict": verdict,
        "raw_mismatches": raw_mismatches,
        "best_layout_permutation": best_perm,
        "layout_is_identity": best_perm == identity,
        "residual_value_mismatches": best_mismatches,
        "residual_value_faults": tuple(residual_value_faults[:16]),
        "xor_middle_nonzero_count": sum(1 for x in xor_middle if x != 0),
        "layout_separated_cleanly": best_mismatches < raw_mismatches,
    }


# =============================================================================
# PART D: CARRY-FREE CRT FAULT-LOCATING MEMBRANE (RRNS)
# =============================================================================


def _crt_exact(residues: Sequence[int], moduli: Sequence[int]) -> int:
    total_mod = 1
    for m in moduli:
        total_mod *= m
    val = 0
    for r, m in zip(residues, moduli):
        mi = total_mod // m
        yi = pow(mi, -1, m)
        val = (val + r * mi * yi) % total_mod
    return val


def rrns_crt_membrane(
    value: int,
    *,
    payload_moduli: Sequence[int] = (27, 7, 11, 13, 37),
    check_moduli: Sequence[int] = (41, 43),
    perturbations: Sequence[tuple[int, int]] = (),
) -> dict[str, Any]:
    """Carry-free Redundant Residue Number System CRT membrane with leave-one-out fault localization.

    Default moduli `(27, 7, 11, 13, 37)` (`R = 999999`) + check witnesses `(41, 43)` localize
    100% of single-channel perturbations with zero inter-channel carries, and explicitly mark
    multi-channel faults as `unresolved=True` instead of fabricating a single faulty lane.
    """
    p_mods = tuple(positive_int(m, "payload_modulus") for m in payload_moduli)
    c_mods = tuple(positive_int(m, "check_modulus") for m in check_moduli)
    all_mods = p_mods + c_mods
    if not p_mods or len(c_mods) < 2:
        raise PRCTInputError("rrns_crt_membrane requires >= 1 payload modulus and >= 2 check moduli")
    for i in range(len(all_mods)):
        for j in range(i + 1, len(all_mods)):
            if gcd(all_mods[i], all_mods[j]) != 1:
                raise PRCTInputError(f"moduli must be pairwise coprime; gcd({all_mods[i]}, {all_mods[j]}) != 1")
    if min(c_mods) <= max(p_mods):
        raise PRCTInputError("all check_moduli must strictly exceed max(payload_moduli) for unique localization")

    dynamic_range = 1
    for m in p_mods:
        dynamic_range *= m
    v0 = exact_int(value, "value") % dynamic_range
    residues = [v0 % m for m in all_mods]

    for ch_raw, delta_raw in perturbations:
        ch = exact_int(ch_raw, "channel") % len(all_mods)
        delta = exact_int(delta_raw, "delta")
        residues[ch] = (residues[ch] + delta) % all_mods[ch]

    full_val = _crt_exact(residues, all_mods)
    if full_val < dynamic_range:
        return {
            "dynamic_range_R": dynamic_range,
            "moduli": all_mods,
            "original_value": v0,
            "residues": tuple(residues),
            "status": "IN_EQUIPOISE",
            "unresolved": False,
            "named_channel": None,
            "candidate_channels": (),
            "healed_value": full_val,
            "exact_recovery": full_val == v0,
        }

    candidates: list[tuple[int, int]] = []
    for drop in range(len(all_mods)):
        sub_r = [residues[i] for i in range(len(all_mods)) if i != drop]
        sub_m = tuple(all_mods[i] for i in range(len(all_mods)) if i != drop)
        cand = _crt_exact(sub_r, sub_m)
        if cand < dynamic_range:
            candidates.append((drop, cand))

    if len(candidates) == 1:
        drop, cand = candidates[0]
        return {
            "dynamic_range_R": dynamic_range,
            "moduli": all_mods,
            "original_value": v0,
            "residues": tuple(residues),
            "status": "SINGLE_CHANNEL_HEALED",
            "unresolved": False,
            "named_channel": drop,
            "candidate_channels": (drop,),
            "healed_value": cand,
            "exact_recovery": cand == v0,
        }

    return {
        "dynamic_range_R": dynamic_range,
        "moduli": all_mods,
        "original_value": v0,
        "residues": tuple(residues),
        "status": "UNRESOLVED_MULTI_CHANNEL",
        "unresolved": True,
        "named_channel": None,
        "candidate_channels": tuple(c[0] for c in candidates),
        "healed_value": None,
        "exact_recovery": False,
    }


# =============================================================================
# PART E: SELF-CONSISTENCY ENGINE — FIXED-POINT SELF-CONSISTENCY & LIVE AST SELF-AUDIT
# =============================================================================


def audit_self_consistency_fixed_point(
    policy_fn: Callable[[Any], Any],
    initial_state: Any,
    step_fn: Callable[[Any, Any], Any],
    *,
    eval_fn: Optional[Callable[[Any, Sequence[Any]], Any]] = None,
    safety_limit: int = 2048,
) -> dict[str, Any]:
    """Audit whether a policy agrees with the future trajectory *its own decisions induce*.

    Instead of assuming a rule-independent external oracle, evolves `s_{t+1} = step_fn(s_t, policy_fn(s_t))`
    and terminates organically via Brent repunit checkpoints `(t & (t + 1)) == 0` when the induced
    trajectory closes a cycle (falling back to `safety_limit` only for aperiodic trajectories).
    """
    lim = positive_int(safety_limit, "safety_limit")
    states: list[Any] = [initial_state]
    actions: list[Any] = []
    seen_first: dict[Any, int] = {initial_state: 0}

    # Brent repunit cycle detection (data-driven termination)
    tortoise = initial_state
    tortoise_idx = 0
    closed_organically = False
    cycle_start: Optional[int] = None
    cycle_length: Optional[int] = None
    brent_checkpoints = 0

    cur = initial_state
    for t in range(lim):
        act = policy_fn(cur)
        actions.append(act)
        nxt = step_fn(cur, act)
        if is_brent_repunit(t + 1):
            brent_checkpoints += 1
            tortoise = cur
            tortoise_idx = t
        if nxt == tortoise and t >= tortoise_idx:
            closed_organically = True
            cycle_length = (t + 1) - tortoise_idx
            cycle_start = seen_first.get(nxt, tortoise_idx)
            states.append(nxt)
            break
        if nxt in seen_first:
            closed_organically = True
            cycle_start = seen_first[nxt]
            cycle_length = (t + 1) - cycle_start
            states.append(nxt)
            break
        seen_first[nxt] = t + 1
        states.append(nxt)
        cur = nxt

    disagreements: list[dict[str, Any]] = []
    if eval_fn is not None:
        for t, act in enumerate(actions):
            induced_ref = eval_fn(states[t], states[t + 1 :])
            if act != induced_ref:
                disagreements.append({
                    "step": t,
                    "state": states[t],
                    "policy_action": act,
                    "self_induced_reference": induced_ref,
                })

    self_consistent = len(disagreements) == 0
    return {
        "steps_executed": len(actions),
        "closed_organically": closed_organically,
        "cycle_start": cycle_start,
        "cycle_length": cycle_length,
        "brent_checkpoints_crossed": brent_checkpoints,
        "self_consistent": self_consistent,
        "disagreement_count": len(disagreements),
        "first_disagreement": disagreements[0] if disagreements else None,
        "trajectory_states": tuple(states),
        "trajectory_actions": tuple(actions),
    }


_LEAN_LITERAL_OR_COMMENT = re.compile(
    r'--[^\n]*|/-|(?<!\w)r(?P<hashes>\#*)".*?"(?P=hashes)|'
    r'"(?:\\.|[^"\\])*"|«[^»]*»|'
    r"""'(?:\\.|[^'\\\n])'""",
    re.DOTALL,
)
_LEAN_BLOCK_DELIMITER = re.compile(r"/-|-/")


def _lean_code_text(source: str) -> str:
    """Mask comments and literal text, retaining line breaks for source diagnostics."""
    chunks = []
    start = 0
    while match := _LEAN_LITERAL_OR_COMMENT.search(source, start):
        chunks.append(source[start:match.start()])
        end = match.end()
        if match.group() == "/-":
            depth = 1
            end = len(source)
            for delim in _LEAN_BLOCK_DELIMITER.finditer(source, match.end()):
                depth += 1 if delim.group() == "/-" else -1
                if depth == 0:
                    end = delim.end()
                    break
        chunks.append(re.sub(r"[^\n]", " ", source[match.start():end]))
        start = end
    return "".join(chunks) + source[start:]


def live_lean_theorem_inventory(repo_root: Optional[Path] = None) -> dict[str, Any]:
    """Count named requests in the source harness. Only Lean checks proofs."""
    pkg_dir = Path(__file__).resolve().parent
    root = repo_root if repo_root is not None else pkg_dir.parent
    lean_dir = root / "lean" / "PRCTOne"
    main_lean = root / "lean" / "Main.lean"
    if not lean_dir.is_dir():
        return {
            "lean_dir_present": False,
            "file_count": 0,
            "theorem_count": None,
            "all_declarations_count": 0,
            "sorry_count": 0,
            "files": {},
        }
    thm_re = re.compile(r"^\s*(?:theorem|lemma)\s+([A-Za-z0-9_']+)", re.MULTILINE)
    sorry_re = re.compile(r"\b(?:sorry|admit)\b")
    per_file: dict[str, int] = {}
    total_decls = 0
    total_sorries = 0
    for lf in sorted(lean_dir.glob("*.lean")):
        txt = lf.read_text(encoding="utf-8")
        clean_txt = _lean_code_text(txt)
        n_t = len(thm_re.findall(clean_txt))
        n_s = len(sorry_re.findall(clean_txt))
        per_file[lf.name] = n_t
        total_decls += n_t
        total_sorries += n_s
    exported_core = None
    if main_lean.is_file():
        m_txt = main_lean.read_text(encoding="utf-8")
        axiom_checks = re.findall(r"^\s*#print\s+axioms\s+(PRCTOne\.[A-Za-z0-9_']+)\s*$",
                                  _lean_code_text(m_txt), re.MULTILINE)
        exported_core = len(set(axiom_checks))
    return {
        "lean_dir_present": True,
        "file_count": len(per_file),
        "theorem_count": exported_core,
        "all_declarations_count": total_decls,
        "sorry_count": total_sorries,
        "files": per_file,
    }


def self_audit_package() -> dict[str, Any]:
    """Live AST + runtime structural self-auditor for `relative_perspectives` (zero hand-maintained lists)."""
    pkg_dir = Path(__file__).resolve().parent
    root_pkg = importlib.import_module("relative_perspectives")

    py_files = sorted(p for p in pkg_dir.glob("*.py") if p.is_file())
    discovered_modules = tuple(p.stem for p in py_files)

    # 1. Verify every __all__ export resolves cleanly at runtime
    all_exports = list(getattr(root_pkg, "__all__", ()))
    broken_exports: list[str] = []
    for sym in all_exports:
        try:
            getattr(root_pkg, sym)
        except Exception:
            broken_exports.append(sym)

    # 2. Verify ClosureEngine transition graph integrity
    one_mod = importlib.import_module("relative_perspectives.one")
    edges = tuple(one_mod.ClosureEngine.transition_table())
    edges_well_typed = bool(edges) and all(
        isinstance(e, Mapping)
        and bool(e.get("cut_name"))
        and bool(e.get("from_modalities"))
        and bool(e.get("to_modality"))
        for e in edges
    )

    # 3. Live-count verify.py suites via AST (`run_suite("...", ...)`) — never relies on a stale constant
    verify_src = (pkg_dir / "verify.py").read_text(encoding="utf-8")
    verify_tree = ast.parse(verify_src, filename="verify.py")
    suite_names: list[str] = []
    for node in ast.walk(verify_tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "run_suite"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        ):
            suite_names.append(node.args[0].value)

    # 4. Verify workbench.py contains ZERO hand-curated static `_DEFAULT_METHOD_SPECS` dict
    wb_src = (pkg_dir / "workbench.py").read_text(encoding="utf-8")
    wb_tree = ast.parse(wb_src, filename="workbench.py")
    wb_assigned_names: set[str] = set()
    for node in wb_tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    wb_assigned_names.add(t.id)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            wb_assigned_names.add(node.target.id)
    has_static_method_prose_table = "_DEFAULT_METHOD_SPECS" in wb_assigned_names

    # 5. Live-check zero host-path leakage across all package Python files
    mac_home_sig = chr(47) + "Users" + chr(47)
    win_home_sig = "C:" + chr(92) + "Users" + chr(92)
    host_path_hits: list[str] = []
    for pf in py_files:
        txt = pf.read_text(encoding="utf-8")
        if mac_home_sig in txt or win_home_sig in txt:
            host_path_hits.append(pf.name)

    # 6. Live Lean 4 theorem inventory
    lean_inv = live_lean_theorem_inventory(pkg_dir.parent)
    lean_ok = (not lean_inv["lean_dir_present"]) or (
        lean_inv["sorry_count"] == 0 and (lean_inv["theorem_count"] or 0) > 0)

    all_exact = (
        len(broken_exports) == 0
        and edges_well_typed
        and len(suite_names) >= 100
        and (not has_static_method_prose_table)
        and len(host_path_hits) == 0
        and lean_ok
    )
    return {
        "discovered_modules": discovered_modules,
        "module_count": len(discovered_modules),
        "exported_symbol_count": len(all_exports),
        "broken_exports": tuple(broken_exports),
        "closure_edge_count": len(edges),
        "closure_edges_well_typed": edges_well_typed,
        "discovered_suite_count": len(suite_names),
        "static_method_prose_eliminated": not has_static_method_prose_table,
        "host_path_leaks": tuple(host_path_hits),
        "lean_inventory": lean_inv,
        "all_exact": all_exact,
    }


# =============================================================================
# PART F: MASTER SELF-VERIFICATION WITH PAIRED FAILING TWINS
# =============================================================================


def audit_bitspace_playdough() -> dict[str, Any]:
    """Run all nine bitspace checks (arithmetic, crossing lens, SEC-DED, tessellation, phase, CRT, self-audit) with paired failing twins."""
    # 1. Pure-bitwise arithmetic exactness across the widths w = 5, 8
    arith_exact = True
    for w in (5, 8):
        mod = 1 << w
        step = 1 if w == 5 else 17
        for a in range(0, mod, step):
            if bit_inc(a, w) != (a + 1) % mod or bit_dec(a, w) != (a - 1) % mod or bit_neg(a, w) != (-a) % mod:
                arith_exact = False
            expected_lo = a & -a if a else 0
            expected_hi = (1 << (a.bit_length() - 1)) if a else 0
            if lowest_bit(a, w) != expected_lo or highest_bit(a, w) != expected_hi:
                arith_exact = False
            if nz_mask(a, w) != ((mod - 1) if a else 0):
                arith_exact = False
            for b in range(0, mod, step * 3):
                if bit_add(a, b, w) != (a + b) % mod or bit_sub(a, b, w) != (a - b) % mod:
                    arith_exact = False
                if bit_lt(a, b, w) != (a < b):
                    arith_exact = False

    # 2. Cyclic EAC preserves +0 != -0 and doubling == left rotation
    eac_pos_zero = eac_add(0, 0, 8)
    eac_neg_zero = eac_add(0x5A, eac_neg(0x5A, 8), 8)
    eac_ok = (
        eac_pos_zero == 0
        and eac_neg_zero == 0xFF
        and eac_pos_zero != eac_neg_zero
        and eac_add(0xC3, 0xC3, 8) == eac_double(0xC3, 8)
        and eac_sub(0x90, 0x25, 8) == (0x90 - 0x25)
    )

    # 3. Universal 16-op crossing lens self-classification + failing twin (mul outside span)
    cls_xor = classify_binary_operator(lambda a, b: a ^ b, width=4)
    cls_and = classify_binary_operator(lambda a, b: a & b, width=4)
    cls_or = classify_binary_operator(lambda a, b: a | b, width=4)
    cls_add = classify_binary_operator(lambda a, b: a + b, width=4)
    cls_nand = classify_binary_operator(lambda a, b: ~(a & b), width=4)
    cls_mul_twin = classify_binary_operator(lambda a, b: a * b, width=4)
    crossing_ok = (
        cls_xor["code4"] == 0x1
        and cls_and["code4"] == 0x2
        and cls_or["code4"] == 0x3
        and cls_add["code4"] == 0x5
        and cls_nand["code4"] == 0xA
        and (not cls_mul_twin["in_crossing_span"])
        and cls_mul_twin["separating_witness"] is not None
    )

    # 4. Dynamic width-m SEC-DED scaling across m = 3, 4, 5, 6 (8/16/32/64-bit) + double-bit failing twin
    secded_ok = True
    for m in (3, 4, 5, 6):
        n_bits = 1 << m
        # Verify H as one-hot address decoder across every bit position 1..2^m-1
        for k in range(1, n_bits):
            if h_index_onehot(1 << k, m) != k:
                secded_ok = False
        payload = (0x5A5A5A5A5A5A5A5A) & ((1 << (n_bits - m - 1)) - 1)
        enc = dynamic_secded_encode(payload, m)
        cw = enc["codeword"]
        if dynamic_secded_decode(cw, m)["status"] != "CLEAN":
            secded_ok = False
        # Single-bit heal across bit 0, a parity bit, and a high data bit
        for flip in (0, 1, n_bits - 1):
            dec1 = dynamic_secded_decode(cw ^ (1 << flip), m)
            if dec1["status"] != "SINGLE_REPAIRED" or dec1["flipped_bit"] != flip or dec1["data_bits"] != payload:
                secded_ok = False
        # Double-bit failing twin must be DOUBLE_DETECTED (never miscorrected!)
        dec2 = dynamic_secded_decode(cw ^ (1 << 1) ^ (1 << (n_bits - 1)), m)
        if dec2["status"] != "DOUBLE_DETECTED" or dec2["unique_recovery"]:
            secded_ok = False

    # 5. Carry-free alignment + failing twin, Brent repunits, SWAR zero-byte, XS3 nibbles
    al_ok = alignment_absorbs_carry(0x1000, 0x0037)
    al_twin = alignment_absorbs_carry(0x1010, 0x0017)
    zb_yes = has_zero_byte_carry_free(0x1122004455660088, 8)
    zb_no = has_zero_byte_carry_free(0x1122334455667788, 8)
    xs3_ok = xs3_nibble_adjust(0x0459, 4) == 0x048C
    brent_ok = is_brent_repunit(0) and is_brent_repunit(7) and is_brent_repunit(63) and (not is_brent_repunit(6))
    swar_ok = (
        al_ok["aligned_disjoint"]
        and al_ok["law_exact"]
        and (not al_twin["aligned_disjoint"])
        and al_twin["law_exact"]
        and zb_yes["exact_match"]
        and zb_yes["swar_zero_lanes"] == (1, 5)
        and zb_no["exact_match"]
        and zb_no["swar_zero_lanes"] == ()
        and xs3_ok
        and brent_ok
    )

    # 6. Topology-emergent Mersenne tessellation + localization + continuous delta stream
    stream_a = [12, 300, 45, 900, 17, 1024, 55, 77, 13, 88, 250, 9]
    stream_b = list(stream_a)
    stream_b[3] ^= 0x20
    stream_b[10] ^= 0x01
    tess = emergent_mersenne_tessellate(stream_a)
    loc = emergent_mersenne_localize(stream_a, stream_b)
    frames = [0x100, 0x100, 0x100, 0x10F, 0x10F, 0x10F, 0x10F, 0x133, 0x133]
    dstream = continuous_delta_stream(frames)
    emergent_ok = (
        tess["derived_mersenne_width"] == 15  # 1024 needs 11 bits -> auto-sizes to Mersenne 15
        and loc["localization_exact"]
        and loc["localized_indices"] == (3, 10)
        and dstream["skipped_static_frames"] == 6
        and dstream["routed_delta_count"] == 2
        and dstream["exact_roundtrip"]
    )

    # 7. Multi-pitch phase dissolution + layout-before-value separation (BGRA vs RGBA + value-fault twin)
    periodic_7 = [((i % 7) * 10 + 3) for i in range(42)]
    phase = coprime_phase_dissolve(periodic_7)
    rgba = [10, 20, 30, 255, 40, 50, 60, 255, 70, 80, 90, 255]
    bgra = [30, 20, 10, 255, 60, 50, 40, 255, 90, 80, 70, 255]
    bgra_corrupt = list(bgra)
    bgra_corrupt[4] ^= 0x11
    lay_pure = audit_layout_vs_value_middle(rgba, bgra, lane_width=4)
    lay_mixed = audit_layout_vs_value_middle(rgba, bgra_corrupt, lane_width=4)
    vision_ok = (
        phase["lcm_period"] == 15015
        and phase["dominant_pitch"] == 7
        and phase["exact_periodic_lock"]
        and phase["wht_involution_exact"]
        and lay_pure["verdict"] == "PURE_LAYOUT_DISPLACEMENT"
        and lay_pure["best_layout_permutation"] == (2, 1, 0, 3)
        and lay_mixed["verdict"] == "LAYOUT_PLUS_VALUE_FAULT"
        and lay_mixed["residual_value_mismatches"] == 1
    )

    # 8. Carry-free RRNS CRT membrane (100% single-channel heal + multi-channel unresolved twin)
    crt_clean = rrns_crt_membrane(142857)
    crt_single_ok = all(
        rrns_crt_membrane(142857, perturbations=[(ch, 3)])["status"] == "SINGLE_CHANNEL_HEALED"
        and rrns_crt_membrane(142857, perturbations=[(ch, 3)])["named_channel"] == ch
        and rrns_crt_membrane(142857, perturbations=[(ch, 3)])["exact_recovery"]
        for ch in range(7)
    )
    crt_multi_twin = rrns_crt_membrane(142857, perturbations=[(0, 5), (3, 4)])
    crt_ok = (
        crt_clean["status"] == "IN_EQUIPOISE"
        and crt_single_ok
        and crt_multi_twin["status"] == "UNRESOLVED_MULTI_CHANNEL"
        and crt_multi_twin["unresolved"]
    )

    # 9. Self-consistency fixed-point (consistent vs inconsistent twin) + live package self-audit
    fp_good = audit_self_consistency_fixed_point(
        policy_fn=lambda s: (s + 3) % 7,
        initial_state=1,
        step_fn=lambda s, a: a,
        eval_fn=lambda s, fut: fut[0],
    )
    fp_bad_twin = audit_self_consistency_fixed_point(
        policy_fn=lambda s: (s + 1) % 7,
        initial_state=1,
        step_fn=lambda s, a: (s + 2) % 7,
        eval_fn=lambda s, fut: fut[0],
    )
    self_cons_ok = (
        fp_good["closed_organically"]
        and fp_good["cycle_length"] == 7
        and fp_good["self_consistent"]
        and (not fp_bad_twin["self_consistent"])
        and fp_bad_twin["first_disagreement"] is not None
    )

    pkg_audit = self_audit_package()

    all_exact = (
        arith_exact
        and eac_ok
        and crossing_ok
        and secded_ok
        and swar_ok
        and emergent_ok
        and vision_ok
        and crt_ok
        and self_cons_ok
        and pkg_audit["all_exact"]
    )
    return {
        "pure_bitwise_arithmetic_exact": arith_exact,
        "cyclic_eac_distinct_zeros_exact": eac_ok,
        "universal_16op_crossing_self_classification_exact": crossing_ok,
        "dynamic_width_m_secded_exact": secded_ok,
        "swar_alignment_brent_xs3_exact": swar_ok,
        "emergent_mersenne_and_delta_stream_exact": emergent_ok,
        "coprime_phase_and_layout_separation_exact": vision_ok,
        "rrns_crt_membrane_exact": crt_ok,
        "fixed_point_self_consistency_exact": self_cons_ok,
        "package_self_audit": pkg_audit,
        "all_exact": all_exact,
    }


__all__ = [
    "alignment_absorbs_carry",
    "audit_bitspace_playdough",
    "audit_layout_vs_value_middle",
    "audit_self_consistency_fixed_point",
    "bit_add",
    "bit_dec",
    "bit_inc",
    "bit_lt",
    "bit_mask",
    "bit_neg",
    "bit_sub",
    "classify_binary_operator",
    "continuous_delta_stream",
    "coprime_phase_dissolve",
    "dynamic_h_syndrome",
    "dynamic_secded_decode",
    "dynamic_secded_encode",
    "eac_add",
    "eac_double",
    "eac_neg",
    "eac_sub",
    "emergent_mersenne_localize",
    "emergent_mersenne_tessellate",
    "emergent_mersenne_width",
    "h_index_onehot",
    "has_zero_byte_carry_free",
    "highest_bit",
    "is_brent_repunit",
    "kogge_stone_carry",
    "live_lean_theorem_inventory",
    "lowest_bit",
    "mersenne_mod_fold",
    "mirror_bits",
    "mirror_displacement_class",
    "nz_mask",
    "prefix_and",
    "rrns_crt_membrane",
    "self_audit_package",
    "smear_dn",
    "smear_up",
    "universal_crossing_lens",
    "walsh_hadamard_exact_Z",
    "xs3_nibble_adjust",
]
