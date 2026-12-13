# 019 | C1 historical persistence trace
14 December 2026. Parent 0bbafdbb9dc8d9c9d54f05ce14946140409dc50c. Determine whether a separate roster can be recovered from the nested writer or the run summary.

[Job 144915848500](https://github.com/sadtor/TP-Cause/actions/runs/47296079069/job/144915848500) reports checkout 76e38bb65620115efeb1966f1a13e528cdfbb70e, execution of scripts/run_mdm_v1_1_archive.py and upload of the run-specific temporary output directory. The run artifact listing returned one artifact, 15820499875. See 018 for the archive inventory.

At that checkout the runner (114–128) hashes the serialized v1.2 file and passes the in-memory upgrade object to run_c1. The nested module checks 513 unique report identifiers against training keys, years and labels (205–224). It indexes membership by outer year (74–85), applies the same indices to labels and unweighted raw probabilities and checks the pooled length (232–269). The pooled labels preserve filtered input order while predictions concatenate by year. Verify order before pooling, as in 014.

Both integrity fields at 420–421 use the expected constant 371 (line 26). The uniqueness check on the larger input and the disjoint year filters support the reconstructed membership. The fields themselves add no independent observation. The writer serializes the result (429–445). The runner's C1 summary (192–199) includes a digest and counts without a roster. No separate nested roster was identified in these paths. This leaves external records open. Describe LogLoss and Brier from earlier archived probabilities as reconstructions.

## Static check
From the historical source root save this block as trace019.py and run python -I trace019.py (Python 3.12.16 standard library, no random draws or model execution). Expect two constant references and six summary keys. Git blob checks require original bytes.

```python
import ast, hashlib, pathlib
def read(path, expected):
    data = pathlib.Path(path).read_bytes()
    header = b"blob " + str(len(data)).encode() + b"\0"
    if hashlib.sha1(header + data).hexdigest() != expected:
        raise ValueError(path)
    return ast.parse(data)
c1 = read("src/tp_cause/layer3_c1_nested_selection.py", "e87a8fc0b1b7b70d04fd806175e7fa38e1fb44be")
runner = read("scripts/run_mdm_v1_1_archive.py", "a10598635844867077ade000561842767b094195")
for tree, fields in [(c1, ("nested_outer_oof_rows", "nested_outer_oof_unique_report_numbers")),
                     (runner, ("c1_nested_selection_v1_3",))]:
    for field in fields:
        hits = [v for d in ast.walk(tree) if isinstance(d, ast.Dict)
                for k, v in zip(d.keys, d.values)
                if isinstance(k, ast.Constant) and k.value == field]
        if len(hits) != 1:
            raise ValueError(field)
        v = hits[0]
        if tree is c1:
            if not isinstance(v, ast.Name) or v.id != "EXPECTED_OUTER_TOTAL":
                raise ValueError(field)
            print(field, v.id)
        else:
            print(field, sorted(ast.literal_eval(k) for k in v.keys))
```

Observed exit 0
```
nested_outer_oof_rows EXPECTED_OUTER_TOTAL
nested_outer_oof_unique_report_numbers EXPECTED_OUTER_TOTAL
c1_nested_selection_v1_3 ['candidate_count', 'ece_partition_count', 'nested_outer_oof_n', 'output_sha256', 'selected_top2_models', 'specification']
```
