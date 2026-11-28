"""Synthetic-only regression tests for Stage 3 positional PHMSA header parsing."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "audits"))

import stage3_train_serialization_audit as stage3


def synthetic_header():
    names = list(stage3.LOCKED_FIELDS) + ["IYEAR"]
    names.extend(
        f"SYNTHETIC_COLUMN_{index:03d}"
        for index in range(stage3.NAMED_HEADER_COLUMNS - len(names))
    )
    names.insert(17, "")
    names.insert(401, "   ")
    assert len(names) == stage3.PHYSICAL_HEADER_POSITIONS
    return names


def replace_synthetic_name(header, replacement):
    result = list(header)
    index = next(i for i, name in enumerate(result) if name.startswith("SYNTHETIC_COLUMN_"))
    result[index] = replacement
    return result


class TestStage3PositionalHeaderContract(unittest.TestCase):
    def test_two_unnamed_positions_are_preserved_without_names(self):
        header = synthetic_header()
        index, blank_positions = stage3.validate_header(header)
        self.assertEqual(len(header), 623)
        self.assertEqual(len(index), 621)
        self.assertEqual(blank_positions, (17, 401))
        for field in ("IYEAR",) + stage3.LOCKED_FIELDS:
            self.assertEqual(index[field], header.index(field))
        self.assertNotIn("", index)
        self.assertNotIn("Unnamed: 0", index)
        self.assertNotIn("Unnamed: 1", index)

    def test_duplicate_nonblank_named_header_is_rejected(self):
        header = replace_synthetic_name(synthetic_header(), "SYNTHETIC_COLUMN_001")
        with self.assertRaisesRegex(RuntimeError, "duplicate nonblank"):
            stage3.validate_header(header)

    def test_duplicate_after_header_whitespace_stripping_is_rejected(self):
        # Preserve the original IYEAR and create a second physical name that
        # normalizes to IYEAR only after the validator strips whitespace.
        header = replace_synthetic_name(synthetic_header(), " IYEAR ")
        with self.assertRaisesRegex(RuntimeError, "duplicate nonblank"):
            stage3.validate_header(header)

    def test_whitespace_padded_header_names_are_stripped_before_mapping(self):
        header = synthetic_header()
        header[header.index("IYEAR")] = "  IYEAR  "
        target = stage3.LOCKED_FIELDS[0]
        header[header.index(target)] = f"  {target}  "
        index, blank_positions = stage3.validate_header(header)
        self.assertEqual(index["IYEAR"], header.index("  IYEAR  "))
        self.assertEqual(index[target], header.index(f"  {target}  "))
        self.assertEqual(blank_positions, (17, 401))

    def test_missing_required_primary_set_a_field_is_rejected(self):
        missing = stage3.LOCKED_FIELDS[-1]
        header = replace_synthetic_name(synthetic_header(), "SYNTHETIC_REPLACEMENT")
        header[header.index(missing)] = "SYNTHETIC_REPLACEMENT_2"
        with self.assertRaisesRegex(RuntimeError, "missing required locked columns"):
            stage3.validate_header(header)

    def test_ragged_rows_are_rejected(self):
        with self.assertRaisesRegex(RuntimeError, "expected 623"):
            stage3.validate_row_width(["x"] * 622)
        with self.assertRaisesRegex(RuntimeError, "expected 623"):
            stage3.validate_row_width(["x"] * 624)
        stage3.validate_row_width([""] * 623)

    def test_duplicate_iyear_column_is_rejected(self):
        header = replace_synthetic_name(synthetic_header(), "IYEAR")
        with self.assertRaisesRegex(RuntimeError, "duplicate nonblank"):
            stage3.validate_header(header)

    def test_duplicate_primary_set_a_column_is_rejected(self):
        duplicate = stage3.LOCKED_FIELDS[0]
        header = replace_synthetic_name(synthetic_header(), duplicate)
        with self.assertRaisesRegex(RuntimeError, "duplicate nonblank"):
            stage3.validate_header(header)

    def test_header_width_and_named_column_counts_are_locked(self):
        header = synthetic_header()
        with self.assertRaisesRegex(RuntimeError, "physical positions"):
            stage3.validate_header(header[:-1])
        too_many_blanks = list(header)
        too_many_blanks[0] = ""
        with self.assertRaisesRegex(RuntimeError, "unnamed positions"):
            stage3.validate_header(too_many_blanks)


if __name__ == "__main__":
    unittest.main(verbosity=2)
