# 032 | C3 immediate feedback bound
14 December 2026. Parent 903ab96f95fa721e7b518d8e63b12e3bdffb9486. Verify the finite-sequence inequality and whether the three reported maxima coincide. Download artifact 15837551928 from [run 47327137360](https://github.com/sadtor/TP-Cause/actions/runs/47327137360) as c3.zip. Python 3.12.16 standard library, deterministic. Save as check32.py.

```python
import json,sys,itertools
rows={}
for c in json.load(sys.stdin)['aci']['configurations']:
    if c['delay']!=0 or c['gamma']<=0: continue
    a,g=c['alpha'],c['gamma']
    k=c['model'],c['score'],a,g,c['delay_kind']
    assert k not in rows
    b=c['algebraic_cumulative_miscoverage_bound_under_immediate_feedback']
    n=c['metrics']['n']
    assert n==b['T']==709 and (a,g)==(b['alpha_1'],b['gamma'])
    x,y=b['observed_absolute_miscoverage_gap'],b['bound']
    assert abs(x-abs(1-c['metrics']['coverage']-a))<1e-12
    assert abs(y-(max(a,1-a)+g)/(n*g))<1e-12
    assert b['passed'] and x<=y
    rows[k]=(x,y,x/y)
assert set(rows)==set(itertools.product(('catboost','random_forest'),('LAC','RAPS'),(.05,.1),(.005,.01,.02,.05),('calendar_day','event_lag')))
print(len(rows),sum(x<=y for x,y,_ in rows.values()))
w=[]
for i in range(3):
    peak=max(v[i] for v in rows.values())
    w.append({k for k,v in rows.items() if abs(v[i]-peak)<=1e-12})
    print(format(peak,'.12f'),len(w[-1]))
assert all(not a & b for a,b in itertools.combinations(w,2))
```

```sh
unzip -p c3.zip layer3_c3_aci_delayed_feedback_v1_5.json > in30.json
python3 -IB check32.py < in30.json > out32
sha256sum in30.json out32
```

Expected and reproduced SHA256

- in30.json 588beb3f83699dbbb07e5f7542168df5e5df8c67582fe9e95e4112116b914d93
- out32 a4dd34a0f94e4db88ddfa08ab2773786309416cd8020a3ad81302501825d025f

All 64 entries passed, including both zero-delay encodings for 32 model, score, alpha and step-size combinations on the same 709 records. Maxima (ties within 1e-12) were 0.015373765867 absolute miscoverage gap (2), 0.269393511989 bound (8), and 0.067391304348 paired gap-to-bound ratio (4). The three sets are pairwise disjoint. Ratios were computed within each entry before maximization. This aggregate check does not establish row identity, delayed-feedback validity or future coverage.
