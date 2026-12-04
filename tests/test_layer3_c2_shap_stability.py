"""Synthetic/contract tests for C2 TreeSHAP stability."""
import unittest
import numpy as np
from catboost import CatBoostClassifier
from sklearn.ensemble import RandomForestClassifier
from tp_cause.layer3_c2_shap_stability import (
    TOL, LOCKED_MODELS, _aggregate_signed_shap, _boot, _explain,
    _feature_groups, _stability, _validate_model_scope,
)

class C2Tests(unittest.TestCase):
    def setUp(self):
        self.x=np.asarray([[float((i*(j+1))%17)/17 for j in range(75)] for i in range(96)],dtype=np.float32)
        self.y=np.asarray([i%8 for i in range(96)],dtype=np.int64)
        self.fields=[f"F{i:02d}" for i in range(12)]
        self.names=[]; self.groups={f:[] for f in self.fields}
        for j in range(75):
            p=min(j//7,11); f=self.fields[p]
            self.groups[f].append(j); self.names.append(f"{f}==v{j}")
    def test_catboost_native_treeshap_additivity(self):
        m=CatBoostClassifier(loss_function="MultiClass",iterations=24,depth=3,learning_rate=.1,
            random_seed=42,thread_count=1,verbose=False,allow_writing_files=False)
        m.fit(self.x,self.y); e=_explain("catboost",m,self.x[:12],self.names)
        self.assertLessEqual(e["residual"],TOL); self.assertEqual(e["phi"].shape,(12,75,8))
    def test_random_forest_treeshap_additivity(self):
        m=RandomForestClassifier(n_estimators=24,min_samples_leaf=2,max_features="sqrt",random_state=42,n_jobs=1)
        m.fit(self.x,self.y); e=_explain("random_forest",m,self.x[:12],self.names)
        self.assertLessEqual(e["residual"],TOL); self.assertEqual(e["phi"].shape,(12,75,8))
    def test_signed_75_to_12_conservation(self):
        phi=np.random.default_rng(42).normal(size=(9,75,8))
        grouped=_aggregate_signed_shap(phi,self.groups,self.fields)
        self.assertEqual(grouped.shape,(9,12,8))
        np.testing.assert_allclose(grouped.sum(axis=1),phi.sum(axis=1),rtol=0,atol=1e-12)
        phi[0,0,0]=3; phi[0,1,0]=-3
        grouped=_aggregate_signed_shap(phi,self.groups,self.fields)
        self.assertEqual(grouped[0,0,0],sum(phi[0,j,0] for j in self.groups[self.fields[0]]))
    def test_bootstrap_fixed_seed_determinism(self):
        g=np.random.default_rng(4).normal(size=(22,12,8))
        self.assertEqual(_boot(g,42001,"synthetic"),_boot(g,42001,"synthetic"))
    def test_spearman_kendall_and_jaccard(self):
        a=np.arange(12,dtype=float); b=a[::-1]; r=_stability(a,b)
        self.assertAlmostEqual(r["spearman_rho"],-1); self.assertAlmostEqual(r["kendall_tau"],-1)
        self.assertEqual(r["top3_jaccard"],0); self.assertEqual(r["top5_jaccard"],0)
    def test_exact_model_scope(self):
        self.assertEqual(LOCKED_MODELS,("catboost","random_forest"))
        _validate_model_scope(["catboost","random_forest"])
        for bad in (["xgboost","lightgbm"],["multinomial_logistic"],["catboost","random_forest","xgboost"]):
            with self.assertRaises(ValueError): _validate_model_scope(bad)

if __name__=="__main__": unittest.main()
