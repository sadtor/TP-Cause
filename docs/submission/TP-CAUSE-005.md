# 005 | Cause maturity audit | 2026-12-13
Parent f079335ff8eebc0ea641eeb9a686ef9a67ef5fa5. Check whether recorded labels reflect unresolved investigations. Python 3.12.16 standard library, deterministic. Save as pending.py and run python pending.py SOURCE.zip. Expected 15 pending among 16 Other in partial 2026. Other means OTHER INCIDENT CAUSE only. Use UNKNOWN_SUBTYPE, not the controller-specific INVESTIGATION_STATUS. No training or label changes.
```python
import sys, zipfile, hashlib
with zipfile.ZipFile(sys.argv[1]) as z:
    name, = [n for n in z.namelist() if n.endswith('.txt')]
    raw = z.read(name)
if hashlib.sha256(raw).hexdigest() != '3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05':
    sys.exit('snapshot mismatch')
h, *rows = [line.split(b'\t') for line in raw.splitlines()]
year, cause, detail, subtype = map(h.index, [b'IYEAR', b'CAUSE', b'CAUSE_DETAILS', b'UNKNOWN_SUBTYPE'])
for lo, hi in [(2010,2017),(2018,2020),(2021,2022),(2023,2025),(2026,2026)]:
    group = [r for r in rows if lo <= int(r[year]) <= hi]
    other = [r for r in group if r[cause] == b'OTHER INCIDENT CAUSE']
    pending = [r for r in group if r[subtype].strip(b'" ').startswith(b'STILL UNDER INVESTIGATION')]
    print(lo, hi, len(group), len(other), len(pending), sum(r in other and r[detail]==b'UNKNOWN' for r in pending))
```
Observed start, end, total, Other, pending across all causes, pending with Other and UNKNOWN detail. Last line cross-check by year using csv.DictReader with literal tabs, QUOTE_NONE and substring match.
```
2010 2017 985 45 0 0
2018 2020 377 9 0 0
2021 2022 247 5 0 0
2023 2025 374 16 9 9
2026 2026 88 16 15 15
Counter({'2026': 15, '2024': 6, '2025': 3})
```
Same-session audit. Pending labels concentrate in later periods. The recorded distribution combines cause composition and investigation status. Neither the final causes nor the effect on performance or coverage can be inferred. Preserve frozen results. Next trace pending rows into evaluation and feedback logs before interpreting adaptive updates. No clean environment replay or independent review.
