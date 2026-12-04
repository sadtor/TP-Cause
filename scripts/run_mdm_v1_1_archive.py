#!/usr/bin/env python3
"""Run the locked PHMSA archive through MDM v1.1 and the separately versioned Layer 3 v1.1/v1.2 pipeline.

All generated artifacts are written to a fresh directory outside the repository.
The raw archive is read-only and must match the exact locked ZIP and member digests.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
from typing import Any

from tp_cause import (io_guard, layer3_baseline, layer3_c1_nested_selection,
                      layer3_c2_shap_stability, layer3_diagnostics, layer3_model_upgrade,
                      layer3_model_upgrade_v1_2, mdm_builder)
from tp_cause.layer3_calibration import TEMPERATURE_GRID


def _write_json(path: Path, payload: dict[str, Any], *, output_root: Path, repository_root: Path) -> None:
    data = (json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    io_guard.safe_write_output(
        str(path), data, allowed_output_root=str(output_root),
        repository_root=str(repository_root),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, help="exact locked PHMSA ZIP archive")
    parser.add_argument("--output-root", required=True, help="new absolute output directory outside the repository")
    args = parser.parse_args()

    repository_root = Path(__file__).resolve().parents[1]
    archive = Path(args.archive).expanduser()
    if not archive.is_absolute():
        raise SystemExit("--archive must be an absolute path")
    output_root = Path(args.output_root).expanduser()
    if not output_root.is_absolute():
        raise SystemExit("--output-root must be an absolute path")

    profile = mdm_builder.PHMSA_SOURCE_PROFILE
    spec = io_guard.ExpectedArtifactSpec(
        artifact_name=str(profile["artifact_name"]),
        expected_size_bytes=int(profile["expected_size_bytes"]),
        expected_sha256=str(profile["expected_sha256"]),
        expected_kind="zip",
        member_name=str(profile["member_name"]),
        member_size_bytes=int(profile["member_size_bytes"]),
        member_sha256=str(profile["member_sha256"]),
        max_member_size_bytes=64 * 1024 * 1024,
        max_compression_ratio=25.0,
    )
    class_map_path = repository_root / "config" / "class_index_map.json"
    class_map = json.loads(class_map_path.read_text(encoding="utf-8"))

    layer2_dir, layer2_dir_audit = io_guard.create_output_directory(
        str(output_root / "layer2_mdm_v1_1"), repository_root=str(repository_root)
    )
    results_dir, results_dir_audit = io_guard.create_output_directory(
        str(output_root / "layer3_results"), repository_root=str(repository_root)
    )

    print("STAGE 1/5: Verify locked archive and build gate-aware MDM v1.1", flush=True)
    mdm = mdm_builder.build_option_a_from_archive(
        str(archive), archive_spec=spec, repository_root=str(repository_root),
        class_index_map=class_map,
    )
    mdm_write_audit = mdm_builder.write_option_a_build(
        mdm, output_root=str(layer2_dir), repository_root=str(repository_root)
    )
    quality = json.loads(mdm.artifacts["mdm_quality_report.json"].decode("utf-8"))
    manifest = json.loads(mdm.artifacts["mdm_schema_manifest.json"].decode("utf-8"))
    ready_fields = manifest["feature_sets"]["Option_A_READY"]
    missingness_totals = {
        state: sum(quality["missingness_counts"][field].get(state, 0)
                   for field in ready_fields)
        for state in quality["missingness_states"]
    }
    raw_blank_total = sum(
        missingness_totals[state]
        for state in ("ELIGIBLE_BUT_BLANK", "STRUCTURAL_NOT_APPLICABLE", "GATE_UNKNOWN_PARENT")
    )
    print(json.dumps({
        "stage": "MDM_V1_1_COMPLETED",
        "row_count": mdm.row_count,
        "partition_counts": dict(mdm.partition_counts),
        "missingness_totals": missingness_totals,
        "raw_blank_total": raw_blank_total,
        "gate_consistency_anomalies": quality["gate_consistency_anomaly_count"],
        "noncanonical_parent_values": quality["non_canonical_parent_value_count"],
        "layer2_artifact_count": len(mdm_write_audit),
    }, sort_keys=True), flush=True)

    print("STAGE 2/5: Fit Layer 3 baseline v1.1", flush=True)
    baseline = layer3_baseline.run_baseline(layer2_dir)
    baseline_path = results_dir / "layer3_baseline_v1_1.json"
    layer3_baseline.write_result(baseline, baseline_path, layer2_input_dir=layer2_dir)

    print("STAGE 3/5: Fit Layer 3 model upgrade v1.1", flush=True)
    upgrade = layer3_model_upgrade.run_upgrade(layer2_dir)
    upgrade_path = results_dir / "layer3_model_upgrade_v1_1.json"
    layer3_model_upgrade.write_upgrade_result(upgrade, upgrade_path, layer2_input_dir=layer2_dir)
    if hashlib.sha256(upgrade_path.read_bytes()).hexdigest() != "4ac7b12f2903eeaa4d5b6b26f31637afe5bf7b9ef35457519e192f5d010a9668":
        raise SystemExit("v1.1 JSON byte-identity preservation guard failed")

    print("STAGE 4/5: Run Layer 3 Model Upgrade v1.2 (expanding-window OOF + four model families)", flush=True)
    upgrade_v1_2 = layer3_model_upgrade_v1_2.run_upgrade(layer2_dir)
    upgrade_v1_2_path = results_dir / "layer3_model_upgrade_v1_2.json"
    layer3_model_upgrade_v1_2.write_upgrade_result(
        upgrade_v1_2, upgrade_v1_2_path, layer2_input_dir=layer2_dir
    )
    if hashlib.sha256(upgrade_v1_2_path.read_bytes()).hexdigest() != "1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c":
        raise SystemExit("v1.2 JSON byte-identity preservation guard failed")

    print("STAGE 5/6: Run authorized C1 nested selection and ECE", flush=True)
    v1_2_input_sha256 = hashlib.sha256(upgrade_v1_2_path.read_bytes()).hexdigest()
    c1_result = layer3_c1_nested_selection.run_c1(
        layer2_dir, upgrade_v1_2, v1_2_input_sha256=v1_2_input_sha256
    )
    c1_path = results_dir / "layer3_c1_nested_selection_v1_3.json"
    layer3_c1_nested_selection.write_c1_result(
        c1_result, c1_path, layer2_input_dir=layer2_dir
    )
    c1_sha256 = hashlib.sha256(c1_path.read_bytes()).hexdigest()
    if c1_sha256 != "6b361c1cd7dc137c6b6e38001fe9306f5bf50ab087faf18cc3627f391ec6881a":
        raise SystemExit("C1 v1.3 JSON byte-identity preservation guard failed")

    print("STAGE 6/7: Run authorized C2 TreeSHAP stability on locked Top-2", flush=True)
    c2_result = layer3_c2_shap_stability.run_c2(
        layer2_dir, upgrade_v1_2, c1_result,
        v1_2_input_sha256=v1_2_input_sha256, c1_input_sha256=c1_sha256,
    )
    c2_path = results_dir / "layer3_c2_shap_stability_v1_4.json"
    layer3_c2_shap_stability.write_c2_result(c2_result, c2_path, layer2_input_dir=layer2_dir)
    print(json.dumps({
        "stage": "C2_COMPLETED", "locked_top2_models": c2_result["locked_top2_models"],
        "refit_parity_verified": c2_result["refit_parity_verified"],
        "additivity_passed": c2_result["additivity"]["passed"],
    }, sort_keys=True), flush=True)
    print(json.dumps({
        "stage": "C1_COMPLETED",
        "selected_top2_models": c1_result["top2_selection_rule"]["selected_top2_models"],
        "nested_outer_oof_n": c1_result["nested_design"]["outer_oof_total"],
        "ece_partitions": list(c1_result["ece"]["partitions"]),
    }, sort_keys=True), flush=True)

    print("STAGE 6/6: Run MC1-MC5 Layer 3 revision diagnostics v1.1", flush=True)
    diagnostics = layer3_diagnostics.run_revision_diagnostics(layer2_dir)
    diagnostics_path = results_dir / "layer3_revision_diagnostics_v1_1.json"
    layer3_diagnostics.write_revision_diagnostics(
        diagnostics, diagnostics_path, layer2_input_dir=layer2_dir
    )

    output_files = [baseline_path, upgrade_path, upgrade_v1_2_path, c1_path, c2_path, diagnostics_path]
    summary = {
        "status": "COMPLETED",
        "source": {
            "archive_name": profile["artifact_name"],
            "acquisition_mode": os.environ.get("TP_CAUSE_SOURCE_MODE", "UNSPECIFIED"),
            "archive_size_bytes": profile["expected_size_bytes"],
            "archive_sha256": profile["expected_sha256"],
            "member_name": profile["member_name"],
            "member_size_bytes": profile["member_size_bytes"],
            "member_sha256": profile["member_sha256"],
            "verification": "IO Guard v1.1 exact archive and member digest verification",
        },
        "mdm_v1_1": {
            "rows": mdm.row_count,
            "partition_counts": dict(mdm.partition_counts),
            "missingness_states": quality["missingness_states"],
            "missingness_totals": missingness_totals,
            "raw_blank_total": raw_blank_total,
            "gate_consistency_anomalies": quality["gate_consistency_anomaly_count"],
            "noncanonical_parent_values": quality["non_canonical_parent_value_count"],
            "ready_fields": ready_fields,
            "model_feature_fields": manifest["feature_sets"]["model_feature_fields"],
            "artifact_count": len(mdm_write_audit),
        },
        "calibration_contract": {
            "module": "tp_cause.layer3_calibration",
            "candidate_temperature_grid": list(TEMPERATURE_GRID),
            "candidate_count": len(TEMPERATURE_GRID),
            "objective": "minimum probability-calibration negative log-likelihood",
            "tie_breaking": "first/lower grid value when losses differ by no more than 1e-14",
            "temperature_transform": "softmax(log(max(1e-15, p)) / T)",
            "boundary_hits_reported_by": "revision_diagnostics temperature bootstrap diagnostics",
        },
        "layer3": {
            "baseline": {
                "specification": baseline["specification"],
                "feature_count": baseline["feature_count"],
                "partition_counts": baseline["partition_counts"],
                "evaluation_partitions": list(baseline["evaluation"]),
            },
            "model_upgrade_v1_1": {
                "specification": upgrade["specification"],
                "feature_count": upgrade["feature_count"],
                "models": list(upgrade["models"]),
                "partition_counts": upgrade["partition_counts"],
            },
            "model_upgrade_v1_2": {
                "specification": upgrade_v1_2["specification"],
                "feature_count": upgrade_v1_2["final_feature_count"],
                "models": list(upgrade_v1_2["models"]),
                "oof_n": upgrade_v1_2["oof"]["observed_n"],
                "fold_count": len(upgrade_v1_2["fold_summaries"]),
                "partition_counts": upgrade_v1_2["partition_counts"],
            },
            "c1_nested_selection_v1_3": {
                "specification": c1_result["specification"],
                "selected_top2_models": c1_result["top2_selection_rule"]["selected_top2_models"],
                "nested_outer_oof_n": c1_result["nested_design"]["outer_oof_total"],
                "candidate_count": len(c1_result["candidate_models"]),
                "ece_partition_count": len(c1_result["ece"]["partitions"]),
                "output_sha256": hashlib.sha256(c1_path.read_bytes()).hexdigest(),
            },
            "c2_shap_stability_v1_4": {
                "specification": c2_result["specification"],
                "locked_top2_models": c2_result["locked_top2_models"],
                "refit_parity_verified": c2_result["refit_parity_verified"],
                "additivity_passed": c2_result["additivity"]["passed"],
                "output_sha256": hashlib.sha256(c2_path.read_bytes()).hexdigest(),
            },
            "revision_diagnostics": {
                "specification": diagnostics["specification"],
                "status": diagnostics["status"],
                "feature_count": diagnostics["feature_count"],
                "bootstrap_replicates": diagnostics["bootstrap_replicates"],
                "validation_split_sensitivity_replicates": diagnostics["validation_split_sensitivity"]["replicates"],
                "partition_counts": diagnostics["partition_counts"],
                "sidecar_state_counts_by_partition": diagnostics["raw_missingness_audit"]["sidecar_state_counts_by_partition"],
            },
        },
        "output_sha256": {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in output_files
        },
        "io_guard": {
            "layer2_directory": layer2_dir_audit.status,
            "results_directory": results_dir_audit.status,
            "layer2_publication_records": len(mdm_write_audit),
        },
        "output_paths": {
            "layer2": str(layer2_dir),
            "results": str(results_dir),
        },
    }
    _write_json(
        results_dir / "real_data_rerun_summary.json", summary,
        output_root=results_dir, repository_root=repository_root,
    )
    print(json.dumps({
        "status": "COMPLETED",
        "layer2_dir": str(layer2_dir),
        "results_dir": str(results_dir),
        "summary": str(results_dir / "real_data_rerun_summary.json"),
        "summary_sha256": hashlib.sha256(
            (results_dir / "real_data_rerun_summary.json").read_bytes()
        ).hexdigest(),
    }, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
