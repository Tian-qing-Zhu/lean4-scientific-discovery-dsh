#!/usr/bin/env python3
"""Deterministic Stage 0 Literature Search Boundary & Compression Firewall.

Enforces an O(N papers) -> O(1 tokens, <= 8 KB) zero-trust boundary between
broad cross-disciplinary literature search and Stage 1 Formal Abductive Triage:

  Gate 0 (Target Diode & Two-Ring Search Scope Lock):
    - Freezes `PhenomenonTargetCard` on disk (0o444 + SHA-256) BEFORE search runs.
    - Blocks Ring 2 queries that leak `banned_domain_jargon_terms` and enforces
      strict per-ring query and card count limits.

  Gate 1 (Provenance Grounding, Prompt-Stuffing & Double-Blind Hygiene):
    - Requires concrete citation/equation anchors in `provenance_meta`.
    - Rejects Markdown/LaTeX smuggling, URLs, and author/journal prestige leaks
      inside double-blind prose fields.

  Gate 2 (Mandatory SymPy Variable-Morphism, 7D SI-Unit & Witness Compiler):
    - Substitutes `symbol_morphism` into `source_postulates`, rejecting metaphors
      or incomplete mappings with leftover foreign symbols.
    - Verifies 7D SI dimensional homogeneity across translated postulates and
      verifies or deterministically synthesizes a numeric `non_vacuity_witness`.

  Gate 3 (Role-Safe Elimination & Differential/Curvature Geometry Filter):
    - Eliminates ONLY `state_variable` symbols (never `fixed_parameter` constants)
      with a timeout guard, then checks endpoint limits, power-law onset exponent
      `lim_{x->0+} x*O'(x)/O(x)`, monotonicity (`dO/dx`), and concavity/inflection (`d^2O/dx^2`).

  Gate 4 (Intrinsic Scale-Invariant Quotienting & Falsified-Baseline Dedup):
    - Computes parameter-invariant canonical curve forms `H(_u)` via Buckingham-Pi
      amplitude + leading-series x-scale normalization so cross-disciplinary clones
      (e.g., Langmuir, Michaelis-Menten, M/M/1/1 blocking, Fermi 2-state occupancy)
      merge into a single triage slot while seed-paper `falsified_baselines` are dropped.

  Gate 5 (Citation-Stripped Anonymization & Hard <= 8,192-Byte Serialization Cap):
    - Writes citations and merged convergent papers exclusively to disk
      (`provenance_ledger.json`) and emits an anonymized `SketchProposerOutput`
      guaranteed <= 8,192 UTF-8 bytes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import signal
import stat
import sys
import tempfile
from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Set, Tuple

import jsonschema
import sympy as sp

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import triage_gatekeeper as tg

FRONTIER_SPEC_MD = HERE / "frontier_literature_prompts_and_schemas.md"
TRIAGE_SPEC_MD = HERE / "lean4_triage_prompts_and_schemas.md"

LOCKED_TARGET_FILENAME = "PhenomenonTargetCard.locked.json"
TARGET_LOCK_META_FILENAME = ".target_lock.json"
PROVENANCE_LEDGER_FILENAME = "provenance_ledger.json"
COMPRESSED_PACKET_FILENAME = "compressed_frontier_packet.json"

DEFAULT_MAX_PAYLOAD_BYTES = 8192
PRIME_PROBES: Tuple[int, ...] = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29)

PRESTIGE_JOURNAL_PATTERNS = re.compile(
    r"\b(?:nature\s+physics|nature\s+chemistry|science\s+magazine|phys\.?\s*rev\.?\s*lett|"
    r"prl|pnas|jacs|angewandte|nobel)\b",
    flags=re.IGNORECASE,
)
SMUGGLING_PATTERNS = re.compile(
    r"```|\\begin\{|\$\$|https?://|\bdoi:\s*10\.|\barxiv:\s*\d{4}\.",
    flags=re.IGNORECASE,
)
PLACEHOLDER_CITATION_RE = re.compile(
    r"^(?:n/?a|none|unknown|tbd|placeholder|todo|test)$",
    flags=re.IGNORECASE,
)


class SearchBoundaryViolationError(ValueError):
    """Raised when Stage 0 search queries or target locks violate hard boundary constraints."""


class SymPyTimeoutError(TimeoutError):
    """Raised when symbolic elimination or limit computation exceeds per-card time budget."""


@contextmanager
def _sympy_time_limit(seconds: int = 5) -> Iterator[None]:
    """POSIX SIGALRM guard preventing pathological Groebner-basis hangs in SymPy."""
    if seconds <= 0 or not hasattr(signal, "SIGALRM"):
        yield
        return

    def _handler(_signum: int, _frame: Any) -> None:
        raise SymPyTimeoutError(f"SymPy operation exceeded {seconds}s timeout.")

    prev_handler = signal.signal(signal.SIGALRM, _handler)
    signal.alarm(seconds)
    try:
        yield
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, prev_handler)


def canonical_json_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha256_json(obj: Any) -> str:
    return hashlib.sha256(canonical_json_bytes(obj)).hexdigest()


def load_frontier_prompts_and_schemas(
    frontier_md_path: Path = FRONTIER_SPEC_MD,
) -> Tuple[Dict[str, str], Dict[str, Dict[str, Any]]]:
    """Loads Stage 0 system prompts and Draft 2020-12 JSON Schemas from markdown."""
    text = frontier_md_path.read_text(encoding="utf-8")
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

    required = {
        "PhenomenonTargetCard",
        "RawLiteratureSearchBatch",
        "CompressedFrontierPacket",
        "ProvenanceLedger",
    }
    missing = required - set(schemas.keys())
    if missing:
        raise RuntimeError(f"Frontier spec missing schemas: {sorted(missing)}")
    return prompts, schemas


# =============================================================================
# GATE 0: One-Way Target Diode & Two-Ring Search Scope Validator
# =============================================================================
def _find_leaked_jargon(query: str, banned_terms: List[str]) -> List[str]:
    q_low = query.lower()
    leaked: List[str] = []
    for term in banned_terms:
        t = term.strip().lower()
        if not t:
            continue
        # Match whole word or stem prefix for >=4-char scientific terms
        pat = re.compile(rf"\b{re.escape(t)}\w*\b") if len(t) >= 4 else re.compile(rf"\b{re.escape(t)}\b")
        if pat.search(q_low):
            leaked.append(term)
    return leaked


def validate_search_boundary_plan(target_card: Dict[str, Any]) -> None:
    """Validates `PhenomenonTargetCard` symbol roles and de-jargoned Ring 2 search constraints."""
    plan = target_card["search_boundary_plan"]
    banned = plan["banned_domain_jargon_terms"]

    for q in plan["ring2_de_jargoned_motif_queries"]:
        leaked = _find_leaked_jargon(q, banned)
        if leaked:
            raise SearchBoundaryViolationError(
                f"Ring 2 motif query '{q}' leaked banned domain jargon: {leaked}."
            )

    frozen = target_card["frozen_phenomenon_target"]
    sym_roles = {s["symbol"]: s["role"] for s in target_card["target_symbols"]}
    if sym_roles.get(frozen["observable_symbol"]) != "observable":
        raise SearchBoundaryViolationError(
            f"observable_symbol '{frozen['observable_symbol']}' must appear in target_symbols with role='observable'."
        )
    if sym_roles.get(frozen["independent_variable"]) != "independent":
        raise SearchBoundaryViolationError(
            f"independent_variable '{frozen['independent_variable']}' must appear in target_symbols with role='independent'."
        )


def initialize_locked_target_card(
    stage0_dir: Path,
    target_card: Dict[str, Any],
    target_schema: Optional[Dict[str, Any]] = None,
) -> Dict[str, str]:
    """Locks `PhenomenonTargetCard` (0o444 + SHA-256) on disk BEFORE literature search starts."""
    if target_schema is not None:
        jsonschema.validate(target_card, target_schema)
    validate_search_boundary_plan(target_card)

    stage0_dir.mkdir(parents=True, exist_ok=True)
    locked_card_path = stage0_dir / LOCKED_TARGET_FILENAME
    lock_meta_path = stage0_dir / TARGET_LOCK_META_FILENAME

    if locked_card_path.exists():
        os.chmod(locked_card_path, stat.S_IRUSR | stat.S_IWUSR)

    canonical_card_text = json.dumps(target_card, indent=2, sort_keys=True) + "\n"
    locked_card_path.write_text(canonical_card_text, encoding="utf-8")
    os.chmod(locked_card_path, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)  # 0o444 read-only

    obs_sha = tg.canonical_observable_sha256(target_card["frozen_phenomenon_target"])
    card_file_sha = hashlib.sha256(locked_card_path.read_bytes()).hexdigest()
    meta = {
        "target_id": target_card["target_id"],
        "observable_spec_sha256": obs_sha,
        "locked_target_card_file_sha256": card_file_sha,
    }
    lock_meta_path.write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return meta


def verify_search_batch_against_boundary(
    target_card: Dict[str, Any],
    raw_batch: Dict[str, Any],
    stage0_dir: Optional[Path] = None,
) -> str:
    """Enforces one-way target SHA-256 lock and two-ring search query/volume boundaries."""
    validate_search_boundary_plan(target_card)
    expected_obs_sha = tg.canonical_observable_sha256(target_card["frozen_phenomenon_target"])

    if stage0_dir is not None:
        locked_card_path = stage0_dir / LOCKED_TARGET_FILENAME
        lock_meta_path = stage0_dir / TARGET_LOCK_META_FILENAME
        if not (locked_card_path.exists() and lock_meta_path.exists()):
            raise SearchBoundaryViolationError("Missing pre-search target lock files in stage0_dir.")
        meta = json.loads(lock_meta_path.read_text(encoding="utf-8"))
        live_file_sha = hashlib.sha256(locked_card_path.read_bytes()).hexdigest()
        if live_file_sha != meta["locked_target_card_file_sha256"]:
            raise SearchBoundaryViolationError(
                "PhenomenonTargetCard.locked.json was tampered with during literature search!"
            )
        if meta["observable_spec_sha256"] != expected_obs_sha:
            raise SearchBoundaryViolationError(
                "Target observable_spec_sha256 drifted from pre-search lock!"
            )

    if raw_batch["locked_target_sha256"] != expected_obs_sha:
        raise SearchBoundaryViolationError(
            f"Search batch locked_target_sha256 ({raw_batch['locked_target_sha256']}) != "
            f"locked PhenomenonTargetCard ({expected_obs_sha})."
        )

    plan = target_card["search_boundary_plan"]
    allowed_r1 = set(plan["ring1_domain_foil_queries"])
    allowed_r2 = set(plan["ring2_de_jargoned_motif_queries"])
    banned = plan["banned_domain_jargon_terms"]

    unauthorized_r1 = [q for q in raw_batch["executed_ring1_queries"] if q not in allowed_r1]
    if unauthorized_r1:
        raise SearchBoundaryViolationError(
            f"Executed unauthorized Ring 1 queries outside search_boundary_plan: {unauthorized_r1}"
        )

    for q in raw_batch["executed_ring2_queries"]:
        leaked = _find_leaked_jargon(q, banned)
        if leaked:
            raise SearchBoundaryViolationError(
                f"Executed Ring 2 query '{q}' violated jargon boundary with banned terms: {leaked}"
            )
        if q not in allowed_r2:
            raise SearchBoundaryViolationError(
                f"Executed unauthorized Ring 2 query outside search_boundary_plan: '{q}'"
            )

    cards = raw_batch["candidate_cards"]
    r1_count = sum(1 for c in cards if c["source_ring"] == "ring1_domain_foil")
    r2_count = sum(1 for c in cards if c["source_ring"] == "ring2_broad_structural")
    if len(cards) > plan["max_total_raw_cards"]:
        raise SearchBoundaryViolationError(
            f"Batch size {len(cards)} exceeds max_total_raw_cards={plan['max_total_raw_cards']}."
        )
    if r1_count > plan["max_ring1_cards"]:
        raise SearchBoundaryViolationError(
            f"Ring 1 cards ({r1_count}) exceed max_ring1_cards={plan['max_ring1_cards']}."
        )
    if r2_count > plan["max_ring2_cards"]:
        raise SearchBoundaryViolationError(
            f"Ring 2 cards ({r2_count}) exceed max_ring2_cards={plan['max_ring2_cards']}."
        )
    return expected_obs_sha


# =============================================================================
# GATE 1: Provenance Grounding, Anti-Smuggling & Double-Blind Hygiene
# =============================================================================
def _extract_author_surnames(authors_short: str) -> List[str]:
    tokens = re.findall(r"[A-Za-z]{4,}", authors_short)
    ignore = {"etal", "with", "from", "collab", "collaboration", "group", "team"}
    return [t for t in tokens if t.lower() not in ignore]


def _check_provenance_and_double_blind_hygiene(card: Dict[str, Any]) -> Optional[str]:
    meta = card["provenance_meta"]
    for key in ("citation_id", "paper_title", "authors_short", "source_discipline", "equation_locator"):
        val = meta.get(key, "").strip()
        if not val or PLACEHOLDER_CITATION_RE.match(val):
            return f"Unanchored provenance field '{key}': '{val}'."

    blind_texts: List[Tuple[str, str]] = [
        ("de_jargoned_mechanism_title", card["de_jargoned_mechanism_title"]),
        ("de_jargoned_hypothesis", card["de_jargoned_hypothesis"]),
        ("regime_of_validity", card["regime_of_validity"]),
        ("distinguishing_corollary", card["distinguishing_corollary"]),
    ]
    for idx, sp_item in enumerate(card["deductive_theorem_spine"], 1):
        blind_texts.append((f"deductive_theorem_spine[{idx}]", sp_item))
    for idx, post in enumerate(card["source_postulates"], 1):
        blind_texts.append((f"source_postulates[{idx}].statement", post["statement"]))

    surnames = _extract_author_surnames(meta["authors_short"])
    cit_id_low = meta["citation_id"].strip().lower()

    for field_name, txt in blind_texts:
        if "\n" in txt or "\r" in txt:
            return f"Multiline text smuggling blocked in '{field_name}'."
        if SMUGGLING_PATTERNS.search(txt):
            return f"Code/LaTeX/URL smuggling blocked in '{field_name}'."
        if PRESTIGE_JOURNAL_PATTERNS.search(txt):
            return f"Prestige journal name leaked into double-blind field '{field_name}'."
        if len(cit_id_low) >= 5 and cit_id_low in txt.lower():
            return f"citation_id '{meta['citation_id']}' leaked into double-blind field '{field_name}'."
        for surname in surnames:
            if re.search(rf"\b{re.escape(surname)}\b", txt, flags=re.IGNORECASE):
                return (
                    f"Author surname '{surname}' leaked into double-blind field '{field_name}' "
                    "(violates citation-stripped anonymity)."
                )
    return None


# =============================================================================
# GATE 2: SymPy Variable-Morphism Compiler, SI Units & Witness Synthesis
# =============================================================================
def _build_sympy_symbol(name: str, bounds: Dict[str, Any]) -> sp.Symbol:
    assumptions: Dict[str, bool] = {"real": True}
    lo = bounds.get("min_value")
    if lo is not None and lo >= 0:
        if lo > 0 or not bounds.get("min_inclusive", True):
            assumptions["positive"] = True
        else:
            assumptions["nonnegative"] = True
    return sp.Symbol(name, **assumptions)


def _interior_sample_value(bounds: Dict[str, Any], seed_offset: float = 0.0) -> float:
    lo = bounds.get("min_value")
    hi = bounds.get("max_value")
    if lo is not None and hi is not None:
        frac = 0.35 + 0.1 * (seed_offset % 3)
        return float(lo + frac * (hi - lo))
    if lo is not None:
        base = 1.0 + 0.5 * seed_offset
        return float(lo + base) if (not bounds.get("min_inclusive", True) or lo >= 0) else float(max(lo + 0.5, base))
    if hi is not None:
        return float(hi - (1.0 + 0.5 * seed_offset))
    return float(1.0 + 0.5 * seed_offset)


def _validate_witness_dict(
    w_dict: Dict[str, float],
    sym_map: Dict[str, sp.Symbol],
    bounds_map: Dict[str, Dict[str, Any]],
    translated_postulates: List[Tuple[sp.Expr, str, sp.Expr]],
) -> Optional[str]:
    if set(w_dict.keys()) != set(sym_map.keys()):
        missing = sorted(set(sym_map.keys()) - set(w_dict.keys()))
        extra = sorted(set(w_dict.keys()) - set(sym_map.keys()))
        return f"Witness symbol mismatch (missing={missing}, extra={extra})."
    for sname, val in w_dict.items():
        if not math.isfinite(val):
            return f"Non-finite witness for '{sname}'."
        err = tg._check_domain_bound(sname, val, bounds_map[sname])
        if err:
            return err
    subs_map = {sym_map[k]: v for k, v in w_dict.items()}
    for idx, (lhs, rel, rhs) in enumerate(translated_postulates, 1):
        lv_expr = sp.N(lhs.subs(subs_map))
        rv_expr = sp.N(rhs.subs(subs_map))
        if lv_expr.is_real is False or rv_expr.is_real is False:
            return f"Complex witness evaluation on postulate {idx}."
        lv = float(lv_expr)
        rv = float(rv_expr)
        if not (math.isfinite(lv) and math.isfinite(rv)):
            return f"Non-finite evaluation on postulate {idx}."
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
            return f"Postulate {idx} violated ({lv:.6g} {rel} {rv:.6g})."
    return None


def _synthesize_or_verify_witness(
    proposed_witness: List[Dict[str, Any]],
    all_symbols_meta: List[Dict[str, Any]],
    sym_map: Dict[str, sp.Symbol],
    bounds_map: Dict[str, Dict[str, Any]],
    translated_postulates: List[Tuple[sp.Expr, str, sp.Expr]],
) -> Tuple[Optional[List[Dict[str, Any]]], Optional[str]]:
    """Verifies `proposed_witness` or solves equality postulates over interior parameter grids."""
    if proposed_witness:
        cand_w = {item["symbol"]: float(item["value"]) for item in proposed_witness}
        if _validate_witness_dict(cand_w, sym_map, bounds_map, translated_postulates) is None:
            ordered = [{"symbol": m["symbol"], "value": round(cand_w[m["symbol"]], 10)} for m in all_symbols_meta]
            return ordered, None

    eqs = [sp.Eq(lhs, rhs) for lhs, rel, rhs in translated_postulates if rel == "=="]
    dependent_names = [
        m["symbol"] for m in all_symbols_meta if m["role"] in ("state_variable", "observable")
    ]
    free_names = [
        m["symbol"] for m in all_symbols_meta if m["role"] in ("independent", "fixed_parameter")
    ]

    if not eqs or len(dependent_names) > len(eqs):
        return None, "Provided witness invalid and system is underdetermined for auto-witness synthesis."

    dep_syms = [sym_map[n] for n in dependent_names]
    for trial in range(3):
        free_assign: Dict[str, float] = {}
        for idx, fname in enumerate(free_names):
            free_assign[fname] = _interior_sample_value(bounds_map[fname], seed_offset=float(trial + idx))
        subs_free = {sym_map[k]: sp.Rational(str(round(v, 4))) for k, v in free_assign.items()}
        sub_eqs = [eq.subs(subs_free) for eq in eqs]
        try:
            with _sympy_time_limit(4):
                sols = sp.solve(sub_eqs, dep_syms, dict=True)
        except Exception:
            sols = []
        for sol in sols:
            if not all(s in sol for s in dep_syms):
                continue
            try:
                dep_vals = {s.name: float(sp.N(sol[s])) for s in dep_syms}
            except Exception:
                continue
            full_w = {**free_assign, **dep_vals}
            if _validate_witness_dict(full_w, sym_map, bounds_map, translated_postulates) is None:
                ordered = [{"symbol": m["symbol"], "value": round(full_w[m["symbol"]], 10)} for m in all_symbols_meta]
                return ordered, None

    return None, "No valid non-vacuity witness satisfied domain_bounds and postulates simultaneously."


def _compile_morphism_and_units(
    target_card: Dict[str, Any],
    card: Dict[str, Any],
) -> Tuple[
    Optional[List[Dict[str, Any]]],
    Optional[List[Dict[str, str]]],
    Optional[List[Tuple[sp.Expr, str, sp.Expr]]],
    Optional[Dict[str, sp.Symbol]],
    Optional[List[Dict[str, Any]]],
    Optional[str],
    Optional[str],
]:
    """Compiles foreign `source_postulates` via `symbol_morphism` into SI-checked target postulates."""
    target_syms_meta = list(target_card["target_symbols"])
    intro_syms_meta = list(card["introduced_symbols"])

    target_names = {s["symbol"] for s in target_syms_meta}
    intro_names = {s["symbol"] for s in intro_syms_meta}
    overlap = target_names & intro_names
    if overlap:
        return (
            None,
            None,
            None,
            None,
            None,
            "MORPHISM_OR_SI_UNIT_GATE",
            f"introduced_symbols collide with locked target_symbols: {sorted(overlap)}.",
        )

    all_symbols_meta = target_syms_meta + intro_syms_meta
    sym_map: Dict[str, sp.Symbol] = {}
    dim_map: Dict[sp.Symbol, Tuple[Fraction, ...]] = {}
    bounds_map: Dict[str, Dict[str, Any]] = {}

    for item in all_symbols_meta:
        sname = item["symbol"]
        s_obj = _build_sympy_symbol(sname, item["domain_bounds"])
        sym_map[sname] = s_obj
        dim_map[s_obj] = tuple(Fraction(int(x)) for x in item["si_dimensions"])
        bounds_map[sname] = item["domain_bounds"]

    # Parse morphism target expressions strictly inside the locked+introduced target namespace
    morphism_exprs: Dict[sp.Symbol, sp.Expr] = {}
    src_sym_registry: Dict[str, sp.Symbol] = {}
    for entry in card["symbol_morphism"]:
        src_name = entry["source_symbol"]
        if src_name in src_sym_registry:
            return (
                None,
                None,
                None,
                None,
                None,
                "MORPHISM_OR_SI_UNIT_GATE",
                f"Duplicate source_symbol '{src_name}' in symbol_morphism.",
            )
        try:
            tgt_expr = tg._parse_expr(entry["target_sympy_expr"], sym_map)
            # Ensure zero undeclared target symbols slipped into target_sympy_expr
            undeclared_tgt = [str(s) for s in tgt_expr.free_symbols if s not in dim_map]
            if undeclared_tgt:
                return (
                    None,
                    None,
                    None,
                    None,
                    None,
                    "MORPHISM_OR_SI_UNIT_GATE",
                    f"Morphism for '{src_name}' references undeclared target symbols {sorted(undeclared_tgt)}.",
                )
        except Exception as exc:
            return (
                None,
                None,
                None,
                None,
                None,
                "MORPHISM_OR_SI_UNIT_GATE",
                f"Failed parsing target_sympy_expr for '{src_name}': {exc}",
            )
        src_sym = sp.Symbol(f"__src_{src_name}", real=True)
        src_sym_registry[src_name] = src_sym
        morphism_exprs[src_sym] = tgt_expr

    # Parse source postulates using an open source namespace so unmapped symbols are caught cleanly
    translated_postulates_json: List[Dict[str, str]] = []
    translated_postulates_ast: List[Tuple[sp.Expr, str, sp.Expr]] = []

    token_re = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\b")
    reserved_funcs = set(tg.SAFE_SYMPY_FUNCS.keys())

    for idx, post in enumerate(card["source_postulates"], 1):
        raw_tokens = set(token_re.findall(post["source_lhs"])) | set(token_re.findall(post["source_rhs"]))
        foreign_vars = sorted(t for t in raw_tokens if t not in reserved_funcs)
        unmapped = [v for v in foreign_vars if v not in src_sym_registry]
        if unmapped:
            return (
                None,
                None,
                None,
                None,
                None,
                "MORPHISM_OR_SI_UNIT_GATE",
                f"Postulate {idx} contains unmapped foreign symbols {unmapped} absent from symbol_morphism.",
            )

        try:
            src_lhs = tg._parse_expr(post["source_lhs"], src_sym_registry)
            src_rhs = tg._parse_expr(post["source_rhs"], src_sym_registry)
            # Substitute morphism in evaluate=False-safe fashion, then check SI dimensions BEFORE cancellation
            trans_lhs = src_lhs.xreplace(morphism_exprs)
            trans_rhs = src_rhs.xreplace(morphism_exprs)

            d_lhs = tg.infer_si_dimensions(trans_lhs, dim_map)
            d_rhs = tg.infer_si_dimensions(trans_rhs, dim_map)
            if d_lhs != d_rhs:
                return (
                    None,
                    None,
                    None,
                    None,
                    None,
                    "MORPHISM_OR_SI_UNIT_GATE",
                    f"Postulate {idx} SI dimension mismatch after morphism: LHS {list(d_lhs)} != RHS {list(d_rhs)}.",
                )
        except Exception as exc:
            return (
                None,
                None,
                None,
                None,
                None,
                "MORPHISM_OR_SI_UNIT_GATE",
                f"Postulate {idx} morphism/dimension check failed: {exc}",
            )

        translated_postulates_ast.append((trans_lhs, post["relation"], trans_rhs))
        translated_postulates_json.append(
            {
                "statement": post["statement"],
                "sympy_lhs": str(trans_lhs),
                "relation": post["relation"],
                "sympy_rhs": str(trans_rhs),
            }
        )

    witness_list, w_err = _synthesize_or_verify_witness(
        card["proposed_witness"],
        all_symbols_meta,
        sym_map,
        bounds_map,
        translated_postulates_ast,
    )
    if witness_list is None:
        return (
            None,
            None,
            None,
            None,
            None,
            "WITNESS_SOLVER_GATE",
            w_err or "Witness synthesis failed.",
        )

    return (
        all_symbols_meta,
        translated_postulates_json,
        translated_postulates_ast,
        sym_map,
        witness_list,
        None,
        None,
    )


# =============================================================================
# GATE 3: Role-Safe State Elimination & Differential/Curvature Geometry Filter
# =============================================================================
def solve_observable_role_safe(
    obs_sym: sp.Symbol,
    state_syms: List[sp.Symbol],
    translated_postulates: List[Tuple[sp.Expr, str, sp.Expr]],
    witness_map: Dict[str, float],
    sym_map: Dict[str, sp.Symbol],
) -> Optional[sp.Expr]:
    """Eliminates ONLY `state_variable` symbols (never `fixed_parameter` constants) to solve for `O`."""
    eqs = [sp.Eq(lhs, rhs) for lhs, rel, rhs in translated_postulates if rel == "=="]
    if not eqs:
        return None
    target_vars = [obs_sym] + state_syms
    if len(eqs) != len(target_vars):
        return None
    try:
        with _sympy_time_limit(5):
            sols = sp.solve(eqs, target_vars, dict=True)
    except Exception:
        return None

    if not sols:
        return None
    if len(sols) == 1 and obs_sym in sols[0]:
        return sp.simplify(sols[0][obs_sym])

    # Multi-branch root selection (e.g., quadratic steady-state): pick the branch matching the verified witness!
    w_subs = {sym_map[k]: v for k, v in witness_map.items() if k != obs_sym.name}
    w_obs = witness_map[obs_sym.name]
    matching: List[sp.Expr] = []
    for sol in sols:
        if obs_sym not in sol:
            continue
        try:
            val = complex(sp.N(sol[obs_sym].subs(w_subs)))
            if abs(val.imag) <= 1e-7 and abs(val.real - w_obs) <= 1e-4 * max(1.0, abs(w_obs)):
                matching.append(sp.simplify(sol[obs_sym]))
        except Exception:
            continue
    return matching[0] if len(matching) == 1 else None


def _build_parameter_probe_map(
    fixed_param_metas: List[Dict[str, Any]],
    sym_map: Dict[str, sp.Symbol],
) -> Dict[sp.Symbol, sp.Expr]:
    """Assigns distinct positive rational prime probes inside each fixed parameter's domain_bounds."""
    probe_map: Dict[sp.Symbol, sp.Expr] = {}
    for idx, meta in enumerate(fixed_param_metas):
        p_sym = sym_map[meta["symbol"]]
        p_prime = PRIME_PROBES[idx % len(PRIME_PROBES)]
        b = meta["domain_bounds"]
        lo = b.get("min_value")
        hi = b.get("max_value")
        if lo is not None and hi is not None:
            # Convex rational point strictly inside (lo, hi)
            val = sp.Rational(str(lo)) + (sp.Rational(str(hi)) - sp.Rational(str(lo))) * sp.Rational(p_prime, p_prime + 5)
        elif lo is not None:
            val = sp.Rational(str(lo)) + sp.Integer(p_prime)
        elif hi is not None:
            val = sp.Rational(str(hi)) - sp.Integer(p_prime)
        else:
            val = sp.Integer(p_prime)
        probe_map[p_sym] = val
    return probe_map


def _check_geometry_and_boundaries(
    solved_obs_expr: Optional[sp.Expr],
    target_card: Dict[str, Any],
    all_symbols_meta: List[Dict[str, Any]],
    sym_map: Dict[str, sp.Symbol],
) -> Optional[str]:
    """Checks endpoint limits, power-law onset exponent, first derivative, and second-derivative curvature."""
    if solved_obs_expr is None:
        return None

    frozen = target_card["frozen_phenomenon_target"]
    indep_sym = sym_map[frozen["independent_variable"]]
    fixed_metas = [m for m in all_symbols_meta if m["role"] == "fixed_parameter"]
    probe_subs = _build_parameter_probe_map(fixed_metas, sym_map)
    probed_expr = sp.simplify(solved_obs_expr.subs(probe_subs))

    # 1. Endpoint boundary regimes (symbolic first, probed fallback if symbolic sign is indeterminate)
    for reg in frozen["boundary_regimes"]:
        r_var = sym_map.get(reg["variable"])
        if r_var is None:
            continue
        app = reg["approaches"]
        exp_kind = reg["expected_limit_kind"]
        if exp_kind == "unspecified":
            continue
        try:
            with _sympy_time_limit(4):
                if app == "0+":
                    lim = sp.limit(solved_obs_expr, r_var, 0, dir="+")
                elif app == "0-":
                    lim = sp.limit(solved_obs_expr, r_var, 0, dir="-")
                elif app == "+oo":
                    lim = sp.limit(solved_obs_expr, r_var, sp.oo)
                else:
                    lim = sp.limit(solved_obs_expr, r_var, -sp.oo)
                got_kind = tg._classify_limit(sp.simplify(lim))
                if got_kind == "unspecified":
                    lim_p = (
                        sp.limit(probed_expr, r_var, 0, dir="+")
                        if app == "0+"
                        else (
                            sp.limit(probed_expr, r_var, 0, dir="-")
                            if app == "0-"
                            else (sp.limit(probed_expr, r_var, sp.oo) if app == "+oo" else sp.limit(probed_expr, r_var, -sp.oo))
                        )
                    )
                    got_kind = tg._classify_limit(sp.simplify(lim_p))
            if got_kind != "unspecified" and got_kind != exp_kind:
                return (
                    f"Boundary limit {reg['variable']}->{app} gave '{got_kind}', expected '{exp_kind}'."
                )
        except Exception as exc:
            return f"Boundary limit evaluation failed at {reg['variable']}->{app}: {exc}"

    geom = target_card["geometry_invariants"]
    d1 = sp.diff(probed_expr, indep_sym)
    d2 = sp.diff(d1, indep_sym)

    # 2. Onset power-law scaling exponent alpha = lim_{x -> 0+} x * O'(x) / O(x)
    exp_onset = geom.get("onset_power_exponent")
    if exp_onset is not None:
        try:
            with _sympy_time_limit(4):
                elasticity_0 = sp.limit(sp.simplify(indep_sym * d1 / probed_expr), indep_sym, 0, dir="+")
                got_alpha = float(sp.N(elasticity_0))
            if not math.isfinite(got_alpha) or abs(got_alpha - float(exp_onset)) > 1e-3:
                return (
                    f"Onset scaling exponent mismatch: got alpha={got_alpha:.4g}, "
                    f"seed paper requires alpha={exp_onset}."
                )
        except Exception as exc:
            return f"Failed verifying onset_power_exponent: {exc}"

    # Sample interior positive grid for derivative/curvature sign checks
    indep_bounds = next(
        m["domain_bounds"] for m in all_symbols_meta if m["symbol"] == indep_sym.name
    )
    lo = indep_bounds.get("min_value")
    hi = indep_bounds.get("max_value")
    if (lo is None or lo <= 0) and (hi is None or hi > 10):
        sample_xs = [1e-3, 1e-2, 5e-2, 0.2, 0.5, 1.0, 2.0, 5.0, 20.0, 100.0]
    elif lo is not None and hi is not None:
        sample_xs = [lo + (hi - lo) * k / 11.0 for k in range(1, 11)]
    else:
        base_lo = (lo if lo is not None else 0.0)
        sample_xs = [base_lo + delta for delta in (1e-3, 1e-2, 0.1, 0.5, 1.0, 5.0, 25.0)]

    d1_vals: List[Any] = []
    d2_vals: List[Any] = []
    for xv in sample_xs:
        try:
            x_rat = sp.Rational(str(xv))
            v1 = sp.N(d1.subs({indep_sym: x_rat}), 40)
            v2 = sp.N(d2.subs({indep_sym: x_rat}), 40)
            if v1.is_real and v2.is_real and v1.is_finite and v2.is_finite:
                d1_vals.append(v1)
                d2_vals.append(v2)
        except Exception:
            continue

    # 3. First-derivative monotonicity check (exact symbolic derivative evaluated at 40-digit precision)
    f_sign = geom["first_derivative_sign"]
    if d1_vals and f_sign != "unspecified":
        if f_sign == "strictly_positive" and not all(v > 0 for v in d1_vals):
            return f"Violates first_derivative_sign='strictly_positive' (min dO/dx={float(min(d1_vals)):.3g})."
        if f_sign == "non_negative" and not all(v >= 0 for v in d1_vals):
            return "Violates first_derivative_sign='non_negative'."
        if f_sign == "strictly_negative" and not all(v < 0 for v in d1_vals):
            return "Violates first_derivative_sign='strictly_negative'."
        if f_sign == "non_positive" and not all(v <= 0 for v in d1_vals):
            return "Violates first_derivative_sign='non_positive'."
        if f_sign == "non_monotone" and not (min(d1_vals) < 0 and max(d1_vals) > 0):
            return "Violates first_derivative_sign='non_monotone' (curve never turns over)."

    # 4. Second-derivative curvature / cooperative inflection check
    s_reg = geom["second_derivative_regime"]
    if d2_vals and s_reg != "unspecified":
        if s_reg == "strictly_concave" and not all(v < 0 for v in d2_vals):
            return f"Violates second_derivative_regime='strictly_concave' (max d2O/dx2={float(max(d2_vals)):.3g})."
        if s_reg == "strictly_convex" and not all(v > 0 for v in d2_vals):
            return "Violates second_derivative_regime='strictly_convex'."
        if s_reg == "has_positive_inflection" and not (max(d2_vals) > 0 and min(d2_vals) < 0):
            return "Violates second_derivative_regime='has_positive_inflection' (no inflection sign change)."

    return None


# =============================================================================
# GATE 4: Intrinsic Scale-Invariant Equivalence Quotienting & Baseline Dedup
# =============================================================================
def _leading_power_term_at_zero(expr: sp.Expr, x_sym: sp.Symbol) -> Optional[Tuple[sp.Expr, sp.Expr]]:
    """Returns `(coeff, exponent)` of the leading nonzero term of `expr` as `x_sym -> 0+`."""
    with _sympy_time_limit(4):
        d1 = sp.diff(expr, x_sym)
        alpha = sp.simplify(sp.limit(x_sym * d1 / expr, x_sym, 0, dir="+"))
        if not alpha.is_finite or alpha == 0:
            # Handle non-zero constant offset at origin: subtract f(0+) if finite
            f0 = sp.limit(expr, x_sym, 0, dir="+")
            if f0.is_finite and f0 != 0:
                return sp.simplify(f0), sp.Integer(0)
            return None
        coeff = sp.simplify(sp.limit(expr / (x_sym ** alpha), x_sym, 0, dir="+"))
        if not coeff.is_finite or coeff == 0:
            return None
        return coeff, alpha


def compute_canonical_curve_signature(
    obs_expr: Optional[sp.Expr],
    indep_sym: sp.Symbol,
    fixed_param_metas: List[Dict[str, Any]],
    sym_map: Dict[str, sp.Symbol],
    fallback_postulates: Optional[List[Dict[str, str]]] = None,
) -> str:
    """Computes an amplitude- and x-scale-invariant dimensionless signature `curve:<H(_u)>`.

    Under any rescaling `q(x) = A * F(x / x_0)` (such as Langmuir vs. Michaelis-Menten vs.
    M/M/1/1 loss throughput), `compute_canonical_curve_signature` produces the exact same
    canonical string `curve:_u/(_u + 1)`.
    """
    if obs_expr is None:
        raw = json.dumps(fallback_postulates or [], sort_keys=True)
        return "implicit:" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]

    u = sp.Symbol("_u", positive=True, real=True)
    probe_subs = _build_parameter_probe_map(fixed_param_metas, sym_map)
    f = sp.simplify(obs_expr.subs(probe_subs))

    try:
        with _sympy_time_limit(5):
            lim_inf = sp.simplify(sp.limit(f, indep_sym, sp.oo))

        if lim_inf.is_finite and lim_inf != 0:
            # Finite ceiling normalization: g(x) -> 1 as x -> +oo
            g = sp.simplify(f / lim_inf)
            lead = _leading_power_term_at_zero(g, indep_sym)
            if lead is not None and lead[1] != 0:
                c1, alpha = lead
                x0 = sp.simplify(sp.Abs(c1) ** (-sp.Integer(1) / alpha))
                h = sp.simplify(sp.cancel(sp.together(g.subs({indep_sym: x0 * u}))))
                return f"curve:{sp.sstr(h)}"
            return f"curve:{sp.sstr(g.subs({indep_sym: u}))}"

        # Unbounded / diverging at +oo: normalize leading term at 0+, plus 2nd term scale if present
        lead1 = _leading_power_term_at_zero(f, indep_sym)
        if lead1 is not None and lead1[1] != 0:
            c1, alpha = lead1
            rem = sp.simplify(f - c1 * (indep_sym ** alpha))
            if rem == 0:
                sign_prefix = "-" if c1.is_negative else ""
                h_pow = sp.simplify(u ** alpha)
                return f"curve:{sign_prefix}{sp.sstr(h_pow)}"
            lead2 = _leading_power_term_at_zero(rem, indep_sym)
            if lead2 is not None and lead2[1] != alpha:
                c2, beta = lead2
                x0 = sp.simplify((sp.Abs(c1) / sp.Abs(c2)) ** (sp.Integer(1) / (beta - alpha)))
                amp = sp.simplify(c1 * (x0 ** alpha))
                h = sp.simplify(sp.cancel(sp.together(f.subs({indep_sym: x0 * u}) / amp)))
                return f"curve:{sp.sstr(h)}"
            h_single = sp.simplify(f.subs({indep_sym: u}) / c1)
            return f"curve:{sp.sstr(h_single)}"
    except Exception:
        pass

    return f"curve_raw:{sp.sstr(sp.simplify(f.subs({indep_sym: u})))}"


def _compile_falsified_baseline_signatures(
    target_card: Dict[str, Any],
) -> Dict[str, str]:
    """Maps `equivalence_signature -> baseline_name` for every disproved seed-paper baseline."""
    frozen = target_card["frozen_phenomenon_target"]
    indep_name = frozen["independent_variable"]
    indep_meta = next(s for s in target_card["target_symbols"] if s["symbol"] == indep_name)
    indep_sym = _build_sympy_symbol(indep_name, indep_meta["domain_bounds"])

    sig_to_baseline: Dict[str, str] = {}
    for base in target_card["falsified_baselines"]:
        sym_map: Dict[str, sp.Symbol] = {indep_name: indep_sym}
        param_metas: List[Dict[str, Any]] = []
        for pname in base["parameter_symbols"]:
            p_bounds = {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}
            sym_map[pname] = sp.Symbol(pname, positive=True, real=True)
            param_metas.append({"symbol": pname, "role": "fixed_parameter", "domain_bounds": p_bounds})
        try:
            expr = tg._parse_expr(base["sympy_observable_expr"], sym_map)
            sig = compute_canonical_curve_signature(expr, indep_sym, param_metas, sym_map)
            sig_to_baseline[sig] = base["baseline_name"]
        except Exception:
            continue
    return sig_to_baseline


# =============================================================================
# GATE 5: Anonymized Compression, Clone Merging & Hard <= 8,192-Byte Firewall
# =============================================================================
def _slugify_blind_id(index: int, structural_class: str) -> str:
    short_tag = structural_class.split("_")[0][:12]
    return f"P{index}_anon_{short_tag}_m{index}"


def _cluster_leader_sort_key(
    item: Dict[str, Any],
    lean_project_root: Optional[Path],
) -> Tuple[int, int, int, int]:
    """Prefers verified Lean imports, microscopic state-variable derivations, and Ring 2 transfers."""
    missing, cap, _ = tg._verify_lean_imports(item["card"]["expected_lean_imports"], lean_project_root)
    has_state_var = int(any(s["role"] == "state_variable" for s in item["all_symbols_meta"]))
    is_ring2 = int(item["card"]["source_ring"] == "ring2_broad_structural")
    post_count = len(item["translated_postulates_json"])
    return (cap, -len(missing), has_state_var + post_count, is_ring2)


def compile_and_compress_literature_batch(
    target_card: Dict[str, Any],
    raw_batch: Dict[str, Any],
    stage0_dir: Optional[Path] = None,
    lean_project_root: Optional[Path] = None,
    max_payload_bytes: int = DEFAULT_MAX_PAYLOAD_BYTES,
    round_index: int = 1,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Runs all 6 Stage 0 gates and emits `(CompressedFrontierPacket, ProvenanceLedger)`."""
    if max_payload_bytes > DEFAULT_MAX_PAYLOAD_BYTES:
        raise ValueError(f"max_payload_bytes cannot exceed {DEFAULT_MAX_PAYLOAD_BYTES} bytes.")

    _, frontier_schemas = load_frontier_prompts_and_schemas()
    jsonschema.validate(target_card, frontier_schemas["PhenomenonTargetCard"])
    jsonschema.validate(raw_batch, frontier_schemas["RawLiteratureSearchBatch"])

    # Gate 0: One-way target diode & search query/volume restriction
    target_sha = verify_search_batch_against_boundary(target_card, raw_batch, stage0_dir=stage0_dir)
    falsified_sigs = _compile_falsified_baseline_signatures(target_card)

    frozen = target_card["frozen_phenomenon_target"]
    obs_name = frozen["observable_symbol"]
    indep_name = frozen["independent_variable"]

    rejected_cards: List[Dict[str, str]] = []
    clusters: Dict[str, List[Dict[str, Any]]] = {}

    for card in raw_batch["candidate_cards"]:
        cid = card["raw_card_id"]

        # Gate 1: Provenance grounding + anti-smuggling + double-blind hygiene
        hyg_err = _check_provenance_and_double_blind_hygiene(card)
        if hyg_err is not None:
            rejected_cards.append(
                {
                    "raw_card_id": cid,
                    "gate_failed": "PROVENANCE_OR_SMUGGLING_GATE",
                    "reason": hyg_err[:240],
                }
            )
            continue

        # Gate 2: SymPy variable-morphism, 7D SI unit check & non-vacuity witness compiler
        (
            all_symbols_meta,
            translated_postulates_json,
            translated_postulates_ast,
            sym_map,
            witness_list,
            err_gate,
            err_msg,
        ) = _compile_morphism_and_units(target_card, card)
        if err_gate is not None or all_symbols_meta is None or sym_map is None or witness_list is None:
            rejected_cards.append(
                {
                    "raw_card_id": cid,
                    "gate_failed": err_gate or "MORPHISM_OR_SI_UNIT_GATE",
                    "reason": (err_msg or "Morphism compilation failed.")[:240],
                }
            )
            continue

        # Gate 3: Role-safe state-variable elimination + differential/curvature geometry filter
        obs_sym = sym_map[obs_name]
        indep_sym = sym_map[indep_name]
        state_syms = [sym_map[m["symbol"]] for m in all_symbols_meta if m["role"] == "state_variable"]
        fixed_metas = [m for m in all_symbols_meta if m["role"] == "fixed_parameter"]
        witness_map = {w["symbol"]: float(w["value"]) for w in witness_list}

        solved_obs = solve_observable_role_safe(
            obs_sym, state_syms, translated_postulates_ast or [], witness_map, sym_map
        )
        geom_err = _check_geometry_and_boundaries(solved_obs, target_card, all_symbols_meta, sym_map)
        if geom_err is not None:
            rejected_cards.append(
                {
                    "raw_card_id": cid,
                    "gate_failed": "GEOMETRY_OR_BOUNDARY_GATE",
                    "reason": geom_err[:240],
                }
            )
            continue

        # Gate 4: Intrinsic scale-invariant quotienting & falsified-baseline deduplication
        eq_sig = compute_canonical_curve_signature(
            solved_obs, indep_sym, fixed_metas, sym_map, fallback_postulates=translated_postulates_json
        )
        if eq_sig in falsified_sigs:
            rejected_cards.append(
                {
                    "raw_card_id": cid,
                    "gate_failed": "FALSIFIED_BASELINE_GATE",
                    "reason": (
                        f"Isomorphic to disproved seed-paper baseline '{falsified_sigs[eq_sig]}' ({eq_sig})."
                    )[:240],
                }
            )
            continue

        clusters.setdefault(eq_sig, []).append(
            {
                "card": card,
                "all_symbols_meta": all_symbols_meta,
                "translated_postulates_json": translated_postulates_json,
                "witness_list": witness_list,
                "equivalence_signature": eq_sig,
            }
        )

    # Gate 5: Merge isomorphic clones, anonymize IDs, separate provenance, enforce <= 8,192-byte cap
    ordered_clusters: List[Tuple[str, List[Dict[str, Any]]]] = []
    for eq_sig, members in clusters.items():
        members_sorted = sorted(
            members,
            key=lambda m: _cluster_leader_sort_key(m, lean_project_root),
            reverse=True,
        )
        ordered_clusters.append((eq_sig, members_sorted))

    ordered_clusters.sort(
        key=lambda pair: _cluster_leader_sort_key(pair[1][0], lean_project_root),
        reverse=True,
    )

    merged_clone_count = 0
    selected_clusters = ordered_clusters[:5]
    for _sig, overflow_members in ordered_clusters[5:]:
        for m in overflow_members:
            rejected_cards.append(
                {
                    "raw_card_id": m["card"]["raw_card_id"],
                    "gate_failed": "BYTE_QUOTA_TRIMMED",
                    "reason": "Exceeded 5-slot triage diversity ceiling after equivalence quotienting.",
                }
            )

    proposals_out: List[Dict[str, Any]] = []
    ledger_entries: List[Dict[str, Any]] = []

    for idx, (eq_sig, members_sorted) in enumerate(selected_clusters, 1):
        leader = members_sorted[0]
        clones = members_sorted[1:]
        merged_clone_count += len(clones)

        l_card = leader["card"]
        anon_id = _slugify_blind_id(idx, l_card["structural_class"])

        proposals_out.append(
            {
                "proposal_id": anon_id,
                "mechanism_title": l_card["de_jargoned_mechanism_title"],
                "structural_class": l_card["structural_class"],
                "scientific_hypothesis": l_card["de_jargoned_hypothesis"],
                "state_and_parameters": leader["all_symbols_meta"],
                "structural_postulates": leader["translated_postulates_json"],
                "non_vacuity_witness": leader["witness_list"],
                "deductive_theorem_spine": l_card["deductive_theorem_spine"],
                "regime_of_validity": l_card["regime_of_validity"],
                "distinguishing_corollary": l_card["distinguishing_corollary"],
                "expected_lean_imports": l_card["expected_lean_imports"],
            }
        )

        def _prov_record(m_item: Dict[str, Any]) -> Dict[str, str]:
            pm = m_item["card"]["provenance_meta"]
            return {
                "raw_card_id": m_item["card"]["raw_card_id"],
                "citation_id": pm["citation_id"],
                "paper_title": pm["paper_title"],
                "authors_short": pm["authors_short"],
                "source_discipline": pm["source_discipline"],
                "equation_locator": pm["equation_locator"],
            }

        ledger_entries.append(
            {
                "anonymized_proposal_id": anon_id,
                "equivalence_signature": eq_sig[:160],
                "source_ring": l_card["source_ring"],
                "primary_provenance": _prov_record(leader),
                "convergent_provenances": [_prov_record(c) for c in clones],
            }
        )

    proposer_output = {
        "round_index": round_index,
        "frozen_phenomenon_target": frozen,
        "proposals": proposals_out,
    }

    # Trim lowest-ranked tail proposals above minimum 3 if needed to stay strictly <= max_payload_bytes
    proposer_bytes = len(canonical_json_bytes(proposer_output))
    while proposer_bytes > max_payload_bytes and len(proposals_out) > 3:
        dropped_prop = proposals_out.pop()
        dropped_led = ledger_entries.pop()
        rejected_cards.append(
            {
                "raw_card_id": dropped_led["primary_provenance"]["raw_card_id"],
                "gate_failed": "BYTE_QUOTA_TRIMMED",
                "reason": (
                    f"Trimmed {dropped_prop['proposal_id']} to enforce <= {max_payload_bytes}-byte hard Stage 1 quota."
                )[:240],
            }
        )
        proposer_bytes = len(canonical_json_bytes(proposer_output))

    if proposer_bytes > max_payload_bytes:
        raise SearchBoundaryViolationError(
            f"Stage 1 payload ({proposer_bytes} bytes) still exceeds hard ceiling {max_payload_bytes} bytes!"
        )

    packet: Dict[str, Any] = {
        "target_sha256": target_sha,
        "max_allowed_payload_bytes": max_payload_bytes,
        "proposer_payload_utf8_bytes": proposer_bytes,
        "proposer_output": proposer_output,
        "compression_audit": {
            "raw_cards_ingested": len(raw_batch["candidate_cards"]),
            "surviving_unique_mechanisms": len(proposals_out),
            "merged_isomorphic_clones": merged_clone_count,
            "rejected_cards": rejected_cards,
        },
    }
    ledger: Dict[str, Any] = {
        "target_sha256": target_sha,
        "entries": ledger_entries,
    }

    jsonschema.validate(packet, frontier_schemas["CompressedFrontierPacket"])
    jsonschema.validate(ledger, frontier_schemas["ProvenanceLedger"])

    # When >=3 unique mechanisms survive, verify immediate compatibility with Stage 1 SketchProposerOutput
    if len(proposals_out) >= 3 and TRIAGE_SPEC_MD.exists():
        triage_json_blocks = re.findall(
            r"```json\n(.*?)\n```", TRIAGE_SPEC_MD.read_text(encoding="utf-8"), flags=re.DOTALL
        )
        triage_schemas = {json.loads(b)["title"]: json.loads(b) for b in triage_json_blocks}
        jsonschema.validate(proposer_output, triage_schemas["SketchProposerOutput"])

    if stage0_dir is not None:
        stage0_dir.mkdir(parents=True, exist_ok=True)
        (stage0_dir / PROVENANCE_LEDGER_FILENAME).write_text(
            json.dumps(ledger, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        (stage0_dir / COMPRESSED_PACKET_FILENAME).write_text(
            json.dumps(packet, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )

    return packet, ledger


# =============================================================================
# SELF-TEST SUITE: Adversarial Search-Boundary & Compression Firewall Tests
# =============================================================================
def build_sample_seed_target_card() -> Dict[str, Any]:
    """Builds a realistic Seed-Paper `PhenomenonTargetCard` for gas-solid saturating uptake."""
    return {
        "target_id": "isothermal_saturating_surface_uptake",
        "seed_paper_ids": ["arXiv:2401.00001_Pt111_isotherm_benchmark"],
        "frozen_phenomenon_target": {
            "observable_signature": "q : Real -> Real, equilibrium uptake for P >= 0",
            "observable_symbol": "q",
            "independent_variable": "P",
            "macroscopic_invariants": [
                "q(0) = 0",
                "StrictMonoOn q [0, infty)",
                "Strictly concave saturation to finite ceiling q_max > 0",
            ],
            "boundary_regimes": [
                {
                    "variable": "P",
                    "approaches": "0+",
                    "expected_limit_kind": "zero",
                    "expected_behavior": "Linear onset q ~ c * P -> 0",
                },
                {
                    "variable": "P",
                    "approaches": "+oo",
                    "expected_limit_kind": "positive_finite",
                    "expected_behavior": "Asymptotic finite ceiling q -> q_max > 0",
                },
            ],
        },
        "target_symbols": [
            {
                "symbol": "P",
                "role": "independent",
                "lean_carrier_type": "Real",
                "physical_units": "Pa",
                "si_dimensions": [1, -1, -2, 0, 0, 0, 0],
                "domain_bounds": {
                    "min_value": 0.0,
                    "min_inclusive": True,
                    "max_value": None,
                    "max_inclusive": False,
                },
            },
            {
                "symbol": "q",
                "role": "observable",
                "lean_carrier_type": "Real",
                "physical_units": "mol m^-2",
                "si_dimensions": [0, -2, 0, 0, 0, 1, 0],
                "domain_bounds": {
                    "min_value": 0.0,
                    "min_inclusive": True,
                    "max_value": None,
                    "max_inclusive": False,
                },
            },
        ],
        "geometry_invariants": {
            "first_derivative_sign": "strictly_positive",
            "second_derivative_regime": "strictly_concave",
            "onset_power_exponent": 1.0,
        },
        "empirical_benchmarks": [
            {"x_value": 0.0, "y_value": 0.0},
            {"x_value": 1.0, "y_value": 1.0},
            {"x_value": 10.0, "y_value": 1.818},
        ],
        "falsified_baselines": [
            {
                "baseline_name": "Linear Henry Law",
                "sympy_observable_expr": "k_h * P",
                "parameter_symbols": ["k_h"],
                "rejection_reason": "Fails high-pressure saturation in seed paper Fig. 2.",
            },
            {
                "baseline_name": "Quadratic Virial Expansion",
                "sympy_observable_expr": "a * P - b * P**2",
                "parameter_symbols": ["a", "b"],
                "rejection_reason": "Unphysical turnover at high P in seed paper Table 1.",
            },
        ],
        "search_boundary_plan": {
            "max_total_raw_cards": 12,
            "max_ring1_cards": 4,
            "max_ring2_cards": 8,
            "banned_domain_jargon_terms": [
                "adsorption",
                "desorption",
                "catalyst",
                "platinum",
                "gas",
                "monolayer",
            ],
            "ring1_domain_foil_queries": [
                "isothermal gas adsorption saturation breakdown high coverage counterexamples",
                "platinum monolayer uptake lateral interaction isotherm limits",
            ],
            "ring2_de_jargoned_motif_queries": [
                "two-state Markov blocking probability finite server capacity steady state flux",
                "saturating enzyme substrate flux conservation strictly concave rational response",
                "inhomogeneous barrier distribution exponential rate superposition bounded integral",
            ],
        },
    }


def build_sample_raw_literature_batch(locked_sha: str) -> Dict[str, Any]:
    """Builds 9 cross-disciplinary cards exercising all 6 firewall gates + 3-way clone merging."""
    pos_bound = {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}
    unit_interval = {"min_value": 0.0, "min_inclusive": True, "max_value": 1.0, "max_inclusive": False}

    return {
        "locked_target_sha256": locked_sha,
        "executed_ring1_queries": [
            "isothermal gas adsorption saturation breakdown high coverage counterexamples",
        ],
        "executed_ring2_queries": [
            "two-state Markov blocking probability finite server capacity steady state flux",
            "saturating enzyme substrate flux conservation strictly concave rational response",
        ],
        "candidate_cards": [
            # 1. SURVIVES & LEADS CLUSTER A (Queueing theory M/M/1/1 loss system -> u/(u+1))
            # Note: fixed_parameter `r_in` is deliberately declared BEFORE state_variable `b_prob`
            # to verify our role-safe state elimination fix!
            {
                "raw_card_id": "R1_erlang_loss_blocking",
                "source_ring": "ring2_broad_structural",
                "provenance_meta": {
                    "citation_id": "DOI:10.1002/bstj.1917.01",
                    "paper_title": "Solution of Some Problems in the Theory of Probabilities of Significance in Automatic Telephone Exchanges",
                    "authors_short": "Erlang A.K.",
                    "source_discipline": "Queueing Theory",
                    "equation_locator": "Section 2, Eq. (4)",
                },
                "structural_class": "stochastic_or_master_equation",
                "de_jargoned_mechanism_title": "Two-State Finite-Capacity Blocking Balance",
                "de_jargoned_hypothesis": "Independent binary capacity units transition between idle and busy states under Poisson arrival flux and constant service rate.",
                "source_postulates": [
                    {
                        "statement": "Stationary two-state birth-death balance",
                        "source_lhs": "lam * (1 - B)",
                        "relation": "==",
                        "source_rhs": "mu * B",
                    },
                    {
                        "statement": "Aggregate occupied density across capacity C_max",
                        "source_lhs": "Y",
                        "relation": "==",
                        "source_rhs": "C_max * B",
                    },
                ],
                "introduced_symbols": [
                    {"symbol": "r_in", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "Pa^-1 s^-1", "si_dimensions": [-1, 1, 1, 0, 0, 0, 0], "domain_bounds": pos_bound},
                    {"symbol": "r_out", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "s^-1", "si_dimensions": [0, 0, -1, 0, 0, 0, 0], "domain_bounds": pos_bound},
                    {"symbol": "C_cap", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": pos_bound},
                    {"symbol": "b_prob", "role": "state_variable", "lean_carrier_type": "Real", "physical_units": "dimensionless", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": unit_interval},
                ],
                "symbol_morphism": [
                    {"source_symbol": "lam", "target_sympy_expr": "r_in * P"},
                    {"source_symbol": "mu", "target_sympy_expr": "r_out"},
                    {"source_symbol": "B", "target_sympy_expr": "b_prob"},
                    {"source_symbol": "C_max", "target_sympy_expr": "C_cap"},
                    {"source_symbol": "Y", "target_sympy_expr": "q"},
                ],
                "proposed_witness": [],  # Empty on purpose: tests deterministic SymPy witness auto-synthesis!
                "deductive_theorem_spine": [
                    "Unique stationary occupancy root in [0, 1)",
                    "Rational strict concavity and Filter.Tendsto ceiling",
                ],
                "regime_of_validity": "Memoryless non-interacting binary capacity units",
                "distinguishing_corollary": "Reciprocal observable 1/q is affine linear in 1/P.",
                "expected_lean_imports": ["Mathlib.Topology.Algebra.Order.LiminfLimsup"],
            },
            # 2. MERGED AS ISOMORPHIC CLONE INTO CLUSTER A (Biochemistry Michaelis-Menten -> u/(u+1))
            {
                "raw_card_id": "R2_enzyme_substrate_complex",
                "source_ring": "ring2_broad_structural",
                "provenance_meta": {
                    "citation_id": "DOI:10.1021/bi1018062",
                    "paper_title": "Kinetics of Invertase Action",
                    "authors_short": "Menten M.L.",
                    "source_discipline": "Biochemical Kinetics",
                    "equation_locator": "Eq. (12)",
                },
                "structural_class": "ode_or_kinetic_steady_state",
                "de_jargoned_mechanism_title": "Quasi-Steady Intermediate Complex Saturation",
                "de_jargoned_hypothesis": "Conserved receptor pool partitions between free and bound complex.",
                "source_postulates": [
                    {
                        "statement": "Hyperbolic steady-state velocity",
                        "source_lhs": "v",
                        "relation": "==",
                        "source_rhs": "V_max * S / (2 * K_half + S)",
                    }
                ],
                "introduced_symbols": [
                    {"symbol": "q_sat", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": pos_bound},
                    {"symbol": "P_scale", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "Pa", "si_dimensions": [1, -1, -2, 0, 0, 0, 0], "domain_bounds": pos_bound},
                ],
                "symbol_morphism": [
                    {"source_symbol": "v", "target_sympy_expr": "q"},
                    {"source_symbol": "S", "target_sympy_expr": "P"},
                    {"source_symbol": "V_max", "target_sympy_expr": "q_sat"},
                    {"source_symbol": "K_half", "target_sympy_expr": "P_scale"},
                ],
                "proposed_witness": [],
                "deductive_theorem_spine": ["Rational monotonicity", "Horizontal asymptote"],
                "regime_of_validity": "Rapid equilibrium receptor limit",
                "distinguishing_corollary": "Double-reciprocal plot is linear.",
                "expected_lean_imports": ["Mathlib.Topology.Algebra.Order.LiminfLimsup"],
            },
            # 3. MERGED AS ISOMORPHIC CLONE INTO CLUSTER A (Ring 1 surface site balance -> u/(u+1))
            {
                "raw_card_id": "R3_domain_site_balance",
                "source_ring": "ring1_domain_foil",
                "provenance_meta": {
                    "citation_id": "DOI:10.1021/ja02242a004",
                    "paper_title": "The Adsorption of Gases on Plane Surfaces of Glass, Mica and Platinum",
                    "authors_short": "Langmuir I.",
                    "source_discipline": "Surface Chemistry",
                    "equation_locator": "Eq. (7)",
                },
                "structural_class": "ode_or_kinetic_steady_state",
                "de_jargoned_mechanism_title": "Single-Site Reversible Flux Equilibrium",
                "de_jargoned_hypothesis": "Equal-energy independent sites balance forward capture against first-order release.",
                "source_postulates": [
                    {"statement": "Zero net site flux", "source_lhs": "k_a * p_gas * (1 - th)", "relation": "==", "source_rhs": "k_d * th"},
                    {"statement": "Total site coverage", "source_lhs": "u_tot", "relation": "==", "source_rhs": "N_s * th"},
                ],
                "introduced_symbols": [
                    {"symbol": "ka_s", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "Pa^-1 s^-1", "si_dimensions": [-1, 1, 1, 0, 0, 0, 0], "domain_bounds": pos_bound},
                    {"symbol": "kd_s", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "s^-1", "si_dimensions": [0, 0, -1, 0, 0, 0, 0], "domain_bounds": pos_bound},
                    {"symbol": "N_sites", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": pos_bound},
                    {"symbol": "theta_s", "role": "state_variable", "lean_carrier_type": "Real", "physical_units": "dimensionless", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": unit_interval},
                ],
                "symbol_morphism": [
                    {"source_symbol": "k_a", "target_sympy_expr": "ka_s"},
                    {"source_symbol": "k_d", "target_sympy_expr": "kd_s"},
                    {"source_symbol": "p_gas", "target_sympy_expr": "P"},
                    {"source_symbol": "th", "target_sympy_expr": "theta_s"},
                    {"source_symbol": "N_s", "target_sympy_expr": "N_sites"},
                    {"source_symbol": "u_tot", "target_sympy_expr": "q"},
                ],
                "proposed_witness": [],
                "deductive_theorem_spine": ["Linear root uniqueness", "Bounded ceiling"],
                "regime_of_validity": "Homogeneous non-interacting lattice",
                "distinguishing_corollary": "1/q affine in 1/P.",
                "expected_lean_imports": ["Mathlib.Topology.Algebra.Order.LiminfLimsup"],
            },
            # 4. SURVIVES AS DISTINCT CLUSTER B (Poisson/Beer-Lambert exponential capture -> 1 - exp(-u))
            {
                "raw_card_id": "R4_poisson_void_capture",
                "source_ring": "ring2_broad_structural",
                "provenance_meta": {
                    "citation_id": "arXiv:2104.09912",
                    "paper_title": "Poisson Void-Fraction Attenuation in Random Media",
                    "authors_short": "Torquato S.",
                    "source_discipline": "Statistical Geometry",
                    "equation_locator": "Eq. (19)",
                },
                "structural_class": "algebraic_conservation_or_symmetry",
                "de_jargoned_mechanism_title": "Poisson Random-Overlap Survival Saturation",
                "de_jargoned_hypothesis": "Independent Poissonian encounter cross-sections exponentially deplete surviving unoccupied area.",
                "source_postulates": [
                    {"statement": "Exponential survival fraction", "source_lhs": "phi", "relation": "==", "source_rhs": "1 - exp(-xi / xi_0)"},
                    {"statement": "Saturated density", "source_lhs": "rho_obs", "relation": "==", "source_rhs": "rho_max * phi"},
                ],
                "introduced_symbols": [
                    {"symbol": "P_char", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "Pa", "si_dimensions": [1, -1, -2, 0, 0, 0, 0], "domain_bounds": pos_bound},
                    {"symbol": "q_ceil", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": pos_bound},
                    {"symbol": "phi_occ", "role": "state_variable", "lean_carrier_type": "Real", "physical_units": "dimensionless", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": unit_interval},
                ],
                "symbol_morphism": [
                    {"source_symbol": "xi", "target_sympy_expr": "P"},
                    {"source_symbol": "xi_0", "target_sympy_expr": "P_char"},
                    {"source_symbol": "phi", "target_sympy_expr": "phi_occ"},
                    {"source_symbol": "rho_max", "target_sympy_expr": "q_ceil"},
                    {"source_symbol": "rho_obs", "target_sympy_expr": "q"},
                ],
                "proposed_witness": [],
                "deductive_theorem_spine": [
                    "Strict concavity of 1 - exp(-P/P_char) on [0, infty)",
                    "Exponential convergence to q_ceil at infinity",
                ],
                "regime_of_validity": "Continuum random-deposition cross-section without discrete site exclusion",
                "distinguishing_corollary": "-log(1 - q/q_ceil) is strictly linear in P (unlike rational 1/q).",
                "expected_lean_imports": ["Mathlib.Analysis.SpecialFunctions.ExpDeriv"],
            },
            # 5. SURVIVES AS DISTINCT CLUSTER C (Two-tier heterogeneous dual-channel saturation)
            {
                "raw_card_id": "R5_two_channel_parallel_pool",
                "source_ring": "ring2_broad_structural",
                "provenance_meta": {
                    "citation_id": "arXiv:2208.04410",
                    "paper_title": "Bi-Modal Conductance Channels in Disorder-Broadened Networks",
                    "authors_short": "ambegaokar V.",
                    "source_discipline": "Disordered Transport",
                    "equation_locator": "Eq. (8)",
                },
                "structural_class": "variational_or_thermodynamic_extremum",
                "de_jargoned_mechanism_title": "Bi-Modal Parallel Capacity Superposition",
                "de_jargoned_hypothesis": "Two non-exchanging sub-ensembles with distinct characteristic thresholds saturate in parallel.",
                "source_postulates": [
                    {
                        "statement": "Parallel two-threshold rational sum",
                        "source_lhs": "J_tot",
                        "relation": "==",
                        "source_rhs": "C_1 * F / (F + F_1) + C_2 * F / (F + F_2)",
                    }
                ],
                "introduced_symbols": [
                    {"symbol": "q_c1", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": pos_bound},
                    {"symbol": "q_c2", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": pos_bound},
                    {"symbol": "P_t1", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "Pa", "si_dimensions": [1, -1, -2, 0, 0, 0, 0], "domain_bounds": pos_bound},
                    {"symbol": "P_t2", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "Pa", "si_dimensions": [1, -1, -2, 0, 0, 0, 0], "domain_bounds": pos_bound},
                ],
                "symbol_morphism": [
                    {"source_symbol": "J_tot", "target_sympy_expr": "q"},
                    {"source_symbol": "F", "target_sympy_expr": "P"},
                    {"source_symbol": "C_1", "target_sympy_expr": "q_c1"},
                    {"source_symbol": "C_2", "target_sympy_expr": "q_c2"},
                    {"source_symbol": "F_1", "target_sympy_expr": "P_t1"},
                    {"source_symbol": "F_2", "target_sympy_expr": "P_t2"},
                ],
                "proposed_witness": [],
                "deductive_theorem_spine": [
                    "Positive linear combination of strictly monotone concave functions is strictly monotone concave",
                    "Additivity of finite Filter.Tendsto limits q_c1 + q_c2",
                ],
                "regime_of_validity": "Static quenched bimodal threshold heterogeneity",
                "distinguishing_corollary": "1/q vs 1/P exhibits convex curvature bridging two distinct affine slopes.",
                "expected_lean_imports": ["Mathlib.Topology.Algebra.Order.LiminfLimsup"],
            },
            # 6. REJECTED BY GATE 1 (Author/Journal Prestige Leakage in double-blind field!)
            {
                "raw_card_id": "R6_prestige_leak_attempt",
                "source_ring": "ring2_broad_structural",
                "provenance_meta": {
                    "citation_id": "DOI:10.1038/s41567-024-9999",
                    "paper_title": "Universal Scaling of Bounded Transport",
                    "authors_short": "Onsager L.",
                    "source_discipline": "Nonequilibrium Physics",
                    "equation_locator": "Eq. (3)",
                },
                "structural_class": "variational_or_thermodynamic_extremum",
                "de_jargoned_mechanism_title": "Onsager Nature Physics Reciprocal Saturation",
                "de_jargoned_hypothesis": "Follows Onsager's famous theorem published in Nature Physics.",
                "source_postulates": [{"statement": "Flux", "source_lhs": "y", "relation": "==", "source_rhs": "a * x / (x + b)"}],
                "introduced_symbols": [
                    {"symbol": "a_p", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": pos_bound},
                    {"symbol": "b_p", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "Pa", "si_dimensions": [1, -1, -2, 0, 0, 0, 0], "domain_bounds": pos_bound},
                ],
                "symbol_morphism": [
                    {"source_symbol": "y", "target_sympy_expr": "q"},
                    {"source_symbol": "x", "target_sympy_expr": "P"},
                    {"source_symbol": "a", "target_sympy_expr": "a_p"},
                    {"source_symbol": "b", "target_sympy_expr": "b_p"},
                ],
                "proposed_witness": [],
                "deductive_theorem_spine": ["Lemma 1", "Lemma 2"],
                "regime_of_validity": "Near equilibrium",
                "distinguishing_corollary": "Linear onset.",
                "expected_lean_imports": ["Mathlib.Data.Real.Basic"],
            },
            # 7. REJECTED BY GATE 2 (Metaphor / Missing Scale Factor in Dimensionless Paper!)
            {
                "raw_card_id": "R7_dimensionless_unit_leak",
                "source_ring": "ring2_broad_structural",
                "provenance_meta": {
                    "citation_id": "arXiv:2301.11111",
                    "paper_title": "Dimensionless Mean-Field Percolation Curve",
                    "authors_short": "Stauffer D.",
                    "source_discipline": "Percolation Theory",
                    "equation_locator": "Eq. (5)",
                },
                "structural_class": "discrete_or_graph_combinatorial",
                "de_jargoned_mechanism_title": "Raw Dimensionless Exponential Transfer",
                "de_jargoned_hypothesis": "Naive copy of dimensionless percolation formula forgetting pressure scale P_0.",
                "source_postulates": [
                    {"statement": "Unscaled exponential of pressure", "source_lhs": "Y", "relation": "==", "source_rhs": "C_0 * (1 - exp(-X))"}
                ],
                "introduced_symbols": [
                    {"symbol": "C_0", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": pos_bound}
                ],
                "symbol_morphism": [
                    {"source_symbol": "Y", "target_sympy_expr": "q"},
                    {"source_symbol": "X", "target_sympy_expr": "P"},
                    {"source_symbol": "C_0", "target_sympy_expr": "C_0"},
                ],
                "proposed_witness": [],
                "deductive_theorem_spine": ["Cluster growth", "Exponential bound"],
                "regime_of_validity": "Infinite lattice",
                "distinguishing_corollary": "Unit-dependent exponent.",
                "expected_lean_imports": ["Mathlib.Data.Real.Basic"],
            },
            # 8. REJECTED BY GATE 3 (Cooperative Hill n=2 fails onset_power_exponent=1.0 & strictly_concave!)
            {
                "raw_card_id": "R8_cooperative_hill_dimer",
                "source_ring": "ring2_broad_structural",
                "provenance_meta": {
                    "citation_id": "DOI:10.1113/jphysiol.1910.sp001386",
                    "paper_title": "The Possible Effects of the Aggregation of the Molecules of Haemoglobin",
                    "authors_short": "Hill A.V.",
                    "source_discipline": "Physiology",
                    "equation_locator": "Eq. (2)",
                },
                "structural_class": "ode_or_kinetic_steady_state",
                "de_jargoned_mechanism_title": "Pairwise Cooperative Dimer Binding",
                "de_jargoned_hypothesis": "Simultaneous two-unit binding yields quadratic S-shaped onset.",
                "source_postulates": [
                    {"statement": "Quadratic cooperative dimer saturation", "source_lhs": "Y_b", "relation": "==", "source_rhs": "Y_m * c**2 / (c**2 + K_d**2)"}
                ],
                "introduced_symbols": [
                    {"symbol": "q_dim", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": pos_bound},
                    {"symbol": "P_dim", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "Pa", "si_dimensions": [1, -1, -2, 0, 0, 0, 0], "domain_bounds": pos_bound},
                ],
                "symbol_morphism": [
                    {"source_symbol": "Y_b", "target_sympy_expr": "q"},
                    {"source_symbol": "c", "target_sympy_expr": "P"},
                    {"source_symbol": "Y_m", "target_sympy_expr": "q_dim"},
                    {"source_symbol": "K_d", "target_sympy_expr": "P_dim"},
                ],
                "proposed_witness": [],
                "deductive_theorem_spine": ["Sigmoidal inflection", "Finite ceiling"],
                "regime_of_validity": "Obligate dimerization",
                "distinguishing_corollary": "Quadratic onset q ~ P^2.",
                "expected_lean_imports": ["Mathlib.Data.Real.Basic"],
            },
            # 9. REJECTED BY GATE 4 (Disproved baseline smuggled under new Acoustic Impedance variables!)
            {
                "raw_card_id": "R9_disguised_virial_baseline",
                "source_ring": "ring1_domain_foil",
                "provenance_meta": {
                    "citation_id": "arXiv:1911.00234",
                    "paper_title": "Second-Order Perturbative Surface Correction",
                    "authors_short": "virialson K.",
                    "source_discipline": "Surface Physics",
                    "equation_locator": "Eq. (14)",
                },
                "structural_class": "algebraic_conservation_or_symmetry",
                "de_jargoned_mechanism_title": "Second-Order Perturbative Flux Correction",
                "de_jargoned_hypothesis": "Leading linear response with quadratic crowding penalty.",
                # Wait: note that quadratic virial fails Gate 3 (+oo limit & monotonicity) first if not already caught,
                # whereas if boundary_regimes / monotonicity allowed unbounded growth, Gate 4 catches falsified baselines.
                # To isolate Gate 4 specifically in self-test, we ALSO test `_compile_falsified_baseline_signatures` directly!
                "source_postulates": [
                    {"statement": "Quadratic crowding", "source_lhs": "z", "relation": "==", "source_rhs": "g_1 * w - g_2 * w**2"}
                ],
                "introduced_symbols": [
                    {"symbol": "g1", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2 Pa^-1", "si_dimensions": [-1, -1, 2, 0, 0, 1, 0], "domain_bounds": pos_bound},
                    {"symbol": "g2", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2 Pa^-2", "si_dimensions": [-2, 0, 4, 0, 0, 1, 0], "domain_bounds": pos_bound},
                ],
                "symbol_morphism": [
                    {"source_symbol": "z", "target_sympy_expr": "q"},
                    {"source_symbol": "w", "target_sympy_expr": "P"},
                    {"source_symbol": "g_1", "target_sympy_expr": "g1"},
                    {"source_symbol": "g_2", "target_sympy_expr": "g2"},
                ],
                "proposed_witness": [
                    {"symbol": "P", "value": 0.5},
                    {"symbol": "q", "value": 0.75},
                    {"symbol": "g1", "value": 2.0},
                    {"symbol": "g2", "value": 1.0},
                ],
                "deductive_theorem_spine": ["Taylor truncation", "Quadratic bound"],
                "regime_of_validity": "Low pressure",
                "distinguishing_corollary": "Parabolic peak.",
                "expected_lean_imports": ["Mathlib.Data.Real.Basic"],
            },
        ],
    }


def _run_self_test() -> None:
    _, schemas = load_frontier_prompts_and_schemas()
    target_card = build_sample_seed_target_card()

    with tempfile.TemporaryDirectory(prefix="stage0_firewall_test_") as tmp_dir:
        s0_dir = Path(tmp_dir)
        lock_meta = initialize_locked_target_card(s0_dir, target_card, schemas["PhenomenonTargetCard"])
        locked_sha = lock_meta["observable_spec_sha256"]

        # Test A: Ring 2 jargon leak MUST raise SearchBoundaryViolationError
        bad_card = json.loads(json.dumps(target_card))
        bad_card["search_boundary_plan"]["ring2_de_jargoned_motif_queries"].append(
            "platinum gas adsorption kinetics steady state"
        )
        try:
            validate_search_boundary_plan(bad_card)
            raise AssertionError("Expected SearchBoundaryViolationError on Ring 2 jargon leak!")
        except SearchBoundaryViolationError:
            pass

        # Test B: Falsified-baseline test when Langmuir itself is added to `falsified_baselines`
        card_with_langmuir_falsified = json.loads(json.dumps(target_card))
        card_with_langmuir_falsified["falsified_baselines"].append(
            {
                "baseline_name": "Single-Site Langmuir Isotherm",
                "sympy_observable_expr": "q_m * P / (P + K_L)",
                "parameter_symbols": ["q_m", "K_L"],
                "rejection_reason": "Disproved by calorimetric heterogeneity in Seed Fig. 4.",
            }
        )
        base_sigs = _compile_falsified_baseline_signatures(card_with_langmuir_falsified)
        assert "curve:_u/(_u + 1)" in base_sigs, f"Expected canonical Langmuir signature, got {base_sigs}"

        # Test C: Full 9-card batch through all 6 gates
        raw_batch = build_sample_raw_literature_batch(locked_sha)
        packet, ledger = compile_and_compress_literature_batch(
            target_card,
            raw_batch,
            stage0_dir=s0_dir,
        )

        audit = packet["compression_audit"]
        assert audit["raw_cards_ingested"] == 9, audit
        assert audit["surviving_unique_mechanisms"] == 3, audit
        assert audit["merged_isomorphic_clones"] == 2, audit
        assert packet["proposer_payload_utf8_bytes"] <= DEFAULT_MAX_PAYLOAD_BYTES, packet["proposer_payload_utf8_bytes"]

        # Verify rejected cards failed at the exact expected gates
        rej_by_id = {r["raw_card_id"]: r["gate_failed"] for r in audit["rejected_cards"]}
        assert rej_by_id["R6_prestige_leak_attempt"] == "PROVENANCE_OR_SMUGGLING_GATE", rej_by_id
        assert rej_by_id["R7_dimensionless_unit_leak"] == "MORPHISM_OR_SI_UNIT_GATE", rej_by_id
        assert rej_by_id["R8_cooperative_hill_dimer"] == "GEOMETRY_OR_BOUNDARY_GATE", rej_by_id
        assert rej_by_id["R9_disguised_virial_baseline"] == "GEOMETRY_OR_BOUNDARY_GATE", rej_by_id

        # Verify Erlang, Michaelis-Menten, and Langmuir collapsed into 1 slot with 2 convergent citations!
        rational_entries = [e for e in ledger["entries"] if e["equivalence_signature"] == "curve:_u/(_u + 1)"]
        assert len(rational_entries) == 1, ledger
        assert len(rational_entries[0]["convergent_provenances"]) == 2, rational_entries[0]

        # Verify ZERO author names or DOIs leaked into the Stage 1 proposer_output JSON
        proposer_serialized = json.dumps(packet["proposer_output"])
        for forbidden_leak in ("Erlang", "Menten", "Langmuir", "Torquato", "Onsager", "10.1002", "10.1021", "arXiv"):
            assert forbidden_leak not in proposer_serialized, f"Citation leak '{forbidden_leak}' in Stage 1 payload!"

        # Test D: Verify Gate 4 specifically catches a saturating baseline (when R1/R2/R3 match falsified Langmuir)
        s0_dir_falsified = s0_dir / "langmuir_falsified_run"
        initialize_locked_target_card(
            s0_dir_falsified, card_with_langmuir_falsified, schemas["PhenomenonTargetCard"]
        )
        packet_f, _ = compile_and_compress_literature_batch(
            card_with_langmuir_falsified,
            raw_batch,
            stage0_dir=s0_dir_falsified,
        )
        rej_f = {r["raw_card_id"]: r["gate_failed"] for r in packet_f["compression_audit"]["rejected_cards"]}
        assert rej_f["R1_erlang_loss_blocking"] == "FALSIFIED_BASELINE_GATE", rej_f
        assert rej_f["R2_enzyme_substrate_complex"] == "FALSIFIED_BASELINE_GATE", rej_f
        assert rej_f["R3_domain_site_balance"] == "FALSIFIED_BASELINE_GATE", rej_f
        assert packet_f["compression_audit"]["surviving_unique_mechanisms"] == 2, packet_f["compression_audit"]

        # Test E: Tampering with locked PhenomenonTargetCard on disk MUST trigger SearchBoundaryViolationError
        locked_file = s0_dir / LOCKED_TARGET_FILENAME
        os.chmod(locked_file, stat.S_IRUSR | stat.S_IWUSR)
        locked_file.write_text(locked_file.read_text(encoding="utf-8") + " ", encoding="utf-8")
        try:
            verify_search_batch_against_boundary(target_card, raw_batch, stage0_dir=s0_dir)
            raise AssertionError("Expected SearchBoundaryViolationError on tampered target lock!")
        except SearchBoundaryViolationError:
            pass

    print(
        "STAGE0_BOUNDARY_FIREWALL_SELF_TEST_PASSED:",
        json.dumps(
            {
                "proposer_payload_utf8_bytes": packet["proposer_payload_utf8_bytes"],
                "max_allowed_payload_bytes": packet["max_allowed_payload_bytes"],
                "compression_audit": packet["compression_audit"],
                "provenance_ledger_summary": [
                    {
                        "id": e["anonymized_proposal_id"],
                        "sig": e["equivalence_signature"],
                        "primary": e["primary_provenance"]["source_discipline"],
                        "convergent_disciplines": [
                            c["source_discipline"] for c in e["convergent_provenances"]
                        ],
                    }
                    for e in ledger["entries"]
                ],
            },
            indent=2,
        ),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 0 Literature Search Boundary & Compression Firewall")
    parser.add_argument("--self-test", action="store_true", help="Run adversarial Stage 0 firewall self-test suite")
    parser.add_argument("--lock-target", type=Path, default=None, help="Path to PhenomenonTargetCard JSON to lock")
    parser.add_argument("--raw-batch", type=Path, default=None, help="Path to RawLiteratureSearchBatch JSON to compress")
    parser.add_argument("--stage0-dir", type=Path, default=Path("./stage0_workspace"))
    parser.add_argument("--lean-project-root", type=Path, default=None)
    args = parser.parse_args()

    if args.self_test:
        _run_self_test()
        return

    _, schemas = load_frontier_prompts_and_schemas()
    if args.lock_target and not args.raw_batch:
        card = json.loads(args.lock_target.read_text(encoding="utf-8"))
        meta = initialize_locked_target_card(args.stage0_dir, card, schemas["PhenomenonTargetCard"])
        print(json.dumps(meta, indent=2))
        return

    if args.lock_target and args.raw_batch:
        card = json.loads(args.lock_target.read_text(encoding="utf-8"))
        if not (args.stage0_dir / LOCKED_TARGET_FILENAME).exists():
            initialize_locked_target_card(args.stage0_dir, card, schemas["PhenomenonTargetCard"])
        batch = json.loads(args.raw_batch.read_text(encoding="utf-8"))
        packet, _ledger = compile_and_compress_literature_batch(
            card, batch, stage0_dir=args.stage0_dir, lean_project_root=args.lean_project_root
        )
        print(json.dumps(packet, indent=2))
        return

    parser.print_help()


if __name__ == "__main__":
    main()
