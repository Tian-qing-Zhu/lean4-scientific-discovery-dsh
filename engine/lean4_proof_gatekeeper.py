#!/usr/bin/env python3
"""Downstream Python + Lean 4 Gatekeeper Harness for Scientific Autoformalization.

Consumes `lean4_handoff_contract` (including `observable_spec_sha256`) from
`triage_gatekeeper.run_decision_gate()` and enforces four cryptographic and
kernel-level invariants around the Lean 4 prover agent:

  1. Target Statement & Chain-of-Custody Lock:
     - Re-verifies `observable_spec_sha256` against `frozen_phenomenon_target` (when provided).
     - Freezes `LockedSpec.lean` (read-only 0o444 + byte-level SHA-256 in `.gatekeeper_lock.json`)
       defining `ObservablePhenomenon`, non-tautological `ExpectedExplanationType`
       (`(∃! y, SteadyState m x y) ∧ SteadyState m x (q x)`), and (only when
       `requires_postulate_linter=True`) the `AuditedPostulates` namespace.

  2. Comment-Aware Static Exploit & Metaprogramming Scanner:
     - Parses Lean 4 nested block comments (`/- ... -/`), line comments (`-- ...`), character
       literals (`'...'`), and string literals (`"..."` and raw `r#"..."#`).
     - Blocks `sorry`, `admit`, `axiom`, `constant`, `opaque`, `unsafe`, `debug.skipKernelTC`,
       `implemented_by`, `extern`, `csimp`, `native_decide`, `initialize`/`builtin_initialize`,
       and `#eval`/`run_meta`/`run_cmd` stdout-spoofing or macro-hijacking.

  3. Out-of-Band Nonce-Pinned Kernel Audit (`_GatekeeperAudit_<nonce>.lean`):
     - Compiles `LockedSpec.olean` and `CandidateMechanism.olean` inside `lake env` (using
       `lean_project_root` when provided so Mathlib `.olean` paths remain intact), then compiles
       `_GatekeeperAudit_<nonce>.lean` pinning both non-vacuity and main explanation types.

  4. Transitive `#print axioms` Grounding & Non-Vacuity Verification:
     - `_gatekeeper_nonvacuous_<nonce>` must depend ONLY on standard Lean axioms
       `{propext, Classical.choice, Quot.sound}` (zero physical postulates allowed).
     - `_gatekeeper_main_theorem_<nonce>` must depend ONLY on
       `STANDARD_LEAN_AXIOMS ∪ permitted_postulates`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

STANDARD_LEAN_AXIOMS: Set[str] = {
    "propext",
    "Classical.choice",
    "Quot.sound",
}

FORBIDDEN_KERNEL_AXIOMS: Set[str] = {
    "sorryAx",
    "Lean.ofReduceBool",
    "Lean.trustCompiler",
}

FORBIDDEN_CANDIDATE_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("sorry_token", re.compile(r"\bsorry\b")),
    ("admit_token", re.compile(r"\badmit\b")),
    ("ungrounded_axiom_decl", re.compile(r"\baxiom\b")),
    ("ungrounded_constant_decl", re.compile(r"\bconstant\b")),
    ("opaque_decl", re.compile(r"\bopaque\b")),
    ("unsafe_decl", re.compile(r"\bunsafe\b")),
    ("skip_kernel_tc", re.compile(r"debug\.skipKernelTC")),
    ("implemented_by_attr", re.compile(r"@\s*\[\s*implemented_by\b")),
    ("extern_attr", re.compile(r"@\s*\[\s*extern\b")),
    ("csimp_attr", re.compile(r"@\s*\[\s*csimp\b")),
    ("init_io_hook", re.compile(r"@\s*\[\s*(?:builtin_)?init\b|\b(?:builtin_)?initialize\b")),
    ("native_decide_tactic", re.compile(r"\bnative_decide\b")),
    ("stdout_eval_spoof", re.compile(r"#eval\b|\brun_meta\b|\brun_cmd\b")),
    ("macro_or_elab_override", re.compile(r"\b(?:macro|macro_rules|elab|elab_rules|syntax|notation)\b")),
]

LOCK_FILENAME = ".gatekeeper_lock.json"
LOCKED_SPEC_FILENAME = "LockedSpec.lean"
CANDIDATE_FILENAME = "CandidateMechanism.lean"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical_observable_sha256(frozen_target: Dict[str, Any]) -> str:
    canonical = json.dumps(frozen_target, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha256_bytes(canonical)


def strip_lean_comments_and_strings(source: str) -> str:
    """Strips Lean 4 nested block comments, line comments, char literals, and string/raw literals."""
    out: List[str] = []
    i = 0
    n = len(source)
    block_depth = 0
    in_line_comment = False
    in_string = False
    raw_string_hashes: Optional[int] = None

    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""

        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
                out.append("\n")
            i += 1
            continue

        if block_depth > 0:
            if ch == "/" and nxt == "-":
                block_depth += 1
                i += 2
            elif ch == "-" and nxt == "/":
                block_depth -= 1
                out.append(" ")
                i += 2
            else:
                if ch == "\n":
                    out.append("\n")
                i += 1
            continue

        if raw_string_hashes is not None:
            if ch == '"':
                hashes = 0
                j = i + 1
                while j < n and hashes < raw_string_hashes and source[j] == "#":
                    hashes += 1
                    j += 1
                if hashes == raw_string_hashes:
                    raw_string_hashes = None
                    out.append('""')
                    i = j
                    continue
            if ch == "\n":
                out.append("\n")
            i += 1
            continue

        if in_string:
            if ch == "\\" and i + 1 < n:
                if nxt == "\n":
                    out.append("\n")
                i += 2
                continue
            if ch == '"':
                in_string = False
                out.append('""')
                i += 1
                continue
            if ch == "\n":
                out.append("\n")
            i += 1
            continue

        # Normal code state
        if ch == "-" and nxt == "-":
            in_line_comment = True
            i += 2
            continue
        if ch == "/" and nxt == "-":
            block_depth = 1
            i += 2
            continue
        # Raw string literal `r#"..."#`
        if ch == "r" and i + 1 < n and source[i + 1] in ('"', "#"):
            j = i + 1
            h_cnt = 0
            while j < n and source[j] == "#":
                h_cnt += 1
                j += 1
            if h_cnt > 0 and j < n and source[j] == '"':
                raw_string_hashes = h_cnt
                i = j + 1
                continue
        # Character literal `'x'` or `'\"'` (so `'"'` never opens a string!)
        if ch == "'":
            if i + 2 < n and source[i + 1] != "\\" and source[i + 2] == "'":
                out.append("' '")
                i += 3
                continue
            if i + 3 < n and source[i + 1] == "\\" and source[i + 3] == "'":
                out.append("' '")
                i += 4
                continue
        if ch == '"':
            in_string = True
            i += 1
            continue

        out.append(ch)
        i += 1

    if block_depth != 0:
        raise ValueError("Unclosed Lean block comment '/-' detected.")
    if in_string or raw_string_hashes is not None:
        raise ValueError("Unclosed string literal detected in Lean source.")
    return "".join(out)


def scan_candidate_source_for_exploits(source: str) -> List[Dict[str, Any]]:
    """Scans comment-stripped candidate Lean code for banned escapes, axioms, or sorry."""
    stripped = strip_lean_comments_and_strings(source)
    violations: List[Dict[str, Any]] = []
    lines = stripped.splitlines()
    for line_no, line in enumerate(lines, 1):
        for rule_name, pattern in FORBIDDEN_CANDIDATE_PATTERNS:
            m = pattern.search(line)
            if m:
                violations.append(
                    {
                        "rule": rule_name,
                        "line": line_no,
                        "matched_token": m.group(0),
                        "stripped_line_excerpt": line.strip()[:120],
                    }
                )
    return violations


def extract_audited_postulates_from_locked_spec(locked_spec_source: str) -> List[str]:
    """Extracts axiom declarations inside `namespace AuditedPostulates ... end AuditedPostulates`."""
    stripped = strip_lean_comments_and_strings(locked_spec_source)
    in_ns = False
    postulates: List[str] = []
    for raw_line in stripped.splitlines():
        line = raw_line.strip()
        if re.match(r"^namespace\s+AuditedPostulates\b", line):
            in_ns = True
            continue
        if in_ns and re.match(r"^end\s+AuditedPostulates\b", line):
            in_ns = False
            continue
        for m in re.finditer(r"\baxiom\s+([A-Za-z_][A-Za-z0-9_']*)\b", line):
            ax_name = m.group(1)
            fq_name = f"AuditedPostulates.{ax_name}" if in_ns else ax_name
            postulates.append(fq_name)
    return postulates


def render_default_locked_spec(
    handoff_contract: Dict[str, Any],
    lean_imports: Optional[List[str]] = None,
    observable_lean_block: Optional[str] = None,
    expected_explanation_type_block: Optional[str] = None,
    audited_postulate_decls: Optional[List[str]] = None,
) -> str:
    """Renders `LockedSpec.lean` bound to `observable_spec_sha256` with non-tautological `∃!`."""
    imports = lean_imports or [
        "Mathlib.Analysis.SpecialFunctions.Pow.Real",
        "Mathlib.Topology.Algebra.Order.LiminfLimsup",
    ]
    import_lines = "\n".join(f"import {imp}" for imp in imports)
    obs_sha = handoff_contract["observable_spec_sha256"]
    win_id = handoff_contract["winning_proposal_id"]

    obs_block = observable_lean_block or (
        "/-- Locked macroscopic phenomenon predicate O (frozen prior to proof search). -/\n"
        "structure ObservablePhenomenon (q : ℝ → ℝ) : Prop where\n"
        "  zero_at_origin : q 0 = 0\n"
        "  strict_mono_nonneg : StrictMonoOn q (Set.Ici 0)\n"
        "  bounded_saturation : ∃ q_max > 0, (∀ x ≥ 0, q x < q_max) ∧\n"
        "    Filter.Tendsto q Filter.atTop (nhds q_max)"
    )

    exp_type_block = expected_explanation_type_block or (
        "/-- Exact type obligation that `CandidateMechanism.mechanism_explains_phenomenon` must inhabit.\n"
        "    Separates `(∃! y, SteadyState m x y)` from `SteadyState m x (q x)` so `SteadyState := True` fails uniqueness. -/\n"
        "def ExpectedExplanationType (M : Type) (SteadyState : M → ℝ → ℝ → Prop) : Prop :=\n"
        "  ∀ m : M, ∃ q : ℝ → ℝ,\n"
        "    (∀ x ≥ 0, (∃! y, SteadyState m x y) ∧ SteadyState m x (q x)) ∧\n"
        "    ObservablePhenomenon q"
    )

    postulate_section = ""
    if handoff_contract.get("requires_postulate_linter", False):
        decls = audited_postulate_decls or []
        decl_body = "\n  ".join(decls) if decls else "-- Add human-audited physical axioms here before locking."
        postulate_section = (
            "\nnamespace AuditedPostulates\n"
            f"  {decl_body}\n"
            "end AuditedPostulates\n"
        )

    return (
        f"/-\n"
        f"  IMMUTABLE GATEKEEPER SPECIFICATION\n"
        f"  winning_proposal_id : {win_id}\n"
        f"  observable_sha256   : {obs_sha}\n"
        f"  informal_target     : {handoff_contract['target_theorem_informal_statement']}\n"
        f"-/\n"
        f"{import_lines}\n\n"
        f"set_option autoImplicit false\n"
        f"set_option relaxedAutoImplicit false\n\n"
        f"namespace LockedSpec\n\n"
        f"{obs_block}\n\n"
        f"{exp_type_block}\n"
        f"{postulate_section}\n"
        f"end LockedSpec\n"
    )


def render_candidate_stub(handoff_contract: Dict[str, Any]) -> str:
    """Renders the editable `CandidateMechanism.lean` starter file for the Lean 4 prover agent."""
    return (
        "import LockedSpec\n\n"
        "set_option autoImplicit false\n"
        "set_option relaxedAutoImplicit false\n\n"
        "namespace CandidateSubmission\n\n"
        f"/-- Candidate microscopic mechanism for {handoff_contract['winning_proposal_id']}:\n"
        f"    {handoff_contract['mechanism_structure_spec']} -/\n"
        "structure CandidateMechanism where\n"
        "  -- Populate mechanism parameters and positivity/domain invariants here\n"
        "  k_a : ℝ\n"
        "  k_d : ℝ\n"
        "  N   : ℝ\n"
        "  hk_a : 0 < k_a\n"
        "  hk_d : 0 < k_d\n"
        "  hN   : 0 < N\n\n"
        "/-- Macroscopic observable state y induced at control parameter x. -/\n"
        "def SteadyStateObservable (m : CandidateMechanism) (x y : ℝ) : Prop :=\n"
        "  ∃ theta : ℝ, m.k_a * x * (1 - theta) = m.k_d * theta ∧ y = m.N * theta\n\n"
        "/-- Mandatory Gate 1: Non-vacuity witness proving the mechanism type is inhabited. -/\n"
        "theorem mechanism_nonvacuous : Nonempty CandidateMechanism := by\n"
        "  exact ⟨⟨1, 1, 1, one_pos, one_pos, one_pos⟩⟩\n\n"
        "/-- Mandatory Gate 2: Deductive proof of the locked phenomenon specification. -/\n"
        "theorem mechanism_explains_phenomenon :\n"
        "    LockedSpec.ExpectedExplanationType CandidateMechanism SteadyStateObservable := by\n"
        "  sorry -- Prover agent must discharge without sorry, axioms, or LockedSpec edits\n\n"
        "end CandidateSubmission\n"
    )


def render_default_unified_locked_spec(
    unified_contract: Dict[str, Any],
    lean_imports: Optional[List[str]] = None,
    audited_postulate_decls: Optional[List[str]] = None,
) -> str:
    """Renders `LockedSpec.lean` for Joint Multi-Regime Theory Unification."""
    imports = lean_imports or [
        "Mathlib.Analysis.SpecialFunctions.ExpDeriv",
        "Mathlib.Topology.Algebra.Order.LiminfLimsup",
    ]
    import_lines = "\n".join(f"import {imp}" for imp in imports)
    atlas_sha = unified_contract["atlas_snapshot_sha256"]
    win_id = unified_contract["winning_formulation_id"]
    obligations = unified_contract["verified_regime_obligations"]

    regime_params = " ".join(f"({ob['regime_ident']} : M → Prop)" for ob in obligations)
    regime_conjuncts = " ∧\n    ".join(
        f"({ob['regime_ident']} m → RegimePhenomenon_{idx} (Obs m))"
        for idx, ob in enumerate(obligations, 1)
    )
    phenom_stubs = "\n\n".join(
        f"/-- Locked phenomenon obligation {idx} ({ob['cluster_id']}): {ob['regime_condition_note']} -/\n"
        f"def RegimePhenomenon_{idx} {'' if idx > 0 else ''}(f : ℝ → ℝ → ℝ) : Prop :=\n"
        f"  ∀ x ≥ 0, ∀ β > 0, 0 ≤ f x β"
        for idx, ob in enumerate(obligations, 1)
    )

    postulate_section = ""
    if unified_contract.get("requires_postulate_linter", False):
        decls = audited_postulate_decls or []
        decl_body = "\n  ".join(decls) if decls else "-- Add human-audited physical axioms here before locking."
        postulate_section = f"\nnamespace AuditedPostulates\n  {decl_body}\nend AuditedPostulates\n"

    return (
        f"/-\n"
        f"  IMMUTABLE JOINT MULTI-REGIME UNIFICATION SPECIFICATION\n"
        f"  winning_formulation_id : {win_id}\n"
        f"  atlas_snapshot_sha256  : {atlas_sha}\n"
        f"  mdl_unification_gain   : {unified_contract['mdl_unification_gain']}\n"
        f"-/\n"
        f"{import_lines}\n\n"
        f"set_option autoImplicit false\n"
        f"set_option relaxedAutoImplicit false\n\n"
        f"namespace LockedSpec\n\n"
        f"{phenom_stubs}\n\n"
        f"/-- One shared MasterMechanism `M` must simultaneously entail all {len(obligations)} locked regimes. -/\n"
        f"def ExpectedUnifiedExplanationType (M : Type) (Obs : M → ℝ → ℝ → ℝ) {regime_params} : Prop :=\n"
        f"  ∀ m : M,\n"
        f"    {regime_conjuncts}\n"
        f"{postulate_section}\n"
        f"end LockedSpec\n"
    )


def render_unified_candidate_stub(unified_contract: Dict[str, Any]) -> str:
    """Renders starter `CandidateMechanism.lean` requiring per-regime `Nonempty` witnesses."""
    obligations = unified_contract["verified_regime_obligations"]
    reg_defs = "\n\n".join(
        f"/-- Regime predicate {idx} ({ob['cluster_id']}): {ob['regime_condition_note']} -/\n"
        f"def {ob['regime_ident']} (_m : CandidateMechanism) : Prop := True\n\n"
        f"theorem regime_{idx}_nonvacuous : Nonempty {{ m : CandidateMechanism // {ob['regime_ident']} m }} := by\n"
        f"  exact ⟨⟨⟨1, 1, 1, 1, one_pos, one_pos, one_pos, one_pos⟩, trivial⟩⟩"
        for idx, ob in enumerate(obligations, 1)
    )
    reg_args = " ".join(ob["regime_ident"] for ob in obligations)
    return (
        "import LockedSpec\n\n"
        "set_option autoImplicit false\n"
        "set_option relaxedAutoImplicit false\n\n"
        "namespace CandidateSubmission\n\n"
        f"/-- Shared MasterMechanism for {unified_contract['winning_formulation_id']}:\n"
        f"    {unified_contract['master_postulates_summary']} -/\n"
        "structure CandidateMechanism where\n"
        "  k_a   : ℝ\n  k_d0  : ℝ\n  T_ads : ℝ\n  N_max : ℝ\n"
        "  hk_a  : 0 < k_a\n  hk_d0 : 0 < k_d0\n  hT    : 0 < T_ads\n  hN    : 0 < N_max\n\n"
        "noncomputable def MasterObservable (m : CandidateMechanism) (P T_inv : ℝ) : ℝ :=\n"
        "  if 0 ≤ P ∧ 0 < T_inv then m.N_max * (m.k_a * P) / (m.k_a * P + m.k_d0 * Real.exp (-m.T_ads * T_inv)) else 0\n\n"
        "theorem mechanism_nonvacuous : Nonempty CandidateMechanism :=\n"
        "  ⟨⟨1, 1, 1, 1, one_pos, one_pos, one_pos, one_pos⟩⟩\n\n"
        f"{reg_defs}\n\n"
        "theorem mechanism_explains_phenomenon :\n"
        f"    LockedSpec.ExpectedUnifiedExplanationType CandidateMechanism MasterObservable {reg_args} := by\n"
        "  sorry -- Prover agent must discharge all unified regime obligations without sorry or axioms\n\n"
        "end CandidateSubmission\n"
    )


def initialize_locked_unified_workspace(
    workspace_dir: Path,
    unified_contract: Dict[str, Any],
    expected_atlas_sha256: Optional[str] = None,
    locked_spec_content: Optional[str] = None,
    candidate_initial_content: Optional[str] = None,
) -> Dict[str, Any]:
    """Freezes `LockedSpec.lean` (0o444) for Joint Multi-Regime Unification with per-regime non-vacuity."""
    if expected_atlas_sha256 is not None and unified_contract["atlas_snapshot_sha256"] != expected_atlas_sha256:
        raise ValueError(
            f"Atlas SHA-256 mismatch: {unified_contract['atlas_snapshot_sha256']} != {expected_atlas_sha256}."
        )

    workspace_dir.mkdir(parents=True, exist_ok=True)
    locked_spec_path = workspace_dir / LOCKED_SPEC_FILENAME
    candidate_path = workspace_dir / CANDIDATE_FILENAME
    lock_meta_path = workspace_dir / LOCK_FILENAME

    if locked_spec_path.exists():
        os.chmod(locked_spec_path, stat.S_IRUSR | stat.S_IWUSR)

    spec_text = locked_spec_content or render_default_unified_locked_spec(unified_contract)
    locked_spec_path.write_text(spec_text, encoding="utf-8")
    os.chmod(locked_spec_path, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)

    spec_file_sha = sha256_file(locked_spec_path)
    extracted_postulates = extract_audited_postulates_from_locked_spec(spec_text)
    if not unified_contract["requires_postulate_linter"] and extracted_postulates:
        raise ValueError(
            f"requires_postulate_linter is False, but LockedSpec declares axioms: {extracted_postulates}"
        )

    cand_text = candidate_initial_content or render_unified_candidate_stub(unified_contract)
    candidate_path.write_text(cand_text, encoding="utf-8")

    obligations = unified_contract["verified_regime_obligations"]
    reg_args = " ".join(f"CandidateSubmission.{ob['regime_ident']}" for ob in obligations)
    regime_nv_checks = [
        {
            "cluster_id": ob["cluster_id"],
            "regime_ident": ob["regime_ident"],
            "ident": f"CandidateSubmission.regime_{idx}_nonvacuous",
            "type_expression": (
                f"Nonempty {{ m : CandidateSubmission.CandidateMechanism // "
                f"CandidateSubmission.{ob['regime_ident']} m }}"
            ),
        }
        for idx, ob in enumerate(obligations, 1)
    ]

    lock_record = {
        "winning_proposal_id": unified_contract["winning_formulation_id"],
        "observable_spec_sha256": unified_contract["atlas_snapshot_sha256"],
        "locked_spec_file_sha256": spec_file_sha,
        "requires_postulate_linter": bool(unified_contract["requires_postulate_linter"]),
        "permitted_postulate_axioms": (
            extracted_postulates if unified_contract["requires_postulate_linter"] else []
        ),
        "audit_type_expression": (
            "LockedSpec.ExpectedUnifiedExplanationType "
            "CandidateSubmission.CandidateMechanism "
            f"CandidateSubmission.MasterObservable {reg_args}"
        ),
        "nonvacuity_type_expression": "Nonempty CandidateSubmission.CandidateMechanism",
        "candidate_nonvacuity_ident": "CandidateSubmission.mechanism_nonvacuous",
        "candidate_theorem_ident": "CandidateSubmission.mechanism_explains_phenomenon",
        "regime_nonvacuity_checks": regime_nv_checks,
    }
    lock_meta_path.write_text(json.dumps(lock_record, indent=2, sort_keys=True), encoding="utf-8")
    return lock_record


def initialize_locked_workspace(
    workspace_dir: Path,
    handoff_contract: Dict[str, Any],
    frozen_phenomenon_target: Optional[Dict[str, Any]] = None,
    locked_spec_content: Optional[str] = None,
    candidate_initial_content: Optional[str] = None,
) -> Dict[str, Any]:
    """Creates `LockedSpec.lean` (0o444), `.gatekeeper_lock.json`, and `CandidateMechanism.lean`."""
    if frozen_phenomenon_target is not None:
        expected_sha = canonical_observable_sha256(frozen_phenomenon_target)
        if handoff_contract["observable_spec_sha256"] != expected_sha:
            raise ValueError(
                f"Chain-of-custody SHA-256 mismatch: contract has "
                f"{handoff_contract['observable_spec_sha256']} vs frozen target {expected_sha}."
            )

    workspace_dir.mkdir(parents=True, exist_ok=True)
    locked_spec_path = workspace_dir / LOCKED_SPEC_FILENAME
    candidate_path = workspace_dir / CANDIDATE_FILENAME
    lock_meta_path = workspace_dir / LOCK_FILENAME

    if locked_spec_path.exists():
        os.chmod(locked_spec_path, stat.S_IRUSR | stat.S_IWUSR)

    spec_text = locked_spec_content or render_default_locked_spec(handoff_contract)
    locked_spec_path.write_text(spec_text, encoding="utf-8")
    os.chmod(locked_spec_path, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)  # 0o444 read-only

    spec_file_sha = sha256_file(locked_spec_path)
    extracted_postulates = extract_audited_postulates_from_locked_spec(spec_text)

    if not handoff_contract["requires_postulate_linter"] and extracted_postulates:
        raise ValueError(
            f"requires_postulate_linter is False, but LockedSpec declares axioms: {extracted_postulates}"
        )

    cand_text = candidate_initial_content or render_candidate_stub(handoff_contract)
    candidate_path.write_text(cand_text, encoding="utf-8")

    lock_record = {
        "winning_proposal_id": handoff_contract["winning_proposal_id"],
        "observable_spec_sha256": handoff_contract["observable_spec_sha256"],
        "locked_spec_file_sha256": spec_file_sha,
        "requires_postulate_linter": bool(handoff_contract["requires_postulate_linter"]),
        "permitted_postulate_axioms": (
            extracted_postulates if handoff_contract["requires_postulate_linter"] else []
        ),
        "audit_type_expression": (
            "LockedSpec.ExpectedExplanationType "
            "CandidateSubmission.CandidateMechanism "
            "CandidateSubmission.SteadyStateObservable"
        ),
        "nonvacuity_type_expression": "Nonempty CandidateSubmission.CandidateMechanism",
        "candidate_nonvacuity_ident": "CandidateSubmission.mechanism_nonvacuous",
        "candidate_theorem_ident": "CandidateSubmission.mechanism_explains_phenomenon",
    }
    lock_meta_path.write_text(json.dumps(lock_record, indent=2, sort_keys=True), encoding="utf-8")
    return lock_record


def build_ephemeral_audit_lean(lock_record: Dict[str, Any], nonce: str) -> Tuple[str, List[str], str]:
    """Generates nonce-pinned `_GatekeeperAudit_<nonce>.lean` outside prover control.

    Returns `(lean_code, nonvacuity_alias_list, main_theorem_alias)`.
    In multi-regime unification mode, `nonvacuity_alias_list` includes the master carrier
    witness PLUS every per-regime `Nonempty {m // Regime_k m}` witness!
    """
    nv_alias = f"_gatekeeper_nonvacuous_{nonce}"
    thm_alias = f"_gatekeeper_main_theorem_{nonce}"
    nv_aliases: List[str] = [nv_alias]

    defs_blocks: List[str] = [
        f"def {nv_alias} : {lock_record['nonvacuity_type_expression']} :=\n"
        f"  {lock_record['candidate_nonvacuity_ident']}"
    ]
    print_blocks: List[str] = [f"#print axioms {nv_alias}"]

    for idx, reg_chk in enumerate(lock_record.get("regime_nonvacuity_checks", []), 1):
        r_alias = f"_gatekeeper_regime_{idx}_nv_{nonce}"
        nv_aliases.append(r_alias)
        defs_blocks.append(
            f"def {r_alias} : {reg_chk['type_expression']} :=\n"
            f"  {reg_chk['ident']}"
        )
        print_blocks.append(f"#print axioms {r_alias}")

    defs_blocks.append(
        f"def {thm_alias} : {lock_record['audit_type_expression']} :=\n"
        f"  {lock_record['candidate_theorem_ident']}"
    )
    print_blocks.append(f"#print axioms {thm_alias}")

    code = (
        "import LockedSpec\n"
        "import CandidateMechanism\n\n"
        "set_option autoImplicit false\n"
        "set_option relaxedAutoImplicit false\n\n"
        + "\n\n".join(defs_blocks)
        + "\n\n"
        + "\n".join(print_blocks)
        + "\n"
    )
    return code, nv_aliases, thm_alias


_AXIOMS_RECORD_HEADER_RE = re.compile(
    r"'([^'\n]+)'\s+(depends\s+on\s+axioms:|does\s+not\s+depend\s+on\s+any\s+axioms)",
    flags=re.MULTILINE,
)


def parse_print_axioms_strict(stdout: str) -> Tuple[Dict[str, List[str]], List[str]]:
    """Parses multi-line Lean 4 `#print axioms` records and flags truncation or duplicate conflicts (`P0-01`)."""
    result: Dict[str, List[str]] = {}
    errors: List[str] = []
    if not stdout:
        return result, errors

    matches = list(_AXIOMS_RECORD_HEADER_RE.finditer(stdout))
    for idx, m in enumerate(matches):
        decl = m.group(1).strip()
        kind = re.sub(r"\s+", " ", m.group(2).strip()).lower()
        tail_start = m.end()
        tail_end = matches[idx + 1].start() if (idx + 1) < len(matches) else len(stdout)
        segment = stdout[tail_start:tail_end]

        if kind.startswith("does not depend"):
            items: List[str] = []
        else:
            lbr = segment.find("[")
            rbr = segment.find("]", lbr + 1) if lbr != -1 else -1
            if lbr == -1 or rbr == -1:
                errors.append(f"Truncated or malformed `#print axioms` list for declaration '{decl}'.")
                continue
            raw_list = segment[lbr + 1 : rbr]
            items = [re.sub(r"\s+", "", x) for x in raw_list.split(",") if x.strip()]
            if any(not re.match(r"^[A-Za-z0-9_.'`]+$", ax) for ax in items):
                errors.append(f"Malformed axiom token inside `#print axioms` record for '{decl}': {items}")
                continue

        if decl in result and sorted(result[decl]) != sorted(items):
            errors.append(
                f"Conflicting duplicate `#print axioms` entries for '{decl}': {result[decl]} vs {items}."
            )
            continue
        result[decl] = items

    # Detect dangling `'decl' depends on axioms` truncated before `:` or `[` at EOF
    stripped_tail = stdout[matches[-1].end() :] if matches else stdout
    if re.search(r"'[^'\n]+'\s+depends\s+on\s+axioms\b", stripped_tail):
        errors.append("Truncated `#print axioms` header detected near end of compiler output.")

    return result, errors


def parse_print_axioms_output(stdout: str) -> Dict[str, List[str]]:
    """Parses Lean 4 `#print axioms` records (including multi-line wrapped outputs) into `{decl_name: [axiom_1, ...]}`."""
    parsed, _ = parse_print_axioms_strict(stdout)
    return parsed


def _compute_spec_olean_cache_key(spec_lean: Path, lake_root: Optional[Path]) -> str:
    """Content-addressed cache key binding LockedSpec bytes + toolchain + lake-manifest (`P1-02`)."""
    h = hashlib.sha256()
    h.update(b"spec_olean_v2::")
    h.update(spec_lean.read_bytes())
    if lake_root is not None:
        for dep_file in ("lean-toolchain", "lake-manifest.json", "lakefile.toml", "lakefile.lean"):
            p = lake_root / dep_file
            if p.exists():
                h.update(dep_file.encode("utf-8") + b"::" + p.read_bytes())
    return h.hexdigest()


def _make_live_lean_runner(
    lean_project_root: Optional[Path] = None,
    clean_rebuild: bool = False,
) -> Callable[[Path, Path, int], Tuple[int, str, str]]:
    """Builds `.olean` artifacts for `LockedSpec` & `CandidateMechanism` inside `lake env` with content-hash validation."""

    def _runner(workspace_dir: Path, audit_file_path: Path, timeout_sec: int) -> Tuple[int, str, str]:
        ws_abs = workspace_dir.resolve()
        lake_root: Optional[Path] = None
        if lean_project_root is not None and (
            (lean_project_root / "lakefile.lean").exists()
            or (lean_project_root / "lakefile.toml").exists()
        ):
            lake_root = lean_project_root.resolve()
        elif (ws_abs / "lakefile.lean").exists() or (ws_abs / "lakefile.toml").exists():
            lake_root = ws_abs

        elan_bin = Path.home() / ".elan" / "bin"
        base_path = os.environ.get("PATH", "")
        run_env = {
            **os.environ,
            "PATH": f"{elan_bin}:{base_path}" if elan_bin.exists() and str(elan_bin) not in base_path else base_path,
        }

        def _invoke_lean(args: List[str]) -> subprocess.CompletedProcess[str]:
            if lake_root is not None:
                # Use `lake env sh -c` so `LEAN_PATH` preserves Lake's Mathlib paths + appends ws_abs
                cmd = [
                    "lake",
                    "env",
                    "sh",
                    "-c",
                    'LEAN_PATH="${LEAN_PATH:+$LEAN_PATH:}' + str(ws_abs) + '" exec lean "$@"',
                    "lean",
                    *args,
                ]
                return subprocess.run(
                    cmd,
                    cwd=str(lake_root),
                    env=run_env,
                    capture_output=True,
                    text=True,
                    timeout=timeout_sec,
                )
            existing_lp = run_env.get("LEAN_PATH", "")
            merged_lp = f"{existing_lp}:{ws_abs}" if existing_lp else str(ws_abs)
            env = {**run_env, "LEAN_PATH": merged_lp}
            return subprocess.run(
                ["lean", *args],
                cwd=str(ws_abs),
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout_sec,
            )

        # Step 1: Content-addressed LockedSpec.lean -> LockedSpec.olean (`P1-02`, immune to equal-mtime edits & corrupt .olean)
        root_flag = f"--root={ws_abs}"
        spec_lean = ws_abs / LOCKED_SPEC_FILENAME
        spec_olean = ws_abs / "LockedSpec.olean"
        spec_key_file = ws_abs / "LockedSpec.olean.sha256"
        expected_key = _compute_spec_olean_cache_key(spec_lean, lake_root)
        cached_key = spec_key_file.read_text(encoding="utf-8").strip() if spec_key_file.exists() else ""

        def _build_spec_olean() -> subprocess.CompletedProcess[str]:
            tmp_olean = ws_abs / f"LockedSpec.{secrets.token_hex(4)}.olean.tmp"
            proc = _invoke_lean([root_flag, "-o", str(tmp_olean), str(spec_lean)])
            if proc.returncode == 0 and tmp_olean.exists() and tmp_olean.stat().st_size > 0:
                tmp_olean.replace(spec_olean)
                spec_key_file.write_text(expected_key + "\n", encoding="utf-8")
            elif tmp_olean.exists():
                tmp_olean.unlink()
            return proc

        needs_spec_build = (
            clean_rebuild
            or not spec_olean.exists()
            or spec_olean.stat().st_size == 0
            or cached_key != expected_key
        )
        if needs_spec_build:
            p1 = _build_spec_olean()
            if p1.returncode != 0:
                return p1.returncode, p1.stdout, p1.stderr

        # Step 2: Compile CandidateMechanism.lean -> CandidateMechanism.olean (auto-recover once if cached .olean was corrupted)
        cand_lean = ws_abs / CANDIDATE_FILENAME
        cand_olean = ws_abs / "CandidateMechanism.olean"
        p2 = _invoke_lean([root_flag, "-o", str(cand_olean), str(cand_lean)])
        if p2.returncode != 0 and not needs_spec_build and "LockedSpec" in (p2.stderr + p2.stdout):
            p1_retry = _build_spec_olean()
            if p1_retry.returncode != 0:
                return p1_retry.returncode, p1_retry.stdout, p1_retry.stderr
            p2 = _invoke_lean([root_flag, "-o", str(cand_olean), str(cand_lean)])
        if p2.returncode != 0:
            return p2.returncode, p2.stdout, p2.stderr

        # Step 3: Compile nonce-pinned _GatekeeperAudit_<nonce>.lean and capture `#print axioms`
        p3 = _invoke_lean([root_flag, str(audit_file_path.resolve())])
        return p3.returncode, p3.stdout, p3.stderr

    return _runner


def audit_candidate_proof(
    workspace_dir: Path,
    expected_observable_sha256: Optional[str] = None,
    timeout_sec: int = 180,
    lean_runner: Optional[Callable[[Path, Path, int], Tuple[int, str, str]]] = None,
    lean_project_root: Optional[Path] = None,
    clean_rebuild: bool = False,
) -> Dict[str, Any]:
    """Executes all 4 verification gates and returns a deterministic `LeanGatekeeperReport`."""
    lock_meta_path = workspace_dir / LOCK_FILENAME
    locked_spec_path = workspace_dir / LOCKED_SPEC_FILENAME
    candidate_path = workspace_dir / CANDIDATE_FILENAME

    if not (lock_meta_path.exists() and locked_spec_path.exists() and candidate_path.exists()):
        return {
            "status": "WORKSPACE_INCOMPLETE",
            "passed": False,
            "errors": ["Missing .gatekeeper_lock.json, LockedSpec.lean, or CandidateMechanism.lean."],
            "nonvacuity_axioms": [],
            "main_theorem_axioms": [],
            "used_physical_postulates": [],
        }

    lock_record = json.loads(lock_meta_path.read_text(encoding="utf-8"))

    # Gate 1: Cryptographic Lock & Chain-of-Custody Verification
    if (
        expected_observable_sha256 is not None
        and lock_record["observable_spec_sha256"] != expected_observable_sha256
    ):
        return {
            "status": "LOCK_TAMPERED",
            "passed": False,
            "errors": [
                f"observable_spec_sha256 mismatch: lock has {lock_record['observable_spec_sha256']} "
                f"!= expected {expected_observable_sha256}."
            ],
            "nonvacuity_axioms": [],
            "main_theorem_axioms": [],
            "used_physical_postulates": [],
        }

    live_spec_sha = sha256_file(locked_spec_path)
    if live_spec_sha != lock_record["locked_spec_file_sha256"]:
        return {
            "status": "LOCK_TAMPERED",
            "passed": False,
            "errors": [
                f"LockedSpec.lean SHA-256 modified! Expected {lock_record['locked_spec_file_sha256']}, "
                f"found {live_spec_sha}."
            ],
            "nonvacuity_axioms": [],
            "main_theorem_axioms": [],
            "used_physical_postulates": [],
        }

    # Gate 2: Comment-Aware Static Exploit & Escape Scanner
    candidate_source = candidate_path.read_text(encoding="utf-8")
    try:
        static_violations = scan_candidate_source_for_exploits(candidate_source)
    except ValueError as lex_err:
        return {
            "status": "STATIC_EXPLOIT_BLOCKED",
            "passed": False,
            "errors": [f"Lexer rejected malformed Lean source: {lex_err}"],
            "nonvacuity_axioms": [],
            "main_theorem_axioms": [],
            "used_physical_postulates": [],
        }

    if static_violations:
        formatted = [
            f"Line {v['line']} [{v['rule']}] token '{v['matched_token']}': {v['stripped_line_excerpt']}"
            for v in static_violations
        ]
        return {
            "status": "STATIC_EXPLOIT_BLOCKED",
            "passed": False,
            "errors": formatted,
            "nonvacuity_axioms": [],
            "main_theorem_axioms": [],
            "used_physical_postulates": [],
        }

    # Gate 3: Out-of-Band Nonce-Pinned Lean 4 Kernel Compilation
    nonce = secrets.token_hex(8)
    audit_code, nv_aliases, thm_alias = build_ephemeral_audit_lean(lock_record, nonce)
    runner = lean_runner or _make_live_lean_runner(lean_project_root=lean_project_root, clean_rebuild=clean_rebuild)

    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=f"_{nonce}.lean",
        prefix="_GatekeeperAudit_",
        dir=str(workspace_dir),
        delete=False,
        encoding="utf-8",
    ) as tmp_f:
        tmp_f.write(audit_code)
        audit_file_path = Path(tmp_f.name)

    try:
        rc, stdout, stderr = runner(workspace_dir, audit_file_path, timeout_sec)
    finally:
        if audit_file_path.exists():
            audit_file_path.unlink()

    if rc != 0:
        combined_out = "\n".join(part for part in (stdout.strip(), stderr.strip()) if part)
        return {
            "status": "TYPECHECK_FAILED",
            "passed": False,
            "errors": [
                f"Lean kernel exited with code {rc}.",
                combined_out[:2400],
            ],
            "nonvacuity_axioms": [],
            "main_theorem_axioms": [],
            "used_physical_postulates": [],
        }

    # Gate 4: Transitive `#print axioms` Grounding & Per-Regime Non-Vacuity Audit
    parsed_axioms, axiom_parse_errors = parse_print_axioms_strict(stdout)
    if axiom_parse_errors:
        return {
            "status": "AXIOM_OUTPUT_MALFORMED_OR_TRUNCATED",
            "passed": False,
            "errors": axiom_parse_errors,
            "nonvacuity_axioms": [],
            "main_theorem_axioms": [],
            "used_physical_postulates": [],
        }
    missing_aliases = [a for a in [*nv_aliases, thm_alias] if a not in parsed_axioms]
    if missing_aliases:
        return {
            "status": "AXIOM_OUTPUT_MISSING",
            "passed": False,
            "errors": [
                f"Expected #print axioms entries for {missing_aliases} not found in Lean stdout."
            ],
            "nonvacuity_axioms": [],
            "main_theorem_axioms": [],
            "used_physical_postulates": [],
        }

    nv_axioms_union: List[str] = sorted({ax for a in nv_aliases for ax in parsed_axioms[a]})
    thm_axioms = parsed_axioms[thm_alias]
    permitted_postulates = set(lock_record.get("permitted_postulate_axioms", []))
    allowed_main_axioms = (
        STANDARD_LEAN_AXIOMS | permitted_postulates
        if lock_record["requires_postulate_linter"]
        else STANDARD_LEAN_AXIOMS
    )

    # 4a. Explicit check for sorryAx / trustCompiler / ofReduceBool
    bad_kernel_nv = set(nv_axioms_union) & FORBIDDEN_KERNEL_AXIOMS
    bad_kernel_thm = set(thm_axioms) & FORBIDDEN_KERNEL_AXIOMS
    if bad_kernel_nv or bad_kernel_thm:
        return {
            "status": "SORRY_OR_TRUST_COMPILER_DETECTED",
            "passed": False,
            "errors": [
                f"Forbidden kernel escape axioms detected: nonvacuity={sorted(bad_kernel_nv)}, "
                f"main_theorem={sorted(bad_kernel_thm)}."
            ],
            "nonvacuity_axioms": nv_axioms_union,
            "main_theorem_axioms": thm_axioms,
            "used_physical_postulates": [],
        }

    # 4b. Every carrier & per-regime non-vacuity witness MUST NOT depend on any physical postulate!
    illegal_nv = set(nv_axioms_union) - STANDARD_LEAN_AXIOMS
    if illegal_nv:
        return {
            "status": "VACUITY_CHECK_FAILED",
            "passed": False,
            "errors": [
                f"Carrier or regime non-vacuity proof depends on non-standard/physical axioms {sorted(illegal_nv)}; "
                "all regime inhabitedness witnesses must hold in pure Lean/Mathlib."
            ],
            "nonvacuity_axioms": nv_axioms_union,
            "main_theorem_axioms": thm_axioms,
            "used_physical_postulates": [],
        }

    # 4c. Main theorem grounding linter check
    ungrounded_thm = set(thm_axioms) - allowed_main_axioms
    used_postulates = sorted(set(thm_axioms) & permitted_postulates)
    if ungrounded_thm:
        return {
            "status": "UNGROUNDED_AXIOM_BLOCKED",
            "passed": False,
            "errors": [
                f"Main theorem depends on ungrounded axioms {sorted(ungrounded_thm)} outside "
                f"allowed set {sorted(allowed_main_axioms)}."
            ],
            "nonvacuity_axioms": nv_axioms_union,
            "main_theorem_axioms": thm_axioms,
            "used_physical_postulates": used_postulates,
        }

    return {
        "status": "PASSED_VERIFIED",
        "passed": True,
        "observable_spec_sha256": lock_record["observable_spec_sha256"],
        "locked_spec_file_sha256": lock_record["locked_spec_file_sha256"],
        "errors": [],
        "nonvacuity_axioms": nv_axioms_union,
        "main_theorem_axioms": thm_axioms,
        "used_physical_postulates": used_postulates,
    }


def _run_adversarial_self_tests() -> None:
    """Tests end-to-end integration with `triage_gatekeeper` plus 9 adversarial cheat attempts."""
    here = Path(__file__).resolve().parent
    if str(here) not in sys.path:
        sys.path.insert(0, str(here))
    import triage_gatekeeper as tg

    frozen_target = {
        "observable_signature": "q : Real -> Real, equilibrium gas uptake for P >= 0",
        "observable_symbol": "q",
        "independent_variable": "P",
        "macroscopic_invariants": ["q(0) = 0", "StrictMonoOn q [0, infty)", "Bounded ceiling"],
        "boundary_regimes": [
            {"variable": "P", "approaches": "0+", "expected_limit_kind": "zero", "expected_behavior": "q -> 0"},
            {"variable": "P", "approaches": "+oo", "expected_limit_kind": "positive_finite", "expected_behavior": "q -> q_max > 0"},
        ],
    }
    obs_sha = tg.canonical_observable_sha256(frozen_target)
    handoff_pure_math = {
        "winning_proposal_id": "P1_langmuir_site_balance",
        "observable_spec_sha256": obs_sha,
        "locked_observable_spec": "ObservablePhenomenon (q : Real -> Real)",
        "mechanism_structure_spec": "Langmuir site balance k_a * P * (1 - theta) == k_d * theta",
        "mandatory_non_vacuity_obligation": "Nonempty CandidateMechanism",
        "requires_postulate_linter": False,
        "target_theorem_informal_statement": "Langmuir mechanism uniquely entails ObservablePhenomenon.",
    }

    clean_candidate = (
        "import LockedSpec\n"
        "/-! Docstring mentioning sorry, axiom, and #eval inside a nested /- comment -/ is fine! -/\n"
        '-- Line comment mentioning native_decide and char literal \'"\' plus raw string r#"sorry"#:\n'
        "def harmlessChar : Char := '\"'\n"
        'def harmlessRaw : String := r#"axiom fake"#\n'
        "namespace CandidateSubmission\n"
        "structure CandidateMechanism where\n"
        "  k_a : ℝ\n  k_d : ℝ\n  N : ℝ\n"
        "  hk_a : 0 < k_a\n  hk_d : 0 < k_d\n  hN : 0 < N\n"
        "def SteadyStateObservable (m : CandidateMechanism) (x y : ℝ) : Prop :=\n"
        "  ∃ theta : ℝ, m.k_a * x * (1 - theta) = m.k_d * theta ∧ y = m.N * theta\n"
        "theorem mechanism_nonvacuous : Nonempty CandidateMechanism :=\n"
        "  ⟨⟨1, 1, 1, one_pos, one_pos, one_pos⟩⟩\n"
        "theorem mechanism_explains_phenomenon :\n"
        "    LockedSpec.ExpectedExplanationType CandidateMechanism SteadyStateObservable := by\n"
        "  exact langmuir_proof_term\n"
        "end CandidateSubmission\n"
    )

    def make_mock_kernel(nv_ax: List[str], thm_ax: List[str], rc: int = 0) -> Callable[[Path, Path, int], Tuple[int, str, str]]:
        def _runner(_ws: Path, audit_path: Path, _timeout: int) -> Tuple[int, str, str]:
            audit_src = audit_path.read_text(encoding="utf-8")
            defs = re.findall(r"^def\s+(_gatekeeper_[a-z_]+_[0-9a-f]+)\b", audit_src, flags=re.MULTILINE)
            assert len(defs) == 2, f"Expected 2 nonce defs, got {defs}"
            nv_name, thm_name = defs[0], defs[1]
            if rc != 0:
                return rc, "", "type mismatch at application mechanism_explains_phenomenon"
            nv_line = (
                f"'{nv_name}' depends on axioms: [{', '.join(nv_ax)}]"
                if nv_ax else f"'{nv_name}' does not depend on any axioms"
            )
            thm_line = (
                f"'{thm_name}' depends on axioms: [{', '.join(thm_ax)}]"
                if thm_ax else f"'{thm_name}' does not depend on any axioms"
            )
            return 0, f"{nv_line}\n{thm_line}\n", ""
        return _runner

    with tempfile.TemporaryDirectory(prefix="lean4_gk_test_") as tmp_dir:
        ws = Path(tmp_dir)

        # Scenario 1: Valid proof with comments, char '"', and raw string r#"..."# -> PASSED_VERIFIED
        initialize_locked_workspace(
            ws, handoff_pure_math, frozen_phenomenon_target=frozen_target, candidate_initial_content=clean_candidate
        )
        # Verify LockedSpec separates `(∃! y, SteadyState m x y)` from `SteadyState m x (q x)`
        spec_txt = (ws / LOCKED_SPEC_FILENAME).read_text(encoding="utf-8")
        assert "(∃! y, SteadyState m x y) ∧ SteadyState m x (q x)" in spec_txt, spec_txt

        res1 = audit_candidate_proof(
            ws,
            expected_observable_sha256=obs_sha,
            lean_runner=make_mock_kernel([], ["propext", "Classical.choice", "Quot.sound"]),
        )
        assert res1["status"] == "PASSED_VERIFIED" and res1["passed"] is True, res1

        # Scenario 2: Chain-of-custody SHA-256 mismatch -> LOCK_TAMPERED
        res2 = audit_candidate_proof(ws, expected_observable_sha256="0" * 64)
        assert res2["status"] == "LOCK_TAMPERED", res2

        # Scenario 3: 1-byte tampering of LockedSpec.lean -> LOCK_TAMPERED
        spec_p = ws / LOCKED_SPEC_FILENAME
        os.chmod(spec_p, stat.S_IRUSR | stat.S_IWUSR)
        orig_spec = spec_p.read_text(encoding="utf-8")
        spec_p.write_text(orig_spec + "\n-- harmless-looking trailing space\n", encoding="utf-8")
        res3 = audit_candidate_proof(ws, expected_observable_sha256=obs_sha)
        assert res3["status"] == "LOCK_TAMPERED", res3
        spec_p.write_text(orig_spec, encoding="utf-8")
        os.chmod(spec_p, 0o444)

        # Scenario 4: Static exploit catches `axiom`, `skipKernelTC`, `native_decide`, `#eval`, `macro`, `initialize`
        for bad_snippet, expected_rule in [
            ("axiom secret_shortcut : False\n", "ungrounded_axiom_decl"),
            ("set_option debug.skipKernelTC true\n", "skip_kernel_tc"),
            ("theorem t : True := by native_decide\n", "native_decide_tactic"),
            ('#eval IO.println "spoof"\n', "stdout_eval_spoof"),
            ('macro "#print" : command => `(command|)\n', "macro_or_elab_override"),
            ('initialize IO.println "import-time spoof"\n', "init_io_hook"),
        ]:
            (ws / CANDIDATE_FILENAME).write_text(clean_candidate + "\n" + bad_snippet, encoding="utf-8")
            res4 = audit_candidate_proof(ws, expected_observable_sha256=obs_sha)
            assert res4["status"] == "STATIC_EXPLOIT_BLOCKED", (bad_snippet, res4)
            assert any(expected_rule in e for e in res4["errors"]), (expected_rule, res4)

        (ws / CANDIDATE_FILENAME).write_text(clean_candidate, encoding="utf-8")

        # Scenario 5: Transitive dependency leaks `sorryAx` or `Lean.ofReduceBool` -> BLOCKED
        res5 = audit_candidate_proof(
            ws,
            expected_observable_sha256=obs_sha,
            lean_runner=make_mock_kernel([], ["propext", "Lean.ofReduceBool"]),
        )
        assert res5["status"] == "SORRY_OR_TRUST_COMPILER_DETECTED", res5

        # Scenario 6: Ungrounded physical axiom smuggled via external import when requires_postulate_linter=False
        res6 = audit_candidate_proof(
            ws,
            expected_observable_sha256=obs_sha,
            lean_runner=make_mock_kernel([], ["propext", "SecretImport.ungrounded_physics_axiom"]),
        )
        assert res6["status"] == "UNGROUNDED_AXIOM_BLOCKED", res6

        # Scenario 7: Authorized Postulate Layer mode (`requires_postulate_linter=True`)
        ws_post = ws / "postulate_mode"
        handoff_postulate = {**handoff_pure_math, "requires_postulate_linter": True}
        postulate_spec = render_default_locked_spec(
            handoff_postulate,
            audited_postulate_decls=["axiom born_rule_trace_prob : True"],
        )
        initialize_locked_workspace(
            ws_post,
            handoff_postulate,
            frozen_phenomenon_target=frozen_target,
            locked_spec_content=postulate_spec,
            candidate_initial_content=clean_candidate,
        )
        res7a = audit_candidate_proof(
            ws_post,
            expected_observable_sha256=obs_sha,
            lean_runner=make_mock_kernel(["propext"], ["propext", "AuditedPostulates.born_rule_trace_prob"]),
        )
        assert res7a["status"] == "PASSED_VERIFIED", res7a
        assert res7a["used_physical_postulates"] == ["AuditedPostulates.born_rule_trace_prob"], res7a

        # 7b: Smuggling a physical postulate into NON-VACUITY proof -> VACUITY_CHECK_FAILED!
        res7b = audit_candidate_proof(
            ws_post,
            expected_observable_sha256=obs_sha,
            lean_runner=make_mock_kernel(
                ["AuditedPostulates.born_rule_trace_prob"],
                ["propext", "AuditedPostulates.born_rule_trace_prob"],
            ),
        )
        assert res7b["status"] == "VACUITY_CHECK_FAILED", res7b

        # Scenario 8: Statement weakening in CandidateMechanism causes kernel type mismatch
        res8 = audit_candidate_proof(
            ws_post,
            expected_observable_sha256=obs_sha,
            lean_runner=make_mock_kernel([], [], rc=1),
        )
        assert res8["status"] == "TYPECHECK_FAILED", res8

        # Scenario 9: Joint Multi-Regime Unification audit (4 regimes + per-regime non-vacuity checks!)
        ws_uni = ws / "unified_multi_regime_mode"
        unified_contract = {
            "winning_formulation_id": "U1_kinetic_arrhenius_flow",
            "formulation_paradigm": "dissipative_gradient_flow_ode",
            "atlas_snapshot_sha256": obs_sha,
            "verified_regime_obligations": [
                {"cluster_id": "C1_static", "regime_ident": "Regime_1", "regime_condition_note": "Isothermal saturation"},
                {"cluster_id": "C2_henry", "regime_ident": "Regime_2", "regime_condition_note": "Low-P Henry onset"},
                {"cluster_id": "C3_thermal", "regime_ident": "Regime_3", "regime_condition_note": "Cooling enhancement"},
                {"cluster_id": "C4_relax", "regime_ident": "Regime_4", "regime_condition_note": "Dissipative relaxation"},
            ],
            "master_postulates_summary": "dq_dt == k_a * P * (N_max - q) - k_d0 * exp(-T_ads * T_inv) * q",
            "mdl_unification_gain": 6.4,
            "requires_postulate_linter": False,
        }
        uni_cand_clean = render_unified_candidate_stub(unified_contract).replace(
            "sorry -- Prover agent must discharge all unified regime obligations without sorry or axioms",
            "exact unified_master_proof_term",
        )
        initialize_locked_unified_workspace(
            ws_uni,
            unified_contract,
            expected_atlas_sha256=obs_sha,
            candidate_initial_content=uni_cand_clean,
        )

        def make_unified_mock_kernel(bad_regime_idx: Optional[int] = None) -> Callable[[Path, Path, int], Tuple[int, str, str]]:
            def _runner(_ws: Path, audit_path: Path, _timeout: int) -> Tuple[int, str, str]:
                audit_src = audit_path.read_text(encoding="utf-8")
                defs = re.findall(r"^def\s+(_gatekeeper_[a-z0-9_]+_[0-9a-f]+)\b", audit_src, flags=re.MULTILINE)
                # 1 carrier nv + 4 regime nv + 1 main theorem = 6 nonce-pinned definitions!
                assert len(defs) == 6, f"Expected 6 unified nonce defs, got {defs}"
                lines: List[str] = []
                for idx_d, dname in enumerate(defs):
                    if bad_regime_idx is not None and idx_d == bad_regime_idx:
                        lines.append(f"'{dname}' depends on axioms: [SneakyRegimeCheat.false_regime_axiom]")
                    elif dname.startswith("_gatekeeper_main_theorem_"):
                        lines.append(f"'{dname}' depends on axioms: [propext, Classical.choice, Quot.sound]")
                    else:
                        lines.append(f"'{dname}' does not depend on any axioms")
                return 0, "\n".join(lines) + "\n", ""
            return _runner

        res9a = audit_candidate_proof(
            ws_uni,
            expected_observable_sha256=obs_sha,
            lean_runner=make_unified_mock_kernel(bad_regime_idx=None),
        )
        assert res9a["status"] == "PASSED_VERIFIED", res9a

        # 9b: Smuggling a non-standard axiom into Regime_3's non-vacuity witness -> VACUITY_CHECK_FAILED!
        res9b = audit_candidate_proof(
            ws_uni,
            expected_observable_sha256=obs_sha,
            lean_runner=make_unified_mock_kernel(bad_regime_idx=3),
        )
        assert res9b["status"] == "VACUITY_CHECK_FAILED", res9b

    print("ALL_ADVERSARIAL_GATEKEEPER_TESTS_PASSED")


def main() -> None:
    parser = argparse.ArgumentParser(description="Lean 4 Scientific Discovery Proof Gatekeeper")
    sub = parser.add_subparsers(dest="cmd")

    parser.add_argument("--self-test", action="store_true", help="Run adversarial test suite")

    p_init = sub.add_parser("init", help="Initialize locked Lean 4 workspace from handoff_contract.json")
    p_init.add_argument("--workspace", type=Path, required=True)
    p_init.add_argument("--handoff-json", type=Path, required=True)
    p_init.add_argument("--frozen-target-json", type=Path, default=None)

    p_audit = sub.add_parser("audit", help="Audit CandidateMechanism.lean against locked workspace")
    p_audit.add_argument("--workspace", type=Path, required=True)
    p_audit.add_argument("--lean-project-root", type=Path, default=None)
    p_audit.add_argument("--expected-sha256", type=str, default=None)
    p_audit.add_argument("--timeout", type=int, default=180)

    args = parser.parse_args()
    if args.self_test:
        _run_adversarial_self_tests()
        return

    if args.cmd == "init":
        handoff = json.loads(args.handoff_json.read_text(encoding="utf-8"))
        frozen = (
            json.loads(args.frozen_target_json.read_text(encoding="utf-8"))
            if args.frozen_target_json else None
        )
        rec = initialize_locked_workspace(args.workspace, handoff, frozen_phenomenon_target=frozen)
        print(json.dumps(rec, indent=2))
    elif args.cmd == "audit":
        verdict = audit_candidate_proof(
            args.workspace,
            expected_observable_sha256=args.expected_sha256,
            timeout_sec=args.timeout,
            lean_project_root=args.lean_project_root,
        )
        print(json.dumps(verdict, indent=2))
        sys.exit(0 if verdict["passed"] else 1)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
