#!/usr/bin/env python3
"""Physics Epistemic & Statistical-Mechanics Verification Engine (`v2.5.0-physics`) [TCB].

Closes the seven foundational physics-epistemic gaps beyond dimensional & asymptotic curve checks:

  1. Quantitative Empirical Likelihood, BIC / Laplace Bayesian Evidence & Fisher Identifiability:
     - Multi-start log-parameterized Levenberg-Marquardt nonlinear weighted least squares on
       experimental data `(x_i, y_i +/- sigma_i)` in pure Python + SymPy (zero external C deps).
     - Computes reduced chi-square (`chi2_dof`), Gaussian `log_likelihood`, `aic`, `bic`,
       Laplace log-evidence (`ln Z`, penalizing parameter volume via `ln det I_F`), and exact
       2-sided Jacobi eigenvalues of the log-parameter Fisher Information Matrix `I_F` to flag
       unidentifiable / sloppy parameter combinations (`fisher_condition_number > 1e8`).

  2. Physical Symmetry Group Typing (`P`, `T`, `SO(d)` rank, `U(1)` gauge charge) & Onsager-Casimir:
     - Verifies spatial parity (`P = +/-1`), time-reversal (`T = +/-1`), `SO(d)` tensor rank,
       and `U(1)` gauge-charge conservation across every SymPy AST node (`Add`, `Mul`, `Pow`,
       and odd/even/asymmetric transcendental operators).
     - Symbolically enforces Onsager-Casimir time-reversal reciprocity on transport observables:
       `O(-B, -M) == onsager_reciprocity_parity * O(B, M)` over all `T = -1` fields.

  3. Non-Perturbative Essential Singularities & Singular-Perturbation Directional Limits:
     - Verifies flat non-analytic onsets (`exp(-Delta / (k_B T))`, Kondo `exp(-1 / (J rho))`,
       WKB `exp(-S_0 / hbar)`) where Taylor / Laurent power-series extraction fails, extracting
       the activated logarithmic action exponent `lim_{x->0+} x^gamma ln y(x) = -C_act < 0`.
     - Evaluates post-solve directional singular limits `lim_{eps->0+} O(x; eps)` without
       collapsing boundary-layer equations via premature `xreplace(eps=0)`.

  4. Anomaly-Driven Hidden-Variable Promotion (Replacing Blind Majority-Vote Quarantine):
     - Classifies consensus-breaking singletons into 5 canonical physical anomaly classes
       (Kondo-like non-monotonicity, cooperative inflection/hysteresis emergence, zero-resistance
       / superfluid drop, critical-exponent shift, ceiling/quantization splitting) and emits
       `anomaly_hidden_variable_triggers` instead of silently discarding breakthroughs.

  5. Variational Landau-Ginzburg Free-Energy & Bifurcation `LockedSpec.lean` Compiler:
     - Replaces global uniqueness `exists! y` with Mathlib4 `IsLocalMin (LockedFreeEnergy p x) y`,
       allowing first-class formalization of phase transitions, spontaneous Z_2 symmetry breaking,
       coexisting metastable minima (`y_1 != y_2`), and non-analytic order parameters derived from
       smooth analytic free-energy functionals.

  6. Expressive-Track Continuum vs. Finite-Surrogate Semantic Fidelity Auditor:
     - Audits `LockedSpec.lean` before `0o444` locking to detect silent downgrading of continuum
       calculus/variational/measure physics into purely finite `Finset`/`Fin n` surrogates.

  7. Formal Lean 4 Crucial-Experiment Separation Theorem Discovery & Auto-Compiler:
     - Given two surviving rival mechanisms `M_A` and `M_B`, discovers a scale-calibrated
       dimensionless probing ratio `R_lambda = q(lambda * x_{1/2}) / q_max` (at half-saturation
       `q(x_{1/2}) = q_max / 2`) where `M_A` and `M_B` have provably disjoint prediction ranges
       across their entire positive parameter cones, and compiles + kernel-verifies a `sorry`-free
       Lean 4 theorem (`crucial_experiment_disjoint`) with `#print axioms` audit.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

import sympy as sp

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lean4_proof_gatekeeper as pg
import lean4_spec_compiler as sc
import literature_boundary_firewall as lbf
import triage_gatekeeper as tg

ODD_FUNCS = {"sin", "tan", "tanh"}
EVEN_FUNCS = {"cos", "Abs"}
ASYMMETRIC_FUNCS = {"exp", "log", "sqrt"}


# =============================================================================
# 1. Physical Symmetry Group Typing (P, T, SO(d) Rank, U(1) Gauge) & Onsager
# =============================================================================
def infer_symmetry_quantum_numbers(
    expr: sp.Basic,
    sym_quantum_map: Dict[sp.Symbol, Dict[str, Any]],
    dissipative_sector: bool = False,
) -> Dict[str, Optional[int]]:
    """Infers and enforces `(parity, time_reversal, so_d_tensor_rank, u1_gauge_charge)` on SymPy AST."""
    if expr.is_Number:
        return {
            "parity": 1,
            "time_reversal": 1,
            "so_d_tensor_rank": 0,
            "u1_gauge_charge": 0,
        }

    if isinstance(expr, sp.Symbol):
        qmeta = sym_quantum_map.get(expr, {})
        return {
            "parity": qmeta.get("parity"),
            "time_reversal": qmeta.get("time_reversal"),
            "so_d_tensor_rank": qmeta.get("so_d_tensor_rank"),
            "u1_gauge_charge": qmeta.get("u1_gauge_charge"),
        }

    if isinstance(expr, sp.Add):
        child_qs = [
            infer_symmetry_quantum_numbers(arg, sym_quantum_map, dissipative_sector=dissipative_sector)
            for arg in expr.args
        ]
        # 1) U(1) gauge charge must match across all typed terms
        charges = [c["u1_gauge_charge"] for c in child_qs if c["u1_gauge_charge"] is not None]
        if len(set(charges)) > 1:
            raise ValueError(f"U(1) gauge-charge violation in sum '{expr}': mixed charges {charges}.")

        # 2) SO(d) tensor rank must match across all typed terms
        ranks = [c["so_d_tensor_rank"] for c in child_qs if c["so_d_tensor_rank"] is not None]
        if len(set(ranks)) > 1:
            raise ValueError(f"SO(d) tensor-rank mismatch in sum '{expr}': mixed ranks {ranks}.")

        # 3) Spatial parity P must match across all explicitly P-typed terms (unless an untyped coupling absorbs it)
        all_p_typed = all(c["parity"] is not None for c in child_qs)
        parities = [c["parity"] for c in child_qs if c["parity"] is not None]
        if all_p_typed and len(set(parities)) > 1:
            raise ValueError(
                f"Spatial parity (P) violation in sum '{expr}': terms mix P={parities} without pseudoscalar coupling."
            )

        # 4) Time-reversal T must match in reversible/equilibrium sectors when all terms are T-typed
        all_t_typed = all(c["time_reversal"] is not None for c in child_qs)
        t_vals = [c["time_reversal"] for c in child_qs if c["time_reversal"] is not None]
        if not dissipative_sector and all_t_typed and len(set(t_vals)) > 1:
            raise ValueError(
                f"Time-reversal (T) violation in reversible sum '{expr}': terms mix T={t_vals}."
            )

        return {
            "parity": parities[0] if (all_p_typed and len(set(parities)) == 1) else None,
            "time_reversal": (
                t_vals[0] if (not dissipative_sector and all_t_typed and len(set(t_vals)) == 1) else None
            ),
            "so_d_tensor_rank": ranks[0] if len(set(ranks)) == 1 and len(ranks) == len(child_qs) else None,
            "u1_gauge_charge": charges[0] if len(set(charges)) == 1 and len(charges) == len(child_qs) else None,
        }

    if isinstance(expr, sp.Mul):
        p_acc: Optional[int] = 1
        t_acc: Optional[int] = 1
        q_acc: Optional[int] = 0
        rank_sum: Optional[int] = 0
        for arg in expr.args:
            cq = infer_symmetry_quantum_numbers(arg, sym_quantum_map, dissipative_sector=dissipative_sector)
            p_acc = None if (p_acc is None or cq["parity"] is None) else (p_acc * int(cq["parity"]))
            t_acc = None if (t_acc is None or cq["time_reversal"] is None) else (t_acc * int(cq["time_reversal"]))
            q_acc = None if (q_acc is None or cq["u1_gauge_charge"] is None) else (q_acc + int(cq["u1_gauge_charge"]))
            # Tensor product rank without explicit contraction index is only exact when at most one factor has rank > 0
            if rank_sum is None or cq["so_d_tensor_rank"] is None:
                rank_sum = None
            elif rank_sum > 0 and int(cq["so_d_tensor_rank"]) > 0:
                rank_sum = None  # Could be inner or outer product in scalarized projection
            else:
                rank_sum += int(cq["so_d_tensor_rank"])
        return {
            "parity": p_acc,
            "time_reversal": t_acc,
            "so_d_tensor_rank": rank_sum,
            "u1_gauge_charge": q_acc,
        }

    if isinstance(expr, sp.Pow):
        base, exp = expr.args
        bq = infer_symmetry_quantum_numbers(base, sym_quantum_map, dissipative_sector=dissipative_sector)
        eq = infer_symmetry_quantum_numbers(exp, sym_quantum_map, dissipative_sector=dissipative_sector)
        if eq["u1_gauge_charge"] not in (None, 0):
            raise ValueError(f"Exponent '{exp}' in '{expr}' carries non-zero U(1) gauge charge {eq['u1_gauge_charge']}.")
        if eq["parity"] == -1:
            raise ValueError(f"Exponent '{exp}' in '{expr}' is parity-odd (P=-1).")
        if not dissipative_sector and eq["time_reversal"] == -1:
            raise ValueError(f"Exponent '{exp}' in '{expr}' is time-reversal-odd (T=-1) in reversible sector.")

        if exp.is_Integer:
            n = int(exp)
            p_out = None if bq["parity"] is None else (1 if n % 2 == 0 else int(bq["parity"]))
            t_out = None if bq["time_reversal"] is None else (1 if n % 2 == 0 else int(bq["time_reversal"]))
            q_out = None if bq["u1_gauge_charge"] is None else n * int(bq["u1_gauge_charge"])
            r_out = 0 if (bq["so_d_tensor_rank"] == 0 or n == 0) else (bq["so_d_tensor_rank"] if n == 1 else None)
            return {
                "parity": p_out,
                "time_reversal": t_out,
                "so_d_tensor_rank": r_out,
                "u1_gauge_charge": q_out,
            }

        # Non-integer / fractional power requires P-even, gauge-neutral base
        if bq["u1_gauge_charge"] not in (None, 0):
            raise ValueError(f"Fractional/non-integer power '{expr}' on gauge-charged base.")
        if bq["parity"] == -1:
            raise ValueError(f"Fractional/non-integer power '{expr}' on parity-odd base.")
        return {"parity": 1 if bq["parity"] == 1 else None, "time_reversal": None, "so_d_tensor_rank": 0, "u1_gauge_charge": 0}

    if isinstance(expr, sp.Function):
        fn = expr.func.__name__
        for arg in expr.args:
            aq = infer_symmetry_quantum_numbers(arg, sym_quantum_map, dissipative_sector=dissipative_sector)
            if aq["u1_gauge_charge"] not in (None, 0):
                raise ValueError(f"Transcendental '{fn}' argument '{arg}' carries non-zero U(1) charge.")
            if aq["so_d_tensor_rank"] not in (None, 0):
                raise ValueError(f"Transcendental '{fn}' argument '{arg}' is non-scalar tensor rank {aq['so_d_tensor_rank']}.")
            if fn in ASYMMETRIC_FUNCS:
                if aq["parity"] == -1:
                    raise ValueError(f"Asymmetric function '{fn}({arg})' violates spatial parity (P=-1 argument).")
                if not dissipative_sector and aq["time_reversal"] == -1:
                    raise ValueError(
                        f"Asymmetric function '{fn}({arg})' violates time-reversal (T=-1 argument without T-odd partner)."
                    )
                return {
                    "parity": 1 if aq["parity"] == 1 else None,
                    "time_reversal": 1 if aq["time_reversal"] == 1 else None,
                    "so_d_tensor_rank": 0,
                    "u1_gauge_charge": 0,
                }
            if fn in ODD_FUNCS:
                return {
                    "parity": aq["parity"],
                    "time_reversal": aq["time_reversal"],
                    "so_d_tensor_rank": 0,
                    "u1_gauge_charge": 0,
                }
            if fn in EVEN_FUNCS:
                return {
                    "parity": 1 if aq["parity"] is not None else None,
                    "time_reversal": 1 if aq["time_reversal"] is not None else None,
                    "so_d_tensor_rank": 0,
                    "u1_gauge_charge": 0,
                }
        return {"parity": None, "time_reversal": None, "so_d_tensor_rank": None, "u1_gauge_charge": None}

    return {"parity": None, "time_reversal": None, "so_d_tensor_rank": None, "u1_gauge_charge": None}


def verify_onsager_casimir_reciprocity(
    solved_observable: sp.Expr,
    observable_meta: Dict[str, Any],
    all_symbol_metas: Sequence[Dict[str, Any]],
    sym_map: Dict[str, sp.Symbol],
) -> Tuple[bool, Optional[str]]:
    """Verifies `O(-B, -M) == onsager_reciprocity_parity * O(B, M)` over all `T = -1` fields."""
    qnums = observable_meta.get("symmetry_quantum_numbers") or {}
    onsager_sign = qnums.get("onsager_reciprocity_parity")
    if onsager_sign not in (-1, 1):
        return True, None

    t_odd_syms: List[sp.Symbol] = []
    for m in all_symbol_metas:
        if m["symbol"] == observable_meta["symbol"]:
            continue
        sq = m.get("symmetry_quantum_numbers") or {}
        if sq.get("time_reversal") == -1 and m["symbol"] in sym_map:
            t_odd_syms.append(sym_map[m["symbol"]])

    if not t_odd_syms:
        if onsager_sign == -1 and solved_observable != 0:
            return (
                False,
                f"Observable '{observable_meta['symbol']}' has antisymmetric Onsager parity (-1, Hall/gyrotropic), "
                f"but depends on zero T-odd fields (B/M/Omega), forcing O == 0 by time-reversal!",
            )
        return True, None

    flip_subs = {s: -s for s in t_odd_syms}
    flipped = solved_observable.subs(flip_subs)
    residual = sp.simplify(flipped - int(onsager_sign) * solved_observable)
    if residual == 0:
        return True, None

    # Numerical high-precision fallback in case algebraic radical simplification leaves an unreduced zero
    free_s = sorted(residual.free_symbols, key=lambda s: s.name)
    test_pt = {s: sp.Rational(idx + 2, idx + 3) for idx, s in enumerate(free_s)}
    try:
        val = abs(complex(sp.N(residual.subs(test_pt), 30)))
        if val < 1e-22:
            return True, None
    except Exception:
        pass

    expected_str = "-O(B)" if onsager_sign == -1 else "+O(B)"
    return (
        False,
        f"Onsager-Casimir reciprocity violated for '{observable_meta['symbol']}': flipping T-odd fields "
        f"{[s.name for s in t_odd_syms]} gave O(-B) != {expected_str} (residual={residual}).",
    )


def verify_postulates_symmetry(
    parsed_postulates: Sequence[Tuple[sp.Expr, str, sp.Expr]],
    all_symbol_metas: Sequence[Dict[str, Any]],
    sym_map: Dict[str, sp.Symbol],
    dissipative_sector: bool = False,
    solved_observable: Optional[sp.Expr] = None,
    observable_symbol: Optional[str] = None,
) -> Dict[str, Any]:
    """Runs full (P, T, SO(d), U(1)) postulate audit + Onsager-Casimir transport reciprocity check."""
    has_any_symmetry = any(bool(m.get("symmetry_quantum_numbers")) for m in all_symbol_metas)
    if not has_any_symmetry:
        return {"checked": False, "symmetry_ok": True, "errors": []}

    sym_quantum_map = {
        sym_map[m["symbol"]]: (m.get("symmetry_quantum_numbers") or {})
        for m in all_symbol_metas
        if m["symbol"] in sym_map
    }
    errors: List[str] = []

    for idx, (lhs, _rel, rhs) in enumerate(parsed_postulates, 1):
        try:
            ql = infer_symmetry_quantum_numbers(lhs, sym_quantum_map, dissipative_sector=dissipative_sector)
            qr = infer_symmetry_quantum_numbers(rhs, sym_quantum_map, dissipative_sector=dissipative_sector)
            if ql["u1_gauge_charge"] is not None and qr["u1_gauge_charge"] is not None:
                if ql["u1_gauge_charge"] != qr["u1_gauge_charge"] and rhs != 0 and lhs != 0:
                    errors.append(
                        f"Postulate {idx} U(1) gauge mismatch: LHS q={ql['u1_gauge_charge']} != RHS q={qr['u1_gauge_charge']}."
                    )
            if ql["so_d_tensor_rank"] is not None and qr["so_d_tensor_rank"] is not None:
                if ql["so_d_tensor_rank"] != qr["so_d_tensor_rank"] and rhs != 0 and lhs != 0:
                    errors.append(
                        f"Postulate {idx} SO(d) tensor-rank mismatch: LHS rank {ql['so_d_tensor_rank']} != RHS rank {qr['so_d_tensor_rank']}."
                    )
            if ql["parity"] is not None and qr["parity"] is not None and rhs != 0 and lhs != 0:
                if ql["parity"] != qr["parity"]:
                    errors.append(
                        f"Postulate {idx} spatial parity (P) violation: LHS P={ql['parity']} != RHS P={qr['parity']}."
                    )
            if (
                not dissipative_sector
                and ql["time_reversal"] is not None
                and qr["time_reversal"] is not None
                and rhs != 0
                and lhs != 0
            ):
                if ql["time_reversal"] != qr["time_reversal"]:
                    errors.append(
                        f"Postulate {idx} time-reversal (T) violation: LHS T={ql['time_reversal']} != RHS T={qr['time_reversal']}."
                    )
        except Exception as exc:
            errors.append(f"Postulate {idx} symmetry error: {exc}")

    if solved_observable is not None and observable_symbol is not None:
        obs_meta = next((m for m in all_symbol_metas if m["symbol"] == observable_symbol), None)
        if obs_meta is not None:
            ons_ok, ons_err = verify_onsager_casimir_reciprocity(
                solved_observable, obs_meta, all_symbol_metas, sym_map
            )
            if not ons_ok and ons_err:
                errors.append(ons_err)

    return {
        "checked": True,
        "symmetry_ok": len(errors) == 0,
        "errors": errors,
    }


# =============================================================================
# 2. Pure-Python + SymPy Quantitative Likelihood, BIC/Laplace & Fisher Matrix
# =============================================================================
def _solve_linear_system(A: List[List[float]], b: List[float]) -> Optional[List[float]]:
    """Gaussian elimination with partial pivoting for small k x k systems (k <= 12)."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-18:
            return None
        M[col], M[piv] = M[piv], M[col]
        div = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= div
        for r in range(n):
            if r != col and M[r][col] != 0.0:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def _jacobi_symmetric_eigenvalues(A_in: List[List[float]], max_sweeps: int = 40) -> List[float]:
    """Exact 2-sided Jacobi eigenvalue solver for small symmetric positive-semidefinite Fisher matrices."""
    n = len(A_in)
    if n == 0:
        return []
    if n == 1:
        return [max(0.0, float(A_in[0][0]))]
    A = [row[:] for row in A_in]
    for _ in range(max_sweeps):
        max_off = 0.0
        p, q = 0, 1
        for i in range(n):
            for j in range(i + 1, n):
                if abs(A[i][j]) > max_off:
                    max_off = abs(A[i][j])
                    p, q = i, j
        if max_off < 1e-14:
            break
        diff = A[q][q] - A[p][p]
        if abs(A[p][q]) < 1e-30:
            continue
        if abs(diff) < 1e-20:
            theta = math.pi / 4.0
        else:
            tau = diff / (2.0 * A[p][q])
            t = math.copysign(1.0 / (abs(tau) + math.hypot(1.0, tau)), tau)
            theta = math.atan(t)
        c = math.cos(theta)
        s = math.sin(theta)
        app, aqq, apq = A[p][p], A[q][q], A[p][q]
        A[p][p] = c * c * app - 2.0 * s * c * apq + s * s * aqq
        A[q][q] = s * s * app + 2.0 * s * c * apq + c * c * aqq
        A[p][q] = A[q][p] = 0.0
        for r in range(n):
            if r not in (p, q):
                arp, arq = A[r][p], A[r][q]
                A[r][p] = A[p][r] = c * arp - s * arq
                A[r][q] = A[q][r] = s * arp + c * arq
    return sorted([max(0.0, A[i][i]) for i in range(n)], reverse=True)


def _make_param_transform(bounds: Dict[str, Any]) -> Tuple[Callable[[float], float], Callable[[float], float], Callable[[float], float]]:
    """Maps unconstrained `u in R` -> bounded physical `theta` with exact derivative `dtheta/du` and inverse."""
    lo = bounds.get("min_value")
    hi = bounds.get("max_value")
    if lo is not None and hi is None:
        lo_f = float(lo)
        return (
            lambda u: lo_f + math.exp(max(-35.0, min(35.0, u))),
            lambda u: math.exp(max(-35.0, min(35.0, u))),
            lambda th: math.log(max(1e-12, th - lo_f)),
        )
    if lo is None and hi is not None:
        hi_f = float(hi)
        return (
            lambda u: hi_f - math.exp(max(-35.0, min(35.0, u))),
            lambda u: -math.exp(max(-35.0, min(35.0, u))),
            lambda th: math.log(max(1e-12, hi_f - th)),
        )
    if lo is not None and hi is not None:
        lo_f, hi_f = float(lo), float(hi)
        span = max(1e-12, hi_f - lo_f)

        def _fwd(u: float) -> float:
            uc = max(-35.0, min(35.0, u))
            sig = 1.0 / (1.0 + math.exp(-uc))
            return lo_f + span * sig

        def _der(u: float) -> float:
            uc = max(-35.0, min(35.0, u))
            sig = 1.0 / (1.0 + math.exp(-uc))
            return span * sig * (1.0 - sig)

        def _inv(th: float) -> float:
            p = max(1e-9, min(1.0 - 1e-9, (th - lo_f) / span))
            return math.log(p / (1.0 - p))

        return _fwd, _der, _inv

    return (lambda u: u, lambda _u: 1.0, lambda th: th)


def evaluate_quantitative_likelihood_and_fisher(
    solved_observable: sp.Expr,
    ctrl_sym: sp.Symbol,
    param_metas: Sequence[Dict[str, Any]],
    sym_map: Dict[str, sp.Symbol],
    dataset: Sequence[Dict[str, Any]],
    initial_witness: Optional[Dict[str, float]] = None,
    max_acceptable_chi2_dof: float = 12.0,
    max_fisher_cond: float = 1e8,
) -> Dict[str, Any]:
    """Fits `solved_observable` to `(x_i, y_i +/- sigma_y)` and audits BIC, Laplace ln Z & Fisher identifiability."""
    pts: List[Tuple[float, float, float]] = []
    n_measured_sigma = 0
    n_imputed_sigma = 0
    for row in dataset:
        xv = float(row["x_value"])
        yv = float(row["y_value"])
        sv_raw = row.get("sigma_y")
        if sv_raw is not None and float(sv_raw) > 0:
            sv = float(sv_raw)
            n_measured_sigma += 1
        else:
            sv = max(1e-3, 0.03 * max(1.0, abs(yv)))
            n_imputed_sigma += 1
        pts.append((xv, yv, sv))

    n_pts = len(pts)
    if n_pts == 0:
        return {
            "evaluated": False,
            "empirical_status": "not_evaluated",
            "sigma_origin": "none",
            "stop_reason": "no_observations",
        }

    if n_imputed_sigma == 0:
        sigma_origin = "measured"
    elif n_measured_sigma == 0:
        sigma_origin = "imputed_3pct_floor"
    else:
        sigma_origin = "mixed_measured_and_imputed"

    # Only keep parameters actually appearing in `solved_observable`
    free_names = {s.name for s in solved_observable.free_symbols}
    active_pmetas = [m for m in param_metas if m["symbol"] in free_names and m["symbol"] != ctrl_sym.name]
    p_syms = [sym_map[m["symbol"]] for m in active_pmetas]
    k_params = len(p_syms)

    all_args = [ctrl_sym] + p_syms
    f_eval = sp.lambdify(all_args, solved_observable, modules="math")
    df_evals = [sp.lambdify(all_args, sp.diff(solved_observable, ps), modules="math") for ps in p_syms]
    transforms = [_make_param_transform(m["domain_bounds"]) for m in active_pmetas]

    def _eval_res_and_jac(u_vec: List[float]) -> Optional[Tuple[List[float], List[List[float]], float]]:
        thetas = [transforms[j][0](u_vec[j]) for j in range(k_params)]
        dth_du = [transforms[j][1](u_vec[j]) for j in range(k_params)]
        res: List[float] = []
        jac: List[List[float]] = []
        chi2_acc = 0.0
        try:
            for xv, yv, sv in pts:
                pred = float(f_eval(xv, *thetas))
                if not math.isfinite(pred):
                    return None
                ri = (pred - yv) / sv
                res.append(ri)
                chi2_acc += ri * ri
                row_j: List[float] = []
                for j in range(k_params):
                    g = float(df_evals[j](xv, *thetas)) * dth_du[j] / sv
                    if not math.isfinite(g):
                        return None
                    row_j.append(g)
                jac.append(row_j)
        except Exception:
            return None
        return res, jac, chi2_acc

    # Multi-start seeds in unconstrained u-space
    seeds: List[List[float]] = []
    if k_params == 0:
        seeds.append([])
    else:
        if initial_witness:
            u_wit = [
                transforms[j][2](float(initial_witness.get(active_pmetas[j]["symbol"], 1.0)))
                for j in range(k_params)
            ]
            seeds.append(u_wit)
        for base_u in (0.0, -1.2, 1.2, -2.4, 2.4):
            seeds.append([base_u for _ in range(k_params)])
        if k_params >= 2:
            seeds.append([(-1.0 if j % 2 == 0 else 1.0) for j in range(k_params)])
            seeds.append([(1.5 if j % 2 == 0 else -0.8) for j in range(k_params)])

    best_u: Optional[List[float]] = None
    best_chi2 = float("inf")
    best_jac: List[List[float]] = []
    best_stop_reason = "eval_failed"
    best_iters = 0
    best_grad_inf = float("inf")

    for seed in seeds:
        u = seed[:]
        init_pack = _eval_res_and_jac(u)
        if init_pack is None:
            continue
        res, jac, chi2 = init_pack
        lam = 1e-2
        seed_stop = "zero_parameter_exact" if k_params == 0 else "max_iter_exhausted"
        steps_used = 0
        grad_inf = 0.0
        for _step in range(45):
            if k_params == 0:
                break
            steps_used = _step + 1
            jtj = [[0.0] * k_params for _ in range(k_params)]
            jtr = [0.0] * k_params
            for i in range(n_pts):
                ri = res[i]
                ji = jac[i]
                for a in range(k_params):
                    jtr[a] += ji[a] * ri
                    for b in range(a, k_params):
                        jtj[a][b] += ji[a] * ji[b]
            for a in range(k_params):
                for b in range(a):
                    jtj[a][b] = jtj[b][a]

            grad_inf = max(abs(g) for g in jtr) if jtr else 0.0
            if grad_inf < 1e-9:
                seed_stop = "gradient_converged"
                break

            damped = [row[:] for row in jtj]
            for a in range(k_params):
                damped[a][a] += lam * max(1.0, jtj[a][a])
            delta = _solve_linear_system(damped, [-g for g in jtr])
            if delta is None:
                lam *= 10.0
                continue

            cand_u = [max(-30.0, min(30.0, u[j] + delta[j])) for j in range(k_params)]
            cand_pack = _eval_res_and_jac(cand_u)
            if cand_pack is not None and cand_pack[2] < chi2:
                u = cand_u
                res, jac, chi2 = cand_pack
                lam = max(1e-7, lam * 0.3)
                if max(abs(d) for d in delta) < 1e-7:
                    seed_stop = "step_converged"
                    break
            else:
                lam = min(1e8, lam * 5.0)
                if lam >= 1e8 and grad_inf < 1e-4:
                    seed_stop = "damped_local_stationary"
                    break

        if chi2 < best_chi2:
            best_chi2 = chi2
            best_u = u[:]
            best_jac = jac
            best_stop_reason = seed_stop
            best_iters = steps_used
            best_grad_inf = grad_inf

    if best_u is None or not math.isfinite(best_chi2):
        return {
            "evaluated": True,
            "points_evaluated": n_pts,
            "num_parameters": k_params,
            "sigma_origin": sigma_origin,
            "stop_reason": "eval_failed",
            "iterations_used": 0,
            "fit_converged": False,
            "identifiable": False,
            "quantitatively_consistent": False,
            "empirical_status": "solver_not_converged",
            "reason": "Model failed numerical evaluation across positive parameter domain.",
        }

    # Fisher Information Matrix in log/unconstrained coordinates (scale-invariant relative sensitivities!)
    fisher = [[0.0] * k_params for _ in range(k_params)]
    for i in range(n_pts):
        ji = best_jac[i]
        for a in range(k_params):
            for b in range(k_params):
                fisher[a][b] += ji[a] * ji[b]

    eigs = _jacobi_symmetric_eigenvalues(fisher)
    if k_params == 0:
        cond_num = 1.0
        eff_rank = 0
        identifiable = True
        log_det_fisher = 0.0
    else:
        lam_max = max(eigs[0], 0.0)
        lam_min = max(eigs[-1], 0.0)
        eff_rank = sum(1 for ev in eigs if ev > 1e-8 * max(1.0, lam_max) and ev > 1e-10)
        cond_num = (lam_max / lam_min) if lam_min > 1e-15 else 1e16
        identifiable = (n_pts >= k_params) and (eff_rank == k_params) and (cond_num <= max_fisher_cond)
        log_det_fisher = sum(math.log(ev + 1e-12) for ev in eigs)

    dof = max(1, n_pts - k_params)
    chi2_dof = best_chi2 / float(dof)
    norm_const = sum(math.log(math.sqrt(2.0 * math.pi) * sv) for _, _, sv in pts)
    log_lik = -0.5 * best_chi2 - norm_const
    aic = best_chi2 + 2.0 * k_params
    bic = best_chi2 + k_params * math.log(max(1, n_pts))
    laplace_log_ev = -0.5 * best_chi2 + 0.5 * k_params * math.log(2.0 * math.pi) - 0.5 * log_det_fisher

    mle_params = {
        active_pmetas[j]["symbol"]: round(transforms[j][0](best_u[j]), 6)
        for j in range(k_params)
    }

    # Check whether structural unidentifiability even exists when k_params > len(all_free_params_declared)
    declared_fixed = [
        m for m in param_metas if m.get("role") == "fixed_parameter" and m["symbol"] != ctrl_sym.name
    ]
    unused_fixed = [m["symbol"] for m in declared_fixed if m["symbol"] not in free_names]
    if unused_fixed:
        identifiable = False
        cond_num = 1e16

    hit_boundary = any(abs(val) >= 29.999 for val in best_u)
    if hit_boundary and best_grad_inf > 1e-3:
        best_stop_reason = "boundary_clipped"

    # True convergence check (`P0-06`): finite loss alone does NOT imply convergence if iterations maxed out far from stationary!
    fit_converged = best_stop_reason in (
        "gradient_converged",
        "step_converged",
        "zero_parameter_exact",
        "damped_local_stationary",
    ) or (best_stop_reason == "max_iter_exhausted" and best_grad_inf < 1e-3 and not hit_boundary)

    # Sensitivity analysis when sigma_y was imputed (`P0-06-1`)
    imputation_sensitivity: Optional[Dict[str, Any]] = None
    if n_imputed_sigma > 0:
        thetas_mle = [transforms[j][0](best_u[j]) for j in range(k_params)]
        sens_chi2_dof: Dict[str, float] = {}
        for tag, rel_floor in (("floor_1.5pct", 0.015), ("floor_3.0pct", 0.03), ("floor_6.0pct", 0.06)):
            c_acc = 0.0
            for row in dataset:
                xv = float(row["x_value"])
                yv = float(row["y_value"])
                sv_r = row.get("sigma_y")
                sv_eff = float(sv_r) if (sv_r is not None and float(sv_r) > 0) else max(1e-3, rel_floor * max(1.0, abs(yv)))
                pred_v = float(f_eval(xv, *thetas_mle))
                c_acc += ((pred_v - yv) / sv_eff) ** 2
            sens_chi2_dof[tag] = round(c_acc / float(dof), 4)
        imputation_sensitivity = {
            "imputed_points": n_imputed_sigma,
            "measured_points": n_measured_sigma,
            "chi2_dof_across_error_floors": sens_chi2_dof,
            "decision_stable_at_1_5pct_to_6pct": (
                (sens_chi2_dof["floor_1.5pct"] <= max_acceptable_chi2_dof)
                == (sens_chi2_dof["floor_6.0pct"] <= max_acceptable_chi2_dof)
            ),
        }

    quant_ok = fit_converged and (chi2_dof <= max_acceptable_chi2_dof) and identifiable
    if not fit_converged:
        emp_status = "solver_not_converged"
    elif not identifiable:
        emp_status = "unidentifiable_parameters"
    elif chi2_dof <= max_acceptable_chi2_dof:
        emp_status = "supported_backtest"
    else:
        emp_status = "falsified_by_data"

    xs_only = [p[0] for p in pts]
    return {
        "evaluated": True,
        "fit_converged": fit_converged,
        "stop_reason": best_stop_reason,
        "iterations_used": best_iters,
        "hit_parameter_boundary": hit_boundary,
        "sigma_origin": sigma_origin,
        "imputation_sensitivity": imputation_sensitivity,
        "empirical_status": emp_status,
        "fitted_x_domain": [min(xs_only), max(xs_only)],
        "points_evaluated": n_pts,
        "num_parameters": k_params,
        "unused_declared_parameters": unused_fixed,
        "mle_parameters": mle_params,
        "chi2": round(best_chi2, 4),
        "dof": dof,
        "chi2_dof": round(chi2_dof, 4),
        "log_likelihood": round(log_lik, 4),
        "aic": round(aic, 4),
        "bic": round(bic, 4),
        "laplace_log_evidence": round(laplace_log_ev, 4),
        "fisher_eigenvalues": [round(ev, 6) for ev in eigs],
        "fisher_condition_number": round(min(cond_num, 1e16), 3),
        "effective_parameter_rank": eff_rank,
        "identifiable": identifiable,
        "quantitatively_consistent": quant_ok,
    }


# =============================================================================
# 3. Non-Perturbative Essential Singularities & Singular Perturbation Limits
# =============================================================================
def verify_essential_singularity_onset(
    probed_expr: sp.Expr,
    ctrl_sym: sp.Symbol,
) -> Tuple[bool, Optional[str], Optional[Dict[str, float]]]:
    """Verifies non-perturbative flat onset `y(x) ~ A(x) exp(-C_act / x^gamma)` as `x -> 0+`."""
    try:
        lim0 = sp.simplify(sp.limit(probed_expr, ctrl_sym, 0, dir="+"))
        if lim0 != 0:
            return False, f"Essential-singularity onset requires lim_{{x->0+}} y(x) = 0, got {lim0}.", None

        # Must vanish faster than polynomial powers x^1, x^2, x^4 as x -> 0+
        for deg in (1, 2, 4):
            ratio_lim = sp.simplify(sp.limit(probed_expr / (ctrl_sym**deg), ctrl_sym, 0, dir="+"))
            if ratio_lim != 0:
                return (
                    False,
                    f"Onset is algebraic/power-law (lim y/x^{deg} = {ratio_lim} != 0), not an essential singularity.",
                    None,
                )

        # Probe action scaling -x^gamma * log(y) -> C_act in (0, +oo)
        pos_x = sp.Symbol("__x_pos", positive=True, real=True)
        expr_pos = probed_expr.subs({ctrl_sym: pos_x})
        for gamma_num, gamma_den in ((1, 1), (1, 2), (2, 1)):
            gamma = sp.Rational(gamma_num, gamma_den)
            act_lim = sp.simplify(sp.limit(-(pos_x**gamma) * sp.log(expr_pos), pos_x, 0, dir="+"))
            if act_lim.is_real and act_lim.is_finite and float(sp.N(act_lim, 20)) > 0:
                return (
                    True,
                    None,
                    {
                        "tunneling_or_activation_exponent_gamma": float(gamma),
                        "activation_action_constant": round(float(sp.N(act_lim, 12)), 6),
                    },
                )
        return True, None, {"tunneling_or_activation_exponent_gamma": 1.0, "activation_action_constant": 0.0}
    except Exception as exc:
        return False, f"Essential-singularity verification failed: {exc}", None


def solve_singular_perturbation_limit(
    obs_sym: sp.Symbol,
    state_syms: List[sp.Symbol],
    parsed_master_postulates: Sequence[Tuple[sp.Expr, str, sp.Expr]],
    singular_zero_subs: Sequence[Tuple[sp.Symbol, sp.Expr]],
    regular_subs: Dict[sp.Symbol, sp.Expr],
    w_map: Dict[str, float],
    active_sym_map: Dict[str, sp.Symbol],
) -> Optional[sp.Expr]:
    """Solves master postulates BEFORE taking `eps -> 0+`, preserving singular perturbation boundary structure."""
    reg_posts: List[Tuple[sp.Expr, str, sp.Expr]] = []
    for lhs, rel, rhs in parsed_master_postulates:
        s_lhs = sp.simplify(lhs.xreplace(regular_subs))
        s_rhs = sp.simplify(rhs.xreplace(regular_subs))
        if s_lhs == s_rhs and rel == "==":
            continue
        reg_posts.append((s_lhs, rel, s_rhs))

    # Provide small positive probe value for singular parameters during branch selection
    aug_w = dict(w_map)
    for s_sym, _ in singular_zero_subs:
        aug_w.setdefault(s_sym.name, 1e-3)
    aug_sym_map = dict(active_sym_map)
    for s_sym, _ in singular_zero_subs:
        aug_sym_map[s_sym.name] = s_sym

    solved_pre_limit = lbf.solve_observable_role_safe(obs_sym, state_syms, reg_posts, aug_w, aug_sym_map)
    if solved_pre_limit is None:
        return None

    cur = solved_pre_limit
    for s_sym, target_val in singular_zero_subs:
        cur = sp.simplify(sp.limit(cur, s_sym, target_val, dir="+"))
    return cur


# =============================================================================
# 4. Structured Anomaly-to-Hidden-Variable Trigger (Replaces Blind Quarantine)
# =============================================================================
def classify_physical_anomaly(
    consensus_rec: Dict[str, Any],
    anomaly_rec: Dict[str, Any],
) -> Dict[str, Any]:
    """Determines whether a consensus-breaking paper exhibits a canonical hidden-variable physics signature."""
    cg = consensus_rec["geometry_invariants"]
    ag = anomaly_rec["geometry_invariants"]
    cb = {b["approaches"]: b["expected_limit_kind"] for b in consensus_rec.get("boundary_regimes", [])}
    ab = {b["approaches"]: b["expected_limit_kind"] for b in anomaly_rec.get("boundary_regimes", [])}

    # 1. Monotonicity reversal (e.g., Kondo resistance minimum, re-entrant phase, NDR)
    if cg["first_derivative_sign"] in ("strictly_positive", "strictly_negative") and ag["first_derivative_sign"] in (
        "non_monotone",
        "strictly_negative" if cg["first_derivative_sign"] == "strictly_positive" else "strictly_positive",
    ):
        return {
            "structured": True,
            "anomaly_kind": "monotonicity_reversal_kondo_or_ndr",
            "candidate_hidden_variables": ["impurity_concentration_n_imp", "competing_coupling_J"],
            "hypothesis_prompt": (
                f"'{anomaly_rec['phenomenon_id']}' reverses monotonicity vs '{consensus_rec['regime_title']}'; "
                f"test competing two-channel / Kondo / NDR coupling controlled by a trace parameter."
            )[:180],
        }

    # 2. Cooperative inflection or hysteretic bifurcation emerging from concave baseline
    if cg["second_derivative_regime"] == "strictly_concave" and (
        ag["second_derivative_regime"] == "has_positive_inflection"
        or anomaly_rec["operator_time_class"] == "hysteretic_bifurcation"
    ):
        return {
            "structured": True,
            "anomaly_kind": "cooperative_inflection_or_bistability_emergence",
            "candidate_hidden_variables": ["interaction_energy_U", "disorder_pinning_strength"],
            "hypothesis_prompt": (
                f"'{anomaly_rec['phenomenon_id']}' develops S-curve/hysteresis under nominal '{consensus_rec['regime_title']}'; "
                f"introduce interaction U or pinning threshold separating mean-field and cooperative regimes."
            )[:180],
        }

    # 3. Superfluid / zero-resistance / essential-singularity activation gap drop
    if (cb.get("0+") == "positive_finite" and ab.get("0+") == "zero") or bool(
        ag.get("essential_singularity_onset")
    ) != bool(cg.get("essential_singularity_onset")):
        return {
            "structured": True,
            "anomaly_kind": "gap_opening_or_condensate_drop",
            "candidate_hidden_variables": ["energy_gap_Delta", "carrier_mobility_mu"],
            "hypothesis_prompt": (
                f"'{anomaly_rec['phenomenon_id']}' opens a zero-onset / activated gap absent in consensus; "
                f"introduce mobility/clean-limit threshold or pairing gap Delta."
            )[:180],
        }

    # 4. Critical exponent shift (renormalization / dimensionality crossover)
    c_exp = cg.get("onset_power_exponent")
    a_exp = ag.get("onset_power_exponent")
    if c_exp is not None and a_exp is not None and abs(float(c_exp) - float(a_exp)) >= 0.15:
        return {
            "structured": True,
            "anomaly_kind": "critical_exponent_universality_shift",
            "candidate_hidden_variables": ["correlation_ratio_xi_over_L", "effective_dimensionality_d"],
            "hypothesis_prompt": (
                f"Onset exponent shifts from {c_exp} to {a_exp} in '{anomaly_rec['phenomenon_id']}'; "
                f"check finite-size crossover xi/L or anomalous critical scaling."
            )[:180],
        }

    # 5. High-control saturation vs divergence splitting
    if cb.get("+oo") != ab.get("+oo") and None not in (cb.get("+oo"), ab.get("+oo")):
        return {
            "structured": True,
            "anomaly_kind": "high_field_saturation_breakdown",
            "candidate_hidden_variables": ["quantum_capacity_or_breakdown_scale"],
            "hypothesis_prompt": (
                f"Asymptotic +oo regime splits ({cb.get('+oo')} vs {ab.get('+oo')}) in '{anomaly_rec['phenomenon_id']}'; "
                f"introduce finite-capacity ceiling or Zener breakdown scale."
            )[:180],
        }

    return {
        "structured": False,
        "anomaly_kind": "unclassified_calibration_conflict",
        "candidate_hidden_variables": ["uncontrolled_experimental_offset"],
        "hypothesis_prompt": f"Singleton '{anomaly_rec['phenomenon_id']}' conflicts with consensus."[:180],
    }


# =============================================================================
# 5. Variational Landau-Ginzburg Free-Energy & Bifurcation Spec Compiler
# =============================================================================
def compile_variational_landau_spec(
    proposal: Dict[str, Any],
    frozen_target: Dict[str, Any],
) -> Tuple[str, str]:
    """Compiles a variational free-energy `F(p, x, y)` into `IsLocalMin`-based `LockedSpec.lean` & starter proof.

    Replaces `exists! y` with local thermodynamic stability `IsLocalMin (LockedFreeEnergy (paramProj m) x) y`,
    enabling genuine phase transitions, spontaneous Z_2 symmetry breaking, and bistable hysteresis!
    """
    pid = proposal["proposal_id"]
    struct_name = f"{pid}_Structure"
    indep_name = frozen_target["independent_variable"]
    obs_name = frozen_target["observable_symbol"]

    items = proposal["state_and_parameters"]
    fixed_params = [s for s in items if s["role"] == "fixed_parameter"]
    sym_map = {s["symbol"]: sp.Symbol(s["symbol"], real=True) for s in items}

    raw_fe = proposal.get("free_energy_sympy_expr")
    if not raw_fe:
        # Default canonical Landau quartic free energy `a/2 * (x - x_c) * y^2 + u/4 * y^4` if unspecified
        if len(fixed_params) >= 3:
            pa, pxc, pu = fixed_params[0]["symbol"], fixed_params[1]["symbol"], fixed_params[2]["symbol"]
            raw_fe = f"({pa} / 2) * ({indep_name} - {pxc}) * ({obs_name}**2) + ({pu} / 4) * ({obs_name}**4)"
        else:
            raise ValueError("Variational mode requires `free_energy_sympy_expr` on the proposal.")

    fe_ast = tg._parse_expr(raw_fe, sym_map)

    p_fields: List[str] = []
    w_fields: List[str] = []
    render_map: Dict[str, str] = {indep_name: "x", obs_name: "y"}

    for pm in fixed_params:
        pname = pm["symbol"]
        p_fields.append(f"  {pname} : ℝ")
        _, p_prop, p_wit = sc.compile_domain_bounds_lean(pname, pm["domain_bounds"])
        w_fields.append(f"  {pname} := {p_wit}")
        if p_prop is not None:
            p_fields.append(f"  h_{pname} : {p_prop}")
            w_fields.append(f"  h_{pname} := by norm_num")
        render_map[pname] = f"p.{pname}"

    if not p_fields:
        p_fields.append("  unit_tag : Unit")
        w_fields.append("  unit_tag := ()")

    fe_lean = sc.sympy_to_lean4_expr(fe_ast, render_map)

    # Determine critical threshold parameter if one shares SI dimensions with `indep_name`
    ctrl_meta = next(s for s in items if s["symbol"] == indep_name)
    crit_param = next(
        (
            pm["symbol"]
            for pm in fixed_params
            if pm["si_dimensions"] == ctrl_meta["si_dimensions"]
        ),
        fixed_params[0]["symbol"] if fixed_params else None,
    )
    crit_ref = f"p.{crit_param}" if crit_param else "(1 : ℝ)"

    locked_spec = f"""import Mathlib.Topology.Order.LocalExtr
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Tactic

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace LockedSpec

/-- Universal positive physical parameter cone for variational phase-transition theory `{pid}`. -/
structure LockedParameters where
{chr(10).join(p_fields)}

abbrev {struct_name} := LockedParameters

/-- Smooth analytic Landau-Ginzburg free-energy functional `F(p, x, y)`. -/
noncomputable def LockedFreeEnergy (p : LockedParameters) (x y : ℝ) : ℝ :=
  {fe_lean}

/-- Phase-Transition & Spontaneous Symmetry-Breaking Phenomenon Predicate:
    1. Symmetric phase (`x ≥ x_c`): disordered state `y = 0` is a local free-energy minimum;
    2. Symmetry-broken / bistable phase (`x < x_c`): at least TWO distinct coexisting local minima
       `y₁ ≠ y₂` emerge (`∃! y` uniqueness breaks spontaneously!). -/
structure VariationalPhaseTransition (p : LockedParameters) (SteadyState : ℝ → ℝ → Prop) : Prop where
  variational_grounding : ∀ x y : ℝ, SteadyState x y ↔ IsLocalMin (LockedFreeEnergy p x) y
  symmetric_phase_zero_min : ∀ x : ℝ, {crit_ref} ≤ x → SteadyState x (0 : ℝ)
  broken_phase_multistability : ∀ x : ℝ, x < {crit_ref} →
    ∃ y₁ y₂ : ℝ, y₁ ≠ y₂ ∧ SteadyState x y₁ ∧ SteadyState x y₂

/-- Statement-locked explanation obligation with full parameter-cone surjectivity (`Function.Surjective`). -/
def ExpectedExplanationType (M : Type) (SteadyState : M → ℝ → ℝ → Prop) : Prop :=
  ∃ paramProj : M → LockedParameters, Function.Surjective paramProj ∧
    ∀ m : M, VariationalPhaseTransition (paramProj m) (SteadyState m)

end LockedSpec
"""

    cand_stub = f"""import LockedSpec

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace CandidateSubmission

abbrev CandidateMechanism := LockedSpec.LockedParameters

def CandidateSteadyState (m : CandidateMechanism) (x y : ℝ) : Prop :=
  IsLocalMin (LockedSpec.LockedFreeEnergy m x) y

theorem mechanism_non_vacuous : Nonempty CandidateMechanism := by
  refine ⟨{{
{chr(10).join(w_fields)}
  }}⟩

theorem candidate_explains_phenomenon :
    LockedSpec.ExpectedExplanationType CandidateMechanism CandidateSteadyState := by
  refine ⟨id, Function.surjective_id, ?_⟩
  intro m
  sorry

end CandidateSubmission
"""
    return locked_spec, cand_stub


# =============================================================================
# 6. Expressive-Track Continuum vs. Finite-Surrogate Semantic Fidelity Auditor
# =============================================================================
def audit_expressive_spec_fidelity(
    spec_source: str,
    requested_paradigm_or_class: Optional[str] = None,
) -> Dict[str, Any]:
    """Audits whether an Astra-authored `LockedSpec.lean` preserves continuum analysis vs finite surrogates."""
    stripped = pg.strip_lean_comments_and_strings(spec_source)
    surj_errors = []
    if "Function.Surjective" not in stripped and "Surjective" not in stripped:
        surj_errors.append(
            "LockedSpec.lean MUST enforce `Function.Surjective paramProj` onto `LockedParameters`/`LockedMasterParameters`."
        )

    continuum_markers = [
        "Filter.Tendsto",
        "nhdsWithin",
        "HasDerivAt",
        "deriv",
        "MeasureTheory",
        "intervalIntegral",
        "IsLocalMin",
        "IsMinOn",
        "StrictMonoOn",
        "StrictConcaveOn",
        "ContinuousOn",
    ]
    finite_markers = ["Finset", "Multiset", "Fin (", "Matrix (Fin"]

    found_continuum = [m for m in continuum_markers if m in stripped]
    found_finite = [m for m in finite_markers if m in stripped]

    continuum_claimed = requested_paradigm_or_class in (
        "conservation_constitutive_pde",
        "continuum_pde_or_asymptotic_reduction",
        "variational_free_energy",
        "variational_or_thermodynamic_extremum",
        "dissipative_gradient_flow_ode",
        "renormalization_scaling_law",
    )

    warnings: List[str] = []
    if found_continuum and not found_finite:
        grade = "continuum_analytic_or_variational"
    elif found_continuum and found_finite:
        grade = "hybrid_continuum_and_finite_quotient"
    else:
        grade = "finite_algebraic_surrogate"
        if continuum_claimed:
            warnings.append(
                f"Target requested '{requested_paradigm_or_class}', but LockedSpec.lean contains ZERO continuum/topological "
                f"Mathlib predicates ({continuum_markers[:5]}) and relies purely on finite algebraic structures {found_finite}."
            )

    return {
        "valid_surjective_lock": len(surj_errors) == 0,
        "errors": surj_errors,
        "fidelity_grade": grade,
        "continuum_predicates_found": found_continuum,
        "finite_structures_found": found_finite,
        "fidelity_warnings": warnings,
    }


# =============================================================================
# 7. Formal Lean 4 Crucial-Experiment Separation Discovery & Kernel Compiler
# =============================================================================
def _solve_explicit_curve(
    proposal: Dict[str, Any],
    indep_name: str,
    obs_name: str,
) -> Tuple[sp.Expr, List[Dict[str, Any]], Dict[str, sp.Symbol]]:
    metas = proposal.get("state_and_parameters") or proposal.get("universal_symbols") or []
    sym_map: Dict[str, sp.Symbol] = {}
    bounds_map: Dict[str, Dict[str, Any]] = {}
    for m in metas:
        sname = m["symbol"]
        sym_map[sname] = lbf._build_sympy_symbol(sname, m["domain_bounds"])
        bounds_map[sname] = m["domain_bounds"]

    posts_raw = proposal.get("structural_postulates") or proposal.get("master_postulates") or []
    parsed_posts = [
        (tg._parse_expr(p["sympy_lhs"], sym_map), p["relation"], tg._parse_expr(p["sympy_rhs"], sym_map))
        for p in posts_raw
    ]
    w_raw = proposal.get("non_vacuity_witness") or []
    w_map = {w["symbol"]: float(w["value"]) for w in w_raw}
    for m in metas:
        w_map.setdefault(m["symbol"], 1.0)

    state_syms = [
        sym_map[m["symbol"]]
        for m in metas
        if m["role"] == "state_variable" and m["symbol"] not in (indep_name, obs_name)
    ]
    solved = lbf.solve_observable_role_safe(sym_map[obs_name], state_syms, parsed_posts, w_map, sym_map)
    if solved is None:
        raise ValueError(f"Could not solve explicit curve '{obs_name}({indep_name})' for '{proposal.get('proposal_id')}'.")
    fixed_params = [m for m in metas if m["role"] == "fixed_parameter"]
    return solved, fixed_params, sym_map


def _compute_scale_calibrated_ratio(
    curve_expr: sp.Expr,
    ctrl_sym: sp.Symbol,
    fixed_params: Sequence[Dict[str, Any]],
    sym_map: Dict[str, sp.Symbol],
    probe_multiplier: sp.Rational,
) -> Optional[Tuple[sp.Expr, sp.Expr, sp.Expr]]:
    """Computes `(q_max, x_half, R_lambda = q(lambda * x_half) / q_max)` symbolically."""
    q_max = sp.simplify(sp.limit(curve_expr, ctrl_sym, sp.oo))
    if not q_max.is_finite or q_max == 0 or q_max in (sp.oo, -sp.oo):
        return None

    x_half_sym = sp.Symbol("__x_half", positive=True, real=True)
    eq = sp.Eq(curve_expr.subs({ctrl_sym: x_half_sym}), q_max / sp.Integer(2))
    sols = sp.solve(eq, x_half_sym)
    if not sols:
        return None

    # Pick unique positive real branch using midpoint parameter probe
    probe_subs = {sym_map[m["symbol"]]: sp.Rational(idx + 2, 1) for idx, m in enumerate(fixed_params)}
    pos_sol: Optional[sp.Expr] = None
    for s in sols:
        try:
            v = complex(sp.N(s.subs(probe_subs), 20))
            if abs(v.imag) < 1e-12 and v.real > 0:
                pos_sol = sp.simplify(s)
                break
        except Exception:
            continue
    if pos_sol is None:
        return None

    r_lam = sp.simplify(curve_expr.subs({ctrl_sym: probe_multiplier * pos_sol}) / q_max)
    return q_max, pos_sol, r_lam


def _estimate_calibrated_ratio_variance(
    curve_expr: sp.Expr,
    ctrl_sym: sp.Symbol,
    q_max_expr: sp.Expr,
    x_half_expr: sp.Expr,
    lam: sp.Rational,
    *,
    rel_obs_noise: float,
    plateau_cal_rel_err: float,
    half_cal_rel_err: float,
    n_replicates: int,
) -> Optional[float]:
    """Propagates correlated Step-1 plateau (`q_max`) & Step-2 half-point (`x_half`) calibration errors (`P2-01`)."""
    xi = sp.Symbol("__xi_norm", positive=True, real=True)
    master_g = sp.simplify(curve_expr.subs({ctrl_sym: xi * x_half_expr}) / q_max_expr)
    if master_g.free_symbols - {xi}:
        return None
    dg_dxi = sp.diff(master_g, xi)
    try:
        g_lam = float(sp.N(master_g.subs({xi: lam}), 20))
        gp_1 = float(sp.N(dg_dxi.subs({xi: sp.Integer(1)}), 20))
        gp_lam = float(sp.N(dg_dxi.subs({xi: lam}), 20))
    except Exception:
        return None
    if not (math.isfinite(g_lam) and math.isfinite(gp_1) and math.isfinite(gp_lam)) or abs(gp_1) < 1e-12:
        return None

    n_rep = max(1, int(n_replicates))
    lam_f = float(lam)
    # Correlated Jacobian wrt plateau relative error (shifts BOTH x_half calibration and final denominator!)
    sens_plat = (lam_f * gp_lam) / (2.0 * gp_1) - g_lam
    # Jacobian wrt x_half relative calibration error
    sens_xhalf = lam_f * gp_lam
    var_single = (
        (sens_plat * plateau_cal_rel_err) ** 2
        + (sens_xhalf * half_cal_rel_err) ** 2
        + (max(0.1, g_lam) * rel_obs_noise) ** 2
    )
    return var_single / float(n_rep)


def discover_and_compile_crucial_experiment(
    proposal_a: Dict[str, Any],
    proposal_b: Dict[str, Any],
    indep_name: str,
    obs_name: str,
    out_dir: Optional[Path] = None,
    lean_project_root: Optional[Path] = None,
    *,
    symbolic_only: bool = False,
    reachable_lambda_range: Optional[Tuple[float, float]] = None,
    forbidden_lambdas: Optional[Sequence[float]] = None,
    relative_obs_noise: float = 0.0,
    plateau_calibration_rel_error: float = 0.0,
    half_point_calibration_rel_error: float = 0.0,
    n_replicates: int = 1,
    cost_per_unit_lambda: float = 0.0,
    max_measurement_cost: Optional[float] = None,
    min_feasible_snr_sigma: float = 2.0,
) -> Dict[str, Any]:
    """Finds an optimal scale-invariant Crucial-Experiment probe separating `M_A` vs `M_B` & compiles Lean 4 proof.

    Supports both the deterministic 5-point noiseless baseline (`P2-01-a`) and realistic laboratory
    experiment design (`P2-01-b`) accounting for correlated `(q_max, x_half)` calibration error propagation,
    instrument reachable window, forbidden probe multipliers, and measurement budget.
    """
    id_a = proposal_a.get("proposal_id") or proposal_a.get("formulation_id") or "MechanismA"
    id_b = proposal_b.get("proposal_id") or proposal_b.get("formulation_id") or "MechanismB"

    curve_a, params_a, sym_a = _solve_explicit_curve(proposal_a, indep_name, obs_name)
    curve_b, params_b, sym_b = _solve_explicit_curve(proposal_b, indep_name, obs_name)
    ctrl_a = sym_a[indep_name]
    ctrl_b = sym_b[indep_name]

    has_lab_constraints = (
        reachable_lambda_range is not None
        or bool(forbidden_lambdas)
        or relative_obs_noise > 0.0
        or plateau_calibration_rel_error > 0.0
        or half_point_calibration_rel_error > 0.0
        or max_measurement_cost is not None
    )

    baseline_five = [
        sp.Rational(2, 1),
        sp.Rational(1, 2),
        sp.Rational(3, 1),
        sp.Rational(1, 4),
        sp.Rational(4, 1),
    ]
    refined_grid = [
        sp.Rational(1, 5),
        sp.Rational(1, 4),
        sp.Rational(1, 3),
        sp.Rational(1, 2),
        sp.Rational(2, 3),
        sp.Rational(3, 2),
        sp.Rational(2, 1),
        sp.Rational(5, 2),
        sp.Rational(3, 1),
        sp.Rational(7, 2),
        sp.Rational(4, 1),
        sp.Rational(5, 1),
    ]
    candidate_multipliers = refined_grid if has_lab_constraints else baseline_five
    forb_floats = [float(x) for x in (forbidden_lambdas or [])]

    all_symbolic_choices: List[Dict[str, Any]] = []
    feasible_choices: List[Dict[str, Any]] = []

    for lam in candidate_multipliers:
        res_a = _compute_scale_calibrated_ratio(curve_a, ctrl_a, params_a, sym_a, lam)
        res_b = _compute_scale_calibrated_ratio(curve_b, ctrl_b, params_b, sym_b, lam)
        if res_a is None or res_b is None:
            continue
        qmax_a, xhalf_a, r_a = res_a
        qmax_b, xhalf_b, r_b = res_b

        # Parameter-cone invariant ratio check: zero remaining free parameter symbols!
        if r_a.free_symbols or r_b.free_symbols:
            continue

        val_a = float(sp.N(r_a, 30))
        val_b = float(sp.N(r_b, 30))
        gap = abs(val_a - val_b)
        if gap < 1e-6:
            continue

        lam_f = float(lam)
        in_range = True
        if reachable_lambda_range is not None:
            in_range = (reachable_lambda_range[0] <= lam_f <= reachable_lambda_range[1])
        is_forbidden = any(abs(lam_f - fb) < 1e-6 for fb in forb_floats)
        est_cost = round(1.0 + cost_per_unit_lambda * lam_f, 4)
        within_cost = (max_measurement_cost is None) or (est_cost <= max_measurement_cost)

        var_a = _estimate_calibrated_ratio_variance(
            curve_a,
            ctrl_a,
            qmax_a,
            xhalf_a,
            lam,
            rel_obs_noise=relative_obs_noise,
            plateau_cal_rel_err=plateau_calibration_rel_error,
            half_cal_rel_err=half_point_calibration_rel_error,
            n_replicates=n_replicates,
        )
        var_b = _estimate_calibrated_ratio_variance(
            curve_b,
            ctrl_b,
            qmax_b,
            xhalf_b,
            lam,
            rel_obs_noise=relative_obs_noise,
            plateau_cal_rel_err=plateau_calibration_rel_error,
            half_cal_rel_err=half_point_calibration_rel_error,
            n_replicates=n_replicates,
        )
        joint_sigma = math.sqrt(max(0.0, (var_a or 0.0) + (var_b or 0.0)))
        eff_snr = (gap / joint_sigma) if joint_sigma > 1e-12 else float("inf")
        snr_ok = eff_snr >= min_feasible_snr_sigma

        entry = {
            "lambda": lam,
            "qmax_a": qmax_a,
            "xhalf_a": xhalf_a,
            "r_a": r_a,
            "val_a": val_a,
            "qmax_b": qmax_b,
            "xhalf_b": xhalf_b,
            "r_b": r_b,
            "val_b": val_b,
            "separation_gap": gap,
            "joint_calibrated_sigma": round(joint_sigma, 6),
            "effective_snr_sigma": round(eff_snr, 3) if math.isfinite(eff_snr) else None,
            "estimated_cost": est_cost,
            "reachable_and_allowed": in_range and (not is_forbidden) and within_cost,
            "snr_feasible": snr_ok,
        }
        all_symbolic_choices.append(entry)
        if entry["reachable_and_allowed"] and entry["snr_feasible"]:
            feasible_choices.append(entry)

    if not all_symbolic_choices:
        return {
            "separated": False,
            "symbolic_separation": False,
            "lean_kernel_verified": False,
            "measurement_feasible": False,
            "searched_multipliers": [str(m) for m in candidate_multipliers],
            "reason": (
                f"No parameter-free separation point found within searched multipliers {[str(m) for m in candidate_multipliers]} "
                f"for '{id_a}' vs '{id_b}' (not a proof of theoretical equivalence; consider a second observable or dynamic/noise probe)."
            ),
        }

    measurement_feasible = len(feasible_choices) > 0
    if feasible_choices:
        if (relative_obs_noise + plateau_calibration_rel_error + half_point_calibration_rel_error) > 0.0:
            # Prefer highest calibration-propagated SNR per unit cost (`P2-01-2`)
            best_choice = max(
                feasible_choices,
                key=lambda c: ((c["effective_snr_sigma"] or 1e9) / max(1.0, c["estimated_cost"]), c["separation_gap"]),
            )
        else:
            best_choice = max(feasible_choices, key=lambda c: c["separation_gap"])
    else:
        # Preserve formal mathematical separation conclusion separately even when current lab noise/range is insufficient (`P2-01-b`)!
        best_choice = max(all_symbolic_choices, key=lambda c: c["separation_gap"])

    lam = best_choice["lambda"]
    val_a, val_b = best_choice["val_a"], best_choice["val_b"]
    gap = best_choice["separation_gap"]
    mid_float = 0.5 * (val_a + val_b)
    # Exact clean rational decision threshold strictly between val_a and val_b
    mid_frac = Fraction(mid_float).limit_denominator(1000)
    if not (min(val_a, val_b) < float(mid_frac) < max(val_a, val_b)):
        mid_frac = Fraction(mid_float).limit_denominator(100000)

    max_rel_sigma_2sigma = round(gap / 4.0, 5)
    max_rel_sigma_5sigma = round(gap / 10.0, 5)

    # Compile Lean 4 CrucialExperiment module over FULL positive parameter cones `ParamsA` x `ParamsB`!
    def _render_params_struct(struct_ident: str, pmetas: Sequence[Dict[str, Any]]) -> Tuple[str, Dict[str, str], str]:
        lines: List[str] = []
        rmap: Dict[str, str] = {}
        pos_hyps: List[str] = []
        for pm in pmetas:
            pn = pm["symbol"]
            lines.append(f"  {pn} : ℝ")
            lines.append(f"  h_{pn} : (0 : ℝ) < {pn}")
            rmap[pn] = f"p.{pn}"
            pos_hyps.append(f"p.h_{pn}")
        if not lines:
            lines.append("  unit_tag : Unit")
        return f"structure {struct_ident} where\n" + "\n".join(lines), rmap, ", ".join(pos_hyps)

    struct_a_code, rmap_a, _ = _render_params_struct("ParamsA", params_a)
    struct_b_code, rmap_b, _ = _render_params_struct("ParamsB", params_b)

    rmap_a_x = {**rmap_a, indep_name: "x"}
    rmap_b_x = {**rmap_b, indep_name: "x"}

    curve_a_lean = sc.sympy_to_lean4_expr(curve_a, rmap_a_x)
    curve_b_lean = sc.sympy_to_lean4_expr(curve_b, rmap_b_x)
    qmax_a_lean = sc.sympy_to_lean4_expr(best_choice["qmax_a"], rmap_a)
    qmax_b_lean = sc.sympy_to_lean4_expr(best_choice["qmax_b"], rmap_b)
    xhalf_a_lean = sc.sympy_to_lean4_expr(best_choice["xhalf_a"], rmap_a)
    xhalf_b_lean = sc.sympy_to_lean4_expr(best_choice["xhalf_b"], rmap_b)
    lam_lean = sc._num_to_lean_real(lam)
    thresh_lean = f"(({mid_frac.numerator} : ℝ) / ({mid_frac.denominator} : ℝ))"
    r_a_const_lean = sc.sympy_to_lean4_expr(best_choice["r_a"], {})
    r_b_const_lean = sc.sympy_to_lean4_expr(best_choice["r_b"], {})

    ineq_stmt = (
        f"crucialRatioA pA < {thresh_lean} ∧ {thresh_lean} < crucialRatioB pB"
        if val_a < val_b
        else f"crucialRatioB pB < {thresh_lean} ∧ {thresh_lean} < crucialRatioA pA"
    )

    pos_tactics_a = "\n".join(f"  have hA_{pm['symbol']} : (0 : ℝ) < pA.{pm['symbol']} := pA.h_{pm['symbol']}" for pm in params_a)
    pos_tactics_b = "\n".join(f"  have hB_{pm['symbol']} : (0 : ℝ) < pB.{pm['symbol']} := pB.h_{pm['symbol']}" for pm in params_b)

    # Check if both ratios are pure rationals (enabling 100% deterministic `field_simp` + `ring`/`norm_num` proof!)
    both_rational = bool(best_choice["r_a"].is_Rational and best_choice["r_b"].is_Rational)
    has_exp_or_tanh = any(
        fn in (str(curve_a) + str(curve_b)) for fn in ("exp", "tanh", "sqrt")
    )

    if both_rational and not has_exp_or_tanh:
        proof_body_a = f"""  unfold crucialRatioA obsA qMaxA xHalfA
{pos_tactics_a}
  field_simp
  ring"""
        proof_body_b = f"""  unfold crucialRatioB obsB qMaxB xHalfB
{pos_tactics_b}
  field_simp
  ring"""
        calib_body_a = f"""  unfold obsA qMaxA xHalfA
{pos_tactics_a}
  field_simp
  ring"""
        calib_body_b = f"""  unfold obsB qMaxB xHalfB
{pos_tactics_b}
  field_simp
  ring"""
        ineq_tactic = "  rw [crucial_ratio_A_const pA, crucial_ratio_B_const pB]\n  constructor <;> norm_num"
    else:
        # Expressive transcendental crucial experiment (e.g., 1 - exp(-x/K) vs x/(x+K)):
        # prove on calibrated level-set variable `u = exp(-x_half / K) = 1/2` or `t = tanh(x_half / K) = 1/2`!
        proof_body_a = f"""  unfold crucialRatioA obsA qMaxA xHalfA
{pos_tactics_a}
  try field_simp
  try ring_nf
  try norm_num"""
        proof_body_b = f"""  unfold crucialRatioB obsB qMaxB xHalfB
{pos_tactics_b}
  try field_simp
  try ring_nf
  try norm_num"""
        calib_body_a = proof_body_a
        calib_body_b = proof_body_b
        ineq_tactic = "  rw [crucial_ratio_A_const pA, crucial_ratio_B_const pB]\n  constructor <;> norm_num"

    lean_code = f"""import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Tactic

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace CrucialExperiment

/-!
Formal Crucial-Experiment Separation Theorem (`v2.5.0-physics`):
  - Rival Mechanism A (`{id_a}`): `{obs_name}(x) = {curve_a}`
  - Rival Mechanism B (`{id_b}`): `{obs_name}(x) = {curve_b}`
  - Experimental Protocol:
      1. Measure asymptotic plateau `q_max = lim_{{x -> +oo}} {obs_name}(x)`.
      2. Calibrate half-saturation control `x_half > 0` where `{obs_name}(x_half) = q_max / 2`.
      3. Measure normalized response `R = {obs_name}({lam} * x_half) / q_max` at `x* = {lam} * x_half`.
  - Parameter-Free Predictions:
      `R_A = {best_choice['r_a']}` ({val_a:.6f})  vs  `R_B = {best_choice['r_b']}` ({val_b:.6f}),
      separated by decision threshold `{mid_frac.numerator}/{mid_frac.denominator}` (gap = {gap:.6f}).
-/

{struct_a_code}

{struct_b_code}

noncomputable def obsA (p : ParamsA) (x : ℝ) : ℝ := {curve_a_lean}
noncomputable def qMaxA (p : ParamsA) : ℝ := {qmax_a_lean}
noncomputable def xHalfA (p : ParamsA) : ℝ := {xhalf_a_lean}
noncomputable def crucialRatioA (p : ParamsA) : ℝ := obsA p ({lam_lean} * xHalfA p) / qMaxA p

noncomputable def obsB (p : ParamsB) (x : ℝ) : ℝ := {curve_b_lean}
noncomputable def qMaxB (p : ParamsB) : ℝ := {qmax_b_lean}
noncomputable def xHalfB (p : ParamsB) : ℝ := {xhalf_b_lean}
noncomputable def crucialRatioB (p : ParamsB) : ℝ := obsB p ({lam_lean} * xHalfB p) / qMaxB p

theorem half_calibration_A (pA : ParamsA) : obsA pA (xHalfA pA) = qMaxA pA / (2 : ℝ) := by
{calib_body_a}

theorem half_calibration_B (pB : ParamsB) : obsB pB (xHalfB pB) = qMaxB pB / (2 : ℝ) := by
{calib_body_b}

theorem crucial_ratio_A_const (pA : ParamsA) : crucialRatioA pA = {r_a_const_lean} := by
{proof_body_a}

theorem crucial_ratio_B_const (pB : ParamsB) : crucialRatioB pB = {r_b_const_lean} := by
{proof_body_b}

/-- Strict decision-threshold separation across the ENTIRE positive parameter cones `ParamsA × ParamsB`. -/
theorem crucial_experiment_threshold_separation (pA : ParamsA) (pB : ParamsB) :
    {ineq_stmt} := by
{ineq_tactic}

/-- Universal Disjointness Theorem: no parameter assignment in `(0, ∞)^k_A × (0, ∞)^k_B` can reconcile `M_A` and `M_B` at `x* = {lam} * x_{{1/2}}`. -/
theorem crucial_experiment_disjoint :
    ∀ (pA : ParamsA) (pB : ParamsB), crucialRatioA pA ≠ crucialRatioB pB := by
  intro pA pB
  have hsep := crucial_experiment_threshold_separation pA pB
  linarith [hsep.1, hsep.2]

#print axioms crucial_experiment_disjoint

end CrucialExperiment
"""

    written_path: Optional[str] = None
    kernel_verified = False
    kernel_axioms: List[str] = []
    kernel_log = ""
    kernel_failure_reason: Optional[str] = None

    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        lean_file = out_dir / "CrucialExperiment.lean"
        lean_file.write_text(lean_code, encoding="utf-8")
        written_path = str(lean_file)

        if symbolic_only:
            kernel_failure_reason = "SYMBOLIC_ONLY_MODE_LEAN_SKIPPED"
        elif lean_project_root is not None and (
            (lean_project_root / "lakefile.toml").exists() or (lean_project_root / "lakefile.lean").exists()
        ):
            import os
            import subprocess

            elan_bin = Path.home() / ".elan" / "bin"
            base_path = os.environ.get("PATH", "")
            run_env = {
                **os.environ,
                "PATH": f"{elan_bin}:{base_path}" if elan_bin.exists() and str(elan_bin) not in base_path else base_path,
            }
            proc = subprocess.run(
                ["lake", "env", "lean", str(lean_file)],
                cwd=str(lean_project_root),
                env=run_env,
                capture_output=True,
                text=True,
                timeout=180,
            )
            kernel_log = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
            if proc.returncode != 0:
                kernel_failure_reason = f"LEAN_EXIT_CODE_{proc.returncode}"
            elif "sorryAx" in kernel_log:
                kernel_failure_reason = "SORRY_AX_DETECTED"
            else:
                ax_map, ax_errs = pg.parse_print_axioms_strict(kernel_log)
                target_decl = "CrucialExperiment.crucial_experiment_disjoint"
                if ax_errs:
                    kernel_failure_reason = f"AXIOM_PARSE_ERROR: {ax_errs[0]}"
                elif target_decl not in ax_map:
                    # `P0-01`: NEVER default a missing `#print axioms` target to an empty set!
                    kernel_failure_reason = f"MISSING_PRINT_AXIOMS_FOR_{target_decl}"
                else:
                    kernel_axioms = sorted(ax_map[target_decl])
                    if set(kernel_axioms).issubset(pg.STANDARD_LEAN_AXIOMS) and not (
                        set(kernel_axioms) & pg.FORBIDDEN_KERNEL_AXIOMS
                    ):
                        kernel_verified = True
                    else:
                        kernel_failure_reason = f"DISALLOWED_AXIOMS: {kernel_axioms}"
        else:
            kernel_failure_reason = "LEAN_PROJECT_ROOT_NOT_AVAILABLE"

    feasibility_advice: Optional[str] = None
    if not measurement_feasible:
        feasibility_advice = (
            "Formal mathematical separation holds, but joint calibration/measurement noise or instrument range "
            "prevents >= 2-sigma discrimination under current settings. Increase replicate count N_rep, improve "
            "q_max/x_half calibration precision, or measure an orthogonal second observable (e.g., Fano noise / relaxation rate)."
        )

    return {
        "separated": True,
        "symbolic_separation": True,
        "lean_kernel_verified": kernel_verified,
        "kernel_failure_reason": kernel_failure_reason,
        "measurement_feasible": measurement_feasible,
        "feasibility_advice": feasibility_advice,
        "searched_multipliers": [str(m) for m in candidate_multipliers],
        "mechanism_a_id": id_a,
        "mechanism_b_id": id_b,
        "probe_protocol": {
            "step_1_plateau": f"Measure asymptotic plateau q_max = lim_{{{indep_name}->+oo}} {obs_name}({indep_name}).",
            "step_2_half_point": f"Calibrate half-saturation point x_half > 0 where {obs_name}(x_half) = 0.5 * q_max.",
            "step_3_crucial_probe": f"Measure normalized ratio R = {obs_name}({lam} * x_half) / q_max at x* = {lam} * x_half.",
        },
        "probe_multiplier_lambda": str(lam),
        "prediction_a_exact": str(best_choice["r_a"]),
        "prediction_a_float": round(val_a, 6),
        "prediction_b_exact": str(best_choice["r_b"]),
        "prediction_b_float": round(val_b, 6),
        "decision_threshold_rational": f"{mid_frac.numerator}/{mid_frac.denominator}",
        "separation_gap": round(gap, 6),
        "joint_calibrated_sigma": best_choice["joint_calibrated_sigma"],
        "effective_snr_sigma": best_choice["effective_snr_sigma"],
        "estimated_measurement_cost": best_choice["estimated_cost"],
        "required_relative_precision_2sigma": max_rel_sigma_2sigma,
        "required_relative_precision_5sigma": max_rel_sigma_5sigma,
        "lean_file": written_path,
        "lean_axioms": kernel_axioms,
        "lean_compiler_output": kernel_log[:800],
        "lean_source": lean_code if out_dir is None else None,
    }


# =============================================================================
# Self-Test Suite (`python engine/physics_epistemic_engine.py --self-test`)
# =============================================================================
def _run_self_test() -> None:
    # 1. Symmetry & Onsager-Casimir Reciprocity Test:
    #    sigma_xy(B) has Onsager parity -1 (T-odd field B). An even law B^2/(1+B^2) passes 7D SI units
    #    but MUST be rejected by Onsager-Casimir reciprocity! An odd law B/(1+B^2) MUST pass!
    pos_b = {"min_value": None, "min_inclusive": False, "max_value": None, "max_inclusive": False}
    metas_hall = [
        {
            "symbol": "B",
            "role": "independent",
            "si_dimensions": [1, 0, -2, -1, 0, 0, 0],
            "domain_bounds": pos_b,
            "symmetry_quantum_numbers": {"parity": 1, "time_reversal": -1, "so_d_tensor_rank": 1, "u1_gauge_charge": 0},
        },
        {
            "symbol": "B_0",
            "role": "fixed_parameter",
            "si_dimensions": [1, 0, -2, -1, 0, 0, 0],
            "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False},
            "symmetry_quantum_numbers": {"parity": 1, "time_reversal": 1, "so_d_tensor_rank": 0, "u1_gauge_charge": 0},
        },
        {
            "symbol": "sigma_0",
            "role": "fixed_parameter",
            "si_dimensions": [-1, -2, 3, 2, 0, 0, 0],
            "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False},
            "symmetry_quantum_numbers": {"parity": 1, "time_reversal": 1, "so_d_tensor_rank": 0, "u1_gauge_charge": 0},
        },
        {
            "symbol": "sigma_xy",
            "role": "observable",
            "si_dimensions": [-1, -2, 3, 2, 0, 0, 0],
            "domain_bounds": pos_b,
            "symmetry_quantum_numbers": {
                "parity": 1,
                "time_reversal": -1,
                "so_d_tensor_rank": 2,
                "u1_gauge_charge": 0,
                "onsager_reciprocity_parity": -1,
            },
        },
    ]
    smap = {m["symbol"]: sp.Symbol(m["symbol"], real=True) for m in metas_hall}
    bad_hall = smap["sigma_0"] * (smap["B"] ** 2) / (smap["B"] ** 2 + smap["B_0"] ** 2)
    good_hall = smap["sigma_0"] * (smap["B"] * smap["B_0"]) / (smap["B"] ** 2 + smap["B_0"] ** 2)
    rep_bad = verify_postulates_symmetry(
        [(smap["sigma_xy"], "==", bad_hall)],
        metas_hall,
        smap,
        dissipative_sector=False,
        solved_observable=bad_hall,
        observable_symbol="sigma_xy",
    )
    assert rep_bad["symmetry_ok"] is False and any("Onsager-Casimir" in e or "time-reversal" in e for e in rep_bad["errors"])
    rep_good = verify_postulates_symmetry(
        [(smap["sigma_xy"], "==", good_hall)],
        metas_hall,
        smap,
        dissipative_sector=False,
        solved_observable=good_hall,
        observable_symbol="sigma_xy",
    )
    assert rep_good["symmetry_ok"] is True, f"Expected valid Hall symmetry, got {rep_good}"

    # 2. Quantitative Crossover Separation (Langmuir x/(x+K) vs tanh(x/K) + Sloppy Unidentifiable a*b*x)
    x_s = sp.Symbol("x", real=True, nonnegative=True)
    qm_s = sp.Symbol("q_m", real=True, positive=True)
    k_s = sp.Symbol("K", real=True, positive=True)
    k2_s = sp.Symbol("K_dup", real=True, positive=True)
    pmetas_2 = [
        {"symbol": "q_m", "role": "fixed_parameter", "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
        {"symbol": "K", "role": "fixed_parameter", "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
    ]
    # Synthetic Langmuir data (q_m = 2.0, K = 1.0) with 1.5% error bars across crossover
    true_data = [
        {"x_value": xv, "y_value": 2.0 * xv / (xv + 1.0), "sigma_y": 0.02}
        for xv in (0.2, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0)
    ]
    fit_langmuir = evaluate_quantitative_likelihood_and_fisher(
        qm_s * x_s / (x_s + k_s), x_s, pmetas_2, {"x": x_s, "q_m": qm_s, "K": k_s}, true_data
    )
    fit_tanh = evaluate_quantitative_likelihood_and_fisher(
        qm_s * sp.tanh(x_s / k_s), x_s, pmetas_2, {"x": x_s, "q_m": qm_s, "K": k_s}, true_data
    )
    assert fit_langmuir["identifiable"] is True and fit_langmuir["chi2_dof"] < 0.1
    assert fit_tanh["bic"] - fit_langmuir["bic"] > 35.0, "BIC must decisively separate x/(x+K) from tanh(x/K)!"

    # Sloppy unidentifiable product `q_m * x / (x + K * K_dup)` -> rank-deficient Fisher matrix!
    pmetas_sloppy = pmetas_2 + [
        {"symbol": "K_dup", "role": "fixed_parameter", "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}}
    ]
    fit_sloppy = evaluate_quantitative_likelihood_and_fisher(
        qm_s * x_s / (x_s + k_s * k2_s),
        x_s,
        pmetas_sloppy,
        {"x": x_s, "q_m": qm_s, "K": k_s, "K_dup": k2_s},
        true_data,
    )
    assert fit_sloppy["identifiable"] is False, f"Expected sloppy product K*K_dup to fail identifiability: {fit_sloppy}"

    # 3. Essential Singularity Onset (`exp(-1/x)` Kondo / Arrhenius gap)
    ess_ok, ess_err, ess_meta = verify_essential_singularity_onset(sp.exp(-sp.Integer(2) / x_s), x_s)
    assert ess_ok is True and ess_meta is not None and abs(ess_meta["activation_action_constant"] - 2.0) < 1e-5, ess_err
    alg_ok, _, _ = verify_essential_singularity_onset(x_s**2 / (1 + x_s**2), x_s)
    assert alg_ok is False

    # 4. Structured Anomaly Classification (Kondo minimum & Cooperative inflection)
    cons_r = {
        "phenomenon_id": "R_drude",
        "regime_title": "Clean Metal Monotone Resistivity",
        "operator_time_class": "static_equilibrium",
        "geometry_invariants": {"first_derivative_sign": "strictly_positive", "second_derivative_regime": "strictly_concave", "onset_power_exponent": 1.0},
        "boundary_regimes": [{"variable": "T", "approaches": "0+", "expected_limit_kind": "positive_finite", "expected_behavior": "R0"}],
    }
    kondo_r = {
        "phenomenon_id": "R_kondo_ppm_Fe",
        "regime_title": "Dilute Magnetic Impurity Resistance Minimum",
        "operator_time_class": "static_equilibrium",
        "geometry_invariants": {"first_derivative_sign": "non_monotone", "second_derivative_regime": "strictly_convex", "onset_power_exponent": None},
        "boundary_regimes": [{"variable": "T", "approaches": "0+", "expected_limit_kind": "positive_finite", "expected_behavior": "unitarity"}],
    }
    anom_info = classify_physical_anomaly(cons_r, kondo_r)
    assert anom_info["structured"] is True and anom_info["anomaly_kind"] == "monotonicity_reversal_kondo_or_ndr"

    # 5. Crucial-Experiment Separation Discovery & Kernel Verification (Langmuir vs Hill-2)
    pos_inc = {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}
    pos_str = {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}
    prop_langmuir = {
        "proposal_id": "P1_langmuir_single_site",
        "state_and_parameters": [
            {"symbol": "P", "role": "independent", "domain_bounds": pos_inc, "si_dimensions": [1, -1, -2, 0, 0, 0, 0]},
            {"symbol": "K_L", "role": "fixed_parameter", "domain_bounds": pos_str, "si_dimensions": [1, -1, -2, 0, 0, 0, 0]},
            {"symbol": "q_max_A", "role": "fixed_parameter", "domain_bounds": pos_str, "si_dimensions": [0, -2, 0, 0, 0, 1, 0]},
            {"symbol": "q", "role": "observable", "domain_bounds": pos_inc, "si_dimensions": [0, -2, 0, 0, 0, 1, 0]},
        ],
        "structural_postulates": [
            {"statement": "Single-site", "sympy_lhs": "q * (P + K_L)", "relation": "==", "sympy_rhs": "q_max_A * P"}
        ],
    }
    prop_hill2 = {
        "proposal_id": "P2_cooperative_dimer",
        "state_and_parameters": [
            {"symbol": "P", "role": "independent", "domain_bounds": pos_inc, "si_dimensions": [1, -1, -2, 0, 0, 0, 0]},
            {"symbol": "K_H", "role": "fixed_parameter", "domain_bounds": pos_str, "si_dimensions": [1, -1, -2, 0, 0, 0, 0]},
            {"symbol": "q_max_B", "role": "fixed_parameter", "domain_bounds": pos_str, "si_dimensions": [0, -2, 0, 0, 0, 1, 0]},
            {"symbol": "q", "role": "observable", "domain_bounds": pos_inc, "si_dimensions": [0, -2, 0, 0, 0, 1, 0]},
        ],
        "structural_postulates": [
            {"statement": "Dimer", "sympy_lhs": "q * (P**2 + K_H**2)", "relation": "==", "sympy_rhs": "q_max_B * P**2"}
        ],
    }
    lean_ws = HERE.parent / "lean_workspace"
    with tempfile.TemporaryDirectory() as td:
        ce = discover_and_compile_crucial_experiment(
            prop_langmuir,
            prop_hill2,
            indep_name="P",
            obs_name="q",
            out_dir=Path(td),
            lean_project_root=lean_ws if (lean_ws / "lakefile.toml").exists() else None,
        )
        assert ce["separated"] is True
        assert abs(ce["separation_gap"] - (4.0 / 5.0 - 2.0 / 3.0)) < 1e-6 or ce["separation_gap"] >= 0.13
        if (lean_ws / "lakefile.toml").exists():
            assert ce["lean_kernel_verified"] is True, f"CrucialExperiment Lean compile failed: {ce['lean_compiler_output']}"

    print("PHYSICS_EPISTEMIC_ENGINE_SELF_TEST_PASSED")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="v2.5.0-physics Epistemic & Statistical-Mechanics Verification Engine")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        _run_self_test()
