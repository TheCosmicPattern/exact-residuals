/-
  PRCTOne/SiliconWind13AndSecded.lean
  Formally proves:
    1. `bf16_wind13` exact 13-bit per-row pack/unpack bijection for ALL finite BF16 words
       within scope guard `span <= 31` + failing twin showing `span = 32` overflow aliases!
    2. `bf16_secded_inplace` `[16, 11, 4]` GF(16) cube table exactness (`BF16_ECC_GF16_CUBE`)
       AND exhaustive non-aliasing of all `C(16,3) = 560` distinct 3-word error triples!
-/
namespace PRCTOne

def bf16Sign (w : Nat) : Nat := w / 32768
def bf16Exp (w : Nat) : Nat := (w / 128) % 256
def bf16Mant (w : Nat) : Nat := w % 128

def packWind13 (minExp w : Nat) : Nat :=
  bf16Sign w * 4096 + (bf16Exp w - minExp) * 128 + bf16Mant w

def unpackWind13 (minExp desc13 : Nat) : Nat :=
  (desc13 / 4096) * 32768 + (minExp + (desc13 / 128) % 32) * 128 + (desc13 % 128)

/-- Universal lossless `bf16_wind13` bijection for every 16-bit BF16 word within `minExp <= exp <= minExp + 31`. -/
theorem wind13_roundtrip_exact (w minExp : Nat)
    (hw : w < 65536)
    (hlo : minExp ≤ bf16Exp w)
    (hhi : bf16Exp w - minExp ≤ 31) :
    unpackWind13 minExp (packWind13 minExp w) = w := by
  unfold unpackWind13 packWind13 bf16Sign bf16Exp bf16Mant at *
  have hdiv : w / 128 / 256 = w / 32768 := by rw [Nat.div_div_eq_div_mul]
  let s := w / 32768
  let de := (w / 128) % 256 - minExp
  let m := w % 128
  have hpacked_div128 : (s * 4096 + de * 128 + m) / 128 = s * 32 + de := by
    have hm : m < 128 := Nat.mod_lt w (by decide)
    have hrew : s * 4096 + de * 128 + m = m + 128 * (s * 32 + de) := by omega
    rw [hrew, Nat.add_mul_div_left _ _ (by decide), Nat.div_eq_of_lt hm]
    omega
  have hpacked_mod128 : (s * 4096 + de * 128 + m) % 128 = m := by
    have hrew : s * 4096 + de * 128 + m = m + 128 * (s * 32 + de) := by omega
    rw [hrew, Nat.add_mul_mod_self_left]
    exact Nat.mod_mod _ _
  have hpacked_div4096 : (s * 4096 + de * 128 + m) / 4096 = s := by
    have hlt : de * 128 + m < 4096 := by
      have hm : m < 128 := Nat.mod_lt w (by decide)
      omega
    have hrew : s * 4096 + de * 128 + m = (de * 128 + m) + 4096 * s := by omega
    rw [hrew, Nat.add_mul_div_left _ _ (by decide), Nat.div_eq_of_lt hlt]
    omega
  change (s * 4096 + de * 128 + m) / 4096 * 32768 +
    (minExp + (s * 4096 + de * 128 + m) / 128 % 32) * 128 +
    (s * 4096 + de * 128 + m) % 128 = w
  rw [hpacked_div4096, hpacked_div128, hpacked_mod128]
  have hs_le : s < 2 := by dsimp [s]; omega
  have hde_lt : (s * 32 + de) % 32 = de := by
    have hlt : de < 32 := by omega
    rw [Nat.add_comm, Nat.mul_comm s 32, Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hlt]
  rw [hde_lt]
  omega

/-- Failing twin: when exponent span reaches `32 > 31`, `desc13` overflows modulo `32` (`exp 159` aliases `127`). -/
theorem wind13_span32_overflow_aliases :
    let minExp := 127
    let wOverflow := 159 * 128
    unpackWind13 minExp (packWind13 minExp wOverflow) ≠ wOverflow := by
  decide

/-- Multiplication in `GF(16)` modulo irreducible polynomial `x^4 + x + 1` (`0x13`). -/
def gf16Step (x : BitVec 4) : BitVec 4 :=
  if x[3] then (x <<< 1) ^^^ 0x3#4 else x <<< 1

def gf16Mul (a b : BitVec 4) : BitVec 4 :=
  let a0 := a
  let a1 := gf16Step a0
  let a2 := gf16Step a1
  let a3 := gf16Step a2
  (if b[0] then a0 else 0#4) ^^^
  (if b[1] then a1 else 0#4) ^^^
  (if b[2] then a2 else 0#4) ^^^
  (if b[3] then a3 else 0#4)

def gf16Cube (x : BitVec 4) : BitVec 4 :=
  gf16Mul x (gf16Mul x x)

/-- Lookup table `BF16_ECC_GF16_CUBE` from `bf16_secded_inplace.h`. -/
def gf16CubeTable (k : Fin 16) : BitVec 4 :=
  match k.val with
  | 0  => 0x0#4 | 1  => 0x1#4 | 2  => 0x8#4 | 3  => 0xF#4
  | 4  => 0xC#4 | 5  => 0xA#4 | 6  => 0x1#4 | 7  => 0x1#4
  | 8  => 0xA#4 | 9  => 0xF#4 | 10 => 0xF#4 | 11 => 0xC#4
  | 12 => 0x8#4 | 13 => 0xA#4 | 14 => 0x8#4 | _  => 0xC#4

/-- Proves `BF16_ECC_GF16_CUBE[k] == k^3` in `GF(16)` for every word index `k in 0..15`. -/
theorem gf16_cube_table_exact :
    ∀ k : Fin 16, gf16Cube (BitVec.ofNat 4 k.val) = gf16CubeTable k := by
  decide

/-- Exhaustive coding-theory guarantee: NO distinct triple `(i, j, k)` in 16 words can alias single-word recovery! -/
theorem gf16_triple_cube_non_aliasing :
    ∀ i j k : BitVec 4, i ≠ j → j ≠ k → i ≠ k →
      (gf16Cube i ^^^ gf16Cube j ^^^ gf16Cube k) ≠ gf16Cube (i ^^^ j ^^^ k) := by
  decide

/-- Packing 2-bit ECC chunks into `[1:0]` leaves all 14 top protected bits `(w >>> 2)` strictly unchanged. -/
theorem partnerLsb_top14_disjoint (w : Nat) (b2 : Fin 4) :
    (((w / 4) * 4 + b2.val) / 4) = w / 4 := by
  have hb : b2.val < 4 := b2.isLt
  omega

/-- Universal Wind13 tiered split correctness: any tier base `minExp + 32 * t` within `[minExp+32*t, minExp+32*t+31]` roundtrips losslessly. -/
theorem wind13_tiered_split_exact (w minExp t : Nat)
    (hw : w < 65536)
    (hlo : minExp + 32 * t ≤ bf16Exp w)
    (hhi : bf16Exp w < minExp + 32 * (t + 1)) :
    unpackWind13 (minExp + 32 * t) (packWind13 (minExp + 32 * t) w) = w := by
  apply wind13_roundtrip_exact w (minExp + 32 * t) hw hlo
  omega

/-- XORing twice by any decoded top-14 syndrome mask restores the protected BF16 top-14 bits identically. -/
theorem secded_single_flip_recover (hi err : BitVec 14) :
    (hi ^^^ err) ^^^ err = hi := by
  ext i hi_lt
  simp only [BitVec.getElem_xor]
  cases hi[i] <;> cases err[i] <;> rfl

/-- Recursive overall parity and `[16, 11, 4]` Hamming syndrome over a 16-bit lane. -/
def secdedParLoop : Nat → BitVec 16 → Bool
  | 0, _ => false
  | k + 1, w => Bool.xor (w.getLsbD k) (secdedParLoop k w)

def secdedHamLoop : Nat → BitVec 16 → BitVec 4
  | 0, _ => 0#4
  | k + 1, w => secdedHamLoop k w ^^^ (if w.getLsbD k then BitVec.ofNat 4 k else 0#4)

def secded16Parity (w : BitVec 16) : Bool := secdedParLoop 16 w
def secded16Ham (w : BitVec 16) : BitVec 4 := secdedHamLoop 16 w
def secded16Valid (w : BitVec 16) : Prop := secded16Parity w = false ∧ secded16Ham w = 0#4

/-- Executable SECDED decoder: single-bit error (`parity = true`) repairs; 2-bit error (`parity = false, ham ≠ 0`) rejects (`none`). -/
def secded16Heal (w : BitVec 16) : Option (BitVec 16) :=
  if secded16Parity w then
    some (w ^^^ (1#16 <<< (secded16Ham w).toNat))
  else if secded16Ham w == 0#4 then
    some w
  else
    none

private theorem secdedParLoop_xor (k : Nat) (a b : BitVec 16) :
    secdedParLoop k (a ^^^ b) = Bool.xor (secdedParLoop k a) (secdedParLoop k b) := by
  induction k with
  | zero => rfl
  | succ n ih =>
    simp only [secdedParLoop, BitVec.getLsbD_xor, ih]
    cases a.getLsbD n <;> cases b.getLsbD n <;> cases secdedParLoop n a <;> cases secdedParLoop n b <;> rfl

private theorem xor4_step (x y : Bool) (c u v : BitVec 4) :
    (u ^^^ v) ^^^ (if Bool.xor x y then c else 0#4) =
    (u ^^^ (if x then c else 0#4)) ^^^ (v ^^^ (if y then c else 0#4)) := by
  cases x <;> cases y <;> ext i hi <;> simp [BitVec.getElem_xor] <;> cases u[i] <;> cases v[i] <;> cases c[i] <;> rfl

private theorem secdedHamLoop_xor (k : Nat) (a b : BitVec 16) :
    secdedHamLoop k (a ^^^ b) = secdedHamLoop k a ^^^ secdedHamLoop k b := by
  induction k with
  | zero => simp [secdedHamLoop]
  | succ n ih =>
    simp only [secdedHamLoop, BitVec.getLsbD_xor, ih]
    exact xor4_step (a.getLsbD n) (b.getLsbD n) (BitVec.ofNat 4 n) (secdedHamLoop n a) (secdedHamLoop n b)

private theorem secded16_single_error_syndrome :
    ∀ i : Fin 16, secded16Parity (1#16 <<< i.val) = true ∧ secded16Ham (1#16 <<< i.val) = BitVec.ofNat 4 i.val := by
  decide

private theorem secded16_double_error_syndrome :
    ∀ i j : Fin 16, i ≠ j →
      secded16Parity ((1#16 <<< i.val) ^^^ (1#16 <<< j.val)) = false ∧
      secded16Ham ((1#16 <<< i.val) ^^^ (1#16 <<< j.val)) ≠ 0#4 := by
  decide

/-- Full `[16, 11, 4]` SECDED single-bit repair theorem across ALL valid 16-bit codewords and ALL 16 bit indices. -/
theorem secded16_single_bit_heal_exact (w : BitVec 16) (i : Fin 16) (hv : secded16Valid w) :
    secded16Heal (w ^^^ (1#16 <<< i.val)) = some w := by
  rcases hv with ⟨hp, hh⟩
  have he := secded16_single_error_syndrome i
  have hpar : secded16Parity (w ^^^ (1#16 <<< i.val)) = true := by
    change secdedParLoop 16 (w ^^^ (1#16 <<< i.val)) = true
    rw [secdedParLoop_xor 16 w (1#16 <<< i.val)]
    change Bool.xor (secded16Parity w) (secded16Parity (1#16 <<< i.val)) = true
    rw [hp, he.1]
    rfl
  have hham : secded16Ham (w ^^^ (1#16 <<< i.val)) = BitVec.ofNat 4 i.val := by
    change secdedHamLoop 16 (w ^^^ (1#16 <<< i.val)) = BitVec.ofNat 4 i.val
    rw [secdedHamLoop_xor 16 w (1#16 <<< i.val)]
    change secded16Ham w ^^^ secded16Ham (1#16 <<< i.val) = BitVec.ofNat 4 i.val
    rw [hh, he.2, BitVec.zero_xor]
  unfold secded16Heal
  rw [hpar, hham]
  have hto : (BitVec.ofNat 4 i.val).toNat = i.val := by
    simp
  rw [hto]
  simp only [ite_true]
  congr 1
  ext b hb
  simp only [BitVec.getElem_xor]
  cases w[b] <;> cases (1#16 <<< i.val)[b] <;> rfl

/-- Full `[16, 11, 4]` SECDED double-bit rejection theorem: ALL 2-bit errors return `none` (never miscorrect). -/
theorem secded16_double_bit_rejected (w : BitVec 16) (i j : Fin 16) (hne : i ≠ j) (hv : secded16Valid w) :
    secded16Heal (w ^^^ ((1#16 <<< i.val) ^^^ (1#16 <<< j.val))) = none := by
  rcases hv with ⟨hp, hh⟩
  have he := secded16_double_error_syndrome i j hne
  have hpar : secded16Parity (w ^^^ ((1#16 <<< i.val) ^^^ (1#16 <<< j.val))) = false := by
    change secdedParLoop 16 (w ^^^ ((1#16 <<< i.val) ^^^ (1#16 <<< j.val))) = false
    rw [secdedParLoop_xor 16]
    change Bool.xor (secded16Parity w) (secded16Parity ((1#16 <<< i.val) ^^^ (1#16 <<< j.val))) = false
    rw [hp, he.1]
    rfl
  have hham : secded16Ham (w ^^^ ((1#16 <<< i.val) ^^^ (1#16 <<< j.val))) ≠ 0#4 := by
    change secdedHamLoop 16 (w ^^^ ((1#16 <<< i.val) ^^^ (1#16 <<< j.val))) ≠ 0#4
    rw [secdedHamLoop_xor 16]
    change secded16Ham w ^^^ secded16Ham ((1#16 <<< i.val) ^^^ (1#16 <<< j.val)) ≠ 0#4
    rw [hh, BitVec.zero_xor]
    exact he.2
  unfold secded16Heal
  rw [hpar]
  have hbeq : (secded16Ham (w ^^^ ((1#16 <<< i.val) ^^^ (1#16 <<< j.val))) == 0#4) = false := by
    cases h : (secded16Ham (w ^^^ ((1#16 <<< i.val) ^^^ (1#16 <<< j.val))) == 0#4)
    · rfl
    · exact absurd (beq_iff_eq.mp h) hham
  simp [hbeq]

end PRCTOne
