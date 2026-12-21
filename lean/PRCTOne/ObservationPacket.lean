/-
  PRCTOne/ObservationPacket.lean
  Double-entry conservation laws (`FOR + AFT + UN == WHOLE` and `FOR ^^^ AFT ^^^ UN == WHOLE`)
  plus [8,4,4] section-shift invariance of `lens(whole, delta, k)`.
-/
namespace PRCTOne

/-- Additive double-entry conservation: keeping residual `UN = WHOLE - FOR - AFT` recovers `WHOLE`. -/
theorem packet_additive_recompose (whole view_for lift_aft : Int) :
    view_for + lift_aft + (whole - view_for - lift_aft) = whole := by
  omega

/-- Generic `n`-bit XOR double-entry conservation: `(FOR ^^^ AFT) ^^^ (WHOLE ^^^ FOR ^^^ AFT) = WHOLE`. -/
theorem packet_xor_recompose {n : Nat} (whole view_for lift_aft : BitVec n) :
    (view_for ^^^ lift_aft) ^^^ (whole ^^^ view_for ^^^ lift_aft) = whole := by
  ext i h
  simp only [BitVec.getElem_xor]
  cases view_for[i] <;> cases lift_aft[i] <;> cases whole[i] <;> rfl

/-- Arbitrary-width lens section-shift theorem: for EVERY bit-width `n`,
    section shift `k` cancels identically across `AFT` and `UN`. -/
theorem lens_section_shift_recompose {n : Nat} (whole delta leader k : BitVec n) :
    let aft := leader ^^^ k
    let un := delta ^^^ aft
    let fwd := whole ^^^ delta
    (fwd ^^^ aft) ^^^ un = whole := by
  ext i h
  simp only [BitVec.getElem_xor]
  cases whole[i] <;> cases delta[i] <;> cases leader[i] <;> cases k[i] <;> rfl

/-- `[8,4,4]` width-8 specialization of `lens_section_shift_recompose`. -/
theorem lens844_section_shift_recompose (whole delta leader k : BitVec 8) :
    let aft := leader ^^^ k
    let un := delta ^^^ aft
    let fwd := whole ^^^ delta
    (fwd ^^^ aft) ^^^ un = whole :=
  lens_section_shift_recompose whole delta leader k

/-- Two-step composable closure conservation (`next_cut` handoff retains total mass). -/
theorem packet_chain_two_step (whole view0 lift0 view1 lift1 : Int) :
    let un0 := whole - view0 - lift0
    let un1 := un0 - view1 - lift1
    (view0 + lift0) + (view1 + lift1) + un1 = whole := by
  omega

/-- Arbitrary-length list accumulation of `(view_for + lift_aft)` across `ClosureEngine.close` cuts. -/
def foldResolved : List (Int × Int) → Int
  | [] => 0
  | (vf, la) :: rest => (vf + la) + foldResolved rest

/-- Remaining unresolved residual after sequentially applying an arbitrary list of `(view_for, lift_aft)` cuts. -/
def foldResidual (whole : Int) : List (Int × Int) → Int
  | [] => whole
  | (vf, la) :: rest => foldResidual (whole - vf - la) rest

/-- Arbitrary-depth `ClosureEngine.close` double-entry conservation over any cut sequence. -/
theorem closure_k_step_conservation :
    ∀ (steps : List (Int × Int)) (whole : Int),
      foldResolved steps + foldResidual whole steps = whole := by
  intro steps
  induction steps with
  | nil => intro whole; simp [foldResolved, foldResidual]
  | cons hd tl ih =>
    intro whole
    cases hd with
    | mk vf la =>
      have hsub := ih (whole - vf - la)
      simp only [foldResolved, foldResidual]
      omega

/-- Exact two-step sequential defect-product factorization (`E_2 * E_1 = 1 - (a + b * (1 - a))`, Theorem IV.2). -/
theorem defect_product_two_step (a b : Int) :
    (1 - b) * (1 - a) = 1 - (a + b * (1 - a)) := by
  rw [Int.sub_mul, Int.one_mul]
  omega

end PRCTOne
