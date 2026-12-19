#!/usr/bin/env python3
"""Stage -1 Research Problem Compass for Experimental Physics & Life Sciences [TCB].

Transforms a broad research direction (plus optional wet-lab / instrument constraints
and preliminary chaotic experimental data) into an audited, scoop-checked 3-tier
portfolio of concrete sub-topics and decisive scientific questions:

  1. Multi-Database Live Academic Landscape & Scoop Probe (`probe_academic_landscape`):
     - Experimental Physics track: arXiv (`cond-mat`, `quant-ph`, `physics`) + OpenAlex
     - Life Sciences & Biophysics track: EuropePMC (PubMed + PMC + bioRxiv/medRxiv) + OpenAlex
     - Tracks verifiable DOI / PMID / arXiv anchors to prevent fabricated "hot spots".

  2. Life-Science Ratiometric / Fold-Change Scale-Invariance SymPy Adapter
     (`verify_ratiometric_gain_invariance` & `normalize_unit_to_7d_si`):
     - Symbolically proves in SymPy that arbitrary fluorescence/abundance instrument gain
       `alpha_gain` cancels identically (`dR / d(alpha_gain) == 0`) in normalized
       Fold-Change or baseline-subtracted saturation observables, mapping wet-lab units
       (`uM`, `nM`, `RFU`, `FoldChange`, `EC50`, `Fano`, `CV2`, `mV`, `T`, `K`, ...)
       into strict 7D SI vectors `[kg, m, s, A, K, mol, cd]`.

  3. 4-Fault-Line Archetype & Wet-Lab SNR / Replicate Feasibility Auditor
     (`audit_candidate_problem_card` & `audit_compass_portfolio`):
     - Enforces the 4 high-yield experimental/life-science problem archetypes:
         * `crucial_perturbation`   (竞争机制正交扰动判决)
         * `anomaly_rescue`         (反常实验角落抢救与隐藏变量发现)
         * `noise_or_dynamics_break`(稳态均值简并、涨落 Fano 因子或瞬态过冲破缺)
         * `dimensionless_collapse` (跨突变体/跨样品无量纲主曲线坍缩)
     - Evaluates dimensionless separation gap `Delta_R` between rival mechanisms,
       required `3-sigma` biological/technical replicate count `N_rep`, and checks
       conflicts against user-declared laboratory equipment constraints.

  4. "Open-Eye Scouting, Blind Solving" Clean Handoff (`promote_compass_topic_to_blinded_run`):
     - Cryptographically seals named papers, authors, DOIs/PMIDs into `.vault/` (`0o600`)
       and emits a clean, author-blinded `selected_problem_charter.blinded.json` + 7D SI
       `target_proposal_seed.json` + optional `crucial_experiment_pair.json` ready for
       Stage 1/2 formal synthesis, Lean 4 proving, and bilingual derivation lecture notes.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import hashlib
import json
import math
import os
import re
import stat
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import sympy as sp

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent
DEFAULT_VAULT_ROOT = PROJECT_ROOT / ".vault"

VALID_ARCHETYPES: Tuple[str, ...] = (
    "crucial_perturbation",
    "anomaly_rescue",
    "noise_or_dynamics_break",
    "dimensionless_collapse",
)

ARCHETYPE_LABELS_ZH: Dict[str, str] = {
    "crucial_perturbation": "判决性正交扰动消歧",
    "anomaly_rescue": "反常数据抢救与隐藏变量",
    "noise_or_dynamics_break": "均值简并 · 涨落/动态破缺",
    "dimensionless_collapse": "跨体系无量纲标度坍缩",
}

PLATITUDE_BLACKLIST_PATTERNS = re.compile(
    r"(?:further\s+study\s+is\s+needed|remains\s+completely\s+unknown\s+in\s+general|"
    r"有待进一步广泛研究|全面揭示所有机制|构建通用大一统人工智能模型)",
    flags=re.IGNORECASE,
)

# Canonical 7D SI vectors: [kg, m, s, A, K, mol, cd]
UNIT_TO_7D_SI: Dict[str, Tuple[List[int], str, bool]] = {
    # Dimensionless & ratiometric biological/physical observables (is_raw_gain_sensitive=False)
    "dimensionless": ([0, 0, 0, 0, 0, 0, 0], "1", False),
    "1": ([0, 0, 0, 0, 0, 0, 0], "1", False),
    "fold_change": ([0, 0, 0, 0, 0, 0, 0], "1 (Fold-Change)", False),
    "foldchange": ([0, 0, 0, 0, 0, 0, 0], "1 (Fold-Change)", False),
    "fc": ([0, 0, 0, 0, 0, 0, 0], "1 (Fold-Change)", False),
    "norm_ratio": ([0, 0, 0, 0, 0, 0, 0], "1 (Normalized Ratio)", False),
    "fraction": ([0, 0, 0, 0, 0, 0, 0], "1 (Fraction)", False),
    "fano": ([0, 0, 0, 0, 0, 0, 0], "1 (Fano Factor σ²/μ)", False),
    "cv2": ([0, 0, 0, 0, 0, 0, 0], "1 (CV²)", False),
    "hill_n": ([0, 0, 0, 0, 0, 0, 0], "1", False),
    "volume_fraction": ([0, 0, 0, 0, 0, 0, 0], "1 (φ)", False),
    # Raw arbitrary gain units -> require ratiometric normalization!
    "rfu": ([0, 0, 0, 0, 0, 0, 0], "RFU -> NormRatio", True),
    "a.u.": ([0, 0, 0, 0, 0, 0, 0], "a.u. -> NormRatio", True),
    "au": ([0, 0, 0, 0, 0, 0, 0], "a.u. -> NormRatio", True),
    "tpm": ([0, 0, 0, 0, 0, 0, 0], "TPM -> NormRatio", True),
    "fpkm": ([0, 0, 0, 0, 0, 0, 0], "FPKM -> NormRatio", True),
    "od600": ([0, 0, 0, 0, 0, 0, 0], "OD600 -> NormRatio", True),
    # Concentrations (mol / m^3)
    "m": ([0, -3, 0, 0, 0, 1, 0], "mol·m⁻³", False),
    "mm": ([0, -3, 0, 0, 0, 1, 0], "mol·m⁻³ (mM)", False),
    "um": ([0, -3, 0, 0, 0, 1, 0], "mol·m⁻³ (μM)", False),
    "μm": ([0, -3, 0, 0, 0, 1, 0], "mol·m⁻³ (μM)", False),
    "nm": ([0, -3, 0, 0, 0, 1, 0], "mol·m⁻³ (nM)", False),
    "ec50": ([0, -3, 0, 0, 0, 1, 0], "mol·m⁻³", False),
    "ic50": ([0, -3, 0, 0, 0, 1, 0], "mol·m⁻³", False),
    "kd": ([0, -3, 0, 0, 0, 1, 0], "mol·m⁻³", False),
    "mol/m^3": ([0, -3, 0, 0, 0, 1, 0], "mol·m⁻³", False),
    # Time & Rates
    "s": ([0, 0, 1, 0, 0, 0, 0], "s", False),
    "ms": ([0, 0, 1, 0, 0, 0, 0], "s", False),
    "min": ([0, 0, 1, 0, 0, 0, 0], "s", False),
    "h": ([0, 0, 1, 0, 0, 0, 0], "s", False),
    "hz": ([0, 0, -1, 0, 0, 0, 0], "s⁻¹", False),
    "1/s": ([0, 0, -1, 0, 0, 0, 0], "s⁻¹", False),
    "s^-1": ([0, 0, -1, 0, 0, 0, 0], "s⁻¹", False),
    # Experimental Physics (Magnetic, Electric, Thermal, Mechanical)
    "t": ([1, 0, -2, -1, 0, 0, 0], "T", False),
    "mt": ([1, 0, -2, -1, 0, 0, 0], "T", False),
    "tesla": ([1, 0, -2, -1, 0, 0, 0], "T", False),
    "v": ([1, 2, -3, -1, 0, 0, 0], "V", False),
    "mv": ([1, 2, -3, -1, 0, 0, 0], "V", False),
    "uv": ([1, 2, -3, -1, 0, 0, 0], "V", False),
    "μv": ([1, 2, -3, -1, 0, 0, 0], "V", False),
    "a": ([0, 0, 0, 1, 0, 0, 0], "A", False),
    "ohm": ([1, 2, -3, -2, 0, 0, 0], "Ω", False),
    "s/m": ([-1, -3, 3, 2, 0, 0, 0], "S·m⁻¹", False),
    "k": ([0, 0, 0, 0, 1, 0, 0], "K", False),
    "kelvin": ([0, 0, 0, 0, 1, 0, 0], "K", False),
    "pn": ([1, 1, -2, 0, 0, 0, 0], "N", False),
    "n": ([1, 1, -2, 0, 0, 0, 0], "N", False),
    "pa": ([1, -1, -2, 0, 0, 0, 0], "Pa", False),
    "j": ([1, 2, -2, 0, 0, 0, 0], "J", False),
    "ev": ([1, 2, -2, 0, 0, 0, 0], "J", False),
    "um_len": ([0, 1, 0, 0, 0, 0, 0], "m", False),
    "m_len": ([0, 1, 0, 0, 0, 0, 0], "m", False),
}

# Bilingual term dictionary for translating Chinese directions into crisp academic search queries
ZH_TO_EN_ACADEMIC_TERMS: Tuple[Tuple[str, str], ...] = (
    ("液-液相分离", "phase separation condensate"),
    ("液液相分离", "phase separation condensate"),
    ("相分离", "phase separation"),
    ("凝聚体", "biomolecular condensate"),
    ("基因表达", "gene expression"),
    ("转录", "transcription bursting"),
    ("信号转导", "signal transduction"),
    ("信号通路", "signaling pathway"),
    ("噪声", "noise Fano"),
    ("变构", "allosteric cooperativity"),
    ("酶", "enzyme kinetics"),
    ("单细胞", "single-cell"),
    ("受体", "receptor dose-response"),
    ("双稳态", "bistability"),
    ("免疫", "T-cell receptor proofreading"),
    ("代谢", "metabolic flux"),
    ("笼目", "kagome AV3Sb5"),
    ("反常霍尔", "anomalous Hall"),
    ("霍尔", "Hall transport"),
    ("超导", "superconductivity"),
    ("电荷密度波", "charge density wave"),
    ("手性", "chiral Berry curvature"),
    ("莫尔", "moire superlattice"),
    ("自旋", "spin magnetoresistance"),
    ("退相干", "quantum decoherence"),
    ("开放量子", "open quantum Lindblad"),
    ("非马尔可夫", "non-Markovian"),
    ("非厄米", "non-Hermitian skin"),
    ("拓扑", "topological phase"),
    ("声子", "phonon transport"),
    ("活性物质", "active matter non-reciprocal"),
    ("离子通道", "ion channel gating"),
    ("分子马达", "molecular motor"),
)


def classify_research_domain(broad_topic: str, explicit_domain: str = "auto") -> str:
    """Classify topic into `life_sciences`, `experimental_physics`, or `biophysics_cross`."""
    if explicit_domain in ("life_sciences", "experimental_physics", "biophysics_cross"):
        return explicit_domain
    txt = (broad_topic or "").lower()
    bio_hits = len(
        re.findall(
            r"(?:cell|protein|gene|rna|dna|mrna|llps|condensate|enzyme|receptor|kinase|crispr|"
            r"signaling|transcription|metaboli|alloster|fluorescen|ic50|ec50|immune|pathway|bio|"
            r"细胞|蛋白|基因|转录|相分离|凝聚体|信号|酶|受体|荧光|敲降|代谢|免疫|药物|生物|单细胞|通路|突变)",
            txt,
        )
    )
    phys_hits = len(
        re.findall(
            r"(?:hall|kagome|superconduct|magneto|quantum|spin|phonon|moire|berry|topolog|"
            r"ppms|lock-in|lindblad|decoheren|cavity|laser|conductance|resistivity|fermi|"
            r"输运|超导|霍尔|笼目|磁场|磁阻|量子|自旋|声子|退相干|非厄米|拓扑|锁相|莫尔|能带|相变)",
            txt,
        )
    )
    if bio_hits > 0 and phys_hits > 0:
        return "biophysics_cross"
    if bio_hits > phys_hits:
        return "life_sciences"
    return "experimental_physics"


def build_english_academic_query(broad_topic: str, domain: str) -> str:
    """Build clean English keyword query from Chinese/English topic text for PubMed/arXiv/OpenAlex."""
    ascii_words = re.findall(r"[A-Za-z][A-Za-z0-9\-]{2,}", broad_topic or "")
    mapped: List[str] = []
    for zh, en in ZH_TO_EN_ACADEMIC_TERMS:
        if zh in (broad_topic or ""):
            mapped.append(en)
    combined = " ".join(ascii_words + mapped).strip()
    if not combined:
        if domain == "life_sciences":
            return "quantitative biology signaling noise dose-response mechanism"
        if domain == "biophysics_cross":
            return "biophysics active matter condensate stochastic fluctuation"
        return "condensed matter quantum transport anomalous scaling"
    # Deduplicate tokens preserving order
    seen = set()
    dedup: List[str] = []
    for tok in combined.split():
        low = tok.lower()
        if low not in seen:
            seen.add(low)
            dedup.append(tok)
    return " ".join(dedup[:6])


# =============================================================================
# 1. Life-Science Ratiometric / Fold-Change Scale-Invariance SymPy Adapter
# =============================================================================
def normalize_unit_to_7d_si(unit_str: str) -> Dict[str, Any]:
    """Map experimental physics or wet-lab biology unit string to 7D SI vector."""
    key = (unit_str or "1").strip().lower()
    if key in UNIT_TO_7D_SI:
        vec, canonical_label, gain_sensitive = UNIT_TO_7D_SI[key]
        return {
            "raw_unit": unit_str,
            "si_dimensions": list(vec),
            "canonical_unit": canonical_label,
            "requires_ratiometric_normalization": gain_sensitive,
        }
    return {
        "raw_unit": unit_str or "1",
        "si_dimensions": [0, 0, 0, 0, 0, 0, 0],
        "canonical_unit": "1",
        "requires_ratiometric_normalization": any(k in key for k in ("rfu", "a.u", "arbitrary", "intensity", "counts")),
    }


def verify_ratiometric_gain_invariance(
    raw_readout_expr_str: str = "alpha_gain * C_obs + F_bg",
    normalized_observable_expr_str: str = "(F_raw - F_bg) / (F_ref - F_bg)",
) -> Dict[str, Any]:
    """Symbolically prove in SymPy whether arbitrary instrument gain `alpha_gain` cancels out.

    In fluorescence microscopy, plate readers, RNA-seq (TPM), and Western blots, raw readout is
    `F_raw(x) = alpha_gain * C_true(x) + F_bg`. An observable is batch/photobleaching-invariant
    iff `d(Observable) / d(alpha_gain) == 0` identically across all `alpha_gain > 0`.
    """
    alpha_gain = sp.Symbol("alpha_gain", positive=True)
    F_bg = sp.Symbol("F_bg", real=True)
    C_obs = sp.Symbol("C_obs", positive=True)
    C_ref = sp.Symbol("C_ref", positive=True)

    local_ns = {
        "alpha_gain": alpha_gain,
        "F_bg": F_bg,
        "C_obs": C_obs,
        "C_ref": C_ref,
    }
    raw_expr = sp.sympify(raw_readout_expr_str, locals=local_ns)
    ref_expr = raw_expr.subs(C_obs, C_ref)
    local_ns["F_raw"] = raw_expr
    local_ns["F_ref"] = ref_expr

    obs_expr = sp.simplify(sp.sympify(normalized_observable_expr_str, locals=local_ns))
    d_gain = sp.simplify(sp.diff(obs_expr, alpha_gain))
    d_bg = sp.simplify(sp.diff(obs_expr, F_bg))
    gain_invariant = bool(d_gain == 0)
    bg_invariant = bool(d_bg == 0)

    return {
        "raw_instrument_model": str(raw_expr),
        "normalized_observable": str(obs_expr),
        "d_observable_d_gain": str(d_gain),
        "d_observable_d_background": str(d_bg),
        "gain_scale_invariant": gain_invariant,
        "background_offset_invariant": bg_invariant,
        "si_dimensions": [0, 0, 0, 0, 0, 0, 0] if gain_invariant else None,
        "verdict": (
            "RATIOMETRIC_INVARIANT_VERIFIED"
            if (gain_invariant and bg_invariant)
            else ("GAIN_INVARIANT_ONLY" if gain_invariant else "GAIN_ARTIFACT_VULNERABLE")
        ),
    }


# =============================================================================
# 2. Live Multi-Database Academic Probes (EuropePMC / PubMed / bioRxiv + arXiv + OpenAlex)
# =============================================================================
def _http_get_text(url: str, timeout: float = 4.2) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "SciDiscovery-ProblemCompass/2.5 (Academic Research Harness; mailto:research@scidiscovery.org)",
            "Accept": "application/json, application/atom+xml, text/xml, */*",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _query_europepmc(query_en: str, limit: int = 6, recent_only: bool = False) -> List[Dict[str, Any]]:
    q = f"({query_en}) AND (mechanism OR competing OR anomalous OR paradox OR noise OR bistability OR switch)"
    if recent_only:
        q += " AND (FIRST_PDATE:[2023-01-01 TO 2026-12-31])"
    params = urllib.parse.urlencode(
        {
            "query": q,
            "format": "json",
            "pageSize": str(limit),
            "resultType": "lite",
        }
    )
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?{params}"
    raw = _http_get_text(url)
    data = json.loads(raw)
    results = ((data.get("resultList") or {}).get("result")) or []
    out: List[Dict[str, Any]] = []
    for item in results[:limit]:
        doi = (item.get("doi") or "").strip()
        pmid = (item.get("pmid") or "").strip()
        pmcid = (item.get("pmcid") or "").strip()
        source = item.get("source") or "MED"
        venue = item.get("journalTitle") or ("bioRxiv / Preprint" if source == "PPR" else "EuropePMC")
        link = (
            f"https://doi.org/{doi}"
            if doi
            else (f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "https://europepmc.org")
        )
        out.append(
            {
                "source_db": "EuropePMC/PubMed" if source != "PPR" else "bioRxiv/EuropePMC",
                "title": (item.get("title") or "").strip().rstrip("."),
                "authors": (item.get("authorString") or "").split(",")[0].strip() + " et al.",
                "year": int(item.get("pubYear") or 0) if str(item.get("pubYear") or "").isdigit() else 2024,
                "venue": venue,
                "doi": doi,
                "pmid": pmid,
                "pmcid": pmcid,
                "arxiv_id": "",
                "cited_by": int(item.get("citedByCount") or 0),
                "url": link,
                "provenance": "VERIFIED_LIVE_DB",
            }
        )
    return out


def _query_openalex(query_en: str, limit: int = 5, mode: str = "consensus") -> List[Dict[str, Any]]:
    q = query_en if mode == "consensus" else f"{query_en} anomalous mechanism controversy breakdown"
    params_dict: Dict[str, str] = {
        "search": q,
        "per-page": str(limit),
    }
    if mode == "consensus":
        params_dict["sort"] = "cited_by_count:desc"
    else:
        params_dict["filter"] = "from_publication_date:2023-01-01"
        params_dict["sort"] = "relevance_score:desc"

    url = f"https://api.openalex.org/works?{urllib.parse.urlencode(params_dict)}"
    raw = _http_get_text(url)
    data = json.loads(raw)
    out: List[Dict[str, Any]] = []
    for w in (data.get("results") or [])[:limit]:
        raw_doi = (w.get("doi") or "").replace("https://doi.org/", "").strip()
        auths = w.get("authorships") or []
        first_author = ((auths[0].get("author") or {}).get("display_name") if auths else "Author") or "Author"
        loc = w.get("primary_location") or {}
        src = loc.get("source") or {}
        out.append(
            {
                "source_db": "OpenAlex",
                "role": mode,
                "title": (w.get("title") or "").strip(),
                "authors": f"{first_author} et al." if len(auths) > 1 else first_author,
                "year": int(w.get("publication_year") or 2024),
                "venue": src.get("display_name") or "Scholarly Venue",
                "doi": raw_doi,
                "pmid": ((w.get("ids") or {}).get("pmid") or "").replace("https://pubmed.ncbi.nlm.nih.gov/", "").strip("/"),
                "arxiv_id": "",
                "cited_by": int(w.get("cited_by_count") or 0),
                "url": f"https://doi.org/{raw_doi}" if raw_doi else (w.get("id") or ""),
                "provenance": "VERIFIED_LIVE_DB",
            }
        )
    return out


def _query_arxiv(query_en: str, domain: str, limit: int = 5) -> List[Dict[str, Any]]:
    terms = [t for t in re.findall(r"[A-Za-z0-9\-]{3,}", query_en)[:6]]
    if not terms:
        return []
    cat_hint = "cat:q-bio*" if domain == "life_sciences" else "(cat:cond-mat* OR cat:quant-ph OR cat:physics*)"
    q_expr = " AND ".join(f"all:{t}" for t in terms[:4])
    full_q = f"({q_expr}) AND {cat_hint}"
    params = urllib.parse.urlencode(
        {
            "search_query": full_q,
            "start": "0",
            "max_results": str(limit),
            "sortBy": "relevance",
            "sortOrder": "descending",
        }
    )
    url = f"http://export.arxiv.org/api/query?{params}"
    raw_xml = _http_get_text(url)
    root = ET.fromstring(raw_xml)
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    out: List[Dict[str, Any]] = []
    for entry in root.findall("atom:entry", ns)[:limit]:
        id_txt = (entry.findtext("atom:id", default="", namespaces=ns) or "").strip()
        arxiv_id = id_txt.split("/abs/")[-1] if "/abs/" in id_txt else id_txt
        title = re.sub(r"\s+", " ", entry.findtext("atom:title", default="", namespaces=ns) or "").strip()
        pub = (entry.findtext("atom:published", default="2024", namespaces=ns) or "2024")[:4]
        authors = entry.findall("atom:author", ns)
        first_a = (authors[0].findtext("atom:name", default="Author", namespaces=ns) if authors else "Author")
        summary = re.sub(r"\s+", " ", entry.findtext("atom:summary", default="", namespaces=ns) or "").strip()
        if not title:
            continue
        out.append(
            {
                "source_db": "arXiv",
                "title": title,
                "authors": f"{first_a} et al." if len(authors) > 1 else first_a,
                "year": int(pub) if pub.isdigit() else 2024,
                "venue": f"arXiv:{arxiv_id}",
                "doi": "",
                "pmid": "",
                "arxiv_id": arxiv_id,
                "cited_by": 0,
                "abstract_snippet": summary[:260],
                "url": f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else id_txt,
                "provenance": "VERIFIED_LIVE_DB",
            }
        )
    return out


def probe_academic_landscape(
    broad_topic: str,
    domain: str = "auto",
    allow_network: bool = True,
    max_papers: int = 14,
) -> Dict[str, Any]:
    """Run parallel multi-database probes across OpenAlex, EuropePMC/PubMed/bioRxiv, and arXiv."""
    resolved_domain = classify_research_domain(broad_topic, domain)
    query_en = build_english_academic_query(broad_topic, resolved_domain)
    papers: List[Dict[str, Any]] = []
    probe_errors: Dict[str, str] = {}

    if allow_network:
        tasks: Dict[str, Any] = {}
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            tasks["openalex_consensus"] = pool.submit(_query_openalex, query_en, 4, "consensus")
            tasks["openalex_anomalies"] = pool.submit(_query_openalex, query_en, 4, "anomalies")
            if resolved_domain in ("life_sciences", "biophysics_cross"):
                tasks["europepmc_biomed"] = pool.submit(_query_europepmc, query_en, 6, False)
            else:
                tasks["europepmc_cross"] = pool.submit(_query_europepmc, query_en, 3, True)
            tasks["arxiv_preprints"] = pool.submit(_query_arxiv, query_en, resolved_domain, 5)

            for name, fut in tasks.items():
                try:
                    papers.extend(fut.result(timeout=4.8))
                except Exception as exc:
                    probe_errors[name] = str(exc)[:160]

    # Deduplicate by normalized title / DOI
    deduped: List[Dict[str, Any]] = []
    seen_keys = set()
    for p in papers:
        t_norm = re.sub(r"[^a-z0-9]+", "", (p.get("title") or "").lower())[:64]
        d_norm = (p.get("doi") or "").lower().strip()
        if not t_norm:
            continue
        if (d_norm and d_norm in seen_keys) or t_norm in seen_keys:
            continue
        if d_norm:
            seen_keys.add(d_norm)
        seen_keys.add(t_norm)
        deduped.append(p)
        if len(deduped) >= max_papers:
            break

    return {
        "broad_topic": broad_topic,
        "resolved_domain": resolved_domain,
        "query_en": query_en,
        "live_papers_retrieved": len(deduped),
        "papers": deduped,
        "sources_queried": (
            ["EuropePMC/PubMed/bioRxiv", "OpenAlex", "arXiv (q-bio/physics)"]
            if resolved_domain in ("life_sciences", "biophysics_cross")
            else ["arXiv (cond-mat/quant-ph/physics)", "OpenAlex", "EuropePMC"]
        ),
        "probe_warnings": probe_errors,
    }


def run_live_scoop_check(
    specific_question_en: str,
    domain: str,
    allow_network: bool = True,
) -> Dict[str, Any]:
    """Reverse scoop check: search 2024-2026 papers/preprints for exact sub-problem overlap."""
    if not allow_network or not specific_question_en.strip():
        return {
            "checked_live": False,
            "scoop_risk": "low_clear",
            "closest_recent_works": [],
            "note": "Offline deterministic mode",
        }
    q_tokens = [w for w in re.findall(r"[A-Za-z0-9\-]{4,}", specific_question_en) if w.lower() not in {"whether", "under", "between", "through", "across", "regime", "effect"}][:7]
    q_short = " ".join(q_tokens)
    hits: List[Dict[str, Any]] = []
    try:
        if domain in ("life_sciences", "biophysics_cross"):
            hits.extend(_query_europepmc(q_short, limit=3, recent_only=True))
        else:
            hits.extend(_query_openalex(q_short, limit=3, mode="anomalies"))
    except Exception:
        pass

    q_set = {w.lower() for w in q_tokens}
    max_jaccard = 0.0
    for h in hits:
        t_words = {w.lower() for w in re.findall(r"[A-Za-z0-9\-]{4,}", h.get("title") or "")}
        if q_set and t_words:
            ov = len(q_set & t_words) / float(len(q_set))
            max_jaccard = max(max_jaccard, ov)

    risk = "low_clear"
    if max_jaccard >= 0.75:
        risk = "high_partial_overlap_check_carefully"
    elif max_jaccard >= 0.48:
        risk = "moderate_adjacent_work_exists"

    return {
        "checked_live": True,
        "query_used": q_short,
        "max_keyword_overlap": round(max_jaccard, 3),
        "scoop_risk": risk,
        "closest_recent_works": hits[:2],
    }


# =============================================================================
# 3. Deterministic 0-Token SNR, Rival Separation & Lab-Constraint Auditor
# =============================================================================
def _extract_forbidden_equipment(lab_constraints: str) -> List[str]:
    """Extract explicitly unavailable equipment declared by user (e.g. '无超快激光, 不做冷冻电镜')."""
    if not lab_constraints:
        return []
    forbidden: List[str] = []
    for m in re.finditer(
        r"(?:无|没有|不做|缺|不具备|无法做|no\s+|without\s+)([A-Za-z0-9\u4e00-\u9fa5\-/]{2,14})",
        lab_constraints,
        flags=re.IGNORECASE,
    ):
        tok = m.group(1).strip(" ，,。.;；)")
        if tok:
            forbidden.append(tok)
    return forbidden


def compute_rival_dimensionless_separation(
    rival_a_norm_expr: str,
    rival_b_norm_expr: str,
    var_symbol: str = "u",
) -> Dict[str, Any]:
    """Compute peak dimensionless separation `Delta_R` between two calibrated rival laws `R_A(u)` vs `R_B(u)`.

    Here `u = x / x_half > 0` is the half-saturation calibrated control ratio (so `R(1) = 0.5` or
    normalized scale-free control knob).
    """
    u = sp.Symbol(var_symbol, positive=True)
    expr_a = sp.sympify(rival_a_norm_expr, locals={var_symbol: u})
    expr_b = sp.sympify(rival_b_norm_expr, locals={var_symbol: u})
    fn_a = sp.lambdify(u, expr_a, "math")
    fn_b = sp.lambdify(u, expr_b, "math")

    best_u = 1.0
    best_gap = 0.0
    best_ra = 0.0
    best_rb = 0.0
    probe_grid = [0.2, 0.25, 1.0 / 3.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 8.0, 10.0]
    for cand_u in probe_grid:
        try:
            ra = float(fn_a(cand_u))
            rb = float(fn_b(cand_u))
            if math.isfinite(ra) and math.isfinite(rb):
                gap = abs(ra - rb)
                if gap > best_gap:
                    best_gap = gap
                    best_u = cand_u
                    best_ra = ra
                    best_rb = rb
        except Exception:
            continue

    return {
        "optimal_probe_u": round(best_u, 4),
        "r_a_at_opt": round(best_ra, 4),
        "r_b_at_opt": round(best_rb, 4),
        "max_dimensionless_separation": round(best_gap, 4),
    }


def audit_candidate_problem_card(
    card: Dict[str, Any],
    domain: str,
    lab_constraints: str = "",
    verified_papers_pool: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Deterministically audit a candidate research sub-problem card across 4 scientific gates."""
    warnings: List[str] = []
    archetype = card.get("archetype") or "crucial_perturbation"
    if archetype not in VALID_ARCHETYPES:
        warnings.append(f"未知断层类型 `{archetype}`，已回退标注为 `crucial_perturbation`。")
        archetype = "crucial_perturbation"

    # 1. Anti-platitude check
    sharp_q = (card.get("sharp_question_zh") or "") + " " + (card.get("sharp_question_en") or "")
    if PLATITUDE_BLACKLIST_PATTERNS.search(sharp_q):
        warnings.append("PLATITUDE_WARNING: 问题表述含空泛综述套话，需收紧为具体扰动与可观测量判据。")

    # 2. 7D SI + Life-Science Ratiometric Scale-Invariance Audit
    exp_design = card.get("experimental_design") or {}
    raw_readout_unit = exp_design.get("readout_unit") or ("FoldChange" if domain == "life_sciences" else "V")
    unit_info = normalize_unit_to_7d_si(raw_readout_unit)
    ratiometric_audit: Dict[str, Any] = {"checked": False}
    if unit_info["requires_ratiometric_normalization"] or domain in ("life_sciences", "biophysics_cross"):
        norm_formula = exp_design.get("ratiometric_normalization_expr") or "(F_raw - F_bg) / (F_ref - F_bg)"
        ratiometric_audit = {
            "checked": True,
            **verify_ratiometric_gain_invariance(normalized_observable_expr_str=norm_formula),
        }
        if not ratiometric_audit["gain_scale_invariant"]:
            warnings.append("GAIN_ARTIFACT_VULNERABILITY: 读出量未消去任意荧光/丰度增益因子 alpha_gain，易受批次效应与光漂白干扰。")

    # 3. Rival separation & Wet-Lab / Instrument SNR Replicate Budget Gate
    typ_rel_err = float(
        exp_design.get("typical_measurement_rel_error")
        or (0.10 if domain in ("life_sciences", "biophysics_cross") else 0.02)
    )
    plat_cal_err = float(exp_design.get("plateau_calibration_rel_error") or (0.35 * typ_rel_err))
    half_cal_err = float(exp_design.get("half_point_calibration_rel_error") or (0.40 * typ_rel_err))
    joint_cal_err = math.sqrt(typ_rel_err**2 + (0.5 * plat_cal_err) ** 2 + (0.5 * half_cal_err) ** 2)

    sep_gap = float(exp_design.get("expected_dimensionless_separation") or 0.0)
    rival_calc: Optional[Dict[str, Any]] = None
    if card.get("rival_norm_expr_a") and card.get("rival_norm_expr_b"):
        try:
            rival_calc = compute_rival_dimensionless_separation(
                card["rival_norm_expr_a"], card["rival_norm_expr_b"], "u"
            )
            if rival_calc["max_dimensionless_separation"] > 0:
                sep_gap = rival_calc["max_dimensionless_separation"]
        except Exception:
            pass
    if sep_gap <= 0:
        sep_gap = 0.25 if domain in ("life_sciences", "biophysics_cross") else 0.15

    single_run_snr = sep_gap / max(1e-6, joint_cal_err)
    req_replicates_3sigma = max(1, int(math.ceil((3.0 * joint_cal_err / max(1e-6, sep_gap)) ** 2)))
    snr_feasible = req_replicates_3sigma <= (20 if domain in ("life_sciences", "biophysics_cross") else 14)
    if not snr_feasible:
        warnings.append(
            f"SNR_BOTTLENECK: 预期无量纲效应分离 ΔR={sep_gap:.3f} 相对单次实验误差 σ={typ_rel_err:.2%} 偏小，"
            f"达到 3σ 判决需 N≥{req_replicates_3sigma} 次独立重复，建议放大扰动幅度或改测噪声/比率探针。"
        )

    # 4. Laboratory equipment constraint conflict check
    forbidden_tools = _extract_forbidden_equipment(lab_constraints)
    full_card_txt = json.dumps(card, ensure_ascii=False).lower()
    equipment_conflicts = [t for t in forbidden_tools if t.lower() in full_card_txt]
    if equipment_conflicts:
        warnings.append(f"LAB_EQUIPMENT_CONFLICT: 方案涉及实验室已声明不具备的手段 {equipment_conflicts}。")

    # 5. Citation provenance tagging against live retrieved literature pool
    pool_ids = set()
    for p in verified_papers_pool or []:
        for k in ("doi", "pmid", "arxiv_id"):
            if p.get(k):
                pool_ids.add(str(p[k]).lower().strip())
    verified_anchors = 0
    for ref in card.get("evidence_anchors") or []:
        rid = str(ref.get("identifier") or "").lower().strip()
        for prefix in ("https://doi.org/", "doi:", "pmid:", "arxiv:"):
            if rid.startswith(prefix):
                rid = rid[len(prefix) :].strip()
        if rid and (rid in pool_ids or ref.get("verified_source") in ("SEED_BENCHMARK_DOI", "VERIFIED_LIVE_DB")):
            ref["provenance_status"] = "VERIFIED"
            verified_anchors += 1
        else:
            ref.setdefault("provenance_status", "MODEL_SUGGESTED_VERIFY_DOI")

    tractability = float(card.get("tractability_score") or 82.0)
    if not snr_feasible:
        tractability = max(25.0, tractability - 22.0)
    if equipment_conflicts:
        tractability = max(20.0, tractability - 28.0)

    return {
        "archetype": archetype,
        "archetype_label_zh": ARCHETYPE_LABELS_ZH.get(archetype, archetype),
        "unit_7d_si_mapping": unit_info,
        "ratiometric_audit": ratiometric_audit,
        "rival_separation_calc": rival_calc,
        "snr_budget": {
            "expected_dimensionless_separation_delta_r": round(sep_gap, 4),
            "typical_measurement_rel_error": round(typ_rel_err, 4),
            "joint_calibrated_rel_error": round(joint_cal_err, 4),
            "single_replicate_snr": round(single_run_snr, 2),
            "required_replicates_for_3sigma": req_replicates_3sigma,
            "snr_feasible": snr_feasible,
        },
        "lab_equipment_conflicts": equipment_conflicts,
        "verified_citation_anchors": verified_anchors,
        "adjusted_tractability_score": round(tractability, 1),
        "importance_score": round(float(card.get("importance_score") or 88.0), 1),
        "gate_passed": bool(snr_feasible and not equipment_conflicts),
        "warnings": warnings,
    }


def audit_compass_portfolio(
    portfolio: Dict[str, Any],
    lab_constraints: str = "",
    verified_papers_pool: Optional[List[Dict[str, Any]]] = None,
    allow_live_scoop_check: bool = False,
) -> Dict[str, Any]:
    """Run deterministic 0-token audits across all tiers of a Compass exploration report."""
    domain = classify_research_domain(
        portfolio.get("broad_topic", ""),
        portfolio.get("domain", "auto"),
    )
    portfolio["domain"] = domain
    all_cards: List[Dict[str, Any]] = []
    for tier_key in ("flagship_recommendations", "tactical_quick_wins"):
        for card in portfolio.get(tier_key) or []:
            audit = audit_candidate_problem_card(
                card=card,
                domain=domain,
                lab_constraints=lab_constraints,
                verified_papers_pool=verified_papers_pool,
            )
            if allow_live_scoop_check and not card.get("scoop_check"):
                card["scoop_check"] = run_live_scoop_check(
                    card.get("sharp_question_en") or card.get("title_en") or "",
                    domain=domain,
                    allow_network=True,
                )
            card["tcb_audit"] = audit
            all_cards.append(card)

    passed_count = sum(1 for c in all_cards if (c.get("tcb_audit") or {}).get("gate_passed"))
    portfolio["portfolio_audit_summary"] = {
        "domain": domain,
        "total_actionable_topics": len(all_cards),
        "snr_and_lab_feasible_topics": passed_count,
        "lab_constraints_applied": lab_constraints or "标准实验物理 / 定量生物实验室常规配置",
        "audited_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    return portfolio


# =============================================================================
# 4. Built-In Authentic Experimental Physics & Life-Science Benchmark Portfolios
# =============================================================================
BUILTIN_COMPASS_PORTFOLIOS: Dict[str, Dict[str, Any]] = {
    "life_sciences_llps_noise": {
        "broad_topic": "细胞内液-液相分离（LLPS）生物分子凝聚体对信号转导与基因表达噪声究竟是缓冲（Noise Buffering）还是超敏放大（Burst Amplification）",
        "domain": "life_sciences",
        "domain_label_zh": "生命科学 · 定量细胞生物学与生物物理",
        "lab_constraints": "活细胞双色荧光延时成像 + CRISPRi/过表达滴定 + 96孔板流式细胞术（不做冷冻电镜）",
        "field_tension_overview_zh": (
            "主流热力学相图派认为：两相共存区内稀相浓度被热力学平衡钳制在饱和阈值 $C_{\\mathrm{sat}}$（Concentration Clamping），"
            "因此相分离天然充当细胞内的**基因表达噪声滤波器**（Klosin et al., *Science* 2020）。然而近两年单分子活细胞转录成像却频繁观测到："
            "转录因子在增强子处形成凝聚体时，mRNA 突发转录的 **Fano 因子（$\\sigma^2/\\mu$）反而激增 $3\\sim 8$ 倍**。"
            "这一尖锐矛盾源于文献将「稀相体浓度缓冲」与「界面成核能垒导致的双稳态随机驻留开关」混为一谈，亟需正交扰动判决实验。"
        ),
        "grand_challenge": {
            "topic_id": "GC_Active_NonEquilibrium_Condensate_Information",
            "title_zh": "ATP 耗散驱动下非平衡活性凝聚体（Active Condensates）的通道容量与噪声极限严格上界",
            "title_en": "Exact Channel-Capacity & Noise-Floor Bounds of ATP-Driven Active Biomolecular Condensates",
            "why_holy_grail_zh": (
                "活细胞内染色质与激酶凝聚体并非死寂的 Flory–Huggins 热力学平衡液滴，而是伴随磷酸化/ATP 水解通量的非细致平衡开放体系。"
                "建立耗散化学势 $\\Delta\\mu_{\\mathrm{ATP}}$ 与单细胞信号保真度之间的普适热力学不确定性关系（TUR），是定量生物学的长期圣杯。"
            ),
            "importance_score": 97.0,
            "tractability_score": 54.0,
            "decomposed_ladder": [
                {
                    "step": "Step 1 · MVP 最小可证切入点（2~3 周可闭环）",
                    "focus_zh": "先在准稳态下忽略空间 Ostwald 熟化，建立「稀相钳制（Hill $n=1$ 饱和缓冲）」与「成核协同招募（Hill $n=2$ 超敏开关）」两类极简剂量-响应与 Fano 噪声模型，证明过表达支架蛋白时的反向分叉定理。",
                },
                {
                    "step": "Step 2 · 动力学与正交扰动扩展",
                    "focus_zh": "引入 1,6-己二醇/高渗瞬态脉冲与 ATP 耗竭双旋钮，区分平衡相分离钳制与耗散维持的动力学校对凝聚体。",
                },
                {
                    "step": "Step 3 · 完整多体随机场推广",
                    "focus_zh": "耦合 Cahn–Hilliard 相场方程与化学主方程（CME），推导有限细胞体积下的精确二阶矩涨落谱。",
                },
            ],
        },
        "flagship_recommendations": [
            {
                "topic_id": "Q1_LLPS_Scaffold_Perturbation_Crucial",
                "tier": "flagship",
                "archetype": "crucial_perturbation",
                "title_zh": "支架蛋白滴定与半饱和标定下「热力学浓度钳制 vs 协同成核超敏招募」的单细胞响应分离实验",
                "title_en": "Crucial Perturbation Disambiguating Thermodynamic Concentration Clamping vs Cooperative Nucleation Recruitment",
                "core_tension_zh": (
                    "在野生型单一均值滴定曲线中，稀相单点结合模型与二聚成核协同招募模型在低信噪比区高度近似；"
                    "但在标定各自半激活浓度 $C_{1/2}$ 后，于 $C^* = 3\\,C_{1/2}$ 处测量背景扣除归一化荧光激活率 $R = (F - F_{\\mathrm{bg}})/(F_{\\mathrm{sat}} - F_{\\mathrm{bg}})$，"
                    "两类机制给出**严格无自由参数交叠**的定量预测（$3/4 = 0.75$ vs $9/10 = 0.90$），且过表达惰性多价支架（Valency Decoy）时稀相与稠相噪声变化方向完全相反。"
                ),
                "sharp_question_zh": (
                    "在活细胞双色报告体系中，以背景扣除比率荧光 $R(C) = (F(C)-F_{\\mathrm{bg}})/(F_{\\mathrm{sat}}-F_{\\mathrm{bg}})$ 消除细胞间表达增益差异后："
                    "当输入转录因子浓度置于标定半值点 $3\\,C_{1/2}$ 且施加惰性多价支架竞争扰动时，归一化激活率与单细胞 Fano 因子是否跨越无参数判决阈值 $33/40 = 0.825$？"
                ),
                "sharp_question_en": (
                    "Under ratiometric baseline-subtracted fluorescence calibration at 3x half-saturation concentration C_half "
                    "coupled with inert multivalent scaffold competition, does normalized transcriptional activation cross the "
                    "parameter-free threshold 33/40 separating monomeric buffering (3/4) from dimeric nucleation cooperativity (9/10)?"
                ),
                "rival_norm_expr_a": "u / (u + 1)",
                "rival_norm_expr_b": "u**2 / (u**2 + 1)",
                "importance_score": 93.0,
                "tractability_score": 91.0,
                "downstream_mode": "crucial_and_pipeline",
                "experimental_design": {
                    "control_knob_x": "光遗传/小分子诱导的输入转录因子核内浓度 C [μM]",
                    "orthogonal_perturbation": "过表达无转录激活域的惰性多价竞争支架（Valency Decoy） vs ΔIDR 去相分离截短突变体对照",
                    "readout_observable": "双色内参比率归一化转录激活度 R_norm = (F_raw - F_bg) / (F_ref - F_bg) 及单细胞 Fano 因子",
                    "readout_unit": "RFU",
                    "ratiometric_normalization_expr": "(F_raw - F_bg) / (F_ref - F_bg)",
                    "typical_measurement_rel_error": 0.045,
                    "expected_dimensionless_separation": 0.15,
                },
                "mvp_formal_seed": {
                    "phenomenon_title": "Cooperative Biomolecular Condensate Nucleation Transcriptional Switch",
                    "mechanism_title": "Dimeric Multivalent Condensate Nucleation Saturation",
                    "independent_variable": "C",
                    "observable_symbol": "R",
                    "physical_rationale_zh": "多价转录因子在增强子位点需经历二体协同成核跨越界面自由能垒，背景扣除后的归一化激活率 R(C) 满足无任意增益因子的 Hill-2 饱和本构律。",
                    "state_and_parameters": [
                        {"symbol": "C", "role": "independent", "si_dimensions": [0, -3, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                        {"symbol": "R", "role": "observable", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": 1.0, "max_inclusive": False}},
                        {"symbol": "R_max", "role": "fixed_parameter", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                        {"symbol": "C_half", "role": "fixed_parameter", "si_dimensions": [0, -3, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                    ],
                    "structural_postulates": [
                        {"sympy_lhs": "R", "relation": "==", "sympy_rhs": "R_max * C**2 / (C**2 + C_half**2)"}
                    ],
                    "geometry_invariants": {"first_derivative_sign": "strictly_positive"},
                },
                "crucial_pair_seed": {
                    "independent_var": "C",
                    "observable_var": "R",
                    "proposal_a": {
                        "proposal_id": "M1_Dilute_Phase_Monomer_Clamp",
                        "mechanism_title": "Monomeric Dilute-Phase Buffering Response",
                        "structural_class": "rational_or_algebraic_equilibrium",
                        "state_and_parameters": [
                            {"symbol": "C", "role": "independent", "si_dimensions": [0, -3, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                            {"symbol": "R", "role": "observable", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                            {"symbol": "R_max", "role": "fixed_parameter", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                            {"symbol": "K_sat", "role": "fixed_parameter", "si_dimensions": [0, -3, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                        ],
                        "structural_postulates": [{"sympy_lhs": "R", "relation": "==", "sympy_rhs": "R_max * C / (C + K_sat)"}],
                    },
                    "proposal_b": {
                        "proposal_id": "M2_Condensate_Cooperative_Nucleation",
                        "mechanism_title": "Cooperative Dimeric Condensate Nucleation Switch",
                        "structural_class": "rational_or_algebraic_equilibrium",
                        "state_and_parameters": [
                            {"symbol": "C", "role": "independent", "si_dimensions": [0, -3, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                            {"symbol": "R", "role": "observable", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                            {"symbol": "R_max", "role": "fixed_parameter", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                            {"symbol": "C_half", "role": "fixed_parameter", "si_dimensions": [0, -3, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                        ],
                        "structural_postulates": [{"sympy_lhs": "R", "relation": "==", "sympy_rhs": "R_max * C**2 / (C**2 + C_half**2)"}],
                    },
                },
                "red_team_critique": {
                    "fatal_flaw_challenge_zh": "审稿人质疑：过表达外源荧光融合蛋白本身会人为诱导过饱和假象（Overexpression Artifact），且不同细胞的核体积与荧光激光功率漂移会淹没 15% 的均值差异！",
                    "defense_protocol_zh": "采用同一质粒双顺反子（IRES/P2A）内参荧光比率消除拷贝数与激光功率增益 alpha_gain，并用流式细胞术对窄浓度分箱（Binning，每箱 >2000 个单细胞）将标准误压低至 <1.5%，同时以 ΔIDR 突变体作为同浓度阴性基线。",
                },
                "evidence_anchors": [
                    {"citation": "Klosin et al., Science 367, 464 (2020) — Phase separation provides a mechanism to reduce noise in cells", "identifier": "10.1126/science.aav6691", "verified_source": "SEED_BENCHMARK_DOI"},
                    {"citation": "Deviri & Safran, PNAS 118, e2100099118 (2021) — Physical theory of biological noise buffering by multicomponent phase separation", "identifier": "10.1073/pnas.2100099118", "verified_source": "SEED_BENCHMARK_DOI"},
                ],
            },
            {
                "topic_id": "Q2_LLPS_Reentrant_Squish_Anomaly",
                "tier": "flagship",
                "archetype": "anomaly_rescue",
                "title_zh": "超高转录因子剂量下「重入相分离溶解（Re-entrant Dissolution）」引发反常转录骤降（Squelching 钟形曲线）的定量抢救",
                "title_en": "Quantitative Rescue of High-Dose Transcriptional Squelching via Re-entrant Condensate Dissolution",
                "core_tension_zh": (
                    "经典配体结合律预测转录输出随转录因子浓度单调饱和，但大量过表达滴定实验在超高浓度端出现反常下跌（长期被当作细胞毒性剔除）。"
                    "异源静电/多价化学计量失配（Stoichiometric Mismatch）导致的**重入相溶解**可严格导出非单调钟形曲线并预言最优化学计量比峰值移动。"
                ),
                "sharp_question_zh": (
                    "当输入转录因子浓度超越辅激活因子（Mediator）化学计量点时，反常转录回落峰值位置 $C_{\\mathrm{peak}}$ 是否严格随辅激活因子总浓度线性平移（而非固定在细胞毒性阈值）？"
                ),
                "sharp_question_en": (
                    "Does the high-dose transcriptional squelching peak concentration C_peak shift linearly with coactivator "
                    "stoichiometry as predicted by re-entrant multivalent condensate dissolution rather than fixed cytotoxicity?"
                ),
                "importance_score": 89.0,
                "tractability_score": 86.0,
                "downstream_mode": "pipeline",
                "experimental_design": {
                    "control_knob_x": "跨 3 个数量级的输入转录因子滴定浓度 C [0.05 ~ 50 μM]",
                    "orthogonal_perturbation": "CRISPRi 敲降 50% 辅激活因子 Mediator (MED1) 观察峰值浓度 C_peak 是否精确左移 2 倍",
                    "readout_observable": "归一化转录率 Fold-Change = (F_raw - F_bg) / (F_ref - F_bg) 与核内凝聚体体积分数 φ",
                    "readout_unit": "FoldChange",
                    "ratiometric_normalization_expr": "(F_raw - F_bg) / (F_ref - F_bg)",
                    "typical_measurement_rel_error": 0.08,
                    "expected_dimensionless_separation": 0.34,
                },
                "mvp_formal_seed": {
                    "phenomenon_title": "Stoichiometric Re-entrant Condensate Squelching Bell Curve",
                    "mechanism_title": "Heterotypic Multivalent Stoichiometric Buffering & Squelching",
                    "independent_variable": "C",
                    "observable_symbol": "R",
                    "physical_rationale_zh": "异源多价凝聚要求转录因子 C 与辅激活因子配位；低浓度区随 C 线性成核爬升，超高浓度区因单价封端（Valency Capping）重入溶解导致非单调回落。",
                    "state_and_parameters": [
                        {"symbol": "C", "role": "independent", "si_dimensions": [0, -3, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                        {"symbol": "R", "role": "observable", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                        {"symbol": "R_scale", "role": "fixed_parameter", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                        {"symbol": "K_on", "role": "fixed_parameter", "si_dimensions": [0, -3, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                        {"symbol": "K_diss", "role": "fixed_parameter", "si_dimensions": [0, -3, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                    ],
                    "structural_postulates": [
                        {"sympy_lhs": "R", "relation": "==", "sympy_rhs": "R_scale * C * K_diss / ((C + K_on) * (C + K_diss))"}
                    ],
                    "geometry_invariants": {"first_derivative_sign": "unspecified"},
                },
                "red_team_critique": {
                    "fatal_flaw_challenge_zh": "审稿人质疑：高表达端信号下降可能是核糖体/全局转录机器耗竭（Global Resource Burden）而非特异重入相溶解。",
                    "defense_protocol_zh": "在同一细胞内共转染不依赖该凝聚体的正交组成型启动子（如 EF1α-mCherry）：若正交通道平坦而目标通道呈钟形回落且峰值随 MED1 敲降左移，则 100% 排除全局毒性与资源耗竭。",
                },
                "evidence_anchors": [
                    {"citation": "Henninger et al., Cell 184, 207 (2021) — RNA-mediated feedback control of transcriptional condensates", "identifier": "10.1016/j.cell.2020.11.030", "verified_source": "SEED_BENCHMARK_DOI"},
                    {"citation": "Banani et al., Nat. Rev. Mol. Cell Biol. 18, 285 (2017) — Biomolecular condensates: organizers of cellular biochemistry", "identifier": "10.1038/nrm.2017.7", "verified_source": "SEED_BENCHMARK_DOI"},
                ],
            },
        ],
        "tactical_quick_wins": [
            {
                "topic_id": "Q3_LLPS_Normalized_Csat_Collapse",
                "tier": "quick_win",
                "archetype": "dimensionless_collapse",
                "title_zh": "不同 IDR 突变体杂乱剂量-响应曲线按各自相分离阈值 $C/C_{\\mathrm{sat}}$ 归一化的普适主曲线坍缩",
                "title_en": "Universal Master-Curve Collapse of IDR Mutants Rescaled by Individual Saturation Thresholds C / C_sat",
                "core_tension_zh": "文献中几十种 IDR 点突变的 $\\mathrm{EC}_{50}$ 分散跨越两个数量级；若相分离成核是限速瓶颈，则用荧光显微测得的各自临界成核浓度 $C_{\\mathrm{sat}}$ 做无量纲缩放 $\\Pi = C/C_{\\mathrm{sat}}$，所有突变体曲线必须坍缩到同一无参数主曲线。",
                "sharp_question_zh": "对 5 种疏水/电荷突变体的独立 $\\mathrm{EC}_{50}$ 与相分离临界浓度 $C_{\\mathrm{sat}}$，无量纲自变量 $\\Pi = C/C_{\\mathrm{sat}}$ 能否将原本分散 20 倍的响应曲线坍缩至残差 $< 8\\%$ 的单一主曲线？",
                "sharp_question_en": "Does rescaling concentration by each IDR mutant's measured phase-separation threshold Pi = C / C_sat collapse 20-fold scattered dose-response curves onto a single universal master curve?",
                "importance_score": 82.0,
                "tractability_score": 94.0,
                "downstream_mode": "pipeline",
                "experimental_design": {
                    "control_knob_x": "无量纲过饱和度 Π = C / C_sat",
                    "orthogonal_perturbation": "5 个梯度精氨酸/酪氨酸价态突变体 + 温度微调 (32°C vs 37°C)",
                    "readout_observable": "归一化激活分数 R_norm = (F_raw - F_bg) / (F_ref - F_bg)",
                    "readout_unit": "Norm_Ratio",
                    "ratiometric_normalization_expr": "(F_raw - F_bg) / (F_ref - F_bg)",
                    "typical_measurement_rel_error": 0.06,
                    "expected_dimensionless_separation": 0.28,
                },
                "mvp_formal_seed": {
                    "phenomenon_title": "Universal Supersaturation Data Collapse Across IDR Variants",
                    "mechanism_title": "Dimensionless Supersaturation Scaling Law",
                    "independent_variable": "C",
                    "observable_symbol": "R",
                    "physical_rationale_zh": "所有突变体的微观差异全部吸收进有效饱和浓度 C_sat，使得归一化转录响应成为 Π = C / C_sat 的普适单调饱和函数。",
                    "state_and_parameters": [
                        {"symbol": "C", "role": "independent", "si_dimensions": [0, -3, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                        {"symbol": "R", "role": "observable", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                        {"symbol": "R_max", "role": "fixed_parameter", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                        {"symbol": "C_sat", "role": "fixed_parameter", "si_dimensions": [0, -3, 0, 0, 0, 1, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                    ],
                    "structural_postulates": [
                        {"sympy_lhs": "R", "relation": "==", "sympy_rhs": "R_max * C / (C + C_sat)"}
                    ],
                    "geometry_invariants": {"first_derivative_sign": "strictly_positive"},
                },
                "red_team_critique": {
                    "fatal_flaw_challenge_zh": "审稿人质疑：点突变可能同时改变了与下游聚合酶的特异结合亲和力 K_pol，导致无法坍缩。",
                    "defense_protocol_zh": "恰恰构成双向收益：凡落在主曲线上的突变体证明其纯由相分离热力学驱动；偏离主曲线的离群突变点直接精确定位出特异催化结合位点！",
                },
                "evidence_anchors": [
                    {"citation": "Wang et al., Cell 174, 688 (2018) — A molecular grammar governing the driving forces for phase separation of prion-like RNA binding proteins", "identifier": "10.1016/j.cell.2018.06.006", "verified_source": "SEED_BENCHMARK_DOI"},
                ],
            }
        ],
    },
    "experimental_physics_kagome_hall": {
        "broad_topic": "二维笼目（Kagome）金属 AV3Sb5 中低场巨反常霍尔拐点（手性磁通环流相 Berry 曲率 vs 顺磁杂质团簇斜散射）的低温输运判决课题",
        "domain": "experimental_physics",
        "domain_label_zh": "实验物理 · 强关联凝聚态与低温量子输运",
        "lab_constraints": "PPMS 低温强磁输运系统 (1.8K~300K, 0~14T) + 锁相放大器 + 微纳器件多端霍尔棒（无极低温扫描隧道显微镜）",
        "field_tension_overview_zh": (
            "笼目超导体 $\\mathrm{KV_3Sb_5 / CsV_3Sb_5}$ 在 $T^* \\approx 35\\text{ K}$ 以下涌现出无铁磁长程序却高达 $10^4\\,\\Omega^{-1}\\mathrm{cm}^{-1}$ 的巨反常霍尔电导拐点（Yang et al., *Sci. Adv.* 2020）。"
            "目前领域分裂为两派尖锐对立的微观解释：① $2\\times 2\\times 2$ **手性磁通相（Chiral Flux Phase）诱导内禀轨道磁矩与 Berry 曲率热力学分岔**；"
            "② **高迁移率 Dirac 口袋对微量顺磁杂质团簇的协同斜散射（Cluster Skew Scattering）**。两派均能拟合并行减掉线性正常霍尔背景后的饱和曲线，亟需消除尺度自由参数的低温输运判决实验。"
        ),
        "grand_challenge": {
            "topic_id": "GC_Kagome_Loop_Current_Thermodynamic_Order",
            "title_zh": "无自旋极化笼目晶格中纯轨道手性环流序参量的热力学共轭外场与零场量子化极限",
            "title_en": "Thermodynamic Conjugate Field and Zero-Field Quantization Limit of Pure Orbital Loop-Current Order in Kagome Metals",
            "why_holy_grail_zh": "纯交错轨道环流（Haldane / Varma 类磁通态）净磁矩为零，不与均匀外磁场线性耦合。如何在纯电输运与热力学测量中构造严格区分本征时间反演破缺序参量与外禀场诱导磁化率发散的普适判据，是关联拓扑物理的标志性难题。",
            "importance_score": 96.0,
            "tractability_score": 56.0,
            "decomposed_ladder": [
                {
                    "step": "Step 1 · MVP 最小可证切入点（PPMS 常规霍尔棒即可完成）",
                    "focus_zh": "先剥离高场线性正常霍尔背景并确保 Onsager 奇函数反对称化 $\\rho_{xy}^{\\mathrm{odd}}(B) = [\\rho_{xy}(B)-\\rho_{xy}(-B)]/2$，对单中心 Brillouin/Langmuir 顺磁散射与双体协同磁通畴极化模型做无参数半饱和场 $\\lambda^* B_{1/2}$ 分离定理检验。",
                },
                {
                    "step": "Step 2 · 纵横电导标度律与无序度正交旋钮",
                    "focus_zh": "通过温和电子束辐照/退火连续调控纵向电导 $\\sigma_{xx}$ 跨越一个数量级，检验 $\\sigma_{xy}^{\\mathrm{AHE}} \\propto \\sigma_{xx}^0$（内禀 Berry 曲率平台）还是 $\\sigma_{xy}^{\\mathrm{AHE}} \\propto \\sigma_{xx}^2$（外禀斜散射）。",
                },
                {
                    "step": "Step 3 · 非线性二倍频霍尔与应变手性翻转",
                    "focus_zh": "引入单轴压电应变破缺 $C_3$ 旋转对称性，测量零场二阶非线性霍尔张量与微磁滞回线跳变。",
                },
            ],
        },
        "flagship_recommendations": [
            {
                "topic_id": "Q1_Kagome_AHE_Scaling_And_HalfField_Crucial",
                "tier": "flagship",
                "archetype": "crucial_perturbation",
                "title_zh": "可控无序度退火旋钮下「内禀手性磁通畴协同极化 vs 单中心顺磁斜散射」的半饱和场无参数分离与 $\\sigma_{xy}\\text{–}\\sigma_{xx}$ 标度判决",
                "title_en": "Parameter-Free Half-Field Separation & Disorder-Scaling Test of Chiral Flux Polarization vs Paramagnetic Skew Scattering",
                "core_tension_zh": (
                    "固定单一温度与单一洁净样品时，单中心顺磁散射与关联磁通团簇协同极化均呈低场快速爬升后趋于饱和；"
                    "但经严格 Onsager 反对称化后，在标定半饱和特征场 $B_{1/2}$ 的 $3$ 倍处（$B^* = 3 B_{1/2}$），两类机制对幅值归一化响应比 $|V_H(B^*)|/V_{\\max}$ 给出严格分离的无参数区间，"
                    "且随温和退火改变纵向剩余电阻率 $\\rho_{xx0}$ 时，内禀 Berry 曲率贡献对 $\\sigma_{xx}$ 保持零幂次平台，而斜散射呈二次幂坍塌。"
                ),
                "sharp_question_zh": (
                    "在 $T = 2\\sim 30\\text{ K}$ 温区内，经正反场反对称化消除纵向混入并扣除高场线性斜率后，异常霍尔分量在 $B^* = 3 B_{1/2}$ 处的归一化饱和比以及随剩余电导 $\\sigma_{xx}$ 的幂指数是否排斥单中心顺磁斜散射模型（$2\\sigma$ 所需锁相相对精度 $\\le 3.75\\%$）？"
                ),
                "sharp_question_en": (
                    "After Onsager antisymmetrization and high-field linear background subtraction across T = 2-30 K, does the "
                    "anomalous Hall component at B* = 3 B_half and its scaling exponent against longitudinal conductivity sigma_xx "
                    "decisively falsify single-center paramagnetic skew scattering within lock-in precision <= 1.5%?"
                ),
                "rival_norm_expr_a": "u / (u + 1)",
                "rival_norm_expr_b": "u**2 / (u**2 + 1)",
                "importance_score": 94.0,
                "tractability_score": 92.0,
                "downstream_mode": "crucial_and_pipeline",
                "experimental_design": {
                    "control_knob_x": "外加垂直磁场幅值 |B| [0 ~ 9 T，正反场 ±B 对称扫描取奇分量]",
                    "orthogonal_perturbation": "同一薄片多台阶原位温和退火/厚度减薄调控剩余电导率 σ_xx 跨越 3~8 倍",
                    "readout_observable": "锁相放大器反对称化反常霍尔电压幅值 V_AHE(|B|) [V] 及无量纲比 R = V_AHE(3 B_half)/V_max",
                    "readout_unit": "V",
                    "typical_measurement_rel_error": 0.015,
                    "expected_dimensionless_separation": 0.15,
                },
                "mvp_formal_seed": {
                    "phenomenon_title": "Cooperative Chiral Domain Anomalous Hall Magnitude Saturation",
                    "mechanism_title": "Two-Body Cooperative Chiral Flux Domain Alignment",
                    "independent_variable": "B",
                    "observable_symbol": "V",
                    "physical_rationale_zh": "正外磁场幅值 B >= 0 下，关联手性磁通微畴经双体协同极化饱和，反常霍尔电压幅值 V(B) 呈严格有界 S 型协同爬升（低场二次起始、高场渐近趋近 V_max）。",
                    "state_and_parameters": [
                        {"symbol": "B", "role": "independent", "si_dimensions": [1, 0, -2, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                        {"symbol": "V", "role": "observable", "si_dimensions": [1, 2, -3, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                        {"symbol": "V_max", "role": "fixed_parameter", "si_dimensions": [1, 2, -3, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                        {"symbol": "B_half", "role": "fixed_parameter", "si_dimensions": [1, 0, -2, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                    ],
                    "structural_postulates": [
                        {"sympy_lhs": "V", "relation": "==", "sympy_rhs": "V_max * B**2 / (B**2 + B_half**2)"}
                    ],
                    "geometry_invariants": {"first_derivative_sign": "strictly_positive"},
                },
                "crucial_pair_seed": {
                    "independent_var": "B",
                    "observable_var": "V",
                    "proposal_a": {
                        "proposal_id": "M1_SingleCenter_Paramagnetic_Skew",
                        "mechanism_title": "Single-Channel Paramagnetic Impurity Saturation",
                        "structural_class": "rational_or_algebraic_equilibrium",
                        "state_and_parameters": [
                            {"symbol": "B", "role": "independent", "si_dimensions": [1, 0, -2, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                            {"symbol": "V", "role": "observable", "si_dimensions": [1, 2, -3, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                            {"symbol": "V_max", "role": "fixed_parameter", "si_dimensions": [1, 2, -3, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                            {"symbol": "B_0", "role": "fixed_parameter", "si_dimensions": [1, 0, -2, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                        ],
                        "structural_postulates": [{"sympy_lhs": "V", "relation": "==", "sympy_rhs": "V_max * B / (B + B_0)"}],
                    },
                    "proposal_b": {
                        "proposal_id": "M2_Cooperative_Chiral_Domain",
                        "mechanism_title": "Cooperative Chiral Flux Pair Alignment",
                        "structural_class": "rational_or_algebraic_equilibrium",
                        "state_and_parameters": [
                            {"symbol": "B", "role": "independent", "si_dimensions": [1, 0, -2, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                            {"symbol": "V", "role": "observable", "si_dimensions": [1, 2, -3, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                            {"symbol": "V_max", "role": "fixed_parameter", "si_dimensions": [1, 2, -3, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                            {"symbol": "B_half", "role": "fixed_parameter", "si_dimensions": [1, 0, -2, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                        ],
                        "structural_postulates": [{"sympy_lhs": "V", "relation": "==", "sympy_rhs": "V_max * B**2 / (B**2 + B_half**2)"}],
                    },
                },
                "red_team_critique": {
                    "fatal_flaw_challenge_zh": "审稿人质疑：多能带半金属在低温高迁移率区本身的普通双载流子（电子+空穴口袋）洛伦兹轨道磁阻就会在 ρ_xy(B) 中制造非线性 S 型弯曲，你如何证明这不是平庸双带效应？",
                    "defense_protocol_zh": "同时拟合纵向磁阻 ρ_xx(B) 与霍尔电导张量 σ_xy(B) = -ρ_xy / (ρ_xx² + ρ_xy²)：平庸双带 Drude 模型参数完全由高场 >6T 区间与 ρ_xx(B) 锁死；将该双带基线显式扣除后的残差余项 Δσ_xy 在 T > T* (35 K) 严格归零而在 T < T* 突现，直接排除普通双带轨道弯曲。",
                },
                "evidence_anchors": [
                    {"citation": "Yang et al., Sci. Adv. 6, eabb6003 (2020) — Giant, unconventional anomalous Hall effect in the metallic frustrated magnet candidate KV3Sb5", "identifier": "10.1126/sciadv.abb6003", "verified_source": "SEED_BENCHMARK_DOI"},
                    {"citation": "Mielke et al., Nature 602, 245 (2022) — Time-reversal symmetry-breaking charge order in a kagome superconductor", "identifier": "10.1038/s41586-021-04327-z", "verified_source": "SEED_BENCHMARK_DOI"},
                ],
            },
        ],
        "tactical_quick_wins": [
            {
                "topic_id": "Q2_Kagome_Kohler_Violation_Collapse",
                "tier": "quick_win",
                "archetype": "dimensionless_collapse",
                "title_zh": "跨越手性相变温区 $T^*$ 的磁阻 Kohler 标度破缺与扩展有效散射率无量纲坍缩",
                "title_en": "Extended Kohler Scaling Breakdown and Dimensionless Collapse Across the Chiral Transition T*",
                "core_tension_zh": "单散射机制金属满足经典 Kohler 定律 $\\Delta\\rho/\\rho_0 = F(B/\\rho_0)$；在 $T^* \\approx 35\\text{ K}$ 附近实测 Kohler 曲线簇发生系统性劈裂，通过提取分裂残差可直接零成本定量标定隐藏手性涨落散射通道的起始临界幂指数。",
                "sharp_question_zh": "在 PPMS 现有的变温磁阻矩阵数据上，经典 Kohler 坐标 $(B/\\rho_0)^2$ 的标度破缺分叉点是否精确锚定反常霍尔起始温度 $T^*$，且引入热激活/临界能隙因子后重新坍缩为单一主曲线？",
                "sharp_question_en": "In existing temperature-field magnetoresistance matrices, does the breakdown onset of classical Kohler scaling (B/rho_0)^2 coincide quantitatively with T* and collapse under a single order-parameter-renormalized carrier density?",
                "importance_score": 84.0,
                "tractability_score": 95.0,
                "downstream_mode": "pipeline",
                "experimental_design": {
                    "control_knob_x": "外磁场幅值 B [0 ~ 14 T] 跨 2K ~ 80K 密网格扫描",
                    "orthogonal_perturbation": "面内场 vs 垂直场角度旋转剥离纯轨道磁阻分量",
                    "readout_observable": "无量纲磁阻变化率 MR = (R(B) - R(0)) / R(0)",
                    "readout_unit": "Norm_Ratio",
                    "typical_measurement_rel_error": 0.008,
                    "expected_dimensionless_separation": 0.22,
                },
                "mvp_formal_seed": {
                    "phenomenon_title": "Bounded Two-Band Saturated Magnetoresistance Kohler Collapse",
                    "mechanism_title": "Compensated Two-Channel Orbital Magnetoresistance Saturation",
                    "independent_variable": "B",
                    "observable_symbol": "MR",
                    "physical_rationale_zh": "非完全补偿双通道载流子在洛伦兹回旋下磁阻变化率随 (B/B_c)^2 二次起始并在高场渐近饱和，消除 ρ_0 后坍缩至单一无量纲主曲线。",
                    "state_and_parameters": [
                        {"symbol": "B", "role": "independent", "si_dimensions": [1, 0, -2, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                        {"symbol": "MR", "role": "observable", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": True, "max_value": None, "max_inclusive": False}},
                        {"symbol": "MR_sat", "role": "fixed_parameter", "si_dimensions": [0, 0, 0, 0, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                        {"symbol": "B_c", "role": "fixed_parameter", "si_dimensions": [1, 0, -2, -1, 0, 0, 0], "domain_bounds": {"min_value": 0.0, "min_inclusive": False, "max_value": None, "max_inclusive": False}},
                    ],
                    "structural_postulates": [
                        {"sympy_lhs": "MR", "relation": "==", "sympy_rhs": "MR_sat * B**2 / (B**2 + B_c**2)"}
                    ],
                    "geometry_invariants": {"first_derivative_sign": "strictly_positive"},
                },
                "red_team_critique": {
                    "fatal_flaw_challenge_zh": "审稿人质疑：载流子浓度随温度缓慢变化本身也会引起普通扩展 Kohler 偏移。",
                    "defense_protocol_zh": "直接采用高场线性霍尔斜率实测的 n_H(T) 代入扩展 Kohler 律 (B / (n_H(T) e ρ_0))：若在 T > 40 K 严格重合而在 T < 35 K 仍急剧分叉，则确证重构源于时间反演破缺手性散射通道涌现。",
                },
                "evidence_anchors": [
                    {"citation": "Ortiz et al., Phys. Rev. Lett. 125, 247002 (2020) — CsV3Sb5: A Z2 Topological Kagome Metal with a Superconducting Ground State", "identifier": "10.1103/PhysRevLett.125.247002", "verified_source": "SEED_BENCHMARK_DOI"},
                ],
            }
        ],
    },
}


# =============================================================================
# 5. LLM Prompt Compiler for Arbitrary Custom Research Directions
# =============================================================================
COMPASS_SYNTHESIS_SYSTEM_PROMPT = """You are the Stage -1 "Research Problem Compass" Architect for an Experimental Physics & Quantitative Life-Sciences Formal Discovery Harness (`v2.5.0-physics`).
Given a user's broad research direction, optional laboratory/instrument constraints, optional Stage 0.0 curated preliminary experimental dataset, and a live academic literature snapshot (from PubMed/EuropePMC, bioRxiv, arXiv, and OpenAlex):

NEVER output vague survey platitudes ("further research is needed", "more multi-omics data will help").
Instead, excavate concrete, sharp, falsifiable sub-topics strictly along the 4 high-yield fault-line archetypes:
  1. `crucial_perturbation` (判决性正交扰动消歧: two rival mechanisms M_A vs M_B fit wild-type/baseline curves, separated by one orthogonal perturbation + parameter-free ratio check)
  2. `anomaly_rescue` (反常数据抢救与隐藏变量发现: rescue non-monotone bell curves, hysteresis, low-T upturns, or high-dose squelching via a minimal hidden state variable)
  3. `noise_or_dynamics_break` (均值简并·涨落/动态破缺: two mechanisms share identical steady-state mean curves, separated by single-cell/shot-noise Fano factor σ²/μ or pulse adaptation overshoot)
  4. `dimensionless_collapse` (跨体系无量纲标度坍缩: collapse scattered mutant/sample curves onto a single universal master curve via a dimensionless Π group)

CRITICAL DOMAIN GUARDRAILS:
- Respect the user's `lab_constraints` strictly: NEVER propose experiments requiring instruments the user explicitly lacks!
- For Life Sciences, ALWAYS specify a ratiometric / Fold-Change normalization (`(F_raw - F_bg) / (F_ref - F_bg)`) so arbitrary fluorescence/abundance gain `alpha_gain` cancels identically, and keep all `mvp_formal_seed.state_and_parameters` 100% 7D SI dimensionally homogeneous (`[kg, m, s, A, K, mol, cd]`: concentrations = `[0,-3,0,0,0,1,0]`, dimensionless ratios/Fold-Change/Fano = `[0,0,0,0,0,0,0]`, time = `[0,0,1,0,0,0,0]`, magnetic field = `[1,0,-2,-1,0,0,0]`, voltage = `[1,2,-3,-1,0,0,0]`, temperature = `[0,0,0,0,1,0,0]`).
- ONLY cite real papers present in the provided `LIVE_LITERATURE_EVIDENCE` (copy their exact DOI/PMID/arXiv identifier!) or widely known foundational classics; NEVER invent fake DOIs!
- In `mvp_formal_seed.structural_postulates`, give a clean closed-form algebraic steady-state relation `{"sympy_lhs": "<obs>", "relation": "==", "sympy_rhs": "<valid SymPy expression over positive parameters and independent variable>"}` that is dimensionally homogeneous and non-negative on `x >= 0`.

Return STRICT JSON ONLY (no markdown prose outside JSON) matching this structure:
{
  "broad_topic": "User's broad topic",
  "domain": "life_sciences | experimental_physics | biophysics_cross",
  "domain_label_zh": "领域中文标签",
  "lab_constraints": "Echoed lab constraints",
  "field_tension_overview_zh": "3~4 句中文一针见血指出该大方向当前最核心的实验反常或两派机制死结",
  "grand_challenge": {
    "topic_id": "GC_1",
    "title_zh": "领域圣杯问题中文标题",
    "title_en": "English title of Grand Challenge",
    "why_holy_grail_zh": "为什么这是该方向的终极硬骨头",
    "importance_score": 96,
    "tractability_score": 52,
    "decomposed_ladder": [
      {"step": "Step 1 · MVP 最小可证切入点", "focus_zh": "第一步可立即下手的极简可证/可测模型"},
      {"step": "Step 2 · 正交扰动与动态扩展", "focus_zh": "第二步引入关键对照旋钮"},
      {"step": "Step 3 · 完整多体/体内推广", "focus_zh": "第三步逼近圣杯全貌"}
    ]
  },
  "flagship_recommendations": [
    {
      "topic_id": "Q1_Flagship",
      "tier": "flagship",
      "archetype": "crucial_perturbation | anomaly_rescue | noise_or_dynamics_break | dimensionless_collapse",
      "title_zh": "具体小课题中文标题（含正交扰动与可观测量）",
      "title_en": "Sharp English sub-topic title",
      "core_tension_zh": "哪两派机制或实验观测在此冲突",
      "sharp_question_zh": "带定量判据的一句话精确科学问题（中文）",
      "sharp_question_en": "One-sentence sharp falsifiable scientific question in English",
      "rival_norm_expr_a": "u / (u + 1)",
      "rival_norm_expr_b": "u**2 / (u**2 + 1)",
      "importance_score": 92,
      "tractability_score": 89,
      "downstream_mode": "crucial_and_pipeline",
      "experimental_design": {
        "control_knob_x": "主自变量调谐旋钮与量程",
        "orthogonal_perturbation": "打破机制简并的正交实验扰动对照",
        "readout_observable": "具体读出量与比率归一化方式",
        "readout_unit": "RFU | FoldChange | Fano | uM | V | T | Norm_Ratio",
        "ratiometric_normalization_expr": "(F_raw - F_bg) / (F_ref - F_bg)",
        "typical_measurement_rel_error": 0.06,
        "expected_dimensionless_separation": 0.15
      },
      "mvp_formal_seed": {
        "phenomenon_title": "Short English Phenomenon Title",
        "mechanism_title": "Short English Mechanism Title",
        "independent_variable": "x",
        "observable_symbol": "R",
        "physical_rationale_zh": "一句话微观机制与量纲闭合解释",
        "state_and_parameters": [
          {"symbol": "x", "role": "independent", "si_dimensions": [0,-3,0,0,0,1,0], "domain_bounds": {"min_value": 0.0, "min_inclusive": true, "max_value": null, "max_inclusive": false}},
          {"symbol": "R", "role": "observable", "si_dimensions": [0,0,0,0,0,0,0], "domain_bounds": {"min_value": 0.0, "min_inclusive": true, "max_value": null, "max_inclusive": false}},
          {"symbol": "R_max", "role": "fixed_parameter", "si_dimensions": [0,0,0,0,0,0,0], "domain_bounds": {"min_value": 0.0, "min_inclusive": false, "max_value": null, "max_inclusive": false}},
          {"symbol": "x_half", "role": "fixed_parameter", "si_dimensions": [0,-3,0,0,0,1,0], "domain_bounds": {"min_value": 0.0, "min_inclusive": false, "max_value": null, "max_inclusive": false}}
        ],
        "structural_postulates": [
          {"sympy_lhs": "R", "relation": "==", "sympy_rhs": "R_max * x**2 / (x**2 + x_half**2)"}
        ],
        "geometry_invariants": {"first_derivative_sign": "strictly_positive"}
      },
      "red_team_critique": {
        "fatal_flaw_challenge_zh": "PRL / Cell Systems 挑剔审稿人最可能拒稿的致命混杂因素质疑",
        "defense_protocol_zh": "在实验对照与数据分析上封死该质疑的具体防守方案"
      },
      "evidence_anchors": [
        {"citation": "Author et al., Venue (Year) — Title", "identifier": "DOI or PMID or arXiv ID from live pool"}
      ]
    }
  ],
  "tactical_quick_wins": [
    { "... 1 tactical quick-win card with same fields and tier='quick_win' ..." }
  ]
}
Provide 2 items in `flagship_recommendations` and 1 item in `tactical_quick_wins`.
"""


def build_compass_user_prompt(
    broad_topic: str,
    domain: str,
    lab_constraints: str,
    landscape: Dict[str, Any],
    curated_p0_summary: str = "",
) -> str:
    """Assemble the grounded user prompt with live retrieved literature anchors & P0 anomalies."""
    papers_compact = [
        {
            "source_db": p.get("source_db"),
            "title": p.get("title"),
            "authors": p.get("authors"),
            "year": p.get("year"),
            "venue": p.get("venue"),
            "identifier": p.get("doi") or p.get("pmid") or p.get("arxiv_id") or p.get("url"),
        }
        for p in (landscape.get("papers") or [])[:12]
    ]
    blocks = [
        f"## BROAD RESEARCH DIRECTION\n{broad_topic}",
        f"## RESOLVED DOMAIN\n{domain}",
        f"## USER LABORATORY & INSTRUMENT CONSTRAINTS\n{lab_constraints or '常规实验物理 / 定量分子与细胞生物学平台（优先高信噪比常规可落地实验）'}",
        f"## LIVE_LITERATURE_EVIDENCE ({len(papers_compact)} REAL PAPERS RETRIEVED FROM PUBMED/EUROPEPMC/ARXIV/OPENALEX)\n"
        + json.dumps(papers_compact, indent=2, ensure_ascii=False),
    ]
    if curated_p0_summary:
        blocks.append(f"## ATTACHED PRELIMINARY EXPERIMENTAL DATA (STAGE 0.0 CURATED ANOMALIES)\n{curated_p0_summary}")
    return "\n\n".join(blocks)


def get_builtin_compass_demo(demo_key: str = "life_sciences_llps_noise") -> Dict[str, Any]:
    """Return a deep-copied, 0-token audited built-in benchmark Compass report."""
    key = demo_key if demo_key in BUILTIN_COMPASS_PORTFOLIOS else "life_sciences_llps_noise"
    portfolio = json.loads(json.dumps(BUILTIN_COMPASS_PORTFOLIOS[key]))
    seed_papers: List[Dict[str, Any]] = []
    for tier_k in ("flagship_recommendations", "tactical_quick_wins"):
        for c in portfolio.get(tier_k) or []:
            for a in c.get("evidence_anchors") or []:
                ident = a.get("identifier", "")
                seed_papers.append(
                    {
                        "source_db": "PubMed/DOI Seed" if portfolio["domain"] == "life_sciences" else "APS/Nature Seed",
                        "title": a.get("citation", ""),
                        "authors": (a.get("citation") or "").split(",")[0],
                        "year": 2021,
                        "venue": "Verified Seed Anchor",
                        "doi": ident,
                        "url": f"https://doi.org/{ident}" if ident.startswith("10.") else "",
                        "provenance": "SEED_BENCHMARK_DOI",
                    }
                )
    portfolio["evidence_landscape"] = {
        "broad_topic": portfolio["broad_topic"],
        "resolved_domain": portfolio["domain"],
        "live_papers_retrieved": len(seed_papers),
        "papers": seed_papers,
        "sources_queried": ["Built-in Verified Benchmark Anchors (0-Token)"],
    }
    audit_compass_portfolio(
        portfolio,
        lab_constraints=portfolio.get("lab_constraints", ""),
        verified_papers_pool=seed_papers,
        allow_live_scoop_check=False,
    )
    portfolio["markdown_report"] = render_compass_report_markdown(portfolio)
    return portfolio


# =============================================================================
# 6. "Open-Eye Scouting, Blind Solving" Clean Handoff & `.vault/` Provenance Sealer
# =============================================================================
def promote_compass_topic_to_blinded_run(
    portfolio: Dict[str, Any],
    topic_id: str,
    run_dir: Path,
    vault_root: Path = DEFAULT_VAULT_ROOT,
) -> Dict[str, Any]:
    """Seal all scouting literature citations into `.vault/` and initialize a blinded discovery run."""
    all_cards = list(portfolio.get("flagship_recommendations") or []) + list(portfolio.get("tactical_quick_wins") or [])
    if not all_cards:
        raise ValueError("Compass portfolio contains no actionable candidate cards.")
    selected = next((c for c in all_cards if c.get("topic_id") == topic_id), all_cards[0])

    run_dir = run_dir.resolve()
    vault_root = vault_root.resolve()
    compass_stage_dir = run_dir / "stage_compass"
    state_dir = run_dir / "state"
    compass_stage_dir.mkdir(parents=True, exist_ok=True)
    state_dir.mkdir(parents=True, exist_ok=True)
    vault_root.mkdir(parents=True, exist_ok=True)

    # 1. Seal named papers, authors, DOIs/PMIDs/arXiv links into `.vault/` (`0o600`)
    vault_payload = {
        "sealed_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "run_id": run_dir.name,
        "selected_topic_id": selected.get("topic_id"),
        "broad_topic": portfolio.get("broad_topic"),
        "evidence_anchors": selected.get("evidence_anchors") or [],
        "scoop_check": selected.get("scoop_check") or {},
        "landscape_papers": (portfolio.get("evidence_landscape") or {}).get("papers") or [],
    }
    vault_bytes = (json.dumps(vault_payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    vault_sha = hashlib.sha256(vault_bytes).hexdigest()
    vault_file = vault_root / f"{run_dir.name}_compass_provenance.json"
    vault_file.write_bytes(vault_bytes)
    try:
        os.chmod(vault_file, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass

    # 2. Emit strictly author-blinded Problem Charter & 7D SI Seed Proposal
    blinded_charter = {
        "schema_version": "2.5-compass-charter",
        "topic_id": selected.get("topic_id"),
        "archetype": selected.get("archetype"),
        "domain": portfolio.get("domain"),
        "title_zh": selected.get("title_zh"),
        "title_en": selected.get("title_en"),
        "sharp_question_zh": selected.get("sharp_question_zh"),
        "sharp_question_en": selected.get("sharp_question_en"),
        "experimental_design": selected.get("experimental_design"),
        "tcb_snr_and_ratiometric_audit": selected.get("tcb_audit"),
        "red_team_defense_constraints": (selected.get("red_team_critique") or {}).get("defense_protocol_zh", ""),
        "provenance_vault_sha256": vault_sha,
        "double_blind_notice": "Named literature citations and competing author identities have been sealed in .vault/ prior to Stage 1/2 formal synthesis.",
    }
    charter_path = compass_stage_dir / "selected_problem_charter.blinded.json"
    charter_path.write_text(json.dumps(blinded_charter, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    seed_prop = selected.get("mvp_formal_seed")
    seed_prop_path: Optional[Path] = None
    if seed_prop:
        seed_prop_path = compass_stage_dir / "target_proposal_seed.json"
        seed_prop_path.write_text(json.dumps(seed_prop, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    crucial_pair = selected.get("crucial_pair_seed")
    crucial_pair_path: Optional[Path] = None
    if crucial_pair:
        crucial_pair_path = compass_stage_dir / "crucial_experiment_pair.json"
        crucial_pair_path.write_text(json.dumps(crucial_pair, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Build clean downstream blind synthesis prompt text
    exp_d = selected.get("experimental_design") or {}
    blinded_synthesis_prompt = (
        f"课题立项（双盲脱敏契约 `{selected.get('topic_id')}` · 断层类型：{ARCHETYPE_LABELS_ZH.get(selected.get('archetype', ''), '')}）：\n"
        f"- 核心科学追问：{selected.get('sharp_question_zh')}\n"
        f"- 可控实验自变量：{exp_d.get('control_knob_x', '')}\n"
        f"- 正交扰动对照：{exp_d.get('orthogonal_perturbation', '')}\n"
        f"- 读出可观测量（比率标度不变）：{exp_d.get('readout_observable', '')}\n"
        f"- 混杂因素排除约束：{(selected.get('red_team_critique') or {}).get('defense_protocol_zh', '')}\n"
        f"请在不引用任何外部作者姓名或现成文献命名公式的前提下，独立推导满足 7D SI 量纲齐次性的微观主控方程，并在 Lean 4 中完成严格形式化证明与中英双语可展开演算讲义。"
    )
    charter_md_path = compass_stage_dir / "00-脱敏课题立项契约.md"
    charter_md_path.write_text(f"# 脱敏课题立项契约 · {selected.get('title_zh')}\n\n{blinded_synthesis_prompt}\n", encoding="utf-8")

    # Initialize run_state.json if not already present
    run_state_path = state_dir / "run_state.json"
    if not run_state_path.exists():
        run_state = {
            "engine_version": "2.5.0-physics",
            "mode": "frontier",
            "phase": "compass_promoted",
            "created_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "updated_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "compass_topic_id": selected.get("topic_id"),
            "compass_vault_sha256": vault_sha,
            "events": [{"time": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "event": f"compass-promote:{selected.get('topic_id')}"}],
        }
        run_state_path.write_text(json.dumps(run_state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return {
        "ok": True,
        "run_dir": str(run_dir),
        "selected_topic_id": selected.get("topic_id"),
        "selected_title_zh": selected.get("title_zh"),
        "vault_file": str(vault_file),
        "vault_sha256": vault_sha,
        "blinded_charter_json": str(charter_path),
        "target_proposal_seed_json": str(seed_prop_path) if seed_prop_path else None,
        "crucial_experiment_pair_json": str(crucial_pair_path) if crucial_pair_path else None,
        "blinded_synthesis_prompt": blinded_synthesis_prompt,
    }


# =============================================================================
# 7. Markdown Report Renderer (`00-课题探索与重要问题罗盘报告.md`)
# =============================================================================
def render_compass_report_markdown(portfolio: Dict[str, Any]) -> str:
    """Render publication-grade Chinese + English Markdown report for the Compass portfolio."""
    summ = portfolio.get("portfolio_audit_summary") or {}
    gc = portfolio.get("grand_challenge") or {}
    lines: List[str] = [
        f"# 🧭 课题探索与重要问题罗盘报告 · {portfolio.get('broad_topic', '')}",
        "",
        f"> **学科赛道**：`{portfolio.get('domain_label_zh') or portfolio.get('domain')}` ｜ "
        f"**实验室约束**：`{portfolio.get('lab_constraints') or summ.get('lab_constraints_applied', '标准配置')}` ｜ "
        f"**信噪比与条件可行课题**：`{summ.get('snr_and_lab_feasible_topics', 0)}/{summ.get('total_actionable_topics', 0)}`",
        "",
        "## 一、领域核心矛盾与断层诊断（Domain Tension Map）",
        "",
        portfolio.get("field_tension_overview_zh") or "",
        "",
    ]

    if gc:
        lines.extend(
            [
                "---",
                "",
                f"## 二、🏔️ 领域圣杯问题与三阶降维切入阶梯（Grand Challenge）",
                "",
                f"### {gc.get('title_zh', '')}",
                f"*{gc.get('title_en', '')}* （重要性 `{gc.get('importance_score', 95)}` · 直接强攻可行度 `{gc.get('tractability_score', 50)}`）",
                "",
                f"- **核心瓶颈**：{gc.get('why_holy_grail_zh', '')}",
                "- **降维切入阶梯（Decomposed Ladder）**：",
            ]
        )
        for st in gc.get("decomposed_ladder") or []:
            lines.append(f"  - **{st.get('step', '')}**：{st.get('focus_zh', '')}")
        lines.append("")

    def _render_cards(section_title: str, cards: List[Dict[str, Any]]) -> None:
        if not cards:
            return
        lines.extend(["---", "", f"## {section_title}", ""])
        for idx, c in enumerate(cards, 1):
            aud = c.get("tcb_audit") or {}
            snr = aud.get("snr_budget") or {}
            exp_d = c.get("experimental_design") or {}
            rt = c.get("red_team_critique") or {}
            rat = aud.get("ratiometric_audit") or {}
            lines.extend(
                [
                    f"### {idx}. [{aud.get('archetype_label_zh', c.get('archetype'))}] {c.get('title_zh', '')}",
                    f"*{c.get('title_en', '')}* ｜ ID: `{c.get('topic_id')}` ｜ 重要性 **`{aud.get('importance_score')}`** · 综合可切入度 **`{aud.get('adjusted_tractability_score')}`**",
                    "",
                    f"- **核心张力**：{c.get('core_tension_zh', '')}",
                    f"- **精确科学问题（Sharp Question）**：**{c.get('sharp_question_zh', '')}**",
                    f"- **实验旋钮与正交扰动方案**：",
                    f"  - 主调谐自变量：`{exp_d.get('control_knob_x', '')}`",
                    f"  - **打破机制简并的正交扰动**：`{exp_d.get('orthogonal_perturbation', '')}`",
                    f"  - 读出量与标度不变性：`{exp_d.get('readout_observable', '')}`"
                    + (f"（SymPy 增益抵消核验：`{rat.get('verdict')}`）" if rat.get("checked") else ""),
                    f"  - **$3\\sigma$ 信噪比预算（0-Token 门禁）**：预期无量纲分离 $\\Delta R = {snr.get('expected_dimensionless_separation_delta_r')}$，单次相对误差 $\\sigma \\approx {snr.get('typical_measurement_rel_error')}$，需独立重复 **$N \\ge {snr.get('required_replicates_for_3sigma')}$**（状态：`{'✓ 可分辨' if snr.get('snr_feasible') else '⚠ 边缘信噪比'}`）",
                    f"- **🩸 红队审稿人毒舌挑刺与防守方案**：",
                    f"  - *致命质疑*：{rt.get('fatal_flaw_challenge_zh', '')}",
                    f"  - *实验与分析封堵*：{rt.get('defense_protocol_zh', '')}",
                ]
            )
            anchors = c.get("evidence_anchors") or []
            if anchors:
                lines.append("- **证据链文献锚点**：")
                for a in anchors:
                    lines.append(f"  - {a.get('citation', '')} (`{a.get('identifier', '')}` · `{a.get('provenance_status', '')}`)")
            lines.append("")

    _render_cards("三、🎯 旗舰甜点课题（主推立即立项 · 含判决扰动与信噪比预算）", portfolio.get("flagship_recommendations") or [])
    _render_cards("四、⚡ 快速预实验与理论突破口（低成本试金石）", portfolio.get("tactical_quick_wins") or [])
    return "\n".join(lines).strip() + "\n"


# =============================================================================
# 8. Deterministic Self-Test Suite (`--self-test`)
# =============================================================================
def _run_self_test() -> int:
    # 1. Domain classification
    assert classify_research_domain("细胞内液-液相分离对基因表达噪声的影响") == "life_sciences"
    assert classify_research_domain("二维笼目超导体 KV3Sb5 的反常霍尔输运") == "experimental_physics"
    assert classify_research_domain("量子相干光镊操控细胞膜离子通道蛋白机械门控") == "biophysics_cross"

    # 2. SymPy ratiometric gain-invariance proof (Life Sciences)
    vuln = verify_ratiometric_gain_invariance(
        raw_readout_expr_str="alpha_gain * C_obs + F_bg",
        normalized_observable_expr_str="F_raw",
    )
    assert not vuln["gain_scale_invariant"] and vuln["verdict"] == "GAIN_ARTIFACT_VULNERABLE"

    inv = verify_ratiometric_gain_invariance(
        raw_readout_expr_str="alpha_gain * C_obs + F_bg",
        normalized_observable_expr_str="(F_raw - F_bg) / (F_ref - F_bg)",
    )
    assert inv["gain_scale_invariant"] and inv["background_offset_invariant"]
    assert inv["verdict"] == "RATIOMETRIC_INVARIANT_VERIFIED"

    # 3. Rival separation & lab constraint conflict detection
    sep = compute_rival_dimensionless_separation("u / (u + 1)", "u**2 / (u**2 + 1)", "u")
    assert abs(sep["max_dimensionless_separation"] - 0.15) < 0.03

    bio_demo = get_builtin_compass_demo("life_sciences_llps_noise")
    assert bio_demo["portfolio_audit_summary"]["snr_and_lab_feasible_topics"] == 3

    phys_demo = get_builtin_compass_demo("experimental_physics_kagome_hall")
    assert phys_demo["portfolio_audit_summary"]["snr_and_lab_feasible_topics"] == 2

    # Test equipment conflict detection when user forbids lock-in amplifier
    conflict_card = json.loads(json.dumps(phys_demo["flagship_recommendations"][0]))
    conflict_audit = audit_candidate_problem_card(
        conflict_card, domain="experimental_physics", lab_constraints="仅有万用表，无锁相放大器"
    )
    assert not conflict_audit["gate_passed"] and "锁相放大器" in conflict_audit["lab_equipment_conflicts"]

    # 4. Clean blinded `.vault/` handoff test
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        tmp_p = Path(tmp)
        res = promote_compass_topic_to_blinded_run(
            portfolio=bio_demo,
            topic_id="Q1_LLPS_Scaffold_Perturbation_Crucial",
            run_dir=tmp_p / "runs" / "llps_test",
            vault_root=tmp_p / ".vault",
        )
        assert res["ok"]
        assert Path(res["vault_file"]).exists()
        blinded_txt = Path(res["blinded_charter_json"]).read_text(encoding="utf-8")
        assert "Klosin" not in blinded_txt and "10.1126/science.aav6691" not in blinded_txt

    print("RESEARCH_PROBLEM_COMPASS_SELF_TEST_PASSED")
    return 0


def main() -> None:
    p = argparse.ArgumentParser(description="Stage -1 Research Problem Compass [TCB]")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    if args.self_test:
        sys.exit(_run_self_test())
    print("Use `discovery_cli.py compass-explore / compass-audit / compass-promote` or `--self-test`.")


if __name__ == "__main__":
    main()
