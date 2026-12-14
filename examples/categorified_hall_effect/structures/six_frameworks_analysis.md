# 有限温度量子 Hall 响应的跨六大数学框架函子结构谱系、五大拓扑阻碍与泛极小可观测商专论

> **任务归属**：`task-50` (`M1 [Gemini] 跨六大数学框架文献核验与函子结构谱系分析`) ｜ **专职角色**：`math-structure-atlas`
> **文献基座**：基于 [`verified_bibliography.md`](./verified_bibliography.md) 与 [`verified_bibliography.json`](./verified_bibliography.json) 中经 `HTTP 200` 权威核验的 **33 篇原始文献**（六大方向新增 28 篇 + 首轮基线 5 篇），在首轮 `Categorical-Hall.tex` 之上构建完整的跨框架范畴化公理体系与定理级严格证明。

---

## 零、物理量纲、符号约定与核心问题界定（Conventions & Problem Statement）

为保持与微观多体线性响应及首轮基准工作完全自洽，全篇固定如下几何与物理约定：

1. **几何与基本常数**：固定二维有向环面（或周期矩形）面积 $\mathcal{A} = L_x L_y > 0$（右手定向 $\mathrm{d}x \wedge \mathrm{d}y$，布里渊环面 $M = \mathbb{T}^2$ 定向 $\mathrm{d}k_x \wedge \mathrm{d}k_y$，边界扭转磁通环面 $\mathbb{T}^2_\theta$ 满足 $\theta_i = e L_i a_i / \hbar$）；电子电荷为 $-e$（$e > 0$），普朗克常数 $h = 2\pi\hbar$，电导量子 $G_0 := \frac{e^2}{h} = \frac{e^2}{2\pi\hbar}$；逆温度 $\beta = \frac{1}{k_B T} \in (0,\infty)$，化学势 $\mu \in \mathbb{R}$，绝热开关频率正则化参数 $\eta > 0$。
2. **外场探针与因果 Kubo 响应**：对耦合于同一均匀二维矢势探针 $a = (a_x, a_y) \in U \subset \mathbb{R}^2$（$0 \in U$）的系统 $X$，外加电场 $E = -\dot{a} = i z a$（对应 $a(t) \propto e^{-izt}, \operatorname{Im} z > 0$）。总电流算符与抗磁接触算符由在 $a=0$ 处的协变探针导数给出（详见 §1.4 与 §3.1）：
   $$J_{i,X} := -\bigl(\nabla^{\operatorname{End}}_i H_X\bigr)(0), \qquad D_{ij,X} := \frac{1}{2}\Bigl(\bigl(\nabla^{\operatorname{End}}_i \nabla^{\operatorname{End}}_j + \nabla^{\operatorname{End}}_j \nabla^{\operatorname{End}}_i\bigr) H_X\Bigr)(0).$$
   记巨正则生成元 $K_X := H_X(0) - \mu\widehat{N}_X$（其中 $[H_X(a), \widehat{N}_X] = 0$），配分函数 $Z_X = \operatorname{Tr}(e^{-\beta K_X})$，Gibbs 态 $\rho_X = Z_X^{-1} e^{-\beta K_X}$，期望泛函 $\omega_X(O) = \operatorname{Tr}(\rho_X O)$（取**物理普通迹**，而非超迹）。有限体积电导张量与反对称电 Hall 响应定义为（`[Kubo1957]`）：
   $$\chi^R_{ij}(z) = \frac{i}{\hbar}\int_0^\infty e^{izt}\,\omega_X\!\bigl([J_i(t), J_j]\bigr)\,\mathrm{d}t, \qquad \sigma_{ij}(z) = \frac{\chi^R_{ij}(z) - \omega_X(D_{ij})}{iz\mathcal{A}}, \qquad \mathcal{K}_{\beta,\mu,\eta}(X) := \frac{1}{2}\bigl[\sigma_{yx}(i\eta) - \sigma_{xy}(i\eta)\bigr].$$
   在 $H_X(0)$ 与 $\widehat{N}_X$ 的共同本征基 $\{|n\rangle\}$（本征值 $E_n, N_n$，Gibbs 权重 $p_n = Z_X^{-1} e^{-\beta(E_n - \mu N_n)}$）下，抗磁项因协变对称性消去（当参考探针联络平坦时 $D_{xy} = D_{yx}$），配对正逆跃迁后得到精确 Lehmann 谱求和：
   $$\mathcal{K}_{\beta,\mu,\eta}(X) = \frac{2\hbar}{\mathcal{A}}\sum_{E_b > E_a} \frac{(p_a - p_b)\operatorname{Im}\!\bigl[(J_y)_{ab}(J_x)_{ba}\bigr]}{(E_b - E_a)^2 + (\hbar\eta)^2} = -\frac{2\hbar}{\mathcal{A}}\sum_{E_b > E_a} \frac{(p_a - p_b)\operatorname{Im}\!\bigl[(J_x)_{ab}(J_y)_{ba}\bigr]}{(E_b - E_a)^2 + (\hbar\eta)^2}.$$
3. **核心结构性问题**：在正温度 $T > 0$（$0 < \beta < \infty$）下，哪些数学范畴保留了预测 $\mathcal{K}_{\beta,\mu,\eta}(X)$（及其热力学直流极限 $\sigma_H^{\mathrm{dc}}(\beta,\mu;X) = \lim_{\eta\downarrow 0}\lim_{\mathcal{A}\to\infty} \mathcal{K}_{\beta,\mu,\eta}(X_{\mathcal{A}})$）所需的**充分必要信息**？传统零温拓扑相分类所依赖的算子代数 $K_0$/循环上同调、可逆拓扑配边/微分上同调、酉模张量范畴（UMTC）/Witt 群、基态绝热向量丛，以及开放系统 CPTP 信道/混合态 Uhlmann 和乐，在 $T > 0$ 时究竟在哪个精确代数环节失效？其**泛极小可观测商（Universal Minimal Observable Quotient）**是什么？

---

## 第一章：六大数学框架的严格范畴化定义（Exact Categorical Definitions）

本章逐一对横跨算子代数、微分拓扑、高阶融合范畴、微分几何喷流丛、量子信息信道与调和分析测度论的六大框架，给出完整的对称/编织幺半范畴五元组定义 $(\operatorname{Ob}, \operatorname{Mor}, \otimes, \text{Grading/Braiding}, \mathbf{1})$。

### 1.1 框架 I：算子代数、非交换几何、KMS 态与循环上同调（$\mathsf{C^*Dyn}_{\mathrm{KMS},\nabla}$ 与 $\mathsf{C^*Morita}$）

基于 Connes `[Connes1985]`、Bellissard–van Elst–Schulz-Baldes `[BVESB1994]`、Schulz-Baldes–Teufel `[SBT2013]`、Rieffel `[Rieffel1974a,b]` 与 Laca–Neshveyev `[LN2004]`，必须严格区分**带空间探针导子的 KMS $C^*$-动力系统群胚** $\mathsf{C^*Dyn}_{\mathrm{KMS},\nabla}$ 与**裸算子代数 Morita 双范畴** $\mathsf{C^*Morita}$：

- **对象（Objects of $\mathsf{C^*Dyn}_{\mathrm{KMS},\nabla}$）**：五元组 $\mathfrak{A} = (\mathcal{A}, \mathcal{A}_\infty, \alpha, (\partial_1,\partial_2,\tau), \omega_{\beta,\mu})$，其中：
  1. $\mathcal{A} = \mathcal{A}^{(0)} \oplus \mathcal{A}^{(1)}$ 为含单位元（$\mathbb{Z}_2$-分次）$C^*$-代数（如无序磁平移交叉积 $C(\Omega)\rtimes_{\theta}\mathbb{Z}^2$ 或多体 CAR 费米代数）；
  2. $\mathcal{A}_\infty \subset \mathcal{A}$ 为在全纯函数演算下封闭的稠密 Fréchet 光滑子代数；
  3. $\alpha: \mathbb{R} \to \operatorname{Aut}_{\mathbb{Z}_2}(\mathcal{A})$ 为强连续偶单参数巨正则时间演化自同构群（有限维情形下 $\alpha_t(O) = e^{itK_X/\hbar} O e^{-itK_X/\hbar}$）；
  4. $\partial_1, \partial_2: \mathcal{A}_\infty \to \mathcal{A}_\infty$ 为与外矢势探针/非交换动量共轭的偶 $^*$-导子（有限体积下对应 $\partial_i O = \frac{i}{\hbar}[X_i, O]$ 或磁通导数），$\tau$ 为 $\partial_i$-不变（$\tau\circ\partial_i = 0$）的忠实半有限下半连续迹（单位面积迹）；
  5. $\omega_{\beta,\mu}$ 为 $(\mathcal{A},\alpha)$ 在逆温度 $\beta$ 下的偶 $(\alpha,\beta)$-KMS 平衡态，即对一切 $\alpha$-解析元 $A,B \in \mathcal{A}_{\mathrm{anal}}$ 满足 KMS 边界条件：
     $$\omega_{\beta,\mu}\!\bigl(A\,\alpha_{i\hbar\beta}(B)\bigr) = \omega_{\beta,\mu}(BA).$$
- **态射（Morphisms）**：
  - *在 $\mathsf{C^*Dyn}_{\mathrm{KMS},\nabla}$ 中*：保分次含单位元 $^*$-同构 $\Phi: \mathcal{A}_1 \xrightarrow{\sim} \mathcal{A}_2$，满足 $\Phi(\mathcal{A}_{1,\infty}) = \mathcal{A}_{2,\infty}$，且同时交织动力学 $\Phi \circ \alpha^{(1)}_t = \alpha^{(2)}_t \circ \Phi$、空间探针导子 $\Phi \circ \partial_i^{(1)} = \partial_i^{(2)} \circ \Phi$（$i=1,2$）、面积迹 $\tau_2 \circ \Phi = \tau_1$ 与 KMS 态 $\omega_2 \circ \Phi = \omega_1$。
  - *在裸 Morita 双范畴 $\mathsf{C^*Morita}$ 中（`[Rieffel1974a,b]`）*：1-态射为满 Hilbert $C^*$-双模（imprimitivity bimodules）${}_{\mathcal{A}_1}\mathcal{E}_{\mathcal{A}_2}$，2-态射为双模酉同构。虽由 `[LN2004]` 可在附加准自由动力学等变双模上诱导 KMS 单纯形映射，但裸 Morita 等价将一切有限维全矩阵代数 $M_n(\mathbb{C})$ 均等同于 $\mathbb{C}$，彻底遗忘能谱标度与探针导子 $(\partial_1,\partial_2)$。
- **幺半张量积（Monoidal Tensor Product）**：
  - *多体层堆叠*：最小（空间）$\mathbb{Z}_2$-分次 $C^*$-张量积 $\mathfrak{A}_1 \widehat{\otimes} \mathfrak{A}_2$，动力学为 $\alpha^{(1)}_t \widehat{\otimes} \alpha^{(2)}_t$，导子为 $\partial_i^{(1)}\widehat{\otimes}\mathrm{id} + \mathrm{id}\widehat{\otimes}\partial_i^{(2)}$，平衡态为乘积 KMS 态 $\omega_1 \widehat{\otimes} \omega_2$。
  - *单粒子独立能带代数*：直和 $\mathcal{A}_1 \oplus \mathcal{A}_2$，配以直和迹 $\tau_1 + \tau_2$（对应二次量子化 Fock 代数的分次张量积）。
- **分次与编织（Grading & Braiding）**：$\mathbb{Z}_2$ 费米宇称算子 $\gamma_{\mathcal{A}}$（$\gamma_{\mathcal{A}}^2 = \mathrm{id}$），对称幺半换位为 Koszul 超编织 $\sigma(A \widehat{\otimes} B) = (-1)^{|A||B|} B \widehat{\otimes} A$；物理流算符与 KMS 态均位于偶部分 $|A|=0$。
- **单位元（Unit）**：$\mathbf{1}_{\mathrm{C^*}} = (\mathbb{C}, \mathbb{C}, \mathrm{id}, (0,0,\mathrm{id}_{\mathbb{C}}), \mathrm{id}_{\mathbb{C}})$。

---

### 1.2 框架 II：可逆拓扑场论、几何配边与微分上同调（$\mathsf{Bord}_3^{\mathrm{Spin}^c}$、$\mathsf{Bord}_{3,\mathrm{geom}}^{U(1)}$ 与 $\widehat{H}^4$）

基于 Atiyah `[Atiyah1988]`、Simons–Sullivan `[SS2008]`、Freed–Hopkins `[FH2013, FH2021]`、Bradlyn–Read `[BR2015]` 与 Gromov–Abanov `[GA2014]`，配边框架分为**纯拓扑配边范畴**与**携带联络及黎曼/Newton–Cartan 标架的几何配边范畴**：

- **对象（Objects）**：
  - *拓扑配边 $\mathsf{Bord}_3^{\mathrm{Spin}^c}(BU(1))$*：闭有向 $2$-维流形 $\Sigma$，配备 $\mathrm{Spin}^c$ 结构（将费米子自旋与电荷奇偶锁定：$(-1)^F \leftrightarrow e^{i\pi Q}$）及到分类空间 $BU(1)$ 的连续映射。
  - *几何配边 $\mathsf{Bord}_{3,\mathrm{geom}}^{U(1)}$（`[FH2013]`, `[BR2015]`）*：四元组 $(\Sigma, g_\Sigma, P \to \Sigma, A)$，其中 $g_\Sigma$ 为面积为 $\mathcal{A}$ 的空间黎曼度规（或空间 Cartan 二元标架 $e^a_i$），$(P, A)$ 为带联络 $A \in \Omega^1(P; i\mathbb{R})$ 的主 $U(1)$-丛（单纯层 $B_\nabla U(1)$ 上的几何对象）。
- **态射（Morphisms）**：连接 $\Sigma_{\mathrm{in}}$ 与 $\Sigma_{\mathrm{out}}$ 的紧致 $3$-维 $\mathrm{Spin}^c$ 配边流形 $W$（在几何范畴中携带三维欧氏度规/Newton–Cartan 时空结构 $(g_W, \tau_\mu, e^a_\mu)$ 及延拓联络 $A_W$，模去固定边界的保结构微分同胚）。特别地，有限温度巨正则配分函数对应闭三维几何流形 $W_{\beta,\mu} = \Sigma \times S^1_{\hbar\beta}$，其中虚时圆周具有确定黎曼周长 $L_\tau = \hbar\beta$ 及复化化学势绕行和乐 $\operatorname{Hol}_{S^1_{\hbar\beta}}(A) = e^{\beta\mu} e^{i\theta_\tau}$。
- **幺半张量积（Monoidal Tensor Product）**：
  - *源配边范畴*：流形无交并 $\Sigma_1 \sqcup \Sigma_2$；
  - *场论函子范畴 $\mathsf{IFT}_3 = \operatorname{Fun}^\otimes_{\mathrm{RP}}(\mathsf{Bord}_3^{\mathrm{Spin}^c}, \mathsf{sLine}_{\mathbb{C}})$*：场论逐点张量积 $(Z_1 \otimes Z_2)(W) := Z_1(W) \widehat{\otimes} Z_2(W)$，物理上对应**独立层堆叠**（配分函数相乘、自由能与响应系数相加），在零温有能隙极限下同伦等价于 Thom 谱的 Anderson 对偶阿贝尔群 $(I_{\mathbb{Z}}MT\mathrm{Spin}^c)^4$（`[FH2021]`），其含背景联络的几何精细化落入 Simons–Sullivan 常微分上同调群 $\widehat{H}^4(B\mathrm{Spin}^c)$（`[SS2008]`）。
- **分次与编织（Grading & Braiding）**：源范畴为无交并对称换位；目标范畴 $\mathsf{sLine}_{\mathbb{C}}$（一维 $\mathbb{Z}_2$-分次复超线空间）携带 Koszul 超换位 $v \otimes w \mapsto (-1)^{|v||w|} w \otimes v$ 及反射正性（Wick 旋转幺正性）对合（`[FH2021]`）。
- **单位元（Unit）**：源范畴为空流形 $\varnothing$；场论阿贝尔群中为平凡场论 $Z_{\mathrm{triv}}(W) \equiv 1 \in \mathbb{C}$。

---

### 1.3 框架 III：拓扑序高阶范畴：UMTC、Witt 群与 $U(1)$-交叉编织范畴（$\mathsf{UMTC}$、$\mathcal{W}$ 与 $\mathsf{UMTC}_{U(1)}^\times$）

基于 Kitaev `[Kitaev2006]`、Davydov–Müger–Nikshych–Ostrik `[DMNO2013]`、Kong–Wen `[KW2014]`、Barkeshli–Bonderson–Cheng–Wang `[BBCW2019]` 及 Wen–Zee `[WZ1992]`，描述 $2+1$ 维内禀拓扑序与对称性富集拓扑序（SET）的三层代数结构如下：

- **对象（Objects）**：
  1. *裸拓扑序 2-范畴 $\mathsf{UMTC}$（`[Kitaev2006]`）*：酉模张量范畴 $\mathcal{C}$（有限半单刚性 $\mathbb{C}$-线性酉编织融合范畴，简单对象集 $\operatorname{Irr}(\mathcal{C})$ 有限，具有正量子维数 $d_a > 0$、拓扑自旋 $\theta_a \in U(1)$ 及非退化模 $S$-矩阵；费米系统取基于 $\mathsf{sVec}$ 的超模张量范畴，含透明局域费米子 $f, \theta_f = -1$）；
  2. *Witt 等价群 $\mathcal{W}$（`[DMNO2013]`）*：非退化编织融合范畴模去 Drinfeld 中心子幺半群 $\{\mathcal{Z}(\mathcal{A})\}$ 所得阿贝尔群中的等价类 $[\mathcal{C}] \in \mathcal{W}$；
  3. *$U(1)$-交叉编织张量范畴 $\mathsf{UMTC}_{U(1)}^\times$（`[BBCW2019]`）*：以对称群 $G = U(1)$ 分次的酉融合范畴 $\mathcal{C}_{U(1)}^\times = \bigoplus_{\phi \in U(1)} \mathcal{C}_\phi$，其中 $\mathcal{C}_0 = \mathcal{C}$ 为体任意子范畴，$\mathcal{C}_\phi$ 为携带外加磁通 $\phi \in U(1)$ 的外禀缺陷（flux/vison defects）扇区，配备 $U(1)$ 群作用及交叉编织同构 $c_{x,y}: x \otimes y \xrightarrow{\sim} {}^{\phi}y \otimes x$（$x \in \mathcal{C}_\phi$）。其中 $2\pi$-磁通绝热插入所诱导的体阿贝尔任意子（vison $v \in \mathcal{C}_0$）通过互编织相位 $M_{a,v} = e^{2\pi i q_a}$ 编码任意子分数电荷 $q_a \in \mathbb{R}/\mathbb{Z}$。
- **态射（Morphisms）**：
  - 在 $\mathsf{UMTC}$ / $\mathsf{UMTC}_{U(1)}^\times$ 中：保编织与酉结构的幺半范畴等价（及保 $U(1)$-分次与交叉编织的等变等价，2-态射为酉幺半自然同构）；
  - 在有能隙畴壁双范畴中（诱导 Witt 群 $\mathcal{W}$）：可逆或含 Lagrangian 代数的双模范畴 ${}_{\mathcal{C}_1}\mathcal{M}_{\mathcal{C}_2}$（`[DMNO2013]`, `[KW2014]`）。
- **幺半张量积（Monoidal Tensor Product）**：
  - 玻色拓扑序堆叠：Deligne 张量积 $\mathcal{C}_1 \boxtimes \mathcal{C}_2$；
  - 费米拓扑序堆叠：相对凝聚张量积 $\mathcal{C}_1 \boxtimes_{\mathsf{sVec}} \mathcal{C}_2$（凝聚对角费米子对 $f_1 \boxtimes f_2$）；
  - 对 $U(1)$-交叉扩张：纤维化对角磁通张量积 $(\mathcal{C}_1 \boxtimes_{U(1)} \mathcal{C}_2)_\phi := (\mathcal{C}_1)_\phi \boxtimes (\mathcal{C}_2)_\phi$（物理含义为两层共同耦合于**同一外加电磁磁通** $\phi$！）。
- **分次与编织（Grading & Braiding）**：内部携带任意子非退化编织 $c_{a,b}: a \otimes b \xrightarrow{\sim} b \otimes a$ 及 $U(1)$ 磁通交叉编织；外部层堆叠携带对称（或 $\mathsf{sVec}$-相对）换位。
- **单位元（Unit）**：玻色情形为 $\mathsf{Vec}_{\mathbb{C}}$（或平凡 $U(1)$-SPT 扩张 $\mathsf{Vec}_{U(1),\mathrm{triv}}^\times$）；费米情形为 $\mathsf{sVec}_{\mathbb{C}}$；Witt 群中为一切可开有能隙边界的中心类 $[\mathcal{Z}(\mathcal{A})] = 0 \in \mathcal{W}$。

---

### 1.4 框架 IV：纤维化范畴、Ehresmann 绝热联络与探针 2-喷流（$\mathsf{CovSys}_B$、$\mathsf{Jet}^2\mathsf{Hall}_{\mathcal{A}}$ 与 $\mathsf{CovBand}_{\mathbb{T}^2}$）

基于 TKNN `[TKNN1982]`、Simon `[Simon1983]`、Niu–Thouless–Wu `[NTW1985]`、Avron–Seiler–Yaffe `[ASY1987]` 并严格协变化首轮 `Categorical-Hall.tex` 中的固定探针群胚 $\mathsf{Hall}_{\mathcal{A}}$，我们构建消除朴素标架缺陷（见 §3.1）的**协变探针系统范畴** $\mathsf{CovSys}_B$ 与 **2-喷流群胚** $\mathsf{Jet}^2\mathsf{Hall}_{\mathcal{A}}$：

- **对象（Objects）**：
  1. *协变探针多体系统范畴 $\mathsf{CovSys}_B$*（基流形 $(B, 0)$ 为光滑外矢势探针邻域 $U \subset \mathbb{R}^2_a$ 或全局磁通扭转环面 $\mathbb{T}^2_\theta$，固定面积 $\mathcal{A}$）：四元组 $X = (\mathcal{E}_X \to B, \nabla^{\mathcal{E}_X}, \widehat{N}_X, H_X)$，其中：
     - $\mathcal{E}_X \to B$ 为非零有限维（$\mathbb{Z}_2$-分次）Hermite 向量丛；
     - $\nabla^{\mathcal{E}_X}$ 为 $\mathcal{E}_X$ 上的**酉 Ehresmann 参考探针联络**（即保持 Hermite 内积与 $\mathbb{Z}_2$ 宇称，对由固定外围 Hilbert 空间平凡化的物理系统，其曲率平坦 $F_{\nabla^{\mathcal{E}_X}} = 0$）；
     - $\widehat{N}_X \in \Gamma(B, \operatorname{End}^{\mathrm{sa,even}}(\mathcal{E}_X))$ 为谱在 $\mathbb{Z}$ 中且关于 $\nabla^{\mathcal{E}_X}$ 平行的粒子数算符（$\nabla^{\operatorname{End}}_i \widehat{N}_X = 0$，费米宇称为 $(-1)^{\widehat{N}_X}$）；
     - $H_X \in \Gamma_{C^2}(B, \operatorname{End}^{\mathrm{sa,even}}(\mathcal{E}_X))$ 为偶自伴 $C^2$ 哈密顿量截面，满足逐点电荷守恒 $[H_X(a), \widehat{N}_X(a)] = 0$。
  2. *基点 $a=0$ 处的线性响应 2-喷流群胚 $\mathsf{Jet}^2\mathsf{Hall}_{\mathcal{A}}$*：五元组 $\Xi = (\mathcal{H}, \widehat{N}, H_0, (J_x, J_y), D_{ij})$，其中 $\mathcal{H}$ 为有限维 $\mathbb{Z}_2$-分次复 Hilbert 空间，$\widehat{N}, H_0, J_i, D_{ij} \in \operatorname{End}^{\mathrm{sa,even}}(\mathcal{H})$ 均与 $\widehat{N}$ 对易且 $D_{xy} = D_{yx}$。协变 2-喷流截断函子 $\mathfrak{j}^2_0: \mathsf{CovSys}_B \to \mathsf{Jet}^2\mathsf{Hall}_{\mathcal{A}}$ 定义为：
     $$\mathfrak{j}^2_0(X) := \Bigl(\mathcal{E}_X|_0,\; \widehat{N}_X(0),\; H_X(0),\; J_{i,X} = -\bigl(\nabla^{\operatorname{End}}_i H_X\bigr)(0),\; D_{ij,X} = \tfrac{1}{2}\bigl(\{\nabla^{\operatorname{End}}_i, \nabla^{\operatorname{End}}_j\} H_X\bigr)(0)\Bigr).$$
  3. *洁净协变能带范畴 $\mathsf{CovBand}_{\mathbb{T}^2}$*：在布里渊环面 $M = \mathbb{T}^2$ 上的有限孤立能带族 $\{(E_b \to \mathbb{T}^2, \nabla_b, \epsilon_b)\}_{b=1}^m$，其中 $(E_b, \nabla_b)$ 为由外围平坦参考丛诱导投影 Berry 联络 $\nabla_b = P_b \circ \nabla^{\mathrm{amb}}|_{E_b}$ 的 Hermite 本征丛（`[Simon1983]`, `[ASY1987]`），$\epsilon_b \in C^\infty(\mathbb{T}^2, \mathbb{R})$ 为色散函数。
- **态射（Morphisms）**：
  - *在 $\mathsf{CovSys}_B$ 中*：覆盖 $\mathrm{id}_B$ 的偶酉向量丛同构 $W: \mathcal{E}_X \xrightarrow{\sim} \mathcal{E}_Y$，**同时保持**粒子数 $W \widehat{N}_X W^* = \widehat{N}_Y$、哈密顿量族 $W H_X W^* = H_Y$ **以及酉探针联络** $W \circ \nabla^{\mathcal{E}_X} = \nabla^{\mathcal{E}_Y} \circ W$（即 $\nabla^{\operatorname{Hom}} W = 0$）。当两端皆取平坦常值平凡化 $\nabla = \mathrm{d}$ 时，$\mathrm{d}W = 0$ 精确退化为 `Categorical-Hall.tex` 中独立于 $a$ 的常值酉算符 $U$；当允许参数依赖标架变换 $W(a)$ 时，必须同步将联络推前为 $\nabla' = W \circ \nabla \circ W^*$！
  - *在 $\mathsf{Jet}^2\mathsf{Hall}_{\mathcal{A}}$ 中*：单个偶酉同构 $U: \mathcal{H}_X \xrightarrow{\sim} \mathcal{H}_Y$，满足 $U(\widehat{N}_X, H_{0,X}, J_{i,X}, D_{ij,X})U^* = (\widehat{N}_Y, H_{0,Y}, J_{i,Y}, D_{ij,Y})$。两者均为**群胚（Groupoids）**。
  - *在 $\mathsf{CovBand}_{\mathbb{T}^2}$ 中*：允许能带指标置换 $\pi$ 的覆盖 $\mathrm{id}_{\mathbb{T}^2}$ 的保度量、保联络（$U_b \circ \nabla_b = \nabla'_{\pi(b)} \circ U_b$）且保能量（$\epsilon'_{\pi(b)} = \epsilon_b$）的酉丛同构族 $\{U_b: E_b \xrightarrow{\sim} E'_{\pi(b)}\}$。
- **幺半张量积（Monoidal Tensor Product）**：
  - 在 $\mathsf{CovSys}_B$ 与 $\mathsf{Jet}^2\mathsf{Hall}_{\mathcal{A}}$ 上（同面积独立多体层堆叠 $\boxtimes$）：丛与联络取分次张量积 $(\mathcal{E}_X \widehat{\otimes} \mathcal{E}_Y, \nabla^{\mathcal{E}_X}\widehat{\otimes}\mathrm{id} + \mathrm{id}\widehat{\otimes}\nabla^{\mathcal{E}_Y})$，算符取 Leibniz 加和：
    $$H_{X\boxtimes Y} = H_X \widehat{\otimes} I + I \widehat{\otimes} H_Y, \qquad \widehat{N}_{X\boxtimes Y} = \widehat{N}_X \widehat{\otimes} I + I \widehat{\otimes} \widehat{N}_Y \implies J_{i,X\boxtimes Y} = J_{i,X}\widehat{\otimes}I + I\widehat{\otimes}J_{i,Y}.$$
  - 在 $\mathsf{CovBand}_{\mathbb{T}^2}$ 上（单粒子独立层叠加 $\oplus$）：能带族无交并（丛直和），在能带交叉处保留各自独立块标签，经费米 Fock 二次量子化函子 $\mathcal{F}_{\mathrm{Fock}}(V \oplus W) \cong \mathcal{F}_{\mathrm{Fock}}(V) \widehat{\otimes} \mathcal{F}_{\mathrm{Fock}}(W)$ 精确映射为多体堆叠 $\boxtimes$。
- **分次与编织（Grading & Braiding）**：费米宇称 $(-1)^{\widehat{N}}$ 与 Koszul 对称换位 $v \otimes w \mapsto (-1)^{|v||w|} w \otimes v$；因 $H, \widehat{N}, J_i, D_{ij}$ 皆为偶算符，不同层流算符严格对易 $[J_{i,X}\widehat{\otimes}I, I\widehat{\otimes}J_{j,Y}] = 0$。
- **单位元（Unit）**：$\mathbf{1}_{\mathrm{Cov}} = (B \times \mathbb{C}, \mathrm{d}, 0, 0)$（及 $\mathsf{CovBand}_{\mathbb{T}^2}$ 中的空能带族 $\varnothing$）。

---

### 1.5 框架 V：开放量子信道、相对熵变分截面与混合态 Uhlmann 主丛（$\mathsf{OpenQSys}_{\mathrm{CPTP}}$ 与 $\mathsf{Dens}_{++}(M)$）

基于 Lindblad `[Lindblad1976]`、Avron–Fraas–Graf–Kenneth `[AFGK2011]`、Uhlmann `[Uhlmann1986]`、Budich–Diehl `[BD2015]` 与 Baez–Fritz `[BF2014]`：

- **对象（Objects）**：
  1. *开放量子态与信道范畴 $\mathsf{OpenQSys}_{\mathrm{CPTP}}$*：偶密度算符对 $(\mathcal{H}_X, \rho_X)$（$\rho_X \in \mathcal{D}^{\mathrm{even}}(\mathcal{H}_X)$，$\rho_X \ge 0, \operatorname{Tr}\rho_X = 1$），或带探针依赖 Lindblad 马尔可夫生成元 $\mathcal{L}_X(a)(\rho) = -\frac{i}{\hbar}[H_X(a), \rho] + \sum_\alpha \bigl(L_\alpha\rho L_\alpha^* - \frac{1}{2}\{L_\alpha^* L_\alpha, \rho\}\bigr)$ 及稳态 $\rho_X^{\mathrm{ss}}$ 的开放动力学三元组（`[Lindblad1976]`, `[AFGK2011]`）；
  2. *Uhlmann 满秩混合态净化范畴 $\mathsf{Dens}_{++}(M)$（`[Uhlmann1986]`, `[BD2015]`）*：流形 $M = \mathbb{T}^2$ 上的光滑严格正定密度矩阵族 $\rho: M \to \mathcal{D}_{++}(\mathbb{C}^n)$（对一切 $T > 0$ 的热平衡态 $\rho(k) > 0$ 恒满秩），附带 Hilbert–Schmidt 净化主 $U(n)$-丛
     $$\mathcal{P}_{\mathrm{Uhl}}(\rho) := \bigl\{(k, W) \in M \times \mathrm{GL}_n(\mathbb{C}) \;\big|\; W W^* = \rho(k)\bigr\}, \qquad W \triangleleft V := W V \;\; (V \in U(n)),$$
     以及由平行移动对称条件 $W^*\mathrm{d}W = (\mathrm{d}W)^* W$ 唯一定义的 Uhlmann 联络 1-形式 $\mathcal{A}_{\mathrm{Uhl}}$。
- **态射（Morphisms）**：
  - 在 $\mathsf{OpenQSys}_{\mathrm{CPTP}}$ 中：保偶宇称、保态（$\mathcal{E}(\rho_X) = \rho_Y$）的完全正保迹（CPTP）量子信道 $\mathcal{E}: \mathcal{B}_1(\mathcal{H}_X) \to \mathcal{B}_1(\mathcal{H}_Y)$；在 Baez–Fritz 统计测量-假设范畴的量子对应 $\mathsf{QFinStat}$ 中（`[BF2014]`），态射为附带先验恢复信道 $\mathcal{R}: \mathcal{B}_1(\mathcal{H}_Y) \to \mathcal{B}_1(\mathcal{H}_X)$ 的信道对 $(\mathcal{E}, \mathcal{R})$；
  - 在 $\mathsf{Dens}_{++}(M)$ 中：净化主 $U(n)$-丛上的规范变换 $W(k) \mapsto W(k) V(k)$（$V: M \to U(n)$）或常值外围酉共轭 $\rho(k) \mapsto U \rho(k) U^*$。
- **幺半张量积与松散-强变分截面（Lax-to-Strong Variational Structure）**：
  - 混合态空间张量积为 $(\mathcal{H}_X \widehat{\otimes} \mathcal{H}_Y, \rho_X \otimes \rho_Y)$。注意：将 Hilbert 空间映射到全体偶密度矩阵凸集的函子 $\mathcal{D}^{\mathrm{even}}: \mathsf{Hilb}_{\mathbb{Z}_2}^{\mathrm{unitary}} \to \mathsf{Conv}$ 仅是**松散对称幺半函子（lax symmetric monoidal functor）**：结构态射 $(\rho_X, \rho_Y) \mapsto \rho_X \otimes \rho_Y$ **不是满射**（一般纠缠态或固定总粒子数 $N_1+N_2=N$ 投影态并非乘积态）。
  - 然而，引入 Baez–Fritz–Umegaki 量子相对熵 $D_{\mathrm{KL}}(\rho \,\|\, \sigma) := \operatorname{Tr}\bigl(\rho(\ln\rho - \ln\sigma)\bigr)$（`[BF2014]`），对每个 $X \in \mathsf{CovSys}_B$ 极小化巨正则自由能凸泛函：
    $$\mathcal{F}_{\beta,\mu,X}(\rho) := \operatorname{Tr}(\rho K_X) + \beta^{-1}\operatorname{Tr}(\rho\ln\rho) = -\beta^{-1}\ln Z_X + \beta^{-1} D_{\mathrm{KL}}\!\bigl(\rho \,\big\|\, Z_X^{-1} e^{-\beta K_X}\bigr),$$
    严格凸性（$D_{\mathrm{KL}}(\rho \|\sigma) \ge 0$ 且等号当且仅当 $\rho = \sigma$）唯一挑出极小元截面 $\mathcal{G}_{\beta,\mu}(X) := \operatorname{argmin}_{\rho \in \mathcal{D}^{\mathrm{even}}(\mathcal{H}_X)} \mathcal{F}_{\beta,\mu,X}(\rho) = Z_X^{-1} e^{-\beta K_X}$，并在 $[K_X\widehat{\otimes}I, I\widehat{\otimes}K_Y] = 0$ 下满足**严格强对称幺半分解** $\mathcal{G}_{\beta,\mu}(X \boxtimes Y) = \mathcal{G}_{\beta,\mu}(X) \otimes \mathcal{G}_{\beta,\mu}(Y)$！
- **分次与编织（Grading & Braiding）**：偶宇称密度算符与物理普通迹 $\operatorname{Tr}$。
- **单位元（Unit）**：$(\mathbb{C}, 1)$。

---

### 1.6 框架 VI：有符号谱测度商范畴与 Středa–Berry 热力学微分序列（$\mathsf{Meas}^\pm((0,\infty))_{\mathrm{disc}}$ 与 $\mathsf{Meas}^\pm_c(\mathbb{R})_{\mathrm{disc}}$）

基于 Středa `[Streda1982]`、Xiao–Shi–Niu `[XSN2005]`、Shi–Vignale–Xiao–Niu `[SVXN2007]`、Xiao–Chang–Niu `[XCN2010]` 及首轮 `Categorical-Hall.tex` §2–§3：

- **对象（Objects）**：
  1. *多体跃迁平方能隙有符号测度范畴 $\mathsf{Meas}^\pm((0,\infty))_{\mathrm{disc}}$*（或线性跃迁能隙版）：正半轴 $(0,\infty)$ 上满足一阶缓增可积条件 $\int_{(0,\infty)} (1+u)^{-1}\,\mathrm{d}|\widetilde{\Gamma}|(u) < \infty$ 的实有符号 Radon/Borel 测度 $\widetilde{\Gamma}$（包含一切有限有符号测度子范畴 $\mathsf{Meas}^\pm_{\mathrm{fin}}((0,\infty))$；对有限维多体对象 $X$，$\widetilde{\Gamma}_X = \sum_{E_b > E_a} w_{ab}\,\delta_{(E_b-E_a)^2}$，其中 $w_{ab} = \frac{2\hbar}{\mathcal{A}}(p_a - p_b)\operatorname{Im}[(J_y)_{ab}(J_x)_{ba}]$）；
  2. *洁净能带能量分辨曲率有符号测度范畴 $\mathsf{Meas}^\pm_c(\mathbb{R})_{\mathrm{disc}}$*：能量轴 $\mathbb{R}$ 上具有紧支集（或指数可积尾，以兼容连续谱 Landau 能级 $\sum_{l\ge 0}\delta_{\hbar\omega_c(l+1/2)}$）的有限实有符号 Borel 测度 $\nu$。对 $X \in \mathsf{CovBand}_{\mathbb{T}^2}$，由能带色散 $\epsilon_b: \mathbb{T}^2 \to \mathbb{R}$ 对实 Berry 曲率形式 $\mathcal{F}_b(k)\,\mathrm{d}^2k = i\operatorname{Tr}(P_b[\partial_{k_x}P_b, \partial_{k_y}P_b])\,\mathrm{d}^2k$ 的推前（pushforward）定义：
     $$\nu_X(S) := \frac{1}{2\pi}\sum_b \int_{\{k \in \mathbb{T}^2 : \epsilon_b(k) \in S\}} \mathcal{F}_b(k)\,\mathrm{d}^2k \qquad (\forall \text{ Borel } S \subset \mathbb{R});$$
  3. *Středa–Berry 热力学解析响应序列空间 $\mathsf{ThermoSeq}_{\mathrm{disc}}$*：参数流形 $(T,\mu) \in (0,\infty)\times\mathbb{R}$ 上的实解析闭热力学微分 1-形式与响应函数三元组 $\bigl(M_{z,\mathrm{berry}}(T,\mu),\; \sigma_H^{\mathrm{dc}}(T,\mu),\; \alpha_{yx}^{\mathrm{dc,berry}}(T,\mu)\bigr)$，满足精确偏导链（证明见 §4.2）：
     $$e\left(\frac{\partial M_{z,\mathrm{berry}}}{\partial \mu}\right)_T = \sigma_H^{\mathrm{dc}}(T,\mu), \qquad \left(\frac{\partial M_{z,\mathrm{berry}}}{\partial T}\right)_\mu = \alpha_{yx}^{\mathrm{dc,berry}}(T,\mu).$$
- **态射（Morphisms）**：作为可观测不变量目标商范畴，仅含恒等态射 $\mathrm{id}_{\widetilde{\Gamma}}$、$\mathrm{id}_\nu$（即离散对称幺半范畴，等价于交换幺半群/实向量空间；分析极限下赋予全变差范数 $\|\cdot\|_{\mathrm{TV}}$ 与弱-$*$ 拓扑）。
- **幺半张量积（Monoidal Tensor Product）**：有符号测度加法 $+$（满足 $\widetilde{\Gamma}_{X\boxtimes Y} = \widetilde{\Gamma}_X + \widetilde{\Gamma}_Y$ 与 $\nu_{X\oplus Y} = \nu_X + \nu_Y$）及函数逐点加法 $+$。
- **分次与编织（Grading & Braiding）**：交换加法的平凡对称换位。
- **单位元（Unit）**：零测度 $0$（对应零响应函数 $0$）。

---

### 六大数学框架范畴要素与有限温适用性全景对比表

| 框架编号与核心范畴 | 对象 (Objects) | 态射 (Morphisms) | 幺半积 ($\otimes$) 与单位元 ($\mathbf{1}$) | 分次 / 编织 | $T=0$ 有能隙电 Hall $\sigma_H(0)$ | $T>0$ 电 Hall $\mathcal{K}_{\beta,\mu,\eta}$ / $\sigma_H^{\mathrm{dc}}(\beta)$ |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| **I. 算子代数 / NCG**<br>$\mathsf{C^*Dyn}_{\mathrm{KMS},\nabla}$ vs $\mathsf{C^*Morita}$ | $(\mathcal{A}, \alpha_t, \partial_{1,2}, \tau, \omega_{\beta,\mu})$ | 保 $(\alpha,\partial,\tau,\omega)$ $^*$-同构<br>*(Morita: 双模 ${}_{\mathcal{A}}\mathcal{E}_{\mathcal{B}}$)* | $\mathcal{A}_1 \widehat{\otimes} \mathcal{A}_2$, $\omega_1 \widehat{\otimes} \omega_2$<br>$\mathbf{1} = \mathbb{C}$ | $\mathbb{Z}_2$ 宇称 + Koszul 超换位 | $K_0(\mathcal{A})\times HC^2$ 配对成立<br>*(裸 Morita 失效)* | $\mathsf{C^*Dyn}_{\mathrm{KMS},\nabla}$ 保持；<br>**$K_0$/循环上链 $\tau_2$ 失效**（阻碍 b） |
| **II. 可逆场论 / 微分上同调**<br>$\mathsf{Bord}_3^{\mathrm{Spin}^c}$ / $\widehat{H}^4$ | 闭 $2$-流形 $(\Sigma, \mathrm{Spin}^c, A, g_\Sigma)$ | $3$-维配边 $W: \Sigma_1 \leadsto \Sigma_2$<br>*(热柱面 $\Sigma\times S^1_{\hbar\beta}$)* | 流形 $\sqcup$ / 场论 $Z_1 \otimes Z_2$<br>$\mathbf{1} = \varnothing \mapsto \mathbb{C}$ | $\mathsf{sLine}_{\mathbb{C}}$ 超换位 + 反射正性 | $\widehat{H}^4$ / $(I_{\mathbb{Z}}MT\mathrm{Spin}^c)^4$ 捕捉整数/SPT 项 | **失效**：拓扑配边与局部 $\widehat{H}^4$ 遗漏 $\beta\Delta$ 与 Matsubara 塔（阻碍 c） |
| **III. 拓扑序高阶范畴**<br>$\mathsf{UMTC}$ / $\mathcal{W}$ / $\mathsf{UMTC}_{U(1)}^\times$ | 任意子范畴 $\mathcal{C}$ 或磁通缺陷扩张 $\bigoplus_{\phi\in U(1)}\mathcal{C}_\phi$ | 酉编织等价 / $U(1)$-交叉等价<br>*(Witt: 畴壁双模)* | $\mathcal{C}_1 \boxtimes \mathcal{C}_2$（或 $\boxtimes_{\mathsf{sVec}}$）<br>$\mathbf{1} = \mathsf{Vec}$ / $\mathsf{sVec}$ | 内部任意子编织 $c_{a,b}$ + $U(1)$ 交叉编织 | $\mathcal{W}$ 与裸 $\mathsf{UMTC}$ **均失效**；<br>$\mathsf{UMTC}_{U(1)}^\times$ + SPT 成立 | **全部失效**：彻底擦除体激发能隙标度 $\Delta$（阻碍 d） |
| **IV. 协变探针与 2-喷流**<br>$\mathsf{CovSys}_B \to \mathsf{Jet}^2\mathsf{Hall}_{\mathcal{A}}$ | $(\mathcal{E}\to B, \nabla^{\mathcal{E}}, \widehat{N}, H(a))$ 及基点协变 2-喷流 | 保 $(\widehat{N}, H, \nabla^{\mathcal{E}})$ 偶酉丛同构 $W(a)$ | 分次张量积 $\boxtimes$（能带为 $\oplus$）<br>$\mathbf{1} = (\mathbb{C},\mathrm{d},0,0)$ | $(-1)^{\widehat{N}}$ Koszul 换位（流算符偶） | 全局磁通环面子范畴 $\mathcal{T}_{\mathrm{gap}}$ 扭转平均成立 | **严格成立且强对称幺半可加**（消除朴素标架缺陷 a） |
| **V. 开放信道 / Uhlmann 丛**<br>$\mathsf{OpenQSys}_{\mathrm{CPTP}}$ / $\mathsf{Dens}_{++}$ | $(\mathcal{H},\rho)$ / Lindblad $\mathcal{L}$ / 净化丛 $W W^* = \rho(k)$ | 保态 CPTP 信道 $\mathcal{E}$ / Uhlmann 平行移动 | $\rho_1 \otimes \rho_2$（态空间 lax，Gibbs 变分截面 strong） | 偶密度算符 + 物理普通迹 $\operatorname{Tr}$ | 纯态极限 $T\to 0$ 退化为 Berry 联络 | 一般 CPTP **失效**；**Uhlmann 和乐 $O((\beta\Delta)^2)$ 与 $c_1\equiv 0$ 失效**（阻碍 e） |
| **VI. 谱测度商与 Středa 序列**<br>$\mathsf{Meas}^\pm((0,\infty))$, $\mathsf{Meas}^\pm_c(\mathbb{R})$ | 平方能隙测度 $\widetilde{\Gamma}_X$ / 能量曲率测度 $\nu_X$ | 离散恒等态射 $\mathrm{id}$ | 测度加法 $+$<br>$\mathbf{1} = 0$ | 交换加法平凡对称 | $\nu_X((-\infty,\mu]) = \sum_{\epsilon_b<\mu} C_b \in \mathbb{Z}$ | **泛极小可观测商**：Stieltjes 与 Fermi 扫描忠实单射重构（定理 A, B） |

---

## 第二章：主交换与非交换函子谱系图（Master Commutative & Non-Commutative Functor Diagram）

我们将上述六大框架置于同一全局范畴图谱中，明确标示**对一切 $T > 0$ 严格交换的强对称幺半主脊（实线 `-->`）**、**仅在 $T \to 0$ 有能隙子范畴上渐近交换而在 $T > 0$ 严格破缺的零温拓扑投影（虚线 `-.->`）**，以及**在 $T > 0$ 结构性分叉的非因子化路径（带 `×` 阻断线）**。

```mermaid
flowchart TD
    subgraph OpenVar["方向 V：开放态松散嵌入与 Baez-Fritz-Umegaki 变分截面"]
        LaxState["偶密度算符凸集函子 D^even(H)<br/>(Lax Symmetric Monoidal)"]
        GibbsSec["自由能/相对熵极小截面 G_{β,μ}(X) = argmin F_{β,μ,X}(ρ)<br/>(Strong Symmetric Monoidal: ρ_{X⊠Y} = ρ_X ⊗ ρ_Y)"]
        CPTP["一般保态开放信道 OpenQSys_CPTP<br/>(偏迹 Tr_Y 丢失被迹层电流)"]
        Uhlmann["混合态 Uhlmann 净化丛 Dens_{++}(T^2)<br/>1 - sech(βΔ) = O((βΔ)^2), c_1(P_Uhl) ≡ 0"]
        LaxState -->|"严格凸变分挑选"| GibbsSec
    end

    subgraph CoreJet["方向 IV：协变探针与 2-喷流主脊 (微观多体与洁净能带)"]
        CovBand["洁净协变能带范畴 (CovBand_{T^2}, ⊕)<br/>(E_b → T^2, ∇_b, ε_b)"]
        CovSys["协变探针多体范畴 (CovSys_B, ⊠)<br/>(E_X → B, ∇^{E_X}, N_X, H_X(a))"]
        Jet2["线性响应 2-喷流群胚 (Jet^2 Hall_A, ⊠)<br/>(H_X, N_X, H_0, J_i, D_{ij})"]
        CovBand -->|"Fock 二次量子化 F_Fock"| CovSys
        CovSys -->|"协变 2-喷流截断 j^2_0 (消除 [Ω_i, H'])"| Jet2
    end

    subgraph QuotientVI["方向 VI：泛极小可观测商与 Středa-Berry 热力学序列"]
        GapMeas["平方跃迁能隙有符号测度 (Meas^±((0,∞))_disc, +)<br/>Γ̃_X = ∑ w_{ab} δ_{(E_b-E_a)^2}"]
        CurvMeas["能量分辨曲率有符号测度 (Meas^±_c(R)_disc, +)<br/>ν_X = (2π)^{-1} ∑_b (ε_b)_*(F_b d^2k)"]
        StieltjesFam["正则化响应解析族 C^ω((0,∞)_s, R)<br/>S[Γ̃_X](s) = ∫ (u+s)^{-1} dΓ̃_X(u)"]
        ThermoSeq["Středa-Xiao-Niu 热力学序列 (M_{z,berry}, σ_H^{dc}, α_{yx}^{berry})<br/>e ∂_μ M_{z,berry}(β,μ) = σ_H^{dc}(β,μ)"]
        TargetR["离散电导目标范畴 ((R, +)_disc, +)"]

        Jet2 -->|"Lehmann 谱推前 Γ̃_{β,μ}"| GapMeas
        GapMeas -->|"Stieltjes 变换 S (定理 A: 忠实单射!)"| StieltjesFam
        StieltjesFam -->|"定点求值 s = (ħη)^2"| TargetR

        CovBand -->|"曲率向能量轴推前 ν"| CurvMeas
        CurvMeas -->|"Fermi 卷积核 & 对数核 (定理 B: 忠实单射!)"| ThermoSeq
        ThermoSeq -->|"定点求值 (β, μ)"| TargetR
    end

    subgraph ZeroT["方向 I / II / III：T → 0 有能隙拓扑退化投影 (T > 0 时全部非交换破缺!)"]
        GappedSub["全局有能隙扭转子范畴 CovSys_{T^2_θ, gap}"]
        GroundBdl["基态分次向量丛 HermBdl_s(T^2_θ)<br/>归一化 Chern 类 C(E_X)/d_X"]
        NCGK0["方向 I: C*-代数 K_0(A) × HC^2(A_∞)<br/>Connes 循环上链 τ_2(P_F, P_F, P_F)"]
        DiffCoh["方向 II: 可逆场论 I_Z MTSpin^c / 微分上同调 Ĥ^4<br/>(无视虚时周长 ħβ 与 Matsubara 塔)"]
        SETU1["方向 IIIa: U(1)-交叉编织范畴 UMTC_{U(1)}^×<br/>(含 vison 分数电荷, 缺能隙标度 Δ)"]
        BareUMTC["方向 IIIb: 裸 UMTC C 与 Witt 群 W<br/>(甚至在 T=0 亦无法分解 σ_H!)"]

        GappedSub -.->|"包含 i_gap"| CovSys
        GappedSub -.->|"忘却激发谱 Q_bdl"| GroundBdl
        GappedSub -.->|"T=0 费米幂等投影 P_F^2=P_F"| NCGK0
        GappedSub -.->|"红外拓扑极限 ħβΔ → ∞"| DiffCoh
        GappedSub -.->|"低能准粒子 + U(1) 磁通缺陷"| SETU1
        SETU1 -.->|"忘却 U(1) 对称性与可逆相"| BareUMTC

        GroundBdl -.->|"仅 T=0 扭转平均交换; T>0 破缺 ×"| TargetR
        NCGK0 -.->|"仅 T=0 交换; T>0 因 f(1-f)>0 破缺 ×"| TargetR
        DiffCoh -.->|"仅 T=0 交换; T>0 缺 e^{-βΔ} 修正 ×"| TargetR
        SETU1 -.->|"仅 T=0 交换; T>0 缺能隙 Δ 破缺 ×"| TargetR
    end

    GibbsSec -->|"自然平衡态注入 ω_X"| Jet2
    CovSys -.->|"开放耗散扩张 ×"| CPTP
    CovBand -.->|"热密度矩阵 ρ(k) > 0 ×"| Uhlmann
```

### 主谱系图的四条严格函子定理判据

1. **有限温多体强对称幺半交换主脊（定理级严格交换）**：
   对任意固定 $(\beta,\mu,\eta,\mathcal{A}) \in (0,\infty)\times\mathbb{R}\times(0,\infty)\times(0,\infty)$，复合映射
   $$\mathcal{K}_{\beta,\mu,\eta} \;=\; \mathrm{ev}_{s=(\hbar\eta)^2} \;\circ\; \mathcal{S} \;\circ\; \widetilde{\Gamma}_{\beta,\mu} \;\circ\; \mathfrak{j}^2_0 \;:\; (\mathsf{CovSys}_B, \boxtimes, \mathbf{1}) \longrightarrow \bigl((\mathbb{R},+)_{\mathrm{disc}}, +, 0\bigr)$$
   是**每一步皆为强对称幺半函子**的正合分解链：
   - $\mathfrak{j}^2_0(X \boxtimes Y) = \mathfrak{j}^2_0(X) \boxtimes \mathfrak{j}^2_0(Y)$（协变 2-喷流可加性）；
   - 由变分 Gibbs 截面的乘积性 $\rho_{X\boxtimes Y} = \rho_X \otimes \rho_Y$ 与偶流算符跨层对易性 $[J_{i,X}\widehat{\otimes}I, I\widehat{\otimes}J_{j,Y}] = 0$，交叉对易子恒为零，旁观层迹归一 $\sum_c p_c^{(Y)} = 1$，故**不仅实数值电导可加，整个有符号平方能隙谱测度亦严格可加**：
     $$\widetilde{\Gamma}_{\beta,\mu}(X \boxtimes Y) = \widetilde{\Gamma}_{\beta,\mu}(X) + \widetilde{\Gamma}_{\beta,\mu}(Y), \qquad \widetilde{\Gamma}_{\beta,\mu}(\mathbf{1}) = 0.$$
   - 由第四章**定理 A**，Stieltjes 变换 $\mathcal{S}$ 在有符号测度空间上**忠实单射**，因此 $\mathsf{Meas}^\pm((0,\infty))_{\mathrm{disc}}$ 是固定 $(\beta,\mu)$ 下全体正则化探针族 $\{\mathcal{K}_{\beta,\mu,\eta}\}_{\eta>0}$ 的**泛极小可观测商**。

2. **洁净能带二次量子化交换方形与能量曲率分解（严格交换）**：
   对洁净自由费米子能带对象 $X = \{(E_b, \nabla_b, \epsilon_b)\} \in \mathsf{CovBand}_{\mathbb{T}^2}$，其在离散动量网格 $\mathbb{T}^2_L$ 上的多体 Fock 二次量子化 $\mathcal{F}_{\mathrm{Fock}}(X_L) \in \mathsf{CovSys}_B$ 满足 $\mathcal{F}_{\mathrm{Fock}}(X_L \oplus Y_L) \cong \mathcal{F}_{\mathrm{Fock}}(X_L) \boxtimes \mathcal{F}_{\mathrm{Fock}}(Y_L)$。在先取热力学连续动量极限 $\mathcal{A} \to \infty$、再取直流极限 $\eta \downarrow 0$ 时，带间速度矩阵元 $\langle c(k) | \partial_{k_i} h(k) | b(k) \rangle = (\epsilon_b(k) - \epsilon_c(k))\langle c(k) | \nabla_i b(k) \rangle$（$c \neq b$）的跃迁分母 $(\epsilon_b - \epsilon_c)^2$ 精确约化为本征投影联络曲率 $\mathcal{F}_b = i\operatorname{Tr}(P_b[\nabla_{k_x}P_b, \nabla_{k_y}P_b])$，给出强对称幺半交换分解：
   $$(\mathsf{CovBand}_{\mathbb{T}^2}, \oplus) \xrightarrow{\;\;\nu\;\;} \bigl(\mathsf{Meas}^\pm_c(\mathbb{R})_{\mathrm{disc}}, +\bigr) \xrightarrow{\;\;G_0\int f_{\beta,\mu}\,\mathrm{d}(\cdot)\;\;} \bigl((\mathbb{R},+)_{\mathrm{disc}}, +\bigr), \qquad \nu_{X\oplus Y} = \nu_X + \nu_Y.$$
   且由第四章**定理 B**，固定任意单温度 $\beta > 0$ 的化学势扫描函子 $\mu \mapsto \sigma_H^{\mathrm{dc}}(\beta,\mu;X)$ 在 $\mathsf{Meas}^\pm_c(\mathbb{R})_{\mathrm{disc}}$ 上**忠实单射**。

3. **零温有能隙拓扑投影的渐近交换性与有限温非交换破缺**：
   限制在全局有能隙扭转子范畴 $\mathsf{CovSys}_{\mathbb{T}^2_\theta, \mathrm{gap}}$（基态子空间投影 $P_0(\theta)$ 秩恒为 $d_X \ge 1$，能隙 $\Delta_X = \inf_\theta (E_{\mathrm{exc}}(\theta) - E_0(\theta)) > 0$）上：
   - 当先去正则化 $\eta \downarrow 0$、再取零温极限 $\beta \to +\infty$ 时，扭转平均电导通过基态丛函子 $Q_{\mathrm{bdl}}(X) = \operatorname{Ran}P_0$ 因子化（`[NTW1985]`, `[ASY1987]`）：
     $$\lim_{\beta\to\infty}\lim_{\eta\downarrow 0} \frac{1}{(2\pi)^2}\int_{\mathbb{T}^2_\theta} \mathcal{K}_{\beta,\mu,\eta}(X_\theta)\,\mathrm{d}^2\theta = G_0\,\frac{C(\operatorname{Ran}P_0)}{d_X}, \qquad \frac{C(E_X \otimes E_Y)}{d_X d_Y} = \frac{C(E_X)}{d_X} + \frac{C(E_Y)}{d_Y};$$
   - 在相应的适用子类上，该 $T=0$ 极限亦与非交换几何配对 $\langle [\tau_2], [P_F] \rangle$（`[BVESB1994]`）、微分上同调陈-西蒙斯示性类 $\widehat{H}^4$（`[SS2008]`, `[FH2021]`）及 $U(1)$-交叉编织缺陷自旋（`[BBCW2019]`）交换（但**不**通过裸 $\mathsf{UMTC}$ 或 Witt 群 $\mathcal{W}$ 交换！）；
   - **一旦 $0 < \beta < \infty$（任意正温度）**，所有四条忘却能谱尺度的拓扑投影三角形**全部非交换破缺**：不存在任何映射 $F_\beta$ 使得 $\mathcal{K}_{\beta,\mu,\eta} = F_\beta \circ Q_{\mathrm{top}}$。

4. **开放系统 CPTP 扩张与混合态 Uhlmann 路径的结构性不闭合**：
   - 将 $\mathsf{CovSys}_B$ 的酉丛同构扩张为保 Gibbs 态的一般 CPTP 信道 $\mathsf{OpenQSys}_{\mathrm{CPTP}}$ 时，响应函子不再存在：对两个独立非零 Hall 层 $X \boxtimes Y$（$\mathcal{K}(X), \mathcal{K}(Y) \neq 0$），偏迹信道 $\operatorname{Tr}_Y: \mathcal{B}_1(\mathcal{H}_X \widehat{\otimes} \mathcal{H}_Y) \to \mathcal{B}_1(\mathcal{H}_X)$ 精确满足 $\operatorname{Tr}_Y(\rho_X \otimes \rho_Y) = \rho_X$，但 $\mathcal{K}(X\boxtimes Y) = \mathcal{K}(X) + \mathcal{K}(Y) \neq \mathcal{K}(X)$；
   - 将洁净能带热 Gibbs 密度矩阵族 $\rho_{\beta}(k)$ 送入混合态 Uhlmann 主丛 $\mathsf{Dens}_{++}(\mathbb{T}^2)$ 时，Uhlmann 联络与物理 Kubo 响应在高温泰勒阶数与全局陈数上同时失配（见 §3.5）。

---

## 第三章：五大结构性拓扑/几何阻碍与缺陷公式的严格推导（The Five Structural Obstructions）

本章对导致传统拓扑、代数与混合态几何框架在有限温度（乃至零温）失效的**五大结构性阻碍（Structural Obstructions a–e）**给出闭合解析公式与定理级反例证明。

---

### 3.1 阻碍 (a)：朴素标架变换交换子缺陷 $[(\partial_i W)W^*, H']$ 与 Ehresmann 探针联络 2-喷流消除定理

#### （1）朴素参数依赖幺正变换的交换子缺陷公式
设在平凡化 Hilbert 空间上给定 $C^2$ 探针哈密顿量族 $H(a)$，并施以依赖探针参数 $a$ 的光滑偶酉标架变换 $W(a)$，令 $H'(a) := W(a) H(a) W(a)^*$。由 $W(a)W(a)^* = I$ 求偏导得 $(\partial_i W)W^* + W(\partial_i W^*) = 0$，记反自伴 Maurer–Cartan 标架生成元为 $\Omega_i(a) := (\partial_i W(a))W(a)^* = -W(a)(\partial_i W(a)^*) \in \mathfrak{u}(\mathcal{H}')$。直接对 $a_i$ 求普通偏导数得：
$$\partial_i H'(a) = (\partial_i W) H W^* + W(\partial_i H)W^* + W H (\partial_i W^*) = W\bigl(\partial_i H(a)\bigr)W^* + \bigl[\Omega_i(a),\, H'(a)\bigr], \qquad \Omega_i := (\partial_i W)W^*.$$
进一步对 $a_j$ 求二阶普通偏导数，抗磁接触项亦产生高阶标架缺陷：
$$\partial_i\partial_j H'(a) = W(\partial_i\partial_j H)W^* + \bigl[\Omega_i,\, W(\partial_j H)W^*\bigr] + \bigl[\Omega_j,\, W(\partial_i H)W^*\bigr] + \bigl[\partial_j\Omega_i,\, H'\bigr] + \bigl[\Omega_i,\, [\Omega_j, H']\bigr].$$

**关键谱推论（缺陷在 Kubo 求和中不可消去）**：若朴素地令 $J'_{i,\mathrm{naive}} := -\partial_i H'(0) = W(0)J_i W(0)^* - [\Omega_i(0), H'(0)]$，则在 $H'(0)$ 的本征基 $|n'\rangle = W(0)|n\rangle$（本征值 $E_n$）下，交换子缺陷的非对角矩阵元为
$$\langle a' | \bigl(-[\Omega_i(0), H'(0)]\bigr) | b' \rangle = -(E_b - E_a)\,\bigl(\Omega_i(0)\bigr)_{a'b'}.$$
由于 Lehmann 公式恰对 $E_b > E_a$ 的非零能隙跃迁求和，$(E_b - E_a) \neq 0$ 使任意非对角标架导数 $(\Omega_i(0))_{a'b'}$ 直接混入电流矩阵元！

**显式全局周期反例**：在磁通扭转环面 $\mathbb{T}^2_\theta$ 上取常值平庸二能级系统 $h_0(\theta) = \Delta\sigma_z$（$\Delta > 0$，其真实流算符 $J_x = J_y = 0$，曲率与有限温响应恒为 $0$），施以全局光滑周期酉变换
$$W(\theta) = e^{-\frac{i}{2}\sin(\theta_x)\sigma_x}\, e^{-\frac{i}{2}\sin(\theta_y)\sigma_y}, \qquad h'(\theta) := W(\theta) h_0(\theta) W(\theta)^*.$$
尽管在基点处 $W(0) = I$ 且 $h'(0) = h_0(0) = \Delta\sigma_z$，但 $\Omega_x(0) = -\frac{i}{2}\sigma_x, \Omega_y(0) = -\frac{i}{2}\sigma_y$，导致朴素偏导数在 $\theta=0$ 处伪造出非零流算符：
$$-\partial_{\theta_x} h'(0) = -\bigl[-\tfrac{i}{2}\sigma_x,\, \Delta\sigma_z\bigr] = +\Delta\sigma_y \neq 0, \qquad -\partial_{\theta_y} h'(0) = -\bigl[-\tfrac{i}{2}\sigma_y,\, \Delta\sigma_z\bigr] = -\Delta\sigma_x \neq 0,$$
使伪造出的下能带局部曲率在 $\theta=0$ 处达到 $F'_{xy}(0) = +\frac{1}{2} \neq 0$，给出非零的局部伪 Kubo 响应！

#### （2）Ehresmann 探针联络 $\nabla_i$ 与 2-喷流因子化的精确消除证明
在协变探针范畴 $\mathsf{CovSys}_B$（§1.4）中，对象携带酉 Ehresmann 参考联络 $\nabla_i = \partial_i + A_i(a)$（$A_i^* = -A_i$），其在自同态丛 $\operatorname{End}(\mathcal{E})$ 上诱导伴随协变导数 $\nabla^{\operatorname{End}}_i O := \partial_i O + [A_i, O]$。当施以参数依赖丛同构 $W(a): \mathcal{E} \xrightarrow{\sim} \mathcal{E}'$ 时，联络按规范变换推前为：
$$A'_i(a) = W(a) A_i(a) W(a)^* - \bigl(\partial_i W(a)\bigr) W(a)^* = W(a) A_i(a) W(a)^* - \Omega_i(a).$$
于是协变电流算符满足**精确交换子对消恒等式**：
$$\begin{aligned}
-J'_{i,\nabla}(a) = \nabla'^{\operatorname{End}}_i H'(a) &= \partial_i H'(a) + \bigl[A'_i(a),\, H'(a)\bigr] \\
&= W(\partial_i H)W^* + \bigl[\Omega_i, H'\bigr] + \bigl[W A_i W^* - \Omega_i,\, W H W^*\bigr] \\
&= W\bigl(\partial_i H + [A_i, H]\bigr)W^* = W(a)\,\bigl(\nabla^{\operatorname{End}}_i H(a)\bigr)\,W(a)^* = -W(a) J_{i,\nabla}(a) W(a)^*,
\end{aligned}$$
且再次作用 $\nabla'^{\operatorname{End}}_j$ 同理给出 $\nabla'^{\operatorname{End}}_j \nabla'^{\operatorname{End}}_i H'(a) = W(a)\bigl(\nabla^{\operatorname{End}}_j \nabla^{\operatorname{End}}_i H(a)\bigr)W(a)^*$。在 $a=0$ 求值，即证 $\mathfrak{j}^2_0(W) = W(0): \mathfrak{j}^2_0(X) \xrightarrow{\sim} \mathfrak{j}^2_0(X')$ 是 $\mathsf{Jet}^2\mathsf{Hall}_{\mathcal{A}}$ 中的严格同构，彻底治愈朴素标架缺陷。$\blacksquare$

---

### 3.2 阻碍 (b)：KMS 非幂等缺陷 $f_{\beta,\mu}(1-f_{\beta,\mu}) = -k_B T\,\partial_E f_{\beta,\mu} > 0$ 对循环 2-上链 $\tau_2$ 的双重破坏

在 Connes–Bellissard 非交换几何框架（`[Connes1985]`, `[BVESB1994]`）中，非交换布里渊环面 $(\mathcal{A}_\infty, \partial_1, \partial_2, \tau)$ 上的归一化 Hall 循环 2-上链定义为：
$$\tau_2(A_0, A_1, A_2) := 2\pi i\,\tau\bigl(A_0(\partial_1 A_1\,\partial_2 A_2 - \partial_2 A_1\,\partial_1 A_2)\bigr) \in Z^2_\lambda(\mathcal{A}_\infty).$$
在 $T = 0$ 且 $\mu$ 位于谱隙（或局域化迁移率隙）时，费米占据算符 $P_F = \mathbf{1}_{(-\infty,\mu]}(H)$ 是**幂等投影**（$P_F^2 = P_F$）。对任意光滑幂等路径 $P_s^2 = P_s$，求导恒等式 $\dot{P}_s P_s + P_s \dot{P}_s = \dot{P}_s$ 蕴涵对角块消没 $P_s \dot{P}_s P_s = 0 = (1-P_s)\dot{P}_s(1-P_s)$，从而 $\dot{P}_s = \bigl[[\dot{P}_s, P_s], P_s\bigr]$ 为内导子生成；结合 $\tau_2$ 的循环闭合性（$b\tau_2 = 0$），给出零温同伦不变性 $\frac{\mathrm{d}}{\mathrm{d}s}\tau_2(P_s, P_s, P_s) \equiv 0$（`[Connes1985]`）。

然而，在任意正温度 $T > 0$（$0 < \beta < \infty$）下，单粒子 KMS 占据算符变为 Fermi–Dirac 函数 $F_{\beta,\mu} := f_{\beta,\mu}(H) = (1 + e^{\beta(H-\mu)})^{-1}$。该算符携带**严格正定的 KMS 非幂等涨落缺陷算符**：
$$\mathcal{D}_{\beta,\mu}(H) := F_{\beta,\mu}\bigl(I - F_{\beta,\mu}\bigr) = \frac{e^{\beta(H-\mu)}}{\bigl(I + e^{\beta(H-\mu)}\bigr)^2} = \frac{1}{4}\operatorname{sech}^2\!\left(\frac{\beta(H-\mu)}{2}\right) = -k_B T\,(\partial_E f_{\beta,\mu})(H) > 0.$$
这一非幂等缺陷同时在**算符配对公式**与**谱形变同伦不变性**两个层面击穿循环上同调配对：

1. **三线性循环上链 $\tau_2(F,F,F)$ 与物理 Kubo 电导的精确三次偏差恒等式**：
   取洁净平坦二能带陈绝缘体 $h_\Delta(k) = \Delta\bigl(I - 2P(k)\bigr)$（$\Delta > 0$，$P(k)^2 = P(k)$，陈数 $C = 2\pi i\,\tau(P[\partial_1 P, \partial_2 P]) \in \mathbb{Z}\setminus\{0\}$）及 $\mu = 0$。此时
   $$F := f_{\beta,0}(h_\Delta) = f_-\,P + f_+\,(I - P) = f_+\,I + (f_- - f_+)P, \qquad \partial_i F = (f_- - f_+)\,\partial_i P \quad (i=1,2),$$
   其中 $f_\mp = (1 + e^{\mp\beta\Delta})^{-1} = 1 - f_\pm$，$f_- - f_+ = \tanh(\beta\Delta/2)$。代入循环 2-上链 $\tau_2(F,F,F)$，利用迹对导子的分部积分 $\tau([\partial_1 P, \partial_2 P]) = \tau(\partial_1(P\partial_2 P) - \partial_2(P\partial_1 P)) = 0$，单位算符项 $f_+ I$ 恒等于零，从而：
   $$\tau_2(F, F, F) = (f_- - f_+)^3\, 2\pi i\,\tau\bigl(P[\partial_1 P, \partial_2 P]\bigr) = C\,\tanh^3\!\left(\frac{\beta\Delta}{2}\right).$$
   而物理直流 Kubo 电导为 $\frac{\sigma_H^{\mathrm{dc}}(h_\Delta)}{G_0} = C(f_- - f_+) = C\tanh\!\left(\frac{\beta\Delta}{2}\right)$！利用代数恒等式 $(2x-1) - (2x-1)^3 = 4x(1-x)(2x-1)$（取 $x = f_-$），二者之差**精确正比于 KMS 非幂等缺陷**：
   $$\frac{\sigma_H^{\mathrm{dc}}(h_\Delta)}{G_0} - \tau_2\bigl(f_{\beta,0}(h_\Delta),\, f_{\beta,0}(h_\Delta),\, f_{\beta,0}(h_\Delta)\bigr) = 4\,C\,\underbrace{f_{\beta,0}(-\Delta)\bigl(1 - f_{\beta,0}(-\Delta)\bigr)}_{=\,-k_B T\,\partial_E f_{\beta,0}(-\Delta)\,>\,0}\,\tanh\!\left(\frac{\beta\Delta}{2}\right) > 0 \quad (\forall C>0,\; \beta,\Delta \in (0,\infty)).$$
2. **保能隙同伦形变下的非不变性（连续偏导率）**：
   即便不采用 $\tau_2(F,F,F)$ 而采用精确 Kubo 泛函 $\sigma_H^{\mathrm{dc}}/G_0 = \frac{1}{2\pi}\sum_b \int_{\mathbb{T}^2} f_{\beta,\mu}(\epsilon_b(k))\,\mathcal{F}_b(k)\,\mathrm{d}^2k$，对任意保持本征投影丛 $P_b(k)$ 完全不变、仅光滑改变能带色散（且不闭合能隙）的形变 $\delta\epsilon_b(k)$，响应的一阶变分为：
   $$\delta\!\left(\frac{\sigma_H^{\mathrm{dc}}(X)}{G_0}\right) = \frac{1}{2\pi}\sum_b \int_{\mathbb{T}^2} (\partial_E f_{\beta,\mu})\bigl(\epsilon_b(k)\bigr)\,\delta\epsilon_b(k)\,\mathcal{F}_b(k)\,\mathrm{d}^2k = -\frac{\beta}{2\pi}\sum_b \int_{\mathbb{T}^2} \underbrace{f_{\beta,\mu}(\epsilon_b)\bigl(1 - f_{\beta,\mu}(\epsilon_b)\bigr)}_{\mathcal{D}_{\beta,\mu}(\epsilon_b)\,>\,0}\,\delta\epsilon_b(k)\,\mathcal{F}_b(k)\,\mathrm{d}^2k.$$
   特别在 $h_\Delta$ 族上，$\frac{\partial}{\partial\Delta}\bigl(\sigma_H^{\mathrm{dc}}(h_\Delta)/G_0\bigr) = 2\beta C\, f_{\beta,0}(\Delta)(1 - f_{\beta,0}(\Delta)) = \frac{\beta C}{2}\operatorname{sech}^2(\beta\Delta/2) \neq 0$。故只要 KMS 非幂等缺陷 $f(1-f) > 0$，电 Hall 响应绝非有能隙同伦类或 $K_0(\mathcal{A})$ 不变量。$\blacksquare$

---

### 3.3 阻碍 (c)：欧氏热圆周周长 $\hbar\beta$ 与化学势规范和乐 $e^{\beta\mu}$ 对拓扑配边与微分上同调的几何超越

在框架 II 的场论语言中，系统在有限温度 $\beta$ 与化学势 $\mu$ 下的欧氏路径积分定义在三维流形 $W_\beta = M^2 \times S^1_{\hbar\beta}$ 上：

1. **纯拓扑配边对圆周周长 $\hbar\beta$ 的完全失明**：
   在 Atiyah `[Atiyah1988]` 与 Freed–Hopkins `[FH2021]` 的拓扑配边范畴 $\mathsf{Bord}_3^{\mathrm{Spin}^c}$ 中，对任意两个不同逆温度 $0 < \beta_1 \neq \beta_2 < \infty$，重标度映射 $\Phi_{\beta_1,\beta_2}(x,\tau) = \bigl(x, (\beta_2/\beta_1)\tau\bigr): M^2 \times S^1_{\hbar\beta_1} \xrightarrow{\sim} M^2 \times S^1_{\hbar\beta_2}$ 是保持定向与 $\mathrm{Spin}^c$ 结构的微分同胚，故在 $\mathsf{Bord}_3^{\mathrm{Spin}^c}$ 中代表**同一个对象/配边同构类**，任何纯拓扑场论 $Z_{\mathrm{top}}$ 均给出与 $\beta$ 无关的常数。
2. **局部微分上同调 $\widehat{H}^4$ 仅捕捉零温背景联络底板，遗漏 Matsubara Kaluza–Klein 几何模参数**：
   将背景电磁场提升为 Simons–Sullivan 微分特征标 $\widehat{A} \in \widehat{H}^2(W_\beta; \mathbb{Z})$（`[SS2008]`, `[FH2013]`），虚时分量承载复化化学势 Polyakov 和乐 $\operatorname{Hol}_{S^1_{\hbar\beta}}(A) = \exp\!\bigl(\frac{1}{\hbar}\int_0^{\hbar\beta} (\mu + i e A_0)\,\mathrm{d}\tau\bigr) = e^{\beta\mu} e^{i\theta_\tau}$。三维局部 Chern–Simons 微分上同调作用量 $S_{\mathrm{CS}}[A] = \frac{i C e^2}{4\pi\hbar}\int_{M^2\times S^1_{\hbar\beta}} A \wedge \mathrm{d}A$（以及 Bradlyn–Read `[BR2015]` 的一阶导数 Newton–Cartan 有效作用量）仅由微分上同调示性配对 $\widehat{H}^2 \cup \widehat{H}^2 \to \widehat{H}^4$ 决定，其导出的线性 Hall 电导恒为与 $L_\tau = \hbar\beta$ 无关的零温量子化值 $C G_0$。
3. **精确有限温热绕数瞬子级数与 $(\hbar\beta, e^{\beta\mu})$ 双几何模依赖公式**：
   在 $M^2 \times S^1_{\hbar\beta}$ 上对具有反周期费米边界条件的二能带模型 $h_\Delta(k) = \Delta(I - 2P(k))$ 精确积分全部 Matsubara 频率塔 $\omega_n = \frac{(2n+1)\pi}{\hbar\beta}$（$n \in \mathbb{Z}$），对任意 $(\beta, \mu, \Delta)$ 得到精确直流电导：
   $$\frac{\sigma_H^{\mathrm{dc}}(\beta,\mu; h_\Delta)}{G_0} = C\bigl[f_{\beta,\mu}(-\Delta) - f_{\beta,\mu}(+\Delta)\bigr] = C\,\frac{\sinh(\beta\Delta)}{\cosh(\beta\Delta) + \cosh(\beta\mu)} = C\,\frac{e^{\beta\Delta} - e^{-\beta\Delta}}{e^{\beta\Delta} + e^{-\beta\Delta} + e^{\beta\mu} + e^{-\beta\mu}}.$$
   当 $|\mu| < \Delta$ 时，按粒子/空穴世界线绕欧氏热圆周 $S^1_{\hbar\beta}$（黎曼周长 $L_\tau = \hbar\beta$）的绕数 $m \ge 1$ 展开，得到非微扰几何世界线瞬子级数：
   $$\frac{\sigma_H^{\mathrm{dc}}(\beta,\mu; h_\Delta)}{G_0} = C\left[1 + \text{高阶项}\right] = C\left[1 - \sum_{m=1}^\infty (-1)^{m-1}\,\mathcal{W}_m(e^{\beta\mu})\, e^{-m\frac{L_\tau \Delta}{\hbar}}\right] \qquad \left(\text{特别地，}\mu=0\text{ 时为 }C\Bigl(1 - 2\sum_{m=1}^\infty (-1)^{m-1} e^{-m\beta\Delta}\Bigr)\right),$$
   其中和乐权重由化学势绕行和乐 $\cosh(\beta\mu) = \frac{1}{2}(e^{\beta\mu} + e^{-\beta\mu})$ 调制，指数抑制因子由无量纲黎曼比值 $\frac{L_\tau \Delta}{\hbar} = \beta\Delta$ 控制。任何忘却黎曼周长尺度 $L_\tau = \hbar\beta$ 与算符质量谱 $\Delta$ 乘积的纯拓扑配边或有限阶局部微分上同调，均在数学上丢失全部 $m \ge 1$ 热绕数项。$\blacksquare$

---

### 3.4 阻碍 (d)：裸 UMTC 与 Witt 群缺失的 $U(1)$-交叉 Vison 数据及能隙标度（$\kappa_{xy}$ vs $\sigma_{xy}$）

在框架 III 的拓扑序范畴层级中，存在由粗到细的**三重结构缺失**：

1. **第一重（Witt 群 $\mathcal{W}$ 在 $T=0$ 即丢失全部整数量子 Hall 态与可逆相）**：
   按 `[DMNO2013]`，范畴 Witt 群将一切具有有能隙边界（Lagrangian 代数）的 Drinfeld 中心 $\mathcal{Z}(\mathcal{A})$（包括平凡范畴 $\mathsf{Vec}$）商为零元。所有整数量子 Hall 态/陈绝缘体（$C \in \mathbb{Z}$）以及玻色可逆 $E_8$ 态（`[KW2014]`，$c_- = 8k$）均无非平凡分数化体任意子，故在 $\mathcal{W}$（及费米超 Witt 群）中皆映射为单位元 $0$，但其零温电 Hall 电导 $\sigma_H(0) = C G_0$ 与边缘热 Hall 电导 $\kappa_{xy}$ 却取遍任意整数倍！
2. **第二重（裸 $\mathsf{UMTC}$ 在 $T=0$ 决定 $\kappa_{xy} \bmod 8$，却与电 Hall 电导 $\sigma_{xy}$ 完全解耦）**：
   按 Kitaev `[Kitaev2006]`，裸 UMTC $\mathcal{C}$ 通过 Gauss–Milgram 高斯和决定手征中心荷模 $8$：
   $$\frac{1}{\mathcal{D}}\sum_{a \in \operatorname{Irr}(\mathcal{C})} d_a^2\,\theta_a = e^{2\pi i c_- / 8}, \qquad \mathcal{D} = \sqrt{\sum_{a} d_a^2}, \qquad \kappa_{xy}^{\mathrm{edge}}(T) \underset{T\to 0}{\sim} c_-\,\frac{\pi^2 k_B^2 T}{3h}.$$
   然而，裸 $\mathcal{C}$ 完全不包含电磁 $U(1)$ 电荷耦合！
   **显式同范畴异电导反例（`[WZ1992]`, `[BBCW2019]`）**：考虑玻色半子（semion）酉模张量范畴 $\mathcal{C}_{\mathrm{sem}}$（对应 $1\times 1$ Chern–Simons 矩阵 $K = (2)$，简单对象 $\{1, s\}$，拓扑自旋 $\theta_1 = 1, \theta_s = i$，手征中心荷 $c_- = 1$）。在同一裸 $\mathcal{C}_{\mathrm{sem}}$ 上赋予两种不同的 $U(1)$ 对称性分数化（电荷向量 $t \in \mathbb{Z}$）：
   - *情形 1（电中性手征自旋液体，如 Kalmeyer–Laughlin 态）*：取电荷向量 $t^{(1)} = (0)$。此时 $2\pi$-电磁磁通不耦合任何非平凡任意子（vison $v = 1$，半子电荷 $q_s = 0$），其零温边缘热 Hall 电导非零（$c_- = 1 \implies \kappa_{xy} = \frac{\pi^2 k_B^2 T}{3h}$），但**电 Hall 电导恒为零**：$\sigma_H^{(1)}(0) = G_0\,(t^{(1)})^{\mathsf T} K^{-1} t^{(1)} = 0$；
   - *情形 2（$\nu = 1/2$ 玻色 Laughlin 分数量子 Hall 态）*：取电荷向量 $t^{(2)} = (1)$。此时 $2\pi$-磁通绝热穿刺产生 vison $v = K^{-1} t^{(2)} = s$，互编织 $M_{s,v} = \theta_{s\times s}/(\theta_s\theta_s) = 1/(i\cdot i) = -1 = e^{2\pi i (1/2)}$ 赋予半子分数电荷 $q_s = \frac{1}{2} \pmod 1$，vison 拓扑自旋 $\theta_v = i = e^{i\pi (1/2)}$，给出**非零分数量子化电 Hall 电导**：$\sigma_H^{(2)}(0) = G_0\,(t^{(2)})^{\mathsf T} K^{-1} t^{(2)} = \frac{1}{2} G_0 \neq 0$！
   两者具有**完全同构**的裸 UMTC $\mathcal{C}_{\mathrm{sem}}$ 与相同的 $\kappa_{xy}$，却具有截然不同的 $\sigma_{xy}(0)$。必须升级至 Barkeshli 等人的 $U(1)$-交叉编织范畴 $\mathcal{C}_{U(1)}^\times$（`[BBCW2019]`，固定磁通缺陷扇区 $\mathcal{C}_\phi$、vison $v$ 与背景 $U(1)$ SPT 类），方可在 $T=0$ 唯一重构 $\sigma_H(0)$。
3. **第三重（即便升级至 $\mathsf{UMTC}_{U(1)}^\times$，在 $T > 0$ 仍因缺失能隙标度 $\Delta$ 而失效）**：
   $\mathcal{C}_{U(1)}^\times$ 的一切代数数据（融合系数 $N_{ab}^c$、结合子 $F$、交叉编织 $R$、磁通缺陷自旋 $\theta_{v_\phi}$）在哈密顿量正标度伸缩 $H \mapsto \lambda H$（$\lambda > 0$）下严格不变。而有限温度体态电 Hall 响应依赖于无量纲比值 $\beta\Delta$（例如同一 $\mathcal{C}_{U(1)}^\times$ 下 $\beta\Delta_1 = \ln 2$ 与 $\beta\Delta_2 = \ln 4$ 分别给出 $\sigma_H^{\mathrm{dc}}/G_0 = 1/3$ 与 $3/5$），故在 $T > 0$ 时 $\mathcal{K}_{\beta,\mu,\eta}$ 绝不通过 $\mathsf{UMTC}_{U(1)}^\times$ 分解。$\blacksquare$

---

### 3.5 阻碍 (e)：混合态 Uhlmann 和乐 $1 - \operatorname{sech}(\beta\Delta) = O((\beta\Delta)^2)$ 与 Kubo 热 Hall $\tanh(\beta\Delta/2) = O(\beta\Delta)$ 的结构性分歧

针对框架 V 中试图以热平衡密度矩阵族 $\rho(k)$ 的 Uhlmann 混合态几何相位/曲率（`[Uhlmann1986]`）替代有限温 Hall 电导的路线，我们严格导出其解析公式，并结合 Budich–Diehl 定理（`[BD2015]`）证明二者在**渐近幂次、多粒子系综权重与全局拓扑陈数**上的三重结构性背离。

#### （1）热平衡二能带系统 Uhlmann 联络与曲率的精确算符推导
对布里渊环面 $\mathbb{T}^2$ 上的平坦二能带哈密顿量 $h_\Delta(k) = \Delta\bigl(I - 2P_-(k)\bigr) = \Delta\bigl(P_+(k) - P_-(k)\bigr)$（$P_- + P_+ = I$，$E_\mp = \mp\Delta$），考虑其在 $T > 0, \mu = 0$ 下的满秩热密度矩阵：
$$\rho(k) = p_-\,P_-(k) + p_+\,P_+(k), \qquad p_\mp = \frac{e^{\pm\beta\Delta}}{2\cosh(\beta\Delta)}, \qquad p_- + p_+ = 1, \quad 2\sqrt{p_- p_+} = \operatorname{sech}(\beta\Delta).$$
在全局规范截面 $W_0(k) := \sqrt{\rho(k)} = \sqrt{p_-}P_-(k) + \sqrt{p_+}P_+(k)$ 下，设平行移动净化为 $W(k) = W_0(k) V(k)$（$V(k) \in U(2)$），记 Uhlmann 联络 1-形式为 $\mathcal{A}_{\mathrm{Uhl}} := -(\mathrm{d}V)V^* \in \Omega^1(\mathbb{T}^2; \mathfrak{u}(2))$。代入 Uhlmann 平行移动对称方程 $W^*\mathrm{d}W = (\mathrm{d}W)^* W$（`[Uhlmann1986]`），化简得 Sylvester 反对易方程：
$$\rho\,\mathcal{A}_{\mathrm{Uhl}} + \mathcal{A}_{\mathrm{Uhl}}\,\rho = \bigl[\sqrt{\rho},\, \mathrm{d}\sqrt{\rho}\bigr].$$
利用 $\mathrm{d}\sqrt{\rho} = (\sqrt{p_-}-\sqrt{p_+})\,\mathrm{d}P_-$ 及投影恒等式 $P_-\mathrm{d}P_- + (\mathrm{d}P_-)P_- = \mathrm{d}P_-$，右端交换子纯属 $(P_-, P_+)$ 块间非对角算符：
$$\bigl[\sqrt{\rho},\, \mathrm{d}\sqrt{\rho}\bigr] = (\sqrt{p_-} - \sqrt{p_+})^2\,\bigl[P_-,\, \mathrm{d}P_-\bigr] = \bigl(1 - 2\sqrt{p_- p_+}\bigr)\,\bigl[P_-,\, \mathrm{d}P_-\bigr] = \bigl(1 - \operatorname{sech}(\beta\Delta)\bigr)\,\bigl[P_-,\, \mathrm{d}P_-\bigr].$$
而对任意块间非对角算符 $X_{\mathrm{od}}$ 有 $\rho X_{\mathrm{od}} + X_{\mathrm{od}}\rho = (p_- + p_+) X_{\mathrm{od}} = X_{\mathrm{od}}$，故在全局 $\sqrt{\rho}$ 规范下**精确解出 Uhlmann 联络 1-形式**：
$$\mathcal{A}_{\mathrm{Uhl}}(k) = \bigl(1 - \operatorname{sech}(\beta\Delta)\bigr)\,\bigl[P_-(k),\, \mathrm{d}P_-(k)\bigr].$$
*(注：即便改在单动量 4 维巨正则 Fock 空间 $\Lambda^*\mathbb{C}^2$ 上计算 $\rho_{\mathrm{Fock}}(k) = Z^{-1} e^{-\beta\,\mathrm{d}\Gamma(h_\Delta(k))}$，$N=0,2$ 扇区不依赖 $k$，$N=1$ 扇区条件权重满足 $\frac{2\sqrt{\tilde{p}_-\tilde{p}_+}}{\tilde{p}_- + \tilde{p}_+} = \operatorname{sech}(\beta\Delta)$，非对角抑制因子依然精确为 $1 - \operatorname{sech}(\beta\Delta)$！)*

进一步转换至局部对角化本征标架 $U_{\mathrm{diag}}(k) = \bigl(|\psi_-(k)\rangle, |\psi_+(k)\rangle\bigr)$（其中 $A^{\mathrm{Berry}}_{ab} = \langle\psi_a | \mathrm{d}\psi_b\rangle$），规范变换给出本征标架下的 Uhlmann 联络与非阿贝尔曲率 $\tilde{\mathcal{F}}_{\mathrm{Uhl}} = \mathrm{d}\tilde{\mathcal{A}}_{\mathrm{Uhl}} + \tilde{\mathcal{A}}_{\mathrm{Uhl}} \wedge \tilde{\mathcal{A}}_{\mathrm{Uhl}}$：
$$(\tilde{\mathcal{A}}_{\mathrm{Uhl}})_{ab} = \frac{2\sqrt{p_a p_b}}{p_a + p_b}\,A^{\mathrm{Berry}}_{ab} = \begin{cases} A^{\mathrm{Berry}}_{aa}, & a = b, \\ \operatorname{sech}(\beta\Delta)\, A^{\mathrm{Berry}}_{ab}, & a \neq b, \end{cases}$$
利用全标架 Maurer–Cartan 平坦性 $\mathrm{d}A^{\mathrm{Berry}}_{--} = -A^{\mathrm{Berry}}_{-+} \wedge A^{\mathrm{Berry}}_{+-} = i\mathcal{F}(k)\,\mathrm{d}k_x \wedge \mathrm{d}k_y$，基态分量投影曲率为：
$$-i\bigl(\tilde{\mathcal{F}}_{\mathrm{Uhl}}\bigr)_{--} = \bigl(1 - \operatorname{sech}^2(\beta\Delta)\bigr)\,\mathcal{F}(k)\,\mathrm{d}k_x \wedge \mathrm{d}k_y = \tanh^2(\beta\Delta)\,\mathcal{F}(k)\,\mathrm{d}k_x \wedge \mathrm{d}k_y.$$

#### （2）与物理 Kubo 热电导的三重不可调和分歧
对比物理直流 Kubo 电 Hall 电导 $\sigma_H^{\mathrm{dc}}(h_\Delta)/G_0 = C\tanh(\beta\Delta/2)$，在高温极限 $\beta\Delta \ll 1$ 与全局拓扑上呈现三重严格分歧：
1. **高温渐近阶数失配（$O((\beta\Delta)^2)$ vs $O(\beta\Delta)$）**：
   - Uhlmann 联络幅值因子：$1 - \operatorname{sech}(\beta\Delta) = \frac{1}{2}(\beta\Delta)^2 - \frac{5}{24}(\beta\Delta)^4 + O((\beta\Delta)^6) = O\bigl((\beta\Delta)^2\bigr)$；
   - Uhlmann 本征投影曲率：$1 - \operatorname{sech}^2(\beta\Delta) = \tanh^2(\beta\Delta) = (\beta\Delta)^2 - \frac{2}{3}(\beta\Delta)^4 + O((\beta\Delta)^6) = O\bigl((\beta\Delta)^2\bigr)$（密度矩阵加权迹 $-i\operatorname{Tr}(\rho\mathcal{F}_{\mathrm{Uhl}})$ 更退化至 $\tanh^3(\beta\Delta) = O((\beta\Delta)^3)$）；
   - **物理 Kubo 电 Hall 电导**：$\tanh\!\left(\frac{\beta\Delta}{2}\right) = \frac{1}{2}(\beta\Delta) - \frac{1}{24}(\beta\Delta)^3 + O((\beta\Delta)^5) = O(\beta\Delta)$（一阶线性奇函数！）。
2. **全局拓扑平凡性（Budich–Diehl 定理 `[BD2015]`）**：
   对任意有限正温度 $0 < \beta < \infty$，$\rho(k) > 0$ 在整个 $\mathbb{T}^2$ 上严格正定，算术平方根 $W_0(k) = \sqrt{\rho(k)}$ 构成主 $U(n)$-丛 $\mathcal{P}_{\mathrm{Uhl}}(\rho) \to \mathbb{T}^2$ 的**全局光滑无奇点截面**！故主丛恒同构于平凡积丛 $\mathbb{T}^2 \times U(n)$，$\mathcal{A}_{\mathrm{Uhl}}$ 是 $\mathbb{T}^2$ 上全局光滑 1-形式，其第一陈类恒等于零：
   $$c_1\bigl(\mathcal{P}_{\mathrm{Uhl}}(\rho)\bigr) = \frac{i}{2\pi}\int_{\mathbb{T}^2} \operatorname{Tr}\bigl(\mathcal{F}_{\mathrm{Uhl}}(k)\bigr) \equiv 0 \qquad (\forall \beta \in (0,\infty)).$$
3. **离散跳变 vs 实解析连续演化**：即便人为通过一维大圆绕行 Uhlmann 相位拼接或纯度隙（purity gap）定义整数混合态指标（`[BD2015]`），该指标在临界温度 $T_c$ 发生从 $C$ 到 $0$ 的非解析阶跃，而真实热平衡体态电 Hall 电导 $\beta \mapsto C\tanh(\beta\Delta/2)$ 在 $(0,\infty)$ 上处处严格实解析且永不为零。故混合态和乐几何不能充当有限温线性输运的范畴目标。$\blacksquare$

---

## 第四章：泛极小可观测商（忠实分解）定理及完整数学证明（Universal Minimal Observable Quotient Theorems）

排除了在 $T > 0$ 过度遗忘能谱尺度的拓扑/混合态范畴后，我们严格证明框架 VI 中的两个有符号测度范畴——多体平方跃迁能隙测度 $\mathsf{Meas}^\pm((0,\infty))_{\mathrm{disc}}$ 与洁净能带能量曲率测度 $\mathsf{Meas}^\pm_c(\mathbb{R})_{\mathrm{disc}}$——**没有保留任何冗余自由度**：它们分别是频率正则化扫描与化学势热力学扫描下的**忠实（单射）极小可观测商**。

---

### 4.1 定理 A：多体跃迁能隙有符号测度的 Stieltjes–Perron 单射性与泛极小商定理

**定理 A（Stieltjes–Perron 单射重构与多体泛极小可观测商）**
设 $\mathcal{M}_1^\pm((0,\infty))$ 为正半轴 $(0,\infty)$ 上满足一阶缓增条件 $\int_{(0,\infty)} (1+u)^{-1}\,\mathrm{d}|\widetilde{\Gamma}|(u) < \infty$ 的实有符号 Radon/Borel 测度空间（包含全体有限有符号测度空间 $\mathsf{Meas}^\pm_{\mathrm{fin}}((0,\infty))$）。对任意 $\widetilde{\Gamma} \in \mathcal{M}_1^\pm((0,\infty))$，定义其在正开关参数射线 $s = (\hbar\eta)^2 \in (0,\infty)$ 上的 Stieltjes 响应变换：
$$\mathcal{S}[\widetilde{\Gamma}](s) := \int_{(0,\infty)} \frac{\mathrm{d}\widetilde{\Gamma}(u)}{u + s}, \qquad s \in (0,\infty).$$
则：
1. **（忠实单射性）** 线性算子 $\mathcal{S}: \mathcal{M}_1^\pm((0,\infty)) \to C^\omega((0,\infty), \mathbb{R})$ 是**严格单射**：若 $\widetilde{\Gamma}_1, \widetilde{\Gamma}_2 \in \mathcal{M}_1^\pm((0,\infty))$ 在具有正聚点的任意子集 $\Sigma \subset (0,\infty)$ 上满足 $\mathcal{S}[\widetilde{\Gamma}_1](s) = \mathcal{S}[\widetilde{\Gamma}_2](s)$（特别地，若对一切 $\eta > 0$ 有 $\mathcal{K}_{\beta,\mu,\eta}(X_1) = \mathcal{K}_{\beta,\mu,\eta}(X_2)$），则必有测度恒等 $\widetilde{\Gamma}_1 = \widetilde{\Gamma}_2$（等价地，线性跃迁能隙测度 $\Gamma_{X_1} = \Gamma_{X_2}$）。
2. **（显式实现满射性与泛极小商分解）** 对任意固定 $(\beta,\mu,\mathcal{A})$，每个有限支集有符号原子测度 $\sum_{r=1}^R W_r\,\delta_{u_r}$（$u_r > 0, W_r \in \mathbb{R}$）均可由 $\mathsf{CovSys}_B$ 中有限个显式二能级探针系统的堆叠 $\boxtimes_{r=1}^R X(u_r, W_r)$ 精确实现。因此，分解
   $$(\mathsf{CovSys}_B, \boxtimes) \xrightarrow{\;\;\widetilde{\Gamma}_{\beta,\mu}\;\;} \bigl(\mathsf{Meas}^\pm_{\mathrm{fin\text{-}supp}}((0,\infty))_{\mathrm{disc}}, +\bigr) \xhookrightarrow{\;\;\mathcal{S}\;\;} \bigl(C^\omega((0,\infty)_s, \mathbb{R})_{\mathrm{disc}}, +\bigr)$$
   是强对称幺半范畴中的**满-单（epi-mono）泛极小可观测商分解**：对任意对称幺半范畴 $\mathcal{Q}$ 及分解 $\{\mathcal{K}_{\beta,\mu,\eta}\}_{\eta>0}$ 的对称幺半函子 $\Phi: \mathsf{CovSys}_B \to \mathcal{Q}$（即 $\mathcal{K}_{\beta,\mu,\eta} = \overline{\mathcal{K}}_\eta \circ \Phi$），存在**唯一**的对称幺半商映射 $\Psi: \operatorname{Im}(\Phi) \to \mathsf{Meas}^\pm_{\mathrm{fin\text{-}supp}}((0,\infty))_{\mathrm{disc}}$ 使得 $\widetilde{\Gamma}_{\beta,\mu} = \Psi \circ \Phi$。

#### 定理 A 的严格数学证明

**第 1 步（割缝复平面解析延拓与全纯唯一性）**：
令 $\sigma := \widetilde{\Gamma}_1 - \widetilde{\Gamma}_2 \in \mathcal{M}_1^\pm((0,\infty))$，假设对一切 $s \in \Sigma \subset (0,\infty)$ 有 $\mathcal{S}[\sigma](s) = 0$，其中 $\Sigma$ 在 $(0,\infty)$ 中有聚点。
考虑割缝单连通域 $\Omega := \mathbb{C} \setminus (-\infty, 0]$。对任意紧集 $K \subset \Omega$，存在常数 $C_K > 0$ 使得对一切 $u \in (0,\infty)$ 与 $z \in K$ 有 $|u + z| \ge C_K^{-1}(1 + u)$。由缓增可积条件 $\int_{(0,\infty)} (1+u)^{-1}\,\mathrm{d}|\sigma|(u) < \infty$，被积函数 $(u+z)^{-1}$ 在 $K$ 上受 $|\sigma|$-可积函数 $C_K(1+u)^{-1}$ 一致控制。根据控制收敛定理与 Morera 定理，复变函数
$$F(z) := \int_{(0,\infty)} \frac{\mathrm{d}\sigma(u)}{u + z}, \qquad z \in \Omega = \mathbb{C} \setminus (-\infty, 0]$$
在连通域 $\Omega$ 上全纯。因 $F|_{\Sigma} = 0$ 且 $\Sigma$ 在 $\Omega$ 内有聚点，由全纯函数唯一性定理（Identity Theorem），在全域 $\Omega$ 上恒有 $F(z) \equiv 0$。

**第 2 步（负实轴上下岸跃变的 Cauchy–Poisson 核表达）**：
对任意 $x > 0$ 与 $\varepsilon > 0$，两点 $z_\mp = -x \mp i\varepsilon$ 均属于 $\Omega$。因 $\sigma$ 为实有符号测度，计算上下岸差值：
$$0 \equiv \frac{F(-x - i\varepsilon) - F(-x + i\varepsilon)}{2\pi i} = \frac{1}{2\pi i}\int_{(0,\infty)} \left(\frac{1}{u - x - i\varepsilon} - \frac{1}{u - x + i\varepsilon}\right)\mathrm{d}\sigma(u) = \int_{(0,\infty)} P_\varepsilon(u - x)\,\mathrm{d}\sigma(u),$$
其中 $P_\varepsilon(t) := \frac{1}{\pi}\frac{\varepsilon}{t^2 + \varepsilon^2}$ 为 $\mathbb{R}$ 上的标准 Cauchy–Poisson 恒等逼近核（满足 $P_\varepsilon > 0$ 且 $\int_{\mathbb{R}} P_\varepsilon(t)\,\mathrm{d}t = 1$）。

**第 3 步（对紧支集连续检验函数的 Fubini 交换与控制收敛）**：
任取紧支集连续函数 $\varphi \in C_c((0,\infty))$，设 $\operatorname{supp}\varphi \subset [a, b] \subset (0,\infty)$（$0 < a < b < \infty$）。将上式对 $\varphi(x)\,\mathrm{d}x$ 在 $[a,b]$ 上积分得
$$0 = \int_a^b \varphi(x)\left(\int_{(0,\infty)} P_\varepsilon(u - x)\,\mathrm{d}\sigma(u)\right)\mathrm{d}x.$$
现对一切 $\varepsilon \in (0, a/2]$ 检验乘积测度 $|\sigma| \times \mathrm{d}x$ 上的绝对可积性：
- 当 $u \in (0, 2b]$ 时，$\int_a^b |\varphi(x)| P_\varepsilon(u-x)\,\mathrm{d}x \le \|\varphi\|_\infty \int_{\mathbb{R}} P_\varepsilon(t)\,\mathrm{d}t = \|\varphi\|_\infty$，且因 $\sigma$ 为 $(0,\infty)$ 上的 Radon 测度（注意若 $\sigma$ 在 $0$ 附近局部有限，对任意 $\varepsilon \in (0, a/2]$，更可进一步拆为 $u \in (0, a/2]$ 与 $u \in (a/2, 2b]$：在 $u \in (0, a/2], x \in [a,b]$ 上有 $|u-x| \ge a/2$，故 $P_\varepsilon(u-x) \le \frac{4\varepsilon}{\pi a^2} \le \frac{2}{\pi a}$；而在紧集 $[a/2, 2b]$ 上 $|\sigma|([a/2, 2b]) < \infty$！注意：一阶条件 $\int_{(0,\infty)}(1+u)^{-1}\mathrm{d}|\sigma|(u) < \infty$ 本身已蕴涵 $|\sigma|((0, 2b]) \le (1+2b)\int_{(0,2b]}(1+u)^{-1}\mathrm{d}|\sigma|(u) < \infty$，即 $\sigma$ 在 $0$ 附近自动有限！）；
- 当 $u > 2b$ 时，对一切 $x \in [a,b]$ 有 $u - x \ge u - b > \frac{1}{2}u$，故 $P_\varepsilon(u - x) \le \frac{4\varepsilon}{\pi u^2} \le \frac{2a}{\pi u^2} \le \frac{C_{a,b}}{1 + u}$，从而 $\int_a^b |\varphi(x)| P_\varepsilon(u-x)\,\mathrm{d}x \le \frac{(b-a)\|\varphi\|_\infty C_{a,b}}{1 + u}$。

合并两区，存在与 $\varepsilon \in (0, a/2]$ 无关的常数 $M_{\varphi,a,b} > 0$，使得对一切 $u \in (0,\infty)$ 与 $\varepsilon \in (0, a/2]$ 成立一致控制界：
$$\int_a^b |\varphi(x)|\,P_\varepsilon(u - x)\,\mathrm{d}x \;\le\; \frac{M_{\varphi,a,b}}{1 + u} \;\in\; L^1\bigl((0,\infty), |\sigma|\bigr).$$
故由 Fubini 定理可合法交换积分次序：
$$0 = \int_{(0,\infty)} \Phi_\varepsilon(u)\,\mathrm{d}\sigma(u), \qquad \Phi_\varepsilon(u) := \int_a^b \varphi(x)\,P_\varepsilon(u - x)\,\mathrm{d}x.$$
将 $\varphi$ 以零延拓至全直线 $\mathbb{R}$，因 $\varphi \in C_c(\mathbb{R})$ 一致连续，当 $\varepsilon \downarrow 0$ 时有 $\Phi_\varepsilon(u) \to \varphi(u)$ 在 $(0,\infty)$ 上一致成立，且 $|\Phi_\varepsilon(u)| \le M_{\varphi,a,b}(1+u)^{-1} \in L^1(|\sigma|)$。应用 Lebesgue 控制收敛定理得：
$$0 = \lim_{\varepsilon \downarrow 0} \int_{(0,\infty)} \Phi_\varepsilon(u)\,\mathrm{d}\sigma(u) = \int_{(0,\infty)} \varphi(u)\,\mathrm{d}\sigma(u), \qquad \forall \varphi \in C_c((0,\infty)).$$
由局部紧 Hausdorff 空间 $(0,\infty)$ 上的 Riesz–Markov–Kakutani 表示定理，必有 $\sigma = 0$，即 $\widetilde{\Gamma}_1 = \widetilde{\Gamma}_2$。进一步由正半轴微分同胚 $\mathrm{sq}(g) = g^2: (0,\infty) \xrightarrow{\sim} (0,\infty)$ 的推前可逆性，线性跃迁能隙测度亦唯一确定（$\Gamma_1 = \Gamma_2$）。同时，对任意连续观测区间 $(a,b) \subset (0,\infty)$，成立显式 **Stieltjes–Perron 边界重构公式**：
$$\widetilde{\Gamma}\bigl((a,b)\bigr) + \frac{1}{2}\widetilde{\Gamma}(\{a\}) + \frac{1}{2}\widetilde{\Gamma}(\{b\}) = \lim_{\varepsilon \downarrow 0} \frac{1}{2\pi i}\int_a^b \Bigl(\mathcal{S}[\widetilde{\Gamma}](-x - i\varepsilon) - \mathcal{S}[\widetilde{\Gamma}](-x + i\varepsilon)\Bigr)\,\mathrm{d}x.$$
*(有限维推论：若 $\widetilde{\Gamma}_X = \sum_{r=1}^R W_r\,\delta_{u_r}$，$0 < u_1 < \dots < u_R$，则 $F(z) = \sum_{r=1}^R \frac{W_r}{u_r + z}$ 为具有单极点 $z = -u_r$ 与留数 $W_r$ 的有理函数，仅需在 $2R$ 个互异正则化参数 $\eta_1, \dots, \eta_{2R} > 0$ 处测量 $\mathcal{K}_{\beta,\mu,\eta_k}(X)$ 即可唯一代数反解全部跃迁能隙 $g_r = \sqrt{u_r}$ 与权重 $W_r$！)*

**第 4 步（二能级探针显式满射实现与泛性质）**：
对任意给定的正平方能隙 $u = g^2 > 0$（$g > 0$）与任意实权重 $W \in \mathbb{R}$，在 $\mathsf{CovSys}_B$ 中构造偶二能级中性系统 $X(u, W) := (\mathbb{C}^2, \mathrm{d}, \widehat{N}=0, H(a))$：
$$H(a) := \frac{g}{2}\sigma_z - \alpha a_x \sigma_x - \gamma a_y \sigma_y, \qquad \text{取 } \alpha = 1,\;\; \gamma = \frac{\mathcal{A}\,W}{2\hbar\,\tanh(\beta g / 2)}.$$
在 $a=0$ 处本征值为 $E_\mp = \mp g/2$（唯一正能隙 $g = \sqrt{u} > 0$），Gibbs 概率差 $p_- - p_+ = \tanh(\beta g / 2) > 0$，流算符 $J_x = \sigma_x, J_y = \gamma\sigma_y$，跃迁虚部 $\operatorname{Im}\bigl[(J_y)_{-+}(J_x)_{+-}\bigr] = \operatorname{Im}[(i\gamma)(1)] = \gamma$，故其谱测度精确为单原子测度 $\widetilde{\Gamma}_{X(u,W)} = W\,\delta_u$。对任意有限原子测度 $\sum_{r=1}^R W_r\,\delta_{u_r}$，取独立堆叠 $\boxtimes_{r=1}^R X(u_r, W_r)$（若 $R=0$ 取单位元 $\mathbf{1}$），由可加性立得 $\widetilde{\Gamma}_{\boxtimes_r X(u_r, W_r)} = \sum_{r=1}^R W_r\,\delta_{u_r}$，证毕满射性。结合 $\mathcal{S}$ 的单射性，对任意满足 $\mathcal{S}\circ\widetilde{\Gamma}_{\beta,\mu} = \overline{\mathcal{K}}\circ\Phi$ 的幺半分解 $\Phi$，定义 $\Psi(\Phi(X)) := \mathcal{S}^{-1}(\overline{\mathcal{K}}(\Phi(X))) = \widetilde{\Gamma}_{\beta,\mu}(X)$ 即得良定义且唯一的对称幺半商态射。$\blacksquare$

---

### 4.2 定理 B：化学势扫描的 Fourier 非零单射重构定理与 Středa–Xiao–Niu 热力学正合微分序列

**定理 B（Fermi–Dirac 化学势扫描的 Fourier 单射性与 Středa–Berry 热力学微分序列）**
固定任意逆温度 $\beta = (k_B T)^{-1} \in (0,\infty)$。设 $\nu \in \mathsf{Meas}^\pm(\mathbb{R})$ 为实轴 $\mathbb{R}$ 上的任意有限实有符号 Borel 测度（特别包含洁净能带范畴 $\mathsf{CovBand}_{\mathbb{T}^2}$ 所生成的一切紧支集有符号能量曲率测度 $\nu_X \in \mathsf{Meas}^\pm_c(\mathbb{R})$，其支集满足 $\operatorname{supp}\nu_X \subset [\min_{b,k}\epsilon_b(k),\, \max_{b,k}\epsilon_b(k)]$）。
1. **（Středa–Xiao–Niu 热力学正合微分恒等式）** 对任意紧支集（或线性增长可积）有符号曲率测度 $\nu_X \in \mathsf{Meas}^\pm_c(\mathbb{R})$，定义其拓扑轨道磁化 Berry 泛函与反常热电 Nernst Berry 泛函（`[Streda1982]`, `[XSN2005]`, `[SVXN2007]`, `[XCN2010]`）：
   $$M_{z,\mathrm{berry}}(T,\mu; X) := \frac{e}{h\beta}\int_{\mathbb{R}} \ln\!\bigl(1 + e^{-\beta(E-\mu)}\bigr)\,\mathrm{d}\nu_X(E), \qquad \alpha_{yx}^{\mathrm{dc,berry}}(T,\mu; X) := \frac{k_B e}{h}\int_{\mathbb{R}} s_{\beta,\mu}(E)\,\mathrm{d}\nu_X(E),$$
   其中单模费米熵核为 $s_{\beta,\mu}(E) := -f_{\beta,\mu}\ln f_{\beta,\mu} - (1-f_{\beta,\mu})\ln(1-f_{\beta,\mu})$。则在全热力学半平面 $(T,\mu) \in (0,\infty)\times\mathbb{R}$ 上**处处严格成立闭微分 1-形式与广义 Středa 恒等式**：
   $$e\left(\frac{\partial M_{z,\mathrm{berry}}(T,\mu; X)}{\partial \mu}\right)_T = \sigma_H^{\mathrm{dc}}(T,\mu; X) = G_0\int_{\mathbb{R}} f_{\beta,\mu}(E)\,\mathrm{d}\nu_X(E), \qquad \left(\frac{\partial M_{z,\mathrm{berry}}(T,\mu; X)}{\partial T}\right)_\mu = \alpha_{yx}^{\mathrm{dc,berry}}(T,\mu; X),$$
   即 $\mathrm{d}M_{z,\mathrm{berry}} = \frac{1}{e}\sigma_H^{\mathrm{dc}}\,\mathrm{d}\mu + \alpha_{yx}^{\mathrm{dc,berry}}\,\mathrm{d}T$，且交叉 Maxwell–Kelvin 可积关系 $\left(\frac{\partial\sigma_H^{\mathrm{dc}}}{\partial T}\right)_\mu = e\left(\frac{\partial\alpha_{yx}^{\mathrm{dc,berry}}}{\partial\mu}\right)_T$ 恒成立。*(注：总热力学轨道磁化 $M_z^{\mathrm{tot}} = M_{z,\mathrm{self}} + M_{z,\mathrm{berry}}$ 中另含波包自转磁矩项 $M_{z,\mathrm{self}} = \sum_b \int_{\mathbb{T}^2} m_b(k) f_{\beta,\mu}(\epsilon_b)\frac{\mathrm{d}^2k}{(2\pi)^2}$；当 $T \to 0$ 且 $\mu$ 位于能隙内时 $\partial_\mu M_{z,\mathrm{self}} \to 0$，退化为经典零温有能隙 Středa 公式 $e\partial_\mu M_z^{\mathrm{tot}}(0,\mu) = \sigma_H^{\mathrm{dc}}(0,\mu)$；而在任意 $T > 0$ 下，与 $\nu_X$ 严格对偶的精确反导数恰为拓扑部分 $M_{z,\mathrm{berry}}$。)*
2. **（热展宽核 Fourier 变换处处非零定理）** 记 Fermi 占据核 $K_\beta(u) := (1 + e^{\beta u})^{-1}$（从而 $f_{\beta,\mu}(E) = K_\beta(E - \mu)$），定义正偶热展宽导数核
   $$\kappa_\beta(u) := -\partial_u K_\beta(u) = \frac{\beta}{4}\operatorname{sech}^2\!\left(\frac{\beta u}{2}\right) > 0 \qquad \bigl(\text{满足 }\partial_\mu f_{\beta,\mu}(E) = -\partial_E f_{\beta,\mu}(E) = \kappa_\beta(\mu - E)\bigr).$$
   在标准 Fourier 变换 $\widehat{\phi}(\xi) := \int_{\mathbb{R}} e^{-i\xi u}\phi(u)\,\mathrm{d}u$ 下，成立精确闭合解析公式：
   $$\widehat{(-\partial_u K_\beta)}(\xi) = \widehat{\kappa_\beta}(\xi) = \frac{\pi\xi/\beta}{\sinh(\pi\xi/\beta)} > 0 \qquad (\forall \xi \in \mathbb{R}, \;\text{其中 }\xi=0\text{ 处取连续极限 }1).$$
3. **（化学势扫描忠实单射重构定理）** 固定**单一**正逆温度 $\beta \in (0,\infty)$，映射 $\mathcal{T}_\beta: \mathsf{Meas}^\pm(\mathbb{R}) \to C^\omega(\mathbb{R}_\mu, \mathbb{R})$，$\mathcal{T}_\beta[\nu](\mu) := \int_{\mathbb{R}} f_{\beta,\mu}(E)\,\mathrm{d}\nu(E)$ 是**严格单射**：若两个有限（特别地，紧支集）有符号曲率测度 $\nu_1, \nu_2 \in \mathsf{Meas}^\pm(\mathbb{R})$ 在 $\mathbb{R}$ 的任意开区间 $(\mu_1, \mu_2)$（或含实聚点的子集）上满足 $\mathcal{T}_\beta[\nu_1](\mu) = \mathcal{T}_\beta[\nu_2](\mu)$，则必有 $\nu_1 = \nu_2$。从而单一正温度下的化学势扫描唯一重构整个能量曲率测度 $\nu_X$，并唯一决定**一切其他温度 $T' > 0$** 下的 $\sigma_H^{\mathrm{dc}}(T',\mu')$、$M_{z,\mathrm{berry}}(T',\mu')$、$\alpha_{yx}^{\mathrm{dc,berry}}(T',\mu')$ 以及 $T \to 0$ 时的全部陈数台阶！

#### 定理 B 的严格数学证明

**第 1 步（Středa–Xiao–Niu 热力学偏导恒等式的严格验证）**：
对紧支集有限有符号测度 $\nu_X \in \mathsf{Meas}^\pm_c(\mathbb{R})$，设 $\operatorname{supp}\nu_X \subset [-M, M]$。被积函数 $\phi(\beta,\mu,E) := \beta^{-1}\ln\bigl(1 + e^{-\beta(E-\mu)}\bigr)$ 在 $(0,\infty)\times\mathbb{R}\times[-M,M]$ 上无穷次连续可微，其偏导数分别为：
$$\frac{\partial}{\partial \mu}\left[\frac{1}{\beta}\ln\!\bigl(1 + e^{-\beta(E-\mu)}\bigr)\right] = \frac{1}{\beta}\cdot\frac{+\beta\,e^{-\beta(E-\mu)}}{1 + e^{-\beta(E-\mu)}} = \frac{1}{e^{\beta(E-\mu)} + 1} = f_{\beta,\mu}(E),$$
以及（令 $\beta = (k_B T)^{-1}$，对 $T$ 在固定 $\mu$ 下求导）：
$$\frac{\partial}{\partial T}\left[k_B T\ln\!\bigl(1 + e^{-(E-\mu)/(k_B T)}\bigr)\right] = k_B\left[\ln\!\bigl(1 + e^{-\beta(E-\mu)}\bigr) + \frac{\beta(E-\mu)}{e^{\beta(E-\mu)} + 1}\right] = k_B\bigl[-f_{\beta,\mu}\ln f_{\beta,\mu} - (1-f_{\beta,\mu})\ln(1-f_{\beta,\mu})\bigr] = k_B\,s_{\beta,\mu}(E),$$
其中最后一步使用了恒等式 $-f\ln f - (1-f)\ln(1-f) = \ln(1+e^u) - \frac{u e^u}{1+e^u} = \ln(1+e^{-u}) + \frac{u}{1+e^u}$（$u = \beta(E-\mu)$）。在紧集 $[-M,M]$ 上两个偏导数均有界，由控制收敛定理可直接在积分号下求导：
$$e\left(\frac{\partial M_{z,\mathrm{berry}}}{\partial \mu}\right)_T = e\cdot\frac{e}{h}\int_{\mathbb{R}} f_{\beta,\mu}(E)\,\mathrm{d}\nu_X(E) = G_0\int_{\mathbb{R}} f_{\beta,\mu}(E)\,\mathrm{d}\nu_X(E) = \sigma_H^{\mathrm{dc}}(T,\mu; X),$$
$$\left(\frac{\partial M_{z,\mathrm{berry}}}{\partial T}\right)_\mu = \frac{k_B e}{h}\int_{\mathbb{R}} s_{\beta,\mu}(E)\,\mathrm{d}\nu_X(E) = \alpha_{yx}^{\mathrm{dc,berry}}(T,\mu; X),$$
且二阶混合偏导连续性 $\partial_T \partial_\mu M_{z,\mathrm{berry}} = \partial_\mu \partial_T M_{z,\mathrm{berry}}$ 直接给出 $\partial_T \sigma_H^{\mathrm{dc}} = e\,\partial_\mu \alpha_{yx}^{\mathrm{dc,berry}}$。

**第 2 步（热展宽核 $\kappa_\beta$ 的矩形围道二阶极点留数计算）**：
计算 $\widehat{\kappa_\beta}(\xi) = \int_{-\infty}^{+\infty} e^{-i\xi u}\,\frac{\beta}{4}\operatorname{sech}^2\!\left(\frac{\beta u}{2}\right)\mathrm{d}u$。
- 当 $\xi = 0$ 时，$\widehat{\kappa_\beta}(0) = \left[\frac{1}{2}\tanh\!\left(\frac{\beta u}{2}\right)\right]_{-\infty}^{+\infty} = 1 = \lim_{\xi\to 0}\frac{\pi\xi/\beta}{\sinh(\pi\xi/\beta)}$。
- 当 $\xi \neq 0$ 时，作换元 $t = \frac{\beta u}{2}$（$\mathrm{d}u = \frac{2}{\beta}\mathrm{d}t$），并记无量纲频率 $\omega := \frac{2\xi}{\beta} \neq 0$，则
  $$\widehat{\kappa_\beta}(\xi) = \frac{1}{2}\int_{-\infty}^{+\infty} \frac{e^{-i\omega t}}{\cosh^2 t}\,\mathrm{d}t.$$
  在复 $z$-平面上取逆时针矩形围道 $\Gamma_R$：底边 $[-R, R]$、右边 $R + i[0,\pi]$、顶边 $[R, -R] + i\pi$、左边 $-R + i[\pi, 0]$（$R > 0$），积分亚纯函数 $h(z) := \frac{e^{-i\omega z}}{\cosh^2 z}$：
  1. *顶边准周期平移*：在 $z = t + i\pi$ 上，$\cosh(t + i\pi) = -\cosh t \implies \cosh^2(t + i\pi) = \cosh^2 t$，且 $e^{-i\omega(t+i\pi)} = e^{\pi\omega} e^{-i\omega t}$，故顶边（从 $+R+i\pi$ 到 $-R+i\pi$）积分为 $-e^{\pi\omega}\int_{-R}^R \frac{e^{-i\omega t}}{\cosh^2 t}\,\mathrm{d}t$；
  2. *左右竖边渐近消没*：在 $z = \pm R + iy$（$y \in [0,\pi]$）上，$|\cosh(\pm R + iy)|^2 = \sinh^2 R + \cos^2 y \ge \sinh^2 R$，而 $|e^{-i\omega(\pm R + iy)}| = e^{\omega y} \le e^{\pi|\omega|}$，故两条竖边积分模长均不超过 $\frac{\pi e^{\pi|\omega|}}{\sinh^2 R} \xrightarrow{R\to\infty} 0$；
  3. *带域内唯一二阶极点留数*：在水平带 $0 < \operatorname{Im} z < \pi$ 内，$\cosh z = 0$ 有唯一零点 $z_0 = \frac{i\pi}{2}$，为 $h(z)$ 的二阶极点。令 $z = \frac{i\pi}{2} + w$，利用 $\cosh\!\left(\frac{i\pi}{2} + w\right) = i\sinh w = iw\bigl(1 + \frac{w^2}{6} + O(w^4)\bigr)$ 展开 Laurent 级数：
     $$\frac{e^{-i\omega(i\pi/2 + w)}}{\cosh^2(i\pi/2 + w)} = e^{\pi\omega/2}\bigl(1 - i\omega w + O(w^2)\bigr)\left(-\frac{1}{w^2} + \frac{1}{3} + O(w^2)\right) = e^{\pi\omega/2}\left(-\frac{1}{w^2} + \frac{i\omega}{w} + O(1)\right),$$
     读取 $w^{-1}$ 项系数得精确留数 $\operatorname{Res}_{z = i\pi/2} h(z) = i\omega\,e^{\pi\omega/2}$。

  由 Cauchy 留数定理令 $R \to \infty$：
  $$(1 - e^{\pi\omega})\int_{-\infty}^{+\infty} \frac{e^{-i\omega t}}{\cosh^2 t}\,\mathrm{d}t = 2\pi i \cdot \bigl(i\omega\,e^{\pi\omega/2}\bigr) = -2\pi\omega\,e^{\pi\omega/2}.$$
  将两边同除以 $2(1 - e^{\pi\omega}) = -4\,e^{\pi\omega/2}\sinh(\pi\omega/2)$ 并代回 $\frac{\omega}{2} = \frac{\xi}{\beta}$，立得：
  $$\widehat{\kappa_\beta}(\xi) = \frac{-2\pi\omega\,e^{\pi\omega/2}}{-4\,e^{\pi\omega/2}\sinh(\pi\omega/2)} = \frac{\pi\omega/2}{\sinh(\pi\omega/2)} = \frac{\pi\xi/\beta}{\sinh(\pi\xi/\beta)} > 0 \qquad (\forall \xi \in \mathbb{R}).$$

**第 3 步（卷积消去与有符号测度的 Fourier–Stieltjes 唯一重构）**：
设 $\nu_1, \nu_2 \in \mathsf{Meas}^\pm(\mathbb{R})$ 为有限有符号测度，令 $\sigma := \nu_1 - \nu_2$（全变差 $|\sigma|(\mathbb{R}) < \infty$）。
首先，对复化学势 $\zeta = \mu + i\vartheta$，当 $|\vartheta| < \frac{\pi}{2\beta}$ 时，$|1 + e^{\beta(E-\mu)-i\beta\vartheta}| \ge \cos(\beta|\vartheta|) > 0$ 对一切 $E \in \mathbb{R}$ 一致有正下界，故 $\zeta \mapsto \int_{\mathbb{R}} (1 + e^{\beta(E-\zeta)})^{-1}\mathrm{d}\sigma(E)$ 在水平带域 $\{|\operatorname{Im}\zeta| < \frac{\pi}{2\beta}\}$ 内全纯。若 $\mathcal{T}_\beta[\nu_1](\mu) = \mathcal{T}_\beta[\nu_2](\mu)$ 在任意开区间 $(\mu_1,\mu_2)$（或含实聚点的集合）上成立，全纯唯一性定理立即保证在整条实轴 $\mu \in \mathbb{R}$ 上恒有 $\int_{\mathbb{R}} f_{\beta,\mu}(E)\,\mathrm{d}\sigma(E) \equiv 0$。
因 $|\partial_\mu f_{\beta,\mu}(E)| = \kappa_\beta(\mu - E) \le \frac{\beta}{4}$ 一致有界且 $|\sigma|(\mathbb{R}) < \infty$，对 $\mu$ 求导得卷积恒等式：
$$(\kappa_\beta * \sigma)(\mu) = \int_{\mathbb{R}} \kappa_\beta(\mu - E)\,\mathrm{d}\sigma(E) = 0 \qquad (\forall \mu \in \mathbb{R}).$$
由于 $\kappa_\beta \in L^1(\mathbb{R})$（$\|\kappa_\beta\|_{L^1} = 1$）且 $\sigma$ 为有限有符号 Borel 测度，由 Fubini 定理知 $\kappa_\beta * \sigma \in L^1(\mathbb{R})$，且其 Fourier 变换满足乘积定理：
$$0 \equiv \widehat{(\kappa_\beta * \sigma)}(\xi) = \widehat{\kappa_\beta}(\xi)\,\widehat{\sigma}(\xi) = \frac{\pi\xi/\beta}{\sinh(\pi\xi/\beta)}\,\widehat{\sigma}(\xi) \qquad (\forall \xi \in \mathbb{R}),$$
其中 $\widehat{\sigma}(\xi) := \int_{\mathbb{R}} e^{-i\xi E}\,\mathrm{d}\sigma(E)$。由第 2 步所证 $\frac{\pi\xi/\beta}{\sinh(\pi\xi/\beta)} > 0$ 在 $\mathbb{R}$ 上**处处无零点**，两边相除即得
$$\widehat{\sigma}(\xi) = \int_{\mathbb{R}} e^{-i\xi E}\,\mathrm{d}\sigma(E) \equiv 0 \qquad (\forall \xi \in \mathbb{R}).$$
最后，任取 Schwartz 速降函数 $\psi \in \mathcal{S}(\mathbb{R})$，由 Fourier 逆变换 $\psi(E) = \frac{1}{2\pi}\int_{\mathbb{R}} e^{i\xi E}\widehat{\psi}(\xi)\,\mathrm{d}\xi$ 及 $\widehat{\psi} \in L^1(\mathbb{R}), |\sigma|(\mathbb{R}) < \infty$，应用 Fubini 定理得：
$$\int_{\mathbb{R}} \psi(E)\,\mathrm{d}\sigma(E) = \frac{1}{2\pi}\int_{\mathbb{R}} \widehat{\psi}(\xi)\left(\int_{\mathbb{R}} e^{i\xi E}\,\mathrm{d}\sigma(E)\right)\mathrm{d}\xi = \frac{1}{2\pi}\int_{\mathbb{R}} \widehat{\psi}(\xi)\,\widehat{\sigma}(-\xi)\,\mathrm{d}\xi = 0.$$
因 $\mathcal{S}(\mathbb{R})$ 在紧致无穷远消没连续函数空间 $(C_0(\mathbb{R}), \|\cdot\|_\infty)$ 中稠密，由 Riesz–Markov–Kakutani 表示定理得 $\sigma = 0$，即 $\nu_1 = \nu_2$！（特别地，当 $\nu_1, \nu_2 \in \mathsf{Meas}^\pm_c(\mathbb{R})$ 时，由 Paley–Wiener–Schwartz 定理，$\widehat{\sigma}(\xi)$ 更可延拓为指数型整函数。）$\blacksquare$

> **物理与数值反问题的分辨率推论（Exponential Thermal Deconvolution Scale）**：
> 定理 B 一方面在严格数学意义下证明了单温度化学势扫描 $\mu \mapsto \sigma_H^{\mathrm{dc}}(\beta,\mu)$ 无损编码了完整有符号曲率测度 $\nu_X$；另一方面，精确传递函数在高频极限 $|\xi| \to \infty$ 下的指数衰减率
> $$\widehat{\kappa_\beta}(\xi) = \frac{\pi\xi/\beta}{\sinh(\pi\xi/\beta)} \;\underset{|\xi|\to\infty}{\sim}\; \frac{2\pi|\xi|}{\beta}\,e^{-\pi|\xi| k_B T}$$
> 定量揭示了有限温实验反演谱曲率精细结构（特征能量间隔 $\delta E \sim 2\pi / |\xi|$）的病态条件数 $\operatorname{cond}(|\xi|) \propto \exp(\pi |\xi| k_B T) = \exp(2\pi^2 k_B T / \delta E)$，给出了热展宽分辨率极限 $\delta E_{\mathrm{th}} \simeq \pi k_B T$ 的精确调和分析定标律！

---

## 第五章：对 Lean 4 形式化命题锁定与可证伪实验预言的综合指引

综合上述六大数学框架的函子谱系、五大结构性阻碍与两大忠实单射商定理，我们提炼出供下游双盲评审、Lean 4 / Mathlib4 高阶命题锁定与实验检验的四项核心准则：

1. **态射协变性锁定准则（对应阻碍 a）**：在形式化含参数探针/磁通扭转的系统范畴时，绝不可将参数依赖酉变换 $W(a)$ 下的朴素偏导 $-\partial_{a_i}(W H W^*)$ 等同于共轭流算符；必须要么显式将态射限制为探针无关酉算符（或 2-喷流交织算符 $\mathsf{Jet}^2\mathsf{Hall}_{\mathcal{A}}$），要么在对象中绑定酉 Ehresmann 参考联络 $\nabla_i$ 使得交换子缺陷 $[(\partial_i W)W^*, H']$ 恒等对消。
2. **反拓扑因子化见证（对应阻碍 b, c, d, e）**：单单保留基态投影丛 $P_0(k)$、非交换 $K_0(\mathcal{A})$ 类、微分上同调陈-西蒙斯类 $\widehat{H}^4$、裸 $\mathsf{UMTC}$ / Witt 群乃至 $U(1)$-交叉编织范畴 $\mathcal{C}_{U(1)}^\times$，均在保能隙标度变换 $\Delta_1 \neq \Delta_2$（如总陈数为零的双层反向堆叠 $(C=+1, \Delta_1) \boxtimes (C=-1, \Delta_2)$，$\sigma_H^{\mathrm{dc}}(\beta,0)/G_0 = \tanh(\beta\Delta_1/2) - \tanh(\beta\Delta_2/2) \neq 0$！）上产生非零有限温热激活电 Hall 流；同时该响应在高温呈一阶线性奇函数 $O(\beta\Delta)$，可直接证伪任何呈二阶偶抑制 $1 - \operatorname{sech}(\beta\Delta) = O((\beta\Delta)^2)$ 或离散阶跃的混合态 Uhlmann 几何相位假说。
3. **满射参数锥与有符号谱测度泛极小商锁定（对应定理 A 与定理 B）**：在 Lean 4 命题锁定中：
   - 多体正则化响应应因子化至平方能隙有符号测度（或有限原子和 $\sum_r W_r (u_r + s)^{-1}$），并利用有理函数极点/Cauchy–Poisson 核唯一性锁定非退化满射参数锥；
   - 洁净能带直流响应应因子化至有符号能量曲率测度 $\nu_X$，同时锁定 Středa–Xiao–Niu 精确微分链 $e\,\partial_\mu M_{z,\mathrm{berry}}(\beta,\mu) = \sigma_H^{\mathrm{dc}}(\beta,\mu)$ 与正定热展宽核 $-\partial_E f_{\beta,\mu}(E) = f_{\beta,\mu}(E)(1 - f_{\beta,\mu}(E))/\beta^{-1} = \frac{\beta}{4}\operatorname{sech}^2\bigl(\frac{\beta(E-\mu)}{2}\bigr)$。
4. **跨温度无参数实验重构预言（Falsifiable Experimental Protocol）**：在双栅极二维陈绝缘体（如转角 $\mathrm{MoTe}_2$ 或量子反常 Hall 异质结）中，在单一基准温度 $T_0 > 0$ 下通过顶/底栅扫描化学势 $\mu$ 测量直流 Hall 电导曲线 $\sigma_H^{\mathrm{dc}}(T_0, \mu)$：
   - **预言 1（零总陈数补偿堆叠的热激活电 Hall 峰）**：将两个相反手征但不同能隙（$\Delta_1 < \Delta_2$，$C_1 = +1, C_2 = -1$）的独立绝缘层解耦堆叠，在 $T \to 0$ 及 $T \to \infty$ 时 $\sigma_H^{\mathrm{dc}}$ 均趋于 $0$，但在中间特征温度 $k_B T_* \sim (\Delta_2 - \Delta_1)/\ln(\Delta_2/\Delta_1)$ 处必然涌现幅度为 $G_0\bigl[\tanh(\beta_*\Delta_2/2) - \tanh(\beta_*\Delta_1/2)\bigr]$（符号与大能隙层相同！）的非量子化反常横向电导峰；
   - **预言 2（跨温度/跨响应无自由参数重构与热磁积分检验）**：由定理 B，经正则化 Fourier 逆滤波器 $\widehat{\kappa_{\beta_0}}(\xi)^{-1} = \frac{\sinh(\pi\xi k_B T_0)}{\pi\xi k_B T_0}$（在 $|\xi| \lesssim (\pi k_B T_0)^{-1}$ 频带内）从 $T_0$ 单温电导扫描反演出的 $\nu_X(E)$，无需拟合任何微观能带参数，即可定量预言任意更高温度 $T' > T_0$（此时前向传递比值 $\frac{\widehat{\kappa_{\beta'}}(\xi)}{\widehat{\kappa_{\beta_0}}(\xi)} = \frac{T' \sinh(\pi\xi k_B T_0)}{T_0 \sinh(\pi\xi k_B T')} \underset{|\xi|\to\infty}{\sim} \frac{T'}{T_0} e^{-\pi|\xi|k_B(T'-T_0)}$ 在 $\xi=0$ 处归一为 $1$ 且在高频**严格指数良态衰减、零病态噪声放大**！）下的全部电 Hall 曲线 $\sigma_H^{\mathrm{dc}}(T',\mu)$ 及拓扑轨道磁化差分 $M_{z,\mathrm{berry}}(T',\mu_2) - M_{z,\mathrm{berry}}(T',\mu_1) = \frac{1}{e}\int_{\mu_1}^{\mu_2} \sigma_H^{\mathrm{dc}}(T',\mu)\,\mathrm{d}\mu$。
