# 014 | C1 ordered alignment and calibration audit
2026-12-13. Parent c342bc89ee44b8b1c96910faa6c978a5c3b90ea3. Investigate whether year-wise concatenation changes the order of labels relative to probabilities. Historical [job](https://github.com/sadtor/TP-Cause/actions/runs/47296079069/job/144915848500) records checkout 76e38bb65620115efeb1966f1a13e528cdfbb70e and the digest checked below for artifact 15820499875 (save as c12.zip). Save src/tp_cause/layer3_c1_nested_selection.py from that checkout alongside it under its basename. Python 3.12.16 standard library, no optimization, no draws or refit. Use only these trusted inputs. Run python -I audit014.py. For cross.py use the same prefix through the ordered hash print, then replace the model loop with the second block. Run python -I cross.py.

Expected exact alignment and archived ECE within 1e-10. The selector at line 74 groups positions by year. Lines 242–267 concatenate probabilities but filter labels in membership order, as do lines 310–319 for ECE. Both index sequences match exactly on this archive. All 371 unique report/year/target triples match primary set A. This strengthens the reconstruction beyond count agreement. The completion log records a count, not an ordered execution trace. Reordering membership could invalidate this alignment. Retain an exact sequence assertion in future reproductions.

All 100 bin counts and occupied-bin confidence and accuracy means passed. The ten pooled top-label ECE values matched. Lower nested log loss selected CatBoost and random forest. ECE was diagnostic. CatBoost nested ECE increased and random forest nested ECE decreased slightly. The archived external-period summaries for random forest show lower ECE on both tests but higher ECE on 88 partial-year cases. These are descriptive differences, with no inference of superiority. The second script reads evaluation summaries directly. Independent prediction-level verification of these periods remains open.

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
src=pathlib.Path('layer3_c1_nested_selection.py').read_bytes()
assert hashlib.sha1(b'blob '+str(len(src)).encode()+b'\0'+src).hexdigest()=='e87a8fc0b1b7b70d04fd806175e7fa38e1fb44be'
import ast
node,=[n for n in ast.walk(ast.parse(src)) if isinstance(n,ast.ListComp) and n.lineno==74]
select=compile(ast.Expression(node),'selector','eval')
membership=rows
idx=[]
for outer_year in (2015,2016,2017):
    fold=eval(select)
    idx.extend(fold)
    print(outer_year,len(fold))
assert idx==[i for i,r in enumerate(rows) if int(r['IYEAR']) in (2015,2016,2017)]
assert len(set(idx))==len(idx)==371
print(hashlib.sha256(''.join(str(rows[i]['REPORT_NUMBER'])+'\n' for i in idx).encode()).hexdigest())
for name,e in sorted(a['ece']['partitions']['Nested_Outer_OOF_2015_2017'].items()):
    raw=o['predictions'][name]['unweighted_raw']
    for mode in ('pre_calibration','post_calibration'):
        bins=[[] for _ in range(10)]
        for i in idx:
            r=rows[i]
            t=a['nested_temperatures_by_model_and_outer_year'][name][str(r['IYEAR'])]['temperature']
            q=raw[i]
            if mode.startswith('post'):
                w=[max(x,1e-15)**(1/t) for x in q]
                q=[x/sum(w) for x in w]
            c=max(q)
            bins[min(9,int(c*10))].append((c,q.index(c)==int(r['CAUSE_INDEX'])))
        err=0
        for group,d in zip(bins,e[mode]['bins'],strict=True):
            assert len(group)==d['count']
            if group:
                conf,acc=[sum(col)/len(group) for col in zip(*group)]
                assert abs(conf-d['mean_confidence'])<1e-10 and abs(acc-d['accuracy'])<1e-10
                err+=len(group)*abs(acc-conf)/371
        assert abs(err-e[mode]['ece'])<1e-10
        print(name,mode,round(err,9))
```

```python
import csv
source=list(csv.DictReader(get('primary_set_a.csv').decode().splitlines()))
def key(r): return (str(r['REPORT_NUMBER']),int(r['IYEAR']),int(r['CAUSE_INDEX']))
expected=[key(r) for r in source if 2015<=int(r['IYEAR'])<=2017]
assert len(expected)==371 and sorted(expected)==sorted(key(rows[i]) for i in idx)
print('primary triples',len(expected))
rule=a['top2_selection_rule']
ranking=sorted((v['aggregate_2015_2017']['log_loss'],k) for k,v in a['nested_outer_oof_metrics'].items())
assert [k for _,k in ranking[:2]]==rule['selected_top2_models']
assert min(ranking[i+1][0]-ranking[i][0] for i in range(2))>rule['tie_tolerance']
print('selection',ranking[:2])
for part,models in a['ece']['partitions'].items():
    for k in rule['selected_top2_models']:
        e=models[k]
        print(part,k,e['n'],*[round(e[m]['ece'],8) for m in ('pre_calibration','post_calibration')])
```

Observed stdout in command order
```
2015 149
2016 96
2017 126
38117b8c5912b575b2c4c3fc27902f6385cd51bc52b513a86508fc04974f6d7d
catboost pre_calibration 0.044631272
catboost post_calibration 0.064782935
lightgbm pre_calibration 0.221831268
lightgbm post_calibration 0.079445257
multinomial_logistic pre_calibration 0.193543607
multinomial_logistic post_calibration 0.100865053
random_forest pre_calibration 0.060324699
random_forest post_calibration 0.058134732
xgboost pre_calibration 0.073182868
xgboost post_calibration 0.084027743
2015 149
2016 96
2017 126
38117b8c5912b575b2c4c3fc27902f6385cd51bc52b513a86508fc04974f6d7d
primary triples 371
selection [(1.4243021308388881, 'catboost'), (1.4374034477886517, 'random_forest')]
Nested_Outer_OOF_2015_2017 catboost 371 0.04463127 0.06478293
Nested_Outer_OOF_2015_2017 random_forest 371 0.0603247 0.05813473
Partial_2026 catboost 88 0.11496922 0.11496922
Partial_2026 random_forest 88 0.12141696 0.152011
Test_1 catboost 247 0.05908138 0.05908138
Test_1 random_forest 247 0.09245095 0.06630004
Test_2 catboost 374 0.0396564 0.0396564
Test_2 random_forest 374 0.06058239 0.02592313
Validation_probability_eval_196 catboost 196 0.1037127 0.1037127
Validation_probability_eval_196 random_forest 196 0.12839494 0.09391845
```
