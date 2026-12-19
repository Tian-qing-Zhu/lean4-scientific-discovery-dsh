#!/usr/bin/env python3
"""Harness2-Inspired Recursive Self-Improvement (RSI) Manager with Immutable TCB Guard.

Adopts the four high-value mechanisms from Google Research's `harness2` (arXiv:2610.14224)
while enforcing four hard boundaries that prevent open-world RSI failure modes:

  ADOPTED FROM HARNESS2:
    1. Two-Tier Cost-Separated Component Tree (`rsi_harness_tree/`):
       - `c3` Always-On Core Pitfalls (`<= 2,048` B) + Verified Lemma Index
       - `c5` Stage 0 Subagent Morphism/Query Strategies (`<= 2,048` B)
       - `c6` On-Demand AST-Triggered `SKILL.md` Proof Blueprints (`0` idle tokens; `<= 1,536` B each)
       - `c7` Deterministic SymPy-to-Lean `linear_combination` Cofactor Synthesizer (`0` LLM tokens)
    2. Post-Repair Behavioral Contrast Reflection (`reflect_on_lean_repair`):
       - Diffs `(Failed Attempt k -> Passing Attempt k+1)` post-mortem to extract new `c3` API fixes
         and `c6` tactic skills without wasting multi-rollout probes on 1-shot passes.
    3. Stage 0 Verifier-Guided `Probe-Compose` (`compose_stage0_literature_probes`):
       - Composes non-isomorphic survivors across Stage 0 search/morphism probes using exact
         Gate 0-5 survival yield as the oracle (zero soft LLM `judge.py` calls).
    4. Byte-Budget Tree Validation + Win-Rate Quarantine Fallback:
       - Enforces hard UTF-8 byte caps per tier and auto-quarantines learned entries whose
         empirical repair win-rate drops below `0.25` after `>= 3` retrievals.

  HARD BOUNDARIES BLOCKING HARNESS2 NEGATIVE EFFECTS:
    - Immutable TCB Tripwire (`verify_tcb_integrity`): SHA-256 locks all 5 gatekeepers/compilers
      and 3 JSON Schema markdown specs so RSI can NEVER reward-hack the grader.
    - Epistemic Neutrality Scanner (`check_epistemic_neutrality`): Blocks scientific mechanism
      biases ("prefer rational", "avoid variational/cooperative") from entering `c3`/`c5`/`c6`.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import sympy as sp

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import literature_boundary_firewall as lbf
import triage_gatekeeper as tg

DEFAULT_RSI_TREE_DIR = HERE / "rsi_harness_tree"

# Immutable Trusted Computing Base (TCB): RSI is cryptographically forbidden from editing these!
IMMUTABLE_TCB_FILES: Tuple[str, ...] = (
    "phenomenon_unification_prompts_and_schemas.md",
    "frontier_literature_prompts_and_schemas.md",
    "lean4_triage_prompts_and_schemas.md",
    "phenomenon_atlas_unifier.py",
    "literature_boundary_firewall.py",
    "triage_gatekeeper.py",
    "lean4_spec_compiler.py",
    "lean4_proof_gatekeeper.py",
    "physics_epistemic_engine.py",
    "experimental_data_curator.py",
    "derivation_pedagogy_compiler.py",
    "research_problem_compass.py",
    "dual_gear_policy.py",
)

MAX_C3_BYTES = 2048
MAX_C5_BYTES = 2048
MAX_SINGLE_C6_SKILL_BYTES = 1536
MAX_COMBINED_ACTIVE_C6_BYTES = 2600
MIN_RETRIEVALS_FOR_QUARANTINE = 3
MIN_EMPIRICAL_WIN_RATE = 0.25

# Epistemic Neutrality Guard: blocks scientific streetlight lock-in inside persistent memory!
EPISTEMIC_BIAS_PATTERNS = re.compile(
    r"\b(?:prefer|avoid|skip|ignore|always\s+propose|only\s+propose|never\s+propose)\s+"
    r"(?:rational|langmuir|linear|polynomial|variational|cooperative|stochastic|pde|ode|"
    r"thermodynamic|markov|master\s+equation|continuum)\b",
    flags=re.IGNORECASE,
)


class TCBViolationError(RuntimeError):
    """Raised if any Trusted Computing Base gatekeeper, compiler, or schema is modified."""


class HarnessTreeBudgetError(ValueError):
    """Raised when an RSI edit violates component byte budgets or epistemic neutrality."""


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def check_epistemic_neutrality(text: str) -> None:
    """Rejects learned rules that bias which physical hypothesis to prefer (Streetlight Lock-In)."""
    m = EPISTEMIC_BIAS_PATTERNS.search(text)
    if m:
        raise HarnessTreeBudgetError(
            f"Epistemic neutrality violation: learned memory cannot encode scientific hypothesis bias ('{m.group(0)}')."
        )


def compute_tcb_manifest(project_root: Path = HERE) -> Dict[str, str]:
    manifest: Dict[str, str] = {}
    for rel_name in IMMUTABLE_TCB_FILES:
        p = project_root / rel_name
        if p.exists():
            manifest[rel_name] = _sha256_bytes(p.read_bytes())
    return manifest


class Harness2RSIManager:
    """Manages the two-tier `rsi_harness_tree/` with TCB tripwires, byte caps, and win-rate tracking."""

    def __init__(
        self,
        tree_dir: Path = DEFAULT_RSI_TREE_DIR,
        project_root: Path = HERE,
    ) -> None:
        self.tree_dir = tree_dir.resolve()
        self.project_root = project_root.resolve()
        self.c3_path = self.tree_dir / "c3_core_memory" / "core_pitfalls.json"
        self.lemma_index_path = self.tree_dir / "c3_core_memory" / "verified_lemma_index.json"
        self.c5_path = self.tree_dir / "c5_stage0_strategies" / "morphism_and_query_memory.json"
        self.c6_manifest_path = self.tree_dir / "c6_motif_skills" / "manifest.json"
        self.outcome_ledger_path = self.tree_dir / "attempt_outcome_ledger.json"
        self.tcb_snapshot = compute_tcb_manifest(self.project_root)
        self._ensure_initialized()
        self.validate_tree()

    def _ensure_initialized(self) -> None:
        self.c3_path.parent.mkdir(parents=True, exist_ok=True)
        self.c5_path.parent.mkdir(parents=True, exist_ok=True)
        self.c6_manifest_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.c3_path.exists():
            self.c3_path.write_text(
                json.dumps({"schema_version": "2.4", "max_utf8_bytes": MAX_C3_BYTES, "rules": []}, indent=2) + "\n",
                encoding="utf-8",
            )
        if not self.c5_path.exists():
            self.c5_path.write_text(
                json.dumps({"schema_version": "2.4", "max_utf8_bytes": MAX_C5_BYTES, "strategies": []}, indent=2) + "\n",
                encoding="utf-8",
            )
        if not self.c6_manifest_path.exists():
            self.c6_manifest_path.write_text(
                json.dumps(
                    {
                        "schema_version": "2.4",
                        "max_skill_bytes": MAX_SINGLE_C6_SKILL_BYTES,
                        "max_active_skills_per_prompt": 2,
                        "max_combined_active_bytes": MAX_COMBINED_ACTIVE_C6_BYTES,
                        "skills": [],
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
        if not self.lemma_index_path.exists():
            self.lemma_index_path.write_text(json.dumps({"lemmas": []}, indent=2) + "\n", encoding="utf-8")
        if not self.outcome_ledger_path.exists():
            self.outcome_ledger_path.write_text(
                json.dumps({"processed_retrieval_keys": [], "processed_outcome_keys": []}, indent=2) + "\n",
                encoding="utf-8",
            )

    def verify_tcb_integrity(self) -> None:
        """Verifies zero bytes changed across all 8 TCB gatekeepers, compilers, and schemas."""
        live = compute_tcb_manifest(self.project_root)
        if live != self.tcb_snapshot:
            changed = [
                k for k in set(live) | set(self.tcb_snapshot) if live.get(k) != self.tcb_snapshot.get(k)
            ]
            raise TCBViolationError(
                f"CRITICAL TCB TAMPERING DETECTED: RSI cannot modify gatekeepers/schemas {sorted(changed)}!"
            )

    def validate_tree(self) -> Dict[str, int]:
        """Enforces `tree.py`-style hard byte caps and epistemic neutrality across `c3`, `c5`, `c6`."""
        self.verify_tcb_integrity()

        c3_data = json.loads(self.c3_path.read_text(encoding="utf-8"))
        c3_bytes = len(_canonical_bytes(c3_data))
        if c3_bytes > MAX_C3_BYTES:
            raise HarnessTreeBudgetError(f"c3 core_pitfalls.json ({c3_bytes}B) exceeds {MAX_C3_BYTES}B cap.")
        for r in c3_data.get("rules", []):
            check_epistemic_neutrality(r["fix_guidance"])

        c5_data = json.loads(self.c5_path.read_text(encoding="utf-8"))
        c5_bytes = len(_canonical_bytes(c5_data))
        if c5_bytes > MAX_C5_BYTES:
            raise HarnessTreeBudgetError(f"c5 morphism_and_query_memory.json ({c5_bytes}B) exceeds {MAX_C5_BYTES}B cap.")
        for s in c5_data.get("strategies", []):
            check_epistemic_neutrality(s["actionable_rule"])

        c6_manifest = json.loads(self.c6_manifest_path.read_text(encoding="utf-8"))
        max_skill_seen = 0
        for sk in c6_manifest.get("skills", []):
            sk_path = self.c6_manifest_path.parent / sk["path"]
            if not sk_path.exists():
                raise HarnessTreeBudgetError(f"Missing c6 skill file: {sk_path}")
            raw_b = len(sk_path.read_bytes())
            max_skill_seen = max(max_skill_seen, raw_b)
            if raw_b > MAX_SINGLE_C6_SKILL_BYTES:
                raise HarnessTreeBudgetError(
                    f"c6 skill '{sk['skill_id']}' ({raw_b}B) exceeds {MAX_SINGLE_C6_SKILL_BYTES}B cap."
                )
            check_epistemic_neutrality(sk_path.read_text(encoding="utf-8"))

        return {
            "c3_bytes": c3_bytes,
            "c5_bytes": c5_bytes,
            "max_c6_skill_bytes": max_skill_seen,
        }

    # -------------------------------------------------------------------------
    # 1. Two-Tier Retrieval (`c3` Pitfalls + `c6` Triggered Skills + `c7` Cofactors + Lemmas)
    # -------------------------------------------------------------------------
    @staticmethod
    def _win_rate(passes: int, retrievals: int) -> float:
        return (passes + 1.0) / (retrievals + 2.0)  # Laplace-smoothed empirical win rate

    def retrieve_for_lean_attempt(
        self,
        locked_spec_lean: str,
        raw_error_text: str,
        error_categories: Set[str],
        attempt_key: Optional[str] = None,
    ) -> Tuple[List[str], List[str], List[str], List[str]]:
        """Retrieves `(c3_hints, c6_skill_snippets, reusable_lemmas, retrieved_ids)` within O(1) byte caps."""
        self.verify_tcb_integrity()
        retrieved_ids: List[str] = []
        ledger = json.loads(self.outcome_ledger_path.read_text(encoding="utf-8"))
        seen_ret_keys = set(ledger.get("processed_retrieval_keys", []))
        should_increment = (attempt_key is None) or (attempt_key not in seen_ret_keys)

        # A. `c3` Always-On Pitfalls (matched by error trigger or category, ordered by empirical win-rate)
        c3_data = json.loads(self.c3_path.read_text(encoding="utf-8"))
        c3_candidates = [
            r
            for r in c3_data.get("rules", [])
            if not r.get("quarantined", False)
            and (r["trigger_pattern"] in raw_error_text or r["category"] in error_categories)
        ]
        c3_candidates.sort(
            key=lambda r: self._win_rate(r["passes_after_retrieval"], r["retrievals"]),
            reverse=True,
        )
        c3_hints: List[str] = []
        for r in c3_candidates[:3]:
            if should_increment:
                r["retrievals"] += 1
            retrieved_ids.append(f"c3:{r['rule_id']}")
            c3_hints.append(f"[{r['category']}] {r['fix_guidance']}")
        if should_increment:
            self.c3_path.write_text(json.dumps(c3_data, indent=2) + "\n", encoding="utf-8")

        # B. `c6` On-Demand AST-Triggered Proof Skills (`0` tokens unless `LockedSpec.lean` or error triggers!)
        c6_manifest = json.loads(self.c6_manifest_path.read_text(encoding="utf-8"))
        combined_trigger_surface = f"{locked_spec_lean}\n{raw_error_text}"
        matched_skills = [
            sk
            for sk in c6_manifest.get("skills", [])
            if not sk.get("quarantined", False)
            and any(trig in combined_trigger_surface for trig in sk["ast_triggers"])
        ]
        matched_skills.sort(
            key=lambda sk: self._win_rate(sk["passes_after_retrieval"], sk["retrievals"]),
            reverse=True,
        )

        c6_snippets: List[str] = []
        used_bytes = 0
        max_active = int(c6_manifest.get("max_active_skills_per_prompt", 2))
        for sk in matched_skills[:max_active]:
            sk_path = self.c6_manifest_path.parent / sk["path"]
            body = sk_path.read_text(encoding="utf-8").strip()
            b_len = len(body.encode("utf-8"))
            if used_bytes + b_len > MAX_COMBINED_ACTIVE_C6_BYTES:
                continue
            used_bytes += b_len
            if should_increment:
                sk["retrievals"] += 1
            retrieved_ids.append(f"c6:{sk['skill_id']}")
            c6_snippets.append(body)
        if should_increment:
            self.c6_manifest_path.write_text(json.dumps(c6_manifest, indent=2) + "\n", encoding="utf-8")
            if attempt_key is not None:
                ret_list = list(ledger.get("processed_retrieval_keys", []))
                ret_list.append(attempt_key)
                ledger["processed_retrieval_keys"] = ret_list[-512:]
                self.outcome_ledger_path.write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")

        # C. Verified `SciDiscovery` Reusable Lemma Signatures
        lemma_data = json.loads(self.lemma_index_path.read_text(encoding="utf-8"))
        reusable_lemmas: List[str] = []
        for lem in lemma_data.get("lemmas", []):
            if any(tok in combined_trigger_surface for tok in lem.get("motif_tokens", [])):
                reusable_lemmas.append(f"{lem['module']}.{lem['name']} : {lem['signature']}")
            if len(reusable_lemmas) >= 3:
                break

        return c3_hints, c6_snippets, reusable_lemmas, retrieved_ids

    def record_retrieval_outcome(
        self,
        retrieved_ids: List[str],
        passed: bool,
        *,
        attempt_key: Optional[str] = None,
        is_infrastructure_fault: bool = False,
    ) -> List[str]:
        """Updates empirical win-rates idempotently; infra timeouts never penalize rule win-rates (`P1-04`)."""
        if not retrieved_ids:
            return []

        ledger = json.loads(self.outcome_ledger_path.read_text(encoding="utf-8"))
        seen_out = set(ledger.get("processed_outcome_keys", []))
        if attempt_key is not None and attempt_key in seen_out:
            return []

        quarantined_now: List[str] = []
        id_set = set(retrieved_ids)

        c3_data = json.loads(self.c3_path.read_text(encoding="utf-8"))
        for r in c3_data.get("rules", []):
            tag = f"c3:{r['rule_id']}"
            if tag in id_set:
                if is_infrastructure_fault and not passed:
                    r["retrievals"] = max(0, int(r["retrievals"]) - 1)
                elif passed:
                    r["passes_after_retrieval"] += 1
                elif (
                    not r.get("pinned", False)
                    and r["retrievals"] >= MIN_RETRIEVALS_FOR_QUARANTINE
                    and (r["passes_after_retrieval"] / float(r["retrievals"])) < MIN_EMPIRICAL_WIN_RATE
                ):
                    r["quarantined"] = True
                    quarantined_now.append(tag)
        self.c3_path.write_text(json.dumps(c3_data, indent=2) + "\n", encoding="utf-8")

        c6_manifest = json.loads(self.c6_manifest_path.read_text(encoding="utf-8"))
        for sk in c6_manifest.get("skills", []):
            tag = f"c6:{sk['skill_id']}"
            if tag in id_set:
                if is_infrastructure_fault and not passed:
                    sk["retrievals"] = max(0, int(sk["retrievals"]) - 1)
                elif passed:
                    sk["passes_after_retrieval"] += 1
                elif (
                    not sk.get("pinned", True)
                    and sk["retrievals"] >= MIN_RETRIEVALS_FOR_QUARANTINE
                    and (sk["passes_after_retrieval"] / float(sk["retrievals"])) < MIN_EMPIRICAL_WIN_RATE
                ):
                    sk["quarantined"] = True
                    quarantined_now.append(tag)
        self.c6_manifest_path.write_text(json.dumps(c6_manifest, indent=2) + "\n", encoding="utf-8")

        if attempt_key is not None:
            out_list = list(ledger.get("processed_outcome_keys", []))
            out_list.append(attempt_key)
            ledger["processed_outcome_keys"] = out_list[-512:]
            self.outcome_ledger_path.write_text(json.dumps(ledger, indent=2) + "\n", encoding="utf-8")

        return quarantined_now

    # -------------------------------------------------------------------------
    # 2. `c7` Deterministic SymPy-to-Lean Cofactor Hint Runner (0 LLM Tokens)
    # -------------------------------------------------------------------------
    def run_c7_rational_cofactor_helper(
        self,
        proposal_or_candidate: Dict[str, Any],
    ) -> List[str]:
        """Invokes `c7` SymPy polynomial division on steady-state postulates to emit exact `linear_combination` tactics."""
        c7_dir = self.tree_dir / "c7_helper_scripts"
        if str(c7_dir) not in sys.path:
            sys.path.insert(0, str(c7_dir))
        import sympy_linear_combination_synthesizer as c7_synth

        postulates = proposal_or_candidate.get("structural_postulates") or proposal_or_candidate.get("master_postulates") or []
        syms_meta = proposal_or_candidate.get("state_and_parameters") or proposal_or_candidate.get("universal_symbols") or []
        if not postulates or not syms_meta:
            return []

        sym_map: Dict[str, sp.Symbol] = {s["symbol"]: sp.Symbol(s["symbol"], positive=True, real=True) for s in syms_meta}
        # Also include common control/observable symbols appearing in postulates
        tok_re = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\b")
        for p in postulates:
            for t in tok_re.findall(p["sympy_lhs"]) + tok_re.findall(p["sympy_rhs"]):
                if t not in tg.SAFE_SYMPY_FUNCS and t not in sym_map:
                    sym_map[t] = sp.Symbol(t, real=True)

        fixed_names = {s["symbol"] for s in syms_meta if s.get("role") == "fixed_parameter"}
        state_names = [s["symbol"] for s in syms_meta if s.get("role") == "state_variable"]
        render_map = {name: (f"m.{name}" if name in fixed_names else name) for name in sym_map}

        snippets: List[str] = []
        for post in postulates:
            if post["relation"] != "==":
                continue
            try:
                lhs = tg._parse_expr(post["sympy_lhs"], sym_map)
                rhs = tg._parse_expr(post["sympy_rhs"], sym_map)
            except Exception:
                continue
            for sv_name in state_names:
                sv_sym = sym_map[sv_name]
                if sv_sym not in (lhs - rhs).free_symbols:
                    continue
                try:
                    sols = sp.solve(sp.Eq(lhs, rhs), sv_sym)
                except Exception:
                    continue
                if len(sols) != 1:
                    continue
                num, den = sp.fraction(sp.together(sols[0]))
                if den == 1:
                    continue
                res = c7_synth.synthesize_rational_clearing_tactic(
                    lhs, rhs, sv_sym, num, den, render_map, denom_nonzero_hyp="hd_ne"
                )
                if res is not None:
                    snippets.append(f"-- [c7 deterministic SymPy helper for `{sv_name}`]:\n{res[1]}")
        return snippets[:2]

    # -------------------------------------------------------------------------
    # 3. Post-Repair Behavioral Contrast Composer (`composer.py` + `library.py`)
    # -------------------------------------------------------------------------
    def add_c3_rule_bounded(
        self,
        rule_id: str,
        category: str,
        trigger_pattern: str,
        fix_guidance: str,
    ) -> bool:
        """Persists a new `c3` rule with Epistemic Neutrality + `<= 2,048` B eviction guard."""
        check_epistemic_neutrality(fix_guidance)
        c3_data = json.loads(self.c3_path.read_text(encoding="utf-8"))
        rules: List[Dict[str, Any]] = c3_data.get("rules", [])
        if any(r["trigger_pattern"] == trigger_pattern for r in rules):
            return False

        new_rule = {
            "rule_id": rule_id[:48],
            "category": category,
            "trigger_pattern": trigger_pattern[:80],
            "fix_guidance": fix_guidance[:200],
            "pinned": False,
            "retrievals": 0,
            "passes_after_retrieval": 0,
            "quarantined": False,
        }
        rules.append(new_rule)

        # Evict quarantined or lowest win-rate unpinned rules if byte cap exceeded
        while len(_canonical_bytes(c3_data)) > MAX_C3_BYTES:
            unpinned = [r for r in rules if not r.get("pinned", False) and r is not new_rule]
            if not unpinned:
                rules.remove(new_rule)
                return False
            worst = min(
                unpinned,
                key=lambda r: (
                    not r.get("quarantined", False),
                    self._win_rate(r["passes_after_retrieval"], r["retrievals"]),
                ),
            )
            rules.remove(worst)

        self.c3_path.write_text(json.dumps(c3_data, indent=2) + "\n", encoding="utf-8")
        self.validate_tree()
        return True

    def reflect_on_lean_repair(
        self,
        failed_source: str,
        failed_diagnostics: List[Dict[str, Any]],
        passing_source: str,
    ) -> List[str]:
        """Behavioral Contrast Reflection: extracts reusable `c3` API fixes or `c6` tactic skills from `(Fail -> Pass)`."""
        self.verify_tcb_integrity()
        learned: List[str] = []

        removed_lines: List[str] = []
        added_lines: List[str] = []
        for line in difflib.unified_diff(
            failed_source.splitlines(), passing_source.splitlines(), lineterm=""
        ):
            if line.startswith("---") or line.startswith("+++") or line.startswith("@@"):
                continue
            if line.startswith("-"):
                removed_lines.append(line[1:].strip())
            elif line.startswith("+"):
                added_lines.append(line[1:].strip())

        if not added_lines:
            return learned

        ident_re = re.compile(r"\b[A-Za-z_][A-Za-z0-9_']*(?:\.[A-Za-z_][A-Za-z0-9_']*)+\b")
        removed_fq = {m for ln in removed_lines for m in ident_re.findall(ln)}
        added_ids = {
            m
            for ln in added_lines
            for m in re.findall(r"\b[A-Za-z_][A-Za-z0-9_.']+\b", ln)
        } - removed_fq

        for diag in failed_diagnostics:
            cat = diag.get("category", "general_kernel_error")
            head = diag.get("headline", "")

            # 1. Invariant Mathlib identifier fix -> `c3` core pitfalls
            m_unk = re.search(r"Unknown constant `([^`]+)`|unknown identifier '([^']+)'", head)
            if m_unk:
                bad_id = m_unk.group(1) or m_unk.group(2)
                short_tail = bad_id.split(".")[-1]
                stem_tokens = [tok.lower() for tok in short_tail.split("_") if len(tok) >= 4]
                replacement = next(
                    (
                        aid
                        for aid in sorted(added_ids)
                        if aid != bad_id
                        and (
                            short_tail.lower() in aid.lower()
                            or any(st in aid.lower() for st in stem_tokens)
                        )
                    ),
                    None,
                )
                if replacement:
                    rid = "c3_learned_" + re.sub(r"[^a-z0-9]+", "_", bad_id.lower()).strip("_")[:28]
                    guidance = f"Replace unknown Mathlib v4.36 identifier `{bad_id}` with `{replacement}`."
                    if self.add_c3_rule_bounded(rid, "unknown_identifier", bad_id, guidance):
                        learned.append(f"c3:{rid}")

            # 2. Motif tactic synthesis -> `c6` on-demand skill if novel Mathlib tactics appeared in added_lines
            tactic_markers = [
                t
                for t in ("div_mul_cancel₀", "linear_combination", "ContinuousAt.div", "inv_tendsto_atTop", "exp_lt_exp")
                if any(t in ln for ln in added_lines) and not any(t in ln for ln in removed_lines)
            ]
            if tactic_markers:
                skill_slug = "learned_" + "_".join(re.sub(r"[^a-z0-9]+", "", t.lower())[:12] for t in tactic_markers[:2])
                c6_manifest = json.loads(self.c6_manifest_path.read_text(encoding="utf-8"))
                existing_ids = {s["skill_id"] for s in c6_manifest.get("skills", [])}
                if skill_slug not in existing_ids and len(existing_ids) < 8:
                    excerpt = "\n".join(f"  {ln}" for ln in added_lines[:6])[:600]
                    md_body = (
                        f"# Learned Skill: `{tactic_markers[0]}` Repair Pattern\n\n"
                        f"- Extracted from verified kernel repair on `{cat}`:\n"
                        f"```lean\n{excerpt}\n```\n"
                    )
                    if len(md_body.encode("utf-8")) <= MAX_SINGLE_C6_SKILL_BYTES:
                        check_epistemic_neutrality(md_body)
                        rel_p = f"{skill_slug}/SKILL.md"
                        sk_file = self.c6_manifest_path.parent / rel_p
                        sk_file.parent.mkdir(parents=True, exist_ok=True)
                        sk_file.write_text(md_body, encoding="utf-8")
                        c6_manifest["skills"].append(
                            {
                                "skill_id": skill_slug,
                                "path": rel_p,
                                "ast_triggers": tactic_markers[:2],
                                "pinned": False,
                                "retrievals": 1,
                                "passes_after_retrieval": 1,
                                "quarantined": False,
                            }
                        )
                        self.c6_manifest_path.write_text(json.dumps(c6_manifest, indent=2) + "\n", encoding="utf-8")
                        self.validate_tree()
                        learned.append(f"c6:{skill_slug}")

        return learned

    def index_committed_theory_lemmas(self, theory_module_name: str, theory_file_path: Path) -> int:
        """Extracts reusable `lemma` signatures from a newly committed `SciDiscovery/Theories/<Mod>.lean`."""
        src = theory_file_path.read_text(encoding="utf-8")
        lemma_re = re.compile(
            r"^\s*lemma\s+([A-Za-z_][A-Za-z0-9_']*)\s*(.*?)\s*:=\s*by\b",
            flags=re.MULTILINE | re.DOTALL,
        )
        data = json.loads(self.lemma_index_path.read_text(encoding="utf-8"))
        existing = {(l["module"], l["name"]) for l in data.get("lemmas", [])}
        added = 0
        for m in lemma_re.finditer(src):
            lname = m.group(1)
            sig = " ".join(m.group(2).split())[:180]
            fq_mod = f"SciDiscovery.Theories.{theory_module_name}.CandidateSubmission"
            if (fq_mod, lname) in existing:
                continue
            tokens = [t for t in re.findall(r"[A-Za-z_]{4,}", sig) if t not in {"CandidateMechanism", "Real"}][:5]
            data["lemmas"].append(
                {
                    "module": fq_mod,
                    "name": lname,
                    "signature": sig,
                    "motif_tokens": tokens or [lname],
                }
            )
            added += 1
        data["lemmas"] = data["lemmas"][-30:]  # Keep bounded
        self.lemma_index_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return added

    # -------------------------------------------------------------------------
    # 4. Stage 0 Verifier-Guided `Probe-Compose` & Morphism Memory (`c5`)
    # -------------------------------------------------------------------------
    def get_c5_stage0_guidance(self) -> str:
        """Returns compact `<= 2 KB` Stage 0 dimensional-morphism & double-blind lessons for search subagents."""
        c5_data = json.loads(self.c5_path.read_text(encoding="utf-8"))
        active = [s for s in c5_data.get("strategies", []) if not s.get("quarantined", False)]
        if not active:
            return ""
        lines = ["### LEARNED STAGE 0 MORPHISM & HYGIENE STRATEGIES (HARNESS RSI)"]
        for s in active[:5]:
            lines.append(f"- [{s['failure_gate']}] {s['actionable_rule']}")
        return "\n".join(lines)

    @staticmethod
    def _score_stage0_packet(packet: Dict[str, Any]) -> float:
        aud = packet["compression_audit"]
        return (
            3.0 * float(aud["surviving_unique_mechanisms"])
            + 0.5 * float(aud["merged_isomorphic_clones"])
            - 0.4 * float(len(aud["rejected_cards"]))
        )

    def compose_stage0_literature_probes(
        self,
        target_card: Dict[str, Any],
        probe_batches: List[Dict[str, Any]],
        stage0_dir: Optional[Path] = None,
        lean_project_root: Optional[Path] = None,
    ) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
        """Deterministic Gate-Scored Stage 0 `Probe-Compose` (zero soft LLM `judge.py` calls!).

        1. Scores each candidate Stage 0 batch using exact 6-gate firewall survival & diversity yield.
        2. Pools Gate-passing cards across anonymized probes into a composed batch respecting
           `search_boundary_plan` ring caps, re-runs the 6-gate firewall to merge clones & enforce `<= 8 KB`.
        3. Falls back to the single best probe if composition does not match or exceed best individual yield.
        4. Reflects on `(Rejected in Probe A -> Repaired in Probe B)` contrasts to update `c5` memory!
        """
        self.verify_tcb_integrity()
        if not probe_batches:
            raise ValueError("probe_batches must contain at least one RawLiteratureSearchBatch.")

        evaluated_probes: List[Tuple[float, int, Dict[str, Any], Dict[str, Any], Dict[str, Any]]] = []
        all_rejections: List[Dict[str, str]] = []

        for idx, batch in enumerate(probe_batches):
            pkt, led = lbf.compile_and_compress_literature_batch(
                target_card=target_card,
                raw_batch=batch,
                stage0_dir=None,
                lean_project_root=lean_project_root,
            )
            sc = self._score_stage0_packet(pkt)
            evaluated_probes.append((sc, idx, batch, pkt, led))
            all_rejections.extend(pkt["compression_audit"]["rejected_cards"])

        evaluated_probes.sort(key=lambda t: t[0], reverse=True)
        best_score, best_idx, best_batch, best_pkt, best_led = evaluated_probes[0]

        # Single probe fast-path
        if len(probe_batches) == 1:
            if stage0_dir is not None:
                best_pkt, best_led = lbf.compile_and_compress_literature_batch(
                    target_card, best_batch, stage0_dir=stage0_dir, lean_project_root=lean_project_root
                )
            return best_pkt, best_led, {"mode": "single_probe", "best_probe_score": best_score, "learned_c5": []}

        # Compose valid cards across probes in score order while respecting Ring 1 / Ring 2 / Total quotas
        plan = target_card["search_boundary_plan"]
        max_r1 = plan["max_ring1_cards"]
        max_r2 = plan["max_ring2_cards"]
        max_tot = plan["max_total_raw_cards"]

        composed_cards: List[Dict[str, Any]] = []
        seen_citations: Set[str] = set()
        r1_cnt = 0
        r2_cnt = 0
        exec_r1: Set[str] = set()
        exec_r2: Set[str] = set()

        for _sc, p_idx, batch, pkt, _led in evaluated_probes:
            rejected_ids = {r["raw_card_id"] for r in pkt["compression_audit"]["rejected_cards"]}
            exec_r1.update(batch["executed_ring1_queries"])
            exec_r2.update(batch["executed_ring2_queries"])
            for card in batch["candidate_cards"]:
                if card["raw_card_id"] in rejected_ids:
                    continue
                cit_key = (card["provenance_meta"]["citation_id"], card["provenance_meta"]["equation_locator"])
                if cit_key in seen_citations or len(composed_cards) >= max_tot:
                    continue
                if card["source_ring"] == "ring1_domain_foil":
                    if r1_cnt >= max_r1:
                        continue
                    r1_cnt += 1
                else:
                    if r2_cnt >= max_r2:
                        continue
                    r2_cnt += 1
                seen_citations.add(cit_key)
                remapped_card = dict(card)
                remapped_card["raw_card_id"] = f"R{len(composed_cards) + 1}_p{p_idx}_{card['raw_card_id'].split('_', 1)[-1]}"[:35]
                composed_cards.append(remapped_card)

        # Fallback guard (`selection.py` baseline protection)
        chosen_pkt, chosen_led = best_pkt, best_led
        mode_used = f"fallback_best_probe_{best_idx}"
        chosen_score = best_score

        if composed_cards:
            composed_batch = {
                "locked_target_sha256": best_batch["locked_target_sha256"],
                "executed_ring1_queries": sorted(exec_r1)[:5] or best_batch["executed_ring1_queries"],
                "executed_ring2_queries": sorted(exec_r2)[:6] or best_batch["executed_ring2_queries"],
                "candidate_cards": composed_cards,
            }
            comp_pkt, comp_led = lbf.compile_and_compress_literature_batch(
                target_card,
                composed_batch,
                stage0_dir=None,
                lean_project_root=lean_project_root,
            )
            comp_score = self._score_stage0_packet(comp_pkt)
            if comp_score >= best_score:
                chosen_pkt, chosen_led = comp_pkt, comp_led
                chosen_score = comp_score
                mode_used = "composed_multi_probe"
                best_batch = composed_batch

        if stage0_dir is not None:
            chosen_pkt, chosen_led = lbf.compile_and_compress_literature_batch(
                target_card, best_batch, stage0_dir=stage0_dir, lean_project_root=lean_project_root
            )

        # Distill behavioral contrasts from Gate 1/2 rejections into `c5` strategies (`<= 2,048` B)
        learned_c5 = self._distill_stage0_rejections_into_c5(all_rejections)
        self.verify_tcb_integrity()
        return (
            chosen_pkt,
            chosen_led,
            {
                "mode": mode_used,
                "best_single_probe_score": best_score,
                "final_composed_score": chosen_score,
                "learned_c5": learned_c5,
            },
        )

    def _distill_stage0_rejections_into_c5(self, rejections: List[Dict[str, str]]) -> List[str]:
        c5_data = json.loads(self.c5_path.read_text(encoding="utf-8"))
        strategies: List[Dict[str, Any]] = c5_data.get("strategies", [])
        existing_cues = {s["trigger_cue"] for s in strategies}
        learned: List[str] = []

        candidate_templates = [
            (
                "MORPHISM_OR_SI_UNIT_GATE",
                "unmapped foreign symbols",
                "Verify every variable token in source_lhs and source_rhs appears as a source_symbol key in symbol_morphism before emitting JSON.",
            ),
            (
                "MORPHISM_OR_SI_UNIT_GATE",
                "SI dimension mismatch",
                "Check LHS and RHS 7D SI exponent sums [M,L,T,I,Theta,N,J] on every postulate; introduce explicit physical coupling constants when bridging distinct observables.",
            ),
        ]

        for rej in rejections:
            reason = rej["reason"]
            gate = rej["gate_failed"]
            for tmpl_gate, cue, rule in candidate_templates:
                if gate == tmpl_gate and cue in reason and cue not in existing_cues:
                    check_epistemic_neutrality(rule)
                    sid = "c5_learned_" + re.sub(r"[^a-z0-9]+", "_", cue.lower()).strip("_")[:24]
                    new_s = {
                        "strategy_id": sid,
                        "failure_gate": gate,
                        "trigger_cue": cue,
                        "actionable_rule": rule,
                        "retrievals": 1,
                        "survival_improvements": 1,
                        "quarantined": False,
                    }
                    strategies.append(new_s)
                    if len(_canonical_bytes(c5_data)) <= MAX_C5_BYTES:
                        existing_cues.add(cue)
                        learned.append(sid)
                    else:
                        strategies.pop()

        if learned:
            self.c5_path.write_text(json.dumps(c5_data, indent=2) + "\n", encoding="utf-8")
            self.validate_tree()
        return learned


def _run_self_test() -> None:
    """Tests all 4 Harness2 RSI upgrades AND all 4 TCB / Epistemic / Win-Rate guardrails."""
    with tempfile.TemporaryDirectory(prefix="harness2_rsi_test_") as tmp_dir:
        tmp_tree = Path(tmp_dir) / "rsi_tree"
        # Copy seed tree into isolated temp tree
        for sub_p in DEFAULT_RSI_TREE_DIR.rglob("*"):
            if sub_p.is_file() and "__pycache__" not in sub_p.parts:
                dest = tmp_tree / sub_p.relative_to(DEFAULT_RSI_TREE_DIR)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(sub_p.read_bytes())

        mgr = Harness2RSIManager(tree_dir=tmp_tree, project_root=HERE)
        sizes = mgr.validate_tree()
        assert sizes["c3_bytes"] <= MAX_C3_BYTES and sizes["c5_bytes"] <= MAX_C5_BYTES

        # 1. Test Epistemic Neutrality Guard BLOCKS scientific streetlight bias!
        try:
            mgr.add_c3_rule_bounded(
                "c3_bad_streetlight",
                "general_kernel_error",
                "StrictConcaveOn",
                "Always prefer rational algebraic models and avoid variational or cooperative mechanisms.",
            )
            raise AssertionError("Expected HarnessTreeBudgetError on epistemic bias!")
        except HarnessTreeBudgetError:
            pass

        # 2. Test `c6` On-Demand AST-Triggered Skill Loading (`0` skills when AST has no triggers!)
        _, c6_empty, _, _ = mgr.retrieve_for_lean_attempt("structure Foo where x : Nat", "", set())
        assert c6_empty == [], f"Expected 0 idle c6 tokens on unrelated AST, got {c6_empty}"

        c3_h, c6_loaded, _, ret_ids = mgr.retrieve_for_lean_attempt(
            "Filter.Tendsto q (nhdsWithin 0 (Set.Ioi 0)) (nhds 0) ∧ Real.exp (-x) > 0",
            "Unknown constant `Filter.tendsto_const_nhds`",
            {"unknown_identifier"},
        )
        assert len(c3_h) >= 1 and len(c6_loaded) == 2, (c3_h, len(c6_loaded))
        mgr.record_retrieval_outcome(ret_ids, passed=True)

        # 3. Test Post-Repair Behavioral Contrast Reflection (`Fail -> Pass` learns new `c3` & `c6`!)
        failed_lean = (
            "theorem t : True := by\n"
            "  have h := OldNamespace.deprecated_tendsto_zero\n"
            "  sorry\n"
        )
        passing_lean = (
            "theorem t : True := by\n"
            "  have h := tendsto_nhds_of_metric\n"
            "  have h2 := div_mul_cancel₀ x hx\n"
            "  linear_combination -h2\n"
        )
        learned_items = mgr.reflect_on_lean_repair(
            failed_lean,
            [{"category": "unknown_identifier", "headline": "Unknown constant `OldNamespace.deprecated_tendsto_zero`"}],
            passing_lean,
        )
        assert any(x.startswith("c3:") for x in learned_items), learned_items

        # 4. Test Win-Rate Quarantine (`selection.py` toxic rule deactivation after 3 failed retrievals!)
        mgr.add_c3_rule_bounded("c3_flaky_hint", "type_mismatch", "FlakyTriggerToken", "Try norm_cast.")
        for _ in range(3):
            _, _, _, r_ids = mgr.retrieve_for_lean_attempt("", "FlakyTriggerToken", {"type_mismatch"})
            q_now = mgr.record_retrieval_outcome(r_ids, passed=False)
        assert "c3:c3_flaky_hint" in q_now, f"Expected flaky rule to be auto-quarantined, got {q_now}"

        # 5. Test `c7` Deterministic SymPy-to-Lean Cofactor Synthesizer
        target_card = lbf.build_sample_seed_target_card()
        locked_sha = tg.canonical_observable_sha256(target_card["frozen_phenomenon_target"])
        raw_batch_a = lbf.build_sample_raw_literature_batch(locked_sha)

        # 6. Test Stage 0 Verifier-Guided `Probe-Compose` across 2 complementary partial probes!
        # Probe A finds only 2 unique classes (omits R5); Probe B finds R5 + repaired R7 (2 unique classes).
        # Neither probe alone reaches 3 mechanisms, while Probe-Compose merges them to 3 unique classes <= 8 KB!
        probe_a = json.loads(json.dumps(raw_batch_a))
        probe_a["candidate_cards"] = [c for c in probe_a["candidate_cards"] if c["raw_card_id"] != "R5_two_channel_parallel_pool"]

        probe_b = json.loads(json.dumps(raw_batch_a))
        probe_b["candidate_cards"] = [
            c for c in probe_b["candidate_cards"]
            if c["raw_card_id"] in {"R5_two_channel_parallel_pool", "R6_prestige_leak_attempt", "R7_dimensionless_unit_leak"}
        ]
        for card in probe_b["candidate_cards"]:
            if card["raw_card_id"] == "R7_dimensionless_unit_leak":
                card["de_jargoned_mechanism_title"] = "Algebraic Quadratic-Norm Saturation"
                card["de_jargoned_hypothesis"] = "Bounded flux saturation across quadratic Euclidean norm denominator."
                card["source_postulates"] = [
                    {"statement": "Bounded algebraic quadratic-norm saturation", "source_lhs": "Y", "relation": "==", "source_rhs": "C_0 * X / sqrt(X**2 + X_s**2)"}
                ]
                card["introduced_symbols"].append(
                    {
                        "symbol": "P_s",
                        "role": "fixed_parameter",
                        "lean_carrier_type": "Real",
                        "physical_units": "Pa",
                        "si_dimensions": [1, -1, -2, 0, 0, 0, 0],
                        "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False},
                    }
                )
                card["symbol_morphism"].append({"source_symbol": "X_s", "target_sympy_expr": "P_s"})
            if card["raw_card_id"] == "R6_prestige_leak_attempt":
                card["de_jargoned_mechanism_title"] = "Unmapped Foreign Variable Card"
                card["de_jargoned_hypothesis"] = "Tests c5 unmapped symbol lesson extraction."
                card["source_postulates"] = [
                    {"statement": "Missing morphism", "source_lhs": "y", "relation": "==", "source_rhs": "mystery_unmapped_var * x"}
                ]

        comp_pkt, _comp_led, comp_meta = mgr.compose_stage0_literature_probes(
            target_card, [probe_a, probe_b]
        )
        assert comp_meta["mode"] == "composed_multi_probe", comp_meta
        assert comp_meta["final_composed_score"] > comp_meta["best_single_probe_score"], comp_meta
        assert comp_pkt["compression_audit"]["surviving_unique_mechanisms"] >= 3, comp_pkt["compression_audit"]
        assert comp_pkt["proposer_payload_utf8_bytes"] <= lbf.DEFAULT_MAX_PAYLOAD_BYTES
        assert "c5_learned_unmapped_foreign_symbols" in comp_meta["learned_c5"], comp_meta

        c7_hints = mgr.run_c7_rational_cofactor_helper(comp_pkt["proposer_output"]["proposals"][0])
        assert len(c7_hints) >= 1 and "linear_combination" in c7_hints[0], c7_hints

        # 7. Verify TCB remained 100% untouched throughout all RSI mutations!
        mgr.verify_tcb_integrity()

    print(
        "HARNESS2_RSI_MANAGER_SELF_TEST_PASSED:",
        json.dumps(
            {
                "tree_byte_usage": sizes,
                "learned_from_lean_repair": learned_items,
                "stage0_probe_compose": comp_meta,
                "surviving_composed_mechanisms": comp_pkt["compression_audit"]["surviving_unique_mechanisms"],
                "c7_synthesized_tactic_preview": c7_hints[0],
                "tcb_integrity": "VERIFIED_IMMUTABLE_SHA256",
            },
            indent=2,
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Harness2-Inspired RSI Manager & TCB Guard")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        _run_self_test()
