#!/usr/bin/env python3
"""
TP-Cause Layer 1 — Reproducible Regeneration of Missing Audit Packages (v2.4)
=============================================================================
Closes all v2.1 audit findings:
  1. Strict raw TSV row-length check BEFORE DataFrame/ZIP creation (aborts with RAW_STRUCTURE_INVALID on any mismatch).
  2. Exact inner member validation (`incident_gas_transmission_gathering_jan2010_present.txt`), unique header check,
     exact 621 named columns check, and required-columns check.
  3. Eliminates catch-all `else -> Set C` in Parts A-C: explicit `SET_C_PART_A_POST_EVENT` set; any unclassified
     column is assigned `PENDING_REVIEW` (`temporal_class='UNRESOLVED_TEMPORAL_CLASS'`, `decision_status='UNAUDITED_PENDING_REVIEW'`).
  4. Official 4-way `ITEM_INVOLVED` classification (`PIPE`, `NON_PIPE`, `UNKNOWN_OR_BLANK`, `UNRECOGNIZED_VALUE`)
     using the explicit PHMSA official item vocabulary.
  5. Produces exact 8-column executable DAG (`parts_A_C_dependency_DAG_v2.csv`, `QUOTE_ALL`) with canonical `gate_rule`
     and `edge_approval_status` compatible with `reconcile_layer1_unified_v4_4.py`.
  6. Records BOTH `raw_zip_sha256` and `raw_txt_sha256` in each ZIP manifest.

Outputs:
  - tp_cause_audit_batch1.zip
  - tp_cause_audit_batch2_ABC_v2.zip
"""

import csv
import hashlib
import io
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

RAW_ZIP = Path("incident_gas_transmission_gathering_jan2010_present.zip")
EXPECTED_RAW_TXT_MEMBER = "incident_gas_transmission_gathering_jan2010_present.txt"
EXPECTED_NAMED_COLS_N = 621

REQUIRED_RAW_COLS = {
    "IYEAR", "REPORT_NUMBER", "REPORT_TYPE", "ON_OFF_SHORE", "PIPE_FACILITY_TYPE",
    "SYSTEM_PART_INVOLVED", "ITEM_INVOLVED", "INSTALLATION_YEAR", "MANUFACTURED_YEAR",
    "CLASS_LOCATION_TYPE", "INVESTIGATION_STATUS", "EMPLOYEE_DRUG_TEST_IND",
    "CAUSE", "COLLECTED_DATA_IND", "EXTRNL_COR_GALVANIC_IND", "PREPARER_NAME", "NARRATIVE",
}

OFFICIAL_NON_PIPE_ITEMS = {
    "COMPRESSOR",
    "COOLER OR HEATER",
    "DEHYDRATOR/DRIER/TREATER/SCRUBBER",
    "DRAIN LINES",
    "ESD SYSTEM, BUT EXCLUDING PRODUCT DRAIN LINES AND TUBING",
    "FILTER/STRAINER/SEPARATOR",
    "FLANGE ASSEMBLY",
    "HOT TAP EQUIPMENT",
    "INSTRUMENTATION",
    "METER",
    "ODORIZATION SYSTEM",
    "OTHER",
    "PULSATION BOTTLE OR DRIP/DRIP COLLECTION DEVICE",
    "REGULATOR/CONTROL VALVE",
    "REPAIR SLEEVE OR CLAMP",
    "SCRAPER/PIG TRAP",
    "TAP FITTING(STOPPLE, THREAD-O-RING, WELD-O-LET, ETC.)",
    "TUBING",
    "UNDERGROUND GAS STORAGE OR CAVERN",
    "VALVE",
    "WELD/FUSION, INCLUDING HEAT-AFFECTED ZONE",
}

SET_C_PART_A_POST_EVENT = {
    "UNINTENTIONAL_RELEASE", "INTENTIONAL_RELEASE", "ACCOMPANYING_LIQUID",
    "FATALITY_IND", "NUM_EMP_FATALITIES", "NUM_CONTR_FATALITIES", "NUM_ER_FATALITIES",
    "NUM_WORKER_FATALITIES", "NUM_GP_FATALITIES", "FATAL",
    "INJURY_IND", "NUM_EMP_INJURIES", "NUM_CONTR_INJURIES", "NUM_ER_INJURIES",
    "NUM_WORKER_INJURIES", "NUM_GP_INJURIES", "INJURE",
    "SHUTDOWN_DUE_ACCIDENT_IND", "SHUTDOWN_EXPLAIN", "SHUTDOWN_DATETIME",
    "RESTART_DATETIME", "STILL_SHUTDOWN_IND",
    "COMMUNICATION_STATE_FED_IND", "PARTY_INITIATED_COMMUNICATION", "INITIAL_RESPONDER_COM_DATETIME",
    "IGNITE_IND", "IGNITE_DATETIME", "HOW_EXTINGUISHED", "GAS_CONSUMED_BY_FIRE_IN_MCF",
    "EXPLODE_IND", "UPSTREAM_ACTION_TAKEN", "UPSTREAM_VALVE_CLOSE_DATETIME",
    "DOWNSTREAM_ACTION_TAKEN", "DOWNSTREAM_VLV_CLOSE_DATETIME",
    "NUM_PUB_EVACUATED", "INCIDENT_IDENTIFIED_DATETIME", "ON_SITE_DATETIME",
    "CONFIRMED_DISCOVERY_DATETIME",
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


def canonical_gate_rule(parent: str, child: str, operator: str, expected_values: str) -> str:
    op = operator.strip().lower()
    p = parent.strip()
    c = child.strip()
    vals = [v.strip() for v in expected_values.split("|") if v.strip()]
    if op == "in":
        if len(vals) == 1:
            return f"{p} == '{vals[0]}'"
        joined = ", ".join(f"'{v}'" for v in vals)
        return f"{p} in {{{joined}}}"
    if op == "not_in":
        joined = ", ".join(f"'{v}'" for v in vals)
        return f"{p} not in {{{joined}}}"
    if op == "is_blank":
        return f"{p} is BLANK"
    if op == "is_not_blank":
        return f"{p} is NOT BLANK"
    if op == "mutual_exclusion_blank":
        joined = ", ".join(f"'{v}'" for v in vals)
        return f"{p} in {{{joined}}} => {c} must be BLANK"
    if op == "none":
        return f"SEMANTIC_REFERENCE({p} -> {c})"
    raise ValueError(f"Unsupported operator: {op}")


def cramers_v(x: pd.Series, y: pd.Series) -> float:
    ct = pd.crosstab(x.fillna("__BLANK__"), y.fillna("__BLANK__"))
    if ct.shape[0] < 2 or ct.shape[1] < 2:
        return np.nan
    chi2 = chi2_contingency(ct, correction=False)[0]
    n = ct.sum().sum()
    min_dim = min(ct.shape) - 1
    return float(np.sqrt(chi2 / (n * min_dim))) if n > 0 and min_dim > 0 else np.nan


def status_k_u_b(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip().str.upper()
    is_blank = series.isna() | (s == "") | (s == "NAN")
    is_unk = s.isin(["UNKNOWN", "UNK", "UNKNOWN/OTHER"])
    return pd.Series(np.where(is_blank, "BLANK", np.where(is_unk, "UNKNOWN", "KNOWN")), index=series.index)


def classify_item_4way(item_series: pd.Series) -> pd.Series:
    """Official 4-way classification: PIPE, NON_PIPE, UNKNOWN_OR_BLANK, UNRECOGNIZED_VALUE."""
    norm = item_series.astype(str).map(normalize_cell).str.upper()
    out = []
    for val in norm:
        if val in {"", "UNKNOWN", "UNK", "UNKNOWN/OTHER", "NAN"}:
            out.append("UNKNOWN_OR_BLANK")
        elif val == "PIPE":
            out.append("PIPE")
        elif val in OFFICIAL_NON_PIPE_ITEMS:
            out.append("NON_PIPE")
        else:
            out.append("UNRECOGNIZED_VALUE")
    return pd.Series(out, index=item_series.index)


def parse_raw_tsv_strict(raw_bytes: bytes):
    """Parse raw TSV bytes with strict header and row-length checks. Aborts on ANY mismatch."""
    txt_sha256 = sha256_bytes(raw_bytes)
    text = raw_bytes.decode("cp1252")
    reader = csv.reader(io.StringIO(text), delimiter="\t", quoting=csv.QUOTE_NONE)
    rows = list(reader)
    if not rows:
        raise ValueError("RAW_STRUCTURE_INVALID: Raw TSV file is empty.")

    header = rows[0]
    expected_len = len(header)
    named_indices = [i for i, h in enumerate(header) if h.strip() != ""]
    trailing_empty = [i for i, h in enumerate(header) if h.strip() == ""]
    named_cols = [header[i].strip() for i in named_indices]

    dup_cols = pd.Series(named_cols)[pd.Series(named_cols).duplicated()].tolist()
    if dup_cols:
        raise ValueError(f"RAW_STRUCTURE_INVALID: Duplicate header columns detected: {dup_cols}")
    if len(named_cols) != EXPECTED_NAMED_COLS_N:
        raise ValueError(
            f"RAW_STRUCTURE_INVALID: Expected {EXPECTED_NAMED_COLS_N} named columns, found {len(named_cols)}."
        )
    missing_req = sorted(REQUIRED_RAW_COLS - set(named_cols))
    if missing_req:
        raise KeyError(f"RAW_STRUCTURE_INVALID: Missing required raw columns: {missing_req}")

    bad_rows = []
    for record_number, r in enumerate(rows[1:], start=2):
        if len(r) != expected_len:
            bad_rows.append((record_number, len(r), expected_len))
    if bad_rows:
        raise RuntimeError(
            f"RAW_STRUCTURE_INVALID: {len(bad_rows)} record(s) have column count != {expected_len} "
            f"(first 5 [record_number, observed, expected]: {bad_rows[:5]}). Aborting before generating any audit ZIP."
        )

    records = [[normalize_cell(r[i]) for i in named_indices] for r in rows[1:]]
    df = pd.DataFrame(records, columns=named_cols, dtype=str)
    df["IYEAR_NUM"] = pd.to_numeric(df["IYEAR"], errors="coerce")
    return df, named_cols, trailing_empty, txt_sha256


def load_raw_phmsa(zip_path: Path):
    if not zip_path.exists():
        raise FileNotFoundError(
            f"Raw archive not found: {zip_path.resolve()}\n"
            "Place this script next to incident_gas_transmission_gathering_jan2010_present.zip."
        )
    with zipfile.ZipFile(zip_path, "r") as zf:
        members = zf.namelist()
        if EXPECTED_RAW_TXT_MEMBER not in members:
            raise FileNotFoundError(
                f"Expected exact member '{EXPECTED_RAW_TXT_MEMBER}' not found in {zip_path}. "
                f"Available members: {members}"
            )
        raw_bytes = zf.read(EXPECTED_RAW_TXT_MEMBER)

    df, named_cols, trailing_empty, txt_sha256 = parse_raw_tsv_strict(raw_bytes)
    return df, named_cols, trailing_empty, EXPECTED_RAW_TXT_MEMBER, txt_sha256


def write_zip_from_dict(zip_path: Path, files_dict: dict[str, bytes], raw_txt_sha256: str, generator_version: str = "v2.3"):
    manifest_files = {}
    for fname, content in sorted(files_dict.items()):
        manifest_files[fname] = {"bytes": len(content), "sha256": sha256_bytes(content)}
    manifest = {
        "project": "TP-Cause",
        "archive": zip_path.name,
        "generator_version": generator_version,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "raw_zip": RAW_ZIP.name,
        "raw_zip_sha256": sha256_file(RAW_ZIP),
        "raw_txt_member": EXPECTED_RAW_TXT_MEMBER,
        "raw_txt_sha256": raw_txt_sha256,
        "pandas_version": pd.__version__,
        "layer1_locked": False,
        "files": manifest_files,
    }
    files_dict["manifest.json"] = json.dumps(manifest, indent=2).encode("utf-8")
    import os
    import tempfile

    destination = zip_path.expanduser()
    if not destination.is_absolute():
        destination = destination.absolute()
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(f"Refusing to overwrite existing ZIP output: {destination}")
    if not destination.parent.is_dir():
        raise FileNotFoundError(f"ZIP output parent directory does not exist: {destination.parent}")
    fd, temporary_name = tempfile.mkstemp(prefix=".tp-cause-zip-", suffix=".tmp", dir=str(destination.parent))
    os.close(fd)
    temporary = Path(temporary_name)
    try:
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fname, content in sorted(files_dict.items()):
                zf.writestr(fname, content)
        # Hard-link publication is atomic and refuses an existing destination.
        os.link(temporary, destination)
    except FileExistsError:
        raise FileExistsError(f"Refusing to overwrite existing ZIP output: {destination}")
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass
    print(f"[OK] Wrote {destination} ({len(files_dict)} files, sha256={sha256_file(destination)[:16]}...)")


def build_batch1(df: pd.DataFrame, named_cols: list[str], raw_txt_sha256: str):
    idx_e11 = named_cols.index("INVESTIGATION_STATUS")
    idx_f = named_cols.index("EMPLOYEE_DRUG_TEST_IND")
    idx_g = named_cols.index("CAUSE")
    idx_j = named_cols.index("COLLECTED_DATA_IND")
    idx_k = named_cols.index("EXTRNL_COR_GALVANIC_IND")
    idx_i = named_cols.index("PREPARER_NAME")
    idx_h = named_cols.index("NARRATIVE")

    section_slices = [
        ("Part E (E11)", named_cols[idx_e11:idx_f]),
        ("Part G", named_cols[idx_g:idx_j]),
        ("Part J", named_cols[idx_j:idx_k]),
        ("Part K", named_cols[idx_k:idx_i]),
        ("Part I", named_cols[idx_i:idx_h]),
        ("Part H", [named_cols[idx_h]]),
    ]

    rows = []
    n_total = len(df)
    for part, cols in section_slices:
        for col in cols:
            s = df[col].str.strip()
            nonblank_mask = s != ""
            n_nonblank = int(nonblank_mask.sum())
            pct_missing = round(100.0 * (n_total - n_nonblank) / n_total, 2)
            yrs = df.loc[nonblank_mask, "IYEAR_NUM"].dropna()
            first_yr = int(yrs.min()) if len(yrs) else ""
            last_yr = int(yrs.max()) if len(yrs) else ""
            n_uniq = int(s[nonblank_mask].nunique())

            if col == "CAUSE":
                t_cls, risk, dec, status = "target", "TARGET_VARIABLE", "TARGET", "locked_target"
            elif col == "CAUSE_DETAILS":
                t_cls, risk, dec, status = "post-event", "DIRECT_TARGET_SUBCAUSE", "EXCLUDE", "resolved_exclude"
            elif part == "Part G":
                t_cls, risk, dec, status = "post-event", "DIRECT_CAUSE_LEAKAGE", "EXCLUDE", "resolved_exclude"
            elif part == "Part J":
                t_cls = "pre-event_cause_gated"
                risk = "TARGET_DEPENDENT_REPORTING_LEAKAGE"
                dec = "EXCLUDE"
                status = "resolved_exclude_target_dependent_reporting_gate"
            elif part == "Part K":
                t_cls, risk, dec, status = "post-event", "POST_RCA_CONTRIBUTING_FACTOR", "SET_C_POST_EVENT", "resolved_set_c"
            elif part == "Part E (E11)":
                t_cls, risk, dec, status = "post-event", "POST_EVENT_CONTROLLER_INVESTIGATION", "SET_C_POST_EVENT", "resolved_set_c"
            elif part == "Part H":
                t_cls, risk, dec, status = "post-event", "HARD_TEXT_LEAKAGE", "EXCLUDE", "resolved_exclude"
            else:
                t_cls, risk, dec, status = "metadata", "ADMIN_PII_METADATA", "EXCLUDE", "resolved_exclude"

            rows.append({
                "field": col,
                "form_part": part,
                "n_nonblank": n_nonblank,
                "pct_missing": pct_missing,
                "n_unique_nonblank": n_uniq,
                "first_year": first_yr,
                "last_year": last_yr,
                "temporal_class": t_cls,
                "leakage_risk": risk,
                "set_assignment": dec,
                "decision_status": status,
            })

    audit_df = pd.DataFrame(rows)
    part_j = audit_df[audit_df["form_part"] == "Part J"]
    if len(part_j) != 95:
        raise RuntimeError(f"Part J contract violation: expected exactly 95 fields, found {len(part_j)}.")
    if not (
        (part_j["temporal_class"] == "pre-event_cause_gated").all()
        and (part_j["set_assignment"] == "EXCLUDE").all()
        and (part_j["decision_status"] == "resolved_exclude_target_dependent_reporting_gate").all()
    ):
        raise RuntimeError("Part J contract violation: one or more of the 95 fields do not carry the approved exclusion triple.")
    empty_cols = [c for c in named_cols if (df[c].str.strip() == "").all()]

    key_checks = {
        "n_records": n_total,
        "n_named_columns": len(named_cols),
        "n_completely_empty_columns": len(empty_cols),
        "batch1_audited_columns_n": len(audit_df),
        "INVESTIGATION_STATUS_counts": df["INVESTIGATION_STATUS"].str.strip().value_counts().to_dict(),
        "STILL_UNDER_INVEST_IND_counts": df["STILL_UNDER_INVEST_IND"].str.strip().replace("", "BLANK").value_counts().to_dict(),
        "UNKNOWN_SUBTYPE_counts": df["UNKNOWN_SUBTYPE"].str.strip().replace("", "BLANK").value_counts().to_dict(),
        "OTHER_TYPE_counts": df["OTHER_TYPE"].str.strip().replace("", "BLANK").value_counts().to_dict(),
        "REPORT_TYPE_counts": df["REPORT_TYPE"].str.strip().value_counts().to_dict(),
    }

    readme = (
        "TP-Cause Semantic Audit - Batch 1 (v2.4 Reproducible Regeneration)\n"
        "==================================================================\n"
        "Covers Parts G, J, K, E11 (controller investigation), H (Narrative), and I (Preparer/Authorizer).\n"
        "Uses canonical controlled vocabulary and strict raw row-length validation.\n"
        "Layer 1 remains unlocked until full unified reconciliation and human review.\n"
    )

    files_dict = {
        "semantic_audit_batch1_G_J_K_E_H.csv": audit_df.to_csv(index=False).encode("utf-8"),
        "batch1_key_checks.json": json.dumps(key_checks, indent=2).encode("utf-8"),
        "README_batch1.txt": readme.encode("utf-8"),
    }
    write_zip_from_dict(Path("tp_cause_audit_batch1.zip"), files_dict, raw_txt_sha256, generator_version="v2.4")


def build_batch2_abc_v2(df: pd.DataFrame, named_cols: list[str], raw_txt_sha256: str):
    idx_b = named_cols.index("ON_OFF_SHORE")
    idx_c = named_cols.index("PIPE_FACILITY_TYPE")
    idx_d = named_cols.index("CLASS_LOCATION_TYPE")

    part_a_cols = named_cols[:idx_b]
    part_b_cols = named_cols[idx_b:idx_c]
    part_c_cols = named_cols[idx_c:idx_d]

    SET_A_CLEAN = {
        "ON_OFF_SHORE", "SYSTEM_PART_INVOLVED", "PIPE_FACILITY_TYPE",
        "COMMODITY_RELEASED_TYPE", "FEDERAL", "LOCATION_TYPE",
        "CROSSING", "BRIDGE_CROSSING_IND", "BRIDGE_TYPE",
        "RAILROAD_CROSSING_IND", "RAILROAD_TYPE", "ROAD_CROSSING_IND", "ROAD_TYPE",
        "WATER_CROSSING_IND", "WATER_TYPE", "WATER_DEPTH", "WATER_SUBTYPE", "CROSSING_100_FEET",
        "OFF_WATER_DEPTH", "OFF_ACCIDENT_ORIGIN", "OFFSHORE_STATE_ABBREVIATION",
        "OFFSHORE_COUNTY_NAME", "OCS_TYPE", "OFF_AREA_ACCIDENT_TYPE",
        "ONSHORE_STATE_ABBREVIATION",
    }
    SET_A_SPATIAL_CONDITIONAL = {
        "LOCATION_LATITUDE", "LOCATION_LONGITUDE", "ONSHORE_COUNTY_NAME",
        "ONSHORE_CITY_NAME", "ONSHORE_POSTAL_CODE",
    }
    ERA_SHIFT_EXCLUDE = {"TIME_ZONE", "DAYLIGHT_SAVINGS_IND", "STATUS_WHEN_IDENTIFIED"}
    ID_ADMIN_EXCLUDE = {
        "REPORT_RECEIVED_DATE", "IYEAR", "REPORT_NUMBER", "SUPPLEMENTAL_NUMBER",
        "REPORT_TYPE", "OPERATOR_ID", "NAME", "OPERATOR_STREET_ADDRESS",
        "OPERATOR_CITY_NAME", "OPERATOR_STATE_ABBREVIATION", "OPERATOR_POSTAL_CODE",
        "LOCAL_DATETIME", "NRC_RPT_NUM", "NRC_RPT_DATETIME", "ADDITIONAL_NRC_REPORT_NUMBERS",
        "DESIGNATED_LOCATION", "DESIGNATED_NAME", "PIPE_FAC_NAME", "SEGMENT_NAME",
        "WATER_NAME", "OFF_INSTATE_AREA", "OFF_INSTATE_BLOCK", "OFF_OCS_AREA", "OFF_OCS_BLOCK",
    }
    SET_B_B10 = {"INCIDENT_AREA_TYPE", "INCIDENT_AREA_SUBTYPE", "DEPTH_OF_COVER", "OTHER_UNDERGROUND_FACILITIES"}
    SET_B_C3_C5 = {
        "ITEM_INVOLVED", "MATERIAL_INVOLVED", "INSTALLATION_YEAR", "MANUFACTURED_YEAR",
        "PIPE_TYPE", "PIPE_DIAMETER", "PUDDLE_WELD_IND", "PIPE_WALL_THICKNESS", "PIPE_SMYS",
        "PIPE_SPECIFICATION", "PIPE_SEAM_TYPE", "PIPE_MANUFACTURER", "PIPE_COATING_TYPE",
        "COATING_APPLIED_IND", "WELD_SUBTYPE", "DIFFERENT_GIRTH_WELD_IND",
        "DIFF_GIRTH_WELD_WALL_THICKNESS", "DIFF_GIRTH_WELD_SMYS", "DIFF_GIRTH_WELD_SPECIFICATION",
        "DIFF_GIRTH_WELD_SEAM_TYPE", "DIFF_GIRTH_WELD_MANUFACTURER", "DIFF_GIRTH_WELD_COATING_TYPE",
        "DIFF_GIRTH_WELD_CTNG_APPLD_IND", "VALVE_TYPE", "VALVE_MAINLINE_TYPE", "VALVE_MANUFACTURER",
        "TUBING_MATERIAL", "TUBING_TYPE",
    }
    PLASTIC_SPARSE_EXCLUDE = {
        "PLASTIC_TYPE", "PLASTIC_DETAILS", "PLASTIC_SDR", "WT_PLASTIC",
        "WT_PLASTIC_UNKNOWN_IND", "MATERIAL_PE_PIPE_CODE", "PLASTIC_PE_UNKNOWN_IND",
    }
    SET_B_EXPLORATORY_C6 = {
        "RELEASE_TYPE", "PUNCTURE_AXIAL", "PUNCTURE_CIRCUM",
        "LEAK_TYPE", "LEAK_TYPE_OTHER", "RUPTURE_ORIENT", "RUPTURE_LENGTH", "RUPTURE_WIDTH",
    }

    n_total = len(df)
    rows = []
    for part, cols in [("Part A", part_a_cols), ("Part B", part_b_cols), ("Part C", part_c_cols)]:
        for col in cols:
            s = df[col].str.strip()
            nonblank = s != ""
            n_nb = int(nonblank.sum())
            yrs = df.loc[nonblank, "IYEAR_NUM"].dropna()
            f_yr = int(yrs.min()) if len(yrs) else ""
            l_yr = int(yrs.max()) if len(yrs) else ""

            if col.endswith("_DETAILS") or col.endswith("_DETAIL"):
                t_cls, s_asgn, ev, era, d_stat = "mixed_free_text", "EXCLUDE", "not_established", "FALSE", "resolved_exclude_free_text"
            elif col in ERA_SHIFT_EXCLUDE:
                t_cls, s_asgn, ev, era, d_stat = "at-event_or_era", "EXCLUDE_ERA_SHIFT", "not_established", "TRUE", "resolved_exclude_891_block"
            elif col in ID_ADMIN_EXCLUDE:
                t_cls, s_asgn, ev, era, d_stat = "metadata", "EXCLUDE", "not_established", "FALSE", "resolved_exclude_id_admin"
            elif col in PLASTIC_SPARSE_EXCLUDE:
                t_cls, s_asgn, ev, era, d_stat = "pre-event_gated", "EXCLUDE", "not_established", "FALSE", "resolved_exclude_plastic_n3"
            elif col in SET_A_CLEAN:
                ev_b = "GIS_context_conceptual" if part == "Part B" else "asset_register_conceptual"
                t_cls, s_asgn, ev, era, d_stat = "pre-event", "SET_A_CANDIDATE", ev_b, "FALSE", "pending_final_lock"
            elif col in SET_A_SPATIAL_CONDITIONAL:
                t_cls, s_asgn, ev, era, d_stat = "pre-event", "SET_A_CONDITIONAL", "GIS_context_conceptual", "FALSE", "conditional_spatial_generalization"
            elif col in SET_B_B10:
                t_cls, s_asgn, ev, era, d_stat = "field_observed_as_found", "SET_B_CANDIDATE", "not_established", "FALSE", "resolved_set_b_as_found"
            elif col in SET_B_C3_C5:
                t_cls, s_asgn, ev, era, d_stat = "field_observed_or_c3_gated", "SET_B_CANDIDATE", "not_established", "FALSE", "resolved_set_b_c3_missingness_gate"
            elif col in SET_B_EXPLORATORY_C6:
                t_cls, s_asgn, ev, era, d_stat = "at-event_failure_mode", "SET_B_EXPLORATORY", "not_established", "FALSE", "audited_exploratory_leakage_warning"
            elif col in SET_C_PART_A_POST_EVENT:
                t_cls, s_asgn, ev, era, d_stat = "post-event", "SET_C_POST_EVENT", "not_established", "FALSE", "resolved_set_c_consequence_response"
            else:
                t_cls, s_asgn, ev, era, d_stat = "UNRESOLVED_TEMPORAL_CLASS", "PENDING_REVIEW", "not_established", "FALSE", "UNAUDITED_PENDING_REVIEW"

            rows.append({
                "field": col,
                "form_part": part,
                "n_nonblank": n_nb,
                "pct_nonblank": round(100.0 * n_nb / n_total, 2),
                "first_year": f_yr,
                "last_year": l_yr,
                "temporal_class": t_cls,
                "set_assignment": s_asgn,
                "set_A_evidence_basis": ev,
                "availability_evidence_at_t1": (
                    "engineering_plausible_unverified" if s_asgn.startswith("SET_A") else "not_available_or_post_event"
                ),
                "actual_known_time_in_report_lifecycle": "unidentifiable_from_snapshot",
                "era_shift_flag": era,
                "decision_status": d_stat,
            })

    abc_df = pd.DataFrame(rows)

    c4_st = status_k_u_b(df["INSTALLATION_YEAR"])
    c5_st = status_k_u_b(df["MANUFACTURED_YEAR"])
    pipe_group = classify_item_4way(df["ITEM_INVOLVED"])
    unrecognized_items = sorted(df.loc[pipe_group == "UNRECOGNIZED_VALUE", "ITEM_INVOLVED"].unique().tolist())

    def _safe_known_pct(st_series: pd.Series, grp_label: str):
        sub = st_series[pipe_group == grp_label]
        return round(100.0 * (sub == "KNOWN").mean(), 2) if len(sub) > 0 else np.nan

    c4_c5_summary = pd.DataFrame([
        {
            "field": "INSTALLATION_YEAR",
            "n_pipe": int((pipe_group == "PIPE").sum()),
            "n_nonpipe": int((pipe_group == "NON_PIPE").sum()),
            "n_unknown_or_blank": int((pipe_group == "UNKNOWN_OR_BLANK").sum()),
            "n_unrecognized_value": int((pipe_group == "UNRECOGNIZED_VALUE").sum()),
            "unrecognized_values": "|".join(unrecognized_items),
            "cramers_v_vs_item_all": round(cramers_v(c4_st, df["ITEM_INVOLVED"]), 4),
            "cramers_v_vs_pipe_4way": round(cramers_v(c4_st, pipe_group), 4),
            "pipe_known_pct": _safe_known_pct(c4_st, "PIPE"),
            "nonpipe_known_pct": _safe_known_pct(c4_st, "NON_PIPE"),
            "unknown_or_blank_known_pct": _safe_known_pct(c4_st, "UNKNOWN_OR_BLANK"),
            "unrecognized_known_pct": _safe_known_pct(c4_st, "UNRECOGNIZED_VALUE"),
        },
        {
            "field": "MANUFACTURED_YEAR",
            "n_pipe": int((pipe_group == "PIPE").sum()),
            "n_nonpipe": int((pipe_group == "NON_PIPE").sum()),
            "n_unknown_or_blank": int((pipe_group == "UNKNOWN_OR_BLANK").sum()),
            "n_unrecognized_value": int((pipe_group == "UNRECOGNIZED_VALUE").sum()),
            "unrecognized_values": "|".join(unrecognized_items),
            "cramers_v_vs_item_all": round(cramers_v(c5_st, df["ITEM_INVOLVED"]), 4),
            "cramers_v_vs_pipe_4way": round(cramers_v(c5_st, pipe_group), 4),
            "pipe_known_pct": _safe_known_pct(c5_st, "PIPE"),
            "nonpipe_known_pct": _safe_known_pct(c5_st, "NON_PIPE"),
            "unknown_or_blank_known_pct": _safe_known_pct(c5_st, "UNKNOWN_OR_BLANK"),
            "unrecognized_known_pct": _safe_known_pct(c5_st, "UNRECOGNIZED_VALUE"),
        },
    ])

    c4_by_item = pd.crosstab(df["ITEM_INVOLVED"], c4_st).add_prefix("C4_")
    c5_by_item = pd.crosstab(df["ITEM_INVOLVED"], c5_st).add_prefix("C5_")
    c4_c5_audit = pd.concat([c4_by_item, c5_by_item], axis=1).reset_index()

    ac_dag_specs = [
        ("SYSTEM_PART_INVOLVED", "ON_OFF_SHORE", "semantic_reference", "none", "", "PHMSA F7100.2 Rev 9/2023 B1 (auto-populated from A14)", "APPROVED_ACTIVE"),
        *[("ON_OFF_SHORE", c, "hard_gate", "in", "ONSHORE", "PHMSA F7100.2 Rev 9/2023 B2-B11", "APPROVED_ACTIVE") for c in [
            "ONSHORE_STATE_ABBREVIATION", "ONSHORE_POSTAL_CODE", "ONSHORE_CITY_NAME", "ONSHORE_COUNTY_NAME",
            "DESIGNATED_LOCATION", "DESIGNATED_NAME", "FEDERAL", "LOCATION_TYPE",
            "INCIDENT_AREA_TYPE", "CROSSING"
        ]],
        *[("ON_OFF_SHORE", c, "hard_gate", "in", "OFFSHORE", "PHMSA F7100.2 Rev 9/2023 B12-B14", "APPROVED_ACTIVE") for c in [
            "OFF_WATER_DEPTH", "OFF_ACCIDENT_ORIGIN", "OFF_AREA_ACCIDENT_TYPE"
        ]],
        *[("OFF_ACCIDENT_ORIGIN", c, "hard_gate", "in", "IN STATE WATERS", "PHMSA F7100.2 Rev 9/2023 B13", "APPROVED_ACTIVE") for c in [
            "OFFSHORE_STATE_ABBREVIATION", "OFF_INSTATE_AREA", "OFF_INSTATE_BLOCK", "OFFSHORE_COUNTY_NAME"
        ]],
        *[("OFF_ACCIDENT_ORIGIN", c, "hard_gate", "in", "ON THE OUTER CONTINENTAL SHELF (OCS)", "PHMSA F7100.2 Rev 9/2023 B13", "APPROVED_ACTIVE") for c in [
            "OCS_TYPE", "OFF_OCS_AREA", "OFF_OCS_BLOCK"
        ]],
        ("INCIDENT_AREA_TYPE", "INCIDENT_AREA_SUBTYPE", "hard_gate", "in", "UNDERGROUND|ABOVEGROUND|TRANSITION AREA", "PHMSA F7100.2 Rev 9/2023 B10", "APPROVED_ACTIVE"),
        ("INCIDENT_AREA_SUBTYPE", "INCIDENT_AREA_DETAILS", "hard_gate", "in", "OTHER", "PHMSA F7100.2 Rev 9/2023 B10", "APPROVED_ACTIVE"),
        ("INCIDENT_AREA_TYPE", "DEPTH_OF_COVER", "hard_gate", "in", "UNDERGROUND", "PHMSA F7100.2 Rev 9/2023 B10a", "APPROVED_ACTIVE"),
        ("INCIDENT_AREA_TYPE", "OTHER_UNDERGROUND_FACILITIES", "hard_gate", "in", "UNDERGROUND", "PHMSA F7100.2 Rev 9/2023 B10b", "APPROVED_ACTIVE"),
        *[("CROSSING", c, "hard_gate", "in", "YES", "PHMSA F7100.2 Rev 9/2023 B11", "APPROVED_ACTIVE") for c in [
            "BRIDGE_CROSSING_IND", "RAILROAD_CROSSING_IND", "ROAD_CROSSING_IND", "WATER_CROSSING_IND"
        ]],
        ("BRIDGE_CROSSING_IND", "BRIDGE_TYPE", "hard_gate", "in", "YES", "PHMSA F7100.2 Rev 9/2023 B11", "APPROVED_ACTIVE"),
        ("RAILROAD_CROSSING_IND", "RAILROAD_TYPE", "hard_gate", "in", "YES", "PHMSA F7100.2 Rev 9/2023 B11", "APPROVED_ACTIVE"),
        ("ROAD_CROSSING_IND", "ROAD_TYPE", "hard_gate", "in", "YES", "PHMSA F7100.2 Rev 9/2023 B11", "APPROVED_ACTIVE"),
        *[("WATER_CROSSING_IND", c, "hard_gate", "in", "YES", "PHMSA F7100.2 Rev 9/2023 B11", "APPROVED_ACTIVE") for c in [
            "WATER_TYPE", "WATER_NAME", "WATER_DEPTH", "WATER_SUBTYPE", "CROSSING_100_FEET"
        ]],
        ("ITEM_INVOLVED", "PIPE_TYPE", "hard_gate", "in", "PIPE", "PHMSA F7100.2 Rev 9/2023 C3", "APPROVED_ACTIVE"),
        ("ITEM_INVOLVED", "PUDDLE_WELD_IND", "hard_gate", "in", "PIPE", "PHMSA F7100.2 Rev 9/2023 C3", "APPROVED_ACTIVE"),
        *[("ITEM_INVOLVED", c, "hard_gate", "in", "PIPE|WELD/FUSION, INCLUDING HEAT-AFFECTED ZONE", "PHMSA F7100.2 Rev 9/2023 C3a-h", "APPROVED_ACTIVE") for c in [
            "PIPE_DIAMETER", "PIPE_WALL_THICKNESS", "PIPE_SMYS", "PIPE_SPECIFICATION",
            "PIPE_SEAM_TYPE", "PIPE_SEAM_DETAILS", "PIPE_MANUFACTURER",
            "PIPE_COATING_TYPE", "PIPE_COATING_DETAILS", "COATING_APPLIED_IND"
        ]],
        *[("ITEM_INVOLVED", c, "hard_gate", "in", "WELD/FUSION, INCLUDING HEAT-AFFECTED ZONE", "PHMSA F7100.2 Rev 9/2023 C3", "APPROVED_ACTIVE") for c in [
            "WELD_SUBTYPE", "WELD_DETAILS", "DIFFERENT_GIRTH_WELD_IND"
        ]],
        ("ITEM_INVOLVED", "VALVE_TYPE", "hard_gate", "in", "VALVE", "PHMSA F7100.2 Rev 9/2023 C3", "APPROVED_ACTIVE"),
        ("ITEM_INVOLVED", "TUBING_MATERIAL", "hard_gate", "in", "TUBING", "PHMSA F7100.2 Rev 9/2023 C3t", "APPROVED_ACTIVE"),
        ("ITEM_INVOLVED", "TUBING_TYPE", "hard_gate", "in", "TUBING", "PHMSA F7100.2 Rev 9/2023 C3u", "APPROVED_ACTIVE"),
        ("ITEM_INVOLVED", "ITEM_INVOLVED_DETAILS", "hard_gate", "in", "OTHER", "PHMSA F7100.2 Rev 9/2023 C3", "APPROVED_ACTIVE"),
        *[("MATERIAL_INVOLVED", c, "hard_gate", "in", "CARBON STEEL", "PHMSA F7100.2 Rev 9/2023 C3b-h", "APPROVED_ACTIVE") for c in [
            "PIPE_WALL_THICKNESS", "PIPE_SMYS", "PIPE_SPECIFICATION", "PIPE_SEAM_TYPE",
            "PIPE_MANUFACTURER", "PIPE_COATING_TYPE", "COATING_APPLIED_IND"
        ]],
        *[("MATERIAL_INVOLVED", c, "hard_gate", "in", "PLASTIC", "PHMSA F7100.2 Rev 9/2023 C3i-k", "APPROVED_ACTIVE") for c in [
            "PLASTIC_TYPE", "PLASTIC_DETAILS", "PLASTIC_SDR", "WT_PLASTIC",
            "WT_PLASTIC_UNKNOWN_IND", "MATERIAL_PE_PIPE_CODE", "PLASTIC_PE_UNKNOWN_IND"
        ]],
        ("VALVE_TYPE", "VALVE_MAINLINE_TYPE", "hard_gate", "in", "MAINLINE", "PHMSA F7100.2 Rev 9/2023 C3", "APPROVED_ACTIVE"),
        ("VALVE_MAINLINE_TYPE", "VALVE_MAINLINE_DETAILS", "hard_gate", "in", "OTHER", "PHMSA F7100.2 Rev 9/2023 C3", "APPROVED_ACTIVE"),
        ("VALVE_TYPE", "VALVE_MANUFACTURER", "hard_gate", "in", "MAINLINE", "PHMSA F7100.2 Rev 9/2023 C3s", "APPROVED_ACTIVE"),
        ("ITEM_INVOLVED", "INSTALLATION_YEAR", "semantic_reference", "none", "", "PHMSA F7100.2 Rev 9/2023 C4; c4_c5_item_missingness_summary", "APPROVED_ACTIVE"),
        ("ITEM_INVOLVED", "MANUFACTURED_YEAR", "semantic_reference", "none", "", "PHMSA F7100.2 Rev 9/2023 C5; c4_c5_item_missingness_summary", "APPROVED_ACTIVE"),
        ("RELEASE_TYPE", "PUNCTURE_AXIAL", "hard_gate", "in", "MECHANICAL PUNCTURE", "PHMSA F7100.2 Rev 9/2023 C6", "APPROVED_ACTIVE"),
        ("RELEASE_TYPE", "PUNCTURE_CIRCUM", "hard_gate", "in", "MECHANICAL PUNCTURE", "PHMSA F7100.2 Rev 9/2023 C6", "APPROVED_ACTIVE"),
        ("RELEASE_TYPE", "LEAK_TYPE", "hard_gate", "in", "LEAK", "PHMSA F7100.2 Rev 9/2023 C6", "APPROVED_ACTIVE"),
        ("LEAK_TYPE", "LEAK_TYPE_OTHER", "hard_gate", "in", "OTHER", "PHMSA F7100.2 Rev 9/2023 C6", "APPROVED_ACTIVE"),
        ("RELEASE_TYPE", "RUPTURE_ORIENT", "hard_gate", "in", "RUPTURE", "PHMSA F7100.2 Rev 9/2023 C6", "APPROVED_ACTIVE"),
        ("RUPTURE_ORIENT", "RUPTURE_DETAILS", "hard_gate", "in", "OTHER", "PHMSA F7100.2 Rev 9/2023 C6", "APPROVED_ACTIVE"),
        ("RELEASE_TYPE", "RUPTURE_LENGTH", "hard_gate", "in", "RUPTURE", "PHMSA F7100.2 Rev 9/2023 C6", "APPROVED_ACTIVE"),
        ("RELEASE_TYPE", "RUPTURE_WIDTH", "hard_gate", "in", "RUPTURE", "PHMSA F7100.2 Rev 9/2023 C6", "APPROVED_ACTIVE"),
        ("RELEASE_TYPE", "RELEASE_TYPE_DETAILS", "hard_gate", "in", "OTHER", "PHMSA F7100.2 Rev 9/2023 C6", "APPROVED_ACTIVE"),
    ]
    dag_cols = [
        "parent", "child", "relation_type", "gate_operator",
        "gate_expected_values", "gate_rule", "evidence_basis", "edge_approval_status",
    ]
    dag_rows = [
        [p, c, rt, op, ev, canonical_gate_rule(p, c, op, ev), eb, st]
        for (p, c, rt, op, ev, eb, st) in ac_dag_specs
    ]
    dag_df = pd.DataFrame(dag_rows, columns=dag_cols)

    mmd_lines = ["flowchart TD"]
    for _, r in dag_df.iterrows():
        arrow = "-->" if r["relation_type"] == "hard_gate" else "-.->"
        mmd_lines.append(f"    {r['parent']} {arrow} {r['child']}")
    mmd_text = "\n".join(mmd_lines) + "\n"

    readme = (
        "TP-Cause Parts A-C Semantic Audit v2 (v2.3 Reproducible Regeneration)\n"
        "=====================================================================\n"
        "- Strict raw row-length and exact TXT member validation.\n"
        "- Unclassified columns default to PENDING_REVIEW (never Set C).\n"
        "- Official 4-way ITEM_INVOLVED classification (PIPE / NON_PIPE / UNKNOWN_OR_BLANK / UNRECOGNIZED_VALUE).\n"
        "- Exact 8-column executable DAG with canonical gate_rule and edge_approval_status.\n"
    )

    files_dict = {
        "parts_A_C_semantic_audit_v2.csv": abc_df.to_csv(index=False).encode("utf-8"),
        "parts_A_C_dependency_DAG_v2.csv": dag_df.to_csv(index=False, quoting=csv.QUOTE_ALL).encode("utf-8"),
        "parts_A_C_dependency_DAG_v2.mmd": mmd_text.encode("utf-8"),
        "c4_c5_item_missingness_audit.csv": c4_c5_audit.to_csv(index=False).encode("utf-8"),
        "c4_c5_item_missingness_summary.csv": c4_c5_summary.to_csv(index=False).encode("utf-8"),
        "README_v2.txt": readme.encode("utf-8"),
    }
    write_zip_from_dict(Path("tp_cause_audit_batch2_ABC_v2.zip"), files_dict, raw_txt_sha256)


def main():
    df, named_cols, trailing_empty, txt_name, raw_txt_sha256 = load_raw_phmsa(RAW_ZIP)
    print(f"Loaded {txt_name}: {len(df)} rows x {len(named_cols)} named cols (trailing empty: {trailing_empty})")
    build_batch1(df, named_cols, raw_txt_sha256)
    print("Done. Batch 1 regenerated with Part J exclusion (v2.4); stage the byte-verified v2.3 Batch 2 artifact separately.")


if __name__ == "__main__":
    main()
