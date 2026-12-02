"""Synthetic-only tests for TP-Cause Layer 3 Baseline v1.

No PHMSA data or existing Layer 2 output directory is opened or modified.
Run from repository root:
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -p 'test_layer3_baseline.py' -v
"""
import csv
import json
import tempfile
import unittest
from pathlib import Path

from tp_cause.gate_policy import classify_blank_target_state
from tp_cause.layer3_baseline import (
    READY_FIELDS, MODEL_FEATURE_FIELDS, PRIMARY_SET_A_ALL, PARTITION_YEARS,
    FeatureIsolationError, Layer3Error, PartitionIntegrityError, _validation_split,
    _conformal_quantile, load_dataset, run_baseline, write_result,
)

CLASS_ROWS = [
    ("EQUIPMENT FAILURE", "C01", 0),
    ("CORROSION FAILURE", "C02", 1),
    ("MATERIAL FAILURE OF PIPE OR WELD", "C03", 2),
    ("EXCAVATION DAMAGE", "C04", 3),
    ("NATURAL FORCE DAMAGE", "C05", 4),
    ("INCORRECT OPERATION", "C06", 5),
    ("OTHER OUTSIDE FORCE DAMAGE", "C07", 6),
    ("OTHER INCIDENT CAUSE", "C08", 7),
]

def _write_csv(path, headers, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=headers, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _fixture(root, per_partition=32):
    root.mkdir(parents=True, exist_ok=True)
    class_map_path = root / "class_index_map.json"
    class_map_path.write_text(json.dumps({
        "mapping_version": "1.0", "target_field": "CAUSE",
        "classes": [{"raw_value": raw, "id": cid, "index": idx}
                    for raw, cid, idx in CLASS_ROWS],
    }), encoding="utf-8")

    meta = ["REPORT_NUMBER", "IYEAR", "PARTITION", "CAUSE_RAW", "CAUSE_ID", "CAUSE_INDEX"]
    primary_headers = meta + list(PRIMARY_SET_A_ALL)
    manifest_headers = meta + ["FEATURE_VIEW"]
    missing_headers = ["REPORT_NUMBER", "SOURCE_FIELD", "RAW_VALUE", "MISSINGNESS_STATE"]
    primary, manifest, missing, gate_context = [], [], [], []
    row_counter = 0
    for partition, (start, end) in PARTITION_YEARS.items():
        partition_n = per_partition[partition] if isinstance(per_partition, dict) else per_partition
        for i in range(partition_n):
            row_counter += 1
            raw, class_id, class_index = CLASS_ROWS[i % 8]
            year = start + (i % (end - start + 1))
            key = f"SYN-{partition}-{i:03d}"
            values = {
                "MOP_PSIG": str(500 + i), "PIR_RADIUS": str(100 + i),
                "OFF_WATER_DEPTH": str(i + 1), "WATER_DEPTH": "UNKNOWN" if i % 7 == 0 else str(i + 2),
                "ONSHORE_STATE_ABBREVIATION": "TX" if i % 2 else "OK",
                "OFFSHORE_STATE_ABBREVIATION": "CA", "OFFSHORE_COUNTY_NAME": f"County-{i % 4}",
                "FEDERAL": "YES" if i % 2 else "NO",
                "LOCATION_TYPE": "OPERATOR-CONTROLLED PROPERTY",
                "CROSSING": "YES" if i % 3 else "NO",
                "PIPE_FACILITY_TYPE": "INTERSTATE" if i % 2 else "INTRASTATE",
                "CLASS_LOCATION_TYPE": f"CLASS {1 + i % 4} LOCATION",
                "PRESSURE_RESTRICTION_IND": "NO" if i % 2 else "YES",
            }
            if i % 5 == 0:
                values["OFFSHORE_COUNTY_NAME"] = ""
            row = {name: "" for name in primary_headers}
            row.update({
                "REPORT_NUMBER": key, "IYEAR": str(year), "PARTITION": partition,
                "CAUSE_RAW": raw, "CAUSE_ID": class_id, "CAUSE_INDEX": str(class_index),
            })
            row.update(values)
            row["ON_OFF_SHORE"] = "ONSHORE"
            parents = {
                "ON_OFF_SHORE": "ONSHORE", "OFF_ACCIDENT_ORIGIN": "",
                "CROSSING": values["CROSSING"], "WATER_CROSSING_IND": "",
                "NOT_FLAMMABLE_IND": "",
            }
            gate_context.append({"REPORT_NUMBER": key, "PARTITION": partition, **parents})
            primary.append(row)
            manifest.append({
                "REPORT_NUMBER": key, "IYEAR": str(year), "PARTITION": partition,
                "CAUSE_RAW": raw, "CAUSE_ID": class_id, "CAUSE_INDEX": str(class_index),
                "FEATURE_VIEW": "A",
            })
            for field in READY_FIELDS:
                value = values[field]
                missing.append({
                    "REPORT_NUMBER": key, "SOURCE_FIELD": field, "RAW_VALUE": value,
                    "MISSINGNESS_STATE": (classify_blank_target_state(field, parents)
                        if value == "" else "OBSERVED_VALID"),
                })
    _write_csv(root / "mdm_primary_set_a.csv", primary_headers, primary)
    _write_csv(root / "mdm_row_manifest.csv", manifest_headers, manifest)
    _write_csv(root / "mdm_missingness.csv", missing_headers, missing)
    _write_csv(root / "mdm_gate_parent_context.csv",
               ["REPORT_NUMBER", "PARTITION", "ON_OFF_SHORE", "OFF_ACCIDENT_ORIGIN",
                "CROSSING", "WATER_CROSSING_IND", "NOT_FLAMMABLE_IND"], gate_context)
    return class_map_path, primary, manifest


class Layer3ArtifactContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "mdm"
        self.class_map_path, self.primary, self.manifest = _fixture(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def test_exact_five_partition_integrity(self):
        data = load_dataset(self.root, self.class_map_path, enforce_locked_counts=False)
        self.assertEqual(set(data["partition_counts"]), set(PARTITION_YEARS))
        self.assertEqual(data["input_row_count"], 5 * 32)
        for row in data["records"]:
            self.assertEqual(row["partition"], next(
                name for name, (lo, hi) in PARTITION_YEARS.items()
                if lo <= row["year"] <= hi
            ))

    def test_locked_real_partition_counts_are_enforced(self):
        counts = {"Train": 985, "Validation": 377, "Test_1": 247,
                  "Test_2": 374, "Partial_2026": 88}
        exact_root = Path(self.temp.name) / "exact_mdm"
        exact_map, _, _ = _fixture(exact_root, per_partition=counts)
        data = load_dataset(exact_root, exact_map, enforce_locked_counts=True)
        self.assertEqual(data["partition_counts"], counts)
        self.assertEqual(data["input_row_count"], 2071)

    def test_primary_artifact_schema_is_exact_and_features_are_13_ready_only(self):
        data = load_dataset(self.root, self.class_map_path, enforce_locked_counts=False)
        self.assertEqual(data["ready_fields"], list(READY_FIELDS))
        self.assertEqual(data["feature_fields"], list(MODEL_FEATURE_FIELDS))
        self.assertEqual(len(data["feature_fields"]), 12)
        self.assertNotIn("CROSSING", data["feature_fields"])
        self.assertTrue(all(set(r["features"]) == set(MODEL_FEATURE_FIELDS) for r in data["records"]))
        # Candidate/blocked fields exist in the 33-column Layer 2 artifact,
        # but their cell values never enter the returned modeling records.
        primary_path = self.root / "mdm_primary_set_a.csv"
        headers = list(self.primary[0])
        rows = [dict(x) for x in self.primary]
        for row in rows:
            row["RAILROAD_TYPE"] = "CANDIDATE_SENTINEL_MUST_NOT_BE_USED"
        _write_csv(primary_path, headers, rows)
        isolated = load_dataset(self.root, self.class_map_path, enforce_locked_counts=False)
        self.assertTrue(all("RAILROAD_TYPE" not in row["features"] for row in isolated["records"]))
        self.assertTrue(all(set(row["features"]) == set(MODEL_FEATURE_FIELDS) for row in isolated["records"]))

    def test_temporal_manifest_mismatch_fails_closed(self):
        manifest_path = self.root / "mdm_row_manifest.csv"
        rows = [dict(x) for x in self.manifest]
        rows[0]["PARTITION"] = "Test_2"
        _write_csv(manifest_path, list(rows[0]), rows)
        with self.assertRaises(PartitionIntegrityError):
            load_dataset(self.root, self.class_map_path, enforce_locked_counts=False)

    def test_validation_split_is_disjoint_and_repeatable(self):
        data = load_dataset(self.root, self.class_map_path, enforce_locked_counts=False)
        val = [r for r in data["records"] if r["partition"] == "Validation"]
        p1, c1 = _validation_split(val)
        p2, c2 = _validation_split(val)
        self.assertEqual([r["key"] for r in p1], [r["key"] for r in p2])
        self.assertEqual([r["key"] for r in c1], [r["key"] for r in c2])
        self.assertFalse(set(r["key"] for r in p1) & set(r["key"] for r in c1))
        self.assertEqual(set(r["key"] for r in p1 + c1), set(r["key"] for r in val))

    def test_conformal_finite_sample_quantile(self):
        self.assertAlmostEqual(_conformal_quantile([0.1, 0.2, 0.3, 0.4], 0.2), 0.4)
        self.assertEqual(_conformal_quantile([0.1, 0.2], 0.01), float("inf"))


class Layer3DeterminismAndLeakageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "mdm"
        self.class_map_path, _, _ = _fixture(self.root, per_partition=32)

    def tearDown(self):
        self.temp.cleanup()

    def test_deterministic_metrics_and_conformal_sets(self):
        first = run_baseline(self.root, self.class_map_path, enforce_locked_counts=False)
        second = run_baseline(self.root, self.class_map_path, enforce_locked_counts=False)
        self.assertEqual(first, second)
        self.assertFalse(any(name.endswith("_IS_BLANK") for name in first["feature_names"]))
        self.assertFalse(any("__UNSEEN_OR_BLANK__" in name for name in first["feature_names"]))
        self.assertFalse(any(name == "CROSSING" or name.startswith("CROSSING==") for name in first["feature_names"]))
        self.assertEqual(first["feature_fields"], list(MODEL_FEATURE_FIELDS))
        self.assertEqual(set(first["evaluation"]), {"Test_1", "Test_2", "Partial_2026"})
        for partition in ("Test_1", "Test_2", "Partial_2026"):
            for model in ("logistic", "empirical_prior"):
                result = first["evaluation"][partition][model]
                self.assertEqual(result["n"], 32)
                self.assertIn("macro_f1", result)
                self.assertIn("log_loss", result)
                self.assertEqual(set(result["conformal"]), {"0.01", "0.05", "0.1"})

    def test_result_writer_rejects_layer2_output_directory(self):
        result = {"synthetic": True}
        with self.assertRaises(Layer3Error):
            write_result(result, self.root / "must_not_be_written.json",
                         layer2_input_dir=self.root)
        external = Path(self.temp.name) / "layer3-results" / "baseline.json"
        write_result(result, external, layer2_input_dir=self.root)
        self.assertTrue(external.is_file())
        original = external.read_bytes()
        with self.assertRaises(Layer3Error):
            write_result({"synthetic": "replacement"}, external, layer2_input_dir=self.root)
        self.assertEqual(external.read_bytes(), original)
        target = Path(self.temp.name) / "layer3-results" / "target.json"
        target.write_text("protected", encoding="utf-8")
        link = target.parent / "linked.json"
        link.symlink_to(target)
        with self.assertRaises(Layer3Error):
            write_result(result, link, layer2_input_dir=self.root)
        self.assertEqual(target.read_text(encoding="utf-8"), "protected")
        self.assertFalse((self.root / "must_not_be_written.json").exists())

    def test_calibration_design_excludes_evaluation_partitions(self):
        result = run_baseline(self.root, self.class_map_path, enforce_locked_counts=False)
        design = result["calibration_design"]
        self.assertEqual(design["model_fit"], "Train only")
        self.assertEqual(design["test_partitions_used_for_fit_calibration_or_quantiles"], [])
        self.assertFalse(design["partial_2026_pooled"])
        self.assertGreater(design["validation_probability_calibration_n"], 0)
        self.assertGreater(design["validation_conformal_calibration_n"], 0)
        probability_keys = set(design["probability_calibration_report_numbers"])
        conformal_keys = set(design["conformal_calibration_report_numbers"])
        self.assertFalse(probability_keys & conformal_keys)
        self.assertEqual(len(probability_keys), design["validation_probability_calibration_n"])
        self.assertEqual(len(conformal_keys), design["validation_conformal_calibration_n"])
        self.assertTrue(all(k.startswith("SYN-Validation-") for k in probability_keys | conformal_keys))


if __name__ == "__main__":
    unittest.main()
