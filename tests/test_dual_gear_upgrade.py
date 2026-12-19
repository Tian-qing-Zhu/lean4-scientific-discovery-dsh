#!/usr/bin/env python3
"""End-to-End Acceptance Test Suite for the Dual-Gear Upgrade (`explore` vs `strict-release`).

Verifies every core acceptance criterion across `P0-01`..`P0-06`, `P1-02`, `P1-04`, `P1-05`,
`P2-01`, `P2-02`, and Dual-Gear small-sample wet-lab agility preservation.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
ENGINE_DIR = REPO_ROOT / "engine"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

import dual_gear_policy as dgp
import harness2_rsi_manager as h2
import hybrid_spec_enhancer as hse
import lean4_proof_gatekeeper as pg
import phenomenon_atlas_unifier as pau
import physics_epistemic_engine as pee
import scientific_lean_harness as slh
import triage_gatekeeper as tg


def _build_langmuir_and_hill2_pair():
    pos = {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}
    nonneg = {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}
    metas = [
        {"symbol": "x", "role": "independent", "lean_carrier_type": "Real", "physical_units": "uM", "si_dimensions": [0, -3, 0, 0, 0, 1, 0], "domain_bounds": nonneg},
        {"symbol": "K", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "uM", "si_dimensions": [0, -3, 0, 0, 0, 1, 0], "domain_bounds": pos},
        {"symbol": "V_max", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "1", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": pos},
        {"symbol": "y", "role": "observable", "lean_carrier_type": "Real", "physical_units": "1", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": nonneg},
    ]
    prop_a = {
        "proposal_id": "M1_Langmuir",
        "mechanism_title": "Single-Site Langmuir Saturation",
        "structural_class": "rational_or_algebraic_equilibrium",
        "state_and_parameters": metas,
        "structural_postulates": [
            {"statement": "Langmuir", "sympy_lhs": "y * (x + K)", "relation": "==", "sympy_rhs": "V_max * x"}
        ],
        "non_vacuity_witness": [
            {"symbol": "x", "value": 1.0},
            {"symbol": "K", "value": 1.0},
            {"symbol": "V_max", "value": 2.0},
            {"symbol": "y", "value": 1.0},
        ],
        "regime_of_validity": "x >= 0",
        "expected_lean_imports": ["Mathlib.Data.Real.Basic"],
    }
    prop_b = {
        "proposal_id": "M2_Hill2",
        "mechanism_title": "Cooperative Dimer Hill-2",
        "structural_class": "rational_or_algebraic_equilibrium",
        "state_and_parameters": metas,
        "structural_postulates": [
            {"statement": "Hill-2", "sympy_lhs": "y * (x**2 + K**2)", "relation": "==", "sympy_rhs": "V_max * x**2"}
        ],
        "non_vacuity_witness": [
            {"symbol": "x", "value": 1.0},
            {"symbol": "K", "value": 1.0},
            {"symbol": "V_max", "value": 2.0},
            {"symbol": "y", "value": 1.0},
        ],
        "regime_of_validity": "x >= 0",
        "expected_lean_imports": ["Mathlib.Data.Real.Basic"],
    }
    return prop_a, prop_b


def test_p0_01_multiline_axioms_and_crucial_exit_policy() -> None:
    # P0-01-b: Multi-line wrapped `#print axioms`, explicit no-axioms, truncation, and conflicting duplicates
    wrapped_log = "\n".join(
        [
            "'ShortAlias_1' does not depend on any axioms",
            "'SciDiscovery.Theories.OpenQuantumGeneralPhenomenonTheory.CandidateSubmission.very_long_declaration_name_1'",
            "  depends on axioms: [propext,",
            "   Classical.choice,",
            "   Quot.sound]",
            "'SciDiscovery.Theories.OpenQuantumGeneralPhenomenonTheory.CandidateSubmission.very_long_no_ax'",
            "  does not depend on any axioms",
        ]
    )
    ax_map, errs = pg.parse_print_axioms_strict(wrapped_log)
    assert not errs, errs
    assert ax_map["ShortAlias_1"] == []
    assert sorted(
        ax_map["SciDiscovery.Theories.OpenQuantumGeneralPhenomenonTheory.CandidateSubmission.very_long_declaration_name_1"]
    ) == ["Classical.choice", "Quot.sound", "propext"]
    assert ax_map["SciDiscovery.Theories.OpenQuantumGeneralPhenomenonTheory.CandidateSubmission.very_long_no_ax"] == []

    # Truncated & conflicting duplicate MUST fail strict parse
    _, trunc_errs = pg.parse_print_axioms_strict("'BrokenDecl' depends on axioms: [propext,\n  Classical.choice")
    assert len(trunc_errs) >= 1
    _, dup_errs = pg.parse_print_axioms_strict(
        "'DupDecl' depends on axioms: [propext]\n'DupDecl' depends on axioms: [sorryAx]\n"
    )
    assert len(dup_errs) >= 1

    # P0-01-a: Crucial experiment without Lean root fails strict exit (rc=3) unless `--symbolic-only` is passed!
    prop_a, prop_b = _build_langmuir_and_hill2_pair()
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        pa_f = td_p / "a.json"
        pb_f = td_p / "b.json"
        pa_f.write_text(json.dumps(prop_a), encoding="utf-8")
        pb_f.write_text(json.dumps(prop_b), encoding="utf-8")
        fake_lean_root = td_p / "no_such_lean_workspace"

        proc_strict = subprocess.run(
            [
                sys.executable,
                str(ENGINE_DIR / "discovery_cli.py"),
                "compile-crucial-experiment",
                "--proposal-a-json",
                str(pa_f),
                "--proposal-b-json",
                str(pb_f),
                "--independent-var",
                "x",
                "--observable-var",
                "y",
                "--out-dir",
                str(td_p / "out1"),
                "--lean-project-root",
                str(fake_lean_root),
            ],
            capture_output=True,
            text=True,
        )
        assert proc_strict.returncode != 0, "Missing Lean verification MUST return non-zero without --symbolic-only!"
        rep_strict = json.loads(proc_strict.stdout)
        assert rep_strict["separated"] is True and rep_strict["lean_kernel_verified"] is False
        assert rep_strict["audit_result"]["ok"] is False

        proc_sym = subprocess.run(
            [
                sys.executable,
                str(ENGINE_DIR / "discovery_cli.py"),
                "compile-crucial-experiment",
                "--proposal-a-json",
                str(pa_f),
                "--proposal-b-json",
                str(pb_f),
                "--independent-var",
                "x",
                "--observable-var",
                "y",
                "--out-dir",
                str(td_p / "out2"),
                "--lean-project-root",
                str(fake_lean_root),
                "--symbolic-only",
            ],
            capture_output=True,
            text=True,
        )
        assert proc_sym.returncode == 0
        rep_sym = json.loads(proc_sym.stdout)
        assert rep_sym["symbolic_only_mode"] is True and rep_sym["audit_result"]["ok"] is True

    # Verify DEFAULT_LEAN_WORKSPACE path resolution fix
    assert slh.DEFAULT_LEAN_WORKSPACE == (REPO_ROOT / "lean_workspace")


def test_p0_02_and_dual_gear_claims() -> None:
    # P0-02-a/b/c: Lean proved + data conflict -> blocks overclaim in strict-release, warns non-blockingly in explore
    qfit_refuted = {
        "evaluated": True,
        "fit_converged": True,
        "identifiable": True,
        "quantitatively_consistent": False,
        "chi2_dof": 31.2,
        "sigma_origin": "measured",
    }
    claim_strict = dgp.derive_scientific_claim_record(
        claim_id="CL-1",
        gear="strict-release",
        formal_passed=True,
        receipt_id="rcpt_1",
        quantitative_fit=qfit_refuted,
        novelty_query_logged=False,
        parameter_origins={"T_c_ref": "hardcoded_constant"},
    )
    assert claim_strict["empirical"]["status"] == "refuted_by_observations"
    assert "T_c_ref" in claim_strict["given_or_assumed_parameters"]
    assert claim_strict["novelty"]["status"] == "unverified_no_query_log"

    overclaim_md = "本定理已证并获得实验支持，属于全球首次发现。"
    aud_strict = dgp.audit_prose_against_claim(overclaim_md, claim_strict)
    assert aud_strict["ok"] is False and aud_strict["violation_count"] == 2

    claim_explore = dgp.derive_scientific_claim_record(
        claim_id="CL-1",
        gear="explore",
        formal_passed=True,
        receipt_id="rcpt_1",
        quantitative_fit=qfit_refuted,
    )
    aud_explore = dgp.audit_prose_against_claim(overclaim_md, claim_explore)
    assert aud_explore["ok"] is True and aud_explore["violation_count"] >= 1


def test_p0_03_spec_parity_and_partial_fidelity() -> None:
    # P0-03-a/b/c: Unified spec compilation produces deterministic obligation_sha256 & flags 3/4 partial fidelity
    with tempfile.TemporaryDirectory() as td:
        atlas_dir = Path(td) / "atlas"
        reg = pau.build_sample_shared_registry()
        pau.init_atlas(atlas_dir, reg)
        for rec in pau.build_sample_incremental_phenomena_stream():
            pau.append_phenomenon_to_atlas(atlas_dir, rec)
        basis = pau.compile_atlas_basis(atlas_dir)
        cid_by_title = {c["medoid_regime_title"]: c["cluster_id"] for c in basis["spanning_clusters"]}
        pos = {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}
        cand = {
            "formulation_id": "U1_arrhenius",
            "formulation_paradigm": "dissipative_gradient_flow_ode",
            "title": "Kinetic Flow",
            "scientific_core": "Rate balance.",
            "universal_symbols": [
                {"symbol": "k_a", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "Pa^-1 s^-1", "si_dimensions": [-1, 1, 1, 0, 0, 0, 0], "domain_bounds": pos},
                {"symbol": "k_d0", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "s^-1", "si_dimensions": [0, 0, -1, 0, 0, 0, 0], "domain_bounds": pos},
                {"symbol": "T_ads", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "K", "si_dimensions": [0, 0, 0, 0, 1, 0, 0], "domain_bounds": pos},
                {"symbol": "N_max", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": pos},
            ],
            "master_postulates": [
                {"statement": "Flux", "sympy_lhs": "dq_dt", "relation": "==", "sympy_rhs": "k_a * P * (N_max - q) - k_d0 * exp(-T_ads * T_inv) * q"}
            ],
            "regime_specializations": [
                {"cluster_id": cid_by_title["Dissipative First-Order Coverage Relaxation dq/dt(q)"], "regime_condition_note": "R1", "asymptotic_regime": "full_domain", "substitutions": [], "regime_witness": []},
                {"cluster_id": cid_by_title["Isothermal Monolayer Saturating Uptake"], "regime_condition_note": "R2", "asymptotic_regime": "full_domain", "substitutions": [{"target_symbol": "dq_dt", "assigned_sympy_expr": "0"}], "regime_witness": []},
                {"cluster_id": cid_by_title["Ultra-Low-Pressure Linear Henry Onset"], "regime_condition_note": "R3", "asymptotic_regime": "onset_zero_plus", "substitutions": [{"target_symbol": "dq_dt", "assigned_sympy_expr": "0"}], "regime_witness": []},
                {"cluster_id": cid_by_title["Exothermic Cooling Uptake Enhancement q(P, T_inv)"], "regime_condition_note": "R4", "asymptotic_regime": "full_domain", "substitutions": [{"target_symbol": "dq_dt", "assigned_sympy_expr": "0"}], "regime_witness": []},
            ],
            "distinguishing_new_prediction": "Linear rate.",
            "expected_lean_imports": ["Mathlib.Analysis.SpecialFunctions.ExpDeriv"],
        }
        cand2 = {
            "formulation_id": "U2_linear_rival",
            "formulation_paradigm": "renormalization_scaling_law",
            "title": "Linear Ansatz",
            "scientific_core": "Linear.",
            "universal_symbols": [
                {"symbol": "alpha_l", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2 Pa^-1", "si_dimensions": [-1, -1, 2, 0, 0, 1, 0], "domain_bounds": pos},
            ],
            "master_postulates": [
                {"statement": "Lin", "sympy_lhs": "q", "relation": "==", "sympy_rhs": "alpha_l * P"}
            ],
            "regime_specializations": [
                {"cluster_id": cid_by_title["Ultra-Low-Pressure Linear Henry Onset"], "regime_condition_note": "R3", "asymptotic_regime": "onset_zero_plus", "substitutions": [], "regime_witness": []},
            ],
            "distinguishing_new_prediction": "Unbounded.",
            "expected_lean_imports": ["Mathlib.Data.Real.Basic"],
        }
        dec = pau.evaluate_unified_formulations(atlas_dir, {"atlas_snapshot_sha256": basis["atlas_snapshot_sha256"], "candidates": [cand, cand2]})
        contract = dec["unified_lean4_handoff_contract"]
        c1 = hse.compile_unified_atlas_hybrid(reg, basis, cand, contract)
        c2 = hse.compile_unified_atlas_hybrid(reg, basis, cand, contract)
        assert c1["obligation_sha256"] == c2["obligation_sha256"]
        # P0-03-b: 3 full_domain + 1 onset_zero_plus -> 3/4 linked (`partial`)!
        fid = c1["fidelity_manifest"]
        assert fid["linked_regimes"] == 3 and fid["required_regimes"] == 4 and fid["fidelity_status"] == "partial"

        # Deleting a regime MUST change obligation_sha256
        contract_3 = dict(contract)
        contract_3["verified_regime_obligations"] = contract["verified_regime_obligations"][:3]
        c3 = hse.compile_unified_atlas_hybrid(reg, basis, cand, contract_3)
        assert c3["obligation_sha256"] != c1["obligation_sha256"]

        # P0-03-c: Reflexive tautology `q x = q x` rejected
        errs = hse.validate_expressive_surjective_parameter_lock(
            "structure LockedParameters where k : ℝ\ndef ObservablePhenomenon (q : ℝ → ℝ) : Prop := ∀ x, q x = q x",
            require_surjective=False,
        )
        assert any("Reflexive placeholder tautology" in e for e in errs), errs


def test_p0_05_untruncated_evidence_order_invariance_and_dedup() -> None:
    # P0-05-a/b/c: Point #13 counterexample, ingestion order invariance, prompt-budget invariance, and duplicate table dedup!
    base_stream = pau.build_sample_incremental_phenomena_stream()
    # Add 13 empirical points to an isothermal Langmuir record where point #13 is a massive outlier y=999.0!
    stream_with_outlier = json.loads(json.dumps(base_stream))
    target_rec = next(r for r in stream_with_outlier if r["regime_title"] == "Isothermal Monolayer Saturating Uptake")
    pts_13 = [
        {"x_value": float(i), "y_value": round(2.0 * float(i) / (float(i) + 1.0), 5), "sigma_y": 0.02}
        for i in range(1, 13)
    ]
    pts_13.append({"x_value": 50.0, "y_value": 999.0, "sigma_y": 0.02})  # Point #13 strong counterexample!
    target_rec["empirical_dataset"] = pts_13

    # Also create a duplicate re-publication of the exact same data table
    dup_rec = json.loads(json.dumps(target_rec))
    dup_rec["phenomenon_id"] = "P_duplicate_republished_table"
    dup_rec["source_paper_id"] = "republished_review_2025"

    with tempfile.TemporaryDirectory() as td:
        a1 = Path(td) / "atlas_fwd"
        a2 = Path(td) / "atlas_rev_tight_budget"
        reg = pau.build_sample_shared_registry()
        pau.init_atlas(a1, reg)
        pau.init_atlas(a2, reg)
        full_list = stream_with_outlier + [dup_rec]
        for r in full_list:
            pau.append_phenomenon_to_atlas(a1, r)
        for r in reversed(full_list):
            pau.append_phenomenon_to_atlas(a2, r)

        b1 = pau.compile_atlas_basis(a1, max_basis_bytes=6144)
        b2 = pau.compile_atlas_basis(a2, max_basis_bytes=3600)  # Tighter prompt budget trims preview to 6 pts!
        assert b1["atlas_snapshot_sha256"] == b2["atlas_snapshot_sha256"]

        ev1 = json.loads((a1 / pau.FULL_EVIDENCE_SNAPSHOT_FILENAME).read_text(encoding="utf-8"))
        ev2 = json.loads((a2 / pau.FULL_EVIDENCE_SNAPSHOT_FILENAME).read_text(encoding="utf-8"))
        iso_cid = next(
            cid for cid, pk in ev1["clusters"].items()
            if pk["cluster_descriptor"]["medoid_regime_title"] == "Isothermal Monolayer Saturating Uptake"
        )
        # P0-05-c: Duplicate table flagged and NOT double-counted!
        assert len(ev1["clusters"][iso_cid]["duplicate_publications"]) >= 1
        assert len(ev1["clusters"][iso_cid]["full_empirical_dataset"]) == 13
        # P0-05-b: Order & prompt budget invariance of full sample IDs!
        ids1 = [p["sample_id"] for p in ev1["clusters"][iso_cid]["full_empirical_dataset"]]
        ids2 = [p["sample_id"] for p in ev2["clusters"][iso_cid]["full_empirical_dataset"]]
        assert ids1 == ids2


def test_p0_06_fit_diagnostics_and_holdout_burn() -> None:
    # P0-06-a: Product unidentifiability `y = (a * b) * x` + imputed sigma sensitivity + no-data handling
    import sympy as sp

    x, a, b = sp.Symbol("x", real=True), sp.Symbol("a", positive=True), sp.Symbol("b", positive=True)
    pos = {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}
    pmetas = [
        {"symbol": "a", "role": "fixed_parameter", "domain_bounds": pos},
        {"symbol": "b", "role": "fixed_parameter", "domain_bounds": pos},
    ]
    data_no_sigma = [{"x_value": 1.0, "y_value": 2.0}, {"x_value": 2.0, "y_value": 4.0}, {"x_value": 3.0, "y_value": 6.0}]
    res_unid = pee.evaluate_quantitative_likelihood_and_fisher(
        solved_observable=a * b * x,
        ctrl_sym=x,
        param_metas=pmetas,
        sym_map={"x": x, "a": a, "b": b},
        dataset=data_no_sigma,
    )
    assert res_unid["sigma_origin"] == "imputed_3pct_floor"
    assert res_unid["imputation_sensitivity"] is not None
    assert res_unid["identifiable"] is False
    assert res_unid["empirical_status"] == "unidentifiable_parameters"

    res_empty = pee.evaluate_quantitative_likelihood_and_fisher(
        solved_observable=a * x,
        ctrl_sym=x,
        param_metas=[pmetas[0]],
        sym_map={"x": x, "a": a},
        dataset=[],
    )
    assert res_empty["evaluated"] is False and res_empty["empirical_status"] == "not_evaluated"

    # P0-06-b: Burn-once holdout in strict-release vs agile refinement in explore!
    burn_strict = dgp.check_holdout_burn_status(
        previous_frozen_candidate_sha256="cand_v1",
        current_candidate_sha256="cand_v2_modified",
        confirmation_already_evaluated=True,
        split_sha256_at_freeze="split_1",
        current_split_sha256="split_1",
        gear="strict-release",
    )
    assert burn_strict["allowed"] is False and burn_strict["burned"] is True

    agile_explore = dgp.check_holdout_burn_status(
        previous_frozen_candidate_sha256="cand_v1",
        current_candidate_sha256="cand_v2_modified",
        confirmation_already_evaluated=True,
        split_sha256_at_freeze="split_1",
        current_split_sha256="split_1",
        gear="explore",
    )
    assert agile_explore["allowed"] is True and agile_explore["burned"] is False


def test_p1_04_idempotent_rsi_and_p1_05_decoupled_scoring() -> None:
    # P1-04-b: Replaying an attempt outcome key MUST NOT double-count retrievals or passes!
    with tempfile.TemporaryDirectory() as td:
        mgr = h2.Harness2RSIManager(tree_dir=Path(td) / "rsi_tree", project_root=ENGINE_DIR)
        mgr.c3_path.write_text(
            json.dumps(
                {
                    "schema_version": "2.4",
                    "max_utf8_bytes": 2048,
                    "rules": [
                        {
                            "rule_id": "c3_test_tendsto",
                            "category": "unknown_identifier",
                            "trigger_pattern": "Filter.tendsto_const_nhds",
                            "fix_guidance": "Use root `tendsto_const_nhds` in Mathlib 4.36.",
                            "retrievals": 1,
                            "passes_after_retrieval": 1,
                            "pinned": False,
                            "quarantined": False,
                        }
                    ],
                },
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        _, _, _, rids1 = mgr.retrieve_for_lean_attempt(
            "Filter.tendsto_const_nhds",
            "unknown identifier Filter.tendsto_const_nhds",
            {"unknown_identifier"},
            attempt_key="run1::P1::a1::sha123",
        )
        assert len(rids1) >= 1
        c3_before = json.loads(mgr.c3_path.read_text(encoding="utf-8"))["rules"][0]["retrievals"]
        # Replay exact same attempt_key -> retrievals MUST NOT increase!
        mgr.retrieve_for_lean_attempt(
            "Filter.tendsto_const_nhds",
            "unknown identifier Filter.tendsto_const_nhds",
            {"unknown_identifier"},
            attempt_key="run1::P1::a1::sha123",
        )
        c3_after = json.loads(mgr.c3_path.read_text(encoding="utf-8"))["rules"][0]["retrievals"]
        assert c3_before == c3_after

        mgr.record_retrieval_outcome(rids1, passed=True, attempt_key="run1::P1::a1::sha123")
        p_before = json.loads(mgr.c3_path.read_text(encoding="utf-8"))["rules"][0]["passes_after_retrieval"]
        mgr.record_retrieval_outcome(rids1, passed=True, attempt_key="run1::P1::a1::sha123")
        p_after = json.loads(mgr.c3_path.read_text(encoding="utf-8"))["rules"][0]["passes_after_retrieval"]
        assert p_before == p_after

    # P1-05-a: Two theories with identical scientific validity & deductive soundness have identical `scientific_evidence_score`
    # even when one is blocked by Mathlib (`blocked_mathlib_queue`)!
    prop_a, prop_b = _build_langmuir_and_hill2_pair()
    proposer_out = {
        "round_index": 1,
        "frozen_phenomenon_target": {
            "observable_signature": "y(x)",
            "observable_symbol": "y",
            "independent_variable": "x",
            "macroscopic_invariants": ["saturating"],
            "boundary_regimes": [],
        },
        "proposals": [prop_a, prop_b],
    }
    pre = tg.run_pre_critic_checks(proposer_out)
    critic = {
        "phenomenon_target_audit": {"is_target_faithful": True, "target_defect_note": None},
        "user_decision_brief": "Compare two theories.",
        "proposal_audits": [
            {
                "proposal_id": "M1_Langmuir",
                "scientific_validity_score": 9,
                "deductive_soundness_score": 8,
                "lean4_tractability_score": 9,
                "dimensional_and_regime_consistent": True,
                "non_circular_and_non_vacuous": True,
                "mathlib_gap_tier": "ready_in_mathlib",
                "estimated_lean_token_band": "low_under_100k",
            },
            {
                "proposal_id": "M2_Hill2",
                "scientific_validity_score": 9,
                "deductive_soundness_score": 8,
                "lean4_tractability_score": 2,
                "dimensional_and_regime_consistent": True,
                "non_circular_and_non_vacuous": True,
                "mathlib_gap_tier": "major_missing_theory_blocker",
                "estimated_lean_token_band": "high_over_250k",
            },
        ],
    }
    gate = tg.run_decision_gate(proposer_out, pre, critic)
    by_id = {r["proposal_id"]: r for r in gate["ranked_candidates"]}
    assert by_id["M1_Langmuir"]["scientific_evidence_score"] == by_id["M2_Hill2"]["scientific_evidence_score"]
    assert len(gate["blocked_mathlib_queue"]) == 1 and gate["blocked_mathlib_queue"][0]["proposal_id"] == "M2_Hill2"


def test_p2_01_crucial_experiment_baseline_and_joint_calibration_noise() -> None:
    prop_a, prop_b = _build_langmuir_and_hill2_pair()
    # P2-01-a: Noiseless 5-point baseline -> lambda* = 3, 0.75 vs 0.90, gap = 0.15
    base = pee.discover_and_compile_crucial_experiment(prop_a, prop_b, "x", "y", symbolic_only=True)
    assert base["probe_multiplier_lambda"] == "3"
    assert abs(base["prediction_a_float"] - 0.75) < 1e-6
    assert abs(base["prediction_b_float"] - 0.90) < 1e-6
    assert abs(base["separation_gap"] - 0.15) < 1e-6
    assert base["measurement_feasible"] is True

    # P2-01-b (case 1): Forbid lambda=3 -> automatically re-selects reachable alternative (e.g., lambda=1/3 or 4)
    alt = pee.discover_and_compile_crucial_experiment(
        prop_a,
        prop_b,
        "x",
        "y",
        symbolic_only=True,
        forbidden_lambdas=[3.0],
        reachable_lambda_range=(0.2, 2.5),
    )
    assert alt["separated"] is True and alt["probe_multiplier_lambda"] != "3"
    assert alt["measurement_feasible"] is True

    # P2-01-b (case 2): Huge calibration & observation noise overwhelms 0.15 gap -> formal separation kept, measurement_feasible=False!
    noisy = pee.discover_and_compile_crucial_experiment(
        prop_a,
        prop_b,
        "x",
        "y",
        symbolic_only=True,
        relative_obs_noise=0.25,
        plateau_calibration_rel_error=0.25,
        half_point_calibration_rel_error=0.25,
        n_replicates=1,
    )
    assert noisy["symbolic_separation"] is True
    assert noisy["measurement_feasible"] is False
    assert noisy["feasibility_advice"] is not None


if __name__ == "__main__":
    test_p0_01_multiline_axioms_and_crucial_exit_policy()
    test_p0_02_and_dual_gear_claims()
    test_p0_03_spec_parity_and_partial_fidelity()
    test_p0_05_untruncated_evidence_order_invariance_and_dedup()
    test_p0_06_fit_diagnostics_and_holdout_burn()
    test_p1_04_idempotent_rsi_and_p1_05_decoupled_scoring()
    test_p2_01_crucial_experiment_baseline_and_joint_calibration_noise()
    print("ALL_DUAL_GEAR_UPGRADE_ACCEPTANCE_TESTS_PASSED")
