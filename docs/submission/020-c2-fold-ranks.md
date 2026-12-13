# 020 | C2 temporal rank stability
14 December 2026. Parent 0851ca39ac39f4129a04a9bf86b8c40772081d9d. Reproduce the four-fold summary in section 7.5 of the C2 governance log from stored raw-predictor importances. Use [run 47306519556](https://github.com/sadtor/TP-Cause/actions/runs/47306519556), commit 462f9d973e4782ce2015cd29d5ab139c666d49fa, artifact 15827310449 saved as c2.zip. Run 47305710334 is superseded.

Save the block as audit020.py alongside the ZIP. Run python -I audit020.py with Python 3.12.16 standard library. No fitting, sampling or seed. Expect eight complete tie-free rankings and 48 absolute differences at most 1e-12. Columns after the model and year pair or summary label are Spearman rho, Kendall tau, top-three Jaccard and top-five Jaccard. Summaries weight all six pairs equally.

```python
import hashlib, itertools, json, math, statistics, zipfile
from pathlib import Path
def check(ok):
    if not ok:
        raise ValueError("C2 evidence mismatch")
p = Path("c2.zip")
check(hashlib.sha256(p.read_bytes()).hexdigest() ==
      "8fd3f41153049338ff40f57f7f355804bc7ebe85a1d8ff0d31bccdc9124b1442")
with zipfile.ZipFile(p) as z:
    raw = z.read("layer3_results/layer3_c2_shap_stability_v1_4.json")
check(hashlib.sha256(raw).hexdigest() ==
      "d21a66adf252a23e585595b0c8e73980524f7e38e56d51a17c7317008788ac72")
d = json.loads(raw)
fields = sorted(d["feature_contract"]["raw_predictor_fields"])
models = d["temporal_model_refit_stability"]["by_model"]
check(len(set(fields)) == len(fields) == 12 and set(models) == {"catboost","random_forest"})
metrics = ["spearman_rho","kendall_tau","top3_jaccard","top5_jaccard"]
years = ["2014","2015","2016","2017"]
errors = []
for name, model in sorted(models.items()):
    folds = model["fold_importance_by_year"]
    check(sorted(folds) == years)
    orders = {}
    for y in years:
        imp = folds[y]["importance"]
        v = imp["predictor_global_importance"]
        check(sorted(v) == fields and len(set(v.values())) == 12)
        check(all(math.isfinite(x) for x in v.values()))
        order = sorted(fields, key=v.get, reverse=True)
        check(imp["predictor_global_ranking"] ==
              [dict(rank=i, predictor=x, importance=v[x]) for i,x in enumerate(order,1)])
        orders[y] = order
    pairs = model["pairwise_six_fold_comparisons"]
    check(len(pairs) == 6)
    rows = []
    for i,j in itertools.combinations(years,2):
        a,b = orders[i],orders[j]
        rho = 1 - 6*sum((a.index(x)-b.index(x))**2 for x in fields)/(12*143)
        tau = 1 - 2*sum(b.index(x)>b.index(y) for x,y in itertools.combinations(a,2))/66
        row = [rho,tau]
        for k in (3,5):
            u,w = set(a[:k]),set(b[:k])
            row.append(len(u&w)/len(u|w))
        stored = pairs[i+"_vs_"+j]
        for key,value in zip(metrics,row,strict=True):
            delta = abs(value-stored[key])
            check(delta <= 1e-12)
            errors.append(delta)
        rows.append(row)
        print(name,i,j,*(f"{x:.6f}" for x in row))
    for label,fn in [("min",min),("mean",statistics.mean),("max",max)]:
        print(name,label,*(f"{fn(col):.6f}" for col in zip(*rows)))
print("checks",len(errors),"max_error",max(errors))
```

Observed exit 0
```
catboost 2014 2015 0.979021 0.909091 1.000000 1.000000
catboost 2014 2016 0.979021 0.909091 1.000000 1.000000
catboost 2014 2017 0.965035 0.878788 1.000000 1.000000
catboost 2015 2016 1.000000 1.000000 1.000000 1.000000
catboost 2015 2017 0.993007 0.969697 1.000000 1.000000
catboost 2016 2017 0.993007 0.969697 1.000000 1.000000
catboost min 0.965035 0.878788 1.000000 1.000000
catboost mean 0.984848 0.939394 1.000000 1.000000
catboost max 1.000000 1.000000 1.000000 1.000000
random_forest 2014 2015 0.958042 0.878788 0.500000 1.000000
random_forest 2014 2016 0.951049 0.848485 0.500000 1.000000
random_forest 2014 2017 0.951049 0.848485 0.500000 0.666667
random_forest 2015 2016 0.993007 0.969697 1.000000 1.000000
random_forest 2015 2017 0.993007 0.969697 1.000000 0.666667
random_forest 2016 2017 0.986014 0.939394 1.000000 0.666667
random_forest min 0.951049 0.848485 0.500000 0.666667
random_forest mean 0.972028 0.909091 0.750000 0.833333
random_forest max 0.993007 0.969697 1.000000 1.000000
checks 48 max_error 2.220446049250313e-16
```

The three random forest comparisons involving 2014 each share two of the three leading predictors. The remaining three pairs share all three. CatBoost retains the same top-three set across all four folds. Set overlap does not imply identical ordering. Pairs share folds and do not constitute independent replications. This verifies arithmetic on stored importances. It does not regenerate SHAP values, establish causation or measure prospective safety benefits.
