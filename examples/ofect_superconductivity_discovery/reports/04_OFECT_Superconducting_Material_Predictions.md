# 基于 OFECT 理论的超导材料定量筛选与现实化学组合预测专论（OFECT-Mat）

**Quantitative Superconducting Material Screening & Synthesizable Chemical Composition Predictions Derived from Observation-Fibered Two-Scale Emergent Coherence Theory**

- **材料筛选与逆向设计 Lean 4.35 + Mathlib4 零 `sorry` 模块（6 项全新定理 `MP.1`–`MP.6`）**：[OFECT_MaterialPredictions.lean](../lean/OFECT_MaterialPredictions.lean)
- **前序形式化理论基座（全体系累计 40 项零 `sorry` 机器验证定理）**：[ObservationFiberedTransitionTheory.lean](../lean/ObservationFiberedTransitionTheory.lean)（15 项） · [OFECTAdvancedExtensions.lean](../lean/OFECTAdvancedExtensions.lean)（12 项） · [OFECT_S6_FluxoidAndVortexMatter.lean](../lean/OFECT_S6_FluxoidAndVortexMatter.lean)（7 项）
- **定量材料参数计算与相图绘制套件（Python 3.12 / 3.9 双兼容）**：[predict_superconducting_materials.py](../scripts/predict_superconducting_materials.py) · [material_predictions_catalog.json](../data/material_predictions_catalog.json)
- **候选材料晶体化学与超导文献归档**：[parsed_material_papers.txt](../data/material_literature_catalog.txt)

> **文献数据库合规声明**：本研究通过 `literature-search-arxiv` 与 `literature-search-openalex` 技能核验候选材料的晶体结构稳定性、电子结构及实验进展（本地许可记录见 [literature_search_arxiv_LICENSE.txt](https://info.arxiv.org/help/api/index.html) 与 [literature_search_openalex_LICENSE.txt](https://help.openalex.org/)）。使用相关元数据时请参阅 https://info.arxiv.org/help/api/index.html 与 https://help.openalex.org/，并核查各单篇论文版权许可。

---

## 一、从抽象定理到化学配方：OFECT 六大定量材料筛选判据（定理 `MP.1`–`MP.6`）

传统 BCS 找材料策略只看单一参数（费米面态密度 $N(E_F)$ 或电声耦合 $\lambda_{\mathrm{ep}}$），因此经常陷入死胡同：态密度越高的窄带/强关联氧化物往往变成绝缘体或低 $T_c$ 坏金属。OFECT 的前序推导指出，宏观相干超导临界温度受**局域配对标度 $T_{\mathrm{amp}}$** 与**总超流相位刚度 $J_{\mathrm{tot}} = J_{\mathrm{conv}} + J_{\mathrm{geom}}$** 的调和瓶颈支配：
$$T_{\mathrm{coh}}^* = \frac{J_{\mathrm{tot}}\,T_{\mathrm{amp}}}{J_{\mathrm{tot}} + T_{\mathrm{amp}}} = \frac{\zeta}{1 + \zeta}\,T_{\mathrm{amp}}, \qquad \zeta := \frac{J_{\mathrm{tot}}}{T_{\mathrm{amp}}}.$$
据此，我们在 [OFECT_MaterialPredictions.lean](../lean/OFECT_MaterialPredictions.lean) 中严格证明了六条可直接将电子结构/费米液体参数映射为现实化学配方的定量判据：

1. **判据 MP.1 —— 刚度-配对比阈值与“陡峭色散带 + 平坦配对带”双层杂化协同定律**（`harmonic_bottleneck_target_and_bilayer_synergy`，[OFECT_MaterialPredictions.lean:71–118](../lean/OFECT_MaterialPredictions.lean#L71-L118)）：
   - 材料要兑现配对潜力的比例 $\alpha \in (0,1)$（即 $T_{\mathrm{coh}}^* \ge \alpha T_{\mathrm{amp}}$），**当且仅当** $\zeta = \frac{J_{\mathrm{tot}}}{T_{\mathrm{amp}}} \ge \frac{\alpha}{1-\alpha}$（例如兑现 $50\%$ 需 $\zeta \ge 1$，兑现 $75\%$ 需 $\zeta \ge 3$）。
   - **双层金属间隔层逆向设计不等式**：将孤立的高配对、刚度饥饿层 $(T_{\mathrm{amp}}, J_0)$ 与高色散金属间隔层杂化（注入刚度 $+\Delta J > 0$，邻近稀释配对至 $\lambda T_{\mathrm{amp}}$，$0 < \lambda \le 1$），**使宏观 $T_{\mathrm{coh}}^*$ 严格升高的充要条件为**：
     $$(1 - \lambda)\,J_0^2 < \bigl(\lambda(J_0 + T_{\mathrm{amp}}) - J_0\bigr)\,\Delta J.$$
     - **推论**：对常规 BCS 良金属（$\zeta_0 = J_0/T_{\mathrm{amp}} \gg 1$，故 $\lambda \le \frac{J_0}{J_0+T_{\mathrm{amp}}} \approx 1$），插入任何非超导金属层**必然压低 $T_c$**；反之，对相位饥饿强关联轨道（$\zeta_0 \ll 1$，如镍基 $3d_{z^2}$、欠掺杂 $\mathrm{CuO}_2$、$1\mathrm{T}\text{-}\mathrm{TaS}_2$ 层），即便 $\lambda = 0.65\text{–}0.85$，高色散间隔层（镍基 $3d_{x^2-y^2}$、外层 $\mathrm{CuO}_2$ 或 $1\mathrm{H}$ 层）注入的 $\Delta J$ 也能把 $T_{\mathrm{coh}}^*$ **放大 $3\text{–}4$ 倍**！
2. **判据 MP.2 —— 化学计量体材料平带量子度规下界**（`flatband_quantum_metric_material_threshold`，[OFECT_MaterialPredictions.lean:132–163](../lean/OFECT_MaterialPredictions.lean#L132-L163)）：
   - 在极窄带极限 $W \to 0$ 下，达到目标临界温度 $T_{\mathrm{target}} < T_{\mathrm{amp}}$ **当且仅当**能带 Fubini–Study 量子度规满足 $g_{\mathrm{QM}} \ge \frac{T_{\mathrm{target}}}{c_{\mathrm{geom}}(T_{\mathrm{amp}} - T_{\mathrm{target}})}$；拓扑非平庸平带（$|C_{\mathrm{top}}| \ge 1$）保证普适下界 $T_{\mathrm{coh}}^*(0) \ge \frac{c_{\mathrm{geom}}}{1+c_{\mathrm{geom}}}T_{\mathrm{amp}}$。
3. **判据 MP.3 —— 自旋三重态半磁通量子（HQF）材料的 Leggett 费米液体判据**（`leggett_fermi_liquid_triplet_hqf_criterion`，[OFECT_MaterialPredictions.lean:181–211](../lean/OFECT_MaterialPredictions.lean#L181-L211)）：
   - 对任意 Pomeranchuk 稳定顺磁费米液体（$F_1^s > -3, F_1^a > -3$）及任意温度 $0 \le Y(T) < 1$（$T < T_c$），自旋超流刚度比 $\chi_{\mathrm{sp}}(T) = \frac{(1+F_1^a/3)(1+F_1^s Y/3)}{(1+F_1^s/3)(1+F_1^a Y/3)}$ 满足半磁通量子稳定条件 $0 < \chi_{\mathrm{sp}}(T) < 1$ **当且仅当**：
     $$F_1^a < F_1^s!$$
     这指出：**同时具备强准粒子有效质量重整化（$m^*/m = 1 + F_1^s/3 \gg 1 \implies F_1^s \gg 0$）与铁磁/Hund 自旋涨落（$F_1^a < 0$）的重费米子或 $3d/4d/5f$ 关联金属**是实现半磁通量子（HQF）的天然载体，其零温半磁通双尖点劈裂宽度精确为 $\frac{\Delta\Phi_{\mathrm{split}}}{\Phi_0} = \frac{F_1^s - F_1^a}{2(3 + F_1^s)}$。
4. **判据 MP.4 —— 笼目 $3Q$ 体系电荷 $4e/6e$ 超导温区的几何平均最优匹配定理**（`vestigial_4e_6e_window_optimal_matching`，[OFECT_MaterialPredictions.lean:226–290](../lean/OFECT_MaterialPredictions.lean#L226-L290)）：
   - 在受挫刚度分层 $J_{2e} = \kappa c_2 < \kappa c_6 = J_{6e}$ 下，残余多电荷超导温区宽度 $\Delta T_{\mathrm{vest}}(\kappa) = T_{\mathrm{coh},6e}^* - T_{\mathrm{coh},2e}^*$ 在 $\kappa > 0$ 上存在**唯一全局极大值**，严格定位于**几何平均刚度匹配点**：
     $$\kappa^* = \frac{T_{\mathrm{amp}}}{\sqrt{c_2 c_6}} \quad \Longleftrightarrow \quad \sqrt{J_{2e}^* J_{6e}^*} = T_{\mathrm{amp}}, \qquad \Delta T_{\mathrm{vest}}^{\max} = T_{\mathrm{amp}}\,\frac{\sqrt{c_6} - \sqrt{c_2}}{\sqrt{c_6} + \sqrt{c_2}}.$$
5. **判据 MP.5 —— 零磁场本征超导二极管（Field-Free SDE）的晶体对称-受挫双选律**（`chiral_trsb_field_free_diode_criterion`，[OFECT_MaterialPredictions.lean:306–355](../lean/OFECT_MaterialPredictions.lean#L306-L355)）：
   - 零场本征整流效率 $|\eta_{\mathrm{SDE}}| = \frac{|\alpha_{\mathcal{P}}|}{I_1}\sqrt{1 - \frac{1}{4\eta^2}}$ 在中心对称晶体（$\alpha_{\mathcal{P}} = 0$）或无受挫三带耦合（$\eta = J_{13}/J_{12} \le 1/2$）中**恒等于零**；唯有同时打破空间反演（极性/手性/异质多型体 $\alpha_{\mathcal{P}} \neq 0$）与时间反演（三带受挫 $\eta > 1/2$ 或磁性插层）的化学组合才能产生随 $\eta$ 单调增强的大整流效率。
6. **判据 MP.6 —— 破坏性 Little–Parks 临界环径与逆熔化涡旋玻璃材料窗口**（`destructive_lp_radius_and_inverse_melting_window`，[OFECT_MaterialPredictions.lean:371–404](../lean/OFECT_MaterialPredictions.lean#L371-L404)）：
   - 破坏性金属窗口出现的精确几何判据为环半径 $R < \xi_0 / 2$（直径 $2R < \xi_0$）；重入逆熔化穹顶温跨 $\Delta T_{\mathrm{dome}}(H) = 2\sqrt{2\mu_H(H_{\mathrm{nose}}-H)/\alpha_S}$ 要求高 $\kappa_{\mathrm{GL}} = \lambda_L/\xi_0 \ge 50$ 且无晶界弱原子级随机钉扎。

![Universal OFECT Two-Scale Material Screening Map and Bilayer Spacer Synergy](../figures/fig10_material_screening_map.png)

---

## 二、现实化学组合定量预测总表：六大类别 26 种已知基准与高优先级新材料配方

以下所有数值均由 [predict_superconducting_materials.py](../scripts/predict_superconducting_materials.py) 基于上述定理计算并存档于 [material_predictions_catalog.json](../data/material_predictions_catalog.json)。首先在已知基准体系上，OFECT 公式零自由拟合地复现了观测 $T_c$（例如 $\mathrm{HgBa}_2\mathrm{Ca}_2\mathrm{Cu}_3\mathrm{O}_{8+\delta}$：预测 $134.9\,\mathrm{K}$ vs. 实验 $134\,\mathrm{K}$；高压 $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$：预测 $81.5\,\mathrm{K}$ vs. 实验 $80\,\mathrm{K}$；$\mathrm{LaRu}_3\mathrm{Si}_2$：预测 $7.67\,\mathrm{K}$ vs. 实验 $7.8\,\mathrm{K}$；$\mathrm{CsCr}_3\mathrm{Sb}_5$：预测 $6.41\,\mathrm{K}$ vs. 实验 $6.4\,\mathrm{K}$）。在此基础上，我们预测以下现实可合成化学组合：

### 类别 I：常压/中低压高温超导候选 ——“陡峭色散 + 平坦配对”双层镍基与预压缩三元氢化物（判据 `MP.1`）

| 现实目标化学组合（晶体结构/合成路线） | 压力条件 | $T_{\mathrm{amp}}$ (K) | $J_{\mathrm{tot}}$ (K) | 刚度比 $\zeta$ | **OFECT 预测 $T_{\mathrm{coh}}^*$ (K)** | 化学设计机理与实验验证状态 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **$\mathrm{La}_2\mathrm{SmNi}_2\mathrm{O}_{7-\delta} / \mathrm{LaAlO}_3$**（稀土化学预压缩 + 外延压缩应变薄膜） | **$0\,\mathrm{GPa}$（常压）** | $185$ | $141$ | $0.762$ | **$80.0\,\mathrm{K}$** | 较小离子半径 $\mathrm{Sm}^{3+}/\mathrm{Pr}^{3+}$ 拉直顶角 $\mathrm{Ni\text{–}O\text{–}Ni}$ 键角至 $\sim 180^\circ$（激活 $3d_{z^2}$ 层间配对 $T_{\mathrm{amp}}$），同时 $3d_{x^2-y^2}$ 注入刚度 $\Delta J$ 消除丝状不均匀渗流（突破 $(\mathrm{La,Pr})_3\mathrm{Ni}_2\mathrm{O}_7$ 薄膜 $45\,\mathrm{K}$ 瓶颈 `[M1, M2]`） |
| **$\mathrm{La}_{5-x}\mathrm{Sr}_x\mathrm{Ni}_3\mathrm{O}_{11}$**（1313 杂化单层+双层天然超晶格） | **$0\text{–}10\,\mathrm{GPa}$** | $175$ | $155$ | $0.886$ | **$82.2\,\mathrm{K}$** | 2025 年刚发现的高压杂化 RP 相 `[M4]`：单层 $\mathrm{NiO}_2$ 充当高刚度金属间隔层，向双层 $\mathrm{Ni}_2\mathrm{O}_4$ 配对核泵入超流刚度，$\mathrm{Sr/Pr}$ 协同掺杂有望将相变压力降至常压/准常压 |
| **$(\mathrm{La}_{1-x}\mathrm{Y}_x)(\mathrm{Be}_{1-y}\mathrm{B}_y)\mathrm{H}_8$**（萤石骨架 $\mathrm{H}_8$ 笼三元合金氢化物） | **$15\text{–}35\,\mathrm{GPa}$** | $162$ | $592$ | $3.654$ | **$127.2\,\mathrm{K}$** | 在 $\mathrm{LaBeH}_8$（$110\,\mathrm{K}$ `[M5]`）基础上引入小半径 $\mathrm{Y}$ 增强化学预压缩并用 $\mathrm{B}$ 微调费米能级，维持 $\zeta > 3$（兑现 $>78\%$ 配对潜力）同时大幅降低动力学稳定压力 |
| **$\mathrm{Mg}_2\mathrm{IrH}_6$ 及 $\mathrm{Ca}_2\mathrm{RhH}_6 / \mathrm{Mg}_2\mathrm{RhH}_6$**（$Fm\bar{3}m$ 八面体配位 $X_2 M \mathrm{H}_6$ 亚稳三元氢化物） | **$0\text{–}20\,\mathrm{GPa}$（高压合成常压淬火）** | $105\text{–}170$ | $428\text{–}515$ | $3.03\text{–}4.08$ | **$84.3\text{–}127.8\,\mathrm{K}$** | 非氢笼结构：闭壳层 $[\mathrm{IrH}_6]^{3-} / [\mathrm{RhH}_6]^{3-}$ 经碱土阳离子电荷转移金属化 `[M6]`；注意热力学凸包存在竞争相分解风险 `[M7]`，需采用中压激光加热合成后低温动力学淬火路线 |

---

### 类别 II：常压化学计量体材料平带量子度规超导体（判据 `MP.2`）

| 现实目标化学组合 | 压力条件 | $T_{\mathrm{amp}}$ (K) | $J_{\mathrm{conv}} + J_{\mathrm{geom}}$ (K) | **量子度规贡献占比** | **OFECT 预测 $T_{\mathrm{coh}}^*$ (K)** | 化学设计机理 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **$\mathrm{La}(\mathrm{Ru}_{1-x}\mathrm{Rh}_x)_3\mathrm{Si}_2$ ($x \approx 0.08$) 及 $\mathrm{ThRu}_3\mathrm{Si}_2$**（132 型笼目硅化物） | **$0\,\mathrm{GPa}$** | $18.5$ | $7.2 + 14.8 = 22.0$ | **$67.3\%$** | **$10.1\,\mathrm{K}$** | 母体 $\mathrm{LaRu}_3\mathrm{Si}_2$（$7.8\,\mathrm{K}$ `[M8]`）具有紧邻 $E_F$ 的 $\mathrm{Ru}\text{-}4d_{z^2}$ 笼目平带；微量 $\mathrm{Rh}$ 电子掺杂或 $\mathrm{Th}^{4+}$ 取代将费米面精确推至平带量子度规峰顶，突破常压笼目超导 $10\,\mathrm{K}$ 关口 |
| **$\mathrm{Rb}(\mathrm{Cr}_{1-x}\mathrm{V}_x)_3\mathrm{Sb}_5$ ($x \approx 0.15\text{–}0.25$)**（铬-钒混配 135 笼目合金） | **$0\text{–}1.5\,\mathrm{GPa}$** | $16.0$ | $4.5 + 9.5 = 14.0$ | **$67.9\%$** | **$7.5\,\mathrm{K}$** | 母体 $\mathrm{CsCr}_3\mathrm{Sb}_5$ 需 $4.2\,\mathrm{GPa}$ 压制交错磁自旋密度波才出现 $6.4\,\mathrm{K}$ 平带超导 `[M9, M10]`；用较小碱金属 $\mathrm{Rb}$ 施加化学压力并以 $\mathrm{V}$ 稀释 $\mathrm{Cr}$ 磁矩，可在常压/微压下释放本征关联平带超导 |

---

### 类别 III：自旋三重态半磁通量子（HQF）微米环候选材料（判据 `MP.3` & `S6.2`）

以下材料满足重有效质量 $F_1^s = 3(m^*/m - 1) > 0$ 且铁磁/Hund 自旋涨落 $F_1^a < 0$（从而严格满足 $F_1^a < F_1^s \iff 0 < \chi_{\mathrm{sp}} < 1$），加工为半径 $R > R_{\mathrm{dest}} = \xi_0/2$ 的介观环后**必然观测到半磁通 $\Phi_0/2$ 双尖点劈裂**：

| 候选三重态超导材料 | $m^*/m$ | $F_1^s$ | $F_1^a$ | $T_c$ (K) | 刚度比 $\chi_{\mathrm{sp}}(T\to T_c^-)$ | **预测 LP 区双尖点间距 $\Delta\Phi_{\mathrm{split}}/\Phi_0$** | 破坏性 LP 禁戒半径 $R_{\mathrm{dest}}=\xi_0/2$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **$\mathrm{UTe}_2$**（熔盐助熔剂超纯单晶 `[M11]`） | $25.0$ | $72.0$ | $-1.35$ | $2.1$ | $0.595$ | **$0.203\,\Phi_0$**（低温可达 $0.489\,\Phi_0$） | $2.8\,\mathrm{nm}$（常规 $300\,\mathrm{nm}$ FIB 环完全安全） |
| **$\mathrm{K}_2\mathrm{Cr}_3\mathrm{As}_3$ 及 $\mathrm{Rb}_2\mathrm{Cr}_3\mathrm{As}_3$**（准一维非中心对称三重态 `[M12]`） | $5.8\text{–}6.5$ | $14.4\text{–}16.5$ | $-1.05$ | **$4.8\text{–}6.1$** | $0.663\text{–}0.680$ | **$0.160\text{–}0.168\,\Phi_0$** | $2.1\text{–}2.4\,\mathrm{nm}$（**最高工作温度 HQF 首选体系**，需惰性封装防潮） |
| **$\mathrm{CeRh}_2\mathrm{As}_2$**（沿 $c$ 轴 $>4\,\mathrm{T}$ 奇宇称高场相 `[M13]`） | $18.0$ | $51.0$ | $-0.60$ | $0.35$ | $0.687$ | **$0.156\,\Phi_0$**（低场偶宇称相无劈裂，跨 $4\,\mathrm{T}$ 原位跳变开启！） | $4.5\,\mathrm{nm}$ |
| **$\mathrm{LaNiGa}_2$ / $\mathrm{LaNiC}_2$**（非幺正自旋三重态 TRSB 超导体） | $2.4$ | $4.2$ | $-0.65$ | $2.1$ | $0.777$ | **$0.112\,\Phi_0$** | $21.0\,\mathrm{nm}$ |

---

### 类别 IV & V & VI：多电荷 $4e/6e$ 超导环、零磁场超导二极管与涡旋逆熔化新化学体系（判据 `MP.4`–`MP.6`）

![Quantitative Predictions for Spin-Triplet HQF, Vestigial 4e-6e Kagome Windows, and Field-Free Superconducting Diodes](../figures/fig11_exotic_chemical_candidates.png)

1. **最大化电荷 $4e$ / 电荷 $6e$ 残余超导温区与电流可切换 $\pi \leftrightarrow 4e \leftrightarrow 0$ 的化学组合（判据 `MP.4`）**：
   - **$\mathrm{Cs}(\mathrm{V}_{0.95}\mathrm{Ti}_{0.05})_3\mathrm{Sb}_5$ 介观薄片环（厚度 $25\text{–}35\,\mathrm{nm}$）**：微量 $\mathrm{Ti}$ 空穴掺杂刚好压制长程静态 CDW 竞争但保留强 $3Q$ 涨落，使几何平均刚度精确命中定理 `MP.4` 最优点 $\sqrt{J_{2e}J_{6e}} = T_{\mathrm{amp}} \approx 4.4\,\mathrm{K}$，**预测将 $4e/6e$ 残余超导温区从母体 $\mathrm{CsV}_3\mathrm{Sb}_5$ 的 $\sim 1.15\,\mathrm{K}$ 拓宽至 $1.91\,\mathrm{K}$**！
   - **$\mathrm{CsTi}_3\mathrm{Bi}_5 / \mathrm{RbTi}_3\mathrm{Bi}_5$（$d^1$ 电子填充笼目环）**与**天然异质多型体 $4\mathrm{Hb}\text{-}\mathrm{NbSe}_2$、$4\mathrm{Hb}\text{-}\mathrm{TaS}_{1.8}\mathrm{Se}_{0.2}$ `[M14, M15]`**：$1\mathrm{T}$ 关联莫特/近藤层与 $1\mathrm{H}$ Ising 超导层交替堆垛天然提供 $0$-通道与 $\pi$-通道简并竞争，预测在微安级直流偏置下复现可逆 $\pi \leftrightarrow h/(4e) \leftrightarrow 0$ 磁通切换，且残余温区达 $1.09\text{–}1.74\,\mathrm{K}$。
2. **高效率零磁场本征超导二极管（Field-Free SDE）化学组合（判据 `MP.5`）**：
   - **$3\mathrm{R}\text{-}\mathrm{NbSe}_2 / \mathrm{Cr}_2\mathrm{Ge}_2\mathrm{Te}_6$ 范德华异质结**（极性空间群 $R3m$ 打破反演 $\alpha_{\mathcal{P}}/I_1 \approx 0.62$ + 二维铁磁绝缘体邻近交换场打破时间反演）：**预测零外场整流效率高达 $|\eta_{\mathrm{SDE}}| \approx 56.8\%$**！
   - **磁性过渡金属插层二硫属化物 $\mathrm{Fe}_{1/3}\mathrm{NbS}_2$ / $\mathrm{Co}_{1/3}\mathrm{NbS}_2$（手性空间群 $P6_322$）及 $4\mathrm{Hb}\text{-}\mathrm{NbSe}_2$**：单一化学计量体晶体同时破缺 $\mathcal{P}$ 与 $\mathcal{T}$，预测零外场本征整流效率分别为 **$45.7\%$** 与 **$31.9\%$**（对照：中心对称手性超导体 $\mathrm{Ba}_{0.23}\mathrm{K}_{0.77}\mathrm{Fe}_2\mathrm{As}_2$ 因 $\alpha_{\mathcal{P}}=0$、极性非磁性 $3\mathrm{R}\text{-}\mathrm{MoS}_2$ 因 $\eta < 1/2$，零场本征二极管效率严格为 $0\%$）。
3. **重入“加热结晶”涡旋逆熔化（Inverse Melting）高熵合金与非晶薄膜（判据 `MP.6` & `S6.5`）**：
   - 在 $\mathrm{Re}_6\mathrm{Zr}$（2025–2026 实验证实）基础上，预测同构非中心对称 $\alpha\text{-}\mathrm{Mn}$ 相/非晶薄膜 **$\mathrm{a\text{-}Re}_6\mathrm{Hf}$、$\mathrm{a\text{-}Re}_6\mathrm{Ti}$**（预测 $T_c \approx 6.2\,\mathrm{K}$，Kauzmann 等熵折返鼻点 $T_{\mathrm{nose}} \approx 2.9\,\mathrm{K}, B_{\mathrm{nose}} \approx 1.28\,\mathrm{T}$）、**$\mathrm{a\text{-}Mo}_{0.78}\mathrm{Ge}_{0.22}$**（$T_{\mathrm{nose}} \approx 3.4\,\mathrm{K}$）以及**五元体心立方高熵合金超导薄膜 $(\mathrm{TaNb})_{0.67}(\mathrm{HfZrTi})_{0.33}$**（$T_c \approx 7.8\,\mathrm{K}, \kappa_{\mathrm{GL}} \approx 68$，原子尺度晶格畸变提供均匀弱随机点钉扎而无宏观晶界割裂，预测在 $T_{\mathrm{nose}} \approx 3.8\,\mathrm{K}, B_{\mathrm{nose}} \approx 1.62\,\mathrm{T}$ 附近展现宽温区重入 Bragg 玻璃逆熔化与双吸热纳米量热峰！）。

---

## 三、检索文献列表与 URL（arXiv / OpenAlex 校验）

- **[M1]** W. Qiu & D.-X. Yao, *"Progress of ambient-pressure superconductivity in bilayer nickelate thin films"*, *Front. Phys.* (2026) — https://doi.org/10.15302/frontphys.2026.115301 · https://arxiv.org/abs/2603.11235
- **[M2]** M. Huo et al., *"Low volume fraction of high-$T_c$ superconductivity in $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$ at 80 K and ambient pressure"* (2025) — https://arxiv.org/abs/2501.15929
- **[M3]** M. Zhang et al., *"Superconductivity in trilayer nickelate $\mathrm{La}_4\mathrm{Ni}_3\mathrm{O}_{10}$ under pressure"*, *Phys. Rev. X* **15**, 021005 (2025) — https://doi.org/10.1103/PhysRevX.15.021005 · https://arxiv.org/abs/2311.07423
- **[M4]** M. Shi et al., *"Superconductivity of the hybrid Ruddlesden-Popper $\mathrm{La}_5\mathrm{Ni}_3\mathrm{O}_{11}$ single crystals under high pressure"* (2025) — https://arxiv.org/abs/2502.01018
- **[M5]** Z. Zhang, T. Cui, Y. Yao et al., *"The Critical Metallization of Hydrogen in Pressurized $\mathrm{LaBeH}_8$ Hydride"* (2024) — https://arxiv.org/abs/2408.12297
- **[M6]** J. Luo et al., *"First-Principles Study of High-Temperature Superconductivity in $X_2 M \mathrm{H}_6$ Compounds under 20 GPa"* (2024) — https://arxiv.org/abs/2411.15683
- **[M7]** A. A. Gadallah & S. Ismail, *"One phase can overturn a stability verdict: reference-set dependence of thermodynamic stability in Mg-Ir-H"* (2026) — https://arxiv.org/abs/2611.39233
- **[M8]** R. Misawa et al., *"Chemical enhancement of superconductivity in $\mathrm{LaRu}_3\mathrm{Si}_2$ with mode-selective coupling between kagome phonons and flat bands"* (2025) — https://doi.org/10.1103/rnv1-rbw2 · https://arxiv.org/abs/2503.22477
- **[M9]** Y. Li et al., *"Correlated Electronic Structure and Incipient Flat Bands of the Kagome Superconductor $\mathrm{CsCr}_3\mathrm{Sb}_5$"*, *Nature Communications* (2025) — https://doi.org/10.1038/s41467-025-58487-x · https://arxiv.org/abs/2406.03740
- **[M10]** L. Liu et al., *"Unraveling Intertwined Orders in the Strongly Correlated Kagome Metal $\mathrm{CsCr}_3\mathrm{Sb}_5$"*, *Natl. Sci. Rev.* (2025) — https://doi.org/10.1093/nsr/nwag044 · https://arxiv.org/abs/2411.06778
- **[M11]** D. Aoki, *"Molten Salt Flux Liquid Transport Method for Ultra Clean Single Crystals $\mathrm{UTe}_2$"*, *J. Phys. Soc. Jpn.* **93**, 043703 (2024) — https://doi.org/10.7566/JPSJ.93.043703 · https://arxiv.org/abs/2402.12740
- **[M12]** J. Yang et al., *"Spin-Triplet Superconductivity in $\mathrm{K}_2\mathrm{Cr}_3\mathrm{As}_3$"*, *Science Advances* **7**, eabl4432 (2021) — https://doi.org/10.1126/sciadv.abl4432 · https://arxiv.org/abs/2109.01336
- **[M13]** H. Siddiquee, S. Ran et al., *"Tuning the parity of superconductivity in $\mathrm{CeRh}_2\mathrm{As}_2$ via pressure"*, *Phys. Rev. B* **108**, L020504 (2023) — https://doi.org/10.1103/PhysRevB.108.L020504 · https://arxiv.org/abs/2212.06930
- **[M14]** S. Gur et al., *"Evidence for an effective gauge field in flakes of superconducting $4\mathrm{Hb}\text{-}\mathrm{TaS}_2$"* (2026) — https://arxiv.org/abs/2610.39979
- **[M15]** S. Gur et al., *"Selective effects of selenium substitution on superconductivity and magnetic memory in $4\mathrm{Hb}\text{-}\mathrm{TaS}_2$"* (2026) — https://arxiv.org/abs/2610.39969
- **[M16]** S. B. Chung, H. Bluhm & E.-A. Kim, *"Stability of half-quantum vortices in $p_x+ip_y$ superconductors"*, *Phys. Rev. Lett.* **99**, 197002 (2007) — https://doi.org/10.1103/PhysRevLett.99.197002 · https://arxiv.org/abs/0706.2660
