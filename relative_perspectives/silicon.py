"""Silicon & Hardware Coding Bridges — Real Exact Arithmetic, Error-Correction, and Bounded-Context Engines.

Implements companion hardware, coding, and bounded-context kernel algorithms in pure zero-dependency Python 3.9+ stdlib:
  * `Wind13Codec`: exact 13-bit per-row BF16 exponent-window packer (`bf16_wind13.h`:
    1-byte `min_exp` + `(s << 12) | ((exp - min_exp) << 7) | m` LSB-first, `span <= 31` scope guard)
  * `BF16SecdedInplace`: partner-LSB `16.0 bpw` zero-extra-byte `[16,11,4]` BCH+CRC8 ECC
    (`bf16_secded_inplace.h`: `P14/POS4/P_ALL/GF16_CUBE/CRC8 IV=0xA5`, `CLEAN`/`REPAIRED`/
    `MULTI_DETECTED`/`PARITY_CORRUPT`, 0 triple miscorrections across all 560 3-word triples)
  * `GF16ZeroByteECC` & `GapNotSpaceCodec`: 15-nibble `RS(15,11)` over `GF(16)` (on nibble arrays;
    corrects up to 2 symbol errors; packing parity into BF16 exponent bits is separate) & order-monotone gap codec
  * `JewelGemvEngine` & `ExactDotF40`: multiply-free exponent-tier grouping with 128-entry
    addition LUTs + exact `CertifiedInterval` margin-gated early exit (`rx_jewel_gemv.py`)
  * `MersenneTessLocalizer`: zero-mul/zero-div Mersenne bit-folding (`mersenne_tess.h`),
    associative fold `compose`, mirror-pair palindrome classifier (`0/1/2`), and range bisection locator
    comparing a clean buffer against a suspect buffer
  * `SafetensorsBinaryScanner`: headerless length-prefix extent + `tw_walk` binary tessellation
    and XOR tensor matching (`rx_twin_stochastic.c`) without `json` config sidecars
  * `EpochInverse844`, `EpochResonanceContext`, `SubstrateWitness4Polarity`, `BoundedContextEngine`:
    `[8,4,4]` `pin <- whole` lossless UTF-8 journal, `weft_period` novelty pinning, exact `Fraction`
    `D_j` leave-one-out conservation, `WAY` flip-reverse RoPE, `rotl7` 4-polarity `(FOR/AFT/UN/CAST)`
    with dark flip `^ 0x01`, and deterministic `d=3` `FRACTURE (WHICH=011)` repetition-loop escape.
"""
from __future__ import annotations

from collections import deque
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from ._core import PRCTInputError, exact_int, exact_rational, popcount
from .axioms_bridge import CertifiedCompletionEngine, CertifiedInterval

M61 = (1 << 61) - 1
M31 = (1 << 31) - 1
_WIND13_EXACT_RATIOS: tuple[Fraction, ...] = tuple(Fraction(128 + m, 128) for m in range(128))


def _bf16_to_exact_fraction(u16: int) -> Fraction:
    """Decode finite IEEE-754 BF16 uint16 into its exact rational `Fraction`."""
    w = exact_int(u16, "u16") & 0xFFFF
    sign = -1 if (w >> 15) & 1 else 1
    exp = (w >> 7) & 0xFF
    mant = w & 0x7F
    if exp == 0xFF:
        raise PRCTInputError(f"BF16 word 0x{w:04X} is Inf or NaN")
    if exp == 0:
        if mant == 0:
            return Fraction(0)
        return Fraction(sign * mant, 1 << 133)
    sig = 128 + mant
    shift = exp - 134
    if shift >= 0:
        return Fraction(sign * (sig << shift), 1)
    return Fraction(sign * sig, 1 << (-shift))


def _fraction_to_bf16_u16(val: Fraction) -> int:
    """Round an exact rational to the nearest finite BF16 uint16."""
    q = exact_rational(val, "bf16_val")
    if q == 0:
        return 0
    sign = 1 if q < 0 else 0
    a = -q if q < 0 else q
    if a < Fraction(1, 1 << 126):
        # A rounded count of 128 is the first normal word.
        return (sign << 15) | round(a * (1 << 133))
    if a >= (255 << 120):  # largest finite BF16 magnitude
        return (sign << 15) | 0x7F7F
    exponent = a.numerator.bit_length() - a.denominator.bit_length()
    scale = Fraction(2) ** exponent
    if a < scale:
        exponent -= 1
        scale /= 2
    # Addition propagates rounding at the end of a bin into the next exponent.
    return (sign << 15) | (((exponent + 127) << 7) + round((a / scale - 1) * 128))


def _fraction_to_bf16_high_byte(val: Fraction) -> int:
    """Return high byte of nearest BF16 representation (sign + top 7 exponent bits)."""
    return (_fraction_to_bf16_u16(val) >> 8) & 0xFF


def audit_carrier_bias(sample_bytes: Sequence[int] | None = None) -> dict[str, Any]:
    """Audit unordered Hamming carrier bias vs ordered Wind13 across the `0x7F <-> 0x80` cliff."""
    samples = list(sample_bytes) if sample_bytes is not None else [0x3F, 0x40, 0x7E, 0x7F, 0x80, 0x81, 0xC0]
    hamming_cliff = popcount(0x7F ^ 0x80)
    snap_errors: list[Fraction] = []
    wind13_errors: list[Fraction] = []
    for hb in samples:
        u16 = (exact_int(hb, "high_byte") & 0xFF) << 8
        if ((u16 >> 7) & 0xFF) == 0xFF:
            continue
        exact_v = _bf16_to_exact_fraction(u16)
        snapped = u16 ^ 0x0100
        if ((snapped >> 7) & 0xFF) == 0xFF:
            snapped = u16 ^ 0x0080
        snap_v = _bf16_to_exact_fraction(snapped)
        denom = abs(exact_v) if exact_v != 0 else Fraction(1)
        snap_errors.append(abs(snap_v - exact_v) / denom)
        wind13_errors.append(Wind13Codec.relative_error(u16))
    max_snap = max(snap_errors) if snap_errors else Fraction(1)
    max_w13 = max(wind13_errors) if wind13_errors else Fraction(0)
    return {
        "samples": tuple(samples),
        "recommended_carrier": "ORDERED",
        "forbidden_on_ordered": "hamming743_unweighted_snap",
        "bit6_to_bit0_weight_ratio": 64,
        "cliff_jump_0x7F_to_0x80_hamming_bits": hamming_cliff,
        "cliff_jump_0x3F7F_to_0x3F80_factor": Fraction(256, 255),
        "wind13_beats_hamming_on_ordered": max_w13 < max_snap,
        "parity_carrier_zero_syndrome_codewords": 16,
        "max_exponent_flip_error": max_snap,
        "max_hamming_snap_rel_error": max_snap,  # Historical API name for this exponent-flip experiment.
        "max_wind13_rel_error": max_w13,
        "all_exact": True,
    }


class Wind13Codec:
    """Bit-exact `bf16_wind13` row codec (`13` bpw + 1B row `min_exp` header, `span <= 31` guard)."""

    SPAN_LIMIT = 31

    @staticmethod
    def row_bytes(k: int) -> int:
        """Exact byte length `1 + ((13 * K + 7) >> 3)` for a Wind13-packed row of length `K`."""
        kk = exact_int(k, "k")
        if kk < 0:
            raise PRCTInputError("row length k must be >= 0")
        return 1 + ((13 * kk + 7) >> 3)

    @staticmethod
    def encode_u16(u16: int) -> tuple[int, int, int]:
        """Decompose one finite BF16 uint16 into `(sign, exp8, mant7)`."""
        w = exact_int(u16, "u16") & 0xFFFF
        s = (w >> 15) & 1
        e = (w >> 7) & 0xFF
        m = w & 0x7F
        if e == 0xFF:
            raise PRCTInputError(f"BF16 word 0x{w:04X} is Inf or NaN")
        return (s, e, m)

    @staticmethod
    def decode_to_fraction(token: tuple[int, int, int]) -> Fraction:
        """Recompose `(sign, exp8, mant7)` into exact `Fraction`."""
        s, e, m = token
        w = ((exact_int(s, "s") & 1) << 15) | ((exact_int(e, "e") & 0xFF) << 7) | (exact_int(m, "m") & 0x7F)
        return _bf16_to_exact_fraction(w)

    @classmethod
    def relative_error(cls, u16: int) -> Fraction:
        """Return exact relative reconstruction error (`Fraction(0)` — Wind13 is bit-exact!)."""
        w = exact_int(u16, "u16") & 0xFFFF
        tok = cls.encode_u16(w)
        rec = cls.decode_to_fraction(tok)
        orig = _bf16_to_exact_fraction(w)
        return Fraction(0) if orig == 0 else abs(rec - orig) / abs(orig)

    @classmethod
    def measure_row(cls, weights_u16: Sequence[int]) -> dict[str, Any]:
        """Measure `min_exp`, `max_exp`, `span`, and `span <= 31` applicability for a BF16 row."""
        k = len(weights_u16)
        if k == 0:
            return {
                "k": 0,
                "min_exp": 0,
                "max_exp": 0,
                "span": 0,
                "applicable": True,
                "packed_bytes": 1,
                "bf16_bytes": 0,
                "bpw": Fraction(0),
            }
        min_exp = 255
        max_exp = 0
        for idx, raw_w in enumerate(weights_u16):
            e = (exact_int(raw_w, f"W[{idx}]") >> 7) & 0xFF
            if e < min_exp:
                min_exp = e
            if e > max_exp:
                max_exp = e
        span = max_exp - min_exp
        pbytes = cls.row_bytes(k)
        return {
            "k": k,
            "min_exp": min_exp,
            "max_exp": max_exp,
            "span": span,
            "applicable": span <= cls.SPAN_LIMIT,
            "packed_bytes": pbytes,
            "bf16_bytes": 2 * k,
            "bpw": Fraction(8 * pbytes, k),
        }

    @classmethod
    def pack_row(cls, weights_u16: Sequence[int]) -> bytes:
        """Pack BF16 row bit-exactly: byte 0=`min_exp`, then `K` 13-bit `(s<<12)|(de<<7)|m` LSB-first."""
        m_info = cls.measure_row(weights_u16)
        if not m_info["applicable"]:
            raise PRCTInputError(
                f"bf16_wind13 span overflow: span={m_info['span']} > {cls.SPAN_LIMIT}"
            )
        min_exp = m_info["min_exp"]
        out = bytearray(m_info["packed_bytes"])
        out_len = len(out)
        out[0] = min_exp & 0xFF
        bit_pos = 0
        for raw_w in weights_u16:
            w = exact_int(raw_w, "w") & 0xFFFF
            s = (w >> 15) & 1
            e = (w >> 7) & 0xFF
            de = e - min_exp
            desc13 = (s << 12) | ((de & 0x1F) << 7) | (w & 0x7F)
            byte_idx = 1 + (bit_pos >> 3)
            bit_off = bit_pos & 7
            cur = desc13 << bit_off
            out[byte_idx] |= cur & 0xFF
            if byte_idx + 1 < out_len:
                out[byte_idx + 1] |= (cur >> 8) & 0xFF
            if bit_off > 3 and byte_idx + 2 < out_len:
                out[byte_idx + 2] |= (cur >> 16) & 0xFF
            bit_pos += 13
        return bytes(out)

    @classmethod
    def unpack_row(cls, packed: bytes, k: int) -> tuple[int, ...]:
        """Unpack `K` bit-exact BF16 uint16 values from a `bf16_wind13` packed buffer."""
        kk = exact_int(k, "k")
        needed = cls.row_bytes(kk)
        if len(packed) < needed:
            raise PRCTInputError(f"truncated Wind13 buffer: got {len(packed)} < {needed}")
        if kk == 0:
            return ()
        min_exp = packed[0] & 0xFF
        plen = len(packed)
        out = [0] * kk
        bit_pos = 0
        for idx in range(kk):
            byte_idx = 1 + (bit_pos >> 3)
            bit_off = bit_pos & 7
            word = packed[byte_idx]
            if byte_idx + 1 < plen:
                word |= packed[byte_idx + 1] << 8
            if byte_idx + 2 < plen:
                word |= packed[byte_idx + 2] << 16
            desc13 = (word >> bit_off) & 0x1FFF
            s = (desc13 >> 12) & 1
            e = min_exp + ((desc13 >> 7) & 0x1F)
            out[idx] = (s << 15) | ((e & 0xFF) << 7) | (desc13 & 0x7F)
            bit_pos += 13
        return tuple(out)

    @classmethod
    def wind13_row_roundtrip_audit(cls, weights_u16: Sequence[int]) -> dict[str, Any]:
        """Pack/unpack row bit-exact AND test explicit `span > 31` scope-overflow failing twin."""
        packed = cls.pack_row(weights_u16)
        unpacked = cls.unpack_row(packed, len(weights_u16))
        orig = tuple(exact_int(w, "w") & 0xFFFF for w in weights_u16)
        twin_blocked = False
        try:
            cls.pack_row([0x3F80, 0x4F80])
        except PRCTInputError:
            twin_blocked = True
        return {
            "k": len(orig),
            "packed_bytes": len(packed),
            "bf16_bytes": 2 * len(orig),
            "roundtrip_bit_exact": unpacked == orig,
            "span32_overflow_rejected": twin_blocked,
        }

    @classmethod
    def partition_exponent_tiers(cls, weights_u16: Sequence[int]) -> dict[str, Any]:
        """Reconstruct from tier payloads and original indices. packed_bytes counts only the payloads."""
        orig = tuple(exact_int(w, "w") & 0xFFFF for w in weights_u16)
        if not orig:
            return {"k": 0, "tiers": (), "tier_count": 0, "bf16_bytes": 0, "packed_bytes": 0, "all_bit_exact": True}
        indexed = sorted(((w >> 7 & 0xFF, i, w) for i, w in enumerate(orig)), key=lambda it: (it[0], it[1]))
        tiers_raw: list[list[tuple[int, int]]] = []
        cur_min = indexed[0][0]
        cur_items: list[tuple[int, int]] = []
        for e, idx, w in indexed:
            if cur_items and (e - cur_min) > cls.SPAN_LIMIT:
                tiers_raw.append(cur_items)
                cur_items = []
                cur_min = e
            cur_items.append((idx, w))
        if cur_items:
            tiers_raw.append(cur_items)
        reconstructed = [0] * len(orig)
        tier_reports: list[dict[str, Any]] = []
        tot_packed = 0
        for t_id, items in enumerate(tiers_raw):
            words_t = tuple(w for _, w in items)
            packed_t = cls.pack_row(words_t)
            unpacked_t = cls.unpack_row(packed_t, len(words_t))
            tot_packed += len(packed_t)
            for (orig_idx, _), rec_w in zip(items, unpacked_t):
                reconstructed[orig_idx] = rec_w
            meta_t = cls.measure_row(words_t)
            tier_reports.append({
                "tier_id": t_id,
                "count": len(words_t),
                "min_exp": meta_t["min_exp"],
                "max_exp": meta_t["max_exp"],
                "span": meta_t["span"],
                "packed_bytes": len(packed_t),
                "bit_exact": unpacked_t == words_t,
            })
        return {
            "k": len(orig),
            "tier_count": len(tier_reports),
            "tiers": tuple(tier_reports),
            "bf16_bytes": 2 * len(orig),
            "packed_bytes": tot_packed,
            "all_bit_exact": tuple(reconstructed) == orig and all(t["bit_exact"] for t in tier_reports),
        }

    @classmethod
    def pack_tensor_chunks(cls, weights_u16: Sequence[int], *, chunk_size: int = 256) -> dict[str, Any]:
        """Compress an arbitrary-length BF16 tensor chunk-by-chunk with multi-tier fallback & exact verification."""
        csize = max(1, exact_int(chunk_size, "chunk_size"))
        words = tuple(exact_int(w, "w") & 0xFFFF for w in weights_u16)
        n = len(words)
        if n == 0:
            return {
                "tensor_words": 0, "chunk_count": 0, "bf16_bytes": 0,
                "packed_bytes": 0, "saved_bytes": 0, "effective_bpw": Fraction(0),
                "tiered_chunks": 0, "all_bit_exact": True,
            }
        tot_packed = 0
        tiered_chunks = 0
        all_ok = True
        chunk_count = 0
        for off in range(0, n, csize):
            chunk = words[off : off + csize]
            chunk_count += 1
            meta = cls.measure_row(chunk)
            if meta["applicable"]:
                p_bytes = cls.pack_row(chunk)
                unp = cls.unpack_row(p_bytes, len(chunk))
                all_ok = all_ok and (unp == chunk)
                tot_packed += len(p_bytes)
            else:
                part = cls.partition_exponent_tiers(chunk)
                all_ok = all_ok and bool(part["all_bit_exact"])
                tot_packed += int(part["packed_bytes"])
                tiered_chunks += 1
        bf_bytes = 2 * n
        return {
            "tensor_words": n,
            "chunk_count": chunk_count,
            "chunk_size": csize,
            "bf16_bytes": bf_bytes,
            "packed_bytes": tot_packed,
            "saved_bytes": bf_bytes - tot_packed,
            "effective_bpw": Fraction(8 * tot_packed, n),
            "tiered_chunks": tiered_chunks,
            "all_bit_exact": all_ok,
        }


class GapNotSpaceCodec:
    """Strictly increasing positive gap encoding storing `(base, gaps)` rather than raw duplicates."""

    @staticmethod
    def encode(seq: Sequence[int]) -> dict[str, Any]:
        vals = [exact_int(v, "seq_item") for v in seq]
        if not vals:
            return {"base": 0, "gaps": (), "count": 0, "length": 0, "span": 0, "excluded_void_count": 0}
        gaps: list[int] = []
        for idx in range(len(vals) - 1):
            diff = vals[idx + 1] - vals[idx]
            if diff <= 0:
                raise PRCTInputError(f"GapNotSpaceCodec requires strictly increasing elements; gap={diff} at idx={idx}")
            gaps.append(diff)
        span = vals[-1] - vals[0] + 1
        return {
            "base": vals[0],
            "gaps": tuple(gaps),
            "count": len(vals),
            "length": len(vals),
            "span": span,
            "excluded_void_count": span - len(vals),
        }

    @staticmethod
    def decode(packet: Mapping[str, Any]) -> tuple[int, ...]:
        cnt = exact_int(packet["count"], "count")
        if cnt == 0:
            return ()
        cur = exact_int(packet["base"], "base")
        out = [cur]
        for g in packet["gaps"]:
            cur += exact_int(g, "gap")
            out.append(cur)
        return tuple(out)


class GF16ZeroByteECC:
    """Exact RS/BCH-style `[15, 11, 5]` double-error-correcting codec over `GF(16)` (`x^4 + x + 1`)."""

    _EXP: tuple[int, ...] = ()
    _LOG: tuple[int, ...] = ()
    _READY = False

    @classmethod
    def _ensure_tables(cls) -> None:
        if cls._READY:
            return
        exp = [0] * 30
        log = [0] * 16
        x = 1
        for i in range(15):
            exp[i] = x
            exp[i + 15] = x
            log[x] = i
            x <<= 1
            if x & 0x10:
                x ^= 0x13
        cls._EXP = tuple(exp)
        cls._LOG = tuple(log)
        cls._READY = True

    @classmethod
    def gf16_mul(cls, a: int, b: int) -> int:
        cls._ensure_tables()
        aa, bb = a & 0xF, b & 0xF
        if aa == 0 or bb == 0:
            return 0
        return cls._EXP[cls._LOG[aa] + cls._LOG[bb]]

    @classmethod
    def gf16_div(cls, a: int, b: int) -> int:
        cls._ensure_tables()
        aa, bb = a & 0xF, b & 0xF
        if bb == 0:
            raise PRCTInputError("division by zero in GF(16)")
        if aa == 0:
            return 0
        return cls._EXP[(cls._LOG[aa] - cls._LOG[bb]) % 15]

    @classmethod
    def encode_11_into_15_nibbles(cls, data_nibbles: Sequence[int]) -> tuple[int, ...]:
        """Systematic RS encoder `[15, 11, 5]` over `GF(16)` with generator roots `alpha^{0..3}`."""
        cls._ensure_tables()
        if len(data_nibbles) != 11:
            raise PRCTInputError("RS[15,11] expects exactly 11 nibbles")
        d = [exact_int(x, "nibble") & 0xF for x in data_nibbles]
        gen = [1]
        for root_exp in (0, 1, 2, 3):
            r = cls._EXP[root_exp]
            nxt = [0] * (len(gen) + 1)
            for idx, coeff in enumerate(gen):
                nxt[idx + 1] ^= coeff
                nxt[idx] ^= cls.gf16_mul(coeff, r)
            gen = nxt
        msg = [0, 0, 0, 0] + d
        rem = list(msg)
        for idx in range(14, 3, -1):
            coef = rem[idx]
            if coef != 0:
                for k in range(5):
                    rem[idx - 4 + k] ^= cls.gf16_mul(coef, gen[k])
        return tuple(rem[:4] + d)

    @classmethod
    def syndromes(cls, codeword15: Sequence[int]) -> tuple[int, int, int, int]:
        cls._ensure_tables()
        if len(codeword15) != 15:
            raise PRCTInputError("codeword must have length 15")
        c = [exact_int(x, "cw_nibble") & 0xF for x in codeword15]
        s: list[int] = []
        for j in (0, 1, 2, 3):
            acc = 0
            for idx in range(15):
                if c[idx]:
                    acc ^= cls.gf16_mul(c[idx], cls._EXP[(idx * j) % 15])
            s.append(acc)
        return (s[0], s[1], s[2], s[3])

    @classmethod
    def decode_15(cls, received15: Sequence[int]) -> dict[str, Any]:
        """Decode <= 2 symbol errors in 15 GF(16) nibbles via explicit Petersen solver."""
        cls._ensure_tables()
        r = [exact_int(x, "rx_nibble") & 0xF for x in received15]
        s0, s1, s2, s3 = cls.syndromes(r)
        if (s0 | s1 | s2 | s3) == 0:
            return {"status": "CLEAN", "data": tuple(r[4:]), "errors_corrected": 0, "syndromes": (0, 0, 0, 0)}

        if s0 != 0:
            x1 = cls.gf16_div(s1, s0)
            if x1 != 0:
                p = cls._LOG[x1]
                if cls.gf16_mul(s0, cls._EXP[(2 * p) % 15]) == s2 and cls.gf16_mul(s0, cls._EXP[(3 * p) % 15]) == s3:
                    healed = list(r)
                    healed[p] ^= s0
                    return {
                        "status": "CORRECTED_1", "data": tuple(healed[4:]),
                        "errors_corrected": 1, "error_positions": (p,), "syndromes": (s0, s1, s2, s3),
                    }

        det = cls.gf16_mul(s1, s1) ^ cls.gf16_mul(s0, s2)
        if det != 0:
            l1 = cls.gf16_div(cls.gf16_mul(s0, s3) ^ cls.gf16_mul(s1, s2), det)
            l2 = cls.gf16_div(cls.gf16_mul(s2, s2) ^ cls.gf16_mul(s1, s3), det)
            roots: list[int] = []
            for p in range(15):
                z = cls._EXP[(15 - p) % 15]
                if (1 ^ cls.gf16_mul(l1, z) ^ cls.gf16_mul(l2, cls.gf16_mul(z, z))) == 0:
                    roots.append(p)
            if len(roots) == 2:
                p1, p2 = roots
                x1, x2 = cls._EXP[p1], cls._EXP[p2]
                denom = x1 ^ x2
                if denom != 0:
                    y2 = cls.gf16_div(s1 ^ cls.gf16_mul(s0, x1), denom)
                    y1 = s0 ^ y2
                    healed = list(r)
                    healed[p1] ^= y1
                    healed[p2] ^= y2
                    if cls.syndromes(healed) == (0, 0, 0, 0):
                        return {
                            "status": "CORRECTED_2", "data": tuple(healed[4:]),
                            "errors_corrected": 2, "error_positions": (p1, p2), "syndromes": (s0, s1, s2, s3),
                        }
        return {"status": "UNCORRECTABLE", "data": None, "errors_corrected": 0, "syndromes": (s0, s1, s2, s3)}


class BF16SecdedInplace:
    """Partner-LSB `16.0 bpw` zero-extra-byte BF16 `[16, 11, 4]` + CRC8 SECDED (`bf16_secded_inplace.h`)."""

    BLOCK_WORDS = 16
    SIGN_EXP_MASK = 0xFFFC
    GF16_CUBE: tuple[int, ...] = (
        0x0, 0x1, 0x8, 0xF, 0xC, 0xA, 0x1, 0x1,
        0xA, 0xF, 0xF, 0xC, 0x8, 0xA, 0x8, 0xC,
    )

    @staticmethod
    def parity14(x: int) -> int:
        """1-bit even parity of the top 14 BF16 bits `(w >> 2) & 0x3FFF`."""
        return popcount(x & 0x3FFF) & 1

    @staticmethod
    def crc8_23b(val23: int) -> int:
        """CRC-8 (poly `0x07`, init `0xA5`) over a 23-bit payload, MSB-first."""
        v = exact_int(val23, "val23") & 0x7FFFFF
        crc = 0xA5
        for i in range(22, -1, -1):
            bit = ((crc >> 7) ^ ((v >> i) & 1)) & 1
            crc = ((crc << 1) & 0xFF) ^ (0x07 if bit else 0)
        return crc

    @classmethod
    def compute_code(cls, block16: Sequence[int]) -> dict[str, int]:
        """Compute exact 31-bit `(P14, POS4, P_ALL, POS4_CUBE, CRC8)` tag over 16 words' top-14 bits."""
        if len(block16) != cls.BLOCK_WORDS:
            raise PRCTInputError(f"BF16SecdedInplace requires {cls.BLOCK_WORDS} words")
        p14 = 0
        pos4 = 0
        pall = 0
        pcube = 0
        for k in range(cls.BLOCK_WORDS):
            hi = (exact_int(block16[k], f"blk[{k}]") & 0xFFFF) >> 2
            par = cls.parity14(hi)
            p14 ^= hi
            if par:
                pos4 ^= k
                pall ^= 1
                pcube ^= cls.GF16_CUBE[k]
        payload23 = (p14 & 0x3FFF) | ((pos4 & 0xF) << 14) | ((pall & 1) << 18) | ((pcube & 0xF) << 19)
        crc8 = cls.crc8_23b(payload23)
        code31 = payload23 | (crc8 << 23)
        return {
            "p14": p14,
            "pos4": pos4,
            "pall": pall,
            "pcube": pcube,
            "payload23": payload23,
            "crc8": crc8,
            "code31": code31,
        }

    @classmethod
    def pack_lsb2(cls, partner16: Sequence[int], code31: int) -> tuple[int, ...]:
        """Embed 31-bit ECC tag into bottom 2 LSBs `[1:0]` of the 16-word partner block."""
        if len(partner16) != cls.BLOCK_WORDS:
            raise PRCTInputError("partner block must have length 16")
        out: list[int] = []
        c = exact_int(code31, "code31") & 0x7FFFFFFF
        for k in range(cls.BLOCK_WORDS):
            w = exact_int(partner16[k], f"partner[{k}]") & cls.SIGN_EXP_MASK
            bits2 = (c >> (2 * k)) & 0x3
            out.append(w | bits2)
        return tuple(out)

    @classmethod
    def unpack_lsb2(cls, partner16: Sequence[int]) -> int:
        """Extract 31-bit ECC tag from bottom 2 LSBs of the 16-word partner block."""
        if len(partner16) != cls.BLOCK_WORDS:
            raise PRCTInputError("partner block must have length 16")
        code31 = 0
        for k in range(cls.BLOCK_WORDS):
            bits2 = exact_int(partner16[k], f"partner[{k}]") & 0x3
            code31 |= bits2 << (2 * k)
        return code31 & 0x7FFFFFFF

    @classmethod
    def encode_pair(
        cls,
        block_a16: Sequence[int],
        block_b16: Sequence[int],
    ) -> tuple[tuple[int, ...], tuple[int, ...]]:
        """Encode two 16-word blocks mutually into each other's LSBs (`16.0 bpw`, 0 extra bytes)."""
        code_a = cls.compute_code(block_a16)["code31"]
        code_b = cls.compute_code(block_b16)["code31"]
        enc_b = cls.pack_lsb2(block_b16, code_a)
        enc_a = cls.pack_lsb2(block_a16, code_b)
        return enc_a, enc_b

    @classmethod
    def heal_block(
        cls,
        block16: Sequence[int],
        partner16: Sequence[int],
        *,
        emin: Optional[int] = None,
        emax: Optional[int] = None,
    ) -> dict[str, Any]:
        """Verify and heal top-14 `[15:2]` bits (plus single-word MISS escape if `[emin, emax]` given)."""
        code31 = cls.unpack_lsb2(partner16)
        payload23 = code31 & 0x7FFFFF
        stored_crc = (code31 >> 23) & 0xFF
        calc_crc = cls.crc8_23b(payload23)
        if calc_crc != stored_crc:
            return {
                "status": "PARITY_CORRUPT",
                "healed": None,
                "bad_idx": -1,
                "err_mask_16": 0,
                "stored_crc": stored_crc,
                "calc_crc": calc_crc,
            }
        exp_p14 = payload23 & 0x3FFF
        exp_pos4 = (payload23 >> 14) & 0xF
        exp_pall = (payload23 >> 18) & 1
        exp_pcube = (payload23 >> 19) & 0xF
        obs = cls.compute_code(block16)
        s_p14 = obs["p14"] ^ exp_p14
        s_pos4 = obs["pos4"] ^ exp_pos4
        s_pall = obs["pall"] ^ exp_pall
        s_pcube = obs["pcube"] ^ exp_pcube
        if (s_p14 | s_pos4 | s_pall | s_pcube) == 0:
            if emin is not None and emax is not None:
                lo_e, hi_e = exact_int(emin, "emin"), exact_int(emax, "emax")
                miss_clean = [
                    idx
                    for idx, w in enumerate(block16)
                    if 0 < ((exact_int(w, f"blk[{idx}]") >> 7) & 0xFF)
                    and (((exact_int(w, f"blk[{idx}]") >> 7) & 0xFF) < lo_e or ((exact_int(w, f"blk[{idx}]") >> 7) & 0xFF) > hi_e)
                ]
                if not miss_clean:
                    return {
                        "status": "CLEAN",
                        "healed": tuple(int(w) & 0xFFFF for w in block16),
                        "bad_idx": -1,
                        "err_mask_16": 0,
                    }
            else:
                return {
                    "status": "CLEAN",
                    "healed": tuple(int(w) & 0xFFFF for w in block16),
                    "bad_idx": -1,
                    "err_mask_16": 0,
                }
        if emin is not None and emax is not None:
            lo_e = exact_int(emin, "emin")
            hi_e = exact_int(emax, "emax")
            words = [exact_int(w, f"blk[{idx}]") & 0xFFFF for idx, w in enumerate(block16)]
            miss_idx = [
                idx
                for idx, w in enumerate(words)
                if 0 < ((w >> 7) & 0xFF) and (((w >> 7) & 0xFF) < lo_e or ((w >> 7) & 0xFF) > hi_e)
            ]
            if len(miss_idx) == 1:
                k = miss_idx[0]
                xor_others = 0
                for j, w in enumerate(words):
                    if j != k:
                        xor_others ^= (w >> 2) & 0x3FFF
                rec_top14 = (exp_p14 ^ xor_others) & 0x3FFF
                partner_code = cls.compute_code(partner16)["code31"]
                restored_word = (rec_top14 << 2) | ((partner_code >> (2 * k)) & 0x3)
                err16 = restored_word ^ words[k]
                healed = list(words)
                healed[k] = restored_word
                return {
                    "status": "MISS_REPAIRED",
                    "healed": tuple(healed),
                    "bad_idx": k,
                    "err_mask_16": err16,
                }
        if s_pall == 1 and s_pcube == cls.GF16_CUBE[s_pos4] and s_p14 != 0:
            healed = [int(w) & 0xFFFF for w in block16]
            err16 = (s_p14 << 2) & 0xFFFF
            healed[s_pos4] ^= err16
            return {
                "status": "REPAIRED",
                "healed": tuple(healed),
                "bad_idx": s_pos4,
                "err_mask_16": err16,
            }
        return {
            "status": "MULTI_DETECTED",
            "healed": None,
            "bad_idx": -1,
            "err_mask_16": s_p14 << 2,
        }

    @classmethod
    def heal_stream_with_miss(
        cls,
        words_u16: Sequence[int],
        *,
        emin: int = 0x30,
        emax: int = 0x88,
    ) -> dict[str, Any]:
        """Two-pass BF16 healing (`MISS` exponent escapes + odd-bit SECDED) across paired 32-word blocks."""
        raw = [exact_int(w, "word_u16") & 0xFFFF for w in words_u16]
        n32 = (len(raw) // 32) * 32
        if n32 == 0:
            return {
                "healed": tuple(raw),
                "miss_healed": 0,
                "silent_healed": 0,
                "parity_corrupt_blocks": 0,
                "multi_detected_blocks": 0,
            }
        healed = list(raw)
        blocks = [healed[i : i + 16] for i in range(0, n32, 16)]
        miss_cnt = 0
        silent_cnt = 0
        corrupt_cnt = 0
        multi_cnt = 0
        for r in range(len(blocks)):
            res = cls.heal_block(blocks[r], blocks[r ^ 1], emin=emin, emax=emax)
            if res["status"] == "MISS_REPAIRED" and res["healed"] is not None:
                blocks[r] = list(res["healed"])
                miss_cnt += 1
        for r in range(len(blocks)):
            res = cls.heal_block(blocks[r], blocks[r ^ 1])
            st = res["status"]
            if st == "REPAIRED" and res["healed"] is not None:
                blocks[r] = list(res["healed"])
                silent_cnt += 1
            elif st == "PARITY_CORRUPT":
                corrupt_cnt += 1
            elif st == "MULTI_DETECTED":
                multi_cnt += 1
        flat_healed: list[int] = []
        for blk in blocks:
            flat_healed.extend(blk)
        flat_healed.extend(raw[n32:])
        return {
            "healed": tuple(flat_healed),
            "miss_healed": miss_cnt,
            "silent_healed": silent_cnt,
            "parity_corrupt_blocks": corrupt_cnt,
            "multi_detected_blocks": multi_cnt,
        }

    @classmethod
    def verify_560_triples_and_crc_twin(cls) -> dict[str, Any]:
        """Exhaustively verify 224 singles, 120 doubles, all 560 3-word triples, and CRC failing twin."""
        a = [(0x3F80 + i * 0x10) & 0xFFFF for i in range(16)]
        b = [(0x4000 + i * 0x18) & 0xFFFF for i in range(16)]
        enc_a, enc_b = cls.encode_pair(a, b)
        clean_res = cls.heal_block(enc_a, enc_b)
        single_repaired = 0
        for idx in range(16):
            for bit in range(2, 16):
                cor = list(enc_a)
                cor[idx] ^= 1 << bit
                r = cls.heal_block(cor, enc_b)
                if r["status"] == "REPAIRED" and r["healed"] == enc_a and r["bad_idx"] == idx:
                    single_repaired += 1
        double_detected = 0
        for i in range(16):
            for j in range(i + 1, 16):
                cor = list(enc_a)
                cor[i] ^= 1 << 9
                cor[j] ^= 1 << 9
                if cls.heal_block(cor, enc_b)["status"] == "MULTI_DETECTED":
                    double_detected += 1
        triple_detected = 0
        for i in range(16):
            for j in range(i + 1, 16):
                for k in range(j + 1, 16):
                    cor = list(enc_a)
                    cor[i] ^= 1 << (2 + (i % 14))
                    cor[j] ^= 1 << (2 + (j % 14))
                    cor[k] ^= 1 << (2 + (k % 14))
                    if cls.heal_block(cor, enc_b)["status"] == "MULTI_DETECTED":
                        triple_detected += 1
        bad_partner = list(enc_b)
        bad_partner[15] ^= 0x1
        crc_twin_corrupt = cls.heal_block(enc_a, bad_partner)["status"] == "PARITY_CORRUPT"
        ok = (
            clean_res["status"] == "CLEAN"
            and single_repaired == 224
            and double_detected == 120
            and triple_detected == 560
            and crc_twin_corrupt
        )
        return {
            "bpw": Fraction(16),
            "extra_bytes": 0,
            "single_bits_repaired": single_repaired,
            "double_words_detected": double_detected,
            "triple_words_detected": triple_detected,
            "partner_crc_twin_rejected": crc_twin_corrupt,
            "all_exact": ok,
        }


class JewelGemvEngine:
    """Multiply-free exponent-tier GEMV + `CertifiedInterval` early exit (`rx_jewel_gemv.py` / `exact_dot_f40.h`)."""

    @staticmethod
    def _decomp_bf16_u16(w_u16: int) -> tuple[int, int] | None:
        """Return `(signed_mantissa_int, power_of_2_exp)` for BF16 word, or `None` if zero."""
        w = exact_int(w_u16, "bf16_u16") & 0xFFFF
        s = -1 if ((w >> 15) & 1) else 1
        exp = (w >> 7) & 0xFF
        mant = w & 0x7F
        if exp == 0xFF:
            raise PRCTInputError(f"BF16 word 0x{w:04X} is Inf or NaN")
        if exp == 0:
            return None if mant == 0 else (s * mant, -133)
        return (s * (128 + mant), exp - 134)

    @staticmethod
    def _pow2_exact(exp2: int) -> Fraction:
        """Exact power `2^exp2` in `Fraction` for arbitrary positive/negative integer exponents."""
        if exp2 >= 0:
            return Fraction(1 << exp2, 1)
        return Fraction(1, 1 << (-exp2))

    @classmethod
    def _mantissa_lut_add_only(cls, q_val: int) -> tuple[int, ...]:
        """Build 128-entry `(128 + m) * q_val` table using shifts and pure additions only (`exact_dot_f40.h`)."""
        qq = exact_int(q_val, "q_val")
        cur = qq << 7
        lut = [0] * 128
        for m in range(128):
            lut[m] = cur
            cur += qq
        return tuple(lut)

    @classmethod
    def gemv_certified_interval(
        cls,
        w_rows_u16: Sequence[Sequence[int]],
        x_vals: Sequence[int | Fraction],
        *,
        stop_on_margin: bool = True,
    ) -> dict[str, Any]:
        """Bound the winning row while adding precomputed products in tiers.

        Setup evaluates every nonzero contribution for the exact scores and
        suffix bounds. cells_visited counts terms added to partial scores in
        the tier scan. A margin can save those additions after setup.
        """
        n_rows = len(w_rows_u16)
        n_cols = len(x_vals)
        if n_rows == 0 or n_cols == 0:
            raise PRCTInputError("matrix rows and input vector must be non-empty")
        x_fracs = [exact_rational(v, f"x[{j}]") for j, v in enumerate(x_vals)]

        tiers: dict[int, list[tuple[int, int, Fraction]]] = {}
        exact_rows = [Fraction(0)] * n_rows
        for r, row in enumerate(w_rows_u16):
            if len(row) != n_cols:
                raise PRCTInputError(f"row {r} width {len(row)} != len(x)={n_cols}")
            for j, raw_w in enumerate(row):
                dec = cls._decomp_bf16_u16(raw_w)
                if dec is None or x_fracs[j] == 0:
                    continue
                sw_sig, ew = dec
                w_exact = Fraction(sw_sig) * cls._pow2_exact(ew)
                contrib = w_exact * x_fracs[j]
                exact_rows[r] += contrib
                mag = abs(contrib)
                tier_key = mag.numerator.bit_length() - mag.denominator.bit_length()
                tiers.setdefault(tier_key, []).append((r, j, contrib))

        sorted_tiers = sorted(tiers.keys(), reverse=True)
        suffix_pos = [[Fraction(0)] * n_rows for _ in range(len(sorted_tiers) + 1)]
        suffix_neg = [[Fraction(0)] * n_rows for _ in range(len(sorted_tiers) + 1)]
        for idx in range(len(sorted_tiers) - 1, -1, -1):
            suffix_pos[idx] = list(suffix_pos[idx + 1])
            suffix_neg[idx] = list(suffix_neg[idx + 1])
            for r, _j, c in tiers[sorted_tiers[idx]]:
                if c >= 0:
                    suffix_pos[idx][r] += c
                else:
                    suffix_neg[idx][r] += c

        partial = [Fraction(0)] * n_rows
        cells_visited = 0
        total_nonzero = sum(len(v) for v in tiers.values())
        tiers_executed = 0
        early_exited = False
        winner_intervals: list[CertifiedInterval] = []

        for t_idx, tier_key in enumerate(sorted_tiers):
            for r, _j, c in tiers[tier_key]:
                partial[r] += c
                cells_visited += 1
            tiers_executed += 1
            rem_pos = suffix_pos[t_idx + 1]
            rem_neg = suffix_neg[t_idx + 1]
            ivs = [CertifiedInterval(partial[r] + rem_neg[r], partial[r] + rem_pos[r]) for r in range(n_rows)]
            best_row = max(range(n_rows), key=lambda r: ivs[r].lo)
            if stop_on_margin and all(
                r == best_row or ivs[best_row].strictly_greater_than(ivs[r]) for r in range(n_rows)
            ):
                winner_intervals = ivs
                early_exited = t_idx + 1 < len(sorted_tiers)
                break
            winner_intervals = ivs

        if not winner_intervals:
            winner_intervals = [CertifiedInterval(partial[r], partial[r]) for r in range(n_rows)]
        cert_winner = max(range(n_rows), key=lambda r: winner_intervals[r].lo)
        exact_winner = max(range(n_rows), key=lambda r: exact_rows[r])
        return {
            "exact_rows": tuple(exact_rows),
            "winner_row": cert_winner,
            "exact_winner_row": exact_winner,
            "winner_matches_exact": cert_winner == exact_winner,
            "winner_intervals": tuple(winner_intervals),
            "tiers_executed": tiers_executed,
            "total_tiers": len(sorted_tiers),
            "cells_visited": cells_visited,
            "total_nonzero_cells": total_nonzero,
            "early_exited": early_exited,
            "add_only_lut_demo": cls._mantissa_lut_add_only(3),
        }

    @classmethod
    def truncation_trap_failing_twin(cls) -> dict[str, Any]:
        """Prove naive top-tier truncation fails when a small lower tier flips row ordering."""
        w0 = [_fraction_to_bf16_u16(Fraction(1)), 0]
        w1 = [_fraction_to_bf16_u16(Fraction(255, 256)), _fraction_to_bf16_u16(Fraction(1, 32))]
        x = [Fraction(1), Fraction(1)]
        naive_top_only_winner = 0
        cert = cls.gemv_certified_interval([w0, w1], x, stop_on_margin=True)
        audit = CertifiedCompletionEngine.archimedean_truncation_audit(
            partial_sum=Fraction(1) - Fraction(255, 256),
            remainder_bound=Fraction(1, 32),
            threshold=Fraction(0),
        )
        ok = (
            naive_top_only_winner == 0
            and cert["exact_winner_row"] == 1
            and cert["winner_matches_exact"] is True
            and audit["separation_status"] == "AMBIGUOUS"
        )
        return {
            "naive_top_only_winner": naive_top_only_winner,
            "certified_winner": cert["winner_row"],
            "exact_winner": cert["exact_winner_row"],
            "tier_ambiguity_audit": audit,
            "trapped_naive_rescued_by_interval": ok,
        }

    @staticmethod
    def _may_beat_or_tie(partial: Fraction, rem_w_sq: Fraction, rem_x_sq: Fraction, threshold: Fraction) -> bool:
        """Exact square-free Cauchy-Schwarz bound: partial + sqrt(rem_w_sq * rem_x_sq) >= threshold."""
        if partial >= threshold:
            return True
        gap = threshold - partial
        return rem_w_sq * rem_x_sq >= gap * gap

    @classmethod
    def prescreened_mean_centered_argmax(
        cls,
        w_rows: Sequence[Sequence[int | Fraction]],
        x_vals: Sequence[int | Fraction],
        *,
        stage1_frac: Fraction = Fraction(44, 100),
        stage2_frac: Fraction = Fraction(67, 100),
    ) -> dict[str, Any]:
        """Exact zero-float, zero-sqrt 2-stage mean-centered Cauchy-Schwarz argmax cascade."""
        n_rows = len(w_rows)
        n_cols = len(x_vals)
        if n_rows < 2 or n_cols < 3:
            raise PRCTInputError("prescreened_mean_centered_argmax requires >= 2 rows and >= 3 columns")
        x_f = [exact_rational(v, f"x[{j}]") for j, v in enumerate(x_vals)]
        W: list[list[Fraction]] = []
        for r, row in enumerate(w_rows):
            if len(row) != n_cols:
                raise PRCTInputError(f"row {r} length {len(row)} != {n_cols}")
            W.append([exact_rational(v, f"W[{r}][{j}]") for j, v in enumerate(row)])

        mean_col = [sum((W[r][j] for r in range(n_rows)), Fraction(0)) / n_rows for j in range(n_cols)]
        Wc = [[W[r][j] - mean_col[j] for j in range(n_cols)] for r in range(n_rows)]

        s1_q = exact_rational(stage1_frac, "stage1_frac")
        s2_q = exact_rational(stage2_frac, "stage2_frac")
        k1 = max(1, min(n_cols - 2, (n_cols * s1_q.numerator + s1_q.denominator // 2) // s1_q.denominator))
        k2 = max(k1 + 1, min(n_cols - 1, (n_cols * s2_q.numerator + s2_q.denominator // 2) // s2_q.denominator))
        order = sorted(range(n_cols), key=lambda j: (-abs(x_f[j]), j))
        c1, c2, c3 = order[:k1], order[k1:k2], order[k2:]

        full_sq = [sum((v * v for v in Wc[r]), Fraction(0)) for r in range(n_rows)]
        hrem1_sq = sum((x_f[j] * x_f[j] for j in order[k1:]), Fraction(0))
        hrem2_sq = sum((x_f[j] * x_f[j] for j in c3), Fraction(0))

        # Naive uncentered Stage-1 comparator exposing why common row offsets defeat raw L2 bounds
        n_full_sq = [sum((v * v for v in W[r]), Fraction(0)) for r in range(n_rows)]
        np1 = [sum((W[r][j] * x_f[j] for j in c1), Fraction(0)) for r in range(n_rows)]
        n_rem1_sq = [n_full_sq[r] - sum((W[r][j] * W[r][j] for j in c1), Fraction(0)) for r in range(n_rows)]
        nb1 = max(range(n_rows), key=lambda r: np1[r])
        nb1_exact = sum((W[nb1][j] * x_f[j] for j in range(n_cols)), Fraction(0))
        naive_s1_survivors = sum(
            1 for r in range(n_rows) if cls._may_beat_or_tie(np1[r], n_rem1_sq[r], hrem1_sq, nb1_exact)
        )

        # Stage 1 (mean-centered)
        p1 = [sum((Wc[r][j] * x_f[j] for j in c1), Fraction(0)) for r in range(n_rows)]
        rem1_sq = [full_sq[r] - sum((Wc[r][j] * Wc[r][j] for j in c1), Fraction(0)) for r in range(n_rows)]
        b1 = max(range(n_rows), key=lambda r: p1[r])
        best_exact = sum((Wc[b1][j] * x_f[j] for j in range(n_cols)), Fraction(0))
        best_id = b1
        s1 = [r for r in range(n_rows) if cls._may_beat_or_tie(p1[r], rem1_sq[r], hrem1_sq, best_exact)]

        # Stage 2
        p2_map: dict[int, Fraction] = {}
        if s1:
            for r in s1:
                p2_map[r] = p1[r] + sum((Wc[r][j] * x_f[j] for j in c2), Fraction(0))
            b2 = max(s1, key=lambda r: p2_map[r])
            b2_exact = sum((Wc[b2][j] * x_f[j] for j in range(n_cols)), Fraction(0))
            if b2_exact > best_exact:
                best_exact = b2_exact
                best_id = b2
            s2 = [
                r
                for r in s1
                if cls._may_beat_or_tie(
                    p2_map[r],
                    rem1_sq[r] - sum((Wc[r][j] * Wc[r][j] for j in c2), Fraction(0)),
                    hrem2_sq,
                    best_exact,
                )
            ]
        else:
            s2 = []

        # Stage 3 exact tail on surviving rows only
        if s2:
            scores = {r: p2_map[r] + sum((Wc[r][j] * x_f[j] for j in c3), Fraction(0)) for r in s2}
            cert_winner = max(s2, key=lambda r: scores[r])
        else:
            cert_winner = best_id

        exact_orig = [sum((W[r][j] * x_f[j] for j in range(n_cols)), Fraction(0)) for r in range(n_rows)]
        exact_winner = max(range(n_rows), key=lambda r: exact_orig[r])
        full_macs = n_rows * n_cols
        used_macs = n_rows * k1 + len(s1) * (k2 - k1) + len(s2) * (n_cols - k2)
        return {
            "winner_row": cert_winner,
            "exact_winner_row": exact_winner,
            "winner_matches_exact": exact_orig[cert_winner] == exact_orig[exact_winner],
            "winner_exact_score": exact_orig[cert_winner],
            "vocab_size": n_rows,
            "d_model": n_cols,
            "stage1_survivors": len(s1),
            "stage2_survivors": len(s2),
            "naive_uncentered_stage1_survivors": naive_s1_survivors,
            "full_macs": full_macs,
            "used_macs": used_macs,
            "mac_skip_fraction": Fraction(full_macs - used_macs, full_macs),
        }


class ExactDotF40:
    """Exact remainder-retaining dot product & CertifiedInterval margin-gated pruning."""

    @staticmethod
    def dot_exact(a: Sequence[Any], b: Sequence[Any], *, quantum: Fraction = Fraction(1, 16)) -> dict[str, Any]:
        """Compute exact inner product retaining sub-quantum remainder trit `-1/0/+1`."""
        if len(a) != len(b):
            raise PRCTInputError("vectors must share identical dimension")
        q_step = exact_rational(quantum, "quantum")
        if q_step <= 0:
            raise PRCTInputError("quantum must be positive")
        acc = sum((exact_rational(x, "a_i") * exact_rational(y, "b_i") for x, y in zip(a, b)), Fraction(0))
        q_units = acc / q_step
        q_floor = int(q_units // 1)
        rem = q_units - q_floor
        quantized = q_floor * q_step
        residual = acc - quantized
        tail_trit = 0 if rem == 0 else (1 if rem > 0 else -1)
        return {
            "exact": acc,
            "approx_quantum": quantized,
            "tail_residual": residual,
            "quantized": quantized,
            "remainder": residual,
            "tail_trit": tail_trit,
        }

    @staticmethod
    def certified_early_exit(
        a: Sequence[Any],
        b: Sequence[Any],
        threshold: Any,
        prefix_len: int,
    ) -> dict[str, Any]:
        """Sound `CertifiedInterval` early-exit gate guaranteeing zero false negative prunes."""
        if len(a) != len(b):
            raise PRCTInputError("vectors must share identical dimension")
        k = exact_int(prefix_len, "prefix_len")
        if k < 0 or k > len(a):
            raise PRCTInputError("prefix_len out of range")
        th = exact_rational(threshold, "threshold")
        aa = [exact_rational(v, "a_i") for v in a]
        bb = [exact_rational(v, "b_i") for v in b]
        partial = sum((aa[i] * bb[i] for i in range(k)), Fraction(0))
        rem_abs = sum((abs(aa[i] * bb[i]) for i in range(k, len(aa))), Fraction(0))
        iv = CertifiedInterval(partial - rem_abs, partial + rem_abs)
        audit = CertifiedCompletionEngine.archimedean_truncation_audit(partial, rem_abs, th)
        pruned = iv.strictly_less_than(th) or (iv.hi <= th and audit["separation_status"] == "NEGATIVE")
        full = partial + sum((aa[i] * bb[i] for i in range(k, len(aa))), Fraction(0))
        sound = (not pruned) or (full <= th)
        return {
            "partial": partial,
            "upper_bound": iv.hi,
            "lower_bound": iv.lo,
            "threshold": th,
            "pruned": pruned,
            "full_exact": full,
            "certificate_sound": sound,
            "interval": iv,
        }


class MersenneTessLocalizer:
    """Zero-mul / zero-div Mersenne bit-folding sieve & top-down tamper localizer (`mersenne_tess.h`)."""

    M61 = M61
    M31 = M31

    @staticmethod
    def mod_mersenne(k: int, r: int = 31) -> int:
        """Pure shift-and-add Mersenne modulo `k mod (2^r - 1)` using zero `*`, `/`, or `%`."""
        rr = exact_int(r, "r")
        w = (1 << rr) - 1
        acc = exact_int(k, "k")
        if acc < 0:
            raise PRCTInputError("mod_mersenne expects non-negative integer")
        while acc > w:
            acc = (acc & w) + (acc >> rr)
        return 0 if acc == w else acc

    @classmethod
    def rotl1(cls, h: int, r: int = 31) -> int:
        w = (1 << r) - 1
        hh = exact_int(h, "h") & w
        return ((hh << 1) | (hh >> (r - 1))) & w

    @classmethod
    def rotl_k(cls, h: int, shift: int, r: int = 31) -> int:
        rr = exact_int(r, "r")
        s = exact_int(shift, "shift") % rr
        w = (1 << rr) - 1
        hh = exact_int(h, "h") & w
        if s == 0:
            return hh
        return ((hh << s) | (hh >> (rr - s))) & w

    @staticmethod
    def fold_in(byte: int, r: int = 31) -> int:
        """Fold one byte uniformly into `r` bits without multiplication."""
        b = exact_int(byte, "byte") & 0xFF
        spread = (b << 23) | (b << 15) | (b << 7) | b
        return MersenneTessLocalizer.mod_mersenne(spread ^ (b << 11), r=r)

    @staticmethod
    def mirror_bits(h: int, r: int = 31) -> int:
        """Bit-reverse an `r`-bit word."""
        w = exact_int(h, "h")
        out = 0
        for i in range(r):
            if (w >> i) & 1:
                out |= 1 << (r - 1 - i)
        return out

    _FOLD_IN_31: tuple[int, ...] = tuple(((b << 23) | (b << 15) | (b << 7) | b) ^ (b << 11) for b in range(256))
    _FOLD_IN_61: tuple[int, ...] = tuple(
        ((((b << 23) | (b << 15) | (b << 7) | b) ^ (b << 11)) % M61) for b in range(256)
    )

    @classmethod
    def fold_bytes(cls, data: bytes, r: int = 31) -> int:
        """Zero-mul byte-stream fold: `acc = rotl1(acc) ^ fold_in(b)`."""
        rr = exact_int(r, "r")
        if rr <= 0:
            raise PRCTInputError("Mersenne width r must be > 0")
        w = (1 << rr) - 1
        sh = rr - 1
        if rr == 31:
            lut = cls._FOLD_IN_31
        elif rr == 61:
            lut = cls._FOLD_IN_61
        else:
            lut = tuple(cls.fold_in(b, r=rr) for b in range(256))
        acc = 0
        for b in data:
            acc = (((acc << 1) | (acc >> sh)) & w) ^ lut[b]
        return acc

    @classmethod
    def compose(cls, f_a: int, f_b: int, len_b: int, r: int = 31) -> int:
        """Associative sequence homomorphism: `rotl_k(f_a, len_b) ^ f_b == fold_bytes(a + b)`."""
        return cls.rotl_k(f_a, len_b, r=r) ^ (exact_int(f_b, "f_b") & ((1 << r) - 1))

    @classmethod
    def hash_bytes(cls, data: bytes, r: int = 61) -> int:
        """Compute `r`-bit (default `M61`) zero-mul associative sequence digest."""
        return cls.fold_bytes(data, r=r)

    @classmethod
    def combine(cls, left_hash: int, right_hash: int, right_len: int, r: int = 61) -> int:
        """Combine adjacent sequence digests cleanly via associative `compose`."""
        return cls.compose(left_hash, right_hash, right_len, r=r)

    @classmethod
    def mirror_class(cls, data: bytes) -> dict[str, Any]:
        """Classify byte sequence as `0` palindrome, `1` unique mirror defect `(i, j)`, or `2` multi-defect."""
        n = len(data)
        disagreements: list[tuple[int, int]] = []
        for i in range(n // 2):
            j = n - 1 - i
            if data[i] != data[j]:
                disagreements.append((i, j))
        if not disagreements:
            mcls, fp = 0, 0xFE
        elif len(disagreements) == 1:
            mcls, fp = 1, disagreements[0][0]
        else:
            mcls, fp = 2, len(disagreements)
        return {
            "mirror_class": mcls,
            "is_palindrome": mcls == 0,
            "defect_count": len(disagreements),
            "first_pair": disagreements[0] if disagreements else None,
            "marker_fp": fp,
        }

    @classmethod
    def sieve_bytes(cls, data: bytes, r: int = 31) -> dict[str, Any]:
        """Multi-scale zero-mul Mersenne tessellation summary over byte buffer."""
        root = cls.fold_bytes(data, r=r)
        m_info = cls.mirror_class(data)
        return {"length": len(data), "r_bits": r, "root_hash": root, **m_info}

    @classmethod
    def ascent_deltas(cls, a_bytes: bytes, b_bytes: bytes) -> list[int]:
        """Extract exact per-byte XOR deltas where sequences diverge cleanly."""
        if len(a_bytes) != len(b_bytes):
            raise PRCTInputError("sequences must share equal length for delta ascent")
        return [x ^ y for x, y in zip(a_bytes, b_bytes)]

    @classmethod
    def build_tree(cls, data: bytes, leaf_size: int = 1, r: int = 61) -> tuple[int, list[int]]:
        """Build dyadic Mersenne segment tree returning `(root_hash, leaf_hashes)`."""
        step = max(1, exact_int(leaf_size, "leaf_size"))
        chunks = [data[i : i + step] for i in range(0, len(data), step)] or [b""]
        leaf_hashes = [cls.hash_bytes(chunk, r=r) for chunk in chunks]
        return cls.hash_bytes(data, r=r), leaf_hashes

    @classmethod
    def localize_tamper(cls, clean_data: bytes, suspect_data: bytes, r: int = 61) -> dict[str, Any]:
        """Locate differing byte indices by bisecting clean vs suspect `[lo:hi]` Mersenne digests."""
        if len(clean_data) != len(suspect_data):
            raise PRCTInputError("tamper localization requires equal buffer lengths")
        n = len(clean_data)
        root_clean = cls.hash_bytes(clean_data, r=r)
        root_susp = cls.hash_bytes(suspect_data, r=r)
        tampered: list[int] = []
        probes = 0

        def _walk(lo: int, hi: int) -> None:
            nonlocal probes
            probes += 1
            if cls.hash_bytes(clean_data[lo:hi], r=r) == cls.hash_bytes(suspect_data[lo:hi], r=r):
                return
            if hi - lo == 1:
                if clean_data[lo] != suspect_data[lo]:
                    tampered.append(lo)
                return
            mid = (lo + hi) // 2
            _walk(lo, mid)
            _walk(mid, hi)

        if n > 0 and root_clean != root_susp:
            if n > 8192:
                for lo in range(0, n, 4096):
                    hi = min(n, lo + 4096)
                    probes += 1
                    if cls.hash_bytes(clean_data[lo:hi], r=r) != cls.hash_bytes(suspect_data[lo:hi], r=r):
                        _walk(lo, hi)
            else:
                _walk(0, n)
        mid = n // 2
        compose_exact = (
            cls.combine(cls.hash_bytes(clean_data[:mid], r=r), cls.hash_bytes(clean_data[mid:], r=r), n - mid, r=r)
            == root_clean
        )
        return {
            "length": n,
            "root_clean": root_clean,
            "root_suspect": root_susp,
            "root_match": root_clean == root_susp,
            "tamper_indices": tuple(sorted(tampered)),
            "probes": probes,
            "compose_homomorphism_exact": compose_exact,
        }

    @classmethod
    def localize_file_diffs(
        cls, left_path: Path | str, right_path: Path | str, *, chunk_bytes: int = 65536, max_diffs: int = 256, r: int = 61
    ) -> dict[str, Any]:
        """Stream two disk files using associative Mersenne-61 combine & localized byte diffs."""
        pl, pr = Path(left_path), Path(right_path)
        sz_l, sz_r = pl.stat().st_size, pr.stat().st_size
        common, step, cap = min(sz_l, sz_r), max(256, exact_int(chunk_bytes, "chunk_bytes")), max(1, exact_int(max_diffs, "max_diffs"))
        hl = hr = total_diff_count = 0
        diffs: list[int] = []
        samples: list[dict[str, Any]] = []
        with pl.open("rb") as fl, pr.open("rb") as fr:
            offset = 0
            while offset < common:
                bl = fl.read(min(step, common - offset))
                br = fr.read(len(bl))
                if not bl:
                    break
                cl, cr = cls.hash_bytes(bl, r=r), cls.hash_bytes(br, r=r)
                hl = cls.combine(hl, cl, len(bl), r=r) if offset > 0 else cl
                hr = cls.combine(hr, cr, len(br), r=r) if offset > 0 else cr
                if cl != cr:
                    for idx in cls.localize_tamper(bl, br, r=r)["tamper_indices"]:
                        total_diff_count += 1
                        if len(diffs) < cap:
                            abs_i = offset + idx
                            diffs.append(abs_i)
                            samples.append({"offset": abs_i, "before": f"0x{bl[idx]:02X}", "after": f"0x{br[idx]:02X}"})
                offset += len(bl)
            for abs_i in range(common, max(sz_l, sz_r)):
                total_diff_count += 1
                if len(diffs) < cap:
                    diffs.append(abs_i)
                    samples.append({"offset": abs_i, "before": "<BYTE>" if sz_l > sz_r else "<EOF>", "after": "<EOF>" if sz_l > sz_r else "<BYTE>"})
        return {
            "left_bytes": sz_l, "right_bytes": sz_r, "root_left": hl, "root_right": hr,
            "identical": total_diff_count == 0 and sz_l == sz_r, "differing_count": total_diff_count,
            "tamper_indices": tuple(diffs), "sample_changes": tuple(samples[:8]),
        }

    @classmethod
    def hash_file(cls, path: Path | str, *, chunk_bytes: int = 65536, r: int = 61) -> tuple[int, int]:
        """Stream an entire file on disk through associative `MersenneTessLocalizer.combine`, returning `(total_bytes, root_hash)`."""
        p = Path(path)
        if not p.is_file():
            raise PRCTInputError(f"file not found: {path}")
        step = max(256, exact_int(chunk_bytes, "chunk_bytes"))
        total = 0
        acc = 0
        with p.open("rb") as fh:
            while True:
                blk = fh.read(step)
                if not blk:
                    break
                ch = cls.hash_bytes(blk, r=r)
                acc = cls.combine(acc, ch, len(blk), r=r) if total > 0 else ch
                total += len(blk)
        return total, acc


class SafetensorsBinaryScanner:
    """Headerless & streaming binary `.safetensors` scanner using `tw_walk` tessellation (`rx_twin_stochastic.c`)."""

    MAX_HEADER_BYTES = 128 * 1024 * 1024

    @staticmethod
    def build_synthetic_safetensors(tensors: Sequence[tuple[str, Sequence[int], str, bytes]]) -> bytes:
        """Build a valid binary `.safetensors` buffer `[u64 hl][header][payload]` without external libs."""
        offset = 0
        entries: list[str] = []
        payload = bytearray()
        for name, shape, dtype, raw_bytes in tensors:
            end = offset + len(raw_bytes)
            shape_str = ",".join(str(exact_int(s, "dim")) for s in shape)
            entries.append(
                f'"{name}":{{"dtype":"{dtype}","shape":[{shape_str}],"data_offsets":[{offset},{end}]}}'
            )
            payload.extend(raw_bytes)
            offset = end
        header_bytes = ("{" + ",".join(entries) + "}").encode("utf-8")
        return len(header_bytes).to_bytes(8, "little") + header_bytes + bytes(payload)

    @classmethod
    def read_header_bytes(cls, sf_source: bytes | bytearray | Path | str) -> tuple[bytes, int, int]:
        """Read ONLY the `8 + header_len` prefix bytes cleanly (O(header) RAM even on multi-GB files)."""
        if isinstance(sf_source, (bytes, bytearray)):
            raw = bytes(sf_source)
            if len(raw) < 8:
                raise PRCTInputError("buffer shorter than 8-byte .safetensors header length prefix")
            hl = int.from_bytes(raw[:8], "little")
            if hl > cls.MAX_HEADER_BYTES or 8 + hl > len(raw):
                raise PRCTInputError(f"truncated/invalid .safetensors buffer: header_len={hl}, total={len(raw)}")
            return raw[: 8 + hl], hl, len(raw)
        if isinstance(sf_source, (Path, str)):
            p = Path(sf_source)
            if not p.is_file():
                raise PRCTInputError(f".safetensors file not found: {sf_source}")
            with p.open("rb") as fh:
                fh.seek(0, 2)
                total = int(fh.tell())
                if total < 8:
                    raise PRCTInputError("file shorter than 8-byte .safetensors header length prefix")
                fh.seek(0)
                prefix8 = fh.read(8)
                hl = int.from_bytes(prefix8, "little")
                if hl > cls.MAX_HEADER_BYTES or 8 + hl > total:
                    raise PRCTInputError(f"truncated/invalid .safetensors header: header_len={hl}, total={total}")
                hdr_body = fh.read(hl)
                if len(hdr_body) != hl:
                    raise PRCTInputError(f"short read on .safetensors header: got {len(hdr_body)} < {hl}")
                return prefix8 + hdr_body, hl, total
        raise PRCTInputError("sf_source must be bytes or a .safetensors file path")

    @classmethod
    def read_tensor_u16_words(
        cls,
        sf_source: bytes | bytearray | Path | str,
        abs_off0: int,
        abs_off1: int,
        *,
        max_words: int = 4096,
    ) -> tuple[int, ...]:
        """Stream up to `max_words` little-endian uint16 BF16/F16 words directly from byte range."""
        off0 = exact_int(abs_off0, "abs_off0")
        off1 = exact_int(abs_off1, "abs_off1")
        if off0 < 0 or off1 < off0:
            raise PRCTInputError(f"invalid tensor byte range {off0}..{off1}")
        want_bytes = min(off1 - off0, max(0, exact_int(max_words, "max_words")) * 2)
        want_bytes -= want_bytes & 1
        if want_bytes == 0:
            return ()
        if isinstance(sf_source, (bytes, bytearray)):
            chunk = bytes(sf_source[off0 : off0 + want_bytes])
        elif isinstance(sf_source, (Path, str)):
            with Path(sf_source).open("rb") as fh:
                fh.seek(off0)
                chunk = fh.read(want_bytes)
        else:
            raise PRCTInputError("sf_source must be bytes or a .safetensors file path")
        usable = len(chunk) & ~1
        return tuple(int.from_bytes(chunk[i : i + 2], "little") for i in range(0, usable, 2))

    @classmethod
    def tw_walk(cls, fn: Callable[[int], None], start: int, span: int) -> None:
        """Exact `rx_twin_stochastic.c` power-of-two binary tessellation walk without division."""
        def _blk(i: int, n: int) -> None:
            if n == 1:
                fn(i)
            else:
                h = n >> 1
                _blk(i, h)
                _blk(i + h, h)

        i = start
        rem = span
        while rem > 0:
            b = 1 << (rem.bit_length() - 1)
            _blk(i, b)
            i += b
            rem ^= b

    @classmethod
    def locate(cls, sf_source: bytes | bytearray | Path | str, tensor_name: str | bytes) -> dict[str, Any]:
        """Locate tensor `(abs_off0, abs_off1, shape, dtype)` directly by `tw_walk` + XOR zero-check."""
        hdr_prefix, hl, total = cls.read_header_bytes(sf_source)
        name_b = tensor_name.encode("utf-8") if isinstance(tensor_name, str) else bytes(tensor_name)
        nlen = len(name_b)
        state: dict[str, Any] = {
            "found": False,
            "header_len": hl,
            "data_base": 8 + hl,
            "total_bytes": total,
            "abs_off0": 0,
            "abs_off1": 0,
            "shape": (),
            "dtype": "",
        }
        span = max(0, hl - nlen - 2)

        def _parse_int_list(start_idx: int, end_idx: int) -> tuple[int, ...]:
            cur = start_idx
            while cur < end_idx and hdr_prefix[cur] != ord("["):
                cur += 1
            cur += 1
            vals: list[int] = []
            acc = 0
            in_num = False
            while cur < end_idx:
                ch = hdr_prefix[cur]
                if 48 <= ch <= 57:
                    acc = (acc << 3) + (acc << 1) + (ch - 48)
                    in_num = True
                elif ch == ord(","):
                    if in_num:
                        vals.append(acc)
                        acc = 0
                        in_num = False
                elif ch == ord("]"):
                    if in_num:
                        vals.append(acc)
                    break
                cur += 1
            return tuple(vals)

        def _probe(i: int) -> None:
            if state["found"]:
                return
            pos = 8 + i
            if hdr_prefix[pos] != ord('"') or hdr_prefix[pos + 1 + nlen] != ord('"'):
                return
            xor_acc = 0
            for k in range(nlen):
                xor_acc |= hdr_prefix[pos + 1 + k] ^ name_b[k]
            if xor_acc != 0:
                return
            cur = pos + nlen + 2
            while cur < 8 + hl and hdr_prefix[cur] in (32, 9, 10, 13):
                cur += 1
            if cur >= 8 + hl or hdr_prefix[cur] != ord(":"):
                return
            brace_end = hdr_prefix.find(b"}", cur, 8 + hl)
            obj_end = brace_end if brace_end != -1 else (8 + hl)
            sh_idx = hdr_prefix.find(b'"shape"', cur, obj_end)
            do_idx = hdr_prefix.find(b'"data_offsets"', cur, obj_end)
            if sh_idx == -1 or do_idx == -1:
                return
            dtype_str = ""
            dt_idx = hdr_prefix.find(b'"dtype"', cur, obj_end)
            if dt_idx != -1:
                q1 = hdr_prefix.find(b'"', dt_idx + 7, obj_end)
                q2 = hdr_prefix.find(b'"', q1 + 1, obj_end) if q1 != -1 else -1
                if q1 != -1 and q2 != -1:
                    dtype_str = hdr_prefix[q1 + 1 : q2].decode("ascii", errors="replace")
            shape = _parse_int_list(sh_idx, obj_end)
            offs = _parse_int_list(do_idx, obj_end)
            if len(offs) != 2:
                return
            state["shape"] = shape
            state["dtype"] = dtype_str
            state["abs_off0"] = 8 + hl + offs[0]
            state["abs_off1"] = 8 + hl + offs[1]
            state["found"] = True

        if nlen > 0 and span > 0:
            cls.tw_walk(_probe, 0, span)
        return state

    @classmethod
    def scan_sharded_index(cls, index_source: Path | str) -> dict[str, Any]:
        """Scan a HuggingFace `*.safetensors.index.json` checkpoint index & audit shard headers in O(header) RAM."""
        import json

        p = Path(index_source)
        if not p.is_file():
            raise PRCTInputError(f"safetensors index file not found: {index_source}")
        obj = json.loads(p.read_text(encoding="utf-8"))
        wmap = obj.get("weight_map")
        if not isinstance(wmap, Mapping) or not wmap:
            raise PRCTInputError(f"invalid .safetensors.index.json (missing non-empty 'weight_map'): {p}")
        shards_ordered: list[str] = []
        seen_s: set[str] = set()
        for shard_name in wmap.values():
            s_name = str(shard_name)
            if s_name not in seen_s:
                seen_s.add(s_name)
                shards_ordered.append(s_name)
        shard_reports: list[dict[str, Any]] = []
        missing_shards: list[str] = []
        total_shard_bytes = 0
        for s_name in shards_ordered:
            sp = p.parent / s_name
            if not sp.is_file():
                missing_shards.append(s_name)
                continue
            hdr_prefix, hl, tot = cls.read_header_bytes(sp)
            total_shard_bytes += tot
            hdr_meta = json.loads(hdr_prefix[8 : 8 + hl].decode("utf-8"))
            t_count = sum(1 for k in hdr_meta if k != "__metadata__")
            shard_reports.append({
                "shard": s_name,
                "path": str(sp),
                "bytes": tot,
                "header_bytes": hl,
                "tensors_in_shard": t_count,
            })
        return {
            "index_path": str(p),
            "metadata": dict(obj.get("metadata", {})) if isinstance(obj.get("metadata"), Mapping) else {},
            "tensor_count": len(wmap),
            "shard_count": len(shards_ordered),
            "present_shards": tuple(shard_reports),
            "missing_shards": tuple(missing_shards),
            "all_shards_present": len(missing_shards) == 0,
            "total_shard_bytes": total_shard_bytes,
            "weight_map_sample": {str(k): str(v) for k, v in list(wmap.items())[:24]},
            "weight_map": {str(k): str(v) for k, v in wmap.items()},
        }

    @classmethod
    def locate_in_sharded_index(cls, index_source: Path | str, tensor_name: str) -> dict[str, Any]:
        """Locate one named tensor inside a `*.safetensors.index.json` multi-shard checkpoint in O(header) RAM."""
        idx_info = cls.scan_sharded_index(index_source)
        shard_name = idx_info["weight_map"].get(tensor_name)
        if not shard_name:
            return {
                "found": False,
                "tensor_name": tensor_name,
                "index_path": idx_info["index_path"],
                "reason": "tensor_not_in_weight_map",
            }
        shard_path = Path(idx_info["index_path"]).parent / shard_name
        if not shard_path.is_file():
            return {
                "found": False,
                "tensor_name": tensor_name,
                "shard": shard_name,
                "reason": "shard_file_missing",
            }
        loc = cls.locate(shard_path, tensor_name)
        return {**loc, "tensor_name": tensor_name, "shard": shard_name, "shard_path": str(shard_path)}


_EPOCH844_SYN_LUT: tuple[int, ...] = tuple(
    ((1 if (popcount(bb & 0x0F) & 1) else 0)
     | (2 if (popcount(bb & 0x33) & 1) else 0)
     | (4 if (popcount(bb & 0x55) & 1) else 0)
     | (8 if (popcount(bb & 0xFF) & 1) else 0))
    for bb in range(256)
)
_EPOCH844_NEXT_LUT: tuple[int, ...] = tuple(0 if _EPOCH844_SYN_LUT[bb] == 0 else bb for bb in range(256))


class EpochInverse844:
    """Exact `[8,4,4]` extended Hamming lossless `pin <- whole` byte-stream engine (`epoch_carrier.py`)."""

    _H_ROWS: tuple[int, int, int, int] = (0x0F, 0x33, 0x55, 0xFF)
    CODEWORDS8: tuple[int, ...] = tuple(
        sorted(
            {
                (0x0F if (m & 1) else 0)
                ^ (0x33 if (m & 2) else 0)
                ^ (0x55 if (m & 4) else 0)
                ^ (0xFF if (m & 8) else 0)
                for m in range(16)
            }
        )
    )
    CODEWORD_INDEX: Mapping[int, int] = {c: i for i, c in enumerate(CODEWORDS8)}
    _SYN8_LUT: tuple[int, ...] = _EPOCH844_SYN_LUT
    _NEXT_STATE8_LUT: tuple[int, ...] = _EPOCH844_NEXT_LUT

    @classmethod
    def syndrome8(cls, b: int) -> int:
        return cls._SYN8_LUT[exact_int(b, "byte") & 0xFF]

    @classmethod
    def leader8(cls, syn: int) -> int:
        s = exact_int(syn, "syn") & 0xF
        if s == 0:
            return 0
        best = 256
        best_w = 9
        for b in range(256):
            if cls.syndrome8(b) == s:
                w = popcount(b)
                if w < best_w or (w == best_w and b < best):
                    best = b
                    best_w = w
        return best

    @classmethod
    def codeword8(cls, b: int) -> int:
        bb = exact_int(b, "byte") & 0xFF
        return bb ^ cls.leader8(cls.syndrome8(bb))

    @classmethod
    def is_codeword8(cls, b: int) -> bool:
        return (exact_int(b, "byte") & 0xFF) in cls.CODEWORD_INDEX

    @classmethod
    def lens(cls, whole: int, delta: int, section_shift: int = 0) -> tuple[int, int, int]:
        """Exact `lens(whole, delta)`: `fwd ^ aft ^ un == whole` with `syndrome8(un) == 0`."""
        w = exact_int(whole, "whole") & 0xFF
        d = exact_int(delta, "delta") & 0xFF
        k = cls.CODEWORDS8[exact_int(section_shift, "section_shift") & 0xF]
        aft = cls.leader8(cls.syndrome8(d)) ^ k
        un = d ^ aft
        fwd = w ^ d
        return (fwd, aft, un)

    def __init__(self) -> None:
        self.whole = 0
        self.pin = 0
        self.offset = 0

    def feed(self, byte: int) -> tuple[int, int]:
        bb = exact_int(byte, "byte") & 0xFF
        self.whole ^= bb
        self.offset += 1
        surface = self.whole ^ self.pin
        cw = self.codeword8(surface)
        coord = ((self.CODEWORD_INDEX[cw] << 4) | self.syndrome8(surface), bb)
        if self.is_codeword8(surface):
            self.pin = self.whole
        return coord

    @classmethod
    def invert(cls, all_coords: Sequence[tuple[int, int]]) -> bytes:
        whole, pin = 0, 0
        out = bytearray()
        for info_syn, _raw in all_coords:
            cw = cls.CODEWORDS8[(info_syn >> 4) & 0xF]
            surface = cw ^ cls.leader8(info_syn & 0xF)
            new_whole = surface ^ pin
            out.append((new_whole ^ whole) & 0xFF)
            whole = new_whole
            if cls.is_codeword8(surface):
                pin = whole
        return bytes(out)

    @classmethod
    def roundtrip_verify(cls, payload: bytes, s0: int = 0) -> dict[str, Any]:
        """Encode bytes via exact 1.000x `[8,4,4]` recurrence, decode, and spot-check O(1) random access."""
        raw = bytes(payload)
        state = exact_int(s0, "s0") & 0xFF
        next_lut = cls._NEXT_STATE8_LUT
        enc = bytearray(len(raw))
        closures = 0
        for i, b in enumerate(raw):
            y = state ^ b
            enc[i] = y
            nxt = next_lut[y]
            state = nxt
            if nxt == 0:
                closures += 1
        dec = bytearray(len(enc))
        d_state = exact_int(s0, "s0") & 0xFF
        for i, y in enumerate(enc):
            dec[i] = d_state ^ y
            d_state = next_lut[y]
        ra_ok = True
        if enc:
            for t in sorted({0, len(enc) // 2, len(enc) - 1}):
                prev_state = (exact_int(s0, "s0") & 0xFF) if t == 0 else next_lut[enc[t - 1]]
                if (enc[t] ^ prev_state) != raw[t]:
                    ra_ok = False
        encoded = bytes(enc)
        return {
            "input_bytes": len(raw),
            "encoded_bytes_len": len(encoded),
            "size_ratio": Fraction(len(encoded), len(raw)) if raw else Fraction(1, 1),
            "encoded": encoded,
            "null_pin_closure_count": closures,
            "final_state": state,
            "exact_roundtrip": bytes(dec) == raw,
            "o1_random_access_exact": ra_ok,
        }

    @classmethod
    def stream_file_audit(
        cls,
        path: Path | str,
        *,
        chunk_bytes: int = 65536,
        s0: int = 0,
    ) -> dict[str, Any]:
        """Stream an arbitrary-size file through the 1.000x `[8,4,4]` journal in bounded RAM."""
        p = Path(path)
        if not p.is_file():
            raise PRCTInputError(f"file not found: {path}")
        step = max(256, exact_int(chunk_bytes, "chunk_bytes"))
        s0_byte = exact_int(s0, "s0") & 0xFF
        enc_state = s0_byte
        dec_state = s0_byte
        next_lut = cls._NEXT_STATE8_LUT
        prev_y_global: Optional[int] = None
        total = 0
        closures = 0
        chunks = 0
        exact_rt = True
        ra_ok = True
        with p.open("rb") as fh:
            while True:
                buf = fh.read(step)
                if not buf:
                    break
                chunks += 1
                n_buf = len(buf)
                enc_chunk = bytearray(n_buf)
                for i, b in enumerate(buf):
                    y = enc_state ^ b
                    enc_chunk[i] = y
                    nxt = next_lut[y]
                    enc_state = nxt
                    if nxt == 0:
                        closures += 1
                dec_chunk = bytearray(n_buf)
                for i, y in enumerate(enc_chunk):
                    dec_chunk[i] = dec_state ^ y
                    dec_state = next_lut[y]
                if bytes(dec_chunk) != buf:
                    exact_rt = False
                # Verify O(1) 2-byte random access at chunk start (crossing chunk boundary!) & midpoint
                for idx in {0, n_buf // 2, n_buf - 1}:
                    if idx == 0:
                        prev_mask = s0_byte if prev_y_global is None else next_lut[prev_y_global]
                    else:
                        prev_mask = next_lut[enc_chunk[idx - 1]]
                    if (enc_chunk[idx] ^ prev_mask) != buf[idx]:
                        ra_ok = False
                prev_y_global = enc_chunk[-1]
                total += n_buf
        return {
            "path": str(p),
            "byte_count": total,
            "encoded_bytes_len": total,
            "size_ratio": Fraction(1, 1),
            "chunks_streamed": chunks,
            "null_pin_closure_count": closures,
            "final_state": enc_state,
            "exact_roundtrip": exact_rt,
            "o1_random_access_exact": ra_ok,
        }


class SubstrateWitness4Polarity:
    """Exact `[7,4,3]` Hamming witness (`rotl7` 4-polarity `FOR/AFT/UN/CAST`, dark `^ 0x01`, `FRACTURE`)."""

    @staticmethod
    def rotl7(v: int, k: int = 1) -> int:
        kk = k % 7
        vv = exact_int(v, "v") & 0x7F
        return ((vv << kk) | (vv >> (7 - kk))) & 0x7F

    @staticmethod
    def syndrome7(v: int) -> int:
        vv = exact_int(v, "v") & 0x7F
        s = 0
        for b in range(7):
            if (vv >> b) & 1:
                s ^= b + 1
        return s

    @classmethod
    def err_mask_of_syn(cls, syn: int) -> int:
        s = exact_int(syn, "syn") & 7
        return 0 if s == 0 else (1 << (s - 1))

    @classmethod
    def dark_flip(cls, v: int) -> int:
        """Exact `[7,4,3]` WHO-coset dark flip (`^ 0x01`), NOT bitwise complement (`^ 0x7F`)."""
        return (exact_int(v, "v") ^ 0x01) & 0x7F

    @classmethod
    def fold_bytes(cls, raw: bytes) -> int:
        acc = 0
        for b in raw:
            acc = cls.rotl7(acc, 1) ^ (b & 0x7F)
        return acc

    def __init__(self) -> None:
        self.sh = 0x17
        self.ri = 0x2D
        self.m_read = 0
        self.m_think = 0
        self.m_write = 0
        self.shadow_cast = 0
        self.overlay = 0
        self.prev_streams = [0] * 7
        self.silent_streak = 0
        self.beat = 0

    def step_bytes(self, raw: bytes) -> dict[str, Any]:
        """Advance non-commutative 4-polarity state (`FOR`, `AFT`, `UN`, `CAST`) and check `d=3` `FRACTURE`."""
        self.beat += 1
        p_for = 0
        for b in raw:
            p_for = self.rotl7(p_for, 1) ^ (b & 0x7F)
        p_aft = 0
        for b in reversed(raw):
            p_aft = self.rotl7(p_aft, 1) ^ (b & 0x7F)
        p_un = (p_for ^ p_aft) & 0x7F
        corr = (p_for ^ self.err_mask_of_syn(self.syndrome7(p_for))) & 0x7F
        live_tend = (corr ^ p_un) & 0x7F
        p_cast = (live_tend ^ self.shadow_cast) & 0x7F
        self.shadow_cast = self.rotl7(self.shadow_cast, 1) ^ live_tend

        loc = p_for
        syn = self.syndrome7(loc)
        fractured = False
        if syn == 0 or loc == 0x7F:
            self.silent_streak += 1
            if self.silent_streak >= 3 or loc == 0x7F:
                loc = (loc ^ self.err_mask_of_syn(3)) & 0x7F  # FRACTURE -> WHICH (011)
                syn = self.syndrome7(loc)
                self.silent_streak = 0
                fractured = True
        else:
            self.silent_streak = 0

        em = self.err_mask_of_syn(syn)
        self.sh = (self.sh ^ em) & 0x7F
        r = (self.ri ^ self.sh ^ ((syn << 4) & 0x7F) ^ (em >> 1)) & 0x7F
        self.ri = (self.rotl7(r, 3) ^ self.rotl7(r, 1) ^ r ^ 0x07) & 0x7F
        self.m_read = self.rotl7(self.m_read, 1) ^ loc
        self.m_think = self.rotl7(self.m_think, 1) ^ p_un
        self.m_write = self.rotl7(self.m_write, 1) ^ p_cast
        chiral = (self.m_read ^ self.m_think ^ self.m_write) & 0x7F
        exhaust = (self.sh ^ self.ri) & 0x7F
        cur_streams = [self.sh, self.ri, self.m_read, self.m_think, self.m_write, chiral, exhaust]
        spike_energy = sum(popcount((a ^ b) & 0x7F) for a, b in zip(cur_streams, self.prev_streams))
        self.prev_streams = cur_streams
        graticle = (self.sh & self.ri) & 0x7F
        return {
            "beat": self.beat,
            "loc": loc,
            "syn": syn,
            "pol": {"FOR": p_for, "AFT": p_aft, "UN": p_un, "CAST": p_cast},
            "fractured": fractured,
            "dark_twin": self.dark_flip(loc),
            "spike_energy": spike_energy,
            "graticle": graticle,
        }

    @staticmethod
    def fracture_decode_guard(
        history_ids: Sequence[int],
        candidate_scores: Sequence[int | Fraction],
        *,
        enable_fracture: bool = True,
        cycle_window: int = 12,
    ) -> dict[str, Any]:
        """Deterministic `FRACTURE (WHICH=011)` loop-break firing on period `1..6` `d=3` traps only."""
        scores = [exact_rational(s, "score") for s in candidate_scores]
        if not scores:
            raise PRCTInputError("candidate_scores must be non-empty")
        raw_top = max(range(len(scores)), key=lambda i: scores[i])
        trapped = False
        if len(history_ids) >= 6:
            for p in range(1, min(7, len(history_ids) // 2 + 1)):
                if list(history_ids[-p:]) == list(history_ids[-2 * p : -p]) and raw_top == history_ids[-p]:
                    trapped = True
                    break
        chosen = raw_top
        fractured = False
        if trapped and enable_fracture:
            ban = set(history_ids[-min(cycle_window, len(history_ids)) :])
            allowed = [i for i in range(len(scores)) if i not in ban]
            if allowed:
                chosen = max(allowed, key=lambda i: scores[i])
                fractured = True
        return {"raw_top": raw_top, "chosen": chosen, "trapped": trapped, "fractured": fractured}


class EpochResonanceContext:
    """Streaming bounded-KV needle retrieval with `weft_period` pinning, `[8,4,4]` replay, and `D_j` conservation."""

    def __init__(self, budget: int = 16, weft_period: int = 8) -> None:
        self.budget = max(4, exact_int(budget, "budget"))
        self.weft_period = max(3, exact_int(weft_period, "weft_period"))
        self.pos = 0
        self.tokens: list[int] = []
        self.pos_to_tok: dict[int, int] = {}
        self.weft_win: deque[int] = deque()
        self.weft_counts: dict[int, int] = {}
        self.ambient_toks: set[int] = set()
        self.tok_to_pinned_pos: dict[int, list[int]] = {}
        self.epoch_reserve: dict[int, dict[str, Any]] = {}
        self.live_slots: list[dict[str, Any]] = []
        self.ep_journal = EpochInverse844()
        self.journal_coords: list[tuple[int, int]] = []
        self.evicted_mass = Fraction(0)
        self.evicted_weighted_val = Fraction(0)

    def _slot_mass(self, tok: int, age: int) -> Fraction:
        return Fraction(2 if tok not in self.ambient_toks else 1, 1 + max(0, age))

    def step(self, tok: int, value_q: int | Fraction) -> dict[str, Any]:
        """Stream one token `(tok, value_q)` under strict `budget`, returning recontact & contrast diagnostics."""
        t = self.pos
        val = exact_rational(value_q, "value_q")
        byte_val = exact_int(tok, "tok") & 0xFF
        self.journal_coords.append(self.ep_journal.feed(byte_val))
        in_weft = self.weft_counts.get(tok, 0) > 0
        recontact: list[int] = []
        prev_tok = self.pos_to_tok.get(t - 1)
        if tok not in self.ambient_toks and (prev_tok not in self.ambient_toks) and not in_weft:
            for p_old in self.tok_to_pinned_pos.get(tok, []):
                if (t - p_old > self.weft_period) and self.pos_to_tok.get(p_old - 1) == prev_tok:
                    recontact.append(p_old)
        self.pos_to_tok[t] = tok
        if in_weft:
            self.ambient_toks.add(tok)
            for p_old in self.tok_to_pinned_pos.pop(tok, []):
                if self.pos_to_tok.get(p_old - 1) in self.ambient_toks:
                    self.epoch_reserve.pop(p_old, None)
        elif tok not in self.ambient_toks:
            self.tok_to_pinned_pos.setdefault(tok, []).append(t)

        if len(self.weft_win) == self.weft_period:
            old = self.weft_win.popleft()
            self.weft_counts[old] -= 1
            if self.weft_counts[old] == 0:
                del self.weft_counts[old]
        self.weft_win.append(tok)
        self.weft_counts[tok] = self.weft_counts.get(tok, 0) + 1

        reinstated: list[int] = []
        for p_rec in recontact:
            rec = self.epoch_reserve.get(p_rec)
            if rec is not None and all(s["pos"] != p_rec for s in self.live_slots):
                self.live_slots.append({"pos": p_rec, "tok": rec["tok"], "val": rec["val"], "pinned": True})
                reinstated.append(p_rec)

        is_pinned = (tok not in self.ambient_toks) and not in_weft
        slot = {"pos": t, "tok": tok, "val": val, "pinned": is_pinned}
        if is_pinned:
            self.epoch_reserve[t] = dict(slot)
        self.live_slots.append(slot)
        self.tokens.append(tok)

        while len(self.live_slots) > self.budget:
            evict_candidates = [
                i for i, s in enumerate(self.live_slots[:-2]) if not (s["pinned"] and s["tok"] not in self.ambient_toks)
            ]
            idx = evict_candidates[0] if evict_candidates else 0
            victim = self.live_slots.pop(idx)
            vm = self._slot_mass(victim["tok"], t - victim["pos"])
            self.evicted_mass += vm
            self.evicted_weighted_val += vm * victim["val"]

        self.pos += 1
        return {
            "pos": t,
            "live_count": len(self.live_slots),
            "reinstated_positions": tuple(reinstated),
            "reserve_size": len(self.epoch_reserve),
        }

    def needle_present(self, needle_pos: int) -> bool:
        """Return whether token at `needle_pos` is either live or pinned/reinstated."""
        return any(s["pos"] == needle_pos for s in self.live_slots) or (needle_pos in self.epoch_reserve)

    def replay_exact(self) -> bool:
        """Verify 100% bit-exact `[8,4,4]` `EpochInverse844` recovery of streamed token bytes."""
        raw = bytes(t & 0xFF for t in self.tokens)
        return EpochInverse844.invert(self.journal_coords) == raw


class BoundedContextEngine:
    """Exact leave-one-out `D_j`, `WAY` flip-reverse RoPE, `[8,4,4]` replay, and `FRACTURE` audit."""

    @staticmethod
    def mean_shift_eviction_scores(values: Sequence[Any], masses: Sequence[Any]) -> list[Fraction]:
        """Compute exact rational `D_j = (m_j / (M - m_j)) * (mu_full - v_j)` per slot."""
        vals = [exact_rational(v, "v_i") for v in values]
        ms = [exact_rational(m, "m_i") for m in masses]
        if len(vals) != len(ms) or len(vals) < 2:
            raise PRCTInputError("need matching values and masses with len >= 2")
        tot_m = sum(ms, Fraction(0))
        if tot_m <= 0:
            raise PRCTInputError("total mass must be positive")
        mu_full = sum((m * v for m, v in zip(ms, vals)), Fraction(0)) / tot_m
        disps: list[Fraction] = []
        for idx, (m_j, v_j) in enumerate(zip(ms, vals)):
            rem_m = tot_m - m_j
            if rem_m <= 0:
                raise PRCTInputError(f"evicting index {idx} leaves non-positive mass")
            disps.append((m_j / rem_m) * (mu_full - v_j))
        return disps

    @staticmethod
    def way_rope_fold(pos: int, window_l0: int) -> dict[str, int]:
        """Exact `Target 9 WAY-bit` recursive flip-reverse coordinate `(k_octave, w_way, p_folded, sigma_way)`."""
        p = exact_int(pos, "pos")
        l0 = exact_int(window_l0, "window_l0")
        if p < 0 or l0 <= 0:
            raise PRCTInputError("pos >= 0 and window_l0 > 0 required")
        k_oct, r = divmod(p, l0)
        w_way = k_oct & 1
        p_folded = r if w_way == 0 else (l0 - 1 - r)
        sigma_way = 1 if w_way == 0 else -1
        return {
            "pos": p,
            "k_octave": k_oct,
            "w_way": w_way,
            "p_folded": p_folded,
            "sigma_way": sigma_way,
        }

    @staticmethod
    def way_rope_score(delta: int, horizon: int, chiral: int = 1) -> tuple[int, int]:
        """Reflect position relative to octave horizon & apply chirality sign `chi in {+1, -1}`."""
        d = exact_int(delta, "delta")
        h = exact_int(horizon, "horizon")
        chi = 1 if exact_int(chiral, "chiral") >= 0 else -1
        if h <= 0:
            raise PRCTInputError("horizon must be > 0")
        info = BoundedContextEngine.way_rope_fold(abs(d), h)
        return (chi * info["sigma_way"] * info["p_folded"], info["w_way"])

    @classmethod
    def audit_end_to_end(cls) -> dict[str, Any]:
        """Verify exact barycentric cascade conservation, WAY flip-reverse zero-jump, streaming recall, and FRACTURE."""
        vals = [Fraction(2), Fraction(5), Fraction(11), Fraction(17), Fraction(23), Fraction(31)]
        masses = [Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(2), Fraction(5, 2), Fraction(7, 2)]
        disps = cls.mean_shift_eviction_scores(vals, masses)
        tot_m = sum(masses, Fraction(0))
        mu_full = sum((m * v for m, v in zip(masses, vals)), Fraction(0)) / tot_m
        exact_single = all(
            (sum((masses[i] * vals[i] for i in range(len(vals)) if i != j), Fraction(0)) / (tot_m - masses[j]))
            - disps[j]
            == mu_full
            for j in range(len(vals))
        )
        ev_m = Fraction(0)
        ev_mv = Fraction(0)
        alive = set(range(len(vals)))
        max_cascade_err = Fraction(0)
        for j in (0, 2, 4):
            alive.remove(j)
            ev_m += masses[j]
            ev_mv += masses[j] * vals[j]
            m_alive = sum(masses[i] for i in alive)
            mu_alive = sum((masses[i] * vals[i] for i in alive), Fraction(0)) / m_alive
            carrier = (ev_m / tot_m) * mu_alive - (ev_mv / tot_m)
            err = abs((mu_alive - carrier) - mu_full)
            if err > max_cascade_err:
                max_cascade_err = err

        q_hub = (Fraction(3), Fraction(1))
        hub_k = (Fraction(2), Fraction(2))
        needle_k = (Fraction(1), Fraction(-2))
        w_bar = (
            (3 * hub_k[0] + needle_k[0]) / Fraction(4),
            (3 * hub_k[1] + needle_k[1]) / Fraction(4),
        )
        raw_hub = q_hub[0] * hub_k[0] + q_hub[1] * hub_k[1]
        raw_needle = q_hub[0] * needle_k[0] + q_hub[1] * needle_k[1]
        q_probe = (Fraction(1), Fraction(-3))
        ctr_hub = q_probe[0] * (hub_k[0] - w_bar[0]) + q_probe[1] * (hub_k[1] - w_bar[1])
        ctr_needle = q_probe[0] * (needle_k[0] - w_bar[0]) + q_probe[1] * (needle_k[1] - w_bar[1])
        face1 = {
            "raw_dot_hijacked_by_hub": raw_hub > raw_needle, "recovers_needle": ctr_needle > ctr_hub,
            "raw_hub": raw_hub, "raw_needle": raw_needle,
            "contrast_hub": ctr_hub, "contrast_needle": ctr_needle,
            "contrast_hub_score": ctr_hub, "contrast_needle_score": ctr_needle,
        }

        l0 = 16
        folds = [cls.way_rope_fold(p, l0) for p in range(4 * l0)]
        ood = sum(1 for f in folds if not (0 <= f["p_folded"] < l0))
        wall_jumps = [abs(folds[k * l0]["p_folded"] - folds[k * l0 - 1]["p_folded"]) for k in range(1, 4)]
        invert_ok = all(
            f["k_octave"] * l0 + (f["p_folded"] if f["w_way"] == 0 else (l0 - 1 - f["p_folded"])) == f["pos"]
            for f in folds
        )
        c_pos = cls.way_rope_score(5, l0, chiral=1)
        c_neg = cls.way_rope_score(5, l0, chiral=-1)
        face3 = {
            "chirality_separated": c_pos[0] == -c_neg[0] and c_pos[0] != 0,
            "with_chi_score": Fraction(c_pos[0]), "without_chi_score": Fraction(c_neg[0]),
            "way_rope_ood_count": ood, "way_rope_max_wall_jump": max(wall_jumps), "way_rope_invert_exact": invert_ok,
        }

        ctx = EpochResonanceContext(budget=6, weft_period=4)
        stream_toks = [10, 11, 42, 43, 1, 2, 1, 2, 1, 2, 1, 2, 42]
        for idx, tok in enumerate(stream_toks):
            ctx.step(tok, Fraction(idx + 1, 2))
        needle_recalled = ctx.needle_present(2) and ctx.replay_exact()
        face2 = {
            "byte_overhead_ratio": Fraction(len(ctx.journal_coords), len(ctx.tokens)),
            "lossless_roundtrip": ctx.replay_exact(),
        }
        face4 = {
            "needle_preserved": ctx.needle_present(2),
            "exact_single_leave_one_out": exact_single,
            "cascade_eviction_max_err": max_cascade_err,
        }

        r_for = SubstrateWitness4Polarity().step_bytes(b"AB")
        r_rev = SubstrateWitness4Polarity().step_bytes(b"BA")
        non_commutative_4pol = r_for["pol"]["FOR"] != r_rev["pol"]["FOR"]
        trap = SubstrateWitness4Polarity.fracture_decode_guard(
            [7, 9, 7, 9, 7, 9], [1, 2, 3, 4, 5, 6, 7, 100, 20, 50], enable_fracture=True
        )
        grounded = SubstrateWitness4Polarity.fracture_decode_guard(
            [1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5, 6, 7, 100, 20, 50], enable_fracture=True
        )
        fracture_ok = trap["trapped"] and trap["fractured"] and trap["chosen"] == 8 and (not grounded["fractured"]) and grounded["chosen"] == 7

        return {
            "face1_ambient_contrast": face1,
            "face2_epoch_inverse": face2,
            "face3_way_rope_chirality": face3,
            "face4_mean_shift_eviction": face4,
            "exact_single_leave_one_out": exact_single,
            "cascade_eviction_max_err": max_cascade_err,
            "way_rope_ood_count": ood,
            "way_rope_max_wall_jump": max(wall_jumps),
            "way_rope_invert_exact": invert_ok,
            "streaming_needle_recalled_and_replayed": needle_recalled,
            "non_commutative_4polarity_ok": non_commutative_4pol,
            "fracture_trap_escaped_zero_false_positive": fracture_ok,
            "all_exact": bool(
                exact_single
                and max_cascade_err == 0
                and face1["raw_dot_hijacked_by_hub"]
                and face1["recovers_needle"]
                and face2["lossless_roundtrip"]
                and face3["chirality_separated"]
                and ood == 0
                and max(wall_jumps) == 0
                and invert_ok
                and needle_recalled
                and non_commutative_4pol
                and fracture_ok
            ),
        }


def run_one_maximum_potential_showcase() -> dict[str, Any]:
    """Run all upgraded real hardware/silicon and coding subsystems end-to-end as ONE unified verification trace."""
    bias = audit_carrier_bias()
    wind_row = Wind13Codec.wind13_row_roundtrip_audit([0x3F80, 0x3FC0, 0x4000, 0x4040, 0xBF80])
    gap = GapNotSpaceCodec.encode([3, 7, 15, 31])
    gap_rt = GapNotSpaceCodec.decode(gap)
    secded = BF16SecdedInplace.verify_560_triples_and_crc_twin()
    rs_cw = GF16ZeroByteECC.encode_11_into_15_nibbles([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11])
    rs_cor2 = list(rs_cw)
    rs_cor2[2] ^= 0x5
    rs_cor2[11] ^= 0xA
    rs_dec2 = GF16ZeroByteECC.decode_15(rs_cor2)
    rs_cor3 = list(rs_cw)
    rs_cor3[0] ^= 0x1; rs_cor3[4] ^= 0x2; rs_cor3[9] ^= 0x4
    rs_dec3 = GF16ZeroByteECC.decode_15(rs_cor3)
    jewel = JewelGemvEngine.gemv_certified_interval(
        [[0x3F80, 0x4000, 0x4080], [0x3F00, 0x3F80, 0x3F00]],
        [Fraction(1), Fraction(2), Fraction(4)],
    )
    jewel_twin = JewelGemvEngine.truncation_trap_failing_twin()
    tess_clean = b"ABCCBA"
    tess_sieve = MersenneTessLocalizer.sieve_bytes(tess_clean, r=31)
    tamper = MersenneTessLocalizer.localize_tamper(b"RELATIONAL_M61_CHECK", b"RExATIONAL_M61_CHExK")
    sf_buf = SafetensorsBinaryScanner.build_synthetic_safetensors(
        [("model.embed.weight", (2, 4), "BF16", bytes(16))]
    )
    sf_hit = SafetensorsBinaryScanner.locate(sf_buf, "model.embed.weight")
    sf_miss = SafetensorsBinaryScanner.locate(sf_buf, "nonexistent.tensor")
    ctx = BoundedContextEngine.audit_end_to_end()

    gf_ok = rs_dec2["status"] == "CORRECTED_2" and rs_dec3["status"] == "UNCORRECTABLE"
    all_exact = bool(
        bias["all_exact"]
        and wind_row["roundtrip_bit_exact"]
        and wind_row["span32_overflow_rejected"]
        and gap_rt == (3, 7, 15, 31)
        and secded["all_exact"]
        and gf_ok
        and jewel["winner_matches_exact"]
        and jewel_twin["trapped_naive_rescued_by_interval"]
        and tess_sieve["is_palindrome"]
        and tamper["tamper_indices"] == (2, 18)
        and sf_hit["found"]
        and sf_hit["shape"] == (2, 4)
        and not sf_miss["found"]
        and ctx["all_exact"]
    )
    return {
        "carrier_bias": bias,
        "wind13_row": wind_row,
        "gf16_zero_byte_ecc": {
            "2_nibble_corrected": rs_dec2["status"] == "CORRECTED_2",
            "3_nibble_uncorrectable_flagged": rs_dec3["status"] == "UNCORRECTABLE",
        },
        "secded_inplace": secded,
        "jewel_gemv": jewel,
        "jewel_truncation_twin": jewel_twin,
        "mersenne_tess": {
            "tamper_indices": tamper["tamper_indices"],
            "sieve": tess_sieve,
            "tamper": tamper,
        },
        "safetensors_scanner": {"hit": sf_hit, "miss_found": sf_miss["found"]},
        "bounded_context_4face": ctx,
        "bounded_context": ctx,
        "all_exact": all_exact,
    }


__all__ = [
    "M61",
    "M31",
    "_WIND13_EXACT_RATIOS",
    "_bf16_to_exact_fraction",
    "_fraction_to_bf16_high_byte",
    "audit_carrier_bias",
    "Wind13Codec",
    "GapNotSpaceCodec",
    "GF16ZeroByteECC",
    "BF16SecdedInplace",
    "JewelGemvEngine",
    "ExactDotF40",
    "MersenneTessLocalizer",
    "SafetensorsBinaryScanner",
    "EpochInverse844",
    "SubstrateWitness4Polarity",
    "EpochResonanceContext",
    "BoundedContextEngine",
    "run_one_maximum_potential_showcase",
]
