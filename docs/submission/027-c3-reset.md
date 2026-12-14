# 027 | C3 reset sensitivity
14 December 2026. Parent 2d258365f323aaf6bd4c1b8c206a834d8f8f317e. Compare archived Partial_2026 diagnostics against continuous history at gamma 0.05 and 180 calendar days. Download artifact 15837551928 from [47327137360](https://github.com/sadtor/TP-Cause/actions/runs/47327137360) as c3.zip. Python 3.12.16 standard library, no seed or fitting. Save as audit.py and run `python3 -IB audit.py < c3.zip`. Expect eight distinct rows and 48 integer reconstructions.

```python
import sys,io,json,zipfile,hashlib
b=sys.stdin.buffer.read()
assert hashlib.sha256(b).hexdigest()=="775ec20075b8ff79e27678ab70a3bd7b86409effc03ba18bcfd573b9c3e12976"
j=zipfile.ZipFile(io.BytesIO(b)).read("layer3_c3_aci_delayed_feedback_v1_5.json")
a=json.loads(j)["aci"]
r=a["partial_2026_within_partition_reset_diagnostic"]
def counts(x):
    assert x["n"]==88
    v=[88*x[k] for k in ("coverage","full_rate","mean_set_size")]
    assert all(abs(t-round(t))<1e-12 for t in v)
    return list(map(round,v))
rows=[]
for c in a["configurations"]:
    if (c["gamma"],c["delay_kind"],c["delay"])!=(.05,"calendar_day",180): continue
    m,s,h=c["model"],c["score"],c["alpha"]
    x=r[m][s][str(h)]["0.05"]["calendar_day:180"]["metrics"]
    rows.append([m,s,h,*counts(x),*counts(c["partial_2026_continuous_stream"])])
assert len(rows)==len({tuple(t[:3]) for t in rows})==8
out=json.dumps(sorted(rows),separators=(",",":")).encode()+b"\n"
sys.stdout.buffer.write(out)
print(hashlib.sha256(j).hexdigest(),hashlib.sha256(out).hexdigest(),file=sys.stderr)
```

Observed JSON and stdout SHA256, then rows with model, score, alpha and triples (covered, full sets, total labels) for reset then continuous, each over 88 reports.

```
588beb3f83699dbbb07e5f7542168df5e5df8c67582fe9e95e4112116b914d93 32e5157368a7b27041ad3079818a503d55495fd96db747bf238c8d01a5d04232
[["catboost","LAC",0.05,78,3,452,74,9,408],["catboost","LAC",0.1,75,2,387,88,88,704],["catboost","RAPS",0.05,81,2,562,77,1,451],["catboost","RAPS",0.1,79,0,482,74,22,477],["random_forest","LAC",0.05,77,8,516,88,88,704],["random_forest","LAC",0.1,75,18,458,88,88,704],["random_forest","RAPS",0.05,85,1,571,78,13,502],["random_forest","RAPS",0.1,78,0,471,61,11,376]]
Python 3.12.16
```

All 88 sets contained all eight labels in three continuous settings and zero reset settings. In those three settings reset covered 75–77 reports. The continuous stream carries history from 247 and 374 earlier reports. Calibration remains fixed at 181. Reset is diagnostic only. These aggregate checks cannot validate individual release times or justify replacing the primary analysis. Next verify the archived release rule against source.
