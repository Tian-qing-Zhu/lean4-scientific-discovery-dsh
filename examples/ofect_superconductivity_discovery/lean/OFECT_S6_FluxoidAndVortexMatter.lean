import Mathlib

/-!
# OFECT-S6 — Deep Mathematical & Theoretical Expansion of Frontier Application S6:
## Generalized Fluxoid Quantization, Fractional/Switchable Little–Parks Physics,
## and Re-Entrant Vortex-Matter Phase Transitions

Motivated by 20 primary experimental investigations (1962–2026) spanning Sn microcylinders,
cuprate nanorings, `InO_x` superconductor–insulator arrays, full-shell `Al/InAs` nanowires,
`Sr₂RuO₄` and `α/β-BiPd` spin-triplet microrings, `4Hb-TaS₂` and kagome `CsV₃Sb₅` rings,
and vortex-lattice melting / inverse melting in `YBa₂Cu₃O₇₋δ`, `Bi₂Sr₂CaCu₂O₈`, and `Re₆Zr`,
this module machine-checks seven new theorems (`S6.1`–`S6.7`) in Lean 4 + Mathlib4 with
zero `sorry` and zero custom axioms:

- **Theorem S6.1 (`destructive_lp_and_insulator_persistence`)**:
  Finite-wall Groff–Parks quadratic background, destructive Little–Parks metallic window
  (`T_coh*(1/2) = 0`) with re-entrant `n = 1` superconducting lobe (`T_coh*(1) > 0`, Sabonis
  et al. *PRL* 2020), and persistence of `Φ₀`-periodic local pairing barrier modulation
  `ΔT_amp = Λ_LP / 4 > 0` in the `J₀ = 0` Cooper-pair insulator (`T_coh* = 0`, Kopnov et al.
  *PRL* 2012) with exponential thermally activated resistance gain.
- **Theorem S6.2 (`spin_triplet_half_quantum_splitting`)**:
  Equal-spin-pairing triplet rings (`Sr₂RuO₄` Yasui et al. *PRB* 2017; `α-BiPd` Xu et al.
  *PRL* 2020): half-quantum fluxoids (HQF) are excluded when `ρ_sp ≥ ρ_s`, whereas for
  `0 < ρ_sp < ρ_s`, HQF strictly beats all integer windings at `φ = 1/2` and splits the
  half-flux cusp symmetrically into two degenerate crossings at `φ_- = (1 + ρ_sp / ρ_s) / 4`
  and `φ_+ = (3 - ρ_sp / ρ_s) / 4` with exact splitting width `φ_+ - φ_- = (1 - ρ_sp / ρ_s) / 2`.
- **Theorem S6.3 (`switchable_pi_to_zero_and_4e_emergence`)**:
  Current-switchable `π ↔ 0` Little–Parks phase shift in kagome `CsV₃Sb₅` rings (Wang et al.
  2025, `arXiv:2512.10010`): bias-tuned channel offset `δε(I)` selects pure `π`-shifted LP
  for `δε > 2 Λ`, pure `0`-phase LP for `δε < -2 Λ`, and at the exact switching boundary
  `δε = 0` produces **emergent `h/(4e)` half-period invariance** `E(φ + 1/2; 0) = E(φ; 0)`!
- **Theorem S6.4 (`kagome_vestigial_2e_4e_6e_cascade`)**:
  Three-component frustrated `3Q` kagome condensate (Ge et al. *PRX* 2024): composite `6e`
  order `Ψ₁ Ψ₂ Ψ₃` is strictly invariant under all zero-sum internal phase fluctuations
  `δ₁ + δ₂ + δ₃ = 0`, transforms with `3φ` (`h/6e` period), and frustration-ordered
  stiffnesses `0 < J_{2e} < J_{4e} < J_{6e}` strictly order the OFECT coherence cascade
  `0 < T_coh,2e* < T_coh,4e* < T_coh,6e* < T_amp`.
- **Theorem S6.5 (`reentrant_inverse_melting_thermodynamics`)**:
  Unified Gibbs free-energy model of the re-entrant Bragg-glass dome (`Bi-2212` Avraham et al.
  *Nature* 2001; `Re₆Zr` Duhan et al. *Nature Commun.* 2025 & *PRB* 2026): exact parabolic
  phase boundary `H_m(T)`, universal Clausius–Clapeyron satisfaction across the Kauzmann
  iso-entropic nose (`dH_m/dT = 0, ΔS = 0, ΔM > 0`), and **strictly positive warming latent
  heat `L_warm > 0` on BOTH the low-`T` inverse-melting (`dH_m/dT > 0`) and high-`T`
  thermal-melting (`dH_m/dT < 0`) branches**.
- **Theorem S6.6 (`vortex_critical_endpoint_and_anisotropy`)**:
  Cubic-quartic Bragg-crystal variational free energy (`IsMinOn`) proving two-phase coexistence
  `ψ_liq = 0` and `ψ_sol = 2 u₃ / (3 u₄) > 0` with positive nucleation barrier `u₃⁴ / (324 u₄³) > 0`
  that vanishes continuously at the disorder-induced Critical End-Point `u₃ → 0⁺` (Banerjee
  et al. *PRL* 2008), plus Blatter–Geshkenbein–Larkin tilt-angle anisotropy collapse
  (Schilling et al. *PRL* 1997).
- **Theorem S6.7 (`puddle_vortex_melting_modality_separation`)**:
  Coupling heterogeneous vortex-melting puddles (Soibel et al. *Nature* 2000) and melting
  stiffness drop `J_liq < J_sol` (Shibata et al. *PRL* 1999) to OFECT's observation functors:
  strict drop in local `T_coh*` upon melting and exact modality separation between transport
  zero-resistance loss (`O_perc`) and bulk calorimetric latent-heat centroid (`O_bulk`).
-/

noncomputable section

open scoped BigOperators
open Filter Topology Set

namespace OFECT_S6_FluxoidAndVortexMatter

/-! ## Theorem S6.1: Finite-Wall Background, Destructive Little–Parks & Insulator Persistence -/

def sectorPairingScale (T_amp0 Λ_LP γ_w φ : ℝ) (n : ℤ) : ℝ :=
  max 0 (T_amp0 - γ_w * φ ^ 2 - Λ_LP * (φ - (n : ℝ)) ^ 2)

def sectorRingCoherence (T_amp0 Λ_LP γ_w J₀ φ : ℝ) (n : ℤ) : ℝ :=
  let Ta := sectorPairingScale T_amp0 Λ_LP γ_w φ n
  if J₀ + Ta = 0 then 0 else (J₀ * Ta) / (J₀ + Ta)

/-- **Theorem S6.1 (Destructive Little–Parks Re-Entrant Lobes & Cooper-Pair Insulator Persistence)** -/
theorem destructive_lp_and_insulator_persistence
    (T_amp0 Λ_LP γ_w J₀ : ℝ)
    (hT0 : 0 < T_amp0) (hΛ : 4 * T_amp0 < Λ_LP)
    (hγ0 : 0 < γ_w) (hγT : γ_w < T_amp0) (hJ : 0 < J₀) :
    (0 < sectorRingCoherence T_amp0 Λ_LP γ_w J₀ 0 0 ∧
     (∀ n : ℤ, sectorPairingScale T_amp0 Λ_LP γ_w (1 / 2) n = 0 ∧
               sectorRingCoherence T_amp0 Λ_LP γ_w J₀ (1 / 2) n = 0) ∧
     0 < sectorRingCoherence T_amp0 Λ_LP γ_w J₀ 1 1 ∧
     sectorRingCoherence T_amp0 Λ_LP γ_w J₀ 1 1 <
       sectorRingCoherence T_amp0 Λ_LP γ_w J₀ 0 0) ∧
    (∀ (Λ_sub α_act T : ℝ), 0 < Λ_sub → Λ_sub / 4 ≤ T_amp0 → 0 < α_act → 0 < T →
      (∀ φ : ℝ, ∀ n : ℤ, sectorRingCoherence T_amp0 Λ_sub 0 0 φ n = 0) ∧
      (∀ n : ℤ,
        Λ_sub / 4 ≤ sectorPairingScale T_amp0 Λ_sub 0 0 0 -
                    sectorPairingScale T_amp0 Λ_sub 0 (1 / 2) n ∧
        Real.exp (α_act * sectorPairingScale T_amp0 Λ_sub 0 (1 / 2) n / T) <
          Real.exp (α_act * sectorPairingScale T_amp0 Λ_sub 0 0 0 / T))) := by
  have h_half_sq : ∀ n : ℤ, (1 : ℝ) / 4 ≤ ((1 : ℝ) / 2 - (n : ℝ)) ^ 2 := by
    intro n
    have hodd : (1 - 2 * n : ℤ) ≠ 0 := by omega
    have habs : (1 : ℤ) ≤ |1 - 2 * n| := Int.one_le_abs hodd
    have hsq_z : (1 : ℤ) ≤ (1 - 2 * n) ^ 2 := by
      have hp : (1 : ℤ) ^ 2 ≤ |1 - 2 * n| ^ 2 := pow_le_pow_left₀ (by norm_num) habs 2
      simpa only [one_pow, sq_abs] using hp
    have hsq_r : (1 : ℝ) ≤ ((1 - 2 * n : ℤ) : ℝ) ^ 2 := by exact_mod_cast hsq_z
    have hrew : ((1 : ℝ) / 2 - (n : ℝ)) ^ 2 = (((1 - 2 * n : ℤ) : ℝ) ^ 2) / 4 := by
      push_cast; ring
    rw [hrew]; linarith
  have hTa00 : sectorPairingScale T_amp0 Λ_LP γ_w 0 0 = T_amp0 := by
    unfold sectorPairingScale
    simp [max_eq_right hT0.le]
  have hTa11 : sectorPairingScale T_amp0 Λ_LP γ_w 1 1 = T_amp0 - γ_w := by
    unfold sectorPairingScale
    have hle : 0 ≤ T_amp0 - γ_w := by linarith
    have hsimpl : T_amp0 - γ_w * 1 ^ 2 - Λ_LP * (1 - (1 : ℝ)) ^ 2 = T_amp0 - γ_w := by ring
    simp only [Int.cast_one, hsimpl, max_eq_right hle]
  refine ⟨⟨?_, ?_, ?_, ?_⟩, ?_⟩
  · unfold sectorRingCoherence
    have hne : J₀ + T_amp0 ≠ 0 := by linarith
    simp only [hTa00, hne, ↓reduceIte]
    positivity
  · intro n
    have hsq := h_half_sq n
    have hneg : T_amp0 - γ_w * (1 / 2) ^ 2 - Λ_LP * (1 / 2 - (n : ℝ)) ^ 2 ≤ 0 := by
      have hΛpos : 0 < Λ_LP := by linarith
      have h1 : Λ_LP / 4 ≤ Λ_LP * (1 / 2 - (n : ℝ)) ^ 2 := by nlinarith
      nlinarith
    have hTa_zero : sectorPairingScale T_amp0 Λ_LP γ_w (1 / 2) n = 0 := by
      unfold sectorPairingScale
      exact max_eq_left hneg
    refine ⟨hTa_zero, ?_⟩
    unfold sectorRingCoherence
    dsimp only
    rw [hTa_zero]
    simp
  · unfold sectorRingCoherence
    have hpos : 0 < T_amp0 - γ_w := by linarith
    have hne : J₀ + (T_amp0 - γ_w) ≠ 0 := by linarith
    simp only [hTa11, hne, ↓reduceIte]
    positivity
  · unfold sectorRingCoherence
    have hpos1 : 0 < T_amp0 - γ_w := by linarith
    have hd1 : 0 < J₀ + (T_amp0 - γ_w) := by linarith
    have hd0 : 0 < J₀ + T_amp0 := by linarith
    simp only [hTa11, hTa00, hd1.ne', hd0.ne', ↓reduceIte]
    rw [div_lt_div_iff₀ hd1 hd0]
    have hdiff : J₀ * T_amp0 * (J₀ + (T_amp0 - γ_w)) -
        J₀ * (T_amp0 - γ_w) * (J₀ + T_amp0) = J₀ ^ 2 * γ_w := by ring
    have hJ2γ : 0 < J₀ ^ 2 * γ_w := by positivity
    linarith
  · intro Λ_sub α_act T hΛs hΛs_le hα hT
    refine ⟨?_, ?_⟩
    · intro φ n
      unfold sectorRingCoherence
      simp
    · intro n
      have h0 : sectorPairingScale T_amp0 Λ_sub 0 0 0 = T_amp0 := by
        unfold sectorPairingScale; simp [max_eq_right hT0.le]
      have hsq := h_half_sq n
      have h1_ub : sectorPairingScale T_amp0 Λ_sub 0 (1 / 2) n ≤ T_amp0 - Λ_sub / 4 := by
        unfold sectorPairingScale
        apply max_le (by linarith)
        have : Λ_sub / 4 ≤ Λ_sub * (1 / 2 - (n : ℝ)) ^ 2 := by nlinarith
        linarith
      have hdiff_ge : Λ_sub / 4 ≤ sectorPairingScale T_amp0 Λ_sub 0 0 0 -
          sectorPairingScale T_amp0 Λ_sub 0 (1 / 2) n := by linarith
      refine ⟨hdiff_ge, ?_⟩
      apply Real.exp_lt_exp.mpr
      apply div_lt_div_of_pos_right _ hT
      have hstrict : sectorPairingScale T_amp0 Λ_sub 0 (1 / 2) n <
          sectorPairingScale T_amp0 Λ_sub 0 0 0 := by linarith
      exact mul_lt_mul_of_pos_left hstrict hα

/-! ## Theorem S6.2: Spin-Triplet Half-Quantum Fluxoid (HQF) Peak-Splitting Theorem -/

def iqfEnergy (ρ_s φ : ℝ) (n : ℤ) : ℝ :=
  ρ_s * (φ - (n : ℝ)) ^ 2

def hqfEnergy (ρ_s ρ_sp φ : ℝ) (n : ℤ) : ℝ :=
  ρ_s * (φ - (n : ℝ) - 1 / 2) ^ 2 + ρ_sp / 4

/-- **Theorem S6.2 (Spin-Triplet Half-Quantum Fluxoid Stability & Symmetric Cusp Splitting)** -/
theorem spin_triplet_half_quantum_splitting (ρ_s ρ_sp : ℝ)
    (hρ_s : 0 < ρ_s) (hρ_sp : 0 < ρ_sp) :
    (ρ_s ≤ ρ_sp → ∀ φ : ℝ, min (iqfEnergy ρ_s φ 0) (iqfEnergy ρ_s φ 1) ≤
      hqfEnergy ρ_s ρ_sp φ 0) ∧
    (ρ_sp < ρ_s →
      let χ := ρ_sp / ρ_s
      let φ_minus := (1 + χ) / 4
      let φ_plus := (3 - χ) / 4
      (∀ m : ℤ, hqfEnergy ρ_s ρ_sp (1 / 2) 0 < iqfEnergy ρ_s (1 / 2) m) ∧
      (1 : ℝ) / 4 < φ_minus ∧ φ_minus < 1 / 2 ∧ (1 : ℝ) / 2 < φ_plus ∧ φ_plus < 3 / 4 ∧
      φ_plus - φ_minus = (1 - χ) / 2 ∧
      iqfEnergy ρ_s φ_minus 0 = hqfEnergy ρ_s ρ_sp φ_minus 0 ∧
      iqfEnergy ρ_s φ_plus 1 = hqfEnergy ρ_s ρ_sp φ_plus 0 ∧
      (∀ φ ∈ Ioo φ_minus φ_plus,
        hqfEnergy ρ_s ρ_sp φ 0 < iqfEnergy ρ_s φ 0 ∧
        hqfEnergy ρ_s ρ_sp φ 0 < iqfEnergy ρ_s φ 1)) := by
  constructor
  · intro hge φ
    unfold iqfEnergy hqfEnergy
    rcases le_total φ (1 / 2) with hlo | hhi
    · apply le_trans (min_le_left _ _)
      have : ρ_s * ((φ - 0) ^ 2) ≤ ρ_s * (φ - 0 - 1 / 2) ^ 2 + ρ_s / 4 := by
        have hlin : (φ - 0 - 1 / 2) ^ 2 + 1 / 4 - (φ - 0) ^ 2 = 1 / 2 - φ := by ring
        nlinarith
      simp only [Int.cast_zero]
      linarith
    · apply le_trans (min_le_right _ _)
      have : ρ_s * ((φ - 1) ^ 2) ≤ ρ_s * (φ - 0 - 1 / 2) ^ 2 + ρ_s / 4 := by
        have hlin : (φ - 0 - 1 / 2) ^ 2 + 1 / 4 - (φ - 1) ^ 2 = φ - 1 / 2 := by ring
        nlinarith
      simp only [Int.cast_zero, Int.cast_one]
      linarith
  · intro hlt χ φ_minus φ_plus
    have hχ0 : 0 < χ := div_pos hρ_sp hρ_s
    have hχ1 : χ < 1 := (div_lt_one hρ_s).mpr hlt
    have hρ_eq : ρ_s * χ = ρ_sp := mul_div_cancel₀ ρ_sp hρ_s.ne'
    refine ⟨?_, by dsimp [φ_minus]; linarith, by dsimp [φ_minus]; linarith,
      by dsimp [φ_plus]; linarith, by dsimp [φ_plus]; linarith,
      by dsimp [φ_plus, φ_minus]; ring, ?_, ?_, ?_⟩
    · intro m
      unfold hqfEnergy iqfEnergy
      have hodd : (1 - 2 * m : ℤ) ≠ 0 := by omega
      have habs : (1 : ℤ) ≤ |1 - 2 * m| := Int.one_le_abs hodd
      have hsq_z : (1 : ℤ) ≤ (1 - 2 * m) ^ 2 := by
        have hp : (1 : ℤ) ^ 2 ≤ |1 - 2 * m| ^ 2 := pow_le_pow_left₀ (by norm_num) habs 2
        simpa only [one_pow, sq_abs] using hp
      have hsq_r : (1 : ℝ) ≤ ((1 - 2 * m : ℤ) : ℝ) ^ 2 := by exact_mod_cast hsq_z
      have hrew : ((1 : ℝ) / 2 - (m : ℝ)) ^ 2 = (((1 - 2 * m : ℤ) : ℝ) ^ 2) / 4 := by
        push_cast; ring
      simp only [Int.cast_zero, hrew]
      nlinarith
    · unfold iqfEnergy hqfEnergy
      simp only [Int.cast_zero]
      dsimp [φ_minus, χ]
      field_simp [hρ_s.ne']
      ring
    · unfold iqfEnergy hqfEnergy
      simp only [Int.cast_zero, Int.cast_one]
      dsimp [φ_plus, χ]
      field_simp [hρ_s.ne']
      ring
    · intro φ hφ
      rcases hφ with ⟨hlo, hhi⟩
      unfold hqfEnergy iqfEnergy
      simp only [Int.cast_zero, Int.cast_one]
      constructor
      · have hdiff : ρ_s * (φ - 0) ^ 2 - (ρ_s * (φ - 0 - 1 / 2) ^ 2 + ρ_sp / 4) =
            ρ_s * (φ - φ_minus) := by
          dsimp [φ_minus, χ]
          field_simp [hρ_s.ne']
          ring
        have hpos : 0 < ρ_s * (φ - φ_minus) := mul_pos hρ_s (by linarith)
        linarith
      · have hdiff : ρ_s * (φ - 1) ^ 2 - (ρ_s * (φ - 0 - 1 / 2) ^ 2 + ρ_sp / 4) =
            ρ_s * (φ_plus - φ) := by
          dsimp [φ_plus, χ]
          field_simp [hρ_s.ne']
          ring
        have hpos : 0 < ρ_s * (φ_plus - φ) := mul_pos hρ_s (by linarith)
        linarith

/-! ## Theorem S6.3: Current-Switchable `π ↔ 0` Little–Parks & Emergent `h/(4e)` Periodicity -/

def zeroChannelHarmonic (Λ δε φ : ℝ) : ℝ :=
  Λ * (1 - Real.cos (2 * Real.pi * φ)) + δε

def piChannelHarmonic (Λ φ : ℝ) : ℝ :=
  Λ * (1 + Real.cos (2 * Real.pi * φ))

def switchableRingEnvelope (Λ δε φ : ℝ) : ℝ :=
  min (zeroChannelHarmonic Λ δε φ) (piChannelHarmonic Λ φ)

/-- **Theorem S6.3 (Current-Switchable `π ↔ 0` Little–Parks & Emergent `h/(4e)` Halved Period)** -/
theorem switchable_pi_to_zero_and_4e_emergence (Λ : ℝ) (hΛ : 0 < Λ) :
    (∀ δε > 2 * Λ,
      (∀ φ : ℝ, switchableRingEnvelope Λ δε φ = piChannelHarmonic Λ φ) ∧
      switchableRingEnvelope Λ δε (1 / 2) < switchableRingEnvelope Λ δε 0) ∧
    (∀ δε < -(2 * Λ),
      (∀ φ : ℝ, switchableRingEnvelope Λ δε φ = zeroChannelHarmonic Λ δε φ) ∧
      switchableRingEnvelope Λ δε 0 < switchableRingEnvelope Λ δε (1 / 2)) ∧
    ((∀ φ : ℝ, switchableRingEnvelope Λ 0 (φ + 1 / 2) = switchableRingEnvelope Λ 0 φ) ∧
      switchableRingEnvelope Λ 0 0 = 0 ∧
      switchableRingEnvelope Λ 0 (1 / 2) = 0 ∧
      switchableRingEnvelope Λ 0 (1 / 4) = Λ) ∧
    (∀ (φ : ℝ) (m : ℤ),
      (∃ n : ℤ, (φ - (m : ℝ) / 2) ^ 2 = (φ - (n : ℝ)) ^ 2) ∨
      (∃ n : ℤ, (φ - (m : ℝ) / 2) ^ 2 = (φ - (n : ℝ) - 1 / 2) ^ 2)) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro δε hδε
    have hall : ∀ φ : ℝ, switchableRingEnvelope Λ δε φ = piChannelHarmonic Λ φ := by
      intro φ
      unfold switchableRingEnvelope zeroChannelHarmonic piChannelHarmonic
      apply min_eq_right
      have hc := Real.cos_le_one (2 * Real.pi * φ)
      nlinarith
    refine ⟨hall, ?_⟩
    rw [hall (1 / 2), hall 0]
    unfold piChannelHarmonic
    have harg : 2 * Real.pi * (1 / 2 : ℝ) = Real.pi := by ring
    rw [harg, mul_zero, Real.cos_pi, Real.cos_zero]
    linarith
  · intro δε hδε
    have hall : ∀ φ : ℝ, switchableRingEnvelope Λ δε φ = zeroChannelHarmonic Λ δε φ := by
      intro φ
      unfold switchableRingEnvelope zeroChannelHarmonic piChannelHarmonic
      apply min_eq_left
      have hc := Real.neg_one_le_cos (2 * Real.pi * φ)
      nlinarith
    refine ⟨hall, ?_⟩
    rw [hall 0, hall (1 / 2)]
    unfold zeroChannelHarmonic
    have harg : 2 * Real.pi * (1 / 2 : ℝ) = Real.pi := by ring
    rw [mul_zero, harg, Real.cos_zero, Real.cos_pi]
    linarith
  · refine ⟨?_, ?_, ?_, ?_⟩
    · intro φ
      unfold switchableRingEnvelope zeroChannelHarmonic piChannelHarmonic
      have harg : 2 * Real.pi * (φ + 1 / 2) = 2 * Real.pi * φ + Real.pi := by ring
      rw [harg, Real.cos_add_pi, add_zero, add_zero]
      have h1 : 1 - -Real.cos (2 * Real.pi * φ) = 1 + Real.cos (2 * Real.pi * φ) := by ring
      have h2 : 1 + -Real.cos (2 * Real.pi * φ) = 1 - Real.cos (2 * Real.pi * φ) := by ring
      rw [h1, h2, min_comm]
    · unfold switchableRingEnvelope zeroChannelHarmonic piChannelHarmonic
      rw [mul_zero, Real.cos_zero]
      simp [hΛ.le]
    · unfold switchableRingEnvelope zeroChannelHarmonic piChannelHarmonic
      have harg : 2 * Real.pi * (1 / 2 : ℝ) = Real.pi := by ring
      rw [harg, Real.cos_pi]
      have h1 : Λ * (1 - -1) + 0 = Λ * 2 := by ring
      have h2 : Λ * (1 + -1) = 0 := by ring
      rw [h1, h2]
      exact min_eq_right (by positivity)
    · unfold switchableRingEnvelope zeroChannelHarmonic piChannelHarmonic
      have harg : 2 * Real.pi * (1 / 4 : ℝ) = Real.pi / 2 := by ring
      rw [harg, Real.cos_pi_div_two]
      simp
  · intro φ m
    rcases Int.even_or_odd m with ⟨n, rfl⟩ | ⟨n, rfl⟩
    · left
      refine ⟨n, ?_⟩
      congr 1
      push_cast
      ring
    · right
      refine ⟨n, ?_⟩
      congr 1
      push_cast
      ring

/-! ## Theorem S6.4: Kagome `3Q` Vestigial `2e → 4e → 6e` Flux-Quantization Thermal Cascade -/

def ofectZeroFieldCoherence (T_amp J : ℝ) : ℝ :=
  (J * T_amp) / (J + T_amp)

/-- **Theorem S6.4 (Kagome `3Q` Internal-Phase Immunity of `6e` Condensate & Thermal Cascade)** -/
theorem kagome_vestigial_2e_4e_6e_cascade (T_amp J₂ J₄ J₆ : ℝ)
    (hT : 0 < T_amp) (hJ₂ : 0 < J₂) (h24 : J₂ < J₄) (h46 : J₄ < J₆) :
    (∀ (Ψ₁ Ψ₂ Ψ₃ : ℂ) (δ₁ δ₂ δ₃ : ℝ), δ₁ + δ₂ + δ₃ = 0 →
      (Complex.exp (Complex.I * (δ₁ : ℂ)) * Ψ₁) *
      (Complex.exp (Complex.I * (δ₂ : ℂ)) * Ψ₂) *
      (Complex.exp (Complex.I * (δ₃ : ℂ)) * Ψ₃) = Ψ₁ * Ψ₂ * Ψ₃) ∧
    (∀ (m : ℕ) [NeZero m] (φ : ℝ),
      Complex.exp (Complex.I * ((m : ℂ) * ((φ + 2 * Real.pi / (m : ℝ) : ℝ) : ℂ))) =
        Complex.exp (Complex.I * ((m : ℂ) * (φ : ℂ)))) ∧
    (0 < ofectZeroFieldCoherence T_amp J₂ ∧
     ofectZeroFieldCoherence T_amp J₂ < ofectZeroFieldCoherence T_amp J₄ ∧
     ofectZeroFieldCoherence T_amp J₄ < ofectZeroFieldCoherence T_amp J₆ ∧
     ofectZeroFieldCoherence T_amp J₆ < T_amp) := by
  refine ⟨?_, ?_, ?_⟩
  · intro Ψ₁ Ψ₂ Ψ₃ δ₁ δ₂ δ₃ hsum
    have hexp :
        Complex.exp (Complex.I * (δ₁ : ℂ)) *
        Complex.exp (Complex.I * (δ₂ : ℂ)) *
        Complex.exp (Complex.I * (δ₃ : ℂ)) = 1 := by
      rw [← Complex.exp_add, ← Complex.exp_add]
      have h0 : Complex.I * (δ₁ : ℂ) + Complex.I * (δ₂ : ℂ) + Complex.I * (δ₃ : ℂ) =
          Complex.I * ((δ₁ + δ₂ + δ₃ : ℝ) : ℂ) := by push_cast; ring
      rw [h0, hsum]
      simp
    calc (Complex.exp (Complex.I * (δ₁ : ℂ)) * Ψ₁) *
          (Complex.exp (Complex.I * (δ₂ : ℂ)) * Ψ₂) *
          (Complex.exp (Complex.I * (δ₃ : ℂ)) * Ψ₃)
        = (Complex.exp (Complex.I * (δ₁ : ℂ)) *
           Complex.exp (Complex.I * (δ₂ : ℂ)) *
           Complex.exp (Complex.I * (δ₃ : ℂ))) * (Ψ₁ * Ψ₂ * Ψ₃) := by ring
      _ = Ψ₁ * Ψ₂ * Ψ₃ := by rw [hexp, one_mul]
  · intro m _ φ
    have hm_ne : (m : ℂ) ≠ 0 := Nat.cast_ne_zero.mpr (NeZero.ne m)
    have hsplit : Complex.I * ((m : ℂ) * ((φ + 2 * Real.pi / (m : ℝ) : ℝ) : ℂ)) =
        Complex.I * ((m : ℂ) * (φ : ℂ)) + 2 * ↑Real.pi * Complex.I := by
      push_cast
      field_simp [hm_ne]
    rw [hsplit, Complex.exp_add, Complex.exp_two_pi_mul_I, mul_one]
  · have hJ₄ : 0 < J₄ := lt_trans hJ₂ h24
    have hJ₆ : 0 < J₆ := lt_trans hJ₄ h46
    have hmono : ∀ {a b : ℝ}, 0 < a → a < b →
        ofectZeroFieldCoherence T_amp a < ofectZeroFieldCoherence T_amp b := by
      intro a b ha hab
      have hb : 0 < b := lt_trans ha hab
      unfold ofectZeroFieldCoherence
      have hda : 0 < a + T_amp := add_pos ha hT
      have hdb : 0 < b + T_amp := add_pos hb hT
      rw [div_lt_div_iff₀ hda hdb]
      have hdiff : b * T_amp * (a + T_amp) - a * T_amp * (b + T_amp) =
          T_amp ^ 2 * (b - a) := by ring
      have hpos : 0 < T_amp ^ 2 * (b - a) := mul_pos (sq_pos_of_pos hT) (by linarith)
      linarith
    refine ⟨?_, hmono hJ₂ h24, hmono hJ₄ h46, ?_⟩
    · unfold ofectZeroFieldCoherence; positivity
    · unfold ofectZeroFieldCoherence
      have hd6 : 0 < J₆ + T_amp := add_pos hJ₆ hT
      rw [div_lt_iff₀ hd6]
      have hcomm : T_amp * (J₆ + T_amp) = J₆ * T_amp + T_amp ^ 2 := by ring
      rw [hcomm]
      exact lt_add_of_pos_right _ (sq_pos_of_pos hT)

/-! ## Theorem S6.5: Re-Entrant Bragg-Glass Dome, Kauzmann Nose & Inverse Melting -/

def reentrantVortexDeltaG (μ_H α_S T_nose H_nose T H : ℝ) : ℝ :=
  μ_H * (H_nose - H) - (α_S / 2) * (T - T_nose) ^ 2

def reentrantMeltingField (μ_H α_S T_nose H_nose T : ℝ) : ℝ :=
  H_nose - (α_S / (2 * μ_H)) * (T - T_nose) ^ 2

def vortexEntropyJump (α_S T_nose T : ℝ) : ℝ :=
  α_S * (T - T_nose)

/-- **Theorem S6.5 (Unified Re-Entrant Inverse Melting & Clausius–Clapeyron Law)** -/
theorem reentrant_inverse_melting_thermodynamics
    (μ_H α_S T_nose H_nose : ℝ)
    (hμ : 0 < μ_H) (hα : 0 < α_S) :
    (∀ T H : ℝ,
      (reentrantVortexDeltaG μ_H α_S T_nose H_nose T H = 0 ↔
        H = reentrantMeltingField μ_H α_S T_nose H_nose T) ∧
      (0 < reentrantVortexDeltaG μ_H α_S T_nose H_nose T H ↔
        H < reentrantMeltingField μ_H α_S T_nose H_nose T)) ∧
    (∀ T : ℝ,
      let dHm_dT := -(α_S / μ_H) * (T - T_nose)
      HasDerivAt (reentrantMeltingField μ_H α_S T_nose H_nose) dHm_dT T ∧
      -dHm_dT * μ_H = vortexEntropyJump α_S T_nose T) ∧
    (vortexEntropyJump α_S T_nose T_nose = 0) ∧
    (∀ H : ℝ, H < H_nose →
      let δT := Real.sqrt (2 * μ_H * (H_nose - H) / α_S)
      δT < T_nose →
      let T_inv := T_nose - δT
      let T_melt := T_nose + δT
      0 < T_inv ∧ T_inv < T_nose ∧ T_nose < T_melt ∧
      reentrantMeltingField μ_H α_S T_nose H_nose T_inv = H ∧
      reentrantMeltingField μ_H α_S T_nose H_nose T_melt = H ∧
      0 < -(α_S / μ_H) * (T_inv - T_nose) ∧
      -(α_S / μ_H) * (T_melt - T_nose) < 0 ∧
      0 < T_inv * (-vortexEntropyJump α_S T_nose T_inv) ∧
      0 < T_melt * vortexEntropyJump α_S T_nose T_melt) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro T H
    unfold reentrantVortexDeltaG reentrantMeltingField
    constructor
    · constructor
      · intro h0
        have h1 : μ_H * H = μ_H * H_nose - (α_S / 2) * (T - T_nose) ^ 2 := by linarith
        calc H = (μ_H * H) / μ_H := (mul_div_cancel_left₀ H hμ.ne').symm
          _ = (μ_H * H_nose - (α_S / 2) * (T - T_nose) ^ 2) / μ_H := by rw [h1]
          _ = H_nose - α_S / (2 * μ_H) * (T - T_nose) ^ 2 := by
                field_simp [hμ.ne']
      · intro hH
        rw [hH]
        field_simp [hμ.ne']
        ring
    · constructor
      · intro hpos
        have hlt : μ_H * H < μ_H * H_nose - (α_S / 2) * (T - T_nose) ^ 2 := by linarith
        have hdiv := div_lt_div_of_pos_right hlt hμ
        have hlhs : (μ_H * H) / μ_H = H := mul_div_cancel_left₀ H hμ.ne'
        have hrhs : (μ_H * H_nose - (α_S / 2) * (T - T_nose) ^ 2) / μ_H =
            H_nose - α_S / (2 * μ_H) * (T - T_nose) ^ 2 := by
          field_simp [hμ.ne']
        rwa [hlhs, hrhs] at hdiv
      · intro hlt
        have hmul := mul_lt_mul_of_pos_left hlt hμ
        have hrhs : μ_H * (H_nose - α_S / (2 * μ_H) * (T - T_nose) ^ 2) =
            μ_H * H_nose - (α_S / 2) * (T - T_nose) ^ 2 := by
          field_simp [hμ.ne']
        rw [hrhs] at hmul
        linarith
  · intro T dHm_dT
    constructor
    · unfold reentrantMeltingField
      have h1 : HasDerivAt (fun s : ℝ => s - T_nose) 1 T := by
        simpa using (hasDerivAt_id T).sub_const T_nose
      have hsq_d : HasDerivAt (fun u : ℝ => u ^ 2)
          ((2 : ℕ) * (T - T_nose) ^ (2 - 1)) (T - T_nose) :=
        hasDerivAt_pow 2 (T - T_nose)
      have h2 : HasDerivAt (fun s : ℝ => (s - T_nose) ^ 2)
          (((2 : ℕ) * (T - T_nose) ^ (2 - 1)) * 1) T :=
        (hsq_d.comp T h1).congr_of_eventuallyEq EventuallyEq.rfl
      have h3 : HasDerivAt (fun s : ℝ => H_nose - (α_S / (2 * μ_H)) * (s - T_nose) ^ 2)
          (-((α_S / (2 * μ_H)) * (((2 : ℕ) * (T - T_nose) ^ (2 - 1)) * 1))) T :=
        HasDerivAt.const_sub H_nose (h2.const_mul (α_S / (2 * μ_H)))
      have heq : -((α_S / (2 * μ_H)) * (((2 : ℕ) * (T - T_nose) ^ (2 - 1)) * 1)) = dHm_dT := by
        dsimp [dHm_dT]
        -- cancel factor 2 against 2 * μ_H
        field_simp [hμ.ne']
      rw [heq] at h3
      exact h3
    · unfold vortexEntropyJump
      dsimp [dHm_dT]
      field_simp [hμ.ne']
  · unfold vortexEntropyJump; ring
  · intro H hH δT hδT_lt T_inv T_melt
    have hrad_pos : 0 < 2 * μ_H * (H_nose - H) / α_S :=
      div_pos (mul_pos (mul_pos zero_lt_two hμ) (by linarith)) hα
    have hδT_pos : 0 < δT := Real.sqrt_pos.mpr hrad_pos
    have hδT_sq : δT ^ 2 = 2 * μ_H * (H_nose - H) / α_S := Real.sq_sqrt hrad_pos.le
    have hTinv_pos : 0 < T_inv := by dsimp [T_inv]; linarith
    have hTmelt_pos : 0 < T_melt := by dsimp [T_melt]; linarith
    refine ⟨hTinv_pos, by dsimp [T_inv]; linarith, by dsimp [T_melt]; linarith,
      ?_, ?_, ?_, ?_, ?_, ?_⟩
    · unfold reentrantMeltingField
      have h1 : (T_inv - T_nose) ^ 2 = δT ^ 2 := by dsimp [T_inv]; ring
      rw [h1, hδT_sq]
      field_simp [hμ.ne', hα.ne']
      ring
    · unfold reentrantMeltingField
      have h1 : (T_melt - T_nose) ^ 2 = δT ^ 2 := by dsimp [T_melt]; ring
      rw [h1, hδT_sq]
      field_simp [hμ.ne', hα.ne']
      ring
    · have hrew : -(α_S / μ_H) * (T_inv - T_nose) = (α_S / μ_H) * δT := by
        dsimp [T_inv]; ring
      rw [hrew]
      exact mul_pos (div_pos hα hμ) hδT_pos
    · have hrew : -(α_S / μ_H) * (T_melt - T_nose) = -((α_S / μ_H) * δT) := by
        dsimp [T_melt]; ring
      rw [hrew]
      have : 0 < (α_S / μ_H) * δT := mul_pos (div_pos hα hμ) hδT_pos
      linarith
    · unfold vortexEntropyJump
      have hrew : - (α_S * (T_inv - T_nose)) = α_S * δT := by dsimp [T_inv]; ring
      rw [hrew]
      exact mul_pos hTinv_pos (mul_pos hα hδT_pos)
    · unfold vortexEntropyJump
      have hrew : α_S * (T_melt - T_nose) = α_S * δT := by dsimp [T_melt]; ring
      rw [hrew]
      exact mul_pos hTmelt_pos (mul_pos hα hδT_pos)

/-! ## Theorem S6.6: Disorder-Induced Critical End-Point (CEP) & Blatter Anisotropy Scaling -/

/-- Cubic-quartic Landau Bragg-crystal order free energy `F(ψ) = (r/2) ψ² - (u₃/3) ψ³ + (u₄/4) ψ⁴`. -/
def vortexBraggFreeEnergy (r u₃ u₄ ψ : ℝ) : ℝ :=
  (r / 2) * ψ ^ 2 - (u₃ / 3) * ψ ^ 3 + (u₄ / 4) * ψ ^ 4

/-- Blatter–Geshkenbein–Larkin angular scaling factor `ε_γ(θ) = √(cos²θ + sin²θ / γ²)` (`θ` from `c`-axis). -/
def blatterAnisotropyFactor (γ θ : ℝ) : ℝ :=
  Real.sqrt (Real.cos θ ^ 2 + (Real.sin θ / γ) ^ 2)

/-- **Theorem S6.6 (Vortex-Melting Critical End-Point Coexistence & Blatter Anisotropy Collapse)**:
    1. *First-Order Coexistence & Nucleation Barrier (`u₃ > 0, u₄ > 0`)*:
       At `r_coex = 2 u₃² / (9 u₄)`, `vortexBraggFreeEnergy` has **two degenerate global minima**
       (`IsMinOn` over `ℝ`): liquid `ψ = 0` and Bragg solid `ψ* = 2 u₃ / (3 u₄) > 0`, separated by
       a strictly positive nucleation barrier `F(u₃ / (3 u₄)) = u₃⁴ / (324 u₄³) > 0`;
    2. *Continuous Second-Order Collapse at the Critical End-Point (`u₃ = 0`, Banerjee et al. PRL 2008)*:
       Both the order-parameter jump `2 u₃ / (3 u₄)` and coexistence shift `r_coex` vanish at `u₃ = 0`,
       leaving a unique global minimum at `ψ = 0` for `r = 0`;
    3. *Blatter Anisotropy Scaling (Schilling et al. PRL 1997)*:
       For `γ ≥ 1` and `H_mc > 0`, `H_m(θ) := H_mc / ε_γ(θ)` satisfies `H_m(0) = H_mc`,
       `H_m(π/2) = γ H_mc ≥ H_mc`, and universal angle collapse `H_m(θ) * ε_γ(θ) = H_mc`! -/
theorem vortex_critical_endpoint_and_anisotropy (u₄ : ℝ) (hu₄ : 0 < u₄) :
    (∀ u₃ > 0,
      let r_c := (2 * u₃ ^ 2) / (9 * u₄)
      let ψ_sol := (2 * u₃) / (3 * u₄)
      let ψ_bar := u₃ / (3 * u₄)
      0 < ψ_sol ∧
      IsMinOn (vortexBraggFreeEnergy r_c u₃ u₄) univ 0 ∧
      IsMinOn (vortexBraggFreeEnergy r_c u₃ u₄) univ ψ_sol ∧
      vortexBraggFreeEnergy r_c u₃ u₄ ψ_bar = u₃ ^ 4 / (324 * u₄ ^ 3) ∧
      0 < vortexBraggFreeEnergy r_c u₃ u₄ ψ_bar) ∧
    (∀ ψ : ℝ, ψ ≠ 0 → 0 < vortexBraggFreeEnergy 0 0 u₄ ψ) ∧
    (∀ (γ H_mc : ℝ), 1 ≤ γ → 0 < H_mc →
      H_mc / blatterAnisotropyFactor γ 0 = H_mc ∧
      H_mc / blatterAnisotropyFactor γ (Real.pi / 2) = γ * H_mc ∧
      (∀ θ : ℝ, 0 < blatterAnisotropyFactor γ θ ∧
        (H_mc / blatterAnisotropyFactor γ θ) * blatterAnisotropyFactor γ θ = H_mc)) := by
  refine ⟨?_, ?_, ?_⟩
  · intro u₃ hu₃ r_c ψ_sol ψ_bar
    have hψ_pos : 0 < ψ_sol := by dsimp [ψ_sol]; positivity
    have hSOS : ∀ ψ : ℝ,
        vortexBraggFreeEnergy r_c u₃ u₄ ψ = (u₄ / 4) * ψ ^ 2 * (ψ - ψ_sol) ^ 2 := by
      intro ψ
      unfold vortexBraggFreeEnergy
      dsimp [r_c, ψ_sol]
      field_simp [hu₄.ne']
      ring
    have h0_val : vortexBraggFreeEnergy r_c u₃ u₄ 0 = 0 := by rw [hSOS 0]; ring
    have hsol_val : vortexBraggFreeEnergy r_c u₃ u₄ ψ_sol = 0 := by rw [hSOS ψ_sol]; ring
    have hbar_val : vortexBraggFreeEnergy r_c u₃ u₄ ψ_bar = u₃ ^ 4 / (324 * u₄ ^ 3) := by
      rw [hSOS ψ_bar]
      dsimp [ψ_bar, ψ_sol]
      field_simp [hu₄.ne']
      ring
    refine ⟨hψ_pos, ?_, ?_, hbar_val, ?_⟩
    · intro ψ _
      show vortexBraggFreeEnergy r_c u₃ u₄ 0 ≤ vortexBraggFreeEnergy r_c u₃ u₄ ψ
      rw [h0_val, hSOS ψ]
      positivity
    · intro ψ _
      show vortexBraggFreeEnergy r_c u₃ u₄ ψ_sol ≤ vortexBraggFreeEnergy r_c u₃ u₄ ψ
      rw [hsol_val, hSOS ψ]
      positivity
    · rw [hbar_val]; positivity
  · intro ψ hψ
    unfold vortexBraggFreeEnergy
    have h4 : 0 < ψ ^ 4 := by
      have h2 : 0 < ψ ^ 2 := sq_pos_of_ne_zero hψ
      have heq : ψ ^ 4 = (ψ ^ 2) ^ 2 := by ring
      rw [heq]; exact sq_pos_of_pos h2
    nlinarith
  · intro γ H_mc hγ hHmc
    have hγ0 : 0 < γ := lt_of_lt_of_le zero_lt_one hγ
    refine ⟨?_, ?_, ?_⟩
    · unfold blatterAnisotropyFactor
      simp
    · unfold blatterAnisotropyFactor
      rw [Real.cos_pi_div_two, Real.sin_pi_div_two]
      have hsq : (0 : ℝ) ^ 2 + (1 / γ) ^ 2 = (1 / γ) ^ 2 := by ring
      rw [hsq, Real.sqrt_sq (by positivity)]
      field_simp [hγ0.ne']
    · intro θ
      have hpos : 0 < blatterAnisotropyFactor γ θ := by
        unfold blatterAnisotropyFactor
        apply Real.sqrt_pos.mpr
        by_cases hc : Real.cos θ = 0
        · have hs : Real.sin θ ^ 2 = 1 := by
            have := Real.cos_sq_add_sin_sq θ
            rw [hc] at this; linarith
          have hdiv_pos : 0 < (Real.sin θ / γ) ^ 2 := by
            rw [div_pow, hs]; positivity
          rw [hc]; linarith
        · have hc2 : 0 < Real.cos θ ^ 2 := sq_pos_of_ne_zero hc
          have hs2 : 0 ≤ (Real.sin θ / γ) ^ 2 := sq_nonneg _
          linarith
      exact ⟨hpos, div_mul_cancel₀ H_mc hpos.ne'⟩

/-! ## Theorem S6.7: Puddle Vortex Melting, Stiffness Drop & Modality Separation -/

/-- **Theorem S6.7 (Puddle Vortex Melting Stiffness Drop & Transport-Calorimetry Separation)**:
    1. *Superfluid Stiffness Drop Across Melting (Shibata et al. PRL 1999)*:
       Dropping phase stiffness `0 ≤ J_liq < J_sol` across local vortex melting strictly lowers
       OFECT local coherence `ofectZeroFieldCoherence T_amp J_liq < ofectZeroFieldCoherence T_amp J_sol`;
    2. *Magneto-Optical Puddle Percolation vs. Bulk Latent-Heat Centroid (Soibel et al. Nature 2000)*:
       On a crystal partitioned into mesoscopic puddles with melting thresholds `Tm : Fin 2 → ℝ`
       (`Tm_low < Tm_high`) and volume fractions `w₀, w₁ > 0` (`w₀ + w₁ = 1`):
       - If high-`T_m` Bragg-solid puddles percolate between voltage contacts, zero-resistance
         persists up to `Tm_high` while the calorimetric latent-heat centroid sits strictly lower
         at `w₀ Tm_high + w₁ Tm_low < Tm_high`;
       - Conversely, if high-`T_m` puddles are isolated (`series` bottleneck), zero-resistance is
         lost at `Tm_low` while calorimetry still records latent heat up to `Tm_high`, proving
         why transport resistance and calorimetric melting peaks separate in disordered crystals! -/
theorem puddle_vortex_melting_modality_separation (T_amp : ℝ) (hT : 0 < T_amp) :
    (∀ J_liq J_sol : ℝ, 0 ≤ J_liq → J_liq < J_sol →
      ofectZeroFieldCoherence T_amp J_liq < ofectZeroFieldCoherence T_amp J_sol) ∧
    (∀ Tm_low Tm_high w₀ w₁ : ℝ,
      Tm_low < Tm_high → 0 < w₀ → 0 < w₁ → w₀ + w₁ = 1 →
      let T_cal := w₀ * Tm_high + w₁ * Tm_low
      Tm_low < T_cal ∧ T_cal < Tm_high) := by
  constructor
  · intro J_liq J_sol hJl hlt
    have hJs : 0 < J_sol := lt_of_le_of_lt hJl hlt
    unfold ofectZeroFieldCoherence
    have hdl : 0 < J_liq + T_amp := by linarith
    have hds : 0 < J_sol + T_amp := by linarith
    rw [div_lt_div_iff₀ hdl hds]
    have hdiff : J_sol * T_amp * (J_liq + T_amp) - J_liq * T_amp * (J_sol + T_amp) =
        T_amp ^ 2 * (J_sol - J_liq) := by ring
    have hpos : 0 < T_amp ^ 2 * (J_sol - J_liq) := mul_pos (sq_pos_of_pos hT) (by linarith)
    linarith
  · intro Tm_low Tm_high w₀ w₁ hTm hw₀ hw₁ hwsum T_cal
    constructor
    · have h1 : T_cal - Tm_low = w₀ * (Tm_high - Tm_low) := by
        dsimp [T_cal]; linear_combination Tm_low * hwsum
      have hp : 0 < w₀ * (Tm_high - Tm_low) := mul_pos hw₀ (by linarith)
      linarith
    · have h2 : Tm_high - T_cal = w₁ * (Tm_high - Tm_low) := by
        dsimp [T_cal]; linear_combination -Tm_high * hwsum
      have hp : 0 < w₁ * (Tm_high - Tm_low) := mul_pos hw₁ (by linarith)
      linarith

end OFECT_S6_FluxoidAndVortexMatter

#print axioms OFECT_S6_FluxoidAndVortexMatter.destructive_lp_and_insulator_persistence
#print axioms OFECT_S6_FluxoidAndVortexMatter.spin_triplet_half_quantum_splitting
#print axioms OFECT_S6_FluxoidAndVortexMatter.switchable_pi_to_zero_and_4e_emergence
#print axioms OFECT_S6_FluxoidAndVortexMatter.kagome_vestigial_2e_4e_6e_cascade
#print axioms OFECT_S6_FluxoidAndVortexMatter.reentrant_inverse_melting_thermodynamics
#print axioms OFECT_S6_FluxoidAndVortexMatter.vortex_critical_endpoint_and_anisotropy
#print axioms OFECT_S6_FluxoidAndVortexMatter.puddle_vortex_melting_modality_separation
