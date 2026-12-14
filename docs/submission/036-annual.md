# 036 | Annual nested classification matrices
14 December 2026. Parent b7cd085fcc78a2a495e01e7c41fc3dcffb18b598. Check whether annual class errors survive reconstruction before pooling. Use the same c12.zip as 035 from [run 47296079069](https://github.com/sadtor/TP-Cause/actions/runs/47296079069), artifact 15820499875. Save as cm.py and run python -I cm.py > out36 under Python 3.12.16. No fitting or seed.

```python
import math,json,zipfile
z=zipfile.ZipFile('c12.zip')
def get(s):
    n,=[k for k in z.namelist() if k.endswith(s)]
    return json.loads(z.read(n))
a=get('v1_3.json')
o=get('v1_2.json')['oof']
for m,v in sorted(a['nested_outer_oof_metrics'].items()):
    for year in ('2015','2016','2017'):
        mat=[[0]*8 for _ in range(8)]
        for r,p in zip(o['report_number_membership'],o['predictions'][m]['unweighted_raw'],strict=True):
            if str(r['IYEAR'])==year:
                mat[int(r['CAUSE_INDEX'])][p.index(max(p))]+=1
        assert mat==v['by_outer_year'][year]['confusion_matrix']
        print(m,year,*sum(mat,[]))
```

Expected and reproduced SHA256

- c12.zip ffe88e999dce136774da5618c93b79555fcada8ad0a696a9833c678f77341ddc
- out36 7341b7963cd07878807a7cd1a38a8650e1fb019898c98acbf6ee76c68c28d5e8

All 15 matrices matched (960 cells). Rows are actual classes and columns predicted classes. This checks annual counts using positional alignment. It cannot recover a historical execution trace.
