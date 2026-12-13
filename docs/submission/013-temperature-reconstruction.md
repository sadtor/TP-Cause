# 013 | Reconstructing archived C1 temperature choices
2026-12-13 · Parent c128683efed159ba70aef5b74e1588ea8b83b23e. Follow-up to 012. Extract the Python block into audit013.py alongside c12.zip (Actions run 47296079069, artifact 15820499875). Run python -I audit013.py with Python 3.12.16 standard library. Deterministic, no seed or model refit.

Expected one unique log-loss minimum matching each recorded temperature. Observed 15/15 across five models and three outer years, 330 grid evaluations. The smallest second-best minus best mean loss was 0.000993807791 (XGBoost, 2016). Columns are model, outer year, reconstructed T, archived T and loss gap.

```
catboost 2015 1.1 1.1 0.00117436606
catboost 2016 1.1 1.1 0.00122014515
catboost 2017 1.0 1.0 0.00363541605
lightgbm 2015 2.5 2.5 0.0129011235
lightgbm 2016 2.0 2.0 0.00752391262
lightgbm 2017 2.0 2.0 0.0106599513
multinomial_logistic 2015 0.7 0.7 0.00171773955
multinomial_logistic 2016 0.6 0.6 0.00167513932
multinomial_logistic 2017 0.5 0.5 0.00268344163
random_forest 2015 1.0 1.0 0.00124322637
random_forest 2016 1.0 1.0 0.00205533639
random_forest 2017 0.9 0.9 0.00207215667
xgboost 2015 1.5 1.5 0.00615753807
xgboost 2016 1.25 1.25 0.000993807791
xgboost 2017 1.25 1.25 0.0076349675
```

The expanding inner windows contain 142, 291 and 387 observations from 2014 through the year before each outer fold. They overlap. Reconstruction assumes positional alignment of archived v1.2 probabilities and membership. It corroborates calibration choices but cannot establish which records were processed historically or rule out leakage. Outer scores informed model selection and do not estimate independent test performance. Next locate original execution traces keyed by record and fold. Keep historical membership open.

```python
import hashlib, json, math, zipfile, pathlib
assert __debug__
p = pathlib.Path('c12.zip')
assert hashlib.sha256(p.read_bytes()).hexdigest() == 'ffe88e999dce136774da5618c93b79555fcada8ad0a696a9833c678f77341ddc'
z = zipfile.ZipFile(p)
def get(s):
    n, = [n for n in z.namelist() if n.endswith(s)]
    return z.read(n)
a = json.loads(get('v1_3.json'))
b = get('v1_2.json')
assert hashlib.sha256(b).hexdigest() == a['source_v1_2_json_sha256']
o = json.loads(b)['oof']
rows = o['report_number_membership']
assert len(rows) == len({r['REPORT_NUMBER'] for r in rows}) == 513
grid = a['nested_design']['temperature_grid']
assert len(set(grid)) == len(grid) == 22
def loss(q,y,t):
    v = [max(p,1e-15)**(1/t) for p in q]
    return -math.log(max(v[y]/sum(v),1e-15))
for name, folds in sorted(a['nested_temperatures_by_model_and_outer_year'].items()):
    raw = o['predictions'][name]['unweighted_raw']
    assert len(raw) == len(rows)
    for yr,n in zip((2015,2016,2017),(142,291,387)):
        f = folds[str(yr)]
        years = list(range(2014,yr))
        assert years == f['inner_oof_years']
        subset = [(v,int(r['CAUSE_INDEX'])) for r,v in zip(rows,raw) if int(r['IYEAR']) in years]
        assert len(subset) == n == f['inner_oof_n']
        assert all(len(q)==8 and min(q)>=0 and abs(sum(q)-1)<1e-6 and 0<=y<8 for q,y in subset)
        scores = sorted((math.fsum(loss(q,y,t) for q,y in subset)/n,t) for t in grid)
        gap = scores[1][0]-scores[0][0]
        print(name,yr,scores[0][1],f['temperature'],format(gap,'.9g'))
        assert gap>0 and scores[0][1] == f['temperature']
```
