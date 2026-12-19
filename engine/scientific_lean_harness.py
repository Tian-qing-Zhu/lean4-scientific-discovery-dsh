#!/usr/bin/env python3
"""End-to-End Scientific Lean 4.36 + Mathlib4 Formalization & Regression Harness.

Bridges the Stage -1 Incremental Phenomenon Atlas & Stage 0/1 Abductive Triage Engine
to a LIVE Lean 4 + Mathlib4 Lake workspace (`lean_workspace/`):

  1. Dynamic Specification Auto-Compilation (`lean4_spec_compiler.py`):
     - Compiles either a Single-Phenomenon blueprint or a Multi-Regime Unified Atlas
       theory into `LockedSpec.lean` (0o444 + SHA-256), locking BOTH `O` and `H` plus
       `Function.Surjective paramProj` onto the universal physical parameter cone.

  2. Structured Lean 4 Compiler Diagnostic Parser & Self-Improving Lesson Memory:
     - Parses multi-line Lean 4 diagnostics (`line:col: error`, unsolved `⊢` goal states,
       unknown identifiers, nonlinear arithmetic failures) instead of blind truncation.
     - Persists reusable Mathlib v4.36 repair lessons (`lean_workspace/proof_memory.json`)
       and injects targeted tactic guidance into the O(1) repair loop.

  3. Real-Kernel 4-Gate Verification (`lean4_proof_gatekeeper.py`):
     - Compiles `LockedSpec.olean`, `CandidateMechanism.olean`, and nonce-pinned
       `_GatekeeperAudit_<nonce>.lean` inside `lake env` against real Mathlib4 `.olean`s,
       verifying `#print axioms` across carrier and every per-regime `Nonempty` witness.

  4. Atomic Library Staging & `lake build` Regression Guard:
     - Commits verified scientific theories into `SciDiscovery/Theories/<TheoryName>.lean`,
       appends an immutable type-signature lock in `SciDiscovery/Regression/Suite.lean`,
       and runs full `lake build`. Any regression triggers atomic rollback!
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Protocol, Tuple

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import harness2_rsi_manager as h2
import hybrid_spec_enhancer as hse
import lean4_proof_gatekeeper as pg
import lean4_spec_compiler as sc
import literature_boundary_firewall as lbf
import phenomenon_atlas_unifier as pau
import triage_gatekeeper as tg

DEFAULT_LEAN_WORKSPACE = (
    (HERE.parent / "lean_workspace")
    if (HERE.parent / "lean_workspace").exists()
    else (HERE / "lean_workspace")
)
DEFAULT_MEMORY_FILENAME = "proof_memory.json"

_DIAG_HEADER_RE = re.compile(
    r"^(.+?):(\d+):(\d+):\s*(error|warning)(?:\([^)]+\))?:\s*(.*)$"
)


@dataclass
class LeanDiagnostic:
    file: str
    line: int
    column: int
    severity: str
    category: str
    headline: str
    goal_state: Optional[str] = None


@dataclass
class ProofLesson:
    category: str
    trigger_pattern: str
    fix_guidance: str
    hits: int = 0


def classify_lean_error(headline: str, body: str) -> str:
    combined = f"{headline}\n{body}"
    if "Unknown constant" in combined or "unknown identifier" in combined:
        return "unknown_identifier"
    if "linarith failed" in combined or "nlinarith" in combined:
        return "nonlinear_arithmetic"
    if "unsolved goals" in combined or "⊢" in combined:
        return "unsolved_tactic_goal"
    if "type mismatch" in combined or "Type mismatch" in combined:
        return "type_mismatch"
    if "invalid 'import' command" in combined:
        return "header_import_order"
    return "general_kernel_error"


def parse_lean_compiler_diagnostics(raw_output: str) -> List[LeanDiagnostic]:
    """Parses multi-line Lean 4 compiler diagnostics while preserving `⊢` tactic goal states."""
    diags: List[LeanDiagnostic] = []
    current_header: Optional[Tuple[str, int, int, str, str]] = None
    body_lines: List[str] = []

    def _flush() -> None:
        if current_header is None:
            return
        f_path, ln, col, sev, head = current_header
        body = "\n".join(body_lines).strip()
        goal_lines = [l for l in body_lines if "⊢" in l or ":" in l]
        goal_excerpt = "\n".join(goal_lines[-8:]).strip()[:500] if any("⊢" in l for l in body_lines) else None
        cat = classify_lean_error(head, body)
        diags.append(
            LeanDiagnostic(
                file=Path(f_path).name,
                line=ln,
                column=col,
                severity=sev,
                category=cat,
                headline=head[:240],
                goal_state=goal_excerpt,
            )
        )

    for raw_line in raw_output.splitlines():
        m = _DIAG_HEADER_RE.match(raw_line)
        if m:
            _flush()
            current_header = (m.group(1), int(m.group(2)), int(m.group(3)), m.group(4), m.group(5).strip())
            body_lines = []
        elif current_header is not None:
            body_lines.append(raw_line)
    _flush()
    return [d for d in diags if d.severity == "error"] or diags


DEFAULT_MATHLIB_436_LESSONS: List[ProofLesson] = [
    ProofLesson(
        category="unknown_identifier",
        trigger_pattern="Filter.tendsto_const_nhds",
        fix_guidance="In Mathlib v4.36, use root `tendsto_const_nhds` (NOT `Filter.tendsto_const_nhds`).",
    ),
    ProofLesson(
        category="nonlinear_arithmetic",
        trigger_pattern="linarith failed to find a contradiction",
        fix_guidance="For degree-3 rational monotonicity inequalities `a*P1*(a*P2+b) < a*P2*(a*P1+b)`, introduce `have h_prod : 0 < a * b := mul_pos ha hb` before calling `nlinarith`.",
    ),
    ProofLesson(
        category="type_mismatch",
        trigger_pattern="if_pos",
        fix_guidance="In Lean v4.36, prefer `simp only [fn_name, h_cond, ↓reduceIte]` instead of `if_pos`.",
    ),
    ProofLesson(
        category="unsolved_tactic_goal",
        trigger_pattern="Filter.Tendsto",
        fix_guidance="For rational saturation `k*x/(k*x+d) -> 1` at `Filter.atTop`, rewrite via `Filter.Tendsto.congr'` to `1 - d / (k*x + d)` and apply `Filter.Tendsto.inv_tendsto_atTop`. For `0+` onset `q(x)/x -> K`, cancel `x ≠ 0` on `self_mem_nhdsWithin` and use `ContinuousAt.div` + `mono_left nhdsWithin_le_nhds`.",
    ),
]


class ProofLessonMemory:
    """Persistent self-improving memory mapping Lean 4 compiler errors to verified Mathlib fixes."""

    def __init__(self, memory_path: Path) -> None:
        self.memory_path = memory_path
        self.lessons: List[ProofLesson] = []
        self._load()

    def _load(self) -> None:
        if self.memory_path.exists():
            data = json.loads(self.memory_path.read_text(encoding="utf-8"))
            self.lessons = [ProofLesson(**item) for item in data.get("lessons", [])]
        else:
            self.lessons = [ProofLesson(**asdict(l)) for l in DEFAULT_MATHLIB_436_LESSONS]
            self.save()

    def save(self) -> None:
        self.memory_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"lessons": [asdict(l) for l in self.lessons]}
        self.memory_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    def retrieve_guidance(self, raw_error_text: str, diagnostics: List[LeanDiagnostic]) -> List[str]:
        cats = {d.category for d in diagnostics}
        matched: List[str] = []
        changed = False
        for les in self.lessons:
            if les.trigger_pattern in raw_error_text or les.category in cats:
                matched.append(f"[{les.category}] {les.fix_guidance}")
                les.hits += 1
                changed = True
        if changed:
            self.save()
        return matched[:4]

    def record_lesson(self, category: str, trigger_pattern: str, fix_guidance: str) -> None:
        for les in self.lessons:
            if les.trigger_pattern == trigger_pattern:
                return
        self.lessons.append(
            ProofLesson(category=category, trigger_pattern=trigger_pattern[:80], fix_guidance=fix_guidance[:240], hits=1)
        )
        self.save()


def format_structured_repair_prompt(
    audit_report: Dict[str, Any],
    attempt: int,
    max_attempts: int,
    memory: ProofLessonMemory,
    rsi_manager: Optional[h2.Harness2RSIManager] = None,
    locked_spec_lean: str = "",
    c7_cofactor_snippets: Optional[List[str]] = None,
) -> Tuple[str, List[str], List[LeanDiagnostic]]:
    """Builds a structured, goal-preserving Lean 4 repair directive with `c3`+`c6`+`c7` RSI guidance."""
    status = audit_report["status"]
    raw_err = "\n".join(audit_report.get("errors", []))

    if status != "TYPECHECK_FAILED":
        msg = (
            f"Attempt {attempt}/{max_attempts} rejected by Gate [{status}]: {raw_err[:450]}\n"
            "Discharge all obligations in `CandidateMechanism.lean` using pure Mathlib tactics only."
        )
        return msg, [], []

    diags = parse_lean_compiler_diagnostics(raw_err)
    lines = [f"Attempt {attempt}/{max_attempts} failed Lean 4.36 kernel typecheck ({len(diags)} error(s)):"]
    if not diags:
        lines.append(f"  Raw compiler output: {raw_err[:800]}")
    for d in diags[:3]:
        lines.append(f"  * Line {d.line}:{d.column} [{d.category}]: {d.headline}")
        if d.goal_state:
            lines.append(f"    Goal state:\n      " + "\n      ".join(d.goal_state.splitlines()[-6:]))

    retrieved_ids: List[str] = []
    if rsi_manager is not None:
        cats = {d.category for d in diags}
        c3_hints, c6_skills, lemmas, retrieved_ids = rsi_manager.retrieve_for_lean_attempt(
            locked_spec_lean, raw_err, cats
        )
        if c3_hints:
            lines.append("Retrieved c3 Core Mathlib v4.36 Pitfalls:")
            for h in c3_hints:
                lines.append(f"  - {h}")
        if c6_skills:
            lines.append("Triggered c6 On-Demand Proof Skills:")
            for sk in c6_skills:
                lines.append(sk)
        if lemmas:
            lines.append("Verified Reusable SciDiscovery Lemmas:")
            for lm in lemmas:
                lines.append(f"  - {lm}")
    else:
        hints = memory.retrieve_guidance(raw_err, diags)
        if hints:
            lines.append("Retrieved Mathlib v4.36 Repair Lessons:")
            for h in hints:
                lines.append(f"  - {h}")

    if c7_cofactor_snippets:
        lines.append("c7 Deterministic SymPy Cofactor Tactics:")
        lines.extend(c7_cofactor_snippets)

    return "\n".join(lines)[:3200], retrieved_ids, diags


class LeanProverCallback(Protocol):
    def __call__(
        self,
        locked_spec_lean: str,
        attempt_index: int,
        current_candidate_lean: str,
        structured_repair_prompt: Optional[str],
    ) -> Tuple[str, int]:
        ...


@dataclass
class HarnessCommitReport:
    verified: bool
    committed_to_library: bool
    theory_module_name: Optional[str]
    theory_file_path: Optional[str]
    attempts_used: int
    lean_tokens_used: int
    gatekeeper_report: Dict[str, Any]
    regression_build_ok: bool
    diagnostics_history: List[str] = field(default_factory=list)
    rsi_learned_entries: List[str] = field(default_factory=list)
    indexed_lemmas_count: int = 0


class ScientificLean4Harness:
    """Production Lean 4.36 + Mathlib4 formalization & Harness2-RSI library manager."""

    def __init__(
        self,
        lean_workspace_dir: Path = DEFAULT_LEAN_WORKSPACE,
        runs_root_dir: Optional[Path] = None,
        rsi_tree_dir: Path = h2.DEFAULT_RSI_TREE_DIR,
        max_attempts: int = 4,
        timeout_sec: int = 180,
    ) -> None:
        self.lean_workspace_dir = lean_workspace_dir.resolve()
        self.runs_root_dir = (runs_root_dir or (HERE / "lean_harness_runs")).resolve()
        self.max_attempts = max(1, max_attempts)
        self.timeout_sec = timeout_sec
        self.memory = ProofLessonMemory(self.lean_workspace_dir / DEFAULT_MEMORY_FILENAME)
        self.rsi = h2.Harness2RSIManager(tree_dir=rsi_tree_dir, project_root=HERE)

    def _run_lake_build(self) -> Tuple[bool, str]:
        elan_bin = Path.home() / ".elan" / "bin"
        base_path = os.environ.get("PATH", "")
        env = {
            **os.environ,
            "PATH": f"{elan_bin}:{base_path}" if elan_bin.exists() and str(elan_bin) not in base_path else base_path,
        }
        proc = subprocess.run(
            ["lake", "build"],
            cwd=str(self.lean_workspace_dir),
            env=env,
            capture_output=True,
            text=True,
            timeout=self.timeout_sec,
        )
        return proc.returncode == 0, (proc.stdout + "\n" + proc.stderr).strip()

    def atomic_commit_verified_theory(
        self,
        theory_module_name: str,
        locked_spec_source: str,
        candidate_source: str,
        is_unified_multi_regime: bool = False,
        num_regimes: int = 0,
    ) -> Tuple[bool, Path, str]:
        """Stages a verified theory into `SciDiscovery/Theories/<Name>.lean` with atomic rollback on `lake build` failure."""
        if not re.match(r"^[A-Z][A-Za-z0-9_]{2,48}$", theory_module_name):
            raise ValueError(f"theory_module_name '{theory_module_name}' must be UpperCamelCase.")

        root_lean = self.lean_workspace_dir / "SciDiscovery.lean"
        suite_lean = self.lean_workspace_dir / "SciDiscovery" / "Regression" / "Suite.lean"
        theory_path = self.lean_workspace_dir / "SciDiscovery" / "Theories" / f"{theory_module_name}.lean"
        theory_path.parent.mkdir(parents=True, exist_ok=True)

        prev_root = root_lean.read_text(encoding="utf-8")
        prev_suite = suite_lean.read_text(encoding="utf-8")
        prev_theory = theory_path.read_text(encoding="utf-8") if theory_path.exists() else None

        # Merge `LockedSpec` and `CandidateSubmission` under `namespace SciDiscovery.Theories.<Name>`
        def _split_imports_and_body(src: str) -> Tuple[List[str], str]:
            stripped_comments = pg.strip_lean_comments_and_strings(src)
            imp_lines: List[str] = []
            body_out: List[str] = []
            for raw_l, clean_l in zip(src.splitlines(), stripped_comments.splitlines()):
                s = clean_l.strip()
                if s.startswith("import "):
                    mod = s[len("import "):].strip()
                    if mod != "LockedSpec":
                        imp_lines.append(f"import {mod}")
                elif s.startswith("set_option autoImplicit") or s.startswith("set_option relaxedAutoImplicit"):
                    continue
                else:
                    body_out.append(raw_l)
            return imp_lines, "\n".join(body_out).strip()

        imps_1, body_1 = _split_imports_and_body(locked_spec_source)
        imps_2, body_2 = _split_imports_and_body(candidate_source)
        all_imports = sorted(set(imps_1 + imps_2))

        merged_module = (
            "\n".join(all_imports)
            + "\n\nset_option autoImplicit false\nset_option relaxedAutoImplicit false\n\n"
            + f"namespace SciDiscovery.Theories.{theory_module_name}\n\n"
            + body_1
            + "\n\n"
            + body_2
            + f"\n\nend SciDiscovery.Theories.{theory_module_name}\n"
        )

        # Build immutable regression lock entry in `SciDiscovery/Regression/Suite.lean`
        fq_ns = f"SciDiscovery.Theories.{theory_module_name}"
        if is_unified_multi_regime:
            reg_args = " ".join(f"{fq_ns}.CandidateSubmission.Regime_{i}" for i in range(1, num_regimes + 1))
            expected_ty = (
                f"{fq_ns}.LockedSpec.ExpectedUnifiedExplanationType "
                f"{fq_ns}.CandidateSubmission.CandidateMechanism "
                f"{fq_ns}.CandidateSubmission.MasterObservable {reg_args}"
            )
        else:
            expected_ty = (
                f"{fq_ns}.LockedSpec.ExpectedExplanationType "
                f"{fq_ns}.CandidateSubmission.CandidateMechanism "
                f"{fq_ns}.CandidateSubmission.SteadyStateObservable"
            )

        lock_decl_name = f"lock_{theory_module_name}"
        imp_stmt = f"import SciDiscovery.Theories.{theory_module_name}"

        new_suite = prev_suite
        if imp_stmt not in new_suite:
            new_suite = imp_stmt + "\n" + new_suite
        lock_snippet = (
            f"\ntheorem {lock_decl_name} : {expected_ty} :=\n"
            f"  {fq_ns}.CandidateSubmission.mechanism_explains_phenomenon\n"
        )
        if f"theorem {lock_decl_name} " not in new_suite and f"def {lock_decl_name} " not in new_suite:
            new_suite = new_suite.replace(
                "end SciDiscovery.Regression",
                lock_snippet + "\nend SciDiscovery.Regression",
            )

        new_root = prev_root
        if imp_stmt not in new_root:
            new_root = imp_stmt + "\n" + new_root

        # `P0-04-c`: Idempotent double-commit guard — identical merged bytes already in formal library
        if (
            prev_theory is not None
            and prev_theory == merged_module
            and imp_stmt in prev_root
            and (f"theorem {lock_decl_name} " in prev_suite or f"def {lock_decl_name} " in prev_suite)
        ):
            return True, theory_path, f"IDEMPOTENT_ALREADY_COMMITTED:{theory_module_name}"

        try:
            theory_path.write_text(merged_module, encoding="utf-8")
            suite_lean.write_text(new_suite, encoding="utf-8")
            root_lean.write_text(new_root, encoding="utf-8")

            ok, build_log = self._run_lake_build()
            if not ok:
                raise RuntimeError(f"Regression `lake build` failed:\n{build_log}")

            # `P0-04-b`: Post-merge out-of-band `#print axioms` check on the final merged regression lock declaration!
            elan_bin = Path.home() / ".elan" / "bin"
            base_path = os.environ.get("PATH", "")
            env = {
                **os.environ,
                "PATH": f"{elan_bin}:{base_path}" if elan_bin.exists() and str(elan_bin) not in base_path else base_path,
            }
            with tempfile.NamedTemporaryFile(
                mode="w",
                suffix=".lean",
                prefix=f"_ReleaseAxiomAudit_{theory_module_name}_",
                dir=str(self.lean_workspace_dir),
                delete=False,
                encoding="utf-8",
            ) as rf:
                rf.write(
                    f"import SciDiscovery.Regression.Suite\n"
                    f"#print axioms SciDiscovery.Regression.{lock_decl_name}\n"
                )
                rel_audit_p = Path(rf.name)
            try:
                p_ax = subprocess.run(
                    ["lake", "env", "lean", str(rel_audit_p)],
                    cwd=str(self.lean_workspace_dir),
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout_sec,
                )
            finally:
                if rel_audit_p.exists():
                    rel_audit_p.unlink()

            ax_out = ((p_ax.stdout or "") + "\n" + (p_ax.stderr or "")).strip()
            if p_ax.returncode != 0:
                raise RuntimeError(f"Post-merge axiom verification failed:\n{ax_out}")
            ax_map, ax_errs = pg.parse_print_axioms_strict(ax_out)
            fq_lock = f"SciDiscovery.Regression.{lock_decl_name}"
            if ax_errs or fq_lock not in ax_map:
                raise RuntimeError(
                    f"Post-merge `#print axioms` missing or malformed for `{fq_lock}`: errors={ax_errs}"
                )
            bad_ax = set(ax_map[fq_lock]) & pg.FORBIDDEN_KERNEL_AXIOMS
            if bad_ax:
                raise RuntimeError(f"Forbidden kernel escape axioms detected post-merge: {sorted(bad_ax)}")

            return True, theory_path, build_log + f"\n[PostMergeAxiomsVerified {fq_lock}: {ax_map[fq_lock]}]"
        except Exception as exc:
            # Atomic rollback!
            root_lean.write_text(prev_root, encoding="utf-8")
            suite_lean.write_text(prev_suite, encoding="utf-8")
            if prev_theory is None:
                if theory_path.exists():
                    theory_path.unlink()
            else:
                theory_path.write_text(prev_theory, encoding="utf-8")
            return False, theory_path, str(exc)

    def verify_and_commit_single_phenomenon(
        self,
        proposal: Dict[str, Any],
        frozen_target: Dict[str, Any],
        handoff_contract: Dict[str, Any],
        prover_callback: LeanProverCallback,
        theory_module_name: str,
        geometry_invariants: Optional[Dict[str, Any]] = None,
        commit_on_success: bool = True,
        curvature_lock: str = "auto",
        equilibrium_mode: str = "auto",
    ) -> HarnessCommitReport:
        """Auto-compiles `LockedSpec.lean` via unified `hybrid_spec_enhancer`, runs 4-gate audit, and commits."""
        comp_res = hse.compile_single_phenomenon_hybrid(
            proposal=proposal,
            frozen_target=frozen_target,
            handoff_contract=handoff_contract,
            geometry_invariants=geometry_invariants,
            spec_mode="fast",
            curvature_lock=curvature_lock,
            equilibrium_mode=equilibrium_mode,
        )
        locked_spec_src = comp_res["locked_spec_lean"]
        cand_stub_src = comp_res["candidate_stub_lean"]
        run_ws = self.runs_root_dir / handoff_contract["winning_proposal_id"]
        pg.initialize_locked_workspace(
            workspace_dir=run_ws,
            handoff_contract=handoff_contract,
            frozen_phenomenon_target=frozen_target,
            locked_spec_content=locked_spec_src,
            candidate_initial_content=cand_stub_src,
        )
        c7_snippets = self.rsi.run_c7_rational_cofactor_helper(proposal)
        return self._run_live_repair_and_commit(
            run_ws=run_ws,
            expected_sha256=handoff_contract["observable_spec_sha256"],
            prover_callback=prover_callback,
            theory_module_name=theory_module_name,
            commit_on_success=commit_on_success,
            is_unified_multi_regime=False,
            num_regimes=0,
            c7_cofactor_snippets=c7_snippets,
        )

    def verify_and_commit_unified_atlas(
        self,
        registry: Dict[str, Any],
        basis: Dict[str, Any],
        winning_candidate: Dict[str, Any],
        unified_contract: Dict[str, Any],
        prover_callback: LeanProverCallback,
        theory_module_name: str,
        commit_on_success: bool = True,
        curvature_lock: str = "auto",
        couple_master_postulate: bool = True,
    ) -> HarnessCommitReport:
        """Auto-compiles multi-regime `LockedSpec.lean` via unified `hybrid_spec_enhancer`, audits, and commits."""
        comp_res = hse.compile_unified_atlas_hybrid(
            registry=registry,
            basis=basis,
            winning_candidate=winning_candidate,
            unified_contract=unified_contract,
            spec_mode="fast",
            curvature_lock=curvature_lock,
            couple_master_postulate=couple_master_postulate,
        )
        locked_spec_src = comp_res["locked_spec_lean"]
        cand_stub_src = comp_res["candidate_stub_lean"]
        run_ws = self.runs_root_dir / unified_contract["winning_formulation_id"]
        pg.initialize_locked_unified_workspace(
            workspace_dir=run_ws,
            unified_contract=unified_contract,
            expected_atlas_sha256=basis["atlas_snapshot_sha256"],
            locked_spec_content=locked_spec_src,
            candidate_initial_content=cand_stub_src,
        )
        c7_snippets = self.rsi.run_c7_rational_cofactor_helper(winning_candidate)
        return self._run_live_repair_and_commit(
            run_ws=run_ws,
            expected_sha256=unified_contract["atlas_snapshot_sha256"],
            prover_callback=prover_callback,
            theory_module_name=theory_module_name,
            commit_on_success=commit_on_success,
            is_unified_multi_regime=True,
            num_regimes=len(unified_contract["verified_regime_obligations"]),
            c7_cofactor_snippets=c7_snippets,
        )

    def _run_live_repair_and_commit(
        self,
        run_ws: Path,
        expected_sha256: str,
        prover_callback: LeanProverCallback,
        theory_module_name: str,
        commit_on_success: bool,
        is_unified_multi_regime: bool,
        num_regimes: int,
        c7_cofactor_snippets: Optional[List[str]] = None,
    ) -> HarnessCommitReport:
        self.rsi.verify_tcb_integrity()
        spec_path = run_ws / pg.LOCKED_SPEC_FILENAME
        cand_path = run_ws / pg.CANDIDATE_FILENAME
        cand_olean = run_ws / "CandidateMechanism.olean"
        immutable_spec = spec_path.read_text(encoding="utf-8")

        repair_prompt: Optional[str] = None
        total_tokens = 0
        diag_history: List[str] = []
        last_report: Dict[str, Any] = {}
        pending_retrieved_ids: List[str] = []
        last_failed_source: Optional[str] = None
        last_failed_diags: List[Dict[str, Any]] = []
        rsi_learned: List[str] = []
        indexed_lemmas = 0

        for attempt in range(1, self.max_attempts + 1):
            cur_cand = cand_path.read_text(encoding="utf-8")
            new_cand, tok = prover_callback(immutable_spec, attempt, cur_cand, repair_prompt)
            total_tokens += tok
            cand_path.write_text(new_cand, encoding="utf-8")
            if cand_olean.exists():
                cand_olean.unlink()

            report = pg.audit_candidate_proof(
                workspace_dir=run_ws,
                expected_observable_sha256=expected_sha256,
                timeout_sec=self.timeout_sec,
                lean_runner=None,  # REAL Lean 4.36.0 + Mathlib4 kernel execution!
                lean_project_root=self.lean_workspace_dir,
            )
            last_report = report

            if report["passed"]:
                # Close the Harness2 RSI feedback loop: reward retrieved rules & reflect on `(Fail -> Pass)`!
                if pending_retrieved_ids:
                    self.rsi.record_retrieval_outcome(pending_retrieved_ids, passed=True)
                if last_failed_source is not None and last_failed_diags:
                    rsi_learned = self.rsi.reflect_on_lean_repair(
                        failed_source=last_failed_source,
                        failed_diagnostics=last_failed_diags,
                        passing_source=new_cand,
                    )

                committed = False
                reg_ok = True
                t_path_str: Optional[str] = None
                if commit_on_success:
                    ok_c, t_path, build_msg = self.atomic_commit_verified_theory(
                        theory_module_name=theory_module_name,
                        locked_spec_source=immutable_spec,
                        candidate_source=new_cand,
                        is_unified_multi_regime=is_unified_multi_regime,
                        num_regimes=num_regimes,
                    )
                    committed = ok_c
                    reg_ok = ok_c
                    t_path_str = str(t_path) if ok_c else None
                    if ok_c:
                        indexed_lemmas = self.rsi.index_committed_theory_lemmas(theory_module_name, t_path)
                    else:
                        diag_history.append(f"Regression guard rolled back commit: {build_msg[:400]}")

                self.rsi.verify_tcb_integrity()
                return HarnessCommitReport(
                    verified=True,
                    committed_to_library=committed,
                    theory_module_name=theory_module_name if committed else None,
                    theory_file_path=t_path_str,
                    attempts_used=attempt,
                    lean_tokens_used=total_tokens,
                    gatekeeper_report=report,
                    regression_build_ok=reg_ok,
                    diagnostics_history=diag_history,
                    rsi_learned_entries=rsi_learned,
                    indexed_lemmas_count=indexed_lemmas,
                )

            # Record failed outcome against previously retrieved hints (auto-quarantining flaky rules!)
            if pending_retrieved_ids:
                self.rsi.record_retrieval_outcome(pending_retrieved_ids, passed=False)

            if report["status"] == "LOCK_TAMPERED":
                os.chmod(spec_path, 0o644)
                spec_path.write_text(immutable_spec, encoding="utf-8")
                os.chmod(spec_path, 0o444)

            repair_prompt, pending_retrieved_ids, parsed_diags = format_structured_repair_prompt(
                report,
                attempt,
                self.max_attempts,
                self.memory,
                rsi_manager=self.rsi,
                locked_spec_lean=immutable_spec,
                c7_cofactor_snippets=c7_cofactor_snippets,
            )
            last_failed_source = new_cand
            last_failed_diags = [asdict(d) for d in parsed_diags]
            diag_history.append(repair_prompt)

        self.rsi.verify_tcb_integrity()
        return HarnessCommitReport(
            verified=False,
            committed_to_library=False,
            theory_module_name=None,
            theory_file_path=None,
            attempts_used=self.max_attempts,
            lean_tokens_used=total_tokens,
            gatekeeper_report=last_report,
            regression_build_ok=False,
            diagnostics_history=diag_history,
            rsi_learned_entries=[],
            indexed_lemmas_count=0,
        )


# =============================================================================
# LIVE REAL-KERNEL SELF-TEST: Stage 0/1 + 13-Paper Atlas -> Real Lean 4.36 Kernel
# =============================================================================
def _build_verified_single_phenomenon_proof(use_broken_mathlib_ident: bool = False) -> str:
    """Complete `sorry`-free Lean 4.36 proof discharging auto-compiled `compile_single_phenomenon_spec`."""
    const_nhds_ident = "Filter.tendsto_const_nhds" if use_broken_mathlib_ident else "tendsto_const_nhds"
    return f"""import LockedSpec

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace CandidateSubmission

abbrev CandidateMechanism := LockedSpec.LockedParameters

def SteadyStateObservable (m : CandidateMechanism) (x y : ℝ) : Prop :=
  LockedSpec.LockedMechanismPostulate m x y

theorem mechanism_nonvacuous : Nonempty CandidateMechanism :=
  ⟨⟨(1 : ℝ), (1 : ℝ), (1 : ℝ), by norm_num, by norm_num, by norm_num⟩⟩

noncomputable def closedCurve (m : CandidateMechanism) (x : ℝ) : ℝ :=
  if (0 : ℝ) ≤ x then m.C_cap * ((m.r_in * x) / (m.r_in * x + m.r_out)) else (0 : ℝ)

lemma denom_pos (m : CandidateMechanism) {{x : ℝ}} (hx : (0 : ℝ) ≤ x) :
    (0 : ℝ) < m.r_in * x + m.r_out := by
  have h1 : (0 : ℝ) ≤ m.r_in * x := mul_nonneg (le_of_lt m.h_r_in) hx
  linarith [m.h_r_out]

theorem mechanism_explains_phenomenon :
    LockedSpec.ExpectedExplanationType CandidateMechanism SteadyStateObservable := by
  refine ⟨⟨id, Function.surjective_id, fun _ _ _ => Iff.rfl⟩, ?_⟩
  intro m
  refine ⟨closedCurve m, ?_, ?_⟩
  · intro x hx
    have hd : (0 : ℝ) < m.r_in * x + m.r_out := denom_pos m hx
    have hd_ne : m.r_in * x + m.r_out ≠ (0 : ℝ) := ne_of_gt hd
    have hcurve : closedCurve m x = m.C_cap * ((m.r_in * x) / (m.r_in * x + m.r_out)) := by
      simp [closedCurve, hx]
    have h_ss : SteadyStateObservable m x (closedCurve m x) := by
      refine ⟨(m.r_in * x) / (m.r_in * x + m.r_out), ⟨?_, ?_⟩, ?_, ?_⟩
      · exact div_nonneg (mul_nonneg (le_of_lt m.h_r_in) hx) (le_of_lt hd)
      · exact (div_lt_one hd).mpr (by linarith [m.h_r_out])
      · have h_div : ((m.r_in * x) / (m.r_in * x + m.r_out)) * (m.r_in * x + m.r_out) = m.r_in * x :=
          div_mul_cancel₀ (m.r_in * x) hd_ne
        apply mul_right_cancel₀ hd_ne
        linear_combination -(m.r_in * x + m.r_out) * h_div
      · exact hcurve
    refine ⟨⟨closedCurve m x, h_ss, ?_⟩, h_ss⟩
    rintro y ⟨b_prob, _hb, h_bal, h_y⟩
    have h_lin : b_prob * (m.r_in * x + m.r_out) = m.r_in * x := by linarith
    have h_b : b_prob = (m.r_in * x) / (m.r_in * x + m.r_out) := (eq_div_iff hd_ne).mpr h_lin
    rw [h_y, h_b, hcurve]
  · refine
      {{ zero_at_origin_1 := by
          refine ⟨by simp [closedCurve], ?_⟩
          have h_eq : (fun x : ℝ => m.C_cap * ((m.r_in * x) / (m.r_in * x + m.r_out))) =ᶠ[nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))] closedCurve m := by
            filter_upwards [self_mem_nhdsWithin] with x hx
            have hx_nn : (0 : ℝ) ≤ x := le_of_lt (Set.mem_Ioi.mp hx)
            simp [closedCurve, hx_nn]
          refine Filter.Tendsto.congr' h_eq ?_
          have hd0 : m.r_in * (0 : ℝ) + m.r_out ≠ (0 : ℝ) := by linarith [m.h_r_out]
          have h_cont : ContinuousAt (fun x : ℝ => m.C_cap * ((m.r_in * x) / (m.r_in * x + m.r_out))) (0 : ℝ) := by
            refine continuousAt_const.mul (ContinuousAt.div (continuousAt_const.mul continuousAt_id) ?_ hd0)
            exact (continuousAt_const.mul continuousAt_id).add continuousAt_const
          have ht : Filter.Tendsto (fun x : ℝ => m.C_cap * ((m.r_in * x) / (m.r_in * x + m.r_out))) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds (m.C_cap * ((m.r_in * (0 : ℝ)) / (m.r_in * (0 : ℝ) + m.r_out)))) :=
            h_cont.tendsto.mono_left nhdsWithin_le_nhds
          have h_zval : m.C_cap * ((m.r_in * (0 : ℝ)) / (m.r_in * (0 : ℝ) + m.r_out)) = (0 : ℝ) := by simp
          rw [h_zval] at ht
          exact ht
        limit_pos_finite_2 := by
          refine ⟨m.C_cap, m.h_C_cap, ?_⟩
          have h_eq : (fun x : ℝ => m.C_cap * ((1 : ℝ) - m.r_out / (m.r_in * x + m.r_out))) =ᶠ[Filter.atTop] closedCurve m := by
            filter_upwards [Filter.eventually_ge_atTop (0 : ℝ)] with x hx
            have hd_ne : m.r_in * x + m.r_out ≠ (0 : ℝ) := ne_of_gt (denom_pos m hx)
            simp only [closedCurve, hx, ↓reduceIte]
            field_simp
            ring
          refine Filter.Tendsto.congr' h_eq ?_
          have h_top : Filter.Tendsto (fun x : ℝ => m.r_in * x + m.r_out) Filter.atTop Filter.atTop :=
            Filter.Tendsto.atTop_add (Filter.Tendsto.const_mul_atTop m.h_r_in Filter.tendsto_id) {const_nhds_ident}
          have h_z : Filter.Tendsto (fun x : ℝ => m.r_out / (m.r_in * x + m.r_out)) Filter.atTop (nhds (0 : ℝ)) := by
            simpa [div_eq_mul_inv] using Filter.Tendsto.const_mul m.r_out (Filter.Tendsto.inv_tendsto_atTop h_top)
          have h_o : Filter.Tendsto (fun x : ℝ => (1 : ℝ) - m.r_out / (m.r_in * x + m.r_out)) Filter.atTop (nhds (1 : ℝ)) := by
            simpa using Filter.Tendsto.sub {const_nhds_ident} h_z
          simpa using Filter.Tendsto.const_mul m.C_cap h_o
        strict_mono_domain := by
          intro x₁ hx₁ x₂ hx₂ hlt
          have hp1 : (0 : ℝ) ≤ x₁ := Set.mem_Ici.mp hx₁
          have hp2 : (0 : ℝ) ≤ x₂ := Set.mem_Ici.mp hx₂
          have hd₁ : (0 : ℝ) < m.r_in * x₁ + m.r_out := denom_pos m hp1
          have hd₂ : (0 : ℝ) < m.r_in * x₂ + m.r_out := denom_pos m hp2
          simp only [closedCurve, hp1, hp2, ↓reduceIte]
          refine mul_lt_mul_of_pos_left ?_ m.h_C_cap
          rw [div_lt_div_iff₀ hd₁ hd₂]
          have h_prod : (0 : ℝ) < m.r_in * m.r_out := mul_pos m.h_r_in m.h_r_out
          nlinarith
        onset_scaling := by
          refine ⟨(m.C_cap * m.r_in) / m.r_out, div_pos (mul_pos m.h_C_cap m.h_r_in) m.h_r_out, ?_⟩
          have h_eq : (fun x : ℝ => (m.C_cap * m.r_in) / (m.r_in * x + m.r_out)) =ᶠ[nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))] (fun x : ℝ => closedCurve m x / x) := by
            filter_upwards [self_mem_nhdsWithin] with x hx
            have hx_pos : (0 : ℝ) < x := Set.mem_Ioi.mp hx
            have hx_ne : x ≠ (0 : ℝ) := ne_of_gt hx_pos
            have hx_nn : (0 : ℝ) ≤ x := le_of_lt hx_pos
            have hd_ne : m.r_in * x + m.r_out ≠ (0 : ℝ) := ne_of_gt (denom_pos m hx_nn)
            simp only [closedCurve, hx_nn, ↓reduceIte]
            field_simp
          refine Filter.Tendsto.congr' h_eq ?_
          have hd0 : m.r_in * (0 : ℝ) + m.r_out ≠ (0 : ℝ) := by linarith [m.h_r_out]
          have h_cont : ContinuousAt (fun x : ℝ => (m.C_cap * m.r_in) / (m.r_in * x + m.r_out)) (0 : ℝ) := by
            refine ContinuousAt.div continuousAt_const ?_ hd0
            exact (continuousAt_const.mul continuousAt_id).add continuousAt_const
          have ht : Filter.Tendsto (fun x : ℝ => (m.C_cap * m.r_in) / (m.r_in * x + m.r_out)) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds ((m.C_cap * m.r_in) / (m.r_in * (0 : ℝ) + m.r_out))) :=
            h_cont.tendsto.mono_left nhdsWithin_le_nhds
          have h_kval : (m.C_cap * m.r_in) / (m.r_in * (0 : ℝ) + m.r_out) = (m.C_cap * m.r_in) / m.r_out := by simp
          rw [h_kval] at ht
          exact ht }}

end CandidateSubmission
"""


def _build_verified_unified_4regime_proof() -> str:
    """Complete `sorry`-free Lean 4.36 proof discharging auto-compiled 4-regime `compile_unified_atlas_spec`."""
    return """import LockedSpec

set_option autoImplicit false
set_option relaxedAutoImplicit false

namespace CandidateSubmission

abbrev CandidateMechanism := LockedSpec.LockedMasterParameters

def canonicalWitness : CandidateMechanism :=
  ⟨(1 : ℝ), (1 : ℝ), (1 : ℝ), (1 : ℝ), by norm_num, by norm_num, by norm_num, by norm_num⟩

noncomputable def k_des (m : CandidateMechanism) (T_inv : ℝ) : ℝ :=
  m.k_d0 * Real.exp (-m.T_ads * T_inv)

lemma k_des_pos (m : CandidateMechanism) (T_inv : ℝ) : (0 : ℝ) < k_des m T_inv :=
  mul_pos m.h_k_d0 (Real.exp_pos _)

lemma denom_pos (m : CandidateMechanism) {P : ℝ} (hP : (0 : ℝ) ≤ P) (T_inv : ℝ) :
    (0 : ℝ) < m.k_a * P + k_des m T_inv := by
  have h1 : (0 : ℝ) ≤ m.k_a * P := mul_nonneg (le_of_lt m.h_k_a) hP
  linarith [k_des_pos m T_inv]

/-- Master observable slice dispatcher:
    - idx 0 (`C3_monotone_relax`): transient relaxation rate `dq_dt(q)` at reference `P=1, T_inv=1`
    - idx 1 (`C1_static_equilib`): isothermal steady-state uptake `q_eq(P)` at reference `T_inv=1`
    - idx 2 (`C2_static_equilib`): ultra-low-pressure steady-state curve `q_eq(P)` for `P -> 0+` onset
    - idx 3 (`C4_static_equilib`): cooling steady-state curve `q_eq(T_inv)` at reference `P=1` -/
noncomputable def MasterObservable (m : CandidateMechanism) (regimeIdx : ℕ) (x : ℝ) : ℝ :=
  match regimeIdx with
  | 0 => m.k_a * (1 : ℝ) * (m.N_max - x) - k_des m (1 : ℝ) * x
  | 3 => m.N_max * ((m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + k_des m x))
  | _ => if (0 : ℝ) ≤ x then m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ))) else (0 : ℝ)

/-- Every slice observable satisfies `LockedSpec.LockedMasterPostulate`! -/
theorem master_observable_satisfies_postulate (m : CandidateMechanism) (P : ℝ) (hP : (0 : ℝ) ≤ P) (T_inv : ℝ) :
    LockedSpec.LockedMasterPostulate m P T_inv
      (m.N_max * ((m.k_a * P) / (m.k_a * P + k_des m T_inv))) (0 : ℝ) := by
  unfold LockedSpec.LockedMasterPostulate k_des
  have hd_pos : (0 : ℝ) < m.k_a * P + m.k_d0 * Real.exp (-(m.T_ads * T_inv)) := by
    have h := denom_pos m hP T_inv
    unfold k_des at h
    have heq : -(m.T_ads * T_inv) = -m.T_ads * T_inv := by ring
    rw [heq]
    exact h
  have hd_ne : m.k_a * P + m.k_d0 * Real.exp (-(m.T_ads * T_inv)) ≠ (0 : ℝ) := ne_of_gt hd_pos
  have heq2 : -m.T_ads * T_inv = -(m.T_ads * T_inv) := by ring
  rw [heq2]
  have h_div : ((m.k_a * P) / (m.k_a * P + m.k_d0 * Real.exp (-(m.T_ads * T_inv)))) *
      (m.k_a * P + m.k_d0 * Real.exp (-(m.T_ads * T_inv))) = m.k_a * P :=
    div_mul_cancel₀ (m.k_a * P) hd_ne
  apply mul_right_cancel₀ hd_ne
  linear_combination (m.N_max * (m.k_a * P + m.k_d0 * Real.exp (-(m.T_ads * T_inv)))) * h_div

def Regime_1 (_m : CandidateMechanism) : Prop := True
def Regime_2 (_m : CandidateMechanism) : Prop := True
def Regime_3 (_m : CandidateMechanism) : Prop := True
def Regime_4 (_m : CandidateMechanism) : Prop := True

theorem mechanism_nonvacuous : Nonempty CandidateMechanism := ⟨canonicalWitness⟩
theorem regime_1_nonvacuous : Nonempty { m : CandidateMechanism // Regime_1 m } := ⟨⟨canonicalWitness, trivial⟩⟩
theorem regime_2_nonvacuous : Nonempty { m : CandidateMechanism // Regime_2 m } := ⟨⟨canonicalWitness, trivial⟩⟩
theorem regime_3_nonvacuous : Nonempty { m : CandidateMechanism // Regime_3 m } := ⟨⟨canonicalWitness, trivial⟩⟩
theorem regime_4_nonvacuous : Nonempty { m : CandidateMechanism // Regime_4 m } := ⟨⟨canonicalWitness, trivial⟩⟩

theorem mechanism_explains_phenomenon :
    LockedSpec.ExpectedUnifiedExplanationType
      CandidateMechanism MasterObservable Regime_1 Regime_2 Regime_3 Regime_4 := by
  refine ⟨⟨id, Function.surjective_id⟩, ?_⟩
  intro m
  have hkd1 : (0 : ℝ) < k_des m (1 : ℝ) := k_des_pos m (1 : ℝ)
  refine ⟨?_, ?_, ?_, ?_⟩
  · -- Regime 1 (`C3_monotone_relax`): `StrictAntiOn` relaxation rate in `q`
    intro _
    refine { strict_anti_domain := ?_ }
    intro q₁ _hq₁ q₂ _hq₂ hlt
    simp only [MasterObservable]
    nlinarith [m.h_k_a, hkd1]
  · -- Regime 2 (`C1_static_equilib`): Isothermal Monolayer Saturation + Onset
    intro _
    refine
      { zero_at_origin_1 := by
          refine ⟨by simp [MasterObservable], ?_⟩
          have h_eq : (fun x : ℝ => m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ)))) =ᶠ[nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))] (MasterObservable m 1) := by
            filter_upwards [self_mem_nhdsWithin] with x hx
            have hx_nn : (0 : ℝ) ≤ x := le_of_lt (Set.mem_Ioi.mp hx)
            simp [MasterObservable, hx_nn]
          refine Filter.Tendsto.congr' h_eq ?_
          have hd0 : m.k_a * (0 : ℝ) + k_des m (1 : ℝ) ≠ (0 : ℝ) := by linarith [hkd1]
          have h_cont : ContinuousAt (fun x : ℝ => m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ)))) (0 : ℝ) := by
            refine continuousAt_const.mul (ContinuousAt.div (continuousAt_const.mul continuousAt_id) ?_ hd0)
            exact (continuousAt_const.mul continuousAt_id).add continuousAt_const
          have ht : Filter.Tendsto (fun x : ℝ => m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ)))) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds (m.N_max * ((m.k_a * (0 : ℝ)) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ))))) :=
            h_cont.tendsto.mono_left nhdsWithin_le_nhds
          have h_zval : m.N_max * ((m.k_a * (0 : ℝ)) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ))) = (0 : ℝ) := by simp
          rw [h_zval] at ht
          exact ht
        limit_pos_finite_2 := by
          refine ⟨m.N_max, m.h_N_max, ?_⟩
          have h_eq : (fun x : ℝ => m.N_max * ((1 : ℝ) - k_des m (1 : ℝ) / (m.k_a * x + k_des m (1 : ℝ)))) =ᶠ[Filter.atTop] (MasterObservable m 1) := by
            filter_upwards [Filter.eventually_ge_atTop (0 : ℝ)] with x hx
            have hd_ne : m.k_a * x + k_des m (1 : ℝ) ≠ (0 : ℝ) := ne_of_gt (denom_pos m hx (1 : ℝ))
            simp only [MasterObservable, hx, ↓reduceIte]
            field_simp
            ring
          refine Filter.Tendsto.congr' h_eq ?_
          have h_top : Filter.Tendsto (fun x : ℝ => m.k_a * x + k_des m (1 : ℝ)) Filter.atTop Filter.atTop :=
            Filter.Tendsto.atTop_add (Filter.Tendsto.const_mul_atTop m.h_k_a Filter.tendsto_id) tendsto_const_nhds
          have h_z : Filter.Tendsto (fun x : ℝ => k_des m (1 : ℝ) / (m.k_a * x + k_des m (1 : ℝ))) Filter.atTop (nhds (0 : ℝ)) := by
            simpa [div_eq_mul_inv] using Filter.Tendsto.const_mul (k_des m (1 : ℝ)) (Filter.Tendsto.inv_tendsto_atTop h_top)
          have h_o : Filter.Tendsto (fun x : ℝ => (1 : ℝ) - k_des m (1 : ℝ) / (m.k_a * x + k_des m (1 : ℝ))) Filter.atTop (nhds (1 : ℝ)) := by
            simpa using Filter.Tendsto.sub tendsto_const_nhds h_z
          simpa using Filter.Tendsto.const_mul m.N_max h_o
        strict_mono_domain := by
          intro x₁ hx₁ x₂ hx₂ hlt
          have hp1 : (0 : ℝ) ≤ x₁ := Set.mem_Ici.mp hx₁
          have hp2 : (0 : ℝ) ≤ x₂ := Set.mem_Ici.mp hx₂
          have hd₁ : (0 : ℝ) < m.k_a * x₁ + k_des m (1 : ℝ) := denom_pos m hp1 (1 : ℝ)
          have hd₂ : (0 : ℝ) < m.k_a * x₂ + k_des m (1 : ℝ) := denom_pos m hp2 (1 : ℝ)
          simp only [MasterObservable, hp1, hp2, ↓reduceIte]
          refine mul_lt_mul_of_pos_left ?_ m.h_N_max
          rw [div_lt_div_iff₀ hd₁ hd₂]
          have h_prod : (0 : ℝ) < m.k_a * k_des m (1 : ℝ) := mul_pos m.h_k_a hkd1
          nlinarith
        onset_scaling := by
          refine ⟨(m.N_max * m.k_a) / k_des m (1 : ℝ), div_pos (mul_pos m.h_N_max m.h_k_a) hkd1, ?_⟩
          have h_eq : (fun x : ℝ => (m.N_max * m.k_a) / (m.k_a * x + k_des m (1 : ℝ))) =ᶠ[nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))] (fun x : ℝ => MasterObservable m 1 x / x) := by
            filter_upwards [self_mem_nhdsWithin] with x hx
            have hx_pos : (0 : ℝ) < x := Set.mem_Ioi.mp hx
            have hx_ne : x ≠ (0 : ℝ) := ne_of_gt hx_pos
            have hx_nn : (0 : ℝ) ≤ x := le_of_lt hx_pos
            have hd_ne : m.k_a * x + k_des m (1 : ℝ) ≠ (0 : ℝ) := ne_of_gt (denom_pos m hx_nn (1 : ℝ))
            simp only [MasterObservable, hx_nn, ↓reduceIte]
            field_simp
          refine Filter.Tendsto.congr' h_eq ?_
          have hd0 : m.k_a * (0 : ℝ) + k_des m (1 : ℝ) ≠ (0 : ℝ) := by linarith [hkd1]
          have h_cont : ContinuousAt (fun x : ℝ => (m.N_max * m.k_a) / (m.k_a * x + k_des m (1 : ℝ))) (0 : ℝ) := by
            refine ContinuousAt.div continuousAt_const ?_ hd0
            exact (continuousAt_const.mul continuousAt_id).add continuousAt_const
          have ht : Filter.Tendsto (fun x : ℝ => (m.N_max * m.k_a) / (m.k_a * x + k_des m (1 : ℝ))) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds ((m.N_max * m.k_a) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ)))) :=
            h_cont.tendsto.mono_left nhdsWithin_le_nhds
          have h_kval : (m.N_max * m.k_a) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ)) = (m.N_max * m.k_a) / k_des m (1 : ℝ) := by simp
          rw [h_kval] at ht
          exact ht }
  · -- Regime 3 (`C2_static_equilib`): Low-P Henry Linear Onset (`0+` limit & slope)
    intro _
    refine
      { zero_at_origin_1 := by
          refine ⟨by simp [MasterObservable], ?_⟩
          have h_eq : (fun x : ℝ => m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ)))) =ᶠ[nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))] (MasterObservable m 2) := by
            filter_upwards [self_mem_nhdsWithin] with x hx
            have hx_nn : (0 : ℝ) ≤ x := le_of_lt (Set.mem_Ioi.mp hx)
            simp [MasterObservable, hx_nn]
          refine Filter.Tendsto.congr' h_eq ?_
          have hd0 : m.k_a * (0 : ℝ) + k_des m (1 : ℝ) ≠ (0 : ℝ) := by linarith [hkd1]
          have h_cont : ContinuousAt (fun x : ℝ => m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ)))) (0 : ℝ) := by
            refine continuousAt_const.mul (ContinuousAt.div (continuousAt_const.mul continuousAt_id) ?_ hd0)
            exact (continuousAt_const.mul continuousAt_id).add continuousAt_const
          have ht : Filter.Tendsto (fun x : ℝ => m.N_max * ((m.k_a * x) / (m.k_a * x + k_des m (1 : ℝ)))) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds (m.N_max * ((m.k_a * (0 : ℝ)) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ))))) :=
            h_cont.tendsto.mono_left nhdsWithin_le_nhds
          have h_zval : m.N_max * ((m.k_a * (0 : ℝ)) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ))) = (0 : ℝ) := by simp
          rw [h_zval] at ht
          exact ht
        onset_scaling := by
          refine ⟨(m.N_max * m.k_a) / k_des m (1 : ℝ), div_pos (mul_pos m.h_N_max m.h_k_a) hkd1, ?_⟩
          have h_eq : (fun x : ℝ => (m.N_max * m.k_a) / (m.k_a * x + k_des m (1 : ℝ))) =ᶠ[nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))] (fun x : ℝ => MasterObservable m 2 x / x) := by
            filter_upwards [self_mem_nhdsWithin] with x hx
            have hx_pos : (0 : ℝ) < x := Set.mem_Ioi.mp hx
            have hx_ne : x ≠ (0 : ℝ) := ne_of_gt hx_pos
            have hx_nn : (0 : ℝ) ≤ x := le_of_lt hx_pos
            have hd_ne : m.k_a * x + k_des m (1 : ℝ) ≠ (0 : ℝ) := ne_of_gt (denom_pos m hx_nn (1 : ℝ))
            simp only [MasterObservable, hx_nn, ↓reduceIte]
            field_simp
          refine Filter.Tendsto.congr' h_eq ?_
          have hd0 : m.k_a * (0 : ℝ) + k_des m (1 : ℝ) ≠ (0 : ℝ) := by linarith [hkd1]
          have h_cont : ContinuousAt (fun x : ℝ => (m.N_max * m.k_a) / (m.k_a * x + k_des m (1 : ℝ))) (0 : ℝ) := by
            refine ContinuousAt.div continuousAt_const ?_ hd0
            exact (continuousAt_const.mul continuousAt_id).add continuousAt_const
          have ht : Filter.Tendsto (fun x : ℝ => (m.N_max * m.k_a) / (m.k_a * x + k_des m (1 : ℝ))) (nhdsWithin (0 : ℝ) (Set.Ioi (0 : ℝ))) (nhds ((m.N_max * m.k_a) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ)))) :=
            h_cont.tendsto.mono_left nhdsWithin_le_nhds
          have h_kval : (m.N_max * m.k_a) / (m.k_a * (0 : ℝ) + k_des m (1 : ℝ)) = (m.N_max * m.k_a) / k_des m (1 : ℝ) := by simp
          rw [h_kval] at ht
          exact ht }
  · -- Regime 4 (`C4_static_equilib`): Exothermic Cooling Uptake Enhancement (`T_inv -> +oo` & `StrictMonoOn`)
    intro _
    have hP1 : (0 : ℝ) ≤ (1 : ℝ) := by norm_num
    refine
      { limit_pos_finite_1 := by
          refine ⟨m.N_max, m.h_N_max, ?_⟩
          have h_exp_z : Filter.Tendsto (fun β : ℝ => Real.exp (-m.T_ads * β)) Filter.atTop (nhds (0 : ℝ)) := by
            have h_neg : Filter.Tendsto (fun β : ℝ => -m.T_ads * β) Filter.atTop Filter.atBot := by
              have h_pos : Filter.Tendsto (fun β : ℝ => m.T_ads * β) Filter.atTop Filter.atTop :=
                Filter.Tendsto.const_mul_atTop m.h_T_ads Filter.tendsto_id
              have h_neg_map : Filter.Tendsto (fun y : ℝ => -y) Filter.atTop Filter.atBot := Filter.tendsto_neg_atTop_atBot
              have h_comp : ((fun y : ℝ => -y) ∘ (fun β : ℝ => m.T_ads * β)) = (fun β : ℝ => -m.T_ads * β) := by
                funext β
                simp [Function.comp]
              rw [← h_comp]
              exact h_neg_map.comp h_pos
            exact Real.tendsto_exp_atBot.comp h_neg
          have h_kd_z : Filter.Tendsto (fun β : ℝ => k_des m β) Filter.atTop (nhds (0 : ℝ)) := by
            simpa [k_des] using Filter.Tendsto.const_mul m.k_d0 h_exp_z
          have h_den : Filter.Tendsto (fun β : ℝ => m.k_a * (1 : ℝ) + k_des m β) Filter.atTop (nhds (m.k_a * (1 : ℝ) + (0 : ℝ))) :=
            tendsto_const_nhds.add h_kd_z
          have h_ka_ne : m.k_a * (1 : ℝ) + (0 : ℝ) ≠ (0 : ℝ) := by linarith [m.h_k_a]
          have h_frac : Filter.Tendsto (fun β : ℝ => (m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + k_des m β)) Filter.atTop (nhds ((m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + (0 : ℝ)))) :=
            Filter.Tendsto.div tendsto_const_nhds h_den h_ka_ne
          have h_mul : Filter.Tendsto (fun β : ℝ => m.N_max * ((m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + k_des m β))) Filter.atTop (nhds (m.N_max * ((m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + (0 : ℝ))))) :=
            Filter.Tendsto.const_mul m.N_max h_frac
          have h_target : m.N_max * ((m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + (0 : ℝ))) = m.N_max := by
            simp [ne_of_gt m.h_k_a]
          rw [h_target] at h_mul
          change Filter.Tendsto (fun β : ℝ => m.N_max * ((m.k_a * (1 : ℝ)) / (m.k_a * (1 : ℝ) + k_des m β))) Filter.atTop (nhds m.N_max)
          exact h_mul
        strict_mono_domain := by
          intro β₁ _hβ₁ β₂ _hβ₂ hlt
          have hd₁ : (0 : ℝ) < m.k_a * (1 : ℝ) + k_des m β₁ := denom_pos m hP1 β₁
          have hd₂ : (0 : ℝ) < m.k_a * (1 : ℝ) + k_des m β₂ := denom_pos m hP1 β₂
          have hexp : Real.exp (-m.T_ads * β₂) < Real.exp (-m.T_ads * β₁) :=
            Real.exp_lt_exp.mpr (by nlinarith [m.h_T_ads])
          have hkd_lt : k_des m β₂ < k_des m β₁ := mul_lt_mul_of_pos_left hexp m.h_k_d0
          simp only [MasterObservable]
          refine mul_lt_mul_of_pos_left ?_ m.h_N_max
          rw [div_lt_div_iff₀ hd₁ hd₂]
          nlinarith [m.h_k_a] }

end CandidateSubmission
"""


def _run_live_real_kernel_self_test() -> None:
    """Executes end-to-end Stage 0/1 & 13-Paper Unified Atlas formalization on the REAL Lean 4.36 kernel."""
    with tempfile.TemporaryDirectory(prefix="live_lean_harness_") as tmp_runs:
        harness = ScientificLean4Harness(
            lean_workspace_dir=DEFAULT_LEAN_WORKSPACE,
            runs_root_dir=Path(tmp_runs),
            max_attempts=3,
        )

        # ---------------------------------------------------------------------
        # LIVE TEST 1: Stage 0 Firewall -> Auto-Compiled Spec -> Repair -> Real Lean 4.36 Commit
        # ---------------------------------------------------------------------
        target_card = lbf.build_sample_seed_target_card()
        locked_sha = tg.canonical_observable_sha256(target_card["frozen_phenomenon_target"])
        raw_batch = lbf.build_sample_raw_literature_batch(locked_sha)
        packet, _ledger = lbf.compile_and_compress_literature_batch(target_card, raw_batch)

        win_prop = packet["proposer_output"]["proposals"][0]  # P1_anon_stochastic_m1 (Queueing/Langmuir class)
        handoff_single = {
            "winning_proposal_id": win_prop["proposal_id"],
            "observable_spec_sha256": locked_sha,
            "locked_observable_spec": target_card["frozen_phenomenon_target"]["observable_signature"],
            "mechanism_structure_spec": win_prop["mechanism_title"],
            "mandatory_non_vacuity_obligation": "Nonempty CandidateMechanism",
            "requires_postulate_linter": False,
            "target_theorem_informal_statement": "Two-state blocking balance entails saturating uptake.",
        }

        def _single_prover_cb(
            _spec: str, attempt: int, _cur: str, repair_prompt: Optional[str]
        ) -> Tuple[str, int]:
            if attempt == 1:
                # Attempt 1 injects `Filter.tendsto_const_nhds` so the REAL Lean 4.36 compiler fails & triggers memory!
                return _build_verified_single_phenomenon_proof(use_broken_mathlib_ident=True), 4100
            if attempt == 2:
                assert repair_prompt is not None and "tendsto_const_nhds" in repair_prompt, repair_prompt
                assert "Triggered c6 On-Demand Proof Skills:" in repair_prompt, repair_prompt
                assert "c7 Deterministic SymPy Cofactor Tactics:" in repair_prompt, repair_prompt
            if attempt == 3:
                raise AssertionError(f"Attempt 2 failed unexpectedly:\n{repair_prompt}")
            return _build_verified_single_phenomenon_proof(use_broken_mathlib_ident=False), 4800

        rep_single = harness.verify_and_commit_single_phenomenon(
            proposal=win_prop,
            frozen_target=target_card["frozen_phenomenon_target"],
            handoff_contract=handoff_single,
            prover_callback=_single_prover_cb,
            theory_module_name="TwoStateBlockingIsotherm",
            geometry_invariants=target_card["geometry_invariants"],
            commit_on_success=True,
        )
        assert rep_single.verified is True, rep_single
        assert rep_single.attempts_used == 2, rep_single
        assert rep_single.committed_to_library is True and rep_single.regression_build_ok is True, rep_single

        # ---------------------------------------------------------------------
        # LIVE TEST 2: 13-Paper Atlas -> MDL Unifier -> Auto-Compiled 4-Regime Spec -> Real Lean 4.36 Commit
        # ---------------------------------------------------------------------
        atlas_dir = Path(tmp_runs) / "live_atlas"
        registry = pau.build_sample_shared_registry()
        pau.init_atlas(atlas_dir, registry)
        for rec in pau.build_sample_incremental_phenomena_stream():
            pau.append_phenomenon_to_atlas(atlas_dir, rec)
        basis = pau.compile_atlas_basis(atlas_dir)

        cid_by_title = {c["medoid_regime_title"]: c["cluster_id"] for c in basis["spanning_clusters"]}
        pos = {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}
        proposal_batch = {
            "atlas_snapshot_sha256": basis["atlas_snapshot_sha256"],
            "candidates": [
                {
                    "formulation_id": "U1_kinetic_arrhenius_flow",
                    "formulation_paradigm": "dissipative_gradient_flow_ode",
                    "title": "Non-Isothermal Site-Conservation Kinetic Flow",
                    "scientific_core": "Single first-order adsorption-desorption rate ODE with Arrhenius desorption barrier.",
                    "universal_symbols": [
                        {"symbol": "k_a", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "Pa^-1 s^-1", "si_dimensions": [-1, 1, 1, 0, 0, 0, 0], "domain_bounds": pos},
                        {"symbol": "k_d0", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "s^-1", "si_dimensions": [0, 0, -1, 0, 0, 0, 0], "domain_bounds": pos},
                        {"symbol": "T_ads", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "K", "si_dimensions": [0, 0, 0, 0, 1, 0, 0], "domain_bounds": pos},
                        {"symbol": "N_max", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": pos},
                    ],
                    "master_postulates": [
                        {
                            "statement": "Master non-isothermal adsorption-desorption flux balance",
                            "sympy_lhs": "dq_dt",
                            "relation": "==",
                            "sympy_rhs": "k_a * P * (N_max - q) - k_d0 * exp(-T_ads * T_inv) * q",
                        }
                    ],
                    "regime_specializations": [
                        {"cluster_id": cid_by_title["Dissipative First-Order Coverage Relaxation dq/dt(q)"], "regime_condition_note": "Full transient rate law", "asymptotic_regime": "full_domain", "substitutions": [], "regime_witness": []},
                        {"cluster_id": cid_by_title["Isothermal Monolayer Saturating Uptake"], "regime_condition_note": "Isothermal steady state dq_dt=0", "asymptotic_regime": "full_domain", "substitutions": [{"target_symbol": "dq_dt", "assigned_sympy_expr": "0"}], "regime_witness": []},
                        {"cluster_id": cid_by_title["Ultra-Low-Pressure Linear Henry Onset"], "regime_condition_note": "Low-P steady state onset", "asymptotic_regime": "onset_zero_plus", "substitutions": [{"target_symbol": "dq_dt", "assigned_sympy_expr": "0"}], "regime_witness": []},
                        {"cluster_id": cid_by_title["Exothermic Cooling Uptake Enhancement q(P, T_inv)"], "regime_condition_note": "Cooling steady state", "asymptotic_regime": "full_domain", "substitutions": [{"target_symbol": "dq_dt", "assigned_sympy_expr": "0"}], "regime_witness": []},
                    ],
                    "distinguishing_new_prediction": "Relaxation rate scales linearly with P.",
                    "expected_lean_imports": ["Mathlib.Analysis.SpecialFunctions.ExpDeriv"],
                },
                {
                    "formulation_id": "U2_unbounded_linear",
                    "formulation_paradigm": "renormalization_scaling_law",
                    "title": "Unbounded Linear Ansatz",
                    "scientific_core": "Proportional uptake.",
                    "universal_symbols": [
                        {"symbol": "alpha_lin", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2 Pa^-1", "si_dimensions": [-1, -1, 2, 0, 0, 1, 0], "domain_bounds": pos},
                    ],
                    "master_postulates": [
                        {"statement": "Linear law", "sympy_lhs": "q", "relation": "==", "sympy_rhs": "alpha_lin * P"}
                    ],
                    "regime_specializations": [
                        {"cluster_id": cid_by_title["Ultra-Low-Pressure Linear Henry Onset"], "regime_condition_note": "Low P", "asymptotic_regime": "onset_zero_plus", "substitutions": [], "regime_witness": []},
                    ],
                    "distinguishing_new_prediction": "Unbounded.",
                    "expected_lean_imports": ["Mathlib.Data.Real.Basic"],
                },
            ],
        }
        decision = pau.evaluate_unified_formulations(atlas_dir, proposal_batch)
        uni_contract = decision["unified_lean4_handoff_contract"]
        assert uni_contract is not None

        def _unified_prover_cb(
            _spec: str, _attempt: int, _cur: str, _repair: Optional[str]
        ) -> Tuple[str, int]:
            return _build_verified_unified_4regime_proof(), 6100

        rep_uni = harness.verify_and_commit_unified_atlas(
            registry=registry,
            basis=basis,
            winning_candidate=proposal_batch["candidates"][0],
            unified_contract=uni_contract,
            prover_callback=_unified_prover_cb,
            theory_module_name="UnifiedKineticArrheniusFlow",
            commit_on_success=True,
            curvature_lock="none",
            couple_master_postulate=False,
        )
        assert rep_uni.verified is True, rep_uni
        assert rep_uni.committed_to_library is True and rep_uni.regression_build_ok is True, rep_uni

        # ---------------------------------------------------------------------
        # LIVE TEST 3: Regression Guard Atomic Rollback Probe
        # ---------------------------------------------------------------------
        ok_bad, bad_path, _err = harness.atomic_commit_verified_theory(
            theory_module_name="SabotagedRegressionProbe",
            locked_spec_source="import Mathlib.Data.Real.Basic\nnamespace LockedSpec\ndef ExpectedExplanationType (M : Type) (S : M → ℝ → ℝ → Prop) : Prop := False\nend LockedSpec\n",
            candidate_source="namespace CandidateSubmission\ndef CandidateMechanism := Unit\ndef SteadyStateObservable (_ : CandidateMechanism) (_ _ : ℝ) : Prop := True\ntheorem mechanism_explains_phenomenon : NonexistentBrokenIdent := trivial\nend CandidateSubmission\n",
        )
        assert ok_bad is False, "Sabotaged commit MUST fail lake build!"
        assert not bad_path.exists(), "Sabotaged theory file MUST be rolled back!"
        clean_after_rollback, _ = harness._run_lake_build()
        assert clean_after_rollback is True, "Library must build cleanly after atomic rollback!"

    print(
        "LIVE_REAL_LEAN4_MATHLIB_HARNESS_SELF_TEST_PASSED:",
        json.dumps(
            {
                "single_phenomenon_commit": {
                    "module": rep_single.theory_module_name,
                    "file": rep_single.theory_file_path,
                    "attempts_used": rep_single.attempts_used,
                    "axioms": rep_single.gatekeeper_report["main_theorem_axioms"],
                },
                "unified_4_regime_atlas_commit": {
                    "module": rep_uni.theory_module_name,
                    "file": rep_uni.theory_file_path,
                    "attempts_used": rep_uni.attempts_used,
                    "nonvacuity_axioms": rep_uni.gatekeeper_report["nonvacuity_axioms"],
                    "main_theorem_axioms": rep_uni.gatekeeper_report["main_theorem_axioms"],
                },
                "regression_rollback_guard": "VERIFIED_ATOMIC_ROLLBACK",
            },
            indent=2,
        ),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Live Scientific Lean 4.36 + Mathlib4 Formalization Harness")
    parser.add_argument("--self-test", action="store_true", help="Run real Lean 4.36 + Mathlib4 end-to-end verification & regression commit tests")
    parser.add_argument("--verify-library", action="store_true", help="Run `lake build` on the committed SciDiscovery library")
    parser.add_argument("--lean-workspace", type=Path, default=DEFAULT_LEAN_WORKSPACE)
    args = parser.parse_args()

    if args.self_test:
        _run_live_real_kernel_self_test()
        return
    if args.verify_library:
        h = ScientificLean4Harness(lean_workspace_dir=args.lean_workspace)
        ok, log = h._run_lake_build()
        print(log)
        sys.exit(0 if ok else 1)
    parser.print_help()


if __name__ == "__main__":
    main()
