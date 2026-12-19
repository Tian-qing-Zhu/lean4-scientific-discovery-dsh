#!/usr/bin/env python3
"""Dual-Gear Epistemic Governance, ProofReceipt Custody, Claim Ledger & Impact DAG [TCB].

Implements the Dual-Gear ("Agile Exploration" vs "Strict Publication/Release Audit")
architecture reconciling rapid small-N experimental physics / wet-lab discovery with
publication-grade formal and statistical rigor:

  - `gear = "explore"` (Default for daily wet-lab / exploratory physics & interactive UI):
      * Zero friction on single-batch small-N curves (8-20 points) and iterative residual refinement;
      * Transparently flags imputed errors (`sigma_origin="imputed_3pct_floor"`) & partial asymptotic
        couplings without blocking iterative modelling;
      * Preserves full Zero-Human-in-the-Loop autonomy on expressive higher-order Lean 4 specs.

  - `gear = "strict-release"` (Publication & Formal Library Release Audit):
      * Enforces cryptographic `ProofReceipt` byte-snapshot binding (closes TOCTOU on `commit-theory`);
      * Enforces Claim-level 4-axis governance (`formal`, `fidelity`, `empirical`, `novelty`) and blocks
        overclaiming phrases when empirical evidence is missing/falsified or asymptotic links are partial;
      * Enforces Burn-Once Holdout Confirmation (`development` vs `confirmation` group freeze: viewing
        confirmation results and modifying the candidate burns the holdout split);
      * Requires independent second-reviewer sign-off on hand-written expressive higher-order specs.

  - Shared Pure-Gain Infrastructure (active in BOTH gears):
      * Unified `AuditResult` envelope (`required_checks`, `observed_checks`, `failure_codes`, `evidence_refs`);
      * Two-Strike Stuck-Goal Failure Fingerprinter (`STRATEGY_SWITCH_AND_LEMMA_SPLIT` after 2 identical goals)
        with infrastructure-timeout separation so transient faults never poison RSI tactic win-rates;
      * Typed Dependency Impact DAG (`Evidence -> Assumptions -> Spec -> ProofReceipt -> Empirical -> Claim`)
        for targeted incremental invalidation (`recompute_empirical_only` vs `stale_requires_reproof`).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

VALID_GEARS = ("explore", "strict-release")

OVERCLAIM_PATTERNS: Tuple[Tuple[str, re.Pattern[str], str], ...] = (
    (
        "empirical_support_without_data",
        re.compile(
            r"(?:获得实验支持|已被实验证实|实验数据验证了|独立检验支持|empirically\s+confirmed|experimentally\s+verified|validated\s+by\s+independent\s+experiment)",
            flags=re.IGNORECASE,
        ),
        "Claim asserts experimental confirmation while empirical status is not independently supported.",
    ),
    (
        "full_unification_while_partial",
        re.compile(
            r"(?:全部分区均由同一主方程推出|四区域统一已证|完整推出所有渐近极限|all\s+regimes\s+deduced\s+from\s+one\s+master\s+equation|complete\s+four[- ]regime\s+unification\s+proved)",
            flags=re.IGNORECASE,
        ),
        "Claim asserts full multi-regime master-equation deduction while asymptotic fidelity is partial.",
    ),
    (
        "global_first_discovery_overclaim",
        re.compile(
            r"(?:全球首次发现|世界首创|首次报道的新材料|world['’]?s\s+first\s+discovery|globally\s+unreported\s+discovery)",
            flags=re.IGNORECASE,
        ),
        "Zero retrieval hits or unlogged search cannot authorize 'world's first discovery' wording.",
    ),
)


def normalize_gear(gear: Optional[str]) -> str:
    g = (gear or "explore").strip().lower().replace("_", "-")
    if g in ("strict", "release", "strict-release", "publication"):
        return "strict-release"
    return "explore"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def sha256_canonical(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha256_bytes(raw)


def _now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


# =============================================================================
# 1. UNIFIED `AuditResult` ENVELOPE (`P0-01`)
# =============================================================================
def build_audit_result(
    *,
    command: str,
    gear: str,
    required_checks: Sequence[str],
    observed_checks: Dict[str, bool],
    failure_codes: Optional[Sequence[str]] = None,
    evidence_refs: Optional[Dict[str, str]] = None,
    summary: str = "",
    payload: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Builds a single canonical result envelope consumed identically by CLI, DSH, SDK, and Mac UI."""
    norm_gear = normalize_gear(gear)
    req_list = list(dict.fromkeys(required_checks))
    missing_or_failed = [chk for chk in req_list if not bool(observed_checks.get(chk, False))]
    explicit_failures = list(failure_codes or [])
    for chk in missing_or_failed:
        code = f"CHECK_FAILED_{chk.upper()}"
        if code not in explicit_failures:
            explicit_failures.append(code)
    ok = (len(missing_or_failed) == 0) and (len(explicit_failures) == 0)
    res: Dict[str, Any] = {
        "schema_version": "audit_result.v1",
        "command": command,
        "gear": norm_gear,
        "ok": ok,
        "required_checks": req_list,
        "observed_checks": {k: bool(v) for k, v in observed_checks.items()},
        "failed_required_checks": missing_or_failed,
        "failure_codes": explicit_failures,
        "evidence_refs": dict(evidence_refs or {}),
        "summary": summary,
        "recorded_at": _now_iso(),
    }
    if payload:
        res["payload"] = payload
    return res


# =============================================================================
# 2. CRYPTOGRAPHIC `ProofReceipt` CUSTODY (`P0-04`)
# =============================================================================
def issue_proof_receipt(
    *,
    proposal_id: str,
    is_unified_multi_regime: bool,
    locked_spec_source: str,
    candidate_source: str,
    observable_or_atlas_sha256: str,
    gatekeeper_report: Dict[str, Any],
    tcb_manifest_sha256: str,
    lean_toolchain: str = "lean4",
    fidelity_manifest: Optional[Dict[str, Any]] = None,
    second_reviewer_signed: bool = False,
    receipt_store_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Issues a byte-pinned ProofReceipt on verified snapshot bytes (prevents post-audit TOCTOU edits)."""
    if not gatekeeper_report.get("passed"):
        raise ValueError("Cannot issue ProofReceipt for a failed gatekeeper audit.")

    spec_sha = sha256_text(locked_spec_source)
    cand_sha = sha256_text(candidate_source)
    fid = fidelity_manifest or {
        "fidelity_status": "full",
        "linked_regimes": 1,
        "required_regimes": 1,
        "pending_regimes": [],
        "requires_second_reviewer_signoff": False,
    }
    core_binding = {
        "proposal_id": proposal_id,
        "is_unified_multi_regime": bool(is_unified_multi_regime),
        "locked_spec_sha256": spec_sha,
        "candidate_source_sha256": cand_sha,
        "observable_or_atlas_sha256": observable_or_atlas_sha256,
        "nonvacuity_axioms": sorted(gatekeeper_report.get("nonvacuity_axioms", [])),
        "main_theorem_axioms": sorted(gatekeeper_report.get("main_theorem_axioms", [])),
        "used_physical_postulates": sorted(gatekeeper_report.get("used_physical_postulates", [])),
        "tcb_manifest_sha256": tcb_manifest_sha256,
        "lean_toolchain": lean_toolchain.strip(),
        "fidelity_status": fid.get("fidelity_status", "full"),
    }
    receipt_id = f"rcpt_{proposal_id}_{sha256_canonical(core_binding)[:16]}"
    receipt: Dict[str, Any] = {
        "schema_version": "proof_receipt.v1",
        "receipt_id": receipt_id,
        **core_binding,
        "fidelity_manifest": fid,
        "second_reviewer_signed": bool(second_reviewer_signed),
        "issued_at": _now_iso(),
    }
    receipt["receipt_sha256"] = sha256_canonical(receipt)

    if receipt_store_dir is not None:
        receipt_store_dir.mkdir(parents=True, exist_ok=True)
        snap_dir = receipt_store_dir / receipt_id
        snap_dir.mkdir(parents=True, exist_ok=True)
        (snap_dir / "LockedSpec.lean.snapshot").write_text(locked_spec_source, encoding="utf-8")
        (snap_dir / "CandidateMechanism.lean.snapshot").write_text(candidate_source, encoding="utf-8")
        (snap_dir / "proof_receipt.json").write_text(
            json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        latest_ptr = receipt_store_dir / f"{proposal_id}.latest_receipt.json"
        latest_ptr.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    return receipt


def verify_proof_receipt_for_commit(
    *,
    receipt: Optional[Dict[str, Any]],
    live_locked_spec_source: str,
    live_candidate_source: str,
    expected_tcb_manifest_sha256: str,
    gear: str = "explore",
) -> Dict[str, Any]:
    """Verifies that live workspace bytes & TCB exactly match the audited ProofReceipt."""
    norm_gear = normalize_gear(gear)
    failures: List[str] = []
    if not receipt:
        failures.append("PROOF_RECEIPT_MISSING")
        return {
            "valid": False,
            "gear": norm_gear,
            "failure_codes": failures,
            "reason": "No cryptographic ProofReceipt found for this proposal; run `audit-lean` first.",
        }

    live_spec_sha = sha256_text(live_locked_spec_source)
    live_cand_sha = sha256_text(live_candidate_source)

    if live_spec_sha != receipt.get("locked_spec_sha256"):
        failures.append("LOCKED_SPEC_SNAPSHOT_MISMATCH")
    if live_cand_sha != receipt.get("candidate_source_sha256"):
        failures.append("CANDIDATE_SNAPSHOT_MODIFIED_AFTER_AUDIT")
    if expected_tcb_manifest_sha256 and receipt.get("tcb_manifest_sha256") != expected_tcb_manifest_sha256:
        failures.append("TCB_VERSION_DRIFT_SINCE_AUDIT")

    fid = receipt.get("fidelity_manifest") or {}
    if norm_gear == "strict-release":
        if fid.get("requires_second_reviewer_signoff") and not receipt.get("second_reviewer_signed", False):
            failures.append("EXPRESSIVE_SPEC_MISSING_SECOND_REVIEWER_SIGNOFF")

    if failures:
        return {
            "valid": False,
            "gear": norm_gear,
            "receipt_id": receipt.get("receipt_id"),
            "failure_codes": failures,
            "reason": (
                "Workspace bytes or policy drifted after audit ("
                + ", ".join(failures)
                + "). Re-run `audit-lean` on the current snapshot."
            ),
        }

    return {
        "valid": True,
        "gear": norm_gear,
        "receipt_id": receipt.get("receipt_id"),
        "receipt_sha256": receipt.get("receipt_sha256"),
        "fidelity_status": receipt.get("fidelity_status", "full"),
        "failure_codes": [],
        "reason": "Cryptographic ProofReceipt matches live LockedSpec & CandidateMechanism byte-for-byte.",
    }


# =============================================================================
# 3. CLAIM-LEVEL 4-AXIS LEDGER & ALLOWED WORDING (`P0-02`)
# =============================================================================
def derive_scientific_claim_record(
    *,
    claim_id: str,
    gear: str = "explore",
    revision: int = 1,
    supersedes: Optional[str] = None,
    formal_passed: bool = False,
    receipt_id: Optional[str] = None,
    used_physical_postulates: Optional[Sequence[str]] = None,
    fidelity_manifest: Optional[Dict[str, Any]] = None,
    quantitative_fit: Optional[Dict[str, Any]] = None,
    confirmation_result: Optional[Dict[str, Any]] = None,
    novelty_query_logged: bool = False,
    novelty_zero_hits: bool = False,
    parameter_origins: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Separates mathematical proof status, master-equation fidelity, empirical support, and novelty."""
    norm_gear = normalize_gear(gear)
    postulates = list(used_physical_postulates or [])
    fid = fidelity_manifest or {"fidelity_status": "full", "linked_regimes": 1, "required_regimes": 1, "pending_regimes": []}
    fid_status = fid.get("fidelity_status", "full")
    linked = int(fid.get("linked_regimes", 1))
    required = int(fid.get("required_regimes", 1))
    pending = list(fid.get("pending_regimes", []))

    # Formal axis
    if formal_passed:
        formal_scope = "full_master_deduction" if fid_status == "full" else "listed_slice_properties"
        formal_obj = {
            "status": "proved_conditional_on_postulates" if postulates else "proved",
            "scope": formal_scope,
            "receipt_ref": receipt_id,
            "external_physical_postulates": postulates,
        }
    else:
        formal_obj = {
            "status": "unproved",
            "scope": "none",
            "receipt_ref": None,
            "external_physical_postulates": postulates,
        }

    # Empirical axis
    emp_status = "not_evaluated"
    emp_reason = "no_observations"
    sigma_origin = "none"
    if confirmation_result and confirmation_result.get("status") == "confirmed_holdout":
        emp_status = "independent_confirmation_supported"
        emp_reason = "frozen_holdout_passed"
        sigma_origin = confirmation_result.get("sigma_origin", "measured")
    elif quantitative_fit is not None:
        sigma_origin = quantitative_fit.get("sigma_origin", "measured")
        raw_st = quantitative_fit.get("empirical_status")
        if not quantitative_fit.get("evaluated", False):
            emp_status = "not_evaluated"
            emp_reason = "empty_dataset"
        elif raw_st == "solver_not_converged" or not quantitative_fit.get("fit_converged", True):
            emp_status = "technical_error_not_converged"
            emp_reason = quantitative_fit.get("stop_reason", "solver_not_converged")
        elif raw_st == "unidentifiable_parameters" or not quantitative_fit.get("identifiable", True):
            emp_status = "insufficient_evidence_unidentifiable"
            emp_reason = "fisher_rank_or_condition_deficient"
        elif not quantitative_fit.get("quantitatively_consistent", True):
            emp_status = "refuted_by_observations"
            emp_reason = f"chi2_dof={quantitative_fit.get('chi2_dof')}"
        else:
            if sigma_origin != "measured" and norm_gear == "strict-release":
                emp_status = "backtest_consistent_imputed_sigma"
                emp_reason = "sigma_imputed_requires_measured_errors_for_confirmation"
            else:
                emp_status = "backtest_consistent"
                emp_reason = f"chi2_dof={quantitative_fit.get('chi2_dof')}"

    # Parameter origin audit (`measured` | `derived` | `calibrated` | `assumed` | `hardcoded_constant`)
    p_origins = dict(parameter_origins or {})
    assumed_or_given = [k for k, v in p_origins.items() if v in ("assumed", "unknown", "hardcoded_constant", "given")]

    # Novelty axis
    if not novelty_query_logged:
        novelty_obj = {"status": "unverified_no_query_log", "can_claim_unreported_in_sources": False}
    elif novelty_zero_hits:
        novelty_obj = {"status": "not_found_in_queried_sources", "can_claim_unreported_in_sources": True}
    else:
        novelty_obj = {"status": "prior_related_records_found", "can_claim_unreported_in_sources": False}

    # Rule-derived allowed wording (zh & en)
    zh_parts: List[str] = []
    en_parts: List[str] = []
    forbidden_tags: List[str] = ["global_first_discovery_overclaim"]

    if formal_passed:
        post_note_zh = f"（依赖外部物理公设 {postulates}）" if postulates else ""
        post_note_en = f" (conditional on postulates {postulates})" if postulates else ""
        if fid_status == "full":
            zh_parts.append(f"已在给定条件下完成形式化证明，所列 {linked}/{required} 个分区均已建立与主方程的推导关联{post_note_zh}。")
            en_parts.append(f"Formally proved under stated conditions with all {linked}/{required} regimes linked to the master equation{post_note_en}.")
        else:
            zh_parts.append(
                f"已证明列出的分区切片性质（{linked}/{required} 个分区已建立主方程推导关联，待补极限关联：{pending}）{post_note_zh}。"
            )
            en_parts.append(
                f"Proved listed slice properties ({linked}/{required} regimes linked to master equation; pending limit links: {pending}){post_note_en}."
            )
            forbidden_tags.append("full_unification_while_partial")
    else:
        zh_parts.append("尚未完成 Lean 4 内核形式化证明（当前仅为符号/启发式候选）。")
        en_parts.append("Not yet kernel-verified in Lean 4 (symbolic/heuristic candidate only).")
        forbidden_tags.append("full_unification_while_partial")

    if emp_status == "independent_confirmation_supported":
        zh_parts.append("冻结盲测确认集独立检验支持该模型预测。")
        en_parts.append("Independent frozen confirmation dataset supports the model predictions.")
    elif emp_status in ("backtest_consistent", "backtest_consistent_imputed_sigma"):
        imp_zh = "（误差棒含估算插补，待实测误差复核）" if sigma_origin != "measured" else ""
        zh_parts.append(f"开发集数据回测在适用域内定量一致{imp_zh}，但尚未经独立盲测集确认。")
        en_parts.append("Development backtest is quantitatively consistent within domain, pending independent holdout confirmation.")
        forbidden_tags.append("empirical_support_without_data")
    elif emp_status == "refuted_by_observations":
        zh_parts.append("⚠️ 现有观测数据与该模型定量冲突（仅保留为条件数学定理，严禁表述为获得实验支持）。")
        en_parts.append("Observations conflict quantitatively with this model (retained solely as a conditional mathematical theorem; empirical support claims forbidden).")
        forbidden_tags.append("empirical_support_without_data")
    elif emp_status == "insufficient_evidence_unidentifiable":
        zh_parts.append("现有数据下参数结构不可辨识（证据不足，不能算作实证通过或科学反例）。")
        en_parts.append("Parameters are unidentifiable under current data (insufficient evidence; neither confirmed nor refuted).")
        forbidden_tags.append("empirical_support_without_data")
    elif emp_status == "technical_error_not_converged":
        zh_parts.append("数值拟合未达收敛判据（技术运行未收敛，不计为实证支持或反例）。")
        en_parts.append("Numerical solver did not converge (technical failure; neither empirical support nor refutation).")
        forbidden_tags.append("empirical_support_without_data")
    else:
        zh_parts.append("尚未输入实测观测数据（纯理论推论 / 待实验检验预测）。")
        en_parts.append("Not yet evaluated against empirical observations (theoretical deduction / testable prediction).")
        forbidden_tags.append("empirical_support_without_data")

    if assumed_or_given:
        zh_parts.append(f"参数 {assumed_or_given} 为给定/假设常量，不得包装为独立求解预测值。")
        en_parts.append(f"Parameters {assumed_or_given} are given/assumed inputs and cannot be presented as predicted outputs.")

    return {
        "schema_version": "claim.v1",
        "claim_id": claim_id,
        "revision": int(revision),
        "supersedes": supersedes,
        "gear": norm_gear,
        "formal": formal_obj,
        "fidelity": {
            "status": fid_status,
            "linked": linked,
            "required": required,
            "pending": pending,
        },
        "empirical": {
            "status": emp_status,
            "reason": emp_reason,
            "sigma_origin": sigma_origin,
        },
        "novelty": novelty_obj,
        "parameter_origins": p_origins,
        "given_or_assumed_parameters": assumed_or_given,
        "forbidden_overclaim_categories": sorted(set(forbidden_tags)),
        "allowed_claim_zh": " ".join(zh_parts),
        "allowed_claim_en": " ".join(en_parts),
        "recorded_at": _now_iso(),
    }


def audit_prose_against_claim(prose_text: str, claim_record: Dict[str, Any]) -> Dict[str, Any]:
    """Audits outgoing report prose against `claim_record`. Blocks overclaims in `strict-release`, warns in `explore`."""
    gear = normalize_gear(claim_record.get("gear"))
    forbidden = set(claim_record.get("forbidden_overclaim_categories", []))
    violations: List[Dict[str, str]] = []

    for cat, pat, msg in OVERCLAIM_PATTERNS:
        if cat in forbidden:
            m = pat.search(prose_text or "")
            if m:
                violations.append(
                    {
                        "category": cat,
                        "matched_phrase": m.group(0),
                        "message": msg,
                    }
                )

    ok = (len(violations) == 0) if gear == "strict-release" else True
    return {
        "ok": ok,
        "gear": gear,
        "enforced_blocking": gear == "strict-release",
        "violation_count": len(violations),
        "violations": violations,
        "recommended_safe_header_zh": claim_record.get("allowed_claim_zh", ""),
    }


# =============================================================================
# 4. BURN-ONCE HOLDOUT CONFIRMATION MANAGER (`P0-06`, Strict Gear)
# =============================================================================
def partition_and_freeze_evidence_groups(
    records: Sequence[Dict[str, Any]],
    *,
    group_key: str = "source_group_id",
    holdout_fraction: float = 0.34,
) -> Dict[str, Any]:
    """Deterministically splits multi-group records into `development` vs `confirmation` by group hash.

    Small-N / single-group wet-lab datasets (< 3 distinct source groups) are explicitly tagged
    `small_sample_mode = True` (`leave_one_group_out_only`) and never pretend to have an independent holdout.
    """
    groups: Dict[str, List[Dict[str, Any]]] = {}
    for idx, row in enumerate(records):
        gid = str(row.get(group_key) or row.get("source_paper_id") or row.get("batch_id") or "default_single_batch")
        groups.setdefault(gid, []).append({**row, "_row_index": idx})

    sorted_gids = sorted(groups.keys(), key=lambda g: sha256_text(f"split_v1::{g}"))
    if len(sorted_gids) < 3:
        dev_rows = [r for g in sorted_gids for r in groups[g]]
        return {
            "schema_version": "evidence_split.v1",
            "small_sample_mode": True,
            "independent_holdout_available": False,
            "distinct_source_groups": len(sorted_gids),
            "development_group_ids": sorted_gids,
            "confirmation_group_ids": [],
            "development_records": dev_rows,
            "confirmation_records_locked": [],
            "split_sha256": sha256_canonical({"dev": sorted_gids, "conf": []}),
            "policy_note": (
                "Fewer than 3 independent source/batch groups: agile exploration & leave-group backtest allowed, "
                "but independent confirmation claims are disabled until a new experimental batch is collected."
            ),
        }

    n_conf = max(1, int(round(len(sorted_gids) * holdout_fraction)))
    conf_gids = sorted(sorted_gids[:n_conf])
    dev_gids = sorted(sorted_gids[n_conf:])
    dev_rows = [r for g in dev_gids for r in groups[g]]
    conf_rows = [r for g in conf_gids for r in groups[g]]
    return {
        "schema_version": "evidence_split.v1",
        "small_sample_mode": False,
        "independent_holdout_available": True,
        "distinct_source_groups": len(sorted_gids),
        "development_group_ids": dev_gids,
        "confirmation_group_ids": conf_gids,
        "development_records": dev_rows,
        "confirmation_records_locked": conf_rows,
        "split_sha256": sha256_canonical({"dev": dev_gids, "conf": conf_gids}),
        "policy_note": "Confirmation groups isolated from proposer/search summaries; single-use burn policy active in strict-release gear.",
    }


def check_holdout_burn_status(
    *,
    previous_frozen_candidate_sha256: Optional[str],
    current_candidate_sha256: str,
    confirmation_already_evaluated: bool,
    split_sha256_at_freeze: Optional[str],
    current_split_sha256: str,
    gear: str = "strict-release",
) -> Dict[str, Any]:
    """Enforces `P0-06-b`: modifying a candidate or data split after viewing confirmation burns the holdout."""
    norm_gear = normalize_gear(gear)
    if norm_gear == "explore":
        return {
            "allowed": True,
            "burned": False,
            "gear": "explore",
            "status": "explore_iterative_refinement_permitted",
        }

    if split_sha256_at_freeze and split_sha256_at_freeze != current_split_sha256:
        return {
            "allowed": False,
            "burned": True,
            "gear": "strict-release",
            "failure_code": "CONFIRMATION_SPLIT_ALTERED_AFTER_FREEZE",
            "status": "rejected_split_changed",
        }

    if (
        confirmation_already_evaluated
        and previous_frozen_candidate_sha256 is not None
        and previous_frozen_candidate_sha256 != current_candidate_sha256
    ):
        return {
            "allowed": False,
            "burned": True,
            "gear": "strict-release",
            "failure_code": "HOLDOUT_BURNED_BY_POST_CONFIRMATION_MODEL_EDIT",
            "status": "burned_demoted_to_development",
        }

    return {
        "allowed": True,
        "burned": False,
        "gear": "strict-release",
        "status": "eligible_for_blind_confirmation",
    }


# =============================================================================
# 5. TWO-STRIKE STUCK-GOAL FINGERPRINTER & FAILURE CLASSIFIER (`P1-04`)
# =============================================================================
_INFRA_FAULT_PATTERNS = re.compile(
    r"(?:timed?\s*out|TimeoutExpired|No such file or directory|resource temporarily unavailable|"
    r"connection reset|503 Service Unavailable|killed by signal|out of memory)",
    flags=re.IGNORECASE,
)

_COUNTEREXAMPLE_PATTERNS = re.compile(
    r"(?:counterexample|falsified|evaluates to false|0\s*<\s*0|1\s*<\s*0|contradiction in numeric witness)",
    flags=re.IGNORECASE,
)


def classify_and_fingerprint_attempt_failure(
    *,
    locked_spec_sha256: str,
    gatekeeper_report: Dict[str, Any],
    parsed_diagnostics: Sequence[Dict[str, Any]],
    previous_fingerprints: Sequence[str],
    stuck_threshold: int = 2,
) -> Dict[str, Any]:
    """Classifies Lean/audit failure into `(tactic_stuck | counterexample | infra_fault | policy_violation)`
    and triggers a mandatory strategy switch when the exact same unsolved goal repeats `stuck_threshold` times.
    """
    raw_err = "\n".join(gatekeeper_report.get("errors", []))
    status = str(gatekeeper_report.get("status", "UNKNOWN"))

    if _INFRA_FAULT_PATTERNS.search(raw_err):
        return {
            "failure_kind": "infrastructure_fault",
            "counts_against_rsi_win_rate": False,
            "recommended_action": "BOUNDED_INFRA_RETRY",
            "goal_fingerprint": f"infra::{sha256_text(status)[:12]}",
            "consecutive_identical_goals": 0,
            "switch_strategy_triggered": False,
            "strategy_switch_directive": None,
        }

    if _COUNTEREXAMPLE_PATTERNS.search(raw_err):
        return {
            "failure_kind": "explicit_counterexample",
            "counts_against_rsi_win_rate": False,
            "recommended_action": "SAVE_COUNTEREXAMPLE_AND_REVISE_HYPOTHESIS",
            "goal_fingerprint": f"cex::{sha256_text(raw_err[:400])[:12]}",
            "consecutive_identical_goals": 1,
            "switch_strategy_triggered": True,
            "strategy_switch_directive": (
                "STOP TACTIC RETRIES: An explicit mathematical/numerical counterexample was encountered. "
                "Record the counterexample witness and revise the candidate mechanism or domain bounds."
            ),
        }

    # Normalize unsolved goal states + error categories (stripping ephemeral line numbers & nonces)
    norm_goals: List[str] = []
    cats: List[str] = []
    for d in parsed_diagnostics:
        cats.append(str(d.get("category", "general")))
        gs = str(d.get("goal_state") or d.get("headline") or "").strip()
        gs_clean = re.sub(r"_GatekeeperAudit_[0-9a-f]+", "_Audit", gs)
        gs_clean = re.sub(r"\s+", " ", gs_clean)
        if gs_clean:
            norm_goals.append(gs_clean[:240])

    if not norm_goals:
        norm_goals.append(re.sub(r"\s+", " ", raw_err[:240]))

    fp_payload = {
        "spec": locked_spec_sha256[:16],
        "status": status,
        "categories": sorted(set(cats)),
        "goals": norm_goals[:4],
    }
    fp = f"goal_{sha256_canonical(fp_payload)[:16]}"

    consecutive = 1
    for prev in reversed(list(previous_fingerprints)):
        if prev == fp:
            consecutive += 1
        else:
            break

    triggered = consecutive >= max(2, int(stuck_threshold))
    directive: Optional[str] = None
    if triggered:
        directive = (
            f"MANDATORY STRATEGY SWITCH (Two-Strike Stuck-Goal Guard: identical unsolved goal `{fp}` "
            f"occurred {consecutive} consecutive times):\n"
            "  1. DO NOT repeat the previous monolithic tactic block (`nlinarith` / `simp` / `ring` on raw fractions).\n"
            "  2. Decompose the goal into explicit intermediate `have h_step : ...` helper lemmas (e.g., clear denominators "
            "with `field_simp [ne_of_gt h_den]`, prove denominator positivity separately, or switch to an explicit `calc` chain)."
        )

    return {
        "failure_kind": "unsolved_proof_goal",
        "counts_against_rsi_win_rate": True,
        "recommended_action": "SWITCH_PROOF_STRATEGY_OR_SPLIT_LEMMA" if triggered else "LOCALIZED_LEMMA_REPAIR",
        "goal_fingerprint": fp,
        "consecutive_identical_goals": consecutive,
        "switch_strategy_triggered": triggered,
        "strategy_switch_directive": directive,
    }


# =============================================================================
# 6. TYPED DEPENDENCY DAG & TARGETED INVALIDATION (`P2-02`)
# =============================================================================
def compute_dependency_impact(
    previous_snapshot: Dict[str, str],
    current_snapshot: Dict[str, str],
) -> Dict[str, Any]:
    """Determines exactly which downstream artifacts become stale when upstream evidence or specs change.

    Keys inspected:
      - `evidence_sha256`: raw empirical observations / units / sigma
      - `assumptions_sha256`: physical assumptions & domain bounds entering Lean spec
      - `locked_spec_sha256`: compiled Lean 4 specification
      - `proof_receipt_sha256`: verified theorem ProofReceipt
    """
    ev_changed = previous_snapshot.get("evidence_sha256") != current_snapshot.get("evidence_sha256")
    assump_changed = previous_snapshot.get("assumptions_sha256") != current_snapshot.get("assumptions_sha256")
    spec_changed = previous_snapshot.get("locked_spec_sha256") != current_snapshot.get("locked_spec_sha256")

    if assump_changed or spec_changed:
        return {
            "impact_level": "stale_requires_reproof_and_empirical",
            "reuse_existing_lean_theorem": False,
            "recompute_lean_proof": True,
            "recompute_empirical_fit": True,
            "regenerate_claim_and_report": True,
            "carry_over_old_empirical_status": False,
            "withdraw_from_default_retrieval": True,
            "reason": "Assumptions or Lean LockedSpec boundary conditions changed; formal proof and downstream claims must be re-verified.",
        }

    if ev_changed:
        return {
            "impact_level": "recompute_empirical_and_report_only",
            "reuse_existing_lean_theorem": True,
            "recompute_lean_proof": False,
            "recompute_empirical_fit": True,
            "regenerate_claim_and_report": True,
            "carry_over_old_empirical_status": False,
            "withdraw_from_default_retrieval": False,
            "reason": "Only empirical observations changed while assumptions and LockedSpec are unchanged; reuse Lean theorem and recompute empirical status from scratch.",
        }

    return {
        "impact_level": "up_to_date",
        "reuse_existing_lean_theorem": True,
        "recompute_lean_proof": False,
        "recompute_empirical_fit": False,
        "regenerate_claim_and_report": False,
        "carry_over_old_empirical_status": True,
        "withdraw_from_default_retrieval": False,
        "reason": "All upstream evidence, assumptions, and formal specifications match exact pinned hashes.",
    }


def _run_self_test() -> None:
    # 1. ProofReceipt TOCTOU check (`P0-04-a`)
    fake_rep = {
        "passed": True,
        "nonvacuity_axioms": ["propext"],
        "main_theorem_axioms": ["Classical.choice", "Quot.sound", "propext"],
        "used_physical_postulates": [],
    }
    rcpt = issue_proof_receipt(
        proposal_id="P1",
        is_unified_multi_regime=False,
        locked_spec_source="def Spec := True",
        candidate_source="theorem main : True := trivial",
        observable_or_atlas_sha256="a" * 64,
        gatekeeper_report=fake_rep,
        tcb_manifest_sha256="b" * 64,
    )
    ok_check = verify_proof_receipt_for_commit(
        receipt=rcpt,
        live_locked_spec_source="def Spec := True",
        live_candidate_source="theorem main : True := trivial",
        expected_tcb_manifest_sha256="b" * 64,
        gear="strict-release",
    )
    assert ok_check["valid"] is True
    tampered_check = verify_proof_receipt_for_commit(
        receipt=rcpt,
        live_locked_spec_source="def Spec := True",
        live_candidate_source="theorem main : True := trivial -- 1 byte edit",
        expected_tcb_manifest_sha256="b" * 64,
        gear="strict-release",
    )
    assert tampered_check["valid"] is False
    assert "CANDIDATE_SNAPSHOT_MODIFIED_AFTER_AUDIT" in tampered_check["failure_codes"]

    # 2. Claim separation (`P0-02-a`: Lean proved + data refuted -> blocks "获得实验支持" in strict-release)
    claim = derive_scientific_claim_record(
        claim_id="C-01",
        gear="strict-release",
        formal_passed=True,
        receipt_id=rcpt["receipt_id"],
        fidelity_manifest={"fidelity_status": "partial", "linked_regimes": 3, "required_regimes": 4, "pending_regimes": ["R4_inf"]},
        quantitative_fit={"evaluated": True, "fit_converged": True, "identifiable": True, "quantitatively_consistent": False, "chi2_dof": 28.4},
    )
    assert claim["empirical"]["status"] == "refuted_by_observations"
    bad_prose = audit_prose_against_claim("该理论已通过 Lean 证明并获得实验支持，且四区域统一已证。", claim)
    assert bad_prose["ok"] is False and bad_prose["violation_count"] == 2

    # 3. Two-Strike Stuck-Goal & Infra separation (`P1-04-a`)
    f1 = classify_and_fingerprint_attempt_failure(
        locked_spec_sha256="c" * 64,
        gatekeeper_report={"status": "TYPECHECK_FAILED", "errors": ["unsolved goals ⊢ 0 < k * x"]},
        parsed_diagnostics=[{"category": "unsolved_tactic_goal", "goal_state": "⊢ 0 < k * x"}],
        previous_fingerprints=[],
    )
    assert not f1["switch_strategy_triggered"]
    f2 = classify_and_fingerprint_attempt_failure(
        locked_spec_sha256="c" * 64,
        gatekeeper_report={"status": "TYPECHECK_FAILED", "errors": ["unsolved goals ⊢ 0 < k * x"]},
        parsed_diagnostics=[{"category": "unsolved_tactic_goal", "goal_state": "⊢ 0 < k * x"}],
        previous_fingerprints=[f1["goal_fingerprint"]],
    )
    assert f2["switch_strategy_triggered"] is True
    f_infra = classify_and_fingerprint_attempt_failure(
        locked_spec_sha256="c" * 64,
        gatekeeper_report={"status": "TYPECHECK_FAILED", "errors": ["TimeoutExpired after 180s"]},
        parsed_diagnostics=[],
        previous_fingerprints=[f1["goal_fingerprint"]],
    )
    assert f_infra["failure_kind"] == "infrastructure_fault" and not f_infra["counts_against_rsi_win_rate"]

    # 4. Dependency impact (`P2-02-a/b`)
    imp_data_only = compute_dependency_impact(
        {"evidence_sha256": "e1", "assumptions_sha256": "a1", "locked_spec_sha256": "s1"},
        {"evidence_sha256": "e2", "assumptions_sha256": "a1", "locked_spec_sha256": "s1"},
    )
    assert imp_data_only["reuse_existing_lean_theorem"] is True and imp_data_only["recompute_empirical_fit"] is True
    imp_spec = compute_dependency_impact(
        {"evidence_sha256": "e1", "assumptions_sha256": "a1", "locked_spec_sha256": "s1"},
        {"evidence_sha256": "e1", "assumptions_sha256": "a1", "locked_spec_sha256": "s2"},
    )
    assert imp_spec["reuse_existing_lean_theorem"] is False and imp_spec["recompute_lean_proof"] is True
    print("DUAL_GEAR_POLICY_SELF_TEST_PASSED")


if __name__ == "__main__":
    import sys

    if "--self-test" in sys.argv:
        _run_self_test()
