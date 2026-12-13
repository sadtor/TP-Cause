# 003 | Source integrity and validation membership | 2026-12-13
Main be9e939d8dec11e75843f1879ce7d7316222cbb6. No workflow runs returned for this SHA, so CI status is unverified. One open documentation PR and no open issues returned. Prior submission check 2f1e22cc4618aede0c9697b89e078bb455afe373.

Both archive and inner file SHA-256 values match docs/audits/G04_TEMPORAL_DESCRIPTIVE_REAUDIT.md. Review finding: G04 reports no blank or duplicate column names. A literal tab split gives 623 positions but two blank headers (622 and 623, one-based). Dictionary readers can collapse these into one key. Check reader normalization before relying on named column counts. None of the three named fields in checks 001–002 is affected. Preserve the archive.

Recompute locally with Python 3.12.16 beside verify_gtgg.py. Save this block as membership.py and run python membership.py with the archive path as its argument. Only aggregate identities are printed.

```python
from verify_gtgg import fields, rows, cols, hashlib
print(len(fields), [i+1 for i,v in enumerate(fields) if not v])
print(sum(any(r.split(b'\t')[-2:]) for r in rows))
roles = [[], []]
for r in rows:
    key, year, _ = (r.split(b'\t')[i] for i in cols)
    if 2018 <= int(year) <= 2020:
        role = int(hashlib.sha256(b'TP-Cause-L3-v1-seed-42|' + key).digest()[0] >= 128)
        roles[role].append(key)
for keys in roles:
    print(len(keys), hashlib.sha256(b'\n'.join(sorted(keys))+b'\n').hexdigest())
```

Observed: field count and blank positions, rows with either trailing field populated, then probability and conformal counts and digests.
623 [622, 623]
0
196 c68efbc4b4a11c603581c2e9413b6244b0441d57781945f658aa447b30137e84
181 82a61a7b44877b100ffe43c30cfe2085229e78b4e3818799418e3f4a9daa14d6

Next: compare these sorted-ID digests with archived C1/MDM roles using identical LF serialization. Sidecars were not in the project Drive listing. Do not infer row equality from counts. This check is an AI-assisted same-session reimplementation, not an external audit.
