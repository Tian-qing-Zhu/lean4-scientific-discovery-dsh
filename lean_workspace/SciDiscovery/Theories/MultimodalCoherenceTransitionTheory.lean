import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Analysis.Complex.Exponential
import Mathlib.Analysis.Convex.Slope
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.LinearAlgebra.Matrix.Notation
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Tactic
import Mathlib.Topology.Algebra.Order.LiminfLimsup

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace SciDiscovery.Theories.MultimodalCoherenceTransitionTheory

/-
  U1_additive_capture • shared master equation and multi-modal observations
  atlas_snapshot_sha256: 34b69f75496f0d011da8f4abec2f480c4f5bb02ca1caef3c4fa645b3d6dfc42f
  mdl_unification_gain: 2.353
-/


namespace LockedSpec

structure LockedMasterParameters where
  T_cap : ℝ
  tau_rel : ℝ
  alpha_P : ℝ
  beta_B : ℝ
  h_T_cap : (0 : ℝ) < T_cap
  h_tau_rel : (0 : ℝ) < tau_rel
  h_alpha_P : (0 : ℝ) < alpha_P
  h_beta_B : (0 : ℝ) < beta_B

/-- Exact SymPy-compiled master governing law locked across all regimes. -/
def LockedMasterPostulate (p : LockedMasterParameters) (S_stiff : ℝ) (P_ext : ℝ) (B_ext : ℝ) (T_coh : ℝ) (dT_dt : ℝ) : Prop :=
  ((p.tau_rel * p.T_cap * dT_dt) = (((S_stiff + (p.alpha_P * P_ext)) * (p.T_cap - T_coh)) - (p.T_cap * ((1 : ℝ) + (p.beta_B * B_ext)) * T_coh)))

/-- Basis Cluster 1 (C1_monotone_relax — Driven Picosecond Nonequilibrium Condensate Relaxation Dynamics): Transient scan of T_coh at fixed S_stiff > 0, pressure and field; no stationarity constraint. -/
structure RegimePhenomenon_1 (q : ℝ → ℝ) : Prop where
  limit_pos_finite_1 : ∃ q_lim : ℝ, (0 : ℝ) < q_lim ∧ Filter.Tendsto q (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds q_lim)
  limit_at_bot_2 : Filter.Tendsto q (Filter.atTop) Filter.atBot
  strict_anti_domain : StrictAntiOn q (Set.Ici (0 : ℝ))

/-- Basis Cluster 2 (C2_static_equilib — Pressure-Driven Inter-Domain Percolation and Coherent Transition Enhancement): Zero field, stationary, fixed S_stiff > 0; scan pressure from ambient to saturation. -/
structure RegimePhenomenon_2 (q : ℝ → ℝ) : Prop where
  limit_pos_finite_1 : ∃ q_lim : ℝ, (0 : ℝ) < q_lim ∧ Filter.Tendsto q (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds q_lim)
  limit_pos_finite_2 : ∃ q_lim : ℝ, (0 : ℝ) < q_lim ∧ Filter.Tendsto q (Filter.atTop) (nhds q_lim)
  strict_mono_domain : StrictMonoOn q (Set.Ici (0 : ℝ))

/-- Basis Cluster 3 (C3_static_equilib — Magnetic-Field Pair-Breaking Suppression of Coherent Superconductivity): Ambient pressure, stationary, fixed S_stiff > 0; scan magnetic field. -/
structure RegimePhenomenon_3 (q : ℝ → ℝ) : Prop where
  limit_pos_finite_1 : ∃ q_lim : ℝ, (0 : ℝ) < q_lim ∧ Filter.Tendsto q (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds q_lim)
  limit_zero_2 : Filter.Tendsto q (Filter.atTop) (nhds (0 : ℝ))
  strict_anti_domain : StrictAntiOn q (Set.Ici (0 : ℝ))

/-- Basis Cluster 4 (C4_static_equilib — Zero-Field Phase-Stiffness to Pairing-Ceiling Coherence Crossover): Stationary, ambient pressure and zero field; scan S_stiff, including its linear onset. -/
structure RegimePhenomenon_4 (q : ℝ → ℝ) : Prop where
  zero_at_origin_1 : q (0 : ℝ) = (0 : ℝ) ∧ Filter.Tendsto q (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds (0 : ℝ))
  limit_pos_finite_2 : ∃ q_lim : ℝ, (0 : ℝ) < q_lim ∧ Filter.Tendsto q (Filter.atTop) (nhds q_lim)
  strict_mono_domain : StrictMonoOn q (Set.Ici (0 : ℝ))
  onset_scaling : ∃ K_onset : ℝ, (0 : ℝ) < K_onset ∧ Filter.Tendsto (fun x : ℝ => q x / x) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds K_onset)
  sublinear_ray_concavity : ∀ x₁ x₂ : ℝ, (0 : ℝ) < x₁ → x₁ < x₂ → q x₂ / x₂ < q x₁ / x₁

/-- Each path is a nonempty set of sites joining the chosen contacts.
The family specifies connectivity; the weights specify the bulk probe. -/
structure AbstractSpecimen where
  n : ℕ
  w : Fin (n + 1) → ℝ
  hw : ∀ i, 0 < w i
  paths : Finset { γ : Finset (Fin (n + 1)) // γ.Nonempty }
  hpaths : paths.Nonempty

noncomputable def seriesFloorModality (S : AbstractSpecimen) (τ : Fin (S.n + 1) → ℝ) : ℝ :=
  Finset.univ.inf' Finset.univ_nonempty τ

noncomputable def percolationPathModality (S : AbstractSpecimen) (τ : Fin (S.n + 1) → ℝ) : ℝ :=
  S.paths.sup' S.hpaths (fun γ => γ.val.inf' γ.property τ)

noncomputable def bulkCalorimetricModality (S : AbstractSpecimen) (τ : Fin (S.n + 1) → ℝ) : ℝ :=
  (∑ i, S.w i * τ i) / (∑ i, S.w i)

noncomputable def onsetUpperModality (S : AbstractSpecimen) (τ : Fin (S.n + 1) → ℝ) : ℝ :=
  Finset.univ.sup' Finset.univ_nonempty τ

/-- 1. Both intermediate readouts lie between the extrema. Neither intermediate
readout is assumed to dominate the other. -/
structure MeasurementLattice : Prop where
  sandwich : ∀ (S : AbstractSpecimen) (τ : Fin (S.n + 1) → ℝ),
    (seriesFloorModality S τ ≤ percolationPathModality S τ ∧
      percolationPathModality S τ ≤ onsetUpperModality S τ) ∧
    (seriesFloorModality S τ ≤ bulkCalorimetricModality S τ ∧
      bulkCalorimetricModality S τ ≤ onsetUpperModality S τ)
  homogeneous : ∀ (S : AbstractSpecimen) (τ : Fin (S.n + 1) → ℝ),
    (∀ i j, τ i = τ j) →
    seriesFloorModality S τ = percolationPathModality S τ ∧
    percolationPathModality S τ = bulkCalorimetricModality S τ ∧
    bulkCalorimetricModality S τ = onsetUpperModality S τ

/-- 2. A conducting filament need not raise the bulk mean appreciably.
The floor rules out cancellation by sites colder than the low phase. -/
def FilamentarySeparation : Prop :=
  ∀ (T_low T_high ε : ℝ), T_low < T_high → 0 < ε →
    ∃ (S : AbstractSpecimen) (τ : Fin (S.n + 1) → ℝ),
      percolationPathModality S τ = T_high ∧ onsetUpperModality S τ = T_high ∧
      bulkCalorimetricModality S τ < T_low + ε ∧ seriesFloorModality S τ = T_low

/-- 3. Film benchmark in kelvins and the obstruction to a common ordered score. -/
structure CriterionObstruction : Prop where
  reversal : ∃ (S₁ : AbstractSpecimen) (τ₁ : Fin (S₁.n + 1) → ℝ)
      (S₂ : AbstractSpecimen) (τ₂ : Fin (S₂.n + 1) → ℝ),
    onsetUpperModality S₁ τ₁ = 63 ∧ percolationPathModality S₁ τ₁ = 30 ∧
    onsetUpperModality S₂ τ₂ = 56 ∧ percolationPathModality S₂ τ₂ = 37 ∧
    onsetUpperModality S₂ τ₂ < onsetUpperModality S₁ τ₁ ∧
    percolationPathModality S₁ τ₁ < percolationPathModality S₂ τ₂
  no_monotone_score : ¬ ∃ (score : ∀ S : AbstractSpecimen, (Fin (S.n + 1) → ℝ) → ℝ)
      (g_on g_perc : ℝ → ℝ), Monotone g_on ∧ Monotone g_perc ∧
    ∀ (S : AbstractSpecimen) (τ : Fin (S.n + 1) → ℝ),
      onsetUpperModality S τ = g_on (score S τ) ∧ percolationPathModality S τ = g_perc (score S τ)

/-- 4. The second configuration is a record update, so the very same field τ
and weights are used at both contacts, with no reindexing of the sites. -/
def ContactPermutationDependence : Prop :=
  ∃ (S_A : AbstractSpecimen) (τ : Fin (S_A.n + 1) → ℝ)
      (Γ : Finset { γ : Finset (Fin (S_A.n + 1)) // γ.Nonempty }) (hΓ : Γ.Nonempty),
    let S_B : AbstractSpecimen := { S_A with paths := Γ, hpaths := hΓ }
    S_A.n = S_B.n ∧ S_A.w = S_B.w ∧ S_A.paths ≠ S_B.paths ∧
    percolationPathModality S_A τ = 244 ∧ percolationPathModality S_B τ = 220 ∧
    bulkCalorimetricModality S_A τ = bulkCalorimetricModality S_B τ ∧
    onsetUpperModality S_A τ = onsetUpperModality S_B τ

/-- A minimal memory model: after cooling, the pinned flux remembers the
field at the quench, not subsequent changes to the applied field. -/
structure PinnedState where
  temperature : ℝ
  appliedField : ℝ
  trappedFlux : ℝ

/-- Pinning is dimensionless; the trapped fraction is in [0,1) for nonnegative pinning. -/
noncomputable def coolProtocol (pinning T_target : ℝ) (s : PinnedState) : PinnedState :=
  { s with temperature := T_target, trappedFlux := pinning / (1 + pinning) * s.appliedField }

def fieldProtocol (H_applied : ℝ) (s : PinnedState) : PinnedState :=
  { s with appliedField := H_applied }

/-- 5. ZFC and FC as compositions of endomorphisms of the pinned state. -/
structure ProtocolOrder : Prop where
  irreversible : ∀ (pinning T_target H_applied : ℝ), 0 < pinning → 0 < H_applied →
    (fieldProtocol H_applied ∘ coolProtocol pinning T_target) ≠
    (coolProtocol pinning T_target ∘ fieldProtocol H_applied)
  reversible : ∀ (T_target H_applied : ℝ),
    (fieldProtocol H_applied ∘ coolProtocol 0 T_target) =
    (coolProtocol 0 T_target ∘ fieldProtocol H_applied)

noncomputable def ringHolonomy (J : List ℝ) : ℤ :=
  (J.map (fun x => if (0 : ℝ) < x then (1 : ℤ) else (-1 : ℤ))).prod

noncomputable def gapModuli (J : List ℝ) : List ℝ := J.map abs

/-- 6. The sign around the cycle is not determined by the local amplitudes. -/
structure HolonomyObstruction : Prop where
  rings : ∀ Δ₀ : ℝ, 0 < Δ₀ →
    ringHolonomy [-Δ₀, -Δ₀, -Δ₀] = -1 ∧ ringHolonomy [-Δ₀, -Δ₀] = 1 ∧
    ringHolonomy [Δ₀, Δ₀, Δ₀] = 1
  no_modulus_factorization : ¬ ∃ Φ : List ℝ → ℤ,
    ∀ J : List ℝ, (∀ x ∈ J, x ≠ 0) → ringHolonomy J = Φ (gapModuli J)

/-- The negative slope of the drift with respect to coherent temperature. -/
noncomputable def decayRate (p : LockedMasterParameters) (S_stiff P_ext B_ext : ℝ) : ℝ :=
  ((S_stiff + p.alpha_P * P_ext) + p.T_cap * (1 + p.beta_B * B_ext)) /
    (p.tau_rel * p.T_cap)

/-- 7. Compare stationary points and transient rates of the same equation.
Uniqueness is over all real temperatures, before imposing the ceiling. -/
structure MasterCorollaries (p : LockedMasterParameters) : Prop where
  stationary : ∀ (S_stiff P_ext B_ext : ℝ), 0 ≤ S_stiff → 0 ≤ P_ext → 0 ≤ B_ext →
    (∃! T_c : ℝ, LockedMasterPostulate p S_stiff P_ext B_ext T_c 0) ∧
    (∀ T_c : ℝ, LockedMasterPostulate p S_stiff P_ext B_ext T_c 0 →
      0 ≤ T_c ∧ T_c < p.T_cap ∧ (S_stiff = 0 ∧ 0 < P_ext → 0 < T_c))
  transient : ∀ (S_stiff P_ext B_ext T₁ T₂ d₁ d₂ : ℝ),
    LockedMasterPostulate p S_stiff P_ext B_ext T₁ d₁ →
    LockedMasterPostulate p S_stiff P_ext B_ext T₂ d₂ →
    d₁ - d₂ = -(decayRate p S_stiff P_ext B_ext) * (T₁ - T₂)
  pressure_slope : ∀ (S_stiff P_ext B_ext : ℝ),
    HasDerivAt (fun P => decayRate p S_stiff P B_ext)
      (p.alpha_P / (p.tau_rel * p.T_cap)) P_ext ∧ 0 < p.alpha_P / (p.tau_rel * p.T_cap)
  competing_order : ∀ (S_stiff P_ext B₁ B₂ T₁ T₂ I_base κ : ℝ),
    0 < S_stiff → 0 ≤ P_ext → 0 ≤ B₁ → B₁ < B₂ → 0 < κ →
    LockedMasterPostulate p S_stiff P_ext B₁ T₁ 0 →
    LockedMasterPostulate p S_stiff P_ext B₂ T₂ 0 →
    T₂ < T₁ ∧ I_base - κ * T₁ < I_base - κ * T₂
  isotope_fixed : ∀ (q : LockedMasterParameters),
    p.T_cap < q.T_cap → p.alpha_P = q.alpha_P → p.beta_B = q.beta_B →
    ∀ (S_stiff P_ext B_ext T₁ T₂ : ℝ), 0 < S_stiff + p.alpha_P * P_ext → 0 ≤ B_ext →
      LockedMasterPostulate p S_stiff P_ext B_ext T₁ 0 →
      LockedMasterPostulate q S_stiff P_ext B_ext T₂ 0 → T₁ < T₂
  isotope_unfixed : ∀ (q : LockedMasterParameters),
    p.T_cap < q.T_cap → p.alpha_P = q.alpha_P → p.beta_B = q.beta_B →
    ∃ (S_stiff P₁ P₂ T₁ T₂ : ℝ), 0 < S_stiff ∧ 0 ≤ P₁ ∧ 0 ≤ P₂ ∧ P₁ ≠ P₂ ∧
      LockedMasterPostulate p S_stiff P₁ 0 T₁ 0 ∧
      LockedMasterPostulate q S_stiff P₂ 0 T₂ 0 ∧ T₂ < T₁

/-! ### Layer 0: Quantum first principles -/

noncomputable def harmonicFreq (K_ion M : ℝ) : ℝ := Real.sqrt (K_ion / M)

/-- Eliminate the higher sector at the actual eigenvalue. The separate attraction
criterion uses a positive energy offset and a repulsive bare interaction. -/
structure TwoSectorVirtualAttraction : Prop where
  reduction : ∀ (ξ U_bare g ΔE_Q E ψ_P ψ_Q : ℝ),
    E < 2 * ξ + ΔE_Q →
    (2 * ξ + U_bare) * ψ_P + g * ψ_Q = E * ψ_P →
    g * ψ_P + (2 * ξ + ΔE_Q) * ψ_Q = E * ψ_Q →
    (2 * ξ + (U_bare - g ^ 2 / (2 * ξ + ΔE_Q - E))) * ψ_P = E * ψ_P
  attraction : ∀ (U_bare g ΔE_Q : ℝ), 0 < U_bare → 0 < ΔE_Q → U_bare * ΔE_Q < g ^ 2 →
    U_bare - g ^ 2 / ΔE_Q < 0 ∧ 0 < g ^ 2 / ΔE_Q - U_bare
  mass_scaling : ∀ (K_ion M₁ M₂ : ℝ), 0 < K_ion → 0 < M₁ → M₁ < M₂ →
    harmonicFreq K_ion M₂ < harmonicFreq K_ion M₁

noncomputable def pairSpinorMatrix (ξ : ℝ) (Δ : ℂ) : Matrix (Fin 2) (Fin 2) ℂ :=
  !![(ξ : ℂ), Δ; star Δ, -(ξ : ℂ)]

noncomputable def unitaryPhaseGauge (θ : ℝ) : Matrix (Fin 2) (Fin 2) ℂ :=
  !![Complex.exp (Complex.I * ((θ / 2 : ℝ) : ℂ)), 0;
     0, Complex.exp (-Complex.I * ((θ / 2 : ℝ) : ℂ))]

/-- The particle and hole components rotate through opposite half angles. -/
structure SpinorPairingSpectrum : Prop where
  self_adjoint : ∀ (ξ : ℝ) (Δ : ℂ),
    Matrix.conjTranspose (pairSpinorMatrix ξ Δ) = pairSpinorMatrix ξ Δ
  trace_zero : ∀ (ξ : ℝ) (Δ : ℂ), Matrix.trace (pairSpinorMatrix ξ Δ) = 0
  determinant : ∀ (ξ : ℝ) (Δ : ℂ),
    Matrix.det (pairSpinorMatrix ξ Δ) = -((ξ ^ 2 + Complex.normSq Δ : ℝ) : ℂ)
  spectral_square : ∀ (ξ : ℝ) (Δ : ℂ),
    pairSpinorMatrix ξ Δ * pairSpinorMatrix ξ Δ =
      ((ξ ^ 2 + Complex.normSq Δ : ℝ) : ℂ) • (1 : Matrix (Fin 2) (Fin 2) ℂ)
  minimum_gap : ∀ (ξ : ℝ) (Δ : ℂ),
    Real.sqrt (Complex.normSq Δ) ≤ Real.sqrt (ξ ^ 2 + Complex.normSq Δ) ∧
    (ξ = 0 → Real.sqrt (Complex.normSq Δ) = Real.sqrt (ξ ^ 2 + Complex.normSq Δ))
  unitary : ∀ θ : ℝ, unitaryPhaseGauge θ * Matrix.conjTranspose (unitaryPhaseGauge θ) = 1
  covariance : ∀ (ξ θ : ℝ) (Δ : ℂ),
    unitaryPhaseGauge θ * pairSpinorMatrix ξ Δ * Matrix.conjTranspose (unitaryPhaseGauge θ) =
      pairSpinorMatrix ξ (Complex.exp (Complex.I * (θ : ℂ)) * Δ)
  gap_invariant : ∀ (θ : ℝ) (Δ : ℂ),
    Complex.normSq (Complex.exp (Complex.I * (θ : ℂ)) * Δ) = Complex.normSq Δ

noncomputable def quantumThermalImbalance (β Δ : ℝ) : ℝ :=
  (Real.exp (β * Δ) - 1) / (Real.exp (β * Δ) + 1)

/-- The zero gap is excluded from the uniqueness claim on the paired branch. -/
structure QuantumThermalPairingBifurcation : Prop where
  population_difference : ∀ β Δ : ℝ,
    quantumThermalImbalance β Δ = 1 - 2 / (1 + Real.exp (β * Δ))
  threshold : ∀ (g_pair k_B T : ℝ), 0 < g_pair → 0 < k_B → 0 < T →
    let T_cap_qm := g_pair / (4 * k_B)
    let β := 1 / (k_B * T)
    (T_cap_qm ≤ T → ∀ Δ : ℝ, 0 < Δ → (g_pair / 2) * quantumThermalImbalance β Δ < Δ) ∧
    (T < T_cap_qm →
      (∃! Δ : ℝ, 0 < Δ ∧ Δ = (g_pair / 2) * quantumThermalImbalance β Δ) ∧
      (∀ Δ : ℝ, 0 < Δ → Δ = (g_pair / 2) * quantumThermalImbalance β Δ → Δ < g_pair / 2))

/-- The phase argument is the gauge-invariant phase difference across one bond. -/
noncomputable def gaugeBondEnergy (n_pair t_0 t_P P_ext φ : ℝ) : ℝ :=
  -2 * n_pair * (t_0 + t_P * P_ext) * Real.cos φ

noncomputable def quantumSupercurrent (n_pair t_0 t_P P_ext φ : ℝ) : ℝ :=
  2 * n_pair * (t_0 + t_P * P_ext) * Real.sin φ

noncomputable def quantumPhaseStiffness (n_pair t_0 t_P P_ext : ℝ) : ℝ :=
  2 * n_pair * (t_0 + t_P * P_ext)

noncomputable def magneticScreeningProfile (κ B_0 z : ℝ) : ℝ := B_0 * Real.exp (-κ * z)

structure GaugeKineticStiffnessAndScreening : Prop where
  current : ∀ (n_pair t_0 t_P P_ext φ : ℝ),
    HasDerivAt (gaugeBondEnergy n_pair t_0 t_P P_ext) (quantumSupercurrent n_pair t_0 t_P P_ext φ) φ
  current_pos : ∀ (n_pair t_0 t_P P_ext φ : ℝ),
    0 < n_pair → 0 ≤ t_0 → 0 < t_P → 0 < P_ext → 0 < φ → φ < Real.pi →
    0 < quantumSupercurrent n_pair t_0 t_P P_ext φ
  stiffness : ∀ (n_pair t_0 t_P P_ext : ℝ),
    HasDerivAt (quantumSupercurrent n_pair t_0 t_P P_ext) (quantumPhaseStiffness n_pair t_0 t_P P_ext) 0
  additive_pressure : ∀ (n_pair t_0 t_P P_ext k_B : ℝ), 0 < k_B →
    quantumPhaseStiffness n_pair t_0 t_P P_ext / k_B =
      (2 * n_pair * t_0 / k_B) + (2 * n_pair * t_P / k_B) * P_ext
  screening : ∀ (c_em D_s : ℝ), 0 < c_em → 0 < D_s →
    let κ := Real.sqrt (c_em * D_s)
    ∀ B_0 : ℝ,
      (∀ z : ℝ,
        HasDerivAt (fun u => -κ * magneticScreeningProfile κ B_0 u)
          ((c_em * D_s) * magneticScreeningProfile κ B_0 z) z ∧
        HasDerivAt (magneticScreeningProfile κ B_0) (-κ * magneticScreeningProfile κ B_0 z) z) ∧
      Filter.Tendsto (magneticScreeningProfile κ B_0) Filter.atTop (nhds 0)

noncomputable def quadrupolarPairWave (Δ₀ α θ : ℝ) : ℝ := Δ₀ * Real.cos (2 * (θ - α))

noncomputable def interGrainCoupling (T_tun Δ₀ α₁ α₂ θ_n : ℝ) : ℝ :=
  T_tun * quadrupolarPairWave Δ₀ α₁ θ_n * quadrupolarPairWave Δ₀ α₂ θ_n

/-- The loop records the signs of three specified interface couplings. -/
structure AnisotropicWavefunctionSignHolonomy : Prop where
  quarter_turn : ∀ Δ₀ α θ : ℝ,
    quadrupolarPairWave Δ₀ α (θ + Real.pi / 2) = -quadrupolarPairWave Δ₀ α θ
  vanishing_sum : ∀ Δ₀ α : ℝ,
    ∑ k : Fin 4, quadrupolarPairWave Δ₀ α ((k : ℝ) * (Real.pi / 2)) = 0
  junctions : ∀ (T_tun Δ₀ : ℝ), 0 < T_tun → 0 < Δ₀ →
    0 < interGrainCoupling T_tun Δ₀ 0 0 0 ∧
    interGrainCoupling T_tun Δ₀ 0 (Real.pi / 2) 0 < 0 ∧
    ringHolonomy [interGrainCoupling T_tun Δ₀ 0 (Real.pi / 2) 0,
      interGrainCoupling T_tun Δ₀ 0 (Real.pi / 2) 0,
      interGrainCoupling T_tun Δ₀ 0 (Real.pi / 2) 0] = -1

structure QuantumMicroscopicModel where
  U_bare : ℝ
  g_virt : ℝ
  DeltaE_Q : ℝ
  nu_dos : ℝ
  n_pair : ℝ
  t_hopP : ℝ
  gamma_0 : ℝ
  mu_pair : ℝ
  k_B : ℝ
  h_U_pos : 0 < U_bare
  h_DeltaE : 0 < DeltaE_Q
  h_attract : U_bare * DeltaE_Q < g_virt ^ 2
  h_nu : 0 < nu_dos
  h_npair : 0 < n_pair
  h_thopP : 0 < t_hopP
  h_gamma : 0 < gamma_0
  h_mu : 0 < mu_pair
  h_kB : 0 < k_B

noncomputable def quantumToMacro (qm : QuantumMicroscopicModel) : LockedMasterParameters where
  T_cap := qm.nu_dos * (qm.g_virt ^ 2 / qm.DeltaE_Q - qm.U_bare) / (4 * qm.k_B)
  tau_rel := 1 / qm.gamma_0
  alpha_P := 2 * qm.n_pair * qm.t_hopP / qm.k_B
  beta_B := qm.mu_pair / qm.gamma_0
  h_T_cap := div_pos (mul_pos qm.h_nu (sub_pos.mpr ((lt_div_iff₀ qm.h_DeltaE).mpr qm.h_attract)))
    (mul_pos (by norm_num) qm.h_kB)
  h_tau_rel := div_pos one_pos qm.h_gamma
  h_alpha_P := div_pos (mul_pos (mul_pos (by norm_num) qm.h_npair) qm.h_thopP) qm.h_kB
  h_beta_B := div_pos qm.h_mu qm.h_gamma

/-- At fixed projected parameters the ambient hopping can be arbitrarily weak.
The stationary bound concerns that same hopping at zero pressure and field. -/
structure QuantumToMacroDeductionBridge (p : LockedMasterParameters) : Prop where
  realization : (∃ qm : QuantumMicroscopicModel, quantumToMacro qm = p) ∧
    Function.Surjective quantumToMacro
  scale_separation : ∀ ε : ℝ, 0 < ε → ∃ (qm : QuantumMicroscopicModel) (t_0 : ℝ),
    quantumToMacro qm = p ∧ 0 < t_0 ∧ 2 * qm.n_pair * t_0 / qm.k_B < ε
  stationary_bound : ∀ (qm : QuantumMicroscopicModel) (t_0 ε T_c : ℝ),
    quantumToMacro qm = p → 0 < t_0 → 2 * qm.n_pair * t_0 / qm.k_B < ε →
    LockedMasterPostulate p (2 * qm.n_pair * t_0 / qm.k_B) 0 0 T_c 0 → 0 < T_c ∧ T_c < ε
  rate_balance : ∀ (qm : QuantumMicroscopicModel), quantumToMacro qm = p →
    ∀ (S_stiff P_ext B_ext C_coh dC_dt : ℝ),
      (dC_dt = qm.gamma_0 * ((S_stiff + (2 * qm.n_pair * qm.t_hopP / qm.k_B) * P_ext) /
        (quantumToMacro qm).T_cap) * (1 - C_coh) -
        qm.gamma_0 * (1 + (qm.mu_pair / qm.gamma_0) * B_ext) * C_coh) ↔
      LockedMasterPostulate p S_stiff P_ext B_ext (p.T_cap * C_coh) (p.T_cap * dC_dt)

def QuantumFirstPrinciplesFoundation (p : LockedMasterParameters) : Prop :=
  TwoSectorVirtualAttraction ∧ SpinorPairingSpectrum ∧ QuantumThermalPairingBifurcation ∧
  GaugeKineticStiffnessAndScreening ∧ AnisotropicWavefunctionSignHolonomy ∧
  QuantumToMacroDeductionBridge p

/-- Pillars 1–6 constrain the observation models; layer 0 and pillar 7 constrain
 each point of the physical parameter cone, not just a fitted parameter value. -/
def UniversalGeneralPhenomenonTheory (p : LockedMasterParameters) : Prop :=
  QuantumFirstPrinciplesFoundation p ∧
  MeasurementLattice ∧ FilamentarySeparation ∧ CriterionObstruction ∧
  ContactPermutationDependence ∧ ProtocolOrder ∧ HolonomyObstruction ∧ MasterCorollaries p

/-- The same surjective parameter map supplies the universal theory and every
slice. The static curves also retain their strict curvature on the physical ray. -/
def ExpectedUnifiedExplanationType (M : Type) (SliceObs : M → ℕ → ℝ → ℝ) (Regime_1 : M → Prop) (Regime_2 : M → Prop) (Regime_3 : M → Prop) (Regime_4 : M → Prop) : Prop :=
  ∃ paramProj : M → LockedMasterParameters, Function.Surjective paramProj ∧
    (∀ m : M,
      UniversalGeneralPhenomenonTheory (paramProj m) ∧
      (Regime_1 m → (∃ (S_stiff : ℝ) (P_ext : ℝ) (B_ext : ℝ), ((0 : ℝ) ≤ S_stiff) ∧ ((0 : ℝ) ≤ P_ext) ∧ ((0 : ℝ) ≤ B_ext) ∧ (∀ x : ℝ, ((0 : ℝ) ≤ x) → LockedMasterPostulate (paramProj m) S_stiff P_ext B_ext x (SliceObs m (0 : ℕ) x))) ∧ RegimePhenomenon_1 (SliceObs m (0 : ℕ))) ∧
      (Regime_2 m → (∃ (S_stiff : ℝ), ((0 : ℝ) ≤ S_stiff) ∧ (∀ x : ℝ, ((0 : ℝ) ≤ x) → LockedMasterPostulate (paramProj m) S_stiff x ((0 : ℝ)) (SliceObs m (1 : ℕ) x) ((0 : ℝ)))) ∧ RegimePhenomenon_2 (SliceObs m (1 : ℕ)) ∧ StrictConcaveOn ℝ (Set.Ici 0) (SliceObs m 1)) ∧
      (Regime_3 m → (∃ (S_stiff : ℝ), ((0 : ℝ) ≤ S_stiff) ∧ (∀ x : ℝ, ((0 : ℝ) ≤ x) → LockedMasterPostulate (paramProj m) S_stiff ((0 : ℝ)) x (SliceObs m (2 : ℕ) x) ((0 : ℝ)))) ∧ RegimePhenomenon_3 (SliceObs m (2 : ℕ)) ∧ StrictConvexOn ℝ (Set.Ici 0) (SliceObs m 2)) ∧
      (Regime_4 m → (∀ x : ℝ, ((0 : ℝ) ≤ x) → LockedMasterPostulate (paramProj m) x ((0 : ℝ)) ((0 : ℝ)) (SliceObs m (3 : ℕ) x) ((0 : ℝ))) ∧ RegimePhenomenon_4 (SliceObs m (3 : ℕ)) ∧ StrictConcaveOn ℝ (Set.Ici 0) (SliceObs m 3)))

end LockedSpec

namespace CandidateSubmission

abbrev CandidateMechanism := LockedSpec.LockedMasterParameters

noncomputable def canonicalWitness : CandidateMechanism :=
  ⟨1, 1, 1, 1, by norm_num, by norm_num, by norm_num, by norm_num⟩

/-- Slices 0–2 use unit stiffness. Slice 0 scans temperature at zero pressure
and field; slices 1–3 scan pressure, field and stiffness at stationarity. -/
noncomputable def MasterObservable (m : CandidateMechanism) (regimeIdx : ℕ) (x : ℝ) : ℝ :=
  match regimeIdx with
  | 0 => (m.T_cap - x - m.T_cap * x) / (m.tau_rel * m.T_cap)
  | 1 => (1 + m.alpha_P * x) * m.T_cap / ((1 + m.alpha_P * x) + m.T_cap)
  | 2 => m.T_cap / (1 + m.T_cap * (1 + m.beta_B * x))
  | _ => x * m.T_cap / (x + m.T_cap)

theorem mechanism_nonvacuous : Nonempty CandidateMechanism := ⟨canonicalWitness⟩

/-- All four experiments are available at every point of the parameter cone. -/
def Regime_1 (_m : CandidateMechanism) : Prop := True

def Regime_2 (_m : CandidateMechanism) : Prop := True

def Regime_3 (_m : CandidateMechanism) : Prop := True

def Regime_4 (_m : CandidateMechanism) : Prop := True

theorem regime_1_nonvacuous : Nonempty { m : CandidateMechanism // Regime_1 m } :=
  ⟨⟨canonicalWitness, trivial⟩⟩

theorem regime_2_nonvacuous : Nonempty { m : CandidateMechanism // Regime_2 m } :=
  ⟨⟨canonicalWitness, trivial⟩⟩

theorem regime_3_nonvacuous : Nonempty { m : CandidateMechanism // Regime_3 m } :=
  ⟨⟨canonicalWitness, trivial⟩⟩

theorem regime_4_nonvacuous : Nonempty { m : CandidateMechanism // Regime_4 m } :=
  ⟨⟨canonicalWitness, trivial⟩⟩

open LockedSpec Filter

/-! Finite observation models. -/

private theorem readout_bounds (S : AbstractSpecimen) (τ : Fin (S.n + 1) → ℝ) :
    (seriesFloorModality S τ ≤ percolationPathModality S τ ∧
      percolationPathModality S τ ≤ onsetUpperModality S τ) ∧
    (seriesFloorModality S τ ≤ bulkCalorimetricModality S τ ∧
      bulkCalorimetricModality S τ ≤ onsetUpperModality S τ) := by
  have hlo (i) : seriesFloorModality S τ ≤ τ i :=
    Finset.inf'_le τ (Finset.mem_univ i)
  have hhi (i) : τ i ≤ onsetUpperModality S τ :=
    Finset.le_sup' τ (Finset.mem_univ i)
  constructor
  · obtain ⟨γ, _, hγ⟩ := Finset.exists_mem_eq_sup' S.hpaths (fun g => g.val.inf' g.property τ)
    obtain ⟨i, _, hi⟩ := Finset.exists_mem_eq_inf' γ.property τ
    unfold percolationPathModality
    rw [hγ, hi]
    exact ⟨hlo i, hhi i⟩
  · have hw : 0 < ∑ i, S.w i := Finset.sum_pos (fun i _ => S.hw i) Finset.univ_nonempty
    unfold bulkCalorimetricModality
    rw [le_div_iff₀ hw, div_le_iff₀ hw, mul_comm (seriesFloorModality S τ),
      mul_comm (onsetUpperModality S τ), Finset.sum_mul, Finset.sum_mul]
    exact ⟨Finset.sum_le_sum (fun i _ => mul_le_mul_of_nonneg_left (hlo i) (S.hw i).le),
      Finset.sum_le_sum (fun i _ => mul_le_mul_of_nonneg_left (hhi i) (S.hw i).le)⟩

private theorem measurement_lattice : MeasurementLattice := by
  refine ⟨readout_bounds, ?_⟩
  intro S τ h
  have he : onsetUpperModality S τ ≤ seriesFloorModality S τ :=
    Finset.sup'_le _ τ (fun i _ => Finset.le_inf' _ τ (fun j _ => (h i j).le))
  obtain ⟨⟨a, b⟩, ⟨c, d⟩⟩ := readout_bounds S τ
  exact ⟨le_antisymm a (b.trans he),
    le_antisymm (b.trans (he.trans c)) (d.trans (he.trans a)), le_antisymm d (he.trans c)⟩

/-- Two sites with independently chosen weights and a single conducting site j. -/
private noncomputable def pairSpec (u v : ℝ) (hu : 0 < u) (hv : 0 < v) (j : Fin 2) :
    AbstractSpecimen where
  n := 1
  w := ![u, v]
  hw := by simp [Fin.forall_fin_two, hu, hv]
  paths := {⟨{j}, Finset.singleton_nonempty _⟩}
  hpaths := Finset.singleton_nonempty _

private theorem pair_path {u v : ℝ} (hu : 0 < u) (hv : 0 < v) (j : Fin 2) (τ : Fin 2 → ℝ) :
    percolationPathModality (pairSpec u v hu hv j) τ = τ j := by
  simp [percolationPathModality, pairSpec]

private theorem pair_extrema {u v l r : ℝ} (hu : 0 < u) (hv : 0 < v) (j : Fin 2) (h : l ≤ r) :
    seriesFloorModality (pairSpec u v hu hv j) ![l, r] = l ∧
    onsetUpperModality (pairSpec u v hu hv j) ![l, r] = r := by
  have hlo : ∀ i : Fin 2, l ≤ ![l, r] i := Fin.forall_fin_two.mpr ⟨le_rfl, h⟩
  have hhi : ∀ i : Fin 2, ![l, r] i ≤ r := Fin.forall_fin_two.mpr ⟨h, le_rfl⟩
  exact ⟨le_antisymm (Finset.inf'_le ![l, r] (Finset.mem_univ (0 : Fin 2)))
    (Finset.le_inf' _ _ (fun i _ => hlo i)),
    le_antisymm (Finset.sup'_le _ _ (fun i _ => hhi i))
      (Finset.le_sup' ![l, r] (Finset.mem_univ (1 : Fin 2)))⟩

private theorem pair_mean {u v : ℝ} (hu : 0 < u) (hv : 0 < v) (j : Fin 2) (l r : ℝ) :
    bulkCalorimetricModality (pairSpec u v hu hv j) ![l, r] = (u * l + v * r) / (u + v) := by
  change (∑ i : Fin 2, ![u, v] i * ![l, r] i) / (∑ i : Fin 2, ![u, v] i) = _
  rw [Fin.sum_univ_two, Fin.sum_univ_two]
  rfl

private theorem filamentary_separation : FilamentarySeparation := by
  intro l r ε hlr hε
  have hd := sub_pos.mpr hlr
  obtain ⟨hlo, hhi⟩ := pair_extrema hd hε 1 hlr.le
  refine ⟨pairSpec (r - l) ε hd hε 1, ![l, r], pair_path hd hε 1 _, hhi, ?_, hlo⟩
  rw [pair_mean, div_lt_iff₀ (add_pos hd hε)]
  linarith only [sq_pos_of_pos hε]

private theorem criterion_obstruction : CriterionObstruction := by
  let S := pairSpec 1 1 one_pos one_pos 0
  let τ₁ : Fin 2 → ℝ := ![30, 63]
  let τ₂ : Fin 2 → ℝ := ![37, 56]
  have ho₁ : onsetUpperModality S τ₁ = 63 :=
    (pair_extrema one_pos one_pos 0 (show (30 : ℝ) ≤ 63 by norm_num)).2
  have ho₂ : onsetUpperModality S τ₂ = 56 :=
    (pair_extrema one_pos one_pos 0 (show (37 : ℝ) ≤ 56 by norm_num)).2
  have hp₁ : percolationPathModality S τ₁ = 30 := pair_path one_pos one_pos 0 τ₁
  have hp₂ : percolationPathModality S τ₂ = 37 := pair_path one_pos one_pos 0 τ₂
  have ho : onsetUpperModality S τ₂ < onsetUpperModality S τ₁ := by rw [ho₁, ho₂]; norm_num
  have hp : percolationPathModality S τ₁ < percolationPathModality S τ₂ := by
    rw [hp₁, hp₂]; norm_num
  refine ⟨⟨S, τ₁, S, τ₂, ho₁, hp₁, ho₂, hp₂, ho, hp⟩, ?_⟩
  rintro ⟨score, g, f, hg, hf, h⟩
  rw [(h S τ₂).1, (h S τ₁).1] at ho
  rw [(h S τ₁).2, (h S τ₂).2] at hp
  rcases le_total (score S τ₁) (score S τ₂) with hle | hle
  · exact ho.not_ge (hg hle)
  · exact hp.not_ge (hf hle)

private theorem contact_dependence : ContactPermutationDependence := by
  let A := pairSpec 1 1 one_pos one_pos 1
  let B := pairSpec 1 1 one_pos one_pos 0
  let τ : Fin 2 → ℝ := ![220, 244]
  refine ⟨A, τ, B.paths, B.hpaths, rfl, rfl, ?_, pair_path one_pos one_pos 1 τ,
    pair_path one_pos one_pos 0 τ, rfl, rfl⟩
  change A.paths ≠ B.paths
  simp [A, B, pairSpec]

private theorem protocol_order : ProtocolOrder := by
  constructor
  · intro k T H hk hH he
    have hc := congrArg PinnedState.trappedFlux (congrFun he ⟨0, 0, 0⟩)
    change k / (1 + k) * 0 = k / (1 + k) * H at hc
    rw [mul_zero] at hc
    exact (mul_pos (div_pos hk (add_pos one_pos hk)) hH).ne hc
  · intro T H
    funext s
    simp [Function.comp_apply, fieldProtocol, coolProtocol]

private theorem holonomy_obstruction : HolonomyObstruction := by
  constructor
  · intro d hd
    have hn := not_lt.mpr (neg_nonpos.mpr hd.le)
    norm_num [ringHolonomy, hd, hn]
  · rintro ⟨Φ, h⟩
    have hp := h [1, 1, 1] (by simp)
    have hn := h [-1, -1, -1] (by simp)
    norm_num [ringHolonomy, gapModuli] at hp hn
    linarith

/-! The master equation on the entire positive parameter cone. -/

private theorem loss_pos (p : CandidateMechanism) {B : ℝ} (hB : 0 ≤ B) :
    0 < p.T_cap * (1 + p.beta_B * B) :=
  mul_pos p.h_T_cap (add_pos_of_pos_of_nonneg one_pos (mul_nonneg p.h_beta_B.le hB))

/-- Eliminate the static postulate without assuming a bound on the unknown temperature. -/
private theorem stationary_iff (p : CandidateMechanism) {S P B : ℝ}
    (hA : 0 ≤ S + p.alpha_P * P) (hB : 0 ≤ B) (T : ℝ) :
    LockedMasterPostulate p S P B T 0 ↔
      T = (S + p.alpha_P * P) * p.T_cap /
        ((S + p.alpha_P * P) + p.T_cap * (1 + p.beta_B * B)) := by
  rw [eq_div_iff (add_pos_of_nonneg_of_pos hA (loss_pos p hB)).ne']
  unfold LockedMasterPostulate
  constructor <;> intro h <;> linarith only [h]

private theorem master_corollaries (p : CandidateMechanism) : MasterCorollaries p := by
  have hC := p.h_T_cap
  have hα := p.h_alpha_P
  have hβ := p.h_beta_B
  have hD := mul_pos p.h_tau_rel hC
  constructor
  · intro S P B hS hP hB
    have hA := add_nonneg hS (mul_nonneg hα.le hP)
    have hL := loss_pos p hB
    have hd := add_pos_of_nonneg_of_pos hA hL
    constructor
    · exact ⟨_, (stationary_iff p hA hB _).mpr rfl, fun T hT => (stationary_iff p hA hB T).mp hT⟩
    · intro T hT
      rw [(stationary_iff p hA hB T).mp hT]
      refine ⟨div_nonneg (mul_nonneg hA hC.le) hd.le, ?_, ?_⟩
      · rw [div_lt_iff₀ hd]
        linarith only [mul_pos hC hL]
      · rintro ⟨_, hP'⟩
        exact div_pos (mul_pos (add_pos_of_nonneg_of_pos hS (mul_pos hα hP')) hC) hd
  · intro S P B T₁ T₂ d₁ d₂ h₁ h₂
    unfold LockedMasterPostulate at h₁ h₂
    unfold decayRate
    rw [← neg_div, div_mul_eq_mul_div, eq_div_iff hD.ne']
    linarith only [h₁, h₂]
  · intro S P B
    refine ⟨?_, div_pos hα hD⟩
    simpa only [decayRate, mul_one] using
      ((((hasDerivAt_id' P).const_mul p.alpha_P).const_add S).add_const
        (p.T_cap * (1 + p.beta_B * B))).div_const (p.tau_rel * p.T_cap)
  · intro S P B₁ B₂ T₁ T₂ I κ hS hP hB hlt hκ h₁ h₂
    have hA := add_pos_of_pos_of_nonneg hS (mul_nonneg hα.le hP)
    have hT : T₂ < T₁ := by
      rw [(stationary_iff p hA.le hB T₁).mp h₁, (stationary_iff p hA.le (hB.trans hlt.le) T₂).mp h₂]
      apply div_lt_div_of_pos_left (mul_pos hA hC) (add_pos hA (loss_pos p hB))
      linarith only [mul_pos hC (mul_pos hβ (sub_pos.mpr hlt))]
    exact ⟨hT, sub_lt_sub_left (mul_lt_mul_of_pos_left hT hκ) I⟩
  · intro q hcap ha hb S P B T₁ T₂ hA hB h₁ h₂
    have hA' : 0 < S + q.alpha_P * P := by rw [← ha]; exact hA
    rw [(stationary_iff p hA.le hB T₁).mp h₁, (stationary_iff q hA'.le hB T₂).mp h₂,
      div_lt_div_iff₀ (add_pos hA (loss_pos p hB)) (add_pos hA' (loss_pos q hB)), ← ha, ← hb]
    linarith only [mul_pos (sq_pos_of_pos hA) (sub_pos.mpr hcap)]
  · intro q _ _ _
    -- Raise the first drive to the ceiling, leaving the second at half that drive.
    let S := p.T_cap / 2
    have hS : 0 < S := half_pos hC
    have hP := div_pos hS hα
    have hA : 0 ≤ S + q.alpha_P * 0 := by simpa using hS.le
    refine ⟨S, S / p.alpha_P, 0, S, S * q.T_cap / (S + q.T_cap), hS, hP.le, le_rfl,
      hP.ne', ?_, ?_, ?_⟩
    · unfold LockedMasterPostulate
      rw [mul_div_cancel₀ _ hα.ne']
      dsimp [S]
      ring
    · rw [stationary_iff q hA le_rfl]
      simp
    · rw [div_lt_iff₀ (add_pos hS q.h_T_cap)]
      linarith only [sq_pos_of_pos hS]

/-! Reduction of the two sectors and the paired spectrum. -/

private theorem sector_reduction : TwoSectorVirtualAttraction := by
  constructor
  · intro ξ U g d E u v hE hu hv
    have hd := sub_pos.mpr hE
    field_simp
    linear_combination (2 * ξ + d - E) * hu - g * hv
  · intro U g d _ hd h
    have hl := (lt_div_iff₀ hd).mpr h
    exact ⟨sub_neg.mpr hl, sub_pos.mpr hl⟩
  · intro K m n hK hm hmn
    exact Real.sqrt_lt_sqrt (div_pos hK (hm.trans hmn)).le (div_lt_div_of_pos_left hK hm hmn)

private noncomputable def phase (θ : ℝ) : ℂ := Complex.exp (Complex.I * (θ : ℂ))

private theorem phase_norm (θ : ℝ) : Complex.normSq (phase θ) = 1 := by
  rw [Complex.normSq_eq_norm_sq, phase, Complex.norm_exp_I_mul_ofReal, one_pow]

private theorem phase_unit (θ : ℝ) : phase θ * (starRingEnd ℂ) (phase θ) = 1 := by
  rw [Complex.mul_conj, phase_norm, Complex.ofReal_one]

private theorem gauge_diagonal (θ : ℝ) :
    unitaryPhaseGauge θ = !![phase (θ / 2), 0; 0, star (phase (θ / 2))] := by
  simp only [unitaryPhaseGauge, phase, Complex.star_def, ← Complex.exp_conj,
    map_mul, Complex.conj_I, Complex.conj_ofReal]

private theorem spinor_spectrum : SpinorPairingSpectrum := by
  constructor
  · intro ξ Δ
    apply Matrix.ext
    intro i j
    fin_cases i <;> fin_cases j <;> simp [pairSpinorMatrix]
  · intro ξ Δ
    simp [Matrix.trace_fin_two, pairSpinorMatrix]
  · intro ξ Δ
    simp [Matrix.det_fin_two, pairSpinorMatrix, Complex.mul_conj]
    ring
  · intro ξ Δ
    apply Matrix.ext
    intro i j
    fin_cases i <;> fin_cases j <;>
      simp [Matrix.mul_apply, Fin.sum_univ_two, pairSpinorMatrix, ← Complex.mul_conj] <;> ring
  · intro ξ Δ
    refine ⟨Real.sqrt_le_sqrt (le_add_of_nonneg_left (sq_nonneg ξ)), ?_⟩
    rintro rfl
    simp
  · intro θ
    rw [gauge_diagonal]
    apply Matrix.ext
    intro i j
    fin_cases i <;> fin_cases j <;>
      simp [Matrix.mul_apply, Fin.sum_univ_two, phase_unit]
    rw [mul_comm, phase_unit]
  · intro ξ θ Δ
    have hdouble : Complex.exp (Complex.I * (θ : ℂ)) = phase (θ / 2) * phase (θ / 2) := by
      unfold phase
      rw [← Complex.exp_add, Complex.ofReal_div, Complex.ofReal_ofNat]
      congr 1
      ring
    rw [gauge_diagonal, hdouble]
    apply Matrix.ext
    intro i j
    fin_cases i <;> fin_cases j <;>
      simp [Matrix.mul_apply, Fin.sum_univ_two, pairSpinorMatrix, star_mul]
    · rw [mul_right_comm, phase_unit, one_mul]
    · ring
    · ring
    · rw [mul_right_comm, mul_comm (starRingEnd ℂ _), phase_unit, one_mul]
  · intro θ Δ
    change Complex.normSq (phase θ * Δ) = _
    rw [Complex.normSq_mul, phase_norm, one_mul]

/-! The thermal gap is a zero of the response minus the gap. -/

/-- A falling derivative excludes a positive zero at or below the critical slope.
Above it, a negative endpoint gives exactly one positive zero on the whole ray. -/
private theorem gap_crossing {r d : ℝ → ℝ} (hr : r 0 = 0)
    (hd : ∀ x, HasDerivAt r (d x) x) (hfall : ∀ x y, 0 ≤ x → x < y → d y < d x) :
    (d 0 ≤ 0 → ∀ x, 0 < x → r x < 0) ∧
    (0 < d 0 → ∀ b, 0 < b → r b < 0 → ∃! x, 0 < x ∧ r x = 0) := by
  have hc : Continuous r := continuous_iff_continuousAt.mpr fun x => (hd x).continuousAt
  have secant {x y : ℝ} (h : x < y) :=
    exists_hasDerivAt_eq_slope r d h hc.continuousOn (fun z _ => hd z)
  constructor
  · intro h x hx
    obtain ⟨u, hu, he⟩ := secant hx
    have hneg := (hfall 0 u le_rfl hu.1).trans_le h
    rw [he, hr, sub_zero, sub_zero, div_lt_iff₀ hx, zero_mul] at hneg
    exact hneg
  · intro h b hb hrb
    have start : ∀ᶠ x in nhdsWithin (0 : ℝ) (Set.Ioi 0), 0 < x ∧ x < b ∧ 0 < r x := by
      filter_upwards [self_mem_nhdsWithin, (eventually_lt_nhds hb).filter_mono nhdsWithin_le_nhds,
        (hd 0).tendsto_slope_zero_right.eventually_const_lt h] with x hx hxb hs
      simp only [zero_add, hr, sub_zero, smul_eq_mul] at hs
      exact ⟨hx, hxb, (mul_pos_iff_of_pos_left (inv_pos.mpr hx)).mp hs⟩
    obtain ⟨a, ha, hab, hra⟩ := start.exists
    obtain ⟨x, hx, hrx⟩ := intermediate_value_Icc' hab.le hc.continuousOn
      (show (0 : ℝ) ∈ Set.Icc (r b) (r a) from ⟨hrb.le, hra.le⟩)
    have hx' := ha.trans_le hx.1
    have exclude (u v : ℝ) (hu : 0 < u) (hru : r u = 0) (hrv : r v = 0) (huv : u < v) : False := by
      obtain ⟨s, hs, hds⟩ := secant hu
      obtain ⟨t, ht, hdt⟩ := secant huv
      have hlt := hfall s t hs.1.le (hs.2.trans ht.1)
      rw [hds, hdt, hr, hru, hrv, sub_self, zero_div, zero_div] at hlt
      exact lt_irrefl _ hlt
    refine ⟨x, ⟨hx', hrx⟩, ?_⟩
    rintro y ⟨hy, hry⟩
    exact le_antisymm (le_of_not_gt (exclude x y hx' hrx hry))
      (le_of_not_gt (exclude y x hy hry hrx))

private noncomputable def gapResidual (g β x : ℝ) : ℝ :=
  g / 2 * quantumThermalImbalance β x - x

private noncomputable def gapSlope (g β x : ℝ) : ℝ :=
  g * β * (Real.exp (β * x) / (Real.exp (β * x) + 1) ^ 2) - 1

private theorem gap_derivative (g β x : ℝ) : HasDerivAt (gapResidual g β) (gapSlope g β x) x := by
  have he := ((hasDerivAt_id' x).const_mul β).exp
  have hq := (he.sub_const 1).div (he.add_const 1) (add_pos (Real.exp_pos _) one_pos).ne'
  convert (hq.const_mul (g / 2)).sub (hasDerivAt_id' x) using 1
  · rfl
  · unfold gapSlope
    ring

private theorem gap_slope_falls {g β : ℝ} (hg : 0 < g) (hβ : 0 < β)
    (x y : ℝ) (hx : 0 ≤ x) (hxy : x < y) : gapSlope g β y < gapSlope g β x := by
  unfold gapSlope
  rw [sub_lt_sub_iff_right]
  apply mul_lt_mul_of_pos_left _ (mul_pos hg hβ)
  rw [div_lt_div_iff₀ (by positivity) (by positivity)]
  have hdiff := sub_pos.mpr (Real.exp_lt_exp.mpr (mul_lt_mul_of_pos_left hxy hβ))
  have hprod : 1 < Real.exp (β * x) * Real.exp (β * y) := by
    rw [← Real.exp_add, Real.one_lt_exp_iff]
    exact add_pos_of_nonneg_of_pos (mul_nonneg hβ.le hx) (mul_pos hβ (hx.trans_lt hxy))
  linarith only [mul_pos hdiff (sub_pos.mpr hprod)]

private theorem thermal_pairing : QuantumThermalPairingBifurcation := by
  constructor
  · intro β x
    unfold quantumThermalImbalance
    rw [add_comm (1 : ℝ)]
    have h := add_pos (Real.exp_pos (β * x)) one_pos
    field_simp
    ring
  · intro g k T hg hk hT cap β
    have hβ : 0 < β := div_pos one_pos (mul_pos hk hT)
    have hg₂ := half_pos hg
    have hzero : gapResidual g β 0 = 0 := by simp [gapResidual, quantumThermalImbalance]
    have hd : gapSlope g β 0 = g / (4 * k * T) - 1 := by
      simp only [gapSlope, mul_zero, Real.exp_zero, β]
      field_simp
      ring
    obtain ⟨hwarm, hcold⟩ := gap_crossing hzero (gap_derivative g β) (gap_slope_falls hg hβ)
    have bound (x : ℝ) : g / 2 * quantumThermalImbalance β x < g / 2 := by
      apply mul_lt_of_lt_one_right hg₂
      unfold quantumThermalImbalance
      rw [div_lt_one (by positivity)]
      linarith
    constructor
    · intro h x hx
      have hle : gapSlope g β 0 ≤ 0 := by
        rw [hd, sub_nonpos, div_le_iff₀ (by positivity)]
        rw [show cap = g / (4 * k) from rfl, div_le_iff₀ (by positivity)] at h
        linarith only [h]
      exact sub_neg.mp (hwarm hle x hx)
    · intro h
      have hgt : 0 < gapSlope g β 0 := by
        rw [hd, sub_pos, lt_div_iff₀ (by positivity)]
        rw [show cap = g / (4 * k) from rfl, lt_div_iff₀ (by positivity)] at h
        linarith only [h]
      obtain ⟨x, ⟨hx, he⟩, hu⟩ := hcold hgt _ hg₂ (sub_neg.mpr (bound _))
      refine ⟨⟨x, ⟨hx, (eq_of_sub_eq_zero he).symm⟩, ?_⟩, ?_⟩
      · rintro y ⟨hy, hey⟩
        exact hu y ⟨hy, sub_eq_zero.mpr hey.symm⟩
      · intro y _ hey
        exact hey.trans_lt (bound y)

/-! Phase response and sign around a three-link loop. -/

private theorem screening_derivative (κ B z : ℝ) :
    HasDerivAt (magneticScreeningProfile κ B) (-κ * magneticScreeningProfile κ B z) z := by
  unfold magneticScreeningProfile
  rw [show -κ * (B * Real.exp (-κ * z)) = B * (Real.exp (-κ * z) * (-κ * 1)) by ring]
  exact ((hasDerivAt_id' z).const_mul (-κ)).exp.const_mul B

private theorem gauge_response : GaugeKineticStiffnessAndScreening := by
  constructor
  · intro n a b P φ
    have hd := (Real.hasDerivAt_cos φ).const_mul (-2 * n * (a + b * P))
    rw [show -2 * n * (a + b * P) * -Real.sin φ = 2 * n * (a + b * P) * Real.sin φ by ring] at hd
    exact hd
  · intro n a b P φ hn ha hb hP hφ hπ
    exact mul_pos (mul_pos (mul_pos two_pos hn) (add_pos_of_nonneg_of_pos ha (mul_pos hb hP)))
      (Real.sin_pos_of_pos_of_lt_pi hφ hπ)
  · intro n a b P
    have hd := (Real.hasDerivAt_sin 0).const_mul (2 * n * (a + b * P))
    rw [Real.cos_zero, mul_one] at hd
    exact hd
  · intro n a b P k _
    unfold quantumPhaseStiffness
    ring
  · intro c D hc hD κ B
    have hκ : 0 < κ := Real.sqrt_pos.mpr (mul_pos hc hD)
    constructor
    · intro z
      have hd := screening_derivative κ B z
      refine ⟨?_, hd⟩
      have he : c * D = -κ * -κ := by
        rw [neg_mul_neg, ← sq]
        exact (Real.sq_sqrt (mul_pos hc hD).le).symm
      rw [he, mul_assoc]
      exact hd.const_mul (-κ)
    · have hz : Tendsto (fun z : ℝ => -κ * z) atTop atBot :=
        Tendsto.const_mul_atTop_of_neg (neg_neg_of_pos hκ) tendsto_id
      have ht := (Real.tendsto_exp_atBot.comp hz).const_mul B
      rw [mul_zero] at ht
      exact ht

private theorem sign_loop : AnisotropicWavefunctionSignHolonomy := by
  have shift (d a θ : ℝ) :
      quadrupolarPairWave d a (θ + Real.pi / 2) = -quadrupolarPairWave d a θ := by
    unfold quadrupolarPairWave
    rw [show 2 * (θ + Real.pi / 2 - a) = 2 * (θ - a) + Real.pi by ring,
      Real.cos_add_pi, mul_neg]
  refine ⟨shift, ?_, ?_⟩
  · intro d a
    rw [Fin.sum_univ_four]
    norm_num
    have hs : quadrupolarPairWave d a (Real.pi / 2) = -quadrupolarPairWave d a 0 := by
      simpa only [zero_add] using shift d a 0
    rw [show 3 * (Real.pi / 2) = 2 * (Real.pi / 2) + Real.pi / 2 by ring, shift, hs]
    ring
  · intro t d ht hd
    have hz : quadrupolarPairWave d 0 0 = d := by simp [quadrupolarPairWave]
    have hr : quadrupolarPairWave d (Real.pi / 2) 0 = -d := by
      unfold quadrupolarPairWave
      rw [show 2 * (0 - Real.pi / 2) = -Real.pi by ring, Real.cos_neg, Real.cos_pi, mul_neg_one]
    have hn : interGrainCoupling t d 0 (Real.pi / 2) 0 < 0 := by
      rw [interGrainCoupling, hz, hr]
      exact mul_neg_of_pos_of_neg (mul_pos ht hd) (neg_neg_of_pos hd)
    refine ⟨?_, hn, ?_⟩
    · rw [interGrainCoupling, hz]
      exact mul_pos (mul_pos ht hd) hd
    · norm_num [ringHolonomy, not_lt.mpr hn.le]

/-! Construct a microscopic realization of each point of the parameter cone. -/

private noncomputable def liftModel (p : CandidateMechanism) : QuantumMicroscopicModel where
  U_bare := 1
  g_virt := 2
  DeltaE_Q := 2
  nu_dos := 4 * p.T_cap
  n_pair := 1 / 2
  t_hopP := p.alpha_P
  gamma_0 := 1 / p.tau_rel
  mu_pair := p.beta_B * (1 / p.tau_rel)
  k_B := 1
  h_U_pos := one_pos
  h_DeltaE := two_pos
  h_attract := by norm_num
  h_nu := mul_pos (by norm_num) p.h_T_cap
  h_npair := by norm_num
  h_thopP := p.h_alpha_P
  h_gamma := div_pos one_pos p.h_tau_rel
  h_mu := mul_pos p.h_beta_B (div_pos one_pos p.h_tau_rel)
  h_kB := one_pos

private theorem lift_exact (p : CandidateMechanism) : quantumToMacro (liftModel p) = p := by
  cases p with
  | mk C τ α β hC hτ hα hβ =>
    simp only [quantumToMacro, liftModel]
    congr 1 <;> field_simp
    ring

private theorem normalized_balance {γ c : ℝ} (hγ : 0 < γ) (hc : 0 < c) (A L C v : ℝ) :
    (v = γ * (A / c) * (1 - C) - γ * L * C) ↔
    (1 / γ * c * (c * v) = A * (c - c * C) - c * L * (c * C)) := by
  have he : 1 / γ * c * (c * (γ * (A / c) * (1 - C) - γ * L * C)) =
      A * (c - c * C) - c * L * (c * C) := by
    field_simp
  rw [← he]
  exact ⟨fun h => by rw [h], fun h => mul_left_cancel₀ hc.ne' (mul_left_cancel₀ (by positivity) h)⟩

private theorem micro_bridge (p : CandidateMechanism) : QuantumToMacroDeductionBridge p := by
  have onto : Function.Surjective quantumToMacro := fun q => ⟨liftModel q, lift_exact q⟩
  refine ⟨⟨onto p, onto⟩, ?_, ?_, ?_⟩
  · intro ε hε
    refine ⟨liftModel p, ε / 2, lift_exact p, half_pos hε, ?_⟩
    norm_num [liftModel]
    linarith
  · intro q t ε T _ ht hε he
    let S := 2 * q.n_pair * t / q.k_B
    have hS : 0 < S := div_pos (mul_pos (mul_pos two_pos q.h_npair) ht) q.h_kB
    have hA : 0 ≤ S + p.alpha_P * 0 := by simpa using hS.le
    have hT := (stationary_iff p hA (le_refl 0) T).mp he
    simp only [mul_zero, add_zero, mul_one] at hT
    rw [hT]
    have hd := add_pos hS p.h_T_cap
    refine ⟨div_pos (mul_pos hS p.h_T_cap) hd, lt_trans ?_ hε⟩
    change S * p.T_cap / (S + p.T_cap) < S
    rw [div_lt_iff₀ hd]
    linarith only [sq_pos_of_pos hS]
  · intro q hq S P B C v
    subst p
    exact normalized_balance q.h_gamma (quantumToMacro q).h_T_cap
      (S + (quantumToMacro q).alpha_P * P) (1 + (quantumToMacro q).beta_B * B) C v

private theorem quantum_foundation (p : CandidateMechanism) : QuantumFirstPrinciplesFoundation p :=
  ⟨sector_reduction, spinor_spectrum, thermal_pairing, gauge_response, sign_loop, micro_bridge p⟩

private theorem universal_theory (p : CandidateMechanism) : UniversalGeneralPhenomenonTheory p :=
  ⟨quantum_foundation p, measurement_lattice, filamentary_separation, criterion_obstruction,
    contact_dependence, protocol_order, holonomy_obstruction, master_corollaries p⟩

/-! Static shape laws. Each curvature proof uses exact adjacent secant slopes. -/

private theorem reciprocal_shape {n d k : ℝ} (hn : 0 < n) (hd : 0 < d) (hk : 0 < k) :
    let r := fun x : ℝ => n / (d + k * x)
    Tendsto r atTop (nhds 0) ∧ StrictAntiOn r (Set.Ici 0) ∧ StrictConvexOn ℝ (Set.Ici 0) r := by
  intro r
  have hpos (x : ℝ) (hx : 0 ≤ x) : 0 < d + k * x :=
    add_pos_of_pos_of_nonneg hd (mul_nonneg hk.le hx)
  have hinc (x y : ℝ) (hxy : x < y) : d + k * x < d + k * y := by
    linarith only [mul_lt_mul_of_pos_left hxy hk]
  have secant (x y : ℝ) (hx : 0 ≤ x) (hxy : x < y) :
      (r y - r x) / (y - x) = -(n * k / ((d + k * x) * (d + k * y))) := by
    have h₁ := hpos x hx
    have h₂ := hpos y (hx.trans hxy.le)
    have h₃ := sub_pos.mpr hxy
    dsimp [r]
    field_simp
    ring
  refine ⟨?_, ?_, ?_⟩
  · have htop : Tendsto (fun x : ℝ => d + k * x) atTop atTop :=
      tendsto_const_nhds.add_atTop (Tendsto.const_mul_atTop hk tendsto_id)
    exact htop.const_div_atTop n
  · intro x hx y _ hxy
    exact div_lt_div_of_pos_left hn (hpos x hx) (hinc x y hxy)
  · apply strictConvexOn_of_slope_strict_mono_adjacent (convex_Ici _)
    intro x y z hx _ hxy hyz
    have hy := (Set.mem_Ici.mp hx).trans hxy.le
    rw [secant x y hx hxy, secant y z hy hyz]
    apply neg_lt_neg
    apply div_lt_div_of_pos_left (mul_pos hn hk) (mul_pos (hpos x hx) (hpos y hy))
    rw [mul_comm (d + k * x)]
    exact mul_lt_mul_of_pos_left (hinc x z (hxy.trans hyz)) (hpos y hy)

/-- Pressure and stiffness are affine drives with different intercepts. The
    complement to the common ceiling is a positive reciprocal on the ray. -/
private theorem saturation_shape {c a b : ℝ} (hc : 0 < c) (ha : 0 < a) (hb : 0 ≤ b) :
    let f := fun x : ℝ => (b + a * x) * c / ((b + a * x) + c)
    Tendsto f atTop (nhds c) ∧ StrictMonoOn f (Set.Ici 0) ∧ StrictConcaveOn ℝ (Set.Ici 0) f := by
  intro f
  let r := fun x : ℝ => c ^ 2 / ((b + c) + a * x)
  have hd := add_pos_of_nonneg_of_pos hb hc
  have he (x : ℝ) (hx : 0 ≤ x) : f x = c - r x := by
    have hden := add_pos_of_pos_of_nonneg hd (mul_nonneg ha.le hx)
    dsimp [f, r]
    rw [show b + a * x + c = b + c + a * x by ring]
    field_simp
    ring
  obtain ⟨ht, hanti, hcv⟩ := reciprocal_shape (sq_pos_of_pos hc) hd ha
  refine ⟨?_, ?_, ?_⟩
  · have hlim := ht.const_sub c
    rw [sub_zero] at hlim
    apply hlim.congr'
    filter_upwards [eventually_ge_atTop (0 : ℝ)] with x hx
    exact (he x hx).symm
  · intro x hx y hy hxy
    rw [he x hx, he y hy]
    exact sub_lt_sub_left (hanti hx hy hxy) c
  · apply (hcv.neg.add_const c).congr
    intro x hx
    change -r x + c = f x
    rw [he x hx]
    ring

/-! Four trajectories of the same master equation. -/

private theorem transient_shape (p : CandidateMechanism) : RegimePhenomenon_1 (MasterObservable p 0) := by
  have hC := p.h_T_cap
  have hd := mul_pos p.h_tau_rel hC
  have hc : ContinuousAt (MasterObservable p 0) 0 := by
    change ContinuousAt (fun x => (p.T_cap - x - p.T_cap * x) / (p.tau_rel * p.T_cap)) 0
    fun_prop (disch := positivity)
  refine ⟨⟨_, ?_, hc.tendsto.mono_left nhdsWithin_le_nhds⟩, ?_, ?_⟩
  · simpa [MasterObservable] using div_pos hC hd
  · apply tendsto_atBot.mpr
    intro b
    filter_upwards [eventually_ge_atTop (0 : ℝ),
      eventually_ge_atTop (p.T_cap - b * (p.tau_rel * p.T_cap))] with x hx hxb
    rw [MasterObservable, div_le_iff₀ hd]
    linarith only [hxb, mul_nonneg hC.le hx]
  · intro x _ y _ hxy
    apply div_lt_div_of_pos_right _ hd
    linarith only [hxy, mul_lt_mul_of_pos_left hxy hC]

private theorem pressure_shape (p : CandidateMechanism) :
    RegimePhenomenon_2 (MasterObservable p 1) ∧ StrictConcaveOn ℝ (Set.Ici 0) (MasterObservable p 1) := by
  have hC := p.h_T_cap
  obtain ⟨ht, hm, hcc⟩ := saturation_shape hC p.h_alpha_P (zero_le_one : (0 : ℝ) ≤ 1)
  have hc : ContinuousAt (MasterObservable p 1) 0 := by
    change ContinuousAt (fun x => (1 + p.alpha_P * x) * p.T_cap / (1 + p.alpha_P * x + p.T_cap)) 0
    fun_prop (disch := simp; positivity)
  refine ⟨⟨⟨_, ?_, hc.tendsto.mono_left nhdsWithin_le_nhds⟩, ⟨_, hC, ht⟩, hm⟩, hcc⟩
  simp only [MasterObservable, mul_zero, add_zero, one_mul]
  positivity

private theorem field_shape (p : CandidateMechanism) :
    RegimePhenomenon_3 (MasterObservable p 2) ∧ StrictConvexOn ℝ (Set.Ici 0) (MasterObservable p 2) := by
  have hC := p.h_T_cap
  have he : MasterObservable p 2 =
      (fun x : ℝ => p.T_cap / ((1 + p.T_cap) + p.T_cap * p.beta_B * x)) := by
    funext x
    rw [MasterObservable]
    congr 1
    ring
  have hc : ContinuousAt (MasterObservable p 2) 0 := by
    rw [he]
    fun_prop (disch := simp; positivity)
  obtain ⟨ht, hm, hcv⟩ := reciprocal_shape hC (add_pos one_pos hC) (mul_pos hC p.h_beta_B)
  rw [← he] at ht hm hcv
  refine ⟨⟨⟨_, ?_, hc.tendsto.mono_left nhdsWithin_le_nhds⟩, ht, hm⟩, hcv⟩
  simp only [MasterObservable, mul_zero, add_zero, mul_one]
  positivity

private theorem stiffness_shape (p : CandidateMechanism) :
    RegimePhenomenon_4 (MasterObservable p 3) ∧ StrictConcaveOn ℝ (Set.Ici 0) (MasterObservable p 3) := by
  have hC := p.h_T_cap
  obtain ⟨ht, hm, hcc⟩ := saturation_shape hC (one_pos : (0 : ℝ) < 1) (le_refl (0 : ℝ))
  simp only [zero_add, one_mul] at ht hm hcc
  have hzero : MasterObservable p 3 0 = 0 := by simp [MasterObservable]
  have ratio (x : ℝ) (hx : 0 < x) : MasterObservable p 3 x / x = p.T_cap / (x + p.T_cap) := by
    change x * p.T_cap / (x + p.T_cap) / x = _
    rw [div_right_comm, mul_div_cancel_left₀ _ hx.ne']
  refine ⟨⟨⟨hzero, ?_⟩, ⟨_, hC, ht⟩, hm, ⟨1, one_pos, ?_⟩, ?_⟩, hcc⟩
  · have hc : ContinuousAt (MasterObservable p 3) 0 := by
      change ContinuousAt (fun x => x * p.T_cap / (x + p.T_cap)) 0
      fun_prop (disch := simp [hC.ne'])
    have hl := hc.tendsto
    rw [hzero] at hl
    exact hl.mono_left nhdsWithin_le_nhds
  · have hc : ContinuousAt (fun x : ℝ => p.T_cap / (x + p.T_cap)) 0 := by
      fun_prop (disch := simp [hC.ne'])
    have hl := hc.tendsto
    rw [zero_add, div_self hC.ne'] at hl
    apply (hl.mono_left nhdsWithin_le_nhds).congr'
    filter_upwards [self_mem_nhdsWithin] with x hx
    exact (ratio x hx).symm
  · intro x y hx hxy
    rw [ratio y (hx.trans hxy), ratio x hx]
    apply div_lt_div_of_pos_left hC (add_pos hx hC)
    linarith only [hxy]

theorem mechanism_explains_phenomenon :
    LockedSpec.ExpectedUnifiedExplanationType CandidateMechanism MasterObservable Regime_1 Regime_2 Regime_3 Regime_4 := by
  refine ⟨id, Function.surjective_id, ?_⟩
  intro p
  refine ⟨universal_theory p,
    fun _ => ⟨⟨1, 0, 0, zero_le_one, le_rfl, le_rfl, ?_⟩, transient_shape p⟩,
    fun _ => ⟨⟨1, zero_le_one, ?_⟩, pressure_shape p⟩,
    fun _ => ⟨⟨1, zero_le_one, ?_⟩, field_shape p⟩,
    fun _ => ⟨?_, stiffness_shape p⟩⟩
  · intro x _
    have hd := mul_pos p.h_tau_rel p.h_T_cap
    simp only [id, LockedMasterPostulate, MasterObservable, mul_zero, add_zero, one_mul, mul_one]
    exact mul_div_cancel₀ _ hd.ne'
  · intro x hx
    have hA := add_nonneg zero_le_one (mul_nonneg p.h_alpha_P.le hx)
    rw [id_eq, stationary_iff p hA (le_refl (0 : ℝ))]
    simp [MasterObservable]
  · intro x hx
    have hA : 0 ≤ 1 + p.alpha_P * 0 := by simp
    rw [id_eq, stationary_iff p hA hx]
    simp [MasterObservable]
  · intro x hx
    have hA : 0 ≤ x + p.alpha_P * 0 := by simpa using hx
    rw [id_eq, stationary_iff p hA (le_refl (0 : ℝ))]
    simp [MasterObservable]

end CandidateSubmission

end SciDiscovery.Theories.MultimodalCoherenceTransitionTheory
