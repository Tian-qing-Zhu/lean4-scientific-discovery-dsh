#!/usr/bin/env python3
"""Dual-Mode Stage 1.5 Specification Enhancer (`v2.4.0-hybrid`) — Zero TCB Mutation.

Wraps `lean4_spec_compiler.py` from the outside (keeping all 8 `IMMUTABLE_TCB_FILES`
100% byte-identical!) to deliver the best of both `v2.4` and `v2.2.1`:

  1. Upgrades `v2.4` Deterministic Fast-Track Compilation (`0` LLM tokens):
     - Enforces Joint Multi-Regime `LockedMasterPostulate` Coupling inside
       `ExpectedUnifiedExplanationType`: every `full_domain` regime slice
       `SliceObs m (k - 1)` is kernel-locked to satisfy `LockedMasterPostulate (paramProj m)`
       under valid ambient cross-section parameters, closing the patchwork-slice loophole.
     - Compiles non-integer rational `onset_power_exponent` (`p/q > 0`, e.g. `t^(1/2)`
       diffusion or fractional Freundlich `P^(1/n)`) via `Real.rpow` instead of dropping it.
     - Compiles second-order geometry invariants (`inflection_s_curve` superlinear chord
       witness, ray-slope sublinearity on `q(0)=0` concave laws, and optional strict
       `StrictConcaveOn` / `StrictConvexOn` from `Mathlib.Analysis.Convex.Function`).

  2. Automatic Expressive-Track Fallback (`--spec-mode auto|fast|expressive`):
     - When a scientific model uses higher-order mathematical operators outside the
       1D elementary SymPy AST emitter (variational functionals, `HasDerivAt` flows,
       multi-argument operators, matrix/spectral/measure spaces) or when `expressive`
       is explicitly requested, cleanly signals `DISPATCH_EXPRESSIVE_ASTRA_FORMALIZER`
       while enforcing `v2.4`'s `Function.Surjective` parameter-cone anti-collapse guard.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import sympy as sp

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lean4_proof_gatekeeper as pg
import lean4_spec_compiler as sc
import phenomenon_atlas_unifier as pau
import physics_epistemic_engine as pee
import triage_gatekeeper as tg


def _inject_extra_observable_fields(
    spec_source: str,
    pred_name: str,
    ctrl_domain_set: str,
    ctrl_bounds: Dict[str, Any],
    boundary_regimes: List[Dict[str, Any]],
    geometry_invariants: Optional[Dict[str, Any]],
    curvature_lock: str = "auto",
) -> Tuple[str, bool]:
    """Injects fractional `Real.rpow` onset and second-order curvature invariants into `pred_name`."""
    geom = geometry_invariants or {}
    extra_fields: List[str] = []
    needs_convex_import = False

    # 1. Fractional power-law onset (`rat_a.q != 1`, dropped by upstream `lean4_spec_compiler.py`)
    onset = geom.get("onset_power_exponent")
    if onset is not None:
        rat_a = sp.Rational(str(onset))
        if rat_a > 0 and rat_a.q != 1:
            exp_lean = sc._num_to_lean_real(rat_a)
            extra_fields.append(
                f"  onset_fractional_scaling : ∃ K_onset : ℝ, (0 : ℝ) < K_onset ∧ "
                f"Filter.Tendsto (fun x : ℝ => q x / Real.rpow x {exp_lean}) "
                f"(nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds K_onset)"
            )

    # 2. Second-order curvature / S-curve inflection geometry
    sec_reg = geom.get("second_derivative_regime", "unspecified")
    has_zero_at_origin = any(
        r.get("approaches") == "0+"
        and r.get("expected_limit_kind") == "zero"
        and ctrl_bounds.get("min_value") == 0
        and ctrl_bounds.get("min_inclusive", True)
        for r in boundary_regimes
    )

    if curvature_lock != "off" and sec_reg != "unspecified":
        if sec_reg == "inflection_s_curve":
            # Cooperative S-curve witness: strictly increasing secant ray slope near onset
            extra_fields.append(
                "  s_curve_superlinear_onset : ∃ x₁ x₂ : ℝ, (0 : ℝ) < x₁ ∧ x₁ < x₂ ∧ q x₁ / x₁ < q x₂ / x₂"
            )
        elif curvature_lock == "strict":
            cmap = {
                "strictly_concave": "StrictConcaveOn",
                "concave": "ConcaveOn",
                "strictly_convex": "StrictConvexOn",
                "convex": "ConvexOn",
            }
            if sec_reg in cmap:
                needs_convex_import = True
                extra_fields.append(
                    f"  curvature_domain : {cmap[sec_reg]} ℝ ({ctrl_domain_set}) q"
                )
        elif curvature_lock == "auto":
            # In `auto` mode, if `q(0) = 0` and strictly concave on `[0, infty)`, lock strictly
            # diminishing secant ray slope `q x₂ / x₂ < q x₁ / x₁` (rules out linear & S-curves!)
            if sec_reg == "strictly_concave" and has_zero_at_origin:
                extra_fields.append(
                    "  sublinear_ray_concavity : ∀ x₁ x₂ : ℝ, (0 : ℝ) < x₁ → x₁ < x₂ → q x₂ / x₂ < q x₁ / x₁"
                )
            elif sec_reg == "strictly_convex" and has_zero_at_origin:
                extra_fields.append(
                    "  superlinear_ray_convexity : ∀ x₁ x₂ : ℝ, (0 : ℝ) < x₁ → x₁ < x₂ → q x₁ / x₁ < q x₂ / x₂"
                )

    if not extra_fields:
        return spec_source, False

    # Locate `structure <pred_name> (q : ℝ → ℝ) : Prop where` block and append fields
    pattern = re.compile(
        rf"(structure\s+{re.escape(pred_name)}\s+\(q\s*:\s*ℝ\s*→\s*ℝ\)\s*:\s*Prop\s+where\n(?:  [^\n]+\n?)+)"
    )
    m = pattern.search(spec_source)
    if not m:
        return spec_source, False

    old_block = m.group(1).rstrip("\n")
    # Remove fallback `well_defined_on_domain` if real fields are now injected
    filtered_lines = [
        ln for ln in old_block.splitlines() if "well_defined_on_domain :" not in ln
    ]
    new_block = "\n".join(filtered_lines + extra_fields) + "\n"
    updated = spec_source[: m.start(1)] + new_block + spec_source[m.end(1) :]
    return updated, needs_convex_import


def _ensure_import(spec_source: str, module_name: str) -> str:
    imp_line = f"import {module_name}"
    if imp_line in spec_source:
        return spec_source
    return re.sub(r"(^import [^\n]+)", rf"{imp_line}\n\1", spec_source, count=1, flags=re.MULTILINE)


def _build_unified_regime_coupling_prop(
    idx: int,
    cluster: Dict[str, Any],
    spec_entry: Dict[str, Any],
    reg_syms: List[Dict[str, Any]],
    univ_syms: List[Dict[str, Any]],
) -> Optional[str]:
    """Builds the Lean 4 proposition coupling `SliceObs m (idx - 1)` to `LockedMasterPostulate (paramProj m)`.

    Enforced for every `full_domain` regime slice where `primary_control_variable != observable_symbol`,
    closing the patchwork loophole where unrelated functions could inhabit `SliceObs m k`.
    """
    asym = spec_entry.get("asymptotic_regime", "full_domain")
    if asym != "full_domain":
        return None

    ctrl_name = cluster["primary_control_variable"]
    obs_name = cluster.get("primary_observable") or cluster["observable_symbol"]
    if ctrl_name == obs_name:
        return None

    all_syms = reg_syms + univ_syms
    sym_meta_by_name = {s["symbol"]: s for s in all_syms}
    sym_map = {s["symbol"]: sp.Symbol(s["symbol"], real=True) for s in all_syms}
    fixed_names = {s["symbol"] for s in univ_syms if s["role"] == "fixed_parameter"}

    subs_raw = {
        sub["target_symbol"]: sub["assigned_sympy_expr"]
        for sub in spec_entry.get("substitutions", [])
    }

    # Base symbol render map for expressions inside substitutions
    render_map: Dict[str, str] = {}
    for s in reg_syms:
        sname = s["symbol"]
        if sname == ctrl_name:
            render_map[sname] = "x"
        elif sname == obs_name:
            render_map[sname] = f"(SliceObs m ({idx - 1} : ℕ) x)"
        else:
            render_map[sname] = sname
    for pm in fixed_names:
        render_map[pm] = f"(paramProj m).{pm}"

    # Ambient registry variables held fixed during this 1D slice experiment
    ambient_binders: List[str] = []
    ambient_props: List[str] = []
    compiled_subs: Dict[str, str] = {}

    for target_sym, expr_str in subs_raw.items():
        ast = tg._parse_expr(expr_str, sym_map)
        compiled_subs[target_sym] = sc.sympy_to_lean4_expr(ast, render_map)

    postulate_args: List[str] = []
    for s in reg_syms:
        sname = s["symbol"]
        if sname == ctrl_name:
            postulate_args.append("x")
        elif sname == obs_name:
            postulate_args.append(f"(SliceObs m ({idx - 1} : ℕ) x)")
        elif sname in compiled_subs:
            postulate_args.append(f"({compiled_subs[sname]})")
        else:
            ambient_binders.append(f"({sname} : ℝ)")
            _, a_prop, _ = sc.compile_domain_bounds_lean(sname, s["domain_bounds"])
            if a_prop is not None:
                ambient_props.append(f"({a_prop})")
            postulate_args.append(sname)

    _, ctrl_prop, _ = sc.compile_domain_bounds_lean("x", sym_meta_by_name[ctrl_name]["domain_bounds"])
    ctrl_quant = f"∀ x : ℝ, ({ctrl_prop}) → " if ctrl_prop else "∀ x : ℝ, "
    call_str = f"LockedMasterPostulate (paramProj m) {' '.join(postulate_args)}"
    inner_univ = f"({ctrl_quant}{call_str})"

    if ambient_binders:
        bind_str = " ".join(ambient_binders)
        if ambient_props:
            props_str = " ∧ ".join(ambient_props)
            return f"(∃ {bind_str}, {props_str} ∧ {inner_univ})"
        return f"(∃ {bind_str}, {inner_univ})"
    return inner_univ


def compile_single_phenomenon_hybrid(
    proposal: Dict[str, Any],
    frozen_target: Dict[str, Any],
    handoff_contract: Dict[str, Any],
    geometry_invariants: Optional[Dict[str, Any]] = None,
    audited_postulate_decls: Optional[List[str]] = None,
    spec_mode: str = "auto",
    curvature_lock: str = "auto",
    equilibrium_mode: str = "auto",
) -> Dict[str, Any]:
    """Dual-mode single-phenomenon spec compiler (`auto` | `fast` | `expressive`) + Variational Phase-Transition Mode."""
    if spec_mode == "expressive":
        return {
            "compiled": False,
            "track": "expressive_astra_required",
            "reason": "Explicit `--spec-mode expressive` requested by caller.",
        }

    eff_eq_mode = (
        proposal.get("equilibrium_mode")
        if equilibrium_mode == "auto"
        else equilibrium_mode
    ) or ("variational_minima" if proposal.get("free_energy_sympy_expr") else "unique_steady_state")

    if eff_eq_mode in ("variational_minima", "bifurcation_manifold"):
        try:
            v_spec, v_stub = pee.compile_variational_landau_spec(proposal, frozen_target)
            v_sha = hashlib.sha256(v_spec.encode("utf-8")).hexdigest()
            return {
                "compiled": True,
                "track": "deterministic_variational_v2_5_physics",
                "equilibrium_mode": eff_eq_mode,
                "obligation_sha256": v_sha,
                "fidelity_manifest": {
                    "fidelity_status": "full",
                    "linked_regimes": 1,
                    "required_regimes": 1,
                    "linked_regime_ids": [proposal.get("proposal_id", "variational")],
                    "pending_regimes": [],
                    "requires_second_reviewer_signoff": False,
                },
                "locked_spec_lean": v_spec,
                "candidate_stub_lean": v_stub,
            }
        except Exception as exc:
            if spec_mode == "fast":
                raise
            return {
                "compiled": False,
                "track": "expressive_astra_required",
                "reason": f"Variational/bifurcation model requires higher-order Astra formalizer ({exc}).",
            }

    # Detect non-Real higher-order carrier types up front
    non_real_carriers = [
        f"{s['symbol']}:{s.get('lean_carrier_type')}"
        for s in proposal.get("state_and_parameters", [])
        if s.get("lean_carrier_type", "Real") not in ("Real", "ℝ")
    ]
    if non_real_carriers:
        if spec_mode == "fast":
            raise ValueError(f"Non-Real carrier types require `--spec-mode auto|expressive`: {non_real_carriers}")
        return {
            "compiled": False,
            "track": "expressive_astra_required",
            "reason": f"Higher-order Lean carrier types detected ({non_real_carriers}); routing to Astra spec-formalizer.",
        }

    try:
        spec_lean, cand_stub = sc.compile_single_phenomenon_spec(
            proposal=proposal,
            frozen_target=frozen_target,
            handoff_contract=handoff_contract,
            geometry_invariants=geometry_invariants,
            audited_postulate_decls=audited_postulate_decls,
        )
        indep_name = frozen_target["independent_variable"]
        ctrl_meta = next(s for s in proposal["state_and_parameters"] if s["symbol"] == indep_name)
        ctrl_set, _, _ = sc.compile_domain_bounds_lean("x", ctrl_meta["domain_bounds"])
        spec_lean, need_conv = _inject_extra_observable_fields(
            spec_source=spec_lean,
            pred_name="ObservablePhenomenon",
            ctrl_domain_set=ctrl_set,
            ctrl_bounds=ctrl_meta["domain_bounds"],
            boundary_regimes=frozen_target["boundary_regimes"],
            geometry_invariants=geometry_invariants,
            curvature_lock=curvature_lock,
        )
        if need_conv:
            spec_lean = _ensure_import(spec_lean, "Mathlib.Analysis.Convex.Function")

        obl_summary = {
            "kind": "single_phenomenon",
            "proposal_id": proposal.get("proposal_id"),
            "independent_variable": indep_name,
            "observable_symbol": frozen_target["observable_symbol"],
            "ctrl_bounds": ctrl_meta["domain_bounds"],
            "boundary_regimes": frozen_target["boundary_regimes"],
            "geometry_invariants": geometry_invariants,
            "curvature_lock": curvature_lock,
            "equilibrium_mode": eff_eq_mode,
            "spec_sha256": hashlib.sha256(spec_lean.encode("utf-8")).hexdigest(),
        }
        obl_sha = hashlib.sha256(json.dumps(obl_summary, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        return {
            "compiled": True,
            "track": "deterministic_fast_v2_4_plus",
            "obligation_sha256": obl_sha,
            "fidelity_manifest": {
                "fidelity_status": "full",
                "linked_regimes": 1,
                "required_regimes": 1,
                "linked_regime_ids": [proposal.get("proposal_id", "single")],
                "pending_regimes": [],
                "requires_second_reviewer_signoff": False,
            },
            "locked_spec_lean": spec_lean,
            "candidate_stub_lean": cand_stub,
        }
    except Exception as exc:
        if spec_mode == "fast":
            raise
        return {
            "compiled": False,
            "track": "expressive_astra_required",
            "reason": f"Model exceeds 1D algebraic AST compiler ({exc}); auto-routing to Astra xhigh spec-formalizer.",
        }


def compile_unified_atlas_hybrid(
    registry: Dict[str, Any],
    basis: Dict[str, Any],
    winning_candidate: Dict[str, Any],
    unified_contract: Dict[str, Any],
    audited_postulate_decls: Optional[List[str]] = None,
    spec_mode: str = "auto",
    curvature_lock: str = "auto",
    couple_master_postulate: bool = True,
) -> Dict[str, Any]:
    """Dual-mode multi-regime unified spec compiler (`auto` | `fast` | `expressive`) with Master-Postulate Lock."""
    if spec_mode == "expressive":
        return {
            "compiled": False,
            "track": "expressive_astra_required",
            "reason": "Explicit `--spec-mode expressive` requested by caller.",
        }

    all_syms = list(registry["canonical_symbols"]) + list(winning_candidate["universal_symbols"])
    non_real_carriers = [
        f"{s['symbol']}:{s.get('lean_carrier_type')}"
        for s in all_syms
        if s.get("lean_carrier_type", "Real") not in ("Real", "ℝ")
    ]
    if non_real_carriers:
        if spec_mode == "fast":
            raise ValueError(f"Non-Real carrier types require `--spec-mode auto|expressive`: {non_real_carriers}")
        return {
            "compiled": False,
            "track": "expressive_astra_required",
            "reason": f"Higher-order Lean carrier types detected ({non_real_carriers}); routing to Astra unified-spec-formalizer.",
        }

    try:
        spec_lean, cand_stub = sc.compile_unified_atlas_spec(
            registry=registry,
            basis=basis,
            winning_candidate=winning_candidate,
            unified_contract=unified_contract,
            audited_postulate_decls=audited_postulate_decls,
        )

        reg_syms = list(registry["canonical_symbols"])
        univ_syms = list(winning_candidate["universal_symbols"])
        sym_meta_by_name = {s["symbol"]: s for s in all_syms}
        cluster_by_id = {c["cluster_id"]: c for c in basis["spanning_clusters"]}
        spec_by_cid = {s["cluster_id"]: s for s in winning_candidate["regime_specializations"]}
        obligations = unified_contract["verified_regime_obligations"]

        any_convex = False
        coupled_conjuncts: List[str] = []
        coupled_regime_count = 0
        linked_regime_ids: List[str] = []
        pending_regime_ids: List[str] = []
        per_regime_manifest: List[Dict[str, Any]] = []

        for idx, ob in enumerate(obligations, 1):
            cid = ob["cluster_id"]
            r_ident = ob["regime_ident"]
            cl = cluster_by_id[cid]
            sp_entry = spec_by_cid.get(cid, {})
            asym = sp_entry.get("asymptotic_regime", "full_domain")

            ctrl_name = cl["primary_control_variable"]
            ctrl_meta = sym_meta_by_name[ctrl_name]
            ctrl_set, _, _ = sc.compile_domain_bounds_lean("x", ctrl_meta["domain_bounds"])

            eff_boundaries = (
                [b for b in cl["boundary_regimes"] if b["approaches"] == "0+"]
                if asym == "onset_zero_plus"
                else cl["boundary_regimes"]
            )
            eff_geom = (
                {
                    "first_derivative_sign": "unspecified",
                    "second_derivative_regime": "unspecified",
                    "onset_power_exponent": cl["geometry_invariants"].get("onset_power_exponent"),
                }
                if asym == "onset_zero_plus"
                else cl["geometry_invariants"]
            )

            spec_lean, need_c = _inject_extra_observable_fields(
                spec_source=spec_lean,
                pred_name=f"RegimePhenomenon_{idx}",
                ctrl_domain_set=ctrl_set,
                ctrl_bounds=ctrl_meta["domain_bounds"],
                boundary_regimes=eff_boundaries,
                geometry_invariants=eff_geom,
                curvature_lock=curvature_lock,
            )
            any_convex = any_convex or need_c

            phenom_term = f"RegimePhenomenon_{idx} (SliceObs m ({idx - 1} : ℕ))"
            coupling_prop = (
                _build_unified_regime_coupling_prop(idx, cl, sp_entry, reg_syms, univ_syms)
                if couple_master_postulate
                else None
            )
            if coupling_prop is not None:
                coupled_regime_count += 1
                linked_regime_ids.append(cid)
                coupled_conjuncts.append(f"({r_ident} m → {coupling_prop} ∧ {phenom_term})")
            else:
                pending_regime_ids.append(f"{cid}:{asym}")
                coupled_conjuncts.append(f"({r_ident} m → {phenom_term})")

            per_regime_manifest.append(
                {
                    "cluster_id": cid,
                    "regime_ident": r_ident,
                    "control_variable": ctrl_name,
                    "observable_symbol": cl.get("primary_observable"),
                    "domain_bounds": ctrl_meta["domain_bounds"],
                    "asymptotic_regime": asym,
                    "coupled_to_master_postulate": coupling_prop is not None,
                }
            )

        if any_convex:
            spec_lean = _ensure_import(spec_lean, "Mathlib.Analysis.Convex.Function")

        if couple_master_postulate and coupled_regime_count > 0:
            regime_params_str = " ".join(f"({ob['regime_ident']} : M → Prop)" for ob in obligations)
            coupled_conj_str = " ∧\n      ".join(coupled_conjuncts)
            new_exp_block = (
                "/-- Joint Multi-Regime Unification Obligation (v2.4+ Master-Postulate Coupled):\n"
                "    1. Surjective projection `paramProj` onto `LockedMasterParameters` (anti-collapse),\n"
                "    2. Pointwise satisfaction of `LockedMasterPostulate (paramProj m)` across every full-domain slice,\n"
                "    3. Simultaneous deduction of every compiled `RegimePhenomenon_k` slice from ONE shared `M`. -/\n"
                f"def ExpectedUnifiedExplanationType (M : Type) (SliceObs : M → ℕ → ℝ → ℝ) {regime_params_str} : Prop :=\n"
                "  ∃ paramProj : M → LockedMasterParameters, Function.Surjective paramProj ∧\n"
                "    (∀ m : M,\n"
                f"      {coupled_conj_str})"
            )
            spec_lean = re.sub(
                r"/--\s*Joint Multi-Regime Unification Obligation:.*?def ExpectedUnifiedExplanationType.*?(?=\n\n|\nnamespace AuditedPostulates|\nend LockedSpec)",
                new_exp_block,
                spec_lean,
                flags=re.DOTALL,
            )
            cand_stub = cand_stub.replace(
                "refine ⟨⟨id, Function.surjective_id⟩, ?_⟩",
                "refine ⟨id, Function.surjective_id, ?_⟩",
            )

        req_total = len(obligations)
        fid_status = "full" if (coupled_regime_count == req_total and req_total > 0) else "partial"
        obl_summary = {
            "kind": "unified_multi_regime",
            "formulation_id": winning_candidate.get("formulation_id"),
            "curvature_lock": curvature_lock,
            "couple_master_postulate": couple_master_postulate,
            "regimes": per_regime_manifest,
            "spec_sha256": hashlib.sha256(spec_lean.encode("utf-8")).hexdigest(),
        }
        obl_sha = hashlib.sha256(json.dumps(obl_summary, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        return {
            "compiled": True,
            "track": "deterministic_fast_v2_4_plus",
            "obligation_sha256": obl_sha,
            "coupled_full_domain_regimes": coupled_regime_count,
            "fidelity_manifest": {
                "fidelity_status": fid_status,
                "linked_regimes": coupled_regime_count,
                "required_regimes": req_total,
                "linked_regime_ids": linked_regime_ids,
                "pending_regimes": pending_regime_ids,
                "requires_second_reviewer_signoff": False,
            },
            "locked_spec_lean": spec_lean,
            "candidate_stub_lean": cand_stub,
        }
    except Exception as exc:
        if spec_mode == "fast":
            raise
        return {
            "compiled": False,
            "track": "expressive_astra_required",
            "reason": f"Master theory exceeds 1D algebraic AST compiler ({exc}); auto-routing to Astra xhigh unified-spec-formalizer.",
        }


def validate_expressive_surjective_parameter_lock(spec_source: str, require_surjective: bool = True) -> List[str]:
    """Ensures Astra-authored Expressive `LockedSpec.lean` also enforces `Function.Surjective` parameter-cone lock
    and rejects reflexive tautology placeholders (`q x = q x` / `:= True`) (`P0-03-c`)."""
    errors: List[str] = []
    if require_surjective:
        audit = pee.audit_expressive_spec_fidelity(spec_source)
        errors.extend(audit["errors"])
    stripped = pg.strip_lean_comments_and_strings(spec_source)
    if re.search(r"\b([A-Za-z_][A-Za-z0-9_']*)\s+x\s*=\s*\1\s+x\b", stripped):
        errors.append("Reflexive placeholder tautology (`f x = f x`) detected inside LockedSpec obligation (`P0-03-c`).")
    if re.search(r"def\s+(?:ObservablePhenomenon|RegimePhenomenon_\d+|LockedMasterPostulate)\b[^:=\n]*:=\s*True\b", stripped):
        errors.append("Degenerate `:= True` placeholder detected inside LockedSpec obligation (`P0-03-c`).")
    return errors


def _run_self_test() -> None:
    # 1. Single-phenomenon fractional onset (`x^(1/2)`) + S-curve inflection (`inflection_s_curve`)
    target = {
        "observable_signature": "q : Real -> Real",
        "observable_symbol": "q",
        "independent_variable": "P",
        "macroscopic_invariants": ["StrictMonoOn q [0, infty)"],
        "boundary_regimes": [
            {"variable": "P", "approaches": "0+", "expected_limit_kind": "zero", "expected_behavior": "0"},
            {"variable": "P", "approaches": "+oo", "expected_limit_kind": "positive_finite", "expected_behavior": "sat"},
        ],
    }
    pos_inc = {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}
    pos_strict = {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}
    prop = {
        "proposal_id": "P_coop_frac",
        "mechanism_title": "Fractional Cooperative Binding",
        "structural_class": "ode_or_kinetic_steady_state",
        "scientific_hypothesis": "Test fractional & S-curve.",
        "state_and_parameters": [
            {"symbol": "P", "role": "independent", "lean_carrier_type": "Real", "physical_units": "Pa", "si_dimensions": [1, -1, -2, 0, 0, 0, 0], "domain_bounds": pos_inc},
            {"symbol": "K_c", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "Pa", "si_dimensions": [1, -1, -2, 0, 0, 0, 0], "domain_bounds": pos_strict},
            {"symbol": "q_m", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": pos_strict},
            {"symbol": "q", "role": "observable", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": pos_inc},
        ],
        "structural_postulates": [
            {"statement": "Law", "sympy_lhs": "q * (P**2 + K_c**2)", "relation": "==", "sympy_rhs": "q_m * P**2"}
        ],
        "expected_lean_imports": [],
    }
    handoff = {
        "winning_proposal_id": "P_coop_frac",
        "observable_spec_sha256": tg.canonical_observable_sha256(target),
        "requires_postulate_linter": False,
    }
    geom = {
        "first_derivative_sign": "strictly_positive",
        "second_derivative_regime": "inflection_s_curve",
        "onset_power_exponent": 0.5,
    }
    res_s = compile_single_phenomenon_hybrid(prop, target, handoff, geom, spec_mode="auto")
    assert res_s["compiled"] is True
    assert "onset_fractional_scaling" in res_s["locked_spec_lean"]
    assert "Real.rpow" in res_s["locked_spec_lean"]
    assert "s_curve_superlinear_onset" in res_s["locked_spec_lean"]

    # 2. Automatic Expressive-Track fallback when non-Real / higher-order operator appears
    prop_pde = json.loads(json.dumps(prop))
    prop_pde["structural_postulates"][0]["sympy_rhs"] = "Derivative(q, P)"
    res_exp = compile_single_phenomenon_hybrid(prop_pde, target, handoff, geom, spec_mode="auto")
    assert res_exp["compiled"] is False and res_exp["track"] == "expressive_astra_required"

    print("HYBRID_SPEC_ENHANCER_SELF_TEST_PASSED")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="v2.4.0-hybrid Dual-Mode Spec Enhancer")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    if args.self_test:
        _run_self_test()
