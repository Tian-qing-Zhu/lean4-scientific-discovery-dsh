import Mathlib

/-!
# Observation-Fibered Two-Scale Emergent Coherence Theory (OFECT)
## Axiomatic Mathematical Formulation Grounded in High-Temperature Superconductivity
## and Compatible with General Multi-Scale Scientific Phenomena

This module machine-checks the eight core theorems of Observation-Fibered Two-Scale
Emergent Coherence Theory in Lean 4 + Mathlib4 with zero `sorry` and zero custom axioms:

1. **Two-Scale Amplitude–Stiffness Harmonic Bottleneck & Curvature Laws**:
   Exact stationary balance, strict amplitude ceiling `T_coh < T_amp`, unit-slope linear
   low-stiffness law, `StrictConcaveOn` in stiffness/pressure, `StrictConvexOn` in
   symmetry-breaking field, zero-stiffness baric activation, and fibered vs. confounded
   parameter (isotope) shifts.
2. **Spinor Phase-Blind Gap Spectrum & Multi-Band Synchronized Bifurcation**:
   `2 × 2` complex particle–hole matrix spectrum `H² = (ξ² + |Δ|²) I₂`, unitary `U(1)`
   phase invariance of `|Δ|²`, and all-or-nothing multi-band gap synchronization across
   distinct gap magnitudes under positive interband coupling.
3. **Biquadratic Competing-Order Variational Cusp & High-Field Revival**:
   Global free-energy minimization `IsMinOn` on `[0, ∞) × [0, ∞)` proving continuous
   superconducting bifurcation at renormalized `T_c(H)`, cooling growth above `T_c(H)`,
   cooling suppression below `T_c(H)` (sharp cusp reversal at `T_c(H)`), and strict
   competing-order revival under magnetic field suppression of primary coherence.
4. **Resistor-Network Percolation Equivalence & Universal Observation Functor Lattice**:
   Equivalence between zero-resistance spanning paths and the max-min percolation functor,
   universal modality sandwich inequalities, and homogeneous collapse.
5. **Measure-Zero Filamentary Illusion, Scalar Ranking Impossibility & Contact Permutation**:
   Arbitrary separation between zero-resistance percolation and bulk calorimetric mean,
   rank-order reversal `(63, 30)` vs `(56, 37)` obstructing any scalar material score,
   and fixed-specimen lead-permutation shift `(244 vs 220)`.
6. **Non-Commutative Protocol Semigroup & Cryogenic Pressure-Quench Metastability**:
   Non-commutativity of cooling and magnetic-field operators (ZFC vs. FC) under pinning,
   and cryogenic pressure-quench trapping with room-temperature annealing relaxation.
7. **ℤ₂ Gauge Cohomology & Frustrated Ring Half-Flux Spontaneous Symmetry Breaking**:
   Quadrupolar `π/2` sign reversal, continuum Josephson phase proof that a three-junction
   frustrated `π`-ring achieves global energy `0` at half-flux `±Φ₀/2` while zero flux is
   globally lower-bounded by `(3/2) J > 0` across all island phases `(θ₁, θ₂) ∈ ℝ²`
   (reversed in the two-junction control ring), and spectroscopic modulus erasure.
8. **Driven Non-Equilibrium Ultrafast Transient vs. Stationary Phase Separation**:
   Exact `HasDerivAt` solution after pump pulse excitation with strictly positive transient
   field peak, exponential decay to zero, and vanishing infinite-time ergodic DC average.
-/

noncomputable section

open scoped BigOperators
open Filter Topology Set Matrix

namespace ObservationFiberedTransitionTheory

/-! ## Section 1: Two-Scale Amplitude–Stiffness Master Law & Curvature Theorems -/

/-- Intrinsic material parameters on the open positive physical cone `(0, ∞)⁴`. -/
structure TwoScaleParameters where
  T_amp : ℝ
  τ_rel : ℝ
  α_P : ℝ
  β_B : ℝ
  hT_amp : 0 < T_amp
  hτ_rel : 0 < τ_rel
  hα_P : 0 < α_P
  hβ_B : 0 < β_B

/-- Effective gauge-covariant phase stiffness `J_eff(J₀, P) = J₀ + α_P P`. -/
def effectiveStiffness (p : TwoScaleParameters) (J₀ P : ℝ) : ℝ :=
  J₀ + p.α_P * P

/-- Dimensionally homogeneous two-scale dissipative balance relating local amplitude
    capacity `T_amp`, effective stiffness `J₀ + α_P P`, symmetry-breaking loss `1 + β_B H`,
    macroscopic coherent scale `T_coh`, and transient drift `dT_dt`. -/
def TwoScaleBalanceLaw (p : TwoScaleParameters) (J₀ P H T_coh dT_dt : ℝ) : Prop :=
  p.τ_rel * p.T_amp * dT_dt =
    effectiveStiffness p J₀ P * (p.T_amp - T_coh) - p.T_amp * (1 + p.β_B * H) * T_coh

/-- Exact stationary harmonic-bottleneck coherence temperature `T_coh*(J₀, P, H)`. -/
def stationaryCoherence (p : TwoScaleParameters) (J₀ P H : ℝ) : ℝ :=
  (effectiveStiffness p J₀ P * p.T_amp) /
    (effectiveStiffness p J₀ P + p.T_amp * (1 + p.β_B * H))

lemma stationary_denom_pos (p : TwoScaleParameters) {J₀ P H : ℝ}
    (hJ : 0 ≤ J₀) (hP : 0 ≤ P) (hH : 0 ≤ H) :
    0 < effectiveStiffness p J₀ P + p.T_amp * (1 + p.β_B * H) := by
  have hJ_eff : 0 ≤ effectiveStiffness p J₀ P := by
    unfold effectiveStiffness
    have : 0 ≤ p.α_P * P := mul_nonneg p.hα_P.le hP
    linarith
  have hLoss : 0 < p.T_amp * (1 + p.β_B * H) := by
    have : 0 ≤ p.β_B * H := mul_nonneg p.hβ_B.le hH
    exact mul_pos p.hT_amp (by linarith)
  linarith

/-- **Theorem 1A (Unique Stationary Harmonic-Bottleneck Equilibrium & Amplitude Ceiling)** -/
theorem stationary_balance_iff_and_ceiling (p : TwoScaleParameters) {J₀ P H : ℝ}
    (hJ : 0 ≤ J₀) (hP : 0 ≤ P) (hH : 0 ≤ H) :
    (∀ T_coh : ℝ, TwoScaleBalanceLaw p J₀ P H T_coh 0 ↔
      T_coh = stationaryCoherence p J₀ P H) ∧
    0 ≤ stationaryCoherence p J₀ P H ∧
    stationaryCoherence p J₀ P H < p.T_amp := by
  have hD : 0 < effectiveStiffness p J₀ P + p.T_amp * (1 + p.β_B * H) :=
    stationary_denom_pos p hJ hP hH
  have hJeff : 0 ≤ effectiveStiffness p J₀ P := by
    unfold effectiveStiffness
    have : 0 ≤ p.α_P * P := mul_nonneg p.hα_P.le hP
    linarith
  refine ⟨?_, ?_, ?_⟩
  · intro T_coh
    unfold TwoScaleBalanceLaw stationaryCoherence
    constructor
    · intro h
      have hlin : T_coh * (effectiveStiffness p J₀ P + p.T_amp * (1 + p.β_B * H)) =
          effectiveStiffness p J₀ P * p.T_amp := by linarith
      exact (eq_div_iff hD.ne').2 hlin
    · intro hEq
      rw [hEq]
      have hmul := div_mul_cancel₀ (effectiveStiffness p J₀ P * p.T_amp) hD.ne'
      linarith
  · unfold stationaryCoherence
    exact div_nonneg (mul_nonneg hJeff p.hT_amp.le) hD.le
  · unfold stationaryCoherence
    rw [div_lt_iff₀ hD]
    have hLoss : 0 < p.T_amp * (1 + p.β_B * H) := by
      have : 0 ≤ p.β_B * H := mul_nonneg p.hβ_B.le hH
      exact mul_pos p.hT_amp (by linarith)
    have hcomm : p.T_amp * (effectiveStiffness p J₀ P + p.T_amp * (1 + p.β_B * H)) =
        effectiveStiffness p J₀ P * p.T_amp + p.T_amp * (p.T_amp * (1 + p.β_B * H)) := by ring
    rw [hcomm]
    exact lt_add_of_pos_right _ (mul_pos p.hT_amp hLoss)

/-- **Theorem 1B (Zero-Stiffness Baric Activation & High-Stiffness Coincidence Limit)** -/
theorem baric_activation_and_bulk_coincidence (p : TwoScaleParameters) :
    (∀ P > 0, 0 < stationaryCoherence p 0 P 0) ∧
    (∀ P ≥ 0, ∀ H ≥ 0,
      Tendsto (fun J₀ : ℝ => stationaryCoherence p J₀ P H) atTop (𝓝 p.T_amp)) := by
  constructor
  · intro P hP
    have hD := stationary_denom_pos p le_rfl hP.le le_rfl
    unfold stationaryCoherence effectiveStiffness
    apply div_pos
    · have h1 : 0 < p.α_P * P := mul_pos p.hα_P hP
      have h2 : 0 < 0 + p.α_P * P := by linarith
      exact mul_pos h2 p.hT_amp
    · exact hD
  · intro P hP H hH
    set C := p.α_P * P + p.T_amp * (1 + p.β_B * H)
    have hrewrite :
        (fun J₀ : ℝ => stationaryCoherence p J₀ P H) =ᶠ[atTop]
        (fun J₀ : ℝ => p.T_amp -
          (p.T_amp * (p.T_amp * (1 + p.β_B * H))) / (J₀ + C)) := by
      filter_upwards [eventually_ge_atTop (0 : ℝ)] with J₀ hJ₀
      have hD := stationary_denom_pos p hJ₀ hP hH
      unfold effectiveStiffness at hD
      have hJC : 0 < J₀ + C := by dsimp [C]; linarith
      unfold stationaryCoherence effectiveStiffness
      have hden_eq : (J₀ + p.α_P * P) + p.T_amp * (1 + p.β_B * H) = J₀ + C := by
        dsimp [C]; ring
      rw [hden_eq]
      rw [eq_sub_iff_add_eq, ← add_div, div_eq_iff hJC.ne']
      dsimp [C]
      ring
    rw [tendsto_congr' hrewrite]
    have hden : Tendsto (fun J₀ : ℝ => J₀ + C) atTop atTop :=
      tendsto_id.atTop_add tendsto_const_nhds
    have hzero : Tendsto (fun J₀ : ℝ =>
        (p.T_amp * (p.T_amp * (1 + p.β_B * H))) / (J₀ + C)) atTop (𝓝 0) :=
      tendsto_const_nhds.div_atTop hden
    simpa using tendsto_const_nhds.sub hzero

/-- General strict concavity lemma for saturating Michaelis–Menten / harmonic-bottleneck curves. -/
private lemma strictConcaveOn_saturating {b a T L : ℝ}
    (hb : 0 ≤ b) (ha : 0 < a) (hT : 0 < T) (hL : 0 < L) :
    StrictConcaveOn ℝ (Ici 0) (fun x => ((b + a * x) * T) / ((b + a * x) + L)) := by
  rw [← neg_strictConvexOn_iff]
  apply strictConvexOn_of_slope_strict_mono_adjacent (convex_Ici 0)
  intro x y z hx hz hxy hyz
  have hx0 : 0 ≤ x := mem_Ici.mp hx
  have hy0 : 0 ≤ y := le_trans hx0 hxy.le
  have hz0 : 0 ≤ z := mem_Ici.mp hz
  have hxD : 0 < (b + a * x) + L := by
    have : 0 ≤ a * x := mul_nonneg ha.le hx0; linarith
  have hyD : 0 < (b + a * y) + L := by
    have : 0 ≤ a * y := mul_nonneg ha.le hy0; linarith
  have hzD : 0 < (b + a * z) + L := by
    have : 0 ≤ a * z := mul_nonneg ha.le hz0; linarith
  have hxy_ne : y - x ≠ 0 := sub_ne_zero.mpr hxy.ne'
  have hyz_ne : z - y ≠ 0 := sub_ne_zero.mpr hyz.ne'
  have hsl1 :
      (-(((b + a * y) * T) / ((b + a * y) + L)) -
       -(((b + a * x) * T) / ((b + a * x) + L))) / (y - x) =
      -((a * T * L) / (((b + a * x) + L) * ((b + a * y) + L))) := by
    rw [div_eq_iff hxy_ne]
    have h1 : (((b + a * x) + L) * ((b + a * y) + L)) ≠ 0 := (mul_pos hxD hyD).ne'
    field_simp [hxD.ne', hyD.ne', h1]
    ring
  have hsl2 :
      (-(((b + a * z) * T) / ((b + a * z) + L)) -
       -(((b + a * y) * T) / ((b + a * y) + L))) / (z - y) =
      -((a * T * L) / (((b + a * y) + L) * ((b + a * z) + L))) := by
    rw [div_eq_iff hyz_ne]
    have h2 : (((b + a * y) + L) * ((b + a * z) + L)) ≠ 0 := (mul_pos hyD hzD).ne'
    field_simp [hyD.ne', hzD.ne', h2]
    ring
  simp only [Pi.neg_apply]
  rw [hsl1, hsl2, neg_lt_neg_iff]
  have hnum : 0 < a * T * L := mul_pos (mul_pos ha hT) hL
  have hxz : (b + a * x) + L < (b + a * z) + L := by
    have : a * x < a * z := mul_lt_mul_of_pos_left (lt_trans hxy hyz) ha
    linarith
  have hden_lt :
      ((b + a * x) + L) * ((b + a * y) + L) <
      ((b + a * y) + L) * ((b + a * z) + L) := by
    nlinarith [hyD]
  exact div_lt_div_of_pos_left hnum (mul_pos hxD hyD) hden_lt

/-- General strict convexity lemma for hyperbolic field-suppression curves `N / (C + d * x)`. -/
private lemma strictConvexOn_hyperbolic {N C d : ℝ}
    (hN : 0 < N) (hC : 0 < C) (hd : 0 < d) :
    StrictConvexOn ℝ (Ici 0) (fun x => N / (C + d * x)) := by
  apply strictConvexOn_of_slope_strict_mono_adjacent (convex_Ici 0)
  intro x y z hx hz hxy hyz
  have hx0 : 0 ≤ x := mem_Ici.mp hx
  have hy0 : 0 ≤ y := le_trans hx0 hxy.le
  have hz0 : 0 ≤ z := mem_Ici.mp hz
  have hxD : 0 < C + d * x := by have : 0 ≤ d * x := mul_nonneg hd.le hx0; linarith
  have hyD : 0 < C + d * y := by have : 0 ≤ d * y := mul_nonneg hd.le hy0; linarith
  have hzD : 0 < C + d * z := by have : 0 ≤ d * z := mul_nonneg hd.le hz0; linarith
  have hxy_ne : y - x ≠ 0 := sub_ne_zero.mpr hxy.ne'
  have hyz_ne : z - y ≠ 0 := sub_ne_zero.mpr hyz.ne'
  have hsl1 :
      (N / (C + d * y) - N / (C + d * x)) / (y - x) =
      -((N * d) / ((C + d * x) * (C + d * y))) := by
    rw [div_eq_iff hxy_ne]
    field_simp [hxD.ne', hyD.ne']
    ring
  have hsl2 :
      (N / (C + d * z) - N / (C + d * y)) / (z - y) =
      -((N * d) / ((C + d * y) * (C + d * z))) := by
    rw [div_eq_iff hyz_ne]
    field_simp [hyD.ne', hzD.ne']
    ring
  rw [hsl1, hsl2, neg_lt_neg_iff]
  have hxz : C + d * x < C + d * z := by
    have : d * x < d * z := mul_lt_mul_of_pos_left (lt_trans hxy hyz) hd
    linarith
  have hden_lt : (C + d * x) * (C + d * y) < (C + d * y) * (C + d * z) := by
    nlinarith [hyD]
  exact div_lt_div_of_pos_left (mul_pos hN hd) (mul_pos hxD hyD) hden_lt

/-- **Theorem 1C (Dilute Unit-Slope Stiffness Law & Second-Order Strict Curvatures)** -/
theorem stiffness_linearity_and_strict_curvatures (p : TwoScaleParameters) :
    Tendsto (fun J₀ : ℝ => stationaryCoherence p J₀ 0 0 / J₀) (𝓝[>] 0) (𝓝 1) ∧
    (∀ P ≥ 0, ∀ H ≥ 0, StrictConcaveOn ℝ (Ici 0) (fun J₀ => stationaryCoherence p J₀ P H)) ∧
    (∀ J₀ ≥ 0, ∀ H ≥ 0, StrictConcaveOn ℝ (Ici 0) (fun P => stationaryCoherence p J₀ P H)) ∧
    (∀ J₀ ≥ 0, ∀ P ≥ 0, 0 < effectiveStiffness p J₀ P →
      StrictConvexOn ℝ (Ici 0) (fun H => stationaryCoherence p J₀ P H)) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · have hEq : (fun J₀ : ℝ => stationaryCoherence p J₀ 0 0 / J₀) =ᶠ[𝓝[>] 0]
        (fun J₀ : ℝ => p.T_amp / (J₀ + p.T_amp)) := by
      filter_upwards [self_mem_nhdsWithin] with J₀ hJ₀
      have hJpos : 0 < J₀ := mem_Ioi.mp hJ₀
      have hJne : J₀ ≠ 0 := hJpos.ne'
      unfold stationaryCoherence effectiveStiffness
      have hD : (J₀ + p.α_P * 0) + p.T_amp * (1 + p.β_B * 0) ≠ 0 := by linarith [p.hT_amp]
      have hD' : J₀ + p.T_amp ≠ 0 := by linarith [p.hT_amp]
      field_simp [hJne, hD, hD']
      ring
    rw [tendsto_congr' hEq]
    have hcont : ContinuousAt (fun J₀ : ℝ => p.T_amp / (J₀ + p.T_amp)) 0 := by
      refine ContinuousAt.div continuousAt_const (continuousAt_id.add continuousAt_const) ?_
      simp [p.hT_amp.ne']
    have hlim : Tendsto (fun J₀ : ℝ => p.T_amp / (J₀ + p.T_amp)) (𝓝 0) (𝓝 1) := by
      convert hcont.tendsto using 2
      simp [div_self p.hT_amp.ne']
    exact hlim.mono_left nhdsWithin_le_nhds
  · intro P hP H hH
    have hb : 0 ≤ p.α_P * P := mul_nonneg p.hα_P.le hP
    have hL : 0 < p.T_amp * (1 + p.β_B * H) := by
      have : 0 ≤ p.β_B * H := mul_nonneg p.hβ_B.le hH
      exact mul_pos p.hT_amp (by linarith)
    have hfun : (fun J₀ => stationaryCoherence p J₀ P H) =
        (fun J₀ => ((p.α_P * P + 1 * J₀) * p.T_amp) /
          ((p.α_P * P + 1 * J₀) + p.T_amp * (1 + p.β_B * H))) := by
      funext J₀; unfold stationaryCoherence effectiveStiffness; ring_nf
    rw [hfun]
    exact strictConcaveOn_saturating hb zero_lt_one p.hT_amp hL
  · intro J₀ hJ₀ H hH
    have hL : 0 < p.T_amp * (1 + p.β_B * H) := by
      have : 0 ≤ p.β_B * H := mul_nonneg p.hβ_B.le hH
      exact mul_pos p.hT_amp (by linarith)
    have hfun : (fun P => stationaryCoherence p J₀ P H) =
        (fun P => ((J₀ + p.α_P * P) * p.T_amp) /
          ((J₀ + p.α_P * P) + p.T_amp * (1 + p.β_B * H))) := by
      funext P; rfl
    rw [hfun]
    exact strictConcaveOn_saturating hJ₀ p.hα_P p.hT_amp hL
  · intro J₀ _ P _ hJeff
    have hN : 0 < effectiveStiffness p J₀ P * p.T_amp := mul_pos hJeff p.hT_amp
    have hC : 0 < effectiveStiffness p J₀ P + p.T_amp := add_pos hJeff p.hT_amp
    have hd : 0 < p.T_amp * p.β_B := mul_pos p.hT_amp p.hβ_B
    have hfun : (fun H => stationaryCoherence p J₀ P H) =
        (fun H => (effectiveStiffness p J₀ P * p.T_amp) /
          ((effectiveStiffness p J₀ P + p.T_amp) + (p.T_amp * p.β_B) * H)) := by
      funext H; unfold stationaryCoherence; ring_nf
    rw [hfun]
    exact strictConvexOn_hyperbolic hN hC hd

/-- **Theorem 1D (Fibered Isotope Monotonicity vs. Uncontrolled Pressure Confounding)** -/
theorem fibered_vs_confounded_isotope_shift (p₁ p₂ : TwoScaleParameters)
    (hα : p₁.α_P = p₂.α_P) (hβ : p₁.β_B = p₂.β_B) (hT : p₁.T_amp < p₂.T_amp) :
    (∀ J₀ ≥ 0, ∀ P ≥ 0, ∀ H ≥ 0, 0 < effectiveStiffness p₁ J₀ P →
      stationaryCoherence p₁ J₀ P H < stationaryCoherence p₂ J₀ P H) ∧
    (∃ P₁ ≥ 0, ∃ P₂ ≥ 0, stationaryCoherence p₂ 0 P₂ 0 < stationaryCoherence p₁ 0 P₁ 0) := by
  constructor
  · intro J₀ hJ₀ P hP H hH hJeff₁
    have hJeff_eq : effectiveStiffness p₁ J₀ P = effectiveStiffness p₂ J₀ P := by
      unfold effectiveStiffness; rw [hα]
    have hD₁ := stationary_denom_pos p₁ hJ₀ hP hH
    have hD₂ := stationary_denom_pos p₂ hJ₀ hP hH
    have hD₂' : 0 < effectiveStiffness p₁ J₀ P + p₂.T_amp * (1 + p₁.β_B * H) := by
      rwa [hJeff_eq, hβ]
    unfold stationaryCoherence
    rw [← hJeff_eq, ← hβ, div_lt_div_iff₀ hD₁ hD₂']
    have hdiff :
        effectiveStiffness p₁ J₀ P * p₂.T_amp * (effectiveStiffness p₁ J₀ P + p₁.T_amp * (1 + p₁.β_B * H)) -
        effectiveStiffness p₁ J₀ P * p₁.T_amp * (effectiveStiffness p₁ J₀ P + p₂.T_amp * (1 + p₁.β_B * H)) =
        effectiveStiffness p₁ J₀ P ^ 2 * (p₂.T_amp - p₁.T_amp) := by ring
    have hpos : 0 < effectiveStiffness p₁ J₀ P ^ 2 * (p₂.T_amp - p₁.T_amp) :=
      mul_pos (sq_pos_of_pos hJeff₁) (sub_pos.mpr hT)
    linarith
  · have hP₁ : 0 < (2 * p₁.T_amp) / p₁.α_P := div_pos (mul_pos zero_lt_two p₁.hT_amp) p₁.hα_P
    refine ⟨(2 * p₁.T_amp) / p₁.α_P, hP₁.le, 0, le_rfl, ?_⟩
    have h₂ : stationaryCoherence p₂ 0 0 0 = 0 := by
      unfold stationaryCoherence effectiveStiffness; simp
    rw [h₂]
    exact (baric_activation_and_bulk_coincidence p₁).1 _ hP₁

/-! ## Section 2: Spinor Phase-Blind Gap Spectrum & Multi-Band Synchronized Bifurcation -/

def spinorPairingMatrix (ξ : ℝ) (Δ : ℂ) : Matrix (Fin 2) (Fin 2) ℂ :=
  !![(ξ : ℂ), Δ; star Δ, -(ξ : ℂ)]

def gaugeUnitary (θ : ℝ) : Matrix (Fin 2) (Fin 2) ℂ :=
  !![Complex.exp (Complex.I * (θ / 2 : ℝ)), 0; 0, Complex.exp (-Complex.I * (θ / 2 : ℝ))]

private lemma star_exp_I_real (r : ℝ) :
    (starRingEnd ℂ) (Complex.exp (Complex.I * (r : ℂ))) =
      Complex.exp (-(Complex.I * (r : ℂ))) := by
  rw [← Complex.exp_conj]
  simp

private lemma star_exp_neg_I_real (r : ℝ) :
    (starRingEnd ℂ) (Complex.exp (-(Complex.I * (r : ℂ)))) =
      Complex.exp (Complex.I * (r : ℂ)) := by
  rw [← Complex.exp_conj]
  simp

/-- **Theorem 2A (Spinor Excitation Gap & `U(1)` Spectroscopic Phase Blindness)** -/
theorem spinor_gap_and_phase_blindness (ξ θ : ℝ) (Δ : ℂ) :
    (spinorPairingMatrix ξ Δ).conjTranspose = spinorPairingMatrix ξ Δ ∧
    spinorPairingMatrix ξ Δ * spinorPairingMatrix ξ Δ =
      (((ξ : ℂ) ^ 2 + (Complex.normSq Δ : ℂ)) • (1 : Matrix (Fin 2) (Fin 2) ℂ)) ∧
    gaugeUnitary θ * spinorPairingMatrix ξ Δ * (gaugeUnitary θ).conjTranspose =
      spinorPairingMatrix ξ (Complex.exp (Complex.I * (θ : ℂ)) * Δ) ∧
    Complex.normSq (Complex.exp (Complex.I * (θ : ℂ)) * Δ) = Complex.normSq Δ := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · ext i j
    fin_cases i <;> fin_cases j <;> simp [spinorPairingMatrix, conjTranspose]
  · ext i j
    fin_cases i <;> fin_cases j
    · simp [spinorPairingMatrix, Matrix.mul_apply, Fin.sum_univ_two, Complex.mul_conj]; ring
    · simp [spinorPairingMatrix, Matrix.mul_apply, Fin.sum_univ_two]; ring
    · simp [spinorPairingMatrix, Matrix.mul_apply, Fin.sum_univ_two]; ring
    · simp [spinorPairingMatrix, Matrix.mul_apply, Fin.sum_univ_two]
      rw [mul_comm _ Δ, Complex.mul_conj]
      ring
  · have hc1 : (starRingEnd ℂ) (Complex.exp (Complex.I * ((θ : ℂ) / 2))) =
        Complex.exp (-(Complex.I * ((θ : ℂ) / 2))) := by
      simpa using star_exp_I_real (θ / 2)
    have hc2 : (starRingEnd ℂ) (Complex.exp (-(Complex.I * ((θ : ℂ) / 2)))) =
        Complex.exp (Complex.I * ((θ : ℂ) / 2)) := by
      simpa using star_exp_neg_I_real (θ / 2)
    have hc3 : (starRingEnd ℂ) (Complex.exp (Complex.I * (θ : ℂ))) =
        Complex.exp (-(Complex.I * (θ : ℂ))) := star_exp_I_real θ
    ext i j
    fin_cases i <;> fin_cases j
    · simp [gaugeUnitary, spinorPairingMatrix, Matrix.mul_apply, Fin.sum_univ_two, conjTranspose]
      rw [hc1]
      calc Complex.exp (Complex.I * (↑θ / 2)) * ↑ξ * Complex.exp (-(Complex.I * (↑θ / 2)))
          = (Complex.exp (Complex.I * (↑θ / 2)) *
              Complex.exp (-(Complex.I * (↑θ / 2)))) * ↑ξ := by ring
        _ = Complex.exp (Complex.I * (↑θ / 2) + -(Complex.I * (↑θ / 2))) * ↑ξ := by
            rw [← Complex.exp_add]
        _ = ↑ξ := by
            have h0 : Complex.I * ((θ : ℂ) / 2) + -(Complex.I * ((θ : ℂ) / 2)) = 0 := by ring
            rw [h0, Complex.exp_zero, one_mul]
    · simp [gaugeUnitary, spinorPairingMatrix, Matrix.mul_apply, Fin.sum_univ_two, conjTranspose]
      rw [hc2]
      calc Complex.exp (Complex.I * (↑θ / 2)) * Δ * Complex.exp (Complex.I * (↑θ / 2))
          = (Complex.exp (Complex.I * (↑θ / 2)) * Complex.exp (Complex.I * (↑θ / 2))) * Δ := by ring
        _ = Complex.exp (Complex.I * (↑θ / 2) + Complex.I * (↑θ / 2)) * Δ := by
            rw [← Complex.exp_add]
        _ = Complex.exp (Complex.I * ↑θ) * Δ := by
            have : Complex.I * ((θ : ℂ) / 2) + Complex.I * ((θ : ℂ) / 2) =
              Complex.I * (θ : ℂ) := by ring
            rw [this]
    · simp [gaugeUnitary, spinorPairingMatrix, Matrix.mul_apply, Fin.sum_univ_two, conjTranspose]
      rw [hc1, hc3]
      calc Complex.exp (-(Complex.I * (↑θ / 2))) * (starRingEnd ℂ) Δ *
              Complex.exp (-(Complex.I * (↑θ / 2)))
          = (Complex.exp (-(Complex.I * (↑θ / 2))) *
              Complex.exp (-(Complex.I * (↑θ / 2)))) * (starRingEnd ℂ) Δ := by ring
        _ = Complex.exp (-(Complex.I * (↑θ / 2)) + -(Complex.I * (↑θ / 2))) *
              (starRingEnd ℂ) Δ := by rw [← Complex.exp_add]
        _ = Complex.exp (-(Complex.I * ↑θ)) * (starRingEnd ℂ) Δ := by
            have : -(Complex.I * ((θ : ℂ) / 2)) + -(Complex.I * ((θ : ℂ) / 2)) =
              -(Complex.I * (θ : ℂ)) := by ring
            rw [this]
    · simp [gaugeUnitary, spinorPairingMatrix, Matrix.mul_apply, Fin.sum_univ_two, conjTranspose]
      rw [hc2]
      calc Complex.exp (-(Complex.I * (↑θ / 2))) * ↑ξ * Complex.exp (Complex.I * (↑θ / 2))
          = (Complex.exp (-(Complex.I * (↑θ / 2))) *
              Complex.exp (Complex.I * (↑θ / 2))) * ↑ξ := by ring
        _ = Complex.exp (-(Complex.I * (↑θ / 2)) + Complex.I * (↑θ / 2)) * ↑ξ := by
            rw [← Complex.exp_add]
        _ = ↑ξ := by
            have h0 : -(Complex.I * ((θ : ℂ) / 2)) + Complex.I * ((θ : ℂ) / 2) = 0 := by ring
            rw [h0, Complex.exp_zero, one_mul]
  · rw [Complex.normSq_mul]
    have hnorm : Complex.normSq (Complex.exp (Complex.I * (θ : ℂ))) = 1 := by
      have : ‖Complex.exp (Complex.I * (θ : ℂ))‖ = 1 := by
        simp
      rw [Complex.normSq_eq_norm_sq, this, one_pow]
    rw [hnorm, one_mul]

/-- **Theorem 2B (Multi-Band Synchronized Bifurcation with Distinct Gap Magnitudes)** -/
theorem multiband_gap_synchronization :
    (∀ {K : ℕ} [NeZero K] (M : Fin K → Fin K → ℝ) (Δ : Fin K → ℝ),
      (∀ i j, 0 < M i j) → (∀ i, 0 ≤ Δ i) →
      (∀ i, Δ i = ∑ j, M i j * Δ j) →
      ((∃ i, 0 < Δ i) ↔ (∀ i, 0 < Δ i))) ∧
    (∃ (M : Fin 2 → Fin 2 → ℝ) (Δ : Fin 2 → ℝ),
      (∀ i j, 0 < M i j) ∧ (∀ i, 0 < Δ i) ∧
      (∀ i, Δ i = ∑ j, M i j * Δ j) ∧ Δ 0 = 12 ∧ Δ 1 = 6) := by
  constructor
  · intro K _ M Δ hM hΔ hEq
    constructor
    · rintro ⟨i₀, hi₀⟩ i
      rw [hEq i]
      apply Finset.sum_pos'
      · intro j _; exact mul_nonneg (hM i j).le (hΔ j)
      · exact ⟨i₀, Finset.mem_univ i₀, mul_pos (hM i i₀) hi₀⟩
    · intro hAll
      have hK : 0 < K := NeZero.pos K
      exact ⟨⟨0, hK⟩, hAll ⟨0, hK⟩⟩
  · refine ⟨fun i j => if i = 0 then (if j = 0 then 3/4 else 1/2) else (if j = 0 then 1/4 else 1/2),
      ![12, 6], ?_, ?_, ?_, rfl, rfl⟩
    · intro i j; fin_cases i <;> fin_cases j <;> norm_num
    · intro i; fin_cases i <;> norm_num
    · intro i; fin_cases i <;> simp [Fin.sum_univ_two] <;> norm_num

/-! ## Section 3: Biquadratic Competing-Order Variational Cusp & High-Field Revival -/

/-- Thermodynamic parameters for coupled primary coherence `u = |Ψ|² ≥ 0` (bifurcating at
    renormalized onset `Tc(H)`) and higher-temperature competing density-wave intensity
    `v = φ² ≥ 0` (`YBa₂Cu₃O₆.₆₇` CDW at `135 K` reversing slope at `Tc = 67 K`). -/
structure CompetingOrderParameters where
  a_sc : ℝ
  a₂ : ℝ
  β₁ : ℝ
  β₂ : ℝ
  γ : ℝ
  T_comp : ℝ
  ha_sc : 0 < a_sc
  ha₂ : 0 < a₂
  hβ₁ : 0 < β₁
  hβ₂ : 0 < β₂
  hγ : 0 < γ
  hStab : 0 < β₁ * β₂ - γ ^ 2
  /-- Strong competition criterion causing CDW intensity to drop on cooling below `Tc(H)`. -/
  hComp : a₂ * (β₁ * β₂ - γ ^ 2) < β₂ * γ * a_sc

/-- Biquadratic Landau–Ginzburg free energy parameterized around the renormalized superconducting
    transition `Tc(H)` in the presence of pre-existing CDW `v_above(T) = a₂(T_comp - T)/β₂`. -/
def competingFreeEnergy (c : CompetingOrderParameters) (Tc T : ℝ) (x : ℝ × ℝ) : ℝ :=
  -(c.a_sc * (Tc - T) + (c.γ / c.β₂) * (c.a₂ * (c.T_comp - T))) * x.1 +
  (c.β₁ / 2) * x.1 ^ 2 -
  (c.a₂ * (c.T_comp - T)) * x.2 +
  (c.β₂ / 2) * x.2 ^ 2 +
  c.γ * x.1 * x.2

/-- Equilibrium competing-order intensity above `Tc` (`Tc ≤ T ≤ T_comp`). -/
def competingIntensityAbove (c : CompetingOrderParameters) (T : ℝ) : ℝ :=
  (c.a₂ * (c.T_comp - T)) / c.β₂

/-- Equilibrium coexistence pair `(u*, v*)` below `Tc`. -/
def coexistenceMinimum (c : CompetingOrderParameters) (Tc T : ℝ) : ℝ × ℝ :=
  ((c.β₂ * c.a_sc * (Tc - T)) / (c.β₁ * c.β₂ - c.γ ^ 2),
   (c.a₂ * (c.T_comp - T)) / c.β₂ -
     (c.γ * c.a_sc * (Tc - T)) / (c.β₁ * c.β₂ - c.γ ^ 2))

/-- **Theorem 3 (Variational Competing-Order Cusp Reversal & Magnetic-Field Revival)**:
    1. For `Tc ≤ T ≤ T_comp`, `(0, v_above(T))` minimizes `competingFreeEnergy` over `[0, ∞)²`,
       and `v_above(T)` strictly **grows on cooling** (`T₁ < T₂ → v_above(T₂) < v_above(T₁)`);
    2. For `T ≤ Tc`, `(u*, v*)` minimizes `competingFreeEnergy` over all of `ℝ²`, with
       `u*(Tc, Tc) = 0`, `u*(Tc, T) > 0` for `T < Tc`, and exact continuity
       `v*(Tc, Tc) = v_above(Tc)` at the cusp;
    3. Below `Tc`, further cooling (`T₁ < T₂ ≤ Tc`) strictly **suppresses** `v*(Tc, T₁) < v*(Tc, T₂)`
       (sharp cusp reversal at `T = Tc`);
    4. At fixed `T`, suppressing `Tc₂ < Tc₁` with an applied magnetic field strictly **revives**
       `v*(Tc₁, T) < v*(Tc₂, T)`! -/
theorem competing_order_variational_cusp_and_revival (c : CompetingOrderParameters) :
    (∀ Tc T : ℝ, Tc ≤ T →
      IsMinOn (competingFreeEnergy c Tc T)
        {x : ℝ × ℝ | 0 ≤ x.1 ∧ 0 ≤ x.2} (0, competingIntensityAbove c T)) ∧
    (∀ T₁ T₂ : ℝ, T₁ < T₂ →
      competingIntensityAbove c T₂ < competingIntensityAbove c T₁) ∧
    (∀ Tc T : ℝ,
      IsMinOn (competingFreeEnergy c Tc T) univ (coexistenceMinimum c Tc T)) ∧
    (∀ Tc : ℝ,
      (coexistenceMinimum c Tc Tc).1 = 0 ∧
      (coexistenceMinimum c Tc Tc).2 = competingIntensityAbove c Tc) ∧
    (∀ Tc T₁ T₂ : ℝ, T₁ < T₂ →
      (coexistenceMinimum c Tc T₁).2 < (coexistenceMinimum c Tc T₂).2) ∧
    (∀ Tc₁ Tc₂ T : ℝ, Tc₂ < Tc₁ →
      (coexistenceMinimum c Tc₁ T).2 < (coexistenceMinimum c Tc₂ T).2) := by
  have hβ₂ne : c.β₂ ≠ 0 := c.hβ₂.ne'
  have hΔne : c.β₁ * c.β₂ - c.γ ^ 2 ≠ 0 := c.hStab.ne'
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro Tc T hTcT x hx
    rcases hx with ⟨hu, _⟩
    show competingFreeEnergy c Tc T (0, competingIntensityAbove c T) ≤ competingFreeEnergy c Tc T x
    have hdiff : competingFreeEnergy c Tc T x -
        competingFreeEnergy c Tc T (0, competingIntensityAbove c T) =
        (c.a_sc * (T - Tc)) * x.1 +
        ((c.β₁ * c.β₂ - c.γ ^ 2) / (2 * c.β₂)) * x.1 ^ 2 +
        (c.β₂ / 2) * (x.2 - (c.a₂ * (c.T_comp - T)) / c.β₂ + (c.γ / c.β₂) * x.1) ^ 2 := by
      unfold competingFreeEnergy competingIntensityAbove
      field_simp [hβ₂ne]
      ring
    have t1 : 0 ≤ (c.a_sc * (T - Tc)) * x.1 :=
      mul_nonneg (mul_nonneg c.ha_sc.le (sub_nonneg.mpr hTcT)) hu
    have t2 : 0 ≤ ((c.β₁ * c.β₂ - c.γ ^ 2) / (2 * c.β₂)) * x.1 ^ 2 :=
      mul_nonneg (div_pos c.hStab (mul_pos zero_lt_two c.hβ₂)).le (sq_nonneg _)
    have t3 : 0 ≤ (c.β₂ / 2) *
        (x.2 - (c.a₂ * (c.T_comp - T)) / c.β₂ + (c.γ / c.β₂) * x.1) ^ 2 :=
      mul_nonneg (div_pos c.hβ₂ zero_lt_two).le (sq_nonneg _)
    linarith
  · intro T₁ T₂ h12
    unfold competingIntensityAbove
    apply div_lt_div_of_pos_right _ c.hβ₂
    nlinarith [c.ha₂, h12]
  · intro Tc T x _
    show competingFreeEnergy c Tc T (coexistenceMinimum c Tc T) ≤ competingFreeEnergy c Tc T x
    set u₀ := (coexistenceMinimum c Tc T).1
    set v₀ := (coexistenceMinimum c Tc T).2
    have hu_eq : c.β₁ * u₀ + c.γ * v₀ =
        c.a_sc * (Tc - T) + (c.γ / c.β₂) * (c.a₂ * (c.T_comp - T)) := by
      dsimp [u₀, v₀, coexistenceMinimum]
      have hprod : c.β₂ * (c.β₁ * c.β₂ - c.γ ^ 2) ≠ 0 := mul_ne_zero hβ₂ne hΔne
      apply mul_right_cancel₀ hprod
      field_simp [hβ₂ne, hΔne]
      ring
    have hv_eq : c.γ * u₀ + c.β₂ * v₀ = c.a₂ * (c.T_comp - T) := by
      dsimp [u₀, v₀, coexistenceMinimum]
      have hprod : c.β₂ * (c.β₁ * c.β₂ - c.γ ^ 2) ≠ 0 := mul_ne_zero hβ₂ne hΔne
      apply mul_right_cancel₀ hprod
      field_simp [hβ₂ne, hΔne]
      ring
    have hdiff : competingFreeEnergy c Tc T x - competingFreeEnergy c Tc T (u₀, v₀) =
        ((c.β₁ * c.β₂ - c.γ ^ 2) / (2 * c.β₂)) * (x.1 - u₀) ^ 2 +
        (c.β₂ / 2) * ((x.2 - v₀) + (c.γ / c.β₂) * (x.1 - u₀)) ^ 2 := by
      unfold competingFreeEnergy
      rw [← hu_eq, ← hv_eq]
      field_simp [hβ₂ne]
      ring
    have h1 : 0 ≤ ((c.β₁ * c.β₂ - c.γ ^ 2) / (2 * c.β₂)) * (x.1 - u₀) ^ 2 :=
      mul_nonneg (div_pos c.hStab (mul_pos zero_lt_two c.hβ₂)).le (sq_nonneg _)
    have h2 : 0 ≤ (c.β₂ / 2) * ((x.2 - v₀) + (c.γ / c.β₂) * (x.1 - u₀)) ^ 2 :=
      mul_nonneg (div_pos c.hβ₂ zero_lt_two).le (sq_nonneg _)
    have hpair : (u₀, v₀) = coexistenceMinimum c Tc T := Prod.mk.eta
    rw [← hpair]
    linarith
  · intro Tc
    unfold coexistenceMinimum competingIntensityAbove
    simp
  · intro Tc T₁ T₂ h12
    unfold coexistenceMinimum
    dsimp
    have hpos_slope : 0 < (c.γ * c.a_sc) / (c.β₁ * c.β₂ - c.γ ^ 2) - c.a₂ / c.β₂ := by
      rw [div_sub_div _ _ hΔne hβ₂ne]
      apply div_pos _ (mul_pos c.hStab c.hβ₂)
      linarith [c.hComp]
    have hdiff_eq :
        ((c.a₂ * (c.T_comp - T₂)) / c.β₂ - (c.γ * c.a_sc * (Tc - T₂)) / (c.β₁ * c.β₂ - c.γ ^ 2)) -
        ((c.a₂ * (c.T_comp - T₁)) / c.β₂ - (c.γ * c.a_sc * (Tc - T₁)) / (c.β₁ * c.β₂ - c.γ ^ 2)) =
        ((c.γ * c.a_sc) / (c.β₁ * c.β₂ - c.γ ^ 2) - c.a₂ / c.β₂) * (T₂ - T₁) := by
      ring
    have hTdiff : 0 < T₂ - T₁ := sub_pos.mpr h12
    have hprod_pos : 0 < ((c.γ * c.a_sc) / (c.β₁ * c.β₂ - c.γ ^ 2) - c.a₂ / c.β₂) * (T₂ - T₁) :=
      mul_pos hpos_slope hTdiff
    linarith
  · intro Tc₁ Tc₂ T hTc
    unfold coexistenceMinimum
    dsimp
    have hlt : (c.γ * c.a_sc * (Tc₂ - T)) / (c.β₁ * c.β₂ - c.γ ^ 2) <
        (c.γ * c.a_sc * (Tc₁ - T)) / (c.β₁ * c.β₂ - c.γ ^ 2) := by
      apply div_lt_div_of_pos_right _ c.hStab
      have hga : 0 < c.γ * c.a_sc := mul_pos c.hγ c.ha_sc
      have : Tc₂ - T < Tc₁ - T := by linarith
      exact mul_lt_mul_of_pos_left this hga
    linarith

/-! ## Section 4: Resistor-Network Percolation Equivalence & Observation Functor Lattice -/

structure SpatialSpecimen (n : ℕ) where
  μ : Fin (n + 1) → ℝ
  hμ : ∀ i, 0 < μ i
  paths : Finset (Finset (Fin (n + 1)))
  hpaths_nonempty : paths.Nonempty
  hpath_cells : ∀ p ∈ paths, p.Nonempty

def obsSeries {n : ℕ} (_S : SpatialSpecimen n) (τ : Fin (n + 1) → ℝ) : ℝ :=
  Finset.univ.inf' Finset.univ_nonempty τ

def obsPercolation {n : ℕ} (S : SpatialSpecimen n) (τ : Fin (n + 1) → ℝ) : ℝ :=
  S.paths.sup' S.hpaths_nonempty (fun p =>
    if hp : p.Nonempty then p.inf' hp τ else obsSeries S τ)

def obsBulk {n : ℕ} (S : SpatialSpecimen n) (τ : Fin (n + 1) → ℝ) : ℝ :=
  (∑ i : Fin (n + 1), S.μ i * τ i) / (∑ i : Fin (n + 1), S.μ i)

def obsOnset {n : ℕ} (_S : SpatialSpecimen n) (τ : Fin (n + 1) → ℝ) : ℝ :=
  Finset.univ.sup' Finset.univ_nonempty τ

/-- **Theorem 4A (Resistor-Network Zero-Resistance Equivalence)** -/
theorem zero_resistance_path_iff_percolation {n : ℕ} (S : SpatialSpecimen n)
    (τ : Fin (n + 1) → ℝ) (r : Fin (n + 1) → ℝ → ℝ)
    (hr_nonneg : ∀ i T, 0 ≤ r i T)
    (hr_zero : ∀ i T, r i T = 0 ↔ T ≤ τ i) (T : ℝ) :
    (∃ p ∈ S.paths, ∑ i ∈ p, r i T = 0) ↔ T ≤ obsPercolation S τ := by
  unfold obsPercolation
  rw [Finset.le_sup'_iff]
  refine ⟨?_, ?_⟩
  · rintro ⟨p, hp, hsum⟩
    have hne : p.Nonempty := S.hpath_cells p hp
    refine ⟨p, hp, ?_⟩
    simp only [hne, ↓reduceDIte, Finset.le_inf'_iff]
    intro i hi
    have hri0 : r i T = 0 :=
      (Finset.sum_eq_zero_iff_of_nonneg (fun j _ => hr_nonneg j T)).mp hsum i hi
    exact (hr_zero i T).mp hri0
  · rintro ⟨p, hp, hle⟩
    have hne : p.Nonempty := S.hpath_cells p hp
    simp only [hne, ↓reduceDIte, Finset.le_inf'_iff] at hle
    refine ⟨p, hp, ?_⟩
    apply Finset.sum_eq_zero
    intro i hi
    exact (hr_zero i T).mpr (hle i hi)

/-- **Theorem 4B (Universal Modality Sandwich & Homogeneous Collapse)** -/
theorem universal_modality_lattice {n : ℕ} (S : SpatialSpecimen n)
    (τ τ_amp : Fin (n + 1) → ℝ) (h_amp : ∀ i, τ i ≤ τ_amp i) :
    obsSeries S τ ≤ obsPercolation S τ ∧
    obsPercolation S τ ≤ obsOnset S τ ∧
    obsSeries S τ ≤ obsBulk S τ ∧
    obsBulk S τ ≤ obsOnset S τ ∧
    obsOnset S τ ≤ obsOnset S τ_amp ∧
    ((∀ i j, τ i = τ j) →
      obsSeries S τ = obsPercolation S τ ∧
      obsPercolation S τ = obsBulk S τ ∧
      obsBulk S τ = obsOnset S τ) := by
  have hW : 0 < ∑ i : Fin (n + 1), S.μ i :=
    Finset.sum_pos (fun i _ => S.hμ i) Finset.univ_nonempty
  have hSer_le_Perc : obsSeries S τ ≤ obsPercolation S τ := by
    rcases S.hpaths_nonempty with ⟨p₀, hp₀⟩
    have hne := S.hpath_cells p₀ hp₀
    have h1 : obsSeries S τ ≤ p₀.inf' hne τ := by
      rw [Finset.le_inf'_iff]
      intro i _
      exact Finset.inf'_le τ (Finset.mem_univ i)
    have h2 : (if hp : p₀.Nonempty then p₀.inf' hp τ else obsSeries S τ) ≤ obsPercolation S τ :=
      Finset.le_sup' (fun p => if hp : p.Nonempty then p.inf' hp τ else obsSeries S τ) hp₀
    simp only [hne, ↓reduceDIte] at h2
    exact le_trans h1 h2
  have hPerc_le_Ons : obsPercolation S τ ≤ obsOnset S τ := by
    unfold obsPercolation
    rw [Finset.sup'_le_iff]
    intro p hp
    have hne := S.hpath_cells p hp
    simp only [hne, ↓reduceDIte]
    rcases hne with ⟨i₀, hi₀⟩
    exact le_trans (Finset.inf'_le τ hi₀) (Finset.le_sup' τ (Finset.mem_univ i₀))
  have hSer_le_Bulk : obsSeries S τ ≤ obsBulk S τ := by
    unfold obsBulk
    rw [le_div_iff₀ hW]
    calc obsSeries S τ * ∑ i : Fin (n + 1), S.μ i
        = ∑ i : Fin (n + 1), S.μ i * obsSeries S τ := by
            rw [Finset.mul_sum]
            exact Finset.sum_congr rfl (fun i _ => mul_comm _ _)
      _ ≤ ∑ i : Fin (n + 1), S.μ i * τ i := by
            apply Finset.sum_le_sum
            intro i _
            exact mul_le_mul_of_nonneg_left (Finset.inf'_le τ (Finset.mem_univ i)) (S.hμ i).le
  have hBulk_le_Ons : obsBulk S τ ≤ obsOnset S τ := by
    unfold obsBulk
    rw [div_le_iff₀ hW]
    calc (∑ i : Fin (n + 1), S.μ i * τ i)
        ≤ ∑ i : Fin (n + 1), S.μ i * obsOnset S τ := by
            apply Finset.sum_le_sum
            intro i _
            exact mul_le_mul_of_nonneg_left (Finset.le_sup' τ (Finset.mem_univ i)) (S.hμ i).le
      _ = obsOnset S τ * ∑ i : Fin (n + 1), S.μ i := by
            rw [Finset.mul_sum]
            exact Finset.sum_congr rfl (fun i _ => mul_comm _ _)
  have hOns_le_Amp : obsOnset S τ ≤ obsOnset S τ_amp := by
    unfold obsOnset
    rw [Finset.sup'_le_iff]
    intro i _
    exact le_trans (h_amp i) (Finset.le_sup' τ_amp (Finset.mem_univ i))
  refine ⟨hSer_le_Perc, hPerc_le_Ons, hSer_le_Bulk, hBulk_le_Ons, hOns_le_Amp, ?_⟩
  intro hUnif
  have hEq : obsSeries S τ = obsOnset S τ := by
    apply le_antisymm (le_trans hSer_le_Perc hPerc_le_Ons)
    unfold obsOnset obsSeries
    rw [Finset.sup'_le_iff]
    intro i _
    rw [Finset.le_inf'_iff]
    intro j _
    exact (hUnif i j).le
  exact ⟨by linarith, by linarith, by linarith⟩

/-! ## Section 5: Filamentary Illusion, Rank-Order Reversal & Contact Permutation -/

/-- **Theorem 5A (Measure-Zero Filamentary Zero-Resistance Illusion)** -/
theorem filamentary_zero_resistance_illusion (T_low T_high ε : ℝ)
    (hT : T_low < T_high) (hε : 0 < ε) :
    ∃ (S : SpatialSpecimen 1) (τ : Fin 2 → ℝ),
      obsPercolation S τ = T_high ∧
      obsSeries S τ = T_low ∧
      obsBulk S τ < T_low + ε := by
  let M : ℝ := (2 * (T_high - T_low)) / ε
  have hM : 0 < M := div_pos (by linarith) hε
  let S : SpatialSpecimen 1 := {
    μ := ![1, M]
    hμ := fun i => by fin_cases i <;> simp [hM]
    paths := {({0} : Finset (Fin 2))}
    hpaths_nonempty := Finset.singleton_nonempty _
    hpath_cells := fun p hp => by
      rw [Finset.mem_singleton] at hp; subst hp; exact Finset.singleton_nonempty 0
  }
  let τ : Fin 2 → ℝ := ![T_high, T_low]
  refine ⟨S, τ, ?_, ?_, ?_⟩
  · unfold obsPercolation
    simp [S, τ]
  · unfold obsSeries
    apply le_antisymm
    · exact Finset.inf'_le τ (Finset.mem_univ 1)
    · rw [Finset.le_inf'_iff]
      intro i _; fin_cases i <;> simp [τ, hT.le]
  · unfold obsBulk
    simp [S, τ, Fin.sum_univ_two]
    have hden : 0 < 1 + M := by linarith
    rw [div_lt_iff₀ hden]
    have hMeq : M * ε = 2 * (T_high - T_low) := by
      dsimp [M]; field_simp [hε.ne']
    nlinarith

/-- **Theorem 5B (Rank-Order Reversal & No-Scalar-Ranking Obstruction)** -/
theorem rank_order_reversal_and_no_scalar_score :
    ∃ (S : SpatialSpecimen 1) (τ₁ τ₂ : Fin 2 → ℝ),
      obsOnset S τ₁ = 63 ∧ obsPercolation S τ₁ = 30 ∧
      obsOnset S τ₂ = 56 ∧ obsPercolation S τ₂ = 37 ∧
      obsOnset S τ₂ < obsOnset S τ₁ ∧
      obsPercolation S τ₁ < obsPercolation S τ₂ ∧
      ¬ ∃ (f : (Fin 2 → ℝ) → ℝ) (g_on g_perc : ℝ → ℝ),
          Monotone g_on ∧ Monotone g_perc ∧
          (∀ τ, obsOnset S τ = g_on (f τ)) ∧
          (∀ τ, obsPercolation S τ = g_perc (f τ)) := by
  let S : SpatialSpecimen 1 := {
    μ := ![1, 1]
    hμ := fun i => by fin_cases i <;> norm_num
    paths := {({0, 1} : Finset (Fin 2))}
    hpaths_nonempty := Finset.singleton_nonempty _
    hpath_cells := fun p hp => by
      rw [Finset.mem_singleton] at hp; subst hp; exact ⟨0, by simp⟩
  }
  let τ₁ : Fin 2 → ℝ := ![63, 30]
  let τ₂ : Fin 2 → ℝ := ![56, 37]
  have hon₁ : obsOnset S τ₁ = 63 := by
    unfold obsOnset
    apply le_antisymm
    · rw [Finset.sup'_le_iff]
      intro i _; fin_cases i
      · simp [τ₁]
      · simp [τ₁]; norm_num
    · exact Finset.le_sup' τ₁ (Finset.mem_univ (0 : Fin 2))
  have hp₁ : obsPercolation S τ₁ = 30 := by
    unfold obsPercolation; simp [S, τ₁]; norm_num
  have hon₂ : obsOnset S τ₂ = 56 := by
    unfold obsOnset
    apply le_antisymm
    · rw [Finset.sup'_le_iff]
      intro i _; fin_cases i
      · simp [τ₂]
      · simp [τ₂]; norm_num
    · exact Finset.le_sup' τ₂ (Finset.mem_univ (0 : Fin 2))
  have hp₂ : obsPercolation S τ₂ = 37 := by
    unfold obsPercolation; simp [S, τ₂]; norm_num
  refine ⟨S, τ₁, τ₂, hon₁, hp₁, hon₂, hp₂, by linarith, by linarith, ?_⟩
  rintro ⟨f, g_on, g_perc, hmon_on, hmon_perc, h_on_eq, h_perc_eq⟩
  rcases le_total (f τ₁) (f τ₂) with h12 | h21
  · have := hmon_on h12
    rw [← h_on_eq τ₁, ← h_on_eq τ₂, hon₁, hon₂] at this
    linarith
  · have := hmon_perc h21
    rw [← h_perc_eq τ₂, ← h_perc_eq τ₁, hp₁, hp₂] at this
    linarith

/-- **Theorem 5C (Fixed-Specimen Contact-Permutation Non-Invariance)** -/
theorem contact_permutation_shift_on_fixed_specimen :
    ∃ (S_A S_B : SpatialSpecimen 1) (τ : Fin 2 → ℝ),
      S_A.μ = S_B.μ ∧
      obsBulk S_A τ = obsBulk S_B τ ∧
      obsOnset S_A τ = obsOnset S_B τ ∧
      obsPercolation S_A τ = 244 ∧
      obsPercolation S_B τ = 220 := by
  let S_A : SpatialSpecimen 1 := {
    μ := ![1, 1]
    hμ := fun i => by fin_cases i <;> norm_num
    paths := {({0} : Finset (Fin 2))}
    hpaths_nonempty := Finset.singleton_nonempty _
    hpath_cells := fun p hp => by
      rw [Finset.mem_singleton] at hp; subst hp; exact Finset.singleton_nonempty 0
  }
  let S_B : SpatialSpecimen 1 := {
    μ := ![1, 1]
    hμ := fun i => by fin_cases i <;> norm_num
    paths := {({0, 1} : Finset (Fin 2))}
    hpaths_nonempty := Finset.singleton_nonempty _
    hpath_cells := fun p hp => by
      rw [Finset.mem_singleton] at hp; subst hp; exact ⟨0, by simp⟩
  }
  let τ : Fin 2 → ℝ := ![244, 220]
  refine ⟨S_A, S_B, τ, rfl, rfl, rfl, ?_, ?_⟩
  · unfold obsPercolation; simp [S_A, τ]
  · unfold obsPercolation; simp [S_B, τ]; norm_num

/-! ## Section 6: Non-Commutative Protocol Semigroup: ZFC/FC & Pressure-Quench Metastability -/

structure MagneticMemoryState where
  appliedField : ℝ
  trappedFlux : ℝ
  pinning : ℝ
deriving DecidableEq

def opCool (k : ℝ) (s : MagneticMemoryState) : MagneticMemoryState :=
  { s with pinning := k, trappedFlux := k * s.appliedField }

def opField (H : ℝ) (s : MagneticMemoryState) : MagneticMemoryState :=
  { s with appliedField := H }

def thermalRelaxStep (mobility η_eq η : ℝ) : ℝ :=
  η + mobility * (η_eq - η)

/-- **Theorem 6 (Non-Commutative Protocol Semigroup & Cryogenic Pressure-Quench Trapping)** -/
theorem protocol_noncommutativity_and_pressure_quench :
    (∀ k H : ℝ,
      let s₀ : MagneticMemoryState := ⟨0, 0, 0⟩
      (opField H (opCool k s₀) = opCool k (opField H s₀) ↔ k = 0 ∨ H = 0)) ∧
    (∀ η_P m_room : ℝ, 0 < η_P → 0 < m_room → m_room < 1 →
      let η_loaded := thermalRelaxStep 1 η_P 0
      let η_cryo_quench := thermalRelaxStep 0 0 η_loaded
      let η_warm_release := thermalRelaxStep 1 0 η_loaded
      let η_room_annealed := thermalRelaxStep m_room 0 η_cryo_quench
      η_cryo_quench = η_P ∧
      η_warm_release = 0 ∧
      0 < η_room_annealed ∧
      η_room_annealed < η_cryo_quench) := by
  constructor
  · intro k H s₀
    simp [s₀, opField, opCool, eq_comm]
  · intro η_P m_room hη hm0 hm1
    dsimp [thermalRelaxStep]
    refine ⟨by ring, by ring, ?_, ?_⟩
    · nlinarith
    · nlinarith

/-! ## Section 7: ℤ₂ Gauge Cohomology & Frustrated Ring Half-Flux Spontaneous Symmetry Breaking -/

def quadrupolarWavefunction (Δ₀ α θ : ℝ) : ℝ :=
  Δ₀ * Real.cos (2 * (θ - α))

def twoPiRingEnergy (J φ θ : ℝ) : ℝ :=
  J * ((1 + Real.cos θ) + (1 + Real.cos (φ - θ)))

def threePiRingEnergy (J φ θ₁ θ₂ : ℝ) : ℝ :=
  J * ((1 + Real.cos θ₁) + (1 + Real.cos (θ₂ - θ₁)) + (1 + Real.cos (φ - θ₂)))

def loopHolonomy (J : List ℝ) : ℝ :=
  (J.map fun x => if 0 ≤ x then (1 : ℝ) else -1).prod

def gapModuli (J : List ℝ) : List ℝ :=
  J.map abs

/-- **Theorem 7 (Continuum Tricrystal Half-Flux Theorem & Spectroscopic Holonomy Erasure)** -/
theorem tricrystal_half_flux_and_holonomy_erasure (J Δ₀ : ℝ) (hJ : 0 < J) (hΔ : 0 < Δ₀) :
    (∀ α θ : ℝ, quadrupolarWavefunction Δ₀ α (θ + Real.pi / 2) =
      -quadrupolarWavefunction Δ₀ α θ) ∧
    (twoPiRingEnergy J 0 Real.pi = 0 ∧
      ∀ θ : ℝ, twoPiRingEnergy J Real.pi θ = 2 * J) ∧
    (threePiRingEnergy J Real.pi Real.pi 0 = 0 ∧
      threePiRingEnergy J (-Real.pi) (-Real.pi) 0 = 0 ∧
      ∀ θ₁ θ₂ : ℝ, (3 / 2) * J ≤ threePiRingEnergy J 0 θ₁ θ₂) ∧
    (¬ ∃ Φ_spec : List ℝ → ℝ, ∀ L : List ℝ, loopHolonomy L = Φ_spec (gapModuli L)) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro α θ
    unfold quadrupolarWavefunction
    have harg : 2 * (θ + Real.pi / 2 - α) = 2 * (θ - α) + Real.pi := by ring
    rw [harg, Real.cos_add_pi]
    ring
  · constructor
    · unfold twoPiRingEnergy
      simp [Real.cos_pi]
    · intro θ
      unfold twoPiRingEnergy
      rw [Real.cos_pi_sub]
      ring
  · refine ⟨?_, ?_, ?_⟩
    · unfold threePiRingEnergy
      simp [Real.cos_pi]
    · unfold threePiRingEnergy
      have hcp : Real.cos (-Real.pi) = -1 := by rw [Real.cos_neg, Real.cos_pi]
      have h0 : -Real.pi - 0 = -Real.pi := by ring
      have h1 : (0 : ℝ) - (-Real.pi) = Real.pi := by ring
      rw [h0, h1, hcp, Real.cos_pi]
      ring
    · intro θ₁ θ₂
      unfold threePiRingEnergy
      set a := θ₁
      set b := θ₂ - θ₁
      have hθ₂ : Real.cos (0 - θ₂) = Real.cos (a + b) := by
        have : 0 - θ₂ = -(a + b) := by dsimp [a, b]; ring
        rw [this, Real.cos_neg]
      rw [hθ₂]
      have htrig : 3 + Real.cos a + Real.cos b + Real.cos (a + b) =
          (3 : ℝ) / 2 + (1 / 2) * (Real.cos a + Real.cos b + 1) ^ 2 +
          (1 / 2) * (Real.sin a - Real.sin b) ^ 2 := by
        have ha : Real.cos a ^ 2 + Real.sin a ^ 2 = 1 := Real.cos_sq_add_sin_sq a
        have hb : Real.cos b ^ 2 + Real.sin b ^ 2 = 1 := Real.cos_sq_add_sin_sq b
        rw [Real.cos_add]
        linear_combination -(1 / 2) * ha - (1 / 2) * hb
      have hsum_eq : (1 + Real.cos a) + (1 + Real.cos b) + (1 + Real.cos (a + b)) =
          3 + Real.cos a + Real.cos b + Real.cos (a + b) := by ring
      rw [hsum_eq, htrig]
      have hsq1 : 0 ≤ (Real.cos a + Real.cos b + 1) ^ 2 := sq_nonneg _
      have hsq2 : 0 ≤ (Real.sin a - Real.sin b) ^ 2 := sq_nonneg _
      nlinarith
  · rintro ⟨Φ_spec, hΦ⟩
    let L_d : List ℝ := [-Δ₀, -Δ₀, -Δ₀]
    let L_s : List ℝ := [Δ₀, Δ₀, Δ₀]
    have hneg : ¬ (0 ≤ -Δ₀) := by linarith
    have hpos : 0 ≤ Δ₀ := hΔ.le
    have hmod : gapModuli L_d = gapModuli L_s := by
      simp [gapModuli, L_d, L_s, abs_of_pos hΔ]
    have hd : loopHolonomy L_d = -1 := by simp [loopHolonomy, L_d, hneg]
    have hs : loopHolonomy L_s = 1 := by simp [loopHolonomy, L_s, hpos]
    have heq : loopHolonomy L_d = loopHolonomy L_s := by rw [hΦ L_d, hΦ L_s, hmod]
    linarith

/-! ## Section 8: Driven Ultrafast Transient vs. Stationary Thermodynamic Phase Separation -/

def ultrafastTransient (ΔB₀ Γ t : ℝ) : ℝ :=
  ΔB₀ * Real.exp (-Γ * t)

def transientTimeAverage (ΔB₀ Γ T_win : ℝ) : ℝ :=
  (ΔB₀ / (Γ * T_win)) * (1 - Real.exp (-Γ * T_win))

/-- **Theorem 8 (Driven Ultrafast Transient Impulse-Decay Separation Theorem)** -/
theorem driven_transient_vs_stationary_separation (ΔB₀ Γ : ℝ)
    (hB : 0 < ΔB₀) (hΓ : 0 < Γ) :
    (∀ t : ℝ, HasDerivAt (ultrafastTransient ΔB₀ Γ) (-Γ * ultrafastTransient ΔB₀ Γ t) t) ∧
    (∀ T_win : ℝ, HasDerivAt (fun τ => (ΔB₀ / Γ) * (1 - Real.exp (-Γ * τ)))
      (ultrafastTransient ΔB₀ Γ T_win) T_win) ∧
    (∀ t : ℝ, 0 < ultrafastTransient ΔB₀ Γ t) ∧
    Tendsto (ultrafastTransient ΔB₀ Γ) atTop (𝓝 0) ∧
    Tendsto (transientTimeAverage ΔB₀ Γ) atTop (𝓝 0) := by
  have hlin : Tendsto (fun t : ℝ => -Γ * t) atTop atBot := by
    have hpos : Tendsto (fun t : ℝ => Γ * t) atTop atTop :=
      Tendsto.const_mul_atTop hΓ tendsto_id
    have hneg : Tendsto (fun t : ℝ => -(Γ * t)) atTop atBot :=
      tendsto_neg_atTop_atBot.comp hpos
    exact hneg.congr (fun t => by ring)
  have hexp : Tendsto (fun t : ℝ => Real.exp (-Γ * t)) atTop (𝓝 0) :=
    Real.tendsto_exp_atBot.comp hlin
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro t
    unfold ultrafastTransient
    have h1 : HasDerivAt (fun x : ℝ => -Γ * x) (-Γ) t := by
      simpa using (hasDerivAt_id t).const_mul (-Γ)
    have h2 : HasDerivAt (fun x : ℝ => Real.exp (-Γ * x)) (Real.exp (-Γ * t) * (-Γ)) t :=
      h1.exp
    have h3 := h2.const_mul ΔB₀
    have hderiv_eq : ΔB₀ * (Real.exp (-Γ * t) * -Γ) = -Γ * (ΔB₀ * Real.exp (-Γ * t)) := by ring
    rw [hderiv_eq] at h3
    exact h3
  · intro T_win
    unfold ultrafastTransient
    have h1 : HasDerivAt (fun x : ℝ => -Γ * x) (-Γ) T_win := by
      simpa using (hasDerivAt_id T_win).const_mul (-Γ)
    have h2 : HasDerivAt (fun x : ℝ => 1 - Real.exp (-Γ * x))
        (-(Real.exp (-Γ * T_win) * (-Γ))) T_win :=
      HasDerivAt.const_sub (1 : ℝ) h1.exp
    have h3 := h2.const_mul (ΔB₀ / Γ)
    have hderiv_eq : (ΔB₀ / Γ) * -(Real.exp (-Γ * T_win) * -Γ) =
        ΔB₀ * Real.exp (-Γ * T_win) := by
      field_simp [hΓ.ne']
    rw [hderiv_eq] at h3
    exact h3
  · intro t
    unfold ultrafastTransient
    exact mul_pos hB (Real.exp_pos _)
  · unfold ultrafastTransient
    simpa using hexp.const_mul ΔB₀
  · unfold transientTimeAverage
    have h1 : Tendsto (fun T_win : ℝ => 1 - Real.exp (-Γ * T_win)) atTop (𝓝 (1 - 0)) :=
      tendsto_const_nhds.sub hexp
    have h2 : Tendsto (fun T_win : ℝ => ΔB₀ / (Γ * T_win)) atTop (𝓝 0) :=
      tendsto_const_nhds.div_atTop (Tendsto.const_mul_atTop hΓ tendsto_id)
    simpa using h2.mul h1

end ObservationFiberedTransitionTheory

#print axioms ObservationFiberedTransitionTheory.stationary_balance_iff_and_ceiling
#print axioms ObservationFiberedTransitionTheory.baric_activation_and_bulk_coincidence
#print axioms ObservationFiberedTransitionTheory.stiffness_linearity_and_strict_curvatures
#print axioms ObservationFiberedTransitionTheory.fibered_vs_confounded_isotope_shift
#print axioms ObservationFiberedTransitionTheory.spinor_gap_and_phase_blindness
#print axioms ObservationFiberedTransitionTheory.multiband_gap_synchronization
#print axioms ObservationFiberedTransitionTheory.competing_order_variational_cusp_and_revival
#print axioms ObservationFiberedTransitionTheory.zero_resistance_path_iff_percolation
#print axioms ObservationFiberedTransitionTheory.universal_modality_lattice
#print axioms ObservationFiberedTransitionTheory.filamentary_zero_resistance_illusion
#print axioms ObservationFiberedTransitionTheory.rank_order_reversal_and_no_scalar_score
#print axioms ObservationFiberedTransitionTheory.contact_permutation_shift_on_fixed_specimen
#print axioms ObservationFiberedTransitionTheory.protocol_noncommutativity_and_pressure_quench
#print axioms ObservationFiberedTransitionTheory.tricrystal_half_flux_and_holonomy_erasure
#print axioms ObservationFiberedTransitionTheory.driven_transient_vs_stationary_separation
