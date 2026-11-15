#!/usr/bin/env python3
"""Claims sweep (B), second part: the remaining account, sync, devices, sign-out and connected-app frames are TARGET DESIGN.

Same rule and same markup as kit/fix_claims_sweep_b1.py: the beta ships with the account gate OFF in every distributed
build (no sign-in, no sync, no devices, no sign-out flows; the Engine client is debug/test-only). Each of the 72 frames
in kit/claims_sweep_b2_ids.json keeps its id, layout and content and gets the muted "After the beta" label beside its
heading plus one closing sentence in its description. Nothing else changes. The claims list (end-to-end, encrypted,
can't read, nothing leaves this machine, secure, sandbox, dollars, last seen) was searched in these frames: no hit that
is a claim, so no wording is removed.

Idempotent: a frame that already has the label is skipped. Run from the repository root:
  python3 kit/fix_claims_sweep_b2.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PATH = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
ids = json.load(open(os.path.join(HERE, 'claims_sweep_b2_ids.json')))['second']
src = open(PATH, encoding='utf-8').read()

ACCOUNT = 'Target design: the account is off in this beta build.'
if '.sbb-label' not in src:
    sys.exit('B1 label CSS missing: sweep B1 must be on main first')


def label(sid, sentence):
    global src
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    b = src.index('</section>', a) + len('</section>')
    sec = src[a:b]
    if 'sbb-label' in sec:
        return 0
    h_end = sec.index('</h2>')
    if sec[h_end:h_end + len('</h2><p>')] != '</h2><p>':
        sys.exit('no description paragraph after the heading in %s' % sid)
    p_end = sec.index('</p>', h_end)
    sec = (sec[:h_end] + '<span class="sbb-label">After the beta</span>' + sec[h_end:p_end]
           + ' <span class="sbb-note">' + sentence + '</span>' + sec[p_end:])
    src = src[:a] + sec + src[b:]
    return 1


n = sum(label(sid, ACCOUNT) for sid in ids)
open(PATH, 'w', encoding='utf-8').write(src)
print('ok: %d target frames carry the label' % len(ids))
