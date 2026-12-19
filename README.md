# Lean 4 Scientific Discovery, Dual-Gear Physics/Life-Sciences Epistemic Engine & `SciDiscovery for Mac` (`v2.6.0-dual-gear`)

[![Version](https://img.shields.io/badge/version-2.6.0--dual--gear-1E6B4E)](dsh-preset-lean4-discovery/package.json)
[![Lean 4](https://img.shields.io/badge/Lean_4-Mathlib4_Verified_(5_Theories)-purple)](lean_workspace/lakefile.toml)
[![TCB Locked](https://img.shields.io/badge/Immutable_TCB-13_SHA--256_Gatekeepers-darkgreen)](engine/harness2_rsi_manager.py)
[![macOS Client](https://img.shields.io/badge/macOS_Native-SciDiscovery.app_(ARM64)-teal)](client/README.md)
[![DSH Preset](https://img.shields.io/badge/DeepSeek_Harness_0.3+-Agent_Preset_%26_Kanban-blue)](dsh-preset-lean4-discovery/cordis.patch.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **English** | [简体中文](#-简体中文说明lean-4-科学发现双栖寻题罗盘与快慢双挡自进化引擎-v260-dual-gear) | [📖 完整中文使用说明书 (`docs/使用说明书.md`)](docs/使用说明书.md)

An end-to-end **neuro-symbolic scientific discovery, experimental-physics & quantitative life-sciences problem compass, statistical-mechanics theory unification, crucial-experiment separation theorem compiler, zero-skip bilingual MathML lecture generator, and statement-locked Lean 4 + Mathlib4 autoformalization engine** — shipping both as a **native Apple Silicon macOS desktop app (`SciDiscovery for Mac`)** and as a **DeepSeek Harness (`dsh >= 0.2.2 / 0.3.0+`)** Agent Preset.

![SciDiscovery for Mac — Native W3C MathML Formulas & Bilingual Zero-Skip Expandable Derivation Lecture](client/screenshots/14-mathml-openquantum.png)

![Stage -1 Research Problem Compass for Quantitative Life Sciences & Experimental Physics](client/screenshots/11-compass-lifesciences-llps.png)

---

## What's New in `v2.6.0-dual-gear`

1. **Dual-Gear Epistemic Governance (`--gear explore | strict-release`) & 13-File Cryptographic TCB** (`engine/dual_gear_policy.py`)
   - **`explore` Gear (Default Agile Lab Pre-Experiment Mode)**: Fast iteration for small-sample wet-lab / condensed-matter pilot runs (`N < 12`), transparent sensitivity advisories on empirical error-bar estimation, and autonomous unattended Expressive specification synthesis.
   - **`strict-release` Gear (Publication & Library Archival Audit Mode)**: Byte-pinned **`ProofReceipt`** chain-of-custody (any 1-byte post-audit edit invalidates `commit-theory`), **4-Axis `Claim` Governance** (`formal` / `fidelity` / `empirical` / `novelty` via `claim-audit` blocking surrogate-to-continuum overclaiming), one-shot confirmation-split sealing, post-merge `#print axioms` re-verification, and dependency-graph **`impact-check`**.
   - **Anti-Streetlight Merit vs. Proving Separation & Tiered RSI Ledger**: Decouples scientific merit ranking from Lean 4 proof difficulty in `triage_gatekeeper.py`, enforces transactional `CrucialExperiment` verification before archival when $\ge 2$ rival mechanisms survive, and isolates `Harness²` RSI rule win-rates by model tier (`astra | luna | carbon_low`) with idempotent `attempt_outcome_ledger.json`.

2. **Stage -1 Experimental Physics & Life-Sciences Research Problem Compass (`compass-probe / audit / promote`)** (`engine/research_problem_compass.py`)
   - **4 Structural Fault-Line Operators** (replacing free-form topic brainstorming): *(i)* Crucial Orthogonal Perturbation Disambiguation, *(ii)* Neglected Anomaly Corner Rescue, *(iii)* Mean-Degenerate Fluctuation/Dynamics Symmetry Breaking, and *(iv)* Cross-System Dimensionless Data Collapse.
   - **Domain-Specific Reality Gates**: Multi-source literature fault-line & live scoop probing across **PubMed, EuropePMC, bioRxiv, arXiv, and OpenAlex**; SymPy proof of **ratiometric fold-change / fluorescence gain-factor ($\alpha_{\mathrm{gain}}$) cancellation**; laboratory instrument-constraint conflict detection; and correlated $(q_{\max}, x_{1/2})$ calibration error propagation for **$3\sigma$ biological/physical replicate SNR budgets**.
   - **"Eyes-Open Topic Selection, Eyes-Closed Solving"**: Renders a 3-tier Pareto board (**🏔️ Grand Challenge + 3-Step Decomposed MVP Ladder**, **🎯 Sweet-Spot Flagship**, **⚡ Tactical Quick-Win**) with Red-Team referee critique, then seals competing citations into `.vault/` (`0o600`) upon one-click handoff (`compass-promote`).

3. **Zero-Skip Bilingual (中文 + English) 3-Layer Expandable Derivation Lecture Compiler & Offline W3C MathML Typesetting** (`engine/derivation_pedagogy_compiler.py`)
   - **0-Token SymPy 5-Stage `sp.latex` Derivation**: Automatically derives and typesets 7D SI balance, denominator positivity (pole-free guard), $x \to 0^+$ onset scaling, $x \to +\infty$ plateau & $x_{1/2}$, and factored 1st/2nd derivatives & inflection roots.
   - **Line-by-Line Lean 4 Tactic Decompiler & Anti-Handwaving Auditor**: Translates opaque proof tactics (`field_simp`, `nlinarith`, `positivity`, `rw [div_lt_iff₀]`) into 3-layer expandable pedagogical cards (*Backbone Transition* $\to$ *Scratchpad Algebraic Substeps* $\to$ *Motivation / Domain Guard / Physical Intuition*) and rejects hand-waving phrases ("obviously", "trivially", "显然").
   - **100% Offline KaTeX-to-W3C-MathML Engine**: Bundled `client/static/vendor/katex.min.js` compiles multi-line `$$...$$`, `\begin{aligned}`, nested `\frac`/`\sqrt`, and mid-stream SSE formulas into native vector W3C `<math>` trees rendered via system `STIX Two Math` fonts with zero external CDN requests.

4. **`SciDiscovery for Mac` Native ARM64 Desktop Client & macOS Keychain 12-Provider Token Router** (`client/`)
   - Native Objective-C Cocoa + `WKWebView` macOS app (`client/macos/SciDiscoveryApp.m`, `./client/macos/build_mac_app.sh`) with unified traffic-light titlebar, menu-bar live token counter (`∀`), Finder drag-and-drop, native `NSSavePanel` (`⌘S`), and live SHA-256 hot-reload version badge (`刷新版本 ↻` / `⌘R`).
   - Hardware-encrypted **macOS Keychain (`org.scidiscovery.lean4-client`)** token router dispatching per-role calls across **Google Gemini, OpenAI/ChatGPT, DeepSeek (V3/R1), Anthropic Claude, OpenRouter, SiliconFlow, DashScope, Moonshot, Zhipu, local Ollama/vLLM, local DSH Astra CLI, and zero-API-key local `agy` Gemini 4 / Claude 5.5 subscription bridge**.

5. **5th Flagship Verified `SciDiscovery` Module: `OpenQuantumGeneralPhenomenonTheory.lean` (1,486 Lines, 73 Theorems, `0` `sorry`)**
   - Unifies non-equilibrium steady-state coherence & quantum Zeno crossover, 2-level GKSL/Lindblad density-matrix positivity & $T_2 < T_1$ decoherence inequality, Kraus operator-sum channels, Hilbert–Schmidt purity dissipation, exact trace-distance contraction & non-Markovian pseudomode revival, Wootters concurrence ESD, and **quantum detailed balance & Spohn irreversible entropy production ($\sigma \ge 0$)** — kernel-verified under `{propext, Classical.choice, Quot.sound}` and locked in `SciDiscovery/Regression/Suite.lean`.

---

## Core Physics-Epistemic Foundation (`v2.5.0-physics` Pillars)

- **Stage 0.0 Chaotic Experimental Data Curator (`curate-raw-data`)**: Read-only parsing of messy lab dumps (`.csv`/`.tsv`/`.dat`/`.txt`), 7D SI normalization, thermal-settling & ADC rail-clipping removal (`H -> O` effective physical window), Lagrange quadratic error-bar $\hat{\sigma}_y$ estimation, coercive hysteresis branch splitting, and EMI spike vs. genuine phase-transition preservation.
- **Symmetry Group Typing ($\mathcal{P}, \mathcal{T}, \mathrm{SO}(d), \mathrm{U}(1)$) & Onsager–Casimir Reciprocity Gate**: Enforces spatial parity, time-reversal, tensor rank, gauge charge, and $O(-\mathbf{B}, -\mathbf{M}) = \eta_{\mathrm{Ons}}\, O(\mathbf{B}, \mathbf{M})$.
- **Error-Bar Likelihood, BIC / Laplace $\ln Z$ & Fisher Identifiability**: Multi-start Levenberg–Marquardt fitting with exact Jacobi eigendecomposition of the log-parameter Fisher Information Matrix $I_F$.
- **Variational Landau–Ginzburg Phase-Transition Track (`IsLocalMin`) & Essential Singularities**: Unlocks $\mathbb{Z}_2$ spontaneous symmetry breaking ($y_1 \neq y_2$) and Arrhenius/Kondo/WKB $e^{-C/x^\gamma}$ flat onsets.
- **Formal Lean 4 Crucial-Experiment Separation Theorems (`compile-crucial-experiment`)**: Auto-discovers scale-free probe multipliers $\lambda^*$ with joint $(q_{\max}, x_{1/2})$ calibration uncertainty propagation and kernel-proves `crucial_experiment_disjoint`.

![Architecture Overview](dsh-preset-lean4-discovery/docs/preview.svg)

---

## Featured Case Studies & Verified `SciDiscovery` Theory Library

1. **Observation-Fibered Two-Scale Emergent Coherence Theory (OFECT): 40 Lean 4 Theorems, Unconventional Superconductivity Unification & De Novo Discovery of 6 Unreported Superconductors**
   - Walkthrough (EN/中文): [`examples/ofect_superconductivity_discovery/README.md`](examples/ofect_superconductivity_discovery/README.md)
   - 4 Zero-`sorry` Lean 4 + Mathlib4 Modules (`3,136` lines, `40` theorems): [`ObservationFiberedTransitionTheory.lean`](examples/ofect_superconductivity_discovery/lean/ObservationFiberedTransitionTheory.lean) · [`OFECTAdvancedExtensions.lean`](examples/ofect_superconductivity_discovery/lean/OFECTAdvancedExtensions.lean) · [`OFECT_S6_FluxoidAndVortexMatter.lean`](examples/ofect_superconductivity_discovery/lean/OFECT_S6_FluxoidAndVortexMatter.lean) · [`OFECT_MaterialPredictions.lean`](examples/ofect_superconductivity_discovery/lean/OFECT_MaterialPredictions.lean)
   - 5 Standalone Vector PDF Monographs: [`OFECT-S6-Experimental-and-Mathematical-Exploration.pdf`](examples/ofect_superconductivity_discovery/papers/OFECT-S6-Experimental-and-Mathematical-Exploration.pdf) · [`OFECT-De-Novo-Unreported-Superconductors.pdf`](examples/ofect_superconductivity_discovery/papers/OFECT-De-Novo-Unreported-Superconductors.pdf) · [`OFECT-Superconducting-Material-Predictions.pdf`](examples/ofect_superconductivity_discovery/papers/OFECT-Superconducting-Material-Predictions.pdf) · [`OFECT-v2-Deep-Mathematics-and-Superconductivity-Frontiers.pdf`](examples/ofect_superconductivity_discovery/papers/OFECT-v2-Deep-Mathematics-and-Superconductivity-Frontiers.pdf) · [`Abstract-Mathematical-Formulation.pdf`](examples/ofect_superconductivity_discovery/papers/Abstract-Mathematical-Formulation.pdf)
   - Brillouin-Zone Bloch + Fubini–Study Quantum-Metric De Novo Discovery (`0` prior arXiv/OpenAlex hits) & 35-Superconductor Retrodiction / 5-Regime Blind-Spot Audit: [`discover_unreported_superconductors.py`](examples/ofect_superconductivity_discovery/scripts/discover_unreported_superconductors.py) · [`benchmark_discovered_superconductors.py`](examples/ofect_superconductivity_discovery/scripts/benchmark_discovered_superconductors.py)
2. **`OpenQuantumGeneralPhenomenonTheory.lean` (1,486 lines · 73 theorems/lemmas · `0` `sorry`)**: Non-equilibrium steady-state coherence, quantum Zeno crossover, GKSL/Lindblad $T_2 < T_1$ bound, trace-distance revival, and Spohn irreversible entropy production — [`lean_workspace/SciDiscovery/Theories/OpenQuantumGeneralPhenomenonTheory.lean`](lean_workspace/SciDiscovery/Theories/OpenQuantumGeneralPhenomenonTheory.lean)
3. **`MultimodalCoherenceTransitionTheory.lean` (1,109 lines · 6 flagship theorems · `0` `sorry`)**: 4-regime superconducting coherence transition, percolation lattice & flux-pinning non-commutativity — [`lean_workspace/SciDiscovery/Theories/MultimodalCoherenceTransitionTheory.lean`](lean_workspace/SciDiscovery/Theories/MultimodalCoherenceTransitionTheory.lean)
4. **Expanded Categorical Hierarchy & Minimal Observable Quotients of Finite-Temperature Hall Response (`CategoricalHallMinimalQuotient.lean`, 542 lines + 4-page monograph)**: [`examples/categorified_hall_effect/README.md`](examples/categorified_hall_effect/README.md) · [`Expanded-Categorical-Hall.pdf`](examples/categorified_hall_effect/paper/Expanded-Categorical-Hall.pdf) · [`lean_workspace/SciDiscovery/Theories/CategoricalHallMinimalQuotient.lean`](lean_workspace/SciDiscovery/Theories/CategoricalHallMinimalQuotient.lean)
5. **`UnifiedKineticArrheniusFlow.lean` (9 theorems) & `TwoStateBlockingIsotherm.lean` (3 theorems)**: [`lean_workspace/SciDiscovery/Theories/UnifiedKineticArrheniusFlow.lean`](lean_workspace/SciDiscovery/Theories/UnifiedKineticArrheniusFlow.lean) · [`lean_workspace/SciDiscovery/Theories/TwoStateBlockingIsotherm.lean`](lean_workspace/SciDiscovery/Theories/TwoStateBlockingIsotherm.lean)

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

### 2. Launch `SciDiscovery for Mac` OR Enable in DeepSeek Harness (`0.3.0+`)

- **Option A — Native macOS Desktop App (`SciDiscovery for Mac`) & Web Client**:
  ```bash
  # Build signed dist/SciDiscovery.app & dist/SciDiscovery-2.6.0-macOS-arm64.dmg (or download from GitHub Releases)
  ./client/macos/build_mac_app.sh
  open dist/SciDiscovery.app

  # Or launch the local Web client directly on http://127.0.0.1:8788
  ./start_client.command
  ```
- **Option B — DeepSeek Harness Native Agent Preset (`0.3.0+`)**:
  1. Open **DeepSeek Harness** $\to$ **Plugins** $\to$ **Add plugin**, and select `./dsh-preset-lean4-discovery`.
  2. Start a **New Session**, open **Agent Preset (`Agent 预设`)**, and select **「Lean 4 科学发现与自进化理论引擎 (v2.6.0 · Gemini 主控 + Astra 证明)」**.

### 3. Run the Full 18-Suite Verification & `SciDiscovery` Regression Harness

```bash
PY=./.venv/bin/python
$PY tests/test_dual_gear_upgrade.py
$PY engine/discovery_cli.py preflight
$PY engine/discovery_cli.py rsi-status
$PY engine/dual_gear_policy.py --self-test
$PY engine/research_problem_compass.py --self-test
$PY engine/derivation_pedagogy_compiler.py --self-test
$PY engine/experimental_data_curator.py --self-test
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

## 简体中文说明（Lean 4 科学发现、双栖寻题罗盘与快慢双挡自进化引擎 `v2.6.0-dual-gear`）

> 📖 **完整操作手册**：详见 [`docs/使用说明书.md`](docs/使用说明书.md)（涵盖桌面客户端、快慢双挡选择、六大实战科研工作流、DSH 监督口令与 28 个 CLI 子命令全表）。

本项目提供一套面向 **实验物理、生命科学/生物物理、理论物理与应用数学** 的端到端神经符号科学发现系统，同时支持 **`SciDiscovery for Mac` 原生桌面客户端** 与 **DeepSeek Harness (`dsh >= 0.2.2 / 0.3.0+`) 智能体预设**。

### `v2.6.0-dual-gear` 五大核心升级

1. **快慢双挡认识论治理（`--gear explore | strict-release`）与 13 项 SHA-256 TCB 铁壁**：
   - **`⚡ 探索挡（explore，默认）`**：面向实验室小样本预实验敏捷迭代，保留误差棒敏感性透明提示与高阶规格全自动无人值守合成；
   - **`🛡️ 发刊审计挡（strict-release）`**：开启绑定源码字节摘要的 **`ProofReceipt` 入库凭证**（审计后改 1 字节即拦截）、**4 轴 `Claim` 防夸大措辞门禁（`claim-audit`）**、确认集单次焚毁隔离、合并后公理复验与依赖图 **`impact-check`**；
   - **科学价值与证明难度解耦 + 按模型分桶 RSI 账本**：防止因“高阶机制难证”而退化为只挑简单有理分式的路灯效应；多机制存活时强制验证 `CrucialExperiment` 后才允许入库。
2. **Stage -1 实验物理与生命科学双栖「课题探索罗盘 (`Compass`)」**：
   - 联查 **PubMed / EuropePMC / bioRxiv / arXiv / OpenAlex** 真实文献断层，沿 4 类高产断层算子（判决性正交扰动消歧、反常角落抢救、均值简并·涨落/动态破缺、跨体系无量纲坍缩）挖掘候选课题；
   - 内置 **生命科学比率荧光/Fold-Change 仪器增益 $\alpha_{\mathrm{gain}}$ 抵消 SymPy 证明**、实验室可用仪器约束拦截与 $(q_{\max}, x_{1/2})$ 联合校准误差下的 **$3\sigma$ 重复次数信噪比预算门禁**；
   - 输出「🏔️ 领域圣杯 + 三阶 MVP 降维阶梯 / 🎯 旗舰推荐课题 / ⚡ 快速突破口」，一键将竞争引文封存入 `.vault/` 实现**「开眼选题、闭眼解题」**。
3. **零跳步中英双语三层可展开演算讲义与 100% 离线 W3C MathML 矢量公式引擎**：
   - SymPy 零 Token 完成五步标准 LaTeX 符号推导 + Lean 4 黑箱战术逐行反编译为「主干变形 · 可展开草稿纸 · 动机/定义域护栏/物理图像」，内置离线 `katex.min.js` 原生输出 W3C `<math>` 矢量公式排版。
4. **`SciDiscovery for Mac` 原生桌面客户端与 macOS 钥匙串 12 通道 Token 路由器**：
   - Claude Desktop 沉浸式无边框森林翡翠绿界面，支持 macOS 状态栏 Token 计数、文件拖拽导入、实时版本热重载徽标（`刷新版本 ↻`）、**本机已登录 `agy` Gemini 4 / Claude 5.5 免 API Key 直通** 及 macOS 系统钥匙串硬件加密保存外部 API Key。
5. **第五大已入库无 `sorry` 旗舰理论模块 `OpenQuantumGeneralPhenomenonTheory.lean`（1,486 行 · 73 条定理/引理）**：
   - 形式化统一开放量子系统非平衡稳态相干度、量子芝诺翻转、GKSL/Lindblad 密度矩阵正定性与 $T_2 < T_1$ 退相干不等式、迹距离收缩与赝模非马尔可夫回流、以及量子细致平衡与 Spohn 不可逆熵产生非负定理（$\sigma \ge 0$）。

---

## Repository Structure

```text
lean4-scientific-discovery-dsh/
├── client/                         # SciDiscovery for Mac native desktop & Web client (v2.6.0)
│   ├── server.py                   # Chunked-SSE backend bridging 0-token TCB gates & LLM router
│   ├── llm_router.py               # macOS Keychain-backed 12-provider heterogeneous Token Router
│   ├── static/                     # Claude-Green UI + offline KaTeX-to-W3C-MathML formula engine
│   └── macos/                      # Native Objective-C Cocoa + WKWebView app & .dmg builder
├── docs/
│   └── 使用说明书.md                 # Comprehensive Chinese user manual (workflows, CLI & shortcuts)
├── dsh-preset-lean4-discovery/     # DSH Agent Preset bundle (@local/dsh-lean4-scientific-discovery v2.6.0)
│   ├── persona.md                  # Team Lead charter (v2.6.0-dual-gear · Gemini Lead + Astra Prover)
│   ├── build.py                    # Compiles dynamic-{{REPO_ROOT}} cordis.patch.yml for DSH 0.3.0+
│   └── cordis.patch.yml            # DSH Cordis overlay (Agent Teams defaultEnabled + 15m sandbox)
├── engine/                         # Deterministic Python/SymPy/Lake gatekeepers & Harness² RSI
│   ├── discovery_cli.py            # 28-command stateless CLI driver for Agent Teams & scripts
│   ├── dual_gear_policy.py         # [TCB] Dual-Gear (explore/strict-release), ProofReceipt & 4-axis Claim gate
│   ├── research_problem_compass.py # [TCB] Stage -1 Experimental Physics & Life-Sciences Problem Compass
│   ├── derivation_pedagogy_compiler.py # [TCB] Zero-skip bilingual expandable derivation & Lean 4 decompiler
│   ├── experimental_data_curator.py # [TCB] Stage 0.0 pre-seed messy data curator & H/O window extractor
│   ├── physics_epistemic_engine.py # [TCB] Symmetry/Onsager, BIC/Fisher, IsLocalMin, anomalies & crucial experiments
│   ├── lean4_spec_compiler.py      # [TCB] 0-token SymPy-to-Lean 4 specification compiler
│   ├── lean4_proof_gatekeeper.py   # [TCB] 4-gate SHA-256, 14-rule lexer & multi-line #print axioms auditor
│   ├── phenomenon_atlas_unifier.py # [TCB] Streaming Phenomenon Atlas, Buckingham-Pi & hybrid MDL judge
│   ├── literature_boundary_firewall.py # [TCB] 6-gate <= 8KB double-blind firewall
│   ├── triage_gatekeeper.py        # [TCB] 7D SI + symmetry + likelihood precheck & anti-streetlight decision gate
│   ├── harness2_rsi_manager.py     # Tiered Harness² RSI manager with 13-file SHA-256 TCB tripwire
│   ├── scientific_lean_harness.py  # Diagnostic parser & atomic SciDiscovery library committer
│   └── rsi_harness_tree/           # Bounded c3/c5/c6/c7 self-improving memory & helper scripts
├── examples/
│   ├── ofect_superconductivity_discovery/ # 40-theorem OFECT superconductivity unification & 6 de novo unreported materials
│   └── categorified_hall_effect/   # End-to-end frontier + Expressive-Track mathematical physics showcase
├── lean_workspace/                 # Persistent `SciDiscovery` Lean 4 + Mathlib4 theory library
│   └── SciDiscovery/
│       ├── Theories/               # 5 verified modules (OpenQuantum, MultimodalCoherence, CategoricalHall, Arrhenius, Isotherm)
│       └── Regression/Suite.lean   # Immutable type-signature regression locks
├── scripts/                        # One-command installer & headless Astra prover runner
├── start_client.command            # Double-click launcher for local Web client (127.0.0.1:8788)
└── tests/
    └── test_dual_gear_upgrade.py   # End-to-end acceptance suite for Dual-Gear, TCB, ProofReceipt & Claim gates
```

## License

Released under the [MIT License](LICENSE).
