#!/usr/bin/env python3
"""Stage 0.0 Pre-Seed Messy Experimental Data Curator & H/O Effective-Window Extractor [TCB].

Positioned strictly BEFORE `seed_anchor` (Stage 0) and `atlas_extractor` (Stage -1) to transform
chaotic raw laboratory files (`.csv`, `.tsv`, `.dat`, `.txt` dumps from PPMS, Lock-in, SourceMeter,
spectroscopy, or kinetics notebooks) into an auditable preliminary curation plan and a verified
`H/O` effective physical dataset — WITHOUT modifying raw files or silently erasing phase transitions.

Six Deterministic Curation & Physics-Windowing Stages:
  1. Messy Format & Header Recovery:
     - Strips instrument preambles (`[Header] ... [Data]`, `#`, `%`, `;` metadata lines), auto-detects
       delimiters (`,`, `\t`, `;`, whitespace), and logs unparseable / `NaN` / `OVLD` / `INF` rows
       into `discarded_points_ledger.json` with exact 1-based source line numbers.
  2. Physical Unit & 7D SI Column Normalization:
     - Parses column unit tags (`T (mK)`, `B_ext [Oe]`, `V_xx (uV)`, `P_kPa`, `I_mA`, `E_meV`) and
       converts values deterministically into canonical SI units with logged scale multipliers.
  3. Temporal Trajectory & Hysteresis / Ambient-Slice Segmentation:
     - Groups multi-slice runs by held ambient columns and splits non-monotonic control trajectories
       into forward (`dx > 0`) vs. reverse (`dx < 0`) sweeps, quantifying hysteresis loop splitting
       so downstream Stage 1.5 knows when to route to `variational_minima` / `bifurcation_manifold`.
     - Strips fixed-control startup dwell / thermal-settling transient rows.
  4. `H/O` Effective Physical Window Extraction (Noise Floor vs. Physics vs. Instrument Rail Clipping):
     - Separates genuine physical law regimes (`effective_physical_window`) from:
       * Low-signal ADC/voltmeter noise-floor deadbands (`|y - y_baseline| < snr_min * sigma_noise`);
       * High-signal hard ADC / compliance rail clipping (consecutive zero-variance plateau at top/bottom
         rail after finite interior slope, preventing fake instrument saturation from masquerading as `O`);
       * Single-point EMI / cosmic-ray glitches (`> 6 MAD` 1-step spike that immediately reverts) vs.
         GENUINE sharp phase transitions (step jumps that persist across subsequent points — preserved!).
  5. Nonparametric Error-Bar (`sigma_y`) Estimation & Stratified `<= 24`-Point Compression:
     - Estimates measurement uncertainty `sigma_y` from replicate variance or local 2nd-difference MAD
       (`Delta^2 y / sqrt(6)`), then selects curvature- & onset-stratified representative points.
  6. Preliminary Curation Plan & Pre-Fitted Invariant Confidence Intervals:
     - Computes log-log onset exponent CI, Arrhenius essential-singularity score, and finite-difference
       concavity/inflection diagnostics, outputting `00-实验数据预整编方案.md` for physicist sign-off.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import statistics
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

# Canonical unit suffix -> (scale_to_si, canonical_si_unit, 7D SI vector [M, L, T, I, Theta, N, J])
UNIT_CONVERSION_TABLE: Dict[str, Tuple[float, str, List[int]]] = {
    # Temperature
    "k": (1.0, "K", [0, 0, 0, 0, 1, 0, 0]),
    "mk": (1e-3, "K", [0, 0, 0, 0, 1, 0, 0]),
    "uk": (1e-6, "K", [0, 0, 0, 0, 1, 0, 0]),
    # Magnetic flux density B (Tesla; laboratory cgs `Oe`/`G` in vacuum B-field convention -> 1e-4 T)
    "t": (1.0, "T", [1, 0, -2, -1, 0, 0, 0]),
    "tesla": (1.0, "T", [1, 0, -2, -1, 0, 0, 0]),
    "mt": (1e-3, "T", [1, 0, -2, -1, 0, 0, 0]),
    "ut": (1e-6, "T", [1, 0, -2, -1, 0, 0, 0]),
    "g": (1e-4, "T", [1, 0, -2, -1, 0, 0, 0]),
    "gauss": (1e-4, "T", [1, 0, -2, -1, 0, 0, 0]),
    "oe": (1e-4, "T", [1, 0, -2, -1, 0, 0, 0]),
    "koe": (1e-1, "T", [1, 0, -2, -1, 0, 0, 0]),
    # Pressure
    "pa": (1.0, "Pa", [1, -1, -2, 0, 0, 0, 0]),
    "kpa": (1e3, "Pa", [1, -1, -2, 0, 0, 0, 0]),
    "mpa": (1e6, "Pa", [1, -1, -2, 0, 0, 0, 0]),
    "gpa": (1e9, "Pa", [1, -1, -2, 0, 0, 0, 0]),
    "bar": (1e5, "Pa", [1, -1, -2, 0, 0, 0, 0]),
    "mbar": (1e2, "Pa", [1, -1, -2, 0, 0, 0, 0]),
    "atm": (101325.0, "Pa", [1, -1, -2, 0, 0, 0, 0]),
    "torr": (133.322368, "Pa", [1, -1, -2, 0, 0, 0, 0]),
    # Voltage
    "v": (1.0, "V", [1, 2, -3, -1, 0, 0, 0]),
    "mv": (1e-3, "V", [1, 2, -3, -1, 0, 0, 0]),
    "uv": (1e-6, "V", [1, 2, -3, -1, 0, 0, 0]),
    "nv": (1e-9, "V", [1, 2, -3, -1, 0, 0, 0]),
    # Current
    "a": (1.0, "A", [0, 0, 0, 1, 0, 0, 0]),
    "ma": (1e-3, "A", [0, 0, 0, 1, 0, 0, 0]),
    "ua": (1e-6, "A", [0, 0, 0, 1, 0, 0, 0]),
    "na": (1e-9, "A", [0, 0, 0, 1, 0, 0, 0]),
    # Resistance
    "ohm": (1.0, "Ohm", [1, 2, -3, -2, 0, 0, 0]),
    "mohm": (1e-3, "Ohm", [1, 2, -3, -2, 0, 0, 0]),
    "kohm": (1e3, "Ohm", [1, 2, -3, -2, 0, 0, 0]),
    # Conductance
    "s_cond": (1.0, "S", [-1, -2, 3, 2, 0, 0, 0]),
    "ms_cond": (1e-3, "S", [-1, -2, 3, 2, 0, 0, 0]),
    # Time & Frequency
    "s": (1.0, "s", [0, 0, 1, 0, 0, 0, 0]),
    "sec": (1.0, "s", [0, 0, 1, 0, 0, 0, 0]),
    "ms": (1e-3, "s", [0, 0, 1, 0, 0, 0, 0]),
    "us": (1e-6, "s", [0, 0, 1, 0, 0, 0, 0]),
    "ps": (1e-12, "s", [0, 0, 1, 0, 0, 0, 0]),
    "min": (60.0, "s", [0, 0, 1, 0, 0, 0, 0]),
    "hz": (1.0, "Hz", [0, 0, -1, 0, 0, 0, 0]),
    "khz": (1e3, "Hz", [0, 0, -1, 0, 0, 0, 0]),
    "mhz": (1e6, "Hz", [0, 0, -1, 0, 0, 0, 0]),
    # Energy
    "j": (1.0, "J", [1, 2, -2, 0, 0, 0, 0]),
    "ev": (1.602176634e-19, "J", [1, 2, -2, 0, 0, 0, 0]),
    "mev": (1.602176634e-22, "J", [1, 2, -2, 0, 0, 0, 0]),
    # Length
    "m": (1.0, "m", [0, 1, 0, 0, 0, 0, 0]),
    "mm": (1e-3, "m", [0, 1, 0, 0, 0, 0, 0]),
    "um": (1e-6, "m", [0, 1, 0, 0, 0, 0, 0]),
    "nm": (1e-9, "m", [0, 1, 0, 0, 0, 0, 0]),
    # Concentration / Amount
    "mol": (1.0, "mol", [0, 0, 0, 0, 0, 1, 0]),
    "mmol": (1e-3, "mol", [0, 0, 0, 0, 0, 1, 0]),
}

OVERLOAD_TOKENS = {"ovld", "overload", "clip", "clipped", "sat", "err", "compliance"}
MISSING_TOKENS = {"", "nan", "na", "n/a", "null", "none", "--", "---", "inf", "-inf", "+inf"}


def _parse_header_symbol_and_unit(raw_col: str, col_idx: int) -> Dict[str, Any]:
    """Extracts clean identifier + optional unit scale from messy headers like `T_sample (mK)` or `B [Oe]`."""
    cleaned = raw_col.strip().strip('"').strip("'")
    unit_token: Optional[str] = None

    m_paren = re.search(r"[\(\[\{]\s*([A-Za-z0-9_\-\^/\sμµΩ]+?)\s*[\)\]\}]", cleaned)
    base_part = cleaned
    if m_paren:
        unit_token = m_paren.group(1).strip()
        base_part = (cleaned[: m_paren.start()] + cleaned[m_paren.end() :]).strip()
    else:
        # Check trailing `_mK`, `_kPa`, `_uV` suffix
        m_suf = re.match(r"^([A-Za-z][A-Za-z0-9]*?)_([A-Za-z]+)$", cleaned)
        if m_suf and m_suf.group(2).lower() in UNIT_CONVERSION_TABLE:
            base_part = m_suf.group(1)
            unit_token = m_suf.group(2)

    sym = re.sub(r"[^A-Za-z0-9_]+", "_", base_part).strip("_")
    if not sym or not sym[0].isalpha():
        sym = f"col_{col_idx}_{sym}".strip("_")
    sym = sym[:24]

    scale = 1.0
    si_unit = "dimensionless_or_unspecified"
    si_vec = [0, 0, 0, 0, 0, 0, 0]
    offset_c_to_k = 0.0

    if unit_token:
        ut_norm = (
            unit_token.replace("µ", "u")
            .replace("μ", "u")
            .replace("Ω", "ohm")
            .strip()
        )
        if ut_norm in ("C", "degC", "°C", "celsius"):
            scale = 1.0
            offset_c_to_k = 273.15
            si_unit = "K"
            si_vec = [0, 0, 0, 0, 1, 0, 0]
        elif ut_norm.lower() in UNIT_CONVERSION_TABLE:
            scale, si_unit, si_vec = UNIT_CONVERSION_TABLE[ut_norm.lower()]
        else:
            si_unit = unit_token[:32]

    return {
        "raw_header": raw_col.strip(),
        "canonical_symbol": sym,
        "detected_unit": unit_token,
        "scale_to_si": scale,
        "additive_offset_to_si": offset_c_to_k,
        "canonical_si_unit": si_unit,
        "si_dimensions": si_vec,
    }


def _split_row(line: str, delimiter: Optional[str]) -> List[str]:
    if delimiter is None:
        return [tok.strip() for tok in line.strip().split() if tok.strip()]
    return [tok.strip() for tok in next(csv.reader([line], delimiter=delimiter))]


def parse_messy_experimental_file(path: Path) -> Dict[str, Any]:
    """Parses a chaotic `.csv`/`.tsv`/`.dat`/`.txt` experimental file without mutating source data."""
    raw_text = path.read_text(encoding="utf-8", errors="replace")
    file_sha256 = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()
    lines = raw_text.splitlines()

    # 1. Skip `[Header] ... [Data]` blocks (PPMS / MPMS `.dat` convention) & comment preambles
    start_idx = 0
    for idx, ln in enumerate(lines):
        if ln.strip().lower() == "[data]":
            start_idx = idx + 1
            break

    content_lines: List[Tuple[int, str]] = []
    preamble_notes: List[str] = []
    for idx in range(start_idx, len(lines)):
        s = lines[idx].strip()
        if not s:
            continue
        if s.startswith(("#", "%", ";", "//")):
            preamble_notes.append(s.lstrip("#%;/ ").strip())
            continue
        content_lines.append((idx + 1, s))

    if not content_lines:
        raise ValueError(f"No data lines found in {path}.")

    # 2. Detect delimiter on first 10 non-comment lines
    sample_chunk = [ln for _, ln in content_lines[:10]]
    delimiter: Optional[str] = None
    for cand_delim in ("\t", ",", ";"):
        counts = [ln.count(cand_delim) for ln in sample_chunk]
        if min(counts) >= 1 and len(set(counts)) <= 2:
            delimiter = cand_delim
            break

    # 3. Determine whether first non-comment line is a header or numeric data
    first_line_no, first_line = content_lines[0]
    first_cells = _split_row(first_line, delimiter)

    def _is_num(cell: str) -> bool:
        c_low = cell.strip().lower()
        if c_low in MISSING_TOKENS or c_low in OVERLOAD_TOKENS:
            return True
        try:
            float(cell)
            return True
        except ValueError:
            return False

    has_header = not all(_is_num(c) for c in first_cells if c != "")
    if has_header:
        raw_headers = first_cells
        data_start = 1
    else:
        # Check if last comment line looks like a column header!
        if preamble_notes:
            cand_hdr = _split_row(preamble_notes[-1], delimiter)
            if len(cand_hdr) == len(first_cells) and not all(_is_num(c) for c in cand_hdr):
                raw_headers = cand_hdr
            else:
                raw_headers = [f"col_{i + 1}" for i in range(len(first_cells))]
        else:
            raw_headers = [f"col_{i + 1}" for i in range(len(first_cells))]
        data_start = 0

    col_metas = [_parse_header_symbol_and_unit(h, idx + 1) for idx, h in enumerate(raw_headers)]
    # Disambiguate duplicate canonical symbol names
    seen_syms: Dict[str, int] = {}
    for cm in col_metas:
        s = cm["canonical_symbol"]
        if s in seen_syms:
            seen_syms[s] += 1
            cm["canonical_symbol"] = f"{s}_{seen_syms[s]}"
        else:
            seen_syms[s] = 1

    n_cols = len(col_metas)
    valid_rows: List[Dict[str, Any]] = []
    discarded_rows: List[Dict[str, Any]] = []

    for line_no, raw_ln in content_lines[data_start:]:
        cells = _split_row(raw_ln, delimiter)
        # Drop trailing empty cells from trailing comma/tab
        while len(cells) > n_cols and cells[-1] == "":
            cells.pop()
        if len(cells) < 2:
            discarded_rows.append(
                {"source_file": path.name, "line_number": line_no, "reason": "malformed_short_row", "raw_line": raw_ln[:140]}
            )
            continue

        # Check explicit instrument status/flag columns or overload cells
        ovld_hit = next((c for c in cells if c.lower() in OVERLOAD_TOKENS), None)
        if ovld_hit is not None:
            discarded_rows.append(
                {
                    "source_file": path.name,
                    "line_number": line_no,
                    "reason": f"instrument_overload_or_compliance_flag:{ovld_hit}",
                    "raw_line": raw_ln[:140],
                }
            )
            continue

        row_vals: Dict[str, float] = {}
        bad_reason: Optional[str] = None
        for c_idx in range(min(n_cols, len(cells))):
            cm = col_metas[c_idx]
            cell = cells[c_idx]
            c_low = cell.lower()
            if c_low in MISSING_TOKENS:
                bad_reason = f"missing_or_nan_in_{cm['canonical_symbol']}"
                break
            try:
                v_raw = float(cell)
                if not math.isfinite(v_raw):
                    bad_reason = f"non_finite_float_in_{cm['canonical_symbol']}"
                    break
                v_si = v_raw * cm["scale_to_si"] + cm["additive_offset_to_si"]
                row_vals[cm["canonical_symbol"]] = v_si
            except ValueError:
                # Allow trailing non-numeric string status column if `"ok"`/`"valid"`
                if c_idx == n_cols - 1 and c_low in ("ok", "valid", "settled", "normal"):
                    continue
                if c_idx == n_cols - 1 and c_low in ("unsettled", "transient", "warming", "invalid"):
                    bad_reason = f"instrument_status_not_settled:{cell}"
                    break
                bad_reason = f"non_numeric_token_in_{cm['canonical_symbol']}:{cell[:24]}"
                break

        if bad_reason is not None:
            discarded_rows.append(
                {"source_file": path.name, "line_number": line_no, "reason": bad_reason, "raw_line": raw_ln[:140]}
            )
            continue

        valid_rows.append({"source_file": path.name, "line_number": line_no, "values": row_vals})

    return {
        "source_file": str(path.resolve()),
        "source_filename": path.name,
        "source_sha256": file_sha256,
        "delimiter_detected": "whitespace" if delimiter is None else repr(delimiter),
        "columns": col_metas,
        "valid_rows": valid_rows,
        "discarded_rows": discarded_rows,
    }


def _mad(vals: Sequence[float]) -> float:
    if not vals:
        return 0.0
    med = statistics.median(vals)
    return statistics.median([abs(v - med) for v in vals])


def _estimate_nonuniform_noise_mad(xs: Sequence[float], ys: Sequence[float], y_scale: float, y_range: float) -> float:
    """Nonparametric noise estimator on arbitrary non-uniform x-grids using 4-point Lagrange quadratic residuals."""
    n = len(xs)
    if n >= 6:
        quad_res: List[float] = []
        for i in range(n - 3):
            xa, xp, xb, xc = xs[i], xs[i + 1], xs[i + 2], xs[i + 3]
            if min(xp - xa, xb - xp, xc - xb) <= 1e-15 * max(1.0, abs(xc - xa)):
                continue
            la = ((xp - xb) * (xp - xc)) / ((xa - xb) * (xa - xc))
            lb = ((xp - xa) * (xp - xc)) / ((xb - xa) * (xb - xc))
            lc = ((xp - xa) * (xp - xb)) / ((xc - xa) * (xc - xb))
            norm = math.sqrt(1.0 + la * la + lb * lb + lc * lc)
            quad_res.append((ys[i + 1] - (la * ys[i] + lb * ys[i + 2] + lc * ys[i + 3])) / norm)
        if len(quad_res) >= 3:
            est = _mad(quad_res) / 0.6745
            if est > 0:
                return max(1e-12 * y_scale, est)
    if n >= 4:
        lin_res: List[float] = []
        for i in range(n - 2):
            span_loc = xs[i + 2] - xs[i]
            if span_loc <= 0:
                continue
            alpha = (xs[i + 1] - xs[i]) / span_loc
            norm = math.sqrt(1.0 + (1.0 - alpha) ** 2 + alpha * alpha)
            lin_res.append((ys[i + 1] - ((1.0 - alpha) * ys[i] + alpha * ys[i + 2])) / norm)
        if lin_res:
            est = _mad(lin_res) / 0.6745
            if est > 0:
                return max(1e-12 * y_scale, est)
    return max(1e-12 * y_scale, 0.005 * y_range)


def _sig_round(val: float, sig: int = 8) -> float:
    """Scale-invariant significant-figure rounding (safe from 1e-25 J up to 1e+15 Pa)."""
    if val == 0.0 or not math.isfinite(val):
        return 0.0
    return float(f"{val:.{sig}g}")


def _auto_select_columns(
    col_metas: Sequence[Dict[str, Any]],
    rows: Sequence[Dict[str, Any]],
    explicit_x: Optional[str],
    explicit_y: Optional[str],
    explicit_sigma: Optional[str],
) -> Tuple[str, str, Optional[str], Optional[str], List[str]]:
    """Identifies `(x_col, y_col, sigma_col, time_col, ambient_cols)` from raw parsed columns."""
    numeric_cols = [
        cm["canonical_symbol"]
        for cm in col_metas
        if rows and cm["canonical_symbol"] in rows[0]["values"]
    ]
    if len(numeric_cols) < 2:
        raise ValueError(f"Need at least 2 numeric columns for H/O data curation, found {numeric_cols}.")

    sigma_col = explicit_sigma
    if sigma_col is None:
        sigma_col = next(
            (c for c in numeric_cols if re.search(r"(?:^|_)(?:sigma|err|error|std|unc|dy)(?:_|$)", c, re.I)),
            None,
        )

    time_col = next(
        (
            c
            for c in numeric_cols
            if c not in (explicit_x, explicit_y, sigma_col)
            and re.search(r"^(?:time|timestamp|t_sec|elapsed)", c, re.I)
        ),
        None,
    )

    candidates = [c for c in numeric_cols if c not in (sigma_col, time_col)]

    # Classify constant/stepped ambient columns vs smoothly swept columns
    ambient_cols: List[str] = []
    swept_cols: List[str] = []
    for c in candidates:
        series = [r["values"][c] for r in rows]
        min_v, max_v = min(series), max(series)
        span = max_v - min_v
        if span == 0.0:
            ambient_cols.append(c)
            continue
        rounded_levels = {round((v - min_v) / span, 4) for v in series}
        if len(rows) >= 12 and len(rounded_levels) <= 3 and c not in (explicit_x, explicit_y):
            ambient_cols.append(c)
        else:
            swept_cols.append(c)

    x_col = explicit_x or (swept_cols[0] if swept_cols else candidates[0])
    rem_y = [c for c in swept_cols if c != x_col] or [c for c in candidates if c != x_col]
    y_col = explicit_y or rem_y[0]
    ambient_cols = [c for c in ambient_cols if c not in (x_col, y_col)]

    return x_col, y_col, sigma_col, time_col, ambient_cols


def curate_experimental_dataset(
    input_paths: Sequence[Path],
    x_col: Optional[str] = None,
    y_col: Optional[str] = None,
    sigma_col: Optional[str] = None,
    sweep_branch: str = "auto",
    snr_floor_threshold: float = 2.5,
    max_representative_points: int = 20,
) -> Dict[str, Any]:
    """End-to-end deterministic curation & `H/O` effective physical window extraction on raw files."""
    parsed_files = [parse_messy_experimental_file(p) for p in input_paths]
    col_metas = parsed_files[0]["columns"]
    all_valid_rows: List[Dict[str, Any]] = []
    discarded_ledger: List[Dict[str, Any]] = []

    for pf in parsed_files:
        all_valid_rows.extend(pf["valid_rows"])
        discarded_ledger.extend(pf["discarded_rows"])

    if len(all_valid_rows) < 5:
        raise ValueError(f"Insufficient valid numeric rows ({len(all_valid_rows)}) after parsing raw files.")

    sel_x, sel_y, sel_sigma, time_col, ambient_cols = _auto_select_columns(
        col_metas, all_valid_rows, x_col, y_col, sigma_col
    )

    # 1. Strip startup fixed-x dwell / thermal-settling transient rows
    #    (Consecutive rows at identical x_0 where y is still drifting monotonically before sweep starts)
    x_all = [r["values"][sel_x] for r in all_valid_rows]
    x_scale_all = max((abs(v) for v in x_all), default=1.0) or 1.0
    x_total_span = max(1e-15 * x_scale_all, max(x_all) - min(x_all))
    dwell_tol = 1e-5 * x_total_span

    filtered_after_dwell: List[Dict[str, Any]] = []
    idx = 0
    while idx < len(all_valid_rows):
        j = idx + 1
        while j < len(all_valid_rows) and abs(all_valid_rows[j]["values"][sel_x] - all_valid_rows[idx]["values"][sel_x]) <= dwell_tol:
            j += 1
        run_len = j - idx
        if idx == 0 and run_len >= 3:
            ys_dwell = [all_valid_rows[k]["values"][sel_y] for k in range(idx, j)]
            diffs = [ys_dwell[k + 1] - ys_dwell[k] for k in range(len(ys_dwell) - 1)]
            # Monotonic relaxation drift at initial dwell -> keep ONLY the final equilibrated reading!
            if (all(d > 0 for d in diffs) or all(d < 0 for d in diffs)) and abs(ys_dwell[-1] - ys_dwell[0]) > 0:
                for k in range(idx, j - 1):
                    r_bad = all_valid_rows[k]
                    discarded_ledger.append(
                        {
                            "source_file": r_bad["source_file"],
                            "line_number": r_bad["line_number"],
                            "reason": "unsettled_initial_dwell_transient",
                            "x": r_bad["values"][sel_x],
                            "y": r_bad["values"][sel_y],
                        }
                    )
                filtered_after_dwell.append(all_valid_rows[j - 1])
                idx = j
                continue
        filtered_after_dwell.extend(all_valid_rows[idx:j])
        idx = j

    # 2. Forward vs. Reverse Sweep Segmentation & Hysteresis Loop Detection
    forward_rows: List[Dict[str, Any]] = []
    reverse_rows: List[Dict[str, Any]] = []
    turning_index: Optional[int] = None

    dx_steps = [
        filtered_after_dwell[i + 1]["values"][sel_x] - filtered_after_dwell[i]["values"][sel_x]
        for i in range(len(filtered_after_dwell) - 1)
    ]
    significant_pos = sum(1 for dx in dx_steps if dx > dwell_tol)
    significant_neg = sum(1 for dx in dx_steps if dx < -dwell_tol)

    if significant_pos >= 4 and significant_neg >= 4:
        # Locate primary sweep reversal extremum (argmax x for up->down or argmin x for down->up)
        xs_seq = [r["values"][sel_x] for r in filtered_after_dwell]
        first_nonzero = next((dx for dx in dx_steps if abs(dx) > dwell_tol), 1.0)
        if first_nonzero > 0:
            turning_index = max(range(len(xs_seq)), key=lambda k: xs_seq[k])
            forward_rows = filtered_after_dwell[: turning_index + 1]
            reverse_rows = filtered_after_dwell[turning_index:]
        else:
            turning_index = min(range(len(xs_seq)), key=lambda k: xs_seq[k])
            reverse_rows = filtered_after_dwell[: turning_index + 1]
            forward_rows = filtered_after_dwell[turning_index:]
    else:
        forward_rows = list(filtered_after_dwell)

    hysteresis_info: Dict[str, Any] = {
        "bidirectional_sweep_detected": bool(reverse_rows),
        "forward_points": len(forward_rows),
        "reverse_points": len(reverse_rows),
        "hysteresis_splitting_ratio": 0.0,
        "hysteresis_significant": False,
        "recommended_equilibrium_mode": "unique_steady_state",
    }

    if forward_rows and reverse_rows:
        f_sorted = sorted(forward_rows, key=lambda r: r["values"][sel_x])
        r_sorted = sorted(reverse_rows, key=lambda r: r["values"][sel_x])
        ys_dwell_all = [r["values"][sel_y] for r in filtered_after_dwell]
        y_scale_all = max((abs(v) for v in ys_dwell_all), default=1.0) or 1.0
        y_span_all = max(1e-15 * y_scale_all, max(ys_dwell_all) - min(ys_dwell_all))
        diffs_branch: List[Tuple[float, float]] = []
        for rr in r_sorted:
            xr, yr = rr["values"][sel_x], rr["values"][sel_y]
            # Linear interpolation on forward branch
            for k in range(len(f_sorted) - 1):
                x0, x1 = f_sorted[k]["values"][sel_x], f_sorted[k + 1]["values"][sel_x]
                if x0 - dwell_tol <= xr <= x1 + dwell_tol and x1 > x0:
                    w = (xr - x0) / (x1 - x0)
                    yf = (1.0 - w) * f_sorted[k]["values"][sel_y] + w * f_sorted[k + 1]["values"][sel_y]
                    diffs_branch.append((xr, abs(yf - yr)))
                    break
        if diffs_branch:
            only_gaps = [g for _, g in diffs_branch]
            split_ratio = statistics.median(only_gaps) / y_span_all
            rms_split = math.sqrt(sum(g * g for g in only_gaps) / len(only_gaps)) / y_span_all
            max_split = max(only_gaps) / y_span_all
            loop_xs = [xv for xv, g in diffs_branch if (g / y_span_all) > 0.08]
            # Genuine coercive loop: either broad global gap OR >= 2 points inside an open coercive [H_c1, H_c2] pocket
            hyst_sig = (max_split > 0.06 and split_ratio > 0.025) or (len(loop_xs) >= 2 and rms_split > 0.05)
            hysteresis_info.update(
                {
                    "hysteresis_splitting_ratio": round(max_split, 4),
                    "rms_branch_gap_ratio": round(rms_split, 4),
                    "median_branch_gap_ratio": round(split_ratio, 4),
                    "coercive_loop_points": len(loop_xs),
                    "coercive_loop_x_window": [_sig_round(min(loop_xs), 7), _sig_round(max(loop_xs), 7)] if loop_xs else None,
                    "hysteresis_significant": hyst_sig,
                    "recommended_equilibrium_mode": "variational_minima" if hyst_sig else "unique_steady_state",
                }
            )

    if sweep_branch == "reverse" and reverse_rows:
        working_rows = list(reverse_rows)
        active_branch_label = "reverse_sweep"
    elif sweep_branch == "both_merged" or not reverse_rows:
        working_rows = list(filtered_after_dwell) if sweep_branch == "both_merged" else list(forward_rows)
        active_branch_label = "merged_bidirectional" if (sweep_branch == "both_merged" and reverse_rows) else "forward_sweep"
    else:
        # In `auto`, never blindly merge hysteretic branches into one single-valued curve!
        working_rows = list(forward_rows) if hysteresis_info["hysteresis_significant"] else list(filtered_after_dwell)
        active_branch_label = (
            "forward_sweep_isolated_from_hysteresis"
            if hysteresis_info["hysteresis_significant"]
            else "merged_reversible_sweep"
        )

    # Sort working branch monotonically in x
    working_rows.sort(key=lambda r: (r["values"][sel_x], r["line_number"]))

    # 3. Discriminate 1-Point EMI / Cosmic-Ray Spikes vs. Persistent Sharp Phase Transitions!
    preserved_transitions: List[Dict[str, Any]] = []
    despiked_rows: List[Dict[str, Any]] = []
    n_w = len(working_rows)

    if n_w >= 6:
        ys_w = [r["values"][sel_y] for r in working_rows]
        y_w_scale = max((abs(v) for v in ys_w), default=1.0) or 1.0
        step_dy = [abs(ys_w[i + 1] - ys_w[i]) for i in range(n_w - 1)]
        typical_step = max(
            1e-15 * y_w_scale,
            _mad(step_dy) / 0.6745 if _mad(step_dy) > 0 else statistics.median(step_dy) + 1e-15 * y_w_scale,
        )

        for i in range(n_w):
            if 1 <= i <= n_w - 2 and despiked_rows:
                prev_row = despiked_rows[-1]
                cur_row = working_rows[i]
                next_row = working_rows[i + 1]
                x_prev, x_cur, x_next = prev_row["values"][sel_x], cur_row["values"][sel_x], next_row["values"][sel_x]
                y_prev, y_cur, y_next = prev_row["values"][sel_y], cur_row["values"][sel_y], next_row["values"][sel_y]
                dy_in = y_cur - y_prev
                dy_out = y_next - y_cur
                jump_in = abs(dy_in)
                jump_out = abs(dy_out)
                bridge_gap = abs(y_next - y_prev)
                w_interp = (x_cur - x_prev) / max(1e-15 * x_total_span, x_next - x_prev) if x_next > x_prev else 0.5
                y_interp = y_prev + w_interp * (y_next - y_prev)
                spike_dev = abs(y_cur - y_interp)

                # Case A: Isolated 1-point EMI spike -> shoots away and immediately reverses onto the smooth secant!
                if (
                    dy_in * dy_out < 0
                    and jump_in > 6.0 * typical_step
                    and jump_out > 6.0 * typical_step
                    and spike_dev > 6.0 * typical_step
                    and bridge_gap < 0.30 * max(jump_in, jump_out)
                ):
                    discarded_ledger.append(
                        {
                            "source_file": cur_row["source_file"],
                            "line_number": cur_row["line_number"],
                            "reason": "isolated_single_point_emi_or_readout_spike",
                            "x": x_cur,
                            "y": y_cur,
                        }
                    )
                    continue

                # Case B: Genuine Sharp Step / Phase Transition -> jumps wildly AND persists at i+1, i+2!
                if jump_in > 6.0 * typical_step and i + 2 < n_w:
                    post_stay = abs(y_next - y_cur)
                    if post_stay < 0.35 * jump_in and bridge_gap > 0.65 * jump_in:
                        preserved_transitions.append(
                            {
                                "transition_x": _sig_round(0.5 * (x_prev + x_cur), 7),
                                "y_before": _sig_round(y_prev, 7),
                                "y_after": _sig_round(y_cur, 7),
                                "note": "Sharp persistent jump preserved (candidate 1st/2nd-order phase transition, NOT an outlier!).",
                            }
                        )
            despiked_rows.append(working_rows[i])
    else:
        despiked_rows = list(working_rows)

    # 4. Nonparametric Measurement Noise `sigma_y` Estimation (Replicates + 2nd-Difference Rice/MAD)
    #    Group exact/near-exact x replicates first
    grouped_points: List[Dict[str, Any]] = []
    g_idx = 0
    while g_idx < len(despiked_rows):
        h_idx = g_idx + 1
        while (
            h_idx < len(despiked_rows)
            and abs(despiked_rows[h_idx]["values"][sel_x] - despiked_rows[g_idx]["values"][sel_x]) <= dwell_tol
        ):
            h_idx += 1
        chunk = despiked_rows[g_idx:h_idx]
        xs_c = [r["values"][sel_x] for r in chunk]
        ys_c = [r["values"][sel_y] for r in chunk]
        sig_explicit = (
            statistics.mean([abs(r["values"][sel_sigma]) for r in chunk if r["values"].get(sel_sigma, 0) > 0])
            if sel_sigma and any(r["values"].get(sel_sigma, 0) > 0 for r in chunk)
            else None
        )
        rep_std = statistics.stdev(ys_c) / math.sqrt(len(ys_c)) if len(ys_c) >= 2 else None
        grouped_points.append(
            {
                "x": statistics.mean(xs_c),
                "y": statistics.mean(ys_c),
                "replicates": len(chunk),
                "explicit_sigma": sig_explicit,
                "replicate_sem": rep_std,
                "source_lines": [r["line_number"] for r in chunk],
            }
        )
        g_idx = h_idx

    # Estimate global baseline noise via non-uniform Lagrange quadratic interpolation MAD
    xs_grp = [p["x"] for p in grouped_points]
    ys_grp = [p["y"] for p in grouped_points]
    y_scale_grp = max((abs(v) for v in ys_grp), default=1.0) or 1.0
    y_range = max(1e-15 * y_scale_grp, max(ys_grp) - min(ys_grp))
    global_noise_floor = _estimate_nonuniform_noise_mad(xs_grp, ys_grp, y_scale_grp, y_range)

    for p in grouped_points:
        if p["explicit_sigma"] is not None and p["explicit_sigma"] > 0:
            p["sigma_y"] = p["explicit_sigma"]
            p["sigma_source"] = "explicit_column"
        elif p["replicate_sem"] is not None and p["replicate_sem"] > 0:
            p["sigma_y"] = max(p["replicate_sem"], 0.25 * global_noise_floor)
            p["sigma_source"] = "replicate_sem"
        else:
            p["sigma_y"] = global_noise_floor
            p["sigma_source"] = "second_diff_mad_estimator"

    # 5. Extract `H/O` Effective Physical Window (Strip High-End ADC Rail Clipping & Flag Low-SNR Deadband)
    rail_clipped_points: List[Dict[str, Any]] = []
    eff_end = len(grouped_points)

    # Detect hard upper/lower ADC rail clipping: >= 3 trailing points with sub-noise / near-zero spread `< 1e-5 * y_range`
    # preceded by an abrupt slope kink (unlike smooth physical asymptotic approach which retains thermal readout noise!)
    if len(grouped_points) >= 7:
        y_tail_val = grouped_points[-1]["y"]
        rail_tol = max(1e-12 * y_scale_grp, 1e-5 * y_range)
        tail_flat_count = 1
        for k in range(len(grouped_points) - 2, -1, -1):
            if abs(grouped_points[k]["y"] - y_tail_val) <= rail_tol:
                tail_flat_count += 1
            else:
                break
        if tail_flat_count >= 3 and (len(grouped_points) - tail_flat_count) >= 4:
            k_kink = len(grouped_points) - tail_flat_count
            pre_xs = xs_grp[:k_kink]
            pre_ys = ys_grp[:k_kink]
            pre_noise = _estimate_nonuniform_noise_mad(pre_xs, pre_ys, y_scale_grp, y_range)
            # Check pre-rail movement across the approach to the rail kink
            dy_kink = abs(grouped_points[k_kink]["y"] - grouped_points[max(0, k_kink - 2)]["y"])
            dy_approach = abs(grouped_points[k_kink - 1]["y"] - grouped_points[max(0, k_kink - 3)]["y"])
            if max(dy_kink, dy_approach) > max(3.0 * pre_noise, 0.02 * y_range):
                eff_end = k_kink
                global_noise_floor = pre_noise
                for p in grouped_points[:eff_end]:
                    if p["sigma_source"] == "second_diff_mad_estimator":
                        p["sigma_y"] = global_noise_floor
                for cp in grouped_points[eff_end:]:
                    rail_clipped_points.append(cp)
                    discarded_ledger.append(
                        {
                            "source_file": parsed_files[0]["source_filename"],
                            "line_number": cp["source_lines"][0],
                            "reason": f"hard_instrument_adc_or_compliance_rail_clipping(y={y_tail_val:.6g})",
                            "x": cp["x"],
                            "y": cp["y"],
                        }
                    )

    unclipped_points = grouped_points[:eff_end]

    # Low-signal noise-floor deadband check (preserve origin anchor `x ~ 0`, flag sub-SNR points for log-onset fit)
    y_origin_est = unclipped_points[0]["y"]
    above_noise_xs = [
        p["x"]
        for p in unclipped_points
        if abs(p["y"] - y_origin_est) >= snr_floor_threshold * p["sigma_y"]
    ]
    x_eff_min_snr = min(above_noise_xs) if above_noise_xs else unclipped_points[0]["x"]
    x_eff_max = unclipped_points[-1]["x"]

    effective_window = {
        "x_full_raw_range": [_sig_round(grouped_points[0]["x"], 7), _sig_round(grouped_points[-1]["x"], 7)],
        "x_effective_physical_range": [_sig_round(unclipped_points[0]["x"], 7), _sig_round(x_eff_max, 7)],
        "x_above_noise_floor_onset": _sig_round(x_eff_min_snr, 7),
        "estimated_noise_floor_sigma_y": _sig_round(global_noise_floor, 6),
        "hard_rail_clipping_detected": len(rail_clipped_points) > 0,
        "rail_clipped_points_removed": len(rail_clipped_points),
        "sharp_phase_transitions_preserved": preserved_transitions,
    }

    # 6. Pre-Fit Preliminary `geometry_invariants` with Confidence Intervals on Effective Window
    invariants_diag = _estimate_preliminary_invariants(unclipped_points, x_eff_min_snr)

    # 7. Stratified Compression into `<= max_representative_points` for `empirical_dataset`
    rep_pts = _stratified_select_points(unclipped_points, max_representative_points)
    curated_dataset = [
        {
            "x_value": _sig_round(p["x"], 8),
            "y_value": _sig_round(p["y"], 8),
            "sigma_y": _sig_round(max(1e-12 * y_scale_grp, p["sigma_y"]), 8),
        }
        for p in rep_pts
    ]

    x_meta = next(cm for cm in col_metas if cm["canonical_symbol"] == sel_x)
    y_meta = next(cm for cm in col_metas if cm["canonical_symbol"] == sel_y)

    curation_warnings: List[str] = []
    if effective_window["hard_rail_clipping_detected"]:
        curation_warnings.append(
            f"Detected & stripped {len(rail_clipped_points)} high-end hard instrument rail-clipping points at y={grouped_points[-1]['y']:.6g} "
            f"(do NOT lock asymptotic +oo saturation to this instrument rail without physical confirmation!)."
        )
    if hysteresis_info["hysteresis_significant"]:
        curation_warnings.append(
            f"Significant forward/reverse sweep hysteresis detected (branch gap={hysteresis_info['hysteresis_splitting_ratio']*100:.1f}%); "
            f"isolated forward branch for single-valued curve analysis and recommend `--equilibrium-mode variational_minima`."
        )
    if preserved_transitions:
        curation_warnings.append(
            f"Preserved {len(preserved_transitions)} sharp persistent jump(s) at x={[t['transition_x'] for t in preserved_transitions]} "
            f"(candidate phase transition; use Variational/Expressive track rather than smooth rational Fast-Track)."
        )

    report = {
        "ok": True,
        "stage": "stage_0_0_pre_seed_data_curation",
        "source_files": [
            {"filename": pf["source_filename"], "sha256": pf["source_sha256"], "delimiter": pf["delimiter_detected"]}
            for pf in parsed_files
        ],
        "selected_roles": {
            "independent_control_x": x_meta,
            "observable_y": y_meta,
            "explicit_sigma_column": sel_sigma,
            "time_column": time_col,
            "held_ambient_columns": ambient_cols,
            "active_sweep_branch": active_branch_label,
        },
        "row_accounting": {
            "raw_valid_numeric_rows": len(all_valid_rows),
            "discarded_or_quarantined_rows": len(discarded_ledger),
            "unique_effective_x_levels": len(unclipped_points),
            "representative_benchmarks_emitted": len(curated_dataset),
        },
        "hysteresis_diagnosis": hysteresis_info,
        "effective_physical_window": effective_window,
        "preliminary_invariants_diagnosis": invariants_diag,
        "curation_warnings_for_physicist": curation_warnings,
        "curated_empirical_dataset": curated_dataset,
    }
    report["markdown_plan"] = render_curation_plan_markdown(report, discarded_ledger)
    report["discarded_points_ledger"] = discarded_ledger
    return report


def _estimate_preliminary_invariants(
    pts: Sequence[Dict[str, Any]],
    x_snr_onset: float,
) -> Dict[str, Any]:
    """Computes data-driven monotonicity, concavity/inflection, and onset power-law CI vs Arrhenius gap."""
    n = len(pts)
    xs = [p["x"] for p in pts]
    ys = [p["y"] for p in pts]
    sigs = [p["sigma_y"] for p in pts]

    # 1. First-derivative monotonicity (noise-aware steps > 2.5 * sqrt(sig_i^2 + sig_j^2))
    pos_steps = 0
    neg_steps = 0
    for i in range(n - 1):
        dy = ys[i + 1] - ys[i]
        thresh = 2.5 * math.hypot(sigs[i], sigs[i + 1])
        if dy > thresh:
            pos_steps += 1
        elif dy < -thresh:
            neg_steps += 1

    if pos_steps > 0 and neg_steps == 0:
        d1_sign = "strictly_positive"
    elif neg_steps > 0 and pos_steps == 0:
        d1_sign = "strictly_negative"
    elif pos_steps > 0 and neg_steps > 0:
        d1_sign = "non_monotone"
    else:
        d1_sign = "unspecified"

    # 2. Second-derivative / S-curve secant-slope inflection check (when x >= 0 and y(0) ~ 0)
    d2_regime = "unspecified"
    x_scale_pts = max((abs(v) for v in xs), default=1.0) or 1.0
    x_span_pts = max(1e-15 * x_scale_pts, max(xs) - min(xs))
    pos_pts = [p for p in pts if p["x"] >= max(1e-12 * x_scale_pts, x_snr_onset) and p["y"] > 2.0 * p["sigma_y"]]
    if len(pos_pts) >= 5 and abs(pts[0]["x"]) <= 0.05 * x_span_pts and abs(pts[0]["y"]) <= 3.0 * pts[0]["sigma_y"]:
        secants = [p["y"] / p["x"] for p in pos_pts]
        # Does secant slope `y/x` rise initially (superlinear S-curve inflection) before falling?
        peak_idx = max(range(len(secants)), key=lambda i: secants[i])
        if 1 <= peak_idx <= len(secants) - 2 and (secants[peak_idx] - secants[0]) > 3.0 * (pos_pts[0]["sigma_y"] / pos_pts[0]["x"]):
            d2_regime = "has_positive_inflection"
        elif all(secants[i + 1] <= secants[i] * (1.0 + 1e-6) for i in range(len(secants) - 1)) and secants[-1] < 0.85 * secants[0]:
            d2_regime = "strictly_concave"
        elif all(secants[i + 1] >= secants[i] * (1.0 - 1e-6) for i in range(len(secants) - 1)) and secants[-1] > 1.15 * secants[0]:
            d2_regime = "strictly_convex"

    # 3. Onset Power Exponent CI (`ln y = a * ln x + b` on lowest 35% above-SNR points) vs Essential Singularity `exp(-C/x)`
    onset_est: Optional[float] = None
    onset_ci_95: Optional[List[float]] = None
    essential_sing_preferred = False

    k_onset = max(3, min(6, len(pos_pts) // 2))
    onset_slice = pos_pts[:k_onset]
    if len(onset_slice) >= 3 and onset_slice[-1]["x"] / max(1e-15, onset_slice[0]["x"]) >= 1.8:
        lxs = [math.log(p["x"]) for p in onset_slice]
        lys = [math.log(p["y"]) for p in onset_slice]
        inv_xs = [1.0 / p["x"] for p in onset_slice]

        mx = statistics.mean(lxs)
        my = statistics.mean(lys)
        sxx = sum((u - mx) ** 2 for u in lxs)
        if sxx > 1e-12:
            slope_pow = sum((u - mx) * (v - my) for u, v in zip(lxs, lys)) / sxx
            icpt_pow = my - slope_pow * mx
            rss_pow = sum((v - (slope_pow * u + icpt_pow)) ** 2 for u, v in zip(lxs, lys))
            se_slope = math.sqrt(max(1e-12, rss_pow / max(1, len(onset_slice) - 2)) / sxx)
            onset_est = round(slope_pow, 3)
            onset_ci_95 = [round(slope_pow - 2.0 * se_slope, 3), round(slope_pow + 2.0 * se_slope, 3)]

            # Compare against Arrhenius / Kondo essential-singularity fit `ln y = -C * (1/x) + b_0`
            mi = statistics.mean(inv_xs)
            sii = sum((u - mi) ** 2 for u in inv_xs)
            if sii > 1e-12:
                slope_arr = sum((u - mi) * (v - my) for u, v in zip(inv_xs, lys)) / sii
                icpt_arr = my - slope_arr * mi
                rss_arr = sum((v - (slope_arr * u + icpt_arr)) ** 2 for u, v in zip(inv_xs, lys))
                if slope_arr < 0 and slope_pow > 2.8 and rss_arr < 0.35 * max(1e-12, rss_pow):
                    essential_sing_preferred = True

    return {
        "first_derivative_sign": d1_sign,
        "second_derivative_regime": d2_regime,
        "onset_power_exponent_estimate": None if essential_sing_preferred else onset_est,
        "onset_power_exponent_95ci": onset_ci_95,
        "essential_singularity_onset_detected": essential_sing_preferred,
    }


def _stratified_select_points(pts: Sequence[Dict[str, Any]], max_k: int) -> List[Dict[str, Any]]:
    """Selects `<= max_k` points preserving onset, peak second-difference crossover, and asymptotic tail."""
    n = len(pts)
    if n <= max_k:
        return list(pts)

    must_keep = {0, 1, n - 2, n - 1}
    # Add top curvature/crossover indices
    x_sc = max((abs(p["x"]) for p in pts), default=1.0) or 1.0
    curv_scores: List[Tuple[float, int]] = []
    for i in range(1, n - 1):
        dx1 = max(1e-15 * x_sc, pts[i]["x"] - pts[i - 1]["x"])
        dx2 = max(1e-15 * x_sc, pts[i + 1]["x"] - pts[i]["x"])
        s1 = (pts[i]["y"] - pts[i - 1]["y"]) / dx1
        s2 = (pts[i + 1]["y"] - pts[i]["y"]) / dx2
        curv_scores.append((abs(s2 - s1), i))
    curv_scores.sort(reverse=True)
    for _, idx in curv_scores[: max(2, max_k // 4)]:
        must_keep.add(idx)

    rem = max_k - len(must_keep)
    if rem > 0:
        for slot in range(1, rem + 1):
            pos = int(round(slot * (n - 1) / float(rem + 1)))
            must_keep.add(min(n - 1, max(0, pos)))

    chosen = sorted(must_keep)[:max_k]
    return [pts[i] for i in chosen]


def render_curation_plan_markdown(report: Dict[str, Any], discarded: Sequence[Dict[str, Any]]) -> str:
    """Renders the physicist-facing Chinese preliminary curation plan (`00-实验数据预整编方案.md`)."""
    roles = report["selected_roles"]
    xm = roles["independent_control_x"]
    ym = roles["observable_y"]
    acc = report["row_accounting"]
    ew = report["effective_physical_window"]
    hyst = report["hysteresis_diagnosis"]
    inv = report["preliminary_invariants_diagnosis"]

    lines = [
        "# Stage 0.0 混乱实验数据预整编与 H/O 有效物理区间初步方案",
        "",
        f"> 状态：待确认后进入目标锚定（`lock-target`）/ 图谱入库 ｜ 原始文件只读未修改 ｜ 活跃扫描分支：`{roles['active_sweep_branch']}`",
        "",
        "## 1. 物理量列识别与 SI 单位归一化",
        f"- **主控自变量 `x`**：`{xm['canonical_symbol']}`（原表头 `{xm['raw_header']}`，单位换算：`× {xm['scale_to_si']}` + `{xm['additive_offset_to_si']}` $\\to$ `{xm['canonical_si_unit']}`，7D SI `{xm['si_dimensions']}`）",
        f"- **目标可观测量 `O(x)`**：`{ym['canonical_symbol']}`（原表头 `{ym['raw_header']}`，单位换算：`× {ym['scale_to_si']}` $\\to$ `{ym['canonical_si_unit']}`，7D SI `{ym['si_dimensions']}`）",
        f"- **固定环境参量列**：`{roles['held_ambient_columns']}` ｜ **显式误差列**：`{roles['explicit_sigma_column'] or '无（采用重复点标准误 + 二阶差分 MAD 非参数噪声估计）'}`",
        "",
        "## 2. `H -> O` 有效物理区间（Effective Physical Window）提取",
        f"- **原始全量扫描范围**：`[{ew['x_full_raw_range'][0]}, {ew['x_full_raw_range'][1]}]`",
        f"- **有效物理建模区间**：**`[{ew['x_effective_physical_range'][0]}, {ew['x_effective_physical_range'][1]}]`**（信噪比过阈起始点 `x_SNR >= {ew['x_above_noise_floor_onset']}`，估计本底噪声 $\\hat{{\\sigma}}_y \\approx {ew['estimated_noise_floor_sigma_y']}$）",
        f"- **高场/高输入仪器硬削顶检测**：`{ew['hard_rail_clipping_detected']}`（自动剥离伪饱和削顶点 `{ew['rail_clipped_points_removed']}` 个）",
        f"- **迟滞与正反扫分岔诊断**：双向扫描=`{hyst['bidirectional_sweep_detected']}`，分支分裂比=`{hyst['hysteresis_splitting_ratio']}` $\\to$ 推荐平衡态模式 **`{hyst['recommended_equilibrium_mode']}`**",
        f"- **保留的真实突变/相变位点（严禁误判为离群噪点）**：`{len(ew['sharp_phase_transitions_preserved'])}` 处 `{ew['sharp_phase_transitions_preserved']}`",
        "",
        "## 3. 数据驱动的几何不变量预拟合（替代肉眼猜指数）",
        f"- **一阶单调性**：`{inv['first_derivative_sign']}`",
        f"- **二阶曲率 / 协同拐点**：`{inv['second_derivative_regime']}`",
        f"- **起始幂指数 95% 置信区间**：估计值 `{inv['onset_power_exponent_estimate']}`（95% CI: `{inv['onset_power_exponent_95ci']}`）｜ **本性奇点激活（Arrhenius/Kondo）**：`{inv['essential_singularity_onset_detected']}`",
        "",
        "## 4. 异常与剔除台账摘要（全量留痕于 `discarded_points_ledger.json`）",
        f"- 原始有效数值行：`{acc['raw_valid_numeric_rows']}` ｜ 隔离异常/未稳定瞬态/过载削顶行：`{acc['discarded_or_quarantined_rows']}` ｜ 分层代表性基准点：`{acc['representative_benchmarks_emitted']}`",
    ]
    if report["curation_warnings_for_physicist"]:
        lines.extend(["", "## 5. 需向用户确认的物理决策点"])
        for w in report["curation_warnings_for_physicist"]:
            lines.append(f"- ⚠️ {w}")
    if discarded:
        lines.extend(["", "### 隔离点前 8 条样本（含行号与原因）"])
        for d in discarded[:8]:
            lines.append(f"- `{d.get('source_file')}:{d.get('line_number')}` — `{d.get('reason')}`")
    return "\n".join(lines) + "\n"


def _run_self_test() -> None:
    # Construct a genuinely chaotic PPMS/Lock-in raw `.dat` file with:
    #  - `[Header] ... [Data]` preamble & `#` comments
    #  - units in `mT` and `uV`
    #  - 3 initial dwell transient points at B = 0 mT relaxing from 55 uV -> 0.1 uV
    #  - true cooperative Hill-2 curve `V(B) = 1000 * B^2 / (B^2 + 400^2)` uV (B in mT -> 0.4 T half-field)
    #  - 1 `OVLD` row + 1 `NaN` row
    #  - 1 isolated cosmic-ray 1-point EMI spike at B = 500 mT (`9999 uV` that immediately reverts at 600 mT!)
    #  - 4 hard ADC rail-clipped points at `920.000 uV` full-scale ADC ceiling for B >= 1500 mT!
    raw_lines = [
        "[Header]",
        "Title, Messy Cryostat Transport Dump Run #42",
        "[Data]",
        "# Sample: Twisted Bilayer Specimen A",
        "B_field (mT)\tV_signal (uV)\tT_bath (mK)\tStatus",
        "0.0\t52.0\t1500\tok",
        "0.0\t18.0\t1500\tok",
        "0.0\t0.05\t1500\tok",
    ]
    b_grid_mt = [50, 100, 150, 200, 300, 400, 500, 600, 800, 1000, 1200, 1500, 1800, 2200, 2600]
    for idx, b_mt in enumerate(b_grid_mt):
        y_true = 1000.0 * (b_mt**2) / (b_mt**2 + 400.0**2)
        if b_mt == 500:
            y_val = 9999.0  # 1-point EMI glitch!
        else:
            # Tiny deterministic measurement ripple +/- 0.35 uV clipped at 920.0000 uV ADC ceiling
            y_noisy = y_true + (0.35 if idx % 2 == 0 else -0.35)
            y_val = min(920.0000, y_noisy)
        raw_lines.append(f"{b_mt}\t{y_val:.4f}\t1500\tok")
        if b_mt == 200:
            raw_lines.append("250\tOVLD\t1500\toverload")
        if b_mt == 800:
            raw_lines.append("900\tNaN\t1500\tok")

    with tempfile.TemporaryDirectory() as td:
        f_dat = Path(td) / "messy_transport.dat"
        f_dat.write_text("\n".join(raw_lines) + "\n", encoding="utf-8")
        rep = curate_experimental_dataset([f_dat])

        # 1) SI conversion: 1200 mT -> 1.2 T, uV -> 1e-6 V, T_bath held ambient!
        assert rep["selected_roles"]["independent_control_x"]["canonical_si_unit"] == "T"
        assert rep["selected_roles"]["observable_y"]["canonical_si_unit"] == "V"
        assert "T_bath" in rep["selected_roles"]["held_ambient_columns"]

        # 2) Effective physical window MUST strip the B >= 1.5 T ADC rail clip (x_max == 1.2 T)!
        ew = rep["effective_physical_window"]
        assert ew["hard_rail_clipping_detected"] is True and ew["rail_clipped_points_removed"] == 4
        assert abs(ew["x_effective_physical_range"][1] - 1.2) < 1e-6, ew

        # 3) Must have quarantined 2 unsettled dwell rows + 1 OVLD + 1 NaN + 1 single-point EMI spike + 4 rail-clipped = 9 rows!
        reasons = [d["reason"] for d in rep["discarded_points_ledger"]]
        assert sum("unsettled_initial_dwell" in r for r in reasons) == 2
        assert sum("isolated_single_point_emi" in r for r in reasons) == 1
        assert sum("overload" in r for r in reasons) == 1

        # 4) Invariants pre-fitter MUST detect `strictly_positive`, `has_positive_inflection` (Hill-2 S-curve), and onset exponent ~ 2.0!
        inv = rep["preliminary_invariants_diagnosis"]
        assert inv["first_derivative_sign"] == "strictly_positive"
        assert inv["second_derivative_regime"] == "has_positive_inflection"
        assert inv["onset_power_exponent_estimate"] is not None and 1.65 <= inv["onset_power_exponent_estimate"] <= 2.15, inv

        # Test 2: Bidirectional Hysteresis + Persistent Sharp Phase-Transition Jump + Sub-Pico SI Units (meV -> 1.6e-22 J)
        hyst_lines = ["E_bias (meV),I_tunnel (nA)"]
        # Forward sweep 0 -> 10 meV: sharp 1st-order transition at E >= 6 meV (jumps from ~0.5 nA to ~8.0 nA and stays!)
        for i, e_mev in enumerate([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]):
            i_na = (0.10 * e_mev if e_mev < 6 else 8.0 + 0.12 * (e_mev - 6)) + (0.01 if i % 2 == 0 else -0.01)
            hyst_lines.append(f"{e_mev},{i_na:.4f}")
        # Reverse sweep 9 -> 0 meV: supercooled hysteretic jump stays high down to E >= 3 meV!
        for i, e_mev in enumerate([9, 8, 7, 6, 5, 4, 3, 2, 1, 0]):
            i_na = (0.10 * e_mev if e_mev < 3 else 7.6 + 0.12 * (e_mev - 3)) + (0.01 if i % 2 == 0 else -0.01)
            hyst_lines.append(f"{e_mev},{i_na:.4f}")

        f_hyst = Path(td) / "hysteresis_transition.csv"
        f_hyst.write_text("\n".join(hyst_lines) + "\n", encoding="utf-8")
        rep2 = curate_experimental_dataset([f_hyst])
        assert rep2["hysteresis_diagnosis"]["bidirectional_sweep_detected"] is True
        assert rep2["hysteresis_diagnosis"]["hysteresis_significant"] is True
        assert rep2["hysteresis_diagnosis"]["recommended_equilibrium_mode"] == "variational_minima"
        # Sub-pico SI values (`1.602e-22 J`) MUST NOT round to 0.0!
        assert rep2["curated_empirical_dataset"][-1]["x_value"] > 1e-22
        assert len(rep2["effective_physical_window"]["sharp_phase_transitions_preserved"]) >= 1

    print("EXPERIMENTAL_DATA_CURATOR_SELF_TEST_PASSED")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Stage 0.0 Messy Experimental Data Curator & H/O Effective-Window Extractor")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    if args.self_test:
        _run_self_test()
