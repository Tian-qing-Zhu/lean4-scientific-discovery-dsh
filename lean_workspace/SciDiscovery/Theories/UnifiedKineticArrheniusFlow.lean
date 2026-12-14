import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Tactic
import Mathlib.Topology.Algebra.Order.LiminfLimsup

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace SciDiscovery.Theories.UnifiedKineticArrheniusFlow

/-
  AUTO-COMPILED JOINT MULTI-REGIME UNIFICATION SPECIFICATION
  winning_formulation_id : U1_kinetic_arrhenius_flow
  atlas_snapshot_sha256  : 3efc5e10a8b94c7ad204f8af37facc7207a3981c1dbb815b7b92e23704752362
  mdl_unification_gain   : 8.0
-/


namespace LockedSpec

structure LockedMasterParameters where
  k_a : ℝ
  k_d0 : ℝ
  T_ads : ℝ
  N_max : ℝ
  h_k_a : (0 : ℝ) < k_a
  h_k_d0 : (0 : ℝ) < k_d0
  h_T_ads : (0 : ℝ) < T_ads
  h_N_max : (0 : ℝ) < N_max

/-- Exact SymPy-compiled master governing law locked across all regimes. -/
def LockedMasterPostulate (p : LockedMasterParameters) (P : ℝ) (T_inv : ℝ) (q : ℝ) (dq_dt : ℝ) : Prop :=
  (dq_dt = ((p.k_a * P * (p.N_max - q)) - (p.k_d0 * (Real.exp (((-p.T_ads) * T_inv))) * q)))

/-- Basis Cluster 1 (C3_monotone_relax — Dissipative First-Order Coverage Relaxation dq/dt(q)): Full transient rate law -/
structure RegimePhenomenon_1 (q : ℝ → ℝ) : Prop where
  strict_anti_domain : StrictAntiOn q (Set.Ici (0 : ℝ))

/-- Basis Cluster 2 (C1_static_equilib — Isothermal Monolayer Saturating Uptake): Isothermal steady state dq_dt=0 -/
structure RegimePhenomenon_2 (q : ℝ → ℝ) : Prop where
  zero_at_origin_1 : q (0 : ℝ) = (0 : ℝ) ∧ Filter.Tendsto q (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds (0 : ℝ))
  limit_pos_finite_2 : ∃ q_lim : ℝ, (0 : ℝ) < q_lim ∧ Filter.Tendsto q (Filter.atTop) (nhds q_lim)
  strict_mono_domain : StrictMonoOn q (Set.Ici (0 : ℝ))
  onset_scaling : ∃ K_onset : ℝ, (0 : ℝ) < K_onset ∧ Filter.Tendsto (fun x : ℝ => q x / x) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds K_onset)

/-- Basis Cluster 3 (C2_static_equilib — Ultra-Low-Pressure Linear Henry Onset): Low-P steady state onset -/
structure RegimePhenomenon_3 (q : ℝ → ℝ) : Prop where
  zero_at_origin_1 : q (0 : ℝ) = (0 : ℝ) ∧ Filter.Tendsto q (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds (0 : ℝ))
  onset_scaling : ∃ K_onset : ℝ, (0 : ℝ) < K_onset ∧ Filter.Tendsto (fun x : ℝ => q x / x) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds K_onset)

/-- Basis Cluster 4 (C4_static_equilib — Exothermic Cooling Uptake Enhancement q(P, T_inv)): Cooling steady state -/
structure RegimePhenomenon_4 (q : ℝ → ℝ) : Prop where
  limit_pos_finite_1 : ∃ q_lim : ℝ, (0 : ℝ) < q_lim ∧ Filter.Tendsto q (Filter.atTop) (nhds q_lim)
  strict_mono_domain : StrictMonoOn q (Set.Ioi (0 : ℝ))

/-- Joint Multi-Regime Unification Obligation:
    1. Surjective projection onto `LockedMasterParameters` (prevents parameter-space collapse),
    2. Simultaneous deduction of every compiled `RegimePhenomenon_k` slice from ONE shared `M`. -/
def ExpectedUnifiedExplanationType (M : Type) (SliceObs : M → ℕ → ℝ → ℝ) (Regime_1 : M → Prop) (Regime_2 : M → Prop) (Regime_3 : M → Prop) (Regime_4 : M → Prop) : Prop :=
  (∃ paramProj : M → LockedMasterParameters, Function.Surjective paramProj) ∧
  (∀ m : M,
    (Regime_1 m → RegimePhenomenon_1 (SliceObs m (0 : ℕ))) ∧
    (Regime_2 m → RegimePhenomenon_2 (SliceObs m (1 : ℕ))) ∧
    (Regime_3 m → RegimePhenomenon_3 (SliceObs m (2 : ℕ))) ∧
    (Regime_4 m → RegimePhenomenon_4 (SliceObs m (3 : ℕ))))

end LockedSpec

namespace CandidateSubmission

abbrev CandidateMechanism := LockedSpec.LockedMasterParameters

def canonicalWitness : CandidateMechanism :=
  ⟨(1 : ℝ), (1 : ℝ), (1 : ℝ), (1 : ℝ), by norm_num, by norm_num, by norm_num, by norm_num⟩

noncomputable def k_des (m : CandidateMechanism) (T_inv : ℝ) : ℝ :=
  m.k_d0 * Real.exp (-m.T_ads * T_inv)

lemma k_des_pos (m : CandidateMechanism) (T_inv : ℝ) : (0 : ℝ) < k_des m T_inv :=
  mul_pos m.h_k_d0 (Real.exp_pos _)

lemma denom_pos (m : CandidateMechanism) {P : ℝ} (hP : (0 : ℝ) ≤ P) (T_inv : ℝ) :
    (0 : ℝ) < m.k_a * P + k_des m T_inv := by
  have h1 : (0 : ℝ) ≤ m.k_a * P := mul_nonneg (le_of_lt m.h_k_a) hP
  linarith [k_des_pos m T_inv]

/-- Master observable slice dispatcher:
    - idx 0 (`C3_monotone_relax`): transient relaxation rate `dq_dt(q)` at reference `P=1, T_inv=1`
    - idx 1 (`C1_static_equilib`): isothermal steady-state uptake `q_eq(P)` at reference `T_inv=1`
    - idx 2 (`C2_static_equilib`): ultra-low-pressure steady-state curve `q_eq(P)` for `P -> 0+` onset
    - idx 3 (`C4_static_equilib`): cooling steady-state curve `q_eq(T_inv)` at reference `P=1` -/
noncomputable def MasterObservable (m : CandidateMechanism) (regimeIdx : ℕ) (x : ℝ) : ℝ :=
  match regimeIdx with
  | 0 => m.k_a * (1 : ℝ) * (m.N_max - x) - k_des m (1 : ℝ) * x
  | 3 => m.N_max * ((m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + k_des m x))
  | _ => if (0 : ℝ) ≤ x then m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ))) else (0 : ℝ)

/-- Every slice observable satisfies `LockedSpec.LockedMasterPostulate`! -/
theorem master_observable_satisfies_postulate (m : CandidateMechanism) (P : ℝ) (hP : (0 : ℝ) ≤ P) (T_inv : ℝ) :
    LockedSpec.LockedMasterPostulate m P T_inv
      (m.N_max * ((m.k_a * P) / (m.k_a * P + k_des m T_inv))) (0 : ℝ) := by
  unfold LockedSpec.LockedMasterPostulate k_des
  have hd_pos : (0 : ℝ) < m.k_a * P + m.k_d0 * Real.exp (-(m.T_ads * T_inv)) := by
    have h := denom_pos m hP T_inv
    unfold k_des at h
    have heq : -(m.T_ads * T_inv) = -m.T_ads * T_inv := by ring
    rw [heq]
    exact h
  have hd_ne : m.k_a * P + m.k_d0 * Real.exp (-(m.T_ads * T_inv)) ≠ (0 : ℝ) := ne_of_gt hd_pos
  have heq2 : -m.T_ads * T_inv = -(m.T_ads * T_inv) := by ring
  rw [heq2]
  have h_div : ((m.k_a * P) / (m.k_a * P + m.k_d0 * Real.exp (-(m.T_ads * T_inv)))) *
      (m.k_a * P + m.k_d0 * Real.exp (-(m.T_ads * T_inv))) = m.k_a * P :=
    div_mul_cancel₀ (m.k_a * P) hd_ne
  apply mul_right_cancel₀ hd_ne
  linear_combination (m.N_max * (m.k_a * P + m.k_d0 * Real.exp (-(m.T_ads * T_inv)))) * h_div

def Regime_1 (_m : CandidateMechanism) : Prop := True
def Regime_2 (_m : CandidateMechanism) : Prop := True
def Regime_3 (_m : CandidateMechanism) : Prop := True
def Regime_4 (_m : CandidateMechanism) : Prop := True

theorem mechanism_nonvacuous : Nonempty CandidateMechanism := ⟨canonicalWitness⟩
theorem regime_1_nonvacuous : Nonempty { m : CandidateMechanism // Regime_1 m } := ⟨⟨canonicalWitness, trivial⟩⟩
theorem regime_2_nonvacuous : Nonempty { m : CandidateMechanism // Regime_2 m } := ⟨⟨canonicalWitness, trivial⟩⟩
theorem regime_3_nonvacuous : Nonempty { m : CandidateMechanism // Regime_3 m } := ⟨⟨canonicalWitness, trivial⟩⟩
theorem regime_4_nonvacuous : Nonempty { m : CandidateMechanism // Regime_4 m } := ⟨⟨canonicalWitness, trivial⟩⟩

theorem mechanism_explains_phenomenon :
    LockedSpec.ExpectedUnifiedExplanationType
      CandidateMechanism MasterObservable Regime_1 Regime_2 Regime_3 Regime_4 := by
  refine ⟨⟨id, Function.surjective_id⟩, ?_⟩
  intro m
  have hkd1 : (0 : ℝ) < k_des m (1 : ℝ) := k_des_pos m (1 : ℝ)
  refine ⟨?_, ?_, ?_, ?_⟩
  · -- Regime 1 (`C3_monotone_relax`): `StrictAntiOn` relaxation rate in `q`
    intro _
    refine { strict_anti_domain := ?_ }
    intro q₁ _hq₁ q₂ _hq₂ hlt
    simp only [MasterObservable]
    nlinarith [m.h_k_a, hkd1]
  · -- Regime 2 (`C1_static_equilib`): Isothermal Monolayer Saturation + Onset
    intro _
    refine
      { zero_at_origin_1 := by
          refine ⟨by simp [MasterObservable], ?_⟩
          have h_eq : (fun x : ℝ => m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ)))) =ᶠ[nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))] (MasterObservable m 1) := by
            filter_upwards [self_mem_nhdsWithin] with x hx
            have hx_nn : (0 : ℝ) ≤ x := le_of_lt (Set.mem_Ioi.mp hx)
            simp [MasterObservable, hx_nn]
          refine Filter.Tendsto.congr' h_eq ?_
          have hd0 : m.k_a * (0 : ℝ) + k_des m (1 : ℝ) ≠ (0 : ℝ) := by linarith [hkd1]
          have h_cont : ContinuousAt (fun x : ℝ => m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ)))) (0 : ℝ) := by
            refine continuousAt_const.mul (ContinuousAt.div (continuousAt_const.mul continuousAt_id) ?_ hd0)
            exact (continuousAt_const.mul continuousAt_id).add continuousAt_const
          have ht : Filter.Tendsto (fun x : ℝ => m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ)))) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds (m.N_max * ((m.k_a * (0 : ℝ)) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ))))) :=
            h_cont.tendsto.mono_left nhdsWithin_le_nhds
          have h_zval : m.N_max * ((m.k_a * (0 : ℝ)) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ))) = (0 : ℝ) := by simp
          rw [h_zval] at ht
          exact ht
        limit_pos_finite_2 := by
          refine ⟨m.N_max, m.h_N_max, ?_⟩
          have h_eq : (fun x : ℝ => m.N_max * ((1 : ℝ) - k_des m (1 : ℝ) / (m.k_a * x + k_des m (1 : ℝ)))) =ᶠ[Filter.atTop] (MasterObservable m 1) := by
            filter_upwards [Filter.eventually_ge_atTop (0 : ℝ)] with x hx
            have hd_ne : m.k_a * x + k_des m (1 : ℝ) ≠ (0 : ℝ) := ne_of_gt (denom_pos m hx (1 : ℝ))
            simp only [MasterObservable, hx, ↓reduceIte]
            field_simp
            ring
          refine Filter.Tendsto.congr' h_eq ?_
          have h_top : Filter.Tendsto (fun x : ℝ => m.k_a * x + k_des m (1 : ℝ)) Filter.atTop Filter.atTop :=
            Filter.Tendsto.atTop_add (Filter.Tendsto.const_mul_atTop m.h_k_a Filter.tendsto_id) tendsto_const_nhds
          have h_z : Filter.Tendsto (fun x : ℝ => k_des m (1 : ℝ) / (m.k_a * x + k_des m (1 : ℝ))) Filter.atTop (nhds (0 : ℝ)) := by
            simpa [div_eq_mul_inv] using Filter.Tendsto.const_mul (k_des m (1 : ℝ)) (Filter.Tendsto.inv_tendsto_atTop h_top)
          have h_o : Filter.Tendsto (fun x : ℝ => (1 : ℝ) - k_des m (1 : ℝ) / (m.k_a * x + k_des m (1 : ℝ))) Filter.atTop (nhds (1 : ℝ)) := by
            simpa using Filter.Tendsto.sub tendsto_const_nhds h_z
          simpa using Filter.Tendsto.const_mul m.N_max h_o
        strict_mono_domain := by
          intro x₁ hx₁ x₂ hx₂ hlt
          have hp1 : (0 : ℝ) ≤ x₁ := Set.mem_Ici.mp hx₁
          have hp2 : (0 : ℝ) ≤ x₂ := Set.mem_Ici.mp hx₂
          have hd₁ : (0 : ℝ) < m.k_a * x₁ + k_des m (1 : ℝ) := denom_pos m hp1 (1 : ℝ)
          have hd₂ : (0 : ℝ) < m.k_a * x₂ + k_des m (1 : ℝ) := denom_pos m hp2 (1 : ℝ)
          simp only [MasterObservable, hp1, hp2, ↓reduceIte]
          refine mul_lt_mul_of_pos_left ?_ m.h_N_max
          rw [div_lt_div_iff₀ hd₁ hd₂]
          have h_prod : (0 : ℝ) < m.k_a * k_des m (1 : ℝ) := mul_pos m.h_k_a hkd1
          nlinarith
        onset_scaling := by
          refine ⟨(m.N_max * m.k_a) / k_des m (1 : ℝ), div_pos (mul_pos m.h_N_max m.h_k_a) hkd1, ?_⟩
          have h_eq : (fun x : ℝ => (m.N_max * m.k_a) / (m.k_a * x + k_des m (1 : ℝ))) =ᶠ[nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))] (fun x : ℝ => MasterObservable m 1 x / x) := by
            filter_upwards [self_mem_nhdsWithin] with x hx
            have hx_pos : (0 : ℝ) < x := Set.mem_Ioi.mp hx
            have hx_ne : x ≠ (0 : ℝ) := ne_of_gt hx_pos
            have hx_nn : (0 : ℝ) ≤ x := le_of_lt hx_pos
            have hd_ne : m.k_a * x + k_des m (1 : ℝ) ≠ (0 : ℝ) := ne_of_gt (denom_pos m hx_nn (1 : ℝ))
            simp only [MasterObservable, hx_nn, ↓reduceIte]
            field_simp
          refine Filter.Tendsto.congr' h_eq ?_
          have hd0 : m.k_a * (0 : ℝ) + k_des m (1 : ℝ) ≠ (0 : ℝ) := by linarith [hkd1]
          have h_cont : ContinuousAt (fun x : ℝ => (m.N_max * m.k_a) / (m.k_a * x + k_des m (1 : ℝ))) (0 : ℝ) := by
            refine ContinuousAt.div continuousAt_const ?_ hd0
            exact (continuousAt_const.mul continuousAt_id).add continuousAt_const
          have ht : Filter.Tendsto (fun x : ℝ => (m.N_max * m.k_a) / (m.k_a * x + k_des m (1 : ℝ))) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds ((m.N_max * m.k_a) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ)))) :=
            h_cont.tendsto.mono_left nhdsWithin_le_nhds
          have h_kval : (m.N_max * m.k_a) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ)) = (m.N_max * m.k_a) / k_des m (1 : ℝ) := by simp
          rw [h_kval] at ht
          exact ht }
  · -- Regime 3 (`C2_static_equilib`): Low-P Henry Linear Onset (`0+` limit & slope)
    intro _
    refine
      { zero_at_origin_1 := by
          refine ⟨by simp [MasterObservable], ?_⟩
          have h_eq : (fun x : ℝ => m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ)))) =ᶠ[nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))] (MasterObservable m 2) := by
            filter_upwards [self_mem_nhdsWithin] with x hx
            have hx_nn : (0 : ℝ) ≤ x := le_of_lt (Set.mem_Ioi.mp hx)
            simp [MasterObservable, hx_nn]
          refine Filter.Tendsto.congr' h_eq ?_
          have hd0 : m.k_a * (0 : ℝ) + k_des m (1 : ℝ) ≠ (0 : ℝ) := by linarith [hkd1]
          have h_cont : ContinuousAt (fun x : ℝ => m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ)))) (0 : ℝ) := by
            refine continuousAt_const.mul (ContinuousAt.div (continuousAt_const.mul continuousAt_id) ?_ hd0)
            exact (continuousAt_const.mul continuousAt_id).add continuousAt_const
          have ht : Filter.Tendsto (fun x : ℝ => m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ)))) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds (m.N_max * ((m.k_a * (0 : ℝ)) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ))))) :=
            h_cont.tendsto.mono_left nhdsWithin_le_nhds
          have h_zval : m.N_max * ((m.k_a * (0 : ℝ)) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ))) = (0 : ℝ) := by simp
          rw [h_zval] at ht
          exact ht
        onset_scaling := by
          refine ⟨(m.N_max * m.k_a) / k_des m (1 : ℝ), div_pos (mul_pos m.h_N_max m.h_k_a) hkd1, ?_⟩
          have h_eq : (fun x : ℝ => (m.N_max * m.k_a) / (m.k_a * x + k_des m (1 : ℝ))) =ᶠ[nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))] (fun x : ℝ => MasterObservable m 2 x / x) := by
            filter_upwards [self_mem_nhdsWithin] with x hx
            have hx_pos : (0 : ℝ) < x := Set.mem_Ioi.mp hx
            have hx_ne : x ≠ (0 : ℝ) := ne_of_gt hx_pos
            have hx_nn : (0 : ℝ) ≤ x := le_of_lt hx_pos
            have hd_ne : m.k_a * x + k_des m (1 : ℝ) ≠ (0 : ℝ) := ne_of_gt (denom_pos m hx_nn (1 : ℝ))
            simp only [MasterObservable, hx_nn, ↓reduceIte]
            field_simp
          refine Filter.Tendsto.congr' h_eq ?_
          have hd0 : m.k_a * (0 : ℝ) + k_des m (1 : ℝ) ≠ (0 : ℝ) := by linarith [hkd1]
          have h_cont : ContinuousAt (fun x : ℝ => (m.N_max * m.k_a) / (m.k_a * x + k_des m (1 : ℝ))) (0 : ℝ) := by
            refine ContinuousAt.div continuousAt_const ?_ hd0
            exact (continuousAt_const.mul continuousAt_id).add continuousAt_const
          have ht : Filter.Tendsto (fun x : ℝ => (m.N_max * m.k_a) / (m.k_a * x + k_des m (1 : ℝ))) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds ((m.N_max * m.k_a) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ)))) :=
            h_cont.tendsto.mono_left nhdsWithin_le_nhds
          have h_kval : (m.N_max * m.k_a) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ)) = (m.N_max * m.k_a) / k_des m (1 : ℝ) := by simp
          rw [h_kval] at ht
          exact ht }
  · -- Regime 4 (`C4_static_equilib`): Exothermic Cooling Uptake Enhancement (`T_inv -> +oo` & `StrictMonoOn`)
    intro _
    have hP1 : (0 : ℝ) ≤ (1 : ℝ) := by norm_num
    refine
      { limit_pos_finite_1 := by
          refine ⟨m.N_max, m.h_N_max, ?_⟩
          have h_exp_z : Filter.Tendsto (fun β : ℝ => Real.exp (-m.T_ads * β)) Filter.atTop (nhds (0 : ℝ)) := by
            have h_neg : Filter.Tendsto (fun β : ℝ => -m.T_ads * β) Filter.atTop Filter.atBot := by
              have h_pos : Filter.Tendsto (fun β : ℝ => m.T_ads * β) Filter.atTop Filter.atTop :=
                Filter.Tendsto.const_mul_atTop m.h_T_ads Filter.tendsto_id
              have h_neg_map : Filter.Tendsto (fun y : ℝ => -y) Filter.atTop Filter.atBot := Filter.tendsto_neg_atTop_atBot
              have h_comp : ((fun y : ℝ => -y) ∘ (fun β : ℝ => m.T_ads * β)) = (fun β : ℝ => -m.T_ads * β) := by
                funext β
                simp [Function.comp]
              rw [← h_comp]
              exact h_neg_map.comp h_pos
            exact Real.tendsto_exp_atBot.comp h_neg
          have h_kd_z : Filter.Tendsto (fun β : ℝ => k_des m β) Filter.atTop (nhds (0 : ℝ)) := by
            simpa [k_des] using Filter.Tendsto.const_mul m.k_d0 h_exp_z
          have h_den : Filter.Tendsto (fun β : ℝ => m.k_a * (1 : ℝ) + k_des m β) Filter.atTop (nhds (m.k_a * (1 : ℝ) + (0 : ℝ))) :=
            tendsto_const_nhds.add h_kd_z
          have h_ka_ne : m.k_a * (1 : ℝ) + (0 : ℝ) ≠ (0 : ℝ) := by linarith [m.h_k_a]
          have h_frac : Filter.Tendsto (fun β : ℝ => (m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + k_des m β)) Filter.atTop (nhds ((m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + (0 : ℝ)))) :=
            Filter.Tendsto.div tendsto_const_nhds h_den h_ka_ne
          have h_mul : Filter.Tendsto (fun β : ℝ => m.N_max * ((m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + k_des m β))) Filter.atTop (nhds (m.N_max * ((m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + (0 : ℝ))))) :=
            Filter.Tendsto.const_mul m.N_max h_frac
          have h_target : m.N_max * ((m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + (0 : ℝ))) = m.N_max := by
            simp [ne_of_gt m.h_k_a]
          rw [h_target] at h_mul
          change Filter.Tendsto (fun β : ℝ => m.N_max * ((m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + k_des m β))) Filter.atTop (nhds m.N_max)
          exact h_mul
        strict_mono_domain := by
          intro β₁ _hβ₁ β₂ _hβ₂ hlt
          have hd₁ : (0 : ℝ) < m.k_a * (1 : ℝ) + k_des m β₁ := denom_pos m hP1 β₁
          have hd₂ : (0 : ℝ) < m.k_a * (1 : ℝ) + k_des m β₂ := denom_pos m hP1 β₂
          have hexp : Real.exp (-m.T_ads * β₂) < Real.exp (-m.T_ads * β₁) :=
            Real.exp_lt_exp.mpr (by nlinarith [m.h_T_ads])
          have hkd_lt : k_des m β₂ < k_des m β₁ := mul_lt_mul_of_pos_left hexp m.h_k_d0
          simp only [MasterObservable]
          refine mul_lt_mul_of_pos_left ?_ m.h_N_max
          rw [div_lt_div_iff₀ hd₁ hd₂]
          nlinarith [m.h_k_a] }

end CandidateSubmission

end SciDiscovery.Theories.UnifiedKineticArrheniusFlow
