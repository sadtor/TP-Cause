# 028 | C3 feedback eligibility and reset
14 December 2026. Parent bfa4d8ff794236da0aed07cb1aa89e7db9c3b006. Static audit to clarify the 027 comparison. Save the [historical source](https://github.com/sadtor/TP-Cause/blob/337a9a1d3e348bed8ce16f075d4fcc38026f4912/c3/aci_delayed_feedback.py) as source.py. Python 3.12.16 standard library, no seed. Verify the input, extract the decision loop, then inspect the ordering and call sites.

```sh
sha256sum source.py
python3 -IB -c 'import sys; print("\n".join(sys.stdin.read().splitlines()[322:342]))' < source.py > stdout
sha256sum stdout
nl -ba source.py | sed -n '182,185p;315,342p;464,473p'
```

Expected and reproduced SHA256 values

- source.py eccaaf8dc740812e1263319d307760cefb632bf48f8557240502ed32e382dc49
- stdout 53eb2909c0e497d129cb40a0f1b5d69de31d07e55331ca7ab510ca9edb5026b8

Manual source inspection confirms that records are sorted by timestamp, string key and MDM row index (182). Calendar feedback uses only earlier positions whose timestamp plus delay is at or before the current timestamp. Equality qualifies. The current error is appended after prediction (323–342). At zero delay an earlier position with the same timestamp may contribute. The diagnostic calls _run_one on the partial slice with the model calibration inputs retained (464–473), starting feedback counts and pointer at zero (321–322).

The hash check verifies the excerpt. This review does not establish actual label availability or reconstruct individual release histories. Next compare the manuscript timing assumptions with these implementation details.
