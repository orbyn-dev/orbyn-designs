#!/usr/bin/env python3
"""Drop the SDK-gate sentence from the Cursor frames, draw the first-run notice Info icon at 16 px, and fix a stale caption (app origin/main f8ca450e4, read only with `git show`).

1. "Cursor SDK use is also not yet allowed" (and the host-cursor "Terms" row) is gone: the Anthropic and Cursor permissions are granted with no open-source
   condition. What the code says stays: Cursor runs only behind ORBYN_ENGINE_HOST_CURSOR=1 with ORBYN_ENGINE_HOST set (host/mod.rs HostConfig.with_cursor, engine-host/src/main.mjs), so the frames stay Planned.
   The host-cursor-built-hidden "Terms" row becomes "On by default": Planned until the flag is on by default.
   The host-cursor-built-hidden caption's "no terms decision" goes too ("there is no key, and the tests use a stand-in engine").
2. NoticeCard.tsx draws lucide Info at size 16; the six first-run notice cards drew the 13 px #i-info symbol. Now an inline lucide Info at 16 px (as the refusal cards draw CircleAlert).
3. cursor-thread-acknowledged-details: the web reads the notice since app 5f259dc23 (cursorthread/api.ts GET .../engines/{engine}/notice; 404 reads as null; useEngineNotice in EngineNote.tsx). Caption now says so.

Run: python3 kit/fix_engineer_drop_sdk_gate_text.py [--out PATH]. Idempotent (second run prints "already applied"), all-or-none, counts asserted,
bytes outside the changed sentences and icons identical, ids / TOC / screen count unchanged.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else PATH
src = open(PATH, encoding='utf-8').read()

GATE = '; Cursor SDK use is also not yet allowed.'
GATE_NEW = '.'
HOST_GATE = ', and Cursor SDK use is also not yet allowed.'
HOST_GATE_NEW = '.'
TERMS_OLD = ('<div><b>Terms <span class="st planned" style="vertical-align:middle;margin-left:6px">Planned</span></b>'
             '<small>Cursor SDK use is not yet allowed, so every Cursor host frame is Planned.</small></div>')
TERMS_NEW = ('<div><b>On by default <span class="st planned" style="vertical-align:middle;margin-left:6px">Planned</span></b>'
             '<small>Cursor on the host runs only behind ORBYN_ENGINE_HOST_CURSOR=1, so every Cursor host frame is Planned until it is on by default.</small></div>')
TD_OLD = 'there is no key and no terms decision, and the tests use a stand-in engine.'
TD_NEW = 'there is no key, and the tests use a stand-in engine.'
CAP_OLD = ('The notice line shows once the web reads the notice; its client reads none today (cursorthread/api.ts), so the row shows the model until the real calls replace the stub.')
CAP_NEW = ('The notice line shows once the project has answered the notice: the web reads it from the service (GET /api/projects/{project}/engines/{engine}/notice in cursorthread/api.ts, a 404 reads as no notice), '
           'and until then the row shows the model.')
ICON_OLD = '<svg class="ic sm" aria-hidden="true" style="flex:none;margin-top:2px"><use href="#i-info"/></svg>'
ICON_NEW = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;margin-top:2px;width:16px;height:16px"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>')

GATE_SECTIONS = ['cursor-thread-mode-picker', 'cursor-thread-mode-refused', 'cursor-thread-first-run', 'cursor-thread-first-run-engine', 'cursor-thread-mode-picker-narrow',
                 'cursor-thread-mode-refused-narrow', 'cursor-thread-first-run-narrow', 'cursor-thread-first-run-engine-narrow', 'cursor-thread-acknowledged',
                 'cursor-thread-acknowledged-details', 'cursor-thread-mode-refused-auto-edits', 'cursor-thread-mode-refused-auto-edits-narrow', 'cursor-thread-refused-engine',
                 'cursor-thread-refused-engine-narrow', 'cursor-thread-details-other-engine']  # 15
HOST_SECTIONS = ['host-cursor-built-hidden', 'host-cursor-built-hidden-narrow']
ICON_SECTIONS = ['cursor-thread-first-run', 'cursor-thread-first-run-narrow', 'host-cursor-continue-failed', 'host-cursor-continue-failed-narrow',
                 'unmanaged-thread-first-run', 'unmanaged-thread-first-run-narrow']
DETAILS = 'cursor-thread-acknowledged-details'


def span_of(text, sid):
    a = text.index('<section id="%s">' % sid)
    return a, text.index('</section>', a) + len('</section>')


if 'not yet allowed' not in src and ICON_OLD not in src:
    print('already applied: nothing to do')
    sys.exit(0)


def sub_in(text, sid, old, new, count=1):
    a, b = span_of(text, sid)
    h = text[a:b]
    assert h.count(old) == count, (sid, old[:40], h.count(old))
    return text[:a] + h.replace(old, new) + text[b:]


out = src
for sid in GATE_SECTIONS:
    out = sub_in(out, sid, GATE, GATE_NEW)
for sid in HOST_SECTIONS:
    out = sub_in(out, sid, HOST_GATE, HOST_GATE_NEW)
    out = sub_in(out, sid, TERMS_OLD, TERMS_NEW)
    out = sub_in(out, sid, TD_OLD, TD_NEW)
out = sub_in(out, DETAILS, CAP_OLD, CAP_NEW)
for sid in ICON_SECTIONS:
    out = sub_in(out, sid, ICON_OLD, ICON_NEW)

assert 'not yet allowed' not in out and 'Cursor SDK use' not in out and 'terms decision' not in out
assert out.count(ICON_NEW) == 6 and src.count(ICON_OLD) == 6 and out.count(ICON_OLD) == 0


def undo(t):
    """Both versions reduced to the old text."""
    for sid in GATE_SECTIONS:
        a, b = span_of(t, sid)
        h = t[a:b].replace('app #1022, #1170, #1171) but run only with ORBYN_ENGINE_HOST_CURSOR=1 and ORBYN_ENGINE_HOST set, and no setting turns that on.',
                           'app #1022, #1170, #1171) but run only with ORBYN_ENGINE_HOST_CURSOR=1 and ORBYN_ENGINE_HOST set, and no setting turns that on' + GATE)
        t = t[:a] + h + t[b:]
    for sid in HOST_SECTIONS:
        a, b = span_of(t, sid)
        t = t[:a] + t[a:b].replace('so a person cannot reach it.', 'so a person cannot reach it' + HOST_GATE).replace(TERMS_NEW, TERMS_OLD).replace(TD_NEW, TD_OLD) + t[b:]
    a, b = span_of(t, DETAILS)
    t = t[:a] + t[a:b].replace(CAP_NEW, CAP_OLD) + t[b:]
    for sid in ICON_SECTIONS:
        a, b = span_of(t, sid)
        t = t[:a] + t[a:b].replace(ICON_NEW, ICON_OLD) + t[b:]
    return t


assert undo(out) == src, 'bytes outside the changed parts differ'
assert re.findall(r'<section id="([^"]+)"', src) == re.findall(r'<section id="([^"]+)"', out)
assert re.findall(r'<a href="#([^"]+)">', src) == re.findall(r'<a href="#([^"]+)">', out)
assert out.count('<section id=') == src.count('<section id=')
assert re.search(r'(\d+) screens, each drawn', out).group(1) == re.search(r'(\d+) screens, each drawn', src).group(1)
for sid in ICON_SECTIONS + HOST_SECTIONS:
    a, b = span_of(out, sid)
    h = out[a:b]
    assert h.count('<div') == h.count('</div>') and h.count('<span') == h.count('</span>') and h.count('<svg') == h.count('</svg>'), sid
open(OUT, 'w', encoding='utf-8').write(out)
print('drop SDK gate text: %d frames reworded (+%d host), %d notice icons at 16 px, 1 caption corrected' % (len(GATE_SECTIONS), len(HOST_SECTIONS), len(ICON_SECTIONS)))
