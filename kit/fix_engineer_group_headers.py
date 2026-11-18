#!/usr/bin/env python3
"""Engineer group headers never overlap a section title (pass 26). Same fix as fix_crew_group_headers.py (#344).

Cause: some frame sections carry more `</div>` than they open. The first stray one closes `<div class="wrap">` (the flex
column with the 52 px gap and the 1200 px width). Everything after it (767 of 903 sections, 19 of 21 group
headers) is a plain child of <body>: no gap, no column. A group
header has margin-bottom:-30px (22 px above its title = 52 - 30), so with no gap it ends 30 px inside the title.

Fix, page chrome only (no frame section is touched): <body> carries the column and the gap, `.wrap` becomes display:contents,
and the blocks get the 1200 px column in either parent. Four style lines, added to the end of the head <style> block.
The stray `</div>` stay (frames byte-identical); they are listed in audit/pass-26-eng-headers-notes.md.
Planner has the same 1-header overlap; it is held by Products Research and left alone here (follow-up).
Edits artifacts/engineer-designs.html in place; idempotent (a second run changes nothing).
The page is built once (build_eng.py / build_planner.py read a scratch source) and patched in place by fix_*.py, so this
patch is the durable place; a rebuild must be followed by this script.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
MARK = '/* pass 26: group headers */'
RULES = (MARK + '\n'
         'body{display:flex;flex-direction:column;gap:52px}\n'
         '.wrap{display:contents}\n'
         'body>section,body>p.group-h,.wrap>header,.wrap>section,.wrap>p.group-h{width:100%;max-width:1200px;margin-inline:auto}\n')
PAGES = [('engineer-designs.html', 21)]


def net_close(h):
    return len(re.findall(r'</div>', h)) - len(re.findall(r'<div[\s>]', h))


for name, n_groups in PAGES:
    path = os.path.join(ART, name)
    src = open(path, encoding='utf-8').read()
    assert src.count('<p class="group-h">') == n_groups, (name, src.count('<p class="group-h">'))
    secs = re.findall(r'<section id="([^"]+)">.*?</section>', src, re.S)
    stray = [m.group(1) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', src, re.S) if net_close(m.group(0)) > 0]
    if MARK not in src:
        end = src.index('</style>')
        assert src.index('<div class="wrap">') > end
        src = src[:end] + RULES + src[end:]
        open(path, 'w', encoding='utf-8').write(src)
        state = 'changed'
    else:
        state = 'no change'
    assert src.count(MARK) == 1
    print('%s: %s; %d group headers, %d sections, %d with an extra </div> (left as they are): %s' % (name, state, n_groups, len(secs), len(stray), stray[:3]))
