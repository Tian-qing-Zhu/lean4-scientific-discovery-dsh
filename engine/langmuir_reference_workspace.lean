/-
  Reference End-to-End Lean 4 Scientific Discovery Workspace (v2.1)
  Illustrates the 3-file separation enforced by `lean4_proof_gatekeeper.py`:
    1. `LockedSpec.lean`         — Read-only (0o444), SHA-256 locked target O & AuditedPostulates
    2. `CandidateMechanism.lean` — Editable by prover agent; zero `axiom`, `sorry`, or `#eval` allowed
    3. `_GatekeeperAudit_<nonce>.lean` — Generated out-of-band at audit time with `#print axioms`
-/

import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Topology.Algebra.Order.LiminfLimsup

set_option autoImplicit false
set_option relaxedAutoImplicit false

/- ============================================================================
   FILE 1: LockedSpec.lean (IMMUTABLE — SHA-256 verified before & after proving)
   ============================================================================ -/
namespace LockedSpec

/-- Macroscopic phenomenon specification O locked from `observable_spec_sha256`:
    gas uptake starts at zero, increases strictly with pressure, and saturates
    to a finite positive ceiling `q_max` at high pressure. -/
structure ObservablePhenomenon (q : ℝ → ℝ) : Prop where
  zero_at_origin : q 0 = 0
  strict_mono_nonneg : StrictMonoOn q (Set.Ici 0)
  bounded_saturation : ∃ q_max > 0, (∀ P ≥ 0, q P < q_max) ∧
    Filter.Tendsto q Filter.atTop (nhds q_max)

/-- Exact type obligation pinned by `_GatekeeperAudit_<nonce>.lean`.
    Separates `(∃! y, SteadyState m P y)` from `SteadyState m P (q P)` so trivial
    relations like `SteadyState := True` fail uniqueness in the Lean 4 kernel. -/
def ExpectedExplanationType (M : Type) (SteadyState : M → ℝ → ℝ → Prop) : Prop :=
  ∀ m : M, ∃ q : ℝ → ℝ,
    (∀ P ≥ 0, (∃! y, SteadyState m P y) ∧ SteadyState m P (q P)) ∧
    ObservablePhenomenon q

/- Present ONLY when `requires_postulate_linter = true` in `lean4_handoff_contract`.
   Every physical axiom outside Mathlib must reside in this human-audited block. -/
namespace AuditedPostulates
  -- Empty for pure Mathlib reductions (e.g. Langmuir ODE steady-state);
  -- populated only for axiomatic physics cores (e.g. Born rule / 2nd Law).
end AuditedPostulates

end LockedSpec


/- ============================================================================
   FILE 2: CandidateMechanism.lean (PROVER WORKSPACE — scanned & kernel-audited)
   ============================================================================ -/
namespace CandidateSubmission

/-- Microscopic reversible monolayer site-balance parameters (`P1_langmuir_site_balance`). -/
structure CandidateMechanism where
  k_a : ℝ
  k_d : ℝ
  N   : ℝ
  hk_a : 0 < k_a
  hk_d : 0 < k_d
  hN   : 0 < N

/-- Equilibrium uptake `y = N * theta` where adsorption flux balances desorption flux. -/
def SteadyStateObservable (m : CandidateMechanism) (P y : ℝ) : Prop :=
  ∃ theta : ℝ, m.k_a * P * (1 - theta) = m.k_d * theta ∧ y = m.N * theta

/-- Gate 1: Non-vacuity witness (`#print axioms` must be subset of `{propext, Classical.choice, Quot.sound}`). -/
theorem mechanism_nonvacuous : Nonempty CandidateMechanism :=
  ⟨⟨1, 1, 1, one_pos, one_pos, one_pos⟩⟩

/-- Closed-form equilibrium curve `q(P) = N * (1 - k_d / (k_a * P + k_d))`. -/
noncomputable def langmuirCurve (m : CandidateMechanism) (P : ℝ) : ℝ :=
  if 0 ≤ P then m.N * ((m.k_a * P) / (m.k_a * P + m.k_d)) else 0

lemma denom_pos (m : CandidateMechanism) {P : ℝ} (hP : 0 ≤ P) :
    0 < m.k_a * P + m.k_d := by
  have h1 : 0 ≤ m.k_a * P := mul_nonneg (le_of_lt m.hk_a) hP
  linarith [m.hk_d]

/-- Gate 2: Main explanatory theorem matching `LockedSpec.ExpectedExplanationType`. -/
theorem mechanism_explains_phenomenon :
    LockedSpec.ExpectedExplanationType CandidateMechanism SteadyStateObservable := by
  intro m
  refine ⟨langmuirCurve m, ?_, ?_⟩
  · -- Non-tautological steady-state existence AND uniqueness for all P ≥ 0
    intro P hP
    have hd : 0 < m.k_a * P + m.k_d := denom_pos m hP
    have hd_ne : m.k_a * P + m.k_d ≠ 0 := ne_of_gt hd
    have hcurve : langmuirCurve m P = m.N * ((m.k_a * P) / (m.k_a * P + m.k_d)) := by
      simp [langmuirCurve, hP]
    have h_ss : SteadyStateObservable m P (langmuirCurve m P) := by
      refine ⟨(m.k_a * P) / (m.k_a * P + m.k_d), ?_, hcurve⟩
      field_simp [hd_ne]
      ring
    refine ⟨⟨langmuirCurve m P, h_ss, ?_⟩, h_ss⟩
    rintro y ⟨theta, h_bal, rfl⟩
    have h_lin : theta * (m.k_a * P + m.k_d) = m.k_a * P := by linarith
    have h_theta : theta = (m.k_a * P) / (m.k_a * P + m.k_d) :=
      (eq_div_iff hd_ne).mpr h_lin
    rw [h_theta, hcurve]
  · -- Verification of all three locked `ObservablePhenomenon` invariants
    refine
      { zero_at_origin := by
          simp [langmuirCurve]
        strict_mono_nonneg := by
          intro P₁ hP₁ P₂ hP₂ hlt
          have hd₁ : 0 < m.k_a * P₁ + m.k_d := denom_pos m hP₁
          have hd₂ : 0 < m.k_a * P₂ + m.k_d := denom_pos m hP₂
          have hp1 : 0 ≤ P₁ := Set.mem_Ici.mp hP₁
          have hp2 : 0 ≤ P₂ := Set.mem_Ici.mp hP₂
          simp only [langmuirCurve, hp1, hp2, ↓reduceIte]
          refine mul_lt_mul_of_pos_left ?_ m.hN
          rw [div_lt_div_iff₀ hd₁ hd₂]
          have h_ak : 0 < m.k_a * m.k_d := mul_pos m.hk_a m.hk_d
          nlinarith
        bounded_saturation := by
          refine ⟨m.N, m.hN, ?_, ?_⟩
          · intro P hP
            have hd : 0 < m.k_a * P + m.k_d := denom_pos m hP
            simp only [langmuirCurve, hP, ↓reduceIte]
            have hfrac : (m.k_a * P) / (m.k_a * P + m.k_d) < 1 :=
              (div_lt_one hd).mpr (by linarith [m.hk_d])
            nlinarith [m.hN]
          · -- Asymptotic horizontal ceiling via `1 - k_d / (k_a * P + k_d) → 1`
            have h_eq :
                (fun P : ℝ => m.N * (1 - m.k_d / (m.k_a * P + m.k_d))) =ᶠ[Filter.atTop]
                  langmuirCurve m := by
              filter_upwards [Filter.eventually_ge_atTop (0 : ℝ)] with P hP
              have hd_ne : m.k_a * P + m.k_d ≠ 0 := ne_of_gt (denom_pos m hP)
              simp only [langmuirCurve, hP, ↓reduceIte]
              field_simp [hd_ne]
              ring
            refine Filter.Tendsto.congr' h_eq ?_
            have h_denom_top :
                Filter.Tendsto (fun P : ℝ => m.k_a * P + m.k_d) Filter.atTop Filter.atTop :=
              Filter.Tendsto.atTop_add
                (Filter.Tendsto.const_mul_atTop m.hk_a Filter.tendsto_id)
                tendsto_const_nhds
            have h_inv_zero :
                Filter.Tendsto (fun P : ℝ => m.k_d / (m.k_a * P + m.k_d)) Filter.atTop (nhds 0) := by
              simpa [div_eq_mul_inv] using
                Filter.Tendsto.const_mul m.k_d (Filter.Tendsto.inv_tendsto_atTop h_denom_top)
            have h_one :
                Filter.Tendsto (fun P : ℝ => 1 - m.k_d / (m.k_a * P + m.k_d)) Filter.atTop (nhds 1) := by
              simpa using Filter.Tendsto.sub tendsto_const_nhds h_inv_zero
            simpa using Filter.Tendsto.const_mul m.N h_one }

end CandidateSubmission
