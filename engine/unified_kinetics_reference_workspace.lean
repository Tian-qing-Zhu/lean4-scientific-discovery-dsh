/-
  Reference Joint Multi-Regime Unification Workspace in Lean 4 (v2.2)
  Demonstrates ONE shared `MasterMechanism` (`dq/dt = k_a P (N_max - q) - k_d0 exp(-T_ads T_inv) q`)
  simultaneously discharging all 4 unified Phenomenon Atlas basis clusters with constructive
  per-regime `Nonempty` witnesses (`Regime_1` .. `Regime_4`):
    1. `Regime_1` — Dissipative First-Order Relaxation Stability (`StrictAnti` in `q`)
    2. `Regime_2` — Isothermal Monolayer Saturation (`q(0) = 0`, `StrictMonoOn`, `Tendsto` ceiling `N_max`)
    3. `Regime_3` — Ultra-Low-Pressure Henry Linear Onset (`q(P) / P → N_max * k_a / k_d(T_inv) > 0`)
    4. `Regime_4` — Exothermic Cooling Uptake Enhancement (`StrictMono` in inverse temperature `T_inv`)
-/

import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Topology.Algebra.Order.LiminfLimsup

set_option autoImplicit false
set_option relaxedAutoImplicit false

/- ============================================================================
   FILE 1: LockedSpec.lean (IMMUTABLE — SHA-256 bound to `atlas_snapshot_sha256`)
   ============================================================================ -/
namespace LockedSpec

/-- Basis Cluster 1: Dissipative relaxation rate `R(q)` contracts coverage perturbations
    monotonically (`StrictAnti`) and vanishes uniquely at equilibrium `q_eq`. -/
def DynamicalRelaxationPhenomenon (Rate : ℝ → ℝ) (q_eq : ℝ) : Prop :=
  StrictAnti Rate ∧ Rate q_eq = 0

/-- Basis Cluster 2: Isothermal equilibrium curve `q(P)` starts at zero, increases strictly,
    and saturates to a finite ceiling `q_max > 0`. -/
structure IsothermalSaturationPhenomenon (q : ℝ → ℝ) : Prop where
  zero_at_origin : q 0 = 0
  strict_mono_nonneg : StrictMonoOn q (Set.Ici 0)
  bounded_saturation : ∃ q_max > 0, (∀ P ≥ 0, q P < q_max) ∧
    Filter.Tendsto q Filter.atTop (nhds q_max)

/-- Basis Cluster 3: Ultra-low-pressure linear Henry onset (`q(P) / P → K_H > 0` as `P → 0+`). -/
def HenryLinearOnsetPhenomenon (q : ℝ → ℝ) : Prop :=
  ∃ K_H > 0, Filter.Tendsto (fun P : ℝ => q P / P) (nhdsWithin 0 (Set.Ioi 0)) (nhds K_H)

/-- Basis Cluster 4: Exothermic cooling uptake enhancement (`q(P, T_inv)` strictly increases with `T_inv = 1/T`). -/
def ExothermicCoolingPhenomenon (q_thermal : ℝ → ℝ) : Prop :=
  StrictMono q_thermal

/-- Joint Multi-Regime Unification Obligation:
    ONE single `MasterMechanism` `M` must simultaneously entail all four phenomena across its regimes. -/
def ExpectedUnifiedExplanationType
    (M : Type)
    (Rate : M → ℝ → ℝ → ℝ → ℝ)
    (Equil : M → ℝ → ℝ → ℝ)
    (Regime_1 Regime_2 Regime_3 Regime_4 : M → Prop) : Prop :=
  ∀ m : M,
    (Regime_1 m → ∀ P ≥ 0, ∀ T_inv > 0,
      DynamicalRelaxationPhenomenon (Rate m P T_inv) (Equil m P T_inv)) ∧
    (Regime_2 m → ∀ T_inv > 0,
      IsothermalSaturationPhenomenon (fun P => Equil m P T_inv)) ∧
    (Regime_3 m → ∀ T_inv > 0,
      HenryLinearOnsetPhenomenon (fun P => Equil m P T_inv)) ∧
    (Regime_4 m → ∀ P > 0,
      ExothermicCoolingPhenomenon (fun T_inv => Equil m P T_inv))

end LockedSpec


/- ============================================================================
   FILE 2: CandidateMechanism.lean (UNIFIED MASTER FORMULATION — zero `sorry`/`axiom`)
   ============================================================================ -/
namespace CandidateSubmission

/-- Single 4-parameter Non-Isothermal Site-Conservation Kinetic Flow (`U1_kinetic_arrhenius_flow`). -/
structure CandidateMechanism where
  k_a   : ℝ
  k_d0  : ℝ
  T_ads : ℝ
  N_max : ℝ
  hk_a  : 0 < k_a
  hk_d0 : 0 < k_d0
  hT    : 0 < T_ads
  hN    : 0 < N_max

/-- Arrhenius thermal desorption rate `k_d(T_inv) = k_d0 * exp(-T_ads * T_inv) > 0`. -/
noncomputable def k_des (m : CandidateMechanism) (T_inv : ℝ) : ℝ :=
  m.k_d0 * Real.exp (-m.T_ads * T_inv)

lemma k_des_pos (m : CandidateMechanism) (T_inv : ℝ) : 0 < k_des m T_inv :=
  mul_pos m.hk_d0 (Real.exp_pos _)

/-- Master dynamical rate law `dq/dt = k_a * P * (N_max - q) - k_des(T_inv) * q`. -/
noncomputable def MasterRate (m : CandidateMechanism) (P T_inv q : ℝ) : ℝ :=
  m.k_a * P * (m.N_max - q) - k_des m T_inv * q

/-- Stationary manifold (`dq/dt = 0`) equilibrium uptake `q_eq(P, T_inv)`. -/
noncomputable def MasterEquil (m : CandidateMechanism) (P T_inv : ℝ) : ℝ :=
  if 0 ≤ P then m.N_max * ((m.k_a * P) / (m.k_a * P + k_des m T_inv)) else 0

/-- Regime predicates (all active simultaneously on the full physical parameter cone!). -/
def Regime_1 (_m : CandidateMechanism) : Prop := True
def Regime_2 (_m : CandidateMechanism) : Prop := True
def Regime_3 (_m : CandidateMechanism) : Prop := True
def Regime_4 (_m : CandidateMechanism) : Prop := True

def canonicalWitness : CandidateMechanism :=
  ⟨1, 1, 1, 1, one_pos, one_pos, one_pos, one_pos⟩

/-- Mandatory Carrier & Per-Regime Pure-Mathlib Non-Vacuity Witnesses (`#print axioms` audited). -/
theorem mechanism_nonvacuous : Nonempty CandidateMechanism := ⟨canonicalWitness⟩
theorem regime_1_nonvacuous : Nonempty { m : CandidateMechanism // Regime_1 m } := ⟨⟨canonicalWitness, trivial⟩⟩
theorem regime_2_nonvacuous : Nonempty { m : CandidateMechanism // Regime_2 m } := ⟨⟨canonicalWitness, trivial⟩⟩
theorem regime_3_nonvacuous : Nonempty { m : CandidateMechanism // Regime_3 m } := ⟨⟨canonicalWitness, trivial⟩⟩
theorem regime_4_nonvacuous : Nonempty { m : CandidateMechanism // Regime_4 m } := ⟨⟨canonicalWitness, trivial⟩⟩

lemma denom_pos (m : CandidateMechanism) {P : ℝ} (hP : 0 ≤ P) (T_inv : ℝ) :
    0 < m.k_a * P + k_des m T_inv := by
  have h1 : 0 ≤ m.k_a * P := mul_nonneg (le_of_lt m.hk_a) hP
  linarith [k_des_pos m T_inv]

/-- Joint Multi-Regime Unification Theorem proving all 4 Phenomenon Atlas clusters from `MasterRate`. -/
theorem mechanism_explains_phenomenon :
    LockedSpec.ExpectedUnifiedExplanationType
      CandidateMechanism MasterRate MasterEquil Regime_1 Regime_2 Regime_3 Regime_4 := by
  intro m
  refine ⟨?_, ?_, ?_, ?_⟩
  · -- Cluster 1: Dissipative First-Order Relaxation (`StrictAnti` + vanishes at `MasterEquil`)
    intro _ P hP T_inv _hT
    have hd : 0 < m.k_a * P + k_des m T_inv := denom_pos m hP T_inv
    have hd_ne : m.k_a * P + k_des m T_inv ≠ 0 := ne_of_gt hd
    refine ⟨?_, ?_⟩
    · intro q₁ q₂ hlt
      unfold MasterRate
      nlinarith
    · unfold MasterRate MasterEquil
      simp only [hP, ↓reduceIte]
      field_simp [hd_ne]
      ring
  · -- Cluster 2: Isothermal Monolayer Saturation (`q(0)=0`, `StrictMonoOn`, `Filter.Tendsto` to `N_max`)
    intro _ T_inv _hT
    have hkd : 0 < k_des m T_inv := k_des_pos m T_inv
    refine
      { zero_at_origin := by simp [MasterEquil]
        strict_mono_nonneg := by
          intro P₁ hP₁ P₂ hP₂ hlt
          have hp1 : 0 ≤ P₁ := Set.mem_Ici.mp hP₁
          have hp2 : 0 ≤ P₂ := Set.mem_Ici.mp hP₂
          have hd₁ : 0 < m.k_a * P₁ + k_des m T_inv := denom_pos m hP₁ T_inv
          have hd₂ : 0 < m.k_a * P₂ + k_des m T_inv := denom_pos m hP₂ T_inv
          simp only [MasterEquil, hp1, hp2, ↓reduceIte]
          refine mul_lt_mul_of_pos_left ?_ m.hN
          rw [div_lt_div_iff₀ hd₁ hd₂]
          have h_ak : 0 < m.k_a * k_des m T_inv := mul_pos m.hk_a hkd
          nlinarith
        bounded_saturation := by
          refine ⟨m.N_max, m.hN, ?_, ?_⟩
          · intro P hP
            have hd : 0 < m.k_a * P + k_des m T_inv := denom_pos m hP T_inv
            simp only [MasterEquil, hP, ↓reduceIte]
            have hfrac : (m.k_a * P) / (m.k_a * P + k_des m T_inv) < 1 :=
              (div_lt_one hd).mpr (by linarith [hkd])
            nlinarith [m.hN]
          · have h_eq :
                (fun P : ℝ => m.N_max * (1 - k_des m T_inv / (m.k_a * P + k_des m T_inv))) =ᶠ[Filter.atTop]
                  (fun P : ℝ => MasterEquil m P T_inv) := by
              filter_upwards [Filter.eventually_ge_atTop (0 : ℝ)] with P hP
              have hd_ne : m.k_a * P + k_des m T_inv ≠ 0 := ne_of_gt (denom_pos m hP T_inv)
              simp only [MasterEquil, hP, ↓reduceIte]
              field_simp [hd_ne]
              ring
            refine Filter.Tendsto.congr' h_eq ?_
            have h_top : Filter.Tendsto (fun P : ℝ => m.k_a * P + k_des m T_inv) Filter.atTop Filter.atTop :=
              Filter.Tendsto.atTop_add
                (Filter.Tendsto.const_mul_atTop m.hk_a Filter.tendsto_id)
                tendsto_const_nhds
            have h_z : Filter.Tendsto (fun P : ℝ => k_des m T_inv / (m.k_a * P + k_des m T_inv)) Filter.atTop (nhds 0) := by
              simpa [div_eq_mul_inv] using
                Filter.Tendsto.const_mul (k_des m T_inv) (Filter.Tendsto.inv_tendsto_atTop h_top)
            have h_o : Filter.Tendsto (fun P : ℝ => 1 - k_des m T_inv / (m.k_a * P + k_des m T_inv)) Filter.atTop (nhds 1) := by
              simpa using Filter.Tendsto.sub tendsto_const_nhds h_z
            simpa using Filter.Tendsto.const_mul m.N_max h_o }
  · -- Cluster 3: Ultra-Low-Pressure Henry Linear Onset (`q(P) / P → N_max * k_a / k_des(T_inv)`)
    intro _ T_inv _hT
    have hkd : 0 < k_des m T_inv := k_des_pos m T_inv
    have hK_pos : 0 < (m.N_max * m.k_a) / k_des m T_inv :=
      div_pos (mul_pos m.hN m.hk_a) hkd
    refine ⟨(m.N_max * m.k_a) / k_des m T_inv, hK_pos, ?_⟩
    have h_eq :
        (fun P : ℝ => (m.N_max * m.k_a) / (m.k_a * P + k_des m T_inv)) =ᶠ[nhdsWithin 0 (Set.Ioi 0)]
          (fun P : ℝ => MasterEquil m P T_inv / P) := by
      filter_upwards [self_mem_nhdsWithin] with P hP
      have hP_pos : 0 < P := Set.mem_Ioi.mp hP
      have hP_ne : P ≠ 0 := ne_of_gt hP_pos
      have hP_nn : 0 ≤ P := le_of_lt hP_pos
      have hd_ne : m.k_a * P + k_des m T_inv ≠ 0 := ne_of_gt (denom_pos m hP_nn T_inv)
      simp only [MasterEquil, hP_nn, ↓reduceIte]
      field_simp [hP_ne, hd_ne]
    refine Filter.Tendsto.congr' h_eq ?_
    have hd0_ne : m.k_a * (0 : ℝ) + k_des m T_inv ≠ 0 := by linarith [hkd]
    have h_cont : ContinuousAt (fun P : ℝ => (m.N_max * m.k_a) / (m.k_a * P + k_des m T_inv)) 0 := by
      refine ContinuousAt.div continuousAt_const ?_ hd0_ne
      exact (continuousAt_const.mul continuousAt_id).add continuousAt_const
    have h_tend :
        Filter.Tendsto (fun P : ℝ => (m.N_max * m.k_a) / (m.k_a * P + k_des m T_inv))
          (nhdsWithin 0 (Set.Ioi 0)) (nhds ((m.N_max * m.k_a) / (m.k_a * 0 + k_des m T_inv))) :=
      h_cont.tendsto.mono_left nhdsWithin_le_nhds
    simpa using h_tend
  · -- Cluster 4: Exothermic Cooling Uptake Enhancement (`StrictMono` in `T_inv`)
    intro _ P hP β₁ β₂ hlt
    have hP_nn : 0 ≤ P := le_of_lt hP
    have hd₁ : 0 < m.k_a * P + k_des m β₁ := denom_pos m hP_nn β₁
    have hd₂ : 0 < m.k_a * P + k_des m β₂ := denom_pos m hP_nn β₂
    have hexp : Real.exp (-m.T_ads * β₂) < Real.exp (-m.T_ads * β₁) :=
      Real.exp_lt_exp.mpr (by nlinarith [m.hT])
    have hkd_lt : k_des m β₂ < k_des m β₁ :=
      mul_lt_mul_of_pos_left hexp m.hk_d0
    simp only [MasterEquil, hP_nn, ↓reduceIte]
    refine mul_lt_mul_of_pos_left ?_ m.hN
    rw [div_lt_div_iff₀ hd₁ hd₂]
    have hkP : 0 < m.k_a * P := mul_pos m.hk_a hP
    nlinarith

end CandidateSubmission
