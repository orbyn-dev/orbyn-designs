"""Engineer Designs: second by-eye pass over the acct-*, sync-*, devices-* and signout-* frames (after PR #157).
Defects found by looking at every frame in Light, Dark and Dim:
  - acct-reauth-before-remove and acct-reauth-before-signout-everywhere stacked two dialogs and the front one cut through the back one: the confirmation now hands over to the single Confirm it's you dialog.
  - Device counts agree: the Account page says Devices · 5 (it shows three and Manage devices lists all five); Sign out everywhere says all 5 devices.
  - devices-removed keeps Work laptop (only Mac mini was removed); devices-remove-too-new: trusted 13:20, too new until 14:20; devices-waiting-approval: space under the request card.
  - acct-password-other-device: no Planned pill on the Sign in heading (the frame text says the change is Planned).
  - signout-other-device-removed: the footer is the plain Settings row (the device is signed out).
  - sync-line: the legend no longer covers the chat text; sync-popover-sample-later: the header says Syncing… while a zone is syncing.
Regenerates the frames from kit/acct_frames.py; deterministic, so a second run changes nothing. Run from the repo root."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acct_lib  # noqa: E402,F401
import acct_frames  # noqa: E402
import acct_qa_patches  # noqa: E402
import acct_slice_patches  # noqa: E402
from acct_lib import Base  # noqa: E402

P = os.environ.get('ACCT_TARGET', 'artifacts/engineer-designs.html')
s = open(P, encoding='utf-8').read()
before = s
B = Base(s)
frames = [(i, l, acct_qa_patches.relocate_pop(h)) for i, l, h in acct_frames.build(B, s)]


def h2(html):
    return re.search(r'<h2>(.*?)</h2>', html, re.S).group(1)


replaced = 0
for sid, _, html in frames:
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    if not m:
        continue
    s = s[:m.start()] + html + s[m.end():]
    s = re.sub(r'(<a href="#%s">).*?(</a>)' % re.escape(sid), lambda mm: mm.group(1) + h2(html) + mm.group(2), s, count=1)
    replaced += 1
if '.app.uni.win>.tb{padding-left:12px}' not in s:  # the CSS patches are already in the file after PR #157; apply() would only add duplicates
    s = acct_slice_patches.apply(s)
s = s.replace('.ac-zone.later{opacity:.9}', '.ac-zone.later{opacity:1}')  # the sample rows' 12 px text measured 4.03:1 in Light; full opacity passes 4.5:1
s = s.replace('.x2tools{opacity:.9}', '.x2tools{opacity:1}')  # the Tools row's count (11.5 px, t3) measured 3.97:1 in Light at .9 opacity; every sidebar uses it
open(P, 'w', encoding='utf-8').write(s)
print('regenerated', replaced, 'changed' if s != before else 'no change')
