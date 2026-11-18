#!/usr/bin/env python3
"""Sweep (2026-11-19, pass 23): the sidebar update pill draws the Orbyn mark, not a download arrow.

App (read only, orbyn-engineering origin/main): web/src/features/workspace/app-chrome/Updates.tsx, UpdatePill: the idle pill is
`<Logo size={16} />` then "Updates available" + (count > 0 ? " · N" : ""); Updating n/m uses a spinner and Update failed an alert icon.
web/src/product/ui/Logo.tsx: the 16 mark is drawn on the pixel grid (ring, prompt, underscore in currentColor, dot in --logo-accent);
web/src/styles/shell.css .update-pill: 28px high, one line, gap 6px, colour textSoft. The artifact already has that exact 16 mark as symbol #m-eng-16
(and its CSS `.app{--logo-accent}`), so the pill reuses it; the mark takes the pill's text colour (style="color:inherit"), as currentColor does in the app.

Frames that draw the neutral pill with a download arrow: update, update-current, update-notes, update-notes-library (4 pills, 4 frames).
Text and counts already match the code and the dialog rows (app + 2 engines + library = 4, library current = 3), so only the icon changes.
Not touched: update-sources (Planned: its pills name sources, which the code does not do yet; the download arrow there is part of that proposal), and the
"Update pill and dialog row" card in the Brand frame, which already draws the mark.

Idempotent: python3 kit/fix_engineer_update_pill.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
Writes audit/fix-pr-ids-23.json (merges the key "update-pill").
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
OLD = '<svg class="ic sm"><use href="#i-download"/></svg>Updates available · '
NEW = '<svg class="mk" width="16" height="16" aria-hidden="true" style="color:inherit"><use href="#m-eng-16"/></svg>Updates available · '
FRAMES = ['update', 'update-current', 'update-notes', 'update-notes-library']

src = open(PATH, encoding='utf-8').read()
changed, occ, out, pos = [], 0, [], 0
for m in re.finditer(r'<section id="([^"]+)".*?</section>', src, re.S):
    sec = m.group(0)
    n = sec.count(OLD)
    new = sec
    if n:
        if m.group(1) not in FRAMES or n != 1:
            sys.exit('unexpected pill in %s (%d)' % (m.group(1), n))
        new = sec.replace(OLD, NEW)
        changed.append(m.group(1))
        occ += n
    out.append(src[pos:m.start()])
    out.append(new)
    pos = m.end()
out.append(src[pos:])
res = ''.join(out)
if changed:
    if changed != FRAMES:
        sys.exit('expected %s, found %s' % (FRAMES, changed))
    # the other pills stay: update-sources keeps its six Planned pills
    assert res.count('#i-download"/></svg>Updates available') == 0
    open(PATH, 'w', encoding='utf-8').write(res)
print('pills changed %d in frames %s' % (occ, changed))
if res.count('<use href="#m-eng-16"/></svg>Updates available · ') != 4:
    sys.exit('expected 4 mark pills')

ids = os.path.join(ROOT, 'audit', 'fix-pr-ids-23.json')
data = json.load(open(ids)) if os.path.exists(ids) else {}
ENTRY = {'artifact': 'engineer-designs.html', 'kit': 'kit/fix_engineer_update_pill.py', 'changed': FRAMES, 'changed_count': len(FRAMES), 'pills_changed': 4}
if data.get('update-pill') != ENTRY:
    data['update-pill'] = ENTRY
    json.dump(data, open(ids, 'w'), indent=1)
    open(ids, 'a').write('\n')
