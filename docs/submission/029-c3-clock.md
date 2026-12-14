# 029 | C3 event lag and clock convention
14 December 2026. Parent 98678a03da600c32ec4baf157de10d94fd833577. Static check of delay definitions. Save [the pinned implementation](https://github.com/sadtor/TP-Cause/blob/337a9a1d3e348bed8ce16f075d4fcc38026f4912/c3/aci_delayed_feedback.py) as source.py. Python 3.12.16 standard library. No sampling or seed.

```sh
python3 -IB -c 'import sys; s=sys.stdin.read().splitlines(); print("\n".join(s[131:137]+s[330:337]))' < source.py > out29
sha256sum source.py out29
nl -ba source.py | sed -n '109,137p;182,185p;315,342p'
```

Expected and reproduced SHA256

- source.py eccaaf8dc740812e1263319d307760cefb632bf48f8557240502ed32e382dc49
- out29 ad95bc530da46520246ce644df86796ac4600d3f72fadd761de417611e4a5894 (852 bytes)

Inspection of the pinned lines confirms that at zero-based position t, nonnegative event lag L admits indices 0 <= j < max(0, t - L). Thus event 0 first contributes at position L + 1. This is a count of intervening events.

LOCAL_DATETIME is parsed to the minute without a UTC offset. The calendar comparison includes equality and uses naive local timestamps plus the specified days. At zero delay, prior tied positions are eligible. Cross-zone ordering and elapsed time across clock changes cannot be inferred as absolute time from this convention. The release rules model feedback availability. They do not measure actual label arrival. This source check does not replay reports.
