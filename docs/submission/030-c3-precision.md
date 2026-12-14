# 030 | C3 reporting precision
14 December 2026. Parent 06636f1f8400dca3e7c45493a8184ef5eb88ec66. Verify formatted aggregate values at gamma 0.05 and 180 calendar days. Save [run 47327137360](https://github.com/sadtor/TP-Cause/actions/runs/47327137360) artifact 15837551928 as c3.zip. Python 3.12.16 standard library and unzip. Deterministic, no seed. Save as check30.py.

```python
import json,sys
a=json.load(sys.stdin)['aci']
r=a['partial_2026_within_partition_reset_diagnostic']
seen=set()
for c in a['configurations']:
    if (c['gamma'],c['delay_kind'],c['delay'])!=(.05,'calendar_day',180): continue
    m,s,h=c['model'],c['score'],c['alpha']
    assert (m,s,h) not in seen
    seen.add((m,s,h))
    values=[]
    for x,n in zip([c['metrics'],c['partial_2026_continuous_stream'],r[m][s][str(h)]['0.05']['calendar_day:180']['metrics']],[709,88,88]):
        assert x['n']==n
        values.extend([format(x['coverage'],'.4f'),format(x['mean_set_size'],'.3f'),format(x['full_rate'],'.4f')])
    print(m,s,h,*values)
assert len(seen)==8
```

```sh
unzip -p c3.zip layer3_c3_aci_delayed_feedback_v1_5.json > in30.json
python3 -IB check30.py < in30.json > out30
sha256sum in30.json out30
```

Expected and reproduced SHA256

- in30.json 588beb3f83699dbbb07e5f7542168df5e5df8c67582fe9e95e4112116b914d93
- out30 4d6d64f879cc2e818191b3e842ae62f46659ae69a87ad7f8657b54c340828481

Eight rows, each with coverage, mean size and full-set rate for the full stream, continuous partial segment and reset diagnostic respectively. All 72 values matched at reported precision. The three continuous partial settings with all labels throughout were LAC for CatBoost at 0.10 and random forest at both levels. Aggregate agreement cannot establish actual feedback times or causal benefit of resetting.
