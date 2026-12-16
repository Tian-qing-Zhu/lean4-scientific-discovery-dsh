# OFECT v2.0：观测纤维化双尺度涌现相干理论的数学纵深拓展与超导前沿应用专论

**Deep Mathematical Theory (Tropical Dequantization, Dirichlet–Thomson Duality, Cellular $U(1)$ Sheaves, 2D BKT RG Flow) & Frontier Superconductivity Applications (Flat-Band Quantum Geometry, Superconducting Diode Effect, FFLO/PDW, Chiral $s+is$ TRSB & Leggett Modes, Disorder Symmetry, Little–Parks & Vortex Melting)**

- **OFECT v2.0 机器验证模块（12 项新定理，零 `sorry`，零自定义公理）**：[OFECTAdvancedExtensions.lean](../lean/OFECTAdvancedExtensions.lean)
- **OFECT v1.0 基础公理模块（15 项基础定理，零 `sorry`）**：[ObservationFiberedTransitionTheory.lean](../lean/ObservationFiberedTransitionTheory.lean)
- **原始实验基准语料**：[High-Temperature-Superconductivity-Experimental-Review.md](`High-Temperature-Superconductivity-Experimental-Review.md`)
- **数值仿真与矢量图套件（兼容 Python 3.12 与 3.9）**：[verify_advanced_ofect.py](../scripts/verify_advanced_ofect.py) · [verification_report_v2.json](../data/verification_report_v2.json)

---

## 第一部分：OFECT 的纯数学纵深理论（从离散代数模型到连续变分、层上同调与重整化流）

在 v1.0（[Abstract-Mathematical-Formulation.md](01_OFECT_v1_Abstract_Formulation.md)）中，观测泛函格、双尺度调和瓶颈方程与 $\mathbb{Z}_2$ 环路和乐是以离散极值与一阶动力学形式建立的。在 v2.0 中，我们从四个现代数学方向将 OFECT 严格提升为连续泛函与几何拓扑理论：

### 定理 M1 —— Maslov 热带退量子化、超图路径-割集强极小极大对偶与 Choquet 容量稳定性
*Lean 4 证明*：`maslov_tropical_dequantization`（[OFECTAdvancedExtensions.lean:77–139](../lean/OFECTAdvancedExtensions.lean#L77-L139)）、`menger_bottleneck_minimax_duality`（[OFECTAdvancedExtensions.lean:149–196](../lean/OFECTAdvancedExtensions.lean#L149-L196)）、`capacity_lipschitz_sandwich`（[OFECTAdvancedExtensions.lean:200–248](../lean/OFECTAdvancedExtensions.lean#L200-L248)）。

1. **热展宽/仪器平滑泛函向热带（Tropical）观测格的一致收敛（`M1A`）**：
   实际实验中有限热涨落与仪器分辨率 $\beta^{-1} > 0$ 将离散上包络平滑化为 Log-Sum-Exp 观测泛函
   $$\mathcal{O}_\beta^{\mathrm{soft}}(S; \tau) := \frac{1}{\beta}\ln\sum_{i\in S} e^{\beta\tau_i}.$$
   我们严格证明对任意非空有限域 $S$ 与任意 $\beta > 0$，成立一致夹逼误差界：
   $$\max_{i\in S}\tau_i \;\le\; \mathcal{O}_\beta^{\mathrm{soft}}(S; \tau) \;\le\; \max_{i\in S}\tau_i + \frac{\ln|S|}{\beta}, \qquad \lim_{\beta\to+\infty}\mathcal{O}_\beta^{\mathrm{soft}}(S;\tau) = \mathcal{O}_{\mathrm{onset}}(S;\tau).$$
   这从 Maslov 退量子化（Idempotent Analysis）严格解释了离散 `max-min` 渗流代数如何作为光滑实验响应曲线在分辨率极限下的热带半环不动点涌现。
2. **任意有限超图上的路径-割集无条件强极小极大对偶（`M1B`）**：
   对任意非空连通路径族 $\mathcal{G}_\Gamma$，定义其全体阻断横截割集族 $\mathcal{C}(\mathcal{G}_\Gamma) := \{c \subseteq \Omega \mid c \neq \varnothing,\;\forall \gamma\in\mathcal{G}_\Gamma,\;\gamma\cap c \neq \varnothing\}$。通过构造临界水平集横截割 $c^* = \{i \in \Omega \mid \tau_i \le T^*\}$，我们在不附加任何平面图或串并联假设的情况下证明了**强瓶颈对偶恒等式**：
   $$\max_{\gamma\in\mathcal{G}_\Gamma}\min_{i\in\gamma}\tau_i \;=\; \min_{c\in\mathcal{C}(\mathcal{G}_\Gamma)}\max_{i\in c}\tau_i.$$
   物理与一般科学含义：样本出现零电阻渗流路径的最高温度，**精确等于**能够彻底阻断两端超流的“最薄弱晶界/缺陷横截割面”上的最高局域转变温度！
3. **单调平移等变观测泛函的公理化刻画与 $L^\infty$ 非扩张稳定性（`M1C`）**：
   凡满足单调性（$\tau_1 \le \tau_2 \implies \mathcal{O}(\tau_1)\le\mathcal{O}(\tau_2)$）、平移等变性（$\mathcal{O}(\tau + c\mathbf{1}) = \mathcal{O}(\tau)+c$）与归零性（$\mathcal{O}(0)=0$）的实验判据泛函 $\mathcal{O}$，必然满足普适三明治界 $\mathcal{O}_{\mathrm{series}}(\tau) \le \mathcal{O}(\tau) \le \mathcal{O}_{\mathrm{onset}}(\tau)$ 及精确 $1$-Lipschitz 抗噪界 $|\mathcal{O}(\tau_1)-\mathcal{O}(\tau_2)| \le \|\tau_1 - \tau_2\|_\infty$。

---

### 定理 M2 —— 网络有效电导的 Dirichlet–Thomson 变分对偶与调和瓶颈第一性变分起源
*Lean 4 证明*：`dirichlet_thomson_conductance_duality`（[OFECTAdvancedExtensions.lean:264–339](../lean/OFECTAdvancedExtensions.lean#L264-L339)）。

在任意加权电导网络 $c_{ij} \ge 0$ 上定义 Dirichlet 焦耳耗散二次泛函 $\mathcal{E}_c(\phi) = \frac{1}{2}\sum_{i,j} c_{ij}(\phi_i - \phi_j)^2$：
1. **Rayleigh 单调性原理**：逐边提升局域相位耦合刚度/电导 $c_{ij} \le c'_{ij}$ 严格单调提升全局有效电导 $\mathcal{E}_c(\phi) \le \mathcal{E}_{c'}(\phi)$。
2. **OFECT 调和瓶颈主方程的精确变分推导**：将“局域配对容量通道 $c_1 > 0$”与“畴间相位输运通道 $c_2 > 0$”串联并施加单位势差 $\phi_0 = 1, \phi_2 = 0$，对内部自由度 $\phi_1 \in \mathbb{R}$ 求全局变分极小（`IsMinOn`）：
   $$\min_{\phi_1 \in \mathbb{R}}\Bigl[c_1(1 - \phi_1)^2 + c_2\phi_1^2\Bigr] = \frac{c_1 c_2}{c_1 + c_2} = \left(c_1^{-1} + c_2^{-1}\right)^{-1}, \qquad \phi_1^* = \frac{c_1}{c_1 + c_2}.$$
   这证明 OFECT v1.0 的双尺度调和主方程 $T_{\mathrm{coh}}^* = (T_{\mathrm{amp}}^{-1} + (1+\beta_B H)/J_{\mathrm{eff}})^{-1}$ 本质上是双通道串联变分算子的精确 **Schur 补（平行加法 / Parallel Sum）**。
3. **Thomson 电流对偶下界**：对满足单位功率传输 $\sum_e \Delta\phi_e I_e = 1$ 的任意电压降分布 $\Delta\phi_e$ 与无散电流流场 $I_e$，由 Cauchy–Schwarz 导出双边变分夹逼 $\bigl(\sum_e r_e I_e^2\bigr)^{-1} \le \sum_e r_e^{-1}(\Delta\phi_e)^2$。

---

### 定理 M3 —— 胞腔 $U(1)$ 规范层（Cellular Gauge Sheaf）拉普拉斯算子与层上同调受挫阻塞
*Lean 4 证明*：`cellular_u1_sheaf_gauge_and_holonomy`（[OFECTAdvancedExtensions.lean:355–407](../lean/OFECTAdvancedExtensions.lean#L355-L407)）。

在图/胞腔复形上赋以一维复向量丛（胞腔层 $\mathcal{F}(v)=\mathbb{C}$）与定向边 $U(1)$ 联络 $U_{ij} = e^{i A_{ij}}$（统一电磁矢势 $\frac{2e}{\hbar}\int_i^j \mathbf{A}\cdot d\mathbf{l}$、$d$ 波晶界 $\pi$ 相移与自旋轨道 $\varphi_0$ 相移），定义层上边缘能量（Sheaf Dirichlet Form）：
$$\mathcal{Q}_w(A, \psi) := \sum_{i,j} w_{ij}\,\bigl\|\psi_j - e^{i A_{ij}}\psi_i\bigr\|^2.$$
1. **精确局域 $U(1)$ 规范不变性**：对任意顶点规范变换 $\psi_k \mapsto e^{i\chi_k}\psi_k$ 与 $A_{ij} \mapsto A_{ij} + (\chi_j - \chi_i)$，$\mathcal{Q}_w(A', \psi') = \mathcal{Q}_w(A, \psi)$ 恒成立。
2. **任意 $N$ 元环平坦截面（$H^0(G;\mathcal{F}_A)\neq 0$）的上同调充要障碍**：若 $N$ 元环（$N \ge 1$）上存在处处非零的无受挫相干态（$\psi_{k+1} = e^{i A_k}\psi_k, \psi_k \neq 0$），通过循环置换群 `Equiv.addRight 1` 对有限乘积的不变性严格证明总和乐必平凡：
   $$\prod_{k=0}^{N-1} e^{i A_k} = 1.$$
   反之，一旦 $\prod_k e^{i A_k} \neq 1$（如三晶环 $\prod e^{i\pi} = -1$ 或外磁通 $\Phi \notin \Phi_0\mathbb{Z}$），零能全局截面 $H^0$ 严格消灭，层拉普拉斯算子最低本征值被严格抬升为正（产生自发半磁通或 Little–Parks $T_c$ 压制）。

---

### 定理 M4 —— 二维 Berezinskii–Kosterlitz–Thouless (BKT) 重整化群流首积分与普适刚度跳变保护
*Lean 4 证明*：`bkt_renormalization_group_flow`（[OFECTAdvancedExtensions.lean:420–473](../lean/OFECTAdvancedExtensions.lean#L420-L473)）。

针对二维超薄超导体（如单胞层 $\mathrm{FeSe/SrTiO}_3$、自由支撑 $\mathrm{Nd}_{0.85}\mathrm{Sr}_{0.₁₅}\mathrm{NiO}_2$ 薄膜与 $(\mathrm{La,Pr})_3\mathrm{Ni}_2\mathrm{O}_7$ 外延膜）中涡旋-反涡旋解绑驱动的相干转变，考察约化刚度偏差 $x(\ell) = \frac{\pi J(\ell)}{2 k_B T} - 1$ 与涡旋逸度 $y(\ell) \ge 0$ 随粗粒化尺度 $\ell = \ln(r/a)$ 的重整化群微分方程：
$$\frac{dx}{d\ell} = -y(\ell)^2, \qquad \frac{dy}{d\ell} = -x(\ell)\,y(\ell).$$
1. **精确双曲重整化首积分（RG First Integral）**：在 `HasDerivAt` 意义下严格证明沿任意 RG 轨线，$\frac{d}{d\ell}\bigl(x(\ell)^2 - y(\ell)^2\bigr) = 0$！
2. **束缚超流相刚度下界保护与 Nelson–Kosterlitz 普适跳变**：当初值位于超流区 $x_0 > y_0 \ge 0$（守恒量 $C^2 = x_0^2 - y_0^2 > 0$）时，红外极限下 $y(\ell)\to 0$ 且重整化刚度恒受严格正下界保护 $x(\ell) \ge C > 0$（从而在临界线终点 $x(\infty)=0$ 处呈现著名的 **Nelson–Kosterlitz 普适超流密度跳变** $k_B T_{\mathrm{BKT}} = \frac{\pi}{2} J_R(T_{\mathrm{BKT}}^-)$）。
3. **临界分界线（Separatrix）精确解析解**：在相变临界线 $x_0 = y_0 > 0$ 上，$x_{\mathrm{sep}}(\ell) = y_{\mathrm{sep}}(\ell) = \frac{x_0}{1 + x_0\ell}$ 精确满足非线性耦合 RG 微分方程并以对数慢衰减收敛至 $(0,0)$。

![Maslov Tropical Dequantization and 2D BKT Renormalization Group Phase Portrait](../figures/fig4_math_tropical_sheaf_bkt.png)

---

## 第二部分：将 OFECT v2.0 应用于超导物理的六大核心前沿

借助上述数学工具，我们将 OFECT 直接推广到原始综述之外（及深层隐含）的**六大现代超导核心现象**，且全部在 Lean 4 内核中给出零 `sorry` 严格证明：

### 前沿应用 S1 —— 平带与莫尔超导（Flat-Band & Moiré Superconductivity）：量子几何度规刚度挽救定理
*Lean 4 证明*：`flat_band_quantum_metric_rescue`（[OFECTAdvancedExtensions.lean:499–560](../lean/OFECTAdvancedExtensions.lean#L499-L560)）。

- **物理佯谬**：在魔角转角双层石墨烯（MATBG）、菱方多层石墨烯或高压双层镍基局域平带中，带宽 $W \to 0$（有效质量 $m^* \to \infty$）令态密度与局域配对温标 $T_{\mathrm{amp}}(W) = \frac{V_{\mathrm{pair}}}{W + W_0}$ 急剧升高，但传统单带费米液体刚度 $J_{\mathrm{conv}}(W) = \kappa_v W \to 0$！按传统理论平带本应彻底丧失超导相干性。
- **OFECT 量子几何推广**：引入多轨道 Bloch 波函数的 Fubini–Study 量子度规（Quantum Metric）贡献 $J_{\mathrm{geom}} = c_{\mathrm{geom}}\,g_{\mathrm{QM}}\,T_{\mathrm{amp}}(W)$，使总刚度为 $J_{\mathrm{total}}(W, g_{\mathrm{QM}}) = \kappa_v W + c_{\mathrm{geom}} g_{\mathrm{QM}} T_{\mathrm{amp}}(W)$。我们证明：
  1. **平庸几何平带坍缩（$g_{\mathrm{QM}} = 0$）**：在严格平带极限 $W = 0$ 处，尽管 $T_{\mathrm{amp}}(0) = V_{\mathrm{pair}}/W_0 > 0$，$T_{\mathrm{coh}}^*(0, 0) = 0$（相干性彻底死亡）；而在有限带宽 $W \in [0,\infty)$ 上，$T_{\mathrm{coh}}^*(W, 0)$ 在最佳折中带宽 $W^* = \sqrt{V_{\mathrm{pair}}/\kappa_v} > 0$ 处取得全局唯一超导穹顶极大值（`IsMaxOn`）！
  2. **量子度规挽救与陈数（Chern Number）拓扑刚度下界**：一旦能带具有非平庸拓扑陈数 $|C_{\mathrm{Chern}}| > 0$（由投影不等式保证 $g_{\mathrm{QM}} \ge |C_{\mathrm{Chern}}|$），即便色散完全平坦（$W = 0$），相干超导转变温度仍严格为正并满足拓扑下界：
     $$T_{\mathrm{coh}}^*(0, g_{\mathrm{QM}}) \;\ge\; \frac{c_{\mathrm{geom}}|C_{\mathrm{Chern}}|}{1 + c_{\mathrm{geom}}|C_{\mathrm{Chern}}|}\,\frac{V_{\mathrm{pair}}}{W_0} > 0.$$

---

### 前沿应用 S2 —— 超导二极管效应（Superconducting Diode Effect, SDE）与反常 $\varphi_0$ 结整流效率定理
*Lean 4 证明*：`superconducting_diode_nonreciprocity`（[OFECTAdvancedExtensions.lean:581–654](../lean/OFECTAdvancedExtensions.lean#L581-L654)）。

- **物理现象**：在同时破缺空间反演（$\mathcal{P}$）与时间反演（$\mathcal{T}$）对称性的 Rashba 超导薄膜、转角铜基/石墨烯异质结中，正向临界电流 $I_{c+}$ 与反向临界电流 $I_{c-}$ 不相等，在偏置窗口 $I_{\mathrm{bias}} \in (I_{c+}, I_{c-})$ 内呈现**单向零电阻超导、反向有阻耗散**的整流行为。
- **OFECT 精确极值定理**：由 $2\pi$ 周期热力学平衡自由能 $E(\varphi) = -I_1\cos\varphi + \frac{I_2}{2}\sin(2\varphi)$ 导出精确超流-相位关系 $I(\varphi) = \frac{dE}{d\varphi} = I_1\sin\varphi + I_2\cos(2\varphi)$：
  1. **对称性保护禁戒定理（No-Go）**：若无高次谐波与对称破缺相位差（$I_2 = 0$），即便存在任意反常相移 $\varphi_0 \neq 0$，由 $I(2\varphi_0 - \varphi) = -I(\varphi)$ 恒有 $I_{c+} = I_{c-}$（整流效率严格为零）。
  2. **闭式全局极值与精确整流效率**：当 $0 < I_2$ 且 $4 I_2 \le I_1$ 时，利用精确平方和恒等式在全体实数相位 $\varphi \in \mathbb{R}$ 上证得：
     $$I_{c+} = \max_{\varphi\in\mathbb{R}} I(\varphi) = I_1 - I_2 \quad (\varphi = \tfrac{\pi}{2}), \qquad I_{c-} = \max_{\varphi\in\mathbb{R}}\bigl(-I(\varphi)\bigr) = I_1 + I_2 \quad (\varphi = -\tfrac{\pi}{2}),$$
     且超导二极管整流效率给出无拟合近似的精确闭式解：
     $$|\eta_{\mathrm{SDE}}| := \frac{I_{c-} - I_{c+}}{I_{c-} + I_{c+}} = \frac{I_2}{I_1} > 0.$$

---

### 前沿应用 S3 —— 有限动量配对：FFLO 态与配对密度波（Pair-Density Wave, PDW）Lifshitz 相变定理
*Lean 4 证明*：`fflo_pdw_lifshitz_bifurcation`（[OFECTAdvancedExtensions.lean:670–724](../lean/OFECTAdvancedExtensions.lean#L670-L724)）。

- **物理现象**：在高塞曼场下的重费米子、铁基超导体（$\mathrm{FeSe}$、$\mathrm{KFe}_2\mathrm{As}_2$）以及铜基（$\mathrm{Bi\text{-}2212}$ 涡旋晕、$\mathrm{LBCO}$ 条纹相）中，库珀对获得非零质心动量 $q^* \neq 0$，形成空间周期调制的 FFLO 或 PDW 态 $\Delta(x) = \Delta_0\cos(q^* x)$。
- **OFECT 动量空间刚度分岔定理**：考察动量梯度刚度核 $\alpha(q) = \kappa_1(h_{\mathrm{ex}}) q^2 + \kappa_2 q^4$（$\kappa_2 > 0$）：
  1. 在 Lifshitz 三临界场以下（$\kappa_1 \ge 0$），均匀相 $q^* = 0$ 是全局唯一极小点（`IsMinOn`）。
  2. 在 Lifshitz 三临界场以上（塞曼劈裂反转梯度刚度 $\kappa_1 < 0$），$q = 0$ 失稳，全局极小分岔至非零空间调制波矢
     $$q^* = \pm\sqrt{\frac{-\kappa_1}{2\kappa_2}} \neq 0, \qquad \alpha(q^*) = -\frac{\kappa_1^2}{4\kappa_2} < 0,$$
     将空间调制超导转变温度严格抬升 $\Delta T_c^{\mathrm{PDW}} = \frac{\kappa_1^2}{4 a_0 \kappa_2} > 0$；同时驻波 PDW 序参量满足精确半周期抵消 $\Delta(x) + \Delta(x + \pi/q^*) = 0$（空间零动量均值为零，解释了为何均匀 $s$ 波约瑟夫森结测不到零动量隧穿电流，而 STM 却能直接观测到实空间配对调制！）。

![Flat-Band Quantum Metric Rescue, Superconducting Diode Effect, and FFLO/PDW Bifurcation](../figures/fig5_flatband_diode_pdw.png)

---

### 前沿应用 S4 —— 多带相位受挫、自发时间反演对称性破缺（Chiral $s + i s$）与 Leggett 集体模软化定理
*Lean 4 证明*：`multiband_trsb_and_leggett_softening`（[OFECTAdvancedExtensions.lean:746–858](../lean/OFECTAdvancedExtensions.lean#L746-L858)）。

- **与 v1.0 三晶环的深刻统一**：在过掺杂铁基砷化物 $\mathrm{Ba}_{1-x}\mathrm{K}_x\mathrm{Fe}_2\mathrm{As}_2$（$x \approx 0.7\text{–}1.0$）等三带排斥配对体系中，三个费米面能隙的相对相位 $(\theta_{12}, \theta_{23})$ 构成**动量空间中的约瑟夫森三结受挫环**：
  $$E_{3\mathrm{band}}(\theta_{12}, \theta_{23}) = J\bigl[\cos\theta_{12} + \cos\theta_{23} + \eta\cos(\theta_{12}+\theta_{23})\bigr] \quad (J > 0,\;\eta = J_{13}/J > 0).$$
- 利用精确二维三角平方和分解
  $$\cos a + \cos b + \eta\cos(a+b) = \frac{\eta}{2}\left(\frac{1}{\eta}+\cos a+\cos b\right)^2 + \frac{\eta}{2}(\sin a - \sin b)^2 - \eta - \frac{1}{2\eta},$$
  我们在整个 $\mathbb{R}^2$ 连续相位流形上严格证明：
  1. 当 $0 < \eta \le 1/2$ 时，保持时间反演对称的共线 $s_\pm$ 态 $(\pi, -\pi)$ 是 $\mathbb{R}^2$ 上的全局能量极小（`IsMinOn`）；
  2. 带间相对相位振荡的 **Leggett 集体模刚度** $\omega_L^2(\eta) = 2J(1 - 2\eta)$ 在 $\eta < 1/2$ 时严格为正，并在量子临界点 $\eta_c = 1/2$ 处**精确软化为零（$\omega_L \to 0$）**；
  3. 当 $\eta > 1/2$ 时，基态自发分岔为一对破坏时间反演对称性（$\mathcal{T}: \theta \mapsto -\theta$）的手征简并 **$s + i s$ / $s - i s$ 态** $\pm(\theta^*, \theta^*)$（其中 $\theta^* = \arccos(-\frac{1}{2\eta})$，$\sin\theta^* > 0$），其能量严格低于共线 $s_\pm$ 态达 $\frac{J(2\eta - 1)^2}{2\eta} > 0$（完美解释零外场下 $\mu$SR 自发内磁场与 Leggett 模拉曼软化实验）。

---

### 前沿应用 S5 —— Anderson 定理与非常规变号配对（$d$ 波 / $s_\pm$ 波）无序破对普适判据
*Lean 4 证明*：`impurity_pair_breaking_symmetry_criterion`（[OFECTAdvancedExtensions.lean:874–937](../lean/OFECTAdvancedExtensions.lean#L874-L937)）。

对费米面各向异性权重 $w_i > 0$（$\sum_{i=1}^K w_i = 1$）与非磁性杂质散射率 $\gamma_{\mathrm{imp}} > 0$，证明无序破对泛函满足精确方差恒等式：
$$\Gamma_{\mathrm{pb}}(\Delta) := \gamma_{\mathrm{imp}}\left[\sum_i w_i \Delta_i^2 - \left(\sum_i w_i \Delta_i\right)^2\right] = \gamma_{\mathrm{imp}}\sum_i w_i\bigl(\Delta_i - \langle\Delta\rangle_w\bigr)^2 \ge 0.$$
1. **Anderson 定理（充要条件）**：$\Gamma_{\mathrm{pb}}(\Delta) = 0 \iff \forall i,j,\;\Delta_i = \Delta_j$——非磁性杂质对各向同性传统 $s$ 波严格零破对；
2. **非常规变号超导极值敏感性**：凡满足费米面零均值对称性 $\langle\Delta\rangle_w = 0$ 的铜基 $d_{x^2-y^2}$ 波与平衡铁基/镍基 $s_\pm$ 波，$\Gamma_{\mathrm{pb}}(\Delta) = \gamma_{\mathrm{imp}}\langle\Delta^2\rangle_w$ 达到 **100% 最大破对饱和率**，解释了为何微量非磁性 $\mathrm{Zn}$ 掺杂即可迅速压制铜基与铁基/镍基 $T_c$。

---

### 前沿应用 S6 —— Little–Parks 磁通量子半整尖点振荡与涡旋晶格一级熔化潜热定律
*Lean 4 证明*：`little_parks_and_vortex_melting_clausius`（[OFECTAdvancedExtensions.lean:952–1003](../lean/OFECTAdvancedExtensions.lean#L952-L1003)）。

1. **全整数绕数扇区上的 Little–Parks 尖点下界**：对介观超导环转变温度压制 $\delta T_c(\phi, n) = \Lambda_{\mathrm{LP}}(\phi - n)^2$（$\phi = \Phi/\Phi_0, n \in \mathbb{Z}$），在整数磁通 $\phi = m$ 处压制严格为 $0$；而在半整数磁通 $\phi = m + \frac{1}{2}$ 处，利用奇数平方下界 $(2(m-n)+1)^2 \ge 1$ 严格证明对**一切整数绕数 $n \in \mathbb{Z}$** 均有 $\delta T_c(m+\frac{1}{2}, n) \ge \frac{\Lambda_{\mathrm{LP}}}{4} > 0$，且在 $n = m$ 与 $n = m+1$ 简并交界处形成不可微周期尖点。
2. **涡旋晶格一级熔化 Clausius–Clapeyron 潜热**：沿涡旋固体与涡旋液体自由能相等的一级相变线 $H_m(T)$，严格导出熔化潜热 $L = T_m(S_{\mathrm{liq}} - S_{\mathrm{sol}}) = -T_m \frac{dH_m}{dT}(M_{\mathrm{liq}} - M_{\mathrm{sol}}) > 0$（直接对应实验综述 [High-Temperature-Superconductivity-Experimental-Review.md:80](`High-Temperature-Superconductivity-Experimental-Review.md#L80`) 中无孪晶 YBCO 涡旋熔化量热潜热实验）。

![Multi-Band TRSB & Leggett Mode, Impurity Pair-Breaking Symmetry, and Little-Parks Oscillations](../figures/fig6_trsb_leggett_disorder_lp.png)
