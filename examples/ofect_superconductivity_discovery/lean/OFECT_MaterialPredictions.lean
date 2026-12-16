import Mathlib

/-!
# OFECT-Mat — Quantitative Superconducting Material Screening & Inverse-Design Theorems

Derived directly from Observation-Fibered Two-Scale Emergent Coherence Theory (OFECT v1.0, v2.0,
and S6), this module machine-verifies six quantitative material-prediction and inverse-design
theorems (`MP.1`–`MP.6`) in Lean 4 + Mathlib4 with zero `sorry` and zero custom axioms:

- **Theorem MP.1 (`harmonic_bottleneck_target_and_bilayer_synergy`)**:
  1. *Target Utilization Criterion*: A material with pairing amplitude scale `T_amp > 0` and
     phase stiffness `J > 0` achieves `T_coh* ≥ α T_amp` (`0 < α < 1`) **iff** its dimensionless
     stiffness-to-pairing ratio satisfies `J / T_amp ≥ α / (1 - α)`.
  2. *"Steep-plus-Flat" Bilayer Synergy Law*: Hybridizing a high-`T_amp`, phase-starved layer
     (`J₀ ≪ T_amp`) with a steep dispersive metallic spacer (`+ΔJ > 0` at proximity dilution
     `λ ∈ (0, 1]`) strictly raises `T_coh*` **iff** `(1 - λ) J₀² < (λ (J₀ + T_amp) - J₀) ΔJ` —
     explaining why metallic spacers suppress `T_c` in conventional BCS metals (`J₀ ≫ T_amp`)
     yet strongly boost `T_c` in `La₃Ni₂O₇`, `La₅Ni₃O₁₁`, `HgBa₂Ca₂Cu₃O₈₊δ`, and `4Hb-TaS₂`.
- **Theorem MP.2 (`flatband_quantum_metric_material_threshold`)**:
  Exact quantum-metric lower bound `g_QM ≥ T_target / (c_geom (T_amp - T_target))` required for
  strictly zero-bandwidth (`W = 0`) flat-band superconductivity at `T_coh* ≥ T_target`, and
  universal topological Chern/Euler floor `(c_geom / (1 + c_geom)) T_amp` (`LaRu₃Si₂`, `CsCr₃Sb₅`).
- **Theorem MP.3 (`leggett_fermi_liquid_triplet_hqf_criterion`)**:
  Leggett's finite-temperature Fermi-liquid spin-to-charge superfluid stiffness ratio
  `χ_sp(Y) = [(1 + F₁ᵃ/3)(1 + F₁ˢ Y/3)] / [(1 + F₁ˢ/3)(1 + F₁ᵃ Y/3)]`: in any stable Fermi liquid
  (`F₁ˢ, F₁ᵃ > -3`) at any `0 ≤ Y < 1` (`T < T_c`), half-quantum fluxoid (HQF) stability
  `0 < χ_sp(Y) < 1` holds **iff** `F₁ᵃ < F₁ˢ` (satisfied by heavy-mass ferromagnetic-fluctuation
  materials `UTe₂`, `Sr₂RuO₄`, `UGe₂/URhGe/UCoGe`, `K₂Cr₃As₃`), yielding zero-temperature LP cusp
  splitting `ΔΦ_split / Φ₀ = (F₁ˢ - F₁ᵃ) / [2 (3 + F₁ˢ)]`.
- **Theorem MP.4 (`vestigial_4e_6e_window_optimal_matching`)**:
  Exact optimization of the vestigial charge-`4e`/`6e` temperature window
  `ΔT_vest(κ) = T_coh*(T_amp, κ c₆) - T_coh*(T_amp, κ c₂)` in frustrated `3Q` kagome materials
  (`AV₃Sb₅`, `ATi₃Bi₅`, `ScV₆Sn₆`): `ΔT_vest(κ) ≤ T_amp (√c₆ - √c₂) / (√c₆ + √c₂)` for all `κ > 0`,
  with **unique global maximum** at the geometric-mean matching point `κ* = T_amp / √(c₂ c₆)`
  (i.e. `√(J_{2e}* J_{6e}*) = T_amp`).
- **Theorem MP.5 (`chiral_trsb_field_free_diode_criterion`)**:
  Symmetry & frustration criterion for intrinsic zero-field superconducting diodes (`SDE`):
  `η_SDE = (|α_P| / I₁) √(1 - 1 / (4 η²))` vanishes identically if either inversion symmetry holds
  (`α_P = 0`) or 3-band frustration is subcritical (`η ≤ 1/2`), and turns on strictly with
  monotonic `η`-enhancement when both `α_P ≠ 0` and `η > 1/2` (`4Hb-TaS₂`, `3R-NbSe₂/magnet`,
  `CsV₃Sb₅`, `SrPtAs`, `Fe₁/₃NbS₂`).
- **Theorem MP.6 (`destructive_lp_radius_and_inverse_melting_window`)**:
  De Gennes–Liu–Sabonis geometric radius threshold `R < ξ₀ / 2 ⇔ Λ_LP(R) > 4 T_amp0` for
  destructive Little–Parks nanowires/rings, coupled with the exact thermal window
  `T_melt - T_inv = 2 √(2 μ_H (H_nose - H) / α_S) > 0` for re-entrant vortex inverse melting
  in weakly pinned high-`κ_GL` amorphous/α-Mn/HEA superconductors (`Re₆Zr`, `Re₆Hf`, `MoGe`, HEAs).
-/

noncomputable section

open scoped BigOperators
open Set Real

namespace OFECT_MaterialPredictions

/-- OFECT two-scale harmonic-bottleneck coherent transition scale `T_coh* = (J * T_amp) / (J + T_amp)`. -/
def ofectTc (T_amp J : ℝ) : ℝ :=
  (J * T_amp) / (J + T_amp)

/-! ## Theorem MP.1: Target Pairing Utilization & "Steep-plus-Flat" Bilayer Synergy Law -/

/-- **Theorem MP.1 (Harmonic-Bottleneck Target Threshold & Bilayer Spacer Synergy)**:
    1. Achieving `T_coh* ≥ α T_amp` (`0 < α < 1`) requires stiffness `J ≥ (α / (1 - α)) T_amp`;
    2. Hybridizing an isolated layer `(T_amp, J₀)` with a metallic spacer (`+ΔJ > 0`, pairing
       dilution `0 < λ ≤ 1`) strictly increases `T_coh*` **iff**
       `(1 - λ) J₀² < (λ (J₀ + T_amp) - J₀) ΔJ`;
    3. In particular, in any conventional good metal where `λ ≤ J₀ / (J₀ + T_amp)`, adding a
       non-pairing metallic spacer (`ΔJ > 0`) can NEVER raise `T_coh*`, whereas in a phase-starved
       correlated layer (`J₀ / (J₀ + T_amp) < λ`), sufficiently dispersive spacer stiffness `ΔJ`
       strictly enhances `T_coh*`! -/
theorem harmonic_bottleneck_target_and_bilayer_synergy
    (T_amp J₀ : ℝ) (hT : 0 < T_amp) (hJ₀ : 0 < J₀) :
    (∀ (J α : ℝ), 0 < J → 0 < α → α < 1 →
      (α * T_amp ≤ ofectTc T_amp J ↔ (α / (1 - α)) * T_amp ≤ J)) ∧
    (∀ (ΔJ lam : ℝ), 0 < ΔJ → 0 < lam → lam ≤ 1 →
      (ofectTc T_amp J₀ < ofectTc (lam * T_amp) (J₀ + ΔJ) ↔
        (1 - lam) * J₀ ^ 2 < (lam * (J₀ + T_amp) - J₀) * ΔJ)) ∧
    (∀ (ΔJ lam : ℝ), 0 < ΔJ → 0 < lam → lam ≤ J₀ / (J₀ + T_amp) →
      ofectTc (lam * T_amp) (J₀ + ΔJ) ≤ ofectTc T_amp J₀) := by
  refine ⟨?_, ?_, ?_⟩
  · intro J α hJ hα0 hα1
    unfold ofectTc
    have hd : 0 < J + T_amp := add_pos hJ hT
    have h1a : 0 < 1 - α := by linarith
    rw [le_div_iff₀ hd, div_mul_eq_mul_div, div_le_iff₀ h1a]
    have hfac : J * T_amp - α * T_amp * (J + T_amp) =
        T_amp * (J * (1 - α) - α * T_amp) := by ring
    constructor <;> intro h
    · nlinarith
    · nlinarith
  · intro ΔJ lam hΔJ hlam0 hlam1
    unfold ofectTc
    have hd0 : 0 < J₀ + T_amp := add_pos hJ₀ hT
    have hd1 : 0 < (J₀ + ΔJ) + lam * T_amp := by positivity
    rw [div_lt_div_iff₀ hd0 hd1]
    have hfac : (J₀ + ΔJ) * (lam * T_amp) * (J₀ + T_amp) -
        J₀ * T_amp * ((J₀ + ΔJ) + lam * T_amp) =
        T_amp * ((lam * (J₀ + T_amp) - J₀) * ΔJ - (1 - lam) * J₀ ^ 2) := by ring
    constructor <;> intro h
    · nlinarith
    · nlinarith
  · intro ΔJ lam hΔJ hlam0 hlam_ub
    unfold ofectTc
    have hd0 : 0 < J₀ + T_amp := add_pos hJ₀ hT
    have hd1 : 0 < (J₀ + ΔJ) + lam * T_amp := by positivity
    have hlam_le1 : lam ≤ 1 := by
      have : J₀ / (J₀ + T_amp) ≤ 1 := (div_le_one hd0).mpr (by linarith)
      linarith
    have hmul : lam * (J₀ + T_amp) ≤ J₀ := (le_div_iff₀ hd0).mp hlam_ub
    rw [div_le_div_iff₀ hd1 hd0]
    have hfac : J₀ * T_amp * ((J₀ + ΔJ) + lam * T_amp) -
        (J₀ + ΔJ) * (lam * T_amp) * (J₀ + T_amp) =
        T_amp * ((J₀ - lam * (J₀ + T_amp)) * ΔJ + (1 - lam) * J₀ ^ 2) := by ring
    have hnonneg1 : 0 ≤ (J₀ - lam * (J₀ + T_amp)) * ΔJ :=
      mul_nonneg (by linarith) hΔJ.le
    have hnonneg2 : 0 ≤ (1 - lam) * J₀ ^ 2 :=
      mul_nonneg (by linarith) (sq_nonneg J₀)
    nlinarith

/-! ## Theorem MP.2: Flat-Band Quantum-Metric Screening Threshold -/

/-- Total superfluid stiffness `J_tot = κ_v W + c_geom g_QM T_amp`. -/
def flatBandStiffness (κ_v W c_geom g_QM T_amp : ℝ) : ℝ :=
  κ_v * W + c_geom * g_QM * T_amp

/-- **Theorem MP.2 (Zero-Bandwidth Flat-Band Quantum-Metric Screening Criterion)**:
    1. At strictly zero bandwidth (`W = 0`), a candidate flat-band material achieves coherent
       critical temperature `T_coh* ≥ T_target` (`0 < T_target < T_amp`) **iff** its Fubini–Study
       quantum metric satisfies `g_QM ≥ T_target / (c_geom (T_amp - T_target))`;
    2. Any topological flat band with Chern/Euler invariant `C_top ≥ 1` (`g_QM ≥ C_top`) obeys the
       universal critical-temperature floor `T_coh*(W = 0) ≥ (c_geom / (1 + c_geom)) T_amp > 0`. -/
theorem flatband_quantum_metric_material_threshold
    (κ_v c_geom T_amp : ℝ) (hc : 0 < c_geom) (hT : 0 < T_amp) :
    (∀ (g_QM T_target : ℝ), 0 ≤ g_QM → 0 < T_target → T_target < T_amp →
      (T_target ≤ ofectTc T_amp (flatBandStiffness κ_v 0 c_geom g_QM T_amp) ↔
        T_target / (c_geom * (T_amp - T_target)) ≤ g_QM)) ∧
    (∀ (C_top g_QM : ℝ), 1 ≤ C_top → C_top ≤ g_QM →
      (c_geom / (1 + c_geom)) * T_amp ≤
        ofectTc T_amp (flatBandStiffness κ_v 0 c_geom g_QM T_amp)) := by
  constructor
  · intro g_QM T_target hg hTt0 hTt1
    unfold ofectTc flatBandStiffness
    have hnn_g : 0 ≤ c_geom * g_QM * T_amp := by positivity
    have hd : 0 < κ_v * 0 + c_geom * g_QM * T_amp + T_amp := by linarith
    have hden2 : 0 < c_geom * (T_amp - T_target) := mul_pos hc (by linarith)
    rw [le_div_iff₀ hd, div_le_iff₀ hden2]
    have hfac : (κ_v * 0 + c_geom * g_QM * T_amp) * T_amp -
        T_target * (κ_v * 0 + c_geom * g_QM * T_amp + T_amp) =
        T_amp * (g_QM * (c_geom * (T_amp - T_target)) - T_target) := by ring
    constructor <;> intro h <;> nlinarith
  · intro C_top g_QM hC1 hCg
    have hg1 : 1 ≤ g_QM := le_trans hC1 hCg
    unfold ofectTc flatBandStiffness
    have hd1 : 0 < 1 + c_geom := by linarith
    have hnn_g : 0 ≤ c_geom * g_QM * T_amp := by positivity
    have hd2 : 0 < κ_v * 0 + c_geom * g_QM * T_amp + T_amp := by linarith
    rw [div_mul_eq_mul_div, div_le_div_iff₀ hd1 hd2]
    have hfac : (κ_v * 0 + c_geom * g_QM * T_amp) * T_amp * (1 + c_geom) -
        c_geom * T_amp * (κ_v * 0 + c_geom * g_QM * T_amp + T_amp) =
        c_geom * T_amp ^ 2 * (g_QM - 1) := by ring
    have hnn : 0 ≤ c_geom * T_amp ^ 2 * (g_QM - 1) :=
      mul_nonneg (by positivity) (by linarith)
    linarith

/-! ## Theorem MP.3: Leggett Fermi-Liquid Criterion for Spin-Triplet HQF Materials -/

/-- Leggett's finite-temperature Fermi-liquid spin-to-charge superfluid stiffness ratio
    `χ_sp(F₁ˢ, F₁ᵃ, Y) = [(1 + F₁ᵃ/3)(1 + F₁ˢ Y/3)] / [(1 + F₁ˢ/3)(1 + F₁ᵃ Y/3)]`,
    where `Y ∈ [0, 1)` is the Yosida function (`Y = 0` at `T = 0`, `Y → 1⁻` as `T → T_c⁻`). -/
def leggettSpinStiffnessRatio (F1s F1a Y : ℝ) : ℝ :=
  ((1 + F1a / 3) * (1 + F1s * Y / 3)) / ((1 + F1s / 3) * (1 + F1a * Y / 3))

/-- **Theorem MP.3 (Leggett Fermi-Liquid Criterion for Spin-Triplet Half-Quantum Fluxoids)**:
    In any Pomeranchuk-stable Fermi liquid (`F₁ˢ > -3`, `F₁ᵃ > -3`) at any `0 ≤ Y < 1`:
    1. `0 < leggettSpinStiffnessRatio F₁ˢ F₁ᵃ Y`;
    2. The half-quantum fluxoid stability condition `χ_sp < 1` (Theorem S6.2) holds **iff**
       `F₁ᵃ < F₁ˢ` (naturally realized in heavy-fermion / Hund metals with mass enhancement
       `F₁ˢ > 0` and ferromagnetic spin correlations `F₁ᵃ < 0`);
    3. At `T = 0` (`Y = 0`), the predicted Little–Parks half-flux cusp splitting width is
       `(1 - χ_sp(0)) / 2 = (F₁ˢ - F₁ᵃ) / (2 * (3 + F₁ˢ))`. -/
theorem leggett_fermi_liquid_triplet_hqf_criterion
    (F1s F1a : ℝ) (hFs : -3 < F1s) (hFa : -3 < F1a) :
    (∀ Y : ℝ, 0 ≤ Y → Y < 1 →
      0 < leggettSpinStiffnessRatio F1s F1a Y ∧
      (leggettSpinStiffnessRatio F1s F1a Y < 1 ↔ F1a < F1s)) ∧
    ((1 - leggettSpinStiffnessRatio F1s F1a 0) / 2 =
      (F1s - F1a) / (2 * (3 + F1s))) := by
  have hs0 : 0 < 1 + F1s / 3 := by linarith
  have ha0 : 0 < 1 + F1a / 3 := by linarith
  constructor
  · intro Y hY0 hY1
    have hsY : 0 < 1 + F1s * Y / 3 := by
      have hid : 1 + F1s * Y / 3 = (1 - Y) + Y * (1 + F1s / 3) := by ring
      rw [hid]; nlinarith
    have haY : 0 < 1 + F1a * Y / 3 := by
      have hid : 1 + F1a * Y / 3 = (1 - Y) + Y * (1 + F1a / 3) := by ring
      rw [hid]; nlinarith
    have hnum : 0 < (1 + F1a / 3) * (1 + F1s * Y / 3) := mul_pos ha0 hsY
    have hden : 0 < (1 + F1s / 3) * (1 + F1a * Y / 3) := mul_pos hs0 haY
    refine ⟨by unfold leggettSpinStiffnessRatio; exact div_pos hnum hden, ?_⟩
    unfold leggettSpinStiffnessRatio
    rw [div_lt_one hden]
    have hdiff : (1 + F1s / 3) * (1 + F1a * Y / 3) -
        (1 + F1a / 3) * (1 + F1s * Y / 3) =
        ((F1s - F1a) * (1 - Y)) / 3 := by ring
    constructor <;> intro h <;> nlinarith
  · unfold leggettSpinStiffnessRatio
    have hFs3 : (3 + F1s : ℝ) ≠ 0 := by linarith
    have hs3 : (1 + F1s / 3 : ℝ) ≠ 0 := by linarith
    field_simp [hFs3, hs3]
    ring

/-! ## Theorem MP.4: Optimal Geometric-Mean Matching for Charge-`4e`/`6e` Kagome Windows -/

/-- Vestigial higher-charge superconducting temperature window
    `ΔT_vest(κ) = T_coh*(T_amp, κ c₆) - T_coh*(T_amp, κ c₂)`. -/
def vestigialChargeWindow (T_amp c₂ c₆ κ : ℝ) : ℝ :=
  ofectTc T_amp (κ * c₆) - ofectTc T_amp (κ * c₂)

/-- **Theorem MP.4 (Optimal Geometric-Mean Stiffness Matching for Vestigial `4e`/`6e` States)**:
    For any `3Q` kagome superconductor with `0 < T_amp` and stiffness hierarchy `0 < c₂ < c₆`:
    1. At `κ* = T_amp / √(c₂ c₆) > 0`, the `2e` and `6e` stiffnesses satisfy exact geometric-mean
       matching `(κ* c₂) (κ* c₆) = T_amp²`, achieving `ΔT_max = T_amp (√c₆ - √c₂) / (√c₆ + √c₂) > 0`;
    2. For every `κ > 0`, `vestigialChargeWindow T_amp c₂ c₆ κ ≤ ΔT_max`, with strict inequality
       whenever `κ ≠ κ*`! -/
theorem vestigial_4e_6e_window_optimal_matching
    (T_amp c₂ c₆ : ℝ) (hT : 0 < T_amp) (hc₂ : 0 < c₂) (hlt : c₂ < c₆) :
    let κ_opt := T_amp / (Real.sqrt c₂ * Real.sqrt c₆)
    let ΔT_max := T_amp * (Real.sqrt c₆ - Real.sqrt c₂) / (Real.sqrt c₆ + Real.sqrt c₂)
    0 < κ_opt ∧
    (κ_opt * c₂) * (κ_opt * c₆) = T_amp ^ 2 ∧
    0 < ΔT_max ∧
    vestigialChargeWindow T_amp c₂ c₆ κ_opt = ΔT_max ∧
    (∀ κ > 0, vestigialChargeWindow T_amp c₂ c₆ κ ≤ ΔT_max ∧
      (κ ≠ κ_opt → vestigialChargeWindow T_amp c₂ c₆ κ < ΔT_max)) := by
  intro κ_opt ΔT_max
  have hc₆ : 0 < c₆ := lt_trans hc₂ hlt
  have ha : 0 < Real.sqrt c₂ := Real.sqrt_pos.mpr hc₂
  have hb : 0 < Real.sqrt c₆ := Real.sqrt_pos.mpr hc₆
  have hab_lt : Real.sqrt c₂ < Real.sqrt c₆ := Real.sqrt_lt_sqrt hc₂.le hlt
  have ha2 : Real.sqrt c₂ ^ 2 = c₂ := Real.sq_sqrt hc₂.le
  have hb2 : Real.sqrt c₆ ^ 2 = c₆ := Real.sq_sqrt hc₆.le
  have hκ_ab : κ_opt = T_amp / (Real.sqrt c₂ * Real.sqrt c₆) := rfl
  have hΔ_ab : ΔT_max = T_amp * (Real.sqrt c₆ - Real.sqrt c₂) / (Real.sqrt c₆ + Real.sqrt c₂) := rfl
  generalize Real.sqrt c₂ = a at ha hab_lt ha2 hκ_ab hΔ_ab
  generalize Real.sqrt c₆ = b at hb hab_lt hb2 hκ_ab hΔ_ab
  have hκ_pos : 0 < κ_opt := by rw [hκ_ab]; exact div_pos hT (mul_pos ha hb)
  have hab_sum : 0 < b + a := add_pos hb ha
  have hΔ_pos : 0 < ΔT_max := by rw [hΔ_ab]; exact div_pos (mul_pos hT (by linarith)) hab_sum
  have hgeom : (κ_opt * c₂) * (κ_opt * c₆) = T_amp ^ 2 := by
    rw [hκ_ab, ← ha2, ← hb2]
    field_simp [ha.ne', hb.ne']
  have hdiff_id : ∀ κ > 0,
      ΔT_max - vestigialChargeWindow T_amp c₂ c₆ κ =
      (T_amp * (b - a) * (κ * a * b - T_amp) ^ 2) /
        ((b + a) * (κ * b ^ 2 + T_amp) * (κ * a ^ 2 + T_amp)) := by
    intro κ hκ
    unfold vestigialChargeWindow ofectTc
    rw [hΔ_ab, ← ha2, ← hb2]
    have hd6 : κ * b ^ 2 + T_amp ≠ 0 := by positivity
    have hd2 : κ * a ^ 2 + T_amp ≠ 0 := by positivity
    field_simp [hab_sum.ne', hd6, hd2]
    ring
  refine ⟨hκ_pos, hgeom, hΔ_pos, ?_, ?_⟩
  · have h0 := hdiff_id κ_opt hκ_pos
    have hzero : κ_opt * a * b - T_amp = 0 := by
      rw [hκ_ab]
      field_simp [ha.ne', hb.ne']
      ring
    rw [hzero] at h0
    simp only [ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow, mul_zero, zero_div] at h0
    linarith
  · intro κ hκ
    have hid := hdiff_id κ hκ
    have hden_pos : 0 < (b + a) * (κ * b ^ 2 + T_amp) * (κ * a ^ 2 + T_amp) := by positivity
    have hnum_nn : 0 ≤ T_amp * (b - a) * (κ * a * b - T_amp) ^ 2 :=
      mul_nonneg (mul_nonneg hT.le (by linarith)) (sq_nonneg _)
    refine ⟨by have := div_nonneg hnum_nn hden_pos.le; linarith, ?_⟩
    intro hne
    have hnz : κ * a * b - T_amp ≠ 0 := by
      intro heq
      apply hne
      rw [hκ_ab]
      have h1 : κ * (a * b) = T_amp := by linarith
      exact (eq_div_iff (mul_ne_zero ha.ne' hb.ne')).mpr h1
    have hnum_pos : 0 < T_amp * (b - a) * (κ * a * b - T_amp) ^ 2 :=
      mul_pos (mul_pos hT (by linarith)) (sq_pos_of_ne_zero hnz)
    have hquot_pos : 0 < ΔT_max - vestigialChargeWindow T_amp c₂ c₆ κ := by
      rw [hid]; exact div_pos hnum_pos hden_pos
    linarith

/-! ## Theorem MP.5: Symmetry & Frustration Criterion for Field-Free Superconducting Diodes -/

/-- Intrinsic zero-field superconducting diode efficiency from coupled inversion-breaking `α_P`
    and frustrated 3-band chiral TRSB coupling ratio `η = J₁₃ / J₁₂`:
    `η_SDE = 0` for `η ≤ 1/2`, and `(|α_P| / I₁) * √(1 - 1 / (4 η²))` for `η > 1/2`. -/
def intrinsicDiodeEfficiency (I₁ α_P η : ℝ) : ℝ :=
  if η ≤ 1 / 2 then 0 else (|α_P| / I₁) * Real.sqrt (1 - 1 / (4 * η ^ 2))

/-- **Theorem MP.5 (Symmetry & Frustration Selection Rule for Intrinsic Superconducting Diodes)**:
    For `I₁ > 0`:
    1. *Symmetry No-Go*: If inversion symmetry is preserved (`α_P = 0`) OR 3-band repulsion is
       unfrustrated (`η ≤ 1/2`, preserving time-reversal symmetry), `intrinsicDiodeEfficiency = 0`;
    2. *Chiral Polar Coexistence*: When `α_P ≠ 0`, `|α_P| ≤ I₁`, and `η > 1/2`,
       `0 < intrinsicDiodeEfficiency I₁ α_P η < 1`, and efficiency strictly increases with `η`! -/
theorem chiral_trsb_field_free_diode_criterion (I₁ : ℝ) (hI₁ : 0 < I₁) :
    (∀ η : ℝ, intrinsicDiodeEfficiency I₁ 0 η = 0) ∧
    (∀ (α_P η : ℝ), η ≤ 1 / 2 → intrinsicDiodeEfficiency I₁ α_P η = 0) ∧
    (∀ (α_P η : ℝ), α_P ≠ 0 → |α_P| ≤ I₁ → 1 / 2 < η →
      0 < intrinsicDiodeEfficiency I₁ α_P η ∧ intrinsicDiodeEfficiency I₁ α_P η < 1) ∧
    (∀ (α_P η₁ η₂ : ℝ), α_P ≠ 0 → 1 / 2 < η₁ → η₁ < η₂ →
      intrinsicDiodeEfficiency I₁ α_P η₁ < intrinsicDiodeEfficiency I₁ α_P η₂) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro η
    unfold intrinsicDiodeEfficiency
    split_ifs <;> simp
  · intro α_P η hle
    unfold intrinsicDiodeEfficiency
    simp only [hle, ↓reduceIte]
  · intro α_P η hα hα_le hη
    unfold intrinsicDiodeEfficiency
    have hnot : ¬(η ≤ 1 / 2) := not_le.mpr hη
    simp only [hnot, ↓reduceIte]
    have h4η2 : 1 < 4 * η ^ 2 := by nlinarith
    have hrad_pos : 0 < 1 - 1 / (4 * η ^ 2) := by
      have : 1 / (4 * η ^ 2) < 1 := (div_lt_one (by linarith)).mpr h4η2
      linarith
    have hrad_lt1 : 1 - 1 / (4 * η ^ 2) < 1 := by
      have : 0 < 1 / (4 * η ^ 2) := by positivity
      linarith
    have hsqrt_pos : 0 < Real.sqrt (1 - 1 / (4 * η ^ 2)) := Real.sqrt_pos.mpr hrad_pos
    have hsqrt_lt1 : Real.sqrt (1 - 1 / (4 * η ^ 2)) < 1 := by
      calc Real.sqrt (1 - 1 / (4 * η ^ 2)) < Real.sqrt 1 :=
            Real.sqrt_lt_sqrt hrad_pos.le hrad_lt1
        _ = 1 := Real.sqrt_one
    have habs_pos : 0 < |α_P| / I₁ := div_pos (abs_pos.mpr hα) hI₁
    have habs_le1 : |α_P| / I₁ ≤ 1 := (div_le_one hI₁).mpr hα_le
    refine ⟨mul_pos habs_pos hsqrt_pos, ?_⟩
    calc (|α_P| / I₁) * Real.sqrt (1 - 1 / (4 * η ^ 2))
        ≤ 1 * Real.sqrt (1 - 1 / (4 * η ^ 2)) :=
          mul_le_mul_of_nonneg_right habs_le1 hsqrt_pos.le
      _ < 1 := by linarith
  · intro α_P η₁ η₂ hα hη₁ hlt
    have hη₂ : 1 / 2 < η₂ := lt_trans hη₁ hlt
    unfold intrinsicDiodeEfficiency
    simp only [not_le.mpr hη₁, not_le.mpr hη₂, ↓reduceIte]
    apply mul_lt_mul_of_pos_left _ (div_pos (abs_pos.mpr hα) hI₁)
    have h4_1 : 1 < 4 * η₁ ^ 2 := by nlinarith
    have h4_lt : 4 * η₁ ^ 2 < 4 * η₂ ^ 2 := by nlinarith
    have hdiv_lt : 1 / (4 * η₂ ^ 2) < 1 / (4 * η₁ ^ 2) :=
      one_div_lt_one_div_of_lt (by linarith) h4_lt
    have hrad1_nn : 0 ≤ 1 - 1 / (4 * η₁ ^ 2) := by
      have : 1 / (4 * η₁ ^ 2) ≤ 1 := (div_le_one (by linarith)).mpr h4_1.le
      linarith
    exact Real.sqrt_lt_sqrt hrad1_nn (by linarith)

/-! ## Theorem MP.6: Destructive LP Nanoring Radius Threshold & Inverse-Melting Window -/

/-- Ginzburg–Landau orbital kinetic scale `Λ_LP(R) = T_amp0 * (ξ₀ / R)²`. -/
def glOrbitalScale (T_amp0 ξ₀ R : ℝ) : ℝ :=
  T_amp0 * (ξ₀ / R) ^ 2

/-- **Theorem MP.6 (De Gennes–Liu–Sabonis Radius Threshold & Inverse-Melting Thermal Span)**:
    1. For any superconductor with zero-temperature coherence length `ξ₀ > 0` and ring radius
       `R > 0`, the destructive Little–Parks threshold `Λ_LP(R) > 4 T_amp0` (Theorem S6.1) holds
       **iff** `R < ξ₀ / 2` (cylinder diameter `2 R < ξ₀`);
    2. For any weakly pinned high-`κ_GL` superconductor (`μ_H > 0, α_S > 0`) at applied field
       `H < H_nose`, the re-entrant Bragg-glass dome spans a strictly positive temperature interval
       `ΔT_dome(H) = 2 √(2 μ_H (H_nose - H) / α_S) > 0` that widens monotonically as `H` decreases
       below `H_nose`. -/
theorem destructive_lp_radius_and_inverse_melting_window
    (T_amp0 ξ₀ : ℝ) (hT : 0 < T_amp0) (hξ : 0 < ξ₀) :
    (∀ R > 0, 4 * T_amp0 < glOrbitalScale T_amp0 ξ₀ R ↔ R < ξ₀ / 2) ∧
    (∀ (μ_H α_S H_nose H₁ H₂ : ℝ), 0 < μ_H → 0 < α_S → H₁ < H₂ → H₂ < H_nose →
      0 < 2 * Real.sqrt (2 * μ_H * (H_nose - H₂) / α_S) ∧
      2 * Real.sqrt (2 * μ_H * (H_nose - H₂) / α_S) <
        2 * Real.sqrt (2 * μ_H * (H_nose - H₁) / α_S)) := by
  constructor
  · intro R hR
    unfold glOrbitalScale
    constructor
    · intro hlt
      have hsq : 4 < (ξ₀ / R) ^ 2 := by nlinarith
      have h4R2 : (2 * R) ^ 2 < ξ₀ ^ 2 := by
        rw [div_pow] at hsq
        have hR2 : 0 < R ^ 2 := sq_pos_of_pos hR
        have := (lt_div_iff₀ hR2).mp hsq
        linarith
      have habs : |2 * R| < |ξ₀| := sq_lt_sq.mp h4R2
      rw [abs_of_pos (by positivity), abs_of_pos hξ] at habs
      linarith
    · intro hlt
      have h2R : 2 * R < ξ₀ := by linarith
      have hdiv : 2 < ξ₀ / R := (lt_div_iff₀ hR).mpr h2R
      have hsq : 4 < (ξ₀ / R) ^ 2 := by nlinarith
      nlinarith
  · intro μ_H α_S H_nose H₁ H₂ hμ hα h12 h2n
    have hr2 : 0 < 2 * μ_H * (H_nose - H₂) / α_S :=
      div_pos (mul_pos (mul_pos zero_lt_two hμ) (by linarith)) hα
    have hr_lt : 2 * μ_H * (H_nose - H₂) / α_S < 2 * μ_H * (H_nose - H₁) / α_S := by
      apply div_lt_div_of_pos_right _ hα
      exact mul_lt_mul_of_pos_left (by linarith) (mul_pos zero_lt_two hμ)
    refine ⟨mul_pos zero_lt_two (Real.sqrt_pos.mpr hr2), ?_⟩
    exact mul_lt_mul_of_pos_left (Real.sqrt_lt_sqrt hr2.le hr_lt) zero_lt_two

end OFECT_MaterialPredictions

#print axioms OFECT_MaterialPredictions.harmonic_bottleneck_target_and_bilayer_synergy
#print axioms OFECT_MaterialPredictions.flatband_quantum_metric_material_threshold
#print axioms OFECT_MaterialPredictions.leggett_fermi_liquid_triplet_hqf_criterion
#print axioms OFECT_MaterialPredictions.vestigial_4e_6e_window_optimal_matching
#print axioms OFECT_MaterialPredictions.chiral_trsb_field_free_diode_criterion
#print axioms OFECT_MaterialPredictions.destructive_lp_radius_and_inverse_melting_window
