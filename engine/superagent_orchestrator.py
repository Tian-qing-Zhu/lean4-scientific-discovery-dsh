#!/usr/bin/env python3
"""End-to-End Superagent Orchestrator for Frontier-Grounded Lean 4 Scientific Discovery.

Connects three air-gapped stages with strict Draft 2020-12 JSON Schema validation,
cryptographic SHA-256 target locking, and O(1) downstream context windows:

  PHASE 0: AIR-GAPPED FRONTIER LITERATURE & COMPRESSION FIREWALL (Optional `--seed-paper` mode)
    1. SeedPaperAnchor LLM -> reads ONLY user's main papers, freezes `PhenomenonTargetCard`
       (0o444 + `target_sha256`), falsified baselines, geometry invariants, and two-ring
       search scope (`banned_domain_jargon_terms` barred from Ring 2).
    2. LiteratureTransfer Subagent -> executes restricted Ring 1 + de-jargoned Ring 2 queries
       in an isolated context; raw batch saved to `stage0_raw/` and NEVER sent downstream.
    3. `literature_boundary_firewall.compile_and_compress_literature_batch()` -> 0-token
       6-gate firewall compiling SymPy variable morphisms + 7D SI units, checking onset/curvature
       geometry, merging cross-disciplinary clones, stripping author/journal citations to
       `provenance_ledger.json`, and enforcing a hard <= 8,192-byte anonymized Stage 1 packet.

  PHASE 1: OUTER ABDUCTIVE TRIAGE SUPERAGENT LOOP (Max 2 Rounds, ~1k-3k tokens/round)
    1. Consumes Stage 0 `CompressedFrontierPacket` (0 proposer tokens in Round 1) or calls
       `SketchProposer` LLM directly when running without seed papers.
    2. `triage_gatekeeper.run_pre_critic_checks()` -> 0-token SymPy SI units, witness,
       role-safe state-variable elimination limits, and Mathlib module check.
    3. `SuperagentCritic` LLM -> double-blind evaluation bound to deterministic precheck.
    4. `triage_gatekeeper.run_decision_gate()` -> 0-token arbiter with Pareto tie-breaker
       and SHA-256 `lean4_handoff_contract`.

  PHASE 2: INNER STATEMENT-LOCKED LEAN 4 FORMALIZATION LOOP (Bounded `max_lean_attempts`)
    1. `lean4_proof_gatekeeper.initialize_locked_workspace()` -> freezes `LockedSpec.lean` (0o444).
    2. Prover Agent synthesizes `CandidateMechanism.lean` with O(1) repair directives.
    3. `lean4_proof_gatekeeper.audit_candidate_proof()` -> verifies SHA-256 chain-of-custody,
       comment/raw-string-aware static exploit scan, Lake `.olean` kernel typecheck, pure-math
       non-vacuity, and `#print axioms` postulate grounding.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
import tempfile
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Protocol, Tuple

import jsonschema

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import harness2_rsi_manager as h2
import lean4_proof_gatekeeper as pg
import lean4_spec_compiler as sc
import literature_boundary_firewall as lbf
import phenomenon_atlas_unifier as pau
import scientific_lean_harness as slh
import triage_gatekeeper as tg

DEFAULT_SPEC_MD = HERE / "lean4_triage_prompts_and_schemas.md"
DEFAULT_FRONTIER_MD = HERE / "frontier_literature_prompts_and_schemas.md"
DEFAULT_UNIFICATION_MD = HERE / "phenomenon_unification_prompts_and_schemas.md"


def load_prompts_and_schemas(
    spec_md_path: Path = DEFAULT_SPEC_MD,
) -> Tuple[Dict[str, str], Dict[str, Dict[str, Any]]]:
    """Extracts system prompts and Draft 2020-12 JSON Schemas from `lean4_triage_prompts_and_schemas.md`."""
    text = spec_md_path.read_text(encoding="utf-8")

    prompt_matches = re.findall(
        r"### System Prompt \(`([^`]+)`\)\s*```text\n(.*?)\n```",
        text,
        flags=re.DOTALL,
    )
    prompts = {name: body.strip() for name, body in prompt_matches}

    json_blocks = re.findall(r"```json\n(.*?)\n```", text, flags=re.DOTALL)
    schemas: Dict[str, Dict[str, Any]] = {}
    for raw in json_blocks:
        obj = json.loads(raw)
        jsonschema.Draft202012Validator.check_schema(obj)
        schemas[obj["title"]] = obj

    required_schemas = {
        "SketchProposerOutput",
        "PreCriticAuditReport",
        "SuperagentCriticOutput",
        "UserFeedback",
        "DecisionGateOutput",
    }
    missing = required_schemas - set(schemas.keys())
    if missing:
        raise RuntimeError(f"Specification file missing schemas: {sorted(missing)}")
    return prompts, schemas


class AgentBackend(Protocol):
    """Pluggable LLM backend interface supporting Stage 0 Frontier + Stage 1 Triage + Stage 2 Lean."""

    def generate_sketches(
        self,
        system_prompt: str,
        schema: Dict[str, Any],
        phenomenon_description: str,
        round_index: int,
        revision_directive: Optional[str],
    ) -> Tuple[Dict[str, Any], int]:
        ...

    def critique_sketches(
        self,
        system_prompt: str,
        schema: Dict[str, Any],
        phenomenon_description: str,
        proposer_output: Dict[str, Any],
        pre_critic_report: Dict[str, Any],
    ) -> Tuple[Dict[str, Any], int]:
        ...

    def synthesize_lean_candidate(
        self,
        locked_spec_lean: str,
        handoff_contract: Dict[str, Any],
        attempt_index: int,
        previous_candidate_lean: str,
        distilled_repair_directive: Optional[str],
    ) -> Tuple[str, int]:
        ...


class FrontierCapableBackend(AgentBackend, Protocol):
    """Extended protocol for backends providing air-gapped Stage 0 seed-paper & literature agents."""

    def extract_seed_target_card(
        self,
        system_prompt: str,
        schema: Dict[str, Any],
        seed_papers_payload: List[Dict[str, str]],
        research_focus: Optional[str],
    ) -> Tuple[Dict[str, Any], int]:
        ...

    def search_literature_rings(
        self,
        system_prompt: str,
        schema: Dict[str, Any],
        locked_target_card: Dict[str, Any],
        locked_target_sha256: str,
    ) -> Tuple[Dict[str, Any], int]:
        ...


class OpenAICompatibleStructuredBackend:
    """Zero-dependency stdlib HTTP backend for OpenAI / Gemini OpenAI-compatible Structured Outputs."""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        triage_model: str = "gpt-4.1",
        prover_model: str = "o4-mini",
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.triage_model = triage_model
        self.prover_model = prover_model

    def _chat_completion(
        self,
        model: str,
        system_prompt: str,
        user_content: str,
        json_schema: Optional[Dict[str, Any]] = None,
    ) -> Tuple[str, int]:
        payload: Dict[str, Any] = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
        }
        if json_schema is not None:
            clean_schema = {k: v for k, v in json_schema.items() if k != "$schema"}
            payload["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": clean_schema.get("title", "StructuredResponse"),
                    "strict": True,
                    "schema": clean_schema,
                },
            }
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
                "User-Agent": (
                    "Mozilla/5.0 (compatible; Google-Agent; "
                    "+https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
                ),
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=180) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        content = body["choices"][0]["message"]["content"]
        tokens = int(body.get("usage", {}).get("total_tokens", 0))
        return content, tokens

    def extract_atomic_phenomenon(
        self,
        system_prompt: str,
        schema: Dict[str, Any],
        state_space_registry: Dict[str, Any],
        paper_payload: Dict[str, str],
    ) -> Tuple[Dict[str, Any], int]:
        user_payload = json.dumps(
            {
                "state_space_registry": state_space_registry,
                "paper": paper_payload,
            },
            indent=2,
        )
        raw, tok = self._chat_completion(self.triage_model, system_prompt, user_payload, schema)
        return json.loads(raw), tok

    def propose_unified_formulations(
        self,
        system_prompt: str,
        schema: Dict[str, Any],
        state_space_registry: Dict[str, Any],
        sufficient_basis: Dict[str, Any],
    ) -> Tuple[Dict[str, Any], int]:
        # Receives ONLY the <= 6 KB SufficientPhenomenonBasis + canonical registry (O(1) tokens!)
        user_payload = json.dumps(
            {
                "state_space_registry": state_space_registry,
                "sufficient_phenomenon_basis": sufficient_basis,
            },
            indent=2,
        )
        raw, tok = self._chat_completion(self.triage_model, system_prompt, user_payload, schema)
        return json.loads(raw), tok

    def extract_seed_target_card(
        self,
        system_prompt: str,
        schema: Dict[str, Any],
        seed_papers_payload: List[Dict[str, str]],
        research_focus: Optional[str],
    ) -> Tuple[Dict[str, Any], int]:
        user_payload = json.dumps(
            {
                "research_focus": research_focus,
                "seed_papers": seed_papers_payload,
            },
            indent=2,
        )
        raw, tok = self._chat_completion(self.triage_model, system_prompt, user_payload, schema)
        return json.loads(raw), tok

    def search_literature_rings(
        self,
        system_prompt: str,
        schema: Dict[str, Any],
        locked_target_card: Dict[str, Any],
        locked_target_sha256: str,
    ) -> Tuple[Dict[str, Any], int]:
        # Isolated subagent context: receives ONLY the locked target card & restricted search plan
        user_payload = json.dumps(
            {
                "locked_target_sha256": locked_target_sha256,
                "locked_phenomenon_target_card": locked_target_card,
            },
            indent=2,
        )
        raw, tok = self._chat_completion(self.triage_model, system_prompt, user_payload, schema)
        return json.loads(raw), tok

    def generate_sketches(
        self,
        system_prompt: str,
        schema: Dict[str, Any],
        phenomenon_description: str,
        round_index: int,
        revision_directive: Optional[str],
    ) -> Tuple[Dict[str, Any], int]:
        user_payload = json.dumps(
            {
                "round_index": round_index,
                "phenomenon_description": phenomenon_description,
                "revision_directive": revision_directive,
            },
            indent=2,
        )
        raw, tok = self._chat_completion(self.triage_model, system_prompt, user_payload, schema)
        return json.loads(raw), tok

    def critique_sketches(
        self,
        system_prompt: str,
        schema: Dict[str, Any],
        phenomenon_description: str,
        proposer_output: Dict[str, Any],
        pre_critic_report: Dict[str, Any],
    ) -> Tuple[Dict[str, Any], int]:
        user_payload = json.dumps(
            {
                "phenomenon_description": phenomenon_description,
                "proposer_output": proposer_output,
                "pre_critic_report": pre_critic_report,
            },
            indent=2,
        )
        raw, tok = self._chat_completion(self.triage_model, system_prompt, user_payload, schema)
        return json.loads(raw), tok

    def synthesize_lean_candidate(
        self,
        locked_spec_lean: str,
        handoff_contract: Dict[str, Any],
        attempt_index: int,
        previous_candidate_lean: str,
        distilled_repair_directive: Optional[str],
    ) -> Tuple[str, int]:
        prover_sys = (
            "You are a Lean 4 scientific formalization prover. Output ONLY valid Lean 4 source "
            "for `CandidateMechanism.lean` importing `LockedSpec`. Never use `sorry`, `admit`, "
            "`axiom`, `constant`, `unsafe`, `native_decide`, `initialize`, `#eval`, or macros. "
            "Prove both `mechanism_nonvacuous` and `mechanism_explains_phenomenon`."
        )
        user_msg = (
            f"### LOCKED SPEC (READ-ONLY)\n```lean\n{locked_spec_lean}\n```\n\n"
            f"### HANDOFF CONTRACT\n```json\n{json.dumps(handoff_contract, indent=2)}\n```\n\n"
            f"### ATTEMPT {attempt_index} CURRENT CANDIDATE\n```lean\n{previous_candidate_lean}\n```\n"
        )
        if distilled_repair_directive:
            user_msg += f"\n### SUPERAGENT REPAIR DIRECTIVE\n{distilled_repair_directive}\n"
        raw, tok = self._chat_completion(self.prover_model, prover_sys, user_msg, None)
        fenced = re.search(r"```(?:lean4?|)\n(.*?)\n```", raw, flags=re.DOTALL)
        return (fenced.group(1) if fenced else raw).strip() + "\n", tok


UserDecisionCallback = Callable[
    [Dict[str, Any], str, List[Dict[str, Any]]],
    Dict[str, Any],
]


def interactive_cli_user_callback(
    user_decision_brief: Dict[str, Any],
    prompt_question: str,
    ranked_candidates: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Default terminal prompt presenting the Superagent's briefing card to the human researcher."""
    print("\n=== SUPERAGENT DECISION BRIEF ===")
    print("Headline :", user_decision_brief["headline_recommendation"])
    print("Trade-off:", user_decision_brief["tradeoff_note"])
    for item in user_decision_brief.get("surviving_shortlist", []):
        print(f"  * {item['proposal_id']}: {item['one_line_verdict']}")
    print("\nRanked Scores:", json.dumps(ranked_candidates, indent=2))
    print("\nQuestion:", prompt_question)

    sel = input("Select proposal_id (blank to accept top rubric choice): ").strip() or None
    allow_post = input("Allow audited postulate layer if needed? [y/N]: ").strip().lower() == "y"
    allow_high = input("Approve >100k Lean token budget if needed? [y/N]: ").strip().lower() == "y"
    return {
        "selected_proposal_id": sel,
        "vetoed_proposal_ids": [],
        "allow_postulate_layer": allow_post,
        "approve_high_token_budget": allow_high,
        "user_note": None,
    }


def enforce_precheck_on_critic_output(
    critic_output: Dict[str, Any], pre_critic_report: Dict[str, Any]
) -> Dict[str, Any]:
    """Defense-in-depth: clamps SuperagentCriticOutput if the LLM ignored a deterministic failure."""
    pre_by_id = {c["proposal_id"]: c for c in pre_critic_report["proposal_checks"]}
    for audit in critic_output["proposal_audits"]:
        pre = pre_by_id[audit["proposal_id"]]
        if not pre["dimensions_ok"] or pre["boundary_regimes_ok"] is False:
            audit["dimensional_and_regime_consistent"] = False
        if not pre["witness_ok"]:
            audit["non_circular_and_non_vacuous"] = False
        if audit["lean4_tractability_score"] > pre["import_tractability_cap"]:
            audit["lean4_tractability_score"] = pre["import_tractability_cap"]
    return critic_output


def superagent_distill_lean_failure(audit_report: Dict[str, Any], attempt: int, max_attempts: int) -> str:
    """Superagent 0-token failure distiller keeping Lean repair feedback compact (<450 chars)."""
    status = audit_report["status"]
    joined_err = " | ".join(audit_report.get("errors", []))[:300]

    if status == "LOCK_TAMPERED":
        return (
            "CRITICAL: LockedSpec.lean was modified and has been restored to read-only. "
            "Modify ONLY CandidateMechanism.lean without weakening LockedSpec."
        )
    if status == "STATIC_EXPLOIT_BLOCKED":
        return (
            f"Attempt {attempt}/{max_attempts} blocked by static scanner ({joined_err}). "
            "Remove all sorry, axiom, native_decide, initialize, #eval, or macro declarations."
        )
    if status in ("SORRY_OR_TRUST_COMPILER_DETECTED", "UNGROUNDED_AXIOM_BLOCKED"):
        return (
            f"Attempt {attempt}/{max_attempts} failed `#print axioms` grounding ({joined_err}). "
            "Discharge all proof obligations using ONLY Mathlib and explicitly authorized AuditedPostulates."
        )
    if status == "VACUITY_CHECK_FAILED":
        return (
            f"Attempt {attempt}/{max_attempts} failed non-vacuity audit ({joined_err}). "
            "Prove `mechanism_nonvacuous` constructively with concrete numbers using zero physical axioms."
        )
    return (
        f"Attempt {attempt}/{max_attempts} failed Lean 4 kernel typecheck: {joined_err}. "
        "Align `mechanism_explains_phenomenon` strictly with `LockedSpec.ExpectedExplanationType`."
    )


@dataclass
class LedgerEntry:
    phase: str
    step: str
    tokens_used: int
    summary: str


@dataclass
class DiscoveryRunResult:
    succeeded: bool
    final_status: str
    winning_proposal_id: Optional[str]
    handoff_contract: Optional[Dict[str, Any]]
    lean_verification_report: Optional[Dict[str, Any]]
    total_tokens_used: int
    frontier_tokens_used: int
    triage_tokens_used: int
    lean_tokens_used: int
    frontier_compression_audit: Optional[Dict[str, Any]] = None
    winning_provenance: Optional[Dict[str, Any]] = None
    ledger: List[LedgerEntry] = field(default_factory=list)


class SuperagentDiscoveryOrchestrator:
    """Coordinates Phase 0 Frontier Firewall, Phase 1 Triage Loop, and Phase 2 Lean 4 Loop."""

    def __init__(
        self,
        backend: AgentBackend,
        workspace_root: Path,
        spec_md_path: Path = DEFAULT_SPEC_MD,
        frontier_md_path: Path = DEFAULT_FRONTIER_MD,
        unification_md_path: Path = DEFAULT_UNIFICATION_MD,
        lean_project_root: Optional[Path] = None,
        user_callback: UserDecisionCallback = interactive_cli_user_callback,
        max_triage_rounds: int = 2,
        max_lean_attempts_per_candidate: int = 3,
        allow_runner_up_fallback: bool = True,
        max_frontier_payload_bytes: int = lbf.DEFAULT_MAX_PAYLOAD_BYTES,
        stage0_probes: int = 1,
        rsi_tree_dir: Path = h2.DEFAULT_RSI_TREE_DIR,
        lean_runner: Optional[Callable[[Path, Path, int], Tuple[int, str, str]]] = None,
    ) -> None:
        self.backend = backend
        self.workspace_root = workspace_root
        self.prompts, self.schemas = load_prompts_and_schemas(spec_md_path)
        self.frontier_prompts, self.frontier_schemas = lbf.load_frontier_prompts_and_schemas(frontier_md_path)
        self.unify_prompts, self.unify_schemas = pau.load_unification_prompts_and_schemas(unification_md_path)
        self.lean_project_root = lean_project_root
        self.user_callback = user_callback
        self.max_triage_rounds = min(max(1, max_triage_rounds), 2)
        self.max_lean_attempts = max(1, max_lean_attempts_per_candidate)
        self.allow_runner_up_fallback = allow_runner_up_fallback
        self.max_frontier_payload_bytes = max_frontier_payload_bytes
        self.stage0_probes = max(1, min(stage0_probes, 4))
        self.rsi = h2.Harness2RSIManager(tree_dir=rsi_tree_dir, project_root=HERE)
        self.lean_runner = lean_runner

    def ingest_paper_into_atlas(
        self,
        atlas_dir: Path,
        paper_payload: Dict[str, str],
    ) -> Tuple[Dict[str, Any], int]:
        """Incrementally extracts one paper into `LocalPhenomenonRecord` & appends to `phenomenon_atlas.jsonl`."""
        u_backend = self.backend  # type: ignore[assignment]
        if not hasattr(u_backend, "extract_atomic_phenomenon"):
            raise TypeError("Backend does not implement extract_atomic_phenomenon.")
        registry = pau.load_registry(atlas_dir)
        record, tok = u_backend.extract_atomic_phenomenon(
            system_prompt=self.unify_prompts["atomic_phenomenon_extractor_system.txt"],
            schema=self.unify_schemas["LocalPhenomenonRecord"],
            state_space_registry=registry,
            paper_payload=paper_payload,
        )
        append_status = pau.append_phenomenon_to_atlas(atlas_dir, record)
        return append_status, tok

    def unify_atlas_and_verify_lean(
        self,
        atlas_dir: Path,
    ) -> DiscoveryRunResult:
        """Compresses persistent Phenomenon Atlas (`<= 6 KB`), runs MDL unification, and verifies jointly in Lean 4."""
        u_backend = self.backend  # type: ignore[assignment]
        if not hasattr(u_backend, "propose_unified_formulations"):
            raise TypeError("Backend does not implement propose_unified_formulations.")

        ledger: List[LedgerEntry] = []
        triage_tokens = 0
        lean_tokens = 0

        # Step 1: 0-token Buckingham-Pi + Subsumption Lattice + <= 6 KB Basis Compilation
        registry = pau.load_registry(atlas_dir)
        basis = pau.compile_atlas_basis(atlas_dir)
        ledger.append(
            LedgerEntry(
                phase="atlas_unification",
                step="compile_sufficient_basis",
                tokens_used=0,
                summary=(
                    f"Compressed {basis['total_records_ingested']} records -> "
                    f"{len(basis['spanning_clusters'])} spanning clusters "
                    f"({basis['basis_utf8_bytes']}B <= {pau.MAX_BASIS_UTF8_BYTES}B, "
                    f"{len(basis['quarantined_anomalies'])} anomalies quarantined)"
                ),
            )
        )

        # Step 2: Single O(1)-context Master Unification Proposer call over <= 6 KB basis
        proposal_batch, tok_u = u_backend.propose_unified_formulations(
            system_prompt=self.unify_prompts["master_unification_proposer_system.txt"],
            schema=self.unify_schemas["MasterUnificationProposalBatch"],
            state_space_registry=registry,
            sufficient_basis=basis,
        )
        triage_tokens += tok_u
        ledger.append(
            LedgerEntry(
                phase="atlas_unification",
                step="propose_master_formulations",
                tokens_used=tok_u,
                summary=f"Proposed {[c['formulation_id'] for c in proposal_batch['candidates']]}",
            )
        )

        # Step 3: 0-token Specialization Closure + Minimum Description Length (MDL) Tournament
        decision = pau.evaluate_unified_formulations(atlas_dir, proposal_batch)
        win_id = decision["selected_formulation_id"]
        contract = decision["unified_lean4_handoff_contract"]
        ledger.append(
            LedgerEntry(
                phase="atlas_unification",
                step="mdl_specialization_tournament",
                tokens_used=0,
                summary=f"Action={decision['unification_action']}, Winner={win_id}",
            )
        )

        if decision["unification_action"] != "PROMOTE_UNIFIED_THEORY_TO_LEAN4" or contract is None or win_id is None:
            return DiscoveryRunResult(
                succeeded=False,
                final_status=decision["unification_action"],
                winning_proposal_id=None,
                handoff_contract=None,
                lean_verification_report=None,
                total_tokens_used=triage_tokens,
                frontier_tokens_used=0,
                triage_tokens_used=triage_tokens,
                lean_tokens_used=0,
                frontier_compression_audit=basis,
                winning_provenance=None,
                ledger=ledger,
            )

        # Step 4: Auto-compile Multi-Regime LockedSpec.lean via unified `hybrid_spec_enhancer` (`P0-03`)!
        import hybrid_spec_enhancer as hse

        win_cand_obj = next(c for c in proposal_batch["candidates"] if c["formulation_id"] == win_id)
        comp_uni = hse.compile_unified_atlas_hybrid(
            registry=registry,
            basis=basis,
            winning_candidate=win_cand_obj,
            unified_contract=contract,
            spec_mode="fast",
            curvature_lock="auto",
            couple_master_postulate=True,
        )
        auto_spec_lean, auto_cand_stub = comp_uni["locked_spec_lean"], comp_uni["candidate_stub_lean"]
        cand_ws = self.workspace_root / win_id
        lock_rec = pg.initialize_locked_unified_workspace(
            cand_ws,
            contract,
            expected_atlas_sha256=basis["atlas_snapshot_sha256"],
            locked_spec_content=auto_spec_lean,
            candidate_initial_content=auto_cand_stub,
        )
        locked_spec_path = cand_ws / pg.LOCKED_SPEC_FILENAME
        candidate_path = cand_ws / pg.CANDIDATE_FILENAME
        immutable_spec_snapshot = locked_spec_path.read_text(encoding="utf-8")
        ledger.append(
            LedgerEntry(
                phase="inner_lean4_unified",
                step=f"lock_unified_workspace_{win_id}",
                tokens_used=0,
                summary=(
                    f"Locked {len(contract['verified_regime_obligations'])} regimes "
                    f"[atlas_sha256:{lock_rec['observable_spec_sha256'][:12]}]"
                ),
            )
        )

        repair_directive: Optional[str] = None
        last_report: Optional[Dict[str, Any]] = None
        for attempt in range(1, self.max_lean_attempts + 1):
            prev_source = candidate_path.read_text(encoding="utf-8")
            new_lean_src, tok_l = self.backend.synthesize_lean_candidate(
                locked_spec_lean=immutable_spec_snapshot,
                handoff_contract=contract,
                attempt_index=attempt,
                previous_candidate_lean=prev_source,
                distilled_repair_directive=repair_directive,
            )
            lean_tokens += tok_l
            candidate_path.write_text(new_lean_src, encoding="utf-8")

            report = pg.audit_candidate_proof(
                cand_ws,
                expected_observable_sha256=contract["atlas_snapshot_sha256"],
                lean_runner=self.lean_runner,
                lean_project_root=self.lean_project_root,
            )
            last_report = report
            ledger.append(
                LedgerEntry(
                    phase="inner_lean4_unified",
                    step=f"{win_id}_attempt_{attempt}",
                    tokens_used=tok_l,
                    summary=f"Verdict={report['status']}",
                )
            )
            if report["passed"]:
                return DiscoveryRunResult(
                    succeeded=True,
                    final_status="PASSED_VERIFIED",
                    winning_proposal_id=win_id,
                    handoff_contract=contract,
                    lean_verification_report=report,
                    total_tokens_used=triage_tokens + lean_tokens,
                    frontier_tokens_used=0,
                    triage_tokens_used=triage_tokens,
                    lean_tokens_used=lean_tokens,
                    frontier_compression_audit=basis,
                    winning_provenance=None,
                    ledger=ledger,
                )
            if report["status"] == "LOCK_TAMPERED":
                os.chmod(locked_spec_path, stat.S_IRUSR | stat.S_IWUSR)
                locked_spec_path.write_text(immutable_spec_snapshot, encoding="utf-8")
                os.chmod(locked_spec_path, 0o444)
            repair_directive = superagent_distill_lean_failure(report, attempt, self.max_lean_attempts)

        return DiscoveryRunResult(
            succeeded=False,
            final_status=(last_report or {}).get("status", "LEAN_PROOF_EXHAUSTED"),
            winning_proposal_id=win_id,
            handoff_contract=contract,
            lean_verification_report=last_report,
            total_tokens_used=triage_tokens + lean_tokens,
            frontier_tokens_used=0,
            triage_tokens_used=triage_tokens,
            lean_tokens_used=lean_tokens,
            frontier_compression_audit=basis,
            winning_provenance=None,
            ledger=ledger,
        )

    def run_from_seed_papers(
        self,
        seed_papers_payload: List[Dict[str, str]],
        research_focus: Optional[str] = None,
    ) -> DiscoveryRunResult:
        """Executes Phase 0 (Seed Anchor -> Restricted Two-Ring Search -> 8 KB Firewall) -> Phase 1 -> Phase 2."""
        f_backend = self.backend  # type: ignore[assignment]
        if not hasattr(f_backend, "extract_seed_target_card") or not hasattr(f_backend, "search_literature_rings"):
            raise TypeError("Configured backend does not implement FrontierCapableBackend methods.")

        ledger: List[LedgerEntry] = []
        frontier_tokens = 0
        stage0_dir = self.workspace_root / "stage0_raw"
        stage0_dir.mkdir(parents=True, exist_ok=True)

        # Step 0.1: Read ONLY main/seed papers and freeze `PhenomenonTargetCard` BEFORE search!
        target_card, tok_anchor = f_backend.extract_seed_target_card(
            system_prompt=self.frontier_prompts["seed_paper_anchor_system.txt"],
            schema=self.frontier_schemas["PhenomenonTargetCard"],
            seed_papers_payload=seed_papers_payload,
            research_focus=research_focus,
        )
        frontier_tokens += tok_anchor
        lock_meta = lbf.initialize_locked_target_card(
            stage0_dir, target_card, self.frontier_schemas["PhenomenonTargetCard"]
        )
        locked_sha = lock_meta["observable_spec_sha256"]
        ledger.append(
            LedgerEntry(
                phase="stage0_frontier",
                step="seed_paper_anchor_lock",
                tokens_used=tok_anchor,
                summary=f"Locked target '{target_card['target_id']}' [sha256:{locked_sha[:12]}] before search",
            )
        )

        # Step 0.2: Air-gapped two-ring literature search with c5 learned morphism guidance & Probe-Compose
        self.rsi.verify_tcb_integrity()
        c5_guidance = self.rsi.get_c5_stage0_guidance()
        base_search_sys = self.frontier_prompts["literature_transfer_search_system.txt"]
        enriched_search_sys = f"{base_search_sys}\n\n{c5_guidance}".strip() if c5_guidance else base_search_sys

        probe_batches: List[Dict[str, Any]] = []
        for p_idx in range(1, self.stage0_probes + 1):
            raw_b, tok_search = f_backend.search_literature_rings(
                system_prompt=enriched_search_sys,
                schema=self.frontier_schemas["RawLiteratureSearchBatch"],
                locked_target_card=target_card,
                locked_target_sha256=locked_sha,
            )
            frontier_tokens += tok_search
            probe_batches.append(raw_b)
            (stage0_dir / f"raw_literature_search_probe_{p_idx}.json").write_text(
                json.dumps(raw_b, indent=2, sort_keys=True) + "\n", encoding="utf-8"
            )
            ledger.append(
                LedgerEntry(
                    phase="stage0_frontier",
                    step=f"air_gapped_two_ring_probe_{p_idx}",
                    tokens_used=tok_search,
                    summary=f"Probe {p_idx}/{self.stage0_probes} collected {len(raw_b['candidate_cards'])} raw cards",
                )
            )

        # Step 0.3: 0-token deterministic Gate 0-5 Probe-Compose & c5 failure-contrast learning
        packet, prov_ledger, compose_meta = self.rsi.compose_stage0_literature_probes(
            target_card=target_card,
            probe_batches=probe_batches,
            stage0_dir=stage0_dir,
            lean_project_root=self.lean_project_root,
        )
        comp_audit = packet["compression_audit"]
        ledger.append(
            LedgerEntry(
                phase="stage0_frontier",
                step="deterministic_probe_compose_firewall",
                tokens_used=0,
                summary=(
                    f"[{compose_meta['mode']}] Compressed {comp_audit['raw_cards_ingested']} cards -> "
                    f"{comp_audit['surviving_unique_mechanisms']} unique anonymized blueprints "
                    f"({comp_audit['merged_isomorphic_clones']} clones merged, "
                    f"{packet['proposer_payload_utf8_bytes']} bytes <= {packet['max_allowed_payload_bytes']}B cap)"
                ),
            )
        )

        if comp_audit["surviving_unique_mechanisms"] < 3:
            return DiscoveryRunResult(
                succeeded=False,
                final_status="STAGE0_INSUFFICIENT_SURVIVING_MECHANISMS",
                winning_proposal_id=None,
                handoff_contract=None,
                lean_verification_report=None,
                total_tokens_used=frontier_tokens,
                frontier_tokens_used=frontier_tokens,
                triage_tokens_used=0,
                lean_tokens_used=0,
                frontier_compression_audit=comp_audit,
                winning_provenance=None,
                ledger=ledger,
            )

        phenom_summary = (
            f"{target_card['frozen_phenomenon_target']['observable_signature']} | "
            f"Invariants: {'; '.join(target_card['frozen_phenomenon_target']['macroscopic_invariants'])}"
        )
        return self._execute_triage_and_lean(
            phenomenon_description=phenom_summary,
            precompiled_round1_proposer=packet["proposer_output"],
            locked_target_sha256=locked_sha,
            provenance_ledger=prov_ledger,
            frontier_compression_audit=comp_audit,
            frontier_tokens=frontier_tokens,
            initial_ledger=ledger,
        )

    def run(self, phenomenon_description: str) -> DiscoveryRunResult:
        """Direct mode (without seed papers): runs Phase 1 Outer Triage + Phase 2 Lean 4 Loop."""
        return self._execute_triage_and_lean(
            phenomenon_description=phenomenon_description,
            precompiled_round1_proposer=None,
            locked_target_sha256=None,
            provenance_ledger=None,
            frontier_compression_audit=None,
            frontier_tokens=0,
            initial_ledger=[],
        )

    def _execute_triage_and_lean(
        self,
        phenomenon_description: str,
        precompiled_round1_proposer: Optional[Dict[str, Any]],
        locked_target_sha256: Optional[str],
        provenance_ledger: Optional[Dict[str, Any]],
        frontier_compression_audit: Optional[Dict[str, Any]],
        frontier_tokens: int,
        initial_ledger: List[LedgerEntry],
    ) -> DiscoveryRunResult:
        ledger = list(initial_ledger)
        triage_tokens = 0
        lean_tokens = 0

        revision_directive: Optional[str] = None
        final_proposer: Optional[Dict[str, Any]] = None
        final_precheck: Optional[Dict[str, Any]] = None
        final_critic: Optional[Dict[str, Any]] = None
        final_decision: Optional[Dict[str, Any]] = None
        last_user_feedback: Optional[Dict[str, Any]] = None

        # =====================================================================
        # PHASE 1: OUTER TRIAGE SUPERAGENT LOOP (O(1) Context, Max 2 Rounds)
        # =====================================================================
        for round_idx in range(1, self.max_triage_rounds + 1):
            if round_idx == 1 and precompiled_round1_proposer is not None:
                proposer_out = precompiled_round1_proposer
                tok_p = 0
                step_label = "round_1_frontier_handoff"
            else:
                proposer_out, tok_p = self.backend.generate_sketches(
                    system_prompt=self.prompts["sketch_proposer_system.txt"],
                    schema=self.schemas["SketchProposerOutput"],
                    phenomenon_description=phenomenon_description,
                    round_index=round_idx,
                    revision_directive=revision_directive,
                )
                # Enforce one-way target diode across Round 2 revisions when Stage 0 locked O!
                if locked_target_sha256 is not None and precompiled_round1_proposer is not None:
                    proposer_out["frozen_phenomenon_target"] = precompiled_round1_proposer[
                        "frozen_phenomenon_target"
                    ]
                step_label = f"round_{round_idx}_sketch_proposer"

            triage_tokens += tok_p
            jsonschema.validate(proposer_out, self.schemas["SketchProposerOutput"])
            ledger.append(
                LedgerEntry(
                    phase="outer_triage",
                    step=step_label,
                    tokens_used=tok_p,
                    summary=f"Active blueprints: {[p['proposal_id'] for p in proposer_out['proposals']]}",
                )
            )

            # 0-token deterministic SymPy + role-safe limit + Mathlib pre-critic audit
            precheck = tg.run_pre_critic_checks(proposer_out, lean_project_root=self.lean_project_root)
            jsonschema.validate(precheck, self.schemas["PreCriticAuditReport"])
            passed_ids = [c["proposal_id"] for c in precheck["proposal_checks"] if c["hard_precheck_passed"]]
            ledger.append(
                LedgerEntry(
                    phase="outer_triage",
                    step=f"round_{round_idx}_sympy_precheck",
                    tokens_used=0,
                    summary=f"0-token SymPy/Mathlib check passed: {passed_ids}",
                )
            )

            # Double-blind Superagent Critic evaluation (bound to deterministic precheck)
            critic_out, tok_c = self.backend.critique_sketches(
                system_prompt=self.prompts["superagent_critic_system.txt"],
                schema=self.schemas["SuperagentCriticOutput"],
                phenomenon_description=phenomenon_description,
                proposer_output=proposer_out,
                pre_critic_report=precheck,
            )
            triage_tokens += tok_c
            critic_out = enforce_precheck_on_critic_output(critic_out, precheck)
            jsonschema.validate(critic_out, self.schemas["SuperagentCriticOutput"])
            ledger.append(
                LedgerEntry(
                    phase="outer_triage",
                    step=f"round_{round_idx}_superagent_critic",
                    tokens_used=tok_c,
                    summary=critic_out["user_decision_brief"]["headline_recommendation"],
                )
            )

            # 0-token deterministic Decision Gate
            decision = tg.run_decision_gate(proposer_out, precheck, critic_out, user_feedback=None)
            jsonschema.validate(decision, self.schemas["DecisionGateOutput"])
            ledger.append(
                LedgerEntry(
                    phase="outer_triage",
                    step=f"round_{round_idx}_decision_gate",
                    tokens_used=0,
                    summary=f"Action={decision['gate_action']}",
                )
            )

            if decision["gate_action"] == "AWAIT_USER_DECISION":
                user_fb = self.user_callback(
                    critic_out["user_decision_brief"],
                    decision["user_prompt_question"] or "Select a proposal to formalize in Lean 4.",
                    decision["ranked_candidates"],
                )
                jsonschema.validate(user_fb, self.schemas["UserFeedback"])
                last_user_feedback = user_fb
                decision = tg.run_decision_gate(proposer_out, precheck, critic_out, user_feedback=user_fb)
                jsonschema.validate(decision, self.schemas["DecisionGateOutput"])
                ledger.append(
                    LedgerEntry(
                        phase="outer_triage",
                        step=f"round_{round_idx}_user_feedback_applied",
                        tokens_used=0,
                        summary=f"User selected={user_fb['selected_proposal_id']} -> Action={decision['gate_action']}",
                    )
                )

            final_proposer, final_precheck, final_critic, final_decision = (
                proposer_out,
                precheck,
                critic_out,
                decision,
            )

            if decision["gate_action"] == "PROMOTE_TO_LEAN4":
                break
            if decision["gate_action"] == "REVISE_SKETCHES" and round_idx < self.max_triage_rounds:
                revision_directive = decision["revision_directive"]
                continue
            return DiscoveryRunResult(
                succeeded=False,
                final_status=decision["gate_action"],
                winning_proposal_id=None,
                handoff_contract=None,
                lean_verification_report=None,
                total_tokens_used=frontier_tokens + triage_tokens,
                frontier_tokens_used=frontier_tokens,
                triage_tokens_used=triage_tokens,
                lean_tokens_used=0,
                frontier_compression_audit=frontier_compression_audit,
                winning_provenance=None,
                ledger=ledger,
            )

        assert final_proposer and final_precheck and final_critic and final_decision
        if final_decision["gate_action"] != "PROMOTE_TO_LEAN4" or not final_decision["lean4_handoff_contract"]:
            return DiscoveryRunResult(
                succeeded=False,
                final_status=final_decision["gate_action"],
                winning_proposal_id=None,
                handoff_contract=None,
                lean_verification_report=None,
                total_tokens_used=frontier_tokens + triage_tokens,
                frontier_tokens_used=frontier_tokens,
                triage_tokens_used=triage_tokens,
                lean_tokens_used=0,
                frontier_compression_audit=frontier_compression_audit,
                winning_provenance=None,
                ledger=ledger,
            )

        primary_contract = final_decision["lean4_handoff_contract"]
        if locked_target_sha256 is not None and primary_contract["observable_spec_sha256"] != locked_target_sha256:
            raise lbf.SearchBoundaryViolationError(
                "Handoff observable_spec_sha256 diverged from Stage 0 locked target!"
            )

        contracts_to_try: List[Dict[str, Any]] = [primary_contract]

        # Respect user's explicit postulate/budget governance during runner-up fallback!
        if self.allow_runner_up_fallback:
            approved_postulate = bool((last_user_feedback or {}).get("allow_postulate_layer", False))
            approved_high_budget = bool((last_user_feedback or {}).get("approve_high_token_budget", False))
            vetoed_ids = set((last_user_feedback or {}).get("vetoed_proposal_ids", []))

            for cand in final_decision["ranked_candidates"]:
                cid = cand["proposal_id"]
                if not cand["disqualified"] and cid != primary_contract["winning_proposal_id"] and cid not in vetoed_ids:
                    fb_uf = {
                        "selected_proposal_id": cid,
                        "vetoed_proposal_ids": list(vetoed_ids),
                        "allow_postulate_layer": approved_postulate,
                        "approve_high_token_budget": approved_high_budget,
                        "user_note": "Automated runner-up fallback preserving prior user budget/postulate consent.",
                    }
                    fb_dec = tg.run_decision_gate(final_proposer, final_precheck, final_critic, user_feedback=fb_uf)
                    if fb_dec["gate_action"] == "PROMOTE_TO_LEAN4" and fb_dec["lean4_handoff_contract"]:
                        contracts_to_try.append(fb_dec["lean4_handoff_contract"])
                        break

        prov_by_id: Dict[str, Dict[str, Any]] = {}
        if provenance_ledger is not None:
            prov_by_id = {e["anonymized_proposal_id"]: e for e in provenance_ledger.get("entries", [])}

        # =====================================================================
        # PHASE 2: INNER SUPERAGENT-SUPERVISED LEAN 4 FORMALIZATION LOOP
        # =====================================================================
        frozen_target = final_proposer["frozen_phenomenon_target"]
        prop_by_id = {p["proposal_id"]: p for p in final_proposer["proposals"]}
        last_report: Optional[Dict[str, Any]] = None
        last_contract: Dict[str, Any] = primary_contract

        import hybrid_spec_enhancer as hse

        for idx_c, contract in enumerate(contracts_to_try):
            last_contract = contract
            win_id = contract["winning_proposal_id"]
            cand_ws = self.workspace_root / win_id
            comp_single = hse.compile_single_phenomenon_hybrid(
                proposal=prop_by_id[win_id],
                frozen_target=frozen_target,
                handoff_contract=contract,
                spec_mode="fast",
                curvature_lock="auto",
                equilibrium_mode="auto",
            )
            auto_spec_lean, auto_cand_stub = comp_single["locked_spec_lean"], comp_single["candidate_stub_lean"]
            lock_rec = pg.initialize_locked_workspace(
                cand_ws,
                contract,
                frozen_phenomenon_target=frozen_target,
                locked_spec_content=auto_spec_lean,
                candidate_initial_content=auto_cand_stub,
            )
            locked_spec_path = cand_ws / pg.LOCKED_SPEC_FILENAME
            candidate_path = cand_ws / pg.CANDIDATE_FILENAME
            immutable_spec_snapshot = locked_spec_path.read_text(encoding="utf-8")

            ledger.append(
                LedgerEntry(
                    phase="inner_lean4",
                    step=f"lock_workspace_{win_id}",
                    tokens_used=0,
                    summary=f"Locked {win_id} [sha256:{lock_rec['observable_spec_sha256'][:12]}]",
                )
            )

            repair_directive: Optional[str] = None
            for attempt in range(1, self.max_lean_attempts + 1):
                prev_source = candidate_path.read_text(encoding="utf-8")
                new_lean_src, tok_l = self.backend.synthesize_lean_candidate(
                    locked_spec_lean=immutable_spec_snapshot,
                    handoff_contract=contract,
                    attempt_index=attempt,
                    previous_candidate_lean=prev_source,
                    distilled_repair_directive=repair_directive,
                )
                lean_tokens += tok_l
                candidate_path.write_text(new_lean_src, encoding="utf-8")

                report = pg.audit_candidate_proof(
                    cand_ws,
                    expected_observable_sha256=contract["observable_spec_sha256"],
                    lean_runner=self.lean_runner,
                    lean_project_root=self.lean_project_root,
                )
                last_report = report
                ledger.append(
                    LedgerEntry(
                        phase="inner_lean4",
                        step=f"{win_id}_attempt_{attempt}",
                        tokens_used=tok_l,
                        summary=f"Verdict={report['status']}",
                    )
                )

                if report["passed"]:
                    return DiscoveryRunResult(
                        succeeded=True,
                        final_status="PASSED_VERIFIED",
                        winning_proposal_id=win_id,
                        handoff_contract=contract,
                        lean_verification_report=report,
                        total_tokens_used=frontier_tokens + triage_tokens + lean_tokens,
                        frontier_tokens_used=frontier_tokens,
                        triage_tokens_used=triage_tokens,
                        lean_tokens_used=lean_tokens,
                        frontier_compression_audit=frontier_compression_audit,
                        winning_provenance=prov_by_id.get(win_id),
                        ledger=ledger,
                    )

                if report["status"] == "LOCK_TAMPERED":
                    os.chmod(locked_spec_path, stat.S_IRUSR | stat.S_IWUSR)
                    locked_spec_path.write_text(immutable_spec_snapshot, encoding="utf-8")
                    os.chmod(locked_spec_path, 0o444)

                repair_directive = superagent_distill_lean_failure(report, attempt, self.max_lean_attempts)

            if idx_c + 1 < len(contracts_to_try):
                ledger.append(
                    LedgerEntry(
                        phase="inner_lean4",
                        step=f"superagent_escalate_fallback_from_{win_id}",
                        tokens_used=0,
                        summary=f"Exhausted {self.max_lean_attempts} attempts on {win_id}; pivoting to consented runner-up.",
                    )
                )

        win_final = last_contract["winning_proposal_id"]
        return DiscoveryRunResult(
            succeeded=False,
            final_status=(last_report or {}).get("status", "LEAN_PROOF_EXHAUSTED"),
            winning_proposal_id=win_final,
            handoff_contract=last_contract,
            lean_verification_report=last_report,
            total_tokens_used=frontier_tokens + triage_tokens + lean_tokens,
            frontier_tokens_used=frontier_tokens,
            triage_tokens_used=triage_tokens,
            lean_tokens_used=lean_tokens,
            frontier_compression_audit=frontier_compression_audit,
            winning_provenance=prov_by_id.get(win_final),
            ledger=ledger,
        )


# =============================================================================
# SELF-TEST: Full Stage 0 Frontier Firewall -> Stage 1 Triage -> Stage 2 Lean 4
# =============================================================================
def _run_end_to_end_self_test() -> None:
    """Verifies full 3-stage pipeline: Seed Anchor -> 9-Paper Firewall -> Blind Triage -> Lean 4."""

    class SimulatedFrontierAndProverBackend:
        def __init__(self) -> None:
            self.critic_received_payloads: List[str] = []

        def extract_seed_target_card(
            self,
            system_prompt: str,
            schema: Dict[str, Any],
            seed_papers_payload: List[Dict[str, str]],
            research_focus: Optional[str],
        ) -> Tuple[Dict[str, Any], int]:
            return lbf.build_sample_seed_target_card(), 1400

        def search_literature_rings(
            self,
            system_prompt: str,
            schema: Dict[str, Any],
            locked_target_card: Dict[str, Any],
            locked_target_sha256: str,
        ) -> Tuple[Dict[str, Any], int]:
            return lbf.build_sample_raw_literature_batch(locked_target_sha256), 3800

        def generate_sketches(
            self,
            system_prompt: str,
            schema: Dict[str, Any],
            phenomenon_description: str,
            round_index: int,
            revision_directive: Optional[str],
        ) -> Tuple[Dict[str, Any], int]:
            raise AssertionError("Stage 0 CompressedFrontierPacket should supply Round 1 at 0 proposer tokens!")

        def critique_sketches(
            self,
            system_prompt: str,
            schema: Dict[str, Any],
            phenomenon_description: str,
            proposer_output: Dict[str, Any],
            pre_critic_report: Dict[str, Any],
        ) -> Tuple[Dict[str, Any], int]:
            serialized = json.dumps(proposer_output)
            self.critic_received_payloads.append(serialized)
            # Confirm double-blind firewall: zero author surnames or DOIs reached Critic!
            for leak in ("Erlang", "Menten", "Langmuir", "Torquato", "Onsager", "10.1002", "arXiv"):
                assert leak not in serialized, f"Double-blind violation: '{leak}' reached SuperagentCritic!"

            ids = [p["proposal_id"] for p in proposer_output["proposals"]]
            assert len(ids) == 3, f"Expected 3 deduplicated equivalence classes, got {ids}"

            # Produce a Pareto conflict between ids[0] (pure Mathlib two-state balance, sci=8, lean=10)
            # and ids[2] (bimodal disorder-broadened superposition, sci=10, lean=6)
            return {
                "phenomenon_target_audit": {"is_target_faithful": True, "target_defect_note": None},
                "proposal_audits": [
                    {
                        "proposal_id": ids[0],
                        "dimensional_and_regime_consistent": True,
                        "non_circular_and_non_vacuous": True,
                        "scientific_validity_score": 8,
                        "deductive_soundness_score": 9,
                        "lean4_tractability_score": 10,
                        "mathlib_gap_tier": "ready_in_mathlib",
                        "estimated_lean_token_band": "low_under_100k",
                        "primary_failure_or_risk": "Standard positivity denominators.",
                        "critic_recommendation": "PROMOTE_CANDIDATE",
                    },
                    {
                        "proposal_id": ids[1],
                        "dimensional_and_regime_consistent": True,
                        "non_circular_and_non_vacuous": True,
                        "scientific_validity_score": 7,
                        "deductive_soundness_score": 8,
                        "lean4_tractability_score": 9,
                        "mathlib_gap_tier": "ready_in_mathlib",
                        "estimated_lean_token_band": "low_under_100k",
                        "primary_failure_or_risk": "Continuum overlap neglects discrete site exclusion.",
                        "critic_recommendation": "PROMOTE_CANDIDATE",
                    },
                    {
                        "proposal_id": ids[2],
                        "dimensional_and_regime_consistent": True,
                        "non_circular_and_non_vacuous": True,
                        "scientific_validity_score": 10,
                        "deductive_soundness_score": 8,
                        "lean4_tractability_score": 6,
                        "mathlib_gap_tier": "requires_axiom_postulate_layer",
                        "estimated_lean_token_band": "medium_100k_to_500k",
                        "primary_failure_or_risk": "Needs disorder-ensemble postulate layer.",
                        "critic_recommendation": "PROMOTE_WITH_POSTULATE_LAYER",
                    },
                ],
                "user_decision_brief": {
                    "headline_recommendation": f"{ids[0]} gives a <100k-token pure Mathlib proof backed by 3 convergent disciplines; {ids[2]} models bimodal disorder.",
                    "tradeoff_note": f"{ids[2]} scores +2 on physical generality, while {ids[0]} scores +4 on Mathlib tractability.",
                    "surviving_shortlist": [
                        {"proposal_id": ids[0], "one_line_verdict": "Pure Mathlib rational saturation (<100k tokens)."},
                        {"proposal_id": ids[2], "one_line_verdict": "Bimodal disorder channels (needs postulate layer)."},
                    ],
                },
            }, 980

        def synthesize_lean_candidate(
            self,
            locked_spec_lean: str,
            handoff_contract: Dict[str, Any],
            attempt_index: int,
            previous_candidate_lean: str,
            distilled_repair_directive: Optional[str],
        ) -> Tuple[str, int]:
            # Verify the locked spec uses the repaired non-tautological `∃!` obligation
            assert "(∃! y, SteadyState m x y) ∧ SteadyState m x (q x)" in locked_spec_lean
            if attempt_index == 1:
                return previous_candidate_lean, 3900
            if attempt_index == 2:
                assert distilled_repair_directive and "sorry_token" in distilled_repair_directive
                return re.sub(
                    r"\bsorry\b[^\n]*",
                    "exact ungrounded_external_lemma",
                    previous_candidate_lean,
                ), 4600
            assert distilled_repair_directive and "grounding" in distilled_repair_directive
            return previous_candidate_lean.replace(
                "exact ungrounded_external_lemma",
                "exact verified_mathlib_proof",
            ), 5400

    user_prompts_seen = 0

    def simulated_user_callback(
        brief: Dict[str, Any], question: str, ranked: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        nonlocal user_prompts_seen
        user_prompts_seen += 1
        assert "Pareto trade-off" in question
        top_tractable_id = brief["surviving_shortlist"][0]["proposal_id"]
        return {
            "selected_proposal_id": top_tractable_id,
            "vetoed_proposal_ids": [],
            "allow_postulate_layer": False,
            "approve_high_token_budget": False,
            "user_note": "Select pure-Mathlib mechanism with convergent cross-disciplinary support.",
        }

    def simulated_lean_kernel(_ws: Path, audit_path: Path, _timeout: int) -> Tuple[int, str, str]:
        cand_src = (_ws / pg.CANDIDATE_FILENAME).read_text(encoding="utf-8")
        audit_src = audit_path.read_text(encoding="utf-8")
        defs = re.findall(r"^def\s+(_gatekeeper_[a-z_]+_[0-9a-f]+)\b", audit_src, flags=re.MULTILINE)
        nv_name, thm_name = defs[0], defs[1]
        if "ungrounded_external_lemma" in cand_src:
            return (
                0,
                f"'{nv_name}' does not depend on any axioms\n"
                f"'{thm_name}' depends on axioms: [propext, ExternalCheat.ungrounded_shortcut]\n",
                "",
            )
        return (
            0,
            f"'{nv_name}' does not depend on any axioms\n"
            f"'{thm_name}' depends on axioms: [propext, Classical.choice, Quot.sound]\n",
            "",
        )

    sim_backend = SimulatedFrontierAndProverBackend()
    with tempfile.TemporaryDirectory(prefix="superagent_frontier_e2e_") as tmp_dir:
        orch = SuperagentDiscoveryOrchestrator(
            backend=sim_backend,
            workspace_root=Path(tmp_dir),
            user_callback=simulated_user_callback,
            max_triage_rounds=2,
            max_lean_attempts_per_candidate=3,
            lean_runner=simulated_lean_kernel,
        )
        res = orch.run_from_seed_papers(
            seed_papers_payload=[
                {
                    "paper_id": "arXiv:2401.00001",
                    "content": "Isothermal uptake on Pt(111) grows linearly with P at low P, remains strictly concave, and saturates at high P. Linear Henry and quadratic virial models fail.",
                }
            ],
            research_focus="Identify cross-disciplinary saturating flux mechanisms compatible with Mathlib formalization.",
        )

    assert res.succeeded is True, res
    assert res.final_status == "PASSED_VERIFIED"
    assert user_prompts_seen == 1
    assert res.frontier_tokens_used == (1400 + 3800)
    # Triage tokens in Round 1 needed ONLY the Critic call (980 tokens) because Stage 0 compiled Round 1!
    assert res.triage_tokens_used == 980, res.triage_tokens_used
    assert res.lean_tokens_used == (3900 + 4600 + 5400)
    assert res.winning_provenance is not None
    assert len(res.winning_provenance["convergent_provenances"]) == 2

    # -------------------------------------------------------------------------
    # PART 2 SELF-TEST: Incremental 13-Paper Phenomenon Atlas -> MDL Unifier -> Joint Lean 4
    # -------------------------------------------------------------------------
    class SimulatedAtlasUnificationBackend:
        def propose_unified_formulations(
            self,
            system_prompt: str,
            schema: Dict[str, Any],
            state_space_registry: Dict[str, Any],
            sufficient_basis: Dict[str, Any],
        ) -> Tuple[Dict[str, Any], int]:
            assert sufficient_basis["basis_utf8_bytes"] <= pau.MAX_BASIS_UTF8_BYTES
            cid_by_title = {
                c["medoid_regime_title"]: c["cluster_id"] for c in sufficient_basis["spanning_clusters"]
            }
            c_iso = cid_by_title["Isothermal Monolayer Saturating Uptake"]
            c_henry = cid_by_title["Ultra-Low-Pressure Linear Henry Onset"]
            c_therm = cid_by_title["Exothermic Cooling Uptake Enhancement q(P, T_inv)"]
            c_dyn = cid_by_title["Dissipative First-Order Coverage Relaxation dq/dt(q)"]
            pos = {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}
            return {
                "atlas_snapshot_sha256": sufficient_basis["atlas_snapshot_sha256"],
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
                            {"cluster_id": c_dyn, "regime_condition_note": "Full transient rate law", "asymptotic_regime": "full_domain", "substitutions": [], "regime_witness": []},
                            {"cluster_id": c_iso, "regime_condition_note": "Isothermal steady state dq_dt=0", "asymptotic_regime": "full_domain", "substitutions": [{"target_symbol": "dq_dt", "assigned_sympy_expr": "0"}], "regime_witness": []},
                            {"cluster_id": c_henry, "regime_condition_note": "Low-P steady state onset", "asymptotic_regime": "onset_zero_plus", "substitutions": [{"target_symbol": "dq_dt", "assigned_sympy_expr": "0"}], "regime_witness": []},
                            {"cluster_id": c_therm, "regime_condition_note": "Cooling steady state", "asymptotic_regime": "full_domain", "substitutions": [{"target_symbol": "dq_dt", "assigned_sympy_expr": "0"}], "regime_witness": []},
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
                            {"cluster_id": c_henry, "regime_condition_note": "Low P", "asymptotic_regime": "onset_zero_plus", "substitutions": [], "regime_witness": []},
                        ],
                        "distinguishing_new_prediction": "Unbounded.",
                        "expected_lean_imports": ["Mathlib.Data.Real.Basic"],
                    },
                ],
            }, 1350

        def generate_sketches(self, *args: Any, **kwargs: Any) -> Tuple[Dict[str, Any], int]:
            raise NotImplementedError

        def critique_sketches(self, *args: Any, **kwargs: Any) -> Tuple[Dict[str, Any], int]:
            raise NotImplementedError

        def synthesize_lean_candidate(
            self,
            locked_spec_lean: str,
            handoff_contract: Dict[str, Any],
            attempt_index: int,
            previous_candidate_lean: str,
            distilled_repair_directive: Optional[str],
        ) -> Tuple[str, int]:
            assert "ExpectedUnifiedExplanationType" in locked_spec_lean
            assert "Function.Surjective paramProj" in locked_spec_lean
            return re.sub(
                r"\bsorry\b[^\n]*",
                "exact verified_four_regime_master_proof",
                previous_candidate_lean,
            ), 5200

    def simulated_unified_lean_kernel(_ws: Path, audit_path: Path, _timeout: int) -> Tuple[int, str, str]:
        audit_src = audit_path.read_text(encoding="utf-8")
        defs = re.findall(r"^def\s+(_gatekeeper_[a-z0-9_]+_[0-9a-f]+)\b", audit_src, flags=re.MULTILINE)
        assert len(defs) == 6, f"Expected 1 carrier + 4 regime + 1 main theorem = 6 defs, got {defs}"
        lines = [
            (
                f"'{d}' depends on axioms: [propext, Classical.choice, Quot.sound]"
                if d.startswith("_gatekeeper_main_theorem_")
                else f"'{d}' does not depend on any axioms"
            )
            for d in defs
        ]
        return 0, "\n".join(lines) + "\n", ""

    with tempfile.TemporaryDirectory(prefix="superagent_atlas_unify_") as tmp_u:
        atlas_dir = Path(tmp_u) / "persistent_atlas"
        pau.init_atlas(atlas_dir, pau.build_sample_shared_registry())
        for rec in pau.build_sample_incremental_phenomena_stream():
            pau.append_phenomenon_to_atlas(atlas_dir, rec)

        uni_orch = SuperagentDiscoveryOrchestrator(
            backend=SimulatedAtlasUnificationBackend(),
            workspace_root=Path(tmp_u) / "lean_runs",
            lean_runner=simulated_unified_lean_kernel,
        )
        uni_res = uni_orch.unify_atlas_and_verify_lean(atlas_dir)

    assert uni_res.succeeded is True, uni_res
    assert uni_res.winning_proposal_id == "U1_kinetic_arrhenius_flow"
    assert uni_res.triage_tokens_used == 1350
    assert uni_res.lean_tokens_used == 5200

    print(
        "SUPERAGENT_FRONTIER_E2E_SELF_TEST_PASSED:",
        json.dumps(
            {
                "final_status": res.final_status,
                "winning_proposal_id": res.winning_proposal_id,
                "frontier_tokens_used": res.frontier_tokens_used,
                "triage_tokens_used": res.triage_tokens_used,
                "lean_tokens_used": res.lean_tokens_used,
                "total_tokens_used": res.total_tokens_used,
                "frontier_compression_audit": res.frontier_compression_audit,
                "winning_provenance": res.winning_provenance,
                "ledger": [vars(e) for e in res.ledger],
            },
            indent=2,
        ),
    )


def _load_seed_papers_from_paths(paths: List[Path]) -> List[Dict[str, str]]:
    payload: List[Dict[str, str]] = []
    for p in paths:
        payload.append(
            {
                "paper_id": p.name,
                "content": p.read_text(encoding="utf-8", errors="replace"),
            }
        )
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="End-to-End Frontier + Atlas Unifier + Triage + Lean 4 Orchestrator")
    parser.add_argument("--self-test", action="store_true", help="Run full Stage 0 Frontier + Incremental Atlas Unification simulations")
    parser.add_argument("--atlas-dir", type=Path, default=None, help="Persistent Incremental Phenomenon Atlas directory")
    parser.add_argument("--init-atlas-registry", type=Path, default=None, help="Initialize --atlas-dir with a StateSpaceRegistry JSON file")
    parser.add_argument("--ingest-atlas-paper", type=Path, action="append", default=None, help="Incrementally extract & append paper file(s) into --atlas-dir")
    parser.add_argument("--unify-atlas", action="store_true", help="Compile <= 6 KB basis from --atlas-dir, run MDL unification, and verify jointly in Lean 4")
    parser.add_argument("--seed-paper", type=Path, action="append", default=None, help="Seed paper text/markdown/LaTeX file(s) for Stage 0 Frontier mode")
    parser.add_argument("--research-focus", type=str, default=None, help="Optional research question guiding Stage 0 extraction")
    parser.add_argument("--phenomenon", type=str, default=None, help="Direct phenomenon string (skips Stage 0 if --seed-paper omitted)")
    parser.add_argument("--workspace", type=Path, default=Path("./lean_discovery_runs"))
    default_lake = slh.DEFAULT_LEAN_WORKSPACE if slh.DEFAULT_LEAN_WORKSPACE.exists() else None
    parser.add_argument("--lean-project-root", type=Path, default=default_lake)
    parser.add_argument("--stage0-probes", type=int, default=1, help="Number of Stage 0 search probes for deterministic Gate-scored Probe-Compose (1-4)")
    parser.add_argument("--max-frontier-bytes", type=int, default=lbf.DEFAULT_MAX_PAYLOAD_BYTES)
    parser.add_argument("--base-url", type=str, default=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    parser.add_argument("--triage-model", type=str, default="gpt-4.1")
    parser.add_argument("--prover-model", type=str, default="o4-mini")
    args = parser.parse_args()

    if args.self_test:
        _run_end_to_end_self_test()
        return

    if args.init_atlas_registry:
        if not args.atlas_dir:
            print("Error: --init-atlas-registry requires --atlas-dir.", file=sys.stderr)
            sys.exit(1)
        reg = json.loads(args.init_atlas_registry.read_text(encoding="utf-8"))
        reg_path = pau.init_atlas(args.atlas_dir, reg)
        print(json.dumps({"initialized_atlas_registry": str(reg_path)}, indent=2))
        if not (args.ingest_atlas_paper or args.unify_atlas):
            return

    if not (args.ingest_atlas_paper or args.unify_atlas or args.seed_paper or args.phenomenon):
        parser.print_help()
        return

    api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: set OPENAI_API_KEY (or GEMINI_API_KEY with --base-url) for live LLM runs.", file=sys.stderr)
        sys.exit(1)

    backend = OpenAICompatibleStructuredBackend(
        api_key=api_key,
        base_url=args.base_url,
        triage_model=args.triage_model,
        prover_model=args.prover_model,
    )
    orch = SuperagentDiscoveryOrchestrator(
        backend=backend,
        workspace_root=args.workspace,
        lean_project_root=args.lean_project_root,
        max_frontier_payload_bytes=args.max_frontier_bytes,
        stage0_probes=args.stage0_probes,
    )

    if args.ingest_atlas_paper:
        if not args.atlas_dir:
            print("Error: --ingest-atlas-paper requires --atlas-dir.", file=sys.stderr)
            sys.exit(1)
        ingest_logs = []
        for p_item in _load_seed_papers_from_paths(args.ingest_atlas_paper):
            st, tok = orch.ingest_paper_into_atlas(args.atlas_dir, p_item)
            ingest_logs.append({**st, "tokens_used": tok})
        print(json.dumps({"ingested": ingest_logs}, indent=2))
        if not args.unify_atlas:
            return

    if args.unify_atlas:
        if not args.atlas_dir:
            print("Error: --unify-atlas requires --atlas-dir.", file=sys.stderr)
            sys.exit(1)
        result = orch.unify_atlas_and_verify_lean(args.atlas_dir)
    elif args.seed_paper:
        seed_payload = _load_seed_papers_from_paths(args.seed_paper)
        result = orch.run_from_seed_papers(seed_payload, research_focus=args.research_focus)
    else:
        assert args.phenomenon is not None
        result = orch.run(args.phenomenon)

    print(
        json.dumps(
            {
                "succeeded": result.succeeded,
                "final_status": result.final_status,
                "winning_proposal_id": result.winning_proposal_id,
                "frontier_tokens_used": result.frontier_tokens_used,
                "triage_tokens_used": result.triage_tokens_used,
                "lean_tokens_used": result.lean_tokens_used,
                "total_tokens_used": result.total_tokens_used,
                "frontier_compression_audit": result.frontier_compression_audit,
                "winning_provenance": result.winning_provenance,
                "lean_verification_report": result.lean_verification_report,
                "ledger": [vars(e) for e in result.ledger],
            },
            indent=2,
        )
    )
    sys.exit(0 if result.succeeded else 1)


if __name__ == "__main__":
    main()
