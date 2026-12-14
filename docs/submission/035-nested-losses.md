# 035 | Reconstruct nested aggregate losses
14 December 2026. Parent c6de5d596eeca7b2b47a15e168a0085a8f9a6c16. Download artifact 15820499875 from [run 47296079069](https://github.com/sadtor/TP-Cause/actions/runs/47296079069) as c12.zip. Python 3.12.16 standard library, no fitting or random seed. Save as losses.py and run python -I losses.py > out35.

```python
import math,json,zipfile
z=zipfile.ZipFile('c12.zip')
def get(s):
    n,=[k for k in z.namelist() if k.endswith(s)]
    return json.loads(z.read(n))
a=get('v1_3.json')
o=get('v1_2.json')['oof']
for m,v in sorted(a['nested_outer_oof_metrics'].items()):
    losses=[]
    for r,p in zip(o['report_number_membership'],o['predictions'][m]['unweighted_raw'],strict=True):
        year=str(r['IYEAR'])
        if year not in ('2015','2016','2017'): continue
        t=a['nested_temperatures_by_model_and_outer_year'][m][year]['temperature']
        w=[max(x,1e-15)**(1/t) for x in p]
        q=[x/sum(w) for x in w]
        y=int(r['CAUSE_INDEX'])
        losses.append((-math.log(q[y]),sum((x-(i==y))**2 for i,x in enumerate(q))))
    assert len(losses)==371
    b=v['aggregate_2015_2017']
    l,s=[math.fsum(col)/371 for col in zip(*losses)]
    print(m,format(l,'.9f'),format(s,'.9f'))
    assert abs(l-b['log_loss'])<1e-10 and abs(s-b['multiclass_brier_sum_over_classes'])<1e-10
```

Expected and reproduced SHA256

- c12.zip ffe88e999dce136774da5618c93b79555fcada8ad0a696a9833c678f77341ddc
- out35 7c839e685e91b937a1558f8932200bbe924f7c7963e34afc08b2d23bc5d94a35

All five log losses and five multiclass Brier scores matched within 1e-10. This reconstruction assumes archived positional alignment and uses saved temperatures. Historical execution identity and external predictions remain open.
