import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Tactic
import Mathlib.Topology.Algebra.Order.LiminfLimsup

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace SciDiscovery.Theories.TwoStateBlockingIsotherm

/-
  AUTO-COMPILED IMMUTABLE GATEKEEPER SPECIFICATION
  winning_proposal_id : P1_anon_stochastic_m1
  observable_sha256   : d42abfeec0904165d97e54458388326cc963e0261c1f224b9eee27811b9e5ac2
-/


namespace LockedSpec

structure LockedParameters where
  r_in : ℝ
  r_out : ℝ
  C_cap : ℝ
  h_r_in : (0 : ℝ) < r_in
  h_r_out : (0 : ℝ) < r_out
  h_C_cap : (0 : ℝ) < C_cap

/-- Exact SymPy-compiled mechanism postulate H locked against circular `H := O` replacement. -/
def LockedMechanismPostulate (p : LockedParameters) (x y : ℝ) : Prop :=
  ∃ (b_prob : ℝ),
    ((0 : ℝ) ≤ b_prob ∧ b_prob < (1 : ℝ)) ∧
    ((x * p.r_in * ((1 : ℝ) - b_prob)) = (b_prob * p.r_out)) ∧
    (y = (p.C_cap * b_prob))

structure ObservablePhenomenon (q : ℝ → ℝ) : Prop where
  zero_at_origin_1 : q (0 : ℝ) = (0 : ℝ) ∧ Filter.Tendsto q (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds (0 : ℝ))
  limit_pos_finite_2 : ∃ q_lim : ℝ, (0 : ℝ) < q_lim ∧ Filter.Tendsto q (Filter.atTop) (nhds q_lim)
  strict_mono_domain : StrictMonoOn q (Set.Ici (0 : ℝ))
  onset_scaling : ∃ K_onset : ℝ, (0 : ℝ) < K_onset ∧ Filter.Tendsto (fun x : ℝ => q x / x) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds K_onset)

/-- Surjective parameter-cone lock + postulate equivalence lock + unique steady-state deduction. -/
def ExpectedExplanationType (M : Type) (SteadyState : M → ℝ → ℝ → Prop) : Prop :=
  (∃ paramProj : M → LockedParameters, Function.Surjective paramProj ∧
    ∀ m : M, ∀ x y : ℝ, SteadyState m x y ↔ LockedMechanismPostulate (paramProj m) x y) ∧
  (∀ m : M, ∃ q : ℝ → ℝ,
    (∀ x : ℝ, ((0 : ℝ) ≤ x) → (∃! y, SteadyState m x y) ∧ SteadyState m x (q x)) ∧
    ObservablePhenomenon q)

end LockedSpec

namespace CandidateSubmission

abbrev CandidateMechanism := LockedSpec.LockedParameters

def SteadyStateObservable (m : CandidateMechanism) (x y : ℝ) : Prop :=
  LockedSpec.LockedMechanismPostulate m x y

theorem mechanism_nonvacuous : Nonempty CandidateMechanism :=
  ⟨⟨(1 : ℝ), (1 : ℝ), (1 : ℝ), by norm_num, by norm_num, by norm_num⟩⟩

noncomputable def closedCurve (m : CandidateMechanism) (x : ℝ) : ℝ :=
  if (0 : ℝ) ≤ x then m.C_cap * ((m.r_in * x) / (m.r_in * x + m.r_out)) else (0 : ℝ)

lemma denom_pos (m : CandidateMechanism) {x : ℝ} (hx : (0 : ℝ) ≤ x) :
    (0 : ℝ) < m.r_in * x + m.r_out := by
  have h1 : (0 : ℝ) ≤ m.r_in * x := mul_nonneg (le_of_lt m.h_r_in) hx
  linarith [m.h_r_out]

theorem mechanism_explains_phenomenon :
    LockedSpec.ExpectedExplanationType CandidateMechanism SteadyStateObservable := by
  refine ⟨⟨id, Function.surjective_id, fun _ _ _ => Iff.rfl⟩, ?_⟩
  intro m
  refine ⟨closedCurve m, ?_, ?_⟩
  · intro x hx
    have hd : (0 : ℝ) < m.r_in * x + m.r_out := denom_pos m hx
    have hd_ne : m.r_in * x + m.r_out ≠ (0 : ℝ) := ne_of_gt hd
    have hcurve : closedCurve m x = m.C_cap * ((m.r_in * x) / (m.r_in * x + m.r_out)) := by
      simp [closedCurve, hx]
    have h_ss : SteadyStateObservable m x (closedCurve m x) := by
      refine ⟨(m.r_in * x) / (m.r_in * x + m.r_out), ⟨?_, ?_⟩, ?_, ?_⟩
      · exact div_nonneg (mul_nonneg (le_of_lt m.h_r_in) hx) (le_of_lt hd)
      · exact (div_lt_one hd).mpr (by linarith [m.h_r_out])
      · have h_div : ((m.r_in * x) / (m.r_in * x + m.r_out)) * (m.r_in * x + m.r_out) = m.r_in * x :=
          div_mul_cancel₀ (m.r_in * x) hd_ne
        apply mul_right_cancel₀ hd_ne
        linear_combination -(m.r_in * x + m.r_out) * h_div
      · exact hcurve
    refine ⟨⟨closedCurve m x, h_ss, ?_⟩, h_ss⟩
    rintro y ⟨b_prob, _hb, h_bal, h_y⟩
    have h_lin : b_prob * (m.r_in * x + m.r_out) = m.r_in * x := by linarith
    have h_b : b_prob = (m.r_in * x) / (m.r_in * x + m.r_out) := (eq_div_iff hd_ne).mpr h_lin
    rw [h_y, h_b, hcurve]
  · refine
      { zero_at_origin_1 := by
          refine ⟨by simp [closedCurve], ?_⟩
          have h_eq : (fun x : ℝ => m.C_cap * ((m.r_in * x) / (m.r_in * x + m.r_out))) =ᶠ[nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))] closedCurve m := by
            filter_upwards [self_mem_nhdsWithin] with x hx
            have hx_nn : (0 : ℝ) ≤ x := le_of_lt (Set.mem_Ioi.mp hx)
            simp [closedCurve, hx_nn]
          refine Filter.Tendsto.congr' h_eq ?_
          have hd0 : m.r_in * (0 : ℝ) + m.r_out ≠ (0 : ℝ) := by linarith [m.h_r_out]
          have h_cont : ContinuousAt (fun x : ℝ => m.C_cap * ((m.r_in * x) / (m.r_in * x + m.r_out))) (0 : ℝ) := by
            refine continuousAt_const.mul (ContinuousAt.div (continuousAt_const.mul continuousAt_id) ?_ hd0)
            exact (continuousAt_const.mul continuousAt_id).add continuousAt_const
          have ht : Filter.Tendsto (fun x : ℝ => m.C_cap * ((m.r_in * x) / (m.r_in * x + m.r_out))) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds (m.C_cap * ((m.r_in * (0 : ℝ)) / (m.r_in * (0 : ℝ) + m.r_out)))) :=
            h_cont.tendsto.mono_left nhdsWithin_le_nhds
          have h_zval : m.C_cap * ((m.r_in * (0 : ℝ)) / (m.r_in * (0 : ℝ) + m.r_out)) = (0 : ℝ) := by simp
          rw [h_zval] at ht
          exact ht
        limit_pos_finite_2 := by
          refine ⟨m.C_cap, m.h_C_cap, ?_⟩
          have h_eq : (fun x : ℝ => m.C_cap * ((1 : ℝ) - m.r_out / (m.r_in * x + m.r_out))) =ᶠ[Filter.atTop] closedCurve m := by
            filter_upwards [Filter.eventually_ge_atTop (0 : ℝ)] with x hx
            have hd_ne : m.r_in * x + m.r_out ≠ (0 : ℝ) := ne_of_gt (denom_pos m hx)
            simp only [closedCurve, hx, ↓reduceIte]
            field_simp
            ring
          refine Filter.Tendsto.congr' h_eq ?_
          have h_top : Filter.Tendsto (fun x : ℝ => m.r_in * x + m.r_out) Filter.atTop Filter.atTop :=
            Filter.Tendsto.atTop_add (Filter.Tendsto.const_mul_atTop m.h_r_in Filter.tendsto_id) tendsto_const_nhds
          have h_z : Filter.Tendsto (fun x : ℝ => m.r_out / (m.r_in * x + m.r_out)) Filter.atTop (nhds (0 : ℝ)) := by
            simpa [div_eq_mul_inv] using Filter.Tendsto.const_mul m.r_out (Filter.Tendsto.inv_tendsto_atTop h_top)
          have h_o : Filter.Tendsto (fun x : ℝ => (1 : ℝ) - m.r_out / (m.r_in * x + m.r_out)) Filter.atTop (nhds (1 : ℝ)) := by
            simpa using Filter.Tendsto.sub tendsto_const_nhds h_z
          simpa using Filter.Tendsto.const_mul m.C_cap h_o
        strict_mono_domain := by
          intro x₁ hx₁ x₂ hx₂ hlt
          have hp1 : (0 : ℝ) ≤ x₁ := Set.mem_Ici.mp hx₁
          have hp2 : (0 : ℝ) ≤ x₂ := Set.mem_Ici.mp hx₂
          have hd₁ : (0 : ℝ) < m.r_in * x₁ + m.r_out := denom_pos m hp1
          have hd₂ : (0 : ℝ) < m.r_in * x₂ + m.r_out := denom_pos m hp2
          simp only [closedCurve, hp1, hp2, ↓reduceIte]
          refine mul_lt_mul_of_pos_left ?_ m.h_C_cap
          rw [div_lt_div_iff₀ hd₁ hd₂]
          have h_prod : (0 : ℝ) < m.r_in * m.r_out := mul_pos m.h_r_in m.h_r_out
          nlinarith
        onset_scaling := by
          refine ⟨(m.C_cap * m.r_in) / m.r_out, div_pos (mul_pos m.h_C_cap m.h_r_in) m.h_r_out, ?_⟩
          have h_eq : (fun x : ℝ => (m.C_cap * m.r_in) / (m.r_in * x + m.r_out)) =ᶠ[nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))] (fun x : ℝ => closedCurve m x / x) := by
            filter_upwards [self_mem_nhdsWithin] with x hx
            have hx_pos : (0 : ℝ) < x := Set.mem_Ioi.mp hx
            have hx_ne : x ≠ (0 : ℝ) := ne_of_gt hx_pos
            have hx_nn : (0 : ℝ) ≤ x := le_of_lt hx_pos
            have hd_ne : m.r_in * x + m.r_out ≠ (0 : ℝ) := ne_of_gt (denom_pos m hx_nn)
            simp only [closedCurve, hx_nn, ↓reduceIte]
            field_simp
          refine Filter.Tendsto.congr' h_eq ?_
          have hd0 : m.r_in * (0 : ℝ) + m.r_out ≠ (0 : ℝ) := by linarith [m.h_r_out]
          have h_cont : ContinuousAt (fun x : ℝ => (m.C_cap * m.r_in) / (m.r_in * x + m.r_out)) (0 : ℝ) := by
            refine ContinuousAt.div continuousAt_const ?_ hd0
            exact (continuousAt_const.mul continuousAt_id).add continuousAt_const
          have ht : Filter.Tendsto (fun x : ℝ => (m.C_cap * m.r_in) / (m.r_in * x + m.r_out)) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds ((m.C_cap * m.r_in) / (m.r_in * (0 : ℝ) + m.r_out))) :=
            h_cont.tendsto.mono_left nhdsWithin_le_nhds
          have h_kval : (m.C_cap * m.r_in) / (m.r_in * (0 : ℝ) + m.r_out) = (m.C_cap * m.r_in) / m.r_out := by simp
          rw [h_kval] at ht
          exact ht }

end CandidateSubmission

end SciDiscovery.Theories.TwoStateBlockingIsotherm
