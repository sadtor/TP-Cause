"""Run alongside verify_gtgg.py with the same ZIP argument."""
from verify_gtgg import rows, cols, hashlib

validation = [r.split(b'\t')[cols[0]] for r in rows if 2018 <= int(r.split(b'\t')[cols[1]]) <= 2020]
for prefix in (b'', b'TP-Cause-L3-v1-seed-42|'):
    n = sum(hashlib.sha256(prefix + key).digest()[0] < 128 for key in validation)
    print(prefix, n, len(validation)-n)
if n != 196:
    raise SystemExit('Check calibration split')
