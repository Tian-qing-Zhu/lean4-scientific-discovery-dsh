# Quantitative Matrix & Mathematical Invariant Verification Suite (`checks/`)

This directory contains an independent, fully offline, deterministic NumPy verification suite testing four mathematical structure theorems on $64 \times 64$ periodic Brillouin meshes across 2-state (single-particle), 4-state (1-layer grand-Fock), 16-state (2-layer grand-Fock), and 64-state (3-layer grand-Fock) Hilbert spaces.

## Files & Reproducibility

- `structural_checks.py` — Self-contained NumPy verification script executing Tests 1–4 with built-in numerical assertions on every tolerance.
- `structural_results.csv` — 95-row flat quantitative table comparing numerical matrix-trace / PDE-Sylvester / linear-inversion values against exact continuum references.
- `structural_summary.json` — Complete structured JSON artifact containing all parameters, intermediate diagnostics, condition numbers, and verified error bounds.

Run directly with any Python 3 + NumPy environment (~10 seconds on Apple Silicon / modern x86_64):

```bash
python3 examples/categorified_hall_effect/checks/structural_checks.py
```

---

## Model & Second-Quantization Conventions

Model conventions used across all four verification suites:

1. **Qi–Wu–Zhang (QWZ) $C_- = +1$ two-band building block**:
   $$d(k) = (\sin k_x,\, \sin k_y,\, -1 + \cos k_x + \cos k_y), \qquad n(k) = \frac{d(k)}{\|d(k)\|}, \qquad P(k) = \frac{I_2 - n(k)\cdot\sigma}{2},$$
   with flattened Hamiltonian $h_\Delta(k) = \Delta(I_2 - 2P(k)) = \Delta\, n(k)\cdot\sigma$, Berry curvature $\mathcal{F}_-(k) = \frac{1}{2} n \cdot (\partial_{k_x} n \times \partial_{k_y} n)$, and $(2\pi)^{-1}\int_{\mathbb{T}^2} \mathcal{F}_-(k)\,d^2 k = +1$ (discretized on the $64\times 64$ uniform grid $[-\pi, \pi)^2$ to $2.22\times 10^{-16}$).
2. **Smooth quadratic-Dirac $C_- = +2$ two-band building block**:
   $$d^{(2)}(k) = (\sin^2 k_x - \sin^2 k_y,\, 2\sin k_x\sin k_y,\, -1 + \cos k_x + \cos k_y),$$
   which is real-analytic and everywhere gapped ($\min_k \|d^{(2)}(k)\| = \sqrt{3}/2 \approx 0.8660$), integrating on the $64\times 64$ grid to $+2.0000000000000004$ (error $4.44\times 10^{-16}$). Opposite-chirality layers ($C_- = -1$ or $C_- = -2$) are obtained via complex conjugation $h(k) \mapsto h(k)^*$ (reflecting $d_y \mapsto -d_y$).
3. **Grand-canonical Fock spaces**:
   Single-particle operators lift via $d\Gamma(m) = 0 \oplus m \oplus \mathrm{tr}(m)$ on $\mathcal{F}_k = \mathbb{C} \oplus \mathbb{C}^2 \oplus \mathbb{C} \cong \mathbb{C}^4$, with particle-number operator $N_4 = d\Gamma(I_2) = \mathrm{diag}(0, 1, 1, 2)$ and grand Hamiltonian $K_\mu(k) = d\Gamma(h_\Delta(k)) - \mu N_4$. Multi-layer stacks act on $\bigotimes_{j=1}^M \mathbb{C}^4 \cong \mathbb{C}^{4^M}$ ($\dim = 16$ for 2 layers; $\dim = 64$ for 3 layers) and are diagonalized directly via `numpy.linalg.eigh`.

---

## Summary of Quantitative Results

| Test | Verification Target | Required Tolerance | Measured Error / Magnitude | Status |
| :--- | :--- | :---: | :---: | :---: |
| **Test 1(a,c)** | Covariant Ehresmann connection $J'_i = -[\nabla'_{\theta_i}, H']$ invariance | $< 10^{-15}$ | $3.89 \times 10^{-16}$ (rotated $W_0(k)W(\theta)$), $0.00$ ($W(\theta)$) | PASS |
| **Test 1(b)** | Naive ordinary derivative $-\partial_{\theta_i}(W H W^\dagger)$ $O(1)$ breakdown ($\alpha=0.8$) | $O(1)$ error | $|\Delta\sigma_H|/G_0 = 0.3291847$ ($1/3 \to 0.0041486$, $-98.76\%$) | PASS |
| **Test 2(a)** | Grand-Fock $\tanh(\beta\Delta/2)$ & 1-particle $\tanh(\beta\Delta)$ Kubo traces | $< 10^{-15}$ | $\le 2.22 \times 10^{-16}$ | PASS |
| **Test 2(b)** | Uhlmann Sylvester + 2D FFT curvature vs exact formulas & SVD plaquette holonomy | $< 10^{-14}$ (FFT) / plaquette | $\le 3.33 \times 10^{-16}$ (FFT); $\le 8.08 \times 10^{-8}$ (Richardson plaquette) | PASS |
| **Test 3(a)** | $\mu \neq 0$ 4-state Grand-Fock Kubo trace vs $Y(x; q)$ across 8 $(\beta\Delta, \beta\mu)$ pairs | $< 10^{-15}$ | $\le 1.11 \times 10^{-16}$ | PASS |
| **Test 3(b)** | 4-state vs 16-state stack coincidence at $\mu=0$ ($0.6$) & separation at $\beta\mu=1.2$ | $< 10^{-15}$ at $\mu=0$ | $1.11 \times 10^{-16}$ at $\mu=0$; $\Delta\sigma_H/G_0 = 0.0338220$ at $\beta\mu=1.2$ | PASS |
| **Test 3(c)** | Středa–Berry orbital magnetization $\partial m_z / \partial \mu = \sigma_H^{\mathrm{dc}}/G_0$ (8th-order FD) | $< 10^{-12}$ | $\le 9.57 \times 10^{-14}$ (FD8); $\le 2.22 \times 10^{-16}$ (exact derivative) | PASS |
| **Test 4(a)** | $3\times 3$ Cauchy–Stieltjes frequency-regulator inversion of $w_j$ ($C_{\mathrm{tot}}=0$, 64-dim) | $< 10^{-13}$ | $1.24 \times 10^{-14}$ ($\kappa(M) = 194.70$) | PASS |
| **Test 4(b)** | $6\times 6$ Fermi–Dirac $\mu$-scan inversion of band Cherns $(+1,-1,-2,+2,+1,-1)$ (64-dim) | $< 10^{-12}$ | $8.13 \times 10^{-14}$ ($\kappa(F) = 8.20 \times 10^3$) | PASS |

---

## Detailed Findings by Test

### Test 1: Ehresmann Probe Connection 2-Jet Invariance vs Naive Frame-Change Failure

For $H(\theta) = d\Gamma(h_\Delta(k - \theta))$ at $\beta = 1, \Delta = \ln 2, \mu = 0$ under the twist-dependent periodic unitary
$$W(\theta) = \exp\!\left(-i \frac{\alpha}{2} \sin(\theta_x) \Sigma_x\right) \exp\!\left(-i \frac{\alpha}{2} \sin(\theta_y) \Sigma_y\right), \qquad \alpha = 0.8,$$
with $\Sigma_i = d\Gamma(\sigma_i)$ (and also composed with a nontrivial $k$-periodic $SU(2)$ Fock rebase $\widetilde{W}(k,\theta) = W_0(k) W(\theta)$ so $\widetilde{W}(k,0) = W_0(k) \neq I_4$), differentiating $H'(\theta) = W(\theta) H(\theta) W(\theta)^\dagger$ yields:
$$-\partial_{\theta_i} H'(\theta) = W(\theta)(-\partial_{\theta_i} H(\theta))W(\theta)^\dagger - [A_i(\theta), H'(\theta)], \qquad A_i(\theta) = (\partial_{\theta_i} W(\theta)) W(\theta)^\dagger.$$

- **Original frame**: $\sigma_H / G_0 = 0.3333333333333333 = 1/3$ (4-state Fock, error $0.0$) and $0.6000000000000001 = 3/5$ (2-state single-particle, error $1.11\times 10^{-16}$).
- **Naive uncorrected derivative $J^{\mathrm{naive}}_i = -\partial_{\theta_i}(W H W^\dagger)\big|_{\theta=0}$**: Because $\langle a | [A_i, H'] | b \rangle = (E_b - E_a)\langle a | A_i | b \rangle$ does **not** vanish in the Lehmann sum, the anomalous commutator shifts the Hall conductivity by the exact closed-form $O(1)$ bias
  $$\frac{\Delta\sigma_H^{\mathrm{naive}}}{G_0} = \frac{\sigma_H^{\mathrm{true}}}{G_0} \cdot \frac{\alpha^2}{2} \cdot \frac{1}{2\pi} \int_{\mathbb{T}^2} n_z(k)\,d^2 k = \frac{1}{3} \cdot 0.32 \cdot (-3.0861068379110725) = -0.329184729377181,$$
  collapsing the 4-state response from $0.3333333333333333$ to $0.0041486039561523$ (matching our closed-form commutator formula to $8.76\times 10^{-17}$, and collapsing the 2-state response from $0.6000000000000001$ to $0.0074674871210741$).
- **Covariant Ehresmann derivative $J'_i = -[\nabla'_{\theta_i}, H'] = -\partial_{\theta_i} H' + [A_i, H']$** ($\nabla'_{\theta_i} = \partial_{\theta_i} - A_i$): Exactly cancels the anomalous commutator ($3.89\times 10^{-16}$ residual in the $W_0(k)$-rotated frame; $3.00\times 10^{-15}$ when both $\partial_{\theta_i} H'$ and $\partial_{\theta_i} W$ are evaluated purely via black-box 8th-order central finite differences in $\theta$).

### Test 2: Mixed-State Uhlmann Holonomy / Curvature vs Thermal Kubo Hall Response

For the 1-particle Gibbs state $\rho_1(k) = e^{-\beta h_\Delta(k)} / \mathrm{Tr}\,e^{-\beta h_\Delta(k)} = p_- P(k) + p_+ (I_2 - P(k))$, the Uhlmann parallel-transport connection $A^{\mathrm{Uhl}}_i(k)$ satisfies the exact Sylvester equation
$$\rho_1(k) A^{\mathrm{Uhl}}_i(k) + A^{\mathrm{Uhl}}_i(k) \rho_1(k) = [\sqrt{\rho_1(k)}, \partial_{k_i} \sqrt{\rho_1(k)}],$$
whose analytical solution is $A^{\mathrm{Uhl}}_i(k) = \kappa [P(k), \partial_{k_i} P(k)]$ with $\kappa = \frac{(\sqrt{p_-}-\sqrt{p_+})^2}{p_- + p_+} = 1 - \mathrm{sech}(\beta\Delta)$.

Crucially, because $A^{\mathrm{Uhl}}_i(k) \in \mathfrak{su}(2)$ is **non-Abelian**, its full curvature tensor is
$$\mathcal{F}^{\mathrm{Uhl}}_{xy} = \partial_x A^{\mathrm{Uhl}}_y - \partial_y A^{\mathrm{Uhl}}_x + [A^{\mathrm{Uhl}}_x, A^{\mathrm{Uhl}}_y] = (2\kappa - \kappa^2) [\partial_x P, \partial_y P] = \tanh^2(\beta\Delta)\,[\partial_x P, \partial_y P],$$
because $[[P, \partial_x P], [P, \partial_y P]] = -[\partial_x P, \partial_y P]$! (Omitting $[A^{\mathrm{Uhl}}_x, A^{\mathrm{Uhl}}_y]$ would give $2\kappa C \to 2C$ at $T \to 0$ unless artificially halved to $\kappa C = (1 - \mathrm{sech}(\beta\Delta))C$.) Taking the gauge-invariant Uhlmann plaquette holonomy around an elementary loop $\square: k_1 \to k_2 \to k_3 \to k_4 \to k_1$ with SVD polar parallel-transport unitaries $U_{\mathrm{to}\leftarrow\mathrm{from}} = \mathrm{polar}(\sqrt{\rho_{\mathrm{to}}}\sqrt{\rho_{\mathrm{from}}})$ yields the mixed-state Uhlmann mean curvature:
$$\lim_{\square \to k} \frac{\arg\mathrm{Tr}\big(\rho_1(k_1) U_{1\leftarrow 4} U_{4\leftarrow 3} U_{3\leftarrow 2} U_{2\leftarrow 1}\big)}{\mathrm{Area}(\square)} = i\,\mathrm{Tr}\big(\rho_1(k)\mathcal{F}^{\mathrm{Uhl}}_{xy}(k)\big) = (p_- - p_+)\tanh^2(\beta\Delta)\,\mathcal{F}_-(k) = \tanh^3(\beta\Delta)\,\mathcal{F}_-(k).$$

Both the blind numerical Sylvester + 2D FFT curvature solver (error $\le 3.33\times 10^{-16}$) and the discrete gauge-invariant SVD polar-transport plaquette holonomy (Richardson-extrapolated error $\le 8.08\times 10^{-8}$) confirm all three Uhlmann invariants and their quantitative divergence from thermal Kubo Hall conductivity:

| $\beta\Delta$ | Grand-Fock Kubo $\tanh(\beta\Delta/2)$ | 1-Particle Kubo $\tanh(\beta\Delta)$ | Uhlmann Conn. Factor $1-\mathrm{sech}(\beta\Delta)$ | Uhlmann Band Curv. $\tanh^2(\beta\Delta)$ | Uhlmann Mean Holonomy $\tanh^3(\beta\Delta)$ | Plaquette Holonomy ($64^2$ / Rich.) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0.10` | `0.0499583750` | `0.0996679946` | `0.0049792510` | `0.0099337092` | `0.0009900729` | `0.00098591` / `0.00099007` |
| `0.25` | `0.1243530018` | `0.2449186624` | `0.0304563709` | `0.0599851512` | `0.0146914830` | `0.01463283` / `0.01469146` |
| `ln 2` | `0.3333333333` | `0.6000000000` | `0.2000000000` | `0.3600000000` | `0.2160000000` | `0.21541234` / `0.21599992` |
| `ln 3` | `0.5000000000` | `0.8000000000` | `0.4000000000` | `0.6400000000` | `0.5120000000` | `0.51121590` / `0.51199996` |
| `ln 4` | `0.6000000000` | `0.8823529412` | `0.5294117647` | `0.7785467128` | `0.6869529819` | `0.68630565` / `0.68695299` |
| `3.00` | `0.9051482536` | `0.9950547537` | `0.9006720726` | `0.9901339628` | `0.9852375065` | `0.98519613` / `0.98523751` |

High-temperature ($\beta\Delta \in [0.10, 0.25]$) log-slopes confirm $O(\beta\Delta)$ scaling for Kubo (`0.995`) vs $O((\beta\Delta)^2)$ for Uhlmann connection/band curvature (`1.976` / `1.962`) and $O((\beta\Delta)^3)$ for mixed-state Uhlmann plaquette holonomy (`2.944`).

### Test 3: Chemical-Potential Detuning $\mu \neq 0$, Stack Separation & Středa–Berry Magnetization

- **3(a) Grand-Fock $\mu \neq 0$ rational law**: Across all 8 combinations $\beta\Delta \in \{\ln 2, \ln 4\} \times \beta\mu \in \{0, 0.7, 1.5, 2.5\}$, the 4-state matrix Kubo Lehmann trace agrees with
  $$Y(x; q) = \frac{x(2+x)}{(2+x)^2 + 2q(1+x)} = \frac{\sinh(\beta\Delta)}{\cosh(\beta\Delta) + \cosh(\beta\mu)}, \qquad x = e^{\beta\Delta}-1,\quad q = \cosh(\beta\mu)-1,$$
  to $\le 1.11 \times 10^{-16}$ integrated over the BZ (and $\le 5.00 \times 10^{-16}$ pointwise across all 4096 $k$-points).
- **3(b) Isoconducting $\mu = 0$ coincidence vs $\mu \neq 0$ stack separation**:
  - **System A (4-state Fock)**: Single QWZ layer $C_A = +1, \Delta_A = \ln 4 \implies \sigma_H^{(A)}(1, 0)/G_0 = 3/5 = 0.6$.
  - **System B (16-state Fock)**: 2-layer opposite-chirality tensor stack $(C_1 = +2, \Delta_1 = \ln 2) \otimes (C_2 = -1, \Delta_2 = \ln(8/7)) \implies \sigma_H^{(B)}(1, 0)/G_0 = 2(1/3) - 1/15 = 3/5 = 0.6000000000000001$.
  - At $\beta\mu = 0$, $|\sigma_H^{(A)} - \sigma_H^{(B)}|/G_0 = 1.11\times 10^{-16}$. Detuning to $\beta\mu = 1.2$ breaks the degeneracy by **$0.0338219648$** ($\sigma_H^{(A)}/G_0 = 0.4764136414$ vs $\sigma_H^{(B)}/G_0 = 0.4425916766$, $> 3\times 10^{14}$ times larger than their $\mu=0$ residual).
- **3(c) Středa–Berry grand-potential orbital magnetization derivative**:
  Evaluating $m_z(\beta,\mu) = \frac{1}{2\pi\beta}\sum_b \int_{\mathbb{T}^2} \ln(1 + e^{-\beta(\epsilon_b(k)-\mu)})\mathcal{F}_b(k)\,d^2 k$ and differentiating via 8th-order central finite differences ($h_\mu = 10^{-2}$) matches the full matrix Kubo trace $\sigma_H^{\mathrm{dc}}(\beta,\mu)/G_0$ to $\le 9.57\times 10^{-14}$ across all single-layer points, $\le 8.37\times 10^{-14}$ on the 16-state 2-layer stack, and $2.20\times 10^{-14}$ even on the **unflattened dispersive** QWZ model $\epsilon_\pm(k) = \pm\|d(k)\|$ at $(\beta=1, \mu=0.7)$.

### Test 4: Stieltjes Frequency-Regulator & Fermi Measure Reconstruction ($C_{\mathrm{tot}} = 0$, 64-State Fock Space)

On the full 64-dimensional ($4\otimes 4\otimes 4$) 3-layer grand-Fock space with total lower-band Chern number $C_{\mathrm{tot}} = (+1) + (-2) + (+1) = 0$ and distinct half-gaps $(\Delta_1, \Delta_2, \Delta_3) = (0.5, 1.0, 1.8)$ at $\beta = 1$:

- **4(a) Cauchy–Stieltjes regulator inversion ($\mu = 0.3$)**: From the 3 regulated 64-state Kubo Lehmann traces $\mathcal{K}_{\beta,\mu,\eta_m}$ at $\hbar\eta_m \in \{0.4, 1.0, 2.0\}$ (`0.03344844742918051`, `0.051194937528621864`, `0.13532280891918472`), inverting $M_{mj} = [(2\Delta_j)^2 + (\hbar\eta_m)^2]^{-1}$ ($\mathrm{cond}(M) = 194.70$) reconstructs the signed transition-gap spectral measure weights $w_j = (2\Delta_j)^2 C_j \frac{\sinh(\beta\Delta_j)}{\cosh(\beta\Delta_j)+\cosh(\beta\mu)}$:
  - $w_1 = +0.2398084784400893$ (err $1.08\times 10^{-15}$) $\implies C_1^{\mathrm{rec}} = +0.9999999999999954$,
  - $w_2 = -3.6321820416857906$ (err $7.11\times 10^{-15}$) $\implies C_2^{\mathrm{rec}} = -1.9999999999999960$,
  - $w_3 = +9.1818704087744667$ (err $1.24\times 10^{-14}$) $\implies C_3^{\mathrm{rec}} = +0.9999999999999987$.
- **4(b) Fermi–Dirac chemical-potential kernel inversion**: From 6 dc 64-state Kubo Lehmann traces $\sigma_H^{\mathrm{dc}}(\beta=1, \mu_m)/G_0$ at $\mu_m \in \{-2.5, -1.5, -0.5, +0.5, +1.5, +2.5\}$, inverting $F_{ma} = (1 + e^{\beta(E_a - \mu_m)})^{-1}$ ($\mathrm{cond}(F) = 8.20\times 10^3$) across $(E_1,\dots,E_6) = (-0.5, +0.5, -1.0, +1.0, -1.8, +1.8)$ reconstructs the exact signed band Chern numbers $(+1, -1, -2, +2, +1, -1)$ with maximum error **$8.13 \times 10^{-14} < 10^{-12}$**.
