import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace SciDiscovery.Theories.CategoricalHallMinimalQuotient

namespace LockedSpec

/-!
Target e1c91161b45b09c3aa56162af05fce4461806d24cb6ca7d5a862a04951fec212.
A layer has signed curvature labels +C and −C at energies −Δ and +Δ. The
input is x = exp(βΔ) − 1. Conductances below are in units of e²/h. Stacks
are independent layers; spectral reconstruction concerns finite atomic data.
-/

open scoped BigOperators

structure LockedParameters where
  beta : ℝ
  beta_pos : 0 < beta
  z_m : ℝ
  z_m_pos : 0 < z_m

abbrev P1_anon_algebraic_m1_Structure := LockedParameters

/-- Grand-canonical marginal balances; no solution curve is specified. -/
def LockedMechanismPostulate (p : LockedParameters) (x y : ℝ) : Prop :=
  ∃ (l b : ℝ),
    ((0 : ℝ) ≤ l ∧ l ≤ (1 : ℝ)) ∧
    ((0 : ℝ) ≤ b ∧ b ≤ (1 : ℝ)) ∧
    (l * (p.z_m * (x + (1 : ℝ)) + (1 : ℝ)) = p.z_m * (x + (1 : ℝ))) ∧
    (b * (x + p.z_m + (1 : ℝ)) = p.z_m) ∧
    (y = l - b)

structure ObservablePhenomenon (p : LockedParameters) (q : ℝ → ℝ) : Prop where
  zero_at_origin : q 0 = 0 ∧ Filter.Tendsto q (nhdsWithin 0 (Set.Ioi 0)) (nhds 0)
  unit_topological_saturation : Filter.Tendsto q Filter.atTop (nhds 1)
  strict_mono_domain : StrictMonoOn q (Set.Ici 0)
  bounded_unit_interval : ∀ x ≥ 0, 0 ≤ q x ∧ q x < 1
  linear_onset_slope : Filter.Tendsto (fun x => q x / x) (nhdsWithin 0 (Set.Ioi 0))
    (nhds (2 * p.z_m / ((1 + p.z_m) ^ 2)))
  midgap_benchmarks : p.z_m = 1 → q 1 = 1 / 3 ∧ q 3 = 3 / 5
  detuning_suppression : p.z_m ≠ 1 → ∀ x > 0, q x < x / (2 + x)

structure Layer where
  chern : ℤ
  gap : ℝ
  h_gap : 0 < gap

abbrev Stack := Multiset Layer

noncomputable def fermi (beta mu e : ℝ) : ℝ := 1 / (1 + Real.exp (beta * (e - mu)))

/-- Finite Stieltjes pairing for flat independent layers. The squared transition
energy u is (2Δ)² and the signed atom at u has mass u times the dc coefficient. -/
noncomputable def regulatedResponse (Y : LockedParameters → ℝ → ℝ)
    (p : LockedParameters) (r : ℝ) (S : Stack) : ℝ :=
  (S.map (fun L =>
    let u := (2 * L.gap) ^ 2
    ((L.chern : ℝ) * Y p (Real.exp (p.beta * L.gap) - 1)) * u / (u + r))).sum

/-- Both obstructions compare the very same additive family used for singletons. -/
structure StackingLaws (Y : LockedParameters → ℝ → ℝ)
    (stackChar : LockedParameters → (Multiset Layer →+ ℝ)) : Prop where
  singleton : ∀ p (L : Layer), stackChar p {L} =
    (L.chern : ℝ) * Y p (Real.exp (p.beta * L.gap) - 1)
  additivity : ∀ p S₁ S₂, stackChar p (S₁ + S₂) = stackChar p S₁ + stackChar p S₂
  unit : ∀ p, stackChar p 0 = 0
  permutation : ∀ p (a b : List Layer), a.Perm b → stackChar p (a : Stack) = stackChar p (b : Stack)
  /-- The signed band-energy measure assigns +C to −Δ and −C to +Δ per layer. -/
  energy_measure_pairing : ∀ p mu, p.z_m = Real.exp (p.beta * mu) → ∀ S : Stack,
    stackChar p S = (S.map (fun L => (L.chern : ℝ) *
      (fermi p.beta mu (-L.gap) - fermi p.beta mu L.gap))).sum
  regulated_dc : ∀ p S, regulatedResponse Y p 0 S = stackChar p S
  regulated_additivity : ∀ p (r : ℝ), 0 < r → ∀ S₁ S₂,
    regulatedResponse Y p r (S₁ + S₂) = regulatedResponse Y p r S₁ + regulatedResponse Y p r S₂
  gap_forgetting_witness : ∀ p, p.z_m = 1 → ∃ L₁ L₂ : Layer,
    let S₁ : Stack := {L₁}
    let S₂ : Stack := {L₂}
    S₁.map Layer.chern = {1} ∧ S₂.map Layer.chern = {1} ∧
      stackChar p S₁ = 1 / 3 ∧ stackChar p S₂ = 3 / 5
  no_gap_forgetting : ∀ p, p.z_m = 1 →
    ¬ ∃ F : Multiset ℤ → ℝ, ∀ S : Stack, stackChar p S = F (S.map Layer.chern)
  /-- At each fixed β, a single midgap scalar is insufficient for detuned transport.
  This does not identify the stacks' midgap curves as β varies. -/
  detuned_separation : ∀ p₁ p₂ : LockedParameters,
    p₁.beta = p₂.beta → p₁.z_m = 1 → p₂.z_m = 2 → ∃ S_A S_B : Stack,
      stackChar p₁ S_A = 3 / 5 ∧ stackChar p₁ S_B = 3 / 5 ∧ stackChar p₂ S_A ≠ stackChar p₂ S_B
  no_midgap_factor : ∀ p₁ p₂ : LockedParameters,
    p₁.beta = p₂.beta → p₁.z_m = 1 → p₂.z_m = 2 →
      ¬ ∃ F : ℝ → ℝ, ∀ S : Stack, stackChar p₂ S = F (stackChar p₁ S)

abbrev ProbeMatrix := Matrix (Fin 2) (Fin 2) ℂ

noncomputable def covDeriv (A dH H : ProbeMatrix) : ProbeMatrix := dH - (A * H - H * A)

/-- Scalar polar-holonomy comparison profile, not the Kubo observable. -/
noncomputable def uhl (x : ℝ) : ℝ := x ^ 2 / (x ^ 2 + 2 * x + 2)

structure StructuralPhenomenon (Y : LockedParameters → ℝ → ℝ) : Prop where
  stacking : ∃ stackChar : LockedParameters → (Multiset Layer →+ ℝ), StackingLaws Y stackChar
  frame_covariance : ∀ H W dH dW : ProbeMatrix,
    W * Matrix.conjTranspose W = 1 →
    dW * Matrix.conjTranspose W + W * Matrix.conjTranspose dW = 0 →
    let H' := W * H * Matrix.conjTranspose W
    let dH' := dW * H * Matrix.conjTranspose W + W * dH * Matrix.conjTranspose W +
      W * H * Matrix.conjTranspose dW
    let A := dW * Matrix.conjTranspose W
    dH' = W * dH * Matrix.conjTranspose W + (A * H' - H' * A) ∧
      covDeriv A dH' H' = W * dH * Matrix.conjTranspose W
  anomalous_defect : ∃ H W dW : ProbeMatrix,
    Matrix.conjTranspose H = H ∧
    (W * Matrix.conjTranspose W = 1 ∧ Matrix.conjTranspose W * W = 1) ∧
    dW * Matrix.conjTranspose W + W * Matrix.conjTranspose dW = 0 ∧
    let A := dW * Matrix.conjTranspose W
    let H' := W * H * Matrix.conjTranspose W
    A * H' - H' * A ≠ 0
  /-- Simultaneous transport of a state and probe preserves their trace pairing. -/
  trace_covariance : ∀ ρ J W : ProbeMatrix, Matrix.conjTranspose W * W = 1 →
    Matrix.trace ((W * ρ * Matrix.conjTranspose W) * (W * J * Matrix.conjTranspose W)) =
      Matrix.trace (ρ * J)
  /-- Quantify over the two microscopic occupations, not just their difference. -/
  kms_defects : ∀ (p : LockedParameters) (x l b : ℝ), 0 ≤ x →
    l * (p.z_m * (x + 1) + 1) = p.z_m * (x + 1) → b * (x + p.z_m + 1) = p.z_m →
    (0 < l * (1 - l) ∧ 0 < b * (1 - b)) ∧
    (p.z_m = 1 → x = 1 → l ^ 3 - b ^ 3 = 7 / 27 ∧ l ^ 3 - b ^ 3 ≠ l - b)
  polar_onset : Filter.Tendsto (fun x => uhl x / x) (nhdsWithin 0 (Set.Ioi 0)) (nhds 0)
  /-- Equality of regulator sweeps determines weights on their common finite support. -/
  stieltjes_injective : ∀ (S : Finset ℝ) (w₁ w₂ : ℝ → ℝ), (∀ u ∈ S, 0 < u) →
    (∀ r : ℝ, 0 < r → (∑ u ∈ S, w₁ u / (u + r)) = (∑ u ∈ S, w₂ u / (u + r))) →
    ∀ u ∈ S, w₁ u = w₂ u
  fermi_sweep_injective : ∀ (beta : ℝ), 0 < beta → ∀ (E : Finset ℝ) (ν₁ ν₂ : ℝ → ℝ),
    (∀ mu : ℝ, (∑ e ∈ E, ν₁ e / (1 + Real.exp (beta * (e - mu)))) =
               (∑ e ∈ E, ν₂ e / (1 + Real.exp (beta * (e - mu))))) →
    ∀ e ∈ E, ν₁ e = ν₂ e

/-- One two-parameter family serves the unique states, duality, and stacking.
Surjectivity ensures that every physical parameter pair occurs among those states. -/
def ExpectedExplanationType (M : Type) (SteadyState : M → ℝ → ℝ → Prop) : Prop :=
  ∃ paramProj : M → LockedParameters, Function.Surjective paramProj ∧
    (∀ (m : M) (x y : ℝ), SteadyState m x y ↔ LockedMechanismPostulate (paramProj m) x y) ∧
    ∃ Y : LockedParameters → ℝ → ℝ,
      (∀ m : M, let q := Y (paramProj m)
        (∀ x ≥ 0, (∃! y, SteadyState m x y) ∧ SteadyState m x (q x)) ∧
        ObservablePhenomenon (paramProj m) q) ∧
      (∀ p p_dual : LockedParameters, p_dual.z_m = (p.z_m)⁻¹ →
        ∀ x ≥ 0, Y p_dual x = Y p x) ∧
      StructuralPhenomenon Y

end LockedSpec

namespace CandidateSubmission

open Filter
open scoped BigOperators

abbrev CandidateMechanism := LockedSpec.P1_anon_algebraic_m1_Structure

def SteadyStateObservable (m : CandidateMechanism) (x y : ℝ) : Prop :=
  LockedSpec.LockedMechanismPostulate m x y

theorem mechanism_nonvacuous : Nonempty CandidateMechanism :=
  ⟨{ beta := 1, beta_pos := by norm_num, z_m := 2, z_m_pos := by norm_num }⟩

private noncomputable def upper (p : LockedSpec.LockedParameters) (x : ℝ) : ℝ :=
  p.z_m * (x + 1) / (p.z_m * (x + 1) + 1)

private noncomputable def lower (p : LockedSpec.LockedParameters) (x : ℝ) : ℝ :=
  p.z_m / (x + p.z_m + 1)

noncomputable def Y (p : LockedSpec.LockedParameters) (x : ℝ) : ℝ :=
  if 0 ≤ x then upper p x - lower p x else 0

private lemma left_pos (p : LockedSpec.LockedParameters) {x : ℝ} (hx : 0 ≤ x) :
    0 < p.z_m * (x + 1) + 1 := by
  have hz := p.z_m_pos
  positivity

private lemma right_pos (p : LockedSpec.LockedParameters) {x : ℝ} (hx : 0 ≤ x) :
    0 < x + p.z_m + 1 := by linarith [p.z_m_pos]

private lemma occupation_bounds (p : LockedSpec.LockedParameters) {x : ℝ} (hx : 0 ≤ x) :
    (0 < upper p x ∧ upper p x < 1) ∧ (0 < lower p x ∧ lower p x < 1) := by
  have hz := p.z_m_pos
  have hn : 0 < p.z_m * (x + 1) := by positivity
  exact ⟨⟨div_pos hn (left_pos p hx), (div_lt_one (left_pos p hx)).2 (by linarith)⟩,
    ⟨div_pos hz (right_pos p hx), (div_lt_one (right_pos p hx)).2 (by linarith)⟩⟩

private lemma balance_occupations (p : LockedSpec.LockedParameters) {x l b : ℝ} (hx : 0 ≤ x)
    (hl : l * (p.z_m * (x + 1) + 1) = p.z_m * (x + 1))
    (hb : b * (x + p.z_m + 1) = p.z_m) : l = upper p x ∧ b = lower p x :=
  ⟨(eq_div_iff (left_pos p hx).ne').2 hl, (eq_div_iff (right_pos p hx).ne').2 hb⟩

private lemma unique_state (p : LockedSpec.LockedParameters) {x : ℝ} (hx : 0 ≤ x) :
    (∃! y, SteadyStateObservable p x y) ∧ SteadyStateObservable p x (Y p x) := by
  obtain ⟨⟨hl₀, hl₁⟩, hb₀, hb₁⟩ := occupation_bounds p hx
  have hs : SteadyStateObservable p x (Y p x) :=
    ⟨upper p x, lower p x, ⟨hl₀.le, hl₁.le⟩, ⟨hb₀.le, hb₁.le⟩,
      div_mul_cancel₀ _ (left_pos p hx).ne', div_mul_cancel₀ _ (right_pos p hx).ne', ite_eq_left hx⟩
  refine ⟨⟨Y p x, hs, ?_⟩, hs⟩
  rintro y ⟨l, b, _, _, hl, hb, rfl⟩
  obtain ⟨rfl, rfl⟩ := balance_occupations p hx hl hb
  exact (ite_eq_left hx).symm

private noncomputable def gain (p : LockedSpec.LockedParameters) (x : ℝ) : ℝ :=
  p.z_m * (2 + x) / ((p.z_m * (x + 1) + 1) * (x + p.z_m + 1))

private lemma curve_gain (p : LockedSpec.LockedParameters) {x : ℝ} (hx : 0 ≤ x) :
    Y p x = x * gain p x := by
  rw [Y, ite_eq_left hx, upper, lower, gain]
  field_simp [(left_pos p hx).ne', (right_pos p hx).ne']
  ring

private lemma curve_reciprocal (p : LockedSpec.LockedParameters) {x : ℝ} (hx : 0 ≤ x) :
    Y p x = 1 - 1 / (p.z_m * (x + 1) + 1) - p.z_m / (x + p.z_m + 1) := by
  rw [Y, ite_eq_left hx, upper, lower]
  congr 1
  field_simp [(left_pos p hx).ne']
  ring

private lemma gain_origin (p : LockedSpec.LockedParameters) :
    Tendsto (gain p) (nhdsWithin 0 (Set.Ioi 0)) (nhds (2 * p.z_m / (1 + p.z_m) ^ 2)) := by
  have hd := mul_ne_zero (left_pos p (le_refl 0)).ne' (right_pos p (le_refl 0)).ne'
  have hc : ContinuousAt (gain p) 0 := by unfold gain; fun_prop (disch := assumption)
  have hv : gain p 0 = 2 * p.z_m / (1 + p.z_m) ^ 2 := by
    simp [gain, pow_two, mul_comm, add_comm]
  rw [← hv]
  exact hc.tendsto.mono_left nhdsWithin_le_nhds

private lemma observable (p : LockedSpec.LockedParameters) : LockedSpec.ObservablePhenomenon p (Y p) := by
  have hz := p.z_m_pos
  have h0 : Y p 0 = 0 := by rw [curve_gain p (le_refl 0), zero_mul]
  have hm : StrictMonoOn (Y p) (Set.Ici 0) := by
    intro a ha b hb hab
    rw [curve_reciprocal p ha, curve_reciprocal p hb]
    have h₁ := div_lt_div_of_pos_left (show (0:ℝ) < 1 by norm_num) (left_pos p ha)
      (show p.z_m * (a + 1) + 1 < p.z_m * (b + 1) + 1 by
        linarith only [mul_lt_mul_of_pos_left hab hz])
    have h₂ := div_lt_div_of_pos_left hz (right_pos p ha)
      (show a + p.z_m + 1 < b + p.z_m + 1 by linarith)
    linarith
  refine ⟨⟨h0, ?_⟩, ?_, hm, ?_, ?_, ?_, ?_⟩
  · have hi : Tendsto (fun x : ℝ => x) (nhdsWithin 0 (Set.Ioi 0)) (nhds 0) :=
      tendsto_nhdsWithin_of_tendsto_nhds tendsto_id
    have ht := hi.mul (gain_origin p)
    rw [zero_mul] at ht
    apply ht.congr'
    filter_upwards [self_mem_nhdsWithin] with x hx
    exact (curve_gain p (Set.mem_Ioi.mp hx).le).symm
  · have hi : Tendsto (fun x : ℝ => x) atTop atTop := tendsto_id
    have ht₁ : Tendsto (fun x : ℝ => p.z_m * (x + 1) + 1) atTop atTop :=
      (Tendsto.const_mul_atTop hz (hi.atTop_add tendsto_const_nhds)).atTop_add tendsto_const_nhds
    have ht₂ : Tendsto (fun x : ℝ => x + p.z_m + 1) atTop atTop :=
      (hi.atTop_add tendsto_const_nhds).atTop_add tendsto_const_nhds
    have ht := ((tendsto_const_nhds (x := (1:ℝ))).sub (ht₁.const_div_atTop 1)).sub
      (ht₂.const_div_atTop p.z_m)
    rw [sub_zero, sub_zero] at ht
    apply ht.congr'
    filter_upwards [eventually_ge_atTop (0:ℝ)] with x hx
    exact (curve_reciprocal p hx).symm
  · intro x hx
    obtain ⟨⟨_, hl⟩, hb, _⟩ := occupation_bounds p hx
    exact ⟨h0 ▸ hm.monotoneOn (Set.mem_Ici.mpr (le_refl (0 : ℝ))) hx hx, by rw [Y, ite_eq_left hx]; linarith⟩
  · apply (gain_origin p).congr'
    filter_upwards [self_mem_nhdsWithin] with x hx
    have hx' := Set.mem_Ioi.mp hx
    rw [curve_gain p hx'.le, mul_div_cancel_left₀ _ hx'.ne']
  · intro hz1
    norm_num [Y, upper, lower, hz1]
  · intro hn x hx
    rw [curve_gain p hx.le, gain, ← mul_div_assoc, div_lt_div_iff₀
      (mul_pos (left_pos p hx.le) (right_pos p hx.le)) (by linarith : 0 < 2 + x)]
    have hs : 0 < x * (p.z_m - 1) ^ 2 * (x + 1) :=
      mul_pos (mul_pos hx (sq_pos_of_ne_zero (sub_ne_zero.mpr hn))) (by linarith)
    linarith only [hs]

private lemma fugacity_dual (p d : LockedSpec.LockedParameters) (hd : d.z_m = p.z_m⁻¹)
    {x : ℝ} (hx : 0 ≤ x) : Y d x = Y p x := by
  rw [curve_gain d hx, curve_gain p hx]
  congr 1
  unfold gain
  apply (div_eq_div_iff (mul_pos (left_pos d hx) (right_pos d hx)).ne'
    (mul_pos (left_pos p hx) (right_pos p hx)).ne').2
  rw [hd]
  field_simp [p.z_m_pos.ne']
  ring

private lemma occupation_defects (p : LockedSpec.LockedParameters) (x l b : ℝ) (hx : 0 ≤ x)
    (hl : l * (p.z_m * (x + 1) + 1) = p.z_m * (x + 1))
    (hb : b * (x + p.z_m + 1) = p.z_m) :
    (0 < l * (1 - l) ∧ 0 < b * (1 - b)) ∧
    (p.z_m = 1 → x = 1 → l ^ 3 - b ^ 3 = 7 / 27 ∧ l ^ 3 - b ^ 3 ≠ l - b) := by
  obtain ⟨rfl, rfl⟩ := balance_occupations p hx hl hb
  obtain ⟨⟨hl₀, hl₁⟩, hb₀, hb₁⟩ := occupation_bounds p hx
  refine ⟨⟨mul_pos hl₀ (sub_pos.mpr hl₁), mul_pos hb₀ (sub_pos.mpr hb₁)⟩, ?_⟩
  rintro hz rfl
  norm_num [upper, lower, hz]

private lemma polar_origin : Tendsto (fun x => LockedSpec.uhl x / x)
    (nhdsWithin 0 (Set.Ioi 0)) (nhds 0) := by
  let g := fun x : ℝ => x / (x ^ 2 + 2 * x + 2)
  have hc : ContinuousAt g 0 := by dsimp [g]; fun_prop (disch := norm_num)
  have hv : g 0 = 0 := by simp [g]
  have ht := hc.tendsto.mono_left (nhdsWithin_le_nhds (s := Set.Ioi 0))
  rw [hv] at ht
  apply ht.congr'
  filter_upwards [self_mem_nhdsWithin] with x hx
  have hx' := Set.mem_Ioi.mp hx
  dsimp [g, LockedSpec.uhl]
  field_simp [hx'.ne', (show 0 < x ^ 2 + 2 * x + 2 by positivity).ne']

/-- The character sums the signed response of each member, with multiplicity. -/
noncomputable def stackChar (p : LockedSpec.LockedParameters) : LockedSpec.Stack →+ ℝ where
  toFun S := (S.map (fun L => (L.chern : ℝ) * Y p (Real.exp (p.beta * L.gap) - 1))).sum
  map_zero' := by simp
  map_add' S T := by simp

private lemma stack_singleton (p : LockedSpec.LockedParameters) (L : LockedSpec.Layer) :
    stackChar p {L} = (L.chern : ℝ) * Y p (Real.exp (p.beta * L.gap) - 1) := by
  change (({L} : LockedSpec.Stack).map
    (fun K => (K.chern : ℝ) * Y p (Real.exp (p.beta * K.gap) - 1))).sum = _
  simp

private lemma fermi_ratio (β μ e : ℝ) :
    LockedSpec.fermi β μ e = Real.exp (β * μ) / (Real.exp (β * μ) + Real.exp (β * e)) := by
  rw [LockedSpec.fermi, mul_sub, Real.exp_sub]
  apply (div_eq_div_iff (by positivity) (by positivity)).2
  field_simp [Real.exp_ne_zero]

private lemma layer_pairing (p : LockedSpec.LockedParameters) (μ : ℝ)
    (hz : p.z_m = Real.exp (p.beta * μ)) (L : LockedSpec.Layer) :
    Y p (Real.exp (p.beta * L.gap) - 1) =
      LockedSpec.fermi p.beta μ (-L.gap) - LockedSpec.fermi p.beta μ L.gap := by
  have hx : 0 ≤ Real.exp (p.beta * L.gap) - 1 :=
    sub_nonneg.mpr (Real.one_le_exp (mul_nonneg p.beta_pos.le L.h_gap.le))
  rw [Y, ite_eq_left hx, upper, lower, sub_add_cancel, fermi_ratio, fermi_ratio, ← hz,
    mul_neg, Real.exp_neg]
  have hp := p.z_m_pos
  congr 1
  · apply (div_eq_div_iff (by positivity) (by positivity)).2
    field_simp [Real.exp_ne_zero]
  · congr 1
    ring

private noncomputable def logLayer (p : LockedSpec.LockedParameters) (c : ℤ)
    (a : ℝ) (ha : 1 < a) : LockedSpec.Layer :=
  ⟨c, Real.log a / p.beta, div_pos (Real.log_pos ha) p.beta_pos⟩

private lemma log_single {p q : LockedSpec.LockedParameters} (hβ : q.beta = p.beta)
    (c : ℤ) (a : ℝ) (ha : 1 < a) :
    stackChar q {logLayer p c a ha} = (c : ℝ) * Y q (a - 1) := by
  rw [stack_singleton]
  change (c : ℝ) * Y q (Real.exp (q.beta * (Real.log a / p.beta)) - 1) = _
  have h : q.beta * (Real.log a / p.beta) = Real.log a := by
    rw [hβ]; field_simp [p.beta_pos.ne']
  rw [h, Real.exp_log (lt_trans zero_lt_one ha)]

private lemma gap_separation (p : LockedSpec.LockedParameters) (hz : p.z_m = 1) :
    ∃ L₁ L₂ : LockedSpec.Layer,
      ({L₁} : LockedSpec.Stack).map LockedSpec.Layer.chern = {1} ∧
      ({L₂} : LockedSpec.Stack).map LockedSpec.Layer.chern = {1} ∧
      stackChar p {L₁} = 1 / 3 ∧ stackChar p {L₂} = 3 / 5 := by
  refine ⟨logLayer p 1 2 (by norm_num), logLayer p 1 4 (by norm_num),
    by simp [logLayer], by simp [logLayer], ?_, ?_⟩
  · norm_num [log_single (p := p) rfl, Y, upper, lower, hz]
  · norm_num [log_single (p := p) rfl, Y, upper, lower, hz]

private lemma detuned_stacks (p q : LockedSpec.LockedParameters) (hβ : p.beta = q.beta)
    (hp : p.z_m = 1) (hq : q.z_m = 2) : ∃ A B : LockedSpec.Stack,
    stackChar p A = 3 / 5 ∧ stackChar p B = 3 / 5 ∧ stackChar q A ≠ stackChar q B := by
  refine ⟨{logLayer p 1 4 (by norm_num)},
    {logLayer p 2 2 (by norm_num)} + {logLayer p (-1) (8 / 7) (by norm_num)}, ?_, ?_, ?_⟩
  · norm_num [log_single (p := p) rfl, Y, upper, lower, hp]
  · rw [map_add]
    norm_num [log_single (p := p) rfl, Y, upper, lower, hp]
  · rw [map_add]
    norm_num [log_single hβ.symm, Y, upper, lower, hq]

private lemma stacking : LockedSpec.StackingLaws Y stackChar := by
  refine ⟨stack_singleton, fun p => map_add (stackChar p), fun p => map_zero (stackChar p),
    ?_, ?_, ?_, ?_, gap_separation, ?_, detuned_stacks, ?_⟩
  · intro p a b h
    exact congrArg (stackChar p) (Multiset.coe_eq_coe.mpr h)
  · intro p μ hz S
    change (S.map _).sum = (S.map _).sum
    apply congrArg Multiset.sum (Multiset.map_congr rfl ?_)
    intro L _
    rw [layer_pairing p μ hz L]
  · intro p S
    change (S.map _).sum = (S.map _).sum
    apply congrArg Multiset.sum (Multiset.map_congr rfl ?_)
    intro L _
    have h := L.h_gap
    dsimp
    rw [add_zero, mul_div_cancel_right₀ _ (by positivity)]
  · intro p r _ S T
    simp [LockedSpec.regulatedResponse]
  · rintro p hz ⟨F, hF⟩
    obtain ⟨a, b, ca, cb, va, vb⟩ := gap_separation p hz
    have h₁ := hF {a}
    have h₂ := hF {b}
    rw [ca, va] at h₁
    rw [cb, vb] at h₂
    linarith
  · rintro p q hβ hp hq ⟨F, hF⟩
    obtain ⟨A, B, hA, hB, hn⟩ := detuned_stacks p q hβ hp hq
    exact hn (by rw [hF A, hF B, hA, hB])

/-- Clearing all denominators gives a polynomial whose value at each pole
isolates the corresponding coefficient. The labels need not be numbers. -/
private lemma finite_residues {ι : Type*} (S : Finset ι) (u w : ι → ℝ)
    (hinj : Function.Injective u) (hpos : ∀ i ∈ S, 0 < u i)
    (hs : ∀ r : ℝ, 0 < r → (∑ i ∈ S, w i / (u i + r)) = 0) :
    ∀ i ∈ S, w i = 0 := by
  classical
  let P : Polynomial ℝ := ∑ i ∈ S, Polynomial.C (w i) *
    ∏ j ∈ S.erase i, (Polynomial.C (u j) + Polynomial.X)
  have heval (r : ℝ) : P.eval r = ∑ i ∈ S, w i * ∏ j ∈ S.erase i, (u j + r) := by
    simp [P, Polynomial.eval_finsetSum, Polynomial.eval_prod]
  have hP : P = 0 := by
    apply P.eq_zero_of_infinite_isRoot
    apply (Set.Ioi_infinite (0 : ℝ)).mono
    intro r hr
    change P.eval r = 0
    rw [heval]
    calc
      _ = (∑ i ∈ S, w i / (u i + r)) * ∏ j ∈ S, (u j + r) := by
        rw [Finset.sum_mul]
        apply Finset.sum_congr rfl
        intro i hi
        rw [← S.mul_prod_erase (fun j => u j + r) hi]
        rw [← mul_assoc, div_mul_cancel₀ _ (add_pos (hpos i hi) hr).ne']
      _ = 0 := by rw [hs r hr, zero_mul]
  intro i hi
  have h := heval (-u i)
  rw [hP, Polynomial.eval_zero, Finset.sum_eq_single_of_mem i hi] at h
  · have hn : (∏ j ∈ S.erase i, (u j + -u i)) ≠ 0 := by
      apply Finset.prod_ne_zero_iff.mpr
      intro j hj
      exact sub_ne_zero.mpr (fun hji => (Finset.mem_erase.mp hj).1 (hinj hji))
    exact (mul_eq_zero.mp h.symm).resolve_right hn
  · intro j _ hji
    have hm : i ∈ S.erase j := Finset.mem_erase.mpr ⟨hji.symm, hi⟩
    rw [Finset.prod_eq_zero hm (add_neg_cancel (u i)), mul_zero]

private lemma sweep_weights {ι : Type*} (S : Finset ι) (u w₁ w₂ : ι → ℝ)
    (hinj : Function.Injective u) (hpos : ∀ i ∈ S, 0 < u i)
    (hs : ∀ r : ℝ, 0 < r → (∑ i ∈ S, w₁ i / (u i + r)) = ∑ i ∈ S, w₂ i / (u i + r)) :
    ∀ i ∈ S, w₁ i = w₂ i := by
  have h := finite_residues S u (fun i => w₁ i - w₂ i) hinj hpos (by
    intro r hr
    simp only [sub_div, Finset.sum_sub_distrib, hs r hr, sub_self])
  exact fun i hi => sub_eq_zero.mp (h i hi)

private lemma fermi_sweep (β : ℝ) (hβ : 0 < β) (E : Finset ℝ) (ν₁ ν₂ : ℝ → ℝ)
    (hs : ∀ μ : ℝ, (∑ e ∈ E, ν₁ e / (1 + Real.exp (β * (e - μ)))) =
      ∑ e ∈ E, ν₂ e / (1 + Real.exp (β * (e - μ)))) : ∀ e ∈ E, ν₁ e = ν₂ e := by
  let u := fun e : ℝ => Real.exp (-β * e)
  have hu (e : ℝ) : 0 < u e := Real.exp_pos _
  have hinj : Function.Injective u := by
    intro a b hab
    exact mul_left_cancel₀ (neg_ne_zero.mpr hβ.ne') (Real.exp_injective hab)
  have h := sweep_weights E u (fun e => ν₁ e * u e) (fun e => ν₂ e * u e) hinj
    (fun e _ => hu e) (by
      intro r hr
      let μ := -Real.log r / β
      have hμ : -β * μ = Real.log r := by dsimp [μ]; field_simp [hβ.ne']
      have hexp (e : ℝ) : Real.exp (β * (e - μ)) = r / u e := by
        calc
          _ = Real.exp (-β * μ - (-β * e)) := congrArg Real.exp (by ring)
          _ = _ := by rw [Real.exp_sub, hμ, Real.exp_log hr]
      have hfrac (ν : ℝ → ℝ) (e : ℝ) :
          ν e * u e / (u e + r) = ν e / (1 + Real.exp (β * (e - μ))) := by
        have hp := hu e
        rw [hexp]
        apply (div_eq_div_iff (add_pos hp hr).ne' (by positivity)).2
        field_simp [hp.ne']
      simpa only [hfrac] using hs μ)
  exact fun e he => mul_right_cancel₀ (hu e).ne' (h e he)

open scoped Matrix

private lemma frame_identity (H W dH dW : LockedSpec.ProbeMatrix)
    (hW : W * Wᴴ = 1) (hdW : dW * Wᴴ + W * dWᴴ = 0) :
    dW * H * Wᴴ + W * dH * Wᴴ + W * H * dWᴴ =
      W * dH * Wᴴ + ((dW * Wᴴ) * (W * H * Wᴴ) - (W * H * Wᴴ) * (dW * Wᴴ)) := by
  have hV : Wᴴ * W = 1 := mul_eq_one_comm.mp hW
  have ha : (dW * Wᴴ) * (W * H * Wᴴ) = dW * H * Wᴴ := by
    calc
      _ = dW * (Wᴴ * W) * H * Wᴴ := by simp only [mul_assoc]
      _ = _ := by rw [hV, mul_one]
  have hb : (W * H * Wᴴ) * (dW * Wᴴ) = -(W * H * dWᴴ) := by
    have hneg : dW * Wᴴ = -(W * dWᴴ) := eq_neg_of_add_eq_zero_left hdW
    rw [hneg, mul_neg]
    congr 1
    calc
      _ = W * H * (Wᴴ * W) * dWᴴ := by simp only [mul_assoc]
      _ = _ := by rw [hV, mul_one]
  rw [ha, hb, sub_neg_eq_add]
  abel

private lemma nonzero_defect : ∃ H W dW : LockedSpec.ProbeMatrix,
    Hᴴ = H ∧ (W * Wᴴ = 1 ∧ Wᴴ * W = 1) ∧ dW * Wᴴ + W * dWᴴ = 0 ∧
    (dW * Wᴴ) * (W * H * Wᴴ) - (W * H * Wᴴ) * (dW * Wᴴ) ≠ 0 := by
  let H : LockedSpec.ProbeMatrix := !![1, 0; 0, -1]
  let D : LockedSpec.ProbeMatrix := !![0, 1; -1, 0]
  refine ⟨H, 1, D, ?_, by simp, ?_, ?_⟩
  · ext i j
    fin_cases i <;> fin_cases j <;> norm_num [H, Matrix.conjTranspose_apply]
  · simp only [Matrix.conjTranspose_one, mul_one, one_mul]
    ext i j
    fin_cases i <;> fin_cases j <;> norm_num [D, Matrix.conjTranspose_apply]
  · simp only [Matrix.conjTranspose_one, mul_one, one_mul]
    intro h
    have he := congrArg (fun M : LockedSpec.ProbeMatrix => M 0 1) h
    norm_num [H, D, Matrix.mul_apply, Fin.sum_univ_two] at he

private lemma trace_invariant (ρ J W : LockedSpec.ProbeMatrix) (hW : Wᴴ * W = 1) :
    Matrix.trace ((W * ρ * Wᴴ) * (W * J * Wᴴ)) = Matrix.trace (ρ * J) := by
  calc
    _ = Matrix.trace (W * ρ * (Wᴴ * W) * J * Wᴴ) := by simp only [mul_assoc]
    _ = Matrix.trace (W * (ρ * J) * Wᴴ) := by rw [hW, mul_one, mul_assoc W ρ J]
    _ = _ := by rw [Matrix.trace_mul_cycle, hW, one_mul]

private lemma structural : LockedSpec.StructuralPhenomenon Y := by
  refine ⟨⟨stackChar, stacking⟩, ?_, nonzero_defect, trace_invariant, occupation_defects,
    polar_origin, fun S w₁ w₂ => sweep_weights S id w₁ w₂ Function.injective_id, fermi_sweep⟩
  intro H W dH dW hW hdW
  dsimp only
  have h := frame_identity H W dH dW hW hdW
  exact ⟨h, by unfold LockedSpec.covDeriv; rw [h, add_sub_cancel_right]⟩

theorem mechanism_explains_phenomenon :
    LockedSpec.ExpectedExplanationType CandidateMechanism SteadyStateObservable := by
  refine ⟨id, Function.surjective_id, fun _ _ _ => Iff.rfl, Y, ?_, ?_, structural⟩
  · exact fun p => ⟨fun _ hx => unique_state p hx, observable p⟩
  · exact fun p d hd _ hx => fugacity_dual p d hd hx

end CandidateSubmission

end SciDiscovery.Theories.CategoricalHallMinimalQuotient
