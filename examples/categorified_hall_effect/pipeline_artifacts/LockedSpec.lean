import Mathlib
set_option autoImplicit false
set_option relaxedAutoImplicit false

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
