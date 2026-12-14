![Lean 4 科学发现与多现象统一引擎 Agent Teams 实时看板架构](preview.svg)

## 功能概述（v2.4.0-hybrid · 双模高阶融合 + Harness² 自进化 + Gemini 主控 / Astra 证明）

本组合包向 DeepSeek Harness 注册 **「Lean4 科学发现」（`lean4-discovery`，v2.4.0）** 专职智能体预设，并为新会话自动开启 **Agent Teams 原生共享任务板**（`defaultEnabled: true`）与 15 分钟 `bash-sandbox` 编译预算。

### 1. `v2.4.0-hybrid` 四大核心升级

1. **双模分层 Stage 1.5 命题锁定（`compile-and-lock-spec --spec-mode auto`）**：
   - **Fast-Track（`0` Token 确定性增强编译）**：对初等代数与动力学主方程直接毫秒级生成 `LockedSpec.lean`（`0o444`），不仅保留 `v2.4` 的 **`Function.Surjective paramProj` 全参数锥防退化锁**，还额外补齐了**多区域 `LockedMasterPostulate` 主方程切片耦合锁**（封死分段凑函数漏洞）、**分数阶 `Real.rpow` 起始幂律**以及**二阶曲率 / S 型拐点约束**。
   - **Expressive-Track（高阶算子自动升级）**：一旦模型涉及泛函变分（`IsMinOn`）、微分算子（`HasDerivAt`）、矩阵谱或概率测度空间，自动切换 **GPT-6.2-Astra (`xhigh`)** 生成高阶 Mathlib4 `LockedSpec.lean`，同时由门禁强制校验 `Function.Surjective` 参数满射。
2. **受控 `Harness²` 递归自进化记忆树（`fcntl.flock` 并发安全 + SHA-256 TCB 铁壁）**：
   - `c3` 常驻排错记忆（`<= 2KB`，低胜率自动隔离）+ `SciDiscovery` 可复用引理索引；
   - `c5` Stage 0 量纲态射记忆（`<= 2KB`）+ 多探针确定性门禁打分 `Probe–Compose`；
   - `c6` AST 按需触发证明蓝图（闲时 `0` Token）+ `(失败 -> 修复通过)` 行为对比自动沉淀；
   - `c7` 零 Token SymPy 多项式整除 `linear_combination` 余因子合成器；
   - SHA-256 锁定全部 8 个 TCB 门禁与 Schema 文件，并拦截任何物理流派偏见写入记忆。
3. **持久化 `SciDiscovery` Lean 4 回归理论库（零下载复用本机 Mathlib）**：
   - 获证理论经 `commit-theory` 自动归档至 `lean_workspace/SciDiscovery/Theories/<Name>.lean`，写入 `Suite.lean` 不可变类型签名锁并执行全库 `lake build`（失败自动原子回滚）。
4. **Gemini 4 主控 + GPT-6.2-Astra 证明异构分工**：
   - **Gemini 4** 负责全局看板、多模态 PDF/图表并发抽取与多探针跨学科检索；
   - **GPT-6.2-Astra** 专职主方程合成、双盲评审、高阶命题兜底与 Lean 4 内核证明（DSH 桥接 `subagent` 主通道 + `run-astra-worker` 无头保底通道）。

## 实时监督口令

`进度` ｜ `查看记忆` / `RSI状态` ｜ `入库 <论文路径...>` ｜ `入库理论 <TheoryName>` ｜ `查看图谱` ｜ `调整覆盖率 <0.5~1.0>` ｜ `启动统一证明` ｜ `并行证明` ｜ `加一条：<新约束>` ｜ `停` ｜ `继续` ｜ `解封溯源`
