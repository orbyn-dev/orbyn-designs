"""Hard-coded content colours become the theme tokens, so they switch in Dark and Dim (brand sections keep fixed colours)."""
import re
MAP = {'#3b82f6': 'var(--c1)', '#16a34a': 'var(--c2)', '#a855f7': 'var(--c3)', '#f97316': 'var(--c4)'}
def fix(path):
    s = open(path, encoding='utf-8').read()
    head, sep, body = s.partition('</style>')
    if not sep:
        return 0
    n = 0
    def sec(m):
        nonlocal n
        if m.group(1).startswith('logo-'):
            return m.group(0)
        def st(sm):
            nonlocal n
            v = sm.group(0)
            for a, b in MAP.items():
                if a in v:
                    n += v.count(a); v = v.replace(a, b)
            return v
        return re.sub(r'style="[^"]*"', st, m.group(0))
    body = re.sub(r'<section[^>]*\bid="([^"]+)"[^>]*>.*?</section>', sec, body, flags=re.S)
    if n:
        open(path, 'w', encoding='utf-8').write(head + sep + body)
    return n
for f in ('engineer', 'planner', 'notes', 'studio', 'account', 'motion'):
    print(f, fix('artifacts/%s-designs.html' % f))
