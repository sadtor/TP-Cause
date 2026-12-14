# 024 | C3 full-stream reconciliation
14 December 2026. Parent ddd469dee2a652c4e54d8e9558a2266deaaa197f. Use artifact 15837551928 from [run 47327137360](https://github.com/sadtor/TP-Cause/actions/runs/47327137360), source 337a9a1d3e348bed8ce16f075d4fcc38026f4912. Save the ZIP as c3.zip and the code as audit024.py. Run python -I audit024.py with Python 3.12.16 standard library. No sampling or fitting.

Recover integer numerators separately for 247, 374 and 88 reports before pooling. Expect 320 distinct configurations and 1,600 full-stream comparisons within 1e-12. This avoids treating partitions of different sizes as equally weighted.

```python
import hashlib, itertools, json, statistics, zipfile
from pathlib import Path
def check(ok):
    if not ok:
        raise ValueError("C3 evidence mismatch")
p = Path("c3.zip")
check(hashlib.sha256(p.read_bytes()).hexdigest() ==
      "775ec20075b8ff79e27678ab70a3bd7b86409effc03ba18bcfd573b9c3e12976")
with zipfile.ZipFile(p) as z:
    raw = z.read("layer3_c3_aci_delayed_feedback_v1_5.json")
check(hashlib.sha256(raw).hexdigest() ==
      "588beb3f83699dbbb07e5f7542168df5e5df8c67582fe9e95e4112116b914d93")
a = json.loads(raw)["aci"]
reset = a["partial_2026_within_partition_reset_diagnostic"]
delays = ["calendar_day:"+str(x) for x in (0,30,90,180)]
delays += ["event_lag:"+str(x) for x in (0,5,15,30)]
expected = set(itertools.product(("catboost","random_forest"),("LAC","RAPS"),
                                 (.1,.05),(0.,.005,.01,.02,.05),delays))
seen, errors = set(), []
sizes = dict(Test_1=247, Test_2=374, Partial_2026=88)
for c in a["configurations"]:
    k = (c["model"], c["score"], c["alpha"], c["gamma"],
         c["delay_kind"]+":"+str(c["delay"]))
    check(k in expected and k not in seen)
    seen.add(k)
    p, m = c["partition_metrics"], c["metrics"]
    check({i:r["n"] for i,r in p.items()} == sizes and m["n"] == 709)
    check(p["Partial_2026"] == c["partial_2026_continuous_stream"])
    totals = []
    for field in ("coverage","mean_set_size","empty_rate","full_rate","singleton_rate"):
        total = 0
        for r in p.values():
            x = r[field]
            check(0 <= x <= (8 if field == "mean_set_size" else 1))
            count = round(x*r["n"])
            check(abs(x-count/r["n"]) <= 1e-12)
            total += count
        totals.append(total)
        error = abs(total/709-m[field])
        check(error <= 1e-12)
        errors.append(error)
    if k[1:] == ("LAC",.1,.01,"calendar_day:0"):
        print(k[0], *totals)
check(seen == expected)
print(len(seen), len(errors), max(errors))
```

Observed totals for LAC at alpha 0.10, gamma 0.01 and zero calendar delay are covered reports, total labels, empty sets, full sets and singletons. The last line gives configurations, comparisons and maximum absolute error.

```text
catboost 636 3135 0 12 0
random_forest 633 3420 0 9 1
320 1600 0.0
```

Both examples fall below nominal 90% coverage over 709 reports. This checks consistency of stored aggregates only. It cannot establish row membership, prediction correctness or future coverage.
