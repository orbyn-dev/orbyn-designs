#!/usr/bin/env python3
"""Sign-up email code: 8 characters (K7QM-R4TW) in one field, not six digit boxes.
Planner and Account Designs. Idempotent. Two-factor / pairing 482 913 frames are left alone."""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent / 'artifacts'
SAMPLE = 'K7QM-R4TW'
CSS = ('.cfield{display:flex;align-items:center;justify-content:center;height:52px;border-radius:10px;'
       'border:1px solid var(--line2);background:var(--main);font-family:var(--mono);font-size:20px;'
       'letter-spacing:.14em;color:var(--t1);text-transform:uppercase}'
       '.cfield.on{border-color:var(--t2);box-shadow:0 0 0 3px var(--sel)}'
       '.cfield.err{border-color:var(--red)}'
       '.cfield .cph{color:var(--t3)}')
BOX = re.compile(r'<div class="cboxes" role="group" aria-label="6-digit code">(.*?)</div>', re.S)

def field(m):
    inner = m.group(1)
    chars = re.findall(r'<span class="cbox[^"]*">([^<]*)</span>', inner)
    on = 'cbox on' in inner
    err = 'cbox err' in inner
    n = len([c for c in chars if c.strip()])
    cls = 'cfield' + (' on' if on else '') + (' err' if err else '')
    if n == 0:
        body = '<span class="cph">ABCD-EFGH</span>'
    elif n < 6:
        body = SAMPLE[:5]
    else:
        body = SAMPLE
    return f'<div class="{cls}" role="group" aria-label="8-character code">{body}</div>'

def sec_bounds(s, i):
    m = re.search(r'<section[^>]* id="%s"' % i, s)
    return m.start(), s.find('</section>', m.start()) + 10

def edit(path, sections, emails=()):
    p = root / path
    s = p.read_text()
    o = s
    if '.cfield{' not in s:
        s = s.replace('.cbox.err{border-color:var(--red)}', '.cbox.err{border-color:var(--red)}' + CSS, 1)
    for i in sections:
        a, b = sec_bounds(s, i)
        t = s[a:b]
        t = BOX.sub(field, t)
        t = t.replace('We sent a 6-digit code to sam@example.com.', 'Enter the 8-character code we emailed to sam@example.com.')
        t = t.replace('the six-box code step', 'the code step')
        s = s[:a] + t + s[b:]
    for i in emails:
        a, b = sec_bounds(s, i)
        t = s[a:b].replace('482 913', SAMPLE).replace('482913', SAMPLE)
        s = s[:a] + t + s[b:]
    return p, o, s

# Planner
p, o, s = edit('planner-designs.html', ['verify', 'p-verify-ready', 'p-verify-throttled', 'p-signup-invite-rejected-later'])
s = s.replace('An emailed 6-digit code in six boxes that accept paste. Verify turns on at six digits.',
  'An emailed 8-character code in one field, grouped like K7QM-R4TW. It accepts paste with or without the hyphen or spaces, adds the hyphen after four characters, shows capitals and ignores case. The code never has 0, O, 1 or I. Verify turns on at eight characters.')
if s != o: p.write_text(s)
# Account
p, o, s = edit('account-designs.html', ['pv-signup-code', 'pv-phone', 'su-invite-rejected-later'], ['em-code', 'em-ops-log-codes'])
s = s.replace('Check your email: 6-digit code', 'Check your email: 8-character code')
s = s.replace('Six boxes that accept paste, Verify enabled at six digits,',
  'One field grouped like K7QM-R4TW that accepts paste with or without the hyphen or spaces, adds the hyphen after four characters, shows capitals and ignores case (the code never has 0, O, 1 or I), Verify enabled at eight characters,')
if s != o: p.write_text(s)
print('ok')
