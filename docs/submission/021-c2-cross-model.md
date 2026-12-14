# 021 | C2 cross-model agreement
14 December 2026. Parent 723b497ee855af7dd8240257fd2fb0f8a8a980ec. Check the global rankings of 12 predictors across models within each partition. Use [run 47306519556](https://github.com/sadtor/TP-Cause/actions/runs/47306519556), artifact 15827310449 saved as c2.zip. Save this block as audit021.py and run python -I audit021.py (Python 3.12.16 standard library, deterministic, no fitting or seed). Expect four complete rankings with no ties and eight archived values within 1e-12. Numeric columns after the partition are sum of squared rank differences, inversions, Spearman rho, Kendall tau, top-three and top-five Jaccard.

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
check(len(set(fields)) == len(fields) == 12)
keys = ("spearman_rho","kendall_tau","top3_jaccard","top5_jaccard")
models = ("catboost","random_forest")
errors = []
for part,n in [("Train_OOF_513",513),("Validation_probability_eval_196",196)]:
    orders = []
    for name in models:
        block = (d["train_oof_513"][name] if n == 513 else
                 d["full_train_model_evaluations"][name][part])
        v = block["predictor_global_importance"]
        check(block["n"] == n and sorted(v) == fields and len(set(v.values())) == 12)
        check(all(math.isfinite(x) and x >= 0 for x in v.values()))
        order = sorted(fields,key=v.get,reverse=True)
        check(block["predictor_global_ranking"] ==
              [dict(rank=i,predictor=x,importance=v[x]) for i,x in enumerate(order,1)])
        orders.append(order)
        print(part,name,*order[:5])
    a,b = orders
    ss = sum((a.index(x)-b.index(x))**2 for x in fields)
    inv = sum(b.index(x)>b.index(y) for x,y in itertools.combinations(a,2))
    values = [1-6*ss/(12*143),1-2*inv/66]
    for k in (3,5):
        u,w = set(a[:k]),set(b[:k])
        values.append(len(u&w)/len(u|w))
    for key,val in zip(keys,values,strict=True):
        err = abs(val-d["cross_model_agreement"][part][key])
        check(err <= 1e-12)
        errors.append(err)
    print(part,ss,inv,*(f"{v:.8f}" for v in values))
print("checks",len(errors),"max_error",max(errors))
```

Observed exit 0
```
Train_OOF_513 catboost LOCATION_TYPE PIR_RADIUS MOP_PSIG PIPE_FACILITY_TYPE ONSHORE_STATE_ABBREVIATION
Train_OOF_513 random_forest LOCATION_TYPE PIR_RADIUS ONSHORE_STATE_ABBREVIATION MOP_PSIG PIPE_FACILITY_TYPE
Train_OOF_513 12 4 0.95804196 0.87878788 0.50000000 1.00000000
Validation_probability_eval_196 catboost LOCATION_TYPE PIR_RADIUS MOP_PSIG PIPE_FACILITY_TYPE ONSHORE_STATE_ABBREVIATION
Validation_probability_eval_196 random_forest LOCATION_TYPE ONSHORE_STATE_ABBREVIATION PIR_RADIUS PIPE_FACILITY_TYPE MOP_PSIG
Validation_probability_eval_196 14 4 0.95104895 0.87878788 0.50000000 1.00000000
checks 8 max_error 1.1102230246251565e-16
```

## Precision note
[Governance section 7.4](https://github.com/sadtor/TP-Cause/blob/be9e939d8dec11e75843f1879ce7d7316222cbb6/docs/governance/phase_c_c2_shap_stability_log.md#74-cross-model-agreement-and-top-k-reconciliation) prints 0.95804198 for Train OOF. With 12 predictors and squared differences summing to 12, rho is 137/143, or 0.95804196 at eight decimal places. The archived value agrees with this calculation. Use 0.9580 at four decimals. The frozen record is unchanged.

Both partitions share five leading predictors across models. At three, two are common and the union contains four. The order can differ even with identical membership. These are comparisons of ranks, not of absolute SHAP magnitudes. They establish neither individual prediction agreement nor causal effects. This check does not regenerate explanations or verify report identities.
