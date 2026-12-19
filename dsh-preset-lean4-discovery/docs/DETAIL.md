![Lean 4 科学发现与多现象统一引擎 Agent Teams 实时看板架构](preview.svg)

## 功能概述（v2.6.0-dual-gear · 快慢双挡治理 + 物理/生命科学寻题罗盘 + 双语零跳步讲义 + 13-TCB 自进化）

本组合包向 DeepSeek Harness 注册 **「Lean 4 科学发现与自进化理论引擎 (v2.6.0 · Gemini 主控 + Astra 证明)」（`lean4-discovery`，v2.6.0）** 专职智能体预设，并为新会话自动开启 **Agent Teams 原生共享任务板**（`defaultEnabled: true`）与 15 分钟 `bash-sandbox` 编译预算。完整图文操作指南见仓库 `docs/使用说明书.md`。

### 0. 核心防线与双栖能力（13 项 SHA-256 只读 TCB 保护）

- **Stage -1 实验物理与生命科学课题探索罗盘（`research_problem_compass.py`，`compass-probe/audit/promote`）**：联查 PubMed/EuropePMC/bioRxiv/arXiv/OpenAlex 真实文献断层，经 SymPy 比率荧光增益抵消证明、仪器约束冲突拦截与 $(q_{\max}, x_{1/2})$ 联合校准误差下的 $3\sigma$ 重复次数预算审计，输出「圣杯三阶降维阶梯 + 旗舰判决课题 + 快速突破口」，支持一键 `.vault/` 封存引文脱敏立项。
- **快慢双挡治理（`dual_gear_policy.py`，`--gear explore | strict-release`）**：默认 `explore` 探索挡保障小样本预实验敏捷迭代；`strict-release` 发刊审计挡开启 `ProofReceipt` 入库字节快照强绑定、4 轴 `Claim` 防夸大措辞门禁（`claim-audit`）、确认集单次焚毁隔离与依赖图定向复核（`impact-check`）。
- **零跳步中英双语可展开演算讲义（`derivation_pedagogy_compiler.py`，`compile-derivation-guide`）**：将物理主方程五步符号推演与高阶 Lean 4 黑箱战术逐行反编译为「公式 · 合法性护栏 · 物理图像 · 可展开草稿纸」三层双语讲义。

0. **Stage 0.0（种子锚定之前）混乱实验数据预整编与 `H/O` 有效物理区间提取（`curate-raw-data`）**：在不修改原始实验文件（`.csv`/`.tsv`/`.dat`/`.txt`）的前提下，自动剥离仪器文件头、`OVLD`/`NaN` 与启动未热化漂移，完成 7D SI 单位换算（`mK`/`Oe`/`mT`/`uV`/`meV` 等）、非均匀网格 Lagrange 二次插值残差噪声 $\hat{\sigma}_y$ 估计、正反扫矫顽迟滞回线拆分、**单点 EMI 宇宙线尖峰剔除 vs 真实持续相变跳变保护**，并剥离高端 ADC/合规硬削顶伪饱和以锁定真实的 `H -> O` 有效物理建模区间，生成带全量隔离行号台账的 `00-实验数据预整编方案.md`。
1. **物理对称性群与 Onsager–Casimir 倒易门禁**：在 7D SI 标量量纲之外检验空间反演（$\mathcal{P}$）、时间反演（$\mathcal{T}$）、$\mathrm{SO}(d)$ 张量阶、$\mathrm{U}(1)$ 规范荷守恒及输运系数 Onsager–Casimir 倒易关系（$O(-\mathbf{B}, -\mathbf{M}) = \eta_{\mathrm{Ons}}\, O(\mathbf{B}, \mathbf{M})$）。
2. **实验误差棒定量似然、BIC/Laplace 贝叶斯证据与 Fisher 可辨识性**：对原始实验数据 $(x_i, y_i \pm \sigma_i)$ 执行纯 Python+SymPy 多起点对数参数化 Levenberg–Marquardt 拟合，计算 $\chi^2/\mathrm{dof}$、BIC、Laplace $\ln Z$ 及对数坐标 Fisher 信息矩阵特征值条件数，精准区分交叉区函数族（如 $\frac{x}{1+x}$ vs $\tanh x$ vs $1-e^{-x}$）并拦截病态不可辨识参数乘积。
3. **`IsLocalMin` 变分自由能相变与自发对称性破缺轨道 + 非微扰本性奇点极限**：支持从光滑 Landau–Ginzburg 自由能 $\mathcal{F}(p, x, y)$ 零 Token 编译 Mathlib `IsLocalMin` 命题（解锁一级/二级相变、双稳态与破缺共存分支 $y_1 \neq y_2$），并支持 Arrhenius/Kondo/WKB 本性奇点 $e^{-C/x^\gamma}$ 与先求解后取极限的奇异摄动校验。
4. **反常实验隐藏变量触发器（替代盲目多数票隔离）**：对违背多数共识的单篇反常文献识别 Kondo 单调性反转、协同拐点涌现、零电阻/超流跌落、临界指数漂移等结构化特征，输出 `anomaly_hidden_variable_triggers` 并支持 `--anomaly-policy promote_hidden_variable` 升格进核心基底。
5. **竞争理论「判决性实验（Crucial Experiment）」Lean 4 分离定理自动编译**：对两个存活竞争机制自动搜索消除尺度参数的半饱和归一化交叉探针 $R_{\lambda^*} = q(\lambda^* x_{1/2})/q_{\max}$，生成并经 `lake env lean` + `#print axioms` 核验全参数正锥不相交定理 `crucial_experiment_disjoint` 及 $2\sigma/5\sigma$ 实验精度指标；同时对 Expressive-Track `LockedSpec.lean` 执行连续分析 vs 有限集代理语义保真审计（`fidelity_grade`）。

### 1. `v2.4+` 原有四大基础支柱

1. **双模分层 Stage 1.5 命题锁定（`compile-and-lock-spec --spec-mode auto`）**：
   - **Fast-Track（`0` Token 确定性增强编译）**：对初等代数与动力学主方程直接毫秒级生成 `LockedSpec.lean`（`0o444`），不仅保留 `v2.4` 的 **`Function.Surjective paramProj` 全参数锥防退化锁**，还额外补齐了**多区域 `LockedMasterPostulate` 主方程切片耦合锁**（封死分段凑函数漏洞）、**分数阶 `Real.rpow` 起始幂律**以及**二阶曲率 / S 型拐点约束**。
   - **Expressive-Track（高阶算子自动升级）**：一旦模型涉及泛函变分（`IsMinOn`）、微分算子（`HasDerivAt`）、矩阵谱或概率测度空间，自动切换 **GPT-6.2-Astra (`xhigh`)** 生成高阶 Mathlib4 `LockedSpec.lean`，同时由门禁强制校验 `Function.Surjective` 参数满射。
2. **受控 `Harness²` 递归自进化记忆树（`fcntl.flock` 并发安全 + SHA-256 TCB 铁壁）**：
   - `c3` 常驻排错记忆（`<= 2KB`，低胜率自动隔离）+ `SciDiscovery` 可复用引理索引；
   - `c5` Stage 0 量纲态射记忆（`<= 2KB`）+ 多探针确定性门禁打分 `Probe–Compose`；
   - `c6` AST 按需触发证明蓝图（闲时 `0` Token）+ `(失败 -> 修复通过)` 行为对比自动沉淀；
   - `c7` 零 Token SymPy 多项式整除 `linear_combination` 余因子合成器；
   - SHA-256 锁定全部 13 个 TCB 门禁与 Schema 文件，按模型档位隔离胜率账本，并拦截任何物理流派偏见写入记忆。
3. **持久化 `SciDiscovery` Lean 4 回归理论库（零下载复用本机 Mathlib）**：
   - 获证理论经 `commit-theory` 自动归档至 `lean_workspace/SciDiscovery/Theories/<Name>.lean`，写入 `Suite.lean` 不可变类型签名锁并执行全库 `lake build`（失败自动原子回滚）。
4. **Gemini 4 主控 + GPT-6.2-Astra 证明异构分工**：
   - **Gemini 4** 负责全局看板、多模态 PDF/图表并发抽取与多探针跨学科检索；
   - **GPT-6.2-Astra** 专职主方程合成、双盲评审、高阶命题兜底与 Lean 4 内核证明（DSH 桥接 `subagent` 主通道 + `run-astra-worker` 无头保底通道）。

## 实时监督口令

`探索课题 <大方向> [| 实验室手段：<约束>]` ｜ `进度` ｜ `整理数据 <原始数据路径...>` ｜ `物理审计 <提案JSON>` ｜ `判决实验 <P_A> <P_B>` ｜ `异常升格` ｜ `查看记忆` / `RSI状态` ｜ `入库 <论文路径...>` ｜ `入库理论 <TheoryName>` ｜ `查看图谱` ｜ `调整覆盖率 <0.5~1.0>` ｜ `启动统一证明` ｜ `并行证明` ｜ `加一条：<新约束>` ｜ `停` ｜ `继续` ｜ `解封溯源`
