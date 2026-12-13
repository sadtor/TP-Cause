# 006 | Cause taxonomy and observed shift | 2026-12-13
Parent 224d6d48ab0fbccf75aab50df0887fd12a9fc0e4. Descriptive follow-up to 005. Frozen labels unchanged.

Study | Design | What a comparison supports
---|---|---
Xiao & Xiong (2025), https://doi.org/10.1016/j.psep.2025.106812 | Five types, environmental predictors, imputation, RF and AdaBoost, 8:2 partition, Table 4 | Cause and consequence modelling. The ratio alone does not establish random assignment. Accuracy cannot be compared to eight-class log loss.
Liu et al., https://doi.org/10.1061/JPSEA2.PSENG-2191 | Jan 2010–June 2025, 1914 to 1707 records, six causes, 1365/342 stratified holdout, training-side fivefold CV and resampling, XGBoost SHAP | Explicitly omits other external force and other accident causes. Strong internal validation addresses a different question from later-period evaluation. Attribution itself is prior art.
TP-Cause | Eight recorded classes, chronological windows, nested train selection, grouped rank agreement and simulated feedback | Audit the implications of retaining unresolved records and distinguish coverage from informativeness. No head-to-head superiority, measured label latency or algorithmic priority established.

## Reproduce
Python 3.12.16 standard library, no randomness. Save as excess.py and run python excess.py SOURCE.zip. Expected 985/88 records and TVD 0.1767, 15 pending of 16 Other in 2026. SHA256 of uncompressed input checked below.
```python
import sys, zipfile, hashlib
from collections import Counter
with zipfile.ZipFile(sys.argv[1]) as z:
    name, = [n for n in z.namelist() if n.endswith('.txt')]
    raw = z.read(name)
if hashlib.sha256(raw).hexdigest() != '3dccc17a9c750afc7031e5333437eff325426c35d2d2fe90d3ba9b7f5fc2dc05':
    sys.exit('wrong snapshot')
h,*rows = [r.split(b'\t') for r in raw.splitlines()]
y,c,u = map(h.index,[b'IYEAR',b'CAUSE',b'UNKNOWN_SUBTYPE'])
a,b = [Counter(r[c] for r in rows if lo<=int(r[y])<=hi) for lo,hi in [(2010,2017),(2026,2026)]]
k = b'OTHER INCIDENT CAUSE'
p = sum(r[y]==b'2026' and r[c]==k and r[u].strip(b'" ').startswith(b'STILL UNDER INVESTIGATION') for r in rows)
d = {j:b[j]*a.total()-a[j]*b.total() for j in a.keys()|b.keys()}
s = sum(max(v,0) for v in d.values())
if 2*s != sum(map(abs,d.values())): raise ValueError
print(a.total(),b.total(),a[k],b[k],p)
print(s/(a.total()*b.total()), d[k]/s, d[k]/(2*s))
```
Observed:
```
985 88 45 16 15
0.17669589293954777 0.770436145207626 0.385218072603813
```
TVD equals both the sum of positive share differences and half the L1 distance. Other rose by 16/88 minus 45/985 = 0.13613 (rounded). It represents 77.04% of positive mass or 38.52% of all absolute differences. The denominators differ. Neither ratio estimates how much shift investigation delays caused. A single extract cannot identify final labels. Same-session arithmetic check, no external audit. Next verify linked revisions if available and trace label status through feedback logs. Do not silently drop records.
