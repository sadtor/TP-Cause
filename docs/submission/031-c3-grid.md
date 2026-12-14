# 031 | C3 full-stream grid accounting
14 December 2026. Parent e27585bbe8ff477da910a2e402f1e24f1256f11a. Audit the reported ranges across all 320 archived configurations. Download artifact 15837551928 from [run 47327137360](https://github.com/sadtor/TP-Cause/actions/runs/47327137360) as c3.zip. Python 3.12.16 standard library, no seed. Save as check31.py.

```python
import json,sys,itertools,collections
groups=collections.defaultdict(list)
seen=set()
for c in json.load(sys.stdin)['aci']['configurations']:
    m,s,h,g,k,d=[c[x] for x in ('model','score','alpha','gamma','delay_kind','delay')]
    key=m,s,h,g,(k,d)
    assert key not in seen
    seen.add(key)
    group=(0,m,s,h) if g==0 else (1,g) if d==0 else (2,k,d) if g==.05 else (3,)
    x=c['metrics']
    assert x['n']==709
    groups[group].append(tuple(x[t] for t in ('coverage','mean_set_size','full_rate')))
delays=[('calendar_day',d) for d in (0,30,90,180)]+[('event_lag',d) for d in (0,5,15,30)]
assert seen==set(itertools.product(('catboost','random_forest'),('LAC','RAPS'),(.05,.1),(0,.005,.01,.02,.05),delays))
for key,v in sorted(groups.items()):
    if key[0]==0:
        assert len(set(v))==1
        print(len(v),*(format(x,'.6f') for x in v[0]))
    else:
        print(len(v),*(format(f(x),'.4f') for x in zip(*v) for f in (min,max)))
```

```sh
unzip -p c3.zip layer3_c3_aci_delayed_feedback_v1_5.json > in30.json
python3 -IB check31.py < in30.json > out31
sha256sum in30.json out31
```

Expected and reproduced SHA256

- in30.json 588beb3f83699dbbb07e5f7542168df5e5df8c67582fe9e95e4112116b914d93
- out31 f4076495e8bba453f0ff37f8cce2287fa9a3d62c563e183c53351925623b6ca2

The 19 groups comprise eight static rows (64 entries), four immediate positive-step rows (64), six positive-delay rows at step 0.05 (48) and one intermediate positive-delay summary (144). Each line gives count then coverage, mean size and full-set rate as static values or min/max pairs. All 90 reported metric values and endpoints and 19 counts matched at printed precision. The grid reuses the same 709 records. These extrema are descriptive, not confidence intervals. The separate algebraic bound is outside this check.
