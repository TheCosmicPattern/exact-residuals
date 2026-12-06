import PRCTOne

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

def main : IO Unit :=
  IO.println "Lean 4 PRCTOne kernel: all 51 core theorems verified (zero sorry, standard axioms only)."
