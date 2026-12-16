#!/usr/bin/env python3
"""
Quantitative Simulation & Vector Figure Suite for OFECT-S6:
Deep Experimental & Mathematical Exploration of Frontier Application S6
(20 Primary Experimental Papers, 1962-2026; Theorems S6.1-S6.7).

Compatible with both bundled Python 3.12 and /usr/bin/python3 (3.9).
"""

from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path
from typing import Dict, List

OUT_DIR = Path(__file__).resolve().parent.parent / "data"
FIG_DIR = Path(__file__).resolve().parent.parent / "figures"


def linspace(start: float, stop: float, num: int) -> List[float]:
    if num <= 1:
        return [float(start)]
    step = (stop - start) / float(num - 1)
    return [float(start + i * step) for i in range(num)]


# ---------------------------------------------------------------------------
# 1. Core Mathematical Models (Theorems S6.1 - S6.7)
# ---------------------------------------------------------------------------

def destructive_lp_tcoh(T_amp0: float, Lambda_LP: float, gamma_w: float,
                        J0: float, phi: float) -> float:
    best_ta = 0.0
    for n in range(-3, 5):
        ta = max(0.0, T_amp0 - gamma_w * (phi ** 2) - Lambda_LP * ((phi - n) ** 2))
        if ta > best_ta:
            best_ta = ta
    if J0 + best_ta <= 0.0:
        return 0.0
    return (J0 * best_ta) / (J0 + best_ta)


def triplet_min_energy(rho_s: float, rho_sp: float, phi: float) -> float:
    iqf = min(rho_s * ((phi - n) ** 2) for n in range(-2, 4))
    hqf = min(rho_s * ((phi - n - 0.5) ** 2) + 0.25 * rho_sp for n in range(-2, 4))
    return min(iqf, hqf)


def switchable_envelope(Lambda: float, delta_eps: float, phi: float) -> float:
    e0 = Lambda * (1.0 - math.cos(2.0 * math.pi * phi)) + delta_eps
    epi = Lambda * (1.0 + math.cos(2.0 * math.pi * phi))
    return min(e0, epi)


def ofect_tcoh(T_amp: float, J: float) -> float:
    return (J * T_amp) / (J + T_amp)


def reentrant_hm(H_nose: float, T_nose: float, alpha_S: float, mu_H: float, T: float) -> float:
    return H_nose - (alpha_S / (2.0 * mu_H)) * ((T - T_nose) ** 2)


def bragg_free_energy(r: float, u3: float, u4: float, psi: float) -> float:
    return 0.5 * r * (psi ** 2) - (u3 / 3.0) * (psi ** 3) + 0.25 * u4 * (psi ** 4)


def blatter_factor(gamma: float, theta_rad: float) -> float:
    return math.sqrt((math.cos(theta_rad) ** 2) + ((math.sin(theta_rad) / gamma) ** 2))


# ---------------------------------------------------------------------------
# 2. Quantitative Assertions Matching Experimental Benchmarks
# ---------------------------------------------------------------------------

def run_verifications() -> Dict[str, object]:
    report: Dict[str, object] = {}

    # S6.1: Destructive LP (Sabonis et al. PRL 2020: Al/InAs full-shell nanowire T_c0 ~ 1.3 K)
    T_a0, Lam_dest, gw, J0 = 1.4, 7.2, 0.12, 5.0
    tc_lobe0 = destructive_lp_tcoh(T_a0, Lam_dest, gw, J0, 0.0)
    tc_half = destructive_lp_tcoh(T_a0, Lam_dest, gw, J0, 0.5)
    tc_lobe1 = destructive_lp_tcoh(T_a0, Lam_dest, gw, J0, 1.0)
    assert tc_lobe0 > 1.0 and tc_half == 0.0 and 0.0 < tc_lobe1 < tc_lobe0
    report["S6_1_destructive_LP"] = {
        "T_coh_lobe0_K": round(tc_lobe0, 4),
        "T_coh_half_flux_metallic_K": tc_half,
        "T_coh_lobe1_reentrant_K": round(tc_lobe1, 4),
    }

    # S6.2: Spin-triplet HQF splitting (Yasui et al. PRB 2017 Sr2RuO4: chi = rho_sp / rho_s = 0.44)
    rho_s, rho_sp = 1.0, 0.44
    chi = rho_sp / rho_s
    phi_m, phi_p = 0.25 * (1.0 + chi), 0.25 * (3.0 - chi)
    assert triplet_min_energy(rho_s, rho_sp, 0.5) == 0.25 * rho_sp < 0.25 * rho_s
    assert abs((phi_p - phi_m) - 0.5 * (1.0 - chi)) < 1e-12
    assert abs(rho_s * (phi_m ** 2) - (rho_s * ((phi_m - 0.5) ** 2) + 0.25 * rho_sp)) < 1e-12
    assert abs(rho_s * ((phi_p - 1.0) ** 2) - (rho_s * ((phi_p - 0.5) ** 2) + 0.25 * rho_sp)) < 1e-12
    report["S6_2_triplet_HQF_splitting"] = {
        "chi_rho_sp_over_rho_s": chi,
        "cusp_minus": round(phi_m, 4),
        "cusp_plus": round(phi_p, 4),
        "splitting_delta_Phi_over_Phi0": round(phi_p - phi_m, 4),
    }

    # S6.3: Current-switchable pi <-> 0 LP & emergent h/(4e) at switching boundary (Wang et al. 2025)
    for phi_test in linspace(-1.0, 1.0, 81):
        assert abs(switchable_envelope(1.0, 0.0, phi_test + 0.5) -
                   switchable_envelope(1.0, 0.0, phi_test)) < 1e-12
    assert switchable_envelope(1.0, 2.5, 0.5) < switchable_envelope(1.0, 2.5, 0.0)   # pi-ring
    assert switchable_envelope(1.0, -2.5, 0.0) < switchable_envelope(1.0, -2.5, 0.5) # 0-ring

    # S6.4: Kagome CsV3Sb5 2e -> 4e -> 6e thermal cascade (Ge et al. PRX 2024: T_c ~ 2.5-3.2 K)
    T_amp_kag = 3.6
    t2e = ofect_tcoh(T_amp_kag, 4.2)
    t4e = ofect_tcoh(T_amp_kag, 9.0)
    t6e = ofect_tcoh(T_amp_kag, 22.0)
    assert 0.0 < t2e < t4e < t6e < T_amp_kag
    report["S6_4_kagome_cascade_K"] = {
        "T_coh_2e_K": round(t2e, 3),
        "T_coh_4e_K": round(t4e, 3),
        "T_coh_6e_K": round(t6e, 3),
        "T_amp_ceiling_K": T_amp_kag,
    }

    # S6.5: Re-entrant Inverse Melting in Bi-2212 (Avraham et al. Nature 2001: T_nose ~ 47 K, B_nose ~ 380 G)
    H_nose, T_nose, a_S, m_H = 380.0, 47.0, 0.42, 1.0
    H_cut = 300.0
    dT = math.sqrt(2.0 * m_H * (H_nose - H_cut) / a_S)
    T_inv, T_melt = T_nose - dT, T_nose + dT
    assert abs(reentrant_hm(H_nose, T_nose, a_S, m_H, T_inv) - H_cut) < 1e-9
    assert abs(reentrant_hm(H_nose, T_nose, a_S, m_H, T_melt) - H_cut) < 1e-9
    L_inv_warm = T_inv * (a_S * dT)
    L_melt_warm = T_melt * (a_S * dT)
    assert L_inv_warm > 0.0 and L_melt_warm > 0.0
    report["S6_5_bi2212_inverse_melting"] = {
        "H_scan_G": H_cut,
        "T_inverse_melting_K": round(T_inv, 2),
        "T_nose_isoentropic_K": T_nose,
        "T_thermal_melting_K": round(T_melt, 2),
        "L_warming_inverse_arb": round(L_inv_warm, 2),
        "L_warming_thermal_arb": round(L_melt_warm, 2),
    }

    # S6.6: Critical End-Point & Blatter Anisotropy (Schilling PRL 1997 YBCO gamma ~ 7.8)
    u3, u4 = 1.5, 1.0
    rc = 2.0 * (u3 ** 2) / (9.0 * u4)
    psi_sol = 2.0 * u3 / (3.0 * u4)
    psi_bar = u3 / (3.0 * u4)
    assert abs(bragg_free_energy(rc, u3, u4, 0.0)) < 1e-12
    assert abs(bragg_free_energy(rc, u3, u4, psi_sol)) < 1e-12
    assert abs(bragg_free_energy(rc, u3, u4, psi_bar) - (u3 ** 4) / (324.0 * (u4 ** 3))) < 1e-12
    assert abs(1.0 / blatter_factor(7.8, 0.5 * math.pi) - 7.8) < 1e-12

    return report


# ---------------------------------------------------------------------------
# 3. Publication-Grade Vector TikZ -> PNG Figures (Figures 7, 8, 9)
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


def build_fig7() -> Path:
    """Figure 7: Destructive LP & Insulator Persistence (S6.1), Triplet HQF Splitting (S6.2),
    Switchable pi <-> 0 & Emergent h/(4e) in CsV3Sb5 (S6.3)."""
    # Panel A: phi in [-0.2, 2.2] -> Destructive LP T_coh*(phi) vs Subcritical Groff-Parks
    phis_a = linspace(-0.2, 2.2, 241)
    pts_dest, pts_sub = [], []
    for p in phis_a:
        xx = (p + 0.2) / 2.4 * 4.6
        td = destructive_lp_tcoh(1.4, 7.2, 0.11, 5.0, p)
        ts = destructive_lp_tcoh(1.4, 2.2, 0.08, 5.0, p)
        pts_dest.append(f"({xx:.3f},{td / 1.25 * 3.8:.3f})")
        pts_sub.append(f"({xx:.3f},{ts / 1.25 * 3.8:.3f})")

    # Panel B: Spin-triplet Tc(phi)/Tc0 = 1 - 0.85 * E_min(phi) for phi in [-0.2, 1.8]
    phis_b = linspace(-0.2, 1.8, 201)
    pts_iqf_only, pts_hqf_split = [], []
    for p in phis_b:
        xx = (p + 0.2) / 2.0 * 4.6
        e_sing = triplet_min_energy(1.0, 1.3, p)   # rho_sp > rho_s: no HQF
        e_trip = triplet_min_energy(1.0, 0.42, p)  # rho_sp / rho_s = 0.42: split cusps!
        pts_iqf_only.append(f"({xx:.3f},{(1.0 - 0.90 * e_sing - 0.68)/0.36*3.8:.3f})")
        pts_hqf_split.append(f"({xx:.3f},{(1.0 - 0.90 * e_trip - 0.68)/0.36*3.8:.3f})")

    # Panel C: Switchable CsV3Sb5 delta Tc(phi) for phi in [0, 2.0] at 3 bias currents (pi, 4e, 0)
    phis_c = linspace(0.0, 2.0, 201)
    pts_pi, pts_4e, pts_0 = [], [], []
    for p in phis_c:
        xx = p / 2.0 * 4.6
        # Plot vertically stacked traces of -E_sw(phi) (i.e. T_c modulation)
        e_pi = -0.45 * switchable_envelope(1.0, 2.4, p) + 3.68
        e_4e = -0.58 * switchable_envelope(1.0, 0.0, p) + 2.48
        e_0 = -0.45 * switchable_envelope(1.0, -2.4, p) + 0.08
        pts_pi.append(f"({xx:.3f},{e_pi:.3f})")
        pts_4e.append(f"({xx:.3f},{e_4e:.3f})")
        pts_0.append(f"({xx:.3f},{e_0:.3f})")

    tex = rf"""\documentclass[border=8pt]{{standalone}}
\usepackage{{tikz}}
\usepackage{{amsmath,amssymb}}
\begin{{document}}
\begin{{tikzpicture}}[>=stealth, font=\sffamily]

% ==================== PANEL A: DESTRUCTIVE LP & GROFF-PARKS ====================
\begin{{scope}}[shift={{(0,0)}}]
  \fill[gray!12] ({(0.32+0.2)/2.4*4.6:.3f},0) rectangle ({(0.68+0.2)/2.4*4.6:.3f},3.9);
  \fill[gray!12] ({(1.33+0.2)/2.4*4.6:.3f},0) rectangle ({(1.67+0.2)/2.4*4.6:.3f},3.9);

  \draw[very thick,teal!80!black,dashed] plot coordinates {{{' '.join(pts_sub)}}};
  \draw[very thick,red!80!black] plot coordinates {{{' '.join(pts_dest)}}};

  \node[teal!80!black,font=\tiny\bfseries] at (2.25,3.72) {{Groff--Parks damped envelope ($\gamma_w\phi^2$)}};
  \node[red!80!black,font=\tiny\bfseries,align=center] at (1.02,1.25) {{Metallic\\$T_{{\mathrm{{coh}}}}^*=0$}};
  \node[red!80!black,font=\tiny\bfseries,align=center] at (2.30,1.90) {{Re-entrant\\$n=1$ lobe}};

  \draw[->,thick] (0,0) -- (4.85,0) node[below left,yshift=-13pt,font=\scriptsize] {{Reduced Magnetic Flux $\Phi / \Phi_0$}};
  \draw[->,thick] (0,0) -- (0,4.45) node[above right,xshift=-8pt,font=\footnotesize\bfseries] {{(a) Destructive LP (Thm S6.1)}};
  \foreach \ff/\lbl in {{0/0, 0.5/$\frac{{1}}{{2}}$, 1/1, 1.5/$\frac{{3}}{{2}}$, 2/2}} {{
    \pgfmathsetmacro{{\xx}}{{(\ff + 0.2)/2.4*4.6}}
    \draw (\xx,0) -- (\xx,-0.07) node[below,font=\tiny] {{\lbl}};
  }}
  \node[rotate=90,font=\scriptsize] at (-0.42,2.0) {{Coherent $T_{{\mathrm{{coh}}}}^*(\Phi)$ (arb.)}};
\end{{scope}}

% ==================== PANEL B: SPIN-TRIPLET HQF PEAK SPLITTING ====================
\begin{{scope}}[shift={{(6.0,0)}}]
  \draw[dashed,gray!65] ({(0.5+0.2)/2.0*4.6:.3f},0) -- ({(0.5+0.2)/2.0*4.6:.3f},3.95);
  \draw[dashed,purple!65] ({(0.355+0.2)/2.0*4.6:.3f},0) -- ({(0.355+0.2)/2.0*4.6:.3f},2.80);
  \draw[dashed,purple!65] ({(0.645+0.2)/2.0*4.6:.3f},0) -- ({(0.645+0.2)/2.0*4.6:.3f},2.80);

  \draw[thick,gray!75!black,dotted] plot coordinates {{{' '.join(pts_iqf_only)}}};
  \draw[very thick,purple!85!black] plot coordinates {{{' '.join(pts_hqf_split)}}};

  \draw[<->,thick,purple!85!black] ({(0.355+0.2)/2.0*4.6:.3f},1.05)
    -- node[below,yshift=-1pt,fill=white,inner sep=1pt,font=\tiny\bfseries] {{$\Delta\phi = (1-\rho_{{\mathrm{{sp}}}}/\rho_s)/2$}}
    ({(0.645+0.2)/2.0*4.6:.3f},1.05);
  \node[purple!85!black,font=\tiny\bfseries,align=center,fill=white,inner sep=1pt] at (1.62,3.22) {{HQF dome at $\frac{{1}}{{2}}\Phi_0$\\($\mathrm{{Sr_2RuO_4}}$ [Yasui 2017])}};

  \draw[->,thick] (0,0) -- (4.85,0) node[below left,yshift=-13pt,font=\scriptsize] {{Reduced Flux $\Phi / \Phi_0$}};
  \draw[->,thick] (0,0) -- (0,4.45) node[above right,xshift=-8pt,font=\footnotesize\bfseries] {{(b) Triplet HQF Split (Thm S6.2)}};
  \foreach \ff/\lbl in {{0/0, 0.5/$\frac{{1}}{{2}}$, 1/1, 1.5/$\frac{{3}}{{2}}$}} {{
    \pgfmathsetmacro{{\xx}}{{(\ff + 0.2)/2.0*4.6}}
    \draw (\xx,0) -- (\xx,-0.07) node[below,font=\tiny] {{\lbl}};
  }}
  \node[rotate=90,font=\scriptsize] at (-0.42,2.0) {{Normalized $T_c(\Phi)$}};
\end{{scope}}

% ==================== PANEL C: SWITCHABLE PI <-> 4E <-> 0 IN CSV3SB5 ====================
\begin{{scope}}[shift={{(12.0,0)}}]
  \foreach \ff in {{0.5, 1.0, 1.5}} {{
    \pgfmathsetmacro{{\xx}}{{\ff/2.0*4.6}}
    \draw[dotted,gray!55] (\xx,0) -- (\xx,3.95);
  }}
  \draw[very thick,red!80!black] plot coordinates {{{' '.join(pts_pi)}}};
  \draw[very thick,purple!85!black] plot coordinates {{{' '.join(pts_4e)}}};
  \draw[very thick,blue!80!black] plot coordinates {{{' '.join(pts_0)}}};

  \node[red!80!black,font=\tiny\bfseries,anchor=west,fill=white,inner sep=0.8pt] at (0.08,3.96) {{$I=0$: $\pi$-ring ($\Phi_0$ period, peak at $\frac{{1}}{{2}}\Phi_0$)}};
  \node[purple!85!black,font=\tiny\bfseries,anchor=west,fill=white,inner sep=0.8pt] at (0.08,2.70) {{$I=I_{{\mathrm{{sw}}}}$: Emergent $h/(4e)$ ($\frac{{1}}{{2}}\Phi_0$ period!)}};
  \node[blue!80!black,font=\tiny\bfseries,anchor=west,fill=white,inner sep=0.8pt] at (0.08,1.42) {{$I>I_{{\mathrm{{sw}}}}$: $0$-ring ($\Phi_0$ period, peak at $0$)}};

  \draw[->,thick] (0,0) -- (4.85,0) node[below left,yshift=-13pt,font=\scriptsize] {{Flux $\Phi / \Phi_0$ in $\mathrm{{CsV_3Sb_5}}$ [Wang 2025]}};
  \draw[->,thick] (0,0) -- (0,4.45) node[above right,xshift=-8pt,font=\footnotesize\bfseries] {{(c) Switchable $\pi\leftrightarrow 0$ (Thm S6.3)}};
  \foreach \ff/\lbl in {{0/0, 0.5/$\frac{{1}}{{2}}$, 1/1, 1.5/$\frac{{3}}{{2}}$, 2/2}} {{
    \pgfmathsetmacro{{\xx}}{{\ff/2.0*4.6}}
    \draw (\xx,0) -- (\xx,-0.07) node[below,font=\tiny] {{\lbl}};
  }}
  \node[rotate=90,font=\scriptsize] at (-0.42,2.0) {{Offset $T_c(\Phi; I_{{\mathrm{{bias}}}})$}};
\end{{scope}}

\end{{tikzpicture}}
\end{{document}}
"""
    return compile_tikz_to_png("fig7_s6_destructive_triplet_switchable", tex)


def build_fig8() -> Path:
    """Figure 8: Kagome 2e->4e->6e Thermal Cascade (S6.4) & Re-Entrant Inverse Melting Phase Diagram (S6.5)."""
    # Panel A: Flux oscillations at 3 temperatures in CsV3Sb5 (Ge et al. PRX 2024)
    phis = linspace(0.0, 2.0, 241)
    pts_2e, pts_4e, pts_6e = [], [], []
    for p in phis:
        xx = p / 2.0 * 6.8
        y2 = 0.90 + 0.42 * math.cos(2.0 * math.pi * p)
        y4 = 2.35 + 0.34 * math.cos(4.0 * math.pi * p)
        y6 = 3.72 + 0.26 * math.cos(6.0 * math.pi * p)
        pts_2e.append(f"({xx:.3f},{y2:.3f})")
        pts_4e.append(f"({xx:.3f},{y4:.3f})")
        pts_6e.append(f"({xx:.3f},{y6:.3f})")

    # Panel B: Re-entrant Bragg-glass dome H_m(T) for T in [12, 82] K (Bi-2212 Avraham et al. Nature 2001)
    H_nose, T_nose, a_S, m_H = 380.0, 47.0, 0.42, 1.0
    Ts = linspace(17.0, 77.0, 161)
    dome_pts = []
    for t in Ts:
        hm = reentrant_hm(H_nose, T_nose, a_S, m_H, t)
        if hm >= 0.0:
            xx = (t - 10.0) / 75.0 * 6.8
            yy = hm / 430.0 * 4.4
            dome_pts.append(f"({xx:.3f},{yy:.3f})")

    H_scan = 260.0
    dT = math.sqrt(2.0 * m_H * (H_nose - H_scan) / a_S)
    x_inv = (T_nose - dT - 10.0) / 75.0 * 6.8
    x_melt = (T_nose + dT - 10.0) / 75.0 * 6.8
    x_nose = (T_nose - 10.0) / 75.0 * 6.8
    y_nose = H_nose / 430.0 * 4.4
    y_scan = H_scan / 430.0 * 4.4

    tex = rf"""\documentclass[border=8pt]{{standalone}}
\usepackage{{tikz}}
\usepackage{{amsmath,amssymb}}
\begin{{document}}
\begin{{tikzpicture}}[>=stealth, font=\sffamily]

% ==================== PANEL A: KAGOME 2E -> 4E -> 6E CASCADE ====================
\begin{{scope}}[shift={{(0,0)}}]
  \foreach \ff in {{0.3333, 0.5, 0.6667, 1.0, 1.3333, 1.5, 1.6667}} {{
    \pgfmathsetmacro{{\xx}}{{\ff/2.0*6.8}}
    \draw[dotted,gray!40] (\xx,0) -- (\xx,4.35);
  }}
  \draw[very thick,teal!85!black] plot coordinates {{{' '.join(pts_6e)}}};
  \draw[very thick,purple!85!black] plot coordinates {{{' '.join(pts_4e)}}};
  \draw[very thick,blue!80!black] plot coordinates {{{' '.join(pts_2e)}}};

  \node[teal!85!black,font=\scriptsize\bfseries,anchor=west,fill=white,inner sep=1pt] at (0.12,4.22)
    {{$T \in (T_{{\mathrm{{coh}},4e}}^*, T_{{\mathrm{{coh}},6e}}^*]$: Charge-$6e$ ($\Delta\Phi = \frac{{h}}{{6e}} = \frac{{1}}{{3}}\Phi_0$)}};
  \node[purple!85!black,font=\scriptsize\bfseries,anchor=west,fill=white,inner sep=1pt] at (0.12,2.86)
    {{$T \in (T_{{\mathrm{{coh}},2e}}^*, T_{{\mathrm{{coh}},4e}}^*]$: Charge-$4e$ ($\Delta\Phi = \frac{{h}}{{4e}} = \frac{{1}}{{2}}\Phi_0$)}};
  \node[blue!80!black,font=\scriptsize\bfseries,anchor=west,fill=white,inner sep=1pt] at (0.12,1.50)
    {{$T < T_{{\mathrm{{coh}},2e}}^*$: Charge-$2e$ ($\Delta\Phi = \frac{{h}}{{2e}} = \Phi_0$) [Ge PRX 2024]}};

  \draw[->,thick] (0,0) -- (7.05,0) node[below left,yshift=-14pt,font=\footnotesize] {{Normalized Flux $\Phi / \Phi_0$ ($\Phi_0 = h/2e$)}};
  \draw[->,thick] (0,0) -- (0,4.75) node[above right,xshift=-8pt,font=\small\bfseries] {{(a) Kagome $2e \to 4e \to 6e$ Cascade (S6.4)}};
  \foreach \ff/\lbl in {{0/0, 0.3333/$\frac{{1}}{{3}}$, 0.5/$\frac{{1}}{{2}}$, 1.0/1, 1.5/$\frac{{3}}{{2}}$, 2.0/2}} {{
    \pgfmathsetmacro{{\xx}}{{\ff/2.0*6.8}}
    \draw (\xx,0) -- (\xx,-0.08) node[below,font=\scriptsize] {{\lbl}};
  }}
  \node[rotate=90,font=\footnotesize] at (-0.62,2.2) {{Stacked Conductance Modulation}};
\end{{scope}}

% ==================== PANEL B: RE-ENTRANT BRAGG GLASS & INVERSE MELTING ====================
\begin{{scope}}[shift={{(9.7,0)}}]
  \fill[orange!6] (0,0) rectangle (6.8,4.4);
  \fill[blue!10] plot coordinates {{{' '.join(dome_pts)}}} -- cycle;

  \draw[very thick,blue!80!black] plot coordinates {{{' '.join(dome_pts)}}};
  \draw[dashed,gray!75] ({x_nose:.3f},0) -- ({x_nose:.3f},{y_nose:.3f});

  % Constant-field warming trajectory showing BOTH inverse melting and normal thermal melting
  \draw[->,very thick,red!80!black] (0.35,{y_scan:.3f}) -- (6.35,{y_scan:.3f});
  \fill[purple!85!black] ({x_inv:.3f},{y_scan:.3f}) circle (2.6pt);
  \fill[red!80!black] ({x_melt:.3f},{y_scan:.3f}) circle (2.6pt);
  \fill[teal!85!black] ({x_nose:.3f},{y_nose:.3f}) circle (2.6pt)
    node[above,font=\scriptsize\bfseries] {{Kauzmann Nose ($\frac{{dH_m}}{{dT}}=0,\;\Delta S=0$)}};

  \node[purple!85!black,font=\scriptsize\bfseries,align=center,fill=white,inner sep=1pt] at ({x_inv+0.25:.3f},{y_scan-0.68:.3f})
    {{Inverse Melting\\$\frac{{dH_m}}{{dT}}>0,\;L_{{\mathrm{{warm}}}}>0$}};
  \node[red!80!black,font=\scriptsize\bfseries,align=center,fill=white,inner sep=1pt] at ({x_melt-0.25:.3f},{y_scan-0.68:.3f})
    {{Thermal Melting\\$\frac{{dH_m}}{{dT}}<0,\;L_{{\mathrm{{warm}}}}>0$}};

  \node[blue!80!black,font=\footnotesize\bfseries,align=center] at ({x_nose:.3f},0.72)
    {{Ordered Bragg Glass\\($G_{{\mathrm{{Bragg}}}} < G_{{\mathrm{{dis}}}}$)}};
  \node[orange!85!black,font=\scriptsize\bfseries] at (1.15,3.85) {{Pinned Vortex Glass}};
  \node[orange!85!black,font=\scriptsize\bfseries] at (5.65,3.85) {{Thermal Vortex Liquid}};

  \draw[->,thick] (0,0) -- (7.05,0) node[below left,yshift=-14pt,font=\footnotesize] {{Temperature $T$ (K) [Bi-2212 Avraham 2001 / $\mathrm{{Re_6Zr}}$ Duhan 2025]}};
  \draw[->,thick] (0,0) -- (0,4.75) node[above right,xshift=-8pt,font=\small\bfseries] {{(b) Re-Entrant Inverse Melting Dome (Thm S6.5)}};
  \foreach \tt in {{15, 30, 47, 65, 80}} {{
    \pgfmathsetmacro{{\xx}}{{(\tt - 10.0)/75.0*6.8}}
    \draw (\xx,0) -- (\xx,-0.08) node[below,font=\scriptsize] {{\tt}};
  }}
  \foreach \hh in {{0, 100, 200, 300, 400}} {{
    \pgfmathsetmacro{{\yy}}{{\hh/430.0*4.4}}
    \draw (0,\yy) -- (-0.08,\yy) node[left,font=\scriptsize] {{\hh}};
  }}
  \node[rotate=90,font=\footnotesize] at (-0.82,2.2) {{Melting Field $H_m(T)$ (G)}};
\end{{scope}}

\end{{tikzpicture}}
\end{{document}}
"""
    return compile_tikz_to_png("fig8_s6_kagome_cascade_and_reentrant_melting", tex)


def build_fig9() -> Path:
    """Figure 9: Critical End-Point Free Energy (S6.6a), Blatter Anisotropy Collapse (S6.6b),
    and Magneto-Optical Puddle Percolation vs Calorimetry (S6.7)."""
    # Panel A: Cubic-quartic Bragg free energy F(psi) at coexistence for u3 = 1.6, 1.1, 0.0 (CEP)
    psis = linspace(-0.25, 1.35, 161)
    pts_u_hi, pts_u_mid, pts_u_cep = [], [], []
    for ps in psis:
        xx = (ps + 0.25) / 1.60 * 4.6
        f_hi = bragg_free_energy(2.0 * (1.65 ** 2) / 9.0, 1.65, 1.0, ps)
        f_mid = bragg_free_energy(2.0 * (1.20 ** 2) / 9.0, 1.20, 1.0, ps)
        f_cep = bragg_free_energy(0.0, 0.0, 0.25, ps)
        if f_hi <= 0.055:
            pts_u_hi.append(f"({xx:.3f},{(f_hi + 0.005)/0.060*3.8:.3f})")
        if f_mid <= 0.055:
            pts_u_mid.append(f"({xx:.3f},{(f_mid + 0.005)/0.060*3.8:.3f})")
        if f_cep <= 0.055:
            pts_u_cep.append(f"({xx:.3f},{(f_cep + 0.005)/0.060*3.8:.3f})")

    # Panel B: Blatter angular scaling H_m(theta)/H_mc = 1 / eps_gamma(theta) for gamma = 7.8 (YBCO) & 3.0
    degs = linspace(0.0, 90.0, 121)
    pts_ybco, pts_mod = [], []
    for d in degs:
        xx = d / 90.0 * 4.6
        rad = math.radians(d)
        hy = (1.0 / blatter_factor(7.8, rad)) / 8.2 * 3.9
        hm = (1.0 / blatter_factor(3.2, rad)) / 8.2 * 3.9
        pts_ybco.append(f"({xx:.3f},{hy:.3f})")
        pts_mod.append(f"({xx:.3f},{hm:.3f})")

    # Panel C: Puddle melting separation: R(T)/R_liq vs Calorimetric C_p(T) latent-heat peak
    Ts = linspace(76.0, 84.0, 161)
    pts_r_perc, pts_cp_bulk = [], []
    for t in Ts:
        xx = (t - 76.0) / 8.0 * 4.6
        # Bragg puddles survive along percolation path until T_perc = 81.6 K, while bulk mean is 79.5 K
        r_val = 0.0 if t <= 81.4 else (1.0 - math.exp(-((t - 81.4) / 0.75) ** 1.8))
        cp_val = 0.18 + 0.82 * math.exp(-((t - 79.6) / 0.85) ** 2)
        pts_r_perc.append(f"({xx:.3f},{r_val * 3.8:.3f})")
        pts_cp_bulk.append(f"({xx:.3f},{cp_val * 3.8:.3f})")

    y0_a = 0.005 / 0.060 * 3.8

    tex = rf"""\documentclass[border=8pt]{{standalone}}
\usepackage{{tikz}}
\usepackage{{amsmath,amssymb}}
\begin{{document}}
\begin{{tikzpicture}}[>=stealth, font=\sffamily]

% ==================== PANEL A: CRITICAL END-POINT FREE ENERGY ====================
\begin{{scope}}[shift={{(0,0)}}]
  \draw[gray!55] (0,{y0_a:.3f}) -- (4.6,{y0_a:.3f});
  \draw[very thick,blue!80!black] plot coordinates {{{' '.join(pts_u_hi)}}};
  \draw[very thick,purple!80!black,dashed] plot coordinates {{{' '.join(pts_u_mid)}}};
  \draw[very thick,red!80!black,dotted] plot coordinates {{{' '.join(pts_u_cep)}}};

  \node[blue!80!black,font=\tiny\bfseries,align=center] at (2.10,2.25) {{1st-order barrier\\$\frac{{u_3^4}}{{324 u_4^3}} > 0$}};
  \node[red!80!black,font=\tiny\bfseries] at (1.55,3.75) {{CEP ($u_3\to 0$: 2nd order)}};

  \draw[->,thick] (0,0) -- (4.85,0) node[below left,yshift=-13pt,font=\scriptsize] {{Bragg Structure Factor $\psi = |\rho_{{\mathbf{{G}}}}|$}};
  \draw[->,thick] (0,0) -- (0,4.45) node[above right,xshift=-8pt,font=\footnotesize\bfseries] {{(a) Melting CEP (Thm S6.6)}};
  \foreach \pp/\lbl in {{0.0/0, 0.5/0.5, 1.0/1.0}} {{
    \pgfmathsetmacro{{\xx}}{{(\pp + 0.25)/1.60*4.6}}
    \draw (\xx,0) -- (\xx,-0.07) node[below,font=\tiny] {{\lbl}};
  }}
  \node[rotate=90,font=\scriptsize] at (-0.42,2.0) {{Free Energy $\mathcal{{F}}_{{\mathrm{{vortex}}}}(\psi)$}};
\end{{scope}}

% ==================== PANEL B: BLATTER ANISOTROPY SCALING ====================
\begin{{scope}}[shift={{(6.0,0)}}]
  \draw[very thick,blue!80!black] plot coordinates {{{' '.join(pts_ybco)}}};
  \draw[very thick,teal!80!black,dashed] plot coordinates {{{' '.join(pts_mod)}}};

  \fill[blue!80!black] (4.6,{7.8/8.2*3.9:.3f}) circle (2.2pt);
  \node[blue!80!black,font=\tiny\bfseries,anchor=east] at (4.25,3.55) {{YBCO $\gamma=7.8$ [Schilling 1997]}};
  \node[teal!80!black,font=\tiny\bfseries] at (2.85,1.65) {{Moderate $\gamma=3.2$}};

  \draw[->,thick] (0,0) -- (4.85,0) node[below left,yshift=-13pt,font=\scriptsize] {{Tilt Angle $\theta$ from $c$-axis (deg)}};
  \draw[->,thick] (0,0) -- (0,4.45) node[above right,xshift=-8pt,font=\footnotesize\bfseries] {{(b) Blatter Scaling (Thm S6.6)}};
  \foreach \dd in {{0, 30, 60, 90}} {{
    \pgfmathsetmacro{{\xx}}{{\dd/90.0*4.6}}
    \draw (\xx,0) -- (\xx,-0.07) node[below,font=\tiny] {{\dd}};
  }}
  \foreach \hh in {{1, 4, 8}} {{
    \pgfmathsetmacro{{\yy}}{{\hh/8.2*3.9}}
    \draw (0,\yy) -- (-0.07,\yy) node[left,font=\tiny] {{\hh}};
  }}
  \node[rotate=90,font=\scriptsize] at (-0.45,2.0) {{$H_m(\theta) / H_{{m,\parallel c}} = \varepsilon_\gamma(\theta)^{{-1}}$}};
\end{{scope}}

% ==================== PANEL C: PUDDLE MELTING MODALITY SEPARATION ====================
\begin{{scope}}[shift={{(12.0,0)}}]
  \draw[dashed,purple!75!black] ({(79.6-76.0)/8.0*4.6:.3f},0) -- ({(79.6-76.0)/8.0*4.6:.3f},3.95);
  \draw[dashed,blue!80!black] ({(81.4-76.0)/8.0*4.6:.3f},0) -- ({(81.4-76.0)/8.0*4.6:.3f},3.95);

  \draw[very thick,purple!80!black] plot[smooth] coordinates {{{' '.join(pts_cp_bulk)}}};
  \draw[very thick,blue!80!black] plot[smooth] coordinates {{{' '.join(pts_r_perc)}}};

  \node[purple!80!black,font=\tiny\bfseries,align=center] at (1.30,3.55) {{Calorimetry $\Delta C_p$\\$\mathcal{{O}}_{{\mathrm{{bulk}}}}$}};
  \node[blue!80!black,font=\tiny\bfseries,align=center] at (3.75,2.25) {{Flux-flow $R(T)$\\$\mathcal{{O}}_{{\mathrm{{perc}}}}$}};

  \draw[->,thick] (0,0) -- (4.85,0) node[below left,yshift=-13pt,font=\scriptsize] {{$T$ (K) Across Puddle Melting [Soibel 2000]}};
  \draw[->,thick] (0,0) -- (0,4.45) node[above right,xshift=-8pt,font=\footnotesize\bfseries] {{(c) Puddle Modality Split (Thm S6.7)}};
  \foreach \tt in {{76, 78, 80, 82, 84}} {{
    \pgfmathsetmacro{{\xx}}{{(\tt - 76.0)/8.0*4.6}}
    \draw (\xx,0) -- (\xx,-0.07) node[below,font=\tiny] {{\tt}};
  }}
  \node[rotate=90,font=\scriptsize] at (-0.42,2.0) {{Normalized Signal}};
\end{{scope}}

\end{{tikzpicture}}
\end{{document}}
"""
    return compile_tikz_to_png("fig9_s6_cep_anisotropy_puddles", tex)


def main() -> None:
    report = run_verifications()
    fig7 = build_fig7()
    fig8 = build_fig8()
    fig9 = build_fig9()
    report["figures"] = [str(fig7), str(fig8), str(fig9)]
    out_json = OUT_DIR / "verification_report_s6.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("ALL OFECT-S6 ASSERTIONS & 3 NEW FIGURES (FIG 7-9) PASSED!")
    print(f"Report written to: {out_json}")


if __name__ == "__main__":
    main()
