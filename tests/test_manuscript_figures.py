import hashlib, tempfile, unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import generate_manuscript_figures as g
def fake():
 parts=g.PARTS; classes={p:{"n":100,"classes":{f"C{i:02d}":{"count":12,"proportion":.125} for i in range(1,9)}} for p in parts}
 drift={p:{"total_variation_distance":0.0 if p=="Train" else .1,"jensen_shannon_divergence_bits":0.0 if p=="Train" else .02} for p in parts}
 fields=["CROSSING","FEDERAL","OFF_WATER_DEPTH","OFFSHORE_COUNTY_NAME","OFFSHORE_STATE_ABBREVIATION","ONSHORE_STATE_ABBREVIATION","PIR_RADIUS","WATER_DEPTH","LOCATION_TYPE"]
 miss={p:{"raw_blank_rates":{x:.2 for x in fields},"delta_vs_train":{x:(0.0 if p=="Train" else .05) for x in fields}} for p in parts}
 ev={}
 for p in g.EVALS:
  ev[p]={}
  for arm in g.ARMS:
   bins=[{"count":10,"mean_confidence":.4+i*.1,"empirical_accuracy":.35+i*.1} for i in range(5)]
   conf={m:{a:{"mean_set_size":7.,"marginal_coverage":.95} for a in ["0.01","0.05","0.1"]} for m in ["LAC","APS"]}
   ev[p][arm]={"accuracy":.4,"balanced_accuracy":.2,"macro_f1":.15,"log_loss":1.5,"bootstrap_95_ci":{k:{"lower_95":v-.02,"upper_95":v+.02} for k,v in {"accuracy":.4,"balanced_accuracy":.2,"macro_f1":.15,"log_loss":1.5}.items()},"calibration":{"bins":bins,"top_label_ece":.1},"conformal":conf}
 models={a:{"temperature_bootstrap_ci":{"estimate":.6,"bootstrap_95_ci":[.5,.7]}} for a in g.ARMS}
 return {"class_counts_and_proportions":classes,"temporal_class_prevalence_drift_vs_train":drift,"missingness_rate_drift":miss,"raw_missingness_audit":{"nonzero_field_count":9,"raw_blank_totals_by_field":{x:987 for x in fields}},"models":models,"evaluation":ev,"validation_split_sensitivity":{"summary":{}},"conformal_finite_sample_quantile_ceiling":{"calibration_n":181,"alpha_diagnostics":{"0.01":{"required_order_statistic_k":181}}}}
class Tests(unittest.TestCase):
 def test_deterministic_render(self):
  with tempfile.TemporaryDirectory() as td:
   a=Path(td)/"a"; b=Path(td)/"b"; names=g.generate(fake(),a); g.generate(fake(),b)
   self.assertEqual(len(names),4)
   self.assertEqual([hashlib.sha256((a/n).read_bytes()).hexdigest() for n in names],[hashlib.sha256((b/n).read_bytes()).hexdigest() for n in names])
   self.assertTrue(all((a/n).stat().st_size>10000 for n in names))
 def test_digest_fail_closed(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/"x.json"; p.write_text("{}")
   with self.assertRaises(ValueError): g.load_verified(p)
if __name__=="__main__": unittest.main()
