#!/usr/bin/env python3
"""Zero-token deterministic Pre-Critic Checker and Decision Gate for Lean 4 Scientific Discovery.

Closes the architectural traps in pre-formalization multi-agent triage:
  1. Eliminates the 3rd LLM call (Decision Gate) completely — executing hard soundness vetoes,
     user override precedence, Pareto conflict detection, O(1) revision directives, and
     SHA-256 target locking in pure Python (0 tokens).
  2. Eliminates Superagent "mental-math" plausibility bias — verifying 7-vector SI dimensional
     homogeneity, non-vacuity numeric witness satisfaction, role-safe symbolic boundary-regime
     limits (eliminating ONLY `state_variable` symbols, never `fixed_parameter` constants),
     and local Mathlib import existence via SymPy + filesystem inspection before the Critic runs.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import sympy as sp

SAFE_SYMPY_FUNCS: Dict[str, Any] = {
    "exp": sp.exp,
    "log": sp.log,
    "sqrt": sp.sqrt,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "tanh": sp.tanh,
    "Abs": sp.Abs,
}

DIMENSIONLESS: Tuple[Fraction, ...] = tuple(Fraction(0) for _ in range(7))
VALID_IMPORT_PREFIXES = ("Mathlib.", "Physlib.", "HepLean.", "SciLean.", "Std.", "Init.")


def _parse_expr(expr_str: str, sym_map: Dict[str, sp.Symbol]) -> sp.Expr:
    local_dict = {**SAFE_SYMPY_FUNCS, **sym_map}
    return sp.sympify(expr_str, locals=local_dict, evaluate=False)


def infer_si_dimensions(
    expr: sp.Basic, dim_map: Dict[sp.Symbol, Tuple[Fraction, ...]]
) -> Tuple[Fraction, ...]:
    """Recursively verifies and infers 7-component SI dimensions [M, L, T, I, Theta, N, J]."""
    if expr.is_Number:
        return DIMENSIONLESS
    if isinstance(expr, sp.Symbol):
        if expr not in dim_map:
            raise ValueError(f"Undeclared symbol '{expr}' in expression.")
        return dim_map[expr]
    if isinstance(expr, sp.Add):
        child_dims = [infer_si_dimensions(arg, dim_map) for arg in expr.args]
        first = child_dims[0]
        for idx, d in enumerate(child_dims[1:], 1):
            if d != first:
                raise ValueError(
                    f"Dimensional mismatch in sum '{expr}': term 0 has {list(first)} "
                    f"vs term {idx} with {list(d)}."
                )
        return first
    if isinstance(expr, sp.Mul):
        acc = list(DIMENSIONLESS)
        for arg in expr.args:
            d = infer_si_dimensions(arg, dim_map)
            acc = [a + b for a, b in zip(acc, d)]
        return tuple(acc)
    if isinstance(expr, sp.Pow):
        base, exp = expr.args
        base_dim = infer_si_dimensions(base, dim_map)
        exp_dim = infer_si_dimensions(exp, dim_map)
        if exp_dim != DIMENSIONLESS:
            raise ValueError(f"Exponent '{exp}' in '{expr}' is not dimensionless: {list(exp_dim)}.")
        if exp.is_Rational:
            q = Fraction(int(exp.p), int(exp.q))
            return tuple(c * q for c in base_dim)
        if base_dim != DIMENSIONLESS:
            raise ValueError(f"Non-rational power '{expr}' requires dimensionless base.")
        return DIMENSIONLESS
    if isinstance(expr, sp.Function):
        for arg in expr.args:
            arg_dim = infer_si_dimensions(arg, dim_map)
            if arg_dim != DIMENSIONLESS:
                raise ValueError(
                    f"Transcendental function '{expr.func.__name__}' requires dimensionless "
                    f"argument, got {list(arg_dim)}."
                )
        return DIMENSIONLESS
    raise ValueError(f"Unsupported SymPy AST node '{type(expr).__name__}' in '{expr}'.")


def _check_domain_bound(sym_name: str, val: float, bounds: Dict[str, Any]) -> Optional[str]:
    lo = bounds.get("min_value")
    if lo is not None:
        if bounds.get("min_inclusive", True):
            if not (val >= lo - 1e-12):
                return f"Witness {sym_name}={val} violates {sym_name} >= {lo}."
        elif not (val > lo + 1e-12):
            return f"Witness {sym_name}={val} violates {sym_name} > {lo}."
    hi = bounds.get("max_value")
    if hi is not None:
        if bounds.get("max_inclusive", True):
            if not (val <= hi + 1e-12):
                return f"Witness {sym_name}={val} violates {sym_name} <= {hi}."
        elif not (val < hi - 1e-12):
            return f"Witness {sym_name}={val} violates {sym_name} < {hi}."
    return None


def _classify_limit(lim_val: sp.Basic) -> str:
    if lim_val == sp.oo:
        return "plus_infinity"
    if lim_val == -sp.oo:
        return "minus_infinity"
    if lim_val == 0:
        return "zero"
    if lim_val.is_positive and lim_val.is_finite:
        return "positive_finite"
    if lim_val.is_negative and lim_val.is_finite:
        return "negative_finite"
    return "unspecified"


def _verify_lean_imports(
    imports: List[str], lean_project_root: Optional[Path]
) -> Tuple[List[str], int, str]:
    missing: List[str] = []
    if lean_project_root is None:
        for imp in imports:
            if not imp.startswith(VALID_IMPORT_PREFIXES) or " " in imp:
                missing.append(imp)
        cap = 4 if missing else 10
        return missing, cap, "prefix_syntax_only_no_lake_root"

    search_roots = [
        lean_project_root,
        lean_project_root / ".lake" / "packages" / "mathlib",
        lean_project_root / ".lake" / "packages",
    ]
    for imp in imports:
        rel_lean = Path(*imp.split(".")).with_suffix(".lean")
        found = False
        for r in search_roots:
            if (r / rel_lean).exists():
                found = True
                break
            if r.exists() and any((pkg / rel_lean).exists() for pkg in r.iterdir() if pkg.is_dir()):
                found = True
                break
        if not found:
            missing.append(imp)
    cap = 4 if missing else 10
    return missing, cap, "verified_against_local_lake"


def run_pre_critic_checks(
    proposer_output: Dict[str, Any],
    lean_project_root: Optional[Path] = None,
) -> Dict[str, Any]:
    """Runs 0-token SymPy dimensional, witness, role-safe limit, and Mathlib checks."""
    target = proposer_output["frozen_phenomenon_target"]
    obs_name = target["observable_symbol"]
    indep_name = target["independent_variable"]
    regimes = target["boundary_regimes"]

    proposal_checks: List[Dict[str, Any]] = []
    mode_str = "prefix_syntax_only_no_lake_root"

    for prop in proposer_output["proposals"]:
        pid = prop["proposal_id"]
        errors: List[str] = []
        sym_map: Dict[str, sp.Symbol] = {}
        dim_map: Dict[sp.Symbol, Tuple[Fraction, ...]] = {}
        bounds_map: Dict[str, Dict[str, Any]] = {}
        role_map: Dict[str, Optional[str]] = {}

        for item in prop["state_and_parameters"]:
            sname = item["symbol"]
            b = item["domain_bounds"]
            assumptions: Dict[str, bool] = {"real": True}
            if b["min_value"] is not None and b["min_value"] >= 0:
                if b["min_value"] > 0 or not b["min_inclusive"]:
                    assumptions["positive"] = True
                else:
                    assumptions["nonnegative"] = True
            s = sp.Symbol(sname, **assumptions)
            sym_map[sname] = s
            dim_map[s] = tuple(Fraction(int(x)) for x in item["si_dimensions"])
            bounds_map[sname] = b
            role_map[sname] = item.get("role")

        # 1. Dimensional homogeneity check
        dimensions_ok = True
        parsed_postulates: List[Tuple[sp.Expr, str, sp.Expr]] = []
        for idx, post in enumerate(prop["structural_postulates"], 1):
            try:
                lhs = _parse_expr(post["sympy_lhs"], sym_map)
                rhs = _parse_expr(post["sympy_rhs"], sym_map)
                parsed_postulates.append((lhs, post["relation"], rhs))
                d_lhs = infer_si_dimensions(lhs, dim_map)
                d_rhs = infer_si_dimensions(rhs, dim_map)
                if d_lhs != d_rhs:
                    dimensions_ok = False
                    errors.append(
                        f"Postulate {idx} unit mismatch: LHS {list(d_lhs)} != RHS {list(d_rhs)}."
                    )
            except Exception as exc:
                dimensions_ok = False
                errors.append(f"Postulate {idx} parse/dimension error: {exc}")

        # 2. Non-vacuity witness check
        witness_ok = True
        w_dict: Dict[str, float] = {w["symbol"]: float(w["value"]) for w in prop["non_vacuity_witness"]}
        missing_syms = set(sym_map.keys()) - set(w_dict.keys())
        if missing_syms:
            witness_ok = False
            errors.append(f"Witness omits declared symbols: {sorted(missing_syms)}.")
        else:
            for sname, val in w_dict.items():
                if sname not in bounds_map:
                    witness_ok = False
                    errors.append(f"Witness assigns undeclared symbol '{sname}'.")
                    continue
                b_err = _check_domain_bound(sname, val, bounds_map[sname])
                if b_err:
                    witness_ok = False
                    errors.append(b_err)

        if witness_ok and parsed_postulates:
            subs_map = {sym_map[k]: v for k, v in w_dict.items() if k in sym_map}
            for idx, (lhs, rel, rhs) in enumerate(parsed_postulates, 1):
                try:
                    lv = float(sp.N(lhs.subs(subs_map)))
                    rv = float(sp.N(rhs.subs(subs_map)))
                    if not (math.isfinite(lv) and math.isfinite(rv)):
                        raise ValueError("non-finite evaluation")
                    ok = (
                        abs(lv - rv) <= 1e-6 * max(1.0, abs(lv), abs(rv))
                        if rel == "=="
                        else (
                            lv <= rv + 1e-9
                            if rel == "<="
                            else (
                                lv < rv - 1e-9
                                if rel == "<"
                                else (lv >= rv - 1e-9 if rel == ">=" else lv > rv + 1e-9)
                            )
                        )
                    )
                    if not ok:
                        witness_ok = False
                        errors.append(
                            f"Witness violates postulate {idx} ({lv:.6g} {rel} {rv:.6g} is false)."
                        )
                except Exception as exc:
                    witness_ok = False
                    errors.append(f"Witness evaluation failed on postulate {idx}: {exc}")

        # 3. Role-safe symbolic boundary-regime check
        boundary_regimes_ok: Optional[bool] = None
        computed_limits_summary: List[str] = []
        eqs = [sp.Eq(lhs, rhs) for lhs, rel, rhs in parsed_postulates if rel == "=="]
        if eqs and obs_name in sym_map and indep_name in sym_map:
            obs_sym = sym_map[obs_name]
            has_explicit_roles = any(v is not None for v in role_map.values())
            solved_obs_expr: Optional[sp.Expr] = None

            try:
                if has_explicit_roles:
                    # Eliminate ONLY `state_variable` symbols — NEVER `fixed_parameter` constants!
                    state_syms = [
                        sym_map[name]
                        for name, role in role_map.items()
                        if role == "state_variable" and name not in (obs_name, indep_name)
                    ]
                    if len(eqs) == 1 + len(state_syms):
                        sol_list = sp.solve(eqs, (obs_sym, *state_syms), dict=True)
                        if len(sol_list) == 1 and obs_sym in sol_list[0]:
                            solved_obs_expr = sp.simplify(sol_list[0][obs_sym])
                else:
                    # Legacy fallback when roles are omitted
                    other_syms = [s for name, s in sym_map.items() if name not in (obs_name, indep_name)]
                    if len(eqs) == 1:
                        sols = sp.solve(eqs[0], obs_sym)
                        if len(sols) == 1:
                            solved_obs_expr = sp.simplify(sols[0])
                    elif len(eqs) >= 2:
                        for elim in combinations(other_syms, len(eqs) - 1):
                            sol_list = sp.solve(eqs, (obs_sym, *elim), dict=True)
                            if len(sol_list) == 1 and obs_sym in sol_list[0] and sym_map[indep_name] in sol_list[0][obs_sym].free_symbols:
                                solved_obs_expr = sp.simplify(sol_list[0][obs_sym])
                                break
            except Exception:
                solved_obs_expr = None

            if solved_obs_expr is not None:
                boundary_regimes_ok = True
                for reg in regimes:
                    r_var = sym_map.get(reg["variable"])
                    if r_var is None:
                        continue
                    app = reg["approaches"]
                    exp_kind = reg["expected_limit_kind"]
                    try:
                        if app == "0+":
                            lim = sp.limit(solved_obs_expr, r_var, 0, dir="+")
                        elif app == "0-":
                            lim = sp.limit(solved_obs_expr, r_var, 0, dir="-")
                        elif app == "+oo":
                            lim = sp.limit(solved_obs_expr, r_var, sp.oo)
                        else:
                            lim = sp.limit(solved_obs_expr, r_var, -sp.oo)
                        got_kind = _classify_limit(sp.simplify(lim))
                        computed_limits_summary.append(
                            f"lim_{{{reg['variable']}->{app}}} {obs_name} = {lim} ({got_kind})"
                        )
                        if exp_kind != "unspecified" and got_kind != "unspecified" and got_kind != exp_kind:
                            boundary_regimes_ok = False
                            errors.append(
                                f"Boundary mismatch at {reg['variable']}->{app}: expected "
                                f"'{exp_kind}', got '{lim}' ('{got_kind}')."
                            )
                    except Exception as exc:
                        computed_limits_summary.append(
                            f"lim_{{{reg['variable']}->{app}}} inconclusive: {exc}"
                        )

        # 4. Lean / Mathlib import check
        missing_imports, cap, mode_str = _verify_lean_imports(
            prop["expected_lean_imports"], lean_project_root
        )
        if missing_imports:
            errors.append(f"Unverified/missing Lean imports (caps tractability<=4): {missing_imports}")

        # 5. v2.5 Physics Symmetry Group (P, T, SO(d), U(1), Onsager-Casimir) & Quantitative Likelihood/Fisher
        import physics_epistemic_engine as pee

        dissipative_prop = prop.get("structural_class") in (
            "ode_or_kinetic_steady_state",
            "stochastic_or_master_equation",
        )
        sym_rep = pee.verify_postulates_symmetry(
            parsed_postulates,
            prop["state_and_parameters"],
            sym_map,
            dissipative_sector=dissipative_prop,
            solved_observable=solved_obs_expr if eqs and obs_name in sym_map and indep_name in sym_map else None,
            observable_symbol=obs_name,
        )
        symmetry_ok = bool(sym_rep["symmetry_ok"])
        if not symmetry_ok:
            errors.extend(sym_rep["errors"])

        quant_fit: Optional[Dict[str, Any]] = None
        emp_data = target.get("empirical_dataset") or []
        if emp_data and eqs and obs_name in sym_map and indep_name in sym_map and solved_obs_expr is not None:
            quant_fit = pee.evaluate_quantitative_likelihood_and_fisher(
                solved_observable=solved_obs_expr,
                ctrl_sym=sym_map[indep_name],
                param_metas=[m for m in prop["state_and_parameters"] if m.get("role") == "fixed_parameter"],
                sym_map=sym_map,
                dataset=emp_data,
                initial_witness=w_dict if witness_ok else None,
            )
            if quant_fit.get("evaluated") and not quant_fit.get("quantitatively_consistent", True):
                if not quant_fit.get("identifiable", True):
                    errors.append(
                        f"Quantitative Fisher unidentifiability (cond={quant_fit.get('fisher_condition_number')}, "
                        f"rank={quant_fit.get('effective_parameter_rank')}/{quant_fit.get('num_parameters')})."
                    )
                else:
                    errors.append(
                        f"Quantitative empirical fit falsified (chi2/dof={quant_fit.get('chi2_dof')}, BIC={quant_fit.get('bic')})."
                    )

        quant_ok = True if quant_fit is None else bool(quant_fit.get("quantitatively_consistent", True))
        hard_passed = dimensions_ok and witness_ok and (boundary_regimes_ok is not False) and symmetry_ok and quant_ok
        proposal_checks.append(
            {
                "proposal_id": pid,
                "dimensions_ok": dimensions_ok,
                "witness_ok": witness_ok,
                "boundary_regimes_ok": boundary_regimes_ok,
                "symmetry_ok": symmetry_ok,
                "quantitative_fit": quant_fit,
                "hard_precheck_passed": hard_passed,
                "import_tractability_cap": cap,
                "missing_lean_imports": missing_imports,
                "computed_limits_summary": computed_limits_summary,
                "errors": errors,
            }
        )

    return {
        "lean_import_check_mode": mode_str,
        "proposal_checks": proposal_checks,
    }


def canonical_observable_sha256(frozen_target: Dict[str, Any]) -> str:
    canonical_bytes = json.dumps(frozen_target, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical_bytes).hexdigest()


def run_decision_gate(
    proposer_output: Dict[str, Any],
    pre_critic_report: Dict[str, Any],
    critic_output: Dict[str, Any],
    user_feedback: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Deterministic 0-token Decision Gate resolving Soundness Veto > User Choice > Rubric."""
    round_idx = proposer_output["round_index"]
    target_ok = critic_output["phenomenon_target_audit"]["is_target_faithful"]
    target_note = critic_output["phenomenon_target_audit"]["target_defect_note"]

    prop_by_id = {p["proposal_id"]: p for p in proposer_output["proposals"]}
    pre_by_id = {c["proposal_id"]: c for c in pre_critic_report["proposal_checks"]}
    vetoed = set((user_feedback or {}).get("vetoed_proposal_ids", []))

    ranked: List[Dict[str, Any]] = []
    surviving_audits: List[Tuple[float, Dict[str, Any]]] = []
    blocked_mathlib_queue: List[Dict[str, Any]] = []

    for audit in critic_output["proposal_audits"]:
        pid = audit["proposal_id"]
        pre = pre_by_id[pid]
        eff_lean = min(audit["lean4_tractability_score"], pre["import_tractability_cap"])
        sci = audit["scientific_validity_score"]
        ded = audit["deductive_soundness_score"]
        # `P1-05`: Pure scientific merit is strictly decoupled from Lean 4 proof cost!
        sci_evidence_score = round(0.55 * sci + 0.45 * ded, 2)
        comp = round(0.40 * sci + 0.35 * ded + 0.25 * eff_lean, 2)

        soundness_reasons: List[str] = []
        if not target_ok:
            soundness_reasons.append(f"Target spec unfaithful: {target_note}")
        if not pre["hard_precheck_passed"]:
            soundness_reasons.append("Failed SymPy precheck: " + "; ".join(pre["errors"])[:110])
        if not audit["dimensional_and_regime_consistent"]:
            soundness_reasons.append("Critic flagged dimensional/regime inconsistency.")
        if not audit["non_circular_and_non_vacuous"]:
            soundness_reasons.append("Critic flagged circularity or vacuity.")
        if pid in vetoed:
            soundness_reasons.append("Explicitly vetoed by user.")

        mathlib_blocked_only = (
            len(soundness_reasons) == 0
            and audit["mathlib_gap_tier"] == "major_missing_theory_blocker"
        )
        reasons = list(soundness_reasons)
        if mathlib_blocked_only:
            reasons.append("Deferred to blocked_mathlib queue (scientifically sound; missing Mathlib theory).")
            blocked_mathlib_queue.append(
                {
                    "proposal_id": pid,
                    "scientific_evidence_score": sci_evidence_score,
                    "mathlib_gap_tier": audit["mathlib_gap_tier"],
                    "missing_lean_imports": list(pre.get("missing_lean_imports", [])),
                    "note": "Scientifically sound hypothesis preserved; proof dispatch deferred pending helper lemmas.",
                }
            )
        elif audit["mathlib_gap_tier"] == "major_missing_theory_blocker":
            reasons.append("Blocked by major missing Mathlib infrastructure.")

        disq = len(reasons) > 0
        disp = reasons[0][:200] if disq else (
            f"Eligible (sci_merit={sci_evidence_score}, lean={eff_lean}, tier={audit['mathlib_gap_tier']})."
        )
        ranked.append(
            {
                "proposal_id": pid,
                "disqualified": disq,
                "composite_score": comp,
                "scientific_evidence_score": sci_evidence_score,
                "blocked_by_mathlib_only": mathlib_blocked_only,
                "lean_proof_cost": {
                    "effective_tractability": eff_lean,
                    "mathlib_gap_tier": audit["mathlib_gap_tier"],
                    "estimated_token_band": audit["estimated_lean_token_band"],
                    "missing_lean_imports": list(pre.get("missing_lean_imports", [])),
                },
                "disposition_reason": disp,
                "symmetry_ok": bool(pre.get("symmetry_ok", True)),
                "quantitative_fit": pre.get("quantitative_fit"),
            }
        )
        if not disq:
            enriched = {
                **audit,
                "effective_lean_score": eff_lean,
                "scientific_evidence_score": sci_evidence_score,
                "composite_score": comp,
            }
            surviving_audits.append((comp, enriched))

    ranked.sort(
        key=lambda r: (
            not r["disqualified"],
            r["blocked_by_mathlib_only"],
            r["scientific_evidence_score"],
            r["composite_score"],
        ),
        reverse=True,
    )
    surviving_audits.sort(key=lambda t: t[0], reverse=True)
    surv_by_id = {a["proposal_id"]: a for _, a in surviving_audits}
    schedule_policy = {
        "main_tractable_budget_share": 0.60,
        "high_value_hard_budget_share": 0.25,
        "counterexample_and_audit_share": 0.15,
    }

    def _finalize_gate(out: Dict[str, Any]) -> Dict[str, Any]:
        out["blocked_mathlib_queue"] = blocked_mathlib_queue
        out["schedule_policy"] = schedule_policy
        return out

    def _build_handoff(win_id: str, win_audit: Dict[str, Any]) -> Dict[str, Any]:
        p = prop_by_id[win_id]
        t = proposer_output["frozen_phenomenon_target"]
        sha = canonical_observable_sha256(t)
        post_str = "; ".join(
            f"{x['sympy_lhs']} {x['relation']} {x['sympy_rhs']}" for x in p["structural_postulates"]
        )
        return {
            "winning_proposal_id": win_id,
            "observable_spec_sha256": sha,
            "locked_observable_spec": (
                f"{t['observable_signature']} | invariants: {', '.join(t['macroscopic_invariants'])}"
            )[:360],
            "mechanism_structure_spec": (
                f"{p['mechanism_title']}: postulates [{post_str}]"
            )[:420],
            "mandatory_non_vacuity_obligation": f"Nonempty ({win_id}_Structure)"[:200],
            "requires_postulate_linter": win_audit["mathlib_gap_tier"] == "requires_axiom_postulate_layer",
            "target_theorem_informal_statement": (
                f"Under {p['mechanism_title']} ({p['regime_of_validity']}), deduce locked target "
                f"{t['observable_symbol']}({t['independent_variable']}) [sha256:{sha[:12]}]."
            )[:320],
        }

    # Precedence 1: Explicit user selection check
    sel_id = (user_feedback or {}).get("selected_proposal_id")
    if sel_id is not None:
        if sel_id not in surv_by_id:
            bad_reason = next(
                (r["disposition_reason"] for r in ranked if r["proposal_id"] == sel_id),
                "Unknown proposal_id.",
            )
            return _finalize_gate({
                "gate_action": "AWAIT_USER_DECISION",
                "ranked_candidates": ranked,
                "user_prompt_question": (
                    f"Selected proposal '{sel_id}' failed soundness checks ({bad_reason}). "
                    f"Choose a sound surviving plan ({list(surv_by_id.keys())}) or request Round 2 revision."
                )[:420],
                "revision_directive": None,
                "lean4_handoff_contract": None,
            })
        chosen = surv_by_id[sel_id]
        needs_postulate = chosen["mathlib_gap_tier"] == "requires_axiom_postulate_layer"
        needs_high_budget = chosen["estimated_lean_token_band"] != "low_under_100k"
        if needs_postulate and not user_feedback.get("allow_postulate_layer", False):
            return _finalize_gate({
                "gate_action": "AWAIT_USER_DECISION",
                "ranked_candidates": ranked,
                "user_prompt_question": (
                    f"'{sel_id}' requires an axiomatized postulate layer. Set allow_postulate_layer=true to proceed."
                )[:420],
                "revision_directive": None,
                "lean4_handoff_contract": None,
            })
        if needs_high_budget and not user_feedback.get("approve_high_token_budget", False):
            return _finalize_gate({
                "gate_action": "AWAIT_USER_DECISION",
                "ranked_candidates": ranked,
                "user_prompt_question": (
                    f"'{sel_id}' has estimated Lean cost '{chosen['estimated_lean_token_band']}'. "
                    "Confirm approve_high_token_budget=true to unlock formalization."
                )[:420],
                "revision_directive": None,
                "lean4_handoff_contract": None,
            })
        return _finalize_gate({
            "gate_action": "PROMOTE_TO_LEAN4",
            "ranked_candidates": ranked,
            "user_prompt_question": None,
            "revision_directive": None,
            "lean4_handoff_contract": _build_handoff(sel_id, chosen),
        })

    # Precedence 2: Zero surviving proposals -> Revise (Round 1) or Abort (Round 2)
    qualified = [
        a for _, a in surviving_audits
        if a["scientific_validity_score"] >= 7 and a["deductive_soundness_score"] >= 7
    ]
    if not qualified:
        if round_idx < 2:
            defect_notes = "; ".join(f"{r['proposal_id']}: {r['disposition_reason']}" for r in ranked[:5])
            return _finalize_gate({
                "gate_action": "REVISE_SKETCHES",
                "ranked_candidates": ranked,
                "user_prompt_question": None,
                "revision_directive": (
                    f"Round 1 rejected all plans. Repair defects without repeating failed forms: {defect_notes}"
                )[:500],
                "lean4_handoff_contract": None,
            })
        return _finalize_gate({
            "gate_action": "ABORT_BUDGET_GUARD",
            "ranked_candidates": ranked,
            "user_prompt_question": None,
            "revision_directive": None,
            "lean4_handoff_contract": None,
        })

    top = qualified[0]
    # Precedence 3: Pareto conflict detection (Science leader vs Lean-tractability leader)
    if user_feedback is None and len(qualified) >= 2:
        for rival in qualified[1:]:
            sci_gap = rival["scientific_validity_score"] - top["scientific_validity_score"]
            lean_gap = top["effective_lean_score"] - rival["effective_lean_score"]
            rev_sci_gap = top["scientific_validity_score"] - rival["scientific_validity_score"]
            rev_lean_gap = rival["effective_lean_score"] - top["effective_lean_score"]
            if (sci_gap >= 2 and lean_gap >= 3) or (rev_sci_gap >= 2 and rev_lean_gap >= 3):
                return _finalize_gate({
                    "gate_action": "AWAIT_USER_DECISION",
                    "ranked_candidates": ranked,
                    "user_prompt_question": (
                        f"Pareto trade-off detected between '{top['proposal_id']}' "
                        f"(sci={top['scientific_validity_score']}, lean={top['effective_lean_score']}) and "
                        f"'{rival['proposal_id']}' (sci={rival['scientific_validity_score']}, "
                        f"lean={rival['effective_lean_score']}). Which plan should enter Lean 4?"
                    )[:420],
                    "revision_directive": None,
                    "lean4_handoff_contract": None,
                })

    # Gate high-token or postulate-layer runs behind user approval if user_feedback wasn't supplied yet
    needs_confirm = (
        top["mathlib_gap_tier"] == "requires_axiom_postulate_layer"
        or top["estimated_lean_token_band"] != "low_under_100k"
    )
    if needs_confirm and user_feedback is None:
        return _finalize_gate({
            "gate_action": "AWAIT_USER_DECISION",
            "ranked_candidates": ranked,
            "user_prompt_question": (
                f"Top candidate '{top['proposal_id']}' requires tier='{top['mathlib_gap_tier']}' and "
                f"budget='{top['estimated_lean_token_band']}'. Approve before launching Lean 4?"
            )[:420],
            "revision_directive": None,
            "lean4_handoff_contract": None,
        })

    return _finalize_gate({
        "gate_action": "PROMOTE_TO_LEAN4",
        "ranked_candidates": ranked,
        "user_prompt_question": None,
        "revision_directive": None,
        "lean4_handoff_contract": _build_handoff(top["proposal_id"], top),
    })


def _run_self_test() -> None:
    # Deliberately declares fixed_parameter `k_a, k_d, N` BEFORE state_variable `theta`
    # to verify role-safe elimination never eliminates `k_a` instead of `theta`!
    sample_proposer = {
        "round_index": 1,
        "frozen_phenomenon_target": {
            "observable_signature": "q : Real -> Real, equilibrium gas uptake for P >= 0",
            "observable_symbol": "q",
            "independent_variable": "P",
            "macroscopic_invariants": ["q(0) = 0", "StrictMonoOn q [0, infty)", "Bounded ceiling"],
            "boundary_regimes": [
                {"variable": "P", "approaches": "0+", "expected_limit_kind": "zero", "expected_behavior": "q -> 0"},
                {"variable": "P", "approaches": "+oo", "expected_limit_kind": "positive_finite", "expected_behavior": "q -> q_max > 0"},
            ],
        },
        "proposals": [
            {
                "proposal_id": "P1_langmuir_site_balance",
                "mechanism_title": "Reversible Monolayer Site Balance",
                "structural_class": "ode_or_kinetic_steady_state",
                "scientific_hypothesis": "Dynamic balance between adsorption on vacant sites and desorption.",
                "state_and_parameters": [
                    {"symbol": "P", "role": "independent", "lean_carrier_type": "Real", "physical_units": "Pa", "si_dimensions": [1, -1, -2, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                    {"symbol": "k_a", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "Pa^-1 s^-1", "si_dimensions": [-1, 1, 1, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                    {"symbol": "k_d", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "s^-1", "si_dimensions": [0, 0, -1, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                    {"symbol": "N", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                    {"symbol": "theta", "role": "state_variable", "lean_carrier_type": "Real", "physical_units": "dimensionless", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": 1.0, "max_inclusive": False}},
                    {"symbol": "q", "role": "observable", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                ],
                "structural_postulates": [
                    {"statement": "Zero net flux at equilibrium", "sympy_lhs": "k_a * P * (1 - theta)", "relation": "==", "sympy_rhs": "k_d * theta"},
                    {"statement": "Macroscopic uptake proportional to occupancy", "sympy_lhs": "q", "relation": "==", "sympy_rhs": "N * theta"},
                ],
                "non_vacuity_witness": [
                    {"symbol": "P", "value": 1.0}, {"symbol": "k_a", "value": 1.0},
                    {"symbol": "k_d", "value": 1.0}, {"symbol": "N", "value": 2.0},
                    {"symbol": "theta", "value": 0.5}, {"symbol": "q", "value": 1.0},
                ],
                "deductive_theorem_spine": ["Unique linear root for theta in [0, 1)", "Filter.Tendsto rational limit atTop"],
                "regime_of_validity": "Isothermal non-interacting monolayer",
                "distinguishing_corollary": "1/q is affine linear in 1/P.",
                "expected_lean_imports": ["Mathlib.Topology.Algebra.Order.LiminfLimsup"],
            },
            {
                "proposal_id": "P2_quadratic_virial_ansatz",
                "mechanism_title": "Quadratic Virial Truncation (Doomed Boundary)",
                "structural_class": "algebraic_conservation_or_symmetry",
                "scientific_hypothesis": "Second-order polynomial pressure expansion.",
                "state_and_parameters": [
                    {"symbol": "P", "role": "independent", "lean_carrier_type": "Real", "physical_units": "Pa", "si_dimensions": [1, -1, -2, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                    {"symbol": "a", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2 Pa^-1", "si_dimensions": [-1, -1, 2, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                    {"symbol": "b", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2 Pa^-2", "si_dimensions": [-2, 0, 4, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                    {"symbol": "q", "role": "observable", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": None, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                ],
                "structural_postulates": [
                    {"statement": "Quadratic truncation", "sympy_lhs": "q", "relation": "==", "sympy_rhs": "a * P - b * P**2"},
                ],
                "non_vacuity_witness": [
                    {"symbol": "P", "value": 1.0}, {"symbol": "a", "value": 2.0}, {"symbol": "b", "value": 1.0}, {"symbol": "q", "value": 1.0},
                ],
                "deductive_theorem_spine": ["Polynomial derivative test", "Asymptotic limit"],
                "regime_of_validity": "Low pressure Taylor expansion",
                "distinguishing_corollary": "Parabolic turnover.",
                "expected_lean_imports": ["Mathlib.Analysis.Polynomial.Basic"],
            },
            {
                "proposal_id": "P3_bad_units_and_fake_import",
                "mechanism_title": "Broken Units & Fake Import Model",
                "structural_class": "continuum_pde_or_asymptotic_reduction",
                "scientific_hypothesis": "Unbalanced dimensional ansatz citing a non-existent package.",
                "state_and_parameters": [
                    {"symbol": "P", "role": "independent", "lean_carrier_type": "Real", "physical_units": "Pa", "si_dimensions": [1, -1, -2, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                    {"symbol": "q", "role": "observable", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                ],
                "structural_postulates": [
                    {"statement": "Dimensionally illegal exponential of raw pressure", "sympy_lhs": "q", "relation": "==", "sympy_rhs": "1 - exp(-P)"},
                ],
                "non_vacuity_witness": [{"symbol": "P", "value": 0.0}, {"symbol": "q", "value": 0.0}],
                "deductive_theorem_spine": ["Exponential decay", "Boundedness"],
                "regime_of_validity": "None",
                "distinguishing_corollary": "Unit-dependent curve.",
                "expected_lean_imports": ["FakePackage.ODE.NonExistentModule"],
            },
        ],
    }

    pre = run_pre_critic_checks(sample_proposer)
    by_id = {c["proposal_id"]: c for c in pre["proposal_checks"]}
    assert by_id["P1_langmuir_site_balance"]["hard_precheck_passed"] is True, by_id["P1_langmuir_site_balance"]
    assert by_id["P1_langmuir_site_balance"]["boundary_regimes_ok"] is True, by_id["P1_langmuir_site_balance"]
    assert by_id["P2_quadratic_virial_ansatz"]["boundary_regimes_ok"] is False
    assert by_id["P2_quadratic_virial_ansatz"]["hard_precheck_passed"] is False
    assert by_id["P3_bad_units_and_fake_import"]["dimensions_ok"] is False
    assert by_id["P3_bad_units_and_fake_import"]["import_tractability_cap"] == 4

    sample_critic = {
        "phenomenon_target_audit": {"is_target_faithful": True, "target_defect_note": None},
        "proposal_audits": [
            {"proposal_id": "P1_langmuir_site_balance", "dimensional_and_regime_consistent": True, "non_circular_and_non_vacuous": True, "scientific_validity_score": 9, "deductive_soundness_score": 9, "lean4_tractability_score": 10, "mathlib_gap_tier": "ready_in_mathlib", "estimated_lean_token_band": "low_under_100k", "primary_failure_or_risk": "Standard positivity side-conditions.", "critic_recommendation": "PROMOTE_CANDIDATE"},
            {"proposal_id": "P2_quadratic_virial_ansatz", "dimensional_and_regime_consistent": False, "non_circular_and_non_vacuous": True, "scientific_validity_score": 3, "deductive_soundness_score": 2, "lean4_tractability_score": 9, "mathlib_gap_tier": "ready_in_mathlib", "estimated_lean_token_band": "low_under_100k", "primary_failure_or_risk": "Diverges to -oo at high P.", "critic_recommendation": "REJECT"},
            {"proposal_id": "P3_bad_units_and_fake_import", "dimensional_and_regime_consistent": False, "non_circular_and_non_vacuous": False, "scientific_validity_score": 1, "deductive_soundness_score": 1, "lean4_tractability_score": 4, "mathlib_gap_tier": "major_missing_theory_blocker", "estimated_lean_token_band": "prohibitive_over_2M", "primary_failure_or_risk": "exp(-P) takes non-dimensionless Pa.", "critic_recommendation": "REJECT"},
        ],
        "user_decision_brief": {
            "headline_recommendation": "Promote P1_langmuir_site_balance: passes SymPy unit, witness, and limit checks with full Mathlib coverage.",
            "tradeoff_note": "Assumes non-interacting monolayer sites.",
            "surviving_shortlist": [{"proposal_id": "P1_langmuir_site_balance", "one_line_verdict": "Verified units + limits; <100k Lean tokens."}],
        },
    }

    decision = run_decision_gate(sample_proposer, pre, sample_critic, user_feedback=None)
    assert decision["gate_action"] == "PROMOTE_TO_LEAN4"
    assert decision["lean4_handoff_contract"]["winning_proposal_id"] == "P1_langmuir_site_balance"
    assert len(decision["lean4_handoff_contract"]["observable_spec_sha256"]) == 64
    print("SELF_TEST_PASSED:", json.dumps(decision, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Deterministic Lean 4 Scientific Triage Gatekeeper")
    parser.add_argument("--self-test", action="store_true", help="Run built-in SymPy & Decision Gate tests")
    args = parser.parse_args()
    if args.self_test:
        _run_self_test()
