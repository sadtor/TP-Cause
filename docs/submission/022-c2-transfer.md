# 022 | C2 predictor ranks in later periods
14 December 2026. Parent 556b96069eb2c39a02ba71964206b31644ddc924. Reproduce the descriptive transfer results from [run 47306519556](https://github.com/sadtor/TP-Cause/actions/runs/47306519556), source 462f9d973e4782ce2015cd29d5ab139c666d49fa, artifact 15827310449. Save the ZIP as c2.zip and the code below as audit022.py. Run python -I audit022.py with Python 3.12.16 standard library. No fitting, sampling or seed.

Within each model, compare 12 predictor ranks against the validation probability subset (196 reports). Expect 72 complete tie-free rankings and 54 Spearman coefficients within 1e-12 of the archive. Each period row gives global rho followed by C01 through C08. Predictor rows give the validation and partial 2026 ranks for two fields in each model's lowest-correlation output class for that period.

```python
import hashlib, json, math, zipfile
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
check(len(set(fields)) == len(fields) == 12)
classes = [f"C{i:02}" for i in range(1,9)]
def ranks(block,n):
    check(block["n"] == n)
    values = block["predictor_per_class_mean_abs"]
    stored = block["predictor_per_class_rankings"]
    check(sorted(values) == sorted(stored) == classes)
    result = []
    for label in ["global"] + classes:
        v = block["predictor_global_importance"] if label == "global" else values[label]
        saved = block["predictor_global_ranking"] if label == "global" else stored[label]
        check(sorted(v) == fields and len(set(v.values())) == 12)
        check(all(math.isfinite(x) and x >= 0 for x in v.values()))
        order = sorted(fields,key=v.get,reverse=True)
        check(saved == [dict(rank=i,predictor=x,importance=v[x])
                        for i,x in enumerate(order,1)])
        result.append(order)
    return result

errors = []
for model in ("catboost","random_forest"):
    data = d["full_train_model_evaluations"][model]
    base = ranks(data["Validation_probability_eval_196"],196)
    for period,n in [("Test_1",247),("Test_2",374),("Partial_2026",88)]:
        record = d["out_of_time_transfer"][model][period]
        check(record["n"] == n and record["importance"] == data[period])
        current = ranks(data[period],n)
        stored = record["spearman_rho_per_class_vs_validation"]
        check(sorted(stored) == classes)
        expected = [record["spearman_rho_global_vs_validation"]] + [stored[c] for c in classes]
        row = []
        for a,b,target in zip(base,current,expected,strict=True):
            rho = 1 - sum((a.index(x)-b.index(x))**2 for x in fields)/286
            check(abs(rho-target) <= 1e-12)
            errors.append(abs(rho-target))
            row.append(rho)
        print(model,period,*(f"{x:.6f}" for x in row))
    # Last period in the fixed loop above is Partial_2026.
    j = 8 if model == "catboost" else 1
    for x in ("PIR_RADIUS","MOP_PSIG"):
        print(model,classes[j-1],x,base[j].index(x)+1,current[j].index(x)+1)
print("checks",len(errors),"max_error",max(errors))
```

Observed exit 0
```
catboost Test_1 1.000000 0.986014 0.965035 0.993007 0.993007 0.986014 0.993007 0.972028 0.937063
catboost Test_2 1.000000 0.993007 0.986014 1.000000 0.993007 0.993007 0.993007 0.993007 0.923077
catboost Partial_2026 1.000000 1.000000 0.979021 1.000000 0.993007 0.993007 0.993007 1.000000 0.916084
catboost C08 PIR_RADIUS 2 5
catboost C08 MOP_PSIG 5 2
random_forest Test_1 0.986014 0.958042 0.993007 0.986014 0.993007 0.979021 0.979021 0.972028 0.986014
random_forest Test_2 0.986014 0.937063 0.979021 0.993007 0.993007 0.979021 0.986014 0.986014 1.000000
random_forest Partial_2026 0.986014 0.930070 1.000000 0.993007 0.993007 0.993007 0.993007 0.979021 0.993007
random_forest C01 PIR_RADIUS 4 6
random_forest C01 MOP_PSIG 7 4
checks 54 max_error 2.220446049250313e-16
```

CatBoost retained its global order, but its C08 ranking changed. Random forest had its lowest class-specific correlation for C01. These minima occur in each of the three comparisons for the respective models. All periods share a validation reference and partial 2026 has only 88 reports. These are post-hoc comparisons of archived attribution ranks. They do not measure predictive accuracy, establish a temporal trend or reproduce SHAP generation.
