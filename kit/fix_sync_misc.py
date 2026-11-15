"""Curly apostrophes in visible text, unique SVG ids, composer-menus-engine in the Engineer nav (idempotent)."""
import re, collections
def rw(path, fn):
    s = open(path, encoding='utf-8').read(); o = s
    s = fn(s)
    if s != o:
        open(path, 'w', encoding='utf-8').write(s); print('changed', path)

APOS = re.compile(r"(?<=[A-Za-z])'(?=[a-z])")
def curly(s):
    head, sep, body = s.partition('</style>')
    if not sep:
        return s
    parts = re.split(r'(<script.*?</script>|<[^>]*>)', body, flags=re.S)
    out = []
    for p in parts:
        if p.startswith('<'):
            out.append(p)
        else:
            out.append(APOS.sub('’', p))
    return head + sep + ''.join(out)
for f in ('engineer', 'orbyn-dev', 'motion'):
    rw('artifacts/%s-designs.html' % f, curly)
rw('artifacts/components.html', curly)

# nav link for composer-menus-engine
def nav(s):
    if 'href="#composer-menus-engine"' in s:
        return s
    m = re.search(r'<section[^>]*\bid="composer-menus-engine"[^>]*><h2>([^<]*)</h2>', s)
    if not m:
        return s
    a = '<a href="#composer-menus">'
    i = s.find(a)
    j = s.find('</a>', i) + 4 if i >= 0 else -1
    if j < 4:
        return s
    return s[:j] + '<a href="#composer-menus-engine">%s</a>' % m.group(1) + s[j:]
rw('artifacts/engineer-designs.html', nav)

# ---- unique ids: identical duplicate icon symbols keep one definition; other repeated ids get a per-section suffix
ARTS = ['planner', 'engineer', 'notes', 'studio', 'account', 'orbyn-dev', 'motion']
def uniq(s):
    # 1. duplicate <symbol id="..."> definitions
    seen = set()
    def sym(m):
        k = m.group(1)
        if k in seen:
            return ''
        seen.add(k)
        return m.group(0)
    s = re.sub(r'<symbol id="([^"]+)"[^>]*>.*?</symbol>', sym, s, flags=re.S)
    # 2. repeated ids in sections
    ids = collections.Counter(re.findall(r'\bid="([^"]+)"', s))
    dup = [k for k, v in ids.items() if v > 1]
    if not dup:
        return s
    def sec(m):
        sid = m.group(1)
        t = m.group(0)
        for k in dup:
            if ('id="%s"' % k) in t and k != sid:
                new = '%s-%s' % (k, sid)
                t = t.replace('id="%s"' % k, 'id="%s"' % new)
                t = t.replace('aria-labelledby="%s"' % k, 'aria-labelledby="%s"' % new)
                t = t.replace('aria-describedby="%s"' % k, 'aria-describedby="%s"' % new)
                t = t.replace('href="#%s"' % k, 'href="#%s"' % new)
        return t
    return re.sub(r'<section[^>]*\bid="([^"]+)"[^>]*>.*?</section>', sec, s, flags=re.S)
for f in ARTS:
    rw('artifacts/%s-designs.html' % f, uniq)
rw('artifacts/components.html', uniq)

# ---- ids.txt regenerated from the Engineer Designs sections; phase-0 page says it is a snapshot
import pathlib
eng = open('artifacts/engineer-designs.html', encoding='utf-8').read()
sections = re.findall(r'<section[^>]*\bid="([^"]+)"', eng)
txt = '\n'.join(sections) + '\n'
p = pathlib.Path('briefs/engineering-design-match/ids.txt')
if not p.exists() or p.read_text() != txt:
    p.write_text(txt); print('changed', p, len(sections))
def phase0(s):
    a = 'all 221, read from its HTML.'
    if a in s:
        s = s.replace(a, 'all 221 at the time (a Phase 0 snapshot; Engineer Designs has since grown to %d sections, listed in briefs/engineering-design-match/ids.txt), read from its HTML.' % len(sections))
    return s
rw('artifacts/engineering-phase-0.html', phase0)
