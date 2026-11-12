"""Studio loading frames for its main screens (header stays, rows are quiet skeletons, 400 ms rule)."""
import re
p = 'artifacts/studio-designs.html'
S = open(p, encoding='utf-8').read()
if 'id="library-loading"' in S:
    print('already'); raise SystemExit
def balanced(s, start, tag='div'):
    depth = 0
    for m in re.finditer(r'<(/?)%s\b' % tag, s[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return s[start:start + m.end() + s[start + m.end():].find('>') + 1]
SK = lambda ws: '<div class="pad" style="gap:12px;padding-top:16px">' + ''.join('<div class="skel" style="width:%s;height:%dpx"></div>' % (w, h) for w, h in ws) + '</div>'
ROWS = SK([('100%', 44), ('100%', 44), ('100%', 44), ('100%', 44), ('70%', 44)])
SPECS = [
 ('projects', 'library-loading', 'Library · Loading', 'The Library keeps its header, tabs and New project; only the rows wait.', 'tabs2', ROWS),
 ('export-queue', 'queue-loading', 'Export queue · Loading', 'The queue keeps its header and actions; the rows wait as quiet skeletons.', 'ph', ROWS),
 ('drafts', 'drafts-loading', 'Social posts · Loading', 'Social posts keeps its header and filters; the table rows wait.', 'filters', ROWS),
 ('editor', 'editor-loading', 'Editor · Loading', 'The editor opens with its header and tabs at once; the canvas and scene strip wait as a quiet skeleton.', 'hdr', SK([('100%', 280), ('100%', 56)])),
]
SENT = ' Nothing shows until 400 ms have passed, so a quick answer never flashes a skeleton. With reduced motion the skeleton is still.'
for src, nid, title, desc, keep, body in SPECS:
    m = re.search(r'<section[^>]*\bid="%s"[^>]*>.*?</section>' % src, S, re.S)
    t = m.group(0)
    k = t.find('<main')
    mend = t.find('</main>')
    head_start = t.find('<div class="%s"' % keep, k)
    head = balanced(t, head_start)
    cut = head_start + len(head)
    new = t[:cut] + ' ' + body + t[mend:]
    new = re.sub(r'<section([^>]*)\bid="%s"' % src, r'<section\1id="%s"' % nid, new, count=1)
    new = re.sub(r'<h2>[^<]*</h2><p>[^<]*</p>', '<h2>%s</h2><p>%s</p>' % (title, desc + SENT), new, count=1)
    S = S.replace(t, t + new, 1)
    # nav
    S = S.replace('<a href="#%s">' % src, '<a href="#%s">' % src, 1)
    toc = re.search(r'<a href="#%s">([^<]*)</a>' % src, S)
    if toc:
        S = S.replace(toc.group(0), toc.group(0) + '<a href="#%s">%s</a>' % (nid, title), 1)
open(p, 'w', encoding='utf-8').write(S); print('changed studio loading')
