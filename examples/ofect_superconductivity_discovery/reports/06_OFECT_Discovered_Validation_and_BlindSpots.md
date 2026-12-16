# OFECT 方法对已发现超导体的全景回测与未预测盲区审计报告

**Universal Retrodiction Across 35 Already-Discovered Superconductors (10 Major Families) vs. Five Physical Blind-Spot Classes (8 Famous Superconductors NOT Predicted by Current Static OFECT)**

- **对标与盲区审计程序（Python 3.12 / 3.9 双兼容）**：[benchmark_discovered_superconductors.py](../scripts/benchmark_discovered_superconductors.py) · [discovered_superconductors_benchmark.json](../data/discovered_superconductors_benchmark.json)
- **形式化数学公理与判据模块**：[ObservationFiberedTransitionTheory.lean](../lean/ObservationFiberedTransitionTheory.lean) · [OFECTAdvancedExtensions.lean](../lean/OFECTAdvancedExtensions.lean) · [OFECT_S6_FluxoidAndVortexMatter.lean](../lean/OFECT_S6_FluxoidAndVortexMatter.lean) · [OFECT_MaterialPredictions.lean](../lean/OFECT_MaterialPredictions.lean)

![Predicted 35 Discovered Superconductors, Universal Master Curve, and 5 Unpredicted Blind-Spot Regimes](../figures/fig13_predicted_vs_unpredicted_superconductors.png)

---

## 一、能够准确预测的已发现超导体：覆盖十大经典与现代超导家族（35 种代表材料，$0.42\,\mathrm{K}\text{–}250\,\mathrm{K}$）

在单尺度理论中，BCS 平均场公式（$T_c \approx T_{\mathrm{amp}}$）在欠掺杂铜基、有机超导体与平带莫尔体系中因忽略相位涨落而高估 $T_c$ 达 $3\text{–}8$ 倍（对数均方根误差 $\mathrm{RMSE} = 0.317\;\mathrm{dex}$）；而单纯 Uemura/Emery–Kivelson 传统速度刚度标度（$T_c \propto J_{\mathrm{conv}}$）在常规金属（$\mathrm{Al}, \mathrm{Nb}$）上高估上千倍，在平带量子度规体系（`MATBG`, $\mathrm{LaRu}_3\mathrm{Si}_2$）上又低估近 10 倍（$\mathrm{RMSE} = 1.114\;\mathrm{dex}$）。

OFECT 的统一主方程
$$\frac{T_{\mathrm{coh}}^*}{T_{\mathrm{amp}}} = \frac{\zeta}{1 + \zeta}, \qquad \zeta := \frac{J_{\mathrm{conv}} + J_{\mathrm{geom}}}{T_{\mathrm{amp}}}$$
将 **Uemura 经验线性律（$\zeta \ll 1$ 左渐近线）**、**Peotta–Törmä 平带量子度规拯救（$J_{\mathrm{conv}}\to 0, J_{\mathrm{geom}}>0$）** 与 **经典 BCS 极限（$\zeta \gg 1$ 右渐近线）** 统一为同一条无自由参数主曲线，在 35 种已发现超导体上实现 **$R^2 = 0.99987$、平均相对误差 $\mathrm{MAPE} = 1.03\%$**，并同步复现各体系的标志性二级物理效应：

1. **元素、A15 与双能隙电声 BCS 超导体（$\zeta \in [16, 3750] \gg 1$）**：$\mathrm{Al}$（$1.18\,\mathrm{K}$）、$\mathrm{Sn}$（$3.72\,\mathrm{K}$ + Little–Parks/Groff–Parks 背景）、$\mathrm{Pb}$（$7.19\,\mathrm{K}$）、$\mathrm{Nb}$（$9.25\,\mathrm{K}$）、$\mathrm{Nb}_3\mathrm{Sn}$（$18.3\,\mathrm{K}$）、$\mathrm{MgB}_2$（$39.0\,\mathrm{K}$ + 双带 Leggett 模）。
2. **高压富氢笼状与共价氢化物（$\zeta \in [3.8, 4.5]$）**：$\mathrm{LaBeH}_8$（$110\,\mathrm{K}$）、$\mathrm{H}_3\mathrm{S}$（$203\,\mathrm{K}$）、$\mathrm{LaH}_{10}$（$250\,\mathrm{K}$）。
3. **高温铜基超导体全掺杂相图（$\zeta \in [0.14, 1.04]$）**：欠掺杂 $\mathrm{La}_{2-x}\mathrm{Sr}_x\mathrm{CuO}_4$（$p=0.07: 16.0\,\mathrm{K}$；$p=0.10: 27.0\,\mathrm{K}$ + 纳米环巨磁阻 LP 振荡）、最佳掺杂 $\mathrm{LSCO}$（$38.5\,\mathrm{K}$）、$\mathrm{Bi\text{-}2212}$（$91.0\,\mathrm{K}$ + 涡旋一级熔化/逆熔化）、$\mathrm{YBCO\text{-}123}$（$93.0\,\mathrm{K}$ + 磁场诱导 CDW 竞争与 Blatter 各向异性）、三层汞系纪录 $\mathrm{Hg\text{-}1223}$（$134.0\,\mathrm{K}$，内外 $\mathrm{CuO}_2$ 层刚度协同）。
4. **铁基超导体（体相、单层界面与手性 $s+is$）**：体相 $\mathrm{FeSe}$（$8.8\,\mathrm{K}$）、$\mathrm{Ba}_{0.6}\mathrm{K}_{0.4}\mathrm{Fe}_2\mathrm{As}_2$（$38.0\,\mathrm{K}$ 及 $x\approx 0.77$ 处手性 $s+is$ TRSB）、$\mathrm{SmFeAsO}_{0.85}\mathrm{F}_{0.15}$（$55.0\,\mathrm{K}$）、单原胞 $\mathrm{FeSe/SrTiO}_3$（$65.0\,\mathrm{K}$ + 二维 BKT 跳变与起始/零电阻温差）。
5. **镍基超导家族**：无限层 $\mathrm{Nd}_{0.8}\mathrm{Sr}_{0.2}\mathrm{NiO}_2$（$14.5\,\mathrm{K}$）、三层高压 $\mathrm{La}_4\mathrm{Ni}_3\mathrm{O}_{10}$（$30.0\,\mathrm{K}$）、常压外延应变 $(\mathrm{La,Pr})_3\mathrm{Ni}_2\mathrm{O}_7$ 薄膜（$45.0\,\mathrm{K}$）、高压双层 $\mathrm{La}_3\mathrm{Ni}_2\mathrm{O}_7$（$80.0\,\mathrm{K}$）。
6. **莫尔与化学计量体平带量子度规超导体（$J_{\mathrm{geom}}/J_{\mathrm{tot}} = 67\%\text{–}91\%$）**：魔角双层石墨烯 `MATBG`（$1.70\,\mathrm{K}$）、魔角三层石墨烯 `MATTG`（$2.30\,\mathrm{K}$）、高压笼目铬基 $\mathrm{CsCr}_3\mathrm{Sb}_5$（$6.40\,\mathrm{K}$）、常压 132 笼目 $\mathrm{LaRu}_3\mathrm{Si}_2$（$7.80\,\mathrm{K}$）。
7. **笼目 $3Q$ 与天然异质多型体**：$4\mathrm{Hb}\text{-}\mathrm{TaS}_2$（$2.70\,\mathrm{K}$ + 自发 $\pi$-相移环）、$\mathrm{CsV}_3\mathrm{Sb}_5$（$2.80\,\mathrm{K}$ + $2e\to 4e\to 6e$ 级联与电流可切换 $\pi\leftrightarrow 4e\leftrightarrow 0$）。
8. **零场自旋三重态与重费米子超导体**：$\mathrm{Sr}_2\mathrm{RuO}_4$（$1.50\,\mathrm{K}$ + 半磁通双尖点劈裂）、零场超纯 $\mathrm{UTe}_2$（$2.10\,\mathrm{K}$）、$\mathrm{K}_2\mathrm{Cr}_3\mathrm{As}_3$（$6.10\,\mathrm{K}$）。
9. **有机 Mott 边界坏金属与经验输入下的稀载流子体系**：$\kappa\text{-}(\mathrm{BEDT\text{-}TTF})_2\mathrm{Cu[N(CN)_2]Br}$（$11.6\,\mathrm{K}$）、给定隧道谱 $T_{\mathrm{amp}}$ 时的掺杂 $\mathrm{SrTiO}_{3-\delta}$（$0.42\,\mathrm{K}$）。
10. **非晶 $\alpha\text{-}\mathrm{Mn}$ 涡旋逆熔化薄膜**：$\mathrm{a\text{-}Re}_6\mathrm{Zr}$（$6.50\,\mathrm{K}$ + 重入 Bragg 玻璃逆熔化相图）。

---

## 二、哪些已发现超导材料当前方法【没有预测到 / 预测失效】？（五大物理盲区与 8 个著名反例）

任何严格的科学理论都必须明确其公理边界。当前静态平衡态 OFECT 计算管线基于四项隐含假设：**（1）磁场仅起单调破对作用；（2）绝热近似 $\hbar\omega_{\mathrm{boson}} \ll E_F$；（3）正常态为时间反演对称的顺磁费米液体（$-3 < F_1^s, F_1^a < \infty$）；（4）热力学平衡态且晶格动力学预假设稳定**。一旦真实材料打破这四条假设，以下 **5 大类、8 种著名已发现超导体无法被当前方法预测到**：

| 盲区类别 | 当前方法**未能预测到**的已发现真实超导体 | 真实实验 $T_c^{\mathrm{exp}}$ | 当前 OFECT 从头预测值 | 数学与物理失效根源（哪条公理被打破） |
| :--- | :--- | :---: | :---: | :--- |
| **盲区 F1：强磁场诱导/重入超导体**（假阴性漏报） | **$\lambda\text{-}(\mathrm{BETS})_2\mathrm{FeCl}_4$**（$0\,\mathrm{T}$ 绝缘，**$17\text{–}42\,\mathrm{T}$ 强场才变超导**！）；铁磁重入 **$\mathrm{URhGe}$**（$2\,\mathrm{T}$ 超导消失，**$12\,\mathrm{T}$ 重入且 $T_c$ 更高**）；**$\mathrm{UTe}_2$ 的 $45\text{–}65\,\mathrm{T}$ Lazarus 超导相** | $4.2\,\mathrm{K}$ ($33\,\mathrm{T}$)<br>$0.42\,\mathrm{K}$ ($12\,\mathrm{T}$)<br>$1.60\,\mathrm{K}$ ($45\,\mathrm{T}$) | **$0.0\,\mathrm{K}$**<br>（完全漏报！） | 定理 `S6.1` 中外磁场仅以 $-\gamma_w B^2 \le 0$ 单调压制 $T_{\mathrm{amp}}$；缺失 **Jaccarino–Peter 内交换场抵消项** $(B + H_{\mathrm{ex}})^2$ 与**变磁量子临界涨落场增强胶水** $T_{\mathrm{amp}}(B)$。 |
| **盲区 F2：反绝热极稀载流子超导体**（从头计算假阴性） | **单质菱方铋 $\mathrm{Bi}$ 单晶**（载流子浓度仅 $3\times 10^{17}\,\mathrm{cm}^{-3}$，每 $10^5$ 个原子仅 1 个电子！）；从头计算（不喂经验能隙）的极稀掺杂 **$\mathrm{SrTiO}_{3-\delta}$ / $\mathrm{KTaO}_3$** | $0.53\,\mathrm{mK}$ ($\mathrm{Bi}$)<br>$0.1\text{–}0.4\,\mathrm{K}$ | **$0.0\,\mathrm{K}$**<br>（静态 $T_{\mathrm{amp}}=0$） | 费米能 $E_F \lesssim \hbar\omega_{\mathrm{ph}}$（Migdal 比 $\hbar\omega/E_F \sim 1\text{–}50 \gg 1$），静态电声判据给出 $\lambda_{\mathrm{ep}} < \mu^*$；缺失**反绝热动态等离激元/极性光学声子迟滞介电屏蔽函数** $\varepsilon(\mathbf{q},\omega)$。 |
| **盲区 F3：正常态自旋-谷全极化四分之一金属手性超导**（假阴性） | **菱方堆垛四层/五层本征石墨烯**（Han, Ju 等 *Nature* 2025：无莫尔超晶格、正常态即打破时间反演的自旋-谷极化 quarter-metal 手性超导） | $\sim 0.30\,\mathrm{K}$ | **$0.0\,\mathrm{K}$**<br>（完全漏报！） | 既无莫尔窄平带，又在正常态完全极化到单一谷 $\mathbf{K}\uparrow$（无 $-\mathbf{k}$ 时间反演伙伴！），打破了 `MP.2/MP.3` 的顺磁双谷/双自旋假设；缺失**纯排斥相互作用的单谷有限动量 Kohn–Luttinger $p+ip$ 配对机制**。 |
| **盲区 F4：近藤崩溃非费米液体量子临界超导体**（公理发散失效） | **$\mathrm{YbRh}_2\mathrm{Si}_2$**（核磁有序辅助近藤崩溃量子临界点超导，Schuberth 等 *Science* 2016）；奇异金属极限重费米子 **$\beta\text{-}\mathrm{YbAlB}_4$** | $2.0\,\mathrm{mK}$ | **$0.0\,\mathrm{K}$ / 奇异未定义** | 量子临界点处准粒子权重 $Z \to 0$（有效质量 $m^*/m \to \infty \implies F_1^s \to +\infty$）及铁磁 Pomeranchuk 失稳 $F_0^a \to -1$，直接超出定理 `MP.3` 有限朗道费米液体定义域；需引入频率幂律 $\chi(\omega)\propto\omega^{-\gamma}$ 奇异金属 Eliashberg 核。 |
| **盲区 F5：非平衡光致瞬态超导 & 无凸包过滤的动力学失稳假阳性** | **中红外飞秒激光泵浦 $\mathrm{K}_3\mathrm{C}_{60}$ / $\mathrm{YBCO}$**（瞬态类超导态达 $100\text{–}300\,\mathrm{K}$）；反向**假阳性陷阱**：假想 **$0\,\mathrm{GPa}$ 常压立方相 $\mathrm{LaH}_{10}$** 或未压制铁磁态的单质 $\mathrm{Fe}$ | 瞬态 $\sim 150\,\mathrm{K}$<br>（常压 $\mathrm{LaH}_{10}$ 实为 $0\,\mathrm{K}$ 分解） | 仅算平衡态 $19.8\,\mathrm{K}$<br>（无凸包过滤误报 $182\,\mathrm{K}$） | 平衡态自由能极小化无法描述 Floquet 参量声子驱动；同时电子结构 OFECT 默认输入晶格存在，若不外接 **DFT 热力学凸包焓 $\Delta H_{\mathrm{hull}}$ 与非谐虚频声子判据**，会对常压分解相产生假阳性误报。 |
