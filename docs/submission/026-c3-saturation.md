# 026 | Scope of the C3 saturation warning
14 December 2026. Parent 9d4c00dafcb34fc29efeee9e0427008a2da9337b. Save artifact 15837551928 from [run 47327137360](https://github.com/sadtor/TP-Cause/actions/runs/47327137360), source 337a9a1d3e348bed8ce16f075d4fcc38026f4912, as c3.zip. Run python -I audit026.py with Python 3.12.16 standard library. No fitting or sampling.

At gamma 0.05 and 180 calendar days, distinguish continuous Partial_2026 (88 reports) from the entire stream (709 including those 88). Expect eight rows. Complete saturation means every prediction contains all eight labels. Counts are recovered from the stored aggregate rates and means.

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
seen, saturated = set(), []
sizes = dict(Test_1=247, Test_2=374, Partial_2026=88)
for c in a["configurations"]:
    k = (c["model"], c["score"], c["alpha"], c["gamma"],
         c["delay_kind"]+":"+str(c["delay"]))
    check(k in expected and k not in seen)
    seen.add(k)
    if k[3:] != (.05,"calendar_day:180"):
        continue
    p = c["partial_2026_continuous_stream"]
    check(p == c["partition_metrics"]["Partial_2026"])
    row = []
    for r,n in [(p,88),(c["metrics"],709)]:
        check(r["n"] == n)
        full, covered, labels = counts = [round(n*r[x]) for x in
            ("full_rate","coverage","mean_set_size")]
        check(0 <= full <= covered <= n)
        check(8*full <= labels <= 8*full+7*(n-full))
        row.extend(counts)
    check(row[0] <= row[3] < 709)
    print(*k[:3], round(c["alpha_trajectory"]["min"],4), *row)
    if row[0] == 88:
        saturated.append(k[:3])
check(seen == expected)
check(set(saturated) == {("catboost","LAC",.1),("random_forest","LAC",.1),
                      ("random_forest","LAC",.05)})
```

Observed columns are model, score, target alpha, minimum adaptive alpha across the stream, then full sets, covered reports and total labels for the 88 and again for the 709.

```text
catboost LAC 0.1 -1.115 88 88 704 293 628 3693
catboost LAC 0.05 -0.2875 9 74 408 283 666 4177
catboost RAPS 0.1 -0.2 22 74 477 95 633 3337
catboost RAPS 0.05 -0.2375 1 77 451 262 669 4445
random_forest LAC 0.1 -0.655 88 88 704 331 637 3945
random_forest LAC 0.05 -0.5775 88 88 704 413 674 4588
random_forest RAPS 0.1 -0.245 11 61 376 189 624 3645
random_forest RAPS 0.05 -0.31 13 78 502 273 670 4554
```

Three LAC settings returned all eight labels on every partial-period report. Coverage of 88/88 in these settings excluded no cause. No setting in this subset was fully saturated across all 709 reports. All eight minima were negative, so a negative minimum alone cannot identify persistent saturation. The summaries do not locate individual updates or establish causation.
