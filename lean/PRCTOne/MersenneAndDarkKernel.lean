/-
  PRCTOne/MersenneAndDarkKernel.lean
  Formally proves:
    1. `[8,4,4]` extended Hamming dark-kernel invariance under `^ 0xFF` (`all-ones invisible to H`).
    2. `[7,4,3]` WHO-coset dark flip `^ 0x01` flipping syndrome bit 0 cleanly vs `^ 0x7F` invisible kernel.
    3. `MersenneTess` zero-mul shift-and-add reduction preserving congruence mod `(2^r - 1)`.
    4. Associative rotation-XOR concatenation (`MersenneTessLocalizer.combine`) across bit chunks.
-/
namespace PRCTOne

def parityBit8 (x : BitVec 8) : Bool :=
  Bool.xor (Bool.xor (Bool.xor x[0] x[1]) (Bool.xor x[2] x[3]))
           (Bool.xor (Bool.xor x[4] x[5]) (Bool.xor x[6] x[7]))

/-- Standard self-dual `[8,4,4]` RM(1,3) syndrome over `{0x0F, 0x33, 0x55, 0xFF}`. -/
def syndrome8 (b : BitVec 8) : BitVec 4 :=
  let b0 := if parityBit8 (b &&& 0x0F#8) then 1#4 else 0#4
  let b1 := if parityBit8 (b &&& 0x33#8) then 2#4 else 0#4
  let b2 := if parityBit8 (b &&& 0x55#8) then 4#4 else 0#4
  let b3 := if parityBit8 (b &&& 0xFF#8) then 8#4 else 0#4
  b0 ||| b1 ||| b2 ||| b3

/-- All-ones (`0xFF`) is invisible to the `[8,4,4]` syndrome map across all 256 bytes! -/
theorem rm844_all_ones_dark_kernel :
    ∀ b : BitVec 8, syndrome8 (b ^^^ 0xFF#8) = syndrome8 b := by
  decide

/-- Standard `[7,4,3]` Hamming syndrome mapping bit `b in 0..6` to weight `b + 1`. -/
def syndrome7 (v : BitVec 7) : BitVec 3 :=
  (if v[0] then 1#3 else 0#3) ^^^
  (if v[1] then 2#3 else 0#3) ^^^
  (if v[2] then 3#3 else 0#3) ^^^
  (if v[3] then 4#3 else 0#3) ^^^
  (if v[4] then 5#3 else 0#3) ^^^
  (if v[5] then 6#3 else 0#3) ^^^
  (if v[6] then 7#3 else 0#3)

/-- Exact `[7,4,3]` dark flip `^ 0x01` flips bit 0 of the syndrome everywhere (`WHO` coset bridge). -/
theorem hamming7_dark_flip_xor1 :
    ∀ v : BitVec 7, syndrome7 (v ^^^ 0x01#7) = syndrome7 v ^^^ 0x01#3 := by
  decide

/-- Naive complement `0x7F` lies in `ker(H_7)` (`syndrome7 0x7F = 0`), unlike dark flip `^ 0x01`. -/
theorem hamming7_all_ones_blind :
    syndrome7 0x7F#7 = 0#3 := by
  decide

/-- Zero-mul Mersenne shift-and-add reduction `(k % (w + 1)) + (k / (w + 1))` preserves `k % w`! -/
theorem mersenne_fold_step_mod (w k : Nat) (_hw : 0 < w) :
    (k % (w + 1) + k / (w + 1)) % w = k % w := by
  have hk : k / (w + 1) * (w + 1) + k % (w + 1) = k := Nat.div_add_mod' k (w + 1)
  have hmul : k / (w + 1) * (w + 1) = k / (w + 1) * w + k / (w + 1) := Nat.mul_succ _ _
  have hsplit : k = (k % (w + 1) + k / (w + 1)) + (k / (w + 1)) * w := by omega
  calc (k % (w + 1) + k / (w + 1)) % w
      = ((k % (w + 1) + k / (w + 1)) + (k / (w + 1)) * w) % w := (Nat.add_mul_mod_self_right _ _ _).symm
    _ = k % w := by rw [← hsplit]

/-- Linear homomorphism of bit rotation across XOR (`MersenneTessLocalizer.combine`). -/
theorem rotateLeft_xor_distrib {w : Nat} (a b : BitVec w) (s : Nat) :
    BitVec.rotateLeft (a ^^^ b) s = BitVec.rotateLeft a s ^^^ BitVec.rotateLeft b s := by
  ext i hi
  simp only [BitVec.getElem_rotateLeft, BitVec.getElem_xor]
  split <;> rfl

/-- Arbitrary-width zero-syndrome reset recurrence for `EpochInverse` streams (Theorem II.7). -/
def epochNextStateGen {w : Nat} (isZeroSyn : BitVec w → Bool) (y_prev : BitVec w) : BitVec w :=
  if isZeroSyn y_prev then 0#w else y_prev

/-- Arbitrary-width `O(1)` two-word random-access recovery: for ANY word width `w` and ANY
    zero-syndrome predicate `isZeroSyn`, word `b_t` depends strictly on `(y_{t-1}, y_t)` alone. -/
theorem epoch_two_word_random_access {w : Nat} (isZeroSyn : BitVec w → Bool) (y_prev b_t : BitVec w) :
    let y_t := epochNextStateGen isZeroSyn y_prev ^^^ b_t
    y_t ^^^ epochNextStateGen isZeroSyn y_prev = b_t := by
  dsimp
  ext i hi
  simp only [BitVec.getElem_xor]
  cases (epochNextStateGen isZeroSyn y_prev)[i] <;> cases b_t[i] <;> rfl

/-- Zero-syndrome reset recurrence for `EpochInverse` `[8,4,4]` streams (width-8 specialization). -/
def epochNextState (y_prev : BitVec 8) : BitVec 8 :=
  epochNextStateGen (fun y => syndrome8 y == 0#4) y_prev

/-- Exact `O(1)` two-byte random-access recovery (`[8,4,4]` specialization of `epoch_two_word_random_access`). -/
theorem epoch844_two_byte_random_access (y_prev b_t : BitVec 8) :
    let y_t := epochNextState y_prev ^^^ b_t
    y_t ^^^ epochNextState y_prev = b_t :=
  epoch_two_word_random_access (fun y => syndrome8 y == 0#4) y_prev b_t

/-- Puncturing extended `[8,4,4]` byte `w` at pin seat `q in 0..7` via XOR address `j = q ^^^ (k + 1)`. -/
def punc8 (w : BitVec 8) (q : BitVec 3) : BitVec 7 :=
  let b (k : Nat) : Bool := w[q.toNat ^^^ (k + 1)]!
  (if b 0 then 0x01#7 else 0#7) |||
  (if b 1 then 0x02#7 else 0#7) |||
  (if b 2 then 0x04#7 else 0#7) |||
  (if b 3 then 0x08#7 else 0#7) |||
  (if b 4 then 0x10#7 else 0#7) |||
  (if b 5 then 0x20#7 else 0#7) |||
  (if b 6 then 0x40#7 else 0#7)

/-- 3-bit XOR moment `m(w) = XOR_{j : w_j = 1} j` across all 8 bit seats. -/
def moment8 (w : BitVec 8) : BitVec 3 :=
  (if w[1] then 1#3 else 0#3) ^^^
  (if w[2] then 2#3 else 0#3) ^^^
  (if w[3] then 3#3 else 0#3) ^^^
  (if w[4] then 4#3 else 0#3) ^^^
  (if w[5] then 5#3 else 0#3) ^^^
  (if w[6] then 6#3 else 0#3) ^^^
  (if w[7] then 7#3 else 0#3)

/-- Exhaustive all-8 `[8,4,4]` puncture law (`2,048` pairs): `syn7(punc(w, q)) = m(w) ^^^ (q * p(w))` (Theorem II.4). -/
theorem puncture844_syn7_law :
    ∀ (w : BitVec 8) (q : BitVec 3),
      syndrome7 (punc8 w q) = moment8 w ^^^ (if parityBit8 w then q else 0#3) := by
  decide

end PRCTOne
