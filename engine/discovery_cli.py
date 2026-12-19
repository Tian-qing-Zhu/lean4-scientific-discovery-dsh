#!/usr/bin/env python3
"""Deterministic Stepwise CLI, Dual-Mode Spec Compiler & Harness²-RSI Driver for DSH (v2.4.0-hybrid).

Combines the v2.4 Scientific Discovery, Unification & Harness²-RSI Engine with:
  - Dual-Mode Stage 1.5 Specification Compilation (`compile-and-lock-spec`):
    * Fast-Track (0 LLM tokens): deterministic SymPy-to-Lean 4.36 auto-compilation
      with Joint Multi-Regime `LockedMasterPostulate` slice coupling, fractional
      `Real.rpow` onset laws, second-order curvature/S-curve invariants, and
      `Function.Surjective` parameter-cone anti-collapse lock.
    * Expressive-Track (Astra `xhigh`): automatic escalation for higher-order
      variational/differential/measure/matrix models while still enforcing
      `Function.Surjective` parameter-cone non-degeneracy.
  - `fcntl.flock`-guarded `Harness²` RSI loop (`c3` pitfalls, `c5` Stage 0
    Probe-Compose, `c6` AST-triggered `SKILL.md` blueprints, `c7` SymPy polynomial
    `linear_combination` cofactor synthesizer, and SHA-256 Immutable TCB Guard).
  - Persistent `SciDiscovery` Lean 4 theory library staging with `lake build`
    atomic rollback (`commit-theory`) and reusable lemma indexing.
  - Hybrid Gemini 4 Lead + GPT-6.2-Astra Prover headless fallback (`run-astra-worker`).
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import fcntl
import importlib.metadata
import json
import os
import re
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

import jsonschema

ENGINE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = ENGINE_DIR.parent
VAULT_ROOT = PROJECT_ROOT / ".vault"
SCIDISCOVERY_LEAN_WORKSPACE = PROJECT_ROOT / "lean_workspace"
_ENV_FALLBACK_MATHLIB = os.environ.get("DISCOVERY_FALLBACK_MATHLIB_ROOT", "").strip()
FALLBACK_MATHLIB_ROOT: Optional[Path] = (
    Path(_ENV_FALLBACK_MATHLIB).expanduser() if _ENV_FALLBACK_MATHLIB else None
)

if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

ELAN_BIN = Path.home() / ".elan" / "bin"
if ELAN_BIN.is_dir() and str(ELAN_BIN) not in os.environ.get("PATH", ""):
    os.environ["PATH"] = f"{ELAN_BIN}:{os.environ.get('PATH', '')}"

import derivation_pedagogy_compiler as dpc
import dual_gear_policy as dgp
import experimental_data_curator as edc
import harness2_rsi_manager as h2
import hybrid_spec_enhancer as hse
import lean4_proof_gatekeeper as pg
import lean4_spec_compiler as sc
import literature_boundary_firewall as lbf
import phenomenon_atlas_unifier as pau
import physics_epistemic_engine as pee
import research_problem_compass as rpc
import scientific_lean_harness as slh
import superagent_orchestrator as so
import triage_gatekeeper as tg

ENGINE_VERSION = "2.6.0-dual-gear"


def _now_iso() -> str:
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _resolve_lean_root(explicit: Optional[Path]) -> Optional[Path]:
    if explicit is not None:
        return explicit.resolve()
    env_root = os.environ.get("LEAN_PROJECT_ROOT")
    if env_root and Path(env_root).exists():
        return Path(env_root).resolve()
    if (SCIDISCOVERY_LEAN_WORKSPACE / "lakefile.toml").exists() and (
        SCIDISCOVERY_LEAN_WORKSPACE / ".lake" / "packages" / "mathlib"
    ).exists():
        return SCIDISCOVERY_LEAN_WORKSPACE.resolve()
    if FALLBACK_MATHLIB_ROOT is not None and FALLBACK_MATHLIB_ROOT.exists():
        return FALLBACK_MATHLIB_ROOT.resolve()
    return None


def _resolve_atlas_dir(run_dir: Path, explicit_atlas_dir: Optional[Path], state: Optional[Dict[str, Any]] = None) -> Path:
    if explicit_atlas_dir is not None:
        return explicit_atlas_dir.resolve()
    if state and state.get("atlas_dir"):
        return Path(state["atlas_dir"]).resolve()
    return (run_dir / "atlas").resolve()


@contextmanager
def _exclusive_atlas_lock(atlas_dir: Path) -> Iterator[None]:
    atlas_dir.mkdir(parents=True, exist_ok=True)
    lock_file = atlas_dir / ".atlas.lock"
    with lock_file.open("w", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


@contextmanager
def _exclusive_rsi_lock(tree_dir: Path = h2.DEFAULT_RSI_TREE_DIR) -> Iterator[h2.Harness2RSIManager]:
    tree_dir.mkdir(parents=True, exist_ok=True)
    lock_file = tree_dir / ".rsi.lock"
    with lock_file.open("w", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            mgr = h2.Harness2RSIManager(tree_dir=tree_dir, project_root=ENGINE_DIR)
            yield mgr
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


@contextmanager
def _exclusive_library_commit_lock(lean_ws: Path) -> Iterator[None]:
    """Short-scoped formal library publication lock kept outside `_exclusive_rsi_lock` (`P1-03-4`)."""
    lean_ws.mkdir(parents=True, exist_ok=True)
    lock_file = lean_ws / ".scidiscovery_publish.lock"
    with lock_file.open("w", encoding="utf-8") as fh:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _save_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def _state_path(run_dir: Path) -> Path:
    return run_dir / "state" / "run_state.json"


def _load_state(run_dir: Path) -> Dict[str, Any]:
    sp = _state_path(run_dir)
    if not sp.exists():
        raise FileNotFoundError(f"Run state not found at {sp}. Run `init-run` first.")
    return _load_json(sp)


def _save_state(run_dir: Path, state: Dict[str, Any], event: Optional[str] = None) -> None:
    if event:
        state.setdefault("events", []).append({"time": _now_iso(), "event": event})
    state["updated_at"] = _now_iso()
    _save_json(_state_path(run_dir), state)


def _extract_json_object(raw_text: str) -> Any:
    stripped = raw_text.strip()
    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        fenced = re.search(r"```(?:json)?\s*\n(.*?)\n```", stripped, flags=re.DOTALL)
        if fenced:
            return json.loads(fenced.group(1).strip())
        raise


def _print_out(payload: Dict[str, Any]) -> None:
    print(json.dumps(payload, indent=2, ensure_ascii=False))


def _list_committed_theories() -> List[str]:
    th_dir = SCIDISCOVERY_LEAN_WORKSPACE / "SciDiscovery" / "Theories"
    if not th_dir.is_dir():
        return []
    return sorted(p.stem for p in th_dir.glob("*.lean"))


# =============================================================================
# 1. PREFLIGHT
# =============================================================================
def cmd_preflight(args: argparse.Namespace) -> int:
    import sympy as sp

    lean_root = _resolve_lean_root(args.lean_project_root)
    lean_bin = shutil.which("lean")
    lake_bin = shutil.which("lake")
    lean_ver = None
    if lean_bin:
        lean_cwd = str(lean_root) if (lean_root is not None and lean_root.exists()) else None
        p = subprocess.run([lean_bin, "--version"], cwd=lean_cwd, capture_output=True, text=True, timeout=15)
        lean_ver = p.stdout.strip().splitlines()[0] if p.returncode == 0 and p.stdout else None

    mathlib_ok = False
    lakefile_ok = False
    if lean_root is not None:
        lakefile_ok = (lean_root / "lakefile.toml").exists() or (lean_root / "lakefile.lean").exists()
        mathlib_ok = (lean_root / ".lake" / "packages" / "mathlib").is_dir()

    agy_overrides_path = Path.home() / ".dsh" / "agy-link" / "runtime-overrides.json"
    agy_overrides: Dict[str, Any] = {}
    if agy_overrides_path.exists():
        try:
            agy_overrides = json.loads(agy_overrides_path.read_text(encoding="utf-8"))
        except Exception:
            agy_overrides = {}
    hybrid_agy_bridge_ready = bool(
        agy_overrides.get("forwardSystemPrompt") is True
        and agy_overrides.get("mcpBridge") is True
        and agy_overrides.get("mcpBridgeScope") == "host-only"
        and agy_overrides.get("mcpConfigScope") == "acp"
        and agy_overrides.get("mcpUseHostToolPolicy") is True
    )
    codex_auth_present = (Path.home() / ".dsh" / ".openai-codex-auth.json").exists()
    astra_worker_script = PROJECT_ROOT / "scripts" / "dsh_astra_worker.sh"
    astra_headless_bootstrapped = (
        PROJECT_ROOT / ".dsh-home" / "profiles" / "discovery-astra" / "node_modules" / "dsh-codex-connect"
    ).is_dir()

    with _exclusive_rsi_lock() as rsi:
        tree_sizes = rsi.validate_tree()
        tcb_ok = True

    ok = bool(lean_bin and lake_bin and lakefile_ok and mathlib_ok and tcb_ok)
    _print_out(
        {
            "ok": ok,
            "engine_version": ENGINE_VERSION,
            "python_executable": sys.executable,
            "python_version": sys.version.split()[0],
            "sympy_version": sp.__version__,
            "jsonschema_version": importlib.metadata.version("jsonschema"),
            "lean_binary": lean_bin,
            "lake_binary": lake_bin,
            "lean_version": lean_ver,
            "lean_project_root": str(lean_root) if lean_root else None,
            "lakefile_found": lakefile_ok,
            "mathlib_found": mathlib_ok,
            "harness2_rsi": {
                "tcb_sha256_verified": tcb_ok,
                "tree_byte_usage": tree_sizes,
                "scidiscovery_committed_theories": _list_committed_theories(),
            },
            "hybrid_routing": {
                "lead_model": "antigravity/gemini-4 (or active DSH session model)",
                "prover_model": "openai-codex/gpt-6.2-astra",
                "agy_acp_mcp_bridge_ready": hybrid_agy_bridge_ready,
                "agy_overrides_path": str(agy_overrides_path),
                "codex_oauth_present": codex_auth_present,
                "astra_worker_script": str(astra_worker_script) if astra_worker_script.exists() else None,
                "astra_headless_bootstrapped": astra_headless_bootstrapped,
            },
        }
    )
    return 0 if ok else 1


# =============================================================================
# 2. INIT-RUN (Supports `atlas`, `hybrid`, `frontier`, `direct`)
# =============================================================================
def cmd_init_run(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    atlas_dir = _resolve_atlas_dir(run_dir, args.atlas_dir)
    for sub in (
        "state/prompts",
        "state/contracts",
        "state/immutable_specs",
        "state/astra_workers",
        "atlas/staged_records",
        "stage_pre_data",
        "stage0_raw",
        "stage1_triage",
        "stage1_unify",
        "stage2_lean",
    ):
        (run_dir / sub).mkdir(parents=True, exist_ok=True)
    atlas_dir.mkdir(parents=True, exist_ok=True)

    vault_id = f"{run_dir.name}_{secrets.token_hex(6)}"
    sp = _state_path(run_dir)
    if sp.exists() and not args.force:
        state = _load_json(sp)
    else:
        state = {
            "run_id": run_dir.name,
            "engine_version": ENGINE_VERSION,
            "title": args.title or run_dir.name,
            "mode": args.mode,
            "model": args.model,
            "atlas_dir": str(atlas_dir),
            "created_at": _now_iso(),
            "updated_at": _now_iso(),
            "phase": "initialized",
            "vault_id": vault_id,
            "locked_target_sha256": None,
            "atlas_snapshot_sha256": None,
            "triage_round": 0,
            "triage_decision_action": None,
            "unification_action": None,
            "promoted_proposals": [],
            "verified_proposals": [],
            "committed_theories": [],
            "provenance_unsealed": False,
            "events": [{"time": _now_iso(), "event": f"Initialized {ENGINE_VERSION} {args.mode} discovery run"}],
        }
        _save_json(sp, state)

    status_md = run_dir / "STATUS.md"
    if not status_md.exists() or args.force:
        if args.mode in ("atlas", "hybrid"):
            hybrid_row = (
                "| A3b 跨学科数学结构检索 | `lit-search` (`Gemini 4` + `c5` 记忆) | 排队 | – | `cross_disciplinary_motifs.json` | – |\n"
                if args.mode == "hybrid"
                else ""
            )
            table = (
                "| 任务阶段 | 角色 / 模型路由 | 状态 | 确定性门禁结果 | 关键产物 | 一句话结论 |\n"
                "|---|---|---|---|---|---|\n"
                "| P0 混乱实验数据预整编与 H/O 有效区间 | `0-Token Curator + Gemini 4` | 按需/待检 | – | `00-实验数据预整编方案.md` | 原始数据混乱时先行整编确认 |\n"
                "| A1 状态空间注册 | `registry-architect` (`Gemini 4`) | 排队 | – | `state_space_registry.json` | – |\n"
                "| A2 并行文献现象抽取 | `atlas-extractor` (`Gemini 4` 并行) | 排队 | – | `phenomenon_atlas.jsonl` | – |\n"
                "| A3 <=6KB 充分基与包含格编译 | `0-Token SymPy` | 排队 | – | `sufficient_phenomenon_basis.json` | – |\n"
                f"{hybrid_row}"
                "| A4 MDL 统一理论锦标赛与确认 | `master-unifier` (`GPT-6.2-Astra xhigh`) | 排队 | – | `unified_decision.json` | – |\n"
                "| A5 双模联合命题锁定 (主方程耦合 + 1+K) | `0-Token 编译器 / Astra xhigh` | 排队 | – | `LockedSpec.lean` (`0o444`) | – |\n"
                "| A6 联合 Lean 4 证明 + RSI 理论库归档 | `unified-lean4-prover` (`GPT-6.2-Astra max`) | 排队 | – | `CandidateMechanism.lean` | – |\n"
                "| A7 统一理论与新预言综合报告 | `Team Lead` (`Gemini 4`) | 排队 | – | `00-科学发现与形式化验证报告.md` | – |\n"
            )
        else:
            table = (
                "| 任务阶段 | 角色 / 模型路由 | 状态 | 确定性门禁结果 | 关键产物 | 一句话结论 |\n"
                "|---|---|---|---|---|---|\n"
                "| P0 混乱实验数据预整编与 H/O 有效区间 | `0-Token Curator + Gemini 4` | 按需/待检 | – | `00-实验数据预整编方案.md` | 原始数据混乱时先行整编确认 |\n"
                "| T1 Stage 0.1 目标锚定 | `seed-anchor` (`Gemini 4`) | 排队 | – | `PhenomenonTargetCard.locked.json` | – |\n"
                "| T2 Stage 0.2 多探针 Probe-Compose 防火墙 | `lit-search` (`Gemini 4` + `c5` 记忆) | 排队 | – | `compressed_frontier_packet.json` | – |\n"
                "| T3 Stage 1 双盲分诊与裁决 | `blind-critic` (`GPT-6.2-Astra xhigh`) | 排队 | – | `round_1_decision.json` | – |\n"
                "| T4 Stage 1.5 双模命题锁定 (满射参数锥) | `0-Token 编译器 / Astra xhigh` | 排队 | – | `LockedSpec.lean` (`0o444`) | – |\n"
                "| T5 Stage 2 Lean 4 证明 + RSI 理论库归档 | `lean4-prover` (`GPT-6.2-Astra max`) | 排队 | – | `CandidateMechanism.lean` | – |\n"
                "| T6 溯源解封与综合报告 | `Team Lead` (`Gemini 4`) | 排队 | – | `00-科学发现与形式化验证报告.md` | – |\n"
            )
        status_md.write_text(
            f"# 科学发现与统一形式化进度 · {state['title']} ({ENGINE_VERSION})\n"
            f"运行：`{state['run_id']}` ｜ 模式：`{state['mode']}` ｜ 图谱：`{atlas_dir}` ｜ 模型：`{state['model']}` ｜ 开始：{state['created_at']}\n\n"
            f"总进度：初始化完成（待建板派单） ｜ 当前：就绪 ｜ 阻塞：0\n\n"
            f"{table}\n"
            f"## 当前动作\n"
            f"等待主控（Team Lead）创建 Agent Teams 任务板并发起首个阶段。\n\n"
            f"## 最近事件\n"
            f"- {_now_iso()} 初始化 {ENGINE_VERSION} 运行目录 `{run_dir}` (模式 `{args.mode}`)\n\n"
            f"## 未处理指令\n"
            f"（无）\n",
            encoding="utf-8",
        )

    directives_md = run_dir / "DIRECTIVES.md"
    if not directives_md.exists() or args.force:
        directives_md.write_text(
            f"# 实时研究指令账本 · {state['title']}\n\n"
            f"> 记录人类研究者在多现象图谱构建、双盲分诊、Lean 4 形式化与 SciDiscovery 理论库归档过程中下达的实时指令。\n\n",
            encoding="utf-8",
        )

    _print_out(
        {
            "ok": True,
            "run_dir": str(run_dir),
            "atlas_dir": str(atlas_dir),
            "status_md": str(status_md),
            "directives_md": str(directives_md),
            "state": state,
        }
    )
    return 0


# =============================================================================
# 3. EXPORT-PROMPT (All Roles + Automatic Harness² RSI c3/c5/c6/c7 Injection)
# =============================================================================
def _load_proposal_or_candidate_for_rsi(run_dir: Path, state: Dict[str, Any], pid: str, is_unified: bool) -> Dict[str, Any]:
    if is_unified:
        proposals_p = run_dir / "stage1_unify" / "master_proposals.json"
        if proposals_p.exists():
            cands = _load_json(proposals_p).get("candidates", [])
            return next((c for c in cands if c["formulation_id"] == pid), {})
        return {}
    r_idx = state.get("triage_round") or 1
    prop_p = run_dir / "stage1_triage" / f"round_{r_idx}_proposer.json"
    if prop_p.exists():
        props = _load_json(prop_p).get("proposals", [])
        return next((p for p in props if p["proposal_id"] == pid), {})
    return {}


def _build_rsi_prover_guidance_section(
    run_dir: Path,
    state: Dict[str, Any],
    cand_ws: Path,
    pid: str,
    attempt: int,
    spec_text: str,
    is_unified: bool,
) -> str:
    """Retrieves `c3` pitfalls, AST-triggered `c6` skills, reusable `SciDiscovery` lemmas, and `c7` tactics."""
    prev_audit_path = cand_ws / f"audit_attempt_{max(1, attempt - 1)}.json"
    raw_err = ""
    err_cats = set()
    if attempt > 1 and prev_audit_path.exists():
        prev_rep = _load_json(prev_audit_path)
        raw_err = "\n".join(prev_rep.get("errors", []))
        for d in prev_rep.get("parsed_diagnostics", []):
            if d.get("category"):
                err_cats.add(d["category"])

    prop_or_cand = _load_proposal_or_candidate_for_rsi(run_dir, state, pid, is_unified)

    with _exclusive_rsi_lock() as rsi:
        c3_hints, c6_skills, lemmas, retrieved_ids = rsi.retrieve_for_lean_attempt(
            locked_spec_lean=spec_text,
            raw_error_text=raw_err,
            error_categories=err_cats,
        )
        c7_snippets = rsi.run_c7_rational_cofactor_helper(prop_or_cand) if prop_or_cand else []

    _save_json(
        cand_ws / f"rsi_attempt_{attempt}.json",
        {
            "attempt": attempt,
            "retrieved_ids": retrieved_ids,
            "c3_count": len(c3_hints),
            "c6_count": len(c6_skills),
            "reusable_lemmas_count": len(lemmas),
            "c7_count": len(c7_snippets),
        },
    )

    blocks: List[str] = []
    if c7_snippets:
        blocks.append(
            "### `c7` DETERMINISTIC SYMPY COFACTOR TACTICS (0-TOKEN PRE-VERIFIED ALGEBRA)\n"
            "```lean\n" + "\n\n".join(c7_snippets) + "\n```"
        )
    if c6_skills:
        blocks.append("### `c6` AST-TRIGGERED LEAN 4.36 PROOF BLUEPRINTS\n" + "\n\n".join(c6_skills))
    if c3_hints:
        blocks.append("### `c3` EMPIRICAL MATHLIB PITFALLS\n" + "\n".join(f"- {h}" for h in c3_hints))
    if lemmas:
        blocks.append(
            "### VERIFIED REUSABLE `SciDiscovery` LIBRARY LEMMAS (IMPORTABLE IN `lean_workspace`)\n"
            + "\n".join(f"- `{lm}`" for lm in lemmas)
        )
    return ("\n\n" + "\n\n".join(blocks) + "\n") if blocks else ""


def _build_pre_seed_curation_section(run_dir: Path) -> str:
    rep_p = run_dir / "stage_pre_data" / "curation_report.json"
    if not rep_p.exists():
        return ""
    rep = _load_json(rep_p)
    compact = {
        "selected_roles": rep.get("selected_roles"),
        "effective_physical_window": rep.get("effective_physical_window"),
        "hysteresis_diagnosis": rep.get("hysteresis_diagnosis"),
        "preliminary_invariants_diagnosis": rep.get("preliminary_invariants_diagnosis"),
        "curation_warnings_for_physicist": rep.get("curation_warnings_for_physicist"),
        "curated_empirical_dataset": rep.get("curated_empirical_dataset"),
    }
    return (
        "\n## STAGE 0.0 PRE-CURATED EXPERIMENTAL DATA & `H/O` EFFECTIVE PHYSICAL WINDOW\n"
        "- Restrict target domain bounds and geometry invariants strictly to `x_effective_physical_range`; "
        "NEVER anchor `+oo` saturation onto stripped ADC/compliance rail-clipping points!\n"
        f"- Curated Plan: `{run_dir / 'stage_pre_data' / '00-实验数据预整编方案.md'}`\n"
        f"```json\n{json.dumps(compact, indent=2, ensure_ascii=False)}\n```\n"
    )


def _render_role_prompt(
    run_dir: Path,
    state: Dict[str, Any],
    atlas_dir: Path,
    role: str,
    round_idx: int = 1,
    proposal_id: Optional[str] = None,
    attempt: int = 1,
    probe_index: int = 1,
    phenomenon: Optional[str] = None,
    research_focus: Optional[str] = None,
    seed_papers: Optional[List[Path]] = None,
    lean_root: Optional[Path] = None,
) -> Tuple[str, str]:
    f_prompts, f_schemas = lbf.load_frontier_prompts_and_schemas()
    t_prompts, t_schemas = so.load_prompts_and_schemas()
    u_prompts, u_schemas = pau.load_unification_prompts_and_schemas()

    if role == "registry_architect":
        seed_files = [str(p.resolve()) for p in (seed_papers or [])]
        draft_reg = run_dir / "atlas" / "state_space_registry.draft.json"
        pre_curation_sec = _build_pre_seed_curation_section(run_dir)
        body = (
            f"# AIR-GAPPED TEAMMATE CHARTER: `registry-architect` (Stage -1.0)\n\n"
            f"## MISSION\n"
            f"Inspect the initial domain description / representative paper(s) {json.dumps(seed_files, ensure_ascii=False)} "
            f"and design a clean shared physical `StateSpaceRegistry` with canonical symbols and exact 7-integer SI dimension vectors `[M, L, T, I, Theta, N, J]`.\n"
            f"- Include primary control variables (`role: 'independent'`), measured observables (`role: 'observable'`, including time-derivative rate observables like `dq_dt` if dynamics are studied), and any universal state variables.\n"
            f"- DO NOT call `web_search`.\n"
            f"- Write valid JSON strictly conforming to `StateSpaceRegistry` to:\n"
            f"  `{draft_reg}`\n\n"
            f"## RESEARCH FOCUS\n{research_focus or phenomenon or 'Shared state space for multi-regime phenomenon unification.'}\n"
            f"{pre_curation_sec}\n"
            f"## REQUIRED JSON SCHEMA (`StateSpaceRegistry`)\n```json\n{json.dumps(u_schemas['StateSpaceRegistry'], indent=2)}\n```\n"
        )
        return body, "registry"

    if role == "atlas_extractor":
        if not seed_papers:
            raise ValueError("--seed-paper FILE is required for role=atlas_extractor")
        paper_file = seed_papers[0].resolve()
        registry = pau.load_registry(atlas_dir)
        staged_dir = run_dir / "atlas" / "staged_records"
        staged_dir.mkdir(parents=True, exist_ok=True)
        staged_out = staged_dir / f"{re.sub(r'[^A-Za-z0-9_]+', '_', paper_file.stem)[:40]}.record.json"
        pre_curation_sec = _build_pre_seed_curation_section(run_dir)
        body = (
            f"# AIR-GAPPED PARALLEL TEAMMATE CHARTER: `atlas-extractor` (Stage -1.1 — O(1) Streaming Ingestion)\n\n"
            f"## NON-NEGOTIABLE ISOLATION & CONCURRENCY RULES\n"
            f"1. Read ONLY this single assigned paper/note: `{paper_file}`.\n"
            f"2. DO NOT read other papers, DO NOT touch `{atlas_dir / pau.ATLAS_JSONL_FILENAME}`, and DO NOT use `web_search`.\n"
            f"3. Align all paper-local symbols & units (e.g. `kPa -> 1000 * P`, `bar -> 100000 * P`) into `state_space_registry` below. NEVER mutate the `role` or `si_dimensions` of existing canonical symbols!\n"
            f"4. Write ONLY valid JSON strictly conforming to `LocalPhenomenonRecord` to your dedicated lock-free staging file:\n"
            f"   `{staged_out}`\n"
            f"{pre_curation_sec}\n"
            f"## SYSTEM PROMPT (`atomic_phenomenon_extractor_system.txt`)\n```text\n{u_prompts['atomic_phenomenon_extractor_system.txt']}\n```\n\n"
            f"## LOCKED `state_space_registry`\n```json\n{json.dumps(registry, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## REQUIRED JSON SCHEMA (`LocalPhenomenonRecord`)\n```json\n{json.dumps(u_schemas['LocalPhenomenonRecord'], indent=2)}\n```\n"
        )
        return body, paper_file.stem

    if role == "atlas_motif_search":
        basis = _load_json(atlas_dir / pau.SUFFICIENT_BASIS_FILENAME)
        registry = pau.load_registry(atlas_dir)
        with _exclusive_rsi_lock() as rsi:
            c5_note = rsi.get_c5_stage0_guidance()
        c5_block = f"\n## {c5_note}\n" if c5_note else ""
        raw_motifs_out = run_dir / "stage1_unify" / "raw_cross_disciplinary_motifs.json"
        body = (
            f"# AIR-GAPPED HYBRID TEAMMATE CHARTER: `lit-search` (Stage -1.1b — De-Jargoned Cross-Disciplinary Motif Transfer)\n\n"
            f"## MISSION\n"
            f"Use `web_search` / `web_fetch` to find 2 to 4 cross-disciplinary mathematical master formulations (from statistical mechanics, queueing theory, variational thermodynamics, reaction-diffusion, or control theory) whose dimensionless structure matches the Buckingham-Pi groups and Subsumption Lattice below.\n"
            f"1. Phrase ALL search queries purely in de-jargoned mathematical motifs (conservation laws, gradient flows, master equations, variational free energies).\n"
            f"2. Separate provenance (`citation_id`, `paper_title`, `authors_short`, `source_discipline`) strictly into `provenance_entries`, and keep `anonymized_structural_motifs` 100% free of author surnames, eponyms, DOIs, or journal names!\n"
            f"3. Write JSON `{{\"provenance_entries\": [...], \"anonymized_structural_motifs\": [...]}}` to:\n"
            f"   `{raw_motifs_out}`\n"
            f"{c5_block}\n"
            f"## SHARED `StateSpaceRegistry`\n```json\n{json.dumps(registry, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## COMPRESSED `SufficientPhenomenonBasis` (`<= 6 KB`)\n```json\n{json.dumps(basis, indent=2, ensure_ascii=False)}\n```\n"
        )
        return body, "motif_search"

    if role == "master_unifier":
        basis = _load_json(atlas_dir / pau.SUFFICIENT_BASIS_FILENAME)
        registry = pau.load_registry(atlas_dir)
        out_json_path = run_dir / "stage1_unify" / "master_proposals.json"
        hybrid_section = ""
        anon_motifs_path = run_dir / "stage1_unify" / "anonymized_structural_motifs.json"
        if anon_motifs_path.exists():
            hybrid_section = (
                f"\n## OPTIONAL CROSS-DISCIPLINARY STRUCTURAL MOTIFS (ANONYMIZED)\n"
                f"```json\n{json.dumps(_load_json(anon_motifs_path), indent=2, ensure_ascii=False)}\n```\n"
            )
        body = (
            f"# AIR-GAPPED TEAMMATE CHARTER: `master-unifier` (Stage -1.2 — MDL Master Theory Synthesis)\n\n"
            f"## NON-NEGOTIABLE UNIFICATION RULES\n"
            f"1. DO NOT read raw papers in the workspace and DO NOT use `web_search`. Synthesize strictly from the `<= 6 KB` `SufficientPhenomenonBasis` below (`atlas_snapshot_sha256: {basis['atlas_snapshot_sha256']}`).\n"
            f"2. NEVER use piecewise operators (`Piecewise`, `ITE`, `Heaviside`, `DiracDelta`, `ceiling`, `floor`) or `universal_symbols` that collide with `state_space_registry` symbol names!\n"
            f"3. Ensure every `master_postulates` relation balances 7D SI dimensions `[M, L, T, I, Theta, N, J]` and every `regime_specializations` entry maps cleanly to a `cluster_id` in `spanning_clusters`.\n"
            f"4. Write valid JSON strictly conforming to `MasterUnificationProposalBatch` to:\n"
            f"   `{out_json_path}`\n\n"
            f"## SYSTEM PROMPT (`master_unification_proposer_system.txt`)\n```text\n{u_prompts['master_unification_proposer_system.txt']}\n```\n\n"
            f"## SHARED `StateSpaceRegistry`\n```json\n{json.dumps(registry, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## `SufficientPhenomenonBasis` (`{basis['basis_utf8_bytes']}` bytes)\n```json\n{json.dumps(basis, indent=2, ensure_ascii=False)}\n```\n"
            f"{hybrid_section}\n"
            f"## REQUIRED JSON SCHEMA (`MasterUnificationProposalBatch`)\n```json\n{json.dumps(u_schemas['MasterUnificationProposalBatch'], indent=2)}\n```\n"
        )
        return body, "unifier"

    if role == "unified_spec_formalizer":
        fid = proposal_id
        if not fid:
            raise ValueError("--proposal-id <formulation_id> is required for role=unified_spec_formalizer")
        contract = _load_json(run_dir / "state" / "contracts" / f"{fid}.unified_contract.json")
        basis = _load_json(atlas_dir / pau.SUFFICIENT_BASIS_FILENAME)
        proposals = _load_json(run_dir / "stage1_unify" / "master_proposals.json")
        win_cand = next(c for c in proposals["candidates"] if c["formulation_id"] == fid)
        draft_dir = run_dir / "stage2_lean" / fid
        draft_dir.mkdir(parents=True, exist_ok=True)
        draft_spec = draft_dir / "LockedSpec.draft.lean"
        draft_stub = draft_dir / "CandidateMechanism.stub.lean"
        obligations = contract["verified_regime_obligations"]
        reg_idents = [ob["regime_ident"] for ob in obligations]
        nv_theorems = "\n".join(
            f"  - `theorem regime_{i}_nonvacuous : Nonempty {{ m : CandidateMechanism // {ob['regime_ident']} m }}`"
            for i, ob in enumerate(obligations, 1)
        )
        body = (
            f"# EXPRESSIVE-TRACK TEAMMATE CHARTER: `unified-spec-formalizer` (Stage 1.5U — Higher-Order Mathlib Spec Locking)\n\n"
            f"## MISSION\n"
            f"Translate ALL {len(obligations)} verified basis regimes AND the higher-order master governing operator of `{fid}` into faithful Lean 4 predicates in `{draft_spec}` and a type-aligned starter stub in `{draft_stub}`.\n\n"
            f"## HARD v2.4+ FORMALIZATION INVARIANTS (ENFORCED BY `lock-unified-lean-workspace`)\n"
            f"1. Place ALL `import ...` statements at the very top of `{draft_spec}` BEFORE any `/-! ... -/` docstring. Open `namespace LockedSpec` and close `end LockedSpec` with `set_option autoImplicit false` and `set_option relaxedAutoImplicit false`.\n"
            f"2. **SURJECTIVE PARAMETER-CONE ANTI-COLLAPSE LOCK**: Declare `structure LockedMasterParameters` holding all universal physical parameters & positivity/domain proofs, and require `∃ paramProj : M → LockedMasterParameters, Function.Surjective paramProj` inside `ExpectedUnifiedExplanationType`!\n"
            f"3. **MASTER-POSTULATE COUPLING + NO TRIVIAL PLACEHOLDERS**: Couple the master governing operator/equation to all regime observables AND encode every cluster's real monotonicity, convexity/concavity, onset scaling, and boundary limits (`Filter.Tendsto`).\n"
            f"4. `requires_postulate_linter` is `{contract['requires_postulate_linter']}` (zero `axiom` if `False`; only inside `namespace AuditedPostulates` if `True`).\n"
            f"5. Verify `{draft_spec}` compiles cleanly in Mathlib with ZERO errors:\n"
            f"   `cd \"{lean_root}\" && lake env lean \"{draft_spec}\"`\n"
            f"6. In `{draft_stub}`, declare `import LockedSpec`, `namespace CandidateSubmission`, `CandidateMechanism`, `MasterObservable` (or custom operators), `def Regime_1 .. def Regime_{len(obligations)}`, AND ALL `{1 + len(obligations)}` non-vacuity theorems:\n"
            f"  - `theorem mechanism_nonvacuous : Nonempty CandidateMechanism`\n"
            f"{nv_theorems}\n"
            f"  plus `theorem mechanism_explains_phenomenon : LockedSpec.ExpectedUnifiedExplanationType CandidateMechanism ... {' '.join(reg_idents)} := by sorry`.\n\n"
            f"## UNIFIED HANDOFF CONTRACT (`atlas_sha256:{contract['atlas_snapshot_sha256']}`)\n```json\n{json.dumps(contract, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## WINNING MASTER FORMULATION (`{fid}`)\n```json\n{json.dumps(win_cand, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## `SufficientPhenomenonBasis`\n```json\n{json.dumps(basis, indent=2, ensure_ascii=False)}\n```\n"
        )
        return body, fid

    if role == "unified_lean_prover":
        fid = proposal_id
        if not fid:
            raise ValueError("--proposal-id <formulation_id> is required for role=unified_lean_prover")
        cand_ws = run_dir / "stage2_lean" / fid
        spec_path = cand_ws / pg.LOCKED_SPEC_FILENAME
        cand_path = cand_ws / pg.CANDIDATE_FILENAME
        contract = _load_json(run_dir / "state" / "contracts" / f"{fid}.unified_contract.json")
        lock_rec = _load_json(cand_ws / pg.LOCK_FILENAME)
        spec_text = spec_path.read_text(encoding="utf-8")
        prev_audit_path = cand_ws / f"audit_attempt_{max(1, attempt - 1)}.json"
        repair_note = "Initial joint multi-regime proof synthesis attempt."
        if attempt > 1 and prev_audit_path.exists():
            repair_note = _load_json(prev_audit_path).get("distilled_repair_directive") or repair_note
        rsi_section = _build_rsi_prover_guidance_section(
            run_dir=run_dir,
            state=state,
            cand_ws=cand_ws,
            pid=fid,
            attempt=attempt,
            spec_text=spec_text,
            is_unified=True,
        )
        nv_list_str = "\n".join(
            f"   - `{chk['ident']} : {chk['type_expression']}`"
            for chk in lock_rec.get("regime_nonvacuity_checks", [])
        )
        body = (
            f"# TEAMMATE CHARTER: `unified-lean4-prover` (Stage 2U — Joint Multi-Regime Proof `{fid}`, Attempt {attempt})\n\n"
            f"## HARD KERNEL & `1 + K` NON-VACUITY RULES\n"
            f"1. `{spec_path}` is READ-ONLY (`0o444`) and SHA-256 locked. NEVER modify, chmod, or overwrite `LockedSpec.lean`!\n"
            f"2. Edit ONLY `{cand_path}`.\n"
            f"3. BANNED TOKENS: `sorry`, `admit`, `axiom`, `constant`, `opaque`, `unsafe`, `debug.skipKernelTC`, `@[implemented_by]`, `@[extern]`, `@[csimp]`, `initialize`, `native_decide`, `#eval`, `run_meta`, `run_cmd`, `macro`, `elab`, `syntax`, `notation`.\n"
            f"4. Out-of-band `#print axioms` checks pure-Mathlib non-vacuity (ZERO physical postulates!) on BOTH `CandidateSubmission.mechanism_nonvacuous` AND every regime witness:\n"
            f"{nv_list_str}\n"
            f"5. `CandidateSubmission.mechanism_explains_phenomenon` MUST inhabit exact type:\n"
            f"   `{lock_rec['audit_type_expression']}`\n"
            f"6. Iteratively compile inside `{lean_root}` using:\n"
            f"   `cd \"{lean_root}\" && lake env sh -c 'LEAN_PATH=\"${{LEAN_PATH:+$LEAN_PATH:}}{cand_ws}\" lean --root=\"{cand_ws}\" -o \"{cand_ws}/CandidateMechanism.olean\" \"{cand_path}\"'`\n\n"
            f"## REPAIR DIRECTIVE FROM GATEKEEPER\n{repair_note}\n"
            f"{rsi_section}\n"
            f"## IMMUTABLE `LockedSpec.lean`\n```lean\n{spec_text}\n```\n\n"
            f"## UNIFIED HANDOFF CONTRACT\n```json\n{json.dumps(contract, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## CURRENT `CandidateMechanism.lean`\n```lean\n{cand_path.read_text(encoding='utf-8')}\n```\n"
        )
        return body, fid

    if role == "seed_anchor":
        out_json_path = run_dir / "stage0_raw" / "target_card_draft.json"
        seed_files = [str(p.resolve()) for p in (seed_papers or [])]
        pre_curation_sec = _build_pre_seed_curation_section(run_dir)
        body = (
            f"# AIR-GAPPED TEAMMATE CHARTER: `seed-anchor` (Stage 0.1)\n\n"
            f"## NON-NEGOTIABLE ISOLATION RULES\n"
            f"1. Read ONLY the specified seed paper file(s): {json.dumps(seed_files, ensure_ascii=False)}\n"
            f"2. DO NOT call `web_search` or `web_fetch`. Freeze the target BEFORE any external search.\n"
            f"3. Write your final valid JSON strictly conforming to `PhenomenonTargetCard` to:\n"
            f"   `{out_json_path}`\n\n"
            f"## RESEARCH FOCUS\n{research_focus or 'Extract primary macroscopic observable, 7D SI units, geometry invariants, falsified baselines, and de-jargoned two-ring search plan.'}\n"
            f"{pre_curation_sec}\n"
            f"## SYSTEM PROMPT (`seed_paper_anchor_system.txt`)\n```text\n{f_prompts['seed_paper_anchor_system.txt']}\n```\n\n"
            f"## REQUIRED JSON SCHEMA (`PhenomenonTargetCard`)\n```json\n{json.dumps(f_schemas['PhenomenonTargetCard'], indent=2)}\n```\n"
        )
        return body, "seed_anchor"

    if role == "lit_search":
        locked_card_path = run_dir / "stage0_raw" / lbf.LOCKED_TARGET_FILENAME
        if not locked_card_path.exists():
            raise FileNotFoundError(f"Missing {locked_card_path}. Run `lock-target` first.")
        locked_card = _load_json(locked_card_path)
        locked_sha = state["locked_target_sha256"]
        with _exclusive_rsi_lock() as rsi:
            c5_note = rsi.get_c5_stage0_guidance()
        c5_block = f"\n## {c5_note}\n" if c5_note else ""
        fname = (
            f"raw_literature_search_probe_{probe_index}.json"
            if probe_index > 1
            else "raw_literature_search_batch.json"
        )
        out_json_path = run_dir / "stage0_raw" / fname
        body = (
            f"# AIR-GAPPED TEAMMATE CHARTER: `lit-search` (Stage 0.2 — Probe {probe_index})\n\n"
            f"## NON-NEGOTIABLE ISOLATION & WEB SEARCH RULES\n"
            f"1. Use `web_search` / `web_fetch` strictly within `ring1_domain_foil_queries` and `ring2_de_jargoned_motif_queries`.\n"
            f"2. DO NOT modify `{locked_card_path}` (`0o444`). Copy `locked_target_sha256` verbatim: `{locked_sha}`.\n"
            f"3. Keep all prose fields 100% free of author names, journal names, DOIs, URLs, LaTeX blocks, or newlines.\n"
            f"4. Write valid JSON strictly conforming to `RawLiteratureSearchBatch` to:\n"
            f"   `{out_json_path}`\n"
            f"{c5_block}\n"
            f"## SYSTEM PROMPT (`literature_transfer_search_system.txt`)\n```text\n{f_prompts['literature_transfer_search_system.txt']}\n```\n\n"
            f"## LOCKED PHENOMENON TARGET CARD (`sha256:{locked_sha}`)\n```json\n{json.dumps(locked_card, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## REQUIRED JSON SCHEMA (`RawLiteratureSearchBatch`)\n```json\n{json.dumps(f_schemas['RawLiteratureSearchBatch'], indent=2)}\n```\n"
        )
        return body, f"probe{probe_index}"

    if role == "sketch_proposer":
        out_json_path = run_dir / "stage1_triage" / f"round_{round_idx}_proposer.json"
        rev_dir = None
        if round_idx == 2 and (run_dir / "stage1_triage" / "round_1_decision.json").exists():
            rev_dir = _load_json(run_dir / "stage1_triage" / "round_1_decision.json").get("revision_directive")
        locked_target_note = ""
        locked_card_path = run_dir / "stage0_raw" / lbf.LOCKED_TARGET_FILENAME
        if locked_card_path.exists():
            ft = _load_json(locked_card_path)["frozen_phenomenon_target"]
            locked_target_note = (
                f"\n## LOCKED `frozen_phenomenon_target` (COPY VERBATIM — DO NOT ALTER)\n"
                f"```json\n{json.dumps(ft, indent=2, ensure_ascii=False)}\n```\n"
            )
        body = (
            f"# AIR-GAPPED TEAMMATE CHARTER: `sketch-proposer` (Stage 1, Round {round_idx})\n\n"
            f"## NON-NEGOTIABLE ISOLATION RULES\n"
            f"1. DO NOT browse the web or search other workspace directories.\n"
            f"2. Write valid JSON strictly conforming to `SketchProposerOutput` (`round_index: {round_idx}`) to:\n"
            f"   `{out_json_path}`\n"
            f"{locked_target_note}\n"
            f"## PHENOMENON DESCRIPTION\n{phenomenon or state.get('phenomenon_description', '')}\n\n"
            f"## REVISION DIRECTIVE\n{rev_dir or 'None (initial round).'}\n\n"
            f"## SYSTEM PROMPT (`sketch_proposer_system.txt`)\n```text\n{t_prompts['sketch_proposer_system.txt']}\n```\n\n"
            f"## REQUIRED JSON SCHEMA (`SketchProposerOutput`)\n```json\n{json.dumps(t_schemas['SketchProposerOutput'], indent=2)}\n```\n"
        )
        return body, "sketch"

    if role == "critic":
        prop_path = run_dir / "stage1_triage" / f"round_{round_idx}_proposer.json"
        pre_path = run_dir / "stage1_triage" / f"round_{round_idx}_precheck.json"
        if not (prop_path.exists() and pre_path.exists()):
            raise FileNotFoundError("Missing proposer or precheck JSON. Run `precheck-triage` first.")
        out_json_path = run_dir / "stage1_triage" / f"round_{round_idx}_critic.json"
        prop_obj = _load_json(prop_path)
        pre_obj = _load_json(pre_path)
        phenom = phenomenon or state.get("phenomenon_description") or prop_obj["frozen_phenomenon_target"]["observable_signature"]
        body = (
            f"# DOUBLE-BLIND TEAMMATE CHARTER: `blind-critic` (Stage 1, Round {round_idx})\n\n"
            f"## STRICT DOUBLE-BLIND & ZERO-SEARCH RULES\n"
            f"1. DO NOT read any other files, DO NOT run `fs_search`/`glob`/`bash`, and DO NOT use `web_search`.\n"
            f"2. Evaluate ONLY the inline anonymized `proposer_output` and deterministic `pre_critic_report` below.\n"
            f"3. Write ONLY valid JSON conforming strictly to `SuperagentCriticOutput` to:\n"
            f"   `{out_json_path}`\n\n"
            f"## SYSTEM PROMPT (`superagent_critic_system.txt`)\n```text\n{t_prompts['superagent_critic_system.txt']}\n```\n\n"
            f"## INPUT 1: `phenomenon_description`\n{phenom}\n\n"
            f"## INPUT 2: `proposer_output`\n```json\n{json.dumps(prop_obj, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## INPUT 3: `pre_critic_report`\n```json\n{json.dumps(pre_obj, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## REQUIRED JSON SCHEMA (`SuperagentCriticOutput`)\n```json\n{json.dumps(t_schemas['SuperagentCriticOutput'], indent=2)}\n```\n"
        )
        return body, "critic"

    if role == "spec_formalizer":
        pid = proposal_id
        if not pid:
            raise ValueError("--proposal-id is required for role=spec_formalizer")
        contract = _load_json(run_dir / "state" / "contracts" / f"{pid}.contract.json")
        r_idx = state.get("triage_round") or 1
        prop_obj = _load_json(run_dir / "stage1_triage" / f"round_{r_idx}_proposer.json")
        frozen_target = prop_obj["frozen_phenomenon_target"]
        win_prop = next(p for p in prop_obj["proposals"] if p["proposal_id"] == pid)
        draft_dir = run_dir / "stage2_lean" / pid
        draft_dir.mkdir(parents=True, exist_ok=True)
        draft_spec = draft_dir / "LockedSpec.draft.lean"
        draft_stub = draft_dir / "CandidateMechanism.stub.lean"
        body = (
            f"# EXPRESSIVE-TRACK TEAMMATE CHARTER: `spec-formalizer` (Stage 1.5 — Higher-Order Mathlib Spec Autoformalization)\n\n"
            f"## HARD v2.4+ FORMALIZATION INVARIANTS (ENFORCED BY `lock-lean-workspace`)\n"
            f"1. Place ALL `import ...` statements at the very top of `{draft_spec}` BEFORE any `/-! ... -/` docstring. Open `namespace LockedSpec` and close `end LockedSpec` with `set_option autoImplicit false` and `set_option relaxedAutoImplicit false`.\n"
            f"2. **SURJECTIVE PARAMETER-CONE ANTI-COLLAPSE LOCK**: Declare `structure LockedParameters` holding all physical fixed parameters and their domain/positivity proofs, and require `∃ paramProj : M → LockedParameters, Function.Surjective paramProj` inside `ExpectedExplanationType`!\n"
            f"3. Define `ObservablePhenomenon` faithfully encoding ALL `macroscopic_invariants` (including monotonicity, convexity/concavity/S-curve inflection, and fractional/integer onset scaling) and `boundary_regimes` in `frozen_phenomenon_target`.\n"
            f"4. Define `ExpectedExplanationType` WITH non-tautological uniqueness `(∃! y, SteadyState m x y) ∧ SteadyState m x (q x)` AND mechanism postulate equivalence.\n"
            f"5. `requires_postulate_linter` is `{contract['requires_postulate_linter']}`.\n"
            f"6. Verify `{draft_spec}` compiles cleanly in Mathlib:\n"
            f"   `cd \"{lean_root}\" && lake env lean \"{draft_spec}\"`\n"
            f"7. Write starter stub `{draft_stub}` with `CandidateMechanism`, `SteadyStateObservable`, `mechanism_nonvacuous`, and `mechanism_explains_phenomenon := by sorry`.\n\n"
            f"## FROZEN PHENOMENON TARGET (`sha256:{contract['observable_spec_sha256']}`)\n```json\n{json.dumps(frozen_target, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## WINNING PROPOSAL BLUEPRINT (`{pid}`)\n```json\n{json.dumps(win_prop, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## LEAN 4 HANDOFF CONTRACT\n```json\n{json.dumps(contract, indent=2, ensure_ascii=False)}\n```\n"
        )
        return body, pid

    if role == "lean_prover":
        pid = proposal_id
        if not pid:
            raise ValueError("--proposal-id is required for role=lean_prover")
        cand_ws = run_dir / "stage2_lean" / pid
        spec_path = cand_ws / pg.LOCKED_SPEC_FILENAME
        cand_path = cand_ws / pg.CANDIDATE_FILENAME
        contract_file = run_dir / "state" / "contracts" / f"{pid}.contract.json"
        is_uni = False
        if not contract_file.exists():
            contract_file = run_dir / "state" / "contracts" / f"{pid}.unified_contract.json"
            is_uni = True
        contract = _load_json(contract_file)
        spec_text = spec_path.read_text(encoding="utf-8")
        prev_audit_path = cand_ws / f"audit_attempt_{max(1, attempt - 1)}.json"
        repair_note = "Initial proof synthesis attempt."
        if attempt > 1 and prev_audit_path.exists():
            repair_note = _load_json(prev_audit_path).get("distilled_repair_directive") or repair_note
        rsi_section = _build_rsi_prover_guidance_section(
            run_dir=run_dir,
            state=state,
            cand_ws=cand_ws,
            pid=pid,
            attempt=attempt,
            spec_text=spec_text,
            is_unified=is_uni,
        )
        body = (
            f"# TEAMMATE CHARTER: `lean4-prover` (Stage 2 — Proposal `{pid}`, Attempt {attempt})\n\n"
            f"## HARD KERNEL & SECURITY RULES\n"
            f"1. `{spec_path}` is READ-ONLY (`0o444`) and SHA-256 locked. NEVER modify `LockedSpec.lean`!\n"
            f"2. Edit ONLY `{cand_path}`.\n"
            f"3. BANNED TOKENS: `sorry`, `admit`, `axiom`, `constant`, `opaque`, `unsafe`, `debug.skipKernelTC`, `@[implemented_by]`, `@[extern]`, `@[csimp]`, `initialize`, `native_decide`, `#eval`, `run_meta`, `run_cmd`, `macro`, `elab`, `syntax`, `notation`.\n"
            f"4. Search `{lean_root}/.lake/packages/mathlib` with `fs_search` for exact Mathlib lemma names, and compile inside `{lean_root}` using:\n"
            f"   `cd \"{lean_root}\" && lake env sh -c 'LEAN_PATH=\"${{LEAN_PATH:+$LEAN_PATH:}}{cand_ws}\" lean --root=\"{cand_ws}\" -o \"{cand_ws}/CandidateMechanism.olean\" \"{cand_path}\"'`\n\n"
            f"## REPAIR DIRECTIVE FROM GATEKEEPER\n{repair_note}\n"
            f"{rsi_section}\n"
            f"## IMMUTABLE `LockedSpec.lean`\n```lean\n{spec_text}\n```\n\n"
            f"## HANDOFF CONTRACT\n```json\n{json.dumps(contract, indent=2, ensure_ascii=False)}\n```\n\n"
            f"## CURRENT `CandidateMechanism.lean`\n```lean\n{cand_path.read_text(encoding='utf-8')}\n```\n"
        )
        return body, pid

    raise ValueError(f"Unknown role: {role}")


def cmd_export_prompt(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    atlas_dir = _resolve_atlas_dir(run_dir, args.atlas_dir, state)
    lean_root = _resolve_lean_root(args.lean_project_root)

    body, default_tag = _render_role_prompt(
        run_dir=run_dir,
        state=state,
        atlas_dir=atlas_dir,
        role=args.role,
        round_idx=args.round,
        proposal_id=args.proposal_id,
        attempt=args.attempt,
        probe_index=args.probe_index,
        phenomenon=args.phenomenon,
        research_focus=args.research_focus,
        seed_papers=args.seed_paper,
        lean_root=lean_root,
    )
    tag_clean = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(default_tag))[:40]
    out_path: Path = (
        args.out.resolve()
        if args.out
        else (run_dir / "state" / "prompts" / f"{args.role}_r{args.round}_{tag_clean}_a{args.attempt}.prompt.md")
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(body, encoding="utf-8")
    _print_out({"ok": True, "role": args.role, "prompt_file": str(out_path), "bytes": out_path.stat().st_size})
    return 0


# =============================================================================
# 4-8. STAGE -1: PERSISTENT PHENOMENON ATLAS & MDL THEORY UNIFICATION
# =============================================================================
def cmd_atlas_init(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    atlas_dir = _resolve_atlas_dir(run_dir, args.atlas_dir, state)
    reg = _extract_json_object(args.registry_json.read_text(encoding="utf-8"))

    with _exclusive_atlas_lock(atlas_dir):
        reg_path = pau.init_atlas(atlas_dir, reg)

    state["atlas_dir"] = str(atlas_dir)
    state["phase"] = "atlas_initialized"
    _save_state(run_dir, state, f"Initialized StateSpaceRegistry '{reg['registry_id']}' at {atlas_dir}")
    _print_out(
        {
            "ok": True,
            "registry_id": reg["registry_id"],
            "atlas_dir": str(atlas_dir),
            "registry_path": str(reg_path),
            "canonical_symbols": [s["symbol"] for s in reg["canonical_symbols"]],
        }
    )
    return 0


def cmd_atlas_ingest_staged(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    atlas_dir = _resolve_atlas_dir(run_dir, args.atlas_dir, state)

    results: List[Dict[str, Any]] = []
    appended = 0
    duplicates = 0
    rejected = 0

    with _exclusive_atlas_lock(atlas_dir):
        for rec_file in args.record_json:
            rf = rec_file.resolve()
            try:
                rec = _extract_json_object(rf.read_text(encoding="utf-8"))
                st = pau.append_phenomenon_to_atlas(atlas_dir, rec)
                results.append({"file": str(rf), **st})
                if st["status"] == "APPENDED":
                    appended += 1
                else:
                    duplicates += 1
            except Exception as exc:
                rejected += 1
                results.append({"file": str(rf), "status": "REJECTED", "error": str(exc)})

        total_entries = len(pau.load_atlas_entries(atlas_dir))

    state["phase"] = "atlas_ingested"
    _save_state(
        run_dir,
        state,
        f"Batch ingested staged records into atlas: appended={appended}, duplicates={duplicates}, rejected={rejected}, total={total_entries}",
    )
    _print_out(
        {
            "ok": rejected == 0 and total_entries > 0,
            "atlas_dir": str(atlas_dir),
            "appended": appended,
            "duplicates_skipped": duplicates,
            "rejected": rejected,
            "total_atlas_records": total_entries,
            "results": results,
        }
    )
    return 0 if rejected == 0 else 1


def cmd_atlas_compile_basis(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    atlas_dir = _resolve_atlas_dir(run_dir, args.atlas_dir, state)

    with _exclusive_atlas_lock(atlas_dir):
        basis = pau.compile_atlas_basis(
            atlas_dir,
            consensus_conflict_min_weight=args.min_consensus_weight,
            anomaly_policy=args.anomaly_policy,
        )

    snap_basis_path = run_dir / "stage1_unify" / pau.SUFFICIENT_BASIS_FILENAME
    _save_json(snap_basis_path, basis)

    raw_motifs = run_dir / "stage1_unify" / "raw_cross_disciplinary_motifs.json"
    if raw_motifs.exists():
        m_obj = _extract_json_object(raw_motifs.read_text(encoding="utf-8"))
        vault_dir = VAULT_ROOT / state["vault_id"]
        vault_dir.mkdir(parents=True, exist_ok=True)
        _save_json(vault_dir / "hybrid_motif_provenance.json", m_obj.get("provenance_entries", []))
        _save_json(
            run_dir / "stage1_unify" / "anonymized_structural_motifs.json",
            m_obj.get("anonymized_structural_motifs", []),
        )
        raw_motifs.unlink()

    state["atlas_snapshot_sha256"] = basis["atlas_snapshot_sha256"]
    state["phase"] = "atlas_basis_compiled"
    _save_state(
        run_dir,
        state,
        f"Compiled SufficientPhenomenonBasis: {basis['total_records_ingested']} records -> "
        f"{len(basis['spanning_clusters'])} clusters ({basis['basis_utf8_bytes']}B <= 6144B, "
        f"{len(basis['quarantined_anomalies'])} quarantined, "
        f"{len(basis.get('anomaly_hidden_variable_triggers', []))} hidden-var triggers)",
    )
    _print_out(
        {
            "ok": True,
            "atlas_snapshot_sha256": basis["atlas_snapshot_sha256"],
            "basis_json": str(snap_basis_path),
            "sufficient_phenomenon_basis": basis,
        }
    )
    return 0


def cmd_atlas_evaluate_mdl(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    atlas_dir = _resolve_atlas_dir(run_dir, args.atlas_dir, state)
    lean_root = _resolve_lean_root(args.lean_project_root)

    batch = _extract_json_object(args.proposals_json.read_text(encoding="utf-8"))
    _save_json(run_dir / "stage1_unify" / "master_proposals.json", batch)

    allow_post: bool = bool(args.allow_postulate_layer)
    decision = pau.evaluate_unified_formulations(
        atlas_dir,
        batch,
        min_coverage_ratio=args.min_coverage,
    )
    if allow_post and decision.get("unified_lean4_handoff_contract"):
        decision["unified_lean4_handoff_contract"]["requires_postulate_linter"] = True
    dec_path = run_dir / "stage1_unify" / pau.UNIFIED_DECISION_FILENAME
    _save_json(dec_path, decision)

    cand_by_id = {c["formulation_id"]: c for c in batch["candidates"]}
    import_diagnostics: Dict[str, Any] = {}
    for fid, cand in cand_by_id.items():
        missing_imps, cap, mode_str = tg._verify_lean_imports(cand["expected_lean_imports"], lean_root)
        import_diagnostics[fid] = {
            "mode": mode_str,
            "missing_lean_imports": missing_imps,
            "import_tractability_cap": cap,
        }

    saved_contracts: List[str] = []
    if (
        decision["unification_action"] == "PROMOTE_UNIFIED_THEORY_TO_LEAN4"
        and decision["unified_lean4_handoff_contract"]
    ):
        primary_c = decision["unified_lean4_handoff_contract"]
        _save_json(
            run_dir / "state" / "contracts" / f"{primary_c['winning_formulation_id']}.unified_contract.json",
            primary_c,
        )
        saved_contracts.append(primary_c["winning_formulation_id"])

        for rank_entry in decision["ranked_formulations"][1:]:
            fid = rank_entry["formulation_id"]
            if not rank_entry["disqualified"]:
                alt_cand = cand_by_id[fid]
                spec_by_cid = {s["cluster_id"]: s for s in alt_cand["regime_specializations"]}
                alt_obs = [
                    {
                        "cluster_id": cid,
                        "regime_ident": f"Regime_{idx}",
                        "regime_condition_note": spec_by_cid[cid]["regime_condition_note"],
                    }
                    for idx, cid in enumerate(rank_entry["verified_cluster_ids"], 1)
                ]
                alt_contract = {
                    "winning_formulation_id": fid,
                    "formulation_paradigm": rank_entry["formulation_paradigm"],
                    "atlas_snapshot_sha256": decision["atlas_snapshot_sha256"],
                    "verified_regime_obligations": alt_obs,
                    "master_postulates_summary": "; ".join(
                        f"{p['sympy_lhs']} {p['relation']} {p['sympy_rhs']}" for p in alt_cand["master_postulates"]
                    )[:420],
                    "mdl_unification_gain": rank_entry["mdl_unification_gain"],
                    "requires_postulate_linter": bool(allow_post),
                }
                _save_json(run_dir / "state" / "contracts" / f"{fid}.unified_contract.json", alt_contract)
                saved_contracts.append(fid)

    state["unification_action"] = decision["unification_action"]
    state["phase"] = f"atlas_{decision['unification_action'].lower()}"
    if saved_contracts:
        state["promoted_proposals"] = saved_contracts
    _save_state(
        run_dir,
        state,
        f"MDL Unification Tournament -> {decision['unification_action']} (winner={decision['selected_formulation_id']}, contracts={saved_contracts})",
    )
    _print_out(
        {
            "ok": decision["unification_action"] == "PROMOTE_UNIFIED_THEORY_TO_LEAN4",
            "decision_json": str(dec_path),
            "promoted_unified_contracts": saved_contracts,
            "lean_import_diagnostics": import_diagnostics,
            "unified_decision": decision,
        }
    )
    return 0 if decision["unification_action"] == "PROMOTE_UNIFIED_THEORY_TO_LEAN4" else 2


def _infer_and_validate_unified_audit_type(
    stub_source: Optional[str],
    explicit_audit_type: Optional[str],
    obligations: List[Dict[str, Any]],
) -> Tuple[Optional[str], List[str]]:
    errors: List[str] = []
    audit_expr = explicit_audit_type

    if audit_expr is None and stub_source is not None:
        stripped = pg.strip_lean_comments_and_strings(stub_source)
        m = re.search(
            r"\btheorem\s+mechanism_explains_phenomenon\s*:\s*(.*?)\s*:=",
            stripped,
            flags=re.DOTALL,
        )
        if m:
            raw_type = " ".join(m.group(1).split())
            tokens = raw_type.split()
            qualified_tokens: List[str] = []
            for tok in tokens:
                if tok.startswith("LockedSpec.") or "." in tok or tok in ("(", ")"):
                    qualified_tokens.append(tok)
                else:
                    qualified_tokens.append(f"CandidateSubmission.{tok}")
            audit_expr = " ".join(qualified_tokens)

    if audit_expr is not None:
        if not audit_expr.startswith(
            "LockedSpec.ExpectedUnifiedExplanationType CandidateSubmission.CandidateMechanism "
        ):
            errors.append(
                f"audit_type_expression ('{audit_expr}') must start with "
                "`LockedSpec.ExpectedUnifiedExplanationType CandidateSubmission.CandidateMechanism`."
            )
        for ob in obligations:
            req_reg = f"CandidateSubmission.{ob['regime_ident']}"
            if not re.search(rf"\b{re.escape(req_reg)}\b", audit_expr):
                errors.append(f"audit_type_expression omits required regime argument `{req_reg}`.")

    return audit_expr, errors


def _typecheck_lean_spec_in_lake(spec_source: str, lean_root: Optional[Path]) -> Optional[str]:
    if lean_root is None:
        return None
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".lean", prefix="_GateSpecCheck_", delete=False, encoding="utf-8"
    ) as tf:
        tf.write(spec_source)
        tmp_spec = Path(tf.name)
    try:
        p = subprocess.run(
            ["lake", "env", "lean", str(tmp_spec)],
            cwd=str(lean_root),
            capture_output=True,
            text=True,
            timeout=180,
        )
        if p.returncode != 0:
            return (p.stderr or p.stdout).strip()[:900]
        return None
    finally:
        if tmp_spec.exists():
            tmp_spec.unlink()


def _validate_unified_locked_spec(
    spec_source: str,
    obligations: List[Dict[str, Any]],
    requires_postulate_linter: bool,
    lean_root: Optional[Path],
    require_surjective: bool = True,
) -> List[str]:
    errors: List[str] = []
    try:
        stripped = pg.strip_lean_comments_and_strings(spec_source)
    except ValueError as exc:
        return [f"Lexer error in unified LockedSpec: {exc}"]

    if "namespace LockedSpec" not in stripped or "end LockedSpec" not in stripped:
        errors.append("Unified LockedSpec.lean must declare `namespace LockedSpec ... end LockedSpec`.")
    if "ExpectedUnifiedExplanationType" not in stripped:
        errors.append("Unified LockedSpec.lean must declare `ExpectedUnifiedExplanationType`.")
    if "∀ x ≥ 0, ∀ β > 0, 0 ≤ f x β" in stripped:
        errors.append(
            "Unified LockedSpec.lean still contains the trivial default placeholder `0 ≤ f x β`; "
            "encode the real basis regime invariants before locking."
        )
    errors.extend(hse.validate_expressive_surjective_parameter_lock(spec_source, require_surjective))

    for ob in obligations:
        reg_id = ob["regime_ident"]
        if reg_id not in stripped:
            errors.append(f"ExpectedUnifiedExplanationType in LockedSpec.lean omits `{reg_id}`.")

    for rule_name, pat in pg.FORBIDDEN_CANDIDATE_PATTERNS:
        if rule_name == "ungrounded_axiom_decl":
            continue
        m = pat.search(stripped)
        if m:
            errors.append(f"Forbidden token '{m.group(0)}' ({rule_name}) inside LockedSpec.lean.")

    in_post_ns = False
    for line_no, raw_line in enumerate(stripped.splitlines(), 1):
        line = raw_line.strip()
        if re.match(r"^namespace\s+AuditedPostulates\b", line):
            in_post_ns = True
            continue
        if in_post_ns and re.match(r"^end\s+AuditedPostulates\b", line):
            in_post_ns = False
            continue
        if re.search(r"\baxiom\b", line):
            if not requires_postulate_linter:
                errors.append(f"Line {line_no}: `axiom` declared when requires_postulate_linter=False.")
            elif not in_post_ns:
                errors.append(f"Line {line_no}: `axiom` must be inside `namespace AuditedPostulates`.")

    if not errors:
        tc_err = _typecheck_lean_spec_in_lake(spec_source, lean_root)
        if tc_err:
            errors.append(f"Unified LockedSpec.lean failed Lake typecheck: {tc_err}")

    return errors


def cmd_lock_unified_lean_workspace(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    fid = args.formulation_id
    lean_root = _resolve_lean_root(args.lean_project_root)

    contract_path = run_dir / "state" / "contracts" / f"{fid}.unified_contract.json"
    if not contract_path.exists():
        raise FileNotFoundError(f"Missing unified contract {contract_path}. Run `atlas-evaluate-mdl` first.")
    contract = _load_json(contract_path)
    obligations = contract["verified_regime_obligations"]

    spec_content = args.locked_spec_lean.resolve().read_text(encoding="utf-8")
    spec_errs = _validate_unified_locked_spec(
        spec_content,
        obligations=obligations,
        requires_postulate_linter=bool(contract["requires_postulate_linter"]),
        lean_root=lean_root,
        require_surjective=not args.allow_point_params,
    )
    stub_content: Optional[str] = (
        args.candidate_stub_lean.resolve().read_text(encoding="utf-8") if args.candidate_stub_lean else None
    )
    audit_expr, type_errs = _infer_and_validate_unified_audit_type(
        stub_content, args.audit_type_expr, obligations
    )
    all_errs = spec_errs + type_errs
    if all_errs:
        _print_out({"ok": False, "status": "INVALID_UNIFIED_LOCKED_SPEC", "errors": all_errs})
        return 1

    cand_ws = run_dir / "stage2_lean" / fid
    lock_rec = pg.initialize_locked_unified_workspace(
        cand_ws,
        contract,
        expected_atlas_sha256=state.get("atlas_snapshot_sha256") or contract["atlas_snapshot_sha256"],
        locked_spec_content=spec_content,
        candidate_initial_content=stub_content,
    )
    fidelity = pee.audit_expressive_spec_fidelity(spec_content, contract.get("formulation_paradigm"))
    lock_rec["fidelity_audit"] = fidelity
    if audit_expr and audit_expr != lock_rec["audit_type_expression"]:
        lock_rec["audit_type_expression"] = audit_expr
    _save_json(cand_ws / pg.LOCK_FILENAME, lock_rec)

    backup_spec = run_dir / "state" / "immutable_specs" / f"{fid}.LockedSpec.lean"
    backup_spec.write_text((cand_ws / pg.LOCKED_SPEC_FILENAME).read_text(encoding="utf-8"), encoding="utf-8")

    state["phase"] = "stage2_unified_workspace_locked"
    _save_state(
        run_dir,
        state,
        f"Locked Joint Multi-Regime Lean 4 workspace for {fid} ({len(obligations)} regimes + 1 carrier witness) "
        f"[spec_sha256:{lock_rec['locked_spec_file_sha256'][:12]}]",
    )
    _print_out(
        {
            "ok": True,
            "formulation_id": fid,
            "workspace_dir": str(cand_ws),
            "locked_spec_path": str(cand_ws / pg.LOCKED_SPEC_FILENAME),
            "candidate_path": str(cand_ws / pg.CANDIDATE_FILENAME),
            "lock_record": lock_rec,
        }
    )
    return 0


# =============================================================================
# 9-13. STAGE 0 / 1 / 1.5 SINGLE-PHENOMENON GATES (With v2.4 Probe-Compose!)
# =============================================================================
def cmd_lock_target(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    _, f_schemas = lbf.load_frontier_prompts_and_schemas()
    card = _extract_json_object(args.target_card_json.read_text(encoding="utf-8"))

    stage0_dir = run_dir / "stage0_raw"
    meta = lbf.initialize_locked_target_card(stage0_dir, card, f_schemas["PhenomenonTargetCard"])
    ft = card["frozen_phenomenon_target"]
    phenom_summary = f"{ft['observable_signature']} | Invariants: {'; '.join(ft['macroscopic_invariants'])}"

    state["phase"] = "stage0_target_locked"
    state["locked_target_sha256"] = meta["observable_spec_sha256"]
    state["phenomenon_description"] = phenom_summary
    _save_state(run_dir, state, f"Locked PhenomenonTargetCard '{card['target_id']}' [sha256:{meta['observable_spec_sha256'][:12]}]")

    _print_out(
        {
            "ok": True,
            "target_id": card["target_id"],
            "observable_spec_sha256": meta["observable_spec_sha256"],
            "locked_card_path": str(stage0_dir / lbf.LOCKED_TARGET_FILENAME),
            "search_boundary_plan": card["search_boundary_plan"],
        }
    )
    return 0


def cmd_compress_frontier(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    stage0_dir = run_dir / "stage0_raw"
    locked_card = _load_json(stage0_dir / lbf.LOCKED_TARGET_FILENAME)
    lean_root = _resolve_lean_root(args.lean_project_root)

    probe_files = [p.resolve() for p in args.raw_batch_json]
    probe_batches = [_extract_json_object(pf.read_text(encoding="utf-8")) for pf in probe_files]

    with _exclusive_rsi_lock() as rsi:
        if len(probe_batches) == 1 and args.max_bytes != lbf.DEFAULT_MAX_PAYLOAD_BYTES:
            packet, prov_ledger = lbf.compile_and_compress_literature_batch(
                locked_card,
                probe_batches[0],
                stage0_dir=stage0_dir,
                lean_project_root=lean_root,
                max_payload_bytes=args.max_bytes,
                round_index=1,
            )
            learned_c5 = rsi._distill_stage0_rejections_into_c5(packet["compression_audit"]["rejected_cards"])
            compose_meta = {"mode": "single_probe_custom_cap", "learned_c5": learned_c5}
        else:
            packet, prov_ledger, compose_meta = rsi.compose_stage0_literature_probes(
                target_card=locked_card,
                probe_batches=probe_batches,
                stage0_dir=stage0_dir,
                lean_project_root=lean_root,
            )

    vault_dir = VAULT_ROOT / state["vault_id"]
    vault_dir.mkdir(parents=True, exist_ok=True)
    _save_json(vault_dir / "provenance_ledger.json", prov_ledger)
    for idx, b in enumerate(probe_batches, 1):
        _save_json(vault_dir / f"raw_literature_search_probe_{idx}.json", b)

    sensitive_candidates = [
        stage0_dir / lbf.PROVENANCE_LEDGER_FILENAME,
        stage0_dir / "raw_literature_search_batch.json",
        *probe_files,
        *stage0_dir.glob("raw_literature_search_probe_*.json"),
    ]
    for sensitive in sensitive_candidates:
        if sensitive.exists() and run_dir in sensitive.resolve().parents:
            sensitive.unlink()

    proposer_r1_path = run_dir / "stage1_triage" / "round_1_proposer.json"
    _save_json(proposer_r1_path, packet["proposer_output"])

    comp_audit = packet["compression_audit"]
    surviving = comp_audit["surviving_unique_mechanisms"]
    state["phase"] = "stage0_compressed" if surviving >= 3 else "stage0_insufficient_mechanisms"
    state["triage_round"] = 1
    _save_state(
        run_dir,
        state,
        f"Stage 0 [{compose_meta['mode']}] ({len(probe_batches)} probe(s)): {comp_audit['raw_cards_ingested']} cards -> "
        f"{surviving} blind blueprints ({packet['proposer_payload_utf8_bytes']}B <= {packet['max_allowed_payload_bytes']}B); "
        f"learned_c5={compose_meta.get('learned_c5', [])}",
    )

    _print_out(
        {
            "ok": surviving >= 3,
            "status": "READY_FOR_STAGE1_PRECHECK" if surviving >= 3 else "STAGE0_INSUFFICIENT_SURVIVING_MECHANISMS",
            "probes_ingested": len(probe_batches),
            "probe_compose_meta": compose_meta,
            "proposer_payload_utf8_bytes": packet["proposer_payload_utf8_bytes"],
            "max_allowed_payload_bytes": packet["max_allowed_payload_bytes"],
            "round_1_proposer_json": str(proposer_r1_path),
            "provenance_sealed_in_vault": True,
            "compression_audit": comp_audit,
        }
    )
    return 0 if surviving >= 3 else 2


def cmd_precheck_triage(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    _, t_schemas = so.load_prompts_and_schemas()
    lean_root = _resolve_lean_root(args.lean_project_root)

    prop_path = (
        args.proposer_json.resolve()
        if args.proposer_json
        else (run_dir / "stage1_triage" / f"round_{args.round}_proposer.json")
    )
    proposer_out = _extract_json_object(prop_path.read_text(encoding="utf-8"))
    proposer_out["round_index"] = args.round

    locked_card_path = run_dir / "stage0_raw" / lbf.LOCKED_TARGET_FILENAME
    r1_prop_path = run_dir / "stage1_triage" / "round_1_proposer.json"
    if locked_card_path.exists():
        proposer_out["frozen_phenomenon_target"] = _load_json(locked_card_path)["frozen_phenomenon_target"]
    elif args.round == 2 and r1_prop_path.exists():
        proposer_out["frozen_phenomenon_target"] = _load_json(r1_prop_path)["frozen_phenomenon_target"]

    jsonschema.validate(proposer_out, t_schemas["SketchProposerOutput"])
    canonical_prop_path = run_dir / "stage1_triage" / f"round_{args.round}_proposer.json"
    _save_json(canonical_prop_path, proposer_out)

    if not state.get("locked_target_sha256"):
        state["locked_target_sha256"] = tg.canonical_observable_sha256(proposer_out["frozen_phenomenon_target"])
        ft = proposer_out["frozen_phenomenon_target"]
        state["phenomenon_description"] = f"{ft['observable_signature']} | Invariants: {'; '.join(ft['macroscopic_invariants'])}"

    precheck = tg.run_pre_critic_checks(proposer_out, lean_project_root=lean_root)
    jsonschema.validate(precheck, t_schemas["PreCriticAuditReport"])

    pre_path = run_dir / "stage1_triage" / f"round_{args.round}_precheck.json"
    _save_json(pre_path, precheck)

    passed_ids = [c["proposal_id"] for c in precheck["proposal_checks"] if c["hard_precheck_passed"]]
    state["phase"] = f"stage1_round{args.round}_prechecked"
    state["triage_round"] = args.round
    _save_state(run_dir, state, f"Round {args.round} 0-token SymPy/Mathlib precheck passed: {passed_ids}")

    _print_out(
        {
            "ok": True,
            "round": args.round,
            "lean_import_check_mode": precheck["lean_import_check_mode"],
            "hard_passed_proposals": passed_ids,
            "precheck_json": str(pre_path),
            "pre_critic_report": precheck,
        }
    )
    return 0


def cmd_decide_triage(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    _, t_schemas = so.load_prompts_and_schemas()

    r = args.round
    proposer_out = _load_json(run_dir / "stage1_triage" / f"round_{r}_proposer.json")
    precheck = _load_json(run_dir / "stage1_triage" / f"round_{r}_precheck.json")
    critic_raw = _extract_json_object(args.critic_json.read_text(encoding="utf-8"))
    critic_out = so.enforce_precheck_on_critic_output(critic_raw, precheck)
    jsonschema.validate(critic_out, t_schemas["SuperagentCriticOutput"])
    _save_json(run_dir / "stage1_triage" / f"round_{r}_critic.json", critic_out)

    user_fb: Optional[Dict[str, Any]] = None
    if args.user_feedback_json:
        user_fb = _extract_json_object(args.user_feedback_json.read_text(encoding="utf-8"))
        jsonschema.validate(user_fb, t_schemas["UserFeedback"])
        _save_json(run_dir / "stage1_triage" / f"round_{r}_user_feedback.json", user_fb)

    decision = tg.run_decision_gate(proposer_out, precheck, critic_out, user_feedback=user_fb)
    jsonschema.validate(decision, t_schemas["DecisionGateOutput"])
    dec_path = run_dir / "stage1_triage" / f"round_{r}_decision.json"
    _save_json(dec_path, decision)

    contracts_saved: List[str] = []
    if decision["gate_action"] == "PROMOTE_TO_LEAN4" and decision["lean4_handoff_contract"]:
        primary = decision["lean4_handoff_contract"]
        if state.get("locked_target_sha256") and primary["observable_spec_sha256"] != state["locked_target_sha256"]:
            raise lbf.SearchBoundaryViolationError("Handoff observable_spec_sha256 diverged from locked target!")

        _save_json(run_dir / "state" / "contracts" / f"{primary['winning_proposal_id']}.contract.json", primary)
        contracts_saved.append(primary["winning_proposal_id"])

        approved_post = bool((user_fb or {}).get("allow_postulate_layer", False))
        approved_high = bool((user_fb or {}).get("approve_high_token_budget", False))
        vetoed = set((user_fb or {}).get("vetoed_proposal_ids", []))
        for cand in decision["ranked_candidates"]:
            cid = cand["proposal_id"]
            if not cand["disqualified"] and cid != primary["winning_proposal_id"] and cid not in vetoed:
                fb_uf = {
                    "selected_proposal_id": cid,
                    "vetoed_proposal_ids": list(vetoed),
                    "allow_postulate_layer": approved_post,
                    "approve_high_token_budget": approved_high,
                    "user_note": "Consented runner-up contract.",
                }
                fb_dec = tg.run_decision_gate(proposer_out, precheck, critic_out, user_feedback=fb_uf)
                if fb_dec["gate_action"] == "PROMOTE_TO_LEAN4" and fb_dec["lean4_handoff_contract"]:
                    _save_json(run_dir / "state" / "contracts" / f"{cid}.contract.json", fb_dec["lean4_handoff_contract"])
                    contracts_saved.append(cid)

    state["phase"] = f"stage1_{decision['gate_action'].lower()}"
    state["triage_decision_action"] = decision["gate_action"]
    if contracts_saved:
        state["promoted_proposals"] = contracts_saved
    _save_state(run_dir, state, f"Round {r} Decision Gate -> {decision['gate_action']} (contracts={contracts_saved})")

    _print_out(
        {
            "ok": True,
            "round": r,
            "gate_action": decision["gate_action"],
            "user_decision_brief": critic_out["user_decision_brief"],
            "user_prompt_question": decision["user_prompt_question"],
            "revision_directive": decision["revision_directive"],
            "ranked_candidates": decision["ranked_candidates"],
            "promoted_contracts": contracts_saved,
            "decision_json": str(dec_path),
        }
    )
    return 0


def _validate_custom_locked_spec(
    spec_source: str,
    requires_postulate_linter: bool,
    lean_root: Optional[Path],
    require_surjective: bool = True,
) -> List[str]:
    errors: List[str] = []
    try:
        stripped = pg.strip_lean_comments_and_strings(spec_source)
    except ValueError as exc:
        return [f"Lexer error in LockedSpec: {exc}"]

    if "namespace LockedSpec" not in stripped or "end LockedSpec" not in stripped:
        errors.append("LockedSpec.lean must declare `namespace LockedSpec ... end LockedSpec`.")
    is_variational_spec = (
        "VariationalPhaseTransition" in stripped
        or "IsLocalMin" in stripped
        or "IsMinOn" in stripped
    )
    if "ObservablePhenomenon" not in stripped and not is_variational_spec:
        errors.append("LockedSpec.lean must declare `ObservablePhenomenon` (or `VariationalPhaseTransition` / `IsLocalMin`).")
    if "ExpectedExplanationType" not in stripped:
        errors.append("LockedSpec.lean must declare `ExpectedExplanationType`.")
    if not is_variational_spec and "∃!" not in stripped and "ExistsUnique" not in stripped:
        errors.append(
            "ExpectedExplanationType must enforce steady-state uniqueness (`∃!` / `ExistsUnique`) "
            "or variational/bifurcation extremality (`IsLocalMin` / `IsMinOn`)."
        )
    errors.extend(hse.validate_expressive_surjective_parameter_lock(spec_source, require_surjective))

    for rule_name, pat in pg.FORBIDDEN_CANDIDATE_PATTERNS:
        if rule_name == "ungrounded_axiom_decl":
            continue
        m = pat.search(stripped)
        if m:
            errors.append(f"Forbidden token '{m.group(0)}' ({rule_name}) inside LockedSpec.lean.")

    in_post_ns = False
    for line_no, raw_line in enumerate(stripped.splitlines(), 1):
        line = raw_line.strip()
        if re.match(r"^namespace\s+AuditedPostulates\b", line):
            in_post_ns = True
            continue
        if in_post_ns and re.match(r"^end\s+AuditedPostulates\b", line):
            in_post_ns = False
            continue
        if re.search(r"\baxiom\b", line):
            if not requires_postulate_linter:
                errors.append(f"Line {line_no}: `axiom` declared when requires_postulate_linter=False.")
            elif not in_post_ns:
                errors.append(f"Line {line_no}: `axiom` must be inside `namespace AuditedPostulates`.")

    if not errors:
        tc_err = _typecheck_lean_spec_in_lake(spec_source, lean_root)
        if tc_err:
            errors.append(f"LockedSpec.lean failed Lake typecheck: {tc_err}")

    return errors


def cmd_lock_lean_workspace(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    pid = args.proposal_id
    lean_root = _resolve_lean_root(args.lean_project_root)

    contract_path = run_dir / "state" / "contracts" / f"{pid}.contract.json"
    if not contract_path.exists():
        raise FileNotFoundError(f"Missing handoff contract {contract_path}. Run `decide-triage` first.")
    contract = _load_json(contract_path)

    r_idx = state.get("triage_round") or 1
    frozen_target = _load_json(run_dir / "stage1_triage" / f"round_{r_idx}_proposer.json")["frozen_phenomenon_target"]

    spec_content: Optional[str] = None
    if args.locked_spec_lean:
        spec_content = args.locked_spec_lean.resolve().read_text(encoding="utf-8")
        spec_errs = _validate_custom_locked_spec(
            spec_content,
            bool(contract["requires_postulate_linter"]),
            lean_root,
            require_surjective=not args.allow_point_params,
        )
        if spec_errs:
            _print_out({"ok": False, "status": "INVALID_LOCKED_SPEC", "errors": spec_errs})
            return 1

    stub_content: Optional[str] = (
        args.candidate_stub_lean.resolve().read_text(encoding="utf-8") if args.candidate_stub_lean else None
    )

    cand_ws = run_dir / "stage2_lean" / pid
    lock_rec = pg.initialize_locked_workspace(
        cand_ws,
        contract,
        frozen_phenomenon_target=frozen_target,
        locked_spec_content=spec_content,
        candidate_initial_content=stub_content,
    )
    actual_spec = (cand_ws / pg.LOCKED_SPEC_FILENAME).read_text(encoding="utf-8")
    lock_rec["fidelity_audit"] = pee.audit_expressive_spec_fidelity(actual_spec)
    _save_json(cand_ws / pg.LOCK_FILENAME, lock_rec)

    backup_spec = run_dir / "state" / "immutable_specs" / f"{pid}.LockedSpec.lean"
    backup_spec.write_text((cand_ws / pg.LOCKED_SPEC_FILENAME).read_text(encoding="utf-8"), encoding="utf-8")
    if comp_res.get("fidelity_manifest"):
        _save_json(
            run_dir / "state" / "immutable_specs" / f"{pid}.fidelity.json",
            {
                "obligation_sha256": comp_res.get("obligation_sha256"),
                "fidelity_manifest": comp_res["fidelity_manifest"],
            },
        )

    state["phase"] = "stage2_workspace_locked"
    _save_state(run_dir, state, f"Locked Lean 4 workspace for {pid} [spec_sha256:{lock_rec['locked_spec_file_sha256'][:12]}]")

    _print_out(
        {
            "ok": True,
            "proposal_id": pid,
            "workspace_dir": str(cand_ws),
            "locked_spec_path": str(cand_ws / pg.LOCKED_SPEC_FILENAME),
            "candidate_path": str(cand_ws / pg.CANDIDATE_FILENAME),
            "lock_record": lock_rec,
        }
    )
    return 0


# =============================================================================
# 14. DUAL-MODE STAGE 1.5 / 1.5U AUTO-COMPILER & LOCKER (`compile-and-lock-spec`)
# =============================================================================
def cmd_compile_and_lock_spec(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    atlas_dir = _resolve_atlas_dir(run_dir, args.atlas_dir, state)
    lean_root = _resolve_lean_root(args.lean_project_root)
    pid = args.proposal_id

    single_cp = run_dir / "state" / "contracts" / f"{pid}.contract.json"
    unified_cp = run_dir / "state" / "contracts" / f"{pid}.unified_contract.json"
    is_unified = unified_cp.exists() and not single_cp.exists()

    if not single_cp.exists() and not unified_cp.exists():
        raise FileNotFoundError(f"No handoff contract found for '{pid}' under {run_dir / 'state' / 'contracts'}")

    if is_unified:
        contract = _load_json(unified_cp)
        registry = pau.load_registry(atlas_dir)
        basis = _load_json(atlas_dir / pau.SUFFICIENT_BASIS_FILENAME)
        proposals = _load_json(run_dir / "stage1_unify" / "master_proposals.json")
        win_cand = next(c for c in proposals["candidates"] if c["formulation_id"] == pid)
        comp_res = hse.compile_unified_atlas_hybrid(
            registry=registry,
            basis=basis,
            winning_candidate=win_cand,
            unified_contract=contract,
            spec_mode=args.spec_mode,
            curvature_lock=args.curvature_lock,
            couple_master_postulate=not args.no_master_coupling,
        )
    else:
        contract = _load_json(single_cp)
        r_idx = state.get("triage_round") or 1
        prop_obj = _load_json(run_dir / "stage1_triage" / f"round_{r_idx}_proposer.json")
        frozen_target = prop_obj["frozen_phenomenon_target"]
        win_prop = next(p for p in prop_obj["proposals"] if p["proposal_id"] == pid)
        locked_card_p = run_dir / "stage0_raw" / lbf.LOCKED_TARGET_FILENAME
        geom = _load_json(locked_card_p).get("geometry_invariants") if locked_card_p.exists() else None
        comp_res = hse.compile_single_phenomenon_hybrid(
            proposal=win_prop,
            frozen_target=frozen_target,
            handoff_contract=contract,
            geometry_invariants=geom,
            spec_mode=args.spec_mode,
            curvature_lock=args.curvature_lock,
            equilibrium_mode=args.equilibrium_mode,
        )

    # Verify auto-compiled spec in real Lake/Mathlib before freezing; escalate on failure if mode == 'auto'
    if comp_res["compiled"]:
        tc_err = _typecheck_lean_spec_in_lake(comp_res["locked_spec_lean"], lean_root)
        if tc_err:
            if args.spec_mode == "fast":
                _print_out({"ok": False, "status": "FAST_TRACK_LAKE_TYPECHECK_FAILED", "error": tc_err})
                return 1
            comp_res = {
                "compiled": False,
                "track": "expressive_astra_required",
                "reason": f"Auto-compiled spec triggered Mathlib typecheck subtlety ({tc_err[:320]}); escalating to Astra xhigh formalizer.",
            }

    if not comp_res["compiled"]:
        exp_role = "unified_spec_formalizer" if is_unified else "spec_formalizer"
        prompt_body, _ = _render_role_prompt(
            run_dir=run_dir,
            state=state,
            atlas_dir=atlas_dir,
            role=exp_role,
            proposal_id=pid,
            lean_root=lean_root,
        )
        prompt_p = run_dir / "state" / "prompts" / f"expressive_{exp_role}_{pid}.prompt.md"
        prompt_p.write_text(prompt_body, encoding="utf-8")
        _save_state(run_dir, state, f"Stage 1.5 escalated '{pid}' to Expressive Astra `{exp_role}` ({comp_res['reason'][:120]})")
        _print_out(
            {
                "ok": True,
                "action": "DISPATCH_EXPRESSIVE_ASTRA_FORMALIZER",
                "track": comp_res["track"],
                "is_unified_multi_regime": is_unified,
                "proposal_id": pid,
                "reason": comp_res["reason"],
                "formalizer_role": exp_role,
                "formalizer_prompt_file": str(prompt_p),
            }
        )
        return 0

    cand_ws = run_dir / "stage2_lean" / pid
    if is_unified:
        lock_rec = pg.initialize_locked_unified_workspace(
            cand_ws,
            contract,
            expected_atlas_sha256=state.get("atlas_snapshot_sha256") or contract["atlas_snapshot_sha256"],
            locked_spec_content=comp_res["locked_spec_lean"],
            candidate_initial_content=comp_res["candidate_stub_lean"],
        )
        state["phase"] = "stage2_unified_workspace_locked"
    else:
        lock_rec = pg.initialize_locked_workspace(
            cand_ws,
            contract,
            frozen_phenomenon_target=frozen_target,
            locked_spec_content=comp_res["locked_spec_lean"],
            candidate_initial_content=comp_res["candidate_stub_lean"],
        )
        state["phase"] = "stage2_workspace_locked"

    backup_spec = run_dir / "state" / "immutable_specs" / f"{pid}.LockedSpec.lean"
    backup_spec.write_text((cand_ws / pg.LOCKED_SPEC_FILENAME).read_text(encoding="utf-8"), encoding="utf-8")
    if comp_res.get("fidelity_manifest"):
        _save_json(
            run_dir / "state" / "immutable_specs" / f"{pid}.fidelity.json",
            {
                "obligation_sha256": comp_res.get("obligation_sha256"),
                "fidelity_manifest": comp_res["fidelity_manifest"],
            },
        )

    # Pre-export Attempt 1 Prover prompt (already enriched with c6/c7/lemmas!)
    prover_role = "unified_lean_prover" if is_unified else "lean_prover"
    prover_body, _ = _render_role_prompt(
        run_dir=run_dir,
        state=state,
        atlas_dir=atlas_dir,
        role=prover_role,
        proposal_id=pid,
        attempt=1,
        lean_root=lean_root,
    )
    prover_prompt_p = run_dir / "state" / "prompts" / f"{prover_role}_{pid}_a1.prompt.md"
    prover_prompt_p.write_text(prover_body, encoding="utf-8")

    _save_state(
        run_dir,
        state,
        f"0-Token Fast-Track compiled & locked `{pid}` ({'unified' if is_unified else 'single'}, "
        f"sha256:{lock_rec['locked_spec_file_sha256'][:12]})",
    )
    _print_out(
        {
            "ok": True,
            "action": "LOCKED_READY_FOR_PROVER",
            "track": comp_res["track"],
            "is_unified_multi_regime": is_unified,
            "obligation_sha256": comp_res.get("obligation_sha256"),
            "fidelity_manifest": comp_res.get("fidelity_manifest"),
            "coupled_full_domain_regimes": comp_res.get("coupled_full_domain_regimes"),
            "proposal_id": pid,
            "workspace_dir": str(cand_ws),
            "locked_spec_path": str(cand_ws / pg.LOCKED_SPEC_FILENAME),
            "candidate_path": str(cand_ws / pg.CANDIDATE_FILENAME),
            "prover_role": prover_role,
            "prover_attempt1_prompt_file": str(prover_prompt_p),
            "lock_record": lock_rec,
        }
    )
    return 0


# =============================================================================
# 15-18. STAGE 2 AUDIT, RSI REFLECTION, `SciDiscovery` LIBRARY COMMIT & UNSEAL
# =============================================================================
def _unseal_vault_if_present(run_dir: Path, state: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    vault_dir = VAULT_ROOT / state["vault_id"]
    unsealed_summary: Dict[str, Any] = {}

    vault_ledger = vault_dir / "provenance_ledger.json"
    if vault_ledger.exists():
        ledger = _load_json(vault_ledger)
        _save_json(run_dir / "stage0_raw" / "provenance_ledger.unsealed.json", ledger)
        unsealed_summary["stage0_provenance_ledger"] = ledger

    hybrid_prov = vault_dir / "hybrid_motif_provenance.json"
    if hybrid_prov.exists():
        hp = _load_json(hybrid_prov)
        _save_json(run_dir / "stage1_unify" / "hybrid_motif_provenance.unsealed.json", hp)
        unsealed_summary["hybrid_motif_provenance"] = hp

    if unsealed_summary:
        state["provenance_unsealed"] = True
        return unsealed_summary
    return None


def cmd_audit_lean(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    pid = args.proposal_id
    gear = dgp.normalize_gear(getattr(args, "gear", "explore"))
    lean_root = _resolve_lean_root(args.lean_project_root)

    single_contract_p = run_dir / "state" / "contracts" / f"{pid}.contract.json"
    unified_contract_p = run_dir / "state" / "contracts" / f"{pid}.unified_contract.json"
    is_unified = unified_contract_p.exists() and not single_contract_p.exists()

    if is_unified:
        contract = _load_json(unified_contract_p)
        expected_sha = contract["atlas_snapshot_sha256"]
    elif single_contract_p.exists():
        contract = _load_json(single_contract_p)
        expected_sha = contract["observable_spec_sha256"]
    else:
        raise FileNotFoundError(f"No single or unified contract found for '{pid}' in {run_dir / 'state' / 'contracts'}.")

    cand_ws = run_dir / "stage2_lean" / pid
    spec_file = cand_ws / pg.LOCKED_SPEC_FILENAME
    cand_file = cand_ws / pg.CANDIDATE_FILENAME
    cur_spec_src = spec_file.read_text(encoding="utf-8") if spec_file.exists() else ""
    cur_cand_src = cand_file.read_text(encoding="utf-8") if cand_file.exists() else ""

    report = pg.audit_candidate_proof(
        cand_ws,
        expected_observable_sha256=expected_sha,
        timeout_sec=args.timeout,
        lean_project_root=lean_root,
        clean_rebuild=(gear == "strict-release"),
    )

    if report["status"] == "LOCK_TAMPERED":
        backup_spec = run_dir / "state" / "immutable_specs" / f"{pid}.LockedSpec.lean"
        locked_spec_path = cand_ws / pg.LOCKED_SPEC_FILENAME
        if backup_spec.exists():
            if locked_spec_path.exists():
                os.chmod(locked_spec_path, stat.S_IRUSR | stat.S_IWUSR)
            locked_spec_path.write_text(backup_spec.read_text(encoding="utf-8"), encoding="utf-8")
            os.chmod(locked_spec_path, 0o444)

    # Parse structured `⊢` goal states, Two-Strike Stuck-Goal check (`P1-04`), & idempotent RSI outcome
    rsi_att_p = cand_ws / f"rsi_attempt_{args.attempt}.json"
    retrieved_ids: List[str] = _load_json(rsi_att_p).get("retrieved_ids", []) if rsi_att_p.exists() else []
    quarantined_rules: List[str] = []
    rsi_learned: List[str] = []
    parsed_diags_dicts: List[Dict[str, Any]] = []
    failure_classification: Optional[Dict[str, Any]] = None
    prev_fps: List[str] = list((state.get("goal_fingerprints") or {}).get(pid, []))

    if not report["passed"]:
        (cand_ws / f"candidate_failed_attempt_{args.attempt}.lean").write_text(cur_cand_src, encoding="utf-8")
        raw_err_text = "\n".join(report.get("errors", []))
        parsed_diags = slh.parse_lean_compiler_diagnostics(raw_err_text)
        parsed_diags_dicts = [dataclasses.asdict(d) for d in parsed_diags]
        failure_classification = dgp.classify_and_fingerprint_attempt_failure(
            locked_spec_sha256=dgp.sha256_text(cur_spec_src),
            gatekeeper_report=report,
            parsed_diagnostics=parsed_diags_dicts,
            previous_fingerprints=prev_fps,
        )
        if failure_classification["failure_kind"] == "unsolved_proof_goal":
            state.setdefault("goal_fingerprints", {}).setdefault(pid, []).append(
                failure_classification["goal_fingerprint"]
            )

    attempt_key = f"{run_dir.name}::{pid}::a{args.attempt}::{dgp.sha256_text(cur_cand_src)[:16]}"
    is_infra_fault = bool(
        failure_classification and failure_classification.get("failure_kind") == "infrastructure_fault"
    )
    tcb_manifest_sha = dgp.sha256_canonical(h2.compute_tcb_manifest(ENGINE_DIR))

    with _exclusive_rsi_lock() as rsi:
        if retrieved_ids:
            quarantined_rules = rsi.record_retrieval_outcome(
                retrieved_ids,
                passed=bool(report["passed"]),
                attempt_key=attempt_key,
                is_infrastructure_fault=is_infra_fault,
            )
        if report["passed"] and args.attempt > 1:
            prev_failed_src_p = cand_ws / f"candidate_failed_attempt_{args.attempt - 1}.lean"
            prev_audit_p = cand_ws / f"audit_attempt_{args.attempt - 1}.json"
            if prev_failed_src_p.exists() and prev_audit_p.exists():
                prev_diags = _load_json(prev_audit_p).get("parsed_diagnostics", [])
                if prev_diags:
                    rsi_learned = rsi.reflect_on_lean_repair(
                        failed_source=prev_failed_src_p.read_text(encoding="utf-8"),
                        failed_diagnostics=prev_diags,
                        passing_source=cur_cand_src,
                    )

    if report["passed"]:
        directive = None
    elif report["status"] == "TYPECHECK_FAILED" and parsed_diags_dicts:
        d_lines = [
            f"Attempt {args.attempt}/{args.max_attempts} failed Lean kernel typecheck ({len(parsed_diags_dicts)} error(s)):"
        ]
        for d in parsed_diags_dicts[:4]:
            d_lines.append(f"  * Line {d['line']}:{d['column']} [{d['category']}]: {d['headline']}")
            if d.get("goal_state"):
                d_lines.append("    Goal state:\n      " + "\n      ".join(d["goal_state"].splitlines()[-6:]))
        if failure_classification and failure_classification.get("strategy_switch_directive"):
            d_lines.append("\n" + failure_classification["strategy_switch_directive"])
        directive = "\n".join(d_lines)[:3600]
    else:
        directive = so.superagent_distill_lean_failure(report, args.attempt, args.max_attempts)
        if failure_classification and failure_classification.get("strategy_switch_directive"):
            directive = f"{directive}\n\n{failure_classification['strategy_switch_directive']}"[:3600]

    fid_p = run_dir / "state" / "immutable_specs" / f"{pid}.fidelity.json"
    fid_manifest = (
        _load_json(fid_p).get("fidelity_manifest")
        if fid_p.exists()
        else {
            "fidelity_status": "full",
            "linked_regimes": len(contract["verified_regime_obligations"]) if is_unified else 1,
            "required_regimes": len(contract["verified_regime_obligations"]) if is_unified else 1,
            "pending_regimes": [],
            "requires_second_reviewer_signoff": not fid_p.exists(),
        }
    )

    proof_receipt: Optional[Dict[str, Any]] = None
    if report["passed"]:
        proof_receipt = dgp.issue_proof_receipt(
            proposal_id=pid,
            is_unified_multi_regime=is_unified,
            locked_spec_source=cur_spec_src,
            candidate_source=cur_cand_src,
            observable_or_atlas_sha256=expected_sha,
            gatekeeper_report=report,
            tcb_manifest_sha256=tcb_manifest_sha,
            fidelity_manifest=fid_manifest,
            second_reviewer_signed=bool(getattr(args, "second_reviewer_signed", False)),
            receipt_store_dir=run_dir / "state" / "proof_receipts",
        )
        state.setdefault("proof_receipts", {})[pid] = proof_receipt["receipt_id"]

    claim_rec = dgp.derive_scientific_claim_record(
        claim_id=f"claim_{pid}",
        gear=gear,
        formal_passed=bool(report["passed"]),
        receipt_id=proof_receipt["receipt_id"] if proof_receipt else None,
        used_physical_postulates=report.get("used_physical_postulates", []),
        fidelity_manifest=fid_manifest,
    )

    report["attempt"] = args.attempt
    report["gear"] = gear
    report["is_unified_multi_regime"] = is_unified
    report["parsed_diagnostics"] = parsed_diags_dicts
    report["failure_classification"] = failure_classification
    report["distilled_repair_directive"] = directive
    report["rsi_quarantined_rules"] = quarantined_rules
    report["rsi_learned_entries"] = rsi_learned
    report["proof_receipt_id"] = proof_receipt["receipt_id"] if proof_receipt else None
    report["claim_record"] = claim_rec
    _save_json(cand_ws / f"audit_attempt_{args.attempt}.json", report)

    winning_prov: Optional[Any] = None
    atlas_cluster_prov: Optional[Dict[str, Any]] = None
    if report["passed"]:
        if pid not in state.get("verified_proposals", []):
            state.setdefault("verified_proposals", []).append(pid)
        state["phase"] = "passed_verified"
        unsealed = _unseal_vault_if_present(run_dir, state)
        if unsealed and "stage0_provenance_ledger" in unsealed:
            ledger = unsealed["stage0_provenance_ledger"]
            winning_prov = next(
                (e for e in ledger.get("entries", []) if e["anonymized_proposal_id"] == pid),
                None,
            )
        elif unsealed and "hybrid_motif_provenance" in unsealed:
            winning_prov = unsealed["hybrid_motif_provenance"]

        if is_unified:
            atlas_dir = _resolve_atlas_dir(run_dir, None, state)
            prov_p = atlas_dir / pau.ATLAS_PROVENANCE_FILENAME
            if prov_p.exists():
                full_prov = _load_json(prov_p)
                atlas_cluster_prov = {
                    ob["cluster_id"]: full_prov.get(ob["cluster_id"], [])
                    for ob in contract["verified_regime_obligations"]
                }

    _save_state(
        run_dir,
        state,
        f"Audited {'unified' if is_unified else 'single'} {pid} (attempt {args.attempt}) -> {report['status']}"
        + (f" [RSI learned: {rsi_learned}]" if rsi_learned else ""),
    )

    audit_envelope = dgp.build_audit_result(
        command="audit-lean",
        gear=gear,
        required_checks=["lock_intact", "static_exploit_free", "lean_kernel_typecheck", "axioms_complete_and_permitted"],
        observed_checks={
            "lock_intact": report["status"] != "LOCK_TAMPERED",
            "static_exploit_free": report["status"] != "STATIC_EXPLOIT_BLOCKED",
            "lean_kernel_typecheck": report["status"] != "TYPECHECK_FAILED",
            "axioms_complete_and_permitted": bool(report["passed"]),
        },
        failure_codes=[] if report["passed"] else [report["status"]],
        evidence_refs={"receipt_id": proof_receipt["receipt_id"]} if proof_receipt else {},
        summary=claim_rec["allowed_claim_zh"],
    )

    _print_out(
        {
            "ok": bool(report["passed"]),
            "gear": gear,
            "audit_result": audit_envelope,
            "proposal_id": pid,
            "is_unified_multi_regime": is_unified,
            "attempt": args.attempt,
            "proof_receipt": proof_receipt,
            "claim_record": claim_rec,
            "rsi_learned_entries": rsi_learned,
            "rsi_quarantined_rules": quarantined_rules,
            "report": report,
            "winning_provenance": winning_prov,
            "atlas_cluster_provenance": atlas_cluster_prov,
        }
    )
    return 0 if report["passed"] else 1


def cmd_commit_theory(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    pid = args.proposal_id
    theory_name = args.theory_name
    gear = dgp.normalize_gear(getattr(args, "gear", "explore"))

    cand_ws = run_dir / "stage2_lean" / pid
    spec_src = (cand_ws / pg.LOCKED_SPEC_FILENAME).read_text(encoding="utf-8")
    cand_src = (cand_ws / pg.CANDIDATE_FILENAME).read_text(encoding="utf-8")

    receipt_ptr = run_dir / "state" / "proof_receipts" / f"{pid}.latest_receipt.json"
    receipt_obj = _load_json(receipt_ptr) if receipt_ptr.exists() else None
    tcb_manifest_sha = dgp.sha256_canonical(h2.compute_tcb_manifest(ENGINE_DIR))

    receipt_check = dgp.verify_proof_receipt_for_commit(
        receipt=receipt_obj,
        live_locked_spec_source=spec_src,
        live_candidate_source=cand_src,
        expected_tcb_manifest_sha256=tcb_manifest_sha,
        gear=gear,
    )

    if not receipt_check["valid"]:
        # `P0-04`: `--force` can ONLY export a draft file, NEVER smuggle unverified/modified bytes into `SciDiscovery/Theories/`!
        if args.force and gear != "strict-release":
            draft_dir = run_dir / "stage2_lean" / "draft_exports"
            draft_dir.mkdir(parents=True, exist_ok=True)
            draft_p = draft_dir / f"{theory_name}.draft.lean"
            draft_p.write_text(f"-- UNVERIFIED DRAFT EXPORT ({receipt_check['reason']})\n\n{spec_src}\n\n{cand_src}\n", encoding="utf-8")
            _print_out(
                {
                    "ok": False,
                    "draft_exported": True,
                    "draft_file_path": str(draft_p),
                    "receipt_verification": receipt_check,
                    "error": f"Formal library commit blocked ({receipt_check['failure_codes']}); `--force` exported draft only.",
                }
            )
            return 1
        _print_out(
            {
                "ok": False,
                "gear": gear,
                "receipt_verification": receipt_check,
                "error": receipt_check["reason"],
            }
        )
        return 1

    unified_cp = run_dir / "state" / "contracts" / f"{pid}.unified_contract.json"
    single_cp = run_dir / "state" / "contracts" / f"{pid}.contract.json"
    is_unified = unified_cp.exists() and not single_cp.exists()
    num_regimes = len(_load_json(unified_cp)["verified_regime_obligations"]) if is_unified else 0

    lean_ws = (args.lean_workspace.resolve() if args.lean_workspace else SCIDISCOVERY_LEAN_WORKSPACE.resolve())

    # `P1-03-4`: Execute heavy `lake build` under dedicated library lock OUTSIDE `_exclusive_rsi_lock`!
    with _exclusive_library_commit_lock(lean_ws):
        harness = slh.ScientificLean4Harness(
            lean_workspace_dir=lean_ws,
            runs_root_dir=run_dir / "stage2_lean",
            rsi_tree_dir=h2.DEFAULT_RSI_TREE_DIR,
            timeout_sec=args.timeout,
        )
        ok_commit, theory_path, build_log = harness.atomic_commit_verified_theory(
            theory_module_name=theory_name,
            locked_spec_source=spec_src,
            candidate_source=cand_src,
            is_unified_multi_regime=is_unified,
            num_regimes=num_regimes,
        )

    idempotent_hit = "IDEMPOTENT_ALREADY_COMMITTED" in build_log
    indexed = 0
    if ok_commit and not idempotent_hit:
        with _exclusive_rsi_lock() as rsi:
            indexed = rsi.index_committed_theory_lemmas(theory_name, theory_path)

    if ok_commit:
        if theory_name not in state.setdefault("committed_theories", []):
            state["committed_theories"].append(theory_name)
        _save_state(
            run_dir,
            state,
            f"Committed `{theory_name}` to SciDiscovery library [receipt:{receipt_check['receipt_id']}] "
            f"({'idempotent' if idempotent_hit else f'{indexed} lemmas indexed'})",
        )

    _print_out(
        {
            "ok": ok_commit,
            "gear": gear,
            "idempotent_existing_publication": idempotent_hit,
            "receipt_id": receipt_check.get("receipt_id"),
            "fidelity_status": receipt_check.get("fidelity_status"),
            "proposal_id": pid,
            "theory_module_name": theory_name if ok_commit else None,
            "theory_file_path": str(theory_path) if ok_commit else None,
            "indexed_lemmas_count": indexed,
            "regression_build_log_tail": build_log[-1000:],
        }
    )
    return 0 if ok_commit else 1


def cmd_rsi_status(args: argparse.Namespace) -> int:
    with _exclusive_rsi_lock() as rsi:
        sizes = rsi.validate_tree()
        c3_data = _load_json(rsi.c3_path)
        c5_data = _load_json(rsi.c5_path)
        c6_data = _load_json(rsi.c6_manifest_path)
        lemmas = _load_json(rsi.lemma_index_path).get("lemmas", [])
        tcb_hashes = h2.compute_tcb_manifest(ENGINE_DIR)

    c3_rules = c3_data.get("rules", [])
    c6_skills = c6_data.get("skills", [])
    _print_out(
        {
            "ok": True,
            "engine_version": ENGINE_VERSION,
            "tcb_integrity": "VERIFIED_IMMUTABLE_SHA256",
            "tcb_files_locked": len(tcb_hashes),
            "tree_byte_usage": sizes,
            "c3_core_pitfalls": {
                "active": [r["rule_id"] for r in c3_rules if not r.get("quarantined", False)],
                "quarantined": [r["rule_id"] for r in c3_rules if r.get("quarantined", False)],
                "rules": c3_rules,
            },
            "c5_stage0_strategies": c5_data.get("strategies", []),
            "c6_motif_skills": c6_skills,
            "indexed_reusable_lemmas": lemmas,
            "scidiscovery_committed_theories": _list_committed_theories(),
        }
    )
    return 0


def cmd_unseal_provenance(args: argparse.Namespace) -> int:
    run_dir: Path = args.run_dir.resolve()
    state = _load_state(run_dir)
    triage_done = state.get("triage_decision_action") in ("PROMOTE_TO_LEAN4", "ABORT_BUDGET_GUARD")
    unify_done = state.get("unification_action") in ("PROMOTE_UNIFIED_THEORY_TO_LEAN4", "INSUFFICIENT_COVERAGE_REVISE")
    if not args.force and not (triage_done or unify_done):
        _print_out(
            {
                "ok": False,
                "error": "Double-blind guard: cannot unseal provenance before Stage 1 / MDL Decision Gate finishes (pass --force only on explicit user command).",
            }
        )
        return 1

    unsealed = _unseal_vault_if_present(run_dir, state)
    _save_state(run_dir, state, "Unsealed cross-disciplinary provenance vault")
    _print_out({"ok": unsealed is not None, "unsealed": unsealed})
    return 0 if unsealed is not None else 1


# =============================================================================
# 18A. STAGE 0.0 PRE-SEED CHAOTIC EXPERIMENTAL DATA CURATOR & H/O WINDOW EXTRACTOR
# =============================================================================
def cmd_curate_raw_data(args: argparse.Namespace) -> int:
    """Deterministic Stage 0.0 curation of chaotic experimental files & H/O effective-window extraction."""
    input_paths = [p.resolve() for p in args.input]
    for p in input_paths:
        if not p.exists():
            _print_out({"ok": False, "error": f"Raw experimental file not found: {p}"})
            return 1

    out_dir = (
        args.out_dir.resolve()
        if args.out_dir is not None
        else ((args.run_dir.resolve() / "stage_pre_data") if args.run_dir is not None else (Path.cwd() / "stage_pre_data"))
    )
    out_dir.mkdir(parents=True, exist_ok=True)

    rep = edc.curate_experimental_dataset(
        input_paths=input_paths,
        x_col=args.x_col,
        y_col=args.y_col,
        sigma_col=args.sigma_col,
        sweep_branch=args.sweep_branch,
        snr_floor_threshold=args.snr_floor,
        max_representative_points=args.max_points,
    )

    plan_md_path = out_dir / "00-实验数据预整编方案.md"
    dataset_json_path = out_dir / "curated_empirical_dataset.json"
    ledger_json_path = out_dir / "discarded_points_ledger.json"
    report_json_path = out_dir / "curation_report.json"

    plan_md_path.write_text(rep["markdown_plan"], encoding="utf-8")
    _save_json(dataset_json_path, rep["curated_empirical_dataset"])
    _save_json(ledger_json_path, rep["discarded_points_ledger"])
    clean_rep = {k: v for k, v in rep.items() if k not in ("markdown_plan", "discarded_points_ledger")}
    _save_json(report_json_path, clean_rep)

    if args.run_dir is not None and _state_path(args.run_dir.resolve()).exists():
        rd = args.run_dir.resolve()
        st = _load_state(rd)
        st["pre_seed_curation"] = {
            "plan_markdown": str(plan_md_path),
            "curated_dataset_json": str(dataset_json_path),
            "curation_report_json": str(report_json_path),
            "effective_physical_window": rep["effective_physical_window"],
            "recommended_equilibrium_mode": rep["hysteresis_diagnosis"]["recommended_equilibrium_mode"],
        }
        _save_state(
            rd,
            st,
            f"Completed Stage 0.0 pre-seed experimental data curation -> window={rep['effective_physical_window']['x_effective_physical_range']}",
        )

    _print_out(
        {
            "ok": True,
            "engine_version": ENGINE_VERSION,
            "out_dir": str(out_dir),
            "plan_markdown_path": str(plan_md_path),
            "curated_dataset_path": str(dataset_json_path),
            "discarded_ledger_path": str(ledger_json_path),
            "curation_report_path": str(report_json_path),
            "selected_roles": rep["selected_roles"],
            "row_accounting": rep["row_accounting"],
            "effective_physical_window": rep["effective_physical_window"],
            "hysteresis_diagnosis": rep["hysteresis_diagnosis"],
            "preliminary_invariants_diagnosis": rep["preliminary_invariants_diagnosis"],
            "curation_warnings_for_physicist": rep["curation_warnings_for_physicist"],
        }
    )
    return 0


# =============================================================================
# 18B. v2.5.0-PHYSICS EPISTEMIC AUDIT & CRUCIAL-EXPERIMENT COMPILER
# =============================================================================
def cmd_physics_audit(args: argparse.Namespace) -> int:
    """Deterministic v2.5 physics audit: (P,T,SO(d),U(1),Onsager) symmetry, BIC/Laplace/Fisher & spec fidelity."""
    import sympy as sp

    result: Dict[str, Any] = {"ok": True, "engine_version": ENGINE_VERSION}

    if args.locked_spec_lean is not None:
        spec_src = args.locked_spec_lean.resolve().read_text(encoding="utf-8")
        fid_audit = pee.audit_expressive_spec_fidelity(spec_src, args.paradigm)
        result["spec_fidelity_audit"] = fid_audit
        if not fid_audit["valid_surjective_lock"]:
            result["ok"] = False

    if args.proposal_json is not None:
        prop = _extract_json_object(args.proposal_json.resolve().read_text(encoding="utf-8"))
        metas = prop.get("state_and_parameters") or prop.get("universal_symbols") or []
        sym_map = {m["symbol"]: lbf._build_sympy_symbol(m["symbol"], m["domain_bounds"]) for m in metas}
        posts_raw = prop.get("structural_postulates") or prop.get("master_postulates") or []
        parsed_posts = [
            (tg._parse_expr(p["sympy_lhs"], sym_map), p["relation"], tg._parse_expr(p["sympy_rhs"], sym_map))
            for p in posts_raw
        ]
        indep = args.independent_var or next((m["symbol"] for m in metas if m.get("role") == "independent"), None)
        obs = args.observable_var or next((m["symbol"] for m in metas if m.get("role") == "observable"), None)
        solved_obs = None
        if indep and obs and indep in sym_map and obs in sym_map:
            st_syms = [
                sym_map[m["symbol"]]
                for m in metas
                if m.get("role") == "state_variable" and m["symbol"] not in (indep, obs)
            ]
            w_map = {w["symbol"]: float(w["value"]) for w in prop.get("non_vacuity_witness", [])}
            for m in metas:
                w_map.setdefault(m["symbol"], 1.0)
            solved_obs = lbf.solve_observable_role_safe(sym_map[obs], st_syms, parsed_posts, w_map, sym_map)

        dissipative = prop.get("structural_class") in ("ode_or_kinetic_steady_state", "stochastic_or_master_equation")
        sym_rep = pee.verify_postulates_symmetry(
            parsed_posts,
            metas,
            sym_map,
            dissipative_sector=dissipative,
            solved_observable=solved_obs,
            observable_symbol=obs,
        )
        result["symmetry_audit"] = sym_rep
        if not sym_rep["symmetry_ok"]:
            result["ok"] = False

        if args.dataset_json is not None and solved_obs is not None and indep in sym_map:
            dataset = _extract_json_object(args.dataset_json.resolve().read_text(encoding="utf-8"))
            if isinstance(dataset, dict):
                dataset = dataset.get("empirical_dataset") or dataset.get("curated_empirical_dataset") or dataset
            q_rep = pee.evaluate_quantitative_likelihood_and_fisher(
                solved_observable=solved_obs,
                ctrl_sym=sym_map[indep],
                param_metas=[m for m in metas if m.get("role") == "fixed_parameter"],
                sym_map=sym_map,
                dataset=dataset,
            )
            result["quantitative_likelihood_and_fisher"] = q_rep
            if q_rep.get("evaluated") and not q_rep.get("quantitatively_consistent", True):
                result["ok"] = False

    _print_out(result)
    return 0 if result["ok"] else 1


def cmd_compile_crucial_experiment(args: argparse.Namespace) -> int:
    """Compiles & kernel-verifies a formal Lean 4 Crucial-Experiment Separation Theorem between two rival theories."""
    lean_root = _resolve_lean_root(args.lean_project_root)

    if args.proposal_a_json and args.proposal_b_json:
        prop_a = _extract_json_object(args.proposal_a_json.resolve().read_text(encoding="utf-8"))
        prop_b = _extract_json_object(args.proposal_b_json.resolve().read_text(encoding="utf-8"))
        indep = args.independent_var
        obs = args.observable_var
        if not indep or not obs:
            raise ValueError("Pass --independent-var and --observable-var when using standalone proposal JSONs.")
        out_dir = args.out_dir.resolve() if args.out_dir else Path.cwd() / "crucial_experiment"
    else:
        if not args.run_dir or not args.proposal_a or not args.proposal_b:
            raise ValueError("Provide either (--run-dir + --proposal-a + --proposal-b) or (--proposal-a-json + --proposal-b-json).")
        run_dir = args.run_dir.resolve()
        state = _load_state(run_dir)
        r_idx = state.get("triage_round") or 1
        triage_p = run_dir / "stage1_triage" / f"round_{r_idx}_proposer.json"
        if not triage_p.exists():
            raise FileNotFoundError(f"Triage proposals file not found at {triage_p}.")
        p_obj = _load_json(triage_p)
        ft = p_obj["frozen_phenomenon_target"]
        indep = args.independent_var or ft["independent_variable"]
        obs = args.observable_var or ft["observable_symbol"]
        by_id = {p["proposal_id"]: p for p in p_obj["proposals"]}
        if args.proposal_a not in by_id or args.proposal_b not in by_id:
            raise KeyError(f"Proposals must be in {sorted(by_id.keys())}.")
        prop_a = by_id[args.proposal_a]
        prop_b = by_id[args.proposal_b]
        out_dir = (
            args.out_dir.resolve()
            if args.out_dir
            else (run_dir / "stage2_lean" / f"crucial_{args.proposal_a}_vs_{args.proposal_b}")
        )

    gear = dgp.normalize_gear(getattr(args, "gear", "explore"))
    symbolic_only = bool(getattr(args, "symbolic_only", False))
    reach_range: Optional[Tuple[float, float]] = None
    if getattr(args, "reachable_min", None) is not None and getattr(args, "reachable_max", None) is not None:
        reach_range = (float(args.reachable_min), float(args.reachable_max))

    rep = pee.discover_and_compile_crucial_experiment(
        proposal_a=prop_a,
        proposal_b=prop_b,
        indep_name=indep,
        obs_name=obs,
        out_dir=out_dir,
        lean_project_root=lean_root,
        symbolic_only=symbolic_only,
        reachable_lambda_range=reach_range,
        forbidden_lambdas=getattr(args, "forbid_lambda", None) or [],
        relative_obs_noise=float(getattr(args, "rel_obs_noise", 0.0) or 0.0),
        plateau_calibration_rel_error=float(getattr(args, "plateau_cal_error", 0.0) or 0.0),
        half_point_calibration_rel_error=float(getattr(args, "half_cal_error", 0.0) or 0.0),
        n_replicates=int(getattr(args, "n_replicates", 1) or 1),
        max_measurement_cost=getattr(args, "max_cost", None),
    )
    req_checks = ["symbolic_separation"] if symbolic_only else ["symbolic_separation", "lean_kernel_verified"]
    audit_env = dgp.build_audit_result(
        command="compile-crucial-experiment",
        gear=gear,
        required_checks=req_checks,
        observed_checks={
            "symbolic_separation": bool(rep.get("separated")),
            "lean_kernel_verified": bool(rep.get("lean_kernel_verified")),
            "measurement_feasible": bool(rep.get("measurement_feasible", True)),
        },
        failure_codes=(
            []
            if (symbolic_only and rep.get("separated")) or (not symbolic_only and rep.get("separated") and rep.get("lean_kernel_verified"))
            else ([rep.get("kernel_failure_reason")] if rep.get("kernel_failure_reason") else ["SEPARATION_NOT_FOUND"])
        ),
        evidence_refs={"lean_file": rep["lean_file"]} if rep.get("lean_file") else {},
        summary=(
            "Symbolic separation point located (--symbolic-only mode; no formal Lean certificate issued)."
            if symbolic_only and rep.get("separated")
            else (
                "Crucial experiment separation theorem kernel-verified in Lean 4."
                if rep.get("lean_kernel_verified")
                else f"Crucial experiment kernel proof unverified ({rep.get('kernel_failure_reason')})."
            )
        ),
    )
    rep["gear"] = gear
    rep["symbolic_only_mode"] = symbolic_only
    rep["audit_result"] = audit_env

    if args.run_dir and _state_path(args.run_dir.resolve()).exists():
        rd = args.run_dir.resolve()
        st = _load_state(rd)
        _save_state(
            rd,
            st,
            f"Crucial-Experiment Separation ({rep.get('mechanism_a_id')} vs {rep.get('mechanism_b_id')}) -> "
            f"separated={rep.get('separated')}, kernel_verified={rep.get('lean_kernel_verified')}, ok={audit_env['ok']}",
        )
    _print_out(rep)
    if not rep.get("separated"):
        return 2
    if not symbolic_only and not rep.get("lean_kernel_verified"):
        return 3
    return 0


def cmd_claim_audit(args: argparse.Namespace) -> int:
    """Dual-Gear Claim & Report Wording Audit (`P0-02` & `P0-06`)."""
    gear = dgp.normalize_gear(args.gear)
    qfit = _load_json(args.fit_json.resolve()) if args.fit_json else None
    fid = _load_json(args.fidelity_json.resolve()) if args.fidelity_json else None
    claim = dgp.derive_scientific_claim_record(
        claim_id=args.claim_id,
        gear=gear,
        formal_passed=args.formal_passed,
        receipt_id=args.receipt_id,
        fidelity_manifest=fid,
        quantitative_fit=qfit,
        novelty_query_logged=args.novelty_logged,
        novelty_zero_hits=args.novelty_zero_hits,
    )
    prose_audit = None
    if args.report_md and args.report_md.exists():
        prose_audit = dgp.audit_prose_against_claim(args.report_md.read_text(encoding="utf-8"), claim)
    ok = True if prose_audit is None else bool(prose_audit["ok"])
    _print_out({"ok": ok, "gear": gear, "claim": claim, "prose_audit": prose_audit})
    return 0 if ok else 1


def cmd_impact_check(args: argparse.Namespace) -> int:
    """Typed Dependency DAG Impact Checker (`P2-02`)."""
    prev_s = _load_json(args.prev_snapshot_json.resolve())
    curr_s = _load_json(args.curr_snapshot_json.resolve())
    imp = dgp.compute_dependency_impact(prev_s, curr_s)
    _print_out({"ok": True, **imp})
    return 0


def cmd_compile_derivation_guide(args: argparse.Namespace) -> int:
    """Compiles a Zero-Skip Bilingual (ZH + EN) Expandable Derivation Lecture Guide from a Proposal and/or Lean 4 proof."""
    if not args.lean_file and not args.proposal_json:
        _print_out({"ok": False, "error": "Provide at least one of --lean-file or --proposal-json."})
        return 1

    merged_theorems: List[Dict[str, Any]] = []
    defs_map: Dict[str, str] = {}
    gov_eq = ""
    title_zh = "零跳步中英双语可展开演算讲义"
    title_en = "Zero-Skip Bilingual Expandable Derivation Lecture Notes"
    clarity: Dict[str, Any] = {}

    if args.proposal_json is not None:
        prop = _extract_json_object(args.proposal_json.resolve().read_text(encoding="utf-8"))
        m_guide = dpc.compile_mechanism_bilingual_lecture(prop, args.independent_var, args.observable_var)
        merged_theorems.extend(m_guide["theorems"])
        gov_eq = m_guide.get("governing_equation", "")
        title_zh = m_guide["title_zh"]
        title_en = m_guide["title_en"]

    if args.lean_file is not None:
        lf = args.lean_file.resolve()
        l_guide = dpc.decompile_lean4_to_bilingual_lecture(lf.read_text(encoding="utf-8"), lf.name)
        merged_theorems.extend(l_guide["theorems"])
        defs_map.update(l_guide.get("definitions") or {})
        clarity = l_guide.get("clarity_audit") or {}
        if args.proposal_json is None:
            title_zh = l_guide["title_zh"]
            title_en = l_guide["title_en"]

    guide: Dict[str, Any] = {
        "ok": True,
        "kind": "combined_bilingual_lecture",
        "title_zh": title_zh,
        "title_en": title_en,
        "governing_equation": gov_eq,
        "definitions": defs_map,
        "clarity_audit": clarity,
        "theorems": merged_theorems,
    }
    md_bi = dpc.render_bilingual_lecture_markdown(guide, lang="bilingual")
    md_zh = dpc.render_bilingual_lecture_markdown(guide, lang="zh")
    md_en = dpc.render_bilingual_lecture_markdown(guide, lang="en")
    selected_md = md_bi if args.lang == "bilingual" else (md_zh if args.lang == "zh" else md_en)

    out_md_path: Optional[Path] = args.out_md.resolve() if args.out_md else None
    if out_md_path is None and args.run_dir is not None:
        out_md_path = args.run_dir.resolve() / "01-中英双语可展开演算讲义.md"
    if out_md_path is not None:
        out_md_path.parent.mkdir(parents=True, exist_ok=True)
        out_md_path.write_text(selected_md, encoding="utf-8")

    if args.out_json is not None:
        _save_json(
            args.out_json.resolve(),
            {**guide, "markdown_bilingual": md_bi, "markdown_zh": md_zh, "markdown_en": md_en},
        )

    _print_out(
        {
            "ok": True,
            "engine_version": ENGINE_VERSION,
            "lang": args.lang,
            "theorems_decompiled": len(merged_theorems),
            "total_steps": sum(len(t.get("backbone_steps", [])) for t in merged_theorems),
            "clarity_audit": clarity,
            "out_markdown": str(out_md_path) if out_md_path else None,
            "out_json": str(args.out_json.resolve()) if args.out_json else None,
            "preview_markdown": selected_md[:2400],
        }
    )
    return 0


# =============================================================================
# 18b. STAGE -1 RESEARCH PROBLEM COMPASS (Experimental Physics & Life Sciences)
# =============================================================================
def cmd_compass_probe(args: argparse.Namespace) -> int:
    """Stage -1A: Probe multi-database academic landscape (PubMed/EuropePMC/bioRxiv/arXiv/OpenAlex) & export Compass Architect prompt."""
    out_dir = (
        args.out_dir.resolve()
        if args.out_dir
        else ((args.run_dir.resolve() / "stage_compass") if args.run_dir else (PROJECT_ROOT / "discovery_runs" / "compass_latest" / "stage_compass"))
    )
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.demo_pack:
        portfolio = rpc.get_builtin_compass_demo(args.demo_pack)
        port_path = out_dir / "compass_portfolio.audited.json"
        md_path = out_dir / "00-课题探索与重要问题罗盘报告.md"
        _save_json(port_path, portfolio)
        md_path.write_text(portfolio["markdown_report"], encoding="utf-8")
        _print_out(
            {
                "ok": True,
                "mode": "builtin_0_token_demo",
                "demo_pack": args.demo_pack,
                "domain": portfolio["domain"],
                "audit_summary": portfolio["portfolio_audit_summary"],
                "portfolio_json": str(port_path),
                "report_markdown": str(md_path),
            }
        )
        return 0

    curated_summary = ""
    if args.raw_data:
        raw_paths = [p.resolve() for p in args.raw_data]
        p0_rep = edc.curate_experimental_dataset(input_paths=raw_paths)
        _save_json(out_dir / "pre_compass_p0_curation.json", p0_rep)
        curated_summary = json.dumps(
            {
                "effective_physical_window": p0_rep.get("effective_physical_window"),
                "preliminary_invariants_diagnosis": p0_rep.get("preliminary_invariants_diagnosis"),
                "curation_warnings_for_physicist": p0_rep.get("curation_warnings_for_physicist"),
            },
            indent=2,
            ensure_ascii=False,
        )

    landscape = rpc.probe_academic_landscape(
        broad_topic=args.topic,
        domain=args.domain,
        allow_network=not args.no_network,
    )
    landscape_path = out_dir / "landscape_evidence.json"
    _save_json(landscape_path, landscape)

    user_prompt = rpc.build_compass_user_prompt(
        broad_topic=args.topic,
        domain=landscape["resolved_domain"],
        lab_constraints=args.lab_constraints or "",
        landscape=landscape,
        curated_p0_summary=curated_summary,
    )
    full_prompt = rpc.COMPASS_SYNTHESIS_SYSTEM_PROMPT.strip() + "\n\n---\n\n" + user_prompt + "\n"
    prompt_path = out_dir / "compass_architect.prompt.md"
    prompt_path.write_text(full_prompt, encoding="utf-8")

    _print_out(
        {
            "ok": True,
            "engine_version": ENGINE_VERSION,
            "broad_topic": args.topic,
            "resolved_domain": landscape["resolved_domain"],
            "query_en": landscape["query_en"],
            "live_papers_retrieved": landscape["live_papers_retrieved"],
            "sources_queried": landscape["sources_queried"],
            "landscape_json": str(landscape_path),
            "architect_prompt_file": str(prompt_path),
        }
    )
    return 0


def cmd_compass_audit(args: argparse.Namespace) -> int:
    """Stage -1B: 0-Token TCB audit of Compass portfolio (7D SI + Ratiometric Gain-Invariance + 3-sigma SNR + Lab Constraints)."""
    p_path = args.portfolio_json.resolve()
    portfolio = _extract_json_object(p_path.read_text(encoding="utf-8"))
    out_dir = args.out_dir.resolve() if args.out_dir else p_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    papers_pool: List[Dict[str, Any]] = []
    if args.landscape_json and args.landscape_json.exists():
        land = _load_json(args.landscape_json.resolve())
        papers_pool = land.get("papers") or []
        portfolio.setdefault("evidence_landscape", land)

    lab_c = args.lab_constraints if args.lab_constraints is not None else (portfolio.get("lab_constraints") or "")
    audited = rpc.audit_compass_portfolio(
        portfolio=portfolio,
        lab_constraints=lab_c,
        verified_papers_pool=papers_pool,
        allow_live_scoop_check=bool(args.live_scoop_check),
    )
    md_txt = rpc.render_compass_report_markdown(audited)
    audited["markdown_report"] = md_txt

    audited_path = out_dir / "compass_portfolio.audited.json"
    md_path = out_dir / "00-课题探索与重要问题罗盘报告.md"
    _save_json(audited_path, audited)
    md_path.write_text(md_txt, encoding="utf-8")

    _print_out(
        {
            "ok": True,
            "engine_version": ENGINE_VERSION,
            "domain": audited.get("domain"),
            "audit_summary": audited.get("portfolio_audit_summary"),
            "audited_portfolio_json": str(audited_path),
            "report_markdown": str(md_path),
        }
    )
    return 0


def cmd_compass_promote(args: argparse.Namespace) -> int:
    """Stage -1C: Clean 'Open-Eye Scouting -> Blind Solving' handoff sealing citations into .vault/."""
    portfolio = _extract_json_object(args.portfolio_json.resolve().read_text(encoding="utf-8"))
    res = rpc.promote_compass_topic_to_blinded_run(
        portfolio=portfolio,
        topic_id=args.topic_id,
        run_dir=args.run_dir.resolve(),
        vault_root=VAULT_ROOT,
    )
    _print_out(res)
    return 0


# =============================================================================
# 19. RUN-ASTRA-WORKER (Deterministic Headless GPT-6.2-Astra Fallback Runner)
# =============================================================================
ROLE_ASTRA_DEFAULTS: Dict[str, Dict[str, Any]] = {
    "critic": {"effort": "xhigh", "permission_mode": "read-only", "blind_no_tools": True, "allow_web": False},
    "master_unifier": {"effort": "xhigh", "permission_mode": "workspace-write", "blind_no_tools": False, "allow_web": False},
    "sketch_proposer": {"effort": "high", "permission_mode": "workspace-write", "blind_no_tools": False, "allow_web": False},
    "spec_formalizer": {"effort": "xhigh", "permission_mode": "workspace-write", "blind_no_tools": False, "allow_web": False},
    "unified_spec_formalizer": {"effort": "xhigh", "permission_mode": "workspace-write", "blind_no_tools": False, "allow_web": False},
    "lean_prover": {"effort": "max", "permission_mode": "workspace-write", "blind_no_tools": False, "allow_web": False},
    "unified_lean_prover": {"effort": "max", "permission_mode": "workspace-write", "blind_no_tools": False, "allow_web": False},
    "lit_search": {"effort": "high", "permission_mode": "workspace-write", "blind_no_tools": False, "allow_web": True},
    "atlas_motif_search": {"effort": "high", "permission_mode": "workspace-write", "blind_no_tools": False, "allow_web": True},
}


def cmd_run_astra_worker(args: argparse.Namespace) -> int:
    prompt_file: Path = args.prompt_file.resolve()
    if not prompt_file.exists():
        _print_out({"ok": False, "error": f"Prompt file not found: {prompt_file}"})
        return 1

    worker_script = PROJECT_ROOT / "scripts" / "dsh_astra_worker.sh"
    if not worker_script.exists():
        _print_out({"ok": False, "error": f"Astra worker script missing at {worker_script}"})
        return 1

    role_cfg = ROLE_ASTRA_DEFAULTS.get(args.role or "", {})
    effort = args.effort or role_cfg.get("effort", "xhigh")
    perm_mode = args.permission_mode or role_cfg.get("permission_mode", "workspace-write")
    blind_no_tools = bool(args.blind_no_tools or role_cfg.get("blind_no_tools", False))
    allow_web = bool(args.allow_web or role_cfg.get("allow_web", False))

    run_dir: Optional[Path] = args.run_dir.resolve() if args.run_dir else None
    cwd: Path = args.cwd.resolve() if args.cwd else (run_dir if run_dir else PROJECT_ROOT)
    cwd.mkdir(parents=True, exist_ok=True)

    log_dir = (run_dir / "state" / "astra_workers") if run_dir else (PROJECT_ROOT / ".dsh-home" / "run")
    log_dir.mkdir(parents=True, exist_ok=True)
    ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    tag = f"{args.role or 'astra'}_{ts}_{secrets.token_hex(2)}"
    json_out = log_dir / f"{tag}.jsonl"
    log_out = log_dir / f"{tag}.log"
    meta_out = log_dir / f"{tag}.meta.json"

    add_dirs: List[str] = []
    if not blind_no_tools:
        pkgs_link = SCIDISCOVERY_LEAN_WORKSPACE / ".lake" / "packages"
        linked_mathlib_host: Optional[Path] = None
        if pkgs_link.is_symlink():
            try:
                linked_mathlib_host = pkgs_link.resolve().parent.parent
            except Exception:
                linked_mathlib_host = None
        for candidate_dir in (
            _resolve_lean_root(args.lean_project_root),
            SCIDISCOVERY_LEAN_WORKSPACE if SCIDISCOVERY_LEAN_WORKSPACE.exists() else None,
            linked_mathlib_host if (linked_mathlib_host and linked_mathlib_host.exists()) else None,
            FALLBACK_MATHLIB_ROOT if (FALLBACK_MATHLIB_ROOT and FALLBACK_MATHLIB_ROOT.exists()) else None,
        ):
            if candidate_dir is not None:
                rp = str(candidate_dir.resolve())
                if rp not in add_dirs:
                    add_dirs.append(rp)
    if args.add_dir:
        for d in args.add_dir:
            rp = str(d.resolve())
            if rp not in add_dirs:
                add_dirs.append(rp)

    def _invoke_once(eff: str) -> subprocess.CompletedProcess[str]:
        cmd = [
            str(worker_script),
            "--prompt-file",
            str(prompt_file),
            "--effort",
            eff,
            "--cwd",
            str(cwd),
            "--permission-mode",
            perm_mode,
            "--json-out",
            str(json_out),
            "--log",
            str(log_out),
            "--meta-out",
            str(meta_out),
        ]
        for ad in add_dirs:
            cmd.extend(["--add-dir", ad])
        if allow_web:
            cmd.append("--allow-web")
        if blind_no_tools:
            cmd.append("--blind-no-tools")
        return subprocess.run(cmd, capture_output=True, text=True, timeout=args.timeout)

    proc = _invoke_once(effort)
    used_effort = effort
    if proc.returncode != 0 and effort == "max":
        err_blob = (proc.stderr or "") + (log_out.read_text(encoding="utf-8", errors="replace") if log_out.exists() else "")
        if "effort" in err_blob.lower() or "reasoning" in err_blob.lower():
            used_effort = "xhigh"
            proc = _invoke_once(used_effort)

    final_text = proc.stdout or ""
    meta: Dict[str, Any] = _load_json(meta_out) if meta_out.exists() else {"ok": proc.returncode == 0}

    wrote_out: Optional[str] = None
    if args.out is not None:
        out_path = args.out.resolve()
        if out_path.exists() and out_path.stat().st_mtime >= json_out.stat().st_mtime - 2:
            wrote_out = str(out_path)
        elif final_text.strip():
            out_path.parent.mkdir(parents=True, exist_ok=True)
            if out_path.suffix.lower() == ".json":
                try:
                    parsed = _extract_json_object(final_text)
                    _save_json(out_path, parsed)
                    wrote_out = str(out_path)
                except Exception:
                    out_path.write_text(final_text, encoding="utf-8")
                    wrote_out = str(out_path)
            else:
                out_path.write_text(final_text, encoding="utf-8")
                wrote_out = str(out_path)

    ok = bool(proc.returncode == 0 and meta.get("ok", True))
    if run_dir and _state_path(run_dir).exists():
        state = _load_state(run_dir)
        _save_state(
            run_dir,
            state,
            f"Headless Astra worker ({args.role or 'custom'}, effort={used_effort}) -> {'OK' if ok else 'FAILED'}",
        )

    payload: Dict[str, Any] = {
        "ok": ok,
        "role": args.role,
        "provider": meta.get("provider", "openai-codex"),
        "model": meta.get("model", "gpt-6.2-astra"),
        "effort": used_effort,
        "permission_mode": perm_mode,
        "blind_no_tools": blind_no_tools,
        "session": meta.get("session"),
        "reason": meta.get("reason"),
        "out_file": wrote_out,
        "events_jsonl": str(json_out),
        "stderr_log": str(log_out),
    }
    if args.out is None or not ok:
        payload["final_text"] = final_text[:16000]
        if not ok:
            payload["stderr_tail"] = (proc.stderr or "")[-2000:]
    else:
        payload["final_text_preview"] = final_text[:600]

    _print_out(payload)
    return 0 if ok else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Deterministic v2.4.0-hybrid CLI Gatekeeper & RSI Driver for DSH")
    sub = p.add_subparsers(dest="cmd", required=True)

    s_pre = sub.add_parser("preflight", help="Check Python/SymPy + Lean 4/SciDiscovery + TCB/RSI + Hybrid Bridge")
    s_pre.add_argument("--lean-project-root", type=Path, default=None)
    s_pre.set_defaults(func=cmd_preflight)

    s_init = sub.add_parser("init-run", help="Initialize discovery run directory with STATUS.md & DIRECTIVES.md")
    s_init.add_argument("--run-dir", type=Path, required=True)
    s_init.add_argument("--atlas-dir", type=Path, default=None)
    s_init.add_argument("--mode", choices=["atlas", "hybrid", "frontier", "direct"], default="frontier")
    s_init.add_argument("--model", type=str, default="antigravity/gemini-4 + openai-codex/gpt-6.2-astra")
    s_init.add_argument("--title", type=str, default=None)
    s_init.add_argument("--force", action="store_true")
    s_init.set_defaults(func=cmd_init_run)

    s_exp = sub.add_parser("export-prompt", help="Export role prompt + Schema + Harness² RSI c3/c5/c6/c7 guidance")
    s_exp.add_argument("--run-dir", type=Path, required=True)
    s_exp.add_argument("--atlas-dir", type=Path, default=None)
    s_exp.add_argument(
        "--role",
        choices=[
            "registry_architect",
            "atlas_extractor",
            "atlas_motif_search",
            "master_unifier",
            "unified_spec_formalizer",
            "unified_lean_prover",
            "seed_anchor",
            "lit_search",
            "sketch_proposer",
            "critic",
            "spec_formalizer",
            "lean_prover",
        ],
        required=True,
    )
    s_exp.add_argument("--round", type=int, default=1)
    s_exp.add_argument("--proposal-id", type=str, default=None)
    s_exp.add_argument("--attempt", type=int, default=1)
    s_exp.add_argument("--probe-index", type=int, default=1)
    s_exp.add_argument("--phenomenon", type=str, default=None)
    s_exp.add_argument("--research-focus", type=str, default=None)
    s_exp.add_argument("--seed-paper", type=Path, action="append", default=None)
    s_exp.add_argument("--lean-project-root", type=Path, default=None)
    s_exp.add_argument("--out", type=Path, default=None)
    s_exp.set_defaults(func=cmd_export_prompt)

    s_ai = sub.add_parser("atlas-init", help="Stage -1: initialize shared StateSpaceRegistry & phenomenon_atlas.jsonl")
    s_ai.add_argument("--run-dir", type=Path, required=True)
    s_ai.add_argument("--atlas-dir", type=Path, default=None)
    s_ai.add_argument("--registry-json", type=Path, required=True)
    s_ai.set_defaults(func=cmd_atlas_init)

    s_ais = sub.add_parser("atlas-ingest-staged", help="Stage -1: flock-guarded batch ingestion of LocalPhenomenonRecord JSONs")
    s_ais.add_argument("--run-dir", type=Path, required=True)
    s_ais.add_argument("--atlas-dir", type=Path, default=None)
    s_ais.add_argument("--record-json", type=Path, nargs="+", required=True)
    s_ais.set_defaults(func=cmd_atlas_ingest_staged)

    s_acb = sub.add_parser("atlas-compile-basis", help="Stage -1: 0-token Buckingham-Pi, Subsumption DAG, Anomaly Triggers & <= 6 KB basis")
    s_acb.add_argument("--run-dir", type=Path, required=True)
    s_acb.add_argument("--atlas-dir", type=Path, default=None)
    s_acb.add_argument("--min-consensus-weight", type=int, default=3)
    s_acb.add_argument(
        "--anomaly-policy",
        choices=["quarantine", "trigger_only", "promote_hidden_variable"],
        default="trigger_only",
        help="v2.5: record hidden-variable triggers or promote structured physical anomalies instead of blind quarantine",
    )
    s_acb.set_defaults(func=cmd_atlas_compile_basis)

    s_aem = sub.add_parser("atlas-evaluate-mdl", help="Stage -1: 0-token Specialization Closure & MDL UnificationGain tournament")
    s_aem.add_argument("--run-dir", type=Path, required=True)
    s_aem.add_argument("--atlas-dir", type=Path, default=None)
    s_aem.add_argument("--proposals-json", type=Path, required=True)
    s_aem.add_argument("--min-coverage", type=float, default=0.75)
    s_aem.add_argument("--allow-postulate-layer", action="store_true")
    s_aem.add_argument("--lean-project-root", type=Path, default=None)
    s_aem.set_defaults(func=cmd_atlas_evaluate_mdl)

    s_cls = sub.add_parser(
        "compile-and-lock-spec",
        help="Stage 1.5/1.5U Dual-Mode: 0-token v2.4+ deterministic spec compile & 0o444 lock, with automatic Astra xhigh fallback for higher-order models",
    )
    s_cls.add_argument("--run-dir", type=Path, required=True)
    s_cls.add_argument("--atlas-dir", type=Path, default=None)
    s_cls.add_argument("--proposal-id", type=str, required=True)
    s_cls.add_argument("--spec-mode", choices=["auto", "fast", "expressive"], default="auto")
    s_cls.add_argument("--curvature-lock", choices=["auto", "strict", "off"], default="auto")
    s_cls.add_argument(
        "--equilibrium-mode",
        choices=["auto", "unique_steady_state", "variational_minima", "bifurcation_manifold"],
        default="auto",
        help="v2.5: allow IsLocalMin variational free-energy phase transitions & spontaneous symmetry breaking",
    )
    s_cls.add_argument("--no-master-coupling", action="store_true")
    s_cls.add_argument("--lean-project-root", type=Path, default=None)
    s_cls.set_defaults(func=cmd_compile_and_lock_spec)

    s_lul = sub.add_parser("lock-unified-lean-workspace", help="Stage 1.5U/2U: validate Expressive multi-regime LockedSpec.lean & lock 1+K witnesses")
    s_lul.add_argument("--run-dir", type=Path, required=True)
    s_lul.add_argument("--formulation-id", type=str, required=True)
    s_lul.add_argument("--locked-spec-lean", type=Path, required=True)
    s_lul.add_argument("--candidate-stub-lean", type=Path, default=None)
    s_lul.add_argument("--audit-type-expr", type=str, default=None)
    s_lul.add_argument("--allow-point-params", action="store_true")
    s_lul.add_argument("--lean-project-root", type=Path, default=None)
    s_lul.set_defaults(func=cmd_lock_unified_lean_workspace)

    s_lt = sub.add_parser("lock-target", help="Stage 0 Gate 0: validate & lock PhenomenonTargetCard (0o444 + SHA-256)")
    s_lt.add_argument("--run-dir", type=Path, required=True)
    s_lt.add_argument("--target-card-json", type=Path, required=True)
    s_lt.set_defaults(func=cmd_lock_target)

    s_cf = sub.add_parser("compress-frontier", help="Stage 0 Gates 0-5: run 8KB Probe-Compose firewall & update c5 memory")
    s_cf.add_argument("--run-dir", type=Path, required=True)
    s_cf.add_argument("--raw-batch-json", type=Path, nargs="+", required=True)
    s_cf.add_argument("--lean-project-root", type=Path, default=None)
    s_cf.add_argument("--max-bytes", type=int, default=lbf.DEFAULT_MAX_PAYLOAD_BYTES)
    s_cf.set_defaults(func=cmd_compress_frontier)

    s_pt = sub.add_parser("precheck-triage", help="Stage 1: 0-token SymPy SI units, witness, limits & Mathlib check")
    s_pt.add_argument("--run-dir", type=Path, required=True)
    s_pt.add_argument("--round", type=int, choices=[1, 2], default=1)
    s_pt.add_argument("--proposer-json", type=Path, default=None)
    s_pt.add_argument("--lean-project-root", type=Path, default=None)
    s_pt.set_defaults(func=cmd_precheck_triage)

    s_dt = sub.add_parser("decide-triage", help="Stage 1: 0-token Decision Gate & SHA-256 handoff contracts")
    s_dt.add_argument("--run-dir", type=Path, required=True)
    s_dt.add_argument("--round", type=int, choices=[1, 2], default=1)
    s_dt.add_argument("--critic-json", type=Path, required=True)
    s_dt.add_argument("--user-feedback-json", type=Path, default=None)
    s_dt.set_defaults(func=cmd_decide_triage)

    s_ll = sub.add_parser("lock-lean-workspace", help="Stage 1.5/2: validate Expressive single-phenomenon LockedSpec.lean & lock 0o444")
    s_ll.add_argument("--run-dir", type=Path, required=True)
    s_ll.add_argument("--proposal-id", type=str, required=True)
    s_ll.add_argument("--locked-spec-lean", type=Path, default=None)
    s_ll.add_argument("--candidate-stub-lean", type=Path, default=None)
    s_ll.add_argument("--allow-point-params", action="store_true")
    s_ll.add_argument("--lean-project-root", type=Path, default=None)
    s_ll.set_defaults(func=cmd_lock_lean_workspace)

    s_al = sub.add_parser("audit-lean", help="Stage 2: 4-gate SHA-256, #print axioms audit + ProofReceipt + Harness² RSI")
    s_al.add_argument("--run-dir", type=Path, required=True)
    s_al.add_argument("--proposal-id", type=str, required=True)
    s_al.add_argument("--lean-project-root", type=Path, default=None)
    s_al.add_argument("--timeout", type=int, default=180)
    s_al.add_argument("--attempt", type=int, default=1)
    s_al.add_argument("--max-attempts", type=int, default=4)
    s_al.add_argument("--gear", choices=["explore", "strict-release"], default="explore")
    s_al.add_argument("--second-reviewer-signed", action="store_true")
    s_al.set_defaults(func=cmd_audit_lean)

    s_ct = sub.add_parser("commit-theory", help="Stage 2+: atomically commit ProofReceipt-verified theory into SciDiscovery library")
    s_ct.add_argument("--run-dir", type=Path, required=True)
    s_ct.add_argument("--proposal-id", type=str, required=True)
    s_ct.add_argument("--theory-name", type=str, required=True, help="UpperCamelCase Lean module name")
    s_ct.add_argument("--lean-workspace", type=Path, default=None)
    s_ct.add_argument("--timeout", type=int, default=240)
    s_ct.add_argument("--gear", choices=["explore", "strict-release"], default="explore")
    s_ct.add_argument("--force", action="store_true", help="In explore gear, exports unverified draft only; never bypasses ProofReceipt into formal library")
    s_ct.set_defaults(func=cmd_commit_theory)

    s_rs = sub.add_parser("rsi-status", help="Inspect SHA-256 TCB integrity, c3/c5/c6 RSI memory budgets, and SciDiscovery library")
    s_rs.set_defaults(func=cmd_rsi_status)

    s_up = sub.add_parser("unseal-provenance", help="Unseal cross-disciplinary provenance vault after blind evaluation")
    s_up.add_argument("--run-dir", type=Path, required=True)
    s_up.add_argument("--force", action="store_true")
    s_up.set_defaults(func=cmd_unseal_provenance)

    s_crd = sub.add_parser(
        "curate-raw-data",
        help="Stage 0.0 (Pre-Seed): Deterministically curate chaotic experimental files, extract H/O effective physical window & generate preliminary curation plan",
    )
    s_crd.add_argument("--input", type=Path, nargs="+", required=True, help="Raw .csv/.tsv/.dat/.txt experimental files (read-only)")
    s_crd.add_argument("--run-dir", type=Path, default=None)
    s_crd.add_argument("--out-dir", type=Path, default=None)
    s_crd.add_argument("--x-col", type=str, default=None, help="Optional explicit independent control column symbol")
    s_crd.add_argument("--y-col", type=str, default=None, help="Optional explicit observable column symbol")
    s_crd.add_argument("--sigma-col", type=str, default=None, help="Optional explicit measurement error column symbol")
    s_crd.add_argument("--sweep-branch", choices=["auto", "forward", "reverse", "both_merged"], default="auto")
    s_crd.add_argument("--snr-floor", type=float, default=2.5, help="SNR floor multiplier for low-signal onset boundary")
    s_crd.add_argument("--max-points", type=int, default=20, help="Max curvature-stratified benchmark points to emit")
    s_crd.set_defaults(func=cmd_curate_raw_data)

    s_pa = sub.add_parser(
        "physics-audit",
        help="v2.5: Audit (P,T,SO(d),U(1),Onsager) symmetry, empirical BIC/Laplace/Fisher identifiability & LockedSpec fidelity",
    )
    s_pa.add_argument("--proposal-json", type=Path, default=None)
    s_pa.add_argument("--dataset-json", type=Path, default=None)
    s_pa.add_argument("--locked-spec-lean", type=Path, default=None)
    s_pa.add_argument("--paradigm", type=str, default=None)
    s_pa.add_argument("--independent-var", type=str, default=None)
    s_pa.add_argument("--observable-var", type=str, default=None)
    s_pa.set_defaults(func=cmd_physics_audit)

    s_ce = sub.add_parser(
        "compile-crucial-experiment",
        help="v2.5+: Discover scale-calibrated crucial experiment (with joint q_max/x_half error propagation) & verify Lean 4 theorem",
    )
    s_ce.add_argument("--run-dir", type=Path, default=None)
    s_ce.add_argument("--proposal-a", type=str, default=None)
    s_ce.add_argument("--proposal-b", type=str, default=None)
    s_ce.add_argument("--proposal-a-json", type=Path, default=None)
    s_ce.add_argument("--proposal-b-json", type=Path, default=None)
    s_ce.add_argument("--independent-var", type=str, default=None)
    s_ce.add_argument("--observable-var", type=str, default=None)
    s_ce.add_argument("--out-dir", type=Path, default=None)
    s_ce.add_argument("--lean-project-root", type=Path, default=None)
    s_ce.add_argument("--gear", choices=["explore", "strict-release"], default="explore")
    s_ce.add_argument("--symbolic-only", action="store_true", help="Exploration mode: find symbolic separation point without claiming Lean kernel proof")
    s_ce.add_argument("--rel-obs-noise", type=float, default=0.0)
    s_ce.add_argument("--plateau-cal-error", type=float, default=0.0)
    s_ce.add_argument("--half-cal-error", type=float, default=0.0)
    s_ce.add_argument("--reachable-min", type=float, default=None)
    s_ce.add_argument("--reachable-max", type=float, default=None)
    s_ce.add_argument("--forbid-lambda", type=float, action="append", default=None)
    s_ce.add_argument("--n-replicates", type=int, default=1)
    s_ce.add_argument("--max-cost", type=float, default=None)
    s_ce.set_defaults(func=cmd_compile_crucial_experiment)

    s_ca = sub.add_parser(
        "claim-audit",
        help="Dual-Gear Claim 4-axis governance (`formal/fidelity/empirical/novelty`) & report wording overclaim guard",
    )
    s_ca.add_argument("--claim-id", type=str, required=True)
    s_ca.add_argument("--gear", choices=["explore", "strict-release"], default="explore")
    s_ca.add_argument("--formal-passed", action="store_true")
    s_ca.add_argument("--receipt-id", type=str, default=None)
    s_ca.add_argument("--fit-json", type=Path, default=None)
    s_ca.add_argument("--fidelity-json", type=Path, default=None)
    s_ca.add_argument("--novelty-logged", action="store_true")
    s_ca.add_argument("--novelty-zero-hits", action="store_true")
    s_ca.add_argument("--report-md", type=Path, default=None)
    s_ca.set_defaults(func=cmd_claim_audit)

    s_ic = sub.add_parser(
        "impact-check",
        help="Typed Dependency DAG impact checker (`recompute_empirical_only` vs `stale_requires_reproof`)",
    )
    s_ic.add_argument("--prev-snapshot-json", type=Path, required=True)
    s_ic.add_argument("--curr-snapshot-json", type=Path, required=True)
    s_ic.set_defaults(func=cmd_impact_check)

    s_cdg = sub.add_parser(
        "compile-derivation-guide",
        help="v2.5: Decompile mechanism equations & opaque Astra Lean 4 proofs into Zero-Skip Bilingual (ZH + EN) Expandable Derivation Lecture Notes",
    )
    s_cdg.add_argument("--lean-file", type=Path, default=None, help="Path to .lean proof file to unpack")
    s_cdg.add_argument("--proposal-json", type=Path, default=None, help="Optional proposal JSON for 5-stage SymPy derivation")
    s_cdg.add_argument("--run-dir", type=Path, default=None)
    s_cdg.add_argument("--independent-var", type=str, default=None)
    s_cdg.add_argument("--observable-var", type=str, default=None)
    s_cdg.add_argument("--lang", choices=["bilingual", "zh", "en"], default="bilingual")
    s_cdg.add_argument("--out-md", type=Path, default=None)
    s_cdg.add_argument("--out-json", type=Path, default=None)
    s_cdg.set_defaults(func=cmd_compile_derivation_guide)

    s_cpb = sub.add_parser(
        "compass-probe",
        help="Stage -1A (Compass): Probe PubMed/EuropePMC/bioRxiv/arXiv/OpenAlex landscape & export 4-fault-line Problem Compass prompt",
    )
    s_cpb.add_argument("--topic", type=str, default="", help="Broad research direction in Experimental Physics or Life Sciences")
    s_cpb.add_argument("--domain", choices=["auto", "life_sciences", "experimental_physics", "biophysics_cross"], default="auto")
    s_cpb.add_argument("--lab-constraints", type=str, default="", help="Available instruments / wet-lab constraints")
    s_cpb.add_argument("--raw-data", type=Path, nargs="+", default=None, help="Optional preliminary experimental files")
    s_cpb.add_argument("--demo-pack", choices=["life_sciences_llps_noise", "experimental_physics_kagome_hall"], default=None)
    s_cpb.add_argument("--no-network", action="store_true")
    s_cpb.add_argument("--run-dir", type=Path, default=None)
    s_cpb.add_argument("--out-dir", type=Path, default=None)
    s_cpb.set_defaults(func=cmd_compass_probe)

    s_cau = sub.add_parser(
        "compass-audit",
        help="Stage -1B (Compass): 0-Token TCB audit of candidate sub-problems (7D SI, Ratiometric Gain-Invariance, 3-sigma SNR & Lab Constraints)",
    )
    s_cau.add_argument("--portfolio-json", type=Path, required=True)
    s_cau.add_argument("--landscape-json", type=Path, default=None)
    s_cau.add_argument("--lab-constraints", type=str, default=None)
    s_cau.add_argument("--live-scoop-check", action="store_true")
    s_cau.add_argument("--out-dir", type=Path, default=None)
    s_cau.set_defaults(func=cmd_compass_audit)

    s_cpm = sub.add_parser(
        "compass-promote",
        help="Stage -1C (Compass): Seal scouting citations into .vault/ and promote selected sub-problem to a blinded formal discovery run",
    )
    s_cpm.add_argument("--portfolio-json", type=Path, required=True)
    s_cpm.add_argument("--topic-id", type=str, required=True)
    s_cpm.add_argument("--run-dir", type=Path, required=True)
    s_cpm.set_defaults(func=cmd_compass_promote)

    s_aw = sub.add_parser("run-astra-worker", help="Run air-gapped role prompt on headless openai-codex/gpt-6.2-astra")
    s_aw.add_argument("--prompt-file", type=Path, required=True)
    s_aw.add_argument("--run-dir", type=Path, default=None)
    s_aw.add_argument(
        "--role",
        choices=[
            "registry_architect",
            "atlas_extractor",
            "atlas_motif_search",
            "master_unifier",
            "unified_spec_formalizer",
            "unified_lean_prover",
            "seed_anchor",
            "lit_search",
            "sketch_proposer",
            "critic",
            "spec_formalizer",
            "lean_prover",
        ],
        default=None,
    )
    s_aw.add_argument("--effort", choices=["low", "medium", "high", "xhigh", "max"], default=None)
    s_aw.add_argument("--cwd", type=Path, default=None)
    s_aw.add_argument("--add-dir", type=Path, action="append", default=None)
    s_aw.add_argument("--permission-mode", choices=["workspace-write", "read-only"], default=None)
    s_aw.add_argument("--allow-web", action="store_true")
    s_aw.add_argument("--blind-no-tools", action="store_true")
    s_aw.add_argument("--out", type=Path, default=None)
    s_aw.add_argument("--lean-project-root", type=Path, default=None)
    s_aw.add_argument("--timeout", type=int, default=1200)
    s_aw.set_defaults(func=cmd_run_astra_worker)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
