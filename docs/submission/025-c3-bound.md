# 025 | C3 immediate-feedback bound
14 December 2026. Parent b367d081b4f4ab94eb56a0e99ed79e962ba8d7de. Use artifact 15837551928 from [run 47327137360](https://github.com/sadtor/TP-Cause/actions/runs/47327137360), source 337a9a1d3e348bed8ce16f075d4fcc38026f4912. Save as c3.zip and run the block as python -I audit025.py with Python 3.12.16 standard library. No fitting or sampling.

Check the archived algebraic bound on the absolute difference between cumulative mean miscoverage and target alpha. Expect 64 eligible entries (positive gamma, zero delay) and 256 exclusions. The two zero-delay encodings count separately and do not constitute independent replications.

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
    b = c["algebraic_cumulative_miscoverage_bound_under_immediate_feedback"]
    alpha, g = k[2:4]
    if not g or c["delay"]:
        check(b == dict(applicable=False, reason="gamma_zero_or_feedback_not_immediate"))
        continue
    check(b["T"] == c["metrics"]["n"] == 709 and b["passed"] is True)
    check((b["alpha_1"], b["gamma"]) == (alpha,g))
    limit = (max(alpha,1-alpha)+g)/(709*g)
    gap = abs(1-c["metrics"]["coverage"]-alpha)
    check(abs(limit-b["bound"]) <= 1e-12 and gap <= limit)
    check(abs(gap-b["observed_absolute_miscoverage_gap"]) <= 1e-12)
    errors.append((gap,limit))
check(seen == expected and len(errors) == 64)
print(len(seen),len(errors),len(seen)-len(errors))
print("max gap, min and max bound",max(x for x,y in errors),
      min(y for x,y in errors),max(y for x,y in errors))
```

Observed output

```text
320 64 256
max gap, min and max bound 0.015373765867418926 0.02679830747531735 0.26939351198871647
```

All eligible gaps were within their respective limits. The largest limit permits a deviation of about 26.94 percentage points. Passing this check alone provides little evidence of close calibration. This arithmetic check does not reconstruct the sequence of updates or establish marginal coverage, local coverage or a guarantee for delayed feedback.
