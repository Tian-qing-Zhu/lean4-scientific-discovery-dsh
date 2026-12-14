# Lean 4 Scientific Discovery, Theory Unification & Harness²-RSI Engine (`v2.4.0-hybrid`)

[![Version](https://img.shields.io/badge/version-2.4.0--hybrid-blue)](dsh-preset-lean4-discovery/package.json)
[![Lean 4](https://img.shields.io/badge/Lean_4-Mathlib4_Verified-purple)](lean_workspace/lakefile.toml)
[![DSH Preset](https://img.shields.io/badge/DeepSeek_Harness-Agent_Teams_Kanban-teal)](dsh-preset-lean4-discovery/cordis.patch.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **English** | [简体中文](#-中文说明lean-4-科学发现与自进化统一理论引擎)

An end-to-end **neuro-symbolic scientific discovery, multi-phenomenon theory unification, and statement-locked Lean 4 + Mathlib4 autoformalization engine** built as a native **DeepSeek Harness (`dsh`)** Agent Preset with live **Agent Teams Kanban** orchestration and heterogeneous multi-model routing (**Gemini 4 Lead + GPT-6.2-Astra Prover**).

![Architecture Overview](dsh-preset-lean4-discovery/docs/preview.svg)

---

## Key Capabilities

1. **Stage -1: Persistent Multi-Phenomenon Atlas & MDL Theory Unification** (`engine/phenomenon_atlas_unifier.py`)
   - **Lock-Free Map-Reduce Literature Ingestion**: Parallel `atlas-extractor` subagents normalize heterogeneous papers and units (`Pa` / `kPa` / `bar`) in $O(1)$ isolated context into staged JSON records, merged via `fcntl.flock` into an append-only `phenomenon_atlas.jsonl`.
   - **Zero-Token `<= 6 KB` Sufficient Basis Compiler**: Computes exact rational nullspaces of the $7 \times M$ SI dimension matrix to extract **Buckingham-$\Pi$ dimensionless groups**, builds a 4-relation Subsumption Lattice DAG, and quarantines isolated measurement artifacts contradicting high-weight consensus.
   - **Anti-Patchwork Specialization Closure & Occam MDL Tournament**: Blocks piecewise/indicator function stitching (`Piecewise`, `Heaviside`, `ITE`), symbolically verifies specialization closure across regimes in SymPy, and ranks candidate master equations by `UnificationGain`.

2. **Stage 0 & Stage 1: Air-Gapped `<= 8 KB` Literature Firewall & Double-Blind Triage** (`engine/literature_boundary_firewall.py`, `engine/triage_gatekeeper.py`)
   - **6-Gate Zero-Token Compression Boundary**: Enforces SHA-256 target locking (`0o444`), 7D SI dimensional balance, numerical non-vacuity witnesses, scale-invariant clone quotienting, and off-workspace `.vault/` citation sealing before `blind-critic` evaluation.
   - **Verifier-Guided Multi-Probe `Probe–Compose`**: Pools surviving mechanisms across $1\text{–}4$ parallel literature search probes purely by deterministic Gate 0–5 yield (zero subjective LLM judge calls).

3. **Stage 1.5: Dual-Mode Specification Auto-Compiler & Anti-Cheat Locks** (`engine/lean4_spec_compiler.py`, `engine/hybrid_spec_enhancer.py`)
   - **Fast-Track (`0` LLM Tokens)**: Deterministically compiles single-phenomenon and multi-regime SymPy ASTs into read-only `LockedSpec.lean` (`0o444`), enforcing:
     * **`Function.Surjective paramProj`** onto the universal physical parameter cone `(0, \infty)^k` (preventing degenerate single-point proofs such as $k_a = 1$);
     * **Multi-Regime `LockedMasterPostulate` Slice Coupling** (preventing unrelated per-regime patchwork functions in `MasterObservable`);
     * **Fractional Power-Law Onset (`Real.rpow`) & Second-Order Curvature / S-Curve Inflection Witnesses**.
   - **Expressive-Track (Automatic Higher-Order Fallback)**: Automatically escalates variational free-energy functionals (`IsMinOn`), differential flows (`HasDerivAt`), matrix/spectral, or measure-theoretic models to an `xhigh`-effort spec formalizer while still enforcing `Function.Surjective` parameter non-degeneracy and `1 + K` per-regime `Nonempty` subtype obligations.

4. **Stage 2: 4-Gate `#print axioms` Kernel Audit, Bounded `Harness²` RSI & `SciDiscovery` Regression Library** (`engine/lean4_proof_gatekeeper.py`, `engine/harness2_rsi_manager.py`, `engine/scientific_lean_harness.py`)
   - **Out-of-Band Nonce-Pinned Audit**: Scans against 14 metaprogramming/exploit vectors (`sorry`, `axiom`, `native_decide`, `@[extern]`, `#eval`, macros) and verifies transitive `#print axioms` (`{propext, Classical.choice, Quot.sound}`) across carrier witnesses, $K$ regime witnesses, and the main theorem.
   - **Cryptographically Guarded `Harness²` Self-Improvement (`rsi_harness_tree/`)**:
     * `c3` (`<= 2 KB`): Empirical win-rate Mathlib pitfalls with automatic quarantine (`win_rate < 0.25` after $\ge 3$ retrievals) + reusable lemma index;
     * `c5` (`<= 2 KB`): Stage 0 dimensional-morphism & double-blind hygiene memory;
     * `c6` (`0` idle tokens): AST-triggered `SKILL.md` proof blueprints (`nhdsWithin`, `Filter.atTop`, `Real.exp`) + post-repair `(Fail -> Pass)` behavioral contrast reflection;
     * `c7` (`0` LLM tokens): Exact SymPy polynomial-division synthesizer emitting `div_mul_cancel₀` + `linear_combination` clearing tactics;
     * **Immutable SHA-256 TCB Guard & Epistemic Neutrality Scanner**: Prevents RSI from tampering with any of the 8 core gatekeepers/schemas or encoding physical hypothesis bias ("streetlight lock-in").
   - **Atomic `SciDiscovery` Library Commits (`lean_workspace/`)**: Merges verified theories into `SciDiscovery/Theories/<Name>.lean`, appends an immutable type-signature lock to `SciDiscovery/Regression/Suite.lean`, runs full `lake build` with atomic rollback on regression, and indexes proved `lemma`s for cross-session reuse.

---

## Featured Case Study: Expanded Categorical Hierarchy & Minimal Observable Quotients of Finite-Temperature Hall Response (`frontier` + `Expressive-Track`)

Beyond the Fast-Track kinetic/isotherm benchmarks (`TwoStateBlockingIsotherm.lean` and `UnifiedKineticArrheniusFlow.lean`), this repository ships a complete end-to-end **`v2.4.0-hybrid` (`frontier` + `Expressive-Track`) mathematical physics case study** spanning **33 `HTTP 200`-verified primary papers across six mathematical frameworks**, a **$64 \times 64$ Brillouin-mesh 95-metric matrix verification suite**, a **4-page typeset monograph**, and a **542-line, `sorry`-free Mathlib4 formalization**:

- **Case Study Walkthrough (English & 中文)**: [`examples/categorified_hall_effect/README.md`](examples/categorified_hall_effect/README.md)
- **Full Chinese Discovery & Verification Report**: [`examples/categorified_hall_effect/DISCOVERY_REPORT_ZH.md`](examples/categorified_hall_effect/DISCOVERY_REPORT_ZH.md)
- **4-Page Typeset Monograph (PDF & LaTeX)**: [`examples/categorified_hall_effect/paper/Expanded-Categorical-Hall.pdf`](examples/categorified_hall_effect/paper/Expanded-Categorical-Hall.pdf) · [`Expanded-Categorical-Hall.tex`](examples/categorified_hall_effect/paper/Expanded-Categorical-Hall.tex)
- **92 KB Six-Framework Mathematical Monograph & 33-Source Bibliography**: [`examples/categorified_hall_effect/structures/six_frameworks_analysis.md`](examples/categorified_hall_effect/structures/six_frameworks_analysis.md) · [`verified_bibliography.md`](examples/categorified_hall_effect/structures/verified_bibliography.md)
- **$64 \times 64$ Brillouin-Mesh Matrix Verification Suite (95/95 Passed)**: [`examples/categorified_hall_effect/checks/README.md`](examples/categorified_hall_effect/checks/README.md) · [`structural_checks.py`](examples/categorified_hall_effect/checks/structural_checks.py)
- **Verified Lean 4 + Mathlib4 Module & Pipeline Audit Contracts**: [`lean_workspace/SciDiscovery/Theories/CategoricalHallMinimalQuotient.lean`](lean_workspace/SciDiscovery/Theories/CategoricalHallMinimalQuotient.lean) · [`examples/categorified_hall_effect/pipeline_artifacts/`](examples/categorified_hall_effect/pipeline_artifacts/)

Across six monoidal categories ($\mathsf{CovSys}_B \to \mathsf{Jet}^2\mathsf{Hall}_{\mathcal{A}}$, $\mathsf{C^*Dyn}_{\mathrm{KMS},\nabla}$ vs $\mathsf{C^*Morita}$, $\mathsf{Bord}_3^{\mathrm{Spin}^c}$ vs $\mathsf{Bord}_{3,\mathrm{geom}}^{U(1)}$ & $\widehat{H}^4$, $\mathsf{UMTC}_{U(1)}^\times \to \mathsf{UMTC} \to \mathcal{W}$, CPTP channels & Uhlmann mixed-state holonomy, and signed spectral measures), the case study establishes five exact structural obstructions and two **Universal Minimal Faithful Observable Quotient** theorems, and machine-verifies five coupled pillars under `Function.Surjective paramProj` and `#print axioms` (`{propext, Classical.choice, Quot.sound}`):
1. **Grand-Canonical Two-Band Marginal Balance & Particle–Hole Fugacity Duality** ($z_m \mapsto z_m^{-1}$ invariance, constructive `∃!` steady state, linear onset slope $\frac{2 z_m}{(1+z_m)^2}$, and detuning suppression $Y(x) < \frac{x}{2+x}$ across $(\beta, z_m) \in (0, \infty)^2$);
2. **Categorified Multi-Layer Stacking Monoid Character (`Multiset Layer →+ ℝ`) & Tier-1 / Tier-2 No-Go Quotient Obstructions** (proving finite-temperature Hall response cannot factor through bare Chern multisets `Multiset ℤ → ℝ` nor through the midgap thermal functor `ℝ → ℝ`, witnessed by exact rational detuning separation $\tfrac{5}{9}$ vs $\tfrac{684}{1265}$, gap $\tfrac{169}{11385} \neq 0$);
3. **Non-Abelian $U(2)$ Ehresmann Probe Connection Covariance (`Matrix (Fin 2) (Fin 2) ℂ`)** ($D_A H' = W\,dH\,W^\dagger$ canceling the $-98.76\%$ naive frame-change commutator defect $[A, H'] \neq 0$ to $3.89 \times 10^{-16}$);
4. **KMS Non-Idempotency Defect & Mixed-State Uhlmann Holonomy Exclusion** (cubic cyclic-cocycle discrepancy $\tfrac{7}{27} \neq \tfrac{1}{3}$ and quadratic-vs-linear high-temperature onset separation `uhl(x)/x -> 0`);
5. **Universal Minimal Quotient Injectivity via `Polynomial ℝ` (`stieltjes_injective` & `fermi_sweep_injective`)** (proving frequency-regulator Stieltjes sweeps and single-temperature chemical-potential Fermi sweeps uniquely reconstruct finite signed transition-gap and band-curvature measures, forming an exact closed Středa–Xiao–Niu 1-form $\mathrm{d}M_{z,\mathrm{berry}}$).

---

## Hybrid Multi-Model Architecture (Gemini 4 Lead + GPT-6.2-Astra Prover)

| Pipeline Stage & Role | Target Model | Rationale |
| :--- | :--- | :--- |
| **Team Lead** + `registry-architect` + parallel `atlas-extractor` + `seed-anchor` + multi-probe `lit-search` | **Gemini 4** (Main Session + Native Subagents) | 1M-token context, native multimodal PDF/figure reading, high-concurrency extraction, and live Agent Teams Kanban orchestration without burning prover quota |
| `master-unifier` + `sketch-proposer` + `blind-critic` + Expressive `spec-formalizer` | **GPT-6.2-Astra** (`high` / `xhigh`) | Deep symbolic master-equation synthesis, air-gapped double-blind critique, and higher-order Mathlib4 operator modeling |
| `lean4-prover` + `unified-lean4-prover` | **GPT-6.2-Astra** (`max` / `xhigh`) | Interactive Mathlib4 compilation, constructive steady-state uniqueness (`∃!`), and multi-regime joint theorem proving (via bridged DSH `subagent` with automatic headless `run-astra-worker` fallback) |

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

### 2. Enable in DeepSeek Harness Desktop

1. Open **DeepSeek Harness** $\to$ **Plugins** $\to$ **Add plugin**, and select `./dsh-preset-lean4-discovery` (its `cordis.patch.yml` resolves the repository root dynamically at load time—zero manual path editing required).
2. Start a **New Session**, select Preset **「Lean4 科学发现」**, and choose **`Gemini 4`** (for hybrid Gemini-Lead + Astra-Prover routing) or **`GPT-6.2-Astra`**.

### 3. Run the 10-Suite Verification Harness

```bash
PY=./.venv/bin/python
$PY engine/discovery_cli.py preflight
$PY engine/discovery_cli.py rsi-status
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

## 简体中文说明（Lean 4 科学发现与自进化统一理论引擎）

本项目面向 **DeepSeek Harness (`dsh`)** 提供一套开箱即用的 **神经符号科学发现、跨论文多现象图谱统一（MDL）与陈述锁定 Lean 4 + Mathlib4 自动形式化引擎（`v2.4.0-hybrid`）**，默认自动开启 **Agent Teams 原生实时看板**。

### 四大科研拓扑（自动路由）

1. **`atlas`（多现象增量图谱与跨区域统一模式）**：支持多篇跨单位论文并发对齐入库（`fcntl.flock` 排他锁）、零 Token 求解 Buckingham-$\Pi$ 无量纲群与 `<= 6KB` 包含格充分基、反分段拼凑 MDL `UnificationGain` 锦标赛，以及带 **`1 + K` 分区域非空见证** 与 **主方程切片耦合锁** 的联合 Lean 4 证明。
2. **`hybrid`（图谱 + 跨学科结构借用融合模式）**：在 `<= 6KB` 充分基上触发去行话跨学科结构检索（自动注入 `c5` 量纲态射经验，引文封存入工作区外 `.vault/` 双盲保险箱）。
3. **`frontier`（单现象多探针 `Probe–Compose` 双盲模式）**：种子论文单向目标锁 + 多探针双环检索与 6 道零 Token `<= 8KB` 防火墙 + 双盲分诊 + 稳态唯一性（`∃!`）与全参数锥满射（`Function.Surjective paramProj`）Lean 4 证明。
4. **`direct`（直接现象分诊模式）**：从文字描述的宏观现象与渐近边界极限直接启动双盲分诊与形式化验证。

### 高阶形式化旗舰案例：有限温量子霍尔响应的六大数学范畴、五大阻碍与泛极小可观测商（`frontier` + `Expressive-Track`）

除单现象等温线（`TwoStateBlockingIsotherm.lean`）与 13 篇论文跨区域阿伦尼乌斯动力学统一（`UnifiedKineticArrheniusFlow.lean`）外，仓库完整收录了由 **`v2.4.0-hybrid`（`frontier` 多探针双盲模式 + `Expressive-Track` 高阶命题锁定轨道）** 端到端完成的数学物理科学发现与形式化案例：

- **案例完整中英双语导读**：[`examples/categorified_hall_effect/README.md`](examples/categorified_hall_effect/README.md)
- **中文科学发现与形式化验证总报告**：[`examples/categorified_hall_effect/DISCOVERY_REPORT_ZH.md`](examples/categorified_hall_effect/DISCOVERY_REPORT_ZH.md)
- **4 页独立矢量排版数学专论（PDF & LaTeX）**：[`examples/categorified_hall_effect/paper/Expanded-Categorical-Hall.pdf`](examples/categorified_hall_effect/paper/Expanded-Categorical-Hall.pdf) · [`Expanded-Categorical-Hall.tex`](examples/categorified_hall_effect/paper/Expanded-Categorical-Hall.tex)
- **92 KB 六大数学框架深度专论与 33 篇 `HTTP 200` 核验文献台账**：[`examples/categorified_hall_effect/structures/six_frameworks_analysis.md`](examples/categorified_hall_effect/structures/six_frameworks_analysis.md) · [`verified_bibliography.md`](examples/categorified_hall_effect/structures/verified_bibliography.md)
- **$64 \times 64$ 布里渊网格 95 项矩阵不变量数值检验套件**：[`examples/categorified_hall_effect/checks/README.md`](examples/categorified_hall_effect/checks/README.md) · [`structural_checks.py`](examples/categorified_hall_effect/checks/structural_checks.py)
- **542 行零 `sorry` Lean 4 + Mathlib4 理论模块与分阶段门禁契约**：[`lean_workspace/SciDiscovery/Theories/CategoricalHallMinimalQuotient.lean`](lean_workspace/SciDiscovery/Theories/CategoricalHallMinimalQuotient.lean) · [`examples/categorified_hall_effect/pipeline_artifacts/`](examples/categorified_hall_effect/pipeline_artifacts/)

该案例对算子代数/非交换几何（KMS 态与循环上同调）、可逆场论与微分上同调、高阶拓扑序编织范畴（$\mathsf{UMTC}$ / Witt 群 / $\mathsf{UMTC}_{U(1)}^\times$）、Ehresmann 协变探针 2-喷流、开放通道与混合态 Uhlmann 主丛、以及有符号谱测度商等六大数学结构进行了严格比较函子分析，并在全参数正锥满射锁（`Function.Surjective paramProj`）与纯标准公理（`propext`, `Classical.choice`, `Quot.sound`）下联合证毕五大支柱：巨正则双能带平衡与逸度对偶、层叠加法幺半群特征标（`Multiset Layer →+ ℝ`）与二级失谐分裂 No-Go 定理（$\tfrac{5}{9} \neq \tfrac{684}{1265}$）、$2 \times 2$ 复矩阵 Ehresmann 联络规范协变性、KMS 非幂等缺陷与 Uhlmann 高阶起始排除，以及基于 `Polynomial ℝ` 的 Stieltjes 频域与单温 Fermi 化学势扫描泛极小可观测商唯一重构定理。

### 实时监督口令速查

运行全程只读用户原稿，一切运行状态仅写入当前工作区 `discovery_runs/<slug>/`：

| 口令 | 主控智能体响应动作 |
| :--- | :--- |
| `进度` | 读取 `STATUS.md` 返回三行进度摘要 + 阶段/模型路由状态表 |
| `查看记忆` / `RSI状态` | 运行 `discovery_cli.py rsi-status` 巡检 8 个 TCB SHA-256 指纹、`c3`/`c5`/`c6` 规则胜率与已入库定理 |
| `入库 <论文路径...>` | 用 Gemini 并行抽取新论文加锁合入 `phenomenon_atlas.jsonl` 并零成本刷新充分基 |
| `入库理论 <TheoryName>` | 运行 `commit-theory` 将获证机制原子归档至 `SciDiscovery` Lean 4 理论库并执行全库回归编译 |
| `查看图谱` | 展示总入库文献数、Buckingham-$\Pi$ 群、核心簇权重、包含格有向边与被隔离实验异常 |
| `调整覆盖率 <0.5~1.0>` | 记入 `DIRECTIVES.md`，调整 MDL 最小区域覆盖率阈值并重跑裁决 |
| `启动统一证明` / `并行证明` | 对当前图谱发起完整统一形式化闭环，或在 Stage 2 并行派生多个 Astra Prover 竞速攻关 |
| `加一条：<新约束>` / `停` / `继续` / `解封溯源` | 动态追加研究判据、暂停/恢复派单，或提前解封 `.vault/` 跨学科引文账本 |

---

## Repository Structure

```text
lean4-scientific-discovery-dsh/
├── dsh-preset-lean4-discovery/     # DSH Agent Preset bundle (@local/dsh-lean4-scientific-discovery)
│   ├── persona.md                  # Team Lead charter (Gemini Lead + Astra Prover + Agent Teams)
│   ├── build.py                    # Compiles dynamic-{{REPO_ROOT}} cordis.patch.yml
│   ├── cordis.patch.yml            # DSH Cordis overlay (Agent Teams defaultEnabled + 15m sandbox)
│   └── docs/                       # Preset detail page & SVG architecture diagram
├── engine/                         # Deterministic Python/SymPy/Lake gatekeepers & Harness² RSI
│   ├── discovery_cli.py            # 19-command stateless CLI driver for Agent Teams
│   ├── hybrid_spec_enhancer.py     # Dual-mode Stage 1.5 enhancer (Master coupling + rpow + curvature)
│   ├── lean4_spec_compiler.py      # [TCB] 0-token SymPy-to-Lean 4 specification compiler
│   ├── lean4_proof_gatekeeper.py   # [TCB] 4-gate SHA-256, 14-rule lexer & #print axioms auditor
│   ├── phenomenon_atlas_unifier.py # [TCB] Streaming Phenomenon Atlas, Buckingham-Pi & MDL judge
│   ├── literature_boundary_firewall.py # [TCB] 6-gate <= 8KB double-blind firewall
│   ├── triage_gatekeeper.py        # [TCB] 7D SI unit, witness & Pareto decision gate
│   ├── harness2_rsi_manager.py     # Bounded Harness² RSI manager with SHA-256 TCB tripwire
│   ├── scientific_lean_harness.py  # Diagnostic parser & atomic SciDiscovery library committer
│   └── rsi_harness_tree/           # Bounded c3/c5/c6/c7 self-improving memory & helper scripts
├── examples/
│   └── categorified_hall_effect/   # End-to-end frontier + Expressive-Track mathematical physics showcase
│       ├── README.md               # Bilingual walkthrough of the 6 frameworks, 5 obstructions & 5 Lean pillars
│       ├── DISCOVERY_REPORT_ZH.md  # Full Chinese scientific discovery & formal verification report
│       ├── paper/                  # 4-page typeset monograph PDF & LaTeX source (tikz-cd functor diagram)
│       ├── structures/             # 92 KB six-framework monograph + 33 HTTP-200 verified primary sources
│       ├── checks/                 # 64×64 Brillouin-mesh 95-metric NumPy matrix verification suite
│       └── pipeline_artifacts/     # Stage 0–2 locked contracts, blind triage records & 542-line Lean proof
├── lean_workspace/                 # Persistent `SciDiscovery` Lean 4 + Mathlib4 theory library
│   └── SciDiscovery/
│       ├── Theories/               # Verified single, unified & categorified Hall theories (3 modules)
│       └── Regression/Suite.lean   # Immutable type-signature regression locks
└── scripts/
    ├── setup.sh                    # One-command portable installer
    ├── bootstrap_astra_headless.sh # Isolated headless GPT-6.2-Astra profile bootstrapper
    └── dsh_astra_worker.sh         # Air-gapped headless Prover/Critic fallback runner
```

## License

Released under the [MIT License](LICENSE).
