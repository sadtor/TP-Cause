# 007 | Rounded aggregate consistency | 2026-12-13
Parent f919ec1ebdde222269bb0d60b7e075c3b6782cf1. Check whether a reset uniformly reduces mean cardinality. Python 3.12.16 standard library, deterministic, no seed. Save as check.py and run python check.py < rows. Each input line contains model, score, alpha and three triples (coverage, mean cardinality, full fraction), preserving decimal precision. Order: stream, later continuous, later reset. Use only for eight classes and the specified denominators. Expect unique feasible integer counts (hits, total cardinality, full sets). Reject ambiguous rounding.
```python
import sys
from fractions import Fraction as F
def recover(x,n,m):
    unit=10**len(x.split('.')[1])
    a=[i for i in range(n*m+1) if abs(F(i,n)-F(x))*2*unit<=1]
    if len(a)!=1: raise ValueError(x)
    return a[0]
for line in sys.stdin:
    fields=line.split()
    out=[]
    for n,i in [(709,-9),(88,-6),(88,-3)]:
        h,s,f=[recover(fields[i+k],n,m) for k,m in enumerate((1,8,1))]
        if not (f<=h<=n and 8*f+h-f<=s<=8*f+7*(n-f)): raise ValueError(line)
        out.append((h,s,f))
    print(*fields[:-9],*out)
```
Observed on eight configurations at 180 days and step 0.05: all 72 cells admit unique integers. Mean size fell in three saturated configurations and rose in the other five. Seven reset coverages fell below nominal. These are descriptive checks of rounded aggregates, not a replay or a test of significance. Next reconcile counts with event logs and verify release ordering. No model or governance change.
