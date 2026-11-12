"""Shared contrast tokens (2026-11-12). Idempotent; run from the repo root.
Edits engineer-designs, crew-designs, components, crew-motion only (Planner, Account, Notes, Studio,
orbyn.dev and Motion are on hold and untouched).

  --t3  Light .56 -> .60   Dark .56 -> .58   Dim .62 -> .64   (every text use reaches >= 4.5:1)
  --amber-text (Light)  #9a5705 -> #8f5004
  --red (Light, Engineer-family files)  #d42a2a -> #c22020 (Crew Designs already used it); --danger-bg unchanged
  text that used --t4 (the muted-icon/border token) now uses --t3
"""
import re
FILES = ['engineer-designs', 'crew-designs', 'components', 'crew-motion']

T3 = [('--t3:rgba(0,0,0,.56)', '--t3:rgba(0,0,0,.60)'),
      ('--t3:rgba(255,255,255,.56)', '--t3:rgba(255,255,255,.58)'),
      ('--t3:rgba(255,255,255,.62)', '--t3:rgba(255,255,255,.64)')]
RED = ('--red:#d42a2a;--red-bg:rgba(239,68,68,.07)', '--red:#c22020;--red-bg:rgba(239,68,68,.07)')
AMBER = ('.app{--amber-text:#9a5705}', '.app{--amber-text:#8f5004}')
# text rules that used --t4: now --t3 (icons, chevrons, arrows and borders keep --t4)
T4TEXT = [
    ('.cm .pr{color:var(--t4);', '.cm .pr{color:var(--t3);'),
    ('.fgt.skip{color:var(--t4);', '.fgt.skip{color:var(--t3);'),
    ('.fc.skip{background:transparent;color:var(--t4)}', '.fc.skip{background:transparent;color:var(--t3)}'),
    ('font-size:10px;color:var(--t4);white-space:nowrap;display:none}', 'font-size:10px;color:var(--t3);white-space:nowrap;display:none}'),
    ('font-size:10px;color:var(--t4);white-space:nowrap}', 'font-size:10px;color:var(--t3);white-space:nowrap}'),
    ('.cmmi .k{margin-left:auto;font-family:var(--mono);font-size:10.5px;color:var(--t4)}', '.cmmi .k{margin-left:auto;font-family:var(--mono);font-size:10.5px;color:var(--t3)}'),
    ('.cmcode i{font-style:normal;color:var(--t4);', '.cmcode i{font-style:normal;color:var(--t3);'),
    ('.cmln2 .gn{text-align:right;padding-right:8px;color:var(--t4);', '.cmln2 .gn{text-align:right;padding-right:8px;color:var(--t3);'),
]
# token documentation swatches in Engineer Designs
DOC = [
    ('<b>Text 3</b><span class="swc" style="background:rgba(0,0,0,.56)"></span><span class="tin mono" style="width:132px;">rgba(0,0,0,.56)</span>',
     '<b>Text 3</b><span class="swc" style="background:rgba(0,0,0,.60)"></span><span class="tin mono" style="width:132px;">rgba(0,0,0,.60)</span>'),
    ('<b>Red</b><span class="swc" style="background:#d42a2a"></span><span class="tin mono" style="width:132px;">#d42a2a</span>',
     '<b>Red</b><span class="swc" style="background:#c22020"></span><span class="tin mono" style="width:132px;">#c22020</span>'),
    ('<b>Amber text</b><span class="swc" style="background:#9a5705"></span><span class="tin mono" style="width:132px;">#9a5705</span>',
     '<b>Amber text</b><span class="swc" style="background:#8f5004"></span><span class="tin mono" style="width:132px;">#8f5004</span>'),
]
COMP_DOC = [('--amber-text (#9a5705 light, 5.2:1 on #f6f6f6)', '--amber-text (#8f5004 light, 5.9:1 on #f6f6f6)'),
            ('t3 is 4.8:1 on the card in Light, 6.3:1 in Dark and 7.1:1 in Dim', 't3 is 5.7:1 on the card in Light, 6.8:1 in Dark and 7.8:1 in Dim')]

for f in FILES:
    p = 'artifacts/%s.html' % f
    h = open(p, encoding='utf-8').read()
    o = h
    pairs = T3 + [AMBER] + T4TEXT + DOC + COMP_DOC
    if f != 'crew-designs':
        pairs = pairs + [RED]
    for old, new in pairs:
        h = h.replace(old, new)
    open(p, 'w', encoding='utf-8').write(h)
    print(f, 'changed' if h != o else 'already done')
