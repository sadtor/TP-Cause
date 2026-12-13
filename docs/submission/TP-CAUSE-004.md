# 004 | Validation identity guard | 2026-12-13
At 3c15d2a64fab921afc5754f7622072000adc2cad, check duplicate IDs and detect equal-sized substitutions by set comparison. Python 3.12.16, standard library, fixed salt 42, no random draws. Save as check.py and run python check.py SOURCE.zip [probability.txt conformal.txt]. Supply one original ID per line, no header, from separately archived roles only. Keep lists private.

```python
import sys, zipfile, hashlib
from pathlib import Path

def digest(data):
    return hashlib.sha256(data).hexdigest()

def check(ok):
    if not ok:
        raise ValueError("membership mismatch")

src = Path(sys.argv[1])
check(digest(src.read_bytes()) == "68ac2e28ff49c1b24928b92f4a6a0b4541b32b529e0b93eb1498c41dface7782")
with zipfile.ZipFile(src) as z:
    name, = [n for n in z.namelist() if n.endswith(".txt")]
    header, *rows = z.read(name).splitlines()
check(header.split(b"\t")[1:3] == [b"IYEAR", b"REPORT_NUMBER"])
groups = [set(), set()]
seen = set()
for line in rows:
    year, key = line.split(b"\t")[1:3]
    check(key and key not in seen)
    seen.add(key)
    if 2018 <= int(year) <= 2020:
        groups[int(digest(b"TP-Cause-L3-v1-seed-42|" + key)[:2], 16) // 128].add(key)
check(len(seen) == 2071)
check(list(map(len, groups)) == [196, 181])
check(len(sys.argv) in (2, 4))
for i, group in enumerate(groups):
    print(len(group), digest(b"\n".join(sorted(group))+b"\n"))
    if len(sys.argv) == 4:
        archive = Path(sys.argv[i+2]).read_bytes().splitlines()
        check(len(archive) == len(group) and set(archive) == group)
print("roles matched" if len(sys.argv)==4 else "source only")
```

Expected from 003 and observed in source-only mode:
196 c68efbc4b4a11c603581c2e9413b6244b0441d57781945f658aa447b30137e84
181 82a61a7b44877b100ffe43c30cfe2085229e78b4e3818799418e3f4a9daa14d6

All 2071 IDs unique. Two empty files rejected as expected. Archived comparison and clean-room replay pending. Next extract locked role lists independently, require roles matched before accepting row equality. Same-session check only.
