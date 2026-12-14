# Flagship Case Study: Expanded Categorical Hierarchy, Five Structural Obstructions & Universal Minimal Observable Quotients of Finite-Temperature Quantum Hall Response

> **End-to-End `v2.4.0-hybrid` (`frontier` + `Expressive-Track`) Mathematical Physics Discovery Showcase**
> - **Orchestration & Literature Atlas**: `Gemini 4 Carbon (High)` (33 `HTTP 200`-verified primary papers across 6 mathematical frameworks + 3-probe `<= 8 KB` double-blind firewall)
> - **Double-Blind Triage, Higher-Order Spec & Proof**: `openai-codex/gpt-6.2-astra` (`xhigh` Critic & Spec Formalizer $\to$ `max` Attempt-1 Zero-Warning Prover)
> - **Committed `SciDiscovery` Module**: [`lean_workspace/SciDiscovery/Theories/CategoricalHallMinimalQuotient.lean`](../../lean_workspace/SciDiscovery/Theories/CategoricalHallMinimalQuotient.lean) (542 lines, `0` `sorry`, `0` custom `axiom`s, `sha256:506e0921c455`)
> - **Regression Lock**: [`lock_CategoricalHallMinimalQuotient`](../../lean_workspace/SciDiscovery/Regression/Suite.lean) (`9052 / 9052` Lake build jobs passed; `#print axioms`: `{propext, Classical.choice, Quot.sound}`)
> - **Typeset Monograph & Numerical Suite**: [4-Page Vector PDF Paper](paper/Expanded-Categorical-Hall.pdf) ([LaTeX Source](paper/Expanded-Categorical-Hall.tex)) · [92 KB Six-Framework Monograph](structures/six_frameworks_analysis.md) · [33-Source Verified Bibliography](structures/verified_bibliography.md) · [$64 \times 64$ Brillouin-Mesh Matrix Checks (95/95 Passed)](checks/README.md) · [Full Chinese Discovery Report](DISCOVERY_REPORT_ZH.md)

[**English Walkthrough**](#1-case-study-contents--artifact-map) | [**简体中文完整案例解析**](#-简体中文案例解析有限温度量子霍尔响应的扩展范畴谱系五大阻碍与泛极小可观测商)

---

## 1. Case Study Contents & Artifact Map

This directory archives the complete, auditable outputs of an end-to-end **`frontier`-mode scientific discovery and Lean 4 + Mathlib4 formalization run** investigating a foundational question in mathematical physics:

> *At strictly positive temperature $T > 0$ ($\beta = 1/k_B T \in (0, \infty)$) and general chemical potential $\mu \in \mathbb{R}$, which mathematical categories preserve linear electrical Hall transport, why do topological/cohomological/mixed-state holonomy quotients fail, and what is the **universal minimal faithful observable quotient**?*

```text
examples/categorified_hall_effect/
├── README.md                                  # Bilingual end-to-end case study walkthrough (this file)
├── DISCOVERY_REPORT_ZH.md                     # Comprehensive Chinese discovery & formal verification report
├── paper/
│   ├── Expanded-Categorical-Hall.pdf          # 4-page standalone typeset monograph (tikz-cd functor diagram & tables)
│   └── Expanded-Categorical-Hall.tex          # Zero-warning LaTeX source
├── structures/
│   ├── six_frameworks_analysis.md             # 515-line / 92 KB theorem-grade analysis of all 6 categorical frameworks
│   ├── verified_bibliography.md               # 33 HTTP-200 verified primary papers across 6 mathematical directions
│   └── verified_bibliography.json             # Structured bibliographic ledger (DOIs, arXiv IDs, theorem locators)
├── checks/
│   ├── README.md                              # Quantitative test documentation & error tables
│   ├── structural_checks.py                   # Self-contained NumPy 64×64 BZ verification suite (4, 16 & 64-state Fock)
│   ├── structural_results.csv                 # 95-row comparison of matrix traces / PDE-Sylvester vs exact laws
│   └── structural_summary.json                # Verified machine-precision tolerances (10^-16 to 10^-14)
└── pipeline_artifacts/
    ├── PhenomenonTargetCard.locked.json       # Stage 0.1 SHA-256 locked observable specification (e1c91161b45b...)
    ├── round_1_proposer.json                  # Stage 0.2 <= 8 KB anonymized firewall packet (8,017 / 8,192 B)
    ├── round_1_precheck.json                  # Stage 1 deterministic 0-token boundary precheck
    ├── round_1_critic.json                    # Stage 1 air-gapped GPT-6.2-Astra (xhigh) double-blind critique
    ├── round_1_decision.json                  # Stage 1 Pareto promotion contract (P1_anon_algebraic_m1, score 8.25)
    ├── LockedSpec.lean                        # Stage 1.5 read-only 5-pillar specification (148 lines, 0o444)
    ├── CandidateMechanism.lean                # Stage 2 Attempt-1 zero-warning Lean 4 proof (394 lines)
    ├── audit_attempt_1.json                   # Stage 2 4-gate #print axioms audit (PASSED_VERIFIED)
    └── provenance_ledger.unsealed.json        # Post-audit unsealed .vault/ provenance (Laca & Neshveyev 2004)
```

---

## 2. Six Mathematical Frameworks & Master Functor Hierarchy

Expanding from 5 baseline references to **33 live-verified (`HTTP 200`) primary sources** ([`structures/verified_bibliography.md`](structures/verified_bibliography.md)), [`structures/six_frameworks_analysis.md`](structures/six_frameworks_analysis.md) defines explicit symmetric/braided monoidal quintuples $(\operatorname{Ob}, \operatorname{Mor}, \otimes, \text{Grading/Braiding}, \mathbf{1})$ across six frameworks:

| Framework & Verified Sources | Core Monoidal Category | $T = 0$ Gapped Hall $\sigma_H(0)$ | $T > 0$ Hall $\mathcal{K}_{\beta,\mu,\eta}$ / $\sigma_H^{\mathrm{dc}}(\beta,\mu)$ | Exact Algebraic Mechanism / Obstruction |
| :--- | :--- | :---: | :---: | :--- |
| **I. Operator Algebras & NCG** (Connes 1985; Bellissard et al. 1994; Rieffel 1974; Laca–Neshveyev 2004; Schulz-Baldes–Teufel 2013) | $\mathsf{C^*Dyn}_{\mathrm{KMS},\nabla}$ vs bare $\mathsf{C^*Morita}$ | $K_0(\mathcal{A}) \times HC^2(\mathcal{A}_\infty)$ holds (bare Morita fails) | $\mathsf{C^*Dyn}_{\mathrm{KMS},\nabla}$ holds; **$K_0$ & $\tau_2(F,F,F)$ fail** | **Obstruction (b)**: Positive KMS non-idempotency defect $F(I-F) = -k_B T \partial_E f > 0$ breaks gap-homotopy and shifts $\tau_2(F,F,F) = C\tanh^3(\beta\Delta/2) \neq C\tanh(\beta\Delta/2)$ |
| **II. Invertible TFTs & Differential Cohomology** (Freed–Hopkins 2021; Simons–Sullivan 2008; Bradlyn–Read 2015; Gromov–Abanov 2014) | $\mathsf{Bord}_3^{\mathrm{Spin}^c}$ vs $\mathsf{Bord}_{3,\mathrm{geom}}^{U(1)}$ & $\widehat{H}^4$ | $(I_{\mathbb{Z}}MT\mathrm{Spin}^c)^4$ & $\widehat{H}^4$ capture CS floor | **Topological bordism & local $\widehat{H}^4$ fail** | **Obstruction (c)**: Diffeomorphisms erase thermal circle circumference $L_\tau = \hbar\beta$; local $\widehat{H}^4$ misses worldline winding $e^{-m\beta\Delta}$ & fugacity holonomy $z_m = e^{\beta\mu}$ |
| **III. Higher Braided Categories** (Kitaev 2006; DMNO 2013; Kong–Wen 2014; Barkeshli et al. 2019) | $\mathsf{UMTC}$, Witt group $\mathcal{W}$, $\mathsf{UMTC}_{U(1)}^\times$ | $\mathcal{W}$ & bare $\mathsf{UMTC}$ **fail even at $T=0$**; $\mathsf{UMTC}_{U(1)}^\times$ + SPT holds | **All three fail at $T > 0$** | **Obstruction (d)**: IQHE vanishes in $\mathcal{W}$; bare $\mathcal{C}_{\mathrm{sem}}$ lacks vison charge; $\mathcal{C}_{U(1)}^\times$ is invariant under $H \mapsto \lambda H$ ($\lambda > 0$), erasing $\beta\Delta$ |
| **IV. Fibered Connections & Probe 2-Jets** (TKNN 1982; Simon 1983; Avron–Seiler–Yaffe 1987) | $\mathsf{CovSys}_B \xrightarrow{\mathfrak{j}^2_0} \mathsf{Jet}^2\mathsf{Hall}_{\mathcal{A}}$ & $\mathsf{CovBand}_{\mathbb{T}^2}$ | Twist-averaged $G_0 C / d$ on gapped subcategory | **Holds strictly & additively** | **Obstruction (a) cured**: Unitary Ehresmann probe connection pushforward $A'_i = W A_i W^* - (\partial_i W)W^*$ identically cancels anomalous frame commutator $[\Omega_i, H']$ |
| **V. Open Channels & Uhlmann Geometry** (Lindblad 1976; Uhlmann 1986; Avron et al. 2011; Baez–Fritz 2014; Budich–Diehl 2015) | $\mathsf{OpenQSys}_{\mathrm{CPTP}}$, Gibbs section & $\mathcal{P}_{\mathrm{Uhl}}$ | Pure-state $T \to 0$ limit recovers Berry connection | General CPTP **fails**; **Uhlmann holonomy fails** | **Obstruction (e)**: State spaces are only lax monoidal (free-energy minimization selects strong monoidal Gibbs section); Uhlmann scales as $O((\beta\Delta)^2)$/$O((\beta\Delta)^3)$ with $c_1(\mathcal{P}_{\mathrm{Uhl}}) \equiv 0$ |
| **VI. Signed Spectral Measures & Středa Sequence** (Středa 1982; Xiao–Shi–Niu 2005; Shi et al. 2007; Xiao–Chang–Niu 2010) | $\mathsf{Meas}^\pm((0,\infty))_{\mathrm{disc}}$ & $\mathsf{Meas}^\pm_c(\mathbb{R})_{\mathrm{disc}}$ | $\nu_X((-\infty,\mu]) = \sum_{\epsilon_b < \mu} C_b$ | **Universal Minimal Faithful Quotients** | **Theorems A & B**: Stieltjes regulator sweeps and single-$T$ Fermi $\mu$-sweeps are strictly injective on $\widetilde{\Gamma}_X$ and $\nu_X$, forming an exact closed 1-form $\mathrm{d}M_{z,\mathrm{berry}}$ |

```mermaid
flowchart LR
    CovBand["(CovBand_{T^2}, ⊕)<br/>Clean Covariant Bands"] -->|"2nd Quantization"| CovSys["(CovSys_B, ⊠)<br/>Ehresmann Probe Bundles"]
    CovSys -->|"Covariant 2-Jet j^2_0"| Jet2["(Jet^2 Hall_A, ⊠)<br/>Cancels [Ω_i, H']"]
    Jet2 -->|"Lehmann Pushforward"| GapMeas["(Meas^±((0,∞))_disc, +)<br/>Squared-Gap Measure Γ̃_X"]
    GapMeas -->|"Stieltjes S (Injective!)"| RegFam["C^ω((0,∞)_s, R)"]
    RegFam -->|"ev_{s=(ħη)^2}"| RTarget["((R, +)_disc, +)"]

    CovBand -->|"Curvature Pushforward ν"| CurvMeas["(Meas^±_c(R)_disc, +)<br/>Energy-Curvature Measure ν_X"]
    CurvMeas -->|"Single-T Fermi Conv T_β (Injective!)"| MuFam["C^ω(R_μ, R) & Closed 1-Form dM_z"]
    MuFam -->|"G_0 · ev_μ"| RTarget

    CovSys -.->|"Gap-Forgetting Q_top"| QTop["Ground Bundle / K_0 / Ĥ^4 / UMTC_{U(1)}^×"]
    QTop -.->|"Commutes only as T→0; Fails at T>0 ×"| RTarget
```

---

## 3. Universal Minimal Observable Quotients & Tier-2 Detuning Obstruction

1. **Grand-Canonical Four-State Exact Law & Tier-2 Detuning Separation**:
   Summing Matsubara frequencies on $\Sigma \times S^1_{\hbar\beta}$ with thermal gap factor $x = e^{\beta\Delta} - 1 \ge 0$ and fugacity $z_m = e^{\beta\mu} > 0$ yields
   $$Y(x; z_m) = \frac{z_m(1+x)}{1 + z_m(1+x)} - \frac{z_m}{1 + x + z_m} = \frac{z_m x(2+x)}{\bigl(1 + z_m(1+x)\bigr)(1 + z_m + x)} = \frac{\sinh(\beta\Delta)}{\cosh(\beta\Delta) + \cosh(\beta\mu)}.$$
   At fixed $\beta > 0$, the single-layer stack $S_A = \{(+1, \beta^{-1}\ln 4)\}$ and the two-layer opposite-chirality compensated stack $S_B = \{(+2, \beta^{-1}\ln 2), (-1, \beta^{-1}\ln(8/7))\}$ have **identical** midgap conductance at $z_m = 1$ ($\tfrac{3}{5} = 2\cdot\tfrac{1}{3} - \tfrac{1}{15}$), yet split under chemical-potential detuning $z_m = 2$ to **$\tfrac{5}{9}$ vs $\tfrac{684}{1265}$** (exact rational gap **$\tfrac{169}{11385} \neq 0$**). Thus not even knowing the full midgap thermal functor $\chi_{\beta, z_m=1}$ suffices to factor detuned transport!
2. **Theorem A — Stieltjes–Perron Transition-Gap Minimal Quotient**:
   The Stieltjes operator $\mathcal{S}[\widetilde{\Gamma}](s) = \int_{(0,\infty)} (u + s)^{-1}\,\mathrm{d}\widetilde{\Gamma}(u)$ ($s = (\hbar\eta)^2 > 0$) is strictly injective on first-moment signed measures $\mathcal{M}_1^\pm((0,\infty))$ and surjective onto finite atomic signed measures via finite stacks of two-level probe systems.
3. **Theorem B — Single-Temperature Fermi $\mu$-Sweep Injectivity & Středa–Xiao–Niu Closed 1-Form**:
   Because the Fourier transform of the thermal broadening kernel $\widehat{\kappa_\beta}(\xi) = \frac{\pi\xi/\beta}{\sinh(\pi\xi/\beta)} > 0$ has **zero real roots**, a chemical-potential sweep $\mu \mapsto \sigma_H^{\mathrm{dc}}(\beta_0, \mu)$ at a **single** fixed temperature $T_0 > 0$ uniquely determines $\nu_X$, forms the exact closed thermodynamic 1-form $\mathrm{d}M_{z,\mathrm{berry}} = e^{-1}\sigma_H^{\mathrm{dc}}\,\mathrm{d}\mu + \alpha_{yx}^{\mathrm{dc,berry}}\,\mathrm{d}T$, and enables **parameter-free $L^1$ forward deconvolution prediction** of $\sigma_H^{\mathrm{dc}}(T', \mu)$ at every higher temperature $T' > T_0$.

---

## 4. End-to-End `frontier` Pipeline Execution & Five-Pillar Lean 4 Formalization

1. **Stage 0 & Stage 1 (`Probe–Compose` Firewall & Air-Gapped Double-Blind Triage)**:
   - Target locked in [`PhenomenonTargetCard.locked.json`](pipeline_artifacts/PhenomenonTargetCard.locked.json) (`sha256:e1c91161b45b...`).
   - Three literature probes submitted 9 candidate cards; Gate 3 deterministically rejected the mixed-state polar-holonomy card `R8_polar_density_holonomy` due to quadratic onset $O(x^2)$ vs linear $O(x)$, producing the `8,017`-byte blind packet [`round_1_proposer.json`](pipeline_artifacts/round_1_proposer.json) while sealing citations inside `.vault/`.
   - Air-gapped `GPT-6.2-Astra (xhigh)` evaluated the anonymized mechanisms ([`round_1_critic.json`](pipeline_artifacts/round_1_critic.json)), and `decide-triage` promoted **`P1_anon_algebraic_m1`** (`composite_score: 8.25`, `sci=8, ded=8, lean=9`; disqualifying `P2` for $g_s > 1$ unit-bound violation and `P3` for cubic cyclic-cocycle benchmark failure; see [`round_1_decision.json`](pipeline_artifacts/round_1_decision.json)).
2. **Stage 1.5 & Stage 2 (`Expressive-Track` Statement Lock, Attempt-1 Proof & `.vault/` Unsealing)**:
   - `LockedSpec.lean` ([`pipeline_artifacts/LockedSpec.lean`](pipeline_artifacts/LockedSpec.lean), 148 lines, `0o444`, `sha256:506e0921c455...`) locked **`Function.Surjective paramProj`** over $(\beta, z_m) \in (0, \infty)^2$ together with all five mathematical pillars:
     * **Pillar I (`lines 19–45`)**: Non-circular grand-canonical marginal balance `LockedMechanismPostulate`, constructive steady-state uniqueness `∃! y`, saturation `Filter.atTop -> 1`, linear onset slope $\frac{2 z_m}{(1+z_m)^2}$, detuning suppression $z_m \neq 1 \implies Y(x) < \frac{x}{2+x}$, and fugacity inversion duality $z_m \mapsto z_m^{-1}$;
     * **Pillar II (`lines 46–93`)**: Additive monoid character `Multiset Layer →+ ℝ`, Fermi–Dirac band-energy pairing, Stieltjes dc limit, **No-Go Theorem 1** (`no_gap_forgetting` over `Multiset ℤ → ℝ`), and **No-Go Theorem 2** (`detuned_separation` $\tfrac{5}{9} \neq \tfrac{684}{1265}$ & `no_midgap_factor` over `ℝ → ℝ`);
     * **Pillar III (`lines 94–121`)**: Non-Abelian $U(2)$ Ehresmann gauge covariance `covDeriv A dH' H' = W * dH * Wᴴ` on `Matrix (Fin 2) (Fin 2) ℂ`, trace invariance, and explicit commutator defect witness `[A, H'] ≠ 0`;
     * **Pillar IV (`lines 122–128`)**: Strict KMS non-idempotency defect `0 < l*(1-l) ∧ 0 < b*(1-b)`, cubic cocycle discrepancy $l^3 - b^3 = \tfrac{7}{27} \neq l - b$, and polar-holonomy zero linear slope `uhl(x)/x -> 0`;
     * **Pillar V (`lines 129–148`)**: Exact inverse spectral reconstruction **`stieltjes_injective`** and **`fermi_sweep_injective`** via `Polynomial ℝ` root cardinality (`Polynomial.eq_zero_of_infinite_isRoot`) and pole-residue isolation.
   - `GPT-6.2-Astra (max)` proved all 5 pillars in [`CandidateMechanism.lean`](pipeline_artifacts/CandidateMechanism.lean) (394 lines) on **Attempt 1 with zero warnings**, passing 4-gate `audit-lean` (`PASSED_VERIFIED`, [`audit_attempt_1.json`](pipeline_artifacts/audit_attempt_1.json)), automatically unsealing [`provenance_ledger.unsealed.json`](pipeline_artifacts/provenance_ledger.unsealed.json) (*M. Laca & S. Neshveyev, J. Funct. Anal. 211 (2004) 457–482*, `doi:10.1016/j.jfa.2003.08.008`), and committing [`CategoricalHallMinimalQuotient.lean`](../../lean_workspace/SciDiscovery/Theories/CategoricalHallMinimalQuotient.lean) into `SciDiscovery`.

---

## 5. Independent Reproducibility Commands

```bash
# 1. Verify the 542-line Lean 4 + Mathlib4 theory & regression lock
cd lean_workspace
lake build SciDiscovery.Theories.CategoricalHallMinimalQuotient SciDiscovery.Regression.Suite

# 2. Audit transitive kernel axioms (pure Mathlib4: propext, Classical.choice, Quot.sound)
lake env lean --stdin <<'LEAN'
import SciDiscovery.Theories.CategoricalHallMinimalQuotient
#print axioms SciDiscovery.Theories.CategoricalHallMinimalQuotient.CandidateSubmission.mechanism_nonvacuous
#print axioms SciDiscovery.Theories.CategoricalHallMinimalQuotient.CandidateSubmission.mechanism_explains_phenomenon
LEAN

# 3. Run the 64×64 Brillouin-mesh 95-metric matrix verification suite (~10s, Python 3 + NumPy)
cd ..
python3 examples/categorified_hall_effect/checks/structural_checks.py
```

---

## 简体中文案例解析：有限温度量子霍尔响应的扩展范畴谱系、五大阻碍与泛极小可观测商

本目录完整收录了 **`v2.4.0-hybrid`（`frontier` 多探针双盲模式 + `Expressive-Track` 高阶命题锁定轨道）** 在前沿数学物理领域的旗舰实战案例。除了已永久合入 `SciDiscovery` 回归理论库的 **542 行零 `sorry` 形式化定理模块** [`CategoricalHallMinimalQuotient.lean`](../../lean_workspace/SciDiscovery/Theories/CategoricalHallMinimalQuotient.lean) 外，本目录同步提供全套数学专论、权威核验文献台账、$64 \times 64$ 网格多体 Fock 矩阵数值实验以及各阶段确定性门禁契约：

- **中文科学发现与形式化验证总报告**：[`DISCOVERY_REPORT_ZH.md`](DISCOVERY_REPORT_ZH.md)
- **4 页独立矢量排版数学专论 PDF / LaTeX**：[`paper/Expanded-Categorical-Hall.pdf`](paper/Expanded-Categorical-Hall.pdf) · [`paper/Expanded-Categorical-Hall.tex`](paper/Expanded-Categorical-Hall.tex)
- **92 KB 六大数学框架定理级深度专论**：[`structures/six_frameworks_analysis.md`](structures/six_frameworks_analysis.md)
- **33 篇 `HTTP 200` 逐篇核验原始文献台账**：[`structures/verified_bibliography.md`](structures/verified_bibliography.md) · [`structures/verified_bibliography.json`](structures/verified_bibliography.json)
- **$64 \times 64$ 布里渊网格 95 项矩阵不变量检验套件**：[`checks/README.md`](checks/README.md) · [`checks/structural_checks.py`](checks/structural_checks.py) · [`checks/structural_results.csv`](checks/structural_results.csv)

### 核心科学结论与机器验证亮点

1. **横跨六大数学框架的范畴边界与五大精确结构性阻碍**：
   - **阻碍 (a) — 参数依赖标架反常与 Ehresmann 2-喷流消除**：朴素偏导 $-\partial_i(W H W^*)$ 产生非零反常交换子 $[(\partial_i W)W^*, H']$，在 $64\times 64$ 网格实测中令 4 态 Fock 电导从 $1/3$ 崩塌至 $0.0041486$（误差 **$-98.76\%$**）；引入 $\mathsf{CovSys}_B$ 酉 Ehresmann 参考联络推前 $A'_i = W A_i W^* - (\partial_i W)W^*$ 后反常恒等归零（数值残差 **$3.89 \times 10^{-16}$**，并在 `Matrix (Fin 2) (Fin 2) ℂ` 上完成形式化证明）。
   - **阻碍 (b) — KMS 非幂等涨落缺陷击穿 $K_0$ 与三线性循环 2-上链**：$T > 0$ 时 $F(I-F) = -k_B T \partial_E f > 0$，将 $F = f_{\beta,0}(h_\Delta)$ 直接代入三线性循环上链 $\tau_2(F,F,F)$ 给出 $C\tanh^3(\beta\Delta/2)$ 而非物理 Kubo 响应 $C\tanh(\beta\Delta/2)$（在 $\beta\Delta=\ln 2$ 处为 $\tfrac{7}{27} \neq \tfrac{1}{3}$，偏差 $\tfrac{2}{27}$）。
   - **阻碍 (c) — 热圆周几何尺度与二级化学势失谐分离（Tier-2 Obstruction）**：推导出四态大正则精确响应律 $Y(x; z_m) = \frac{\sinh(\beta\Delta)}{\cosh(\beta\Delta) + \cosh(\beta\mu)}$，并在 Lean 4 中严格构造出在能隙中心 $z_m = 1$ 电导完全相等（均为 $\tfrac{3}{5}$）、但在化学势失谐 $z_m = 2$ 时分裂为 **$\tfrac{5}{9}$ vs $\tfrac{684}{1265}$**（精确差值 **$\tfrac{169}{11385} \neq 0$**）的单层与双层补偿栈，在内核层面证伪单标量商因子化（`no_midgap_factor`）。
   - **阻碍 (d) & (e) — 拓扑编织范畴遗忘与混合态 Uhlmann 和乐三重背离**：严格阐明 Witt 群 $\mathcal{W}$、裸 $\mathsf{UMTC}$ 与 $\mathsf{UMTC}_{U(1)}^\times$ 对热能隙标度 $\beta\Delta$ 的遗忘机制；并通过 Sylvester-FFT 与 SVD 极分解方块和乐实测及 Lean 4 渐近极限证明 Uhlmann 混合态联络/曲率/和乐呈 $O((\beta\Delta)^2) / O((\beta\Delta)^3)$ 高阶消没且全局 $c_1(\mathcal{P}_{\mathrm{Uhl}}) \equiv 0$，与物理线性起始 $O(\beta\Delta)$ 根本背离。
2. **两大泛极小可观测商（忠实满-单分解）定理**：
   - **定理 A（Stieltjes–Perron 跃迁能隙极小商）**：频域正则化扫描 $s = (\hbar\eta)^2 \mapsto \mathcal{S}[\widetilde{\Gamma}_X](s)$ 严格单射重构平方跃迁能隙有符号测度（Lean 4 `stieltjes_injective` + 64 维 $C_{\mathrm{tot}}=0$ 三层 Fock 空间 $1.24 \times 10^{-14}$ 精度反演）。
   - **定理 B（单温 Fermi 化学势扫描极小商与 Středa 闭微分 1-形式）**：热展宽核 Fourier 变换 $\widehat{\kappa_\beta}(\xi) = \frac{\pi\xi/\beta}{\sinh(\pi\xi/\beta)} > 0$ 在全实轴严格无零点，保证**单一温度**下的栅压扫描唯一重构有符号曲率测度 $\nu_X$（Lean 4 `fermi_sweep_injective` + 64 维 Fock 空间 6 条能带陈数 $8.13 \times 10^{-14}$ 精度反演），同时满足精确闭 1-形式 $\mathrm{d}M_{z,\mathrm{berry}} = e^{-1}\sigma_H^{\mathrm{dc}}\,\mathrm{d}\mu + \alpha_{yx}^{\mathrm{dc,berry}}\,\mathrm{d}T$，并给出**零自由参数跨高温前向卷积预测律**等三条可证伪实验预言（详见 [`DISCOVERY_REPORT_ZH.md`](DISCOVERY_REPORT_ZH.md#六全新可证伪实验预言falsifiable-experimental-predictions)）。
