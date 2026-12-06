namespace PRCTOne

/-!
# Transfer, Klein-4 Syzygy, Gram Threshold, MISS Recovery & Pure-Order Inversions

Zero-`sorry` Lean 4 formalization of the cross-corpus mathematical upgrades:
  1. Theorem T (`theorem_T_positivity_transfer` & `theorem_T_witness_transfer`)
  2. Theorem 8A (`v4_completeness` & `v4_quadratic_syzygy`)
  3. §6B Gram 3-Cycle Chebyshev Threshold (`gram_3cycle_factorization`)
  4. Exponent-Window `MISS` Parity Cancellation (`miss_single_word_xor_recover`)
  5. Pure-Order Collatz Downward Inversion Law (`inv_down_odd_exact`)
-/

def sumNat (n : Nat) (f : Nat → Int) : Int :=
  match n with
  | 0 => 0
  | k + 1 => sumNat k f + f k

theorem sumNat_nonneg (n : Nat) (f : Nat → Int) (hf : ∀ i, i < n → f i ≥ 0) :
    sumNat n f ≥ 0 := by
  induction n with
  | zero => simp [sumNat]
  | succ k ih =>
      simp [sumNat]
      have hk := ih (fun i hi => hf i (Nat.lt_succ_of_lt hi))
      have hlast := hf k (Nat.lt_succ_self k)
      omega

theorem theorem_T_positivity_transfer (m : Nat) (w q : Nat → Int)
    (hw : ∀ i, i < m → w i ≥ 0)
    (hq : ∀ i, i < m → q i ≥ 0) :
    sumNat m (fun i => w i * q i) ≥ 0 := by
  apply sumNat_nonneg
  intro i hi
  exact Int.mul_nonneg (hw i hi) (hq i hi)

theorem theorem_T_witness_transfer (m : Nat) (w q : Nat → Int)
    (hw : ∀ i, i < m → w i ≥ 0)
    (hneg : sumNat m (fun i => w i * q i) < 0) :
    ∃ i, i < m ∧ w i > 0 ∧ q i < 0 := by
  induction m with
  | zero => simp [sumNat] at hneg
  | succ k ih =>
      simp [sumNat] at hneg
      by_cases hlast : w k > 0 ∧ q k < 0
      · exact ⟨k, Nat.lt_succ_self k, hlast⟩
      · have hprod : w k * q k ≥ 0 := by
          have hwk := hw k (Nat.lt_succ_self k)
          by_cases hpos : w k > 0
          · have hqnonneg : q k ≥ 0 := by
              by_cases hqlt : q k < 0
              · exact False.elim (hlast ⟨hpos, hqlt⟩)
              · omega
            exact Int.mul_nonneg hwk hqnonneg
          · have hw0 : w k = 0 := by omega
            rw [hw0, Int.zero_mul]
            omega
        have hprev : sumNat k (fun i => w i * q i) < 0 := by omega
        rcases ih (fun i hi => hw i (Nat.lt_succ_of_lt hi)) hprev with ⟨i, hi, hwi, hqi⟩
        exact ⟨i, Nat.lt_succ_of_lt hi, hwi, hqi⟩

abbrev V4Tuple := Int × Int × Int × Int

def opPP (v : V4Tuple) : V4Tuple :=
  let (a, b, c, d) := v; let s := a + b + c + d; (s, s, s, s)

def opPM (v : V4Tuple) : V4Tuple :=
  let (a, b, c, d) := v; let s := a - b + c - d; (s, -s, s, -s)

def opMP (v : V4Tuple) : V4Tuple :=
  let (a, b, c, d) := v; let s := a + b - c - d; (s, s, -s, -s)

def opMM (v : V4Tuple) : V4Tuple :=
  let (a, b, c, d) := v; let s := a - b - c + d; (s, -s, -s, s)

def scale4 (v : V4Tuple) : V4Tuple :=
  let (a, b, c, d) := v; (4 * a, 4 * b, 4 * c, 4 * d)

def addV4 (u v : V4Tuple) : V4Tuple :=
  (u.1 + v.1, u.2.1 + v.2.1, u.2.2.1 + v.2.2.1, u.2.2.2 + v.2.2.2)

theorem v4_completeness (v : V4Tuple) :
    addV4 (addV4 (opPP v) (opPM v)) (addV4 (opMP v) (opMM v)) = scale4 v := by
  rcases v with ⟨a, b, c, d⟩
  simp [addV4, opPP, opPM, opMP, opMM, scale4]
  refine ⟨by omega, by omega, by omega, by omega⟩

theorem v4_quadratic_syzygy (u v : Int) :
    let rhoRe : V4Tuple := (1 + u, 1 - u, 1 + u, 1 - u)
    let rhoIm : V4Tuple := (v, v, -v, -v)
    let tIm : V4Tuple := (-2 * u * v, 2 * u * v, 2 * u * v, -2 * u * v)
    let pPM_rho := ((opPM rhoRe).1, (opPM rhoIm).1)
    let pMP_rho := ((opMP rhoRe).1, (opMP rhoIm).1)
    let pMM_tIm := (opMM tIm).1
    4 * pMM_tIm = (-2) * (pPM_rho.1 * pMP_rho.2 + pPM_rho.2 * pMP_rho.1) := by
  simp only [opPM, opMP, opMM, Int.mul_assoc, Int.neg_mul]
  have h1 : (1 + u - (1 - u) + (1 + u) - (1 - u)) = 4 * u := by omega
  have h2 : (v + v - -v - -v) = 4 * v := by omega
  have h3 : (-(2 * (u * v)) - 2 * (u * v) - 2 * (u * v) + -(2 * (u * v))) = -(8 * (u * v)) := by omega
  have hzero : (1 + u + (1 - u) - (1 + u) - (1 - u)) = 0 := by omega
  have hzero2 : (v - v + -v - -v) = 0 := by omega
  rw [h1, h2, h3, hzero, hzero2]
  simp only [Int.zero_mul, Int.add_zero]
  have hp : (4 * u) * (4 * v) = 16 * (u * v) := by
    rw [Int.mul_assoc 4 u (4 * v), Int.mul_comm u (4 * v), Int.mul_assoc 4 v u, ← Int.mul_assoc 4 4 (v * u), Int.mul_comm v u]
    omega
  rw [hp, Int.mul_neg, ← Int.mul_assoc 4 8 (u * v), ← Int.mul_assoc 2 16 (u * v)]
  omega

theorem gram_3cycle_factorization (s r : Int) :
    s * s * s - 3 * s * r * r - 2 * r * r * r = (s + r) * (s + r) * (s - 2 * r) := by
  have h1 : (s + r) * (s + r) = s * s + 2 * (s * r) + r * r := by
    rw [Int.add_mul, Int.mul_add, Int.mul_add, Int.mul_comm r s, Int.two_mul]
    omega
  rw [h1, Int.mul_sub, Int.add_mul, Int.add_mul, Int.add_mul, Int.add_mul]
  have h2 : 2 * (s * r) * s = 2 * (s * s * r) := by
    rw [Int.mul_assoc 2 (s * r) s, Int.mul_comm (s * r) s, ← Int.mul_assoc s s r]
  have h3 : (s * s) * (2 * r) = 2 * (s * s * r) := by
    rw [Int.mul_comm (s * s) (2 * r), Int.mul_assoc 2 r (s * s), Int.mul_comm r (s * s)]
  have h4 : (2 * (s * r)) * (2 * r) = 4 * (s * r * r) := by
    rw [Int.mul_assoc 2 (s * r) (2 * r), ← Int.mul_assoc (s * r) 2 r, Int.mul_comm (s * r) 2,
      Int.mul_assoc 2 (s * r) r, ← Int.mul_assoc 2 2 (s * r * r)]
    rfl
  have h5 : (r * r) * s = s * r * r := by
    rw [Int.mul_comm (r * r) s, Int.mul_assoc s r r]
  have h6 : (r * r) * (2 * r) = 2 * r * r * r := by
    rw [Int.mul_comm (r * r) (2 * r), Int.mul_assoc (2 * r) r r]
  have h7 : 3 * s * r * r = 3 * (s * r * r) := by
    rw [Int.mul_assoc 3 s r, Int.mul_assoc 3 (s * r) r]
  rw [h2, h3, h4, h5, h6, h7]
  omega

theorem miss_single_word_xor_recover (target rest : Nat) :
    (target ^^^ rest) ^^^ rest = target := by
  rw [Nat.xor_assoc, Nat.xor_self, Nat.xor_zero]

theorem inv_down_odd_exact (m t : Nat) :
    ((3 * (2 * m + 1) + (2 * t + 1) - 1) / 2) - ((2 * m + 1) / 2) = (2 * m + 1) + t := by
  have h1 : (3 * (2 * m + 1) + (2 * t + 1) - 1) = 2 * (3 * m + t + 1) + 1 := by omega
  have h2 : 2 * m + 1 = 2 * m + 1 := rfl
  rw [h1]
  have hd1 : (2 * (3 * m + t + 1) + 1) / 2 = 3 * m + t + 1 := by omega
  have hd2 : (2 * m + 1) / 2 = m := by omega
  rw [hd1, hd2]
  omega

end PRCTOne
