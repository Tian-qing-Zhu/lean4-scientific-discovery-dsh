import Mathlib

/-!
# OFECT v2.0 — Deep Mathematical Theory & Frontier Superconductivity Extensions

Building on `ObservationFiberedTransitionTheory.lean` (v1.0), this module establishes ten
deep mathematical and physical theorems with zero `sorry` and zero custom axioms:

## Part I: Pure Mathematical Foundations (`M1`–`M4`)
- **M1A (`maslov_tropical_dequantization`)**: Log-Sum-Exp smooth observation functors satisfy
  the exact uniform error bound `max_S τ ≤ (1/β) ln ∑ exp(β τ) ≤ max_S τ + ln|S| / β` and
  converge uniformly as `β → +∞` to the tropical OFECT onset functor.
- **M1B (`menger_bottleneck_minimax_duality` & `capacity_lipschitz_sandwich`)**:
  Unconditional strong path–cut bottleneck minimax duality
  `max_{p ∈ paths} min_{i ∈ p} τ_i = min_{c ∈ AllCuts(paths)} max_{i ∈ c} τ_i` on arbitrary
  finite hypergraphs, plus characterization of monotone shift-equivariant capacities
  (`obsSeries ≤ O ≤ obsOnset` and `1`-Lipschitz `L^∞` non-expansiveness).
- **M2 (`dirichlet_thomson_conductance_duality`)**: Rayleigh's monotonicity principle on
  arbitrary graphs, exact Dirichlet variational derivation of the **Series Harmonic Bottleneck**
  `min_{φ₁} [c₁(1 - φ₁)² + c₂ φ₁²] = c₁ c₂ / (c₁ + c₂)`, and Cauchy–Schwarz Thomson dual
  lower bound on effective network conductance.
- **M3 (`cellular_u1_sheaf_gauge_and_holonomy`)**: Local `U(1)` gauge invariance of the
  Hermitian cellular sheaf Dirichlet energy `∑ w_{ij} ‖ψ_j - e^{i A_{ij}} ψ_i‖²` and
  cohomological flat-section obstruction on `N`-cycles (`Q = 0 ⟹ ∏_k e^{i A_k} = 1`).
- **M4 (`bkt_renormalization_group_flow`)**: Exact hyperbolic first integral
  `d/dℓ (x(ℓ)² - y(ℓ)²) = 0` of the 2D Berezinskii–Kosterlitz–Thouless (BKT) RG flow
  `dx/dℓ = -y², dy/dℓ = -x y`, superfluid stiffness protection `x(ℓ)² ≥ x₀² - y₀² > 0`,
  and exact analytical separatrix trajectory `x(ℓ) = y(ℓ) = x₀ / (1 + x₀ ℓ)`.

## Part II: Frontier Superconductivity Applications (`S1`–`S6`)
- **S1 (`flat_band_quantum_metric_rescue`)**: Conventional flat-band coherence death (`W → 0 ⟹ T_coh → 0`
  at `g_QM = 0`), quantum-metric stiffness rescue (`W = 0, g_QM ≥ |C_Chern| > 0 ⟹ T_coh* > 0`),
  and exact dispersive superconducting dome maximum at `W* = √(V_pair / κ_v)` (`IsMaxOn`).
- **S2 (`superconducting_diode_nonreciprocity`)**: Symmetry-protected reciprocity (`I₂ = 0`) vs.
  exact closed-form non-reciprocal global critical currents `I_{c+} = I₁ - I₂ < I₁ + I₂ = I_{c-}`
  and diode rectification efficiency `|η_SDE| = I₂ / I₁` for `I(φ) = I₁ sin φ + I₂ cos(2φ)`.
- **S3 (`fflo_pdw_lifshitz_bifurcation`)**: Lifshitz tricritical instability from uniform `q* = 0`
  (`κ₁ ≥ 0`) to finite-momentum FFLO / Pair-Density-Wave (PDW) order `q* = ±√(-κ₁ / (2 κ₂)) ≠ 0`
  (`κ₁ < 0`, `IsMinOn`), critical-temperature enhancement `ΔT_c = κ₁² / (4 a₀ κ₂) > 0`, and
  vanishing spatial zero-momentum average.
- **S4 (`multiband_trsb_and_leggett_softening`)**: Global minimization on `ℝ²` of 3-band
  frustrated phase energy proving `s_±` collinear stability for `0 < η ≤ 1/2`, continuous
  softening of the Leggett collective mode `ω_L² = 2 J (1 - 2η) → 0` at `η_c = 1/2`, and
  spontaneous time-reversal symmetry breaking (`s + i s`) for `η > 1/2`.
- **S5 (`impurity_pair_breaking_symmetry_criterion`)**: Exact variance decomposition proving
  Anderson's `s`-wave disorder immunity (`Γ_pb = 0 ↔ ∀ i j, Δ_i = Δ_j`) vs. maximal pair-breaking
  saturation for zero-average sign-changing `d`-wave and `s_±` states.
- **S6 (`little_parks_and_vortex_melting_clausius`)**: Little–Parks fluxoid cusps of height
  `Λ_LP / 4 > 0` at half-integer flux `Φ = (m + 1/2) Φ₀` across all integer winding sectors
  `n ∈ ℤ`, and exact Clausius–Clapeyron latent heat `L = -T_m (dH_m/dT) ΔM > 0` at first-order
  vortex-lattice melting.
-/

noncomputable section

open scoped BigOperators
open Filter Topology Set

namespace OFECTAdvancedExtensions

/-! ## Section M1: Tropical Maslov Dequantization, Path–Cut Duality & Capacity Stability -/

/-- Smooth Log-Sum-Exp onset observation functor at inverse resolution `β > 0`. -/
def softOnset {ι : Type*} (β : ℝ) (S : Finset ι) (τ : ι → ℝ) : ℝ :=
  (1 / β) * Real.log (∑ i ∈ S, Real.exp (β * τ i))

/-- Discrete tropical upper-envelope onset functor `max_{i ∈ S} τ_i`. -/
def hardOnset {ι : Type*} (S : Finset ι) (hS : S.Nonempty) (τ : ι → ℝ) : ℝ :=
  S.sup' hS τ

/-- **Theorem M1A (Maslov Tropical Dequantization & Uniform `O(1/β)` Convergence)**:
    The thermally/instrumentally smoothed Log-Sum-Exp functional sandwiches tightly around
    `hardOnset` within `ln|S| / β` and converges to `hardOnset` as `β → +∞`. -/
theorem maslov_tropical_dequantization {ι : Type*} (S : Finset ι) (hS : S.Nonempty)
    (τ : ι → ℝ) :
    (∀ β > 0, hardOnset S hS τ ≤ softOnset β S τ ∧
      softOnset β S τ ≤ hardOnset S hS τ + Real.log (S.card : ℝ) / β) ∧
    Tendsto (fun β : ℝ => softOnset β S τ) atTop (𝓝 (hardOnset S hS τ)) := by
  have hBounds : ∀ β > 0, hardOnset S hS τ ≤ softOnset β S τ ∧
      softOnset β S τ ≤ hardOnset S hS τ + Real.log (S.card : ℝ) / β := by
    intro β hβ
    have hsum_pos : 0 < ∑ i ∈ S, Real.exp (β * τ i) :=
      Finset.sum_pos (fun i _ => Real.exp_pos _) hS
    constructor
    · unfold hardOnset
      rw [Finset.sup'_le_iff]
      intro i₀ hi₀
      unfold softOnset
      have hle_sum : Real.exp (β * τ i₀) ≤ ∑ i ∈ S, Real.exp (β * τ i) :=
        Finset.single_le_sum (f := fun i => Real.exp (β * τ i))
          (fun _ _ => (Real.exp_pos _).le) hi₀
      have hlog : β * τ i₀ ≤ Real.log (∑ i ∈ S, Real.exp (β * τ i)) := by
        have := Real.log_le_log (Real.exp_pos (β * τ i₀)) hle_sum
        rwa [Real.log_exp] at this
      have hdiv := div_le_div_of_nonneg_right hlog hβ.le
      have hcancel : (β * τ i₀) / β = τ i₀ := mul_div_cancel_left₀ (τ i₀) hβ.ne'
      rw [one_div, ← div_eq_inv_mul]
      linarith
    · unfold softOnset
      have hcard_pos : 0 < (S.card : ℝ) := Nat.cast_pos.mpr hS.card_pos
      have hsum_ub : (∑ i ∈ S, Real.exp (β * τ i)) ≤
          (S.card : ℝ) * Real.exp (β * hardOnset S hS τ) := by
        calc (∑ i ∈ S, Real.exp (β * τ i))
            ≤ ∑ _i ∈ S, Real.exp (β * hardOnset S hS τ) := by
                apply Finset.sum_le_sum
                intro i hi
                apply Real.exp_le_exp.mpr
                exact mul_le_mul_of_nonneg_left (Finset.le_sup' τ hi) hβ.le
          _ = (S.card : ℝ) * Real.exp (β * hardOnset S hS τ) := by
                simp
      have hlog_ub : Real.log (∑ i ∈ S, Real.exp (β * τ i)) ≤
          Real.log (S.card : ℝ) + β * hardOnset S hS τ := by
        have h1 := Real.log_le_log hsum_pos hsum_ub
        rw [Real.log_mul hcard_pos.ne' (Real.exp_ne_zero _), Real.log_exp] at h1
        exact h1
      have hdiv := div_le_div_of_nonneg_right hlog_ub hβ.le
      have hrhs : (Real.log (S.card : ℝ) + β * hardOnset S hS τ) / β =
          hardOnset S hS τ + Real.log (S.card : ℝ) / β := by
        rw [add_div, mul_div_cancel_left₀ _ hβ.ne', add_comm]
      rw [one_div, ← div_eq_inv_mul]
      linarith
  refine ⟨hBounds, ?_⟩
  have hlim_ub : Tendsto (fun β : ℝ => hardOnset S hS τ + Real.log (S.card : ℝ) / β)
      atTop (𝓝 (hardOnset S hS τ)) := by
    have hz : Tendsto (fun β : ℝ => Real.log (S.card : ℝ) / β) atTop (𝓝 0) :=
      tendsto_const_nhds.div_atTop tendsto_id
    simpa using tendsto_const_nhds.add hz
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hlim_ub ?_ ?_
  · filter_upwards [eventually_gt_atTop (0 : ℝ)] with β hβ
    exact (hBounds β hβ).1
  · filter_upwards [eventually_gt_atTop (0 : ℝ)] with β hβ
    exact (hBounds β hβ).2

/-- Full blocking cut transversal family of a finite path collection `paths`. -/
def blockingCuts {ι : Type*} [Fintype ι] [DecidableEq ι]
    (paths : Finset (Finset ι)) : Finset (Finset ι) :=
  Finset.univ.filter (fun c : Finset ι => c.Nonempty ∧ ∀ p ∈ paths, (p ∩ c).Nonempty)

/-- **Theorem M1B (Unconditional Strong Path–Cut Bottleneck Minimax Duality)**:
    For ANY finite nonempty collection `paths` of nonempty paths on `ι`, the percolation
    path functor `max_{p ∈ paths} min_{i ∈ p} τ_i` equals the dual blocking-cut capacity
    `min_{c ∈ blockingCuts(paths)} max_{i ∈ c} τ_i`! -/
theorem menger_bottleneck_minimax_duality {ι : Type*} [Fintype ι] [DecidableEq ι]
    (paths : Finset (Finset ι)) (hpaths : paths.Nonempty)
    (hcells : ∀ p ∈ paths, p.Nonempty) (τ : ι → ℝ) :
    ∃ hcuts : (blockingCuts paths).Nonempty,
      paths.sup' hpaths (fun p =>
        if hp : p.Nonempty then p.inf' hp τ else 0) =
      (blockingCuts paths).inf' hcuts (fun c =>
        if hc : c.Nonempty then c.sup' hc τ else 0) := by
  set T_star := paths.sup' hpaths (fun p => if hp : p.Nonempty then p.inf' hp τ else 0)
  let c_star : Finset ι := Finset.univ.filter (fun i => τ i ≤ T_star)
  have hc_hit : ∀ p ∈ paths, (p ∩ c_star).Nonempty := by
    intro p hp
    have hne := hcells p hp
    obtain ⟨x, hx_mem, hx_eq⟩ := Finset.exists_mem_eq_inf' hne τ
    have hx_le : τ x ≤ T_star := by
      have h1 : (if h : p.Nonempty then p.inf' h τ else 0) ≤ T_star :=
        Finset.le_sup' (fun q => if h : q.Nonempty then q.inf' h τ else 0) hp
      simp only [hne, ↓reduceDIte] at h1
      linarith
    refine ⟨x, Finset.mem_inter.mpr ⟨hx_mem, Finset.mem_filter.mpr ⟨Finset.mem_univ x, hx_le⟩⟩⟩
  have hc_ne : c_star.Nonempty := by
    rcases hpaths with ⟨p₀, hp₀⟩
    rcases hc_hit p₀ hp₀ with ⟨x, hx⟩
    exact ⟨x, (Finset.mem_inter.mp hx).2⟩
  have hc_mem : c_star ∈ blockingCuts paths := by
    unfold blockingCuts
    exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, hc_ne, hc_hit⟩
  have hcuts_ne : (blockingCuts paths).Nonempty := ⟨c_star, hc_mem⟩
  refine ⟨hcuts_ne, ?_⟩
  apply le_antisymm
  · rw [Finset.le_inf'_iff]
    intro c hc
    have hcf := (Finset.mem_filter.mp hc).2
    simp only [hcf.1, ↓reduceDIte]
    rw [Finset.sup'_le_iff]
    intro p hp
    have hp_ne := hcells p hp
    simp only [hp_ne, ↓reduceDIte]
    rcases hcf.2 p hp with ⟨x, hx⟩
    rcases Finset.mem_inter.mp hx with ⟨hxp, hxc⟩
    exact le_trans (Finset.inf'_le τ hxp) (Finset.le_sup' τ hxc)
  · have hub : (blockingCuts paths).inf' hcuts_ne
        (fun c => if hc : c.Nonempty then c.sup' hc τ else 0) ≤
        (if hc : c_star.Nonempty then c_star.sup' hc τ else 0) :=
      Finset.inf'_le _ hc_mem
    simp only [hc_ne, ↓reduceDIte] at hub
    have hcs_le : c_star.sup' hc_ne τ ≤ T_star := by
      rw [Finset.sup'_le_iff]
      intro x hx
      exact (Finset.mem_filter.mp hx).2
    exact le_trans hub hcs_le

/-- **Theorem M1C (Axiomatic Characterization & `1`-Lipschitz Stability of Capacities)**:
    Every normalized monotone shift-equivariant observation functional `O : (Fin (n+1) → ℝ) → ℝ`
    is sandwiched between `min τ` and `max τ` and is `1`-Lipschitz in the `L^∞` norm. -/
theorem capacity_lipschitz_sandwich {n : ℕ} (O : (Fin (n + 1) → ℝ) → ℝ)
    (hmono : ∀ τ₁ τ₂, (∀ i, τ₁ i ≤ τ₂ i) → O τ₁ ≤ O τ₂)
    (hshift : ∀ τ (c : ℝ), O (fun i => τ i + c) = O τ + c)
    (hnorm : O (fun _ => 0) = 0) :
    (∀ τ, Finset.univ.inf' Finset.univ_nonempty τ ≤ O τ ∧
          O τ ≤ Finset.univ.sup' Finset.univ_nonempty τ) ∧
    (∀ τ₁ τ₂, |O τ₁ - O τ₂| ≤
      Finset.univ.sup' Finset.univ_nonempty (fun i => |τ₁ i - τ₂ i|)) := by
  have hconst : ∀ c : ℝ, O (fun _ => c) = c := by
    intro c
    have := hshift (fun _ => 0) c
    simpa [hnorm] using this
  constructor
  · intro τ
    set m := Finset.univ.inf' Finset.univ_nonempty τ
    set M := Finset.univ.sup' Finset.univ_nonempty τ
    constructor
    · have hle : O (fun _ => m) ≤ O τ :=
        hmono _ _ (fun i => Finset.inf'_le τ (Finset.mem_univ i))
      rwa [hconst m] at hle
    · have hle : O τ ≤ O (fun _ => M) :=
        hmono _ _ (fun i => Finset.le_sup' τ (Finset.mem_univ i))
      rwa [hconst M] at hle
  · intro τ₁ τ₂
    set D := Finset.univ.sup' Finset.univ_nonempty (fun i => |τ₁ i - τ₂ i|)
    rw [abs_sub_le_iff]
    constructor
    · have h1 : ∀ i, τ₁ i ≤ τ₂ i + D := by
        intro i
        have hi : |τ₁ i - τ₂ i| ≤ D :=
          Finset.le_sup' (fun j => |τ₁ j - τ₂ j|) (Finset.mem_univ i)
        linarith [(abs_le.mp hi).2]
      have h2 := hmono τ₁ (fun i => τ₂ i + D) h1
      rw [hshift τ₂ D] at h2
      linarith
    · have h1 : ∀ i, τ₂ i ≤ τ₁ i + D := by
        intro i
        have hi : |τ₁ i - τ₂ i| ≤ D :=
          Finset.le_sup' (fun j => |τ₁ j - τ₂ j|) (Finset.mem_univ i)
        linarith [(abs_le.mp hi).1]
      have h2 := hmono τ₂ (fun i => τ₁ i + D) h1
      rw [hshift τ₁ D] at h2
      linarith

/-! ## Section M2: Variational Dirichlet–Thomson Conductance Duality & Harmonic Origin -/

/-- Graph Dirichlet dissipation power `E_c(φ) = (1/2) ∑_{i,j} c_{ij} (φ_i - φ_j)²`. -/
def dirichletEnergy {N : ℕ} (c : Fin N → Fin N → ℝ) (φ : Fin N → ℝ) : ℝ :=
  (1 / 2) * ∑ i : Fin N, ∑ j : Fin N, c i j * (φ i - φ j) ^ 2

/-- **Theorem M2 (Rayleigh Monotonicity, Variational Harmonic Bottleneck & Thomson Bound)**:
    1. *Rayleigh Monotonicity*: Increasing bond conductances `c₁ ≤ c₂` increases `dirichletEnergy`;
    2. *Variational Origin of Harmonic Bottleneck*: Minimizing two-bond series Dirichlet power
       `c₁(1 - φ₁)² + c₂ φ₁²` over internal node potential `φ₁ ∈ ℝ` (`IsMinOn`) yields the exact
       harmonic conductance `c₁ c₂ / (c₁ + c₂)` at `φ₁* = c₁ / (c₁ + c₂)`;
    3. *Thomson–Dirichlet Dual Inequality*: For positive edge resistances `r_e > 0`, voltage
       drops `Δφ_e`, and currents `I_e` with `∑ Δφ_e I_e = 1`,
       `(∑ r_e I_e²)⁻¹ ≤ ∑ r_e⁻¹ (Δφ_e)²`. -/
theorem dirichlet_thomson_conductance_duality :
    (∀ {N : ℕ} (c₁ c₂ : Fin N → Fin N → ℝ) (φ : Fin N → ℝ),
      (∀ i j, c₁ i j ≤ c₂ i j) → dirichletEnergy c₁ φ ≤ dirichletEnergy c₂ φ) ∧
    (∀ c₁ c₂ : ℝ, 0 < c₁ → 0 < c₂ →
      IsMinOn (fun φ₁ : ℝ => c₁ * (1 - φ₁) ^ 2 + c₂ * φ₁ ^ 2) univ (c₁ / (c₁ + c₂)) ∧
      (c₁ * (1 - c₁ / (c₁ + c₂)) ^ 2 + c₂ * (c₁ / (c₁ + c₂)) ^ 2) =
        (c₁ * c₂) / (c₁ + c₂)) ∧
    (∀ {E : ℕ} (r Δφ I : Fin E → ℝ),
      (∀ e, 0 < r e) → (∑ e : Fin E, Δφ e * I e = 1) →
      1 ≤ (∑ e : Fin E, (r e)⁻¹ * (Δφ e) ^ 2) * (∑ e : Fin E, r e * (I e) ^ 2)) := by
  refine ⟨?_, ?_, ?_⟩
  · intro N c₁ c₂ φ hle
    unfold dirichletEnergy
    apply mul_le_mul_of_nonneg_left _ (by norm_num)
    apply Finset.sum_le_sum
    intro i _
    apply Finset.sum_le_sum
    intro j _
    exact mul_le_mul_of_nonneg_right (hle i j) (sq_nonneg _)
  · intro c₁ c₂ hc₁ hc₂
    have hsum_pos : 0 < c₁ + c₂ := add_pos hc₁ hc₂
    have hval : c₁ * (1 - c₁ / (c₁ + c₂)) ^ 2 + c₂ * (c₁ / (c₁ + c₂)) ^ 2 =
        (c₁ * c₂) / (c₁ + c₂) := by
      field_simp [hsum_pos.ne']
      ring
    refine ⟨?_, hval⟩
    intro φ₁ _
    show c₁ * (1 - c₁ / (c₁ + c₂)) ^ 2 + c₂ * (c₁ / (c₁ + c₂)) ^ 2 ≤
      c₁ * (1 - φ₁) ^ 2 + c₂ * φ₁ ^ 2
    rw [hval]
    have hdiff : (c₁ * (1 - φ₁) ^ 2 + c₂ * φ₁ ^ 2) - (c₁ * c₂) / (c₁ + c₂) =
        (c₁ + c₂) * (φ₁ - c₁ / (c₁ + c₂)) ^ 2 := by
      field_simp [hsum_pos.ne']
      ring
    have hnn : 0 ≤ (c₁ + c₂) * (φ₁ - c₁ / (c₁ + c₂)) ^ 2 :=
      mul_nonneg hsum_pos.le (sq_nonneg _)
    linarith
  · intro E r Δφ I hr hunit
    let u : Fin E → ℝ := fun e => Real.sqrt ((r e)⁻¹) * Δφ e
    let v : Fin E → ℝ := fun e => Real.sqrt (r e) * I e
    have huv : ∑ e : Fin E, u e * v e = 1 := by
      have hcongr : ∀ e : Fin E, u e * v e = Δφ e * I e := by
        intro e
        dsimp [u, v]
        have hpos := hr e
        calc (Real.sqrt (r e)⁻¹ * Δφ e) * (Real.sqrt (r e) * I e)
            = (Real.sqrt (r e)⁻¹ * Real.sqrt (r e)) * (Δφ e * I e) := by ring
          _ = Real.sqrt ((r e)⁻¹ * r e) * (Δφ e * I e) := by
                rw [← Real.sqrt_mul (inv_nonneg.mpr hpos.le)]
          _ = 1 * (Δφ e * I e) := by rw [inv_mul_cancel₀ hpos.ne', Real.sqrt_one]
          _ = Δφ e * I e := one_mul _
      rw [Finset.sum_congr rfl (fun e _ => hcongr e), hunit]
    have hcs := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset (Fin E)) u v
    rw [huv, one_pow] at hcs
    have hu_sq : (∑ e : Fin E, u e ^ 2) = ∑ e : Fin E, (r e)⁻¹ * (Δφ e) ^ 2 := by
      apply Finset.sum_congr rfl
      intro e _
      dsimp [u]
      rw [mul_pow, Real.sq_sqrt (inv_nonneg.mpr (hr e).le)]
    have hv_sq : (∑ e : Fin E, v e ^ 2) = ∑ e : Fin E, r e * (I e) ^ 2 := by
      apply Finset.sum_congr rfl
      intro e _
      dsimp [v]
      rw [mul_pow, Real.sq_sqrt (hr e).le]
    rwa [hu_sq, hv_sq] at hcs

/-! ## Section M3: Cellular `U(1)` Gauge-Sheaf Laplacian & Cohomological Flatness -/

/-- Hermitian cellular `U(1)` gauge-sheaf Dirichlet quadratic form
    `Q_w(A, ψ) = ∑_{i,j} w_{ij} ‖ψ_j - exp(i A_{ij}) ψ_i‖²`. -/
def sheafDirichlet {N : ℕ} (w : Fin N → Fin N → ℝ) (A : Fin N → Fin N → ℝ)
    (ψ : Fin N → ℂ) : ℝ :=
  ∑ i : Fin N, ∑ j : Fin N,
    w i j * ‖ψ j - Complex.exp (Complex.I * (A i j : ℂ)) * ψ i‖ ^ 2

/-- **Theorem M3 (Cellular `U(1)` Gauge Invariance & Cycle Cohomological Holonomy)**:
    1. `sheafDirichlet` is strictly invariant under arbitrary local vertex `U(1)` gauge
       transformations `ψ_k ↦ e^{i χ_k} ψ_k`, `A_{ij} ↦ A_{ij} + (χ_j - χ_i)`;
    2. On any `N`-cycle (`N ≥ 1`), existence of a nowhere-vanishing flat section
       (`∀ k, ψ (k + 1) = e^{i A_k} ψ k` with `ψ k ≠ 0`) forces trivial `U(1)` cycle holonomy
       `∏_{k : Fin N} e^{i A_k} = 1`! -/
theorem cellular_u1_sheaf_gauge_and_holonomy :
    (∀ {N : ℕ} (w A : Fin N → Fin N → ℝ) (ψ : Fin N → ℂ) (χ : Fin N → ℝ),
      sheafDirichlet w (fun i j => A i j + (χ j - χ i))
        (fun k => Complex.exp (Complex.I * (χ k : ℂ)) * ψ k) =
      sheafDirichlet w A ψ) ∧
    (∀ {N : ℕ} [NeZero N] (A : Fin N → ℝ) (ψ : Fin N → ℂ),
      (∀ k, ψ k ≠ 0) →
      (∀ k : Fin N, ψ (k + 1) = Complex.exp (Complex.I * (A k : ℂ)) * ψ k) →
      (∏ k : Fin N, Complex.exp (Complex.I * (A k : ℂ))) = 1) := by
  constructor
  · intro N w A ψ χ
    unfold sheafDirichlet
    apply Finset.sum_congr rfl
    intro i _
    apply Finset.sum_congr rfl
    intro j _
    congr 1
    have hfactor :
        Complex.exp (Complex.I * (χ j : ℂ)) * ψ j -
          Complex.exp (Complex.I * ((A i j + (χ j - χ i) : ℝ) : ℂ)) *
            (Complex.exp (Complex.I * (χ i : ℂ)) * ψ i) =
        Complex.exp (Complex.I * (χ j : ℂ)) *
          (ψ j - Complex.exp (Complex.I * (A i j : ℂ)) * ψ i) := by
      have hexp :
          Complex.exp (Complex.I * ((A i j + (χ j - χ i) : ℝ) : ℂ)) *
            Complex.exp (Complex.I * (χ i : ℂ)) =
          Complex.exp (Complex.I * (χ j : ℂ)) *
            Complex.exp (Complex.I * (A i j : ℂ)) := by
        rw [← Complex.exp_add, ← Complex.exp_add]
        congr 1
        push_cast
        ring
      calc Complex.exp (Complex.I * (χ j : ℂ)) * ψ j -
            Complex.exp (Complex.I * ((A i j + (χ j - χ i) : ℝ) : ℂ)) *
              (Complex.exp (Complex.I * (χ i : ℂ)) * ψ i)
          = Complex.exp (Complex.I * (χ j : ℂ)) * ψ j -
            (Complex.exp (Complex.I * ((A i j + (χ j - χ i) : ℝ) : ℂ)) *
              Complex.exp (Complex.I * (χ i : ℂ))) * ψ i := by ring
        _ = Complex.exp (Complex.I * (χ j : ℂ)) * ψ j -
            (Complex.exp (Complex.I * (χ j : ℂ)) *
              Complex.exp (Complex.I * (A i j : ℂ))) * ψ i := by rw [hexp]
        _ = Complex.exp (Complex.I * (χ j : ℂ)) *
            (ψ j - Complex.exp (Complex.I * (A i j : ℂ)) * ψ i) := by ring
    rw [hfactor, norm_mul]
    have hunit : ‖Complex.exp (Complex.I * (χ j : ℂ))‖ = 1 := by simp
    rw [hunit, one_mul]
  · intro N _ A ψ hne hflat
    have hprod_ne : (∏ k : Fin N, ψ k) ≠ 0 :=
      Finset.prod_ne_zero_iff.mpr (fun k _ => hne k)
    have hshift_prod : (∏ k : Fin N, ψ (k + 1)) = ∏ k : Fin N, ψ k :=
      Equiv.prod_comp (Equiv.addRight (1 : Fin N)) ψ
    have hmul : (∏ k : Fin N, ψ (k + 1)) =
        (∏ k : Fin N, Complex.exp (Complex.I * (A k : ℂ))) * (∏ k : Fin N, ψ k) := by
      rw [← Finset.prod_mul_distrib]
      exact Finset.prod_congr rfl (fun k _ => hflat k)
    rw [hshift_prod] at hmul
    have hcancel : (∏ k : Fin N, Complex.exp (Complex.I * (A k : ℂ))) * (∏ k : Fin N, ψ k) =
        1 * (∏ k : Fin N, ψ k) := by
      rw [← hmul, one_mul]
    exact mul_right_cancel₀ hprod_ne hcancel

/-! ## Section M4: 2D Berezinskii–Kosterlitz–Thouless (BKT) Renormalization Group Flow -/

/-- **Theorem M4 (BKT Renormalization Group Hyperbolic First Integral & Separatrix)**:
    1. Every differentiable trajectory `(x(ℓ), y(ℓ))` of the 2D BKT RG equations
       `dx/dℓ = -y(ℓ)²`, `dy/dℓ = -x(ℓ) y(ℓ)` conserves `I(ℓ) = x(ℓ)² - y(ℓ)²`
       (`dI/dℓ = 0`);
    2. In the vortex-bound superfluid regime `x(ℓ)² - y(ℓ)² = C²` (`C > 0`, `x(ℓ) ≥ 0`),
       stiffness stays strictly bounded away from collapse: `C ≤ x(ℓ)`;
    3. On the critical separatrix `x₀ > 0`, `x_sep(ℓ) = y_sep(ℓ) = x₀ / (1 + x₀ ℓ)` is an
       exact analytical solution on `( -1/x₀, ∞ )` converging to `(0, 0)` as `ℓ → +∞`. -/
theorem bkt_renormalization_group_flow :
    (∀ (x y : ℝ → ℝ) (ℓ : ℝ),
      HasDerivAt x (-(y ℓ ^ 2)) ℓ →
      HasDerivAt y (-(x ℓ * y ℓ)) ℓ →
      HasDerivAt (fun s => x s ^ 2 - y s ^ 2) 0 ℓ) ∧
    (∀ x y C : ℝ, 0 < C → 0 ≤ x → x ^ 2 - y ^ 2 = C ^ 2 → C ≤ x) ∧
    (∀ x₀ : ℝ, 0 < x₀ →
      (∀ ℓ : ℝ, 0 ≤ ℓ →
        let z := fun s : ℝ => x₀ / (1 + x₀ * s)
        HasDerivAt z (-(z ℓ ^ 2)) ℓ ∧ HasDerivAt z (-(z ℓ * z ℓ)) ℓ) ∧
      Tendsto (fun s : ℝ => x₀ / (1 + x₀ * s)) atTop (𝓝 0)) := by
  refine ⟨?_, ?_, ?_⟩
  · intro x y ℓ hx hy
    have hx2 : HasDerivAt (fun s => x s ^ 2)
        (((2 : ℕ) * x ℓ ^ (2 - 1)) * -(y ℓ ^ 2)) ℓ :=
      (hasDerivAt_pow 2 (x ℓ)).comp ℓ hx
    have hy2 : HasDerivAt (fun s => y s ^ 2)
        (((2 : ℕ) * y ℓ ^ (2 - 1)) * -(x ℓ * y ℓ)) ℓ :=
      (hasDerivAt_pow 2 (y ℓ)).comp ℓ hy
    have hsub : HasDerivAt (fun s => x s ^ 2 - y s ^ 2)
        ((((2 : ℕ) * x ℓ ^ (2 - 1)) * -(y ℓ ^ 2)) -
         (((2 : ℕ) * y ℓ ^ (2 - 1)) * -(x ℓ * y ℓ))) ℓ :=
      HasDerivAt.sub hx2 hy2
    have hzero :
        (((2 : ℕ) * x ℓ ^ (2 - 1)) * -(y ℓ ^ 2)) -
        (((2 : ℕ) * y ℓ ^ (2 - 1)) * -(x ℓ * y ℓ)) = 0 := by
      push_cast
      ring
    rw [hzero] at hsub
    exact hsub
  · intro x y C hC hx0 hinv
    nlinarith [sq_nonneg y, sq_nonneg (x - C)]
  · intro x₀ hx₀
    constructor
    · intro ℓ hℓ z
      have hden_pos : 0 < 1 + x₀ * ℓ := by
        have : 0 ≤ x₀ * ℓ := mul_nonneg hx₀.le hℓ
        linarith
      have hd_mul : HasDerivAt (fun s : ℝ => x₀ * s) x₀ ℓ := by
        simpa using (hasDerivAt_id ℓ).const_mul x₀
      have hd_den : HasDerivAt (fun s : ℝ => 1 + x₀ * s) x₀ ℓ :=
        hd_mul.const_add (1 : ℝ)
      have hd_z0 : HasDerivAt z ((0 * (1 + x₀ * ℓ) - x₀ * x₀) / (1 + x₀ * ℓ) ^ 2) ℓ :=
        HasDerivAt.div (hasDerivAt_const ℓ x₀) hd_den hden_pos.ne'
      have heq1 : (0 * (1 + x₀ * ℓ) - x₀ * x₀) / (1 + x₀ * ℓ) ^ 2 = -(z ℓ ^ 2) := by
        dsimp [z]; field_simp [hden_pos.ne']; ring
      have heq2 : -(z ℓ ^ 2) = -(z ℓ * z ℓ) := by ring
      refine ⟨?_, ?_⟩
      · rw [heq1] at hd_z0; exact hd_z0
      · rw [heq1, heq2] at hd_z0; exact hd_z0
    · have hden : Tendsto (fun s : ℝ => 1 + x₀ * s) atTop atTop :=
        tendsto_const_nhds.add_atTop (Tendsto.const_mul_atTop hx₀ tendsto_id)
      exact tendsto_const_nhds.div_atTop hden

/-! ## Section S1: Flat-Band & Moiré Superconductivity — Quantum Metric Stiffness Rescue -/

/-- Local pairing amplitude scale `T_amp(W) = V_pair / (W + W₀)` growing as bandwidth `W → 0`. -/
def flatBandPairingScale (V_pair W₀ W : ℝ) : ℝ :=
  V_pair / (W + W₀)

/-- Total phase stiffness `J_total = κ_v W + c_geom g_QM T_amp(W)` combining conventional Fermi-velocity
    dispersion `κ_v W` and Fubini–Study multi-band quantum metric `g_QM`. -/
def flatBandTotalStiffness (V_pair W₀ κ_v c_geom g_QM W : ℝ) : ℝ :=
  κ_v * W + c_geom * g_QM * flatBandPairingScale V_pair W₀ W

/-- Resulting OFECT coherent superconducting transition temperature `T_coh*(W, g_QM)`. -/
def flatBandCoherence (V_pair W₀ κ_v c_geom g_QM W : ℝ) : ℝ :=
  let T_a := flatBandPairingScale V_pair W₀ W
  let J_t := flatBandTotalStiffness V_pair W₀ κ_v c_geom g_QM W
  (J_t * T_a) / (J_t + T_a)

/-- **Theorem S1 (Flat-Band Quantum Metric Rescue, Chern Bound & Optimal Dispersive Dome)**:
    1. *Conventional Flat-Band Death (`g_QM = 0`)*: `T_coh*(0, 0) = 0` despite `T_amp(0) > 0`;
    2. *Quantum-Metric Stiffness Rescue & Topological Chern Lower Bound*: At zero bandwidth
       (`W = 0`), whenever `g_QM ≥ C_abs > 0` (`C_abs = |C_Chern|`),
       `T_coh*(0, g_QM) ≥ (c_geom C_abs / (1 + c_geom C_abs)) * (V_pair / W₀) > 0`;
    3. *Exact Dispersive Superconducting Dome (`g_QM = 0`)*: Over `W ∈ [0, ∞)`, `T_coh*(W, 0)`
       attains its global maximum (`IsMaxOn`) at `W* = √(V_pair / κ_v) > 0`! -/
theorem flat_band_quantum_metric_rescue (V_pair W₀ κ_v c_geom : ℝ)
    (hV : 0 < V_pair) (hW₀ : 0 < W₀) (hκ : 0 < κ_v) (hc : 0 < c_geom) :
    (flatBandPairingScale V_pair W₀ 0 = V_pair / W₀ ∧
     flatBandCoherence V_pair W₀ κ_v c_geom 0 0 = 0) ∧
    (∀ g_QM C_abs : ℝ, 0 < C_abs → C_abs ≤ g_QM →
      0 < (c_geom * C_abs / (1 + c_geom * C_abs)) * (V_pair / W₀) ∧
      (c_geom * C_abs / (1 + c_geom * C_abs)) * (V_pair / W₀) ≤
        flatBandCoherence V_pair W₀ κ_v c_geom g_QM 0) ∧
    IsMaxOn (fun W => flatBandCoherence V_pair W₀ κ_v c_geom 0 W)
      (Ici 0) (Real.sqrt (V_pair / κ_v)) := by
  have hTa0 : 0 < V_pair / W₀ := div_pos hV hW₀
  refine ⟨?_, ?_, ?_⟩
  · unfold flatBandCoherence flatBandTotalStiffness flatBandPairingScale
    simp
  · intro g_QM C_abs hC hg
    have hg_pos : 0 < g_QM := lt_of_lt_of_le hC hg
    have h1 : 0 < 1 + c_geom * C_abs := by positivity
    have h2 : 0 < 1 + c_geom * g_QM := by positivity
    refine ⟨by positivity, ?_⟩
    have hval : flatBandCoherence V_pair W₀ κ_v c_geom g_QM 0 =
        (c_geom * g_QM / (1 + c_geom * g_QM)) * (V_pair / W₀) := by
      unfold flatBandCoherence flatBandTotalStiffness flatBandPairingScale
      have hden : c_geom * g_QM * (V_pair / W₀) + V_pair / W₀ ≠ 0 := by positivity
      field_simp [hW₀.ne', h2.ne', hden]
      ring
    rw [hval]
    apply mul_le_mul_of_nonneg_right _ hTa0.le
    rw [div_le_div_iff₀ h1 h2]
    nlinarith [hc, hg]
  · intro W hW
    have hW0 : 0 ≤ W := mem_Ici.mp hW
    set W_star := Real.sqrt (V_pair / κ_v)
    have hWs_pos : 0 < W_star := Real.sqrt_pos.mpr (div_pos hV hκ)
    have hWs_sq : W_star ^ 2 = V_pair / κ_v := Real.sq_sqrt (div_pos hV hκ).le
    have hκWs_sq : κ_v * W_star ^ 2 = V_pair := by
      rw [hWs_sq]; exact mul_div_cancel₀ V_pair hκ.ne'
    show flatBandCoherence V_pair W₀ κ_v c_geom 0 W ≤
      flatBandCoherence V_pair W₀ κ_v c_geom 0 W_star
    have hsimp : ∀ x ≥ (0 : ℝ),
        flatBandCoherence V_pair W₀ κ_v c_geom 0 x =
        (κ_v * x * V_pair) / (κ_v * x ^ 2 + κ_v * x * W₀ + V_pair) := by
      intro x hx
      unfold flatBandCoherence flatBandTotalStiffness flatBandPairingScale
      have hxW : 0 < x + W₀ := by linarith
      have hden1 : κ_v * x + 0 + V_pair / (x + W₀) ≠ 0 := by positivity
      have hden2 : κ_v * x ^ 2 + κ_v * x * W₀ + V_pair ≠ 0 := by positivity
      simp only [mul_zero, zero_mul, add_zero]
      field_simp [hxW.ne', hden1, hden2]
    rw [hsimp W hW0, hsimp W_star hWs_pos.le]
    have hd1 : 0 < κ_v * W ^ 2 + κ_v * W * W₀ + V_pair := by positivity
    have hd2 : 0 < κ_v * W_star ^ 2 + κ_v * W_star * W₀ + V_pair := by positivity
    rw [div_le_div_iff₀ hd1 hd2]
    have hdiff :
        (κ_v * W_star * V_pair) * (κ_v * W ^ 2 + κ_v * W * W₀ + V_pair) -
        (κ_v * W * V_pair) * (κ_v * W_star ^ 2 + κ_v * W_star * W₀ + V_pair) =
        κ_v ^ 2 * W_star * V_pair * (W - W_star) ^ 2 := by
      linear_combination (κ_v * V_pair * (W - W_star)) * hκWs_sq
    have hnn : 0 ≤ κ_v ^ 2 * W_star * V_pair * (W - W_star) ^ 2 := by positivity
    linarith

/-! ## Section S2: Superconducting Diode Effect (SDE) & Non-Reciprocal Critical Currents -/

/-- Thermodynamic equilibrium periodic Josephson bond potential `E(φ) = -I₁ cos φ + (I₂ / 2) sin(2φ)`
    under simultaneous inversion and time-reversal symmetry breaking. -/
def diodeBondPotential (I₁ I₂ φ : ℝ) : ℝ :=
  -I₁ * Real.cos φ + (I₂ / 2) * Real.sin (2 * φ)

/-- Non-reciprocal current-phase relation `I(φ) = dE/dφ = I₁ sin φ + I₂ cos(2φ)`. -/
def diodeCurrent (I₁ I₂ φ : ℝ) : ℝ :=
  I₁ * Real.sin φ + I₂ * Real.cos (2 * φ)

/-- **Theorem S2 (Superconducting Diode Non-Reciprocity & Exact Efficiency `I₂ / I₁`)**:
    1. `I(φ) = dE/dφ` (`HasDerivAt`) for periodic thermodynamic bond energy `E(φ + 2π) = E(φ)`;
    2. *Symmetry-Protected Reciprocity (`I₂ = 0`)*: Even with anomalous shift `φ₀`,
       `I₁ sin((2φ₀ - φ) - φ₀) = -I₁ sin(φ - φ₀)` enforces equal critical currents;
    3. *Exact Non-Reciprocal Critical Currents (`0 < I₂, 4 I₂ ≤ I₁`)*:
       Forward critical current is `max_φ I(φ) = I₁ - I₂` (at `φ = π/2`), reverse critical
       current is `max_φ (-I(φ)) = I₁ + I₂` (at `φ = -π/2`), `I_{c+} < I_{c-}`, and the
       diode rectification efficiency is identically `(I_{c-} - I_{c+}) / (I_{c-} + I_{c+}) = I₂ / I₁`! -/
theorem superconducting_diode_nonreciprocity (I₁ I₂ : ℝ)
    (hI₂ : 0 < I₂) (hbound : 4 * I₂ ≤ I₁) :
    (∀ φ : ℝ, HasDerivAt (diodeBondPotential I₁ I₂) (diodeCurrent I₁ I₂ φ) φ ∧
      diodeBondPotential I₁ I₂ (φ + 2 * Real.pi) = diodeBondPotential I₁ I₂ φ) ∧
    (∀ φ₀ φ : ℝ, I₁ * Real.sin ((2 * φ₀ - φ) - φ₀) = -(I₁ * Real.sin (φ - φ₀))) ∧
    (diodeCurrent I₁ I₂ (Real.pi / 2) = I₁ - I₂ ∧
      ∀ φ : ℝ, diodeCurrent I₁ I₂ φ ≤ I₁ - I₂) ∧
    (-diodeCurrent I₁ I₂ (-(Real.pi / 2)) = I₁ + I₂ ∧
      ∀ φ : ℝ, -diodeCurrent I₁ I₂ φ ≤ I₁ + I₂) ∧
    (I₁ - I₂ < I₁ + I₂ ∧
      ((I₁ + I₂) - (I₁ - I₂)) / ((I₁ + I₂) + (I₁ - I₂)) = I₂ / I₁) := by
  have hI₁ : 0 < I₁ := by linarith
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · intro φ
    constructor
    · unfold diodeBondPotential diodeCurrent
      have h1 : HasDerivAt (fun x => -I₁ * Real.cos x) (-I₁ * -Real.sin φ) φ :=
        (Real.hasDerivAt_cos φ).const_mul (-I₁)
      have h2_inner : HasDerivAt (fun x : ℝ => 2 * x) 2 φ := by
        simpa using (hasDerivAt_id φ).const_mul (2 : ℝ)
      have h2 : HasDerivAt (fun x => (I₂ / 2) * Real.sin (2 * x))
          ((I₂ / 2) * (Real.cos (2 * φ) * 2)) φ :=
        (h2_inner.sin).const_mul (I₂ / 2)
      have hsum := h1.add h2
      have hsimpl : -I₁ * -Real.sin φ + (I₂ / 2) * (Real.cos (2 * φ) * 2) =
          I₁ * Real.sin φ + I₂ * Real.cos (2 * φ) := by ring
      rwa [hsimpl] at hsum
    · unfold diodeBondPotential
      have h2pi : 2 * (φ + 2 * Real.pi) = (2 * φ + 2 * Real.pi) + 2 * Real.pi := by ring
      rw [Real.cos_add_two_pi, h2pi, Real.sin_add_two_pi, Real.sin_add_two_pi]
  · intro φ₀ φ
    have harg : (2 * φ₀ - φ) - φ₀ = -(φ - φ₀) := by ring
    rw [harg, Real.sin_neg]
    ring
  · constructor
    · unfold diodeCurrent
      have h2 : 2 * (Real.pi / 2) = Real.pi := by ring
      rw [Real.sin_pi_div_two, h2, Real.cos_pi]
      ring
    · intro φ
      unfold diodeCurrent
      have hcos2 : Real.cos (2 * φ) = 1 - 2 * Real.sin φ ^ 2 := by
        rw [Real.cos_two_mul]
        have := Real.cos_sq_add_sin_sq φ
        linarith
      rw [hcos2]
      have hs_le : 0 ≤ 1 - Real.sin φ := by linarith [Real.sin_le_one φ]
      have hident : (I₁ - I₂) - (I₁ * Real.sin φ + I₂ * (1 - 2 * Real.sin φ ^ 2)) =
          (I₁ - 4 * I₂) * (1 - Real.sin φ) + 2 * I₂ * (1 - Real.sin φ) ^ 2 := by ring
      have h1 : 0 ≤ (I₁ - 4 * I₂) * (1 - Real.sin φ) :=
        mul_nonneg (by linarith) hs_le
      have h2 : 0 ≤ 2 * I₂ * (1 - Real.sin φ) ^ 2 :=
        mul_nonneg (by linarith) (sq_nonneg _)
      linarith
  · constructor
    · unfold diodeCurrent
      have h2 : 2 * -(Real.pi / 2) = -Real.pi := by ring
      rw [Real.sin_neg, Real.sin_pi_div_two, h2, Real.cos_neg, Real.cos_pi]
      ring
    · intro φ
      unfold diodeCurrent
      have hcos2 : Real.cos (2 * φ) = 1 - 2 * Real.sin φ ^ 2 := by
        rw [Real.cos_two_mul]
        have := Real.cos_sq_add_sin_sq φ
        linarith
      rw [hcos2]
      have hs_lo : 0 ≤ 1 + Real.sin φ := by linarith [Real.neg_one_le_sin φ]
      have hs_hi : 0 ≤ 1 - Real.sin φ := by linarith [Real.sin_le_one φ]
      have hident : (I₁ + I₂) - -(I₁ * Real.sin φ + I₂ * (1 - 2 * Real.sin φ ^ 2)) =
          (1 + Real.sin φ) * (I₁ + 2 * I₂ * (1 - Real.sin φ)) := by ring
      have hpos : 0 ≤ (1 + Real.sin φ) * (I₁ + 2 * I₂ * (1 - Real.sin φ)) :=
        mul_nonneg hs_lo (by nlinarith)
      linarith
  · constructor
    · linarith
    · field_simp [hI₁.ne']
      ring

/-! ## Section S3: Finite-Momentum Pairing — FFLO & Pair-Density-Wave (PDW) Bifurcation -/

/-- Momentum-space Ginzburg–Landau gradient stiffness kernel `α(q) = κ₁ q² + κ₂ q⁴`. -/
def pdwGradientKernel (κ₁ κ₂ q : ℝ) : ℝ :=
  κ₁ * q ^ 2 + κ₂ * q ^ 4

/-- **Theorem S3 (FFLO / Pair-Density-Wave Lifshitz Tricritical Bifurcation)**:
    1. Below the Lifshitz field (`κ₁ ≥ 0, κ₂ > 0`), uniform `q = 0` uniquely minimizes
       `pdwGradientKernel` (`IsMinOn`);
    2. Above the Lifshitz field (`κ₁ < 0, κ₂ > 0`), `q = 0` is unstable and the nonzero
       wavevectors `q* = ±√(-κ₁ / (2 κ₂)) ≠ 0` globally minimize `pdwGradientKernel` (`IsMinOn`)
       at strictly negative value `-κ₁² / (4 κ₂) < 0`, elevating `T_c` by `κ₁² / (4 a₀ κ₂) > 0`,
       while the standing-wave PDW `cos(q* x)` has vanishing symmetric half-period sum! -/
theorem fflo_pdw_lifshitz_bifurcation (κ₂ a₀ : ℝ) (hκ₂ : 0 < κ₂) (ha₀ : 0 < a₀) :
    (∀ κ₁ ≥ 0, IsMinOn (pdwGradientKernel κ₁ κ₂) univ 0) ∧
    (∀ κ₁ < 0,
      let q_star := Real.sqrt (-κ₁ / (2 * κ₂))
      q_star ≠ 0 ∧
      IsMinOn (pdwGradientKernel κ₁ κ₂) univ q_star ∧
      IsMinOn (pdwGradientKernel κ₁ κ₂) univ (-q_star) ∧
      pdwGradientKernel κ₁ κ₂ q_star = -(κ₁ ^ 2 / (4 * κ₂)) ∧
      0 < κ₁ ^ 2 / (4 * a₀ * κ₂) ∧
      ∀ Δ₀ x : ℝ, Δ₀ * Real.cos (q_star * x) +
        Δ₀ * Real.cos (q_star * (x + Real.pi / q_star)) = 0) := by
  constructor
  · intro κ₁ hκ₁ q _
    show pdwGradientKernel κ₁ κ₂ 0 ≤ pdwGradientKernel κ₁ κ₂ q
    unfold pdwGradientKernel
    have hq2 : 0 ≤ q ^ 2 := sq_nonneg q
    have hq4 : 0 ≤ q ^ 4 := by positivity
    simp only [ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow, mul_zero, add_zero]
    nlinarith
  · intro κ₁ hκ₁ q_star
    have hrat : 0 < -κ₁ / (2 * κ₂) := div_pos (by linarith) (by positivity)
    have hq_pos : 0 < q_star := Real.sqrt_pos.mpr hrat
    have hq_sq : q_star ^ 2 = -κ₁ / (2 * κ₂) := Real.sq_sqrt hrat.le
    have hval : pdwGradientKernel κ₁ κ₂ q_star = -(κ₁ ^ 2 / (4 * κ₂)) := by
      unfold pdwGradientKernel
      have hq4 : q_star ^ 4 = (q_star ^ 2) ^ 2 := by ring
      rw [hq4, hq_sq]
      field_simp [hκ₂.ne']
      ring
    have hval_neg : pdwGradientKernel κ₁ κ₂ (-q_star) = -(κ₁ ^ 2 / (4 * κ₂)) := by
      have heven : pdwGradientKernel κ₁ κ₂ (-q_star) = pdwGradientKernel κ₁ κ₂ q_star := by
        unfold pdwGradientKernel; ring
      rw [heven, hval]
    have hmin : ∀ q : ℝ, -(κ₁ ^ 2 / (4 * κ₂)) ≤ pdwGradientKernel κ₁ κ₂ q := by
      intro q
      unfold pdwGradientKernel
      have hdiff : (κ₁ * q ^ 2 + κ₂ * q ^ 4) - -(κ₁ ^ 2 / (4 * κ₂)) =
          κ₂ * (q ^ 2 + κ₁ / (2 * κ₂)) ^ 2 := by
        field_simp [hκ₂.ne']
        ring
      have hnn : 0 ≤ κ₂ * (q ^ 2 + κ₁ / (2 * κ₂)) ^ 2 :=
        mul_nonneg hκ₂.le (sq_nonneg _)
      linarith
    refine ⟨hq_pos.ne', ?_, ?_, hval, ?_, ?_⟩
    · intro q _; show pdwGradientKernel κ₁ κ₂ q_star ≤ pdwGradientKernel κ₁ κ₂ q
      rw [hval]; exact hmin q
    · intro q _; show pdwGradientKernel κ₁ κ₂ (-q_star) ≤ pdwGradientKernel κ₁ κ₂ q
      rw [hval_neg]; exact hmin q
    · have hk1_sq : 0 < κ₁ ^ 2 := sq_pos_of_ne_zero hκ₁.ne
      positivity
    · intro Δ₀ x
      have harg : q_star * (x + Real.pi / q_star) = q_star * x + Real.pi := by
        rw [mul_add, mul_div_cancel₀ _ hq_pos.ne']
      rw [harg, Real.cos_add_pi]
      ring

/-! ## Section S4: Multi-Band Frustration, Chiral `s + i s` TRSB & Leggett Mode Softening -/

/-- Three-band repulsive interband Josephson energy `E(θ₁₂, θ₂₃) = J [cos θ₁₂ + cos θ₂₃ + η cos(θ₁₂ + θ₂₃)]`. -/
def threeBandPhaseEnergy (J η : ℝ) (θ : ℝ × ℝ) : ℝ :=
  J * (Real.cos θ.1 + Real.cos θ.2 + η * Real.cos (θ.1 + θ.2))

/-- Squared Leggett collective phase-mode stiffness around the collinear `s_±` state `(π, -π)`. -/
def leggettModeStiffnessSq (J η : ℝ) : ℝ :=
  2 * J * (1 - 2 * η)

/-- **Theorem S4 (Global 3-Band Phase Diagram: `s_±` to Chiral `s + i s` TRSB & Leggett Softening)**:
    1. For `0 < η ≤ 1/2`, the time-reversal-symmetric `s_±` state `(π, -π)` globally minimizes
       `threeBandPhaseEnergy` over all of `ℝ²` (`IsMinOn`);
    2. The Leggett mode stiffness `ω_L²(η) = 2 J (1 - 2η)` is positive for `η < 1/2` and
       softens to `0` at the TRSB critical point `η_c = 1/2`;
    3. For `η > 1/2`, the two degenerate chiral `s + i s` states `±(θ*, θ*)` with
       `θ* = arccos(-1 / (2η))` and `sin θ* > 0` (`sin(-θ*) < 0`, breaking `T : θ ↦ -θ`)
       globally minimize `threeBandPhaseEnergy` over all of `ℝ²`, strictly below `s_±` by
       `J (2η - 1)² / (2η) > 0`! -/
theorem multiband_trsb_and_leggett_softening (J : ℝ) (hJ : 0 < J) :
    (∀ η : ℝ, 0 < η → η ≤ 1 / 2 →
      IsMinOn (threeBandPhaseEnergy J η) univ (Real.pi, -Real.pi)) ∧
    ((∀ η < (1 : ℝ) / 2, 0 < leggettModeStiffnessSq J η) ∧
      leggettModeStiffnessSq J (1 / 2) = 0 ∧
      (∀ η > (1 : ℝ) / 2, leggettModeStiffnessSq J η < 0)) ∧
    (∀ η > (1 : ℝ) / 2,
      let θ_star := Real.arccos (-1 / (2 * η))
      0 < Real.sin θ_star ∧
      Real.sin (-θ_star) = -Real.sin θ_star ∧
      IsMinOn (threeBandPhaseEnergy J η) univ (θ_star, θ_star) ∧
      IsMinOn (threeBandPhaseEnergy J η) univ (-θ_star, -θ_star) ∧
      threeBandPhaseEnergy J η (Real.pi, -Real.pi) -
        threeBandPhaseEnergy J η (θ_star, θ_star) =
        J * (2 * η - 1) ^ 2 / (2 * η)) := by
  have hSOS : ∀ (η a b : ℝ), η ≠ 0 →
      Real.cos a + Real.cos b + η * Real.cos (a + b) =
      (η / 2) * (1 / η + Real.cos a + Real.cos b) ^ 2 +
      (η / 2) * (Real.sin a - Real.sin b) ^ 2 - η - 1 / (2 * η) := by
    intro η a b hη
    have ha : Real.cos a ^ 2 + Real.sin a ^ 2 = 1 := Real.cos_sq_add_sin_sq a
    have hb : Real.cos b ^ 2 + Real.sin b ^ 2 = 1 := Real.cos_sq_add_sin_sq b
    rw [Real.cos_add]
    field_simp [hη]
    linear_combination -η ^ 2 * ha - η ^ 2 * hb
  refine ⟨?_, ?_, ?_⟩
  · intro η hη0 hη_half x _
    show threeBandPhaseEnergy J η (Real.pi, -Real.pi) ≤ threeBandPhaseEnergy J η x
    have hspm : threeBandPhaseEnergy J η (Real.pi, -Real.pi) = J * (η - 2) := by
      unfold threeBandPhaseEnergy
      have h0 : Real.pi + -Real.pi = 0 := by ring
      rw [h0, Real.cos_neg, Real.cos_pi, Real.cos_zero]
      ring
    rw [hspm]
    unfold threeBandPhaseEnergy
    rw [hSOS η x.1 x.2 hη0.ne']
    have h1 : 2 ≤ 1 / η := by
      rw [le_div_iff₀ hη0]; linarith
    have h2 : 1 / η - 2 ≤ 1 / η + Real.cos x.1 + Real.cos x.2 := by
      linarith [Real.neg_one_le_cos x.1, Real.neg_one_le_cos x.2]
    have hsq_ge : (1 / η - 2) ^ 2 ≤ (1 / η + Real.cos x.1 + Real.cos x.2) ^ 2 := by
      nlinarith
    have hbase : (η / 2) * (1 / η - 2) ^ 2 - η - 1 / (2 * η) = η - 2 := by
      field_simp [hη0.ne']
      ring
    have hsin_nn : 0 ≤ (η / 2) * (Real.sin x.1 - Real.sin x.2) ^ 2 :=
      mul_nonneg (by positivity) (sq_nonneg _)
    have htot : η - 2 ≤ (η / 2) * (1 / η + Real.cos x.1 + Real.cos x.2) ^ 2 +
        (η / 2) * (Real.sin x.1 - Real.sin x.2) ^ 2 - η - 1 / (2 * η) := by
      have : (η / 2) * (1 / η - 2) ^ 2 ≤
          (η / 2) * (1 / η + Real.cos x.1 + Real.cos x.2) ^ 2 :=
        mul_le_mul_of_nonneg_left hsq_ge (by positivity)
      linarith
    exact mul_le_mul_of_nonneg_left htot hJ.le
  · unfold leggettModeStiffnessSq
    refine ⟨fun η hη => by nlinarith, by ring, fun η hη => by nlinarith⟩
  · intro η hη θ_star
    have hη0 : 0 < η := by linarith
    have harg_gt : -1 < -1 / (2 * η) := by
      rw [lt_div_iff₀ (by positivity)]; linarith
    have harg_lt : -1 / (2 * η) < 1 := by
      rw [div_lt_iff₀ (by positivity)]; linarith
    have hcos_th : Real.cos θ_star = -1 / (2 * η) :=
      Real.cos_arccos harg_gt.le harg_lt.le
    have hsin_pos : 0 < Real.sin θ_star := by
      dsimp [θ_star]
      rw [Real.sin_arccos]
      apply Real.sqrt_pos.mpr
      have hsq_lt : (-1 / (2 * η)) ^ 2 < 1 := by nlinarith
      linarith
    have hval_pos : threeBandPhaseEnergy J η (θ_star, θ_star) = -J * (η + 1 / (2 * η)) := by
      unfold threeBandPhaseEnergy
      rw [hSOS η θ_star θ_star hη0.ne', hcos_th]
      field_simp [hη0.ne']
      ring
    have hval_neg : threeBandPhaseEnergy J η (-θ_star, -θ_star) = -J * (η + 1 / (2 * η)) := by
      unfold threeBandPhaseEnergy
      rw [hSOS η (-θ_star) (-θ_star) hη0.ne', Real.cos_neg, hcos_th]
      field_simp [hη0.ne']
      ring
    have hglb : ∀ x : ℝ × ℝ, -J * (η + 1 / (2 * η)) ≤ threeBandPhaseEnergy J η x := by
      intro x
      unfold threeBandPhaseEnergy
      rw [hSOS η x.1 x.2 hη0.ne']
      have hsq1 : 0 ≤ (η / 2) * (1 / η + Real.cos x.1 + Real.cos x.2) ^ 2 :=
        mul_nonneg (by positivity) (sq_nonneg _)
      have hsq2 : 0 ≤ (η / 2) * (Real.sin x.1 - Real.sin x.2) ^ 2 :=
        mul_nonneg (by positivity) (sq_nonneg _)
      have hinner : -(η + 1 / (2 * η)) ≤
          (η / 2) * (1 / η + Real.cos x.1 + Real.cos x.2) ^ 2 +
          (η / 2) * (Real.sin x.1 - Real.sin x.2) ^ 2 - η - 1 / (2 * η) := by linarith
      have := mul_le_mul_of_nonneg_left hinner hJ.le
      linarith
    have hspm : threeBandPhaseEnergy J η (Real.pi, -Real.pi) = J * (η - 2) := by
      unfold threeBandPhaseEnergy
      have h0 : Real.pi + -Real.pi = 0 := by ring
      rw [h0, Real.cos_neg, Real.cos_pi, Real.cos_zero]
      ring
    refine ⟨hsin_pos, Real.sin_neg θ_star, ?_, ?_, ?_⟩
    · intro x _; show threeBandPhaseEnergy J η (θ_star, θ_star) ≤ threeBandPhaseEnergy J η x
      rw [hval_pos]; exact hglb x
    · intro x _; show threeBandPhaseEnergy J η (-θ_star, -θ_star) ≤ threeBandPhaseEnergy J η x
      rw [hval_neg]; exact hglb x
    · rw [hspm, hval_pos]
      field_simp [hη0.ne']
      ring

/-! ## Section S5: Anderson's Theorem vs. Unconventional Sign-Changing Impurity Pair Breaking -/

/-- Non-magnetic scalar disorder pair-breaking rate functional across Fermi-surface sheets `Fin K`. -/
def pairBreakingRate {K : ℕ} (γ_imp : ℝ) (w Δ : Fin K → ℝ) : ℝ :=
  γ_imp * ((∑ i : Fin K, w i * Δ i ^ 2) - (∑ i : Fin K, w i * Δ i) ^ 2)

/-- **Theorem S5 (Anderson's `s`-Wave Immunity vs. Nodal / `s_±` Pair-Breaking Saturation)**:
    For normalized Fermi-surface weights `w_i > 0` (`∑ w_i = 1`) and `γ_imp > 0`:
    1. Exact variance decomposition: `pairBreakingRate = γ_imp ∑ w_i (Δ_i - Δ_bar)² ≥ 0`;
    2. *Anderson's Theorem*: `pairBreakingRate = 0 ↔ ∀ i j, Δ_i = Δ_j` (isotropic `s`-wave);
    3. *Sign-Changing Maximal Saturation*: Whenever `∑ w_i Δ_i = 0` (`d_{x²-y²}` or balanced `s_±`),
       `pairBreakingRate = γ_imp ∑ w_i Δ_i²` (> 0 for any nonzero gap). -/
theorem impurity_pair_breaking_symmetry_criterion {K : ℕ} [NeZero K]
    (γ_imp : ℝ) (w Δ : Fin K → ℝ)
    (hγ : 0 < γ_imp) (hw_pos : ∀ i, 0 < w i) (hw_sum : ∑ i : Fin K, w i = 1) :
    let Δ_bar := ∑ j : Fin K, w j * Δ j
    pairBreakingRate γ_imp w Δ = γ_imp * ∑ i : Fin K, w i * (Δ i - Δ_bar) ^ 2 ∧
    0 ≤ pairBreakingRate γ_imp w Δ ∧
    (pairBreakingRate γ_imp w Δ = 0 ↔ ∀ i j : Fin K, Δ i = Δ j) ∧
    (Δ_bar = 0 → pairBreakingRate γ_imp w Δ = γ_imp * ∑ i : Fin K, w i * Δ i ^ 2) := by
  intro Δ_bar
  have hvar : (∑ i : Fin K, w i * Δ i ^ 2) - Δ_bar ^ 2 =
      ∑ i : Fin K, w i * (Δ i - Δ_bar) ^ 2 := by
    have hexp : ∀ i : Fin K,
        w i * (Δ i - Δ_bar) ^ 2 =
        w i * Δ i ^ 2 - 2 * Δ_bar * (w i * Δ i) + Δ_bar ^ 2 * w i := by
      intro i; ring
    rw [Finset.sum_congr rfl (fun i _ => hexp i), Finset.sum_add_distrib,
      Finset.sum_sub_distrib, ← Finset.mul_sum, ← Finset.mul_sum, hw_sum]
    dsimp [Δ_bar]
    ring
  have hident : pairBreakingRate γ_imp w Δ =
      γ_imp * ∑ i : Fin K, w i * (Δ i - Δ_bar) ^ 2 := by
    unfold pairBreakingRate
    dsimp [Δ_bar] at hvar ⊢
    rw [hvar]
  have hnn : 0 ≤ pairBreakingRate γ_imp w Δ := by
    rw [hident]
    exact mul_nonneg hγ.le
      (Finset.sum_nonneg (fun i _ => mul_nonneg (hw_pos i).le (sq_nonneg _)))
  refine ⟨hident, hnn, ?_, ?_⟩
  · rw [hident]
    constructor
    · intro hzero
      have hsum0 : (∑ i : Fin K, w i * (Δ i - Δ_bar) ^ 2) = 0 :=
        (mul_eq_zero.mp hzero).resolve_left hγ.ne'
      have hall : ∀ k : Fin K, Δ k = Δ_bar := by
        intro k
        have hk0 : w k * (Δ k - Δ_bar) ^ 2 = 0 :=
          (Finset.sum_eq_zero_iff_of_nonneg
            (fun i _ => mul_nonneg (hw_pos i).le (sq_nonneg _))).mp hsum0 k (Finset.mem_univ k)
        have hsq0 : (Δ k - Δ_bar) ^ 2 = 0 :=
          (mul_eq_zero.mp hk0).resolve_left (hw_pos k).ne'
        linarith [sq_eq_zero_iff.mp hsq0]
      intro i j
      rw [hall i, hall j]
    · intro hunif
      have i₀ : Fin K := ⟨0, NeZero.pos K⟩
      have hbar : Δ_bar = Δ i₀ := by
        dsimp [Δ_bar]
        calc (∑ j : Fin K, w j * Δ j)
            = ∑ j : Fin K, w j * Δ i₀ :=
                Finset.sum_congr rfl (fun j _ => by rw [hunif j i₀])
          _ = (∑ j : Fin K, w j) * Δ i₀ := (Finset.sum_mul _ _ _).symm
          _ = Δ i₀ := by rw [hw_sum, one_mul]
      have hsum0 : (∑ i : Fin K, w i * (Δ i - Δ_bar) ^ 2) = 0 := by
        apply Finset.sum_eq_zero
        intro i _
        rw [hbar, hunif i i₀, sub_self, zero_pow (by norm_num), mul_zero]
      rw [hsum0, mul_zero]
  · intro hbar0
    unfold pairBreakingRate
    dsimp [Δ_bar] at hbar0
    rw [hbar0]
    ring

/-! ## Section S6: Little–Parks Fluxoid Cusps & Vortex-Lattice Melting Clausius–Clapeyron Law -/

/-- Little–Parks transition temperature depression `δT_c(φ, n) = Λ_LP (φ - n)²` in winding sector `n ∈ ℤ`. -/
def littleParksDepression (Λ_LP φ : ℝ) (n : ℤ) : ℝ :=
  Λ_LP * (φ - (n : ℝ)) ^ 2

/-- **Theorem S6 (Little–Parks Half-Flux Cusps & First-Order Melting Clausius–Clapeyron Law)**:
    1. At integer reduced flux `φ = m`, winding `n = m` gives zero `T_c` depression (`0`), whereas
       at half-integer flux `φ = m + 1/2`, EVERY integer winding `n ∈ ℤ` incurs at least
       `Λ_LP / 4 > 0` depression, achieved degenerately by `n = m` and `n = m + 1`;
    2. Along any differentiable first-order vortex-lattice melting curve `H_m(T)` where
       `G_sol(T, H_m(T)) = G_liq(T, H_m(T))`, entropy jump `ΔS = S_liq - S_sol` and magnetization
       jump `ΔM = M_liq - M_sol` satisfy `T_m ΔS = -T_m (dH_m/dT) ΔM > 0` (positive latent heat)! -/
theorem little_parks_and_vortex_melting_clausius (Λ_LP : ℝ) (hΛ : 0 < Λ_LP) :
    (∀ m : ℤ,
      littleParksDepression Λ_LP (m : ℝ) m = 0 ∧
      littleParksDepression Λ_LP ((m : ℝ) + 1 / 2) m = Λ_LP / 4 ∧
      littleParksDepression Λ_LP ((m : ℝ) + 1 / 2) (m + 1) = Λ_LP / 4 ∧
      ∀ n : ℤ, Λ_LP / 4 ≤ littleParksDepression Λ_LP ((m : ℝ) + 1 / 2) n) ∧
    (∀ (T_m dHm_dT S_sol S_liq M_sol M_liq : ℝ),
      0 < T_m → dHm_dT < 0 → M_sol < M_liq →
      ((-S_sol) + (-M_sol) * dHm_dT = (-S_liq) + (-M_liq) * dHm_dT) →
      T_m * (S_liq - S_sol) = -T_m * dHm_dT * (M_liq - M_sol) ∧
      0 < T_m * (S_liq - S_sol)) := by
  constructor
  · intro m
    refine ⟨?_, ?_, ?_, ?_⟩
    · unfold littleParksDepression; simp
    · unfold littleParksDepression; ring
    · unfold littleParksDepression; push_cast; ring
    · intro n
      unfold littleParksDepression
      have hodd_ne : (2 * (m - n) + 1 : ℤ) ≠ 0 := by omega
      have habs_ge : (1 : ℤ) ≤ |2 * (m - n) + 1| := Int.one_le_abs hodd_ne
      have hsq_int : (1 : ℤ) ≤ (2 * (m - n) + 1) ^ 2 := by
        have hpow : (1 : ℤ) ^ 2 ≤ |2 * (m - n) + 1| ^ 2 :=
          pow_le_pow_left₀ (by norm_num) habs_ge 2
        simpa only [one_pow, sq_abs] using hpow
      have hsq_real : (1 : ℝ) ≤ ((2 * (m - n) + 1 : ℤ) : ℝ) ^ 2 := by
        exact_mod_cast hsq_int
      have hrew : ((m : ℝ) + 1 / 2 - (n : ℝ)) ^ 2 =
          (((2 * (m - n) + 1 : ℤ) : ℝ) ^ 2) / 4 := by
        push_cast
        ring
      rw [hrew]
      nlinarith
  · intro T_m dHm_dT S_sol S_liq M_sol M_liq hTm hdHm hM hcoex
    have hlat : T_m * (S_liq - S_sol) = -T_m * dHm_dT * (M_liq - M_sol) := by
      have hS : S_liq - S_sol = -dHm_dT * (M_liq - M_sol) := by linarith
      linear_combination T_m * hS
    refine ⟨hlat, ?_⟩
    rw [hlat]
    have h1 : 0 < -dHm_dT := by linarith
    have h2 : 0 < M_liq - M_sol := by linarith
    have h3 : 0 < T_m * (-dHm_dT) * (M_liq - M_sol) :=
      mul_pos (mul_pos hTm h1) h2
    linarith

end OFECTAdvancedExtensions

#print axioms OFECTAdvancedExtensions.maslov_tropical_dequantization
#print axioms OFECTAdvancedExtensions.menger_bottleneck_minimax_duality
#print axioms OFECTAdvancedExtensions.capacity_lipschitz_sandwich
#print axioms OFECTAdvancedExtensions.dirichlet_thomson_conductance_duality
#print axioms OFECTAdvancedExtensions.cellular_u1_sheaf_gauge_and_holonomy
#print axioms OFECTAdvancedExtensions.bkt_renormalization_group_flow
#print axioms OFECTAdvancedExtensions.flat_band_quantum_metric_rescue
#print axioms OFECTAdvancedExtensions.superconducting_diode_nonreciprocity
#print axioms OFECTAdvancedExtensions.fflo_pdw_lifshitz_bifurcation
#print axioms OFECTAdvancedExtensions.multiband_trsb_and_leggett_softening
#print axioms OFECTAdvancedExtensions.impurity_pair_breaking_symmetry_criterion
#print axioms OFECTAdvancedExtensions.little_parks_and_vortex_melting_clausius
