#!/usr/bin/env python3
"""Engineer Designs: Confirm it's you covers ONE action (Engineering 2's review).

A confirmation covers one action (and one device when it removes a device), is used up by its first use, and signing in does not
count as one. Every "not asked within 10 minutes of signing in" line is replaced by one plain line in the dialog and in the frame
text: "This confirms one action." (for remove device: "This confirms removing this device."). The 10-minute figures that mean
something else (device approval expiry) stay.
Idempotent: does nothing once acct-reauth carries the new sentence.  Run from the repo root.
"""
import re
import sys

P = sys.argv[1] if len(sys.argv) > 1 else 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()
if 'Signing in does not count' in re.search(r'<section id="acct-reauth">.*?</section>', s, re.S).group(0):
    sys.exit(0)


def section(sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    assert m, sid
    return m


def patch(sid, fn):
    global s
    m = section(sid)
    new = fn(m.group(0))
    assert new != m.group(0), 'no change in ' + sid
    s = s[:m.start()] + new + s[m.end():]


def rep(h, old, new, count=1):
    assert old in h, old[:90]
    return h.replace(old, new, count)


OLD_LINE = '<div class="ac-sub">You won’t be asked again if you signed in within the last 10 minutes.</div>'
NEW_LINE = '<div class="ac-sub">This confirms one action.</div>'
REMOVE_LINE = '<div class="ac-sub">This confirms removing this device.</div>'
DIALOGS = ['acct-reauth', 'acct-reauth-checking', 'acct-reauth-wrong-password', 'acct-reauth-throttled', 'acct-reauth-network',
           'acct-reauth-narrow', 'acct-reauth-before-signout-everywhere', 'acct-reauth-before-delete-account']
for sid in DIALOGS:
    patch(sid, lambda h: h.replace(OLD_LINE, NEW_LINE))
patch('acct-reauth-before-remove', lambda h: h.replace(OLD_LINE, REMOVE_LINE))

patch('acct-reauth', lambda h: rep(
    h, 'It is not asked if you signed in within the last 10 minutes. The dialog asks for the password, says it won’t ask again for ten minutes after a sign-in, and has Cancel and Confirm.',
    'Signing in does not count: each confirmation covers one action (and one device when it removes a device) and is used up by its first use, so the next sensitive '
    'action asks again. The dialog asks for the password, says “This confirms one action.”, and has Cancel and Confirm.'))
patch('acct-reauth-before-remove', lambda h: rep(
    h, '(unless the person signed in within the last 10 minutes)',
    '(signing in does not count). The dialog says “This confirms removing this device.”: the confirmation covers this one device and is used up by its first use'))
for sid, what in (('acct-reauth-before-signout-everywhere', 'This confirms one action.'),
                  ('acct-reauth-before-delete-account', 'This confirms one action.')):
    patch(sid, lambda h, what=what: rep(
        h, '(unless the person signed in within the last 10 minutes)',
        '(signing in does not count). The dialog says “%s” and the confirmation is used up by its first use' % what))
patch('devices-remove-confirm', lambda h: rep(
    h, 'The default button is Cancel; the red button is the destructive one.',
    'The default button is Cancel; the red button is the destructive one. Remove then asks for the password (acct-reauth-before-remove); that confirmation covers this one device and is used up by its first use.'))
patch('signout-everywhere', lambda h: rep(
    h, 'It asks for the password again (acct-reauth-before-signout-everywhere).',
    'It asks for the password again (acct-reauth-before-signout-everywhere); that confirmation covers this one action and is used up by its first use.'))

left = [i for i, body in re.findall(r'<section id="([^"]+)">(.*?)</section>', s, re.S)
        if re.search(r'signed in within|won’t be asked again|won\'t be asked again|not asked if you signed', re.sub(r'<[^>]+>', ' ', body), re.I)]
assert not left, left
open(P, 'w', encoding='utf-8').write(s)
print('ok')
