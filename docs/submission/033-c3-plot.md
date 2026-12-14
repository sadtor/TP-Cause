# 033 | C3 paired plotting values
14 December 2026. Parent c4555c7f5a2925d0760197d4e84416cf3da271d1. Check the continuous and reset comparison at 180 calendar days and gamma 0.05. Download artifact 15837551928 from [run 47327137360](https://github.com/sadtor/TP-Cause/actions/runs/47327137360) as c3.zip. Save as check33.py. Python 3.12.16 standard library, deterministic.

```python
import json,sys
a=json.load(sys.stdin)['aci']
r=a['partial_2026_within_partition_reset_diagnostic']
pairs=[]
for c in a['configurations']:
    if (c['gamma'],c['delay_kind'],c['delay'])!=(.05,'calendar_day',180): continue
    m,s,h=c['model'],c['score'],c['alpha']
    x=r[m][s][str(h)]['0.05']['calendar_day:180']['metrics']
    y=c['partial_2026_continuous_stream']
    assert x['n']==y['n']==88
    pairs.append((m,s,h,y,x))
assert len(pairs)==8
for k in ('coverage','mean_set_size','full_rate'):
    for m,s,h,y,x in pairs:
        print(format(y[k],'.9f'),format(x[k],'.9f'))
```

```sh
unzip -p c3.zip layer3_c3_aci_delayed_feedback_v1_5.json > in30.json
python3 -IB check33.py < in30.json > out33
sha256sum in30.json out33
```

Expected and reproduced SHA256

- in30.json 588beb3f83699dbbb07e5f7542168df5e5df8c67582fe9e95e4112116b914d93
- out33 84c6cc43fba4819166f5900762439f3a65a9e3b0e2b5e0108ac1123829104ac8

Each block has eight rows in archive order with continuous first and reset second. Of 48 values, nine reach the metric maximum (1, 8, 1 respectively) and two reset full-set rates are zero. The endpoints describe the 88-report partial segment. No causal inference or individual prediction replay is implied.
