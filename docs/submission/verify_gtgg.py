"""Python 3.9+ standard library. Run with the archived PHMSA ZIP as argument."""
from collections import Counter
import hashlib, sys, zipfile

with zipfile.ZipFile(sys.argv[1]) as z:
    name, = [n for n in z.namelist() if n.endswith('.txt')]
    raw = z.read(name)
digest = hashlib.sha256(raw).hexdigest()
print('TXT SHA256', digest)
if digest != '3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05':
    sys.exit('Different snapshot. Check provenance before comparing.')
# Read literal tabs. Only the three ASCII fields below are used.
header, *rows = raw.splitlines()
fields = header.split(b'\t')
cols = [fields.index(x) for x in (b'REPORT_NUMBER', b'IYEAR', b'CAUSE')]
ids = set()
groups = [Counter() for _ in range(5)]
for line in rows:
    values = line.split(b'\t')
    if len(values) != len(fields):
        sys.exit('Unexpected field count')
    key, year, cause = (values[i] for i in cols)
    if not key.strip() or key in ids or not cause.strip() or not 2010 <= int(year) <= 2026:
        sys.exit('Invalid record or duplicate')
    ids.add(key)
    groups[sum(int(year) > end for end in (2017, 2020, 2022, 2025))][cause] += 1
classes = set().union(*groups)
print('Reports', len(ids), 'classes', len(classes))
if (len(ids),len(classes)) != (2071,8):
    sys.exit('Unexpected cohort')
train = groups[0]
for g, label, expected, target in zip(groups, ['Train','Validation','Test_1','Test_2','Partial_2026'], [985,377,247,374,88], [0,0.1166,0.1679,0.0794,0.1767]):
    n = sum(g.values())
    if n != expected:
        sys.exit('Partition size mismatch: '+label)
    tv = sum(abs(g[k]/n-train[k]/985) for k in classes)/2
    print(label, n, format(tv,'.4f'))
    if target is not None and round(tv,4) != target:
        sys.exit('TVD mismatch: '+label)
