#!/usr/bin/env python3
"""
TP-Cause Layer 1 — Empirical Gate & Selection-Bias Audit for Valve Type Fields
==============================================================================
Audits `UPSTREAM_VALVE_TYPE_IND` (A22c) and `DOWNSTREAM_VALVE_TYPE_IND` (A22f)
against their post-event response gates (`UPSTREAM_ACTION_TAKEN` and
`DOWNSTREAM_ACTION_TAKEN`) directly on the 2,071-record raw PHMSA archive.

Strict methodological guarantees:
  - Reads exact member `incident_gas_transmission_gathering_jan2010_present.txt`
    from `incident_gas_transmission_gathering_jan2010_present.zip`.
  - Strict row-length check before DataFrame construction (halts on any mismatch;
    no silent padding or truncation).
  - Preserves raw unmodified strings alongside normalized strings.
  - Produces isolated timestamped output directory with manifest + SHA-256 hashes.

Outputs:
  1. valve_gate_audit_summary.json           (all 5 required audit metrics for both valves)
  2. upstream_action_vs_valve_crosstab.csv   (exact cross-tab: UPSTREAM_ACTION_TAKEN x UPSTREAM_VALVE_TYPE_IND)
  3. downstream_action_vs_valve_crosstab.csv (exact cross-tab: DOWNSTREAM_ACTION_TAKEN x DOWNSTREAM_VALVE_TYPE_IND)
  4. valve_gate_out_of_gate_records.csv      (all records where valve type is populated but action != VALVE CLOSURE)
  5. valve_gate_by_year.csv                  (annual breakdown 2010-2026 for both valves)
  6. valve_gate_by_report_type.csv           (breakdown by REPORT_TYPE for both valves)
  7. manifest.json
"""

import csv
import hashlib
import io
import json
import os
import platform
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

# Load the shared protected I/O boundary when this legacy script is run directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tp_cause import io_guard

_REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


def _write_csv_output(frame: pd.DataFrame, destination: Path, **kwargs) -> None:
    """Serialize CSV in memory, then publish atomically without replacement."""
    buffer = io.StringIO(newline="")
    _write_csv_output(frame, buffer, **kwargs)
    io_guard.safe_write_output(destination, buffer.getvalue().encode("utf-8"),
                               allowed_output_root=destination.parent,
                               repository_root=_REPOSITORY_ROOT)


def _write_json_output(payload: dict, destination: Path) -> None:
    """Publish a complete JSON document atomically without replacement."""
    io_guard.safe_write_output(destination, json.dumps(payload, indent=2).encode("utf-8"),
                               allowed_output_root=destination.parent,
                               repository_root=_REPOSITORY_ROOT)

RAW_ZIP = Path("incident_gas_transmission_gathering_jan2010_present.zip")
OUTPUT_ROOT = Path(os.environ.get("TP_CAUSE_OUTPUT_ROOT", str(Path.home() / "TP-Cause-Outputs"))).expanduser()
EXPECTED_TXT_MEMBER = "incident_gas_transmission_gathering_jan2010_present.txt"
EXPECTED_NAMED_COLS_N = 621

VALVE_PAIRS = [
    ("upstream", "UPSTREAM_ACTION_TAKEN", "UPSTREAM_VALVE_TYPE_IND"),
    ("downstream", "DOWNSTREAM_ACTION_TAKEN", "DOWNSTREAM_VALVE_TYPE_IND"),
]
REQUIRED_COLS = {
    "REPORT_NUMBER", "IYEAR", "REPORT_TYPE",
    "UPSTREAM_ACTION_TAKEN", "UPSTREAM_VALVE_TYPE_IND",
    "DOWNSTREAM_ACTION_TAKEN", "DOWNSTREAM_VALVE_TYPE_IND",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def normalize_cell(val: str) -> str:
    s = str(val).strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1].strip()
    return s


def load_raw_strict(zip_path: Path, expected_member: str = EXPECTED_TXT_MEMBER, enforce_621: bool = True):
    if not zip_path.exists():
        raise FileNotFoundError(f"Raw archive not found: {zip_path.resolve()}")
    with zipfile.ZipFile(zip_path, "r") as zf:
        if expected_member not in zf.namelist():
            raise FileNotFoundError(f"Expected member '{expected_member}' not in {zip_path}.")
        raw_bytes = zf.read(expected_member)

    txt_sha256 = sha256_bytes(raw_bytes)
    text = raw_bytes.decode("cp1252")
    reader = csv.reader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE)
    rows = list(reader)
    if not rows:
        raise ValueError("RAW_STRUCTURE_INVALID: empty TSV.")

    header = rows[0]
    expected_len = len(header)
    named_idx = [i for i, h in enumerate(header) if h.strip() != ""]
    named_cols = [header[i].strip() for i in named_idx]

    if enforce_621 and len(named_cols) != EXPECTED_NAMED_COLS_N:
        raise ValueError(f"RAW_STRUCTURE_INVALID: expected {EXPECTED_NAMED_COLS_N} named cols, got {len(named_cols)}.")

    missing = sorted(REQUIRED_COLS - set(named_cols))
    if missing:
        raise KeyError(f"RAW_STRUCTURE_INVALID: missing required columns {missing}.")

    bad_rows = [(rec_no, len(r), expected_len) for rec_no, r in enumerate(rows[1:], start=2) if len(r) != expected_len]
    if bad_rows:
        raise RuntimeError(f"RAW_STRUCTURE_INVALID: {len(bad_rows)} record(s) have column count != {expected_len} (first 5: {bad_rows[:5]}).")

    raw_records = [[r[i] for i in named_idx] for r in rows[1:]]
    norm_records = [[normalize_cell(r[i]) for i in named_idx] for r in rows[1:]]
    df_raw = pd.DataFrame(raw_records, columns=named_cols, dtype=str)
    df_norm = pd.DataFrame(norm_records, columns=named_cols, dtype=str)
    return df_raw, df_norm, txt_sha256


def audit_valve_gates(df_raw: pd.DataFrame, df_norm: pd.DataFrame, out_dir: Path, input_meta: dict) -> dict:
    out_dir, _ = io_guard.create_output_directory(out_dir, repository_root=Path(__file__).resolve().parents[1])
    summary = {
        "n_records": len(df_norm),
        "valves": {},
    }
    out_of_gate_rows = []
    by_year_rows = []
    by_rtype_rows = []

    for side, action_col, valve_col in VALVE_PAIRS:
        act_norm = df_norm[action_col].str.strip().str.upper()
        val_norm = df_norm[valve_col].str.strip()

        is_vc = act_norm == "VALVE CLOSURE"
        is_val_pop = val_norm != ""

        n_vc = int(is_vc.sum())
        n_vc_pop = int((is_vc & is_val_pop).sum())
        n_vc_blank = int((is_vc & (~is_val_pop)).sum())
        n_out_of_gate = int(((~is_vc) & is_val_pop).sum())
        n_total_pop = int(is_val_pop.sum())

        # Exact cross-tab (action x valve_type)
        ct = pd.crosstab(
            act_norm.replace("", "<BLANK>"),
            val_norm.replace("", "<BLANK>"),
            margins=True,
        )
        _write_csv_output(ct, out_dir / f"{side}_action_vs_valve_crosstab.csv")

        # Out-of-gate record list (preserving raw & normalized values)
        for idx in df_norm.index[(~is_vc) & is_val_pop]:
            out_of_gate_rows.append({
                "side": side,
                "action_col": action_col,
                "valve_col": valve_col,
                "report_number": df_norm.at[idx, "REPORT_NUMBER"],
                "incident_year": df_norm.at[idx, "IYEAR"],
                "report_type": df_norm.at[idx, "REPORT_TYPE"],
                "observed_action_raw": df_raw.at[idx, action_col],
                "observed_action_normalized": df_norm.at[idx, action_col],
                "observed_valve_raw": df_raw.at[idx, valve_col],
                "observed_valve_normalized": df_norm.at[idx, valve_col],
            })

        # Breakdown by IYEAR
        for yr, g_idx in df_norm.groupby("IYEAR").groups.items():
            g_vc = is_vc.loc[g_idx]
            g_pop = is_val_pop.loc[g_idx]
            n_g_vc = int(g_vc.sum())
            n_g_vc_pop = int((g_vc & g_pop).sum())
            by_year_rows.append({
                "side": side,
                "incident_year": yr,
                "n_records": len(g_idx),
                "n_valve_closure": n_g_vc,
                "n_valve_closure_populated": n_g_vc_pop,
                "n_valve_closure_blank": n_g_vc - n_g_vc_pop,
                "pct_populated_given_vc": round(100.0 * n_g_vc_pop / n_g_vc, 2) if n_g_vc > 0 else None,
                "n_out_of_gate_populated": int(((~g_vc) & g_pop).sum()),
            })

        # Breakdown by REPORT_TYPE
        for rtype, g_idx in df_norm.groupby("REPORT_TYPE").groups.items():
            g_vc = is_vc.loc[g_idx]
            g_pop = is_val_pop.loc[g_idx]
            n_g_vc = int(g_vc.sum())
            n_g_vc_pop = int((g_vc & g_pop).sum())
            by_rtype_rows.append({
                "side": side,
                "report_type": rtype if rtype else "<BLANK>",
                "n_records": len(g_idx),
                "n_valve_closure": n_g_vc,
                "n_valve_closure_populated": n_g_vc_pop,
                "n_valve_closure_blank": n_g_vc - n_g_vc_pop,
                "pct_populated_given_vc": round(100.0 * n_g_vc_pop / n_g_vc, 2) if n_g_vc > 0 else None,
                "n_out_of_gate_populated": int(((~g_vc) & g_pop).sum()),
            })

        summary["valves"][side] = {
            "action_col": action_col,
            "valve_col": valve_col,
            "action_value_counts": act_norm.replace("", "<BLANK>").value_counts().to_dict(),
            "valve_type_value_counts_all": val_norm.replace("", "<BLANK>").value_counts().to_dict(),
            "n_valve_closure": n_vc,
            "n_total_valve_type_populated": n_total_pop,
            "n_valve_closure_and_populated": n_vc_pop,
            "n_valve_closure_and_blank": n_vc_blank,
            "pct_populated_given_valve_closure": round(100.0 * n_vc_pop / n_vc, 2) if n_vc > 0 else None,
            "n_out_of_gate_populated": n_out_of_gate,
            "out_of_gate_action_values": act_norm[(~is_vc) & is_val_pop].replace("", "<BLANK>").value_counts().to_dict(),
        }

    _write_csv_output(pd.DataFrame(out_of_gate_rows), out_dir / "valve_gate_out_of_gate_records.csv", index=False, quoting=csv.QUOTE_ALL)
    _write_csv_output(pd.DataFrame(by_year_rows).sort_values(["side", "incident_year"]), out_dir / "valve_gate_by_year.csv", index=False)
    _write_csv_output(pd.DataFrame(by_rtype_rows).sort_values(["side", "report_type"]), out_dir / "valve_gate_by_report_type.csv", index=False)
    _write_json_output(summary, out_dir / "valve_gate_audit_summary.json")

    manifest = {
        "project": "TP-Cause",
        "stage": "Layer 1 Valve Type Response-Gate Audit (A22c/A22f)",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {
            "python_version": sys.version,
            "platform": platform.platform(),
            "pandas_version": pd.__version__,
        },
        "input": input_meta,
        "outputs": sorted(p.name for p in out_dir.glob("*")),
    }
    _write_json_output(manifest, out_dir / "manifest.json")
    return summary


def main():
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_dir = OUTPUT_ROOT / f"tp_cause_valve_gate_audit_{run_id}"
    df_raw, df_norm, txt_sha256 = load_raw_strict(RAW_ZIP)
    input_meta = {
        "raw_zip": str(RAW_ZIP),
        "raw_zip_sha256": sha256_file(RAW_ZIP),
        "raw_txt_member": EXPECTED_TXT_MEMBER,
        "raw_txt_sha256": txt_sha256,
    }
    summary = audit_valve_gates(df_raw, df_norm, out_dir, input_meta)
    print(json.dumps(summary, indent=2))
    print(f"\n[OK] Audit outputs written to: {out_dir}")


if __name__ == "__main__":
    main()
