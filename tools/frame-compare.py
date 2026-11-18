#!/usr/bin/env python3
"""Compare two frame-pixels.mjs outputs (before.json after.json): prints how many sections differ in pixels, stage DOM, text or box."""
import json, sys
b, a = (json.load(open(p)) for p in sys.argv[1:3])
assert b.keys() == a.keys()
diff = {k: [f for f in ('px', 'dom', 'txt', 'box') if b[k][f] != a[k][f]] for k in b if b[k] and a[k]}
diff = {k: v for k, v in diff.items() if v}
print('sections', len(b), 'compared', sum(1 for k in b if b[k] and a[k]), 'differing', len(diff), list(diff.items())[:5])
