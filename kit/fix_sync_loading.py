"""The 400 ms loading rule is stated in every loading frame (idempotent)."""
import re
SENT = ' Nothing shows until 400 ms have passed, so a quick answer never flashes a skeleton.'
MARK = 'until 400 ms have passed'
def fix(path):
    s = open(path, encoding='utf-8').read(); o = s
    def sec(m):
        h = m.group(0)
        pm = re.match(r'(<section[^>]*\bid="([^"]+)"[^>]*><h2>[^<]*</h2><p>)([^<]*)(</p>)', h)
        if not pm or 'loading' not in pm.group(2).lower() or re.search(r'400', pm.group(3)):
            return h
        return h[:pm.end(3)] + SENT + h[pm.end(3):]
    s = re.sub(r'<section[^>]*\bid="[^"]+"[^>]*>.*?</section>', sec, s, flags=re.S)
    if s != o:
        open(path, 'w', encoding='utf-8').write(s); print('changed', path)
for f in ('planner', 'engineer', 'notes', 'account', 'studio'):
    fix('artifacts/%s-designs.html' % f)
