"""Engineer Designs: by-eye QA pass over the acct-* and sync-* frames (and the devices-* and signout-* frames that share their source), after PR #156.
Regenerates the four groups from kit/acct_frames.py and adds the decisions of record:
  - Confirm it's you applies to exactly: removing a device, signing out every session, turning two-factor off (on orbyn.dev), changing protection (Planned) and deleting the account (acct-reauth-before-delete-account); signing out of one computer does not ask.
  - Sign out everywhere ends every session including this device's and lands on the signed-out state (signout-everywhere-done); devices stay in the device list; refused while deletion is scheduled (signout-everywhere-blocked).
  - Keep unsynced changes on this device is the default; Windows variants draw the Windows window controls; invite code is 16 characters XXXX-XXXX-XXXX-XXXX (Crockford base32: never I, L, O, U), case and hyphens ignored;
    no recovery-code display in the app; the email subline reads “Signed in on this device · Anh’s MacBook”.
Plus the CSS fixes found by looking (see acct_slice_patches.py). Idempotent: does nothing once acct-reauth-before-delete-account exists. Run from the repo root."""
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
if 'id="acct-reauth-before-delete-account"' in s:
    sys.exit(0)

B = Base(s)
frames = [(i, l, acct_qa_patches.relocate_pop(h)) for i, l, h in acct_frames.build(B, s)]
NEW_AFTER = [('signout-everywhere-blocked', 'acct-reauth-before-signout-everywhere'), ('signout-everywhere-done', 'signout-everywhere-blocked'),
             ('acct-reauth-before-delete-account', 'signout-everywhere-done')]


def h2(html):
    return re.search(r'<h2>(.*?)</h2>', html, re.S).group(1)


replaced = added = 0
new_ids = {i for i, _ in NEW_AFTER}
for sid, _, html in frames:
    if sid in new_ids:
        continue
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    if m:
        s = s[:m.start()] + html + s[m.end():]
        s = re.sub(r'(<a href="#%s">).*?(</a>)' % re.escape(sid), lambda mm: mm.group(1) + h2(html) + mm.group(2), s, count=1)
        replaced += 1
for sid, anchor in NEW_AFTER:
    html = [h for i, _, h in frames if i == sid][0]
    a = s.index('<section id="%s"' % anchor)
    b = s.index('</section>', a) + 10
    s = s[:b] + html + s[b:]
    m = re.search(r'<a href="#%s">.*?</a>' % re.escape(anchor), s)
    s = s[:m.end()] + '<a href="#%s">%s</a>' % (sid, h2(html)) + s[m.end():]
    added += 1

s = acct_slice_patches.apply(s)
n = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)
open(P, 'w', encoding='utf-8') .write(s)
print('sections', n, 'regenerated', replaced, 'added', added)
