import PRCTOne
import Lean

-- The named reports include the original 74. Check the actual dependencies
-- of every theorem in this namespace, including additions outside that list.
-- Lean compiles a `private theorem` under a name beginning with `_private`, so
-- the test of the compiled name passes over it. Those, and any theorem a
-- `PRCTOne` module declares outside the namespace, are checked in the second
-- branch and counted apart, which leaves the first count as it was.
open Lean in
run_cmd do
  let env ← getEnv
  let mut count : Nat := 0
  let mut hidden : Nat := 0
  let mut named : Array String := #[]
  for (name, info) in env.constants do
    if (`PRCTOne).isPrefixOf name && info.isTheorem then
      count := count + 1
      for ax in ← collectAxioms name do
        unless [`propext, `Quot.sound, `Classical.choice].contains ax do
          throwError "unapproved dependency {ax} in {name}"
      if name.getPrefix == `PRCTOne then
        named := named.push name.toString
    else if info.isTheorem then
      let written := (privateToUserName? name).getD name
      let declaredHere := match env.getModuleIdxFor? name with
        | some idx => (`PRCTOne).isPrefixOf env.header.moduleNames[idx.toNat]!
        | none => false
      if (`PRCTOne).isPrefixOf written || declaredHere then
        for ax in ← collectAxioms name do
          unless [`propext, `Quot.sound, `Classical.choice].contains ax do
            throwError "unapproved dependency {ax} in {written}"
        hidden := hidden + 1
  if count < 89 then throwError "only {count} theorem declarations"
  logInfo m!"Checked dependencies of {count} PRCTOne theorems"
  logInfo m!"Also checked {hidden} private or module-declared theorems"
  logInfo m!"Audited top-level theorems: {String.intercalate " " named.toList}"

#check PRCTOne.transport_negation_iff
#check PRCTOne.all_source_exclusions_iff
#check PRCTOne.relative_parity_iff
#check PRCTOne.mixed_refinement
#check PRCTOne.shared_loss_iff
#check PRCTOne.replay_residual
#check PRCTOne.carry_return
#check PRCTOne.joint_exclusion
#check PRCTOne.transfer_collision
#check PRCTOne.transfer_obstruction
#check PRCTOne.two_scene_eversion_armature
#check PRCTOne.hInfFold_xor_linear
#check PRCTOne.hInfFold_or_and_duality
#check PRCTOne.hInfFold_complement_shift
#check PRCTOne.hInfWindow_complement_blind_of_zero
#check PRCTOne.hInfWindow_add_breaks_ut2_all_widths
#check PRCTOne.shared_reference
#check PRCTOne.junction_contrast

#print axioms PRCTOne.packet_additive_recompose
#print axioms PRCTOne.packet_xor_recompose
#print axioms PRCTOne.lens844_section_shift_recompose
#print axioms PRCTOne.packet_chain_two_step
#print axioms PRCTOne.modNot_involutive
#print axioms PRCTOne.modNot_16_eq_xor
#print axioms PRCTOne.modNot_24_neq_xor31
#print axioms PRCTOne.collatz_commutator_identity
#print axioms PRCTOne.collatz_q1_unique_commuting
#print axioms PRCTOne.collatz_q3_obstruction_witness
#print axioms PRCTOne.wind13_roundtrip_exact
#print axioms PRCTOne.wind13_span32_overflow_aliases
#print axioms PRCTOne.gf16_cube_table_exact
#print axioms PRCTOne.gf16_triple_cube_non_aliasing
#print axioms PRCTOne.rm844_all_ones_dark_kernel
#print axioms PRCTOne.hamming7_dark_flip_xor1
#print axioms PRCTOne.hamming7_all_ones_blind
#print axioms PRCTOne.mersenne_fold_step_mod
#print axioms PRCTOne.interval_add_sound
#print axioms PRCTOne.interval_strict_separation_sound
#print axioms PRCTOne.adjDiffs_telescopes
#print axioms PRCTOne.barycentric_eviction_exact_conservation
#print axioms PRCTOne.rotateLeft_xor_distrib
#print axioms PRCTOne.partnerLsb_top14_disjoint
#print axioms PRCTOne.secded_single_flip_recover
#print axioms PRCTOne.triangle_potential_gauge_invariance
#print axioms PRCTOne.linear_mod_obstruction
#print axioms PRCTOne.torsion_2x4y_1_split
#print axioms PRCTOne.closure_k_step_conservation
#print axioms PRCTOne.defect_product_two_step
#print axioms PRCTOne.polarized_pair_consistent_iff_eq
#print axioms PRCTOne.hamming7_pos_and_hallucinates_witness
#print axioms PRCTOne.epoch844_two_byte_random_access
#print axioms PRCTOne.puncture844_syn7_law
#print axioms PRCTOne.base_shear_pointwise_cancel
#print axioms PRCTOne.wind13_tiered_split_exact
#print axioms PRCTOne.secded16_single_bit_heal_exact
#print axioms PRCTOne.secded16_double_bit_rejected
#print axioms PRCTOne.unimodular_det_recover_identity
#print axioms PRCTOne.simpson_impossible_under_equal_mix
#print axioms PRCTOne.charig_kidney_stones_simpson_reversal
#print axioms PRCTOne.interval_ambiguous_witness_exists
#print axioms PRCTOne.cographic_fault_zero_smear_cycle
#print axioms PRCTOne.cographic_clean_edge_zero_smear
#print axioms PRCTOne.theorem_T_positivity_transfer
#print axioms PRCTOne.theorem_T_witness_transfer
#print axioms PRCTOne.v4_completeness
#print axioms PRCTOne.v4_quadratic_syzygy
#print axioms PRCTOne.gram_3cycle_factorization
#print axioms PRCTOne.miss_single_word_xor_recover
#print axioms PRCTOne.inv_down_odd_exact
#print axioms PRCTOne.ut1_tree_root_telescoping
#print axioms PRCTOne.ut2_congruence_necessary
#print axioms PRCTOne.ut2_congruence_sufficient
#print axioms PRCTOne.ut3_reassociation_displacement
#print axioms PRCTOne.ut4_dynamic_self_feedback_telescoping
#print axioms PRCTOne.ut6_window7_complement_blind
#print axioms PRCTOne.ut6_window7_xor_linear
#print axioms PRCTOne.ut7_or_and_duality_window7
#print axioms PRCTOne.ut7_add_counterexample_ut2_fails
#print axioms PRCTOne.cartographic_window_flux_symmetric
#print axioms PRCTOne.cartographic_window_flux_oriented
#print axioms PRCTOne.ut2_homomorphism_always_congruence
#print axioms PRCTOne.ut8b_dyadic_spectral_gap_multiplicative
#print axioms PRCTOne.c09_relative_striping_polarity_flip_invariant
#print axioms PRCTOne.downstream_consensus_cannot_split_kernel
#print axioms PRCTOne.transverse_view_breaks_mirror
#print axioms PRCTOne.mirror_roundtrip_zero_drift_if_congruent
#print axioms PRCTOne.vacuous_check_cannot_separate
#print axioms PRCTOne.ordinal_address_trivially_refines_all
#print axioms PRCTOne.bitspace_crossing_or_eq_xor_xor_and
#print axioms PRCTOne.bitspace_delta_stream_zero_iff_eq
#print axioms PRCTOne.bitspace_eac_complement_involution
#print axioms PRCTOne.bitspace_alignment_absorbs_carry
#print axioms PRCTOne.release_observability
#print axioms PRCTOne.silent_return
#print axioms PRCTOne.junction_power

def main : IO Unit :=
  IO.println "Lean 4 PRCTOne kernel: 74 core theorems plus exclusion transport, release and junction laws. Build checks require zero sorry and standard axioms only."
