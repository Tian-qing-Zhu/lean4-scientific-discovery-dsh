import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace SciDiscovery.Theories.OpenQuantumGeneralPhenomenonTheory

namespace LockedSpec

/-! The same capacity and intrinsic loss apply to all three observations. -/

structure LockedMasterParameters where
  V_max : ℝ
  gamma_0 : ℝ
  h_V_max_pos : (0 : ℝ) < V_max
  h_V_max_le_one : V_max ≤ (1 : ℝ)
  h_gamma_0_pos : (0 : ℝ) < gamma_0

def LockedMasterPostulate (p : LockedMasterParameters) (G_res R_meas V_coh dV_dt : ℝ) : Prop :=
  dV_dt = G_res * (p.V_max - V_coh) - (p.gamma_0 + R_meas) * V_coh

noncomputable def stationaryValue (p : LockedMasterParameters) (G_res R_meas : ℝ) : ℝ :=
  p.V_max * G_res / (G_res + p.gamma_0 + R_meas)

def ExactStationaryBalance (p : LockedMasterParameters) : Prop :=
  ∀ G R : ℝ, 0 ≤ G → 0 ≤ R →
    LockedMasterPostulate p G R (stationaryValue p G R) 0 ∧
    ∃! v : ℝ, LockedMasterPostulate p G R v 0

/-- Interrogation at fixed strictly positive replenishment. -/
def RegimePhenomenon_1 (f : ℝ → ℝ) : Prop :=
  0 < f 0 ∧
  Filter.Tendsto f (nhdsWithin 0 (Set.Ioi 0)) (nhds (f 0)) ∧
  Filter.Tendsto f Filter.atTop (nhds 0) ∧
  StrictAntiOn f (Set.Ici 0) ∧ StrictConvexOn ℝ (Set.Ici 0) f

/-- Unmonitored replenishment: onset slope, saturation, half-height and a scale-free test. -/
def RegimePhenomenon_2 (p : LockedMasterParameters) (f : ℝ → ℝ) : Prop :=
  f 0 = 0 ∧
  Filter.Tendsto f (nhdsWithin 0 (Set.Ioi 0)) (nhds 0) ∧
  Filter.Tendsto (fun x => f x / x) (nhdsWithin 0 (Set.Ioi 0)) (nhds (p.V_max / p.gamma_0)) ∧
  Filter.Tendsto f Filter.atTop (nhds p.V_max) ∧
  StrictMonoOn f (Set.Ici 0) ∧ StrictConcaveOn ℝ (Set.Ici 0) f ∧
  f p.gamma_0 = p.V_max / 2 ∧ f (2 * p.gamma_0) / p.V_max = 2 / 3

/-- The drift is tested on the whole real line, not just inside the capacity interval. -/
def RegimePhenomenon_3 (f : ℝ → ℝ) : Prop :=
  0 < f 0 ∧
  Filter.Tendsto f (nhdsWithin 0 (Set.Ioi 0)) (nhds (f 0)) ∧
  Filter.Tendsto f Filter.atTop Filter.atBot ∧ StrictAntiOn f Set.univ

/-! Trace-one two-level sector. The second diagonal population is `1 - pop`. -/

def DensitySector (pop : ℝ) (coh : ℂ) : Prop :=
  0 ≤ pop ∧ pop ≤ 1 ∧ Complex.normSq coh ≤ pop * (1 - pop)

def TwoLevelDensitySectorDecay : Prop :=
  (∀ (pop : ℝ) (coh : ℂ) (Γ₁ Γ_φ κ_sep s t : ℝ),
    DensitySector pop coh → 0 < Γ₁ → 0 ≤ Γ_φ → 0 < κ_sep → 0 ≤ s → 0 ≤ t →
    DensitySector (pop * Real.exp (-Γ₁ * t))
      (coh * Complex.ofReal (Real.exp (-((Γ₁ / 2 + Γ_φ + κ_sep * s) * t))))) ∧
  (∀ Γ₁ Γ_φ κ_sep s : ℝ, 0 < Γ₁ → 0 ≤ Γ_φ → 0 < κ_sep → 0 ≤ s →
    Γ₁ / 2 < Γ_φ + κ_sep * s → 1 / (Γ₁ / 2 + Γ_φ + κ_sep * s) < 1 / Γ₁) ∧
  (∀ τ_b0 α Γ_φ0 κ_sep : ℝ, 0 < τ_b0 → 0 < α → 0 < Γ_φ0 → 0 < κ_sep →
    StrictMonoOn (fun s => τ_b0 * Real.exp (α * s)) (Set.Ici 0) ∧
    Filter.Tendsto (fun s => τ_b0 * Real.exp (α * s)) Filter.atTop Filter.atTop ∧
    StrictAntiOn (fun s => 1 / (Γ_φ0 + κ_sep * s)) (Set.Ici 0) ∧
    Filter.Tendsto (fun s => 1 / (Γ_φ0 + κ_sep * s)) Filter.atTop (nhds 0))

structure MicroscopicReservoirModel where
  g_anc : ℝ
  κ_anc : ℝ
  η_target : ℝ
  γ_rad : ℝ
  κ_P : ℝ
  h_g_anc_pos : 0 < g_anc
  h_κ_anc_pos : 0 < κ_anc
  h_η_target_pos : 0 < η_target
  h_η_target_le_one : η_target ≤ 1
  h_γ_rad_pos : 0 < γ_rad
  h_κ_P_pos : 0 < κ_P

def microToMaster (a : MicroscopicReservoirModel) : LockedMasterParameters :=
  ⟨a.η_target, a.γ_rad, a.h_η_target_pos, a.h_η_target_le_one, a.h_γ_rad_pos⟩

noncomputable def reservoirRate (a : MicroscopicReservoirModel) : ℝ :=
  4 * a.g_anc ^ 2 / a.κ_anc

noncomputable def thermalResponse (p : LockedMasterParameters) (G_res κ_P P_bath : ℝ) : ℝ :=
  stationaryValue p G_res (κ_P * P_bath)

def ThermalBathAndMicroscopicBridge (p : LockedMasterParameters) : Prop :=
  Function.Surjective microToMaster ∧
  (∀ a : MicroscopicReservoirModel, 0 < reservoirRate a ∧
    ∀ P : ℝ, 0 ≤ P → LockedMasterPostulate (microToMaster a) (reservoirRate a) (a.κ_P * P)
      (thermalResponse (microToMaster a) (reservoirRate a) a.κ_P P) 0) ∧
  (∀ G κ_P : ℝ, 0 < G → 0 < κ_P →
    StrictAntiOn (thermalResponse p G κ_P) (Set.Ici 0) ∧
    StrictConvexOn ℝ (Set.Ici 0) (thermalResponse p G κ_P) ∧
    Filter.Tendsto (thermalResponse p G κ_P) Filter.atTop (nhds 0)) ∧
  (∀ G R ε : ℝ, 0 ≤ G → 0 ≤ R → 0 < ε → ε < Real.exp (-1) →
    let Γ_tot := G + p.gamma_0 + R
    let t_ε := Real.log (1 / ε) / Γ_tot
    Real.exp (-Γ_tot * t_ε) = ε ∧ 1 / Γ_tot < t_ε)

def OpenQuantumFirstPrinciples (p : LockedMasterParameters) : Prop :=
  TwoLevelDensitySectorDecay ∧ ThermalBathAndMicroscopicBridge p

/-! Seven independent analytical tests of the extended theory. -/

def TrajectoryJumpAndPhaseIntegralDuality : Prop :=
  (∀ Γ t : ℝ, 0 < Γ → 0 ≤ t →
    HasDerivAt (fun u : ℝ => 1 - Real.exp (-Γ * u)) (Γ * Real.exp (-Γ * t)) t ∧
    (∫ τ in (0 : ℝ)..t, Γ * Real.exp (-Γ * τ)) = 1 - Real.exp (-Γ * t)) ∧
  (∀ ω t : ℝ,
    (∫ φ in (0 : ℝ)..(2 * Real.pi), Real.cos (ω * t + φ)) = 0 ∧
    (∫ φ in (0 : ℝ)..(2 * Real.pi),
      Real.cos (ω * t + φ) ^ 2 + Real.sin (ω * t + φ) ^ 2) = 2 * Real.pi ∧
    0 < 2 * Real.pi)

def DynamicalControlGainVsFidelityObstruction : Prop :=
  ((23 : ℝ) / 2.5 < 13 / 0.27 ∧ (13 : ℝ) < 23) ∧
  (¬ ∃ (score : ℝ × ℝ → ℝ) (g_abs g_gain : ℝ → ℝ),
    Monotone g_abs ∧ Monotone g_gain ∧
    ∀ x : ℝ × ℝ, g_abs (score x) = x.2 ∧ g_gain (score x) = x.2 / x.1) ∧
  (∀ ε_p T2_0 : ℝ, 0 < ε_p → ε_p < 1 → 0 < T2_0 →
    Filter.Tendsto (fun n : ℕ => (1 - ε_p) ^ n) Filter.atTop (nhds 0) ∧
    (∃ N : ℕ, (1 - ε_p) ^ N < 1 / 2) ∧
    Filter.Tendsto (fun n : ℕ => T2_0 * ((n : ℝ) + 1)) Filter.atTop Filter.atTop)

noncomputable def C_esd (x : ℝ) : ℝ := max 0 ((4 / 5) * (1 - 2 * x))
noncomputable def C_asym (x : ℝ) : ℝ := (4 / 5) * (1 - x)

def InitialGeometrySuddenDeathObstruction : Prop :=
  ContinuousOn C_esd (Set.Icc 0 1) ∧ ContinuousOn C_asym (Set.Icc 0 1) ∧
  C_esd 0 = 4 / 5 ∧ C_asym 0 = 4 / 5 ∧
  (∃ p_star ∈ Set.Ioo (0 : ℝ) 1, ∀ x ∈ Set.Icc p_star 1, C_esd x = 0) ∧
  (∀ x ∈ Set.Ico (0 : ℝ) 1, 0 < C_asym x) ∧
  ¬ ∃ Φ : ℝ → ℝ → ℝ, ∀ x ∈ Set.Icc (0 : ℝ) 1,
    Φ (C_esd 0) x = C_esd x ∧ Φ (C_asym 0) x = C_asym x

/-- Bounded rational revival profile. The correlation scale sets the time of the initial zero. -/
noncomputable def D_mem (c_corr t : ℝ) : ℝ :=
  64 * (c_corr * t - 1) ^ 2 / (16 + (c_corr * t - 1) ^ 2) ^ 2

def NonMarkovianBackflowAndCoarseGraining : Prop :=
  (∀ c : ℝ, 0 < c →
    Differentiable ℝ (D_mem c) ∧ (∀ t : ℝ, D_mem c t ∈ Set.Icc (0 : ℝ) 1) ∧
    (∃ t₁ t₂ : ℝ, 0 < t₁ ∧ t₁ < t₂ ∧ D_mem c t₁ < D_mem c 0 ∧
      D_mem c t₁ < D_mem c t₂ ∧ ∃ d : ℝ, 0 < d ∧ HasDerivAt (D_mem c) d t₂) ∧
    (∃ t_star : ℝ, 0 < t_star ∧ 3 * D_mem c 0 < D_mem c t_star)) ∧
  (∀ a : ℝ, 0 < a → |(a + -a) / 2| = 0 ∧ 0 < (|a| + |-a|) / 2)

noncomputable def zenoFlux (Ω γ : ℝ) : ℝ := Ω ^ 2 * γ / (γ ^ 2 + Ω ^ 2)

def DissipativeZenoFluxTurnover : Prop :=
  ∀ Ω : ℝ, 0 < Ω →
    zenoFlux Ω 0 = 0 ∧ StrictMonoOn (zenoFlux Ω) (Set.Icc 0 Ω) ∧
    HasDerivAt (zenoFlux Ω) 0 Ω ∧ zenoFlux Ω Ω = Ω / 2 ∧
    (∀ γ : ℝ, 0 ≤ γ → γ ≠ Ω → zenoFlux Ω γ < zenoFlux Ω Ω) ∧
    StrictAntiOn (zenoFlux Ω) (Set.Ici Ω) ∧ Filter.Tendsto (zenoFlux Ω) Filter.atTop (nhds 0)

noncomputable def landauFreeEnergy (μ h x : ℝ) : ℝ := x ^ 4 / 4 + μ * x ^ 2 / 2 - h * x

noncomputable def hysteresisArea (A₀ τ₀ α τ : ℝ) : ℝ := A₀ * Real.rpow (τ / τ₀) (-α)

def VariationalBistabilityAndDynamicHysteresis : Prop :=
  (∀ μ : ℝ, 0 ≤ μ → IsLocalMin (landauFreeEnergy μ 0) 0 ∧
    ∀ x : ℝ, x ≠ 0 → landauFreeEnergy μ 0 0 < landauFreeEnergy μ 0 x) ∧
  (∀ μ : ℝ, μ < 0 →
    let x₁ := -Real.sqrt (-μ)
    let x₂ := Real.sqrt (-μ)
    IsLocalMax (landauFreeEnergy μ 0) 0 ∧ x₁ < 0 ∧ 0 < x₂ ∧
    IsLocalMin (landauFreeEnergy μ 0) x₁ ∧ IsLocalMin (landauFreeEnergy μ 0) x₂) ∧
  (∀ A₀ τ₀ α : ℝ, 0 < A₀ → 0 < τ₀ → 0 < α →
    (∀ τ ∈ Set.Ioi (0 : ℝ), 0 < hysteresisArea A₀ τ₀ α τ) ∧
    StrictAntiOn (hysteresisArea A₀ τ₀ α) (Set.Ioi 0) ∧
    Filter.Tendsto (hysteresisArea A₀ τ₀ α) Filter.atTop (nhds 0))

noncomputable def heatValveCurrent (g_th T_S T_D : ℝ) : ℝ := g_th * (T_S - T_D)

def ThermodynamicReciprocityAndBoundaryBounds : Prop :=
  (∀ g_th T_S T_D : ℝ, 0 < g_th →
    heatValveCurrent g_th T_D T_S = -heatValveCurrent g_th T_S T_D ∧
    heatValveCurrent g_th T_S T_S = 0 ∧ (T_D < T_S ↔ 0 < heatValveCurrent g_th T_S T_D)) ∧
  (∀ W τ_stroke τ_therm : ℝ, 0 < W → 0 < τ_stroke → 0 < τ_therm →
    W / (τ_stroke + τ_therm) < W / τ_stroke) ∧
  (∀ W_sys Q_in W_aux Q_aux : ℝ, 0 < W_sys → 0 < Q_in → 0 ≤ W_aux → 0 < Q_aux →
    (W_sys - W_aux) / (Q_in + Q_aux) < W_sys / Q_in) ∧
  (∀ W_sys Q_in T_C T_H : ℝ, 0 < W_sys → 0 < Q_in → 0 < T_C → 0 < T_H →
    0 ≤ (Q_in - W_sys) / T_C - Q_in / T_H → W_sys / Q_in ≤ 1 - T_C / T_H)

/-! Two-level operators, conjugation and positive quadratic forms. -/

@[ext] structure Op2 where
  a : ℂ
  b : ℂ
  c : ℂ
  d : ℂ

noncomputable section

namespace Op2

def zero : Op2 := ⟨0, 0, 0, 0⟩
def one : Op2 := ⟨1, 0, 0, 1⟩

def add (A B : Op2) : Op2 := ⟨A.a + B.a, A.b + B.b, A.c + B.c, A.d + B.d⟩
def sub (A B : Op2) : Op2 := ⟨A.a - B.a, A.b - B.b, A.c - B.c, A.d - B.d⟩
def smul (z : ℂ) (A : Op2) : Op2 := ⟨z * A.a, z * A.b, z * A.c, z * A.d⟩

def mul (A B : Op2) : Op2 :=
  ⟨A.a * B.a + A.b * B.c, A.a * B.b + A.b * B.d,
   A.c * B.a + A.d * B.c, A.c * B.b + A.d * B.d⟩

def adj (A : Op2) : Op2 := ⟨star A.a, star A.c, star A.b, star A.d⟩
def tr (A : Op2) : ℂ := A.a + A.d

def quadForm (A : Op2) (u v : ℂ) : ℂ :=
  star u * (A.a * u + A.b * v) + star v * (A.c * u + A.d * v)

def IsHermitian (A : Op2) : Prop := A.adj = A

def IsPosSemidef (A : Op2) : Prop :=
  A.IsHermitian ∧ ∀ u v : ℂ, 0 ≤ (A.quadForm u v).re

def IsDensityState (ρ : Op2) : Prop := ρ.IsPosSemidef ∧ ρ.tr = 1

def hsNormSq (A : Op2) : ℝ :=
  Complex.normSq A.a + Complex.normSq A.b + Complex.normSq A.c + Complex.normSq A.d

end Op2

/-! Operator sums and the zero-temperature relaxation channel. -/

def krausApply (Ks : List Op2) (ρ : Op2) : Op2 :=
  match Ks with
  | [] => Op2.zero
  | K :: tail => ((K.mul ρ).mul K.adj).add (krausApply tail ρ)

def krausCompleteness (Ks : List Op2) : Op2 :=
  match Ks with
  | [] => Op2.zero
  | K :: tail => (K.adj.mul K).add (krausCompleteness tail)

def groundState : Op2 := ⟨1, 0, 0, 0⟩
def excitedState : Op2 := ⟨0, 0, 0, 1⟩

def ampDampKraus (γ : ℝ) : List Op2 :=
  [⟨1, 0, 0, Real.sqrt (1 - γ)⟩, ⟨0, Real.sqrt γ, 0, 0⟩]

def KrausOperatorSumAndAmplitudeDamping : Prop :=
  (∀ Ks : List Op2, krausCompleteness Ks = Op2.one → ∀ ρ : Op2,
    (krausApply Ks ρ).tr = ρ.tr ∧
    (ρ.IsHermitian → (krausApply Ks ρ).IsHermitian) ∧
    (ρ.IsPosSemidef → (krausApply Ks ρ).IsPosSemidef) ∧
    (ρ.IsDensityState → (krausApply Ks ρ).IsDensityState)) ∧
  (∀ γ ∈ Set.Icc (0 : ℝ) 1,
    krausCompleteness (ampDampKraus γ) = Op2.one ∧
    krausApply (ampDampKraus γ) groundState = groundState ∧
    ∀ ρ : Op2, (krausApply (ampDampKraus γ) ρ).d = Complex.ofReal (1 - γ) * ρ.d ∧
      (krausApply (ampDampKraus γ) ρ).b = Complex.ofReal (Real.sqrt (1 - γ)) * ρ.b)

/-! Generator identities and the Hilbert–Schmidt norm of the commutator. -/

def comm (A B : Op2) : Op2 := (A.mul B).sub (B.mul A)
def anticomm (A B : Op2) : Op2 := (A.mul B).add (B.mul A)

def gkslDissipator (L ρ : Op2) : Op2 :=
  ((L.mul ρ).mul L.adj).sub (Op2.smul (1 / 2 : ℂ) (anticomm (L.adj.mul L) ρ))

def gkslGenerator (H : Op2) (jumps : List (ℝ × Op2)) (ρ : Op2) : Op2 :=
  match jumps with
  | [] => Op2.smul (-Complex.I) (comm H ρ)
  | (r, L) :: tail => (Op2.smul r (gkslDissipator L ρ)).add (gkslGenerator H tail ρ)

def GKSLGeneratorAndPurityDecay : Prop :=
  (∀ (H : Op2) (jumps : List (ℝ × Op2)) (ρ : Op2), (gkslGenerator H jumps ρ).tr = 0) ∧
  (∀ (H : Op2) (jumps : List (ℝ × Op2)) (ρ : Op2), H.IsHermitian → ρ.IsHermitian →
    (gkslGenerator H jumps ρ).IsHermitian) ∧
  (∀ H ρ : Op2, H.IsHermitian → ρ.IsHermitian →
    (ρ.mul (Op2.smul (-Complex.I) (comm H ρ))).tr.re = 0) ∧
  (∀ L ρ : Op2, L.IsHermitian → ρ.IsHermitian →
    2 * (ρ.mul (gkslDissipator L ρ)).tr.re = -(comm L ρ).hsNormSq ∧
    (comm L ρ ≠ Op2.zero ↔ 2 * (ρ.mul (gkslDissipator L ρ)).tr.re < 0))

/-! Non-self-adjoint spectrum and the two distinct Zeno limits. -/

def H_eff (Ω γ : ℝ) : Op2 :=
  ⟨0, (Ω / 2 : ℝ), (Ω / 2 : ℝ), -Complex.I * (γ / 2 : ℝ)⟩

def slowZenoRate (Ω γ : ℝ) : ℝ := (γ - Real.sqrt (γ ^ 2 - 4 * Ω ^ 2)) / 2

def NonHermitianExceptionalPointAndZenoSpectrum : Prop :=
  ∀ Ω : ℝ, 0 < Ω →
    (∀ γ : ℝ,
      (((H_eff Ω γ).mul (H_eff Ω γ)).add (Op2.smul (Complex.I * (γ / 2 : ℝ)) (H_eff Ω γ))).sub
        (Op2.smul (Complex.ofReal (Ω ^ 2 / 4)) Op2.one) = Op2.zero) ∧
    (∀ γ : ℝ, 0 < γ → γ < 2 * Ω → ∃ z_plus z_minus : ℂ,
      z_plus ≠ z_minus ∧
      z_plus ^ 2 + Complex.I * (γ / 2 : ℝ) * z_plus - (Ω ^ 2 / 4 : ℝ) = 0 ∧
      z_minus ^ 2 + Complex.I * (γ / 2 : ℝ) * z_minus - (Ω ^ 2 / 4 : ℝ) = 0 ∧
      -z_plus.im = γ / 4 ∧ -z_minus.im = γ / 4 ∧
      (z_plus - z_minus).re = Real.sqrt (Ω ^ 2 - γ ^ 2 / 4) ∧
      0 < (z_plus - z_minus).re) ∧
    (let N_ep := (H_eff Ω (2 * Ω)).add (Op2.smul (Complex.I * (Ω / 2 : ℝ)) Op2.one)
     N_ep ≠ Op2.zero ∧ N_ep.mul N_ep = Op2.zero) ∧
    (∀ γ : ℝ, 2 * Ω ≤ γ →
      slowZenoRate Ω γ = 2 * Ω ^ 2 / (γ + Real.sqrt (γ ^ 2 - 4 * Ω ^ 2))) ∧
    StrictAntiOn (slowZenoRate Ω) (Set.Ici (2 * Ω)) ∧
    Filter.Tendsto (fun γ => γ * slowZenoRate Ω γ) Filter.atTop (nhds (Ω ^ 2)) ∧
    Filter.Tendsto (slowZenoRate Ω) Filter.atTop (nhds 0)

def zenoStroboscopicSurvival (Ω T : ℝ) (N : ℕ) : ℝ :=
  (Real.cos (Ω * T / (2 * ((N : ℝ) + 1))) ^ 2) ^ (N + 1)

def ProjectiveFrequentMeasurementZenoConvergence : Prop :=
  ∀ Ω T : ℝ,
    (∃ N₀ : ℕ, ∀ N ≥ N₀,
      1 - (Ω * T) ^ 2 / (4 * ((N : ℝ) + 1)) ≤ zenoStroboscopicSurvival Ω T N ∧
      zenoStroboscopicSurvival Ω T N ≤ 1) ∧
    Filter.Tendsto (zenoStroboscopicSurvival Ω T) Filter.atTop (nhds 1)

/-! Conditional measurement, unconditioned coherence and feedback. -/

def M_plus (ε : ℝ) : Op2 :=
  ⟨Real.sqrt ((1 + ε) / 2), 0, 0, Real.sqrt ((1 - ε) / 2)⟩

def M_minus (ε : ℝ) : Op2 :=
  ⟨Real.sqrt ((1 - ε) / 2), 0, 0, Real.sqrt ((1 + ε) / 2)⟩

def outcomeProbability (M ρ : Op2) : ℝ := ((M.mul ρ).mul M.adj).tr.re

def binaryOutcomeTVD (M₁ M₂ ρ σ : Op2) : ℝ :=
  (|outcomeProbability M₁ ρ - outcomeProbability M₁ σ| +
   |outcomeProbability M₂ ρ - outcomeProbability M₂ σ|) / 2

def groundRecovery (θ δ : ℝ) : ℝ :=
  (Real.cos θ * Real.cos (-θ + δ) - Real.sin θ * Real.sin (-θ + δ)) ^ 2

def QuantumInstrumentInformationDisturbanceAndJumpReversal : Prop :=
  (∀ M ρ : Op2, ρ.IsDensityState → 0 < outcomeProbability M ρ →
    (Op2.smul (Complex.ofReal (1 / outcomeProbability M ρ)) ((M.mul ρ).mul M.adj)).IsDensityState) ∧
  (∀ ε ∈ Set.Icc (0 : ℝ) 1,
    krausCompleteness [M_plus ε, M_minus ε] = Op2.one ∧
    binaryOutcomeTVD (M_plus ε) (M_minus ε) groundState excitedState = ε ∧
    (∀ ρ : Op2, (krausApply [M_plus ε, M_minus ε] ρ).b =
      Complex.ofReal (Real.sqrt (1 - ε ^ 2)) * ρ.b) ∧
    ε ^ 2 + (Real.sqrt (1 - ε ^ 2)) ^ 2 = 1) ∧
  (∀ θ δ : ℝ, Real.cos θ ^ 2 + Real.sin θ ^ 2 = 1 ∧
    groundRecovery θ δ = Real.cos δ ^ 2 ∧ Real.cos δ ^ 2 = 1 - Real.sin δ ^ 2 ∧
    groundRecovery θ 0 = 1)

/-! Signed phase integrals and the locally damped two-qubit X-state. -/

def P00 (α β p : ℝ) : ℝ := α ^ 2 + p ^ 2 * β ^ 2
def P01 (β p : ℝ) : ℝ := p * (1 - p) * β ^ 2
def P10 (β p : ℝ) : ℝ := p * (1 - p) * β ^ 2
def P11 (β p : ℝ) : ℝ := (1 - p) ^ 2 * β ^ 2
def Zcoh (α β p : ℝ) : ℝ := (1 - p) * α * β

def woottersConcurrence (α β p : ℝ) : ℝ :=
  2 * max 0 (Zcoh α β p - Real.sqrt (P01 β p * P10 β p))

def DynamicalDecouplingAndMicroscopicConcurrenceESD : Prop :=
  (∀ δω α T : ℝ,
    (∫ _t in (0 : ℝ)..T, δω) = δω * T ∧
    (∫ _t in (0 : ℝ)..(T / 2), δω) - (∫ _t in (T / 2)..T, δω) = 0 ∧
    (∫ t in (0 : ℝ)..(T / 4), δω + α * t) -
      (∫ t in (T / 4)..(3 * T / 4), δω + α * t) +
      (∫ t in (3 * T / 4)..T, δω + α * t) = 0) ∧
  (∀ α β : ℝ, 0 < β → β < α → α ^ 2 + β ^ 2 = 1 →
    (∀ p ∈ Set.Icc (0 : ℝ) 1,
      P00 α β p + P01 β p + P10 β p + P11 β p = 1 ∧
      woottersConcurrence α β p = 2 * (1 - p) * β * max 0 (α - p * β)) ∧
    woottersConcurrence α β 0 = 2 * α * β ∧ woottersConcurrence β α 0 = 2 * α * β ∧
    (∀ p ∈ Set.Ico (0 : ℝ) 1, 0 < woottersConcurrence α β p) ∧
    β / α ∈ Set.Ioo (0 : ℝ) 1 ∧
    ∀ p ∈ Set.Icc (β / α) 1, woottersConcurrence β α p = 0)

/-! Trace distance in population–coherence coordinates and a damped memory mode. -/

def blochTraceDist (p₁ : ℝ) (c₁ : ℂ) (p₂ : ℝ) (c₂ : ℂ) : ℝ :=
  Real.sqrt ((p₁ - p₂) ^ 2 + Complex.normSq (c₁ - c₂))

def pseudomodeFrequency (g κ : ℝ) : ℝ := Real.sqrt (16 * g ^ 2 - κ ^ 2)

def pseudomodeCoherence (g κ t : ℝ) : ℝ :=
  let ω_R := pseudomodeFrequency g κ
  Real.exp (-κ * t / 4) * (Real.cos (ω_R * t / 4) + (κ / ω_R) * Real.sin (ω_R * t / 4))

def ExactTraceDistanceDivisibilityAndPseudomodeRevival : Prop :=
  (∀ (p₁ p₂ : ℝ) (c₁ c₂ : ℂ),
    0 ≤ blochTraceDist p₁ c₁ p₂ c₂ ∧
    (blochTraceDist p₁ c₁ p₂ c₂ = 0 ↔ p₁ = p₂ ∧ c₁ = c₂) ∧
    blochTraceDist p₁ c₁ p₂ c₂ = blochTraceDist p₂ c₂ p₁ c₁ ∧
    ∀ (p₃ : ℝ) (c₃ : ℂ), blochTraceDist p₁ c₁ p₃ c₃ ≤
      blochTraceDist p₁ c₁ p₂ c₂ + blochTraceDist p₂ c₂ p₃ c₃) ∧
  (∀ (p₁ p₂ : ℝ) (c₁ c₂ : ℂ) (γ η : ℝ), γ ∈ Set.Icc (0 : ℝ) 1 → η ∈ Set.Icc (0 : ℝ) 1 →
    blochTraceDist ((1 - γ) * p₁) (Complex.ofReal (Real.sqrt ((1 - γ) * (1 - η))) * c₁)
      ((1 - γ) * p₂) (Complex.ofReal (Real.sqrt ((1 - γ) * (1 - η))) * c₂) ≤
      blochTraceDist p₁ c₁ p₂ c₂) ∧
  (∀ g κ : ℝ, 0 < κ → κ < 4 * g →
    let ω_R := pseudomodeFrequency g κ
    pseudomodeCoherence g κ 0 = 1 ∧ HasDerivAt (pseudomodeCoherence g κ) 0 0 ∧
    (∀ t : ℝ, deriv (deriv (pseudomodeCoherence g κ)) t +
      (κ / 2) * deriv (pseudomodeCoherence g κ) t + g ^ 2 * pseudomodeCoherence g κ t = 0) ∧
    ∃ t_node ∈ Set.Ioo (0 : ℝ) (4 * Real.pi / ω_R),
      pseudomodeCoherence g κ t_node = 0 ∧ 0 < |pseudomodeCoherence g κ (4 * Real.pi / ω_R)|)

/-! Thermal fixed point, relative entropy and entropy production. -/

def gibbsExcitedPop (β ω₀ : ℝ) : ℝ := 1 / (1 + Real.exp (β * ω₀))

def binaryKLDivergence (p q : ℝ) : ℝ :=
  p * Real.log (p / q) + (1 - p) * Real.log ((1 - p) / (1 - q))

def spohnEntropyProduction (γ_down β ω₀ p : ℝ) : ℝ :=
  let γ_up := γ_down * Real.exp (-β * ω₀)
  let p_th := gibbsExcitedPop β ω₀
  (γ_up + γ_down) * (p - p_th) * Real.log ((p * (1 - p_th)) / ((1 - p) * p_th))

def QuantumDetailedBalanceAndSpohnEntropyProduction : Prop :=
  ∀ γ_down β ω₀ : ℝ, 0 < γ_down → 0 < β → 0 < ω₀ →
    let γ_up := γ_down * Real.exp (-β * ω₀)
    let p_th := gibbsExcitedPop β ω₀
    (p_th ∈ Set.Ioo (0 : ℝ) (1 / 2) ∧ γ_up * (1 - p_th) - γ_down * p_th = 0 ∧
      Real.log ((1 - p_th) / p_th) = β * ω₀) ∧
    (∀ p ∈ Set.Ioo (0 : ℝ) 1, ∀ q ∈ Set.Ioo (0 : ℝ) 1,
      0 ≤ binaryKLDivergence p q ∧ (binaryKLDivergence p q = 0 ↔ p = q)) ∧
    (∀ p ∈ Set.Ioo (0 : ℝ) 1,
      let dp_dt := γ_up * (1 - p) - γ_down * p
      0 ≤ spohnEntropyProduction γ_down β ω₀ p ∧
      (0 < spohnEntropyProduction γ_down β ω₀ p ↔ p ≠ p_th) ∧
      HasDerivAt (fun x => binaryKLDivergence x p_th)
        (Real.log ((p * (1 - p_th)) / ((1 - p) * p_th))) p ∧
      spohnEntropyProduction γ_down β ω₀ p = -(dp_dt * deriv (fun x => binaryKLDivergence x p_th) p) ∧
      dp_dt * Real.log ((1 - p) / p) = spohnEntropyProduction γ_down β ω₀ p + β * (ω₀ * dp_dt))

end

def DeepOpenQuantumOperatorMathematics : Prop :=
  KrausOperatorSumAndAmplitudeDamping ∧ GKSLGeneratorAndPurityDecay ∧
  NonHermitianExceptionalPointAndZenoSpectrum ∧ ProjectiveFrequentMeasurementZenoConvergence ∧
  QuantumInstrumentInformationDisturbanceAndJumpReversal ∧
  DynamicalDecouplingAndMicroscopicConcurrenceESD ∧
  ExactTraceDistanceDivisibilityAndPseudomodeRevival ∧ QuantumDetailedBalanceAndSpohnEntropyProduction

def UniversalOpenSystemTheory (p : LockedMasterParameters) : Prop :=
  OpenQuantumFirstPrinciples p ∧ TrajectoryJumpAndPhaseIntegralDuality ∧
  DynamicalControlGainVsFidelityObstruction ∧ InitialGeometrySuddenDeathObstruction ∧
  NonMarkovianBackflowAndCoarseGraining ∧ DissipativeZenoFluxTurnover ∧
  VariationalBistabilityAndDynamicHysteresis ∧ ThermodynamicReciprocityAndBoundaryBounds ∧
  DeepOpenQuantumOperatorMathematics

abbrev GeneralScientificOpenSystemTheory (p : LockedMasterParameters) : Prop :=
  UniversalOpenSystemTheory p

/-- No regime can be switched off. Replenishment is shared by the interrogation and drift
slices, and the fixed rates are chosen before the observable arguments are quantified. -/
def ExpectedUnifiedExplanationType (M : Type) (SliceObs : M → ℕ → ℝ → ℝ)
    (Regime_1 Regime_2 Regime_3 : M → Prop) : Prop :=
  ∃ paramProj : M → LockedMasterParameters, Function.Surjective paramProj ∧
    ∀ m : M, UniversalOpenSystemTheory (paramProj m) ∧ ExactStationaryBalance (paramProj m) ∧
      Regime_1 m ∧ Regime_2 m ∧ Regime_3 m ∧
      ∃ G R : ℝ, 0 < G ∧ 0 ≤ R ∧
        (∀ x : ℝ, 0 ≤ x → LockedMasterPostulate (paramProj m) G x (SliceObs m 0 x) 0) ∧
        RegimePhenomenon_1 (SliceObs m 0) ∧
        (∀ x : ℝ, 0 ≤ x → LockedMasterPostulate (paramProj m) x 0 (SliceObs m 1 x) 0) ∧
        RegimePhenomenon_2 (paramProj m) (SliceObs m 1) ∧
        (∀ x : ℝ, LockedMasterPostulate (paramProj m) G R x (SliceObs m 2 x)) ∧
        RegimePhenomenon_3 (SliceObs m 2)

end LockedSpec

namespace CandidateSubmission

abbrev CandidateMechanism := LockedSpec.LockedMasterParameters

def canonicalWitness : CandidateMechanism :=
  ⟨1, 1, zero_lt_one, le_rfl, zero_lt_one⟩

/-- For the fixed-rate slices take replenishment at the intrinsic rate and
interrogation in the drift experiment at twice that rate. -/
noncomputable def MasterObservable (m : CandidateMechanism) : ℕ → ℝ → ℝ
  | 0 => LockedSpec.stationaryValue m m.gamma_0
  | 1 => fun G => LockedSpec.stationaryValue m G 0
  | _ => fun v => m.gamma_0 * (m.V_max - v) - (m.gamma_0 + 2 * m.gamma_0) * v

def Regime_1 (_m : CandidateMechanism) : Prop := True
def Regime_2 (_m : CandidateMechanism) : Prop := True
def Regime_3 (_m : CandidateMechanism) : Prop := True

theorem mechanism_nonvacuous : Nonempty CandidateMechanism := ⟨canonicalWitness⟩

theorem regime_1_nonvacuous : Nonempty { m : CandidateMechanism // Regime_1 m } :=
  ⟨⟨canonicalWitness, trivial⟩⟩

theorem regime_2_nonvacuous : Nonempty { m : CandidateMechanism // Regime_2 m } :=
  ⟨⟨canonicalWitness, trivial⟩⟩

theorem regime_3_nonvacuous : Nonempty { m : CandidateMechanism // Regime_3 m } :=
  ⟨⟨canonicalWitness, trivial⟩⟩

open LockedSpec Filter Set Topology

/-! The three response curves come from the same affine drift. -/

lemma exact_balance (p : LockedMasterParameters) : ExactStationaryBalance p := by
  intro G R hG hR
  have hd : 0 < G + p.gamma_0 + R :=
    add_pos_of_pos_of_nonneg (add_pos_of_nonneg_of_pos hG p.h_gamma_0_pos) hR
  have hiff (v : ℝ) : LockedMasterPostulate p G R v 0 ↔ v = stationaryValue p G R := by
    unfold LockedMasterPostulate stationaryValue
    rw [eq_div_iff hd.ne']
    constructor <;> intro h <;> linarith
  have hs := (hiff _).mpr rfl
  exact ⟨hs, stationaryValue p G R, hs, fun v hv => (hiff v).mp hv⟩

/-- Strict Jensen gap for a positive reciprocal. -/
lemma reciprocal_jensen {N u v a b : ℝ} (hN : 0 < N) (hu : 0 < u) (hv : 0 < v)
    (hne : u ≠ v) (ha : 0 < a) (hb : 0 < b) (hab : a + b = 1) :
    N / (a * u + b * v) < a * (N / u) + b * (N / v) := by
  have hw : 0 < a * u + b * v := by positivity
  have hgap : 0 < a * b * (u - v) ^ 2 :=
    mul_pos (mul_pos ha hb) (sq_pos_of_ne_zero (sub_ne_zero.mpr hne))
  have hsum : u * v * (a + b) ^ 2 = u * v := by rw [hab]; ring
  field_simp
  linarith only [hgap, hsum]

/-- Positive affine losses have a decreasing, strictly convex reciprocal response. -/
lemma affine_loss_response {N d k : ℝ} (hN : 0 < N) (hd : 0 < d) (hk : 0 < k) :
    StrictAntiOn (fun x : ℝ => N / (d + k * x)) (Ici 0) ∧
    StrictConvexOn ℝ (Ici 0) (fun x : ℝ => N / (d + k * x)) ∧
    Tendsto (fun x : ℝ => N / (d + k * x)) atTop (𝓝 0) := by
  have hp (x : ℝ) (hx : x ∈ Ici (0 : ℝ)) : 0 < d + k * x :=
    add_pos_of_pos_of_nonneg hd (mul_nonneg hk.le hx)
  refine ⟨?_, ⟨convex_Ici _, ?_⟩, ?_⟩
  · intro x hx y _ hxy
    exact div_lt_div_of_pos_left hN (hp x hx) (add_lt_add_right (mul_lt_mul_of_pos_left hxy hk) _)
  · intro x hx y hy hxy a b ha hb hab
    simp only [smul_eq_mul]
    have hne : d + k * x ≠ d + k * y := by
      intro h
      exact hxy (mul_left_cancel₀ hk.ne' (add_left_cancel h))
    have hsplit : d + k * (a * x + b * y) = a * (d + k * x) + b * (d + k * y) := by
      linarith only [congrArg (fun z => z * d) hab]
    rw [hsplit]
    exact reciprocal_jensen hN (hp x hx) (hp y hy) hne ha hb hab
  · have hlin : Tendsto (fun x : ℝ => d + k * x) atTop atTop :=
      tendsto_const_nhds.add_atTop (tendsto_id.const_mul_atTop hk)
    exact hlin.const_div_atTop N

lemma interrogation_slice (p : LockedMasterParameters) {G : ℝ} (hG : 0 < G) :
    RegimePhenomenon_1 (stationaryValue p G) := by
  have hd := add_pos hG p.h_gamma_0_pos
  have hN := mul_pos p.h_V_max_pos hG
  obtain ⟨ha, hc, ht⟩ := affine_loss_response hN hd zero_lt_one
  simp only [one_mul] at ha hc ht
  have hcont : ContinuousAt (stationaryValue p G) 0 :=
    continuousAt_const.div (continuousAt_const.add continuousAt_id) (by simpa using hd.ne')
  exact ⟨div_pos hN (by simpa using hd), hcont.continuousWithinAt, ht, ha, hc⟩

lemma replenishment_slice (p : LockedMasterParameters) :
    RegimePhenomenon_2 p (fun x => stationaryValue p x 0) := by
  have hd := p.h_gamma_0_pos
  have hV := p.h_V_max_pos
  obtain ⟨ha, hc, ht⟩ := affine_loss_response (mul_pos hV hd) hd zero_lt_one
  simp only [one_mul] at ha hc ht
  have heq : EqOn (fun x => -(p.V_max * p.gamma_0 / (p.gamma_0 + x)) + p.V_max)
      (fun x => stationaryValue p x 0) (Ici 0) := by
    intro x hx
    have hx' : 0 ≤ x := hx
    simp only [stationaryValue, add_zero, add_comm x]
    field_simp
    ring
  have h0 : stationaryValue p 0 0 = 0 := by simp [stationaryValue]
  refine ⟨h0, ?_, ?_, ?_, (ha.neg.add_const p.V_max).congr heq,
    (hc.neg.add_const p.V_max).congr heq, ?_, ?_⟩
  · have hcont : ContinuousAt (fun x => stationaryValue p x 0) 0 := by
      unfold stationaryValue
      apply ContinuousAt.div (by fun_prop) (by fun_prop)
      simpa using hd.ne'
    have h := hcont.tendsto.mono_left (nhdsWithin_le_nhds (s := Ioi 0))
    rw [h0] at h
    exact h
  · have hcont : ContinuousAt (fun x : ℝ => p.V_max / (x + p.gamma_0)) 0 := by
      apply ContinuousAt.div (by fun_prop) (by fun_prop)
      simpa using hd.ne'
    have h := hcont.tendsto.mono_left (nhdsWithin_le_nhds (s := Ioi 0))
    rw [zero_add] at h
    apply h.congr'
    filter_upwards [self_mem_nhdsWithin] with x hx
    have hx' := (mem_Ioi.mp hx).ne'
    unfold stationaryValue
    rw [add_zero]
    field_simp
  · have h := ht.neg.add_const p.V_max
    rw [neg_zero, zero_add] at h
    exact h.congr' (eventually_ge_atTop (0 : ℝ) |>.mono fun x hx => heq hx)
  · unfold stationaryValue
    field_simp
    ring
  · unfold stationaryValue
    field_simp
    ring

lemma drift_slice (p : LockedMasterParameters) {G R : ℝ} (hG : 0 < G) (hR : 0 ≤ R) :
    RegimePhenomenon_3 (fun x => G * (p.V_max - x) - (p.gamma_0 + R) * x) := by
  have hd := add_pos_of_pos_of_nonneg (add_pos hG p.h_gamma_0_pos) hR
  refine ⟨by simpa using mul_pos hG p.h_V_max_pos, ?_, ?_, ?_⟩
  · exact (show Continuous (fun x : ℝ => G * (p.V_max - x) - (p.gamma_0 + R) * x) by
        fun_prop).continuousWithinAt
  · refine tendsto_atBot.2 fun b => ?_
    filter_upwards [eventually_ge_atTop ((G * p.V_max - b) / (G + p.gamma_0 + R))] with x hx
    linarith only [(div_le_iff₀ hd).mp hx]
  · intro x _ y _ hxy
    linarith only [mul_lt_mul_of_pos_left hxy hd]

/-! Positivity and time scales in the trace-one two-level sector. -/

lemma sector_contraction {p u v : ℝ} {z : ℂ} (hz : DensitySector p z)
    (hu : u ∈ Icc (0 : ℝ) 1) (hv : v * v ≤ u) :
    DensitySector (p * u) (z * Complex.ofReal v) := by
  obtain ⟨hp, hp1, hz⟩ := hz
  have hpu := mul_nonneg hp hu.1
  have hle : p * u ≤ p := mul_le_of_le_one_right hp hu.2
  refine ⟨hpu, hle.trans hp1, ?_⟩
  rw [Complex.normSq_mul, Complex.normSq_ofReal]
  calc
    _ ≤ p * (1 - p) * u := mul_le_mul hz hv (mul_self_nonneg v) (mul_nonneg hp (sub_nonneg.mpr hp1))
    _ = p * u * (1 - p) := by ring
    _ ≤ _ := mul_le_mul_of_nonneg_left (sub_le_sub_left hle 1) hpu

lemma density_decay : TwoLevelDensitySectorDecay := by
  refine ⟨?_, ?_, ?_⟩
  · intro pop coh Γ φ k s t hsec hΓ hφ hk hs ht
    apply sector_contraction hsec
    · exact ⟨(Real.exp_pos _).le, Real.exp_le_one_iff.mpr (mul_nonpos_of_nonpos_of_nonneg
        (neg_nonpos.mpr hΓ.le) ht)⟩
    · rw [← Real.exp_add, Real.exp_le_exp]
      linarith only [mul_nonneg (add_nonneg hφ (mul_nonneg hk.le hs)) ht]
  · intro Γ φ k s hΓ _ _ _ h
    exact one_div_lt_one_div_of_lt hΓ (by linarith)
  · intro τ α φ k hτ hα hφ hk
    obtain ⟨ha, _, ht⟩ := affine_loss_response zero_lt_one hφ hk
    refine ⟨?_, ?_, ha, ht⟩
    · intro x _ y _ hxy
      exact mul_lt_mul_of_pos_left (Real.exp_strictMono (mul_lt_mul_of_pos_left hxy hα)) hτ
    · exact (Real.tendsto_exp_atTop.comp (tendsto_id.const_mul_atTop hα)).const_mul_atTop hτ

lemma microscopic_bridge (p : LockedMasterParameters) : ThermalBathAndMicroscopicBridge p := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro q
    exact ⟨⟨1, 1, q.V_max, q.gamma_0, 1, zero_lt_one, zero_lt_one,
      q.h_V_max_pos, q.h_V_max_le_one, q.h_gamma_0_pos, zero_lt_one⟩, rfl⟩
  · intro a
    have hG : 0 < reservoirRate a :=
      div_pos (mul_pos (by norm_num) (pow_pos a.h_g_anc_pos 2)) a.h_κ_anc_pos
    exact ⟨hG, fun P hP => (exact_balance _ _ _ hG.le (mul_nonneg a.h_κ_P_pos.le hP)).1⟩
  · intro G k hG hk
    exact affine_loss_response (mul_pos p.h_V_max_pos hG) (add_pos hG p.h_gamma_0_pos) hk
  · intro G R ε hG hR hε hsmall
    have hd : 0 < G + p.gamma_0 + R :=
      add_pos_of_pos_of_nonneg (add_pos_of_nonneg_of_pos hG p.h_gamma_0_pos) hR
    dsimp only
    rw [one_div ε, Real.log_inv]
    constructor
    · rw [show -(G + p.gamma_0 + R) * (-Real.log ε / (G + p.gamma_0 + R)) = Real.log ε by
        field_simp, Real.exp_log hε]
    · exact div_lt_div_of_pos_right (by linarith [(Real.log_lt_iff_lt_exp hε).mpr hsmall]) hd

/-! Integrated jump probability and uniform phase averaging. -/

lemma jump_derivative (Γ t : ℝ) :
    HasDerivAt (fun u : ℝ => 1 - Real.exp (-Γ * u)) (Γ * Real.exp (-Γ * t)) t := by
  simpa only [mul_one, mul_neg, neg_neg, mul_comm Γ] using
    (((hasDerivAt_id' t).const_mul (-Γ)).exp.const_sub 1)

lemma trajectory_duality : TrajectoryJumpAndPhaseIntegralDuality := by
  constructor
  · intro Γ t _ _
    refine ⟨jump_derivative Γ t, ?_⟩
    have h : Continuous (fun x : ℝ => Γ * Real.exp (-Γ * x)) := by fun_prop
    rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun x _ => jump_derivative Γ x)
      (h.intervalIntegrable 0 t)]
    simp
  · intro ω t
    refine ⟨?_, ?_, by positivity⟩
    · have hder (x : ℝ) : HasDerivAt (fun y => Real.sin (ω * t + y))
          (Real.cos (ω * t + x)) x := by
        simpa only [mul_one] using ((hasDerivAt_id' x).const_add (ω * t)).sin
      have h : Continuous (fun x : ℝ => Real.cos (ω * t + x)) := by fun_prop
      rw [intervalIntegral.integral_eq_sub_of_hasDerivAt (fun x _ => hder x)
        (h.intervalIntegrable 0 (2 * Real.pi)), Real.sin_add_two_pi, add_zero, sub_self]
    · simp only [Real.cos_sq_add_sin_sq, intervalIntegral.integral_const,
        sub_zero, smul_eq_mul, mul_one]

/-- Opposite rankings cannot both be monotone readouts of a single score. -/
lemma control_obstruction : DynamicalControlGainVsFidelityObstruction := by
  have hr : (23 : ℝ) / 2.5 < 13 / 0.27 ∧ (13 : ℝ) < 23 := by norm_num
  refine ⟨hr, ?_, ?_⟩
  · rintro ⟨score, f, g, hf, hg, h⟩
    rcases le_total (score (2.5, 23)) (score (0.27, 13)) with hle | hle
    · have h' := hf hle
      rw [(h _).1, (h _).1] at h'
      exact hr.2.not_ge h'
    · have h' := hg hle
      rw [(h _).2, (h _).2] at h'
      exact hr.1.not_ge h'
  · intro ε T hε hε1 hT
    have hlim := tendsto_pow_atTop_nhds_zero_of_lt_one (sub_nonneg.mpr hε1.le)
      (show 1 - ε < 1 by linarith)
    exact ⟨hlim, (hlim.eventually (gt_mem_nhds (by norm_num : (0 : ℝ) < 1 / 2))).exists,
      (tendsto_natCast_atTop_atTop.atTop_add tendsto_const_nhds).const_mul_atTop hT⟩

lemma geometry_obstruction : InitialGeometrySuddenDeathObstruction := by
  have h0 : C_esd 0 = 4 / 5 := by norm_num [C_esd]
  have h0' : C_asym 0 = 4 / 5 := by norm_num [C_asym]
  have hz (x : ℝ) (hx : 1 / 2 ≤ x) : C_esd x = 0 := by
    exact max_eq_left (by linarith : 4 / 5 * (1 - 2 * x) ≤ 0)
  have hp (x : ℝ) (hx : x < 1) : 0 < C_asym x := mul_pos (by norm_num) (sub_pos.mpr hx)
  refine ⟨by unfold C_esd; fun_prop, by unfold C_asym; fun_prop, h0, h0',
    ⟨1 / 2, by norm_num, fun x hx => hz x hx.1⟩, fun x hx => hp x hx.2, ?_⟩
  rintro ⟨Φ, h⟩
  obtain ⟨he, ha⟩ := h (1 / 2) (by norm_num)
  rw [h0, hz _ le_rfl] at he
  rw [h0', he] at ha
  exact (hp (1 / 2) (by norm_num)).ne ha

/-! A rational revival profile: the zero, rising flank and peak are explicit. -/

lemma revival_bounds (c t : ℝ) : D_mem c t ∈ Icc (0 : ℝ) 1 := by
  unfold D_mem
  refine ⟨by positivity, ?_⟩
  rw [div_le_iff₀ (by positivity)]
  linarith only [sq_nonneg ((c * t - 1) ^ 2 - 16)]

lemma revival_rising {c : ℝ} (hc : 0 < c) :
    ∃ d : ℝ, 0 < d ∧ HasDerivAt (D_mem c) d (2 / c) := by
  have h2 : c * (2 / c) = 2 := by field_simp
  have h := (((hasDerivAt_id' (2 / c)).const_mul c).sub_const 1).fun_pow 2
  have hd := (h.const_mul 64).fun_div ((h.const_add 16).fun_pow 2) (by positivity)
  refine ⟨_, ?_, hd⟩
  norm_num [h2]
  linarith

lemma backflow : NonMarkovianBackflowAndCoarseGraining := by
  constructor
  · intro c hc
    have hc1 : c * c⁻¹ = 1 := mul_inv_cancel₀ hc.ne'
    have hc2 : c * (2 / c) = 2 := by field_simp
    have hc5 : c * (5 / c) = 5 := by field_simp
    refine ⟨?_, revival_bounds c, ?_, ?_⟩
    · unfold D_mem
      fun_prop (disch := intro x; positivity)
    · exact ⟨1 / c, 2 / c, by positivity, div_lt_div_of_pos_right (by norm_num) hc,
        by norm_num [D_mem, hc1], by norm_num [D_mem, hc1, hc2], revival_rising hc⟩
    · exact ⟨5 / c, by positivity, by norm_num [D_mem, hc5]⟩
  · intro a ha
    exact ⟨by simp, by rw [abs_neg, abs_of_pos ha]; positivity⟩

/-! The sign of the flux difference changes at a geometric-mean threshold. -/

lemma zeno_comparison {Ω : ℝ} (hΩ : 0 < Ω) (x y : ℝ) :
    zenoFlux Ω x < zenoFlux Ω y ↔ 0 < (y - x) * (Ω ^ 2 - x * y) := by
  unfold zenoFlux
  rw [div_lt_div_iff₀ (by positivity) (by positivity), ← sub_pos,
    show Ω ^ 2 * y * (x ^ 2 + Ω ^ 2) - Ω ^ 2 * x * (y ^ 2 + Ω ^ 2) =
      Ω ^ 2 * ((y - x) * (Ω ^ 2 - x * y)) by ring]
  exact mul_pos_iff_of_pos_left (by positivity)

lemma zeno_decay {Ω : ℝ} (hΩ : 0 < Ω) : Tendsto (zenoFlux Ω) atTop (𝓝 0) := by
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds
    (tendsto_id.const_div_atTop (Ω ^ 2)) ?_ ?_
  · filter_upwards [eventually_gt_atTop (0 : ℝ)] with γ hγ
    unfold zenoFlux
    positivity
  · filter_upwards [eventually_gt_atTop (0 : ℝ)] with γ hγ
    change Ω ^ 2 * γ / (γ ^ 2 + Ω ^ 2) ≤ Ω ^ 2 / γ
    rw [div_le_div_iff₀ (by positivity) hγ]
    linarith only [show 0 < Ω ^ 4 by positivity]

lemma zeno_turnover : DissipativeZenoFluxTurnover := by
  intro Ω hΩ
  have hm : StrictMonoOn (zenoFlux Ω) (Icc 0 Ω) := by
    intro x hx y hy hxy
    apply (zeno_comparison hΩ x y).2
    refine mul_pos (sub_pos.mpr hxy) (sub_pos.mpr ?_)
    rw [sq]
    exact (mul_le_mul_of_nonneg_left hy.2 hx.1).trans_lt
      (mul_lt_mul_of_pos_right (hxy.trans_le hy.2) hΩ)
  have ha : StrictAntiOn (zenoFlux Ω) (Ici Ω) := by
    intro x hx y _ hxy
    apply (zeno_comparison hΩ y x).2
    apply mul_pos_of_neg_of_neg (sub_neg.mpr hxy)
    apply sub_neg.mpr
    rw [sq]
    exact (mul_lt_mul_of_pos_right (lt_of_le_of_lt hx hxy) hΩ).trans_le
      (mul_le_mul_of_nonneg_left hx (hΩ.le.trans (le_trans hx hxy.le)))
  refine ⟨by simp [zenoFlux], hm, ?_, ?_, ?_, ha, zeno_decay hΩ⟩
  · have hd := ((hasDerivAt_id' Ω).const_mul (Ω ^ 2)).fun_div
      (((hasDerivAt_id' Ω).fun_pow 2).add_const (Ω ^ 2)) (by positivity)
    convert hd using 1
    · rfl
    · norm_num
      ring
  · unfold zenoFlux
    field_simp
    ring
  · intro γ hγ hne
    rcases lt_or_gt_of_ne hne with h | h
    · exact hm ⟨hγ, h.le⟩ ⟨hΩ.le, le_rfl⟩ h
    · exact ha (mem_Ici.mpr le_rfl) (mem_Ici.mpr h.le) h

/-! Completing the square gives both broken-symmetry branches, without
    assuming the stationary points are stable. -/

lemma landau_min_of_sq {μ x : ℝ} (hx : x ^ 2 = -μ) :
    IsLocalMin (landauFreeEnergy μ 0) x := by
  refine Eventually.of_forall fun y => ?_
  have h0 : (x ^ 2 + μ) ^ 2 = 0 := by simp [hx]
  unfold landauFreeEnergy
  linarith only [h0, sq_nonneg (y ^ 2 + μ)]

lemma landau_central_max {μ : ℝ} (hμ : μ < 0) : IsLocalMax (landauFreeEnergy μ 0) 0 := by
  have hs : Tendsto (fun x : ℝ => x ^ 2) (𝓝 0) (𝓝 0) := by
    simpa using (continuousAt_id (x := (0 : ℝ))).tendsto.pow 2
  have hsmall : ∀ᶠ x : ℝ in 𝓝 0, x ^ 2 < -μ := hs.eventually (gt_mem_nhds (neg_pos.mpr hμ))
  filter_upwards [hsmall] with x hx
  unfold landauFreeEnergy
  linarith only [mul_nonpos_of_nonneg_of_nonpos (sq_nonneg x)
    (show x ^ 2 + 2 * μ ≤ 0 by linarith)]

lemma variational_transition : VariationalBistabilityAndDynamicHysteresis := by
  refine ⟨?_, ?_, ?_⟩
  · intro μ hμ
    constructor
    · refine Eventually.of_forall fun x => ?_
      unfold landauFreeEnergy
      linarith only [sq_nonneg (x ^ 2), mul_nonneg hμ (sq_nonneg x)]
    · intro x hx
      unfold landauFreeEnergy
      linarith only [pow_pos (sq_pos_of_ne_zero hx) 2, mul_nonneg hμ (sq_nonneg x)]
  · intro μ hμ
    have hs := Real.sqrt_pos.2 (neg_pos.mpr hμ)
    have hsq := Real.sq_sqrt (neg_nonneg.mpr hμ.le)
    exact ⟨landau_central_max hμ, neg_neg_of_pos hs, hs,
      landau_min_of_sq (by rw [neg_sq, hsq]), landau_min_of_sq hsq⟩
  · intro A τ α hA hτ hα
    refine ⟨fun t ht => mul_pos hA (Real.rpow_pos_of_pos (div_pos ht hτ) _), ?_, ?_⟩
    · intro x hx y _ hxy
      exact mul_lt_mul_of_pos_left (Real.rpow_lt_rpow_of_neg (div_pos hx hτ)
        (div_lt_div_of_pos_right hxy hτ) (neg_neg_of_pos hα)) hA
    · have h := ((tendsto_rpow_neg_atTop hα).comp (tendsto_id.atTop_div_const hτ)).const_mul A
      rw [mul_zero] at h
      exact h

/-! Reciprocal heat transport, auxiliary costs and the entropy bound. -/

lemma thermodynamic_bounds : ThermodynamicReciprocityAndBoundaryBounds := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro g s d hg
    unfold heatValveCurrent
    refine ⟨by ring, by simp, ?_⟩
    rw [mul_pos_iff_of_pos_left hg, sub_pos]
  · intro W τ t hW hτ ht
    exact div_lt_div_of_pos_left hW hτ (lt_add_of_pos_right τ ht)
  · intro W Q A B hW hQ hA hB
    rw [div_lt_div_iff₀ (add_pos hQ hB) hQ]
    linarith only [mul_nonneg hA hQ.le, mul_pos hW hB]
  · intro W Q C H _ hQ hC hH hS
    have h := (div_le_div_iff₀ hH hC).mp (sub_nonneg.mp hS)
    field_simp
    linarith only [h]

/-! Adjoint calculus and finite operator sums. The trace identity is established
    before imposing completeness, so it also applies to a single outcome. -/

lemma adj_mul (A B : Op2) : (A.mul B).adj = B.adj.mul A.adj := by
  apply Op2.ext <;> simp only [Op2.adj, Op2.mul, star_add, star_mul]

lemma adj_adj (A : Op2) : A.adj.adj = A := by
  apply Op2.ext <;> simp [Op2.adj]

lemma adj_add (A B : Op2) : (A.add B).adj = A.adj.add B.adj := by
  apply Op2.ext <;> simp [Op2.adj, Op2.add]

lemma adj_sub (A B : Op2) : (A.sub B).adj = A.adj.sub B.adj := by
  apply Op2.ext <;> simp [Op2.adj, Op2.sub]

lemma adj_smul (z : ℂ) (A : Op2) : (Op2.smul z A).adj = Op2.smul (star z) A.adj := by
  apply Op2.ext <;> simp only [Op2.adj, Op2.smul, star_mul, mul_comm]

lemma op_mul_assoc (A B C : Op2) : (A.mul B).mul C = A.mul (B.mul C) := by
  apply Op2.ext <;> simp only [Op2.mul] <;> ring

lemma tr_add (A B : Op2) : (A.add B).tr = A.tr + B.tr := by
  simp only [Op2.add, Op2.tr]
  ring

lemma tr_smul (z : ℂ) (A : Op2) : (Op2.smul z A).tr = z * A.tr := by
  simp only [Op2.smul, Op2.tr, mul_add]

lemma sandwich_hermitian (K ρ : Op2) (hρ : ρ.IsHermitian) :
    ((K.mul ρ).mul K.adj).IsHermitian := by
  unfold Op2.IsHermitian at *
  rw [adj_mul, adj_mul, adj_adj, hρ, op_mul_assoc]

lemma sandwich_positive (K ρ : Op2) (hρ : ρ.IsPosSemidef) :
    ((K.mul ρ).mul K.adj).IsPosSemidef := by
  refine ⟨sandwich_hermitian K ρ hρ.1, ?_⟩
  intro u v
  have hq : ((K.mul ρ).mul K.adj).quadForm u v =
      ρ.quadForm (K.adj.a * u + K.adj.b * v) (K.adj.c * u + K.adj.d * v) := by
    simp only [Op2.quadForm, Op2.mul, Op2.adj, star_add, star_mul, star_star]
    ring
  rw [hq]
  exact hρ.2 _ _

lemma kraus_trace (Ks : List Op2) (ρ : Op2) :
    (krausApply Ks ρ).tr = ((krausCompleteness Ks).mul ρ).tr := by
  induction Ks with
  | nil => simp [krausApply, krausCompleteness, Op2.mul, Op2.zero, Op2.tr]
  | cons K tail ih =>
    rw [krausApply, krausCompleteness, tr_add, ih]
    simp only [Op2.mul, Op2.tr, Op2.add]
    ring

lemma kraus_hermitian (Ks : List Op2) (ρ : Op2) (hρ : ρ.IsHermitian) :
    (krausApply Ks ρ).IsHermitian := by
  induction Ks with
  | nil => simp [krausApply, Op2.IsHermitian, Op2.zero, Op2.adj]
  | cons K tail ih =>
    have h := sandwich_hermitian K ρ hρ
    unfold Op2.IsHermitian at *
    rw [krausApply, adj_add, h, ih]

lemma kraus_positive (Ks : List Op2) (ρ : Op2) (hρ : ρ.IsPosSemidef) :
    (krausApply Ks ρ).IsPosSemidef := by
  refine ⟨kraus_hermitian Ks ρ hρ.1, ?_⟩
  intro u v
  induction Ks with
  | nil => simp [krausApply, Op2.zero, Op2.quadForm]
  | cons K tail ih =>
    have hadd (A B : Op2) : (A.add B).quadForm u v = A.quadForm u v + B.quadForm u v := by
      simp only [Op2.quadForm, Op2.add]
      ring
    rw [krausApply, hadd, Complex.add_re]
    exact add_nonneg ((sandwich_positive K ρ hρ).2 u v) ih

lemma sqrt_cast_mul_self {x : ℝ} (hx : 0 ≤ x) :
    (Real.sqrt x : ℂ) * Real.sqrt x = (x : ℂ) := by
  rw [← Complex.ofReal_mul, Real.mul_self_sqrt hx]

lemma kraus_channel : KrausOperatorSumAndAmplitudeDamping := by
  constructor
  · intro Ks hc ρ
    have ht : (krausApply Ks ρ).tr = ρ.tr := by
      rw [kraus_trace, hc]
      simp [Op2.mul, Op2.one, Op2.tr]
    exact ⟨ht, kraus_hermitian Ks ρ, kraus_positive Ks ρ,
      fun hρ => ⟨kraus_positive Ks ρ hρ.1, ht.trans hρ.2⟩⟩
  · intro γ hγ
    have h₁ := sqrt_cast_mul_self (sub_nonneg.mpr hγ.2)
    have h₂ := sqrt_cast_mul_self hγ.1
    refine ⟨?_, ?_, ?_⟩
    · apply Op2.ext <;>
        simp [ampDampKraus, krausCompleteness, Op2.mul, Op2.adj, Op2.add, Op2.one, Op2.zero,
          h₁, h₂]
    · apply Op2.ext <;>
        simp [ampDampKraus, krausApply, groundState, Op2.mul, Op2.adj, Op2.add, Op2.zero]
    · intro ρ
      simp only [ampDampKraus, krausApply, Op2.mul, Op2.adj, Op2.add, Op2.zero, Complex.star_def,
        Complex.conj_ofReal, map_zero, zero_mul, one_mul, mul_zero, add_zero, zero_add]
      rw [← h₁]
      constructor <;> ring

/-! Trace, adjoint and purity identities for the GKSL generator. -/

lemma dissipator_trace (L ρ : Op2) : (gkslDissipator L ρ).tr = 0 := by
  simp only [gkslDissipator, anticomm, Op2.tr, Op2.smul, Op2.sub, Op2.mul, Op2.add]
  ring

lemma dissipator_hermitian (L ρ : Op2) (hρ : ρ.IsHermitian) :
    (gkslDissipator L ρ).IsHermitian := by
  have hs := sandwich_hermitian L ρ hρ
  unfold Op2.IsHermitian at *
  rw [gkslDissipator, adj_sub, hs, adj_smul, anticomm, adj_add]
  simp only [adj_mul, adj_adj, hρ]
  apply Op2.ext <;> simp [Op2.sub, Op2.smul, Op2.add, add_comm]

lemma adj_comm (L ρ : Op2) (hL : L.IsHermitian) (hρ : ρ.IsHermitian) :
    (comm L ρ).adj = comm ρ L := by
  unfold Op2.IsHermitian at *
  simp only [LockedSpec.comm, adj_sub, adj_mul, hL, hρ]

lemma hs_trace_identity (A : Op2) : (A.adj.mul A).tr = (A.hsNormSq : ℂ) := by
  simp only [Op2.hsNormSq, Op2.tr, Op2.mul, Op2.adj, Complex.star_def,
    Complex.ofReal_add, ← Complex.mul_conj]
  ring

lemma hs_positive_iff (A : Op2) : 0 < A.hsNormSq ↔ A ≠ Op2.zero := by
  have ha := Complex.normSq_nonneg A.a
  have hb := Complex.normSq_nonneg A.b
  have hc := Complex.normSq_nonneg A.c
  have hd := Complex.normSq_nonneg A.d
  unfold Op2.hsNormSq
  rw [lt_iff_le_and_ne, and_iff_right (add_nonneg (add_nonneg (add_nonneg ha hb) hc) hd),
    ne_comm, Ne, add_eq_zero_iff_of_nonneg (add_nonneg (add_nonneg ha hb) hc) hd,
    add_eq_zero_iff_of_nonneg (add_nonneg ha hb) hc, add_eq_zero_iff_of_nonneg ha hb]
  simp only [Complex.normSq_eq_zero, ne_eq, Op2.ext_iff, Op2.zero, and_assoc]

/-- The cyclic trace cancellation takes place over ℂ, before taking real parts. -/
lemma purity_balance (L ρ : Op2) (hL : L.IsHermitian) (hρ : ρ.IsHermitian) :
    2 * (ρ.mul (gkslDissipator L ρ)).tr.re = -(comm L ρ).hsNormSq := by
  have hc : 2 * (ρ.mul (gkslDissipator L ρ)).tr = -((comm L ρ).hsNormSq : ℂ) := by
    rw [← hs_trace_identity, adj_comm L ρ hL hρ]
    unfold Op2.IsHermitian at hL
    rw [gkslDissipator, hL]
    simp only [anticomm, LockedSpec.comm, Op2.tr, Op2.smul, Op2.sub, Op2.mul, Op2.add]
    ring
  simpa [Complex.mul_re] using congrArg Complex.re hc

lemma gksl_purity : GKSLGeneratorAndPurityDecay := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro H jumps ρ
    induction jumps with
    | nil =>
      rw [gkslGenerator, tr_smul]
      simp only [LockedSpec.comm, Op2.tr, Op2.sub, Op2.mul]
      ring
    | cons j tail ih =>
      obtain ⟨r, L⟩ := j
      rw [gkslGenerator, tr_add, tr_smul, dissipator_trace, ih, mul_zero, add_zero]
  · intro H jumps ρ hH hρ
    unfold Op2.IsHermitian
    induction jumps with
    | nil =>
      rw [gkslGenerator, adj_smul, adj_comm H ρ hH hρ]
      apply Op2.ext <;> simp [Op2.smul, LockedSpec.comm, Op2.sub] <;> ring
    | cons j tail ih =>
      obtain ⟨r, L⟩ := j
      have h := dissipator_hermitian L ρ hρ
      unfold Op2.IsHermitian at h
      rw [gkslGenerator, adj_add, adj_smul, Complex.star_def, Complex.conj_ofReal, h, ih]
  · intro H ρ _ _
    have h : (ρ.mul (Op2.smul (-Complex.I) (comm H ρ))).tr = 0 := by
      simp only [Op2.mul, Op2.smul, LockedSpec.comm, Op2.sub, Op2.tr]
      ring
    rw [h, Complex.zero_re]
  · intro L ρ hL hρ
    have h := purity_balance L ρ hL hρ
    refine ⟨h, ?_⟩
    rw [h, neg_lt_zero, hs_positive_iff]

/-! The two simple poles, the exceptional point and the overdamped pole.
    The quadratic equation also controls the scaled strong-loss limit. -/

lemma damped_radical_sq {Ω γ : ℝ} (hΩ : 0 < Ω) (hγ : 2 * Ω ≤ γ) :
    Real.sqrt (γ ^ 2 - 4 * Ω ^ 2) ^ 2 = γ ^ 2 - 4 * Ω ^ 2 := by
  apply Real.sq_sqrt
  linarith only [pow_le_pow_left₀ (by positivity : 0 ≤ 2 * Ω) hγ 2]

lemma slow_rationalized {Ω : ℝ} (hΩ : 0 < Ω) (γ : ℝ) (hγ : 2 * Ω ≤ γ) :
    slowZenoRate Ω γ = 2 * Ω ^ 2 / (γ + Real.sqrt (γ ^ 2 - 4 * Ω ^ 2)) := by
  have hg : 0 < γ := by linarith
  rw [eq_div_iff (by positivity)]
  unfold slowZenoRate
  linarith only [damped_radical_sq hΩ hγ]

lemma slow_limit {Ω : ℝ} (hΩ : 0 < Ω) : Tendsto (slowZenoRate Ω) atTop (𝓝 0) := by
  have hd : Tendsto (fun γ : ℝ => γ + Real.sqrt (γ ^ 2 - 4 * Ω ^ 2)) atTop atTop :=
    tendsto_atTop_mono (fun γ => le_add_of_nonneg_right (Real.sqrt_nonneg _)) tendsto_id
  refine (hd.const_div_atTop (2 * Ω ^ 2)).congr' ?_
  filter_upwards [eventually_ge_atTop (2 * Ω)] with γ hγ
  exact (slow_rationalized hΩ γ hγ).symm

lemma spectral_zeno : NonHermitianExceptionalPointAndZenoSpectrum := by
  intro Ω hΩ
  refine ⟨?_, ?_, ?_, slow_rationalized hΩ, ?_, ?_, slow_limit hΩ⟩
  · intro γ
    apply Op2.ext <;> apply Complex.ext <;>
      simp only [H_eff, Op2.mul, Op2.sub, Op2.add, Op2.smul, Op2.one, Op2.zero, Complex.mul_re,
        Complex.mul_im, Complex.add_re, Complex.add_im, Complex.sub_re, Complex.sub_im,
        Complex.neg_re, Complex.neg_im, Complex.ofReal_re, Complex.ofReal_im,
        Complex.zero_re, Complex.zero_im, Complex.one_re, Complex.one_im, Complex.I_re,
        Complex.I_im] <;> ring
  · intro γ hγ hlt
    let s := Real.sqrt (Ω ^ 2 - γ ^ 2 / 4)
    have hdisc : 0 < Ω ^ 2 - γ ^ 2 / 4 := by
      linarith only [sq_lt_sq' (by linarith : -(2 * Ω) < γ) hlt]
    have hs : 0 < s := Real.sqrt_pos.mpr hdisc
    have hsq : s ^ 2 = Ω ^ 2 - γ ^ 2 / 4 := Real.sq_sqrt hdisc.le
    have hroot (x : ℝ) (hx : x ^ 2 = s ^ 2) :
        (⟨x / 2, -(γ / 4)⟩ : ℂ) ^ 2 + Complex.I * (γ / 2 : ℝ) * ⟨x / 2, -(γ / 4)⟩ -
          (Ω ^ 2 / 4 : ℝ) = 0 := by
      apply Complex.ext <;> simp [sq] <;> linarith only [hx, hsq]
    refine ⟨⟨s / 2, -(γ / 4)⟩, ⟨-s / 2, -(γ / 4)⟩, ?_, hroot s rfl,
      hroot (-s) (neg_sq s), neg_neg _, neg_neg _, ?_, ?_⟩
    · intro he
      have : s / 2 = -s / 2 := congrArg Complex.re he
      linarith
    · change s / 2 - -s / 2 = s
      ring
    · change 0 < s / 2 - -s / 2
      linarith
  · constructor
    · intro he
      have h := congrArg (fun A : Op2 => A.b.re) he
      simp [H_eff, Op2.add, Op2.smul, Op2.one, Op2.zero] at h
      linarith
    · apply Op2.ext <;> apply Complex.ext <;>
        simp only [H_eff, Op2.mul, Op2.add, Op2.smul, Op2.one, Op2.zero, Complex.mul_re,
          Complex.mul_im, Complex.add_re, Complex.add_im, Complex.neg_re, Complex.neg_im,
          Complex.ofReal_re, Complex.ofReal_im, Complex.zero_re, Complex.zero_im,
          Complex.one_re, Complex.one_im, Complex.I_re, Complex.I_im] <;> ring
  · intro x hx y hy hxy
    have hx' : 0 < x := lt_of_lt_of_le (by positivity : 0 < 2 * Ω) hx
    rw [slow_rationalized hΩ x hx, slow_rationalized hΩ y hy]
    exact div_lt_div_of_pos_left (by positivity) (by positivity)
      (add_lt_add_of_lt_of_le hxy (Real.sqrt_le_sqrt (sub_le_sub
        (pow_le_pow_left₀ hx'.le hxy.le 2) le_rfl)))
  · have h := ((slow_limit hΩ).pow 2).const_add (Ω ^ 2)
    rw [zero_pow (by decide : 2 ≠ 0), add_zero] at h
    refine h.congr' ?_
    filter_upwards [eventually_ge_atTop (2 * Ω)] with γ hγ
    unfold slowZenoRate
    linarith only [damped_radical_sq hΩ hγ]

/-- Bernoulli's inequality suffices for every measurement count, including zero. -/
lemma projective_zeno : ProjectiveFrequentMeasurementZenoConvergence := by
  intro Ω T
  have hb (N : ℕ) : 1 - (Ω * T) ^ 2 / (4 * ((N : ℝ) + 1)) ≤
      zenoStroboscopicSurvival Ω T N ∧ zenoStroboscopicSurvival Ω T N ≤ 1 := by
    let θ := Ω * T / (2 * ((N : ℝ) + 1))
    have hc := Real.cos_sq_add_sin_sq θ
    have hbern := one_add_mul_le_pow (a := -(Real.sin θ ^ 2))
      (by linarith only [hc, sq_nonneg (Real.cos θ)]) (N + 1)
    rw [show 1 + -(Real.sin θ ^ 2) = Real.cos θ ^ 2 by linarith, Nat.cast_add,
      Nat.cast_one] at hbern
    have he : (Ω * T) ^ 2 / (4 * ((N : ℝ) + 1)) = ((N : ℝ) + 1) * θ ^ 2 := by
      unfold θ
      field_simp
      ring
    change _ ≤ (Real.cos θ ^ 2) ^ (N + 1) ∧ (Real.cos θ ^ 2) ^ (N + 1) ≤ 1
    refine ⟨le_trans ?_ hbern, pow_le_one₀ (sq_nonneg _) (by linarith [sq_nonneg (Real.sin θ)])⟩
    rw [he]
    linarith only [mul_le_mul_of_nonneg_left (sq_le_sq.mpr (Real.abs_sin_le_abs (x := θ)))
      (by positivity : 0 ≤ (N : ℝ) + 1)]
  have hd : Tendsto (fun N : ℕ => 4 * ((N : ℝ) + 1)) atTop atTop :=
    (tendsto_natCast_atTop_atTop.atTop_add tendsto_const_nhds).const_mul_atTop (by norm_num)
  have hl := (hd.const_div_atTop ((Ω * T) ^ 2)).const_sub 1
  rw [sub_zero] at hl
  exact ⟨⟨0, fun N _ => hb N⟩, tendsto_of_tendsto_of_tendsto_of_le_of_le hl
    tendsto_const_nhds (fun N => (hb N).1) (fun N => (hb N).2)⟩

/-! Normalizing a positive outcome and testing a complementary pair of
    diagonal measurements. No normalization is performed at probability zero. -/

lemma normalize_outcome (A : Op2) (hA : A.IsPosSemidef) (ht : 0 < A.tr.re) :
    (Op2.smul (Complex.ofReal (1 / A.tr.re)) A).IsDensityState := by
  have ha := hA.1
  unfold Op2.IsHermitian at ha
  have hstar : star A.tr = A.tr := by
    rw [show star A.tr = A.adj.tr by simp only [Op2.tr, Op2.adj, star_add], ha]
  have him : A.tr.im = 0 := Complex.conj_eq_iff_im.mp hstar
  have hreal : (A.tr.re : ℂ) = A.tr := by simpa [him] using Complex.re_add_im A.tr
  refine ⟨⟨?_, ?_⟩, ?_⟩
  · unfold Op2.IsHermitian
    rw [adj_smul, Complex.star_def, Complex.conj_ofReal, ha]
  · intro u v
    have hs (z : ℂ) : (Op2.smul z A).quadForm u v = z * A.quadForm u v := by
      simp only [Op2.smul, Op2.quadForm]
      ring
    rw [hs, Complex.mul_re, Complex.ofReal_re, Complex.ofReal_im, zero_mul, sub_zero]
    exact mul_nonneg (by positivity) (hA.2 u v)
  · rw [tr_smul]
    exact (congrArg (fun z : ℂ => (Complex.ofReal (1 / A.tr.re)) * z) hreal.symm).trans
      (by rw [← Complex.ofReal_mul, div_mul_cancel₀ _ ht.ne', Complex.ofReal_one])

lemma measurement_duality (ε : ℝ) (hε : ε ∈ Icc (0 : ℝ) 1) :
    krausCompleteness [M_plus ε, M_minus ε] = Op2.one ∧
    binaryOutcomeTVD (M_plus ε) (M_minus ε) groundState excitedState = ε ∧
    (∀ ρ : Op2, (krausApply [M_plus ε, M_minus ε] ρ).b =
      Complex.ofReal (Real.sqrt (1 - ε ^ 2)) * ρ.b) ∧
    ε ^ 2 + Real.sqrt (1 - ε ^ 2) ^ 2 = 1 := by
  obtain ⟨he, he'⟩ := hε
  let x := Real.sqrt ((1 + ε) / 2)
  let y := Real.sqrt ((1 - ε) / 2)
  have hx : x * x = (1 + ε) / 2 := Real.mul_self_sqrt (by positivity)
  have hy : y * y = (1 - ε) / 2 := Real.mul_self_sqrt (by linarith)
  have hp : 0 ≤ 1 - ε ^ 2 := by nlinarith
  have hxy : Real.sqrt (1 - ε ^ 2) = 2 * x * y := by
    apply (Real.sqrt_eq_iff_eq_sq hp (by unfold x y; positivity)).mpr
    rw [mul_pow, mul_pow, sq x, sq y, hx, hy]
    ring
  refine ⟨?_, ?_, ?_, by rw [Real.sq_sqrt hp]; ring⟩
  · have h : (x : ℂ) * x + (y : ℂ) * y = 1 := by
      rw [← Complex.ofReal_mul, ← Complex.ofReal_mul, ← Complex.ofReal_add, hx, hy,
        show (1 + ε) / 2 + (1 - ε) / 2 = 1 by ring, Complex.ofReal_one]
    have h' := (add_comm ((y : ℂ) * y) ((x : ℂ) * x)).trans h
    change krausCompleteness [⟨x, 0, 0, y⟩, ⟨y, 0, 0, x⟩] = Op2.one
    apply Op2.ext <;> simp [krausCompleteness, Op2.mul, Op2.add, Op2.adj, Op2.zero, Op2.one, h, h']
  · change binaryOutcomeTVD ⟨x, 0, 0, y⟩ ⟨y, 0, 0, x⟩ groundState excitedState = ε
    simp [binaryOutcomeTVD, outcomeProbability, groundState, excitedState,
      Op2.tr, Op2.mul, Op2.adj, Complex.mul_re]
    change (|x * x - y * y| + |y * y - x * x|) / 2 = ε
    rw [abs_sub_comm (y * y), hx, hy, show (1 + ε) / 2 - (1 - ε) / 2 = ε by ring,
      abs_of_nonneg he]
    ring
  · intro ρ
    rw [hxy]
    simp [krausApply, M_plus, M_minus, Op2.mul, Op2.add, Op2.adj, Op2.zero, x, y]
    ring

lemma quantum_instrument : QuantumInstrumentInformationDisturbanceAndJumpReversal := by
  refine ⟨fun M ρ hρ hp => normalize_outcome _ (sandwich_positive M ρ hρ.1) hp,
    measurement_duality, ?_⟩
  intro θ δ
  have h (d : ℝ) : groundRecovery θ d = Real.cos d ^ 2 := by
    rw [groundRecovery, ← Real.cos_add, show θ + (-θ + d) = d by ring]
  exact ⟨Real.cos_sq_add_sin_sq θ, h δ, by linarith [Real.cos_sq_add_sin_sq δ],
    by rw [h, Real.cos_zero, one_pow]⟩

/-! Signed filter moments and the exact threshold of the damped X-state. -/

lemma affine_phase_integral (δ α a b : ℝ) :
    (∫ t in a..b, δ + α * t) = (b - a) * δ + α * ((b ^ 2 - a ^ 2) / 2) := by
  have h : Continuous (fun t : ℝ => α * t) := by fun_prop
  rw [intervalIntegral.integral_add (continuous_const.intervalIntegrable a b)
    (h.intervalIntegrable a b), intervalIntegral.integral_const, smul_eq_mul,
    intervalIntegral.integral_const_mul, integral_id]

lemma concurrence_factored (α β : ℝ) (hβ : 0 < β) (p : ℝ) (hp : p ∈ Icc (0 : ℝ) 1) :
    woottersConcurrence α β p = 2 * (1 - p) * β * max 0 (α - p * β) := by
  have hd := sub_nonneg.mpr hp.2
  have hc := mul_nonneg hd hβ.le
  have hpop : 0 ≤ p * (1 - p) * β ^ 2 := mul_nonneg (mul_nonneg hp.1 hd) (sq_nonneg _)
  rw [woottersConcurrence, P01, P10, Real.sqrt_mul_self hpop, Zcoh,
    show (1 - p) * α * β - p * (1 - p) * β ^ 2 = (1 - p) * β * (α - p * β) by ring,
    show 2 * (1 - p) * β = 2 * ((1 - p) * β) by ring, mul_assoc 2,
    mul_max_of_nonneg _ _ hc, mul_zero]

lemma decoupling_concurrence : DynamicalDecouplingAndMicroscopicConcurrenceESD := by
  constructor
  · intro δ α T
    simp only [intervalIntegral.integral_const, smul_eq_mul, affine_phase_integral]
    constructor
    · ring
    · constructor <;> ring
  · intro α β hβ hβα hnorm
    have hα := hβ.trans hβα
    have hr : β / α ∈ Ioo (0 : ℝ) 1 := ⟨div_pos hβ hα, (div_lt_one hα).mpr hβα⟩
    have hz : (0 : ℝ) ∈ Icc (0 : ℝ) 1 := ⟨le_rfl, zero_le_one⟩
    refine ⟨?_, ?_, ?_, ?_, hr, ?_⟩
    · intro p hp
      refine ⟨?_, concurrence_factored α β hβ p hp⟩
      unfold P00 P01 P10 P11
      linarith only [hnorm]
    · rw [concurrence_factored α β hβ 0 hz, zero_mul, sub_zero, sub_zero, max_eq_right hα.le]
      ring
    · rw [concurrence_factored β α hα 0 hz, zero_mul, sub_zero, sub_zero, max_eq_right hβ.le]
      ring
    · intro p hp
      have hd := sub_pos.mpr hp.2
      have hdiff := sub_pos.mpr ((mul_lt_of_lt_one_left hβ hp.2).trans hβα)
      rw [concurrence_factored α β hβ p ⟨hp.1, hp.2.le⟩, max_eq_right hdiff.le]
      positivity
    · intro p hp
      rw [concurrence_factored β α hα p ⟨hr.1.le.trans hp.1, hp.2⟩,
        max_eq_left (sub_nonpos.mpr ((div_le_iff₀ hα).mp hp.1)), mul_zero]

/-! Trace distance is the Euclidean product metric, not the supremum
    metric on the ordinary product. The two damping factors act separately. -/

lemma bloch_distance_eq (p₁ : ℝ) (c₁ : ℂ) (p₂ : ℝ) (c₂ : ℂ) :
    blochTraceDist p₁ c₁ p₂ c₂ = dist (WithLp.toLp 2 (p₁, c₁)) (WithLp.toLp 2 (p₂, c₂)) := by
  rw [WithLp.prod_dist_eq_of_L2]
  change _ = Real.sqrt (dist p₁ p₂ ^ 2 + dist c₁ c₂ ^ 2)
  rw [Real.dist_eq, sq_abs, dist_eq_norm, Complex.sq_norm, blochTraceDist]

lemma bloch_contraction (p₁ p₂ : ℝ) (c₁ c₂ : ℂ) (γ η : ℝ)
    (hγ : γ ∈ Icc (0 : ℝ) 1) (hη : η ∈ Icc (0 : ℝ) 1) :
    blochTraceDist ((1 - γ) * p₁) (Complex.ofReal (Real.sqrt ((1 - γ) * (1 - η))) * c₁)
      ((1 - γ) * p₂) (Complex.ofReal (Real.sqrt ((1 - γ) * (1 - η))) * c₂) ≤
        blochTraceDist p₁ c₁ p₂ c₂ := by
  have hg := sub_nonneg.mpr hγ.2
  have he := sub_nonneg.mpr hη.2
  have hg' : 1 - γ ≤ 1 := sub_le_self _ hγ.1
  have he' : 1 - η ≤ 1 := sub_le_self _ hη.1
  apply Real.sqrt_le_sqrt
  rw [← mul_sub, ← mul_sub, mul_pow, Complex.normSq_mul, Complex.normSq_ofReal,
    Real.mul_self_sqrt (mul_nonneg hg he)]
  exact add_le_add (mul_le_of_le_one_left (sq_nonneg _) (pow_le_one₀ hg hg'))
    (mul_le_of_le_one_left (Complex.normSq_nonneg _) ((mul_le_of_le_one_right hg he').trans hg'))

/-- The cancellation of the cosine term gives a particularly simple first derivative. -/
lemma pseudomode_derivative {g κ ω : ℝ} (hω : 0 < ω) (hsq : ω ^ 2 = 16 * g ^ 2 - κ ^ 2)
    (t : ℝ) : HasDerivAt (fun x => Real.exp (-κ * x / 4) *
      (Real.cos (ω * x / 4) + (κ / ω) * Real.sin (ω * x / 4)))
      (-(4 * g ^ 2 / ω) * Real.exp (-κ * t / 4) * Real.sin (ω * t / 4)) t := by
  have he := (((hasDerivAt_id' t).const_mul (-κ)).div_const 4).exp
  have ha := ((hasDerivAt_id' t).const_mul ω).div_const 4
  apply (he.fun_mul (ha.cos.fun_add (ha.sin.const_mul (κ / ω)))).congr_deriv
  rw [show g ^ 2 = (ω ^ 2 + κ ^ 2) / 16 by linarith only [hsq]]
  field_simp
  ring

lemma trace_distance_revival : ExactTraceDistanceDivisibilityAndPseudomodeRevival := by
  refine ⟨?_, bloch_contraction, ?_⟩
  · intro p₁ p₂ c₁ c₂
    simp only [bloch_distance_eq]
    refine ⟨dist_nonneg, ?_, dist_comm _ _, fun p₃ c₃ => dist_triangle _ _ _⟩
    rw [dist_eq_zero, (WithLp.toLp_injective 2).eq_iff, Prod.mk.injEq]
  · intro g κ hκ hlt
    let ω := pseudomodeFrequency g κ
    have hrad : 0 < 16 * g ^ 2 - κ ^ 2 := by
      linarith only [sq_lt_sq' (by linarith : -(4 * g) < κ) hlt]
    have hω : 0 < ω := Real.sqrt_pos.mpr hrad
    have hsq : ω ^ 2 = 16 * g ^ 2 - κ ^ 2 := Real.sq_sqrt hrad.le
    have hd (t : ℝ) : HasDerivAt (pseudomodeCoherence g κ)
        (-(4 * g ^ 2 / ω) * Real.exp (-κ * t / 4) * Real.sin (ω * t / 4)) t :=
      pseudomode_derivative hω hsq t
    have h0 : pseudomodeCoherence g κ 0 = 1 := by simp [pseudomodeCoherence]
    refine ⟨h0, (hd 0).congr_deriv (by simp), ?_, ?_⟩
    · intro t
      have he := (((hasDerivAt_id' t).const_mul (-κ)).div_const 4).exp
      have hs := (((hasDerivAt_id' t).const_mul ω).div_const 4).sin
      have hdd := (he.const_mul (-(4 * g ^ 2 / ω))).fun_mul hs
      have hfun : deriv (pseudomodeCoherence g κ) =
          fun t => -(4 * g ^ 2 / ω) * Real.exp (-κ * t / 4) * Real.sin (ω * t / 4) :=
        funext fun t => (hd t).deriv
      rw [hfun, hdd.deriv]
      change _ + _ + g ^ 2 * (Real.exp (-κ * t / 4) *
        (Real.cos (ω * t / 4) + κ / ω * Real.sin (ω * t / 4))) = 0
      field_simp
      ring
    · let T := 4 * Real.pi / ω
      have hT : 0 < T := by unfold T; positivity
      have hphase : ω * T / 4 = Real.pi := by unfold T; field_simp
      have hr : pseudomodeCoherence g κ T < 0 := by
        change Real.exp (-κ * T / 4) * (Real.cos (ω * T / 4) + κ / ω * Real.sin (ω * T / 4)) < 0
        rw [hphase, Real.cos_pi, Real.sin_pi, mul_zero, add_zero, mul_neg_one]
        exact neg_neg_of_pos (Real.exp_pos _)
      have hcont : Continuous (pseudomodeCoherence g κ) :=
        continuous_iff_continuousAt.mpr fun t => (hd t).continuousAt
      obtain ⟨z, hz, hzero⟩ := intermediate_value_Ioo' hT.le hcont.continuousOn
        (show (0 : ℝ) ∈ Ioo (pseudomodeCoherence g κ T) (pseudomodeCoherence g κ 0) from
          ⟨hr, by rw [h0]; norm_num⟩)
      exact ⟨z, hz, hzero, abs_pos.mpr hr.ne⟩

/-! The thermal fixed point, strict Gibbs inequality and entropy balance. -/

lemma strict_entropy_term {x y : ℝ} (hx : 0 < x) (hy : 0 < y) (hne : x ≠ y) :
    x - y < x * Real.log (x / y) := by
  have hh : y / x ≠ 1 := by rw [Ne, div_eq_one_iff_eq hx.ne']; exact hne.symm
  have h := mul_lt_mul_of_pos_left (Real.log_lt_sub_one_of_pos (div_pos hy hx) hh) hx
  rw [Real.log_div hy.ne' hx.ne', mul_sub x (y / x), mul_div_cancel₀ _ hx.ne'] at h
  rw [Real.log_div hx.ne' hy.ne']
  linarith only [h]

lemma binary_gibbs (p : ℝ) (hp : p ∈ Ioo (0 : ℝ) 1) (q : ℝ) (hq : q ∈ Ioo (0 : ℝ) 1) :
    0 ≤ binaryKLDivergence p q ∧ (binaryKLDivergence p q = 0 ↔ p = q) := by
  have hp' := sub_pos.mpr hp.2
  have hq' := sub_pos.mpr hq.2
  by_cases h : p = q
  · subst q
    simp [binaryKLDivergence, div_self hp.1.ne', div_self hp'.ne']
  · have hpos : 0 < binaryKLDivergence p q := by
      unfold binaryKLDivergence
      linarith only [strict_entropy_term hp.1 hq.1 h,
        strict_entropy_term hp' hq' (by intro he; apply h; linarith only [he])]
    exact ⟨hpos.le, iff_of_false hpos.ne' h⟩

lemma log_odds (p q : ℝ) (hp : p ∈ Ioo (0 : ℝ) 1) (hq : q ∈ Ioo (0 : ℝ) 1) :
    Real.log ((p * (1 - q)) / ((1 - p) * q)) =
      Real.log (p / q) - Real.log ((1 - p) / (1 - q)) := by
  have hp' := sub_pos.mpr hp.2
  have hq' := sub_pos.mpr hq.2
  rw [Real.log_div (mul_pos hp.1 hq').ne' (mul_pos hp' hq.1).ne',
    Real.log_mul hp.1.ne' hq'.ne', Real.log_mul hp'.ne' hq.1.ne',
    Real.log_div hp.1.ne' hq.1.ne', Real.log_div hp'.ne' hq'.ne']
  ring

lemma binary_kl_derivative (p q : ℝ) (hp : p ∈ Ioo (0 : ℝ) 1) (hq : q ∈ Ioo (0 : ℝ) 1) :
    HasDerivAt (fun x => binaryKLDivergence x q)
      (Real.log ((p * (1 - q)) / ((1 - p) * q))) p := by
  have hp' := sub_pos.mpr hp.2
  have hq' := sub_pos.mpr hq.2
  have hp₀ := hp.1
  have hq₀ := hq.1
  have h₁ := hasDerivAt_id' p
  have h₂ := h₁.const_sub 1
  have ha := h₁.fun_mul ((h₁.div_const q).log (div_pos hp₀ hq₀).ne')
  have hb := h₂.fun_mul ((h₂.div_const (1 - q)).log (div_pos hp' hq').ne')
  apply (ha.fun_add hb).congr_deriv
  rw [log_odds p q hp hq, show p * (1 / q / (p / q)) = 1 by field_simp,
    show (1 - p) * (-1 / (1 - q) / ((1 - p) / (1 - q))) = -1 by field_simp]
  ring

lemma entropy_production_sign (a p q : ℝ) (ha : 0 < a)
    (hp : p ∈ Ioo (0 : ℝ) 1) (hq : q ∈ Ioo (0 : ℝ) 1) :
    let σ := a * (p - q) * Real.log ((p * (1 - q)) / ((1 - p) * q))
    0 ≤ σ ∧ (0 < σ ↔ p ≠ q) := by
  have hden := mul_pos (sub_pos.mpr hp.2) hq.1
  have hnum := mul_pos hp.1 (sub_pos.mpr hq.2)
  by_cases he : p = q
  · simp [he]
  · have hs : 0 < a * (p - q) * Real.log ((p * (1 - q)) / ((1 - p) * q)) := by
      rcases lt_or_gt_of_ne he with h | h
      · exact mul_pos_of_neg_of_neg (mul_neg_of_pos_of_neg ha (sub_neg.mpr h))
          (Real.log_neg (div_pos hnum hden) ((div_lt_one hden).mpr (by linarith only [h])))
      · exact mul_pos (mul_pos ha (sub_pos.mpr h))
          (Real.log_pos ((one_lt_div hden).mpr (by linarith only [h])))
    exact ⟨hs.le, iff_of_true hs he⟩

lemma detailed_balance_spohn : QuantumDetailedBalanceAndSpohnEntropyProduction := by
  intro γ β ω hγ hβ hω
  let u := γ * Real.exp (-β * ω)
  let q := gibbsExcitedPop β ω
  have hu : 0 < u := by unfold u; positivity
  have hq : q ∈ Ioo (0 : ℝ) (1 / 2) := by
    unfold q gibbsExcitedPop
    refine ⟨by positivity, one_div_lt_one_div_of_lt (by norm_num) ?_⟩
    linarith only [Real.exp_lt_exp.mpr (mul_pos hβ hω), Real.exp_zero]
  have hq₁ : q ∈ Ioo (0 : ℝ) 1 := ⟨hq.1, hq.2.trans (by norm_num)⟩
  have hbal : u * (1 - q) - γ * q = 0 := by
    unfold u q gibbsExcitedPop
    rw [neg_mul, Real.exp_neg]
    field_simp
    ring
  have hlog : Real.log ((1 - q) / q) = β * ω := by
    rw [show (1 - q) / q = Real.exp (β * ω) by
      unfold q gibbsExcitedPop
      field_simp
      ring, Real.log_exp]
  refine ⟨⟨hq, hbal, hlog⟩, binary_gibbs, ?_⟩
  intro p hp
  let dp := u * (1 - p) - γ * p
  let ℓ := Real.log ((p * (1 - q)) / ((1 - p) * q))
  have hdp : dp = -((u + γ) * (p - q)) := by unfold dp; linarith only [hbal]
  have hder := binary_kl_derivative p q hp hq₁
  have hsign := entropy_production_sign (u + γ) p q (add_pos hu hγ) hp hq₁
  refine ⟨hsign.1, hsign.2, hder, ?_, ?_⟩
  · change (u + γ) * (p - q) * ℓ = -(dp * deriv (fun x => binaryKLDivergence x q) p)
    rw [hder.deriv, hdp]
    unfold ℓ
    ring
  · have hgap : Real.log ((1 - p) / p) = β * ω - ℓ := by
      have hp' := sub_pos.mpr hp.2
      have hq' := sub_pos.mpr hq₁.2
      unfold ℓ
      rw [← hlog, log_odds p q hp hq₁, Real.log_div hp'.ne' hp.1.ne',
        Real.log_div hq'.ne' hq.1.ne', Real.log_div hp.1.ne' hq.1.ne',
        Real.log_div hp'.ne' hq'.ne']
      ring
    change dp * Real.log ((1 - p) / p) = (u + γ) * (p - q) * ℓ + β * (ω * dp)
    rw [hgap, hdp]
    ring

theorem deep_open_quantum_operator_mathematics : DeepOpenQuantumOperatorMathematics :=
  ⟨kraus_channel, gksl_purity, spectral_zeno, projective_zeno, quantum_instrument,
    decoupling_concurrence, trace_distance_revival, detailed_balance_spohn⟩

lemma open_system_theory (p : LockedMasterParameters) : UniversalOpenSystemTheory p :=
  ⟨⟨density_decay, microscopic_bridge p⟩, trajectory_duality, control_obstruction,
    geometry_obstruction, backflow, zeno_turnover, variational_transition, thermodynamic_bounds,
    deep_open_quantum_operator_mathematics⟩

theorem mechanism_explains_phenomenon :
    LockedSpec.ExpectedUnifiedExplanationType CandidateMechanism MasterObservable Regime_1 Regime_2 Regime_3 := by
  refine ⟨id, Function.surjective_id, ?_⟩
  intro m
  have hg := m.h_gamma_0_pos
  have hr : 0 ≤ 2 * m.gamma_0 := by positivity
  refine ⟨open_system_theory m, exact_balance m, trivial, trivial, trivial,
    m.gamma_0, 2 * m.gamma_0, hg, hr, ?_, interrogation_slice m hg, ?_,
    replenishment_slice m, ?_, drift_slice m hg hr⟩
  · exact fun x hx => (exact_balance m _ x hg.le hx).1
  · exact fun x hx => (exact_balance m x 0 hx le_rfl).1
  · exact fun _ => rfl

end CandidateSubmission

end SciDiscovery.Theories.OpenQuantumGeneralPhenomenonTheory
