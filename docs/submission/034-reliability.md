# 034 | Nested reliability coordinates
14 December 2026. Parent d85ce63c8e50110e5985e63989d69a3c0e5c0eb1. Download artifact 15820499875 from [run 47296079069](https://github.com/sadtor/TP-Cause/actions/runs/47296079069) as c12.zip. Python 3.12.16 standard library. Save as bins.py and run python -I bins.py > out34. No sampling.

```python
import zipfile,json
z=zipfile.ZipFile('c12.zip')
name,=[n for n in z.namelist() if n.endswith('v1_3.json')]
a=json.loads(z.read(name))['ece']['partitions']['Nested_Outer_OOF_2015_2017']
for m in ('catboost','random_forest'):
    e=a[m]['post_calibration']
    b=[x for x in e['bins'] if x['count']]
    assert len(b)==8 and sum(x['count'] for x in b)==371
    assert abs(sum(x['count']*abs(x['mean_confidence']-x['accuracy']) for x in b)/371-e['ece'])<1e-10
    for x in b:
        print(x['count'],format(x['mean_confidence'],'.9f'),format(x['accuracy'],'.9f'))
```

Expected and reproduced SHA256

- c12.zip ffe88e999dce136774da5618c93b79555fcada8ad0a696a9833c678f77341ddc
- out34 a02d29eb04745622863d26f9661e16c80f60ae73fdbd6fa8a59313a89ef57afa

Each model has eight populated bins over 371 nested predictions. Post-calibration ECE rounds to 0.064783 and 0.058135 respectively. The lowest populated bin contains one observation per model. The corresponding empirical accuracy is unstable. These point estimates do not establish external calibration or historical row identity.
