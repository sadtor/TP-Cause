"""Synthetic tests for Layer 1 atomic CSV/JSON publication helpers."""
from __future__ import annotations

import ast
import io
import json
import sys
import tempfile
import unittest
from types import SimpleNamespace
from pathlib import Path
from unittest import mock


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tp_cause import io_guard

SCRIPTS = [
    "05_Scripts/reconcile_layer1_unified_v4_5.py",
    "05_Scripts/reconcile_layer1_unified_v4_6.py",
    "05_Scripts/reconcile_layer1_unified_v4_7.py",
    "05_Scripts/reconcile_layer1_unified_v4_9.py",
    "05_Scripts/audit_valve_type_gates_2071.py",
]


def load_helpers(script_path: Path, repository_root: Path, output_root: Path):
    tree = ast.parse(script_path.read_text(encoding="utf-8"), filename=str(script_path))
    selected = [
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name in {"_write_csv_output", "_write_json_output", "_publish_self_test_report"}
    ]
    names = {node.name for node in selected}
    if not {"_write_csv_output", "_write_json_output"}.issubset(names):
        raise AssertionError(f"publication helpers missing from {script_path}")
    module = ast.Module(body=selected, type_ignores=[])
    namespace = {
        "Path": Path, "pd": SimpleNamespace(DataFrame=object), "io": io, "json": json,
        "io_guard": io_guard, "_REPOSITORY_ROOT": repository_root, 
        "OUTPUT_ROOT": output_root, "RUN_ID": "synthetic-run",
    }
    exec(compile(module, str(script_path), "exec"), namespace)
    return namespace


class TestLayer1OutputPublication(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="tp-cause-layer1-publication-")
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.output = self.root / "output"
        self.output.mkdir()
        self.script_root = Path(__file__).resolve().parents[1]

    def tearDown(self):
        self.temp.cleanup()

    def test_all_five_scripts_publish_csv_and_json_without_replacement(self):
        for relative in SCRIPTS:
            with self.subTest(script=relative):
                helpers = load_helpers(self.script_root / relative, self.repo, self.output)
                csv_path = self.output / (Path(relative).stem + ".csv")
                json_path = self.output / (Path(relative).stem + ".json")

                class SyntheticFrame:
                    def to_csv(self, buffer, **kwargs):
                        buffer.write("field,value\nalpha,1\nbeta,2\n")

                helpers["_write_csv_output"](SyntheticFrame(), csv_path, index=False)
                original_csv = csv_path.read_bytes()
                self.assertIn(b"alpha,1", original_csv)
                with self.assertRaises(io_guard.OutputExistsError):
                    helpers["_write_csv_output"](SyntheticFrame(), csv_path, index=False)
                self.assertEqual(csv_path.read_bytes(), original_csv)

                helpers["_write_json_output"]({"status": "complete"}, json_path)
                original_json = json_path.read_bytes()
                self.assertEqual(json.loads(original_json), {"status": "complete"})
                with self.assertRaises(io_guard.OutputExistsError):
                    helpers["_write_json_output"]({"status": "replacement"}, json_path)
                self.assertEqual(json_path.read_bytes(), original_json)

    def test_manifest_is_last_publication_in_each_producing_function(self):
        for relative in SCRIPTS:
            with self.subTest(script=relative):
                tree = ast.parse((self.script_root / relative).read_text(encoding="utf-8"))
                manifest_sites = []
                for node in tree.body:
                    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        continue
                    calls = [
                        call for call in ast.walk(node)
                        if isinstance(call, ast.Call)
                        and isinstance(call.func, ast.Name)
                        and call.func.id in {"_write_csv_output", "_write_json_output"}
                    ]
                    for call in calls:
                        if (call.func.id == "_write_json_output" and call.args
                                and isinstance(call.args[0], ast.Name)
                                and call.args[0].id == "manifest"):
                            later = [item for item in calls if item.lineno > call.lineno]
                            self.assertFalse(later, f"publication occurs after manifest in {relative}")
                            manifest_sites.append(call.lineno)
                self.assertTrue(manifest_sites, f"manifest publication not found in {relative}")

    def test_self_test_report_uses_atomic_external_publication(self):
        for relative in SCRIPTS[1:4]:
            with self.subTest(script=relative):
                helpers = load_helpers(self.script_root / relative, self.repo, self.output)
                publish = helpers["_publish_self_test_report"]
                label = "selftest_" + Path(relative).stem\n                destination = publish({"passed": True}, None, label)
                self.assertEqual(destination, self.output / (label + "_synthetic-run") / "test_report.json")
                self.assertEqual(json.loads(destination.read_bytes()), {"passed": True})
                with self.assertRaises(io_guard.OutputExistsError):
                    publish({"passed": False}, None, label)
                with self.assertRaises(ValueError):
                    publish({"passed": True}, "relative-report.json", "selftest")

    def test_serialization_failure_publishes_no_partial_file(self):
        script = self.script_root / SCRIPTS[0]
        helpers = load_helpers(script, self.repo, self.output)
        destination = self.output / "serialization-failure.csv"

        class BrokenFrame:
            def to_csv(self, buffer, **kwargs):
                buffer.write("partial")
                raise RuntimeError("synthetic serialization failure")

        with self.assertRaises(RuntimeError):
            helpers["_write_csv_output"](BrokenFrame(), destination, index=False)
        self.assertFalse(destination.exists())

    def test_publication_failure_leaves_no_destination(self):
        script = self.script_root / SCRIPTS[0]
        helpers = load_helpers(script, self.repo, self.output)
        destination = self.output / "publication-failure.json"
        with mock.patch.object(io_guard, "safe_write_output", side_effect=io_guard.AtomicWriteError("synthetic failure")):
            with self.assertRaises(io_guard.AtomicWriteError):
                helpers["_write_json_output"]({"status": "complete"}, destination)
        self.assertFalse(destination.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
