# 015 | C1 evaluation summary consistency
2026-12-13. Supplement to 014. Save GitHub Actions artifact 15820499875 as c12.zip. Run python -I audit15.py with Python 3.12.16 standard library. No sampling or fitting. Expect 16 ECE differences within 1e-10 and both adjacent leading loss gaps above the selector threshold including its numerical margin. This check supersedes the gap check in 014.

The four evaluation partitions have internally consistent binned summaries. Equal correct totals do not establish identical predictions. The archive inspection located training OOF predictions but no corresponding held-out probability matrices. This is a check of aggregate arithmetic only. Random forest ECE rose on the partial 2026 period. Avoid generalizing calibration improvements across periods. Historical row execution remains unverified.

```python
#!/usr/bin/env python3
import hashlib, itertools, json, math, pathlib, zipfile
if not __debug__: raise RuntimeError("Run without optimization")
p = pathlib.Path("c12.zip")
assert hashlib.sha256(p.read_bytes()).hexdigest() == "ffe88e999dce136774da5618c93b79555fcada8ad0a696a9833c678f77341ddc"
with zipfile.ZipFile(p) as z:
    d = json.loads(z.read("layer3_results/layer3_c1_nested_selection_v1_3.json"))
    raw = z.read("layer3_results/layer3_model_upgrade_v1_2.json")
    assert hashlib.sha256(raw).hexdigest() == d["source_v1_2_json_sha256"]
r = d["top2_selection_rule"]
ranking = sorted(r["full_ranking"], key=lambda x:x["log_loss"])
assert [(x["log_loss"],x["model"]) for x in ranking] == sorted((v["aggregate_2015_2017"]["log_loss"],k) for k,v in d["nested_outer_oof_metrics"].items())
print("First three", [(x["model"],x["log_loss"]) for x in ranking[:3]])
assert ranking == r["full_ranking"] and r["tie_tolerance"] == 0.005
assert r["selected_top2_models"] == [x["model"] for x in ranking[:2]] == ["catboost", "random_forest"]
for a,b in itertools.combinations(ranking[:3],2):
    gap = b["log_loss"] - a["log_loss"]
    assert gap > r["tie_tolerance"] + 1e-12
    print(a["model"], b["model"], gap)
errors = []
for part,n in [("Validation_probability_eval_196",196),("Test_1",247),("Test_2",374),("Partial_2026",88)]:
    if n != 196: assert d["partition_counts"][part] == n
    for model in r["selected_top2_models"]:
        record = d["ece"]["partitions"][part][model]
        hits = []
        for phase in ("pre_calibration","post_calibration"):
            data = record[phase]
            bins = data["bins"]
            assert len(bins) == data["bin_count"] == 10
            assert sum(b["count"] for b in bins) == data["n"] == record["n"] == n
            terms, total = [], 0
            for i,b in enumerate(bins,1):
                c,a,m = b["count"], b["accuracy"], b["mean_confidence"]
                assert b["bin"] == i and type(c) is int and c >= 0
                if not c:
                    assert a is None and m is None
                    continue
                assert 0 <= a <= 1 and 0 <= m <= 1
                assert abs(c*a-round(c*a)) <= 1e-10
                total += round(c*a)
                terms.append(c*abs(a-m))
            hits.append(total)
            ece = math.fsum(terms)/n
            error = abs(ece-data["ece"])
            assert error <= 1e-10
            errors.append(error)
            print(part,model,phase,n,total,ece)
        assert hits[0] == hits[1]
print("PASS",len(errors),"max absolute error",max(errors))
```

Observed output

```text
First three [('catboost', 1.4243021308388881), ('random_forest', 1.4374034477886517), ('xgboost', 1.468219051973735)]
catboost random_forest 0.013101316949763575
catboost xgboost 0.04391692113484691
random_forest xgboost 0.030815604185083334
Validation_probability_eval_196 catboost pre_calibration 196 112 0.10371269542541793
Validation_probability_eval_196 catboost post_calibration 196 112 0.10371269542541803
Validation_probability_eval_196 random_forest pre_calibration 196 117 0.12839494013642244
Validation_probability_eval_196 random_forest post_calibration 196 117 0.09391844757185658
Test_1 catboost pre_calibration 247 133 0.05908138388353959
Test_1 catboost post_calibration 247 133 0.059081383883539625
Test_1 random_forest pre_calibration 247 134 0.09245094844787655
Test_1 random_forest post_calibration 247 134 0.06630004382801549
Test_2 catboost pre_calibration 374 209 0.03965639618875999
Test_2 catboost post_calibration 374 209 0.03965639618876002
Test_2 random_forest pre_calibration 374 198 0.06058238876210366
Test_2 random_forest post_calibration 374 198 0.02592312912780609
Partial_2026 catboost pre_calibration 88 36 0.11496921807666037
Partial_2026 catboost post_calibration 88 36 0.11496921807666038
Partial_2026 random_forest pre_calibration 88 38 0.12141695750894703
Partial_2026 random_forest post_calibration 88 38 0.15201100352263935
PASS 16 max absolute error 2.7755575615628914e-17
```
