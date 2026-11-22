#!/usr/bin/env python3
"""Engineer page, small fixes 4 (lead rulings after pass 68; code decides, frames decide look).

1. device-launcher-disabled: the app's + menu leaves Devices out when the service reports none (no disabled row, no reason). The Devices row and its
   reason row go; title, caption and the TOC link say so. The other + menu frames already say "Devices ... when the service offers them" (checked, unchanged).
2. s-x-instance-editor, -error: unchanged. Both frames draw a list with Claude Code instances (Personal, Work) and Edit on them, so "Claude Code . Personal" is edit-an-existing-instance.
3. Usage Limits title: unchanged (ruling).
4. Sample sentences: "Sign in with codex." becomes "Sign in with Codex.", "Sign in with claude." becomes "Sign in with Claude." (also the quoted sample in two captions).
5. enginehost-picker-missing: the Planned pill leaves the search field (search is built).
6. Crew views flyout: unchanged (ruling).
Idempotent: does nothing once the device-launcher-disabled title reads "no device reported". `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


NEW_TITLE = 'Device: no device reported'
if NEW_TITLE in sec(out, 'device-launcher-disabled').group(0):
    assert 'Sign in with codex.' not in out
    print('already applied: nothing to do')
    sys.exit(0)
assert 'Device: the entry where the toolchain is missing' in sec(out, 'device-launcher-disabled').group(0), 'partly applied'


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


def edit(sid, fn):
    global out
    m = sec(out, sid)
    new = fn(m.group(0))
    assert new != m.group(0), sid
    out = out[:m.start()] + new + out[m.end():]


# ---- 1. device-launcher-disabled
ROW = ('<div class="mi" role="menuitem" aria-disabled="true" style="opacity:.55;cursor:default"><svg class="ic sm" aria-hidden="true"><use href="#i-phone"/></svg>Devices</div>'
       '<div class="mi" style="margin-top:-8px;padding-top:0;height:auto;color:var(--t3);font-size:11.5px;line-height:1.4;cursor:default;white-space:normal;align-items:flex-start"><span style="width:14px;flex:none"></span>'
       '<span>Needs Xcode or the Android tools on the computer that runs Orbyn’s service. This one has neither.<span class="st beta" style="margin-left:8px;vertical-align:middle"><i class="sd"></i>Beta</span></span></div>')
CAPTION = ('Where the service reports no devices (the computer that runs it has neither Xcode nor the Android tools), the + launcher leaves Devices out: there is no row, disabled or otherwise, and no reason under it, '
           'so the menu goes from Review and comments straight to Library. The entry comes back by itself once the service reports a device (previous frame). The setup hub is reached from the Details popover’s Tools row. '
           'A phone does not show the entry at all. The Devices tab is Beta: the app has no device panel yet (H20 to H27 and H31 are open), and Engineering 1 builds it this sprint. '
           'The menu also lists Linked threads after Tools, and Crew views is Planned (a disabled row, no arrow), as in the app.')


def dev(t):
    t = once(t, '<h2>Device: the entry where the toolchain is missing</h2>', '<h2>%s: the + launcher omits Devices</h2>' % NEW_TITLE)
    t = once(t, ROW, '')
    m = re.search(r'(<section id="[^"]*"><h2>.*?</h2><p>)(.*?)(</p>)', t, re.S)
    assert m.group(2).startswith('Where the computer that runs Orbyn’s service has neither Xcode')
    return t[:m.start(2)] + CAPTION + t[m.end(2):]


edit('device-launcher-disabled', dev)
out = once(out, '<a href="#device-launcher-disabled">Device: the entry where there is no toolchain</a>',
           '<a href="#device-launcher-disabled">Device: no device reported</a>')

# ---- 5. the search field of the picker is built
edit('enginehost-picker-missing', lambda t: once(t, '<span>Search models</span><span class="st planned" style="margin-left:6px">Planned</span></div>', '<span>Search models</span></div>'))

# ---- 4. sample sentences
before = out.count('Sign in with codex.'), out.count('Sign in with claude.'), out.count('“Sign in with claude”')
assert before == (4, 1, 3), before
out = out.replace('Sign in with codex.', 'Sign in with Codex.').replace('Sign in with claude.', 'Sign in with Claude.').replace('“Sign in with claude”', '“Sign in with Claude”')

assert out != src
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
else:
    open(PATH, 'w', encoding='utf-8').write(out)
print('written', OUT or PATH)
