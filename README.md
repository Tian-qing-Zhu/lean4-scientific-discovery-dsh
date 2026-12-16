# Lean 4 Scientific Discovery, Physics-Epistemic Unification & Harness²-RSI Engine (`v2.5.0-physics`)

[![Version](https://img.shields.io/badge/version-2.5.0--physics-blue)](dsh-preset-lean4-discovery/package.json)
[![Lean 4](https://img.shields.io/badge/Lean_4-Mathlib4_Verified-purple)](lean_workspace/lakefile.toml)
[![DSH Preset](https://img.shields.io/badge/DeepSeek_Harness_0.3+-Agent_Preset_%26_Kanban-teal)](dsh-preset-lean4-discovery/cordis.patch.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **English** | [简体中文](#-简体中文说明lean-4-科学发现与物理认识论自进化引擎-v250-physics)

An end-to-end **neuro-symbolic scientific discovery, statistical-mechanics / physics-epistemic theory unification, crucial-experiment design, and statement-locked Lean 4 + Mathlib4 autoformalization engine** built as a native **DeepSeek Harness (`dsh >= 0.2.2 / 0.3.0+`)** Agent Preset with live **Agent Teams Kanban** orchestration and heterogeneous multi-model routing (**Gemini 4 Lead + GPT-6.2-Astra Prover**).

![Architecture Overview](dsh-preset-lean4-discovery/docs/preview.svg)

---

## What's New in `v2.5.0-physics` (Physics-Epistemic & DSH `0.3.0+` Upgrade)

1. **Physical Symmetry Group Typing ($\mathcal{P}, \mathcal{T}, \mathrm{SO}(d), \mathrm{U}(1)$) & Onsager–Casimir Reciprocity Gate** (`engine/physics_epistemic_engine.py`)
   - Extends dimensional checking beyond 7D scalar SI vectors to track **spatial parity ($\mathcal{P} = \pm 1$)**, **time-reversal ($\mathcal{T} = \pm 1$)**, **$\mathrm{SO}(d)$ tensor rank**, and **$\mathrm{U}(1)$ gauge charge** across every SymPy AST operator (`Add`, `Mul`, `Pow`, and odd/even/asymmetric transcendentals), distinguishing reversible equilibrium states from dissipative gradient flows.
   - Symbolically enforces **Onsager–Casimir time-reversal reciprocity** on transport observables ($O(-\mathbf{B}, -\mathbf{M}) = \eta_{\mathrm{Ons}}\, O(\mathbf{B}, \mathbf{M})$ over all $\mathcal{T}$-odd fields), immediately catching symmetry-violating ansatzes (such as $\sigma_{xy}(B) = +\sigma_{xy}(-B)$) that pass scalar SI checks.

2. **Empirical Error-Bar Likelihood, BIC / Laplace Bayesian Evidence & Fisher Identifiability**
   - Zero-C-dependency multi-start log-parameterized **Levenberg–Marquardt** weighted nonlinear least-squares fitter over raw experimental points $(x_i, y_i \pm \sigma_i)$ with exact 2-sided Jacobi symmetric eigendecomposition of the log-parameter **Fisher Information Matrix $I_F$**.
   - Computes $\chi^2/\mathrm{dof}$, Gaussian log-likelihood, $\mathrm{AIC}$, $\mathrm{BIC}$, and **Laplace log-evidence $\ln Z$** (penalizing sloppy parameter volume via $-\frac{1}{2}\ln\det I_F$): quantitatively separates crossover curves that share 100% identical qualitative boundary invariants (e.g., Fermi/Langmuir $\frac{x}{x+K}$ vs. mean-field $\tanh(x/K)$ vs. Poisson $1 - e^{-x/K}$) and rejects unidentifiable sloppy parameter combinations ($\kappa(I_F) > 10^8$).

3. **Variational Landau–Ginzburg Phase-Transition Track (`IsLocalMin`), Non-Perturbative Essential Singularities & Singular Perturbations**
   - **Unlocks Phase Transitions & Spontaneous Symmetry Breaking**: Adds `--equilibrium-mode variational_minima`, compiling smooth analytic free-energy functionals $\mathcal{F}(p, x, y)$ into Mathlib4 `IsLocalMin (LockedFreeEnergy p x) y` obligations instead of rigid global uniqueness (`∃! y`)—enabling symmetric disordered minima ($y = 0$ for $x \ge x_c$), $\mathbb{Z}_2$-broken bistable/hysteretic minima ($y_1 \neq y_2$ for $x < x_c$), and critical non-analytic order parameters derived from analytic free energies.
   - **Essential-Singularity & Singular-Perturbation Limits**: Verifies flat non-perturbative onsets ($e^{-\Delta/(k_B T)}$ Arrhenius, $e^{-1/(J\rho_0)}$ Kondo, $e^{-S_0/\hbar}$ WKB via $\lim_{x\to 0^+} -x^\gamma \ln y(x) = C_{\mathrm{act}} > 0$) where power-series extraction fails, and evaluates post-solve directional singular limits $\lim_{\epsilon \to 0^+} O(x; \epsilon)$ without premature `xreplace(eps=0)` boundary-layer collapse.

4. **Anomaly-Driven Hidden-Variable Triggers & Expressive-Track Semantic Fidelity Audit**
   - Replaces blind majority-vote singleton quarantine with **5-class structured physical anomaly recognition** (Kondo/NDR monotonicity reversal, cooperative inflection/hysteresis emergence, superfluid/zero-resistance gap opening, critical-exponent universality shift, and high-field breakdown), emitting `anomaly_hidden_variable_triggers` and supporting `--anomaly-policy promote_hidden_variable`.
   - Audits Expressive-Track `LockedSpec.lean` files (`continuum_analytic_or_variational`, `hybrid_continuum_and_finite_quotient`, or `finite_algebraic_surrogate`) so finite discrete surrogates can never masquerade as continuum PDE/field-theory proofs.

5. **Formal Lean 4 Crucial-Experiment Separation Theorem Auto-Compiler (`compile-crucial-experiment`)**
   - Given two surviving rival mechanisms $M_A$ and $M_B$, symbolically calibrates the half-saturation point $q(x_{1/2}) = \frac{1}{2} q_{\max}$, discovers the probe multiplier $\lambda^*$ maximizing the **parameter-cone-invariant separation gap** $\Delta R = |R_{\lambda^*}(M_A) - R_{\lambda^*}(M_B)|$ for $R_\lambda = q(\lambda x_{1/2})/q_{\max}$, outputs required $2\sigma / 5\sigma$ experimental precision, and **auto-compiles + kernel-verifies (`lake env lean` + `#print axioms`) a `sorry`-free Lean 4 theorem `crucial_experiment_disjoint`** across $(0,\infty)^{k_A} \times (0,\infty)^{k_B}$.

6. **DSH `0.3.0+` Native Agent Preset Compatibility Fix**
   - Resolves `PresetTree` profile-root `baseUrl` resolution in DeepSeek Harness `0.3.0+` via `ctx.get('pluginPackages')` and `realpathSync` symlink resolution so the Agent Preset **`Lean 4 科学发现与自进化理论引擎 (v2.5.0-physics · Gemini 主控 + Astra 证明)`** (`id: lean4-discovery`) mounts cleanly with `24/24` active child plugins and zero `broken` diagnostics out of the box.

---

## Core Architecture

1. **Stage -1: Persistent Multi-Phenomenon Atlas, Anomaly Triggers & Hybrid Physics-MDL Unification** (`engine/phenomenon_atlas_unifier.py`, `engine/physics_epistemic_engine.py`)
   - **Lock-Free Map-Reduce Literature Ingestion**: Parallel `atlas-extractor` subagents normalize heterogeneous papers, units (`Pa` / `kPa` / `bar`), symmetry quantum numbers, and `(x_i, y_i +/- sigma_i)` benchmarks in $O(1)$ isolated context into staged JSON records, merged via `fcntl.flock` into `phenomenon_atlas.jsonl`.
   - **Zero-Token `<= 6 KB` Sufficient Basis Compiler**: Extracts exact rational **Buckingham-$\Pi$ dimensionless groups**, builds a 4-relation Subsumption Lattice DAG, and emits structured `anomaly_hidden_variable_triggers`.
   - **Anti-Patchwork Specialization Closure & Quantitative Evidence Tournament**: Verifies algebraic, singular-perturbation, and essential-singularity regime specializations alongside $(\mathcal{P}, \mathcal{T}, \mathrm{SO}(d), \mathrm{U}(1))$ symmetry, ranking master theories jointly by `UnificationGain` and Laplace log-evidence $\ln Z$.

2. **Stage 0 & Stage 1: Air-Gapped `<= 8 KB` Literature Firewall & Symmetry/Likelihood-Gated Double-Blind Triage** (`engine/literature_boundary_firewall.py`, `engine/triage_gatekeeper.py`)
   - **6-Gate Zero-Token Compression Boundary**: Enforces SHA-256 target locking (`0o444`), 7D SI + $(\mathcal{P}, \mathcal{T}, \text{Onsager})$ symmetry balance, numerical non-vacuity witnesses, Fisher identifiability, scale-invariant clone quotienting, and off-workspace `.vault/` citation sealing before `blind-critic` evaluation.
   - **Verifier-Guided Multi-Probe `Probe–Compose`**: Pools surviving mechanisms across $1\text{–}4$ parallel literature search probes purely by deterministic Gate 0–5 yield.

3. **Stage 1.5: Tri-Mode Specification Auto-Compiler & Crucial-Experiment Generator** (`engine/lean4_spec_compiler.py`, `engine/hybrid_spec_enhancer.py`, `engine/physics_epistemic_engine.py`)
   - **Fast-Track (`0` LLM Tokens)**: Compiles single-phenomenon and multi-regime SymPy ASTs into read-only `LockedSpec.lean` (`0o444`), enforcing `Function.Surjective paramProj`, multi-regime `LockedMasterPostulate` slice coupling, fractional `Real.rpow` onsets, and second-order curvature/S-curve inflection witnesses.
   - **Variational Phase-Transition Track (`0` LLM Tokens, `--equilibrium-mode variational_minima`)**: Compiles Landau–Ginzburg free-energy functionals $\mathcal{F}(p, x, y)$ into `IsLocalMin` phase-transition & spontaneous symmetry-breaking obligations (`y₁ ≠ y₂`).
   - **Expressive-Track (Astra `xhigh` + Fidelity Audit)**: Escalates higher-order differential, operator-algebraic, matrix/spectral, or measure-theoretic models to `spec-formalizer` while enforcing `Function.Surjective` parameter-cone non-degeneracy, `1 + K` `Nonempty` subtype witnesses, and transparent `fidelity_grade` auditing.

4. **Stage 2: 4-Gate `#print axioms` Kernel Audit, 9-File SHA-256 `Harness²` RSI & `SciDiscovery` Regression Library** (`engine/lean4_proof_gatekeeper.py`, `engine/harness2_rsi_manager.py`, `engine/scientific_lean_harness.py`)
   - **Out-of-Band Nonce-Pinned Audit**: Scans against 14 metaprogramming/exploit vectors (`sorry`, `axiom`, `native_decide`, `@[extern]`, `#eval`, macros) and verifies transitive `#print axioms` (`{propext, Classical.choice, Quot.sound}`).
   - **Cryptographically Guarded `Harness²` Self-Improvement (`rsi_harness_tree/`)**: Bounded `c3` (`<= 2 KB`), `c5` (`<= 2 KB`), `c6` (`0` idle tokens), and `c7` (`0` LLM tokens) memory with an **Immutable 9-File SHA-256 TCB Guard** and **Epistemic Neutrality Scanner**.
   - **Atomic `SciDiscovery` Library Commits (`lean_workspace/`)**: Merges verified theories into `SciDiscovery/Theories/<Name>.lean` (4 verified modules shipped: `TwoStateBlockingIsotherm`, `UnifiedKineticArrheniusFlow`, `CategoricalHallMinimalQuotient`, and `MultimodalCoherenceTransitionTheory`), appends immutable type-signature locks to `SciDiscovery/Regression/Suite.lean`, and runs full `lake build` with atomic rollback on regression.

---

## Featured Case Studies & Verified `SciDiscovery` Modules

1. **Observation-Fibered Two-Scale Emergent Coherence Theory (OFECT): 40 Lean 4 Theorems, Unconventional Superconductivity Unification & De Novo Discovery of 6 Unreported Superconductors**
   - Walkthrough (EN/中文): [`examples/ofect_superconductivity_discovery/README.md`](examples/ofect_superconductivity_discovery/README.md)
   - 4 Zero-`sorry` Lean 4 + Mathlib4 Modules (`3,136` lines, `40` theorems): [`ObservationFiberedTransitionTheory.lean`](examples/ofect_superconductivity_discovery/lean/ObservationFiberedTransitionTheory.lean) · [`OFECTAdvancedExtensions.lean`](examples/ofect_superconductivity_discovery/lean/OFECTAdvancedExtensions.lean) · [`OFECT_S6_FluxoidAndVortexMatter.lean`](examples/ofect_superconductivity_discovery/lean/OFECT_S6_FluxoidAndVortexMatter.lean) · [`OFECT_MaterialPredictions.lean`](examples/ofect_superconductivity_discovery/lean/OFECT_MaterialPredictions.lean)
   - 5 Standalone Vector PDF Monographs: [`OFECT-S6-Experimental-and-Mathematical-Exploration.pdf`](examples/ofect_superconductivity_discovery/papers/OFECT-S6-Experimental-and-Mathematical-Exploration.pdf) · [`OFECT-De-Novo-Unreported-Superconductors.pdf`](examples/ofect_superconductivity_discovery/papers/OFECT-De-Novo-Unreported-Superconductors.pdf) · [`OFECT-Superconducting-Material-Predictions.pdf`](examples/ofect_superconductivity_discovery/papers/OFECT-Superconducting-Material-Predictions.pdf) · [`OFECT-v2-Deep-Mathematics-and-Superconductivity-Frontiers.pdf`](examples/ofect_superconductivity_discovery/papers/OFECT-v2-Deep-Mathematics-and-Superconductivity-Frontiers.pdf) · [`Abstract-Mathematical-Formulation.pdf`](examples/ofect_superconductivity_discovery/papers/Abstract-Mathematical-Formulation.pdf)
   - Brillouin-Zone Bloch + Fubini–Study Quantum-Metric De Novo Discovery (`0` prior arXiv/OpenAlex hits) & 35-Superconductor Retrodiction / 5-Regime Blind-Spot Audit: [`discover_unreported_superconductors.py`](examples/ofect_superconductivity_discovery/scripts/discover_unreported_superconductors.py) · [`benchmark_discovered_superconductors.py`](examples/ofect_superconductivity_discovery/scripts/benchmark_discovered_superconductors.py)
2. **Expanded Categorical Hierarchy & Minimal Observable Quotients of Finite-Temperature Hall Response (`CategoricalHallMinimalQuotient.lean`)**
   - Walkthrough (EN/中文): [`examples/categorified_hall_effect/README.md`](examples/categorified_hall_effect/README.md) · Full Report: [`DISCOVERY_REPORT_ZH.md`](examples/categorified_hall_effect/DISCOVERY_REPORT_ZH.md)
   - 4-Page Typeset Monograph: [`Expanded-Categorical-Hall.pdf`](examples/categorified_hall_effect/paper/Expanded-Categorical-Hall.pdf) · [`Expanded-Categorical-Hall.tex`](examples/categorified_hall_effect/paper/Expanded-Categorical-Hall.tex)
   - Six-Framework Analysis & 33 Verified Primary Sources: [`six_frameworks_analysis.md`](examples/categorified_hall_effect/structures/six_frameworks_analysis.md) · [`verified_bibliography.md`](examples/categorified_hall_effect/structures/verified_bibliography.md)
   - $64 \times 64$ Brillouin-Mesh 95-Metric Matrix Suite: [`structural_checks.py`](examples/categorified_hall_effect/checks/structural_checks.py)
   - 542-Line `sorry`-Free Mathlib4 Module: [`lean_workspace/SciDiscovery/Theories/CategoricalHallMinimalQuotient.lean`](lean_workspace/SciDiscovery/Theories/CategoricalHallMinimalQuotient.lean)
3. **Multi-Modal Superconducting Coherence Transition, Percolation Lattice & Flux-Pinning Non-Commutativity (`MultimodalCoherenceTransitionTheory.lean`)**
   - 1,109-Line `sorry`-Free 4-Regime Unified Mathlib4 Module: [`lean_workspace/SciDiscovery/Theories/MultimodalCoherenceTransitionTheory.lean`](lean_workspace/SciDiscovery/Theories/MultimodalCoherenceTransitionTheory.lean)
4. **4-Regime Unified Surface-Kinetic Arrhenius Flow (`UnifiedKineticArrheniusFlow.lean`) & Two-State Blocking Isotherm (`TwoStateBlockingIsotherm.lean`)**
   - [`lean_workspace/SciDiscovery/Theories/UnifiedKineticArrheniusFlow.lean`](lean_workspace/SciDiscovery/Theories/UnifiedKineticArrheniusFlow.lean) · [`lean_workspace/SciDiscovery/Theories/TwoStateBlockingIsotherm.lean`](lean_workspace/SciDiscovery/Theories/TwoStateBlockingIsotherm.lean)

---

## Hybrid Multi-Model Architecture (Gemini 4 Lead + GPT-6.2-Astra Prover)

| Pipeline Stage & Role | Target Model | Rationale |
| :--- | :--- | :--- |
| **Team Lead** + `registry-architect` + parallel `atlas-extractor` + `seed-anchor` + multi-probe `lit-search` | **Gemini 4** (Main Session + Native Subagents) | 1M-token context, native multimodal PDF/figure reading, high-concurrency extraction, and live Agent Teams Kanban orchestration without burning prover quota |
| `master-unifier` + `sketch-proposer` + `blind-critic` + Expressive `spec-formalizer` | **GPT-6.2-Astra** (`high` / `xhigh`) | Deep symbolic master-equation & free-energy synthesis, air-gapped double-blind critique, and higher-order Mathlib4 operator modeling |
| `lean4-prover` + `unified-lean4-prover` | **GPT-6.2-Astra** (`max` / `xhigh`) | Interactive Mathlib4 compilation, `∃!` / `IsLocalMin` equilibrium & multi-regime joint theorem proving (via bridged DSH `subagent` with automatic headless `run-astra-worker` fallback) |

---

## Quickstart

### 1. Clone & Bootstrap

```bash
git clone https://github.com/Tian-qing-Zhu/lean4-scientific-discovery-dsh.git
cd lean4-scientific-discovery-dsh

# Option A: Fetch precompiled Mathlib4 cache via elan/lake (standalone)
./scripts/setup.sh --fetch-mathlib --configure-agy-bridge

# Option B: Zero-download instant link to an existing local Mathlib4 Lake project
./scripts/setup.sh --link-mathlib /path/to/existing/mathlib4-project --configure-agy-bridge
```

### 2. Enable in DeepSeek Harness Desktop (`0.3.0+`)

1. Open **DeepSeek Harness** $\to$ **Plugins** $\to$ **Add plugin**, and select `./dsh-preset-lean4-discovery` (its `cordis.patch.yml` resolves the repository root dynamically via `pluginPackages` / symlink `realpathSync`—zero manual path editing required).
2. Start a **New Session**, open the **Agent Preset (`Agent 预设`)** picker, select **「Lean 4 科学发现与自进化理论引擎 (v2.5.0-physics · Gemini 主控 + Astra 证明)」**, and choose **`Gemini 4`** (recommended for hybrid Gemini-Lead + Astra-Prover routing) or **`GPT-6.2-Astra`**.

### 3. Run the 11-Suite Verification & Full `SciDiscovery` Regression Harness

```bash
PY=./.venv/bin/python
$PY engine/discovery_cli.py preflight
$PY engine/discovery_cli.py rsi-status
$PY engine/physics_epistemic_engine.py --self-test
$PY engine/rsi_harness_tree/c7_helper_scripts/sympy_linear_combination_synthesizer.py --self-test
$PY engine/harness2_rsi_manager.py --self-test
$PY engine/hybrid_spec_enhancer.py --self-test
$PY engine/phenomenon_atlas_unifier.py --self-test
$PY engine/literature_boundary_firewall.py --self-test
$PY engine/triage_gatekeeper.py --self-test
$PY engine/lean4_spec_compiler.py --self-test
$PY engine/lean4_proof_gatekeeper.py --self-test
$PY engine/superagent_orchestrator.py --self-test
$PY engine/scientific_lean_harness.py --self-test
$PY engine/scientific_lean_harness.py --verify-library
```

---

## 简体中文说明（Lean 4 科学发现与物理认识论自进化引擎 `v2.5.0-physics`）

本项目面向 **DeepSeek Harness (`dsh >= 0.2.2 / 0.3.0+`)** 提供一套开箱即用的 **神经符号科学发现、物理对称性与误差棒似然审计、跨论文多现象图谱统一（Hybrid MDL + Laplace $\ln Z$）、判决性实验设计（Crucial Experiment）与陈述锁定 Lean 4 + Mathlib4 自动形式化引擎（`v2.5.0-physics`）**，默认自动开启 **Agent Teams 原生实时看板**。

### `v2.5.0-physics` 五大物理认识论升级

1. **物理对称性群（$\mathcal{P}, \mathcal{T}, \mathrm{SO}(d), \mathrm{U}(1)$）与 Onsager–Casimir 倒易门禁**：在 7 维 SI 标量量纲之外自动校验空间反演、时间反演、张量阶与规范荷守恒，并对输运响应强制执行 $O(-\mathbf{B}, -\mathbf{M}) = \eta_{\mathrm{Ons}}\, O(\mathbf{B}, \mathbf{M})$ 时间反演倒易律。
2. **实验误差棒定量似然、BIC / Laplace 证据与 Fisher 病态参数识别**：支持原始实验数据 $(x_i, y_i \pm \sigma_i)$ 的对数参数化 Levenberg–Marquardt 拟合与对数坐标 Fisher 信息矩阵特征值分解，定量区分具有相同定性渐近极限的不同统计物理机制（如 $\frac{x}{x+K}$ vs $\tanh(x/K)$ vs $1-e^{-x/K}$），并自动淘汰不可辨识的冗余参数组合。
3. **`IsLocalMin` 变分自由能相变轨道与非微扰本性奇点极限**：通过 `--equilibrium-mode variational_minima` 从光滑 Landau–Ginzburg 自由能 $\mathcal{F}(p, x, y)$ 零成本编译 Mathlib `IsLocalMin` 局部极小命题，解锁一级/二级相变、$\mathbb{Z}_2$ 自发对称性破缺、双稳态共存极小分支 $y_1 \neq y_2$ 与磁滞；同时原生支持 Arrhenius/Kondo/WKB 本性奇点 $e^{-C/x^\gamma}$ 与先求解后取极限的奇异摄动边界校验。
4. **反常实验隐藏变量触发器与 Expressive 语义保真审计**：不再盲目按多数票将单篇冲突实验当作噪声丢弃，而是自动识别 Kondo 单调性反转、协同拐点涌现、零电阻跌落、临界指数漂移等 5 类结构化反常并提示缺失隐藏变量（支持 `--anomaly-policy promote_hidden_variable` 升格进核心基底）；对高阶 `LockedSpec.lean` 自动审计 `continuum_analytic_or_variational` vs `finite_algebraic_surrogate` 保真等级。
5. **竞争理论「判决性实验（Crucial Experiment）」Lean 4 分离定理自动编译**：对任意两个存活竞争机制，通过 `compile-crucial-experiment` 自动标定半饱和点并搜索最大化参数锥不变分离间隙的探测点 $x^* = \lambda^* x_{1/2}$，输出 $2\sigma / 5\sigma$ 所需测量精度，并在 Lean 4 内核中自动证明全参数正锥预测不相交定理 `crucial_experiment_disjoint`。

### 四大科研拓扑（自动路由）

1. **`atlas`（多现象增量图谱与跨区域统一模式）**：多篇跨单位论文并发对齐入库（`fcntl.flock` 排他锁）、零 Token 求解 Buckingham-$\Pi$ 无量纲群 + 反常隐藏变量触发器 + `<= 6KB` 包含格充分基、对称性/似然/MDL 联合锦标赛，以及带 **`1 + K` 分区域非空见证** 与 **主方程切片耦合锁** 的联合 Lean 4 证明。
2. **`hybrid`（图谱 + 跨学科结构借用融合模式）**：在 `<= 6KB` 充分基上触发去行话跨学科结构检索（自动注入 `c5` 量纲态射经验，引文封存入工作区外 `.vault/` 双盲保险箱）。
3. **`frontier`（单现象多探针 `Probe–Compose` 双盲模式）**：种子论文单向目标锁 + 多探针双环检索与 6 道零 Token `<= 8KB` 防火墙 + 双盲分诊 + 判决性实验分离定理 + 满射参数锥（`Function.Surjective paramProj`）与 `∃!` / `IsLocalMin` Lean 4 证明。
4. **`direct`（直接现象分诊模式）**：从文字描述的宏观现象、对称性量子数与实验基准数据直接启动双盲分诊与形式化验证。

### 实时监督口令速查

运行全程只读用户原稿，一切运行状态仅写入当前工作区 `discovery_runs/<slug>/`：

| 口令 | 主控智能体响应动作 |
| :--- | :--- |
| `进度` | 读取 `STATUS.md` 返回三行进度摘要 + 阶段/模型路由状态表 |
| `查看记忆` / `RSI状态` | 运行 `discovery_cli.py rsi-status` 巡检 9 个 TCB SHA-256 指纹、`c3`/`c5`/`c6` 规则胜率与已入库定理 |
| `物理审计 <提案JSON>` | 运行 `physics-audit` 检验 $(\mathcal{P},\mathcal{T},\mathrm{SO}(d),\mathrm{U}(1))$ 与 Onsager 倒易对称性、实验误差棒 BIC/Laplace/Fisher 可辨识性及 `LockedSpec` 连续/有限保真等级 |
| `判决实验 <P_A> <P_B>` | 运行 `compile-crucial-experiment` 自动合成并在 Lean 4 内核中证明两竞争机制的全参数锥可观测分离定理 `crucial_experiment_disjoint` |
| `异常升格` | 运行 `atlas-compile-basis --anomaly-policy promote_hidden_variable` 将违背多数共识的结构化物理反常升格为核心基底簇并提示隐藏变量 |
| `入库 <论文路径...>` | 用 Gemini 并行抽取新论文加锁合入 `phenomenon_atlas.jsonl` 并零成本刷新充分基 |
| `入库理论 <TheoryName>` | 运行 `commit-theory` 将获证机制原子归档至 `SciDiscovery` Lean 4 理论库并执行全库回归编译 |
| `查看图谱` | 展示总入库文献数、Buckingham-$\Pi$ 群、核心簇权重、包含格有向边与反常隐藏变量假说 |
| `调整覆盖率 <0.5~1.0>` | 记入 `DIRECTIVES.md`，调整 MDL 最小区域覆盖率阈值并重跑裁决 |
| `启动统一证明` / `并行证明` | 对当前图谱发起完整统一形式化闭环，或在 Stage 2 并行派生多个 Astra Prover 竞速攻关 |
| `加一条：<新约束>` / `停` / `继续` / `解封溯源` | 动态追加研究判据、暂停/恢复派单，或提前解封 `.vault/` 跨学科引文账本 |

---

## Repository Structure

```text
lean4-scientific-discovery-dsh/
├── dsh-preset-lean4-discovery/     # DSH Agent Preset bundle (@local/dsh-lean4-scientific-discovery v2.5.0)
│   ├── persona.md                  # Team Lead charter (v2.5.0-physics · Gemini Lead + Astra Prover)
│   ├── build.py                    # Compiles dynamic-{{REPO_ROOT}} cordis.patch.yml for DSH 0.3.0+
│   ├── cordis.patch.yml            # DSH Cordis overlay (Agent Teams defaultEnabled + 15m sandbox)
│   └── docs/                       # Preset detail page & SVG architecture diagram
├── engine/                         # Deterministic Python/SymPy/Lake gatekeepers & Harness² RSI
│   ├── discovery_cli.py            # 21-command stateless CLI driver for Agent Teams (v2.5.0-physics)
│   ├── physics_epistemic_engine.py # [TCB] Symmetry/Onsager, BIC/Fisher, IsLocalMin, anomalies & crucial experiments
│   ├── hybrid_spec_enhancer.py     # Tri-mode Stage 1.5 enhancer (Fast + Variational IsLocalMin + Expressive)
│   ├── lean4_spec_compiler.py      # [TCB] 0-token SymPy-to-Lean 4 specification compiler
│   ├── lean4_proof_gatekeeper.py   # [TCB] 4-gate SHA-256, 14-rule lexer & #print axioms auditor
│   ├── phenomenon_atlas_unifier.py # [TCB] Streaming Phenomenon Atlas, Buckingham-Pi, anomalies & hybrid MDL judge
│   ├── literature_boundary_firewall.py # [TCB] 6-gate <= 8KB double-blind firewall
│   ├── triage_gatekeeper.py        # [TCB] 7D SI + symmetry + likelihood precheck & Pareto decision gate
│   ├── harness2_rsi_manager.py     # Bounded Harness² RSI manager with 9-file SHA-256 TCB tripwire
│   ├── scientific_lean_harness.py  # Diagnostic parser & atomic SciDiscovery library committer
│   └── rsi_harness_tree/           # Bounded c3/c5/c6/c7 self-improving memory & helper scripts
├── examples/
│   ├── ofect_superconductivity_discovery/ # 40-theorem OFECT superconductivity unification & 6 de novo unreported materials
│   └── categorified_hall_effect/   # End-to-end frontier + Expressive-Track mathematical physics showcase
├── lean_workspace/                 # Persistent `SciDiscovery` Lean 4 + Mathlib4 theory library
│   └── SciDiscovery/
│       ├── Theories/               # 4 verified modules (Isotherm, ArrheniusFlow, CategoricalHall, MultimodalCoherence)
│       └── Regression/Suite.lean   # Immutable type-signature regression locks (9,053 Lake build jobs)
└── scripts/
    ├── setup.sh                    # One-command portable installer
    ├── bootstrap_astra_headless.sh # Isolated headless GPT-6.2-Astra profile bootstrapper
    └── dsh_astra_worker.sh         # Air-gapped headless Prover/Critic fallback runner
```

## License

Released under the [MIT License](LICENSE).
