/-
  PRCTOne/ModNotCollatz.lean
  Exact modular involution `modNot`, separation between power-of-2 (`XOR`) and composite
  moduli (`m = 24`), exact Z-commutator `3*NOT(x)+q - NOT(3x+q) = 2*(q - 1)`, and uniqueness of `q = 1`.
-/
namespace PRCTOne

/-- Modular complement involution modulo `m`: `NOT_m(x) = (m - 1) - (x % m)`. -/
def modNot (m x : Nat) : Nat := (m - 1) - (x % m)

/-- On every positive modulus `m`, `modNot m` is an exact involution on `0 ≤ x < m`. -/
theorem modNot_involutive (m x : Nat) (_hm : 0 < m) (hx : x < m) :
    modNot m (modNot m x) = x := by
  unfold modNot
  have h1 : x % m = x := Nat.mod_eq_of_lt hx
  rw [h1]
  have hlt : m - 1 - x < m := by omega
  rw [Nat.mod_eq_of_lt hlt]
  omega

/-- Universal power-of-two specialization: for EVERY bit-width `w`, `modNot (2^w)` matches
    `w`-bit bitwise complement `x ^^^ allOnes w` identically. -/
theorem modNot_pow2_eq_xor (w : Nat) (x : BitVec w) :
    modNot (2 ^ w) x.toNat = (x ^^^ BitVec.allOnes w).toNat := by
  unfold modNot
  rw [Nat.mod_eq_of_lt x.isLt]
  have hnot : (x ^^^ BitVec.allOnes w) = ~~~x := by
    ext i hi
    simp [BitVec.getElem_not]
  rw [hnot, BitVec.toNat_not]

/-- Power-of-two specialization at `w = 4` (`m = 16`), subsumed by `modNot_pow2_eq_xor`. -/
theorem modNot_16_eq_xor :
    ∀ x : BitVec 4, modNot 16 x.toNat = (x ^^^ 0xF#4).toNat :=
  fun x => modNot_pow2_eq_xor 4 x

/-- Universal non-power-of-two separation: for EVERY modulus `0 < m < 2^w`,
    `modNot m 0 = m - 1 ≠ 2^w - 1 = (0 ^^^ (2^w - 1))`. -/
theorem modNot_nonpow2_neq_xor (m w : Nat) (hm : 0 < m) (hlt : m < 2 ^ w) :
    modNot m 0 ≠ (0 ^^^ (2 ^ w - 1)) := by
  unfold modNot
  simp only [Nat.zero_mod, Nat.sub_zero, Nat.zero_xor]
  omega

/-- Non-power-of-2 failing twin at `m = 24, w = 5`, subsumed by `modNot_nonpow2_neq_xor`. -/
theorem modNot_24_neq_xor31 :
    modNot 24 0 ≠ (0 ^^^ 31) :=
  modNot_nonpow2_neq_xor 24 5 (by decide) (by decide)

/-- Exact integer Collatz-NOT commutator: `(3 * (-x - 1) + q) - (-(3x + q) - 1) = 2 * (q - 1)`. -/
theorem collatz_commutator_identity (x q : Int) :
    (3 * (-x - 1) + q) - (-(3 * x + q) - 1) = 2 * (q - 1) := by
  omega

/-- `q = 1` is the UNIQUE odd shift across all `Z` making `3*NOT + q` commute identically with `NOT(3x + q)`. -/
theorem collatz_q1_unique_commuting (q : Int) :
    (∀ x : Int, 3 * (-x - 1) + q = -(3 * x + q) - 1) ↔ q = 1 := by
  constructor
  · intro h
    have h0 := h 0
    omega
  · intro hq x
    subst hq
    omega

/-- Explicit `q = 3` failing witness breaks commutativity by `+4` at `x = 0`. -/
theorem collatz_q3_obstruction_witness :
    (3 * (-(0 : Int) - 1) + 3) - (-(3 * (0 : Int) + 3) - 1) = 4 := by
  decide

end PRCTOne
