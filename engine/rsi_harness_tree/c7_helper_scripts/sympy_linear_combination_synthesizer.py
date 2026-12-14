#!/usr/bin/env python3
"""c7 Deterministic Helper Script: SymPy-to-Lean 4 `linear_combination` Cofactor Synthesizer.

Follows Harness2's `c7` principle: offload brittle algebraic tactic guessing (`field_simp`
ordering sensitivity on rational steady-state identities) to a 0-token deterministic script.

Given a rational witness substitution `var = num / denom` (where `h_div : (num / denom) * denom = num`
via `div_mul_cancel₀`) and a polynomial target equation `lhs == rhs`, computes the exact polynomial
cofactor `C` in SymPy such that:
    (lhs(var := q) - rhs(var := q)) * denom == C * (q * denom - num)
and emits a ready-to-paste, kernel-exact Lean 4.36 proof block using `div_mul_cancel₀` +
`mul_right_cancel₀` + `linear_combination`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Optional, Tuple

import sympy as sp

HERE = Path(__file__).resolve().parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lean4_spec_compiler as sc


def synthesize_rational_clearing_tactic(
    lhs_expr: sp.Expr,
    rhs_expr: sp.Expr,
    eliminated_var: sp.Symbol,
    numerator_expr: sp.Expr,
    denominator_expr: sp.Expr,
    symbol_render_map: Dict[str, str],
    denom_nonzero_hyp: str = "hd_ne",
) -> Optional[Tuple[str, str]]:
    """Computes exact polynomial cofactor `C` and returns `(cofactor_lean_str, lean_tactic_block)`."""
    q_dummy = sp.Symbol("__q_frac", real=True)
    residual_scaled = sp.expand(
        (lhs_expr.xreplace({eliminated_var: q_dummy}) - rhs_expr.xreplace({eliminated_var: q_dummy}))
        * denominator_expr
    )
    divisor = sp.expand(q_dummy * denominator_expr - numerator_expr)

    try:
        quot, rem = sp.div(residual_scaled, divisor, q_dummy)
    except Exception:
        return None

    if sp.expand(rem) != 0:
        return None

    # Substitute `q_dummy -> numerator / denominator` if `quot` still contains higher powers of `q_dummy`
    quot_sub = sp.simplify(quot.xreplace({q_dummy: numerator_expr / denominator_expr}))
    cofactor_lean = sc.sympy_to_lean4_expr(quot_sub, symbol_render_map)
    num_lean = sc.sympy_to_lean4_expr(numerator_expr, symbol_render_map)
    den_lean = sc.sympy_to_lean4_expr(denominator_expr, symbol_render_map)

    tactic_block = (
        f"have h_div : ({num_lean} / {den_lean}) * {den_lean} = {num_lean} :=\n"
        f"  div_mul_cancel₀ {num_lean} {denom_nonzero_hyp}\n"
        f"apply mul_right_cancel₀ {denom_nonzero_hyp}\n"
        f"linear_combination ({cofactor_lean}) * h_div"
    )
    return cofactor_lean, tactic_block


def _run_self_test() -> None:
    x, r_in, r_out = sp.symbols("x r_in r_out", real=True)
    b_prob = sp.Symbol("b_prob", real=True)

    # Test 1: Queueing/Langmuir balance `x * r_in * (1 - b_prob) == r_out * b_prob`
    lhs = x * r_in * (1 - b_prob)
    rhs = r_out * b_prob
    num = r_in * x
    den = r_in * x + r_out
    rmap = {"x": "x", "r_in": "m.r_in", "r_out": "m.r_out"}

    res = synthesize_rational_clearing_tactic(lhs, rhs, b_prob, num, den, rmap)
    assert res is not None, "Expected exact polynomial division!"
    cofactor_str, block = res
    assert "linear_combination" in block and "div_mul_cancel₀" in block, block
    print("C7_LINEAR_COMBINATION_SYNTHESIZER_SELF_TEST_PASSED:", json.dumps({"cofactor": cofactor_str, "tactic": block}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="c7 SymPy-to-Lean linear_combination cofactor helper")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        _run_self_test()
