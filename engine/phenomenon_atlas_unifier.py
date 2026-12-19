#!/usr/bin/env python3
"""Incremental Phenomenon Atlas & Multi-Regime Mathematical Unification Engine.

Collects a large, growing set of local phenomena `{O_1, ..., O_K}` across a shared
physical state space in an append-only persistent atlas (`phenomenon_atlas.jsonl`),
compresses them in 0 LLM tokens into a `<= 6,144`-byte `SufficientPhenomenonBasis`
with Buckingham-Pi dimensionless groups and a directed Subsumption Lattice, and
scores candidate unified mathematical formulations via Specialization Closure +
Minimum Description Length (MDL) `UnificationGain`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import tempfile
from fractions import Fraction
from functools import reduce
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import jsonschema
import sympy as sp

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import literature_boundary_firewall as lbf
import triage_gatekeeper as tg

UNIFICATION_SPEC_MD = HERE / "phenomenon_unification_prompts_and_schemas.md"

REGISTRY_FILENAME = "state_space_registry.json"
ATLAS_JSONL_FILENAME = "phenomenon_atlas.jsonl"
ATLAS_PROVENANCE_FILENAME = "atlas_cluster_provenance.json"
SUFFICIENT_BASIS_FILENAME = "sufficient_phenomenon_basis.json"
FULL_EVIDENCE_SNAPSHOT_FILENAME = "atlas_full_evidence_snapshot.json"
UNIFIED_DECISION_FILENAME = "unified_theory_decision.json"

MAX_BASIS_UTF8_BYTES = 6144
PATCHWORK_AST_RE = re.compile(r"\b(?:Piecewise|ITE|Heaviside|DiracDelta| ceiling|floor)\b")


class AtlasConsistencyError(ValueError):
    """Raised when an incremental phenomenon attempts to mutate locked SI units or roles."""


def load_unification_prompts_and_schemas(
    spec_path: Path = UNIFICATION_SPEC_MD,
) -> Tuple[Dict[str, str], Dict[str, Dict[str, Any]]]:
    text = spec_path.read_text(encoding="utf-8")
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
        "StateSpaceRegistry",
        "LocalPhenomenonRecord",
        "SufficientPhenomenonBasis",
        "MasterUnificationProposalBatch",
        "UnifiedTheoryDecisionPacket",
    }
    missing = required - set(schemas.keys())
    if missing:
        raise RuntimeError(f"Unification spec missing schemas: {sorted(missing)}")
    return prompts, schemas


# =============================================================================
# TIER 1: Persistent Shared State-Space Registry & O(1) Incremental Ingestion
# =============================================================================
def init_atlas(atlas_dir: Path, registry: Dict[str, Any]) -> Path:
    """Initializes an incremental persistent Phenomenon Atlas directory on disk."""
    _, schemas = load_unification_prompts_and_schemas()
    jsonschema.validate(registry, schemas["StateSpaceRegistry"])

    names = [s["symbol"] for s in registry["canonical_symbols"]]
    if len(names) != len(set(names)):
        raise AtlasConsistencyError(f"Duplicate canonical symbols in StateSpaceRegistry: {names}")

    atlas_dir.mkdir(parents=True, exist_ok=True)
    reg_path = atlas_dir / REGISTRY_FILENAME
    reg_path.write_text(json.dumps(registry, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    jsonl_path = atlas_dir / ATLAS_JSONL_FILENAME
    if not jsonl_path.exists():
        jsonl_path.write_text("", encoding="utf-8")
    return reg_path


def load_registry(atlas_dir: Path) -> Dict[str, Any]:
    reg_path = atlas_dir / REGISTRY_FILENAME
    if not reg_path.exists():
        raise FileNotFoundError(f"Missing {REGISTRY_FILENAME} in {atlas_dir}; run init_atlas first.")
    return json.loads(reg_path.read_text(encoding="utf-8"))


def load_atlas_entries(atlas_dir: Path) -> List[Dict[str, Any]]:
    jsonl_path = atlas_dir / ATLAS_JSONL_FILENAME
    if not jsonl_path.exists():
        return []
    entries: List[Dict[str, Any]] = []
    for line in jsonl_path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s:
            entries.append(json.loads(s))
    return entries


def _build_registry_maps(
    registry: Dict[str, Any],
    extra_symbols: Optional[List[Dict[str, Any]]] = None,
) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, sp.Symbol], Dict[sp.Symbol, Tuple[Fraction, ...]]]:
    meta_map: Dict[str, Dict[str, Any]] = {}
    sym_map: Dict[str, sp.Symbol] = {}
    dim_map: Dict[sp.Symbol, Tuple[Fraction, ...]] = {}

    for item in list(registry["canonical_symbols"]) + list(extra_symbols or []):
        sname = item["symbol"]
        meta_map[sname] = item
        s_obj = lbf._build_sympy_symbol(sname, item["domain_bounds"])
        sym_map[sname] = s_obj
        dim_map[s_obj] = tuple(Fraction(int(x)) for x in item["si_dimensions"])
    return meta_map, sym_map, dim_map


def append_phenomenon_to_atlas(
    atlas_dir: Path,
    record: Dict[str, Any],
) -> Dict[str, Any]:
    """Validates, unit-checks, aligns, and appends one `LocalPhenomenonRecord` in O(1) time."""
    _, schemas = load_unification_prompts_and_schemas()
    jsonschema.validate(record, schemas["LocalPhenomenonRecord"])
    registry = load_registry(atlas_dir)

    existing_by_name = {s["symbol"]: s for s in registry["canonical_symbols"]}
    registry_updated = False

    # 1. Monotonic extension check: new physical variables may be added, existing SI units are immutable
    for ext in record["introduced_registry_extensions"]:
        ename = ext["symbol"]
        if ename in existing_by_name:
            prev = existing_by_name[ename]
            if prev["si_dimensions"] != ext["si_dimensions"] or prev["role"] != ext["role"]:
                raise AtlasConsistencyError(
                    f"Phenomenon '{record['phenomenon_id']}' tried to mutate existing symbol "
                    f"'{ename}' from (role={prev['role']}, dims={prev['si_dimensions']}) "
                    f"to (role={ext['role']}, dims={ext['si_dimensions']})."
                )
        else:
            registry["canonical_symbols"].append(ext)
            existing_by_name[ename] = ext
            registry_updated = True

    # Declare transient local law parameters (slope constants in local empirical fits)
    local_param_metas: List[Dict[str, Any]] = []
    pos_bounds = {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}
    for lp in record["local_law_parameters"]:
        if lp not in existing_by_name:
            local_param_metas.append(
                {
                    "symbol": lp,
                    "role": "fixed_parameter",
                    "lean_carrier_type": "Real",
                    "physical_units": "local_fit_param",
                    "si_dimensions": [0, 0, 0, 0, 0, 0, 0],
                    "domain_bounds": pos_bounds,
                }
            )

    meta_map, sym_map, dim_map = _build_registry_maps(registry, extra_symbols=local_param_metas)

    obs_name = record["primary_observable"]
    ctrl_name = record["primary_control_variable"]
    if obs_name not in existing_by_name:
        raise AtlasConsistencyError(f"primary_observable '{obs_name}' not in StateSpaceRegistry.")
    if ctrl_name not in existing_by_name:
        raise AtlasConsistencyError(f"primary_control_variable '{ctrl_name}' not in StateSpaceRegistry.")
    for v_name in record["varied_variables"]:
        if v_name not in existing_by_name:
            raise AtlasConsistencyError(f"varied_variable '{v_name}' not in StateSpaceRegistry.")

    # 2. Verify symbol_alignment maps cleanly into canonical StateSpaceRegistry symbols
    paper_to_canon: Dict[sp.Symbol, sp.Expr] = {}
    paper_syms: Dict[str, sp.Symbol] = {}
    for al in record["symbol_alignment"]:
        p_name = al["paper_symbol"]
        tgt_expr = tg._parse_expr(al["canonical_sympy_expr"], sym_map)
        unknown = [str(s) for s in tgt_expr.free_symbols if s.name not in meta_map]
        if unknown:
            raise AtlasConsistencyError(
                f"Alignment for '{p_name}' references unknown symbols {unknown}."
            )
        p_sym = sp.Symbol(f"__paper_{p_name}", real=True)
        paper_syms[p_name] = p_sym
        paper_to_canon[p_sym] = tgt_expr

    # 3. Parse optional `local_sympy_law`, verify SI units (when purely over registry symbols), & compute curve signature
    canonical_law_str: Optional[str] = None
    curve_sig = f"qualitative:{record['operator_time_class']}:{record['geometry_invariants']['second_derivative_regime']}"

    if record["local_sympy_law"] is not None:
        raw_law = record["local_sympy_law"].strip()
        rhs_raw = raw_law.split("==", 1)[1].strip() if "==" in raw_law else raw_law
        # Parse either in paper symbols (if aligned) or directly in canonical symbols
        combined_ns = {**sym_map, **paper_syms}
        parsed_rhs = tg._parse_expr(rhs_raw, combined_ns).xreplace(paper_to_canon)
        unknown_law = [str(s) for s in parsed_rhs.free_symbols if s.name not in meta_map]
        if unknown_law:
            raise AtlasConsistencyError(
                f"local_sympy_law '{raw_law}' contains unaligned symbols {unknown_law}."
            )

        # If zero ad-hoc untyped local_law_parameters are used, enforce strict 7D SI dimensional equality!
        uses_adhoc = any(s.name in {m["symbol"] for m in local_param_metas} for s in parsed_rhs.free_symbols)
        if not uses_adhoc:
            rhs_dim = tg.infer_si_dimensions(parsed_rhs, dim_map)
            obs_dim = dim_map[sym_map[obs_name]]
            if rhs_dim != obs_dim:
                raise AtlasConsistencyError(
                    f"SI dimension mismatch in local_sympy_law for '{record['phenomenon_id']}': "
                    f"{obs_name} has {list(obs_dim)} vs law {list(rhs_dim)}."
                )

        canonical_law_str = str(sp.simplify(parsed_rhs))
        param_metas_for_sig = [
            m
            for name, m in meta_map.items()
            if name not in (obs_name, ctrl_name) and sym_map[name] in parsed_rhs.free_symbols
        ]
        curve_sig = lbf.compute_canonical_curve_signature(
            parsed_rhs,
            sym_map[ctrl_name],
            param_metas_for_sig,
            sym_map,
        )

    record_sha = lbf.sha256_json(record)
    existing_entries = load_atlas_entries(atlas_dir)
    if any(e["record_sha256"] == record_sha or e["record"]["phenomenon_id"] == record["phenomenon_id"] for e in existing_entries):
        return {
            "status": "DUPLICATE_SKIPPED",
            "phenomenon_id": record["phenomenon_id"],
            "record_sha256": record_sha,
            "total_records": len(existing_entries),
        }

    if registry_updated:
        jsonschema.validate(registry, schemas["StateSpaceRegistry"])
        (atlas_dir / REGISTRY_FILENAME).write_text(
            json.dumps(registry, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )

    stored_entry = {
        "record_sha256": record_sha,
        "canonical_law_expr": canonical_law_str,
        "canonical_curve_signature": curve_sig,
        "record": record,
    }
    with (atlas_dir / ATLAS_JSONL_FILENAME).open("a", encoding="utf-8") as f:
        f.write(json.dumps(stored_entry, sort_keys=True) + "\n")

    return {
        "status": "APPENDED",
        "phenomenon_id": record["phenomenon_id"],
        "record_sha256": record_sha,
        "canonical_curve_signature": curve_sig,
        "total_records": len(existing_entries) + 1,
    }


# =============================================================================
# TIER 2: Buckingham-Pi Nullspace, Subsumption Lattice & <= 6 KB Basis Compiler
# =============================================================================
def _lcm(a: int, b: int) -> int:
    return abs(a * b) // math.gcd(a, b) if a and b else 0


def compute_buckingham_pi_groups(registry: Dict[str, Any]) -> List[str]:
    """Computes exact dimensionless Buckingham-Pi groups via rational nullspace of the 7xM SI matrix."""
    syms = registry["canonical_symbols"]
    if not syms:
        return []

    # Build 7 x M matrix where column j is symbol j's 7D SI exponent vector
    cols = [s["si_dimensions"] for s in syms]
    rows = [[cols[j][i] for j in range(len(syms))] for i in range(7)]
    mat = sp.Matrix(rows)
    null_vecs = mat.nullspace()

    pi_groups: List[str] = []
    for idx, vec in enumerate(null_vecs, 1):
        rats = [sp.Rational(vec[j]) for j in range(len(syms))]
        denoms = [int(r.q) for r in rats if r != 0]
        mult = reduce(_lcm, denoms, 1) if denoms else 1
        ints = [int(r * mult) for r in rats]
        nonzero_gcd = reduce(math.gcd, [abs(x) for x in ints if x != 0], 0)
        if nonzero_gcd > 1:
            ints = [x // nonzero_gcd for x in ints]
        # Orient sign so first non-zero exponent is positive
        first_nz = next((x for x in ints if x != 0), 1)
        if first_nz < 0:
            ints = [-x for x in ints]

        num_parts: List[str] = []
        den_parts: List[str] = []
        for s_meta, exp_i in zip(syms, ints):
            name = s_meta["symbol"]
            if exp_i > 0:
                num_parts.append(name if exp_i == 1 else f"{name}**{exp_i}")
            elif exp_i < 0:
                ae = -exp_i
                den_parts.append(name if ae == 1 else f"{name}**{ae}")

        num_str = " * ".join(num_parts) if num_parts else "1"
        expr_str = f"{num_str} / ({' * '.join(den_parts)})" if len(den_parts) > 1 else (
            f"{num_str} / {den_parts[0]}" if len(den_parts) == 1 else num_str
        )
        pi_groups.append(f"Pi_{idx} = {expr_str}"[:120])
    return pi_groups


def _recommend_paradigms(clusters: List[Dict[str, Any]]) -> List[str]:
    op_classes = {c["operator_time_class"] for c in clusters}
    geom_classes = {c["conservation_geometry_class"] for c in clusters}
    curv_classes = {c["geometry_invariants"]["second_derivative_regime"] for c in clusters}
    max_axes = max((len(c["varied_variables"]) for c in clusters), default=1)

    recs: List[str] = []
    if "monotone_relaxation" in op_classes:
        recs.append("dissipative_gradient_flow_ode")
    if (
        max_axes >= 2
        or "hysteretic_bifurcation" in op_classes
        or "has_positive_inflection" in curv_classes
    ):
        recs.append("variational_free_energy")
    if "stochastic_fluctuation" in op_classes:
        recs.append("stochastic_master_equation")
    if "conserved_integral" in geom_classes or "oscillatory_wave" in op_classes:
        recs.append("conservation_constitutive_pde")
    if all(c["canonical_curve_signature"].startswith("curve:_u") and "+" not in c["canonical_curve_signature"] for c in clusters):
        recs.append("renormalization_scaling_law")
    if not recs:
        recs.append("variational_free_energy")
    return recs[:5]


def compile_atlas_basis(
    atlas_dir: Path,
    consensus_conflict_min_weight: int = 3,
    max_basis_bytes: int = MAX_BASIS_UTF8_BYTES,
    anomaly_policy: str = "trigger_only",
) -> Dict[str, Any]:
    """Compresses all K entries in `phenomenon_atlas.jsonl` into a `<= 6,144`-byte basis at 0 tokens."""
    _, schemas = load_unification_prompts_and_schemas()
    registry = load_registry(atlas_dir)
    entries = load_atlas_entries(atlas_dir)
    if not entries:
        raise ValueError("Phenomenon Atlas is empty; append at least one LocalPhenomenonRecord first.")

    atlas_sha = hashlib.sha256(
        "\n".join(sorted(e["record_sha256"] for e in entries)).encode("utf-8")
    ).hexdigest()

    # 1. Group into equivalence clusters
    raw_groups: Dict[Tuple[Any, ...], List[Dict[str, Any]]] = {}
    for ent in entries:
        rec = ent["record"]
        geom = rec["geometry_invariants"]
        b_key = tuple(
            (b["variable"], b["approaches"], b["expected_limit_kind"])
            for b in sorted(rec["boundary_regimes"], key=lambda x: (x["variable"], x["approaches"]))
        )
        key = (
            rec["primary_observable"],
            rec["primary_control_variable"],
            tuple(sorted(rec["varied_variables"])),
            rec["operator_time_class"],
            rec["conservation_geometry_class"],
            ent["canonical_curve_signature"],
            geom["first_derivative_sign"],
            geom["second_derivative_regime"],
            geom["onset_power_exponent"],
            b_key,
        )
        raw_groups.setdefault(key, []).append(ent)

    # 2. Quarantine isolated 1-paper measurement artifacts that directly contradict high-weight consensus
    #    on the EXACT same (observable, varied_variables, operator_time_class, fixed_conditions)!
    condition_buckets: Dict[Tuple[Any, ...], List[Tuple[Tuple[Any, ...], List[Dict[str, Any]]]]] = {}
    for g_key, members in raw_groups.items():
        sample_rec = members[0]["record"]
        cond_key = (
            sample_rec["primary_observable"],
            sample_rec["primary_control_variable"],
            tuple(sorted(sample_rec["varied_variables"])),
            sample_rec["operator_time_class"],
            tuple(sorted(sample_rec["fixed_conditions"])),
        )
        condition_buckets.setdefault(cond_key, []).append((g_key, members))

    import physics_epistemic_engine as pee

    quarantined: List[Dict[str, str]] = []
    anomaly_triggers: List[Dict[str, Any]] = []
    promoted_anomaly_ids: Set[str] = set()
    surviving_groups: List[List[Dict[str, Any]]] = []

    for _cond_key, bucket in condition_buckets.items():
        max_w = max(len(m) for _, m in bucket)
        consensus_members = [m for _, m in bucket if len(m) == max_w][0]
        cons_rec = consensus_members[0]["record"]

        for _g_key, members in bucket:
            if max_w >= consensus_conflict_min_weight and len(members) == 1 and members is not consensus_members:
                cand_rec = members[0]["record"]
                anom = pee.classify_physical_anomaly(cons_rec, cand_rec)
                if anom["structured"] and anomaly_policy in ("trigger_only", "promote_hidden_variable"):
                    anomaly_triggers.append(
                        {
                            "phenomenon_id": cand_rec["phenomenon_id"],
                            "anomaly_kind": anom["anomaly_kind"],
                            "candidate_hidden_variables": anom["candidate_hidden_variables"],
                            "hypothesis_prompt": anom["hypothesis_prompt"],
                        }
                    )
                if anom["structured"] and anomaly_policy == "promote_hidden_variable":
                    promoted_anomaly_ids.add(cand_rec["phenomenon_id"])
                    surviving_groups.append(members)
                else:
                    quarantined.append(
                        {
                            "phenomenon_id": cand_rec["phenomenon_id"],
                            "reason": (
                                f"Singleton conflicts with weight-{max_w} consensus '{cons_rec['regime_title']}' "
                                f"under identical conditions {cons_rec['fixed_conditions']}."
                            )[:160],
                        }
                    )
            else:
                surviving_groups.append(members)

    # Normalize member order inside every group for strict order-invariance (`P0-05-b`)
    def _dedup_group_members(members: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, str]]]:
        ordered = sorted(
            members,
            key=lambda e: (e["record"]["phenomenon_id"], e["record"]["source_paper_id"], e["record_sha256"]),
        )
        unique_members: List[Dict[str, Any]] = []
        dup_ledger: List[Dict[str, str]] = []
        seen_papers: Dict[str, str] = {}
        seen_tables: Dict[str, str] = {}
        for m in ordered:
            rec = m["record"]
            pid = rec["phenomenon_id"]
            paper_id = rec["source_paper_id"]
            emp = rec.get("empirical_dataset") or []
            table_sig = ""
            if emp:
                norm_pts = sorted((round(float(p["x_value"]), 6), round(float(p["y_value"]), 6)) for p in emp)
                table_sig = hashlib.sha256(json.dumps(norm_pts).encode("utf-8")).hexdigest()[:20]

            dup_of: Optional[str] = None
            if paper_id in seen_papers:
                dup_of = seen_papers[paper_id]
            elif table_sig and table_sig in seen_tables:
                dup_of = seen_tables[table_sig]

            if dup_of is not None:
                dup_ledger.append(
                    {
                        "phenomenon_id": pid,
                        "source_paper_id": paper_id,
                        "duplicate_of_phenomenon_id": dup_of,
                        "reason": "near_duplicate_source_or_identical_table",
                    }
                )
                continue
            seen_papers[paper_id] = pid
            if table_sig:
                seen_tables[table_sig] = pid
            unique_members.append(m)
        return unique_members, dup_ledger

    deduped_surviving: List[Tuple[List[Dict[str, Any]], List[Dict[str, str]]]] = [
        _dedup_group_members(m) for m in surviving_groups
    ]
    # Sort clusters deterministically by (independent_support_weight DESC, len(varied_variables) DESC, medoid phenomenon_id ASC)
    deduped_surviving.sort(key=lambda pair: pair[0][0]["record"]["phenomenon_id"])
    deduped_surviving.sort(
        key=lambda pair: (
            len(pair[0]),
            len(pair[0][0]["record"]["varied_variables"]),
        ),
        reverse=True,
    )

    prelim_clusters: List[Dict[str, Any]] = []
    provenance_map: Dict[str, List[Dict[str, str]]] = {}
    full_cluster_evidence: Dict[str, Dict[str, Any]] = {}

    for idx, (members, dup_entries) in enumerate(deduped_surviving, 1):
        medoid = members[0]["record"]
        short_slug = re.sub(r"[^a-z0-9]+", "_", medoid["operator_time_class"].lower()).strip("_")[:14]
        cid = f"C{idx}_{short_slug}"
        cl_entry: Dict[str, Any] = {
            "cluster_id": cid,
            "basis_role": "promoted_anomaly" if medoid["phenomenon_id"] in promoted_anomaly_ids else "core_medoid",
            "support_weight": len(members),
            "medoid_regime_title": medoid["regime_title"],
            "primary_observable": medoid["primary_observable"],
            "primary_control_variable": medoid["primary_control_variable"],
            "varied_variables": sorted(set(medoid["varied_variables"])),
            "operator_time_class": medoid["operator_time_class"],
            "conservation_geometry_class": medoid["conservation_geometry_class"],
            "canonical_curve_signature": members[0]["canonical_curve_signature"][:160],
            "geometry_invariants": medoid["geometry_invariants"],
            "boundary_regimes": medoid["boundary_regimes"],
        }
        # Prompt-facing basis keeps compact <=12 points preview, while full_cluster_evidence preserves ALL points & papers (`P0-05`)!
        merged_full_points: List[Dict[str, Any]] = []
        for m in members:
            m_rec = m["record"]
            for pt_i, pt in enumerate(m_rec.get("empirical_dataset") or []):
                row_copy = dict(pt)
                row_copy["sample_id"] = f"{m_rec['phenomenon_id']}#pt{pt_i}"
                row_copy["source_group_id"] = m_rec["source_paper_id"]
                merged_full_points.append(row_copy)
        merged_full_points.sort(key=lambda p: (float(p["x_value"]), float(p["y_value"]), p["sample_id"]))

        if medoid.get("empirical_dataset"):
            cl_entry["empirical_dataset"] = list(medoid["empirical_dataset"])[:12]
        elif merged_full_points:
            cl_entry["empirical_dataset"] = [
                {k: v for k, v in p.items() if k in ("x_value", "y_value", "sigma_y")}
                for p in merged_full_points[:12]
            ]

        prelim_clusters.append(cl_entry)
        provenance_map[cid] = [
            {
                "phenomenon_id": m["record"]["phenomenon_id"],
                "source_paper_id": m["record"]["source_paper_id"],
                "regime_title": m["record"]["regime_title"],
            }
            for m in members
        ]
        full_cluster_evidence[cid] = {
            "cluster_id": cid,
            "independent_support_weight": len(members),
            "duplicate_publications": dup_entries,
            "full_empirical_dataset": merged_full_points,
            "cluster_descriptor": {k: v for k, v in cl_entry.items() if k != "empirical_dataset"},
        }

    # 3. Build Directed Subsumption Lattice (`C_special -> C_general`)
    edges: List[Dict[str, str]] = []
    has_outgoing: Set[str] = set()
    has_incoming: Set[str] = set()

    for ca in prelim_clusters:
        for cb in prelim_clusters:
            if ca["cluster_id"] == cb["cluster_id"]:
                continue
            va = set(ca["varied_variables"])
            vb = set(cb["varied_variables"])

            # Relation A: Dynamical steady-state (`t -> +oo` of monotone relaxation)
            if (
                ca["operator_time_class"] == "static_equilibrium"
                and cb["operator_time_class"] == "monotone_relaxation"
                and ca["primary_control_variable"] in vb
            ):
                edges.append(
                    {
                        "specialized_cluster_id": ca["cluster_id"],
                        "general_cluster_id": cb["cluster_id"],
                        "relation_kind": "dynamical_steady_state",
                        "transition_note": f"{ca['cluster_id']} is the stationary t->+oo manifold of {cb['cluster_id']}.",
                    }
                )
                has_outgoing.add(ca["cluster_id"])
                has_incoming.add(cb["cluster_id"])
                continue

            if ca["primary_observable"] != cb["primary_observable"]:
                continue

            # Relation B: Dimensional slice (strict subset of varied control variables)
            if (
                va < vb
                and ca["operator_time_class"] == cb["operator_time_class"]
            ):
                extra_axes = sorted(vb - va)
                edges.append(
                    {
                        "specialized_cluster_id": ca["cluster_id"],
                        "general_cluster_id": cb["cluster_id"],
                        "relation_kind": "dimensional_slice",
                        "transition_note": f"{ca['cluster_id']} holds {extra_axes} constant inside {cb['cluster_id']}.",
                    }
                )
                has_outgoing.add(ca["cluster_id"])
                has_incoming.add(cb["cluster_id"])
                continue

            # Relation C: Asymptotic onset limit (`x -> 0+` power law of a saturating curve)
            cb_limits = {b["approaches"]: b["expected_limit_kind"] for b in cb["boundary_regimes"]}
            ca_limits = {b["approaches"]: b["expected_limit_kind"] for b in ca["boundary_regimes"]}
            if (
                ca["primary_control_variable"] == cb["primary_control_variable"]
                and ca["canonical_curve_signature"] in ("curve:_u", "curve:_u**2")
                and ca_limits.get("+oo") in ("plus_infinity", None)
                and cb_limits.get("+oo") == "positive_finite"
                and ca["geometry_invariants"]["onset_power_exponent"] is not None
                and ca["geometry_invariants"]["onset_power_exponent"]
                == cb["geometry_invariants"]["onset_power_exponent"]
            ):
                edges.append(
                    {
                        "specialized_cluster_id": ca["cluster_id"],
                        "general_cluster_id": cb["cluster_id"],
                        "relation_kind": "asymptotic_onset_limit",
                        "transition_note": (
                            f"{ca['cluster_id']} is the {ca['primary_control_variable']}->0+ onset of {cb['cluster_id']}."
                        )[:140],
                    }
                )
                has_outgoing.add(ca["cluster_id"])
                has_incoming.add(cb["cluster_id"])
                continue

            # Relation D: Perturbative regime transition (concave non-interacting -> cooperative inflection/hysteresis)
            if (
                ca["primary_control_variable"] == cb["primary_control_variable"]
                and ca["geometry_invariants"]["second_derivative_regime"] == "strictly_concave"
                and (
                    cb["geometry_invariants"]["second_derivative_regime"] == "has_positive_inflection"
                    or cb["operator_time_class"] == "hysteretic_bifurcation"
                )
            ):
                edges.append(
                    {
                        "specialized_cluster_id": ca["cluster_id"],
                        "general_cluster_id": cb["cluster_id"],
                        "relation_kind": "perturbative_regime_transition",
                        "transition_note": (
                            f"{ca['cluster_id']} is the zero-coupling concave limit of cooperative {cb['cluster_id']}."
                        )[:140],
                    }
                )
                has_outgoing.add(ca["cluster_id"])
                has_incoming.add(cb["cluster_id"])

    # Assign structural roles in the basis
    top_medoid_curv = prelim_clusters[0]["geometry_invariants"]["second_derivative_regime"]
    for c in prelim_clusters:
        cid = c["cluster_id"]
        if c["basis_role"] == "promoted_anomaly":
            continue
        if cid in has_incoming and cid not in has_outgoing:
            c["basis_role"] = "maximal_parent"
        elif (
            c["geometry_invariants"]["second_derivative_regime"] != top_medoid_curv
            and c["geometry_invariants"]["second_derivative_regime"] != "unspecified"
        ):
            c["basis_role"] = "boundary_counterexample"
        else:
            c["basis_role"] = "core_medoid"

    # Prioritize spanning basis: maximal_parent & promoted_anomaly & boundary_counterexample & high-weight core_medoids (max 8)
    role_priority = {"maximal_parent": 3, "promoted_anomaly": 2, "boundary_counterexample": 1, "core_medoid": 0}
    selected = sorted(
        prelim_clusters,
        key=lambda c: (role_priority[c["basis_role"]], c["support_weight"]),
        reverse=True,
    )[:8]
    # Keep deterministic cluster ID order
    selected.sort(key=lambda c: int(c["cluster_id"].split("_", 1)[0][1:]))
    kept_ids = {c["cluster_id"] for c in selected}
    kept_edges = [
        e for e in edges if e["specialized_cluster_id"] in kept_ids and e["general_cluster_id"] in kept_ids
    ]

    pi_groups = compute_buckingham_pi_groups(registry)
    rec_paradigms = _recommend_paradigms(selected)

    basis: Dict[str, Any] = {
        "registry_id": registry["registry_id"],
        "atlas_snapshot_sha256": atlas_sha,
        "total_records_ingested": len(entries),
        "buckingham_pi_groups": pi_groups,
        "recommended_paradigms": rec_paradigms,
        "spanning_clusters": selected,
        "subsumption_edges": kept_edges,
        "quarantined_anomalies": quarantined,
        "basis_utf8_bytes": 1,
    }
    if anomaly_triggers:
        basis["anomaly_hidden_variable_triggers"] = anomaly_triggers[:4]

    # Snapshot full declared target clusters BEFORE prompt-budget trimming (`P0-05-4`)
    declared_target_cluster_ids = [c["cluster_id"] for c in selected]
    full_evidence_snapshot = {
        "schema_version": "atlas_full_evidence.v1",
        "registry_id": registry["registry_id"],
        "atlas_snapshot_sha256": atlas_sha,
        "declared_target_cluster_ids": declared_target_cluster_ids,
        "clusters": {
            cid: {
                **full_cluster_evidence[cid],
                "cluster_descriptor": {
                    **full_cluster_evidence[cid]["cluster_descriptor"],
                    "basis_role": next(c["basis_role"] for c in selected if c["cluster_id"] == cid),
                },
            }
            for cid in declared_target_cluster_ids
        },
    }

    basis_bytes = len(lbf.canonical_json_bytes(basis))
    if basis_bytes > max_basis_bytes:
        for cl_trim in basis["spanning_clusters"]:
            if "empirical_dataset" in cl_trim and len(cl_trim["empirical_dataset"]) > 6:
                cl_trim["empirical_dataset"] = cl_trim["empirical_dataset"][:6]
        # Snapshot full declared target clusters BEFORE prompt-budget trimming (`P0-05-4`)
    declared_target_cluster_ids = [c["cluster_id"] for c in selected]
    full_evidence_snapshot = {
        "schema_version": "atlas_full_evidence.v1",
        "registry_id": registry["registry_id"],
        "atlas_snapshot_sha256": atlas_sha,
        "declared_target_cluster_ids": declared_target_cluster_ids,
        "clusters": {
            cid: {
                **full_cluster_evidence[cid],
                "cluster_descriptor": {
                    **full_cluster_evidence[cid]["cluster_descriptor"],
                    "basis_role": next(c["basis_role"] for c in selected if c["cluster_id"] == cid),
                },
            }
            for cid in declared_target_cluster_ids
        },
    }

    basis_bytes = len(lbf.canonical_json_bytes(basis))
    while basis_bytes > max_basis_bytes and len(basis["spanning_clusters"]) > 2:
        dropped = basis["spanning_clusters"].pop()
        d_id = dropped["cluster_id"]
        basis["subsumption_edges"] = [
            e
            for e in basis["subsumption_edges"]
            if e["specialized_cluster_id"] != d_id and e["general_cluster_id"] != d_id
        ]
        # Snapshot full declared target clusters BEFORE prompt-budget trimming (`P0-05-4`)
    declared_target_cluster_ids = [c["cluster_id"] for c in selected]
    full_evidence_snapshot = {
        "schema_version": "atlas_full_evidence.v1",
        "registry_id": registry["registry_id"],
        "atlas_snapshot_sha256": atlas_sha,
        "declared_target_cluster_ids": declared_target_cluster_ids,
        "clusters": {
            cid: {
                **full_cluster_evidence[cid],
                "cluster_descriptor": {
                    **full_cluster_evidence[cid]["cluster_descriptor"],
                    "basis_role": next(c["basis_role"] for c in selected if c["cluster_id"] == cid),
                },
            }
            for cid in declared_target_cluster_ids
        },
    }

    basis_bytes = len(lbf.canonical_json_bytes(basis))

    basis["basis_utf8_bytes"] = len(lbf.canonical_json_bytes(basis))
    if basis["basis_utf8_bytes"] > max_basis_bytes:
        raise ValueError(f"SufficientPhenomenonBasis ({basis['basis_utf8_bytes']}B) exceeds {max_basis_bytes}B cap.")

    jsonschema.validate(basis, schemas["SufficientPhenomenonBasis"])

    (atlas_dir / SUFFICIENT_BASIS_FILENAME).write_text(
        json.dumps(basis, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (atlas_dir / FULL_EVIDENCE_SNAPSHOT_FILENAME).write_text(
        json.dumps(full_evidence_snapshot, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (atlas_dir / ATLAS_PROVENANCE_FILENAME).write_text(
        json.dumps(provenance_map, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return basis


# =============================================================================
# TIER 3: Zero-Token Specialization Closure & MDL Unification Tournament
# =============================================================================
def _count_cluster_invariants(cluster: Dict[str, Any]) -> int:
    geom = cluster["geometry_invariants"]
    cnt = 1 + len(cluster["boundary_regimes"])
    if geom["first_derivative_sign"] != "unspecified":
        cnt += 1
    if geom["second_derivative_regime"] != "unspecified":
        cnt += 1
    if geom["onset_power_exponent"] is not None:
        cnt += 1
    return cnt


def _verify_single_regime_specialization(
    cluster: Dict[str, Any],
    spec: Dict[str, Any],
    parsed_master_postulates: List[Tuple[sp.Expr, str, sp.Expr]],
    all_metas: List[Dict[str, Any]],
    sym_map: Dict[str, sp.Symbol],
    dim_map: Dict[sp.Symbol, Tuple[Fraction, ...]],
) -> Optional[str]:
    """Verifies that applying `spec.substitutions` to `master_postulates` entails `cluster`."""
    bounds_map = {m["symbol"]: dict(m["domain_bounds"]) for m in all_metas}
    subs_expr_map: Dict[sp.Symbol, sp.Expr] = {}

    for sub_item in spec["substitutions"]:
        t_name = sub_item["target_symbol"]
        if t_name not in sym_map:
            return f"Substitution references unknown symbol '{t_name}'."
        t_sym = sym_map[t_name]
        a_expr = tg._parse_expr(sub_item["assigned_sympy_expr"], sym_map)
        if a_expr != 0:
            d_t = dim_map[t_sym]
            d_a = tg.infer_si_dimensions(a_expr, dim_map)
            if d_t != d_a:
                return f"Substitution '{t_name} = {a_expr}' violates SI units ({list(d_t)} != {list(d_a)})."
        else:
            # Allow boundary limit `param -> 0` (e.g., E_int = 0 or dq_dt = 0) in witness bounds
            if bounds_map[t_name].get("min_value") == 0.0:
                bounds_map[t_name]["min_inclusive"] = True
        subs_expr_map[t_sym] = a_expr

    specialized_postulates: List[Tuple[sp.Expr, str, sp.Expr]] = []
    for lhs, rel, rhs in parsed_master_postulates:
        s_lhs = sp.simplify(lhs.xreplace(subs_expr_map))
        s_rhs = sp.simplify(rhs.xreplace(subs_expr_map))
        if s_lhs == s_rhs and rel == "==":
            continue
        specialized_postulates.append((s_lhs, rel, s_rhs))

    if not specialized_postulates:
        return "Specialization collapsed all master postulates into trivial 0 == 0."

    obs_name = cluster["primary_observable"]
    ctrl_name = cluster["primary_control_variable"]

    # Filter active symbols remaining after constant/zero substitutions, treating `ctrl_name`
    # (and any non-target registry observable varied in dynamical regimes) as independent!
    substituted_names = {s.name for s in subs_expr_map if subs_expr_map[s].is_Number}
    raw_active_metas = [m for m in all_metas if m["symbol"] not in substituted_names]
    active_metas = [
        {
            **m,
            "role": (
                "independent"
                if (m["symbol"] == ctrl_name or (m["role"] == "observable" and m["symbol"] != obs_name))
                else m["role"]
            ),
        }
        for m in raw_active_metas
    ]
    active_sym_map = {m["symbol"]: sym_map[m["symbol"]] for m in active_metas}
    active_bounds = {m["symbol"]: bounds_map[m["symbol"]] for m in active_metas}

    if obs_name not in active_sym_map or ctrl_name not in active_sym_map:
        return f"Specialization eliminated primary observable '{obs_name}' or control '{ctrl_name}'."

    proposed_w = [w for w in spec["regime_witness"] if w["symbol"] in active_sym_map]
    witness_list, w_err = lbf._synthesize_or_verify_witness(
        proposed_w,
        active_metas,
        active_sym_map,
        active_bounds,
        specialized_postulates,
    )
    if witness_list is None:
        return f"Regime witness failed: {w_err}"
    w_map = {w["symbol"]: float(w["value"]) for w in witness_list}

    obs_sym = active_sym_map[obs_name]
    ctrl_sym = active_sym_map[ctrl_name]
    state_syms = [
        active_sym_map[m["symbol"]]
        for m in active_metas
        if m["role"] == "state_variable" and m["symbol"] not in (obs_name, ctrl_name)
    ]

    solved_obs = lbf.solve_observable_role_safe(
        obs_sym, state_syms, specialized_postulates, w_map, active_sym_map
    )
    import physics_epistemic_engine as pee

    asym_mode = spec["asymptotic_regime"]
    if asym_mode == "singular_limit_zero_plus":
        zero_subs = [(s_sym, a_expr) for s_sym, a_expr in subs_expr_map.items() if a_expr == 0]
        reg_subs = {s_sym: a_expr for s_sym, a_expr in subs_expr_map.items() if a_expr != 0}
        if zero_subs:
            sing_solved = pee.solve_singular_perturbation_limit(
                obs_sym, state_syms, parsed_master_postulates, zero_subs, reg_subs, w_map, active_sym_map
            )
            if sing_solved is not None:
                solved_obs = sing_solved
        asym_mode = "full_domain"

    if solved_obs is None:
        return f"Could not uniquely solve specialized postulates for observable '{obs_name}'."

    fixed_metas = [
        m for m in active_metas if m["role"] in ("fixed_parameter", "independent") and m["symbol"] != ctrl_name
    ]
    probe_subs = lbf._build_parameter_probe_map(fixed_metas, active_sym_map)
    probed_expr = sp.simplify(solved_obs.subs(probe_subs))

    if asym_mode == "essential_singularity_zero_plus" or bool(
        cluster["geometry_invariants"].get("essential_singularity_onset")
    ):
        ess_ok, ess_err, _ = pee.verify_essential_singularity_onset(probed_expr, ctrl_sym)
        if not ess_ok:
            return ess_err or f"Failed essential-singularity onset check as {ctrl_name} -> 0+."
        if asym_mode == "essential_singularity_zero_plus":
            return None

    # Special handling for dynamical relaxation clusters (`dq_dt` vs `q` dissipative stability)
    if asym_mode == "onset_zero_plus":
        lead = lbf._leading_power_term_at_zero(probed_expr, ctrl_sym)
        if lead is None:
            return f"Failed extracting onset power-law series as {ctrl_name} -> 0+."
        c1, alpha = lead
        exp_alpha = cluster["geometry_invariants"]["onset_power_exponent"]
        if exp_alpha is not None and abs(float(sp.N(alpha)) - float(exp_alpha)) > 1e-3:
            return f"Onset exponent {alpha} != cluster requirement {exp_alpha}."
        if cluster["geometry_invariants"]["first_derivative_sign"] == "strictly_positive" and not (
            sp.N(c1, 30) > 0 and sp.N(alpha, 30) > 0
        ):
            return "Leading onset term is not strictly increasing."
        return None

    if asym_mode == "ceiling_plus_oo":
        lim_inf = sp.simplify(sp.limit(probed_expr, ctrl_sym, sp.oo))
        got_kind = tg._classify_limit(lim_inf)
        exp_inf = next(
            (b["expected_limit_kind"] for b in cluster["boundary_regimes"] if b["approaches"] == "+oo"),
            "positive_finite",
        )
        if exp_inf != "unspecified" and got_kind != exp_inf:
            return f"Asymptotic +oo limit '{got_kind}' != expected '{exp_inf}'."
        return None

    # Full-domain verification (endpoint limits + onset exponent + first & second derivative signs)
    synthetic_target = {
        "frozen_phenomenon_target": {
            "independent_variable": ctrl_name,
            "observable_symbol": obs_name,
            "boundary_regimes": cluster["boundary_regimes"],
        },
        "geometry_invariants": cluster["geometry_invariants"],
    }
    # Give fixed parameters role="fixed_parameter" for `_check_geometry_and_boundaries`
    adapted_metas = [
        {**m, "role": ("fixed_parameter" if m["symbol"] != ctrl_name and m["role"] == "independent" else m["role"])}
        for m in active_metas
    ]
    return lbf._check_geometry_and_boundaries(solved_obs, synthetic_target, adapted_metas, active_sym_map)


def evaluate_unified_formulations(
    atlas_dir: Path,
    proposal_batch: Dict[str, Any],
    min_coverage_ratio: float = 0.75,
) -> Dict[str, Any]:
    """Deterministically audits specialization closure & ranks unified theories by MDL UnificationGain."""
    _, schemas = load_unification_prompts_and_schemas()
    jsonschema.validate(proposal_batch, schemas["MasterUnificationProposalBatch"])

    registry = load_registry(atlas_dir)
    basis_path = atlas_dir / SUFFICIENT_BASIS_FILENAME
    basis = (
        json.loads(basis_path.read_text(encoding="utf-8"))
        if basis_path.exists()
        else compile_atlas_basis(atlas_dir)
    )

    if proposal_batch["atlas_snapshot_sha256"] != basis["atlas_snapshot_sha256"]:
        raise AtlasConsistencyError(
            "Proposal batch atlas_snapshot_sha256 does not match compiled SufficientPhenomenonBasis!"
        )

    # `P0-05`: Read full declared target clusters & untruncated empirical datasets from `atlas_full_evidence_snapshot.json`
    # so changing prompt `max_basis_bytes` or point #13+ counterexamples NEVER distorts evaluation!
    full_ev_path = atlas_dir / FULL_EVIDENCE_SNAPSHOT_FILENAME
    full_ev_store: Optional[Dict[str, Any]] = None
    if full_ev_path.exists():
        loaded_ev = json.loads(full_ev_path.read_text(encoding="utf-8"))
        if loaded_ev.get("atlas_snapshot_sha256") == basis["atlas_snapshot_sha256"]:
            full_ev_store = loaded_ev

    if full_ev_store is not None:
        cluster_by_id = {}
        for cid in full_ev_store["declared_target_cluster_ids"]:
            c_pack = full_ev_store["clusters"][cid]
            desc = dict(c_pack["cluster_descriptor"])
            if c_pack.get("full_empirical_dataset"):
                desc["empirical_dataset"] = c_pack["full_empirical_dataset"]
            cluster_by_id[cid] = desc
    else:
        cluster_by_id = {c["cluster_id"]: c for c in basis["spanning_clusters"]}
    total_clusters = len(cluster_by_id)

    ranked_results: List[Dict[str, Any]] = []
    candidate_by_id: Dict[str, Dict[str, Any]] = {}

    for cand in proposal_batch["candidates"]:
        fid = cand["formulation_id"]
        candidate_by_id[fid] = cand
        failed_notes: List[str] = []

        reg_names = {s["symbol"] for s in registry["canonical_symbols"]}
        univ_Overlap = reg_names & {s["symbol"] for s in cand["universal_symbols"]}
        if univ_Overlap:
            ranked_results.append(
                {
                    "formulation_id": fid,
                    "formulation_paradigm": cand["formulation_paradigm"],
                    "dimensions_ok": False,
                    "verified_cluster_ids": [],
                    "failed_cluster_notes": [f"universal_symbols collide with registry: {sorted(univ_Overlap)}"],
                    "weighted_invariants_explained": 0.0,
                    "description_length_cost": 99.0,
                    "mdl_unification_gain": 0.0,
                    "cluster_coverage_ratio": 0.0,
                    "disqualified": True,
                    "disposition_reason": f"Symbol collision with registry: {sorted(univ_Overlap)}"[:220],
                }
            )
            continue

        all_metas = list(registry["canonical_symbols"]) + list(cand["universal_symbols"])
        _, sym_map, dim_map = _build_registry_maps(registry, extra_symbols=cand["universal_symbols"])

        # 1. Master postulate SI unit check + anti-patchwork scan
        dimensions_ok = True
        patchwork_detected = False
        parsed_postulates: List[Tuple[sp.Expr, str, sp.Expr]] = []

        for idx, post in enumerate(cand["master_postulates"], 1):
            if PATCHWORK_AST_RE.search(post["sympy_lhs"]) or PATCHWORK_AST_RE.search(post["sympy_rhs"]):
                patchwork_detected = True
                failed_notes.append(f"Postulate {idx} uses banned piecewise patchwork operator.")
            try:
                lhs = tg._parse_expr(post["sympy_lhs"], sym_map)
                rhs = tg._parse_expr(post["sympy_rhs"], sym_map)
                d_l = tg.infer_si_dimensions(lhs, dim_map)
                d_r = tg.infer_si_dimensions(rhs, dim_map)
                if d_l != d_r:
                    dimensions_ok = False
                    failed_notes.append(f"Postulate {idx} unit mismatch: {list(d_l)} != {list(d_r)}.")
                parsed_postulates.append((lhs, post["relation"], rhs))
            except Exception as exc:
                dimensions_ok = False
                failed_notes.append(f"Postulate {idx} parse/unit error: {exc}")

        import physics_epistemic_engine as pee

        dissipative_cand = cand["formulation_paradigm"] in (
            "dissipative_gradient_flow_ode",
            "stochastic_master_equation",
        )
        sym_audit = pee.verify_postulates_symmetry(
            parsed_postulates,
            all_metas,
            sym_map,
            dissipative_sector=dissipative_cand,
        )
        symmetry_ok = bool(sym_audit["symmetry_ok"])
        if not symmetry_ok:
            failed_notes.extend(sym_audit["errors"])

        # 2. Verify every claimed regime specialization
        verified_cids: List[str] = []
        seen_cids: Set[str] = set()
        extra_sub_constraints = 0
        cluster_quant_fits: Dict[str, Dict[str, Any]] = {}
        quant_disq_note: Optional[str] = None

        if dimensions_ok and symmetry_ok and not patchwork_detected:
            for spec in cand["regime_specializations"]:
                cid = spec["cluster_id"]
                if cid in seen_cids or cid not in cluster_by_id:
                    continue
                seen_cids.add(cid)
                cl_obj = cluster_by_id[cid]
                err = _verify_single_regime_specialization(
                    cl_obj,
                    spec,
                    parsed_postulates,
                    all_metas,
                    sym_map,
                    dim_map,
                )
                if err is None:
                    verified_cids.append(cid)
                    extra_sub_constraints += len(spec["substitutions"])
                    if cl_obj.get("empirical_dataset"):
                        subs_map = {
                            sym_map[si["target_symbol"]]: tg._parse_expr(si["assigned_sympy_expr"], sym_map)
                            for si in spec["substitutions"]
                            if si["target_symbol"] in sym_map
                        }
                        sp_posts = [
                            (sp.simplify(l.xreplace(subs_map)), r, sp.simplify(rh.xreplace(subs_map)))
                            for l, r, rh in parsed_postulates
                            if not (sp.simplify(l.xreplace(subs_map)) == sp.simplify(rh.xreplace(subs_map)) and r == "==")
                        ]
                        obs_s = sym_map[cl_obj["primary_observable"]]
                        ctrl_s = sym_map[cl_obj["primary_control_variable"]]
                        st_s = [
                            sym_map[m["symbol"]]
                            for m in all_metas
                            if m["role"] == "state_variable"
                            and m["symbol"] not in (obs_s.name, ctrl_s.name)
                            and sym_map[m["symbol"]] not in subs_map
                        ]
                        w_m = {w["symbol"]: float(w["value"]) for w in spec.get("regime_witness", [])}
                        s_obs = lbf.solve_observable_role_safe(obs_s, st_s, sp_posts, w_m, sym_map)
                        if s_obs is not None:
                            qfit = pee.evaluate_quantitative_likelihood_and_fisher(
                                solved_observable=s_obs,
                                ctrl_sym=ctrl_s,
                                param_metas=[m for m in all_metas if m["role"] == "fixed_parameter"],
                                sym_map=sym_map,
                                dataset=cl_obj["empirical_dataset"],
                                initial_witness=w_m,
                            )
                            cluster_quant_fits[cid] = qfit
                            if qfit.get("evaluated") and not qfit.get("quantitatively_consistent", True):
                                quant_disq_note = (
                                    f"{cid} failed quantitative/Fisher audit "
                                    f"(chi2/dof={qfit.get('chi2_dof')}, identifiable={qfit.get('identifiable')})."
                                )
                else:
                    failed_notes.append(f"{cid}: {err}")

        weighted_inv = float(
            sum(
                cluster_by_id[cid]["support_weight"] * _count_cluster_invariants(cluster_by_id[cid])
                for cid in verified_cids
            )
        )
        num_univ_params = sum(1 for s in cand["universal_symbols"] if s["role"] == "fixed_parameter")
        dl_cost = round(
            float(len(cand["master_postulates"]) + num_univ_params) + 0.5 * float(extra_sub_constraints),
            3,
        )
        mdl_gain = round(weighted_inv / max(1.0, dl_cost), 3)
        cov_ratio = round(len(verified_cids) / float(max(1, total_clusters)), 3)

        quant_summary: Optional[Dict[str, Any]] = None
        epistemic_score = mdl_gain
        if cluster_quant_fits:
            agg_bic = round(sum(float(q.get("bic", 0.0)) for q in cluster_quant_fits.values()), 4)
            agg_laplace = round(sum(float(q.get("laplace_log_evidence", 0.0)) for q in cluster_quant_fits.values()), 4)
            max_chi2_dof = round(max(float(q.get("chi2_dof", 0.0)) for q in cluster_quant_fits.values()), 4)
            all_ident = all(bool(q.get("identifiable", True)) for q in cluster_quant_fits.values())
            quant_summary = {
                "clusters_fitted": list(cluster_quant_fits.keys()),
                "max_chi2_dof": max_chi2_dof,
                "aggregate_bic": agg_bic,
                "aggregate_laplace_log_evidence": agg_laplace,
                "all_identifiable": all_ident,
                "per_cluster": cluster_quant_fits,
            }
            # Combine structural UnificationGain with quantitative Laplace evidence
            epistemic_score = round(mdl_gain + 0.05 * max(-20.0, min(40.0, agg_laplace)), 3)

        disq_reasons: List[str] = []
        if patchwork_detected:
            disq_reasons.append("Disqualified for piecewise patchwork operator.")
        if not dimensions_ok:
            disq_reasons.append("Master postulates failed 7D SI dimensional check.")
        if not symmetry_ok:
            disq_reasons.append("Master postulates violated (P, T, SO(d), U(1)) or Onsager-Casimir symmetry.")
        if quant_disq_note is not None:
            disq_reasons.append(quant_disq_note)
        if cov_ratio < min_coverage_ratio:
            disq_reasons.append(
                f"Coverage {cov_ratio:.2f} below required {min_coverage_ratio:.2f} ({len(verified_cids)}/{total_clusters} clusters)."
            )
        if mdl_gain <= 1.0:
            disq_reasons.append(f"MDL UnificationGain ({mdl_gain}) <= 1.0 (no parsimony advantage).")

        disq = len(disq_reasons) > 0
        disp = (
            (disq_reasons[0] + (" | " + failed_notes[0] if failed_notes else ""))[:220]
            if disq
            else f"Verified {len(verified_cids)}/{total_clusters} basis regimes (UnificationGain={mdl_gain}, DL={dl_cost})."[:220]
        )
        emp_refuted_cids = [
            cid for cid, q in cluster_quant_fits.items() if q.get("evaluated") and not q.get("quantitatively_consistent", True)
        ]
        emp_missing_cids = [cid for cid in verified_cids if not cluster_by_id[cid].get("empirical_dataset")]
        coverage_accounting = {
            "declared_target_clusters": total_clusters,
            "symbolically_verified_clusters": len(verified_cids),
            "empirically_fitted_clusters": len(cluster_quant_fits),
            "empirically_refuted_or_unidentifiable_clusters": len(emp_refuted_cids),
            "missing_empirical_observations_clusters": len(emp_missing_cids),
            "uncovered_clusters": max(0, total_clusters - len(verified_cids)),
        }

        ranked_results.append(
            {
                "formulation_id": fid,
                "formulation_paradigm": cand["formulation_paradigm"],
                "dimensions_ok": dimensions_ok,
                "symmetry_ok": symmetry_ok,
                "quantitative_fit": quant_summary,
                "evidence_coverage_accounting": coverage_accounting,
                "physics_epistemic_score": epistemic_score,
                "verified_cluster_ids": verified_cids,
                "failed_cluster_notes": failed_notes,
                "weighted_invariants_explained": weighted_inv,
                "description_length_cost": dl_cost,
                "mdl_unification_gain": mdl_gain,
                "cluster_coverage_ratio": cov_ratio,
                "disqualified": disq,
                "disposition_reason": disp,
            }
        )

    ranked_results.sort(
        key=lambda r: (
            not r["disqualified"],
            r["cluster_coverage_ratio"],
            r.get("physics_epistemic_score", r["mdl_unification_gain"]),
            r["mdl_unification_gain"],
        ),
        reverse=True,
    )

    top = ranked_results[0]
    if top["disqualified"]:
        packet = {
            "atlas_snapshot_sha256": basis["atlas_snapshot_sha256"],
            "unification_action": "INSUFFICIENT_COVERAGE_REVISE",
            "selected_formulation_id": None,
            "ranked_formulations": ranked_results,
            "unified_lean4_handoff_contract": None,
        }
    else:
        win_cand = candidate_by_id[top["formulation_id"]]
        spec_by_cid = {s["cluster_id"]: s for s in win_cand["regime_specializations"]}
        obligations = [
            {
                "cluster_id": cid,
                "regime_ident": f"Regime_{idx}",
                "regime_condition_note": spec_by_cid[cid]["regime_condition_note"],
            }
            for idx, cid in enumerate(top["verified_cluster_ids"], 1)
        ]
        post_summary = "; ".join(
            f"{p['sympy_lhs']} {p['relation']} {p['sympy_rhs']}" for p in win_cand["master_postulates"]
        )[:420]
        missing_imps, _, _ = tg._verify_lean_imports(win_cand["expected_lean_imports"], None)
        rival_ids = [r["formulation_id"] for r in ranked_results[1:] if not r["disqualified"]]
        packet = {
            "atlas_snapshot_sha256": basis["atlas_snapshot_sha256"],
            "unification_action": "PROMOTE_UNIFIED_THEORY_TO_LEAN4",
            "selected_formulation_id": top["formulation_id"],
            "ranked_formulations": ranked_results,
            "rival_formulation_ids": rival_ids,
            "unified_lean4_handoff_contract": {
                "winning_formulation_id": top["formulation_id"],
                "formulation_paradigm": top["formulation_paradigm"],
                "atlas_snapshot_sha256": basis["atlas_snapshot_sha256"],
                "verified_regime_obligations": obligations,
                "master_postulates_summary": post_summary,
                "mdl_unification_gain": top["mdl_unification_gain"],
                "requires_postulate_linter": len(missing_imps) > 0,
            },
        }

    jsonschema.validate(packet, schemas["UnifiedTheoryDecisionPacket"])
    (atlas_dir / UNIFIED_DECISION_FILENAME).write_text(
        json.dumps(packet, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return packet


# =============================================================================
# SELF-TEST SUITE: 14 Incremental Phenomena Across 4 Regimes + MDL Tournament
# =============================================================================
def build_sample_shared_registry() -> Dict[str, Any]:
    nonneg = {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}
    pos = {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}
    any_real = {"min_value": None, "min_inclusive": False, "max_value": None, "max_inclusive": False}
    return {
        "registry_id": "surface_kinetic_thermodynamic_state_space",
        "domain_description": "Shared physical state space for gas-surface uptake, relaxation dynamics, and thermal desorption regimes.",
        "canonical_symbols": [
            {"symbol": "P", "role": "independent", "lean_carrier_type": "Real", "physical_units": "Pa", "si_dimensions": [1, -1, -2, 0, 0, 0, 0], "domain_bounds": nonneg},
            {"symbol": "T_inv", "role": "independent", "lean_carrier_type": "Real", "physical_units": "K^-1", "si_dimensions": [0, 0, 0, 0, -1, 0, 0], "domain_bounds": pos},
            {"symbol": "q", "role": "observable", "lean_carrier_type": "Real", "physical_units": "mol m^-2", "si_dimensions": [0, -2, 0, 0, 0, 1, 0], "domain_bounds": nonneg},
            {"symbol": "dq_dt", "role": "observable", "lean_carrier_type": "Real", "physical_units": "mol m^-2 s^-1", "si_dimensions": [0, -2, -1, 0, 0, 1, 0], "domain_bounds": any_real},
        ],
    }


def build_sample_incremental_phenomena_stream() -> List[Dict[str, Any]]:
    """Simulates 13 papers arriving incrementally across 4 physical regimes + 1 noisy artifact."""
    records: List[Dict[str, Any]] = []

    # Regime A (5 papers across different pressure units Pa / kPa / bar!): Isothermal saturating uptake q(P)
    for i, (unit_mult, p_sym) in enumerate(
        [("1", "P_pa"), ("1000", "P_kpa"), ("100000", "P_bar"), ("1", "p_gas"), ("100", "P_hpa")],
        1,
    ):
        records.append(
            {
                "phenomenon_id": f"obs_isotherm_sat_{i}",
                "source_paper_id": f"arXiv:240{i}.100{i}",
                "regime_title": "Isothermal Monolayer Saturating Uptake",
                "primary_observable": "q",
                "primary_control_variable": "P",
                "varied_variables": ["P"],
                "fixed_conditions": ["T_inv = const", "dq_dt = 0"],
                "operator_time_class": "static_equilibrium",
                "conservation_geometry_class": "finite_capacity_simplex",
                "geometry_invariants": {
                    "first_derivative_sign": "strictly_positive",
                    "second_derivative_regime": "strictly_concave",
                    "onset_power_exponent": 1.0,
                },
                "boundary_regimes": [
                    {"variable": "P", "approaches": "0+", "expected_limit_kind": "zero", "expected_behavior": "q -> 0"},
                    {"variable": "P", "approaches": "+oo", "expected_limit_kind": "positive_finite", "expected_behavior": "q -> N_max"},
                ],
                "local_sympy_law": f"q_obs == a_sat * {p_sym} / ({p_sym} + b_sat)",
                "local_law_parameters": ["a_sat", "b_sat"],
                "introduced_registry_extensions": [],
                "symbol_alignment": [
                    {"paper_symbol": "q_obs", "canonical_sympy_expr": "q"},
                    {"paper_symbol": p_sym, "canonical_sympy_expr": f"{unit_mult} * P"},
                ],
            }
        )

    # Regime B (3 papers): Ultra-low pressure linear Henry's-law onset q ~ K_H * P
    for i in range(1, 4):
        records.append(
            {
                "phenomenon_id": f"obs_low_p_henry_{i}",
                "source_paper_id": f"DOI:10.1021/surf.202{i}.0{i}",
                "regime_title": "Ultra-Low-Pressure Linear Henry Onset",
                "primary_observable": "q",
                "primary_control_variable": "P",
                "varied_variables": ["P"],
                "fixed_conditions": ["P -> 0+", "T_inv = const", "dq_dt = 0"],
                "operator_time_class": "static_equilibrium",
                "conservation_geometry_class": "unbounded_cone",
                "geometry_invariants": {
                    "first_derivative_sign": "strictly_positive",
                    "second_derivative_regime": "unspecified",
                    "onset_power_exponent": 1.0,
                },
                "boundary_regimes": [
                    {"variable": "P", "approaches": "0+", "expected_limit_kind": "zero", "expected_behavior": "q ~ c * P"},
                ],
                "local_sympy_law": "q_h == k_h * P_low",
                "local_law_parameters": ["k_h"],
                "introduced_registry_extensions": [],
                "symbol_alignment": [
                    {"paper_symbol": "q_h", "canonical_sympy_expr": "q"},
                    {"paper_symbol": "P_low", "canonical_sympy_expr": "P"},
                ],
            }
        )

    # Regime C (2 papers): Multi-axis temperature-pressure cooling enhancement (q increases with T_inv = 1/T)
    for i in range(1, 3):
        records.append(
            {
                "phenomenon_id": f"obs_thermal_cooling_uptake_{i}",
                "source_paper_id": f"DOI:10.1103/PhysRevB.10{i}.0454",
                "regime_title": "Exothermic Cooling Uptake Enhancement q(P, T_inv)",
                "primary_observable": "q",
                "primary_control_variable": "T_inv",
                "varied_variables": ["P", "T_inv"],
                "fixed_conditions": ["dq_dt = 0"],
                "operator_time_class": "static_equilibrium",
                "conservation_geometry_class": "finite_capacity_simplex",
                "geometry_invariants": {
                    "first_derivative_sign": "strictly_positive",
                    "second_derivative_regime": "unspecified",
                    "onset_power_exponent": None,
                },
                "boundary_regimes": [
                    {"variable": "T_inv", "approaches": "+oo", "expected_limit_kind": "positive_finite", "expected_behavior": "Cold surface saturates to monolayer capacity"},
                ],
                "local_sympy_law": None,
                "local_law_parameters": [],
                "introduced_registry_extensions": [],
                "symbol_alignment": [
                    {"paper_symbol": "q_eq", "canonical_sympy_expr": "q"},
                    {"paper_symbol": "beta_T", "canonical_sympy_expr": "T_inv"},
                ],
            }
        )

    # Regime D (2 papers): Transient Coverage Relaxation Rate (`dq_dt` linearly decreases with `q`)
    for i in range(1, 3):
        records.append(
            {
                "phenomenon_id": f"obs_transient_relaxation_{i}",
                "source_paper_id": f"arXiv:2502.088{i}",
                "regime_title": "Dissipative First-Order Coverage Relaxation dq/dt(q)",
                "primary_observable": "dq_dt",
                "primary_control_variable": "q",
                "varied_variables": ["P", "T_inv", "q"],
                "fixed_conditions": [],
                "operator_time_class": "monotone_relaxation",
                "conservation_geometry_class": "finite_capacity_simplex",
                "geometry_invariants": {
                    "first_derivative_sign": "strictly_negative",
                    "second_derivative_regime": "unspecified",
                    "onset_power_exponent": None,
                },
                "boundary_regimes": [],
                "local_sympy_law": None,
                "local_law_parameters": [],
                "introduced_registry_extensions": [],
                "symbol_alignment": [
                    {"paper_symbol": "rate_q", "canonical_sympy_expr": "dq_dt"},
                    {"paper_symbol": "cov_q", "canonical_sympy_expr": "q"},
                ],
            }
        )

    # 1 Quarantined Noisy Singleton Artifact: claims q decreases & goes negative under identical Regime A conditions!
    records.append(
        {
            "phenomenon_id": "obs_corrupted_sensor_drift_1",
            "source_paper_id": "UnverifiedPreprint:9999",
            "regime_title": "Uncalibrated Quartz Microbalance Negative Drift",
            "primary_observable": "q",
            "primary_control_variable": "P",
            "varied_variables": ["P"],
            "fixed_conditions": ["T_inv = const", "dq_dt = 0"],
            "operator_time_class": "static_equilibrium",
            "conservation_geometry_class": "unbounded_cone",
            "geometry_invariants": {
                "first_derivative_sign": "strictly_negative",
                "second_derivative_regime": "strictly_convex",
                "onset_power_exponent": None,
            },
            "boundary_regimes": [
                {"variable": "P", "approaches": "+oo", "expected_limit_kind": "minus_infinity", "expected_behavior": "Drift -> -oo"},
            ],
            "local_sympy_law": None,
            "local_law_parameters": [],
            "introduced_registry_extensions": [],
            "symbol_alignment": [
                {"paper_symbol": "q_bad", "canonical_sympy_expr": "q"},
                {"paper_symbol": "P_bad", "canonical_sympy_expr": "P"},
            ],
        }
    )
    return records


def _run_self_test() -> None:
    registry = build_sample_shared_registry()
    stream = build_sample_incremental_phenomena_stream()

    with tempfile.TemporaryDirectory(prefix="phenom_atlas_test_") as tmp_dir:
        a_dir = Path(tmp_dir)
        init_atlas(a_dir, registry)

        # Incrementally append all 13 records + verify idempotent duplicate rejection
        for rec in stream:
            res = append_phenomenon_to_atlas(a_dir, rec)
            assert res["status"] == "APPENDED", res
        dup_res = append_phenomenon_to_atlas(a_dir, stream[0])
        assert dup_res["status"] == "DUPLICATE_SKIPPED", dup_res

        # Verify SI mutation guard catches illegal redefinition of `P`
        bad_ext = json.loads(json.dumps(stream[0]))
        bad_ext["phenomenon_id"] = "obs_illegal_unit_mutation"
        bad_ext["introduced_registry_extensions"] = [
            {
                "symbol": "P",
                "role": "independent",
                "lean_carrier_type": "Real",
                "physical_units": "m",
                "si_dimensions": [0, 1, 0, 0, 0, 0, 0],
                "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False},
            }
        ]
        try:
            append_phenomenon_to_atlas(a_dir, bad_ext)
            raise AssertionError("Expected AtlasConsistencyError on SI unit mutation!")
        except AtlasConsistencyError:
            pass

        # Compile <= 6 KB SufficientPhenomenonBasis & Subsumption DAG at 0 LLM tokens!
        basis = compile_atlas_basis(a_dir)
        assert basis["total_records_ingested"] == 13
        assert basis["basis_utf8_bytes"] <= MAX_BASIS_UTF8_BYTES
        assert len(basis["spanning_clusters"]) == 4, basis["spanning_clusters"]
        assert len(basis["quarantined_anomalies"]) == 1
        assert basis["quarantined_anomalies"][0]["phenomenon_id"] == "obs_corrupted_sensor_drift_1"
        assert "dissipative_gradient_flow_ode" in basis["recommended_paradigms"]
        assert len(basis["subsumption_edges"]) >= 3, basis["subsumption_edges"]

        # Map cluster IDs by medoid title for constructing the tournament test batch
        cid_by_title = {c["medoid_regime_title"]: c["cluster_id"] for c in basis["spanning_clusters"]}
        c_iso = cid_by_title["Isothermal Monolayer Saturating Uptake"]
        c_henry = cid_by_title["Ultra-Low-Pressure Linear Henry Onset"]
        c_therm = cid_by_title["Exothermic Cooling Uptake Enhancement q(P, T_inv)"]
        c_dyn = cid_by_title["Dissipative First-Order Coverage Relaxation dq/dt(q)"]

        pos = {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}

        # Compare:
        #   U1: Unified Non-Isothermal Langmuir Kinetic Gradient Flow ODE:
        #         dq_dt == k_a * P * (N_max - q) - k_d0 * exp(-T_ads * T_inv) * q
        #       Derives ALL 4 clusters (12 valid papers, 0 patchwork hacks) from 1 master ODE + 4 universal constants!
        #   U2: Partial Isothermal-Only Polynomial Failure (fails saturation & misses dynamics/thermal)
        proposal_batch = {
            "atlas_snapshot_sha256": basis["atlas_snapshot_sha256"],
            "candidates": [
                {
                    "formulation_id": "U1_kinetic_arrhenius_flow",
                    "formulation_paradigm": "dissipative_gradient_flow_ode",
                    "title": "Non-Isothermal Site-Conservation Kinetic Flow",
                    "scientific_core": "Single first-order adsorption-desorption rate equation with Arrhenius thermal desorption barrier.",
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
                        {
                            "cluster_id": c_dyn,
                            "regime_condition_note": "Full transient rate law dq_dt(q) at positive P, T_inv",
                            "asymptotic_regime": "full_domain",
                            "substitutions": [],
                            "regime_witness": [],
                        },
                        {
                            "cluster_id": c_iso,
                            "regime_condition_note": "Stationary manifold dq_dt = 0 at fixed T_inv",
                            "asymptotic_regime": "full_domain",
                            "substitutions": [{"target_symbol": "dq_dt", "assigned_sympy_expr": "0"}],
                            "regime_witness": [],
                        },
                        {
                            "cluster_id": c_henry,
                            "regime_condition_note": "Stationary manifold dq_dt = 0 in ultra-low pressure onset P -> 0+",
                            "asymptotic_regime": "onset_zero_plus",
                            "substitutions": [{"target_symbol": "dq_dt", "assigned_sympy_expr": "0"}],
                            "regime_witness": [],
                        },
                        {
                            "cluster_id": c_therm,
                            "regime_condition_note": "Stationary manifold dq_dt = 0 varying inverse temperature T_inv",
                            "asymptotic_regime": "full_domain",
                            "substitutions": [{"target_symbol": "dq_dt", "assigned_sympy_expr": "0"}],
                            "regime_witness": [],
                        },
                    ],
                    "distinguishing_new_prediction": "Relaxation rate tau^-1 = k_a * P + k_d0 * exp(-T_ads * T_inv) scales linearly with P.",
                    "expected_lean_imports": ["Mathlib.Analysis.SpecialFunctions.ExpDeriv"],
                },
                {
                    "formulation_id": "U2_naive_linear_ansatz",
                    "formulation_paradigm": "renormalization_scaling_law",
                    "title": "Unbounded Linear Proportional Ansatz",
                    "scientific_core": "Assumes uptake grows linearly without capacity conservation or dynamics.",
                    "universal_symbols": [
                        {"symbol": "alpha_lin", "role": "fixed_parameter", "lean_carrier_type": "Real", "physical_units": "mol m^-2 Pa^-1", "si_dimensions": [-1, -1, 2, 0, 0, 1, 0], "domain_bounds": pos},
                    ],
                    "master_postulates": [
                        {"statement": "Static linear law", "sympy_lhs": "q", "relation": "==", "sympy_rhs": "alpha_lin * P"}
                    ],
                    "regime_specializations": [
                        {
                            "cluster_id": c_henry,
                            "regime_condition_note": "Low-P linear regime only",
                            "asymptotic_regime": "onset_zero_plus",
                            "substitutions": [],
                            "regime_witness": [],
                        },
                        {
                            "cluster_id": c_iso,
                            "regime_condition_note": "Fails high-P saturation",
                            "asymptotic_regime": "full_domain",
                            "substitutions": [],
                            "regime_witness": [],
                        },
                    ],
                    "distinguishing_new_prediction": "Unbounded uptake.",
                    "expected_lean_imports": ["Mathlib.Data.Real.Basic"],
                },
            ],
        }

        decision = evaluate_unified_formulations(a_dir, proposal_batch)
        assert decision["unification_action"] == "PROMOTE_UNIFIED_THEORY_TO_LEAN4", decision
        assert decision["selected_formulation_id"] == "U1_kinetic_arrhenius_flow", decision
        top_rank = decision["ranked_formulations"][0]
        assert top_rank["cluster_coverage_ratio"] == 1.0, top_rank
        assert top_rank["mdl_unification_gain"] > 5.0, top_rank
        assert decision["ranked_formulations"][1]["disqualified"] is True

    print(
        "PHENOMENON_ATLAS_UNIFIER_SELF_TEST_PASSED:",
        json.dumps(
            {
                "basis_utf8_bytes": basis["basis_utf8_bytes"],
                "total_records_ingested": basis["total_records_ingested"],
                "spanning_clusters": [
                    {
                        "id": c["cluster_id"],
                        "role": c["basis_role"],
                        "weight": c["support_weight"],
                        "title": c["medoid_regime_title"],
                    }
                    for c in basis["spanning_clusters"]
                ],
                "subsumption_edges": basis["subsumption_edges"],
                "quarantined_anomalies": basis["quarantined_anomalies"],
                "unification_decision": decision,
            },
            indent=2,
        ),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Incremental Phenomenon Atlas & Multi-Regime MDL Unifier")
    sub = parser.add_subparsers(dest="cmd")
    parser.add_argument("--self-test", action="store_true", help="Run 13-paper incremental unification self-test")

    p_init = sub.add_parser("init-atlas", help="Initialize shared state-space registry for a persistent atlas")
    p_init.add_argument("--atlas-dir", type=Path, required=True)
    p_init.add_argument("--registry-json", type=Path, required=True)

    p_add = sub.add_parser("add-phenomenon", help="Append one LocalPhenomenonRecord JSON to the persistent atlas")
    p_add.add_argument("--atlas-dir", type=Path, required=True)
    p_add.add_argument("--record-json", type=Path, required=True)

    p_comp = sub.add_parser("compile-basis", help="Compile <= 6 KB SufficientPhenomenonBasis & Subsumption DAG")
    p_comp.add_argument("--atlas-dir", type=Path, required=True)

    p_eval = sub.add_parser("evaluate-unification", help="Score MasterUnificationProposalBatch by MDL UnificationGain")
    p_eval.add_argument("--atlas-dir", type=Path, required=True)
    p_eval.add_argument("--proposals-json", type=Path, required=True)

    args = parser.parse_args()
    if args.self_test:
        _run_self_test()
        return

    if args.cmd == "init-atlas":
        reg = json.loads(args.registry_json.read_text(encoding="utf-8"))
        out = init_atlas(args.atlas_dir, reg)
        print(json.dumps({"initialized": str(out)}, indent=2))
    elif args.cmd == "add-phenomenon":
        rec = json.loads(args.record_json.read_text(encoding="utf-8"))
        print(json.dumps(append_phenomenon_to_atlas(args.atlas_dir, rec), indent=2))
    elif args.cmd == "compile-basis":
        print(json.dumps(compile_atlas_basis(args.atlas_dir), indent=2))
    elif args.cmd == "evaluate-unification":
        batch = json.loads(args.proposals_json.read_text(encoding="utf-8"))
        print(json.dumps(evaluate_unified_formulations(args.atlas_dir, batch), indent=2))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
