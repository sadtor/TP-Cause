# 018 | C1 nested archive inventory
2026-12-14 Tehran. Base 1b87cfeb545ccd08f462cb8752c0cc93634da2d8. Determine whether the nested result itself supplies a directly comparable roster. Save Actions artifact 15820499875 from run 47296079069 as c12.zip. Extract the code block as audit018.py. Run python -I audit018.py with Python 3.12.16, standard library, deterministic, no seed or fitting. Expect matching source hash and annual counts, with no single 371-element list or mapping in the nested JSON.

```python
import hashlib, json, zipfile, collections
from pathlib import Path
def digest(b):
    return hashlib.sha256(b).hexdigest()
def require(ok):
    if not ok:
        raise ValueError("archive or schema mismatch")
p = Path("c12.zip")
require(digest(p.read_bytes()) == "ffe88e999dce136774da5618c93b79555fcada8ad0a696a9833c678f77341ddc")
with zipfile.ZipFile(p) as z:
    require(len(z.namelist()) == len(set(z.namelist())))
    raw = z.read("layer3_results/layer3_model_upgrade_v1_2.json")
    nested = z.read("layer3_results/layer3_c1_nested_selection_v1_3.json")
d = json.loads(nested)
require(digest(raw) == d["source_v1_2_json_sha256"])
print("nested SHA256", digest(nested))
def walk(x):
    yield x
    if isinstance(x, (dict, list)):
        for child in (x.values() if isinstance(x, dict) else x):
            yield from walk(child)
nodes = list(walk(d))
for kind in (dict, list, str):
    sizes = [len(x) for x in nodes if isinstance(x, kind)]
    print(kind.__name__, "count/max", len(sizes), max(sizes))
    require(max(sizes) < 371)
print("report_number keys", sorted({k for x in nodes if isinstance(x, dict)
                                    for k in x if "report_number" in k.lower()}))
o = json.loads(raw)["oof"]
rows = o["report_number_membership"]
years = d["nested_design"]["outer_oof_n"]
require(len(rows) == len({r["REPORT_NUMBER"] for r in rows}) == 513)
counts = collections.Counter(str(r["IYEAR"]) for r in rows)
require({y: counts[y] for y in years} == years and sum(years.values()) == 371)
print("v1.2 membership", sorted(counts.items()))
print("v1.3 outer counts", sorted(years.items()))
```

Observed (exit 0)
```
nested SHA256 6b361c1cd7dc137c6b6e38001fe9306f5bf50ab087faf18cc3627f391ec6881a
dict count/max 868 15
list count/max 282 22
str count/max 76 221
report_number keys ['nested_outer_oof_unique_report_numbers']
v1.2 membership [('2014', 142), ('2015', 149), ('2016', 96), ('2017', 126)]
v1.3 outer counts [('2015', 149), ('2016', 96), ('2017', 126)]
```

The annual totals agree. The report-number field in the nested result is a count. This test excludes a single explicit 371-element array or mapping in that file. It does not exclude partitioned representations or separate artifacts. The v1.2 subset is a reconstruction candidate. Neither the counts nor the source digest prove executed row identity. Seek a separate historical roster keyed by report, year and label with model probabilities before claiming an independent historical LogLoss or Brier replay. Validation membership is a separate check.
