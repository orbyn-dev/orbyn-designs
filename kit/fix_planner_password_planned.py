#!/usr/bin/env python3
"""Mark change password Planned in Planner Designs (the Engine has no change-password route yet).

Decision of record (Products Research): same rule as Engineer's acct-password-*.
- Every Settings › Account “Password” row gets the Planned pill.
- The nine p-set-account-password* frames, settings-account and p-set-account-error get the sentence
  “Planned: the Engine has no change-password route yet.” in their text.
- p-set-account-password-other-device gets the pill on its own line under its quiet line.
No ids are renamed. Idempotent.
"""
import re, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PL = os.path.join(ROOT, 'artifacts', 'planner-designs.html')
PILL = '<span class="st planned"><i class="sd"></i>Planned</span>'
SENT = ' Planned: the Engine has no change-password route yet.'
IDS = ['p-set-account-password', 'p-set-account-password-checking', 'p-set-account-password-wrong',
       'p-set-account-password-weak', 'p-set-account-password-mismatch', 'p-set-account-password-error',
       'p-set-account-password-done', 'p-set-account-password-too-new',
       'p-set-account-password-other-device', 'settings-account', 'p-set-account-error']

s = open(PL, encoding='utf-8').read()
orig = s

# 1) the Password row label, everywhere it appears in Settings › Account backgrounds
s = s.replace('<span>Password</span><b>', '<span>Password ' + PILL + '</span><b>')

# 2) frame text sentence
for i in IDS:
    m = re.search(r'(<section id="%s"><h2>.*?</h2><p>)(.*?)(</p>)' % re.escape(i), s, re.S)
    if m and 'no change-password route' not in m.group(2):
        s = s[:m.end(2)] + SENT + s[m.end(2):]

# 3) other-device: the pill goes on its own line under the quiet line
q = 'Your password was changed on another device. Sign in with the new one.'
BLK = '<span style="display:block;margin-top:6px">' + PILL + '</span>'
inline = q + ' ' + PILL + '</span>'
if inline in s:
    s = s.replace(inline, q + BLK + '</span>', 1)
elif (q + BLK) not in s and (q + '</span>') in s:
    s = s.replace(q + '</span>', q + BLK + '</span>', 1)

if s != orig:
    open(PL, 'w', encoding='utf-8').write(s)
    print('changed')
else:
    print('no change')
