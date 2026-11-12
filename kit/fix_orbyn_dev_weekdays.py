#!/usr/bin/env python3
"""Fix weekday+date pairs in orbyn.dev designs and previews to match 2026. Idempotent."""
import re, glob, datetime, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FULL = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
MOF = ['January','February','March','April','May','June','July','August','September','October','November','December']
MO = [m[:3] for m in MOF]
PAT = re.compile(r'\b((?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day|Mon|Tue|Wed|Thu|Fri|Sat|Sun)\b([,.]?\s+)(\d{1,2})\s+([A-Z][a-z]+)\b')
def fix(s):
    n = 0
    def sub(m):
        nonlocal n
        wd, sep, d, mo = m.groups()
        if mo in MOF: mi = MOF.index(mo) + 1
        elif mo in MO: mi = MO.index(mo) + 1
        else: return m.group(0)
        try: dt = datetime.date(2026, mi, int(d))
        except ValueError: return m.group(0)
        right = FULL[dt.weekday()]
        if right.startswith(wd[:3]): return m.group(0)
        n += 1
        new = right if len(wd) > 3 else right[:3]
        return f'{new}{sep}{d} {mo}'
    return PAT.sub(sub, s), n
total = 0
for f in [os.path.join(ROOT, 'artifacts/orbyn-dev-designs.html')] + sorted(glob.glob(os.path.join(ROOT, 'previews/*.html'))):
    s = open(f, encoding='utf8').read()
    t, n = fix(s)
    if n:
        open(f, 'w', encoding='utf8').write(t); total += n
        print(os.path.relpath(f, ROOT), n)
print('fixed', total)
