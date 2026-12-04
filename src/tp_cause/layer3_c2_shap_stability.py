"""C2 TreeSHAP stability for the C1-locked CatBoost / Random Forest pair."""
from __future__ import annotations
import hashlib, json, math
from importlib.metadata import version
from pathlib import Path
from typing import Any, Mapping, Sequence
import numpy as np
import shap
from catboost import CatBoostClassifier, Pool
from scipy.stats import kendalltau, rankdata, spearmanr
from sklearn.ensemble import RandomForestClassifier
from . import io_guard
from .layer3_baseline import MODEL_FEATURE_FIELDS, _encode, _fit_encoder, _validation_split, load_dataset
from .layer3_c1_nested_selection import _assert_metrics_match
from .layer3_model_upgrade_v1_2 import FOLD_SCHEDULE, _classification_metrics, _fit_new_estimator, _folds, _predict_new_estimator

SPECIFICATION = "TP-Cause Layer 3 Package C2 TreeSHAP Feature-Importance Stability v1.4"
LOCKED_MODELS = ("catboost", "random_forest")
TOP2 = ["catboost", "random_forest"]
N_FEATURES, N_CLASSES, N_PREDICTORS = 75, 8, 12
B = 200
TOL = 1e-5

def _validate_model_scope(models):
    if list(models) != TOP2:
        raise ValueError("C2 permits only ['catboost', 'random_forest']")

def _feature_groups(names, fields=MODEL_FEATURE_FIELDS):
    if len(fields) != N_PREDICTORS or len(set(names)) != len(names):
        raise ValueError("C2 requires 12 unique parent predictors and unique encoded names")
    groups = {f: [] for f in fields}
    for i, name in enumerate(names):
        hit = [f for f in fields if name == f or name.startswith(f + "==")]
        if len(hit) != 1:
            raise ValueError(f"encoded feature lacks a unique authorized parent: {name}")
        groups[hit[0]].append(i)
    if sorted(i for v in groups.values() for i in v) != list(range(len(names))):
        raise ValueError("75-to-12 grouping is not a disjoint complete partition")
    return groups

def _aggregate_signed_shap(phi, groups, fields=MODEL_FEATURE_FIELDS):
    a = np.asarray(phi, dtype=np.float64)
    if a.ndim != 3 or a.shape[2] != N_CLASSES:
        raise ValueError("encoded SHAP tensor must have shape (n, encoded_features, 8)")
    covered = sorted(i for cols in groups.values() for i in cols)
    if covered != list(range(a.shape[1])):
        raise ValueError("encoded grouping does not cover every column exactly once")
    out = np.stack([a[:, list(groups[f]), :].sum(axis=1) for f in fields], axis=1)
    if not np.allclose(out.sum(axis=1), a.sum(axis=1), rtol=0, atol=1e-12):
        raise ValueError("75-to-12 signed-sum conservation failed")
    return out

def _rf_shapes(values, base, n, p):
    if isinstance(values, list):
        if len(values) != 8: raise ValueError("RF SHAP must contain eight class arrays")
        phi = np.stack([np.asarray(v, dtype=float) for v in values], axis=2)
    else:
        phi = np.asarray(values, dtype=float)
        if phi.shape == (8, n, p): phi = phi.transpose(1, 2, 0)
        elif phi.shape == (n, 8, p): phi = phi.transpose(0, 2, 1)
    if phi.shape != (n, p, 8): raise ValueError(f"RF SHAP shape mismatch: {phi.shape}")
    base = np.asarray(base, dtype=float)
    if base.shape == (8,): base = np.broadcast_to(base, (n, 8)).copy()
    elif base.shape == (n, 8, 1): base = base[:, :, 0]
    if base.shape != (n, 8): raise ValueError(f"RF base-value shape mismatch: {base.shape}")
    return phi, base

def _explain(name, model, matrix, feature_names):
    if name not in LOCKED_MODELS: raise ValueError("SHAP arm outside locked Top-2")
    x = np.asarray(matrix, dtype=np.float32)
    if x.ndim != 2 or x.shape[1] != len(feature_names) or not len(x):
        raise ValueError("SHAP matrix must align with its encoded feature names")
    n, p = x.shape
    if name == "catboost":
        if not isinstance(model, CatBoostClassifier): raise TypeError("CatBoost estimator required")
        f = np.asarray(model.predict(x, prediction_type="RawFormulaVal"), dtype=float)
        raw = np.asarray(model.get_feature_importance(Pool(x), type="ShapValues"), dtype=float)
        if f.shape != (n, 8) or raw.shape != (n, 8, p + 1):
            raise ValueError("CatBoost raw-margin / native SHAP shape mismatch")
        phi, base = raw[:, :, :-1].transpose(0, 2, 1), raw[:, :, -1]
        mode, space, lib = "native ShapValues; exact tree-path-dependent TreeSHAP", "RawFormulaVal margin", "catboost"
    else:
        if not isinstance(model, RandomForestClassifier): raise TypeError("RandomForestClassifier required")
        ex = shap.TreeExplainer(model, feature_perturbation="tree_path_dependent", model_output="raw")
        e = ex(x, check_additivity=False)
        phi, base = _rf_shapes(e.values, e.base_values, n, p)
        if [int(c) for c in model.classes_] != list(range(8)): raise ValueError("RF class order mismatch")
        f = np.asarray(model.predict_proba(x), dtype=float)
        if f.shape != (n, 8): raise ValueError("RF class-probability output shape mismatch")
        mode, space, lib = "shap.TreeExplainer; tree_path_dependent; model_output=raw", "class probability", "shap"
    residual = float(np.max(np.abs(phi.sum(axis=1) + base - f)))
    if not math.isfinite(residual) or residual > TOL:
        raise ValueError(f"{name} TreeSHAP additivity residual {residual} exceeds {TOL}")
    return {"phi": phi, "base": base, "output": f, "residual": residual,
            "mode": mode, "space": space, "library": lib}

def _rank(vals, names):
    order = sorted(range(len(names)), key=lambda i: (-float(vals[i]), names[i]))
    return [{"rank": k + 1, "predictor": names[i], "importance": float(vals[i])}
            for k, i in enumerate(order)]

def _group_summary(g):
    g = np.asarray(g, dtype=float)
    imp = np.mean(np.abs(g), axis=(0, 2))
    pc = {f"C{c+1:02d}": {f: float(np.mean(np.abs(g[:, j, c])))
          for j, f in enumerate(MODEL_FEATURE_FIELDS)} for c in range(8)}
    return {"n": len(g),
        "predictor_global_importance": {f: float(imp[j]) for j, f in enumerate(MODEL_FEATURE_FIELDS)},
        "predictor_global_ranking": _rank(imp, MODEL_FEATURE_FIELDS),
        "predictor_per_class_mean_abs": pc,
        "predictor_per_class_rankings": {cl: _rank([pc[cl][f] for f in MODEL_FEATURE_FIELDS], MODEL_FEATURE_FIELDS) for cl in pc}}

def _summary(phi, names, groups):
    g = _aggregate_signed_shap(phi, groups)
    out = _group_summary(g)
    enc = np.mean(np.abs(phi), axis=(0, 2))
    ix = sorted(range(len(names)), key=lambda i: (-float(enc[i]), names[i]))[:15]
    out["encoded_top15_mean_abs"] = [{"feature": names[i], "mean_abs_shap": float(enc[i])} for i in ix]
    return out

def _stability(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.shape != (12,) or b.shape != (12,): raise ValueError("rank comparison requires 12 predictors")
    out = {"spearman_rho": float(spearmanr(a, b).statistic),
           "kendall_tau": float(kendalltau(a, b).statistic)}
    for k in (3, 5):
        aa = set(sorted(range(12), key=lambda i: (-a[i], MODEL_FEATURE_FIELDS[i]))[:k])
        bb = set(sorted(range(12), key=lambda i: (-b[i], MODEL_FEATURE_FIELDS[i]))[:k])
        out[f"top{k}_jaccard"] = len(aa & bb) / len(aa | bb)
    return out

def _boot(g, seed, label):
    rng = np.random.default_rng(seed); n = len(g)
    imp = np.empty((B, 12)); ranks = np.empty((B, 12))
    for b in range(B):
        ix = rng.integers(0, n, n)
        m = np.mean(np.abs(g[ix]), axis=(0, 2))
        imp[b] = m; ranks[b] = rankdata(-m, method="average")
    return {"partition": label, "n": n, "replicates": B, "seed": seed,
      "method": "row bootstrap with replacement; percentile 95% intervals",
      "predictors": {f: {
        "importance_ci95_percentile": [float(np.quantile(imp[:,j],.025)),float(np.quantile(imp[:,j],.975))],
        "rank_ci95_percentile": [float(np.quantile(ranks[:,j],.025)),float(np.quantile(ranks[:,j],.975))],
        "mean_bootstrap_rank": float(ranks[:,j].mean()),
        "top3_frequency": float((ranks[:,j] <= 3).mean()),
        "top5_frequency": float((ranks[:,j] <= 5).mean())}
        for j,f in enumerate(MODEL_FEATURE_FIELDS)}}

def _fit_pair(x, y):
    return {m: _fit_new_estimator(m, x, y) for m in LOCKED_MODELS}

def run_c2(input_dir, v12, c1, *, v1_2_input_sha256, c1_input_sha256):
    _validate_model_scope(LOCKED_MODELS)
    if c1.get("top2_selection_rule", {}).get("selected_top2_models") != TOP2:
        raise ValueError("C1-selected Top-2 differs from C2 authorization")
    records = load_dataset(input_dir)["records"]
    train = [r for r in records if r["partition"] == "Train"]
    val = [r for r in records if r["partition"] == "Validation"]
    valprob, _ = _validation_split(val)
    evalrows = {"Validation_probability_eval_196": valprob}
    evalrows.update({p: [r for r in records if r["partition"] == p] for p in ("Test_1","Test_2","Partial_2026")})
    if len(train) != 985 or len(valprob) != 196: raise ValueError("locked Train/Validation counts failed")
    enc, names = _fit_encoder(train)
    if names != list(v12.get("final_feature_names", [])) or len(names) != 75:
        raise ValueError("full-Train encoder differs from locked v1.2 75-feature encoder")
    groups = _feature_groups(names)
    xt = [_encode(r, enc, names) for r in train]; yt = [int(r["y"]) for r in train]
    models = _fit_pair(xt, yt)

    # Raw metric parity is a mandatory gate and completes before any SHAP calculation.
    parity, rawpred = {}, {}
    for m in LOCKED_MODELS:
        parity[m], rawpred[m] = {}, {}
        for part, rows in evalrows.items():
            xx = [_encode(r, enc, names) for r in rows]
            pp = _predict_new_estimator(models[m], xx)
            met = _classification_metrics([int(r["y"]) for r in rows], pp)
            expected = (v12["validation_probability_evaluation"][m]["unweighted_raw"]
                        if part == "Validation_probability_eval_196"
                        else v12["evaluation"][part][m]["unweighted_raw"])
            _assert_metrics_match(met, expected, label=f"C2 {part}/{m} v1.2 raw refit")
            parity[m][part] = {"n": len(rows), "metrics_match_v1_2": True, "rel_tol": 1e-9, "abs_tol": 1e-10}
            rawpred[m][part] = pp
    parity_verified = True

    full_summaries, full_grouped, additivity, explainer_meta = {}, {}, {}, {}
    for m in LOCKED_MODELS:
        full_summaries[m], full_grouped[m], additivity[m], explainer_meta[m] = {}, {}, {}, {}
        for part, rows in evalrows.items():
            xx = [_encode(r, enc, names) for r in rows]
            e = _explain(m, models[m], xx, names)
            full_grouped[m][part] = _aggregate_signed_shap(e["phi"], groups)
            full_summaries[m][part] = _summary(e["phi"], names, groups)
            additivity[m][part] = e["residual"]
            explainer_meta[m] = {"mode": e["mode"], "output_space": e["space"], "library": e["library"]}

    fold_imp = {m:{} for m in LOCKED_MODELS}; fold_summ = {m:{} for m in LOCKED_MODELS}
    fold_res = {m:{} for m in LOCKED_MODELS}; pooled_parts = {m:[] for m in LOCKED_MODELS}
    oof_keys = []
    for fold in _folds(train):
        year = int(fold["oof_year"]); fr, hr = fold["fit_rows"], fold["oof_rows"]
        fe, fn = _fit_encoder(fr); fg = _feature_groups(fn)
        xf = [_encode(r, fe, fn) for r in fr]; yf = [int(r["y"]) for r in fr]
        fm = _fit_pair(xf, yf); xh = [_encode(r, fe, fn) for r in hr]
        if any(int(r["year"]) >= year for r in fr) or any(int(r["year"]) != year for r in hr):
            raise ValueError("C2 fold chronology leakage guard failed")
        oof_keys.extend(r["key"] for r in hr)
        for m in LOCKED_MODELS:
            e = _explain(m, fm[m], xh, fn); g = _aggregate_signed_shap(e["phi"], fg)
            pooled_parts[m].append(g); fold_res[m][str(year)] = e["residual"]
            imp = np.mean(np.abs(g), axis=(0,2)); fold_imp[m][str(year)] = imp
            fold_summ[m][str(year)] = {"train_years":[int(fold["train_start"]),int(fold["train_end"])],
                "train_n":len(fr),"oof_year":year,"oof_n":len(hr),
                "feature_count":len(fn),"importance":_summary(e["phi"],fn,fg),
                "explainer_mode":e["mode"],"output_space":e["space"],
                "max_abs_additivity_residual":e["residual"]}
    if len(oof_keys)!=513 or len(set(oof_keys))!=513: raise ValueError("Train OOF membership not 513 unique rows")
    expected = {r["REPORT_NUMBER"] for r in v12["oof"]["report_number_membership"]}
    if set(oof_keys)!=expected: raise ValueError("C2 Train OOF membership differs from v1.2")
    pooled = {m:np.concatenate(pooled_parts[m],axis=0) for m in LOCKED_MODELS}
    temporal = {}
    years = [str(x["oof_year"]) for x in FOLD_SCHEDULE]
    for m in LOCKED_MODELS:
        pairs={}
        for i in range(4):
            for j in range(i+1,4):
                a,b=years[i],years[j]; pairs[f"{a}_vs_{b}"]=_stability(fold_imp[m][a],fold_imp[m][b])
        rr=np.vstack([rankdata(-fold_imp[m][y],method="average") for y in years])
        temporal[m]={"fold_years":[int(y) for y in years],"pairwise_six_fold_comparisons":pairs,
          "predictor_rank_summary":{f:{"mean_rank":float(rr[:,j].mean()),"rank_std":float(rr[:,j].std(ddof=1)),
             "min_rank":float(rr[:,j].min()),"max_rank":float(rr[:,j].max())}
             for j,f in enumerate(MODEL_FEATURE_FIELDS)},
          "fold_importance_by_year":fold_summ[m]}
    boot = {m:{
        "Validation_probability_eval_196":_boot(full_grouped[m]["Validation_probability_eval_196"],42001,"Validation_probability_eval_196"),
        "Train_OOF_513":_boot(pooled[m],42002,"Train_OOF_513")} for m in LOCKED_MODELS}
    agreement={}
    for part, arrays in (("Train_OOF_513",pooled),("Validation_probability_eval_196",
        {m:full_grouped[m]["Validation_probability_eval_196"] for m in LOCKED_MODELS})):
        imp={m:np.mean(np.abs(arrays[m]),axis=(0,2)) for m in LOCKED_MODELS}
        agreement[part]=_stability(imp["catboost"],imp["random_forest"])
    transfer={}
    for m in LOCKED_MODELS:
        vg=np.mean(np.abs(full_grouped[m]["Validation_probability_eval_196"]),axis=(0,2))
        vc=np.mean(np.abs(full_grouped[m]["Validation_probability_eval_196"]),axis=0)
        transfer[m]={}
        for part in ("Test_1","Test_2","Partial_2026"):
            g=full_grouped[m][part]; gi=np.mean(np.abs(g),axis=(0,2)); gc=np.mean(np.abs(g),axis=0)
            transfer[m][part]={"n":len(g),"importance":full_summaries[m][part],
              "spearman_rho_global_vs_validation":float(spearmanr(vg,gi).statistic),
              "spearman_rho_per_class_vs_validation":{f"C{c+1:02d}":float(spearmanr(vc[:,c],gc[:,c]).statistic) for c in range(8)},
              "role":"post-hoc descriptive transfer only; no fitting, tuning, selection, or background construction"}
    out={
      "specification":SPECIFICATION,"version":"1.4-C2","seed":42,"locked_top2_models":list(LOCKED_MODELS),
      "excluded_model_arms_not_explained":["xgboost","lightgbm","multinomial_logistic","legacy_diagnostic_arms"],
      "source_v1_2_json_sha256":v1_2_input_sha256,"source_c1_json_sha256":c1_input_sha256,
      "feature_contract":{"raw_predictor_fields":list(MODEL_FEATURE_FIELDS),"raw_predictor_count":12,
        "encoded_feature_count":75,"encoded_feature_names_sha256":hashlib.sha256(json.dumps(names,separators=(",",":")).encode()).hexdigest(),
        "aggregation":"sum signed encoded SHAP child values within each parent before absolute value",
        "grouping_signed_sum_conservation_verified":True},
      "refit_parity_verified":parity_verified,"refit_parity":parity,
      "explainers":{"catboost":{"library":"catboost native ShapValues","library_version":version("catboost"),
          "explainer_mode":explainer_meta["catboost"]["mode"],"output_space":"RawFormulaVal margin"},
        "random_forest":{"library":"shap.TreeExplainer","library_version":version("shap"),
          "explainer_mode":explainer_meta["random_forest"]["mode"],"output_space":"class probability"},
        "shap_library_version":version("shap"),"additivity_tolerance":TOL},
      "additivity":{"passed":True,"max_abs_residual_by_model_and_matrix":{
        m:{**additivity[m],"Train_OOF_fold_2014_2017":max(fold_res[m].values()),
           **{f"fold_OOF_{y}":v for y,v in fold_res[m].items()}} for m in LOCKED_MODELS}},
      "temporal_model_refit_stability":{"fold_schedule":[
        {"train_years":[2010,2013],"oof_year":2014,"train_n":472,"oof_n":142},
        {"train_years":[2010,2014],"oof_year":2015,"train_n":614,"oof_n":149},
        {"train_years":[2010,2015],"oof_year":2016,"train_n":763,"oof_n":96},
        {"train_years":[2010,2016],"oof_year":2017,"train_n":859,"oof_n":126}],"by_model":temporal},
      "explanation_sampling_stability":boot,"cross_model_agreement":agreement,
      "train_oof_513":{m:_group_summary(pooled[m]) for m in LOCKED_MODELS},
      "full_train_model_evaluations":full_summaries,"out_of_time_transfer":transfer,
      "integrity":{"train_rows":len(train),"train_oof_rows":513,"validation_probability_eval_rows":len(valprob),
        "test1_rows":len(evalrows["Test_1"]),"test2_rows":len(evalrows["Test_2"]),
        "partial2026_rows":len(evalrows["Partial_2026"]),"validation_test_used_for_fitting_or_background":[],
        "model_selection_performed":False,"temperature_changed":False,"hyperparameters_changed":False,
        "refit_parity_verified":parity_verified,"all_additivity_residuals_le_1e_5":True}}
    return out

def write_c2_result(result, output_path, *, layer2_input_dir):
    root=Path(layer2_input_dir).resolve(strict=True); path=Path(output_path).expanduser()
    if not path.is_absolute(): path=path.absolute()
    try: path.relative_to(root)
    except ValueError: pass
    else: raise ValueError("C2 output must be outside immutable Layer 2 input")
    data=(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    io_guard.safe_write_output(path,data,allowed_output_root=path.parent,repository_root=Path(__file__).resolve().parents[2])
