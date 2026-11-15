"""Components logo-family full pass (2026-11-15). Idempotent; run from the repo root.
Edits only text that misdescribed what is drawn in artifacts/components.html (section logo-family), and the same
strings in kit/fix_logo_family.py so a rebuild does not bring them back:
  1. the files line showed 'assets/-logo/' because '<product>' was parsed as a tag -> escaped
  2. 'Every mark is one ring ... with one dot' -> the umbrella mark has no dot; the 16/20/24 px drawings are hand-set
     (their ring and dot sizes differ from the 512 grid; Notes' ring is a little smaller)
  3. 'Smallest size: 16 px full colour' -> the Planner and Notes dots are ink, so no colour claim
The marks themselves are not touched."""
EDITS = [
    ('Files: assets/<product>-logo/ for each', 'Files: assets/&lt;product&gt;-logo/ for each', 'Files: assets/&lt;product&gt;-logo/ for each'),
    ('Every mark is one ring (radius 124.5, stroke 29 on the 512 grid) with one dot (radius 31) centred on it. What changes from app to app is the glyph inside, the dot’s position round the ring and the dot’s accent.',
     'Every app mark on the 512 grid is one ring (radius 124.5, stroke 29) with one dot (radius 31) centred on it; the umbrella mark is the ring alone. What changes from app to app is the glyph inside, the dot’s position round the ring and the dot’s accent. The 24, 20 and 16 px drawings are hand-set, not scaled copies: their ring and dot sizes are set by hand for each size, and the Notes ring is drawn a little smaller.'),
    ('16 px full colour, with the hand-set 16, 20 and 24 px drawings.', '16 px, with the hand-set 16, 20 and 24 px drawings.'),
]
for P, src_edits in (('artifacts/components.html', EDITS), ('kit/fix_logo_family.py', EDITS)):
    h = open(P, encoding='utf-8').read()
    for e in src_edits:
        old, new = e[0], e[1]
        if P.endswith('.py') and old.startswith('Files:'):
            new = 'Files: assets/&lt;product&gt;-logo/ for each'
        if old in h:
            assert h.count(old) == 1, (P, old[:50])
            h = h.replace(old, new)
        else:
            assert new in h, (P, old[:50])
    open(P, 'w', encoding='utf-8').write(h)
print('ok')
