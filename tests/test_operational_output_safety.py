"""Runtime regression tests for legacy Layer 1 ZIP publication.

The tests execute the production writer functions extracted from each script's AST,
without importing their data-processing dependencies or running the analytical pipeline.
"""
import ast
import hashlib
import json
import tempfile
import unittest
import zipfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace


GENERATORS = (
    "05_Scripts/other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_2.py",
    "05_Scripts/other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_3.py",
    "05_Scripts/other_audit_scripts/regenerate_tp_cause_layer1_batches_v2_4.py",
)


def load_writer(script_path, raw_zip):
    source = Path(script_path).read_text(encoding="utf-8")
    tree = ast.parse(source, filename=script_path)
    node = next(
        item for item in tree.body
        if isinstance(item, ast.FunctionDef) and item.name == "write_zip_from_dict"
    )
    module = ast.Module(body=[node], type_ignores=[])
    namespace = {
        "Path": Path,
        "pd": SimpleNamespace(__version__="test-fixture"),
        "json": json,
        "zipfile": zipfile,
        "datetime": datetime,
        "timezone": timezone,
        "RAW_ZIP": raw_zip,
        "EXPECTED_RAW_TXT_MEMBER": "fixture.txt",
        "sha256_bytes": lambda value: hashlib.sha256(value).hexdigest(),
        "sha256_file": lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest(),
    }
    exec(compile(module, script_path, "exec"), namespace)
    return namespace["write_zip_from_dict"]


class ZipWriterSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.raw_zip = self.root / "source.zip"
        self.raw_zip.write_bytes(b"synthetic source archive")

    def tearDown(self):
        self.temp.cleanup()

    def test_all_generators_publish_valid_zip_and_refuse_overwrite(self):
        for script in GENERATORS:
            with self.subTest(script=script):
                writer = load_writer(script, self.raw_zip)
                destination = self.root / (Path(script).stem + ".zip")
                writer(destination, {"fixture.txt": b"first payload"}, "a" * 64)
                original = destination.read_bytes()
                self.assertTrue(zipfile.is_zipfile(destination))
                with zipfile.ZipFile(destination) as archive:
                    self.assertIn("fixture.txt", archive.namelist())
                    self.assertIn("manifest.json", archive.namelist())
                    self.assertEqual(archive.read("fixture.txt"), b"first payload")
                with self.assertRaises(FileExistsError):
                    writer(destination, {"fixture.txt": b"replacement"}, "b" * 64)
                self.assertEqual(destination.read_bytes(), original)

    def test_all_generators_refuse_symlink_destination(self):
        for script in GENERATORS:
            with self.subTest(script=script):
                writer = load_writer(script, self.raw_zip)
                target = self.root / (Path(script).stem + "-target.zip")
                target.write_bytes(b"protected target")
                link = self.root / (Path(script).stem + "-link.zip")
                link.symlink_to(target)
                with self.assertRaises(FileExistsError):
                    writer(link, {"fixture.txt": b"replacement"}, "c" * 64)
                self.assertEqual(target.read_bytes(), b"protected target")
                self.assertTrue(link.is_symlink())


if __name__ == "__main__":
    unittest.main()
