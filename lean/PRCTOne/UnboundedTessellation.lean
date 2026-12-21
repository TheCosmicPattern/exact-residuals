/-
  PRCTOne/UnboundedTessellation.lean
  Selected results for nonsymmetric tessellations, transport of exclusions and
  Implicatory Cartography unequal-window boundary-flux laws:
    1. `ut1_tree_root_telescoping`: arbitrary nonsymmetric planar binary tree root telescoping
       over ANY map `h : X -> Int` (no homomorphism hypothesis).
    2. `ut2_congruence_necessary` & `ut2_congruence_sufficient`: Delayed-Observation Congruence Criterion.
    3. `ut3_reassociation_displacement`: same-leaf reassociation difference equals observed endpoint shift.
    4. `ut4_dynamic_self_feedback_telescoping`: step-varying feedback telescoping with no selected epoch.
    5. `ut6_window7_complement_blind` & `ut6_window7_xor_linear`: 7-bit terminal cylinder of `H_inf`.
    6. `ut7_or_and_duality_window7` & `ut7_add_counterexample_ut2_fails`: operation natures & exact UT2 counterexample.
    7. `cartographic_window_flux_symmetric` & `cartographic_window_flux_oriented`:
       exact unequal-window identities `C11 - C00 = M(I) + M(I+d) - |I|` and `C10 - C01 = M(I) - M(I+d)`
       for arbitrary finite binary contact windows.
-/
namespace PRCTOne

/-- The shared reference need never be a recorded occurrence. No order
    on contexts, prescribed origin or fixed number of participants.
    The existential statement makes no choice part of the data. -/
theorem shared_reference {I T : Type} (context : I → T) (x y : I → Rat) :
    (∀ i j, context i = context j → x i - x j = y i - y j) ↔
    ∃ shift : T → Rat, ∀ i, y i = x i + shift (context i) := by
  classical
  constructor
  · intro equal
    have localShift (t : T) : ∃ b : Rat, ∀ i, context i = t → y i = x i + b := by
      by_cases h : ∃ j, context j = t
      · obtain ⟨j,hj⟩ := h
        refine ⟨y j - x j, ?_⟩
        intro i hi
        have same := equal i j (hi.trans hj.symm)
        grind
      · exact ⟨0, fun i hi => False.elim (h ⟨i,hi⟩)⟩
    exact ⟨fun t => Classical.choose (localShift t),
      fun i => Classical.choose_spec (localShift (context i)) i rfl⟩
  · rintro ⟨b,h⟩ i j hij
    rw [h i, h j, hij]
    grind

/-- The force contrast at a moving junction is independent of a common
    additive shift. At a match it still includes the signed velocity. -/
theorem junction_contrast (a b v d offset : Rat)
    (incoming : a = (1+d)*v) (outgoing : b = (1-d)*v) :
    ((a+offset)-(b+offset))/2 = d*v ∧
    ((a+offset)+(b+offset))/2 = v+offset := by
  grind

/-- The first incident field and an arbitrary joint observation of the
    other field. Unrestricted rational profiles. No order on the sites,
    assumption of pointwise sensing, or independent sensor choices. -/
theorem release_observability {I Y : Type} (observe : (I → Rat) → Y) :
    (∀ a b, observe a = observe b → a = b) ↔
    (∀ g h u v : I → Rat, (∀ i, g i + h i = u i + v i) →
      observe (fun i => g i - h i) = observe (fun i => u i - v i) →
      g = u ∧ h = v) := by
  constructor
  · intro injective g h u v first other
    have equal := injective _ _ other
    have both (i : I) : g i = u i ∧ h i = v i := by
      have sum := first i
      have diff : g i - h i = u i - v i := congrFun equal i
      grind
    exact ⟨funext fun i => (both i).1, funext fun i => (both i).2⟩
  · intro recover a b same
    have split (x : I → Rat) : (fun i => x i / 2 - -(x i / 2)) = x := by
      funext i
      grind
    have eq := recover (fun i => a i / 2) (fun i => -(a i / 2))
      (fun i => b i / 2) (fun i => -(b i / 2)) (by intro i; grind)
      (by rw [split, split]; exact same)
    funext i
    have half : a i / 2 = b i / 2 := congrFun eq.1 i
    grind

/-- A damper can absorb a nonzero wave. Exclude the degenerate zero
    coefficient, which would leave the common speed undetermined. -/
theorem silent_return (D Z v a : Rat) (live : D+Z ≠ 0)
    (balance : (D+Z)*v = Z*a) : 2*v-a = 0 ↔ D = Z ∨ a = 0 := by
  grind

/-- Per-branch power. All incident waves share the junction speed. -/
theorem junction_power (z a v : Rat) :
    z*(a*a - (2*v-a)*(2*v-a)) = 4*v*(z*(a-v)) := by
  grind

/-- A report may retain any family of facts on a whole occurrence.
    Even for infinitely many facts, negating existence of a common witness
    differs from excluding an individual fact on every witness. -/
theorem joint_exclusion {W I : Type} (adm : W → Prop) (p : I → W → Prop) :
    (¬ ∃ w, adm w ∧ ∀ i, p i w) ↔ ∀ w, adm w → ∃ i, ¬ p i w := by
  classical
  constructor
  · intro absent w hw
    exact Classical.byContradiction fun none =>
      absent ⟨w, hw, fun i => Classical.byContradiction fun hi => none ⟨i, hi⟩⟩
  · rintro exclude ⟨w, hw, all⟩
    obtain ⟨i, hi⟩ := exclude w hw
    exact hi (all i)

/-- Shortcut map on all integers. A transfer is the signed amount removed. -/
def shortcutZ (x : Int) : Int := if x % 2 = 0 then x / 2 else (3*x+1)/2
def transferZ (x : Int) : Int := x - shortcutZ x

/-- Exact collision criterion, including the full exceptional set. -/
theorem transfer_collision (x y : Int) :
    (transferZ x = transferZ y ∧ transferZ (shortcutZ x) = transferZ (shortcutZ y)) ↔
      x = y ∨ (x = 0 ∧ y = -1) ∨ (x = -1 ∧ y = 0) := by
  unfold transferZ shortcutZ
  repeat' split
  all_goals omega

/-- Separate existence of each stretch cannot replace the common state. -/
theorem transfer_obstruction (x : Int) :
    transferZ x = 5 → transferZ (shortcutZ x) = -3 →
    transferZ (shortcutZ (shortcutZ x)) = 4 := by
  unfold transferZ shortcutZ
  repeat' split
  all_goals omega

/-- Residual-kept two-scene eversion armature: keeping the exact anchor residual `q(2^s - 1)`
    across `z - 2^s w = q` (Scene A → B) and `y' - w = q` (Scene B → A) forces both
    `z - y' = (2^s - 1) * w` and `2^s * y' - z = q * (2^s - 1)` with no rounding loss. -/
theorem two_scene_eversion_armature (z y' w q pow2s : Int)
    (hAB : z - pow2s * w = q)
    (hBA : y' - w = q) :
    (z - y' = (pow2s - 1) * w) ∧
    (pow2s * y' - z = q * (pow2s - 1)) := by
  constructor
  · have hz : z = pow2s * w + q := by omega
    have hy : y' = w + q := by omega
    rw [hz, hy, Int.sub_mul, Int.one_mul]
    omega
  · have hz : z = pow2s * w + q := by omega
    have hy : y' = w + q := by omega
    rw [hz, hy, Int.mul_add, Int.mul_sub, Int.mul_one, Int.mul_comm q pow2s]
    omega

/-- W can be a whole joint configuration including the choice of correspondence.
    The target need share no participants or indexing with the original situation. -/
def possibleAt {W Y : Type} (admitted : W → Y → Prop) (p : W → Prop) (y : Y) :=
  ∃ w, admitted w y ∧ p w

/-- Existential transport preserves this complement exactly on a supported
    cell where no two admitted witnesses disagree about the condition. -/
theorem transport_negation_iff {W Y : Type} (r : W → Y → Prop) (p : W → Prop) (y : Y) :
    (possibleAt r (fun w => ¬ p w) y ↔ ¬ possibleAt r p y) ↔
    (∃ w, r w y) ∧ (∀ a b, r a y → r b y → p a → p b) := by
  classical
  constructor
  · intro law
    constructor
    · by_cases h : possibleAt r p y
      · obtain ⟨w, hw, _⟩ := h
        exact ⟨w, hw⟩
      · obtain ⟨w, hw, _⟩ := law.mpr h
        exact ⟨w, hw⟩
    · intro a b ha hb pa
      exact Classical.byContradiction fun nb => law.mp ⟨b, hb, nb⟩ ⟨a, ha, pa⟩
  · rintro ⟨⟨w, hw⟩, agree⟩
    constructor
    · rintro ⟨b, hb, nb⟩ ⟨a, ha, pa⟩
      exact nb (agree a b ha hb pa)
    · intro none
      exact ⟨w, hw, fun pw => none ⟨w, hw, pw⟩⟩

/-- Agreement on *all* source predicates requires one source value, even if
    its occurrences, alignments and continuations are numerous. -/
theorem all_source_exclusions_iff {W X Y : Type} (r : W → Y → Prop)
    (source : W → X) (y : Y) :
    (∀ p : X → Prop, possibleAt r (fun w => ¬ p (source w)) y ↔
                     ¬ possibleAt r (fun w => p (source w)) y) ↔
    (∃ w, r w y) ∧ (∀ a b, r a y → r b y → source a = source b) := by
  constructor
  · intro law
    refine ⟨((transport_negation_iff r (fun _ => True) y).mp (law (fun _ => True))).1, ?_⟩
    intro a b ha hb
    exact ((transport_negation_iff r (fun w => source a = source w) y).mp
      (law (fun x => source a = x))).2 a b ha hb rfl
  · rintro ⟨supported, unique⟩ p
    apply (transport_negation_iff r (fun w => p (source w)) y).mpr
    exact ⟨supported, fun a b ha hb pa => (unique a b ha hb) ▸ pa⟩

/-- Free nonsymmetric planar binary tree `Tree_A(Sigma)` with operation labels `A` and raw leaves `X` (UT0). -/
inductive RawTree (A X : Type) where
  | leaf (val : X) : RawTree A X
  | node (op : A) (left right : RawTree A X) : RawTree A X

/-- Raw evaluation of a planar tree BEFORE any observation exists (UT0). -/
def rawEval {A X : Type} (interp : A → X → X → X) : RawTree A X → X
  | .leaf v => v
  | .node a l r => interp a (rawEval interp l) (rawEval interp r)

/-- Sum of leaf observations for any map `h : X -> Int` (no homomorphism hypothesis). -/
def leafObsSum {A X : Type} (h : X → Int) : RawTree A X → Int
  | .leaf v => h v
  | .node _ l r => leafObsSum h l + leafObsSum h r

/-- Sum of internal local defects `delta_(a,h)(L, R) = h(L *_a R) - h(L) - h(R)` (UT1). -/
def defectObsSum {A X : Type} (interp : A → X → X → X) (h : X → Int) : RawTree A X → Int
  | .leaf _ => 0
  | .node a l r =>
      let lv := rawEval interp l
      let rv := rawEval interp r
      (h (interp a lv rv) - h lv - h rv) + defectObsSum interp h l + defectObsSum interp h r

/-- UT1: Exact root telescoping over arbitrary nonsymmetric planar trees for any map `h : X -> Int`. -/
theorem ut1_tree_root_telescoping {A X : Type} (interp : A → X → X → X) (h : X → Int) :
    ∀ t : RawTree A X, h (rawEval interp t) = leafObsSum h t + defectObsSum interp h t := by
  intro t
  induction t with
  | leaf v =>
      simp [rawEval, leafObsSum, defectObsSum]
  | node a l r ihl ihr =>
      simp only [rawEval, leafObsSum, defectObsSum]
      omega

/-- UT2 (Necessity): If `q` descends to an operation `bar_op` on observed values, `ker(q)` is a two-sided congruence. -/
theorem ut2_congruence_necessary {X Y : Type} (q : X → Y) (star : X → X → X) (bar_op : Y → Y → Y)
    (hdesc : ∀ x y, q (star x y) = bar_op (q x) (q y)) :
    ∀ x x' y y', q x = q x' → q y = q y' → q (star x y) = q (star x' y') := by
  intro x x' y y' hx hy
  rw [hdesc x y, hdesc x' y', hx, hy]

/-- UT2 (Sufficiency): Whenever `ker(q)` is a two-sided congruence and `q` has a section `s` (`q (s u) = u`),
    `bar_op u v := q (star (s u) (s v))` descends identically onto observed values. -/
theorem ut2_congruence_sufficient {X Y : Type} (q : X → Y) (s : Y → X) (star : X → X → X)
    (hsec : ∀ u, q (s u) = u)
    (hcong : ∀ x x' y y', q x = q x' → q y = q y' → q (star x y) = q (star x' y')) :
    ∀ x y, q (star x y) = q (star (s (q x)) (s (q y))) := by
  intro x y
  exact hcong x (s (q x)) y (s (q y)) (hsec (q x)).symm (hsec (q y)).symm

/-- UT3: Reassociation displacement across two trees with equal leaf sums equals observed endpoint displacement. -/
theorem ut3_reassociation_displacement {A X : Type} (interp : A → X → X → X) (h : X → Int)
    (t1 t2 : RawTree A X) (hleaves : leafObsSum h t1 = leafObsSum h t2) :
    defectObsSum interp h t1 - defectObsSum interp h t2 =
      h (rawEval interp t1) - h (rawEval interp t2) := by
  have h1 := ut1_tree_root_telescoping interp h t1
  have h2 := ut1_tree_root_telescoping interp h t2
  omega

/-- UT4: Step-varying self-feedback orbit `x_{j+1} = step_j(x_j, phi_j(x_j))` and its telescoped RHS. -/
def feedbackFinal {X : Type} : X → List ((X → X → X) × (X → X)) → X
  | x, [] => x
  | x, (star, phi) :: rest => feedbackFinal (star x (phi x)) rest

def feedbackTermsSum {X : Type} (h : X → Int) : X → List ((X → X → X) × (X → X)) → Int
  | _, [] => 0
  | x, (star, phi) :: rest =>
      let fb := phi x
      let nxt := star x fb
      (h fb + (h nxt - h x - h fb)) + feedbackTermsSum h nxt rest

/-- UT4: Dynamic self-feedback telescopes identically across arbitrary step sequences with no preselected epoch. -/
theorem ut4_dynamic_self_feedback_telescoping {X : Type} (h : X → Int) :
    ∀ (steps : List ((X → X → X) × (X → X))) (x0 : X),
      h (feedbackFinal x0 steps) = h x0 + feedbackTermsSum h x0 steps := by
  intro steps
  induction steps with
  | nil =>
      intro x0
      simp [feedbackFinal, feedbackTermsSum]
  | cons hd tl ih =>
      intro x0
      cases hd with
      | mk star phi =>
          simp only [feedbackFinal, feedbackTermsSum]
          have hrest := ih (star x0 (phi x0))
          omega

/-- Rank-free, arbitrary-width recursive terminal cylinder of `H_inf` for any column map
    `col : Nat → BitVec r` (subsumes all manual width-7 / width-10 numeral pinnings). -/
def hInfFold {r : Nat} (col : Nat → BitVec r) : (n : Nat) → BitVec n → BitVec r
  | 0, _ => 0#r
  | n + 1, v =>
      hInfFold col n (v.truncate n) ^^^ (if v[n] then col n else 0#r)

/-- Standard binary-column `H_inf` cylinder (`col k = k + 1`) at arbitrary width `n` and rank `r`. -/
def hInfWindow (r n : Nat) (v : BitVec n) : BitVec r :=
  hInfFold (fun k => BitVec.ofNat r (k + 1)) n v

/-- 7-bit terminal cylinder of `H_inf` (`columns = binary(1..7)`), as a 1-line specialization of `hInfWindow`. -/
def hInfWindow7 (v : BitVec 7) : BitVec 3 := hInfWindow 3 7 v

/-- 10-bit terminal cylinder of `H_inf` (`columns = binary(1..10)`), as a 1-line specialization of `hInfWindow`. -/
def hInfWindow10 (v : BitVec 10) : BitVec 4 := hInfWindow 4 10 v

private theorem bv_xor_step {r : Nat} (a b : Bool) (c : BitVec r) :
    (if (a ^^ b) then c else 0#r) = (if a then c else 0#r) ^^^ (if b then c else 0#r) := by
  cases a <;> cases b <;> simp

private theorem bv_or_and_step {r : Nat} (a b : Bool) (c : BitVec r) :
    (if (a || b) then c else 0#r) ^^^ (if (a && b) then c else 0#r) =
      (if a then c else 0#r) ^^^ (if b then c else 0#r) := by
  cases a <;> cases b <;> simp

private theorem bv_xor_swap4 {r : Nat} (a b c d : BitVec r) :
    (a ^^^ b) ^^^ (c ^^^ d) = (a ^^^ c) ^^^ (b ^^^ d) := by
  ext i hi
  simp only [BitVec.getElem_xor]
  cases a[i] <;> cases b[i] <;> cases c[i] <;> cases d[i] <;> rfl

private theorem bv_truncate_xor {n : Nat} (x y : BitVec (n + 1)) :
    (x ^^^ y).truncate n = x.truncate n ^^^ y.truncate n := by
  ext i hi
  simp

private theorem bv_truncate_or {n : Nat} (x y : BitVec (n + 1)) :
    (x ||| y).truncate n = x.truncate n ||| y.truncate n := by
  ext i hi
  simp

private theorem bv_truncate_and {n : Nat} (x y : BitVec (n + 1)) :
    (x &&& y).truncate n = x.truncate n &&& y.truncate n := by
  ext i hi
  simp

/-- Arbitrary-width, arbitrary-column XOR-linearity of `H_inf` (UT6.2, zero manual numeral pinning). -/
theorem hInfFold_xor_linear {r : Nat} (col : Nat → BitVec r) :
    ∀ {n : Nat} (x y : BitVec n),
      hInfFold col n (x ^^^ y) = hInfFold col n x ^^^ hInfFold col n y
  | 0, _, _ => by simp [hInfFold]
  | n + 1, x, y => by
      simp only [hInfFold, bv_truncate_xor, BitVec.getElem_xor, bv_xor_step]
      rw [hInfFold_xor_linear col (x.truncate n) (y.truncate n)]
      exact bv_xor_swap4 _ _ _ _

/-- Arbitrary-width, arbitrary-column OR/AND duality of `H_inf`:
    `delta_OR(x, y) ^^^ delta_AND(x, y) = H(x) ^^^ H(y)` (UT7, zero manual numeral pinning). -/
theorem hInfFold_or_and_duality {r : Nat} (col : Nat → BitVec r) :
    ∀ {n : Nat} (x y : BitVec n),
      (hInfFold col n (x ||| y) ^^^ hInfFold col n x ^^^ hInfFold col n y) ^^^
      (hInfFold col n (x &&& y) ^^^ hInfFold col n x ^^^ hInfFold col n y) =
      hInfFold col n x ^^^ hInfFold col n y := by
  have h_oa : ∀ {n : Nat} (x y : BitVec n),
      hInfFold col n (x ||| y) ^^^ hInfFold col n (x &&& y) =
        hInfFold col n x ^^^ hInfFold col n y := by
    intro n
    induction n with
    | zero => intro x y; simp [hInfFold]
    | succ n ih =>
        intro x y
        simp only [hInfFold, bv_truncate_or, bv_truncate_and, BitVec.getElem_or, BitVec.getElem_and]
        rw [bv_xor_swap4, ih, bv_or_and_step]
        exact bv_xor_swap4 _ _ _ _
  have hcancel : ∀ a b c : BitVec r, (a ^^^ c) ^^^ (b ^^^ c) = a ^^^ b := by
    intro a b c
    ext i hi
    simp only [BitVec.getElem_xor]
    cases a[i] <;> cases b[i] <;> cases c[i] <;> rfl
  intro n x y
  rw [BitVec.xor_assoc (hInfFold col n (x ||| y)), BitVec.xor_assoc (hInfFold col n (x &&& y))]
  rw [hcancel]
  exact h_oa x y

/-- Arbitrary-width complement shift of `H_inf`: `H(w ^^^ allOnes n) = H(w) ^^^ H(allOnes n)`. -/
theorem hInfFold_complement_shift {r n : Nat} (col : Nat → BitVec r) (w : BitVec n) :
    hInfFold col n (w ^^^ BitVec.allOnes n) = hInfFold col n w ^^^ hInfFold col n (BitVec.allOnes n) :=
  hInfFold_xor_linear col w (BitVec.allOnes n)

/-- Whenever `H(allOnes n) = 0#r` (every full Hamming cylinder `n = 2^r - 1`, `r ≥ 2`),
    `H_inf` is identically complement-blind (`UT6.3`, subsuming manual width-7 `decide`). -/
theorem hInfWindow_complement_blind_of_zero {r n : Nat}
    (h0 : hInfWindow r n (BitVec.allOnes n) = 0#r) (w : BitVec n) :
    hInfWindow r n (w ^^^ BitVec.allOnes n) = hInfWindow r n w := by
  unfold hInfWindow at h0 ⊢
  rw [hInfFold_complement_shift, h0, BitVec.xor_zero]

/-- UT6.3 on 7-bit terminal cylinder: 1-line specialization of `hInfWindow_complement_blind_of_zero`. -/
theorem ut6_window7_complement_blind :
    ∀ w : BitVec 7, hInfWindow7 (w ^^^ 0x7F#7) = hInfWindow7 w :=
  hInfWindow_complement_blind_of_zero (r := 3) (n := 7) (by decide)

/-- UT6.2 on 7-bit terminal cylinder: 1-line specialization of `hInfFold_xor_linear`. -/
theorem ut6_window7_xor_linear :
    ∀ x y : BitVec 7, hInfWindow7 (x ^^^ y) = hInfWindow7 x ^^^ hInfWindow7 y :=
  fun x y => hInfFold_xor_linear (fun k => BitVec.ofNat 3 (k + 1)) x y

/-- UT7 OR/AND duality on 7-bit terminal cylinder: 1-line specialization of `hInfFold_or_and_duality`. -/
theorem ut7_or_and_duality_window7 :
    ∀ x y : BitVec 7,
      (hInfWindow7 (x ||| y) ^^^ hInfWindow7 x ^^^ hInfWindow7 y) ^^^
      (hInfWindow7 (x &&& y) ^^^ hInfWindow7 x ^^^ hInfWindow7 y) =
      hInfWindow7 x ^^^ hInfWindow7 y :=
  fun x y => hInfFold_or_and_duality (fun k => BitVec.ofNat 3 (k + 1)) x y

private theorem hInfFold_zero {r : Nat} (col : Nat → BitVec r) :
    ∀ n : Nat, hInfFold col n 0#n = 0#r
  | 0 => rfl
  | n + 1 => by
      simp only [hInfFold]
      have ht : (0#(n + 1)).truncate n = 0#n := by ext i hi; simp
      have hb : (0#(n + 1))[n] = false := by simp
      rw [ht, hb, hInfFold_zero col n]
      simp

private theorem testBit_eq_false_of_lt {m k : Nat} (h : m < 2 ^ k) : m.testBit k = false := by
  rw [Nat.testBit, Nat.shiftRight_eq_div_pow, Nat.div_eq_of_lt h]
  rfl

private theorem hInfFold_ofNat_lt {r : Nat} (col : Nat → BitVec r)
    (m n : Nat) (hm : m < 2 ^ n) :
    ∀ k : Nat, hInfFold col (n + k) (BitVec.ofNat (n + k) m) = hInfFold col n (BitVec.ofNat n m)
  | 0 => rfl
  | k + 1 => by
      have hlt : m < 2 ^ (n + k) :=
        Nat.lt_of_lt_of_le hm (Nat.pow_le_pow_right (by omega) (Nat.le_add_right n k))
      have hlt1 : m < 2 ^ (n + k + 1) :=
        Nat.lt_of_lt_of_le hlt (Nat.pow_le_pow_right (by omega) (Nat.le_succ _))
      have hb : (BitVec.ofNat (n + k + 1) m)[n + k] = false := by
        rw [BitVec.getElem_eq_testBit_toNat, BitVec.toNat_ofNat, Nat.mod_eq_of_lt hlt1]
        exact testBit_eq_false_of_lt hlt
      have ht : (BitVec.ofNat (n + k + 1) m).truncate (n + k) = BitVec.ofNat (n + k) m := by
        apply BitVec.eq_of_toNat_eq
        simp [Nat.mod_eq_of_lt hlt]
      change hInfFold col (n + k) ((BitVec.ofNat (n + k + 1) m).truncate (n + k)) ^^^
          (if (BitVec.ofNat (n + k + 1) m)[n + k] then col (n + k) else 0#r) =
          hInfFold col n (BitVec.ofNat n m)
      rw [ht, hb]
      simp only [Bool.false_eq_true, ↓reduceIte, BitVec.xor_zero]
      exact hInfFold_ofNat_lt col m n hm k

private theorem hInfWindow_ofNat_4 {r : Nat} (m n : Nat) (hn : 4 ≤ n) (hm : m < 16) :
    hInfWindow r n (BitVec.ofNat n m) = hInfWindow r 4 (BitVec.ofNat 4 m) := by
  obtain ⟨k, rfl⟩ : ∃ k, n = 4 + k := ⟨n - 4, by omega⟩
  exact hInfFold_ofNat_lt (fun j => BitVec.ofNat r (j + 1)) m 4 (by omega) k

/-- Arbitrary-width UT7/UT2 carry-break theorem (zero manual 10-bit pinning):
    for EVERY rank `r ≥ 3` and EVERY width `n ≥ 4`, `7` and `0` collide under `hInfWindow r n`,
    yet `ADD` separates `7 + 1 = 8` (`col 3 = 4`) from `0 + 1 = 1` (`col 0 = 1`). -/
theorem hInfWindow_add_breaks_ut2_all_widths (r n : Nat) (hr : 3 ≤ r) (hn : 4 ≤ n) :
    hInfWindow r n (BitVec.ofNat n 7) = hInfWindow r n 0#n ∧
    hInfWindow r n (BitVec.ofNat n 7 + BitVec.ofNat n 1) ≠
      hInfWindow r n (0#n + BitVec.ofNat n 1) := by
  have hpow4 : 16 ≤ 2 ^ n := by
    calc 16 = 2 ^ 4 := by decide
      _ ≤ 2 ^ n := Nat.pow_le_pow_right (by omega) hn
  have hpow3 : 8 ≤ 2 ^ r := by
    calc 8 = 2 ^ 3 := by decide
      _ ≤ 2 ^ r := Nat.pow_le_pow_right (by omega) hr
  have h7 : hInfWindow r n (BitVec.ofNat n 7) = hInfWindow r 4 7#4 :=
    hInfWindow_ofNat_4 7 n hn (by omega)
  have h0 : hInfWindow r n 0#n = 0#r := hInfFold_zero _ n
  have h7_eval : hInfWindow r 4 7#4 = 0#r := by
    have heval : hInfWindow r 4 7#4 = (BitVec.ofNat r 1 ^^^ BitVec.ofNat r 2) ^^^ BitVec.ofNat r 3 := by
      simp [hInfWindow, hInfFold]
    rw [heval]
    apply BitVec.eq_of_toNat_eq
    simp only [BitVec.toNat_xor, BitVec.toNat_ofNat, Nat.zero_mod,
      Nat.mod_eq_of_lt (by omega : 1 < 2 ^ r),
      Nat.mod_eq_of_lt (by omega : 2 < 2 ^ r),
      Nat.mod_eq_of_lt (by omega : 3 < 2 ^ r)]
    decide
  have hadd7 : BitVec.ofNat n 7 + BitVec.ofNat n 1 = BitVec.ofNat n 8 := by
    apply BitVec.eq_of_toNat_eq
    simp [BitVec.toNat_add, BitVec.toNat_ofNat,
      Nat.mod_eq_of_lt (by omega : 7 < 2 ^ n),
      Nat.mod_eq_of_lt (by omega : 1 < 2 ^ n),
      Nat.mod_eq_of_lt (by omega : 8 < 2 ^ n)]
  have hadd0 : (0#n : BitVec n) + BitVec.ofNat n 1 = BitVec.ofNat n 1 := by
    apply BitVec.eq_of_toNat_eq
    simp [BitVec.toNat_ofNat, Nat.mod_eq_of_lt (by omega : 1 < 2 ^ n)]
  have h8 : hInfWindow r n (BitVec.ofNat n 8) = BitVec.ofNat r 4 := by
    rw [hInfWindow_ofNat_4 8 n hn (by omega)]
    simp [hInfWindow, hInfFold]
  have h1 : hInfWindow r n (BitVec.ofNat n 1) = BitVec.ofNat r 1 := by
    rw [hInfWindow_ofNat_4 1 n hn (by omega)]
    simp [hInfWindow, hInfFold]
  refine ⟨by rw [h7, h7_eval, h0], ?_⟩
  rw [hadd7, hadd0, h8, h1]
  intro heq
  have hnat := congrArg BitVec.toNat heq
  simp only [BitVec.toNat_ofNat,
    Nat.mod_eq_of_lt (by omega : 4 < 2 ^ r),
    Nat.mod_eq_of_lt (by omega : 1 < 2 ^ r)] at hnat
  omega

/-- UT7 exact UT2 counterexample on ADD: 1-line specialization of `hInfWindow_add_breaks_ut2_all_widths` at `(r = 4, n = 10)`. -/
theorem ut7_add_counterexample_ut2_fails :
    hInfWindow10 7#10 = hInfWindow10 0#10 ∧
    hInfWindow10 (7#10 + 1#10) ≠ hInfWindow10 (0#10 + 1#10) :=
  hInfWindow_add_breaks_ut2_all_widths 4 10 (by omega) (by omega)

/-- Indicator `0/1` integer conversion for binary window contacts. -/
def bitInt (b : Bool) : Int := if b then 1 else 0

/-- Count of `(x, y)` pairs matching `(a, b)` on an arbitrary finite binary contact window. -/
def countPair (a b : Bool) : List (Bool × Bool) → Int
  | [] => 0
  | (x, y) :: rest => (if x = a ∧ y = b then 1 else 0) + countPair a b rest

/-- Mass of first (`M(I)`) and second (`M(I + d)`) coordinates on an arbitrary finite binary window. -/
def massLeft : List (Bool × Bool) → Int
  | [] => 0
  | (x, _) :: rest => bitInt x + massLeft rest

def massRight : List (Bool × Bool) → Int
  | [] => 0
  | (_, y) :: rest => bitInt y + massRight rest

/-- Cartographic unequal-window symmetric flux law: `C11(I,d) - C00(I,d) = M(I) + M(I+d) - |I|`. -/
theorem cartographic_window_flux_symmetric :
    ∀ w : List (Bool × Bool),
      countPair true true w - countPair false false w =
        massLeft w + massRight w - (w.length : Int) := by
  intro w
  induction w with
  | nil => simp [countPair, massLeft, massRight]
  | cons hd tl ih =>
      cases hd with
      | mk x y =>
          cases x <;> cases y <;> simp [countPair, massLeft, massRight, bitInt] <;> omega

/-- Cartographic unequal-window oriented boundary-flux law: `C10(I,d) - C01(I,d) = M(I) - M(I+d)`. -/
theorem cartographic_window_flux_oriented :
    ∀ w : List (Bool × Bool),
      countPair true false w - countPair false true w =
        massLeft w - massRight w := by
  intro w
  induction w with
  | nil => simp [countPair, massLeft, massRight]
  | cons hd tl ih =>
      cases hd with
      | mk x y =>
          cases x <;> cases y <;> simp [countPair, massLeft, massRight, bitInt] <;> omega

/-- UT2 Homomorphism Corollary: any homomorphism `q (star x y) = op (q x) (q y)` universally preserves `ker(q)`. -/
theorem ut2_homomorphism_always_congruence {X Y : Type} (q : X → Y) (star : X → X → X) (op : Y → Y → Y)
    (hhom : ∀ x y, q (star x y) = op (q x) (q y)) :
    ∀ x x' y y', q x = q x' → q y = q y' → q (star x y) = q (star x' y') :=
  ut2_congruence_necessary q star op hhom

/-- UT8b dyadic spectral-gap semigroup multiplicativity: `b^(Delta * t1) * b^(Delta * t2) = b^(Delta * (t1 + t2))`. -/
theorem ut8b_dyadic_spectral_gap_multiplicative (base delta t1 t2 : Nat) :
    base ^ (delta * t1) * base ^ (delta * t2) = base ^ (delta * (t1 + t2)) := by
  rw [← Nat.pow_add, ← Nat.mul_add]

/-- C09 open m-way relative striping polarity-flip invariance: flipping all labels leaves every cross-XOR unchanged. -/
theorem c09_relative_striping_polarity_flip_invariant :
    ∀ a b : Bool, (!a) ^^ (!b) = a ^^ b := by
  decide

/-- Anti-Hall-of-Mirrors I (Downstream Consensus Blindness): no downstream map `f : Y -> Z` applied
    after a coarse lens `q : X -> Y` can ever split a blind pair `(x, x')` already merged by `q`. -/
theorem downstream_consensus_cannot_split_kernel {X Y Z : Type}
    (q : X → Y) (f : Y → Z) {x x' : X} (hblind : q x = q x') :
    f (q x) = f (q x') := by
  rw [hblind]

/-- Anti-Hall-of-Mirrors II (Transverse Source Break): an external source view `w : X -> W` that
    distinguishes a `q`-blind pair strictly separates `(q x, w x)` from `(q x', w x')`. -/
theorem transverse_view_breaks_mirror {X Y W : Type}
    (q : X → Y) (w : X → W) {x x' : X} (hsep : w x ≠ w x') :
    (q x, w x) ≠ (q x', w x') := by
  intro heq
  exact hsep (congrArg Prod.snd heq)

/-- Anti-Hall-of-Mirrors III (Reflexive Mirror Zero-Drift Characterization): one-step self-fed
    recursion `F (s (q x))` matches raw evolution `F x` under readout `q` iff their readouts agree;
    in particular, any `q`-congruent step with a section `q (s u) = u` has strictly zero mirror drift. -/
theorem mirror_roundtrip_zero_drift_if_congruent {X Y : Type}
    (q : X → Y) (s : Y → X) (F : X → X)
    (hsec : ∀ u, q (s u) = u)
    (hcong : ∀ a b, q a = q b → q (F a) = q (F b)) :
    ∀ x, q (F (s (q x))) = q (F x) := by
  intro x
  exact hcong (s (q x)) x (hsec (q x))

/-- Anti-Hall-of-Mirrors IV (Vacuous Check Impossibility): a constant/tautological check cannot
    separate any clean witness `x` from any corrupted twin `x_bad`. -/
theorem vacuous_check_cannot_separate {X : Type} (c : Bool) (x x_bad : X) :
    (fun _ : X => c) x = (fun _ : X => c) x_bad :=
  rfl

/-- Anti-Hall-of-Mirrors V (Ordinal/Address Trivial Refinement): any injective ordinal/address map
    `addr : X -> I` trivially refines EVERY view `v : X -> Y`, so ordinal row-IDs must be excluded
    from READER downstream-echo detection. -/
theorem ordinal_address_trivially_refines_all {X I Y : Type}
    (addr : X → I) (v : X → Y)
    (hinj : ∀ x x', addr x = addr x' → x = x') :
    ∀ x x', addr x = addr x' → v x = v x' := by
  intro x x' h
  rw [hinj x x' h]

/-- Bitspace Playdough I (Universal 16-Op Crossing Lens, arbitrary width `w`): bitwise `OR` is
    literally `p ^^^ g` (`code4 = 0b0011`) over the crossing basis `(p = a ^^^ b, g = a &&& b)`. -/
theorem bitspace_crossing_or_eq_xor_xor_and {w : Nat} (a b : BitVec w) :
    (a ^^^ b) ^^^ (a &&& b) = a ||| b := by
  ext i hi
  simp only [BitVec.getElem_xor, BitVec.getElem_and, BitVec.getElem_or]
  cases a[i] <;> cases b[i] <;> rfl

/-- A zero displacement makes the update below an identity whenever the
    correction fixes zero. Equality is tested at the retained bit width. -/
theorem bitspace_delta_stream_zero_iff_eq {w : Nat} (a b : BitVec w) :
    a ^^^ b = 0#w ↔ a = b := by
  constructor
  · intro h
    ext i hi
    have hi' : (a ^^^ b)[i] = (0#w)[i] := by rw [h]
    simp only [BitVec.getElem_xor, BitVec.getElem_zero] at hi'
    cases ha : a[i] <;> cases hb : b[i] <;> simp_all
  · intro h
    subst h
    exact BitVec.xor_self

/-- The residual on replay is precisely the retained correction. If that
    correction is idempotent, another application leaves the state fixed.
    The residual itself can still be nonzero. -/
theorem replay_residual {w : Nat} (f s : BitVec w)
    (c : BitVec w → BitVec w) (idem : ∀ d, c (c d) = c d) :
    let update := fun a => f ^^^ c (f ^^^ a)
    (f ^^^ update s) = c (f ^^^ s) ∧ update (update s) = update s := by
  dsimp
  have h : (f ^^^ (f ^^^ c (f ^^^ s))) = c (f ^^^ s) := by
    rw [← BitVec.xor_assoc, BitVec.xor_self, BitVec.zero_xor]
  exact ⟨h, by rw [h, idem]⟩

/-- The common carry and the exceptional positions reproduce each input.
    A common flip preserves every relative XOR and flips the carry. -/
theorem carry_return (r d t : Bool) :
    let carry := fun a b c : Bool => (a && b) || (a && c) || (b && c)
    let m := carry r d t
    (m ^^ ((r ^^ d) && (r ^^ t))) = r ∧
    (m ^^ ((d ^^ r) && (d ^^ t))) = d ∧
    (m ^^ ((t ^^ r) && (t ^^ d))) = t ∧
    carry (!r) (!d) (!t) = !m := by
  cases r <;> cases d <;> cases t <;> decide

/-- No ordering, preferred index or finite bound on the index type. The full
    table of relative parities admits exactly a common change of polarity.
    Whether the changed assignment belongs to the relation is a further test. -/
theorem relative_parity_iff {I : Type} (a b : I → Bool) :
    (∀ i j, (a i ^^ a j) = (b i ^^ b j)) ↔
    ∃ flip : Bool, ∀ i, b i = (a i ^^ flip) := by
  constructor
  · intro h
    by_cases ex : ∃ i, a i ≠ b i
    · obtain ⟨i, hi⟩ := ex
      refine ⟨true, fun j => ?_⟩
      have eq := h i j
      revert hi eq
      cases a i <;> cases b i <;> cases a j <;> cases b j <;> decide
    · exact ⟨false, fun i => by
        have hi : a i = b i := Classical.byContradiction fun hn => ex ⟨i, hn⟩
        rw [hi]
        cases b i <;> rfl⟩
  · rintro ⟨f, h⟩ i j
    rw [h i, h j]
    cases a i <;> cases a j <;> cases f <;> rfl

/-- A whole family of occurrences still fits a report after a common loss
    exactly when the same admitted incidents cover every failed observation.
    The surviving conditions may themselves depend on those incidents.
    Each observation may constrain the family jointly. No finiteness,
    enumeration, independence or single-incident assumption is required. -/
theorem shared_loss_iff {W I E : Type} (family : W → Prop)
    (fits : (E → Prop) → I → (W → Prop) → Prop) (allowed : (E → Prop) → Prop)
    (removes : E → I → Prop) :
    (∃ events, allowed events ∧ ∀ i,
      (¬ ∃ e, events e ∧ removes e i) → fits events i family) ↔
    (∃ events, allowed events ∧ ∀ i,
      ¬ fits events i family → ∃ e, events e ∧ removes e i) := by
  constructor
  · rintro ⟨events, ok, keep⟩
    exact ⟨events, ok, fun i bad =>
      Classical.byContradiction fun h => bad (keep i h)⟩
  · rintro ⟨events, ok, cover⟩
    exact ⟨events, ok, fun i live =>
      Classical.byContradiction fun h => live (cover i h)⟩

/-- A conditional boundary exists when the same retained evidence permits
    both a null and its negation. A refinement can remove, never create it. -/
theorem mixed_refinement {W : Type} (small large p : W → Prop)
    (sub : ∀ w, small w → large w)
    (mixed : (∃ w, small w ∧ p w) ∧ (∃ w, small w ∧ ¬ p w)) :
    (∃ w, large w ∧ p w) ∧ (∃ w, large w ∧ ¬ p w) := by
  obtain ⟨⟨a, ha, pa⟩, ⟨b, hb, pb⟩⟩ := mixed
  exact ⟨⟨a, sub a ha, pa⟩, ⟨b, sub b hb, pb⟩⟩

/-- Bitspace Playdough III (Cyclic End-Around Carry Complement Involution, arbitrary width `w`):
    ones'-complement negation `~~~a` is an exact involution and `a ^^^ ~~~a = allOnes w`. -/
theorem bitspace_eac_complement_involution {w : Nat} (a : BitVec w) :
    ~~~(~~~a) = a ∧ a ^^^ (~~~a) = BitVec.allOnes w := by
  constructor
  · ext i hi
    simp only [BitVec.getElem_not, Bool.not_not]
  · ext i hi
    simp only [BitVec.getElem_xor, BitVec.getElem_not, BitVec.getElem_allOnes]
    cases a[i] <;> rfl

/-- Bitspace Playdough IV (Carry-Free Alignment Law, arbitrary width `w`): whenever `base` and
    `offset` have disjoint bit support (`a &&& b = 0#w`), bitwise `OR` equals arithmetic addition. -/
theorem bitspace_alignment_absorbs_carry {w : Nat} (a b : BitVec w) (hdisj : a &&& b = 0#w) :
    a ||| b = a + b := by
  have hcarry : ∀ i : Nat, i ≤ w → BitVec.carry i a b false = false := by
    intro i hi
    induction i with
    | zero => exact BitVec.carry_zero
    | succ k ih =>
      have hk : k < w := Nat.lt_of_succ_le hi
      have hih : BitVec.carry k a b false = false := ih (Nat.le_of_lt hk)
      simp only [BitVec.carry_succ, hih, Bool.atLeastTwo_false_right]
      have h0 : (a &&& b)[k] = (0#w)[k] := by rw [hdisj]
      simp only [BitVec.getElem_and, BitVec.getElem_zero] at h0
      simp [BitVec.getLsbD_eq_getElem hk, h0]
  ext i hi
  rw [BitVec.getElem_add, hcarry i (Nat.le_of_lt hi)]
  have h0 : (a &&& b)[i] = (0#w)[i] := by rw [hdisj]
  simp only [BitVec.getElem_and, BitVec.getElem_or, BitVec.getElem_zero] at h0 ⊢
  cases ha : a[i] <;> cases hb : b[i] <;> simp_all

end PRCTOne
