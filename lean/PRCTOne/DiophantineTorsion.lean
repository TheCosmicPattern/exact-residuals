/-
  PRCTOne/DiophantineTorsion.lean
  Formally proves universal integer Smith Normal / gcd torsion obstructions
  (`d ∣ a → d ∣ b → ¬ (d ∣ c) → a * x + b * y ≠ c`) plus the Q-vs-Z witness for `2x + 4y = 1; 6y = 6`.
-/
namespace PRCTOne

/-- Universal integral torsion obstruction: any modulus dividing every LHS coefficient yet failing
    to divide the RHS constant blocks all integer solutions `(x, y) ∈ Z^2` unconditionally. -/
theorem linear_mod_obstruction (d a b c x y : Int)
    (ha : d ∣ a) (hb : d ∣ b) (hc : ¬ d ∣ c) :
    a * x + b * y ≠ c := by
  intro heq
  have hlin : d ∣ a * x + b * y :=
    Int.dvd_add (Int.dvd_trans ha (Int.dvd_mul_right a x))
                (Int.dvd_trans hb (Int.dvd_mul_right b y))
  rw [heq] at hlin
  exact hc hlin

/-- Concrete Q-vs-Z separation (`solve("2x + 4y = 1; 6y = 6")`): rational solution `(-3/2, 1)` clears
    exact fractions while mod-2 torsion blocks EVERY integer solution `(x, y) ∈ Z^2`. -/
theorem torsion_2x4y_1_split :
    (2 * (-3 : Int) + 4 * (1 * 2) = 2 * (1 : Int) ∧ (6 * (1 : Int) = 6)) ∧
    (∀ x y : Int, 2 * x + 4 * y ≠ 1) := by
  refine ⟨by decide, ?_⟩
  intro x y
  exact linear_mod_obstruction 2 2 4 1 x y (by decide) (by decide) (by decide)

/-- Any `2x2` unimodular row/column operation `(u, v) -> (a*u + b*v, c*u + d*v)` preserves exact cofactor adjugate inverse `(det = +-1)`. -/
theorem unimodular_det_recover_identity (a b c d u v : Int) :
    d * (a * u + b * v) - b * (c * u + d * v) = (a * d - b * c) * u ∧
    a * (c * u + d * v) - c * (a * u + b * v) = (a * d - b * c) * v := by
  constructor
  · have h1 : d * (a * u + b * v) = (a * d) * u + (d * b) * v := by
      rw [Int.mul_add, Int.mul_comm d (a * u), Int.mul_assoc a u d, Int.mul_comm u d, ← Int.mul_assoc a d u, ← Int.mul_assoc d b v]
    have h2 : b * (c * u + d * v) = (b * c) * u + (b * d) * v := by
      rw [Int.mul_add, ← Int.mul_assoc b c u, ← Int.mul_assoc b d v]
    have h3 : (d * b) * v = (b * d) * v := by rw [Int.mul_comm d b]
    rw [h1, h2, h3]
    rw [Int.sub_mul]
    omega
  · have h1 : a * (c * u + d * v) = (a * c) * u + (a * d) * v := by
      rw [Int.mul_add, ← Int.mul_assoc a c u, ← Int.mul_assoc a d v]
    have h2 : c * (a * u + b * v) = (c * a) * u + (c * b) * v := by
      rw [Int.mul_add, ← Int.mul_assoc c a u, ← Int.mul_assoc c b v]
    have h3 : (a * c) * u = (c * a) * u := by rw [Int.mul_comm a c]
    have hcb : (c * b) * v = (b * c) * v := by rw [Int.mul_comm c b]
    rw [h1, h2, h3, hcb]
    rw [Int.sub_mul]
    omega

/-- No-Simpson Equality Theorem: when treatment/control odds match across two strata (`nt0 * nc1 = nt1 * nc0`),
    non-positive strata effects CANNOT reverse on pooled totals (`(yt0 + yt1)/(nt0 + nt1) <= (yc0 + yc1)/(nc0 + nc1)`). -/
theorem simpson_impossible_under_equal_mix
    (yt0 nt0 yc0 nc0 yt1 nt1 yc1 nc1 : Int)
    (hnt0 : 0 < nt0) (hnt1 : 0 < nt1)
    (hbal : nt0 * nc1 = nt1 * nc0)
    (h0 : yt0 * nc0 ≤ yc0 * nt0)
    (h1 : yt1 * nc1 ≤ yc1 * nt1) :
    (yt0 + yt1) * (nc0 + nc1) ≤ (yc0 + yc1) * (nt0 + nt1) := by
  have hnonneg : 0 ≤ nt0 + nt1 := by omega
  have hmix0 : nt0 * (nc0 + nc1) = (nt0 + nt1) * nc0 := by
    have hadd : (nt0 + nt1) * nc0 = nt0 * nc0 + nt1 * nc0 := Int.add_mul nt0 nt1 nc0
    have hmul : nt0 * (nc0 + nc1) = nt0 * nc0 + nt0 * nc1 := Int.mul_add nt0 nc0 nc1
    rw [hmul, hadd, hbal]
  have hmix1 : nt1 * (nc0 + nc1) = (nt0 + nt1) * nc1 := by
    have hadd : (nt0 + nt1) * nc1 = nt0 * nc1 + nt1 * nc1 := Int.add_mul nt0 nt1 nc1
    have hmul : nt1 * (nc0 + nc1) = nt1 * nc0 + nt1 * nc1 := Int.mul_add nt1 nc0 nc1
    rw [hmul, hadd, hbal]
  have hterm0 : nt0 * (yt0 * (nc0 + nc1)) ≤ nt0 * (yc0 * (nt0 + nt1)) := by
    have lhs0 : nt0 * (yt0 * (nc0 + nc1)) = yt0 * (nt0 * (nc0 + nc1)) := by rw [← Int.mul_assoc, Int.mul_comm nt0 yt0, Int.mul_assoc]
    have rhs0 : nt0 * (yc0 * (nt0 + nt1)) = (yc0 * nt0) * (nt0 + nt1) := by rw [← Int.mul_assoc, Int.mul_comm nt0 yc0]
    rw [lhs0, hmix0, rhs0]
    have hmul0 := Int.mul_le_mul_of_nonneg_right h0 hnonneg
    have hlhs_assoc : yt0 * ((nt0 + nt1) * nc0) = (yt0 * nc0) * (nt0 + nt1) := by
      rw [Int.mul_comm (nt0 + nt1) nc0, ← Int.mul_assoc]
    rw [hlhs_assoc]
    exact hmul0
  have hterm1 : nt1 * (yt1 * (nc0 + nc1)) ≤ nt1 * (yc1 * (nt0 + nt1)) := by
    have lhs1 : nt1 * (yt1 * (nc0 + nc1)) = yt1 * (nt1 * (nc0 + nc1)) := by rw [← Int.mul_assoc, Int.mul_comm nt1 yt1, Int.mul_assoc]
    have rhs1 : nt1 * (yc1 * (nt0 + nt1)) = (yc1 * nt1) * (nt0 + nt1) := by rw [← Int.mul_assoc, Int.mul_comm nt1 yc1]
    rw [lhs1, hmix1, rhs1]
    have hmul1 := Int.mul_le_mul_of_nonneg_right h1 hnonneg
    have hlhs_assoc1 : yt1 * ((nt0 + nt1) * nc1) = (yt1 * nc1) * (nt0 + nt1) := by
      rw [Int.mul_comm (nt0 + nt1) nc1, ← Int.mul_assoc]
    rw [hlhs_assoc1]
    exact hmul1
  have cancel_pos : ∀ (m A B : Int), 0 < m → m * A ≤ m * B → A ≤ B := by
    intro m A B hm hle
    rcases Int.lt_or_le B A with hlt | hok
    · have h1 : 1 ≤ A - B := by omega
      have hpos := Int.mul_le_mul_of_nonneg_left h1 (by omega : 0 ≤ m)
      rw [Int.mul_sub] at hpos
      omega
    · exact hok
  have hle0 : yt0 * (nc0 + nc1) ≤ yc0 * (nt0 + nt1) := cancel_pos nt0 _ _ hnt0 hterm0
  have hle1 : yt1 * (nc0 + nc1) ≤ yc1 * (nt0 + nt1) := cancel_pos nt1 _ _ hnt1 hterm1
  rw [Int.add_mul, Int.add_mul]
  omega

/-- Peer-reviewed Charig et al. (1986) kidney-stone Simpson Reversal (`N = 700`): Treatment A outperforms
    Treatment B in BOTH Small (`81/87 > 234/270`) and Large (`192/263 > 55/80`) stones, yet pools LOWER (`273/350 < 289/350`). -/
theorem charig_kidney_stones_simpson_reversal :
    (81 * 270 > 234 * 87) ∧
    (192 * 80 > 55 * 263) ∧
    ((81 + 192) * (270 + 80) < (234 + 55) * (87 + 263)) := by
  decide

end PRCTOne
