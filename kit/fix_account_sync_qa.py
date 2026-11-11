"""Engineer Designs: QA pass over the Account and sync frames (PR #155) plus decisions of record (Products Research, Phase 1).
1. The acct-*, sync-*, devices-*, signout-* frames are regenerated from kit/acct_frames.py (the source of PR #155; regenerating with the old source reproduced the artifact byte for byte) with: no account name (an account has only an email),
   three code formats drawn correctly (8-character email code, 6-digit authenticator code, XXXXX-XXXXX recovery code), two-factor closed state after five wrong codes, ten-minute device approval with a two-way code comparison and a codes-don't-match state,
   password change marked Planned, conflicts as “Kept the newer change” with “Use the other value”, first-sync wording, trust age as “Trusted since 12 Jul 2026”, too-new devices “until 14:20”.
2. kit/acct_qa_patches.py: fixes to the other frames of the QA slice (devices, welcome, scopes, device-*, block-*, redact-*, editor-*, hunk-*, profile-*, review-comments-*, details-popover*, thread-details*).
Idempotent: does nothing once acct-device-codes-mismatch exists. Run from the repo root."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acct_lib  # noqa: E402
import acct_frames  # noqa: E402
from acct_lib import Base  # noqa: E402

P = os.environ.get('ACCT_TARGET', 'artifacts/engineer-designs.html')
s = open(P, encoding='utf-8').read()
if 'id="acct-device-codes-mismatch"' in s:
    sys.exit(0)

import acct_qa_patches  # noqa: E402
B = Base(s)
frames = [(i, l, acct_qa_patches.relocate_pop(h)) for i, l, h in acct_frames.build(B, s)]
ORDER = [i for i, _, _ in frames]
NEW_AFTER = {'acct-2fa-closed': 'acct-2fa-wrong', 'acct-device-codes-mismatch': 'acct-device-denied',
             'acct-reauth': 'acct-password-other-device', 'acct-reauth-checking': 'acct-reauth', 'acct-reauth-wrong-password': 'acct-reauth-checking',
             'acct-reauth-throttled': 'acct-reauth-wrong-password', 'acct-reauth-network': 'acct-reauth-throttled', 'acct-reauth-narrow': 'acct-reauth-network',
             'acct-reauth-before-remove': 'acct-reauth-narrow',
             'acct-settings-signed-in-windows': 'acct-settings-signed-in', 'devices-list-windows': 'devices-list',
             'signout-everywhere': 'signout-confirm', 'acct-reauth-before-signout-everywhere': 'signout-everywhere'}


def h2(html):
    return re.search(r'<h2>(.*?)</h2>', html, re.S).group(1)


replaced = added = 0
for sid, _, html in frames:
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    if m:
        s = s[:m.start()] + html + s[m.end():]
        # keep the nav link text in step with the heading
        s = re.sub(r'(<a href="#%s">).*?(</a>)' % re.escape(sid), lambda mm: mm.group(1) + h2(html) + mm.group(2), s, count=1)
        replaced += 1
for sid, anchor in NEW_AFTER.items():
    html = [h for i, _, h in frames if i == sid][0]
    a = s.index('<section id="%s"' % anchor)
    b = s.index('</section>', a) + 10
    s = s[:b] + html + s[b:]
    m = re.search(r'<a href="#%s">.*?</a>' % re.escape(anchor), s)
    s = s[:m.end()] + '<a href="#%s">%s</a>' % (sid, h2(html)) + s[m.end():]
    added += 1

s = acct_qa_patches.apply(s)

n = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)
open(P, 'w', encoding='utf-8').write(s)
print('sections', n, 'regenerated', replaced, 'added', added)
