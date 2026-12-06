/-
  PRCTOne/TablesClosure.lean
  Face I formalization (Theorem I.6 & Failing Twin):
    1. Complement-doubled rule closure `(x, ~~~x)` eliminates ALL spurious hallucinations for arbitrary width `n`.
    2. Explicit positive-AND failing twin on `[7,4,3]` codewords (`0x07 &&& 0x19 = 0x01`, outside `ker H_7`).
-/
import PRCTOne.MersenneAndDarkKernel

namespace PRCTOne

/-- Pointwise consistency predicate for a complement-doubled join `(x &&& y, (~~~x) &&& (~~~y))`. -/
def polarizedPairConsistent {n : Nat} (x y : BitVec n) : Prop :=
  ∀ i : Fin n, (x[i.val] && y[i.val]) ≠ ((!x[i.val]) && (!y[i.val]))

/-- Universal Face I non-hallucination theorem: closing `(x, 1 ^ x)` leaves only exact equal rows (`0` spurious words). -/
theorem polarized_pair_consistent_iff_eq {n : Nat} (x y : BitVec n) :
    polarizedPairConsistent x y ↔ x = y := by
  constructor
  · intro hcons
    ext i hi
    have hbit := hcons ⟨i, hi⟩
    cases hx : x[i] <;> cases hy : y[i] <;> simp_all
  · intro heq
    subst heq
    intro i
    cases hx : x[i.val] <;> simp_all

/-- Non-vacuous failing twin (Theorem I.6): single-polarity bitwise AND of two valid `[7,4,3]` codewords
    leaves `ker(H_7)` (`0x07 &&& 0x19 = 0x01`, syndrome `1 ≠ 0`), proving positive closure hallucinates without complement doubling. -/
theorem hamming7_pos_and_hallucinates_witness :
    syndrome7 0x07#7 = 0#3 ∧ syndrome7 0x19#7 = 0#3 ∧ syndrome7 (0x07#7 &&& 0x19#7) ≠ 0#3 := by
  decide

end PRCTOne
