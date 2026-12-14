# 037 | Classification summaries
14 December 2026. Parent b0836d8717811023f48a0acee3f4e19c9722f7a0. Use c12.zip from [run 47296079069](https://github.com/sadtor/TP-Cause/actions/runs/47296079069), artifact 15820499875. Python 3.12.16 standard library, deterministic. Run python -I scores.py > out37.

```python
import math,json,zipfile
z=zipfile.ZipFile('c12.zip')
def get(s):
    n,=[k for k in z.namelist() if k.endswith(s)]
    return json.loads(z.read(n))
a=get('v1_3.json')
o=get('v1_2.json')['oof']
for m,v in sorted(a['nested_outer_oof_metrics'].items()):
    for period,b in [*sorted(v['by_outer_year'].items()),('pooled',v['aggregate_2015_2017'])]:
        mat=b['confusion_matrix']
        actual=list(map(sum,mat))
        pred=list(map(sum,zip(*mat)))
        tp=[row[i] for i,row in enumerate(mat)]
        values=[sum(tp)/sum(actual),sum(x/n for x,n in zip(tp,actual))/8,
                sum(2*x/(n+p) for x,n,p in zip(tp,actual,pred))/8]
        for x,key in zip(values,('accuracy','balanced_accuracy','macro_f1')):
            assert abs(x-b[key])<1e-10
        print(m,period,*(format(x,'.9f') for x in values))
```

Expected and reproduced SHA256

- c12.zip ffe88e999dce136774da5618c93b79555fcada8ad0a696a9833c678f77341ddc
- out37 d31c2cc0a98989f5e8418276fba70c028cb197adf4aca26443a3baf7b32c905f

Check accuracy, balanced accuracy and macro F1 for three years and pooled counts. All 60 values matched within 1e-10. Pooled metrics use pooled class counts. This checks aggregate arithmetic only.
