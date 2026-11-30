#!/usr/bin/env python3
"""Run the owner-authorized MC1–MC5 Layer 3 revision diagnostics."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from tp_cause.layer3_diagnostics import run_revision_diagnostics, write_revision_diagnostics


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", required=True, help="existing read-only Layer 2 MDM directory")
    parser.add_argument("--output", required=True, help="new JSON output path outside Layer 2")
    parser.add_argument("--class-map", default=None)
    args = parser.parse_args()
    result = run_revision_diagnostics(args.input_dir, args.class_map)
    write_revision_diagnostics(result, args.output, layer2_input_dir=args.input_dir)
    payload = Path(args.output).read_bytes()
    print("#############")
    print("STATUS: COMPLETED")
    print("OUTPUT:", Path(args.output).resolve())
    print("SIZE_BYTES:", len(payload))
    print("SHA256:", hashlib.sha256(payload).hexdigest())
    print("PARTITIONS:", json.dumps(result["partition_counts"], sort_keys=True))
    print("MODELS:", ",".join(result["models"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
