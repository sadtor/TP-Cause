# 023 | C3 rolling coverage and set size
14 December 2026. Parent 62eafde93a72d161f0ab4faa161e1db821286a4a. Check the complete 50-report windows within partial 2026 for both continuous operation and the reset diagnostic. Use [run 47327137360](https://github.com/sadtor/TP-Cause/actions/runs/47327137360), source 337a9a1d3e348bed8ce16f075d4fcc38026f4912, artifact 15837551928 saved as c3.zip. The run manifest records the historical audit hold. See the [subsequent closure log](https://github.com/sadtor/TP-Cause/blob/be9e939d8dec11e75843f1879ce7d7316222cbb6/docs/governance/phase_c_c3_aci_delayed_feedback_log.md) for final status.

Save the block as audit023.py and run python -I audit023.py with Python 3.12.16 standard library. No sampling, seed or model execution. Expect 320 configurations, 24,960 stored window records and 3,840 summary checks within 1e-12. End indices are 671–709 in the full stream and 50–88 after reset.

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
errors, seen, ref = [], set(), {}
def audit(view,offset):
    w = view["windows"]
    check(view["full_windows_only"] and view["window_size"] == 50)
    check(view["window_count"] == len(w) == 39)
    for i,r in enumerate(w,1):
        check((r["window_index"],r["start_index_1based"],r["end_index_1based"])
              == (i,i+offset,i+offset+49))
    row = []
    for key,upper,avg in [("coverage",1,"coverage_mean"),
                          ("mean_set_size",8,"mean_set_size_across_windows")]:
        xs = [r[key] for r in w]
        check(all(0 <= x <= upper and abs(50*x-round(50*x)) <= 1e-10 for x in xs))
        for field,val in [(key+"_min",min(xs)),(avg,statistics.mean(xs)),(key+"_max",max(xs))]:
            err = abs(view[field]-val)
            check(err <= 1e-12)
            errors.append(err)
            row.append(val)
    return row
for c in a["configurations"]:
    m,s,b,g = (c[k] for k in ("model","score","alpha","gamma"))
    delay = c["delay_kind"]+":"+str(c["delay"])
    key = m,s,b,g,delay
    check(key in expected and key not in seen)
    seen.add(key)
    cont = c["partial_2026_continuous_stream_within_partition_rolling_50"]
    diag = reset[m][s][str(b)][str(g)][delay]["rolling_50"]
    vals = audit(cont,621)+audit(diag,0)
    if g == .01 and c["delay"] == 0:
        check(ref.setdefault((m,s,b),vals) == vals)
check(seen == expected and len(ref) == 8)
print(len(seen),len(seen)*2*39,len(errors),max(errors))
for key,row in sorted(ref.items()):
    print(*key,*(f"{x:.4f}" for x in row))
```

Observed exit 0. The first line gives configurations, records, checks and maximum absolute error. Each subsequent line gives model, score and alpha at gamma 0.01 and zero delay. Read four triples (minimum, mean, maximum) in order: continuous coverage, continuous mean set size, reset coverage, reset mean set size. Both zero-delay encodings agree on the displayed summaries.

```
320 24960 3840 3.552713678800501e-15
catboost LAC 0.05 0.9000 0.9215 0.9400 5.9200 6.0677 6.1600 0.8800 0.8913 0.9000 5.4800 5.7979 6.1600
catboost LAC 0.1 0.8200 0.8503 0.8800 4.4400 4.5682 4.7400 0.8200 0.8503 0.8800 4.5000 4.6159 4.7800
catboost RAPS 0.05 0.8400 0.8703 0.9000 6.1400 6.3579 6.6400 0.8600 0.9031 0.9400 6.5600 6.7015 7.0000
catboost RAPS 0.1 0.8400 0.8697 0.9000 4.7400 4.8072 4.9000 0.8400 0.8703 0.9000 5.5400 5.6133 5.7400
random_forest LAC 0.05 0.9000 0.9138 0.9400 6.4600 6.6221 6.7400 0.8800 0.9067 0.9400 6.2200 6.4892 6.6800
random_forest LAC 0.1 0.8600 0.8697 0.9000 5.6800 5.9528 6.2200 0.7800 0.8272 0.8800 5.1000 5.6928 6.2000
random_forest RAPS 0.05 0.9200 0.9267 0.9400 6.4400 6.5651 6.7000 0.9400 0.9467 0.9600 6.6600 6.7062 6.7400
random_forest RAPS 0.1 0.8400 0.8538 0.8800 5.1200 5.2097 5.3000 0.8600 0.8810 0.9000 5.3800 5.5149 5.6000
```

The 39 windows use the same 88 reports. Adjacent windows share 49 reports. The first and last reports each enter once, whereas each of reports 39–50 enters all 39 windows. Consequently the mean of window coverages weights reports unequally. It cannot substitute for whole-period coverage. This audit checks summaries from stored windows, without reconstructing individual predictions or feedback updates. These observations provide no guarantee of future coverage.
