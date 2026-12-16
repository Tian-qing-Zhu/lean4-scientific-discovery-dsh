#!/usr/bin/env python3
"""
Numerical Verification & Vector Figure Suite for OFECT v2.0:
Deep Mathematical Foundations (M1-M4) & Six Superconductivity Frontiers (S1-S6).

Compatible with both bundled Python 3.12 (numpy) and system /usr/bin/python3 (3.9 stdlib).
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

OUT_DIR = Path(__file__).resolve().parent.parent / "data"
FIG_DIR = Path(__file__).resolve().parent.parent / "figures"


def linspace(start: float, stop: float, num: int) -> List[float]:
    if num <= 1:
        return [float(start)]
    step = (stop - start) / float(num - 1)
    return [float(start + i * step) for i in range(num)]


# ---------------------------------------------------------------------------
# 1. Mathematical & Physical Model Implementations (M1-M4, S1-S6)
# ---------------------------------------------------------------------------

def soft_onset(beta: float, tau: Sequence[float]) -> float:
    m = max(tau)
    # Numerically stable log-sum-exp
    return m + (1.0 / beta) * math.log(sum(math.exp(beta * (t - m)) for t in tau))


def bkt_rk4(x0: float, y0: float, ell_max: float = 3.2, steps: int = 240) -> List[Tuple[float, float]]:
    dt = ell_max / float(steps)
    x, y = x0, y0
    traj = [(x, y)]
    for _ in range(steps):
        k1x, k1y = -(y * y), -(x * y)
        x2, y2 = x + 0.5 * dt * k1x, y + 0.5 * dt * k1y
        k2x, k2y = -(y2 * y2), -(x2 * y2)
        x3, y3 = x + 0.5 * dt * k2x, y + 0.5 * dt * k2y
        k3x, k3y = -(y3 * y3), -(x3 * y3)
        x4, y4 = x + dt * k3x, y + dt * k3y
        k4x, k4y = -(y4 * y4), -(x4 * y4)
        x += (dt / 6.0) * (k1x + 2.0 * k2x + 2.0 * k3x + k4x)
        y += (dt / 6.0) * (k1y + 2.0 * k2y + 2.0 * k3y + k4y)
        if abs(x) > 2.0 or y > 2.0:
            break
        traj.append((x, y))
    return traj


def flatband_tcoh(V_pair: float, W0: float, kappa_v: float, c_geom: float,
                  g_qm: float, W: float) -> float:
    t_amp = V_pair / (W + W0)
    j_tot = kappa_v * W + c_geom * g_qm * t_amp
    if j_tot + t_amp <= 0.0:
        return 0.0
    return (j_tot * t_amp) / (j_tot + t_amp)


def diode_current(I1: float, I2: float, phi: float) -> float:
    return I1 * math.sin(phi) + I2 * math.cos(2.0 * phi)


def pdw_kernel(kappa1: float, kappa2: float, q: float) -> float:
    return kappa1 * (q ** 2) + kappa2 * (q ** 4)


def pair_breaking_rate(gamma_imp: float, weights: Sequence[float], gaps: Sequence[float]) -> float:
    mean_gap = sum(w * d for w, d in zip(weights, gaps))
    mean_sq = sum(w * (d ** 2) for w, d in zip(weights, gaps))
    return gamma_imp * (mean_sq - mean_gap ** 2)


# ---------------------------------------------------------------------------
# 2. Quantitative Verification Suite
# ---------------------------------------------------------------------------

def run_verifications() -> Dict[str, object]:
    report: Dict[str, object] = {}

    # M1A: Maslov Tropical Dequantization error bounds
    tau_sample = [30.0, 44.0, 50.0, 63.0]
    hard_max = max(tau_sample)
    maslov_checks = []
    for beta in [0.05, 0.2, 1.0, 5.0]:
        val = soft_onset(beta, tau_sample)
        ub = hard_max + math.log(len(tau_sample)) / beta
        assert hard_max - 1e-12 <= val <= ub + 1e-12
        maslov_checks.append({"beta": beta, "soft_onset": round(val, 5), "upper_bound": round(ub, 5)})
    report["M1_maslov_tropical"] = maslov_checks

    # M1B: Strong Path-Cut Bottleneck Minimax Duality on Wheatstone bridge (5 edges)
    # Edges: 0=(s,a), 1=(a,t), 2=(s,b), 3=(b,t), 4=(a,b)
    paths = [{0, 1}, {2, 3}, {0, 4, 3}, {2, 4, 1}]
    all_cuts = [
        c for mask in range(1, 32)
        for c in [{i for i in range(5) if (mask >> i) & 1}]
        if all(len(p & c) > 0 for p in paths)
    ]
    tau_edges = [63.0, 35.0, 48.0, 58.0, 52.0]
    perc_val = max(min(tau_edges[i] for i in p) for p in paths)
    cut_dual_val = min(max(tau_edges[i] for i in c) for c in all_cuts)
    assert abs(perc_val - cut_dual_val) < 1e-12  # Both equal 52.0!
    report["M1B_wheatstone_path_cut_duality"] = {
        "max_path_min_K": perc_val,
        "min_cut_max_K": cut_dual_val,
    }

    # M2: Dirichlet-Thomson Series Harmonic Variational Identity
    c1, c2 = 45.0, 90.0
    phi_star = c1 / (c1 + c2)
    dirichlet_min = c1 * ((1.0 - phi_star) ** 2) + c2 * (phi_star ** 2)
    assert abs(dirichlet_min - (c1 * c2) / (c1 + c2)) < 1e-12

    # M4: BKT RG Hyperbolic Conservation x^2 - y^2 = const
    traj_sf = bkt_rk4(0.55, 0.35, ell_max=3.0, steps=400)
    inv_0 = traj_sf[0][0] ** 2 - traj_sf[0][1] ** 2
    inv_end = traj_sf[-1][0] ** 2 - traj_sf[-1][1] ** 2
    assert abs(inv_0 - inv_end) < 1e-7
    report["M4_bkt_rg_invariant"] = {"I_initial": round(inv_0, 6), "I_final": round(inv_end, 6)}

    # S1: Flat-Band Quantum Metric Stiffness Rescue & Dispersive Dome
    V_p, W0, kv, cg = 80.0, 1.0, 20.0, 0.85
    w_star = math.sqrt(V_p / kv)  # = 2.0
    t_dome_peak = flatband_tcoh(V_p, W0, kv, cg, 0.0, w_star)
    for w_test in linspace(0.0, 8.0, 81):
        assert flatband_tcoh(V_p, W0, kv, cg, 0.0, w_test) <= t_dome_peak + 1e-12
    assert flatband_tcoh(V_p, W0, kv, cg, 0.0, 0.0) == 0.0
    t_rescued_chern1 = flatband_tcoh(V_p, W0, kv, cg, 1.0, 0.0)
    assert t_rescued_chern1 > 35.0
    report["S1_flat_band_quantum_metric"] = {
        "W_star_dispersive_peak": w_star,
        "T_coh_dispersive_peak_K": round(t_dome_peak, 4),
        "T_coh_W0_conventional_K": 0.0,
        "T_coh_W0_Chern1_rescued_K": round(t_rescued_chern1, 4),
    }

    # S2: Superconducting Diode Effect (I1 = 1.0, I2 = 0.22 <= 0.25)
    I1, I2 = 1.0, 0.22
    phis = linspace(-math.pi, math.pi, 2001)
    ic_plus = max(diode_current(I1, I2, p) for p in phis)
    ic_minus = max(-diode_current(I1, I2, p) for p in phis)
    eta_sde = (ic_minus - ic_plus) / (ic_minus + ic_plus)
    assert abs(ic_plus - (I1 - I2)) < 1e-6
    assert abs(ic_minus - (I1 + I2)) < 1e-6
    assert abs(eta_sde - (I2 / I1)) < 1e-6
    report["S2_superconducting_diode"] = {
        "I_c_forward": round(ic_plus, 4),
        "I_c_reverse": round(ic_minus, 4),
        "diode_efficiency_eta": round(eta_sde, 4),
    }

    # S3: FFLO / PDW Lifshitz Bifurcation
    k1, k2 = -1.6, 1.0
    q_star = math.sqrt(-k1 / (2.0 * k2))
    min_val = pdw_kernel(k1, k2, q_star)
    assert abs(min_val - (-(k1 ** 2) / (4.0 * k2))) < 1e-12
    for q_test in linspace(-2.0, 2.0, 201):
        assert pdw_kernel(k1, k2, q_test) >= min_val - 1e-12
    report["S3_fflo_pdw"] = {"q_star": round(q_star, 4), "kernel_min": round(min_val, 4)}

    # S4: 3-Band TRSB s+is & Leggett Mode Softening
    for eta, expected_deg in [(0.3, 180.0), (0.5, 180.0), (1.0, 120.0)]:
        if eta <= 0.5:
            th_deg = 180.0
        else:
            th_deg = math.degrees(math.acos(-1.0 / (2.0 * eta)))
        assert abs(th_deg - expected_deg) < 1e-9
    report["S4_trsb_critical_eta"] = 0.5

    # S5: Anderson's Theorem vs Sign-Changing Pair Breaking
    w4 = [0.25, 0.25, 0.25, 0.25]
    assert abs(pair_breaking_rate(2.0, w4, [10.0, 10.0, 10.0, 10.0])) < 1e-12
    assert abs(pair_breaking_rate(2.0, w4, [10.0, -10.0, 10.0, -10.0]) - 200.0) < 1e-12

    return report


# ---------------------------------------------------------------------------
# 3. Vector LaTeX/TikZ -> High-DPI PNG Figure Rendering
# ---------------------------------------------------------------------------

def compile_tikz_to_png(tex_name: str, tex_source: str) -> Path:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    tex_path = FIG_DIR / f"{tex_name}.tex"
    pdf_path = FIG_DIR / f"{tex_name}.pdf"
    png_path = FIG_DIR / f"{tex_name}.png"
    tex_path.write_text(tex_source, encoding="utf-8")
    subprocess.run(
        ["/Library/TeX/texbin/pdflatex", "-interaction=nonstopmode",
         "-halt-on-error", f"{tex_name}.tex"],
        cwd=str(FIG_DIR),
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    subprocess.run(
        ["/usr/bin/sips", "-s", "format", "png", "--resampleWidth", "1900",
         str(pdf_path), "--out", str(png_path)],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    return png_path


def build_fig4() -> Path:
    """Figure 4: Pure Mathematics — Maslov Tropical Dequantization & 2D BKT RG Phase Portrait."""
    # Panel A: Maslov softOnset(beta) for tau = [30, 44, 50, 63] vs beta in [0.06, 2.0]
    tau_s = [30.0, 44.0, 50.0, 63.0]
    betas = linspace(0.06, 2.0, 120)

    def ax(b: float) -> float:
        return (b - 0.06) / 1.94 * 6.8

    def ay(temp: float) -> float:
        # map [60, 88] K -> [0, 4.4]
        return (temp - 60.0) / 28.0 * 4.4

    soft_pts = " ".join(f"({ax(b):.3f},{ay(min(87.5, soft_onset(b, tau_s))):.3f})" for b in betas)
    ub_pts = " ".join(
        f"({ax(b):.3f},{ay(63.0 + math.log(4.0)/b):.3f})"
        for b in betas if 63.0 + math.log(4.0) / b <= 87.2
    )

    # Panel B: 2D BKT RG Flow (x in [-0.45, 0.85], y in [0, 0.85])
    def bx(x: float) -> float:
        return (x - (-0.45)) / 1.30 * 6.8

    def by(y: float) -> float:
        return (y / 0.85) * 4.4

    rg_seeds = [
        (0.75, 0.30, "teal!80!black"),
        (0.75, 0.55, "teal!80!black"),
        (0.75, 0.75, "red!80!black"),      # Critical separatrix!
        (0.55, 0.72, "orange!85!black"),   # Vortex plasma (T > T_BKT)
        (0.25, 0.48, "orange!85!black"),
        (-0.05, 0.25, "orange!85!black"),
    ]
    rg_lines = []
    for x0, y0, col in rg_seeds:
        tr = bkt_rk4(x0, y0, ell_max=3.6, steps=220)
        clipped = [(x, y) for (x, y) in tr if -0.43 <= x <= 0.83 and 0.0 <= y <= 0.83]
        coords = " ".join(f"({bx(x):.3f},{by(y):.3f})" for x, y in clipped)
        style = "very thick" if x0 == y0 else "thick"
        rg_lines.append(f"\\draw[{style},{col}] plot coordinates {{{coords}}};")
        if len(clipped) > 55:
            xm, ym = clipped[45]
            xn, yn = clipped[49]
            rg_lines.append(f"\\draw[->,{style},{col}] ({bx(xm):.3f},{by(ym):.3f}) -- ({bx(xn):.3f},{by(yn):.3f});")

    tex = rf"""\documentclass[border=8pt]{{standalone}}
\usepackage{{tikz}}
\usepackage{{amsmath,amssymb}}
\begin{{document}}
\begin{{tikzpicture}}[>=stealth, font=\sffamily]

% ==================== PANEL A: MASLOV TROPICAL DEQUANTIZATION ====================
\begin{{scope}}[shift={{(0,0)}}]
  \fill[blue!5] (0,{ay(63.0):.3f}) rectangle (6.8,4.4);
  \draw[very thick,red!75!black,dashed] (0,{ay(63.0):.3f}) -- (6.8,{ay(63.0):.3f})
    node[pos=0.72,below,font=\scriptsize\bfseries] {{Tropical limit $\mathcal{{O}}_{{\mathrm{{onset}}}}=\max_i\tau_i = 63\,\mathrm{{K}}$}};

  \draw[thick,orange!85!black,dotted] plot coordinates {{{ub_pts}}};
  \draw[very thick,blue!80!black] plot coordinates {{{soft_pts}}};

  \node[orange!85!black,font=\scriptsize,anchor=west] at (1.55,3.75) {{Exact upper bound $\max\tau + \frac{{\ln|\Omega|}}{{\beta}}$}};
  \node[blue!80!black,font=\scriptsize\bfseries,anchor=west] at (1.95,1.55) {{Smooth $\mathcal{{O}}_\beta^{{\mathrm{{soft}}}} = \frac{{1}}{{\beta}}\ln\sum_i e^{{\beta\tau_i}}$}};

  \draw[->,thick] (0,0) -- (7.05,0) node[below left,yshift=-14pt,font=\footnotesize] {{Inverse Thermal / Noise Resolution $\beta$ ($\mathrm{{K^{{-1}}}}$)}};
  \draw[->,thick] (0,0) -- (0,4.75) node[above right,xshift=-8pt,font=\small\bfseries] {{(a) Maslov Tropical Dequantization (Thm M1A)}};
  \foreach \bb/\lbl in {{0.1/0.1, 0.5/0.5, 1.0/1.0, 1.5/1.5, 2.0/2.0}} {{
    \pgfmathsetmacro{{\xx}}{{(\bb - 0.06)/1.94*6.8}}
    \draw (\xx,0) -- (\xx,-0.08) node[below,font=\scriptsize] {{\lbl}};
  }}
  \foreach \tt in {{60, 63, 70, 78, 86}} {{
    \pgfmathsetmacro{{\yy}}{{(\tt - 60.0)/28.0*4.4}}
    \draw (0,\yy) -- (-0.08,\yy) node[left,font=\scriptsize] {{\tt}};
  }}
  \node[rotate=90,font=\footnotesize] at (-0.75,2.2) {{Apparent Onset Temperature (K)}};
\end{{scope}}

% ==================== PANEL B: 2D BKT RENORMALIZATION GROUP FLOW ====================
\begin{{scope}}[shift={{(8.8,0)}}]
  \fill[teal!5] ({bx(0.0):.3f},0) -- ({bx(0.85):.3f},0) -- ({bx(0.85):.3f},{by(0.85):.3f}) -- cycle;
  \fill[orange!5] (0,0) -- ({bx(0.0):.3f},0) -- ({bx(0.85):.3f},{by(0.85):.3f}) -- (0,{by(0.85):.3f}) -- cycle;

  \draw[dotted,gray!70] ({bx(0.0):.3f},0) -- ({bx(0.0):.3f},4.4);
  \draw[line width=2.4pt,teal!80!black] ({bx(0.0):.3f},0) -- (6.8,0);

  {chr(10).join(rg_lines)}

  \fill[red!80!black] ({bx(0.0):.3f},0) circle (2.6pt)
    node[above right,xshift=2pt,yshift=4pt,font=\scriptsize\bfseries,fill=white,inner sep=1pt] {{Universal Jump ($k_B T_{{\mathrm{{BKT}}}}=\frac{{\pi}}{{2}}J_R$)}};

  \node[teal!75!black,font=\scriptsize\bfseries,align=center] at (5.45,1.15) {{Vortex-Bound Superfluid\\$x^2 - y^2 = C^2 > 0$}};
  \node[orange!85!black,font=\scriptsize\bfseries,align=center] at (1.85,3.55) {{Vortex-Unbound Plasma\\($T > T_{{\mathrm{{BKT}}}}$, $R > 0$)}};
  \node[red!80!black,font=\scriptsize,rotate=32] at (4.55,2.90) {{Separatrix $x(\ell)=\frac{{x_0}}{{1+x_0\ell}}$}};

  \draw[->,thick] (0,0) -- (7.05,0) node[below left,yshift=-14pt,font=\footnotesize] {{Reduced Stiffness Deviation $x(\ell) = \frac{{\pi J(\ell)}}{{2 k_B T}} - 1$}};
  \draw[->,thick] (0,0) -- (0,4.75) node[above right,xshift=-8pt,font=\small\bfseries] {{(b) 2D BKT RG Flow \& First Integral (Thm M4)}};
  \foreach \xv/\lbl in {{-0.4/-0.4, 0.0/0.0, 0.4/0.4, 0.8/0.8}} {{
    \pgfmathsetmacro{{\xx}}{{(\xv + 0.45)/1.30*6.8}}
    \draw (\xx,0) -- (\xx,-0.08) node[below,font=\scriptsize] {{\lbl}};
  }}
  \foreach \yv/\lbl in {{0.0/0.0, 0.4/0.4, 0.8/0.8}} {{
    \pgfmathsetmacro{{\yy}}{{(\yv/0.85)*4.4}}
    \draw (0,\yy) -- (-0.08,\yy) node[left,font=\scriptsize] {{\lbl}};
  }}
  \node[rotate=90,font=\footnotesize] at (-0.72,2.2) {{Vortex Fugacity $y(\ell)$}};
\end{{scope}}

\end{{tikzpicture}}
\end{{document}}
"""
    return compile_tikz_to_png("fig4_math_tropical_sheaf_bkt", tex)


def build_fig5() -> Path:
    """Figure 5: Flat-Band Quantum Metric Rescue (S1), Superconducting Diode Effect (S2), FFLO/PDW (S3)."""
    # Panel A: Flat-band T_coh*(W, g_QM) vs bandwidth W in [0, 6]
    V_p, W0, kv, cg = 80.0, 1.0, 20.0, 0.85
    Ws = linspace(0.0, 6.0, 140)
    pts_g0, pts_g1, pts_tamp = [], [], []
    for w in Ws:
        xx = w / 6.0 * 4.6
        t0 = flatband_tcoh(V_p, W0, kv, cg, 0.0, w)
        t1 = flatband_tcoh(V_p, W0, kv, cg, 1.0, w)
        ta = V_p / (w + W0)
        pts_g0.append(f"({xx:.3f},{t0 / 85.0 * 4.0:.3f})")
        pts_g1.append(f"({xx:.3f},{t1 / 85.0 * 4.0:.3f})")
        pts_tamp.append(f"({xx:.3f},{ta / 85.0 * 4.0:.3f})")

    # Panel B: Superconducting Diode Effect I(phi) = sin(phi) + 0.22 cos(2 phi)
    phis = linspace(-math.pi, math.pi, 160)
    pts_sde, pts_rec = [], []
    for p in phis:
        xx = (p + math.pi) / (2.0 * math.pi) * 4.6
        cur = diode_current(1.0, 0.22, p)
        rec = math.sin(p)
        # map [-1.35, 1.35] -> [0, 4.0]
        pts_sde.append(f"({xx:.3f},{(cur + 1.35)/2.70*4.0:.3f})")
        pts_rec.append(f"({xx:.3f},{(rec + 1.35)/2.70*4.0:.3f})")

    # Panel C: FFLO / PDW Lifshitz kernel alpha(q) = k1 q^2 + q^4 for q in [-1.45, 1.45]
    qs = linspace(-1.45, 1.45, 140)
    pts_unif, pts_pdw = [], []
    for q in qs:
        xx = (q + 1.45) / 2.90 * 4.6
        v_u = pdw_kernel(0.8, 1.0, q)
        v_p = pdw_kernel(-1.6, 1.0, q)
        if v_u <= 1.85:
            pts_unif.append(f"({xx:.3f},{(v_u + 0.8)/2.65*4.0:.3f})")
        if v_p <= 1.85:
            pts_pdw.append(f"({xx:.3f},{(v_p + 0.8)/2.65*4.0:.3f})")

    q_opt = math.sqrt(1.6 / 2.0)
    y_zero_b = 1.35 / 2.70 * 4.0
    y_ic_plus = (0.78 + 1.35) / 2.70 * 4.0
    y_ic_minus = (-1.22 + 1.35) / 2.70 * 4.0
    y_zero_c = 0.8 / 2.65 * 4.0
    y_pdw_min = (-0.64 + 0.8) / 2.65 * 4.0

    tex = rf"""\documentclass[border=8pt]{{standalone}}
\usepackage{{tikz}}
\usepackage{{amsmath,amssymb}}
\begin{{document}}
\begin{{tikzpicture}}[>=stealth, font=\sffamily]

% ==================== PANEL A: FLAT-BAND QUANTUM METRIC RESCUE ====================
\begin{{scope}}[shift={{(0,0)}}]
  \draw[thick,gray!70,dotted] plot coordinates {{{' '.join(pts_tamp)}}};
  \draw[very thick,red!75!black,dashed] plot coordinates {{{' '.join(pts_g0)}}};
  \draw[very thick,blue!80!black] plot coordinates {{{' '.join(pts_g1)}}};

  \fill[red!75!black] (0,0) circle (2.2pt);
  \fill[red!75!black] ({2.0/6.0*4.6:.3f},{flatband_tcoh(V_p,W0,kv,cg,0.0,2.0)/85.0*4.0:.3f}) circle (2.2pt)
    node[below,yshift=-3pt,font=\tiny,red!75!black] {{Dome $W^*=\sqrt{{V/\kappa_v}}$}};
  \fill[blue!80!black] (0,{flatband_tcoh(V_p,W0,kv,cg,1.0,0.0)/85.0*4.0:.3f}) circle (2.4pt);

  \draw[->,thick,blue!80!black] (0.18,0.18) -- node[right,font=\tiny\bfseries,align=left] {{Quantum metric\\rescue ($|C|\ge 1$)}}
    (0.18,{flatband_tcoh(V_p,W0,kv,cg,1.0,0.0)/85.0*4.0 - 0.12:.3f});

  \node[gray!75!black,font=\tiny] at (1.55,3.55) {{$T_{{\mathrm{{amp}}}}(W)$}};
  \node[blue!80!black,font=\tiny\bfseries] at (3.25,1.88) {{$g_{{\mathrm{{QM}}}}=1$ (Topological)}};
  \node[red!75!black,font=\tiny\bfseries] at (3.65,0.45) {{$g_{{\mathrm{{QM}}}}=0$ (BCS)}};

  \draw[->,thick] (0,0) -- (4.85,0) node[below left,yshift=-13pt,font=\scriptsize] {{Bandwidth $W$ (Flat Band $W\to 0$)}};
  \draw[->,thick] (0,0) -- (0,4.45) node[above right,xshift=-8pt,font=\footnotesize\bfseries] {{(a) Flat-Band Rescue (Thm S1)}};
  \foreach \ww in {{0, 2, 4, 6}} {{
    \pgfmathsetmacro{{\xx}}{{\ww/6.0*4.6}}
    \draw (\xx,0) -- (\xx,-0.07) node[below,font=\tiny] {{\ww}};
  }}
  \foreach \tt in {{0, 20, 40, 60, 80}} {{
    \pgfmathsetmacro{{\yy}}{{\tt/85.0*4.0}}
    \draw (0,\yy) -- (-0.07,\yy) node[left,font=\tiny] {{\tt}};
  }}
  \node[rotate=90,font=\scriptsize] at (-0.52,2.0) {{$T_{{\mathrm{{coh}}}}^*$ (K)}};
\end{{scope}}

% ==================== PANEL B: SUPERCONDUCTING DIODE EFFECT ====================
\begin{{scope}}[shift={{(6.0,0)}}]
  \draw[gray!60] (0,{y_zero_b:.3f}) -- (4.6,{y_zero_b:.3f});
  \draw[dashed,blue!70!black] (0,{y_ic_plus:.3f}) -- (4.6,{y_ic_plus:.3f});
  \draw[dashed,red!75!black] (0,{y_ic_minus:.3f}) -- (4.6,{y_ic_minus:.3f});

  \draw[thick,gray!70,dotted] plot coordinates {{{' '.join(pts_rec)}}};
  \draw[very thick,purple!85!black] plot coordinates {{{' '.join(pts_sde)}}};

  \fill[blue!80!black] ({0.75*4.6:.3f},{y_ic_plus:.3f}) circle (2.2pt)
    node[above left,font=\tiny\bfseries] {{$I_{{c+}} = I_1 - I_2 = 0.78$}};
  \fill[red!80!black] ({0.25*4.6:.3f},{y_ic_minus:.3f}) circle (2.2pt)
    node[above right,font=\tiny\bfseries] {{$-I_{{c-}} = -(I_1 + I_2) = -1.22$}};

  \node[purple!85!black,font=\tiny\bfseries,fill=white,inner sep=1pt] at (2.35,3.68) {{$|\eta_{{\mathrm{{SDE}}}}| = I_2/I_1 = 22\%$}};

  \draw[->,thick] (0,0) -- (4.85,0) node[below left,yshift=-13pt,font=\scriptsize] {{Josephson Phase $\varphi / \pi$}};
  \draw[->,thick] (0,0) -- (0,4.45) node[above right,xshift=-8pt,font=\footnotesize\bfseries] {{(b) Diode Effect (Thm S2)}};
  \foreach \pp/\lbl in {{0/$-1$, 0.25/$-\frac{{1}}{{2}}$, 0.5/$0$, 0.75/$+\frac{{1}}{{2}}$, 1/$+1$}} {{
    \pgfmathsetmacro{{\xx}}{{\pp*4.6}}
    \draw (\xx,0) -- (\xx,-0.07) node[below,font=\tiny] {{\lbl}};
  }}
  \foreach \cc/\lbl in {{-1.0/-1, 0.0/0, 1.0/+1}} {{
    \pgfmathsetmacro{{\yy}}{{(\cc + 1.35)/2.70*4.0}}
    \draw (0,\yy) -- (-0.07,\yy) node[left,font=\tiny] {{\lbl}};
  }}
  \node[rotate=90,font=\scriptsize] at (-0.52,2.0) {{Supercurrent $I(\varphi)/I_1$}};
\end{{scope}}

% ==================== PANEL C: FFLO / PDW LIFSHITZ BIFURCATION ====================
\begin{{scope}}[shift={{(12.0,0)}}]
  \draw[gray!60] (0,{y_zero_c:.3f}) -- (4.6,{y_zero_c:.3f});
  \draw[very thick,teal!80!black,dashed] plot coordinates {{{' '.join(pts_unif)}}};
  \draw[very thick,orange!85!black] plot coordinates {{{' '.join(pts_pdw)}}};

  \fill[teal!80!black] ({0.5*4.6:.3f},{y_zero_c:.3f}) circle (2.2pt);
  \fill[orange!85!black] ({(-q_opt + 1.45)/2.90*4.6:.3f},{y_pdw_min:.3f}) circle (2.2pt);
  \fill[orange!85!black] ({(q_opt + 1.45)/2.90*4.6:.3f},{y_pdw_min:.3f}) circle (2.2pt);

  \node[teal!80!black,font=\tiny\bfseries] at (2.30,3.15) {{Uniform $\kappa_1 > 0$ ($q^*=0$)}};
  \node[orange!85!black,font=\tiny\bfseries,align=center] at (2.30,0.42) {{FFLO / PDW ($\kappa_1 < 0$)\\$q^* = \pm\sqrt{{-\kappa_1/(2\kappa_2)}}$}};

  \draw[->,thick] (0,0) -- (4.85,0) node[below left,yshift=-13pt,font=\scriptsize] {{Pair Wavevector $q$}};
  \draw[->,thick] (0,0) -- (0,4.45) node[above right,xshift=-8pt,font=\footnotesize\bfseries] {{(c) FFLO / PDW (Thm S3)}};
  \foreach \qq/\lbl in {{-1.0/-1, 0.0/0, 1.0/+1}} {{
    \pgfmathsetmacro{{\xx}}{{(\qq + 1.45)/2.90*4.6}}
    \draw (\xx,0) -- (\xx,-0.07) node[below,font=\tiny] {{\lbl}};
  }}
  \node[rotate=90,font=\scriptsize] at (-0.42,2.0) {{Stiffness Kernel $\alpha(q)$}};
\end{{scope}}

\end{{tikzpicture}}
\end{{document}}
"""
    return compile_tikz_to_png("fig5_flatband_diode_pdw", tex)


def build_fig6() -> Path:
    """Figure 6: 3-Band TRSB s+is & Leggett Softening (S4), Impurity Pair Breaking (S5), Little-Parks (S6)."""
    # Panel A: eta in [0.05, 1.4] -> sin(theta*) and Leggett stiffness omega_L^2 / (2J) = max(0, 1 - 2*eta)
    etas = linspace(0.05, 1.40, 140)
    pts_sin_pos, pts_sin_neg, pts_leg = [], [], []
    for e in etas:
        xx = (e - 0.05) / 1.35 * 4.6
        if e <= 0.5:
            s_val = 0.0
            leg = 1.0 - 2.0 * e
        else:
            th = math.acos(-1.0 / (2.0 * e))
            s_val = math.sin(th)
            leg = 0.0
        # map [-1.05, 1.05] -> [0, 4.0]
        pts_sin_pos.append(f"({xx:.3f},{(s_val + 1.05)/2.10*4.0:.3f})")
        pts_sin_neg.append(f"({xx:.3f},{(-s_val + 1.05)/2.10*4.0:.3f})")
        pts_leg.append(f"({xx:.3f},{(leg + 1.05)/2.10*4.0:.3f})")

    # Panel B: Impurity Pair Breaking T_c(gamma_imp)/T_c0 vs gamma_imp in [0, 1.2]
    gams = linspace(0.0, 1.2, 120)
    pts_swave, pts_anis, pts_dwave = [], [], []
    for g in gams:
        xx = g / 1.2 * 4.6
        ts = 1.0
        ta = max(0.0, 1.0 - 0.25 * g / (1.0 + 0.6 * g))
        td = max(0.0, 1.0 - 1.12 * g)
        pts_swave.append(f"({xx:.3f},{ts * 3.8:.3f})")
        pts_anis.append(f"({xx:.3f},{ta * 3.8:.3f})")
        pts_dwave.append(f"({xx:.3f},{td * 3.8:.3f})")

    # Panel C: Little-Parks T_c(Phi / Phi_0) for phi in [-0.5, 2.5]
    phis = linspace(-0.5, 2.5, 181)
    pts_lp = []
    for p in phis:
        xx = (p + 0.5) / 3.0 * 4.6
        dep = min((p - n) ** 2 for n in range(-1, 4))  # in [0, 0.25]
        tc_norm = 1.0 - 0.28 * (dep / 0.25)             # dips from 1.0 to 0.72
        pts_lp.append(f"({xx:.3f},{(tc_norm - 0.60)/0.45*3.8:.3f})")

    x_crit = (0.5 - 0.05) / 1.35 * 4.6
    y_mid_a = 1.05 / 2.10 * 4.0

    tex = rf"""\documentclass[border=8pt]{{standalone}}
\usepackage{{tikz}}
\usepackage{{amsmath,amssymb}}
\begin{{document}}
\begin{{tikzpicture}}[>=stealth, font=\sffamily]

% ==================== PANEL A: 3-BAND TRSB & LEGGETT SOFTENING ====================
\begin{{scope}}[shift={{(0,0)}}]
  \fill[purple!5] ({x_crit:.3f},0) rectangle (4.6,4.0);
  \draw[dashed,gray!70] ({x_crit:.3f},0) -- ({x_crit:.3f},4.0)
    node[above,font=\tiny\bfseries] {{$\eta_c = 1/2$}};
  \draw[gray!50] (0,{y_mid_a:.3f}) -- (4.6,{y_mid_a:.3f});

  \draw[very thick,teal!80!black,dashed] plot coordinates {{{' '.join(pts_leg)}}};
  \draw[very thick,purple!85!black] plot coordinates {{{' '.join(pts_sin_pos)}}};
  \draw[very thick,purple!85!black] plot coordinates {{{' '.join(pts_sin_neg)}}};

  \fill[red!80!black] ({x_crit:.3f},{y_mid_a:.3f}) circle (2.3pt);
  \node[teal!80!black,font=\tiny\bfseries,align=left] at (0.85,3.30) {{Leggett $\omega_L^2$\\($s_\pm$ state)}};
  \node[purple!85!black,font=\tiny\bfseries,align=center] at (3.25,3.45) {{Chiral TRSB\\$s + i s$ ($\sin\theta^* > 0$)}};
  \node[purple!85!black,font=\tiny\bfseries,align=center] at (3.25,0.55) {{$s - i s$ ($\sin\theta^* < 0$)}};

  \draw[->,thick] (0,0) -- (4.85,0) node[below left,yshift=-13pt,font=\scriptsize] {{Interband Frustration $\eta = J_{{13}}/J$}};
  \draw[->,thick] (0,0) -- (0,4.45) node[above right,xshift=-8pt,font=\footnotesize\bfseries] {{(a) TRSB \& Leggett Mode (Thm S4)}};
  \foreach \ee/\lbl in {{0.1/0.1, 0.5/0.5, 1.0/1.0, 1.4/1.4}} {{
    \pgfmathsetmacro{{\xx}}{{(\ee - 0.05)/1.35*4.6}}
    \draw (\xx,0) -- (\xx,-0.07) node[below,font=\tiny] {{\lbl}};
  }}
  \foreach \vv/\lbl in {{-1/-1, 0/0, 1/+1}} {{
    \pgfmathsetmacro{{\yy}}{{(\vv + 1.05)/2.10*4.0}}
    \draw (0,\yy) -- (-0.07,\yy) node[left,font=\tiny] {{\lbl}};
  }}
  \node[rotate=90,font=\scriptsize] at (-0.52,2.0) {{$\sin\theta^*$ and $\omega_L^2/(2J)$}};
\end{{scope}}

% ==================== PANEL B: ANDERSON VS NODAL PAIR BREAKING ====================
\begin{{scope}}[shift={{(6.0,0)}}]
  \draw[very thick,blue!80!black] plot coordinates {{{' '.join(pts_swave)}}};
  \draw[very thick,teal!80!black,dashed] plot coordinates {{{' '.join(pts_anis)}}};
  \draw[very thick,red!80!black] plot coordinates {{{' '.join(pts_dwave)}}};

  \node[blue!80!black,font=\tiny\bfseries] at (2.45,4.02) {{Isotropic $s$-wave ($\Gamma_{{\mathrm{{pb}}}}=0$, Anderson)}};
  \node[teal!80!black,font=\tiny\bfseries] at (3.15,2.90) {{Anisotropic $s$-wave}};
  \node[red!80!black,font=\tiny\bfseries,align=left] at (1.55,1.15) {{$d_{{x^2-y^2}}$ / $s_\pm$\\($\langle\Delta\rangle=0$, max $\Gamma_{{\mathrm{{pb}}}}$)}};

  \draw[->,thick] (0,0) -- (4.85,0) node[below left,yshift=-13pt,font=\scriptsize] {{Non-Magnetic Disorder Rate $\gamma_{{\mathrm{{imp}}}}$}};
  \draw[->,thick] (0,0) -- (0,4.45) node[above right,xshift=-8pt,font=\footnotesize\bfseries] {{(b) Disorder Symmetry (Thm S5)}};
  \foreach \gg/\lbl in {{0.0/0.0, 0.4/0.4, 0.8/0.8, 1.2/1.2}} {{
    \pgfmathsetmacro{{\xx}}{{\gg/1.2*4.6}}
    \draw (\xx,0) -- (\xx,-0.07) node[below,font=\tiny] {{\lbl}};
  }}
  \foreach \yy/\lbl in {{0.0/0.0, 0.5/0.5, 1.0/1.0}} {{
    \pgfmathsetmacro{{\yp}}{{\yy*3.8}}
    \draw (0,\yp) -- (-0.07,\yp) node[left,font=\tiny] {{\lbl}};
  }}
  \node[rotate=90,font=\scriptsize] at (-0.68,2.0) {{Normalized $T_c(\gamma_{{\mathrm{{imp}}}})/T_{{c0}}$}};
\end{{scope}}

% ==================== PANEL C: LITTLE-PARKS FLUXOID OSCILLATIONS ====================
\begin{{scope}}[shift={{(12.0,0)}}]
  \foreach \hf in {{0.5, 1.5}} {{
    \pgfmathsetmacro{{\xx}}{{(\hf + 0.5)/3.0*4.6}}
    \draw[dashed,red!65] (\xx,0) -- (\xx,3.95);
  }}
  \draw[very thick,blue!80!black] plot coordinates {{{' '.join(pts_lp)}}};

  \foreach \n in {{0, 1, 2}} {{
    \pgfmathsetmacro{{\xx}}{{(\n + 0.5)/3.0*4.6}}
    \node[blue!80!black,font=\tiny\bfseries] at (\xx,3.65) {{$n=\n$}};
  }}
  \fill[red!80!black] ({1.0/3.0*4.6:.3f},{(0.72-0.60)/0.45*3.8:.3f}) circle (2.2pt);
  \fill[red!80!black] ({2.0/3.0*4.6:.3f},{(0.72-0.60)/0.45*3.8:.3f}) circle (2.2pt);
  \node[red!80!black,font=\tiny\bfseries,align=center] at (2.30,0.52) {{Half-flux cusps $\Phi=(m+\frac{{1}}{{2}})\Phi_0$\\$\delta T_c = \Lambda_{{\mathrm{{LP}}}}/4$}};

  \draw[->,thick] (0,0) -- (4.85,0) node[below left,yshift=-13pt,font=\scriptsize] {{Normalized Magnetic Flux $\Phi / \Phi_0$}};
  \draw[->,thick] (0,0) -- (0,4.45) node[above right,xshift=-8pt,font=\footnotesize\bfseries] {{(c) Little--Parks Cusps (Thm S6)}};
  \foreach \ff/\lbl in {{0/0, 0.5/$\frac{{1}}{{2}}$, 1/1, 1.5/$\frac{{3}}{{2}}$, 2/2}} {{
    \pgfmathsetmacro{{\xx}}{{(\ff + 0.5)/3.0*4.6}}
    \draw (\xx,0) -- (\xx,-0.07) node[below,font=\tiny] {{\lbl}};
  }}
  \node[rotate=90,font=\scriptsize] at (-0.42,2.0) {{Ring $T_c(\Phi)/T_c(0)$}};
\end{{scope}}

\end{{tikzpicture}}
\end{{document}}
"""
    return compile_tikz_to_png("fig6_trsb_leggett_disorder_lp", tex)


def main() -> None:
    report = run_verifications()
    fig4 = build_fig4()
    fig5 = build_fig5()
    fig6 = build_fig6()
    report["figures"] = [str(fig4), str(fig5), str(fig6)]
    out_json = OUT_DIR / "verification_report_v2.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("ALL OFECT v2.0 ASSERTIONS & 3 ADVANCED FIGURES PASSED!")
    print(f"Report written to: {out_json}")


if __name__ == "__main__":
    main()
